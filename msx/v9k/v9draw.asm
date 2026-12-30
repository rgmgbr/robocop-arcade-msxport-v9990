; msx/v9k/v9draw.asm (FAR33, m2a, 2026-12-12): the V9990 renderer's drawers in a ROM bank, out of page 0 (msx/v9k/v9r.asm
; runs from page 0's RAM) so that page 0 keeps 1.5 KB for map 2; and the bank for map 2's drawers (steps m2d, m2e,
; m2i, m2j). Called from page 0 through fx_far (A = FAR33_BANK, HL = an entry below), page 0 on the renderer's RAM;
; page 0's routines through its jump table (msx/v9k/v9rjt.inc). Moved as they were:
; - the canvas of a (b) scene (msx/v9k/v9ovf.asm ovf_draw's odr4 on, K4c: none of map 1's scenes is (b));
; - ED-209's pieces (obj_ed past its ED_PH test), the crates' explosion (obj_boom past its tests), his punch's spark
;   (obj_spark past its pk_vis test), a bullet's muzzle flash (obu_flash past its tests): each draws only while it
;   shows, at fx_far's 184 T a picture then.
; (fx71) and the shells of ED-209 and of round 2's van (type 5), with the flash at ED-209's gun.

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
        jp de_shl               ; FAR_AT+18: (fx71) the shells, with the flash at ED-209's gun
        if ($ != d3_shell+3) | (d3_shell != d3_flash+3) | (dc_tab != d3_canvas) | (de_tab != d3_ed)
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

; --- a bullet's muzzle flash (msx/v9k/v9r.asm obu_flash, page 0 tests it; IX the bullet)
df_go:  call df_at
        ld l,(ix+1)
        ld h,0
        ld de,V9_EBF_BASE
        add hl,de
        jp r0_entrec
df_at:  ld a,(ix+13)            ; the first place of the bullet IX, where its flash stays: its place less a step for each
        inc a                   ; tick that it has moved, +13, and for the one of its first (msx/bullets.asm eb_fire)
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
        jp r0_anchor

