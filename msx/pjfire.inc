; msx/pjfire.inc: pj_fire, a projectile at a speed of its own, and its helpers (msx/far23.asm's header). Included
; by msx/far23.asm (its other shots, j_pj_fire23) and, in M6_ON 1 builds, msx/far28.asm (the turrets' shots, M6b3b).
x_pj_fire:                      ; A = the direction, C = the type, HL = x, DE = y, B = the speed: eb_fire's record (the
        push af                 ; first free one: none, none), then its speed: B through proj_speed_by_dip ($768A:
        push hl                 ; Hard + a quarter, Hardest + a half, asr.b each; not for type 7) x the direction's
        ld ix,eb_tab            ; unit ($70D2), 8.8
        ld hl,EB_LEN
        ex de,hl
        if V9K
        ld a,EB_N               ; (om4) the arcade's 20
        else
        ld a,EB_NV
        endif
pjf1:
        inc (ix+0)
        dec (ix+0)
        jr z,pjf2
        add ix,de
        dec a
        jr nz,pjf1
        pop hl
        pop af
        ret
pjf2:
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
        ret nz                  ; (not made)
        cp 6
        call z,fa_zero          ; (F10c) a flame: its age 0
        ld e,b
        ld a,c
        cp 7
        jr z,pjf3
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
pjf3:
        ld d,0                  ; DE = the speed
        ld a,(ix+1)
        add a,a
        ld c,a
        ld b,0
        ld hl,pj_units
        add hl,bc
        ld a,(hl)
        inc hl
        push hl
        call pj_mul
        ld (ix+8),l
        ld (ix+9),h
        pop hl
        ld a,(hl)
        call pj_mul
        ld (ix+10),l
        ld (ix+11),h
        if V9K
        ld a,(ix+0)             ; (om4) a flame moves in the tick it is fired too, at this speed (eb_fire leaves type 6 out): the map's own
        cp 6                    ; first tick, if it has one (msx/v9k/v9gate5.asm J5_FM), or eb_move
        ret nz
        ld hl,(ebf_m+1)
        jp (hl)
        else
        ret
        endif
pj_mul:                         ; HL = A (signed) x DE (DE kept)
        or a
        push af
        jp p,pjm1
        neg
pjm1:
        ld hl,0
        ld b,8
pjm2:
        add hl,hl
        rla
        jr nc,pjm3
        add hl,de
pjm3:
        djnz pjm2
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
pj_units:                       ; $70D2's units by direction (msx/bullets.asm eb_vel's)
        db 48,0, 45,24, 34,45, 24,59, 0,64, -19,59, -34,45, -45,24
        db -48,0, -45,-24, -34,-45, -19,-59, 0,-64, 19,-59, 34,-45, 45,-24

; --- (F10c) the enemies' shots by +$1E and frame (obj_muzzle $6BB6, REA read_bytes; the fixed code's o1_shoot and
; gm_shoot until F10c), and the flamethrower (+$1E 6, maps 5 and 7: obj_01_fire's one projectile of type +$1E). Its
; flame is projectile type 6: its muzzle records $6EAE -> $6EB6 (type $01: frames 1-8, speed 32) and $6ED6 (type $02:
; frames 1-2, speed 22); his loss 10 and sound $11 by type (msx/bullets.asm eb_damage, proj_sounds); the HuC6280's box
; (0, 0, 16, 16) in every direction (msx/bullets.asm eb_box6); task_17 ($7192) counts its +$20 each tick and removes it
; past 15 (fa_tick: 15 moves), and never stops it on the ground (map 5's flames end above the street: I). walk1: 2 at
; speed 32 from the $01s' frame 6 ((826, 479) -> (770, 431)), 11 at 22 from the $02 v2s' frames 1 and 2 ((991, 319) ->
; (959, 343) and (991, 349)). Its picture (task_14's $3893E[6] = $389AA by direction and age: 48 x 16 to 48 x 48,
; palette 4) is not drawn yet: the bullet's sprite shows it (docs: the big projectiles' VDP picture, map 4's fireball's).
