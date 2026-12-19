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
j5i_sp: ld a,FAR43_BANK         ; (g_spw's jump) the spawner
        ld hl,r5_spw
        jp fx_far
j5i_pk: call pk_tick            ; (tk_pk) his shots move before the objects' ticks, as task_0d before task_19, and not after them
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
        dw op_p2                ; the landing probes ($7A5C; msx/v9k/v9gate4.asm j4_hook)
        db 0AFh, 0CDh, oph_at&255
        db 0, 0, 0
        dw op_p2+3
        db oph_at/256, 03Eh, 256-9
        db 0, 03Eh, 2
j5_hke:
        if (j5_hke-j5_hook) & 7
        error "msx/v9k/v9gate5.asm: j5_hook's records are 8 bytes"
        endif
g5_x:                           ; FAR43's end