; --- (fx71) the shells, eb_tab's type 5: ED-209's and round 2's van's (msx/v9k/v9r.asm obj_robs, before RoboCop). ED-209's
; gun flashes at the shell's first place in the shell's first tick (the first picture) and in its third (the second), not
; between them (the arcade's $BF52, which task_14 $74AC calls for these shells: list $3AC74 by the gun's frame); a shell
; that strikes in one of those ticks keeps the flash while its spark shows. The flash comes before its shell, in front of
; it, as in the arcade. Until test ROM 70 round 1 had none; round 8's: msx/v9k/v9boss8.asm b8_fl. The shell and its spark
; stand at the arcade's place, 7 left of theirs and 7 above it (the records of maps 1 and 2: 8 and 8). The flash is of a
; class of its own: where it would be a line's 17th sprite (2 pictures in 6,300 of the fight), it alone is left out
; (msx/v9k/v9ovf.asm ovf_pick), and no piece of a character is.
de_shl: push ix                 ; (RoboCop's mark keeps the IX that he had: msx/v9k/v9ovf.asm om_mark, v9gate.asm g2_shs)
        ld hl,eb_tab
        ld de,EB_LEN
        ld bc,EB_N*256+5
esh1:   ld a,(hl)
        cp c
        call z,esh_1
        add hl,de
        djnz esh1
        pop ix
        ret
esh_1:  push bc
        push de
        push hl
        push hl
        pop ix
esh_x:  ld a,(st_map)           ; IX = a shell. (The van's own flash: msx/v9k/v9van.asm)
        dec a
        jr nz,esh4
        ld a,(ix+13)            ; the ticks it has moved after its first
        or a
        jr z,esh2
        sub 2
        jr nz,esh4
        inc a
esh2:   push af                 ; the picture, 0 or 1
        call df_at
        ld a,(ix+1)             ; the gun by the shell's direction: 1, 2, 3 facing right; 7, 6, 5 facing left
        dec a
        cp 3
        jr c,esh3
        neg
        add a,9
esh3:   add a,a
        ld l,a
        pop af
        add a,l
        ld l,a
        ld h,0
        ld de,V9_EDMF
        add hl,de
        ld a,OC_FLASH
        ld (ocls),a
        call r0_entrec
        xor a
        ld (ocls),a
esh4:   ld l,(ix+3)             ; the shell by its direction, or its spark while +12 counts
        ld h,(ix+4)
        inc hl
        ld e,(ix+6)
        ld d,(ix+7)
        inc de
        call r0_anchor
        ld hl,V9_EB_BASE+8
        ld a,(ix+12)
        or a
        jr nz,esh5
        ld l,(ix+1)
        ld h,a
        ld de,V9_EBD_BASE+16
        add hl,de
esh5:   call r0_entrec
        pop hl
        pop de
        pop bc
        ret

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
        include "v9vanr.asm"    ; (HV1) the van's arena's copies (msx/v9k/v9van.asm vs1, vs2)
        if $ > d3_m2k3
        error "msx/v9k/v9draw.asm: FAR33's drawers reach m2k3's part (msx/v9k/v9ram.inc d3_m2k3)"
        endif
        ds d3_m2k3-$, 0
        jp m4_chk               ; d3_m2k3+0: (m2k4) a picture's stretch (C, DE = s; scn_chk2): a switch, or a block ahead
        jp m3_cell              ; d3_m2k3+3: a bottom block's cell (wadr2, from FAR30's hud_cells; DE its slot's place)
        jp d3_green             ; d3_m2k3+6: (m2i) a flashing remap type's piece: its cell's green copy (page 0's put_s2)
        jp d3_scl3              ; d3_m2k3+9: (m2i) the picture's end on map 2 (page 0's sat_close2); (m2i3) then the car

; (m2k4, 2026-12-13) no picture held at a switch. Over the pictures before a stretch's start (M4_AHEAD of the course s),
; each bottom block with glyphs is built for the next stretch into its hidden pair, one a picture (m4_pre); at the switch
; those blocks flip to that pair with their masks, and LOW's run goes in at the same blank (m4_chk). A block built
; through m3_cell meanwhile (hud_cells: its glyphs changed) loses its pair built ahead (pb_v) and is built again at the
; switch as before; one built again in the switch's own picture keeps the pair it was flipped to (sw_fl).
m4_chk:                         ; C = the picture's stretch, DE = its course s (scn_chk2: v9_pic's, ovf_round's)
        call vv_hook            ; (m2j2) Way A's job and the van's scrolls (msx/v9k/v9van.asm)
m4_chkv:                        ; (jy2) map 4's way in (page 0's m4skc): its boss is no van
        xor a                   ; the last picture's flips are shown: m3_cell's keep (sw_fl) is for its own picture only
        ld (sw_fl),a
        ld a,(M2_STCUR)
        cp c
        jp z,m4_pre
        ld b,a                  ; a new stretch (B the last one, 0FFh at the round's start): st_cur, LOW's run into the
        ld a,c                  ; slot the line interrupt does not read (mp_swo's operand reads the other), the cells'
        ld (M2_STCUR),a         ; banks
        ld hl,(MP_SWO+1)
        ld de,M2_LOW0
        or a
        sbc hl,de
        jr nz,m4c1
        ld de,M2_LOW1
m4c1:   ld (M2_SWNEW),de
        push bc
        call m3_new
        pop bc
        ld a,b                  ; the blocks built ahead count when built for this stretch in a stretch's pictures (not
        inc a                   ; at the round's start: pb_* then hold another round's or the power-on's bytes)
        jr z,m4c2
        ld a,(pb_st)
        cp c
        ld a,(pb_v)
        jr z,m4c3
m4c2:   xor a
m4c3:   ld (m4_t),a
        xor a
        ld (m4_f),a
        ld b,0                  ; B = the bottom block (0-7)
m4c4:   ld hl,m4_t
        srl (hl)
        jr nc,m4c6
m4cp:   ld a,b                  ; built ahead: its pair shown, with its mask
        add a,V9_NBTOP
        ld e,a
        ld d,0
        ld hl,HUDP
        add hl,de
        ld a,(hl)
        xor 1
        ld (hl),a
        ld hl,HUDM
        add hl,de
        ex de,hl
        ld l,b
        ld h,0
        push bc
        ld bc,pb_m
        add hl,bc
        pop bc
        ld a,(hl)
        ld (de),a
        call m4_bit
        ld hl,sw_fl
        or (hl)
        ld (hl),a
        jr m4c7
m4c6:   ld a,b                  ; not built ahead: with no glyph, nothing (no cell in any stretch, HUDM 0); its glyphs
        add a,a                 ; unknown (HUDL 0FFh: a round's start), built again by hud_sprites (the HUD's inputs
        add a,a                 ; taken as changed: hud_ok 0); else built now for the new stretch into its hidden pair
        ld e,a                  ; (as ahead: m4_blk) and flipped as the others
        ld d,0
        ld hl,HUDL+4*V9_NBTOP
        add hl,de
        ld a,(hl)
        cp 0FFh
        jr z,m4cb
        inc hl
        or (hl)
        inc hl
        or (hl)
        inc hl
        or (hl)
        jr z,m4c7
        ld a,(M2_STCUR)
        ld c,a
        call m4_blk
        jr m4cp
m4cb:   ld a,1
        ld (m4_f),a
m4c7:   inc b
        ld a,b
        cp V9_NBLK-V9_NBTOP
        jr c,m4c4
        ld a,(m4_f)             ; the table's HUD part: with a block built again, built again by hud_sprites (hud_ok 0:
        or a                    ; its glyphs compared, hs_build); with none, rebuilt here for the flipped pairs, masks
        jr nz,m4c9              ; and banks (m4_hud: HSAT, HLINE, hud_n as hs_build leaves them; hs_same copies them)
        ld a,(hud_ok)
        or a
        call nz,m4_hud
        jr m4ca
m4c9:   xor a
        ld (hud_ok),a
m4ca:   xor a
        ld (pb_v),a
        dec a
        ld (pb_st),a
        ld a,1
        ld (M2_SWPEND),a        ; the run from the blank that shows this picture on (scroll_w2)
        ret

m4_hud:                         ; HSAT, HLINE and hud_n as hs_build, hud_put, put_raw2 and put_raw leave them (hs_keep):
        ld hl,HLINE             ; block by block, part 0's entry then part 1's as HUDM's bits: y - 1, the slot (V9_HUD_SLOT0
        ld de,HLINE+1           ; + 4 blk + 2 HUDP + part), x, the bank in bits 7-6 (the MT's HUDPB, + 2 for the bottom
        ld bc,211               ; group); each entry counted on its lines y to y + 15 below 212. The blocks' x and y in
        ld (hl),0               ; the head's table (HEAD at 8000h: V9_BLOCKS + 1 + 4 blk: row, column, x, y)
        ldir
        ld a,(sh_8)
        push af
        ld a,HEAD
        call map8
        xor a
        ld (m4_n),a
        ld (m4_k),a
m4u1:   ld a,(m4_k)
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        ld de,08000h+V9_BLOCKS+3
        add hl,de
        ld a,(hl)
        ld (m4_x),a
        inc hl
        ld a,(hl)
        ld (m4_y),a
        xor a                   ; part 0
        call m4_ent
        ld a,1
        call m4_ent
        ld hl,m4_k
        inc (hl)
        ld a,(hl)
        cp V9_NBLK
        jr c,m4u1
        ld a,(m4_n)
        ld (hud_n),a
        pop af
        jp map8
m4_ent:                         ; block m4_k's entry of part A when HUDM has it
        ld c,a                  ; C = the part
        ld a,(m4_k)
        ld e,a
        ld d,0
        ld hl,HUDM
        add hl,de
        ld a,(hl)
        bit 0,c
        jr z,m4n1
        rrca
m4n1:   rrca
        ret nc
        ld hl,HUDP
        add hl,de
        ld a,(hl)
        add a,a
        add a,c
        ld b,a                  ; 2 phase + part
        ld a,e
        add a,a
        add a,a
        add a,b
        add a,V9_HUD_SLOT0
        ld b,a                  ; B = the slot
        ld a,e
        cp V9_NBTOP
        ld a,c
        jr c,m4n2
        add a,2
m4n2:   ld hl,MV_AT+MTO_HUDPB
        add a,l
        ld l,a
        ld a,(hl)
        rrca
        rrca
        and 0C0h
        ld c,a                  ; C = byte 3 (x < 256)
        ld a,(m4_n)
        ld l,a
        inc a
        ld (m4_n),a
        ld h,0
        add hl,hl
        add hl,hl
        ld de,HSAT
        add hl,de
        ld a,(m4_y)
        dec a
        ld (hl),a
        inc hl
        ld (hl),b
        inc hl
        ld a,(m4_x)
        ld (hl),a
        inc hl
        ld (hl),c
        ld a,(m4_y)             ; its lines (put_raw's: 16 from y, or to line 211)
        ld l,a
        ld h,HLINE/256
        cp 212-15
        jr nc,m4n3
        inc (hl)
        inc l
        inc (hl)
        inc l
        inc (hl)
        inc l
        inc (hl)
        inc l
        inc (hl)
        inc l
        inc (hl)
        inc l
        inc (hl)
        inc l
        inc (hl)
        inc l
        inc (hl)
        inc l
        inc (hl)
        inc l
        inc (hl)
        inc l
        inc (hl)
        inc l
        inc (hl)
        inc l
        inc (hl)
        inc l
        inc (hl)
        inc l
        inc (hl)
        ret
m4n3:   ld b,16
m4n4:   cp 212
        ret nc
        inc (hl)
        inc l
        inc a
        djnz m4n4
        ret
        if (((MV_AT+MTO_HUDPB) & 255) > 252) | (HLINE & 255)
        error "msx/v9k/v9draw.asm: m4_hud takes HUDPB in one page and HLINE at a page"
        endif

m4_pre:                         ; the stretch unchanged (C, DE = s): within M4_AHEAD of the next one's start, one bottom
        ld a,c                  ; block with glyphs (none owed a build: HUDL 0FFh) built for it, into its hidden pair
        cp 5
        ret nc
        inc a
        ld c,a                  ; C = the next stretch
        add a,a
        ld l,a
        ld h,0
        push de
        ld de,m2k3_from
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        pop de
        or a
        sbc hl,de               ; its first s less s
        ret c
        ld a,h
        or a
        ret nz
        ld a,l
        cp M4_AHEAD+1
        ret nc
        ld a,(pb_st)
        cp c
        jr z,m4p1
        ld a,c
        ld (pb_st),a
        xor a
        ld (pb_v),a
m4p1:   ld b,0
m4p2:   call m4_bit
        ld hl,pb_v
        and (hl)
        jr nz,m4p3
        ld a,b
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,HUDL+4*V9_NBTOP
        add hl,de
        ld a,(hl)
        cp 0FFh
        jr z,m4p3
        inc hl
        or (hl)
        inc hl
        or (hl)
        inc hl
        or (hl)
        jr nz,m4_blk
m4p3:   inc b
        ld a,b
        cp V9_NBLK-V9_NBTOP
        jr c,m4p2
        ret

m4_blk:                         ; B = the bottom block, C = the stretch, HL = its HUDL entry + 3: its two cells for that
        dec hl                  ; stretch into its hidden pair, as hud_cells and m3_cell would build them there
        dec hl
        dec hl
        ld de,GLY4
        push bc
        ldi
        ldi
        ldi
        ldi
        pop bc
        ld a,b
        ld (m4_k),a
        ld a,c
        ld (m4_st),a
        ld a,b
        add a,V9_NBTOP
        ld e,a
        ld d,0
        ld hl,HUDP
        add hl,de
        ld a,(hl)
        xor 1                   ; the hidden pair
        add a,a
        ld d,a
        ld a,e
        add a,a
        add a,a
        add a,d
        add a,V9_HUD_SLOT0
        ld (m4_sl),a            ; its part 0's slot (V9_HUD_SLOT0 + 4 blk + 2 phase)
        ld a,(sh_8)
        push af
        ld a,HEAD
        call map8
        call m3_gly             ; part 0: the glyphs' bank-1 parts; a bank-0 part sets the mask's bit 0 (hud_cells')
        ld (m4_mk),a
        xor a
        call m4_rmx
        jr z,m4b2
        ld hl,m4_mk
        set 0,(hl)
m4b2:   ld a,(m4_sl)
        call m4_vram
        call m3_gly             ; part 1: the same pixels, the other bank's
        ld a,8
        call m4_rmx
        jr z,m4b3
        ld hl,m4_mk
        set 1,(hl)
m4b3:   ld a,(m4_sl)
        inc a
        call m4_vram
        pop af
        call map8
        ld a,(m4_k)
        ld b,a
        ld e,a
        ld d,0
        ld hl,pb_m
        add hl,de
        ld a,(m4_mk)
        ld (hl),a
        call m4_bit
        ld hl,pb_v
        or (hl)
        ld (hl),a
        ret

m4_rmx: ld hl,m4_st             ; A = the part (0, 8), the stretch m4_st's tables
        ld c,(hl)
m4_rm:                          ; A = the part (0, 8), C = the stretch: CELLBUF's pens to their entries (page 0's m2rm);
        ld l,c                  ; Z: no pixel left. The tables: m2k3_nib + 64 stretch + 32 part (high nibbles, then low)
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
        ld c,l
        ld a,l
        add a,16
        ld b,a
        call M2RM
        or a
        ret

m4_bit: push bc                 ; A = 1 << B
        inc b
        xor a
        scf
m4bt:   rla
        djnz m4bt
        pop bc
        ret

m4_vram:                        ; CELLBUF into slot A (as FAR30's cell_vram: 16 rows of 8 bytes, 128 apart), through wadr
        ld e,a                  ; itself (wadr2, r0_wadr's site on map 2, would take the cell again)
        and 0Fh
        add a,a
        add a,a
        add a,a
        ld c,a
        ld a,e
        rrca
        rrca
        rrca
        rrca
        and 0Fh
        add a,a
        add a,a
        add a,a
        ld d,a
        ld e,c
        ld hl,CELLBUF
        ld b,16
m4v1:   push bc
        ld a,3
        call M2_WADR
        ld bc,8*256+V9_VRAM
        otir
        ld a,e
        add a,128
        ld e,a
        jr nc,m4v2
        inc d
m4v2:   pop bc
        djnz m4v1
        ret

m3_new:                         ; C = the stretch, DE = the slot: its LOW run there, the bottom group's cell banks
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
        add a,a
        ld l,a
        ld h,0
        ld bc,m2k3_pb
        add hl,bc
        ld de,MV_AT+MTO_HUDPB+2 ; put_raw2's banks for the bottom group's parts 0 and 1
        ldi
        ldi
        ret

m3_gly:                         ; CELLBUF from GLY4's glyphs' bank-1 parts (hud_cells' part 1 build), HEAD at 8000h;
        ld hl,CELLBUF           ; A bit 0: a glyph with a bank-0 part (hud_cells' part 0 mask)
        ld de,CELLBUF+1
        ld bc,127
        ld (hl),0
        ldir
        xor a
        ld (m4_g0),a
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
        ld a,(hl)
        and 1
        ld de,m4_g0
        ex de,hl
        or (hl)
        ld (hl),a
        ex de,hl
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
        ld a,(m4_g0)
        ret

m3_cell:                        ; (m2k3) DE = the slot's place (E = (slot mod 16) x 8: bit 3 the part, bit 4 the phase;
        ld a,d                  ; (m2i3) a top block's cell (wadr2's top path): m3_top
        cp (V9_HUD_SLOT0+4*V9_NBTOP)/2
        jp c,m3_top
        ld a,e                  ; D = (slot / 16) x 8), CELLBUF as hud_cells built it, HEAD at 8000h; the stretch st_cur.
        rlca                    ; Part 0: CELLBUF from the glyphs' bank-1 parts; part 1: as built. Each pixel kept when
        rlca                    ; its pen's entry is in the part's bank, with that entry's pen; the part's bit in hmask
        rlca                    ; (HUDM: its sprite) when it has pixels. (m2k4) The block's cells built ahead are gone
        and 3                   ; (pb_v: this build is into its hidden pair); one flipped at this picture's switch was
        ld b,a                  ; flipped back to the shown pair by hud_cells: its phase back and DE to that pair's slot
        ld a,d                  ; (part 0, its first cell; part 1 follows HUDP)
        sub (V9_HUD_SLOT0+4*V9_NBTOP)/2
        rrca
        add a,b
        ld b,a                  ; B = the bottom block (0-7)
        call m4_bit
        ld c,a
        cpl
        ld hl,pb_v
        and (hl)
        ld (hl),a
        ld hl,sw_fl
        ld a,(hl)
        and c
        jr z,m3c0
        xor (hl)
        ld (hl),a
        ld a,e
        xor 10h
        ld e,a
        push de
        ld a,b
        add a,V9_NBTOP
        ld e,a
        ld d,0
        ld hl,HUDP
        add hl,de
        ld a,(hl)
        xor 1
        ld (hl),a
        pop de
m3c0:   push de
        ld a,e
        and 8
        push af
        call z,m3_gly
        ld a,(M2_STCUR)
        ld c,a
        pop af
        push af
        call m4_rm
        ld c,a
        pop af
        pop de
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
        if (CELLBUF & 255) | (V9_HUD_SLOT0 & 3) | ((V9_HUD_SLOT0+4*V9_NBTOP) & 15) | (V9_NBLK-V9_NBTOP > 8)
        error "msx/v9k/v9draw.asm: m3_cell takes CELLBUF at a page, the HUD's slots in fours, the bottom group's from a row of 16, 8 blocks at most"
        endif
        if ((GLY4 & 255) > 252) | (M2K3V != 17BAh)
        error "msx/v9k/v9draw.asm: m3_gly takes GLY4 in one page"
        endif

        include "m2k3.inc"      ; each stretch's LOW run, cell banks and nibble tables (64-aligned: each stretch's in one page)
        if (m2k3_nib & 63) | ($ > FAR_AT+2000h)
        error "msx/v9k/v9draw.asm: m2k3's nibble tables off 64 (each stretch's in one page), or FAR33 past 8 KB"
        endif

        include "m2i.inc"       ; (m2i) GMAP1, GMAP3, M2_EXPL (tools/v9k/m2d/mkv9map2.py): before their use (z80asm takes a
        if ((GMAP1 & 255) > 240) | ((GMAP3 & 255) > 240)   ; forward equate as 0)
        error "msx/v9k/v9draw.asm: GMAP1/GMAP3 across a page"
        endif

; (m2i, 2026-12-13) the hit flash by remap. obj_draw ($7BBC) gives every piece palette 15 while +$2B (MAME m2n/m2q: the
; taker $03, the chainsaw thug $09, $11 and the thrower $1D green for 2 ticks); their pieces have fixed palettes, so
; their +$13 15 records are their own colours (tools/v9k/m2d/mkv9map2.py: ETYPE bit 5). Each such piece's cell goes to a
; slot of its own through cell_send's remap table (GT1 for bank 1's pens, GT3 for bank 3's: palette 15's greens, bank
; 2's entries 7, 8, 12, which LOW never writes), drawn in bank 2. A copy is kept while it is shown in a row (GDIR: its
; slot still SLOTKEY FFFFh and used in this picture or the last); a new one takes a slot as slot_of's clock does.
d3_green:                       ; C = the slot slot_of gave its own cell, D = 3 or 6: A = the copy's slot (CY: none)
        ld a,d
        ld (G_B),a
        ld a,(G_OK)
        or a
        call z,dg_build
        ld a,c                  ; its key (SLOTKEY + 2 x slot) + 1: the tag
        call dg_sk
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        inc hl
        ld (G_K),hl
        ld a,l
        add a,a
        add a,a
        ld l,a
        ld h,GDIR/256
        ld (G_E),hl
        ld e,(hl)               ; E = the entry's slot, then its tag against this one
        inc l
        ld a,(hl)
        inc l
        ld h,(hl)
        ld l,a
        ld bc,(G_K)
        or a
        sbc hl,bc
        jr nz,dg_new
        ld a,e
        call dg_sk
        ld a,(hl)
        inc hl
        and (hl)
        inc a
        jr nz,dg_new            ; a key took the slot since
        ld l,e
        ld h,SLOTPIC/256
        ld a,(v9_npic)
        cp (hl)
        jr z,dg_hit
        dec a
        cp (hl)
        jr nz,dg_new            ; not shown in the last picture: a set-up may have cleared it
        inc a
dg_hit: ld (hl),a
        ld a,e
        or a
        ret
dg_new: ld a,(v9_npic)          ; a slot as slot_of's so_new takes one (SLOTPIC not this picture nor the last)
        ld c,a
        ld a,(hand)
        ld b,V9_HUD_SLOT0
dgn1:   inc a
        cp V9_HUD_SLOT0
        jr c,dgn2
        xor a
dgn2:   ld l,a
        ld h,SLOTPIC/256
        ld e,a
        ld a,(hl)
        cp c
        jr z,dgn3
        inc a
        cp c
        jr nz,dg_got
dgn3:   ld a,e
        djnz dgn1
        ld hl,(v9_miss)         ; none: the piece as it is
        inc hl
        ld (v9_miss),hl
        scf
        ret
dg_got: ld a,e
        ld (hand),a
        ld (hl),c               ; SLOTPIC: this picture
        call dg_sk              ; its old key out (KEYMAP 0), SLOTKEY FFFFh: no key finds the copy
        push hl
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld a,h
        cp 0FFh
        jr z,dgg1
        ld bc,KEYMAP
        add hl,bc
        ld (hl),0
dgg1:   pop hl
        ld (hl),0FFh
        inc hl
        ld (hl),0FFh
        ld hl,(G_E)             ; the directory: the slot and the tag
        ld (hl),e
        inc l
        ld bc,(G_K)
        ld (hl),c
        inc l
        ld (hl),b
        ld h,b
        ld l,c
        dec hl
        push de
        call r0_stkey           ; (tmpw) = the key's cell id x 4 + flips
        pop de
        ld a,(G_B)
        cp 6
        ld a,GT1/256
        jr z,dgg2
        ld a,GT3/256
dgg2:   ld (rmph),a
        ld a,e                  ; DE = the slot's place (cell_up's cu_cpu): 30000h + (slot mod 16) x 8 + (slot / 16) x 2048
        push af
        and 0F0h
        rrca
        ld d,a
        pop af
        push af
        and 0Fh
        add a,a
        add a,a
        add a,a
        ld e,a
        ld a,3
        ld (dsth),a
        call r0_csend
        xor a
        ld (rmph),a
        pop af                  ; the copy's slot, NC
        or a
        ret
dg_sk:  add a,a                 ; A = a slot: HL = SLOTKEY + 2 x slot (slot_of's so_got)
        ld l,a
        ld a,0
        adc a,SLOTKEY/256
        ld h,a
        ret
dg_build:                       ; GT1 and GT3: a byte's two pens to their greens (GMAP1, GMAP3)
        ld de,GMAP1
        ld h,GT1/256
        call dgb
        ld de,GMAP3
        ld h,GT3/256
        call dgb
        ld a,1
        ld (G_OK),a
        ret
dgb:    ld l,0
dgb1:   ld a,l
        and 0Fh
        add a,e
        ld c,a
        ld b,d
        ld a,(bc)
        ld (G_T),a
        ld a,l
        rrca
        rrca
        rrca
        rrca
        and 0Fh
        add a,e
        ld c,a
        ld a,(bc)
        add a,a
        add a,a
        add a,a
        add a,a
        ld c,a
        ld a,(G_T)
        or c
        ld (hl),a
        inc l
        jr nz,dgb1
        ret

; (m2i) the picture's end on map 2 (page 0's sat_close2 through d3_m2k3+9, past ovf_run; then sat_close):
; - the crowd's second run, XS_BB's six slots (m2h: cur_slot 17-22, page 0 0004h-00F9h), and the hostages' blocks H_BLK
;   and H2_BLK while h_rec and h_rec2 are FFh (m2h's D4, D5: h_on stays 0 on map 2), through page 0's os_run (M2OS);
; - list 4 in front of layer A: the explosions $0E m2_om8 queued (L4Q), then msx/boom.asm's (the crates', drums' and
;   bars' explosion, one at a time before the van: its bytes are the van's VQ_* once ED_PH is set) at its world y;
; - the play's other sprites behind layer A: bit 5 of byte 3 from the HUD's entries to list 4's (m2e's sat_close2).
d3_scl2:
        ld ix,XS_BB
        ld b,XS_N1-XS_NA
        call M2OS
        ld a,(h_rec)
        ld ix,H_BLK
        call ds_h
        ld a,(h_rec2)
        ld ix,H2_BLK
        call ds_h
        call ds_tk              ; (m2i2) the taker behind his hostage, weapon 2's shot (moved to the HUD's end)
        call ds_w2
        call vv_spr             ; (m2j3) the van's riders and parts, list 3 (msx/v9k/v9van.asm)
