; msx/isrfar.asm (included by msx/far2.asm since test70, msx/far.asm before): the interrupt routines'
; sources, in a far bank since test46 (the fixed code's room went to msx/vdp.asm's command rules):
; x_isr_copy puts the CPU's into RAM at boot (msx/isr.asm isr_install), where it runs (no cartridge
; read between a line match and the writes timed from it).
x_isr_copy:                     ; (init, this bank at A000h) the Z80's routine at ISR_RAM, or the R800's
        ld a,(cpu_r8)           ; at ISR8_AT with ISR_RAM a jump to it
        or a
        jr nz,xic_r8
        ld hl,isr_rom
        ld de,ISR_RAM
        ld bc,ISR_LEN
        ldir
        ld hl,sw_isr_rom        ; (cf4b) the switch's routine
        ld de,SW_RAM
        ld bc,SW_LEN
        ldir
        ld a,(is9958)
        or a
        jr nz,xic_tb            ; (TRB1: ret nz before)
        ld hl,ISR_RAM+is_gapx-isr_rom   ; V9938: the gap is cmd_stopg's, its copy right after the
        ld (hl),a                       ; routine (test48: the split's timed part all in RAM, no
        inc hl                          ; cartridge read, whatever wait states a cartridge adds)
        ld (hl),0CDh
        inc hl
        ld (hl),(ISR_RAM+ISR_LEN)&255
        inc hl
        ld (hl),(ISR_RAM+ISR_LEN)/256
        ld hl,cmd_stopg
        ld de,ISR_RAM+ISR_LEN
        ld bc,cmd_stop_end-cmd_stopg
        ldir
xic_tb:                         ; (TRB1) a Z80 turbo (TB_KIND, msx/cold_far.asm x_tb_detect): each routine's entry and
        ld a,(TB_KIND)          ; exit through a stub that runs it at the standard clock (msx/cold_far.asm x_tb_isr)
        and 3
        ret z
        ld a,FAR19_BANK
        ld hl,tb_isr19
        jp fx_far
xic_r8:
        ld hl,isr8_rom
        ld bc,ISR8_LEN
        ld a,(st_flags)         ; (the vertical maps: isr8v_rom, F4)
        rrca
        jr nc,xic8
        if V9K                  ; (m2e) the V9990 edition: isr8_rom on the vertical maps too (its V9K path writes the
        ld hl,isr8_rom          ; V9958's R#15 and R#19 only, for the sound's line); isr8v_rom's split would write R#1, R#2,
        ld bc,ISR8_LEN          ; R#8, R#17, R#23, port 9Bh and the palette every frame (m2c). The same six bytes; map 1
        else                    ; never comes here (st_flags bit 0)
        ld hl,isr8v_rom
        ld bc,ISR8V_LEN
        endif
xic8:
        ld de,ISR8_AT
        ldir
        ld a,0C3h
        ld (ISR_RAM),a
        ld hl,ISR8_AT
        ld (ISR_RAM+1),hl
        ret

