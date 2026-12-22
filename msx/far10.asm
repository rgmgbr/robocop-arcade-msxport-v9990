; msx/far10.asm: the tenth far bank (FAR10_BANK: tools/mkrom.py's tenth --far, bank 56; F7b's room, 2026-11-18), mapped
; at A000h while its code runs: code moved out of the full banks FAR5 (RoboCop on the arcade's ground) and FAR6 (weapon
; 2's pictures for item D), and the lifts' pictures loaded at a map's start. Its jump table first, in msx/equ.inc's order
; (mkrom checks it). Its callers: the fixed code's stubs (msx/robocop.asm pg_*_w) and x_game_init's far_go (msx/
; gameinit_far.asm). Nothing here maps A000h, nor the sound's bank 3Fh at 8000h itself (sfx and the fixed routines put
; back what they map): the MSX Pico+ rule (B800h-BFFFh) holds for code anywhere in this bank.
        include "main_labels.inc"
        include "gren_ram.inc"  ; (F7t1c: the grenades' slots, for sd_meet)
        org FAR_AT
j_w2pv10:    jp x_w2pv10        ; (x_game_init, after D's pictures) weapon 2's pictures for D, the lifts' pictures
j_pg_aim:    jp pg_aim_x        ; (msx/robocop.asm pg_*_w: RoboCop on the arcade's ground, maps 2-7)
j_pg_ground: jp pg_ground_x
j_pg_air:    jp pg_air_x
j_kb_hit:    jp x_kb_hit        ; (msx/robocop.asm kb_far: RoboCop knocked back, msx/knock.asm)
j_kb_tick:   jp x_kb_tick
j_o0f10:     jp x_o0f10         ; (F7c; msx/far6.asm o0f_tick through msx/ramx.asm f10c) the rifle sniper's states
j_dmk10:     jp x_dmk10         ; (F7c; msx/solids.asm x_sd_tick through f10c) its drop's marker
j_rfxy10:    jp x_rfxy10        ; (F7d; msx/m1far.asm mk_xy, mk_col through f10c) its dropped rifle's rows, colour rows,
j_rfcol10:   jp x_rfcol10       ;   the marker's pattern back
j_rfbk10:    jp x_rfbk10
j_st3_10:    jp x_st3_10        ; (F7f; msx/robocop.asm st_three) RoboCop's state 3, held by map 4's claws (msx/st3.asm, FAR12)
j_vqm10:     jp x_vqm10         ; (F7f2; msx/boss4.asm through f10c) the movers dropped at the boss set's set-up (FAR12)
j_b4ld10:    jp x_b4ld10        ; (F7f2; msx/boss4.asm through f10c) the boss set's pieces' lines
j_q_push10:  jp x_q_push10      ; (F7j; msx/enemies.asm's spawner through msx/ramx.asm f10c) map 4's queues
j_q_turn10:  jp x_q_turn10      ; (F7j; msx/enemies.asm sp_turn through f10c) the street slot's turn
        if j_q_turn10-q_turn10
        error "msx/far10.asm: j_q_turn10 is not msx/equ.inc's q_turn10"
        endif
j_flg10:     jp x_flg10         ; (F7j4; msx/robosprites.asm rs_rm through kb_far) the effects give way first
        if j_flg10-flg10
        error "msx/far10.asm: j_flg10 is not msx/equ.inc's flg10"
        endif
j_tip10:     jp x_tip10         ; (F7j5; msx/robosprites.asm, in place of en_passf's B 0, through kb_far) the rifle's tip
j_tipc10:    jp x_tipc10        ; (F7j5; msx/swfar.asm x_sat's end through kb_far) its colour rows
        if (j_tip10-tip10) | (j_tipc10-tipc10)
        error "msx/far10.asm: j_tip10, j_tipc10 are not msx/equ.inc's tip10, tipc10"
        endif
j_an10:      jp x_an10          ; (F7t1; msx/solids.asm x_sd_tick through f10c) the animated scenery's frames
        if j_an10-an10
        error "msx/far10.asm: j_an10 is not msx/equ.inc's an10"
        endif
j_mt10:      jp sd_meet         ; (F7t1c; msx/solids.asm sdf_rok through f10c) a cell under a VDP object's picture
        if j_mt10-mt10
        error "msx/far10.asm: j_mt10 is not msx/equ.inc's mt10"
        endif
j_prs10:     jp x_prs10         ; (F7t2a; msx/solids.asm x_sd_tick through f10c) map 4's presses, in FAR12
        if j_prs10-prs10
        error "msx/far10.asm: j_prs10 is not msx/equ.inc's prs10"
        endif
b4die10:                        ; (F7h2) map 4's boss set's death script, read at 8000h by msx/boss4.asm bl_step (FAR11):
                                ; a pair a row: its ticks, t + 1 ($50BC: F2,t, the explosion kind 2; obj_step6 reads the
                                ; next pair a tick after its count reaches 0: t + 1 ticks a pair, measured in MAME by F7h3),
                                ; the explosion's x offset (death_boom_offsets $5136 by type: $5206 for $22) and its y (the
                                ; vehicles' B4_Y 607 + its offset - 8: the 2/3 explosion's middle 16 above its place, the
                                ; arcade's 24, msx/bike.asm ex_at); the arcade's offsets in brackets
        db 3
        dw 0, 615              ; (0, 16)
        db 3
        dw 24, 607              ; (24, 8)
        db 3
        dw -24, 607              ; (-24, 8)
        db 3
        dw 44, 611              ; (44, 12)
        db 5
        dw -44, 611              ; (-44, 12)
        db 3
        dw 8, 595              ; (8, -4)
        db 5
        dw -8, 595              ; (-8, -4)
        db 3
        dw 16, 575              ; (16, -24)
        db 5
        dw -16, 575              ; (-16, -24)
        db 3
        dw 0, 615              ; (0, 16)
        db 3
        dw 24, 607              ; (24, 8)
        db 3
        dw -24, 607              ; (-24, 8)
        db 3
        dw 44, 611              ; (44, 12)
        db 5
        dw -44, 611              ; (-44, 12)
        db 3
        dw 0, 567              ; (0, -32)
        db 3
        dw 16, 559              ; (16, -40)
        db 5
        dw -16, 559              ; (-16, -40)
        db 3
        dw 8, 595              ; (8, -4)
        db 5
        dw -8, 595              ; (-8, -4)
        db 3
        dw 0, 551              ; (0, -48)
        db 3
        dw 20, 543              ; (20, -56)
        db 5
        dw -20, 543              ; (-20, -56)
        db 3
        dw 16, 575              ; (16, -24)
        db 5
        dw -16, 575              ; (-16, -24)
        db 3
        dw 0, 535              ; (0, -64)
        db 3
        dw 12, 531              ; (12, -68)
        db 3
        dw -12, 531              ; (-12, -68)
        db 3
        dw 28, 527              ; (28, -72)
        db 7
        dw -28, 527              ; (-28, -72)
        db 3
        dw 0, 567              ; (0, -32)
        db 3
        dw 16, 559              ; (16, -40)
        db 5
        dw -16, 559              ; (-16, -40)
        if b4die10-B4DIE_AT
        error "msx/far10.asm: the death script not at msx/equ.inc's B4DIE_AT"
        endif
b4tab10:                        ; (F7f) map 4's boss pieces' table (tools/msxboss4.py, through tools/mkrom.py), read at 8000h
        include "boss4_tab.inc" ;   by msx/boss4.asm (FAR11 at A000h): msx/equ.inc B4TAB_AT
        if b4tab10-B4TAB_AT
        error "msx/far10.asm: b4_tab not at msx/equ.inc's B4TAB_AT"
        endif

x_w2pv10:                       ; (ROOM1) the lifts' pictures, then weapon 2's and 3's for D: msx/pvload_far.asm in
        ld a,FAR19_BANK         ; FAR19, through the far-to-far call (FAR10 back after it, then x_game_init's far_go
        ld hl,w2pv19            ; maps FAR2)
        jp fx_far

; --- RoboCop on the arcade's ground and knocked back (FAR5's until F7b: the room for the lifts' pictures there)
x_prs10:                        ; (F7t2a) map 4's presses: msx/press.asm in FAR12
        ld a,(st_map)
        cp 4
        ret nz
        ld a,prs12&255
        jr f12go
x_vqm10:                        ; (F7t2a2) msx/vqm10.asm, moved to FAR12 for this bank's room (carry kept)
        ld a,vqm12&255
f12go:                          ; (F7t2a2) A = an entry of FAR12's table, called from FAR10 while msx/ramx.asm f10c
        push hl                 ; runs (FAR6's or FAR11's call): f10c again with its bank operand (+ 10) FAR12's,
        ld hl,(f10c+18)         ; then FAR10's, and the outer call's bank (f10c + 19, which the inner call rewrites)
        ex (sp),hl              ; back. BC, DE, HL go in as given; AF, HL come back as the entry leaves them
        push af
        ld a,FAR12_BANK
        ld (f10c+10),a
        pop af
        call f10c
        push af
        ld a,FAR10_BANK
        ld (f10c+10),a
        pop af
        ex (sp),hl              ; (H: the outer call's bank)
        push af
        ld a,h
        ld (f10c+19),a
        pop af
        pop hl
        ret
x_st3_10:                       ; (F7t2a2) msx/st3.asm, moved to FAR12: jumped to by msx/robocop.asm st_three (kb_far)
        ld a,FAR12_BANK
        ld hl,st3_12
        jp kb_map

        include "pground_far.asm"
        include "knock.asm"

; --- (F7c) type $0F, the rifle sniper (obj_0f $11B60, REA): its states by en_act (+$38): 0 the set-up ($11B96), 1 the
; walk ($11C60), 2 the aim and the shots ($11D36). The slot's fields: en_fire +$1A's low byte (its ticks, from the
; spawn record's: en_ticks at its set-up), en_svf its direction (+$3A: $11322's, 4 right, 12 left, 0 none), en_anim
; the walk's phase (+$3B), en_ph bit 0 the rounds' toggle (+$3C) and bit 7 the aim begun (+$18 bit 7), en_burst a
; second round due (+$3D), en_scr the rounds near him (+$39), en_ticks the aim's count (+$1C), en_svx the drop done
; (+$47: msx/solids.asm sd_drop); the record's +$1E 3 (en_f1e): its shots are projectile type 3
x_o0f10:
        ld a,(en_type)          ; (F7g: the jet-pack trooper and the junk slab share the entry)
        cp 008h
        jp z,x_o08
        cp 012h
        if V9K                  ; (jy5) its own, at the bank's end: the rest of the bank's code keeps its bytes and places
        jp z,x4_o12             ; (maps 1 and 2 run as test ROM 54: tests/test_jy5.py)
        else
        jp z,x_o12
        endif
        ld a,(en_dead)          ; killed: its drop once (x_drop10), then the hop and the death script as the chainsaw
        or a                    ; thug's (msx/far6.asm sw_tick)
        jr z,ofa
        call x_drop10
        xor a
        ld (en_scr),a
        jp dh
ofa:
        ld hl,en_fire
        inc (hl)
        ld a,(en_act)
        or a
        jr z,of_init
        dec a
        jr z,of_walk
        jp of_fire
of_init:                        ; 0: +$39 0, frame 5, its direction toward him (obj_sides, side_dirs $11BD2), then 1
        ld a,(en_ticks)
        inc a
        ld (en_fire),a
        xor a
        ld (en_scr),a
        ld (en_svx),a
        ld (en_anim),a
        ld (en_ph),a
        ld (en_burst),a
        ld a,3
        ld (en_f1e),a
        ld a,5
        ld (en_frame),a
        ld a,1
        ld (en_act),a
        call of_side
        ld (en_svf),a
        ret
of_walk:                        ; 1: at 16 of every 128 ticks the aim (+$3C toggled: every second time two rounds),
        ld a,(en_fire)          ; still; else turned at a wall (+$2D) or 40 px from him, 1.5 px a tick its way
        and 07Fh                ; ($11322's x unit x $800), a walk frame every 4 ticks (1-4, $11D2A), facing its way
        cp 010h
        jr nz,ofw1
        ld a,2
        ld (en_act),a
        ld a,(en_ph)
        inc a
        and 1
        ld (en_ph),a
        ld (en_burst),a
        ld hl,0
        ld (en_vx),hl
        ld (en_vy),hl
        ret
ofw1:
        ld a,(en_nshot)
        or a
        jr nz,ofw_t
        ld hl,(rx)
        ld de,(en_x)
        or a
        sbc hl,de
        call abs_hl
        ld de,40
        or a
        sbc hl,de
        jr nz,ofw2
ofw_t:
        ld a,(en_svf)
        neg
        and 15
        ld (en_svf),a
ofw2:
        ld a,(en_svf)
        ld hl,00180h
        cp 4
        jr z,ofw3
        ld hl,0FE80h
        cp 12
        jr z,ofw3
        ld hl,0
ofw3:
        ld (en_vx),hl
        ld a,(en_fire)
        and 3
        jr nz,ofw4
        ld hl,en_anim
        inc (hl)
ofw4:
        ld a,(en_anim)
        cp 5
        jr c,ofw5
        ld a,1
        ld (en_anim),a
ofw5:
        ld e,a
        ld d,0
        ld hl,of_wtab
        add hl,de
        ld a,(hl)
        ld (en_frame),a
of_facev:
        ld a,(en_svf)
        and 8
        rrca
        rrca
        rrca
        ld (en_face),a
        ret
of_wtab:
        db 5, 1, 2, 3, 4
of_fire:                        ; 2: at its first tick the frame and the facing by his direction ($11E60, $11E80; dir16_up),
        ld hl,en_ph             ; +$1C 32; at 16 a shot when |his y - its y| < 56 (obj_muzzle +$1E 3, by the frame:
        bit 7,(hl)              ; $6DD2; projectile type 3 at speed 64, sound $0A); at 0 a second round or the walk
        jr nz,off1
        set 7,(hl)
        call of_dir16
        ld e,a
        ld d,0
        ld hl,of_ftab
        add hl,de
        ld a,(hl)
        ld (en_frame),a
        ld a,e
        cp 9
        ld a,0
        jr c,off0
        inc a
off0:
        ld (en_face),a
        ld a,32
        ld (en_ticks),a
off1:
        ld a,(en_ticks)
        cp 16
        jr nz,off2
        ld hl,(ry)
        ld de,(en_y)
        or a
        sbc hl,de
        call abs_hl
        ld de,56
        or a
        sbc hl,de
        call c,of_shot
off2:
        ld hl,en_ticks
        dec (hl)
        ret nz
        ld hl,en_ph
        res 7,(hl)
        ld a,(en_burst)
        or a
        jr z,off3
        dec a
        ld (en_burst),a
        ld hl,0
        ld (en_vx),hl
        ld (en_vy),hl
        ret
off3:
        ld a,1                  ; the walk again: frame 1, obj_sides; more than 111 px from him toward him, +$39 1;
        ld (en_act),a           ; else +$39 + 1, turned at 3 and at 5 (then 1)
        ld (en_frame),a
        call of_side
        ld b,a
        ld hl,(rx)
        ld de,(en_x)
        or a
        sbc hl,de
        call abs_hl
        ld de,070h
        or a
        sbc hl,de
        jr c,off4
        ld a,b
        ld (en_svf),a
        ld a,1
        ld (en_scr),a
        ret
off4:
        ld hl,en_scr
        inc (hl)
        ld a,(hl)
        cp 3
        jr z,off_t
        cp 5
        jp c,of_facev
        ld (hl),1
off_t:
        ld a,(en_svf)
        neg
        and 15
        ld (en_svf),a
        jp of_facev
of_ftab:
        db 5,5,5,5,5,5,6,6,7,6,6,5,5,5,5,5
of_side:                        ; obj_sides across: facing him (kept at his x), A = side_dirs' way to him (4, 12, 0)
        ld hl,(rx)
        ld de,(en_x)
        or a
        sbc hl,de
        ld a,h
        or l
        ret z
        ld c,0
        ld a,4
        bit 7,h
        jr z,osd1
        inc c
        ld a,12
osd1:
        ld b,a
        ld a,c
        ld (en_face),a
        ld a,b
        ret
of_dir16:                       ; dir16_up $11A46: A = his way from it in 16 (0 up, 4 right, 8 down, 12 left) by
        ld hl,(ry)              ; |dy| x 256 / |dx| against 50, 171, 383, 1287 (his place and its: their x, y)
        ld de,(en_y)
        or a
        sbc hl,de
        ld a,h
        push af                 ; (S: he is above)
        call abs_hl
        ex de,hl                ; DE = |dy|
        ld hl,(rx)
        ld bc,(en_x)
        or a
        sbc hl,bc
        ld a,h
        push af                 ; (S: he is left)
        call abs_hl
        ld b,h
        ld c,l                  ; BC = |dx|
        ld a,4
        inc d
        dec d
        jr nz,odr_k             ; (|dy| 256 or more, or |dx| 0: k 4)
        ld a,b
        or c
        ld a,4
        jr z,odr_k
        ld h,e                  ; HL = |dy| x 256; Q = HL / BC
        ld l,0
        ld de,0
        ld a,16
odr1:
        add hl,hl
        rl e
        rl d
        ex de,hl
        or a
        sbc hl,bc
        jr nc,odr2
        add hl,bc
        ex de,hl
        jr odr3
odr2:
        ex de,hl
        inc l
odr3:
        dec a
        jr nz,odr1              ; (HL = the quotient)
        ld a,0
        ld de,50
        call odr_lt
        ld de,171
        call odr_lt
        ld de,383
        call odr_lt
        ld de,1287
        call odr_lt
odr_k:
        ld c,a                  ; C = k (0 level, 4 straight up or down)
        pop af                  ; (left?)
        ld b,4
        jp p,odr4
        ld b,12
odr4:
        pop af                  ; (above?)
        ld a,b
        jp m,odr_up
        cp 4                    ; below: right 4 + k, left 12 - k
        ld a,b
        jr nz,odr5
        add a,c
        ret
odr5:
        sub c
        ret
odr_up:
        cp 4                    ; above: right 4 - k, left 12 + k (16: 0)
        jr nz,odr6
        sub c
        ret
odr6:
        add a,c
        and 15
        ret
odr_lt:                         ; HL = the quotient, A = k: k + 1 when HL >= DE (HL kept)
        push hl
        or a
        sbc hl,de
        pop hl
        ret c
        inc a
        ret
of_shot:                        ; obj_muzzle and proj_spawn: the bullet from the frame's muzzle (en_muzzle: the facing
        ld a,(en_frame)         ; mirrors it), then its speed 64 (eb_fire gives every type EB_SPD): the free record
        sub 5                   ; eb_fire takes, its first
        cp 3
        ret nc
        ld e,a
        add a,a
        add a,e
        ld e,a
        ld d,0
        ld hl,of_muz
        add hl,de
        ld ix,eb_tab
        ld b,EB_N
ofs1:
        ld a,(ix+0)
        or a
        jr z,ofs2
        ld de,EB_LEN
        add ix,de
        djnz ofs1
        ret
ofs2:
        push ix
        call en_muzzle
        pop ix
        ld a,(ix+0)
        cp 3
        ret nz                  ; (not made)
        ld a,(ix+1)             ; its direction: 64 x $70D2's unit (8.8)
        add a,a
        ld e,a
        ld d,0
        ld hl,of_units
        add hl,de
        ld a,(hl)
        call of_x64
        ld (ix+8),e
        ld (ix+9),d
        inc hl
        ld a,(hl)
        call of_x64
        ld (ix+10),e
        ld (ix+11),d
        ret
of_x64:                         ; DE = A (signed) x 64
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld a,6
ox1:
        sla e
        rl d
        dec a
        jr nz,ox1
        ret
of_muz:                         ; $6DD2 (obj_muzzle, +$1E 3, type $0F) frames 5-7: dx, dy, the direction (0 level, 2
        if THUG100              ; down at 45 degrees, 4 down; eb_vel's). (THUG2) EN2 at 100 % (rom.inc THUG100, the
        db 37,-45,0, 25,-20,2, 2,-12,4      ; Makefile's): the arcade's own; (F7d) at 75 % the arcade's (37, -45), (25,
        else                    ; -20), (2, -12) scaled (tools/msxenemies.py: about the object's place), so that the
        db 28,-34,0, 19,-15,2, 2,-9,4       ; shot leaves the scaled rifle's tip
        endif
of_units:                       ; $70D2's units by direction (eb_vel's, msx/bullets.asm)
        db 48,0, 45,24, 34,45, 24,59, 0,64, -19,59, -34,45, -45,24
        db -48,0, -45,-24, -34,-45, -19,-59, 0,-64, 19,-59, 34,-45, 45,-24

; --- (F7g) type $08, the jet-pack trooper (obj_08 $11564, REA): its states by en_act (+$38): 0 the set-up ($1158E), 1
; the flight ($115B6), 2 the stop and its shots ($11AEE). The slot's fields: en_scr the path's step (+$3B), en_ph bit 0
; the burst done and bit 1 right of him at the set-up (+$18), en_anim +$1C, en_burst the shots (+$3D), en_ticks the
; stop's ticks (+$1A), en_fire the swoop's step (+$3C), en_svx v2's saved height (+$3E), en_svf bit 7 the explosion
; asked. Its y moves here (vy: v2's swoop and climb; obj_after's move adds it, x_ty_move adds x only).
x_o08:
        ld a,(en_dead)
        or a
        jr z,o8a
o8_dead:                        ; killed (the death script $5098: one explosion, then gone): the boom at its place,
        ld a,1                  ; sound $25, once; hidden meanwhile (td_08 ends it)
        ld (en_hid),a
        ld hl,en_svf
        bit 7,(hl)
        ret nz
        set 7,(hl)
        ld a,025h
        call sfx
        ld a,(ED_PH)            ; (msx/ram2.asm bm_req's way, RAM2 not being in main_labels: the explosion asked
        or a                    ; of msx/boom.asm in the first of BM_Q0 and BM_Q1 free; none while ED-209 is
        ret nz                  ; about, none with both taken)
        ld hl,BM_Q0
        ld a,(hl)
        inc hl
        or (hl)
        dec hl
        jr z,o8d1
        ld hl,BM_Q1
        ld a,(hl)
        inc hl
        or (hl)
        dec hl
        ret nz
o8d1:
        ld de,(en_x)
        ld (hl),e
        inc hl
        ld (hl),d
        inc hl
        ld a,(en_y)
        ld (hl),a
        ret
o8a:
        ld a,(en_act)
        or a
        jr nz,o8b
        ld (en_scr),a           ; 0: +$18 bit 1 when his x <= its x; +$27 3, +$29 1; then 1
        ld (en_anim),a
        ld (en_burst),a
        ld (en_svf),a
        ld (en_fire),a
        ld hl,(rx)
        ld de,(en_x)
        or a
        sbc hl,de
        ld a,0
        jr z,o8a1
        jr nc,o8a2
o8a1:
        ld a,2
o8a2:
        ld (en_ph),a
        ld a,1
        ld (en_act),a
        ld hl,(en_y)
        ld (en_svx),hl
        ret
o8b:
        dec a
        jp nz,o8_fire
        call of_dir16           ; 1 ($115B6): his direction in 16 (dir16_up) gives its frame ($1163E by variant)
        ld c,a                  ; and its facing ($1168A: left for 9-15); frame 2 for 3 when he is 64 px or more
        ld e,a                  ; below or above it (unsigned)
        ld d,0
        ld hl,o8_ftab
        ld a,(en_var)
        cp 2
        jr nz,o8b1
        ld hl,o8_ftab2
o8b1:
        add hl,de
        ld b,(hl)
        ld a,b
        dec a
        jr z,o8b3
        ld hl,(ry)
        ld de,(en_y)
        or a
        sbc hl,de
        ld a,h
        or a
        jr nz,o8b2
        ld a,l
        cp 64
        jr c,o8b3
o8b2:
        ld b,2
o8b3:
        ld a,b
        ld (en_frame),a
        ld a,c
        cp 9
        ld a,0
        jr c,o8b4
        inc a
o8b4:
        ld (en_face),a
        call o8_move
        jp o8_my
o8_move:                        ; the variant's move ($11632: v0, v1 $116AA; v2 $11766 by +$3B)
        ld a,(en_var)
        cp 2
        jr z,o8_v2
        call o8_word            ; $116AA: the path's word: FFh a stop, else a direction
        cp 0FFh
        jr z,o8_stop
        call o8_vel
        jr o8_step
o8_v2:
        ld a,(en_scr)
        cp 2
        jr z,o8_swoop
        cp 4
        jp z,o8_climb
        call o8_word            ; $117B8: as $116AA, its height kept (+$3E) and +$1C 0
        cp 0FFh
        jr z,o8_stop
        call o8_vel
        ld hl,(en_y)
        ld (en_svx),hl
        xor a
        ld (en_anim),a
o8_step:                        ; $119CA: within 2 px of the step's distance to him ($11A16; v2 $11A2E): the next
        ld hl,(rx)              ; step
        ld de,(en_x)
        or a
        sbc hl,de
        call abs_hl
        ld a,(en_scr)
        ld e,a
        ld d,0
        push hl
        ld hl,o8_dist
        ld a,(en_var)
        cp 2
        jr nz,o8s1
        ld hl,o8_dist2
o8s1:
        add hl,de
        ld e,(hl)
        pop hl
        or a
        sbc hl,de
        call abs_hl
        ld de,2
        or a
        sbc hl,de
        ret nc
        ld hl,en_scr
        inc (hl)
        ret
o8_stop:                        ; FFh: still, the stop (+$38 2, +$1A 64, +$18 bit 0 off)
        ld hl,0
        ld (en_vx),hl
        ld (en_vy),hl
        ld a,2
        ld (en_act),a
        ld a,64
        ld (en_ticks),a
        ld hl,en_ph
        res 0,(hl)
        ret
o8_swoop:                       ; $11878: +$1C + 1, every 4 ticks +$3C + 1; past 7 the next step and the stop; else
        ld hl,en_anim           ; the swoop's direction by +$3C ($11916 when it began left of him, $1192E right)
        inc (hl)
        ld a,(hl)
        and 3
        jr nz,o8w1
        ld hl,en_fire
        inc (hl)
        ld a,(hl)
        cp 8
        jr c,o8w1
        ld (hl),0
        ld hl,en_scr
        inc (hl)
        xor a
        ld (en_anim),a
        jr o8_stop
o8w1:
        ld a,(en_fire)
        ld e,a
        ld d,0
        ld hl,o8_swl
        ld a,(en_ph)
        and 2
        jr z,o8w2
        ld hl,o8_swr
o8w2:
        add hl,de
        ld a,(hl)
        jr o8_vel
o8_climb:                       ; $11946: while its saved height is above it (+$3E < y) the path's direction, +$1C 0;
        ld hl,(en_svx)          ; then the next step and the stop
        ld de,(en_y)
        or a
        sbc hl,de
        jr nc,o8c1
        call o8_word
        call o8_vel
        xor a
        ld (en_anim),a
        ret
o8c1:
        ld hl,en_scr
        inc (hl)
        jr o8_stop
o8_word:                        ; A = the path's word at +$3B ($11730 or $11748 by +$18 bit 1; v2 $11848, $11860)
        ld a,(en_var)
        cp 2
        ld hl,o8_pl
        jr nz,o8o1
        ld hl,o8_pl2
o8o1:
        ld a,(en_ph)
        and 2
        jr z,o8o2
        ld de,12
        add hl,de
o8o2:
        ld a,(en_scr)
        ld e,a
        ld d,0
        add hl,de
        ld a,(hl)
        ret
o8_vel:                         ; A = a direction (dir16_units $11322): vx, vy = its unit x the variant's speed
        add a,a                 ; ($11760: v1 3584, v2 4096; 8.8: the unit x 14 or 16)
        ld e,a
        ld d,0
        ld hl,o8_units
        add hl,de
        ld a,(en_var)
        cp 2
        ld c,14
        jr nz,o8v1
        ld c,16
o8v1:
        ld a,(hl)
        call o8_mul
        ld (en_vx),de
        inc hl
        ld a,(hl)
        call o8_mul
        ld (en_vy),de
        ret
o8_mul:                         ; DE = A (signed) x C (B spent)
        push hl
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld hl,0
        ld b,c
o8m1:
        add hl,de
        djnz o8m1
        ex de,hl
        pop hl
        ret
o8_my:                          ; y + vy (8.8)
        ld de,(en_vy)
        ld a,d
        rla
        sbc a,a
        ld b,a
        ld c,d
        ld a,(en_yf)
        add a,e
        ld (en_yf),a
        ld hl,(en_y)
        adc hl,bc
        ld (en_y),hl
        ret
o8_fire:                        ; 2 ($11AEE): +$3B < 11: a shot every 4 ticks, 4 in all; at the stop's end (64 ticks,
        ld a,(en_scr)           ; or at once with +$3B 11) the flight again, +$3B + 1 (past 10: 0)
        cp 11
        jr nc,o8f3
        ld hl,en_ph
        bit 0,(hl)
        jr nz,o8f2
        ld hl,en_anim
        inc (hl)
        ld a,(hl)
        and 3
        jr nz,o8f2
        call o8_shot
        ld hl,en_burst
        inc (hl)
        ld a,(hl)
        cp 4
        jr nz,o8f2
        ld hl,en_ph
        set 0,(hl)
o8f2:
        ld hl,en_ticks
        dec (hl)
        ret nz
o8f3:
        ld a,1
        ld (en_act),a
        xor a
        ld (en_anim),a
        ld (en_burst),a
        ld (en_ticks),a
        ld hl,en_ph
        res 0,(hl)
        ld hl,en_scr
        inc (hl)
        ld a,(hl)
        cp 11
        ret c
        ld (hl),0
        ret
o8_shot:                        ; obj_muzzle by its frame (+$1E 2: (0, -8) down, (18, -15) diagonal, (20, -29)
        ld ix,eb_tab            ; across), projectile type 2 at 22 (EB_SPD), sound $10; none with no free record
        ld b,EB_N
o8h1:
        ld a,(ix+0)
        or a
        jr z,o8h2
        ld de,EB_LEN
        add ix,de
        djnz o8h1
        ret
o8h2:
        ld a,(en_frame)
        dec a
        ld e,a
        add a,a
        add a,e
        ld e,a
        ld d,0
        ld hl,o8_muz
        add hl,de
        call en_muzzle
        ld a,010h
        jp sfx
o8_muz:
        db 0,-8,4, 18,-15,2, 20,-29,0
o8_ftab:                        ; $1164A (v0, v1) and $1166A (v2) by direction
        db 3,3,3,3,2,2,2,2,1,2,2,2,2,3,3,3
o8_ftab2:
        db 3,3,3,3,3,2,2,2,1,2,2,2,3,3,3,3
o8_pl:                          ; $11730 (left of him at the set-up), $11748 (right): directions, FFh the stops
        db 4,0FFh,4,0FFh,4,0FFh,4,0FFh,12,0FFh,12,0FFh
        db 12,0FFh,12,0FFh,12,0FFh,12,0FFh,4,0FFh,4,0FFh
o8_pl2:                         ; $11848, $11860 (v2)
        db 4,0FFh,0FFh,0FFh,0,0FFh,4,0FFh,12,0FFh,12,0FFh
        db 12,0FFh,0FFh,0FFh,0,0FFh,12,0FFh,4,0FFh,4,0FFh
o8_dist:                        ; $11A16 by +$3B
        db 112,112,64,64,56,56,88,88,112,112,112,112
o8_dist2:                       ; $11A2E (v2)
        db 112,112,0,0,0,0,80,80,96,96,128,128
o8_swl:                         ; $11916, $1192E: the swoop's directions
        db 5,6,7,8,7,6,5,4
o8_swr:
        db 11,10,9,8,9,10,11,12
o8_units:                       ; dir16_units $11322: x, y by direction (0 up, 4 right, 8 down, 12 left)
        db 0,-64, 19,-59, 34,-45, 45,-24, 48,0, 45,24, 34,45, 24,59
        db 0,64, -19,59, -34,45, -45,24, -48,0, -45,-24, -34,-45, -19,-59

; --- (F7g) type $12, the junk slab (obj_12 $1D744, REA): en_ph bit 0 begun, bit 1 rolling, bit 2 to the right (+$3B);
; en_svx its y speed (+$3C, 8.8); en_burst its hit classes (TF_CLASS: 0 until it rolls, then +$27's 0Bh). Waiting
; ($1D77E) hidden until he is within 96 px; then its way toward him, kept; rolling ($1D7CE) 1.25 px a tick, its y speed
; + 0.15625 a tick; falling ($1D800, $1D88E) onto a solid in a lower 8-px row it bounces: y speed -2.25, sound $26.
x_o12:
        ld a,(en_dead)
        or a
        jp nz,o8_dead
        ld hl,en_ph
        bit 0,(hl)
        jr nz,o12a
        set 0,(hl)
        ld hl,0
        ld (en_svx),hl
        xor a
        ld (en_burst),a
        ld (en_svf),a
        ld (en_act),a
o12a:
        ld hl,en_ph
        bit 1,(hl)
        jr nz,o12c
        ld a,1
        ld (en_hid),a
        ld hl,(en_x)
        ld de,(rx)
        or a
        sbc hl,de
        ld a,h
        push af
        call abs_hl
        ld de,97
        or a
        sbc hl,de
        pop bc
        ret nc
        ld a,b
        rla
        ld a,2
        jr nc,o12b
        ld a,6
o12b:
        ld hl,en_ph
        or (hl)
        ld (hl),a
        ld a,00Bh
        ld (en_burst),a
        xor a
        ld (en_hid),a
o12c:
        ld a,(en_cool)          ; its touch on him (x_ty_hits: en_cool 24 at the touch): obj_step5 ($560E) sets +$31 bit
        cp 24                   ; 1, the hop flag, and leaves bit 2; $1D88E then hops it (y speed -2.25, sound $26) its
        jr nz,o12c1             ; way taken from +$31 bit 2: 0 after a touch, to the left. (The hit's hop, his shots
        ld hl,0FDC0h            ; on its armour writing +$31, is not here.)
        ld (en_svx),hl
        ld hl,en_ph
        res 2,(hl)
        ld a,026h
        call sfx
o12c1:
        ld hl,0FEC0h            ; -1.25
        ld a,(en_ph)
        and 4
        jr z,o12d
        ld hl,00140h
o12d:
        ld (en_vx),hl
        ld hl,(en_svx)
        ld de,40                ; + 0.15625
        add hl,de
        ld (en_svx),hl
        ld (en_vy),hl
        bit 7,h
        jp nz,o8_my
        ex de,hl                ; falling: its next y's 8-px row against its row now
        ld hl,(en_y)
        ld a,d
        ld c,a
        rla
        sbc a,a
        ld b,a
        ld a,(en_yf)
        add a,e
        adc hl,bc               ; HL = the next y
        ld de,(en_y)
        ld a,l
        xor e
        and 0F8h
        jr nz,o12e
        ld a,h
        cp d
        jp z,o8_my
o12e:
        ex de,hl                ; DE = the next y
        ld hl,(en_x)
        call gnd_probe
        or a
        jp z,o8_my
        ld hl,0FDC0h            ; a bounce: -2.25, sound $26
        ld (en_svx),hl
        ld (en_vy),hl
        ld a,026h
        jp sfx

; --- (F7c) the rifle sniper's drop (obj_0f_drop $11EA0, once: +$47; x_o0f10): a solid of type 5, weapon
; 3 with 15 rounds (sd_pick), at (x, y - 32) ($11F02, $11F04), the solids list's next record ($11F00: $84, in use);
; (F7t2a3) the slot after the map's objects, kept for it (SD_CAP: map 4 fills its 16). SO_GW FFh marks it (no ground box, no
; cells: sd_show takes its state as shown), its points 0 (the record's +$A-$13 are 0: inferred), shown at once,
; its time as a pickup's (sd_pick: from when he is near, 320 ticks, then 192 blinking). Its picture: the ITEM
; marker's two sprites over it (x_dmk10; the arcade's rifle, cells $95-$97 in palette 0, 48 x 16, is not converted).
; (hw61r) In rounds 4 and 5 it flies from there and comes to lie on the floor: x_rfly, at the bank's end (maps 1 and 2 have no sniper)
x_drop10:
        ld a,(en_svx)           ; (the drop's flag: en_svx, unused by $0F)
        or a
        ret nz
        inc a
        ld (en_svx),a
        ld a,(cr_jk+1)
        cp SD_CAP               ; (F7t2a3: SD_CAP, the slot kept for it: a map has 16 at most)
        ret nc
        ld c,a
        inc a
        ld (cr_jk+1),a
        call f10_ix
        push ix
        pop hl
        ld b,SO_LEN
sdd1:
        ld (hl),0
        inc hl
        djnz sdd1
        ld (ix+SO_TYPE),5
        ld (ix+SO_KIND),1
        ld (ix+SO_NEXT),0FFh
        ld (ix+SO_GW),0FFh
        ld hl,(en_x)
        ld (ix+SO_X),l
        ld (ix+SO_X+1),h
        ld hl,(en_y)
        ld de,-32
        add hl,de
        ld (ix+SO_Y),l
        ld (ix+SO_Y+1),h
        call f10_st
        ld (hl),1
        ld hl,H_BLK+SDO_SH
        call f10_hlc
        ld (hl),1
        ld hl,H_BLK+SDO_MK
        call f10_hlc
        ld (hl),0
        ld hl,H_BLK+SDO_PT
        call f10_hlc
        call f10_hlc
        xor a
        ld (hl),a
        inc hl
        ld (hl),a
        ret
; --- (F7d) the dropped rifle (the arcade's solid_frames[5]: cells $95, $96, $97 in palette 0, 48 x 16, their pieces' dy
; -8 and dx 8, -8, -24; tools/msxrifle.py: rifle.inc), in place of F7c's ITEM marker over the drop: three sprites in
; the marker's rows (mk_n 3: msx/m1far.asm mk_xy and mk_col come here through f10c), the table's last, behind every
; sprite (the arcade's solids' list), at the solid's x - 23 + 16 k and y - 7, a colour a line (RF_COL). Their patterns
; 55-57: W2_PAT's two (no weapon 2 or 3 shot while the drop lies there: the weapons are reset at each map's start, and
; weapon 3 comes from this drop) and the ITEM marker's $165 (put back by x_rfbk10 when a crate's marker shows), loaded
; into the set being written (mk_col's E) when rf_ld's bit for it is clear; w2_set's byte for it then 0, so that a
; later shot of weapon 3 loads its own.
RF_PAT:    equ MK_SLOT-2           ; (msx/solids.asm W2_PAT, 55: the grenade's kinds 14-15, never shown)
x_dmk10:                        ; (msx/solids.asm x_sd_tick, after sdt_go, through msx/ramx.asm f10c) the dropped
        ld a,(mk_n)             ; pickup shown (not taken, not on its blink's off turns) while no ITEM marker is: its
        or a                    ; rifle, mk_n 3
        ret nz
        ld a,(cr_jk+1)
        or a
        ret z
        dec a
        ld c,a
        call f10_ix
        ld a,(ix+SO_GW)
        inc a
        ret nz
        call f10_st
        or a
        ret z
        ld hl,H_BLK+SDO_PT+1
        call f10_hlc
        call f10_hlc
        bit 7,(hl)
        jr z,sdm1
        ld a,(cr_tk)
        and 4
        ret nz
sdm1:
        ld l,(ix+SO_X)          ; (the pieces' left edges at x - 15 - dx, their top at y - 15 - dy)
        ld h,(ix+SO_X+1)
        ld de,-23
        add hl,de
        ld (mk_wx),hl
        ld l,(ix+SO_Y)
        ld h,(ix+SO_Y+1)
        ld de,-7
        add hl,de
        ld (mk_wy),hl
        ld a,3
        ld (mk_n),a
        ret

x_rfxy10:                       ; (msx/m1far.asm mk_xy, mk_n 3) the rifle's rows in mk_rows: y its top's page line
        ld hl,(mk_wx)           ; less 1 (216 a line up), x on the plane (-32..-1: EC and x + 32), a sprite off the
        ld de,-WORLD_X0         ; plane's columns hidden (hide_y)
        add hl,de
        ld de,(spr_base)
        or a
        sbc hl,de
        ld a,(mk_wy)
        dec a
        cp 216
        jr nz,rfx1
        dec a
rfx1:
        ld c,a
        ld ix,mk_rows
        ld b,4*RF_PAT
        call rfx_row
        ld b,4*RF_PAT+4
        call rfx_row
        ld b,4*RF_PAT+8
rfx_row:                        ; HL = the sprite's x on the plane (16 bits), C = y, B = its pattern x 4: its row at
        ld e,l                  ; IX; IX + 4, HL + 16
        ld d,0
        ld a,h
        or a
        jr z,rfr1
        inc a
        jr nz,rfr_off
        ld a,l
        cp 0E0h
        jr c,rfr_off
        add a,32
        ld e,a
        ld d,080h
rfr1:
        ld (ix+0),c
        jr rfr2
rfr_off:
        ld a,(hide_y)
        ld (ix+0),a
        ld e,0
rfr2:
        ld (ix+1),e
        ld (ix+2),b
        ld (ix+3),d
        ld de,4
        add ix,de
        ld de,16
        add hl,de
        ret

x_rfcol10:                      ; (msx/m1far.asm mk_col, mk_n 3) E = the set being written: the rifle's patterns there
        call rf_load            ; (rf_ld), then its colour rows at mk_place (each line's RF_COL with the row's EC)
        ld a,(mk_place)
        call sw_hgrp            ; (cf4b: a split's rows each at its place)
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,e
        or a
        ld bc,02C00h            ; 1EC00h
        jr z,rfc0
        ld bc,02800h            ; 1E800h
rfc0:
        add hl,bc
        ld a,7
        call vram_ati
        ld hl,mk_rows+3         ; each row's EC byte
        ld de,RF_COL
        ld b,3
rfc1:
        call sw_hrow            ; (C: not in this pass's table, cf4c)
        jr c,rfc3
        push bc
        ld c,(hl)
        ld b,16
rfc2:
        ld a,(de)
        or c
        out (VDP_DATA),a
        inc de
        djnz rfc2
        pop bc
        jr rfc4
rfc3:
        ld a,e
        add a,16
        ld e,a
        jr nc,rfc4
        inc d
rfc4:
        inc hl
        inc hl
        inc hl
        inc hl
        djnz rfc1
        ret

rf_load:                        ; E = a set: the rifle's three patterns into its 55-57 unless rf_ld's bit says they are
        ld a,e                  ; there (DE kept)
        inc a
        ld b,a
        ld hl,rf_ld
        and (hl)
        ret nz
        ld a,(hl)
        or b
        ld (hl),a
        ld hl,w2_set
        ld d,0
        add hl,de
        ld (hl),d
        ld a,e
        or a
        ld hl,03000h+RF_PAT*32  ; 1F000h + 55 x 32 (set 0), 1E000h + (set 1)
        jr z,rfl1
        ld hl,02000h+RF_PAT*32
rfl1:
        ld a,7
        call vram_ati
        ld hl,RF_PATS
        ld bc,96*256+VDP_DATA
rfl2:
        outi
        jr nz,rfl2
        ret

x_rfbk10:                       ; (msx/m1far.asm mk_col, a crate's marker, rf_ld set) E = the set being written: its
        ld a,e                  ; pattern 57 back to the marker's $165 where the rifle's lies (DE kept)
        inc a
        ld b,a
        ld hl,rf_ld
        and (hl)
        ret z
        ld a,b
        cpl
        and (hl)
        ld (hl),a
        ld a,e
        or a
        ld hl,03000h+MK_SLOT*32
        jr z,rfb1
        ld hl,02000h+MK_SLOT*32
rfb1:
        ld a,7
        call vram_ati
        ld hl,MK_PAT
        ld bc,32*256+VDP_DATA
rfb2:
        outi
        jr nz,rfb2
        ret
        include "mark_pat.inc"  ; (tools/msxmark.py: MK_PAT, $165's pattern first)
        include "rifle.inc"     ; (tools/msxrifle.py: RF_PATS, RF_COL)

f10_ix:                         ; (msx/solids.asm sd_ix's) C = an object: IX -> it (BC, DE, HL kept)
        push hl
        push de
        ld l,c
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,PAL_RAM+SDR_OBJ
        add hl,de
        push hl
        pop ix
        pop de
        pop hl
        ret
f10_st:                         ; (sd_st's) C = an object: HL -> its state, A = it
        ld hl,H_BLK+SDO_ST
f10_hlc:                        ; HL += C, A = (HL)
        push af
        ld a,l
        add a,c
        ld l,a
        jr nc,fhc1
        inc h
fhc1:
        pop af
        ld a,(hl)
        ret
        include "bike_ram.inc"  ; (VM_TY0, VM_TY1)
        include "b4load10.asm"

; --- (F7j) map 4's queues (a map whose type bank plays the rifle sniper $0F: ty_idx + $0F). In the arcade every record
; spawns as its trigger comes into view; the port's street slot holds one actor, so the others wait. Here none of the
; street's records is dropped nor left to expire, and the sniper never waits (the user, 2026-11-19: "ele deve ser o
; primeiro na fila do jogo. o resto vai aparecendo na ordem"). The state, zeroed at each map's start, is msx/ram.inc's
; q_dat (RAMX): q_pri, q_taken, q_ndef, q_def, q_park.
; - The street's queue (SP_WAIT) full, or records already waiting beyond it: a record waits beyond it (its bit in
;   q_def, by index), moved into the queue, lowest index first, as the queue frees (x_q_turn10), its camera word its
;   trigger x - 512 (the camera when its trigger came into view): it comes from its edge as a queued one does.
; - The bike ($05): at the queue's head, the others kept behind it (the fixed code's sq_head drops them).
; - The sniper: when the spawner reads its record it comes at once (q_pri); the street slot's actor, if any (not a
;   hostage's taker, h_on, nor the bike, whose picture is the VDP's: then the sniper comes the moment the slot frees),
;   is parked whole (q_park) and back as it was the moment the slot frees again, before the queue.
x_q_push10:                     ; (the spawner: IX -> the record at 8000h, C its queue, HL -> that queue, sp_idx its
        ld a,(ix+0)             ; index + 1) NC: done (the spawner reads on)
        cp 00Fh
        jr z,qp_sn
        ld a,c
        or a
        jr nz,qp_push           ; (the up-high and field queues as before)
        ld a,(ix+0)
        cp 005h
        jr z,qp_bike
        ld a,(q_ndef)
        or a
        jr nz,qp_def
        ld a,(hl)
        cp SP_WAIT
        jr nc,qp_def
qp_push:
        ld a,(sp_idx)
        dec a
        ld b,a
        call sq_push
        or a
        ret
qp_def:                         ; beyond the queue: its bit (records 0-127: q_def's 16 bytes; map 4 has 62, map 3 117)
        ld a,(sp_idx)
        dec a
        cp 128
        jr nc,qp_push
        call qd_bit
        or (hl)
        ld (hl),a
        ld hl,q_ndef
        inc (hl)
        or a
        ret
qp_bike:                        ; (the queue full: its newest waits beyond it first, lower than any there)
        ld a,(hl)
        cp SP_WAIT
        jr c,qpb1
        push hl
        inc hl
        ld a,(hl)
        add a,SP_WAIT-1
        and SP_WAIT-1
        inc hl
        ld e,a
        ld d,0
        add hl,de
        ld a,(hl)
        call qd_bit
        or (hl)
        ld (hl),a
        ld hl,q_ndef
        inc (hl)
        pop hl
        dec (hl)
qpb1:
        inc (hl)                ; count + 1, head - 1: its entry the head, its camera now
        inc hl
        ld a,(hl)
        dec a
        and SP_WAIT-1
        ld (hl),a
        inc hl
        ld e,a
        ld d,0
        add hl,de
        ld a,(sp_idx)
        dec a
        ld (hl),a
        ld a,e
        ld c,0
        call spc_of
        ld de,(cam_x)
        ld (hl),e
        inc hl
        ld (hl),d
        or a
        ret
qp_sn:                          ; the sniper's record: once
        ld a,(sp_idx)
        ld hl,q_taken
        cp (hl)
        ret z
        ld (hl),a
        ld (q_pri),a
        ld a,(sl_blk)           ; (the street slot's block, out: its en_on)
        or a
        ret z
        ld a,(h_on)
        or a
        ret nz
        ld a,(sl_blk+en_type-en_on)
        cp 005h
        jr z,qps1
        ld hl,sl_blk
        ld de,q_park
        call sl_copyb           ; (F7s1: SL_LEN LDIs, 16 T a byte against LDIR's 21)
        ld hl,(q_park+en_x-en_on)       ; (F8b2) its x relative to the camera (q_def took q_pcam's bytes)
        ld de,(cam_x)
        or a
        sbc hl,de
        ld (q_park+en_x-en_on),hl
        xor a
        ld (sl_blk),a
        ret
qps1:
        or a
        ret

x_q_turn10:                     ; (sp_turn, the street slot free: its block in at en_on, C = 0) carry: record B now, DE
        ld a,(ED_PH)            ; = cam_x (its own place); Z, NC: the slot holds its parked actor again; NZ, NC: the
        or a                    ; queue as before (C = 0). From the boss point on (ED_PH 1): qt_boss
        jp nz,qt_boss
        ld a,(q_pri)
        or a
        jr z,qt1
        dec a
        ld b,a
        xor a
        ld (q_pri),a
        ld c,a
        ld de,(cam_x)
        scf
        ret
qt1:
        ld a,(q_park)
        or a
        jr z,qt2
        ld hl,q_park
        ld de,en_on
        call sl_copyb           ; (F7s1: SL_LEN LDIs, 16 T a byte against LDIR's 21)
        ld hl,(en_x)            ; (SPAWN5b) its x against the camera (view x + 256): one inside the view (view x -15
        ld de,241               ; to 255) comes back just off the nearer edge (view x -48 or 288, a street walker's
        or a                    ; places), never mid-view, where the arcade shows no enemy appear (its actor stayed:
        sbc hl,de               ; the one street slot and its park are the port's)
        jr c,qt1k
        ld de,512-241
        sbc hl,de
        jr nc,qt1k
        ld de,128
        add hl,de               ; (bit 15: left of the view's middle)
        ld de,256-48
        bit 7,h
        jr nz,qt1s
        ld de,256+288
qt1s:
        ld (en_x),de
qt1k:
        ld hl,(cam_x)           ; at the place in the view it had (its x moved by the camera's move since, as a
        ld de,(en_x)            ; queued street enemy's: msx/enemies.asm sp_turn; F8b2: its en_x kept relative to
        add hl,de               ; the camera at the park)
        ld (en_x),hl
        xor a
        ld (q_park),a
        ld c,a
        ret
qt2:
        ld a,(q_ndef)           ; the lowest waiting beyond the queue into it, while it has room
        or a
        jr z,qt8
        ld a,(sp_q)
        cp SP_WAIT
        jr nc,qt9
        call qd_first
        ld hl,q_ndef
        dec (hl)
        ld b,a
        push bc
        call sp_rec             ; (IX -> its record at 8000h)
        pop bc
        ld c,0
        ld hl,sp_q
        call sq_push            ; HL -> its camera word's high byte
        push hl
        ld l,(ix+2)
        ld h,(ix+3)
        ld de,-512
        add hl,de
        ex de,hl
        pop hl
        ld (hl),d
        dec hl
        ld (hl),e
qt9:
        ld c,0
        ld a,1
        or a
        ret
qt_boss:                        ; (F7h5) from the boss point on (msx/boss4.asm x_b4_tick: ED_PH 1) the records waiting
        xor a                   ; beyond the queue, the sniper's call and a parked actor are dropped, as the boss set's
        ld (q_pri),a            ; spawn (b4_init, ED_PH 2) empties the queues: none comes into the fight. One did on
        ld (q_park),a           ; main's d7a5b59 (the FS-A1GT, seed 52, tick 2082), a motorcycle: its bk_hold (msx/
        ld hl,q_ndef            ; bikevdp.asm) read the boss set's RAM, the tile cache's, as its slots' tiles and
        ld b,17                 ; wrote FFh through them into ISR8_AT's routine, whose RRCA became an RST 38h: every
qtb1:                           ; interrupt then nested in it down to the stack's end (q_ndef and q_def's 16 bytes)
        ld (hl),a
        inc hl
        djnz qtb1
        jr qt9
        if M5_CAP == 2          ; (F10c2) map 5, option (b): nothing of the street's waits; the up-high queue's next
qt8:                            ; trooper may come in the street slot (msx/far23.asm x_m5q)
        ld a,(st_map)
        cp 5
        jr nz,qt9
        ld a,(sp_q)
        or a
        jr nz,qt9
        ld a,FAR23_BANK
        ld hl,m5q23
        call fx_far
        jr nc,qt9
        ld b,a
        ld c,0
        scf
        ret
        else
qt8:       equ qt9
        endif

qd_bit:                         ; A = a record's index: HL -> its byte in q_def, A its bit (BC kept)
        push bc
        ld c,a
        srl a
        srl a
        srl a
        ld e,a
        ld d,0
        ld hl,q_def
        add hl,de
        ld a,c
        and 7
        ld b,a
        ld a,1
        jr z,qdb2
qdb1:
        add a,a
        djnz qdb1
qdb2:
        pop bc
        ret
qd_first:                       ; A = the lowest index whose bit is set in q_def: its bit cleared
        ld hl,q_def
        ld c,0
qdf1:
        ld a,(hl)
        or a
        jr nz,qdf2
        inc hl
        ld a,c
        add a,8
        ld c,a
        cp 128
        jr c,qdf1
        xor a
        ret
qdf2:
        ld b,1
qdf3:
        rrca
        jr c,qdf4
        inc c
        sla b
        jr qdf3
qdf4:
        ld a,b
        cpl
        and (hl)
        ld (hl),a
        ld a,c
        ret


; --- (F7j5) The ninth sprite on a line (the FS-A1GT's pictures 805-813, F7j4 fault 3): his 5 (CAP 5, his pairs never
; cut), the up-high slot's and the street slot's with every pair of theirs cut still make 9 on a line, and the VDP
; leaves out the ninth, a body's row. The main thread's decision (an accessory gives way before a body, the rule of
; F7j4's flash): his sprite that carries only the rifle's tip goes after the other enemies' rows, so the VDP leaves it
; out there instead. The tip: weapon 3 held (the rifle's head), the entry farthest on the aim's side (aim 4-7: the
; left), a box of one layer (link 0) whose 16 columns no other entry of his reaches. Its row moves only when one of
; its 16 lines holds over 8 sprites after the budget's cuts (bcnt, both enemy slots drawn; none while a split is
; planned: bcnt holds its lists then). The tip's row becomes the characters' last in sat_buf (n_robo less one, n_en
; one more: the tiers' rows stay where pjr4 put them), its pool entry is parked after his rows in row_src, and its
; place follows the other enemies' (tier 2's one later). msx/swfar.asm sat_rows writes its row after the other
; enemies', x_tipc10 its colour rows; tools/checkframe.py models it (the tip behind the other enemies, left out on
; the lines where 8 sprites stand before it).
x_tip10:                        ; (robo_sprites, D = r_place + n_robo) the other enemies' places (DR_PLACE: msx/swfar.asm
        xor a                   ; en_pass, B 0), the tip's (t_place), D past them; FAR mapped again at the end
        ld (r_tip),a
        ld (t_place),a
        ld a,(SW_SV)
        or a
        jp nz,xtp_no
        ld a,(spr_hb)
        cp SPD_W3B
        jp nz,xtp_no
        ld a,(db_blk+DR_NROWS)
        or a
        jp z,xtp_no
        ld a,(db_blk+DB_LEN+DR_NROWS)
        or a
        jp z,xtp_no
        ld a,(n_robo)
        cp 2
        jp c,xtp_no
        ld a,(r_comp)
        call rec_of             ; B = n, HL -> m (his record at 8000h)
        inc hl                  ; -> the first entry: dy, dx, bank, offset, link
        ld a,(r_aim)
        cp 4
        sbc a,a
        cpl
        ld c,a                  ; 0: the right, FFh: the left (dx complemented: the order reversed)
        push hl
        ld a,b
        push af
        ld de,0                 ; D: the farthest (dx ^ 80h, unsigned), E: the next farthest of the others
xtp1:
        inc hl
        ld a,(hl)
        dec hl
        xor c
        xor 080h
        cp d
        jr c,xtp2
        jr z,xtp2b
        ld e,d
        ld d,a
        pop af
        push af
        sub b
        ld (t_place),a          ; (its index, for now)
        jr xtp3
xtp2b:
        ld e,a                  ; (a pair's other half or another box on its columns)
        jr xtp3
xtp2:
        cp e
        jr c,xtp3
        ld e,a
xtp3:
        push bc
        ld bc,6
        add hl,bc
        pop bc
        djnz xtp1
        pop af
        pop hl
        ld a,d
        sub e
        cp 16
        jp c,xtp_no             ; another entry within its 16 columns: none
        ld a,(t_place)
        ld c,a
        add a,a
        add a,c
        add a,a
        add a,5
        ld e,a
        ld d,0
        add hl,de
        ld a,(hl)
        or a
        jp nz,xtp_no            ; (a pair's: none)
        ld a,c                  ; (F8a2) its row: the one with its pattern (the entry's slot x 4; his rows off the
        add a,a                 ; plane take no row, msx/robosprites.asm rr_hide); none: off the plane
        add a,a
        ld e,a
        ld a,(n_robo)
        ld b,a
        ld hl,sat_buf+2
        ld c,0
xtp_f:
        ld a,(hl)
        cp e
        jr z,xtp_f2
        inc l
        inc l
        inc l
        inc l
        inc c
        djnz xtp_f
        jp xtp_no
xtp_f2:
        ld a,c
        ld (t_place),a          ; (its row's index, for now)
        dec l
        dec l
        ld a,(hl)               ; its row's y
        call cp_hide
        jp z,xtp_no
        inc a                   ; its first line
        call band_max           ; the most sprites on its 16 lines (0: under 9 on each)
        cp 9
        jp c,xtp_no
        ld a,(t_place)
        ld c,a
        ld a,(n_robo)
        ld hl,n_en
        add a,(hl)
        ld h,sat_buf/256
        call xtp_rot            ; sat_buf: its row the characters' last
        ld a,(t_place)
        ld c,a
        ld a,(n_robo)
        ld h,row_src/256
        call xtp_rot            ; row_src: its pool entry after his others
        ld hl,n_robo
        dec (hl)
        ld hl,n_en
        inc (hl)
        ld a,1
        ld (r_tip),a
xtp_pl:
        ld a,(r_place)          ; the other enemies' places after his rows (an explosion's slot, list 4: on top)
        ld hl,n_robo
        add a,(hl)
        ld d,a
        ld iy,db_blk+DB_LEN
        ld a,(sl_blk+SL_LEN+1)
        call xtp_s
        ld iy,db_blk
        ld a,(sl_blk+1)
        call xtp_s
        ld a,d
        ld (t_place),a          ; the tip's place, tier 2's after it
        ld hl,r_tip
        add a,(hl)
        ld d,a
        ld a,FAR_BANK
        jp mapa
xtp_no:                         ; (F7j6) the rule does not fire: robo_sprites' own `ld bc,0 / call en_passf`, exactly
        xor a                   ; as before F7j5 (en_pass's B 0, FAR's code): t_place 0 again, D = r_place + n_robo
        ld (t_place),a          ; again, FAR mapped and en_pass jumped to (msx/robocop.asm kb_map); en_pass returns
        ld a,(r_place)          ; to robo_sprites
        ld hl,n_robo
        add a,(hl)
        ld d,a
        ld bc,0
        ld hl,en_passf
        ld a,FAR_BANK
        jp kb_map
xtp_s:
        cp 00Eh
        ret z
        ld (iy+DR_PLACE),d
        ld a,(iy+DR_NROWS)
        add a,d
        ld d,a
        ret

xtp_rot:                        ; H = a table's page (rows of 4 bytes from its start), A = its rows, C = the tip's
        ld b,a                  ; index: its row moved to the last place, the rows after it one place up
        ld a,c
        add a,a
        add a,a
        ld l,a
        ld e,(hl)
        inc l
        ld d,(hl)
        inc l
        push de
        ld e,(hl)
        inc l
        ld d,(hl)
        inc l
        push de
        ld a,b
        dec a
        sub c
        add a,a
        add a,a
        jr z,xtr1               ; (the last already)
        push bc
        ld c,a
        ld b,0
        ld d,h
        ld a,l
        sub 4
        ld e,a
        ldir
        ex de,hl
        pop bc
        jr xtr2
xtr1:
        ld a,l
        sub 4
        ld l,a
xtr2:
        inc l
        inc l
        inc l
        pop de
        ld (hl),d
        dec l
        ld (hl),e
        dec l
        pop de
        ld (hl),d
        dec l
        ld (hl),e
        ret

x_tipc10:                       ; (msx/swfar.asm x_sat's end, each pass) the tip's 16 colour rows at t_place in the
        ld a,(r_tip)            ; set being written (ru_col's way: its EC bit, a hit's flash; a split's pass through
        or a                    ; the hooks), from its pool entry read at 8000h (this bank is at A000h)
        ret z
        ld a,(t_place)
        call sw_hgrp
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,(spr_set)
        xor 1
        ld bc,02C00h            ; 1EC00h
        jr z,xtc1
        ld bc,02800h            ; 1E800h
xtc1:
        add hl,bc
        ld a,7
        call vram_ati
        call sw_hrow            ; (C: not in this pass's table)
        ret c
        ld a,(n_robo)
        add a,a
        add a,a
        ld l,a
        ld h,row_src/256
        ld a,(hl)
        add a,SPR_BANK
        call map8
        inc l
        ld e,(hl)
        inc l
        ld a,(hl)
        add a,080h
        ld d,a
        inc l
        ld c,(hl)               ; its EC bit
        ld hl,32
        add hl,de               ; its colour bytes
        ld b,16
        ld a,(r_hurt)
        or a
        jr z,xtc3
        ld a,c
        or FLASH_COL
        ld c,a
xtc2:
        ld a,(hl)
        and 040h
        or c
        out (VDP_DATA),a
        inc hl
        djnz xtc2
        ret
xtc3:
        ld a,(hl)
        or c
        out (VDP_DATA),a
        inc hl
        djnz xtc3
        ret

; --- (F7j4) the table's 32: the effects give way before a character's row (the user's decision, 2026-11-20)
x_flg10:                        ; (robo_sprites rs_rm, b_room set) the enemies' rows after the budget's cuts over
        ld a,(spr_hb)           ; (F7j6, the main thread's decision) only while weapon 3 is held (the rifle: his 20
        cp SPD_W3B              ; rows are the only case over the 32; x_tip10's test); with any other weapon rs_rm's
        jp nz,en_room           ; own en_room as before F7j4 (maps 1 and 2 keep their merged behaviour)
        ld ix,e_nb              ; b_room (bud32 had no pair left to cut, no split holds them): his muzzle flash
        call rows_sum           ; goes first (his composition without it: the rifle's flash is up to 9 rows), then
        ld hl,b_room            ; a slot that holds an effect (the wheels, an explosion: x_en_room's kinds), each
        cp (hl)                 ; time with his rows, the budget and the room made again (robo_sprites rsm0); then
        jr z,xfg_en             ; x_en_room as before (a dying enemy gives way for rows that still do not fit). The
        jr c,xfg_en             ; projectiles have item D. A picture within the 32 never comes here (maps 1 and 2:
        ld a,(r_flh)            ; only where a character's row would be lost)
        or a
        jr z,xfg_fx
        xor a
        ld (r_flh),a            ; (the picture's flash latch: x_cad_set clears it at the next burst)
        call robo_frames_comp
xfg_re:
        xor a                   ; (one table again, as at robo_sprites' start)
        ld (SW_SV),a
        ld (SW_MODE),a
        ld (SW_PASS),a
        pop hl                  ; (rs_rm's return: robo_sprites goes on from rsm0)
        jp rsm0
xfg_fx:
        ld hl,sl_blk+SL_LEN     ; slot 1, then slot 0 (or the hostage's owner: x_en_room's order)
        ld de,db_blk+DB_LEN
        call xfg_one
        jr z,xfg_re
        ld hl,(db_own0)
        ld de,db_blk
        call xfg_one
        jr z,xfg_re
xfg_en:
        jp en_room
xfg_one:                        ; HL -> a slot's block, DE -> its draw block: Z when it held an effect (now gone,
        ld a,(hl)               ; as x_en_room lets one go)
        or a
        jr z,xfg_no
        inc hl
        ld a,(hl)               ; (en_type)
        dec hl
        cp 006h
        jr z,xfg_yes
        cp 00Eh
        jr nz,xfg_no
xfg_yes:
        xor a
        ld (hl),a
        ld (de),a
        ret
xfg_no:
        or 1
        ret

; --- (F7t1) the map's animated scenery, $1B (obj_1b $918A, REA; docs/ARCADE_ANALYSIS.md): map 4's rollers at the ends
; of its conveyor deck (v1 at x 567, frames 1-4; v2 at 679, frames 5-8), one solid of kind 3 whose state 0-3 is their
; frame (tools/levelprops.py anim_records; its cells' four tiles, msx/ramx.asm sd_hook's one object). +$1C: 4 to 0,
; then the next frame, a frame every 5 ticks; no hits, no ground, no sound. Wherever he is (the rollers lie 168 px
; apart, and x_sd_tick's objects run within 256 px of him): its redraw is asked here as msx/solids.asm sd_show asks it,
; the job leaving out the cells no page shows (the scroll draws them from the map's words).
x_an10:                         ; (FAR6's x_sd_tick through f10c, FAR10 at A000h) BC, DE, HL, IX spent
        ld a,(cr_jk+1)
        or a
        ret z
        ld b,a
        ld c,0
        ld ix,PAL_RAM+SDR_OBJ
xan1:
        ld a,(ix+SO_KIND)
        cp 3
        jr nz,xan_n
        ld hl,H_BLK+SDO_ST
        ld e,c
        ld d,0
        add hl,de
        ld a,(ix+SO_T)          ; (its count: over 4 only from power-on RAM)
        cp 5
        jr c,xan2
        ld a,4
xan2:
        sub 1
        jr nc,xan3
        ld a,(hl)
        inc a
        and 3
        ld (hl),a
        ld a,4
xan3:
        ld (ix+SO_T),a
        ld a,(cr_jk)            ; sd_show's redraw: when its state differs from the pages' and no other is
        or a                    ; under way
        jr nz,xan_n
        ld a,(hl)
        ld de,SDO_SH-SDO_ST
        add hl,de
        cp (hl)
        jr z,xan_n
        ld (ix+SO_MP),a         ; (the map's words take it at once: sd_hook)
        ld d,a
        call xan_far            ; (F10a2) its cells off every page: the pages' state taken at once, no job (the
        ld a,d                  ; scroll draws them from the map's words). The job, every 5 ticks wherever he was,
        jr z,xan_ask            ; waited for the picture shown and walked its cells twice (msx/solids.asm sdf_go's
        ld (hl),a               ; dry pass) for no command: map 5's first 8 s ran 4-10 % fewer ticks than main's
        jr xan_n
xan_ask:
        ld (cr_jst),a
        ld a,c
        inc a
        ld (cr_jk),a
        ld a,(cr_tk)            ; (F5x2: its first tick, as msx/solids.asm ssh3's, for tools/checkframe.py's lag)
        ld (sd_jt),a
        xor a
        ld (cr_jc),a
        ld (sd_mst),a
        inc a
        ld (cr_js),a
xan_n:
        ld de,SO_LEN
        add ix,de
        inc c
        djnz xan1
        ret
xan_far:                        ; (F10a2) IX -> the object: NZ when its cells (SO_PTS: its first and last map column,
        ld a,(st_flags)         ; tools/mkrom.py) lie over 17 columns left of the screen or over 33 right of its left
        rrca                    ; edge, out of every page (the V9958's ring: 32 columns about the screen; the V9938's
        jr c,xaf_on             ; pages: the screen's, built from cam_x); Z otherwise, and on the vertical maps. E
        ld a,(cam_x+1)          ; spent
        rlca
        rlca
        rlca
        rlca
        and 0F0h
        ld e,a
        ld a,(cam_x)
        rrca
        rrca
        rrca
        rrca
        and 0Fh
        or e
        ld e,a                  ; E = cam_x / 16, the screen's first column
        ld a,(ix+SO_PTS+1)
        add a,17
        cp e
        jr c,xaf_off
        ld a,e
        add a,33
        cp (ix+SO_PTS)
        jr c,xaf_off
xaf_on:
        xor a
        ret
xaf_off:
        or 1
        ret

; --- (b4g; F7t1c: moved from msx/solids.asm, FAR6, for room) the crates' cells wait only where a VDP object's picture lies: a cell redrawn under a drawn box
; would come back old when that object's job puts its cache back (b4e.md 3: until b4g every cell waited while any
; grenade, explosion or mover's picture was on the pages: map 2's crates stayed whole while the taker was shown).
; NZ when the cell (cr_strip's map x, cr_row's line, 16 x 16) meets the union of the job under way (ed_job: a
; grenade's or the mover's), the mover's box drawn, a grenade's, the crates' explosion's (bm_on: from
; its request to its end) or a projectile's that D drew (pv_slot, bit 15 of its x). Page lines compare modulo
; 256 (the vertical maps' rings): a false meet only delays a cell.
sd_meet:
        ld a,(st_map)           ; (F10b4) map 4 only: x_mv_meet says Z on the others (233 T of fx_far a test saved)
        cp 4
        jr nz,smt_m4
        ld a,FAR14_BANK         ; (F7t1f) under a magnet's picture drawn or its job (msx/magvdp.asm x_mv_meet)
        ld hl,mv_meet14
        call fx_far
        ret nz
smt_m4:
        ld a,(ED_PH+6)          ; (ed_job, msx/ed209.asm) a job under way: its union (the explosion's: its box,
        cp 32                   ; below), whose background its cache may hold already
        jr c,smt0
        ld hl,gn_ux             ; (32-47: a grenade's)
        cp 48
        jr c,smt0u
        ld hl,bk_ux             ; (48 on: the mover's)
        cp 64
        jr c,smt0u
        ld hl,H_BLK+SDO_DF+5    ; (b4h, 64 on: the flying drum's: msx/drumvdp.asm)
        cp LV_JOB
        jr c,smt0u
        ld hl,LVD+5             ; (F7b, 72 on: the lift's: msx/liftvdp.asm)
smt0u:
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld c,(hl)
        inc hl
        ld b,(hl)
        inc hl
        ld a,(hl)
        call smt_box
        jr z,smt0
        ld (st_edh),a           ; (FIX23) held by the job's union: its owner's next job waits a tick for the cell
        ret                     ; (msx/bikevdp.asm bkt_job; NZ kept)
smt0:                           ; (F5x: the mover's box drawn is the last test, msx/mcell_far.asm x_mb19)
        ld de,(H_BLK+SDO_DF)    ; (b4h) the flying drum's box drawn (FFFFh: none)
        ld a,d
        and e
        inc a
        jr z,smt1d
        ld a,(H_BLK+SDO_DF+3)
        ld b,a
        ld a,(H_BLK+SDO_DF+2)
        ld c,a
        ld a,DF_H
        call smt_box
        ret nz
smt1d:
        ld ix,gn_s              ; the grenades' two slots
        call smt_gn
        ret nz
        ld ix,gn_s+GS_LEN
        call smt_gn
        ret nz
        ld a,(BM_ON)            ; the crates' explosion (msx/boom.asm bm_x, bm_y: ED_PH+3, +5)
        or a
        jr z,smt2
        ld de,(ED_PH+3)
        ld a,(ED_PH+5)
        ld c,a
        ld b,BM_W
        ld a,BM_H
        call smt_box
        ret nz
smt2:
        ld a,(pv_ly1)           ; (F10b4) no projectile's box drawn (msx/pvdp.asm pv_span's pv_ly1 0, run after each
        or a                    ; slot's bit 15 set; a slot cleared leaves it high: the loop below, as before)
        jr z,smt5
        call smt_ln             ; (SPD7) L: the cell's line, for the slots' line test below
        ld ix,pv_slot           ; D's projectiles drawn by the VDP: map x (bit 15), first line, lines - 1 (bits 4-7)
        ld b,PV_N
smt3:
        ld a,(ix+3)             ; (SPD7) smt_box's line test first, inline: t = the box's first line - the cell's +
        inc a                   ; its lines - 1 (modulo 256) meets while under its lines + 15. Only a box whose lines
        jr z,smt4               ; meet goes through smt_box as before, so every result is the same, A, BC, DE, HL
        bit 7,(ix+1)            ; and IX at each return included (DE 4 and B 0 after the loop, C as it came; HL is
        jr z,smt4               ; made again at smt5). Mapa 8's slowest 10 s: 9 slots a call, 360 -> 210 T a box
        dec a
        rrca
        rrca
        rrca
        rrca
        and 15
        inc a
        ld h,a                  ; (its lines)
        add a,15
        ld e,a
        ld a,(ix+2)
        sub l
        add a,h
        dec a
        cp e
        jr nc,smt4              ; (t at or past its lines + 15: smt_box's smt_no)
        push bc
        ld e,(ix+0)
        ld a,(ix+1)
        and 07Fh
        ld d,a
        ld c,(ix+2)
        ld a,(ix+3)
        rrca
        rrca
        rrca
        rrca
        and 15
        inc a
        ld b,18                 ; (msx/pvdp.asm PV_BW)
        call smt_box
        pop bc
        ret nz
        call smt_ln             ; (smt_box spent L)
smt4:
        ld de,4
        add ix,de
        djnz smt3
smt5:
        ld hl,(bk_dx)           ; (PACE1) no mover's box drawn (bk_dx FFFFh): x_mb19's own result, sd_mo 0, A 0,
        ld a,h                  ; Z, NC, without fx_far
        and l
        inc a
        jr nz,smt5m
        ld (sd_mo),a
        ret
smt5m:
        ld a,FAR19_BANK         ; (F5x) the mover's box drawn, nothing else: Z, sd_mo 1 (msx/solids.asm sdf_free
        ld hl,mb19              ; puts the cell's part under it into the mover's cache, msx/mcell_far.asm)
        jp fx_far
smt_gn:                         ; IX -> a grenade's slot: its box drawn (x word at +1, FFFFh none; line +3)
        ld e,(ix+1)
        ld d,(ix+2)
        ld a,d
        and e
        inc a
        ret z
        ld c,(ix+3)
        ld b,GN_BW
        ld a,GN_BH
smt_box:                        ; DE = a box's map x, B its width, C its first page line, A its lines (1-240): NZ
        ld h,a                  ; when it meets the cell
        ld a,(cr_row)
        add a,a
        add a,a
        add a,a
        add a,a
        ld l,a                  ; (the cell's line)
        ld a,c
        sub l
        add a,h
        dec a
        ld l,a                  ; (its line - the cell's + its lines - 1, modulo 256)
        ld a,h
        add a,15
        cp l
        jr c,smt_no
        jr z,smt_no
        ld hl,(cr_strip)        ; (its map x - the cell's + its width - 1 < 15 + its width)
        ex de,hl
        or a
        sbc hl,de
        ld e,b
        ld d,0
        add hl,de
        dec hl
        ld a,b
        add a,15
        ld e,a
        ld a,0
        adc a,a
        ld d,a
        or a
        sbc hl,de
        jr nc,smt_no
        or 1
        ret
smt_no:
        xor a
        ret
smt_ln:                         ; (SPD7) L = the cell's line, cr_row x 16 modulo 256, as smt_box makes it (A spent)
        ld a,(cr_row)
        add a,a
        add a,a
        add a,a
        add a,a
        ld l,a
        ret

        if V9K
; --- (jy5) type $12, the junk slab, as the arcade's: x_o12 above is the MSX2 edition's
x4_o12:                          ; (jy5) its tick, then the hop ($1D88E, after the bounce): asked by its touch on him (obj_step5
        call x4_o12m             ; $560E: +$31 bit 1, bit 2 as the last punch left it) or by his punch (msx/far6.asm thp4: en_ph
        ld a,(en_dead)          ; bit 3, and bit 4 its way: to the right). -2.25 from the next tick's move on, sound $26. Once a
        or a                    ; touch: en_cool stays 24 while he falls or dies (bit 5)
        ret nz
        ld hl,en_ph
        bit 1,(hl)
        ret z                   ; (not rolling yet)
        ld a,(en_cool)
        cp 24
        jr z,o4h1
        res 5,(hl)
        jr o4h2
o4h1:
        bit 5,(hl)
        jr nz,o4h2
        ld a,(hl)
        or 28h
        ld (hl),a
o4h2:
        bit 3,(hl)
        ret z
        res 3,(hl)
        res 2,(hl)
        bit 4,(hl)
        jr z,o4h3
        set 2,(hl)
o4h3:
        xor a                   ; (+$40 0: it may bounce on any row again)
        ld (en_anim),a
        ld hl,0FDC0h
        ld (en_svx),hl
        ld a,026h
        jp sfx
x4_o12m:
        ld a,(en_dead)
        or a
        jp nz,o8_dead
        ld hl,en_ph
        bit 0,(hl)
        jr nz,o4a
        set 0,(hl)
        ld hl,0
        ld (en_svx),hl
        xor a
        ld (en_burst),a
        ld (en_svf),a
        ld (en_act),a
o4a:
        ld hl,en_ph
        bit 1,(hl)
        jr nz,o4c
        ld a,1
        ld (en_hid),a
        ld hl,(en_x)
        ld de,(rx)
        or a
        sbc hl,de
        ld a,h
        push af
        call abs_hl
        ld de,97
        or a
        sbc hl,de
        pop bc
        ret nc
        ld a,b
        rla
        ld a,2
        jr nc,o4b
        ld a,6
o4b:
        ld hl,en_ph
        or (hl)
        ld (hl),a
        ld a,00Bh
        ld (en_burst),a
        xor a
        ld (en_hid),a
o4c:
o4c1:
        ld hl,0FEC0h            ; -1.25
        ld a,(en_ph)
        and 4
        jr z,o4d
        ld hl,00140h
o4d:
        ld (en_vx),hl
        ld hl,(en_svx)
        ld de,40                ; + 0.15625
        add hl,de
        ld (en_svx),hl
        ld (en_vy),hl
        bit 7,h                 ; $1D800 to the letter: falling, the ground at x and y + its speeds' whole parts (x - 2 or + 1): where the last tick found none (+$42: en_ph bit 6) and its row, (y - 1) >> 3, is under the
        jr nz,o4n              ; last bounce's (+$40: en_anim; 0 after a hop) it bounces: -2.25 from the next tick's move on,
        ld e,h                  ; this one still falls (+$3C after $1D7CE's copy), sound $26. MAME j4h: 589, 595, 593; j4p: no
        ld d,0                  ; second bounce at x 575, past the gantry's end
        ld hl,(en_y)
        add hl,de
        push hl
        ld a,(en_vx+1)
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld hl,(en_x)
        add hl,de
        pop de
        call gnd_probe
        or a
        jr z,o4n
        ld hl,(en_y)
        dec hl
        ld a,l
        srl h
        rra
        srl h
        rra
        srl h
        rra
        ld c,a
        ld a,(en_anim)
        cp c
        jr nc,o4s
        ld a,c
        ld (en_anim),a
        ld hl,en_ph
        bit 6,(hl)
        set 6,(hl)
        jp nz,o8_my
        ld hl,0FDC0h
        ld (en_svx),hl
        ld a,026h
        call sfx
        jp o8_my
o4s:   ld hl,en_ph
        set 6,(hl)
        jp o8_my
o4n:   ld hl,en_ph
        res 6,(hl)
        jp o8_my
x4_e12:                         ; (nf4) the slab's end (msx/v9k/v9rul5.inc)

; --- (hw61r) the sniper's rifle in the air ($1BE20, task_18's first turn for a solid of type 5 while its flag bit 2 is set): in
; rounds 4 and 5, from msx/solids.asm x_sd_tick (FAR40's and FAR44's), every tick, after the objects' and before the solids' turns.
; It goes up at 2.5 px a tick, each tick's speed F6h/100h of the last one's, until its step is under a pixel; then down, 120h/100h,
; until a cell of the ground of any kind, a solid's box or a press's lies 8 px under its place (the probe $1C32: the stairs' cells
; too, which have no bit 7: so pg_cell, not gnd_probe). Twice more it goes up, at 1.5625 and at 1.25 ($1BEC6); at the third landing
; it lies there, its y a multiple of 8. Over a flat floor that takes 70 ticks, the drop's own the first: y 719, then 716, 714 ...
; 682 ... 745, 744 ... 732 ... 746 ... 739 ... 744. He may take it all the while (solid_pickup $1A450 asks nothing about it), but
; it has nobody near it (solid_near $1A1EC): its time and its ITEM label begin once it lies. It makes no sound.
; Its state is in bytes of the drop's own record that a pickup has no use for, 0 at the drop (x_drop10)
RFY_F:     equ SO_GH            ; bits 0-1 its landings (3: it lies), bit 6 it rises, bit 7 its way since the last one has begun
RFY_Y:     equ SO_MP            ; word: its y's fraction
RFY_V:     equ SO_HP            ; word: its speed, 8.8
        if (RFY_V-RFY_Y-2) | (SO_HID-RFY_V-2)
        error "msx/far10.asm: the rifle's fraction and speed are not the four bytes before SO_HID"
        endif
rfy_sp:    dw 00280h, 00190h, 00140h
x_rfly: ld a,(cr_jk+1)
rfy_n:  or a
        ret z
        dec a
        ld c,a
        call f10_ix
        ld a,(ix+SO_GW)
        inc a
        ret nz                  ; (the drops lie behind the map's own objects)
        call f10_st
        or a
        call nz,rfy_1           ; (0: taken, or gone)
        ld a,c
        jr rfy_n
rfy_1:  ld a,(ix+RFY_F)         ; IX -> a rifle, C its index (kept)
        ld b,a
        and 3
        cp 3
        ret z                   ; it lies
        ld hl,H_BLK+SDO_PT      ; its time as a pickup has not begun, whatever sd_pick saw in the last tick (in this one, if it is
        call f10_hlc            ; the last landing's, sd_pick comes after it: he is near from then on)
        call f10_hlc
        xor a
        ld (hl),a
        inc hl
        ld (hl),a
        bit 7,b
        jr nz,rfy_m
        ld hl,rfy_sp            ; a way up begins
        ld e,b
        ld d,a
        add hl,de
        add hl,de
        ld a,(hl)
        ld (ix+RFY_V),a
        inc hl
        ld a,(hl)
        ld (ix+RFY_V+1),a
        ld a,b
        or 0C0h
        ld (ix+RFY_F),a
rfy_m:  ld e,(ix+RFY_V)
        ld d,(ix+RFY_V+1)
        bit 6,(ix+RFY_F)
        jr z,rfy_d
        ld h,d                  ; up: its step, B and HL (16 bits of fraction), is the speed x 256 less the speed x 10
        ld l,e
        add hl,hl
        add hl,hl
        add hl,de
        add hl,hl
        ex de,hl
        ld b,h
        ld h,l
        ld l,0
        or a
        sbc hl,de
        jr nc,rfy_u
        dec b
rfy_u:  ld a,(ix+RFY_Y)
        sub l
        ld (ix+RFY_Y),a
        ld a,(ix+RFY_Y+1)
        sbc a,h
        ld (ix+RFY_Y+1),a
        ld a,(ix+SO_Y)
        sbc a,b
        ld (ix+SO_Y),a
        jr nc,rfy_v
        dec (ix+SO_Y+1)
        jr rfy_v
rfy_d:  ld b,d                  ; down: the speed x 256 and its eighth
        ld h,e
        xor a
        srl d
        rr e
        rra
        srl d
        rr e
        rra
        srl d
        rr e
        rra
        ld l,a
        ld a,h
        add a,e
        ld h,a
        ld a,b
        adc a,d
        ld b,a
        ld a,(ix+RFY_Y)
        add a,l
        ld (ix+RFY_Y),a
        ld a,(ix+RFY_Y+1)
        adc a,h
        ld (ix+RFY_Y+1),a
        ld a,(ix+SO_Y)
        adc a,b
        ld (ix+SO_Y),a
        jr nc,rfy_v
        inc (ix+SO_Y+1)
rfy_v:  ld (ix+RFY_V),h         ; the step's first 16 bits are the next speed
        ld (ix+RFY_V+1),b
        ld a,b
        or a
        jr nz,rfy_g
        res 6,(ix+RFY_F)        ; under a pixel: it rises no more (and may land in the same tick)
rfy_g:  bit 6,(ix+RFY_F)
        ret nz
        cp 48                   ; (after more than 400 px without a ground, which no sniper's place has: gone, as 256 px off the
        jr nc,rfy_x             ; view $1A33A)
        ld l,(ix+SO_X)
        ld h,(ix+SO_X+1)
        ld a,(ix+SO_Y)
        add a,8
        ld e,a
        ld a,(ix+SO_Y+1)
        adc a,0
        ld d,a
        call pg_cell
        or a
        ret z
        ld a,(ix+RFY_F)         ; it has landed
        and 3
        inc a
        ld (ix+RFY_F),a
        cp 3
        ret nz
        ld a,(ix+SO_Y)
        and 0F8h
        ld (ix+SO_Y),a
        ld (ix+SO_NEXT),0FEh    ; it lies: round 5 gives it the ITEM label of a weapon that lies in the open (msx/solids.asm smk_p)
        ret
rfy_x:  call f10_st
        ld (hl),0
        ld hl,H_BLK+SDO_SH
        call f10_hlc
        ld (hl),0
        ret
        endif
