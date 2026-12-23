; msx/far23.asm: the twenty-third far bank (FAR23_BANK: tools/mkrom.py's twenty-third --far; F10b, 2026-11-22), mapped
; at A000h while its code runs: map 5's fixed fighters, the wall turret $1F and the floor spike $17 (the brief's FAR23).
; - Their pictures are cells of the map (tools/levelprops.py fighter_cells): one solid of kind 5 holds them all; each
;   cell names its fighter (k2 40h + i) and its place j in the fighter's column, and takes, in the map's words, the
;   fighter's state in FF_MP (msx/ramx.asm sd_hook: s <= j the map's own tile, else its run's s - j - 1), and on the
;   pages the state in FF_SH (msx/solids.asm sdf_tile). A state wanted that differs from FF_SH takes FF_MP at once
;   and the solids' job copies the cells that change (in one picture: the burst of the animated scenery's, kind 5),
;   or, when the fighter's column lies off every page, FF_SH too (the scroll draws it from the map's words).
; - Their logic runs from msx/solids.asm x_sd_tick (after the enemies, as task_18's solids), reached through
;   msx/isr.asm fx_far; nothing here maps A000h nor plays from the sound's bank itself: the MSX Pico+ rule
;   (B800h-BFFFh) holds for code anywhere in this bank. It lies after the blobs (tools/mkrom.py).
; - pj_fire: a projectile at a speed of its own (proj_spawn $6FB2: the muzzle record's speed through proj_speed_by_dip
;   $768A, but for type 7): msx/bullets.asm eb_fire gives every type EB_SPD (22's); this rescales the record it makes.
        include "main_labels.inc"
        org FAR_AT
j_ff_init23: jp x_ff_init       ; (msx/sdinit_far.asm x_sd_init's end) the map's fighters
j_ff_tick23: jp x_ff_tick       ; (msx/solids.asm x_sd_tick) their tick and their pictures' requests
j_pj_fire23: jp x_pj_fire       ; A = the direction, C = the type, HL = x, DE = y, B = the speed (before the Difficulty)
j_ff_hook23: jp x_ff_hook       ; (F10b2: msx/scroll.asm sdh_ff, through fx_far) C = 40h + a fighter, DE -> its cell's words
j_ff_job23: jp x_ff_job         ; (F10b4: msx/solids.asm sdf_go, through fx_far) the fighters' solid's job
j_sh01_23: jp x_sh01           ; (F10c: msx/obj01.asm o1_shoot) type $01's shot
j_sh02_23: jp x_sh02           ; (F10c: msx/enemies.asm gm_shoot) the gunman's shot
j_m5q23:   jp x_m5q            ; (F10c2: msx/far10.asm x_q_turn10, M5_CAP 2) a trooper into the street slot
        if RBV
j_rb_new23: jp x_rb_new        ; (F10f2: msx/far6.asm x_ty_queue, queue 4) a dome robot's record into a free block
        if V9K
j_rb_tick23: jp x_rb_tkm       ; (oc4: not on map 6)
        else
j_rb_tick23: jp x_rb_tick      ; (msx/drumvdp.asm bk_tick_d, map 5) the robots' ticks in their blocks
        endif
j_o1c23:   jp x_o1c            ; (msx/far6.asm tr_1c's o1c_tick) a robot's tick, in the working block
j_rb_step23: jp x_rb_step     ; (F10f4: msx/liftvdp.asm lv_step, ed_job RB_JOB) the robots' job's next command
j_rb_load23: jp x_rb_load     ; (F10f4: msx/pvload_far.asm x_w2pv19, every map's start) map 5: their pictures
j_rf_hand23: jp x_rf_hand     ; (F10f4c: msx/b5rob.inc rf_hand, the fight's set-up's last step) the slab job stopped
j_rf_load23: jp x_rf_load     ; (F10f4c: msx/b5rob.inc rf_load, a job's start) the robots' pictures into their homes
j_rf_dfix23: jp x_rf_dfix     ; (RD5c: msx/boss5.asm b5_dfix, the job's step 3) item D's boxes in every union repaired
        if M6_ON
j_rb_init23: jp rb_init       ; (M6b3b: msx/far28.asm x_ff_init, through fx_far) map 5's dome robots' blocks free
j_rb_lend23: jp rb_lend       ; (M6b2c: msx/cagevdp.asm x_cg_tick) map 6: the list lends the channel to a cage's job
j_rb_rl23:  jp x_rb_rl6        ; (M6c4: msx/boss6.asm b6_susp, through fx_far) map 6: RB5's slabs at page 3's line 864 on
j_dl_cgm23: jp dl_cgm		; (F12c24: msx/cagevdp.asm cg_job) maps 6-7: NZ when a cage job's union meets the list's items left
        endif
        endif

        if M6_ON                ; (M6b3b) the fighters live in FAR28 (msx/far28.asm): FAR23's entries idle
x_ff_init:
x_ff_tick:
x_ff_hook:
x_ff_job:
        ret
ff_sxa:                         ; HL += A, signed (DE kept): msx/fighters.inc's, for FAR23's other code
        push de
        ld e,a
        rla
        sbc a,a
        ld d,a
        add hl,de
        pop de
        ret
        else
        include "fighters.inc"  ; (M6b3b: moved out, unchanged)
        endif

        include "pjfire.inc"    ; (M6b3b: moved out, unchanged)
x_sh01:                         ; type $01: its frame's muzzle (5 kneeling, 6-8 aiming; none in the others)
        ld a,(en_frame)
        sub 5
        cp 4
        ret nc
        ld e,a
        add a,a
        add a,e
        ld e,a
        ld d,0
        ld a,(en_f1e)
        ld hl,s1_m6
        cp 6
        jr z,xs1f
        ld hl,s1_m2
        cp 2
        jr z,xs1a
        ld hl,s1_m1
xs1a:
        add hl,de
        jp en_muzzle            ; (type +$1E at 22: msx/enemies.asm)
xs1f:
        add hl,de
        ld b,32
        jr sh_flame
x_sh02:                         ; the gunman ($02): frame 1 or 2's muzzle ($6BB6's +$1E 1 for odd +$1E, 2 for even)
        ld a,(en_frame)
        dec a
        and 1
        ld e,a
        add a,a
        add a,e
        ld e,a
        ld d,0
        ld a,(en_f1e)
        ld hl,s2_m6
        cp 6
        jr z,xs2f
        ld hl,s2_m1
        dec a
        and 1
        jr z,xs2a
        ld hl,s2_m2
xs2a:
        add hl,de
        jp en_muzzle
xs2f:
        add hl,de
        ld b,22
sh_flame:                       ; HL -> dx, dy, the direction (en_muzzle's: dx and the direction mirrored when it faces
        ld d,b                  ; left), B = the speed: a flame (type 6) from there, at that speed (x_pj_fire)
        ld c,(hl)
        inc hl
        ld b,(hl)
        inc hl
        ld e,(hl)
        ld a,(en_face)
        or a
        jr z,shf1
        ld a,c
        neg
        ld c,a
        ld a,8
        sub e
        and 0Fh
        ld e,a
shf1:
        push de
        ld hl,(en_x)
        ld a,c
        call ff_sxa
        push hl
        ld hl,(en_y)
        ld a,b
        call ff_sxa
        ex de,hl
        pop hl
        pop bc
        ld a,c
        ld c,6
        jp x_pj_fire
        include "flames.inc"    ; (M6b3b: fa_zero, fa_at, fa_tick, moved out unchanged: msx/far28.asm takes them too)
s1_m1:                          ; $6BB6 for type $01 (dx, dy, the direction): +$1E 1 frames 5-8, speed 22
        db 19,256-20,0, 27,256-48,0, 15,256-25,2, 1,256-10,4
s1_m2:                          ; +$1E 2
        db 22,256-20,0, 30,256-48,0, 18,256-22,2, 1,256-13,4
s1_m6:                          ; +$1E 6 ($6EB6's frames 5-8; speed 32)
        db 19,256-20,0, 56,256-48,0, 24,256-18,2, 1,14,4
s2_m1:                          ; type $02: +$1E 1 frames 1, 2 (speed 22)
        db 15,7,2, 1,22,4
s2_m2:                          ; +$1E 2
        db 18,10,2, 0,19,4
s2_m6:                          ; +$1E 6 ($6ED6; speed 22)
        db 32,24,2, 0,30,4

; --- (F10c2) M5_CAP 2, the cap's option (b): two jet-pack troopers $08 at once in sprites (docs/dossiers/F10_map5.md
; 7.1). Map 5's troopers wait in the up-high queue (msx/far6.asm tr_08: queue 1) for the up-high slot, one at a time
; (option (a)). With (b), when the street slot is free and nothing of the street's waits (its queue, the sniper's
; call, a parked actor, the records beyond its queue: msx/far10.asm x_q_turn10 has taken those first), and the
; up-high slot is busy, the next waiting trooper comes in the street slot instead. Its camera word goes with it, so
; it comes where a waiting street enemy comes (msx/enemies.asm spt_rec: its place moved by the camera's move since its
; record came into view; map 5 drops none: msx/ram2.asm q_exp). A street enemy coming meanwhile waits in the street's
; queue for the trooper to leave. The sprite budget (msx/bud_far.asm) treats it as the street slot's enemy: behind
; the up-high slot's, its pairs cut where the characters pass 8 on a line.
x_m5q:                          ; carry: A = the record taken out of the up-high queue, DE = its camera word; NC: none
        ld a,(sp_q+SPQ_LEN)     ; (the up-high queue empty)
        or a
        ret z
        ld a,(sl_blk+SL_LEN)    ; (the up-high slot free: its own turn takes it)
        or a
        ret z
        ld hl,sp_q+SPQ_LEN
        dec (hl)
        inc hl
        ld a,(hl)               ; its head: the oldest entry
        ld c,a
        inc a
        and SP_WAIT-1
        ld (hl),a
        inc hl
        ld e,c
        ld d,0
        add hl,de
        ld b,(hl)               ; B = its record
        ld a,c
        ld c,1
        call spc_of             ; HL -> its camera word (DE spoilt)
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld a,b
        scf
        ret

        if RBV
; --- (F10f2) map 5's dome robots ($1C, obj_1c $12400; build/archive/m2/f10/f10f.md 1 and 4.1; tools/robot1c.py is
; the model): map 3's slabs' pattern (msx/far17.asm x_sb_new, x_sb_tick). The spawner's record (msx/far6.asm
; x_ty_queue, queue 4) goes into a free block of RB_BLK (en_type to en_land; its en_on in RB_ON, so that the field
; slots' loop never sees one). Each tick (msx/drumvdp.asm bk_tick_d, map 5, after en_update) each live block runs
; through the fixed code's en_step in the working block (saved in RB_SAV and put back), with cur_slot 7: the fixed
; fighters' bit in sh_hit (build/archive/m2/f10/f10f2.md: the ninth bit). Its tick, x_o1c (through msx/far6.asm
; tr_1c's o1c_tick), plays obj_1c's states on the block's fields:
;   en_act the state (+$38: 0 init, 2 open, 3 walk, 4 dead, 5 flame, 6 close), en_ph +$1C, en_anim +$1D, en_f1e the
;   flame's pose (+$1F), en_fire +$21, en_svx the random's seed (+$3C), en_ticks the walk's count (+$3E, 16-127),
;   en_burst the bombs left (+$40), en_frame the pose + 1 (+$12), en_face bit 0 the facing (+$19 bit 0, 1 left),
;   en_nshot the wall (+$2D: msx/far6.asm tm_wall, TF_WALL), en_vx the speed (+$A, +-2.0).
; RoboCop's x (rx) and the camera (cam_x + 256, the arcade's) are read as the arcade reads them; the even logic frame
; ($FF800A bit 0) is RB_TK's bit 0, a count of map 5's ticks (its phase is the port's own). The bombs: BM1 (msx/far27.asm); no
; pictures (F10f3): the robots are not drawn.
; RAM (map 5 has no lifts: the lifts' slots LF_RAM + 0-97 are free, as map 3's slabs use them; maps 6-7 keep up to 8
; robots alive: their RAM is still to be found): RB_N blocks; the save in map 5's row table's unused tail.
RB_N:      equ 2                ; the blocks (walk1: two alive at once on map 5)
        if M6_ON
RB_BLK:    equ RBM_AT           ; (M6b2b) RB_N x (SL_LEN - 1): out of map 6's lifts (msx/equ.inc RBM_AT)
        else
RB_BLK:    equ LF_RAM           ; RB_N x (SL_LEN - 1): en_type to en_land
        endif
RB_ON:     equ RB_BLK+RB_N*(SL_LEN-1)  ; RB_N: each block's en_on (0: free)
RB_TK:     equ RB_ON+RB_N       ; the ticks on map 5 (bit 0: the arcade's $FF800A's)
        if V9K
RB_SAV:    equ J7_SAV           ; J7_SAV (om4): out of m3_tkf to m3_pp (C8E2h-C8E6h), which the crates' tick reads on this map too
        if M6_ON
RB_SV0:    equ 0C8C0h           ; (its old place, for the checks of msx/rbjob.inc)
        else
RB_SV0:    equ MAPRAM+32
        endif
        else
        if M6_ON
RB_SAV:    equ 0C8C0h           ; SL_LEN: the working block while the blocks run (M6b3: out of map 6's row table, in
        if SL_LEN > 64          ;   maps 2-7's free C760h-C8FFh after the fighters' stream: msx/ram.inc FF_ST)
        error "msx/far23.asm: RB_SAV past C8FFh"
        endif
        else
RB_SAV:    equ MAPRAM+32        ; SL_LEN: the working block while the blocks run
        endif
RB_SV0:    equ RB_SAV
        endif
RB_M:      equ 0774Bh           ; robot_random's modulus
        if (RB_TK+1 > LVD) & (1-M6_ON)
        error "msx/far23.asm: the robots' RAM reaches LVD"
        endif

        if M6_ON
rb_init:                        ; (x_ff_init, a map's start) maps 5-6: every block free, the count 0
        ld a,(st_map)
        cp 5
        jr z,rbi0
        cp 6
        if M7_ON                ; (F12a) maps 6 and 7, the vertical maps (st_map >= 6)
        ret c
        else
        ret nz
        endif
        ld hl,RG6               ; (M6b2b) map 6: no region, no item's box, no record waiting
        ld b,RB_PQ+1-RG6
        xor a
rbi6:
        ld (hl),a
        inc hl
        djnz rbi6
rbi0:
        else
rb_init:                        ; (x_ff_init, a map's start) map 5: every block free, the count 0
        ld a,(st_map)
        cp 5
        ret nz
        endif
        ld hl,RB_ON
        ld b,RB_N+1
        xor a
rbi1:
        ld (hl),a
        inc hl
        djnz rbi1
        jp rj_init              ; (F10f4) none drawn

rb_on:                          ; A = a block: HL -> its en_on (DE spent)
        ld e,a
        ld d,0
        ld hl,RB_ON
        add hl,de
        ret

rb_blk:                         ; A = a block: HL -> its en_type (A, DE spent)
        ld hl,RB_BLK
        ld de,SL_LEN-1
        or a
        ret z
rbb1:
        add hl,de
        dec a
        jr nz,rbb1
        ret

; --- a robot's record (the spawner: sp_idx its index + 1, IX -> its record, the working block free): spawned into a
; free block (none free: passed over), in state 0 (robot_init at its first tick)
        if M6_ON
x_rb_new:
        ld a,(st_map)           ; (M6b2b) map 6: RB_CAP live at a time (M6b2d; m6b2.md 1); the others wait their turn
        cp 6
        if M7_ON                ; (F12a) maps 6 and 7, the vertical maps (st_map >= 6)
        jr c,rbn0
        else
        jr nz,rbn0
        endif
        call rb_room            ; (M6b2d) RB_CAP live at once (rom.inc, tools/mkrom.py RB_CAP)
        jr c,rbn0
        ld hl,RB_PQ             ; (full: the oldest dropped, sq_push's way)
        ld a,(hl)
        cp RB_PQN
        jr c,rbpq1
        push hl
        ld hl,RB_PQ+2
        ld de,RB_PQ+1
        ld bc,RB_PQN-1
        ldir
        pop hl
        dec (hl)
        ld a,(hl)
rbpq1:
        inc (hl)
        inc hl
        ld e,a
        ld d,0
        add hl,de
        ld a,(sp_idx)
        dec a
        ld (hl),a
        ret
rbn0:
        ld a,(sp_idx)
        dec a
rb_spawn:                       ; A = a record, IX -> it (8000h), the working block free: into a free block (none: passed over)
        push ix
        push iy
        push af
        ld b,0
rbn1:
        ld a,b
        call rb_on
        ld a,(hl)
        or a
        jr z,rbn2
        inc b
        ld a,b
        cp RB_N
        jr c,rbn1
        pop af
        jr rbn_out
rbn2:
        pop af
        push bc
        ld hl,en_spawn
        call fx_keep
        xor a
        ld (en_act),a
        pop bc
        push bc
        ld a,b
        call rb_blk
        ex de,hl
        ld hl,en_type
        ld bc,SL_LEN-1
        ldir
        pop bc
        ld a,b
        call rb_on
        ld a,(en_on)
        ld (hl),a
        xor a                   ; (the working block free again)
        ld (en_on),a
        if V9K == 0
        call rj_hold            ; (F10f4) the drawing job's scratch held
        endif
rbn_out:
        pop iy
        pop ix
        ret

        if RB_CAP > RB_N
        error "msx/far23.asm: RB_CAP over RB_N (map 6's cap needs its blocks)"
        endif
rb_room:                        ; (M6b2d) C when fewer than RB_CAP blocks are live (A, BC, HL spent)
        ld hl,RB_ON
        ld bc,RB_N*256
rbr1:
        ld a,(hl)
        or a
        jr z,rbr2
        inc c
rbr2:
        inc hl
        djnz rbr1
        ld a,c
        cp RB_CAP
        ret

rb_pend:                        ; (M6b2b, x_rb_tick) map 6, none live: the oldest record waiting spawned (the working block
        ld a,(st_map)           ; kept in RB_SAV, 8000h's bank put back)
        cp 6
        if M7_ON                ; (F12a) maps 6 and 7, the vertical maps (st_map >= 6)
        ret c
        else
        ret nz
        endif
        call rb_room            ; (M6b2d) fewer than RB_CAP live
        ret nc
        ld a,(RB_PQ)
        or a
        ret z
        dec a
        ld (RB_PQ),a
        push ix
        push iy
        ld a,(sh_8)
        push af
        ld a,(RB_PQ+1)
        push af
        ld hl,RB_PQ+2
        ld de,RB_PQ+1
        ld bc,RB_PQN-1
        ldir
        ld hl,en_on
        ld de,RB_SAV
        ld bc,SL_LEN
        ldir
        xor a
        ld (en_on),a
        pop af
        push af
        call sp_rec
        pop af
        call rb_spawn
        ld hl,RB_SAV
        ld de,en_on
        ld bc,SL_LEN
        ldir
        pop af
        call map8
        pop iy
        pop ix
        ret

        else
x_rb_new:
        push ix
        push iy
        ld b,0
rbn1:
        ld a,b
        call rb_on
        ld a,(hl)
        or a
        jr z,rbn2
        inc b
        ld a,b
        cp RB_N
        jr c,rbn1
        jr rbn_out
rbn2:
        push bc
        ld a,(sp_idx)
        dec a
        ld hl,en_spawn
        call fx_keep
        xor a
        ld (en_act),a
        pop bc
        push bc
        ld a,b
        call rb_blk
        ex de,hl
        ld hl,en_type
        ld bc,SL_LEN-1
        ldir
        pop bc
        ld a,b
        call rb_on
        ld a,(en_on)
        ld (hl),a
        xor a                   ; (the working block free again)
        ld (en_on),a
        if V9K == 0
        call rj_hold            ; (F10f4) the drawing job's scratch held
        endif
rbn_out:
        pop iy
        pop ix
        ret

        endif
; --- each tick (bk_tick_d, map 5): each live block's step in the working block (x_sb_tick's way)
x_rb_tick:
        if RBV & (V9K == 0)     ; (om2: the V9990 edition has no list of the V9958's: page 0 draws them from their blocks)
        call rb_drain           ; (RD2) the last tick's list drained (msx/isr.asm): RB_SAV, its home, is the blocks' now
        endif
        if M6_ON
        ld hl,RB_TK
        inc (hl)
        call rb_pend            ; (M6b2b) map 6: the next record waiting, once none is live
        ld hl,RB_ON
        ld b,RB_N
        else
        ld hl,RB_TK
        inc (hl)
        ld hl,RB_ON
        ld b,RB_N
        endif
        xor a
rbt0:
        or (hl)
        inc hl
        djnz rbt0
        or a
        if V9K
        ret z
        else
        jp z,rj_want            ; (F10f4: none live: their pictures still taken off)
        endif
        push ix
        push iy
        ld hl,en_on
        ld de,RB_SAV
        ld bc,SL_LEN
        ldir
        ld a,(cur_slot)
        push af
        xor a
rbt1:
        push af
        call rb_on
        ld a,(hl)
        or a
        jr z,rbt3
        ld (en_on),a
        pop af
        push af
        call rb_blk
        ld de,en_type
        ld bc,SL_LEN-1
        ldir
        if V9K                  ; (om4) map 5: weapons 2 and 3 go once through each robot, not once through both and the turrets with them: the
        pop de                  ; arcade's mark is each object's own. Numbers 0 and 2, which nobody else has on that map
        push de
        ld a,(st_map)
        cp 5
        jr nz,rbt1m
        ld a,d
        add a,a
        ld (J7_MK),a
rbt1m:
        endif
        ld a,7                  ; (sh_hit's bit 7, the fixed fighters': f10f2.md)
        ld (cur_slot),a
        ld a,(en_flash)         ; a hit's flash ticks
        or a
        jr z,rbt2
        dec a
        ld (en_flash),a
rbt2:
        xor a
        ld (en_close),a
        call en_wait            ; (while he draws his gun: none runs, as task_19)
        jr nz,rbt2a
        xor a
        ld (en_hid),a
        ld hl,en_step
        call fx_keep
rbt2a:
        ld a,(en_close)         ; (his punch's reach. om4: into close_any itself: this runs after en_update, which has made it up, and
        ld hl,close_any         ; his next tick's attack reads it. Through gr_close it came a tick late: MAME n7n 1383, a shot from his
        or (hl)                 ; crouch 18 px from an opening robot was a punch here)
        ld (hl),a
        pop af
        push af
        call rb_blk
        ex de,hl
        ld hl,en_type
        ld bc,SL_LEN-1
        ldir
        pop af
        push af
        call rb_on
        ld a,(en_on)
        ld (hl),a
rbt3:
        pop af
        inc a
        cp RB_N
        jr c,rbt1
        pop af
        ld (cur_slot),a
        ld hl,RB_SAV
        ld de,en_on
        ld bc,SL_LEN
        ldir
        pop iy
        pop ix
        if V9K
        ret
        else
        jp rj_want              ; (F10f4) their pictures (msx/rbjob.inc)
        endif

; --- obj_1c $12400, a tick (o1c_tick: en_step's type tick; the robot in the working block): dying (+$16) state 4,
; nothing (hidden while td_08's explosion shows); else robot_states $12446 by +$38, then robot_random
x_o1c:
        ld a,(en_dead)
        or a
        jr z,o1c0
        ld a,4
        ld (en_act),a
        ld a,1
        ld (en_hid),a
        ret
o1c0:
        ld a,(en_act)
        cp 3
        jr z,o1c_walk
        cp 2
        jp z,o1c_open
        cp 5
        jp z,o1c_flame
        cp 6
        jp z,o1c_close
        or a
        ret nz
; 0 robot_init $12462: facing RoboCop's side (left when his x is below its x), +$3E 96, +$3C $205, state 3
        ld hl,(rx)
        ld de,(en_x)
        or a
        sbc hl,de
        ld a,0
        rla
        ld (en_face),a
        ld a,96
        ld (en_ticks),a
        ld hl,00205h
        ld (en_svx),hl
        ld a,3
        ld (en_act),a
        ld a,2                  ; (the pose 1, its record's: MAME n7n, n7s, n7q)
        ld (en_frame),a
        ld hl,0
        ld (en_vx),hl
        jp o1c_fin
; 3 robot_walk $12708: turned at a wall (+$2D) or where no ground lies 16 px ahead (y + 1); +-2.0; +$3E - 2: at 0
; (or below 2 before) it opens; else on an even logic frame the pose toggles 0/1 ($127CE) and robot_face_in ($124A4)
; faces it into the view
o1c_walk:
        ld a,(en_nshot)
        or a
        jr nz,o1cw_t
        ld hl,(en_x)
        ld de,16
        ld a,(en_face)
        rra
        jr nc,o1cw1
        ld de,-16
o1cw1:
        add hl,de
        ld a,h                  ; (F10f3: the arcade's ground block map has a 7th block past the picture, x 1792-2047,
        cp 7                    ; block 01 as at x 256-511: the street, which the picture's 96 columns (to x 1791) lack;
        jr nz,o1cw1a            ; the same cells, x - 1536 = H 1: the robots walked on to x 1909 in walk1. Past 2047: none)
        ld h,1
o1cw1a:
        ld de,(en_y)
        inc de
        call gnd_probe
        or a
        jr nz,o1cw2
o1cw_t:
        xor a
        ld (en_nshot),a
        ld a,(en_face)
        xor 1
        ld (en_face),a
o1cw2:
        ld hl,00200h
        ld a,(en_face)
        rra
        jr nc,o1cw3
        ld hl,-00200h
o1cw3:
        ld (en_vx),hl
        ld a,(en_ticks)
        ld b,a
        sub 2
        ld (en_ticks),a
        jr z,o1cw_o
        ld a,b
        cp 2
        jr c,o1cw_o
        ld a,(RB_TK)
        rra
        jr c,o1c_fin            ; (an odd logic frame)
        ld a,(en_frame)         ; the pose 0/1
        xor 3
        ld (en_frame),a
        ld hl,(cam_x)           ; left past the camera + 240, right before the camera + 16 (the camera: cam_x + 256)
        ld de,256+240
        add hl,de
        ld de,(en_x)
        or a
        sbc hl,de
        jr nc,o1cw4
        ld a,1
        ld (en_face),a
        jr o1c_fin
o1cw4:
        ld hl,(cam_x)
        ld de,256+16
        add hl,de
        ex de,hl
        ld hl,(en_x)
        or a
        sbc hl,de
        jr nc,o1c_fin
        xor a
        ld (en_face),a
        jr o1c_fin
o1cw_o:
        ld a,2                  ; state 2: +$40 1, +$1C 0, +$1D 3, vx 0
        ld (en_act),a
        ld a,1
        ld (en_burst),a
        ld a,3
        ld (en_anim),a
        xor a
        ld (en_ph),a
        ld h,a
        ld l,a
        ld (en_vx),hl
; robot_random $124D6, every tick but in state 4: +$3C = $774B mod ((+$3C x $403) mod $774B)
o1c_fin:
        ld hl,(en_svx)
        ld b,h
        ld c,l
        ld a,10
o1cr1:
        add hl,hl
        call o1c_red
        dec a
        jr nz,o1cr1
        ld a,3
o1cr2:
        add hl,bc
        call o1c_red
        dec a
        jr nz,o1cr2
        ld a,h
        or l
        ret z                   ; (0: the seed kept; the 68000 would take its divide-by-zero trap: not modelled)
        ex de,hl
        ld hl,0
        ld bc,RB_M
        ld a,16
o1cr3:
        sla c
        rl b
        adc hl,hl
        or a
        sbc hl,de
        jr nc,o1cr4
        add hl,de
o1cr4:
        dec a
        jr nz,o1cr3
        ld (en_svx),hl
        ret
o1c_red:                        ; HL below 2 x RB_M: HL mod RB_M (DE spent)
        ld de,RB_M
        or a
        sbc hl,de
        ret nc
        add hl,de
        ret
; 2 robot_open $1251E: a step every 3 ticks through robot_open_poses; past the eighth, state 5 (robot_bomb and sound
; $14: msx/far27.asm dbm_new, BM1), the pose kept
o1c_open:
        ld hl,en_anim
        dec (hl)
        jr nz,o1co1
        ld (hl),3
        ld hl,en_ph
        inc (hl)
        ld a,(hl)
        cp 8
        jr c,o1co1
        ld (hl),7
        ld a,5                  ; +$1D 2, +$1C 7, +$1F 0, +$21 0
        ld (en_act),a
        ld a,2
        ld (en_anim),a
        xor a
        ld (en_f1e),a
        ld (en_fire),a
        ld a,FAR27_BANK         ; (BM1) robot_bomb and sound $14 (msx/far27.asm dbm_new)
        ld hl,dbm_new27
        call fx_far
        jp o1c_fin
o1co1:
        ld a,(en_ph)
        call o1c_pose
        jp o1c_fin
; 5 robot_flame $12618: +$21 up every 2 ticks; the flame's pose 9 + +$21 while below 4, then state 6
o1c_flame:
        ld hl,en_anim
        dec (hl)
        jr nz,o1cf1
        ld (hl),2
        ld hl,en_fire
        inc (hl)
o1cf1:
        ld a,(en_fire)
        cp 4
        jr nc,o1cf2
        add a,9
        ld (en_f1e),a
        jp o1c_fin
o1cf2:
        ld a,6
        ld (en_act),a
        ld a,3
        ld (en_anim),a
        xor a
        ld (en_f1e),a
        ld (en_fire),a
        jp o1c_fin
; 6 robot_close $12666: the opening backwards; at its end the second bomb's opening (+$40 was 1), else the walk:
; +$3E the random's low 7 bits (16 at least), the facing its bit 2
o1c_close:
        ld hl,en_anim
        dec (hl)
        jr nz,o1cc2
        ld (hl),3
        ld hl,en_ph
        ld a,(hl)
        dec (hl)
        or a
        jr nz,o1cc2
        ld (hl),a               ; (+$1C 0)
        inc a                   ; (the pose 0)
        ld (en_frame),a
        ld hl,en_burst
        ld a,(hl)
        dec (hl)
        or a
        jr z,o1cc1
        ld a,2                  ; open again, +$1D 3
        ld (en_act),a
        jp o1c_fin
o1cc1:
        ld a,(en_svx)
        and 07Fh
        cp 16
        jr nc,o1cc1a
        ld a,16
o1cc1a:
        ld (en_ticks),a
        and 4
        rrca
        rrca
        ld (en_face),a
        ld a,3
        ld (en_act),a
        xor a
        ld (en_anim),a
        jp o1c_fin
o1cc2:
        ld a,(en_ph)
        call o1c_pose
        jp o1c_fin
o1c_pose:                       ; A = +$1C: the pose robot_open_poses[A] ($12588) as en_frame
        ld e,a
        ld d,0
        ld hl,o1c_op
        add hl,de
        ld a,(hl)
        inc a
        ld (en_frame),a
        ret
o1c_op:
        db 2, 3, 4, 5, 6, 7, 7, 8
        include "rbjob.inc"     ; (F10f4) their drawing job
        endif
        if V9K
x_rb_tkm: ld a,(st_map)         ; (oc4) map 6, round 8 on the V9990, and (ot4) map 7, round 9: their robots are the crowd's, in its slots
        cp 6                    ; (msx/v9k/v9gate8.asm), whose spawner counts RB_TK
        ret nc
        jp x_rb_tick
        if RB_TK-RB_TKG
        error "msx/far23.asm: RB_TK is not msx/ram.inc's RB_TKG"
        endif
        endif
