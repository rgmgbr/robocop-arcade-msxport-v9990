; msx/v9k/v9boss5r.asm (FAR42; nf2's frame, step nf6's code, 2026-12-19): the crane on map 3's roof (round 5, the narcotics factory) on the
; V9990. The rules are msx/crane.asm's (FAR25: cr_life and its bytes, VN); this draws them, once a picture, from their state:
; - the cab $16: layer A. Its 12 x 14 names (build/v9k/game5/T5_cab3.inc) go into the ring of 64 x 64 names at the cab's own height, row 40
;   (world y 320 modulo 512), and from column 34 on (272 px: past the window's right edge at the camera's 1536), the green ones of a hit
;   32 rows apart. From the first picture with the crane on (M4_AR 1: no more columns) the layer's x scroll is CN_X0 - the cab's x: 0 as
;   it is made, the camera's own scroll, so nothing changes on the window at the switch; 225 at the most; 0 again once it is gone. The
;   flights end at x 1215, so the whole ring is blank by then. Green: the y scroll 256 on, and layer A in palette bank 2 (R#13) with the
;   blank that shows it;
; - the ball and the links of its chain, sprites of list 3: radius / 8 - 1 links, one every 8 px from the pivot on, each where the ball
;   would be at that radius; the last one in front, the ball behind them (the arcade's order: $A13E);
; - the operator, the sprites of list 2 behind them, in front of the cab: his own block (VR_BLK), drawn as any thug's, then as the
;   falling gunman's that he becomes.
; The hooks' code lies in map 3's page 0 (M5_R6, msx/v9k/v9ram5.inc), laid at the set's load; its bytes are M5_W6's (0 at a round's start, kept
; at a new life). The bank lies among the free banks (Makefile, --fill FAR42=!...: tools/mkrom.py).

        include "main_labels.inc"
        include "v9k.inc"
        include "v9ram.inc"     ; the renderer's RAM and the V9990's ports
        include "v9rjt.inc"     ; page 0's jump table
        include "v9ram4.inc"    ; maps 4's and 3's memory: page 0, the segments, the hooks
        include "v9ram5.inc"
        include "v9p5.inc"      ; map 3's numbers (N3_)
        include "far31x.inc"    ; page 0's labels (X31_)

; --- the rules' bytes (msx/crane.asm; tests/test_nf6.py compares them)
VN:        equ tc_slot+64
cn_on:     equ VN               ; 0 none, 1 alive, 2 dying, 3 gone
cn_x:      equ VN+2
cn_fl:     equ VN+14            ; the hit's flash: ticks left
bl_on:     equ VN+20
bl_ang:    equ VN+21
bl_r:      equ VN+25
bl_px:     equ VN+26
bl_py:     equ VN+28
bl_x:      equ VN+30
bl_y:      equ VN+32
bl_tx:     equ VN+38            ; words: 256 x the sine and the cosine of its angle (0-256; the x is to the left past 64)
bl_ty:     equ VN+184
VR_BLK:    equ VN+260           ; the operator's block
C5_X0:     equ 1855             ; the cab's x as it is made (CN_X0)
C5_COL:    equ (C5_X0+N3_CAB_DX-1536)/8         ; its first column in the ring
C5_ROW:    equ ((431+N3_CAB_DY)&511)/8          ; its first row; the green one's 32 further
        if (C5_COL*8 != C5_X0+N3_CAB_DX-1536) | (C5_ROW*8 != (431+N3_CAB_DY)&511) | (C5_COL < 33) | (C5_COL+N3_CAB_W > 64)
        error "msx/v9k/v9boss5r.asm: the cab does not stand on the ring's names"
        endif
; --- its own bytes in page 0
c5_ld:     equ M5_W6            ; the names' rows written so far (N3_CAB_H: all)
c5_r13:    equ M5_R13           ; (M5_W6+1) R#13 with the picture being made: 0, or 2 in a hit's flash (3: the roof's crate, msx/v9k/v9crate5.asm)
c5_r13s:   equ M5_W6+2          ; what it holds

        org FAR_AT
        jp c5_set               ; FAR_AT+0 (FAR41's r4_set, at the set's load: page 0 on V9_SEG, R4_SEG's copy just made through page
                                ;   1; every register free but IX, IY): its code and its hooks into map 3's page 0
c5_set: ld hl,c5_ovl
        include "v9lay4.inc"

; --- H4_CAM, from the boss point on (ED_PH not 0): the cab's names, the switch, the layer's scroll
c5_cam: ld a,(M4_AR)
        or a
        jr nz,c5cm3
        ld hl,c5_ld             ; a row a picture, both colours': 14 pictures of the 63 ticks before the crane
        ld a,(hl)
        cp N3_CAB_H
        jr nc,c5cm2
        call c5_row
        ld a,(ED_PH)
        cp 2
        ret c
c5cm1:  ld a,(c5_ld)            ; (the crane is here already: the rest at once)
        cp N3_CAB_H
        call c,c5_row
        jr c,c5cm1
c5cm2:  ld a,(ED_PH)
        cp 2
        ret c
        ld a,1                  ; the switch, with this picture
        ld (M4_AR),a
c5cm3:  ld hl,0
        ld a,(cn_on)            ; (gone: its first place, right of the window)
        dec a
        cp 2
        jr nc,c5cm4
        ld hl,C5_X0
        ld de,(cn_x)
        or a
        sbc hl,de
        jr nc,c5cm4
        ld hl,0
c5cm4:  ld a,l                  ; layer A's x: its low 3 bits, the next 6
        and 7
        ld (nxreg),a
        ld a,l
        srl h
        rra
        srl h
        rra
        srl h
        rra
        ld (nxreg+1),a
        ld hl,cn_fl             ; a hit's flash: the green names and their bank (none while he dies or the round is over: a window
        ld a,(cn_on)            ; moves next, over the layer's bank 0)
        dec a
        cp 2
        ld a,0
        jr nc,c5cm5
        or (hl)
        jr z,c5cm5
        ld a,(r_state)
        cp 6
        ld a,0
        jr z,c5cm5
        ld hl,flow
        ld a,(V9_HOLD)
        or (hl)
        ld a,0
        jr nz,c5cm5
        ld hl,M2_NYREG+1
        ld a,(hl)
        xor 1
        ld (hl),a
        ld a,P4_R13+2
c5cm5:  ld (c5_r13),a
        ret

c5_row: ld a,(c5_ld)            ; the next row's names, its own colours' and the green's; CY
        ld c,a
        inc a
        ld (c5_ld),a
        ld a,c
        add a,a
        add a,c
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl               ; (24 bytes a row)
        ld de,n3_cab
        add hl,de
        ld a,c
        add a,C5_ROW
        push bc
        call c5_nam
        pop bc
        ld de,N3_CAB_GRN-2*N3_CAB_W
        add hl,de
        ld a,c
        add a,C5_ROW+32
        call c5_nam
        scf
        ret
c5_nam: and 63                  ; 12 names from HL into the ring's row A: 7C000h + 128 x the row + 2 x the column
        rrca
        ld e,a
        and 01Fh
        or 0C0h
        ld d,a
        ld a,e
        and 080h
        add a,2*C5_COL
        ld e,a
        ld a,7
        call r0_wadr
        ld b,2*N3_CAB_W
c5nm1:  ld a,(hl)
        inc hl
        out (V9_VRAM),a
        djnz c5nm1
        ret
        if (N3_CAB_W != 12) | (C5_ROW+N3_CAB_H > 64) | (((C5_ROW+32)&63)+N3_CAB_H > 64)
        error "msx/v9k/v9boss5r.asm: the cab's names changed"
        endif

; --- H4_L3: the chain, the last link in front, then the ball
c5_l3:  ld a,(ED_PH)
        cp 2
        ret c
        ld a,(bl_on)
        or a
        ret z
        ld a,(bl_r)
        rrca
        rrca
        rrca
        and 01Fh
        dec a
        ld b,a                  ; B = the links
        ld hl,(bl_tx)           ; the last link's offsets from the pivot x 256: (B - 1) x 8 x the sine, the cosine
        call c5_mul
        ld (c5_px),hl
        ld (c5_dx),de
        ld hl,(bl_ty)
        call c5_mul
        ld (c5_py),hl
        ld (c5_dy),de
c5l31:  push bc
        ld a,(bl_ang+1)
        cp 64
        ld hl,(c5_px)
        jr c,c5l32
        ld de,255               ; (to the left: floor of the negative number)
        add hl,de
        ld a,h
        neg
        ld l,a
        ld h,0FFh
        jr nz,c5l33
        ld h,a
        jr c5l33
c5l32:  ld l,h
        ld h,0
c5l33:  ld de,(bl_px)
        add hl,de
        ld de,-11
        add hl,de               ; HL = its cell's left
        push hl
        ld a,(c5_py+1)
        ld hl,(bl_py)
        add a,l
        ld l,a
        jr nc,c5l34
        inc h
c5l34:  add hl,de
        ex de,hl                ; DE = its top
        pop hl
        ld bc,N3_LINK
        call M4_OBJ
        ld hl,(c5_px)           ; the next one nearer the pivot
        ld de,(c5_dx)
        or a
        sbc hl,de
        ld (c5_px),hl
        ld hl,(c5_py)
        ld de,(c5_dy)
        or a
        sbc hl,de
        ld (c5_py),hl
        pop bc
        djnz c5l31
        ld bc,N3_BALL
        ld hl,(bl_x)
        ld de,(bl_y)
        jp M4_OBJ
c5_mul: add hl,hl               ; HL = 0 to 256, B = the links: DE = 8 x HL, HL = (B - 1) x DE (30,720 at most)
        add hl,hl
        add hl,hl
        ex de,hl
        ld hl,0
        ld a,b
c5mu1:  dec a
        ret z
        add hl,de
        jr c5mu1
c5_px:     equ M4_LE            ; (this picture's)
c5_py:     equ M4_LE+2
c5_dx:     equ M4_LE+4
c5_dy:     equ M4_LE+6

; --- H4_L2: the operator
c5_l2:  ld a,(ED_PH)
        cp 2
        ret c
        ld ix,VR_BLK
        ld a,(ix+0)
        or a
        ret z
        ld a,(ix+en_frame-en_on)
        or a
        ret z                   ; (the tick that makes him: no frame yet)
        jp X31_os_vis

; --- page 0's pieces
c5_ovl: dw H4_CAM, 3
        db 0C3h
        dw c5p_cam
        dw H4_L3, 3
        db 0C3h
        dw c5p_l3
        dw H4_L2, 3
        db 0C3h
        dw c5p_l2
        dw H4_VBL, 3
        db 0C3h
        dw c5p_vbl
        dw H4_RND, 3
        db 0C3h
        dw c5p_rnd
        dw M5_R6, c5a_e-c5a_s
c5a_o:  org M5_R6
c5a_s:
c5p_l3: ld hl,c5_l3
        jr c5p_go
c5p_l2: ld hl,c5_l2
        jr c5p_go
c5p_cam: ld hl,c5_cam
c5p_go: ld a,(ED_PH)
        or a
        ret z
        ld a,FAR42_BANK
        jp fx_far
c5p_vbl:                        ; the blank that shows a new picture: R#13 as it wants it (the run whole: a nested line interrupt's swap
        ld a,(c5_r13)           ; selects registers of its own)
        ld hl,c5_r13s
        cp (hl)
        ret z
        ld (hl),a
        ld b,a
        ld a,13
        di
        out (V9_SEL),a
        ld a,b
        out (V9_REG),a
        ei
        ret
c5p_rnd:                        ; the round's set-up (the interrupts off): layer A in bank 0
        xor a
        ld (c5_ld),a
        ld (c5_r13),a
        ld (c5_r13s),a
        ld a,13
        out (V9_SEL),a
        ld a,P4_R13
        out (V9_REG),a
        ret
        if $ > M5_R6E
        error "msx/v9k/v9boss5r.asm: its page 0 code passes M5_R6E"
        endif
c5a_e:  org c5a_o+(c5a_e-c5a_s)
        dw 0

        include "T5_cab3.inc"   ; n3_cab: build/v9k/game5's, nf3's data
        if $ > FAR_AT+01FF0h
        error "msx/v9k/v9boss5r.asm: the bank is full"
        endif
c5_x:                           ; FAR42's end
