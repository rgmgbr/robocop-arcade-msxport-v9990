; msx/v9k/v9crate5.asm (nf9, 2026-12-19; included by msx/v9k/v9mach5.asm, in its list of pieces for map 3's page 0): the wooden crate on
; the factory's roof, at (RK_X, RK_Y), drawn in layer A while nothing else wants that layer. As sprites it is the table's last: where a
; crowd stood at it, a line had more than 16 and the crate a hole (build/archive/nf4/LINES.txt).
;
; The last flight ends at x 1215, the crane's cab comes with ED_PH 2: between them layer A is empty. While the crate is in it
; - its 5 x 4 names (N3_RK_PAT on: the sprites' own cells cut as patterns, tools/v9k/nf2/mkv9p5.py) stand in the ring of 64 x 64 names 256
;   lines off its height: the layer's y scroll of the picture is 256 lines further (every other name of these columns is blank), and R#13
;   gives the layer the sprites' bank 3 (msx/v9k/v9boss5r.asm c5p_vbl writes it in the blank that shows the picture, behind the scroll and
;   the table: M5_R13);
; - msx/v9k/v9pic4.asm q4_one leaves its sprites out, and nobody stands behind layer A (rk_end): everybody is in front of it, as in the
;   arcade, where a solid comes before everything else but the walls.
; It is sprites, as everywhere else, in the picture of the tick that hits it (its green; then it is gone), from the crane's start on, while he
; dies, with every window and at the round's end: the scroll, the bank and the table of one picture change together, in its blank, so not a
; pixel changes. Its names are never written while the screen shows them: in before the first picture that has it there, out a picture after
; the last one. So whoever takes layer A next finds it empty, and its colours bank 0's.

RK_X:      equ 1568             ; the solid (tests/test_nf9.py: the map's own list; tools/v9k/nf2/mkv9p5.py cuts the same one),
RK_Y:      equ 463
RK_I:      equ 13               ;   its place in the map's list
RK_WC:     equ N3_RK_X0/8       ; its first column of the world, the ring's, its first row there, 32 rows off its own
RK_C:      equ RK_WC & 63
RK_R:      equ (N3_RK_Y0/8+32) & 63
RK_A:      equ 0C000h+128*RK_R+2*RK_C   ; (7C000h on)
        if (N3_RK_X != RK_X) | (N3_RK_Y != RK_Y) | (N3_RK_X0 & 7) | (N3_RK_Y0 & 7) | (RK_C+N3_RK_W > 64)
        error "msx/v9k/v9crate5.asm: the crate does not stand on the ring's names"
        endif
        if (N3_RK_W != 5) | (N3_RK_H != 4) | (RK_R & 3) | (N3_RK_PAT < 256) | (N3_RK_PAT+20 > 512) | (RK_WC+4 > 255)
        error "msx/v9k/v9crate5.asm: rk_put's names"
        endif
        if m3_flt != m3_fli+1
        error "msx/v9k/v9crate5.asm: m3_fli and m3_flt are not one word"
        endif

        dw M5_RK, rka_e-rka_s
rka_o:  org M5_RK
rka_s:
; --- M5_RK (msx/v9k/v9r5.asm m4_pcq, in H4_CAM's place): the last picture is on the screen, this one's camera is known. Then H4_CAM
rk_cam: call rk_ask             ; CY: in the layer with this picture
        ld hl,rk_nm
        jr nc,rk1
        ld a,(hl)               ; its names, unless they are there
        ld (hl),1
        dec a
        ld de,N3_RK_PAT
        call nz,rk_put
        ld hl,M2_NYREG+1        ; layer A's y: 256 lines further
        ld a,(hl)
        xor 1
        ld (hl),a
        ld hl,256*(RK_I+1)+P4_R13+3
        jr rk3
rk1:    ld a,(rk_in)            ; sprites. The picture on the screen has it in the layer: its names stay for one more
        or a
        jr nz,rk2
        or (hl)
        ld (hl),0
        ld de,0
        call nz,rk_put
rk2:    ld hl,P4_R13
rk3:    ld a,l                  ; (the crane's own from M4_AR 1 on: msx/v9k/v9boss5r.asm c5_cam, behind this)
        ld (M5_R13),a
        ld a,h
        ld (rk_in),a
        jp H4_CAM

rk_ask: ld a,(camxw+1)          ; from x 1280 on: no flight in the window, 64 px to spare
        cp 5
        ccf
        ret nc
        ld a,(r_state)          ; he dies: his closing next (layer A then shows the windows' pictures in bank 0)
        cp 6
        ret z
        ld a,(ED_PH)            ; the crane
        cp 2
        ret nc
        ld hl,flow              ; a window, the round's end
        ld a,(V9_HOLD)
        or (hl)
        ret nz
        ld a,(H_BLK+SDO_ST+RK_I)        ; broken
        or a
        ret z
        ld hl,(m3_fli)          ; green, in the tick that breaks it (H: m3_flt)
        ld a,h
        or a
        jr z,rka1
        ld a,l
        cp RK_I+1
        ret z
rka1:   ld hl,RING_F+RK_C       ; its columns in the ring, whole (the last picture's blank wrote what it had queued)
        ld bc,256*N3_RK_W+RK_WC
rka2:   ld a,c
        xor (hl)
        ret nz
        inc l
        inc c
        djnz rka2
        scf
        ret

rk_put: ex de,hl                ; DE = its first name, or 0: blank. 4 rows of 5
        ld de,RK_A
rkp1:   ld a,7
        call r0_wadr
        ld b,N3_RK_W
rkp2:   ld a,l
        out (V9_VRAM),a
        ld a,h
        out (V9_VRAM),a
        ld a,l                  ; (H: 1, or 0 with the blank one)
        add a,h
        ld l,a
        djnz rkp2
        ld a,e
        add a,128
        ld e,a
        jr nc,rkp1
        inc d
        bit 1,d                 ; (rows 24-27: D CCh, CDh)
        jr z,rkp1
        ret

; --- H4_END: the list is whole
rk_end: ld a,(rk_in)            ; with the crate in layer A nobody stands behind it
        or a
        ret z
        ld a,(nsat)
        ld (m5_bh),a
        ret
        if $ > M5_RKE
        error "msx/v9k/v9crate5.asm: its page 0 code passes its room"
        endif
        if rk_cam != M5_RK
        error "msx/v9k/v9ram5.inc: M5_RK is not msx/v9k/v9crate5.asm's"
        endif
        if (RK_A & 0FF80h) != 0CC00h
        error "msx/v9k/v9crate5.asm: rk_put's rows"
        endif
rka_e:  org rka_o+(rka_e-rka_s)
        dw H4_END, 3
        jp rk_end
