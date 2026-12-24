; msx/v9k/v9r4.asm (jy4, 2026-12-18; included by msx/v9k/v9map4.asm, FAR35): map 4's page 0. On map 4 the picture runs
; from a 16 KB segment of its own (R4_SEG): a copy of the renderer's (V9_SEG: msx/v9k/v9r.asm, v9ovf.asm, map 4's sites and
; tables) with these pieces laid over the parts that only the other maps use. The renderer's own copy is never changed:
; maps 1 and 2 and the bonus round run the bytes they always ran. Each piece: where it goes, its length, its bytes (r4_ovl;
; msx/v9k/v9map4.asm r4_set copies them). Labels with X31_ are msx/v9k/v9r.asm's, at their places.
; (om2, om2b, 2026-12-22) Map 5's too (round 7, the OMNI headquarters), built into its own bank with V9R7 1 (msx/v9k/v9map7.asm, FAR45): the
; two rounds scroll alike. What round 7 has otherwise stands under V9R7: its scenes and its boss's place in the camera's and the columns' pieces, the
; shots', the flash's and the copies' rules of round 5 (msx/v9k/v9r5.asm), the flights' covering cells and its own objects by the hooks
; (msx/v9k/v9mach7.asm); round 4's bytes are the same as without it.
;
; The picture (m4_pic) front to back: the HUD; list 4 (the explosions, HELP, the presses, the slabs); his shots; the bullets;
; RoboCop; the lift; list 3 (the grenades, the rollers, the vehicles and their riders); list 2 (the motorcycles, the arms);
; list 1 (the enemies, the magnets, the claws, the car); the solids. The entries that other steps fill are the hooks' table
; H4_TAB (msx/v9k/v9ram.inc): each a RET until its owner writes a JP over it.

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
        error "msx/v9k/v9r4.asm: the HUD's call off v9_pic's place"
        endif
        call m4_wpx             ; weapon 3's icon
        call m4_walk            ; the crowd's slots by their list
        call H4_TXT
        call m4_l4              ; list 4: the explosions and HELP in front of the presses and the slabs (MAME: step jy6's
        call H4_L4              ; measure)
        call X31_obj_shots      ; his shots
        call H4_SH
        ld a,(nsat)             ; the bullets' entries, marked for the crowd gate
        ld (g_ebs),a
        call m4_bul
        ld a,(nsat)
        ld (g_ebe),a
        if V9R7
        call m4_spk             ; his punch's or his shot's spark
        else
        call X31_obj_spark      ; his punch's spark
        endif
        or a
        call H4_ROB             ; CY: drawn by the hook (held by a claw)
        call nc,m4_robo
        call H4_LIFT
        call m4_gren            ; list 3: the grenades, then the rollers, the vehicles
        call H4_L3
        if V9R7 = 0
        call m4_two             ; list 2: the motorcycles, the arms
        call H4_L2
        endif
        call m4_one             ; list 1: the enemies and the hostage, the magnets, the claws, the car
        call H4_L1
        call m4_car
        ld hl,r4_sol35          ; the solids (msx/v9k/v9map4.asm)
        call m4_f35
        call H4_END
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
        if V9R7
m4z3:   call M7_QW              ; the last cell copied
        else
m4z3:   call X31_ce_wait        ; the last cell copied
        endif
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
        if V9R7
        ds M4_F35-$,0
m4_f35: ld a,M7_FA              ; (om2) HL = a routine of FAR45's (FAR35's entries, round 7's: msx/v9k/v9map7.asm)
        else
m4_f35: ld a,FAR35_BANK         ; HL = a routine of FAR35's
        endif
        jp fx_far
