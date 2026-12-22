; msx/v9k/v9r5.asm (nf2, 2026-12-19; included by msx/v9k/v9map5.asm, FAR41): map 3's page 0, round 5. On map 3 as on map 4 the
; picture runs from the 16 KB segment R4_SEG: a copy of the renderer's (V9_SEG: msx/v9k/v9r.asm, v9ovf.asm, this map's sites
; and tables) with these pieces laid over it. It is round 4's msx/v9k/v9r4.asm piece by piece, the same labels at the same
; places where another bank or page 0 itself knows them (msx/v9k/v9ram4.inc), with what round 5 has of its own:
; - m4_cam: both layers at the camera's scroll, 1:1 (no parallax: layer B the walls, layer A the stair flights);
; - m4_col: both layers' columns from tile maps of one form, 96 columns of 32 tiles in the name table's order: a ring of 64
;   rows, the world's y modulo 512;
; - m4_scn: the scene by the camera's x and y (the scenes' own keys in SCNBUF), the HUD's stretch by its x;
; - m4_car: the police car at its place in this round, only from the street;
; - m4_walk: without the man that arrests (his block's place is the slabs' working copy here); m4_l4's table EX5.
; The hooks' table H4_TAB (msx/v9k/v9ram4.inc) is round 4's, each a RET until its owner writes a JP over it; what is called at
; its depth on this map: build/archive/nf2/iface.md.
;
; The picture (m4_pic) front to back, the arcade's lists (build/archive/nf1/arcade.md 3): the HUD; H4_TXT; list 4 (the explosions,
; HELP; H4_L4: the slabs, the clamps); then, behind layer A's flights (m4_endh), his shots (H4_SH: weapon 3's); the bullets (H4_EB: the
; sniper's fire); RoboCop (H4_ROB: held by the clamps); list 3 (the grenades; H4_L3: the ball and its chain); list 2 (H4_L2: the
; crane's operator); list 1 (the enemies, the taker; H4_L1: the bar; the car); the solids. On the roof layer A is the crane's cab,
; behind everybody (M4_AR 1).

r4_ovl:
; --- 1. v9_pic's and sat_close's room (04E6h-05E6h): the picture
        dw X31_v9_pic, m4a_e-m4a_s
m4a_o:  org X31_v9_pic
m4a_s:
m4_pic: ld hl,0                 ; the last picture shown first (a capped wait, as v9_pic's)
        ld (v9_wait),hl
m4p0:   ld a,(v9_ready)
        or a
        jr z,m4p1
        ld hl,(v9_wait)
        inc hl
        ld (v9_wait),hl
        ld a,h
        cp 0F0h
        jr c,m4p0
        ret
m4p1:   push ix
        push iy
        ld a,(sh_8)
        ld (cur8),a
        call m4_cam             ; the camera, the scene
        call m4_scn
        call m4_pcq             ; H4_CAM, the columns
        xor a
        ld (nsat),a
m4_hudc:
        ld a,FAR34_BANK         ; the HUD, map 2's with the score's and HI's highest digits (msx/v9k/v9text.asm m2_hud), at
        ld hl,FAR_AT+21         ; v9_pic's own place (V9P_HUDC: FAR34's sc_arm changes it for STAGE CLEAR)
        call m4_hfx
        if m4_hudc != X31_mp_skc+10
        error "msx/v9k/v9r5.asm: the HUD's call off v9_pic's place"
        endif
        call m4_wpx             ; weapon 3's icon
        call m4_walk            ; the crowd's slots by their list
        call H4_TXT
        call m4_l4              ; list 4: the explosions and HELP in front of the presses and the slabs (MAME: step jy6's
        call m4_l4h             ; measure)
        call X31_obj_shots      ; his shots
        call H4_SH
        ld a,(nsat)             ; the bullets' entries, marked for the crowd gate
        ld (g_ebs),a
        call m4_bul
        ld a,(nsat)
        ld (g_ebe),a
        call m4_spk             ; his punch's or his shot's spark
        or a
        call H4_ROB             ; CY: drawn by the hook (held by a claw)
        call nc,m4_robo
        call H4_LIFT
        call m4_gren            ; list 3: the grenades, then the rollers, the vehicles
        call H4_L3
        call m4_two             ; list 2: the motorcycles, the arms
        call H4_L2
        call m4_one             ; list 1: the enemies and the hostage, the magnets, the claws, the car
        call H4_L1
        call m4_car
        ld hl,r4_sol35          ; the solids (msx/v9k/v9map4.asm)
        call m4_f35
        call m4_endh            ; (H4_END; bit 5: everybody after list 4 behind layer A)
        ld a,(nsat)             ; the last table's entries past this one hidden (sat_close; its count of the lines over 16
        ld c,a                  ; is the checks': tools/v9k/jy4 reads the table itself)
        ld a,(sat_top)
        cp c
        jr nc,m4z1
        ld a,c
m4z1:   ld (sat_n),a
        ld b,a
        ld a,c
        ld (sat_top),a
        ld a,b
        sub c
        jr z,m4z3
        ld b,a
        ld l,c
        ld h,0
        add hl,hl
        add hl,hl
        ld de,SATBUF
        add hl,de
m4z2:   ld (hl),0E0h
        inc hl
        ld (hl),0
        inc hl
        ld (hl),0
        inc hl
        ld (hl),010h
        inc hl
        djnz m4z2
m4z3:   call M5_QW              ; the last cell copied
        ld hl,(v9_npic)
        inc hl
        ld (v9_npic),hl
        ld hl,(v9_ticks)
        inc hl
        ld (v9_ticks),hl
        ld a,1
        ld (v9_ready),a
        pop iy
        pop ix
        ld a,(cur8)
        jp map8
m4_f35: ld a,FAR41_BANK         ; HL = a routine of FAR41's (FAR35's entries, round 5's: msx/v9k/v9ram4.inc)
        jp fx_far
m4_pcq: call M5_RK              ; (nf9: the roof's crate in layer A, msx/v9k/v9crate5.asm; then H4_CAM)
        ld a,(M4_AR)            ; (layer A is the crane's cab's on the roof: no columns)
        or a
        ret nz
        jp X31_cols_queue
m4_l4h: call H4_L4              ; list 4's last entry: what comes after it stands behind the flights (m4_endh)
        ld a,(nsat)
        ld (m5_bh),a
        ret
m4_spk: ld hl,(pk_f)            ; (hw63p) the spark of a shot that flew up or up to the right stands upside down (bit 5 of H, pk_vis: msx/v9k/
        ld a,l                  ; v9gate5.asm j5i_pk). Not when his punch or another shot has taken pk_x in this very tick (pk_f's bit 7):
        add a,a                 ; that star has no place of its own any more
        jr c,m4sk1
        bit 5,h
        jp nz,m4_spu
m4sk1:  jp X31_obj_spark
        if pk_vis != pk_f+1
        error "msx/v9k/v9r5.asm: m4_spk reads pk_f and pk_vis as one word"
        endif
        if $ > X31_put_s
        error "msx/v9k/v9r5.asm: piece 1 reaches put_s"
        endif
        if m4_f35 != M4_F35
        error "msx/v9k/v9r5.asm: m4_f35 off msx/v9k/v9ram4.inc's M4_F35"
        endif
m4a_e:  org m4a_o+(m4a_e-m4a_s)

; --- 2. cell_up's room (071Ch-0784h): a cell of the store into its slot. The store of map 4 (2,922 places): rows of 16, keys
; 0-1103 from layer A's line 448, the rest of A's from line 1792, then layer B's half from its line 288 (x + 512)
        dw X31_cell_up, m4b_e-m4b_s
m4b_o:  org X31_cell_up
m4b_s:
m4_cu:  ld c,a                  ; A = the slot, (tmpw) = the key
        and 0Fh
        add a,a
        add a,a
        add a,a
        add a,a
        ld (CMDB+4),a           ; DX, DY = 1536 + (slot / 16) x 16 (30000h; DY's high byte is the set-up's)
        ld a,c
        and 0F0h
        ld (CMDB+6),a
        ld hl,(tmpw)
        ld a,l
        add a,a
        add a,a
        add a,a
        add a,a
        ld (CMDB),a             ; SX's low byte
        ld a,h                  ; A = the key / 16
        add a,a
        add a,a
        add a,a
        add a,a
        ld h,a
        ld a,l
        rrca
        rrca
        rrca
        rrca
        and 0Fh
        or h
        ld d,0                  ; D = SX's high byte (2: layer B's half)
        cp 68
        jr nc,m4cu1
        add a,28
        jr m4cu3
m4cu1:  cp 83
        jr nc,m4cu2
        add a,44
        jr m4cu3
m4cu2:  sub 65
        ld d,2
m4cu3:  ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld (CMDB+2),hl          ; SY
        ld a,d
        ld (CMDB+1),a
        jp M5_CQ                ; (nf4) to the V9990, or into the queue while it copies another (msx/v9k/v9mach5.asm)
; (EQ1) m5_sce, in scn_apply's place: a new scene's colours into the runs, at the VI that shows its first picture (v9_irq) and at a round's
; set-up (ovf_round), and with them its own two entries under the HUD's top group (till test ROM 59 those went in while the picture was made)
m5_sce: call X31_scn_apply
        ld hl,(X31_scn_ptr)
        jp M5_MID
m4_spu: ld bc,M4_SPARK+2        ; (hw63p; m4_spk) at the shot's last place. These cells, the gunmen's, start a dot right of his and below them
        ld hl,(pk_x)            ; (tools/v9k/nf3/nf3_sprites.py BULLETS)
        dec hl
        ld de,(pk_y)
        dec de
        jp m4_obj
        if $ > X31_st_key
        error "msx/v9k/v9r5.asm: piece 2 reaches st_key"
        endif
m4b_e:  org m4b_o+(m4b_e-m4b_s)

; --- 3. st_line's and st_load's room (07ACh-0807h): the camera: both layers' scroll is the camera itself (world x = its x + 256,
; y + 36: layout A's window); the name row is the world's y / 8 modulo 64
        dw X31_st_line, m4c_e-m4c_s
m4c_o:  org X31_st_line
m4c_s:
m4_cam: ld hl,(cam_x)
        ld de,256
        add hl,de
        ld (camxw),hl
        ld (tmpw),hl            ; (cols_queue's: the back's)
        call m4c3
        ld (nxreg),de
        ld (nxreg+2),de
        ld hl,(cam_y)
        ld bc,36
        add hl,bc
        ld (camyw),hl
        ld a,h
        and 1
        ld h,a
        ld (M2_NYREG),hl
        ld (M2_NYREG+2),hl
        call m5_edg             ; (hw63) the edges of flights 3 and 5
        if V5_FLATE             ; the flight that the arcade makes two floors up, once the window comes near: from now on its columns
        ld a,(m5_late)          ; have it (m4_col), and the ring takes them again
        or a
        ret nz
        ld hl,(camyw)
        ld de,-(N3_LATE_Y+36+1)
        add hl,de
        ret c
        ld hl,(camxw)
        ld de,-N3_LATE_X
        add hl,de
        ret nc
        ld a,V5_FLATE-N3_LATE_C
        ld (m5_late),a
        ld hl,RING_F+((V9_FC_C0+2*N3_LATE_C)&63)
        ld b,2*N3_LATE_CN
m4c4:   ld (hl),0FFh
        inc hl
        djnz m4c4
        if ((V9_FC_C0+2*N3_LATE_C)&63)+2*N3_LATE_CN > 64
        error "msx/v9k/v9r5.asm: the late flight's columns cross the ring's end"
        endif
        endif
        ret
        if $ > X31_cell_send
        error "msx/v9k/v9r5.asm: piece 3 reaches cell_send"
        endif
m4c_e:  org m4c_o+(m4c_e-m4c_s)

; --- 4. obj_robo's room (0967h-09F0h): RoboCop. His hit's flash is the greens' copies (G_ON), weapon 3's torsos and its
; blast records of their own
        dw X31_obj_robo, m4d_e-m4d_s
m4d_o:  org X31_obj_robo
m4d_s:
m4_robo:
        ld a,(r_invul)          ; a new life's ticks: not drawn in every other picture (obj_robo)
        or a
        jr z,m4r0
        ld a,(V9_HOLD)          ; (jy8) but in its first one, which its window opens over for a second: always there, as the
        or a                    ; arcade's, whose blinking begins with the play
        jr nz,m4r0
        ld a,(v9_npic)
        rrca
        jp c,X31_orb_hurt
m4r0:   ld hl,(rx)
        ld de,(ry)
        call X31_anchor
        call X31_orb_hurt       ; A = his hit's count at the last picture
        call m4r_g
        jr nz,m4r8
        ld hl,(ay16)            ; high up (his jump from a press at its top): his pieces on the top HUD band's lines go
        ld de,-N3_TMAP_Y-64     ; through N3_TMAP into bank 1 (r4_grn sees to each piece's line and bank)
        add hl,de
        ld a,h
        and 80h
m4r8:   ld (G_ON),a
        ld a,(r_left)
        and 1
        ld c,a
        call m4r_d
        xor a
        ld (G_ON),a
        ret
m4r_g:  or a                    ; NZ, A 1 (G_ON): green. (nf8) The arcade takes one from the count for every part it draws of him: a whole body is
        ret z                   ; one, which the rules' count goes down by as well (r_hurt); his legs and his torso are two, and his gun's flash a
        ld c,a                  ; third: what they take more goes off here, so that a blow that throws him back is green for 8 ticks, one that does
        ld a,(r_body)           ; not for 4, and one that lands him on his feet within the 8 for what is left, two a tick (MAME n5kr)
        inc a
        jr nz,m4rg1
        ld a,(r_flh)
        and 1
        inc a
        ld b,a                  ; B = the parts past the first
        ld hl,r_hurt
        ld a,(hl)
        inc a
        cp c
        jr nz,m4rg1             ; (a hit in this very tick: the count is new)
        dec a
        sub b
        jr nc,m4rg0
        xor a
m4rg0:  ld (hl),a
        ld (hurt9),a
m4rg1:  ld a,1
        or a
        ret
m4r_d:  ld a,(r_body)
        cp 0FFh
        jp z,m4r_p              ; (piece 10)
        sub 01Eh
        ret c
        cp 02Ah
        ret nc
        add a,a
        add a,c
        ld de,08000h+P4_BODY
m4r_t:  ld l,a                  ; A = a place in the head's table DE
        ld h,0
m4r_u:
        add hl,hl
        add hl,de
        ld a,V5_HEAD
        call map8
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        jp X31_pic_rec
        if $ > X31_torsos
        error "msx/v9k/v9r5.asm: piece 4 reaches torsos"
        endif
m4d_e:  org m4d_o+(m4d_e-m4d_s)

; --- 5. obj_boom's, obj_crates' and obj_ed's room (0B0Dh-0B9Ch): list 4's explosions and HELP, the blank's part
        dw X31_obj_boom, m4e_e-m4e_s
m4e_o:  org X31_obj_boom
m4e_s:
m4_l4:  ld ix,EX5+(EX4_N-1)*EX4_L       ; the explosions $0E (msx/ram.inc EX5: the arcade's places; the last place in front)
        ld b,EX4_N
m4x1:   push bc
        ld a,(ix+0)
        dec a
        cp 6
        jr nc,m4x2
        ld l,a                  ; M4_EXPL + (f - 1) x 6
        add a,a
        add a,l
        add a,a
        ld l,a
        ld h,0
        ld de,M4_EXPL
        add hl,de
        ld a,(nsat)             ; (its first entry: before the flights or behind them, msx/v9k/v9mach5.asm h5_xb)
        push af
        push hl
        ld l,(ix+EX4_X)
        ld h,(ix+EX4_X+1)
        ld e,(ix+EX4_Y)
        ld d,(ix+EX4_Y+1)
        call m4_ae
        pop af
        call M5_XB
m4x2:   ld de,-EX4_L
        add ix,de
        pop bc
        djnz m4x1
        ld a,(h_rec)            ; HELP, while the hostage's block runs and asks for it (msx/v9k/v9draw.asm ds_help)
        inc a
        ret nz
        ld ix,H_BLK
        ld a,(ix+0)
        or a
        ret z
        ld a,(ix+en_type-en_on)
        cp 004h
        ret nz
        ld a,(ix+en_land-en_on)
        or a
        ret z
        ld hl,M4_HELP
        push hl
        ld l,(ix+en_x-en_on)
        ld h,(ix+en_x-en_on+1)
        ld e,(ix+en_y-en_on)
        ld d,(ix+en_y-en_on+1)
m4_aj:  call X31_anchor         ; (jumped to) HL, DE = a place; the number on the stack
        pop hl
        jp X31_ent_rec
m4_ae:  call X31_anchor         ; (called) the same, the number under the return
        pop hl
        ex (sp),hl
        jp X31_ent_rec
; (EQ1) m4_vi: v9_irq's VI that shows a new picture, the interrupts off, before the scrolls: what the picture changes. No bank mapped, the
; colours into the blank's runs in RAM, which line 227 writes (msx/v9k/v9r4.asm m4_vi says why)
m4_vi:  ld a,(m4_cnx)           ; the car's band as the picture's
        ld (car_on),a
        call m4_r13
        ld hl,m4_wpn            ; the HUD's top band: pen 8
        ld a,(hl)
        or a
        ret z
        ld (hl),0
        ld hl,M5_WPB
        ld de,SWRAM+M4_WPSWP
        ld bc,3
        ldir
m4_ret: ret
        if $ > X31_obj_bullets
        error "msx/v9k/v9r5.asm: piece 5 reaches obj_bullets"
        endif
m4e_e:  org m4e_o+(m4e_e-m4e_s)

; --- 6. obj_bullets' room (0B9Dh-0C0Ah): the enemies' bullets (its rules); the grenades wait for list 3 (m4_gren); the
; sniper's fireballs are the hook's
        dw X31_obj_bullets, m4f_e-m4f_s
m4f_o:  org X31_obj_bullets
m4f_s:
m4_bul: ld ix,eb_tab+(EB_N-1)*EB_LEN ; (nf8) from the last slot: a later bullet stands in front, as the arcade's (MAME n5q)
        ld b,EB_N
m4b1:   push bc
        ld a,(ix+0)
        or a
        jr z,m4b9
        cp 3
        jr z,m4b8
        cp 7
        jr nc,m4b8
        ld c,a
        ld a,(ix+12)            ; the spark, mirrored with its bullet (directions 5-8)
        or a
        jr z,m4b2
        ld a,c
        cp 6
        jr z,m4b2
        ld hl,M4_SPARK
        ld a,(ix+1)
        sub 5
        cp 4
        jr nc,m4b4
        inc hl
        jr m4b4
m4b2:   ld a,(ix+1)
        cp 16
        jr nc,m4b9
        ld l,a
        ld h,0
        ld de,P4_EBD_BASE
        add hl,de
        ld a,c
        cp 5
        jr nz,m4b4
        ld de,16
        add hl,de
m4b4:   push hl
        call X31_obu_flash      ; (nf8) its muzzle flash in front of it, as the arcade's (MAME n5n 3816)
        ld l,(ix+3)
        ld h,(ix+4)
        ld e,(ix+6)
        ld d,(ix+7)
        call m4_ae
m4b9:   ld de,-EB_LEN
        add ix,de
        pop bc
        djnz m4b1
        ret
m4b8:   call H4_EB
        jr m4b9
        if $ > X31_obu_flash
        error "msx/v9k/v9r5.asm: piece 6 reaches obu_flash"
        endif
m4f_e:  org m4f_o+(m4f_e-m4f_s)

; --- 7. obj_lmp's, obj_car's, car_vbl's and obj_lt's room (0C35h-0D39h): the crowd by the arcade's lists
        dw X31_obj_lmp, m4g_e-m4g_s
m4g_o:  org X31_obj_lmp
m4g_s:
m4_walk:                        ; the slots in use and shown: list 2's (the motorcycle $05, its wheels $06) into M4_L2, the
        ld hl,M4_L1+1           ; others into M4_L1, in the slots' order (the first in front), the hostage, and last the
        ld (m4_p1),hl           ; taker $03 (behind his hostage); the slabs' and clamps' blocks have en_on 0 (SB_ON)
        ld hl,M4_L2+1
        ld (m4_p2),hl
        xor a
        ld (M4_L1),a
        ld (M4_L2),a
        ld ix,sl_blk
        ld b,2
        call m4wk1
        ld ix,fo_blk
        ld b,5
        call m4wk1
        ld ix,XS_B2
        ld b,XS_N2
        call m4wk1
        ld ix,XS_BB
        ld b,XS_N2B
        call m4wk1
        ld ix,XS_B5             ; (nf5) its third run (msx/ram.inc)
        ld b,XS_N5
        call m4wk1
        ld a,(h_rec)
        inc a
        ld ix,H_BLK
        ld b,1
        ret nz
m4wk1:   ld a,(ix+0)
        or a
        jr z,m4wk9
        ld c,(ix+en_type-en_on)
        ld a,(ix+en_hid-en_on)
        or a
        ld a,c
        jr z,m4wk2
        cp 005h                 ; (hidden: the motorcycle hides itself from the V9958's sprites)
        jr nz,m4wk9
m4wk2:   cp 003h
        jr z,m4wk9
        cp 005h
        jr z,m4wk3
        cp 006h
        jr z,m4wk3
        ld hl,M4_L1
        inc (hl)
        ld hl,(m4_p1)
        call m4wk4
        ld (m4_p1),hl
        jr m4wk9
m4wk3:   ld hl,M4_L2
        ld a,(hl)
        cp 8
        jr nc,m4wk9
        inc (hl)
        ld hl,(m4_p2)
        call m4wk4
        ld (m4_p2),hl
m4wk9:   ld de,SL_LEN
        add ix,de
        djnz m4wk1
        ret
m4wk4:   push ix
        pop de
        ld (hl),e
        inc hl
        ld (hl),d
        inc hl
        ret

m4_two: ld c,006h               ; list 2: the wheels, then the motorcycles
        call m4t1
        ld c,005h
m4t1:   ld hl,M4_L2
        ld b,(hl)
        inc b
        jr m4t4
m4t2:   inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        push de
        pop ix
        ld a,(ix+en_type-en_on)
        cp c
        jr nz,m4t4
        push hl
        push bc
        call X31_os_vis
        pop bc
        pop hl
m4t4:   djnz m4t2
        ret

; (jy8) m4_one's: IX a man of list 1, HL his pointer's second byte there. Drawn, unless he is dead and one before him in the list is
; the same picture at the same place (two that one blow killed): nothing of him would show, and he would take 4 of the line's 16 sprites
m4_vis: ld a,(ix+en_dead-en_on)
        or a
m4v0:   jp z,X31_os_vis
        dec l                   ; (the list lies in one page)
        ld de,M4_L1+1
m4v1:   ld a,e
        cp l
        jr z,m4v0               ; he himself: none before him
        ld a,(de)
        ld c,a
        inc e
        ld a,(de)
        ld b,a                  ; BC = one before him
        inc e
        push hl
        push de
        push ix
        pop hl
        inc hl
        inc bc
        ld d,en_face-en_type+1  ; the type, the place, the frame, the facing
        call m4v3
        jr nz,m4v2
        ld de,en_pal-en_face-1
        add hl,de
        ld a,c
        add a,e
        ld c,a
        adc a,b
        sub c
        ld b,a
        ld d,en_f1e-en_pal+1    ; the palette, the flash, the kind
        call m4v3
m4v2:   pop de
        pop hl
        jr nz,m4v1
        ret
m4v3:   ld a,(bc)
        cp (hl)
        ret nz
        inc bc
        inc hl
        dec d
        jr nz,m4v3
        ret
        if ((M4_L1 & 0FF00h) != ((M4_L1+48) & 0FF00h)) | (en_type != en_on+1)
        error "msx/v9k/v9r5.asm: m4_vis reads M4_L1 in one page, and a slot's type right after its first byte"
        endif
        if $ > X31_lt_cnt
        error "msx/v9k/v9r5.asm: piece 7 reaches lt_cnt"
        endif
m4g_e:  org m4g_o+(m4g_e-m4g_s)

; --- 7b. lt_cnt's room (0D3Ah-0D51h; EQ1: nothing calls it here, the blank's runs are always the table's eight)
        dw X31_lt_cnt, m4gb_e-m4gb_s
m4gb_o: org X31_lt_cnt
m4gb_s:
m4_r13: ld hl,M5_R13            ; (m4_vi's; the interrupts off) R#13, right after the VI and only when it changes: layer A in the sprites' bank
        ld a,(hl)               ; with the roof's crate, in the greens' with the crane's cab in its flash
        inc hl                  ; (msx/v9k/v9boss5r.asm c5_r13s)
        cp (hl)
        ret z
        ld (hl),a
        ld a,13
        out (V9_SEL),a
        ld a,(hl)
        out (V9_REG),a
        ret
        if $ > X31_lt_vbl
        error "msx/v9k/v9r5.asm: piece 7b reaches lt_vbl"
        endif
m4gb_e: org m4gb_o+(m4gb_e-m4gb_s)

; --- 8. lt_vbl's room (0D52h-0DBFh): the police car $19, the grenades
        dw X31_lt_vbl, m4h_e-m4h_s
m4h_o:  org X31_lt_vbl
m4h_s:
m4_car: call m4_cvis            ; the car at (295, 991) as sprites, its roof light's phase by its frame (an_update's ticks);
        ret z                   ; its band's colours from line V9_BL_CAR on while the window reaches it
        ld a,(an_phase)
        and 3
        ld l,a
        ld h,0
        ld de,P4_CAR_BASE
        add hl,de
        push hl
        ld hl,295
        ld de,991
        jp m4_aj
m4_gren:                        ; list 3: the grenades (a bullet's +1 16-19, at its y + 7: obj_bullets)
        ld ix,eb_tab
        ld b,EB_N
m4n1:   push bc
        ld a,(ix+0)
        or a
        jr z,m4n9
        ld c,a
        ld a,(ix+1)
        sub 16
        cp 4
        jr nc,m4n9
        ld l,a
        ld a,(ix+12)            ; (a spark: m4_bul's)
        or a
        jr z,m4n2
        ld a,c
        cp 6
        jr nz,m4n9
m4n2:   ld h,0
        ld de,P4_GR_BASE
        add hl,de
        push hl
        ld l,(ix+6)
        ld h,(ix+7)
        ld de,7
        add hl,de
        ex de,hl
        ld l,(ix+3)
        ld h,(ix+4)
        call m4_ae
m4n9:   ld de,EB_LEN
        add ix,de
        pop bc
        djnz m4n1
        ret
        if $ > X31_obj_shots
        error "msx/v9k/v9r5.asm: piece 8 reaches obj_shots"
        endif
m4h_e:  org m4h_o+(m4h_e-m4h_s)

; --- 9. scn_check's and ov_tab16's room (0F19h-0F9Bh): the scene by the camera, the HUD's stretch
        dw X31_scn_check, m4i_e-m4i_s
m4i_o:  org X31_scn_check
m4i_s:
m4_scn: ld a,(M4_AR)            ; the scene: the last one by the roof's switch, else the last one of the table (SCNBUF: 80 bytes a
        or a                    ; scene, its key first: dw x, db y) with camxw >= x and (camyw - 292) / 4 < y (255: at any height)
        ld c,V5_NSCN-1
        jr nz,m4s2
        ld hl,(camyw)
        ld de,-292
        add hl,de
        srl h
        rr l
        srl h
        rr l
        ld b,l                  ; B = the height's key
        ld de,(camxw)
        ld c,0                  ; (scene 0 is everybody's)
        ld hl,SCNBUF+80
        ld a,1
m4s7:   cp V5_NSCN
        jr nc,m4s2
        push af
        push hl
        ld a,e
        sub (hl)
        inc hl
        ld a,d
        sbc a,(hl)
        inc hl
        jr c,m4s9
        ld a,(hl)
        inc a
        jr z,m4s8
        ld a,b
        cp (hl)
        jr nc,m4s9
m4s8:   pop hl
        pop af
        ld c,a
        push af
        push hl
m4s9:   pop hl
        ld a,80
        add a,l
        ld l,a
        jr nc,m4s10
        inc h
m4s10:  pop af
        inc a
        jr m4s7
m4s2:   ld a,(X31_scn_cur)
        cp c
        jr z,m4s3
        ld a,c
        ld (X31_scn_cur),a
        add a,a                 ; its record: 80 bytes a scene
        add a,a
        add a,a
        add a,a
        ld l,a
        add a,a
        add a,a
        add a,l
        add a,SCNBUF & 0FFh
        ld l,a
        adc a,SCNBUF/256
        sub l
        ld h,a
        ld (X31_scn_ptr),hl
        ld a,1                  ; (with bank 0's entries 14 and 15 under the HUD's top group: m5_sce, in scn_apply's place)
        ld (X31_scn_pend),a
m4s3:   ld de,(camxw)           ; the HUD's stretch by the camera's x: A the floors, B the roof (its ground is line 188's)
        ld c,0
        ld hl,V5_HROOF-1
        or a
        sbc hl,de
        jr nc,m4s6
        inc c
m4s6:   ld hl,r4_hud35
        jp m4_f35
        if $ > X31_scn_apply
        error "msx/v9k/v9r5.asm: piece 9 reaches scn_apply"
        endif
m4i_e:  org m4i_o+(m4i_e-m4i_s)

; --- 10. the overlay code's room (0FD7h-13FFh)
        dw X31_ov_cls, m4j_e-m4j_s
m4j_o:  org X31_ov_cls
m4j_s:  jp m4_obj               ; M4_JT (msx/v9k/v9ram4.inc): M4_OBJ, M4_OBJG, for the hooks
        jp m4_objg
m4r_p:  ld a,(r_legs)           ; RoboCop in two parts; C = his facing
        sub 00Ah
        ret c
        cp 00Bh
        ret nc
        ld b,a                  ; B = his legs
        ld a,(r_torso)
        ld hl,X31_torsos
        ld de,9*256
m4r2:   cp (hl)
        jr z,m4r3
        inc hl
        inc e
        dec d
        jr nz,m4r2
        ret
m4r3:   ld a,(wp_cur)           ; weapon 3, its gun torsos (0-4, the table's 1-5): the records with the rifle, the blast in
        cp 3                    ; front of them while his gun's flash shows
        jr nz,m4r5
        ld a,e
        dec a
        cp 5
        jr nc,m4r5
        ld e,a
        ld a,(r_flh)
        rrca
        jr nc,m4r4
        push bc
        push de
        ld hl,m4_lift
        ld c,b
        ld b,0
        add hl,bc
        ld c,(hl)
        ld hl,(ay16)
        push hl
        add hl,bc
        ld (ay16),hl
        ld d,0
        ld hl,M4_BLAST
        add hl,de
        call X31_ent_rec
        pop hl
        ld (ay16),hl
        pop de
        pop bc
m4r4:   ld a,b                  ; ((legs x 5 + torso) x 2 + left
        add a,a
        add a,a
        add a,b
        add a,e
        add a,a
        add a,c
        ld de,M4_ROBO3
        ld l,a
        ld h,0
        add hl,de
        jp X31_ent_rec
m4r5:   ld a,e                  ; (hw63p) a punch ($15-$17, the table's 6-8) while he aims up: the arcade's legs are together then
        cp 6                    ; (player_walk_anim $18FF4 asks for the aim first: $12; under a gun that points up the records have
        jr c,m4r9               ; them), and the torso stands a line lower on the walk's phases with bit 1 (player_bob $19060): the
        ld a,(r_aim)            ; records at "left", which the aim up never is (tools/v9k/nf3/nf3_sprites.py UP_PUNCH). In the air his
        or a                    ; legs stay ($14: B 10)
        jr nz,m4r9
        ld a,b
        cp 8
        jr nc,m4r9
        and 2
        rrca
        ld c,a
        ld b,8
m4r9:   ld a,b                  ; ((legs x 9 + torso) x 2 + flash) x 2 + left
        add a,a
        add a,a
        add a,a
        add a,b
        add a,e
        add a,a
        ld l,a
        ld a,(r_flh)
        and 1
        or l
        ld l,a
        ld h,0
        add hl,hl
        ld a,l
        or c
        ld l,a
        ld de,08000h+P4_ROBO
        jp m4r_u
        include "T5_m4_lift.inc"

m4_one:                         ; list 1: the enemies, the hostage, the man that arrests, the taker
        ld hl,M4_L1
        ld b,(hl)
        inc b
        jr m4o3
m4o2:   inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        push hl
        push bc
        push de
        pop ix
        call m4_vis
        pop bc
        pop hl
m4o3:   djnz m4o2
        ld ix,sl_blk            ; the taker: the logic hides him (msx/far6.asm tk_first); his hit's flash two ticks from the
        ld a,(ix+0)             ; latch tk_fl (msx/v9k/v9draw.asm ds_tk)
        or a
        ret z
        ld a,(ix+en_type-en_on)
        cp 003h
        ret nz
        ld hl,tk_fl
        ld a,(hl)
        or a
        jr z,m4k1
        ld (hl),0
        ld a,(cr_tk)
        add a,2
        ld (m4_tkt),a
        ld a,1
        ld (m4_tkf),a
m4k1:   ld a,(m4_tkf)
        or a
        jr z,m4k3
        ld a,(cr_tk)
        ld b,a
        ld a,(m4_tkt)
        sub b
        dec a
        cp 2
        ld a,1
        jr c,m4k3
        xor a
        ld (m4_tkf),a
m4k3:   ld c,(ix+en_flash-en_on)
        push bc
        ld (ix+en_flash-en_on),a
        call X31_os_vis
        pop bc
        ld (ix+en_flash-en_on),c
        ret

m4_cvis:                        ; NZ, (m4_cnx) 1: the window reaches the police car: from the street, the camera's x under 336 (the
        ld hl,(camxw)           ; second floor's camera is over its x too)
        ld de,-(295+41)
        add hl,de
        ld a,(camyw+1)
        jr nc,m4cv1
        xor a
m4cv1:  cp 3
        ccf
        sbc a,a
        and 1
        ld (m4_cnx),a
        ret

m4c3:   ld a,l                  ; HL = a scroll: E = its low 3 bits, D = its next 6
        and 7
        ld e,a
        srl h
        rr l
        srl h
        rr l
        srl h
        rr l
        ld a,l
        and 3Fh
        ld d,a
        ret

; a column's names, from the tile maps (tools/v9k/nf3: 16 x 16 tiles of four names): cq_all's place past the queue's entry byte,
; the entry's data on the stack. Both layers: 96 columns of 32 tiles, a byte each, in the ring's own order (tile row r = name rows
; 2 r and 2 r + 1 = the world's y / 16 modulo 32); a tile's names: the left two, then the right two
m4_col: ld a,(cqd)
        ld c,a                  ; C = the column, from its layer's first
        srl a
        ld l,a
        ld a,(cqf)
        or a
        jr nz,m4co1
        if V5_FLATE
        ld a,(m5_late)          ; layer A's: the late flight's columns once it is there (m4_cam)
        or a
        jr z,m4co7
        ld h,a
        ld a,l
        sub N3_LATE_C
        cp N3_LATE_CN
        jr nc,m4co7
        ld a,l
        add a,h
        ld l,a
        jr m4co5
        endif
m4co7:  ld a,l                  ; past its last flight the columns are empty, as the last one kept
        cp V5_FCOL
        jr c,m4co5
        ld l,V5_FCOL-1
m4co5:  ld de,V5_FMAP_A
        call m4co6
        ld de,V5_FTIL_A
        ld a,V5_FMAP_B
        jr m4co4
m4co6:  ld h,0                  ; HL = DE + 32 x L
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,de
        ret
m4co1:  ld de,V5_BMAP_A
        call m4co6
        ld de,V5_BTIL_A
        ld a,V5_BMAP_B
m4co4:  call map8               ; (cols_queue's IX kept)
        push de
        push bc
        ld de,CELLBUF           ; its 32 tiles into CELLBUF: H4_COL may change them
        ld bc,32
        ldir
        pop bc
        push bc
        call H4_COL
        pop bc
        pop hl
        ld a,c
        and 1
        add a,a
        add a,a
        ld c,a
        ld b,0
        add hl,bc
        ld (m4co3+1),hl
        ld hl,CELLBUF
        pop de
        ld b,32
m4co2:  push bc
        ld c,(hl)
        inc l
        push hl
        ld l,c
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
m4co3:  ld bc,0
        add hl,bc
        ldi
        ldi
        ldi
        ldi
        pop hl
        pop bc
        djnz m4co2
        jp X31_cq_have

m4_csend:                       ; cell_send ((tmpw) = a cell's id x 4 + flips, (dsth):DE its place) for the CPU's uploads
        ld hl,(tmpw)            ; of map 4's: an own cell (4096 on) comes from its segment, 16 bytes a turn
        ld a,h
        sub 40h
        jp c,X31_cell_send
        push de
        ld h,a
        ld a,l
        and 3
        ld (flipk),a
        srl h
        rr l
        srl h
        rr l                    ; HL = its number: segment by 127s
        ld de,127
        ld bc,m4_segs
m4cs1:  or a
        sbc hl,de
        jr c,m4cs2
        inc bc
        jr m4cs1
m4cs2:  add hl,de
        ld h,l
        ld l,0
        srl h
        rr l
        ld de,R4_WIN
        add hl,de
        ld a,(bc)
        ld de,CELLBUF
        ld b,16                 ; (8 bytes at a time: as m4_cut)
m4cs3:  push bc
        push af
        ld bc,8
        di
        call M4W1
        ei
        pop af
        pop bc
        djnz m4cs3
        ld hl,CELLBUF
        jp X31_cu_y0-18         ; (cell_send past its blob's bank: DE from the stack)
m4_wpx: ld hl,m4_scr            ; (after the HUD) STAGE CLEAR gone from this picture: its entries back in its blank
        ld c,(hl)
        ld (hl),0
        ld a,(wp_cur)           ; weapon 3's icon: its left half; its lilac in the top band's pen 8 from the blank that shows
        sub 3                   ; this picture on (m4_vi), the others' grey again with another weapon's
        ld hl,m4_wpk
        jr z,m4wx1
        ld (hl),0               ; (block 0's part-1 cell is not the icon's any more)
        ld a,1
m4wx1:  xor 1
        ld b,a
        ld hl,m4_wpc
        cp (hl)
        jr z,m4wx2
        ld (hl),a
        inc a
        or c
        ld c,a
m4wx2:  ld a,c
        or a
        jr z,m4wx3
        push bc
        ld hl,r4_wpv35          ; (EQ1) their colours ready in RAM, then m4_wpn
        call m4_f35
        pop bc
m4wx3:  ld a,b
        or a
        ret z
        ld hl,r4_wpx35
        jp m4_f35
        if $ != M5_CUT
        error "msx/v9k/v9r5.asm: m4_cut off msx/v9k/v9ram5.inc's M5_CUT"
        endif
m4_cut: ld hl,CMDB              ; (m4_cu's end) the command; the write mask 00FFh (R4_WM: the slots are in layer A's half); the
        ld a,32                 ; interrupts' state kept (the closings' and set-ups' callers hold them off). Seven registers at a
m4cut1: ld d,a                  ; time: a band's colours come a line late when its interrupt waits over 0.36 line (all 21: 0.6, 11:
        ld a,i                  ; 0.47, once in some 1,000 frames; step jy7's probe, tools/v9k/jy7/j7late.tcl)
        push af
        di
        ld a,d
        out (V9_SEL),a
        ld bc,7*256+V9_REG
        otir
        pop af
        jp po,m4cut2
        ei
m4cut2: ld a,d
        add a,7
        cp 32+21
        jr nz,m4cut1
        ret
m4_objg:
        ld a,1
        ld (G_ON),a
        call m4_obj
        xor a
        ld (G_ON),a
        ret
m4_obj: push bc
        jp m4_aj
m4_w:   call m4_pic             ; jt_pic's: the picture; out of the play (the round's first one, a new life's, the flow's)
        ld a,(V9_HOLD)          ; the screens' changes (msx/v9k/v9shut4.asm sh_pic)
        ld hl,flow
        or (hl)
        ret z
        ld hl,FAR_AT
        ld a,FAR37_BANK
        jp fx_far
m4_segs: db R4_CSEG0, R4_CSEG1, R4_CSEG2, R4_CSEG3, R4_CSEG4, R5_CSEG5, R5_CSEG6
m4_endh:                        ; the list is whole. The flights are layer A's: the arcade draws them in its list 4, over everybody but the
        call H4_END             ; slabs, the clamps and some explosions (build/archive/nf1/arcade.md 3). The entries from m5_bh on stand
        ld a,(M4_AR)            ; behind layer A (bit 5 of an entry's last byte); none on the roof, where A is the cab's
        or a
        ret nz
        ld a,(m5_bh)
        jp M5_BHD               ; (msx/v9k/v9mach5.asm h5_bhd)
m4_hfx:                         ; (m4_hudc) A = FAR34's bank, HL = its HUD's entry. The plain HUD (not STAGE CLEAR's) goes a shorter way
        push hl                 ; (msx/v9k/v9hud4q.asm): no input changed since the last picture: its part of the table and the
        ld a,l                  ; lines' counts copied; a change: r4_hudq first
        cp 0+(FAR_AT+21)&255
        jr nz,m4hf3
        ld a,(hud_ok)
        or a
        jr z,m4hf3
        ld a,(m4_hok)
        or a
        jr z,m4hf2
        ld hl,v9hsig            ; hud_build's inputs against its last build's
        ld de,HSIG
        ld b,V9HSIG_N
m4hf1:  ld c,(hl)
        inc hl
        ld a,(hl)
        inc hl
        push hl
        ld h,a
        ld l,c
        ld a,(de)
        cp (hl)
        pop hl
        jr nz,m4hf2
        inc e
        djnz m4hf1
m4hf4:  pop hl
        ld a,(hud_n)
        ld (nsat),a
        add a,a
        add a,a
        ld c,a
        ld b,0
        ld hl,HSAT
        ld de,SATBUF
        ldir                    ; (POWER is always there: never 0)
        ld hl,HLINE
        ld de,LINECNT
        ld bc,212
        ldir
        ret
m4hf2:  ld hl,r4_hudq37
        ld a,FAR37_BANK
        call fx_far
        jr nc,m4hf4
m4hf3:  ld hl,m4_hok            ; FAR34's way: HSAT is no base for it with the digit blocks in it (built again)
        ld a,(hl)
        ld (hl),0
        or a
        jr z,m4hf5
        xor a
        ld (hud_ok),a
m4hf5:  pop hl
        ld a,FAR34_BANK
        jp fx_far
m4j_x:
        if (HSIG & 255) > 255-V9HSIG_N
        error "msx/v9k/v9r5.asm: m4_hfx reads HSIG in one page"
        endif
        if $ > M4_R6B
        error "msx/v9k/v9r5.asm: piece 10 reaches jy6's room"
        endif
        if X31_ov_cls != M4_JT
        error "msx/v9k/v9r5.asm: M4_JT off msx/v9k/v9ram4.inc"
        endif
m4j_e:  org m4j_o+(m4j_e-m4j_s)

; --- 11. M2JT: the places the sites of map 4's set name (tools/v9k/m2d/v9mt.py), and put_s2's room (15F7h-1624h)
        dw M2JT, m4k_e-m4k_s
m4k_o:  org M2JT
m4k_s:  jp m4_put
        jp X31_m2_om8
        jp m4_scn
        jp X31_put_raw2
        jp m4_wadr
        jp X31_cq_set2
        jp X31_scroll_w2
        jp m4_cam
        jp X31_sat_close
m4k_e:  org m4k_o+(m4k_e-m4k_s)
        dw X31_put_s2, m4l_e-m4l_s
m4l_o:  org X31_put_s2
m4l_s:
m4_put: push af                 ; A = the slot, D = 2, 3 (bit 12), 6 (bit 14: bank 1) or 7 (both: bank 0)
        ld a,(G_ON)
        or a
        jr nz,m4pu2
m4pu1:   ld a,d
        cp 6
        jr c,m4pu0
        ld a,7
        sub d
        ld d,a
m4pu0:  pop af
        jp X31_put_s
m4pu2:   pop af                  ; a hit's flash: the cell's green copy, in bank 2 (CY: none, the piece as it is)
        push bc
        push de
        ld c,a
        ld e,b                  ; (fx_far spends B)
        ld hl,r4_grn35
        call m4_f35
        pop de
        pop bc
        push af
        jr c,m4pu1
        pop af
        ld hl,(m4_gd)           ; (its bank: 2, or 1 for M4_TMAP's)
        ld d,l
        jp X31_put_s
        if $ > X31_m2_om8
        error "msx/v9k/v9r5.asm: piece 11 reaches m2_om8"
        endif
m4l_e:  org m4l_o+(m4l_e-m4l_s)
        dw X31_wadr2, m4m_e-m4m_s
m4m_o:  org X31_wadr2
m4m_s:
m4_wadr:                        ; cell_vram's wadr: at a HUD cell's first row (HL = CELLBUF) its bank and pens (FAR35)
        push af
        ld a,l
        or a
        jr nz,m4wd1
        ld a,h
        cp CELLBUF/256
        jr nz,m4wd1
        push bc
        push hl
        ld hl,r4_cell35
        call m4_f35
        pop hl
        pop bc
m4wd1:  pop af
        jp X31_wadr
m4_wxo:                         ; (EQ1) wadr_x (msx/v9k/v9r.asm) when it finds the interrupts off. In the frame's blank that is a sound's refill (msx/
        in a,(V9_INT)           ; sound.asm rfi_on) under the V9990's frame and a V9958 interrupt after it: V9_GATE sent it back with the
        and 2                   ; interrupts off, it waits for the refill's end, and with it the V9990's line 227 (the frame's colours) waited for
        jr z,m4wo1              ; the last name of the columns: two of 64 rows, 40 lines (round 1's: 27 rows), so that test ROM 59 wrote them from
        ld a,(V9_BUSY)          ; line 248 on, in the upper border or the picture's first lines. Now each row of a column looks for it: at most
        or a                    ; 20 us late. (V9_BUSY 0: a set-up's columns, the display off)
        jr z,m4wo1
        push bc
        push de
        push hl
        call X31_v9_irq         ; (its line's part: the frame's flag is down since this blank's start)
        pop hl
        pop de
        pop bc
m4wo1:  pop af
        jp X31_wadr_i
        if $ > X31_scroll_w2
        error "msx/v9k/v9r5.asm: m4_wadr and m4_wxo reach scroll_w2"
        endif
m4m_e:  org m4m_o+(m4m_e-m4m_s)

; --- 12. the quick HUD's loops (msx/v9k/v9hud4q.asm), past the last key
        dw M4_HR, m4hq_e-m4hq_s
m4hq_o:  org M4_HR
m4hq_s:
m4_hcm: ld a,(ix+0)             ; B = the blocks left, C = this block's number, DE -> its HUDL entry, IX -> its place in HUDG: the next
        add a,HUDG&255          ; block whose characters have changed, HUDL written: NZ, C = its number + 1 (B, DE, IX: go on
        ld l,a                  ; with B - 1). Z: none left
        ld a,HUDG/256
        adc a,0
        ld h,a
        push bc
        ld bc,2                 ; B = the differences, C = the rows
m4hc1:  ld a,(de)
        xor (hl)
        or b
        ld b,a
        ld a,(hl)
        ld (de),a
        inc hl
        inc de
        ld a,(de)
        xor (hl)
        or b
        ld b,a
        ld a,(hl)
        ld (de),a
        inc hl
        inc de
        ld a,l
        add a,30
        ld l,a
        jr nc,m4hc2
        inc h
m4hc2:  dec c
        jr nz,m4hc1
        ld a,b
        pop bc
        inc ix
        inc c
        or a
        ret nz
        djnz m4_hcm
        ret
m4_hqi: ld bc,4                 ; HL = 8 rows of 4 bytes, DE = a quarter of CELLBUF (its place) (BC spent)
        ldir                    ; (jy9: 3 bytes less than four ldi: the keys grew by RoboCop's crouched legs in a claw)
        ld a,e
        add a,4
        ld e,a
        and 038h
        jr nz,m4_hqi
        ret
m4_hup: ld hl,CELLBUF           ; 16 rows of 8 bytes at 3:DE, 128 apart (FAR30's cell_vram)
        ld b,16
m4hu1:  push bc
        ld a,3
        call X31_wadr
        ld bc,8*256+V9_VRAM
        otir
        ld a,e
        add a,128
        ld e,a
        jr nc,m4hu2
        inc d
m4hu2:  pop bc
        djnz m4hu1
        ret
m4_hpt: ld hl,HSAT+1            ; C = the first slot of a block's shown pair: its entries there (bit 0 the part)
        ld b,2*V9_NBLK          ; (HSAT's room)
m4hp1:  ld a,(hl)
        xor c
        cp 4
        jr nc,m4hp2
        and 1
        or c
        ld (hl),a
m4hp2:  inc hl
        inc hl
        inc hl
        inc hl
        djnz m4hp1
        ret
m4hq_x:
        if (m4_hcm != M4_HCM) | (m4_hqi != M4_HQI) | (m4_hup != M4_HUP) | (m4_hpt != M4_HPT) | (m4hq_x != M4_HRE)
        error "msx/v9k/v9r5.asm: the quick HUD's loops off msx/v9k/v9ram4.inc"
        endif
        if (M4_HRE > G_RAM) | (KEYMAP+P4_NKEY > M4_HR) | (V9_HUD_SLOT0 & 3)
        error "msx/v9k/v9r5.asm: the quick HUD's loops meet the keys or the hit flash's bytes, or the HUD's slots are not in fours"
        endif
m4hq_e:  org m4hq_o+(m4hq_e-m4hq_s)

; --- 14. (hw63) the edges of flights 3 and 5. The arcade makes a flight when its trigger comes into the window (the spawner $27BC), 80
; dots off its middle, and the box is 88 wide each way: flight 3 (x 272-447) comes with the camera at x 439 or less on the floor y 880,
; flight 5 (x 784-959) with it at 535 or more, and until then the window shows nothing of the 8 dots that reach past the trigger. In
; layer A they came in as the camera did, 3 to 4 ticks before. So the one column of names with those dots is empty until then, and in the
; picture of that very tick the ring takes it again, whole. Both come once a round: no flight goes while a way leads back to it. What
; the arcade shows there until then is the wall
M5_EC3:    equ (440-256)/8         ; the columns, from layer A's first
M5_EC5:    equ (784-256)/8
M5_ECX:    equ 255-M5_EC3          ; (m5_ec + M5_EC3: no column)
M5_ET3:    equ 42                  ; the map's tiles (tests/test_hw63d.py: against the arcade's twins of the hidden cells): y 736-751,
M5_ET5:    equ 27+256*128          ;   y 592-607 and 608-623,
M5_ET5C:   equ 6                   ;   y 624-639
        dw M5_ED, m4u_e-m4u_s
m4u_o:  org M5_ED
m4u_s:
m5_edg: ld a,(m5_ec)            ; (m4_cam: this picture's camera is known)
        or a
        ret m                   ; both are there
        ld hl,(camxw)
        jr nz,m5e1
        ld a,(camyw+1)          ; (the street's camera goes to x 256 too, y 752)
        cp 3
        ret nc
        ld de,-440
        add hl,de
        ret c
        ld a,M5_EC5-M5_EC3
        ld hl,RING_F+((V9_FC_C0+M5_EC3)&63)
        jr m5e2
m5e1:   ld de,-535
        add hl,de
        ret nc
        ld a,M5_ECX
        ld hl,RING_F+((V9_FC_C0+M5_EC5)&63)
m5e2:   ld (m5_ec),a
        ld (hl),0FFh            ; the ring takes the column again, with this picture (cols_queue looks though the camera's column
        ld a,1                  ; may be the last picture's)
        ld (X31_cq_more),a
        ret
m5_col: ld a,(cqf)              ; H4_COL: C = a column of layer A (cqf 0) or B (80h), CELLBUF its 32 tiles
        or a
        jr nz,m5c2
        ld a,(m5_ec)
        add a,M5_EC3
        xor c
        ret nz
        ld hl,CELLBUF+592/16-32 ; the flight's rows, y 592-751 (flight 2, in flight 3's columns, has nothing up there)
        ld b,160/16
m5c1:   ld (hl),a
        inc l
        djnz m5c1
        ret
m5c2:   ld a,c                  ; layer B: the wall behind the two strips. The map has it empty (no camera of its maker saw past the
        cp M5_EC3               ; flights): tiles that it has elsewhere with these very halves, the right one and the left ones
        jr nz,m5c3
        ld a,M5_ET3
        ld (CELLBUF+736/16-32),a
        ret
m5c3:   cp M5_EC5
        ret nz
        ld hl,M5_ET5
        ld (CELLBUF+592/16-32),hl
        ld a,M5_ET5C
        ld (CELLBUF+624/16-32),a
        ret
        if $ > M5_EDE
        error "msx/v9k/v9r5.asm: piece 14 passes its room"
        endif
        if (M5_ECX < 128) | (M5_EC5-M5_EC3 > 127) | (M5_EC5 <= M5_EC3)
        error "msx/v9k/v9r5.asm: m5_ec's three values"
        endif
m4u_e:  org m4u_o+(m4u_e-m4u_s)

; --- 13. the hooks' table
        dw H4_TAB, m4o_e-m4o_s
m4o_o:  org H4_TAB
m4o_s:
        ret
        nop
        nop
        ds H4_COL-H4_TAB-3, 0C9h
        jp m5_col               ; (hw63) H4_COL
        ds 3*H4_N-(H4_COL-H4_TAB)-3, 0C9h
m4o_e:  org m4o_o+(m4o_e-m4o_s)

; --- 13. the calls into them
        dw X31_jt_pic+1, 2, m4_w
        dw X31_jt_cam+1, 2, m4_cam
        dw X31_jt_cs+1, 2, m4_csend
        dw X31_cq4+13, m4q_e-m4q_s
m4q_o:  org X31_cq4+13
m4q_s:  jp m4_col
m4q_e:  org m4q_o+(m4q_e-m4q_s)
        dw X31_vq_s-9, 2, m4_vi         ; (EQ1; v9_irq's calls at a new picture's VI: lt_cnt's,
        dw X31_vq_s-2, 2, m5_sce        ;   scn_apply's; tests/test_eq1m.py knows the places)
        dw X31_jt_sap+1, 2, m5_sce      ; (the set-up's: ovf_round)
        dw X31_wadr_x+3+1, 2, m4_wxo    ; (EQ1; wadr_x's jp po,wx_off)
        dw X31_vqt2+3+1, 2, m4_ret      ; (car_vbl's call)
        dw X31_vqt2+6+1, 2, H4_VBL      ; (lt_vbl's)
        dw X31_vqt2+9+1, 2, m4_ret      ; (ovr_write's)
        dw X31_cq_set2+1, 2, m4_cam
        dw X31_pic_rec+4, 3             ; (no object's marks: om_mark's call)
        db 0, 0, 0
        dw 0
        if X31_cq4+13 != 02AEh
        error "msx/v9k/v9r5.asm: cols_queue's code moved (m4_col's place)"
        endif
