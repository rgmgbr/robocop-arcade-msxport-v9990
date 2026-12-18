; msx/bike2.asm (included by msx/far7.asm, run from FAR7_BANK at A000h; F5's b5b): the motorcycle (type $05) in
; maps 2-7 (MAP2_TRUTH.md 4.7, T5-01 to T5-07; REA obj_05 $85C6, its actions at $8B38: 2 $8706, 3 $86DE,
; 5 $8A20, 6 $8988; its script $8B50: (5, FF), (6, FF)). Map 1's x_bk_ai (msx/bike.asm, RAM3) with map 2's rules;
; the turn (action 2), the wheels, its speeds towards RoboCop and the view's edge are map 1's (msx/bike.asm bk_a2,
; bk_anim, bk_toward, bk_edge, copied here as b2_*: RAM3's labels are not the far banks'):
; - action 5 ($8A20): on the ground, not jumped yet, the cell 72 px ahead at its own y with $81 in its low byte
;   (a crate's, a drum's or the bar's box, a step of the street: msx/obj01.asm gnd_probe 3) makes it jump
;   ($8AC6, T5-01, T5-04), before the rule of RoboCop within 72 px ahead; a wall met by its move four ticks in a
;   row (+$2D: msx/obj01.asm o1_wall, 42 px ahead, the type's probe at $7A84) is action 3 ($8B12-$8B2E);
; - action 3 ($86DE): the script from its first step (the tick after: action 5 again, not jumped);
; - action 6 ($8988): on the ground, the cell 72 px ahead at its y exactly $181 (a crate's or a drum's box: a
;   solid of kind 0) makes it jump, each time ($89D2-$89F6); the tick of a jump turns no wheel ($8A18).
; Every tick the move's wall flags are read and cleared (en_land bits 1-2: obj_after's start, $76AE).

x_bk2:                          ; (msx/isr.asm bk_ai_x, type $05 in maps 2-7) its tick
        call bk2_tick
        ld hl,en_land
        ld a,(hl)
        and 0F9h
        ld (hl),a
        ret

bk2_tick:
        ld a,1                  ; (drawn into the play field by the VDP: msx/bikevdp.asm)
        ld (en_hid),a
        ld a,(en_dead)
        or a
        ret nz
        ld a,(en_ticks)         ; the script's next step when its ticks run out: (5, 255), (6, 255)
        or a
        jr nz,bk21
        ld a,(en_scr)
        cp 2
        ld a,5
        jr c,bk20
        ld a,6
bk20:
        ld (en_act),a
        ld a,255
        ld (en_ticks),a
        xor a
        ld (en_ph),a
        ld (en_anim),a
        ld hl,en_scr
        inc (hl)
        inc (hl)
        jr bk22
bk21:
        inc a                   ; (255: until an action ends it)
        jr z,bk22
        ld hl,en_ticks
        dec (hl)
bk22:
        ld a,(en_act)
        cp 2
        jp z,b2_a2
        cp 3
        jp z,bk2_a3
        cp 6
        jp z,bk2_a6
bk2_a5:                         ; action 5: on its back wheel towards him, the jumps, the turn, the walls
        ld a,(en_ph)
        or a
        jr nz,b25a
        inc a
        ld (en_ph),a
        xor a
        ld (en_burst),a         ; (+$3E: not jumped yet)
        ld (en_nshot),a         ; (+$3F: the ticks blocked)
        ld hl,0800h
        call b2_toward
        ld a,3
        ld (en_frame),a
b25a:
        ld a,(en_air)           ; (in the air: en_move flies it)
        or a
        ret nz
        call b2_edge
        jr nz,b25b
        ld a,2                  ; at the view's edge: the turn
        ld (en_act),a
        xor a
        ld (en_ph),a
        ret
b25b:
        ld a,(en_burst)
        or a
        jr nz,b25_anim
        call bk2_ahead          ; ($8AA6-$8ACA) the cell 72 px ahead: $81 in its low byte
        cp 3
        jr z,b25_jump
        ld hl,(en_x)            ; ($8ACC) within 72 px of him ahead (or passed)
        ld de,(rx)
        ld a,(en_face)
        or a
        jr z,b25r
        ex de,hl                ; going left: no jump while x >= his x + 72
        ld bc,72
        add hl,bc
        ex de,hl
        or a
        sbc hl,de
        jr nc,b25_anim
        jr b25_jump
b25r:                           ; going right: no jump while x < his x - 72
        ex de,hl
        ld bc,-72
        add hl,bc
        ex de,hl
        or a
        sbc hl,de
        jr c,b25_anim
b25_jump:
        call bk2_jump
b25_anim:
        call b2_anim
        ld hl,en_nshot          ; ($8B12) a wall in its last move: four ticks in a row, action 3
        ld a,(en_land)
        and 2
        jr z,b25_free
        inc (hl)
        ld a,(hl)
        cp 4
        ret c
        ld a,3
        ld (en_act),a
        xor a
        ld (en_ph),a
b25_free:
        ld (hl),0
        ret

bk2_a3:                         ; action 3 ($86DE): the script from its first step, its ticks run out
        xor a
        ld (en_ticks),a
        ld (en_anim),a
        ld (en_scr),a
        ret

bk2_a6:                         ; action 6: 6 px a tick towards him, a crate or a drum 72 px ahead jumped
        ld a,(en_ph)
        or a
        jr nz,b26a
        inc a
        ld (en_ph),a
        ld (en_frame),a
        ld hl,0600h
        call b2_toward
b26a:
        ld a,(en_air)
        or a
        jp nz,b2_anim
        call bk2_ahead
        cp 3
        jp nz,b2_anim
        call sd_in              ; (exactly $181: a solid's ground box there, Z, A the solid; of kind 0)
        jp nz,b2_anim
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
        jp nz,b2_anim
bk2_jump:                       ; the jump: 9 px a tick up, sound $16
        ld a,016h
        call sfx
        ld a,1
        ld (en_air),a
        ld (en_burst),a
        ld hl,-0900h
        ld (en_vy),hl
        xor a
        ld (en_yf),a
        ret

bk2_ahead:                      ; A = the ground (gnd_probe) at the point 72 px ahead of it on its way, at its own
        ld hl,(en_x)            ; y; HL = that x, DE = its y
        ld de,72
        ld a,(en_face)
        or a
        jr z,bka1
        ld de,-72
bka1:
        add hl,de
        ld de,(en_y)
        push hl
        call gnd_probe          ; (BC, DE kept)
        pop hl
        ret

; --- map 1's, from msx/bike.asm (RAM3)
b2_anim:                        ; $8948: its wheels, every 3 ticks
        ld hl,en_fire
        inc (hl)
        ld a,(hl)
        cp 3
        ret c
        ld (hl),0
        ld a,(en_frame)
        dec a
        xor 1
        inc a
        ld (en_frame),a
        ret

b2_a2:                          ; action 2: the turn, facing the camera; 4 ticks, then the script
        ld a,(en_ph)
        or a
        jr nz,b2a_
        ld a,040h               ; (the turn: sound $40)
        call sfx
        ld a,1
        ld (en_ph),a
        xor a
        ld (en_nshot),a         ; (+$3C)
        ld a,5
        ld (en_frame),a
        ld hl,0800h             ; 8 px a tick, its way kept
        ld a,(en_vx+1)
        bit 7,a
        jr z,b2s_
        ld hl,-0800h
b2s_:
        ld (en_vx),hl
b2a_:
        ld hl,en_nshot
        ld a,(hl)
        cp 4
        jr nc,b2end_
        inc (hl)
        ret
b2end_:
        xor a
        ld (en_ticks),a
        ret

b2_toward:                      ; HL = a speed (8.8): x speed towards him, its facing (1: left)
        push hl
        ld hl,(rx)
        ld de,(en_x)
        or a
        sbc hl,de
        pop hl
        ld a,0
        jr nc,bt1_
        ex de,hl                ; he is left of it
        ld hl,0
        or a
        sbc hl,de
        inc a
bt1_:
        ld (en_vx),hl
        ld (en_face),a
        ret

b2_edge:                        ; Z: at the view's edge in its way (left: x <= the camera + 48; right:
        ld hl,(cam_x)           ; x > the camera + 208; the camera, the view's left edge, is cam_x + 256)
        ld de,(en_x)
        ld a,(en_face)
        or a
        jr z,be_r_
        ld bc,256+48
        add hl,bc
        or a
        sbc hl,de
        jr c,be_no_
        xor a
        ret
be_r_:
        ld bc,256+208
        add hl,bc
        or a
        sbc hl,de
        jr nc,be_no_
        xor a
        ret
be_no_:
        or 1
        ret

; --- (K3o) map 1's motorcycle in the air (msx/bike.asm bk_land, through f7_call: FAR7 at A000h): obj_after's wall
; probe ($76AE; $7A5C's first word: 42 px ahead, a line over its new y) runs in its landing tick too, the move taking
; it below the street's top before the landing probes put it back on it: there the probe meets the street, solid, and
; x is kept (MAME, K3l's course: 277 x 663 y 476, 278 x 663 y 479; the port moved on 8 px, its second touch 2 ticks
; late). Falling only (rising, the arcade moves x whatever it meets); not dying (x_bk_ai returns first). Map 1 has no
; walls in en_move (o1_wall): the probe is made here, before en_move, and a solid point takes its step back from x,
; which en_move adds again (action 5's 8 px a tick: no fraction). en_land is not set: action 5's +$2D count, 4 ticks
; blocked, is not ported (msx/bike.asm).
x_bk_land:
        ld a,(en_vy+1)
        rla
        ret c
        ld a,(en_vx+1)          ; its step
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld hl,(en_x)
        add hl,de               ; the new x
        push de
        ld bc,42
        bit 7,d
        jr z,xbl1
        ld bc,-42
xbl1:
        add hl,bc
        call o1_ny              ; DE = the new y - 1 (HL kept)
        call gnd_probe          ; A = 0: nothing there (BC, DE kept)
        pop de
        or a
        ret z
        ld hl,(en_x)            ; solid: x less its step (carry clear)
        sbc hl,de
        ld (en_x),hl
        ret

        if V9K
; --- (K3o) the explosions' tick on the V9990 (msx/bike.asm x_ex_ai through f7_call): the motorcycle's three as the
; arcade's death script ($4FB8 + 4 x 5: kind 2, at +16, -8; -16, -12; +8, -4, 2 and 9 ticks apart; MAME 265, 267,
; 276, each 11 ticks), not one at a time (release 1.0.0's choice for the MSX2, docs/PORT_PLAN.md M4): the second in a
; free crowd slot of map 1 at the first's third tick, this slot going on as the third at the first's end, the wheels
; with it (MAME 276). No free crowd slot: one at a time, as before. A crate's (en_act 3) ends after its own pictures.
x_ex7:
        ld a,(st_map)
        cp 4
        jr z,x7_m4
        ld hl,en_anim
        dec (hl)
        jp nz,x7_two
        ld (hl),2
        ld hl,en_frame
        inc (hl)
        ld a,(hl)
        cp 7
        ret c
        ld hl,en_act            ; the next of the three, or the slot is free
        inc (hl)
        ld a,(hl)
        cp 3
        jr nc,x7_end
        ld b,a
        ld a,(en_dstep)         ; (1: the second is out in its own slot, this one goes on as the third)
        add a,b
        ld (hl),a
        dec b                   ; the first's end: the wheels fly ($885A, the death script's third step)
        call z,x7_wheels
        ld a,025h               ; an explosion's first picture, for a tick (explosion_spawn: sound $25)
        call sfx
        ld a,1
        ld (en_frame),a
        ld (en_anim),a
        ld a,(en_act)           ; its place: the base and its offsets (msx/bike.asm ex_at's)
        call x7_at
        ld hl,(en_svx)
        add hl,de
        ld (en_x),hl
        ld hl,(en_fire)
        add hl,bc
        ld (en_y),hl
        xor a
        ld (en_xf),a
        ld (en_yf),a
        ret
x7_end:
        xor a
        ld (en_on),a
        ret
x7_at:                          ; A = the explosion (0-2): DE, BC its x, y from the base (HL spent)
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,x7_tab
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld c,(hl)
        inc hl
        ld b,(hl)
        ret
x7_tab:                         ; (the arcade's places less 8, as ex_at's: msx/v9k/v9r.asm draws them 8 lower)
        dw 16, -16
        dw -16, -20
        dw 8, -12
x7_m4:                          ; (jy5) map 4: every explosion is in EX4 (msx/ram2.asm x_exs4). The slot only counts the
        ld a,1                  ; death script ($5088: F2,1 F2,8 F2,0): D (msx/bike.asm ex_first), D + 2, D + 11 (MAME j4n:
        ld (en_hid),a           ; 1310, 1312, 1321), not drawn; with the third it becomes the wheels itself (the arcade's
        ld hl,en_anim           ; two $06: their first place x - 16, y - 16, MAME (1759, 549) at 1321), so that no enemy up
        inc (hl)                ; high keeps them away from slot 1
        ld a,(hl)
        cp 3
        ld hl,-16
        ld de,-12
        jr z,x7_ask
        cp 12
        ret nz
        ld hl,8
        ld de,-4
        call x7_ask
        ld a,006h
        ld (en_type),a
        ld hl,(en_svx)
        ld de,WHEEL_DX-16
        add hl,de
        ld (en_x),hl
        ld hl,(en_fire)
        ld de,-16
        add hl,de
        ld (en_y),hl
        xor a
        ld (en_hid),a
        ld (en_ticks),a
        ld (en_act),a
        inc a
        ld (en_frame),a
        ld (en_anim),a
        ret
x7_ask:                         ; HL, DE = an explosion's offsets from the base (en_svx, en_fire): asked, sound $25
        push hl
        ld hl,(en_fire)
        add hl,de
        ex de,hl
        pop hl
        ld bc,(en_svx)
        add hl,bc
        call ex_spawn
        ld a,025h
        jp sfx
x7_two:                         ; the first's third tick (MAME 267): the second, its own object
        ld a,(en_act)
        or a
        ret nz
        ld a,(en_frame)
        cp 2
        ret nz
        ld a,(en_dstep)
        or a
        ret nz
        ld a,(st_map)
        dec a
        ret nz
        ld ix,XS_B1
        ld bc,XS_N1*256+XS_S
x7t1:
        ld a,(ix+0)
        or a
        jr z,x7t2
        call xs_adv             ; (K3r) the next crowd slot's block (map 1's second run: msx/enemies.asm)
        inc c
        djnz x7t1
        ret
x7t2:
        ld a,(cur_slot)         ; its turn this tick: over (its next tick shows picture 2) or to come (picture 1 kept)
        cp c
        ret z
        ld a,1
        jr nc,x7t3
        inc a
x7t3:
        push ix
        pop hl
        ld b,SL_LEN
x7t4:
        ld (hl),0
        inc hl
        djnz x7t4
        ld (ix+en_anim-en_on),a
        ld (ix+0),1
        ld (ix+en_type-en_on),00Eh
        ld (ix+en_frame-en_on),1
        ld (ix+en_act-en_on),3  ; (alone: it ends after its own pictures)
        ld a,1
        call x7_at
        ld hl,(en_svx)
        add hl,de
        ld (ix+en_x-en_on),l
        ld (ix+en_x+1-en_on),h
        ld hl,(en_fire)
        add hl,bc
        ld (ix+en_y-en_on),l
        ld (ix+en_y+1-en_on),h
        ld a,1
        ld (en_dstep),a
        ld a,025h
        jp sfx
x7_wheels:                      ; (msx/bike.asm wh_spawn's) the wheels in sprite slot 1 when it is free
        ld ix,sl_blk+SL_LEN
        ld a,(ix+0)
        or a
        ret nz
        push ix
        pop hl
        ld b,SL_LEN
x7w1:
        ld (hl),0
        inc hl
        djnz x7w1
        ld (ix+0),1
        ld (ix+en_type-en_on),006h
        ld de,(en_svx)
        ld hl,WHEEL_DX-16
        add hl,de
        ld (ix+en_x-en_on),l
        ld (ix+en_x+1-en_on),h
        ld de,(en_fire)
        ld hl,-16
        add hl,de
        ld (ix+en_y-en_on),l
        ld (ix+en_y+1-en_on),h
        ld (ix+en_frame-en_on),1
        ld (ix+en_anim-en_on),1
        ret
        endif

