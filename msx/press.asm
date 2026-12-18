; --- (F7t2a) map 4's car-lift presses ($1A, obj_1a $903C; docs/dossiers/F7t2_map4_rest.md 4.1), in FAR12 (msx/far12.asm), from
; msx/solids.asm x_sd_tick through FAR10's x_prs10 (msx/ramx.asm f10c, its bank patched) each tick in map 4.
; (F7t2a2) Each also a solid of kind 4 (msx/solids.asm; SD_MAX 16): its ground box for sd_in (spr_sol), its gantry its
; cells' present state, gone with it. Their state: PRS (msx/equ.inc), in the lift slots map 4 leaves free (its one lift), cleared
; by x_lift_init at the map's start and set up here on the first tick (PR_ON). Their gantries are in the map's tiles
; (tools/levelprops.py: the solid's cells), gone when the press is freed, as the arcade's. Their ground box (0, -4,
; 40, 4) both ends in ($21FC): ground_objects' $381, for RoboCop through msx/pground_far.asm pg_cell's prs_in; for
; the walkers, the bullets, his shots and the pickups through sd_in (x - 40 to x + 39, y - 7 to y: sd_in's half-open
; box, a pixel short at two ends: I).
; - Spawned when its record's trigger point (x - 56, its y) comes into view, as task_07's (msx/enemies.asm spawner):
;   x - 56 <= the camera + 256 in the arcade's x (cam_x + 512: the map's x is the arcade's - 256), its y within
;   [cam_y, cam_y + 256]; the set-up's tick does not move it.
; - Each tick, the state's test, then the move ($903C's handlers, then the move by +$20's speed): 1, down 2.5 px
;   until y >= its spawn y + 80 (then up; that tick's move still down); 2, up 1 px until y + 80 < its spawn y + 80
;   (then still: the index + 1 mod 4, the wait from $9146 (v1: 15, 30, 30, 75) or $914E (v2: 15, 30, 15, 75)); 3,
;   the wait counted down to 0, then down again in the next tick (state 1 and its move).
; - His punch (his fist over its hit box (0, -8, 24, 8) while punching) or weapon 3's shot kills it (energy 1;
;   armour 1: weapon 2 passes; weapons 0 and 1 are not spent on it here, a departure): 2,000 points, then its death
;   script ($5102): an explosion every 2 ticks at (16, -32), (-16, -32), (32, 16), (-32, 16) ($528A) with $25
;   (msx/boom.asm: two queued at most, the others dropped), drawn meanwhile ($4F8A), gone 8 ticks after the kill
;   (I: freed at MAME's F 435, the first explosion at F 418), its box and its touch with it.
;   (jy5) The V9990 edition has the arcade's rule: his fist never reaches it, weapons 0 and 1 are spent on it (spr_hit).
; - Its underside (0, -2, 24, 2) touching his body costs 128 ($599C: his death), with the thugs' rule (not while he
;   draws his gun, nor in his states 4 and 6).
PR_BOT:    equ 671+80          ; the spawn y + 80 (+$3A) of both of map 4's presses (records 16 and 17)

x_prs12:                        ; (FAR10's x_prs10, map 4) both presses
        ld a,(PRS+PR_ON)
        or a
        jr nz,prt1
        ld hl,prs_set           ; their set-up: x, y, variant (records 16 and 17: spawn (807, 671) v1, (919, 671) v2)
        ld de,PRS
        ld b,2
prt0:
        push bc
        xor a
        ld (de),a               ; (PR_ST)
        inc de
        ld bc,5
        ldir                    ; x, y, the variant (PR_X, PR_Y, PR_V)
        ld a,1
        ld (de),a               ; (PR_ON)
        inc de
        xor a
        ld b,PR_LEN-7
prt0b:
        ld (de),a
        inc de
        djnz prt0b
        pop bc
        djnz prt0
        ld a,0FFh               ; (F7t2a2) their solids: the map's objects of type $1A, in order (kind 4)
        ld (PRS+PR_O),a
        ld (PRS+PR_LEN+PR_O),a
        ld hl,PRS+PR_O
        ld iy,PAL_RAM+SDR_OBJ
        ld c,0
prt0c:
        ld a,(cr_jk+1)
        cp c
        jr z,prt1
        ld a,(iy+SO_TYPE)
        cp 01Ah
        jr nz,prt0d
        ld (hl),c
        ld de,PR_LEN
        add hl,de
prt0d:
        ld de,SO_LEN
        add iy,de
        inc c
        jr prt0c
prt1:
        if V9K == 0
        call prs_w3             ; (jy5: the V9990 edition tests every weapon where the press stands after its move: spr_hit)
        endif
        ld ix,PRS
        call spr_one
        ld ix,PRS+PR_LEN
        call spr_one
        jp pm_early             ; (F7t3c)
spr_one:                        ; IX -> a press: its tick, then its solid's ground box from where it leaves it
        push ix
        call sd_press
        pop ix
spr_sol:                        ; (F7t2a2) its solid (kind 4): the ground box (0, -4, 40, 4) at its y in states 1-4
        ld a,(ix+PR_O)          ; (SO_Y y - 4, SO_GH 4; msx/ramx.asm sd_in, for the walkers, the bullets, his
        cp 0FFh                 ; shots and the pickups), none before its spawn; gone (5), its state 0: the cells
        ret z                   ; take the gantry's "without" tiles (msx/solids.asm sd_show) and the box goes
        ld c,a
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,PAL_RAM+SDR_OBJ
        add hl,de
        push hl
        pop iy
        ld a,(ix+0)
        or a
        jr z,sps_none
        cp 5
        jr nc,sps_gone
        ld l,(ix+PR_Y)
        ld h,(ix+PR_Y+1)
        ld de,-4
        add hl,de
        ld (iy+SO_Y),l
        ld (iy+SO_Y+1),h
        ld (iy+SO_GH),4
        ret
sps_gone:                       ; (F7t3f) the gantry's "without" tiles only once the moving part is off the
        push ix                 ; pages (PMS's columns 0: pm_need16's gone job, which draws the "with" tiles over
        pop hl                  ; every cell drawn): the cells' job (sd_show) copies only the cells whose tile
        ld de,-PRS              ; changes, so the platform drawn in the open middle (rows 41-46) stayed after the
        add hl,de               ; kill; and until then the gantry stays in front of what is drawn
        ld a,l
        or a
        ld hl,PMS+2
        jr z,spg1
        ld hl,PMS+7
spg1:
        ld a,(hl)
        or a
        jr nz,sps_none
        ld hl,H_BLK+SDO_ST
        ld b,0
        add hl,bc
        ld (hl),0
sps_none:
        ld (iy+SO_GH),0
        ret
sd_press:                       ; IX -> a press
        ld a,(ix+0)
        or a
        jp z,spr_spawn
        cp 4
        jp z,spr_dying
        ret nc                  ; (5: gone)
        cp 2
        jr z,spr_up
        jr nc,spr_wait
spr_s1:
        ld hl,PR_BOT-1          ; 1: down until y >= PR_BOT
        call spr_yc
        jr c,spr_dn
        ld (ix+0),2
spr_dn:
        ld a,(ix+PR_F)          ; y + 2.5
        add a,080h
        ld (ix+PR_F),a
        ld a,2
        adc a,(ix+PR_Y)
        ld (ix+PR_Y),a
        jr nc,spr_hit
        inc (ix+PR_Y+1)
        jr spr_hit
spr_up:                         ; 2: up until y + 80 < PR_BOT (y < 671)
        ld hl,PR_BOT-80-1
        call spr_yc
        jr nc,spr_up1
        ld (ix+0),3         ; still: the next wait
        ld a,(ix+PR_I)
        inc a
        and 3
        ld (ix+PR_I),a
        ld e,a
        ld a,(ix+PR_V)          ; (v2: $914E)
        cp 2
        ld a,e
        jr nz,spr_v1
        add a,4
spr_v1:
        ld e,a
        ld d,0
        ld hl,spr_waits
        add hl,de
        ld a,(hl)
        ld (ix+PR_C),a
        jr spr_hit
spr_up1:
        ld l,(ix+PR_Y)
        ld h,(ix+PR_Y+1)
        dec hl
        ld (ix+PR_Y),l
        ld (ix+PR_Y+1),h
        jr spr_hit
spr_wait:                       ; 3: the wait (+$1C ticks counted down to 0, still), then down at once: state 1 and
        ld a,(ix+PR_C)          ; its move in the tick after the count's 0 (F7t2a2: MAME's ride trace, state 3 through
        or a                    ; the wait's last tick; was state 1 that tick, the same y)
        jr z,spr_w0
        dec (ix+PR_C)
        jr spr_hit
spr_w0:
        ld (ix+0),1
        jr spr_s1
spr_hit:                        ; his punch, then its underside
        ld de,-8
        ld a,8
        ld b,24
        call spr_box
        if V9K                  ; (jy5) his shots: 0 and 1 spent with no sound ($4C90[$1A] 0), 2 goes through, 3 destroys it, its
        ld c,0                  ; first explosion at once; never his punch (REA punch_ok $4CF6[$1A] 0; MAME j4f: his fist on its
        push ix                 ; box for 63 ticks, its energy still 1), and beside it his attack shoots
        call x_msh
        pop ix
        cp 3
        jr nz,spr_touch
        call sp_kill
        jp spr_dying
        else
        ld a,(r_state)          ; (msx/solids.asm sd_fist: his fist, not in his states 2 on, not aiming up)
        cp 2
        jr nc,spr_touch
        ld a,(r_aim)
        or a
        jr z,spr_touch
        call fist_box
        call box_hit
        jr z,spr_touch
        ld a,(r_f236)
        bit 1,a
        jp nz,sp_kill
        ld a,1                  ; not punching: his attack punches
        ld (close_any),a
        endif
spr_touch:
        ld a,(r_seq)            ; (the thugs' rule: msx/enemies.asm eh_touch)
        and 3
        ret nz
        ld a,(r_state)
        cp 4
        ret z
        cp 6
        ret z
        call robo_body
        ld de,-2
        ld a,2
        ld b,24
        call spr_box
        call box_hit
        ret z
        ld a,128
        jp robo_loss

spr_box:                        ; IX -> a press: bx_b = its box, centre (x, y + DE), half (B, A)
        ld l,(ix+PR_X)
        ld h,(ix+PR_X+1)
        ld (bx_b),hl
        ld l,(ix+PR_Y)
        ld h,(ix+PR_Y+1)
        add hl,de
        ld (bx_b+2),hl
        ld (bx_b+5),a
        ld a,b
        ld (bx_b+4),a
        ret

spr_spawn:                      ; not yet: its trigger point (x - 56, its y) in view
        ld l,(ix+PR_X)
        ld h,(ix+PR_X+1)
        ld de,(cam_x)
        or a
        sbc hl,de
        ld de,512+56+1          ; (LIFT1: cam_x is the map's x, the arcade's - 256: the view's right edge is the arcade's
        sbc hl,de               ;   cam_x + 512, as the spawner's; 256 + 56 + 1 spawned it 256 px late, at the view's left
                                ;   edge, after RoboCop had passed it) x - 56 - cam_x - 512 - 1 < 0
        ret nc
        ld l,(ix+PR_Y)
        ld h,(ix+PR_Y+1)
        ld de,(cam_y)
        or a
        sbc hl,de               ; y - cam_y in [0, 256]
        ret c
        ld de,257
        sbc hl,de
        ret nc
        ld (ix+0),1
        ret

spr_dying:                      ; 4: its death script, an explosion every 2 ticks, then gone
        ld a,(ix+PR_C)
        inc (ix+PR_C)
        cp 8
        jr nc,spr_gone
        bit 0,a
        ret nz
        ld e,a                  ; (the offsets: 2 bytes each, by tick / 2)
        ld d,0
        ld hl,spr_booms
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)               ; E = dx, D = dy (signed)
        push de
        ld a,025h
        call sfx
        pop de
        ld a,e
        ld l,(ix+PR_X)
        ld h,(ix+PR_X+1)
        call spr_add
        push hl
        ld a,d
        ld l,(ix+PR_Y)
        ld h,(ix+PR_Y+1)
        call spr_add
        ex de,hl
        pop hl
        if V9K                  ; (jy5) the explosions' table (msx/ram2.asm x_exs4; the presses are map 4's alone)
        jp ex_spawn
        endif
        push hl                 ; (msx/solids.asm sd_bmreq: the first of BM_Q0 and BM_Q1 free, else none)
        ld hl,(BM_Q0)
        ld a,h
        or l
        ld hl,BM_Q0
        jr z,spb1
        ld hl,(BM_Q1)
        ld a,h
        or l
        ld hl,BM_Q1
        jr z,spb1
        pop hl
        ret
spb1:
        pop bc
        ld (hl),c
        inc hl
        ld (hl),b
        inc hl
        ld (hl),e
        ret
spr_gone:
        ld (ix+0),5
        ret

spr_add:                        ; HL += A (signed); DE kept
        push de
        ld e,a
        rla
        sbc a,a
        ld d,a
        add hl,de
        pop de
        ret

spr_yc:                         ; HL = a y: carry when the press's y (its integer part) is less or equal to it
        ld e,(ix+PR_Y)
        ld d,(ix+PR_Y+1)
        or a
        sbc hl,de
        ccf
        ret

sp_kill:                        ; IX -> a press: killed, 2,000 points, its death script from this tick
        ld (ix+0),4
        ld (ix+PR_C),0
        ld de,02000h
        jp score_de

        if V9K
; --- (jy5) his shots on a machine's hit box, bx_b: the presses' above, the magnets' (msx/magnet.asm, through fx_far). C = the
; sound of a weapon 0 or 1 shot spent on it, 0 none. Out: A = 3 when a weapon 3 shot meets it (it destroys it), else 0.
; obj_step3 ($4A40): weapons 0 and 1 are spent, their spark a tick later as everywhere (shot_spark $1146A: sk_put), weapon 2 goes
; through an armoured one. The shots have moved this tick (task_0d before task_19: msx/v9k/v9gate4.asm J4_PK); weapon 1 by its
; own boxes ($CB96: msx/far6.asm w1_img, its copy in the RAM of page 1). IX, BC, DE, HL spent.
x_msh:
        ld ix,shots
        ld b,NSHOTS
msh1:
        push bc
        ld a,(ix+0)
        cp 0FFh
        jr z,msh9
        cp 48
        jr nc,msh_w3
        cp 32
        jr nc,msh9              ; (never made)
        and 0F8h
        cp 8
        jr z,msh9               ; (weapon 2)
        call msh_lst
        call msh_box
        jr z,msh9
        ld a,0CBh               ; spent
        call sk_put
        ld (ix+0),0FFh
        ld hl,r_nshots
        ld a,(hl)
        or a
        jr z,msh3
        dec (hl)
msh3:
        pop bc
        push bc
        ld a,c
        or a
        call nz,sfx
msh9:
        pop bc
        ld de,SHOT_LEN
        add ix,de
        djnz msh1
        xor a
        ret
msh_w3:
        ld hl,sbw3
        call msh_box
        jr z,msh9
        pop bc
        ld a,3
        ret
msh_lst:                        ; IX -> a shot of weapon 0 or 1: HL -> its boxes
        ld a,(ix+0)
        cp 16
        jr nc,msl1
        ld e,a                  ; (msx/far6.asm th_sboxes)
        ld d,0
        ld hl,shot_kind3
        add hl,de
        ld a,(hl)
        ld hl,shot_boxes
        jr msl2
msl1:
        and 7
        ld hl,robo_sprites+25+W1_PTO    ; (msx/far6.asm W1_PT)
msl2:
        add a,a
        ld e,a
        ld d,0
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ret
msh_box:                        ; HL -> a box list (count, then dx, dy, half w, half h): at the shot IX against bx_b: NZ on one
        ld b,(hl)
        inc hl
msb1:
        push bc
        ld a,(hl)
        inc hl
        push hl
        ld l,(ix+2)
        ld h,(ix+3)
        call spr_add
        ld (bx_a),hl
        pop hl
        ld a,(hl)
        inc hl
        push hl
        ld l,(ix+5)
        ld h,(ix+6)
        call spr_add
        ld (bx_a+2),hl
        pop hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld (bx_a+4),de
        push hl
        call box_hit
        pop hl
        pop bc
        ret nz
        djnz msb1
        xor a
        ret
        else

prs_w3:                         ; weapon 3's shots (msx/solids.asm w3_tick moved them this tick; its box w3_box's,
        ld iy,shots             ; half 24 x 24): a live press one meets, killed
        ld b,NSHOTS
