; msx/v9k/v9gate5.asm (FAR43; nf2's frame, step nf5's rules, 2026-12-19): round 5's (map 3, the narcotics factory) places in the code
; that runs from RAM, its spawner with the whole crowd, and the crowd's gate. msx/v9k/v9gate4.asm (FAR36) is the model. The bank lies
; among the free banks (Makefile, --fill FAR43=!...: tools/mkrom.py), so that no other bank moves.
;
; - r5_off, r5_on: map 3's places in page 1's RAM copy (the fixed code's, never copied again at a restart): out at every round's
;   set-up, before map 4's, in after them on map 3 (msx/v9k/v9gate4.asm r45_on): j5_hook, and the code they go to, j5_img.
; - r5_ram: its places in RAM2, RAM3 and the overlay (msx/far7.asm sih5: just copied from the ROM at every round's set-up); its third
;   run of crowd slots and its list empty.
; - r5_spw: the arcade's spawner (task_07 $26C2, obj_spawn $2822): every record at its trigger, in order, into the first free place,
;   before the objects' ticks of that tick. The fixed code's queues, and the eight rules of theirs that forget somebody who waits
;   (build/archive/nf1/rules.md 1.2), never run on this map.
; - j5i_xs: the crowd slots' loop, 8 to 25 in three runs (msx/ram.inc XS_B2, XS_BB, XS_B5).
; - ex5_step: the explosions' table's tick.
; - g5_gate: the crowd's gate. None yet: everybody comes at once.
; - r5_rul: the rules' page, as msx/v9k/v9gate4.asm r4_rul makes round 4's. None yet: the ticks run from the ROM.

        include "main_labels.inc"
        include "v9k.inc"
        include "v9ram.inc"     ; the renderer's RAM (LINECNT, the gate's bytes)
        include "v9ram4.inc"    ; maps 4's and 3's memory
        include "v9ram5.inc"
        include "far2x.inc"     ; FAR2's own labels: the camera's

SB_N:      equ 5                ; msx/far17.asm's: the slabs' blocks 0-2, the clamps' 3 and 4
SB_NS:     equ 3
SB_ON:     equ LF_RAM

        org FAR_AT
j_r5_offf:    jp r5_off
j_r5_onf:     jp r5_on
j_r5_ramf:    jp r5_ram
j_g5_gatef:   jp g5_gate
j_r5_rulf:    jp r5_rul

r5_off:                         ; map 3's places out (A, BC, DE, HL spent)
        ld a,(cpu_r8)           ; (no RAM copy: nothing)
        or a
        ret z
        ld a,(f6_call+1)        ; (in? its type bank tells; map 4's places are others', but for the jobs' three: pump, wait_tick and
        cp FAR44_BANK           ; an_update are in both lists)
        ret nz
        ld hl,j5_hook+2
        jr r5o1
r5_on:  ld a,(cpu_r8)           ; map 3's places in, the code they call first
        or a
        ret z
        ld hl,j5_img
        ld de,J5_AT
        ld bc,j5_end-j5_img
        ldir
        ld de,J6_AT
        ld bc,j6_end-j6_img
        ldir
        ld hl,j5_hook+5
r5o1:                           ; HL -> the first place's three bytes to put: its own or, 3 on, map 3's
        ld de,j5_hook
        ld b,(j5_hke-j5_hook)/8
r5o2:   push bc
        push de
        push hl
        ex de,hl                ; DE = the place
        ld e,(hl)
        inc hl
        ld d,(hl)
        pop hl
        push hl
        ld bc,3
        ldir
        pop hl
        ld de,8
        add hl,de
        ex (sp),hl
        add hl,de
        ex de,hl
        pop hl
        pop bc
        djnz r5o2
        ret

r5_ram:                         ; map 3's places in RAM2, RAM3 and the overlay
        ld hl,r5_tab
        ld b,(r5_tabe-r5_tab)/5
r5rm1:  ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push bc
        ld bc,3
        ldir
        pop bc
        djnz r5rm1
        ld hl,XS_B5             ; its third run of crowd slots free,
        ld bc,XS_N5*SL_LEN
        call r5_z
        call s5_so0             ; no solid has come yet (msx/sdinit_far.asm has set them all: before this)
        ld hl,W5_L              ; nobody waits
        ld bc,W5_M
r5_z:   ld (hl),0
        inc hl
        dec bc
        ld a,b
        or c
        jr nz,r5_z
        ret

; --- the spawner (j5i_sp, en_update's start). The working block is free here (between the slots), the records at 8000h
r5_spw: ld a,(r_state)          ; (nobody comes from the stage's end on: RoboCop's state 5)
        cp 5
        ret z
        call s5_sol
s5n1:   ld a,(W5_N)             ; task_07: the records whose trigger point is in [the camera, + 256] on both axes, in order, as many as
        cp W5_M                 ; there are in one tick; the first one that is out holds the walk
        jr nc,s5put             ; (the list full: read again in the next tick)
        ld a,(sp_idx)
        ld hl,st_sn
        cp (hl)
        jr nc,s5put
        call sp_rec             ; IX -> it
        ld l,(ix+2)
        ld h,(ix+3)
        ld de,(cam_x)
        or a
        sbc hl,de
        ld de,256               ; (the port's camera is the arcade's less 256)
        or a
        sbc hl,de
        jr c,s5put
        ld de,257
        or a
        sbc hl,de
        jr nc,s5put
        ld l,(ix+4)
        ld h,(ix+5)
        ld de,(cam_y)
        or a
        sbc hl,de
        jr c,s5put
        ld de,257
        sbc hl,de
        jr nc,s5put
        ld hl,sp_idx
        ld c,(hl)               ; C = its number
        inc (hl)
        ld a,(ix+0)             ; a type that is made? The car, the flights, the rail, the bar stand already; the hostage comes with
        ld hl,s5_typ            ; her taker
        ld b,s5_tye-s5_typ
s5n2:   cp (hl)
        jr z,s5n3
        inc hl
        djnz s5n2
        jr s5n1
s5n3:   ld hl,W5_N              ; behind those who wait
        ld a,(hl)
        inc (hl)
        add a,W5_L&255
        ld l,a
        ld h,W5_L/256
        ld (hl),c
        jr s5n1
s5_typ: db 001h, 02Bh, 01Dh, 012h, 013h, 009h, 00Fh, 003h
s5_tye:
s5put:  ld a,(W5_N)             ; those who wait, in the arcade's order: each into its place, if there is one
        or a
        ret z
        ld b,a
        ld hl,W5_L
s5p1:   push bc
        push hl
        ld c,(hl)
        call s5_one
        pop hl
        pop bc
        jr c,s5p2
        inc hl
        djnz s5p1
        jr s5p9
s5p2:   push bc                 ; made: out of the list, the others up by one
        push hl
        ld c,b
        ld b,0
        dec c
        jr z,s5p3
        ld d,h
        ld e,l
        inc hl
        ldir
s5p3:   ld hl,W5_N
        dec (hl)
        pop hl
        pop bc
        djnz s5p1
s5p9:   ld hl,W5_N              ; (the ticks in which somebody waited: the checks')
        ld a,(hl)
        or a
        ret z
        inc hl
        inc (hl)
        ret nz
        dec (hl)
        ret

s5_one:                         ; C = a record: CY made
        ld a,c
        call sp_rec
        ld a,(ix+0)
        cp 003h
        jr z,s5tk
        cp 012h
        ld hl,SB_ON             ; the slabs' blocks (msx/far17.asm), the clamps'
        ld b,SB_NS
        jr z,s5_sb
        cp 013h
        jr z,s5_cl
        ld hl,sl_blk+SL_LEN     ; anybody else: the first free of the slot 1 and the crowd's, the order in which they tick
        ld b,1
        call s5_fr
        jr z,s5_mk
        ld hl,XS_B2
        ld b,XS_N2
        call s5_fr
        jr z,s5_mk
        ld hl,XS_BB
        ld b,XS_N2B
        call s5_fr
        jr z,s5_mk
        ld hl,XS_B5
        ld b,XS_N5
        call s5_fr
        jr z,s5_mk
        or a                    ; (none)
        ret
s5tk:   ld hl,sl_blk            ; the taker: the slot 0, his alone (msx/far6.asm tk_first, msx/ramx.asm x_h_step: his hostage, the next
        ld a,(hl)               ; record, is made after his first tick, in the same tick)
        or a
        ret nz
        ld a,c
        add a,2
        ld (h_rec),a            ; (her record + 1)
s5_mk:  push hl                 ; HL -> his block, C = his record: made there
        ld a,c
        ld hl,en_spawn
        call fx_keep
        pop de
        ld hl,en_on
        ld bc,SL_LEN
        ldir
s5_mk9: xor a                   ; (the working block free again)
        ld (en_on),a
        scf
        ret
s5_fr:  ld de,SL_LEN            ; HL -> B blocks: Z, HL -> the first free one
s5f1:   ld a,(hl)
        or a
        ret z
        add hl,de
        djnz s5f1
        or 1
        ret
s5_cl:  ld hl,SB_ON+SB_NS
        ld b,SB_N-SB_NS
s5_sb:  ld a,(hl)               ; a slab or a clamp: its first byte in SB_ON, the others in its block (fo_blk + 1 + 41 k)
        or a
        jr z,s5s1
        inc hl
        djnz s5_sb
        or a
        ret
s5s1:   push hl
        ld a,c
        ld hl,en_spawn
        call fx_keep
        pop hl
        ld a,(en_on)
        ld (hl),a
        ld a,l
        sub SB_ON&255
        ld hl,fo_blk+1
        jr z,s5s3
        ld de,SL_LEN
s5s2:   add hl,de
        dec a
        jr nz,s5s2
s5s3:   ex de,hl
        ld hl,en_type
        ld bc,SL_LEN-1
        ldir
        jr s5_mk9
        if ((W5_L&255)+W5_M > 256) | ((SB_ON&255)+SB_N > 256) | (en_type != en_on+1)
        error "msx/v9k/v9gate5.asm: the list or SB_ON crosses a page, or a slot's type is not its second byte"
        endif

; --- the solids in the arcade's order (solid_spawn $19EDE, solid_gone $1A33A; list $1B082): a crate, a drum or a pickup of the map's own
; comes once it is within 159 px of the view's centre on both axes and all before it in the list have come, so always out of the view:
; the drum at (336, 855) is not there when the round opens beside its place. 256 px or more from the centre it is gone for good
s5_so0: ld a,(cr_jk+1)          ; (r5_ram) none there: their states 0, but for the bar's (an object of the arcade's, record 92)
        or a
        ret z
        ld b,a
        ld c,0
s5o1:   push bc
        call s5_ix
        ld a,(ix+SO_KIND)
        cp 2
        ld a,0
        call nz,s5_set
        pop bc
        inc c
        djnz s5o1
        ret
s5_sol: ld a,(W5_SD)            ; each tick: those of the list that come
        cp s5_sde-s5_sdt
        jr nc,s5g0
        ld hl,s5_sdt
        ld e,a
        ld d,0
        add hl,de
        ld c,(hl)
        call s5_far
        ld a,h
        or d
        jr nz,s5g0
        ld a,159
        cp l
        jr c,s5g0
        cp e
        jr c,s5g0
        ld a,1
        call s5_set
        ld hl,W5_SD
        inc (hl)
        jr s5_sol
s5g0:   ld hl,cr_jk+1           ; then one of those there: too far?
        ld a,(W5_SG)
        inc a
        cp (hl)
        jr c,s5g1
        xor a
s5g1:   ld (W5_SG),a
        ld c,a
        ld b,0
        ld hl,H_BLK+SDO_ST
        add hl,bc
        ld a,(hl)
        or a
        ret z
        call s5_far
        ld a,(ix+SO_KIND)
        cp 2
        ret z
        ld a,h
        or d
        ret z
        xor a
s5_set: ld (ix+SO_MP),a         ; A = the state of C, IX -> it (BC kept)
        ld b,0
        ld hl,H_BLK+SDO_ST
        add hl,bc
        ld (hl),a
        ld hl,H_BLK+SDO_SH
        add hl,bc
        ld (hl),a
        ret
s5_ix:  ld l,c                  ; C = an object: IX -> it (A, BC kept)
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,PAL_RAM+SDR_OBJ
        add hl,de
        push hl
        pop ix
        ret
s5_far: call s5_ix              ; C = an object: IX -> it, HL, DE = its distances from the view's centre across and down (BC kept)
        push bc
        ld l,(ix+SO_Y)
        ld h,(ix+SO_Y+1)
        ld de,(cam_y)
        ld bc,128
        call s5_abs
        push hl
        ld l,(ix+SO_X)
        ld h,(ix+SO_X+1)
        ld de,(cam_x)           ; (the port's camera is the arcade's less 256)
        ld bc,384
        call s5_abs
        pop de
        pop bc
        ret
s5_abs: or a                    ; HL = |HL - DE - BC|
        sbc hl,de
        or a
        sbc hl,bc
        bit 7,h
        ret z
        xor a
        sub l
        ld l,a
        sbc a,a
        sub h
        ld h,a
        ret
s5_sdt: db 0, 1, 2, 3, 4, 6, 7, 9, 10, 11, 12, 13       ; the list's twelve as the port's objects (5 and 8 are the crates' own pickups)
s5_sde:

ex5_step:                       ; (j5i_lf) the explosions a tick on (msx/v9k/v9gate4.asm ex4_step: picture 1 stands in its first tick alone,
        ld hl,EX5               ; then 2 to 6 two ticks each, gone at + 11)
        ld de,EX4_L-1
        ld b,EX4_N
ex51:   ld a,(hl)
        inc hl
        or a
        jr z,ex53
        dec (hl)
        jr nz,ex53
        ld (hl),2
        dec hl
        inc (hl)
        ld a,(hl)
        cp 7
        jr c,ex52
        ld (hl),0
ex52:   inc hl
ex53:   add hl,de
        djnz ex51
        ret

g5_gate:                        ; (FAR24's g2_oth, by g2_gate) C = a slot's queue, its head waiting for a free slot: CY it comes now, NC it
        xor a                   ; waits (BC spent; IX, IY, 8000h's bank kept). g_on 1: no record is dropped (msx/v9k/v9gate4.asm g4_gate)
        ld (g_on),a
        scf
        ret

r5_rul: ret                     ; (FAR41's r4_set)

; --- map 3's code in page 1's RAM copy (the turbo R's: msx/turbor.asm code_to_ram), in robo_sprites' room, where map 4's j4_img
; stands in round 4 (the two are never in together): rs_s8 .. en_emit, never run in this edition
J5_AT:     equ rs_s8
j5_img:                         ; (position-independent but for its calls of fixed code)
j5i_sp: ld a,FAR43_BANK         ; (g_spw's jump) the spawner; then the slabs' and the clamps' ticks, before the crowd's: the arcade's
        ld hl,r5_spw            ; are made where few are alive, so that their objects are among the first (MAME n5n 2498: the
        call fx_far             ; clamp takes the shot, not the runner in front of it)
        ld a,FAR17_BANK
        ld hl,sb_rul17
        jp fx_far
j5i_pk: ld a,(CL_P)             ; (tk_pk) the clamps' push, then his shots: both before the objects' ticks, as his task before task_19
        or a
        call nz,J5_CP
        call pk_tick            ; his shots move before the objects' ticks, as task_0d before task_19, and not after them
        call shots_move         ; (msx/v9k/v9gate4.asm j4i_pk)
        ld a,FAR44_BANK         ; weapon 3's (msx/solids.asm x_sd_tick leaves it there)
        ld hl,w3_4
        jp fx_far
j5i_lf: ld a,FAR43_BANK         ; (tk_lf) the explosions a tick on, before the tick's makers; then the lifts
        ld hl,ex5_step
        call fx_far
        jp lift_w
j5i_xs: ld hl,XS_B2             ; (eux4j) the crowd slots 8-25, each in its turn: the arcade's objects after the first two. A free one
        ld (xs_ptr),hl          ; costs its test alone (r5_spw has filled them)
        ld a,XS_S
        ld (cur_slot),a
j5x1:   ld c,a                  ; the marks of weapons 2 and 3 by slot: sh_hit's bytes hold 8 slots (msx/ramx.asm x_hit_s): those of
        and 7                   ; 8-15, 16-23 and 24-25 in J5_HIT while other slots run
        ld a,c
        call z,J5_HS
        ld hl,(xs_ptr)
        ld a,(hl)
        or a
        jr z,j5x5
        call sl_in
        ld hl,en_flash          ; a hit's flash
        ld a,(hl)
        or a
        jr z,j5x3
        dec (hl)
j5x3:   xor a
        ld (en_close),a
        ld (en_hid),a
        call en_wait
        call z,en_step
        ld a,(en_close)
        ld hl,close_any
        or (hl)
        ld (hl),a
        call sl_out
j5x5:   ld hl,(xs_ptr)
        ld de,SL_LEN
        add hl,de
        ld a,(cur_slot)
        inc a
        cp XS_S+XS_N2
        jr nz,j5x6
        ld hl,XS_BB
j5x6:   cp XS_S+XS_N2T
        jr nz,j5x7
        ld hl,XS_B5
j5x7:   ld (xs_ptr),hl
        ld (cur_slot),a
        cp XS_S+XS_N5T
        jr nz,j5x1
        ld a,XS_S+16            ; the three groups back, in the other order
j5x8:   push af
        call J5_HS
        pop af
        sub 8
        jr nz,j5x8
        jp rp_tick
j5i_hs: rrca                    ; A = 8, 16 or 24: sh_hit's bytes change places with that group's
        rrca
        rrca
        ld c,a
        add a,a
        add a,c
        add a,(J5_HIT-NSHOTS)&255
        ld l,a
        ld h,J5_HIT/256
        ld de,sh_hit
        ld b,NSHOTS
j5h1:   ld c,(hl)
        ld a,(de)
        ld (hl),a
        ld a,c
        ld (de),a
        inc hl
        inc de
        djnz j5h1
        ret
        if ((J5_HIT-NSHOTS)/256 != (J5_HIT+3*NSHOTS-1)/256) | (NSHOTS-3) | (XS_S-8)
        error "msx/v9k/v9gate5.asm: J5_HIT across a page, NSHOTS not 3 or XS_S not 8 (j5i_hs)"
        endif
j5i_mx: ld (en_x),hl            ; (em_x) the bald thrower $1D goes 144 px out of the view, not 128 (msx/v9k/v9gate4.asm j4i_mx)
        ld a,(en_type)
        cp 01Dh
        ret nz
        push hl
        ld de,(cam_x)
        or a
        sbc hl,de
        ld a,h
        cp 2
        pop hl
        ld de,16
        jr c,j5m1
        ld de,-16
j5m1:   add hl,de
        ret
j5i_gv: ld a,(en_air)           ; (gm_v) a gunman's body slides no more once it lies on the ground (msx/v9k/v9gate4.asm j4i_gv)
        or a
        ret z
        ld a,(en_var)
        ret
j5i_wr: push bc                 ; (rb_wr) A = his shots on the screen: carry, room for a press ($185E2 by weapon: 3, 1, 1, 1;
        ld c,a                  ; msx/v9k/v9gate4.asm j4i_wr)
        ld a,(wp_cur)
        or a
        ld b,1
        jr nz,j5r1
        ld b,NSHOTS
j5r1:   ld a,c
        cp b
        pop bc
        ret
j5i_gr: ld a,(ix+0)             ; (ebu_mv) a grenade $1E: its gravity before its move, alive to 64 px out of the view on every side
        cp GR_FLY               ; (msx/v9k/v9gate4.asm j4i_gr)
        jp c,eb_move
        ld a,(ix+13)
        dec a
        jr nz,j5g1
        ld (ix+10),48
j5g1:   ld a,(ix+2)             ; (its x before the move, for the tick it lands: msx/gren4.asm x_gr_hit5)
        ld l,(ix+3)
        ld h,(ix+4)
        ld (J5_GX),a
        ld (J5_GX+1),hl
        call eb_move
        pop hl                  ; (not back to eb_update's test)
        ld l,(ix+3)
        ld h,(ix+4)
        ld de,(cam_x)           ; (the view's left edge less 256)
        ld bc,63-256
        call J5_GI
        jp nc,ebu_gone
        ld l,(ix+6)
        ld h,(ix+7)
        ld de,(cam_y)
        ld bc,63+7
        call J5_GI
        jp nc,ebu_gone
        jp gr_tick
j5i_gi: or a                    ; HL - DE + BC under 384: CY
        sbc hl,de
        add hl,bc
        ld de,384
        or a
        sbc hl,de
        ret
j5_end:
; --- and the rest, in the room of the MSX2 edition's sprite budget, where round 4's gate has its loops (msx/v9k/v9gate4.asm G4_AT)
J6_AT:     equ sw_plan_go
j6_img:                         ; (behind j5_img: r5_on's second ldir)
j5i_gp: add hl,bc               ; (gpb_x) the map's ground west of its first column (x 256) is that column's ($1C32's block 0 of the rows
        ld a,h                  ; 512-1023: whoever walks in from the left, or lies there, stands); and (nf6) east of its last (x 1792) the
        jr c,j5gp               ; roof's block again ($1C32's block 12, the same as block 9): the crane's operator lies there (MAME n5n: at
        ld hl,0                 ; 1811, 479), his bullets end there
        ret
j5gp:   cp 6
        ret c
        ld h,5
        ret
j5i_sg: ld (r_walk2),a          ; (nf6; sg_w2) his state 0's set-up ($17EC0) clears the shot's count too ($FFB24A): after a knock with a shot
        ld (r_24a),a            ; under way his next press counts at once (MAME n5kr 3888: his fist on the crane's cab). A = 0
        ret
j5i_p2: ld a,c                  ; (op_p2) after the first landing probe, x + 9 (C its ground, DE = y + 1): enough? Any ground; for a
        or a                    ; gunman, and for a $01 that falls through the floors, the street (bit 1)
        jr z,j5p1
        cp 2
        jr nc,j5p0
        ld a,(en_type)
        cp 002h
        jr z,j5p1
        ld a,(en_var)
        rla
        jr c,j5p1
j5p0:   pop hl
        jp oph_l+3
j5p1:   ld a,(en_dead)          ; none; at a wall this tick the probes are at the x that the wall has refused ($7810: D0's): whoever
        or a                    ; falls along one stands on its cells' edges (MAME n5s, tick 2818)
        jr nz,j5pn
        ld hl,en_land
        ld a,(en_type)
        cp 02Bh
        jr z,j5pw
        cp 3
        jr c,j5pw
        ld a,(en_nshot)
        rrca
        jr nc,j5pn
        jr j5px
j5pw:   bit 1,(hl)
        jr z,j5pn
j5px:   push de
        ld a,(en_vx+1)
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld a,(en_vx)
        ld b,a
        ld hl,(en_x)
        ld a,(en_xf)
        add a,b
        adc hl,de
        pop de
        push hl
        ld bc,9
        add hl,bc
        call gnd_probe
        pop hl
        or a
        jr nz,j5py
        inc hl
        call gnd_probe
j5py:   ld c,a
        jr j5p0
j5pn:   ld a,(en_x+1)           ; the two others, x and x - 9 ($7A5C), where the first one's block is empty; in a block of the
        ld h,a                  ; map its call leaves A1 elsewhere, and the third one is at x + 1 (on the free object behind the last one: $2070)
        ld a,(en_x)
        add a,9
        jr nc,j5p2
        inc h
j5p2:   ld a,d                  ; H = x + 9's block; the row's blocks end at x 2048 (y 256-511), 1280 and 768
        ld b,8
        dec a
        jr z,j5p3
        ld b,5
        dec a
        jr z,j5p3
        ld b,3
        dec a
        jr z,j5p3
        ld b,0
j5p3:   ld a,h
        cp b
        ld a,1
        ret c
        xor a
        call oph_at
        ld a,256-9
        ret
j5i_cp: ld e,a                  ; (j5i_pk) A = the clamps' push of the last tick ($FFB3C8, a signed byte, used once): it takes the place
        xor a                   ; of this tick's x step in the states that move him by it (player_move_by: 0, 1, 3 and 4)
        ld (CL_P),a
        ld a,(r_state)
        cp 2
        ret z
        cp 5
        ret nc
        ld a,e
        ld l,a
        rla
        sbc a,a
        ld h,a
        ld de,(r_lastx)
        add hl,de
        ld (rx),hl
        ret
; --- the camera's locks as the arcade's: task_06 ($4170) sets them in every tick, also in one with no step, on the camera before its
; step: to the right, where the block that its step would bring in is empty (and the step ends at the 16-px line before it), to the
; left, down and up alike; with them task_03's grid at his place before the tick's move. player_camera reads them in the same tick.
; FAR2's way (msx/vscroll_far.asm cl_grid in the decision, cx_block and cy_block at a step alone) is a tick early at the grid's
; edges (the view rests 2 px short: MAME n5u 2061) and begins a climb two ticks early where the block above is empty (n5u 2834)
j5i_ca: push ix                 ; (cva_j: FAR2 at A000h)
        call X2_cl_ent          ; IX -> the map's blocks
        xor a
        ld (cam_lk),a
        ld a,(cam_step)
        or a
        jp m,J5_C2              ; (to the left: that alone)
        call J5_CX
        inc c
        call X2_cb_rows
        jr nz,j5c2
        ld a,(cam_x)
        neg
        and 15
        ld (cam_step),a
        ld a,1
        ld (cam_lk),a
j5c2:   ld a,(cam_step)
        or a
        jr z,j5c3
        jp p,J5_C4              ; (to the right alone)
        inc a
j5c3:   dec a                   ; (none: as 1 px)
        call J5_CX
        call X2_cb_rows
        jr nz,j5c4
        ld a,(cam_x)
        and 15
        neg
        ld (cam_step),a
        ld hl,cam_lk
        set 2,(hl)
j5c4:   ld a,(cam_ystep)
        or a
        jp m,J5_C6
        call J5_CY
        call J5_CC
        jr nz,j5c6
        ld a,(cam_y)
        neg
        and 15
        ld (cam_ystep),a
        ld hl,cam_lk
        set 1,(hl)
j5c6:   ld a,(cam_ystep)
        or a
        jr z,j5c7
        jp p,J5_C8
        inc a
j5c7:   dec a
        call J5_CY
        dec b
        call J5_CC
        jr nz,j5c8
        ld a,(cam_y)
        and 15
        neg
        ld (cam_ystep),a
        ld hl,cam_lk
        set 3,(hl)
j5c8:   call camv_app           ; the step
        call X2_cl_grid
        ld hl,cam_lk
        or (hl)
        ld hl,cam_blk
        or (hl)
        ld (hl),a
        pop ix
        ret
j5i_cx: ld hl,(cam_x)           ; A = a step: C = the block column of the view's left edge after it
        call J5_CA1
        ld c,h
        ret
j5i_cy: ld hl,(cam_y)           ; A = a step: B = the block row under the view's after it
        call J5_CA1
        ld b,h
        ret
j5i_c1: ld e,a                  ; HL + A
        rla
        sbc a,a
        ld d,a
        add hl,de
        ret
j5i_cc: ld hl,(cam_x)           ; B = a block row: Z where the view's columns have an empty block
        ld c,h
        push hl
        call X2_cb_used
        pop hl
        ret z
        ld de,255
        add hl,de
        ld c,h
        jp X2_cb_used
j5i_cd: push ix                 ; (cvd_j) the decision, with those locks (and whoever else sets one: msx/crane.asm)
        ld a,(cam_blk)
        ld (cam_lk),a
        call X2_cxd_lk
        pop ix
        ret
j5i_ow: ld a,(en_vy+1)          ; (ow_v) HL = the new x, DE its step: rising beside a wall the arcade writes the whole part alone ($76AE):
        rla                     ; the old fraction stays (a step of 1.5 px goes 1, 2, 1, 2 otherwise, there 1 a tick from a whole x)
        jr nc,j5o2
        ld a,e
        or a
        jr z,j5o2
        push hl
        push de
        push bc
        ld de,10
        bit 7,b
        jr z,j5o1
        ld de,-10
j5o1:   add hl,de
        call o1_ny
        call gnd_probe
        or a
        pop bc
        pop de
        pop hl
        jr z,j5o2
        ld a,(en_xf)
        sub e
        ld (en_xf),a
j5o2:   ld a,(en_vy+1)
        ret
j5i_tw: ld hl,en_land           ; (thw2) the thrower's walk, out of the view's middle (obj_1d_ground $6306): no ground 5 px ahead turns
        ld b,(hl)               ; him; a wall at his last move, or the air, ends it (the next action two ticks on)
        ld (hl),0
        ld hl,(en_x)
        ld de,5
        ld a,(en_vx+1)
        rla
        jr nc,j5t1
        ld de,-5
j5t1:   add hl,de
        ld de,(en_y)
        inc de
        call gnd_probe
        or a
        jr nz,j5t2
        ld hl,(en_vx)
        call o_neg_hl
        ld (en_vx),hl
        ld a,(en_face)
        xor 1
        ld (en_face),a
j5t2:   ld a,b
        and 2
        ld hl,en_air
        or (hl)
        ld hl,(en_x)
        ret z
        pop hl
        jp X5_TE
j6_end:
J5_GP:     equ J6_AT+j5i_gp-j6_img
J5_P2:     equ J6_AT+j5i_p2-j6_img
J5_SG:     equ J6_AT+j5i_sg-j6_img
J5_OW:     equ J6_AT+j5i_ow-j6_img
J5_CP:     equ J6_AT+j5i_cp-j6_img
J5_TW:     equ J6_AT+j5i_tw-j6_img
J5_CA:     equ J6_AT+j5i_ca-j6_img
J5_CD:     equ J6_AT+j5i_cd-j6_img
J5_CX:     equ J6_AT+j5i_cx-j6_img
J5_CY:     equ J6_AT+j5i_cy-j6_img
J5_CC:     equ J6_AT+j5i_cc-j6_img
J5_CA1:    equ J6_AT+j5i_c1-j6_img
J5_C2:     equ J6_AT+j5c2-j6_img
J5_C4:     equ J6_AT+j5c4-j6_img
J5_C6:     equ J6_AT+j5c6-j6_img
J5_C8:     equ J6_AT+j5c8-j6_img
J5_MX:     equ J5_AT+j5i_mx-j5_img
J5_GV:     equ J5_AT+j5i_gv-j5_img
J5_WR:     equ J5_AT+j5i_wr-j5_img
J5_GR:     equ J5_AT+j5i_gr-j5_img
J5_GI:     equ J5_AT+j5i_gi-j5_img
J5_SP:     equ J5_AT+j5i_sp-j5_img
J5_PK:     equ J5_AT+j5i_pk-j5_img
J5_LF:     equ J5_AT+j5i_lf-j5_img
J5_XS:     equ J5_AT+j5i_xs-j5_img
J5_HS:     equ J5_AT+j5i_hs-j5_img
        if J5_AT+j5_end-j5_img > en_emit
        error "msx/v9k/v9gate5.asm: j5_img past robo_sprites' room"
        endif
        if J6_AT+j6_end-j6_img > en_prep
        error "msx/v9k/v9gate5.asm: j6_img past the sprite budget's room"
        endif

r5_tab: dw ex_spawn             ; the explosions' maker (RAM2's jump table): map 4's (msx/ram2.asm x4_exs), its table's place
        db 0C3h
        dw X4_EXS
        dw X4_END               ; bm_reqc, the grenade's
        db 0C3h
        dw X4_BMC
        dw X4_EXS+1             ; (ld hl,EX4)
        db 021h
        dw EX5
        dw X4_S5                ; the grenade's hits
        db 0CDh
        dw gr_hit5
        dw X5_TW                ; the thrower's walk
        db 0CDh
        dw J5_TW
        dw X4_B1                ; the type bank (ld a,n and the next byte): sm_two6's
        db 03Eh, FAR44_BANK, 021h
        dw X4_B2                ;   the solids' entries
        db 03Eh, FAR44_BANK, 0CDh
        dw X4_B3
        db 03Eh, FAR44_BANK, 0CDh
r5_tabe:
        if (EX5&255)+EX4_N*EX4_L > 256
        error "msx/v9k/v9gate5.asm: EX5 crosses a page (msx/ram2.asm x4_exs)"
        endif
                                ; a place: its address, its own three bytes, map 3's
j5_hook: dw f6_call             ; FAR5's way into the type bank (msx/drumvdp.asm df_tick: the flying drum's job, which never starts in
        db 03Eh, FAR6_BANK, 0CDh        ; this edition: msx/drum6.asm); the first record: r5_off knows by it that they are in
        db 03Eh, FAR44_BANK, 0CDh
        dw pump                 ; the V9958's jobs: none ever starts on map 3 in this edition, and no screen shows what its feed draws
        db 0F5h, 0C5h, 0EDh
        db 0C9h, 0C5h, 0EDh
        dw wait_tick
        db 0CDh
        dw feed_step
        db 0, 0, 0
        dw an_update            ; (the police car's light: the V9958's alone)
        db 03Ah
        dw an_row
        db 0C9h
        dw an_row
        dw g_spw+4              ; the spawner
        db 0C3h
        dw spawner
        db 0C3h
        dw J5_SP
        dw eux4j                ; the crowd slots
        db 0C2h
        dw rp_tick
        db 0C2h
        dw J5_XS
        dw ai_2bj               ; en_ai's jp nz,ai3: the running thug $2B by his record (msx/far6.asm tr_2b4)
        db 0C2h
        dw ai3
        db 0C3h
        dw ai3
        dw tk_lf                ; the explosions' step
        db 0CDh
        dw lift_w
        db 0CDh
        dw J5_LF
        dw tk_pk                ; his shots' move
        db 0CDh
        dw pk_tick
        db 0CDh
        dw J5_PK
        dw tk_sm
        db 0CDh
        dw shots_move
        db 0, 0, 0
        dw em_x                 ; $1D's margins
        db 022h
        dw en_x
        db 0CDh
        dw J5_MX
        dw em_w-2               ; the wall probe of en_move's types: $01's and, for the motorcycle (none here), the thrower's $1D, whose
        db 0FEh, 005h, 0CCh     ; way a drum's side stops ($7A5C's list, 10 px ahead as $01's)
        db 0FEh, 01Dh, 0CCh
        dw gm_v                 ; a gunman's body on the ground
        db 03Ah
        dw en_var
        db 0CDh
        dw J5_GV
        dw rb_wr                ; a press's room by weapon
        db 0CDh
        dw w_room
        db 0CDh
        dw J5_WR
        dw ebu_mv               ; the grenades' gravity and bounds
        db 0CDh
        dw eb_move
        db 0CDh
        dw J5_GR
        dw op_p2                ; the landing probes ($7A5C)
        db 0AFh, 0CDh, oph_at&255
        db 0CDh
        dw J5_P2
        dw op_p2+3
        db oph_at/256, 03Eh, 256-9
        db 0, 0, 0
        dw gpb_x                ; the ground west of the map
        db 009h, 030h, gpb_no-gpb_x-3
        db 0CDh
        dw J5_GP
        dw sg_w2                ; (nf6) his state 0's set-up: the shot's count
        db 032h
        dw r_walk2
        db 0CDh
        dw J5_SG
        dw cva_j                ; the camera's step and its decision
        db 0C3h
        dw camv_app
        db 0C3h
        dw J5_CA
        dw cvd_j
        db 0C3h
        dw camv_dec
        db 0C3h
        dw J5_CD
        dw ow_v                 ; a rise beside a wall
        db 03Ah
        dw en_vy+1
        db 0CDh
        dw J5_OW
j5_hke:
        if (j5_hke-j5_hook) & 7
        error "msx/v9k/v9gate5.asm: j5_hook's records are 8 bytes"
        endif
g5_x:                           ; FAR43's end
