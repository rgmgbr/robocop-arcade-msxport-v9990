; msx/robosprites.asm (included by msx/game.asm): RoboCop's frames and sprites.

; --- RoboCop's frames (player_frames, $18E8C)
fr_left:                        ; mirrored when the aim is 4 or more
        ld a,0FFh
        ld (r_body),a
        ld a,(r_seq)
        or a
        jr z,fl1
        ld a,(r_walk)
        add a,02Fh
        ld (r_body),a
fl1:
        ld a,(r_aim)
        cp 4
        ld a,0
        jr c,fl2
        inc a
fl2:
        ld (r_left),a
        ret

fr_ground:                      ; legs ($18FF4), lift ($19060), torso
        ld a,(r_aim)
        or a
        jr z,fg2
        ld a,(r_dir)
        cp 8
        jr z,fg2
        cp 4
        jr z,fg2
        ld hl,r_walk2
        ld a,(hl)
        inc a
        and 1
        ld (hl),a
        jr nz,fg2
        ld hl,r_walk
        ld a,(hl)
        inc a
        and 7
        ld (hl),a
fg2:
        ld a,(r_dir)
        cp 4
        jr nz,fg3
        ld a,013h               ; crouched
        ld (r_legs),a
        ld a,0F5h
        ld (r_lift),a
        jr fg4
fg3:
        ld a,(r_walk)
        ld b,a
        add a,0Ah
        ld (r_legs),a
        ld a,b
        and 2
        jr z,fg3b
        ld a,0FFh
fg3b:
        ld (r_lift),a
fg4:
        call fr_left
fr_torso:                       ; player_torso ($18EEC)
        ld a,(r_f236)
        bit 1,a
        jr z,ft_arms
        ld a,(r_pphase)         ; punching: $15 + phase, 4 ticks a phase
        add a,015h
        cp 018h
        jr nz,ft1
        ld a,016h               ; ($18 is $16's twin)
ft1:
        ld (r_torso),a
        xor a
        ld (r_flash),a
        ld (r_flh),a            ; (P7: no flash held into a punch: no punch torso has one)
        ld hl,r_ptime
        ld a,(hl)
        inc a
        ld (hl),a
        cp 4
        ret c
        ld (hl),0
        ld hl,r_pphase
        ld a,(hl)
        inc a
        and 3
        ld (hl),a
        ret nz
        ld hl,r_f236
        res 1,(hl)
        ret
ft_arms:
        xor a
        ld (r_flash),a
        ld a,(r_gun)
        or a
        ld a,048h               ; no gun
        jr z,ft2
        ld a,(r_f236)           ; firing: the flash while $FFB24A >= 2 ($18F2E)
        bit 0,a
        jr z,ft_aim
        ld a,(r_24a)
        cp 2
        jr c,ft_aim
        ld a,1
        ld (r_flash),a
        ld (r_flh),a            ; (P7: held for the picture, whichever of its ticks fired)
ft_aim:
        if SPD_W3B
        if V9K == 0             ; (m2a) the V9990 edition: spr_hb stays SPR_BANK (SPD a stub; no V9958 head)
        ld a,(spr_hb)           ; (F7r) weapon 3 on a map that shows maps 2-7's set (stage 1's head: SPR_BANK):
        cp SPR_BANK             ; the rifle's head, whose gun ids give the rifle's torsos $24-$28 ($18EEC: $24 +
        jr z,ft_w3              ; $18FE4[aim]), its flash ($18F98: $2A, $2C, $2E) and the legs $12 aiming up
        ld b,SPD_BANK           ; ($18FF4; tools/msxsprites.py SPD_W3); else the delta's own head (after state
        ld a,(wp_cur)           ; 3's, msx/st3.asm, too: its ids 0-251 are the delta's)
        cp 3
        jr nz,ft_w3b
        ld b,SPD_W3B
