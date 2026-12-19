; msx/obj01.asm (included by msx/game.asm): type $01, the thugs who walk, stop and shoot; the ground.

; --- type $01 (obj_01 $60B2; docs/ARCADE_ANALYSIS.md, "The thugs who stop and shoot, type $01").
; A script by variant (obj_01_scripts $656A) of (action, ticks) pairs: a new pair when its ticks have
; run out (255: until the action ends itself, clearing them), the ticks counted only on the ground;
; each new pair clears the action's phase (+$19) and counter (+$1D). The actions ($653E): 1 walk to
; him, 4 fire, 5 aim, 6 jump, 8 the script again, 9 walk on, 10 walk into view, 11 walk to and fro;
; 2 (crouch), 3 (run off) and 7 (stand) are in no stage 1 script: not ported yet.
o1_ai:
        ld a,(en_dead)
        or a
        jp nz,dh                ; (killed: its hop on the street, msx/thrower.asm x_dh)
        ld a,(en_act)           ; (map 2's doorways, +$18 FFh and FEh, and the van's riders, variant 5:
        cp 0FEh                 ; the type bank's, msx/far6.asm ty_o1, which comes back to o1_tick)
        jr nc,o1_x
        ld a,(en_var)
        cp 5
        jr z,o1_x
o1_tick:
        ld a,(en_ticks)
        or a
        jr nz,o1a1
        ld a,(en_var)           ; the next pair of its variant's script (+$2E)
        dec a
        and 7
        add a,a
        ld e,a
        ld d,0
        ld hl,o1_scripts
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld a,(en_scr)
        ld e,a
        add hl,de
        ld a,(hl)
        ld (en_act),a
        inc hl
        ld a,(hl)
        ld (en_ticks),a
        ld a,e
        add a,2
        ld (en_scr),a
        xor a
        ld (en_ph),a
        ld (en_anim),a
        jr o1a2
o1a1:
        inc a                   ; 255: until the action ends
        jr z,o1a2
        ld a,(en_air)           ; counted on the ground only
        or a
        jr nz,o1a2
        ld hl,en_ticks
        dec (hl)
o1a2:
        ld a,(en_act)
        dec a
        cp 11
        jr nc,o1a3
        add a,a
        ld e,a
        ld d,0
        ld hl,o1_acts
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        call o1_jphl
o1a3:
        ld a,(en_air)           ; +$47: in the air at the tick's end (obj_ground_walk's landing)
        ld (en_land),a
        ret
o1_jphl:
        jp (hl)
o1_x:
        ld a,ty_o1-FAR_AT
        jp tyx
o1_kneel:                       ; 7: the kneel (variant 2), the type bank's (map 2's rules: msx/far6.asm)
        ld a,ty_o1k-FAR_AT
        jp tyx

o1_acts:
        dw o1_walkto, o1_none, o1_none, o1_fire, o1_aim, o1_jump, o1_kneel, o1_again, o1_walk4
        dw o1_walkin, o1_walkrange
o1_scripts:                     ; $656A: variants 1-5 (stage 1: 1 and 3 on the street, 4 on the ledge)
        dw o1s_v1, o1s_v2, o1s_v3, o1s_v4, o1s_v5
o1s_v1: db 1,255, 5,2, 4,12, 9,255
o1s_v2: db 1,255, 7,8, 4,12, 9,255
o1s_v3: db 10,255, 6,255, 5,2, 4,12, 9,255
o1s_v4: db 11,29, 5,2, 4,12, 8,0
o1s_v5: db 5,16, 4,12, 8,0

o1_none:
        ret

o1_walkto:                      ; 1 ($61EC): to him at 3 px a tick until within $6242[variant] (96 px)
        ld hl,0300h             ; of his x (then it ends: +$1A = 0)
        call o1_start
        ld hl,(rx)
        ld de,(en_x)
        or a
        sbc hl,de
        call abs_hl
        ld de,96
        or a
        sbc hl,de
        jr nc,o1_walk
o1_end:
        xor a
        ld (en_ticks),a
        ret

