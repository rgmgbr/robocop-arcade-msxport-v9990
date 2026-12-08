; msx/probe5/p5_txt.asm: the probe's text (PR5; PR5b): a 32 x 26 buffer (P5_TXB) and what the screens show of it
; (P5_SHB); p5_show draws the rows that changed. A row's text stops at its end (p5_ch: nothing runs into the next row).
; On the MSX VDP (any V9938 or V9958) in SCREEN 5 (G4, 256 x 212, 4 bits a pixel: a bitmap, so PR6 can draw a QR code
; there): a text row is 1,024 bytes from row x 1,024, the BIOS's font (P5_FNT, the loader's copy) in colour 15 on colour
; 1. On a V9990 (ports 60h-6Fh, found by test ROM 28's detection) in P1, as test ROM 28 and probe 4 set it up after its
; 2 s: layer A's patterns 0-127 the same font, its names the text (rows 0-25).

p5_cls: ld hl,P5_TXB            ; every row blank, then the title and T+ (row 0: D3) and the machine (rows 2-3)
        ld de,P5_TXB+1
        ld bc,32*26-1
        ld (hl),' '
        ldir
        ld de,0
        ld hl,t5_title
        call p5_ats
        ld a,(p5v_tfz)          ; T+: the summary's, frozen, else now's
        or a
        ld hl,(p5v_tls)
        call z,p5_tnow
        call p5_ttl
        jp p5_mach
p5_ats:                         ; row D blanked, then string HL at its column E
p5_rowl:
        push hl
        call p5_row
        pop hl
        jr p5_str
p5_row: push hl                 ; row D blanked, the cursor at its column E (D, E, HL, BC kept)
        push bc
        push de
        ld e,0
        call p5_at
        ld hl,(p5v_cur)
        ld b,32
q5t0:   ld (hl),' '
        inc hl
        djnz q5t0
        pop de
        pop bc
        pop hl
p5_at:  push hl                 ; D = the row, E = the column (BC, DE, HL kept): the cursor, its row's end
        ld l,d
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,h
        add a,P5_TXB/256
        ld h,a
        push hl
        ld a,l
        add a,32
        ld l,a
        jr nc,q5at1
        inc h
q5at1:  ld (p5v_rend),hl
        pop hl
        ld a,e
        add a,l
        ld l,a
        jr nc,q5at2
        inc h
q5at2:  ld (p5v_cur),hl
        pop hl
        ret
p5_str: ld a,(hl)               ; HL = a string ending in 0
        or a
        ret z
        call p5_ch
        inc hl
        jr p5_str
p5_sp:  ld a,' '
p5_ch:  push hl                 ; A at the cursor, nothing past its row's end (AF, BC, DE, HL kept)
        push de
        push af
        ld hl,(p5v_cur)
        ld de,(p5v_rend)
        or a
        sbc hl,de
        jr nc,q5ch1
        add hl,de
        pop af
        ld (hl),a
        inc hl
        ld (p5v_cur),hl
        pop de
        pop hl
        ret
q5ch1:  pop af
        pop de
        pop hl
        ret
p5_pick:                        ; HL = the A-th word of HL's table
        add a,a
        add a,l
        ld l,a
        jr nc,q5k8
        inc h
q5k8:   ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ret
p5_h2:  push af                 ; A in two hex digits
        rrca
        rrca
        rrca
        rrca
        call q5h2a
        pop af
q5h2a:  and 0Fh
        add a,'0'
        cp '9'+1
        jr c,p5_ch
        add a,7
        jr p5_ch
p5_us:  ld l,a                  ; A counts of the timebase (3.911 us) in us: x 125 / 32
        ld h,0
        ld e,l
        ld d,h
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        or a
        sbc hl,de
        sbc hl,de
        sbc hl,de
        srl h
        rr l
        srl h
        rr l
        srl h
        rr l
        srl h
        rr l
        srl h
        rr l
        jr p5_dec
p5_d8:  ld l,a                  ; A in decimal
        ld h,0
p5_dec: push bc                 ; HL in decimal (BC, DE kept)
        ld b,0
q5n1:   call p5_d10
        push af
        inc b
        ld a,h
        or l
        jr nz,q5n1
q5n2:   pop af
        add a,'0'
        call p5_ch
        djnz q5n2
        pop bc
        ret
p5_d10: push bc                 ; HL = HL / 10, A = the remainder
        ld b,16
        xor a
q5n3:   add hl,hl
        rla
        cp 10
        jr c,q5n4
        sub 10
        inc l
q5n4:   djnz q5n3
        pop bc
        ret
p5_hx:  call p5_h2              ; A in hex, "H" after it
        ld a,'H'
        jp p5_ch
p5_hxc: inc c                   ; (N2) A as p5_hx; "--" when C is 0 (not read)
        dec c
        jr nz,p5_hx
        ld a,'-'
        call p5_ch
        jp p5_ch
p5_idb: inc c                   ; (N2) the ID in register 2 A (bits 7-5) in decimal; "-" when C is 0 (not read)
        dec c
        jr z,q5ib1
        rlca
        rlca
        rlca
        and 7
        jp p5_d8
q5ib1:  ld a,'-'
        jp p5_ch
p5_d8s: push af                 ; A in decimal, "+" after 255 (a count at its most)
        call p5_d8
        pop af
        inc a
        ret nz
        ld a,'+'
        jp p5_ch
p5_decs:                        ; HL in decimal, "+" after 65,535 (a count at its most)
        push hl
        call p5_dec
        pop hl
        ld a,h
        and l
        inc a
        ret nz
        ld a,'+'
        jp p5_ch
p5_dc24:                        ; A:HL in decimal (BC, DE kept)
        push bc
        push de
        ld de,10
        ld c,0FFh               ; (the digits' end)
        push bc
q5dc1:  call p5_dv24            ; A:HL / 10, C the digit
        push bc
        ld b,a
        or h
        or l
        ld a,b
        jr nz,q5dc1
q5dc2:  pop bc
        ld a,c
        cp 0FFh
        jr z,q5dc3
        add a,'0'
        call p5_ch
        jr q5dc2
q5dc3:  pop de
        pop bc
        ret

; --- the screens ---------------------------------------------------------------------------------------------------
p5_show:                        ; the rows that changed to the screens
        xor a
q5s1a:  ld (p5v_row),a
        call p5_rptr
        ld b,32
q5s1b:  ld a,(de)
        cp (hl)
        jr nz,q5s1c
        inc hl
        inc de
        djnz q5s1b
        jr q5s1d
q5s1c:  ld a,(p5v_row)          ; shown from now on
        call p5_rptr
        push hl
        ld bc,32
        ldir
        pop hl
        push hl
        ld a,(p5v_row)
        call p5_r58
        pop hl
        ld a,(p5v_v9on)
        or a
        jr z,q5s1d
        ld a,(p5v_row)
        call p5_r99
q5s1d:  ld a,(p5v_row)
        inc a
        cp 26
        jr c,q5s1a
        ret
p5_rptr:                        ; HL = the text's row A, DE = the shown one
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,P5_TXB
        add hl,de
        push hl
        ld de,32*26
        add hl,de
        ex de,hl
        pop hl
        ret
p5_r58:                         ; the MSX VDP: row A from text HL (VRAM A x 1,024: R#14 A / 16, the rest (A mod 16) x 4 x 256)
        push hl
        ld b,a
        and 0Fh
        add a,a
        add a,a
        or 040h
        ld c,a
        ld a,b
        rrca
        rrca
        rrca
        rrca
        and 0Fh
        di                      ; (the interrupt routine reads S#0: the address's writes together; every caller runs with
        out (VDP_CTRL),a        ; the interrupts on, or, at the start, before them with the routine harmless: no "ld a,i",
        ld a,080h+14            ; whose P/V an NMOS Z80 can give wrong)
        out (VDP_CTRL),a
        xor a
        out (VDP_CTRL),a
        ld a,c
        out (VDP_CTRL),a
        ei
        pop hl                  ; 8 lines of 32 characters, 4 bytes each (two pixels a byte)
        ld c,0
q5g1a:  push hl
        ld b,32
q5g1b:  push bc
        push hl
        ld a,(hl)
        and 07Fh
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,c
        or l
        ld l,a
        ld de,P5_FNT
        add hl,de
        ld e,(hl)               ; the font's line
        ld b,4
q5g1c:  ld a,e
        rlca
        rlca
        ld e,a
        and 3
        ld hl,p5_px4
        add a,l
        ld l,a
        jr nc,q5g1d
        inc h
q5g1d:  ld a,(hl)
        out (VDP_DATA),a
        djnz q5g1c
        pop hl
        inc hl
        pop bc
        djnz q5g1b
        pop hl
        inc c
        ld a,c
        cp 8
        jr c,q5g1a
        ret
p5_px4: db 011h,01Fh,0F1h,0FFh  ; two pixels from two bits: colour 15 set, 1 clear
p5_r99:                         ; the V9990: row A of layer A's names (7C000h + A x 128) from text HL
        push hl
        ld l,0
        srl a
        rr l
        add a,0C0h
        ld h,a
        ld a,7
        call p5_vwa
        pop hl
        ld b,32
q5y1:   ld a,(hl)
        and 07Fh
        out (P5_VP0),a
        xor a
        out (P5_VP0),a
        inc hl
        djnz q5y1
        ret

p5_vdpid:                       ; the MSX VDP's ID: S#1 bits 5-1 (0 the V9938, 2 the V9958)
        di
        ld a,1
        out (VDP_CTRL),a
        ld a,080h+15
        out (VDP_CTRL),a
        in a,(VDP_CTRL)
        rrca
        and 01Fh
        ld (p5v_vdp),a
        ld b,S1_GAP
q5d0:   djnz q5d0
        xor a
        out (VDP_CTRL),a
        ld a,080h+15
        out (VDP_CTRL),a
        ret
p5_v58:                         ; the MSX VDP: SCREEN 5, 212 lines, the BIOS's 50 or 60 Hz, sprites off, page 0 in colour 1,
        di                      ; the palette, then the display on with the VBL's interrupt (R#18, the screen's position,
        ld hl,p5_g4r            ; as the BIOS left it)
q5v5a:  ld a,(hl)
        inc hl
        cp 0FFh
        jr z,q5v5b
        out (VDP_CTRL),a
        ld a,(hl)
        inc hl
        out (VDP_CTRL),a
        jr q5v5a
q5v5b:  ld a,(RG9SAV)
        and 2
        or 080h
        out (VDP_CTRL),a
        ld a,080h+9
        out (VDP_CTRL),a
        ld a,(p5v_vdp)          ; a V9958: its horizontal scroll 0 (R#25-R#27)
        cp 2
        jr nz,q5v5d
        ld b,25
q5v5c:  xor a
        out (VDP_CTRL),a
        ld a,b
        or 080h
        out (VDP_CTRL),a
        inc b
        ld a,b
        cp 28
        jr c,q5v5c
q5v5d:  xor a                   ; the palette from entry 0
        out (VDP_CTRL),a
        ld a,080h+16
        out (VDP_CTRL),a
        ld hl,p5_p58
        ld b,32
q5v5e:  ld a,(hl)
        out (VDP_PAL),a
        inc hl
        djnz q5v5e
        xor a                   ; VRAM 0 on (R#14 0): 212 lines of colour 1
        out (VDP_CTRL),a
        ld a,080h+14
        out (VDP_CTRL),a
        xor a
        out (VDP_CTRL),a
        ld a,040h
        out (VDP_CTRL),a
        ld b,128*212/256        ; (D3) S#0's F every 256 bytes (the interrupts off: its VBLs into p5v_vx)
        ld c,0
q5v5f:  ld a,011h
        out (VDP_DATA),a
        nop
        nop
        dec c
        jr nz,q5v5f
        call p5_fpl
        djnz q5v5f
        ld a,060h               ; R#1: the display on, IE0 (the VBL's interrupt)
        out (VDP_CTRL),a
        ld a,080h+1
        out (VDP_CTRL),a
        ret
p5_g4r: db 0,080h+1, 006h,080h+0, 01Fh,080h+2, 0EFh,080h+5, 00Fh,080h+6, 001h,080h+7, 00Ah,080h+8
        db 0,080h+10, 0,080h+11, 0,080h+14, 0,080h+15, 0,080h+19, 0,080h+23, 0FFh
                                ; R#1 0 (the display off), R#0 G4 (no line interrupt), R#2 page 0, the sprites' tables
                                ; at 7600h/7800h (R#5, R#11, R#6), the border colour 1, R#8 sprites off (64K VRAM), R#10,
                                ; R#14, R#15 0, R#19 0, R#23 0
p5_p58: db 000h,0, 015h,1, 033h,3, 033h,3, 033h,3, 033h,3, 033h,3, 033h,3
        db 033h,3, 033h,3, 033h,3, 033h,3, 033h,3, 033h,3, 033h,3, 077h,7
                                ; 0 black, 1 dark blue, 2-14 grey, 15 white (0RRR0BBB, 00000GGG)

p5_v9det:                       ; test ROM 28's detection (msx/v9k/v9boot.asm vb_tr, probe 4's v9_det): 55h, AAh at
        xor a                   ; 00000h, read back, each access about 5 us after the last; found: its interrupts off
        out (P5_VP4),a
        call p5_iod
        out (P5_VP3),a
        call p5_iod
        out (P5_VP3),a
        call p5_iod
        out (P5_VP3),a
        call p5_iod
        ld a,55h
        out (P5_VP0),a
        call p5_iod
        cpl
        out (P5_VP0),a
        call p5_iod
        ld a,3
        out (P5_VP4),a
        call p5_iod
        xor a
        out (P5_VP3),a
        call p5_iod
        out (P5_VP3),a
        call p5_iod
        out (P5_VP3),a
        call p5_iod
        in a,(P5_VP0)
        ld (p5v_v9a),a
        cp 55h
        ret nz
        call p5_iod
        in a,(P5_VP0)
        ld (p5v_v9b),a
        cp 0AAh
        ret nz
        ld a,1
        ld (p5v_v99),a
p5_v9stp:                       ; (v9r.asm v9_stop) R#9 0, the flags cleared
        ld a,9
        out (P5_VP4),a
        xor a
        out (P5_VP3),a
        ld a,7
        out (P5_VP6),a
        ret
p5_iod: push bc                 ; (vb_gap) about 5 us on the R800 (A and the flags kept)
        ld b,P5_IOD
q5i5:   djnz q5i5
        pop bc
        ret
p5_v99:                         ; the V9990 for the text, test ROM 28's order (v9boot.asm vb_init): the soft reset, P#F 0,
        ld a,2                  ; the interrupts off, R#6-R#28 in one run with the display off (P1), the palette, the
        out (P5_VP7),a          ; patterns, the names; then the display on, the sprites off
        call p5_iod
        xor a
        out (P5_VP7),a
        call p5_iod
        xor a
        out (P5_VPF),a
        call p5_v9stp
        ld a,6
        out (P5_VP4),a
        ld hl,p5_rg99
        ld b,23
q5v9a:  ld a,(hl)
        out (P5_VP3),a
        inc hl
        djnz q5v9a
        ld a,14                 ; the palette from entry 0: 4 banks of p5_pal
        out (P5_VP4),a
        xor a
        out (P5_VP3),a
        ld c,4
q5v9b:  ld hl,p5_pal
        ld b,48
q5v9c:  ld a,(hl)
        out (P5_VP1),a
        inc hl
        djnz q5v9c
        dec c
        jr nz,q5v9b
        xor a                   ; layer A's patterns at 00000h: characters 0-127, 32 lines of 128 bytes (4 rows of 32)
        ld h,a
        ld l,a
        call p5_vwa
        ld c,0
q5v9d:  call p5_fl
        ld hl,P5_LNB
        ld b,128
q5v9e:  ld a,(hl)
        out (P5_VP0),a
        inc hl
        djnz q5v9e
        inc c
        ld a,c
        cp 32
        jr c,q5v9d
        ld c,0                  ; layer B's pattern 0 (40000h): colour 0, its 8 lines
q5v9f:  ld h,c
        ld l,0
        srl h
        rr l
        ld a,4
        call p5_vwa
        xor a
        out (P5_VP0),a
        out (P5_VP0),a
        out (P5_VP0),a
        out (P5_VP0),a
        inc c
        ld a,c
        cp 8
        jr c,q5v9f
        ld a,7                  ; layer A's names (7C000h): 32 rows of 64, a space
        ld hl,0C000h
        call p5_vwa
        ld de,32*64
q5v9g:  ld a,' '
        out (P5_VP0),a
        xor a
        out (P5_VP0),a
        dec de
        ld a,d
        or e
        jr nz,q5v9g
        ld a,7                  ; layer B's (7E000h): pattern 0
        ld hl,0E000h
        call p5_vwa
        ld de,64*64
q5v9h:  xor a
        out (P5_VP0),a
        out (P5_VP0),a
        dec de
        ld a,d
        or e
        jr nz,q5v9h
        ld a,8                  ; R#8: the display on, the sprites off (512 KiB)
        out (P5_VP4),a
        ld a,0C2h
        out (P5_VP3),a
        ld a,1
        ld (p5v_v9on),a
        ld hl,P5_SHB            ; every row drawn again, on both screens
        ld de,P5_SHB+1
        ld bc,32*26-1
        ld (hl),0FFh
        ldir
        jp p5_show
p5_rg99: db 005h,0,002h,0,0,0,0,0,0,1,0, 0,0,0,0, 0,0,0,0, 00Ch,0,0,0
                                ; R#6-R#28: P1 (4 bits a pixel), the display off (512 KiB), no interrupts, the palette's
                                ; offsets 0, the backdrop colour 1, both layers' scrolls 0, R#25 0Ch (test ROM 28's)
p5_fl:                          ; P5_LNB = pattern line C (0-31): line C mod 8 of characters (C / 8) x 32 + 0-31
        push bc
        ld hl,P5_FNT
        ld a,c
        rrca
        rrca
        rrca
        and 3
        add a,h
        ld h,a
        ld a,c
        and 7
        add a,l
        ld l,a
        ld de,P5_LNB
        ld b,32
q5f1:   push bc
        ld c,(hl)
        ld b,4
q5f2:   ld a,011h               ; two pixels: colour 15 set, 1 clear
        sla c
        jr nc,q5f3
        or 0F0h
q5f3:   sla c
        jr nc,q5f4
        or 00Fh
q5f4:   ld (de),a
        inc de
        djnz q5f2
        pop bc
        push de
        ld de,8
        add hl,de
        pop de
        djnz q5f1
        pop bc
        ret
p5_vwa:                         ; the V9990's write address A (A18-16):HL
        push af
        xor a
        out (P5_VP4),a
        ld a,l
        out (P5_VP3),a
        ld a,h
        out (P5_VP3),a
        pop af
        out (P5_VP3),a
        ret
p5_pal: db 0,0,0, 0,0,12, 8,8,8, 8,8,8, 8,8,8, 8,8,8, 8,8,8, 8,8,8
        db 8,8,8, 8,8,8, 8,8,8, 8,8,8, 8,8,8, 8,8,8, 31,31,0, 31,31,31
