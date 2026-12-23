; msx/cagevdp.asm (included by msx/far21.asm, run from FAR21 at A000h; M6a2, 2026-11-22): the lifts' cage of maps 6-7
; (look 1) drawn into the play field by the VDP, as map 4's platform (msx/liftvdp.asm, option A) and with its job.
; The arcade (V, REA lift_draw $1955A; tools/msxcage.py): a 32 x 80 frame (roof, two bars, floor, 2-px sides; 1,652 of
; its 2,560 pixels pen 0), its column 0 at the lift's x - 15, its row 0 at y - 79; drawn behind RoboCop (his sprites
; stand in front of it on the MSX). Up to two cages are in view (one shaft's lifts lie 128 px apart; the shafts 448).
; Two blocks: the one in LVD (msx/ram.inc: the box drawn, the job's union and box, the picture's lines) and CG2 (lift
; slot 6: the box drawn, the picture's line, the cache's origin, the block's lift and cache; msx/ram.inc). Each tick
; with no VDP job (lv_tick's place, before the drum's): each block keeps its lift while that cage is in view or still
; drawn, a free block takes a cage come into view; then the other block is swapped into LVD and its job's box (cg_want:
; the picture's rows cut to the view's lines, its columns to those the page holds) is set against its box drawn; when
; they differ its job starts, else the first block's is tried (so two moving cages take turns). The job is the lift's
; (ed_job 72-78, df_step -> msx/liftvdp.asm lv_step -> x_cg_step here), on page 2 (msx/equ.inc CG_*: the tile cache's
; rows 9-15 x 0-143, held from the map's start): 72 the page shown under the union into the scratch (only the union's
; lines outside the box drawn when that has the union's columns: 73 covers it); 73 the box drawn's background from
; its block's cache; 74 the job's box's background into the cache; 75 the picture (LMMM TIMP by rectangles); 76 onto the V9938's
; page being built (bp_skip); 77 onto the page shown; 78 drawn. Unlike the platform a box may cross the ring's line
; 255 (vm_copy splits the page's copies at the vertical maps' seam; the scratch and caches never wrap). The other
; VDP objects meet only the block in LVD (the fixed code's df_meet; far10's smt0u): the other block is static then.
; (F12c21) Map 7 (M7_ON): its lifts stand in three columns 96 px apart, so three cages can be in view: a third block,
; CG3 (CG2's layout, its cache CG_CX2: +12 bit 6), takes the third cage; it is tried after the other two (cg_three) and
; swapped into LVD as they are; the fixed code's df_meet sees its box drawn too. (F12c29) A fourth, CG4 (its cache CG_CX3:
; +12 bits 6-7), for a fourth cage in view while the three hold three others (F12c28's missing cages); tried last (cg_four). Map 6 never gives it a lift. And the
; ridden lift waits while its cage is drawn 10 lines or more from its place (cg_hold, msx/lift_far.asm lfg).
; The boss point (M6c): CG2+13 set stops the drawer; a cage drawn stays in the page (on the V9958 the arena plane
; keeps it), and page 2's lines 656-767 are free for the robots (docs: build/archive/m2/f11/m6a2.md).
CG_OFF:    equ CG2+13
CG_Y:      equ CG2+5           ; (word) the y cg_want draws at (CG2+5-+8: step 75's while a job runs)
; (M6a3) The drawer's statistics and per-tick moves, 20 bytes in the tile cache's slot table's tail (tc_slot + 492-511:
; maps 6-7 draw from far fewer tiles; in the dumps' RAM). The lead (cg_pred): a moving cage is drawn where its lift
; will be in the middle of the time its picture shows: from the job's end (S ticks after its start) to the next job's
; end (I ticks later), so lead = v (S + I/2), v the lift's move this tick, S and I running means (x 4) of the moving
; cages' jobs; at most 32 px, within its stops. M6a2's lead (1.5 x the move since the block's last try, stored at every
; try, refused or not) fell to 3 px after a refused tick: the Expert's cage lagged 6.2 lines on average (-27..+8)
CG_ST:     equ tc_slot+492
CG_T:      equ CG_ST           ; the ticks (x_cg_tick's count, every tick)
CG_JT:     equ CG_ST+1         ; the tick the job started
CG_JL:     equ CG_ST+2         ; the tick the last moving cage's job started
CG_MS:     equ CG_ST+3         ; 4 x the moving cages' jobs' mean span (start to drawn, ticks)
CG_MI:     equ CG_ST+4         ; 4 x the mean time between their starts
CG_WHY:    equ CG_ST+5         ; the last refusal: 1 the camera's rows (cg_vneed), 2 the scroll's work (bksc_h)
CG_NV:     equ CG_ST+6         ; counts for the lab's log: refusals by the camera's rows, by the scroll's work, ticks
CG_NB:     equ CG_ST+7         ;   a VDP job ran (none tried), cage jobs started
CG_NE:     equ CG_ST+8
CG_NJ:     equ CG_ST+9
CG_K:      equ CG_ST+10        ; the block's lift (cg_try)
CG_VJ:     equ CG_ST+11        ; its move this tick (the job's: moving or static)
CG_RING:   equ CG_ST+12        ; 1: cg_want cuts to the rows the ring holds (cg_try), 0: to the view (cg_view)
CG_V:      equ CG_ST+13        ; 7 bytes: each lift's move this tick (signed px; 0 past 8: a teleport)
; (M6a6) F3, the band job. A pure vertical move of a whole cage (the box drawn and the job's box CG_ROWS lines, the
; same map x and width, the pictures at their tops) by d = 1-16 lines changes only the union's rows of the bands
; (cg_bnd: the roof with the shading under it, rows 0-12; the bars, 23-24 and 55-56; the floor, 72-79) and the d rows
; after each, 25 + 4d of its 80 + d: every other row of the picture is the same (the 2-px sides; checked against
; tools/msxcage.py's cagepic.inc), so the rows between the bands keep their pixels. The caches are rings of CG_RN
; lines (the union's row u at CG_CY + (base + u) mod CG_RN, base the box drawn's origin (+11) less its row in the
; union): a band job puts in only the d rows its box takes new. Pixels that do not change are never written, so it is
; exact by construction; every other job is the whole one (72-78 as before, its cache read through the ring).
CG_BD:     equ CG2+9           ; the job's move (signed lines; 0: the whole job), set at its start (cgb_mode)
CG_BK:     equ CG2+8           ; the band (bits 0-1) of 73, 76, 77; bit 7: a ring copy's second part (75 has +5-+8)
; CG_RN (msx/equ.inc, M6b5): the caches' ring lines, 96 (656-751; 736-751 were free)

x_cg_load:                      ; (lv_load: the map's start, the screen off, the VDP idle) the picture at x 0-31 of
        ld hl,cg_pic            ; page 2's lines CG_PY on, the slots held, the blocks free
        ld de,CG_PY*128-(CG_PY/128)*16384
        ld b,CG_ROWS
cgl1:
        push bc
        ex de,hl
        ld a,CG_PY/128
        call vram_ati
        ex de,hl
        ld bc,16*256+VDP_DATA
        otir
        push hl
        ld hl,128
        add hl,de
        ex de,hl
        pop hl
        pop bc
        djnz cgl1
        ld hl,tc_ref+144        ; the tile cache's rows 9-15, columns 0-8: held (tc_ref 2, the clock passes them)
        ld c,7
cgl2:
        ld b,9
cgl3:
        ld (hl),2
        inc hl
        djnz cgl3
        ld de,7
        add hl,de
        dec c
        jr nz,cgl2
        ld hl,CG2
        ld b,14
        xor a
cgl4:
        ld (hl),a
        inc hl
        djnz cgl4
        if M7_ON                ; (F12c21) CG3, map 7's third block: cleared, no lift, its cache CG_CX2 (+12 bit 6); on
        ld hl,CG3               ;   map 7 the tile cache's rows 9-14, columns 9-10 held too (its ring: x 140-173 of
        ld b,14                 ;   lines 656-751; column 8's x 140-143 is held above)
        xor a
cgl6:
        ld (hl),a
        inc hl
        djnz cgl6
        ld a,4Fh
        ld (CG3+12),a
        ld hl,CG4               ; (F12c29) CG4, map 7's fourth block: cleared, no lift, its cache CG_CX3 (+12 bits 6-7); on
        ld b,14                 ;   map 7 the tile cache's rows 9-14, columns 11-12 held too (x 174-207 of 656-751; column
        xor a                   ;   10's x 174-175 is held for CG3)
cgl9:
        ld (hl),a
        inc hl
        djnz cgl9
        ld a,0CFh
        ld (CG4+12),a
        ld a,(st_map)
        cp 7
        jr nz,cgl8
        ld hl,tc_ref+144+9      ; (F12c29: columns 9-12, CG3's and CG4's)
        ld de,13
        ld b,6
cgl7:
        ld (hl),2
        inc hl
        ld (hl),2
        inc hl
        ld (hl),2
        inc hl
        ld (hl),2
        add hl,de
        djnz cgl7
cgl8:
        endif
        ld a,0Fh                ; (no lift; LVD's cache CG_CX0, CG2's CG_CX1)
        ld (LVD+12),a
        or 80h
        ld (CG2+12),a
        ld hl,CG_ST             ; (M6a3) the statistics: S 2 ticks, I 4 to begin with
        ld b,20
cgl5:
        ld (hl),0
        inc hl
        djnz cgl5
        ld a,8
        ld (CG_MS),a
        ld a,16
        ld (CG_MI),a
        ret

x_cg_tick:
        if M7_ON                ; (F12c21) no hold unless cg_hold sets it (the drawer off: none)
        xor a
        ld (CG_HLD),a
        endif
        ld a,(CG_OFF)
        or a
        ret nz
        push iy
        call cg_vel             ; (M6a3) every tick: the lifts' moves
        if M7_ON
        call cg_hold
        endif
        ld a,(ed_job)
        or a
        jr z,cgt1
        if RBV
        cp RB_JOB               ; (M6b2c) map 6: the dome robots' list lends the channel between its commands (msx/rbjob.inc
        jr nz,cgt_ne            ;   rb_lend), so that a lift's picture follows its lift every tick (M6b2b: a walking robot's
        ld a,FAR23_BANK         ;   lists, one after another, kept the cages' jobs out for whole rides: 56 dumps' cage
        ld hl,rb_lend23         ;   behind its lift); its RJ_CH stays RB_JOB: cj6a gives the channel back at the cage
        call fx_far             ;   job's end, cgt_rb below when no cage job starts
        jr z,cgt1
cgt_ne:
        endif
        ld hl,CG_NE
        inc (hl)
        jr cgt9
cgt1:
        ld a,(st_map)           ; (M6c2e) map 6's fight (ED_PH 2): no cage job while the robots' picture job runs (its
        cp 6                    ;   step 2 writes the cage's cache and draws the cage: msx/boss6.asm b6_cage; b6_pic
        jr nz,cgt1m             ;   waits for ours in turn)
        ld a,(ED_PH)
        cp 2
        jr nz,cgt1m
        ld a,(ex_job)
        or a
        jr nz,cgt9
cgt1m:
        call cg_assign
        if M7_ON                ; (FIX44) map 7: while a row job runs, a still cage's job that keeps off its lines first
        call cg_rowp
        jr nz,cgt9
        endif
        call cg_ride            ; (M6a3) the ridden lift's block first (NZ: it is CG2's), else the blocks take turns
        call nz,cg_swap
        if M7_ON                ; (F12c21) map 7: or CG3's; then the third block's try
        call cg_ride3
        call nz,cg_swap3
        call cg_ride4           ; (F12c29) or CG4's
        call nz,cg_swap4
        call cg_turn            ; (F12c26) after the ridden lift's job the other blocks go first (NZ: one's job started)
        jr nz,cgt9
        endif
        call cg_try
        jr nz,cgt9
        call cg_swap
        call cg_try
        if M7_ON
        jr nz,cgt9
        call cg_three
        jr nz,cgt9
        call cg_four            ; (F12c29) the fourth block's try
        endif
        if RBV
        jr nz,cgt9
        ld a,(ed_job)           ; (M6b2c) no cage job started: a robots' list waiting (lent, or built while the channel
        or a                    ;   was held) takes the channel, as at a cage job's end (cj6a)
        jr nz,cgt9
        ld a,(RJ_CH)
        cp RB_JOB
        jr nz,cgt9
        ld (ed_job),a
        xor a
        ld (gn_part),a
        ld (vm_vp),a
        endif
cgt9:
        pop iy
        ret

cg_ride:                        ; NZ when RoboCop rides the lift of the block in CG2
        ld a,(r_f236)
        and 10h
        ret z
        ld a,(lf_slot)
        ld c,a
        ld a,(CG2+12)
        and 0Fh
        cp c
        jr z,cgrd1
        xor a
        ret
cgrd1:
        or 1
        ret

        if M7_ON
cg_ride3:                       ; (F12c21) NZ when RoboCop rides the lift of the block in CG3
        ld a,(r_f236)
        and 10h
        ret z
        ld a,(lf_slot)
        ld c,a
        ld a,(CG3+12)
        and 0Fh
        cp c
        jr z,cgrd1
        xor a
        ret
cg_ride4:                       ; (F12c29) NZ when RoboCop rides the lift of the block in CG4
        ld a,(r_f236)
        and 10h
        ret z
        ld a,(lf_slot)
        ld c,a
        ld a,(CG4+12)
        and 0Fh
        cp c
        jr z,cgrd1
        xor a
        ret
cg_hold:                        ; (F12c21) map 7: CG_HLD 1 (up) or 2 (down) while RoboCop rides a lift whose cage is drawn CG_HLL lines or
        ld a,(st_map)           ; more from its place (the picture's row 0's page line against y - 79; LVD's job's line
        cp 7                    ; while a cage job runs), at most CG_HMX ticks in a row: msx/lift_far.asm lfg skips the
        ret nz                  ; ride's move then, so the lift waits for its picture on a slow machine (F12a6's second
        ld a,(r_f236)           ; proposal, cam_ready38's way: the climb's start on the Expert, the camera's rows
        and 10h                 ; refusing the job for 18 ticks, drew lift 0's cage 46 lines behind)
        jr z,cgh_no
        push ix
        ld a,(lf_slot)
        ld c,a
        ld ix,LVD
        call cgh_blk
        jr nz,cgh2
        ld a,(ed_job)
        sub LV_JOB
        cp 7
        ld a,(LVD+18)
        jr c,cgh_got
        jr cgh_pl
cgh2:
        ld ix,CG2
        call cgh_blk
        jr z,cgh_pl
        ld ix,CG3
        call cgh_blk
        jr z,cgh_pl
        ld ix,CG4               ; (F12c29)
        call cgh_blk
        jr nz,cgh_nox
cgh_pl:
        ld a,(ix+10)
cgh_got:
        pop ix
        ld b,a
        ld a,c
        push bc
        call cg_lift
        pop bc
        ld a,(iy+4)
        sub CG_DY
        ld c,a
        ld a,b
        sub c
        ld e,1                  ; (the cage drawn below its place: an up move waits; above: a down move, 2. A cage ahead
        jp p,cgh_p              ;   of its lift, the lead's overshoot, holds nothing)
        neg
        ld e,2
cgh_p:
        cp CG_HLL
        jr c,cgh_no
        ld hl,CG_HCN
        ld a,(hl)
        inc (hl)
        cp CG_HMX
        jr nc,cgh_rel
        ld a,e
        ld (CG_HLD),a
        ret
cgh_nox:
        pop ix
cgh_no:
        xor a
        ld (CG_HCN),a
        ret
cgh_rel:                        ; (FIX33) the hold ends for good: CG_HCN stays at CG_HMX (no hold) until the cage is drawn
        ld (hl),CG_HMX          ;   within CG_HLL lines of its place again or the ride ends (cgh_no). Before, the count
        ret                     ;   began again: a starved cage held its lift 24 ticks in 25 (test138's mapa 9 soft-lock)
cgh_blk:                        ; IX -> a block, C = a lift: Z when its box is drawn and it holds the lift
        ld a,(ix+3)
        or a
        jr z,cghb_n
        ld a,(ix+12)
        and 0Fh
        cp c
        ret
cghb_n:
        or 1
        ret
CG_HLL:    equ 8               ; (F12c22: 10 -> 8) the lag that holds the ridden lift (a tick late and 2 px a tick: 13 at most)
CG_HMX:    equ 24              ; the most ticks in a row it is held, then none until the cage is within CG_HLL (FIX33)
cg_turn:                        ; (F12c26) maps 7 and 6 (C1): CG_RT 1 (the last job started was the ridden lift's, cg_rtset): the
        ld a,(CG_RT)            ; other blocks are tried first (CG2's, then CG3's), the ridden one's after them (x_cg_tick's
        or a                    ; own tries); NZ when one's job started. Before, the ridden lift's block went first at every
        ret z                   ; free tick and took every job of a ride: a cage come into view meanwhile was not drawn
        call cg_swap            ; till the ride's end (F12c24's CAGE NOT DRAWN: the Expert's lift 4 from 107.4 s to 119.6 s,
        call cg_try             ; lift 6 from 162.2 s to 172.7 s); cg_hold keeps the ridden lift within CG_HLL lines of
        ret nz                  ; its cage while the other blocks' jobs run
        call cg_three           ; (F12c41) CG_RT is cleared only
        ret nz                  ; when none of the others wants a job; a job started clears it (cg_rtset), a refusal
        call cg_four            ; keeps it. Before, a refused try (the camera's rows: cg_vneed) spent the turn and the
        ret nz                  ; ridden lift took the next job again (FS-A1GT d0208: lift 2 waited 13 ticks; HB d0348)
        xor a
        ld (CG_RT),a
        ret
cg_rowp:                        ; (FIX44) map 7, a row job under way (rj_on): each block whose lift stands still this tick
        xor a                   ; (CG_V) and is not the one ridden is tried with CG_RJ 1: cg_vnr then refuses its job only
        ld (CG_RJ),a            ; when its box drawn or its want meets the ring lines the row takes. NZ: a job started.
        ld a,(st_map)           ; Before, every cage job waited for the row jobs, which on the Expert run back to back
        cp 7                    ; while the camera climbs (16 ticks for one row at 207-222 of r9's map 7): a cage whose
        jr nz,cgrp_z            ; rows were drawn came into the view first undrawn (TB142's r9e d0416: lift 3 at the
        ld a,(rj_on)            ; view's top, its block taken at 415, its job refused till 419), or cut at the ring's
        or a                    ; old edge (lift 2's top lines at 216-222: the box drawn 9 lines, the view 13). The
        ret z                   ; row job's lines are not touched, so it goes on after the cage job (feed_step's edf
        ld a,(CG_RJR)           ; first, as between two cage jobs); the ridden lift's cage keeps the old order (cg_hold).
        or a                    ; Once a row job: a pass that starts no job is not run again till the next row job
        ret z                   ; (x_cg_trim sets CG_RJR at its start; dr0-dr1 and so the wants stand till its end)
        call cgrp_all
        ret nz
        ld (CG_RJR),a
        ret
cgrp_all:
        call cgrp_one
        ret nz
        call cg_swap            ; (CG2's block into LVD)
        call cgrp_one
        ret nz
        call cg_swap3           ; (CG3's)
        call cgrp_one
        ret nz
        call cg_swap4           ; (CG4's)
cgrp_one:                       ; the block in LVD: NZ when its job started (a refusal is Z: the next block is tried)
        ld a,(LVD+12)
        and 0Fh
        cp 0Fh
        jr z,cgrp_z
        ld c,a
        ld b,0
        ld hl,CG_V
        add hl,bc
        ld a,(hl)
        or a
        jr nz,cgrp_z            ; (its lift moves this tick)
        ld a,(r_f236)
        and 10h
        jr z,cgro1
        ld a,(lf_slot)
        cp c
        jr z,cgrp_z             ; (the ridden one)
cgro1:
        ld a,1
        ld (CG_RJ),a
        call cg_try
        xor a
        ld (CG_RJ),a
        ld a,(ed_job)           ; (LV_JOB: started)
        or a
        ret
cgrp_z:
        xor a
        ret
cg_vnr:                         ; (FIX44) cg_vneed; with CG_RJ 1 (cg_rowp) a row job under way refuses the job only when
        ld a,(CG_RJ)            ; the box drawn (LVD+2-+4) or the want (+15-+17) meets the row's ring lines, (rj_row mod
        or a                    ; 16) x 16 and the 15 after (msx/vscroll_far.asm x_vrows: on both pages on the V9938;
        jp z,cg_vneed           ; x_cg_trim took them out of the boxes drawn at its start); the view's own rows as before
        ld a,(rj_on)
        or a
        jp z,cg_vneed
        ld a,(rj_row)
        and 15
        add a,a
        add a,a
        add a,a
        add a,a
        ld c,a                  ; C = the row's first page line
        ld hl,LVD+2
        call cgm_meet
        ret nz
        ld hl,LVD+15
        call cgm_meet
        ret nz
        jp cgv_rows
cgm_meet:                       ; HL -> a box's first page line (+1 its width, 0: none; +2 its lines), C = the row's first
        ld e,(hl)               ; line: NZ when the box meets the row's 16 lines (the ring's lines mod 256)
        inc hl
        ld a,(hl)
        or a
        ret z
        inc hl
        ld b,(hl)
        ld a,c
        sub e                   ; (the row's first line within the box)
        cp b
        jr c,cgm_y
        ld a,e
        sub c                   ; (the box's first line within the row)
        cp 16
        jr c,cgm_y
        xor a
        ret
cgm_y:
        or 1
        ret
cg_rtset:                       ; (F12c26) at a job's start (cgj2): CG_RT 1 when it is the ridden lift's (CG_K) on map 7;
        push bc                 ; (C1) and on map 6: there the ridden lift's block took every job of a ride, so lift 4's
        ld b,0                  ; cage, come into the view's top edge, waited 18 ticks for its first job (SPD1's course,
        ld a,(st_map)           ; ticks 308-326: CAGE NOT DRAWN at 304-321)
        cp 6
        jr c,cgrt9
        ld a,(r_f236)
        and 10h
        jr z,cgrt9
        ld a,(lf_slot)
        ld c,a
        ld a,(CG_K)
        cp c
        jr nz,cgrt9
        inc b
cgrt9:
        ld a,b
        ld (CG_RT),a
        pop bc
        ret
cg_three:                       ; (F12c21) map 7 only: CG3 into LVD (LVD's block into CG3) and its try: NZ when its
        ld a,(st_map)           ; job started
        cp 7
        jr nz,cg3_z
        call cg_swap3
        jp cg_try
cg3_z:
        xor a
        ret
cg_swap3:                       ; LVD's +0-+4, +10-+12 and CG3's exchanged
        ld hl,LVD
        ld de,CG3
        ld b,5
        call cgs1
        ld hl,LVD+10
        ld de,CG3+10
        ld b,3
        jp cgs1
cg_four:                        ; (F12c29) map 7 only: CG4 into LVD (LVD's block into CG4) and its try: NZ when its
        ld a,(st_map)           ; job started
        cp 7
        jr nz,cg3_z
        call cg_swap4
        jp cg_try
cg_swap4:                       ; LVD's +0-+4, +10-+12 and CG4's exchanged
        ld hl,LVD
        ld de,CG4
        ld b,5
        call cgs1
        ld hl,LVD+10
        ld de,CG4+10
        ld b,3
        jp cgs1
        endif

cg_vel:                         ; CG_T + 1; each lift's move since the last tick into CG_V + k (its y into +12)
        ld hl,CG_T
        inc (hl)
        ld a,(lf_n)
        or a
        ret z
        ld b,a
        push ix                 ; (SPD8) HL walks the records (y at +4, the last tick's at +12), IX CG_V: 195 T a
        ld hl,LF_RAM+4          ;   lift against 278 with IY (IY and C no longer taken, IX kept)
        ld ix,CG_V
cgv1:
        ld e,(hl)
        inc hl
        ld d,(hl)               ; DE = y
        ld a,l
        add a,7
        ld l,a
        jr nc,cgv3
        inc h
cgv3:
        ld a,e                  ; A:E = y - the last tick's y, and the last tick's = y
        sub (hl)
        ld (hl),e
        ld e,a
        inc hl
        ld a,d
        sbc a,(hl)
        ld (hl),d
        or a                    ; a move of -8 to 8 kept (y - last + 8 within 0-16, as before), else 0
        jr z,cgv4
        inc a
        jr nz,cgv0
        ld a,e                  ; (-256 to -1: -8 to -1 kept)
        cp 0F8h
        jr nc,cgv2
        jr cgv0
cgv4:
        ld a,e                  ; (0 to 255: 0 to 8 kept)
        cp 9
        jr c,cgv2
cgv0:
        xor a
cgv2:
        ld (ix+0),a
        inc ix
        ld de,5                 ; (+13 to the next record's +4: LF_LEN 14, msx/lift_far.asm)
        add hl,de
        djnz cgv1
        pop ix
        ret

cg_ema:                         ; HL -> a mean x 4, A = a sample: M - M/4 + A
        ld c,a
        ld a,(hl)
        srl a
        srl a
        neg
        add a,(hl)
        add a,c
        ld (hl),a
        ret

cg_swap:                        ; LVD's +0-+4, +10-+12 and CG2's exchanged
        ld hl,LVD
        ld de,CG2
        ld b,5
        call cgs1
        ld hl,LVD+10
        ld de,CG2+10
        ld b,3
cgs1:
        ld c,(hl)
        ld a,(de)
        ld (hl),a
        ld a,c
        ld (de),a
        inc hl
        inc de
        djnz cgs1
        ret

cg_lift:                        ; A = a lift's slot (0-8): IY -> it
        ld c,a
        add a,a                 ; (LF_LEN 14)
        add a,a
        add a,a
        sub c
        add a,a
        ld c,a
        ld b,0
        ld iy,LF_RAM
        add iy,bc
        ret

cg_view:                        ; A = a lift's slot: NZ when its cage lies in view (cg_want's box not none; LVD+13
        call cg_lift            ; on spent: no job runs). (F12c41) Map 7: in the rows the ring holds (CG_RING 1, as
        xor a                   ; cg_try cuts its box), so that a cage takes its block and its job before its first
        if M7_ON                ; line comes into view. Before, lift 3 took its block on the tick its bottom line came
        ld a,(st_map)           ; into view and its job ran ticks later (F12c40's CAGE NOT DRAWN: FS-A1GT d0352, HB
        cp 6                    ; d0344). The ring holds 16 lines above the view and 40 under it; the climb had at most
        ld a,0                  ; 4 cages in those rows at once on the HB-F1XDJ and the FS-A1GT (F12c41's ring41.py),
        jr c,cgvw0              ; as many as the blocks. (C1) Map 6 too: lift 4's cage (736,1016) came into the view's
        inc a                   ; top edge on SPD1's course and took CG2 only then (tick 307). Its two blocks suffice:
cgvw0:                          ; one shaft's outer lifts (lf_m6: 3 and 5, 0 and 2) stay 305 lines apart, the ring holds 256
        endif
        ld (CG_RING),a
        ld l,(iy+4)
        ld h,(iy+5)
        ld (CG_Y),hl
        call cg_want
        ld a,(LVD+16)
        or a
        ret

cg_assign:                      ; a block whose lift's cage is out of view and not drawn is free; each cage in view
        ld hl,LVD+12            ; with no block takes a free one
        ld de,LVD+3
        call cga_free
        ld hl,CG2+12
        ld de,CG2+3
        call cga_free
        if M7_ON                ; (F12c21) CG3 (map 6: always free, its lift byte 4Fh)
        ld hl,CG3+12
        ld de,CG3+3
        call cga_free
        ld hl,CG4+12            ; (F12c29) CG4 (map 6: always free, its lift byte 0CFh)
        ld de,CG4+3
        call cga_free
        endif
        ld a,(lf_n)
        ld b,a
        xor a
cga1:
        push bc
        push af
        ld c,a
        ld a,(LVD+12)
        and 0Fh
        cp c
        jr z,cga3
        ld a,(CG2+12)
        and 0Fh
        cp c
        jr z,cga3
        if M7_ON
        ld a,(CG3+12)
        and 0Fh
        cp c
        jr z,cga3
        ld a,(CG4+12)
        and 0Fh
        cp c
        jr z,cga3
        endif
        ld a,c
        call cg_view
        jr z,cga3
        pop af
        push af
        ld hl,LVD+12
        call cga_take
        jr z,cga3
        pop af
        push af
        ld hl,CG2+12
        call cga_take
        if M7_ON
        jr z,cga3
        ld a,(st_map)           ; (F12c21) map 7: CG3 third
        cp 7
        jr nz,cga3
        pop af
        push af
        ld hl,CG3+12
        call cga_take
        jr z,cga3
        pop af                  ; (F12c29) CG4 fourth
        push af
        ld hl,CG4+12
        call cga_take
        endif
cga3:
        pop af
        pop bc
        inc a
        djnz cga1
        ret
cga_take:                       ; HL -> a block's lift byte, A = a lift: Z when the block was free and took it
        ld c,a
        ld a,(hl)
        and 0Fh
        cp 0Fh
        ret nz
        ld a,(hl)
        if M7_ON
        and 0C0h                ; (F12c21) its cache: bit 7 CG_CX1, bit 6 CG_CX2
        else
        and 80h
        endif
        or c
        ld (hl),a
        xor a
        ret
cga_free:                       ; HL -> a block's lift byte, DE -> its box drawn's width
        ld a,(de)
        or a
        ret nz                  ; (drawn: kept till its job takes it off)
        ld a,(hl)
        and 0Fh
        cp 0Fh
        ret z
        push hl
        call cg_view
        pop hl
        ret nz
        ld a,(hl)
        or 0Fh
        ld (hl),a
        ret

cg_try:                         ; the block in LVD: NZ when its job started (or the scroll's work goes first)
        ld a,(LVD+12)
        and 0Fh
        cp 0Fh
        jr z,cgr_none
        ld (CG_K),a
        call cg_lift
        ld a,1                  ; (M6a3: a box to the ring's rows)
        ld (CG_RING),a
        call cg_pred
        call cg_want
        ld a,(LVD+16)
        or a
        call nz,cv_obst
        if M7_ON                ; (FIX38) map 7: another VDP object over the want or the box drawn: the cage waits
        jp c,cgr_w
        call cv_obd
        jp c,cgr_w
        endif
        jr cgr1
cgr_none:
        xor a
        ld (LVD+16),a
cgr1:
        ld a,(LVD+3)            ; the job's box against the one drawn (width 0: none)
        or a
        jr nz,cgr2
        ld a,(LVD+16)
        or a
        ret z                   ; (none drawn, none wanted)
        jr cg_job
cgr2:
        ld a,(LVD+16)
        or a
        jr z,cg_job             ; (drawn, none wanted: its end)
        ld hl,LVD
        ld de,LVD+13
        ld b,5                  ; x (word), line, width, lines
cgr3:
        ld a,(de)
        cp (hl)
        jr nz,cg_job
        inc hl
        inc de
        djnz cgr3
        ld a,(LVD+18)           ; and the picture's line
        ld hl,LVD+10
        cp (hl)
        ret z
cg_job:
        if M7_ON
        call cg_vnr             ; (the camera's rows first; FIX44: in cg_rowp's tries a row job only over its lines)
        else
        call cg_vneed           ; (the camera's rows first)
        endif
        ld b,1
        ld hl,CG_NV
        jr nz,cg_refuse
        call cv_union           ; NZ: over the scratch: the picture drawn off first
        jr z,cgj1
        xor a
        ld (LVD+16),a
        call cv_union
cgj1:
        if RBV                  ; (F12c24) maps 6-7: no cage job whose union meets an item of the dome robots' list not
        ld a,(RJ_CH)            ;   yet copied (msx/rbjob.inc dl_cgm): the item, composed from the window before the cage,
        or a                    ;   would be copied over it (F12c23: the Expert's box at x 17-33). The job waits: Z, none
        jr z,cgj1n              ;   started, so the other block is tried and x_cg_tick gives a lent channel back to the list
        ld a,FAR23_BANK
        ld hl,dl_cgm23
        call fx_far
        jr z,cgj1n
cgj_hd:
        xor a
        ret
cgj1n:
        endif
        ld a,FAR5_BANK          ; (the scroll's work first, as the platform's: msx/liftvdp.asm lv_job)
        ld hl,bksc_h5
        call fx_far
        ld b,2
        ld hl,CG_NB
        jr z,cgj2
cg_refuse:                      ; (M6a3) B = why, HL -> its count: NZ
        ld a,b
        ld (CG_WHY),a
        inc (hl)
        or 1
        ret
cgj2:
        if M7_ON
        call cg_rtset           ; (F12c26) CG_RT: is it the ridden lift's job (cg_turn)
        endif
        ld hl,CG_NJ             ; (M6a3) the job's start: a moving cage's period's sample
        inc (hl)
        ld a,(CG_T)
        ld (CG_JT),a
        ld a,(CG_VJ)
        or a
        jr z,cgj3
        ld hl,CG_JL
        ld a,(CG_T)
        ld c,(hl)
        ld (hl),a
        sub c
        cp 13
        jr c,cgj4
        ld a,12
cgj4:
        ld hl,CG_MI
        call cg_ema
cgj3:
        call cgb_mode            ; (M6a6) a band job or the whole one
        xor a
        ld (gn_part),a
        ld (vm_vp),a
        inc a
        ld (LV_ANY),a
        ld a,LV_JOB
        ld (ed_job),a
        or a
        ret

cg_pred:                        ; (M6a3) IY -> the block's lift (CG_K): CG_Y = its y + v (S + I/2) (the lead: CG_ST's
        ld a,(CG_K)             ; comment), within its stops
        ld e,a
        ld d,0
        ld hl,CG_V
        add hl,de
        ld a,(hl)
        ld (CG_VJ),a
        ld hl,0
        or a
        jr z,cgp_0
        ld b,a                  ; B = v
        jp p,cgp_p
        neg
cgp_p:
        ld c,a                  ; C = |v|
        ld a,(CG_MS)
        add a,a
        ld hl,CG_MI
        add a,(hl)
        ld e,a
        ld d,0                  ; DE = 4 (2S + I)
        ld hl,0
cgp_m:
        add hl,de
        dec c
        jr nz,cgp_m
        srl h                   ; / 8: |v| (S + I/2)
        rr l
        srl h
        rr l
        srl h
        rr l
        ld a,h
        or a
        jr nz,cgp_cap
        ld a,l
        cp 33
        jr c,cgp_c
cgp_cap:
        ld l,32
cgp_c:
        ld h,0
        bit 7,b
        jr z,cgp_0
        xor a
        sub l
        ld l,a
        sbc a,a
        ld h,a
cgp_0:
        ld e,(iy+4)
        ld d,(iy+5)
        add hl,de               ; HL = the y it will have
        ld e,(iy+8)             ; not above its top
        ld d,(iy+9)
        or a
        sbc hl,de
        add hl,de
        jr nc,cgp1
        ex de,hl
cgp1:
        ld e,(iy+6)             ; nor below its bottom
        ld d,(iy+7)
        ex de,hl
        or a
        sbc hl,de
        add hl,de
        jr c,cgp2
        ex de,hl
cgp2:
        ld (CG_Y),hl
        ret

cg_want:                        ; IY -> the block's lift, CG_Y its y: the job's box (LVD+13 on), width 0 when none
        xor a
        ld (LVD+16),a
        ld hl,(CG_Y)            ; the picture's row 0: y - CG_DY (its page line the low byte)
        ld de,-CG_DY
        add hl,de
        ld a,l
        ld (LVD+18),a
        push hl
        call cg_bounds          ; (M6a3) DE = the first line a box may take, BC = past its last
        pop hl                  ; HL = its first row (row 0 has pixels)
        or a
        sbc hl,de
        add hl,de
        jr nc,cgw1
        ld h,d
        ld l,e
cgw1:
        push hl                 ; (SP) = its first line
        ld d,b
        ld e,c                  ; DE = past the last line it may take
        ld hl,(CG_Y)
        inc hl                  ; HL = past its last row (y + 1)
        or a
        sbc hl,de
        add hl,de
        jr c,cgw2
        ex de,hl
cgw2:
        pop de                  ; DE = its first line, HL = past its last
        or a
        sbc hl,de
        ret c
        ret z
        ld a,h
        or a
        ret nz
        ld a,l
        ld (LVD+17),a
        ld a,e                  ; (across the ring's line 255 too: vm_copy splits)
        ld (LVD+15),a
        ld l,(iy+2)             ; its columns: from the picture's map x (x - 15 - 256), even sides
        ld h,(iy+3)
        ld de,-271
        add hl,de
        ld (LVD+19),hl
        push hl
        ld de,33
        add hl,de
        res 0,l
        ex (sp),hl              ; (SP) = past its right, even
        res 0,l
        push hl                 ; (SP) = its left, even
        call cv_page            ; DE = the first map x the page holds for it, BC = past the last
        pop hl
        or a
        sbc hl,de
        add hl,de
        jr nc,cgw3
        ex de,hl
cgw3:
        ex (sp),hl              ; (SP) = the left, HL = past the right
        or a
        sbc hl,bc
        add hl,bc
        jr c,cgw4
        ld h,b
        ld l,c
cgw4:
        pop de
        or a
        sbc hl,de
        ret c
        ret z
        ld a,h
        or a
        ret nz
        ld (LVD+13),de
        ld a,l
        ld (LVD+16),a
        ret
cg_bounds:                      ; (M6a3) DE = the first world line a box may take, BC = past its last: the view's lines,
        ld a,(CG_RING)          ; v_eby + 7 to + PLAY_H - 1 (cg_view: is it in view), else the rows the ring holds,
        or a                    ; dr0-dr1 (the map's line 16 r is the world's 256 + 16 r): a cage is not cut again at
        jr nz,cgb_r             ; every 2 px the camera moves (17 of M6a2's 66 jobs in rides were the other cage's)
        ld hl,(v_eby)
        ld de,7
        add hl,de
        ex de,hl
        ld hl,PLAY_H
        add hl,de
        ld b,h
        ld c,l
        ret
cgb_r:
        ld a,(dr1)
        inc a
        call cg_r16
        ld b,h
        ld c,l
        ld a,(dr0)
        call cg_r16
        ex de,hl
        ret
cg_r16:                         ; HL = 256 + 16 A
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        inc h
        ret

cv_page:                        ; DE = the page's first map x for the lift, BC = past its last: the V9938's page
        ld a,(is9958)           ; shown; the V9958's columns drawn within [cx - 1, cx + 17], v58_columns' range
        or a
        jr z,cvp38
        call cx_of
        ld c,a
        add a,17
        ld b,a
        ld a,c
        or a
        jr z,cvp1
        dec a
cvp1:
        ld c,a                  ; C = cx - 1, B = cx + 17
        ld a,(col_lo)
        cp c
        jr c,cvp2
        ld c,a
cvp2:
        ld a,(col_hi)
        cp b
        jr nc,cvp3
        ld b,a
cvp3:
        if M6_ON
        ld a,(cj_row)           ; (M6S2g) less the column the column job is drawing (far17.asm sb_hc's F8b3 rule):
        cp CJ_END               ; col_lo or col_hi take it at its start (v58_columns) and its tiles go on over the
        jr nc,cvp4              ; cage's copy, which its box drawn then keeps (the HB-F1XDJ's map 6: column 1's rows
        ld a,(cj_col)           ; 54-55 at tick 489 and column 31's at 809, 1 to 15 px of the cage lost until it
        cp c                    ; moved). Its job draws that column once the column is done
        jr nz,cvp5
        inc c
        jr cvp4
cvp5:
        cp b
        jr nz,cvp4
        dec b
cvp4:
        endif
        ld a,c
        call cv_x16
        ex de,hl
        ld a,b
        inc a
        call cv_x16
        ld b,h
        ld c,l
        ret
cvp38:
        ld de,(d_base)
        ld hl,256
        add hl,de
        ld b,h
        ld c,l
        ret
cv_x16:                         ; HL = A x 16
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ret

cv_obst:                        ; the job's box none when it meets the mover's picture drawn, a grenade's, the crates'
        ld de,(bk_dx)           ; explosion's or the flying drum's (msx/liftvdp.asm lv_obst, msx/drum6.asm df_obst)
        ld a,d
        and e
        inc a
        jr z,cvo1
        ld a,(bk_dw)
        ld b,a
        ld a,(bk_dy)
        ld c,a
        ld a,(bk_dh)
        call cv_rm
        jr nz,cvo_no
cvo1:
        ld hl,gn_s
        call cvo_gn
        jr nz,cvo_no
        ld hl,gn_s+GS_LEN
        call cvo_gn
        jr nz,cvo_no
        ld a,(ED_PH+2)          ; (bm_on, msx/boom.asm: its box at ED_PH + 3, + 5)
        or a
        jr z,cvo2
        ld de,(ED_PH+3)
        ld a,(ED_PH+5)
        ld c,a
        ld b,BM_W
        ld a,BM_H
        call cv_rm
        jr nz,cvo_no
cvo2:                           ; (F12c33) maps 6 and 7: no hold for the dome robots' region (RG6), as F12c27's map 7. The
                                ;   cage is drawn over the robots (its cache takes the page under it, robots and all), and the
                                ;   list draws it over their items (rbjob.inc dl_cg7). Before, on map 6 a refusal here
                                ;   (cvo_no: the want's width 0) made cg_try erase the cage under a dome robot (F12c32)
cvo3:
        ld a,(DF_ANY)           ; (the drum's picture drawn: H_BLK + SDO_DF)
        or a
        ret z
        ld de,(H_BLK+SDO_DF)
        ld a,d
        and e
        inc a
        ret z
        ld a,(H_BLK+SDO_DF+3)
        ld b,a
        ld a,(H_BLK+SDO_DF+2)
        ld c,a
        ld a,DF_H
        call cv_rm
        ret z
cvo_no:
        if M7_ON                ; (FIX38) map 7: carry, the want kept: the cage waits, drawn as it is (cg_try's cgr_w), so
        ld a,(st_map)           ;   that the picture over it keeps a true background; and that one goes over it (the fixed
        cp 7                    ;   code's df_meet). Before, the want was cut to none: the cage erased under a grenade or the
        jr nz,cvo_n6            ;   explosion (mapa 9's CAGE NOT DRAWN, 12 ticks and more), whose restores then put back
        scf                     ;   its old pixels (the x 46-49 edges); map 6 keeps that rule
        ret
cvo_n6:
        endif
        xor a
        ld (LVD+16),a
        ret
        if M7_ON
cv_obd:                         ; (FIX38) map 7: carry when another VDP object lies over the box drawn (cv_obst on it, the
        ld a,(st_map)           ;   want kept): its job would restore the cache under that picture
        cp 7
        jr nz,cvd_n
        ld a,(LVD+3)
        or a
        ret z
        ld hl,(LVD+13)
        push hl
        ld hl,(LVD+15)
        push hl
        ld a,(LVD+17)
        push af
        ld hl,(LVD)
        ld (LVD+13),hl
        ld hl,(LVD+2)
        ld (LVD+15),hl
        ld a,(LVD+4)
        ld (LVD+17),a
        call cv_obst
        pop de                  ; (the flags kept: D the want's lines)
        ld a,d
        ld (LVD+17),a
        pop hl
        ld (LVD+15),hl
        pop hl
        ld (LVD+13),hl
        ret
cvd_n:
        or a
        ret
cgr_w:                          ; (FIX38) the cage waits as drawn: no job (Z). A hold of the ridden lift this tick (CG_HLD 1-2)
        ld hl,CG_HLD            ;   becomes 81h-82h: the lift still waits (msx/lift_far.asm lfg's bits 0-1), the other VDP
        ld a,(hl)               ;   objects' jobs are not held for it (msx/field.asm fo_jmeet): the one over the cage moves on
        or a
        jr z,cgrw1
        set 7,(hl)
cgrw1:
        xor a
        ret
        endif
cvo_gn:                         ; HL -> a grenade's slot: NZ when its box drawn meets the job's box
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld a,d
        and e
        inc a
        ret z
        ld c,(hl)
        ld b,GN_BW
        ld a,GN_BH
cv_rm:                          ; DE = a box's map x, B its width, C its first page line, A its lines: NZ when it
        ld h,a                  ; meets the job's box (lines modulo 256)
        ld a,(LVD+17)
        ld l,a
        ld a,(LVD+15)
        neg
        add a,c                 ; (its line - the job's)
        cp l
        jr c,cvr_x
        neg
        cp h
        jr nc,cvr_no
cvr_x:
        ld hl,(LVD+13)
        or a
        sbc hl,de
        jr c,cvr_l
        ld a,h                  ; (the job's box right of its x: within its width?)
        or a
        jr nz,cvr_no
        ld a,l
        cp b
        jr cvr_c
cvr_l:
        ld a,l                  ; (left of it: its x within the job's box?)
        cpl
        ld l,a
        ld a,h
        cpl
        ld h,a
        inc hl
        ld a,h
        or a
        jr nz,cvr_no
        ld a,(LVD+16)
        ld h,a
        ld a,l
        cp h
cvr_c:
        jr nc,cvr_no
        or 1
        ret
cvr_no:
        xor a
        ret

cv_union:                       ; the job's union (LVD+5 on) of the box drawn and the job's box (width 0: none): NZ
        ld a,(LVD+3)            ; when over the scratch
        or a
        jr nz,cvu_d
        ld hl,(LVD+13)          ; (none drawn: the job's box)
        ld a,(LVD+16)
        ld b,a
        ld a,(LVD+15)
        ld c,a
        ld a,(LVD+17)
        jr cvu_set
cvu_d:
        ld a,(LVD+16)
        or a
        jr nz,cvu_two
        ld hl,(LVD)             ; (none wanted: the box drawn)
        ld a,(LVD+3)
        ld b,a
        ld a,(LVD+2)
        ld c,a
        ld a,(LVD+4)
cvu_set:                        ; HL = its map x, B its width, C its first line, A its lines
        ld (LVD+5),hl
        ld e,a
        ld a,c
        ld (LVD+7),a
        ld a,b
        ld (LVD+8),a
        jr cvu_chk
cvu_two:
        ld hl,(LVD)             ; the right: the farther of the two
        ld a,(LVD+3)
        call cvu_r
        push de
        ld hl,(LVD+13)
        ld a,(LVD+16)
        call cvu_r
        pop hl
        or a
        sbc hl,de
        add hl,de
        jr nc,cvu1
        ex de,hl
cvu1:
        push hl                 ; (SP) = past the right
        ld hl,(LVD)             ; the left: the nearer
        ld de,(LVD+13)
        or a
        sbc hl,de
        add hl,de
        jr c,cvu2
        ex de,hl
cvu2:
        ld (LVD+5),hl
        ex de,hl
        pop hl
        or a
        sbc hl,de
        ld a,h
        or a
        jr nz,cvu_big
        ld a,l
        ld (LVD+8),a
        ld a,(LVD+2)            ; the lines: from the higher box's line (modulo 256) to the lower end
        ld b,a
        ld a,(LVD+15)
        sub b                   ; (the job's line - the drawn's)
        cp 128
        jr c,cvu3
        neg                     ; (the job's higher: the drawn's end from its line)
        ld b,a
        ld a,(LVD+4)
        add a,b
        jr c,cvu_big
        ld c,a
        ld a,(LVD+17)           ; (the job's end)
        ld hl,LVD+15
        jr cvu4
cvu3:
        ld b,a                  ; (the drawn's higher or level: the job's end from its line)
        ld a,(LVD+17)
        add a,b
        jr c,cvu_big
        ld c,a
        ld a,(LVD+4)            ; (the drawn's end)
        ld hl,LVD+2
cvu4:
        cp c                    ; the union's lines: the farther end
        jr nc,cvu5
        ld a,c
cvu5:
        ld e,a
        ld a,(hl)               ; its first line: the higher box's
        ld (LVD+7),a
cvu_chk:                        ; E = the lines
        ld a,e
        ld (LVD+9),a
        cp CG_SH+1
        jr nc,cvu_big
        ld a,(LVD+8)
        cp CG_SW+1
        jr nc,cvu_big
        xor a
        ret
cvu_big:
        or 1
        ret
cvu_r:                          ; HL = a map x, A = a width: DE = past its right
        ld e,a
        ld d,0
        add hl,de
        ex de,hl
        ret

; --- its job (C = ed_job - 72, from msx/liftvdp.asm lv_step through fx_far)
x_cg_step:
        ld a,c
        or a
        jr z,cj0
        dec a
        jr z,cj1
        dec a
        jp z,cj2
        dec a
        jp z,cj3
        dec a
        jp z,cj4
        dec a
        jp z,cj5
        jp cj6
cj0:                            ; 72: the page shown under the union into the scratch
        ld a,1
        ld c,0
        call cj_ucopy
        call cj0_cut            ; Z: no line outside the box drawn
        jr z,cj0n
        call cg_copy
        ret nc
cj0n:
        ld a,LV_JOB+1
        ld (ed_job),a
        ret
cj0_cut:                        ; the box drawn with the union's columns: gc_y, gc_h, gc_oy cut to the union's lines
        ld a,(LVD+3)            ; outside it, Z when none (73 lays its cache over the box drawn); the whole union
        or a                    ; when the job's box sticks out both above and below it
        jr z,cjc_all
        ld hl,LVD+8
        cp (hl)
        jr nz,cjc_all
        ld hl,(LVD)
        ld de,(LVD+5)
        or a
        sbc hl,de
        jr nz,cjc_all
        ld a,(LVD+7)            ; t = the drawn's line - the union's, b = the union's lines - t - the drawn's lines
        ld b,a
        ld a,(LVD+2)
        sub b
        ld c,a                  ; C = t
        ld a,(LVD+4)
        add a,c
        ld b,a                  ; B = t + the drawn's lines
        ld a,(LVD+9)
        sub b                   ; A = b
        jr z,cjc_top
        ld e,a
        ld a,c
        or a
        jr nz,cjc_all           ; (both)
        ld a,(LVD+7)            ; (below it: from the union's line + B, the scratch's line CG_SY + B)
        add a,b
        ld (gc_y),a
        ld a,e
        ld (gc_h),a
        ld c,b
        ld b,0
        ld hl,CG_SY
        add hl,bc
        ld (gc_oy),hl
        or 1
        ret
cjc_top:
        ld a,c                  ; (above it: the union's first t lines; none: Z)
        or a
        ret z
        ld (gc_h),a
        ret
cjc_all:
        or 1
        ret
cj1:                            ; 73: the box drawn's background from its cache's ring over it (HMMM: even sides; the
        ld a,(CG_BD)            ; ring's line of its first: its origin's, the lines trimmed off its top skipped);
        or a                    ; (M6a6) a band job's: each band's rows it held (the job's box's new rows came at 72)
        jr nz,cgb73
        ld a,(LVD+3)
        or a
        jr z,cj1n
        ld a,(LVD+2)            ; C = its row in the union, B = its lines
        ld hl,LVD+7
        sub (hl)
        ld c,a
        ld a,(LVD+4)
        ld b,a
        xor a
        call cgb_ring
        ret nc                  ; (its second part next)
cj1n:
        ld a,LV_JOB+2
        ld (ed_job),a
        ret
cgb73:
        call cgb_rows            ; C = the band's first union row, B = its rows
        ld a,(CG_BD)
        or a
        jp p,cgb73d
        ld a,(CG_BK)            ; (up: the roof's band from row d)
        and 3
        jr nz,cgb73r
        call cgb_d
        ld c,a
        ld a,(cg_bnd+1)
        ld b,a
        jr cgb73r
cgb73d:
        ld a,(CG_BK)            ; (down: the floor's band to row CG_ROWS)
        and 3
        cp 3
        jr nz,cgb73r
        ld a,CG_ROWS
        sub c
        ld b,a
cgb73r:
        xor a
        call cgb_ring
        ret nc
        call cgb_next            ; (Z: the four done)
        ret nz
        jr cj1n
cj2:                            ; 74: the job's box's background into the cache (its ring's lines 0 on); (M6a6) a band
        ld a,(CG_BD)            ; job's: only the rows its box takes new (up: the union's 0 to d; down: 80 to 80 + d)
        or a
        jr z,cj2f
        ld c,0
        jp m,cgb74
        ld c,CG_ROWS
cgb74:
        call cgb_d
        ld b,a
        ld a,1
        call cgb_ring
        ret nc
cj2f:
        xor a                   ; (75's first piece next)
        ld (gn_part),a
        ld a,LV_JOB+3
        ld (ed_job),a
        ld a,(CG_BD)
        or a
        ret nz                  ; (a band job's: done)
        ld a,(LVD+16)
        or a
        jr nz,cj2a
        ld a,LV_JOB+4           ; (none wanted: no picture)
        ld (ed_job),a
        ret
cj2a:
        ld hl,(LVD+13)
        ld a,(LVD+15)
        call cj_sxy
        ex de,hl
        call cg_cx
        ld e,a
        ld d,CG_CY-512
        ld a,(LVD+16)
        ld c,a
        ld a,(LVD+17)
        ld b,a
        ld a,0D0h
        jp cv_cmd
cj3:                            ; 75: the picture by its rectangles (cg_pcs, tools/msxcage.py: 908 of its 2,560 pixels),
        ld a,LV_JOB+4           ; one LMMM TIMP a call (gn_part: the next), each cut to the job's box (CG2+5-+8, map 6's
        ld (ed_job),a           ; free bytes there: its picture rows and columns, from and past)
        ld hl,(LVD+13)          ; the first column: the farther of the box's left and the picture's
        ld de,(LVD+19)
        or a
        sbc hl,de
        add hl,de
        jr nc,cj3a
        ex de,hl
cj3a:
        push hl
        ld hl,(LVD+19)          ; past the last: the nearer of the box's right and the picture's
        ld de,32
        add hl,de
        ex de,hl
        ld hl,(LVD+13)
        ld a,(LVD+16)
        ld c,a
        ld b,0
        add hl,bc
        or a
        sbc hl,de
        add hl,de
        jr c,cj3b
        ex de,hl
cj3b:
        pop de                  ; DE = its first column's map x, HL = past its last
        or a
        sbc hl,de
        jp c,cj3e
        jp z,cj3e
        ld c,l                  ; C = its width
        ex de,hl
        ld de,(LVD+19)
        or a
        sbc hl,de
        ld a,l                  ; its first column in the picture
        ld (CG2+7),a
        add a,c
        ld (CG2+8),a
        ld a,(LVD+18)           ; its first row: the job's line - the picture's row 0's
        neg
        ld hl,LVD+15
        add a,(hl)
        ld (CG2+5),a
        ld hl,LVD+17
        add a,(hl)
        ld (CG2+6),a
cj3n:
        call cj3_c              ; the next rectangle with pixels in the box ((M6a6) a band job's: its bands)
        jp nc,cj3e
        ld a,(gn_part)
        inc a
        ld (gn_part),a
        dec a
        ld c,a                  ; (M6a6) a band job's: band A / CGP_N, its rectangle A mod CGP_N, the rows cut to
        ld a,(CG_BD)            ; the band's rows of the union (cj3_band)
        or a
        ld a,c
        call nz,cj3_band
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,cg_pcs
        add hl,de
        ld a,(CG2+5)            ; its rows: from the farther first, to the nearer end
        ld b,(hl)
        cp b
        jr nc,cj3r1
        ld a,b
cj3r1:
        ld e,a                  ; E = the first row
        inc hl
        ld a,b
        add a,(hl)
        ld b,a
        ld a,(CG2+6)
        cp b
        jr c,cj3r2
        ld a,b
cj3r2:
        sub e
        jr c,cj3n
        jr z,cj3n
        ld d,a                  ; D = the rows
        inc hl
        ld a,(CG2+7)            ; its columns likewise
        ld b,(hl)
        cp b
        jr nc,cj3c1
        ld a,b
cj3c1:
        ld c,a                  ; C = the first column
        inc hl
        ld a,b
        add a,(hl)
        ld b,a
        ld a,(CG2+8)
        cp b
        jr c,cj3c2
        ld a,b
cj3c2:
        sub c
        jr c,cj3n
        jr z,cj3n
        push af                 ; (the columns)
        push de                 ; (the rows, the first row)
        push bc                 ; (the first column)
        ld l,c
        ld h,0
        ld de,(LVD+19)
        add hl,de               ; HL = its map x
        pop bc
        pop de
        push de
        push bc
        ld a,(LVD+18)
        add a,e                 ; A = its page line
        call cj_sxy
        pop bc
        pop hl                  ; H = the rows, L = the first row
        ld a,l
        add a,CG_PY-512
        ld b,h
        ld h,a
        ld l,c
        pop af
        ld c,a
        call cj3_c              ; (rectangles left: 75 again, the empty ones passed then)
        jr nc,cj3z
        ld a,LV_JOB+3
        ld (ed_job),a
        jr cj3x
cj3z:
        xor a                   ; (M6a6: the last: 76's copy from gn_part 0 and its first band)
        ld (gn_part),a
        ld (CG_BK),a
cj3x:
        ld a,098h               ; (LMMM TIMP)
        jr cv_cmd
cj3e:
        xor a                   ; (done: 76 next, gn_part 0 for its copy, (M6a6) its first band)
        ld (gn_part),a
        ld (CG_BK),a
        ret
cv_cmd:                         ; page 2 to page 2: L = SX, H = SY - 512, E = DX, D = DY - 512, C = NX, B = NY, A = the
        ld (cmd_p+14),a         ; command
        ld a,l
        ld (cmd_p),a
        ld a,h
        ld (cmd_p+2),a
        ld a,e
        ld (cmd_p+4),a
        ld a,d
        ld (cmd_p+6),a
        ld a,c
        ld (cmd_p+8),a
        ld a,b
        ld (cmd_p+10),a
        ld a,2
        ld (cmd_p+3),a
        ld (cmd_p+7),a
        xor a
        ld (cmd_p+1),a
        ld (cmd_p+5),a
        ld (cmd_p+9),a
        ld (cmd_p+11),a
        ld (cmd_p+12),a
        ld (cmd_p+13),a
        ld hl,cmd_p
        jp vdp_cmd_go
cg_cx:                          ; A = the block's cache x (LVD+12 bit 7; F12c21, M7_ON: bit 6 CG_CX2)
        ld a,(LVD+12)
        rlca
        if M7_ON
        jr c,cgcx1
        rlca
        ld a,CG_CX0
        ret nc
        ld a,CG_CX2
        ret
cgcx1:
        rlca                    ; (F12c29) bits 7 and 6: CG4's cache, CG_CX3
        ld a,CG_CX3
        ret c
        else
        ld a,CG_CX0
        ret nc
        endif
        ld a,CG_CX1
        ret
cj_sxy:                         ; HL = a box's map x, A = its page line: E = its x in the scratch, D = its line - 512
        push bc                 ; (BC kept)
        ld c,a
        ld de,(LVD+5)
        or a
        sbc hl,de
        ld a,l
        add a,CG_SX
        ld e,a
        ld a,(LVD+7)
        neg
        add a,c
        add a,CG_SY-512
        ld d,a
        pop bc
        ret
cj4:                            ; 76: the scratch onto the page being built (none when the build is parked before
        ld a,(CG_BK)            ; the union's lines: its bands to come copy them from the page shown); (M6a6) a band
        or a                    ; job's bands one after another, the test at its first
        jr nz,cj4c
        ld a,(LVD+9)
        ld c,a
        ld a,(LVD+7)
        ld e,a
        ld a,FAR5_BANK
        ld hl,x5_bpskip
        call fx_far
        jr c,cj4s
cj4c:
        xor a
        ld c,1
        call cgb_ucopy
        call cg_copy
        ret nc
        call cgb_nextb           ; (Z: all done)
        ret nz
cj4s:
        ld a,LV_JOB+5
        ld (ed_job),a
        ret
cj5:                            ; 77: then onto the page shown. (M6a6) Only in the vertical blank (S#2's VR), all its
        call cgb_vr              ; copies one after another, the VDP waited for between them: they start below the
        ret z                   ; play field's last line and keep ahead of the beam, so that no frame shows the
        ld a,(LVD+7)            ; union part done (the lab's marks: cj5_go, cj5_end). A union from the display's top
        ld hl,v_eby             ; (its line less v_eby's and 15: 0, or 200-255 above it) waits for the blank's end:
        sub (hl)                ; its copies then run behind the beam (a copy is slower than the beam, 17 bytes a
        sub 15                  ; line at about 6 us a byte), so that frame shows it all old, the next all new
        jr z,cj5t
        cp 200
        jr c,cj5_go
cj5t:
        call cgb_vr
        jr nz,cj5t
cj5_go:
        xor a
        ld c,0
        call cgb_ucopy
        call cg_copy
        push af
        call vdp_wait
        pop af
        jr nc,cj5_go
        call cgb_nextb
        jr nz,cj5_go
cj5_end:
        ld a,LV_JOB+6
        ld (ed_job),a
        ret
cj6:                            ; 78: drawn: the job's box (width 0: none), the picture's line, the cache's origin (0;
        ld a,(CG_BD)            ; (M6a6) a band job's: the ring's line of the job's box's top, base + its row)
        or a
        jr z,cj6o
        call cgb_base
        ld c,a
        ld a,(LVD+15)
        ld hl,LVD+7
        sub (hl)
        add a,c
        cp CG_RN
        jr c,cj6o
        sub CG_RN
cj6o:
        push af
        ld hl,LVD+13
        ld de,LVD
        ld bc,5
        ldir
        ld a,(LVD+18)
        ld (LVD+10),a
        pop af
        ld (LVD+11),a
        xor a
        ld (ed_job),a
        ld a,(CG_VJ)            ; (M6a3) a moving cage's job's span
        or a
        jr z,cj6a
        ld a,(CG_JT)
        ld c,a
        ld a,(CG_T)
        sub c
        cp 13
        jr c,cj6b
        ld a,12
cj6b:
        ld hl,CG_MS
        call cg_ema
cj6a:
        call cg_any
        if RBV
        ld a,(RJ_CH)            ; (M6b2b) a robots' list waiting for the channel takes it at the cage job's end (msx/ed209.asm
        cp RB_JOB               ;   x_ed_feed's hand-over; dl_build's start: gn_part, vm_vp)
        jr nz,cj6r
        ld (ed_job),a
        xor a
        ld (gn_part),a
        ld (vm_vp),a
cj6r:
        endif
        ld a,FAR5_BANK
        ld hl,bp_out5
        jp fx_far
cg_any:                         ; LV_ANY: a block's picture drawn (no job runs)
        ld a,(CG2+3)
        ld hl,LVD+3
        or (hl)
        if M7_ON                ; (F12c22) CG3's too: the fixed code's df_meet reads LV_ANY before any block's box
        ld hl,CG3+3
        or (hl)
        ld hl,CG4+3             ; (F12c29) and CG4's
        or (hl)
        endif
        ld (LV_ANY),a
        ret
cg_copy:                        ; FAR5's vm_copy (gc_*): NC called again for its next part
        ld a,FAR5_BANK
        ld hl,vm_copy5
        jp fx_far
cj_ucopy:                       ; gc_* for the union and the scratch: A = the direction, C = the page
        ld (gc_dir),a
        ld a,c
        ld (gc_pg),a
        ld hl,(LVD+5)
        ld (gc_x),hl
        ld a,(LVD+7)
        ld (gc_y),a
        ld a,(LVD+8)
        ld (gc_w),a
        ld a,(LVD+9)
        ld (gc_h),a
        ld a,CG_SX
        ld (gc_ox),a
        ld hl,CG_SY
        ld (gc_oy),hl
        ret

; --- (M6a6) the band job's helpers
cgb_mode:                        ; CG_BD = the job's move when it can be a band job (CG_BD's note), else 0; CG_BK 0
        xor a
        ld (CG_BD),a
        ld (CG_BK),a
        ld a,(LVD+3)            ; the box drawn and the job's box: the same map x and width, CG_ROWS lines each,
        or a                    ; the pictures at their tops
        ret z
        ld hl,LVD+16
        cp (hl)
        ret nz
        ld a,(LVD+4)
        cp CG_ROWS
        ret nz
        ld a,(LVD+17)
        cp CG_ROWS
        ret nz
        ld hl,(LVD)
        ld de,(LVD+13)
        or a
        sbc hl,de
        ret nz
        ld a,(LVD+10)
        ld hl,LVD+2
        cp (hl)
        ret nz
        ld a,(LVD+18)
        ld hl,LVD+15
        cp (hl)
        ret nz
        ld hl,LVD+2
        sub (hl)                ; A = the move (the job's line - the drawn's, modulo 256)
        ret z
        ld c,a
        jp p,cgbm1
        neg
cgbm1:
        cp 17                   ; (1-16 lines: the ring holds both boxes)
        ret nc
        ld a,c
        ld (CG_BD),a
        ret
cgb_d:                           ; A = d, the band job's move's size
        ld a,(CG_BD)
        or a
        ret p
        neg
        ret
cgb_rows:                        ; C = the band CG_BK's first union row (past the band before it and its d rows: bands
        ld a,(CG_BK)            ; that meet merge), B = its rows (to its last + d); cgb_rowsa: the band in A
        and 3
cgb_rowsa:
        ld d,a
        call cgb_d
        ld e,a
        ld a,d
        add a,a
        ld c,a
        ld b,0
        ld hl,cg_bnd
        add hl,bc
        ld c,(hl)
        inc hl
        ld a,(hl)
        add a,e
        ld b,a
        ld a,d
        or a
        jr z,cgbrw1
        dec hl
        dec hl
        ld a,(hl)
        add a,e
        cp c
        jr c,cgbrw1
        ld c,a
cgbrw1:
        ld a,b
        sub c
        ld b,a
        ret
cgb_next:                        ; the next band (CG_BK + 1): Z when the four are done (0 again)
        ld a,(CG_BK)
        inc a
        and 3
        ld (CG_BK),a
        ret
cgb_nextb:                       ; Z when the copies are done: the whole job's (one), a band job's (its fourth band)
        ld a,(CG_BD)
        or a
        ret z
        jr cgb_next
cgb_base:                        ; A = the ring's base: the box drawn's origin (+11) less its row in the union, modulo
        push bc                 ; CG_RN (BC kept)
        ld a,(LVD+2)
        ld hl,LVD+7
        sub (hl)
        ld b,a
        ld a,(LVD+11)
        sub b
cgbb1:
        bit 7,a
        jr z,cgbb2
        add a,CG_RN
        jr cgbb1
cgbb2:
        pop bc
        ret
cgb_ring:                        ; A = 0: the ring's lines into the scratch, 1: the scratch's into the ring; C = the
        or a                    ; union's first row (its ring line: base + C, modulo CG_RN), B = the rows; at the box
        push af                 ; drawn's x in the scratch, its width. One HMMM a call, cut at the ring's end (CG_BK
        ld a,b                  ; bit 7: the second part next): NC when a part is left, C when done
        or a
        jr z,cgbr_0
        call cgb_base
        add a,c
        cp CG_RN
        jr c,cgbr1
        sub CG_RN
cgbr1:
        ld e,a                  ; E = the ring's line
        ld a,(CG_BK)
        rlca
        jr c,cgbr2
        ld a,e
        add a,b
        cp CG_RN+1
        jr c,cgbr_1              ; (within the ring: one copy)
        ld a,CG_RN              ; (the first part: to the ring's end)
        sub e
        ld b,a
        ld a,(CG_BK)
        or 80h
        ld (CG_BK),a
        pop af
        call cgbr_cmd
        or a
        ret
cgbr2:
        ld a,(CG_BK)            ; (the second part: from the ring's line 0, the rows after the first part's)
        and 7Fh
        ld (CG_BK),a
        ld a,CG_RN
        sub e
        ld d,a
        add a,c
        ld c,a
        ld a,b
        sub d
        ld b,a
        ld e,0
cgbr_1:
        pop af
        call cgbr_cmd
        scf
        ret
cgbr_0:
        pop af
        scf
        ret
cgbr_cmd:                        ; F: Z the ring into the scratch, NZ the other way; B rows between the ring's line E
        push af                 ; and the union's row C
        push de
        ld hl,(LVD)             ; (the box drawn's x in the scratch: a band job's box has the same)
        ld a,(LVD+7)
        call cj_sxy
        ld a,c
        add a,CG_SY-512
        ld d,a
        pop hl
        ld a,l
        add a,CG_CY-512
        ld h,a
        call cg_cx
        ld l,a
        pop af
        jr z,cgbrc1
        ex de,hl
cgbrc1:
        ld a,(LVD+3)
        ld c,a
        ld a,0D0h               ; (HMMM)
        jp cv_cmd
cgb_ucopy:                       ; cj_ucopy; a band job's: the band CG_BK's rows only
        call cj_ucopy
        ld a,(CG_BD)
        or a
        ret z
        call cgb_rows
        ld a,b
        ld (gc_h),a
        ld a,(LVD+7)
        add a,c
        ld (gc_y),a
        ld b,0
        ld hl,CG_SY
        add hl,bc
        ld (gc_oy),hl
        ret
cj3_c:                          ; C when gn_part is below the rectangles' count (a band job's: its four bands)
        ld a,(CG_BD)
        or a
        ld a,(gn_part)
        jr nz,cj3cb
        cp CGP_N
        ret
cj3cb:
        cp 4*CGP_N
        ret
cj3_band:                       ; A = a band job's piece: A = its rectangle (A mod CGP_N); CG2+5, +6: the job's box's
        ld b,0                  ; picture rows cut to the band's (A / CGP_N) rows of the union, less the box's row there
cjb0:                           ; (the rows between the bands within them get their sides)
        cp CGP_N
        jr c,cjb1
        sub CGP_N
        inc b
        jr cjb0
cjb1:
        push af
        ld a,(LVD+18)           ; (the box's rows, as cj3 sets them)
        neg
        ld hl,LVD+15
        add a,(hl)
        ld (CG2+5),a
        ld hl,LVD+17
        add a,(hl)
        ld (CG2+6),a
        ld a,b
        call cgb_rowsa          ; C = the band's first union row, B = its rows
        ld a,(LVD+15)
        ld hl,LVD+7
        sub (hl)
        ld e,a                  ; E = the box's row in the union
        ld a,c
        sub e
        jr nc,cjb2
        xor a
cjb2:
        ld hl,CG2+5
        cp (hl)
        jr c,cjb3
        ld (hl),a
cjb3:
        ld a,c
        add a,b
        sub e
        jr nc,cjb4
        xor a
cjb4:
        ld hl,CG2+6
        cp (hl)
        jr nc,cjb5
        ld (hl),a
cjb5:
        pop af
        ret
cgb_vr:                          ; NZ in the vertical blank (S#2 bit 6; R#15 left at 2, as vdp_busy leaves it)
        ld a,2
        di
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a
        in a,(VDP_CTRL)
        ei
        and 40h
        ret
cg_bnd:  db 0,13,23,25,55,57,72,80      ; the bands: first row, past the last (rows 9-12: the roof's shading)
        include "cagetrim.asm"  ; (oc0) x_cg_trim, a file of its own: the V9990 edition runs it without this bank

cg_vneed:                       ; (M6b3: msx/vscroll_far.asm's x_vr_need, moved here from FAR2, which map 6's fighters'
        ld a,(rj_on)            ; tile strips filled) NZ while a row job runs or the view's own rows are not all drawn
        or a                    ; (vr_want's test without its row each side, which the feeder starts between two cage
        ret nz                  ; jobs): the cage's job waits for them (A, BC, DE, HL spent)
cgv_rows:                       ; (FIX44: cg_vnr's way in, the view's own rows only)
        ld hl,(cam_y)           ; (FAR2's cy_rows: B the view's first map row, C its last)
        ld de,-256
        add hl,de
        ld a,(st_viewy)
        ld e,a
        ld d,0
        add hl,de               ; (its top)
        push hl
        call cgv_row
        ld b,a
        pop hl
        ld de,PLAY_H-1
        add hl,de
        call cgv_row
        ld c,a
        ld a,(dr1)
        cp c
        jr c,cgv_yes
        ld a,b
        ld hl,dr0
        cp (hl)                 ; (dr0 at or above the view's first row: none)
        jr nc,cgv_no
cgv_yes:
        or 1
        ret
cgv_no:
        xor a
        ret
cgv_row:                        ; A = HL / 16 (FAR2's vin_row)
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
