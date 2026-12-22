; msx/opl4/player.asm: the arcade's tunes on an OPL4's FM or an OPL3's (docs/OPL4_STUDY.md, step S1ab).
; Assembled into the sound's bank 3Fh (msx/sound.asm includes it at its end). Two calls:
; - opl_init from snd_init (msx/sound.asm x_snd_init, after its clears): finds an OPL3-compatible FM at
;   C4h-C7h (the MoonSound's ports) by its status and its timer 1, else (S1e) an OPL3 at C0h-C3h (a cartridge
;   jumpered for the MSX-Audio's ports: its status's bits 2-1 clear, an MSX-Audio's set), then the OPL4's wave
;   part at 7Eh-7Fh by its ID (wave register 2, bits 7-5 = 001) and the wave RAM's size (a non-destructive test
;   a 128 KiB block); opl_on (msx/ram.inc): 0 none (v1.0.0's sound, untouched), 1 an OPL3's FM, 2 an OPL4, 3 an
;   OPL3 at C0h-C3h (fm_pc: the FM's ports); bits 6-2
;   the wave RAM in 128 KiB blocks (for S1c). The FM silent (keys off, the carriers at TL 3Fh).
; - (PW1) the detection's attempts and the watch: msx/opl4/pwdet.asm (FAR16), through this bank's pw_fw-pw_fm.
; - opl_tick from snd_tick when opl_on is nonzero: mus_q is the OPL's (v1.0.0's music player never runs
;   then; its RAM, mus_v, holds this one's state: msx/ram.inc OPLR); the effects stay v1.0.0's.
; The streams: tools/opl4/opl4music.py (blob OPL: a stream a channel, each tick's writes but those that
; change nothing, references to earlier items), placed by tools/mkrom.py --opl in the ROM's free room and
; read at A000h-B7FFh through the pages' table at OP_PGT (mkrom writes it). The F-numbers come from the
; chip's table (opl4_tab.inc: the arcade's scaled for the OPL4's 49,516 Hz or an OPL3's 49,716 Hz).
; The tick: the tune's ticks a VBL (x 4096, 60 or 50 Hz as RG9SAV says, as v1.0.0) through an accumulator,
; so the arcade's tempo is kept; a tick's writes at the VBL where it falls. The fade (MQ_FADE): v1.0.0's
; timing (FADE_T VBLs a step, silence at the 15th), each step adding the arcade's 2 to its carriers' TL
; (operator 2 of every channel, as its driver does for $C2-$DE). (OR2) Every access as the manual and an OPL4 game
; that plays right on real machines: BUSY polled before it, the datasheet's waits after it (fm_bz, fm_dl); the
; start-up defines every register of both parts at every snd_init, whatever a previous program left in the chip.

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
op_fix:  equ OPLR+126           ; (OR2) 1 when the status is not polled (a poll's deadline passed since snd_init, or
                                ; an OPL3 at C0h-C3h): the fixed waits only
op_lvl:  equ OPLR+127           ; (S1d) the carriers' TL offset (0 or OP_LVL; oi_ram's scratch at power-on only)
OP_LVL:  equ 10*OPL_BAL         ; 7.5 dB (LV1: 0 with OPL_BAL 0, msx/equ.inc)
        if op_c >= OPLR+128
        error "msx/opl4/player.asm: its state passes mus_v's 128 bytes"
        endif

