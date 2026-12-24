; msx/far27.asm: the twenty-seventh far bank (FAR27_BANK: tools/mkrom.py's twenty-seventh --far; BM1, 2026-11-24),
; mapped at A000h while its code runs: the dome robots' bomb ($1C's, maps 5-7; map 7's ticks and clears since FIX36). Lab builds only for now: the Makefile
; adds this bank when RBV is 1 (FAR23 had no room left for it), so RBV 0 builds are unchanged. Reached through
; msx/isr.asm fx_far from msx/far23.asm o1c_open (robot_bomb) msx/bullets.asm eb_update (the ticks),
; msx/boss5.asm and msx/sprinit_far.asm (the clears). Nothing here
; maps A000h nor reads B800h-BFFFh (the MSX Pico+ rule).
        include "main_labels.inc"
        include "rbfight.inc"   ; (BM3d) the fight's RAM
        if V9K
        include "v9k/v9rul8.inc"        ; (oc4) round 8's rules' page
        endif
        org FAR_AT
j_bu_want27:  jp bu_want       ; (BM3b; msx/rbjob.inc dl_bu) a burst: NZ when it wants an item
j_dbm_upd27:  jp dbm_upd       ; (msx/bullets.asm eb_update) every live bomb's tick (map 5)
        if V9K
j_dbm_clr27:  jp dbm_clrm
        else
j_dbm_clr27:  jp dbm_clr       ; (proj_clear: msx/boss5.asm; the set-up: msx/sprinit_far.asm) every bomb gone (map 5)
        endif
j_dbm_pat27:  jp dbm_pat       ; (BM3; msx/sprinit_far.asm, the set-up) the ball's patterns into VRAM (maps 5-6)
        if V9K                  ; (oc4) map 6, round 8 on the V9990, has nine places: its own ways stand at the bank's end
j_dbm_new27:  jp dbm_newm
        else
j_dbm_new27:  jp dbm_new       ; (msx/far23.asm o1c_open, the working block's robot) robot_bomb and sound $14
        endif
j_bu_item27:  jp bu_item       ; (BM3b; dl_bu) its item added
j_bf_draw27:  jp bf_draw       ; (BM3d; 6) a pose onto the hidden page
j_bu_pc27:    jp bu_pc         ; (BM3b; dls_pc) the bursts meeting an item, after the robots
j_bu_rec27:   jp bu_rec        ; (BM3b; dl_end) the list's bursts recorded drawn
j_bu_hold27:  jp bu_hold       ; (BM3b; rj_hold) the strip's slots held, none drawn
j_bf_want27:  jp bf_want       ; (BM3d; msx/boss5.asm b5_want) the bursts' poses for the fight's job
j_bf_uni27:   jp bf_uni        ; (BM3d; msx/b5rob.inc rf_uni) their unions
j_bu_fill27:  jp bu_fill       ; (BM3b; dls_rf) a burst's item: a tile cell under it into the scratch
j_bf_flip27:  jp bf_flip       ; (BM3d; bf3, rf_go) a page's poses the job's
j_bf_hand27:  jp bf_hand       ; (BM3d; rf_hand) the hand-over
        if M6_ON
j_bu_reg27:   jp bu_reg        ; (M6S2h; msx/rbjob.inc sbr6) the bursts into map 6's region
        endif
        if 1-M6_ON
        db 0C9h,0,0             ; (FIX35b: j_bu_reg27's place without map 6, so that j_m26_hit27 stays at FAR_AT+48)
        endif
j_m26_hit27:  jp m26_hit       ; (FIX35b, msx/ed25.asm m26_one) map 7's homing missile: his shots, punch, its touch
j_m26_end27:  jp m26_end       ; (FIX35b, msx/ed25.asm m26_end) its end and its explosion

; --- (BM1) the dome robots' bomb, the arcade's projectile type 4 (REA: robot_bomb $12598, bomb_tick $12886,
; bomb_fly $1293A, bomb_explode $129EA, proj_hit_robo $5B78; its model is tools/bomb1c.py, exact on walk1). It lives
; in one of the bombs' own DBM_N slots (BM1b: msx/ram.inc DBM_S0-DBM_S3, listed in dbm_sl), as the arcade's lives in its
; projectile table, whose 30 slots never ran out: BM1's eb_tab slots, shared with the troopers' shots, dropped 8 of 26
; openings' bombs. msx/bullets.asm eb_update runs dbm_upd after its bullets (through fx_far). Not drawn (the
; placeholder: eb_tab's sprites are the bullets'; BM2 draws the look the user picks). The slot (DBM_LEN bytes, eb_tab's
; layout +0-+11): +0 DBM_T while it lives (any other value: free); +1 0; +2 x's fraction (its 16.16's high byte: the step 1.375 needs no more);
;   +3 x; +5 y's fraction (high byte); +6 y; +8 +$22 the speed (8.8); +10 in flight y's fraction's low byte, in the
;   burst bomb_explode's calls (1-24: the pose 2 + calls / 4); +11 bit 0 the flight set up (+$1D bit 0), bit 1 the
;   flight's pose (+$12), bit 2 left (+$1D bit 2), bit 3 falling (+$1D bit 3), bit 4 the pose timer +$1E at 1 (else
;   2), bit 5 +$1C bit 0 (on the ground or hit), bit 6 +$1C bit 1 (it hit him), bit 7 the state (+1: 1 the burst).
dbm_new:                        ; (o1c_open's state 5, the working block's robot) robot_bomb: the first free one of
        push ix                 ; the bombs' own slots (none free: no bomb; DBM_N rules that out on map 5) at (x, y -
        ld hl,dbm_sl            ; 24), left when +$40 is 0 ($12614); then its first tick, as task_17 runs after the
        ld b,DBM_N              ; objects in the arcade's tick (eb_update ran before the robots here; it waits while he
dbm_n1:                         ; draws his gun: so does this first tick)
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld a,(de)
        cp DBM_T
        jr z,dbm_n1b
        cp DBM_Z                ; (BM2) a slot freed in this tick's dbm_upd is not free yet: the arcade's robot_bomb
        jr nz,dbm_n2            ; runs before task_17 frees it (the objects first), so it takes another slot
dbm_n1b:
        djnz dbm_n1
        jr dbm_n5
dbm_n2:
        push de
        pop ix
        ex de,hl
        xor a
        ld b,DBM_LEN
dbm_n3:
        ld (hl),a
        inc hl
        djnz dbm_n3
        ld (ix+0),DBM_T
        ld hl,(en_x)
        ld (ix+3),l
        ld (ix+4),h
        ld hl,(en_y)
        ld de,-24
        add hl,de
        ld (ix+6),l
        ld (ix+7),h
        ld a,(en_burst)
        or a
        jr nz,dbm_n4
        set 2,(ix+11)
dbm_n4:
        if V9K                  ; (om5) maps 5, (oc4) 6 and (ot4) 7: the shots' turn as eb_update had it in this tick (msx/v9k/v9gate5.asm J7_QS)
        ld a,(st_map)
        cp 8
        ld a,(J7_SQ)
        jr c,dbm_n4a
        endif
        ld a,(r_seq)
dbm_n4a:
        and 3
        call z,x_dbm_tick
