; msx/boss6l.asm (M6c3c; included by msx/far29.asm, run from FAR29_BANK at A000h): map 6's two robots' logic, $2A v2
; and $2C v2, a tick at a time, and the ENEMY bar's choice: msx/boss6.asm's first part, moved out of FAR20 unchanged
; (FAR20's room for M6c4). FAR20 reaches it through msx/isr.asm fx_far (msx/boss6.asm x_b6_init, x_b6_tick, x_b6_bar).
;
; (oc5, 2026-12-23) `if V9K`: the V9990 edition (msx/v9k/v9boss8.asm calls it) plays the two robots by the arcade's own numbers and order, where the
; MSX2's text has them at 80 % of their size and one robot at a time: every place, box and muzzle at full size ($D71A, $D176, $BE06, $BE26, $5206),
; their hits by obj_step3 to 5 ($4A40, $54F2, $560E) with their own marks, his fist on both, each hit's green for its tick and the next, their own
; tick whole ($2A, then $2C: handler, shots, fist, touch, death script) after the bar's and the voices' (t02_map6 $980E runs before the objects)

; --- boss6_spawn: both records (their first run the tick after)
x_b6_init:
        ld hl,B6O
        ld b,B6_END-B6O
b6i0:
        ld (hl),0
        inc hl
        djnz b6i0
        ld hl,A6_X
        ld (a6_x),hl
        ld hl,C6_X
        ld (c6_x),hl
        ld hl,B6_Y
        ld (a6_y),hl
        ld (c6_y),hl
        ld a,A6_HP
        ld (a6_hp),a
        ld a,C6_HP
        ld (c6_hp),a
        if V9K
        ld hl,E5_B0
        ld b,E6_END-E5_B0
        else
        ld a,1
        ld (c6_gf),a
        ld hl,E6O               ; (M6c4) the fight's bytes 0; the voices' count 1 (the spawn's tick counted, as
        ld b,E6_END-E6O         ;   msx/boss5.asm b5_vc)
        endif
b6i1:
        ld (hl),0
        inc hl
        djnz b6i1
        if V9K == 0             ; (oc5: from 0, the first voice 16 ticks after the tick they are made in, as MAME's nine fights have it)
        ld a,1
        ld (E6_VC),a
        endif
        ret

        if V9K
; --- (oc5) a tick, in the arcade's order: boss_pair_bar's and boss_voices' ($9BF6, $B9DE) by the state that the last tick left, then $2A whole, then
; $2C whole. A = the robots that were still there as it began (0: the clear's way is free, a tick after the last one's end)
x_b6_tick:
        push ix
        push iy
        ld hl,E5_FT
        call b6_fl
        call b6_fl
        call x_b6_left
        push af
        or a
        call nz,b6_voice
        xor a
        call b6_robot
        ld a,1
        call b6_robot
        pop af
        pop iy
        pop ix
        ret

b6_robot:                       ; A = the robot: its part of task_19 ($47BE to $47FA): its handler, obj_step3 to 5 where it stands then, obj_step6; one
        ld (E6_R),a             ;   whose energy is 0 has step 6 alone, from the kill's own tick on
        call b6_rix
        ld a,(iy+0)             ; (+$2B, a hit's green: that tick and the next, at the kill too)
        or a
        jr z,b6r1
        dec (iy+0)
b6r1:   ld a,(ix+12)
        or a
        jr z,b6_death
        ld a,(E6_R)
        or a
        ld hl,a6_logic
        jr z,b6r2
        ld hl,c6_logic
b6r2:   call jp_hl
        call b6_hits
        call b6_rix
        ld a,(ix+12)
        or a
        ret nz
; --- the death script (obj_step6 $4DAA, death_scripts $4FB8 -> $50BC for both), IX = its record: a pair a step: an explosion (kind 2, sound $25) at
; $5206's place from its feet, never mirrored, then t + 1 ticks; after the 32nd it is gone (FFh). It is drawn with frame 1 from the first one on, and
; its gun where its last living frame had it ($4F22: +$12 alone is written): e5_lf keeps that frame for the drawing (msx/v9k/v9rob8.asm)
b6_death:
        ld a,(ix+14)
        inc a
        ret z                   ; (gone)
        dec a
        jr nz,b6d0
        ld (ix+15),a
        inc (ix+14)
        ld a,(ix+4)
        ld (iy+E5_LF),a
        ld (ix+4),1
b6d0:   ld a,(ix+15)
        or a
        jr z,b6d1
        dec (ix+15)
        ret
b6d1:
        ld a,(ix+14)
        cp 33
        jr c,b6d2
        ld (ix+14),0FFh
        ret
b6d2:
        inc (ix+14)
        ld c,a                  ; the pair + 1
        ld b,0
        ld hl,b6_dtab-1
        add hl,bc
        ld a,(hl)
        ld (ix+15),a
        ld hl,b6_boom-2
        add hl,bc
        add hl,bc
        ld c,(hl)
        inc hl
        ld b,(hl)
        xor a
        call b6_plr
        call ex_spawn           ; (this round's table of explosions; it asks for no sound)
        ld a,025h
        jp sfx
b6_plr:                         ; IX's robot, A = 0 or its facing, C, B = dx, dy: HL, DE = the world place
        ld l,(ix+0)
        ld h,(ix+1)
        ld e,(ix+2)
        ld d,(ix+3)
        jp b6_place

        else
; --- a tick: $2A, then $2C (the arcade's slots 0 and 1). A = the robots still there (0: both gone)
x_b6_tick:
        push ix
        push iy
        call a6_tick
        call c6_tick
        xor a                   ; (M6c4) their hits and the touch (obj_step3-5), then boss_voices while either is there
        call b6_hits            ;   (t02_map6 $980E's state 4)
        ld a,1
        call b6_hits
        call x_b6_left
        or a
        jr z,h6t1
        push af
        call b6_voice
        pop af
h6t1:
        pop iy
        pop ix
        ret
        endif
x_b6_left:
        ld c,0
        ld a,(a6_die)
        inc a
        jr z,b6t1
        inc c
b6t1:
        ld a,(c6_die)
        inc a
        jr z,b6t2
        inc c
b6t2:
        ld a,c
        ret

; --- boss_pair_bar ($9BF6): the ENEMY bar shows $2A's energy unless $2C is there with more (or $2A is gone).
; A = the energy shown (0: neither there)
x_b6_bar:
        ld a,(c6_die)
        inc a
        ld c,0
        jr z,b6b1
        ld a,(c6_hp)
        ld c,a
b6b1:
        ld a,(a6_die)
        inc a
        ld a,c
        ret z
        ld a,(a6_hp)
        cp c
        ret nc
        ld a,c
        ret

; ===== $2A v2 (obj_2a, actions $C1DC; msx/boss5.asm's b5_logic at variant 2)
        if V9K == 0
a6_tick:
        ld a,(a6_die)
        or a
        jr nz,a6_death
        ld a,(a6_hp)
        or a
        jr nz,a6_logic
        ld a,1
        ld (a6_die),a
        xor a
        ld (a6_dw),a
a6_death:
        ld hl,a6_die
        ld de,a6_dw
        ld bc,a6_face
        jp b6_death
        endif

a6_logic:
        ld a,(a6_act)
        or a
        jr nz,a6_walk
        ld hl,(a6_tk)           ; 0 ($BFF0): on its first tick frame 1, facing left, +$3A x, 120 ticks (v2)
        ld a,h
        or l
        jr nz,a6a1
        inc a
        ld (a6_f),a
        ld (a6_face),a
        ld hl,(a6_x)
        ld (a6_x0),hl
        ld hl,120
a6a1:
        dec hl
        ld (a6_tk),hl
        ld a,h
        or l
        ret nz
        inc a
        ld (a6_act),a
        ret
a6_walk:                        ; 1 left, 2 right: 144 px from where it began (v2), a stride every 9 ticks
        ld hl,a6_tk
        call b6_wbeg
        xor a
        ld (a6_vx),a
        ld hl,(a6_x)
        ld de,(a6_x0)
        call b6_far
        jr c,a6w3
        ld hl,a6_act            ; that far: the other action, nothing else this tick
        jp b6_turn
a6w3:
        ld hl,a6_str
        ld a,(hl)
        or a
        jr z,a6w4
        dec (hl)
        jr a6_attack
a6w4:
        ld a,(a6_act)
        call b6_sv
        ld (a6_vx),a
        ld hl,a6_f
        ld de,a6_face
        call b6_stride
        ld a,8
        ld (a6_str),a
a6_attack:                      ; v2a_attack ($C0CA), then the mover's stride
        call a6_fire
        ld hl,a6_x
        ld a,(a6_vx)
        jp b6_move

a6_fire:                        ; +$1C 4 on frame 1 or 5 ($BDBC 0): it faces him; walking left a type-8 shot
        ld a,(a6_str)           ; (obj_muzzle's $6F92 record: speed 64, direction 0, mirrored), walking right a
        cp 4                    ; type-7 lob ($718: speed 24) from $BE06 - (40, 34), + this tick's stride
        ret nz
        ld a,(a6_f)
        cp 1
        jr z,a6f0
        cp 5
        ret nz
a6f0:
        ld hl,(rx)              ; +$14: he is left of it (rx < x)
        ld de,(a6_x)
        or a
        sbc hl,de
        ld a,0
        rla
        ld (a6_face),a
        ld a,(a6_f)
        dec a
        add a,a
        ld e,a
        ld d,0
        ld a,(a6_act)
        cp 1
        jr nz,a6_lob
        if V9K == 0
        push de                 ; proj_spawn's view gate on the arcade's place (x +- 58), as msx/boss5.asm's
        ld bc,58
        call a6_place0
        call b6_out
        pop de
        ret c
        endif
        ld hl,a6_shot
        add hl,de
        ld c,(hl)
        inc hl
        ld b,(hl)
        call a6_place0
        ld a,(a6_face)          ; direction 0, mirrored: 8
        add a,a
        add a,a
        add a,a
        ld c,8
        ld b,64
        jp b6_pj
a6_lob:
        if V9K == 0
        push de                 ; (the view gate on the arcade's place: x +- ($BE06's 35 - 40) + the stride)
        ld bc,-5 & 0FFh
        call a6_place0
        ld a,(a6_vx)
        call b6_addx
        call b6_out
        pop de
        ret c
        endif
        ld hl,a6_lobt
        add hl,de
        ld c,(hl)
        inc hl
        ld b,(hl)
        call a6_place0
        ld a,(a6_vx)
        call b6_addx
        ld a,(a6_face)          ; 11 when he is left of it (its facing then), else 13
        add a,a
        ld c,a
        ld a,0Dh
        sub c
        ld c,7
        ld b,24
        jp b6_pj

a6_place0:                      ; C = dx (facing right), B = dy: HL = x +- dx, DE = y + dy
        ld a,(a6_face)
        ld hl,(a6_x)
        ld de,(a6_y)
        jp b6_place

        if V9K                  ; (oc5) by body 1-8, from the feet: the type-8 shot's place ($6F92, the bob of $BE06), the lob's ($BE06 - (40, 34))
a6_shot:
        db 58,-52, 58,-55, 58,-58, 58,-58, 58,-52, 58,-55, 58,-58, 58,-58
a6_lobt:
        db -5,-108, -5,-111, -5,-114, -5,-114, -5,-108, -5,-111, -5,-114, -5,-114
        else
a6_shot:                        ; by body 1-8: the type-8 shot's place from the feet ($6F92 at 80 %, msx/boss5.asm's)
        db 46,-42, 46,-44, 46,-46, 46,-46, 46,-42, 46,-44, 46,-46, 46,-46
a6_lobt:                        ; by body 1-8: the type-7 lob's place from the feet ($BE06 - (40, 34) at 80 %)
        db -4,-86, -4,-89, -4,-91, -4,-91, -4,-86, -4,-89, -4,-91, -4,-91
        endif

; ===== $2C v2 (obj_2c, ed209_actions $B946; the smoke and the retreat are variant 1's only)
        if V9K == 0
c6_tick:
        ld a,(c6_die)
        or a
        jr nz,c6_death
        ld a,(c6_hp)
        or a
        jr nz,c6_logic
        ld a,1
        ld (c6_die),a
        xor a
        ld (c6_dw),a
c6_death:
        ld hl,c6_die
        ld de,c6_dw
        ld bc,c6_face
        jp b6_death
        endif

c6_logic:
        ld a,(c6_act)
        or a
        jr nz,c6_walk
        ld hl,(c6_tk)           ; 0 ($B688): first tick frame 1, facing variant & 1 (right), gun frame 1, 48 ticks
        ld a,h
        or l
        jr nz,c6a1
        inc a
        ld (c6_f),a
        ld (c6_gf),a
        xor a
        ld (c6_face),a
        ld hl,(c6_x)
        ld (c6_x0),hl
        ld hl,48
c6a1:
        dec hl
        ld (c6_tk),hl
        ld a,h
        or l
        ret nz
        ld a,2                  ; then action = its variant: right first
        ld (c6_act),a
        ret
c6_walk:                        ; 1 ($B6FC) left, 2 ($B888) right: 144 px ($B76C[2]), then the gun
        ld hl,c6_tk
        call b6_wbeg
        xor a
        ld (c6_vx),a
        ld hl,(c6_x)
        ld de,(c6_x0)
        call b6_far
        jr c,c6w3
        ld hl,c6_act
        jp b6_turn
c6w3:
        ld hl,c6_str
        ld a,(hl)
        or a
        jr z,c6w4
        dec (hl)
        jr c6_attack
c6w4:
        ld a,(c6_act)           ; FUN_B956: +$1C 8, the frame, the stomp's sound
        call b6_sv
        ld (c6_vx),a
        ld hl,c6_f
        ld de,c6_face
        call b6_stride
        ld a,8
        ld (c6_str),a
c6_attack:
        call c6_gun
        ld hl,c6_x
        ld a,(c6_vx)
        jp b6_move

c6_gun:                         ; FUN_B772: every 64 ticks at 32 the aim, at 32, 28 and 24 a shell (type 5), none
        ld hl,c6_gc             ; while v2 walks left
        ld a,(hl)
        or a
        jr nz,c6g1
        ld a,64
c6g1:
        dec a
        ld (hl),a
        cp 32
        jr z,c6_aim
        cp 28
        jr z,c6_fire
        cp 24
        ret nz
        jr c6_fire
c6_aim:                         ; obj_dir16 from (x, y - 80): $BDC6's facing, direction and gun frame
        ld hl,(c6_x)
        ld (en_x),hl
        ld hl,(c6_y)
        ld de,-80
        add hl,de
        ld (en_y),hl
        call en_dir16
        and 15
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,c6_aims
        add hl,de
        ld a,(hl)
        ld (c6_face),a
        inc hl
        ld a,(hl)
        ld (c6_dir),a
        inc hl
        ld a,(hl)
        ld (c6_gf),a
c6_fire:                        ; at the gun's place + its frame's muzzle (dx mirrored), + this tick's stride
        ld a,(c6_act)
        dec a
        ret z                   ; (v2 walking left: no shell)
        if V9K == 0
        ld a,(c6_gf)            ; proj_spawn's view gate on the arcade's place: x +- ($BE06's 35 + $BE26's dx)
        dec a                   ; + the stride (its y always in the view at the fight's floor)
        ld e,a
        ld d,0
        ld hl,c6_mz100
        add hl,de
        ld c,(hl)
        ld a,(c6_face)
        ld hl,(c6_x)
        ld de,(c6_y)
        call b6_place
        ld a,(c6_vx)
        call b6_addx
        call b6_out
        ret c
        endif
        ld a,(c6_f)
        dec a
        add a,a
        ld e,a
        ld d,0
        ld hl,c6_gun_at
        add hl,de
        ld c,(hl)
        inc hl
        ld b,(hl)
        ld a,(c6_gf)
        dec a
        add a,a
        ld e,a
        ld hl,c6_muzzle
        add hl,de
        ld a,(hl)
        add a,c
        ld c,a
        inc hl
        ld a,(hl)
        add a,b
        ld b,a
        ld a,(c6_face)
        ld hl,(c6_x)
        ld de,(c6_y)
        call b6_place
        ld a,(c6_vx)
        call b6_addx
        if V9K == 0
        call b6_clampx
        endif
        ld a,(c6_dir)
        ld c,5
        if V9K
        call b6_pjg             ; (oc5) its flash, for three ticks: one of two, the last shell's may stand yet by its spark (a shell every 4 ticks)
        ret nz
        push ix
        ld a,b
        call eb_fire
        pop hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld b,h
        ld hl,E5_FT
        ld a,(hl)
        or a
        jr z,c6fr0
        inc hl
        inc hl
c6fr0:  push hl
        inc hl
        ld (hl),b
        call b6_spk
        ld a,(hl)               ; (it may strike in this very tick)
        or a
        ld a,3
        jr z,c6fr1
        or 80h
c6fr1:  pop hl
        ld (hl),a
        ret
b6_fl:  ld a,(hl)               ; HL -> a flash at $2C's gun: a tick less, or as it stands while its shell is a spark (HL -> the next one)
        inc hl
        or a
        jr z,b6f4
        push hl
        call b6_spk
        jp m,b6f1
        dec a
        jr z,b6f2
        inc (hl)
        dec (hl)
        jr z,b6f2
        or 80h
        jr b6f2
b6f1:   inc (hl)
        dec (hl)
        jr nz,b6f3
        xor a
b6f2:   pop hl
        push hl
        dec hl
        ld (hl),a
b6f3:   pop hl
b6f4:   inc hl
        ret
b6_spk: ld l,(hl)               ; HL -> a flash's second byte: -> the ticks of its shell's spark (S and Z kept)
        ld h,eb_tab/4096
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        set 2,l
        set 3,l
        ret
        else
        jp eb_fire              ; (its view gate, as proj_spawn's: no shell, no sound past the view's edge)
        endif

c6_aims:                        ; $BDC6 by direction 0-15: its facing, the shells' direction, the gun frame
        db 0,1,1,0, 0,1,1,0, 0,2,2,0, 0,3,3,0, 0,3,3,0, 1,5,3,0, 1,6,2,0, 1,7,1,0
        db 1,7,1,0, 1,7,1,0, 1,7,1,0, 1,7,1,0, 1,7,1,0, 0,1,1,0, 0,1,1,0, 0,1,1,0
        if V9K
c6_gun_at:                      ; (oc5) $BE06 by body frame 1-8, $BE26 by gun frame 1-3
        db 35,-74, 35,-77, 35,-80, 35,-80, 35,-74, 35,-77, 35,-80, 35,-80
c6_muzzle:
        db 18,5, 9,22, -6,38
        else
c6_gun_at:                      ; $BE06 at 80 % by body frame 1-8 (msx/ed25.asm e5_gun_at)
        db 28,-59, 28,-62, 28,-64, 28,-64, 28,-59, 28,-62, 28,-64, 28,-64
c6_muzzle:                      ; $BE26 at 80 % by gun frame 1-3
        db 14,4, 7,18, -5,30
c6_mz100:                       ; the arcade's $BE06 + $BE26 dx by gun frame 1-3 (35 + 18, 9, -6: the view gate)
        db 53,44,29
        endif

; ===== shared by both
b6_wbeg:                        ; HL -> +$1A: on a walk's first tick +$1A 1 and +$3A = x (HL + 3 is +$3A, HL - 7 x)
        ld a,(hl)
        inc hl
        or (hl)
        ret nz
        dec hl
        ld (hl),1
        ld de,-7
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld bc,9
        add hl,bc
        ld (hl),e
        inc hl
        ld (hl),d
        ret
b6_far:                         ; HL = x, DE = +$3A: NC when |x - +$3A| >= 144 ($C0C4[2], $B76C[2])
        or a
        sbc hl,de
        call c,neg_hl
        ld de,144
        or a
        sbc hl,de
        ret
b6_turn:                        ; HL -> its action: the other one, +$1A 0 (HL + 1)
        ld a,(hl)
        xor 3
        ld (hl),a
        inc hl
        xor a
        ld (hl),a
        inc hl
        ld (hl),a
        ret
b6_sv:                          ; A = the action: A = this tick's stride (1: -16, 2: +16)
        dec a
        ld a,-16
        ret z
        ld a,16
        ret
b6_stride:                      ; A = the stride, HL -> the frame, DE -> the facing: the frame + 1 walking its
        rlca                    ; facing's way, else - 1 (1-8 round); its stomp on frames 1 and 5: sound $20
        and 1                   ; (1: to the left)
        ex de,hl
        cp (hl)
        ex de,hl
        jr nz,b6s1
        inc (hl)
        ld a,(hl)
        cp 9
        jr c,b6s2
        ld (hl),1
        jr b6s2
b6s1:
        dec (hl)
        jr nz,b6s2
        ld (hl),8
b6s2:
        ld a,(hl)
        cp 1
        jr z,b6s3
        cp 5
        if V9K
        jr nz,b6s4
b6s3:
        ld (iy+E5_GS),0
        else
        ret nz
b6s3:
        endif
        ld a,020h
        jp sfx
        if V9K                  ; (oc5) on a stride without a stomp: the rest of its shot's sound ($34 the lob's, $36 the cannon's, from 5 ticks on:
b6s4:   ld a,(iy+E5_GS)         ;   tools/v9k/om4/mkr7sfx.py's rows), when another sound has cut it in the one slot; the arcade's goes on on a voice of
        or a                    ;   its own (msx/boss5.asm b5s4). None for $2C: its byte is always 0
        ret z
        ld c,a
        ld a,(pcm_s+16)         ; (msx/sound.asm PS_CMD: the slot's last command)
        cp c
        ret z
        cp 014h
        ret z
        cp 00Ah
        ret z
        cp 020h                 ; (ck8b) the other robot's stomp has the slot, 8 or 9 ticks old: its loud 0.2 s are over, and it would keep the rest out
        ld a,01Fh               ;   as long as both live (msx/boss5.asm b5s4's way)
        call z,sfx
        ld a,c
        jp sfx
        endif
b6_move:                        ; HL -> x, A = the stride: x + A (the mover)
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld a,(hl)
        add a,e
        ld (hl),a
        inc hl
        ld a,(hl)
        adc a,d
        ld (hl),a
        ret
b6_addx:                        ; HL + A (signed)
        push de
        ld e,a
        rla
        sbc a,a
        ld d,a
        add hl,de
        pop de
        ret
b6_place:                       ; A = the facing, HL = x, DE = y, C = dx (facing right), B = dy: HL = x +- dx,
        or a                    ; DE = y + dy
        ld a,c
        jr z,b6p1
        neg
b6p1:
        call b6_addx
        ex de,hl
        ld a,b
        call b6_addx
        ex de,hl
        ret
        if V9K == 0             ; (oc5: every place is the arcade's own, and eb_fire's gate is proj_spawn's)
b6_clampx:                      ; HL = a world x (80 %) kept in the camera's view (the arcade's place passed the gate:
        push af                 ; its 80 % place, nearer the feet, may lie a few pixels past the view's edge, where
        push de                 ; eb_fire would drop a shot the arcade makes)
        ex de,hl
        ld hl,(cam_x)
        inc h                   ; (the view's left: cam_x + 256)
        push hl
        ex de,hl
        or a
        sbc hl,de               ; x - the left
        jr c,b6c_lo
        ld a,h
        or a
        jr nz,b6c_hi
        add hl,de
        pop de
        jr b6c_end
b6c_lo:
        pop hl
        jr b6c_end
b6c_hi:
        pop hl
        ld de,255
        add hl,de
b6c_end:
        pop de
        pop af
        ret
b6_out:                         ; HL = a world x: carry when it lies out of the camera's view (cam_x + 256, 256 px)
        ld de,(cam_x)
        or a
        sbc hl,de
        ld de,256
        or a
        sbc hl,de
        ret c
        ld a,h
        or a
        ret z
        scf
        ret

        endif
        if V9K
; --- (oc5) $2A's two shots: A = the direction, C = the type (8 the cannon's, 7 the lob), HL = x, DE = y: proj_spawn's gates asked first (he is not dying,
; the place is in the view), for the one slot of the effects still plays its stomp of four ticks ago, which would keep the shot's sound out: that is
; stopped, then eb_fire makes the shot in the first free record (msx/v9k/v9gate5.asm j7_sp: its own speed, its first step) and asks for its sound.
; Made: E5_GS = the rest of that sound (b6s4)
b6_pj:
        call b6_pjg
        ret nz
        ld a,(pcm_s+16)         ; (msx/sound.asm PS_CMD)
        cp 020h
        ld a,01Fh
        call z,sfx
        ld a,b
        push ix
        push bc
        call eb_fire
        pop bc
        pop ix
        ld a,(ix+0)
        cp c
        ret nz                  ; (not made: the arcade's 20 places are taken)
        add a,a                 ; type 7 $34, 8 $36
        add a,034h-2*7
        ld (E6O+E5_GS),a
        ret
b6_pjg:                         ; the gates: Z: a shot at HL, DE can be made, in the record IX; B = A, its direction (C, DE, HL kept)
        ld b,a
        ld a,(r_state)
        cp 6
        jr z,b6jn
        push de
        push hl
        ld de,(cam_x)
        inc d                   ; (the view's left: cam_x + 256)
        or a
        sbc hl,de
        ld a,h
        pop hl
        pop de
        push de
        push hl
        ld hl,(cam_y)
        ex de,hl
        or a
        sbc hl,de
        or h
        pop hl
        pop de
        ret nz                  ; (out of the view: no shot, no sound)
        push de
        ld ix,eb_tab            ; the record that eb_fire will take
        ld de,EB_LEN
        ld a,EB_N
b6j1:
        inc (ix+0)
        dec (ix+0)
        jr z,b6j2
        add ix,de
        dec a
        jr nz,b6j1
        inc a
b6j2:
        pop de
        ret
b6jn:   or a
        ret
        else
; --- proj_spawn ($6FB2) as msx/boss5.asm b5_pj: A = the direction, C = the type, HL = x, DE = y, B = the speed:
; eb_fire's record (the first free one; none: none, as the arcade's 20 slots full), then its velocity: the speed
; through proj_speed_by_dip ($768A: Hard + a quarter, Hardest + a half; not for type 7) x the direction's units
b6_pj:
        call b6_clampx
        push af
        push hl
        ld ix,eb_tab
        ld hl,EB_LEN
        ex de,hl
        ld a,EB_N
b6j1:
        inc (ix+0)
        dec (ix+0)
        jr z,b6j2
        add ix,de
        dec a
        jr nz,b6j1
        pop hl
        pop af
        ret
b6j2:
        ex de,hl
        pop hl
        pop af
        push ix
        push bc
        call eb_fire
        pop bc
        pop ix
        ld a,(ix+0)
        cp c
        ret nz                  ; (not made: out of the view)
        ld e,b
        ld a,c
        cp 7
        jr z,b6j3
        if DIFF == 2
        srl b
        srl b
        ld a,e
        add a,b
        ld e,a
        endif
        if DIFF == 3
        srl b
        ld a,e
        add a,b
        ld e,a
        endif
b6j3:
        ld d,0                  ; DE = the speed
        ld a,(ix+1)
        add a,a
        ld c,a
        ld b,0
        ld hl,b6_units
        add hl,bc
        ld a,(hl)
        inc hl
        push hl
        call b6_mul
        ld (ix+8),l
        ld (ix+9),h
        pop hl
        ld a,(hl)
        call b6_mul
        ld (ix+10),l
        ld (ix+11),h
        ret
b6_mul:                         ; HL = A (signed) x DE (DE kept)
        or a
        push af
        jp p,b6m1
        neg
b6m1:
        ld hl,0
        ld b,8
b6m2:
        add hl,hl
        rla
        jr nc,b6m3
        add hl,de
b6m3:
        djnz b6m2
        pop af
        ret p
        ld a,h
        cpl
        ld h,a
        ld a,l
        cpl
        ld l,a
        inc hl
        ret
b6_units:                       ; $70D2's units by direction (msx/bullets.asm eb_vel's)
        db 48,0, 45,24, 34,45, 24,59, 0,64, -19,59, -34,45, -45,24
        db -48,0, -45,-24, -34,-45, -19,-59, 0,-64, 19,-59, 34,-45, 45,-24

; --- the death script (obj_step6 $4DAA, death_scripts $4FB8 -> $50BC for both): HL -> its die byte, DE -> the pair's
; ticks, BC -> its facing (x at BC - 5, y at BC - 3): a pair a step, an explosion (kind 2, sound $25) at $5206's place
; (80 %) from its feet, then t + 1 ticks; after the 32nd it is gone (FFh)
b6_death:
        ld a,(hl)
        inc a
        ret z                   ; (gone)
        ld a,(de)
        or a
        jr z,b6d1
        dec a
        ld (de),a
        ret
b6d1:
        ld a,(hl)
        cp 33
        jr c,b6d2
        ld (hl),0FFh
        ret
b6d2:
        inc (hl)
        push bc                 ; A = the pair + 1
        ld c,a
        ld b,0
        ld hl,b6_dtab-1
        add hl,bc
        ld a,(hl)
        ld (de),a
        ld hl,b6_boom-2
        add hl,bc
        add hl,bc
        ld c,(hl)
        inc hl
        ld b,(hl)
        pop hl                  ; HL -> its facing
        ld a,(hl)
        dec hl
        dec hl
        ld d,(hl)
        dec hl
        ld e,(hl)               ; DE = y
        dec hl
        push de
        ld d,(hl)
        dec hl
        ld e,(hl)
        ex de,hl                ; HL = x
        pop de
        call b6_place
        jp ex_spawn             ; (msx/weapons.asm x_ex_spawn: a sprite explosion; sound $25 there)
        endif

b6_dtab:                        ; $50BC's t by pair (F2, t; the explosion kind 2 each), t + 1 ticks
        db 2,2,2,2,4,2,4,2,4,2,2,2,2,4,2,2,4,2,4,2,2,4,2,4,2,2,2,2,6,2,2,4
        if V9K
b6_boom:                        ; (oc5) $5206 by pair: dx, dy
        db 0,16, 24,8, -24,8, 44,12, -44,12, 8,-4, -8,-4, 16,-24, -16,-24, 0,16, 24,8, -24,8, 44,12, -44,12
        db 0,-32, 16,-40, -16,-40, 8,-4, -8,-4, 0,-48, 20,-56, -20,-56, 16,-24, -16,-24, 0,-64, 12,-68
        db -12,-68, 28,-72, -28,-72, 0,-32, 16,-40, -16,-40
        else
b6_boom:                        ; $5206 by pair at 80 %: dx (facing right), dy (msx/ed25.asm e5_boom's)
        db 0,13, 19,6, -19,6, 35,10, -35,10, 6,-3, -6,-3, 13,-19, -13,-19, 0,13, 19,6, -19,6, 35,10, -35,10
        db 0,-26, 13,-32, -13,-32, 6,-3, -6,-3, 0,-38, 16,-45, -16,-45, 13,-19, -13,-19, 0,-51, 10,-54
        db -10,-54, 22,-58, -22,-58, 0,-26, 13,-32, -13,-32
        endif


; ===== (M6c4) their hits, the touch, the flashes asked for, the points and the voices: msx/boss5.asm b5_hits' rules for
; each robot alive (REA: hit_boxes $D334's entries for $2A and $2C are ED-209's $D71A, as $2D's; the touch table $CCD0's
; are ED-209's $D176, as $2D's). His shots on its head and body (1 a shot, weapon 2's 4, weapon 3's 12; sound $1D), his
; punch on its body (4, sound $0B, once a punch), its touch (his loss 10 x DAMAGE_X, knocked back 32 px, its loss 1,
; 24 ticks apart, not while he is knocked back). A hit asks for its flash (e6_fq: msx/boss6.asm's job draws it once its
; body is in its home, never skipped; none while away, the pictures frozen). At 0: its points (6,000 for $2A, 1,000 for
; $2C: points_table $1DBA, codes $5A and $5C) and its death script's first pair this tick (obj_damage_d7: b5_fight's)
        if V9K
; --- (oc5) obj_step3 to 5 on E6_R's robot, where its handler has just left it. A kill does not end them: task_19 asks for +$16 once, before them, so
; in the kill's own tick his fist and the touch are still tried, and a second blow at 0 pays again ($4BA2's tail)
b6_hits:
        ld hl,(cam_y)           ; 1. his shots ($4A40): none while the robot stands above the view's top
        ld de,B6_Y+1
        or a
        sbc hl,de
        jr nc,h6_fist
        xor a
h6s1:   ld (E5_K),a             ; each of his shots, in its slot's order
        call h6_sx
        ld a,(ix+0)
        inc a
        jr z,h6s8               ; (a free slot: nothing)
        call w2_bit             ; (the slots' own marks of weapons 2 and 3 are put aside: the arcade's mark is the object's, below)
        ld a,(hl)
        push hl
        push af
        ld (hl),0
        call b6_rix
        call b6_hbx             ; its head's box, then its body's
        push hl
        call h6_box
        pop hl
        jr nz,h6s2
        ld de,4
        add hl,de
        call h6_box
h6s2:   pop bc
        pop hl
        ld (hl),b
        push af
        call b6_rix
        pop af
        jr nz,h6s3
        ld (iy+E5_MK),a         ; (+$2A: a live shot beside it clears it, whichever slot it is in)
        jr h6s8
h6s3:   cp 4                    ; A = the loss: 1 (weapons 0 and 1: the shot is spent, msx/enemies.asm sth3), 4, 12 (2 and 3: it flies on)
        jr c,h6s4
        ld c,a
        ld a,(E5_K)
        inc a
        cp (iy+E5_MK)
        jr z,h6s8               ; (this one has been in it since the last tick)
        ld (iy+E5_MK),a
        ld a,c
        jr h6s5
h6s4:   ld a,(E6_R)             ; ($1D: sound_class 2, ED-209's alone)
        or a
        ld a,01Dh
        call nz,sfx
        ld a,1
h6s5:   call b6_damage
        ld a,(ix+12)
        or a
        jr z,h6_fist            ; (+$16: the rest of his shots fly on)
h6s8:   ld a,(E5_K)
        inc a
        cp NSHOTS
        jr c,h6s1
h6_fist:                        ; 2. his fist ($54F2), on both of them; its box never reaches the head's (he would have to be 57 px up)
        ld a,(r_aim)
        or a
        jr z,b6_touch           ; (nothing at all: the punch's mark stays)
        call fist_box
        call b6_rix
        call b6_hbx
        ld de,4
        add hl,de
        call b6_boxb
        call box_hit
        push af
        call b6_rix
        ld a,(r_f236)
        bit 1,a
        jr z,h6f1
        ld a,(r_state)
        cp 2
        jr c,h6f2
h6f1:   ld (iy+1),0             ; not punching: the mark goes; within its reach his attack is a punch ($FFB3C6 bit 2)
        pop af
        jr z,b6_touch
        ld a,1
        ld (close_any),a
        jr b6_touch
h6f2:   pop af
        jr z,b6_touch
        ld a,(iy+1)
        or a
        jr nz,b6_touch
        inc (iy+1)              ; once a punch: the spark, $0B, 4
        call pk_set
        ld a,00Bh
        call sfx
        ld a,4
        call b6_damage
b6_touch:                       ; 3. the touch ($560E): not while he draws or holsters his gun, nor in his state 4
        ld a,(r_seq)
        and 3
        ret nz
        ld a,(r_state)
        cp 4
        ret z
        call b6_rix
        ld a,(iy+2)
        or a
        jr z,h6u1
        dec (iy+2)
        ret
h6u1:
        call robo_body
        call b6_rix
        call b6_fg
        ld e,a
        ld d,0
        ld hl,b6_tchi
        add hl,de
        ld e,(hl)
        ld hl,b6_tch
        add hl,de
        ld b,(hl)
        inc hl
h6u2:
        push bc
        push hl
        call b6_boxb
        call box_hit
        pop hl
        pop bc
        jr nz,h6u3
        inc hl
        inc hl
        inc hl
        inc hl
        djnz h6u2
        ret
h6u3:
        call b6_rix
        ld (iy+2),24
        ld a,1                  ; its own loss first, his, then the knock: none in a new life's ticks, and the tick's first toucher's side holds
        call b6_damage
        ld a,10*DAMAGE_X
        call robo_loss
        ld a,(r_invul)
        ld hl,r_knock
        or (hl)
        ret nz
        ld (hl),32
        ld l,(ix+0)
        ld h,(ix+1)
        ld (r_kfrom),hl
        ret
b6_damage:                      ; obj_damage ($4BA2) for A: the green, its energy less A (0 at least); at 0 its points: 6,000 for $2A, 1,000 for $2C
        ld c,a
        call b6_rix
        ld (iy+0),2
        ld a,(ix+12)
        sub c
        jr nc,h6d1
        xor a
h6d1:   ld (ix+12),a
        ret nz
        ld a,(E6_R)
        or a
        ld de,06000h
        jr z,h6d2
        ld de,01000h
h6d2:   call score_de
        jr b6_rix
h6_sx:                          ; IX = his shot E5_K
        ld a,(E5_K)
        add a,a
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld ix,shots
        add ix,de
        ret
h6_box:                         ; HL -> a box of the robot's: his shot E5_K on it: NZ and A = the loss (msx/enemies.asm shot_hit, this shot alone)
        call b6_boxb
        call h6_sx
        ld b,1
        jp sth1
        else
b6_hits:                        ; A = the robot
        ld (E6_R),a
        call b6_rix
        ld a,(ix+14)            ; (its death script, or gone: none)
        or a
        ret nz
        ld a,(ix+12)
        or a
        ret z
        call b6_hbx
        ld b,2
h6h1:
        push bc
        push hl
        call b6_boxb
        call b6_hshot
        jr z,h6h3
        cp 4
        jr z,h6h2
        cp 12
        jr z,h6h2
        ld a,01Dh
        call sfx
        ld a,1
h6h2:
        call b6_damage
        call b6_rix
        ld a,(ix+12)
        or a
        jr nz,h6h3
        pop hl
        pop bc
        ret
h6h3:
        pop hl
        pop bc
        inc hl
        inc hl
        inc hl
        inc hl
        djnz h6h1
        ld a,(E6_R)             ; ($2C: no punch, as map 1's ED-209's, msx/ed209.asm ed_hits: in the arcade his fist's box
        or a                    ;   ends a pixel under its body's)
        jr nz,b6_touch
        ld a,(r_f236)           ; his punch (obj_step4: $2A's, as map 5's $2D's)
        bit 1,a
        jr z,h6p_no
        ld a,(r_state)
        cp 2
        jr nc,h6p_no
        ld a,(r_aim)
        or a
        jr z,h6p_no
        call fist_box
        call b6_rix
        call b6_hbx
        ld de,4
        add hl,de
        call b6_boxb
        call box_hit
        jr z,b6_touch
        call b6_rix
        ld a,(iy+1)
        or a
        jr nz,b6_touch
        ld (iy+1),1
        ld a,00Bh
        call sfx
        ld a,4
        call b6_damage
        call b6_rix
        ld a,(ix+12)
        or a
        ret z
        jr b6_touch
h6p_no:
        call b6_rix
        ld (iy+1),0
b6_touch:
        ld a,(r_seq)
        and 3
        ret nz
        ld a,(r_state)
        cp 4
        ret z
        cp 6
        ret z
        call b6_rix
        ld a,(iy+2)
        or a
        jr z,h6u1
        dec (iy+2)
        ret
h6u1:
        call robo_body
        call b6_rix
        call b6_fg
        ld e,a
        ld d,0
        ld hl,b6_tchi
        add hl,de
        ld e,(hl)
        ld hl,b6_tch
        add hl,de
        ld b,(hl)
        inc hl
h6u2:
        push bc
        push hl
        ld c,0
        call b6_boxc
        call box_hit
        pop hl
        pop bc
        jr nz,h6u3
        inc hl
        inc hl
        inc hl
        inc hl
        djnz h6u2
        ret
h6u3:
        call b6_rix
        ld (iy+2),24
        ld a,10*DAMAGE_X
        call robo_loss
        call b6_rix
        ld l,(ix+0)
        ld h,(ix+1)
        ld (r_kfrom),hl
        ld a,32
        ld (r_knock),a
        ld a,1
b6_damage:                      ; A = the loss: its energy less it, its flash asked for; at 0 its points and its death
        ld c,a                  ; script's first pair
        call b6_rix
        ld a,(ix+12)
        or a
        ret z
        sub c
        jr nc,h6d1
        xor a
h6d1:
        ld (ix+12),a
        ld c,a
        ld a,(B6_END)           ; (msx/boss6.asm b6_aw: away, the pictures frozen)
        or a
        jr nz,h6d2
        ld (iy+0),1
h6d2:
        ld a,c
        or a
        ret nz
        ld a,(E6_R)
        or a
        ld de,06000h
        jr z,h6d3
        ld de,01000h
h6d3:
        call score_de
        ld a,(E6_R)
        or a
        jp z,a6_tick
        jp c6_tick
        endif
b6_rix:                         ; IX -> the robot E6_R's record, IY -> its bytes (E6O + 3 r); A spent
        ld a,(E6_R)
        or a
        ld ix,B6O
        ld iy,E6O
        ret z
        ld ix,C6O
        ld iy,E6O+3
        ret
        if V9K == 0
b6_hshot:                       ; bx_b: his shots on it (msx/boss5.asm b5_hshot's: weapon 2's once-through mark, slot
        ld a,(cur_slot)         ; "7"); A, flags as shot_hit
        push af
        ld a,7
        ld (cur_slot),a
        call shot_hit
        pop bc
        push af
        ld a,b
        ld (cur_slot),a
        pop af
        ret
        endif
b6_boxb:                        ; HL -> a box (dx facing right, dy, half w, h): bx_b at its robot's x, y
        ld c,0
b6_boxc:                        ; (C added to its dy)
        push hl
        call b6_rix
        pop hl
        ld e,(hl)
        ld a,(ix+5)
        or a
        ld a,e
        jr z,h6b1
        neg
h6b1:
        ld e,a
        rla
        sbc a,a
        ld d,a
        push hl
        ld l,(ix+0)
        ld h,(ix+1)
        add hl,de
        ld (bx_b),hl
        pop hl
        inc hl
        ld a,(hl)
        add a,c
        ld e,a
        rla
        sbc a,a
        ld d,a
        push hl
        ld l,(ix+2)
        ld h,(ix+3)
        add hl,de
        ld (bx_b+2),hl
        pop hl
        inc hl
        ld a,(hl)
        ld (bx_b+4),a
        inc hl
        ld a,(hl)
        ld (bx_b+5),a
        ret
b6_fg:                          ; IX's robot: A = its frame's group 0-3 (frames 1/5, 2/6, 3/7, 4/8; frame 0 as 1)
        ld a,(ix+4)
        dec a
        jp p,h6g1
        xor a
h6g1:
        and 3
        ret
b6_hbx:                         ; HL -> its frame's head and body boxes (b6_bhd's group: 3 and 4 share $D75E)
        call b6_fg
        cp 3
        jr c,h6x1
        dec a
h6x1:
        rlca
        rlca
        rlca
        ld e,a
        ld d,0
        ld hl,b6_bhd
        add hl,de
        ret
b6_voice:                       ; boss_voices ($B9DE, msx/boss5.asm b5_voice's) while either is there: every 16 ticks
        ld hl,E6_VC             ; the sound at the step (its count / 16) of the table chosen by the ENEMY bar's full
        inc (hl)                ; cells (boss_pair_bar's energy; b_step, a cell's worth, set at the spawn)
        ld a,(hl)
        and 15
        ret nz
        ld a,(hl)
        rrca
        rrca
        rrca
        rrca
        and 15
        push af
        call x_b6_bar
        ld e,a
        pop af
        ld l,a
        ld a,(b_step)
        ld c,a
        ld b,0
        ld a,e
        or a
        if V9K                  ; (oc5) no cell lit, no voice ($BA04 asks for ED-209 v1 then: MAME, silent over the last one's death; the table's first
        ret z                   ;   row is that boss's)
        else
        jr z,h6v3
        endif
        inc b
        sub c
        jr nc,h6v1
        xor a
h6v1:
        ld d,7
h6v2:
        cp c
        jr c,h6v3
        sub c
        inc b
        dec d
        jr nz,h6v2
h6v3:
        ld a,b
        cp 4
        jr c,h6v4
        ld a,4
h6v4:
        add a,a
        add a,a
        add a,a
        add a,a
        add a,l
        ld e,a
        ld d,0
        ld hl,b6_vtab
        add hl,de
        ld a,(hl)
        or a
        ret z
        jp sfx
b6_vtab:                        ; ($BA28's tables: 0, 1, 2, 3 full cells, then 4-8; msx/boss5.asm b5_vtab's)
        db 043h,043h,043h,043h,043h,043h,043h,043h,043h,043h,043h,043h,043h,043h,043h,043h
        db 043h,0,0,043h,0,0,043h,0,0,043h,0,0,043h,0,0,0
        db 0,043h,0,0,0,0,043h,0,0,0,0,043h,0,0,0,0
        db 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
        db 0,044h,0,0,042h,0,0,0,0,0,04Eh,0,0,0,0,0
        if V9K
b6_bhd:                         ; (oc5) head and body by frame group ($D73A, $D74C, $D75E)
        db 3,-86,16,12, 7,-74,20,16
        db 3,-89,16,12, 7,-77,20,16
        db 3,-92,16,12, 7,-80,20,16
b6_tchi:                        ; the touch list's offset by frame group; the lists ($D196, $D1B0, $D1CA, $D1EC)
        db 0,13,26,43
b6_tch:
        db 3, 8,-12,36,12, -16,-48,12,48, 0,-84,24,12
        db 3, 0,12,36,12, -32,-48,16,48, -8,-84,32,12
        db 4, 8,-8,8,8, -8,-24,8,16, -20,-64,12,16, 4,-88,20,12
        db 4, -4,-24,12,24, 0,-28,24,12, -12,-48,12,32, 4,-88,20,12
; What stands behind this file in the bank (restart's clear, the lifts, the cages' meeting, map 7's kid and his talk) runs in rounds 1 to 7 too: it keeps
; the addresses that it had behind the MSX2 edition's text
B6L_END: equ 0A823h
        if $ > B6L_END
        error "msx/boss6l.asm: the V9990 edition's text is longer than the MSX2 edition's: what stands behind it would move"
        endif
        ds B6L_END-FAR_AT-($-j29_init),0
        else
b6_bhd:                         ; head and body by frame group ($D73A, $D74C, $D75E at 80 %: msx/boss5.asm b5_bhd's)
        db 2,-69,13,10, 6,-59,16,13
        db 2,-71,13,10, 6,-62,16,13
        db 2,-74,13,10, 6,-64,16,13
b6_tchi:                        ; the touch list's offset by frame group
        db 0,13,26,43
b6_tch:                         ; the touch by frame group ($D196, $D1B0, $D1CA, $D1EC at 80 %: msx/boss5.asm b5_tch's)
        db 3, 6,-10,29,10, -13,-38,10,38, 0,-67,19,10              ; half w, h each
        db 3, 0,10,29,10, -26,-38,13,38, -6,-67,26,10
        db 4, 6,-6,6,6, -6,-19,6,13, -16,-51,10,13, 3,-70,16,10
        db 4, -3,-19,10,19, 0,-22,19,10, -10,-38,10,26, 3,-70,16,10
        endif
