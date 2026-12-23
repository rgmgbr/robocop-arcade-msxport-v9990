; msx/v9k/v9hud4.asm (jy4, 2026-12-18; included by msx/v9k/v9map4.asm, FAR35): map 4's HUD. The bottom group (POWER, ENEMY
; and their bars) has its colours by stretch of the round, A to G (tools/v9k/jy3: jy3low.inc): msx/v9k/v9draw.asm's m2k3 and
; m2k4 of map 2 with map 4's tables. At a stretch's switch the bottom blocks flip to the pairs built ahead, one a picture from
; M4_AHEAD pixels before it, and LOW's run goes in at the same blank. The top group's part 0 goes through M5_T0's pens (part 1
; stays as built: bank 0's 14 and 15 are its colours on this map); the weapon's icon is no glyph for weapons 2 and 3: their
; cells go in here, and weapon 3's, four characters wide, takes one sprite more (r4_wpx). FAR33's variables (page 0: M4V).
r4_hud:                         ; (page 0's m4_scn, every picture) C = the picture's stretch, DE = camxw: a switch, or a
        ld a,(wp_cur)           ; block ahead. A weapon changed: the icon's block built again (two weapons' icons are no
        ld hl,m4_wpo            ; glyphs: the block's are the same, none)
        cp (hl)
        jr z,h4w1
        ld (hl),a
        ld a,0FFh
        ld (HUDL+4*M4_WPBLK),a
        xor a
        ld (hud_ok),a
h4w1:
        if V9R5 | V9R8          ; (nf2) the floors' stretch with the red bar while POWER is under 8: the same cells, another LOW run (oc2b: map 6's walk)
        ld a,c
        or a
        jr nz,h4w2
        ld a,(r_energy)
        cp 8
        jr nc,h4w2
        ld c,V5_HRED