dbm_n5:
        ld hl,(en_x)            ; (FIX36b, the user's decision 2026-11-28: "deixar em silencio robos fora da tela") no
        ld de,(cam_x)           ;   $14 while none of the robot lies in the view. Its box: x - 16 to x + 15 and y - 48 to
        or a                    ;   y - 1 (tools/msxrobot.py's pictures: 32 wide, 32 or 48 lines, anchor 16, 32 or 48);
        sbc hl,de               ;   the view: the camera's 256 columns (cam_x + 256, the arcade's camera, as dbm_out)
        ld de,15-256            ;   and the play field's PLAY_H lines from v_eby + 15 (the sprite plane's test of
        add hl,de               ;   msx/bud_far.asm bb_xy and msx/bullets.asm eb_place). The arcade plays it anyway
        ld de,256+31            ;   (robot_open, no view test): a difference from the arcade. The bomb is untouched
        or a                    ;   (it still spawns, and out of view it is gone at once: dbm_out)
        sbc hl,de
        jr nc,dbm_n6            ; (x - camera + 15, unsigned, 287 or more: none of its columns in view)
        ld hl,(en_y)
        ld de,(v_eby)
        or a
        sbc hl,de
        ld de,-16
        add hl,de
        ld de,PLAY_H+47
        or a
        sbc hl,de
        jr nc,dbm_n6            ; (y - (v_eby + 15) - 1, unsigned, 247 or more: none of its lines in view)
        ld a,014h               ; (robot_open's sound $14, with or without a bomb)
        call sfx
dbm_n6:
        pop ix
        ret

dbm_upd:                        ; (msx/bullets.asm eb_update, after its bullets) every live bomb's tick, in dbm_sl's
        ld a,(st_map)           ; order; map 5 only: elsewhere the slots' bytes are another map's
        cp 5
        if M6_ON
        jr z,$+5                ; (M6b2b: map 6 too)
        cp 6
        endif
        if M7_ON
        ret c                   ; (FIX36, FIX36b) maps 5-7: map 7's dome robots fire them too. Test138's mapa 9 (the
        else                    ;   user's replay) took a slot at each opening and never ticked it: no bomb flew, burst
        ret nz                  ;   or was freed (dbm_out), the four slots stuck at DBM_T. ret c for ret nz: the T-states
        endif                   ;   of every map as before (maps 1-4 45, map 5 32, map 6 39; map 7 39). st_map FFh
                                ;   (the bonus rounds, the ending) passes, but never comes here: eb_update runs in a
                                ;   map's tick only (msx/frame.asm), never in msx/far9.asm's or msx/far13.asm's loops
        if V9K                  ; (om5) a new shot's first tick (msx/v9k/v9gate5.asm J5_FM) passes here too: no step of theirs (they fell
        cp 5                    ; one step sooner for every shot fired while they flew: MAME n7n 1348)
        jr nz,dbm_u0
        ld a,(J7_NB)
        or a
        ret nz
dbm_u0:
        endif
        ld hl,dbm_sl
        ld b,DBM_N
dbm_u1:
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld a,(de)
        cp DBM_T
        jr z,dbm_u3
        cp DBM_Z                ; (BM2) freed in the last tick: free from now, before this tick's robots (robot_bomb
        jr nz,dbm_u2            ; then takes it, as the arcade's takes a slot task_17 freed in the tick before)
        if V9K == 0             ; (om5: this edition has no such drawer, and the slots it never let go kept later bombs away: MAME n7n 1530)
        ld a,(BU_OFF)           ; (BM3b) in the walk, not while its burst is still on the pages: its place is the slot's
        or a                    ; x and y until the drawer takes it off (an item that waited a tick: dl_obst, no room)
        jr nz,dbm_u4
        push hl
        ld a,DBM_N
        sub b
        add a,BU_P&255
        ld l,a
        ld h,BU_P/256
        ld a,(hl)
        pop hl
        and 15
        jr nz,dbm_u2
        endif
dbm_u4:
        xor a
        ld (de),a
        jr dbm_u2
dbm_u3:
        push hl
        push bc
        push de
        pop ix
        call x_dbm_tick
        call pump               ; (as eb_update does after each slot)
        pop bc
        pop hl
dbm_u2:
        djnz dbm_u1
        ret

dbm_clr:                        ; (proj_clear $2940: msx/boss5.asm; the set-up's "no bullets": msx/sprinit_far.asm)
        ld a,(st_map)           ; every bomb gone; map 5 only (elsewhere the slots' bytes are another map's)
        cp 5
        if M6_ON
        jr z,$+5                ; (M6b2b: map 6 too)
        cp 6
        endif
        if M7_ON
        ret c                   ; (FIX36, FIX36b) maps 5-7: map 7's set-up and $25's kill (msx/ed25.asm, proj_clear)
        else                    ;   too; the old T-states. Its callers (msx/sprinit_far.asm, after stage_set: maps 1-7;
        ret nz                  ;   msx/boss5.asm, boss6.asm, ed25.asm: maps 5-7) never run with st_map FFh
        endif
        ld hl,dbm_sl
        ld b,DBM_N
dbm_c1:
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        xor a
        ld (de),a
        djnz dbm_c1
        ret

dbm_pat:                        ; (BM3; the set-up, msx/sprinit_far.asm) maps 5-6: the ball's four patterns (the blob BMB,
        ld a,(st_map)           ; tools/msxbomb.py: pose 0's A and B, pose 1's) into sprite patterns BB_PAT-BB_PAT+3 of
        cp 5                    ; both sets (1F000h set 0, 1E000h set 1, as msx/sprinit_far.asm puts the bullets')
        if M6_ON
        jr z,dbp0               ; (M6b2b: map 6 too)
        cp 6
        endif
        if M7_ON
        jr z,dbp0
        cp 7                    ; (FIX39) map 7 too: the up-high slot's pictures of 10-14 entries take 41 and on there
        endif                   ;   (test138's replay; FIX39b: map 5's too, test139's), so msx/bud_far.asm bb_v7 writes
        ret nz                  ;   them again in a set it left, and BB_V + the set says they are the ball's
dbp0:
        ld a,1
        ld (BB_V),a
        ld (BB_V+1),a
        if V9K                  ; (jy2) the V9990 edition leaves BMB out: nothing into the V9958
        ret
        else
        ld a,(sh_8)
        push af
        ld a,BMB_BANK
        call map8
        ld hl,03000h+BB_PAT*32
        call dbp1
        ld hl,02000h+BB_PAT*32
        call dbp1
        pop af
        jp map8
dbp1:
        ld a,7
        call vram_ati
        ld hl,08000h             ; (the blob's start: its patterns)
        ld b,8
dbp2:
        push bc
        ld c,VDP_DATA
        call outi16
        pop bc
        djnz dbp2
        ret
        endif

dbm_sl:                         ; the bombs' own slots (msx/ram.inc)
        dw DBM_S0,DBM_S1,DBM_S2,DBM_S3
        if DBM_N != 4
        error "msx/far27.asm: dbm_sl lists 4 slots"
        endif

x_dbm_tick:                     ; bomb_tick $12886, IX -> its slot (dbm_upd, dbm_new; IX kept)
        if V9K                  ; (om5) and then the HuC6280's test, which takes the whole projectile table, the bombs with it ($2202): type 4's
        call dbm_tk             ; box (0, 0, 8, 2) ($24DA), its loss 2 ($2335), once a bomb, in flight or in its burst (+$1F 4, which nothing
        ld a,(ix+0)             ; counts down for it; here +1): MAME n7n 1587, n7r 935, n7w2 998
        cp DBM_T
        ret nz                  ; (freed)
        ld a,(ix+1)
        or a
        ret nz
        call robo_body
        ld l,(ix+3)
        ld h,(ix+4)
        ld (bx_b),hl
        ld l,(ix+6)
        ld h,(ix+7)
        ld (bx_b+2),hl
        ld hl,2*256+8
        ld (bx_b+4),hl
        call box_hit
        ret z
        ld (ix+1),4
        push ix
        ld a,2*DAMAGE_X
        call robo_loss
        pop ix
        ret
dbm_tk:
        endif
        bit 7,(ix+11)
        jp nz,dbm_x
        bit 0,(ix+11)           ; bomb_fly $1293A: its first call +$22 6.0 (the pose timer 2: bit 4 clear)
        jr nz,dbm_f1
        set 0,(ix+11)
        ld (ix+8),0
        ld (ix+9),6
dbm_f1:
        ld l,(ix+8)             ; the move P = +$22 x 240 rising, x 288 falling (16.16 in C:D:E): +$22 x 256 -+ +$22
        ld h,(ix+9)             ; x 16 (x 32)
        ld e,l
        ld d,h
        xor a
        ld b,4
        bit 3,(ix+11)
        jr z,dbm_f2
        inc b
dbm_f2:
        sla e
        rl d
        rla
        djnz dbm_f2
        ld c,a
        bit 3,(ix+11)
        jr nz,dbm_f3
        xor a                   ; rising: P = S x 256 - S x 16; y - P
        sub e
        ld e,a
        ld a,l
        sbc a,d
        ld d,a
        ld a,h
        sbc a,c
        ld c,a
        ld a,(ix+10)
        sub e
        ld (ix+10),a
        ld a,(ix+5)
        sbc a,d
        ld (ix+5),a
        ld l,(ix+6)
        ld h,(ix+7)
        ld b,0
        sbc hl,bc
        jr dbm_f4
dbm_f3:
        ld a,l                  ; falling: P = S x 256 + S x 32; y + P
        add a,d
        ld d,a
        ld a,h
        adc a,c
        ld c,a
        ld a,(ix+10)
        add a,e
        ld (ix+10),a
        ld a,(ix+5)
        adc a,d
        ld (ix+5),a
        ld l,(ix+6)
        ld h,(ix+7)
        ld b,0
        adc hl,bc
dbm_f4:
        ld (ix+6),l
        ld (ix+7),h
        ld (ix+8),d             ; +$22 = P >> 8
        ld (ix+9),c
        ld a,c                  ; falling from the call whose move is under 1 px (P & $F0000 = 0)
        and 0Fh
        jr nz,dbm_f5
        set 3,(ix+11)
dbm_f5:
        ld a,(ix+2)             ; x +- 1.375 ($16000)
        ld l,(ix+3)
        ld h,(ix+4)
        ld de,1
        bit 2,(ix+11)
        jr nz,dbm_f6
        add a,60h
        adc hl,de
        jr dbm_f7
dbm_f6:
        sub 60h
        sbc hl,de
dbm_f7:
        ld (ix+2),a
        ld (ix+3),l
        ld (ix+4),h
        ld a,(ix+11)            ; the pose 0/1 every 2 calls (+$1E 2, 1)
        xor 10h
        bit 4,a
        jr nz,dbm_f8
        xor 2
dbm_f8:
        ld (ix+11),a
        ld de,(cam_x)           ; freed out of the camera + [0, 272) on either axis ($FF8F7C = cam_x + 256,
        or a                    ; $FF8F7E = cam_y; HL = x)
        sbc hl,de
        dec h
        call dbm_out
        jr nc,dbm_free
        ld l,(ix+6)
        ld h,(ix+7)
        ld de,(cam_y)
        or a
        sbc hl,de
        call dbm_out
        jr c,dbm_ph
dbm_free:
        ld (ix+0),DBM_Z         ; (BM2) freed, reusable from the next tick (dbm_upd): the arcade frees it in task_17,
        ret                     ; after the objects, so robot_bomb never reuses it in the same tick
dbm_out:                        ; HL: NC when 272 or more (unsigned)
        ld de,272
        or a
        sbc hl,de
        ret
dbm_x:
        ld a,(ix+10)            ; bomb_explode $129EA: the first call sound $25; the pose 2 + calls / 4 (2 for 3 calls,
        or a                    ; 3-7 for 4 each); freed at the 24th call
        jr nz,dbm_x1
        push ix
        ld a,025h
        call sfx
        pop ix
        xor a
dbm_x1:
        inc a
        ld (ix+10),a
        cp 24
        jr nc,dbm_free
dbm_ph:
        bit 5,(ix+11)           ; while it lives: the ground probe until on the ground (ground_probe $1C32 at (x, y):
        jr nz,dbm_h             ; a solid cell, gnd_probe not 0; map 5's seventh block as o1cw1's): y - 24, the burst,
        ld l,(ix+3)             ; no test of him that tick
        ld h,(ix+4)
        ld a,h
        cp 7
        jr nz,dbm_g1
        ld h,1
dbm_g1:
        ld e,(ix+6)
        ld d,(ix+7)
        push ix
        call gnd_probe
        pop ix
        or a
        jr z,dbm_h
        set 5,(ix+11)
        ld l,(ix+6)
        ld h,(ix+7)
        ld de,-24
        add hl,de
        ld (ix+6),l
        ld (ix+7),h
        jr dbm_b
dbm_h:
        bit 6,(ix+11)           ; then his body until one hit (proj_hit_robo $5B78: box_hit $7DC2 with bomb_boxes
        ret nz                  ; $CADA, poses 0-1 (0, 0, 8, 8), 2-7 (0, 0, 24, 24)); a hit: his loss (player_loss
        call robo_body          ; $735E takes D7: walk1's three hits took 3 each) x DAMAGE_X, the burst (in the air:
        ld l,(ix+3)             ; its y kept)
        ld h,(ix+4)
        ld (bx_b),hl
        ld l,(ix+6)
        ld h,(ix+7)
        ld (bx_b+2),hl
        ld a,8
        bit 7,(ix+11)
        jr z,dbm_h1
        ld a,24
dbm_h1:
        ld (bx_b+4),a
        ld (bx_b+5),a
        call box_hit
        ret z
        ld a,(ix+11)
        or 60h
        ld (ix+11),a
        push ix
        if V9K
        ld a,1*DAMAGE_X         ; (om5: $5BAA; walk1's 3 were this and the HuC6280's 2)
        else
        ld a,3*DAMAGE_X
        endif
        call robo_loss
        pop ix
dbm_b:
        bit 7,(ix+11)           ; state 1 (a burst on the ground goes on)
        ret nz
        set 7,(ix+11)
        ld (ix+10),0
        ret
; --- (BM3b) the bombs' bursts drawn by the VDP at 2/3 in map 5's walk, as actors of the robots' drawer (msx/rbjob.inc;
; build/archive/m2/f10/bm3b.md). tools/msxbomb.py's strip (the blob BMB's BB_STRIP, BB_SW x BB_SH) lies in the tile
; cache's rows 11-12 (x 0-127 of lines BU_VY-BU_VY+31), held with the windows' slots from the first robot (rj_hold) and
; loaded by the first list that looks at a burst (bu_want: outside the tick's VRAM streams, as dl_load's tiles). Burst k
; is the slot dbm_sl k in its burst (+11 bit 7): the arcade's pose 2 + calls / 4 (pose 2 for 3 ticks, 3-7 for 4 each,
; then freed), its picture's anchor (bu_tab) at the slot's x and y (the world: the map plus 256, 256). The list
; (dl_build, after the robots' items) takes an item for each burst whose pose wanted differs from the one drawn (BU_P),
; or whose page's columns moved since (BU_H): the union of its old box and its new. Its phases: the tile cells under it
; into the scratch (bu_fill, HMMM); the robots that meet it, then the bursts (bu_pc, LMMM TIMP: +7 names the bursts the
; list draws at their wanted poses by then); the copies, as the robots' items. A robot's item draws the bursts that meet
; it at their poses drawn. The list's end records the bursts (bu_rec); a freed slot waits while its burst is on the
; pages (dbm_upd). Not in the fight: $2D's job (msx/b5rob.inc) does not draw them yet.
bu_slot:                        ; A = a burst: IX -> its slot (HL spent)
        add a,a
        add a,dbm_sl&255
        ld l,a
        ld a,0
        adc a,dbm_sl>>8
        ld h,a
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        push hl
        pop ix
        ret
bu_want:                        ; (dl_bu) C = a burst, E = the page's first map column held: NZ when it wants an item, BU_U
        ld a,(BU_LD)            ; its union (x0, x1, y0, y1 words; x1, y1 past the last); BU_P's high nibble its pose
        or a                    ; wanted (C, E kept)
        call z,bu_load
        ld a,c
        call bu_slot
        ld d,0
        ld a,(ix+0)
        cp DBM_T
        jr nz,buw1
        bit 7,(ix+11)
        jr z,buw1
        ld a,(ix+10)            ; (the pose: 2 + calls / 4, calls 1-23)
        srl a
        srl a
        add a,2
        cp 8
        jr nc,buw1
        ld d,a
buw1:                           ; D = the pose wanted (0 none)
        ld b,0
        ld hl,BU_P
        add hl,bc
        ld a,(hl)
        and 15
        ld b,a                  ; B = the pose drawn
        ld a,d
        rlca
        rlca
        rlca
        rlca
        or b
        ld (hl),a
        ld a,d
        cp b
        jr nz,buw2
        or a
        ret z                   ; (none drawn, none wanted)
        inc hl                  ; (the same pose: again when the page's columns moved)
        inc hl
        inc hl
        inc hl
        ld a,(hl)
        cp e
        ret z
buw2:
        ld hl,0FFFFh
        ld (BU_U),hl
        ld a,b
        call bu_uadd
        ld a,d
        call bu_uadd
        or 1
        ret
bu_uadd:                        ; A = a pose (0: none), IX -> its slot: its box into the union BU_U (DE, IX kept)
        or a
        ret z
        push de
        call bu_box             ; HL = its map x, DE = its top, B = its width, C = its lines
        push de
        push bc
        ex de,hl
        ld hl,(BU_U)
        ld a,h
        and l
        inc a
        jr z,buu_n
        or a
        sbc hl,de
        jr c,buu1
        ld (BU_U),de
buu1:
        pop bc
        push bc
        ld l,b
        ld h,0
        add hl,de
        ex de,hl
        ld hl,(BU_U+2)
        or a
        sbc hl,de
        jr nc,buu2
        ld (BU_U+2),de
buu2:
        pop bc
        pop de
        ld hl,(BU_U+4)
        or a
        sbc hl,de
        jr c,buu3
        ld (BU_U+4),de
buu3:
        ld l,c
        ld h,0
        add hl,de
        ex de,hl
        ld hl,(BU_U+6)
        or a
        sbc hl,de
        jr nc,buu4
        ld (BU_U+6),de
buu4:
        pop de
        ret
buu_n:
        ld (BU_U),de
        pop bc
        push bc
        ld l,b
        ld h,0
        add hl,de
        ld (BU_U+2),hl
        pop bc
        pop de
        ld (BU_U+4),de
        ld l,c
        ld h,0
        add hl,de
        ld (BU_U+6),hl
        pop de
        ret
bu_box:                         ; A = a pose 2-7, IX -> its slot: HL = its box's map x, DE = its top's map line, B = its
        sub 2                   ; width, C = its lines, BU_T+6 its x in the strip (IX kept)
        ld c,a
        add a,a
        add a,a
        add a,c
        add a,bu_tab&255
        ld l,a
        ld a,0
        adc a,bu_tab>>8
        ld h,a
        ld a,(hl)
        ld (BU_T+6),a
        inc hl
        ld b,(hl)
        inc hl
        ld c,(hl)
        inc hl
        ld e,(hl)
        inc hl
        ld a,(hl)
        push bc
        ld c,a
        ld b,0
        ld l,(ix+6)
        ld h,(ix+7)
        or a
        sbc hl,bc
        dec h                   ; (less 256: the map's)
        push hl
        ld d,0
        ld l,(ix+3)
        ld h,(ix+4)
        or a
        sbc hl,de
        dec h
        pop de
        pop bc
        ret
bu_item:                        ; (dl_bu: room in the list, nothing else in the union) C = a burst, E = the page's first map
        ld hl,(BU_U)            ; column held: its union BU_U into the list's next item (x0 and x1 even): C (the flag)
        bit 7,h                 ; when added; BU_T+2 its top, BU_T+4 its x down to 16 (dl_load's window, the tiles)
        jr z,bui1
        ld hl,0
bui1:
        res 0,l
        ld (BU_U),hl
        push de
        ex de,hl
        ld hl,(BU_U+2)
        inc hl
        res 0,l
        or a
        sbc hl,de
        ld a,h
        or a
        jr nz,bui_no
        ld a,l
        cp 49
        jr nc,bui_no
        ld b,a                  ; B = its width
        ld hl,(BU_U+6)
        ld de,(BU_U+4)
        or a
        sbc hl,de
        ld a,h
        or a
        jr nz,bui_no
        ld a,l
        cp 49
        jr nc,bui_no
        pop de
        ld d,a                  ; D = its lines
        ld a,(BU_DL)
        add a,a
        add a,a
        add a,a
        push de
        ld e,a
        ld d,0
        ld iy,BU_DL+7
        add iy,de
        pop de
        ld hl,(BU_U)
        ld (iy+0),l
        ld (iy+1),h
        ld (iy+2),b
        ld (iy+3),d
        ld a,l
        and 0F0h
        ld l,a
        ld (BU_T+4),hl
        ld hl,(BU_U+4)
        ld (iy+4),l
        ld (iy+5),h
        ld (BU_T+2),hl
        ld a,(BU_DL+5)          ; the flags: a burst's item (bit 3), the list's robots at their wanted places (bits 4-5)
        and 3
        rlca
        rlca
        rlca
        rlca
        or 8
        ld (iy+6),a
        ld a,c                  ; DL_M: the burst's bit (4 + k); +7: the bursts at their wanted poses in it (those built
        call bu_bit             ; so far and this one), and k
        ld hl,BU_DL+5
        or (hl)
        ld (hl),a
        and 0F0h
        or c
        ld (iy+7),a
        ld hl,BU_DL
        inc (hl)
        ld b,0
        ld hl,BU_H
        add hl,bc
        ld (hl),e
        scf
        ret
bui_no:
        pop de
        or a
        ret
bu_bit:                         ; A = a burst: A = 16 << it (B spent)
        ld b,a
        inc b
        ld a,8
bub1:
        add a,a
        djnz bub1
        ret
bu_fill:                        ; (dls_rf, a burst's item IY) the next tile cell under it into the scratch (HMMM), its part in
        ld a,(iy+0)             ; the item (DL_A the cell's row in it, DL_B its column): NC issued; C none left
        and 15
        ld (BU_T),a             ; (ox: the item's x in its first cell)
        ld a,(iy+4)
        and 15
        ld (BU_T+1),a           ; (oy)
buf0:
        ld a,(BU_DL+3)          ; the row's lines in the item: max(0, 16 a - oy) to min(lines, 16 a + 16 - oy)
        add a,a
        add a,a
        add a,a
        add a,a
        ld hl,BU_T+1
        sub (hl)
        jr nc,buf1
        xor a
buf1:
        cp (iy+3)
        ccf
        ret c                   ; (past its lines: none left)
        ld (BU_T+2),a
        ld a,(BU_DL+3)
        inc a
        add a,a
        add a,a
        add a,a
        add a,a
        sub (hl)
        cp (iy+3)
        jr c,buf2
        ld a,(iy+3)
buf2:
        ld hl,BU_T+2
        sub (hl)
        ld (BU_T+3),a
        ld a,(BU_DL+4)          ; the column's pixels: max(0, 16 b - ox) to min(width, 16 b + 16 - ox)
        add a,a
        add a,a
        add a,a
        add a,a
        ld hl,BU_T
        sub (hl)
        jr nc,buf3
        xor a
buf3:
        cp (iy+2)
        jr c,buf4
        xor a                   ; (past its width: the next row)
        ld (BU_DL+4),a
        ld hl,BU_DL+3
        inc (hl)
        jr buf0
buf4:
        ld (BU_T+4),a
        ld a,(BU_DL+4)
        inc a
        add a,a
        add a,a
        add a,a
        add a,a
        sub (hl)
        cp (iy+2)
        jr c,buf5
        ld a,(iy+2)
buf5:
        ld hl,BU_T+4
        sub (hl)
        ld (BU_T+5),a
        ld l,(iy+4)             ; the cell: the map's row y0 / 16 + a, its column x0 / 16 + b
        ld h,(iy+5)
        call bu_d16
        ld hl,BU_DL+3
        add a,(hl)
        push af
        ld l,(iy+0)
        ld h,(iy+1)
        call bu_d16
        ld hl,BU_DL+4
        add a,(hl)
        inc (hl)                ; (the next column at the next call)
        add a,a
        ld c,a
        ld a,0
        adc a,a
        ld b,a                  ; BC = the column x 2
        pop af
        call map_word           ; DE = the cell's word
        ld a,d
        and 1
        ld d,a
        ld hl,tc_slot
        add hl,de
        ld a,(hl)               ; its slot (loaded when the list was built: dl_load)
        ld c,a
        inc a
        jp z,buf0               ; (none: skipped, as dls_rf's)
        ld a,c                  ; SX = 16 (the slot mod 16) + its first pixel in the cell
        and 15
        add a,a
        add a,a
        add a,a
        add a,a
        ld b,a
        ld a,(BU_T+4)
        ld hl,BU_T
        add a,(hl)
        and 15
        add a,b
        ld (cmd_p),a
        ld a,c                  ; SY = 512 + 16 (the slot / 16) + its first line in the cell
        and 0F0h
        ld b,a
        ld a,(BU_T+2)
        ld hl,BU_T+1
        add a,(hl)
        and 15
        add a,b
        ld (cmd_p+2),a
        ld a,2
        ld (cmd_p+3),a
        ld a,(BU_T+4)
        add a,BU_DSX
        ld (cmd_p+4),a
        ld a,(BU_T+2)
        if M6_ON
        call bu_lo
        else
        add a,BU_DSY&255
        endif
        ld (cmd_p+6),a
        if M6_ON
        call bu_hi
        else
        ld a,BU_DSY>>8
        endif
        ld (cmd_p+7),a
        ld a,(BU_T+5)
        ld (cmd_p+8),a
        ld a,(BU_T+3)
        ld (cmd_p+10),a
        ld a,0D0h               ; (HMMM)
        call bu_go
        or a
        ret
bu_d16:                         ; A = HL / 16 (HL < 4096)
        ld a,l
        srl h
        rra
        srl h
        rra
        srl h
        rra
        srl h
        rra
        ret
bu_pc:                          ; (dls_pc, the item IY, after the robots: DL_A - RB_N the burst) the next burst meeting the
        ld a,(BU_DL+3)          ; item, its picture cut to it (LMMM TIMP): NC issued; C none left
        sub BU_RN
        cp DBM_N
        ccf
        ret c
        ld hl,BU_DL+3
        inc (hl)
        ld c,a
        ld b,0
        ld hl,BU_P
        add hl,bc
        ld e,(hl)               ; its poses
        call bu_bit
        and (iy+7)
        ld a,e
        jr z,bup1
        rrca                    ; (the item draws it at its wanted pose)
        rrca
        rrca
        rrca
bup1:
        and 15
        jp z,bu_pc
        push af
        ld a,c
        call bu_slot
        pop af
        call bu_box             ; HL = its map x, DE = its top, B = its width, C = its lines
        push de
        push bc
        ld e,(iy+0)
        ld d,(iy+1)
        or a
        sbc hl,de
        ld c,b
        ld b,(iy+2)
        call bu_cut             ; C: A = its start in the item, D = in the picture, E = the size
        pop bc
        pop hl
        jp nc,bu_pc
        ld (BU_T),a
        ld a,d
        ld (BU_T+1),a
        ld a,e
        ld (BU_T+2),a
        ld e,(iy+4)
        ld d,(iy+5)
        or a
        sbc hl,de
        ld b,(iy+3)
        call bu_cut
        jp nc,bu_pc
        if M6_ON
        call bu_lo
        else
        add a,BU_DSY&255
        endif
        ld (cmd_p+6),a
        if M6_ON
        call bu_hi
        else
        ld a,BU_DSY>>8
        endif
        ld (cmd_p+7),a
        ld a,d
        if M6_ON
        call bv_lo
        else
        add a,BU_VY&255
        endif
        ld (cmd_p+2),a
        if M6_ON
        call bv_hi
        else
        ld a,BU_VY>>8
        endif
        ld (cmd_p+3),a
        ld a,e
        ld (cmd_p+10),a
        ld a,(BU_T+6)
        ld hl,BU_T+1
        add a,(hl)
        ld (cmd_p),a
        ld a,(BU_T)
        add a,BU_DSX
        ld (cmd_p+4),a
        ld a,(BU_T+2)
        ld (cmd_p+8),a
        ld a,098h               ; (LMMM TIMP)
        call bu_go
        or a
        ret
bu_cut:                         ; HL = a box's start less the item's (signed), C = its size, B = the item's: NC when they do
        bit 7,h                 ; not meet; else C (the flag), A = its start in the item, D = its first pixel's in the
        jr nz,buc_l             ; picture, E = the size met
        ld a,h
        or a
        ret nz
        ld a,l
        cp b
        ret nc
        ld e,a
        add a,c
        cp b
        jr c,buc1
        ld a,b
buc1:
        sub e
        ld d,a
        ld a,e
        ld e,d
        ld d,0
        scf
        ret
buc_l:
        ld a,h
        inc a
        jr nz,buc_no
        ld a,l
        neg
        jr z,buc_no
        cp c
        jr nc,buc_no
        ld d,a
        ld a,c
        sub d
        cp b
        jr c,buc2
        ld a,b
buc2:
        ld e,a
        xor a
        scf
        ret
buc_no:
        or a
        ret
bu_go:                          ; A = the command: cmd_p's other bytes, then issued (msx/rbjob.inc sb_go's)
        ld (cmd_p+14),a
        xor a
        ld (cmd_p+1),a
        ld (cmd_p+5),a
        ld (cmd_p+9),a
        ld (cmd_p+11),a
        ld (cmd_p+12),a
        ld (cmd_p+13),a
        ld hl,cmd_p
        jp vdp_cmd_go
bu_rec:                         ; (dl_end) the list's bursts (DL_M bits 4-7) drawn at their wanted poses
        ld a,(BU_DL+5)
        rrca
        rrca
        rrca
        rrca
        ld c,a
        ld hl,BU_P
        ld b,DBM_N
bur1:
        rr c
        jr nc,bur2
        ld a,(hl)
        rrca
        rrca
        rrca
        rrca
        and 15
        ld (hl),a
bur2:
        inc hl
        djnz bur1
        ret
        if M6_ON
bu_reg:                         ; (M6S2h; msx/rbjob.inc sbr6, map 6) the bursts into the union SBU (BU_U) before it
        ld a,(BU_T+6)           ; (bu_box writes BU_T+6, a list's burst's x in the strip, which bu_pc reads in a later
        push af                 ; phase: kept)
        call bug0
        pop af
        ld (BU_T+6),a
        ret
bug0:
        ld c,0                  ; becomes the robots' region RG6: each one's box at its pose drawn (BU_P's low nibble)
bug1:                           ; and, while a list runs (RJ_CH), at its pose wanted (the high nibble), as sb_region
        ld b,0                  ; takes the robots'. The fighters' cells (rj_cmeet), the cages' job (cv_obst) and the
        ld hl,BU_P              ; crates' explosion (msx/far16.asm x_bmq16) wait for it: before, a laser's frames
        add hl,bc               ; went over a burst drawn (the HB-F1XDJ's x 32-38 at tick 732)
        ld a,(hl)
        or a
        jr z,bug3
        push bc
        push af
        ld a,c
        call bu_slot            ; (IX -> its slot)
        pop af
        push af
        and 15
        call bu_uadd
        pop af
        ld e,a
        ld a,(RJ_CH)
        or a
        jr z,bug2
        ld a,e
        rrca
        rrca
        rrca
        rrca
        and 15
        call bu_uadd
bug2:
        pop bc
bug3:
        inc c
        ld a,c
        cp DBM_N
        jr c,bug1
        ret
        endif
        if M6_ON
; --- (M6b2b) map 6's homes: the scratch at RJ_VY6, the strip at BU_VY6 (st_map's bit 1: maps 5-6 here)
bu_m6:
        push hl
        ld hl,st_map
        bit 1,(hl)
        pop hl
        ret
bu_lo:
        call bu_m6
        jr nz,bulo6
        add a,BU_DSY&255
        ret
bulo6:
        add a,RJ_VY6&255
        ret
bu_hi:
        call bu_m6
        ld a,BU_DSY>>8
        ret z
        ld a,RJ_VY6>>8
        ret
bv_lo:
        call bu_m6
        jr nz,bvlo6
        add a,BU_VY&255
        ret
bvlo6:
        add a,BU_VY6&255
        ret
bv_hi:
        call bu_m6
        ld a,BU_VY>>8
        ret z
        ld a,BU_VY6>>8
        ret
bu_vh:
        ld hl,(BU_VY*128)&03FFFh
        call bu_m6
        ret z
        ld hl,(BU_VY6*128)&03FFFh
        ret
bu_va:
        call bu_m6
        ld a,(BU_VY*128)>>14
        ret z
        ld a,(BU_VY6*128)>>14
        ret
        endif
bu_hold:                        ; (rj_hold, the first robot) none drawn, the strip not loaded; its slots held (tc_ref 2), their
        xor a                   ; tiles forgotten (rj_hold's way)
        ld (BU_LD),a
        ld hl,BU_P
        ld b,8
buh0:
        ld (hl),a
        inc hl
        djnz buh0
        if M6_ON
        ld a,(st_map)           ; (M6b2b) map 6: the strip in page 3 (BU_VY6), no tile slot held
        cp 6
        if M7_ON                ; (F12a) maps 6 and 7, the vertical maps (st_map >= 6)
        ret nc
        else
        ret z
        endif
        ld c,BU_S0
        else
        ld c,BU_S0
        endif
        ld b,16
buh1:
        ld l,c
        ld h,0
        ld de,tc_ref
        add hl,de
        ld (hl),2
        ld l,c
        ld h,0
        add hl,hl
        ld de,tc_tile
        add hl,de
        ld e,(hl)
        ld (hl),0FFh
        inc hl
        ld d,(hl)
        ld (hl),0FFh
        ld a,e
        and d
        inc a
        jr z,buh2
        ld hl,tc_slot
        add hl,de
        ld (hl),0FFh
buh2:
        inc c
        ld a,c
        and 15
        cp 8
        jr c,buh3
        ld a,c
        add a,8
        ld c,a
buh3:
        djnz buh1
        ret
bu_load:                        ; (bu_want, the first) the strip into its slots: the blob BMB at 8000h, its lines by vram_ati
        push bc                 ; (the interrupts on) and OTIR
        push de
        ld a,1
        ld (BU_LD),a
        if V9K == 0             ; (jy2: BMB as in dbm_pat)
        ld a,(sh_8)
        push af
        ld a,BMB_BANK
        call map8
        ld de,08000h+BB_STRIP
        if M6_ON
        call bu_vh
        else
        ld hl,(BU_VY*128)&03FFFh
        endif
        ld b,BB_SH
bul1:
        push bc
        push hl
        if M6_ON
        call bu_va
        else
        ld a,(BU_VY*128)>>14
        endif
        call vram_ati
        ex de,hl
        ld bc,(BB_SW/2)*256+VDP_DATA
        otir
        ex de,hl
        pop hl
        ld bc,128
        add hl,bc
        pop bc
        djnz bul1
        pop af
        call map8
        endif
        pop de
        pop bc
        ret
; --- (BM3d) the bursts in the fight: from the set-up's last step on, $2D's page-flip job (msx/b5rob.inc) draws them as
; it draws the dome robots (build/archive/m2/f10/bm3d.md). Burst k's records: its anchor (BF_X: page x, word; BF_Y: page
; line), its pose on each page (BF_PG = BU_P: page 0's in the low nibble, page 1's in the high; 0 none) and the job's
; (BF_PJ = BU_H). Its union (rf_xb: its boxes on both pages and the job's, sides even, view lines) joins the robots':
; restored from the tiles (rf_rest), outside vf_sync (rf_vsr), item D's repair (x_rf_dfix), $2D's leave-out rule (rf_d2q).
; The job draws each pose after the robots' strips (6: LMMM TIMP from the strip, bu_tab's x, width, lines). $2D's
; homes take the strip's walk place (page 2's lines 670-765 hold its bodies), so the first bf_want after the hand-over
; loads it into the tile cache's rows 2-3 (BF_VY, slots BF_S0: held). A new burst in a slot whose last one is still on a
; page waits until the job has taken that one off both pages (the pages' records keep one anchor a burst).
        if V9K                  ; (om5) the V9990 edition never comes here (the fight's set-up and its job are the V9958's: msx/boss5.asm):
bf_want:                        ; left out, for the bombs' second test above (the bank's end holds an effect: Makefile V9R5FARTAIL)
bf_uni:
bf_draw:
bf_flip:
bf_hand:
        ret
        endif
        if V9K == 0
bf_hlc:                         ; HL += C (A spent)
        ld a,l
        add a,c
        ld l,a
        ret nc
        inc h
        ret
bf_xp:                          ; C = a burst: HL -> its anchor's page x (A spent)
        ld a,c
        add a,a
        add a,BF_X&255
        ld l,a
        ld a,0
        adc a,BF_X>>8
        ld h,a
        ret
bf_want:                        ; (b5_want) each burst's pose for the job (BF_PJ): NZ when one differs from the page
        ld a,(BU_LD)            ; shown's (the first call after the hand-over loads the strip first)
        or a
        call z,bf_load
        ld bc,0                 ; B: the poses that differ, C: the burst
bfw1:
        push bc
        call bfw_k
        pop bc
        ld e,a
        ld hl,BF_PJ
        call bf_hlc
        ld (hl),e
        ld hl,BF_PG
        call bf_hlc
        ld a,(d_page)
        or a
        ld a,(hl)
        jr z,bfw2
        rrca
        rrca
        rrca
        rrca
bfw2:
        and 15
        cp e
        jr z,bfw3
        inc b
bfw3:
        inc c
        ld a,c
        cp DBM_N
        jr c,bfw1
        ld a,b
        or a
        ret
bfw_k:                          ; A = burst C's pose for the job, 0 none: live in its burst (bu_want's pose), its line on
        ld a,c                  ; the page, its anchor the pages' (else it waits for them to have the old one off; C kept)
        call bu_slot
        ld a,(ix+0)
        cp DBM_T
        jr nz,bfk_n
        bit 7,(ix+11)
        jr z,bfk_n
        ld a,(ix+7)
        dec a
        jr nz,bfk_n
        ld a,(ix+10)
        srl a
        srl a
        add a,2
        cp 8
        jr nc,bfk_n
        ld b,a                  ; B = its pose
        ld l,(ix+3)
        ld h,(ix+4)
        ld de,-RF_CAMX
        add hl,de
        push hl
        pop iy                  ; IY = its anchor's page x, E its page line
        ld e,(ix+6)
        ld hl,BF_PG
        call bf_hlc
        ld d,(hl)               ; D = its poses on the pages
        ld hl,BF_Y
        call bf_hlc
        ld a,d
        or a
        jr z,bfk_t              ; (on neither page: this anchor taken)
        ld a,(hl)
        cp e
        jr nz,bfk_n
        call bf_xp
        push iy
        pop de
        ld a,(hl)
        cp e
        jr nz,bfk_n
        inc hl
        ld a,(hl)
        cp d
        jr nz,bfk_n
        ld a,b
        ret
bfk_t:
        ld (hl),e
        call bf_xp
        push iy
        pop de
        ld (hl),e
        inc hl
        ld (hl),d
        ld a,b
        ret
bfk_n:
        xor a
        ret
bf_load:                        ; the strip into the fight's place: its slots held, their tiles forgotten (bu_hold's), the
        ld a,1                  ; VDP idle, then bu_load's lines at BF_VY
        ld (BU_LD),a
        ld c,BF_S0
        ld b,16
        call buh1
        if V9K                  ; (jy2: BMB as in dbm_pat)
        ret
        else
        call vdp_wait
        ld a,(sh_8)
        push af
        ld a,BMB_BANK
        call map8
        ld de,08000h+BB_STRIP
        ld hl,(BF_VY*128)&03FFFh
        ld b,BB_SH
bfl1:
        push bc
        push hl
        ld a,(BF_VY*128)>>14
        call vram_ati
        ex de,hl
        ld bc,(BB_SW/2)*256+VDP_DATA
        otir
        ex de,hl
        pop hl
        ld bc,128
        add hl,bc
        pop bc
        djnz bfl1
        pop af
        jp map8
        endif
bf_box:                         ; A = a pose 2-7, C = a burst: its box at its anchor, cut to the page and the view: B, C
        push ix                 ; its first and last page x, D, E its first and last page line, H, L the cuts (left,
        sub 2                   ; top), A its x in the strip; C (the flag): none of it there (IX, IY kept)
        ld b,a
        add a,a
        add a,a
        add a,b
        add a,bu_tab&255
        ld l,a
        ld a,0
        adc a,bu_tab>>8
        ld h,a
        push hl
        pop ix                  ; IX -> its row: x in the strip, width, lines, anchor x, y
        ld hl,BF_Y              ; its lines: top t = the anchor's line - anchor y (-15 on), last b = t + lines - 1
        call bf_hlc
        ld l,(hl)
        ld h,0
        ld e,(ix+4)
        ld d,h
        or a
        sbc hl,de
        push hl
        ld e,(ix+2)
        dec e
        add hl,de
        ld de,VIEW_Y
        or a
        sbc hl,de
        jp m,bfb_n1             ; (b above the view: none)
        ld de,PLAY_H
        or a
        sbc hl,de
        ld e,VIEW_Y+PLAY_H-1    ; E = its last line: min(b, the view's last)
        jr nc,bfb1
        ld a,l
        add a,VIEW_Y+PLAY_H
        ld e,a
bfb1:
        pop hl                  ; t: its first line max(t, VIEW_Y), the top cut; none when t is past the view
        ld a,h
        or a
        jr nz,bfb2
        ld a,l
        cp VIEW_Y+PLAY_H
        jr nc,bfb_n
        cp VIEW_Y
        jr c,bfb2
        ld d,a
        ld l,0
        jr bfb3
bfb2:
        ld a,VIEW_Y
        sub l
        ld l,a
        ld d,VIEW_Y
bfb3:
        push de
        push hl
        call bf_xp              ; its x: left = the anchor's x - anchor x, right = left + width - 1
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld e,(ix+3)
        ld d,0
        or a
        sbc hl,de
        push hl
        ld e,(ix+1)
        dec e
        add hl,de
        bit 7,h
        jr nz,bfb_n3            ; (right left of the page: none)
        ld c,255
        ld a,h
        or a
        jr nz,bfb4
        ld c,l                  ; C = its last x: min(right, 255)
bfb4:
        pop hl                  ; left: its first x max(left, 0), the left cut; none when past the page
        ld b,0
        ld a,h
        or a
        jr z,bfb5
        bit 7,h
        jr z,bfb_n2
        ld a,l
        neg
        jr bfb6
bfb5:
        ld b,l
        xor a
bfb6:
        pop hl
        ld h,a                  ; H = the left cut, L = the top cut
        pop de
        ld a,(ix+0)
        pop ix
        or a
        ret
bfb_n3:
        pop hl
bfb_n2:
        pop hl
        pop de
        jr bfb_n
bfb_n1:
        pop hl
bfb_n:
        pop ix
        scf
        ret
bf_uni:                         ; (rf_uni) each burst's union into rf_xb: its boxes on both pages and the job's, sides even,
        ld c,0                  ; view lines (x0 FFh: none)
bfu1:
        ld a,c
        add a,a
        add a,a
        add a,rf_xb&255
        ld l,a
        ld a,0
        adc a,rf_xb>>8
        ld h,a
        push hl
        pop iy
        ld (iy+0),0FFh
        ld (iy+1),0
        ld (iy+2),0FFh
        ld (iy+3),0
        ld hl,BF_PG
        call bf_hlc
        ld a,(hl)
        push af
        and 15
        call nz,bfu_add
        pop af
        rrca
        rrca
        rrca
        rrca
        and 15
        call nz,bfu_add
        ld hl,BF_PJ
        call bf_hlc
        ld a,(hl)
        or a
        call nz,bfu_add
        ld a,(iy+0)
        cp 0FFh
        jr z,bfu2
        and 0FEh
        ld (iy+0),a
        ld a,(iy+1)
        or 1
        ld (iy+1),a
        ld a,(iy+2)
        sub VIEW_Y
        ld (iy+2),a
        ld a,(iy+3)
        sub VIEW_Y
        ld (iy+3),a
bfu2:
        inc c
        ld a,c
        cp DBM_N
        jr c,bfu1
        ret
bfu_add:                        ; A = a pose, C = the burst: its box into IY's union (page lines; C kept)
        push bc
        call bf_box
        jr c,bfa9
        ld a,b
        and 0FEh                ; (even: a box at x 255 alone is not 'none')
        cp (iy+0)
        jr nc,bfa1
        ld (iy+0),a
bfa1:
        ld a,c
        cp (iy+1)
        jr c,bfa2
        ld (iy+1),a
bfa2:
        ld a,d
        cp (iy+2)
        jr nc,bfa3
        ld (iy+2),a
bfa3:
        ld a,e
        cp (iy+3)
        jr c,bfa9
        ld (iy+3),a
bfa9:
        pop bc
        ret
bf_draw:                        ; (6) the job's next burst (rf_jr) onto the hidden page: NZ with cmd_p set (LMMM TIMP from
        ld a,(rf_jr)            ; the strip; the caller issues it), Z when none is left
        cp DBM_N
        jr nc,bfd_z
        ld c,a
        inc a
        ld (rf_jr),a
        ld hl,BF_PJ
        call bf_hlc
        ld a,(hl)
        or a
        jr z,bf_draw
        call bf_box
        jr c,bf_draw
        add a,h
        ld (cmd_p),a            ; SX: its x in the strip + the left cut
        ld a,l
        add a,BF_VY&255
        ld (cmd_p+2),a          ; SY: the strip's line + the top cut (page 2)
        ld a,BF_VY>>8
        ld (cmd_p+3),a
        ld a,b
        ld (cmd_p+4),a
        ld a,c
        sub b
        inc a
        ld (cmd_p+8),a
        ld a,d
        ld (cmd_p+6),a
        ld a,e
        sub d
        inc a
        ld (cmd_p+10),a
        ld a,(d_page)
        xor 1
        ld (cmd_p+7),a          ; the hidden page
        or 1
        ret
bfd_z:
        xor a
        ret
bf_flip:                        ; (bf3's rf_flip; rf_go, none in view) C = a page: its bursts' poses the job's
        ld hl,BF_PG
        ld de,BF_PJ
        ld b,DBM_N
bff1:
        ld a,(de)
        dec c
        inc c
        jr z,bff2
        rlca
        rlca
        rlca
        rlca
        xor (hl)
        and 0F0h
        xor (hl)
        jr bff3
bff2:
        xor (hl)
        and 0Fh
        xor (hl)
bff3:
        ld (hl),a
        inc hl
        inc de
        djnz bff1
        ret
bf_hand:                        ; (22, the set-up's last step: msx/b5rob.inc rf_hand) the walk's bursts drawn (BU_P's low
        push ix                 ; nibble, at their slots' x and y) both pages' poses, none the job's; the strip to be
        xor a                   ; loaded again (bf_want)
        ld (BU_LD),a
        ld c,a
bfh1:
        ld hl,BF_PJ
        call bf_hlc
        ld (hl),0
        ld hl,BF_PG
        call bf_hlc
        ld a,(hl)
        and 15
        ld b,a
        rlca
        rlca
        rlca
        rlca
        or b
        ld (hl),a
        jr z,bfh2
        ld a,c
        call bu_slot
        ld l,(ix+3)
        ld h,(ix+4)
        ld de,-RF_CAMX
        add hl,de
        ex de,hl
        call bf_xp
        ld (hl),e
        inc hl
        ld (hl),d
        ld hl,BF_Y
        call bf_hlc
        ld a,(ix+6)
        ld (hl),a
bfh2:
        inc c
        ld a,c
        cp DBM_N
        jr c,bfh1
        pop ix
        ret
        endif
bu_tab:                         ; tools/msxbomb.py's burst table (poses 2-7: x in the strip, width, lines, anchor x, y)
        db BB_X2,BB_W2,BB_H2,BB_AX2,BB_AY2
        db BB_X3,BB_W3,BB_H3,BB_AX3,BB_AY3
        db BB_X4,BB_W4,BB_H4,BB_AX4,BB_AY4
        db BB_X5,BB_W5,BB_H5,BB_AX5,BB_AY5
        db BB_X6,BB_W6,BB_H6,BB_AX6,BB_AY6
        db BB_X7,BB_W7,BB_H7,BB_AX7,BB_AY7


; --- (FIX35b) map 7's homing missile $26 (msx/ed25.asm's M26 slots; FAR22's m26_one through fx_far): IX -> a flying one,
; just moved. The arcade's task_19 after obj_26's move (V REA: obj_step2 $5B2A, obj_step3 $4A40, obj_step4, obj_step5;
; MAME: FIX35b's m7shoot.lua, tools/ed25sim.py check_ends). Its boxes by its frame - 1 (direction + 1, + 16 on the
; other flame), from hit_boxes $D334[$25] = touch_boxes $CCD0[$25] = $D20E: by direction & 7 (m27_bt). In turn, each
; ending it (energy 1) and paying 200 points (an obj_damage at energy 0 pays again: the three can add up):
; 1. his shots while its y >= the camera's (any weapon; weapon 2 once through slot "7", as msx/ed25.asm e5_hshot);
; 2. his punch, not while he aims up: punching (r_f236 bit 1, his states 0-1) sound $0B; else within his fist his
;    attack punches (en_close: $FFB3C6 bit 2);
; 3. its touch: not during the gun's draw, nor his states 4 and 6 (eh_touch's rule): his loss 10 (touch_loss $599C),
;    his flash, no knock-back (MAME: his x held).
; C: it ends (m26_end's explosion); NC: it flies on. IX kept.
M27_X:     equ 2
M27_Y:     equ 5
M27_D:     equ 11
m26_hit:
        push ix
        call m26h0
        pop ix
        ld a,(ix+0)             ; (bit 7: ended this tick)
        rla
        ret nc
        res 7,(ix+0)
        ret
m26h0:
        ld l,(ix+M27_Y)         ; 1. his shots (obj_step3: its y >= the camera's y)
        ld h,(ix+M27_Y+1)
        ld de,(cam_y)
        or a
        sbc hl,de
        jr c,m26h3
        ld b,0
m26h1:
        call m26_bxb
        jr z,m26h3
        push bc
        ld a,(cur_slot)
        push af
        ld a,7
        ld (cur_slot),a
        push ix
        call shot_hit
        pop ix
        pop bc
        ld a,b
        ld (cur_slot),a
        pop bc
        jr z,m26h2
        call m26_pay
        jr m26h3
m26h2:
        inc b
        bit 1,b
        jr z,m26h1
m26h3:
        ld a,(r_aim)            ; 2. his punch (obj_step4; aiming up: no fist)
        or a
        jr z,m26h5
        call fist_box
        call m26_any
        jr z,m26h5
        ld a,(r_f236)
        bit 1,a
        jr z,m26h4
        ld a,(r_state)
        cp 2
        jr nc,m26h4
        ld a,00Bh
        call sfx
        call m26_pay
        jr m26h5
m26h4:
        ld a,1                  ; (not punching: within his fist, his attack punches)
        ld (en_close),a
m26h5:
        ld a,(r_seq)            ; 3. its touch (obj_step5)
        and 3
        ret nz
        ld a,(r_state)
        cp 4
        ret z
        cp 6
        ret z
        call robo_body
        call m26_any
        ret z
        ld a,10*DAMAGE_X
        call robo_loss
m26_pay:                        ; it ends (bit 7 of +0 until m26_hit returns): 200 points
        set 7,(ix+0)
        ld de,00200h
        jp score_de
m26_any:                        ; bx_a: NZ when one of its boxes overlaps it
        ld b,0
m26a1:
        call m26_bxb
        ret z
        push bc
        call box_hit
        pop bc
        ret nz
        inc b
        bit 1,b
        jr z,m26a1
        xor a
        ret
m26_bxb:                        ; B = 0, 1: bx_b = its box B (NZ), none: Z (BC kept)
        ld a,(ix+M27_D)
        and 7
        ld e,a
        ld d,0
        ld hl,m27_bt
        add hl,de
        ld e,(hl)
        ld hl,m27_bl
        add hl,de
        ld a,b
        cp (hl)
        jr c,m26b1
        xor a
        ret
m26b1:
        inc hl
        add a,a
        add a,a
        ld e,a
        add hl,de
        ld a,(hl)
        inc hl
        push hl
        ld l,(ix+M27_X)
        ld h,(ix+M27_X+1)
        call m26_add
        ld (bx_b),hl
        pop hl
        ld a,(hl)
        inc hl
        push hl
        ld l,(ix+M27_Y)
        ld h,(ix+M27_Y+1)
        call m26_add
        ld (bx_b+2),hl
        pop hl
        ld a,(hl)
        ld (bx_b+4),a
        inc hl
        ld a,(hl)
        ld (bx_b+5),a
        or a                    ; (NZ: every box has a half height)
        ret
m26_add:                        ; HL += A (signed)
        ld e,a
        rla
        sbc a,a
        ld d,a
        add hl,de
        ret
m27_bt:                         ; by direction & 7: its list in m27_bl ($D20E's: $D28E, $D298, $D2AA, $D2B4)
        db 0,0,5,14,14,14,19,0
m27_bl:                         ; count, then dx, dy, half w, half h
        db 1, 0,0,8,2
        db 2, 2,2,2,2, -2,-2,2,2
        db 1, 0,0,2,8
        db 2, 2,-2,2,2, -2,2,2,2
m26_end:                        ; IX -> a missile: its end (obj_damage_d7 with 240, or killed above): one explosion ($0E,
        ld (ix+0),0             ; sound $25: msx/weapons.asm x_ex_spawn, none while both sprite slots are taken), the
        ld l,(ix+M27_Y)         ; arcade's at (x, y + 24): here y + 16 (the 2/3 explosion's middle is 16 above its
        ld h,(ix+M27_Y+1)       ; place, the arcade's 24: x_ex_spawn's crate). IX spent
        ld de,16
        add hl,de
        ex de,hl
        ld l,(ix+M27_X)
        ld h,(ix+M27_X+1)
        jp ex_spawn

        if $ > 0B800h
        error "msx/far27.asm: code at B800h on (the MSX Pico+ rule)"
        endif

        if V9K
; --- (oc4, 2026-12-23) map 6's and (ot4) map 7's nine places for the bombs (the arcade's most at once there: MAME n8f 1210), its dome robots being up to ten: the same
; ways as above by a longer list. Map 5's four are the first of them; the others lie in the robots' blocks, which map 6 does not use (msx/ram.inc)
dbm_newm: ld a,(st_map)         ; dbm_new
        cp 6                    ; (ot4: maps 6 and 7)
        jp c,dbm_new
        push ix
        jr nz,dbm_m0            ; (ot4) map 7's robots drop theirs however full the table is: only proj_spawn ($6FB2) asks for one of its 20
        call dbm_ct6            ; places. In the arcade's runs of rounds 8 and 9 42 bombs come with 20 to 22 others there, no shell with more
        jp nc,dbm_n5            ; than 19. (oc4: on map 6 none with the 20 taken; left as it is)
dbm_m0: ld hl,dbm_sl6
        ld b,DBM_N6
dbm_m1: ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld a,(de)
        cp DBM_T
        jr z,dbm_m2
        cp DBM_Z
        jp nz,dbm_n2
dbm_m2: djnz dbm_m1
        jp dbm_n5
dbm_clrm: ld a,(st_map)         ; dbm_clr
        cp 6
        jp c,dbm_clr
        ld hl,dbm_sl6
        ld b,DBM_N6
        jp dbm_c1
; dbm_upd's: in the rules' page (msx/v9k/v9rul8.inc), called there by msx/v9k/v9gate5.asm's place in eb_update (dbm_upd itself never runs on map 6)
dbm_upd6: ld a,(J7_NB)          ; (a new shot's first tick: no step of theirs)
        or a
        ret nz
        ld hl,dbm_sl6
        ld b,DBM_N6
dbm_v1: ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld a,(de)
        cp DBM_T
        jr z,dbm_v3
        cp DBM_Z                ; (freed in the last tick: free from now)
        jr nz,dbm_v2
        xor a
        ld (de),a
dbm_v2: djnz dbm_v1
        ret
dbm_v3: push hl
        push bc
        push de
        pop ix
        call x_dbm_tick-RS8_27  ; (in the page too)
        pop bc
        pop hl
        djnz dbm_v1
        ret
; The arcade has one table of 20 for every enemy's shot, these bombs among them, and makes none when it is full ($6FB2, robot_bomb); its objects make
; them before task_17 moves them and frees their places. Here the shots' 20 places and the bombs' 9 are apart, and the shots move first: J8_NS is how
; many of the 20 the shots had before they moved, and those made since (msx/v9k/v9gate5.asm J7_QS, J5_FM); a grenade is an object, not one of them
dbm_cn6: ld hl,eb_tab            ; J8_NS (A, BC, DE, HL spent)
        ld de,EB_LEN
        ld bc,EB_N*256
dbm_k1: ld a,(hl)
        dec a
        cp GR_FLY-1
        jr nc,dbm_k2
        inc c
dbm_k2: add hl,de
        djnz dbm_k1
        ld a,c
        ld (J8_NS),a
        ret
dbm_ct6: ld a,(J8_NS)           ; A = how many of the 20 are taken, CY when one is free (BC, DE, HL spent)
        ld c,a
        ld de,DBM_S0
        call dbm_k3
        ld de,DBM_S1
        call dbm_k3
        ld de,DBM_S2
        call dbm_k3
        ld de,DBM_S3
        call dbm_k3
        ld hl,DBM_S4
        ld de,DBM_LEN
        ld b,DBM_N6-4
dbm_k4: ld a,(hl)
        or a
        jr z,dbm_k5
        inc c
dbm_k5: add hl,de
        djnz dbm_k4
        ld a,c
        cp 20
        ret
dbm_k3: ld a,(de)               ; (DBM_T, or DBM_Z: freed in this tick, after the arcade's objects)
        or a
        ret z
        inc c
        ret
dbm_sl6: dw DBM_S0,DBM_S1,DBM_S2,DBM_S3,DBM_S4,DBM_S5,DBM_S6,DBM_S7,DBM_S8
dbm_e6:
        if dbm_e6-dbm_sl6-2*DBM_N6
        error "msx/far27.asm: dbm_sl6 lists DBM_N6 slots"
        endif
        endif
