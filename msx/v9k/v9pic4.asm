; msx/v9k/v9pic4.asm (jy4, 2026-12-18; included by msx/v9k/v9map4.asm, FAR35): the parts of map 4's picture that run from the
; ROM bank, called by page 0's code (msx/v9k/v9r4.asm m4_f35):
; - r4_sol: the solids (msx/solids.asm's crates, drums and pickups with their ITEM markers, the flying drum), after
;   msx/v9k/v9draw.asm ds_sol, with map 4's records (M4_SOL, M4_MARK; the map has no bars: map 3's are q4_bar's); each by the props rule (c)
;   (msx/v9k/v9gate.asm s16_sol: a solid whose entries put a line over 16 is left out whole, with its hysteresis), from a loss
;   of a whole column of it on (msx/v9k/v9gate4.asm g4_sol);
; - r4_grn: a hit flash's green copy of a cell (v9draw.asm d3_green), for every bank: M4_GMAP0-3 (GT0-GT3);

; (jy8) The V9990 leaves out what a line has past its 16th sprite, the table's last entries: where the enemies' bullets and their flashes
; (g_ebs on, up to g_ebe) lie on such a line of the street's, they go to the table's end for this picture: a bullet goes there, not the
; head of a gunman behind it (five stand up high under the score at the round's start, two sprites a line each, and 6 of the HUD's).
r4_solb:
        if V9R7 = 0             ; (round 7: msx/v9k/v9mach7.asm m7_end does it, for the explosions, the grenades and his shots too)
        call r4_sol
        ld a,(M4_AR)            ; (the arena's lists are step jy7's)
        or a
        ret nz
        ld hl,(g_ebs)           ; (g_ebe the byte after it)
        ld a,h
        sub l
        ret z
        ld b,a                  ; B = how many, C = the first one
        ld c,l
        call r4_ent
        push hl
        push bc
        ld d,LINECNT/256
r4b1:   ld e,(hl)               ; its lines, from its y - 1 on: four of them looked at, 5 apart
        inc e
        ld c,4
r4b2:   ld a,(de)
        cp 17
        jr nc,r4b3
        ld a,e
        add a,5
        ld e,a
        dec c
        jr nz,r4b2
        inc hl
        inc hl
        inc hl
        inc hl
        djnz r4b1
        pop bc
        pop hl
        ret
r4b3:   pop bc
        pop hl                  ; HL -> the first one
        ld a,(nsat)
        add a,b
        cp 126
        ret nc                  ; (no room behind the last for a moment's copy)
        push hl
        push bc
        ld a,(nsat)
        ld l,a
        call r4_ent
        ex de,hl                ; the copy, past the last
        pop bc
        pop hl
        push hl
        push bc
        ld c,b
        ld b,0
        sla c
        sla c                   ; (at most 40: 20 bullets, a flash each)
        ldir
        pop bc
        pop de
        push bc
        ld a,(nsat)             ; then everything behind them, the copy too, down to their place
        sub c
        ld c,a
        ld b,0
        sla c
        sla c
        rl b
        ldir
        pop bc
        ld a,(nsat)
        ld (g_ebe),a
        sub b
        ld (g_ebs),a
        ret
r4_ent: ld h,0                  ; L = an entry: HL -> it
        add hl,hl
        add hl,hl
        ld de,SATBUF
        add hl,de
        ret
        endif

r4_sol: ld a,(cr_jk+1)          ; (msx/v9k/v9r4.asm m4_pic: the last of the list)
        or a
        jr z,q4df
        if V9R5                 ; (nf4) map 3: those near the window by a walk in page 0 (msx/v9k/v9mach5.asm h5_so). None is ever left out:
        ld hl,q4_one            ; they are the table's last, so where a line has more than 16 they lose those lines, and only those
        call M5_SO
        else
        if V9R7                 ; (om2b) round 7: round 5's way (msx/v9k/v9mach7.asm h7_so); none is left out
        ld hl,q4_one
        call M7_SO
        else
        ld b,a
        ld c,0
        ld ix,PAL_RAM+SDR_OBJ
        ld a,(m3_tkf)           ; (jy10) from the first solids' tick on, those off the window across cost no call (S16_SOL zeroes its
        or a                    ; states until then, at every solid): the walk in RAM
        jr z,q4s1
        ld a,b
        ld hl,q4_sol
        call T4_SO
        jr q4df
q4s1:   push bc
        ld a,(nsat)             ; its first entry
        push af
        call q4_one
        pop af
        pop bc
        push bc
        call q4_16
        pop bc
        ld de,SO_LEN
        add ix,de
        inc c
        djnz q4s1
        endif
        endif
q4df:   ld ix,PAL_RAM+SDR_DF    ; the flying drum ($E right, $F left: DFL_F)
        ld a,(ix+DFL_ON)
        or a
        ret z
        ld l,(ix+DFL_X)
        ld h,(ix+DFL_X+1)
        ld e,(ix+DFL_Y)
        ld d,(ix+DFL_Y+1)
        call q4_vis
        ret c
        ld a,(ix+DFL_F)
        and 1
        add a,00Eh
        ld c,0FEh               ; (not a solid's index: never in the flash)
        if V9R5 | V9R7
        jr q4_rec
        else
        ld hl,nsat
        ld b,(hl)
        push bc
        call q4_rec
        pop bc
        ld a,b
        ld c,S16_DF
        jr q4so2
q4_16:  ld e,a                  ; A = a solid's first entry, C = its index (IX kept)
        ld hl,S16_SOL
        ld a,FAR24_BANK
        jp fx_far

q4_sol:                        ; (T4_SO) IX -> a solid, C its index
        push bc
        ld a,(nsat)
        push af
        call q4_one
        pop af
        pop bc
q4so2:  ld hl,nsat
        cp (hl)
        ret z                   ; (nothing drawn: S16_SOL leaves its state as it was)
        jp T4_16
        endif

        if V9R5 | V9R8
q4_bar: call q4_st              ; (nf4) the bar $11: its frame is its length, 1 to 5 (0: gone); killed, it is hidden while its ground stays
        if V9R8                 ; (oc2b) 1 to 6 on map 6
        cp 7
        else
        cp 6
        endif
        ret nc
        or a
        ret z
        ld e,a
        ld a,(ix+SO_HID)
        or a
        ret nz
        push bc
        push de
        call q4_xy
        pop de
        pop bc
        ret c
        ld d,0
        if V9R8
        ld hl,N8_BAR-1
        else
        ld hl,N3_BAR-1
        endif
        add hl,de
        jr q4_ent
        endif
q4_one:                        ; IX -> a crate, a drum or a pickup, C its index: its marker, then itself
        ld a,(ix+SO_KIND)
        cp 2
        if V9R5 | V9R8
        jr z,q4_bar
        endif
        ret nc
        or a
        if V9R5 | V9R8          ; (nf7) the weapon that lies in the open from the start (becomes $FE) has its label as a crate has, but
        jr z,q4o1               ; not on its blink's off turns
        ld a,(ix+SO_NEXT)
        cp 0FEh
        jr nz,q4o2
        call q4_blk
        ret nz
q4o1:
        else
        jr nz,q4o2
        endif
        push bc
        call q4_mk
        pop bc
q4o2:
        if V9R5
        ld a,(rk_in)            ; (nf9) the roof's crate while layer A has it (msx/v9k/v9crate5.asm)
        dec a
        cp c
        ret z
        endif
        call q4_st
        ret z
        ld a,(ix+SO_HID)
        or a
        ret nz
        ld a,(ix+SO_KIND)
        or a
        jr z,q4o3
        call q4_blk
        ret nz
q4o3:   push bc                 ; C, its index, for q4_ent
        call q4_xy
        pop bc
        ret c
        if (V9R5 | V9R7) = 0
        jp q4_rfl               ; (hw61r) msx/v9k/v9map4.asm: its type to q4_rec, and the sniper's rifle high up in its flight
        else
        ld a,(ix+SO_TYPE)
        and 15
        endif
q4_rec:                        ; A = a solid type, C its index: its record at the anchor
        ld l,a
        ld h,0
        if V9R9
        ld de,N9_SOL            ; (ot2b) round 9's own
        else
        if V9R8                 ; (oc2b) while layer A is the big robots' bank 3 is theirs: the crate and the can of the top floor in other banks
        ld de,N8_SOLF
        ld a,(M4_AR)
        or a
        jr nz,q4r8
        endif
        ld de,M4_SOL
q4r8:
        endif
        add hl,de
q4_ent:                        ; HL = a solid's record, C = its index: the record, green while it is the solid in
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

q4_st:  ld hl,H_BLK+SDO_ST      ; C = an object: A = its state (Z: none)
        ld b,0
        add hl,bc
        ld a,(hl)
        or a
        ret

q4_blk:                        ; C = a pickup: NZ on its blink's off turns
        ld hl,H_BLK+SDO_PT+1
        ld b,0
        add hl,bc
        add hl,bc
        bit 7,(hl)
        ret z
        ld a,(cr_tk)
        and 4
        ret

q4_xy:  ld l,(ix+SO_X)          ; IX -> an object: its anchor (CY: off the window)
        ld h,(ix+SO_X+1)
        ld e,(ix+SO_Y)
        ld d,(ix+SO_Y+1)
q4_vis:                         ; HL = world x, DE = world y: the anchor, CY when the object is off the window by more
        call r0_anchor          ; than its pictures reach (x - camxw in [-64, 320), y - camyw in [-48, 304))
        ld hl,(ax16)
        ld de,64
        add hl,de
        ld a,h
        or a
        jr z,q4v1
        dec a
        scf
        ret nz
        ld a,l
        cp 128
        ccf
        ret c
q4v1:   ld hl,(ay16)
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

q4_mk:                         ; IX -> a crate (C its index): its ITEM marker, over it or over its pickup (IX kept)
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
        call q4_st
        jr z,q4m2
        bit 6,e                 ; over the crate
        jr z,q4m3
q4m9:   pop ix
        ret
q4m2:   bit 6,e                 ; the crate gone: over its pickup while it is there and shown
        jr z,q4m9
        ld c,d
        call q4_st
        jr z,q4m9
        call q4_blk
        jr nz,q4m9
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
q4m3:   push de
        call q4_xy
        pop de
        pop ix
        ret c
        ld a,e
        and 7
        ld l,a
        ld h,0
        ld de,M4_MARK
        add hl,de
        jp r0_entrec

; --- the hit flash
r4_grn:                         ; C = the slot slot_of gave a piece's own cell, D = its bank's code (2, 3, 6: bank 1, 7: bank 0):
                                ; A = the green copy's slot (CY: none free, A = C), m4_gd its bank. With G_ON's bit 7 (m4_robo:
        ld a,(G_ON)             ; RoboCop high up), E = the piece's y from his anchor: M4_TMAP's copy, for bank 1, of a piece
        rlca                    ; of bank 2 whose first line is above M4_TMAP_Y (bank 2 has the top HUD band's colours
        jr nc,q4g0              ; there); CY for any other (the piece as it is)
        ld a,d
        sub 2
        jr nz,q4g_x
        ld l,e
        ld a,e
        rlca
        sbc a,a
        ld h,a
        push de
        ld de,(ay16)
        add hl,de
        if V9R5
        ld de,-N3_TMAP_Y        ; (a line higher than round 4's: his hips on a middle floor stay in his own bank)
        else
        if V9R7
        ld de,-N7_TMAP_Y
        else
        ld de,-M4_TMAP_Y
        endif
        endif
        add hl,de
        pop de
        bit 7,h
        jr z,q4g_x
        ld a,1
        ld (m4_gd),a
        ld a,4
        jr q4g1
q4g_x:  ld a,c
        scf
        ret
q4g0:   ld a,2
        ld (m4_gd),a
        ld a,d
        sub 2
        bit 2,a
        jr z,q4g1
        sub 2
q4g1:   ld (G_B),a              ; (0-3: banks 2, 3, 1, 0; 4: M4_TMAP's)
        ld a,c
        ld (m4_kb),a
        ld a,c                  ; its key (SLOTKEY + 2 x slot) + 1: the tag
        call q4g_s
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        inc hl
        ld a,(G_B)              ; (the bank in the tag's high bits: the same cell in two banks has two copies)
        rlca
        rlca
        rlca
        rlca
        or h
        ld h,a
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
        jr nz,q4g_n
        ld a,e
        call q4g_s
        ld a,(G_E)              ; (the copy's mark in SLOTKEY: FF00h + its entry's low byte)
        cp (hl)
        jr nz,q4g_n            ; another copy took the slot since (its entry is another), or a key did
        inc hl
        ld a,(hl)
        inc a
        jr nz,q4g_n
        ld l,e
        ld h,SLOTPIC/256
        ld a,(v9_npic)
        if (V9R5 | V9R7) = 0    ; (nf4: on map 3 a copy serves as long as its slot bears its mark, however old: whoever shoots at him
        cp (hl)                 ; hits him in the same pose again and again; a round's start clears the marks and the directory
        jr z,q4g_h              ; together, msx/v9k/v9map5.asm, and no window touches the slots)
        dec a
        cp (hl)
        jr nz,q4g_n            ; not shown in the last picture: a set-up may have cleared it
        inc a
        endif
q4g_h:  ld (hl),a
        ld a,e
        or a
        ret
q4g_n:  ld a,(v9_npic)          ; a slot as slot_of's so_new takes one (SLOTPIC not this picture nor the last)
        ld c,a
        ld a,(hand)
        ld b,V9_HUD_SLOT0
q4gn1:  inc a
        cp V9_HUD_SLOT0
        jr c,q4gn2
        xor a
q4gn2:  ld l,a
        ld h,SLOTPIC/256
        ld e,a
        ld a,(hl)
        cp c
        jr z,q4gn3
        inc a
        cp c
        jr nz,q4g_t
q4gn3:  ld a,e
        djnz q4gn1
        ld hl,(v9_miss)         ; none: the piece as it is
        inc hl
        ld (v9_miss),hl
        ld a,(m4_kb)
        scf
        ret
q4g_t:  ld a,e
        ld (hand),a
        ld (hl),c               ; SLOTPIC: this picture
        call q4g_s              ; its old key out (KEYMAP 0), SLOTKEY FF00h + the entry's low byte: no key finds the copy
        push hl
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld a,h
        cp 0FFh
        jr z,q4gg1
        ld bc,KEYMAP
        add hl,bc
        ld (hl),0
q4gg1:  pop hl
        ld a,(G_E)
        ld (hl),a
        inc hl
        ld (hl),0FFh
        ld hl,(G_E)             ; the directory: the slot and the tag
        ld (hl),e
        inc l
        ld bc,(G_K)
        ld (hl),c
        inc l
        ld (hl),b
        ld a,b                  ; the key
        and 0Fh
        ld h,a
        ld l,c
        dec hl
        push de
        call r0_stkey           ; (tmpw) = the key's cell id x 4 + flips
        pop de
        ld bc,(G_B)
        ld b,0
        ld hl,q4g_gt            ; its bank's table
        add hl,bc
        ld a,(hl)
        ld (rmph),a
        ld a,c                  ; (GT0: bank 0's greens or M4_TMAP's)
        sub 3
        call nc,q4g_0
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
q4g_s:  add a,a                 ; A = a slot: HL = SLOTKEY + 2 x slot (slot_of's so_got)
        ld l,a
        ld a,0
        adc a,SLOTKEY/256
        ld h,a
        ret
q4g_gt: db GT2/256, GT3/256, GT1/256, GT0/256, GT0/256
q4g_0:  ld hl,m4_gt0            ; C = 3 or 4: its table into GT0, unless it lies there
        ld a,c
        cp (hl)
        ret z
        ld (hl),c
        push de
        ld hl,r4_gt0
        cp 3
        jr z,q4g01
        ld hl,r4_gtt
q4g01:  ld de,GT0
        ld bc,256
        ldir
        pop de
        ret
        if V9R5                 ; 256 B each: M4_GMAP0 and M4_TMAP for a byte's two pens
        include "T5_r4_gt0.inc"
        include "T5_r4_gtt.inc"
        else
        if V9R7
        if V9R8
        if V9R9
        include "T9_r4_gt0.inc"
        include "T9_r4_gtt.inc"
        else
        include "T8_r4_gt0.inc"
        include "T8_r4_gtt.inc"
        endif
        else
        include "T7_r4_gt0.inc"
        include "T7_r4_gtt.inc"
        endif
        else
        include "T4_r4_gt0.inc"
        include "T4_r4_gtt.inc"
        endif
        endif

; --- the HUD