ds_vvs:                         ; (m2j3) (vv_spr's return: tools/v9k/m2j3/m2j3_lab.tcl's profile)
        ld a,(nsat)
        push af                 ; list 4's first entry
        ld hl,L4_N
        ld b,(hl)
        ld (hl),80h             ; m2_om8 draws them now
        ld hl,L4Q
        inc b
        jr dsl2
dsl1:   push bc
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push hl
        push de
        pop ix
        call M2OS+3
        pop hl
        pop bc
dsl2:   djnz dsl1
        xor a
        ld (L4_N),a
        call ds_boom
        call ds_help            ; (m2i2) the HELP bubble
        pop af
        ld d,a                  ; D, E: list 4's first entry and the one past its last
        ld a,(nsat)
        ld e,a
        push de                 ; (m2tf) the bars, the solids with their ITEM marker and the flying drum: list 1, after
        call ds_sol             ; list 4 (behind every character, and a break's explosion over its solid, as MAME's
        pop de                  ; draw_04 lists), past E: behind layer A (dsl4)
        call vv_front           ; (m2j2) C = the first entry that may go behind layer A (msx/v9k/v9van.asm)
        ld a,(nsat)
        sub c
        ret z
        ret c
        ld b,a
        ld l,c
        ld h,0
        add hl,hl
        add hl,hl
        push de
        ld de,SATBUF+3
        add hl,de
        pop de
