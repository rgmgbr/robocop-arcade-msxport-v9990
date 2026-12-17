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

; --- (m2j2) Way A: map 2's van alone in layer A (docs/V9990_MAP2_PLAN.md T2 and M2J2). From T (ED_PH 1: msx/van.asm
; writes VV_PH 0) FAR33's m4_chk calls vv_hook first each picture. v9_pic runs it with v9_ready 0, so the blank leaves
; the VRAM's pointers and SATBUF alone meanwhile (msx/v9k/v9r.asm vq_s), and the line interrupts write only the palette:
; each pointer is set with the interrupts off, each run made with them on. Its steps, a few a picture:
;   1. layer B's names of the window's 28 rows again in the ring's other half (row + 32), each name + 1024;
;   2. layer B's patterns n of the map (VV_NBR rows) re-indexed into n + 1024 (48000h on) for bank 0 at T (d2s's B0_L5:
;      vv_nlo, vv_nhi from tools/v9k/m2j2/mkv9van.py), through a 256-byte table and a run in RAM (vv_ram, VZ_RAM);
;   3. layer A's cells of those rows (the rubble, palette 13) laid over their B cells into new B patterns from VV_NC0,
;      named in the copy (the arena's depth, form (d): docs/V9990_PLAN.md M2J2);
;   4. layer A's rows 32-63 emptied; 5. the van's names (wheel frame 1) there from VV_R1;
;   6. its 150 patterns into layer A's canvas lines (V9_CVY: map 2's scenes draw no canvas), a ZX0 stream a picture;
;   7. the switch, in the blank that shows the picture: layer B's Y + 256 (page 0's nyregb), layer A at the van and
;      bank 0's colours B0_L5 (VV_REC: a scene record of ours, scn_ptr, scn_pend);
;   8. layer A's rows 0-31 emptied, the van's names (wheel frame 2) there from VV_R2: the wheels' turn is layer A's Y.
; From 7 on, each picture: layer A's X from the van's x and its Y by the wheels' frame; the hit's flash (vn_fl: entries
; 9-15 from B0_flash_L5's); RoboCop, the shots and the bullets in front of layer A (vv_front, d3_scl2's rule).
        include "m2j2.inc"      ; (tools/v9k/m2j2/mkv9van.py) the blob's offsets, the van's box, the nibble tables
VV_REC:  equ tc_slot+64+47      ; msx/van.asm VN+47: our scene record (+2 its flags 0, +35 entries 1-15 to VN+126; the
VV_PH:   equ VV_REC+3           ;   bytes +3 to +34 are never read through scn_ptr): the job's step (msx/van.asm: 0 at T)
VV_K:    equ VV_REC+4           ; the step's count
VV_FS:   equ VV_REC+5           ; 1: the flash's colours shown
VV_OFF:  equ VV_REC+6           ; vz_v9's last offset (its low byte; 0: 256)
VV_R0:   equ VV_REC+7           ; the window's first name row (layer B's Y at T / 8)
VV_NC:   equ VV_REC+8           ; word: the next composite pattern
VV_AN:   equ VV_REC+14          ; word: a composite's A pattern
VV_BN:   equ VV_REC+16          ; word: its B pattern
VV_DH:   equ VV_REC+20          ; (m2j3) 1 while layer B shows the ring's first half (the door: msx/van.asm vn_dstep)
VV_DS:   equ VV_REC+21          ; (m2j3) the door's step (msx/van.asm)
VV_RGBR: equ VV_REC+35          ; the record's colours (entries 1-15)
VV_VX:   equ tc_slot+66         ; msx/van.asm vn_x, vn_wh, vn_fl
VV_VWH:  equ tc_slot+77
VV_VFL:  equ tc_slot+82
VV_R1:   equ 46                 ; wheel frame 1's first name row in layer A (the window: rows 32-59)
VV_R2:   equ 14                 ; frame 2's (the window: rows 0-27)
VV_PB:   equ V9_CVY/8*32        ; the van's first pattern in layer A (the canvas's line V9_CVY)
VV_NC0:  equ 1952               ; the composites' B patterns (past n + 1024 for the map's n < 928)
VV_NCX:  equ 2048               ; (m2tf) the composites' end: msx/van.asm's VD_P0, the door's first pattern (2048-2087)
        if VV_NCX > 2048
        error "msx/v9k/v9van.asm: the composites past the door's patterns (msx/van.asm VD_P0 2048)"
        endif
