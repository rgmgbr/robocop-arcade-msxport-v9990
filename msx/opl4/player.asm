; msx/opl4/player.asm: the arcade's tunes on an OPL4's FM or an OPL3's (docs/OPL4_STUDY.md, step S1ab).
; Assembled into the sound's bank 3Fh (msx/sound.asm includes it at its end). Two calls:
; - opl_init from snd_init (msx/sound.asm x_snd_init, after its clears): finds an OPL3-compatible FM at
;   C4h-C7h (the MoonSound's ports) by its status and its timer 1, else (S1e) an OPL3 at C0h-C3h (a cartridge
;   jumpered for the MSX-Audio's ports: its status's bits 2-1 clear, an MSX-Audio's set), then the OPL4's wave
;   part at 7Eh-7Fh by its ID (wave register 2, bits 7-5 = 001) and the wave RAM's size (a non-destructive test
;   a 128 KiB block); opl_on (msx/ram.inc): 0 none (v1.0.0's sound, untouched), 1 an OPL3's FM, 2 an OPL4, 3 an
;   OPL3 at C0h-C3h (fm_pc: the FM's ports); bits 6-2
;   the wave RAM in 128 KiB blocks (for S1c). The FM silent (keys off, the carriers at TL 3Fh).
; - opl_tick from snd_tick when opl_on is nonzero: mus_q is the OPL's (v1.0.0's music player never runs
;   then; its RAM, mus_v, holds this one's state: msx/ram.inc OPLR); the effects stay v1.0.0's.
; The streams: tools/opl4/opl4music.py (blob OPL: a stream a channel, each tick's writes but those that
; change nothing, references to earlier items), placed by tools/mkrom.py --opl in the ROM's free room and
; read at A000h-B7FFh through the pages' table at OP_PGT (mkrom writes it). The F-numbers come from the
; chip's table (opl4_tab.inc: the arcade's scaled for the OPL4's 49,516 Hz or an OPL3's 49,716 Hz).
; The tick: the tune's ticks a VBL (x 4096, 60 or 50 Hz as RG9SAV says, as v1.0.0) through an accumulator,
; so the arcade's tempo is kept; a tick's writes at the VBL where it falls. The fade (MQ_FADE): v1.0.0's
; timing (FADE_T VBLs a step, silence at the 15th), each step adding the arcade's 2 to its carriers' TL
; (operator 2 of every channel, as its driver does for $C2-$DE). (TM2B) The datasheet's waits as fixed waits (fm_dl)
; after every register select and write, the status never polled in play (as a reference turbo R + V9990 + OPL4
; game that runs on real hardware drives the FM): an OPL4 whose status cannot be read is driven the same way.

FM_A:   equ 0C4h                ; bank 0's register select; read: the status (bit 0 BUSY, 1 LD; 7-5 IRQ, timers)
FM_D:   equ 0C5h
FM_A2:  equ 0C6h                ; bank 1's
FM_D2:  equ 0C7h
FM_C0:  equ 0C0h                ; (S1e) the same four at C0h-C3h: an OPL3 cartridge jumpered for the MSX-Audio's
                                ;   ports (opl_on 3; fm_pc)
WV_A:   equ 07Eh                ; the wave part's register select
WV_D:   equ 07Fh
OP_PGT: equ 097C8h              ; the pages (S1f: from 97C8h, 11 at most): bank, first address's high byte, end's, linear start (word);
                                ; bank FFh ends (tools/mkrom.py --opl, at the sound bank's 17C8h)

CH_POS:  equ 0                  ; a channel (OP_CH bytes from OPLR): word, its linear position
CH_WAIT: equ 2                  ;   bit 7 0: ticks to wait (bits 5-0); 1: an item's writes due (bits 6-4
                                ;   ticks to them, 3-0 their number)
CH_CNT:  equ 3                  ;   items left in the reference read now
CH_SP:   equ 4                  ;   references open (0-2; FFh: the channel is over)
CH_STK:  equ 5                  ;   two returns: position (word), the caller's items left
CH_KB:   equ 11                 ;   B0h as written (key, block, the F-number's high bits)
OP_CH:   equ 12
op_tl:   equ OPLR+108           ; 9 bytes: each channel's operator 2 TL as the stream wrote it (the fade's)
op_on:   equ OPLR+117           ; a tune playing
op_tune: equ OPLR+118           ; its number (0-9)
op_acc:  equ OPLR+119           ; word: the ticks due x 4096
op_step: equ OPLR+121           ; word: the tune's ticks a VBL x 4096
op_fade: equ OPLR+123           ; the fade's steps so far
op_fdt:  equ OPLR+124           ; VBLs to its next step (0: none)
op_c:    equ OPLR+125           ; the channel walked
op_fix:  equ OPLR+126           ; (TM2B) with an OPL4: 1 when its status is not used (C4h read FFh, or BUSY/LD never
                                ; cleared in oi_bz or okiload.asm's okl_bz): fixed waits only; free in play otherwise
op_lvl:  equ OPLR+127           ; (S1d) the carriers' TL offset (0 or OP_LVL; oi_ram's scratch at power-on only)
OP_LVL:  equ 10                 ; 7.5 dB
        if op_c >= OPLR+128
        error "msx/opl4/player.asm: its state passes mus_v's 128 bytes"
        endif

; --- the FM's writes ----------------------------------------------------------------------------
; (TM2B) Yamaha's YMF278B datasheet: after an address (register select) or a data write, 56 master clocks (1.65 us at
; 33.8688 MHz) for the FM, 88 (2.60 us) for the wave part, before the next write or read; the status's BUSY and LD
; (bits 1-0) are valid only with NEW2 (105h bit 1) set. An OPL3 (YMF262) needs 32 of its clocks (2.2 us at 14.32 MHz).
; fm_dl after every access: with its call, 4 DJNZ turns are at least 22 R800 cycles (3.07 us) even at the R800's full
; speed (this code runs from the cartridge's ROM, slower: about 10 us in openMSX). No status read (the reference's FM
; writes poll none either; it leaves 12 DJNZ turns between a select and its data, at least 27 us between writes).
fm_w2:                          ; bank 1's register D = E (A lost)
        ld a,FM_A2-FM_A
        jr fw1