dsl3:   ld a,c
        cp d
        jr c,dsl4               ; before list 4's: behind layer A
        cp e
        jr c,dsl5               ; list 4's: in front
dsl4:   set 5,(hl)
dsl5:   inc hl
        inc hl
        inc hl
        inc hl
        inc c
        djnz dsl3
        jp vv_part              ; (m2j3) the van's arena: the lists' depth (msx/v9k/v9van.asm)
ds_h:   inc a                   ; A = h_rec or h_rec2: FFh, the block's hostage runs
        ret nz
        ld b,1
        jp M2OS
ds_boom:                        ; msx/boom.asm's explosion (obj_boom's tests; map 2's ENTAB leaves obj_boom's records
        ld a,(ED_PH)            ; V9_EXPL_BASE + 6n empty, so obj_boom draws nothing here): its record M2_EXPL + (f - 1) x 6,
        or a                    ; at the box's x less V9_BM_DX and its y: the box's line less V9_BM_DY, its high byte the
        ret nz                  ; window's (the place 48 lines above the window's first line to 208 below it)
        ld a,(VBM_ON)
        cp 2
        ret nz
        ld a,(VBM_F)
        dec a
        cp 6
        ret nc
        push af
        ld hl,(camyw)
        ld de,-48
        add hl,de
        ld a,(VBM_YB)
        sub V9_BM_DY & 0FFh
        sub l
        ld e,a
        ld d,0
        add hl,de
        ex de,hl
        ld hl,(VBM_X)
        ld bc,WORLD_X0-V9_BM_DX
        add hl,bc
        call r0_anchor
        pop af
        ld l,a
        ld h,0
        ld e,l
        ld d,h
        add hl,hl
        add hl,de
        add hl,hl
        ld de,M2_EXPL
        add hl,de
        jp r0_entrec

