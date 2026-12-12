; msx/v9k/v9rset.asm (m2a, 2026-12-12): the V9990 renderer's set-up, moved out of page 0 (msx/v9k/v9r.asm, K3c-TM3B;
; msx/v9k/v9ovf.asm's ovf_round and hy_zero, K4c-K4d) into FAR30 (included at the end of msx/v9k/v9boot.asm), so that
; page 0 keeps 1.5 KB for map 2. It runs once a power-on, a front's end or a round's start, never in a picture:
; page 0's jump table sends v9_init (0100h), v9_round (0109h) and v9_stop (010Ch) here (FAR_AT+18, +21, +27), and
; their only callers are FAR30's (vb_init, v9b_isr, v9b_over), so FAR30 is at A000h. Page 0's routines through its
; jump table (msx/v9k/v9rjt.inc). The code is page 0's, moved as it was (st_load stays there: its 1,312 keys' loop
; in RAM, as the set-up's time was).

lmmm_t: equ v9lmmm             ; (K3f) LMMM's constant registers (msx/game.asm)

v9s_init:                        ; power-on (interrupts off): P1, the palettes, map 1's patterns, the display off. (TM3B)
        call rs_copy            ; (m2a) blob_up and sat_hide into page 0 (OVL0), as fast as before
        xor a                   ; The soft reset (P#7, at power-on only), P#F 0 and the nibble swap table come first, from
        ld (rmph),a             ; msx/v9k/v9boot.asm vb_init (the renderer's room). (K4c) cell_send uploads the sprites'
        call hy_zero            ; cells (no remap). (K4d) the crowds' counts from power-on
        call v9s_stop
        ld hl,rg_p1
        ld a,6
        out (V9_SEL),a
        ld bc,23*256+V9_REG
        otir
        ld a,(sh_8)
        ld (cur8),a
        ld a,HEAD
        call map8
        ld a,14                 ; (TM3B) the round's palette: 192 bytes from R#14 0 at once with the display off (rg_p1),
        out (V9_SEL),a          ; as the reference game loads its palette at power-on (TM3A), not 3 bytes a line in the
        xor a                   ; horizontal blanks (TM2A's bw_run)
        out (V9_REG),a
        ld hl,08000h+V9_PAL
        ld bc,192*256+V9_PALP
        otir
        ld hl,08000h+V9_SW_BLANK        ; the swaps' runs into RAM (the interrupt maps no bank)
        ld de,SWRAM
        ld bc,V9_GLYPH-V9_SW_BLANK
        ldir
        ld a,V9C1_BANK
        ld (cblob),a
        if V9_NCBLOB > 1
        ld a,V9C2_BANK
        ld (cblob+1),a
        endif
        if V9_NCBLOB > 2
        ld a,V9C3_BANK
        ld (cblob+2),a
        endif
        if V9_NCBLOB > 3
        ld a,V9C4_BANK          ; (K3p) the fourth blob (cells 1,536 on: K3o's flash put the car's cells there, unmapped)
        ld (cblob+3),a
        endif
                                ; (m2a) cblob holds 16 (msx/v9k/v9ram.inc): blobs 5-16 when there are
        if V9_NCBLOB > 4
        ld a,V9C5_BANK
        ld (cblob+4),a
        endif
        if V9_NCBLOB > 5
        ld a,V9C6_BANK
        ld (cblob+5),a
        endif
        if V9_NCBLOB > 6
        ld a,V9C7_BANK
        ld (cblob+6),a
        endif
        if V9_NCBLOB > 7
        ld a,V9C8_BANK
        ld (cblob+7),a
        endif
        if V9_NCBLOB > 8
        ld a,V9C9_BANK
        ld (cblob+8),a
        endif
        if V9_NCBLOB > 9
        ld a,V9C10_BANK
        ld (cblob+9),a
        endif
        if V9_NCBLOB > 10
        ld a,V9C11_BANK
        ld (cblob+10),a
        endif
        if V9_NCBLOB > 11
        ld a,V9C12_BANK
        ld (cblob+11),a
        endif
        if V9_NCBLOB > 12
        ld a,V9C13_BANK
        ld (cblob+12),a
        endif
        if V9_NCBLOB > 13
        ld a,V9C14_BANK
        ld (cblob+13),a
        endif
        if V9_NCBLOB > 14
        ld a,V9C15_BANK
        ld (cblob+14),a
        endif
        if V9_NCBLOB > 15
        ld a,V9C16_BANK
        ld (cblob+15),a
        endif
        if V9_NCBLOB > 16
        error "msx/v9k/v9rset.asm: more than 16 cell blobs (cblob)"
        endif
        ld a,V9P_BANK+V9_FA_B   ; layer A's patterns at 00000h, B's at 40000h
        ld bc,V9_FA_N
        ld e,0
        call blob_up
        ld a,V9P_BANK+V9_BA_B
        ld bc,V9_BA_N
        ld e,4
        call blob_up
        call sat_hide
        ld hl,lmmm_t            ; (K3f) LMMM's constant registers, then the store
        ld de,CMDB
        ld bc,21
        ldir
        call r0_stload
        ld a,(cur8)
        jp map8

v9s_stop:                        ; (restart, interrupts off) the V9990's interrupts off, no picture waiting
        ld a,9
        out (V9_SEL),a
        xor a
        out (V9_REG),a
        ld a,7
        out (V9_INT),a
        xor a
        ld (v9_ready),a
        ret

v9s_round:                       ; (isr_install, interrupts off; K3v: msx/v9k/v9boot.asm v9b_rclr cleared its state first) the round's first picture: the cache empty, the
        call rs_copy            ; (m2a) sat_hide into page 0 (OVL0)
        ld a,(sh_8)
        ld (cur8),a
        call r0_camregs
        call r0_objcar            ; (K3p) the police car's band from the round's first frame (the street shown)
        ld a,(car_nx)
        ld (car_on),a
        call ovf_round          ; (K4c) the scene's colours, no object in layer A
        ld a,1                  ; (K3i) cols_queue runs whatever the camera
        ld (cq_more),a
        ld a,16                 ; every window column of both layers now (5 a pass)
vr1:    push af
        call r0_colsq
        call r0_colsw
        pop af
        dec a
        jr nz,vr1
        call sat_hide
        ld hl,nxreg
        call r0_scrollw
        ld a,(cur8)
        call map8
        ld a,8                  ; (K3p) the display off until the round's first picture: the arcade shows black before
        out (V9_SEL),a          ; it (MAME on the port's keys: ticks 0-1 black, the street from tick 2), where the
        ld a,002h               ; V9990 showed the bare street for about 2.3 s (T13); the backdrop black meanwhile
        out (V9_REG),a          ; (R#15: bank 1's entry 1, black in every band; bank 0's entry 0 is a grey)
        ld (v9_r8),a            ; (TM3B) R#8 as written: v9_irq writes R#8 and R#15 only when they change
        ld a,15
        out (V9_SEL),a
        ld a,17
        out (V9_REG),a
        ld (v9_r15),a           ; (TM1) R#15 kept in RAM: msx/v9k/v9boot.asm v9b_open reads no register back
        ld a,V9_IL_BLK          ; (TM2A) the blank's line interrupt first
        call r0_setil
        ld a,12
        out (V9_SEL),a
        xor a
        out (V9_REG),a          ; R#12 IX 0
        ld a,7
        out (V9_INT),a
        ld a,9
        out (V9_SEL),a
        ld a,3
        out (V9_REG),a          ; R#9: IEV and IEH
        ret

rg_p1:  db 05h,0,02h,0,0,0,0,1,0,0,0, V9_SCROLL_Y&255,V9_SCROLL_Y/256,0,0, V9_SCROLL_YB&255,V9_SCROLL_YB/256,0,0, 0Ch,0,0,0
                                ; R#6-R#28: P1 (512 wide, 4 bits), the display off, sprites on, 512 KiB, the
                                ; interrupts off, R#13 layer A bank 1 and B bank 0, the scrolls, R#25 the window 30000h

; --- (K4c, K4d) from msx/v9k/v9ovf.asm
ovf_round:
        xor a
        ld (ovn_new),a
        ld (ovn_old),a
        ld (cv_set),a
        ld (rmph),a
        ld (nobj),a
        ld (rslot),a
        ld hl,HYS               ; (K4d) the hysteresis's table empty (its counts run from power-on: hy_zero)
        ld b,8*HY_N
orr2:   ld (hl),0
        inc hl
        djnz orr2
        ld hl,OVL0
        ld (ovl_new),hl
        ld hl,OVL1
        ld (ovl_old),hl
        ld hl,lmmm_t
        ld de,CMD2
        ld bc,21
        ldir
        ld a,0FFh
        ld (scn_cur),a
        call r0_scnchk
        jp r0_scnapp

hy_zero:                        ; (K4d; v9_init, power-on) the counts of the objects drawn into layer A or left out
        ld hl,0
        ld (v9_ovobj),hl
        ld (v9_ovcut),hl
        ld (ov_pics),hl
        ld hl,hy_nout
        ld b,hy_many+2-hy_nout
hz1:    ld (hl),0
        inc hl
        djnz hz1
        ret

; --- (m2a) the set-up's OTIR and loops from page 0's RAM, as when the set-up was page 0's: from the ROM (the R800 waits on
; every fetch there) the cell blobs' upload took ~50 ms more and map 1's round started 3-4 VBLs later. rs_copy puts
; blob_up and sat_hide at OVL0 (the overlay lists' RAM: the renderer is stopped, interrupts off, and ovf_round leaves
; both lists empty, so no one reads what was there; the first picture writes over it).
rs_copy:
        ld hl,rs_rom
        ld de,rs_ram
        ld bc,rs_end-rs_ram
        ldir
        ret

rs_rom:
        org OVL0
rs_ram:
blob_up:                        ; A = the first bank, BC = the bytes, E = A18-16 (DE 0): whole banks at 8000h
        push bc
        push af
        ld a,e
        ld de,0
        call r0_wadri
        pop af
        pop bc
bu1:    push af
        push bc
        call map8
        pop bc
        ld hl,08000h
        ld a,b
        cp 020h
        jr c,bu_last
        sub 020h
        ld b,a
        push bc
        ld e,32
bu2:    ld bc,V9_VRAM
        otir
        dec e
        jr nz,bu2
        pop bc
        pop af
        inc a
        ld d,a
        ld a,b
        or c
        ret z
        ld a,d
        jr bu1
bu_last:
        ld e,b
        ld a,c
        or a
        jr z,bu4
        ld b,c
        ld c,V9_VRAM
        otir
bu4:    ld a,e
        or a
        jr z,bu6
bu5:    ld bc,V9_VRAM
        otir
        dec e
        jr nz,bu5
bu6:    pop af
        ret

sat_hide:                       ; every sprite hidden (D, below the display)
        ld hl,SATBUF
        ld b,125
sh1:    ld (hl),0E0h
        inc hl
        ld (hl),0
        inc hl
        ld (hl),0
        inc hl
        ld (hl),010h
        inc hl
        djnz sh1
        xor a                   ; (K3i) every entry hidden: none to hide at the next table
        ld (sat_top),a
        ld a,3
        ld de,0FE00h
        call r0_wadri
        ld hl,SATBUF
        ld bc,250*256+V9_VRAM   ; 2 x 250
        otir
        ld b,250
        otir
        ret
rs_end:
        if rs_end > OVL1
        error "msx/v9k/v9rset.asm: the set-up's RAM part passes OVL0's list (OVL1)"
        endif