fm_w:                           ; bank 0's register D = E (A lost)
        xor a
fw1:
        push bc
        call fm_pc
        out (c),d
        call fm_dl
        inc c
        out (c),e
        pop bc
fm_dl:                          ; (TM2B) the fixed wait after an access (A and the flags kept)
        push bc
        ld b,4
fdl1:   djnz fdl1
        pop bc
        ret
fm_st:                          ; (S1e) A = the FM's status
        push bc
        xor a
        call fm_pc
op_s3:  in a,(c)                ; (TM2B: op_s1-op_s3, okl_s1, okl_s2 and okc2 are the status reads: tools/opl4/oplforce.py
        pop bc                  ;   makes the forced-status test builds from them)
        ret
fm_pc:                          ; (S1e) C = A + the FM's first port: C4h, or C0h with opl_on 3 (an OPL3 cartridge
        ld c,a                  ;   jumpered for the MSX-Audio's ports, C0h-C3h; openMSX's OPL3Cartridge)
        ld a,(opl_on)
        and 3
        cp 3
        ld a,FM_A
        jr nz,fpc1
        ld a,FM_C0
fpc1:
        add a,c
        ld c,a
        ret
wv_w:                           ; the wave part's register D = E (in play: msx/opl4/oki.asm). (TM3B) Each access after
        call wv_bz              ; C4h's BUSY and LD read clear (wv_bz), as the reference game drives the wave part (TM3A
        ld a,d                  ; #11); the fixed waits stay
        out (WV_A),a
        call fm_dl
        call wv_bz
        ld a,e
        out (WV_D),a
        jr fm_dl