ft_w3b:
        ld a,b
        ld hl,spr_hb
        cp (hl)
        jr z,ft_w3
        ld (hl),a               ; (F7r2) a new head with the same id (a weapon taken or spent while his
        ld a,0FFh               ; composition holds): his patterns uploaded again in both sets (rs_upload
        ld (set_comp),a         ; keys them by r_comp alone; the rifle's torso stayed the pistol's)
        ld (set_comp+1),a
ft_w3:
        endif
        endif
        ld a,(r_aim)            ; the gun's torso by aim ($18FE4), never mirrored
        ld e,a
        ld d,0
        ld hl,gun_torso
        add hl,de
        ld a,(hl)
ft2:
        ld (r_torso),a
        ret
gun_torso:
        db 4, 1, 0, 0, 0, 2, 2, 3

; the composition of the frames
robo_frames_comp:
        ld a,SPR_BANK
        call map8
        ld a,(r_left)
        ld e,a
        ld d,0
        ld a,(r_body)
        cp 0FFh
        jr z,rfc_pose
        ld l,a
        ld h,0
        add hl,hl
        add hl,de
        ld de,08000h+SPR_BODY
        add hl,de
        ld a,(hl)
        cp 0FFh                 ; (not converted: keep the last)
        ret z
        ld (r_comp),a
        ret
