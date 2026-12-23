; msx/ed25.asm (included by msx/far22.asm, run from FAR22_BANK at A000h; F12b0): map 7's ED-209 with a missile pod
; ($25, obj_25 $BA9C) and its homing missile ($26, obj_26 $C24C): their logic, a tick at a time, on ED-209's engine's
; object (msx/ed209.asm EDO, the tile cache's RAM: free while the camera stays at 515) and the enemies' bullets
; (msx/bullets.asm eb_fire: the shells, type 5, and the lob, type 7). tools/ed25sim.py is the same logic in Python,
; exact tick for tick against MAME's run4 and run6 (docs/dossiers/F12_map7.md 6); its docstring names the routines.
;
; Not here yet (F12b1 put the boss point and the spawn in, x_e25_vt): its picture (ED-209's cells from the blob ED7, tools/msxed25.py,
; the left facing mirrored while loading), his shots' hits and its touch (ED-209's ed_hits, at 80 %), the ENEMY bar
; (hud_enemy_init) and its voices, the missiles' sprites (tools/msxmiss26.py) and their touch and hits on him, the
; lob's speed 24 (eb_fire's speed is the shells' 22) and the crouch's aim (y - 48 while $FFB249 = 4).
;
; ED-209's object: the same places as msx/ed209.asm's ex_* (keep them in step: ED's code draws, loads and hits it)
E5O:       equ tc_slot
e5_x:      equ E5O             ; word: world x (its feet)
e5_y:      equ E5O+2           ; word: world y
e5_f:      equ E5O+4           ; its body's frame 1-8 (+$12)
e5_face:   equ E5O+5           ; 1: it faces left (+$14)
e5_act:    equ E5O+6           ; its action 0-2 (+$18)
e5_tk:     equ E5O+7           ; word: +$1A
e5_str:    equ E5O+9           ; the ticks to its next stride (+$1C)
e5_x0:     equ E5O+10          ; word: where its walk began (+$3A)
e5_gc:     equ E5O+12          ; its gun's counter (+$46)
e5_gf:     equ E5O+13          ; its gun's frame 1-3 (+$38)
e5_dir:    equ E5O+14          ; its shells' direction (+$45)
e5_hp:     equ E5O+15          ; its energy (+$17; 0: its death script)
e5_vx:     equ E5O+18          ; this tick's stride (-16, 0, +16; +$A's whole pixels)
; its own (past ED's EDO_LEN, 58)
e5_stop:   equ E5O+58          ; the stomp's stop (+$41: 24 ticks)
e5_tube:   equ E5O+59          ; the last tube (+$40, 1-3)
e5_lob:    equ E5O+60          ; the lob's pose (+$44: 24 ticks; its picture, F12b)
e5_var:    equ E5O+61          ; its variant (+$01; 2: missiles near too, aimed at the launch's spot)
e5_die:    equ E5O+62          ; 0 alive; else its death script's next pair + 1 (FFh: gone)
e5_dw:     equ E5O+63          ; the pair's ticks left
M26:       equ E5O+64          ; the missiles: M26_N slots of M26_LEN
M26_N:     equ 3               ; (MAME: 2 at most at once in run4 and run6; F12c3: 3 again, the product's bytes, once
                               ; $27's state left the third slot's room, msx/kid27.asm KID)
M26_LEN:   equ 20
                               ; +0: 0 free, 1 its first tick to come, 2 flying
M26_XF:    equ 1               ; x: fraction, then the word (16.8: proj_dirs' units x 24 have no low byte)
M26_X:     equ 2
M26_YF:    equ 4
M26_Y:     equ 5
M26_VX:    equ 7               ; word: 8.8
M26_VY:    equ 9
M26_DIR:   equ 11              ; 0-15 (+$3E)
M26_CNT:   equ 12              ; ticks to its next turn (+$1A)
M26_AGE:   equ 13              ; word: its ticks (+$24; 256: gone)
M26_FL:    equ 15              ; the launch flash's ticks (0-8: a frame every 2)
M26_LX:    equ 16              ; word: the launch spot (+$3A, +$3C)
M26_LY:    equ 18
M26_FLOOR: equ 480             ; (I) the fight's floor: below it the ground (ground_probe)
E5_END:    equ M26+M26_N*M26_LEN
        if E5_END > tc_slot+256
        error "msx/ed25.asm: its state past the tile cache's first 256 bytes"
        endif

; --- (F12b1) the boss point (t02_map7 $98B8; docs/dossiers/F12_map7.md 2, 5), map 7's boss bank's tick (st_bbank FAR22):
; the camera at y 256 and x >= 256 (the arcade's $100 and $200) is T, once no crates' explosion is under way (msx/boss6.asm
; x_b6_vt's rule): every lock (cam_blk |= 0Fh, the arcade's $FFB540 |= $0F, kept every tick: the camera stays still in
; the fight, MAME's at 515) and the tune's fade (task_01, $FFB3D1); T + 63 the boss tune ($38: the MSX's 2). MAME run4:
; camera 511 at frame 1472, 513 and the locks at 1474, 515 and $25's first tick at 1476, then 515 held.
; $25 comes from the kidnapper $27's action 2 ($C514, its first tick), $27's action 1 ($C4F8) having waited for
; |camera x - 736| < 224 (the arcade's camera past 512: the port's cam_x past 256). $27 and $28 are F12c's: until then
; the same two ticks are kept here (e5_on 1 armed, 2 spawned): spawn_25 at the tick after the camera passed 256, its
; first tick at once (MAME 1476: frame 1, action 0, energy 60).
        if M7_ON                ; (the product, M7_ON 0, keeps F12b0's bytes)
E5Q_T:     equ ED_PH+3         ; word: the ticks since T (as msx/boss5.asm B5Q_T, msx/boss6_eq.inc B6Q_T)
e5_on:     equ ED_PH+5         ; 1 byte: 0 none, 1 $27's action 2 due (armed), 2 $25 spawned
x_e25_vt:
        ld a,(ED_PH)
        or a
        jr nz,e5v_on
        ld hl,(cam_y)           ; (phase 0) the boss point
        ld de,256
        or a
        sbc hl,de
        ret nz
        ld hl,(cam_x)
        ld de,256
        or a
        sbc hl,de
        ret c
        if V9K                  ; (ot2) the arcade waits for nobody: a crates' explosion (msx/boom.asm, stepped in phase 0 alone) ends here
        xor a
        ld (ED_PH+2),a
        else
        ld a,(ED_PH+2)          ; (bm_on: a crates' explosion under way keeps its bytes)
        or a
        ret nz
        endif
        inc a
        ld (ED_PH),a
        call k7_init            ; (F12c2) $27 and $28 (msx/kid27.asm)
        ld a,MQ_FADE
        ld (mus_q),a
        ld hl,0
        ld (E5Q_T),hl
        xor a
        ld (e5_on),a
        jr e5v_27               ; ($27's wait is tested in T's tick too: MAME 1474, the locks and its action 2 at once)
e5v_on:                         ; (the locks from T + 1: MAME's camera made one more move after T's, 513 to 515; the port's
        call k7_lk              ; camera moves before this tick's lock, so T + 1's move is the arcade's last: cam_x 259;
                                ; F12c2: the locks given back once $25 and its missiles are gone, msx/kid27.asm)
        ld a,(ED_PH)
        cp 2
        jr nc,e5v_27
        ld hl,(E5Q_T)
        inc hl
        ld (E5Q_T),hl
        ld de,63
        or a
        sbc hl,de
        jr c,e5v_27
        ld a,2                  ; T + 63: the boss tune
        ld (ED_PH),a
        ld (mus_q),a
e5v_27:
        ld a,(e5_on)            ; (F12c2) $27's and $28's tick (msx/kid27.asm k7_tick): his action 1's wait arms e5_on 1
        push af                 ; there (the camera past 256, the arcade's 512), and $25 comes at the next tick, his
        call k7_tick            ; action 2's first, as F12b1's stand-in had it
        if V9K == 0
        call k7_slot            ; (F12c4) his slot for the VDP mover (msx/kid27.asm)
        call k8_draw            ; (F12c9) $28's sprites, in front of him (msx/kid27.asm)
        endif
        pop af
        cp 4                    ; (F12c8) 4: retired (msx/ed25pic.asm e7_free): his object's bytes are the tile cache's again
        jr nc,e5v_end
        cp 2
        jp nc,e5_fight          ; (F12b4) spawned: its tick and the missiles', its hits, then its picture's (e5_fight)
e5v_n2:
        or a
        jr nz,e5v_sp
        ret
e5v_sp:                         ; $27's action 2's first tick: spawn_25, energy 60 (class 2, Normal), its first tick
        ld a,2
        ld (e5_on),a
        if V9K == 0
        call e7_hold            ; (F12b2) its homes in page 2 held before its bytes are set (tc_slot's entries)
        endif
        ld a,60
        call x_e25_init
        jp e5_go                ; (F12b4) the ENEMY bar, then its first tick (e5_fight)
e5v_end:                        ; (F12c15) $27 gone (msx/kid27.asm k7_a9): map 7's end states 1 and 2 by msx/far2.asm x_ed_clr's
        ld a,(k7_end)           ; events 0-2 (his holster at 4, $4A at 84, $4C at 132 VBLs), as maps 1-6's clear; FAR2's
        or a                    ; return maps FAR at A000h, so the call is this tick's last (as msx/boss5.asm's)
        ret z
        ld a,(clr_ev)
        cp 3
        ret nc
        jp clear_far2
e5v_lk:
        ld a,0Fh                ; every lock
        ld hl,cam_blk
        or (hl)
        ld (hl),a
        ret
        endif

; --- its spawn (spawn_25 $C75E, from $27's action 2): v1 at (832, 479), energy A (60; 30 on Easy), facing left
x_e25_init:
        ld (e5_hp),a
        ld hl,832
        ld (e5_x),hl
        ld hl,479
        ld (e5_y),hl
        ld hl,E5O+4             ; frame .. its own bytes: 0 (the action 0's first tick sets them)
        ld b,15-4
        xor a
e5i1:
        ld (hl),a
        inc hl
        djnz e5i1
        ld hl,e5_stop
        ld b,E5_END-e5_stop
e5i2:
        ld (hl),a
        inc hl
        djnz e5i2
        ld (e5_vx),a
        inc a
        ld (e5_var),a
        ret

; --- the tick (bb_call: msx/far22.asm j_vb_tick)
x_e25_tick:
        ld a,(e5_die)
        or a
        jr nz,e5_death
        ld a,(e5_hp)            ; (ED's ed_hits: at 0 the kill; obj_damage_d7 clears the action: the script from
        or a                    ; its first pair)
        jr nz,e5_alive
        ld a,1
        ld (e5_die),a
        xor a
        ld (e5_dw),a
        jr e5_death
e5_alive:
        call e5_logic
        jp m26_tick

; --- its death (obj_step6 $4DAA, $50BC): a pair a step, an explosion (kind 2, sound $25) at death_boom_offsets
; ($5206, at 80 %) from its feet, then t + 1 ticks; after the 32nd it is gone
e5_death:
        call m26_tick
e5_dth1:
        ld a,(e5_die)
        inc a
        ret z                   ; (gone)
        ld hl,e5_dw
        ld a,(hl)
        or a
        jr z,e5d1
        dec (hl)
        ret
e5d1:
        ld a,(e5_die)
        cp 33
        jr c,e5d2
        ld a,0FFh
        ld (e5_die),a
        ret
e5d2:
        ld c,a                  ; C = the pair + 1
        inc a
        ld (e5_die),a
        ld b,0
        ld hl,e5_dtab-1
        add hl,bc
        ld a,(hl)
        ld (e5_dw),a
        ld hl,e5_boom-2         ; its place
        add hl,bc
        add hl,bc
        ld c,(hl)
        inc hl
        ld b,(hl)
        call e5_place0
        jp ex_spawn             ; (msx/weapons.asm x_ex_spawn: a sprite explosion; sound $25 there)

e5_dtab:                        ; $50BC's t by pair (F2, t; the explosion kind 2 each), t + 1 ticks
        db 2,2,2,2,4,2,4,2,4,2,2,2,2,4,2,2,4,2,4,2,2,4,2,4,2,2,2,2,6,2,2,4
e5_boom:                        ; $5206 by pair at 80 %: dx (facing right), dy
        db 0,13, 19,6, -19,6, 35,10, -35,10, 6,-3, -6,-3, 13,-19, -13,-19, 0,13, 19,6, -19,6, 35,10, -35,10
        db 0,-26, 13,-32, -13,-32, 6,-3, -6,-3, 0,-38, 16,-45, -16,-45, 13,-19, -13,-19, 0,-51, 10,-54
        db -10,-54, 22,-58, -22,-58, 0,-26, 13,-32, -13,-32

; --- alive: its actions ($BE94: $BABA, $BB22, $BE32)
e5_logic:
        xor a                   ; (+$A 0 each tick)
        ld (e5_vx),a
        ld a,(e5_act)
        or a
        jr nz,e5_walk
        ld hl,(e5_tk)           ; 0 ($BABA): 48 ticks, facing left, gun frame 1
        ld a,h
        or l
        jr nz,e5a1
        inc a
        ld (e5_f),a
        ld (e5_face),a
        ld (e5_gf),a
        ld hl,48
e5a1:
        dec hl
        ld (e5_tk),hl
        ld a,h
        or l
        ret nz
        inc a
        ld (e5_act),a
        ret
e5_walk:                        ; 1 ($BB22) left, 2 ($BE32) right: 208 px from where it began, a stride every 5 ticks
        ld hl,(e5_tk)
        ld a,h
        or l
        jr nz,e5w1
        inc hl
        ld (e5_tk),hl
        ld hl,(e5_x)
        ld (e5_x0),hl
e5w1:
        ld a,(e5_stop)
        or a
        jr nz,e5_attack
        ld hl,(e5_x)
        ld de,(e5_x0)
        or a
        sbc hl,de
        call c,neg_hl
        ld de,208
        or a
        sbc hl,de
        jr c,e5w2
        ld a,(e5_act)           ; past 207: the other action, nothing else this tick
        xor 3
        ld (e5_act),a
        ld hl,0
        ld (e5_tk),hl
        ret
e5w2:
        ld hl,e5_str
        ld a,(hl)
        or a
        jr z,e5w3
        dec (hl)
        jr e5_attack
e5w3:
        ld a,(e5_act)
        dec a
        ld a,-16
        jr z,e5w4
        ld a,16
e5w4:
        ld (e5_vx),a
        call e5_stride
e5_attack:                      ; v25_attack ($BB84), then the mover's stride
        call e5_gun
        call e5_stomp
        ld a,(e5_vx)
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld hl,(e5_x)
        add hl,de
        ld (e5_x),hl
        ret

e5_stride:                      ; robot_stride5 ($BF90): +$1C 4, its frame + 1 walking its facing's way, else - 1
        ld a,4
        ld (e5_str),a
        ld a,(e5_vx)
        rlca
        and 1                   ; (1: to the left)
        ld hl,e5_face
        cp (hl)
        ld hl,e5_f
        jr nz,e5s1
        inc (hl)
        ld a,(hl)
        cp 9
        jr c,e5s2
        ld (hl),1
        jr e5s2
e5s1:
        dec (hl)
        jr nz,e5s2
        ld (hl),8
e5s2:                           ; its stomp ($B9BC: $BDBC[frame] 0, frames 1 and 5): sound $20
        ld a,(hl)
        cp 1
        jr z,e5s3
        cp 5
        ret nz
e5s3:
        ld a,020h
        jp sfx

e5_gun:                         ; every 48 ticks: at 32 the aim, at 32, 28 and 24 a shell (type 5)
        ld hl,e5_gc
        ld a,(hl)
        or a
        jr nz,e5g1
        ld a,48
e5g1:
        dec a
        ld (hl),a
        cp 32
        jr z,e5_aim
        cp 28
        jr z,e5_fire
        cp 24
        ret nz
        jr e5_fire
e5_aim:                         ; obj_dir16 from (x, y - 80): $BDC6's facing, direction and gun frame
        ld hl,(e5_x)
        ld (en_x),hl
        ld hl,(e5_y)
        ld de,-80
        add hl,de
        ld (en_y),hl
        call en_dir16
        and 15
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,e5_aims
        add hl,de
        ld a,(hl)
        ld (e5_face),a
        inc hl
        ld a,(hl)
        ld (e5_dir),a
        inc hl
        ld a,(hl)
        ld (e5_gf),a
e5_fire:                        ; at the gun's place + its frame's muzzle (dx mirrored), + this tick's stride
        call e5_gunxy
        ld a,(e5_gf)
        dec a
        add a,a
        ld e,a
        ld d,0
        ld hl,e5_muzzle
        add hl,de
        ld a,(hl)
        add a,c
        ld c,a
        inc hl
        ld a,(hl)
        add a,b
        ld b,a
        call e5_place
        ld a,(e5_dir)
        ld c,5
        jp eb_fire              ; (its view gate, as proj_spawn's: no shell, no sound past the view's edge)

e5_stomp:                       ; ($BC80) a stride onto frame 1 or 5: 24 ticks' stop; at 3 left, a missile or a lob
        ld hl,e5_stop
        ld a,(hl)
        or a
        jr nz,e5t1
        ld a,(e5_str)
        cp 4
        ret nz
        ld a,(e5_f)
        cp 1
        jr z,e5t0
        cp 5
        ret nz
e5t0:
        ld (hl),24
        ret
e5t1:
        dec (hl)
        ld a,(hl)
        cp 3
        ret nz
        ld a,(e5_var)
        cp 2
        jr z,e5_missile
        ld hl,(rx)              ; him 144 px or more away: a missile; nearer, the lob
        ld de,(e5_x)
        or a
        sbc hl,de
        call c,neg_hl
        ld de,144
        or a
        sbc hl,de
        jr nc,e5_missile
        ld a,24
        ld (e5_lob),a
        call e5_gunxy
        ld a,c
        add a,E25_LOB_DX
        ld c,a
        ld a,b
        add a,E25_LOB_DY
        ld b,a
        call e5_place
        push hl
        push de
        ld hl,(rx)              ; $B when he is left of it, else $D
        ld de,(e5_x)
        or a
        sbc hl,de
        ld a,0Bh
        jr c,e5t2
        ld a,0Dh
e5t2:
        pop de
        pop hl
        ld c,7
        jp eb_fire
e5_missile:                     ; the next tube (1-3) of the pod: a $26 at the gun's place + the tube's
        ld a,(e5_tube)
        inc a
        cp 4
        jr c,e5m1
        ld a,1
e5m1:
        ld (e5_tube),a
        dec a
        add a,a
        ld e,a
        ld d,0
        ld hl,e5_tubes
        add hl,de
        push hl
        call e5_gunxy
        pop hl
        ld a,(hl)
        add a,c
        ld c,a
        inc hl
        ld a,(hl)
        add a,b
        ld b,a
        call e5_place
        jp m26_new

e5_gunxy:                       ; BC = the gun's place by body frame (C dx facing right, B dy)
        ld a,(e5_f)
        dec a
        add a,a
        ld e,a
        ld d,0
        ld hl,e5_gun_at
        add hl,de
        ld c,(hl)
        inc hl
        ld b,(hl)
        ret

e5_place:                       ; C = dx (facing right), B = dy: HL = x +- dx + this tick's stride, DE = y + dy
        call e5_place0
        push de
        ld a,(e5_vx)
        ld e,a
        rla
        sbc a,a
        ld d,a
        add hl,de
        pop de
        ret
e5_place0:                      ; (the same without the stride)
        ld a,(e5_face)
        or a
        ld a,c
        jr z,e5p1
        neg
e5p1:
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld hl,(e5_x)
        add hl,de
        push hl
        ld a,b
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld hl,(e5_y)
        add hl,de
        ex de,hl
        pop hl
        ret

e5_aims:                        ; $BDC6 by direction 0-15: its facing, the shells' direction, the gun frame
        db 0,1,1,0, 0,1,1,0, 0,2,2,0, 0,3,3,0, 0,3,3,0, 1,5,3,0, 1,6,2,0, 1,7,1,0
        db 1,7,1,0, 1,7,1,0, 1,7,1,0, 1,7,1,0, 1,7,1,0, 0,1,1,0, 0,1,1,0, 0,1,1,0
e5_gun_at:                      ; $BE06 at 80 % by body frame 1-8 (tools/msxed25.py e25_gun_at)
        db 28,-59, 28,-62, 28,-64, 28,-64, 28,-59, 28,-62, 28,-64, 28,-64
e5_muzzle:                      ; $BE26 at 80 % by gun frame 1-3
        db 14,4, 7,18, -5,30
e5_tubes:                       ; $BDB0 at 80 % by tube 1-3
        db -29,-11, -37,-11, -45,-11
E25_LOB_DX: equ -32             ; $BD74 at 80 %
E25_LOB_DY: equ -27

; --- the missiles ($26)
m26_new:                        ; HL = x, DE = y: a missile in a free slot (none free: none, as obj_new's full table)
        push hl
        ld ix,M26
        ld b,M26_N
        ld hl,M26_LEN
m26n1:
        ld a,(ix+0)
        or a
        jr z,m26n2
        ex de,hl
        add ix,de
        ex de,hl
        djnz m26n1
        pop hl
        ret
m26n2:
        pop hl
        ld (ix+0),1
        ld (ix+M26_XF),0
        ld (ix+M26_X),l
        ld (ix+M26_X+1),h
        ld (ix+M26_LX),l
        ld (ix+M26_LX+1),h
        ld (ix+M26_YF),0
        ld (ix+M26_Y),e
        ld (ix+M26_Y+1),d
        ld (ix+M26_LY),e
        ld (ix+M26_LY+1),d
        xor a
        ld (ix+M26_AGE),a
        ld (ix+M26_AGE+1),a
        ld (ix+M26_FL),a
        ret

m26_tick:                       ; each missile's run (obj_26 $C24C), then the mover
        ld ix,M26
        ld b,M26_N
m26t1:
        push bc
        push ix                 ; (FIX35b: its end's explosion, x_ex_spawn, takes IX)
        ld a,(ix+0)
        or a
        call nz,m26_one
        pop ix
        ld de,M26_LEN
        add ix,de
        pop bc
        djnz m26t1
        ret
m26_one:
        dec a
        jr nz,m26o1
        ld (ix+0),2        ; its first tick: up, the next turn 2 ticks on, sound $21
        ld (ix+M26_CNT),1
        ld (ix+M26_DIR),12
        ld a,021h
        call sfx
        jr m26_vel
m26o1:
        ld a,(ix+M26_CNT)
        or a
        jr z,m26_turn
        dec (ix+M26_CNT)
        jr m26_move
m26_turn:                       ; every 5 ticks one sixteenth towards (his x, his y - 32)
        ld (ix+M26_CNT),4
        ld l,(ix+M26_X)
        ld h,(ix+M26_X+1)
        ld (en_x),hl            ; (variant 2's aim at his place at the launch is left out: map 7's $25 is v1)
        ld l,(ix+M26_Y)         ; (en_dir16 aims at his feet: its y + 32 is the same as his y - 32)
        ld h,(ix+M26_Y+1)
        ld de,32
        add hl,de
        ld (en_y),hl
        call en_dir16
        ld c,a
        ld a,(ix+M26_DIR)
        cp c
        jr z,m26_vel
        neg                     ; (16 - its direction) & 15, + the new one: bit 3 clear, + 1; else - 1
        and 15
        add a,c
        bit 3,a
        ld a,(ix+M26_DIR)
        jr nz,m26u2
        inc a
        jr m26u3
m26u2:
        dec a
m26u3:
        and 15
        ld (ix+M26_DIR),a
m26_vel:                        ; its speed: 24 x proj_dirs' unit ($70D2), 8.8 a tick
        ld a,(ix+M26_DIR)
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,m26_vtab
        add hl,de
        ld a,(hl)
        ld (ix+M26_VX),a
        inc hl
        ld a,(hl)
        ld (ix+M26_VX+1),a
        inc hl
        ld a,(hl)
        ld (ix+M26_VY),a
        inc hl
        ld a,(hl)
        ld (ix+M26_VY+1),a
m26_move:
        ld a,(ix+M26_VX+1)      ; x += vx (16.8)
        rla
        sbc a,a
        ld d,a
        ld a,(ix+M26_XF)
        add a,(ix+M26_VX)
        ld (ix+M26_XF),a
        ld a,(ix+M26_X)
        adc a,(ix+M26_VX+1)
        ld (ix+M26_X),a
        ld a,(ix+M26_X+1)
        adc a,d
        ld (ix+M26_X+1),a
        ld a,(ix+M26_VY+1)      ; y += vy
        rla
        sbc a,a
        ld d,a
        ld a,(ix+M26_YF)
        add a,(ix+M26_VY)
        ld (ix+M26_YF),a
        ld a,(ix+M26_Y)
        adc a,(ix+M26_VY+1)
        ld (ix+M26_Y),a
        ld a,(ix+M26_Y+1)
        adc a,d
        ld (ix+M26_Y+1),a
        ld a,(ix+M26_FL)        ; the launch flash: 8 ticks
        cp 8
        jr nc,m26m1
        inc (ix+M26_FL)
m26m1:
        inc (ix+M26_AGE)        ; 256 ticks: its end
        jr nz,m26m2
        inc (ix+M26_AGE+1)
        jr m26_end
m26m2:
        ld l,(ix+M26_Y)         ; (I) the ground: the fight's floor
        ld h,(ix+M26_Y+1)
        ld de,M26_FLOOR
        or a
        sbc hl,de
        jr nc,m26_end
        ld a,FAR27_BANK         ; (FIX35b) his shots, his punch and its touch: FAR27's m26_hit (no room here); C: its end
        ld hl,m26_hit27
        call fx_far
        ret nc
m26_end:                        ; (FIX35b) its end: msx/far27.asm m26_end (its explosion; IX back in m26_tick)
        ld a,FAR27_BANK
        ld hl,m26_end27
        jp fx_far
        if (M26_X != 2) | (M26_Y != 5) | (M26_DIR != 11)
        error "msx/ed25.asm: M26_X, M26_Y, M26_DIR are not msx/far27.asm's M27_X, M27_Y, M27_D"
        endif

m26_vtab:                       ; by direction 0-15: vx, vy (8.8) = $70D2's units x 24 / 65536 x 256
        dw 1152,0, 1080,576, 816,1080, 576,1416, 0,1536, -456,1416, -816,1080, -1080,576
        dw -1152,0, -1080,-576, -816,-1080, -456,-1416, 0,-1536, 456,-1416, 816,-1080, 1080,-576

; --- (F12b4) the fight (from the spawn, e5_on 2; 3 once it is gone): its hits, its touch, its flash, the ENEMY bar and its
; voices as map 5's boss (msx/boss5.asm b5_fight, b5_hits: ED-209's boxes, V by REA: hit_boxes $D334[$25] = $D71A and
; the touch table $CCD0[$25] = $D176, $2D's), the kill (the clock stopped, every enemy projectile gone, 8,000 points: V
; $1F0E), the death script from that tick, then tune $39 once it is gone (MAME run6: 2912; the MSX's tune 9). What follows,
; $27's actions 3 on, is F12c's: the step stops there.
        if M7_ON
E5_PH:     equ E5O+16          ; 1: his punch has hit it (once a punch)
e5_cool:   equ E5O+17          ; ticks before its touch costs him again
e5_fl:     equ E5O+19          ; its hit's flash: ticks left (msx/ed25pic.asm draws it: ED-209's ex_fl)
e5_vc:     equ E5O+56          ; its voice's count ($FFB554, from its first tick; past E7R_END, kept by the set-up)
E5_BST:    equ 60/8            ; the ENEMY bar's cell (hud_enemy_init's $FFB578: its energy >> 3)
e5_go:
        ld a,1                  ; (the spawn's tick counted, as boss5's)
        ld (e5_vc),a
        xor a
        ld (E5_PH),a
        ld (e5_cool),a
        ld (e5_fl),a
        inc a
        ld (b_on),a             ; (hud_enemy_init $3418: ENEMY and its bar)
        ld a,E5_BST
        ld (b_step),a
        ld a,(e5_hp)
        ld (b_hp),a
e5_fight:
        if V9K == 0
        ld a,0FFh               ; the missiles' sprites in the ITEM marker's rows (msx/m1far.asm mk_xy, mk_col: x_e7_wo)
        ld (mk_n),a
        endif
        ld hl,e5_fl
        ld a,(hl)
        or a
        jr z,e5f0
        dec (hl)
e5f0:
        ld a,(e5_die)
        or a
        jr nz,e5f_die
        call x_e25_tick         ; its logic and the missiles'
        call e5_voice
        call e5_hits
        ld a,(e5_hp)
        or a
        jp nz,e7_tick
        ld (t_run),a            ; the kill: the clock stopped, proj_clear, its points, the script's first pair
        ld hl,eb_tab
        ld de,EB_LEN
        ld b,EB_N
e5f1:
        ld (hl),a
        add hl,de
        djnz e5f1
        if RBV
        ld a,FAR27_BANK         ; (the bombs' own slots too: msx/far27.asm dbm_clr)
        ld hl,dbm_clr27
        call fx_far
        endif
        ld de,08000h
        call score_de
        ld a,1
        ld (e5_die),a
        xor a
        ld (e5_dw),a
        call e5_dth1            ; (the missiles moved already this tick)
        jp e7_tick
e5f_die:
        inc a
        jr nz,e5f_dy
        ld a,(e5_on)            ; gone: tune $39, once
        cp 3
        jr z,e5f_dy
        ld a,3
        ld (e5_on),a
        ld a,9                  ; (tools/msxmusic.py MUSIC_MAPS: $39 the MSX's tune 9)
        ld (mus_q),a
e5f_dy:
        call x_e25_tick         ; (its script, then the missiles still flying)
        jp e7_tick

e5_voice:                       ; boss_voices $B9DE (msx/boss5.asm b5_voice's): every 16 ticks the step (count / 16) of the
        ld hl,e5_vc             ; table the bar's full cells choose: 4-8 $44, $42, $4E; 3 none; 2-0 the growl $43
        inc (hl)
        ld a,(hl)
        and 15
        ret nz
        ld a,(hl)
        rrca
        rrca
        rrca
        rrca
        and 15
        ld l,a
        ld c,E5_BST
        ld b,0
        ld a,(e5_hp)
        or a
        jr z,e5y3
        inc b
        sub c
        jr nc,e5y1
        xor a
e5y1:
        ld d,7
e5y2:
        cp c
        jr c,e5y3
        sub c
        inc b
        dec d
        jr nz,e5y2
e5y3:
        ld a,b
        cp 4
        jr c,e5y4
        ld a,4
e5y4:
        add a,a
        add a,a
        add a,a
        add a,a
        add a,l
        ld e,a
        ld d,0
        ld hl,e5_vtab
        add hl,de
        ld a,(hl)
        or a
        ret z
        jp sfx
e5_vtab:
        db 043h,043h,043h,043h,043h,043h,043h,043h,043h,043h,043h,043h,043h,043h,043h,043h
        db 043h,0,0,043h,0,0,043h,0,0,043h,0,0,043h,0,0,0
        db 0,043h,0,0,0,0,043h,0,0,0,0,043h,0,0,0,0
        db 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
        db 0,044h,0,0,042h,0,0,0,0,0,04Eh,0,0,0,0,0

e5_hits:                        ; his shots on its head and body (1, weapon 2's 4, weapon 3's 12; sound $1D), his punch on
        call e5_hbx             ; its body (4, sound $0B, once a punch), its touch (his loss 10, knock-back 32 px, its loss
        ld b,2                  ; 1, 24 ticks apart); a hit flashes it 2 ticks (msx/boss5.asm b5_hits')
e5h1:
        push bc
        push hl
        call e5_boxb
        call e5_hshot
        jr z,e5h3
        cp 4
        jr z,e5h2
        cp 12
        jr z,e5h2
        ld a,01Dh
        call sfx
        ld a,1
e5h2:
        call e5_damage
        ld a,(e5_hp)
        or a
        jr nz,e5h3
        pop hl
        pop bc
        ret
e5h3:
        pop hl
        pop bc
        inc hl
        inc hl
        inc hl
        inc hl
        djnz e5h1
        ld a,(r_f236)           ; his punch (obj_step4)
        bit 1,a
        jr z,e5p_no
        ld a,(r_state)
        cp 2
        jr nc,e5p_no
        ld a,(r_aim)
        or a
        jr z,e5p_no
        call fist_box
        call e5_hbx
        ld de,4
        add hl,de
        call e5_boxb
        call box_hit
        jr z,e5_touch
        ld a,(E5_PH)
        or a
        jr nz,e5_touch
        inc a
        ld (E5_PH),a
        ld a,00Bh
        call sfx
        ld a,4
        call e5_damage
        ld a,(e5_hp)
        or a
        ret z
        jr e5_touch
e5p_no:
        xor a
        ld (E5_PH),a
e5_touch:
        ld a,(r_seq)
        and 3
        ret nz
        ld a,(r_state)
        cp 4
        ret z
        cp 6
        ret z
        ld a,(e5_cool)
        or a
        jr z,e5k1
        dec a
        ld (e5_cool),a
        ret
e5k1:
        call robo_body
        call e5_fg
        ld e,a
        ld d,0
        ld hl,e5_tchi
        add hl,de
        ld e,(hl)
        ld hl,e5_tch
        add hl,de
        ld b,(hl)
        inc hl
e5k2:
        push bc
        push hl
        ld c,0
        call e5_boxc
        call box_hit
        pop hl
        pop bc
        jr nz,e5k3
        inc hl
        inc hl
        inc hl
        inc hl
        djnz e5k2
        ret
e5k3:
        ld a,24
        ld (e5_cool),a
        ld a,10*DAMAGE_X
        call robo_loss
        ld hl,(e5_x)
        ld (r_kfrom),hl
        ld a,32
        ld (r_knock),a
        ld a,1
e5_damage:                      ; A = the loss: its energy less it (the bar reads b_hp), its flash 2 ticks
        ld c,a
        ld a,(e5_hp)
        or a
        ret z
        sub c
        jr nc,e5dm1
        xor a
e5dm1:
        ld (e5_hp),a
        ld (b_hp),a
        ld a,2
        ld (e5_fl),a
        ret
e5_hshot:                       ; bx_b: his shots on it (weapon 2's once-through mark: slot "7"); A, flags as shot_hit
        ld a,(cur_slot)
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
e5_boxb:                        ; HL -> a box (dx facing right, dy, half w, h): bx_b at its x, y
        ld c,0
e5_boxc:                        ; (C added to its dy)
        ld a,(hl)
        ld e,a
        ld a,(e5_face)
        or a
        ld a,e
        jr z,e5bb1
        neg
e5bb1:
        ld e,a
        rla
        sbc a,a
        ld d,a
        push hl
        ld hl,(e5_x)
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
        ld hl,(e5_y)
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
e5_fg:                          ; A = its frame's group 0-3 (frames 1/5, 2/6, 3/7, 4/8; frame 0 as 1)
        ld a,(e5_f)
        dec a
        jp p,e5fg1
        xor a
e5fg1:
        and 3
        ret
e5_hbx:                         ; HL -> its frame's head and body boxes (3 and 4 share $D75E)
        call e5_fg
        cp 3
        jr c,e5hx1
        dec a
e5hx1:
        rlca
        rlca
        rlca
        ld e,a
        ld d,0
        ld hl,e5_bhd
        add hl,de
        ret
e5_bhd:                         ; head and body by frame group ($D73A, $D74C, $D75E at 80 %): dx, dy, half w, h
        db 2,-69,13,10, 6,-59,16,13
        db 2,-71,13,10, 6,-62,16,13
        db 2,-74,13,10, 6,-64,16,13
e5_tchi:
        db 0,13,26,43
e5_tch:                         ; its touch by frame group ($D196, $D1B0, $D1CA, $D1EC at 80 %)
        db 3, 6,-10,29,10, -13,-38,10,38, 0,-67,19,10
        db 3, 0,10,29,10, -26,-38,13,38, -6,-67,26,10
        db 4, 6,-6,6,6, -6,-19,6,13, -16,-51,10,13, 3,-70,16,10
        db 4, -3,-19,10,19, 0,-22,19,10, -10,-38,10,26, 3,-70,16,10

; --- (F12b4) the missiles' sprites (tools/msxmiss26.py's blob M26: OR pairs, A then B with CC), as map 3's chain in the
; ITEM marker's rows: the table's last, behind every sprite, so the VDP leaves them out first past 8 on a line and his
; layers are kept. A 0F0h (mk_xy): mk_n = their rows; A 0F1h (mk_col, E = the set being written): their patterns, their
; rows at mk_place and their colour rows. A missile: one cell from (x - 7, y - 7) (every frame's anchor 7, 7), picture
; m26_dirs[direction] (+ 9 the other flame, by its age's bit 0: I, the arcade's is the tick counter's), mirrored at load
; (bit 7), pattern slots 55-58 (the grenade's kinds 14-17, never shown: two missiles at most, MAME's most). The launch
; flash: frame (its ticks) / 2, its cells at the launch spot, in ENE_SLOT1's 32-39 while neither enemy slot is drawn.
; None with a split planned (the crane's rule). Their page line is y - 256 (the fight's camera, E7_FEET's).
M26_S0:    equ EB_SLOT+9
M26_SF:    equ ENE_SLOT1
m26_es:    equ ED_PH+18            ; bit 0: the set being written (0F1h); bit 1: the flash drawn (0F0h's choice)
m26_rw:    equ ED_PH+20            ; the next pair's first row from mk_place (0F1h)
x_e7_wo:
        if V9K                  ; (ot2: no hooks here, the street slot's tick alone)
        ld hl,et0
        push hl
        ld a,FAR_BANK
        jp mapa
        else
        cp 0F0h                 ; (FIX35, msx/boss6.asm x_b6_wo's) msx/enemies.asm en_step's van path: A = VN_WO (tc_slot +
        jr c,e7_wtk             ; 267, a tile's slot, not the van's count) under the hooks' F0h: the street slot's tick goes
        push ix                 ; on from et0, FAR at A000h (map 5's frozen street thug, test138)
        push iy
        call m26_wo
        pop iy
        pop ix
        ret
e7_wtk:
        ld hl,et0
        push hl
        ld a,FAR_BANK
        jp mapa
m26_wo:
        cp 0F1h
        jr z,m26_col
        cp 0F0h
        ret nz
        xor a
        ld (mk_n),a
        ld a,(SW_SV)
        or a
        ret nz
        ld a,(db_blk+DR_ON)
        ld hl,db_blk+DB_LEN+DR_ON
        or (hl)
        ld a,2
        jr z,m26w1
        xor a
m26w1:
        ld (m26_es),a
        ld iy,m26_k
        jr m26_each
m26_k:
        ld hl,mk_n
        inc (hl)
        inc (hl)
        ret
m26_col:
        ld a,e
        or a
        jr z,m26c0
        ld a,1
m26c0:
        ld e,a
        ld a,(m26_es)
        and 2
        or e
        ld (m26_es),a
        xor a
        ld (m26_rw),a
        ld iy,m26_out
m26_each:                       ; each cell drawn: the action at IY with HL its plane x, D its row's y, B its picture
        ld ix,M26               ; (bit 7 mirrored), C its A's slot
        ld c,M26_S0
        ld b,M26_N
m26e1:
        push bc
        ld a,(ix+0)
        cp 2
        jr nz,m26e3
        ld a,c
        cp M26_S0+4
        jr nc,m26e3
        ld a,(ix+M26_DIR)
        and 15
        ld e,a
        ld d,0
        ld hl,m26_dirs
        add hl,de
        ld a,(ix+M26_AGE)
        rrca
        ld a,(hl)
        jr c,m26e2
        add a,9
m26e2:
        ld b,a
        ld l,(ix+M26_X)
        ld h,(ix+M26_X+1)
        ld de,-7
        add hl,de
        ld a,(ix+M26_Y)
        sub 7
        ld e,a
        call m26_cell
        pop bc
        inc c
        inc c
        push bc
m26e3:
        pop bc
        ld de,M26_LEN
        add ix,de
        djnz m26e1
        ld a,(m26_es)
        and 2
        ret z
        ld ix,M26
        ld b,M26_N
m26e4:
        ld a,(ix+0)
        or a
        jr z,m26e5
        ld a,(ix+M26_FL)
        cp 8
        jr c,m26e6
m26e5:
        ld de,M26_LEN
        add ix,de
        djnz m26e4
        ret
m26e6:                          ; the flash's frame: its first cell and count (m26_flash), each at the launch spot + m26_fcell
        ld hl,0FFFFh            ; (FIX35c) its patterns go over slot 1's (ENE_SLOT1 32-39) in the set written, so slot 1
        ld (db_blk+DB_LEN+DR_SETPIC),hl ; holds no picture in either set (FFFFh, msx/pieces.asm's rule): en_upload sends
        ld (db_blk+DB_LEN+DR_SETPIC+2),hl ; its next one again. Without it an explosion's picture equal to the one the set
        and 6                   ; held before the flash showed the flash's patterns in its colour rows (FIX35b's turbo R)
        ld e,a
        ld d,0
        ld hl,m26_flash
        add hl,de
        ld a,(hl)
        inc hl
        ld b,(hl)
        ld c,M26_SF
m26e7:
        push bc
        push af
        ld e,a
        ld d,0
        ld hl,m26_fcell
        add hl,de
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        add a,18                ; (M26_FLASH: the flash's first picture)
        ld b,a
        ld a,e
        ld l,(ix+M26_LX)
        ld h,(ix+M26_LX+1)
        ld e,a
        rla
        sbc a,a
        push de
        ld d,a
        add hl,de
        pop de
        ld a,(ix+M26_LY)
        add a,d
        ld e,a
        call m26_cell
        pop af
        pop bc
        inc a
        inc c
        inc c
        djnz m26e7
        ret
m26_cell:                       ; HL = its left (world), E = its top's low byte: on the plane (x -16..255), the action
        push bc
        ld bc,-WORLD_X0
        add hl,bc
        ld bc,(spr_base)
        or a
        sbc hl,bc
        pop bc
        ld a,h
        or a
        jr z,m26c1
        inc a
        ret nz
        ld a,l
        cp -16
        ret c
m26c1:
        ld a,e                  ; the row's y: its page line less 1, 216 one up (the table's end)
        dec a
        cp 216
        jr nz,m26c2
        dec a
m26c2:
        ld d,a
        jp (iy)
m26_out:                        ; a pair's rows, patterns and colour rows into the set m26_es, within mk_n
        if V9K                  ; (jy2) the V9990 edition leaves M26 out: no V9958 sprite
        ret
        else
        ld a,(mk_n)
        ld e,a
        ld a,(m26_rw)
        add a,2
        cp e
        jr z,m26q0
        ret nc
m26q0:
        ld (m26_rw),a
        sub 2
        ld e,a
        ld a,h                  ; x -16..-1: EC, x + 32
        or a
        ld a,l
        ld h,0
        jr z,m26q1
        add a,32
        ld h,080h
m26q1:
        ld l,a
        push hl                 ; (L the x, H the EC bit)
        push de
        push bc
        ld a,c                  ; its patterns: slots C, C + 1 (32 bytes each) from the picture B
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,(m26_es)
        rrca
        ld de,03000h            ; (1F000h, 1E000h)
        jr nc,m26q2
        ld de,02000h
m26q2:
        add hl,de
        ld a,7
        call vram_ati
        pop bc
        push bc
        ld a,b
        and 07Fh
        ld l,a                  ; HL = 8000h + picture x 96
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld e,l
        ld d,h
        add hl,hl
        add hl,de
        set 7,h
        push hl
        ld a,M26_BANK
        call map8
        pop hl
        pop bc
        push bc
        bit 7,b
        jr nz,m26q3
        ld b,64
m26q2b:
        ld a,(hl)
        out (VDP_DATA),a
        inc hl
        djnz m26q2b
        jr m26q5
m26q3:                          ; mirrored: each half's lines from the other half, each byte's bits reversed
        push hl
        ld de,16
        add hl,de
        call m26_rv16
        pop hl
        push hl
        call m26_rv16
        pop hl
        ld de,32
        add hl,de
        push hl
        ld de,16
        add hl,de
        call m26_rv16
        pop hl
        call m26_rv16
m26q5:
        pop bc
        pop de
        pop hl
        push hl
        push de
        push bc
        ld a,(mk_place)         ; the colour rows: (mk_place + E) x 16 (1EC00h, 1E800h)
        add a,e
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,(m26_es)
        rrca
        ld de,02C00h
        jr nc,m26q6
        ld de,02800h
m26q6:
        add hl,de
        ld a,7
        call vram_ati
        pop bc
        push bc
        ld a,b
        and 07Fh
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld e,l
        ld d,h
        add hl,hl
        add hl,de
        ld de,08000h+64
        add hl,de
        pop bc                  ; B the picture, C the slot
        pop de                  ; D the y, E the row
        ex (sp),hl              ; (HL the x and EC; the colours' address on the stack)
        ld a,h
        ex (sp),hl
        push bc
        ld c,a
        ld b,32
m26q7:
        ld a,(hl)
        or c
        out (VDP_DATA),a
        inc hl
        djnz m26q7
        pop bc
        push bc
        push de
        ld a,(mk_place)         ; the rows: (mk_place + E) x 4 (1EE00h, 1EA00h)
        add a,e
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        ld a,(m26_es)
        rrca
        ld de,02E00h
        jr nc,m26q8
        ld de,02A00h
m26q8:
        add hl,de
        ld a,7
        call vram_ati
        pop de                  ; D the y
        pop bc                  ; C the slot
        pop hl                  ; L the x
        ld e,l                  ; y, x, C x 4, 0, then y, x, (C + 1) x 4, 0
        ld a,c
        add a,a
        add a,a
        ld c,a
        ld b,2
m26q9:
        ld a,d
        out (VDP_DATA),a
        ex (sp),hl
        ex (sp),hl
        ld a,e
        out (VDP_DATA),a
        ex (sp),hl
        ex (sp),hl
        ld a,c
        out (VDP_DATA),a
        add a,4
        ld c,a
        xor a
        ex (sp),hl
        ex (sp),hl
        out (VDP_DATA),a
        djnz m26q9
        ret
        endif
m26_rv16:                       ; 16 bytes from HL, each one's bits reversed, to the VDP
        ld b,16
m26r1:
        ld c,(hl)
        ld e,8
m26r2:
        rr c
        rla
        dec e
        jr nz,m26r2
        out (VDP_DATA),a
        inc hl
        djnz m26r1
        ret
m26_dirs:                       ; (tools/msxmiss26.py miss26.inc's tables) by direction: picture, bit 7 mirrored
        db 0,1,2,3,4,131,130,129,128,136,135,134,5,6,7,8
m26_flash:                      ; by flash frame 0-3: its first cell, its count
        db 0,4, 4,4, 8,4, 12,2
m26_fcell:                      ; by flash cell: its top left from the launch spot (dx, dy)
        db -12,-24, 4,-24, -12,-8, 4,-8, -12,-24, 4,-24, -12,-8, 4,-8, -12,-24, 4,-24, -12,-8, 4,-8, -12,-8, 4,-8
        endif
        endif