; (m2i2, 2026-12-13) map 2's other objects at the picture's end (d3_scl2, past the crowd's runs and the hostages), the
; logic's state read only (but tk_fl, the taker's picture latch):
; - ds_tk: the taker ($03) in a street slot. The logic hides him (msx/far6.asm tk_first: en_hid 1; the MSX2 edition draws
;   him by the VDP, msx/bikevdp.asm tk_frame), so os_one draws him here with en_hid 0 for the call, after his hostage's
;   blocks (behind her: the arcade's list 1 draws her after him). His hit's flash: th_dmg moves en_flash to tk_fl; the
;   arcade draws $03 in palette 15 in the hit's tick and the next (MAME m2n 102-103, 109-110), so the latch is taken
;   and his records are the green ones while cr_tk is within those 2 ticks (G_TKT, G_TKF)
ds_tk:  ld ix,sl_blk
        call dtk_one
        ld ix,sl_blk+SL_LEN
dtk_one:
        ld a,(ix+0)
        or a
        ret z
        ld a,(ix+en_type-en_on)
        cp 003h
        ret nz
        ld hl,tk_fl
        ld a,(hl)
        or a
        jr z,dtk1
        ld (hl),0
        ld a,(cr_tk)
        add a,2
        ld (G_TKT),a
        ld a,1
        ld (G_TKF),a
dtk1:   ld a,(G_TKF)
        or a
        jr z,dtk3
        ld a,(cr_tk)
        ld b,a
        ld a,(G_TKT)
        sub b
        dec a
        cp 2
        ld a,1
        jr c,dtk3
        xor a
        ld (G_TKF),a
dtk3:   ld c,(ix+en_flash-en_on)
        ld b,(ix+en_hid-en_on)
        push bc
        ld (ix+en_flash-en_on),a
        ld (ix+en_hid-en_on),0
        call M2OS+3
        pop bc
        ld (ix+en_flash-en_on),c
        ld (ix+en_hid-en_on),b
        ret

; - ds_sol: the solids (msx/solids.asm: maps 2-7's crates, drums, pickups and bars; their count cr_jk+1, object c at
;   PAL_RAM+SDR_OBJ + 16 c, its state at H_BLK+SDO_ST + c), as sd_show draws them: state 0 or SO_HID, none; a pickup
;   blinking (SDO_PT's bit 15) not on cr_tk's bit-2 turns. The arcade's solids list (solid_draw $19FAE: behind every
;   character), each crate's ITEM marker in front of it (sd_mark's rule: SDO_MK bit 7 on, bit 6 its pickup's, its step
;   k in bits 0-2; none on cr_tk's bit-3 turns, the arcade's $FF800A bit 3, nor on its pickup's blink's off turns, nor
;   once its object is gone); a bar ($11, list 1: before the solids) in its frame; then the flying drum (PAL_RAM+SDR_DF)
ds_sol: ld hl,dso_bar           ; the bars first (list 1), then the solids list's
        call dso_all
        ld hl,dso_one
        call dso_all
