; msx/thrower.asm (included by msx/ram2.asm, run from RAM3): the bald thrower ($1D, obj_1d $A772) and
; his grenade ($1E, obj_1e $A626), the hop of a killed street enemy (FUN_5C64), and the dispatch of
; the types run from RAM3. docs/ARCADE_ANALYSIS.md, "The bald thrower and his grenade".
;
; The grenade is an object in the arcade; here it is one of the enemies' bullets (msx/bullets.asm's
; table, one sprite of one colour a line, tools/msxsprites.py GRENADE): the two enemy sprite slots
; are taken where the thrower comes (he holds the street's; the ledge's thug, up high, the other),
; and the bullets' table holds several at once, as the arcade's objects do.

x_ai3:                          ; (en_ai: every type but $01, $02 and $2B) its handler
        ld a,(en_type)
        cp 005h
        jp z,bk_ai_x            ; (msx/isr.asm: map 1 x_bk_ai, maps 2-7 FAR7's x_bk2)
        cp 00Eh
        jp z,x_ex_ai
        cp 006h
        jp z,x_wh_ai
        cp 01Dh
        jp z,x_th_ai
        jp ty_ai_x              ; (a type of the map's type bank: msx/far6.asm ty_ai)

; --- the hop of a killed enemy (FUN_5C64, called by the damage routine $4D52 at its death): x speed
; $5CA8 by type away from RoboCop, y speed $5D60 by type, in the air (+$2C) with gravity (+$27 bit 2).
; The thugs ($01, $2B) and the thrower: 3 px a tick and -10 (MAME: they fly back about 55 px up and 60
; across, their death script's first pose held until they land); the gunman up high: no hop ($5D60[2]
; is 0; obj_02 sets +$27 = 4 from the tick after the kill: he falls from y speed 0, gravity 1 a tick,
; MAME m1n: from tick 972 at y 359, 1.0, to 479 at 994); the others none.
x_hop:                          ; (en_damage, a death: its speeds already cleared)
        ld a,(en_type)
        cp 002h
        jr z,hop_gm
        if LAB != 93            ; (lab 93: $2B's through the type bank's ty_hop)
        cp 02Bh
        jr z,hop1
        endif
        cp 01Dh
        jr z,hop1
        cp 001h
        jp nz,ty_hop_x          ; (another: a type of the map's type bank, msx/far6.asm ty_hop; else none)
        call on_street          ; type $01 on the street (off it, o1_dies makes a falling gunman: map 1;
        call nz,o1_off          ; map 2's rules, o1_off: its hop, then through the $82 floors)
        ret nz
hop1:
        ld hl,(en_x)            ; left of him: to the left
        ld de,(rx)
        or a
        sbc hl,de
        ld hl,00300h
        jr nc,hop2
        ld hl,-00300h
hop2:
        ld (en_vx),hl
        ld (en_svx),hl          ; (en_death clears en_vx each tick: x_dh gives it back)
        ld hl,0F600h
        jr hop3
hop_gm:
        ld hl,0
hop3:
        ld (en_vy),hl
        ld a,1
        ld (en_air),a
        ret

x_dh:                           ; (en_ai, a killed thug's or thrower's tick) in the air: its hop's x
        ld a,(en_air)           ; speed (its first pose is held while it flies by msx/enemies.asm en_death,
        or a                    ; obj_step6 $4DAA: K3q)
        ret z
        ld hl,(en_svx)
        ld (en_vx),hl
        ret

x_dscr3:                        ; (en_death, A = its type) HL -> its death script: the street thug's,
        ld hl,death_2b          ; or the thrower's ($4FB8 + 4 x $1D -> $5110)
        cp 01Dh
        ret nz
        ld hl,death_1d
        ret
death_1d:                       ; hit, falling (held while he flies), down, dead
        db 9,5, 10,5, 11,5, 12,16, 0FFh,0FFh

; --- the thrower: his variant's script of (action, ticks) pairs ($A866). Variant 1 (stage 1's two)
; walks to the view's middle, then throws every 49 ticks: (1, 224), (2, 48), (4, 1), action 4 going
; back to the second pair; variant 2 throws where he stands: (2, 48), (3, 1), action 3 going back to
; the first. His energy is the record's (1, 2 on Hard: the Difficulty's), his palette 12 (his pieces' own),
; 300 points.
th_scr1:
        db 1,224, 2,48, 4,1
th_scr2:
        db 2,48, 3,1

x_th_ai:
        ld a,(en_dead)
        or a
        jp nz,th_dead
        ld a,(en_ticks)         ; the next pair when the ticks run out (read at +$2E)
        or a
        jr nz,th1
        ld a,(en_scr)
        ld e,a
        ld d,0
        ld hl,th_scr1
        ld a,(en_var)
        cp 2
        jr nz,th0
        ld hl,th_scr2
th0:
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
        jr th2
th1:
        inc a                   ; (FFh: until the action ends itself)
        jr z,th2
        ld hl,en_ticks
        dec (hl)
th2:
        ld a,(en_act)
        dec a
        jr z,th_walk
        dec a
        jp z,th_throw
        dec a                   ; 3 ($A9D2): the script from its start; 4 ($A9E4): two pairs back
        jr z,th3
        ld a,(en_scr)
        sub 4
        jr th4
th3:
        xor a
th4:
        ld (en_scr),a
        xor a
        ld (en_ticks),a
        ld (en_anim),a
        ret

th_walk:                        ; 1 ($A888): 3.5 px a tick to his side; it ends once in the view's
        ld a,(en_ph)            ; middle (48 < x - the camera <= 208) or against a crate ahead (the
        or a                    ; wall probe, x -+ 10: obj_after's +$2D; MAME: stage 1's first
        jr nz,thw1              ; thrower stops at the second stack, x 1482); frames 1-4, 4 ticks each
        inc a
        ld (en_ph),a
        call th_side
        ld hl,00380h
        or a
        jr z,thw0
        ld hl,-00380h
thw0:
        ld (en_vx),hl
        ld (en_face),a
thw1:
        ld hl,(en_x)            ; (the arcade's camera is cam_x + 256)
        ld de,(cam_x)
        or a
        sbc hl,de
        ld de,256+49
        or a
        sbc hl,de
        jr c,thw2
        ld de,160
        or a
        sbc hl,de
        jr c,th_end
thw2:                           ; (nf5: on map 3 a call of J5_TW)
        ld hl,(en_x)
        ld de,10
        ld a,(en_face)
        or a
        jr z,thw3
        ld de,-10
thw3:
        add hl,de
        ld de,(en_y)
        ld a,e
        sub 8
        ld e,a
        jr nc,thw4
        dec d
thw4:
        push ix
        call cr_in
        pop ix
        jr z,th_end
        ld hl,en_anim
        ld a,(hl)
        or a
        jr z,thw5
        dec (hl)
        ret
thw5:
        ld (hl),3
        ld hl,en_frame
        ld a,(hl)
        inc a
        cp 5
        jr c,thw6
        ld a,1
thw6:
        ld (hl),a
        ret
th_end:
        xor a                   ; (the word +$1A: the next pair on the next tick)
        ld (en_ticks),a
        ret

th_side:                        ; A = 1 when his x is below its x (it faces left), else 0
        ld hl,(rx)
        ld de,(en_x)
        or a
        sbc hl,de
        ld a,0
        rla
        ret

th_throw:                       ; 2 ($A912): still, turned to him; frames 5-8, 3 ticks each; at frame 7
        ld a,(en_ph)            ; the grenade from (x, y - 48), vy -5, vx (|dx| - 32) / 64 px a tick his
        or a                    ; way (a free sprite slot: else frame 6 again, tried on the next tick)
        jr nz,tht1
        inc a
        ld (en_ph),a
        ld a,4
        ld (en_frame),a
        ld hl,0
        ld (en_vx),hl
        call th_side
        ld (en_face),a
tht1:
        ld a,(en_ph)
        cp 2
        ret z
        ld hl,en_anim
        ld a,(hl)
        or a
        jr z,tht2
        dec (hl)
        ret
tht2:
        ld (hl),2
        ld hl,en_frame
        inc (hl)
        ld a,(hl)
        cp 7
        jr z,th_release
        cp 9
        ret c
        ld (hl),8
        ld a,2
        ld (en_ph),a
        ret
th_release:
        ld hl,(en_x)            ; x - his x: its sign the grenade's way
        ld de,(rx)
        or a
        sbc hl,de
        push af
        call abs_hl
        ld de,-32
        add hl,de
        jr c,thr1
        ld hl,0
thr1:
        add hl,hl               ; (in 8.8: / 64)
        add hl,hl
        pop af
        jr c,thr2               ; (he is right of it: +)
        call th_neg
thr2:
        ex de,hl
        ld hl,(en_y)
        ld bc,-48
        add hl,bc
        ld b,h
        ld c,l
        ld hl,(en_x)
        ld a,0FBh               ; (vy -5)
        call gr_spawn
        jr nc,thr3
        ld a,1                  ; (+$38: one thrown)
        ld (en_fire),a
        ret
thr3:
        ld a,6
        ld (en_frame),a
        xor a
        ld (en_anim),a
        ret

th_neg:                         ; HL = -HL
        ld a,h
        cpl
        ld h,a
        ld a,l
        cpl
        ld l,a
        inc hl
        ret

th_dead:                        ; killed before his first throw (+$38 clear): his grenade falls from
        ld a,(en_fire)          ; (x, y - 32), 2 px a tick his way; then his hop
        or a
        jp nz,x_dh
        inc a
        ld (en_fire),a
        ld hl,(en_y)
        ld bc,-32
        add hl,bc
        ld b,h
        ld c,l
        ld de,00200h
        ld a,(en_face)
        or a
        jr z,thd1
        ld de,-00200h
thd1:
        ld hl,(en_x)
        xor a
        call gr_spawn
        jp x_dh

; --- the grenade: a bullet (eb_tab) of type GR_FLY-GR_FLY+7 in flight (its frames' counter in the low
; bits) or GR_ROLL+1-GR_ROLL+18 rolling (its ticks left); its sprite by +1 (16-19: kinds 14-17, its
; frames 1-4, 2 ticks each); its bullet's place is 7 px above the object's (x, y - 7: the bullet's
; sprite is centred, the grenade's cell has its lowest row on y).
; (GR_FLY, GR_ROLL: msx/equ.inc)

gr_spawn:                       ; HL = x, BC = y, DE = x speed (8.8), A = y speed's whole part: the
        push af                 ; grenade in a free bullet (carry); NC: none free
        push hl
        ld ix,eb_tab
        ld h,EB_N
grs1:
        ld a,(ix+0)
        or a
        jr z,grs2
        push de
        ld de,EB_LEN
        add ix,de
        pop de
        dec h
        jr nz,grs1
        pop hl
        pop af
        or a
        ret
grs2:
        pop hl
        pop af
        ld (ix+0),GR_FLY
        ld (ix+1),16
        ld (ix+2),0
        ld (ix+3),l
        ld (ix+4),h
        ld (ix+5),0
        ld hl,-7
        add hl,bc
        ld (ix+6),l
        ld (ix+7),h
        ld (ix+8),e
        ld (ix+9),d
        ld (ix+10),0
        ld (ix+11),a
        ld (ix+12),0
        ld (ix+13),0
        ld a,008h               ; (obj_1e's first tick: sound $08)
        call sfx
        scf
        ret

; Its tick (obj_1e $A626), from eb_update after the bullets' move (x and y by +8, +10) and their view
; test: in flight gravity 48/256 px a tick (+$3000 of 16.16), at most 7; on the street (the probe's
; $81, $8C or $8D under it: y 479 in maps 1 and 5; it passes the ledge, $82) it rolls 2 px a tick its
; way for 18 ticks, then explodes
; ($4D52: its death script $5098, F2,1: the explosion $0E at x, y + 8; here the 2/3 explosion at x, y
; in a free sprite slot, its middle 16 above, the arcade's 24: the same; no slot free: the bullets'
; spark), no points. A target (+$27 3 in flight, 7 rolling: his shots, his punch and its touch, as
; obj_step3-5 meet an object; gr_hit): shot or punched, or touching RoboCop ($D0DE: x, y, half 4 x 4;
; he loses 10, $599C, x DAMAGE_X), it explodes at once and pays 100 (twice in a tick with both).
x_gr_tick:                      ; IX -> the grenade's bullet; then on to the next (ebu9)
        ld a,(ix+0)
        cp GR_ROLL
        jr nc,grt_roll
        inc a
        and 7
        or GR_FLY
        ld (ix+0),a
        call grt_frame
        ld l,(ix+10)
        ld h,(ix+11)
        ld de,48
        add hl,de
        bit 7,h
        jr nz,grt1
        ld a,h
        cp 7
        jr c,grt1
        ld hl,00700h
grt1:
        ld (ix+10),l
        ld (ix+11),h
        call gr_land            ; its ground (msx/bullets.asm): the street, the bullet's y at FLOOR_Y - 8
        jr nc,grt_touch         ; (the grenade's at 479); HL its y there
        ld (ix+6),l
        ld (ix+7),h
        xor a
        ld (ix+5),a
        ld (ix+10),a
        ld (ix+11),a
        ld (ix+8),a
        ld (ix+0),GR_ROLL+18
        ld a,(ix+9)             ; 2 px a tick its way
        rla
        ld a,2
        jr nc,grt2
        ld a,-2
grt2:
        ld (ix+9),a
        jr grt_touch
grt_roll:
        dec a
        ld (ix+0),a
        cp GR_ROLL
        jr z,grt_boom
        call grt_frame
grt_touch:
        ld a,FAR18_BANK          ; his shots, his punch, its touch (msx/m1far.asm gr_hit): NZ, it ends
        call mapa
grt_h:  call gr_hit18           ; (jy5: on map 4 gr_hit4: msx/v9k/v9gate4.asm r4_ram, in this RAM copy)
        if V9K
        if (thw2-X5_TW) | (th_end-X5_TE)
        error "msx/thrower.asm: thw2 or th_end is not msx/equ.inc's X5_TW, X5_TE"
        endif
        if gr_spawn-X5_GS
        error "msx/thrower.asm: gr_spawn is not msx/equ.inc's X5_GS"
        endif
        if grt_h-X4_S5
        error "msx/thrower.asm: grt_h is not msx/ram.inc's X4_S5"
        endif
        endif
        jr z,grt9
grt_boom:
        ld a,025h               ; (its death's explosion, explosion_spawn: sound $25)
        call sfx
        ld l,(ix+6)
        ld h,(ix+7)
        ld de,7
        add hl,de
        ex de,hl
        ld l,(ix+3)
        ld h,(ix+4)
        push ix
        call bm_reqc            ; (the play field's explosion, msx/boom.asm)
        pop ix
        ld (ix+0),0             ; (the explosion shows it: the bullet is free)
        jr c,grt9
        ld (ix+0),GR_FLY        ; none: the bullets' spark, 4 ticks
        ld (ix+12),4
grt9:
        jp ebu9

; --- ED-209 (msx/ed209.asm, in the far bank): its tick and its picture's VDP commands
x_edt:                          ; (the tick) its tick
        ld a,FAR_BANK
        call mapa
        jp ed_tick
x_edf:                          ; (feed_step, before the scroll's work) NZ while a job runs (ed_job, or
        ld a,(ED_PH+6)          ; ED-209's picture's, ex_job): its next command when the VDP is idle
        ld hl,ex_job
        or (hl)
        ret z
        call vdp_busy
        rrca
        jr c,xef1
        ld a,FAR_BANK
        call mapa
        call ed_feed
xef1:
        or 1
        ret

grt_frame:                      ; A = its counter or ticks: its sprite 16 + (A / 2 & 3)
        rra
        and 3
        add a,16
        ld (ix+1),a
        ret