; The interrupt routine, run from ISR_RAM (relative jumps only; calls into the fixed code banks).
; The split, robocop2's way on the user's MSX2 Hotbit (a real V9938 with the MSX Pico+; test44 showed
; a line flashing above the HUD while the scenery scrolled, and strokes in the scenery): FH at the
; end of display line 197 (R#19 SPLIT_R19Z against the line + R#23); SPLIT_GAP turns before any VDP
; write (that Hotbit lost writes made right after the read of S#1 that acknowledged FH, robocop2's
; SP_GAP); then the display off, written mid-line 199 (R#1 is taken near a line's start: blueMSX
; 186, openMSX 230, the ESE-VDP 344 VDP cycles after the line before's match), so that lines 200 on
; are blank; SPLIT_DLY turns, so that every later write lands past line 199's last pixel (R#2, R#23,
; R#26, R#27 and the palette act at once, mid-line: test88's vertical maps showed page 3 in the last
; 1-11 pixels of line 199 on the Expert, 59 % of the frames, the V9958 the strip's scroll or page 3
; in its last 10-29); then the sprites off, the strip's scroll (V9938 R#18; V9958 R#26, R#27 and no
; border mask) and its colours 8-15, all inside the blank; the display on again for line 202 or 203
; (the strip's black lines 200-202, the glyphs from 203). Measured in openMSX 21 (maps 2 and 3,
; 9,300 frames a VDP; the raster from the VBL's period; line/VDP cycle in the line: the active area
; 258-1282 at R#18 0, the R#1 latch at 144, R#18's shift moving both by 4 a pixel): the display off
; from 199/682 on the V9938 (199/634 on the V9958) when the interrupt comes at once, by 199/1120 at
; worst since F4b-1 (till then up to 200/202, past line 200's latch: a DI section of the main program
; held it up to 148 T-states); the sprites off from 200/148 (200/100), the scroll and page
; from 200/442 (200/394), the last colour by 202/976, the display on 202/358-202/1252, before line
; 203's latch (202/1512). Then an S#1 read takes a match that
; came meanwhile (the vertical maps: the strip's R#23 brought the split's own R#19 onto a line of the
; strip when the play field's R#23 was 47-50, or the effects' refill armed one there before x_pcm_split
; set a line already passed, and the routine ran a second time, blanking two of the glyphs' lines).
; The main program keeps interrupts off only around each port 99h pair or a register's select and
; access (vdp_cmd_go's 15 indirect writes run with them on; msx/vdp.asm vram_ati, vdp_busy: the split
; waited 69 T-states at most in 27,752 splits, F4b-1). The interrupt is taken, never polled: a real
; V9938 loses FH to some polls of S#1 (robocop2, 2026-10-24).
isr_rom:
        push af
        ld a,1
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a        ; R#15 = 1
        in a,(VDP_CTRL)         ; S#1 (the read acknowledges FH)
is_s1:
        rrca
        jr nc,is_nofh
        push bc
        push hl
is_gapx:                        ; (4 bytes, the gap after that read: no VDP write right after it. On
        ld b,SPLIT_GAP          ; the V9938 x_isr_copy puts "nop / call cmd_stopg" here: a running
is_gap:                         ; command stopped before the strip's R#18 0 (msx/vdp.asm) in a constant
        djnz is_gap             ; time, its first VDP write 32 us after the read and its register byte
        ld a,022h               ; 37; robocop2 saw this Hotbit lose writes closer than 21/29)
        out (VDP_CTRL),a
        ld a,080h+1
        out (VDP_CTRL),a        ; R#1: display off from line 200 (written mid-line 199)
        ld a,8
        out (VDP_CTRL),a
        ld a,080h+16
        out (VDP_CTRL),a        ; R#16 = 8: the colours into 8-15 whatever the pointer (the V9958's vertical
        ld b,SPLIT_DLY          ; list has no R#16, and the first split after isr_install comes before
is_dly:                         ; any VBL: test88 put the strip's colours into 0-7 there, the border
        djnz is_dly             ; yellow for the whole map); then the rest past line 199's last pixel
        ld a,02Ah
        out (VDP_CTRL),a
        ld a,080h+8
        out (VDP_CTRL),a        ; R#8: sprites off (TP kept)
        ld hl,split_list
        ld c,VDP_CTRL
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        ld c,VDP_PAL
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        ld a,062h
        out (VDP_CTRL),a
        ld a,080h+1
        out (VDP_CTRL),a        ; R#1: display on (the blank lines 200-201 or 202, the strip's black)
        call pcm_split_go       ; (the effects' refill, R#19 for their next line)
        ld a,1
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a        ; R#15 = 1 (cmd_stopg left 2)
        in a,(VDP_CTRL)         ; S#1: a match that came during the split acknowledged (its line's R#19 is
        ld b,SPLIT_GAP2         ; passed now: else the routine ran again); then SPLIT_GAP2 turns, so that
is_gp2:                         ; the next write (is_s0's R#15) comes 30 us after the read, its register
        djnz is_gp2             ; byte 35 (robocop2 saw the Hotbit lose writes closer than 21/29 us after
        xor a                   ; a read of S#1 that acknowledged FH)
        ld (r18_now),a          ; (V9938: the strip's R#18 written; the V9958's stays 0)
        jr is_s0
is_nofh:
        push bc
        push hl
is_s0:
        xor a
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a        ; R#15 = 0
        in a,(VDP_CTRL)         ; S#0 (acknowledges VBLANK)
        rlca
        call c,isr_vbl
        pop hl
        pop bc
        pop af
is_ei:
        ei
        reti
ISR_LEN:   equ $-isr_rom

; (cf4b) The switch's line interrupt routine (the Z80's), run from SW_RAM: ISR_RAM jumps there while the
; next line interrupt is the switch's (msx/isr.asm sw_arm). The read of S#1 takes FH; SW_GAP turns, so that
; R#5's first byte comes about 118 T-states (33 us) after it (the Hotbit's 21/29 us; LAB 6's 32-36 us), its
; register byte about 138; then the displaced line interrupt armed again (sw_rearm). Without FH (a VBL
; first: never expected) the displaced routine takes it.
sw_isr_rom:
        push af
        ld a,1
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a        ; R#15 = 1
        in a,(VDP_CTRL)         ; S#1 (the read acknowledges FH)
swi_s1:
        rrca
        jr nc,swi_nofh
        ld a,(CUR_R5)
        xor 028h
        push bc
        ld b,SW_GAP
swi_g:
        djnz swi_g
        out (VDP_CTRL),a
        ld a,080h+5
        out (VDP_CTRL),a        ; R#5: table B from here
        xor a
        ld (SW_DUE),a
        push hl
        call sw_rearm
        xor a
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a        ; R#15 = 0
        pop hl
        pop bc
        pop af
swi_ei:
        ei
        reti
swi_nofh:
        push hl
        call sw_rearm
        pop hl
        pop af
        jp ISR_RAM
SW_LEN:    equ $-sw_isr_rom
        if (ISR_RAM+ISR_LEN+cmd_stop_end-cmd_stopg > SW_RAM) | (SW_RAM+SW_LEN > 0D100h)
        error "msx/isrfar.asm: the switch's routine (SW_RAM) over the split's copies or past D0FFh"
        endif
        if (is_s1-isr_rom-11) | (is_ei-isr_rom-TB_SPEI) | (swi_s1-sw_isr_rom-11) | (swi_ei-sw_isr_rom-TB_SWEI) | (ISR_RAM+ISR_LEN > TB_RAM)
        error "msx/isrfar.asm: the Z80 turbo's stubs (msx/cold_far.asm x_tb_isr) no longer fit isr_rom or sw_isr_rom"
        endif

; The R800's interrupt routine, run from ISR8_AT (relative jumps; its absolute calls computed for
; there). On the R800 the S1990 holds any two accesses to ports 98h-9Bh at least 62 cycles (186 VDP
; ticks) apart (H5): the split's 24 writes take 4,464 ticks, nearly all of the 4,448 from line 199's
; last pixel to line 203's first. So the split is timed from its match, whatever the main program
; was doing: FH first comes at the end of display line 195 (R#19 SPLIT_R19E); the routine sets R#19
; for line 198 and waits for that match with the interrupts on and ISR_RAM's first bytes "pop hl /
; ret" (robocop2's sp_irq), which brings it back from the match's interrupt at once. Then its own
; delays (R800 cycles from RAM, inside one 256-byte page): R#8 (sprites off) past line 199's latch
; and before line 200's, the strip's scroll past line 199's last pixel, the colours before line
; 203's first pixel (measured in openMSX: docs/PORT_PLAN.md).
isr8_rom:
        push af
        if V9K                  ; (K3d) the V9990's interrupt (P#6 VI or HI) first: msx/v9k/v9boot.asm's dispatcher at
        in a,(066h)             ; V9_DISP, with AF pushed (the R800's routine is reached through ISR_RAM's head, which
        and 3                   ; this routine and the sound's use as a trampoline: the dispatcher stays out of it)
        jp nz,V9_DISP
        endif
        push bc
        push de
        push hl
        ld c,VDP_CTRL
        ld a,1
        out (c),a
        ld a,08Fh
        out (c),a               ; R#15 = 1
        in a,(c)                ; S#1 (the read acknowledges FH)
        rrca
        jr nc,i8_s0
        if V9K                  ; (TM2E) the V9990 edition's V9958 shows a still message: its first FH is the split's line
        call pcm_split_go       ; itself (SPLIT_R19E, msx/equ.inc) and the effects' refill comes at once. i8_wait's
        ld c,VDP_CTRL           ; interrupts-on wait (3 lines a frame) is gone: any interrupt ended it, the V9990's too,
        jr i8_s0                ; whose band then waited for this routine (docs/V9990_PLAN.md, TM2E)
        else
        ld a,SPLIT_R19-V9K*VIEW_Y
        out (c),a
        ld a,080h+19
        out (c),a               ; R#19: the split's line, 198
        call ISR8_AT+i8_wait-isr8_rom
        push af
        ld hl,0C3h+256*(ISR8_AT&0FFh)
        ld (ISR_RAM),hl         ; ("jp ISR8_AT" again)
        pop af
        jr nc,i8_late           ; (no match: the writes at once)
        ld b,DLY8A
i8d1:
        djnz i8d1
i8_late:
        if V9K == 0             ; (K3g) the V9990 edition's V9958 keeps the boot's message: the split's line and the effects' refill only
        ld a,02Ah
        out (c),a
        ld a,080h+8
        out (c),a               ; R#8: sprites off (from line 200)
        ld b,DLY8B
i8d2:
        djnz i8d2
        ld hl,split_list
        outi
        outi
        outi
        outi
        outi
        outi                    ; R#26, R#27, R#25 (the list's R#16 left out: the VBL leaves the
        inc hl                  ; palette's pointer at 8 on the R800, two accesses less)
        inc hl
        ld c,VDP_PAL
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        outi
        endif
        ld c,VDP_CTRL
        in a,(c)                ; S#1: the split's match acknowledged (R#15 still 1)
        call pcm_split_go       ; R#19: the effects' next line, else the next frame's first match
        ld c,VDP_CTRL
        endif
i8_s0:
        xor a
        out (c),a
        ld a,08Fh
        out (c),a               ; R#15 = 0
        in a,(c)                ; S#0 (acknowledges VBLANK)
        rlca
        call c,isr_vbl
        pop hl
        pop de
        pop bc
        pop af
        ei
        reti
i8_wait:                        ; the interrupts on until the split's match, whose interrupt returns from
        ld hl,0C9E1h            ; here with carry (ISR_RAM "pop hl / ret" meanwhile; the interrupt
        ld (ISR_RAM),hl         ; drops this loop's address); NC after ~5 lines without it
        ld b,0
        ld e,3
        scf
        ei
i8w1:
        djnz i8w1
        dec e
        jr nz,i8w1
        di
        or a
        ret
ISR8_LEN:  equ $-isr8_rom

; The vertical maps' R800 split (F4, docs/FULL_PORT_PLAN.md): the strip in page 3, so R#2 and R#23
; change too, and the play field's R#23 is the camera's. R#2 and R#23 cannot both land in line 199's
; few blank ticks (an access every 31 T-states on the R800), so line 200 is blank (the display off,
; written in line 199 after its own R#1 latch, on again for line 201: the strip's black line 1), and
; R#26 and R#27 go through port 9Bh (R#17 set before the wait: one access each, not two). From the
; match of line 198 (T-states, measured for isr8_rom: R#8 lands at 115-128): R#8, the display off,
; R#2's value, then past line 199's last pixel (228) R#2, R#23, R#26, R#27, the display on (by line
; 201's R#1 latch, 494) and the colours 8-15 (the last before line 203's glyphs, 969): 28 accesses
; back to back, paced by the S1990. An interrupt that came in vdp_issue's indirect writes (msx/
; vdp.asm vi_otir to vi_go) finds R#17 put back for its next register.
isr8v_rom:
        push af
        if V9K                  ; (K3d) the V9990's interrupt (P#6 VI or HI) first: msx/v9k/v9boot.asm's dispatcher at
        in a,(066h)             ; V9_DISP, with AF pushed (the R800's routine is reached through ISR_RAM's head, which
        and 3                   ; this routine and the sound's use as a trampoline: the dispatcher stays out of it)
        jp nz,V9_DISP
        endif
        push bc
        push de
        push hl
        ld c,VDP_CTRL
        ld a,1
        out (c),a
        ld a,08Fh
        out (c),a               ; R#15 = 1
        in a,(c)                ; S#1 (the read acknowledges FH)
        rrca
        jp nc,ISR8_AT+i8v_s0-isr8v_rom
        ld a,26
        out (c),a
        ld a,080h+17
        out (c),a               ; R#17 = 26, auto-increment: R#26 and R#27 through port 9Bh
        ld a,(r19_adj)
        add a,SPLIT_R19
        out (c),a
        ld a,080h+19
        out (c),a               ; R#19: the split's line, 198 (+ the play field's R#23)
        call ISR8_AT+i8v_wait-isr8v_rom
        push af
        ld hl,0C3h+256*(ISR8_AT&0FFh)
        ld (ISR_RAM),hl         ; ("jp ISR8_AT" again)
        pop af
        jr nc,i8v_late          ; (no match: the writes at once)
        ld b,DLY8A
i8vd1:
        djnz i8vd1
i8v_late:
        ld a,02Ah
        out (c),a
        ld a,080h+8
        out (c),a               ; R#8: sprites off (line 199's kept)
        ld a,022h
        out (c),a
        ld a,080h+1
        out (c),a               ; R#1: display off from line 200
        ld a,07Fh
        out (c),a
        ld b,DLY8V
i8vd2:
        djnz i8vd2
        ld a,080h+2
        out (c),a               ; R#2: page 3 (past line 199's last pixel)
        ld a,HUD_R23
        out (c),a
        ld a,080h+23
        out (c),a               ; R#23: the strip's line 244 on display line 200
        ld a,32
        out (VDP_IND),a         ; R#26: page 3 of the pair (SP2)
        xor a
        out (VDP_IND),a         ; R#27
        ld a,062h
        out (c),a
        ld a,080h+1
        out (c),a               ; R#1: display on from line 201
        ld hl,split_list+8      ; the colours 8-15 (the VBL left the palette's pointer at 8; the S1990
        ld bc,01000h+VDP_PAL    ; paces OTIR as it does OUTIs)
        otir
        ld c,VDP_CTRL
        in a,(c)                ; S#1: the split's match acknowledged (R#15 still 1)
        ld hl,8                 ; the interrupted PC in vdp_issue's indirect writes: R#17 back
        add hl,sp
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld de,vi_otir
        or a
        sbc hl,de
        jr c,i8v_r17
        ld de,vi_go+1-vi_otir
        sbc hl,de
        jr nc,i8v_r17
        ld hl,5
        add hl,sp
        ld a,46
        sub (hl)                ; 46 - its B: the next command register
        out (c),a
        ld a,080h+17
        out (c),a
i8v_r17:
        call pcm_split_go       ; R#19: a line already passed till the VBL (msx/sound.asm x_pcm_split)
        ld c,VDP_CTRL
        in a,(c)                ; S#1 again (R#15 still 1): a match the strip's R#23 brought onto line 203
                                ; (the play field's R#23 49) or the refill armed acknowledged (isr_rom's)
i8v_s0:
        xor a
        out (c),a
        ld a,08Fh
        out (c),a               ; R#15 = 0
        in a,(c)                ; S#0 (acknowledges VBLANK)
        rlca
        call c,isr_vbl
        pop hl
        pop de
        pop bc
        pop af
        ei
        reti
i8v_wait:                       ; (i8_wait's copy, for this routine's place)
        ld hl,0C9E1h
        ld (ISR_RAM),hl
        ld b,0
        ld e,3
        scf
        ei
i8vw1:
        djnz i8vw1
        dec e
        jr nz,i8vw1
        di
        or a
        ret
ISR8V_LEN: equ $-isr8v_rom
