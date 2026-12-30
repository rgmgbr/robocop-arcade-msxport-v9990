; msx/bullets.asm (included by msx/game.asm): the enemies' bullets.

; --- the enemies' bullets ($FF983C's projectiles): made by FUN_6FB2, moved by task_17, drawn by
; task_14, after RoboCop in its list: over him; their hits on him are the HuC6280's (docs/ARCADE_ANALYSIS.md)
eb_fire:                        ; A = the direction (0-15), C = the type, HL = x, DE = y: a bullet when
        push af                 ; its muzzle is in the camera's view (x and y within 256 of it), he is
        ld a,(r_state)          ; in play ($FF8FB9 bit 0: not while he dies, inferred) and one is free
        cp 6
        jr z,ebf_no0
        ld a,(st_bbank)         ; (b6b) nor after a boss bank's clear (map 2's ED_PH 3: t02_map2 $9648 clears
        or a                    ; $FF8FB9 bit 0 at C, EN-02)
        jr z,ebf_c
ebf_p:  ld a,(ED_PH)            ; (nf6: on map 3 a call of J5_FG, 3 from the crane's death on)
        cp 3
        jr z,ebf_no0
ebf_c:
        push hl
        push de
        ld de,(cam_x)           ; x - the camera (cam_x + 256) in 0-255
        or a
        sbc hl,de
        ld de,256
        or a
        sbc hl,de
        jr c,ebf_no
        ld a,h
        or a
        jr nz,ebf_no
        pop hl                  ; y - the camera's y in 0-255 (proj_spawn's $FF8F7E: cam_y, 256 in maps 1
        push hl                 ; and 5; stage 1's 256 kept every muzzle under y 512 silent, F4b-2)
        ld de,(cam_y)
        or a
        sbc hl,de
        ld a,h
        or a
        jr nz,ebf_no
        ld ix,eb_tab
        ld b,EB_N
ebf1:
        ld a,(ix+0)
        or a
        jr z,ebf2
        ld de,EB_LEN
        add ix,de
        djnz ebf1
ebf_no:
        pop de
        pop hl
ebf_no0:
        pop af
        ret
ebf2:
        pop de
        pop hl
        pop af
        ld (ix+0),c
        ld (ix+1),a
        ld (ix+2),0
        ld (ix+3),l
        ld (ix+4),h
        ld (ix+5),0
        ld (ix+6),e
        ld (ix+7),d
        ld (ix+12),0
        ld (ix+13),0
        add a,a                 ; its speed: 22 through $768A (EB_SPD, the Difficulty's: rom.inc) x the
        add a,a                 ; direction's unit ($70D2), 8.8
        ld e,a
        ld d,0
        ld hl,eb_vel
        add hl,de
        ld a,(hl)
        ld (ix+8),a
        inc hl
        ld a,(hl)
        ld (ix+9),a
        inc hl
        ld a,(hl)
        ld (ix+10),a
        inc hl
        ld a,(hl)
        ld (ix+11),a
        ld a,c                  ; (K3n) moved once in the tick it is fired, as task_17 moves it after the objects'
        cp 6                    ; task that spawned it (MAME: the bullet one step past its muzzle flash in its first
        jr z,ebf3               ; picture); not the flames (type 6, their own steps)
        push bc
ebf_m:  call eb_move            ; (nf5: on map 3 a call of J5_FM)
        pop bc
ebf3:   ld a,c                  ; its sound by type (proj_spawn's $70C8: msx/sound.asm turns 50h + the
        cp 16                   ; type into it)
        ret nc
        add a,050h
        jp sfx

eb_move:                        ; (K3n) IX = a bullet: x += vx, y += vy (task_17's move, eb_update's; BC as it leaves it)
        push ix
        pop de
        ld hl,9
        add hl,de
        ex de,hl                ; DE -> vx's high byte, HL -> the bullet
        inc hl
        inc hl                  ; HL -> x's fraction
        ld a,(de)               ; x += vx (BC = vx's high byte, sign-extended, as before)
        ld c,a
        rla
        sbc a,a
        ld b,a
        dec de
        ld a,(de)
        add a,(hl)
        ld (hl),a
        inc hl
        ld a,(hl)
        adc a,c
        ld (hl),a
        inc hl
        ld a,(hl)
        adc a,b
        ld (hl),a
        inc de
        inc de
        inc de                  ; DE -> vy's high byte
        inc hl                  ; HL -> y's fraction
        ld a,(de)               ; y += vy (BC as for x: so left for what follows)
        ld c,a
        rla
        sbc a,a
        ld b,a
        dec de
        ld a,(de)
        add a,(hl)
        ld (hl),a
        ld e,a                  ; (A at the end: y's fraction, as before)
        inc hl
        ld a,(hl)
        adc a,c
        ld (hl),a
        inc hl
        ld a,(hl)
        adc a,b
        ld (hl),a
        ld a,e
        ret

eb_update:                      ; task_17, each bullet: its spark's ticks (+$1F), else its move; gone 8 px
        ld a,(r_seq)            ; out of the camera's view; on the street's ground the spark (3 ticks);
        and 3                   ; against his body (the HuC6280's test) the spark (4 ticks) and his loss
        ret nz                  ; ($2335 by type, x DAMAGE_X); all wait while he draws his gun
        ld ix,eb_tab
        ld b,EB_N
ebu1:
        push bc
        ld a,(ix+0)
        or a
        jp z,ebu9
        ld a,(ix+12)
        or a
        jr z,ebu2
        dec a
        ld (ix+12),a
        jp nz,ebu9
        ld (ix+0),0             ; the spark is over
        jp ebu9
ebu2:                           ; (SPD6: the move through HL and DE, 282 T-states against IX's 422)
        if V9K
        ld a,(ix+13)            ; (K3n) the ticks it has moved, to 3: its muzzle flash's (msx/v9k/v9r.asm obu_flash;
        cp 3                    ; +13 is the V9958's sprite plane's, unused in this edition); (fx71) to 2 until test ROM
        jr nc,ebu2v             ; 70: ED-209's gun flashes in its shell's third tick again (msx/v9k/v9draw.asm de_shl)
        inc (ix+13)
ebu2v:
        endif
ebu_mv:                         ; (jy5: map 4's grenades go 64 px out of the view: j4i_gr, msx/v9k/v9gate4.asm, in the turbo R's RAM)
        call eb_move            ; (K3n: also in the tick it is fired, eb_fire)
        ld l,(ix+3)             ; gone at or left of the camera - 8, or right of it + 264
        ld h,(ix+4)
        ld de,(cam_x)
        or a
        sbc hl,de               ; x - the camera + 256
        jp c,ebu_gone
        ld de,249
        sbc hl,de               ; (no carry after the JP C above: no OR A)
        jp c,ebu_gone
        ld de,272
        sbc hl,de
        jp nc,ebu_gone
        ld l,(ix+6)             ; y at or above the camera's y - 8, or under its y + 264: gone (task_17;
        ld h,(ix+7)             ; cam_y 256 in maps 1 and 5, where the street stops every bullet first)
        ld de,(cam_y)
        or a
        sbc hl,de
        ld de,7
        add hl,de
        ld de,272
        or a
        sbc hl,de
        jp nc,ebu_gone
        ld a,(ix+0)             ; the thrower's grenade: its own fall, roll and touch (msx/thrower.asm)
        cp GR_FLY
        jp nc,gr_tick
ebu_gr: ld l,(ix+6)             ; the street's ground (FUN_1C32; the ledges' walls come with the ground (om4: on map 5 a jump to J7_GN)
        ld h,(ix+7)             ; probes): the spark, 3 ticks. Maps 1 and 5: stage 1's street, FLOOR_Y on;
        ld a,(st_flags)         ; the vertical maps: task_17's probe, a cell $81 under it (F4b-2)
        rrca
        jr c,ebu_v
        ld de,FLOOR_Y
        or a
        sbc hl,de
        jr c,ebu3
ebu_sp:
        ld (ix+12),3
        jr ebu9
ebu_v:
        ex de,hl
        ld l,(ix+3)
        ld h,(ix+4)
        call gnd_probe
        cp 3
        jr z,ebu_sp
ebu3:                           ; (om4: on map 5 a call of J7_SK)
        ld a,(r_state)          ; (not while he dies)
        cp 6
        jr z,ebu9
        call robo_body          ; his body against the bullet's box by direction ($24DA; F10c: type 6, the flame,
        ld a,(ix+0)             ; (0, 0, 16, 16) in every direction)
        cp 6
        ld hl,eb_box6
        jr z,ebu4
        ld a,(ix+1)
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,eb_box
        add hl,de
ebu4:
        ld a,(hl)               ; dx
        ld e,a
        rla
        sbc a,a
        ld d,a
        push hl
        ld l,(ix+3)
        ld h,(ix+4)
        add hl,de
        ld (bx_b),hl
        pop hl
        inc hl
        ld a,(hl)               ; dy
        ld e,a
        rla
        sbc a,a
        ld d,a
        push hl
        ld l,(ix+6)
        ld h,(ix+7)
        add hl,de
        ld (bx_b+2),hl
        pop hl
        inc hl
        ld a,(hl)
        ld (bx_b+4),a
        inc hl
        ld a,(hl)
        ld (bx_b+5),a
        call box_hit
        jr z,ebu9
        ld (ix+12),4            ; a hit: the spark, his loss
ebu_ht: ld e,(ix+0)             ; (om4: on map 5 a call of J7_HT)
        ld d,0
        ld hl,eb_damage
        add hl,de
        ld a,(hl)
        call robo_loss
        jr ebu9
ebu_gone:
        ld (ix+0),0
ebu9:
        call pump
        ld de,EB_LEN
        add ix,de
        pop bc
        dec b
        jp nz,ebu1
        if RBV
        ld a,FAR27_BANK         ; (BM1b) then the dome robots' bombs, in their own slots (msx/far27.asm dbm_upd: no
eb_dbm: ld hl,dbm_upd27         ; bomb meets a bullet, so their order is free)
        call fx_far
        endif
        ret

eb_place:                       ; each bullet's sprite: y = its page line - 9 (centred; 216 moves up a
        xor a                   ; line), x = its x - 8 on the plane (-32..-1: EC and x + 32); on the
        ld (eb_cnt),a           ; plane when its lines reach the display's (+13 bit 0)
        ld ix,eb_tab
        ld b,EB_N
