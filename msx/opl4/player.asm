; msx/opl4/player.asm: the arcade's tunes on an OPL4's FM or an OPL3's (docs/OPL4_STUDY.md, step S1ab).
; Assembled into the sound's bank 3Fh (msx/sound.asm includes it at its end). Two calls:
; - opl_init from snd_init (msx/sound.asm x_snd_init, after its clears): finds an OPL3-compatible FM at
;   C4h-C7h (the MoonSound's ports) by its status and its timer 1, then the OPL4's wave part at 7Eh-7Fh
;   by its ID (wave register 2, bits 7-5 = 001) and the wave RAM's size (a non-destructive test a 128 KiB
;   block); opl_on (msx/ram.inc): 0 none (v1.0.0's sound, untouched), 1 an OPL3's FM, 2 an OPL4; bits 6-2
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
; (operator 2 of every channel, as its driver does for $C2-$DE). The datasheet's waits: BUSY (status bit 0)
; polled after every register select and write, and a few cycles more for an OPL3 (no BUSY flag).

FM_A:   equ 0C4h                ; bank 0's register select; read: the status (bit 0 BUSY, 1 LD; 7-5 IRQ, timers)
FM_D:   equ 0C5h
FM_A2:  equ 0C6h                ; bank 1's
FM_D2:  equ 0C7h
WV_A:   equ 07Eh                ; the wave part's register select
WV_D:   equ 07Fh
OP_PGT: equ 097C0h              ; the pages: bank, first address's high byte, end's, linear start (word);
                                ; bank FFh ends (tools/mkrom.py --opl, at the sound bank's 17C0h)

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
        if op_c >= OPLR+128
        error "msx/opl4/player.asm: its state passes mus_v's 128 bytes"
        endif

; --- the FM's writes ----------------------------------------------------------------------------
fm_w:                           ; bank 0's register D = E (A lost)
        ld a,d
        out (FM_A),a
        call fm_bz
        ld a,e
        out (FM_D),a
fm_bz:                          ; BUSY polled, then a short wait (an OPL3 has no BUSY: 32 of its clocks)
        in a,(FM_A)
        rra
        jr c,fm_bz
        ex (sp),hl
        ex (sp),hl
        ret
fm_w2:                          ; bank 1's register D = E
        ld a,d
        out (FM_A2),a
        call fm_bz
        ld a,e
        out (FM_D2),a
        jr fm_bz
wv_w:                           ; the wave part's register D = E
        ld a,d
        out (WV_A),a
        call fm_bz
        ld a,e
        out (WV_D),a
        jr fm_bz
wv_r:                           ; A = the wave part's register A
        out (WV_A),a
        call fm_bz
        in a,(WV_D)
        ret

; --- power-on (snd_init): the detection -----------------------------------------------------------
oi_tst:                         ; C = the status's bits 7-5 once timer 1 has overflowed (C0h on an OPL), the
        ld de,0460h             ; timers stopped and their flags reset after: the timers masked, flags reset
        call fm_w
        ld de,0480h
        call fm_w
        in a,(FM_A)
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
        in a,(FM_A)
        and 0E0h
        ld c,a
        ld de,0460h
        call fm_w
        ld de,0480h
        jp fm_w

opl_init:
        in a,(FM_A)             ; nothing at C4h: FFh
        inc a
        ret z
        ld a,i                  ; (interrupts off meanwhile: timer 1's flag asserts the OPL's IRQ, and the
        push af                 ; interrupt routines know nothing of it)
        di
        call oi_tst
        pop af
        jp po,oi_di
        ei
oi_di:
        ld a,c
        cp 0C0h                 ; IRQ and timer 1's flag: an OPL
        ret nz
        ld a,1
        ld (opl_on),a
        ld de,0503h             ; 105h: NEW (the OPL3's mode) and NEW2 (the OPL4's wave part)
        call fm_w2
        ld de,0400h             ; 104h: no four-operator channel
        call fm_w2
        ld a,2                  ; the wave part's register 2: its ID in bits 7-5
        call wv_r
        and 0E0h
        cp 20h
        jr nz,oi_fm
        ld a,2
        ld (opl_on),a
        call oi_ram
        push ix                 ; (S1c) the slots of the OKI's voices silent, its phrases into the wave RAM once
        ld ix,sfx_tab+8*03Eh    ;   (msx/opl4/okiload.asm in FAR16: release 1.0.0's PCM, sfx_tab's rows)
        ld a,FAR16_BANK
        ld hl,okl16
        call fx_far
        pop ix
oi_fm:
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

oi_ram:                         ; the wave RAM's size (from 200000h, 128 KiB a block, its mirrors in mind:
        ld a,2                  ; the signatures written from block 15 down, each block read back from 0
        call wv_r               ; up, a mirror showing a later block's); its bytes kept (S1c's samples)
        and 1Eh
        ld (OPLR+127),a         ; (register 2 but its ID: memory access on meanwhile)
        or 1
        ld e,a
        ld d,2
        call wv_w
        ld hl,OPLR              ; each block's first 4 bytes kept at OPLR + 4k
        ld c,0
or_s:
        call or_adr
        ld b,4
or_s1:
        ld a,6
        call wv_r
        ld (hl),a
        inc hl
        djnz or_s1
        inc c
        bit 4,c
        jr z,or_s
        ld c,15                 ; the signatures: k, k xor A5h, k
or_w:
        call or_adr
        ld e,c
        call or_wd
        ld a,c
        xor 0A5h
        ld e,a
        call or_wd
        ld e,c
        call or_wd
        dec c
        jp p,or_w
        ld c,0                  ; read back: k, k xor A5h at its first byte or its second (a read latch)
or_r:
        call or_adr
        ld a,6
        call wv_r
        ld b,a
        ld a,6
        call wv_r
        ld d,a
        ld a,6
        call wv_r
        ld e,a
        ld a,b
        cp c
        jr nz,or_r1
        ld a,c
        xor 0A5h
        cp d
        ld a,0
        jr z,or_r2
or_r1:
        ld a,d
        cp c
        jr nz,or_n
        ld a,c
        xor 0A5h
        cp e
        jr nz,or_n
        ld a,1
or_r2:
        ld (OPLR+126),a         ; (1: the reads lag a byte, a latch: the kept bytes from the second)
        inc c
        bit 4,c
        jr z,or_r
or_n:
        ld a,c                  ; C = the blocks found (from 200000h on): into opl_on's bits 6-2
        add a,a
        add a,a
        ld hl,opl_on
        or (hl)
        ld (hl),a
        ld c,15                 ; the blocks' bytes back, from block 15 down (a mirror's last: its own)
