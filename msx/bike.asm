; msx/bike.asm (included by msx/ram2.asm, run from RAM3_AT): stage 1's motorcycle (type $05, obj_05
; $85C6) and the explosions its death leaves (type $0E, obj_0e $546C). docs/ARCADE_ANALYSIS.md,
; "Past the crates"; the sizes are the user's decisions (docs/PORT_PLAN.md, M4): the bike drawn at 80 %,
; the explosions at 2/3 and one at a time.
;
; The bike runs its script ($8B50): action 5, then action 6, each until an action ends it.
; - 5 ($8A20): 8 px a tick towards RoboCop on its back wheel (pictures 3-4); on the street, within 72 px
;   of him ahead (or off the street), it jumps once: 9 px a tick up, the gunmen's gravity (en_fall,
;   obj_after's: 1 px a tick more, 7 at most, down to the street). Landed at the view's edge (48 px
;   from the left, 208 from the right in its direction), it turns: action 2.
; - 2 ($8706): facing the camera (picture 5), still 8 px a tick; after 4 ticks the script goes on.
; - 6 ($8988): 6 px a tick towards him (pictures 1-2), to the end of the screen (a jump only on a
;   moving platform, none in stage 1).
; Its wheels turn every 3 ticks ($8948: pictures 1 <-> 2, 3 <-> 4). Its touch knocks RoboCop back
; ($596E: 32, his state 4: msx/knock.asm). Not ported yet: the 4 ticks blocked by a wall that restart
; the script (no wall where it rides) and its sounds ($16, $40).

x_bk_ai:                        ; the bike's tick (en_ai, type $05): drawn into the play field by the VDP
        ld a,1                  ; (msx/bikevdp.asm), never as sprites
        ld (en_hid),a
        ld a,(en_dead)
        or a
        ret nz
        ld a,(en_ticks)         ; the script's next step when its ticks run out: (5, 255), (6, 255)
        or a
        jr nz,bk1
        ld a,(en_scr)
        cp 2
        ld a,5
        jr c,bk0
        ld a,6
bk0:
        ld (en_act),a
        ld a,255
        ld (en_ticks),a
        xor a
        ld (en_ph),a
        ld (en_anim),a
        ld hl,en_scr
        inc (hl)
        inc (hl)
        jr bk2
bk1:
        inc a                   ; 255: until an action ends it
        jr z,bk2
        ld hl,en_ticks
        dec (hl)
bk2:
        ld a,(en_act)
        cp 2
        jp z,bk_a2
        cp 6
        jp z,bk_a6
bk_a5:                          ; action 5: on its back wheel towards him, the jump, the turn
        ld a,(en_ph)
        or a
        jr nz,b5a
        inc a
        ld (en_ph),a
        xor a
        ld (en_burst),a         ; (+$3E: not jumped yet)
        ld hl,0800h
        call bk_toward
        ld a,3
        ld (en_frame),a
b5a:
        ld a,(en_air)           ; in the air: en_move flies it
        or a
        jr nz,bk_land
        call bk_edge
        jr nz,b5b
        ld a,2                  ; at the view's edge: the turn
        ld (en_act),a
        xor a
        ld (en_ph),a
        ret
b5b:
        ld a,(en_burst)
        or a
        jr nz,bk_anim
        ld hl,(en_x)            ; the ground under it ($1C32): off the street, it jumps
        ld de,(en_y)
        inc de
        call gnd_probe
        cp 3
        jr nz,b5_jump
        ld hl,(en_x)            ; on the street: within 72 px of him ahead
        ld de,(rx)
        ld a,(en_face)
        or a
        jr z,b5r
        ex de,hl                ; going left: no jump while x >= his x + 72
        ld bc,72
        add hl,bc
        ex de,hl
        or a
        sbc hl,de
        jr nc,bk_anim
        jr b5_jump