wv_bz:                          ; (TM3B) C4h's BUSY and LD (bits 1-0) polled clear while op_fix is 0, with okc2's deadline
        ld a,(op_fix)           ; (msx/opl4/oki.asm: 200 counts of the turbo R's system timer, 782 us; a tone's header
        or a                    ; loads in about 300 us). A deadline passed sets op_fix: the status is not used again
        ret nz                  ; (fixed waits only, as oi_bz). A and the flags lost
        push bc
        in a,(0E6h)
        ld b,a
wbz1:
op_s4:  in a,(FM_A)             ; (tools/opl4/oplforce.py: the play's status reads are op_s4 and okc2)
        and 3
        jr z,wbz2
        in a,(0E6h)
        sub b
        cp 200
        jr c,wbz1
        ld a,1
        ld (op_fix),a
wbz2:   pop bc
        ret
wv_r:                           ; A = the wave part's register A
        out (WV_A),a
        call fm_dl
        in a,(WV_D)
        jr fm_dl

; --- power-on (snd_init): the detection -----------------------------------------------------------
oi_tst:                         ; C = the status's bits 7-5 once timer 1 has overflowed (C0h on an OPL; 0 with
        call fm_st              ; nothing at fm_pc's ports), the timers stopped and their flags reset after
        inc a
        ld c,a
        ret z                   ; (S1e) nothing there: FFh
        ld de,0460h             ; the timers masked, flags reset
        call fm_w
        ld de,0480h
        call fm_w
        call fm_st
        and 0E0h
        ld c,0
        ret nz                  ; flags that do not clear: not an OPL
        ld de,02FFh             ; timer 1 at FFh: it overflows after 80 us
        call fm_w
        ld de,0421h
        call fm_w
        in a,(0E6h)             ; 100 counts of the turbo R's system timer (3.911 us each): 391 us (the
        ld b,a                  ; timer's first overflow may take two of its 80 us steps)
oi_t:
        in a,(0E6h)
        sub b
        cp 100
        jr c,oi_t
        call fm_st
        and 0E0h
        ld c,a
        ld de,0460h
        call fm_w
        ld de,0480h
        jp fm_w

oi_bz:                          ; (TM2B) C4h's BUSY and LD (bits 1-0) polled clear for at most about 250 ms: 250 steps
        in a,(0E7h)             ; of the system timer's high byte (1.0 ms each), and 4 x 65,536 polls should the timer
        ld c,a                  ; stand still. A timeout sets op_fix: the status is not used again (fixed waits)
        ld de,250
        ld hl,0
        ld b,4
obz1:
op_s2:  in a,(FM_A)
        and 3
        ret z
        in a,(0E7h)
        cp c
        jr z,obz2
        ld c,a
        dec de
        ld a,d
        or e
        jr z,obz3
obz2:   dec hl
        ld a,h
        or l
        jr nz,obz1
        djnz obz1
obz3:   ld a,1
        ld (op_fix),a
        ret

opl_init:
        ld a,i                  ; (interrupts off meanwhile: timer 1's flag asserts the OPL's IRQ, the interrupt
        push af                 ; routines know nothing of it, and opl_on moves fm_pc's ports in the search)
        di
        xor a                   ; (TM2B) the OPL4 first, as the reference game finds it, with no timer test: C4h's
        ld (op_fix),a           ; status, if anything drives it (not FFh), polled for BUSY and LD clear (oi_bz, about
op_s1:  in a,(FM_A)             ; 250 ms at most; they are valid only after NEW2, so a timeout only sets op_fix);
        inc a                   ; then 105h = 03h (NEW, NEW2) through C6h/C7h and the wave part's ID (register 2, bits
        jr nz,oi_s              ; 7-5 = 001) through 7Eh/7Fh. An OPL4 whose C4h reads FFh is found by its ID as well,
        inc a                   ; with op_fix 1: its status never read (fixed waits)
        ld (op_fix),a
        jr oi_n
oi_s:   call oi_bz
oi_n:   ld de,0503h
        call fm_w2
        ld a,2
        call wv_r
        and 0E0h
        cp 20h
        jr nz,oi_o3
        ld de,0460h             ; an OPL4: its timers stopped and masked, their flags and its IRQ reset before the
        call fm_w               ; interrupts come back (no timer is started for it)
        ld de,0480h
        call fm_w
        ld b,2
        jr oi_f
oi_o3:
        call oi_tst             ; else an OPL3's FM at C4h-C7h by its timer 1 (opl_on 0: fm_pc's ports there)
        ld b,1
        ld a,c
        cp 0C0h                 ; IRQ and timer 1's flag: an OPL
        jr z,oi_f
        ld a,3                  ; (S1e) else an OPL3 at C0h-C3h, a cartridge jumpered for the MSX-Audio's ports
        ld (opl_on),a           ;   (openMSX's OPL3Cartridge): opl_on 3 moves fm_pc's ports there
        call oi_tst
        call fm_st              ; its status's bits 2-1, the flags reset: 0 on an OPL3, set on an MSX-Audio's Y8950
        and 6                   ;   or an OPL2 (those are left alone)
        or c
        ld b,3
        cp 0C0h
        jr z,oi_f
        ld b,0
oi_f:
        ld a,b
        ld (opl_on),a
        pop af
        jp po,oi_di
        ei
oi_di:
        ld a,b
        or a
        ret z
        ld de,0503h             ; 105h: NEW (the OPL3's mode) and NEW2 (the OPL4's wave part)
        call fm_w2
        ld de,0438h             ; 104h: bank 1's channels 0+3, 1+4, 2+5 as four-operator voices (S1d: the YM2203's)
        call fm_w2
        ld a,b                  ; (TM2B) the wave part only with an OPL4 (opl_on 2, found by its ID above)
        cp 2
        jr nz,oi_fm
        push ix                 ; (S1c) the slots of the OKI's voices silent, its phrases into the wave RAM once (S1d: the
                                ;   RAM's size first, okiload.asm's oi_ram)
        ld ix,sfx_tab+8*03Eh    ;   (msx/opl4/okiload.asm in FAR16: release 1.0.0's PCM, sfx_tab's rows)
        ld a,FAR16_BANK
        ld hl,okl16
        call fx_far
        pop ix