pw0:
        ld a,(iy+0)
        cp 0FFh
        jr z,pw9
        cp 48
        jr c,pw9
        ld l,(iy+2)
        ld h,(iy+3)
        ld (bx_a),hl
        ld l,(iy+5)
        ld h,(iy+6)
        ld (bx_a+2),hl
        ld hl,24*256+24
        ld (bx_a+4),hl
        push bc
        ld ix,PRS
        call pw1
        ld ix,PRS+PR_LEN
        call pw1
        pop bc
pw9:
        ld de,SHOT_LEN
        add iy,de
        djnz pw0
        ret
pw1:
        ld a,(ix+0)
        dec a
        cp 3
        ret nc                  ; (states 1-3)
        ld de,-8
        ld a,8
        ld b,24
        call spr_box
        call box_hit
        ret z
        jp sp_kill
        endif

prs_set:                        ; x, y, variant
        dw 807, 671
        db 1
        dw 919, 671
        db 2
spr_waits:                      ; $9146 (v0, v1) and $914E (v2) by the index
        db 15, 30, 30, 75, 15, 30, 15, 75
spr_booms:                      ; $528A: the explosions' (dx, dy)
        db 16, -32, -16, -32, 32, 16, -32, 16

; --- (F7t3c) the press first when its picture lags: the grenades' tick (msx/gren.asm gn_tick, ed_tick's) runs before
; msx/pressvdp.asm pm_tick (bk_tick_d) and takes the tick's VDP job each tick a grenade moves, so the press's picture
; stood still through a grenade's whole flight (F7t3b's HB-F1XDJ run: 20 ticks, 25 px off), and the Expert never drew
; press 0 at all. Now a standing press not drawn yet, or drawn PM_LAG px or more from its y, asks for its job here,
; before the grenades (pm_tick through fx_far: it takes the job
; only when none runs, and keeps its own rules: what stands over the region, the scroll's work first); under PM_LAG
; the grenades go first, as before
PM_LAG:    equ 8
pm_early:                       ; (F7t3g) a standing press PM_FAR px or more behind (or none of it drawn) first, then
        ld b,PM_FAR             ; the explosion kept waiting (bm_first), then a press PM_LAG px behind or gone with
        call pml_two            ; cells drawn: the explosion's steps had kept press 1 17-30 px behind for 4 ticks
        jr nz,pml_go            ; (the C-BIOS MSX2+, F7t3g's R runs: PRESS NOT AT ITS PLACE)
        call bm_first           ; (F7t3f)
        ld b,PM_LAG
        call pml_two
        ret z
pml_go:
        ld a,FAR5_BANK
        ld hl,pm_tick5
        jp fx_far
PM_FAR:    equ 12
pml_two:                        ; B = the px: NZ when either press asks (pml_one)
        ld ix,PRS
        ld hl,PMS
        call pml_one
        ret nz
        ld ix,PRS+PR_LEN
        ld hl,PMS+5
pml_one:                        ; IX -> a press, HL -> its picture's state (PMS), B = the px: NZ when it stands (states
        ld a,(ix+0)             ; 1-4), none of it drawn, or drawn B px or more from its y; (F7t3f) or gone (5) with
        cp 5                    ; cells drawn: its gone job before the grenades' (they took every tick's job while
        jr nz,pml0              ; one flew, and their boxes lay over the region: the press stayed after the kill);
        ld a,b                  ; (F7t3g) the gone job not before the explosion (B = PM_LAG only)
        cp PM_LAG
        jr nz,pml_no
        inc hl
        inc hl
        ld a,(hl)
        or a
        ret