rfc_pose:
        ld a,(r_torso)
        ld hl,torso_slots
        ld bc,9
        cpir
        ld a,8
        sub c                   ; the torso's slot
        add a,a
        ld b,a
        ld a,(r_flh)            ; (the muzzle flash in any of the picture's ticks: msx/far2.asm
        add a,b                 ; x_cad_set clears it at the burst's start)
        add a,a
        add a,e                 ; 4 slot + 2 flash + mirrored
        ld e,a
        ld a,(r_legs)
        sub 0Ah
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl               ; 64 bytes a legs frame
        add hl,de
        ld de,08000h+SPR_LOOK
        add hl,de
        ld a,(hl)
        cp 0FFh
        ret z
        ld (r_comp),a
        ret
torso_slots:                    ; tools/msxsprites.py TORSOS
        db 048h, 000h, 001h, 002h, 003h, 004h, 015h, 016h, 017h

; --- RoboCop's sprites: the composition into the back set, his attributes every tick
rec_of:                         ; A = composition: HL = its record (mapped at 8000h), B = its main
                                ; entries (n); HL -> m, then the entries (tools/msxsprites.py FORMAT)
        ld l,a
        ld h,0
        ld e,l
        ld d,h
        add hl,hl
        add hl,de
        ld a,(spr_hb)           ; (the index: stage 1's head, or maps 2-7's delta's: x_map_set; its records'
        call map8               ; banks are counted from SPR_BANK either way, tools/sprblob.py)
        ld de,08000h
        add hl,de
        ld a,(hl)
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        add a,SPR_BANK
        call map8
        ld hl,08000h
        add hl,de
        ld b,(hl)
        inc hl
        ret

robo_sprites:
        xor a                   ; (cf4b: one table till bud32 asks for a split)
        ld (SW_SV),a
        ld (SW_MODE),a
        ld (SW_PASS),a
        ; his attributes: y = line + dy - 1, x = anchor + dx on the sprite plane, in 16 bits. A
        ; sprite partly off the left edge (x -32..-1) takes the early clock (EC: bit 7 of its colour
        ; rows) and x + 32; one wholly off the screen goes under the display, keeping its attribute
        ; (the colour rows go with the attribute). The VDP itself cuts one at the right edge.
        ld hl,(ry)
        ld a,l
        ld (anchor_y),a         ; world y - 256: the page line (low byte)
        ld hl,(rx)
        ld de,WORLD_X0
        or a
        sbc hl,de
        ld a,(is9958)
        or a
        ld de,(cam_x)
        jr nz,rs3
        ld de,(d_base)          ; V9938: R#18 moves the sprites with the picture
rs3:
        ld (spr_base),de
        or a
        sbc hl,de
        ld (anchor16),hl
        ld a,l
        ld (anchor_x),a
rs_shots:                       ; the shots: a row each in sh_tab, centred on them, the kind in its fourth
        ld de,sh_tab            ; byte (free, or off the plane: y hide_y)
        ld ix,shots
        ld b,NSHOTS
rs_s1:
        push bc
        ld a,(ix+0)
        cp 0FFh
        jr z,rs_s8
        ld l,(ix+2)
        ld h,(ix+3)
        ld bc,WORLD_X0+8
        or a
        sbc hl,bc
        ld bc,(spr_base)
        or a
        sbc hl,bc               ; x on the sprite plane
        jr c,rs_s8
        ld a,h
        or a
        jr nz,rs_s8
        ld a,(ix+5)             ; the page line (y - 256), less 8, less 1
        sub 9
        cp 216
        jr nz,rs_s2
        dec a                   ; (a lone shot moves a line rather than end the table)
rs_s2:
        ld (de),a
        inc de
        ld a,l
        ld (de),a
        inc de
        ld a,(ix+0)
        and 31                  ; (F7e: weapon 3's codes 48-63 read 16-31, weapon 1's kinds; x_sd_w2d then puts
        ld c,a                  ; its comet in this row: shot_kind3 has 32 entries)
        ld b,0
        ld hl,shot_kind3
        add hl,bc
        ld a,(hl)               ; the kind
        ld c,a
        add a,SHOT_SLOT
        add a,a
        add a,a
        ld (de),a
        inc de
        ld a,c
        ld (de),a
        inc de
        jr rs_s9
rs_s8:
        ld a,(hide_y)
        ld (de),a
        inc de
        xor a
        ld (de),a
        inc de
        ld (de),a
        inc de
        ld (de),a
        inc de
rs_s9:
        ld bc,SHOT_LEN
        add ix,bc
        pop bc
        djnz rs_s1
        ld a,(w2_on)            ; (maps 2-7, F5's b4c) weapon 2's shot: two sprites (msx/solids.asm x_sd_w2d)
        or a
        call nz,sdc_w2d
        ld a,(r_invul)          ; a new life blinks: not drawn in every other picture (spr_set's
        or a                    ; parity: a picture may show 1-3 ticks, P7; the arcade's MXC06 flash
        jr z,rs_hd              ; bit, every other frame)
        ld a,(spr_set)
        and 1
rs_hd:
        ld (r_hid),a
        call eb_place           ; the bullets on the sprite plane
        ld a,(mk_n)             ; the ITEM marker's rows (FAR5: msx/m1far.asm)
        or a
        jr z,rsm0
        ld a,FAR18_BANK
        call mapa
        call mk_xy18
rsm0:
        call bud_scan           ; his record and the enemies': their bands and their pairs
        ld de,sat_buf           ; (the characters' rows first, every one that sat_buf holds: the budget
        call robo_rows          ; counts their lines from sat_buf, his first, then the enemies')
        ld a,(n_robo)           ; the enemies' room: the table's 32, or SB_ROWS less his rows when that is
        neg                     ; less. b6x: a room of 32 let 19 rows of his and 24 of theirs write a
        add a,SB_ROWS           ; 44th row over ty_idx, and map 1's hooks then ran bank 0 at A000h (the
        cp 32                   ; turbo R's crash in test101; maps 2-7 would play wrong types)
        jr c,rs_b32
        ld a,32
rs_b32:
        ld (b_room),a
        xor a
        ld (en_cut),a
        ld (en_cut+1),a
        call en_emit
        call budget             ; the projectiles' tiers, the pairs the characters' 8 or the table's 32 cut
        call feed_step
rs_room:
        ld a,(n_robo)           ; the room for the enemies' rows: the table's 32 less the tag, his rows and
                                ; the marker's (the budget keeps within it; never more than fits). F8a2: his
                                ; rows in sat_buf (n_robo, as bud32 counts them), not his record's bands: a row
                                ; off the plane takes no entry (robo_rows rr_hide)
        ld hl,mk_n
        add a,(hl)
        add a,SPR0
        neg
        add a,32
        ld (b_room),a
        ld a,(st_bbank)         ; (GUN3b) map 3's crane: the chain's links give way to the enemies' rows when the
        cp FAR25_BANK           ; table's 32 cannot hold both (msx/crane.asm ch_give; characters first)
        ld a,0F2h
        ld hl,van_wo
        call z,bb_call
        ld a,(SW_SV)            ; (cf4b: a split to plan: the rows sat_buf holds)
        or a
        jr z,rs_rm
        ld a,(n_robo)
        neg
        add a,SB_ROWS
        ld (b_room),a
rs_rm:
        ld hl,flg10             ; (F7j4) over the 32: the effects give way first (msx/far10.asm x_flg10; it ends
        call kb_far             ; in en_room: a dying enemy gives way when the rows cannot all be drawn, ram2.asm)
        call sw_plan_go         ; (cf4b) the split's line; NZ: none, the 32's cuts made: the room again
        jr nz,rs_room
        ld hl,(en_cut)          ; the enemies' rows again when a pair was cut, a slot gave way or they pass
        ld a,h                  ; the room
        or l
        jr nz,rs_re
        ld a,(b_room)
        ld hl,n_en
        cp (hl)
        jr c,rs_re
        ld a,(db_blk+DR_ON)
        ld hl,db_blk+DB_LEN+DR_ON
        and (hl)
        jr nz,rs_pj
        ld a,(db_blk+DR_ON)     ; (a slot gone: its rows were emitted)
        or a
        jr nz,rs_g1
        ld a,(db_blk+DR_NROWS)
        or a
        jr nz,rs_re
rs_g1:
        ld a,(db_blk+DB_LEN+DR_ON)
        or a
        jr nz,rs_pj
        ld a,(db_blk+DB_LEN+DR_NROWS)
        or a
        jr z,rs_pj
rs_re:
        call en_emit
rs_pj:
        ld a,(n_robo)           ; the shots' and bullets' rows after the characters' (tier 1's, then tier
        ld hl,n_en              ; 2's: msx/bud_far.asm x_pjr)
        add a,(hl)
        add a,a
        add a,a
        ld e,a
        ld d,sat_buf/256
        ld a,FAR18_BANK
        call mapa
        call pjr18
        ld a,FAR_BANK           ; (cf4c: en_pass is FAR's)
        call mapa
        ld d,SPR0               ; the places, front to back: the explosions' (list 4), tier 1's (his shots,
        ld bc,0E00h             ; the bullets), his, the other enemies' (the slot up high first), tier 2's,
        call en_passf            ; the ITEM marker's (the arcade draws the list backwards, MAP2_TRUTH 2.9:
        ld a,d                  ; the last entry on top; the user's choice, 2026-11-13: the thugs pass behind
        ld (sh_place),a         ; him; cf2: a projectile behind the characters only where its 16 lines lack
        ld hl,n_s1              ; room)
        add a,(hl)
        ld (b_place),a
        ld hl,n_b1
        add a,(hl)
        ld (r_place),a
        ld hl,n_robo
        add a,(hl)
        ld d,a
        ld hl,tip10             ; (F7j5) the other enemies' places (en_pass's B 0), his rifle's tip after them where
        call kb_far             ; a line of it holds over 8 (msx/far10.asm x_tip10; FAR mapped again)
        ld a,d
        ld (p2_place),a
        ld hl,n_sh
        add a,(hl)
        ld hl,n_eb
        add a,(hl)
        ld hl,n_s1
        sub (hl)
        ld hl,n_b1
        sub (hl)
        ld (mk_place),a         ; the ITEM marker's: the last rows, behind every sprite (the solids' list)
        ld a,(shk_t)            ; (a hostage killed: this picture's shake, every row's y with it, so that the
        ld hl,shk_y             ; sprites stay where they are while the scenery shakes: msx/cold_far.asm
        or (hl)                 ; x_shk_sat, F5's b2)
        ld hl,shk_sat19
        call nz,cold_jp
        call sw_prep            ; (cf4b) a split: each row's index in its tables; table A's pass first. BM3g:
        jp nz,rs_room           ; NZ, a table over 32 (the bombs' rows): the 32's cuts made, the room again
        call rs_upload          ; his patterns and colour rows into the set being written: E = the set
        push de
        call feed_step
        pop de
rs_pass:
        push de
        ld iy,db_blk
        call en_upload          ; the enemies'
        pop de
        push de
        ld iy,db_blk+DB_LEN
        call en_upload
        pop de
        push de
        ld a,FAR_BANK           ; this pass's attribute table (FAR's x_sat: 1EE00h, 1EA00h; a split's B
        call mapa               ; 1FA00h, 1FE00h), the table's end after it
        call satf
        pop de
        push de
        ld a,FAR18_BANK          ; the shots' and bullets' colour rows, at their places
        call mapa
        call pjc18
        ld a,FAR4_BANK          ; (ROOM1: msx/bud_far.asm in FAR18, msx/pvdp.asm still FAR4's)
        call mapa
        ld a,(SW_PASS)          ; (cf2d: the projectiles left out the VDP's, msx/pvdp.asm; DE kept; once)
        or a
        call z,pv_pic4
        pop de
        ld a,(mk_n)             ; the ITEM marker's colour rows (FAR5: msx/m1far.asm)
        or a
        jr z,rs_mk
        ld a,FAR18_BANK
        call mapa
        call mk_col18
rs_mk:
        call sw_next            ; (cf4b) Z: table B's pass
        ret nz
        call rs_upload
        jr rs_pass

en_emit:                        ; the enemies' rows after his in sat_buf (n_en; the slot up high's first),
        ld a,FAR18_BANK         ; en_cut's pairs as their one-layer versions, within b_room: FAR18's
        call mapa               ; x_en_emit (PERF1, msx/enrows_far.asm). Both callers map their next bank
        jp enem18               ; themselves (budget's bud_core, rs_pj): A000h is not given back

; --- cf4b: the second sprite table switched at a line (msx/swfar.asm's header; docs/CHARACTERS_FIRST.md).
; cf4c: the attribute table's writers (x_sat, en_pass, sat_seg) and the passes' work are FAR's; the colour
; writers reach a split's places through two RAM hooks (msx/ram2.asm sw_hgrp, sw_hrow).
sw_plan_go:                     ; (after x_en_room) SW_SV 1: the line planned (FAR x_sw_plan); none found:
        ld a,(SW_SV)            ; the 32's cuts after all (FAR4 x_cut32), NZ (the room again)
        or a
        ret z
        ld a,FAR_BANK
        call mapa
        call sw_plan
        ld a,(SW_SV)
        or a
        jr z,c4s1
        xor a
        ret
c4s1:
        ld a,FAR18_BANK
        call mapa
        call cut18
        or 1
        ret

sw_prep:                        ; (before the uploads) a split planned: FAR's x_sw_prep. BM3g: when it finds a
        ld a,(SW_SV)            ; table over 32 (x_sw_map NZ: the projectiles' rows came after the plan, as the
        or a                    ; robots' bombs do), SW_SV 0: the 32's cuts after all (FAR18 x_cut32) and NZ,
        ret z                   ; the rows again from rs_room, as sw_plan_go does when no line is found. The
        ld a,FAR_BANK           ; shake is not applied twice: a split runs only where st_flags bit 0 is clear,
        call mapa               ; and x_shk_sat moves no row there (msx/cold_far.asm)
        call sw_prepf
        ld a,(SW_SV)
        or a
        jr z,c4s1
        xor a
        ret

sw_next:                        ; (after a pass) Z: table B's pass next; NZ: the picture done, NX_SW its
        ld a,FAR_BANK           ; switch's R#19 (0: one table): FAR's x_sw_next
        call mapa
        jp sw_nextf
        if sat_buf & 255
        error "msx/robosprites.asm: sat_buf must start a page (the table's segments: H = sat_buf / 256)"
        endif

robo_rows:                      ; DE -> his first row: his rows (n_robo), the 216 rule; DE -> after them
        ld a,(r_hid)            ; (a new life's blink: none in every other picture, the arcade's MXC06
        or a                    ; flash bit)
        jr z,rr0
        xor a
        ld (n_robo),a
        ret
rr0:
        push de
        ld a,(r_comp)
        call rec_of             ; B = n (his record at 8000h again: the enemy's took the window)
        inc hl                  ; -> the first main entry (6 bytes each)
        pop de
        xor a
        ld (last_cut),a
        ld (n_robo),a
        push de                 ; his first row, for the 216 rule
        call pump
        ld a,b                  ; (his pairs are never cut: every entry is a row of its own)
        ld (n_robo),a
        exx                     ; (F7s3: the loop in registers, as en_rows: HL the entry, DE the row, B
        ld hl,row_src           ; the count, C the pattern; HL' row_src's row, BC' the anchor's x, DE'
        ld bc,(anchor16)        ; the row's x and D' its EC bit; the second set is free, msx/budget.asm
        exx                     ; en_rows)
        ld c,0                  ; slot 0's pattern
rr_y:
        ld a,(anchor_y)
        add a,(hl)
        dec a
        ld (de),a               ; y
        inc hl
        ld a,(hl)               ; dx
        inc hl
        exx
        ld e,a
        rla
        sbc a,a
        ld d,a
        ex de,hl
        add hl,bc
        ex de,hl                ; DE' = x, 16 bits
        ld a,d
        or a
        jr nz,rr_edge           ; (0-255: D' 0, no EC bit)
        ld a,e
rr_x:
        exx
        inc de
        ld (de),a               ; x
        inc de
        ld a,c
        ld (de),a               ; its pattern: slot x 4
        inc de
        xor a
        ld (de),a
        inc de
        ld a,(hl)               ; its pool entry's 3 bytes and the EC bit into row_src
        inc hl
        exx
        ld (hl),a
        inc hl
        exx
        ld a,(hl)
        inc hl
        exx
        ld (hl),a
        inc hl
        exx
        ld a,(hl)
        inc hl
        inc hl
        exx
        ld (hl),a
        inc hl
        ld (hl),d
        inc hl
        exx
rr_nx:
        ld a,c
        add a,4
        ld c,a
        djnz rr_y
        pop hl                  ; no row of his may hold y 216 (it ends the table): then the whole
        ld a,(n_robo)           ; of him moves up a line
        or a
        ret z
        ld b,a
        push hl
rr1:
        ld a,(hl)
        cp 216
        jr z,rr2
        inc hl
        inc hl
        inc hl
        inc hl
        djnz rr1
        pop hl
        ret
rr2:
        pop hl
        ld a,(n_robo)
        ld b,a
rr3:
        dec (hl)
        inc hl
        inc hl
        inc hl
        inc hl
        djnz rr3
        ret
rr_edge:                        ; (robo_rows) 256 on or far left: hidden; -32..-1: EC draws it 32 px to
        inc d                   ; the left
        jr nz,rr_hide
        ld a,e
        cp 0E0h
        jr c,rr_hide            ; left of -32
        add a,32
        ld d,080h
        jr rr_x
rr_hide:                        ; (F8a2) off the plane: no row at all, his count one less. A hidden row (y hide_y)
        exx                     ; took one of the table's 32 for nothing: with a street thug and a gunman beside
        inc hl                  ; him at the plane's edge every pair of theirs was cut and the thug's last row,
        inc hl                  ; his boot, still lost (map 3's stairs, x_w3 tick 882). Its pattern slot stays
        inc hl                  ; the entry's (C), so his rows keep their patterns; row_src follows sat_buf;
        inc hl                  ; msx/far10.asm x_tip10 finds the tip's row by its pattern
        ld a,(n_robo)
        dec a
        ld (n_robo),a
        jr rr_nx