or_b:
        call or_adr
        ld a,c
        add a,a
        add a,a
        ld l,a
        ld h,0
        ld de,OPLR
        add hl,de
        ld a,(OPLR+126)
        add a,l
        ld l,a
        ld b,3
or_b1:
        ld e,(hl)
        call or_wd
        inc hl
        djnz or_b1
        dec c
        jp p,or_b
        ld a,(OPLR+127)         ; memory access off
        ld e,a
        ld d,2
        jp wv_w
or_adr:                         ; the wave part's address: block C's first byte (200000h + C x 20000h)
        ld a,c
        add a,a
        add a,20h
        ld e,a
        ld d,3
        call wv_w
        ld de,0400h
        call wv_w
        ld de,0500h
        jp wv_w
or_wd:                          ; a byte E to the wave memory (register 6: the address goes on)
        push de
        ld d,6
        call wv_w
        pop de
        ret

; --- the silence and the resume -----------------------------------------------------------------
op_quiet:                       ; keys off and the carriers at TL 3Fh (the other registers kept: x_ending
        ld d,0B0h               ; resumes a tune, opl_res)
oq1:
        ld e,0
        call fm_w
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
op_att:                         ; E = TL E with the fade's 2 a step (6 bits, at most 3Fh; KSL kept)
        ld a,(op_fade)
        add a,a
        ret z
        push bc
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
        ld l,a
        ld h,0
        add hl,hl
        ld de,op_ft4
        ld a,(opl_on)
        and 3
        cp 2
        jr z,owf1
        ld de,op_ft3
owf1:
        add hl,de
        ld e,(hl)
        inc hl
        ld a,(hl)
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

op_o1:  db 0,1,2,8,9,10,16,17,18    ; each channel's operator 1 (operator 2: 3 more)

        include "opl4/oki.asm"      ; (S1c) the OKI's phrases on the wavetable: ok_cmd, oki_tab
        include "opl4_tab.inc"      ; tools/opl4/opl4music.py: OPL_TUNES, op_ft4, op_ft3
