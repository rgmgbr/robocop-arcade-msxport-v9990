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

        include "v9ovf.inc"      ; (m2a) its tables' places and its variables (FAR30 and FAR33 read them too)
RS_HI:    equ V9_RSY*128/65536    ; the remap slots' VRAM address (A18-16, then bits 15-8)
RS_MID:   equ (V9_RSY*128/256)&255
SC_R14:   equ (16+SC_DIR0)*4

; --- (m2a) ovf_round (the round's start: v9_round) and hy_zero (v9_init): in FAR30, msx/v9k/v9rset.asm

; --- the scene of the camera (v9_pic, after cam_regs): a new one's remap tables, its colours for the blank
scn_check:
mp_sk1:                          ; (m2k2) a map's site: v9_mapset writes its operand: map 2's SCNBUF (tools/v9k/m2d/v9mt.py)
        ld hl,scn_tab+V9_SCN_REC
        ld c,0
mp_nsc:                          ; (m2d) a map's site: v9_mapset writes its operand (tools/v9k/m2d/v9mt.py)
        ld b,V9_NSCN-1
sk1:    ld a,b
        or a
        jr z,sk2
        ld e,(hl)
        inc hl
        ld d,(hl)
        dec hl
        push hl
mp_skk:                          ; (m2k2) a map's site: v9_mapset writes its operand: map 2's scn_key (camxw + camyw) (tools/v9k/m2d/v9mt.py)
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
mp_sk2:                          ; (m2k2) a map's site: v9_mapset writes its operand: map 2's SCNBUF (tools/v9k/m2d/v9mt.py)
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
        ld hl,(scn_ptr)         ; (TM2A) its direct entries: a run of the blank's (no palette write here)
        ld de,35+3*(SC_DIR0-1)
        add hl,de
mp_dir:                          ; (m2d) a map's site: v9_mapset writes its operand (tools/v9k/m2d/v9mt.py)
        ld de,SWRAM+V9_SW_DIRD-V9_SW_BLANK
        ld bc,3*SC_DIRN
        ldir                    ; (TM2E) HL on the scene's entry SC_BLK_E0 (SC_DIR0+SC_DIRN), then past entry 15
        ld de,SWRAM+SC_BLK_OFF
        ld bc,3*SC_BLK_N
        ldir
        ld bc,3*(SC_MID_E0-SC_BLK_E0-SC_BLK_N)
        add hl,bc
        ld de,SWRAM+SC_MID_OFF
        ld bc,3*SC_MID_N
        ldir
        ld hl,SWRAM+V9_LT_S1    ; (TM2A) the light's band's layer-A runs: the blank's first run's (the scene's) colours;
        ld de,SWRAM+V9_LT_D1    ; (TM2E) entry 10 to the first, entries 13-14 to the second (tools/v9k/mkv9game.py)
        ld bc,V9_LT_N1
        ldir
        ld bc,6
        add hl,bc
        inc de
        inc de
        ldir
        ret
        if (SC_BLK_E0 - SC_DIR0 - SC_DIRN) | (SC_BLK_E0 + SC_BLK_N - 16) | (V9_LT_N1 - 3)
        error "msx/v9k/v9ovf.asm: scn_apply's copies follow the scene's entries in order (1-2, 3-15, 14-15; LT 10, 13-14)"
        endif

; --- the objects' marks: pic_rec's (each picture record an object) and v9_pic's class changes
ov_cls: ld (ocls),a
        push af                 ; (K4d) the props' order from each class change
        xor a
        ld (nprop),a
        pop af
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
        ld de,OBJI-OBJT-1       ; (K4d) its id: an enemy's (or the hostage's) slot block IX, a prop's FFh and order
        add hl,de
        cp 2
        jr z,omk2
        push ix
        pop de
        jr omk3
omk2:   ld a,(nprop)
        inc a
        ld (nprop),a
        ld e,a
        ld d,0FFh
omk3:   ld (hl),e
        inc hl
        ld (hl),d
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

ent_xy:                         ; (m2a: a copy in msx/v9k/v9draw.asm dx_entxy) IX -> an entry: HL = its world x (camxw + x), A = its y + 20 (its row: A / 8 - 2)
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

col3:   ld a,l                  ; A = HL / 8 (m2a: a copy in msx/v9k/v9draw.asm dx_col3)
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

; --- the picture (v9_pic, after the objects, before sat_close). (K4d, the user's choice of 2026-12-01, "C e b"): the
; characters (class 1: the enemies, the hostage) are never drawn into layer A: on a line over 16 the lowest-priority one
; is left out of the picture, whole (every object of its id); a prop (class 2) is drawn into layer A only in a scene whose
; flags hold its class (its colours hold in the scene's bank: tools/v9k/v9scenes.py), else left out too. No blinking:
; an object left out stays out (hy_pre) until its lines have had room HY_HOLD pictures in a row (hy_back), and objects
; back in the table lately are taken last (ovf_pick's first pass passes them over).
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
        jp z,hy_post
        cp OB_MAX+1
        jr c,orn0
        ld hl,(hy_many)
        inc hl
        ld (hy_many),hl
        jp hy_post
orn0:   ld hl,(scn_ptr)
        inc hl
        inc hl
        ld a,(hl)
        ld (c_k),a
        or a                    ; (the cells' boxes only where a class may be drawn into layer A: ob_hit, ovf_draw)
        call nz,ob_boxes
        call hy_pre             ; the objects out lately: out again
        call hy_back            ; those with room HY_HOLD pictures in a row: back
        call ov_over
        call nz,ovf_pick
        call hy_post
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

ovf_pick:                       ; from the last object up, while a line is over 16 (the first pass passes over the
        xor a                   ; objects back in the table lately)
        ld (hy_pass),a
opk0:   ld a,(nobj)
        ld c,a
opk1:   ld a,c
        or a
        jp z,opk_e
        dec c
        push bc
        call ob_ent
        or a
        jr z,opk_n              ; never moved
        jp m,opk_n              ; taken already
        ld (c_wc),a             ; (its class)
        and 03Fh                ; (K4f, the user's rule of 2026-12-02) an enemy or a hostage (class 1) is never taken out:
        dec a                   ; the crowd gate keeps its lines within 16 (msx/v9k/v9gate.asm); only props give way
        jr z,opk_n
        ld a,b
        or a
        jr z,opk_n
        call obj_over
        jr z,opk_n
        ld a,(hy_pass)
        or a
        jr nz,opk1b
        call obj_id
        call hy_look            ; (an entry: back lately, the out ones are taken already)
        jr c,opk_n
opk1b:  pop bc
        push bc
        ld a,(c_wc)
        ld e,a
        ld a,(c_k)
        and e
        jr nz,opk_b
        call obj_takeid         ; (c): out of the picture, whole
        jr opk_n
opk_b:  ld a,c                  ; (b), into layer A: a later object over it that is never moved keeps it in the table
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
opk3:   call obj_takeid         ; it, then every later object over it (all of them under every sprite)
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
        call z,obj_takeid
        pop bc
        pop de
opk4n:  inc e
        jr opk4
opk_n:  pop bc
        push bc
        call ov_over
        pop bc
        ret z
        jp opk1
opk_e:  ld a,(hy_pass)
        or a
        ret nz
        inc a
        ld (hy_pass),a
        jp opk0

obj_id:                         ; C = an object: DE = its id
        ld l,c
        ld h,0
        add hl,hl
        ld de,OBJI
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        ret

obj_takeid:                     ; C = an object: it and every other object of its id out of the table, the id out
        push bc
        call obj_id
        ld (hy_id),de
        ld c,0
oti1:   ld a,(nobj)
        cp c
        jr z,oti9
        push bc
        call obj_id
        ld hl,(hy_id)
        ld a,e
        cp l
        jr nz,oti2
        ld a,d
        cp h
        jr nz,oti2
        call ob_ent
        bit 7,a
        jr nz,oti2
        and 7Fh
        jr z,oti2               ; (never moved: not one of them)
        call obj_take
oti2:   pop bc
        inc c
        jr oti1
oti9:   pop bc

hy_leave:                       ; C = an object just taken: its id out (a new entry, or one back lately: a toggle)
        push bc
        call obj_id
        call hy_look
        jr c,hyv1
        call hy_new
        jr nc,hyv_f
        jr hyv2
hyv1:   inc l
        inc l
        ld a,(hl)
        dec l
        dec l
        rla
        jr c,hyv9               ; (out already)
        push hl
        ld hl,(hy_ntog)
        inc hl
        ld (hy_ntog),hl
        pop hl
hyv2:   push hl
        ld hl,(hy_nout)
        inc hl
        ld (hy_nout),hl
        pop hl
        inc l
        inc l
        ld (hl),0C0h            ; out, seen
        inc l
        xor a
        ld (hl),a               ; no picture with room yet
        inc l
        ld (hl),a               ; its pictures out
        inc l
        ld (hl),a
hyv9:   pop bc
        ret
hyv_f:  ld hl,(hy_full)
        inc hl
        ld (hy_full),hl
        pop bc
        ret

hy_look:                        ; DE = an id: CY and HL -> its entry; NC: none
        ld hl,HYS
        ld b,HY_N
hyl1:   ld a,(hl)
        cp e
        jr nz,hyl2
        inc l
        ld a,(hl)
        dec l
        cp d
        jr nz,hyl2
        scf
        ret
hyl2:   ld a,l
        add a,8
        ld l,a
        djnz hyl1
        or a
        ret

hy_new:                         ; DE = an id: CY and HL -> a free entry, now the id's; NC: the table full
        ld hl,HYS+1
        ld b,HY_N
hyn1:   ld a,(hl)
        or a
        jr z,hyn2
        ld a,l
        add a,8
        ld l,a
        djnz hyn1
        or a
        ret
hyn2:   ld (hl),d
        dec l
        ld (hl),e
        scf
        ret

hy_pre:                         ; each entry's objects found (seen), and out of the table again while it is out
        ld hl,HYS
hyp1:   ld (hy_ptr),hl
        inc l
        ld a,(hl)
        or a
        jr z,hyp9               ; (free)
        ld d,a
        dec l
        ld e,(hl)
        ld (hy_id),de
        ld c,0
hyp2:   ld a,(nobj)
        cp c
        jr z,hyp9
        push bc
        call obj_id
        ld hl,(hy_id)
        ld a,e
        cp l
        jr nz,hyp8
        ld a,d
        cp h
        jr nz,hyp8
        call ob_ent
        and 7Fh
        jr z,hyp8               ; (never moved)
        ld hl,(hy_ptr)
        inc l
        inc l
        set 6,(hl)
        bit 7,(hl)
        jr z,hyp8
        pop bc
        push bc
        call obj_take
hyp8:   pop bc
        inc c
        jr hyp2
hyp9:   ld hl,(hy_ptr)
        ld a,l
        add a,8
        ld l,a
        cp 8*HY_N
        jr c,hyp1
        ret

hy_back:                        ; each id out (and seen): its objects' entries counted back; all their lines within 16:
        ld hl,HYS               ; one more picture with room (HY_HOLD in a row: back in the table), else 0 again
hyk1:   ld (hy_ptr),hl
        inc l
        ld a,(hl)
        or a
        jr z,hyk9               ; (free)
        inc l
        ld a,(hl)
        and 0C0h
        cp 0C0h
        jr nz,hyk9              ; (in, or its object gone)
        dec l
        ld d,(hl)
        dec l
        ld e,(hl)
        ld (hy_id),de
        ld a,1
        call hy_run             ; its entries counted in
        ld a,3
        call hy_run             ; NZ: a line of theirs over 16
        ld hl,(hy_ptr)
        jr nz,hyk_no
        ld a,l
        add a,3
        ld l,a
        inc (hl)
        ld a,(hl)
        cp HY_HOLD
        jr c,hyk_w
        ld (hl),0               ; back: the count is now its pictures since
        dec l
        res 7,(hl)
        inc l
        inc l
        ld e,(hl)
        inc l
        ld d,(hl)
        ld hl,(hy_sumd)
        add hl,de
        ld (hy_sumd),hl
        ld hl,(hy_maxd)
        or a
        sbc hl,de
        jr nc,hyk_m
        ld (hy_maxd),de
hyk_m:  ld hl,(hy_nback)
        inc hl
        ld (hy_nback),hl
        ld a,4
        call hy_run             ; its objects back in the table
        jr hyk9
hyk_no: ld a,l
        add a,3
        ld l,a
        ld (hl),0
hyk_w:  ld a,2
        call hy_run             ; out again
hyk9:   ld hl,(hy_ptr)
        ld a,l
        add a,8
        ld l,a
        cp 8*HY_N
        jr c,hyk1
        ret

hy_run:                         ; A = a mode (hy_ent's), (hy_id): each taken object of the id; NZ (mode 3): a line over 16
        ld (hy_md),a
        ld c,0
hye1:   ld a,(nobj)
        cp c
        jr z,hye_x
        push bc
        call obj_id
        ld hl,(hy_id)
        ld a,e
        cp l
        jr nz,hye9
        ld a,d
        cp h
        jr nz,hye9
        call ob_ent
        bit 7,a
        jr z,hye9
        ld a,(hy_md)
        cp 4
        jr nz,hye2
        res 7,(hl)
        ld hl,ov_sel
        dec (hl)
hye2:   ld a,b
        or a
        jr z,hye9
hye3:   push bc
        ld a,(hy_md)
        call hy_ent
        pop bc
        jr nz,hye_y
        ld de,4
        add ix,de
        djnz hye3
hye9:   pop bc
        inc c
        jr hye1
hye_y:  pop bc
        or 1
        ret
hye_x:  xor a
        ret

hy_ent:                         ; A = the mode, IX -> an entry: 1 its lines' counts +1, 2 -1, 3 NZ if one is over 16,
        cp 3                    ; 4 kept in the table (its mark to leave cleared)
        jp z,ent_over
        cp 4
        jr z,hyt4
        ld c,a
        call ent_lines
        dec c
        jr nz,hyt2
hyt1:   ld a,l
        cp 212
        jr nc,hyt_z
        inc (hl)
        inc l
        djnz hyt1
        jr hyt_z
hyt2:   ld a,l
        cp 212
        jr nc,hyt_z
        dec (hl)
        inc l
        djnz hyt2
hyt_z:  xor a
        ret
hyt4:   res 4,(ix+3)
        xor a
        ret

hy_post:                        ; the entries: not seen this picture freed; an out one a picture longer out; an in one
        ld hl,HYS               ; freed HY_WIN pictures after its return
hyq1:   inc l
        ld a,(hl)
        or a
        jr z,hyq9
        inc l
        bit 6,(hl)
        jr nz,hyq2
        dec l
        ld (hl),0
        jr hyq9
hyq2:   res 6,(hl)
        ld a,(hl)
        inc l
        rla
        jr nc,hyq4
        inc l
        inc (hl)
        jr nz,hyq9
        inc l
        inc (hl)
        jr hyq9
hyq4:   inc (hl)
        ld a,(hl)
        cp HY_WIN
        jr c,hyq9
        dec l
        dec l
        ld (hl),0
hyq9:   ld a,l
        and 0F8h
        add a,8
        ld l,a
        cp 8*HY_N
        jr c,hyq1
        ret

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
odr4:   ld l,d3_canvas & 0FFh         ; (m2a) the canvas from FAR33 (msx/v9k/v9draw.asm d3_canvas: odr4's code to ov_ent's,
        jp d3_go                ; moved out of page 0): the cells they cover, the scenery, their cells over it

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

; --- (m2k2) map 2's page-0 code, past map 1's: reached only through map 2's sites (M2JT). With map 1's values every
; instruction above is 170de76a's at its place: these are the places its operands name (tools/v9k/m2d/v9mt.py P1)
        if (put_s != 05E7h) | (put_raw != 0634h) | (wadr != 0148h) | (scn_check != 0F19h) | (scn_tab != 0E29h)
        error "msx/v9k/v9ovf.asm: map 1's page-0 code moved (tools/v9k/m2d/v9mt.py P1 holds 170de76a's places)"
        endif
        if (camxw != 3911h) | (map8 != 4559h) | (os1 != 0AA7h) | (os_miss != 0B05h)
        error "msx/v9k/v9ovf.asm: map 1's places moved (tools/v9k/m2d/v9mt.py P1)"
        endif
        if (cols_queue != 01CBh) | (scroll_w != 0331h) | (cam_regs != 0174h) | (sat_close != 0590h)
        error "msx/v9k/v9ovf.asm: map 1's places moved (m2e: tools/v9k/m2d/v9mt.py P1)"
        endif
        if $ > M2JT
        error "msx/v9k/v9ovf.asm: the renderer's code reaches M2JT (msx/v9k/v9ram.inc)"
        endif
        ds M2JT-$, 0
m2jt:   jp put_s2               ; M2JT+0: pic_rec's put_s (site mp_pts)
        jp m2_om8               ; M2JT+3: os_one's map8 (mp_om8)
        jp scn_chk2             ; M2JT+6: v9_pic's and ovf_round's scn_check (mp_skc, mp_skj)
        jp put_raw2             ; M2JT+9: the HUD's put_raw (mp_jpr)
        jp wadr2                ; M2JT+12: cell_vram's wadr (mp_jwa)
        jp cq_set2              ; M2JT+15: (m2e) the set-up's cols_queue (mp_jcq: msx/v9k/v9rset.asm v9s_round)
        jp scroll_w2            ; M2JT+18: (m2e) the blank's scroll_w (mp_scw)
        jp cam_regs2            ; M2JT+21: (m2e) v9_pic's cam_regs (mp_cam)
        jp sat_close2           ; M2JT+24: (m2e) v9_pic's sat_close (mp_scl)

m2rm:   ld de,CELLBUF           ; M2RM (m2k4): a bottom cell's pens to its part's entries, in RAM (FAR33's m3_cell and
m2r1:   ld a,(de)               ; m4_pre, with m2k3's nibble tables there mapped: H their page, C the high nibbles'
        or a                    ; table, B the low nibbles'); zero bytes skipped. A = the cell's bytes ORed
        jr z,m2r2
        rrca
        rrca
        rrca
        rrca
        and 0Fh
        or c
        ld l,a
        ld a,(de)
        and 0Fh
        or (hl)
        ld (de),a
        and 0Fh
        or b
        ld l,a
        ld a,(de)
        and 0F0h
        or (hl)
        ld (de),a
m2r2:   inc e
        jp p,m2r1
        ld hl,CELLBUF
        ld b,128
        xor a
m2r3:   or (hl)
        inc l
        djnz m2r3
        ret
        if (m2rm != M2RM) | (CELLBUF & 255)
        error "msx/v9k/v9ovf.asm: m2rm off M2RM (msx/v9k/v9ram.inc), or CELLBUF off a page"
        endif

put_s2: push af                 ; (m2k) bit 14 selects bank 1: mp_b14's and 5 gives D = 6 or 7 (map 2's bank-1 pieces)
        ld a,(G_ON)             ; (m2i) a piece of a flashing remap type (m2_om8): its cell's green copy in bank 2
        or a
        jr nz,ps2g
ps2b:   ld a,d
        cp 6
        jr c,ps2a
        ld d,1
ps2a:   pop af
        jp put_s
ps2g:   ld a,d                  ; (m2i) D = 3 (bank 3's pens) or 6 (bank 1's): FAR33's d3_green gives the copy's slot
        cp 2                    ; (CY: none, the piece then as it is); a bank-2 piece as it is
        jr z,ps2b
        pop af
        push bc
        push de
        ld c,a
        ld hl,d3_m2k3+6
        ld a,FAR33_BANK
        call fx_far
        pop de
        pop bc
        push af
        jr c,ps2b
        pop af
        ld d,2
        jp put_s

m2_om8: pop de                  ; os_one from mp_hd2's map8 on (its return dropped), with map 2's T10: a fourth set (pv 3,
        ld e,a                  ; m2k's os_p3) beside map 1's three; then os_one's own os1 or os_miss. (m2i) An explosion
        ld a,(ix+en_type-en_on) ; ($0E: list 4's) waits in L4Q for FAR33's d3_scl2 (L4_N 80h there: drawn), in front of
        cp 00Eh                 ; layer A, past the other sprites; with L4Q full, drawn now
        jr nz,m2oa
        ld a,(L4_N)
        cp L4_MAX
        jr nc,m2oa
        inc a
        ld (L4_N),a
        add a,a
        add a,(L4Q-2) & 255
        ld l,a
        ld h,L4Q >> 8
        push ix
        pop bc
        ld (hl),c
        inc hl
        ld (hl),b
        ret
m2oa:   ld a,e
        call map8
        ld e,(hl)
        inc hl
        ld d,(hl)               ; DE = its base
        inc hl
        ld c,(hl)               ; C = its frames
        inc hl
        ld a,(hl)
        bit 7,a
        jp z,os_miss
        ld b,0
        rrca
        jp nc,os1
        ld a,(ix+en_flash-en_on)
        or a
        jr z,m2o0
        bit 5,(hl)              ; (m2i) a remap type (ETYPE bit 5: its records keep their palettes): its pieces green
        jr z,m2o1               ; (put_s2), G_ON back to 0 when its record is drawn
        ld (G_ON),a
        ld hl,m2_gclr
        push hl
m2o1:   ld a,c
        add a,a
        ld b,a
        jp os1
m2_gclr:
        xor a
        ld (G_ON),a
        ret
m2o0:   ld a,(ix+en_pal-en_on)
        cp 12
        jr nz,m2o3
        ld b,c
        jp os1
m2o3:   bit 6,(hl)              ; a fourth set: +$13 8 or 9, its number in the type's own byte's bits 1-4
        jp z,os1
        add a,a
        xor (hl)
        and 01Eh
        jp nz,os1
        ld a,c
        add a,a
        add a,c
        ld b,a                  ; pv 3: 3nf
        jp os1

scn_chk2:                       ; (m2k) map 2's scene key: camxw + camyw (its course s + 548, right, the way down, right)
        ld a,(scn_cur)          ; (m2k3) the round's start (ovf_round: scn_cur 0FFh): the stretch's state again
        inc a
        jr nz,sk2a
        dec a
        ld (st_cur),a
sk2a:   ld hl,(camxw)
        ld de,(camyw)
        add hl,de
        ld (scn_key),hl
        ld de,-548              ; (m2k3) the stretch (A-F: 0-5) of the course s: A below 192, B below 512, then s / 256
        add hl,de               ; (C 2, D 3, E 4, F 5 and past: tools/v9k/m2k3/m2k3_low.py S_FROM)
        ld a,h
        cp 2
        jr nc,sk2h
        or a
        ld a,1
        jr nz,sk2s
        ld a,l
        cp 192
        ccf
        sbc a,a
        and 1
        jr sk2s
sk2h:   cp 6
        jr c,sk2s
        ld a,5
sk2s:   ld c,a                  ; (m2k4) FAR33's m4_chk (d3_m2k3): C = the stretch, DE = s. A new one: its LOW run into
        ex de,hl                ; the slot the line interrupt does not read, its cells' banks, its bottom blocks built
        ld hl,d3_m2k3           ; ahead flipped (the others built again), the run in at the blank that shows them
        ld a,FAR33_BANK         ; (scroll_w2); the same: near the next one's start, a block built ahead for it
        call fx_far
        jp scn_check

put_raw2:                       ; (m2k) the HUD's palette bank from the MT's HUDPB by group (the top group: blocks below
        push af                 ; V9_NBTOP; map 2's top group 2, 2)
        push hl
        ld a,(blk_k)
        cp V9_NBTOP
        ld a,(pbank)            ; hud_put's bank part (0, 1)
        jr c,prw1
        add a,2
prw1:   ld hl,MV_AT+MTO_HUDPB
        add a,l
        ld l,a
        ld a,(hl)
        ld (pbank),a
        pop hl
        pop af
        jp put_raw
        if ((MV_AT+MTO_HUDPB) & 255) > 252
        error "msx/v9k/v9ovf.asm: put_raw2 takes HUDPB in one page"
        endif

wadr2:                          ; (m2k's hc_rm; m2i3: in FAR33) cell_vram's first row (HL = CELLBUF) of a block's cell:
        push af                 ; a top block's (below V9_NBTOP) through FAR33's m3_cell (m3_top: weapon 2's icon, and a
        ld a,l                  ; bank-part-1 cell's pens 14-15 to 2-3, as both its cells show in bank 2: put_raw2), a
        or a                    ; bottom block's at wd2h (its own call: tools/v9k/m2k4/m2k4_probe.tcl's bottom cells)
        jr nz,wd2x
        ld a,h
        cp CELLBUF/256
        jr nz,wd2x
        ld a,d                  ; DE = the slot's place: E = (slot mod 16) x 8, D = (slot / 16) x 8
        cp (V9_HUD_SLOT0+4*V9_NBTOP)/2
        jr nc,wd2h              ; (m2k3) a bottom block's cell: its stretch's bank and pens (FAR33's d3_m2k3+3)
        push bc
        push hl
        ld hl,d3_m2k3+3
        ld a,FAR33_BANK
        call fx_far
        pop hl
        pop bc
wd2x:   pop af
        jp wadr
; (EQ1) map 2's wadr_x (msx/v9k/v9r.asm, mp_wxo) when it finds the interrupts off. In the frame's blank that is a sound's refill (msx/sound.asm
; rfi_on) under the V9990's frame and a V9958 interrupt after it: V9_GATE sent it back with the interrupts off, it waits for the refill's end,
; and with it the V9990's line 227 (the frame's colours) waited for the last name of the columns: two of 64 rows, 40 lines (map 1's: 27 rows, over
; before line 227), so that test ROM 59 wrote them from line 259 on, once a minute with the two chips drifting. Now each row of a column looks for
; it: at most 20 us late. (V9_BUSY 0: a set-up's columns, the display off.) In the rooms of jy2's m4cam, here, and m4scl; maps 4 and 5 have
; their own (m4_wxo: msx/v9k/v9r4.asm, v9r5.asm)
m2_wxo: in a,(V9_INT)
        and 2
        jr z,m2wx9
        ld a,(V9_BUSY)
        or a
        push hl
        call nz,m2wxl
        pop hl
m2wx9:  pop af
        jp wadr_i
        if ($ > wd2x+4+20) | (m2_wxo != M2_WXO)
        error "msx/v9k/v9ovf.asm: m2_wxo off M2_WXO (msx/v9k/v9ram.inc) or past hc_rm's old room"
        endif
        ds wd2x+4+20-$, 0       ; (m2i3) hc_rm's old room in page 0 (wd2h and the code past it at their places)
wd2h:   push bc                 ; (m2k3) FAR33's m3_cell: the stretch's banks and pens; (m2k4) DE back as its slot's
        push hl                 ; place: a block flipped at a switch keeps the pair built ahead
        ld hl,d3_m2k3+3
        ld a,FAR33_BANK
        call fx_far
        pop hl
        pop bc
        jr wd2x
        if (CELLBUF & 255) | ((V9_HUD_SLOT0+4*V9_NBTOP) & 15) | (V9_HUD_SLOT0 & 1)
        error "msx/v9k/v9ovf.asm: wadr2 takes CELLBUF at a page and the top group's slots in whole rows of 16"
        endif

; --- (m2e) map 2's camera (docs/V9990_MAP2_PLAN.md m2e): both layers at the camera's x (L5: no parallax) and both Y scrolls
; from cam_y at the blank. Map 2's columns hold their 64 rows (world y 8 r mod 512 on name row r, layers A and B from row
; 0), so a Y move writes no name; COLQ takes two of them a picture (2 x 129 + 1 B, map 1's room at COLQ: mp_cqc), the next
; picture walks again while it was full. The play's sprites behind layer A (P1's bit 5, T1), list 4's in front.
V9_CQ2:  equ 2                  ; map 2's COLQ: its columns a picture (mp_cqc)
        if COLQ+1+V9_CQ2*129 > HUDG
        error "msx/v9k/v9ovf.asm: map 2's COLQ of 64-row columns reaches HUDG (msx/v9k/v9ram.inc)"
        endif
cam_regs2:                      ; (mp_cam, cq_set2) map 1's cam_regs, then layer B at layer A's x, and the Y scrolls: the
        call cam_regs           ; window's first line (camyw) mod 512 in both layers
        ld hl,(camxw)
        ld (tmpw),hl            ; layer B's world x (cols_queue's)
        ld hl,(nxreg)
        ld (nxreg+2),hl         ; R#23-R#24 = R#19-R#20
        ld hl,(camyw)
        ld a,h
        and 1
        ld h,a
        ld (nyreg),hl           ; R#17-R#18 and R#21-R#22
        ld (nyregb),hl          ; (m2j2) R#21-R#22 apart (FAR33's Way A: layer A at the van from the arena's switch)
        ret

scroll_w2:                      ; (mp_scw: v9_irq's, interrupts off) map 1's x scrolls (HL = nxreg), then R#17-R#18 and
        call scroll_w           ; R#21-R#22 (the runs whole); COLQ full: columns may be owed, so the next picture's
        ld a,(sw_pend)          ; cols_queue walks again (cq_more). (m2k3) A new stretch's LOW run from this blank on:
        or a                    ; the picture it shows holds the stretch's cells (scn_chk2)
        jr z,sw2a
        xor a
        ld (sw_pend),a
        ld hl,(sw_new)
        ld (mp_swo+1),hl
sw2a:   ld a,17
        out (V9_SEL),a
        ld a,(nyreg)
        out (V9_REG),a
        ld a,(nyreg+1)
        out (V9_REG),a
        ld a,21
        out (V9_SEL),a
        ld a,(nyregb)
        out (V9_REG),a
        ld a,(nyregb+1)
        out (V9_REG),a
        ld a,(COLQ)
        cp V9_CQ2
        ret c
        ld (cq_more),a
        ret

cq_set2:                        ; (mp_jcq: v9s_round's cols_queue, interrupts off) every window column of both layers at
        call cam_regs2          ; the camera, V9_CQ2 a pass with cols_write between; the last pass's left for v9s_round's
cqs1:   call cols_queue         ; cols_write
        ld a,(COLQ)
        cp V9_CQ2
        ret c
        ld (cq_more),a
        call cols_write
        jr cqs1

sat_close2:                     ; (mp_scl: v9_pic's) (m2i) FAR33's d3_scl2: the crowd's second run and the hostages, list 4
        ld hl,d3_m2k3+9         ; (the explosions and the boom in front of layer A), then the play's other sprites behind
        ld a,FAR33_BANK         ; layer A (bit 5 of byte 3); then sat_close
        call fx_far
        jp sat_close
nyreg:  dw 0                    ; (m2e) R#17-R#18 (= R#21-R#22) for the next blank
nyregb: dw 0                    ; (m2j2) R#21-R#22 (cam_regs2: nyreg's; FAR33's Way A: + 256 from the arena's switch)
        if (nyreg != M2_NYREG) | (nyregb != M2_NYREG+2)
        error "msx/v9k/v9ovf.asm: nyreg and nyregb off M2_NYREG (msx/v9k/v9ram.inc)"
        endif

m2wxl:  push bc                 ; (EQ1; m2_wxo) the V9990's line 227: the frame's colours (its frame's flag is down since this blank's start)
        push de
        call v9_irq
        pop de
        pop bc
        ret
        if $ > M2OS
        error "msx/v9k/v9ovf.asm: map 2's page-0 code reaches M2OS (msx/v9k/v9ovf.inc)"
        endif
        ds M2OS-$, 0
m2os:   jp os_run               ; M2OS: (m2i) page 0's os_run (IX the first block, B the count) and os_one, for FAR33's
        jp os_one               ; d3_scl2 (msx/v9k/v9draw.asm)
        if $ != M2K3V
        error "msx/v9k/v9ovf.asm: M2OS's entries off M2K3V (msx/v9k/v9ovf.inc)"
        endif
st_cur:  db 0FFh                ; (m2k3) the stretch (0-5, 0FFh: none yet), its LOW run's switch, the run
sw_pend: db 0
sw_new:  dw 0
        if (st_cur != M2K3V) | ($ != scn_key) | (M2_LOW1+66 > scn_tab+240) | (M2_LOW0 != scn_tab)
        error "msx/v9k/v9ovf.asm: m2k3's bytes off msx/v9k/v9ram.inc (M2K3V, M2_LOW0-1 in scn_tab's room)"
        endif
        if (sw_pend != M2K3V+1) | (sw_new != M2K3V+2) | (mp_swo != MP_SWO) | (wadr != M2_WADR) | (M4V+M4V_N > scn_tab+240)
        error "msx/v9k/v9ovf.asm: m2k4's places off msx/v9k/v9ram.inc (sw_pend, sw_new, MP_SWO, M2_WADR, M4V in scn_tab's room)"
        endif
; --- the tables (copied with the code; filled at a scene change)
        if $ > scn_key
        error "msx/v9k/v9ovf.asm: map 2's page-0 code reaches scn_key (msx/v9k/v9ram.inc)"
        endif
        if (SCNBUF + SCN_MAX != REMAP1) | (REMAP1 & 255) | (scn_key + 2 != SCNBUF) | (OVB_TAB != REMAP1 + 256)
        error "msx/v9k/v9ovf.asm: scn_key, SCNBUF, REMAP1 and OVB_TAB in a row (msx/v9k/v9ram.inc)"
        endif
        ds OVB_TAB-$, 0         ; (m2k2) m2e's room, scn_key, SCNBUF and REMAP1 (v9_mapset's copy of map 2's): zeros
ovb_tab: db REMAP2/256-2, REMAP1/256, REMAP2/256, REMAP2/256+1  ; (m2k2) ov_ent's page by palette bank
        ds MP_TAB-$, 0
mp_scd: equ MP_TAB+2*MP_N-1     ; (m2k2) a map's site: the scene table's place (map 1 scn_tab, map 2 SCNBUF)
mp_sites:                       ; (m2d) MP_TAB: each map site's operand (tools/v9k/m2d/v9mt.py, msx/v9k/v9rset.asm
        include "v9mts.inc"     ; mp_patch), then scn_tab's place (v9_mapset copies the map's scene table there)
        dw scn_tab
        include "v9mtd.inc"     ; (m2k2) mp_desc, here (MPD_TAB) instead of FAR30
        if (mp_sites != MP_TAB) | (mp_desc != MPD_TAB) | ($ > v9_mreq) | (MP_N != MP_N9) | (MT_LEN != MT_LEN9)
        error "msx/v9k/v9ovf.asm: MP_TAB or mp_desc off msx/v9k/v9ram.inc, or they reach v9_mreq"
        endif
        ds MV_AT+MT_LEN9-$, 0   ; (m2k2) v9_mreq, MV (170de76a's place): zeros in the copy
; (jy4) in the old MP_TAB's 72 bytes: what map 4's own page 0 (msx/v9k/v9r4.asm, a copy of this one in the mapper's segment 9)
; needs at the same place in both (msx/v9k/v9ram4.inc M4_RS, M4W1, M4O1): the way over to it (the site mp_skj,
; ovf_round's scene check: FAR35's r4_rs), and the copies through page 1, which hides the fixed code meanwhile (interrupts
; off): A = the segment shown there, 4 (the fixed code's own) back after. The other maps run none of it
m4_rs:  ld hl,FAR_AT+24
        ld a,FAR35_BANK
        jp fx_far
m4w1:   out (0FDh),a            ; LDIR
        ldir
        ld a,4
        out (0FDh),a
        ret
m4o1:   out (0FDh),a            ; OTIR, E times
m4o2:   otir
        dec e
        jr nz,m4o2
        ld a,4
        out (0FDh),a
        ret
        if (m4_rs != 1B68h) | (m4w1 != 1B70h) | (m4o1 != 1B79h)
        error "msx/v9k/v9ovf.asm: map 4's entries off msx/v9k/v9ram4.inc"
        endif
        if $ > OVL0
        error "msx/v9k/v9ovf.asm: map 4's entries reach OVL0"
        endif
        ds OVL0-$, 0
        ds 1E00h-$, 0           ; (K3v) OVL0, OVL1 and HSAT here (msx/v9k/v9ram.inc), REMAP2 at 1E00h
        if $ != 1E00h
        error "msx/v9k/v9ovf.asm: REMAP2 off 1E00h (msx/v9k/v9draw.asm takes it there)"
        endif
REMAP2: ds 256, 0               ; bank 2's pixel pairs in layer A's entries
REMAP3: ds 256, 0               ; bank 3's