ds_df:  ld ix,PAL_RAM+SDR_DF    ; the flying drum ($E right, $F left: DFL_F)
        ld a,(ix+DFL_ON)
        or a
        ret z
        ld l,(ix+DFL_X)
        ld h,(ix+DFL_X+1)
        ld e,(ix+DFL_Y)
        ld d,(ix+DFL_Y+1)
        call ds_vis
        ret c
        ld a,(ix+DFL_F)
        and 1
        add a,00Eh
        ld c,0FEh               ; (m2j4) not a solid's index: never in the flash (dso_ent)
        ld hl,nsat              ; (m2s16) its first entry
        ld b,(hl)
        push bc
        call dso_rec
        pop bc
        ld a,b
        ld c,S16_DF
        jr ds16

dso_all:                        ; HL = dso_bar or dso_one: called for each object (IX -> it, C its index)
        ld a,(cr_jk+1)
        or a
        ret z
        ld b,a
        ld c,0
        ld ix,PAL_RAM+SDR_OBJ
dso1:   push hl
        push bc
        ld a,(nsat)             ; (m2s16) its first entry
        push af
        call dso_jhl
        pop af
        pop bc
        push bc
        call ds16
        pop bc
        pop hl
        ld de,SO_LEN
        add ix,de
        inc c
        djnz dso1
        ret
dso_jhl:
        jp (hl)
ds16:   ld e,a                  ; (m2s16) A = a solid's first entry, C = its index: the props rule (c) on it, whole, with
        ld hl,S16_SOL           ; its hysteresis (msx/v9k/v9gate.asm s16_sol, FAR24; IX kept)
        ld a,FAR24_BANK
        jp fx_far
        if S16_HOLD != HY_HOLD
        error "msx/v9k/v9draw.asm: S16_HOLD (msx/v9k/v9ram.inc) is not map 1's props' HY_HOLD"
        endif

dso_bar:                        ; IX -> a bar, C its index: $11 in its frame (its state 1-6)
        ld a,(ix+SO_KIND)
        cp 2
        ret nz
        call dso_st
        ret z
        ld a,(ix+SO_HID)
        or a
        ret nz
        push bc
        call dso_xy
        pop bc
        ret c
        call dso_st
        dec a
        ld l,a
        ld h,0
        ld e,l
        ld d,h
        add hl,hl
        add hl,de
        add hl,hl               ; (f - 1) x 6: kind 0, facing 0
        ld de,M2_T11
        add hl,de
        jp dso_ent              ; (m2j4) green in its hit's flash

dso_one:                        ; IX -> a crate, a drum or a pickup, C its index: its marker, then itself
        ld a,(ix+SO_KIND)
        cp 2
        ret nc
        or a
        jr nz,dso2
        push bc
        call dso_mk
        pop bc
dso2:   call dso_st
        ret z
        ld a,(ix+SO_HID)
        or a
        ret nz
        ld a,(ix+SO_KIND)
        or a
        jr z,dso3
        call dso_blk
        ret nz
dso3:   push bc                 ; (m2j4) C, its index, for dso_ent
        call dso_xy
        pop bc
        ret c
        ld a,(ix+SO_TYPE)
        and 15
dso_rec:                        ; A = a solid type, C its index: its record at the anchor
        ld l,a
        ld h,0
        ld de,M2_SOL
        add hl,de