h4w2:
        endif
        xor a                   ; the last picture's flips are shown: r4_cell's keep (sw_fl) is for its own picture only
        ld (sw_fl),a
        ld a,(M2_STCUR)
        cp c
        jp z,h4_pre
        ld b,a                  ; a new stretch (B the last one, 0FFh at the round's start): st_cur, LOW's run into the
        ld a,c                  ; slot the line interrupt does not read (mp_swo's operand reads the other), the cells'
        ld (M2_STCUR),a         ; banks
        ld hl,(MP_SWO+1)
        ld de,M2_LOW0
        or a
        sbc hl,de
        jr nz,h4c1
        ld de,M2_LOW1
h4c1:   ld (M2_SWNEW),de
        push bc
        call h4_new
        pop bc
        if V9R5 | V9R8          ; (the red bar's stretch and back: the run alone)
        if V9R8                 ; (oc2b) but with ENEMY's bar on the screen, whose cells are not the same in the two
        ld a,(ED_PH)
        cp 2
        jr nc,h4c0
        endif
        ld a,b
        or c
        cp V5_HRED
        jp z,h4ca
h4c0:
        endif
        ld a,b                  ; the blocks built ahead count when built for this stretch in a stretch's pictures (not
        inc a                   ; at the round's start: pb_* then hold another round's or the power-on's bytes)
        jr z,h4c2
        ld a,(pb_st)
        cp c
        ld a,(pb_v)
        jr z,h4c3
h4c2:   xor a
h4c3:   ld (m4_t),a
        xor a
        ld (m4_f),a
        ld b,0                  ; B = the bottom block (0-7)
h4c4:   ld hl,m4_t
        srl (hl)
        jr nc,h4c6
h4cp:   ld a,b                  ; built ahead: its pair shown, with its mask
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
        call h4_bit
        ld hl,sw_fl
        or (hl)
        ld (hl),a
        jr h4c7
h4c6:   ld a,b                  ; not built ahead: with no glyph, nothing (no cell in any stretch, HUDM 0); its glyphs
        add a,a                 ; unknown (HUDL 0FFh: a round's start), built again by hud_sprites (the HUD's inputs
        add a,a                 ; taken as changed: hud_ok 0); else built now for the new stretch into its hidden pair
        ld e,a                  ; (as ahead: h4_blk) and flipped as the others
        ld d,0
        ld hl,HUDL+4*V9_NBTOP
        add hl,de
        ld a,(hl)
        cp 0FFh
        jr z,h4cb
        inc hl
        or (hl)
        inc hl
        or (hl)
        inc hl
        or (hl)
        jr z,h4c7
        ld a,(M2_STCUR)
        ld c,a
        call h4_blk
        jr h4cp
h4cb:   ld a,1
        ld (m4_f),a
h4c7:   inc b
        ld a,b
        cp V9_NBLK-V9_NBTOP
        jr c,h4c4
        ld a,(m4_f)             ; the table's HUD part: with a block built again, built again by hud_sprites (hud_ok 0:
        or a                    ; its glyphs compared, hs_build); with none, rebuilt here for the flipped pairs, masks
        jr nz,h4c9              ; and banks (h4_tab: HSAT, HLINE, hud_n as hs_build leaves them; hs_same copies them)
        ld a,(hud_ok)
        or a
        call nz,h4_tab
        jr h4ca
h4c9:   xor a
        ld (hud_ok),a
h4ca:   xor a
        ld (pb_v),a
        dec a
        ld (pb_st),a
        ld a,1
        ld (M2_SWPEND),a        ; the run from the blank that shows this picture on (scroll_w2)
        ret

h4_tab:                         ; HSAT, HLINE and hud_n as hs_build, hud_put, put_raw2 and put_raw leave them (hs_keep):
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
        ld (m4_hok),a           ; (without m2_hud's two digit blocks: msx/v9k/v9hud4q.asm)
        ld (m4_n),a
        ld (m4_k),a
h4u1:   ld a,(m4_k)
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
        if V9R7                 ; (om4c) HI's digits' blocks: a column to the left of the head's (msx/v9k/v9hud4q.asm)
        ld a,(m4_k)
        sub V7_HIB
        cp V7_HIBN
        jr nc,h4u2
        ld hl,m4_x
        ld a,(hl)
        sub 8
        ld (hl),a
h4u2:
        endif
        xor a                   ; part 0
        call h4_ent
        ld a,1
        call h4_ent
        ld hl,m4_k
        inc (hl)
        ld a,(hl)
        cp V9_NBLK
        jr c,h4u1
        ld a,(m4_n)
        ld (hud_n),a
        pop af
        jp map8
h4_ent:                         ; block m4_k's entry of part A when HUDM has it
        ld c,a                  ; C = the part
        ld a,(m4_k)
        ld e,a
        ld d,0
        ld hl,HUDM
        add hl,de
        ld a,(hl)
        bit 0,c
        jr z,h4n1
        rrca
h4n1:   rrca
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
        jr c,h4n2
        add a,2
h4n2:   ld hl,MV_AT+MTO_HUDPB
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
        jr nc,h4n3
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
h4n3:   ld b,16
h4n4:   cp 212
        ret nc
        inc (hl)
        inc l
        inc a
        djnz h4n4
        ret
        if (((MV_AT+MTO_HUDPB) & 255) > 252) | (HLINE & 255)
        error "msx/v9k/v9draw.asm: h4_tab takes HUDPB in one page and HLINE at a page"
        endif

h4_pre:                         ; the stretch unchanged (C, DE = s): within M4_AHEAD of the next one's start, one bottom
        ld a,c                  ; block with glyphs (none owed a build: HUDL 0FFh) built for it, into its hidden pair
        cp JY3LOW_N-1
        ret nc
        inc a
        ld c,a                  ; C = the next stretch
        add a,a
        ld l,a
        ld h,0
        push de
        ld de,jy3low_from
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
        jr z,h4p1
        ld a,c
        ld (pb_st),a
        xor a
        ld (pb_v),a
h4p1:   ld b,0
h4p2:   call h4_bit
        ld hl,pb_v
        and (hl)
        jr nz,h4p3
        ld a,b
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,HUDL+4*V9_NBTOP
        add hl,de
        ld a,(hl)
        cp 0FFh
        jr z,h4p3
        inc hl
        or (hl)
        inc hl
        or (hl)
        inc hl
        or (hl)
        jr nz,h4_blk
h4p3:   inc b
        ld a,b
        cp V9_NBLK-V9_NBTOP
        jr c,h4p2
        ret

h4_blk:                         ; B = the bottom block, C = the stretch, HL = its HUDL entry + 3: its two cells for that
        dec hl                  ; stretch into its hidden pair, as hud_cells and r4_cell would build them there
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
        call h4_gly             ; part 0: the glyphs' bank-1 parts; a bank-0 part sets the mask's bit 0 (hud_cells')
        ld (m4_mk),a
        xor a
        call h4_rmx
        jr z,h4b2
        ld hl,m4_mk
        set 0,(hl)
h4b2:   ld a,(m4_sl)
        call h4_vram
        call h4_gly             ; part 1: the same pixels, the other bank's
        ld a,8
        call h4_rmx
        jr z,h4b3
        ld hl,m4_mk
        set 1,(hl)
h4b3:   ld a,(m4_sl)
        inc a
        call h4_vram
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
        call h4_bit
        ld hl,pb_v
        or (hl)
        ld (hl),a
        ret

h4_rmx: ld hl,m4_st             ; A = the part (0, 8), the stretch m4_st's tables
        ld c,(hl)
h4_rm:                          ; A = the part (0, 8), C = the stretch: CELLBUF's pens to their entries (page 0's m2rm);
        ld l,c                  ; Z: no pixel left. The tables: jy3low_nib + 64 stretch + 32 part (high nibbles, then low)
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
        ld de,jy3low_nib
        add hl,de
        ld c,l
        ld a,l
        add a,16
        ld b,a
        call M2RM
        or a
        ret

h4_bit: push bc                 ; A = 1 << B
        inc b
        xor a
        scf
h4bt:   rla
        djnz h4bt
        pop bc
        ret

h4_vram:                        ; CELLBUF into slot A (as FAR30's cell_vram: 16 rows of 8 bytes, 128 apart), through wadr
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
h4v1:   push bc
        ld a,3
        call M2_WADR
        ld bc,8*256+V9_VRAM
        otir
        ld a,e
        add a,128
        ld e,a
        jr nc,h4v2
        inc d
h4v2:   pop bc
        djnz h4v1
        ret

h4_new:                         ; C = the stretch, DE = the slot: its LOW run there, the bottom group's cell banks
        ld a,c
        push af
        add a,a
        ld l,a
        ld h,0
        ld bc,jy3low_run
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
        ld bc,jy3low_pb
        add hl,bc
        ld de,MV_AT+MTO_HUDPB+2 ; put_raw2's banks for the bottom group's parts 0 and 1
        ldi
        ldi
        ret

h4_gly:                         ; CELLBUF from GLY4's glyphs' bank-1 parts (hud_cells' part 1 build), HEAD at 8000h;
        ld hl,CELLBUF           ; A bit 0: a glyph with a bank-0 part (hud_cells' part 0 mask)
        ld de,CELLBUF+1
        ld bc,127
        ld (hl),0
        ldir
        xor a
        ld (m4_g0),a
        ld c,0                  ; C = the place (0 TL, 1 TR, 2 BL, 3 BR: hud_cells' hc_place)
h4xc1:   ld hl,GLY4
        ld a,l
        add a,c
        ld l,a
        ld a,(hl)
        or a
        jr z,h4xc3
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
        jr z,h4xc3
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
h4xc2:   push bc
        ld bc,4
        ldir
        ld a,e
        add a,4
        ld e,a
        pop bc
        djnz h4xc2
h4xc3:   inc c
        ld a,c
        cp 4
        jr c,h4xc1
        ld a,(m4_g0)
        ret

r4_cell:                        ; (m2k3) DE = the slot's place (E = (slot mod 16) x 8: bit 3 the part, bit 4 the phase;
        ld a,d                  ; (m2i3) a top block's cell (wadr2's top path): m3_top
        cp (V9_HUD_SLOT0+4*V9_NBTOP)/2
        jp c,h4_top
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
        call h4_bit
        ld c,a
        cpl
        ld hl,pb_v
        and (hl)
        ld (hl),a
        ld hl,sw_fl
        ld a,(hl)
        and c
        jr z,h4xc0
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
h4xc0:   push de
        ld a,e
        and 8
        push af
        call z,h4_gly
        ld a,(M2_STCUR)
        ld c,a
        pop af
        push af
        call h4_rm
        ld c,a
        pop af
        pop de
        ld hl,hmask
        or a
        jr nz,h4xc8
        or c                    ; part 0: its sprite when it has pixels
        ret z
        set 0,(hl)
        ret
h4xc8:   ld a,c                  ; part 1: none when it has none
        or a
        ret nz
        res 1,(hl)
        ret

h4_top: bit 3,e                 ; a top block's cell (DE, its slot's place, kept for page 0's wadr): part 1 as built
        if V9R8                 ; (oc2b) but for its blues 14 and 15, bank 1's 4 and 8 on map 6 (MID has them there)
        push de
        ld de,h4_t1
        call nz,h4_rm1
        pop de
        endif
        ret nz
        push de
        call h4_tp0
        pop de
        ret
h4_tp0: ld a,(blk_k)
        cp M4_WPBLK
        jr nz,h4t2
        ld a,(wp_cur)
        ld hl,m4_wpi3           ; weapon 3's icon's right half, weapon 2's
        cp 3
        jr z,h4t1
        ld hl,m3_wpi
        cp 2
        jr nz,h4t2
h4t1:   ld de,CELLBUF
        ld bc,128
        ldir
        ld hl,hmask
        set 0,(hl)
h4t2:                           ; CELLBUF's pens through M5_T0
        if V9R8
h4_rm0: ld de,h4_t0             ; (oc2b) DE = the pens' table, in one page (Z kept: never)
h4_rm1: ld c,e
        ld hl,CELLBUF
        ld b,128
h4t5:   ld a,(hl)
        or a
        jr z,h4t6
        xor a
        rrd
        add a,c
        ld e,a
        ld a,(de)
        rrd
        add a,c
        ld e,a
        ld a,(de)
        rrd
h4t6:   inc hl
        djnz h4t5
        inc b                   ; (NZ)
        ret
        else
h4_rm0: ld d,h4_t0/256
        ld hl,CELLBUF
        ld b,128
h4t3:   ld a,(hl)               ; a pixel pair: two clear pixels stay
        or a
        jr z,h4t4
        xor a                   ; RRD's three turns with A's high nibble 0: (HL) = high:low
        rrd
        add a,h4_t0&255
        ld e,a
        ld a,(de)
        rrd
        add a,h4_t0&255
        ld e,a
        ld a,(de)
        rrd
h4t4:   inc hl
        djnz h4t3
        ret
        endif

r4_wpx:                         ; (page 0's m4_wpx, with weapon 3 in his hands) the icon's left half, a sprite of its own at
        ld a,(HUDP)             ; (M4_WPX, M4_WPY). Its cell is the part-1 cell of block 0's shown pair (the lives, the test
        inc a                   ; ROM's number: part 0 only, so nothing shows that cell, and the block hardly ever changes):
        ld hl,m4_wpk            ; sent again when that block has flipped (m4_wpk: the pair's number + 1 that holds it)
        cp (hl)
        jr z,h4wp1
        ld (hl),a
        ld hl,m4_wpi3+128
        ld de,CELLBUF
        ld bc,128
        ldir
        call h4_rm0
        call h4_wps
        call h4_vram
h4wp1:  ld a,(nsat)
        cp 125
        ret nc
        xor a
        ld (blk_k),a            ; (a top block's: bank 2)
        ld (pbank),a
        call h4_wps
        ld bc,M4_WPX
        ld de,M4_WPY
        jp r0_putraw
r4_wpv: ld a,c                  ; (EQ1; m4_wpx, while the picture is made) C = m4_wpn's bits: what changes in the HUD's top band with this picture. The
        and 3                   ; colours go ready into RAM, then m4_wpn; the VI that shows the picture puts them into the blank's runs and
        ld hl,SWRAM+M4_WPSWP    ; maps no bank for it (msx/v9k/v9r4.asm m4_vi). Pen 8: the others' grey, weapon 3's lilac, or as it stands
        jr z,h4wv1
        dec a
        ld hl,m4_wp0c
        jr z,h4wv1
        ld hl,m4_wp3c
h4wv1:  push bc
        if V9R5
        ld de,M5_WPB
        ld bc,3
        ldir
        else
        ld de,m4_wpb
        ld bc,3
        ldir
        pop bc
        push bc
        bit 2,c
        jr z,h4wv2
        ld a,(sh_8)             ; STAGE CLEAR's entries (jy9: bank 2's 7 and 12, its 4 is black already: msx/v9k/v9text.asm sc_pens) as
        push af                 ; the map's own runs have them
        ld a,(v9_hbank)
        call map8
        ld hl,08000h+V9_SW_BLANK+M4_SCSW7
        ld bc,3
        ldir
        ld hl,08000h+V9_SW_BLANK+M4_SCSW12
        ld c,3
        ldir
        pop af
        call map8
h4wv2:
        endif
        pop bc
        ld a,c
        ld (m4_wpn),a
        ret
h4_wps: ld a,(HUDP)             ; A = the slot
        add a,a
        add a,V9_HUD_SLOT0+1
        ret

        if V9R5
        include "T5_low.inc"    ; (nf2: round 5's stretches)
        else
        if V9R7
        if V9R8
        if V9R9
        include "T9_low.inc"    ; (ot2b: round 9's)
        else
        include "T8_low.inc"    ; (oc2b: round 8's)
        endif
        else
        include "T7_low.inc"    ; (om2b: round 7's)
        endif
        else
        include "jy3low.inc"    ; each stretch's LOW run, cell banks and nibble tables (64-aligned)
        endif
        endif
h4_t0:  db 0, 0, 0, 3, 4, 5, 6, 1, 2, 9, 10, 11, 3, 13, 14, 15     ; the top group's part 0: a glyph's pen -> bank 2's (map 2's M5_T0)
        if V9R8
h4_t1:  db 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, N8_ICP14, N8_ICP15     ; its part 1: the weapon's icon, in bank 1
        if (h4_t0/256) != ((h4_t1+15)/256)
        error "msx/v9k/v9hud4.asm: h4_t1 is not in h4_t0's page"
        endif
        endif
        include "jy3hud.inc"    ; weapon 3's icon, its colour
        include "m2i3w.inc"     ; weapon 2's icon (map 2's)
        if (CELLBUF & 255) | (V9_HUD_SLOT0 & 3) | ((V9_HUD_SLOT0+4*V9_NBTOP) & 15) | (V9_NBLK-V9_NBTOP > 8) | ((GLY4 & 255) > 252)
        error "msx/v9k/v9hud4.asm: CELLBUF at a page, the HUD's slots in fours, the bottom group's from a row of 16, 8 blocks at most, GLY4 in one page"
        endif
        if (V4_NLOW != JY3LOW_N) | (jy3low_nib & 63) | ((h4_t0 & 255) > 240)
        error "msx/v9k/v9hud4.asm: the nibble tables off 64, or h4_t0 across a page"
        endif