b5r:                            ; going right: no jump while x < his x - 72
        ex de,hl
        ld bc,-72
        add hl,bc
        ex de,hl
        or a
        sbc hl,de
        jr c,bk_anim
b5_jump:
        ld a,016h               ; (its jump: sound $16)
        call sfx
        ld a,1
        ld (en_air),a
        ld (en_burst),a
        ld hl,-0900h
        ld (en_vy),hl
        xor a
        ld (en_yf),a
bk_anim:                        ; $8948: its wheels, every 3 ticks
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

bk_land:                        ; (K3o) in the air: its landing tick's wall probe, FAR7's (msx/bike2.asm x_bk_land)
        ld hl,bk_land7
        jp f7_call

bk_a2:                          ; action 2: the turn, facing the camera; 4 ticks, then the script
        ld a,(en_ph)
        or a
        jr nz,b2a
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
        jr z,b2s
        ld hl,-0800h
b2s:
        ld (en_vx),hl
b2a:
        ld hl,en_nshot
        ld a,(hl)
        cp 4
        jr nc,b2end
        inc (hl)
        ret
b2end:
        xor a
        ld (en_ticks),a
        ret

bk_a6:                          ; action 6: 6 px a tick towards him, to the screen's end
        ld a,(en_ph)
        or a
        jr nz,bk_anim
        inc a
        ld (en_ph),a
        ld (en_frame),a
        ld hl,0600h
        call bk_toward
        jr bk_anim

bk_toward:                      ; HL = a speed (8.8): x speed towards him, its facing (1: left)
        push hl
        ld hl,(rx)
        ld de,(en_x)
        or a
        sbc hl,de
        pop hl
        ld a,0
        jr nc,bt1
        ex de,hl                ; he is left of it
        ld hl,0
        or a
        sbc hl,de
        inc a
bt1:
        ld (en_vx),hl
        ld (en_face),a
        ret

bk_edge:                        ; Z: at the view's edge in its way (left: x <= the camera + 48; right:
        ld hl,(cam_x)           ; x > the camera + 208; the camera, the view's left edge, is cam_x + 256)
        ld de,(en_x)
        ld a,(en_face)
        or a
        jr z,be_r
        ld bc,256+48
        add hl,bc
        or a
        sbc hl,de
        jr c,be_no
        xor a
        ret
be_r:
        ld bc,256+208
        add hl,bc
        or a
        sbc hl,de
        jr nc,be_no
        xor a
        ret
be_no:
        or 1
        ret

; Its death ($4FB8 + 4 x type: three explosions, kind 2, at +16, -8; -16, -12; +8, -4 from it, the
; arcade's 2 and 9 ticks apart): here one at a time, the slot itself becoming each (the user's choice).
x_bk_death:                     ; (en_death, type $05: killed this tick)
        ld hl,(en_x)            ; the explosions' base
        ld (en_svx),hl
        ld hl,(en_y)
        ld (en_fire),hl         ; (en_fire, en_burst)
        ld a,00Eh
        ld (en_type),a
        xor a
        ld (en_dead),a
        ld (en_act),a
        ld (en_flash),a
        ld (en_air),a
        ld (en_face),a
        ld h,a
        ld l,a
        ld (en_vx),hl
        ld (en_vy),hl
        ld (en_bounce),hl
