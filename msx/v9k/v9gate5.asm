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
; - g5_gate: the crowd's gate.
; - r5_rul: the rules' page (msx/v9k/v9rul5.inc), as msx/v9k/v9gate4.asm r4_rul makes round 4's; t5_img, a tick's way there and back.
;
; (om4, 2026-12-22) Round 7's (map 5, the OMNI headquarters) is this file once more, with J7B 1 (msx/v9k/v9gate7.asm, FAR47): the same rules,
; which are the arcade's on every map, on its own memory (msx/ram.inc XS7_A on) and its own list of types; without what only the
; factory has (the slabs, the clamps, the pair), with the robots $1C. The names below stand for either round's.
;
; (oc4, 2026-12-23) And round 8's (map 6, OMNI's own building) once more, with J8B 1 (msx/v9k/v9gate8.asm, FAR51). What round 7 mended holds there
; too and stands under J78, on the same memory; what only the headquarters have (the belt, the ground as cells on a flat map, the troopers, the
; windows, the stairs) stays under J7B. Round 8's own: its robots $1C, up to ten, are the crowd's, in its slots, in its order; a crowd that
; lives on seven floors, by lifts, so another gate (msx/v9k/v9gate8.inc).

        include "main_labels.inc"
        include "v9k.inc"
        include "v9ram.inc"     ; the renderer's RAM (LINECNT, the gate's bytes)
        include "v9ram4.inc"    ; maps 4's and 3's memory
        if J78
        include "v9ram7.inc"
        else
        include "v9ram5.inc"
        endif
        include "v9rul4.inc"    ; (nf4) R4_RUL, T4_OP
        if J7B
        include "v9rul7.inc"
        else
        if J8B
        include "v9rul8.inc"
        include "far27x.inc"    ; (the bombs')
        include "far29x.inc"    ; (oc8: the lifts')
        else
        include "v9rul5.inc"    ; the rules' page: what a tick calls by a label less RS5_nn runs there
        endif
        endif
        include "far2x.inc"     ; FAR2's own labels: the camera's
        include "far10x.inc"    ; (nf4) FAR10's: RoboCop on the ground, in the air, hit; FAR17's: the slabs, the clamps; FAR18's: a grenade's hits
        include "far17x.inc"
        include "far18x.inc"

        if J78                  ; (om4) map 5, (oc4) map 6:
        if J8B
XG_TB:     equ FAR52_BANK       ; the type bank; this one,
XG_HB:     equ FAR51_BANK
        else
XG_TB:     equ FAR48_BANK
XG_HB:     equ FAR47_BANK
        endif
XG_A:      equ XS7_A            ; the crowd's first run of slots (XS_N2) and its third (the second is XS_BB's),
XG_C:      equ XS7_B
XG_NC:     equ XS_N7
XG_NT:     equ XS_N7T
XG_EX:     equ EX7              ; the explosions, the shots' marks, a grenade's x,
XG_HIT:    equ J7_HIT
XG_GX:     equ J7_GX
XG_N:      equ W7_N             ; who waits, the solids' coming and going, the checks' switch,
XG_B:      equ W7_B
XG_SD:     equ W7_SD
XG_SG:     equ W7_SG
XG_OFF:    equ W7_OFF
        if J7B
SB_N:      equ 2                ; msx/far23.asm's: the robots $1C (RB_N), their blocks (RB_BLK: from en_type on) and first bytes (RB_ON)
SB_BLK:    equ RBM_AT
SB_LEN:    equ SL_LEN-1
SB_ON:     equ RBM_AT+SB_N*(SL_LEN-1)
        endif
        else
XG_TB:     equ FAR44_BANK
XG_HB:     equ FAR43_BANK
XG_A:      equ XS_B2
XG_C:      equ XS_B5
XG_NC:     equ XS_N5
XG_NT:     equ XS_N5T
XG_EX:     equ EX5
XG_HIT:    equ J5_HIT
XG_GX:     equ J5_GX
XG_N:      equ W5_N
XG_B:      equ W5_B
XG_SD:     equ W5_SD
XG_SG:     equ W5_SG
XG_OFF:    equ W5_OFF
SB_N:      equ 5                ; msx/far17.asm's: the slabs' blocks 0-2, the clamps' 3 and 4
SB_NS:     equ 3
SB_BLK:    equ fo_blk+1         ; (theirs from en_type on, their first bytes in SB_ON)
SB_LEN:    equ SL_LEN
SB_ON:     equ LF_RAM
        endif

        org FAR_AT
j_r5_offf:    jp r5_off
j_r5_onf:     jp r5_on
j_r5_ramf:    jp r5_ram
j_g5_gatef:   jp g5_gatf
j_r5_rulf:    jp r5_rul

r5_off:                         ; map 3's places out (A, BC, DE, HL spent)
        ld a,(cpu_r8)           ; (no RAM copy: nothing)
        or a
        ret z
        ld a,(f6_call+1)        ; (in? its type bank tells; map 4's places are others', but for the jobs' three: pump, wait_tick and
        cp XG_TB                ; an_update are in both lists)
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
        ld hl,t5_img            ; (nf4)
        ld de,T5_AT
        ld bc,t5_ime-t5_img
        ldir
        if J8B                  ; (ot4) one copy for rounds 8 and 9 (st_map 6 and 7): what is otherwise on map 7 in the code that runs from RAM
        ld a,(st_map)
        cp 7
        jr nz,r5on1
        ld hl,r7_gp             ; the ground's blocks,
        ld de,J5_GP
        ld bc,3
        ldir
        ld de,J6_AT+j8p2b-j6_img        ; how far to the right they go
        ld c,4
        ldir
        ld hl,r9_pj-RS5_43      ; the crowd's loop ends with the poses of those who die (msx/v9k/v9gate9.inc)
        ld (J5_AT+j5x9+1-j5_img),hl
r5on1:
        endif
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

        if J8B
r7_gp:  db 0C3h                 ; (jp J7_G7)
        dw J7_G7
        db 0FEh, 7, 006h, 3     ; (cp 7, ld b,3)
        endif

        if J8B == 0             ; (ot4: in FAR51 behind the page's piece, which is full)
        include "v9g5ram.inc"
        endif

; --- the spawner (j5i_sp, en_update's start). The working block is free here (between the slots), the records at 8000h
r5_spw:
        if J8B                  ; (oc4) the logic frames' count for the robots (msx/far23.asm x_o1c: the arcade's $FF800A, bit 0)
        ld hl,RB_TKG
        inc (hl)
        call s8_bl
        else
        ld hl,an_tick           ; (nf7) the police car's roof light (msx/v9k/v9r5.asm m4_car draws it), which an_update counted until its
        dec (hl)                ; work for the V9958 went (j5_hook): a picture every 4 ticks, the second for 38 at the round's start
        jr nz,r5sp0             ; (msx/v9k/v9map5.asm r4_rnd), as the arcade's $19 (MAME n5u, n5s, n5n)
        ld (hl),AN_TICKS
        inc hl
        inc (hl)
r5sp0:
        endif
        ld a,(r_state)          ; (nobody comes from the stage's end on: RoboCop's state 5)
        cp 5
        ret z
        call s5_sol
s5n1:   ld a,(XG_N)             ; task_07: the records whose trigger point is in [the camera, + 256] on both axes, in order, as many as
        cp W5_M                 ; there are in one tick; the first one that is out holds the walk
        jp nc,s5put             ; (the list full: read again in the next tick)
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
s5n3:   ld l,(ix+6)             ; behind those who wait; bit 7: from the right of the view's middle
        ld h,(ix+7)
        ld de,(cam_x)
        or a
        sbc hl,de
        ld de,-(256+128)
        add hl,de
        jr nc,s5n4
        set 7,c
s5n4:   ld hl,XG_N
        ld a,(hl)
        inc (hl)
        add a,W5_L&255
        ld l,a
        ld h,W5_L/256
        ld (hl),c
        ld de,W5_M              ; (not refused yet)
        add hl,de
        ld (hl),0
        jp s5n1
        if J7B
s5_typ: db 002h, 008h, 001h, 01Dh, 02Bh, 01Ch, 00Fh      ; (the car, the flights, $1B, the crates, the turrets and the spikes stand already)
        else
        if J8B
s5_typ: db 001h, 01Ch, 01Dh, 02Bh, 00Fh          ; (the bars, the turrets, the spikes and the lasers are the solids')
        else
s5_typ: db 001h, 02Bh, 01Dh, 012h, 013h, 009h, 00Fh, 003h
        endif
        endif
s5_tye:
s5put:  ld a,(XG_N)             ; those who wait, in the arcade's order: each into its place, if there is one and the gate has room
        or a
        ret z
        ld b,a
        xor a
        ld (G5_HN),a            ; (no floor held yet, the lines not counted yet)
        ld (G5_BS),a
        ld a,(g_tick)           ; two ticks more for everybody who has been refused
        rrca
        jr c,s5p0
        push bc
        ld hl,W5_L+W5_M
s5p4:   ld a,(hl)
        or a
        jr z,s5p5
        inc a
        jr z,s5p5
        ld (hl),a
s5p5:   inc hl
        djnz s5p4
        pop bc
s5p0:   ld hl,W5_L
s5p1:   push bc
        push hl
        call g5_gate            ; C = its record
        call c,s5_one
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
        push bc
        push hl
        ld d,h
        ld e,l
        inc hl
        ldir
        pop hl
        ld bc,W5_M              ; (and their refusals)
        add hl,bc
        pop bc
        ld d,h
        ld e,l
        inc hl
        ldir
s5p3:   ld hl,XG_N
        dec (hl)
        pop hl
        pop bc
        djnz s5p1
s5p9:   ld hl,XG_N              ; (the ticks in which somebody waited: the checks')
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
        if J7B
        cp 01Ch
        ld hl,SB_ON             ; the robots' blocks (msx/far23.asm)
        ld b,SB_N
        jr z,s5_sb
        endif
        if J78 == 0
        cp 003h
        jr z,s5tk
        cp 012h
        ld hl,SB_ON             ; the slabs' blocks (msx/far17.asm), the clamps'
        ld b,SB_NS
        jr z,s5_sb
        cp 013h
        jr z,s5_cl
        endif
        ld hl,sl_blk+SL_LEN     ; anybody else: the first free of the slot 1 and the crowd's, the order in which they tick
        ld b,1
        call s5_fr
        jr z,s5_mk
        ld hl,XG_A
        ld b,XS_N2
        call s5_fr
        jr z,s5_mk
        ld hl,XS_BB
        ld b,XS_N2B
        call s5_fr
        jr z,s5_mk
        ld hl,XG_C
        ld b,XG_NC
        call s5_fr
        jr z,s5_mk
        or a                    ; (none)
        ret
        if J78 == 0
s5tk:   ld hl,sl_blk            ; the taker: the slot 0, his alone (msx/far6.asm tk_first, msx/ramx.asm x_h_step: his hostage, the next
        ld a,(hl)               ; record, is made after his first tick, in the same tick)
        or a
        ret nz
        ld a,c
        add a,2
        ld (h_rec),a            ; (her record + 1)
        endif
s5_mk:  push hl                 ; HL -> his block, C = his record: made there
        ld a,c
        ld hl,en_spawn
        call fx_keep
        if J8B
        call g9_dl              ; (ot4)
        endif
        ld hl,(G5_PX)           ; (who has waited may come in at the view's edge: g5_place)
        ld a,h
        inc a
        jr z,s5m1
        ld (en_x),hl
s5m1:   pop de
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
        if J78 == 0
s5_cl:  ld hl,SB_ON+SB_NS
        ld b,SB_N-SB_NS
        endif
        if J8B == 0
s5_sb:  ld a,(hl)               ; a slab or a clamp (a robot): its first byte in SB_ON, the others in its block (fo_blk + 1 + 41 k)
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
        if J7B
        xor a                   ; ($1C's state 0: msx/far23.asm rb_spawn)
        ld (en_act),a
        endif
        ld a,(en_on)
        ld (hl),a
        ld a,l
        sub SB_ON&255
        ld hl,SB_BLK
        jr z,s5s3
        ld de,SB_LEN
s5s2:   add hl,de
        dec a
        jr nz,s5s2
s5s3:   ex de,hl
        ld hl,en_type
        ld bc,SL_LEN-1
        ldir
        jr s5_mk9
        if (SB_ON&255)+SB_N > 256
        error "msx/v9k/v9gate5.asm: SB_ON crosses a page"
        endif
        endif
        if ((W5_L&255)+2*W5_M > 256) | (en_type != en_on+1)
        error "msx/v9k/v9gate5.asm: the list crosses a page, or a slot's type is not its second byte"
        endif

; --- the solids in the arcade's order (solid_spawn $19EDE, solid_gone $1A33A; list $1B082): a crate, a drum or a pickup of the map's own
; comes once it is within 159 px of the view's centre on both axes and all before it in the list have come, so always out of the view:
; the drum at (336, 855) is not there when the round opens beside its place. 256 px or more from the centre it is gone for good
        if J8B == 0
        include "v9g5so.inc"
        endif
s5_sol:                         ; each tick: those of the list that come
        if J8B
        call s8_sdl             ; (ot4) HL -> the map's list, A its next, NC all of them have come
        jr nc,s5g0
        ld e,a
        ld d,0
        add hl,de
        ld c,(hl)
        ld a,c                  ; (oc4) map 6's first, an energy at (240, 896), lies west of the picture, where nobody takes it: the others
        inc a                   ; wait for it all the same ($19EDE: |240 - the view's centre| and |896 - its line| up to 159)
        jr nz,s5s4
        ld hl,(cam_x)
        ld de,16
        sbc hl,de
        jr nc,s5g0
        ld hl,(cam_y)
        ld de,609
        or a
        sbc hl,de
        jr c,s5g0
        ld de,319
        sbc hl,de
        jr nc,s5g0
        ld hl,XG_SD
        inc (hl)
        jr s5_sol
s5s4:
        else
        ld a,(XG_SD)
        cp s5_sde-s5_sdt
        jr nc,s5g0
        ld hl,s5_sdt
        ld e,a
        ld d,0
        add hl,de
        ld c,(hl)
        endif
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
        ld hl,XG_SD
        inc (hl)
        jr s5_sol
s5g0:   ld hl,cr_jk+1           ; then one of those there: too far?
        ld a,(XG_SG)
        inc a
        cp (hl)
        jr c,s5g1
        xor a
s5g1:   ld (XG_SG),a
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
        if J78
        ret nc
        else
        ret z
        endif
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
        if J7B
s5_sdt: db 0, 2, 4              ; the list's three crates as the port's objects (1, 3 and 5 are their own pickups)
s5_sde:
        else
        if J8B
s5_sdt: db 0FFh, 0, 1, 2, 3, 4  ; (msx/stage: $1B11E) that energy; the energy at (759, 999), the clip, the big can, the crate, the small can
s5_sde:
s7_sdt: db 0, 1, 2, 3, 5, 7     ; (ot4) map 7's ($1B144): the clip at (503, 1511), weapon 2 at (263, 1383), the energy at (263, 1255), the crates at
s7_sde:                         ; (495, 1247), (495, 863) and (271, 735), whose pickups are the objects 4, 6 and 8
s8_sdl: ld a,(st_map)
        cp 7
        ld a,(XG_SD)
        jr z,s8sd1
        ld hl,s5_sdt
        cp s5_sde-s5_sdt
        ret
s8sd1:  ld hl,s7_sdt
        cp s7_sde-s7_sdt
        ret
        else
s5_sdt: db 0, 1, 2, 3, 4, 6, 7, 9, 10, 11, 12, 13       ; the list's twelve as the port's objects (5 and 8 are the crates' own pickups)
s5_sde:
        endif
        endif

        if J8B
s8_bl:                          ; (oc4; r5_spw, the objects' part of the tick) the olive robot's lob where it burst: while its picture is 2 to 4 it
        ld ix,XG_EX             ; touches him, once: (0, 0, 24, 24), his loss 1, 8 px away from it ($7306, $CF5C, $599C, $596E; obj_step5's rules:
        ld b,EX4_N              ; not in his state 4). MAME n8f 2816: he is at 478, it at 505
s8b1:   ld a,(ix+EX4_V)
        or a
        jr z,s8b4
        ld a,(ix+0)
        cp 1                    ; (its first tick: made after the objects' turn)
        jr z,s8b4
        sub 2
        cp 3
        jr c,s8b2
s8b0:   ld (ix+EX4_V),0
        jr s8b4
s8b2:   ld a,(r_state)
        cp 4
        jr z,s8b4
        push bc
        call robo_body
        ld l,(ix+EX4_X)
        ld h,(ix+EX4_X+1)
        ld (bx_b),hl
        ld l,(ix+EX4_Y)
        ld h,(ix+EX4_Y+1)
        ld (bx_b+2),hl
        ld hl,24*256+24
        ld (bx_b+4),hl
        call box_hit
        pop bc
        jr z,s8b4
        push bc
        ld a,1
        call robo_loss
        pop bc
        ld a,(r_invul)
        or a
        jr nz,s8b0
        ld hl,r_knock
        ld a,(hl)
        or a
        jr nz,s8b0
        ld (hl),8
        ld l,(ix+EX4_X)
        ld h,(ix+EX4_X+1)
        ld (r_kfrom),hl
        jr s8b0
s8b4:   ld de,EX4_L
        add ix,de
        djnz s8b1
        ret
        endif
ex5_step:                       ; (j5i_lf) the explosions a tick on (msx/v9k/v9gate4.asm ex4_step: picture 1 stands in its first tick alone,
        ld hl,XG_EX             ; then 2 to 6 two ticks each, gone at + 11)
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

g5_gatf:                        ; (FAR24's g2_oth, by g2_gate: the fixed code's queues, which nobody fills on this map)
        xor a
        ld (g_on),a
        scf
        ret

        if J8B
        include "v9gate8.inc"   ; (oc4) round 8's own: seven floors, lifts, up to eight robots on one of them
r9_pj:  ld a,FAR51_BANK         ; (ot4) round 9's end of the crowd's loop (r5_on)
        ld hl,r9_ps
        call fx_far
        jp rp_tick
        else
; --- the crowd's gate (the user's rule: "when the crowd would pass 16 sprites on a line, the next enemy waits out of the window until
; there is room"). Every record that has come is asked in the arcade's order before it is made, in the tick it comes and, once refused,
; every second tick. The slabs, the clamps, the pair and the sniper (he stands at his place) never wait; whoever comes where the window
; does not show his lines does not either. Another who waits on the same floor goes before him, never one of another floor.
; - g5_place: where he comes in. A thug of a doorway at his door, whenever there is room (he is unseen until it opens); anybody else at
;   his record's place while it is out of the window beside its edge, as in the arcade, or else at the edge he was to come from, on
;   ground of his floor, or at the other one.
; - g5_base: the sprites on the window's lines, two lines a byte (GWORK): the HUD's, RoboCop's and those of everybody alive or dying in
;   the window or within G5_NR px of it (on their way in), by their types' rows; the slabs' and the clamps'. Not the solids, the car,
;   the bar, bullets and sparks: those give way (msx/v9k/v9r5.asm: the last in the table, or moved there).
; - then his own rows on them, 16 a line at most; with room for the body of the next one who dies there (2 more on the 16 lowest lines)
;   while none lies in the window, until he has waited G5_PAT * 2 ticks;
; - G5_FL alive on one floor at most, he among them: the HUD's two groups pass over every floor as RoboCop climbs or comes down, 8 a
;   line the one, 5 the other with his own 2;
; - and a runner $2B at least G5_RUN px behind the last one of his floor (the arcade's come 16 px apart, reach RoboCop together and lie
;   there together, 12 a line and more: so one lies at a time).
; Round 7 (J7B; om5a, om4d) differs in six things:
; - the gunmen who come up in a window ($02 v1, eight at once in the arcade) come at their window, whenever there is room, and wait behind
;   nobody: at the view's edges there is no ground for them, so they never came in, nor did the boss, who waits for those who wait (20 s
;   at the most since ck7c: msx/boss5.asm b5_wait);
; - no G5_FL: its camera never goes up or down;
; - a gunman $02 needs no room for his body, who falls into the street;
; - one for whom there is no ground at either edge (a gunman of the bridge's wall $02 v2 before the bridge) holds nobody of his floor;
; - everything that stands there counts (om4d; g5_b7 and g5_base): the HUD by the score, the turrets and the spikes, the police car,
;   the explosions (a trooper shot leaves his place to one, wider than he was), the covering cells of a stair flight with somebody behind it, the
;   second gunman of a window from the first one's death on, the way back up of a trooper who has swooped down. Not the shots, the grenades, the
;   sparks and the bombs: on a line fuller than 16 they stand behind everything else, as the explosions then do (msx/v9k/v9mach7.asm m7_end);
; - its rows are its own figures' (tools/v9k/om4/g7rows.py), RoboCop's and the dying's too, a man's with the flamethrower among them.
G5_PAT:    equ 30
G5_FL:     equ 4                ; (not on round 7: its camera never goes up or down, so the lines' count is enough)
G5_RUN:    equ 64
G5_NR:     equ 64
G5_RX:     equ 272              ; out of the right edge, as the arcade's records (270-304 px from the view's left)
G5_LX:     equ -16              ; out of the left one
G5_PX:     equ g_wt             ; word: where he comes in: FFFFh his record's place, else its x
G5_E:      equ g_wt+2           ; word: his entry in W5_L
G5_C:      equ g_wt+4           ; a row's sprites
G5_MD:     equ g_wt+5           ; 0 the rows are tried, 1 added
G5_L:      equ g_top            ; his y's two lines in GWORK + 48
G5_BS:     equ g_bot            ; 1: this tick's lines are counted
G5_HN:     equ g_n              ; the floors where somebody waits in this tick, their y:
G5_HY:     equ g_gy             ; 3 words
G5_RX0:    equ g_q              ; word: g5_run's x less G5_RUN
G5_HM:     equ 3
G5_ND:     equ g_d              ; the dying near the window
G5_LN:     equ GWORK+107        ; how many alive there are near the window, and their y as G5_L, 20 at most
G5_LM:     equ 20
        if J7B
G5_JY:     equ 335              ; the height of round 7's troopers $08, all 26 of them
G5_B5R:    equ 3                ; (ck7c) the sprites of every line that nobody takes who comes in during the boss's fight
G5_LO:     equ GWORK+110        ; words: how far to the left and to the right RoboCop and those on the ground stand near the window,
G5_HI:     equ GWORK+112
G5_FC:     equ GWORK+114        ; the stair flights whose covering cells are counted, bit 0 the first one, bit 1 the second,
G5_FN:     equ GWORK+115        ; and those counted for him alone who is asked
        endif

g5_gate:                        ; HL -> an entry of W5_L: CY he comes now, at (G5_PX), NC he waits; C = his record (the rest spent)
        ld (G5_E),hl
        ld a,(hl)
        and 07Fh
        ld c,a
        push bc
        call sp_rec             ; IX -> it
        call g5_ask
        pop bc
        ret
g5_ask: ld hl,0FFFFh
        ld (G5_PX),hl
        ld a,(XG_OFF)           ; (the checks against MAME: no gate)
        or a
        jp nz,g5yes
        ld a,(ix+0)
        ld hl,g5_nv
        ld bc,g5_nve-g5_nv
        cpir
        jp z,g5yes
        if J7B
        call g5_wm              ; (a window's man waits for his own window's lines alone)
        jr z,g5a2
        endif
        ld a,(G5_HN)            ; behind another of his floor?
        or a
        jr z,g5a2
        ld b,a
        ld hl,G5_HY
g5a1:   ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push hl
        ld l,(ix+8)
        ld h,(ix+9)
        or a
        sbc hl,de
        ld de,47
        add hl,de
        ld de,95
        or a
        sbc hl,de
        pop hl
        jp c,g5beh              ; (he waits with him)
        djnz g5a1
        ld a,(G5_HN)
        cp G5_HM
        jp z,g5no
g5a2:   call g5_wt              ; refused before: asked every second tick, put where he can come in now
        ld a,(hl)
        or a
        jr z,g5a3
        ld a,(g_tick)
        rrca
        jp c,g5hld
g5a3:   ld e,(ix+8)             ; his lines on the window?
        ld d,(ix+9)
        call g5_lin
        jp c,g5yes
        cp (96-10)/2            ; (his feet 10 px over its top, his head under its bottom line)
        jp c,g5yes
        cp (96+212+68)/2
        jp nc,g5yes
        ld (G5_L),a
        call g5_wt
        ld a,(hl)
        or a
        call nz,g5_place
        if J7B
        jp c,g5no               ; (no ground for him at either edge: he holds nobody of his floor)
        else
        jp c,g5ref
        endif
        ld hl,(G5_PX)           ; and he beside it? (a doorway's, left behind)
        ld a,h
        inc a
        jr nz,g5a4
        ld l,(ix+6)
        ld h,(ix+7)
        call g5_col
        jp nc,g5yes
g5a4:   ld a,(G5_BS)
        or a
        call z,g5_base
        if J7B
        call g5_nw              ; (a stair flight on his way to RoboCop: its covering cells count with him)
        call g5_rty
        else
        ld a,(ix+0)
        call g5_ty
        endif
        jp z,g5yes              ; (nobody else has rows)
        push hl
        xor a
        ld (G5_MD),a
        call g5_rows
        pop hl
        jp c,g5ref
        call g5_wt
        ld a,(hl)
        cp G5_PAT
        jr nc,g5a5
        if J7B
        ld a,(ix+0)             ; (a gunman shot falls out of his window or off the bridge's wall: he lies in the street)
        cp 002h
        jr z,g5a5
        endif
        ld a,(G5_ND)
        or a
        ld hl,g5_bod            ; room for a body beside him
        call z,g5_rows
        jp c,g5ref
g5a5:
        if J7B == 0
        ld a,(G5_L)             ; those of his floor (none of another is within 40 px of it up or down)
        ld c,a
        ld hl,G5_LN
        ld b,(hl)
        ld e,0
        inc b
        jr g5a7
g5a6:   inc l
        ld a,(hl)
        sub c
        add a,20
        cp 41
        jr nc,g5a7
        inc e
g5a7:   djnz g5a6
        ld a,e
        cp G5_FL
        jp nc,g5ref
        endif
        ld a,(ix+0)
        sub 02Bh                ; (Z: NC)
        jr nz,g5a9
        call g5_run
        jp c,g5ref
g5a9:                           ; he comes: one more there, his rows for those asked after him in this tick
        if J7B == 0
        ld hl,G5_LN
        ld a,(hl)
        cp G5_LM
        jr nc,g5a8
        inc (hl)
        add a,l
        inc a
        ld l,a
        ld a,(G5_L)
        ld (hl),a
        endif
g5a8:
        if J7B
        call g5_rty
        else
        ld a,(ix+0)
        call g5_ty
        endif
        ld a,1
        ld (G5_MD),a
        call g5_rows
        endif                   ; (J8B)
g5yes:  call g5_wt              ; (the checks': those who waited, their refusals, the most)
        ld a,(hl)
        or a
        jr z,g5y9
        ld e,a
        ld d,0
        ld hl,(g_nh)
        inc hl
        ld (g_nh),hl
        ld hl,(g_sw)
        add hl,de
        ld (g_sw),hl
        ld hl,(g_mw)
        or a
        sbc hl,de
        jr nc,g5y9
        ld (g_mw),de
g5y9:   scf
        ret
        if J8B == 0
g5beh:  call g5_wt              ; (behind another: his wait begins too)
        ld a,(hl)
        or a
        jr nz,g5no
        inc (hl)
        jr g5no
g5ref:
        if J7B
        call g5_nx
        endif
        call g5_wt              ; refused: his wait begins (s5put counts it on)
        ld a,(hl)
        or a
        jr nz,g5hld
        inc (hl)
g5hld:  ld a,(G5_HN)            ; his floor held for this tick
        cp G5_HM
        jr nc,g5no
        ld c,a
        inc a
        ld (G5_HN),a
        ld b,0
        ld hl,G5_HY
        add hl,bc
        add hl,bc
        ld a,(ix+8)
        ld (hl),a
        inc hl
        ld a,(ix+9)
        ld (hl),a
g5no:   or a
        ret
        if J7B
g5_nv:  db 00Fh, 01Ch           ; (the sniper stands at his place; the robots have two of their own)
        else
g5_nv:  db 012h, 013h, 003h, 00Fh
        endif
g5_nve:
        endif
g5_wt:  ld hl,(G5_E)            ; HL -> his refusals (DE spent)
        ld de,W5_M
        add hl,de
        ret

        if J7B
g5_wm:  ld a,(ix+0)             ; Z, NC: IX -> the record of a man who comes up in a window (a gunman $02 v1: MAME n7n 601, eight at once)
        cp 002h
        ret nz
        ld a,(ix+1)
        dec a
        ret
        endif

g5_place:                       ; IX -> his record: (G5_PX) where he comes in; CY nowhere now
        if J7B
        call g5_wm              ; (in his window, whenever there is room: like the thug of a doorway at his door)
        ret z
        endif
        ld a,(ix+0)
        cp 001h
        jr nz,g5p0
        ld a,(ix+13)            ; (a doorway's)
        cp 0FEh
        ret nc
g5p0:   ld l,(ix+6)
        ld h,(ix+7)
        ld de,(cam_x)           ; (the view's left edge less 256)
        or a
        sbc hl,de
        ld de,-256-264
        add hl,de
        ld a,h                  ; still out of the right edge, 264 to 311 px,
        or a
        jr nz,g5p1
        ld a,l
        cp 48
        ccf
        ret nc
g5p1:   ld de,264+56
        add hl,de
        ld a,h                  ; or out of the left one, -56 to -9: as recorded
        or a
        jr nz,g5p2
        ld a,l
        cp 48
        ccf
        ret nc
g5p2:   push hl
        ld hl,(G5_E)            ; the edge he was to come from, or the other
        ld a,(hl)
        rlca
        and 1
        ld b,a
        call g5_way
        if J7B                  ; (a trooper flies: at that edge, at his record's height)
        jr nz,g5p8
        ld a,(ix+0)
        cp 008h
        jr z,g5p8
        else
        jr nz,g5p8
        endif
        ld a,b
        xor 1
        ld b,a
        call g5_way
        jr nz,g5p8
        pop hl                  ; on neither: his record's place, if it is 16 px out of the window (HL = its x from 56 px left of it)
        ld de,-40
        add hl,de
        ld a,h
        or a
        ret m
        ld de,-(256+32)
        add hl,de
        ccf
        ret
g5p8:   ld (G5_PX),hl
        pop hl
        or a
        ret
g5_way:                         ; B = an edge (1 the right one): HL = its x, NZ where he can come in there: nothing solid on his feet's line,
        ld hl,(cam_x)           ; ground there and 32 px on towards the view (msx/v9k/v9gate4.asm g4_way)
        ld de,256+G5_LX
        bit 0,b
        jr z,g5w1
        ld de,256+G5_RX
g5w1:   add hl,de
        if J8B                  ; (the building's walls: x 272 to 751; ot4: map 7 has none, a floor goes on past the shaft on both sides)
        ld a,(st_map)
        cp 7
        jr z,g5w3
        push hl
        ld de,-272
        add hl,de
        ld de,-480
        add hl,de
        pop hl
        sbc a,a
        inc a
        ret z
g5w3:
        endif
        ld e,(ix+8)
        ld d,(ix+9)
        push hl
        call gnd_probe
        pop hl
        sub 1
        sbc a,a
        ret z
        call g5_gnd
        ret z
        push hl
        ld de,32
        bit 0,b
        jr z,g5w2
        ld de,-32
g5w2:   add hl,de
        call g5_gnd
        pop hl
        ret
        if J8B == 0
g5_run:                         ; CY another runner alive on his floor within G5_RUN px of the x where he comes in
        ld hl,(G5_PX)
        ld a,h
        inc a
        jr nz,g5u1
        ld l,(ix+6)
        ld h,(ix+7)
g5u1:   ld de,-G5_RUN
        add hl,de
        ld (G5_RX0),hl
        ld hl,XG_A
        ld b,XS_N2
        call g5_ru
        ret c
        ld hl,XS_BB
        ld b,XS_N2B
        call g5_ru
        ret c
        ld hl,XG_C
        ld b,XG_NC
        call g5_ru
        ret c
        ld hl,sl_blk+SL_LEN
        ld b,1
g5_ru:  ld a,(hl)               ; HL -> B slots
        or a
        jr z,g5u9
        inc hl
        ld a,(hl)
        dec hl
        cp 02Bh
        jr nz,g5u9
        push hl
        pop iy
        ld a,(iy+en_dead-en_on)
        or a
        jr nz,g5u9
        push hl
        ld l,(iy+en_x-en_on)
        ld h,(iy+en_x-en_on+1)
        ld de,(G5_RX0)
        or a
        sbc hl,de
        ld de,-(2*G5_RUN)
        add hl,de
        jr c,g5u8               ; (not within)
        ld l,(iy+en_y-en_on)
        ld h,(iy+en_y-en_on+1)
        ld e,(ix+8)
        ld d,(ix+9)
        or a
        sbc hl,de
        ld de,40
        add hl,de
        ld de,-81
        add hl,de
g5u8:   pop hl
        ccf
        ret c
g5u9:   ld de,SL_LEN
        add hl,de
        djnz g5_ru
        or a
        ret
        endif
g5_gnd: push bc                 ; HL = an x: NZ ground at most 48 px under his record's y; HL, BC kept
        ld e,(ix+8)
        ld d,(ix+9)
        inc de
        ld b,3
g5n1:   push hl
        call gnd_probe          ; (BC, DE kept)
        pop hl
        or a
        jr nz,g5n2
        push hl
        ld hl,16
        add hl,de
        ex de,hl
        pop hl
        djnz g5n1
g5n2:   pop bc
        or a
        ret

        if J8B == 0
g5_lin: ld hl,(cam_y)           ; DE = a world y: A = its two lines in GWORK + 48; CY far from the window (HL, DE spent)
        ld bc,36-96
        add hl,bc
        ex de,hl
        or a
        sbc hl,de
        ld a,h
        cp 2
        ccf
        ret c
        rrca
        ld a,l
        rra
        or a
        ret
        endif
g5_col: ld de,(cam_x)           ; HL = a world x: CY in the window or within G5_NR px of it (HL, DE spent)
        or a
        sbc hl,de
        ld de,G5_NR-256
        add hl,de
        ld a,h
        cp 1
        ret nz
        ld a,l
        cp (256+2*G5_NR)&255
        ret
        if G5_NR != 64
        error "msx/v9k/v9gate5.asm g5_col: G5_NR is not 64"
        endif

        if J8B == 0
g5_base:                        ; the sprites on the window's lines: GWORK 0-105, 106 what lies under it
        ld a,1
        ld (G5_BS),a
        ld hl,GWORK
        if J7B
        ld b,116
        else
        ld b,108
        endif
        xor a
        ld (G5_ND),a
g5b1:   ld (hl),a
        inc l
        djnz g5b1
        ld hl,g5_hud            ; the HUD's
        ld a,48
        call g5_ev
        ld hl,g5_hub
        ld a,48+98
        call g5_ev
        if J7B
        ld hl,(rx)
        ld (G5_LO),hl
        ld (G5_HI),hl
        endif
        ld de,(ry)              ; RoboCop's
        ld hl,g5_r
        call g5_put
        ld iy,sl_blk            ; the crowd's
        ld b,2
        call g5_lv
        ld iy,XG_A
        ld b,XS_N2
        call g5_lv
        ld iy,XS_BB
        ld b,XS_N2B
        call g5_lv
        ld iy,XG_C
        ld b,XG_NC
        call g5_lv
        if J7B
        ld iy,fo_blk            ; a window's second gunman, who comes up when the first is shot: his record's action is $E1 (msx/enemies.asm rp_tick)
        ld b,5
        call g5_lv
        ld iy,XG_EX             ; the explosions: a trooper shot leaves his place to one at once, wider than he was
        ld b,EX4_N
g5b4:   push bc
        ld a,(iy+0)
        or a
        jr z,g5b5
        ld l,(iy+EX4_X)
        ld h,(iy+EX4_X+1)
        call g5_col
        ld e,(iy+EX4_Y)
        ld d,(iy+EX4_Y+1)
        ld hl,g5_0e
        call c,g5_put
g5b5:   ld de,EX4_L
        add iy,de
        pop bc
        djnz g5b4
        else
        ld a,(h_rec)            ; the hostage
        inc a
        ld iy,H_BLK
        ld b,1
        call z,g5_lv
        endif
        ld iy,SB_BLK-1          ; the slabs and the clamps (msx/far17.asm: their blocks' first bytes lie in SB_ON), the robots
        ld hl,SB_ON
        ld b,SB_N
g5b2:   ld a,(hl)
        or a
        push hl
        push bc
        call nz,g5_l1
        ld de,SB_LEN
        add iy,de
        pop bc
        pop hl
        inc hl
        djnz g5b2
        if J7B
        call g5_b7              ; (what stands there beside the crowd)
        endif
        ld hl,GWORK             ; each line's sum
        ld b,106
        xor a
g5b3:   add a,(hl)
        ld (hl),a
        inc l
        djnz g5b3
        ret
g5_lv:  push bc                 ; IY -> B slots
        ld a,(iy+0)
        or a
        call nz,g5_l1
        ld de,SL_LEN
        add iy,de
        pop bc
        djnz g5_lv
        ret
g5_l1:  ld l,(iy+en_x-en_on)
        ld h,(iy+en_x-en_on+1)
        call g5_col
        ret nc
        if J7B
        ld a,(iy+en_f1e-en_on)
        cp 6
        ld a,(iy+en_type-en_on)
        call z,g5_tk
        else
        ld a,(iy+en_type-en_on)
        endif
        call g5_ty
        ret z
        ld e,(iy+en_y-en_on)
        ld d,(iy+en_y-en_on+1)
        if J7B
        bit 7,e                 ; (y 384 to 511: on the ground, or on his way down to it)
        call nz,g5_iv
        endif
        ld a,(iy+en_dead-en_on)
        or a
        jr z,g5l2
        if J7B
        ld hl,G5_ND             ; dying: whoever he was
        inc (hl)
        ld hl,g5_dy
        jr g5_put
        else
        push de                 ; dying: 2 more on the 16 lowest lines
        ld hl,G5_ND
        inc (hl)
        ld hl,g5_dy
        call g5_put
        pop de
        ld a,(iy+en_type-en_on)
        call g5_ty
        ld e,(iy+en_y-en_on)
        ld d,(iy+en_y-en_on+1)
        jr g5_put
        endif
g5l2:
        if J7B == 0
        push hl
        push de
        call g5_lin
        jr c,g5l3
        ld c,a
        ld a,(iy+en_type-en_on) ; alive: one more on his floor (not the slabs, the clamps)
        cp 012h
        jr z,g5l3
        cp 013h
        jr z,g5l3
        ld hl,G5_LN
        ld a,(hl)
        cp G5_LM
        jr nc,g5l3
        inc (hl)
        add a,l
        inc a
        ld l,a
        ld (hl),c
g5l3:   pop de
        pop hl
        else
        ld a,(iy+en_type-en_on) ; a trooper who has swooped down climbs back to his height: his place there is kept for him
        cp 008h
        jr nz,g5l4
        push hl
        ld hl,G5_JY+8
        or a
        sbc hl,de
        pop hl
        jr nc,g5l4
        push hl
        push de
        ld de,G5_JY
        call g5_put
        pop de
        pop hl
g5l4:
        endif
g5_put: push hl                 ; HL -> a type's rows, DE = its y
        call g5_lin
        pop hl
        ret c
g5_ev:  ld c,a                  ; HL -> rows, A = the y's two lines + 48: each place's step into GWORK
        ld b,(hl)
        inc hl
        ld d,GWORK/256
g5v1:   call g5_bnd
        ld e,a
        ld a,(de)
        add a,(hl)
        ld (de),a
        inc hl
        djnz g5v1
        ret
g5_bnd: ld a,(hl)               ; HL -> a place (256 - 48 + its line / 2), C = the y's: A = its byte in GWORK; HL + 1
        inc hl
        add a,c
        jr c,g5v2
        xor a
g5v2:   cp 106
        jr c,g5v3
        ld a,106
g5v3:   or GWORK&255
        ret
g5_rows:                        ; HL -> rows, (G5_L): on the counts: CY a line passes 16 (G5_MD 0), or added to them (1)
        ld a,(G5_L)
        ld c,a
        ld b,(hl)
        inc hl
        call g5_bnd
        ld e,a
        ld d,GWORK/256
        ld a,(hl)
        inc hl
        ld (G5_C),a
        dec b
g5r1:   call g5_bnd             ; the row's end
        push hl
        push bc
        sub e
        jr z,g5r4
        ld b,a
        ld a,(G5_C)
        ld c,a
        ex de,hl
        ld a,(G5_MD)
        or a
        jr nz,g5r3
g5r2:   ld a,(hl)
        add a,c
        cp 17
        jr nc,g5r9
        inc l
        djnz g5r2
        ex de,hl
        jr g5r4
g5r3:   ld a,(hl)
        add a,c
        ld (hl),a
        inc l
        djnz g5r3
        ex de,hl
g5r4:   pop bc
        pop hl
        ld a,(G5_C)
        add a,(hl)
        ld (G5_C),a
        inc hl
        djnz g5r1
        or a
        ret
g5r9:   pop bc
        pop hl
        scf
        ret
        if (GWORK&127) | (G5_L = G5_BS)
        error "msx/v9k/v9gate5.asm: GWORK is not at a multiple of 128"
        endif

        if J7B
g5_rty: ld a,(ix+12)            ; IX -> a record: HL -> its rows, as g5_ty
        cp 6
        ld a,(ix+0)
        call z,g5_tk
        endif
g5_ty:  ld hl,g5_tab            ; A = a type: HL -> its rows; Z none (A, BC, DE spent)
        ld de,2
        ld b,g5_tabn
g5t1:   cp (hl)
        inc hl
        jr z,g5t2
        add hl,de
        djnz g5t1
        xor a
        ret
g5t2:   ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        or 1
        ret
        if J7B
g5_tk:  cp 002h                 ; (gun 6: the flamethrower. A gunman of the bridge's wall with it is another picture: 82h)
        ret nz
        add a,080h
        ret
        endif
; a type's rows: the most sprites that a picture of somebody alive has on a line (msx/v9k/v9k6e.inc's records, tools/v9k/nf5/
; g5_rows.py), as the places where they change: 256 - 48 + (the line from its y) / 2, and by how much
g5_tab: db 001h
        dw g5_01
        db 02Bh
        dw g5_2b
        db 002h
        dw g5_02
        db 01Dh
        dw g5_1d
        if J7B
        db 008h
        dw g5_08
        db 01Ch
        dw g5_1c
        db 00Fh
        dw g5_0f
        db 082h
        dw g5_82
g5_tabn:   equ 8
; by the round's own figures (tools/v9k/om4/g7rows.py over om1's runs: the most in any picture of somebody alive)
g5_01:  db 5, 208-32,1, 208-26,1, 208-24,1, 208-9,0FFh, 208+7,0FEh      ; (om4d: with the flamethrower as wide 14 lines lower)
g5_02:  db 4, 208-17,1, 208-9,1, 208+7,0FFh, 208+15,0FFh
g5_82:  db 3, 208-32,2, 208+7,0FFh, 208+17,0FFh
g5_08:  db 2, 208-31,2, 208+2,0FEh                              ; (om4b: his widest picture cut again, two a line: tools/v9k/om3/om3_sprites.py two_a_line)
g5_0f:  db 6, 208-28,3, 208-23,1, 208-16,0FFh, 208-14,0FFh, 208+5,0FFh, 208+6,0FFh
g5_1c:  db 3, 208-24,1, 208-16,3, 208+0,0FCh
g5_1d:  db 4, 208-32,1, 208-24,1, 208+3,0FFh, 208+6,0FFh
g5_2b:  db 4, 208-32,1, 208-24,1, 208+1,0FFh, 208+5,0FFh
        else
        db 009h
        dw g5_09
        db 012h
        dw g5_12
        db 013h
        dw g5_13
        db 003h
        dw g5_03
        db 004h
        dw g5_04
        db 00Fh
        dw g5_0f
g5_tabn:   equ 10
g5_01:  db 5, 208-32,1, 208-25,1, 208-19,1, 208-16,0FFh, 208+7,0FEh
g5_02:  db 3, 208-32,2, 208+5,0FFh, 208+16,0FFh
g5_2b:  db 4, 208-34,1, 208-24,1, 208+1,0FFh, 208+5,0FFh
g5_1d:  db 5, 208-32,1, 208-24,1, 208-16,0FFh, 208-8,1, 208+1,0FEh
g5_09:  db 4, 208-48,1, 208-24,2, 208-8,0FFh, 208+1,0FEh
g5_0f:  db 3, 208-28,3, 208-17,0FFh, 208+5,0FEh
g5_03:  db 4, 208-32,1, 208-24,2, 208-16,0FFh, 208+1,0FEh
g5_04:  db 3, 208-32,1, 208-8,1, 208+1,0FEh
g5_12:  db 2, 208-8,3, 208+1,0FDh
g5_13:  db 3, 208-40,1, 208-24,1, 208+1,0FEh
g5_r:   db 4, 208-32,2, 208-24,2, 208-8,0FEh, 208+1,0FEh
        endif
        if J7B == 0             ; (round 7's: behind r5_rup)
g5_hud: db 3, 208+0,9, 208+8,0FDh, 208+16,0FAh                  ; (nine on the first 16 lines from 100,000 points on: msx/v9k/v9text.asm's two digit blocks)
g5_hub: db 2, 208+0,5, 208+8,0FBh
        endif
g5_bod: db 2, 208-8,4, 208+1,0FCh
        if J7B == 0
g5_dy:  db 2, 208-8,2, 208+1,0FEh
        endif
        endif                   ; (J8B)

r5_grh:                         ; (msx/thrower.asm grt_h, by r5_tab; in the rules' page, FAR18 at A000h) IX -> a grenade's bullet, in flight or
        ld a,(ix+0)             ; rolling: NZ, it ends. No belt on map 3 (no cell 8Ch), round 7's bridge has one; his punch's spark and sound as on map 4. The tick it
        cp GR_ROLL+1            ; lands, its roll of 17 ticks from the x before its move (msx/gren4.asm grd_go, by the copy that map 3 keeps:
        if J78                  ; J5_GX); from then on it is an object with gravity (obj_after $76AE):
        jp c,r7gr
        else
        jp c,X18_gr4_h-RS5_18
        endif
        cp GR_ROLL+18
        jr nz,r5gr1
        dec (ix+0)
        ld a,(XG_GX)
        ld (ix+2),a
        ld a,(ix+9)             ; (2 or -2)
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld hl,(XG_GX+1)
        add hl,de
        ld (ix+3),l
        ld (ix+4),h
r5gr1:  ld a,(ix+8)             ; a wall 5 px ahead, a line over its y (its list: $7AB2): its x kept, and it stands from now on
        or (ix+9)               ; (the bullet's y is the arcade's less 7)
        jr z,r5gr3
        ld de,5
        bit 7,(ix+9)
        jr z,r5gr2
        ld de,-5
r5gr2:  ld c,6
        call r5gp
        jr z,r5gr3
        ld a,(XG_GX)
        ld (ix+2),a
        ld hl,(XG_GX+1)
        ld (ix+3),l
        ld (ix+4),h
        xor a
        ld (ix+8),a
        ld (ix+9),a
r5gr3:
        if J7B                  ; the ground under it, and the bridge's belt, $8C: 2 px a tick with it ($788C), whether it rolls or stands:
        call r5gg               ; one that rolls to the left stays where it is (MAME n7s 1496)
        ld a,(ix+3)
        jr z,r5grb
        add a,c
        ld (ix+3),a
        jr nc,r5gra
        inc (ix+4)
r5gra:  or 1                    ; (NZ: ground)
r5grb:
        else
        ld de,4                 ; the ground under it: at x + 4, then at x + 2 ($1C32 spoils A1, its list's pointer)
        ld c,8
        call r5gp
        ld de,2
        call z,r5gp
        endif
        ld a,(ix+11)
        jr nz,r5gr5
        or a                    ; none: it falls, a quarter of its speed as it leaves the ground, 1 px a tick more, 7 at most
        jr nz,r5gr4
        sra (ix+9)
        rr (ix+8)
        sra (ix+9)
        rr (ix+8)
r5gr4:  cp 7
        jr nc,r5gr6
        inc (ix+11)
        jr r5gr6
r5gr5:  or a                    ; it lands again: on the cells' line (its y + 1, less what is over 8)
        jr z,r5gr6
        ld a,(ix+6)
        and 0F8h
        ld (ix+6),a
        ld (ix+11),0
r5gr6:  ld a,(ix+0)             ; its last tick: the next one is its end, where it is now (obj_1e $A672)
        cp GR_ROLL+1
        jr nz,r5gr7
        xor a
        ld (ix+8),a
        ld (ix+9),a
        ld (ix+10),a
        ld (ix+11),a
        if J7B
        call r5gg               ; (and the belt under it still takes it 2 px in the tick of its end: MAME n7s 1513)
        jr z,r5gr7
        ld (ix+9),c
        endif
r5gr7:
        if J78
r7gr:   ld hl,r_state           ; (om5) its hits. As he dies it blows up on him too (obj_step5 $562C asks for his state 4 alone: MAME n7d1 163): the
        ld a,(hl)               ; shared code, which leaves him alone in his state 6, sees state 2 meanwhile (no punch in it)
        cp 6
        jp nz,X18_gr4_h-RS5_18
        ld (hl),2
        call X18_gr4_h-RS5_18
        ld hl,r_state
        ld (hl),6               ; (the flags stay)
        ret
        else
        jp X18_gr4_h-RS5_18
        endif
        if J7B
r5gg:   ld de,4                 ; IX -> a grenade: Z, no ground under it; NZ, C = its belt's px a tick, 0 or 2. The list's probes at x + 4 and x - 4
        ld c,8                  ; ($7AB2: beside this round's edges no cell is 0, so that $1C32 leaves the list's pointer: it rolls 10 px
        call r5gp               ; past the bridge's end, MAME n7s 1658)
        ld de,-4
        call z,r5gp
        ld c,0
        ret z
        ld a,h                  ; (gnd_probe's word: the cell's bits 0-5 in its bits 1-6)
        and 07Eh
        cp 00Ch*2
        jr nz,r5gg1
        ld c,2
r5gg1:  or 1
        ret
        endif
r5gp:   ld l,(ix+6)             ; NZ: ground or a wall at its x + DE, its y + C
        ld h,(ix+7)
        ld b,0
        add hl,bc
        ex de,hl
        push bc
        ld c,(ix+3)
        ld b,(ix+4)
        add hl,bc
        pop bc
        call gnd_probe
        or a
        ret

r5_rul: call r5_rup             ; (nf4; FAR41's r4_set, at the set's load, the interrupts on or off) the page, then in its copy alone, so that
        ld hl,r5_ptc            ; the closed rounds keep the bytes that they run (tests/test_jy5.py):
        ld de,X10_pga_fx-RS5_10+4000h
        ld bc,3
        if J8B                  ; (ot4) on map 7 the lifts' two distances whole: the port's come out one short when the lift is to his right or over
        call r7_put             ; his feet (msx/lift_far.asm lf_dxn, lfr_ng: the borrow of the subtraction before), so that a cage took him at
        ld a,(st_map)           ; 16 px and 3 px, the arcade's within 15 and 2 (MAME n9u 3248: he falls past the raised cage)
        cp 7
        ret nz
        ld hl,r7_neg
        ld de,X29_lf_dxn-RS8_29+4000h
        ld bc,6
        call r7_put
        ld hl,r7_neg
        ld de,X29_lfr_ng-RS8_29C+4000h
        ld bc,6
r7_put:
        endif
        ld a,i
        push af
        di
        ld a,R4_RUL
        call M4W1
        pop af
        ret po
        ei
        ret
        if J8B
r7_neg: db 0AFh, 095h, 06Fh, 09Fh, 094h, 067h   ; (xor a, sub l, ld l,a, sbc a,a, sub h, ld h,a: HL less, exact)
        endif
r5_ptc: db 0, 0, 0              ; (nf6) a side probe on a solid in the air puts his x back, its whole part alone, as the arcade's: his fraction
                                ; goes on (MAME n5kr: half a pixel after the fall beside the last flight, his next knock-back from it)
r5_rup: include "v9rulp.inc"
        if J8B                  ; (ot4) what runs once a round
        include "v9g5ram.inc"
s8_rw:                          ; (oc4; r5_ram) a bar's top edge holds too ($2070: y - h <= y'), and it is the last line of the map row above those
        ld a,(cr_jk+1)          ; that msx/sdinit_far.asm sd_rows has marked: its bit there (MAME n8q 1251: a bomb bursts at (495, 655), the
        or a                    ; bar's corner)
        ret z
        ld b,a
        ld ix,PAL_RAM+SDR_OBJ
        ld de,1
s8r1:   push bc
        ld a,(ix+SO_KIND)
        cp 2
        jr nz,s8r2
        ld l,(ix+SO_Y)
        ld h,(ix+SO_Y+1)
        ld bc,-56-256
        add hl,bc
        srl h                   ; (row x 2)
        rr l
        srl h
        rr l
        srl h
        rr l
        res 0,l
        ld bc,PAL_RAM+SDR_MSK
        add hl,bc
        ld a,(hl)
        or e
        ld (hl),a
        inc hl
        ld a,(hl)
        or d
        ld (hl),a
s8r2:   ld bc,SO_LEN
        add ix,bc
        sla e
        rl d
        pop bc
        djnz s8r1
        ret
        include "v9g5so.inc"
        include "v9gate9.inc"   ; (ot4) round 9's gate
        endif
        if J7B
; --- (om4d, 2026-12-23) the crowd's gate, what it asks for once a tick or less: outside the rules' page, which is full to 3902h (msx/v9k/v9rul7.inc). The
; page's own routines are called there (- RS5_43)
g5_0e:  db 4, 208-24,3, 208+1,0FFh, 208+2,0FFh, 208+5,0FFh
g5_dy:  db 6, 208-32,2, 208-16,1, 208-8,1, 208+1,0FEh, 208+2,0FFh, 208+17,0FFh   ; (somebody dying, of whatever type)
g5_r:   db 7, 208-42,1, 208-32,2, 208-24,1, 208-16,1, 208-10,0FEh, 208-6,0FFh, 208+5,0FEh
g5_hud: db 3, 208+0,8, 208+8,0FEh, 208+16,0FAh                  ; (eight on the first 16 lines from 10,000 points on: msx/v9k/v9hud4q.asm, V9R7)
g5_hum: db 2, 208+0,1, 208+8,0FFh                               ; from a million points on HI's first digit has a block of its own
g5_hub: db 2, 208+0,5, 208+8,0FBh
g5_car: db 3, 208-24,2, 208-16,3, 208+1,0FBh
g5_1f:  db 2, 208-8,1, 208+1,0FFh
g5_17:  db 2, 208-40,1, 208+1,0FFh                              ; (all the way up it is 80 lines high)
g5_cov: db 4, 208-8,2, 208+0,1, 208+8,1, 208+40,0FCh            ; a flight's covering cells, by its grid's second row (a place is a byte: 47 at
g5_cvx: db 4, 208-8,0FEh, 208+0,0FFh, 208+8,0FFh, 208+40,4      ; most), and the same taken away
G5_CAR:    equ 295+41           ; the police car goes out of the window with the camera there (build/rom/v9p7.inc P4_CAR_X1)
G5_F0:     equ 929              ; the flights' x, 7 columns of 16 dots each, and their second row's two lines in GWORK + 48 (build/rom/T7_cov.inc
G5_F1:     equ 1440             ; M7_CX0, M7_CX1, M7_CVY; the camera never goes up or down here)
G5_FL0:    equ (384+16-256-36+96)/2
G5_AH:     equ 120              ; how far out of the right edge a turret or a spike counts already: it comes with the scroll, whoever stands there

; What stands on the window's lines beside the crowd, RoboCop and the explosions: a line's sixteen are for all of them (g5_base, before the sums)
g5_b7:  ld a,(ED_PH)            ; (ck7c) the boss there: nothing gives way then (msx/v9k/v9mach7.asm m7_end), so on every line there is room for his
        cp 2                    ; lob, a shot, and a trooper's explosion, wider than he was, before anybody else comes in
        jr c,g5bb
        ld hl,GWORK
        ld a,(hl)
        add a,G5_B5R
        ld (hl),a
g5bb:   ld a,(score)
        or a
        ld hl,g5_hum
        ld a,48
        call nz,g5_ev-RS5_43
        ld hl,(cam_x)           ; the police car
        ld de,256-G5_CAR
        add hl,de
        ld hl,g5_car
        ld de,479
        call nc,g5_put-RS5_43
        ld a,(sp_q+2*SPQ_LEN)   ; a window's second gunman to come (msx/enemies.asm rp_tick: 25 ticks after the first one's death into the field slots'
        ld b,a                  ; queue): he asks nobody, so that his place is kept from that death on. The round's three stand at y 303
        ld hl,rp_tab
        ld a,(hl)
        or a
        jr z,g5bc
        inc b
g5bc:   inc hl
        inc hl
        ld a,(hl)
        or a
        jr z,g5bd
        inc b
g5bd:   inc b
        jr g5bf
g5be:   push bc
        ld hl,g5_02-RS5_43
        ld de,303
        call g5_put-RS5_43
        pop bc
g5bf:   djnz g5be
        ld hl,g5_fix            ; the turrets and the spikes, by their records (msx/fighters.inc FF_ST: FFh gone), those that the scroll brings
        ld bc,G5_FIX*256+(FF_ST&255)
g5b6:   push bc
        ld b,FF_ST/256
        ld a,(bc)
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld c,(hl)
        inc hl
        push hl
        inc a
        jr z,g5b8
        ld hl,(cam_x)           ; from 8 px out of the left edge to G5_AH out of the right one
        ex de,hl
        or a
        sbc hl,de
        ld de,8-256
        add hl,de
        ld a,h
        or a
        jr z,g5b7
        dec a
        jr nz,g5b8
        bit 7,l
        jr nz,g5b8
g5b7:   ld e,c                  ; (all of them between y 256 and 511)
        ld d,1
        ld hl,g5_1f
        bit 7,e
        jr z,g5b9
        ld a,e
        cp 479&255
        jr nz,g5b9
        ld hl,g5_17
g5b9:   call g5_put-RS5_43
g5b8:   pop hl
        pop bc
        inc c
        djnz g5b6
        ld de,(G5_LO)           ; a stair flight between RoboCop and somebody on the ground, or one of them on it: whoever stands behind it is
        ld hl,(G5_HI)           ; hidden by its covering cells, sprites too (msx/v9k/v9mach7.asm m7_cov)
        call g5_fb
        ld (G5_FC),a
        or a
        ret z
        ld hl,g5_cov
        ld a,G5_FL0
        jp g5_ev-RS5_43
g5_fix: dw 535                  ; x, y less 256, by the records (msx/v9k/v9mach7.asm m7_fit)
        db 383-256
        dw 439
        db 351-256
        dw 583
        db 383-256
        dw 727
        db 479-256
        dw 743
        db 479-256
        dw 759
        db 479-256
        dw 1031
        db 335-256
        dw 1095
        db 335-256
        dw 1159
        db 335-256
        dw 1383
        db 335-256
        dw 1431
        db 335-256
        dw 1479
        db 335-256
        dw 1543
        db 335-256
G5_FIX:    equ 13
        if ($-g5_fix != 3*G5_FIX) | (RP_N != 2) | ((FF_ST+G5_FIX-1)/256 != FF_ST/256) | (264+G5_AH != 384)
        error "msx/v9k/v9gate5.asm: the turrets' table, RP_N, FF_ST across a page, or G5_AH"
        endif

g5_iv:  push hl                 ; IY -> one on the ground: the two ends as far as his x (HL, DE kept)
        ld c,(iy+en_x-en_on)
        ld b,(iy+en_x-en_on+1)
        ld hl,(G5_LO)
        or a
        sbc hl,bc
        jr c,g5i1
        ld (G5_LO),bc
g5i1:   ld hl,(G5_HI)
        or a
        sbc hl,bc
        jr nc,g5i2
        ld (G5_HI),bc
g5i2:   pop hl
        ret
g5_fb:  push de                 ; DE = the left end, HL = the right one: A = the flights that lie between them, 16 px about each: bit 0 the first, bit 1 the
        ld de,16-G5_F1          ; second (BC kept)
        ld a,3
        add hl,de
        jr c,g5f1
        ld de,G5_F1-G5_F0
        add hl,de
        ld a,1
        jr c,g5f1
        xor a
g5f1:   pop hl
        ld de,-G5_F0-112-16     ; (no brackets: tools/v9k/nf4/p0list.py reads those as an address)
        add hl,de
        ret nc
        and 2
        ld de,G5_F0-G5_F1
        add hl,de
        ret nc
        xor a
        ret
g5_nw:  ld hl,(G5_FC)           ; IX -> his record who is asked, (G5_PX) his place: a flight on his way to RoboCop, not counted yet, counts with him.
        ld a,h                  ; (He for whom one was counted before has come: it stays)
        or l
        ld l,a
        ld h,0
        ld (G5_FC),hl
        ld a,(ix+9)             ; up high nobody meets one
        dec a
        ret nz
        bit 7,(ix+8)
        ret z
        ld hl,(G5_PX)
        ld a,h
        inc a
        jr nz,g5w5
        ld l,(ix+6)
        ld h,(ix+7)
g5w5:   ld b,h
        ld c,l                  ; BC = his x
        ld hl,(G5_LO)
        or a
        sbc hl,bc
        add hl,bc
        jr c,g5w6
        ld h,b
        ld l,c
g5w6:   ex de,hl
        ld hl,(G5_HI)
        or a
        sbc hl,bc
        add hl,bc
        jr nc,g5w7
        ld h,b
        ld l,c
g5w7:   call g5_fb
        ld hl,G5_FC
        ld b,a
        ld a,(hl)
        cpl
        and b
        ret z
        inc hl
        ld (hl),a
        ld hl,g5_cov
        jr g5_nc
g5_nx:  ld a,(G5_FN)            ; he is refused: what was counted for him goes
        or a
        ret z
        xor a
        ld (G5_FN),a
        ld hl,g5_cvx
g5_nc:  ld a,(G5_L)             ; the rows at HL into the sums, by the flights' first line
        push af
        ld a,G5_FL0
        ld (G5_L),a
        ld a,1
        ld (G5_MD),a
        call g5_rows-RS5_43
        pop af
        ld (G5_L),a
        ret
        if G5_FN != G5_FC+1
        error "msx/v9k/v9gate5.asm: G5_FN is not behind G5_FC"
        endif
        endif

; --- (nf4) the rules' page (msx/v9k/v9rul5.inc): page 0 on segment R4_RUL in round 5's ticks, as msx/v9k/v9gate4.asm t4_img has it in
; round 4's. The V9990's interrupt needs the picture's page 0: it goes by t4_iq meanwhile
t5_img:
t5_o:   org T5_AT
t5_s:
t4_15:  di
        ld a,R4_RUL
        out (0FCh),a
        ld hl,t4_iq
        ld (T4_OP),hl
        ei
        ret
t4_09:  di
        ld a,R4_SEG
        out (0FCh),a
        ld hl,V9R_AT+6
        ld (T4_OP),hl
        ei
        ret
        include "v9rult.inc"    ; t4_iq, t4_t0, t4_ti, t4_to, t4_cp, t4_w, t4_pi
t5_ec:  call t4_09              ; (clear_far2's call, by j5_hook: a tick's) the stage's clear with the picture's page 0: the jingle's event puts
        call ed_clr             ; STAGE CLEAR into the picture's HUD call there (msx/far2.asm ecl_v9, msx/v9k/v9text.asm sc_arm)
        jp t4_15
t5_e:
        org t5_o+(t5_e-t5_s)
t5_ime:
        if (t4_15 != T5_15) | (t4_09 != T5_09)
        error "msx/v9k/v9rul5.inc: T5_15 or T5_09 is not t5_img's"
        endif
        if t5_e > en_prep
        error "msx/v9k/v9gate5.asm: t5_img past the sprite budget's room"
        endif
        if (G_V9 < 3FC0h) | (XS_BB+XS_N2B*SL_LEN > 100h)
        error "msx/v9k/v9gate5.asm: t4_t0 misses the gate's bytes or the crowd's second run"
        endif

; --- map 3's code in page 1's RAM copy (the turbo R's: msx/turbor.asm code_to_ram), in robo_sprites' room, where map 4's j4_img
; stands in round 4 (the two are never in together): rs_s8 .. en_emit, never run in this edition
J5_AT:     equ rs_s8
j5_img:                         ; (position-independent but for its calls of fixed code)
        if J78
        if J7B
j7i_yw: ld a,(en_air)           ; (first: msx/far6.asm tm_y calls J4_YW, this place; en_ywin by the list) the bridge's belt (y 416, the cells $8C
        or a                    ; of x 1056-1439: obj_after $788C, msx/v9k/v9gate4.asm j4i_yw): whatever stands on it goes 2 px a tick with
        jr nz,j7w9              ; it, alive or dying, its landing tick too. The first probe, x + 9, decides: the floor goes on past both ends
                                ; (MAME n7q 571: the thrower stops at 1432). HL = en_y
        ld hl,(en_y)
        ld de,-415
        add hl,de
        ld a,h
        or l
        jr nz,j7w9
        ld hl,(en_x)
        ld de,0-(1056-9)
        add hl,de
        ld de,1440-1056
        or a
        sbc hl,de
        jr nc,j7w9
        ld hl,(en_x)
        inc hl
        inc hl
        ld (en_x),hl
j7w9:   ld hl,(en_y)
        ret
        endif
j5i_sp: ld a,XG_HB              ; (g_spw's jump) the spawner (the robots' tick comes after the crowd's: msx/drumvdp.asm bk_tick_d)
        ld hl,r5_spw-RS5_43
        jp fx_far
j5i_pk:                         ; (tk_pk) his shots: before the objects' ticks, as his task before task_19
        else
j5i_sp: ld a,FAR43_BANK         ; (g_spw's jump) the spawner; then the slabs' and the clamps' ticks, before the crowd's: the arcade's
        ld hl,r5_spw-RS5_43     ; are made where few are alive, so that most of them are among the first (MAME n5n 2498: the
        call fx_far             ; clamp takes the shot, not the runner in front of it). Where one is not, it leaves the shot
        ld a,FAR17_BANK         ; to the man whose turn is the earlier one there (hw63s: msx/far6.asm t5_ask)
        ld hl,X17_x_sb_tick-RS5_17
        jp fx_far
j5i_pk: ld a,(CL_P)             ; (tk_pk) the clamps' push (its end), then his shots: before the objects' ticks, as his task before task_19
        or a
        call nz,J5_CP
        endif
        ld hl,pk_f              ; (nf8) a spent shot's spark stands at the shot's place, not a step on (msx/enemies.asm sk_put's CBh is for
        res 3,(hl)              ; the rounds whose hits are tested before the shots move)
        bit 6,(hl)              ; (hw63p) a shot spent in the last tick: the arcade's spark is upside down when it flew up or up to the right
        jr z,j5k3               ; (shot_spark $1146A: its flips by the direction, $114C2: 0-3), and so this picture's: bit 5, which msx/v9k/v9r5.asm
        ld a,(sk_c)             ; m4_spk reads. Weapon 0's code is the aim (0 up, 1 up to the right), weapon 1's 16 + the direction
        cp 2
        jr c,j5k2
        sub 16
        cp 4
        jr nc,j5k3
j5k2:   set 5,(hl)
j5k3:   call pk_tick            ; his shots move before the objects' ticks, as task_0d before task_19, and not after them
        call shots_move         ; (msx/v9k/v9gate4.asm j4i_pk)
        ld a,XG_TB              ; weapon 3's (msx/solids.asm x_sd_tick leaves it there)
        ld hl,w3_4
        jp fx_far
j5i_lf: ld a,XG_HB              ; (tk_lf) the explosions a tick on, before the tick's makers; then the lifts
        ld hl,ex5_step-RS5_43
        call fx_far
        if J8B
        jp g8_lf0-RS5_43        ; (msx/v9k/v9gate8.inc, in the rules' page)
        else
        jp lift_w
        endif
j5i_xs: ld hl,XG_A              ; (eux4j) the crowd slots 8-25, each in its turn: the arcade's objects after the first two. A free one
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
        ld hl,XG_C
j5x7:   ld (xs_ptr),hl
        ld (cur_slot),a
        cp XS_S+XG_NT
        jr nz,j5x1
        ld a,XS_S+16            ; the three groups back, in the other order
j5x8:   push af
        call J5_HS
        pop af
        sub 8
        jr nz,j5x8
j5x9:   jp rp_tick
j5i_hs: rrca                    ; A = 8, 16 or 24: sh_hit's bytes change places with that group's
        rrca
        rrca
        ld c,a
        add a,a
        add a,c
        add a,(XG_HIT-NSHOTS)&255
        ld l,a
        ld h,XG_HIT/256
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
        if ((XG_HIT-NSHOTS)/256 != (XG_HIT+3*NSHOTS-1)/256) | (NSHOTS-3) | (XS_S-8) | (XG_NT > 24)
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
        if J78
        jp c,J7_MV
        else
        jp c,eb_move
        endif
        ld a,(ix+13)
        dec a
        jr nz,j5g1
        ld (ix+10),48
j5g1:   ld a,(ix+2)             ; (its x before the move, for the tick it lands: r5_grh)
        ld l,(ix+3)
        ld h,(ix+4)
        ld (XG_GX),a
        ld (XG_GX+1),hl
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
        if J8B
j7i_g7: add hl,bc               ; (ot4; gpb_x on map 7: r5_on puts the way here at J5_GP) HL = x, BC = -256, DE = y, which this may change: the blocks of
        ld a,h                  ; $2008C beside the shaft's (x 256-511). H = 0: the shaft's own
        or a
        ret z
        ld a,d
        cp 2
        ld a,h
        jr c,j7g71
        inc a                   ; under the top row (y 512-1791) the blocks at x 0 and 512 are the shaft's of y 1280 (block 2), from y 1536 on
        cp 3                    ; its last one's (block 1); none from x 768 on
        ld h,a
        ret nc
        ld h,0
        ld a,d
        cp 6
        ret nc
        ld d,5
        ret
j7g71:  inc a                   ; the top row: x 0 and 1024 have the map's block at 512 and 768
        jr nz,j7g72
        ld h,1
        ret
j7g72:  cp 4
        ret nz
        dec h
        ret
        endif
j5_end:
; --- and the rest, in the room of the MSX2 edition's sprite budget, where round 4's gate has its loops (msx/v9k/v9gate4.asm G4_AT)
J6_AT:     equ sw_plan_go
j6_img:                         ; (behind j5_img: r5_on's second ldir)
        if J8B
j5i_gp: add hl,bc               ; (gpb_x) the blocks of the ground west and east of the picture's two, x 0-255 and 768-1023, are the same as those
        ld a,h                  ; ($2008C: 7 7 8 8, 5 5 6 6, 3 3 4 4, 1 1 2 2; no block from 1024 on)
        jr nc,j5gp
        cp 2
        ret nz
        dec h                   ; (1; the image fills its room but for four bytes: an INVULN build stands 2 bytes later)
        ret
j5gp:   ld h,0
        ret
j8i_pg: ld a,(r_f236)           ; (pgg_j) his ground: nothing at all while he rides a lift ($188BA: $FFB236 bit 4), also at its top, where the shaft's
        bit 4,a                 ; cells hold nobody (he fell and was caught again every second tick there, and lost those ticks' keys)
        ret nz
        jp X10_pg_ground_x-RS5_10
; (msx/ramx.asm x_sd_in) the ground box of an object of the arcade's own, a bar $11, holds its edges on all four sides ($20B4-$20E8: x - w <= x' <= x + w,
; y - h <= y' <= y + h); a crate's, one of the solids', neither its right one nor its top ($1CC6, $1CE6). (MAME n8q 87: a thrower who dies in the air comes
; to rest on the bar at 503, a probe of his at 511)
j8i_sx: add a,a                 ; A = w: E = 2 w, or a bar's 2 w + 1; A = L
        ld e,a
        bit 1,(ix+SO_KIND)      ; (kind 2, a bar; no kind 3 on this map)
        ld a,l
        ret z
        inc e
        ret
j8i_sy: bit 1,(ix+SO_KIND)      ; HL = y' - (y - h), a bar's 0 good too: one less, A = H, its flags
        jr z,j8sy1
        ld a,h
        or l
        ret z
j8sy1:  dec hl
        ld a,h
        or a
        ret
j8i_mv: ld a,(en_dead)          ; (em_f2) a body that lies falls when its ground goes ($76AE runs for everybody): a bar broken under it (MAME n8q 115)
        or a
        ld a,(st_flags)
        ret z
        pop hl
        ld a,(en_air)
        or a
        jp nz,em_ph
        call o1_phys            ; (it lay: its script goes on as on the ground, with no speed across: MAME n8q 116)
        xor a
        ld (en_air),a
        jp en_ywin
        endif
        if J7B
j5i_gp: add hl,bc               ; (gpb_x) the street goes on past both ends of the map: the ground's blocks there, x 0-255 and 1792-2047,
        ld a,h                  ; are the first column's ($1C32's block 1: tools/ground.py probe; no block from 2048 on)
        jr nc,j5gp
        cp 6
        ret nz
j5gp:   ld h,0
        ret
j7i_pa: call X10_pg_aim_x-RS5_10        ; (pga_j) his aim and his step on the ground, then the belt under him: player_move's end ($18308: x += $18374[cell
        ld a,(r_gnd)            ; & 15], the cell $8C + 1), whether he walks or stands; no $8D on the map (msx/v9k/v9gate4.asm j4i_pa)
        cp 08Ch
        ret nz
        ld hl,(rx)
        inc hl
        ld (rx),hl
        ret
        endif
        if J78 == 0
j5i_gp: add hl,bc               ; (gpb_x) the map's ground west of its first column (x 256) is that column's ($1C32's block 0 of the rows
        ld a,h                  ; 512-1023: whoever walks in from the left, or lies there, stands); and (nf6) east of its last (x 1792) the
        jr c,j5gp               ; roof's block again ($1C32's block 12, the same as block 9): the crane's operator lies there (MAME n5n: at
        ld hl,0                 ; 1811, 479), his bullets end there
        ret
j5gp:   cp 6
        ret c
        ld h,5
        ret
        endif
j5i_sg: ld (r_walk2),a          ; (nf6; sg_w2) his state 0's set-up ($17EC0) clears the shot's count too ($FFB24A): after a knock with a shot
        ld (r_24a),a            ; under way his next press counts at once (MAME n5kr 3888: his fist on the crane's cab). A = 0
        ret
; (nf6) From the crane's death on the arcade's $FF8FB9 bit 0 is clear, here t_run (msx/crane.asm cr_life): the clock stands, and with it no
; enemy's shot is made (proj_spawn $6FB2), no grenade (FUN_A5CE), and nothing costs him energy or makes him flash (player_loss $735E)
j5i_fg: ld a,(t_run)            ; (ebf_p) A = 3, no shot; else the boss's phase
        or a
        if J8B                  ; (oc4) nor with the arcade's 20 places taken, his robots' bombs among them (MAME n8q 1422)
        jr z,j8fg1
        push hl
        push de
        push bc
        call X27_dbm_ct6-RS8_27B
        pop bc
        pop de
        pop hl
        jr nc,j8fg1
        ld a,(ED_PH)
        ret
j8fg1:
        else
        ld a,(ED_PH)
        ret nz
        endif
        ld a,3
        ret
j5i_lo: ld a,(t_run)            ; (rl_i) A not 0, no loss: the clock stands, or a new life's ticks
        dec a
        ret nz
        ld a,(r_invul)
        ret
j5i_kh: ld a,(r_state)          ; (robo_hit, every tick) from his state 2 on the byte of his ground ($FFB255) is the state's own: 9, the
        cp 2                    ; knock's speed ($17F06), the struggle's ticks, 0 a new life's. Kept, a stair's cell he jumped from ($89:
        jr c,j5kh1              ; no fall there, $188BA) held him in the air after a knock, for good (nf4's clear course, tick 1021)
        ld a,9
        ld (r_gnd),a
        if J78
j5kh1:
        else
j5kh1:  ld a,(CL_G)             ; held by the clamps he is not knocked: the knock waits for his release ($18184: the grip first)
        or a
        ret nz
        endif
        jp X10_x_kb_hit-RS5_10  ; (in the rules' page)
j5i_gs: push af                 ; (gr_spawn) the thrower goes on as if it had left his hand (C), without a sound
        ld a,(t_run)
        or a
        jr z,j5gs1
        push hl
        ld ix,eb_tab
        jp X5_GS+6
j5gs1:  pop af
        scf
        ret
j5i_ws: ld a,(r_state)          ; (ew_s) A = 0, they run: through the stage's end too (MAME n5y, n5z, n5f: the hostage and her taker walk, the
        sub 5                   ; thrower throws nothing, to the round's last tick); else his gun's draw holds them as ever
        ret z
        ld a,(r_seq)
        ret
j5i_p2: ld a,c                  ; (op_p2) after the first landing probe, x + 9 (C its ground, DE = y + 1): enough? Any ground; for a
        or a                    ; gunman, and for a $01 that falls through the floors, the street (bit 1)
        jr z,j5p1
        cp 2
        jr nc,j5p0
        ld a,(en_type)
        cp 002h
        if J78
        jr z,j5p4               ; (a cell that is not $81 does not hold him: its call has left A1 alone, so x and x - 9 come next: MAME n7n,
        else                    ; the crates' street at x 935, cells $86 and $87)
        jr z,j5p1
        endif
        ld a,(en_var)
        rla
        if J8B
        jr c,j5p4               ; (oc4: a thug shot on a floor is that gunman in the arcade: the same)
        else
        jr c,j5p1
        endif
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
        if J8B
j5p2:   ld a,d                  ; H = x + 9's block; the rows' blocks (y 256-1279) end at x 1024
j8p2b:  dec a                   ; (ot4: map 7's, y 512-1791, end at x 768: r5_on writes its own four bytes here)
        ld b,4
        cp b
        jr nc,j5p4
        else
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
        endif
j5p3:   ld a,h
        cp b
        if J8B                  ; (oc4) what stands behind the last one there is 0 more often than not: its place has had nobody yet (MAME n8q
        ld a,0                  ; 379: 511 holds a body on the bar at 503; six runs: 0 in 863 ticks of somebody's fall, 1 in 438, 3 in 234)
        else
        ld a,1
        endif
        ret c
j5p4:   xor a
        call oph_at
        ld a,256-9
        ret
        if J78 == 0
; --- (hw61) the clamps' push (CL_P: $FFB3C8, a signed byte in px, from the objects' last turn; it lives one tick) stands in his move, as the
; arcade's: before the view's edges, the probes of the ground and his shot. It takes the place of one step of his, by his state:
; - 0, on the ground: the walk's ($182D4). On the round's gun draw he has no move, and no push either ($17C24);
; - 1, in the air: the jump's own 1.5 px alone ($18DDE, $FFB256). The steering ($FFB25A) stays: with the stick against a closing clamp he
;   goes back with it by half a pixel a tick. Up to test ROM 60 the push took both, once his tick was over: 3 px on, 4 px back;
; - 4, hit: the knock's 2.25 px ($183DE). Its slowing stays; it lasts until the pair takes him (MAME: tools/v9k/hw61c/cl_lab.lua);
; - 2 and 3, still at a hostage's death or caught ($1832C): he has no step, the push alone moves him
j5i_ax: ld a,(CL_P)             ; (sa_ax) HL = the steering
        or a
        jp z,cr_airx
        ld de,(r_push)
        push de
        ld d,a
        ld e,0
        ld (r_push),de
        call cr_airx
        pop de
        ld (r_push),de
        ret
j5i_pa: call X10_pg_aim_x-RS5_10        ; (pga_j) his aim and his step on the ground
j5i_c0: ld a,(CL_P)             ; his x = the tick's first + the push, if there is one; the fraction stays
        or a
        ret z
        ld l,a
        rla
        sbc a,a
        ld h,a
        ld de,(r_lastx)
        add hl,de
        ld (rx),hl
        ret
j5i_kt: ld a,(CL_P)             ; (st_knock; FAR10 at A000h) the knock's tick: its edges, its wall and its end see the place that he comes to,
        or a                    ; so that the push goes before it. Its first tick notes his place and his side: there after it
        jp z,kb_tick
        ld a,(r_f237)
        rla
        jr nc,j5kt1
        call J5_KD
        jp kb_tick
j5kt1:  call kb_tick
        call J5_KD
        jp r_clamp
j5i_kd: ld a,(CL_P)             ; his x + the push, less the 2.25 px that the tick gives him
        ld d,a
        ld e,0
        ld hl,-0240h
        ld a,(r_kdir)
        cp 2
        jr z,j5kd1
        ld hl,0240h
j5kd1:  add hl,de
        ex de,hl
        jp add_rx
j5i_cp: ld a,(r_state)          ; (j5i_pk: his tick is over and there was a push) the two states with no step; then it is spent
        sub 2
        cp 2
        jr nc,j5cp1
        call J5_C0
        call r_clamp
j5cp1:  xor a
        ld (CL_P),a
        ret
        endif
; --- the camera's locks as the arcade's: task_06 ($4170) sets them in every tick, also in one with no step, on the camera before its
; step: to the right, where the block that its step would bring in is empty (and the step ends at the 16-px line before it), to the
; left, down and up alike; with them task_03's grid at his place before the tick's move. player_camera reads them in the same tick.
; FAR2's way (msx/vscroll_far.asm cl_grid in the decision, cx_block and cy_block at a step alone) is a tick early at the grid's
; edges (the view rests 2 px short: MAME n5u 2061) and begins a climb two ticks early where the block above is empty (n5u 2834)
j5i_ca: push ix                 ; (cva_j: FAR2 at A000h)
        call X2_cl_ent-RS5_2    ; IX -> the map's blocks (nf4: the rules' page)
        xor a
        ld (cam_lk),a
        ld a,(cam_step)
        or a
        jp m,J5_C2              ; (to the left: that alone)
        call J5_CX
        inc c
        call X2_cb_rows-RS5_2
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
        call X2_cb_rows-RS5_2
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
j5c8:   call X2_x_camv_apply-RS5_2      ; the step
        call X2_cl_grid-RS5_2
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
        call X2_cb_used-RS5_2
        pop hl
        ret z
        ld de,255
        add hl,de
        ld c,h
        jp X2_cb_used-RS5_2
j5i_cd: push ix                 ; (cvd_j) the decision, with those locks (and whoever else sets one: msx/crane.asm)
        ld a,(cam_blk)
        ld (cam_lk),a
        call X2_cxd_lk-RS5_2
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
; (nf5) task_17 runs after the objects' task: a bullet that one of them has just made has its whole tick in the same one, its move, the ground and his
; body, not its move alone. From an arm's length it hits him at once (MAME n5q 299, 535 to 544: it came a tick late here, or he had stepped out of it)
        if J78
j5i_fm: ld a,XG_HB              ; (ebf_m) IX -> it, kept: at its own speed,
        ld hl,j7_sp
        call fx_far
        ld a,(ix+0)             ; (the boss's lob falls from its first move on)
        cp 7
        jr z,j5fm1
        call eb_move
        jr j5fm2
j5fm1:  call J7_MV
j5fm2:
        else
j5i_fm: call eb_move            ; (ebf_m) IX -> it, kept
        endif
        ld a,(ix+0)
        cp GR_FLY
        ret nc                  ; (a grenade is an object, with a turn of its own)
        if J8B
        ld hl,J8_NS             ; (oc4: one more of the arcade's 20)
        inc (hl)
        endif
        push ix
        if J78
        ld a,1                  ; (om5: J5_F3 ends through eb_update's end, where the robots' bombs have their tick: not now)
        ld (J7_NB),a
        call J5_F3
        xor a
        ld (J7_NB),a
        else
        call J5_F3
        endif
        pop ix
        ret
j5i_f3: ld bc,0100h             ; (eb_update's way for the last of the table: ebu9 takes BC back, its count over)
        push bc
        if J78
j7i_gn: ld a,(ix+0)             ; (ebu_gr) a shot's ground: the cells $81 and the crates end it ($72E4), not the steps $86 and $87 nor the
        cp 6                    ; belt, and nothing ends a flame ($72EA)
        jp z,ebu3
        cp 7
        jr nz,j7gn1
        ld e,(ix+6)             ; the boss's lob: it is gone, an explosion in its place ($72F6)
        ld d,(ix+7)
        ld l,(ix+3)
        ld h,(ix+4)
        push hl
        push de
        call gnd_probe
        pop de
        pop hl
        cp 3
        jp nz,ebu3
        call ex_spawn
        if J8B                  ; (oc4) this one touches him too ($7306: its +$27 is 2): s8_bl
        jr nc,j8gn1
        inc hl                  ; (HL at the last byte written)
        ld (hl),1
j8gn1:
        endif
        ld a,025h
        call sfx
        jp ebu_gone
j7gn1:
        endif
        ld l,(ix+6)
        ld h,(ix+7)
        jp ebu_v
        if J78
j7i_mv: cp 7                    ; (J5_GR) the boss's lob: 0.25 a tick downwards before its move, 7 at most ($7578)
        jr nz,j7mv1
        ld l,(ix+10)
        ld h,(ix+11)
        ld de,64
        add hl,de
        bit 7,h
        jr nz,j7mv2
        ld a,h
        cp 7
        jr c,j7mv2
        ld hl,0700h
j7mv2:  ld (ix+10),l
        ld (ix+11),h
        jp eb_move
j7mv1:  cp 6                    ; a flame's age, + 1 a tick: 16, gone before its move ($71E2)
        jp nz,eb_move
        inc (ix+14)
        ld a,(ix+14)
        cp 16
        jp c,eb_move
        pop hl                  ; (not back to eb_update's test)
        jp ebu_gone
j7i_sk: ld a,(ix+0)             ; (ebu3) A = 6, no test against his body: a flame that has hit him once goes on through him (the HuC6280 sets
        cp 6                    ; its +$27 bit 0 in the place of the others' spark, $2261). As he dies they hit him too (MAME n7d5 1680)
        jr nz,j7sk1
        bit 0,(ix+15)
        ret nz
j7sk1:  sub 7
        ret nz
        pop hl                  ; the lob's box is its own ($24DA, $2592): (0, 0, 2, 2) in every direction
        call robo_body
        ld hl,J7_B7
        jp ebu4
j7i_b7: db 0,0,2,2
j7i_ht: ld e,(ix+0)             ; (ebu_ht) a hit: its type; a flame takes no spark
        ld a,e
        cp 6
        ret nz
        ld (ix+12),0
        ld (ix+15),1
        ret
; whether the shots move in this tick (eb_update's first): not while he draws his gun, nor while he puts it away at the round's end, 64
; ticks ($9A12, $17D00's 16 steps of 4; MAME n7n 2271-2334): then they go on, the bombs of the robots that work on there. r_seq itself
; stays 2 to the round's end (msx/far2.asm st_end_go), as every map's
; In a new life's first tick nothing is left in the air (j7_new)
j7i_qs:
        if J8B                  ; (oc4) the arcade's table of 20 as this tick's objects find it: counted before a shot moves (task_17 is after them)
        call X27_dbm_cn6-RS8_27B
        endif
        ld a,(r_invul)
        cp INVUL                ; (set in this tick, msx/cold_far.asm sd_life; one less in the next)
        jr nz,j7qs0
        ld a,XG_HB
        ld hl,j7_new
        call fx_far
j7qs0:  ld a,(r_state)
        cp 5
        ld a,(r_seq)
        jr nz,j7qs1
        ld hl,(clr_vt)
        ld de,130               ; (VBLs from the silence: the voice's, 132, comes in the same tick, after them)
        sbc hl,de               ; (no carry from the CP: equal)
        jr c,j7qs1
        xor a
j7qs1:  ld (J7_SQ),a
        ret
; (ebf3, om4s) a shot's sound, unless the last one asked for is the same and still waits for its blank (msx/isr.asm sfx): the six gunmen at their
; windows fire in one tick, the slot plays the last of them alone, and at some distances of the two video chips a blank takes one request
; (msx/sound.asm pv_q): what was asked for behind them came up to 0.11 s late
j7i_sf: push af
        ld hl,(sfx_qh)          ; L the first that waits, H the place behind the last
        ld a,h
        cp l
        jr z,j7sf1
        dec a
        and 7
        ld l,a
        ld h,0
        ld de,sfx_qb
        add hl,de
        pop af
        cp (hl)
        jp nz,sfx
        ret
j7sf1:  pop af
        jp sfx
; (sfx, om4s) a trooper asks for his shot's sound himself (msx/far10.asm o8_shot, rounds 4 and 5's too), beside the bullet's own request (eb_fire's, type
; 2's): twice for every shot, and once for one from out of the view, whose bullet is not born. The arcade asks with the bullet alone ($70B4)
        if J7B
j7i_tq: push af
        cp 010h
        jr z,j7tq1
        push bc                 ; (sfx's next two)
        push hl
        jp sfx+3
j7tq1:  pop af
        ret
        endif
        endif
j6_end:
J5_GP:     equ J6_AT+j5i_gp-j6_img
J5_P2:     equ J6_AT+j5i_p2-j6_img
J5_SG:     equ J6_AT+j5i_sg-j6_img
J5_FG:     equ J6_AT+j5i_fg-j6_img
J5_LO:     equ J6_AT+j5i_lo-j6_img
J5_FM:     equ J6_AT+j5i_fm-j6_img
J5_F3:     equ J6_AT+j5i_f3-j6_img
J5_GS:     equ J6_AT+j5i_gs-j6_img
J5_KH:     equ J6_AT+j5i_kh-j6_img
J5_WS:     equ J6_AT+j5i_ws-j6_img
J5_OW:     equ J6_AT+j5i_ow-j6_img
        if J8B
J8_PG:     equ J6_AT+j8i_pg-j6_img
J8_SX:     equ J6_AT+j8i_sx-j6_img
J8_SY:     equ J6_AT+j8i_sy-j6_img
J8_MV:     equ J6_AT+j8i_mv-j6_img
        endif
        if J78
        if J7B
J7_PA:     equ J6_AT+j7i_pa-j6_img
J7_TQ:     equ J6_AT+j7i_tq-j6_img
        endif
J7_GN:     equ J6_AT+j7i_gn-j6_img
J7_MV:     equ J6_AT+j7i_mv-j6_img
J7_SK:     equ J6_AT+j7i_sk-j6_img
J7_HT:     equ J6_AT+j7i_ht-j6_img
J7_B7:     equ J6_AT+j7i_b7-j6_img
J7_QS:     equ J6_AT+j7i_qs-j6_img
J7_SF:     equ J6_AT+j7i_sf-j6_img
        else
J5_CP:     equ J6_AT+j5i_cp-j6_img
J5_AX:     equ J6_AT+j5i_ax-j6_img
J5_PA:     equ J6_AT+j5i_pa-j6_img
J5_C0:     equ J6_AT+j5i_c0-j6_img
J5_KT:     equ J6_AT+j5i_kt-j6_img
J5_KD:     equ J6_AT+j5i_kd-j6_img
        endif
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
        if J8B
J7_G7:     equ J5_AT+j7i_g7-j5_img
        endif
        if J5_AT+j5_end-j5_img > en_emit
        error "msx/v9k/v9gate5.asm: j5_img past robo_sprites' room"
        endif
        if J6_AT+j6_end-j6_img > T5_AT
        error "msx/v9k/v9gate5.asm: j6_img meets t5_img"
        endif

        if J78
; a shot whose speed is not 22: the sniper's and the boss's cannon 64, the turrets' 16 (obj_muzzle's records), from its first move on: its
; maker writes the speed only after eb_fire (msx/far10.asm of_shot, msx/pjfire.inc). Here, in this bank: J5_FM's far call, IX -> it
j7_sp:  ld a,(ix+0)
        ld b,4
        cp 5
        if J8B                  ; (oc4) a turret's: they hang at y 543 and lower down; $2C's shells, the same type, start over y 496 and go at
        jr nz,j7sp0             ; 22, as eb_fire has them
        ld a,(ix+7)
        cp 2
        jr nc,j7sp1
        cp 1                    ; (ot4) map 7: on the top row five turrets hang at y 383, their shells start at 380 to 387, $25's at 406 to 448
        ret nz                  ; (and none over y 256)
        ld a,(st_map)
        cp 7
        ret nz
        ld a,(ix+6)
        cp 396-256
        ret nc
        jr j7sp1
j7sp0:
        else
        jr z,j7sp1
        endif
        ld b,6
        cp 3
        jr z,j7sp1
        cp 8
        jr z,j7sp1
        cp 7                    ; (om5) the boss's lob, 24 in its two directions: 13, up to the right, or 11 ($C162)
        ret nz
        ld de,19*24
        ld a,(ix+1)
        cp 12
        jr nc,j7sp2
        ld de,-19*24
j7sp2:  ld (ix+8),e
        ld (ix+9),d
        ld (ix+10),(65536-59*24)&255
        ld (ix+11),(65536-59*24)/256
        ret
j7sp1:  ld a,(ix+1)
        add a,a
        ld e,a
        ld d,0
        ld hl,j7_un
        add hl,de
        ld a,(hl)
        call j7_sx
        ld (ix+8),e
        ld (ix+9),d
        inc hl
        ld a,(hl)
        call j7_sx
        ld (ix+10),e
        ld (ix+11),d
        ret
j7_sx:  ld e,a                  ; DE = A (signed) << B
        rla
        sbc a,a
        ld d,a
        ld c,b
j7sx1:  sla e
        rl d
        dec c
        jr nz,j7sx1
        ret
j7_un:  db 48,0, 45,24, 34,45, 24,59, 0,64, -19,59, -34,45, -45,24         ; $70D2's units by direction (msx/pjfire.inc pj_units)
        db -48,0, -45,-24, -34,-45, -19,-59, 0,-64, 19,-59, 34,-45, 45,-24
; a new life: every shot, grenade and bomb gone (player_restart $3D78: objs_end_clear $5EFE's $1E, proj_clear $2940; MAME n7d1 167, n7d4 1615)
j7_new: ld hl,eb_tab
        ld de,EB_LEN
        ld b,EB_N
j7nw1:  ld (hl),0
        add hl,de
        djnz j7nw1
        if J8B                  ; (ot4) and round 9's missiles $26 (MAME n9d5: none left in the new life)
        ld a,(st_map)
        cp 7
        jr nz,j7nw3
        ld hl,tc_slot+64        ; msx/ed25.asm's M26, its M26_N slots of M26_LEN bytes, 0 free (tests/test_ot4.py holds them together)
        ld de,20
        ld b,3
j7nw2:  ld (hl),0
        add hl,de
        djnz j7nw2
j7nw3:
        endif
        ld a,FAR27_BANK
        ld hl,dbm_clr27
        jp fx_far
        endif

r5_tab: dw ex_spawn             ; the explosions' maker (RAM2's jump table): map 4's (msx/ram2.asm x4_exs), its table's place
        db 0C3h
        dw X4_EXS
        dw X4_END               ; bm_reqc, the grenade's
        db 0C3h
        dw X4_BMC
        dw X4_EXS+1             ; (ld hl,EX4)
        db 021h
        dw XG_EX
        dw X4_S5                ; the grenade's hits
        db 0CDh
        dw r5_grh-RS5_43
        dw X5_TW                ; the thrower's walk
        db 0CDh
        dw J5_TW
        dw X5_GS                ; (nf6) no grenade after the crane's death
        db 0C3h
        dw J5_GS
        dw X4_B1                ; the type bank (ld a,n and the next byte): sm_two6's
        db 03Eh, XG_TB, 021h
        dw X4_B2                ;   the solids' entries
        db 03Eh, XG_TB, 0CDh
        dw X4_B3
        db 03Eh, XG_TB, 0CDh
        if J8B
        dw X8_SDX               ; (oc4) a bar's box: the arcade's, a pixel more at its right and at its top
        db 0CDh
        dw J8_SX
        dw X8_SDY
        db 0CDh
        dw J8_SY
        endif
r5_tabe:
        if (XG_EX&255)+EX4_N*EX4_L > 256
        error "msx/v9k/v9gate5.asm: EX5 crosses a page (msx/ram2.asm x4_exs)"
        endif
                                ; a place: its address, its own three bytes, map 3's
j5_hook: dw f6_call             ; FAR5's way into the type bank (msx/drumvdp.asm df_tick: the flying drum's job, which never starts in
        db 03Eh, FAR6_BANK, 0CDh        ; this edition: msx/drum6.asm); the first record: r5_off knows by it that they are in
        db 03Eh, XG_TB, 0CDh
        dw pump                 ; the V9958's jobs: none ever starts on map 3 in this edition, and no screen shows what its feed draws
        db 0F5h, 0C5h, 0EDh
        db 0C9h, 0C5h, 0EDh
        dw wait_tick
        db 0CDh
        dw feed_step
        db 0, 0, 0
        dw an_update            ; (the police car's light on the V9958; nf7: its count for the V9990 is r5_spw's)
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
        if J78
        if J7B
        dw en_ywin              ; the belt
        db 02Ah
        dw en_y
        db 0CDh
        dw J5_AT
        dw em_f1                ; the ground is the cells', as on the vertical maps, not stage 1's street line: whoever falls lands by o1_phys's
        db 03Ah                 ; probes, a gunman on the $81 cells and the crates (MAME n7n: on crate 7 at 447, on flight 1's steps),
        dw st_flags
        db 03Eh, 001h, 000h
        dw em_f2
        db 03Ah
        dw st_flags
        db 03Eh, 001h, 000h
        dw grl_f                ;   a grenade on the bridge and the steps too (MAME n7s 1513: at (1355, 423)),
        db 03Ah
        dw st_flags
        db 03Eh, 001h, 000h
        dw ons_f                ;   and who is on the street is told by its cell (x_hop)
        db 03Ah
        dw st_flags
        db 03Eh, 001h, 000h
        endif
        dw ebu_gr               ; the enemies' shots: their ground,
        db 0DDh, 06Eh, 006h
        db 0C3h
        dw J7_GN
        dw ebu3                 ;   a flame's one hit,
        db 03Ah
        dw r_state
        db 0CDh
        dw J7_SK
        dw eb_fire+1            ;   (om5) they fire as he dies too, and he takes their hits: the clock alone bars both ($6FB2, $735E: $FF8FB9
        db 03Ah                 ;   bit 0; MAME n7d5 1673-1682),
        dw r_state
        db 03Eh, 000h, 000h
        dw robo_loss+1
        db 03Ah
        dw r_state
        db 03Eh, 000h, 000h
        dw eb_update            ;   the shots' turn at the round's end,
        db 03Ah
        dw r_seq
        db 0CDh
        dw J7_QS
        dw ebu_ht               ;   and no spark of it
        db 0DDh, 05Eh, 000h
        db 0CDh
        dw J7_HT
        dw ebf3+6               ; a shot's sound: the same twice in a row once,
        db 0C3h
        dw sfx
        db 0C3h
        dw J7_SF
        if J8B
        dw em_f2                ;   (oc4) a body's ground, every tick,
        db 03Ah
        dw st_flags
        db 0CDh
        dw J8_MV
        dw eb_dbm               ;   (oc4) the robots' nine bombs, in the rules' page (msx/far27.asm)
        db 021h
        dw dbm_upd27
        db 021h
        dw X27_dbm_upd6-RS8_27B
        endif
        if J7B
        dw sfx                  ;   and a trooper's with its bullet alone
        db 0F5h, 0C5h, 0E5h
        db 0C3h
        dw J7_TQ
        endif
        endif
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
        dw ebf_p                ; (nf6) the crane's death: no enemy's shot,
        db 03Ah
        dw ED_PH
        db 0CDh
        dw J5_FG
        dw ebf_m                ; (nf5) a new bullet's first tick, whole
        db 0CDh
        dw eb_move
        db 0CDh
        dw J5_FM
        dw eht_6                ; (nf5) whoever touches him as he dies dies too (msx/enemies.asm eh_touch: no test of his state 6)
        db 0FEh, 006h, 0C8h
        db 0FEh, 006h, 000h
        dw robo_hit             ;   the grip comes before a knock ($18184)
        db 021h
        dw kb_hit
        db 021h
        dw J5_KH
        dw rl_i                 ;   no loss of his,
        db 03Ah
        dw r_invul
        db 0CDh
        dw J5_LO
        dw ew_s                 ;   and the crowd goes on through the stage's end
        db 03Ah
        dw r_seq
        db 0CDh
        dw J5_WS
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
        dw tk_go                ; (nf4) a tick in the rules' page: its first call, and the picture's first
        db 0CDh
        dw hud_clock
        db 0CDh
        dw t4_t0
        dw picture
        db 0CDh
        dw robo_frames_comp
        db 0CDh
        dw t4_pi
        dw clear_far2+5         ;   the stage's clear
        db 0CDh
        dw ed_clr
        db 0CDh
        dw t5_ec
        dw pga_j                ;   RoboCop's ground there (hw61: J5_PA, the clamps' push in his step), in the air, hit
        db 0C3h
        dw pg_aim
        db 0C3h
        if J7B
        dw J7_PA                ; (the belt)
        else
        if J8B
        dw X10_pg_aim_x-RS5_10
        else
        dw J5_PA
        endif
        endif
        dw pgg_j
        db 0C3h
        dw pg_ground
        db 0C3h
        if J8B
        dw J8_PG                ; (oc4: not on a lift)
        else
        dw X10_pg_ground_x-RS5_10
        endif
        dw pgx_j
        db 0C3h
        dw pg_air
        db 0C3h
        dw X10_pg_air_x-RS5_10
        if J78 == 0
        dw sa_ax                ; (hw61) the clamps' push in the air
        db 0CDh
        dw cr_airx
        db 0CDh
        dw J5_AX
        dw st_knock             ;   and in his knock
        db 021h
        dw kb_tick
        db 021h
        dw J5_KT
        endif
j5_hke:
        if (j5_hke-j5_hook) & 7
        error "msx/v9k/v9gate5.asm: j5_hook's records are 8 bytes"
        endif
g5_x:                           ; FAR43's (FAR47's) end
