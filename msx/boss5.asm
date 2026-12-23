; msx/boss5.asm (included by msx/far26.asm, run from FAR26_BANK at A000h; F10d): map 5's boss $2D (obj_2a $BFD2,
; boss5_spawn $C22A; docs/dossiers/F10_map5.md 5): its logic, a tick at a time, on ED-209's engine's object (msx/ed209.asm
; EDO, the tile cache's RAM: free while the camera stays at the boss point) and the enemies' bullets (msx/bullets.asm
; eb_fire, rescaled to the type's speed as msx/far23.asm x_pj_fire does). tools/boss5sim.py is the same logic in
; Python, exact tick for tick against MAME's walk1 (786 of 786 ticks, 24 of 24 shots and lobs); its docstring names
; the routines.
;
; F10d2: the boss point, the locks, the fade, the tune and the spawn at T + 63, its hits, its touch, the ENEMY bar,
; entry 10's dark green, the kill (the clock, the points), the death script and the clear (x_b5_vt, at the end).
; F10d3: its picture (at the file's end), its own boxes (b5_hits).
;
; ED-209's object's layout (msx/ed209.asm ex_*), at tc_slot + 448 (F10d2): tile numbers 448-511 are none of map 5's
; (331 tiles), so a tile drawn in the fight (a crate broken, msx/solids.asm through tc_get) never writes over it, nor
; it over the tile cache's table (ED's EDO, tc_slot + 0-62, holds tiles 0-62's slots)
B5O:       equ tc_slot+448
b5_x:      equ B5O             ; word: world x (its feet)
b5_y:      equ B5O+2           ; word: world y
b5_f:      equ B5O+4           ; its body's frame 1-8 (+$12)
b5_face:   equ B5O+5           ; 1: it faces left (+$14)
b5_act:    equ B5O+6           ; its action 0-2 (+$18)
b5_tk:     equ B5O+7           ; word: +$1A
b5_str:    equ B5O+9           ; the ticks to its next stride (+$1C)
b5_x0:     equ B5O+10          ; word: where its walk began (+$3A)
b5_fa:     equ B5O+12          ; (V9K) 1: the round's tune fades, nobody waits any more (b5_wait)
b5_gs:     equ B5O+13          ; (V9K, om4s) the sound of his last shot that goes on after the stomp's (b5s4; 0: none)
b5_wt:     equ B5O+21          ; (V9K, ck7c) word: the ticks he has waited at the boss point for those who wait to come in (b5_wait; 0 at the point)
B5_WTM:    equ 600             ;   20 s of them at the most
B5_LAST:   equ 12              ; (V9K, ck7c) his energy from which on nobody comes in any more: weapon 3's damage, the most that one hit takes
b5_hp:     equ B5O+15          ; its energy (+$17; 0: its death script)
b5_vx:     equ B5O+18          ; this tick's stride (-16, 0, +16; +$A's whole pixels)
b5_ph:     equ B5O+16          ; (F10d2) 1: this punch of his has hit it
b5_cool:   equ B5O+17          ; ticks before its touch costs him again
b5_fl:     equ B5O+19          ; its hit's flash: ticks left (FUN_4BA2's +$2B)
b5_gt:     equ B5O+20          ; the ticks since it went (b5_die FFh): the clear 5 ticks after (walk1 1597, 1602)
; its own (past ED's EDO_LEN, 58)
b5_var:    equ B5O+58          ; its variant (+$01: 1 map 5's, 2 map 6's $2A v2)
b5_die:    equ B5O+59          ; 0 alive; else its death script's next pair + 1 (FFh: gone)
b5_dw:     equ B5O+60          ; the pair's ticks left
b5_vc:     equ B5O+61          ; its voice's count ($FFB554, from its first tick)
b5_bst:    equ B5O+62          ; the ENEMY bar's cell (hud_enemy_init's $FFB578: the energy >> 3, 1 at least)
B5_END:    equ B5O+63
        if B5_END > tc_slot+TC_TILES
        error "msx/boss5.asm: B5O past the tile cache's tc_slot"
        endif
B5Q_T:     equ ED_PH+3          ; word: the ticks since T (the boss point)
B5_X0:     equ 1856            ; boss5_spawn: v1 at (1856, 479)
B5_Y:      equ 479

; --- its spawn (boss5_spawn $C22A): A = its energy (energy_by_difficulty, class 2: Normal 40), C = its variant
x_b5_init:
        ld (b5_hp),a
        srl a
        srl a
        srl a
        jr nz,b5i0
        inc a
b5i0:
        ld (b5_bst),a
        ld a,c
        ld (b5_var),a
        ld hl,B5_X0
        ld (b5_x),hl
        ld hl,B5_Y
        ld (b5_y),hl
        xor a
        ld hl,B5O+4             ; frame .. x0: 0 (the action 0's first tick sets them)
        ld b,8
b5i1:
        ld (hl),a
        inc hl
        djnz b5i1
        ld (b5_vx),a
        ld (b5_die),a
        ld (b5_dw),a
        if V9K
        ld (b5_gs),a
        endif
        inc a                   ; (the spawn's tick counted: walk1's voices at 707, 755, 851 from 692's spawn)
        ld (b5_vc),a
        ret

; --- the tick (from its boss bank's tick, once spawned)
x_b5_tick:
        ld a,(b5_die)
        or a
        jr nz,b5_death
        ld a,(b5_hp)            ; (the hits: at 0 the kill; obj_damage_d7 clears the action: the script from its
        or a                    ; first pair)
        jr nz,b5_alive
        inc a
        ld (b5_die),a
        xor a
        ld (b5_dw),a
        jr b5_death
b5_alive:
        call b5_logic
        jp b5_voice

; --- its death (obj_step6 $4DAA, $4FB8 + 4 x $2D -> $50BC, ED-209's): a pair a step, an explosion (kind 2, sound $25)
; at death_boom_offsets ($5206, at 80 %) from its feet, then t + 1 ticks; after the 32nd it is gone
b5_death:
        ld a,(b5_die)
        inc a
        ret z                   ; (gone)
        ld hl,b5_dw
        ld a,(hl)
        or a
        jr z,b5d1
        dec (hl)
        ret
b5d1:
        ld a,(b5_die)
        cp 33
        jr c,b5d2
        ld a,0FFh
        ld (b5_die),a
        ret
b5d2:
        ld c,a                  ; C = the pair + 1
        inc a
        ld (b5_die),a
        ld b,0
        ld hl,b5_dtab-1
        add hl,bc
        ld a,(hl)
        ld (b5_dw),a
        ld hl,b5_boom-2         ; its place
        add hl,bc
        add hl,bc
        ld c,(hl)
        inc hl
        ld b,(hl)
        if V9K                  ; (om5) his picture is frame 1 from the script's first explosion on ($4F22: +$12, by $4F8A's flag of
        ld a,1                  ; his type; MAME n7n 2146); the places are never mirrored ($4EE6); the explosion in the round's table
        ld (b5_f),a             ; (msx/ram2.asm x4_exs), which asks no sound of its own
        ld a,c
        call b5p1
        else
        call b5_place0
        endif
        call ex_spawn           ; (msx/weapons.asm x_ex_spawn: a sprite explosion in slot 0 or 1; its first picture
        if V9K == 0
        ret c                   ; sounds $25, msx/bike.asm ex_first)
        endif
        ld a,025h               ; (F10d3) none free (the arcade had room for all 32: walk1's 32 $25 at 1479-1592; the
        jp sfx                  ; lab's 2 of 32 were the two slots'): its sound all the same, as the crane's

b5_dtab:                        ; $50BC's t by pair (F2, t; the explosion kind 2 each), t + 1 ticks
        db 2,2,2,2,4,2,4,2,4,2,2,2,2,4,2,2,4,2,4,2,2,4,2,4,2,2,2,2,6,2,2,4
        if V9K                  ; (om5) the V9990 edition: every place, box and speed of his is the arcade's own
b5_boom:                        ; $5206 by pair: dx (facing right), dy
        db 0,16, 24,8, -24,8, 44,12, -44,12, 8,-4, -8,-4, 16,-24
        db -16,-24, 0,16, 24,8, -24,8, 44,12, -44,12, 0,-32, 16,-40
        db -16,-40, 8,-4, -8,-4, 0,-48, 20,-56, -20,-56, 16,-24, -16,-24
        db 0,-64, 12,-68, -12,-68, 28,-72, -28,-72, 0,-32, 16,-40, -16,-40
        else
b5_boom:                        ; $5206 by pair at 80 %: dx (facing right), dy (msx/ed25.asm e5_boom's)
        db 0,13, 19,6, -19,6, 35,10, -35,10, 6,-3, -6,-3, 13,-19, -13,-19, 0,13, 19,6, -19,6, 35,10, -35,10
        db 0,-26, 13,-32, -13,-32, 6,-3, -6,-3, 0,-38, 16,-45, -16,-45, 13,-19, -13,-19, 0,-51, 10,-54
        db -10,-54, 22,-58, -22,-58, 0,-26, 13,-32, -13,-32
        endif

; --- alive: its actions ($C1DC: v2a_act0 $BFF0, v2a_act1 $C048, v2a_act2 $C162)
b5_logic:
        ld a,(b5_act)
        or a
        jr nz,b5_walk
        ld hl,(b5_tk)           ; 0: on its first tick frame 1, facing left, +$3A x, 64 ticks (v2: 120)
        ld a,h
        or l
        jr nz,b5a1
        inc a
        ld (b5_f),a
        ld (b5_face),a
        ld hl,(b5_x)
        ld (b5_x0),hl
        ld hl,64
        ld a,(b5_var)
        cp 2
        jr nz,b5a1
        ld hl,120
b5a1:
        dec hl
        ld (b5_tk),hl
        ld a,h
        or l
        ret nz
        inc a
        ld (b5_act),a
        ret
b5_walk:                        ; 1 left, 2 right: 224 px from where it began (v2: 144), a stride every 5 ticks
        ld hl,(b5_tk)
        ld a,h
        or l
        jr nz,b5w1
        inc hl
        ld (b5_tk),hl
        ld hl,(b5_x)
        ld (b5_x0),hl
b5w1:
        xor a                   ; (+$A 0 each tick)
        ld (b5_vx),a
        ld hl,(b5_x)
        ld de,(b5_x0)
        or a
        sbc hl,de
        call c,neg_hl
        ld de,224
        ld a,(b5_var)
        cp 2
        jr nz,b5w2
        ld de,144
b5w2:
        or a
        sbc hl,de
        jr c,b5w3
        ld a,(b5_act)           ; that far: the other action, nothing else this tick
        xor 3
        ld (b5_act),a
        ld hl,0
        ld (b5_tk),hl
        ret
b5w3:
        ld hl,b5_str
        ld a,(hl)
        or a
        jr z,b5w4
        dec (hl)
        jr b5_attack
b5w4:
        ld a,(b5_act)
        dec a
        ld a,-16
        jr z,b5w5
        ld a,16
b5w5:
        ld (b5_vx),a
        call b5_stride
        ld a,(b5_var)
        cp 2
        jr nz,b5_attack
        ld a,8
        ld (b5_str),a
b5_attack:                      ; v2a_attack ($C0CA), then the mover's stride
        call b5_fire
        ld a,(b5_vx)
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld hl,(b5_x)
        add hl,de
        ld (b5_x),hl
        ret

b5_stride:                      ; robot_stride5 ($BF90): +$1C 4, its frame + 1 walking its facing's way, else - 1
        ld a,4
        ld (b5_str),a
        ld a,(b5_vx)
        rlca
        and 1                   ; (1: to the left)
        ld hl,b5_face
        cp (hl)
        ld hl,b5_f
        jr nz,b5s1
        inc (hl)
        ld a,(hl)
        cp 9
        jr c,b5s2
        ld (hl),1
        jr b5s2
b5s1:
        dec (hl)
        jr nz,b5s2
        ld (hl),8
b5s2:                           ; its stomp (FUN_B9BC: $BDBC[frame] 0, frames 1 and 5): sound $20
        ld a,(hl)
        cp 1
        jr z,b5s3
        cp 5
        if V9K
        jr nz,b5s4
b5s3:
        xor a
        ld (b5_gs),a
        else
        ret nz
b5s3:
        endif
        ld a,020h
        jp sfx
        if V9K                  ; (om4s) the arcade plays his shot ($0A the cannon, $14 the lob, asked for in the stomp's own tick)
b5s4:                           ; beside his stomp, on another voice; here the one slot keeps the stomp, and his gun was never heard.
        ld a,(b5_gs)            ; The stomp is loud for 0.2 s, the shot steady for longer: so from the next stride on, 5 ticks
        or a                    ; later, the rest of the shot's sound (tools/v9k/om4/mkr7sfx.py's rows, begun where it stands by
        ret z                   ; then) in the stomp's place, at the shots' priority; and again at each stride up to the next
        ld c,a                  ; stomp when another sound has cut it, as the arcade's goes on under the others
        ld a,(pcm_s+16)         ; (msx/sound.asm PS_CMD: the slot's last command)
        cp c
        ret z
        cp 020h
        ld a,01Fh               ; (a stop of the stomp's voice; not $1D, a hit's: none sounds on him)
        call z,sfx
        ld a,c
        jp sfx
        endif

b5_fire:                        ; on a stride onto frame 1 or 5 (+$1C 4, $BDBC 0): it faces him; walking left a type-8
        ld a,(b5_str)           ; shot (obj_muzzle's $6F92 record: speed 64, direction 0, mirrored), walking right a
        cp 4                    ; type-7 lob ($718: speed 24) from $BE06 - (40, 34), + this tick's stride
        ret nz
        ld a,(b5_f)
        cp 1
        jr z,b5f0
        cp 5
        ret nz
b5f0:
        ld hl,(rx)              ; +$14: he is left of it (rx < x)
        ld de,(b5_x)
        or a
        sbc hl,de
        ld a,0
        rla
        ld (b5_face),a
        ld a,(b5_f)
        dec a
        add a,a
        ld e,a
        ld d,0
        ld a,(b5_act)
        cp 1
        jr nz,b5_lob
        push de                 ; proj_spawn's view gate on the arcade's place (x +- 58: the 80 % muzzle may be
        ld bc,58                ; in the view where the arcade's is not, at its right edge: 5 shots more in
        call b5_place0          ; walk1's fight, the lab's first run)
        call b5_out
        pop de
        ret c
        ld hl,b5_shot
        add hl,de
        ld c,(hl)
        inc hl
        ld b,(hl)
        call b5_place0
        ld a,(b5_face)          ; direction 0, mirrored: 8
        add a,a
        add a,a
        add a,a
        ld c,8
        ld b,64
        jr b5_pj
b5_lob:
        push de                 ; (the view gate on the arcade's place: x +- ($BE06's 35 - 40) + the stride)
        ld bc,-5 & 0FFh
        call b5_place0
        ld a,(b5_vx)
        ld e,a
        rla
        sbc a,a
        ld d,a
        add hl,de
        call b5_out
        pop de
        ret c
        ld hl,b5_lobt
        add hl,de
        ld c,(hl)
        inc hl
        ld b,(hl)
        call b5_place0
        push de
        ld a,(b5_vx)
        ld e,a
        rla
        sbc a,a
        ld d,a
        add hl,de
        pop de
        ld a,(b5_face)          ; 11 when he is left of it (its facing then), else 13
        add a,a
        ld c,a
        ld a,0Dh
        sub c
        ld c,7
        ld b,24

; --- proj_spawn ($6FB2) as msx/far23.asm x_pj_fire: A = the direction, C = the type, HL = x, DE = y, B = the speed
; (before the Difficulty): eb_fire's record (the first free one; none: none, as the arcade's 20 slots full), then its
; speed through proj_speed_by_dip ($768A: Hard + a quarter, Hardest + a half; not for type 7) x the direction's unit
b5_pj:
        push af
        push hl
        ld ix,eb_tab
        ld hl,EB_LEN
        ex de,hl
        ld a,EB_N
b5j1:
        inc (ix+0)
        dec (ix+0)
        jr z,b5j2
        add ix,de
        dec a
        jr nz,b5j1
        pop hl
        pop af
        ret
b5j2:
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
        if V9K                  ; (om5) at its own speed from its first move on (msx/v9k/v9gate5.asm j7_sp)
        add a,a                 ; (om4s) its sound from the next stride on (b5s4): type 7 $34, 8 $36
        add a,034h-2*7
        ld (b5_gs),a
        ret
        else
        ld e,b
        ld a,c
        cp 7
        jr z,b5j3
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
b5j3:
        ld d,0                  ; DE = the speed
        ld a,(ix+1)
        add a,a
        ld c,a
        ld b,0
        ld hl,b5_units
        add hl,bc
        ld a,(hl)
        inc hl
        push hl
        call b5_mul
        ld (ix+8),l
        ld (ix+9),h
        pop hl
        ld a,(hl)
        call b5_mul
        ld (ix+10),l
        ld (ix+11),h
        ret
        endif
        if V9K == 0
b5_mul:                         ; HL = A (signed) x DE (DE kept)
        or a
        push af
        jp p,b5m1
        neg
b5m1:
        ld hl,0
        ld b,8
b5m2:
        add hl,hl
        rla
        jr nc,b5m3
        add hl,de
b5m3:
        djnz b5m2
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
b5_units:                       ; $70D2's units by direction (msx/bullets.asm eb_vel's)
        db 48,0, 45,24, 34,45, 24,59, 0,64, -19,59, -34,45, -45,24
        db -48,0, -45,-24, -34,-45, -19,-59, 0,-64, 19,-59, 34,-45, 45,-24
        endif

b5_out:                         ; HL = a world x: carry when it lies out of the camera's view (cam_x + 256, 256 px)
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

b5_place0:                      ; C = dx (facing right), B = dy: HL = x +- dx, DE = y + dy
        ld a,(b5_face)
        or a
        ld a,c
        jr z,b5p1
        neg
b5p1:
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld hl,(b5_x)
        add hl,de
        push hl
        ld a,b
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld hl,(b5_y)
        add hl,de
        ex de,hl
        pop hl
        ret

        if V9K
b5_shot:                        ; by body 1-8: the type-8 shot's place from the feet ($6F92)
        db 58,-52, 58,-55, 58,-58, 58,-58, 58,-52, 58,-55, 58,-58, 58,-58
b5_lobt:                        ; by body 1-8: the type-7 lob's ($BE06 - (40, 34))
        db -5,-108, -5,-111, -5,-114, -5,-114, -5,-108, -5,-111, -5,-114, -5,-114
        else
b5_shot:                        ; by body 1-8: the type-8 shot's place from the feet ($6F92 at 80 %; tools/msxboss5.py)
        db 46,-42, 46,-44, 46,-46, 46,-46, 46,-42, 46,-44, 46,-46, 46,-46
b5_lobt:                        ; by body 1-8: the type-7 lob's place from the feet ($BE06 - (40, 34) at 80 %)
        db -4,-86, -4,-89, -4,-91, -4,-91, -4,-86, -4,-89, -4,-91, -4,-91
        endif

; --- its voice (boss_voices $B9DE, each tick alive: msx/ed209.asm ed_voice's): every 16 ticks the sound at the step
; (its count / 16) of the table the ENEMY bar's full cells choose ($FFB550): 4-8 its words ($44, $42, $4E), 3 none,
; 2 to 0 its growl ($43), the more often the weaker it is
b5_voice:
        ld hl,b5_vc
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
        ld l,a                  ; L = the step
        ld a,(b5_bst)           ; the full cells: the first while any energy is left, the next ones while a
        ld c,a                  ; cell's worth is (B)
        ld b,0
        ld a,(b5_hp)
        or a
        jr z,b5v3
        inc b
        sub c
        jr nc,b5v1
        xor a
b5v1:
        ld d,7
b5v2:
        cp c
        jr c,b5v3
        sub c
        inc b
        dec d
        jr nz,b5v2
b5v3:
        ld a,b
        cp 4
        jr c,b5v4
        ld a,4
b5v4:
        add a,a
        add a,a
        add a,a
        add a,a
        add a,l
        ld e,a
        ld d,0
        ld hl,b5_vtab
        add hl,de
        ld a,(hl)
        or a
        ret z
        jp sfx
b5_vtab:                        ; ($BA28's tables: 0, 1, 2, 3 full cells, then 4-8; msx/ed209.asm ed_vtab's)
        db 043h,043h,043h,043h,043h,043h,043h,043h,043h,043h,043h,043h,043h,043h,043h,043h
        db 043h,0,0,043h,0,0,043h,0,0,043h,0,0,043h,0,0,0
        db 0,043h,0,0,0,0,043h,0,0,0,0,043h,0,0,0,0
        db 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
        db 0,044h,0,0,042h,0,0,0,0,0,04Eh,0,0,0,0,0

; --- the boss point and the fight (F10d2; bb_call from msx/ed209.asm x_ed_tick through j_vb_tick): t02_map5 $977A,
; walk1 (docs/dossiers/F10_map5.md 2, 5). The camera at its last x (1536, tick 629) is T: every lock ($FF8FA9 0F),
; the tune's fade; T + 63 (692): the boss tune ($38: the MSX's 2), boss5_spawn, the ENEMY bar (hud_enemy_init) and
; entry 10's dark green (PAL_RAM's grades, as msx/crane.asm cr_pal). The kill (1479): the clock stopped ($FF8FB9 0),
; 4,000 points, every enemy projectile gone (proj_clear) and the death script from that tick (its first explosion
; then); it is gone after its 32nd pair (1597); 5 ticks later (1602) stage_clear_go: the silence and map 1's clear
; (msx/far2.asm x_ed_clr through clear_far2), entry 10 the map's own again.
b5_pjclr:                       ; (FIX35) every enemy projectile gone (proj_clear: the kill's and the clear's)
        ld hl,eb_tab
        ld de,EB_LEN
        ld b,EB_N
b5pj1:
        ld (hl),0
        add hl,de
        djnz b5pj1
        if RBV
        ld a,FAR27_BANK         ; (BM1b) the bombs' own slots too (msx/far27.asm dbm_clr)
        ld hl,dbm_clr27
        jp fx_far
        else
        ret
        endif
x_b5_wo:                        ; (FIX35, msx/boss6.asm x_b6_wo's) msx/enemies.asm en_step sends the street slot's tick here
        ld hl,et0               ;   (bb_call, j_van_wo) when st_bbank is set, ED_PH is 2 or more and VN_WO is not 0. On map 5
        push hl                 ;   VN_WO (tc_slot + 267) is a tile's slot in the tile cache, not the van's count (62 in
        ld a,FAR_BANK           ;   test138's fight): the street actor got no tick, so it stood frozen, unhit and undying,
        jp mapa                 ;   through the fight (the user's test138 report). The tick goes on from et0, FAR at A000h
x_b5_vt:
        ld a,(ED_PH)
        or a
        jr nz,b5v_on
        ld hl,(cam_x)           ; (phase 0) the boss point
        ld de,(st_cam_max)
        or a
        sbc hl,de
        ret c
        ld a,1
        ld (ED_PH),a
        if V9K                  ; (om2) the V9990 edition: no picture of the V9958's to set up; the fade and the count are b5_wait's
        xor a
        ld (b5_fa),a
        ld h,a                  ; (ck7c) here and nowhere else: a new life at the boss point goes on with what is left of the wait
        ld l,a
        ld (b5_wt),hl
        jr b5v_lock
        else
        ld a,MQ_FADE
        ld (mus_q),a
        ld hl,0
        ld (B5Q_T),hl
        ld hl,B5J               ; (F10d3) the picture's state: no set-up step yet, no picture, no body in VRAM
        ld b,B5J_END-B5J
b5z0:
        ld (hl),0
        inc hl
        djnz b5z0
        ld hl,b5_lf
        ld b,9
b5z1:
        ld (hl),0FFh
        inc hl
        djnz b5z1
        ld a,B5_BR0
        ld (b5_br),a
        ld a,B5_BC0
        ld (b5_bc),a
        ld hl,(st_cam_max)      ; (the V9958's ring left of the view given up, as the crane's)
        srl h
        rr l
        srl h
        rr l
        srl h
        rr l
        srl h
        rr l
        dec l
        ld a,l
        ld (col_lo),a
        jr b5v_lock
        endif
b5v_on:
        cp 3
        jr nz,b5v_lock
        ld a,0Fh                ; (the clear: the locks still; the picture goes on)
        ld hl,cam_blk
        or (hl)
        ld (hl),a
        if V9K == 0
        call b5_pic
        endif
        jp clear_far2
b5v_lock:
        ld a,0Fh                ; every lock
        ld hl,cam_blk
        or (hl)
        ld (hl),a
        if V9K
        call b5_wait
        endif
        ld hl,(B5Q_T)
        inc hl
        ld (B5Q_T),hl
        if V9K == 0
        ld a,(b5_set)           ; (F10d3) the boss waits for its set-up (the crane's way)
        cp 4
        jr z,b5v_set
        call b5_load
        ld hl,(B5Q_T)
        ld de,63
        or a
        sbc hl,de
        ret c
        ld hl,62
        ld (B5Q_T),hl
        ret
b5v_set:
        call b5v_t
        jp b5_pic
        endif
b5v_t:
        ld hl,(B5Q_T)
        ld de,63
        or a
        sbc hl,de
        ret c
        jp nz,b5_fight
        ld a,2                  ; T + 63: the boss tune and boss5_spawn (its first tick T + 64)
        ld (ED_PH),a
        ld (mus_q),a
        if V9K == 0
        ld hl,b5_e10            ; entry 10 the fight's 021
        call b5_pal
        endif
        ld a,B5_HP
        ld c,1
        call x_b5_init
        xor a
        ld (sp_q),a             ; (FIX35, the crew's rule of maps 2-4: msx/boss4.asm, msx/crane.asm) the street's enemies
        ld (sp_q+SPQ_LEN),a     ; still waiting for a sprite slot never come into the fight: the arcade spawned them at
        ld (b5_ph),a            ; their triggers, long gone by now (test138's lab: a $2B of x 527-575 came at T + 69)
        ld (b5_cool),a
        ld (b5_fl),a
        ld (b5_gt),a
        inc a
        ld (b_on),a             ; (hud_enemy_init: the bar, its cell the energy >> 3)
        ld a,(b5_bst)
        ld (b_step),a
        ld a,(b5_hp)
        ld (b_hp),a
        ret
        if V9K
; (om5, ck7c) The boss's wait in map 1's order (msx/ed209.asm et_wait, msx/far25.asm kr_wait): the round's tune plays on while a record still
; waits to come in (W7_N, msx/v9k/v9gate7.asm), but B5_WTM ticks from the point on at the most, his lives and deaths among them: those up on
; the walls stay till they are shot, so for a player who stands still or shoots straight ahead the queue never ends. Then the tune's fade,
; the arcade's 63 ticks, the boss with his tune, who is made B5_WTM + 63 ticks after the point at the latest. Who waits still is asked on
; during his fight (msx/v9k/v9gate5.asm s5put) and comes in as there is room, till he has B5_LAST left (b5_fight). Nobody waits at T: the
; arcade's ticks (T counts 0: MAME n7n, T 1515, he is made at 1578)
b5_wait:
        ld a,(b5_fa)
        or a
        ret nz
        ld hl,0FFFFh
        ld (B5Q_T),hl
        ld a,(W7_N)
        or a
        jr z,b5wt1
        ld hl,(b5_wt)
        ld de,B5_WTM
        or a
        sbc hl,de
        add hl,de               ; (CY kept: HL was less)
        inc hl
        ld (b5_wt),hl
        ret c
b5wt1:  ld a,1
        ld (b5_fa),a
        ld a,MQ_FADE
        ld (mus_q),a
        ret
        endif
b5_fight:
        ld hl,b5_fl
        ld a,(hl)
        or a
        jr z,b5g0
        dec (hl)
b5g0:
        ld a,(b5_die)
        or a
        jr nz,b5f_die
        call x_b5_tick          ; its logic and its voice
        call b5_hits
        ld a,(b5_hp)
        if V9K                  ; (ck7c) nobody comes in at or after his death (the user's rule): with so little left that one hit of weapon 3
        cp B5_LAST+1            ; ends him the queue is closed for good, and no record is read any more. Whoever was let in before that is on the
        jr nc,b5g1              ; window by then
        xor a
        ld (W7_N),a
        ld a,(st_sn)
        ld (sp_idx),a
b5g1:   ld a,(b5_hp)
        endif
        or a
        ret nz
        ld (t_run),a            ; the kill: the clock stopped, proj_clear, its points, the script's first pair
        call b5_pjclr           ; (FIX35: one routine for both, the room for x_b5_wo)
        ld de,04000h
        call score_de
        jp x_b5_tick
b5f_die:
        inc a
        jp nz,x_b5_tick         ; (its death script)
        ld hl,b5_gt             ; (gone) stage_clear_go 5 ticks after
        inc (hl)
        ld a,(hl)
        cp 5
        ret c
b5_end:                         ; the clear (msx/crane.asm cr_end's): the clock stopped, the music, the jingle's sequence
        ld a,(ED_PH)
        cp 3
        ret z
        if V9K == 0
        ld hl,b5_e10+2*B5_NG    ; entry 10 the map's own again
        call b5_pal
        endif
        call b5_pjclr           ; (FIX35: one routine for both, the room for x_b5_wo)
        ld a,3
        ld (ED_PH),a
        ld a,MQ_STOP
        ld (mus_q),a
        ld a,1
        call sfx
        xor a
        ld (b_on),a
        ld (t_run),a
        ld (clr_ev),a
        ld h,a
        ld l,a
        ld (clr_vt),hl
        ld a,(vbl_count)
        ld (clr_vl),a
        ld a,0FFh
        ld (h_e),a
        ret

b5_pal:                         ; HL -> entry 10 under each grade: into PAL_RAM's grades (the VBL writes entries 8-15
        ld de,PAL_RAM+20        ; from pal_base each frame: a one-off write to the VDP would be lost)
        ld a,B5_NG
b5pl0:
        ldi
        ldi
        ex de,hl
        ld bc,30
        add hl,bc
        ex de,hl
        dec a
        jr nz,b5pl0
        ret
B5_NG:     equ 3                ; the grades (tools/msxgrade.py GRADES: PAL_RAM's 32 bytes each)
b5_e10:                         ; entry 10 under each grade (tools/msxgrade.py grade_pal): the fight's 021, then map 5's
        db 01h,02h, 01h,03h, 01h,03h    ; own 015 (tools/m27.py PALETTES[5]; tools/msxboss5.py GREEN)
        db 05h,01h, 06h,01h, 07h,01h

        if DIFF = 0             ; (energy_by_difficulty $5E18, class 2: 20, 40, 40, 60; DIFF 0-3 Easy-Hardest)
B5_HP:     equ 20
        endif
        if DIFF = 1
B5_HP:     equ 40
        endif
        if DIFF = 2
B5_HP:     equ 40
        endif
        if DIFF = 3
B5_HP:     equ 60
        endif

; --- its hits (obj_step3-5) with its own boxes at 80 % (V9K: the arcade's own; F10d3, V by REA: obj_step2 reads hit_boxes $D334 at (type - 1)
; x 4 and the frame's (+$12 - 1) long; $2D's entry is ED-209's $D71A: $D73A frames 1/5, $D74C 2/6, $D75E 3/4/7/8; its
; touch table $CCD0's is ED-209's $D176: $D196, $D1B0, $D1CA, $D1EC by frame 1-4 and 5-8; a list's first word is its
; boxes less 1): his shots on its head and body (1 a shot, weapon 2's 4, weapon 3's 12; sound $1D), his punch on
; its body (4, sound $0B, once a punch: walk1's kill at 1479 was a punch), its touch (his loss 10, knock-back 32 px,
; its loss 1, 24 ticks apart, not while he is knocked back); a hit flashes it 2 ticks (b5_fl, for its picture)
b5_hits:
        call b5_hbx
        ld b,2
b5h1:
        push bc
        push hl
        call b5_boxb
        call b5_hshot
        jr z,b5h3
        cp 4
        jr z,b5h2
        cp 12
        jr z,b5h2
        if V9K == 0             ; (om5: his shots on it make no sound: sound_class $4C90 + $2D is 0, ED-209's is 2; MAME: 21 recordings)
        ld a,01Dh
        call sfx
        endif
        ld a,1
b5h2:
        call b5_damage
        ld a,(b5_hp)
        or a
        jr nz,b5h3
        pop hl
        pop bc
        ret
b5h3:
        pop hl
        pop bc
        inc hl
        inc hl
        inc hl
        inc hl
        djnz b5h1
        ld a,(r_f236)           ; his punch (obj_step4)
        bit 1,a
        jr z,b5p_no
        ld a,(r_state)
        cp 2
        jr nc,b5p_no
        ld a,(r_aim)
        or a
        jr z,b5p_no
        call fist_box
        call b5_hbx
        ld de,4
        add hl,de
        call b5_boxb
        call box_hit
        jr z,b5_touch
        ld a,(b5_ph)
        or a
        jr nz,b5_touch
        inc a
        ld (b5_ph),a
        ld a,00Bh
        call sfx
        ld a,4
        call b5_damage
        ld a,(b5_hp)
        or a
        ret z
        jr b5_touch
b5p_no:
        xor a
        ld (b5_ph),a
b5_touch:
        ld a,(r_seq)
        and 3
        ret nz
        ld a,(r_state)
        cp 4
        ret z
        if V9K == 0             ; (om5: obj_step5 $562C asks for his state 4 alone)
        cp 6
        ret z
        endif
        ld a,(b5_cool)
        or a
        jr z,b5t1
        dec a
        ld (b5_cool),a
        ret
b5t1:
        call robo_body
        call b5_fg
        ld e,a
        ld d,0
        ld hl,b5_tchi
        add hl,de
        ld e,(hl)
        ld hl,b5_tch
        add hl,de
        ld b,(hl)
        inc hl
b5t2:
        push bc
        push hl
        ld c,0
        call b5_boxc
        call box_hit
        pop hl
        pop bc
        jr nz,b5t3
        inc hl
        inc hl
        inc hl
        inc hl
        djnz b5t2
        ret
b5t3:
        ld a,24
        ld (b5_cool),a
        ld a,10*DAMAGE_X
        call robo_loss
        ld hl,(b5_x)
        ld (r_kfrom),hl
        ld a,32
        ld (r_knock),a
        ld a,1
b5_damage:                      ; A = the loss: its energy less it (the bar reads b_hp), its flash 2 ticks
        ld c,a
        ld a,(b5_hp)
        or a
        ret z
        sub c
        jr nc,b5dm1
        xor a
b5dm1:
        ld (b5_hp),a
        ld (b_hp),a
        ld a,2
        ld (b5_fl),a
        ret
b5_hshot:                       ; bx_b: his shots on it (msx/crane.asm cn_shot's: weapon 2's once-through mark, slot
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
b5_boxb:                        ; HL -> a box (dx facing right, dy, half w, h): bx_b at its x, y
        ld c,0
b5_boxc:                        ; (C added to its dy)
        ld a,(hl)
        ld e,a
        ld a,(b5_face)
        or a
        ld a,e
        jr z,b5bb1
        neg
b5bb1:
        ld e,a
        rla
        sbc a,a
        ld d,a
        push hl
        ld hl,(b5_x)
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
        ld hl,(b5_y)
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
b5_fg:                          ; A = its frame's group 0-3 (frames 1/5, 2/6, 3/7, 4/8; frame 0 as 1)
        ld a,(b5_f)
        dec a
        jp p,b5fg1
        xor a
b5fg1:
        and 3
        ret
b5_hbx:                         ; HL -> its frame's head and body boxes (b5_bhd's group: 3 and 4 share $D75E)
        call b5_fg
        cp 3
        jr c,b5hx1
        dec a
b5hx1:
        rlca
        rlca
        rlca
        ld e,a
        ld d,0
        ld hl,b5_bhd
        add hl,de
        ret
        if V9K
b5_bhd:                         ; its head and body by frame group ($D73A, $D74C, $D75E): dx, dy, half w, h
        db 3,-86,16,12, 7,-74,20,16
        db 3,-89,16,12, 7,-77,20,16
        db 3,-92,16,12, 7,-80,20,16
b5_tchi:                        ; its touch list's offset by frame group
        db 0,13,26,43
b5_tch:                         ; its touch by frame group ($D196, $D1B0, $D1CA, $D1EC): boxes, then dx, dy, half w, h each
        db 3, 8,-12,36,12, -16,-48,12,48, 0,-84,24,12
        db 3, 0,12,36,12, -32,-48,16,48, -8,-84,32,12
        db 4, 8,-8,8,8, -8,-24,8,16, -20,-64,12,16, 4,-88,20,12
        db 4, -4,-24,12,24, 0,-28,24,12, -12,-48,12,32, 4,-88,20,12
        else
b5_bhd:                         ; its head and body by frame group ($D73A, $D74C, $D75E at 80 %): dx, dy, half w, h
        db 2,-69,13,10, 6,-59,16,13
        db 2,-71,13,10, 6,-62,16,13
        db 2,-74,13,10, 6,-64,16,13
b5_tchi:                        ; its touch list's offset by frame group
        db 0,13,26,43
b5_tch:                         ; its touch by frame group ($D196, $D1B0, $D1CA, $D1EC at 80 %): boxes, then dx, dy,
        db 3, 6,-10,29,10, -13,-38,10,38, 0,-67,19,10              ; half w, h each
        db 3, 0,10,29,10, -26,-38,13,38, -6,-67,26,10
        db 4, 6,-6,6,6, -6,-19,6,13, -16,-51,10,13, 3,-70,16,10
        db 4, -3,-19,10,19, 0,-22,19,10, -10,-38,10,26, 3,-70,16,10
        endif

; --- (F10d3) its picture: boss4's and the crane's page-flip job (msx/boss4.asm, msx/crane.asm), for one body.
; The set-up (from the boss point; the spawn waits for it): the band behind it (map rows 8-13, columns 82-95: page lines
; 128-223, x 32-255) from the tile cache into the free page (b5_tile), its x B5_BAND_X-255 of lines B5_TOP-223 copied to
; page 2's lines B5_BAND_L on (b5_home); every tile slot of page 2's rows 4-15 held empty (b5_hold: the band and the
; strips live there); the page shown copied onto the other one (lines 34-233) and the two pages on (vf_on).
; The bodies (tools/msxboss5.py: BS5's strips of 8 lines and their homes in page 2 and pages 0-1's lines 0-31 and
; 246-253, never the HUD's 234-245; boss5_tab.inc): one facing's 8 in VRAM, a
; turn's body loaded first (b5_ldr: B5_CHUNK bytes a tick, the left facing a line read backwards with its nibbles
; swapped); a picture waits while its body is not in VRAM (the page shown keeps the last one).
; The picture (b5_want, then its job b5_feed): the union of its box on both pages and the new one (lines B5_TOP-223:
; every body's) restored from the band on the hidden page (HMMM), the body's strips drawn there (LMMM TIMP; its hit's
; flash every opaque pixel 15: TNOT then TOR), then the other objects' rectangles copied from the page shown outside the
; union (vf_sync), item D's boxes in it repaired (x_pv_fix), and the flip.
B5J:       equ tc_slot+384      ; (tiles 384-447: none of map 5's 331, as B5O's)
b5_r0:     equ B5J              ; page 0's picture: x (word, 0 none), body 1-8, facing, flash (tools/checkframe.py)
b5_r1:     equ B5J+5            ; page 1's
b5_rj:     equ B5J+10           ; the job's
b5_ux:     equ B5J+15           ; the union: page x, width (b5_want: its last x)
b5_uw:     equ B5J+16
b5_jk:     equ B5J+17           ; the job's next strip, its last + 1, the flash's second pass due
b5_jn:     equ B5J+18
b5_jf:     equ B5J+19
b5_set:    equ B5J+20           ; the set-up: 0 the band's tiles, 1 its home, 2 the slots held, 3 the pages, 4 done
b5_br:     equ B5J+21           ; the band's next map row and column
b5_bc:     equ B5J+22
b5_bud:    equ B5J+23           ; word: the loader's bytes left this tick
b5_lf:     equ B5J+25           ; 8: the facing each body's home holds (0 right, 1 left, FFh none or under way)
b5_lb:     equ B5J+33           ; the body being loaded (FFh none), its facing, its strip, past its last, its line
b5_lfc:    equ B5J+34
b5_ls:     equ B5J+35
b5_le:     equ B5J+36
b5_ll:     equ B5J+37
B5J_END:   equ B5J+38
        if B5J_END > B5O
        error "msx/boss5.asm: the picture's state over B5O"
        endif
B5_CAMX:   equ 1536             ; the view's first world x at the boss point (maps.json: camera x 256-1536)
B5_FEET:   equ B5_Y-256         ; its feet's page line (223)
B5_TOP:    equ B5_FEET+B5_BOX_DY ; every body's lines: 130-223
B5_LINES:  equ B5_BOX_H
B5_R23:    equ VIEW_Y           ; the play field: page lines 34-233
B5_BAND_X: equ 44               ; the band: page x 44-255 (its least x 1632 - 50 - 1536 = 46)
B5_BAND_L: equ 576              ; its home: page 2's lines 576-669 (tools/msxboss5.py HOMES5)
        if b5_set != B5Q_SET        ; (F12c36: msx/equ.inc's copies for msx/mcell_far.asm x_sdb19)
        error "msx/boss5.asm: b5_set is not msx/equ.inc's B5Q_SET"
        endif
        if B5_TOP != B5Q_TOP
        error "msx/boss5.asm: B5_TOP is not msx/equ.inc's B5Q_TOP"
        endif
        if B5_BAND_X != B5Q_X
        error "msx/boss5.asm: B5_BAND_X is not msx/equ.inc's B5Q_X"
        endif
        if B5_BAND_L != B5Q_L
        error "msx/boss5.asm: B5_BAND_L is not msx/equ.inc's B5Q_L"
        endif
B5_BR0:    equ 8                ; its map rows (world y 384-479) and columns (page x 32-255)
B5_BR1:    equ 13
B5_BC0:    equ (B5_CAMX-256)/16+2
B5_CHUNK:  equ 768              ; the bytes loaded a tick

b5_pic:                         ; the tick's part: the bodies' loads, then the picture wanted
        call b5_ldr
b5_want:
        ld a,(ex_job)
        or a
        ret nz
        ld a,(vf_on)
        or a
        ret z
        ld hl,0                 ; x: none before the spawn and once gone
        ld a,(ED_PH)
        cp 2
        jr c,bw1
        ld a,(b5_die)
        inc a
        jr z,bw1
        ld hl,(b5_x)
bw1:
        ld (b5_rj),hl
        xor a
        ld (b5_rj+2),a
        ld (b5_rj+3),a
        ld (b5_rj+4),a
        ld a,h
        or l
        jr z,bw3
        call b5_fb
        ld (b5_rj+2),a
        ld a,(b5_face)
        ld (b5_rj+3),a
        ld a,(b5_fl)
        or a
        jr z,bw2
        ld a,1
        ld (b5_rj+4),a
bw2:
        ld a,(b5_rj+2)          ; its body in VRAM in that facing? else not yet
        dec a
        ld e,a
        ld d,0
        ld hl,b5_lf
        add hl,de
        ld a,(b5_rj+3)
        cp (hl)
        ret nz
bw3:
        if RBV
        push ix
        push iy
        call rf_wk              ; (F10f4c) the robots' job records: a job when one differs from the page shown's
        ld a,FAR27_BANK         ; (BM3d) the bursts' poses for the job: NZ when one differs (msx/far27.asm bf_want)
        ld hl,bf_want27
        call fx_far
        pop iy
        pop ix
        jr nz,bw_go
        call rf_cmp
        jr nz,bw_go
        endif
        ld a,(d_page)           ; against the page shown's
        call b5_rec
        ld de,b5_rj
        ld b,5
bw4:
        ld a,(de)
        cp (hl)
        jr nz,bw_go
        inc hl
        inc de
        djnz bw4
        ret
bw_go:
        ld a,0FFh               ; the union: its least x (FFh none), its last x
        ld (b5_ux),a
        xor a
        ld (b5_uw),a
        ld hl,b5_r0
        call b5_ub
        ld hl,b5_r1
        call b5_ub
        ld hl,b5_rj
        call b5_ub
        if RBV
        jp rf_go                ; (F10f4c) the robots' unions too (msx/b5rob.inc)
        endif
        ld a,(b5_ux)
        inc a
        jr nz,bw5
        xor a                   ; (none in view on either page: both pages' records the job's)
        call b5_set1
        ld a,1
        jp b5_set1
bw5:
        ld a,(b5_ux)
        ld c,a
        ld (vf_ux),a
        ld a,(b5_uw)
        sub c
        inc a
        ld (b5_uw),a
        ld (vf_uw),a
        ld a,B5_TOP
        ld (vf_uy),a
        ld a,B5_LINES
        ld (vf_uh),a
        ld hl,(b5_rj)           ; its strips (none: none)
        ld a,h
        or l
        ld b,a
        jr z,bw6
        ld a,(b5_rj+2)
        dec a
        add a,a
        ld e,a
        ld d,0
        ld hl,b5_sb
        add hl,de
        ld a,(hl)
        inc hl
        ld b,(hl)
bw6:
        ld (b5_jk),a
        add a,b
        ld (b5_jn),a
        xor a
        ld (b5_jf),a
        inc a
        ld (vf_job),a
        ld (ex_job),a
        ret
b5_ub:                          ; HL -> a picture's record: its box (in view) into the union
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld a,d
        or e
        ret z
        inc hl
        inc hl
        ld a,(hl)
        ld hl,B5_BXR-B5_CAMX
        or a
        jr z,bub1
        ld hl,B5_BXL-B5_CAMX
bub1:
        add hl,de
        ld a,h
        or a
        ret nz                  ; (wholly right of the view)
        ld a,(b5_ux)
        cp l
        jr c,bub2
        ld a,l
        ld (b5_ux),a
bub2:
        ld a,l
        add a,B5_BOX_W-1
        jr nc,bub3
        ld a,255
bub3:
        ld hl,b5_uw
        cp (hl)
        ret c
        ld (hl),a
        ret
b5_rec:                         ; A = a page: HL -> its picture's record
        ld hl,b5_r0
        or a
        ret z
        ld hl,b5_r1
        ret
b5_set1:                        ; A = a page: its record the job's
        call b5_rec
        ex de,hl
        ld hl,b5_rj
        ld bc,5
        ldir
        ret
b5_fb:                          ; A = its body 1-8 (frame 0: 1)
        ld a,(b5_f)
        or a
        ret nz
        inc a
        ret

; the loader: B5_CHUNK bytes a tick of the body wanted first, then the others of its facing in its walk's order
b5_ldr:
        ld a,(b5_set)
        cp 4
        ret nz
        ld hl,B5_CHUNK
        ld (b5_bud),hl
bld0:
        ld a,(b5_lb)
        inc a
        jr nz,bld_line
        ld a,(ED_PH)            ; B = the body wanted (0-7), C = its facing (before the spawn: body 1 facing left)
        cp 2
        ld bc,1
        jr c,bld1
        ld a,(b5_f)
        or a
        jr z,bld1               ; (its first tick not run yet: body 1 facing left too)
        dec a
        ld b,a
        ld a,(b5_face)
        ld c,a
bld1:
        ld e,0
bldc:
        ld hl,b5_ord
        ld d,0
        add hl,de
        ld a,(hl)
        add a,b
        and 7
        ld l,a
        ld a,(ex_job)           ; (never the body the job is drawing: its steps 1-2)
        dec a
        cp 2
        jr nc,bldc1
        ld a,(b5_rj+2)
        dec a
        cp l
        jr z,bldc2
bldc1:
        ld h,0
        push de
        ld de,b5_lf
        add hl,de
        pop de
        ld a,(hl)
        cp c
        jr nz,bld_new
bldc2:
        inc e
        ld a,e
        cp 8
        jr c,bldc
        ret                     ; (the 8 in that facing)
bld_new:
        ld (hl),0FFh
        ld de,b5_lf
        or a
        sbc hl,de
        ld a,l
        ld (b5_lb),a
        ld a,c
        ld (b5_lfc),a
        ld a,l
        add a,a
        ld e,a
        ld d,0
        ld hl,b5_sb
        add hl,de
        ld a,(hl)
        ld (b5_ls),a
        inc hl
        add a,(hl)
        ld (b5_le),a
        xor a
        ld (b5_ll),a
bld_line:
        ld a,(b5_ls)
        ld hl,b5_le
        cp (hl)
        jr c,bld2
        ld a,(b5_lb)            ; (the body done)
        ld e,a
        ld d,0
        ld hl,b5_lf
        add hl,de
        ld a,(b5_lfc)
        ld (hl),a
        ld a,0FFh
        ld (b5_lb),a
        jp bld0
bld2:
        call b5_srec            ; IX -> the strip
        ld l,(ix+1)             ; its line's VRAM line
        ld h,(ix+2)
        ld a,(b5_ll)
        ld e,a
        ld d,0
        add hl,de
        ld a,l                  ; A16-A14: the line >> 7
        rla
        ld a,h
        rla
        push af
        ld a,l                  ; A13-A0: (line mod 128) x 128 + x / 2
        and 127
        srl a
        ld h,a
        ld a,(ix+0)
        rra
        ld l,a
        pop af
        call vram_ati
        ld a,(ix+3)             ; its bytes a line
        srl a
        ld e,a
        ld d,0
        ld hl,(b5_bud)
        or a
        sbc hl,de
        ld (b5_bud),hl
        ld l,(ix+8)             ; its line's bytes in BS5
        ld h,(ix+9)
        ld a,(b5_ll)
        or a
        jr z,bls1
bls0:
        add hl,de
        dec a
        jr nz,bls0
bls1:
        if V9K == 0             ; (jy2) the V9990 edition leaves BS5 out: its lines counted, nothing into the V9958
        ld a,h
        rlca
        rlca
        rlca
        and 7
        add a,BS5_BANK
        ld c,a
        ld a,h
        and 01Fh
        or 080h
        ld h,a
        ld a,(b5_lfc)
        or a
        jr z,bls2
        add hl,de               ; (the left facing: from its last byte back)
        dec hl
bls2:
        ld b,e
        ld a,(sh_8)
        push af
        ld a,c
        call map8
        ld c,VDP_DATA
        ld a,(b5_lfc)
        or a
        jr nz,bls3
        otir
        jr bls4
bls3:
        ld a,(hl)
        dec hl
        rrca
        rrca
        rrca
        rrca
        out (c),a
        djnz bls3
bls4:
        pop af
        call map8
        endif
        ld hl,b5_ll             ; its next line
        inc (hl)
        ld a,(hl)
        cp (ix+4)
        jr c,bld5
        ld (hl),0
        ld hl,b5_ls
        inc (hl)
bld5:
        ld hl,(b5_bud)
        bit 7,h
        ret nz
        ld a,h
        or l
        ret z
        jp bld_line
b5_srec:                        ; IX -> strip b5_ls's record
        ld a,(b5_ls)
b5_sx:                          ; IX -> strip A's record (B5_SL 10 bytes)
        ld l,a
        ld h,0
        add hl,hl
        ld e,l
        ld d,h
        add hl,hl
        add hl,hl
        add hl,de
        ld de,b5_st
        add hl,de
        push hl
        pop ix
        ret
b5_ord: db 0,1,7,2,6,3,5,4      ; the loads' order from the body wanted

; the set-up's steps from the tick: a job step a call (ex_job 20-22), the slots held by the CPU
b5_load:
        ld a,(b5_set)
        or a
        jr z,bl_bg
        cp 2
        jr z,b5_hold
        ld a,(ex_job)
        or a
        ret nz
        ld a,(b5_set)
        cp 3
        ld a,22
        jr z,bl_go
        ld a,(BKR)              ; (1) no street actor holding its home nor a drum in flight (boss4's b4_load)
        ld hl,DF_ANY
        or (hl)
        jr z,blw1
        ld a,(DF_ANY)
        or a
        ret nz
        ld a,(sl_blk)
        or a
        ret z
        ld hl,(sl_blk+2)
        ld de,(cam_x)
        or a
        sbc hl,de
        ld de,256
        sbc hl,de
        jr c,bleev
        ld a,h
        or a
        ret z
bleev:
        xor a
        ld (sl_blk),a
        ret
blw1:
        ld a,vqm10-FAR_AT       ; (the movers waiting dropped: msx/van.asm's vq_mover, FAR10's)
        call f10c
        ret c
        ld a,21
        jr bl_go
bl_bg:                          ; (0) once the play field's work is over
        ld a,(ex_job)
        or a
        ret nz
        ld a,(cj_row)
        cp CJ_END
        ret c
        ld a,(rj_on)
        or a
        ret nz
        ld a,(cr_jk)
        or a
        ret nz
        ld a,(cam_rem)
        or a
        ret nz
        ld a,(is9958)
        or a
        jr nz,bl0
        ld a,(b_state)
        dec a
        cp 2
        ret c
bl0:
        ld a,20
bl_go:
        ld (ex_job),a
        ret
b5_hold:                        ; (2) page 2's rows 4-15 (slots 64-254): held (tc_ref 2) and empty
        ld c,64
bh1:
        ld b,0
        ld hl,tc_ref
        add hl,bc
        ld (hl),2
        ld hl,tc_tile
        add hl,bc
        add hl,bc
        ld e,(hl)
        ld (hl),0FFh
        inc hl
        ld d,(hl)
        ld (hl),0FFh
        ld a,d
        and e
        inc a
        jr z,bh2
        ld hl,tc_slot
        add hl,de
        ld (hl),0FFh
bh2:
        inc c
        ld a,c
        cp TC_SLOTS
        jr c,bh1
        ld a,3
        ld (b5_set),a
        ret

; --- its job's steps (bb_call from msx/ed209.asm x_ed_feed, A = ex_job; the VDP idle): 1 the union from the band,
; 2 a strip a call, 3 the sync, item D's, the flip (from feed_step only); 20-22 the set-up's
x_b5_feed:
        if RBV
        ld c,a                  ; (F10f4c) rf_pmp: 1 when the pump calls; steps 4-5 from the pump too (a tile no
        ld hl,2                 ; slot holds waits for feed_step: msx/b5rob.inc rf_rest)
        add hl,sp
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld hl,pmp_fed
        or a
        sbc hl,de
        ld a,0
        jr nz,xbfp
        inc a
xbfp:
        ld (rf_pmp),a
        ld b,a
        ld a,c
        cp 4
        jr z,xbf1
        cp 5
        jr z,xbf1
        cp 3
        jr c,xbf1
        dec b
        ret z
        else
        cp 3
        jr c,xbf1
        ld hl,2                 ; (bb_call's caller's return: the pump's, pmp_fed, or feed_step's)
        add hl,sp
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld hl,pmp_fed
        or a
        sbc hl,de
        ret z
        endif
xbf1:
        push ix
        push iy
        call xbf0
        pop iy
        pop ix
        ret
xbf0:
        cp 20
        jp nc,b5_sjob
        dec a
        jr z,bf1
        dec a
        jr z,bf2
        dec a
        jp z,bf3
        if RBV
        dec a
        jp z,rf_rest            ; (F10f4c) 4 the robots' unions, 5 their strips
        dec a
        jp z,rf_draw
        dec a
        jp z,rf_bdr             ; (BM3d) 6 the bursts' poses
        endif
        ret
bf1:                            ; HMMM the band -> the hidden page, once the last flip is shown
        ld a,(vf_win)
        or a
        ret nz
        if RBV
        xor a                   ; (F10f4c) then the robots' unions (4); $2D left out: no band copy
        ld (rf_jr),a
        dec a
        ld (rf_cr),a
        ld a,4
        ld (ex_job),a
        ld a,(b5_ux)
        inc a
        ret z
        else
        ld a,2
        ld (ex_job),a
        endif
        ld a,(b5_ux)
        ld (cmd_p),a
        ld (cmd_p+4),a
        ld a,B5_BAND_L&255
        ld (cmd_p+2),a
        ld a,B5_BAND_L/256
        ld (cmd_p+3),a
        ld a,B5_TOP
        ld (cmd_p+6),a
        call vf_hp
        ld (cmd_p+7),a
        ld a,(b5_uw)
        ld (cmd_p+8),a
        ld a,B5_LINES
        ld (cmd_p+10),a
        ld a,0D0h
        jp b5_go
bf2:                            ; a strip: LMMM from its home onto the hidden page, cut at the page's right
        ld a,(b5_jk)
        ld hl,b5_jn
        cp (hl)
        jr c,bf2a
        ld a,3
        ld (ex_job),a
        ret
bf2a:
        call b5_sx
        ld c,(ix+5)
        ld a,(b5_rj+3)
        or a
        jr z,bf2b
        ld c,(ix+6)
bf2b:
        ld a,c
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld hl,(b5_rj)
        add hl,de
        ld de,-B5_CAMX
        add hl,de
        ld a,h
        or a
        jr z,bf2c
        ld hl,b5_jk             ; (out of the page: none of it)
        inc (hl)
        jr bf2
bf2c:
        ld a,l
        ld (cmd_p+4),a
        ld b,(ix+3)
        add a,b
        jr nc,bf2d
        jr z,bf2d
        ld a,l
        neg
        ld b,a
bf2d:
        ld a,b
        ld (cmd_p+8),a
        ld a,(ix+0)
        ld (cmd_p),a
        ld a,(ix+1)
        ld (cmd_p+2),a
        ld a,(ix+2)
        ld (cmd_p+3),a
        ld a,(ix+4)
        ld (cmd_p+10),a
        ld a,(ix+7)
        add a,B5_FEET
        ld (cmd_p+6),a
        call vf_hp
        ld (cmd_p+7),a
        ld a,(b5_rj+4)
        or a
        ld a,098h               ; LMMM TIMP
        jr z,bf2n
        ld hl,b5_jf             ; (the flash: TNOT, then TOR)
        ld a,(hl)
        xor 1
        ld (hl),a
        ld a,09Ch
        jr nz,b5_go
        ld a,09Ah
bf2n:
        ld hl,b5_jk
        inc (hl)
b5_go:                          ; A = the command; cmd_p's SX, SY, DX, DY (words but DX's), NX, NY's low bytes set
        ld (cmd_p+14),a
        xor a
        ld (cmd_p+9),a
b5_go9:
        xor a
        ld (cmd_p+1),a
        ld (cmd_p+5),a
        ld (cmd_p+11),a
        ld (cmd_p+12),a
        ld (cmd_p+13),a
        inc a
        ld (vf_own),a
        ld hl,cmd_p
        call vdp_cmd_go
        xor a
        ld (vf_own),a
        ret
bf3:                            ; the sync, item D's boxes, the flip
        ld a,(pv_due)
        and 010h
        ret nz
        ld a,(fo_busy)
        or a
        ret nz
        ld a,1
        ld (vf_own),a
        call vf_sync
        xor a
        ld (vf_own),a
        call vdp_wait
        call b5_dfix
        call vf_hp
        push af
        call b5_set1
        if RBV
        pop af
        push af
        call rf_flip            ; (F10f4c) the robots' records of that page, the counters
        endif
        pop bc
        ld a,b
        rrca
        rrca
        rrca
        ld c,a
        di
        ld a,(cur_a)
        and 0DFh
        or c
        ld (cur_a),a
        ld a,(nx_a)
        and 0DFh
        or c
        ld (nx_a),a
        ld a,b
        ld (d_page),a
        ld a,1
        ld (vf_win),a
        ei
        xor a
        ld (vf_dn),a
        ld (ex_job),a
        ld (vf_job),a
        ret
b5_dfix:                        ; item D's boxes in the union repaired (x_pv_fix: last_cmd an HMMM of the union, the
        if RBV
        ld a,FAR23_BANK         ; (RD5c) in every union of the job, $2D's and each robot's: msx/rbf23.inc x_rf_dfix
        ld hl,rf_dfix23         ; (F10f4c's repaired $2D's only: the turbo R's glitches in m5j, rd5c.md)
        jp fx_far
        else
        ld a,(pv_due)           ; hidden page onto itself, never issued)
        rla
        ret nc
        ld a,(b5_ux)
        ld (last_cmd),a
        ld (last_cmd+4),a
        ld a,B5_TOP
        ld (last_cmd+2),a
        ld (last_cmd+6),a
        call vf_hp
        ld (last_cmd+3),a
        ld (last_cmd+7),a
        ld a,(b5_uw)
        ld (last_cmd+8),a
        ld a,B5_LINES
        ld (last_cmd+10),a
        xor a
        ld (last_cmd+1),a
        ld (last_cmd+5),a
        ld (last_cmd+9),a
        ld (last_cmd+11),a
        ld (last_cmd+12),a
        ld (last_cmd+13),a
        ld a,0D0h
        ld (last_cmd+14),a
        ld hl,(last_cmd+6)
        ld (pv_dy0),hl
        ld hl,pv_due
        set 5,(hl)
        ld a,(sh_8)
        push af
        ld hl,pv_fix4
        call f4_keep
        pop af
        call map8
        ld hl,pv_due
        res 5,(hl)
        jp vdp_wait
        endif
vf_sync:                        ; each rectangle of VF_DL, less the union: HMMM the page shown -> the hidden page
        ld a,(vf_dn)            ; (msx/boss4.asm's, view lines: the page line - 34)
        or a
        ret z
        cp VF_DN+1
        jr c,vs0
        ld a,VF_DN
vs0:
        ld b,a
        ld hl,VF_DL
vs1:
        push bc
        ld b,(hl)
        inc hl
        ld c,(hl)
        inc hl
        ld a,(hl)
        sub B5_R23
        ld d,a
        inc hl
        ld a,(hl)
        sub B5_R23
        ld e,a
        inc hl
        push hl
        ld a,d
        cp 200
        jr c,vs1a
        ld a,e
        cp 200
        jr nc,vs2
        ld d,0
        jr vs1b
vs1a:
        ld a,e
        cp 200
        jr c,vs1b
        ld e,199
vs1b:
        ld a,e
        cp d
        jr nc,vs1c
        push bc
        push de
        ld e,199
        call vs_rect
        pop de
        pop bc
        ld d,0
vs1c:
        call vs_rect
vs2:
        pop hl
        pop bc
        djnz vs1
        ret
vs_rect:                        ; B, C, D, E (view lines): its parts above, below, left and right of the union
        if RBV
        jp rf_vsr               ; (F10f4c) outside every union (msx/b5rob.inc)
        else
        ld h,B5_TOP-B5_R23
        ld a,d
        cp h
        jr nc,vsr1
        push de
        ld a,h
        dec a
        cp e
        jr nc,vsr0
        ld e,a
vsr0:
        call vs_part
        pop de
vsr1:
        ld l,B5_TOP-B5_R23+B5_LINES
        ld a,e
        cp l
        jr c,vsr2
        push de
        ld a,d
        cp l
        jr nc,vsr1a
        ld d,l
vsr1a:
        call vs_part
        pop de
vsr2:
        ld a,d
        cp h
        jr nc,vsr3
        ld d,h
vsr3:
        ld a,l
        dec a
        cp e
        jr nc,vsr4
        ld e,a
vsr4:
        ld a,e
        cp d
        ret c
        ld a,(b5_ux)
        ld h,a
        ld a,b
        cp h
        jr nc,vsr5
        push bc
        ld a,h
        dec a
        cp c
        jr nc,vsr4a
        ld c,a
vsr4a:
        call vs_part
        pop bc
vsr5:
        ld a,(b5_uw)
        add a,h
        ret c
        ld h,a
        ld a,c
        cp h
        ret c
        ld a,b
        cp h
        jr nc,vs_part
        ld b,h
        endif
vs_part:                        ; B, C, D, E (view lines): HMMM the page shown -> the hidden page; BC, DE, HL kept
        ld a,c
        cp b
        ret c
        ld a,e
        cp d
        ret c
        push bc
        push de
        push hl
        ld a,b
        ld (cmd_p),a
        ld (cmd_p+4),a
        ld a,d
        add a,B5_R23
        ld (cmd_p+2),a
        ld (cmd_p+6),a
        ld a,(d_page)
        ld (cmd_p+3),a
        xor 1
        ld (cmd_p+7),a
        ld a,c
        sub b
        inc a
        ld (cmd_p+8),a
        ld a,e
        sub d
        inc a
        ld (cmd_p+10),a
        call vdp_wait
        ld a,0D0h
        call b5_go
        pop hl
        pop de
        pop bc
        ret
vf_hp:                          ; A = the hidden page
        ld a,(d_page)
        xor 1
        ret
b5_fp:                          ; A = the set-up's free page: the V9958's ring half not shown (the camera at 1280:
        ld a,(is9958)           ; page 0, msx/crane.asm vn_fp), the V9938's page not shown
        or a
        jr z,vf_hp
        ld a,(cam_x+1)
        cpl
        and 1
        ret

b5_sjob:                        ; A = ex_job, 20 on: the set-up's steps
        cp 21
        jp c,b5_tile
        jp z,b5_home
        ld a,(is9958)           ; (22) the page shown onto the other one (lines 34-233), then the two pages on: the
        or a                    ; V9958's ring half shown at d_base the camera's x (msx/crane.asm vq_pages: page 1
        jr z,bp1                ; at the camera's 1280, R#26 32)
        ld hl,(cam_x)
        ld (d_base),hl
        ld a,h
        and 1
        ld (d_page),a
bp1:
        xor a
        ld (b_state),a
        ld (cmd_p),a
        ld (cmd_p+4),a
        ld (cmd_p+8),a
        ld (ex_job),a
        ld (vf_job),a
        ld (vf_dn),a
        ld hl,b5_r0
        ld b,10
bp2:
        ld (hl),a
        inc hl
        djnz bp2
        if RBV
        call rf_hand            ; (F10f4c) the slab job stopped, its pictures both pages' robots' records
        endif
        ld a,B5_R23
        ld (cmd_p+2),a
        ld (cmd_p+6),a
        ld a,PLAY_H
        ld (cmd_p+10),a
        ld a,(d_page)
        ld (cmd_p+3),a
        xor 1
        ld (cmd_p+7),a
        ld a,1
        ld (cmd_p+9),a          ; (NX 256)
        ld (vf_on),a            ; (from this command on, every copy onto both pages)
        ld a,4
        ld (b5_set),a
        ld a,0D0h
        ld (cmd_p+14),a
        jp b5_go9
b5_home:                        ; (21) HMMM the free page's band -> page 2's lines B5_BAND_L on
        call b5_fp
        ld (cmd_p+3),a
        ld a,B5_BAND_X
        ld (cmd_p),a
        ld (cmd_p+4),a
        ld a,B5_TOP
        ld (cmd_p+2),a
        ld a,B5_BAND_L&255
        ld (cmd_p+6),a
        ld a,B5_BAND_L/256
        ld (cmd_p+7),a
        ld a,256-B5_BAND_X
        ld (cmd_p+8),a
        ld a,B5_LINES
        ld (cmd_p+10),a
        xor a
        ld (ex_job),a
        ld a,2
        ld (b5_set),a
        ld a,0D0h
        jp b5_go
b5_tile:                        ; (20) the band's next cell into the free page from the tile cache (tc_get loads it
        ld a,(b5_br)            ; when no slot holds it: the VDP is idle here)
        cp B5_BR1+1
        jr c,bt1
        xor a
        ld (ex_job),a
        inc a
        ld (b5_set),a
        ret
bt1:
        ld a,(b5_bc)
        add a,a
        ld c,a
        ld b,0
        ld a,(b5_br)
        call map_word
        ld a,d
        and 1
        ld d,a
        call tc_get
        ld e,a
        and 15
        rlca
        rlca
        rlca
        rlca
        ld (cmd_p),a            ; SX = 16 (slot mod 16)
        ld a,e
        and 0F0h
        ld (cmd_p+2),a          ; SY = 512 + 16 (slot / 16)
        ld a,2
        ld (cmd_p+3),a
        ld a,(b5_bc)            ; DX = 16 (c - 80)
        sub (B5_CAMX-256)/16
        rlca
        rlca
        rlca
        rlca
        ld (cmd_p+4),a
        ld a,(b5_br)            ; DY = 16 r
        rlca
        rlca
        rlca
        rlca
        ld (cmd_p+6),a
        call b5_fp
        ld (cmd_p+7),a
        ld a,16
        ld (cmd_p+8),a
        ld (cmd_p+10),a
        ld hl,b5_bc
        inc (hl)
        ld a,(hl)
        cp B5_BC0+14
        jr c,bt2
        ld (hl),B5_BC0
        ld hl,b5_br
        inc (hl)
bt2:
        ld a,0D0h
        jp b5_go

        if RBV
        include "b5rob.inc"     ; (F10f4c) the dome robots in the fight
        endif