VV_OFFX: equ 300                ; the box's screen x while there is no van (off the window, no wrap)
VAN_Y:   equ 735                ; msx/van.asm's (the van's y: its box's top VAN_Y + VV_DY)
VV_BUF:  equ SATBUF             ; (free while v9_ready is 0: v9_pic builds it after scn_check)
VZ_RAM:  equ SATBUF+256         ; the RAM part's place (vv_ram)
VV_NBR:  equ 29                 ; layer B's rows of map 2's patterns (913 the last named: m2j's vram_arena)
        if (VV_RGBR+45 > tc_slot+64+145) | (VV_PH != tc_slot+114) | (VV_BN+2 > VV_RGBR) | (VN_XW != VV_VX)
        error "msx/v9k/v9van.asm: Way A's state off msx/van.asm's free part (VN+47 to VN+144: vj_l, the V9938's job)"
        endif
        if (V9_CVY & 7) | (VV_PB+VV_NP > 8192) | (VV_NROW != 5) | ((VV_PB+32*VV_NROW-1)/32*8 >= 2032) | (SATBUF & 255)
        error "msx/v9k/v9van.asm: the van's patterns off layer A's canvas lines, or its streams not five"
        endif
        if (VV_REC != tc_slot+M2_VREC) | (VV_R1 != M2_VVR1) | (VV_W != M2_VVW) | (VV_H != M2_VVH) | (VV_G1 != M2_VVG1) | (VV_PB != M2_VVPB) | (scn_ptr != M2_SCNP) | (scn_pend != M2_SCNP-1)
        error "msx/v9k/v9van.asm: Way A's record, frame 1 grid or scn_ptr off msx/v9k/v9ram.inc's M2_VV* (FAR34's shutters, m2dth)"
        endif
        if (VV_PH != tc_slot+M2_VREC+M2_VPH) | (VV_K != tc_slot+M2_VREC+M2_VK) | (VV_R0 != tc_slot+M2_VREC+M2_VR0) | (VV_NC != tc_slot+M2_VREC+M2_VR0+1) | (VV_DH != tc_slot+M2_VREC+M2_VDH) | (VV_DS != tc_slot+M2_VREC+M2_VDH+1) | (VV_RGBR != tc_slot+M2_VREC+35) | (M2_VMK >= 35) | (VV_BN+1 >= tc_slot+M2_VREC+M2_VSV)
        error "msx/v9k/v9van.asm: Way A's fields off msx/v9k/v9ram.inc's M2_VV*, or m2dth's kept bytes (+22 to +29) not free"
        endif

vv_hook:                        ; (m4_chk's first: C, DE kept)
        push bc
        push de
        call vh0
        pop de
        pop bc
        ret
vh0:    ld a,(scn_cur)          ; the round's start (scn_cur 0FFh): the job again from T
        inc a
        jr nz,vh1
        ld (VV_PH),a
        ld (VV_DH),a            ; (m2j3) the door's too: layer B's second half, its first step
        ld (VV_DS),a
vh1:    ld a,(ED_PH)
        or a
        ret z
        ld a,(VV_PH)
        cp 7
        jp nc,vs7
        add a,a
        add a,vh_tab & 255
        ld l,a
        ld h,vh_tab >> 8
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        jp (hl)
vh_tab: dw vs0, vs1, vs2, vs3, vs4, vs5, vs6
        if (vh_tab & 255) > 242
        error "msx/v9k/v9van.asm: vh_tab across a page"
        endif

vs0:    ld a,(COLQ)             ; no column owed (the camera stands from T: cols_queue writes no more)
        or a
        ret nz
        ld hl,(M2_NYREG)        ; layer B's Y (cam_regs2's, this picture)
        ld a,l
        srl h
        rra
        srl a
        srl a
        ld (VV_R0),a
        xor a
        ld (VV_K),a
        ld hl,VV_NC0
        ld (VV_NC),hl
        ld a,1
        ld (VV_PH),a
        ret

vs1:    ld b,7                  ; 1: seven rows of names a picture
vs1a:   push bc
        ld hl,VV_K
        ld a,(hl)
        cp 28
        jr z,vv_next
        inc (hl)
        ld c,a
        ld a,(VV_R0)
        add a,c
        call vv_nrow            ; DE = the row's offset in a ring
        ld a,d
        add a,0E0h
        ld d,a
        ld a,7
        call vv_radr
        ld a,d
        xor 10h                 ; + 32 rows
        ld d,a
        ld a,7
        call r0_wadr
        ld bc,64*256+V9_VRAM
vs1b:   in a,(c)                ; a name: its low byte as it is, its high byte + 4 (+ 1024)
        out (c),a
        in a,(c)
        add a,4
        out (c),a
        djnz vs1b
        pop bc
        djnz vs1a
        ret
vv_next:                        ; the step's end (its loop's BC on the stack)
        pop bc
