; msx/v9k/v9van.asm (m2j, 2026-12-13; FAR33, included by msx/v9k/v9draw.asm, called at d3_scl3's end: map 2's picture,
; after its objects): map 2's van $0C on the V9990.
;
; Lab 62 (tools/mkrom.py --lab 62, never shipped): Way B's pace (docs/V9990_MAP2_PLAN.md T2; m2b's open item 1). From
; the van's arrival, each picture draws a placeholder van into a layer-B canvas over the arena's scenery with the
; commands Way B needs at the van's own place (the logic's vn_x, the arcade's course): the union of the canvas's old box
; and the new one restored from a clean band of the scenery (LMMM), then the van's 144 x 88 picture (176 with its door)
; with TP (LMMM). Two canvases (layer B's ring halves: the window's 32 columns and the other 32), the one drawn shown by
; layer B's X scroll + 256 from the blank that shows the picture (nxreg+3, written with the sprite table). The lab is
; on only once Tcl writes 5Ah into LB_ON (tools/v9k/m2j/m2j_lab.tcl), so the same build measures the pace with and
; without the canvas.

        if LAB == 62
LB:      equ tc_slot+406        ; (D296h) past the riders' blocks (msx/van.asm VR_BLK + 2 x SL_LEN = D296h), in the
LB_ON:   equ LB                 ;   tile cache's RAM, the van's from its set-up: 5Ah the lab on
LB_ST:   equ LB+1               ; 1: set up
LB_SH:   equ LB+2               ; the canvas shown (0, 1)
LB_BX:   equ LB+3               ; each canvas's box drawn: x0, width (0: none)
LB_KY:   equ LB+7               ; each canvas's key: the van's x (word; FFFFh none)
LB_X0:   equ LB+11              ; this picture's: the van's window x (word, signed), box x0, width
LB_BX0:  equ LB+13
LB_BW:   equ LB+14
LB_CMD:  equ LB+15              ; 21: R#32-R#52
LB_BUF:  equ LB+36              ; 64: a name row
LB_END:  equ LB+100
        if (LB < 0D296h) | (LB_END > tc_slot+512)
        error "msx/v9k/v9van.asm: lab 62's bytes off the tile cache's free tail"
        endif
LY_CL:   equ 512                ; layer B's command lines: the clean band, canvas 0, canvas 1, the van's picture (96
LY_C0:   equ 608                ;   lines each: the ring's rows 17-28, layer lines 136-231)
LY_C1:   equ 704
LY_VAN:  equ 800
LB_R0:   equ 17                 ; the band's first ring row (the window's line 105 = layer line 141 at camyw 548)
LB_NR:   equ 12
VNX_ON:  equ tc_slot+64         ; msx/van.asm's VN: vn_on, vn_x (VN_XW), vn_door
VNX_DR:  equ tc_slot+86
        if VN_XW != VNX_ON+2
        error "msx/v9k/v9van.asm: the van's state moved (msx/van.asm VN)"
        endif

vv_pic: ld a,(LB_ON)
        cp 5Ah
        ret nz
        ld a,(VNX_ON)
        or a
        ret z
        ld a,(LB_ST)
        or a
        jp z,lb_set
        ld hl,(VN_XW)           ; the van's window x: vn_x - camxw - 79 (MAME m2n: 80 at its stop, x 1439)
        ld de,(camxw)
        or a
        sbc hl,de
        ld de,79
        sbc hl,de
        ld (LB_X0),hl
        ld c,144
        ld a,(VNX_DR)
        or a
        jr z,vv1
        ld c,176
vv1:    ld b,0
        ex de,hl                ; DE = x0
        ld hl,0
        add hl,de
        add hl,bc               ; HL = x0 + w
        bit 7,h
        jr nz,vv_none           ; wholly left of the window
        ld a,h
        or l
        jr z,vv_none
        push hl
        ld a,d                  ; bx0 = max(0, x0)
        bit 7,a
        ld a,e
        jr z,vv2
        xor a
        ld d,a
vv2:    ld e,a
        pop hl
        ld a,d
        or a
        jr nz,vv_none           ; x0 past 255
        ld (LB_BX0),a
        ld a,h                  ; bx1 = min(256, x0 + w)
        or a
        jr z,vv3
        ld hl,256
vv3:    or a
        sbc hl,de
        ld a,l
        or h
        jr z,vv_none
        ld a,l
        ld (LB_BW),a
        jr vv_go
vv_none:
        xor a
        ld (LB_BW),a
