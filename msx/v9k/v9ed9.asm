; msx/v9k/v9ed9.asm (FAR58, ot5, 2026-12-23): the end of round 9 (the code's map 7): ED-209 with the missile pod ($25, obj_25 $BA9C), its homing missiles
; ($26, obj_26 $C24C), the kidnapper ($27, obj_27 $C45C), the president ($28, obj_28 $C6CA) and the talk ($1AB68), by the arcade's own numbers and in its
; order. The MSX2 edition's are msx/ed25.asm, msx/kid27.asm and msx/kid27e.asm, at 80 %; their bytes in the RAM are the same (msx/e5_eq.inc, msx/kid27.inc).
; msx/v9k/v9part9.asm (FAR55, the map's boss bank) calls x9_tick once a tick, behind the camera's step.
;
; A TICK, as task_02 and task_19 have it: the voices by what the last tick left; the boss tune's wait; then the objects by their places in the arcade's
; table, each one's handler, its move, his shots on it, his fist, its touch, its death script: the kidnapper (0), the president (1), ED-209 (2), the
; missiles (4 on). tools/v9k/ot5/fight9.py holds all of it against eleven of MAME's recordings, tick by tick.
;
; THE TIMES. T is the boss point's tick. The two men stand there from the camera's x 464 on (their records, 73 and 74), T + 1 he drags the president off and
; ED-209 is made; T + 63 its tune, and the voices count from there. From its energy 0 (D) nothing stops: the clock runs, shots, bombs and missiles fly on.
; 32 explosions in 113 ticks, D + 118 it is gone, D + 123 the tune $39 and the camera his again. The clock stops when the kidnapper is gone, 29 ticks
; after his hit (G); G + 41 $4A, G + 65 $4C, G + 112 the president walks, until he is less than 48 px from him (B); B + 1 the talk's box, a letter a tick
; from B + 2, B + 238 the round is over: the ending's (msx/v9k/v9end.asm).

        include "main_labels.inc"
        include "v9k.inc"
        include "v9ram.inc"
        include "v9rjt.inc"
        include "v9ram4.inc"
        include "v9ram7.inc"
        include "../e5_eq.inc"
        include "../kid27.inc"
        include "v9ed9.inc"

        org FAR_AT
        jp x9_tick              ; FAR_AT+0
        jp av_arm               ; X58_ARM: every window's of rounds 4 to 9 (msx/v9k/v9shut4.asm)
        jp av_old               ; X58_OLD

x9_tick:
        ld a,(ED_PH)
        or a
        jr nz,e9_on
        ld a,(cam_x+1)          ; T: cam_x past 255 (msx/v9k/v9part9.asm m9_vt has put it at 259 in this very tick, all sides locked)
        or a
        jr nz,e9_t
        ld a,(cam_x)
        ld (e9_cx),a
        ld a,(k7_on)            ; the way there: the two men by their records, 73 and 74 (camera x 464)
        or a
        jp nz,k7_tick
        ld a,(e9_cx)
        cp 464-256
        ret c
        call k7_init
        jp k7_tick
e9_t:   xor a
        ld (ED_PH+2),a          ; (a crate's explosion, stepped in phase 0 alone, ends here: the arcade waits for nobody)
        ld (e5_on),a
        ld h,a
        ld l,a
        ld (E5Q_T),hl
        inc a
        ld (ED_PH),a
        ld a,(e9_cx)            ; (the arcade's camera comes over 511 two dots at a time: from 511 to 513, where he starts in this tick, or from 510 to
        cpl                     ;   512, where he waits for the next one: k7_a1)
        and 1
        ld (k7_n),a
        ld a,MQ_FADE
        call e9_tune
        jp k7_tick

e9_on:  cp 2
        jr c,e9_o1
        call e9_voice           ; (phase 2: its voices, by what the last tick left)
        jr e9_o2
e9_o1:  ld hl,E5Q_T             ; T + 63: its tune, and the voices' count from here
        inc (hl)
        ld a,(hl)
        cp 63
        jr c,e9_o2
        ld a,2
        ld (ED_PH),a
        call e9_tune
        xor a
        ld (e5_vc),a
e9_o2:  ld a,(e5_on)
        cp 2
        jr c,e9_o6
        ld a,1                  ; the ENEMY bar: from the tick after its first one on, by what the last tick left ($343A)
        ld (b_on),a
        ld a,(e5_hp)
        ld (b_hp),a
e9_o6:  ld a,(e5_on)            ; t02_map7's locks: every side while it is about, then the arcade's 4 alone (its state 5): the camera follows him to 768
        cp 4
        ld a,4
        jr z,e9_o3
        ld a,(cam_blk)
        or 15
e9_o3:  ld (cam_blk),a
        ld a,(e5_on)
        push af
        call k7_tick
        pop af
        or a                    ; (0: his action 2 comes with the next tick; nothing of ED-209's bytes holds anything yet)
        jr z,e9_end
        dec a
        jr nz,e9_o4
        call e5_new             ; (1: his action 2's first tick, in which he makes it, and its own first tick)
        ld a,1
e9_o4:  dec a
        call z,e5_run           ; (2)
        call m26_tick           ; its missiles, for as long as they fly
        ld a,(e5_on)
        cp 3
        jr nz,e9_end
        ld hl,e5_dn             ; it is gone: five ticks later tune $39 (the MSX's 9) and the camera, his again
        ld a,(hl)
        or a
        jr z,e9_o5
        dec (hl)
        jr nz,e9_end
        ld a,9
        call e9_tune
e9_o5:  ld a,(m9_shown)         ; (not before the picture of the run stands there: msx/v9k/v9part9.asm)
        cp 3
        jr nz,e9_end
        inc a
        ld (e5_on),a
        ld (cam_blk),a          ; (4)
e9_end: ld a,(k7_end)           ; the kidnapper is gone: the end's states 1 and 2, his holster, $4A and $4C, by msx/far2.asm x_ed_clr's events 0 to 2, as on
        or a                    ;   every map. FAR2's way back maps FAR at A000h: this call is the tick's last (fx_far's caller has its bank back)
        ret z
        ld a,(clr_ev)
        cp 3
        ret nc
        jp clear_far2

e9_tune:                        ; A = a request of the music: MQ_FADE, 2 ($38), 9 ($39)
        ld (mus_q),a
        ret

; ===== ED-209, $25
e5_new:                         ; spawn_25 ($C75E) and hud_enemy_init ($3418): (832, 479), energy 60, 60 >> 3 a cell of the bar
        ld hl,E5O
        ld b,E5_END-E5O
        xor a
e5n1:   ld (hl),a
        inc hl
        djnz e5n1
        ld hl,832
        ld (e5_x),hl
        ld hl,479
        ld (e5_y),hl
        ld a,60
        ld (e5_hp),a
        ld a,E5_BST
        ld (b_step),a
        ld a,1
        ld (e5_var),a
        inc a
        ld (e5_on),a
        ret

e5_run:                         ; its part of task_19: one whose energy is 0 has its death script alone, from the kill's own tick on
        ld hl,e5_ft
        call e5_flt
        call e5_flt
        ld hl,e5_fl             ; (+$2B, a hit's flash: that tick and the next)
        ld a,(hl)
        or a
        jr z,e5r1
        dec (hl)
e5r1:   ld a,(e5_hp)
        or a
        jr z,e5_death
        call e5_logic
        call e5_hits
        ld a,(e5_hp)
        or a
        ret nz
; --- the death script (obj_step6 $4DAA, $50BC): a pair a step, an explosion (kind 2, $25) at $5206's place from its feet, never mirrored, then t + 1
; ticks; after the 32nd it is gone. From the first on its body shows frame 1, its gun the last living frame's ($4F22 writes +$12 alone)
e5_death:
        ld a,(e5_die)
        or a
        jr nz,e5d0
        ld (e5_dw),a
        inc a
        ld (e5_die),a
        ld hl,e5_f
        ld a,(hl)
        ld (e5_lf),a
        ld (hl),1
e5d0:   ld hl,e5_dw
        ld a,(hl)
        or a
        jr z,e5d1
        dec (hl)
        ret
e5d1:   ld a,(e5_die)
        cp 33
        jr c,e5d2
        ld a,0FFh
        ld (e5_die),a
        ld a,3
        ld (e5_on),a
        ld a,6                  ; (this tick counted)
        ld (e5_dn),a
        ret
e5d2:   ld c,a                  ; C = the pair + 1
        inc a
        ld (e5_die),a
        ld b,0
        ld hl,e5_dtab-1
        add hl,bc
        ld a,(hl)
        ld (e5_dw),a
        ld hl,e5_boom-2
        add hl,bc
        add hl,bc
        ld c,(hl)
        inc hl
        ld b,(hl)
        xor a
        call e5_plc0
        call e9_ex
        ld a,025h
        jp sfx
e9_ex:  call ex_spawn           ; an explosion (this round's table of them: it asks for no sound). In the arcade its object stands behind its maker's and has its first
        ret nc                  ;   tick at once: picture 2 from the start, two ticks each to the 6th (msx/v9k/v9gate5.asm ex5_step: the crowd's begin with the 1st)
        dec hl
        dec hl
        dec hl
        dec hl
        ld (hl),2
        dec hl
        ld (hl),2
        ret
        if (EX4_T-1) | (EX4_X-2) | (EX4_Y-4)
        error "msx/v9k/v9ed9.asm: an explosion's bytes (msx/ram2.asm x4_exs)"
        endif
e5_dtab:                        ; $50BC's t by pair
        db 2,2,2,2,4,2,4,2,4,2,2,2,2,4,2,2,4,2,4,2,2,4,2,4,2,2,2,2,6,2,2,4
e5_boom:                        ; $5206 by pair: dx, dy
        db 0,16, 24,8, -24,8, 44,12, -44,12, 8,-4, -8,-4, 16,-24, -16,-24, 0,16, 24,8, -24,8, 44,12, -44,12, 0,-32, 16,-40
        db -16,-40, 8,-4, -8,-4, 0,-48, 20,-56, -20,-56, 16,-24, -16,-24, 0,-64, 12,-68, -12,-68, 28,-72, -28,-72, 0,-32, 16,-40, -16,-40

; --- alive: its actions ($BE94: $BABA, $BB22, $BE32), then the mover's stride
e5_logic:
        xor a
        ld (e5_vx),a
        ld a,(e5_act)
        or a
        jr nz,e5_walk
        ld a,(e5_tk)            ; 0: 48 ticks, facing left, gun frame 1
        or a
        jr nz,e5a1
        inc a
        ld (e5_f),a
        ld (e5_face),a
        ld (e5_gf),a
        ld a,48
e5a1:   dec a
        ld (e5_tk),a
        ret nz
        inc a
        ld (e5_act),a
        ret
e5_walk:                        ; 1 left, 2 right: 208 px from where it began, a stride every 5 ticks
        ld a,(e5_tk)
        or a
        jr nz,e5w1
        inc a
        ld (e5_tk),a
        ld hl,(e5_x)
        ld (e5_x0),hl
e5w1:   ld a,(e5_stop)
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
        xor a
        ld (e5_tk),a
        ret
e5w2:   ld hl,e5_str
        ld a,(hl)
        or a
        jr z,e5w3
        dec (hl)
        jr e5_attack
e5w3:   ld a,(e5_act)
        dec a
        ld a,-16
        jr z,e5w4
        ld a,16
e5w4:   ld (e5_vx),a
        call e5_stride
e5_attack:                      ; v25_attack ($BB84), then the mover
        call e5_gun
        call e5_stomp
        ld hl,(e5_x)
        call e5_addv
        ld (e5_x),hl
        ret
e5_addv:                        ; HL + this tick's stride (DE kept)
        push de
        ld a,(e5_vx)
        ld e,a
        rla
        sbc a,a
        ld d,a
        add hl,de
        pop de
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
e5s1:   dec (hl)
        jr nz,e5s2
        ld (hl),8
e5s2:   ld a,(hl)               ; its stomp ($B9BC): frames 1 and 5
        dec a
        and 3
        ret nz
        ld a,020h
        jp sfx

e5_gun:                         ; every 48 ticks: at 32 the aim, at 32, 28 and 24 a shell (type 5)
        ld hl,e5_gc
        ld a,(hl)
        or a
        jr nz,e5g1
        ld a,48
e5g1:   dec a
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
        ld a,(e5_gf)
        ld hl,e5_muzzle-2
        call e5_gunp
        ld a,(e5_dir)
        ld c,5
        call e5_shot
        ret nz                  ; (not made: past the view's edge, or the 20 places are taken)
        push ix                 ; its flash, for three ticks: one of two, the last shell's may stand yet by its spark (a shell every 4 ticks)
        pop hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld b,h
        ld hl,e5_ft
        ld a,(hl)
        or a
        jr z,e5f0
        inc hl
        inc hl
e5f0:   push hl
        inc hl
        ld (hl),b
        call e5_spk
        ld a,(hl)               ; (it may strike in this very tick)
        or a
        ld a,3
        jr z,e5f1
        or 80h
e5f1:   pop hl
        ld (hl),a
        ret
e5_flt: ld a,(hl)               ; HL -> a flash: a tick less, or as it stands while its shell is a spark (HL -> the next one)
        inc hl
        or a
        jr z,e5l4
        push hl
        call e5_spk
        jp m,e5l1
        dec a
        jr z,e5l2
        inc (hl)
        dec (hl)
        jr z,e5l2
        or 80h
        jr e5l2
e5l1:   ld a,(hl)
        or a
        jr z,e5l2
        res 2,l                 ; (a new life takes the shots away as they stand: no shell there, no spark)
        res 3,l
        ld a,(hl)
        or a
        jr nz,e5l3
e5l2:   pop hl
        push hl
        dec hl
        ld (hl),a
e5l3:   pop hl
e5l4:   inc hl
        ret
e5_spk: ld l,(hl)               ; HL -> a flash's second byte: -> the ticks of its shell's spark (S and Z kept)
        ld h,eb_tab/4096
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        set 2,l
        set 3,l
        ret

e5_shot:                        ; A = the direction, C = the type, HL = x, DE = y: eb_fire (its gates, its sound). Z: made, in the record IX
        ld ix,eb_tab            ; (the record that eb_fire will take: the first free one)
        push bc
        push de
        ld b,a
        ld de,EB_LEN
        ld a,EB_N
e5q1:   inc (ix+0)
        dec (ix+0)
        jr z,e5q2
        add ix,de
        dec a
        jr nz,e5q1
        pop de
        pop bc
        inc a                   ; (none)
        ret
e5q2:   ld a,b
        pop de
        pop bc
        push ix
        push bc
        call e5_quiet
        call eb_fire
        pop bc
        pop ix
        ld a,(ix+0)
        cp c
        ret

e5_quiet:                       ; (ots) In the arcade its shells $28 and its lob $14 sound beside its stomp $20, each on a voice of its own. Here the stomp had the one slot of the
        push af                 ; effects from one stomp to the next, and its guns were mute (5 of 82 shells heard, no lob). Its loud part is its first 0.27 s: with under
        ld a,(pcm_s+16)         ; 2C00h of its 341Ah samples left it keeps nobody out, and the shot asked for now takes the slot as any newer sound does (round 7's and round 8's
        cp 020h                 ; bosses stop theirs: msx/boss5.asm b5s4, msx/boss6l.asm b6s4; a stop here could end a missile's launch asked for in the same tick)
        jr nz,e5qx              ; (msx/sound.asm PS_CMD, the slot's last command; PS_LEFT's high byte; PS_PRI, as msx/v9k/v9boss8.asm b6_clr writes it. Every register kept)
        ld a,(pcm_s+6)
        cp 02Ch
        jr nc,e5qx
        xor a
        ld (pcm_s+14),a
e5qx:   pop af
        ret

e5_stomp:                       ; ($BC80) a stride onto frame 1 or 5: 24 ticks' stop; at 3 left, a missile or a lob
        ld hl,e5_stop
        ld a,(hl)
        or a
        jr nz,e5t1
        ld a,(e5_str)
        cp 4
        ret nz
        ld a,(e5_f)
        dec a
        and 3
        ret nz
        ld (hl),24
        ret
e5t1:   dec (hl)
        ld a,(hl)
        cp 3
        ret nz
        ld hl,(rx)              ; him 144 px or more away: a missile; nearer, the lob
        ld de,(e5_x)
        or a
        sbc hl,de
        ld a,0Dh                ; ($B when he is left of it)
        jr nc,e5t2
        call neg_hl             ; (A goes)
        ld a,0Bh
e5t2:   ld de,144
        or a
        sbc hl,de
        jr nc,e5_missile
        push af
        ld a,1
        ld hl,e5_lobat-2
        call e5_gunp
        pop af
        ld c,7
        jp e5_shot
e5_missile:                     ; the next tube (1-3) of the pod: a $26 at the gun's place + the tube's
        ld hl,e5_tube
        ld a,(hl)
        inc a
        cp 4
        jr c,e5m1
        ld a,1
e5m1:   ld (hl),a
        ld hl,e5_tubes-2
        call e5_gunp
        jp m26_new

e5_gunp:                        ; the gun's place by the body's frame + the pair A (1 on) at HL (dx mirrored) + this tick's stride: HL = x, DE = y
        add a,a
        ld e,a
        ld d,0
        add hl,de
        ld c,(hl)
        inc hl
        ld b,(hl)
        ld a,(e5_f)
        add a,a
        ld e,a
        ld hl,e5_gun_at-2
        add hl,de
        ld a,(hl)
        add a,c
        ld c,a
        inc hl
        ld a,(hl)
        add a,b
        ld b,a
        ld a,(e5_face)
        call e5_plc0
        jp e5_addv
e5_plc0:                        ; A = 1: mirrored; C, B = dx, dy from its feet: HL = x, DE = y
        or a
        ld a,c
        jr z,e5p1
        neg
e5p1:   ld e,a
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
e5_gun_at:                      ; $BE06 by body frame 1-8
        db 35,-74, 35,-77, 35,-80, 35,-80, 35,-74, 35,-77, 35,-80, 35,-80
e5_muzzle:                      ; $BE26 by gun frame 1-3
        db 18,5, 9,22, -6,38
e5_tubes:                       ; $BDB0 by tube 1-3
        db -36,-14, -46,-14, -56,-14
e5_lobat:                       ; $BD74
        db -40,-34

e9_voice:                       ; boss_voices ($B9DE): every 16 ticks the step (count / 16) of the table that the bar's full cells choose; none at energy 0
        ld a,(e5_on)
        cp 2
        ret nz
        ld a,(e5_hp)
        or a
        ret z
        ld b,a
        ld hl,e5_vc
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
        ld e,a
        ld a,b
        ld c,E5_BST
        ld b,1                  ; B = the cells: 1 + (the energy - 7) / 7, 8 at the most
        sub c
        jr nc,e5y1
        xor a
e5y1:   cp c
        jr c,e5y3
        sub c
        inc b
        jr e5y1
e5y3:   ld a,b
        cp 4
        jr c,e5y4
        ld a,4
e5y4:   add a,a
        add a,a
        add a,a
        add a,a
        add a,e
        ld e,a
        ld d,0
        ld hl,e5_vtab-16
        add hl,de
        ld a,(hl)
        or a
        ret z
        jp sfx
e5_vtab:                        ; ($BA0A on) 1 and 2 cells the growl $43, 3 none, 4 to 8 $44, $42, $4E
        db 043h,0,0,043h,0,0,043h,0,0,043h,0,0,043h,0,0,0
        db 0,043h,0,0,0,0,043h,0,0,0,0,043h,0,0,0,0
        db 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
        db 0,044h,0,0,042h,0,0,0,0,0,04Eh,0,0,0,0,0

; --- obj_step3 to 5 on it, where its handler has just left it (msx/boss6l.asm b6_hits, for round 8's $2C). A kill does not end them: task_19 asks for
; +$16 once, before them, so in the kill's own tick his fist and the touch are still tried, and a second blow at 0 pays again ($4BA2's tail)
e5_hits:
        ld hl,(e5_x)
        ld (o9_x),hl
        ld hl,(e5_y)
        ld (o9_y),hl
        ld a,(e5_face)
        ld (o9_f),a
        xor a                   ; 1. his shots ($4A40), in their slots' order
e5h1:   ld (e5_k),a
        call o9_sx
        ld a,(ix+0)
        inc a
        jr z,e5h8               ; (a free slot: nothing)
        call e5_hbx             ; its head's box, then its body's
        ld b,2
        call o9_shot
        jr nz,e5h3
        ld (e5_mk),a            ; (+$2A: a live shot beside it clears it, whichever slot it is in)
        jr e5h8
e5h3:   cp 4                    ; A = the loss: 1 (weapons 0 and 1: the shot is spent), 4, 12 (2 and 3: it flies on). $4C90[$25] is 0: no $1D
        jr c,e5h5
        ld c,a
        ld a,(e5_k)
        inc a
        ld hl,e5_mk
        cp (hl)
        jr z,e5h8               ; (this one has been in it since the last tick)
        ld (hl),a
        ld a,c
e5h5:   call e5_damage
        ld a,(e5_hp)
        or a
        jr z,e5_fist            ; (+$16: the rest of his shots fly on)
e5h8:   ld a,(e5_k)
        inc a
        cp NSHOTS
        jr c,e5h1
e5_fist:                        ; 2. his fist ($54F2), on its body; it never reaches the head's box
        ld a,(r_aim)
        or a
        jr z,e5_touch           ; (nothing at all: the punch's mark stays)
        call fist_box
        call e5_hbx
        ld de,4
        add hl,de
        call o9_box
        call box_hit
        push af
        call o9_pun
        jr c,e5h2
        xor a                   ; not punching: the mark goes; within its reach his attack is a punch ($FFB3C6 bit 2)
        ld (E5_PH),a
        pop af
        jr z,e5_touch
        ld a,1
        ld (close_any),a
        jr e5_touch
e5h2:   pop af
        jr z,e5_touch
        ld hl,E5_PH
        ld a,(hl)
        or a
        jr nz,e5_touch
        inc (hl)                ; once a punch: the spark, $0B, 4
        call pk_set
        ld a,00Bh
        call sfx
        ld a,4
        call e5_damage
e5_touch:                       ; 3. the touch ($560E): not while he draws or holsters his gun, nor in his state 4
        ld a,(r_seq)
        and 3
        ret nz
        ld a,(r_state)
        cp 4
        ret z
        ld hl,e5_cool
        ld a,(hl)
        or a
        jr z,e5u1
        dec (hl)
        ret
e5u1:   call robo_body
        ld a,(e5_f)             ; (frames 1 and 5, 2 and 6, 3 and 7, 4 and 8)
        dec a
        and 3
        ld e,a
        ld d,0
        ld hl,e5_tchi
        add hl,de
        ld e,(hl)
        ld hl,e5_tch
        add hl,de
        ld b,(hl)
        inc hl
        call o9_any
        ret z
        ld a,24
        ld (e5_cool),a
        ld a,1                  ; its own loss first, his, then the knock: none in a new life's ticks, and the tick's first toucher's side holds
        call e5_damage
        ld a,10*DAMAGE_X
        call robo_loss
        ld a,(r_invul)
        ld hl,r_knock
        or (hl)
        ret nz
        ld (hl),32
        ld hl,(e5_x)
        ld (r_kfrom),hl
        ret
e5_damage:                      ; obj_damage ($4BA2) for A: the flash, its energy less A (0 at least); at 0 its 8,000 points
        ld c,a
        ld a,2
        ld (e5_fl),a
        ld a,(e5_hp)
        sub c
        jr nc,e5dm1
        xor a
e5dm1:  ld (e5_hp),a
        ret nz
        ld de,08000h
        jp score_de
e5_hbx:                         ; HL -> its frame's two boxes (3 and 4 share theirs)
        ld a,(e5_f)
        dec a
        and 3
        cp 3
        jr c,e5hx
        dec a
e5hx:   rlca
        rlca
        rlca
        ld e,a
        ld d,0
        ld hl,e5_bhd
        add hl,de
        ret
e5_bhd:                         ; head and body by frame ($D73A, $D74C, $D75E): dx, dy, half w, h
        db 3,-86,16,12, 7,-74,20,16
        db 3,-89,16,12, 7,-77,20,16
        db 3,-92,16,12, 7,-80,20,16
e5_tchi:
        db 0,13,26,43
e5_tch:                         ; its touch by frame ($D196, $D1B0, $D1CA, $D1EC)
        db 3, 8,-12,36,12, -16,-48,12,48, 0,-84,24,12
        db 3, 0,12,36,12, -32,-48,16,48, -8,-84,32,12
        db 4, 8,-8,8,8, -8,-24,8,16, -20,-64,12,16, 4,-88,20,12
        db 4, -4,-24,12,24, 0,-28,24,12, -12,-48,12,32, 4,-88,20,12

; ===== his shots and his fist on an object's boxes (o9_x, o9_y, o9_f)
o9_sx:                          ; IX = his shot e5_k
        ld a,(e5_k)
        add a,a
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld ix,shots
        add ix,de
        ret
o9_shot:                        ; HL -> B boxes: his shot e5_k (a live one) on the first that it meets: NZ, A = the loss (msx/enemies.asm shot_hit's end, this shot
        call o9_sx              ;   alone: weapons 0 and 1's is spent, with its spark); Z, A 0: none. The slot's own marks of weapons 2 and 3 are put aside
        ex de,hl
        push de
        call w2_bit
        pop de
        ld a,(hl)
        ld (hl),0
        push hl
        push af
        ex de,hl
o9s1:   push bc
        push hl
        call o9_box
        call o9_sx
        ld b,1
        call sth1
        pop hl
        pop bc
        jr nz,o9s2
        ld de,4
        add hl,de
        djnz o9s1
        xor a
o9s2:   ld c,a
        pop af
        pop hl
        ld (hl),a
        ld a,c
        or a
        ret
o9_any:                         ; HL -> B boxes: NZ when bx_a meets one of them
        push bc
        push hl
        call o9_box
        call box_hit
        pop hl
        pop bc
        ret nz
        ld de,4
        add hl,de
        djnz o9_any
        xor a
        ret
o9_box:                         ; HL -> a box (dx, dy, half w, half h): bx_b, dx mirrored when the object faces left
        ld a,(o9_f)
        or a
        ld a,(hl)
        jr z,o9b1
        neg
o9b1:   push hl
        ld hl,(o9_x)
        call o9_add
        ld (bx_b),hl
        pop hl
        inc hl
        ld a,(hl)
        push hl
        ld hl,(o9_y)
        call o9_add
        ld (bx_b+2),hl
        pop hl
        inc hl
        ld a,(hl)
        ld (bx_b+4),a
        inc hl
        ld a,(hl)
        ld (bx_b+5),a
        ret
o9_add: ld e,a                  ; HL + A (signed)
        rla
        sbc a,a
        ld d,a
        add hl,de
        ret
o9_pun: ld a,(r_f236)           ; CY: he is punching (his states 0 and 1)
        bit 1,a
        ret z
        ld a,(r_state)
        cp 2
        ret

; ===== the missiles, $26: up out of a tube, then every five ticks a sixteenth towards his y - 32; 24 of speed
m26_new:                        ; HL = x, DE = y: one in a free place (none free: none)
        push hl
        ld hl,M26
        ld b,M26_N
m26n1:  ld a,(hl)
        or a
        jr z,m26n2
        ld a,M26_LEN
        add a,l
        ld l,a
        djnz m26n1
        pop hl
        ret
m26n2:  push hl
        pop ix
        pop hl
        ld (ix+0),1
        ld (ix+M26_XF),a
        ld (ix+M26_X),l
        ld (ix+M26_X+1),h
        ld (ix+M26_LX),l
        ld (ix+M26_LX+1),h
        ld (ix+M26_YF),a
        ld (ix+M26_Y),e
        ld (ix+M26_Y+1),d
        ld (ix+M26_LY),e
        ld (ix+M26_LY+1),d
        ld (ix+M26_AGE),a
        ld (ix+M26_AGE+1),a
        ld (ix+M26_FL),a
        ret
        if M26/256 - (E5_END-1)/256
        error "msx/v9k/v9ed9.asm: the missiles cross a page"
        endif

m26_tick:                       ; each one's turn: its handler, its move, his shots, his fist, its touch, its end
        ld ix,M26
        ld b,M26_N
m26t1:  push bc
        ld a,(ix+0)
        or a
        push ix
        call nz,m26_one
        pop ix
        pop bc
        ld de,M26_LEN
        add ix,de
        djnz m26t1
        ret
m26_one:
        dec a
        jr nz,m26o1
        ld (ix+0),2             ; its first tick: up, the next turn two ticks on, $21
        ld (ix+M26_CNT),1
        ld (ix+M26_DIR),12
        push ix
        ld a,021h
        call sfx
        pop ix
        jr m26_vel
m26o1:  ld a,(ix+M26_CNT)
        or a
        jr z,m26_turn
        dec (ix+M26_CNT)
        jr m26_move
m26_turn:
        ld (ix+M26_CNT),4
        ld l,(ix+M26_X)
        ld h,(ix+M26_X+1)
        ld (en_x),hl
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
        add a,2
m26u2:  dec a
        and 15
        ld (ix+M26_DIR),a
m26_vel:                        ; its speed: 24 x $70D2's unit, 8.8 a tick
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
        ld e,(ix+M26_VX)
        ld d,(ix+M26_VX+1)
        call m26_mv
        push ix                 ; (y, its fraction and its speed 3 and 2 bytes on)
        ld de,M26_YF-M26_XF
        add ix,de
        ld e,(ix+M26_VY-M26_YF+M26_XF)
        ld d,(ix+M26_VY+1-M26_YF+M26_XF)
        call m26_mv
        pop ix
        ld a,(ix+M26_FL)        ; the flash at its tube: 8 ticks
        cp 8
        jr nc,m26m1
        inc (ix+M26_FL)
m26m1:  ld l,(ix+M26_X)         ; past 128 px outside of the view: gone ($78EA), nothing seen
        ld h,(ix+M26_X+1)
        ld de,(cam_x)
        call m26_far
        jr nc,m26_out
        ld l,(ix+M26_Y)
        ld h,(ix+M26_Y+1)
        ld de,(cam_y)
        dec d                   ; (cam_y is the world's: m26_far has x's 256 in it)
        call m26_far
        jr nc,m26_out
        inc (ix+M26_AGE)        ; 256 ticks, or solid ground: its end
        jp z,m26_end
        ld a,(ix+M26_Y+1)
        cp M26_FLOOR/256
        jr c,m26_hit
        ld a,(ix+M26_Y)
        cp M26_FLOOR&255
        jr c,m26_hit
        jp m26_end
m26_out:
        ld (ix+0),0
        ret
        if M26_FLOOR/256-1
        error "msx/v9k/v9ed9.asm: M26_FLOOR is not in the page 01"
        endif
m26_far:                        ; HL = a place, DE = the view's side - 256: CY: within 128 px of the view
        or a
        sbc hl,de
        ld de,-128              ; (0 - 128 to 255 + 128 of the view: 128 to 639 here)
        add hl,de
        ld de,-512
        add hl,de
        ccf
        ret
m26_mv:                         ; IX + M26_XF -> a fraction and its word: += DE (8.8)
        ld a,d
        rla
        sbc a,a
        ld c,a
        ld a,(ix+M26_XF)
        add a,e
        ld (ix+M26_XF),a
        ld a,(ix+M26_X)
        adc a,d
        ld (ix+M26_X),a
        ld a,(ix+M26_X+1)
        adc a,c
        ld (ix+M26_X+1),a
        ret
m26_vtab:                       ; by direction 0-15: vx, vy (8.8) = $70D2's units x 24 / 65536 x 256
        dw 1152,0, 1080,576, 816,1080, 576,1416, 0,1536, -456,1416, -816,1080, -1080,576
        dw -1152,0, -1080,-576, -816,-1080, -456,-1416, 0,-1536, 456,-1416, 816,-1080, 1080,-576

; its hits, one after another, each ending it (energy 1) and paying 200 points (an obj_damage at energy 0 pays again: the three can add up)
m26_hit:
        ld l,(ix+M26_X)
        ld h,(ix+M26_X+1)
        ld (o9_x),hl
        ld l,(ix+M26_Y)
        ld h,(ix+M26_Y+1)
        ld (o9_y),hl
        xor a
        ld (o9_f),a
        ld de,(cam_y)           ; 1. his shots ($4A40): while its y is not above the view
        sbc hl,de
        jr c,m26h3
        xor a
m26h1:  ld (e5_k),a
        push ix
        call o9_sx
        ld a,(ix+0)
        pop ix
        inc a
        jr z,m26h2
        call m26_bx
        push ix
        call o9_shot
        pop ix
        jr z,m26h2
        call m26_pay
        jr m26h3
m26h2:  ld a,(e5_k)
        inc a
        cp NSHOTS
        jr c,m26h1
m26h3:  ld a,(r_aim)            ; 2. his fist ($54F2; none while he aims up)
        or a
        jr z,m26h5
        call fist_box
        call m26_bx
        call o9_any
        jr z,m26h5
        call o9_pun
        jr nc,m26h4
        call pk_set
        ld a,00Bh
        call m26_snd
        call m26_pay
        jr m26h5
m26h4:  ld a,1                  ; (not punching: within his reach his attack is a punch)
        ld (close_any),a
m26h5:  ld a,(r_seq)            ; 3. its touch ($560E): his loss 10, his flash, no knock
        and 3
        jr nz,m26h9
        ld a,(r_state)
        cp 4
        jr z,m26h9
        cp 6
        jr z,m26h9
        call robo_body
        call m26_bx
        call o9_any
        jr z,m26h9
        ld a,10*DAMAGE_X
        call robo_loss
        call m26_pay
m26h9:  bit 7,(ix+0)
        ret z
m26_end:                        ; its end: an explosion ($0E) 24 px under its place, $25
        ld (ix+0),0
        ld l,(ix+M26_Y)
        ld h,(ix+M26_Y+1)
        ld de,24
        add hl,de
        ex de,hl
        ld l,(ix+M26_X)
        ld h,(ix+M26_X+1)
        push ix                 ; (a place free before its own: the explosion takes that one, and its first tick is the next)
        pop bc
        ld a,c
m26e1:  sub M26_LEN
        cp M26&255
        jr c,m26e2
        ld c,a
        ld a,(bc)
        or a
        ld a,c
        jr nz,m26e1
        call ex_spawn
        jr m26e3
m26e2:  call e9_ex
m26e3:  ld a,025h
        jp sfx
        if ((M26 & 255) < M26_LEN) | ((M26/256) != ((M26+M26_LEN*M26_N-1)/256))
        error "msx/v9k/v9ed9.asm: the missiles' places cross a page"
        endif
m26_pay:
        set 7,(ix+0)
        push ix
        ld de,00200h
        call score_de
        pop ix
        ret
m26_snd:
        push ix
        call sfx
        pop ix
        ret
m26_bx: ld a,(ix+M26_DIR)       ; HL -> its boxes, B their number, by direction & 7 ($D20E's lists $D28E, $D298, $D2AA, $D2B4)
        and 7
        ld e,a
        ld d,0
        ld hl,m26_bt
        add hl,de
        ld e,(hl)
        ld hl,m26_bl
        add hl,de
        ld b,(hl)
        inc hl
        ret
m26_bt: db 0,0,5,14,14,14,19,0
m26_bl: db 1, 0,0,8,2
        db 2, 2,2,2,2, -2,-2,2,2
        db 1, 0,0,2,8
        db 2, 2,-2,2,2, -2,2,2,2

; ===== the kidnapper, $27, and the president, $28
k7_init:                        ; their records: (736, 479) both, he in action 1; the president's first held frame comes with this tick's turn
        ld hl,KID
        ld b,KID_END-KID
        xor a
k7i0:   ld (hl),a
        inc hl
        djnz k7i0
        ld hl,K7_X0
        ld (k7_x),hl
        ld (k8_x),hl
        inc a
        ld (k7_on),a
        ld (k7_act),a
        ld (k7_f),a
        ld (k7_an),a
        ld (k8_an),a
        ld a,5
        ld (k8_f),a
        ret

k7_tick:                        ; $27's turn, then $28's
        ld a,(k7_act)
        cp 9
        jp nc,k7_dead
        ld hl,0
        ld (k7_dx),hl
        add a,a
        ld e,a
        ld d,0
        ld hl,k7_tab-2
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        call jp_hl
        ld hl,(rx)              ; his facing: 1, RoboCop's x < his
        ld de,(k7_x)
        or a
        sbc hl,de
        ld a,0
        rla
        ld (k7_face),a
        ld de,(k7_dx)
        ld hl,k7_xf
        call k7_mv
        ld a,(k7_tg)            ; (+$27 5, action 8: a target)
        cp 5
        call z,k7_hits
; $28: frames 5 and 6 every 9 ticks; his own speed is $27's (from action 2 on: it is 0 in action 1); from $27's action 4 on he stops RoboCop's shots but
; while $27 shows frame 4
        ld hl,k8_an
        dec (hl)
        jr nz,k8t1
        ld (hl),9
        ld a,(k8_f)
        xor 3
        ld (k8_f),a
k8t1:   ld de,(k7_dx)
        ld hl,k8_xf
        call k7_mv
        ld a,(k7_act)
        cp 4
        ret c
        cp 9
        ret nc                  ; (hit in this tick: as it stood)
        ld a,(k7_f)
        cp 4
        ld a,0
        jr z,k8t2
        inc a
k8t2:   ld (k8_sh),a
        or a
        ret z
        ld hl,(k8_x)            ; obj_step3: his shots end at him ($4CC8[$28] is 0: no loss; weapons 2 and 3's fly on)
        ld (o9_x),hl
        ld hl,K7_Y
        ld (o9_y),hl
        xor a
        ld (o9_f),a             ; (his box is the same on both sides)
k8t3:   ld (e5_k),a
        call o9_sx
        ld a,(ix+0)
        inc a
        jr z,k8t4
        ld hl,k8_box
        ld b,1
        call o9_shot
k8t4:   ld a,(e5_k)
        inc a
        cp NSHOTS
        jr c,k8t3
        ret
k8_box: db 0,-24,4,24           ; $D32A
k7_tab: dw k7_a1, k7_a2, k7_a3, k7_a4, k7_a5, k7_a6, k7_a7, k7_a8

k7_mv:                          ; HL -> a fraction, then its word: += DE (8.8, signed)
        ld a,d
        add a,a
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

k7_go:                          ; A = the next action, its first tick to come
        ld (k7_act),a
        ld a,1
        ld (k7_new),a
        ld hl,0
        ld (k7_tk),hl
        ret
k7_first:                       ; NZ (and the flag cleared) on an action's first tick
        ld hl,k7_new
        ld a,(hl)
        ld (hl),0
        or a
        ret
k7_count:                       ; the action's ticks + 1: A
        ld hl,k7_tk
        inc (hl)
        ld a,(hl)
        ret
k7_walk:                        ; frames 1-3 by turns every 3 ticks; the count (+$1D) runs on through the actions
        ld hl,k7_an
        dec (hl)
        ret nz
        ld (hl),3
        ld hl,k7_f
        ld a,(hl)
        inc a
        cp 4
        jr c,k7w0
        ld a,1
k7w0:   ld (hl),a
        ret

k7_a1:                          ; (1, $C4F8) the camera less than 224 px from him (x 513 on): action 2
        ld a,(ED_PH)
        or a
        ret z
        ld hl,k7_n              ; (T, or the tick behind it: e9_t)
        ld a,(hl)
        dec (hl)
        or a
        ret nz
        inc a
        ld (e5_on),a
        inc a
        jr k7_go
k7_a2:                          ; (2, $C514) right 2.0 a tick, 128 ticks (256 px); the next tick is action 3's
        ld a,(k7_tk)
        cp 128
        ld a,3
        jr nc,k7_go
        call k7_count
        ld hl,0200h
        ld (k7_dx),hl
        jr k7_walk
k7_a3:                          ; (3, $C57C) the camera at 768
        ld hl,(cam_x)
        ld de,768-256
        or a
        sbc hl,de
        ret nz
        ld a,4
        jr k7_go
k7_a4:                          ; (4, $C58E) $41, 48 ticks
        call k7_first
        jr z,k7a4t
        ld a,4
        ld (k7_tg),a
        ld a,041h
        call sfx
k7a4t:  call k7_count
        cp 48
        ret c
        ld a,5
        jr k7_go
k7_a5:                          ; (5, $C5BC) left 1.5 a tick for (random & 31) + 16 ticks; the last one moves him but not his feet
        call k7_first
        jr z,k7a5t
        ld a,4
        ld (k7_tg),a
        ld a,1
        ld (k7_f),a
        ld a,r                  ; (the arcade's random word $FF8008: here the refresh register, the pictures' count and his place)
        ld hl,vbl_count
        add a,(hl)
        ld hl,rx
        xor (hl)
        and 31
        add a,16
        ld (k7_n),a
k7a5t:  ld hl,-0180h
        ld (k7_dx),hl
        ld hl,k7_n
        dec (hl)
        jp nz,k7_walk
        ld a,6
        jp k7_go
k7_a6:                          ; (6, $C616) still for 8 ticks, one shot at the first
        call k7_first
        call nz,k7_fire
        call k7_count
        cp 8
        ret c
        ld a,7
        jp k7_go
k7_a7:                          ; (7, $C63C) right 1.5 while x <= the camera's + 224; the tick that finds him past it moves him once more: 995 always
        call k7_first
        ld hl,0180h
        ld (k7_dx),hl
        ld hl,(cam_x)
        ld de,256+224
        add hl,de
        ld de,(k7_x)
        or a
        sbc hl,de
        jp nc,k7_walk
        ld a,8
        jp k7_go
k7_a8:                          ; (8, $C692) he lets go and kneels, frame 4, 16 ticks, one shot at the first, +$27 5: a target; the last tick's end gives him
        call k7_first           ;   +$27 4 and action 5
        jr z,k7a8t
        ld a,4
        ld (k7_f),a
        inc a
        ld (k7_tg),a
        call k7_fire
k7a8t:  call k7_count
        cp 16
        ret c
        ld a,4
        ld (k7_tg),a
        inc a
        jp k7_go

k7_fire:                        ; obj_muzzle's $6CAE by frame, dx mirrored: a level shot of type 1 at RoboCop's side
        ld a,(k7_face)
        ld hl,k7_mz-2
        ld de,(k7_f-1)          ; (D = the frame)
        ld e,d
        ld d,0
        add hl,de
        add hl,de
        or a
        ld a,(hl)
        ld b,0
        jr z,k7f1
        neg
        ld b,8                  ; (to the left)
k7f1:   push bc
        inc hl
        ld c,(hl)
        ld hl,(k7_x)
        call o9_add
        push hl
        ld a,c
        ld hl,K7_Y
        call o9_add
        ex de,hl
        pop hl
        pop af                  ; A = the direction
        ld c,1
        jp eb_fire
k7_mz:  db 36,-46, 36,-46, 36,-47, 50,-46
        if k7_f-1 < KID
        error "msx/v9k/v9ed9.asm: k7_f - 1"
        endif

k7_hits:                        ; obj_step3 and 4 on him in action 8: energy 1, no points
        ld hl,(k7_x)
        ld (o9_x),hl
        ld hl,K7_Y
        ld (o9_y),hl
        ld a,(k7_face)
        ld (o9_f),a
        xor a
k7h1:   ld (e5_k),a
        call o9_sx
        ld a,(ix+0)
        inc a
        jr z,k7h2
        ld hl,k7_box
        ld b,2
        call o9_shot
        jr nz,k7h3
k7h2:   ld a,(e5_k)
        inc a
        cp NSHOTS
        jr c,k7h1
        jr k7h4
k7h3:   call k7_kill
k7h4:   ld a,(r_aim)            ; his fist: from 78 px in front of him, 30 behind, by the boxes; $3F (thug_class 1), then his cry
        or a
        ret z
        call fist_box
        ld hl,k7_box
        ld b,2
        call o9_any
        ret z
        call o9_pun
        jr c,k7h5
        ld a,1
        ld (close_any),a
        ret
k7h5:   call pk_set
        ld a,03Fh
        call sfx
k7_kill:                        ; $48, and the death script's first pair in the same tick: frames 5 (6 ticks), 6 (6), 7 (17), then he is gone
        ld a,9
        ld (k7_act),a
        ld a,5
        ld (k7_f),a
        ld (k7_n),a
        xor a
        ld (k7_tg),a
        ld a,048h
        jp sfx
k7_box: db 8,-24,8,24, 24,-44,24,4      ; $D2F4: his body, and his arm with the gun

k7_dead:                        ; dying (9): the president stands as he stood (obj_27 clears its own pointer $FFB758, and obj_28 runs v28_walk, which waits for state 4)
        jr nz,k7_ends
        ld hl,k7_n
        ld a,(hl)
        or a
        jr z,k7d1
        dec (hl)
        ret
k7d1:   ld a,(k7_f)
        cp 7
        jr z,k7_gone
        ld (hl),5
        inc a
        ld (k7_f),a
        cp 7
        ret nz
        ld (hl),16
        ret
k7_gone:                        ; G: t02_map7's sub-state 6 ($98FC): the president free, frame 1, facing left; the clock stops; the end's state 1
        ld a,10
        ld (k7_act),a
        ld hl,2                 ; msx/far2.asm x_ed_clr's VBLs (his holster at 4, $4A at 84, $4C at 132): from here G + 1, + 41, + 65
        ld (clr_vt),hl
        ld a,(vbl_count)
        ld (clr_vl),a
        dec l
        ld a,l
        ld (k8_f),a
        ld (k8_fc),a
        ld (k7_end),a
        xor a
        ld (k8_sh),a
        ld (t_run),a
        ld (clr_ev),a
        ld h,a
        ld l,a
        ld (k7_tk),hl
        ld a,(k8_an)            ; (the held frames' count goes on as the walk's: k8_an is +$1C + 1)
        dec a
        ld (k8_c),a
        ld a,080h               ; (task_09: his inputs are cleared while the end runs)
        ld (ar_joy),a
        ret

k7_ends:                        ; the end's states ($FFB235) once he is gone; k7_tk: the ticks since G
        ld hl,k7_tk
        inc (hl)
        ld b,(hl)
        ld hl,k7_end
        ld a,(hl)
        cp 4
        jr z,k7_e4
        jr nc,k7_e6
        ld a,(clr_ev)           ; 1 to 3 (end_holster, end_voice, end7_wait): e9_end's calls; 4 at G + 111
        cp 3
        ret c
        ld (hl),3
        ld a,b
        cp 111
        ret c
        ld (hl),4
        ret
k7_e4:                          ; 4 ($9B9C; end7_rescue $C894, v28_walk $C780): within 48 px of RoboCop he stops, for the talk; else a step of 1.5 px towards him
        ld hl,(rx)
        ld de,(k8_x)
        or a
        sbc hl,de
        ld de,0180h
        ld a,0
        jr nc,k7r1
        call neg_hl
        ld de,-0180h
        ld a,1
k7r1:   push de
        ld de,48
        or a
        sbc hl,de
        pop de
        jr nc,k7r2
        ld a,6                  ; (5 and 6 in one tick)
        ld (k7_end),a
        ld a,1
        ld (k8_st),a
        xor a
        ld (t7_td),a
        ret
k7r2:   ld (k8_fc),a
        ld hl,k8_xf
        call k7_mv
        ld hl,k8_c              ; frames 1-4, five ticks each
        ld a,(hl)
        or a
        jr z,k7r3
        dec (hl)
        ret
k7r3:   ld (hl),4
        ld hl,k8_f
        inc (hl)
        ld a,(hl)
        cp 5
        ret c
        ld (hl),1
        ret
k7_e6:                          ; 6 ($9B6C, talk_type $1AB68): a call a tick, T7_STEPS in all; the last one ends the round: tune $39 plays on, the picture stands
        cp 7
        ret z
        ld hl,t7_td
        inc (hl)
        call t7_step
        ld a,(t7_td)
        cp T7_STEPS
        ret c
k7_over:
        ld a,7
        ld (k7_end),a
        ld a,FL_CLEAR
        ld (flow),a
        ret

; --- talk_type, a call: its first one the box (talk_box $1AE02: 224 x 112 px from the view's (16, 32), black); then talk7's words (tools/msxtalk.py
; talk7.inc): a character with the cursor in the next cell; FFh the cursor's cell cleared and the next line's header; FEh 32 calls with the cursor
; blinking, then talk_clear ($1AEAC) and the next line; FDh the same, then the end
T7_HOLD:   equ 32
t7_step:
        ld a,(t7_td)
        dec a
        jr nz,t7s1
        ld (t9_n),a             ; (no word waits: msx/v9k/v9ed9.inc)
        ld hl,t7_script
        jr t7_head
t7s1:
        ld a,(t7_h)
        or a
        jr nz,t7_hold
        ld hl,(t7_p)
        ld a,(hl)
        inc hl
        ld (t7_p),hl
        cp 0FDh
        jr c,t7_char
        jr z,t7s2               ; (FDh: A not 0)
        inc a
        jr z,t7s3               ; (FFh)
        xor a                   ; (FEh)
t7s2:   ld (t7_k),a
        ld a,T7_HOLD
        ld (t7_h),a
        ret
t7s3:   ld b,0
        call t7_cur
        ld hl,(t7_p)
        jr t7_head
t7_hold:
        ld a,(t7_td)            ; on after even calls
        cpl
        and 1
        ld b,a
        call t7_cur
        ld hl,t7_h
        dec (hl)
        ret nz
        call t7_clr             ; (behind the last line too: the box stands empty in the round's last picture)
        ld a,(t7_k)
        or a
        ret nz
        ld hl,(t7_p)
t7_head:                        ; HL -> a line's header: x, display line, sound
        ld de,t7_x
        ldi
        ldi
        ld a,(hl)
        ld (t7_s),a
        inc hl
        ld (t7_p),hl
        ret
        if t7_y-t7_x-1
        error "msx/v9k/v9ed9.asm: t7_y is not behind t7_x"
        endif
t7_char:                        ; A = a glyph at the cursor's cell, the cursor in the next; the line's sound with its first
        ld b,a
        call t7_cur
        ld hl,t7_x
        ld a,(hl)
        add a,8
        ld (hl),a
        ld b,1
        call t7_cur
        ld hl,t7_s
        ld a,(hl)
        or a
        ret z
        ld (hl),0
        jp sfx
t7_clr: ld hl,0                 ; the box's words wiped (talk_clear)
        ld b,h
        jr t7_put
t7_cur:                         ; B = a glyph (0 blank, 1 the cursor) at the cursor's cell: for the next picture (msx/v9k/v9boss9.asm b9_aft)
        ld a,(t7_y)             ; its name's address: C000h + 128 x (the arcade's row + T9_TROW) + 2 x its column; the display's line is 8 x the row - 48,
        add a,48+8*T9_TROW      ;   x 8 x the column
        ld l,a
        ld h,0C00h/256
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,(t7_x)
        rrca
        rrca
        or l
        ld l,a
t7_put: ld a,(t9_n)             ; HL = the address (0: all words away), B = the glyph
        cp T9_QN
        ret nc                  ; (never: two a tick, and a picture every three ticks)
        ld c,a
        inc a
        ld (t9_n),a
        dec a
        add a,a
        add a,c
        ld c,b
        ex de,hl                ; (DE = the address)
        ld hl,t9_q
        add a,l
        ld l,a
        ld (hl),e
        inc l
        ld (hl),d
        inc l
        ex de,hl
        ld b,0
        ld hl,t9_gly
        add hl,bc
        ld a,(hl)
        ld (de),a
        ret
        include "talk7.inc"
        if (t9_q/256) != ((t9_q+3*T9_QN-1)/256) | (T7_CY0 != 8*T9_WR0-48) | (T7_CH != 8*T9_WRN)
        error "msx/v9k/v9ed9.asm: the talk's words cross a page, or stand in other rows"
        endif
        include "T9_talk.inc"   ; t9_gly: by talk7.inc's glyph, its pattern behind N9_TALK (tools/v9k/ot5/mktalk9.py)
        include "v9winv.asm"    ; av_arm: the windows' change of layer A's view
x9_e:                           ; FAR58's end
        if x9_e > 0C000h
        error "msx/v9k/v9ed9.asm: past the bank's end"
        endif