vv_nx2: xor a
        ld (VV_K),a
        ld hl,VV_PH
        inc (hl)
        ret

vs2:    call vv_ram             ; 2: six rows of B patterns a picture, re-indexed by the RAM part's table (VV_BUF)
        call vt_tab
        ld b,6
vs2a:   push bc
        ld hl,VV_K
        ld a,(hl)
        cp VV_NBR
        jr z,vv_next
        inc (hl)
        add a,a
        add a,a
        ld d,a
        ld e,0
        ld a,4
        call vv_radr            ; 40000h + row x 1 KiB
        ld a,d
        add a,80h
        ld d,a
        ld a,4
        call r0_wadr            ; 48000h + row x 1 KiB: pattern n + 1024
        ld hl,VV_BUF
        ld bc,V9_VRAM
        ld e,4
        call vt_run
        pop bc
        djnz vs2a
        ret
vv_tr:  ld e,a                  ; (vv_comp) A = two pixels (scene 3's) -> B0_L5's (H = the tables' page; E, D, L spent)
        and 0Fh
        add a,vv_nlo & 255
        ld l,a
        ld d,(hl)
        ld a,e
        rrca
        rrca
        rrca
        rrca
        and 0Fh
        add a,vv_nhi & 255
        ld l,a
        ld a,(hl)
        or d
        ret
vv_ram: ld hl,vz_rom            ; the RAM part into SATBUF's second half (free while v9_ready is 0)
        ld de,VZ_RAM
        ld bc,vz_end-VZ_RAM
        ldir
        ret

vs3:    ld b,7                  ; 3: seven rows of layer A's names a picture, each cell over its B cell
vs3l:   push bc
        call vs3r
        pop bc
        ld a,(VV_PH)
        cp 3
        ret nz
        djnz vs3l
        ret
vs3r:   ld hl,VV_K
        ld a,(hl)
        cp 28
        jp z,vv_nx2
        inc (hl)
        ld c,a
        ld a,(VV_R0)
        add a,c
        call vv_nrow
        push de
        ld a,d
        add a,0C0h
        ld d,a
        ld a,7
        ld hl,VV_BUF+128
        ld b,128
        call vv_rdn             ; layer A's names of the row (IX's), layer B's 128 bytes before them
        pop de
        push de
        ld a,d
        add a,0E0h
        ld d,a
        ld a,7
        ld hl,VV_BUF
        ld b,128
        call vv_rdn
        pop de
        ld ix,VV_BUF+128
        ld b,64
vs3a:   ld a,(ix+0)
        ld l,a
        ld a,(ix+1)
        and 1Fh
        ld h,a
        or l
        jr z,vs3n               ; an empty cell (layer A's pattern 0)
        push bc
        push de
        ld (VV_AN),hl
        ld l,(ix-128)
        ld a,(ix-127)
        and 1Fh
        ld h,a
        ld (VV_BN),hl
        call vv_comp            ; (CY: no slot left)
        pop de
        pop bc
        jr c,vs3n
        push bc
        push de
        ld a,64                 ; the copy's name at this column: the composite (7E000h + (row + 32) x 128
        sub b                   ; + column x 2)
        add a,a
        add a,e
        ld e,a
        ld a,d
        xor 10h
        or 0E0h
        ld d,a
        ld a,7
        call r0_wadr
        ld hl,(VV_NC)
        dec hl
        ld a,l
        out (V9_VRAM),a
        ld a,h
        out (V9_VRAM),a
        pop de
        pop bc
vs3n:   inc ix
        inc ix
        djnz vs3a
        ret

vv_comp:                        ; VV_AN over VV_BN into B pattern VV_NC (then + 1), re-indexed; CY: none left
        ld hl,(VV_NC)
        ld de,VV_NCX
        or a
        sbc hl,de
        ccf
        ret c
        ld hl,(VV_AN)
        call vv_pa
        ld hl,VV_BUF+256
        call vv_rd8             ; layer A's 8 lines
        ld hl,(VV_BN)
        call vv_pa
        add a,4
        ld hl,VV_BUF+288
        call vv_rd8             ; layer B's
        ld hl,VV_BUF+256
        ld b,32
vk1:    ld c,(hl)               ; A's two pixels over B's (0: B's), then re-indexed
        push hl
        ld de,32
        add hl,de
        ld e,(hl)
        pop hl
        ld a,c
        and 0F0h
        jr nz,vk2
        ld a,e
        and 0F0h
vk2:    ld d,a
        ld a,c
        and 0Fh
        jr nz,vk3
        ld a,e
        and 0Fh
vk3:    or d
        push hl
        ld h,vv_nlo >> 8
        call vv_tr
        pop hl
        ld (hl),a
        inc hl
        djnz vk1
        ld hl,(VV_NC)
        push hl
        inc hl
        ld (VV_NC),hl
        pop hl
        call vv_pa
        add a,4
        ld hl,VV_BUF+256
        ld b,8
vk4:    push bc
        call r0_wadr
        ld bc,4*256+V9_VRAM
        otir
        ex de,hl
        ld bc,128
        add hl,bc
        ex de,hl
        pop bc
        djnz vk4
        or a
        ret

vs4:    ld a,(VV_K)             ; 4: layer A's rows 32-63 emptied, 2 KiB a picture
        cp 2
        jp z,vv_nx2
        add a,a
        add a,a
        add a,a
        add a,0D0h
        call vv_zero
        ld hl,VV_K
        inc (hl)
        ret
vv_zero:                        ; A = the high byte of 7xxxxh's 2 KiB (layer A's names): zeros
        ld d,a
        ld e,0
        ld a,7
        call r0_wadr
        xor a
        ld bc,8
vz0:    out (V9_VRAM),a
        djnz vz0
        dec c
        jr nz,vz0
        ret

vs5:    ld hl,V9VN_AT+VV_G1     ; 5: wheel frame 1's names
        ld c,VV_R1
        call vv_grid
        jp vv_nx2
vv_grid:                        ; HL = a grid (in the blob), C = its first name row in layer A: its names
        ld a,(sh_8)
        push af
        ld a,V9VN_BANK
        call map8
        ld b,VV_H
vg1:    push bc
        ld a,c
        call vv_nrow
        ld a,d
        add a,0C0h
        ld d,a
        ld a,7
        call r0_wadr
        ld b,VV_W
vg2:    ld a,(hl)
        inc hl
        or a
        jr z,vg3
        add a,(VV_PB-1) & 255
        out (V9_VRAM),a
        ld a,(VV_PB-1) >> 8
        adc a,0
        out (V9_VRAM),a
        djnz vg2
        jr vg4
vg3:    out (V9_VRAM),a
        out (V9_VRAM),a
        djnz vg2
vg4:    pop bc
        inc c
        djnz vg1
        pop af
        jp map8

vs6:    call vv_ram             ; 6: two streams of the van's patterns a picture (vz_v9 in RAM)
        call vs6s
        ld a,(VV_PH)
        cp 6
        ret nz
vs6s:   ld a,(sh_8)
        push af
        ld a,V9VN_BANK
        call map8
        ld a,(VV_K)
        add a,a
        add a,vz_tab & 255
        ld l,a
        ld h,vz_tab >> 8
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld a,(VV_K)
        add a,a
        add a,a
        add a,(VV_PB/32*1024) >> 8
        ld d,a
        ld e,0
        ld a,(VV_PB/32*1024) >> 16
        call r0_wadr
        call vz_v9
        pop af
        call map8
        ld hl,VV_K
        inc (hl)
        ld a,(hl)
        cp VV_NROW
        ret c
        jp vv_nx2
vz_tab: dw V9VN_AT+VV_Z0, V9VN_AT+VV_Z1, V9VN_AT+VV_Z2, V9VN_AT+VV_Z3, V9VN_AT+VV_Z4
        if ((vz_tab & 255) > 246) | ((VV_PB/32*1024) & 0FFh) | ((((VV_PB/32*1024) >> 8) & 255) > 0EFh)
        error "msx/v9k/v9van.asm: vz_tab across a page, or the canvas's rows off a 4 KiB run"
        endif

vs7:    jr nz,vs8               ; 7: the switch (Z from vh1's cp 7)
        ld a,(sh_8)
        push af
        ld a,V9VN_BANK
        call map8
        ld hl,V9VN_AT+VV_RGB
        ld de,VV_RGBR
        ld bc,45
        ldir
        pop af
        call map8
        xor a
        ld (VV_REC+2),a         ; its flags: no class drawn into layer A (ovf_draw)
        ld (VV_FS),a
        ld (VV_K),a
        ld hl,VV_REC
        ld (scn_ptr),hl
        inc a
        ld (scn_pend),a
        ld a,8
        ld (VV_PH),a
        jr vr0
vs8:    cp 9                    ; 8: layer A's rows 0-31 emptied, then wheel frame 2's names
        jr z,vs9
        ld a,(VV_K)
        cp 2
        jr z,vs8n
        add a,a
        add a,a
        add a,a
        add a,0C0h
        call vv_zero
        ld hl,VV_K
        inc (hl)
        jr vr0
vs8n:   ld hl,V9VN_AT+VV_G2
        ld c,VV_R2
        call vv_grid
        ld a,9
        ld (VV_PH),a
        jr vr0
vs9:    ld a,(ED_PH)            ; 9: (m2j3) the door's step (msx/van.asm vn_dstep, FAR8), then the picture's scrolls.
        cp 2                    ; (m2pf3) the door's step only from vn_init's tick on (ED_PH 2): before it, vn_sm holds
        jr c,vr0                ; the tile cache's bytes (FFh: the door began at T + 60 when this step came first)
        ld hl,FAR_AT+12
        ld a,FAR8_BANK
        call fx_far
vr0:    ld hl,(M2_NYREG)        ; the picture's scrolls: layer B's Y + 256 (nyregb; m2j3: + 0 while VV_DH, the door's
        push hl                 ; half)
        ld a,(VV_DH)
        xor 1
        add a,h
        and 1
        ld h,a
        ld (M2_NYREG+2),hl
        pop hl
        ld de,VV_R1*8-(VAN_Y+VV_DY)
        ld a,(VV_PH)
        cp 9
        jr nz,vr1
        ld a,(VV_VWH)
        cp 2
        jr nz,vr1
        ld de,VV_R2*8-(VAN_Y+VV_DY)
vr1:    add hl,de               ; layer A's Y: the frame's first row at the box's line
        ld a,h
        and 1
        ld h,a
        ld (M2_NYREG),hl
        ld hl,-VV_OFFX
        ld a,(ED_PH)            ; (the van's state from van_spawn on: ED_PH 2, msx/van.asm vn_init's tick)
        cp 2
        jr c,vr2
        ld hl,(camxw)           ; layer A's X: the box's left edge (vn_x + VV_DX) at its screen x
        ld de,(VV_VX)
        or a
        sbc hl,de
        ld de,-VV_DX
        add hl,de
vr2:    ld a,l
        and 7
        ld (nxreg),a
        srl h
        rr l
        srl h
        rr l
        srl h
        rr l
        ld a,l
        and 63
        ld (nxreg+1),a
        ld a,(ED_PH)            ; the hit's flash
        cp 2
        ld a,0
        jr c,vr3
        ld a,(VV_VFL)
        or a
        jr z,vr3
        ld a,1
vr3:    ld hl,VV_FS
        cp (hl)
        ret z
        ld (hl),a
        ld hl,V9VN_AT+VV_RGB+24
        or a
        jr z,vr4
        ld hl,V9VN_AT+VV_FLR
vr4:    ld a,(sh_8)
        push af
        ld a,V9VN_BANK
        call map8
        ld de,VV_RGBR+24
        ld bc,21
        ldir
        pop af
        call map8
        ld a,1
        ld (scn_pend),a
        ret

vv_front:                       ; (d3_scl2) C = the first entry that may go behind layer A: hud_n, or once the van is
        ld a,(hud_n)            ; in layer A the bullets' end (RoboCop, the shots, the sparks and the bullets in front)
        ld c,a
        ld a,(ED_PH)
        or a
        ret z
        ld a,(VV_PH)
        cp 8
        ret c
        ld a,(g_ebe)
        cp c
        ret c
        ld c,a
        ret

; --- (m2j3) the van's sprites, list 3 in front of layer A (docs/V9990_MAP2_PLAN.md T2; MAME m2n's lists), from d3_scl2
; before list 4: its riders as their blocks hold them (msx/van.asm VR_BLK: alive, and killed while no sprite slot took
; them: b8), then its parts at its x, y as draw_0c's list 3 (the first on top): the gunman's flash, the gunman, the smoke
; (map 2's set: M2_VAN, tools/v9k/m2j3/m2j3_extra.py), green in the hit's flash (G_ON: put_s2's green copies, MAME m2n
; 1338-1340: the gunman's cells turn palette 15 with the body). VV_S0-VV_S1: the group's entries, for vv_part.
VV_S0:   equ VV_REC+18          ; the group's first entry and the one past its last (VV_S1 = VV_S0: none)
VV_S1:   equ VV_REC+19
VV_RB:   equ VN_PS+60           ; msx/van.asm VR_BLK (its two riders' blocks, SL_LEN each)
VV_VGD:  equ tc_slot+75         ; msx/van.asm vn_gd (the gunman's frame, his flash's in the high nibble), vn_sm (the smoke)
VV_VSM:  equ tc_slot+84
VV_WO:   equ 9                  ; a passenger's way out (msx/van.asm x_vb_run: VN_WO's ticks left): list 2 (behind the
                                ; body) while 9 or more are left (its ticks 1-16), list 5 after (MAME m2n: 16 ticks)
vv_spr: ld a,(ED_PH)            ; (the van's RAM from T, its state from van_spawn on, as vr0's)
        cp 2
        ret c
        ld a,(nsat)
        ld (VV_S0),a
        ld (VV_S1),a
        ld a,(VV_PH)
        cp 8
        ret c
        ld ix,VV_RB
        call M2OS+3
        ld ix,VV_RB+SL_LEN
        call M2OS+3
        ld hl,(VV_VX)
        ld de,VAN_Y
        call r0_anchor
        ld a,(VV_VFL)
        ld (G_ON),a
        ld ix,VV_RB             ; (the marks' id)
        ld a,(VV_VGD)
        cp 10h
        ld hl,M2_VAN+2
        call nc,r0_entrec
        ld a,(VV_VGD)
        and 0Fh
        ld de,M2_VAN-1
        call nz,vsp_rec
        ld a,(VV_VSM)
        ld de,M2_VAN+2
        or a
        call nz,vsp_rec
        xor a
        ld (G_ON),a
        ld a,(nsat)
        ld (VV_S1),a
        ret
vsp_rec:                        ; A = a frame (1 on), DE = the part's ENTAB number less 1: its record
        ld l,a
        ld h,0
        add hl,de
        jp r0_entrec

; vv_part (d3_scl2's end, after its bit-5 loop): while the van's group is drawn, the play's entries past RoboCop's,
; the shots' and the bullets' (vv_front's C) in front of layer A by list: the group, list 4, a passenger once out of
; the van (list 5) and a killed rider in the slot up high (msx/van.asm vn_flist's blocks, VV_FL, against the marks'
; ids); the rest behind it (lists 1 and 2). Then the front ones first in the table, the order kept in each part (at a
; dot the table's first sprite claims it: a bit-5 one listed before would hide a front one where layer A is opaque):
; msx/van.asm vn_sort (FAR8, FAR_AT+9) through COLQ's room (the camera stands in the arena: no column owed, count 0).
VV_FL:   equ VV_REC+80          ; msx/van.asm VN_FL (VN+127): the count, then the blocks
VV_TMP:  equ COLQ+1             ; (the back entries, at most VV_TMN)
VV_TMN:  equ (HUDG-COLQ-1)/4
vv_part:
        ld a,(ED_PH)
        cp 2
        ret c
        ld a,(VV_S0)
        ld hl,VV_S1
        sub (hl)
        ret z
        neg
        ld b,a                  ; the group: bit 5 off
        ld a,(VV_S0)
        call vpt_clr
        ld a,(VV_FL)            ; the marks of the crew in front: bit 5 off
        or a
        jr z,vpt_sort
        ld a,(nobj)
        cp OB_MAX+1
        jr nc,vpt_sort
        or a
        jr z,vpt_sort
        ld b,a
        ld hl,OBJT
        ld de,OBJI
vpt_m:  push bc
        push hl
        push de
        ex de,hl
        ld e,(hl)
        inc hl
        ld d,(hl)               ; DE = its id
        ld hl,VV_FL
        ld b,(hl)
vpt_f:  inc hl
        ld a,(hl)
        inc hl
        cp e
        jr nz,vpt_f2
        ld a,(hl)
        cp d
        jr z,vpt_y
vpt_f2: djnz vpt_f
        pop de
        pop hl
        pop bc
        jr vpt_n
vpt_y:  pop de
        pop hl
        pop bc
        push bc
        push hl
        push de
        ld c,(hl)               ; its first entry, then the next mark's (or nsat)
        ld a,b
        dec a
        ld a,(nsat)
        jr z,vpt_e
        inc hl
        inc hl
        ld a,(hl)
vpt_e:  sub c
        jr z,vpt_z
        jr c,vpt_z
        ld b,a
        ld a,c
        call vpt_clr
vpt_z:  pop de
        pop hl
        pop bc
vpt_n:  inc hl
        inc hl
        inc de
        inc de
        djnz vpt_m
vpt_sort:
        ld a,(COLQ)             ; (COLQ's room free: no column owed)
        or a
        ret nz
        call vv_front           ; C = the first entry that may go behind layer A
        ld a,(nsat)
        sub c
        ret z
        ret c
        cp VV_TMN+1
        ret nc                  ; (too many for the room: the table as it is, bit 5 kept)
        ld l,c
        ld c,a
        ld h,0
        add hl,hl
        add hl,hl
        ld de,SATBUF
        add hl,de
        ex de,hl
        ld ix,VV_TMP
        ld hl,FAR_AT+9
        ld a,FAR8_BANK
        jp fx_far
vpt_clr:                        ; A = an entry, B > 0 entries: bit 5 off
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        ld de,SATBUF+3
        add hl,de
        ld de,4
vpc1:   res 5,(hl)
        add hl,de
        djnz vpc1
        ret
        if VV_TMN < 64
        error "msx/v9k/v9van.asm: vv_part's room"
        endif

vv_nrow:                        ; A = a name row (mod 64) -> DE = its offset in a ring (row x 128)
        and 63
        ld d,a
        rrca
        and 80h
        ld e,a
        ld a,d
        srl a
        ld d,a
        ret
vv_radr:                        ; the VRAM read address A:DE (A = bits 18-16), the run whole (interrupts off)
        push af
        di
        ld a,3
        out (V9_SEL),a
        ld a,e
        out (V9_REG),a
        ld a,d
        out (V9_REG),a
        pop af
        out (V9_REG),a
        ei
        ret
vv_rdn: call vv_radr            ; B bytes from A:DE into HL
        ld c,V9_VRAM
        inir
        ret
vv_pa:  ld a,l                  ; HL = a pattern's number -> A:DE its line 0 in its layer's area (row n / 32)
        and 31
        add a,a
        add a,a
        ld e,a
        ld a,l
        rlca
        rlca
        rlca
        and 7
        ld d,a
        ld a,h
        add a,a
        add a,a
        add a,a
        or d
        ld d,a
        and 63
        add a,a
        add a,a
        ld h,a
        ld a,d
        rlca
        rlca
        and 3
        ld d,h
        ret
vv_rd8: ld b,8                  ; 8 lines of a pattern (A:DE line 0) into HL, 4 bytes each
vr8:    push bc
        ld b,4
        call vv_rdn
        ex de,hl
        ld bc,128
        add hl,bc
        ex de,hl
        pop bc
        djnz vr8
        ret
        if ((vv_nlo >> 8) != (vv_nhi+15) >> 8) | ((vv_nlo & 255) > 240)
        error "msx/v9k/v9van.asm: the nibble tables across a page"
        endif

vz_rom:                         ; the RAM part (vv_ram copies it to VZ_RAM): the table, the re-index run, the unpacker
        org VZ_RAM
vt_tab: ld hl,VV_BUF            ; VV_BUF's 256 bytes: T(v) = B0_L5's pair for scene 3's pair v (vv_nhi, vv_nlo)
        ld d,vv_nlo >> 8
vtt1:   ld a,l
        and 0Fh
        add a,vv_nlo & 255
        ld e,a
        ld a,(de)
        ld b,a
        ld a,l
        rrca
        rrca
        rrca
        rrca
        and 0Fh
        add a,vv_nhi & 255
        ld e,a
        ld a,(de)
        or b
        ld (hl),a
        inc l
        jr nz,vtt1
        ret
vt_run: in l,(c)                ; H = VV_BUF's page, C = V9_VRAM, B 0, E the KiB: the bytes re-indexed from the read
        ld a,(hl)               ; address to the write address
        out (c),a
        djnz vt_run
        dec e
        jr nz,vt_run
        ret
vz_v9:                          ; msx/v9k/v9unz.asm's zx_v9 (its last offset in VV_OFF, not its operand):
        ld de,VV_BUF            ; HL -> the stream (its bank at 8000h), the VRAM's write address set; the ring at SATBUF
        ld a,1
        ld (VV_OFF),a
        ld a,080h
        ex af,af'
zw_lit: call zw_eli
        ld a,c
        dec bc
        inc b
        ld c,b
        ld b,a
zw_l1:  ld a,(hl)
        out (V9_VRAM),a
        ld (de),a
        inc hl
        inc e
        djnz zw_l1
        dec c
        jr nz,zw_l1
        ex af,af'
        add a,a
        call z,zw_rl
        jr c,zw_new
        ex af,af'
        call zw_eli
zw_cp:  push hl
        ld a,c
        dec bc
        inc b
        ld c,b
        ld b,a
        ld a,(VV_OFF)
        ld l,a
        ld a,e
        sub l
        ld l,a
        ld h,d
zw_c1:  ld a,(hl)
        out (V9_VRAM),a
        ld (de),a
        inc l
        inc e
        djnz zw_c1
        dec c
        jr nz,zw_c1
        pop hl
        ex af,af'
        add a,a
        call z,zw_rl
        jr c,zw_new
        ex af,af'
        jr zw_lit
zw_new: ld bc,1
zw_m1:  add a,a
        call z,zw_rl
        jr c,zw_m2
        add a,a
        call z,zw_rl
        ccf
        rl c
        rl b
        jr zw_m1
zw_m2:  ex af,af'
        dec b
        ret z
        ld a,c
        and 1
        rrca
        ld c,a
        ld a,(hl)
        inc hl
        srl a
        push af
        ld b,a
        ld a,c
        sub b
        ld (VV_OFF),a
        pop af
        ld bc,1
        jr c,zw_n2
        ex af,af'
        add a,a
        call z,zw_rl
        rl c
        rl b
        call zw_e1
zw_n2:  inc bc
        jr zw_cp
zw_eli: ld bc,1
        ex af,af'
zw_e1:  add a,a
        call z,zw_rl
        jr c,zw_e2
        add a,a
        call z,zw_rl
        rl c
        rl b
        jr zw_e1
zw_e2:  ex af,af'
        ret
zw_rl:  ld a,(hl)
        inc hl
        rla
        ret
vz_end:
        org vz_rom+vz_end-VZ_RAM
        if (vz_end > SATBUF+500) | (VZ_RAM != VV_BUF+256)
        error "msx/v9k/v9van.asm: the RAM part past SATBUF"
        endif
        endif