vv_go:  ld a,(LB_SH)
        xor 1
        ld c,a                  ; C = the hidden canvas
        add a,a
        ld e,a
        ld d,0
        ld hl,LB_KY
        add hl,de
        push hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld hl,(VN_XW)
        ld a,(VNX_DR)
        add a,h
        ld h,a
        or a
        sbc hl,de
        pop hl
        jp z,vv_show            ; it holds this picture already
        ld de,(VN_XW)
        ld a,(VNX_DR)
        add a,d
        ld d,a
        ld (hl),e
        inc hl
        ld (hl),d
        ld a,c
        add a,a
        ld e,a
        ld d,0
        ld hl,LB_BX
        add hl,de               ; HL -> the hidden canvas's old box
        ld a,(LB_BW)
        or a
        jr nz,vv4
        ld a,(hl)               ; no van now: only the old box restored
        ld (LB_BX0),a
        inc hl
        ld a,(hl)
        dec hl
        ld (LB_BW),a
        or a
        jp z,vv_show
        push hl
        push bc
        call lb_rest
        pop bc
        pop hl
        xor a
        inc hl
        ld (hl),a
        jp vv_show
vv4:    push hl
        push bc
        ld a,(hl)               ; the union: [min(ox0, bx0), max(ox0 + ow, bx0 + bw))
        inc hl
        ld b,(hl)
        ld d,a                  ; D = ox0, B = ow
        ld a,(LB_BX0)
        ld e,a                  ; E = bx0
        ld a,b
        or a
        ld a,(LB_BW)
        ld l,a
        ld h,0
        ld a,e
        jr z,vv6                ; no old box: the new one's
        ld a,d
        cp e
        jr c,vv5
        ld a,e
vv5:    push af                 ; A = ux0
        ld l,d
        ld h,0
        ld c,b
        ld b,0
        add hl,bc               ; ox0 + ow
        push hl
        ld a,(LB_BW)
        ld c,a
        ld l,e
        ld h,0
        add hl,bc               ; bx0 + bw
        pop bc
        or a
        sbc hl,bc
        jr nc,vv5a
        ld h,b                  ; HL = ux1: the old box's end
        ld l,c
        jr vv5b
vv5a:   add hl,bc               ; the new box's end
vv5b:   pop af
        ld c,a
        ld b,0
        or a
        sbc hl,bc               ; HL = ux1 - ux0
        ld a,c
vv6:    pop bc                  ; C = the hidden canvas
        push bc
        ld (LB_CMD),a           ; SX = DX = 512 + ux0
        ld (LB_CMD+4),a
        ld a,2
        ld (LB_CMD+1),a
        ld (LB_CMD+5),a
        ld (LB_CMD+8),hl        ; NX
        call lb_rcmd
        pop bc
        pop hl
        ld a,(LB_BX0)           ; the hidden canvas's box now the new one
        ld (hl),a
        inc hl
        ld a,(LB_BW)
        ld (hl),a
        ld a,(LB_BX0)           ; the van with TP: SX = 512 + (bx0 - x0), DX = 512 + bx0
        ld (LB_CMD+4),a
        ld e,a
        ld d,0
        ld hl,(LB_X0)
        ex de,hl
        or a
        sbc hl,de               ; bx0 - x0 (0..)
        ld a,l
        ld (LB_CMD),a
        ld a,2
        ld (LB_CMD+1),a
        ld (LB_CMD+5),a
        ld hl,LY_VAN
        ld (LB_CMD+2),hl
        call lb_dy
        ld a,(LB_BW)
        ld l,a
        ld h,0
        ld (LB_CMD+8),hl
        ld hl,88
        ld (LB_CMD+10),hl
        ld a,1Ch                ; TP, WC = SC
        ld (LB_CMD+13),a
        call lb_go
vv_show:
        ld a,c                  ; the hidden canvas shown from this picture's blank
        ld (LB_SH),a
        or a
        ret z
        ld a,(nxreg+3)          ; layer B's ring column + 32
        xor 20h
        ld (nxreg+3),a
        ret

lb_rest:                        ; (LB_BX0, LB_BW) restored from the clean band into canvas C
        ld a,(LB_BX0)
        ld (LB_CMD),a
        ld (LB_CMD+4),a
        ld a,2
        ld (LB_CMD+1),a
        ld (LB_CMD+5),a
        ld a,(LB_BW)
        ld l,a
        ld h,0
        ld (LB_CMD+8),hl
