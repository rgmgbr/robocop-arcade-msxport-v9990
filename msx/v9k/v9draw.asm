; msx/v9k/v9draw.asm (FAR33, m2a, 2026-12-12): the V9990 renderer's drawers in a ROM bank, out of page 0 (msx/v9k/v9r.asm
; runs from page 0's RAM) so that page 0 keeps 1.5 KB for map 2; and the bank for map 2's drawers (steps m2d, m2e,
; m2i, m2j). Called from page 0 through fx_far (A = FAR33_BANK, HL = an entry below), page 0 on the renderer's RAM;
; page 0's routines through its jump table (msx/v9k/v9rjt.inc). Moved as they were:
; - the canvas of a (b) scene (msx/v9k/v9ovf.asm ovf_draw's odr4 on, K4c: none of map 1's scenes is (b));
; - ED-209's pieces (obj_ed past its ED_PH test), the crates' explosion (obj_boom past its tests), his punch's spark
;   (obj_spark past its pk_vis test), a bullet's muzzle flash (obu_flash past its tests): each draws only while it
;   shows, at fx_far's 184 T a picture then.

        include "main_labels.inc"
        include "v9k.inc"
        include "v9ram.inc"
        include "v9edv.inc"     ; ED-209's and the boom's objects (the logic's, read only)
        include "v9rjt.inc"

        org FAR_AT
        jp d3_none              ; FAR_AT+0: the stub entry point (map 2's drawers to come)
dc_tab: jp dc_go                ; FAR_AT+3: the canvas (msx/v9k/v9ovf.asm odr4)
de_tab: jp de_go                ; FAR_AT+6: ED-209's pieces
        jp db_go                ; FAR_AT+9: the crates' explosion
        jp ds_go                ; FAR_AT+12: his punch's spark
        jp df_go                ; FAR_AT+15: a bullet's muzzle flash (IX the bullet)
        if ($ != d3_flash+3) | (dc_tab != d3_canvas) | (de_tab != d3_ed)
        error "msx/v9k/v9draw.asm: its jump table off msx/v9k/v9rjt.inc"
        endif
d3_none:
        ret

        include "v9k_scenes.inc"   ; V9_CVY, V9_RSY (the canvas's and the remap slots' lines). Its scn_tab comes along,
                                   ; never read here: page 0's (msx/v9k/v9ovf.asm) is the one the blank reads
        include "v9ovf.inc"
RS_HI:    equ V9_RSY*128/65536    ; the remap slots' VRAM address (A18-16, then bits 15-8): msx/v9k/v9ovf.asm's
RS_MID:   equ (V9_RSY*128/256)&255
REMAP2:   equ 1E00h               ; msx/v9k/v9ovf.asm's (checked there)

; --- the canvas (msx/v9k/v9ovf.asm, K4c): the taken objects' cells, the scenery's patterns, their cells over it
dc_go:   ld a,(cv_set)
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
        call r0_obent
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
        call dx_entxy
        push af
        push hl
        call dx_col3
        ld hl,g_c0
        sub (hl)
        ld c,a
        pop hl
        ld de,15
        add hl,de
        call dx_col3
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
        call r0_mul16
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
        call r0_cewait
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
        call r0_stkey
        ld a,(ix+3)
        rlca
        rlca
        and 3
        ld l,a                  ; (m2k2) the remap page by palette bank (OVB_TAB: 0 and 2-3 as before, bank 1
        ld h,OVB_TAB/256        ; REMAP1, m2k's), in the 4 bytes of sub 2 / add a,REMAP2/256: nothing after moves
        ld a,(hl)
        ld (rmph),a
        call r0_cewait            ; (it takes DE: first)
        ld a,RS_HI
        ld (dsth),a
        ld a,(rslot)
        add a,a
        add a,a
        add a,a
        ld e,a
        ld d,RS_MID
        push ix
        call r0_csend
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
        call dx_entxy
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

; --- ED-209 (msx/v9k/v9r.asm obj_ed, page 0 tests ED_PH): its smoke over its gun over its body
de_go:
        ld hl,0                 ; (K3v) its hit's flash (draw_2c: every piece in palette 15 while +$2B): the green records,
        ld a,(ED_FL)            ; V9_EDFL - V9_ED_BASE on (tools/v9k/mkv9game.py); (K3w) only in the hit's own tick, ex_fl 2
        cp 2                    ; (msx/ed209.asm: ed_damage comes after ed_fight's decrement), as MAME's +$2B is 1 for one
        jr nz,oe0               ; tick a hit (M17); 1, the tick after, drew a second green picture on 13 of 65 hits
        ld hl,V9_EDFL-V9_ED_BASE
oe0:    ld (edfo),hl
        ld hl,(ED_X)
        ld a,h
        or l
        ret z
        ld a,(ED_F)
        dec a
        cp 8
        ret nc
        ld (blk_k),a
        ld de,(ED_Y)
        call r0_anchor
        ld a,(ED_SM)            ; (K3f) its smoke (+$43 1-4) at y + SMDY by its body frame, x its anchor's
        dec a
        cp 4
        jr nc,oe_ns
        add a,a
        ld c,a
        ld a,(ED_FACE)
        and 1
        add a,c
        ld c,a
        ld a,HEAD
        call map8
        ld a,(blk_k)
        ld e,a
        ld d,0
        ld hl,08000h+V9_SMDY
        add hl,de
        ld a,(hl)
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld hl,(ay16)
        push hl
        add hl,de
        ld (ay16),hl
        ld l,c
        ld h,0
        ld de,V9_SM_BASE
        add hl,de
        ld de,(edfo)
        add hl,de
        call r0_entrec
        pop hl
        ld (ay16),hl
oe_ns:  ld a,(ED_GF)
        dec a
        cp 3
        jr nc,oe_body
        push af
        ld a,HEAD
        call map8
        ld a,(blk_k)
        add a,a
        ld l,a
        ld h,0
        ld de,08000h+V9_EDGUN
        add hl,de
        ld c,(hl)               ; gx (facing right), gy
        inc hl
        ld b,(hl)
        ld a,(ED_FACE)
        and 1
        jr z,oe1
        ld a,c
        neg
        ld c,a
oe1:    ld hl,(ax16)            ; the gun's anchor
        push hl
        ld a,c
        ld e,a
        rla
        sbc a,a
        ld d,a
        add hl,de
        ld (ax16),hl
        ld hl,(ay16)
        push hl
        ld a,b
        ld e,a
        rla
        sbc a,a
        ld d,a
        add hl,de
        ld (ay16),hl
        pop de
        pop bc
        pop af
        push bc
        push de
        add a,a
        ld l,a
        ld a,(ED_FACE)
        and 1
        add a,l
        ld l,a
        ld h,0
        ld de,V9_EDG_BASE
        add hl,de
        ld de,(edfo)
        add hl,de
        call r0_entrec
        pop hl
        ld (ay16),hl
        pop hl
        ld (ax16),hl
oe_body:
        ld a,(blk_k)
        add a,a
        ld l,a
        ld a,(ED_FACE)
        and 1
        add a,l
        ld l,a
        ld h,0
        ld de,V9_ED_BASE
        add hl,de
        ld de,(edfo)
        add hl,de
        jp r0_entrec

; --- the crates' explosion (msx/v9k/v9r.asm obj_boom, page 0 tests it): A its picture - 1 again (fx_far took A)
db_go:  ld a,(VBM_F)
        dec a
        push af
        ld a,(VBM_YB)           ; (K3s) its page line + 256: the world's y that anchor takes (it was drawn 256 lines
        ld l,a                  ; up, off the window: no explosion showed, the crates' nor the grenade's)
        ld h,1
        ld de,-V9_BM_DY
        add hl,de
        ex de,hl
        ld hl,(VBM_X)
        ld bc,WORLD_X0-V9_BM_DX
        add hl,bc
        call r0_anchor
        pop af                  ; its record: V9_EXPL_BASE + (f - 1) x 6 (kind 0, facing 0)
        ld l,a
        ld h,0
        ld e,l
        ld d,h
        add hl,hl
        add hl,de
        add hl,hl
        ld de,V9_EXPL_BASE
        add hl,de
        jp r0_entrec

; --- his punch's spark (msx/v9k/v9r.asm obj_spark, page 0 tests pk_vis): A pk_vis again
ds_go:  ld a,(pk_vis)
        ld hl,(pk_x)
        ld de,(pk_y)
        bit 3,a                 ; (K3n) his shot spent by a hit (sk_put's CBh): one step on, where the arcade drew it
        jr z,osk1               ; last (shot_vel3's whole parts by its code: within a pixel)
        push de
        push hl
        ld a,(sk_c)
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,shot_vel3+1
        add hl,de
        ld a,(hl)
        inc hl
        inc hl
        ld c,(hl)
        pop hl
        call add_signed
        ex (sp),hl
        ld a,c
        call add_signed
        ex de,hl
        pop hl
osk1:   call r0_anchor
        ld hl,V9_EB_BASE+8
        jp r0_entrec

; --- a bullet's muzzle flash (msx/v9k/v9r.asm obu_flash, page 0 tests it; IX the bullet): A its +13 again
df_go:  ld a,(ix+13)
        inc a
        ld b,a                  ; the steps back
        push bc
        ld a,(ix+9)
        rla
        sbc a,a
        ld c,a                  ; vx's sign
        ld d,(ix+2)
        ld l,(ix+3)
        ld h,(ix+4)
obf1:   ld a,d
        sub (ix+8)
        ld d,a
        ld a,l
        sbc a,(ix+9)
        ld l,a
        ld a,h
        sbc a,c
        ld h,a
        djnz obf1
        pop bc
        push hl                 ; the first place's x
        ld a,(ix+11)
        rla
        sbc a,a
        ld c,a
        ld d,(ix+5)
        ld l,(ix+6)
        ld h,(ix+7)
obf2:   ld a,d
        sub (ix+10)
        ld d,a
        ld a,l
        sbc a,(ix+11)
        ld l,a
        ld a,h
        sbc a,c
        ld h,a
        djnz obf2
        ex de,hl
        pop hl
        call r0_anchor
        ld l,(ix+1)
        ld h,0
        ld de,V9_EBF_BASE
        add hl,de
        jp r0_entrec

dx_entxy:                       ; (m2a) msx/v9k/v9ovf.asm ent_xy's copy (keep them the same): IX -> an entry: HL = its
        ld l,(ix+2)             ; world x (camxw + x), A = its y + 20
        ld a,(ix+3)
        and 3
        ld h,a
        cp 3
        jr nz,dxy1
        ld h,0FFh               ; (x -15..-1)
dxy1:   ld de,(camxw)
        add hl,de
        ld a,(ix+0)
        add a,21                ; (byte 0 = y - 1)
        ret

dx_col3:                        ; (m2a) msx/v9k/v9ovf.asm col3's copy: A = HL / 8
        ld a,l
        srl h
        rra
        srl h
        rra
        srl h
        rra
        ret

; --- (m2k3, 2026-12-13) map 2's bottom HUD group by stretch A-F (tools/v9k/m2k3/m2k3_low.py; build/v9k/game2/m2k3.inc).
; Map 1's bottom glyphs draw with bank 1's pens 3-15 (their bank-1 part) and map 1's LOW writes those colours at line
; 183; on map 2 bank 1 holds characters, so each stretch takes m2f's free entries (banks 0-3) for the 13 colours: LOW's
; run of the stretch, each bottom block's two cells in the stretch's two banks (part 0: the text's, part 1: the other;
; the MT's HUDPB 2 and 3, put_raw2), each pixel in the cell of its colour's bank with the pen of its entry. Reached
; from page 0 (msx/v9k/v9ovf.asm scn_chk2 and wadr2) through fx_far at its fixed place, past the drawers' room.
        include "v9mt.inc"      ; MTO_HUDPB, V9_NBTOP
        if $ > d3_m2k3
        error "msx/v9k/v9draw.asm: FAR33's drawers reach m2k3's part (msx/v9k/v9ram.inc d3_m2k3)"
        endif
        ds d3_m2k3-$, 0
        jp m3_new               ; d3_m2k3+0: a new stretch (C), DE = the slot for its LOW run (scn_chk2)
        jp m3_cell              ; d3_m2k3+3: a bottom block's cell (C = the stretch; wadr2, from FAR30's hud_cells)

m3_new:                         ; its LOW run into the slot, the bottom group's cell banks, its blocks built again
        ld a,c
        push af
        add a,a
        ld l,a
        ld h,0
        ld bc,m2k3_low
        add hl,bc
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld bc,66                ; the slot whole (the run's count bounds what bandw reads)
        ldir
        pop af
        push af
        add a,a
        ld l,a
        ld h,0
        ld bc,m2k3_pb
        add hl,bc
        ld de,MV_AT+MTO_HUDPB+2 ; put_raw2's banks for the bottom group's parts 0 and 1
        ldi
        ldi
        ld hl,HUDL+4*V9_NBTOP   ; the bottom blocks' glyphs unknown: hud_sprites builds their cells again (into their
        ld b,4*(V9_NBLK-V9_NBTOP)       ; other pair) and the HUD's part of the table (hud_ok 0)
m3n1:   ld (hl),0FFh
        inc hl
        djnz m3n1
        xor a
        ld (hud_ok),a
        pop af
        ret

m3_cell:                        ; C = the stretch, E bit 3 the part (slot V9_HUD_SLOT0 + 4 blk + 2 phase + part); HL =
        ld a,e                  ; CELLBUF, HEAD at 8000h (hud_cells). Part 0: CELLBUF from the block's glyphs (GLY4),
        and 8                   ; their bank-1 part (hud_cells' part 1 build); part 1: CELLBUF as hud_cells built it.
        push af                 ; Each pixel kept when its pen's entry is in the part's bank, with that entry's pen;
        jr nz,m3c4              ; the part's bit in hmask (HUDM: its sprite) when it has pixels
        push bc
        ld hl,CELLBUF
        ld de,CELLBUF+1
        ld bc,127
        ld (hl),0
        ldir
        ld c,0                  ; C = the place (0 TL, 1 TR, 2 BL, 3 BR: hud_cells' hc_place)
m3c1:   ld hl,GLY4
        ld a,l
        add a,c
        ld l,a
        ld a,(hl)
        or a
        jr z,m3c3
        dec a
        ld l,a
        ld h,0
        ld d,h
        ld e,l
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,de               ; x 65
        ld de,08000h+V9_GLYPH
        add hl,de
        bit 1,(hl)              ; its bank-1 part
        jr z,m3c3
        ld de,33
        add hl,de
        ld a,c
        and 2
        add a,a
        add a,a
        add a,a
        add a,a
        add a,a                 ; BL, BR: 64 bytes down
        ld e,a
        ld a,c
        and 1
        add a,a
        add a,a                 ; TR, BR: 4 right
        add a,e
        ld e,a
        ld d,CELLBUF/256
        ld b,8
m3c2:   push bc
        ld bc,4
        ldir
        ld a,e
        add a,4
        ld e,a
        pop bc
        djnz m3c2
m3c3:   inc c
        ld a,c
        cp 4
        jr c,m3c1
        pop bc
m3c4:   pop af                  ; the tables: m2k3_nib + 64 stretch + 32 part (high nibbles, then low)
        push af
        ld l,c
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add a,a
        add a,a
        add a,l
        ld l,a
        ld de,m2k3_nib
        add hl,de
        push hl
        ld a,l
        add a,16
        ld c,a                  ; C: the low nibbles' table (H its page)
        ld de,CELLBUF
        ld b,128
m3c5:   ld a,(de)
        and 0Fh
        or c
        ld l,a
        ld a,(de)
        and 0F0h
        or (hl)
        ld (de),a
        inc de
        djnz m3c5
        pop hl
        ld c,l                  ; C: the high nibbles' table
        ld de,CELLBUF
        ld b,128
m3c6:   ld a,(de)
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
        inc de
        djnz m3c6
        ld hl,CELLBUF
        ld b,128
        xor a
m3c7:   or (hl)
        inc hl
        djnz m3c7
        ld c,a
        pop af
        ld hl,hmask
        or a
        jr nz,m3c8
        or c                    ; part 0: its sprite when it has pixels
        ret z
        set 0,(hl)
        ret
m3c8:   ld a,c                  ; part 1: none when it has none
        or a
        ret nz
        res 1,(hl)
        ret
        if (CELLBUF & 255) | (V9_HUD_SLOT0 & 3)
        error "msx/v9k/v9draw.asm: m3_cell takes CELLBUF at a page and the HUD's slots in fours"
        endif

        include "m2k3.inc"      ; each stretch's LOW run, cell banks and nibble tables (256-aligned)
        if (m2k3_nib & 255) | ($ > FAR_AT+2000h)
        error "msx/v9k/v9draw.asm: m2k3's nibble tables off a page, or FAR33 past 8 KB"
        endif
