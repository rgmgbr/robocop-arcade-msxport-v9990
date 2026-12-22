; msx/opl4/pwmon.asm (MN1, 2026-12-11; the V9990 edition's test builds only: V9K and V9_TESTID nonzero): the OPL4
; monitor on the turbo R's own screen. In this edition the V9958 keeps the boot's TEXT1 screen and nothing else writes
; it after the boot (tests/test_v9quiet.py), so it can show what the chip and the player hold while the game plays on
; the V9990 (docs/V9990_PLAN.md, test ROM 38): msx/v9k/v9boot.asm writes the labels at power-on, this the values.
; In FAR16 beside msx/opl4/pwdet.asm (at A000h, the sound's bank 3Fh at 8000h). Three ways in:
; - mn_tick (x_pw_tick, every opl_tick: msx/opl4/player.asm calls it every VBL in these builds; the interrupts on): the
;   tick's events (a request in mus_q, which op_cmd takes after this in the same tick; a phrase's start; op_fix set),
;   then every MN_DIV ticks one field of the screen (MN_NF fields: a round in about 3.6 s at 60 Hz). This code runs
;   from the cartridge's ROM, where the R800 is slow (test ROM 38's first build: 131 us a tick for the phrases' check,
;   about 700 us a field), so a tick without a phrase skips that check and a field comes every 8 ticks, not 4.
; - mn_init (x_pw_det's end, every snd_init's detection; the interrupts off): the log's INIT line.
; - mn_load (x_ok_load's end): the log's LOAD line.
; And three keys for a player whose music is missing (mn_key, EQ1).
; What this writes to the OPL4: slot 23's register 37h only (the write test: a slot never keyed on, its F-number's low
; bits). Its reads: wave registers (no 03h-06h: no memory access) and the status. No timer proof here: its interrupts
; off for up to 235 us every round would delay the V9990's line interrupts (the picture's bands) by up to 4 lines.
; The V9958: TEXT1, its name table at 0 (INITXT's), 40 columns; at 212 lines rows 25-26 show rows 0-1 again (kept
; blank), so the screen is rows 2-24. Each access sequence with the interrupts off (the effects' line interrupts write
; R#19 and read S#1, and the V9990's line interrupts must keep their lines), at most 7 accesses at a time (the R800
; waits 8 us at each: 56 us, as a register of a phrase's start in msx/opl4/oki.asm ok_ws).
; RAM: 6 bytes of release 1.0.0's music player, unused with an OPL (msx/sound.asm x_snd_tick runs that player only
; with opl_on 0, and this runs only from opl_tick); snd_init zeroes them. The log's next line and the start-ups' count
; live in the V9958's VRAM (MN_PTR, MN_CNT, between TEXT1's name table and its patterns; msx/v9k/v9boot.asm zeroes
; them at power-on); the time is the machine's clock (the RTC's block 0).

MN_PTR:  equ 0700h              ; the V9958's VRAM: the log's next line (0 to MN_LN-1)
MN_CNT:  equ 0701h              ;   the start-ups seen (the INIT lines)
MN_LOG:  equ 16                 ; the log's rows: 16-24
MN_LN:   equ 9
MN_DIV:  equ 8                  ; the ticks a field (MN_I's bits 2-0; mtk2's three rrca)
MN_P:    equ mus_fdt            ; 4 bytes (SNDR+7 to +10): each OKI slot's ok_cnt at the last tick
MN_I:    equ mus_cd             ; the ticks: bits 2-0 to the next field, bits 7-3 the field
MN_F:    equ mus_min            ; logged once: bit 0 op_fix set, 1 the write test failed, 3 the mix or mode registers off
                                ;   their values
MN_OK:   equ mus_on             ; msx/opl4/oki.asm's ok_cnt: each slot's VBLs to its phrase's end
MN_KB:   equ OPLR+11            ; channel 0's CH_KB (B0h as the player wrote it: key, block, F-number's high bits; 12 bytes a channel)
mn_tl:   equ OPLR+108           ; msx/opl4/player.asm's op_tl (each channel's carrier TL as the stream wrote it), op_acc
mn_acc:  equ OPLR+119           ;   (word), op_fade, op_lvl (pwdet.asm's pw_on, pw_tune, pw_fdt; okiload.asm's op_fix)
mn_fade: equ OPLR+123
mn_lvl:  equ OPLR+127
        if ((MN_OK & 0FFh) > 0F8h) | (MN_P != MN_OK+4) | (MN_I != SNDR+12) | (MN_F != SNDR+13) | (MN_P != SNDR+7) | (MN_DIV != 8)
        error "msx/opl4/pwmon.asm: MN_P, MN_OK, MN_I or MN_F off release 1.0.0's music bytes (msx/ram.inc), or MN_DIV not 8"
        endif

