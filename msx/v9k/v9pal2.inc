; msx/v9k/v9pal2.inc (hw61, 2026-12-22): the palette writes of the openings and GAME OVERs of rounds 2, 4 and 5 (msx/v9k/v9text.asm in FAR34,
; msx/v9k/v9shut4.asm in FAR37), page 0 on the renderer's RAM. Until test ROM 60 m2_palw and s4_palw (round 1's vb_palw) waited for the frame's blank
; with the interrupts off, up to a frame. In round 1 no effect sounds then. Here one did (the magnet's at round 4's opening, the shutter's at
; GAME OVER), lost its refills (msx/sound.asm: its ring bears a line interrupt some 7 lines late) and stayed rough to its end.
v9_2pal:                        ; HL -> the colours of the entries 62 and 63 (the texts' green and edge, or the scene's own again), the interrupts
        ld a,62*4               ; on: each in a line's blank by the bands' own writer (msx/v9k/v9r.asm bw_run), with them off for two lines
        call v9_1pal            ; at the most
        ld a,63*4
v9_1pal: di                     ; A = an entry's R#14, HL -> its 3 bytes; out: HL behind them
        ld c,a
        ld a,14
        out (V9_SEL),a
        ld a,c
        out (V9_REG),a
        ld bc,256+V9_PALP
        ld d,3
        push hl
        call v9p2
        pop de
        sbc hl,de               ; (CY 0 at both of its ends) HL as it was: no line's blank seen within its caps: written all the same, as
        add hl,de               ; round 1's vb_palw past its own cap (no manual says that HR goes on with the display off); ADD keeps Z.
        jr nz,v9p1              ; Never by an address on the stack: the game's is odd (msx/equ.inc STK_TOP), the tests' was even
        ld bc,3*256+V9_PALP
        otir
v9p1:   ei
        ret
v9p2:   push bc                 ; (bw_run's line: BC the runs left, 1, and the port; D the bytes left)
        jp r0_bwln
v9_pald:                        ; B black bytes from HL into the palette from R#14 = A, at once: the display is off, black goes over black. The
        ld c,a                  ; interrupts as they were
        ld a,i
        push af
        di
        ld a,14
        out (V9_SEL),a
        ld a,c
        out (V9_REG),a
        ld c,V9_PALP
        otir
        pop af
        ret po
        ei
        ret