m4_pcq:
        if V9R8
        ld hl,m8_pic53          ; (oc2b) the scenery's rows, the beams and the spikes, what layer A holds (msx/v9k/v9pic8.asm): no columns
        if V9R9
        ld a,M9_FP              ; (ot2b: msx/v9k/v9pic9.asm's)
        else
        ld a,M7_FM
        endif
        jp fx_far
        else
        call H4_CAM
        ld a,(M4_AR)            ; (the arena's layers are its own: no columns)
        or a
        ret nz
        jp X31_cols_queue
        endif
m4_vsc: ld de,SWRAM+M4_SCSW7    ; (m4_vi's; HL on their bytes, B 0) bank 2's entries 7 and 12
        ld c,3
        ldir
        ld de,SWRAM+M4_SCSW12
        ld c,3
        ldir
        ret
        if $ > X31_put_s
        error "msx/v9k/v9r4.asm: piece 1 reaches put_s"
        endif
        if m4_f35 != M4_F35
        error "msx/v9k/v9r4.asm: m4_f35 off msx/v9k/v9ram4.inc's M4_F35"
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
        if V9R7
        jp M7_CQ                ; to the V9990, or into the queue while it copies another (msx/v9k/v9mach7.asm)
m4_spu: ld bc,M4_SPARK+2        ; (m4_spk) at the shot's last place. These cells, the gunmen's, start a dot right of his and below them
        ld hl,(pk_x)            ; (msx/v9k/v9r5.asm m4_spu)
        dec hl
        ld de,(pk_y)
        dec de
        jp m4_obj
        else
        call X31_ce_wait
        jp m4_cut
        endif
        if $ > X31_st_key
        error "msx/v9k/v9r4.asm: piece 2 reaches st_key"
        endif
m4b_e:  org m4b_o+(m4b_e-m4b_s)

; --- 3. st_line's and st_load's room (07ACh-0807h): the camera (the arcade's parallax). The front's scroll is the camera
; itself, the back's 192 + camxw / 4 and 420 + cam_y / 4 (world; its first name row is the world's line 512)
        dw X31_st_line, m4c_e-m4c_s
m4c_o:  org X31_st_line
m4c_s:
        if V9R9
; (ot2b; build/archive/ot3/format.md 4) the tower's: both layers with the camera, as in the shaft; msx/v9k/v9pic9.asm n9_pic, which comes next, gives the top
; row, the fight and POWER's stops their own scrolls. M4_AR (the bottom HUD group's stretch) is 1 from the fight's first picture to the round's end
m4_cam: ld hl,(cam_y)
        ld de,36
        add hl,de
        ld (camyw),hl
        ld a,h
        and 1
        ld h,a
        ld (M2_NYREG),hl
        ld (M2_NYREG+2),hl
        ld hl,(cam_x)
        ld de,256
        push hl
        add hl,de
        ld (camxw),hl
        pop hl
        call m4c3
        ld (nxreg),de
        ld (nxreg+2),de
        ld a,(m9_ask)
        rrca
        and 1
        ld (M4_AR),a
        ret
        else
        if V9R8
; (oc2b; build/archive/oc3/format.md 4, 5) the building's: both layers with the camera, layer B the whole scenery, layer A in the walk what stands
; before the crowd (the beams, the spikes: bank 1). The names' ring is 64 x 64: the whole width always there (its column 0 is the world's x 256), the
; rows come in (msx/v9k/v9pic8.asm m8_ring). From the tick in which the two big robots are made, while the camera's y is under 512, layer A is theirs
; (M4_AR 1: bank 3, its scroll a line less), but not before the last names they left there are wiped (m8_wp)
m4_cam: ld hl,(cam_y)
        ld b,0
        ld a,(ED_PH)
        cp 2
        jr c,m4c5
        ld a,h
        cp N8_FIGHT_CY/256
        jr nc,m4c5
        ld a,(m8_wp)
        or a
        jr nz,m4c5
        inc b
m4c5:   ld de,36
        add hl,de
        ld (camyw),hl
        ld a,h
        and 1
        ld h,a
        ld (M2_NYREG+2),hl
        ld a,b
        ld (M4_AR),a
        or a
        jr z,m4c6
        dec hl
        ld a,h
        and 1
        ld h,a
m4c6:   ld (M2_NYREG),hl
        ld hl,(cam_x)
        ld de,256
        push hl
        add hl,de
        ld (camxw),hl
        pop hl
        call m4c3
        ld (nxreg),de
        ld (nxreg+2),de
        ret
        if (N8_FIGHT_CY != 512) | (N8_RSCRY != 35)
        error "msx/v9k/v9r4.asm: m4_cam's rule for the robots' layer is not oc3's"
        endif
        else
        if V9R7
; (om2b; build/archive/om3/format.md 4, 5) the front's scroll is the camera itself, the back's 192 + camxw / 4, both y scrolls the window's first
; line in the world. From the camera's last place on (V7_XB) the boss's: layer A at its empty rows, layer B at his place's names, the stretch of the
; HUD, the band's colours by the same M4_AR, all in the blank that shows this picture
m4_cam: ld hl,(cam_y)
        ld de,36
        add hl,de
        ld (camyw),hl
        ld a,h
        and 1
        ld h,a
        ld (M2_NYREG),hl
        ld (M2_NYREG+2),hl
        ld hl,(cam_x)
        inc h
        ld (camxw),hl
        ex de,hl
        ld hl,-V7_XB
        add hl,de
        sbc a,a
        and 1
        ld (M4_AR),a
        jr nz,m4c5
        ex de,hl
        call m4c3
        ld (nxreg),de
        ld hl,(camxw)
        srl h
        rr l
        srl h
        rr l
        ld de,192
        add hl,de
        ld (tmpw),hl            ; (cols_queue's)
        call m4c3
        ld (nxreg+2),de
        ret
m4c5:   ld hl,0
        ld (nxreg),hl
        ld (nxreg+2),hl
        ld (M2_NYREG),hl
        ld l,N7B_SCRY
        ld (M2_NYREG+2),hl
        ret
        else
m4_cam: ld hl,(cam_x)
        ld de,256
        add hl,de
        ld (camxw),hl
        call m4c3
        ld (nxreg),de
        ld hl,(camxw)
        srl h
        rr l
        srl h
        rr l
        ld de,192
        add hl,de
        ld (tmpw),hl            ; (cols_queue's)
        call m4c3
        ld (nxreg+2),de
        ld hl,(cam_y)
        ld d,h
        ld e,l
        srl d
        rr e
        srl d
        rr e
        ld bc,36
        add hl,bc
        ld (camyw),hl
        ld a,h
        and 1
        ld h,a
        ld (M2_NYREG),hl
        ld hl,420
        add hl,de
        ld a,h
        and 1
        ld h,a
        ld (M2_NYREG+2),hl
        ret
        endif
        endif
        endif
        if $ > X31_cell_send
        error "msx/v9k/v9r4.asm: piece 3 reaches cell_send"
        endif
m4c_e:  org m4c_o+(m4c_e-m4c_s)

; --- 4. obj_robo's room (0967h-09F0h): RoboCop. His hit's flash is the greens' copies (G_ON), weapon 3's torsos and its
; blast records of their own, the end's pose his torso $21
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
        if V9R7                 ; high up on the bridge, in the last scene alone (N7_TMAP holds there: format.md 6); round 8's in all but the first
        ld a,(X31_scn_cur)
        if V9R8
        sub M7_SC0
        ld a,0
        jr z,m4r8
        else
        sub M7_SC0+2
        ld a,0
        jr nz,m4r8
        endif
        ld hl,(ay16)
        ld de,-N7_TMAP_Y-64
        else
        ld hl,(ay16)            ; high up (his jump from a press at its top): his pieces on the top HUD band's lines go
        ld de,-M4_TMAP_Y-64     ; through M4_TMAP into bank 1 (r4_grn sees to each piece's line and bank)
        endif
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
        if V9R7 = 0
m4r_g:  or a                    ; (jy9) NZ: green. The arcade takes one from the count for every part it draws of him: his legs and his torso
        ret z                   ; are two, so a hit that does not throw him back is green for 4 ticks, not 8
        ld c,a
        ld a,(r_body)
        inc a
        ld a,c
        ret nz
        cp 5
        sbc a,a
        inc a
        ret
        endif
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
        if V9R7
        ld a,V7_HEAD
        else
        ld a,V9H4_BANK
        endif
        call map8
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        jp X31_pic_rec
        if $ > X31_torsos
        error "msx/v9k/v9r4.asm: piece 4 reaches torsos"
        endif
m4d_e:  org m4d_o+(m4d_e-m4d_s)

; --- 5. obj_boom's, obj_crates' and obj_ed's room (0B0Dh-0B9Ch): list 4's explosions and HELP, the blank's part
        dw X31_obj_boom, m4e_e-m4e_s
m4e_o:  org X31_obj_boom
m4e_s:
m4_l4:
        if V9R7
        ld ix,EX7+(EX4_N-1)*EX4_L       ; (om4) round 7's table of them
        else
        ld ix,EX4+(EX4_N-1)*EX4_L       ; the explosions $0E (msx/bike.asm: EX4, the arcade's places; the last place in front)
        endif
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
        push hl
        ld l,(ix+EX4_X)
        ld h,(ix+EX4_X+1)
        ld e,(ix+EX4_Y)
        ld d,(ix+EX4_Y+1)
        call m4_ae
m4x2:   ld de,-EX4_L
        add ix,de
        pop bc
        djnz m4x1
        if V9R7
        ret
        else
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
        endif
m4_aj:  call X31_anchor         ; (jumped to) HL, DE = a place; the number on the stack
        pop hl
        jp X31_ent_rec
m4_ae:  call X31_anchor         ; (called) the same, the number under the return
        pop hl
        ex (sp),hl
        jp X31_ent_rec
; (EQ1, 2026-12-21) m4_vi: v9_irq's VI that shows a new picture, the interrupts off, before the scrolls (lt_cnt's call: no traffic light
; here): what the picture changes, as round 1's (scn_apply): the registers now, the colours into the blank's runs in RAM, which line 227 of
; the same blank writes. It maps no bank: the V9990's frame comes in amid an effect's refill too (msx/sound.asm rfi_on), whose banks stand
; there without a shadow. Till test ROM 59 this was the end of the blank's work, by FAR35: a refill cut by it went on in the wrong bank
        if V9R7
        if V9R8
m4_vi:  ld a,(m8_vp)            ; (oc2b) layer A changes hands with this picture: its bank, bank 3's colours (msx/v9k/v9pic8.asm)
        or a
        call nz,M8_VI
        else
m4_vi:  ld a,(M4_AR)            ; (om2b) the boss's band at his place (format.md 6): on with the picture that switches the layers
        ld (lt_on),a
        or a
        call nz,M7_VI           ; its black pen by whether a window comes (msx/v9k/v9mach7.asm)
        endif
        else
m4_vi:  ld a,(m4_cnx)           ; the car's band as the picture's
        ld (car_on),a
        call m4_r13
        endif
        ld hl,m4_wpn            ; the HUD's top band: pen 8, STAGE CLEAR's entries back
        ld a,(hl)
        or a
        ret z
        ld (hl),0
        ld hl,m4_wpb
        ld de,SWRAM+M4_WPSWP
        ld bc,3
        ldir
        and 4
        jp nz,m4_vsc
m4_ret: ret
        if V9R7
; a new scene's colours into the runs, at the VI that shows its first picture (v9_irq) and at a round's set-up (ovf_round): scn_apply's, then the
; record's own bytes: bank 0's entries 14 and 15 under the HUD's top group, bank 1's 4, 8, 13 and 14 (format.md 6)
m7_sce: call X31_scn_apply
        ld hl,(X31_scn_ptr)
        ld de,N7_SC_MID
        add hl,de
        ld de,SWRAM+N7_SC_MIDAT
        ld bc,6
        ldir
        ld de,SWRAM+M7_B1_0
        ld c,3
        ldir
        ld de,SWRAM+M7_B1_1
        ld c,3
        ldir
        ld de,SWRAM+M7_B1_2
        ld c,6
        ldir
        ret
        if (N7_SC_B1 != N7_SC_MID+6) | (N7_SC_B1N != 4) | (M7_B1_3 != M7_B1_2+3)
        error "msx/v9k/v9r4.asm: m7_sce reads a scene's record otherwise than om3 wrote it"
        endif
        endif
        if $ > X31_obj_bullets
        error "msx/v9k/v9r4.asm: piece 5 reaches obj_bullets"
        endif
m4e_e:  org m4e_o+(m4e_e-m4e_s)

; --- 6. obj_bullets' room (0B9Dh-0C0Ah): the enemies' bullets (its rules); the grenades wait for list 3 (m4_gren); the
; sniper's fireballs are the hook's
        dw X31_obj_bullets, m4f_e-m4f_s
m4f_o:  org X31_obj_bullets
m4f_s:
        if V9R7
m4_bul: ld ix,eb_tab+(EB_N-1)*EB_LEN    ; (msx/v9k/v9r5.asm) from the last slot: a later bullet stands in front, its muzzle flash in front of it
        ld b,EB_N
m4b1:   push bc
        ld a,(ix+0)
        or a
        jr z,m4b9
        cp 3                    ; (the sniper's fireball, the turrets' shells, the flames and the boss's shots: the hook's; past 63 a grenade)
        jr nc,m4b8
        ld a,(ix+12)            ; the spark, mirrored with its bullet (directions 5-8)
        or a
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
m4b4:   push hl
        call X31_obu_flash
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
        else
m4_bul: ld ix,eb_tab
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
        ld l,(ix+3)
        ld h,(ix+4)
        ld e,(ix+6)
        ld d,(ix+7)
        call m4_ae
        call X31_obu_flash
m4b9:   ld de,EB_LEN
        add ix,de
        pop bc
        djnz m4b1
        ret
        endif
m4b8:   call H4_EB
        jr m4b9
        if $ > X31_obu_flash
        error "msx/v9k/v9r4.asm: piece 6 reaches obu_flash"
        endif
m4f_e:  org m4f_o+(m4f_e-m4f_s)

; --- 7. obj_lmp's, obj_car's, car_vbl's and obj_lt's room (0C35h-0D39h): the crowd by the arcade's lists
        dw X31_obj_lmp, m4g_e-m4g_s
m4g_o:  org X31_obj_lmp
m4g_s:
m4_walk:                        ; the slots in use and shown: list 2's (the motorcycle $05, its wheels $06) into M4_L2, the
        ld hl,M4_L1+1           ; others into M4_L1, in the slots' order (the first in front), the hostage, the man that
        ld (m4_p1),hl           ; arrests, and last the taker $03 (behind his hostage)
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
        if V9R7
        ld ix,XS7_A             ; (om4) round 7's runs (msx/ram.inc: on map 5 the fixed fighters' bytes lie at XS_B2)
        else
        ld ix,XS_B2
        endif
        ld b,XS_N2
        call m4wk1
        ld ix,XS_BB
        ld b,XS_N2B
        call m4wk1
        if V9R7
        ld ix,XS7_B             ; (no hostage on this map)
        ld b,XS_N7
        else
        ld a,(h_rec)
        inc a
        ld ix,H_BLK
        ld b,1
        call z,m4wk1
        ld ix,AR_BLK
        ld b,1
        endif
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

        if V9R7 = 0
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
        endif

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
        error "msx/v9k/v9r4.asm: m4_vis reads M4_L1 in one page, and a slot's type right after its first byte"
        endif
        if $ > X31_lt_cnt
        error "msx/v9k/v9r4.asm: piece 7 reaches lt_cnt"
        endif
m4g_e:  org m4g_o+(m4g_e-m4g_s)

; --- 7b. lt_cnt's room (0D3Ah-0D51h; EQ1: nothing calls it here, the blank's runs are always the table's eight)
        dw X31_lt_cnt, m4gb_e-m4gb_s
m4gb_o: org X31_lt_cnt
m4gb_s:
        if V9R7                 ; (om2b) no vehicle on this map
m7_cq0: call m4_cam             ; (cq_set2's first call: a round's set-up, a new life) at the boss's place the layers are his: no column
        if V9R8 = 0             ; (oc2b: map 6 has none at all)
        ld a,(M4_AR)
        or a
        ret z
        endif
        xor a
        ld (COLQ),a
        pop hl
        ret
        else
m4_r13: ld hl,M4_R13            ; (m4_vi's; the interrupts off) R#13, right after the VI and only when it changes: layer A's bank with a
        ld a,(hl)               ; vehicle in its flash
        and 0Fh
        inc hl
        cp (hl)
        ret z
        ld (hl),a
        ld a,13
        out (V9_SEL),a
        ld a,(hl)
        out (V9_REG),a
        ret
        endif
        if $ > X31_lt_vbl
        error "msx/v9k/v9r4.asm: piece 7b reaches lt_vbl"
        endif
m4gb_e: org m4gb_o+(m4gb_e-m4gb_s)

; --- 8. lt_vbl's room (0D52h-0DBFh): the police car $19, the grenades
        dw X31_lt_vbl, m4h_e-m4h_s
m4h_o:  org X31_lt_vbl
m4h_s:
        if V9R7
m4_car: ret                     ; (msx/v9k/v9mach7.asm: H4_L1; bank 0's colours, no band)
        else
m4_car: ld hl,(camxw)           ; the car at (295, 735) as sprites, its roof light's phase by its frame (an_update's ticks);
        ld de,295+41            ; its band's colours from line V9_BL_CAR on while the window reaches it
        or a
        sbc hl,de
        sbc a,a
        and 1
        ld (m4_cnx),a
        ret z
        ld a,(an_phase)
        and 3
        ld l,a
        ld h,0
        ld de,P4_CAR_BASE
        add hl,de
        push hl
        ld hl,295
        ld de,735
        jp m4_aj
        endif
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
        error "msx/v9k/v9r4.asm: piece 8 reaches obj_shots"
        endif
m4h_e:  org m4h_o+(m4h_e-m4h_s)

; --- 9. scn_check's and ov_tab16's room (0F19h-0F9Bh): the scene by the camera, the HUD's stretch
        dw X31_scn_check, m4i_e-m4i_s
m4i_o:  org X31_scn_check
m4i_s:
m4_scn: ld de,(camxw)
        if V9R9                 ; (ot2b) on the top row by the camera's x (scene 3 from N9_SCNCX2 on, 2 from N9_SCNCX on), else by its height: 0 from N9_SCNCY on
        ld hl,(cam_x)           ; down, 1 above it and at the row's start
        ld bc,65536-(N9_SCNCX2-256)
        add hl,bc
        ld a,M7_SC0+3
        jr c,m4s1
        ld bc,N9_SCNCX2-N9_SCNCX
        add hl,bc
        dec a
        jr c,m4s1
        ld hl,(cam_y)
        ld bc,65536-N9_SCNCY
        add hl,bc
        ld a,M7_SC0+1
        sbc a,0
m4s1:   ld c,a
        else
        if V9R8                 ; (oc2b, oc9) the scene by the camera's height: from V8_SCNCY on the ground floor's, under V8_SCNCY2 the top floor's
        ld hl,(cam_y)           ; (never under 256)
        ld a,l
        sub V8_SCNCY2-256
        ld a,h
        sbc a,1
        ld c,M7_SC0+2
        jr c,m4s2
        ld bc,65536-V8_SCNCY
        add hl,bc
        ld a,M7_SC0+1
        sbc a,0
        ld c,a
        else
        if V9R7
        ld c,M7_SC0             ; the scene by the camera (the boss's place keeps the last one); they count from 4 (msx/v9k/v9shut4.asm s4_pen)
        ld hl,V4_SCN1-1
        or a
        else
        ld a,(M4_AR)            ; the scene: the last one by the arena's switch, the others by the camera
        or a
        ld c,3
        jr nz,m4s2
        ld c,a
        ld hl,V4_SCN1-1
        endif
        sbc hl,de
        jr nc,m4s2
        inc c
        ld hl,V4_SCN2-1
        or a
        sbc hl,de
        jr nc,m4s2
        inc c
        endif
        endif
m4s2:   ld a,(X31_scn_cur)
        cp c
        jr z,m4s3
        ld a,c
        ld (X31_scn_cur),a
        if V9R7
        and 3
        endif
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
        ld a,1
        ld (X31_scn_pend),a
        if V9R7
        push de
        ld hl,r7_gt1            ; the hit flash's table of bank 1, whose colours change with the scene (msx/v9k/v9map7.asm)
        call m4_f35
        pop de
m4s3:   ld a,(M4_AR)            ; the HUD's stretch: the walk's, the boss's place's
        ld c,a
        ld hl,r4_hud35
        jp m4_f35
        else
m4s3:   ld a,(M4_AR)            ; the HUD's stretch: the last one the arena's
        or a
        ld c,V4_NLOW-1
        jr nz,m4s6
        ld c,a
        ld hl,m4_lowf
        ld b,V4_NLOW-2
m4s4:   ld a,e
        sub (hl)
        inc hl
        ld a,d
        sbc a,(hl)
        inc hl
        jr c,m4s6
        inc c
        djnz m4s4
m4s6:   ld hl,r4_hud35
        jp m4_f35
m4_lowf: dw JY3LOW_F1, JY3LOW_F2, JY3LOW_F3, JY3LOW_F4, JY3LOW_F5
m4_row: ld hl,M4_TXR            ; (EQ1; msx/v9k/v9boss4.asm m7p_vbl, in the blank) the talk's row of text, made with the picture: 28 names
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld a,7
        call X31_wadr
        ld bc,28*256+V9_VRAM
m4rw1:  outi                    ; (Z with the last one: LD and OUT keep it)
        ld a,M4_TXH
        out (V9_VRAM),a
        jr nz,m4rw1
        ret
        if m4_row != M4_ROW
        error "msx/v9k/v9r4.asm: m4_row off msx/v9k/v9ram4.inc's M4_ROW"
        endif
        if V4_NLOW != 7
        error "msx/v9k/v9r4.asm: m4_lowf holds the first cameras of stretches 1-5 of 7 (tools/v9k/jy3: jy3low.inc)"
        endif
        endif
        if $ > X31_scn_apply
        error "msx/v9k/v9r4.asm: piece 9 reaches scn_apply"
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
        if V9R7 = 0
        ld a,(ED_PH)            ; the arrest's end: his torso $21
        or a
        jr z,m4r1
        ld a,(AR_ST)
        cp 6
        jr nz,m4r1
        ld a,b
        add a,a
        add a,c
        ld de,M4_POSE
        jr m4r7
        endif
m4r1:   ld a,(r_torso)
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
m4r7:   ld l,a
        ld h,0
        add hl,de
        jp X31_ent_rec
m4r5:
        if V9R7                 ; a punch ($15-$17, the table's 6-8) while he aims up, as in round 5 (msx/v9k/v9r5.asm m4r5): the legs $12,
        ld a,e                  ; the torso a line lower on the walk's phases with bit 1; not in the air
        cp 6
        jr c,m4r9
        ld a,(r_aim)
        or a
        jr nz,m4r9
        ld a,b
        cp 8
        jr nc,m4r9
        and 2
        rrca
        ld c,a
        ld b,8
m4r9:
        endif
        ld a,b                  ; ((legs x 9 + torso) x 2 + flash) x 2 + left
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
        include "T4_m4_lift.inc"

        if V9R7
m4r_g:  or a                    ; NZ, A 1 (G_ON): green, by round 5's rule (msx/v9k/v9r5.asm m4r_g: a part drawn of him past the first takes one
        ret z                   ; more from the count, his gun's flash is one)
        ld c,a
        ld a,(r_body)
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
m4_spk: ld hl,(pk_f)            ; (msx/v9k/v9r5.asm m4_spk) the spark of a shot that flew up or up to the right stands upside down (bit 5 of
        ld a,l                  ; pk_vis: msx/v9k/v9gate5.asm j5i_pk), not when his punch or another shot has taken pk_x in this very tick
        add a,a                 ; (pk_f's bit 7)
        jp c,X31_obj_spark
        bit 5,h
        jp z,X31_obj_spark
        jp m4_spu
        if pk_vis != pk_f+1
        error "msx/v9k/v9r4.asm: m4_spk reads pk_f and pk_vis as one word"
        endif
        endif

m4_one:                         ; list 1: the enemies, the hostage, the man that arrests, the taker
        ld hl,M4_L1
        if V9R9                 ; (ot2b) the last one first: a later slot stands in front, as in the arcade's list (MAME n9n, n9u: of the crowd's dots that show
        ld a,(hl)               ; another man or robot than there 97 in 100 go with this)
        ld b,a
        add a,a
        add a,l
        ld l,a                  ; (m4_vis: the list lies in one page)
        inc b
        jr m4o3
m4o2:   ld d,(hl)
        dec hl
        ld e,(hl)
        inc hl
        push hl
        push bc
        push de
        pop ix
        call m4_vis
        pop bc
        pop hl
        dec hl
        dec hl
        else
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
        endif
m4o3:   djnz m4o2
        if V9R7
        ret
        else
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
        endif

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

; a column's names, from the tile maps (tools/v9k/jy3: 16 x 16 tiles of four names): cq_all's place past the queue's entry
; byte, the entry's data on the stack. The front: 224 columns, 32 tiles each, the first the world's line 256 (the ring's row
; 32); the back: 80 columns, 16 tiles from the ring's row 0 (the world's line 512), the other 32 rows blank
        if V9R7
; (om2b) round 7's (build/archive/om3/format.md 4): both layers' 16 tiles of a column on the name rows 32-63 (the world's y 256 on), the maps and the
; tiles in one bank: the front's map 2 bytes a place, the back's one
        if V9R8
m4_col: equ X31_cq_have         ; (oc2b: map 6 has no columns; nobody comes here)
        else
m4_col: ld a,V7M_BANK
        call map8               ; (cols_queue's IX kept)
        ld a,(cqd)
        ld c,a                  ; C = the column, from its layer's first
        srl a
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl               ; its tiles' column x 16
        ld de,CELLBUF           ; the 16 tiles as words
        ld b,16
        ld a,(cqf)
        or a
        jr nz,m4co3
        push bc
        add hl,hl
        ld bc,V7_FMAP_A
        add hl,bc
        ld bc,32
        ldir
        pop bc
        ld de,V7_FTIL_A
        jr m4co5
m4co3:  push bc
        ld bc,V7_BMAP_A
        add hl,bc
        pop bc
m4co4:  ld a,(hl)
        inc hl
        ld (de),a
        inc e
        xor a
        ld (de),a
        inc e
        djnz m4co4
        ld de,V7_BTIL_A
m4co5:  ld a,c                  ; the tile's left names (0, 1) or right ones (2, 3)
        and 1
        add a,a
        add a,a
        ld l,a
        ld h,0
        add hl,de
        ld (m4co2+1),hl
        ld hl,CELLBUF
        pop de                  ; the entry's data
        ld b,16
m4co1:  push bc
        ld c,(hl)
        inc l
        ld b,(hl)
        inc l
        push hl
        ld h,b
        ld l,c
        add hl,hl
        add hl,hl
        add hl,hl
m4co2:  ld bc,0
        add hl,bc
        ldi
        ldi
        ldi
        ldi
        pop hl
        pop bc
        djnz m4co1
        jp X31_cq_have
        endif
        else
m4_col: ld a,(cqd)
        ld c,a
        ld a,(cqf)
        or a
        ld a,c
        jr nz,m4co3
        srl a                   ; the column's 32 tiles into CELLBUF: the ring's order
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,V4_FMAP_A
        add hl,de
        ld a,V4_FMAP_B
        call map8
        push bc
        push hl
        ld de,32
        add hl,de
        ld de,CELLBUF
        ld bc,32
        ldir
        pop hl
        ld bc,32
        ldir
        pop bc
        push bc
        call H4_COL
        pop bc
        ld a,V4_FTIL_B
        call map8
        ld a,c                  ; the tile's left names (0, 1) or right ones (2, 3)
        and 1
        add a,a
        add a,a
        ld c,a
        ld b,0
        ld hl,V4_FTIL_A
        add hl,bc
        ld (m4co2+1),hl
        pop de
        ld hl,CELLBUF
        ld b,32
m4co1:  push bc
        ld c,(hl)
        inc l
        ld b,(hl)
        inc l
        push hl
        ld h,b
        ld l,c
        add hl,hl
        add hl,hl
        add hl,hl
m4co2:  ld bc,0
        add hl,bc
        ldi
        ldi
        ldi
        ldi
        pop hl
        pop bc
        djnz m4co1
        jp X31_cq_have
m4co3:  srl a                   ; the back's 16 tiles, a byte each
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,V4_BMAP_A
        add hl,de
        ld a,V4_BACK_B
        call map8
        ld a,c
        and 1
        add a,a
        add a,a
        ld c,a
        ld b,0
        push hl
        ld hl,V4_BTIL_A
        add hl,bc
        ld (m4co5+1),hl
        pop hl
        pop de
        ld b,16
m4co4:  push bc
        ld c,(hl)
        inc hl
        push hl
        ld l,c
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
m4co5:  ld bc,0
        add hl,bc
        ldi
        ldi
        ldi
        ldi
        pop hl
        pop bc
        djnz m4co4
        ld b,64
        xor a
m4co6:  ld (de),a
        inc de
        djnz m4co6
        jp X31_cq_have
        endif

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
        if V9R8
m8_r3:  ds M7_CUT-$,0           ; (oc2: the room that round 7's columns take above: free)
        endif
        if V9R7
        if ($ != M7_CUT) | ((m4o3 != M7_ONE) & (V9R9 = 0))      ; (M7_ONE: the flights', which map 7 has not)
        error "msx/v9k/v9r4.asm: m4_cut or m4_one off msx/v9k/v9ram7.inc's M7_CUT, M7_ONE"
        endif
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
        if V9R7 & (V9R8 = 0)
        call M7_LTZ             ; (om2b) a window: the boss's band leaves its pen black
        endif
        ld hl,FAR_AT
        ld a,FAR37_BANK
        jp fx_far
        if V9R7
        if V9R9                 ; (ot2b) the pages 7, 8, 9, 11 and 12
m4_segs: db 0, 0, 0, 0, 0, 0, 0, R7_CSEG7, R4_CSEG1, R7_CSEG8, 0, R4_CSEG2, R4_CSEG3
        else
        if V9R8                 ; (oc2b) the pages 1, 2, 3, 7, 9 and 10: no record names a cell of another
m4_segs: db 0, R4_CSEG1, R4_CSEG2, R4_CSEG3, 0, 0, 0, R7_CSEG7, 0, R7_CSEG8, R4_CSEG0
        else
m4_segs: db R4_CSEG0, R4_CSEG1, R4_CSEG2, R4_CSEG3, 0, 0, 0, R7_CSEG7, R7_CSEG8
        endif
        endif
        else
m4_segs: db R4_CSEG0, R4_CSEG1, R4_CSEG2, R4_CSEG3, R4_CSEG4
        endif
m4_hfx:                         ; (m4_hudc) A = FAR34's bank, HL = its HUD's entry. The plain HUD (not STAGE CLEAR's) goes a shorter way
        push hl                 ; (msx/v9k/v9hud4q.asm): no input changed since the last picture: its part of the table and the
        ld a,l                  ; lines' counts copied; a change: r4_hudq first
        cp 0+(FAR_AT+21)&255
        jr nz,m4hf3
        ld a,(hud_ok)
        or a
        if V9R7
        jr z,m4hf2              ; (om4c) round 7's own way builds the whole of it too
        else
        jr z,m4hf3
        endif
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
m4hf2:
        if V9R7
        ld hl,r7_hudq49         ; (om4c) HI's digits in a block fewer: msx/v9k/v9hud4q.asm with V9R7 1
        ld a,M7_FM
        call fx_far
        jr m4hf4
        else
        ld hl,r4_hudq37
        ld a,FAR37_BANK
        call fx_far
        jr nc,m4hf4
        endif
m4hf3:  ld hl,m4_hok            ; FAR34's way: HSAT is no base for it with the digit blocks in it (built again)
        ld a,(hl)
        ld (hl),0
        or a
        jr z,m4hf5
        xor a
        ld (hud_ok),a
        if V9R7
        dec a                   ; (om4c) FAR34's second digit block has two characters, round 7's one: its partner is built again (M2H_S)
        ld (M2H_S+1),a
        endif
m4hf5:  pop hl
        ld a,FAR34_BANK
        jp fx_far
m4j_x:
        if (HSIG & 255) > 255-V9HSIG_N
        error "msx/v9k/v9r4.asm: m4_hfx reads HSIG in one page"
        endif
        if $ > M4_R6B
        error "msx/v9k/v9r4.asm: piece 10 reaches jy6's room"
        endif
        if X31_ov_cls != M4_JT
        error "msx/v9k/v9r4.asm: M4_JT off msx/v9k/v9ram4.inc"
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
        error "msx/v9k/v9r4.asm: piece 11 reaches m2_om8"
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
        error "msx/v9k/v9r4.asm: m4_wadr and m4_wxo reach scroll_w2"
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
        error "msx/v9k/v9r4.asm: the quick HUD's loops off msx/v9k/v9ram4.inc"
        endif
        if (M4_HRE > G_RAM) | ((V9R8 = 0) & (KEYMAP+P4_NKEY > M4_HR)) | (V9_HUD_SLOT0 & 3)
        error "msx/v9k/v9r4.asm: the quick HUD's loops meet the keys or the hit flash's bytes, or the HUD's slots are not in fours"
        endif
m4hq_e:  org m4hq_o+(m4hq_e-m4hq_s)

; --- 13. the hooks' table
        dw H4_TAB, m4o_e-m4o_s
m4o_o:  org H4_TAB
m4o_s:
        ret
        nop
        nop
        ds 3*(H4_N-1), 0C9h
m4o_e:  org m4o_o+(m4o_e-m4o_s)

        dw M4_R7, m4p_e-m4p_s   ; jy7's links behind jy6's hooks (H4_L3, H4_L1, H4_RND) until its list is laid
m4p_o:  org M4_R7
m4p_s:  ret
        nop
        nop
        ret
        nop
        nop
        ret
        nop
        nop
m4p_e:  org m4p_o+(m4p_e-m4p_s)

; --- 13. the calls into them
        dw X31_jt_pic+1, 2, m4_w
        dw X31_jt_cam+1, 2, m4_cam
        dw X31_jt_cs+1, 2, m4_csend
        dw X31_cq4+13, m4q_e-m4q_s
m4q_o:  org X31_cq4+13
m4q_s:  jp m4_col
m4q_e:  org m4q_o+(m4q_e-m4q_s)
        dw X31_vq_s-9, 2, m4_vi         ; (EQ1; v9_irq's calls at a new picture's VI: lt_cnt's; tests/test_eq1m.py knows the place)
        if V9R7
        dw X31_vq_s-2, 2, m7_sce        ; (scn_apply's,
        dw X31_jt_sap+1, 2, m7_sce      ;   and the set-up's: ovf_round)
        endif
        dw X31_wadr_x+3+1, 2, m4_wxo    ; (EQ1; wadr_x's jp po,wx_off)
        dw X31_vqt2+3+1, 2, m4_ret      ; (car_vbl's call)
        dw X31_vqt2+6+1, 2, H4_VBL      ; (lt_vbl's)
        dw X31_vqt2+9+1, 2, m4_ret      ; (ovr_write's)
        if V9R7
        dw X31_cq_set2+1, 2, m7_cq0
        else
        dw X31_cq_set2+1, 2, m4_cam
        endif
        dw X31_pic_rec+4, 3             ; (no object's marks: om_mark's call)
        db 0, 0, 0
        dw 0
        if X31_cq4+13 != 02AEh
        error "msx/v9k/v9r4.asm: cols_queue's code moved (m4_col's place)"
        endif