lb_rcmd:                        ; the restore's lines: SY the clean band's 5-92, DY canvas C's
        ld hl,LY_CL+5
        ld (LB_CMD+2),hl
        call lb_dy
        ld hl,88
        ld (LB_CMD+10),hl
        ld a,0Ch
        ld (LB_CMD+13),a
lb_go:  call lb_def
        jr lb_send
lb_def: xor a                   ; ARG 0, the mask FFFFh, FC 0, BC 0, LMMM
        ld (LB_CMD+12),a
        ld (LB_CMD+16),a
        ld (LB_CMD+17),a
        ld (LB_CMD+18),a
        ld (LB_CMD+19),a
        dec a
        ld (LB_CMD+14),a
        ld (LB_CMD+15),a
        ld a,40h
        ld (LB_CMD+20),a
        ret
lb_send:                        ; LB_CMD into R#32-R#52 once the engine is idle (the run whole, the interrupts' state kept)
        push bc
        call r0_cewait
        ld hl,LB_CMD
        ld a,i
        push af
        di
        ld a,32
        out (V9_SEL),a
        ld bc,21*256+V9_REG
        otir
        pop af
        pop bc
        ret po
        ei
        ret
lb_dy:  ld hl,LY_C0+5           ; DY = canvas C's line 5
        ld a,c
        or a
        jr z,lbd1
        ld hl,LY_C1+5
lbd1:   ld (LB_CMD+6),hl
        ret

