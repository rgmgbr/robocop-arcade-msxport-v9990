; msx/v9k/v9ovf.asm (K4c, 2026-12-01): map 1's crowds past 16 sprites a line, the user's choice (b) (docs/V9990_PLAN.md,
; the crowds; build/archive/k4c/k4c.md). Included by msx/v9k/v9r.asm (page 0's RAM).
;
; - The scenes (tools/v9k/v9scenes.py: build/v9k/game/v9k_scenes.inc): map 1's camera course cut where the window shows
;   the fewest of layer A's entries. Each scene has layer A's bank (bank 1, entries 1-15) fitted to its scenery and to
;   the objects that may be drawn into layer A there, and each sprite colour's entry in it (banks 2 and 3: the remap).
;   Only entries no pixel shows at the scene's cuts differ. A scene's colours go in at the blank that shows its first
;   picture: entries 1-2 by a palette run, 3-15 into the blank's swap run and 14-15 into the mid line's (SWRAM, K3b),
;   which write them every frame. A (c) scene keeps today's bank and leaves the objects out (flags 0).
; - After the objects are placed (LINECNT), while a line is over 16: from the last object listed up (the props, then
;   the enemies: the lowest priority first), one with a sprite on such a line leaves the sprite table, and with it every
;   later object over it (so the depth stays: all of them under every sprite); an object never moved (RoboCop, his
;   shots, the bullets, ED-209, the boom) over it keeps it in the table. In a (b) scene the objects taken out are drawn
;   into layer A: one canvas of patterns (V9_CVY, 32 x 12 cells; two sets, a picture's set alternating, so the shown
;   one is never written) over their cells: the command engine copies each covered cell's scenery pattern into it
;   (LMMM), then each sprite's cell with TP (LMMM), its colours put into layer A's by the CPU on the way (cell_send
;   with a remap table: a remap slot at V9_RSY); the name table's entries point at the canvas from the blank that shows
;   the picture (ovr_write), and the previous picture's go back to the map's entries first.
; The datasheet's rules (the ledger, K0): the command's registers written whole with CE 0 (ce_wait) and R#52 last; the
; palette runs from R#14 in the blank; the VRAM address whole at each change.

        include "v9k_scenes.inc"   ; (first: the equates below use its numbers; z80asm takes a forward one as 0)

OVL0:     equ 2A00h            ; OV_MAX x 6: a picture's overrides (name-table address, the map's entry, the canvas's)
OVL1:     equ 2BE0h
OV_MAX:   equ 80
OBJT:     equ 2DC0h            ; 2 x OB_MAX: each object's first table entry, its class (1 enemy, 2 prop, 0 never
OB_MAX:   equ 32               ; moved; bit 7 taken out, bit 6 drawn into layer A)
OBJB:     equ 2E00h            ; 4 x OB_MAX: its cells: first and last world column, first and last row + 2
        if (OVL1+6*OV_MAX > OBJT) | (OBJB+4*OB_MAX > HSAT) | (OVL0 < KEYMAP+V9_NKEY+4)
        error "msx/v9k/v9ovf.asm: its tables overlap the renderer's"
        endif
