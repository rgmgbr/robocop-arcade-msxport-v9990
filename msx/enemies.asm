; msx/enemies.asm (included by msx/game.asm): the enemies' lives: the spawn list, the slots, the
; street thug, the gunman up high.

; --- the enemies' lives (M3): the spawn list (task_07), then each slot's tick as task_19 runs an
; object: its type's action (the street thug's walk, obj_2b; the gunman, obj_02), or the bounce off
; RoboCop (obj_run_c); its move and removal (obj_after); his shots, his punch and its touch
; (obj_step3-5); its death (obj_step6). docs/ARCADE_ANALYSIS.md, "The objects' AI".
        if LAB == 94
lab_bike:
        ld a,(cur_slot)
        or a
        jp nz,en_step
        ld a,(en_type)
        cp 005h
        jp nz,en_step
        ld a,1
        ld (en_hid),a
        ret
        endif
en_update:                      ; the spawner's queues, then each slot: its block in at en_on, a free one
        if V9K                  ; takes its oldest waiting enemy, its tick, its sprites' bands and pairs
        call g_spw              ; (K4f: the tick counted first for the crowd gate, msx/v9k/v9gate.asm)
        else
        call spawner
        endif
        ld hl,sl_blk            ; (en_prep), its block back; after the street slot its hostage, the slot H
        ld (db_own0),hl         ; (msx/ramx.asm h_step: her sprites through its draw block, db_own0)
        ld hl,gr_close          ; (en_prep), its block back; a grenade within his fist (eb_update, before)
        ld a,(hl)
        ld (close_any),a
        xor a
        ld (hl),a
        ld (e_nb),a
        ld (e_m),a
        ld (cur_slot),a
eu_slot:
        call pump
        call sl_in
        ld a,(en_on)
        or a
        call z,sp_turn
        ld a,(en_flash)         ; a hit's flash ticks
        or a
        jr z,eu0
        dec a
        ld (en_flash),a
eu0:
        xor a
        ld (en_close),a         ; (task_19 clears $FFB3C6's bits 0-4 each tick)
        call en_wait            ; task_19 waits while he draws his gun ($FFB3CA bits 0-1); (F7e) meanwhile
        jr nz,eu_w              ; en_hid stays as its last tick left it: the motorcycle, drawn by the VDP,
        xor a                   ; showed as sprites through a clear's holster (map 4's: 10 on a line)
        ld (en_hid),a
        if LAB == 94            ; (lab 94, never shipped: the street slot's motorcycle stands as the lab
        call lab_bike           ; puts it, off the sprite plane)
        else
        call en_step
        endif
eu_w:
        ld a,(en_close)
        ld hl,close_any
        or (hl)
        ld (hl),a
        call en_prep_h          ; (FIX27: slot 1's killed gunman waits for his field picture's erase)
        ld a,(cur_slot)         ; (the street slot's pairs come first in e_tl: cut_hold's)
        or a
        jr nz,eu2
        ld a,(e_m)
        ld (e_m0),a
eu2:
        call pump
        call sl_out
        ld a,(cur_slot)         ; (after the street slot: its hostage's step, or her spawn with her taker;
        or a                    ; maps 2-7: msx/ramx.asm h_step, F5's b2)
        jr nz,eu3
        ld a,(h_on)
        ld hl,h_rec
        or (hl)
        call nz,h_step
eu3:
        ld hl,cur_slot
        inc (hl)
        ld a,(hl)
        cp 2
        jr c,eu_slot
eu_fo:                          ; the field slots (field.asm): the gunmen up high, drawn into the play
        call sl_ptr             ; field; a killed one's fall goes to sprite slot 1 (a free slot with
        ld a,(hl)               ; none waiting: passed over, its block left as it is)
        or a
        jr nz,euf1
        ld a,(sp_q+2*SPQ_LEN)
        or a
        jr z,euf2
        call fo_free            ; (its last gunman's picture still to be erased: the slot waits;
        jr nz,euf2              ; fo_lim gunmen up high already: the next one waits)
        call fo_count
        ld hl,fo_lim
        cp (hl)
        jr nc,euf2
euf1:
        call sl_in
        ld a,(en_on)
        or a
        call z,sp_turn
        ld a,(en_flash)
        or a
        jr z,euf0
        dec a
        ld (en_flash),a
euf0:
        xor a
        ld (en_close),a
        ld (en_hid),a
        call en_wait
        call z,en_step
        call fo_handover
        ld a,(en_close)
        ld hl,close_any
        or (hl)
        ld (hl),a
        call sl_out
euf2:
        ld hl,cur_slot
        inc (hl)
        ld a,(hl)
        cp 2+FO_N
        jr c,eu_fo
eu_xs:                          ; (K2a) the crowd slots (maps 1-2): street thugs beyond the street slot, at once
        if CROWDS == 0          ; (K3e) CROWDS=0: release 1.0.0's caps (the one street slot; docs/V9990_CROWDS.md),
        jp rp_tick              ; for a V9990 build whose lines would carry more than 16 sprites
        endif
        ld a,(st_map)           ; as the arcade's (docs/V9990_CROWDS.md); logic only, the old renderer draws none
        ld hl,XS_B1
        ld b,XS_S+XS_N1
        dec a
        jr z,eux1
        if V9K                  ; (m2h) map 2: its own loop with its second run (msx/ramx.asm x_xs_loop2, msx/ram.inc
        dec a                   ; XS_N2T); maps 3-7 none. The same 9 bytes: map 1 runs none of them (jr z,eux1)
eux4j:  jp nz,rp_tick           ; (jy5: on map 4 a jp nz,xs_loop2: msx/v9k/v9gate4.asm r4_on)
        jp xs_loop2
        nop
        nop
        else
        ld hl,XS_B2
        ld b,XS_S+XS_N2
        dec a
        jp nz,rp_tick
        endif
eux1:
        ld (xs_ptr),hl
        ld a,b
        ld (xs_end),a
        ld a,XS_S
        ld (cur_slot),a
eux2:
        call pump
        call sl_in
        ld a,(en_on)
        or a
        call z,sp_turn
        ld a,(en_flash)
        or a
        jr z,eux3
        dec a
        ld (en_flash),a
eux3:
        xor a
        ld (en_close),a
        ld (en_hid),a
        call en_wait
        call z,en_step
        ld a,(en_close)
        ld hl,close_any
        or (hl)
        ld (hl),a
        call sl_out
        ld hl,(xs_ptr)
        ld de,SL_LEN
        add hl,de
        if XS_NA < XS_N1        ; (K3r) map 1's second run (msx/ram.inc XS_BB) after its first run's last slot
        ld a,(st_map)
        dec a
        jr nz,eux4
        ld a,(cur_slot)
        cp XS_S+XS_NA-1
        jr nz,eux4
        ld hl,XS_BB
eux4:
        endif
        ld (xs_ptr),hl
        ld hl,cur_slot
        inc (hl)
        ld a,(xs_end)
        cp (hl)
        jr nz,eux2
        jr rp_tick
xs_adv:                         ; (K3r) IX -> crowd slot C's block: the next slot's (map 1's second run, msx/ram.inc XS_BB,
        ld de,SL_LEN            ; after the first run's last slot; msx/bike2.asm's walk)
        add ix,de
        if XS_NA < XS_N1
        ld a,c
        cp XS_S+XS_NA-1
        ret nz
        ld ix,XS_BB
        endif
        ret
        if XS_NA < XS_N1
xs_clrb:                        ; (K3r) map 1's second run of crowd slots free (msx/sprinit_far.asm sprites_init): page 0 on its
        ld a,i                  ; RAM meanwhile, the interrupts off (IM 1 would take 0038h from it before isr_install; P/V =
        push af                 ; IFF2, their state given back), then page 0 as it was
        di
        in a,(0A8h)
        push af
        or 3
        out (0A8h),a
        ld hl,XS_BB
        ld de,XS_BB+1
        ld bc,(XS_N1-XS_NA)*SL_LEN-1
        ld (hl),0
        ldir
        pop af
        out (0A8h),a
        pop af
        ret po
        ei
        ret
        endif
rp_tick:                        ; the replacements to come: at their time, into the field slots' queue
        ld hl,rp_tab            ; (the tick after: obj_02_again's new object, behind its maker in the
        ld b,RP_N               ; table, runs from his death's 25th tick, MAME m1n: deaths at 971 and
rpt1:                           ; 973, made at 995 and 997, first run 996 and 998)
        ld a,(hl)
        or a
        jr z,rpt2
        inc hl
        dec (hl)
        dec hl
        jr nz,rpt2
        ld (hl),0
        dec a
        or 080h                 ; (bit 7: a replacement, en_spawn)
        push hl
        push bc
        ld b,a
        ld c,2
        call spq_of
        call sq_push
        pop bc
        pop hl
rpt2:
        inc hl
        inc hl
        djnz rpt1
        ret

en_wait:                        ; Z when task_19 runs the objects this tick: not while he draws or holsters
        ld a,(st_step)          ; his gun ($FFB3CA bits 0-1), but in a round's first tick (st_step 3: the
        cp 3                    ; arcade's task_19 runs while stage_tune's step is 1, $473C: the objects run
        ret z                   ; once, then wait for the draw's end; msx/gameinit_far.asm robo_init)