dso_ent:                        ; (m2j4) HL = a solid's record, C = its index: the record, green while it is the solid in
        ld a,(m3_flt)           ; its hit flash (msx/far6.asm m3_brk, m3_bfl: m3_fli its index + 1, m3_flt the pictures
        or a                    ; left, 1 on a crate's break tick, 2 on a bar's hit): the arcade's palette 15 (solid_draw
        jp z,r0_entrec          ; $19FAE's $F000 word while +$11), as G_ON's copies make it (page 0's put_s2, d3_green:
        ld a,(m3_fli)           ; bank 1's and 3's pens to bank 2's greens; m2i's hit flash, the van's crew in vv_spr)
        dec a
        cp c
        jp nz,r0_entrec
        ld a,1
        ld (G_ON),a
        call r0_entrec
        xor a
        ld (G_ON),a
        ret

dso_st: ld hl,H_BLK+SDO_ST      ; C = an object: A = its state (Z: none)
        ld b,0
        add hl,bc
        ld a,(hl)
        or a
        ret

dso_blk:                        ; C = a pickup: NZ on its blink's off turns
        ld hl,H_BLK+SDO_PT+1
        ld b,0
        add hl,bc
        add hl,bc
        bit 7,(hl)
        ret z
        ld a,(cr_tk)
        and 4
        ret

dso_xy: ld l,(ix+SO_X)          ; IX -> an object: its anchor (CY: off the window)
        ld h,(ix+SO_X+1)
        ld e,(ix+SO_Y)
        ld d,(ix+SO_Y+1)
ds_vis:                         ; HL = world x, DE = world y: the anchor, CY when the object is off the window by more
        call r0_anchor          ; than its pictures reach (x - camxw in [-64, 320), y - camyw in [-48, 304))
        ld hl,(ax16)
        ld de,64
        add hl,de
        ld a,h
        or a
        jr z,dsv1
        dec a
        scf
        ret nz
        ld a,l
        cp 128
        ccf
        ret c
dsv1:   ld hl,(ay16)
        ld de,48
        add hl,de
        ld a,h
        or a
        ret z
        dec a
        scf
        ret nz
        ld a,l
        cp 96
        ccf
        ret

dso_mk:                         ; IX -> a crate (C its index): its ITEM marker, over it or over its pickup (IX kept)
        ld a,(ix+SO_NEXT)
        cp 0FFh
        ret z
        ld d,a                  ; D = its pickup
        ld hl,H_BLK+SDO_MK
        ld b,0
        add hl,bc
        ld a,(hl)
        bit 7,a
        ret z
        ld e,a                  ; E = the marker's byte
        ld a,(cr_tk)
        and 8
        ret nz
        push ix
        call dso_st
        jr z,dmk2
        bit 6,e                 ; over the crate
        jr z,dmk3
dmk9:   pop ix
        ret
dmk2:   bit 6,e                 ; the crate gone: over its pickup while it is there and shown
        jr z,dmk9
        ld c,d
        call dso_st
        jr z,dmk9
        call dso_blk
        jr nz,dmk9
        ld l,c                  ; IX -> the pickup
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld bc,PAL_RAM+SDR_OBJ
        add hl,bc
        push hl
        pop ix
dmk3:   push de
        call dso_xy
        pop de
        pop ix
        ret c
        ld a,e
        and 7
        ld l,a
        ld h,0
        ld de,M2_MARK
        add hl,de
        jp r0_entrec

; - ds_w2: weapon 2's shot (codes 8-15: 8 + his aim, msx/solids.asm x_sd_w2new; one at most), which page 0's obj_shots
;   leaves out: its record by direction (2 x the aim: weapon 2's shot_frames $1583E[2], as weapon 1's 16 + direction),
;   off the window by more than a cell none (obj_shots' rule); its entries then moved to the HUD's end, where obj_shots
;   puts weapon 0's and 1's (the arcade's order: his shots in front of RoboCop and every character)
ds_w2:  ld a,(nsat)
        ld (G_W2B),a            ; (the first entry's number, kept while the shots are drawn)
        ld ix,shots
        ld b,NSHOTS
dw1:    push bc
        ld a,(ix+0)
        and 0F8h
        cp 8
        jr nz,dw2
        ld l,(ix+2)
        ld h,(ix+3)
        ld e,(ix+5)
        ld d,(ix+6)
        call r0_anchor
        ld hl,(ay16)
        ld de,16
        add hl,de
        ld a,h
        or a
        jr nz,dw2
        ld hl,(ax16)
        add hl,de
        ld a,h
        or a
        jr z,dw3
        dec a
        jr nz,dw2
        ld a,l
        cp 32
        jr nc,dw2
dw3:    ld a,(ix+0)
        and 7
        add a,a
        ld l,a
        ld h,0
        ld de,M2_W2
        add hl,de
        push ix
        call r0_entrec
        pop ix
dw2:    ld de,SHOT_LEN
        add ix,de
        pop bc
        djnz dw1
        ld a,(G_W2B)            ; their entries [n0, nsat): k of them, at most 3, to the HUD's end (the others up)
        ld c,a
        ld a,(nsat)
        sub c
        ret z
        ret c
        cp 4
        ret nc
        ld b,a                  ; B = k
        ld a,(hud_n)
        cp c
        ret nc                  ; (nothing between the HUD and them)
        push bc
        ld l,c                  ; their 4k bytes into G_W2B
        ld h,0
        add hl,hl
        add hl,hl
        ld de,SATBUF
        add hl,de
        ld a,b
        add a,a
        add a,a
        ld c,a
        ld b,0
        push bc
        ld de,G_W2B
        ldir
        pop bc                  ; BC = 4k
        pop de                  ; D = k, E = n0
        push bc
        ld a,(hud_n)
        ld b,a
        ld a,e
        sub b                   ; the entries between: n0 - hud_n
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        push hl                 ; their bytes
        ld l,e
        ld h,0
        add hl,hl
        add hl,hl
        ld de,SATBUF-1
        add hl,de               ; HL = their last byte (SATBUF + 4 n0 - 1)
        pop bc
        pop de                  ; DE = 4k
        push de
        push hl
        add hl,de
        ex de,hl                ; DE = the last byte's new place
        pop hl
        lddr
        pop bc                  ; 4k
        ld a,(hud_n)
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        ld de,SATBUF
        add hl,de
        ex de,hl
        ld hl,G_W2B
        ldir
        ret

; - ds_help: the HELP bubble (draw_04 $854A: hostage_bubble at her x, y, in list 4: in front of every sprite) while her
;   block runs and its en_land says it shows (the logic's +$38, +$43 < 14 and alive: msx/far6.asm)
ds_help:
        ld a,(h_rec)
        ld ix,H_BLK
        call dhp1
        ld a,(h_rec2)
        ld ix,H2_BLK
dhp1:   inc a
        ret nz
        ld a,(ix+0)
        or a
        ret z
        ld a,(ix+en_type-en_on)
        cp 004h
        ret nz
        ld a,(ix+en_land-en_on)
        or a
        ret z
        ld l,(ix+en_x-en_on)
        ld h,(ix+en_x-en_on+1)
        ld e,(ix+en_y-en_on)
        ld d,(ix+en_y-en_on+1)
        call ds_vis
        ret c
        ld hl,M2_HELP
        jp r0_entrec

; (m2i3, 2026-12-13) a top block's cell on map 2 (wadr2's top path through m3_cell; DE = its slot's place, E bit 3 the
; part; CELLBUF as hud_cells built it, before its upload). Weapon 2's icon: block M3_WPBLK holds wpi_n's blanks while
; wp_cur is 2 (map 1's glyphs lack the icon, round 1 never gives weapon 2), so its part-0 cell is the icon's
; (tools/v9k/m2i3/m2i3_hud.py: $306E $306C / $306F $306D in bank 2's pens) with its bit in hmask (HUDM: the cell's
; sprite). (m2k's hc_rm, moved here from page 0) a part-1 cell's pens 14-15 to 2-3: both cells show in bank 2 (put_raw2).
; (m2k5, 2026-12-13) both parts' cells remapped through M5_T0 (a pen to its entry, by nibble): part 0's pens 7, 8 and 12
; to bank 2's 1, 2 and 3, off the hit flash's greens (2:7, 2:8, 2:12: every character's flash, d3_green's copies and
; RoboCop's), the others kept; part 1's 14 and 15 to bank 1's 4 and 8 (the MT's HUDPB 1: put_raw2, m4_hud), the hostage's
; only entries (tools/v9k/m2k5/m2k5_pens.py). The blank writes those colours and MID puts the entries back from line 33
; (tools/v9k/m2d/mkv9map2.py), as map 1's top group is kept off its flash's bank. The icon's cell (bank 2's pens of the
; old map, m2i3w.inc) goes through part 0's map too. DE kept (wadr's slot).
        include "m2i3w.inc"     ; M3_WPBLK, M3_WPMSK, m3_wpi (128 B)
M5_T0:  db 0,1,0,3,4,5,6,1,2,9,10,11,3,13,14,15  ; part 0: pen -> entry (pens 1-3 never in part 0: 2 is part 1's 0)
        db 4,8                  ; M5_T0 + 2 is part 1's: pen 0 -> 0 (M5_T0[2]), 14 -> 4, 15 -> 8 (part 1: pens 0, 14, 15)
        if (M5_T0 & 255) > 238
        error "msx/v9k/v9draw.asm: M5_T0 across a page"
        endif
m3_top:
        bit 3,e
        ld c,(M5_T0+2)&255      ; part 1's map
        jr nz,mt_rm
        ld a,(blk_k)
        cp M3_WPBLK
        jr nz,mt_p0
        ld a,(wp_cur)
        cp 2
        jr nz,mt_p0
mt_wp:  push de
        ld hl,m3_wpi
        ld de,CELLBUF
        ld bc,128
        ldir
        pop de
        ld hl,hmask
        ld a,(hl)
        or M3_WPMSK
        ld (hl),a
mt_p0:  ld c,M5_T0&255          ; part 0's map
mt_rm:  push de
        ld d,M5_T0/256
        ld hl,CELLBUF
        ld b,128
mt_r1:  ld a,(hl)               ; a pixel pair: two clear pixels stay (M5_T0[0] and [2] are 0)
        or a
        jr z,mt_r2
        xor a                   ; RRD's three turns with A's high nibble 0: (HL) = high:low
        rrd                     ; A = the low pixel, (HL) = 0:high
        add a,c
        ld e,a
        ld a,(de)               ; its entry
        rrd                     ; A = the high pixel, (HL) = entry:0
        add a,c
        ld e,a
        ld a,(de)               ; its entry
        rrd                     ; (HL) = both entries, A = 0
mt_r2:  inc hl
        djnz mt_r1
        pop de
        ret

; (m2i3, 2026-12-13) the police car $19 on map 2 (obj_19 $9004, at (295, 479), facing right, while the window shows it:
; map 1's obj_car rule, camxw < 295 + V9_CAR_X1, as the arcade frees it once it is behind the camera): its record
; V9_CAR_BASE + the light's phase (an_phase's: map 1's car_lnx rule, 4 ticks a phase) as bit-5 sprites behind every
; other entry (the arcade's list 1; D2's L5: sprites sharing bank 3), its 6 swapped entries from map 1's car band
; (car_nx: the MID interrupt's V9_BL_CAR line, map 2's SW_CAR run; the blank puts bank 3 back). That band's blank
; also writes map 1's light names (car_vbl: 2 x 2 in layer A at V9_CAR_NA0, 2 x 2 in layer B at V9_CAR_NBL0): each
; place gets an override with map 2's own name there (its ring column's, from V9P2 as cq_layer reads it), so the same
; blank's ovr_write puts it back after car_vbl.
d3_scl3:
        call d3_scl2
        if (LAB == 62) | (LAB == 63) | (LAB == 64) ; (m2j's item 1, m2j2's item 1: lab builds only, msx/v9k/v9van.asm)
        call ds_car
        jp vv_pic
        endif
ds_car: ld hl,(camxw)
        ld de,295+V9_CAR_X1
        or a
        sbc hl,de
        ret nc
        ld hl,295
        ld de,479
        call ds_vis
        ret c
        ld a,(nsat)
        push af
        ld a,(an_phase)
        and 3
        ld l,a
        ld h,0
        ld de,V9_CAR_BASE
        add hl,de
        call r0_entrec
        pop bc                  ; B: the car's first entry
        ld a,(nsat)
        sub b
        ret z
        ret c
        ld l,b
        ld b,a
        ld h,0
        add hl,hl
        add hl,hl
        ld de,SATBUF+3
        add hl,de
        ld de,4
kc1:    set 5,(hl)              ; behind layer A
        add hl,de
        djnz kc1
        ld a,1
        ld (car_nx),a
        ld ix,kc_tab
        ld b,8
kc2:    push bc
        call kc_ovr
        ld de,5
        add ix,de
        pop bc
        djnz kc2
        ret
kc_ovr:                         ; IX -> kc_tab's place: [its address, NT column, row x 2, layer (0 A, 1 B)]
        ld a,(ix+4)
        or a
        ld hl,RING_F
        ld de,MV_AT+MTV_mp_fcn  ; the layer's columns: C (their number), B (the first), then its first bank
        jr z,kco1
        ld hl,RING_B
        ld de,MV_AT+MTV_mp_bcn
kco1:   ld c,(ix+2)
        ld b,0
        add hl,bc
        ld a,(hl)               ; the world column its ring holds there (FFh: none)
        ex de,hl
        ld c,(hl)
        inc hl
        sub (hl)
        ret c
        cp c
        ret nc
        inc hl
        ld c,a
        ld a,(v9_pbank)         ; the layer's first bank: the patterns' + the MT's (a site of kind 2: v9mt.py)
        add a,(hl)
        ld b,a
        ld l,c
        ld h,0
        ld a,(ix+4)
        or a
        jr z,kco2
        ld a,(MV_AT+MTV_mp_bci) ; layer B's stream index: past A's (cq_layer's V9_BC_I0)
        ld e,a
        ld d,0
        add hl,de
kco2:   ld a,l                  ; HL = the stream's column: bank B + it / 64, at 8000h + (it mod 64) x 128 + row x 2
        rlca                    ; (map 2's COLS_PB 64, NROWS 64, COFF 0: tools/v9k/m2d/v9mt.py)
        rlca
        and 3
        ld c,a
        ld a,h
        add a,a
        add a,a
        or c
        add a,b
        call map8
        ld a,l
        and 63
        srl a
        ld h,a
        ld a,0
        rra
        or (ix+3)
        ld l,a
        ld a,h
        add a,80h
        ld h,a
        ld e,(hl)
        inc hl
        ld d,(hl)               ; DE = map 2's name at that place
        ld a,(ovn_new)
        cp OV_MAX
        jr nc,kc_full
        ld b,a
        ld hl,(ovl_new)
        or a
        jr z,kc_add
kc3:    ld a,(hl)               ; a canvas record there already: it puts the place right
        cp (ix+0)
        jr nz,kc4
        inc hl
        ld a,(hl)
        dec hl
        cp (ix+1)
        ret z
kc4:    ld a,l
        add a,6
        ld l,a
        jr nc,kc5
        inc h
kc5:    djnz kc3
kc_add: ld hl,(ov_ptr)
        ld a,(ix+0)
        ld (hl),a
        inc hl
        ld a,(ix+1)
        ld (hl),a
        inc hl
        ld (hl),e
        inc hl
        ld (hl),d
        inc hl
        ld (hl),e
        inc hl
        ld (hl),d
        inc hl
        ld (ov_ptr),hl
        ld hl,ovn_new
        inc (hl)
        ret
kc_full:
        ld hl,(v9_miss)
        inc hl
        ld (v9_miss),hl
        ret
kc_tab: dw V9_CAR_NA0
        db ((V9_CAR_NA0-0C000h)&127)/2,((V9_CAR_NA0-0C000h)/128)*2,0
        dw V9_CAR_NA0+2
        db ((V9_CAR_NA0+2-0C000h)&127)/2,((V9_CAR_NA0-0C000h)/128)*2,0
        dw V9_CAR_NA0+128
        db ((V9_CAR_NA0+128-0C000h)&127)/2,((V9_CAR_NA0+128-0C000h)/128)*2,0
        dw V9_CAR_NA0+130
        db ((V9_CAR_NA0+130-0C000h)&127)/2,((V9_CAR_NA0+128-0C000h)/128)*2,0
        dw V9_CAR_NBL0
        db ((V9_CAR_NBL0-0E000h)&127)/2,((V9_CAR_NBL0-0E000h)/128)*2,1
        dw V9_CAR_NBL0+2
        db ((V9_CAR_NBL0+2-0E000h)&127)/2,((V9_CAR_NBL0-0E000h)/128)*2,1
        dw V9_CAR_NBL0+128
        db ((V9_CAR_NBL0+128-0E000h)&127)/2,((V9_CAR_NBL0+128-0E000h)/128)*2,1
        dw V9_CAR_NBL0+130
        db ((V9_CAR_NBL0+130-0E000h)&127)/2,((V9_CAR_NBL0+128-0E000h)/128)*2,1
        if (V9_CAR_NA1 != V9_CAR_NA0+128) | (V9_CAR_NBL1 != V9_CAR_NBL0+128) | (V9_CAR_NA0 < 0C000h) | (V9_CAR_NA0+130 > 0DFFFh) | (V9_CAR_NBL0 < 0E000h) | (V9_CAR_NBL0+130 > 0FFFFh)
        error "msx/v9k/v9draw.asm: kc_tab takes car_vbl's places as 2 rows of 2 in map 2's name tables (7C000h, 7E000h)"
        endif
        if ((V9_CAR_NA0 & 127) > 124) | ((V9_CAR_NBL0 & 127) > 124)
        error "msx/v9k/v9draw.asm: kc_tab takes car_vbl's 2 names of a row in one name row"
        endif
        include "v9van.asm"     ; (m2j's item 1) the lab's canvas; (m2j2's item 1) the strip's pace; (m2j2) Way A's van
m2i_end:
        if (GT1 & 255) | (GT3 & 255) | ($ > FAR_AT+2000h) | (L4Q+2*L4_MAX > GDIR) | ((L4Q & 255) > 256-2*L4_MAX)
        error "msx/v9k/v9draw.asm: GT1/GT3 off a page, FAR33 past 8 KB, or L4Q past GDIR or across a page"
        endif