ocls:     equ VARS9+57         ; the class of the objects being placed
nobj:     equ VARS9+58         ; the objects marked this picture (0FFh: too many, no move this picture)
v9_ovobj: equ VARS9+59         ; word: objects drawn into layer A (all pictures)
v9_ovcut: equ VARS9+61         ; word: objects left out ((c), or no room in the canvas)
ovl_new:  equ VARS9+64         ; word: the list being built
ovl_old:  equ VARS9+66         ; word: the list shown
ovn_new:  equ VARS9+68
ovn_old:  equ VARS9+69
cv_set:   equ VARS9+70         ; the canvas set of the picture being built
scn_cur:  equ VARS9+71         ; the scene (0FFh: none yet)
scn_pend: equ VARS9+72         ; 1: its colours wait for the blank that shows the picture
scn_ptr:  equ VARS9+73         ; word: its record (V9_SCN_REC bytes: start, flags, map2, map3, entries 1-15)
g_c0:     equ VARS9+75         ; the canvas: its first world column (mod 256), its first row + 2, its columns, rows
g_r0:     equ VARS9+76
g_w:      equ VARS9+77
g_h:      equ VARS9+78
rmph:     equ VARS9+79         ; cell_send's remap table page (0: none)
CMASKB:   equ VARS9+80         ; 4 x 12: the canvas's cells to draw, a bit a cell
g_cy:     equ VARS9+128        ; word: the canvas's first line
rslot:    equ VARS9+130        ; the last remap slot
ov_sel:   equ VARS9+131        ; objects taken out this picture
ov_ptr:   equ VARS9+132        ; word: the next override record
c_rec:    equ VARS9+134        ; word
c_k:      equ VARS9+136        ; the scene's flags
c_j:      equ VARS9+137        ; a canvas row
c_i:      equ VARS9+138        ; a canvas column, ov_each's pass
c_mr:     equ VARS9+139        ; a map row
c_wc:     equ VARS9+140        ; a world column
ov_pics:  equ VARS9+141        ; word: pictures with objects taken out
CMD2:     equ VARS9+144        ; 21: LMMM's R#32-R#52 for the canvas (cell_up's CMDB untouched)
V9_SCN_REC: equ 80
RS_HI:    equ V9_RSY*128/65536    ; the remap slots' VRAM address (A18-16, then bits 15-8)
RS_MID:   equ (V9_RSY*128/256)&255
SC_R14:   equ (16+SC_DIR0)*4

; --- the round's start (v9_round, interrupts off): the lists empty, the scene's colours at once
ovf_round:
        xor a
        ld (ovn_new),a
        ld (ovn_old),a
        ld (cv_set),a
        ld (rmph),a
        ld (nobj),a
        ld (rslot),a
        ld hl,0
        ld (v9_ovobj),hl
        ld (v9_ovcut),hl
        ld (ov_pics),hl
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
        call scn_check
        jp scn_apply

; --- the scene of the camera (v9_pic, after cam_regs): a new one's remap tables, its colours for the blank
scn_check:
        ld hl,scn_tab+V9_SCN_REC
        ld c,0
        ld b,V9_NSCN-1
sk1:    ld a,b
        or a
        jr z,sk2
        ld e,(hl)
        inc hl
        ld d,(hl)
        dec hl
        push hl
        ld hl,(camxw)
        or a
        sbc hl,de
        pop hl
        jr c,sk2
        inc c
        ld de,V9_SCN_REC
        add hl,de
        dec b
        jr sk1
sk2:    ld a,(scn_cur)
        cp c
        ret z
        ld a,c
        ld (scn_cur),a
        ld l,c
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld d,h
        ld e,l
        add hl,hl
        add hl,hl
        add hl,de               ; x 80
        ld de,scn_tab
        add hl,de
        ld (scn_ptr),hl
        ld de,3
        add hl,de
        ld de,REMAP2
        call ov_tab16
        ld de,REMAP3
        call ov_tab16
        ld a,1
        ld (scn_pend),a
        ret
ov_tab16:                         ; HL = 16 entries, DE = a 256-byte table: T(v) = map(v / 16) x 16 + map(v mod 16)
        ld c,0
sto1:   push hl
        ld a,c
        rrca
        rrca
        rrca
        rrca
        and 0Fh
        add a,l
        ld l,a
        jr nc,sto2
        inc h
sto2:   ld a,(hl)
        rlca
        rlca
        rlca
        rlca
        and 0F0h
        ld b,a
        pop hl
        push hl
        ld a,c
        and 0Fh
        add a,l
        ld l,a
        jr nc,sto3
        inc h
sto3:   ld a,(hl)
        and 0Fh
        or b
        ld (de),a
        pop hl
        inc e
        inc c
        jr nz,sto1
        ld de,16
        add hl,de
        ret