; --- the set-up (the van's first picture): the clean band from the window's names, both canvases, their names
lb_set: ld b,0                  ; the band's 12 rows x 32 columns: each name's pattern copied (LMMM 8 x 8)
lbs1:   push bc
        ld a,b
        add a,LB_R0
        call lb_rrow            ; LB_BUF = ring row A's columns 32-63
        pop bc
        push bc
        ld hl,LB_BUF
        ld c,0
lbs2:   push bc
        push hl
        ld e,(hl)
        inc hl
        ld a,(hl)
        and 1Fh
        ld d,a                  ; DE = the pattern
        ld a,e
        and 1Fh
        add a,a
        add a,a
        add a,a
        ld (LB_CMD),a           ; SX = 512 + (P mod 32) x 8
        ld a,2
        ld (LB_CMD+1),a
        ld (LB_CMD+5),a
        ld a,e
        and 0E0h
        ld l,a
        ld h,d
        srl h
        rr l
        srl h
        rr l
        ld (LB_CMD+2),hl        ; SY = (P / 32) x 8
        ld a,c
        add a,a
        add a,a
        add a,a
        ld (LB_CMD+4),a         ; DX = 512 + c x 8
        ld a,b
        add a,a
        add a,a
        add a,a
        ld l,a
        ld h,0
        ld de,LY_CL
        add hl,de
        ld (LB_CMD+6),hl        ; DY = the clean band's line r x 8
        ld hl,8
        ld (LB_CMD+8),hl
        ld (LB_CMD+10),hl
        ld a,0Ch
        ld (LB_CMD+13),a
        call lb_go
        pop hl
        inc hl
        inc hl
        pop bc
        inc c
        ld a,c
        cp 32
        jr nz,lbs2
        pop bc
        inc b
        ld a,b
        cp LB_NR
        jr nz,lbs1
        ld c,0                  ; both canvases from the clean band
        call lb_full
        ld c,1
        call lb_full
        ld hl,LY_VAN            ; the van's placeholder picture: 176 x 88 in colour 9, its first 16 x 32 clear
        ld (LB_CMD+6),hl
        ld hl,176
        ld (LB_CMD+8),hl
        ld hl,88
        ld (LB_CMD+10),hl
        ld hl,9999h
        call lb_fill
        ld hl,LY_VAN
        ld (LB_CMD+6),hl
        ld hl,16
        ld (LB_CMD+8),hl
        ld hl,32
        ld (LB_CMD+10),hl
        ld hl,0
        call lb_fill
        ld b,0                  ; the names: the band's rows to canvas 0 (columns 32-63) and canvas 1 (0-31)
lbn1:   push bc
        di
        ld a,b
        add a,LB_R0
        ld c,64
        call lb_wadr            ; row A, byte column C
        pop bc
        push bc
        ld a,b
        add a,LY_C0/8
        call lb_wrow
        pop bc
        push bc
        ld a,b
        add a,LB_R0
        ld c,0
        call lb_wadr
        pop bc
        push bc
        ld a,b
        add a,LY_C1/8
        call lb_wrow
        ei
        pop bc
        inc b
        ld a,b
        cp LB_NR
        jr nz,lbn1
        ld b,4                  ; the window's other rows (4-16, 29-30): columns 32-63 copied to 0-31
lbn2:   ld a,b
        cp LB_R0
        jr c,lbn3
        cp LB_R0+LB_NR
        jr c,lbn4
lbn3:   push bc
        call lb_rrow
        pop bc
        push bc
        di
        ld a,b
        ld c,0
        call lb_wadr
        ld hl,LB_BUF
        ld bc,64*256+V9_VRAM
        otir
        ei
        pop bc
lbn4:   inc b
        ld a,b
        cp 31
        jr nz,lbn2
        xor a
        ld (LB_SH),a
        ld hl,LB_BX
        ld b,4
lbz1:   ld (hl),a
        inc hl
        djnz lbz1
        dec a
        ld b,4
lbz2:   ld (hl),a
        inc hl
        djnz lbz2
        ld a,1
        ld (LB_ST),a
        ret

lb_full:                        ; canvas C = the clean band (256 x 96)
        xor a
        ld (LB_CMD),a
        ld (LB_CMD+4),a
        ld a,2
        ld (LB_CMD+1),a
        ld (LB_CMD+5),a
        ld hl,LY_CL
        ld (LB_CMD+2),hl
        call lb_dy
        ld hl,(LB_CMD+6)
        ld de,-5
        add hl,de
        ld (LB_CMD+6),hl
        ld hl,256
        ld (LB_CMD+8),hl
        ld hl,96
        ld (LB_CMD+10),hl
        ld a,0Ch
        ld (LB_CMD+13),a
        jp lb_go

lb_fill:                        ; LMMV of colour HL (FC) at DX 512, DY, NX, NY as set
        push hl
        xor a
        ld (LB_CMD+4),a
        ld a,2
        ld (LB_CMD+5),a
        ld a,0Ch
        ld (LB_CMD+13),a
        call lb_def
        pop hl
        ld (LB_CMD+16),hl
        ld a,20h
        ld (LB_CMD+20),a
        jp lb_send

lb_wrow:                        ; 32 names A x 32 + 0..31 to the write address set
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl               ; HL = A x 32
        ld b,32
lbw1:   ld a,l
        out (V9_VRAM),a
        ld a,h
        out (V9_VRAM),a
        inc hl
        djnz lbw1
        ret

lb_rrow:                        ; LB_BUF = ring row A's columns 32-63 (7E000h + A x 128 + 64)
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,0E040h
        add hl,de
        ld a,i
        push af
        di
        ld a,3                  ; R#3-R#5: the read address
        out (V9_SEL),a
        ld a,l
        out (V9_REG),a
        ld a,h
        out (V9_REG),a
        ld a,7
        out (V9_REG),a
        ld hl,LB_BUF
        ld bc,64*256+V9_VRAM
        inir
        pop af
        ret po
        ei
        ret

lb_wadr:                        ; the write address 7E000h + row A x 128 + C
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld b,0
        add hl,bc
        ld de,0E000h
        add hl,de
        ex de,hl
        ld a,7
        jp r0_wadri
        endif


        if (LAB == 63) | (LAB == 64)
; Lab 63 (m2j2, 2026-12-13; tools/mkrom.py --lab 63, never shipped): the pace of the rubble's strip under Way A (the
; m2j2 brief's forms (a) and (e): the van alone in layer A, its X scroll following the van, the arena's rubble composited
; into A's strip row). From the van's arrival (Tcl writes 5Ah into LB_ON: tools/v9k/m2j/m2j_lab.tcl's kinds), each
; picture whose van x or wheel frame differs from the shown buffer's draws the hidden buffer's strip with the commands
; and sizes the product takes, into layer A's canvas lines (1840-1895, never named on map 2: its scenes are (c)): the
; van's 8 strip lines over the 264 visible pixels from a clean source (LMMM, split at A's 256-pixel pattern rows and its
; 512-pixel ring), then the rubble's three pieces (48, 48 and 64 pixels at the arena's screen x 0, 96 and 176) with TP
; (LMMM) at the A-x the van's scroll gives them; then that buffer is the one shown. Nothing is shown: the cost alone.
LB:      equ tc_slot+406        ; (D296h) lab 62's place (msx/van.asm VR_BLK + 2 x SL_LEN = D296h)
LB_ON:   equ LB                 ; 5Ah: the lab on
LB_ST:   equ LB+1               ; 0: its keys to set (m2j_lab.tcl writes 0)
LB_SH:   equ LB+2               ; the buffer shown (0, 1)
LB_KY:   equ LB+3               ; each buffer's key: the van's x (word) and its wheel frame
LB_AX:   equ LB+9               ; the piece: A-x (word, 0-511), width (word), the source's x (word), its mode
LB_W:    equ LB+11
LB_SX:   equ LB+13
LB_MD:   equ LB+15              ; 0: the van's source (A-x rows), 1: the rubble's band (screen x)
LB_BY:   equ LB+16              ; the hidden buffer's first line (word)
LB_CMD:  equ LB+18              ; 21: R#32-R#52
LB_END:  equ LB+39
        if (LB < 0D296h) | (LB_END > tc_slot+512)
        error "msx/v9k/v9van.asm: lab 63's bytes off the tile cache's free tail"
        endif
