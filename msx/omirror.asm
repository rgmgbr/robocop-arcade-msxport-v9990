; msx/omirror.asm (FIX49, included by msx/far18.asm; build/archive/m2/tb/ed1.md): map 1's ED-209 and the gunmen up
; high in the arcade's order. The arcade draws ED-209 ($2C) and the window gunmen ($02) in one list (+$28 = 1), the
; later object slot on top; each object takes the lowest of the 30 free at its creation (obj_new $5C00, obj_free
; $896E). The port keeps a mirror of those slots for its own objects: each logic slot's (om_vs, at en_spawn) and
; ED-209's (om_ved, at its arrival); an object's slot is the lowest that no live one holds (a replacement gunman's
; creation keeps the dying one's, as obj_02_again $6A02 does). Exact to the rule, not to an arcade state: the port's
; objects are not all the arcade's (the thug cap, the shots, the $0E objects are not mirrored).
; ED-209's picture's job owns the lines of its box: steps 20-23 (msx/ed209.asm ej20) put a met gunman's cache (his
; plain background) into its scratch before its own background is taken (20, before step 3), his frame under its
; body (21, before step 4) when its slot is the later, over it (22, before step 14) when his is, and into its cache
; before the cache goes back onto the page (23, before step 11). The gunman's own copy onto the shown page stops at
; its box's top (om_cut, msx/fojob.asm ff_cp) and asks for its picture again (om_redo; om_tick marks ex_dfl bit 7
; once its job is idle, so that ed_want draws it again).

OM_TOP:    equ 123             ; ED-209's box's top page line, its scratch's x and line (msx/ed209.asm ED_TOP, ED_SX,
OM_SX:     equ 108             ;   ED_CY: checked there)
OM_CY:     equ 512
; ED-209's state read here (msx/ed209.asm, EDO = tc_slot): ex_dfl +25, ex_cx +27, ex_cw +29, ex_ux +30, ex_uw +32,
; ex_nbw +42 (checked there)