epl1:
        ld (ix+13),0
        ld a,(ix+0)
        or a
        jr z,epl9
        cp GR_FLY               ; (a grenade: drawn into the play field, msx/gren.asm; the spark it
        jr c,epl1a              ; becomes without an explosion stays a sprite)
        ld a,(ix+12)
        or a
        jr z,epl9
epl1a:
        ld l,(ix+6)             ; its top line, y - 264: from the play field's line -15 to its last
        ld h,(ix+7)             ; (v_eby: y - v_eby from 0 to PLAY_H + 14)
        ld de,(v_eby)
        or a
        sbc hl,de
        jr c,epl9
        ld a,h
        or a
        jr nz,epl9
        ld a,l
        cp PLAY_H+15
        jr nc,epl9
        ld a,(ix+6)             ; (its sprite's y: y - 265, never 216)
        sub 9
        cp 216
        jr nz,epl2
        dec a
epl2:
        ld (ix+14),a
        ld l,(ix+3)             ; x - 8 - WORLD_X0 - the plane's left
        ld h,(ix+4)
        ld de,-WORLD_X0-8
        add hl,de
        ld de,(spr_base)
        or a
        sbc hl,de
        ld c,1
        ld a,h
        or a
        jr z,epl3
        inc a
        jr nz,epl9
        ld a,l
        cp 0E0h
        jr c,epl9
        add a,32
        ld l,a
        ld c,081h
epl3:
        ld (ix+15),l
        ld (ix+13),c
        ld hl,eb_cnt
        inc (hl)
epl9:
        ld de,EB_LEN
        add ix,de
        djnz epl1
        ret

; (the bullets' and his shots' rows and colour rows: msx/bud_far.asm x_pjr, x_pjc since cf2)

eb_vel:                         ; by direction: vx, vy in 8.8: EB_SPD x $70D2's units (their low words, all
        dw 48*EB_SPD,0, 45*EB_SPD,24*EB_SPD, 34*EB_SPD,45*EB_SPD, 24*EB_SPD,59*EB_SPD ; 256 x n, as muls.w
        dw 0,64*EB_SPD, -19*EB_SPD,59*EB_SPD, -34*EB_SPD,45*EB_SPD, -45*EB_SPD,24*EB_SPD ; takes them;
        dw -48*EB_SPD,0, -45*EB_SPD,-24*EB_SPD, -34*EB_SPD,-45*EB_SPD, -19*EB_SPD,-59*EB_SPD ; direction
        dw 0,-64*EB_SPD, 19*EB_SPD,-59*EB_SPD, 34*EB_SPD,-45*EB_SPD, 45*EB_SPD,-24*EB_SPD ; 5's x quirk kept)
eb_box:                         ; by direction: dx, dy, half w, half h ($24DA's boxes for types 1, 2)
        db 0,0,8,2, 4,4,4,4, 4,4,4,4, 4,4,4,4, 0,0,2,8, -4,4,4,4, -4,4,4,4, -4,4,4,4
        db 0,0,8,2, -4,-4,4,4, -4,-4,4,4, -4,-4,4,4, 0,0,2,8, 4,-4,4,4, 4,-4,4,4, 4,-4,4,4
eb_box6:                        ; (F10c) type 6's ($24DA's (0, 0, 16, 16))
        db 0,0,16,16
eb_kinds:                       ; by direction: the sprite kind ($3893E's cells, $70DA's flips)
        db 5, 7, 7, 7, 11, 8, 8, 8, 6, 9, 9, 9, 12, 10, 10, 10
        db 14, 15, 16, 17       ; (16-19: the grenade's frames 1-4)
eb_damage:                      ; his loss by the bullet's type ($2335), x DAMAGE_X
        db 0, 2*DAMAGE_X, 2*DAMAGE_X, 30*DAMAGE_X, 2*DAMAGE_X, 4*DAMAGE_X, 10*DAMAGE_X, 6*DAMAGE_X
        db 10*DAMAGE_X

cut_test:                       ; A = t: NZ (and last_cut FFh) when the pair t is cut; A kept
        push hl
        push bc
        ld c,a
        ld hl,(cut_mask)
        ld b,a
        inc b
ct1:
        srl h
        rr l
        djnz ct1
        sbc a,a
        ld (last_cut),a
        or a
        ld a,c
        pop bc
        pop hl
        ret

ru_va:                          ; (FIX28) B = his entries left: VRAM at this entry's slot (slot 0 on) in the set being
        xor a                   ; written again, pmp_fd cleared (bud_scan's rec_n: his main entries)
        ld (pmp_fd),a
        ld a,(spr_set)
        xor 1
        ld (up_set),a
        ld a,(rec_n)
        sub b
        jp enu_vram

rs_upload:                      ; his patterns and colours into the set not shown; E = that set
        ld a,(spr_set)
        xor 1
        ld e,a
        ld d,0
        ld hl,set_comp
        add hl,de
        ld a,(r_comp)
        cp (hl)
        jr z,ru_rows
        ld (hl),a
        ld a,e                  ; a new composition: its patterns, slot 0 on: the n main entries (his
        or a                    ; pairs are never cut: no one-layer versions)
        ld hl,03000h            ; 1F000h
        jr z,ru1
        ld hl,02000h            ; 1E000h
ru1:
        push de
        ld a,7
        call vram_ati
        ld a,(r_comp)
        call rec_of             ; B = n
        inc hl                  ; -> the first main entry
ru_pat:
        call pump
        ld a,(pmp_fd)           ; (FIX28) a job's step in the pump: the address set again (budget.asm enu2)
        or a
        call nz,ru_va
        push bc
        push hl
        inc hl
        inc hl
        call pool_src           ; DE = its 48 bytes
        ex de,hl
        ld c,VDP_DATA
        call outi32
        pop hl
        ld bc,6
        add hl,bc
        pop bc
        djnz ru_pat
        pop de
ru_rows:                        ; his colour rows again only when they differ from the set's
        ld hl,set_rows
        ld a,e
        or a
        jr z,ru_r0
        ld hl,set_rows+SET_ROWS
ru_r0:
        push hl
        call ru_place           ; their place (after the enemy's rows) and the flash (bit 7)
        cp (hl)
        jr nz,ru_col
        inc hl
        ld a,(n_robo)
        cp (hl)
        jr nz,ru_col
        or a
        jr z,ru_same
        add a,a
        add a,a
        ld b,a                  ; 4 bytes a row
        inc hl
        push de
        ld de,row_src
ru_r1:
        ld a,(de)
        cp (hl)
        jr nz,ru_r2
        inc de
        inc hl
        djnz ru_r1
        pop de
ru_same:
        pop hl
        ret
ru_r2:
        pop de
ru_col:                         ; colours (attribute RSPR0 on): each row's pool entry, its EC bit ORed in
        pop hl                  ; the set's copy of the rows, then the colours
        push de
        ex de,hl
        call ru_place
        ld (de),a
        inc de
        ld a,(n_robo)
        ld (de),a
        inc de
        add a,a
        add a,a
        ld c,a
        ld b,0
        ld hl,row_src
        or a
        jr z,ru_c00
        ldir
ru_c00:
        pop de
        ld a,(n_robo)
        or a
        ret z
        ld a,(r_place)          ; his first colour row: after the explosions', the shots' and the bullets'
        call sw_hgrp            ; (cf4b: a split's rows each at its place, sw_hrow)
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,e
        or a
        ld bc,02C00h            ; 1EC00h
        jr z,ru2a
        ld bc,02800h            ; 1E800h
ru2a:
        add hl,bc
ru2:
        push de
        ld a,7
        call vram_ati
        ld a,(n_robo)
        ld b,a
        ld hl,row_src
ru_c1:
        call sw_hrow            ; (C: not in this pass's table, cf4c)
        push bc
        push hl
        jr c,ru_c4
        call pool_src           ; DE = the entry; HL -> its EC byte
        ld a,(hl)
        ex de,hl
        ld bc,32
        add hl,bc               ; its 16 colour bytes
        ld c,a
        ld a,(r_hurt)           ; a hit's flash: every line FLASH_COL (CC kept: A|B is FLASH_COL too)
        or a
        jr z,ru_c1b
        ld a,c
        or FLASH_COL
        ld c,a
        ld b,16
ru_c1a:
        ld a,(hl)
        and 040h
        or c
        out (VDP_DATA),a
        inc hl
        djnz ru_c1a
        jr ru_c4
ru_c1b:
        ld a,c
        or a
        jr nz,ru_c2
        ld c,VDP_DATA
        call outi16
        jr ru_c4
ru_c2:
        ld b,16
ru_c3:
        ld a,(hl)
        or c
        out (VDP_DATA),a
        inc hl
        djnz ru_c3
ru_c4:
        pop hl
        ld bc,4
        add hl,bc
        pop bc
        djnz ru_c1
        pop de
        ret

ru_place:                       ; A = his rows' place (robo_sprites) | 80h during a hit's flash
        ld a,(r_hurt)
        or a
        ld a,(r_place)
        ret z
        or 080h
        ret


pool_src:                       ; HL -> (bank, offset) of a pool entry: maps it, DE = its address
        ld a,(hl)
        add a,SPR_BANK
        call mapa
        inc hl
        ld e,(hl)
        inc hl
        ld a,(hl)
        add a,0A0h
        ld d,a
        inc hl
        ret

gr_land:                        ; (msx/thrower.asm, RAM3's room) IX -> a grenade's bullet, moved: C when it
        ld l,(ix+6)             ; is on its ground, HL its bullet's y there. Maps 1 and 5: stage 1's street
        ld h,(ix+7)             ; (its y from FLOOR_Y - 8: there). The vertical maps (F4b-2): obj_1e's
grl_f:  ld a,(st_flags)         ; probe a line under the grenade (the bullet's y + 7): a cell $81, $8C or
        rrca                    ; $8D, its y ((y + 1) & ~7) - 1 (it falls through a ledge, $82)
        jr c,grl_v
        ld de,FLOOR_Y-8
        or a
        sbc hl,de
        ccf
        ld hl,FLOOR_Y-8
        ret
grl_v:
        ld de,8
        add hl,de
        push hl
        ex de,hl
        ld l,(ix+3)
        ld h,(ix+4)
        call gnd_probe
        pop de
        or a
        ret z                   ; (none: NC)
        ld a,h
        and 07Eh
        cp 002h                 ; ($81)
        jr z,grl1
        cp 018h                 ; ($8C)
        jr z,grl1
        cp 01Ah                 ; ($8D)
        jr z,grl1
        or a
        ret
grl1:
        ld a,e                  ; (y + 8) & ~7, less 8
        and 0F8h
        ld l,a
        ld h,d
        ld de,-8
        add hl,de
        scf
        ret

on_street:                      ; (msx/thrower.asm x_hop) Z when the slot's enemy stands on the street: maps
        ld hl,(en_y)            ; 1 and 5 its y FLOOR_Y - 1; the vertical maps (F4b-2) the cell under it $81
ons_f:  ld a,(st_flags)         ; (obj_step6's test, o1_dies')
        rrca
        jr c,ons_v
        ld de,FLOOR_Y-1
        or a
        sbc hl,de
        ret
ons_v:
        inc hl
        ex de,hl
        ld hl,(en_x)
        call gnd_probe
        cp 3
        ret

gy_line:                        ; (msx/gren.asm) HL = a grenade's y: A = its page line (y - 264), C when
        ld a,l                  ; its box is off the play field's lines (y - 264 - the view's first map
        sub 8                   ; line from 0 to PLAY_H - GN_BH: v_eby + 15)
        push af
        ld de,(v_eby)
        or a
        sbc hl,de
        jr c,gyl_off
        ld de,-15
        add hl,de
        jr nc,gyl_off
        ld a,h
        or a
        jr nz,gyl_off
        ld a,l
        cp PLAY_H-GN_BH+1
        jr nc,gyl_off
        pop af
        cp 256-GN_BH+1          ; (its box across the ring's line 255, the vertical maps: off, its copies
        ccf                     ; never wrap; F4b-2)
        ret
gyl_off:
        pop af
        scf
        ret

cp_hide:                        ; A against the tick's hide_y (flags; HL kept)
        push hl
        ld hl,hide_y
        cp (hl)
        pop hl
        ret