LY_S0:   equ 1840               ; buffer 0 (A-x 0-255, then 256-511), buffer 1, the van's clean strip, the rubble's band
LY_S1:   equ 1856
LY_VS:   equ 1872
LY_RB:   equ 1888
VNX_ON:  equ tc_slot+64         ; msx/van.asm's VN: vn_on, vn_x (VN_XW), vn_wh
VNX_WH:  equ tc_slot+77
        if VN_XW != VNX_ON+2
        error "msx/v9k/v9van.asm: the van's state moved (msx/van.asm VN)"
        endif

vv_pic: ld a,(LB_ON)
        cp 5Ah
        ret nz
        ld a,(VNX_ON)
        or a
        ret z
        ld a,(LB_ST)
        or a
        jr nz,vv1
        inc a
        ld (LB_ST),a
        xor a
        ld (LB_SH),a
        ld hl,LB_KY
        ld b,6
vv0:    ld (hl),0FFh
        inc hl
        djnz vv0
vv1:    ld a,(LB_SH)            ; the shown buffer holds the van now: nothing to draw
        call vv_key
        ret z
        ld a,(LB_SH)
        xor 1
        ld c,a
        call vv_key
        jr z,vv_flip            ; the hidden one holds it: shown from this picture
        ld de,(VN_XW)
        ld (hl),e
        inc hl
        ld (hl),d
        inc hl
        ld a,(VNX_WH)
        ld (hl),a
        push bc
        call vv_draw
        pop bc
vv_flip:
        ld a,c
        ld (LB_SH),a
        ret

vv_key: ld l,a                  ; A = a buffer: HL -> its key; Z: the van's now (x, wheels); C kept
        add a,a
        add a,l
        ld e,a
        ld d,0
        ld hl,LB_KY
        add hl,de
        push hl
        ld de,(VN_XW)
        ld a,(hl)
        cp e
        jr nz,vk1
        inc hl
        ld a,(hl)
        cp d
        jr nz,vk1
        inc hl
        ld a,(VNX_WH)
        cp (hl)
vk1:    pop hl
        ret

        if LAB == 64
vv_draw:                        ; C = the hidden buffer: 12 composite cells, then 64 names
        ld hl,LY_S0
        ld a,c
        or a
        jr z,vw0
        ld hl,LY_S1
vw0:    ld (LB_BY),hl
        ld b,12
vw1:    push bc
        ld a,b                  ; the cell's place: x = 8 x (b - 1) in the buffer's first row
        dec a
        add a,a
        add a,a
        add a,a
        ld (LB_AX),a
        xor a
        ld (LB_MD),a
        call vw_cell            ; the van's cell, opaque
        ld a,1
        ld (LB_MD),a
        call vw_cell            ; the rubble's shifted cell with TP
        pop bc
        djnz vw1
        call r0_cewait
        ld a,i                  ; the strip row's 64 names (the lab: into the canvas's line 1904)
        push af
        di
        ld de,(1904*128) & 0FFFFh
        ld a,(1904*128) >> 16
        call r0_wadri
        ld hl,VNX_ON
        ld bc,128*256+V9_VRAM
        otir
        pop af
        ret po
        ei
        ret
vw_cell:
        ld a,(LB_AX)
        ld (LB_CMD),a           ; SX: the source's same x (the van's clean strip, or the rubble's band)
        ld (LB_CMD+4),a         ; DX
        xor a
        ld (LB_CMD+1),a
        ld (LB_CMD+5),a
        ld hl,LY_VS
        ld a,(LB_MD)
        or a
        jr z,vwc1
        ld hl,LY_RB
vwc1:   ld (LB_CMD+2),hl
        ld hl,(LB_BY)
        ld (LB_CMD+6),hl
        ld hl,8
        ld (LB_CMD+8),hl
        ld (LB_CMD+10),hl
        jp vs_cmd
        endif
        if LAB == 63