; --- the FM's and the wave part's writes ----------------------------------------------------------------------------
; (OR2) As Yamaha's YMF278B Application Manual (p. 12: "Confirm that the BUSY flag is "0" before accessing a register")
; and an OPL4 game that plays right on real machines: the status's BUSY (C4h bit 0) polled clear before every register
; select and every data access, FM and wave part alike (fm_bz, with a deadline); LD (bit 1) never polled before a
; write. The datasheet's waits stay as a floor: fm_dl after every access (56 master clocks, 1.65 us, for the FM, 88,
; 2.60 us, for the wave part; 4 DJNZ turns with the call are at least 22 R800 cycles, 3.07 us, at the R800's full
; speed). An OPL3 (YMF262) has no BUSY: its status's bit 0 reads 0 (opl_on 1), and at C0h-C3h (opl_on 3) nothing is
; polled (op_fix 1). The FM's writes come from the VBL's tick (interrupts on); the OKI's phrases' wave writes (msx/opl4/
; oki.asm ok_cmd at a VBL, which may come amid a tick, and the tick's own ok_tick) run with the interrupts off, a register
; at a time (ok_ws: fx58), so that no other write comes between a poll and its access or a select and its data; and any
; access leaves fm_dl's 3.07 us behind it, over BUSY's 2.60 us at most, before whoever it interrupted goes on.
fm_w2:                          ; bank 1's register D = E (A lost)
        ld a,FM_A2-FM_A
        jr fw1
fm_w:                           ; bank 0's register D = E (A lost)
        xor a
fw1:
        if LAB == 55            ; (PR5, the probe build only) the FM's writes counted (msx/equ.inc P5_FW; PR5b: through
        call P5J_FWC            ; the program's P5J_FWC, the sound's bank being full)
        endif
        push bc
        call fm_pc
        call fm_bz
        out (c),d
        call fm_dl
        call fm_bz
        inc c
        out (c),e
        if LAB == 55
        if P5BB                 ; (PR6's black box: msx/equ.inc P5J_BBF)
        call P5J_BBF
        endif
        endif
        pop bc
fm_dl:                          ; (TM2B) the fixed wait after an access (A and the flags kept)
        push bc
        ld b,4
fdl1:   djnz fdl1
        pop bc
        ret
fm_bz:                          ; (OR2) BUSY (C4h bit 0) polled clear for at most 26 counts of the turbo R's system timer
        ld a,(op_fix)           ; (E6h, 3.911 us each: about 100 us, against BUSY's 2.60 us). A deadline passed sets
        or a                    ; op_fix: the status is not polled again till the next snd_init (the fixed waits only).
        ret nz                  ; A and the flags lost
op_s4:  in a,(FM_A)             ; (tools/opl4/oplforce.py: the status reads are op_s1-op_s4, okl_s1 and okl_s2)
        rrca
        ret nc
        push bc
        if LAB == 55            ; (PR5) the timebase (msx/equ.inc P5J_T6: no E6h read on a Z80)
        call P5J_T6
        else
        in a,(0E6h)
        endif
        ld b,a
fbz1:   in a,(FM_A)
        rrca
        jr nc,fbz2
        if LAB == 55            ; (PR5) the timebase (msx/equ.inc P5J_T6: no E6h read on a Z80)
        call P5J_T6
        else
        in a,(0E6h)
        endif
        sub b
        if LAB == 55            ; (PR5) the longest wait (P5_BZM; PR5b: P5J_BZM), the deadline (P5_FXF)
        call P5J_BZM
        endif
        cp 26
        jr c,fbz1
        ld a,1
        ld (op_fix),a
        if LAB == 55
        ld (P5_FXF),a
        endif
fbz2:   pop bc
        ret
fm_st:                          ; (S1e) A = the FM's status
        push bc
        xor a
        call fm_pc
op_s3:  in a,(c)
        pop bc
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
wv_w:                           ; the wave part's register D = E (in play: msx/opl4/oki.asm), BUSY polled before the
        call fm_bz              ; select and before the data (OR2)
        ld a,d
        out (WV_A),a
        call fm_dl
        call fm_bz
        ld a,e
        out (WV_D),a
        if LAB == 55
        if P5BB                 ; (PR6's black box: msx/equ.inc P5J_BBW)
        call P5J_BBW
        endif
        endif
        jr fm_dl
wv_r:                           ; A = the wave part's register A, BUSY polled before the select and the read (D lost)
        ld d,a
        call fm_bz
        ld a,d
        out (WV_A),a
        call fm_dl
        call fm_bz
        in a,(WV_D)
        if LAB == 55
        if P5BB                 ; (PR6's black box: msx/equ.inc P5J_BBR)
        call P5J_BBR
        endif
        endif
        jr fm_dl
wv_fill:                        ; (OR2) the wave part's registers D to H-1 = E
        call wv_w
        inc d
        ld a,d
        cp h
        jr nz,wv_fill
        ret
fm_fill:                        ; (OR2) the FM's registers D to H-1 = E, in both banks
        call fm_w
        call fm_w2
        inc d
        ld a,d
        cp h
        jr nz,fm_fill
        ret

; --- power-on (snd_init): the detection, then the start-up ------------------------------------------------------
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
        if LAB == 55            ; (PR5) the timebase (msx/equ.inc P5J_T6: no E6h read on a Z80)
        call P5J_T6
        else
        in a,(0E6h)             ; 100 counts of the turbo R's system timer (3.911 us each): 391 us (the
        endif
        ld b,a                  ; timer's first overflow may take two of its 80 us steps)
oi_t:
        if LAB == 55            ; (PR5) the timebase (msx/equ.inc P5J_T6: no E6h read on a Z80)
        call P5J_T6
        else
        in a,(0E6h)
        endif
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

oi_rdy:                         ; (OR2) BUSY and LD (C4h bits 1-0) polled clear for at most 255 counts of the system
        if LAB == 55            ; (PR5) the timebase (msx/equ.inc P5J_T6: no E6h read on a Z80)
        call P5J_T6
        else
        in a,(0E6h)             ; timer (1.0 ms): after NEW2 the first read gives LD, once (the manual, p. 13). A
        endif
        ld b,a                  ; deadline passed sets op_fix (the fixed waits only)
ordy1:
op_s2:  in a,(FM_A)
        and 3
        ret z
        if LAB == 55            ; (PR5) the timebase (msx/equ.inc P5J_T6: no E6h read on a Z80)
        call P5J_T6
        else
        in a,(0E6h)
        endif
        sub b
        if LAB == 55            ; (PR5) the wait at the last poll (P5_RDY), the deadline (P5_FXR). (PR5b, D1) P5J_RDY: no
        call P5J_RDY            ; carry past 255 counts or a wrap of the 8-bit count, a threshold that the timebase's step
        else                    ; cannot jump (the probe's soft timer on a Z80 steps 7-28 counts a read: "cp 255" alone
        cp 255                  ; could miss it and never end)
        endif
        jr c,ordy1
        ld a,1
        ld (op_fix),a
        if LAB == 55
        ld (P5_FXR),a
        endif
        ret

oi_ms:                          ; (OR2) B steps of the system timer's high byte (E7h, 1.0 ms each: B-1 to B ms; at most
        if LAB == 55            ; (PR5) the timebase (msx/equ.inc P5J_T7: no E7h read on a Z80)
        call P5J_T7
        else
        in a,(0E7h)             ; 65,536 reads a step should the timer stand still). A, C and HL lost
        endif
        ld c,a
        ld hl,0
oms1:
        if LAB == 55            ; (PR5) the timebase (msx/equ.inc P5J_T7: no E7h read on a Z80)
        call P5J_T7
        else
        in a,(0E7h)
        endif
        cp c
        jr nz,oms2
        dec hl
        ld a,h
        or l
        jr nz,oms1
oms2:   djnz oi_ms
        ret

opl_init:
        ld a,i                  ; (interrupts off meanwhile: timer 1's flag asserts the OPL's IRQ, the interrupt
        push af                 ; routines know nothing of it, and opl_on moves fm_pc's ports in the search)
        di
        ld a,FAR16_BANK         ; (PW1) the OPL4 by its status, its ID and its timer (the proof), in attempts with the
        ld hl,pwd16             ;   reset's work by hand between them (msx/opl4/pwdet.asm x_pw_det, FAR16; op_s1, the
        call fx_far             ;   first status read, there): A = 2 an OPL4 (its ID right; its timers stopped, their
        ld b,a                  ;   flags and its IRQ reset; the watch armed if its proof never passed), 1 an answer at
        cp 2                    ;   C4h with a wrong ID (an OPL3 at C4h looked for), 0 C4h reading FFh (only an OPL3 at
        jr z,oi_f               ;   C0h-C3h looked for)
        or a
        jr z,oi_c0
oi_o3:
        call oi_tst             ; else an OPL3's FM at C4h-C7h by its timer 1 (opl_on 0: fm_pc's ports there)
        ld b,1
        ld a,c
        cp 0C0h                 ; IRQ and timer 1's flag: an OPL
        jr z,oi_f
oi_c0:
        ld a,1                  ; (S1e) else an OPL3 at C0h-C3h, a cartridge jumpered for the MSX-Audio's ports
        ld (op_fix),a           ;   (openMSX's OPL3Cartridge): opl_on 3 moves fm_pc's ports there (OR2: op_fix 1, an
        ld a,3                  ;   OPL3's status has no BUSY and C4h is not its)
        ld (opl_on),a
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
        call oi_set             ; (PW1) the registers (msx/opl4/pwdet.asm x_pw_tick's redo: oi_set, then oi_fm)
        ld a,(opl_on)           ; (TM2B) the OKI's phrases only with an OPL4 (opl_on 2, found by its ID above)
        cp 2
        jr nz,oi_fm
        push ix                 ; (S1c) its phrases into the wave RAM once (S1d: the RAM's size first, okiload.asm's
        ld ix,sfx_tab+8*03Eh    ;   oi_ram; msx/opl4/okiload.asm in FAR16: release 1.0.0's PCM, sfx_tab's rows)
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
        if V9K
        ld a,(sfx_qh)           ; (HW61) psg_mix is ok_qh here (msx/opl4/oki.asm ok_play): no old phrase of the ring plays when the watch or a
        else                    ; sound key writes the registers again amid a game
        ld a,0BFh               ; (the effects' PSG writes take the tune's mixer: no tune voice on the PSG)
        endif
        ld (psg_mix),a
        jp op_quiet
oi_set:
        ld de,0503h             ; 105h: NEW (the OPL3's mode) and NEW2 (the OPL4's wave part)
        call fm_w2
        ld de,0438h             ; 104h: bank 1's channels 0+3, 1+4, 2+5 as four-operator voices (S1d: the YM2203's)
        call fm_w2
        ld de,0403Fh            ; (OR2) a chip not reset (a flash cartridge's menu, a loader) may still sound: the FM's
        ld h,056h               ;   operators at TL 3Fh and RR 15, its keys off (both banks), then
        call fm_fill
        ld de,0800Fh
        ld h,096h
        call fm_fill
        ld de,0B000h
        ld h,0B9h
        call fm_fill
        ld a,(opl_on)           ;   with the FM at C4h-C7h (opl_on 1-2: an OPL4 even if its ID read failed) the wave
        dec a                   ;   part's test registers 00h-01h = 0 (p. 17: "left at 0 for normal operation"; the
        cp 2                    ;   reference never writes them), and every slot at TL 7Fh with level direct, then
        jr nc,oi_s3             ;   keyed off with DAMP (pp. 21-22: -96 dB in about 10.9 ms)
        ld de,00000h
        ld h,002h
        call wv_fill
        ld de,050FFh
        ld h,068h
        call wv_fill
        ld e,040h
        ld h,080h
        call wv_fill
oi_s3:
        ld a,(pw_rd)            ; 11-12 ms: the damp over, the FM's release (RR 15) too; (PW1) none in the watch's redo
        or a                    ;   (pw_rd 1: a chip that was not working sounded nothing)
        ld b,12
        call z,oi_ms
        ld a,(opl_on)
        dec a
        cp 2
        jr nc,oi_s4
        ld de,02000h            ; the reference's start-up: the wave part's registers 20h-F9h = 0 in order (each slot's
        ld h,0FAh               ;   F-number, octave, TL, key off, LFO, VIB, AR, D1R, DL, D2R, RC, RR, AM; F8h, F9h),
        call wv_fill            ;   then F8h always: the FM at -9 dB, the reset's value (msx/opl4/okiload.asm: 36h
        ld de,0F81Bh            ;   with the OKI's phrases in its RAM); F9h, the wave part at 0 dB; 02h = 10h (tones
        call wv_w               ;   384-511's headers at 200000h, the memory's access off)
        ld de,0F900h
        call wv_w
        ld de,00210h
        call wv_w
oi_s4:
        ld de,02000h            ; the FM by the manual, both banks: 20h-F5h = 0 (operators, F-numbers, keys, the
        ld h,0C0h               ;   waveforms) but C0h-C8h = 30h (CHA and CHB, the reset's: p. 38); 01h-03h (the test
        call fm_fill            ;   register, the timers), 08h and BDh = 0
        ld e,030h
        ld h,0C9h
        call fm_fill
        ld e,000h
        ld h,0F6h
        call fm_fill
        ld d,001h
        ld h,004h
        call fm_fill
        ld d,008h
        ld h,009h
        call fm_fill
        ld d,0BDh
        ld h,0BEh
        jp fm_fill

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
        if V9K                  ; (MN1) the V9990 edition's test builds: every tick, for the OPL4 monitor on the turbo R's
        ld a,FAR16_BANK         ;   own screen (msx/opl4/pwmon.asm mn_tick; x_pw_tick then runs the watch when armed);
        ld hl,pww16             ;   (m2rel) its release too, x_pw_tick reads pw_wt first: the path below is 6 bytes
        call fx_far             ;   longer, and the sound bank had 2 left before OP_PGT (97C8h)
        else
        ld a,(pw_wt)            ; (PW1) the watch of an OPL4 kept without its proof (msx/opl4/pwdet.asm x_pw_tick; FAR16
        or a                    ;   at A000h meanwhile, the music's bank mapped again by its next seek)
        jr z,ot0
        ld a,FAR16_BANK
        ld hl,pww16
        call fx_far
        endif
ot0:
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
        if LAB == 55            ; (PR5) the ticks counted (P5_TK; PR5b: P5J_TKC)
        call P5J_TKC
        endif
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
        if V9K
        jp sr_due               ; (HW61) an effect's ring filled meanwhile, if it is due (msx/sound.asm): up to 10 lines went by
        else
        ret
        endif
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