o1_walk4:                       ; 9 ($624C): on at 4 px a tick, turned to him at its start
        if LAB == 97            ; (lab 97, never shipped: a thug is killed at once where it walks on, after its
        ld a,(en_ph)            ; kneel's shot: T1-10's fall off the street; F5's b3: one of the street slot
        or a                    ; first put on the walkway at x 859, where b1's run killed one)
        jr nz,l97w
        ld a,(cur_slot)
        or a
        jr nz,l97k
        ld hl,859
        ld (en_x),hl
        ld hl,479
        ld (en_y),hl
l97k:
        ld a,99
        jp en_damage
l97w:
        endif
        ld hl,0400h
        call o1_start
o1_walk:
        call o_gwalk
        jp o_frames

o1_walkin:                      ; 10 ($627A): 3 px a tick until it is in the camera's view (camera < x
        ld hl,0300h             ; <= camera + 256)
        call o1_start
        ld hl,(en_x)
        ld de,(cam_x)
        or a
        sbc hl,de               ; x - cam_x = x - the camera + 256
        ld de,257
        or a
        sbc hl,de
        jp m,o1_walk            ; x <= the camera
        ld de,256
        or a
        sbc hl,de
        jp m,o1_end             ; x <= the camera + 256: in view
        jr o1_walk