ex_first:                       ; an explosion's first picture, for a tick (explosion_spawn: sound $25)
        ld a,025h
        call sfx
        ld a,1
        ld (en_frame),a
        ld (en_anim),a
        if V9K                  ; (jy5) only the first one starts here (the next: msx/bike2.asm x_ex7): its place, the base
        ld hl,(en_fire)         ; less 16 (below); on map 4 it is the table's (msx/ram2.asm x_exs4, at the arcade's
        ld de,-16               ; place, 8 lower) and the slot itself is drawn no more (en_hid, the motorcycle's own, as
        add hl,de               ; its tick left it: 1)
        ld (en_y),hl
        ld hl,(en_svx)
        ld e,16
        ld d,0
        add hl,de
        ld (en_x),hl
        xor a
        ld (en_xf),a
        ld (en_yf),a
        ld a,(st_map)
        cp 4
        ret nz
        ld de,(en_y)
        ex de,hl
        ld bc,8
        add hl,bc
        ex de,hl
        jp ex_spawn
        else
        ld a,(en_act)           ; its place: the base and its offsets
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,ex_at
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push hl
        ld hl,(en_svx)
        add hl,de
        ld (en_x),hl
        pop hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld hl,(en_fire)
        add hl,de
        ld (en_y),hl
        xor a
        ld (en_xf),a
        ld (en_yf),a
        ret
ex_at:                          ; (the arcade's places less 8: the 2/3 explosion's middle 16 above its
        dw 16, -16              ; position, the arcade's 24: their middles stay the arcade's)
        dw -16, -20
        dw 8, -12
        dw 0, 0                 ; (a crate's: msx/weapons.asm x_ex_spawn)
        endif

x_ex_ai:                        ; an explosion's tick (obj_0e $546C: its pictures 2-6 two ticks each,
        if V9K                  ; durations at $54B2; the first only on its first tick)
        ld hl,ex_ai7            ; (K3o) the V9990's: FAR7's msx/bike2.asm x_ex7, the bike's three at the arcade's ticks
        jp f7_call
        else
        ld hl,en_anim
        dec (hl)
        ret nz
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
        jr nc,ex_end
        dec a                   ; the second: the wheels fly ($885A, at the arcade's own tick: the death
        call z,wh_spawn         ; script's third step)
        jp ex_first
        endif
ex_end:
        xor a
        ld (en_on),a
        ret

; The wheels ($885A: two type $06 from x - 16, y - 16, 8 px a tick left and right, 12 up; obj_06 $8BAA:
; frame 1 <-> 2 every 5 ticks, the two in step; draw_06 $8BE8, table $39182): one object in sprite
; slot 1 (when free), midway between them, its picture by its tick of flight (tools/msxenemies.py:
; WHEEL_T pictures a frame, frame = 1 + (its frame - 1) x WHEEL_T + its tick); gone when above the view.
wh_spawn:
        ld ix,sl_blk+SL_LEN
        ld a,(ix+0)
        or a
        ret nz
        push ix
        pop hl
        ld b,SL_LEN
whs1:
        ld (hl),0
        inc hl
        djnz whs1
        ld (ix+0),1
        ld (ix+en_type-en_on),006h
        ld de,(en_svx)          ; x - 16, and the middle's place from it (WHEEL_DX)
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

f7_call:                        ; (K3o) HL = an entry of FAR7: run with FAR7 at A000h, then the bank that was there back
        ld a,(sh_a)             ; (map 1's enemy ticks: FAR's)
        push af
        ld a,FAR7_BANK
        call mapa
        call jp_hl
        pop af
        jp mapa

x_bk_loss:                      ; A = his loss by its touch ($599C by type): the bike 6, the thugs 3; the
        ld a,(en_type)          ; bike's also knocks him back 32 px away from it ($596E: msx/knock.asm)
        cp 005h
        ld a,3*DAMAGE_X
        ret nz
        ld hl,(en_x)
        ld (r_kfrom),hl
        ld a,32
        ld (r_knock),a
        ld a,6*DAMAGE_X
        ret

; The street has one enemy slot here (the cap): the arcade's bike comes at once, among the thugs; it
; waits only for the thug in the slot. The thugs still waiting go (late, they would expire before their
; turn; a full queue drops its head, which the bike would be): the queue holds it alone, the thugs that
; come later wait behind it.
x_sq_head:                      ; (the spawner, the bike's record taken; HL -> the street's queue: count,
        ld (hl),1               ; head, records)
        inc hl
        ld a,(hl)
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
        jp spawner
