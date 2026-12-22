; msx/shots.asm (included by msx/game.asm): RoboCop's shots (weapon 0).

; --- the shots (weapon 0: player_shot_0 $185FE, task_0d $11120)
shot_new:                       ; a shot from the gun's muzzle ($186B2: table $186F4, 11 lower crouched)
        ld a,(wp_cur)           ; (weapon 1: its fan, msx/weapons.asm; weapon 2, maps 2-7: msx/solids.asm
        or a                    ; sd_w2new through the overlay, F5's b4b)
        jr z,sn0
        cp 2                    ; (F7c: weapon 3 too, msx/solids.asm x_sd_w2new)
        jp nc,sdc_w2
        jp w1_new
sn0:
        ld hl,shots
        ld b,NSHOTS
        ld de,SHOT_LEN
sn1:
        ld a,(hl)
        cp 0FFh
        jr z,sn2
        add hl,de
        djnz sn1
        ret
sn2:
        push hl
        pop ix
        ld a,(r_aim)
        ld (ix+0),a
        add a,a
        ld e,a
        ld d,0
        ld hl,muzzle
        add hl,de
        ld e,(hl)               ; dx (signed)
        inc hl
        ld a,(hl)               ; dy (signed)
        ld b,a
        ld a,(r_dir)
        cp 4
        ld a,b
        jr nz,sn3
        add a,11
sn3:
        ld c,a                  ; C = dy
        ld a,e
        ld hl,(rx)
        call add_signed
        ld (ix+2),l
        ld (ix+3),h
        ld a,c
        ld hl,(ry)
        call add_signed
        ld (ix+5),l
        ld (ix+6),h
        xor a
        ld (ix+1),a
        ld (ix+4),a
        ld (ix+7),a
        ld hl,r_nshots
        inc (hl)
        ret
add_signed:                     ; HL += A (signed)
        ld e,a
        rla
        sbc a,a
        ld d,a
        add hl,de
        ret
muzzle:                         ; $186F4 by aim: dx, dy
        db 4,-64, 28,-60, 20,-44, 0,0, 0,0, 0,0, -20,-44, -16,-60
                                ; (the speeds by the shot's code: shot_vel3, msx/ram2.asm)

shots_move:                     ; each shot moves, then goes once off the screen
        ld ix,shots
        ld b,NSHOTS
sm1:
        push bc
        ld a,(ix+0)             ; (F7c: free, FFh, or weapon 3's, codes 48-63: moved by msx/solids.asm w3_tick)
        cp 48
        jp nc,sm_next
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,shot_vel3         ; (RAM3: weapon 1's directions too)
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push hl
        push ix
        pop hl
        inc hl                  ; x
        call add_88
        pop hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        push ix
        pop hl
        inc hl
        inc hl
        inc hl
        inc hl                  ; y
        call add_88
        inc (ix+7)
        ; off the screen: the centre left of the camera + 8 or past it + 263, or above line 8
        ; (K3n) map 1: shot_offscreen's (camera, camera + 304] on both axes ($11376, D6 304: the arcade's shots fly
        ; 32 px past the right edge; MAME on the same keys); maps 2-7 keep the bounds above
        ld a,(st_one)
        or a
        jr nz,sm_one
        if V9K                  ; (m2h2, b16) maps 2-7 through msx/ramx.asm x_sm2x, in ld l,(ix+2)'s 3 bytes (map 1 never
sm_m27: jp sm2x                 ; runs them): map 2 the arcade's shot_offscreen as map 1's (FAR6 x_sm_two), maps 3-7
        else                    ; the bounds below (x_sm2x runs ld l,(ix+2), then sm_m27 + 3)
        ld l,(ix+2)
        endif
        ld h,(ix+3)
        ld de,(cam_x)
        or a
        sbc hl,de
        ld de,WORLD_X0+8
        or a
        sbc hl,de
        jr c,sm_kill
        ld a,h
        or a
        jr nz,sm_kill
        ld l,(ix+5)
        ld h,(ix+6)
        ld de,(v_shy)           ; (WORLD_Y0 + 8 in maps 1 and 5; the vertical maps' view's)
        or a
        sbc hl,de
        jr c,sm_kill
        ld a,h
        or a
        jr nz,sm_kill
sm_gnd: ld a,(ix+0)             ; (maps 2-7, W2-07, and map 1 since K3n: weapons 0 and 1 spent where their point
                                ; is $81 ground, the street or a solid; weapon 2, codes 8-15, has no ground stop:
                                ; F5's b4b)
        and 0F8h
        cp 8
        jr z,sm_next
        ld l,(ix+2)
        ld h,(ix+3)
        ld e,(ix+5)
        ld d,(ix+6)
        call gnd_probe
        cp 3
        jr nz,sm_next
        if V9K
        ld a,0C3h               ; (K3n) its spark two ticks on (shot_fly drew it, then the probe spent it)
        call sk_put
        endif
        jr sm_kill
sm_one: ld l,(ix+2)             ; (K3n) map 1: x - the camera (cam_x + 256) in 1-304, y - its y (v_shy - 8) the same
        ld h,(ix+3)
        ld de,(cam_x)
        or a
        sbc hl,de
        ld de,-(WORLD_X0+1)
        add hl,de
        ld de,304
        or a
        sbc hl,de               ; (unsigned: the negatives too)
        jr nc,sm_kill
        ld l,(ix+5)
        ld h,(ix+6)
        ld de,-(WORLD_Y0+1)     ; (map 1's cam_y: WORLD_Y0)
        add hl,de               ; (y - cam_y - 1: unsigned, the bound below takes the negatives too)
        ld de,304
        or a
        sbc hl,de
        jr c,sm_gnd
sm_kill:
        ld (ix+0),0FFh
        ld hl,r_nshots
        dec (hl)
sm_next:
        ld de,SHOT_LEN
        add ix,de
        pop bc
        dec b
        jp nz,sm1
        ret
add_88:                         ; (HL: fraction, word) += DE (signed 8.8)
        ld a,d
        rla
        sbc a,a
        ld c,a
        ld a,(hl)
        add a,e
        ld (hl),a
        inc hl
        ld a,(hl)
        adc a,d
        ld (hl),a
        inc hl
        ld a,(hl)
        adc a,c
        ld (hl),a
        ret

r_jumpcheck:                    ; $181F2: no energy or no time -> state 6; jump pressed, not crouched ->
        ld a,(r_f236)           ; state 1
        bit 6,a
        ret nz                  ; (a cheat build with --invuln: no hit takes energy, and msx/cheatkeys.inc stops the
        ld a,(r_energy)         ; clock at 0:01, so neither comes; the fixed code had no room for a jr here)
        or a
        jr z,rj0
        ld a,(t_min)
        ld hl,t_sec
        or (hl)
        jr nz,rj1
rj0:
        ld hl,r_f236
        set 6,(hl)
        ld a,6
        ld (r_next),a
        ret
rj1:
        ld a,(joy_new)
        bit 5,a
        ret z
        ld a,(pg_nojump)        ; (the other maps: no jump on a slope nor on a stair flight off its top)
        or a
        ret nz
        ld a,(r_dir)
        cp 4
        ret z
        ld hl,r_f236
        ld a,(hl)
        or 060h
        ld (hl),a
        ld a,1
        ld (r_next),a
        ret

sg_seq:                         ; the gun draw: frames $2F + step, 4 ticks a step ($17BBC, $19086)
        ld a,(r_f237)
        bit 6,a
        jr nz,sq1
        or 040h
        ld (r_f237),a
        xor a
        ld (r_walk),a
        ld (r_walk2),a
        ld a,8
        ld (seq_last),a
sq1:
        ld a,(r_walk)
        add a,02Fh
        ld (r_body),a
        call fr_left
        ld hl,r_walk2
        ld a,(hl)
        inc a
        and 3
        ld (hl),a
        jr nz,sq2
        ld hl,r_walk
        inc (hl)
        ld a,(hl)               ; (its second step: sound $4A)
        dec a
        ld a,04Ah
        call z,sfx
sq2:
        ld a,(seq_last)
        ld b,a
        ld a,(r_walk)
        cp b
        ret c
        ret z
        ld a,1                  ; done: the gun is out
        ld (r_gun),a
        xor a
        ld (r_seq),a
        ld (r_walk2),a
        ld a,4
        ld (r_walk),a
        ld a,(r_f237)
        and 0AFh
        ld (r_f237),a
        ret

; state 1, in the air (player_st1, $17D6C)
st_air:
        ld a,(r_f237)
        bit 7,a
        jr nz,sa1
        ; player_jump_start ($18C66) with the lift $580 and the push $180
        xor a
        ld (rx_f),a
        ld (ry_f),a
        ld h,a
        ld l,a
        ld (r_v254),hl
        ld (r_push),hl
        ld (r_steer),hl
        ld de,0580h
        ld (r_v258),de
        ld bc,0180h             ; BC = the push
        ld a,(r_f236)
        bit 5,a
        jr nz,sj1
        ld (r_v254),de          ; not from the ground (a fall): no lift, half the push
        ld a,(r_f237)
        or 2
        ld (r_f237),a
        ld bc,00C0h
sj1:
        ld a,(r_aim)
        or a
        jr nz,sj2
        ld a,2
        ld (r_aim),a
sj2:
        cp 4
        jr c,sj3
        ld a,(r_f237)
        or 1
        ld (r_f237),a
        xor a
        sub c
        ld c,a
        ld a,0
        sbc a,b
        ld b,a                  ; BC = -BC
sj3:
        ld a,(r_dir)
        and 7
        jr z,sj4
        ld a,(r_f236)
        bit 4,a
        jr nz,sj4
        ld (r_push),bc
sj4:
        ld a,(r_f237)
        or 080h
        ld (r_f237),a
        ld a,(r_f236)
        and 0CFh                ; jump-from-ground and ledge flags off
        ld (r_f236),a
        xor a
        ld (r_walk),a
sa1:
        ; $18D6C: the aim and the steering from the joystick
        ld a,(joy)
        and 0Fh
        ld c,a
        ld b,0
        ld a,(r_gun)
        or a
        jr nz,sa2
        ld a,c                  ; no gun: up, up-left and up-right keep the aim ($222)
        cp 1
        jr z,sa3
        cp 5
        jr z,sa3
        cp 9
        jr z,sa3
sa2:
        ld hl,aim_tab
        add hl,bc
        ld a,(hl)
        cp 0FFh
        jr z,sa3
        ld (r_aim),a
sa3:
        ld a,c
        and 0Ch
        ld hl,0
        cp 4
        jr nz,sa4
        ld hl,0FE80h            ; left: -1.5 px
sa4:
        cp 8
        jr nz,sa5
        ld hl,0180h             ; right: +1.5 px
sa5:
        ld (r_steer),hl
        ; $18DB6: x += steering + push (and the crates' wall: crates.asm); the fall speed grows by 100
sa_ax:  call cr_airx            ; (hw61: on map 3 a call of J5_AX: the clamps' push)
        ld hl,(r_v254)
        ld de,100
        add hl,de
        ld (r_v254),hl
        ld de,(r_v258)
        or a
        sbc hl,de               ; HL = v254 - v258 = the speed (8.8)
        jp m,sa6
        ld a,(r_f237)
        or 2                    ; falling now
        ld (r_f237),a
sa6:
        ld de,(ry)
        push de
        ex de,hl
        call add_ry
        pop de                  ; DE = the old y
        ld hl,(ry)
        or a
        sbc hl,de               ; HL = new - old
        jr c,sa7
        jp m,sa7
        ld a,h
        or a
        jr nz,sa_cap
        ld a,l
        cp 5
        jr c,sa7
sa_cap:                         ; a fall of more than 4 px: 4
        ld hl,4
        add hl,de
        ld (ry),hl
        xor a
        ld (ry_f),a
sa7:
        call r_clamp
        call r_attack
        ld a,(st_one)           ; (the other maps: $18B1E on the arcade's ground, msx/pground_far.asm)
        or a
        jr nz,sa_one
        call pg_air_w
        jr sa8
sa_one:
        ; $18B1E: landing on the street (stage 1: flat at FLOOR_Y)
        ld a,(r_f237)
        bit 1,a
        jr z,sa8
        ld hl,(ry)
        ld de,FLOOR_Y
        or a
        sbc hl,de
        call c,cr_land          ; (above the street: a crate's top, crates.asm)
        jr c,sa8
        ld hl,(r_lastx)         ; (K3l) $18B48 before the landing: falling, a side probe on a solid (x - 12 and
        ld (rx),hl              ; x + 12 at his feet: the street's, or a crate's top) puts x back to its place
        xor a                   ; before the tick's moves ($FFB24E), as pg_air_x on the other maps (MAME: tick 216,
        ld (rx_f),a             ; x 659 kept, y 477 -> 480)
        ld hl,(ry)
        ld a,l
        and 0F8h
        ld l,a
        ld (ry),hl
        xor a
        ld (ry_f),a
        ld hl,r_f236
        set 6,(hl)
        xor a
        ld (r_next),a
        ld a,006h               ; (landed: player_ground's FUN_18B8A, sound $06)
        call sfx
sa8:
        ld a,014h               ; legs in the air
        ld (r_legs),a
        xor a
        ld (r_lift),a
        call fr_left
        jp fr_torso