ew_s:   ld a,(r_seq)            ; (nf6: on map 3 a call of J5_WS: they go on through the stage's end)
        and 3
        ret

rp_add:                         ; A = a record + 1: its replacement in 25 ticks (rp_tick), if an entry is
        ld hl,rp_tab            ; free
        ld b,RP_N
rpa1:
        inc (hl)
        dec (hl)
        jr z,rpa2
        inc hl
        inc hl
        djnz rpa1
        ret
rpa2:
        ld (hl),a
        inc hl
        ld (hl),25
        ret

sl_ptr:                         ; HL -> the current slot's block (sl_tab; DE kept)
        ld a,(cur_slot)
sl_ptr_a:                       ; (A = a slot; PACE1: DE untouched, the flags not kept)
        cp XS_S                 ; (K2a) a crowd slot: the working one's block (only that one is asked for)
        jr nc,slp_x
        add a,a
        add a,sl_tab&255
        ld l,a
        adc a,sl_tab/256
        sub l
        ld h,a
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ret
slp_x:
        ld hl,(xs_ptr)
        ret
sl_tab:                         ; the slots' blocks: the sprites' two, the field slots' FO_N
        dw sl_blk,sl_blk+SL_LEN
        dw fo_blk,fo_blk+SL_LEN,fo_blk+2*SL_LEN,fo_blk+3*SL_LEN,fo_blk+4*SL_LEN
SL_TABN:   equ ($-sl_tab)/2    ; (2 + FO_N: tools/mkrom.py checks it)
        if (sh_hit&255)+NSHOTS > 256
        error "msx/enemies.asm: sh_hit crosses a page (w2_bit)"
        endif
ldi8:   macro                   ; (eight LDIs)
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        endm
sl_copyb:                       ; (F7s1) LDIR's SL_LEN bytes from HL to DE as LDIs, BC 0 at the end as LDIR's
        ld bc,SL_LEN
sl_copy:                        ; SL_LEN LDIs: HL -> DE, entered SL_LEN from the end (16 T a byte against
        ldi8                    ; LDIR's 21; SL_LEN <= 48: tools/mkrom.py checks it; F7j: 41, the 7 LDIs
        ldi8                    ; never run before it taken out for the fixed code's room)
        ldi8
        ldi8
        ldi8
        ldi
slc_end:
        if SL_LEN-41
        error "msx/enemies.asm: sl_copy holds 41 LDIs, SL_LEN differs"
        endif
        ret
sl_in:
        call sl_ptr
        ld de,en_on
        jp slc_end-2*SL_LEN
sl_out:
        call sl_ptr
        ex de,hl
        ld hl,en_on
        jp slc_end-2*SL_LEN
db_ptr:                         ; IY -> the current slot's draw block (the hostage's slot H, 7: the street
        ld a,(cur_slot)         ; slot's, docs/F5_DESIGN.md 7.1)
        or a
        ld iy,db_blk
        ret z
        cp 7
        ret z
        ld iy,db_blk+DB_LEN
        ret

en_step:
        ld a,(en_on)
        or a
        ret z
TGB_EN:    equ 7                ; (m2rel) a release keeps the test build's block's room (msx/isr.asm TGB_IV)
        if TAG
et_tg:
        xor a                   ; a test build: key 5 held keeps it where it is
        call kb_row
        bit 5,a
        ret z
        if $-et_tg-TGB_EN
        error "msx/enemies.asm: en_step's test build's block is not TGB_EN bytes (a release's room for it)"
        endif
        else
        jr $+TGB_EN             ; (m2rel) a release: the block's room, skipped
        ds TGB_EN-2
        endif
        ld a,(cur_slot)         ; (b6b) map 2's van: the street slot's passenger on its way out of the van
        or a                    ; (VN_WO ticks: msx/van.asm x_vb_run, obj_run_b $49B0) instead of its type's
        jr nz,et0               ; tick, its move and its hits
        ld a,(st_bbank)
        or a
        jr z,et0
        ld a,(ED_PH)
        cp 2
        jr c,et0
        ld a,(VN_WO)
        or a
        ld hl,van_wo
        jp nz,bb_call
et0:
        ld hl,(en_bounce)       ; bounced off him: it only slows down (obj_run_c)
        ld a,h
        or l
        jr z,et1
        call en_slow
        jr et2
et1:
        call en_ai              ; (its type's handler: obj_02 runs for a killed gunman too)
et2:
        ld a,(cur_slot)         ; (a killed gunman still in his field slot keeps his place: he falls
        cp 2                    ; once in sprite slot 1, msx/field.asm fo_handover)
        jr c,ets3
        cp XS_S                 ; (K2a) a crowd slot's: as the street slot's
        jr nc,ets3
        ld a,(en_dead)
        or a
        jr nz,ets4
ets3:
        call en_move            ; obj_after
ets4:
        ld a,(en_on)
        or a
        ret z
        ld a,(en_dead)
        or a
        jp nz,en_death
        call en_hits            ; obj_step3-5
        ld a,(en_dead)
        or a
        ret z
        jp en_death             ; (killed this tick: its death starts at once)

en_slow:                        ; obj_run_c ($59CA): the bounce goes 2 px a tick towards 0. From above 0: past 0 (a
        ld hl,(en_bounce)       ; borrow) it stops and its x speed with it; reaching 0 it keeps the speed, which
        ld de,0200h             ; obj_after moves it by in that tick (a killed thug's flight: K3q). From below 0 it
        bit 7,h                 ; only adds 2 (the clear after an overflow there never comes): the speed is kept,
        jr nz,esl1              ; and past 0 the next tick's step from above stops it
        or a
        sbc hl,de
        jr nc,esl2
        ld hl,0
        ld (en_vx),hl
        jr esl2
esl1:
        add hl,de
esl2:
        ld (en_bounce),hl
        ret

en_ai:                          ; its type's action: the thugs $2B and $01 and the gunman $02 here, the
        ld a,(en_type)          ; others from RAM3 (msx/thrower.asm x_ai3: the motorcycle, its explosions
        cp 002h                 ; and wheels, the thrower and his grenade; then a type of the map's type
        jp z,gm_ai              ; bank, ty_ai_x)
        cp 001h
        jp z,o1_ai
        if LAB == 93
        jp ai3                  ; (lab 93, never shipped: $2B too, through the type bank's ty_ai and the
        else                    ; record that lab gives it, which comes back to ai_2b)
        cp 02Bh
ai_2bj: jp nz,ai3               ; (jy5: a jp in map 4's rounds, msx/v9k/v9gate4.asm r4_on: its record there, tr_2b4)
        endif
ai_2b:                          ; (the street thug, obj_2b)
        ld a,(en_dead)          ; (killed: its hop, msx/thrower.asm x_dh)
        or a
        jp nz,dh
        ld a,(en_ticks)         ; obj_2b: the next (action, ticks) of its variant's script when the
        or a                    ; ticks run out (variant 1: only the walk, 255 ticks; it is off the
        jr nz,ea1               ; screen long before)
        ld a,1
        ld (en_act),a
        ld a,255
        ld (en_ticks),a
        xor a
        ld (en_ph),a
        ld (en_anim),a
ea1:
        ld a,(en_ph)            ; the walk (obj_2b_walk $6AD6): on its first tick it turns to his side
        or a                    ; and keeps 4 px a tick (FUN_65A6: x left of him or on it, right)
        jr nz,ea3
        inc a
        ld (en_ph),a
        ld (en_frame),a
        ld hl,(rx)
        ld de,(en_x)
        or a
        sbc hl,de
        ld hl,0400h
        ld a,0
        jr nc,ea2
        ld hl,-0400h
        inc a
ea2:
        ld (en_vx),hl
        ld (en_face),a
ea3:
        ld a,(en_anim)          ; its frames 1-4, 3 ticks each (FUN_6B0E, on the ground)
        or a
        jr nz,ea4
        ld a,3
        ld (en_anim),a
        ld a,(en_frame)
        inc a
        cp 5
        jr c,ea5
        ld a,1
ea5:
        ld (en_frame),a
ea4:
        ld hl,en_anim
        dec (hl)
        ret

en_move:                        ; obj_after: x by the bounce while there is one, else by its speed (8.8);
        ld a,(ty_any)           ; (a type of the map's type bank: its own margins, msx/far6.asm ty_move)
        or a
        call nz,ty_mv_x
        ld a,(en_type)          ; gone at or left of the camera - 128, or right of its right + 128, and
        cp 001h                 ; at or above its y - 128, or under its y + 384 (the margins at $78EA,
        jr z,em0                ; 128 for the ported types; F4b-2: the y by cam_y); a killed gunman
em_f1:  ld a,(st_flags)         ; falls (maps 1 and 5: to the street, en_fall; the vertical maps: the
        rrca                    ; ground probes of type $01's gravity, o1_phys, for anyone in the air);
        jr c,em0                ; type $01 has gravity and the ground probes (o1_phys)
        ld a,(en_air)
        or a
        call nz,en_fall
em0:
        ld de,(en_bounce)
        ld a,d
        or e
        jr nz,em1
        ld de,(en_vx)
em1:
        ld a,d
        rla
        sbc a,a
        ld b,a
        ld c,d
        ld a,(en_xf)
        add a,e
        ld (en_xf),a
        ld hl,(en_x)
        adc hl,bc
        ld a,(en_type)          ; (b4e, T1-07) type $01 in maps 2-7: obj_after's wall probe (msx/obj01.asm
        cp 001h                 ; o1_wall: HL the x to keep); b5b: the motorcycle's too ($05, 42 px ahead)
        jr z,em_w
        cp 005h
em_w:
        call z,o1_wall
em_x:   ld (en_x),hl            ; (jy5: on map 4 a call of J4_MX)
        ld de,(cam_x)
        or a
        sbc hl,de               ; x - the camera + 256
        jr c,em_gone
        ld de,129
        or a
        sbc hl,de
        jr c,em_gone            ; x <= the camera - 128
        ld de,512
        or a
        sbc hl,de
        jr nc,em_gone           ; x > the camera + 384
        ld a,(en_type)
        cp 001h
        jr z,em_o1
em_f2:  ld a,(st_flags)
        rrca
        jr nc,en_ywin
        ld a,(en_air)
        or a
        jr z,en_ywin
        jr em_ph
em_o1:
        ld a,(en_var)           ; (a rider, variant 5: no gravity, the van's speeds carry it; F5_DESIGN 7.5)
        cp 5
        jr z,en_ywin
em_ph:
        call o1_phys
en_ywin:                        ; (sp_turn too) y - cam_y + 127 from 0 to 511, else gone: in maps 1 and 5
        ld hl,(en_y)            ; (cam_y 256) y 129-640, where every enemy stays (jy5: map 4's conveyor: a call of J4_YW)
        ld de,(cam_y)
        or a
        sbc hl,de
        ld de,127
        add hl,de
        ld a,h
        cp 2
        ret c
em_gone:
        xor a
        ld (en_on),a
        ret

en_hits:                        ; its box ($D334 by type, then by frame): the thugs x, y - 30, half 8 x 30
        ld a,(ty_any)           ; (a type of the map's type bank: its record's, msx/far6.asm ty_hits)
        or a
        call nz,ty_ht_x
        ld a,(en_type)          ; (frame 5: y - 17, 8 x 17; $D428, $D432); the gunman y - 12, 10 x 12
        cp 002h                 ; ($D44E), and only once up and aiming (obj_step3 wants +$27 bits 0, 1,
        jr nz,eh_thug           ; 3: obj_02 sets 3 there; rising, none)
        ld a,(en_act)
        cp 1
        ret nz
        ld de,-12
        ld bc,10*256+12
        jr eh0
eh_thug:                        ; ($D3E8 by frame: 1-4, 6-8, 10-16; 5 crouched; 9 in the air: y - 24, 8 x 24)
        cp 001h                 ; $01 at its doorway (+$18 FFh, FEh: +$27 0): no target, no touch
        jr nz,eh_t0
        ld a,(en_act)
        cp 0FEh
        ret nc
        ld a,001h
eh_t0:
        cp 00Eh                 ; an explosion, the bike's wheels: nothing (+$27 0)
        ret z
        cp 006h
        ret z
        cp 005h                 ; the motorcycle: x, y - 26, half 8 x 26 ($D4CC, every frame)
        jr z,eh_bike
        ld de,-30
        ld bc,8*256+30
        ld a,(en_frame)
        cp 5
        jr nz,eh_t9
        ld de,-17
        ld c,17
        jr eh0
eh_t9:
        cp 9
        jr nz,eh0
        ld de,-24
        ld c,24
        jr eh0
eh_bike:
        ld de,-26
        ld bc,8*256+26
eh0:
        ld hl,(en_y)
        add hl,de
        ld (bx_b+2),hl
        ld hl,(en_x)
        ld (bx_b),hl
        ld a,b
        ld (bx_b+4),a
        ld a,c
        ld (bx_b+5),a
eh1:                            ; 1. his shots (obj_step3): each by its kind's boxes ($CB0E), the shot spent,
        call shot_hit           ; damage 1 ($4B70); weapon 2's (F5's b4b) going on, 4, no sound; until one
        jr z,eh_p0              ; kills it (F7c: weapon 3's, 12)
        cp 1
        jr nz,eh1d
        ld a,4                  ; (obj_step3: the armoured, $1D)
        call en_sfx
        ld a,1                  ; weapon 0's damage ($4B70)
eh1d:
        call en_damage
        ld a,(en_dead)          ; (dead: obj_step3 stops there; obj_step4 and 5 still run: task_19
        or a                    ; tested +$16 before step 2, and an obj_damage at energy 0 pays again)
        jr z,eh1
eh_p0:
        ld a,(en_type)          ; (the gunman up high: neither his fist nor his body reach it)
        cp 002h
        ret z
        ld a,(r_aim)            ; 2. his punch (obj_step4): his fist (aiming up: none, $C924)
        or a
        jr z,eh_touch
        call fist_box
        call box_hit
        push af
        ld a,(r_f236)
        bit 1,a
        jr z,ep3                ; not punching
        ld a,(r_state)
        cp 2
        jr c,ep4
ep3:
        xor a
        ld (en_hitp),a
        pop af
        jr z,eh_touch
        ld a,1                  ; within his fist ($FFB3C6 |= 4): his attack punches
        ld (en_close),a
        jr eh_touch
ep4:
        pop af
        jr z,eh_touch
        ld a,(en_hitp)
        or a
        jr nz,eh_touch          ; (this punch has hit it already)
        inc a
        ld (en_hitp),a
        if V9K
        call pk_set             ; (K3k) its spark (punch_spark_at, before the sound as obj_step4 $5570)
        endif
        ld a,3                  ; (obj_step4: $3F on the thugs, else $0B)
        call en_sfx
        ld a,4                  ; a punch's damage (killed: its touch still runs, MAP2_TRUTH 2.1)
        call en_damage
eh_touch:                       ; 3. its touch (obj_step5): not during the gun's draw, nor his state 4,
        ld a,(r_seq)            ; nor while it bounces; 24 ticks between touches
        and 3
        ret nz
        ld a,(r_state)
        cp 4
        ret z
eht_6:  cp 6                    ; (nf5: on map 3 no test of it: msx/v9k/v9gate5.asm j5_hook)
        ret z
        ld hl,(en_bounce)
        ld a,h
        or l
        ret nz
        ld a,(en_cool)
        or a
        jr z,et_t1
        dec a
        ld (en_cool),a
        ret
et_t1:
        call robo_body
        call box_hit
        ret z
        ld a,24
        ld (en_cool),a
        call bk_loss            ; his loss ($599C by type: the thugs 3, the bike 6) x DAMAGE_X
        call robo_loss
        ld a,1                  ; the thugs die of their touch, the bike loses 1 ($4D24)
        call en_damage
        ld a,(en_type)          ; the bike does not bounce off him ($585A: 4; his knock-back instead,
        cp 005h                 ; asked by bk_loss: msx/knock.asm)
        ret z
        ld hl,(en_x)            ; and it bounces off him at 12 px a tick ($585A < 0: $58B6)
        ld de,(rx)
        or a
        sbc hl,de
        ld hl,0C00h
        jp p,et_t3
        ld hl,-0C00h
et_t3:
        ld (en_bounce),hl
        ret

fist_box:                       ; A = r_aim (not 0): bx_a = his fist: 19 px ahead (r_aim bit 2: behind),
        ld hl,(rx)              ; at y - 45 (crouched y - 34), half 11 x 12 ($C91A, $C910)
        ld de,19
        bit 2,a
        jr z,fb1
        ld de,-19
fb1:
        add hl,de
        ld (bx_a),hl
        ld hl,(ry)
        ld de,-45
        ld a,(r_dir)
        cp 4
        jr nz,fb2
        ld de,-34
fb2:
        add hl,de
        ld (bx_a+2),hl
        ld a,11
        ld (bx_a+4),a
        ld a,12
        ld (bx_a+5),a
        ret

        if V9K
pk_set:                         ; (K3k) his punch lands (obj_step4 $5570, solid_punch $1A618: punch_spark_at $5BBA):
        push af                 ; the spark at his fist's box's centre 12 px further on his side, $FFB26D = $80
        push bc
        push de
        push hl
        ld a,(r_aim)
        call fist_box
        ld hl,(bx_a)
        ld de,12
        ld a,(r_aim)
        bit 2,a
        jr z,pks1
        ld de,-12
pks1:   add hl,de
        ld (pk_x),hl
        ld hl,(bx_a+2)
        ld (pk_y),hl
        ld a,80h
        ld (pk_f),a
        pop hl
        pop de
        pop bc
        pop af
        ret

sk_put:                         ; (K3n) IX = his spent shot (weapons 0, 1), A = pk_f: shot_spark $1146A's picture, $167,
        ld (pk_f),a             ; for one tick two ticks after the tick it is spent (MAME: the arcade draws it that
        ld l,(ix+2)             ; tick, then spends it): on the street at its place (C3h), after a hit one step on
        ld h,(ix+3)             ; (CBh: the port tests the hit before the move; msx/v9k/v9r.asm obj_spark); HL lost
        ld (pk_x),hl
        ld l,(ix+5)
        ld h,(ix+6)
        ld (pk_y),hl
        ld a,(ix+0)
        ld (sk_c),a
        ret

pk_tick:                        ; (K3k) player_spark $19260, in his task after his frame (before the objects' tick,
        xor a                   ; which may land a punch for the next): while bit 7, shown and counted; gone at 4
        ld (pk_vis),a
        ld a,(pk_f)
        bit 7,a
        ret z
        bit 6,a                 ; (K3n) a shot's spark on the street: a tick hidden first
        jr z,pkt0
        res 6,a
        ld (pk_f),a
        ret
pkt0:   ld (pk_vis),a
        inc a
        bit 2,a
        jr z,pkt1
        xor a
pkt1:   ld (pk_f),a
        ret
        endif

robo_body:                      ; bx_a: his body ($C92E, task_08): in the air y - 32, 4 x 24; crouched
        ld hl,(rx)              ; y - 20, 4 x 20; else y - 26, 4 x 26
        ld (bx_a),hl
        ld de,-32
        ld bc,4*256+24
        ld a,(r_state)
        cp 1
        jr z,rb1
        ld de,-20
        ld bc,4*256+20
        ld a,(r_dir)
        cp 4
        jr z,rb1
        ld de,-26
        ld bc,4*256+26
rb1:
        ld hl,(ry)
        add hl,de
        ld (bx_a+2),hl
        ld a,b
        ld (bx_a+4),a
        ld a,c
        ld (bx_a+5),a
        ret

shot_hit:                       ; bx_b: an object's box: the first of his shots on it ($CB0E's boxes by
        ld ix,shots             ; kind) is spent (weapons 0 and 1, obj_step3) and one less is on the screen:
        ld b,NSHOTS             ; NZ, A 1; weapon 2's (codes 8-15, F5's b4b) goes on, once through the
sth1:                           ; working slot (sh_hit): NZ, A 4; weapon 3's (codes 48-63, F7c: $CC86's one box
        push bc                 ; for every direction, (0, 0, 24, 24)) the same way: NZ, A 12; none: Z
        ld a,(ix+0)
        cp 0FFh
        jp z,sth5               ; (PACE1: the loop's body past a relative jump's reach)
        ld b,a                  ; (PACE1) out of reach: |box x - shot x| >= its half width + 33 (every shot
        ld e,(ix+2)             ; box has |dx| + w <= 24), the shot passed over; a miss leaves nothing
        ld d,(ix+3)             ; behind (no caller reads bx_a after a Z return)
        ld hl,(bx_b)
        or a
        sbc hl,de
        call abs_hl
        ld a,(bx_b+4)
        add a,33
        ld e,a
        ld a,0
        adc a,a                 ; (any half width: DE = w + 33 whole, CF 0)
        ld d,a
        sbc hl,de
        jr nc,sth5
        ld a,b
        cp 48
        jr nc,sth_w3
        ld e,a
        ld d,0
        ld hl,shot_kind3
        add hl,de
        ld a,(hl)
        add a,a
        ld e,a
sth_pb:                         ; (m2h4) map 2: a call of msx/far6.asm's W1_GO here, in the turbo R's RAM copy of page 1
        ld hl,shot_boxes        ; (m4_w1on, from map 2's solids tick; W1_GO puts these 3 bytes back off map 2): weapon 1's
        ld a,(ix+0)             ; own boxes ($CB0E -> $CB96); the label changes no byte
        and 0F8h
        cp 8
        jr nz,sth1b
        call w2_bit             ; (weapon 2: once through this slot)
        and (hl)
        jr nz,sth5
        ld hl,shot_boxes2
sth1b:
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
sth_b:
        ld b,(hl)
        inc hl
sth2:
        push bc
        ld a,(hl)               ; dx
        inc hl
        push hl
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld l,(ix+2)
        ld h,(ix+3)
        add hl,de
        ld (bx_a),hl
        pop hl
        ld a,(hl)               ; dy
        inc hl
        push hl
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld l,(ix+5)
        ld h,(ix+6)
        add hl,de
        ld (bx_a+2),hl
        pop hl
        ld e,(hl)               ; half w, h
        inc hl
        ld d,(hl)
        inc hl                  ; (HL -> the next box)
        ld (bx_a+4),de
        push hl
        call box_hit
        pop hl
        pop bc
        jr nz,sth3
        djnz sth2
sth5:
        ld de,SHOT_LEN
        add ix,de
        pop bc
        dec b
        jp nz,sth1
        xor a
        ret
sth_w3:                         ; (F7c) weapon 3: once through this slot, its one box
        call w2_bit
        and (hl)
        jr nz,sth5
        ld hl,sbw3
        jr sth_b
sth3:
        pop bc
        ld a,(ix+0)
        cp 48
        ld c,12                 ; (F7c: weapon 3, damage 12)
        jr nc,sth_w2c
        and 0F8h
        cp 8
        jr z,sth_w2
        if V9K
        ld a,0CBh               ; (K3n) its spark two ticks on, one step further (shot_spark $1146A)
        call sk_put
        endif
        ld (ix+0),0FFh          ; the shot is spent (weapon 0), one shot less on the screen
        ld hl,r_nshots
        ld a,(hl)
        or a
        jr z,sth4
        dec (hl)
sth4:
        ld a,1
        or a
        ret
sth_w2:
        ld c,4
sth_w2c:
        call w2_bit             ; weapons 2 and 3: this slot marked, the shot goes on
        or (hl)
        ld (hl),a
        ld a,c
        or a
        ret
w2_bit:                         ; IX -> shot k: HL -> sh_hit + k, A = the working slot's bit (DE kept)
        push de
        push ix
        pop hl
        ld a,l
        sub shots&255
        rrca
        rrca
        rrca
        add a,sh_hit&255        ; (sh_hit in one page: asserted below)
        ld l,a
        ld h,sh_hit/256
        ld a,(cur_slot)
        inc a
        ld e,a
        ld a,080h
w2b1:
        rlca
        dec e
        jr nz,w2b1
        pop de
        ret

box_hit:                        ; boxes A and B (centre x, y; half w, h): NZ when they overlap
        ld hl,(bx_a)            ; (FUN_7DC2: |dx| < wa + wb and |dy| < ha + hb)
        ld de,(bx_b)
        or a
        sbc hl,de
        call abs_hl
        ld a,(bx_a+4)
        ld e,a
        ld a,(bx_b+4)
        add a,e
        ld e,a
        ld d,0
        or a
        sbc hl,de
        jr nc,bh0
        ld hl,(bx_a+2)
        ld de,(bx_b+2)
        or a
        sbc hl,de
        call abs_hl
        ld a,(bx_a+5)
        ld e,a
        ld a,(bx_b+5)
        add a,e
        ld e,a
        ld d,0
        or a
        sbc hl,de
        jr nc,bh0
        ld a,1
        or a
        ret
bh0:
        xor a
        ret

abs_hl:
        bit 7,h
        ret z
        ld a,h
        cpl
        ld h,a
        ld a,l
        cpl
        ld l,a
        inc hl
        ret

en_damage:                      ; A = the damage (FUN_4BA2): its energy less it; at 0 it dies (+$16):
        ld c,a                  ; it stops, its death script from its first step; a flash of 2 ticks
        ld a,(en_type)          ; (+$2B, palette 15) but for type $01
        dec a
        jr z,edm0
        ld a,2
        ld (en_flash),a
edm0:
        ld a,(en_hp)
        sub c
        jr nc,edm1
        xor a
edm1:
        ld (en_hp),a
        or a
        ret nz
        ld a,(en_type)          ; (a gunman's replacement, 24 ticks into his death: obj_02 $6770's
        cp 002h                 ; +$47, at most once: rp_add)
        jr nz,edm2
        ld a,(en_hitp)
        or a
        call nz,rp_add
        xor a
        ld (en_hitp),a
edm2:
        ld a,1
        ld (en_dead),a
        xor a                   ; (obj_damage's cry: msx/sound.asm x_en_snd)
        call en_sfx
        ld a,(en_type)          ; its points ($FFB520 = its type, $1D5C)
        call score_add
        ld hl,0
        ld (en_vx),hl
        ld (en_vy),hl
        xor a
        ld (en_dstep),a
        ld (en_dtick),a
        ld (en_ticks),a
        jp hop                  ; its hop (FUN_5C64: msx/thrower.asm x_hop)

en_fall:                        ; a killed gunman's fall: y by its speed, gravity 1 px a tick (at most 7)
        ld de,(en_vy)           ; until the street (FLOOR_Y - 1, the thugs' line; maps 1 and 5: en_move)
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
        ld hl,(en_vy)
        ld de,0100h
        add hl,de
        ld a,h
        cp 8
        jr c,ef1
        bit 7,a
        jr nz,ef1
        ld hl,0700h
ef1:
        ld (en_vy),hl
        ld hl,(en_y)
        ld de,FLOOR_Y-1
        or a
        sbc hl,de
        ret c
        ld hl,FLOOR_Y-1
        ld (en_y),hl
        xor a
        ld (en_yf),a
        ld (en_air),a
        ld h,a
        ld l,a
        ld (en_vy),hl
        ret

; The arcade sets MXC06's flash bit on the last pose's last ticks (+$30; MAME's object log: the dead
; thug's entries carry it): the chip then draws it every other video frame, a shimmer, not a blink.
; The port draws it steadily, as it is seen (the user, 2026-11-08: the arcade's enemies do not blink).
en_death:                       ; obj_step6 ($4DAA): it stands where it fell (a bounce still slides it); each pose
        ld a,(en_type)          ; of its death script ($4FB8) for its ticks; then it goes (the bike: its
        cp 005h                 ; explosions, msx/bike.asm)
        jp z,bk_death
        ld a,(en_air)           ; (K3q) in the air its first pose is held, no tick counted, for the types of $4F5C
        or a                    ; ($01, $03, $09, $0F, $1D, $2B; MAME: a thug's frame 6, its tick 1, to his
        jr z,ed_gnd             ; landing, even while he bounces), and it keeps its x speed (the hop's, MAME's +$0A
        ld a,(en_dstep)         ; 3.0: the tick its bounce ends, obj_after moves it by that speed, en_slow); on the
        dec a                   ; ground it has none
        jr nz,ed_air
        ld a,(en_type)
        ld hl,ed_hold
        ld bc,6
        cpir
        ret z
        jr ed_air
ed_hold:
        db 001h,003h,009h,00Fh,01Dh,02Bh
ed_gnd:
        ld hl,0
        ld (en_vx),hl
ed_air:
        ld a,(en_dtick)
        or a
        jr nz,ed_dec
        ld hl,ed_first19         ; (a pose's start: at the first its cry, type $01 on the street $48, else
        call cold_jp              ; $49, $02 $49; type $01 off the street a falling type $02: msx/cold_far.asm
        ld a,(en_dstep)         ; x_ed_first, FAR4, room r2)
        add a,a
        ld e,a
        ld d,0
        ld a,(en_type)
        ld hl,death_02
        cp 002h
        jr z,ed0
        ld hl,death_01
        cp 001h
        jr z,ed0
        call ty_dscr            ; (the street thug's, or the thrower's: msx/thrower.asm; a type of the map's
ed0:                            ; type bank: its own, msx/far6.asm ty_death)
        add hl,de
        ld a,(hl)
        or a
        ret z
        cp 0FFh
        jr z,ed_gone
        ld (en_frame),a
        inc hl
        ld a,(hl)
        ld (en_dtick),a
        ld hl,en_dstep
        inc (hl)
        ret
ed_dec:
        dec a
        ld (en_dtick),a
        ret
ed_gone:
        xor a
        ld (en_on),a
        ret

death_2b:                       ; the street thug's death script ($512E): pose, ticks (type $01's hit,
        db 6,1, 7,5, 8,16, 0FFh,0FFh    ; falling and dead frames)
death_01:                       ; type $01's ($4FB8 + 4): hit, falling, dead
        db 10,1, 11,5, 12,16, 0FFh,0FFh
death_02:                       ; the gunman's ($4FB8): hit, falling (held while he falls: obj_02), dead
        db 3,10, 4,16, 5,16, 0FFh,0FFh

        if LAB == 88            ; (lab 88: records 3, 4, 8, 9, 13-17, 19, 20, 22, 23, 26, 27 off: the street's doorways at 687 and
lab_skip:                       ; 911 (D1-04, T1-10) and the balconies' at 527 and 847 have their slots)
        db 00011000b, 11100011b, 11011011b, 00001100b, 0, 0, 0, 0, 0
        endif
        if LAB == 86            ; (lab 86: lab 88's and the upper street's doorway at 687 too: the walkway's at 911
lab_skip:                       ; has the street first, T1-10)
        db 00011000b, 11111111b, 11011011b, 00001100b, 0, 0, 0, 0, 0
        endif
        if LAB == 77            ; (lab 77, F7g: map 4's records but 13, 21-23, 29, 45-47 off)
lab_skip:
        db 0FFh, 0DFh, 01Fh, 0DFh, 0FFh, 01Fh, 0FFh, 0FFh, 0
        endif
        if LAB == 87            ; (lab 87: every record that takes the street before 38-41, the lower street's
lab_skip:                       ; doorway (D1-04), and those around record 60 (T4-03): 3-37 but 18, 21, 33-37
        db 11111000b, 11111111b, 11011011b, 11111111b, 00000001b, 01101100b, 10001100b, 00000110b, 0  ; (props), 42, 43, 45, 46, 50, 51, 55, 57, 58
        endif
shot_boxes:                     ; his shots' boxes by kind ($CB0E, weapon 0): count, then dx, dy, half w, h
        dw sb_across, sb_across, sb_up, sb_upr, sb_upl
sb_across:
        db 1, 0,0,6,2
sb_up:
        db 1, 0,0,2,8
sb_upr:
        db 2, 2,-2,2,2, -2,2,2,2
sb_upl:
        db 2, 2,2,2,2, -2,-2,2,2
shot_boxes2:                    ; weapon 2's (F5's b4b; MAP2_TRUTH.md 2.11: across (0, 0, 24, 4), up (0, 0, 6, 32),
        dw sb2_across, sb2_across, sb2_up, sb2_upr, sb2_upl     ; the diagonals two of 8 x 8)
sb2_across:
        db 1, 0,0,24,4
sb2_up:
        db 1, 0,0,6,32
sb2_upr:
        db 2, 4,-4,8,8, -4,4,8,8
sb2_upl:
        db 2, 4,4,8,8, -4,-4,8,8
sbw3:                           ; (F7c) weapon 3's ($CC86 by direction: $CCC6 for all; shot_hit, msx/far6.asm th_sboxes)
        db 1, 0,0,24,24

spawner:                        ; task_07: the records whose trigger point has come into view (x in [the
        ld a,(r_state)          ; (none from the stage's end on: RoboCop's state 5)
        cp 5
        ret z
        ld a,(sp_idx)           ; camera, the camera + 256], y in [cam_y, cam_y + 256]), in order, each
        ld hl,st_sn             ; into its slot's queue: the street enemies to slot 0, those up high to
        cp (hl)
        ret nc                  ; slot 1 (the cap, one a slot), with the camera of the moment; a record
        call sp_rec             ; out of the view holds the walk (as task_07)
        ld l,(ix+2)
        ld h,(ix+3)
        ld de,(cam_x)
        or a
        sbc hl,de
        ld de,256
        or a
        sbc hl,de
        ret c
        ld de,257
        or a
        sbc hl,de
        ret nc
        ld l,(ix+4)             ; and its trigger y in [the camera's y, + 256] (task_07: cam_y; the maps
        ld h,(ix+5)             ; of one page keep 256 and their records' y, F4b-2)
        ld de,(cam_y)
        or a
        sbc hl,de
        ret c
        ld de,257
        sbc hl,de
        ret nc
        ld hl,sp_idx
        inc (hl)
        if (LAB == 99) | (LAB == 89)    ; (labs 99 and 89, never shipped: map 2's records 2-4 and 8-13 passed
        ld a,(st_map)           ; over, so that record 14, the chainsaw thug, takes the street slot when
        cp 2                    ; the camera reaches 448, as in MAME's pairsaw/saw_wait; lab 89 to 21 and
        jr nz,sp_l99            ; record 14 too: record 22, the one from the right)
        ld a,(hl)
        dec a
        cp 2
        jr c,sp_l99
        if LAB == 89
        cp 22
        else
        cp 14
        endif
        jr nc,sp_l99
        cp 5
        jr c,spawner
        cp 8
        jr nc,spawner
sp_l99:
        endif
        if (LAB == 88) | (LAB == 87) | (LAB == 86) | (LAB == 77)    ; (labs 88, 87, 86, never shipped: map 2's records
        ld a,(st_map)           ; whose bit is set in lab_skip passed over, so that the unseen $01 cases and record 60
        cp 2+2*(LAB == 77)      ; get their slots: F5's b4; F7g's lab 77: map 4's, the new types' scenes)
        jr nz,sp_l88
        ld a,(hl)
        dec a
        ld c,a
        srl a
        srl a
        srl a
        ld e,a
        ld d,0
        push hl
        ld hl,lab_skip
        add hl,de
        ld a,c
        and 7
        ld b,a
        ld a,(hl)
        pop hl
        inc b
spl1:
        rrca
        djnz spl1
        jp c,spawner
sp_l88:
        endif
        ld a,(ix+0)             ; the types ported so far: the street thug and the gunman up high (the
        call sp_slot            ; others, events too, are passed over for now)
        jr c,spawner
        call spq_of             ; into its slot's queue; the motorcycle at its head (msx/bike.asm)
        ld a,(ty_idx+00Fh)      ; (F7j) a map whose type bank plays the rifle sniper (map 4): its queues' rules in
        or a                    ; FAR10 (msx/ramx.asm qx_push, msx/far10.asm x_q_push10: no record dropped, the
        call nz,qx_push         ; sniper at once), then the next record
        ld a,(ix+0)
        cp 005h
        jp z,sq_bike
        if V9K                  ; (K4i, K4k) the crowd gate's map: the street's queue full (sq_push would drop its oldest
        push bc                 ; waiting enemy: no character left out), the record waits apart and the spawner goes on
        push hl                 ; with the next records (msx/v9k/v9gate.asm v9g_full: K4j's sp_idx back one held every
        ld a,FAR24_BANK         ; queue's records, record 45 182 ticks late); one apart already: read again next tick
        ld hl,g_fullf           ; (C, the queue, kept for sq_push: fx_far spends BC)
        call fx_far
        pop hl
        pop bc
        jr c,spq1
        jp z,spawner
        ret
spq1:
        endif
        ld a,(sp_idx)
        dec a
        ld b,a
        call sq_push
        jp spawner
sq_bike:                        ; (K4i) the bike's record: on the crowd gate's map at the street queue's head, the walkers
        if V9K                  ; waiting there kept behind it (msx/v9k/v9gate.asm v9g_bike); else, or the queue full,
        ld a,(g_on)             ; sq_head (msx/bike.asm: the others dropped)
        or a
        jr z,sqb0
        push hl
        ld a,FAR24_BANK
        ld hl,g_bikef
        call fx_far
        pop hl
        jp c,spawner
sqb0:
        endif
        jp sq_head

sq_push:                        ; HL -> slot C's queue (spq_of), B = an entry: at its end, with the camera
        ld a,(hl)               ; of the moment (full: its oldest is dropped, the stage's newer enemies
        cp SP_WAIT              ; come first)
        jr c,spw1
        inc hl
        ld a,(hl)
        inc a
        and SP_WAIT-1
        ld (hl),a
        dec hl
        dec (hl)
        ld a,(hl)
spw1:
        inc (hl)
        inc hl
        add a,(hl)
        and SP_WAIT-1           ; (the entry: head + count)
        inc hl
        ld e,a
        ld d,0
        add hl,de
        ld (hl),b
        ld a,e
        call spc_of
        ld de,(cam_x)
        ld (hl),e
        inc hl
        ld (hl),d
        ret

sp_slot:                        ; A = a type, IX -> its record: C = its slot (0 on the street, 1 up
        ld c,0                  ; high: the gunmen, type $01 variant 4 on the ledge); carry: not ported
        if LAB != 93            ; yet (lab 93: $2B through the type bank's queue, ty_q_x)
        cp 02Bh
        ret z
        endif
        cp 005h                 ; the motorcycle: the street's
        ret z
        cp 01Dh                 ; the bald thrower: the street's; his variant 2 (where he stands, on a
        jr nz,sps0              ; ledge: map 2's record 60, map 4's 0) up high, F5's b4: in the street's
        ld a,(ix+1)             ; queue behind its thugs map 2's never came (T4-03; the arcade shows it)
        cp 2
        jr z,sps2
        or a
        ret
sps0:
        cp 001h
        jr z,sps1
        ld c,2                  ; the gunman up high: the field slots' queue
        cp 002h
        ret z
        jp ty_q_x               ; (another: the map's type bank's, or carry)
sps1:
        ld a,(ix+1)
        cp 4
        jr z,sps2
        or a                    ; (no carry: ported)
        ret
sps2:
        inc c
        ret

spq_of:                         ; C = a slot: HL -> its queue (count, head, records): 0 the street's, 1
        ld hl,sp_q              ; up high (sprites), 2 on the field slots'
        ld a,c
        or a
        ret z
        ld hl,sp_q+SPQ_LEN
        dec a
        ret z
        ld hl,sp_q+2*SPQ_LEN
        ret

spc_of:                         ; C = a slot, A = an entry: HL -> its camera word in sp_qc (DE spoilt)
        ld e,a                  ; (the queue: 0, 1, then 2 for the field slots 2 on)
        ld a,c
        or a
        jr z,spc1
        ld a,SP_WAIT
        dec c
        jr z,spc0
        add a,a
spc0:
        inc c
spc1:
        add a,e
        add a,a
        ld l,a
        ld h,0
        ld de,sp_qc
        add hl,de
        ret

; The arcade spawns every record as it comes into view: its point (trigger + offset) is then just
; off the view's left or right edge for the walkers, or a place of the scenery for those up high.
; With the cap an enemy may wait for its slot; when it comes:
; - on the street it comes from the edge it was to come from: its place moved by the camera's move
;   since its record came into view (none when the slot was free: the arcade's own place);
; - up high (the scenery's place kept): right of the view, as recorded; in the view, it rises into
;   it (variant 1's entrance, as the arcade's in-view gunmen come); left of the view it is gone (the
;   camera never goes back in stage 1) and the next waiting enemy has its turn.
; (Each waiting street enemy also expires once the camera has moved a screen, 256 px, since its
; record came into view: the arcade's would long have come and gone by then.)
sp_turn:                        ; the current slot free: the oldest enemy waiting for it comes (none at
        ld a,(r_state)          ; the stage's end: RoboCop's state 5)
        cp 5
        ret z
        ld a,(cur_slot)
        ld c,a
        cp XS_S                 ; (K2a) a crowd slot: msx/enemies.asm xs_turn
        jp nc,xs_turn
        or a                    ; (the street slot: no new enemy while a hostage runs in the slot H,
        jr nz,spt0              ; docs/F5_DESIGN.md 7.1)
        ld a,(h_on)
        or a
        ret nz
        ld a,(ty_idx+00Fh)      ; (F7j) map 4: the sniper first, then the actor it displaced, then the queue (msx/
        or a                    ; ramx.asm qx_turn, msx/far10.asm x_q_turn10)
        call nz,qx_turn
spt0:
        if LAB == 98            ; (K1's lab 98, never shipped: the caps off, docs/V9990_SPLIT.md) a free field slot
        ld a,c                  ; whose own queue is empty takes the street queue's head: up to 1 + FO_N street
        cp 2                    ; enemies' logic at once (their pictures are not drawn right: only the logic's
        jr c,spt0b              ; time counts)
        call spq_of
        ld a,(hl)
        or a
        jr nz,spt0b
        ld c,0
spt0b:
        endif
spt_q:
        call spq_of
        ld a,(hl)
        or a
        ret z
        if V9K                  ; (K4f) the crowd gate (msx/v9k/v9gate.asm): no room on its lines, the head waits in its
        call g_hook             ; queue (not spawned: never seen, never acting) and comes at the first tick with room
        ret nc
        endif
        dec (hl)
        inc hl
        ld e,(hl)               ; E = the entry (the head)
        ld a,e
        inc a
        and SP_WAIT-1
        ld (hl),a
        inc hl
        ld d,0
        add hl,de
        ld b,(hl)               ; B = its record
        ld a,e
        call spc_of
        ld e,(hl)
        inc hl
        ld d,(hl)
spt_rec:
        ld hl,(cam_x)
        or a
        sbc hl,de               ; the camera's move since its record came into view
        push hl
        push bc
        ld a,b
        call en_spawn
        pop bc
        pop de
        ld a,(st_map)           ; (F5's b6: map 2's van's children, its records 68 on: placed from it, as
        cp 2                    ; made; tools/spawnlist.py VAN_CHILDREN. SPAWN5b: on map 2 alone; the test was
        jr nz,spt_n             ; st_bbank, and map 3's boss bank (FAR25) kept its records 68-117 at their places)
        ld a,b
        cp 68
        jp nc,sp_came
spt_n:
        ld a,c
        or a
        jr nz,spt_up
        call q_exp              ; on the street: dropped when the camera has moved a screen since its
        jp c,spt_gone           ; record came into view (its screen is gone; F7j: never on map 4, msx/ram2.asm)
        ld a,(en_act)           ; (a doorway's thug, +$18 FFh on map 2's rules: at its doorway, as recorded)
        inc a
        jr z,sp_came
        ld hl,(en_x)            ; else from its edge, on the map's street
        add hl,de
        ld de,(st_xend)
        or a
        sbc hl,de
        jr c,spt_s1
        ld hl,-1                ; (right of the map's end: its last pixel)
spt_s1:
        add hl,de
        ld (en_x),hl
        ld a,(st_map)           ; (GUN3) map 3: gone when its feet are in the ground at its new place: its street
        cp 3                    ; ended before the edge (test128: record 101's $2B, y 495, came at x 1362, where the
        jr nz,sp_came           ; ground is the deck's street at 479, and stood 16 px in it under the platform; the
        ld de,(en_y)            ; arcade's thugs jump up to it at x 1283, MAME). Its moment has passed, as sp_win's
        call gnd_probe          ; street gone up or down; the next one comes
        or a
        jp nz,spt_gone
        jr sp_came
spt_up:
        ld a,d                  ; (K3q) the camera where it was when its record came into view (it waited for no
        or e                    ; slot): as recorded, as the arcade's obj_spawn (MAME: map 1's gunman of record 19,
        jp z,sp_came            ; variant 2 at x 1,087, 3 px right of the view, is up at once, not rising)
        ld hl,32                ; (F8b) the camera gone left 33 px or more since its record came into view (map 3's
        add hl,de               ; leftward legs; map 1's camera wavers by a few px): the rule mirrored
        bit 7,h
        jr nz,spt_upl
        ld hl,(en_x)
        ld de,(cam_x)
        or a
        sbc hl,de
        ld de,256
        or a
        sbc hl,de               ; its x - the view's left edge
        jr c,spt_gone
        ld de,256+16
        sbc hl,de
        jr nc,sp_came           ; right of the view (its sprite out of it): as recorded
spt_in:
        ld a,(en_type)
        cp 001h
        jr z,spt_walk
        cp 002h
        jr nz,sp_came
        ld a,1                  ; in the view: the gunman rises
        ld (en_var),a
        jr sp_came              ; (F8b2: F8b's spt_upl had come between, so a rising gunman fell into it and looped)
spt_upl:                        ; (F8b) mirrored: left of the view (its sprite out of it) as recorded, ahead of the
        ld hl,(en_x)            ; camera; right of it gone, behind; in the view as above
        ld de,(cam_x)
        or a
        sbc hl,de
        ld de,256-16
        or a
        sbc hl,de               ; its x - the view's left edge + 16
        jr c,sp_came
        ld de,256+16
        sbc hl,de
        jr nc,spt_gone
        jr spt_in
sp_came:                        ; (an enemy has come: the checks' label)
        call sp_win             ; (out of the camera's y window it goes at once, as obj_after removes it,
        jr nc,spt_gone          ; and the next waiting one comes: the vertical maps, F4b-2)
        ld a,(cur_slot)         ; a field slot's: its rectangle
        cp 2
        ret c
        cp XS_S                 ; (K2a: not a crowd slot's)
        ret nc
        jp fo_arrive
spt_walk:                       ; a walker up high in the view (type $01 on the ledge): from just off the
        ld a,(en_act)           ; view's right edge (its record's +24), else its left one, where its
        inc a                   ; ground is there; else gone (a doorway's thug, +$18 FFh: at its doorway)
        jr z,sp_came
        ld hl,(cam_x)
        ld de,256+256+24
        add hl,de
        call spt_ground
        jr nz,spt_put
        ld hl,(cam_x)
        ld de,256-24
        add hl,de
        call spt_ground
        jr z,spt_gone
spt_put:
        ld (en_x),hl
        jr sp_came
spt_ground:                     ; HL = an x: NZ when the ground under its y is there (HL kept)
        push hl
        ld de,(en_y)
        inc de
        call gnd_probe
        pop hl
        or a
        ret
spt_gone:
        xor a
        ld (en_on),a
        jp sp_turn
        if V9K
g_spw:                          ; (K4f) en_update: the logic's tick counted (the gate's one decision a tick), the spawner
        ld hl,g_tick
        inc (hl)
        jp spawner
g_hook:                         ; (K4f) spt_q, C = the queue, HL -> it (non-empty): CY its head may come now (BC, HL kept)
        push hl
        push bc
        ld a,FAR24_BANK
        ld hl,g_gatef
        call fx_far
        pop bc
        pop hl
        ret
        endif
xs_turn:                        ; (K2a) a crowd slot free: the street queue's head comes at once when it is a
        ld c,0                  ; street thug $2B, the arcade's first free object of 30 (not map 2's van children,
        call spq_of             ; records 68 on: the street slot's, msx/van.asm); (K2b) or a street walker $01 or
        ld a,(hl)               ; the bald thrower $1D (their ledge variants, $01 4 and $1D 2, queue up high: K4j, on the
                                ; gated map 1 they come here too, xs_up); (K3l) or the motorcycle $05; any other waits for
                                ; the street slot (the type bank's types: their slot bits and the hostage's slot H)
        or a
        jr z,xs_up
        inc hl
        ld e,(hl)
        inc hl
        ld d,0
        add hl,de
        ld b,(hl)
        ld a,(st_map)
        cp 2
        jr nz,xs_t1
        if V9K                  ; (m2h) map 2's rule (msx/ramx.asm x_xs_turn2: any type but the taker, the van's
        jp xs_turn2             ; children too, then the queue up high); the same 4 bytes, map 2's only (jr nz,xs_t1)
        nop
        else
        ld a,b
        cp 68
        ret nc
        endif
xs_t1:
        ld a,b
        and 07Fh
        call sp_rec
        ld a,(ix+0)
        cp 02Bh
        jr z,xs_t2
        cp 001h
        jr z,xs_t2
        cp 01Dh
        jr z,xs_t2
        cp 005h                 ; (K3l) the motorcycle $05 too: the arcade's first free object takes it at once (it
        jr nz,xs_up                  ; waited for the street slot's thug: K3j's course, 87 ticks late; its V9958 drawing,
                                ; bikevdp's actor 0, is not the V9990's picture)
xs_t2:
        ld c,0
        if V9K
        call spt_q
        ld a,(en_on)
        or a
        ret nz
xs_up:                          ; (K4j) map 1 (the gate's): the up-high queue's head (a walker on the ledge, $01 4 or $1D 2:
        ld a,(st_map)           ; msx/enemies.asm sp_slot) in a free crowd slot, as the arcade's free objects take them
        dec a                   ; (MAME, L1's keys: records 30, 31 and 34 on the ledge at once; the one up-high slot held
        ret nz                  ; 31 and 34 back to the round's end)
        ld c,1
        jp spt_q
        else
        jp spt_q
xs_up:  ret
        endif
sp_win:                         ; (SPAWN5, sp_came) en_ywin's window; on map 3 a street walker (not a doorway's thug: msx/
        call en_ywin            ; far6.asm x_ty_o1s) also wants its feet within the view's 256 lines, else it goes: the
        ret nc                  ; camera has climbed or come down the zigzag since its record came into view, its street
        ld a,(st_map)           ; is gone and its moment has passed (test127: queued walkers came 30-147 s late, 367 px
        cp 3                    ; below the view, holding the street slot unseen). NC: gone
        jr nz,spw_ok
        ld a,(cur_slot)
        or a
        jr nz,spw_ok
        ld a,(en_act)
        inc a
        jr z,spw_ok
        ld hl,(en_y)
        ld de,(cam_y)
        or a
        sbc hl,de
        ld a,h
        or a
        ret nz
spw_ok:
        scf
        ret

vb_spawn:                       ; (F5's b6, en_spawn, IX -> the record) in map 2's van's fight (ED_PH 2-3): a child
        ld a,(ED_PH)            ; (trigger x FFFFh: msx/van.asm queues them) at its x, y from the van's (x,
        cp 2                    ; 735); its sprite slot marked FFh when it is a passenger (y - 24), 1 a rider
        ret c                   ; (b6b), 0 when an enemy of the arena comes into it
        ld a,(ix+3)
        and (ix+2)
        inc a
        ld c,0
        jr nz,vbs_m
        ld hl,(en_x)
        ld de,(VN_XW)
        add hl,de
        ld (en_x),hl
        ld hl,(en_y)
        ld de,735
        add hl,de
        ld (en_y),hl
        ld a,(ix+8)
        sub -24&255
        sub 1
        sbc a,a
        ld c,1
        jr z,vbs_m
        ld c,a                  ; (a passenger: its way out first, 25 ticks: msx/van.asm x_vb_run)
        ld a,25
        ld (VN_WO),a
vbs_m:
        ld a,(cur_slot)
        cp 2
        ret nc
        ld e,a
        ld d,0
        ld hl,VN_PS
        add hl,de
        ld (hl),c
        ret

sp_rec:                         ; A = a record: IX -> it (the map's list, SPN or S<n>, mapped at 8000h: far
        push af                 ; code at A000h may run while a record is in hand, docs/F5_DESIGN.md 5.1;
        ld a,(st_sbank)         ; map_word and snd_far put 8000h back)
        call map8
        pop af
        ld l,a
        ld h,0
        ld e,l
        ld d,h
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,de               ; 17 a record (tools/spawnlist.py SPAWN_LEN)
        if SPAWN_LEN-17
        error "msx/enemies.asm sp_rec: a spawn record is not 17 bytes"
        endif
        ld de,08000h
        add hl,de
        push hl
        pop ix
        ret

en_spawn:                       ; A = a record (bit 7: a gunman's replacement): the enemy from it in the
        ld hl,en_spawn19         ; working slot (obj_spawn $2822: the object from zero, then the record's
        call cold_jp              ; fields, frame 1: msx/cold_far.asm x_en_spawn, FAR4, room r2; IX -> the
                                ; record at 8000h), then its type's hooks
        ld a,(st_bbank)         ; (F5's b6) in a boss's fight: a child placed from it (vb_spawn)
        or a
        call nz,vb_spawn
        ld a,(en_type)          ; $01: its first action (+$18 FFh: a doorway) and its wait on map 2's rules
        cp 001h                 ; (msx/far6.asm ty_o1s; none in map 1, whose st_xbank is 0)
        call z,o1_spx
        ld a,(en_type)          ; a type of the map's type bank: its first action and delay (+$18, +$1A),
        call ty_has             ; its own set-up (msx/far6.asm ty_spawn: the record still at 8000h)
        ld a,ty_spawn-FAR_AT
        call nz,tyx
        ld a,5                  ; (obj_spawn's FUN_5F7A: every tenth of the thugs, a voice: $45)
        jp en_sfx

; --- the type bank (msx/far6.asm, FAR6_BANK; docs/F5_DESIGN.md 4): a map's new types are played there,
; reached from one-line hooks in the fixed code and RAM3. ty_idx (ty_init's, at the map's set-up) names
; the types it plays: none in map 1, nor in a map whose bank plays none, where every hook falls to the
; fixed code's own paths. A hook maps the map's type bank (st_xbank) at A000h and leaves it there: code
; run from another far bank never calls one (msx/far.asm's rule).
o1_spx:                         ; (en_spawn, $01) the type bank's ty_o1s where the map has a type bank
        ld a,(st_xbank)
        or a
        ret z
        ld a,ty_o1s-FAR_AT
        jr tyx
ty_has:                         ; A = a type ($00-$3F): NZ when the map's type bank plays it (A, BC, DE,
        ld h,a                  ; IX, IY kept; HL spent)
        add a,ty_idx&255
        ld l,a
        ld a,h
        ld h,ty_idx/256
        inc (hl)
        dec (hl)
        ret
ty_mv_x:                        ; (en_move, the map's bank plays some type: ty_any) a type of the bank's:
        ld e,ty_move-FAR_AT     ; its move and removal there, back to en_move's caller; else back to
        jr tyh                  ; en_move (DE, HL spent)
ty_ht_x:                        ; (en_hits, the same) his shots, his punch, its touch
        ld e,ty_hits-FAR_AT
tyh:
        ld a,(en_type)
        call ty_has
        ret z
        pop hl                  ; (the hook's own return dropped: the entry returns to its caller's)
        ld a,e
        jr tyx
ty_ai_x:                        ; (msx/thrower.asm x_ai3's end: only a type of the bank comes there, the
        ld a,ty_ai-FAR_AT       ; spawner queues no other) its tick
        jr tyx
ty_dscr:                        ; (en_death, A = its type) HL -> its death script: the type bank's, else
        call ty_has             ; dscr3's (DE kept)
        jp z,dscr3
        ld a,ty_death-FAR_AT
        jr tyx
ty_hop_x:                       ; (msx/thrower.asm x_hop's end, A = its type: none of the fixed code's
        call ty_has             ; hops) the type bank's (the motorcycle: none)
        ret z
        ld a,ty_hop-FAR_AT
        jr tyx
ty_pts_x:                       ; (msx/hud.asm score_add's end, A = the working slot's type, en_damage's:
        call ty_has             ; not in pts_tab) the type bank's points
        ret z
        ld a,ty_pts-FAR_AT
        jr tyx
ty_q_x:                         ; (sp_slot, A = a type the fixed code does not play, IX -> its record at
        call ty_has             ; 8000h) C = its queue, NC; carry: none
        scf
        ret z
        ld a,ty_queue-FAR_AT
tyx:                            ; A = an entry's offset in the type bank's jump table: the map's type bank
        push hl                 ; (st_xbank) at A000h, the entry run with BC, DE, HL, IX and IY as given (A
        ld l,a                  ; spent); its own ret returns to the hook's caller, A000h left on the bank
        ld h,FAR_AT/256
        ld a,(st_xbank)
        call mapa
        ex (sp),hl
        ret

; --- the gunman up high (obj_02 $6770, docs/ARCADE_ANALYSIS.md "The gunman up high and the enemies'
; bullets"): variant 2 aims at once, the others rise first (frames 6, 7); then his aim every 60
; ticks (+$1D) and his fire by the record's +$1E: 1 a shot every 41 ticks, 2 bursts of 4
gm_ai:
        ld a,(en_dead)
        or a
        jr z,gm_alive
gm_v:   ld a,(en_var)           ; (a $01's body with its hop on map 2's rules, msx/obj01.asm o1_dies: its x
        rla                     ; speed each tick, as x_dh's; en_death clears it)
        jr nc,gmd0
        ld hl,(en_svx)
        ld (en_vx),hl
gmd0:
        ld a,(en_frame)         ; killed: his fall's frame (4) holds while he falls (+$1B = FFh) and
        cp 4                    ; ends once he has landed (0)
        ret nz
        ld a,(en_air)
        or a
        ld a,0FFh
        jr nz,gmd1
        xor a
gmd1:
        ld (en_dtick),a
        ret
gm_alive:
        ld a,(en_act)
        or a
        jr nz,gm1
        ld a,(en_var)           ; the first tick: variant 2 is up at once, the others rise (frames 6, 7,
        cp 2                    ; 3 ticks each)
        jr z,gm_aimstart
        ld a,6
        ld (en_frame),a
        ld a,3
        ld (en_ticks),a
        ld a,0FFh
        ld (en_act),a
        ret
gm1:
        cp 0FFh
        jr nz,gm_aiming
        ld a,(en_ticks)         ; rising
        or a
        jr z,gm2
        dec a
        ld (en_ticks),a
        ret
gm2:
        ld a,3
        ld (en_ticks),a
        ld hl,en_frame
        inc (hl)
        ld a,(hl)
        cp 8
        ret c
gm_aimstart:                    ; up: +$1D and +$38 from 16, his aim (and his fire's first tick)
        ld a,16
        ld (en_anim),a
        ld (en_fire),a
        ld a,1
        ld (en_act),a
        call gm_aim
        jr gm_firing
gm_aiming:
        ld a,(en_anim)          ; +$1D counts to 60; there a new aim once +$38 is past 7
        cp 60
        jr c,gm3
        ld a,(en_fire)
        cp 8
        jr c,gm_firing
        xor a
        ld (en_anim),a
        call gm_aim
gm3:
        ld hl,en_anim
        inc (hl)
gm_firing:
        ld a,(en_f1e)           ; +$1E not 2: a shot every 41 ticks while +$1D is past 29
        cp 2
        jr z,gm_burst
        ld a,(en_fire)
        cp 40
        jr c,gm4
        ld a,(en_anim)
        cp 30
        ret c                   ; (+$38 waits at 40)
        xor a
        ld (en_fire),a
        call gm_shoot
gm4:
        ld hl,en_fire
        inc (hl)
        ret
gm_burst:                       ; +$1E 2: at +$1D 30 (or +$38 at 90) a burst, 4 shots 3 ticks apart
        ld a,(en_anim)
        cp 30
        jr z,gm5
        ret c
        ld a,(en_fire)
        cp 90
        jr nc,gm5
        inc a
        ld (en_fire),a
        jr gm6
gm5:
        xor a
        ld (en_fire),a
        ld (en_nshot),a
        ld a,8
        ld (en_burst),a
gm6:
        ld a,(en_burst)
        cp 2
        jr nc,gm7
        inc a
        ld (en_burst),a
        ret
gm7:
        xor a
        ld (en_burst),a
        ld a,(en_nshot)
        cp 4
        ret nc
        inc a
        ld (en_nshot),a
        jp gm_shoot

gm_aim:                         ; his aim (FUN_7E2A's direction / 2): 2 (down) frame 2 facing right, else
        call en_dir16           ; frame 1, facing left for 3-5
        srl a
        cp 2
        jr nz,gma1
        ld a,2
        ld (en_frame),a
        xor a
        ld (en_face),a
        ret
gma1:
        sub 2
        and 7
        cp 4
        ld a,0
        jr nc,gma2
        inc a
gma2:
        ld (en_face),a
        ld a,1
        ld (en_frame),a
        ret

gm_shoot:                       ; (F10c) FUN_6B4A + FUN_6FB2: his frame's muzzle ($6BB6 by +$1E and frame) and his shot,
        ld hl,sh02_23           ; msx/far23.asm x_sh02 (+$1E 6, the flame, $6ED6); o1_shoot's too
sh_far:
        ld a,FAR23_BANK
        jp fx_far
en_muzzle:                      ; HL -> a muzzle's dx, dy, direction: a bullet of type +$1E from there
        ld c,(hl)               ; dx
        inc hl
        ld b,(hl)               ; dy
        inc hl
        ld a,(hl)               ; the direction
        push af
        ld a,(en_face)
        or a
        jr z,gs1
        ld a,c
        neg
        ld c,a
        pop af
        neg
        add a,8
        and 0Fh
        push af
gs1:
        ld a,c                  ; HL = x + dx
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld hl,(en_x)
        add hl,de
        push hl
        ld a,b                  ; DE = y + dy
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld hl,(en_y)
        add hl,de
        ex de,hl
        pop hl
        ld a,(en_f1e)
        ld c,a
        pop af
        jp eb_fire


en_dir16:                       ; A = his direction from it in 16 steps (FUN_7E2A: 0 right, 4 down, 8 left,
        ld hl,(rx)              ; 12 up): k = the thresholds at $7EC2 that |dy| x 256 / |dx| passes, then
        ld de,(en_x)            ; the quadrant ($7ECC): right-down k, right-up 16 - k, left-down 8 - k,
        or a                    ; left-up 8 + k; dx 0: down 4, up 12 (anchors: their feet)
        sbc hl,de
        ld c,0                  ; bit 1: he is left of it, bit 0: above it
        jr nc,ed16a
        set 1,c
        call neg_hl
ed16a:
        push hl                 ; |dx|
        ld hl,(ry)
        ld de,(en_y)
        or a
        sbc hl,de
        jr nc,ed16b
        set 0,c
        call neg_hl
ed16b:
        pop de                  ; DE = |dx|, HL = |dy|
        ld a,d
        or e
        jr nz,ed16c
        ld a,4
        bit 0,c
        ret z
        ld a,12
        ret
ed16c:
        push bc
        ld a,h                  ; |dy| x 256 / |dx| (|dy| past 255: past every threshold; none on the
        or a                    ; screen)
        ld bc,0FFFFh
        jr nz,ed16d
        ld b,l
        ld c,0
        call div16
ed16d:
        ld hl,dir_thr
        ld e,0                  ; k
ed16e:
        ld a,(hl)
        inc hl
        push hl
        ld h,(hl)
        ld l,a
        or a
        sbc hl,bc               ; the threshold - the ratio: carry when the ratio is past it
        pop hl
        inc hl
        jr nc,ed16f
        inc e
        ld a,e
        cp 4
        jr c,ed16e
ed16f:
        pop bc
        ld a,c                  ; left xor above: 4 - k
        srl a
        xor c
        and 1
        ld a,e
        jr z,ed16g
        neg
        add a,4
ed16g:
        ld e,a
        ld a,c
        and 3
        ld c,a
        ld b,0
        ld hl,dir_quad
        add hl,bc
        ld a,(hl)
        add a,e
        and 0Fh
        ret

dir_thr:                        ; $7EC2: tan 11.25, 33.75, 56.25 and 78.75 degrees in 1/256
        dw 50, 171, 383, 1287
dir_quad:                       ; $7ECC by (left, above): right-down, right-up, left-down, left-up
        db 0, 12, 4, 8

neg_hl:
        ld a,h
        cpl
        ld h,a
        ld a,l
        cpl
        ld l,a
        inc hl
        ret

div16:                          ; BC = BC / DE (unsigned; HL = the remainder)
        ld hl,0
        ld a,b
        ld b,8
dv1:
        rla
        adc hl,hl
        sbc hl,de
        jr nc,dv2
        add hl,de
dv2:
        djnz dv1
        rla
        cpl
        ld b,a
        ld a,c
        ld c,b
        ld b,8
dv3:
        rla
        adc hl,hl
        sbc hl,de
        jr nc,dv4
        add hl,de
dv4:
        djnz dv3
        rla
        cpl
        ld b,c
        ld c,a
        ret