scn_apply:                      ; (interrupts off: the blank before its swap, or the round's start) the scene's colours
        xor a
        ld (scn_pend),a
        ld hl,(scn_ptr)
        ld de,35+3*(SC_DIR0-1)
        add hl,de
        ld a,14
        out (V9_SEL),a
        ld a,SC_R14
        out (V9_REG),a
        ld bc,3*SC_DIRN*256+V9_PALP
        otir
        ld hl,(scn_ptr)
        ld de,35+3*(SC_BLK_E0-1)
        add hl,de
        ld de,SWRAM+SC_BLK_OFF
        ld bc,3*SC_BLK_N
        ldir
        ld hl,(scn_ptr)
        ld de,35+3*(SC_MID_E0-1)
        add hl,de
        ld de,SWRAM+SC_MID_OFF
        ld bc,3*SC_MID_N
        ldir
        ret

; --- the objects' marks: pic_rec's (each picture record an object) and v9_pic's class changes
ov_cls: ld (ocls),a
om_mark:                        ; a new object from the next table entry, of class (ocls); BC, DE, HL kept
        push hl
        ld a,(nobj)
        cp OB_MAX
        jr c,omk1
        ld a,0FFh
        ld (nobj),a
        pop hl
        ret
omk1:   push de
        ld l,a
        inc a
        ld (nobj),a
        ld h,0
        add hl,hl
        ld de,OBJT
        add hl,de
        ld a,(nsat)
        ld (hl),a
        inc hl
        ld a,(ocls)
        ld (hl),a
        pop de
        pop hl
        ret

ob_ent:                         ; C = an object: IX = its first entry, B = its entries, HL -> its class, A = its class
        ld l,c
        ld h,0
        add hl,hl
        ld de,OBJT
        add hl,de
        ld e,(hl)
        inc hl
        push hl
        ld a,(nobj)
        dec a
        cp c
        ld a,(nsat)
        jr z,obe1
        inc hl
        ld a,(hl)
obe1:   sub e
        ld b,a
        ld l,e
        ld h,0
        add hl,hl
        add hl,hl
        ld de,SATBUF
        add hl,de
        push hl
        pop ix
        pop hl
        ld a,(hl)
        ret

ent_xy:                         ; IX -> an entry: HL = its world x (camxw + x), A = its y + 20 (its row: A / 8 - 2)
        ld l,(ix+2)
        ld a,(ix+3)
        and 3
        ld h,a
        cp 3
        jr nz,exy1
        ld h,0FFh               ; (x -15..-1)
exy1:   ld de,(camxw)
        add hl,de
        ld a,(ix+0)
        add a,21                ; (byte 0 = y - 1)
        ret

col3:   ld a,l                  ; A = HL / 8
        srl h
        rra
        srl h
        rra
        srl h
        rra
        ret

ent_lines:                      ; IX -> an entry: HL -> its first line's count, B = its lines (from line 0)
        ld a,(ix+0)
        inc a
        ld b,16
        cp 0F0h
        jr c,eln1
        sub 240
        ld b,a
        xor a
eln1:   ld hl,LINECNT
        ld l,a
        ret

ent_over:                       ; IX -> an entry: NZ if one of its lines holds more than 16
        call ent_lines
eov2:   ld a,l
        cp 212
        jr nc,eov_n
        ld a,(hl)
        cp 17
        jr nc,eov_y
        inc l
        djnz eov2
eov_n:  xor a
        ret
eov_y:  or a
        ret

ent_drop:                       ; IX -> an entry: out of its lines' counts, marked (byte 3 bit 4) to leave the table
        set 4,(ix+3)
        call ent_lines
edr2:   ld a,l
        cp 212
        ret nc
        dec (hl)
        inc l
        djnz edr2
        ret

ov_over:                        ; NZ: a line over 16
        ld hl,LINECNT
        ld b,212
ovo1:   ld a,(hl)
        cp 17
        jr nc,ovo_y
        inc hl
        djnz ovo1
        xor a
        ret
ovo_y:  or a
        ret

obj_over:                       ; C = an object: NZ if one of its entries is on a line over 16
        call ob_ent
        ld a,b
        or a
        ret z
oov1:   push bc
        call ent_over
        pop bc
        ret nz
        ld de,4
        add ix,de
        djnz oov1
        xor a
        ret

obj_take:                       ; C = an object: every entry out of the table, the object marked taken
        call ob_ent
        set 7,(hl)
        ld hl,ov_sel
        inc (hl)
        ld a,b
        or a
        ret z
otk1:   push bc
        call ent_drop
        pop bc
        ld de,4
        add ix,de
        djnz otk1
        ret

ob_boxes:                       ; each object's cells into OBJB (an empty one: first column 0FFh, last 0)
        ld c,0
obx1:   ld a,(nobj)
        cp c
        ret z
        push bc
        call ob_ent
        ld a,c
        add a,a
        add a,a
        ld l,a
        ld h,OBJB/256
        ld (c_rec),hl
        ld (hl),0FFh
        inc l
        ld (hl),0
        inc l
        ld (hl),0FFh
        inc l
        ld (hl),0
        ld a,b
        or a
        jr z,obx9
obx2:   push bc
        call ent_xy
        push af
        push hl
        call col3
        ld hl,(c_rec)
        cp (hl)
        jr nc,obx3
        ld (hl),a
obx3:   pop hl
        ld de,15
        add hl,de
        call col3
        ld hl,(c_rec)
        inc l
        cp (hl)
        jr c,obx4
        ld (hl),a
obx4:   pop af
        push af
        rrca
        rrca
        rrca
        and 1Fh
        inc l
        cp (hl)
        jr nc,obx5
        ld (hl),a
obx5:   pop af
        add a,15
        rrca
        rrca
        rrca
        and 1Fh
        inc l
        cp (hl)
        jr c,obx6
        ld (hl),a
obx6:   ld de,4
        add ix,de
        pop bc
        djnz obx2
obx9:   pop bc
        inc c
        jr obx1

ob_hit:                         ; C, E = two objects: NZ when their cells meet
        ld a,c
        add a,a
        add a,a
        ld l,a
        ld h,OBJB/256
        ld a,e
        add a,a
        add a,a
        ld e,a
        ld d,OBJB/256
        inc e
        ld a,(de)
        cp (hl)
        jr c,obh_n
        dec e
        inc l
        ld a,(hl)
        ex de,hl
        cp (hl)
        ex de,hl
        jr c,obh_n
        inc l
        inc e
        inc e
        inc e
        ld a,(de)
        cp (hl)
        jr c,obh_n
        inc l
        dec e
        ld a,(hl)
        ex de,hl
        cp (hl)
        ex de,hl
        jr c,obh_n
        or 1
        ret
obh_n:  xor a
        ret

; --- the picture (v9_pic, after the objects, before sat_close)
ovf_run:
        ld a,(cv_set)
        xor 1
        ld (cv_set),a
        xor a
        ld (ovn_new),a
        ld (ov_sel),a
        ld hl,(ovl_new)
        ld (ov_ptr),hl
        ld a,(nobj)
        or a
        ret z
        cp OB_MAX+1
        ret nc
        call ov_over
        ret z
        call ob_boxes
        call ovf_pick
        ld a,(ov_sel)
        or a
        ret z
        ld hl,(ov_pics)
        inc hl
        ld (ov_pics),hl
        call ovf_draw
        xor a
        ld (rmph),a
        ld a,(nsat)             ; the entries taken out below the display
        ld b,a
        ld hl,SATBUF
orn1:   push hl
        inc hl
        inc hl
        inc hl
        bit 4,(hl)
        res 4,(hl)
        pop hl
        jr z,orn2
        ld (hl),0E0h
orn2:   inc hl
        inc hl
        inc hl
        inc hl
        djnz orn1
        ret

ovf_pick:                       ; from the last object up, while a line is over 16
        ld a,(nobj)
        ld c,a
opk1:   ld a,c
        or a
        ret z
        dec c
        push bc
        call ob_ent
        or a
        jr z,opk_n              ; never moved
        jp m,opk_n              ; taken already
        ld a,b
        or a
        jr z,opk_n
        call obj_over
        jr z,opk_n
        ld a,c                  ; a later object over it that is never moved keeps it in the table
        inc a
        ld e,a
opk2:   ld a,(nobj)
        cp e
        jr z,opk3
        push de
        call ob_hit
        pop de
        jr z,opk2n
        push de
        push bc
        ld c,e
        call ob_ent
        pop bc
        pop de
        and 7Fh
        jr z,opk_n
opk2n:  inc e
        jr opk2
opk3:   call obj_take           ; it, then every later object over it
        pop bc
        push bc
        ld a,c
        inc a
        ld e,a
opk4:   ld a,(nobj)
        cp e
        jr z,opk_n
        push de
        call ob_hit
        pop de
        jr z,opk4n
        push de
        push bc
        ld c,e
        call ob_ent
        bit 7,a
        call z,obj_take
        pop bc
        pop de
opk4n:  inc e
        jr opk4
opk_n:  pop bc
        push bc
        call ov_over
        pop bc
        ret z
        jr opk1

ovf_draw:                       ; the taken objects of the scene's drawn classes into layer A, the others left out
        ld hl,(scn_ptr)
        inc hl
        inc hl
        ld a,(hl)
        ld (c_k),a
        ld a,0FFh
        ld (g_c0),a
        ld (g_r0),a
        xor a
        ld (g_w),a
        ld (g_h),a
        ld c,0
odr1:   ld a,(nobj)
        cp c
        jr z,odr3
        push bc
        call ob_ent
        bit 7,a
        jr z,odr2n
        and 3
        ld e,a
        ld a,(c_k)
        and e
        jr nz,odr2d
        ld hl,(v9_ovcut)
        inc hl
        ld (v9_ovcut),hl
        jr odr2n
odr2d:  set 6,(hl)
        ld hl,(v9_ovobj)
        inc hl
        ld (v9_ovobj),hl
        ld a,c
        add a,a
        add a,a
        ld l,a
        ld h,OBJB/256
        ld a,(g_c0)
        cp (hl)
        jr c,odra
        ld a,(hl)
        ld (g_c0),a
odra:   inc l
        ld a,(g_w)
        cp (hl)
        jr nc,odrb
        ld a,(hl)
        ld (g_w),a
odrb:   inc l
        ld a,(g_r0)
        cp (hl)
        jr c,odrc
        ld a,(hl)
        ld (g_r0),a
odrc:   inc l
        ld a,(g_h)
        cp (hl)
        jr nc,odr2n
        ld a,(hl)
        ld (g_h),a
odr2n:  pop bc
        inc c
        jr odr1
odr3:   ld a,(g_c0)
        cp 0FFh
        ret z
        ld b,a
        ld a,(g_w)
        sub b
        inc a
        ld (g_w),a
        cp 33
        jr nc,odr_big
        ld a,(g_r0)
        ld b,a
        ld a,(g_h)
        sub b
        inc a
        ld (g_h),a
        cp 13
        jr c,odr4
odr_big:                        ; (no room: they stay out of the table, not drawn)
        ld hl,(v9_ovcut)
        inc hl
        ld (v9_ovcut),hl
        ret
odr4:   ld a,(cv_set)
        or a
        ld hl,V9_CVY
        jr z,odr5
        ld hl,V9_CVY+96
odr5:   ld (g_cy),hl
        ld hl,CMASKB
        ld b,48
odr6:   ld (hl),0
        inc hl
        djnz odr6
        ld a,1
        call ov_each            ; the cells they cover
        call ov_scen            ; the scenery's patterns into the canvas, the overrides
        ld a,2
        jp ov_each              ; their cells over it

ov_each:                        ; A = 1: mark each drawn entry's cells; 2: draw it (the last listed first)
        ld (c_i),a
        ld a,(nobj)
        ld c,a
ove1:    ld a,c
        or a
        ret z
        dec c
        push bc
        call ob_ent
        bit 6,a
        jr z,ove9
        ld a,b
        or a
        jr z,ove9
        dec a
        add a,a
        add a,a
        ld e,a
        ld d,0
        add ix,de
ove2:    push bc
        ld a,(c_i)
        dec a
        jr nz,ove3
        call ov_mark
        jr ove4
ove3:    call ov_ent
ove4:    ld de,-4
        add ix,de
        pop bc
        djnz ove2
ove9:    pop bc
        jr ove1

ov_mark:                        ; IX -> an entry: its cells' bits in CMASKB
        call ent_xy
        push af
        push hl
        call col3
        ld hl,g_c0
        sub (hl)
        ld c,a
        pop hl
        ld de,15
        add hl,de
        call col3
        ld hl,g_c0
        sub (hl)
        ld b,a
        pop af
        push af
        rrca
        rrca
        rrca
        and 1Fh
        ld hl,g_r0
        sub (hl)
        ld e,a
        pop af
        add a,15
        rrca
        rrca
        rrca
        and 1Fh
        sub (hl)
        ld d,a
ovm1:    push bc
ovm2:    push de
        push bc
        ld a,e
        add a,a
        add a,a
        ld e,a
        ld a,c
        rrca
        rrca
        rrca
        and 3
        add a,e
        ld e,a
        ld d,0
        ld hl,CMASKB
        add hl,de
        ld a,c
        and 7
        ld b,a
        ld a,1
        jr z,ovm3
ovm3a:   add a,a
        djnz ovm3a
ovm3:    or (hl)
        ld (hl),a
        pop bc
        pop de
        ld a,c
        cp b
        inc c
        jr c,ovm2
        pop bc
        ld a,e
        cp d
        inc e
        jr c,ovm1
        ret

ov_bit:                         ; NZ: the canvas cell (c_j, c_i) is to be drawn
        ld a,(c_j)
        add a,a
        add a,a
        ld e,a
        ld a,(c_i)
        rrca
        rrca
        rrca
        and 3
        add a,e
        ld e,a
        ld d,0
        ld hl,CMASKB
        add hl,de
        ld a,(c_i)
        and 7
        ld b,a
        ld a,(hl)
        jr z,ovb2
ovb1:    rrca
        djnz ovb1
ovb2:    and 1
        ret

map_ent:                        ; A = a world column, B = a map row: HL = layer A's entry there (CY: off the map)
        sub V9_FC_C0
        ret c
        cp V9_FC_N
        ccf
        ret c
        ld c,V9P_BANK+V9_FC_B
        cp V9_COLS_PB
        jr c,ovme1
        sub V9_COLS_PB
        inc c
ovme1:    push bc
        ld l,a
        ld de,2*V9_NROWS
        call mul16
        pop bc
        ld a,b
        add a,a
        ld e,a
        ld d,0
        add hl,de
        ld de,8000h
        add hl,de
        push hl
        ld a,c
        call map8
        pop hl
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        or a
        ret

ov_cmd:                         ; CMD2 into R#32-R#52 (CE 0 first, R#52 last; the run whole, the interrupts' state kept)
        call ce_wait
        ld hl,CMD2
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

ov_size:                        ; A = NX = NY, C = LOP
        ld (CMD2+8),a
        ld (CMD2+10),a
        xor a
        ld (CMD2+9),a
        ld (CMD2+11),a
        ld a,c
        ld (CMD2+13),a
        ret

ov_scen:                        ; each cell to draw: its scenery pattern into the canvas, its override recorded
        xor a
        ld (c_j),a
ovs1:    ld a,(g_h)
        ld b,a
        ld a,(c_j)
        cp b
        ret nc
        xor a
        ld (c_i),a
ovs2:    ld a,(g_w)
        ld b,a
        ld a,(c_i)
        cp b
        jp nc,ovs9
        call ov_bit
        jp z,ovs8
        ld a,(g_r0)
        ld b,a
        ld a,(c_j)
        add a,b
        sub 2
        jp c,ovs8                ; above the map's rows
        cp V9_NROWS
        jp nc,ovs8
        ld (c_mr),a
        ld b,a
        ld a,(g_c0)
        ld c,a
        ld a,(c_i)
        add a,c
        ld (c_wc),a
        call map_ent
        jp c,ovs8
        ld (c_rec),hl
        ld a,(ovn_new)
        cp OV_MAX
        jp nc,ovs8
        ld a,l                  ; SX = (P mod 32) x 8, SY = (P / 32) x 8
        and 1Fh
        add a,a
        add a,a
        add a,a
        ld (CMD2),a
        xor a
        ld (CMD2+1),a
        ld a,l
        and 0E0h
        ld l,a
        srl h
        rr l
        srl h
        rr l
        ld (CMD2+2),hl
        ld a,(c_i)              ; DX = column x 8, DY = the canvas's line + row x 8
        add a,a
        add a,a
        add a,a
        ld (CMD2+4),a
        xor a
        ld (CMD2+5),a
        ld a,(c_j)
        add a,a
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,(g_cy)
        add hl,de
        ld (CMD2+6),hl
        ld a,8
        ld c,0Ch
        call ov_size
        call ov_cmd
        ld hl,ovn_new           ; the override: V9_NT_A + row x 128 + (column mod 64) x 2, the map's, the canvas's
        inc (hl)
        ld a,(c_mr)
        ld d,a
        ld e,0
        srl d
        rr e
        ld a,(c_wc)
        and 3Fh
        add a,a
        or e
        ld e,a
        ld hl,V9_NT_A
        add hl,de
        ex de,hl
        ld hl,(ov_ptr)
        ld (hl),e
        inc hl
        ld (hl),d
        inc hl
        ld de,(c_rec)
        ld (hl),e
        inc hl
        ld (hl),d
        inc hl
        push hl
        ld hl,(g_cy)            ; the canvas's pattern: (line / 8 + row) x 32 + column
        srl h
        rr l
        srl h
        rr l
        srl h
        rr l
        ld a,(c_j)
        ld e,a
        ld d,0
        add hl,de
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,(c_i)
        ld e,a
        add hl,de
        ex de,hl
        pop hl
        ld (hl),e
        inc hl
        ld (hl),d
        inc hl
        ld (ov_ptr),hl
ovs8:    ld hl,c_i
        inc (hl)
        jp ovs2
ovs9:    ld hl,c_j
        inc (hl)
        jp ovs1

ov_ent:                         ; IX -> an entry: its cell in layer A's colours into a remap slot, then onto the canvas
        ld a,(rslot)
        inc a
        and 0Fh
        ld (rslot),a
        ld l,(ix+1)
        ld h,0
        add hl,hl
        ld de,SLOTKEY
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld a,d
        inc a
        ret z                   ; (no key)
        ex de,hl
        call st_key
        ld a,(ix+3)
        rlca
        rlca
        and 3
        sub 2
        add a,REMAP2/256
        ld (rmph),a
        call ce_wait            ; (it takes DE: first)
        ld a,RS_HI
        ld (dsth),a
        ld a,(rslot)
        add a,a
        add a,a
        add a,a
        ld e,a
        ld d,RS_MID
        push ix
        call cell_send
        pop ix
        ld a,(rslot)            ; LMMM with TP: the slot onto the canvas
        add a,a
        add a,a
        add a,a
        add a,a
        ld (CMD2),a
        xor a
        ld (CMD2+1),a
        ld hl,V9_RSY
        ld (CMD2+2),hl
        call ent_xy
        push af
        ld a,(g_c0)
        ld e,a
        ld d,0
        ex de,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ex de,hl
        or a
        sbc hl,de
        ld (CMD2+4),hl
        ld a,(g_r0)
        add a,a
        add a,a
        add a,a
        ld d,a
        pop af
        sub d
        ld e,a
        ld d,0
        ld hl,(g_cy)
        add hl,de
        ld (CMD2+6),hl
        ld a,16
        ld c,1Ch
        call ov_size
        jp ov_cmd

; --- the blank that shows a picture (v9_irq, after cols_write): the previous picture's overrides back, this one's on
ovr_write:
        ld hl,(ovl_old)
        ld a,(ovn_old)
        ld c,2
        call ow_list
        ld hl,(ovl_new)
        ld a,(ovn_new)
        ld c,4
        call ow_list
        ld hl,(ovl_old)
        ld de,(ovl_new)
        ld (ovl_old),de
        ld (ovl_new),hl
        ld a,(ovn_new)
        ld (ovn_old),a
        xor a
        ld (ovn_new),a
        ret
ow_list:                        ; HL = records, A = their number, C = the value's offset (2 the map's, 4 the canvas's)
        or a
        ret z
        ld b,a
owl1:   push bc
        push hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        dec hl
        ld b,0
        add hl,bc
        ld a,7
        call wadr_x
        ld a,(hl)
        out (V9_VRAM),a
        inc hl
        ld a,(hl)
        out (V9_VRAM),a
        pop hl
        ld bc,6
        add hl,bc
        pop bc
        djnz owl1
        ret

; --- the tables (copied with the code; filled at a scene change)
        ds (256-($&255))&255, 0
REMAP2: ds 256, 0               ; bank 2's pixel pairs in layer A's entries
REMAP3: ds 256, 0               ; bank 3's
