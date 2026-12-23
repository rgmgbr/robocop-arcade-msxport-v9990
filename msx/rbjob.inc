; A lab build under RBV (F10f4-F10f4c, RD2): this drawer draws map 5's dome robots in the walk until the fight's set-up's
; step 21; from the hand-over on $2D's page-flip job draws them (RJ_OFF; msx/b5rob.inc, f10f4c.md).
; msx/rbjob.inc (F10f4, RD2; included by msx/far23.asm under RBV): the clean-window drawer (build/archive/m2/f10/rd1.md):
; - the entries are the robots' blocks (RB_BLK, RB_ON: msx/far23.asm), their pictures the blob RB5 (tools/msxrobot.py:
;   poses 0-8 32 x 32 from (x - 16, y - 32), the flames 9-12 32 x 48 from (x - 16, y - 48), over pose 8), loaded at the
;   map's start into pages 0-1's lines 0-31 (x_rb_load); an entry's kind: bits 0-3 the pose, 4-6 the flame (1-4: 9-12),
;   bit 7 the hit flash (each piece twice: LMMM TNOT, then TOR: every opaque pixel 15);
; - each robot keeps a window of clean background, 64 x 48 at page 2's x 64k of lines 720-767, filled from the map's tile
;   cells only (never a robot's pixels), refilled whole when an update's rectangle leaves it;
; - an update (the union of its old and new boxes; over 48 x 48, each box apart) is composed in the scratch (48 x 48 at
;   x 128 of lines 720-767): the window's part (HMMM), then the pieces of every robot that meets it, in the robots' order
;   (LMMM TIMP), then copied onto the V9938's page being built (while its build has passed the lines) and onto the page
;   shown (vm_copy);
; - the list is built once a tick at the robots' tick's end (rj_want; the window cells' tiles are loaded there, outside the
;   tick's VRAM streams), its commands made one a call (ed_job RB_JOB, msx/liftvdp.asm lv_step: the pump and feed_step
;   serve it first; no VRAM address changed), and drained at the next robots' tick's start and before each picture is
;   shown (msx/isr.asm rb_drain): every picture is drawn within its tick;
; - its region for the other VDP objects is LVD + 0-4 with LV_ANY (lv_obst, rj_cmeet), as the slabs' (map 5 has no lift);
; - from the boss point on (the camera at its last x) none is drawn: $2D's bodies take pages 0-1's lines 0-31 and page 2's
;   rows 4-15 (msx/boss5.asm, tools/msxboss5.py HOMES5; f10f4.md); none is started from the set-up's step 21 (f10f4c4.md);
; - the latency counters: RJ_AGE (each entry's ticks with its picture not drawn), RJ_AH (the pictures drawn by that age,
;   1-7 and over: words), RJ_AMX (the largest).
RB_DRAW:   equ 1                ; (checkframe: the robots are drawn)
RB_JOBX:   equ RB_JOB           ; (msx/equ.inc)
SB_N:      equ RB_N
SB_ON:     equ RB_ON
SB_SAV:    equ RB_SAV           ; (free outside the blocks' ticks)
; (F10f4b) the RAM in map 5's free places (f10f4b.md 1: a write watch on main's map 5 found no writer):
; - RJR, MAPRAM + 73-127 (C049h-C07Fh): the row table's tail between RB_SAV (MAPRAM + 32-72) and FF_RAM (MAPRAM + 128);
; - RJB, LF_RAM + 83-97 (C153h-C161h): the lifts' slots' tail between RB_TK and LVD (map 5 has no lift);
; - RJ_AH, MAPRAM + 236-251 (C0ECh-C0FBh): after FF_AGE's EB_N bytes (MAPRAM + 230-235), before LF_RAM;
; - (RD2) the list DL in RB_SAV, free from the robots' tick's end (rj_want builds it) to the next tick's start (drained).
        if M6_ON
RJR:       equ RB_TK+1          ; (M6b2b) after the blocks (msx/equ.inc RBM_AT)
        else
RJR:       equ MAPRAM+73
        endif
SB_D:      equ RJR              ; RB_N x 5, drawn: the box's map x (word, FFFFh none), its top's map line (word), its kind
SB_W:      equ SB_D+5*SB_N      ; RB_N x 5, wanted this tick (the same)
SBU:       equ SB_W+5*SB_N      ; 8: a union being made (x0, x1, y0, y1 words; x1, y1 past the last); the steps' temporaries
SBT:       equ SBU+8            ; 7: the unions' and the items' temporaries
DW_X:      equ SBT+7            ; RB_N words: each robot's window's map x (a multiple of 16; FFFFh: none)
DW_Y:      equ DW_X+2*SB_N      ; RB_N words: its top's map line
RJ_AGE:    equ DW_Y+2*SB_N      ; RB_N: each entry's ticks with its picture not drawn
RJR_END:   equ RJ_AGE+SB_N
        if M6_ON
RJB:       equ RBM_B            ; (M6b2b) after RB_SAV
        else
RJB:       equ LF_RAM+83
        endif
SB_E:      equ RJB              ; RB_N x 2: each entry's cells drawn (its columns' bits, its rows': msx/far17.asm's)
RJ_FP:     equ SB_E+2*SB_N      ; the flash's pass (1: the TNOT done)
RJP:       equ RJ_FP+1          ; 6: the piece being drawn (dx, dy, w, h, VRAM x, line)
RJ_HLD:    equ RJP+6            ; 1: the windows' slots held
RJ_OFF:    equ RJ_HLD+1         ; 1: the boss point reached, none drawn
RJ_T0:     equ RJ_OFF+1         ; (unused since RD2)
RJ_AMX:    equ RJ_T0+1          ; the largest age
RJB_END:   equ RJ_AMX+1
RJ_AH:     equ MAPRAM+236       ; 8 words: pictures drawn at ages 0-7 (7: 7 or more)
        if M6_ON
DL:        equ RB_PQ+1+RB_PQN   ; (M6S2b) the list in RAM of its own after map 6's RB_PQ (CB56h; maps 5-6: msx/equ.inc
                                ;   BU_DL), so x_rb_tick no longer drains it on map 6: RB_SAV is the blocks' alone
        else
DL:        equ RB_SAV           ; (RD2) the list
        endif
DL_N:      equ DL               ;   its items
DL_I:      equ DL+1             ;   the item being drawn
DL_PH:     equ DL+2             ;   its phase: 0 the window's refill, 1 the window into the scratch, 2 the pieces, 3 the
                                ;   page being built, 4 the page shown
DL_A:      equ DL+3             ;   the refill's line in the window, the pieces' robot, or a copy's first call done
DL_B:      equ DL+4             ;   the refill's column, or the robot's piece
DL_M:      equ DL+5             ;   the robots it draws or takes off (bit k): recorded drawn at its end
DL_K:      equ DL+6             ;   the robot whose items are being built
DL_IT:     equ DL+7             ;   DL_MAX x 8: x0 (word, even), width (even), lines, y0 (the map line, word), flags (bits
                                ;   0-1 the robot and its window, bit 2 the window refilled first, bits 4-5 the robots at
                                ;   their wanted places in it), a spare byte
