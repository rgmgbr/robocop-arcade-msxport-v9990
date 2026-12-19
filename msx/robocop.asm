; msx/robocop.asm (included by msx/game.asm): RoboCop's logic (task_1a): his states, energy, death
; and new life.

; --- RoboCop (task_1a, $17B50)
; (robo_init: msx/gameinit_far.asm, in the far bank FAR2 since F1, docs/FULL_PORT_PLAN.md)

robocop:
        ld a,(r_state)          ; the stage's end (state 5): nothing touches him, no state change
        cp 5
        jp z,st_end
        call robo_hit           ; player_hit_check ($18184): a touch's knock-back asks for state 4
        ld a,(r_f236)           ; player_state_apply: a change asked last tick
        bit 6,a
        jr z,rc1
        res 6,a
        ld (r_f236),a
        ld a,(r_next)
        ld (r_state),a
        xor a
        ld (r_f237),a
rc1:
        ld a,(r_invul)          ; a new life: ticks without losses, blinking ($FFB54F)
        or a
        jr z,rc2
        dec a
        ld (r_invul),a
rc2:
        ld a,(r_hurt)           ; (a hit's flash ticks: player_put_frame counts them down)
        or a
        jr z,rc3
        dec a
        ld (r_hurt),a
rc3:
        ld hl,(rx)              ; (his place before this tick's moves: $FFB24E, $FFB250)
        ld (r_lastx),hl
        ld hl,(ry)
        ld (r_lasty),hl
        ld a,(r_state)
        or a
        jp z,st_ground
        dec a
        jp z,st_air
        dec a                   ; (A: the state - 2)
        jr z,st_two
        cp 2
        jr z,st_knock
        cp 4
        jp z,st_dying
        dec a                   ; (F7f) state 3 (player_st3 $17DF4): held by map 4's claws, msx/st3.asm in FAR10
        ret nz
        ld hl,st3_10
        jr kb_far

; state 5 (player_st5 $190EA), the stage's end: no control, no touch; he holsters his gun, the whole-
; body frames $38-$47, the step r_walk ($FFB24C) set on the arcade's time by msx/ed209.asm ed_clear
; (a frame every 8 VBLs, $47 held); his lift 0 ($18EAA). st_end_go sets it up (ed_clear, 4 VBLs
; after ED-209 has gone: msx/far2.asm, the fixed code's until room r2).
st_end:
        xor a
        ld (r_lift),a
        ld (r_hurt),a
        ld (r_flash),a
        ld a,(r_walk)
        add a,038h
        ld (r_body),a
        ret
clear_far2:                     ; (ED-209's phase 3, its far bank at A000h) the stage's clear: msx/far2.asm
        ld a,FAR2_BANK
        call mapa
        call ed_clr
        ld a,FAR_BANK
        jp mapa
st_knock:                       ; state 4 (player_st4 $17E2A), knocked back: msx/knock.asm, in FAR10 since F7b
        ld hl,kb_tick           ; (the engine bank FAR5's until then, FAR2's until room r1, FAR's until F4b-2)
        jr kb_far
robo_hit:
        ld hl,kb_hit
kb_far:
        ld a,FAR10_BANK
kb_map:                         ; (F7j6, A = a bank: msx/far10.asm xtp_no maps FAR and jumps to en_passf here)
        call mapa
        jp (hl)

st_two:                         ; state 2 (player_st2 $17D9E: a hostage killed, F5's b2): 49 ticks still, head
        ld hl,st_two19           ; down, msx/cold_far.asm x_st_two in FAR4
        jp cold_jp
st_dying:                       ; state 6 (player_st6 $17E80): his death, msx/cold_far.asm x_st_dying in the
        ld hl,st_dying19         ; set-up bank FAR4 (room r2: the fixed code's until then)
        jp cold_jp

robo_loss:                      ; A = his loss (FUN_735E): none while a new life's, nor while he dies
        ld c,a                  ; ($FF8FB9 bit 0 clear, inferred); energy less it, 0 at least; the hit's
        ld a,(r_state)          ; flash ticks
        cp 5
        ret nc                  ; (5 the stage's end, 6 dying)
rl_i:   ld a,(r_invul)          ; (nf6: on map 3 a call of J5_LO: none from the crane's death on either)
        or a
        ret nz
        ld a,(r_energy)
        if INVULN
        jr rl1                  ; (a cheat build, tools/mkrom.py --invuln: no loss; the hit's flash and
        endif                   ; its knock-back as ever)
        sub c
        jr nc,rl1
        xor a
rl1:
        ld (r_energy),a
        ld a,8
        ld (r_hurt),a
        ret

; state 0, on the ground (player_st0, $17BBC)
st_ground:
        ld a,(r_f237)
        bit 7,a
        jr nz,sg1
        or 080h                 ; set up ($17EC0): no punch, no jump flag
        ld (r_f237),a
        ld a,(r_f236)
        and 0D9h
        ld (r_f236),a
        xor a
sg_w2:  ld (r_walk2),a          ; (nf6: on map 3 a call of J5_SG, which clears the shot's count $FFB24A too, as $17EC0 does)
sg1:
        ld a,(r_seq)
        or a
        jp nz,sg_seq
        ld a,(st_step)          ; (maps 2-7: the tick after the round's gun draw, stage_tune's step 2: the
        or a                    ; joystick cleared once more, the map's tune; msx/far2.asm x_st_after)
        call nz,st_after_w
sg2:                            ; (map 1's gun draw: asked at the tick's end, msx/frame.asm gun_ask; drawn from the
                                ; next tick's state 0 by r_seq, above)
        ld a,(st_one)
        or a
        jr nz,sg_one
        call lift_go_w          ; (on a lift: its ride, msx/lift_far.asm: Z when he rides this tick)
        jr z,sg_c
        call pg_aim_w           ; (the other maps: player_aim by the ground's class, the move with the
        call r_clamp            ; stairs' diagonals, the clamp, player_ground: msx/pground_far.asm)
        call pg_ground_w
        jr sg_c
sg_one:
        call do_aim
        call cr_move            ; (r_move, then the crates: crates.asm)
        call r_clamp
sg_c:
        call r_attack
        call fr_ground
        jp r_jumpcheck

st_after_w:                     ; (FAR2: msx/far2.asm x_st_after)
        ld a,FAR2_BANK
        call mapa
        jp st_after
pg_aim_w:                       ; (FAR10 since F7b: msx/pground_far.asm, FAR5's until then, FAR2's until room r1)
        ld a,FAR10_BANK
        call mapa
pga_j:  jp pg_aim               ; (jy5: on map 4 a jp J4_PA: the conveyor under him: msx/v9k/v9gate4.asm)
pg_ground_w:
        ld a,FAR10_BANK
        call mapa
pgg_j:  jp pg_ground            ; (jy10: on map 4 these two and robo_hit's go to the rules' page: msx/v9k/v9rul4.inc)
pg_air_w:
        ld a,FAR10_BANK
        call mapa
pgx_j:  jp pg_air

do_aim:                         ; player_aim ($18036)
        ld a,(joy)
        and 0Fh
        ld c,a
        ld a,(r_gun)
        or a
        jr nz,ra1
        res 0,c                 ; no gun: up is ignored
ra1:
        ld b,0
        ld hl,dir_tab
        add hl,bc
        ld a,(hl)
        ld (r_dir),a
        cp 4
        jr nz,ra2
        ld a,(r_aim)
        or a
        jr nz,ra2
        ld a,2
        ld (r_aim),a
ra2:
        ld hl,aim_tab
        add hl,bc
        ld a,(hl)
        cp 0FFh
        ret z
        ld hl,r_aim
        cp (hl)
        ret z
        ld (hl),a
        ld hl,r_f236
        res 0,(hl)              ; a turn cancels the shot
        ret
dir_tab:                        ; $180E4: the direction by joystick (ground)
        db 8, 0, 4, 8, 6, 6, 4, 8, 2, 2, 4, 8, 8, 8, 8, 8
aim_tab:                        ; $18164: the aim by joystick (FFh: keep)
        db 0FFh, 0, 0FFh, 0FFh, 6, 7, 6, 0FFh, 2, 1, 2, 0FFh, 0FFh, 0FFh, 0FFh, 0FFh

r_move:                         ; player_move ($18290): 2 px a tick right (direction 2) or left (6)
        ld a,(r_dir)
        cp 2
        ld de,0200h
        jr z,add_rx
        cp 6
        ret nz
        ld de,0FE00h
add_rx:                         ; rx += DE (signed 8.8)
        ld a,d
        rla
        sbc a,a
        ld c,a
        ld hl,rx_f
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

add_ry:                         ; ry += DE (signed 8.8)
        ld a,d
        rla
        sbc a,a
        ld c,a
        ld hl,ry_f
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

r_clamp:                        ; player_clamp ($18450): x within (camera + 16, camera + 240]
        ld hl,(cam_x)
        ld de,WORLD_X0+16
        add hl,de               ; the left edge (world)
        ld de,(rx)
        or a
        sbc hl,de
        jr c,rcl_right          ; edge < x
        add hl,de
        ld (rx),hl
        xor a
        ld (rx_f),a
        ret
rcl_right:
        ld hl,(cam_x)
        ld de,WORLD_X0+240
        add hl,de
        ld de,(rx)
        or a
        sbc hl,de
        ret nc                  ; x <= edge
        add hl,de
        ld (rx),hl
        xor a
        ld (rx_f),a
        ret

r_attack:                       ; player_attack ($184D6): a punch without the gun, else weapon 0
        ld a,(r_f236)
        bit 1,a
        ret nz                  ; punching
        bit 0,a
        jr nz,rat_go            ; a shot under way
        ld a,(joy_new)
        bit 4,a
        ret z
        ld a,(r_gun)
        or a
        jr z,rat_punch          ; ($FFB3C6 & $84: no gun, or an enemy within his fist)
        ld a,(close_any)
        or a
        jr nz,rat_punch
        ld a,(r_nshots)
rb_wr:  call w_room             ; (by weapon: 3 shots, or weapon 1's fan with none on screen; jy5: on map 4 J4_WR)
        ret nc
        xor a
        ld (r_24a),a
        inc a
        ld (r_24b),a            ; one shot a press ($185E6), its sound ($185E7 by weapon: msx/sound.asm
        ld a,(wp_cur)           ; turns 60h + the weapon into $07, $18, $09 or $0A)
        add a,060h
        call sfx
        ld hl,r_f236
        set 0,(hl)
rat_go:
        ld a,(r_24a)
        or a
        jr nz,rat_dec
        ld a,(r_24b)
        or a
        jr nz,rat_fire
        ld hl,r_f236
        res 0,(hl)
        ret
rat_fire:
        dec a
        ld (r_24b),a
        call shot_new
        ld a,3
        ld (r_24a),a
rat_dec:
        ld hl,r_24a
        dec (hl)
        ret
rat_punch:
        ld hl,r_f236
        set 1,(hl)
        xor a
        ld (r_pphase),a
        ld (r_ptime),a
        ret

lift_go_w:                      ; (far calls into msx/lift_far.asm; NZ with no lift in the map)
        ld a,(lf_n)
        or a
        jr nz,lgw1
        inc a
        ret
lgw1:
        ld a,FAR2_BANK
        call mapa
        jp lift_go
lift_w:
        ld a,(lf_n)
        or a
        ret z
        ld a,FAR2_BANK
        call mapa
        jp lift_tick