; --- the fields: each its VRAM address (row x 40 + column), then its items, 0 the end. An item: MI_RAM and an address
; (a RAM byte), MI_WV and a register (the wave part's, read back), MI_ST (the status, C4h), MI_WT (the write test: the
; value written, the value read back), MI_CLK (the clock, hh:mm:ss), MI_REG (no value: the mix and mode registers
; checked, a REGS line when one is off).
MI_RAM:  equ 1
MI_WV:   equ 2
MI_ST:   equ 3
MI_WT:   equ 4
MI_CLK:  equ 5
MI_REG:  equ 6

mn_ftab:
        dw mf_clk, mf_cha, mf_chb, mf_pla, mf_plb, mf_k0, mf_k1, mf_k2
        dw mf_clk, mf_t0, mf_t1, mf_t2, mf_pos
        dw mf_clk, mf_s0a, mf_s0b, mf_s0c, mf_s1a, mf_s1b, mf_s1c
        dw mf_clk, mf_s2a, mf_s2b, mf_s2c, mf_s3a, mf_s3b, mf_s3c
MN_NF:   equ ($-mn_ftab)/2
        if MN_NF > 31
        error "msx/opl4/pwmon.asm: more fields than MN_I's 5 bits"
        endif

mf_clk: dw 3*40+31
        db MI_CLK,0