DL_MAX:    equ 2*SB_N
DL_END:    equ DL_IT+8*DL_MAX
DW_VY:     equ 720              ; the windows: robot k's at page 2's x 64k, lines 720-767 (the tile cache's rows 13-15)
DS_X:      equ 128              ; the scratch: 48 x 48 at x 128 of the same lines
DS_Y:      equ DW_VY
RJ_S0:     equ 13*16            ; the slots held: rows 13-15, columns 0-10 (from the first robot on: rj_hold)
RJ_SC:     equ 11
        if M6_ON                ; (M6b3) RB_SAV and its list DL in maps 2-7's free C760h-C8FFh, after the fighters' stream
        if (RJR_END > RB_SV0) | (RB_SV0 < FF_SEND) | (DL < RB_PQ+1+RB_PQN) | (DL_END > PAL_RAM+02D0h) | (DL > BU_DL) | (DL < BU_DL) | (RB_SV0+SL_LEN > RJB) | (RJB_END > BU_P) | (BU_H+4 > PAL_RAM) | (RB_BLK < FF_SEND)
        error "msx/rbjob.inc: the robots' RAM meets FF_RAM, RB_SAV meets the stream or PAL_RAM, or DL meets RB_PQ or vf_dn (PAL_RAM + 2D0h)"
        endif
        else
        if (RJR < RB_SAV+SL_LEN) | (RJR_END > FF_RAM) | (DL_END > RJR)
        error "msx/rbjob.inc: the robots' RAM meets RB_SAV, its list or FF_RAM"
        endif
        endif
        if ((RJB < RB_TK+1) | (RJB_END > LVD)) & (1-M6_ON)
        error "msx/rbjob.inc: the robots' job's RAM meets RB_TK or LVD"
        endif
        if (RJ_AH < FF_LOX+2+EB_NV*(1-M6_ON)+2*M7_ON) | (RJ_AH+16 > LF_RAM)
        error "msx/rbjob.inc: the robots' counters meet FF_AGE, FF_BASE or LF_RAM"     ; (F12a5: FF_RAM back at MAPRAM+128)
        endif
        if M7_ON
        if FF_MP7 < DL_END
        error "msx/rbjob.inc: map 7's fighters' pairs (msx/ram.inc FF_MP7) on the robots' draw list"
        endif
        if CG2 < DL_END         ; (F12c14) CG2 at CB80h, after the draw list (maps 6-7's robots)
        error "msx/rbjob.inc: maps 6-7's cage block CG2 (msx/ram.inc) on the robots' draw list"
        endif
        endif
        if (RJ_WT < RJ_AH+16) | (RJ_SU != RJ_WT+1) | (RJ_SU >= LF_RAM)
        error "msx/rbjob.inc: RJ_WT or RJ_SU (msx/equ.inc) meets RJ_AH or LF_RAM"
        endif
        if (BU_U != SBU) | (BU_T != SBT) | (BU_DL != DL) | (BU_DL+3 != DL_A) | (BU_DL+5 != DL_M) | (BU_DL+7 != DL_IT) | (BU_LD != RJ_T0) | (BU_OFF != RJ_OFF) | (BU_RN != SB_N) | (BU_DSX != DS_X) | (BU_DSY != DS_Y) | (BU_P < RJR_END) | ((BU_H+4 > FF_RAM) & (1-M6_ON))
        error "msx/rbjob.inc: msx/equ.inc's BU_ names (BM3b, msx/far27.asm's bursts) differ from the drawer's RAM"
        endif
        include "rbfight.inc"   ; (F10f4c) FAR26's copies of this RAM
        if (BF_X != DW_X) | (BF_X+2*DBM_N > RJ_AGE+SB_N) | (BF_PG != BU_P) | (BF_PJ != BU_H) | (BF_Y+DBM_N > RF_A) | (rf_xb < LVD+5) | (rf_xb+4*DBM_N > H_BLK)
        error "msx/rbjob.inc: the bursts' fight RAM (BM3d, msx/rbfight.inc) meets the robots'"
        endif
        if (RF_N != RB_N) | (RF_BLK != RB_BLK) | (RF_ON != RB_ON) | (RF_TK != RB_TK) | (RF_SBD != SB_D) | (RF_OFF != RJ_OFF) | (RF_AMX != RJ_AMX) | (RF_AH != RJ_AH)
        error "msx/rbjob.inc: msx/rbfight.inc differs from the robots' RAM"
        endif
OFS_FR:    equ en_frame-en_type ; a block's fields (en_type first)
OFS_X:     equ en_x-en_type
OFS_Y:     equ en_y-en_type
OFS_DEAD:  equ en_dead-en_type
OFS_HID:   equ en_hid-en_type
OFS_FL:    equ en_flash-en_type
OFS_F1E:   equ en_f1e-en_type
ed_job:    equ ED_PH+6
sb_on:     equ rb_on
sb_blk:    equ rb_blk

        include "robot5_pcs.inc"
        if M6_ON
        include "robot5_homes6.inc"     ; (M6b2b: tools/robot6homes.py, map 6's homes for RB5's slabs)
        endif
        include "gren_ram.inc"  ; (gn_copy's state: the copies' gc_*)

; --- the map's start (msx/pvload_far.asm x_w2pv19; the screen off, the VDP idle): map 5's pictures, the blob RB5's
; slabs, into pages 0-1's lines 0-31 (msx/bikevdp.asm bk_load's way; the bank at 8000h put back)
        if M6_ON
x_rb_load:
        ld a,(st_map)
        cp 5
        jr z,rbl0
        cp 6
        if M7_ON                ; (F12a) maps 6 and 7, the vertical maps (st_map >= 6)
        ret c
        else
        ret nz
        endif
        call rb_h6              ; (M6b2e) map 6: RB5's page-2 shelf's tile slots held
rbl0:
        ld hl,rb_sl6            ; (M6b2b: map 6's places, rbl6)
        ld (DL+18),hl
        else
x_rb_load:
        ld a,(st_map)
        cp 5
        ret nz
        endif
        if V9K                  ; (jy2) the V9990 edition leaves RB5 out: nothing into the V9958
        ret
        else
        ld a,(sh_8)
        push af
        ld a,RB5_BANK
        call map8
        ld iy,08000h+6          ; the slabs: x, line (word), width, lines, first row, picture, column
        ld hl,08000h+RB5_DATA
        ld b,RB5_SLABS
        if M6_ON
rbl1:
        push bc
        call rbl6
        else
rbl1:
        push bc
        endif
        ld e,(iy+1)
        ld d,(iy+2)
        ld b,(iy+4)
rbl2:
        push bc
        push de
        push hl
        ld a,e                  ; A = A16-A14 (the line / 128), HL = A13-A0 ((the line mod 128) x 128 + x / 2)
        rla
        ld a,d
        rla
        and 7
        push af
        ld a,e
        and 127
        srl a
        ld h,a
        ld a,e
        rrca
        and 128
        ld l,a
        ld a,(iy+0)
        srl a
        or l
        ld l,a
        pop af
        call vram_ati
        pop hl
        ld a,(iy+3)
        srl a
        ld b,a
        ld c,VDP_DATA
        call outi_b
        pop de
        inc de
        pop bc
        if M6_ON
        djnz rbl2
        call rbl6e
        ld bc,8
        add iy,bc
        else
        djnz rbl2
        ld bc,8
        add iy,bc
        endif
        pop bc
        djnz rbl1
        pop af
        jp map8
        endif

; --- (rb_init, map 5's start) none drawn, no job's state, the counters 0
; --- (rb_init, map 5's start) none drawn, no list, no window, the counters 0
rj_init:
        ld hl,RJR
        ld b,RJR_END-RJR
        call rji1
        ld hl,RJB
        ld b,RJB_END-RJB
        call rji1
        ld hl,RJ_AH
        ld b,16
        call rji1
        ld hl,DL
        ld b,DL_IT-DL
        call rji1
        call dw_none
        jp sb_dnone
rji1:
        ld (hl),0
        inc hl
        djnz rji1
        ret
dw_none:                        ; (RD2) no window holds a background
        ld hl,DW_X
        ld b,2*SB_N
dwn1:
        ld (hl),0FFh
        inc hl
        djnz dwn1
        ret

; --- (x_rb_new) the windows' and the scratch's slots held from the first robot on (msx/bikevdp.asm bk_slot's way: their
; tiles forgotten)
rj_hold:
        ld a,(RJ_HLD)
        or a
        ret nz
        inc a
        ld (RJ_HLD),a
        call dw_none
        ld a,FAR27_BANK         ; (BM3b) the bursts' strip's slots too, none drawn
        ld hl,bu_hold27
        call fx_far
        if M6_ON
        ld a,(st_map)           ; (M6b2b) map 6: the windows in page 3 (RJ_VY6), no tile slot held
        cp 6
        if M7_ON                ; (F12a) maps 6 and 7, the vertical maps (st_map >= 6)
        ret nc
        else
        ret z
        endif
        ld c,RJ_S0
        else
        ld c,RJ_S0
        endif
        ld b,3
rjh1:
        push bc
        ld b,RJ_SC
rjh2:
        push bc
        ld a,c
        ld l,a
        ld h,0
        ld de,tc_ref
        add hl,de
        ld (hl),2
        ld l,a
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
        jr z,rjh3
        ld hl,tc_slot
        add hl,de
        ld (hl),0FFh
rjh3:
        pop bc
        inc c
        djnz rjh2
        pop bc
        ld a,c
        add a,16
        ld c,a
        djnz rjh1
        ret

; --- (x_rb_tick's end, every tick of map 5; the last list drained at its start) each robot's wanted picture, the cells
; given up, the list, the region
rj_want:
        push ix
        push iy
        ld a,(RJ_OFF)           ; (F10f4c) from the fight's set-up's last step (msx/b5rob.inc rf_hand) $2D's job draws
        or a                    ; them: none here, no region
        jr z,rjw1
        call sb_dnone
        jr rjw_n
rjw1:
        call sbt_w
        if M6_ON
        call sb_sus6            ; (M6c2c) map 6's fight: the dome robots out of the rows held neither drawn nor wanted
        endif
        call rj_ages            ; (F10f4) the latency counters
        call sb_shrink
        ld a,(ex_job)           ; (F10f4c4) none from the set-up's step 21 (its band's copy overwrites the tile cache's
        cp 21                   ; rows 4-9 until b5_hold empties them) nor while b5_set is 2-3 (the home, the slots and
        jr nc,rjw_n             ; the pages; step 22's hand-over needs none under way)
        ld a,(RF_B5S)
        sub 2
        cp 2
        call nc,dl_build
rjw_n:
        call sb_region
        pop iy
        pop ix
        ret
sbt_w:                          ; each robot's wanted picture: live, not dying, not hidden
        xor a
sbw1:
        push af
        call sb_ents            ; IY -> its wanted entry
        ld (iy+0),0FFh
        ld (iy+1),0FFh
        pop af
        push af
        call sb_on
        ld a,(hl)
        or a
        jr z,sbw2
        pop af
        push af
        call sb_blk
        push hl
        pop ix                  ; IX -> its block
        ld a,(ix+OFS_DEAD)
        or (ix+OFS_HID)
        jr nz,sbw2
        call sb_kind            ; (F8b5) C = its kind, DE = its box's left from x, (SB_SAV) its top from y
        jr c,sbw2               ; (F10f4) not drawn
        ld l,(ix+OFS_X)
        ld h,(ix+OFS_X+1)
        add hl,de
        ld a,h                  ; (F8b4) x -1 is FFFFh, "none": drawn at -2 then
        and l
        inc a
        jr nz,sbw1b
        dec hl
sbw1b:
        ld (iy+0),l
        ld (iy+1),h
        ld (iy+4),c
        ld l,(ix+OFS_Y)
        ld h,(ix+OFS_Y+1)
        ld de,(SB_SAV)
        add hl,de
        ld (iy+2),l
        ld (iy+3),h
sbw2:
        pop af
        inc a
        cp SB_N
        jr c,sbw1
        ret

sb_dnone:                       ; none drawn, none wanted
        ld hl,SB_D
        ld b,2*SB_N
sbd1:
        ld (hl),0FFh
        inc hl
        ld (hl),0FFh
        inc hl
        inc hl
        inc hl
        inc hl
        djnz sbd1
        ret
        if M6_ON
sb_sus6:                        ; (M6c2c, msx/boss6.asm b6_susp; M6c3: both VDPs) map 6's fight with B6_SUS: a dome robot whose
        ld a,(st_map)           ; box lies wholly outside the rows the ring holds (dr0-dr1) is wanted as none, and drawn
        cp 6                    ; as none while no list waits or runs: no job, so no window is loaded (page 3 holds the
        ret nz                  ; two robots' pictures). It is drawn again once B6_SUS is 0 (from lift 2's grab)
        ld a,(ED_PH)
        cp 2
        ret nz
        ld a,(B6_SUS)
        or a
        ret z
        xor a
ss6a:
        push af
        call sb_ents
        push iy
        pop hl
        call ss6_out
        jr nz,ss6b
        ld (iy+0),0FFh
        ld (iy+1),0FFh
ss6b:
        ld a,(RJ_CH)
        or a
        jr nz,ss6c
        push ix
        pop hl
        call ss6_out
        jr nz,ss6c
        ld (ix+0),0FFh
        ld (ix+1),0FFh
ss6c:
        pop af
        inc a
        cp SB_N
        jr c,ss6a
        ret
ss6_out:                        ; HL -> an entry: Z when none or its box lies wholly outside the rows held, else NZ
        ld a,(hl)
        inc hl
        and (hl)
        inc a
        ret z
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld a,(hl)
        push de
        call sb_wh
        pop hl
        push hl
        ld b,0
        add hl,bc
        ld a,(dr0)
        push hl
        call sb_x16
        ex de,hl
        pop hl
        or a
        sbc hl,de
        pop de
        jr c,ss6z
        jr z,ss6z
        ld a,(dr1)
        inc a
        call sb_x16
        or a
        sbc hl,de
        jr c,ss6z
        ret nz
ss6z:
        xor a
        ret
        endif

sb_kind:                        ; (F10f4) IX -> a block: C = its picture's kind (bits 0-3 the pose, 4-6 the flame 1-4, bit 7
        ld a,(RJ_OFF)           ; the hit flash), DE = its box's left from its x, (SB_SAV) its top from its y (the map's: the
        or a                    ; world's less 256); C (the flag): not drawn (no pose, or the boss point)
        scf
        ret nz
        ld a,(ix+OFS_FR)
        dec a
        cp 9
        ccf
        ret c
        ld c,a
        ld a,(ix+OFS_F1E)
        or a
        ld de,-32-256
        jr z,rbk1
        sub 9
        cp 4
        ccf
        ret c
        inc a
        add a,a
        add a,a
        add a,a
        add a,a
        or c
        ld c,a
        ld de,-48-256
rbk1:
        ld (SB_SAV),de
        ld a,(ix+OFS_FL)
        or a
        jr z,rbk2
        set 7,c
rbk2:
        ld de,-16-256
        or a
        ret

rj_ages:                        ; (F10f4) each entry's age: + 1 while its picture wanted differs from the one drawn, else 0
        ld c,0
rja1:
        push bc
        ld a,c
        call sb_ents
        call sb_same
        pop bc
        ld hl,RJ_AGE
        ld e,c
        ld d,0
        add hl,de
        jr z,rja_z
        ld a,(hl)
        inc a
        jr z,rja2
        ld (hl),a
        jr rja2
rja_z:
        ld (hl),0
rja2:
        inc c
        ld a,c
        cp SB_N
        jr c,rja1
        ret

rj_rec:                         ; (F10f4; sb_done) C = an entry its job drew or took off: its age counted, then 0 (RD2)
        ld hl,RJ_AGE            ; since the job's start (its newer picture's wait)
        ld e,c
        ld d,0
        add hl,de
        ld a,(hl)
        push hl
        ld hl,RJ_AMX
        cp (hl)
        jr c,rjr1
        ld (hl),a
rjr1:
        cp 7
        jr c,rjr2
        ld a,7
rjr2:
        add a,a
        ld e,a
        ld hl,RJ_AH
        add hl,de
        inc (hl)
        jr nz,rjr3
        inc hl
        inc (hl)
rjr3:
        pop hl                  ; (RD2) its age 0 again: each list ends within its tick
        ld (hl),0
        ret

        include "rjcmeet.inc"   ; (M6b3b: rj_cmeet, moved out unchanged: msx/far28.asm takes it too)

; --- the robots' region for the other VDP objects (the fixed code's df_meet, LV_ANY 1): the union of the pictures drawn
; and, while the list runs, the wanted ones (width and lines at most 255)
sb_region:
        ld hl,0FFFFh
        ld (SBU),hl
        ld c,0
sbr1:
        ld a,c
        call sb_ents
        push bc
        push ix
        pop hl
        call sb_uadd
        ld a,(RJ_CH)            ; (RD3b: a list waiting or under way)
        or a
        jr z,sbr1b
        push iy
        pop hl
        call sb_uadd
sbr1b:
        pop bc
        inc c
        ld a,c
        cp SB_N
        if M6_ON
        jr c,sbr1
        ld a,(st_map)           ; (M6b2b) map 6: the region at RG6 (LVD is the cages')
        cp 6
        if M7_ON                ; (F12a) maps 6 and 7, the vertical maps (st_map >= 6)
        jp nc,sbr6
        else
        jp z,sbr6
        endif
        ld hl,(SBU)
        else
        jr c,sbr1
        ld hl,(SBU)
        endif
        ld a,h
        and l
        inc a
        jr nz,sbr3
        xor a                   ; (nothing: no region)
        ld (LVD+3),a
        ld (LV_ANY),a
        ret
sbr3:
        ld (LVD),hl
        ld a,(SBU+4)
        ld (LVD+2),a
        ld de,(SBU)
        ld hl,(SBU+2)
        call sb_cap
        ld (LVD+3),a
        ld de,(SBU+4)
        ld hl,(SBU+6)
        call sb_cap
        ld (LVD+4),a
        ld a,1
        ld (LV_ANY),a
        ret

sb_cap:                         ; A = HL - DE, 255 at most
        or a
        sbc hl,de
        ld a,h
        or a
        ld a,l
        ret z
        ld a,255
        ret

sb_ents:                        ; A = a slab: IX -> its drawn entry, IY -> its wanted one (C, B kept)
        ld e,a
        add a,a
        add a,a
        add a,e
        ld e,a
        ld d,0
        ld ix,SB_D
        add ix,de
        ld iy,SB_W
        add iy,de
        ret
sb_same:                        ; IX, IY -> two entries: Z when the same picture (both none, or the 5 bytes alike)
        ld a,(ix+0)
        and (ix+1)
        ld b,a
        ld a,(iy+0)
        and (iy+1)
        and b
        inc a
        ret z
        ld b,5
        push ix
        push iy
sbs1:
        ld a,(ix+0)
        cp (iy+0)
        jr nz,sbs2
        inc ix
        inc iy
        djnz sbs1
sbs2:
        pop iy
        pop ix
        ret
sb_uadd:                        ; HL -> an entry: its box (by its kind: sb_wh) into the union SBU (none: nothing; IX, IY
        ld e,(hl)               ; kept)
        inc hl
        ld d,(hl)
        inc hl
        ld a,d
        and e
        inc a
        ret z
        ld c,(hl)
        inc hl
        ld b,(hl)
        inc hl
        ld a,(hl)
        push bc                 ; (y0)
        push de                 ; (x0)
        call sb_wh
        ld a,c
        ld (SBT),a              ; (its lines)
        pop de
        ld l,b
        ld h,0
        add hl,de
        ld (SBT+2),hl           ; (x1)
        pop bc                  ; DE = x0, BC = y0
        ld hl,(SBU)
        ld a,h
        and l
        inc a
        jr nz,sbu1
        ld (SBU),de             ; (the union empty: this rectangle)
        ld hl,(SBT+2)
        ld (SBU+2),hl
        ld (SBU+4),bc
        ld a,(SBT)
        ld l,a
        ld h,0
        add hl,bc
        ld (SBU+6),hl
        ret
sbu1:
        call sb_min
        ld (SBU),hl
        ld de,(SBT+2)
        ld hl,(SBU+2)
        call sb_max
        ld (SBU+2),hl
        ld d,b
        ld e,c
        ld hl,(SBU+4)
        call sb_min
        ld (SBU+4),hl
        ld a,(SBT)
        ld l,a
        ld h,0
        add hl,de
        ex de,hl
        ld hl,(SBU+6)
        call sb_max
        ld (SBU+6),hl
        ret
sb_wh:                          ; (F10f4) A = a kind: B = its box's width, C = its lines (DE spent, HL kept)
        ld b,32
        and 070h
        ld c,32
        ret z
        ld c,48
        ret
rj_sut:                         ; (F10f4c4) CY: the fight's set-up runs (b5_set 0-3; FFh before it, 4 after: msx/boss5.asm)
        ld a,(RF_B5S)
        cp 4
        ret

sb_held:                        ; DE = the first map x the page holds, HL = past its last (sb_hc's columns)
        call sb_hc
        ld a,b
        call sb_x16
        push hl
        ld a,c
        inc a
        call sb_x16
        pop de
        ret
sb_hc:                          ; B = the first map column the page holds, C = its last (B > C: none; A, HL spent): the
        ld a,(is9958)           ; V9938's page shown (d_base, a multiple of 16 on map 3); the V9958's columns drawn
        or a                    ; within [cx - 1, cx + 17] (msx/liftvdp.asm lv_page), (F8b3) less the one the column
        jr nz,shc58             ; job is drawing: col_hi or col_lo take it at its start (v58_columns) and its tiles go
        ld hl,(d_base)          ; on over a job's copy (the cells a slab's job drew there lost)
        call sb_d16
        ld b,a
        add a,15
        ld c,a
        ret
shc58:
        ld hl,(cam_x)
        call sb_d16
        ld c,a                  ; C = cx
        call rj_sut             ; (F10f4c4) in the fight's set-up the page shown only, [cx, cx + 15]: its band is built in
        jr nc,shc5a             ; the free page, whose x 240-255 held cx - 1 (the HB-F1XDJ's dirty band, F10f4c)
        ld a,c
        ld b,a
        add a,15
        ld c,a
        jr shc5b
shc5a:
        ld a,c
        or a
        jr z,shc1
        dec a
shc1:
        ld b,a                  ; B = max(cx - 1, col_lo)
        ld a,(col_lo)
        cp b
        jr c,shc2
        ld b,a
shc2:
        ld a,c
        add a,17
        ld c,a                  ; C = min(cx + 17, col_hi)
shc5b:
        ld a,(col_hi)
        cp c
        jr nc,shc3
        ld c,a
shc3:
        ld a,(cj_row)
        cp CJ_END
        ret nc                  ; (no column under way)
        ld a,(cj_col)
        cp c
        jr nz,shc4
        dec c
        ret
shc4:
        cp b
        ret nz
        inc b
        ret

; --- (F8b3) what each slab's record of a drawn picture covers. F8b2's FS-A1GT opening: a slab spawned 256 lines above
; the ring's rows was recorded as drawn though its job had nothing to copy (sb_job's cut), and a scroll that later draws
; those rows or columns from the tiles would have left it out until it moved (one at rest: until he came within 96 px)
sb_hm:                          ; HL -> an entry (x, y words: not none; its kind): D = its box's columns the page holds now
        push hl                 ; (bit i: x / 16 + i), E = its rows (bit j: y / 16 + j) (B, C, HL spent, IX, IY kept)
        inc hl
        inc hl
        inc hl
        inc hl
        ld a,(hl)
        call sb_wh
        dec b
        dec c
        ld (SBT),bc             ; (its lines - 1, its width - 1)
        call sb_hc              ; B-C: the columns held
        pop hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push hl                 ; (SP) -> its y
        push de
        ex de,hl
        call sb_d16
        ld d,a                  ; D = its first column
        pop hl
        push de
        ld a,(SBT+1)
        ld e,a
        ld d,0
        add hl,de
        call sb_d16
        pop de
        ld e,a                  ; E = its last
        ld hl,1                 ; H: the bits, L: the cell's
        call shm_run
        ld a,h
        pop hl
        push af                 ; (SP): the columns' bits
        ld e,(hl)
        inc hl
        ld d,(hl)               ; DE = its top's map line
        ld bc,000FFh            ; (the maps of one page: every row)
        ld a,(st_flags)
        rrca
        jr nc,shm1
        ld a,(dr0)              ; (the vertical maps: the ring's rows)
        ld b,a
        ld a,(dr1)
        ld c,a
shm1:
        ex de,hl
        push hl
        call sb_d16
        ld d,a                  ; D = its first row
        pop hl
        push de
        ld a,(SBT)
        ld e,a
        ld d,0
        add hl,de
        call sb_d16
        pop de
        ld e,a                  ; E = its last
        ld hl,1
        call shm_run
        pop af
        ld d,a
        ld e,h
        ret
shm_run:                        ; D-E: the cells, B-C: those held, L: the first one's bit: H |= the held ones' bits
        ld a,d
        cp b
        jr c,shr1
        ld a,c
        cp d
        jr c,shr1
        ld a,h
        or l
        ld h,a
shr1:
        sla l
        ld a,d
        inc d
        cp e
        jr nz,shm_run
        ret
sb_eptr:                        ; (F8b5) A = an entry: HL -> its SB_E bytes (DE kept)
        add a,a
        ld l,a
        ld h,0
        push de
        ld de,SB_E
        add hl,de
        pop de
        ret
sb_shrink:                      ; each tick: SB_E less the cells the page no longer holds (a column or row it gives up
        xor a                   ; may come back from the tiles), at the place drawn
sbk1:
        push af                 ; (SP) = k
        call sb_ents
        ld a,(ix+0)
        and (ix+1)
        inc a
        jr z,sbk_nx             ; (none)
        push ix
        pop hl
        call sb_hm
        pop af
        push af
        call sb_eptr
        ld a,(hl)
        and d
        ld (hl),a
        inc hl
        ld a,(hl)
        and e
        ld (hl),a
sbk_nx:
        pop af
        inc a
        cp SB_N
        jr c,sbk1
        ret

sb_stale:                       ; (sb_same's Z) IX -> a drawn entry, C = its entry: NZ when the page now holds cells of
        ld a,(ix+0)             ; it that SB_E lacks (C, IX, IY kept)
        and (ix+1)
        inc a
        ret z                   ; (none drawn)
        push bc
        push ix
        pop hl
        call sb_hm
        pop bc
        ld a,d
        or a
        ret z                   ; (no column of it held)
        ld a,e
        or a
        ret z                   ; (no row)
        ld a,c
        call sb_eptr
        ld a,(hl)
        cpl
        and d
        ld b,a
        inc hl
        ld a,(hl)
        cpl
        and e
        or b
        ret
sb_bit:                         ; A = a slab: A = 1 << it (B spent)
        ld b,a
        inc b
        ld a,80h
sbt_b:
        rlca
        djnz sbt_b
        ret
sb_x16:                         ; HL = A x 16
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ret
sb_d16:                         ; A = HL / 16 (HL < 4096)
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
sb_max:                         ; HL = max(HL, DE), signed (DE kept)
        push hl
        or a
        sbc hl,de
        pop hl
        ret p
        ld h,d
        ld l,e
        ret
sb_min:                         ; HL = min(HL, DE), signed (DE kept)
        push hl
        or a
        sbc hl,de
        pop hl
        ret m
        ld h,d
        ld l,e
        ret

; --- (RD2) the list (rd1.md 8 step 1): built at the robots' tick's end, a command a call at the pump and feed_step
        if (DL_END-DL)-(DL_END-DL)/3*3
        error "msx/rbjob.inc: DL's bytes are not a multiple of 3 (dl_build's clear, SPD8)"
        endif
        if ((DL&255)+(DL_END-DL)-1)/256
        error "msx/rbjob.inc: DL crosses a 256-byte page (dl_build's clear adds to L only, SPD8)"
        endif
dl_build:                       ; each robot whose picture wanted differs from the one drawn, or whose drawn picture lacks
        ld a,(RJ_CH)            ; cells the page now holds (sb_stale); none while a list is under way. (RD3b) Another job
        or a                    ; holding the channel no longer stops it: the list waits for that job's end (msx/ed209.asm
        ret nz                  ; x_ed_feed), its items kept off that job's union (dl_obst, dl_gnu)
                                ; (M6b2d, policy E: m6s1.md 5) map 6: a list no longer waits for the view's rows (M6b2c's
                                ;   rule kept the robots up to 71 ticks late): the row job is served before its commands
                                ;   (x_rb_step's rb_rows), its copies are cut to the ring's rows (dl_rcut) and a box the
                                ;   rows bring in is redrawn (sb_stale)
        ld hl,DL                ; (SPD8: A = 0 here; three bytes a pass, L only: DL lies within a page, below)
        ld b,0+(DL_END-DL)/3    ; (BM3b: the items too, so that a robot's +7 names no burst)
dlb0:
        ld (hl),a
        inc l
        ld (hl),a
        inc l
        ld (hl),a
        inc l
        djnz dlb0
        xor a
dlb1:
        ld (DL_K),a
        ld e,a                  ; (SPD8) a robot with no picture drawn and none wanted is passed over here, from
        add a,a                 ;   SB_D and SB_W's x words (FFFFh: none), as sb_same's "both none" and then
        add a,a                 ;   sb_stale's "none drawn" passed it: 156 T against 383
        add a,e
        ld e,a
        ld d,0
        ld hl,SB_D
        add hl,de
        ld a,(hl)
        inc hl
        and (hl)
        inc a
        jr nz,dlb1s
        ld hl,SB_W
        add hl,de
        ld a,(hl)
        inc hl
        and (hl)
        inc a
        jr z,dlb_nx
dlb1s:
        ld a,(DL_K)
        call sb_ents            ; IX -> drawn, IY -> wanted
        call sb_same
        jr nz,dlb2
        ld a,(DL_K)
        ld c,a
        call sb_stale
        jr z,dlb_nx
dlb2:
        ld hl,0FFFFh            ; the union of its boxes, old and new
        ld (SBU),hl
        push ix
        pop hl
        call sb_uadd
        push iy
        pop hl
        call sb_uadd
        call dl_obst            ; (another VDP picture there, msx/liftvdp.asm lv_obst: it waits a tick)
        jr nz,dlb_nx
        call dl_item
        jr c,dlb_m
        ld hl,0FFFFh            ; (over 48 x 48: each box apart, the old one first)
        ld (SBU),hl
        push ix
        pop hl
        call sb_uadd
        call dl_item
        ld hl,0FFFFh
        ld (SBU),hl
        push iy
        pop hl
        call sb_uadd
        call dl_item
dlb_m:
        ld a,(DL_K)
        call sb_bit
        ld hl,DL_M
        or (hl)
        ld (hl),a
dlb_nx:
        ld a,(DL_K)
        inc a
        cp SB_N
        jr c,dlb1
        call dl_bu              ; (BM3b) then the bombs' bursts
        ld a,(DL_N)
        or a
        jp z,dl_rec             ; (nothing to draw: the records only)
        xor a
        ld (RJ_SU),a
        if M6_ON
        inc a
        call rj_any
        ld a,RB_JOBX
        else
        inc a
        ld (LV_ANY),a
        ld a,RB_JOBX
        endif
        ld (RJ_CH),a
        ld hl,ed_job
        ld a,(hl)
        or a
        ret nz                  ; (RD3b: another job under way, its copies' state its own: the list starts at its end)
        ld (gn_part),a
        ld (vm_vp),a
        ld (hl),RB_JOBX
        ret
dl_bu:                          ; (BM3b) each bomb's burst whose pose wanted differs from the one drawn, or whose page's
        call sb_hc              ; columns moved: an item when the list has room and nothing else lies in its union (else
        ld e,b                  ; it waits a tick), its cells' tiles loaded (msx/far27.asm bu_want, bu_item)
        ld c,0
dbu1:
        push bc
        push de
        ld a,(BU_LD)            ; (SPD8) bu_want's "none drawn, none wanted" told here without the far call (about
        or a                    ;   210 T against 520): the strip loaded (BU_LD), the burst's slot no bomb (its +0
        jr z,dbu_f              ;   not DBM_T), no pose drawn (BU_P's low nibble 0); BU_P's byte 0 and Z, as
        ld a,c                  ;   bu_want leaves them
        add a,a
        add a,dbm_sl23&255
        ld l,a
        ld a,0
        adc a,dbm_sl23>>8
        ld h,a
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld a,(hl)
        cp DBM_T
        jr z,dbu_f
        ld hl,BU_P
        ld b,0
        add hl,bc
        ld a,(hl)
        and 15
        jr nz,dbu_f
        ld (hl),a
        jr dbu2
dbu_f:
        ld a,FAR27_BANK
        ld hl,bu_want27
        call fx_far
        jr z,dbu2
        ld a,(DL_N)
        cp DL_MAX
        jr nc,dbu2
        call dl_obst
        jr nz,dbu2
        pop de
        pop bc
        push bc
        push de
        ld a,FAR27_BANK
        ld hl,bu_item27
        call fx_far
        call c,dl_load
dbu2:
        pop de
        pop bc
        inc c
        ld a,c
        cp DBM_N
        jr c,dbu1
        ret
dbm_sl23:                       ; (SPD8) msx/far27.asm's dbm_sl, the bombs' own slots, for dl_bu's test
        dw DBM_S0,DBM_S1,DBM_S2,DBM_S3
        if DBM_N != 4
        error "msx/rbjob.inc: dbm_sl23 lists 4 slots"
        endif
dl_obst:                        ; NZ when another VDP picture lies in the union SBU (IX, IY kept)
        if M6_ON
        ld a,(st_map)           ; (M6b2b) map 6's: the cages
        cp 6
        if M7_ON                ; (F12a) maps 6 and 7, the vertical maps (st_map >= 6)
        jp nc,dl_ob6
        else
        jp z,dl_ob6
        endif
        endif
        push ix
        push iy
        ld hl,(SBU)
        bit 7,h
        jr z,dlo1
        ld hl,0
dlo1:
        ld (LVD+13),hl
        ex de,hl
        ld hl,(SBU+2)
        call sb_cap
        ld (LVD+16),a
        ld a,(SBU+4)
        ld (LVD+15),a
        ld de,(SBU+4)
        ld hl,(SBU+6)
        call sb_cap
        ld (LVD+17),a
        ld a,FAR5_BANK
        ld hl,lv_obst5
        call fx_far
        call dl_gnu
        pop iy
        pop ix
        ld a,(LVD+16)
        cp 1
        sbc a,a
        or a
        ret
dl_gnu:                         ; (RD3b) the item's box (LVD + 13-17) none (LVD+16 0) when a grenade's job is under way
        ld a,(ed_job)           ; (ed_job 32-47) and its union (gn_ux, gn_uy, gn_uw, gn_uh) meets the box: the list may
        sub 32                  ; start before that job's end, whose union lies on the pages only then
        cp 16
        ret nc
        ld hl,(gn_ux)           ; x (map x): the box's left before the union's right, the union's left before the box's
        ld a,(gn_uw)
        ld e,a
        ld d,0
        add hl,de
        ld de,(LVD+13)
        or a
        sbc hl,de
        ret c
        ret z
        ld hl,(LVD+13)
        ld a,(LVD+16)
        ld e,a
        ld d,0
        add hl,de
        ld de,(gn_ux)
        or a
        sbc hl,de
        ret c
        ret z
        ld a,(gn_uy)            ; the lines, modulo 256: either top within the other's lines
        ld hl,LVD+15
        sub (hl)
        ld hl,LVD+17
        cp (hl)
        jr c,dgn_m
        ld a,(LVD+15)
        ld hl,gn_uy
        sub (hl)
        ld hl,gn_uh
        cp (hl)
        ret nc
dgn_m:
        xor a
        ld (LVD+16),a
        ret
dl_item:                        ; the union SBU into an item of robot DL_K (IX, IY kept): C (the flag) when done (added,
        push ix                 ; or nothing to draw), NC when over 48 x 48 (the caller adds its boxes apart)
        push iy
        call dli0
        pop iy
        pop ix
        ret
dli0:
        ld hl,(SBU)
        ld a,h
        and l
        inc a
        scf
        ret z                   ; (none)
        bit 7,h                 ; (the map's left edge: cut to x 0)
        jr z,dli1
        ld hl,(SBU+2)
        dec hl
        bit 7,h
        scf
        ret nz                  ; (all of it left of the map)
        ld hl,0
dli1:
        res 0,l                 ; (x0 and x1 even: HMMM's bytes)
        ld (SBU),hl
        ex de,hl
        ld hl,(SBU+2)
        inc hl
        res 0,l
        or a
        sbc hl,de
        ld a,h
        or a
        ret nz
        ld a,l
        cp 49
        ret nc
        ld (SBT),a              ; (its width)
        ld hl,(SBU+6)
        ld de,(SBU+4)
        or a
        sbc hl,de
        ld a,h
        or a
        ret nz
        ld a,l
        cp 49
        ret nc
        ld (SBT+1),a            ; (its lines)
        ld a,(DL_K)             ; inside its window?
        if M6_ON
        call dl_wplan           ; (M6S2e) DE = its x, BC = its top, as the items built so far leave it
        else
        call dl_win             ; DE = its x, BC = its top
        endif
        ld a,d
        and e
        inc a
        jr z,dli_rf
        ld hl,(SBU)
        or a
        sbc hl,de
        jr c,dli_rf
        ld a,h
        or a
        jr nz,dli_rf
        ld a,(SBT)
        add a,l
        jr c,dli_rf
        cp 65
        jr nc,dli_rf
        ld hl,(SBU+4)
        or a
        sbc hl,bc
        jr c,dli_rf
        ld a,h
        or a
        jr nz,dli_rf
        ld a,(SBT+1)
        add a,l
        jr c,dli_rf
        cp 49
        ld b,0
        jr c,dli_w
dli_rf:                         ; (refilled: its top 48 lines above the item's last, at least 0; its x the item's centre
        ld hl,(SBU+6)           ; less 24, down to a multiple of 16, at least 0: the item lies inside, 7-22 px each side
        ld de,-48               ; of a walk's)
        add hl,de
        bit 7,h
        jr z,dlr1
        ld hl,0
dlr1:
        ld (SBT+2),hl
        ld a,(SBT)
        srl a
        ld e,a
        ld d,0
        ld hl,(SBU)
        add hl,de
        ld de,-24
        add hl,de
        bit 7,h
        jr z,dlr2
        ld hl,0
dlr2:
        ld a,l
        and 0F0h
        ld l,a
        ld (SBT+4),hl
        if M6_ON
        call rj_m6              ; (M6S2e) map 6 (NZ): DW_X/DW_Y are the window's content, written when its refill runs
        jr nz,dlr3              ;   (dl_wset): an item built before this one, drawn first, finds the window it was cut to
        endif
        ld a,(DL_K)
        call dl_win             ; HL -> its DW_X word
        ld de,(SBT+4)
        ld (hl),e
        inc hl
        ld (hl),d
        ld de,DW_Y-DW_X-1
        add hl,de
        ld de,(SBT+2)
        ld (hl),e
        inc hl
        ld (hl),d
dlr3:
        call dl_load
        ld b,4
dli_w:
        ld a,(DL_K)
        or b
        ld b,a
        ld a,(DL_K)
        push bc
        call sb_bit
        pop bc
        ld hl,DL_M              ; (the robots drawn at their wanted places in it: those built so far and this one)
        or (hl)
        rlca
        rlca
        rlca
        rlca
        or b
        ld b,a
        ld a,(DL_N)
        call dl_pa
        ld hl,(SBU)
        ld (iy+0),l
        ld (iy+1),h
        ld a,(SBT)
        ld (iy+2),a
        ld a,(SBT+1)
        ld (iy+3),a
        ld hl,(SBU+4)
        ld (iy+4),l
        ld (iy+5),h
        ld (iy+6),b
        ld hl,DL_N
        inc (hl)
        scf
        ret
dl_load:                        ; the new window (SBT+4 its x, SBT+2 its top): its cells' tiles into the tile cache now
        ld hl,(SBT+2)           ; (tc_get, loaded if none holds them: outside the tick's VRAM streams, so that its
        call sb_d16             ; commands only look them up)
        ld (SBT+6),a
        ld hl,(SBT+2)
        ld de,47
        add hl,de
        call sb_d16
        ld hl,SBT+6
        sub (hl)
        inc a
        ld b,a                  ; (its rows)
dlo2:
        push bc
        ld hl,(SBT+4)
        call sb_d16
        ld c,a
        ld b,4
dlo3:
        push bc
        ld a,c
        add a,a
        ld c,a
        ld a,0
        adc a,a
        ld b,a                  ; BC = the column x 2
        ld a,(SBT+6)
        call map_word           ; DE = the cell's word
        ld a,d
        and 1
        ld d,a
        call tc_get
        pop bc
        inc c
        djnz dlo3
        ld hl,SBT+6
        inc (hl)
        pop bc
        djnz dlo2
        ret
dl_win:                         ; A = a robot: DE = its window's map x, BC = its top line, HL -> its DW_X word
        add a,a
        ld e,a
        ld d,0
        ld hl,DW_Y
        add hl,de
        ld c,(hl)
        inc hl
        ld b,(hl)
        ld hl,DW_X
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        dec hl
        ret
        if M6_ON
dl_wplan:                       ; (M6S2e) A = a robot: DE = its window's map x, BC = its top, as the list's items built so
        push af                 ;   far leave it. Map 6: the last of them refilled for that robot (dl_worg), else
        call dl_win             ;   DW_X/DW_Y. HL6's top class (tick 579 on the HB-F1XDJ): a late robot's two boxes over
        pop af                  ;   48 x 48 became two items, the new box's refilled; dli_rf wrote the new window into
        call rj_m6              ;   DW_X/DW_Y as it was built, so the old box, drawn first, took the new window's x from
        ret z                   ;   the old window's content: a 28 x 32 patch of colour 0 left beside the robot
        push hl
        push iy
        ld h,a
        ld a,(DL_N)
        or a
        jr z,dwp3
        ld l,a
        ld iy,DL_IT
dwp1:
        ld a,(iy+6)
        and 0Fh
        xor 4
        cp h                    ; (refilled, not a burst's, the robot's: bits 0-3 = 4 + k)
        call z,dl_worg
        push de
        ld de,8
        add iy,de
        pop de
        dec l
        jr nz,dwp1
dwp3:
        pop iy
        pop hl
        ret
dl_wset:                        ; (M6S2e, dls_rf) A = the item IY's robot: DE = its window's x, BC = its top; map 6: the
        call dl_win             ;   item's own window (dl_worg), written to DW_X/DW_Y as its refill runs
        call rj_m6
        ret z                   ; (NZ: map 6)
        call dl_worg
        ld (hl),e
        inc hl
        ld (hl),d
        push de
        ld de,DW_Y-DW_X-1
        add hl,de
        ld (hl),c
        inc hl
        ld (hl),b
        pop de
        ret
dl_worg:                        ; (M6S2e) IY -> a refilled item: DE = its window's map x, BC = its top (dli_rf's rule:
        push hl                 ;   its top 48 lines above the line past its last, at least 0; its x its centre less 24,
        ld l,(iy+4)             ;   at least 0, down to a multiple of 16); HL kept, A spent
        ld h,(iy+5)
        ld e,(iy+3)
        ld d,0
        add hl,de
        ld de,-48
        add hl,de
        bit 7,h
        jr z,dwo1
        ld hl,0
dwo1:
        ld b,h
        ld c,l
        ld a,(iy+2)
        srl a
        ld e,a
        ld d,0
        ld l,(iy+0)
        ld h,(iy+1)
        add hl,de
        ld de,-24
        add hl,de
        bit 7,h
        jr z,dwo2
        ld hl,0
dwo2:
        ld a,l
        and 0F0h
        ld e,a
        ld d,h
        pop hl
        ret
        endif
dl_ptr:                         ; IY -> the item DL_I (A, DE spent)
        ld a,(DL_I)
dl_pa:                          ; IY -> the item A
        add a,a
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld iy,DL_IT
        add iy,de
        ret
dl_rec:                         ; the robots of DL_M: recorded drawn at their wanted places, their ages counted
        ld c,0
dlr_1:
        ld a,c
        call sb_bit
        ld hl,DL_M
        and (hl)
        jr z,dlr_2
        push bc
        ld a,c
        call sb_ents
        call rj_rec
        push iy
        pop hl
        push ix
        pop de
        ld bc,5
        ldir
        pop bc
dlr_2:
        inc c
        ld a,c
        cp SB_N
        jr c,dlr_1
        ret
dl_end:                         ; the list's end (its last copy done): the records first, then the job's end, so that no
        call dl_rec             ; VBL between them sees the new pictures with no job and the old records (F8b2)
        ld a,FAR27_BANK         ; (BM3b) the bursts' records
        ld hl,bu_rec27
        call fx_far
        xor a
        ld (DL_N),a
        ld (ed_job),a
        ld (RJ_CH),a
        ld a,FAR5_BANK
        ld hl,bp_out5
        call fx_far
        jp sb_region

x_rb_step:                      ; (F10f4: msx/liftvdp.asm lv_step, ed_job RB_JOB; the VDP idle) the list's next command
        push ix
        push iy
        if M6_ON
        call rb_rows            ; (M6b2d) map 6: the view's row job first, at the list's safe points
        jr nz,xrs_x
        endif
        xor a                   ; (F10f4c3) RJ_WT: never set since RD2 (the tiles are loaded when the list is built)
        ld (RJ_WT),a
        call dl_step
xrs_x:
        pop iy
        pop ix
        ret
dl_step:                        ; a command issued (or a copy's part), or the list's end
        ld a,(DL_I)
        ld hl,DL_N
        cp (hl)
        jp nc,dl_end
        call dl_ptr             ; IY -> the item
        ld a,(DL_PH)
        or a
        jr z,dls_rf
        dec a
        jp z,dls_bg
        dec a
        jp z,dls_pc
        dec a
        jp z,dls_cb
        jp dls_cs
dls_nx:                         ; (none issued: the next phase at once)
        call dls_adv
        jr dl_step
dls_adv:                        ; the next phase, or the next item
        xor a
        ld (DL_A),a
        ld (DL_B),a
        ld (RJ_FP),a
        ld hl,DL_PH
        inc (hl)
        ld a,(hl)
        cp 5
        ret c
        ld (hl),0
        ld hl,DL_I
        inc (hl)
        ret
dls_rf:                         ; 0: the window from the tile cells (its flag), a cell's lines in the window a command
        bit 3,(iy+6)            ; (BM3b) a burst's item: the tile cells under it into the scratch (msx/far27.asm bu_fill)
        jp nz,dls_bf
        bit 2,(iy+6)
        jr z,dls_nx
        ld a,(DL_A)
        cp 48
        jr nc,dls_nx
        ld a,(iy+6)
        and 3
        if M6_ON
        call dl_wset            ; (M6S2e) DE = its x, BC = its top (map 6: the item's own, written to DW_X/DW_Y now)
        else
        call dl_win             ; DE = its x, BC = its top
        endif
        ld a,(DL_A)
        ld l,a
        ld h,0
        add hl,bc               ; HL = the line's map line
        ld a,l
        and 15
        ld (SBT),a              ; (its first line in the tile)
        neg
        add a,16
        ld b,a
        ld a,(DL_A)
        neg
        add a,48
        cp b
        jr c,dlf1
        ld a,b
dlf1:
        ld (SBT+1),a            ; (its lines)
        call sb_d16
        ld (SBT+2),a            ; (the map row)
        ex de,hl
        call sb_d16
        ld hl,DL_B
        add a,(hl)              ; (the map column)
        add a,a
        ld c,a
        ld a,0
        adc a,a
        ld b,a
        ld a,(SBT+2)
        call map_word           ; DE = the cell's word
        ld a,d
        and 1
        ld d,a
        ld hl,tc_slot
        add hl,de
        ld a,(hl)               ; its slot (loaded when the list was built: dl_load)
        ld c,a
        inc a
        jr z,dlf_sk             ; (none: skipped; I, not seen)
        ld a,c
        and 15
        rlca
        rlca
        rlca
        rlca
        ld (cmd_p),a            ; SX = 16 (the slot mod 16)
        ld a,c
        and 0F0h
        ld hl,SBT
        add a,(hl)
        ld (cmd_p+2),a          ; SY = 512 + 16 (the slot / 16) + its first line
        ld a,2
        ld (cmd_p+3),a
        ld a,(iy+6)
        and 3
        rrca
        rrca
        ld b,a
        ld a,(DL_B)
        rlca
        rlca
        rlca
        rlca
        add a,b
        ld (cmd_p+4),a          ; DX = 64k + 16 x the column
        ld a,(DL_A)
        if M6_ON
        call rj_lo
        else
        add a,DW_VY&255
        endif
        ld (cmd_p+6),a          ; DY = 720 + its line in the window
        if M6_ON
        call rj_hi
        else
        ld a,DW_VY/256
        endif
        ld (cmd_p+7),a
        ld a,16
        ld (cmd_p+8),a
        ld a,(SBT+1)
        ld (cmd_p+10),a
        call dlf_adv
        ld a,0D0h               ; (HMMM)
        jp sb_go
dlf_sk:
        call dlf_adv
        jp dl_step
dlf_adv:                        ; the next cell: the next column; past the last, the next lines
        ld hl,DL_B
        inc (hl)
        ld a,(hl)
        cp 4
        ret c
        ld (hl),0
        ld a,(SBT+1)
        ld hl,DL_A
        add a,(hl)
        ld (hl),a
        ret
dls_bf:
        ld a,FAR27_BANK
        ld hl,bu_fill27
        call fx_far
        ret nc
        jp dls_nx
dls_bp:                         ; (BM3b) after the robots, the bursts that meet the item (msx/far27.asm bu_pc)
        ld a,FAR27_BANK
        ld hl,bu_pc27
        call fx_far
        ret nc
        jp dls_nx
dls_bg:                         ; 1: the window's part under the item into the scratch
        call dls_adv
        bit 3,(iy+6)            ; (BM3b) a burst's item: no window (bu_fill filled the scratch)
        jp nz,dl_step
        ld a,(iy+6)
        and 3
        push af
        call dl_win             ; DE = its x, BC = its top
        ld l,(iy+0)
        ld h,(iy+1)
        or a
        sbc hl,de
        pop af
        rrca
        rrca
        add a,l
        ld (cmd_p),a            ; SX = 64k + x0 - its x
        ld l,(iy+4)
        ld h,(iy+5)
        or a
        sbc hl,bc
        ld a,l
        if M6_ON
        call rj_lo
        else
        add a,DW_VY&255
        endif
        ld (cmd_p+2),a          ; SY = 720 + y0 - its top
        if M6_ON
        call rj_hi
        else
        ld a,DW_VY/256
        endif
        ld (cmd_p+3),a
        ld a,DS_X
        ld (cmd_p+4),a
        if M6_ON
        xor a
        call rj_lo
        else
        ld a,DS_Y&255
        endif
        ld (cmd_p+6),a
        if M6_ON
        call rj_hi
        else
        ld a,DS_Y/256
        endif
        ld (cmd_p+7),a
        ld a,(iy+2)
        ld (cmd_p+8),a
        ld a,(iy+3)
        ld (cmd_p+10),a
        ld a,0D0h               ; (HMMM)
        jp sb_go
dls_pc:                         ; 2: each robot's pieces meeting the item, in order (LMMM TIMP; the flash TNOT, then TOR):
        ld a,(DL_A)             ; at its wanted place when the list draws it there by now (the flags' bits 4-5), else
        cp SB_N                 ; where it is drawn
        jp nc,dls_bp
        call sb_bit
        ld b,a
        ld a,(iy+6)
        rrca
        rrca
        rrca
        rrca
        and b
        push af
        ld a,(DL_A)
        call sb_ents            ; IX -> drawn, IY -> wanted
        pop af
        jr z,dlp1
        push iy
        pop ix
dlp1:
        ld a,(ix+0)
        and (ix+1)
        inc a
        jr z,dlp_nr             ; (none)
        ld a,(DL_B)
        call rj_pc              ; RJP = the piece (NC: no more)
        jr nc,dlp_nr
        call dl_ptr
        call dl_clip
        jr nc,dlp_np
        ld a,(ix+4)
        rlca
        jr nc,dlp_i
        ld hl,RJ_FP
        ld a,(hl)
        xor 1
        ld (hl),a
        ld a,09Ch               ; (LMMM TNOT; the same piece's TOR at the next call)
        jp nz,sb_go
        ld hl,DL_B
        inc (hl)
        ld a,09Ah               ; (LMMM TOR)
        jp sb_go
dlp_i:
        ld hl,DL_B
        inc (hl)
        ld a,098h               ; (LMMM TIMP)
        jp sb_go
dlp_np:
        xor a
        ld (RJ_FP),a
        ld hl,DL_B
        inc (hl)
        jp dl_step
dlp_nr:
        xor a
        ld (DL_B),a
        ld (RJ_FP),a
        ld hl,DL_A
        inc (hl)
        jp dl_step
dl_clip:                        ; cmd_p's LMMM for the piece RJP of the entry IX cut to the item IY (SBU: px, py, cx0, cy0);
        ld a,(RJP)              ; NC: none of it there
        ld e,a
        ld d,0
        ld l,(ix+0)
        ld h,(ix+1)
        add hl,de
        ld (SBU),hl             ; (px)
        ld e,(iy+0)
        ld d,(iy+1)
        call sb_max
        ld (SBU+4),hl           ; (cx0)
        ld a,(RJP+2)
        ld e,a
        ld d,0
        ld hl,(SBU)
        add hl,de
        push hl
        ld l,(iy+0)
        ld h,(iy+1)
        ld e,(iy+2)
        ld d,0
        add hl,de
        ex de,hl
        pop hl
        call sb_min             ; (cx1)
        ld de,(SBU+4)
        or a
        sbc hl,de
        jp c,dcl_no
        jp z,dcl_no
        ld a,l
        ld (cmd_p+8),a          ; NX
        ld hl,(SBU+4)
        ld de,(SBU)
        or a
        sbc hl,de
        ld a,(RJP+4)
        add a,l
        ld (cmd_p),a            ; SX = its VRAM x + cx0 - px
        ld hl,(SBU+4)
        ld e,(iy+0)
        ld d,(iy+1)
        or a
        sbc hl,de
        ld a,l
        add a,DS_X
        ld (cmd_p+4),a          ; DX = the scratch's x + cx0 - x0
        ld a,(RJP+1)
        ld e,a
        ld d,0
        ld l,(ix+2)
        ld h,(ix+3)
        add hl,de
        ld (SBU+2),hl           ; (py)
        ld e,(iy+4)
        ld d,(iy+5)
        call sb_max
        ld (SBU+6),hl           ; (cy0)
        ld a,(RJP+3)
        ld e,a
        ld d,0
        ld hl,(SBU+2)
        add hl,de
        push hl
        ld l,(iy+4)
        ld h,(iy+5)
        ld e,(iy+3)
        ld d,0
        add hl,de
        ex de,hl
        pop hl
        call sb_min             ; (cy1)
        ld de,(SBU+6)
        or a
        sbc hl,de
        jr c,dcl_no
        jr z,dcl_no
        ld a,l
        ld (cmd_p+10),a         ; NY
        ld hl,(SBU+6)
        ld de,(SBU+2)
        or a
        sbc hl,de               ; (cy0 - py)
        ld a,(RJP+5)            ; (F10f4) its line: 0-31 page 0's, 128 + l page 1's 256 + l
        if M6_ON
        call rj_ln
dcl1:
        else
        ld e,a
        ld d,0
        bit 7,a
        jr z,dcl1
        res 7,e
        inc d
dcl1:
        endif
        add hl,de
        ld (cmd_p+2),hl         ; SY
        ld hl,(SBU+6)
        ld e,(iy+4)
        ld d,(iy+5)
        or a
        sbc hl,de
        ld a,l
        if M6_ON
        call rj_lo
        else
        add a,DS_Y&255
        endif
        ld (cmd_p+6),a          ; DY = the scratch's line + cy0 - y0
        if M6_ON
        call rj_hi
        else
        ld a,DS_Y/256
        endif
        ld (cmd_p+7),a
        scf
        ret
dcl_no:
        or a
        ret
dls_cb:                         ; 3: the V9938's page being built (none while its build is parked before the item's lines:
                                ;   its bands to come copy them from the page shown; msx/far17.asm's rule)
        call dl_cg7             ; (F12c27) map 7, (F12c33) map 6 too: first the cages in front of the item (NZ: a command)
        ret nz
        ld a,(DL_A)
        or a
        jr nz,dcb_x
        inc a
        ld (DL_A),a
        call dl_cut
        jp nc,dls_nx
        ld a,(bp_pk)
        or a
        jr z,dcb_g
        ld a,(iy+4)
        ld e,a
        add a,(iy+3)
        jr nc,dcb_k
        jr nz,dcb_g
dcb_k:
        ld a,(bp_sv+6)
        ld hl,bp_sv+10
        add a,(hl)
        ld b,a
        ld a,e
        cp b
        jp nc,dls_nx
dcb_g:
        ld c,1
        call dl_gc
dcb_x:
        call sb_vmcp            ; (NC: a part issued, more to come; C: its last part issued)
        ret nc
        jp dls_adv
dls_cs:                         ; 4: the page shown (its first call: SB_E, the item's robot's cells the page holds now)
        ld a,(DL_A)
        or a
        jr nz,dcs_x
        inc a
        ld (DL_A),a
        bit 3,(iy+6)            ; (BM3b) a burst's item: no robot's cells
        jr nz,dcs_bu
        ld a,(iy+6)
        and 3
        push af
        call sb_ents
        ld de,0
        ld a,(iy+0)
        and (iy+1)
        inc a
        jr z,dcs1
        push iy
        pop hl
        call sb_hm
dcs1:
        pop af
        call sb_eptr
        ld (hl),d
        inc hl
        ld (hl),e
dcs_bu:
        call dl_ptr
        call dl_cut
        jp nc,dls_nx
        ld c,0
        call dl_gc
dcs_x:
        call sb_vmcp
        ret nc
        jp dls_adv
dl_cut:                         ; the item IY's copy cut to the columns the page holds (sb_held): SBU its map x (word),
        call sb_held            ; SBU+2 its width, SBU+3 its x in the scratch; NC when none of it is held
        push hl
        ld l,(iy+0)
        ld h,(iy+1)
        call sb_max
        ld (SBU),hl
        ld e,(iy+2)
        ld d,0
        ld l,(iy+0)
        ld h,(iy+1)
        add hl,de
        pop de
        call sb_min
        ld de,(SBU)
        or a
        sbc hl,de
        jr c,dcu_no
        jr z,dcu_no
        ld a,l
        ld (SBU+2),a
        ld hl,(SBU)
        ld e,(iy+0)
        ld d,(iy+1)
        or a
        sbc hl,de
        ld a,l
        add a,DS_X
        ld (SBU+3),a
        if M6_ON
        jp dl_rcut
        else
        scf
        ret
        endif
dcu_no:
        or a
        ret
        if M6_ON
dl_rcut:                        ; (M6b2c) the item IY's lines: SBU+4 its first page line, SBU+5 its lines, SBU+6 that line's
        ld a,(iy+4)             ; in the scratch. Map 6 (the ring): cut to the rows the ring holds now (dr0-dr1): a ring row
        ld (SBU+4),a            ; the vertical scroll gave to another map row since the list was built must not take the
        ld a,(iy+3)             ; robot's lines (M6b2b's misses: a robot's legs over the view's new top rows); rows it
        ld (SBU+5),a            ; brought in are drawn by the list sb_stale starts. NC when none of the item is held
        xor a
        ld (SBU+6),a
        call rj_m6
        scf
        ret z                   ; (map 5: uncut)
        ld a,(dr0)
        call sb_x16
        ld e,(iy+4)
        ld d,(iy+5)
        call sb_max             ; HL = the cut's top (map line)
        push hl
        ld a,(dr1)
        inc a
        call sb_x16
        ex de,hl                ; DE = the ring's end
        ld l,(iy+4)
        ld h,(iy+5)
        ld c,(iy+3)
        ld b,0
        add hl,bc
        call sb_min             ; HL = the cut's end
        pop de
        or a
        sbc hl,de
        jr c,drc_no
        jr z,drc_no
        ld a,l
        ld (SBU+5),a
        ld a,e
        ld (SBU+4),a
        ld l,(iy+4)
        ld h,(iy+5)
        ex de,hl
        or a
        sbc hl,de
        ld a,l
        ld (SBU+6),a
        scf
        ret
drc_no:
        or a
        ret
        endif
dl_gc:                          ; C = the page (0 shown, 1 being built): gc_* for the item IY's copy (dl_cut's SBU)
        xor a
        ld (gc_dir),a
        ld (gn_part),a
        ld (vm_vp),a
        ld a,c
        ld (gc_pg),a
        ld hl,(SBU)
        ld (gc_x),hl
        ld a,(iy+4)
        ld (gc_y),a
        ld a,(iy+3)
        ld (gc_h),a
        ld a,(SBU+2)
        ld (gc_w),a
        ld a,(SBU+3)
        ld (gc_ox),a
        if M6_ON
        ld a,(SBU+4)            ; (M6b2c) the lines dl_cut kept (dl_rcut)
        ld (gc_y),a
        ld a,(SBU+5)
        ld (gc_h),a
        call rj_hl
        ld a,(SBU+6)
        ld e,a
        ld d,0
        add hl,de
        else
        ld hl,DS_Y
        endif
        ld (gc_oy),hl
        ret

rj_pc:                          ; (F10f4) IX -> an entry, A = a piece's index: RJP = that piece (the body's first, then the
        ld c,a                  ; flame's; the body 16 lines lower under a flame), C (the flag); NC when none
        ld a,(ix+4)
        and 15
        call rj_pl
        ld a,c
        cp (hl)
        jr nc,rjp_f
        ld b,0
        ld a,(ix+4)
        and 070h
        jr z,rjp_c
        ld b,16
        jr rjp_c
rjp_f:
        sub (hl)
        ld c,a
        ld a,(ix+4)
        and 070h
        ret z
        rrca
        rrca
        rrca
        rrca
        add a,8
        call rj_pl
        ld a,c
        cp (hl)
        ret nc
        ld b,0
rjp_c:
        inc hl
        ld a,c
        add a,a
        add a,c
        add a,a
        ld e,a
        ld d,0
        add hl,de
        ld de,RJP
        ld a,(hl)
        ld (de),a
        inc hl
        inc de
        ld a,(hl)
        add a,b
        ld (de),a
        inc hl
        inc de
        ld bc,4
        ldir
        scf
        ret
        if M6_ON
; --- (M6b2b) map 6: the windows and the scratch at page 3's line RJ_VY6, the pictures at rb_sl6's places, the region at RG6
rj_m6:                          ; NZ on map 6, Z on map 5 (maps 5-6 here: st_map's bit 1); every register kept
        push hl
        ld hl,st_map
        bit 1,(hl)
        pop hl
        ret
rj_lo:                          ; A += the windows' first line's low byte (DW_VY's, map 6's RJ_VY6's)
        call rj_m6
        jr nz,rjlo6
        add a,DW_VY&255
        ret
rjlo6:
        add a,RJ_VY6&255
        ret
rj_hi:                          ; A = its high byte
        call rj_m6
        ld a,DW_VY/256
        ret z
        ld a,RJ_VY6/256
        ret
rj_hl:                          ; HL = the line
        ld hl,DW_VY
        call rj_m6
        ret z
        ld hl,RJ_VY6
        ret
rj_ln:                          ; A = a piece's line byte: DE = its line (map 5: 0-31 page 0's, 128 + l page 1's 256 + l; map 6:
        ld e,a                  ; 768 + A)
        ld d,0
        call rj_m6
        jr z,rjln5
        ld d,3
        cp 208                  ; (M6b2e) 208-255: page 2's lines 720-767 (512 + A), the tile slots rb_h6 holds
        ret c
        dec d
        if M7_ON
        push af                 ; (F12c38) map 7: the shelf at row 15 (rb_h6): lines 752-767, 512 + 32 + A
        ld a,(st_map)
        cp 7
        jr nz,rjln7
        ld a,e
        add a,32
        ld e,a
rjln7:
        pop af
        endif
        ret
rjln5:
        bit 7,a
        ret z
        res 7,e
        inc d
        ret
rb_lend:                        ; (M6b2c: msx/cagevdp.asm x_cg_tick, ed_job RB_JOB) map 6: Z when the list lends the channel
        ld a,(st_map)           ; to a cage's job: ed_job 0, RJ_CH kept RB_JOB (the list waits; cj6a or x_cg_tick's cgt_rb
        cp 6                    ; gives it back). Only between its commands where no copy is part done: phases 0-2 (the
        if M7_ON                ; (F12a) maps 6 and 7, the vertical maps (st_map >= 6)
        ret c
        else
        ret nz                  ; window and the scratch, page 3's, which no cage job touches: M6b2b's proof; each
        endif
        ld a,(DL_PH)            ; command sets cmd_p whole), a page's copy (3-4) before its first call, or the list's end
        cp 3                    ; (the VDP may still run the list's last command: the cage's first waits for it, the
        jr c,rblnd              ; feed's rule)
        ld a,(DL_A)
        or a
        ret nz
        if M7_ON
        ld a,(DL_B)             ; (F12c39) phase 3 before its copy with dl_cg7 under way (DL_B 1-15: its block and part)
        or a                    ;   is no safe point: the cage's job (msx/cagevdp.asm cg_swap) moves the blocks among LVD
        ret nz                  ;   and CG2-CG4, and dl_cg7 went on in a slot holding another block: the cage's picture
        endif                   ;   was never put over the scratch, and the copy erased the cage's bars (the climb's strips)
rblnd:
        xor a
        ld (ed_job),a
        ret
        if M6_ON
rb_rows:                        ; (M6b2d, x_rb_step; policy E, m6s1.md 5: the rows never held back by a list) map 6: at the
        call rj_m6              ; list's safe points (rb_lend's: page 3's phases 0-2, a page's copy before its first call,
        ret z                   ; the list's end) the view's row job (msx/vscroll_far.asm x_vrows) is served first, with
        ld a,(is9958)           ; ed_job 0 as feed_step serves it, RB_JOB again after (RJ_CH kept). Not while the V9958's
        or a                    ; column is under way (feed_step serves it first). NZ: the row job issued (the VDP busy)
        jr z,rbr8
        ld a,(cj_row)
        cp CJ_END
        jr c,rbr_no
rbr8:
        call rb_lend
        jr nz,rbr_no            ; (no safe point: Z, the list's command)
        ld a,FAR2_BANK
        ld hl,v_rows
        call fx_far             ; NZ while the row job has work
        push af
        ld a,(ed_job)           ; (the channel back to the list unless the row's end started another job: x_ed_feed
        or a                    ;   gives it back at that job's end, RJ_CH kept)
        jr nz,rbr9
        ld a,RB_JOB
        ld (ed_job),a
rbr9:
        pop af
        ret
rbr_no:
        xor a
        ret
        endif
rj_any:                         ; A: the region's flag (LV_ANY; map 6's RG6+5)
        call rj_m6
        jr nz,rjany6
        ld (LV_ANY),a
        ret
rjany6:
        ld (RG6+5),a
        ret
RJ_H6:     equ 13*16+9          ; (M6b2e) the tile cache's row 13, columns 9-12 (page 2's x 144-207 of lines 720-735)
RJ_H6N:    equ 4
RJ_H7:     equ 15*16+9          ; (F12c38) map 7's: row 15, columns 9-12 (page 2's x 144-207 of lines 752-767)
rb_h6:                          ; (M6b2e, x_rb_load, map 6) RJ_H6N slots from RJ_H6 held (tc_ref 2, no tile: rj_hold's
        ld c,RJ_H6              ;   way). With two robots live (RB_CAP 2) the second window takes x 64-127 of lines
        if M7_ON                ; (F12c38) map 7: row 13's slots are CG3's and CG4's caches' (msx/cagevdp.asm, x 140-207 of
        ld a,(st_map)           ;   lines 656-751), whose rings drew over slabs 16 and 27 there (the dome robots' pieces
        cp 7                    ;   shown as the shaft's cells: F12c38's heads and flash heads); the shelf goes to row
        jr nz,rbh0              ;   15, whose tiles the cache places elsewhere (rbl6 and rj_ln: line byte + 32)
        ld c,RJ_H7
rbh0:
        endif
        ld b,RJ_H6N             ;   864-911, where M6b2b's homes kept five slabs: its refills drew the window's tiles
rbh1:                           ;   into them (M6b2e's first class of misses). Page 3 has no room left for them, so
        push bc                 ;   tools/robot6homes.py puts what page 3 cannot hold in these slots (rj_ln: lines 720-767)
        ld a,c
        ld l,a
        ld h,0
        ld de,tc_ref
        add hl,de
        ld (hl),2
        ld l,a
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
        jr z,rbh2
        ld hl,tc_slot
        add hl,de
        ld (hl),0FFh
rbh2:
        pop bc
        inc c
        djnz rbh1
        ret
rbl6:                           ; (x_rb_load) map 6: the slab's entry copied to DL+8 with its place from rb_sl6, IY -> it
        call rj_m6
        ret z
        push hl
        ld (DL+16),iy
        push iy
        pop hl
        ld de,DL+8
        ld bc,8
        ldir
        ld hl,(DL+18)
        ld de,DL+8
        ld bc,3
        ldir
        ld (DL+18),hl
        if M7_ON
        push af                 ; (F12c38) map 7: a slab homed on page 2 (rb_sl6's line 208) goes to row 15, 32 lines
        ld a,(st_map)           ;   lower (rb_h6, rj_ln)
        cp 7
        jr nz,rbl6m
        ld a,(DL+10)
        cp 2
        jr nz,rbl6m
        ld a,(DL+9)
        add a,32
        ld (DL+9),a
rbl6m:
        pop af
        endif
        ld iy,DL+8
        pop hl
        ret
rbl6e:
        call rj_m6
        ret z
        ld iy,(DL+16)
        ret
        if M6_ON
; --- (M6c4: msx/boss6.asm b6_susp, through fx_far; no list waiting or under way) map 6: RB5's slabs whose homes lie at
; page 3's line 864 or below loaded again, x_rb_load's way (the others' bytes passed over). In the fight $2C's gun's
; home (page 3's x 168 of line 864 on: msx/boss6.asm B6H_GX) overwrites the slabs at x 176 (the dome robots' poses
; 5-7) while no dome robot is drawn: the Expert's ride misses (M6c3d 2). DL + 8 to DL + 19: rbl6's scratch
x_rb_rl6:
        if V9K                  ; (jy2: as x_rb_load)
        ret
        else
        ld hl,rb_sl6
        ld (DL+18),hl
        ld a,(sh_8)
        push af
        ld a,RB5_BANK
        call map8
        ld iy,08000h+6
        ld hl,08000h+RB5_DATA
        ld b,RB5_SLABS
rrl1:
        push bc
        call rbl6
        ld e,(iy+1)
        ld d,(iy+2)
        push hl
        ld hl,-864
        add hl,de
        pop hl
        jr c,rrl3
        ld a,(iy+3)             ; (passed over: its bytes, its width / 2 a line)
        srl a
        ld e,a
        ld d,0
        ld b,(iy+4)
rrl2:
        add hl,de
        djnz rrl2
        jr rrl5
rrl3:
        ld b,(iy+4)
rrl4:
        push bc
        push de
        push hl
        ld a,e                  ; A = A16-A14, HL = A13-A0 (x_rb_load's)
        rla
        ld a,d
        rla
        and 7
        push af
        ld a,e
        and 127
        srl a
        ld h,a
        ld a,e
        rrca
        and 128
        ld l,a
        ld a,(iy+0)
        srl a
        or l
        ld l,a
        pop af
        call vram_ati
        pop hl
        ld a,(iy+3)
        srl a
        ld b,a
        ld c,VDP_DATA
        call outi_b
        pop de
        inc de
        pop bc
        djnz rrl4
rrl5:
        call rbl6e
        ld bc,8
        add iy,bc
        pop bc
        djnz rrl1
        pop af
        jp map8
        endif
        endif
sbr6:                           ; (sb_region) map 6: the union SBU as the region at RG6 (sbr3's way)
        ld a,FAR27_BANK         ; (M6S2h) the bombs' bursts drawn too (and wanted while the list runs): the other VDP
        ld hl,bu_reg27          ; objects wait for them as for the robots (msx/far27.asm bu_reg)
        call fx_far
        ld hl,(SBU)
        ld a,h
        and l
        inc a
        jr nz,sbr7
        ld (RG6+3),a
        ld (RG6+5),a
        ret
sbr7:
        ld (RG6),hl
        ld a,(SBU+4)
        ld (RG6+2),a
        ld de,(SBU)
        ld hl,(SBU+2)
        call sb_cap
        ld (RG6+3),a
        ld de,(SBU+4)
        ld hl,(SBU+6)
        call sb_cap
        ld (RG6+4),a
        ld a,1
        ld (RG6+5),a
        ret
dl_ob6:                         ; (dl_obst) map 6: NZ when the union SBU meets a cage's job's union while that job is under
        push ix                 ; way (ed_job 72-78, LVD+5: its union is on the pages only at its end) or a cage's box drawn
        push iy                 ; (LVD, CG2: x word, line, width, lines): the item waits a tick (both ways: the cages' job
                                ; waits for the region, cv_obst). (M6S2d B2, E's rule 2) Before, any cage job under way held
                                ; every item back: a ride's back-to-back jobs kept the robots 11 ticks late (RJ_AMX)
        ld hl,(SBU)
        bit 7,h
        jr z,dob6a
        ld hl,0
dob6a:
        ld (RG6+6),hl
        ex de,hl
        ld hl,(SBU+2)
        call sb_cap
        ld (RG6+9),a
        ld a,(SBU+4)
        ld (RG6+8),a
        ld de,(SBU+4)
        ld hl,(SBU+6)
        call sb_cap
        ld (RG6+10),a
        ld ix,RG6+6
        ld a,(ed_job)
        sub 72
        cp 7
        jr nc,dob6c
        ld iy,LVD+5             ; (the job's union: map x, line, width, lines: rg_meet's layout)
        call rg_meet
        jr nz,dob6y
dob6c:                          ; (F12c27) map 7, (F12c33) map 6 too: an item over a drawn cage's box goes on; dl_cg7 draws
                                ;   the cage over it (the job's union under way above still holds it: one job's length), the
                                ;   arcade's order (REA: the lifts after list 1). Before, map 6's items waited for LVD's and
                                ;   CG2's boxes, and cv_obst refused a cage's job over RG6: cvo_no's want of none then made
                                ;   cg_try erase the cage under a dome robot for 3 s (F12c32, the FS-A1GT's 12)
        ld a,(ED_PH)            ; (M6S2h) the crates' explosion (msx/boom.asm: bm_on 2-3, its box at ED_PH+3 and +5,
        or a                    ; BM_W x BM_H; while ED-209 has not come), as lv_obst's rule on the other maps: the
        jr nz,dob6x             ; item waits. Before, a robot's copies went over its pictures (the Expert's x 126-133)
        ld a,(BM_ON)
        or a
        jr z,dob6x
        ld e,BM_H               ; (the box on the stack, rg_meet's layout: x word, line, width, lines)
        push de
        ld a,(ED_PH+5)
        ld c,a
        ld b,BM_W
        push bc
        ld hl,(ED_PH+3)
        push hl
        ld iy,0
        add iy,sp
        call rg_meet
        pop hl
        pop bc
        pop de
        jr nz,dob6y
dob6x:
        pop iy
        pop ix
        xor a
        ret
dob6y:
        pop iy
        pop ix
        or 1
        ret
rg_meet:                        ; IX, IY -> two boxes (x word, page line, width, lines; IY's width 0: none): NZ when they meet
        ld a,(iy+3)             ; (the lines modulo 256)
        or a
        ret z
        ld l,(ix+0)
        ld h,(ix+1)
        ld e,(ix+3)
        ld d,0
        add hl,de
        ld e,(iy+0)
        ld d,(iy+1)
        or a
        sbc hl,de
        jr c,rgm_n
        jr z,rgm_n
        ld l,(iy+0)
        ld h,(iy+1)
        ld e,(iy+3)
        ld d,0
        add hl,de
        ld e,(ix+0)
        ld d,(ix+1)
        or a
        sbc hl,de
        jr c,rgm_n
        jr z,rgm_n
        ld a,(iy+2)
        sub (ix+2)
        cp (ix+4)
        jr c,rgm_y
        ld a,(ix+2)
        sub (iy+2)
        cp (iy+4)
        jr c,rgm_y
rgm_n:
        xor a
        ret
rgm_y:
        or 1
        ret
dl_cgm:                         ; (F12c24: msx/cagevdp.asm cg_job, through fx_far) maps 6-7: NZ when the cage job's union
        ld a,(RJ_CH)            ;   (LVD+5: map x word, page line, width, lines) meets an item of the list under way not yet
        or a                    ;   copied: DL_I's (any phase: its window, its scratch, its copies) and the ones after it.
        ret z                   ;   F12c23: an item composed from the window, a cage drawn there, then the item's copy over
        push ix                 ;   it (the Expert's box at x 17-33). With dl_ob6 at the build the two keep their order:
        push iy                 ;   no item is built over a cage drawn or a cage job under way, and no cage job starts over
        ld a,(DL_I)             ;   an item not yet copied
dcgm1:
        ld hl,DL_N
        cp (hl)
        jr nc,dcgm_n
        push af
        call dl_pa              ; IY -> the item A
        ld l,(iy+0)             ; (the item in rg_meet's layout at RG6+6, dl_ob6's: x word, page line, width, lines)
        ld h,(iy+1)
        bit 7,h
        jr z,dcgm2
        ld hl,0
dcgm2:
        ld (RG6+6),hl
        ld a,(iy+4)
        ld (RG6+8),a
        ld a,(iy+2)
        ld (RG6+9),a
        ld a,(iy+3)
        ld (RG6+10),a
        ld ix,RG6+6
        ld iy,LVD+5
        call rg_meet
        pop bc                  ; (B = the item; the flags kept)
        jr nz,dcgm_y
        ld a,b
        inc a
        jr dcgm1
dcgm_n:
        xor a
dcgm_y:
        pop iy
        pop ix
        ret
        endif
dl_cg7:                         ; (F12c27) map 7, phase 3's start (DL_B its state: bits 2-3 the block LVD, CG2, CG3, CG4; bits 0-1
        ld a,(st_map)           ;   the part): for each cage block whose box drawn meets the item, the scratch's overlap
;   (F12c33: maps 6 and 7, every build)
        cp 6                    ;   into the block's cache (HMMM: the map cells and robots under the cage, so its next job
        jr c,dcg_no             ;   restores them), then the cage's picture over the scratch (LMMM TIMP): both copies show
        push ix                 ;   the cage in front of the dome robots, as the arcade's (REA: draw_1c fills list 1, which
        call dcg_go             ;   sprites_build copies before the lifts' $FFB61E). NZ: a command issued; Z: none left
        pop ix
        ret
dcg_no:
        xor a
        ret
dcg_go:
        ld a,(DL_B)
        if M7_ON
        cp 16                   ; (F12c29: four blocks)
        else
        cp 8                    ; (F12c33, M7_ON 0: map 6's two blocks, LVD and CG2)
        endif
        jr nc,dcg_no
        rrca
        rrca
        and 3
        ld ix,LVD
        jr z,dcg1
        ld ix,CG2
        if M7_ON
        dec a
        jr z,dcg1
        ld ix,CG3
        dec a
        jr z,dcg1
        ld ix,CG4
        endif
dcg1:
        ld a,(DL_B)             ; (F12c28) the cache's parts (0, 1) take the overlap with the item's copy only (dcg_cut):
        and 3                   ;   where dl_cut cuts the copy (the page's columns, the ring's rows) the page keeps what it
        cp 2                    ;   shows, and so must the cache, or the cage's next job shows a robot never drawn there
        jr nc,dcg1p             ;   (lift 6's x 45-49). The picture (2) goes over the whole overlap in the scratch
        or a                    ; (F12c29) part 0: a box drawn that misses the item's whole rectangle misses its copy
        jr nz,dcg1q             ;   too: the next block at once, without dl_cut (dcg_box: the cheap test)
        call dcg_box
        jr nc,dcg_nb
dcg1q:
        call dcg_cut
        jr c,dcg1c
        ld a,(DL_B)             ; (none of the copy in the box: the picture)
        or 3
        dec a
        ld (DL_B),a
dcg1p:
        call dcg_box            ; C: the overlap (SBT: its first map x (word), width, first row in the item, first row
        jr nc,dcg_nb            ;   in the box, rows)
        jp dcg_p
dcg1c:
        ld a,(DL_B)
        and 3
        jr z,dcg_c0
        jp dcg_c1
dcg_nb:                         ; (the next block)
        ld a,(DL_B)
        or 3
        inc a
        ld (DL_B),a
        jr dcg_go
dcg_c0:                         ; the cache: the overlap's rows from its ring line (one copy, or to the ring's end)
        call dcg_line
        ld e,a
        ld a,(SBT+5)
        ld d,a
        add a,e
        cp CG_RN+1
        ld c,0
        ld b,2
        jr c,dcg_cc
        ld a,CG_RN
        sub e
        ld d,a
        ld b,1
        jr dcg_cc
dcg_c1:                         ; the rest from the ring's line 0
        call dcg_line
        ld e,a
        ld a,CG_RN
        sub e
        ld c,a
        ld a,(SBT+5)
        sub c
        ld d,a
        ld e,0
        ld b,2
dcg_cc:                         ; E = the cache's ring line, D = the rows, C = the overlap's rows before them, B = the next part
        ld a,(DL_B)
        and 0Ch
        or b
        ld (DL_B),a
        ld a,d
        ld (cmd_p+10),a         ; NY
        ld l,e
        ld h,0
        ld de,CG_CY
        add hl,de
        ld (cmd_p+6),hl         ; DY: the cache's line
        ld a,(SBT+3)
        add a,c
        ld l,a
        ld h,0
        ld de,RJ_VY6
        add hl,de
        ld (cmd_p+2),hl         ; SY: the scratch's line
        ld hl,(SBT)
        call dcg_sx
        ld (cmd_p),a            ; SX: the scratch's column
        ld hl,(SBT)             ; DX: the block's cache x + the overlap's column in the box drawn
        ld e,(ix+0)
        ld d,(ix+1)
        or a
        sbc hl,de
        ld c,l
        ld a,(ix+12)
        ld b,CG_CX1
        rlca
        jr nc,dcg_x6
        rlca                    ; (F12c29) bits 7 and 6: CG4's cache, CG_CX3
        jr nc,dcg_cx
        ld b,CG_CX3
        jr dcg_cx
dcg_x6:
        ld b,CG_CX2
        rlca
        jr c,dcg_cx
        ld b,CG_CX0
dcg_cx:
        ld a,b
        add a,c
        ld (cmd_p+4),a
        ld a,(SBT+2)
        ld (cmd_p+8),a          ; NX
        ld a,0D0h               ; (HMMM)
dcg_cmd:
        call sb_go
        or 1
        ret
dcg_p:                          ; the picture over the overlap (LMMM TIMP), its columns cut to the picture's 32: its column 0
        ld a,(DL_B)             ;   at the lift's x - 271 (map x; lift slot k's x at LF_RAM + 14 k + 2)
        and 0Ch
        add a,4
        ld (DL_B),a
        ld a,(ix+12)
        and 15
        ld l,a
        ld h,0
        ld e,l
        ld d,h
        add hl,hl
        add hl,de
        add hl,hl
        add hl,de
        add hl,hl
        ld de,LF_RAM+2
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld hl,-271
        add hl,de
        ld (SBU),hl             ; (its column 0's map x; SBU is free before dl_cut)
        ld de,(SBT)
        call dcg_max            ; HL = its first x
        ld (SBU+2),hl
        ld de,(SBU)
        or a
        sbc hl,de
        ld a,l
        ld (cmd_p),a            ; SX: the picture's column
        ld hl,(SBU)
        ld de,32
        add hl,de
        ex de,hl
        ld hl,(SBT)
        ld a,(SBT+2)
        add a,l
        ld l,a
        jr nc,dcg_p1
        inc h
dcg_p1:
        call dcg_min            ; HL = its past last
        ld de,(SBU+2)
        or a
        sbc hl,de
        ld a,h
        or a
        jp nz,dcg_go            ; (none of the picture: the next block)
        ld a,l
        or a
        jp z,dcg_go
        ld (cmd_p+8),a          ; NX
        ld hl,(SBU+2)
        call dcg_sx
        ld (cmd_p+4),a          ; DX: the scratch's column
        ld a,(SBT+3)
        ld l,a
        ld h,0
        ld de,RJ_VY6
        add hl,de
        ld (cmd_p+6),hl         ; DY: the scratch's line
        ld a,(iy+4)             ; SY: CG_PY + its row: the item's page line + its first row less the row 0's line
        ld hl,SBT+3
        add a,(hl)
        sub (ix+10)
        ld l,a
        ld h,0
        ld de,CG_PY
        add hl,de
        ld (cmd_p+2),hl
        ld a,(SBT+5)
        ld (cmd_p+10),a         ; NY
        ld a,098h               ; (LMMM TIMP)
        jp dcg_cmd
dcg_sx:                         ; HL = a map x: A = its column in the scratch (DS_X + x - the item's x0)
        ld e,(iy+0)
        ld d,(iy+1)
        or a
        sbc hl,de
        ld a,l
        add a,DS_X
        ret
dcg_line:                       ; A = the cache's ring line of the overlap's first row: (+11 + its first row in the box) mod CG_RN
        ld a,(ix+11)
        ld hl,SBT+4
        add a,(hl)
dcgl1:
        cp CG_RN
        ret c
        sub CG_RN
        jr dcgl1
dcg_max:                        ; HL = the greater of HL and DE (signed)
        push hl
        or a
        sbc hl,de
        pop hl
        ret p
        ex de,hl
        ret
dcg_min:                        ; HL = the smaller
        push hl
        or a
        sbc hl,de
        pop hl
        ret m
        ex de,hl
        ret
dcg_cut:                        ; (F12c28) C when the block IX's box meets the item IY's copy (dl_cut: SBU its map x, width,
        push ix                 ;   x in the scratch, first page line, lines, first line in the scratch): SBT as dcg_box's
        call dl_cut             ;   for that part, its first row counted in the item's scratch (+ SBU+6); NC when none
        pop ix
        ret nc
        push iy
        ld a,(SBU+4)
        ld e,a
        ld a,(SBU+2)
        ld c,a
        ld a,(SBU+5)
        ld b,a
        ld hl,(SBU)
        push de                 ; (+4: the copy's first line)
        push bc                 ; (+2: its width, +3: its lines)
        push hl                 ; (+0: its map x)
        ld iy,0
        add iy,sp
        call dcg_box
        pop hl
        pop bc
        pop de
        pop iy
        ret nc
        ld a,(SBU+6)
        ld hl,SBT+3
        add a,(hl)
        ld (hl),a
        scf
        ret
dcg_box:                        ; IX -> a cage block, IY -> the item: C when its box drawn meets the item (SBT set), else NC
        ld a,(ix+3)
        or a
        ret z
        ld l,(iy+0)
        ld h,(iy+1)
        ld e,(ix+0)
        ld d,(ix+1)
        call dcg_max
        ld (SBT),hl             ; (its first x)
        ld l,(iy+0)
        ld h,(iy+1)
        ld e,(iy+2)
        ld d,0
        add hl,de
        push hl
        ld l,(ix+0)
        ld h,(ix+1)
        ld e,(ix+3)
        add hl,de
        pop de
        call dcg_min
        ld de,(SBT)
        or a
        sbc hl,de
        jp m,dcb_nn
        ld a,h
        or a
        jr nz,dcb_nn
        ld a,l
        or a
        jr z,dcb_nn
        ld (SBT+2),a            ; (its width)
        ld a,(ix+2)             ; the box's first line less the item's (lines modulo 256)
        sub (iy+4)
        cp (iy+3)
        jr nc,dcb_ab
        ld (SBT+3),a            ; (below: from the box's row 0, the item's row d)
        ld c,a
        ld a,(iy+3)
        sub c
        cp (ix+4)
        jr c,dcb_r1
        ld a,(ix+4)
dcb_r1:
        ld (SBT+5),a
        xor a
        ld (SBT+4),a
        scf
        ret
dcb_ab:
        ld a,(iy+4)             ; (above: from the item's row 0, the box's row d)
        sub (ix+2)
        cp (ix+4)
        jr nc,dcb_nn
        ld (SBT+4),a
        ld c,a
        ld a,(ix+4)
        sub c
        cp (iy+3)
        jr c,dcb_r2
        ld a,(iy+3)
dcb_r2:
        ld (SBT+5),a
        xor a
        ld (SBT+3),a
        scf
        ret
dcb_nn:
        or a
        ret
rj_pl:                          ; A = a picture 0-12: HL -> its pieces (their count first; DE spent)
        add a,a
        ld e,a
        ld d,0
        if M6_ON
        ld hl,rb_pcs
        push af
        ld a,(st_map)
        cp 6
        if M7_ON                ; (F12a) maps 6 and 7, the vertical maps (st_map >= 6)
        jr c,rjpl5
        else
        jr nz,rjpl5
        endif
        ld hl,rb_pcs6
rjpl5:
        pop af
        add hl,de
        else
        ld hl,rb_pcs
        add hl,de
        endif
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ret
sb_vmcp:
        ld a,FAR5_BANK
        ld hl,vm_copy5
        jp fx_far
sb_go:                          ; A = the command: cmd_p's other bytes, then issued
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
        include "rbf23.inc"     ; (F10f4c) the fight's hand-over and uploads