o1_walkrange:                   ; 11 ($62C4): 3 px a tick, back at the camera's range (FUN_6686); on map 2's
        ld hl,0300h             ; rules (T1-06, MAP2_TRUTH.md 4.3, F5's b3) nothing turns it there: $6686
        call o1_start           ; negates its speed and at once loads back the saved one; it turns only
        call o_gwalk            ; where the ground walk turns it (a ledge's ends)
        ld a,(o1_new)
        or a
        call z,o_range
        jp o_frames

o1_start:                       ; HL = a walk's speed: on its first tick (+$19), frame 1, the speed, turned
        ld a,(en_ph)            ; to him (obj_face)
        or a
        ret nz
        inc a
        ld (en_ph),a
        ld (en_frame),a
        ld (en_vx),hl
        jp o_face

o1_aim:                         ; 5 ($636C): on its first tick, still, facing him: frame 6 (across) when
        ld a,(en_anim)          ; he is above it or dy <= dx / 2, else 7 (diagonal) when dx > dy / 2,
        or a                    ; else 8 (down)
        ret nz
        inc a
        ld (en_anim),a
        ld hl,0
        ld (en_vx),hl
        ld (en_vy),hl
        ld hl,(rx)
        ld de,(en_x)
        or a
        sbc hl,de
        ld a,0
        jr nc,oai1
        call o_neg_hl
        ld a,1
oai1:
        ld (en_face),a
        ld b,h
        ld c,l                  ; BC = dx
        ld hl,(ry)
        ld de,(en_y)
        or a
        sbc hl,de               ; dy (carry: he is above it)
        ld a,6
        jr c,oai2
        ex de,hl                ; DE = dy
        ld h,b
        ld l,c
        srl h
        rr l                    ; dx / 2
        or a
        sbc hl,de
        ld a,6
        jr nc,oai2              ; dy <= dx / 2
        ex de,hl
        srl h
        rr l                    ; dy / 2
        or a
        sbc hl,bc
        ld a,7
        jr c,oai2               ; dy / 2 < dx
        ld a,8
oai2:
        ld (en_frame),a
        ret

o1_fire:                        ; 4 ($63CE): +$1E 1, one shot on its first tick; 2, a burst of 4 shots 3
        ld a,(en_f1e)           ; ticks apart (+$38 from 90: at once; its ticks set to 16)
        cp 2
        jr z,ofi1
        ld a,(en_anim)
        or a
        ret nz
        inc a
        ld (en_anim),a
        xor a
        ld (en_fire),a
        jr o1_shoot
ofi1:
        ld a,(en_anim)
        or a
        jr nz,ofi2
        inc a
        ld (en_anim),a
        ld a,90
        ld (en_fire),a
        ld a,16
        ld (en_ticks),a
ofi2:
        ld a,(en_fire)
        cp 90
        jr nc,ofi3
        inc a
        ld (en_fire),a
        jr ofi4
ofi3:
        xor a
        ld (en_fire),a
        ld (en_nshot),a
        ld a,16
        ld (en_burst),a
ofi4:
        ld a,(en_burst)
        cp 2
        jr nc,ofi5
        inc a
        ld (en_burst),a
        ret
ofi5:
        xor a
        ld (en_burst),a
        ld a,(en_nshot)
        cp 4
        ret nc
        inc a
        ld (en_nshot),a
o1_shoot:                       ; (F10c) its muzzle (obj_muzzle $6BB6 by +$1E and the frame) and its shot: msx/far23.asm
        ld hl,sh01_23           ; x_sh01 (+$1E 6, the flamethrower: speed 32, type 6)
        jp sh_far

o1_jump:                        ; 6 ($64D2): y speed -12, in the air, frame 9; landed, it ends
        ld a,(en_anim)
        or a
        jr nz,oj1
        inc a
        ld (en_anim),a
        ld (en_air),a
        ld hl,0F400h
        ld (en_vy),hl
        ld a,9
        ld (en_frame),a
oj1:
        ld a,(en_air)
        or a
        ret nz
        ld (en_ticks),a
        ret

o1_again:                       ; 8 ($652C): the script from its start
        xor a
        ld (en_ticks),a
        ld (en_anim),a
        ld (en_scr),a
        ret

; --- the walkers' helpers
o_face:                         ; obj_face ($65A6): his x below its x: it faces left, its speed negated;
        ld hl,(rx)              ; both saved (+$42, +$46)
        ld de,(en_x)
        or a
        sbc hl,de
        ld a,0
        jr nc,ofc1
        ld hl,(en_vx)
        call o_neg_hl
        ld (en_vx),hl
        ld a,1
ofc1:
        ld (en_face),a
        ld (en_svf),a
        ld hl,(en_vx)
        ld (en_svx),hl
        ret

o_gwalk:                        ; obj_ground_walk ($65CC), on the ground: a tick after landing its saved
        ld a,(en_air)           ; speed and facing back, frame 1; where the ground 4 px ahead (y + 1)
        or a                    ; is not solid it turns back (and saves it). Maps 2-7 (b4e, T1-07; map 1
        ret nz                  ; has no walls): a wall met in its last move (+$2D) makes it jump or turn,
        ld a,(en_land)          ; and standing on a crate or a drum (+$37 bit 0) it walks off its end
        or a                    ; (msx/far6.asm x_ty_o1g). en_land: bit 0 in the air at the last action's
        jr z,ogw1               ; end (+$47), bits 1-2 its move's wall (o1_wall: +$2D, +$37 bit 1)
        rrca
        jr nc,ogw0
        ld hl,(en_svx)
        ld (en_vx),hl
        ld a,(en_svf)
        ld (en_face),a
        ld a,1
        ld (en_frame),a
        jr ogw1                 ; (landed: +$2D cleared)
ogw0:
        rrca                    ; (b4e) a wall met in its last move: C 1, or 3 a crate's or a drum's box;
        and 1                   ; x_ty_o1g: A 1 it jumped, A 2 it turns
        add a,a
        inc a
        ld c,a
        call o1_g
        dec a
        ret z
        jr ogw_turn
ogw1:
        ld de,4
        ld a,(en_vx+1)
        bit 7,a
        jr z,ogw2
        ld de,-4
ogw2:
        ld hl,(en_x)
        add hl,de
        ld de,(en_y)
        inc de
        call gnd_probe
        or a
        ret nz
        ld c,0                  ; (b4e) on a crate or a drum: A 1, it walks off
        call o1_g
        or a
        ret nz
ogw_turn:
        ld hl,(en_vx)
        call o_neg_hl
        ld (en_vx),hl
        ld (en_svx),hl
        ld a,(en_face)
        xor 1
        ld (en_face),a
        ld (en_svf),a
        ret

o1_g:                           ; (o_gwalk; b4e, T1-07) C = 0 a crate's top, 1 a wall, 3 a crate's or a
        ld a,(st_xbank)         ; drum's wall: msx/far6.asm x_ty_o1g's answer in A; map 1 (no type bank): A 0
        or a
        ret z
        ld a,ty_o1g-FAR_AT
        jp tyx
o1_wall:                        ; (en_move, type $01; b4e, T1-07) HL = the new x, DE its step (8.8), B its sign:
        ld a,(st_xbank)         ; in maps 2-7 (a type bank; map 1 has no walls) obj_after's wall probe ($76AE,
        or a                    ; $7A5C's first word): moving, not dying, not rising in a jump (there the arcade
        ret z                   ; moves x whatever it meets), the point 10 px ahead on its side, a line over its
        ld a,d                  ; new y; solid (gnd_probe not 0): the old x kept with its fraction, en_land bit 1
        or e                    ; (+$2D) and bit 2 for a crate's or a drum's box (+$37 bit 1), read by o_gwalk at
        ret z                   ; its next tick (o1_ai's end rewrites en_land after it). HL back: the x to keep;
        ld a,(en_dead)          ; DE, B kept, A and C spent
        or a
        ret nz
        ld a,(en_air)
        or a
        jr z,ow1
ow_v:   ld a,(en_vy+1)          ; (nf5: on map 3 a call of J5_OW)
        rla
        ret c
ow1:
        push de
        push hl
        ld de,10                ; (the type's probe, $7A5C's lists: $01 10 px ahead, $05 42: b5b)
        ld a,(en_type)
        cp 005h
        jr nz,ow1a
        ld e,42
ow1a:
        bit 7,b
        jr z,ow2
        ld a,e
        neg
        ld e,a
        ld d,0FFh
ow2:
        add hl,de
        call o1_ny
        push hl
        call gnd_probe          ; (BC, DE kept)
        or a
        jr z,ow_no
        ld a,h
        pop hl
        ld c,2
        cp 082h
        jr nz,ow3
        call sd_in              ; (Z: A = the object; BC, DE, HL kept)
        jr nz,ow3
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,PAL_RAM+SDR_OBJ+SO_KIND
        add hl,de
        ld a,(hl)
        or a
        jr nz,ow3
        ld c,6
ow3:
        ld a,(en_land)
        or c
        ld (en_land),a
        pop hl
        pop de
        ld a,(en_xf)
        sub e
        ld (en_xf),a
        ld hl,(en_x)
        ret
ow_no:
        pop hl
        pop hl
        pop de
        ret
o1_ny:                          ; DE = the new y - 1 (y + its speed, 8.8 with en_yf, as o1_phys moves it); HL kept
        push hl
        ld a,(en_vy+1)
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld a,(en_vy)
        ld l,a
        ld a,(en_yf)
        add a,l
        ld hl,(en_y)
        adc hl,de
        dec hl
        ex de,hl
        pop hl
        ret

o_frames:                       ; FUN_66C6: frames 1-4, 4 ticks each (+$1D) on the ground; 9 in the air
        ld a,(en_air)
        or a
        jr z,ofr1
        ld a,9
        ld (en_frame),a
        ret
ofr1:
        ld a,(en_anim)
        or a
        jr nz,ofr2
        ld a,4
        ld (en_anim),a
        ld a,(en_frame)
        inc a
        cp 5
        jr c,ofr3
        ld a,1
ofr3:
        ld (en_frame),a
ofr2:
        ld hl,en_anim
        dec (hl)
        ret

o_range:                        ; FUN_6686: past the camera's range (-32, +288) and moving out, its
        ld hl,(en_x)            ; saved speed and facing back
        ld de,(cam_x)
        or a
        sbc hl,de
        ld de,225
        or a
        sbc hl,de               ; x - (the camera - 31)
        jp m,org1               ; x <= the camera - 32
        ld de,320
        or a
        sbc hl,de
        ret c                   ; x <= the camera + 288
        ld a,(en_vx+1)
        bit 7,a
        ret nz
        jr org2
org1:
        ld a,(en_vx+1)
        bit 7,a
        ret z
org2:
        ld hl,(en_svx)
        ld (en_vx),hl
        ld a,(en_svf)
        ld (en_face),a
        ret

o_neg_hl:
        xor a
        sub l
        ld l,a
        sbc a,a
        sub h
        ld h,a
        ret

; obj_after's gravity and ground for type $01 (+$27 = 7; its probes $79A2 -> $7A5C: landing at x + 9,
; x and x - 9, a line under the new y): rising in the air, y by its speed and the speed + 1; else the
; probes: ground there, it stands on it (y = ((new y + 1) & ~7) - 1, speed 0); none, in the air (its
; x speed a quarter on leaving the ground), y by its speed and the speed + 1, at most 7. (Its wall
; probe, $7A5C's first word: no walls in stage 1.) The vertical maps also fall every enemy in the
; air through it (en_move: the killed thugs' and gunmen's hops, the bike's jump; F4b-2).
o1_phys:
        ld de,(en_vy)
        ld a,d
        rla
        sbc a,a
        ld b,a
        ld a,(en_yf)
        add a,e
        ld c,a                  ; C = the new y's fraction
        ld e,d
        ld d,b
        ld hl,(en_y)
        adc hl,de               ; HL = the new y
        ld a,(en_air)
        or a
        jr z,oph1
        ld a,(en_vy+1)
        bit 7,a
        jr z,oph1
        ld (en_y),hl            ; rising
        ld a,c
        ld (en_yf),a
        ld hl,(en_vy)
        inc h
        ld (en_vy),hl
        ret
oph1:
        push hl
        push bc
        inc hl
        ex de,hl                ; DE = the new y + 1
        ld c,0
        ld a,(en_type)          ; (the vertical maps run this for anyone in the air, en_move: the bike's
        cp 005h                 ; probes x + 41, x - 41, $7A84; a killed gunman lands on the street $81
        jr z,oph_bk             ; only, $7836; F4b-2)
        ld a,9
        call oph_at
op_p2:  xor a                   ; (jy5: on map 4 no second probe and the third at x + 2: msx/v9k/v9gate4.asm j4_hook)
        call oph_at
        ld a,256-9
oph_l:
        call oph_at
        ld a,(en_type)
        cp 002h
        jr z,oph_s
        ld a,(en_var)           ; (a killed $01 off the street on map 2's rules: en_var bit 7, o1_off)
        rla
        ld a,c
        jr nc,oph_t
oph_s:
        ld a,c
        and 2                   ; (gnd_probe's 3, the street: bit 1)
oph_t:
        pop bc
        pop hl
        or a
        jr z,oph2
        inc hl                  ; it stands
        ld a,l
        and 0F8h
        ld l,a
        dec hl
        ld (en_y),hl
        ld a,c
        ld (en_yf),a
        xor a
        ld (en_air),a
        ld h,a
        ld l,a
        ld (en_vy),hl
        ret
oph2:
        ld a,(en_air)
        or a
        jr nz,oph3
        inc a
        ld (en_air),a
        push hl
        ld hl,(en_vx)
        sra h
        rr l
        sra h
        rr l
        ld (en_vx),hl
        pop hl
oph3:
        ld (en_y),hl            ; (128 px under the camera's view it is gone: en_move, by cam_y, F4b-2)
        ld a,c
        ld (en_yf),a
        ld hl,(en_vy)
        inc h
        bit 7,h
        jr nz,oph4
        ld a,h
        cp 7
        jr c,oph4
        ld hl,0700h
oph4:
        ld (en_vy),hl
        ret
oph_bk:
        ld a,41
        call oph_at
        ld a,256-41
        jr oph_l
oph_at:                         ; A = dx (signed), DE = y: the ground at (x + dx, y) ORed into C
        ld l,a
        rla
        sbc a,a
        ld h,a
        push de
        ld de,(en_x)
        add hl,de
        pop de
        call gnd_probe
        or c
        ld c,a
        ret

; type $01's death's first step (obj_step6): killed off the street (the ground under it not $81: the
; ledge) it becomes a falling type $02 (y - 32, variant 1) with the gunman's death (map 2's rules, F5's
; b1: with $01's hop, through the $82 floors to the street or out of the view; T1-10). In slot 1 only:
; the gunman's falling frame has 14 sprite rows, the street slot 12 pattern slots (a street thug
; killed in a jump's air keeps its own death and falls to the street: docs/PORT_PLAN.md).
o1_off:                         ; (msx/thrower.asm x_hop: a killed $01 off the street $81) Z: its hop, and on
        ld a,(o1_new)           ; map 2's rules (T1-10) en_var bit 7: it falls through the $82 floors to the
        or a                    ; street or out of the view (o1_phys); NZ: no hop (map 1: o1_dies' falling
        jr z,oof1               ; gunman in slot 1)
        ld hl,en_var
        set 7,(hl)
        xor a
        ret
oof1:
        inc a
        ret

; (o1_dies, type $01 killed off the street a falling type $02: msx/cold_far.asm, FAR4, since room r2)

; --- the ground (ground_probe $1C32 over the stage's cells: tools/ground.py, tools/mkrom.py's
; ground.inc: per map column a mask of its solid 16-px rows and one of its street rows, $81)
gnd_probe:                      ; HL = world x, DE = world y: A = 0 none, 1 solid, 3 the street; BC, DE kept
                                ; (solid: H = the cell's word's high byte, its bits 1-6 the cell's 0-5; a
        ld (lf_k+1),hl            ; 0 cell in a solid's ground box, maps 2-7: 3 and H 82h, as the arcade's
        push bc                 ; $181 and $281, F5's b4b)
        push de
        ld bc,-256
gpb_x:  add hl,bc               ; (nf5: on map 3 a call of J5_GP)
        jr nc,gpb_no            ; x < 256
        ld a,(st_cols)          ; (x within the map: its columns / 16 blocks of 256 px)
        rrca
        rrca
        rrca
        rrca
        and 0Fh
        ld c,a
        ld a,h
        cp c
        jr nc,gpb_no
        ld a,l                  ; the column, x / 16
        rrca
        rrca
        rrca
        rrca
        and 0Fh
        ld c,a
        ld a,h
        rlca
        rlca
        rlca
        rlca
        or c
        add a,a
        ld c,a
        ld b,0                  ; BC = the column's word offset
        ex de,hl
        ld de,-256
        add hl,de
        jr nc,gpb_no            ; y < 256
        ld a,(st_one)           ; (the other maps: the ground's cell in the map's words: bit 15 its bit
        or a                    ; 7 (solid), bits 9-14 its bits 0-5; any of the map's rows)
        jr z,gpb_tall
        ld a,h
        or a
        jr nz,gpb_no
        ld a,l                  ; the row, (y - 256) / 16
        rrca
        rrca
        rrca
        rrca
        and 0Fh                 ; (map 1: its words in MAPRAM carry the ground too, tools/mkrom.py)
        ld hl,MAPRAM+1
        or a
        jr z,gpm2
        ld de,MAP_COLS*2
gpm1:
        add hl,de
        dec a
        jr nz,gpm1
gpm2:
        add hl,bc
        ld d,(hl)
        jr gpb_cell
gpb_no:
        xor a
gpb_out:
        pop de
        pop bc
        ret
gpb_tall:                       ; HL = y - 256, BC = the column x 2: the row (y - 256) / 16, under
        ld a,h                  ; st_rows
        cp 16
        jr nc,gpb_no
        ld a,l
        srl h
        rra
        srl h
        rra
        srl h
        rra
        srl h
        rra
        ld hl,st_rows
        cp (hl)
        jr nc,gpb_no
        call map_word           ; (its word's high byte)
gpb_cell:
        ld h,d
        ld a,d                  ; (the cell's bit 7 in bit 7, its bits 0-5 in bits 1-6)
        rla                     ; (bit 7: solid)
        jr nc,gpb_air
        rra
        and 07Eh
        cp 002h                 ; (the cell $81: the street)
        ld a,1
        jr nz,gpb_out
gpb_st:
        ld a,3
        jr gpb_out
gpb_air:                        ; a 0 cell: a solid's ground box there (maps 2-7's solids, msx/ramx.asm sd_in)
        and 0FCh
        jr nz,gpb_no
        ld a,(cr_jk+1)
        or a
        jr z,gpb_no
        pop de
        push de
        ld hl,(lf_k+1)
        call sd_in
        jr nz,gpb_no
        ld h,082h
        jr gpb_st