oi_fm:
        ld a,(opl_on)           ; (S1d) the voices' level: with the OKI's phrases on the wavetable (opl_on 6 on) the
        cp 6                    ;   music's carriers OP_LVL TL steps lower, so that voices and music stand as in the
        sbc a,a                 ;   arcade (MAME's balance; the PCM is at full scale): build/archive/s1d/s1d.md
        cpl
        and OP_LVL
        ld (op_lvl),a
        ld de,0100h             ; (the OPL3's test register) 0, BDh 0 (no rhythm), 08h 0
        call fm_w
        ld de,0BD00h
        call fm_w
        ld de,0800h
        call fm_w
        ld d,0E0h               ; E0h-F5h 0: the sine (the YM3812 ignores them with register 1's WSE 0)
oi_ws:
        call fm_w
        inc d
        ld a,d
        cp 0F6h
        jr c,oi_ws
        ld d,0B0h               ; bank 1's keys off
oi_k1:
        call fm_w2
        inc d
        ld a,d
        cp 0B9h
        jr c,oi_k1
        ld a,0BFh               ; (the effects' PSG writes take the tune's mixer: no tune voice on the PSG)
        ld (psg_mix),a
        jp op_quiet

; --- the silence and the resume -----------------------------------------------------------------
op_quiet:                       ; keys off and the carriers at TL 3Fh (the other registers kept: x_ending
        ld d,0B0h               ; resumes a tune, opl_res)
oq1:
        ld e,0
        call fm_w
        call fm_w2              ; (S1d) bank 1's keys too: the YM2203's voices
        inc d
        ld a,d
        cp 0B9h
        jr c,oq1
        ld hl,op_o1
        ld b,9
oq2:
        ld a,(hl)
        add a,43h
        ld d,a
        ld e,3Fh
        call fm_w
        inc hl
        djnz oq2
        ret

x_opl_res:                      ; (msx/far13.asm x_ending, the tune kept in SND_KEEP) its carriers' levels
        ld a,(opl_on)           ; and keys written again, the chip silenced by snd_init meanwhile
        or a
        ret z
        ld a,(op_on)
        or a
        ret z
        push ix
        call op_tls
        ld ix,OPLR
        ld d,0B0h
or1:
        ld e,(ix+CH_KB)
        call fm_w
        ld bc,OP_CH
        add ix,bc
        inc d
        ld a,d
        cp 0B9h
        jr c,or1
        pop ix
        ret

; --- the VBL (snd_tick) ----------------------------------------------------------------------------
opl_tick:
        ld a,(mus_q)
        or a
        call nz,op_cmd
        ld a,(op_on)
        or a
        ret z
        call op_fd
        ld a,(op_on)
        or a
        ret z
        ld hl,(op_acc)          ; the ticks due: the accumulator's bits 15-12
        ld de,(op_step)
        add hl,de
        ld a,h
        and 0Fh
        ld b,h
        ld h,a
        ld (op_acc),hl
        ld a,b
        rrca
        rrca
        rrca
        rrca
        and 0Fh
        ret z
        ld b,a
ot1:
        push bc
        call op_tick1
        pop bc
        ld a,(op_on)
        or a
        ret z
        djnz ot1
        ret

op_tick1:                       ; a tick: the 9 channels in turn
        xor a
        ld ix,OPLR
ot2:
        ld (op_c),a
        call op_chan
        ld bc,OP_CH
        add ix,bc
        ld a,(op_c)
        inc a
        cp 9
        jr c,ot2
        ret

; --- a request (mus_q): 1-OPL_TUNES a tune from its start, MQ_FADE the fade, MQ_STOP silence
op_cmd:
        ld hl,mus_q
        ld (hl),0
        cp MQ_FADE
        jr z,oc_fade
        jr nc,op_stop
        dec a
        cp OPL_TUNES
        ret nc
        ld (op_tune),a
        ld l,a                  ; its header: 40 bytes from 40 x the tune
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        ld e,l
        ld d,h
        add hl,hl
        add hl,hl
        add hl,de
        ex de,hl
        call op_seek
        ld ix,OPLR
        ld b,9
oc_s:
        call op_rd              ; each channel's start
        ld (ix+CH_POS),a
        call op_rd
        ld (ix+CH_POS+1),a
        xor a
        ld (ix+CH_WAIT),a
        ld (ix+CH_CNT),a
        ld (ix+CH_SP),a
        ld de,OP_CH
        add ix,de
        djnz oc_s
        ld b,18                 ; (the loops: read at a channel's end)
oc_l:
        call op_rd
        djnz oc_l
        call op_rd              ; the ticks a VBL at 60 Hz, then at 50 Hz (a PAL VDP: RG9SAV bit 1)
        ld e,a
        call op_rd
        ld d,a
        call op_rd
        ld c,a
        call op_rd
        ld b,a
        ld a,(RG9SAV)
        and 2
        jr z,oc_60
        ld e,c
        ld d,b
oc_60:
        ld (op_step),de
        ld hl,0FFFh             ; (the first tick at this VBL, as v1.0.0's)
        ld (op_acc),hl
        xor a
        ld (op_fade),a
        ld (op_fdt),a
        inc a
        ld (op_on),a
        ret
oc_fade:
        ld a,(op_on)
        or a
        ret z
        ld a,FADE_T
        ld (op_fdt),a
        ret
op_stop:
        xor a
        ld (op_on),a
        ld (op_fdt),a
        jp op_quiet

op_fd:                          ; the fade: v1.0.0's timing (mus_fd), the arcade's 2 a step on the carriers
        ld a,(op_fdt)
        or a
        ret z
        dec a
        ld (op_fdt),a
        ret nz
        ld a,FADE_T
        ld (op_fdt),a
        ld hl,op_fade
        inc (hl)
        ld a,(hl)
        cp 15
        jr nc,op_stop
op_tls:                         ; every carrier's TL written again with the fade's
        ld hl,op_tl
        ld c,0
otl1:
        ld e,(hl)
        call op_att
        push hl
        ld hl,op_o1
        ld a,c
        add a,l
        ld l,a
        ld a,0
        adc a,h
        ld h,a
        ld a,(hl)
        add a,43h
        ld d,a
        call fm_w
        pop hl
        inc hl
        inc c
        ld a,c
        cp 9
        jr c,otl1
        ret
op_att:                         ; E = TL E with the fade's 2 a step and the voices' level offset (S1d) (6 bits, at
        ld a,(op_fade)          ; most 3Fh; KSL kept)
        add a,a
        jr oa0
op_lv:                          ; (S1d) E = TL E with the level offset only (a carrier the fade leaves)
        xor a
oa0:
        push bc
        ld b,a
        ld a,(op_lvl)
        add a,b
        jr z,oa2
        ld b,a
        ld a,e
        and 3Fh
        add a,b
        cp 40h
        jr c,oa1
        ld a,3Fh
oa1:
        ld b,a
        ld a,e
        and 0C0h
        or b
        ld e,a
oa2:
        pop bc
        ret

; --- a channel's tick (IX its record, op_c its number) ---------------------------------------------
op_chan:
        ld a,(ix+CH_SP)
        inc a
        ret z                   ; over
        ld a,(ix+CH_WAIT)
        or a
        jr z,och_rd
        jp m,och_pend
        dec (ix+CH_WAIT)        ; a wait
        ret
och_pend:
        sub 10h                 ; an item's writes due: a tick less
        ld (ix+CH_WAIT),a
        and 70h
        ret nz
        ld a,(ix+CH_WAIT)
        and 0Fh
        push af
        ld (ix+CH_WAIT),0
        call och_at
        pop af
        ld b,a
        call op_wrs
        dec (ix+CH_CNT)
        jp och_tell
och_rd:
        call och_at
och_nx:
        ld a,(ix+CH_SP)         ; a reference's items done: back to its caller
        or a
        jr z,och_it
        ld a,(ix+CH_CNT)
        or a
        jr nz,och_it
        call op_ret
        jp och_nx
och_it:
        call op_rd
        or a
        jr z,och_end
        cp 80h
        jr c,och_w
        jr z,och_more
        cp 0C0h
        jr c,och_wait
        and 3Fh                 ; a reference: its items, its position
        inc a
        ld b,a
        call op_rd
        ld e,a
        call op_rd
        ld d,a
        push de
        call op_tell            ; (DE: after it, the caller's return)
        ld a,(ix+CH_CNT)
        dec a
        ld c,a
        ld a,(ix+CH_SP)
        or a
        jr nz,och_r2
        ld (ix+CH_STK),e
        ld (ix+CH_STK+1),d
        ld (ix+CH_STK+2),c
        jr och_r3
och_r2:
        ld (ix+CH_STK+3),e
        ld (ix+CH_STK+4),d
        ld (ix+CH_STK+5),c
och_r3:
        inc (ix+CH_SP)
        ld (ix+CH_CNT),b
        pop de
        call op_seek
        jp och_nx
och_w:                          ; 0wwwnnnn: n writes after w ticks
        ld b,a
        and 70h
        jr z,och_w0
        ld a,b
        or 80h
        ld (ix+CH_WAIT),a
        jp och_tell
och_w0:
        call op_wrs
        dec (ix+CH_CNT)
        jp och_tell
och_more:                       ; 80h n: n writes, the tick goes on
        call op_rd
        ld b,a
        call op_wrs
        dec (ix+CH_CNT)
        jp och_nx
och_wait:                       ; 81h-BFh: A - 80h ticks with nothing, this one included
        sub 81h
        ld (ix+CH_WAIT),a
        dec (ix+CH_CNT)
och_tell:
        call op_tell
        ld (ix+CH_POS),e
        ld (ix+CH_POS+1),d
        ret
och_end:                        ; the channel's end: its loop (the tune's header), else over
        ld a,(op_tune)
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        ld e,l
        ld d,h
        add hl,hl
        add hl,hl
        add hl,de
        ld a,(op_c)
        add a,a
        add a,18
        ld e,a
        ld d,0
        add hl,de
        ex de,hl
        call op_seek
        call op_rd
        ld e,a
        call op_rd
        ld d,a
        and e
        inc a
        jr nz,och_lp
        ld (ix+CH_SP),0FFh
        ret
och_lp:
        ld (ix+CH_SP),0
        call op_seek
        jp och_it
och_at:                         ; the channel's position mapped: IY its page, HL its address
        ld e,(ix+CH_POS)
        ld d,(ix+CH_POS+1)
        jr op_seek

op_ret:                         ; a reference's end: its caller's position and items left
        dec (ix+CH_SP)
        jr nz,ort2
        ld e,(ix+CH_STK)
        ld d,(ix+CH_STK+1)
        ld a,(ix+CH_STK+2)
        jr ort3
ort2:
        ld e,(ix+CH_STK+3)
        ld d,(ix+CH_STK+4)
        ld a,(ix+CH_STK+5)
ort3:
        ld (ix+CH_CNT),a
op_seek:                        ; DE = a linear position: IY its page, its bank at A000h, HL its address
        ld iy,OP_PGT
os1:
        ld a,(iy+5)             ; the next page's bank (FFh: none)
        inc a
        jr z,os2
        ld a,e                  ; DE at or past the next page's start: on
        sub (iy+8)
        ld a,d
        sbc a,(iy+9)
        jr c,os2
        ld bc,5
        add iy,bc
        jr os1
os2:
        ld a,(iy+0)
        call map_sa
        ld a,e
        sub (iy+3)
        ld l,a
        ld a,d
        sbc a,(iy+4)
        add a,(iy+1)
        ld h,a
        ret
op_tell:                        ; DE = HL's linear position (IY its page)
        ld a,h
        sub (iy+1)
        add a,(iy+4)
        ld d,a
        ld a,l
        add a,(iy+3)
        ld e,a
        ret nc
        inc d
        ret
op_rd:                          ; A = the stream's next byte, HL on (at its page's end, the next page)
        ld a,(hl)
        inc hl
        push af
        ld a,h
        cp (iy+2)
        jr nz,ord1
        push bc
        ld bc,5
        add iy,bc
        pop bc
        ld a,(iy+0)
        call map_sa
        ld h,(iy+1)
        ld l,0
ord1:
        pop af
        ret

op_wrs:                         ; B writes of the channel op_c (B > 0)
        push bc
        call op_w1
        pop bc
        djnz op_wrs
        ret
op_w1:
        call op_rd
        cp 9
        jp c,ow_reg
        cp 0F0h
        jr nc,ow_freq
        cp 0E0h                 ; (S1d) 09h-0Eh: ow_s1d
        jp c,ow_s1d
        and 0Fh                 ; E0h-EFh: its key and block, the F-number's high bits as written
        add a,a
        add a,a
        ld e,a
        ld a,(ix+CH_KB)
        and 3
        or e
        ld (ix+CH_KB),a
        jr ow_b0
ow_freq:                        ; F0h-FFh i: its key and block, F-number i of the chip's table
        and 0Fh
        add a,a
        add a,a
        ld (ix+CH_KB),a
        call op_rd
        push hl
        call op_fn
        pop hl
        or (ix+CH_KB)
        ld (ix+CH_KB),a
        ld a,(op_c)
        add a,0A0h
        ld d,a
        call fm_w
ow_b0:
        ld a,(op_c)
        add a,0B0h
        ld d,a
        ld e,(ix+CH_KB)
        jp fm_w
ow_reg:                         ; 00h-08h v: 20h, 40h, 60h, 80h of operator 1, of operator 2; C0h
        ld c,a
        call op_rd
        ld e,a
        ld a,c
        cp 8
        jr nz,owr1
        ld a,e                  ; C0h: the outputs A and B on (the OPL3's mode)
        or 30h
        ld e,a
        ld a,(op_c)
        add a,0C0h
        jr owr3
owr1:
        cp 3
        jr nz,owr2
        push hl                 ; operator 2's TL: the fade's shadow, then the fade's level
        ld hl,op_tl
        ld a,(op_c)
        add a,l
        ld l,a
        ld a,0
        adc a,h
        ld h,a
        ld (hl),e
        pop hl
        call op_att
        ld a,c
owr2:
        push hl
        ld hl,op_o1
        ld d,a
        ld a,(op_c)
        add a,l
        ld l,a
        ld a,0
        adc a,h
        ld h,a
        ld a,d
        and 1                   ; operator 2: 3 more
        ld d,a
        add a,a
        add a,d
        add a,(hl)
        pop hl
        ld d,a
        ld a,c
        and 6                   ; 20h, 40h, 60h, 80h
        add a,a
        add a,a
        add a,a
        add a,a
        add a,20h
        add a,d
owr3:
        ld d,a
        jp fm_w

op_fn:                          ; A = an F-number's index in the chip's table: E its low 8 bits, A and D its high 2
        ld l,a
        ld h,0
        add hl,hl
        ld de,op_ft4
        ld a,(opl_on)
        and 3
        cp 2
        jr z,ofn1
        ld de,op_ft3
ofn1:
        add hl,de
        ld e,(hl)
        inc hl
        ld a,(hl)
        ld d,a
        ret

ow_s1d:                         ; (S1d) the YM2203's voices (tools/opl4/opnvoice.py) and a CNT 1 channel's operator 1:
        cp 0Bh                  ; 09h r v: bank 1's register r = v; 0Ah r v: the same, a carrier's TL (+ op_lvl);
        jr z,ow_o1              ; 0Bh v: channel op_c's operator 1 TL, a carrier's (+ op_lvl); 0Ch-0Eh kb i: bank
        jr nc,ow_v1             ; 1's voice A - 0Ch, its key and block kb, F-number i of the chip's table
        ld c,a
        call op_rd
        ld d,a
        call op_rd
        ld e,a
        ld a,c
        cp 0Ah
        call z,op_lv
        jp fm_w2
ow_o1:
        call op_rd
        ld e,a
        call op_lv
        push hl
        ld hl,op_o1
        ld a,(op_c)
        add a,l
        ld l,a
        ld a,0
        adc a,h
        ld h,a
        ld a,(hl)
        pop hl
        add a,40h
        ld d,a
        jp fm_w
ow_v1:
        sub 0Ch
        ld c,a
        call op_rd
        add a,a
        add a,a
        ld b,a                  ; B0h's key and block
        call op_rd
        push hl
        call op_fn
        ld a,c
        add a,0A0h
        push de
        ld d,a
        call fm_w2
        pop de
        ld a,b
        or d
        ld e,a
        ld a,c
        add a,0B0h
        ld d,a
        call fm_w2
        pop hl
        ret

op_o1:  db 0,1,2,8,9,10,16,17,18    ; each channel's operator 1 (operator 2: 3 more)

        include "opl4/oki.asm"      ; (S1c) the OKI's phrases on the wavetable: ok_cmd, oki_tab
        include "opl4_tab.inc"      ; tools/opl4/opl4music.py: OPL_TUNES, op_ft4, op_ft3