; --- an enemy's spawn (msx/cold_far.asm x_en_spawn, through fx_far): C = the record as queued (bit 7: a replacement)
x_omsp:
        ld a,(st_map)
        dec a
        ret nz
        ld a,c
        rlca
        sbc a,a
        ld e,a                  ; E = FFh: a replacement (the slot's dying gunman holds his)
        ld a,(cur_slot)
        cp 7                    ; (K2a) a crowd slot: none (om_vs holds 7)
        ret nc
        ld b,a
        call om_take
        ld hl,om_vs
        ld e,b
        ld d,0
        add hl,de
        ld (hl),a
        ret

om_take:                        ; B = the slot spawned (FFh: ED-209), E = FFh when its own counts: A = the lowest
        ld c,0                  ; virtual slot no live object holds
omt1:
        ld a,(ED_PH)
        or a
        jr z,omt2
        ld a,(om_ved)
        cp c
        jr z,omt5
omt2:
        ld d,0
omt3:
        ld a,d
        cp b
        jr nz,omt3a
        ld a,e
        or a
        jr z,omt4               ; (a fresh spawn: its slot's last holder is gone)
        jr omt3b
omt3a:
        call sl_ptr_a           ; (A, HL spent)
        ld a,(hl)               ; en_on
        or a
        jr z,omt4
omt3b:
        ld hl,om_vs
        ld a,l
        add a,d
        ld l,a
        ld a,(hl)
        cp c
        jr z,omt5
omt4:
        inc d
        ld a,d
        cp 7
        jr c,omt3
        ld a,c
        ret
omt5:
        inc c
        jr omt1

; --- every tick (msx/far16.asm x_edt16, through fx_far): map 1's ED-209's slot at its arrival; a cut gunman's redraw
x_omtk:
        ld a,(st_map)
        dec a
        ret nz
        ld a,(ED_PH)
        or a
        jr nz,omk1
        dec a                   ; (before it comes: none held, nothing pending)
        ld (om_ved),a
        xor a
        ld (om_redo),a
        ld (om_cut2),a
        ld (om_st),a
        ret
omk1:
        ld a,(om_ved)
        inc a
        jr nz,omk2
        ld e,a
        ld b,0FFh
        call om_take
        ld (om_ved),a
omk2:
        ld a,(ex_job)
        or a
        ret nz
        ld (om_st),a            ; (no job: none of its gunmen done)
        ld a,(om_redo)
        or a
        ret z
        xor a
        ld (om_redo),a
        ld hl,tc_slot+25            ; (a flash drawn that is not its own: ed_want draws its picture again; ej9 clears it)
        set 7,(hl)
        ret

; --- ED-209's job's steps 20-23 (msx/ed209.asm ej20, the VDP idle): a met gunman's command a call (NZ), else the
; step after (Z, nothing issued)
x_omst:
        ld a,(st_map)           ; (map 1 only: the step after)
        dec a
        jp nz,oms_nx
        ld b,0                  ; B = a field slot
oms1:
        ld a,b
        ld (om_j),a
        call fo_bit             ; (A = its bit; the slot kept in om_j)
        ld hl,om_st
        and (hl)
        jr nz,oms8              ; done
        ld a,(ex_job)
        cp 20
        jr nz,oms3
        ld a,(tc_slot+42)           ; 20: his cache's lines in the box, when he has one (no box in view: the step 14
        or a                    ; path, its old background kept)
        jr z,oms8
        ld hl,fo_cap
        call om_byte
        or a
        jr z,oms8
        call om_bg
        jr oms7
oms3:
        ld hl,fo_pic
        call om_byte
        and 7
        jr z,oms8
        ld a,(ex_job)
        cp 23
        jr z,oms6               ; 23: every gunman (it is going)
        ld a,(om_j)
        add a,2
        ld e,a
        ld d,0
        ld hl,om_vs
        add hl,de
        ld a,(om_ved)
        cp (hl)                 ; carry: ED-209's slot the earlier (he is in front)
        ld a,(ex_job)
        jr c,oms5
        cp 21                   ; 21: those behind it
        jr z,oms6
        jr oms8
oms5:
        cp 22                   ; 22: those in front of it
        jr nz,oms8
oms6:
        call om_fr
oms7:
        jr z,oms8               ; (nothing of him in it)
        ld a,(om_j)
        call fo_bit
        ld hl,om_st
        or (hl)
        ld (hl),a
        ld hl,om_cb
        call om_go
        or 1
        ret
oms8:
        ld a,(om_j)
        inc a
        ld b,a
        cp FO_N
        jr c,oms1
        xor a                   ; (all done: the step after)
        ld (om_st),a
oms_nx:
        ld a,(ex_job)
        ld hl,om_next-20
        add a,l
        ld l,a
        jr nc,oms9
        inc h
oms9:
        ld a,(hl)
        ld (ex_job),a
        xor a
        ret
om_next: db 3, 4, 14, 11

om_go:                          ; HL -> a command, its CMD set: issued (the VDP idle)
        push hl
omg1:
        call vdp_busy
        rrca
        jr c,omg1
        pop hl
        jp vdp_cmd_go

om_byte:                        ; HL -> a 5-byte array: A = om_j's (DE spent)
        ld a,(om_j)
        ld e,a
        ld d,0
        add hl,de
        ld a,(hl)
        ret

om_rect:                        ; om_j's rectangle: HL = its map x, C = its page line
        ld a,(om_j)
        add a,a
        ld e,a
        ld d,0
        ld hl,fo_mx
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld de,WORLD_X0          ; (its map x: the world's)
        add hl,de
        push hl
        ld hl,fo_py
        call om_byte
        ld c,a
        pop hl
        ret

om_xclip:                       ; HL = a box's map x, C = its width: A = the columns it shares with the job's [ux, ux +
        ld de,(tc_slot+30)           ; uw) (0: none), E = the first one's in the box, D = in [ux, ux + uw)
        or a
        sbc hl,de
        jr c,omx1
        ld a,h
        or a
        jr nz,omx0
        ld d,l
        ld e,0
        ld a,(tc_slot+32)
        sub l
        jr c,omx0
        cp c
        ret c
        ld a,c
        ret
omx1:
        ld a,h
        inc a
        jr nz,omx0
        sub l                   ; (A 0) the columns before ux
        jr z,omx0
        ld e,a
        ld d,0
        ld a,c
        sub e
        jr c,omx0
        ld c,a
        ld a,(tc_slot+32)
        cp c
        ret c
        ld a,c
        ret
omx0:
        xor a
        ret

om_dst:                         ; D = the column in [ux, ux + uw), A = the line in the box: om_cb's DX, DY (the scratch;
        ld l,a                  ; step 23: the cache, x 0)
        ld h,0
        ld bc,OM_CY
        add hl,bc
        ld (om_cb+6),hl
        ld a,(ex_job)
        cp 23
        ld a,d
        jr z,omd1
        add a,OM_SX
omd1:
        ld (om_cb+4),a
        xor a
        ld (om_cb+5),a
        ld (om_cb+9),a
        ld (om_cb+11),a
        ld (om_cb+12),a
        ld (om_cb+13),a
        ret

om_bg:                          ; step 20: om_j's cache's lines from the box's top over the scratch (HMMM); Z: none
        call om_rect
        push bc
        ld c,FO_W
        call om_xclip
        pop bc
        or a
        ret z
        ld (om_cb+8),a          ; NX
        ld a,c                  ; his lines from max(top, OM_TOP) to his bottom (above its feet)
        ld b,0                  ; B = his first line's offset in the rectangle
        cp OM_TOP
        jr nc,omb1
        ld a,OM_TOP
        sub c
        ld b,a
        ld a,OM_TOP
omb1:
        push af                 ; (the line)
        ld a,FO_H
        sub b
        jr z,omb9
        jr c,omb9
        ld (om_cb+10),a         ; NY
        push bc
        push de
        ld a,(om_j)             ; SX = FO_W j + E
        ld c,a
        xor a
        inc c
omb2:
        dec c
        jr z,omb3
        add a,FO_W
        jr omb2
omb3:
        pop de
        push de
        add a,e
        ld (om_cb),a
        xor a
        ld (om_cb+1),a
        pop de
        pop bc
        ld hl,(fc_y)            ; SY = fc_y + B
        ld a,b
        add a,l
        ld l,a
        jr nc,omb4
        inc h
omb4:
        ld (om_cb+2),hl
        pop af
        sub OM_TOP
        call om_dst
        ld a,0D0h
        ld (om_cb+14),a
        or a
        ret
omb9:
        pop af
        xor a
        ret

om_fr:                          ; steps 21-23: om_j's frame's part in [ux, ux + uw) and the box's lines (LMMM TIMP); Z: none
        ld hl,fo_pic
        call om_byte
        call fo_ent             ; IY -> its fld_tab entry
        ret z
        call om_rect            ; HL = x, C = py
        ld e,(iy+5)
        ld d,0
        add hl,de               ; its frame's x
        push bc
        ld c,(iy+3)
        call om_xclip
        pop bc
        or a
        ret z
        ld (om_cb+8),a          ; NX
        ld a,e                  ; SX = the atlas's x + E
        add a,(iy+0)
        ld (om_cb),a
        xor a
        ld (om_cb+1),a
        push de                 ; (D: DX's column)
        ld hl,fo_dy
        call om_byte
        add a,(iy+6)
        add a,c
        ld b,a                  ; B = the frame's top line (py + dy + its y)
        ld a,c                  ; its lines: from max(top, py, OM_TOP)
        add a,FO_H
        ld c,a                  ; C = the rectangle's end
        ld a,b
        cp OM_TOP
        jr nc,omf1
        ld a,OM_TOP
omf1:
        ld e,a                  ; E = the first line
        ld a,c
        sub FO_H
        cp e
        jr c,omf2
        ld e,a
omf2:
        ld a,e                  ; (E >= C: none)
        cp c
        jr nc,omf9
        sub b                   ; the frame's lines left out above
        jr c,omf9
        ld d,a
        ld a,(iy+4)
        sub d
        jr c,omf9
        jr z,omf9
        ld h,a                  ; H = its lines from E on
        ld a,c
        sub e                   ; the rectangle's
        cp h
        jr c,omf3
        ld a,h
omf3:
        ld (om_cb+10),a         ; NY
        ld a,d
        add a,(iy+1)            ; SY = its y + the lines left out
        ld l,a
        ld a,(iy+2)
        adc a,0
        ld h,a
        push de
        call om_pal8
        pop de
        ld (om_cb+2),hl
        ld a,e
        sub OM_TOP
        pop de
        call om_dst
        ld a,098h               ; (LMMM, TIMP)
        ld (om_cb+14),a
        or a
        ret
omf9:
        pop de
        xor a
        ret

om_pal8:                        ; HL = an atlas line: lower for a palette-8 object (msx/fojob.asm fo_atl)
        if V9K == 0             ; (m2a: a V9958 command's line; FL28 a stub in the V9990 edition)
        ld a,(fld8_b)
        or a
        ret z
        push hl
        ld a,(om_j)
        add a,2
        call sl_ptr_a
        ld de,en_pal-en_on
        add hl,de
        ld a,(hl)
        pop hl
        cp 8
        ret nz
        ld de,FLD8_Y-FIELD_Y0
        add hl,de
        endif
        ret

; --- a gunman's strip's copy (msx/fojob.asm ff_cp, fo_cb set, IX -> the strip): onto the shown page, its lines in
; ED-209's box drawn stay its job's. Z NC: as set; NZ NC: its lines above the box now, its columns outside the box in
; its lines at the next call (om_cut2); carry: nothing of it to copy
om_cut:
        ld a,(fo_side)
        or a
        jp nz,omc_r
        ld a,(st_map)
        dec a
        jp nz,omc_r
        ld a,(ED_PH)
        or a
        jp z,omc_z
        ld a,(tc_slot+29)
        or a
        jp z,omc_z
        ld c,a                  ; C = cw
        ld a,(fo_cb+6)          ; its page line, its lines
        ld b,a
        ld a,(fo_cb+10)
        add a,b
        cp OM_TOP+1
        jp c,omc_z              ; (above the box)
        ld l,(ix+0)             ; its columns against the box's
        ld h,(ix+1)
        ld de,WORLD_X0          ; (its map x: the world's)
        add hl,de
        ld de,(tc_slot+27)
        or a
        sbc hl,de               ; HL = sx - cx
        jr c,omc1
        ld a,h                  ; (sx >= cx)
        or a
        jp nz,omc_z
        ld a,l
        cp c
        jp nc,omc_z             ; (right of the box)
        ld e,0                  ; E = the part outside: none or its right
        ld a,(fo_cb+8)
        add a,l
        sub c                   ; sx + sw - (cx + cw)
        jr c,omc2
        jr z,omc2
        ld d,a                  ; D = its width
        ld a,(fo_cb+8)
        sub d
        ld e,a                  ; E = its offset
        jr omc3
omc1:
        ld a,h                  ; (sx < cx: its left part outside)
        inc a
        jp nz,omc_z
        xor a
        sub l
        jp z,omc_z
        ld d,a
        ld a,(fo_cb+8)
        cp d
        jp c,omc_z
        jr z,omc_z              ; (left of the box)
        ld e,0
        jr omc3
omc2:
        ld d,0                  ; (inside the box)
omc3:
        ld a,1
        ld (om_redo),a
        ld a,OM_TOP             ; K = its lines above the box (0 on)
        sub b
        jr nc,omc4
        xor a
omc4:
        ld c,a
        ld a,(om_cut2)
        or a
        jr z,omc4a
        ld a,d                  ; (the second part: none outside now, nothing)
        or a
        scf
        jp z,omc_n
        jr omc6
omc4a:
        ld a,c
        or a
        jr z,omc5
        ld (fo_cb+10),a         ; (its lines above the box)
        ld a,d
        or a
        ret z                   ; (none outside: Z NC)
        ld a,1
        ld (om_cut2),a
        or a                    ; NZ NC
        ret
omc5:
        ld a,d                  ; (none above)
        or a
        scf
        ret z
omc6:
        xor a
        ld (om_cut2),a
        ld a,e                  ; the part outside: SX, DX + E, NX = D; SY, DY + K, NY - K
        ld hl,fo_cb
        add a,(hl)
        ld (hl),a
        ld a,e
        ld hl,fo_cb+4
        add a,(hl)
        ld (hl),a
        ld a,d
        ld (fo_cb+8),a
        ld hl,(fo_cb+2)
        ld b,0
        add hl,bc
        ld (fo_cb+2),hl
        ld hl,(fo_cb+6)
        add hl,bc
        ld (fo_cb+6),hl
        ld a,(fo_cb+10)
        sub c
        ld (fo_cb+10),a
omc_z:
        xor a
omc_n:
        push af
        xor a
        ld (om_cut2),a
        pop af
        ret
omc_r:                          ; (not map 1's shown page: nothing written)
        xor a
        ret