mf_cha: dw 5*40+5               ; CHIP: 02h (the ID's 001 and 10h: 30h), F8h (36h with the phrases, else 1Bh), F9h (00h),
        db MI_WV,002h, MI_WV,0F8h, MI_WV,0F9h, MI_ST, MI_REG, 0   ; the status
mf_chb: dw 5*40+18              ; the write test (WR, RD), op_fix (FX)
        db MI_WT, MI_RAM
        dw op_fix
        db 0
mf_pla: dw 7*40+5               ; PLAY: opl_on, op_tune, op_on, op_fade
        db MI_RAM
        dw opl_on
        db MI_RAM
        dw pw_tune
        db MI_RAM
        dw pw_on
        db MI_RAM
        dw mn_fade
        db 0
mf_plb: dw 7*40+18              ; op_fdt, op_lvl, the black box (pw_bk), the boot's attempts (pw_boot)
        db MI_RAM
        dw pw_fdt
        db MI_RAM
        dw mn_lvl
        db MI_RAM
        dw pw_bk
        db MI_RAM
        dw pw_boot
        db 0
mf_k0:  dw 8*40+5               ; KEY: channels 0-8's CH_KB
        db MI_RAM
        dw MN_KB
        db MI_RAM
        dw MN_KB+12
        db MI_RAM
        dw MN_KB+24
        db 0
mf_k1:  dw 8*40+18
        db MI_RAM
        dw MN_KB+36
        db MI_RAM
        dw MN_KB+48
        db MI_RAM
        dw MN_KB+60
        db 0
mf_k2:  dw 8*40+31
        db MI_RAM
        dw MN_KB+72
        db MI_RAM
        dw MN_KB+84
        db MI_RAM
        dw MN_KB+96
        db 0
mf_t0:  dw 9*40+5               ; TL: channels 0-8's op_tl
        db MI_RAM
        dw mn_tl
        db MI_RAM
        dw mn_tl+1
        db MI_RAM
        dw mn_tl+2
        db 0
mf_t1:  dw 9*40+18
        db MI_RAM
        dw mn_tl+3
        db MI_RAM
        dw mn_tl+4
        db MI_RAM
        dw mn_tl+5
        db 0
mf_t2:  dw 9*40+31
        db MI_RAM
        dw mn_tl+6
        db MI_RAM
        dw mn_tl+7
        db MI_RAM
        dw mn_tl+8
        db 0
mf_pos: dw 10*40+5              ; POS: channel 0's stream position (CH_POS, a word), op_acc (a word)
        db MI_RAM
        dw OPLR+1
        db MI_RAM
        dw OPLR
        db MI_RAM
        dw mn_acc+1
        db MI_RAM
        dw mn_acc
        db 0
mf_s0a: dw 12*40+5              ; S0-S3: each slot's TN (08h), FN (20h), OC (38h), TL (50h); KY (68h), LF (80h), AR (98h),
        db MI_WV,008h, MI_WV,020h, MI_WV,038h, MI_WV,050h, 0   ; DL (B0h); RR (C8h), AM (E0h) and its ok_cnt (CT)
mf_s0b: dw 12*40+18
        db MI_WV,068h, MI_WV,080h, MI_WV,098h, MI_WV,0B0h, 0
mf_s0c: dw 12*40+31
        db MI_WV,0C8h, MI_WV,0E0h, MI_RAM
        dw MN_OK
        db 0
mf_s1a: dw 13*40+5
        db MI_WV,009h, MI_WV,021h, MI_WV,039h, MI_WV,051h, 0
mf_s1b: dw 13*40+18
        db MI_WV,069h, MI_WV,081h, MI_WV,099h, MI_WV,0B1h, 0
mf_s1c: dw 13*40+31
        db MI_WV,0C9h, MI_WV,0E1h, MI_RAM
        dw MN_OK+1
        db 0
mf_s2a: dw 14*40+5
        db MI_WV,00Ah, MI_WV,022h, MI_WV,03Ah, MI_WV,052h, 0
mf_s2b: dw 14*40+18
        db MI_WV,06Ah, MI_WV,082h, MI_WV,09Ah, MI_WV,0B2h, 0
mf_s2c: dw 14*40+31
        db MI_WV,0CAh, MI_WV,0E2h, MI_RAM
        dw MN_OK+2
        db 0
mf_s3a: dw 15*40+5
        db MI_WV,00Bh, MI_WV,023h, MI_WV,03Bh, MI_WV,053h, 0
mf_s3b: dw 15*40+18
        db MI_WV,06Bh, MI_WV,083h, MI_WV,09Bh, MI_WV,0B3h, 0
mf_s3c: dw 15*40+31
        db MI_WV,0CBh, MI_WV,0E3h, MI_RAM
        dw MN_OK+3
        db 0

mn_nini: db "INIT"              ; the log's names
mn_nld:  db "LOAD"
mn_ntun: db "TUNE"
mn_nphr: db "PHRS"
mn_nfix: db "FIX!"
mn_nwr:  db "WRIT"
mn_nreg: db "REGS"
mn_nk1:  db "KEY1"
mn_nk2:  db "KEY2"
mn_nk3:  db "KEY3"

; --- the tick ---------------------------------------------------------------------------------------------------------
mn_tick:                        ; (x_pw_tick, every opl_tick, the interrupts on) the tick's events, then a field
        ld a,(mus_q)            ; a request (a tune 1-10, the fade, the stop): TUNE, the request, op_tune, op_on, op_fade
        or a
        jr z,mtk0
        ld de,mn_ntun
        call mn_lnew
        ld a,(mus_q)
        call mn_h1
        ld a,(pw_tune)
        call mn_h1
        ld a,(pw_on)
        call mn_h1
        ld a,(mn_fade)
        call mn_h1
mtk0:   ld hl,MN_OK             ; the phrases' starts (mn_ph) only while a slot's ok_cnt or its last tick's value is
        ld a,(hl)               ;   nonzero (MN_P right after MN_OK: 8 bytes in one page)
        inc l
        or (hl)
        inc l
        or (hl)
        inc l
        or (hl)
        inc l
        or (hl)
        inc l
        or (hl)
        inc l
        or (hl)
        inc l
        or (hl)
        call nz,mn_ph
        ld hl,MN_F              ; op_fix set (a BUSY deadline passed since the start-up): FIX!, the status; once
        ld a,(op_fix)
        or a
        jr nz,mtk1
        res 0,(hl)
        jr mtk2
mtk1:   bit 0,(hl)
        jr nz,mtk2
        set 0,(hl)
        ld de,mn_nfix
        call mn_lnew
        in a,(0C4h)
        call mn_h1
mtk2:   ld hl,MN_I              ; a field every MN_DIV ticks
        inc (hl)
        ld a,(hl)
        and 3
        cp 2
        jp z,mn_key             ; (EQ1) and between two of them, every 4th tick, the sound keys
        ld a,(hl)
        and MN_DIV-1
        ret nz
        ld a,(hl)
        rrca
        rrca
        rrca
        and 01Fh
        cp MN_NF
        jr c,mtk3
        ld (hl),0               ; (the round again: field 0 now, field 1 MN_DIV ticks later)
        xor a
mtk3:   add a,a
        ld e,a
        ld d,0
        ld hl,mn_ftab
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        push de
        pop ix                  ; IX -> the field
        ld l,(ix+0)
        ld h,(ix+1)             ; HL = its VRAM address
        inc ix
        inc ix
mtk4:   ld a,(ix+0)
        inc ix
        or a
        ret z
        call mn_item
        jr mtk4

mn_item:                        ; A = an item (IX past its kind): its values at VRAM HL, HL past them, IX past the item
        dec a
        jr nz,mni2
        ld e,(ix+0)             ; MI_RAM: a RAM byte
        ld d,(ix+1)
        inc ix
        inc ix
        ld a,(de)
        jp mn_h1
mni2:   dec a
        jr nz,mni3
        ld a,(ix+0)             ; MI_WV: a wave register
        inc ix
        call mn_wv
        jp mn_h1
mni3:   dec a
        jr nz,mni4
        in a,(0C4h)             ; MI_ST: the status
        jp mn_h1
mni4:   dec a
        jr nz,mni5
        in a,(0E6h)             ; MI_WT: a changing value (the system timer's low byte), bit 0 clear, into slot 23's
        and 0FEh                ;   register 37h (its F-number's low bits, its tone's bit 8: never keyed on, silent), read
        ld c,a                  ;   back; a failure: WRIT, the value written, the value read; once till one passes
        ld e,a
        ld d,037h
        call okl_wr
        ld a,037h
        call mn_wv
        ld b,a
        ld a,c
        call mn_h1
        ld a,b
        call mn_h1
        ld a,b                  ; (A: the value read, for the line)
        cp c
        ld b,2                  ; (MN_F's bit 1)
        ld de,mn_nwr
        jr mn_fail
mni5:   dec a
        jp z,mn_tim             ; MI_CLK: the clock
        ld a,(opl_on)           ; MI_REG: with an OPL4's wave part (opl_on bits 1-0 = 2), 02h 30h (the ID's 001, the
        and 3                   ;   headers at 200000h, the memory's access off), F8h 36h with the phrases in the wave
        cp 2                    ;   RAM (opl_on 6 on) else 1Bh, F9h 00h; else REGS: 02h, F8h, F9h, opl_on; once till they
        ret nz                  ;   are right again
        push hl
        ld a,002h
        call mn_wv
        ld b,a
        ld a,0F8h
        call mn_wv
        ld c,a
        ld a,0F9h
        call mn_wv
        ld d,a
        ld e,OPL_MIX            ; (LV1) x_ok_load's F8h
        ld a,(opl_on)
        cp 6
        jr nc,mni7
        ld e,01Bh
mni7:   ld a,b
        cp 030h
        jr nz,mni8
        ld a,c
        cp e
        jr nz,mni8
        ld a,d
        or a
mni8:   ld hl,MN_F
        jr nz,mni9
        res 3,(hl)
        pop hl
        ret
mni9:   bit 3,(hl)
        set 3,(hl)
        jr nz,mni10
        push de
        push bc
        ld de,mn_nreg
        call mn_lnew
        pop bc
        pop de
        ld a,b
        call mn_h1
        ld a,c
        call mn_h1
        ld a,d
        call mn_h1
        ld a,(opl_on)
        call mn_h1
mni10:  pop hl
        ret

mn_fail:                        ; Z: passed (MN_F's bit B cleared); NZ: failed: a line named DE with C, A and the status,
        push hl                 ;   once till a pass (HL kept)
        ld hl,MN_F
        jr nz,mfl1
        ld a,b
        cpl
        and (hl)
        ld (hl),a
        pop hl
        ret
mfl1:   push af                 ; (A: the second value)
        ld a,b
        and (hl)
        jr nz,mfl2
        ld a,b
        or (hl)
        ld (hl),a
        call mn_lnew
        ld a,c
        call mn_h1
        pop af
        call mn_h1
        in a,(0C4h)
        call mn_h1
        pop hl
        ret
mfl2:   pop af
        pop hl
        ret

mn_ph:                          ; each OKI slot's ok_cnt against the last tick's less 1 (ok_tick counts it down once a
        ld c,0                  ;   tick, after this): any other nonzero value is a phrase's start (PHRS)
mph1:   ld hl,MN_P
        ld a,l
        add a,c
        ld l,a
        ld a,(hl)               ; the last tick's
        or a
        jr z,mph2
        dec a
mph2:   ld b,a
        ld de,MN_OK
        ld a,e
        add a,c
        ld e,a
        ld a,(de)               ; now
        ld (hl),a
        cp b
        jr z,mph3
        or a
        jr z,mph3
        push bc
        call mn_lph
        pop bc
mph3:   inc c
        ld a,c
        cp 4
        jr c,mph1
        ret

mn_lph:                         ; C = a slot whose phrase started: its header's load (LD, status bit 1) awaited for 103
        in a,(0E6h)             ;   counts of the system timer at most (403 us; about 290 us on a real OPL4), then PHRS:
        ld b,a                  ;   the slot, its TN (08h), TL (50h), KY (68h), AR (98h), DL (B0h) and RR (C8h) registers
mlp1:   in a,(0C4h)             ;   as read back, and the status
        and 2
        jr z,mlp2
        in a,(0E6h)
        sub b
        cp 103
        jr c,mlp1
mlp2:   ld de,mn_nphr
        call mn_lnew
        ld a,c
        call mn_h1
        ld a,008h
        call mlp_r
        ld a,050h
        call mlp_r
        ld a,068h
        call mlp_r
        ld a,098h
        call mlp_r
        ld a,0B0h
        call mlp_r
        ld a,0C8h
        call mlp_r
        in a,(0C4h)
        jp mn_h1
mlp_r:  add a,c                 ; the slot's register A, read back, shown
        call mn_wv
        jp mn_h1

; --- the sound keys (EQ1, 2026-12-21) -------------------------------------------------------------------------------
; For a player with an OPL4 whose music is missing: three things to try at that very moment, one at a time, the least first. Each tells something else, and
; leaves its line in the log: KEY1 to KEY3, F8h read back after it, op_tune, op_on.
; F1: a sound of the wave part at full level (his gun's draw, $4A): is the whole chip silent, or the music alone?
; F2: the FM's mix a step (3 dB) louder: F8h 1Bh (the game's, -9 dB), 12h, 09h, 00h, and 1Bh again. The next start-up of the sound puts 1Bh back.
; F3: the chip set up from nothing: 105h off and on again, then every register of both parts as at the power-on, and the tune from its start. Its memory
; keeps the phrases.
MN_KSH:  equ 04Ah               ; (F1's)
mn_key: ld a,i                  ; (every 4th tick) the keyboard's row 6: F1, F2, F3 are bits 5-7, 0 down. The main program reads its own rows with
        push af                 ; the interrupts off from the select to the read (msx/hud.asm kb_row): the row it had selected is put back
        di
        in a,(0AAh)
        ld b,a
        and 0F0h
        or 6
        out (0AAh),a
        in a,(0A9h)
        ld c,a
        ld a,b
        out (0AAh),a
        pop af
        jp po,mky1
        ei
mky1:   ld a,c
        cpl
        and 0E0h
        ld c,a                  ; C = those down now
        ld hl,MN_F              ; (its bits 7-5: those down at the last look)
        ld b,(hl)
        ld a,b
        and 01Fh
        or c
        ld (hl),a
        ld a,b
        cpl
        and c
        ret z                   ; none has gone down since
        ld c,a
        ld a,(opl_on)           ; an OPL4's alone
        and 3
        cp 2
        ret nz
        bit 5,c
        call nz,mn_k1
        bit 6,c
        call nz,mn_k2
        bit 7,c
        ret z
        ld a,(opl_on)           ; F3. pw_set leaves the wave part's registers alone once opl_on tells the memory's size too (its bits 6-2): 2 meanwhile
        push af
        call pwd_clr
        ld a,2
        ld (opl_on),a
        call pw_set
        pop af
        ld (opl_on),a
        call pw_fm
        ld a,(mus_q)            ; the tune's own request, as the watch's (msx/opl4/pwdet.asm pwt_pf): not with one waiting, no tune, or a fade
        ld b,a
        ld a,(pw_fdt)
        or b
        jr nz,mnk3a
        ld a,(pw_on)
        or a
        jr z,mnk3a
        ld a,(pw_tune)
        inc a
        ld (mus_q),a
mnk3a:  ld de,mn_nk3
        jr mn_kl
mn_k1:  ld a,(sfx_qt)           ; F1: msx/isr.asm sfx's way into the requests' ring (a full one drops it). C kept
        ld l,a
        inc a
        and 7
        ld b,a
        ld a,(sfx_qh)
        cp b
        jr z,mnk1x
        ld h,0
        ld de,sfx_qb
        add hl,de
        ld (hl),MN_KSH
        ld a,b
        ld (sfx_qt),a
mnk1x:  ld de,mn_nk1
        jr mn_kl
mn_k2:  ld a,0F8h               ; F2. C kept
        call mn_wv
        sub 009h
        jr nc,mnk2a
        ld a,01Bh
mnk2a:  ld e,a
        ld d,0F8h
        call okl_wr
        ld de,mn_nk2
mn_kl:  call mn_lnew            ; DE = its name: the log's line (BC kept)
        ld a,0F8h
        call mn_wv
        call mn_h1
        ld a,(pw_tune)
        call mn_h1
        ld a,(pw_on)
        jp mn_h1

; --- the start-up's lines -------------------------------------------------------------------------------------------
mn_init:                        ; (x_pw_det's end, the interrupts off; C = its outcome: 2 an OPL4, 1 an answer with a
        push bc                 ;   wrong ID, 0 C4h read FFh) INIT: the outcome, the attempts (PD_N), the first failure's
        ld hl,MN_CNT            ;   kind (PD_K), op_fix, the black box (pw_bk), the watch (pw_wt), the start-ups so far.
        call mn_vrd             ;   A = C
        inc a
        push af
        call mn_vwr
        ld de,mn_nini
        call mn_lnew
        ld a,c
        call mn_h1
        ld a,(PD_N)
        call mn_h1
        ld a,(PD_K)
        call mn_h1
        ld a,(op_fix)
        call mn_h1
        ld a,(pw_bk)
        call mn_h1
        ld a,(pw_wt)
        call mn_h1
        pop af
        call mn_h1
        pop bc
        ld a,c
        ret

mn_load:                        ; (x_ok_load's end, the memory's access off) LOAD: opl_on (bits 6-2 the wave RAM in 128
        ld de,mn_nld            ;   KiB blocks), the black box (bit 5: the signature read back wrong), op_fix, and 02h,
        call mn_lnew            ;   F8h, F9h read back
        ld a,(opl_on)
        call mn_h1
        ld a,(pw_bk)
        call mn_h1
        ld a,(op_fix)
        call mn_h1
        ld a,002h
        call mn_wv
        call mn_h1
        ld a,0F8h
        call mn_wv
        call mn_h1
        ld a,0F9h
        call mn_wv
        jp mn_h1

; --- the log --------------------------------------------------------------------------------------------------------
mn_lnew:                        ; DE -> a 4-letter name: the log's next line (the marker '>' moved to it), the clock's
        push bc                 ;   time, the name, its values' columns blanked; HL = its first value's VRAM address
        push de                 ;   (BC kept)
        ld hl,MN_PTR
        call mn_vrd             ; A = the line to write
        cp MN_LN
        jr c,mln1
        xor a
mln1:   ld c,a
        or a                    ; the line before's marker off
        jr nz,mln2
        ld a,MN_LN
mln2:   dec a
        call mn_lrow
        ld a,' '
        call mn_vwr
        ld a,c                  ; the next line
        inc a
        cp MN_LN
        jr c,mln3
        xor a
mln3:   ld hl,MN_PTR
        call mn_vwr
        ld a,c
        call mn_lrow
        ld a,'>'
        call mn_vwr
        inc hl
        call mn_tim
        pop de
        call mn_s4
        push hl
        ld c,6                  ; the values' 24 columns blanked, 4 at a time
mln4:   ld a,i
        push af
        di
        call mn_va
        ld b,4
        ld a,' '
mln5:   out (098h),a
        djnz mln5
        pop af
        jp po,mln6
        ei
mln6:   ld de,4
        add hl,de
        dec c
        jr nz,mln4
        pop hl
        pop bc
        ret

mn_lrow:                        ; HL = the log's line A's VRAM address (its column 0; the name table at 0)
        add a,MN_LOG
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        push de
        ld d,h
        ld e,l
        add hl,hl
        add hl,hl
        add hl,de
        pop de
        ret

mn_s4:                          ; DE's 4 letters and a space at VRAM HL, HL past them (BC kept)
        push bc
        ld a,i
        push af
        di
        call mn_va
        ld b,4
ms41:   ld a,(de)
        out (098h),a
        inc de
        inc hl
        djnz ms41
        ld a,' '
        out (098h),a
        inc hl
        pop af
        pop bc
        ret po
        ei
        ret

; --- the clock: the RTC (ports B4h-B5h, its block 0: 1 s, 10 s, 1 min, 10 min, 1 h, 10 h in registers 0-5) --------------
mn_tim:                         ; the time "hh:mm:ss " at VRAM HL, HL past it (BC, DE lost)
        call mn_clk
        ld e,':'
        ld a,b
        call mn_hx
        ld a,c
        call mn_hx
        ld a,d
        jp mn_h1
mn_clk:                         ; B = the hours, C = the minutes, D = the seconds, BCD (the mode register 08h: its count
        ld a,0Dh                ;   on, the alarm off, block 0; nothing else in the game uses the RTC). A, E lost
        out (0B4h),a
        call okl_dl
        ld a,08h
        out (0B5h),a
        call okl_dl
        ld e,5
        call mck2
        and 03Fh                ; (the 10 hours' bit 1: PM in a 12-hour mode)
        ld b,a
        call mck2
        ld c,a
        call mck2
        ld d,a
        ret
mck2:   call mck1               ; A = register E x 16 + register E-1, E 2 lower (D lost)
        rlca
        rlca
        rlca
        rlca
        ld d,a
        call mck1
        or d
        ret
mck1:   ld a,e                  ; A = register E's 4 bits, E 1 lower
        out (0B4h),a
        call okl_dl
        in a,(0B5h)
        and 0Fh
        dec e
        jp okl_dl

; --- the V9958's VRAM and the OPL4's reads ----------------------------------------------------------------------------
mn_h1:  ld e,' '                ; A as two hex digits and a space at VRAM HL, HL past them (BC, D kept; E a space)
mn_hx:                          ; A as two hex digits and E (BC, DE kept), the interrupts off meanwhile, as they were after
        push bc
        ld c,a
        ld a,i
        push af
        di
        call mn_va
        ld a,c
        call mn_hex
        ld a,e
        out (098h),a
        inc hl
        inc hl
        inc hl
        pop af
        pop bc
        ret po
        ei
        ret
mn_hex: push af                 ; A's two hex digits to the VRAM (its address set)
        rrca
        rrca
        rrca
        rrca
        call mn_nib
        pop af
mn_nib: and 0Fh
        add a,090h
        daa
        adc a,040h
        daa
        out (098h),a
        ret

mn_vwr:                         ; A to VRAM HL (BC, HL kept; the interrupts off meanwhile, as they were after)
        push bc
        ld b,a
        ld a,i
        push af
        di
        call mn_va
        ld a,b
        out (098h),a
        pop af
        pop bc
        ret po
        ei
        ret
mn_vrd:                         ; A = VRAM HL's byte (BC, HL kept; the interrupts off meanwhile, as they were after)
        push bc
        ld a,i
        push af
        di
        ld a,l
        out (099h),a
        ld a,h
        and 03Fh                ; (bit 6 clear: a read)
        out (099h),a
        in a,(098h)             ; (the R800 waits 8 us before it: the V9958's read-ahead is done)
        ld b,a
        pop af
        ld a,b
        pop bc
        ret po
        ei
        ret
mn_va:  ld a,l                  ; the V9958's VRAM write address HL (under 4000h: R#14 0, as INITXT left it). A lost
        out (099h),a
        ld a,h
        and 03Fh
        or 040h
        out (099h),a
        ret

mn_wv:                          ; A = the wave part's register A: BUSY polled before the select and the read (okl_bz: a
        push de                 ;   deadline passed sets op_fix, as the game's own accesses do). BC, DE, HL kept
        ld d,a
        call okl_bz
        ld a,d
        out (07Eh),a
        call okl_dl
        call okl_bz
        in a,(07Fh)
        call okl_dl
        pop de
        ret