pml0:
        dec a
        cp 4
        jr nc,pml_no
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld a,(hl)
        or a
        jr z,pml_yes            ; (none drawn yet: the grenades' jobs kept the Expert from ever drawing press 0)
        ld l,(ix+PR_Y)
        ld h,(ix+PR_Y+1)
        or a
        sbc hl,de
        jr nc,pml1
        ex de,hl                ; (its y above the y drawn: the distance)
        ld hl,0
        or a
        sbc hl,de
pml1:
        ld e,b
        ld d,0
        or a
        sbc hl,de
        sbc a,a                 ; (FFh: under PM_LAG)
        inc a
        ret
pml_no:
        xor a
        ret
pml_yes:
        or 1
        ret

; --- (F7t3f) the crates' explosion's turn before the grenades' (map 4: the press's death explosions, msx/boom.asm).
; ed_tick runs gn_tick before bm_tick, and a grenade that moves takes the tick's job each tick: while the thugs' grenades
; flew one after another, bm_tick never found ed_job free, and the press's last explosion stood on the pages (bm_on 2,
; its picture 5, 200 ticks and more in F7t3e's kill lab). The crates' cells' job then waited under its box (msx/far10.asm
; sd_meet: the rollers' cells, cr_jk held), and with it the gantry's. Here, before the grenades' tick, an explosion
; behind (its picture not the one drawn, or over and not taken off) takes the free job as bmt_want and bmt_off would:
; only an explosion a grenade kept waiting acts here (otherwise bm_tick takes its job in the tick its picture changes).
bm_first:
        ld a,(ED_PH)            ; (the explosion's bytes are ED-209's once it comes)
        or a
        ret nz
        ld a,(ED_PH+6)
        or a
        ret nz
        ld a,(ED_PH+2)          ; (bm_on: 2 shown and stepping)
        cp 2
        ret nz
        ld a,(ED_PH+7)          ; (bm_f; 7: over)
        cp 7
        jr nc,bmf_off
        ld hl,ED_PH+9           ; (bm_df: the picture on the pages)
        cp (hl)
        ret z
        ld (ED_PH+10),a         ; (bm_jf)
        ld a,17
        ld (ED_PH+6),a
        ret
bmf_off:
        ld a,3                  ; (bm_on 3: being taken off, its cache back)
        ld (ED_PH+2),a
        ld a,24
        ld (ED_PH+6),a
        ret