vv_draw:                        ; C = the hidden buffer
        ld hl,LY_S0
        ld a,c
        or a
        jr z,vd0
        ld hl,LY_S1
vd0:    ld (LB_BY),hl
        ld hl,(VN_XW)           ; the van's window x: vn_x - camxw - 79; A's scroll x = -that, mod 512
        ld de,(camxw)
        or a
        sbc hl,de
        ld de,79
        sbc hl,de
        ex de,hl
        ld hl,0
        or a
        sbc hl,de
        ld a,h
        and 1
        ld h,a
        push hl                 ; the scroll's A-x
        ld (LB_AX),hl
        ld hl,264
        ld (LB_W),hl
        xor a
        ld (LB_MD),a
        call vv_split           ; the van's strip over the visible pixels
        ld a,1
        ld (LB_MD),a
        pop hl
        push hl
        ld de,0
        ld bc,48
        call vv_rub
        pop hl
        push hl
        ld de,96
        ld bc,48
        call vv_rub
        pop hl
        ld de,176
        ld bc,64
vv_rub: ld (LB_SX),de           ; HL = the scroll's A-x, DE = the piece's screen x, BC = its width
        add hl,de
        ld a,h
        and 1
        ld h,a
        ld (LB_AX),hl
        ld (LB_W),bc
vv_split:                       ; (LB_AX, LB_W) in pieces that end at A's 256-pixel rows
        ld hl,(LB_W)
        ld a,h
        or l
        ret z
        ld a,(LB_AX)            ; n = min(w, 256 - (ax mod 256))
        neg
        ld e,a
        ld d,0
        jr nz,vs1
        inc d                   ; (ax mod 256 = 0: 256)
vs1:    or a
        sbc hl,de
        jr nc,vs2
        add hl,de               ; w < n: n = w
        ex de,hl
vs2:    ld (LB_CMD+8),de        ; NX
        ld a,(LB_MD)
        or a
        ld a,(LB_AX)
        ld b,a                  ; B = DX's low byte
        ld hl,LY_VS
        jr z,vs3
        ld a,(LB_SX)
        ld hl,LY_RB
        jr vs4
vs3:    ld a,(LB_AX+1)          ; the van's source: the same A-x row as the destination's
        or a
        jr z,vs4a
        ld de,8
        add hl,de
vs4a:   ld a,b
vs4:    ld (LB_CMD),a           ; SX (layer A: high byte 0)
        xor a
        ld (LB_CMD+1),a
        ld (LB_CMD+5),a
        ld (LB_CMD+2),hl        ; SY
        ld a,b
        ld (LB_CMD+4),a         ; DX
        ld hl,(LB_BY)
        ld a,(LB_AX+1)
        or a
        jr z,vs5
        ld de,8
        add hl,de
vs5:    ld (LB_CMD+6),hl        ; DY
        ld hl,8
        ld (LB_CMD+10),hl       ; NY
        call vs_cmd
        jp vs7
        endif
vs_cmd: xor a
        ld (LB_CMD+12),a        ; ARG
        ld (LB_CMD+16),a
        ld (LB_CMD+17),a
        ld (LB_CMD+18),a
        ld (LB_CMD+19),a
        dec a
        ld (LB_CMD+14),a
        ld (LB_CMD+15),a
        ld a,(LB_MD)
        or a
        ld a,0Ch                ; WC = SC
        jr z,vs6
        ld a,1Ch                ; TP
vs6:    ld (LB_CMD+13),a
        ld a,40h                ; LMMM
        ld (LB_CMD+20),a
        call r0_cewait
        ld hl,LB_CMD
        ld a,i
        push af
        di
        ld a,32
        out (V9_SEL),a
        ld bc,21*256+V9_REG
        otir
        pop af
        ret po
        ei
        ret
        if LAB == 63
vs7:    ld de,(LB_CMD+8)        ; the next piece: ax += n (mod 512), w -= n, sx += n
        ld hl,(LB_AX)
        add hl,de
        ld a,h
        and 1
        ld h,a
        ld (LB_AX),hl
        ld hl,(LB_SX)
        add hl,de
        ld (LB_SX),hl
        ld hl,(LB_W)
        or a
        sbc hl,de
        ld (LB_W),hl
        jp vv_split
        endif
        endif

        if (LAB != 62) & (LAB != 63) & (LAB != 64)
vv_pic: ret
        endif
