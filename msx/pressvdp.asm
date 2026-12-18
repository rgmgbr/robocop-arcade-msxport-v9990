; msx/pressvdp.asm (included by msx/far5.asm, run from FAR5 at A000h beside the other movers; F7t3b, 2026-11-22): map 4's
; two presses' moving parts (the platform and its two capped rods; msx/press.asm's logic) drawn into the play field by
; the VDP, behind their gantries, which lie in the map's tiles (tools/levelprops.py: the solids' cells). No cache of
; the page: each band of lines is composed in page 3's scratch (msx/equ.inc PM_*; build/archive/m2/f7/f7t3a.md's
; design that fits) from the map's tiles under it (HMMM from the tile cache, msx/tiles.asm tc_get: the scenery with
; the gantry), the moving part at the press's y over them (LMMM TIMP: the cap and rod column pm_capc at each rod, the
; platform pm_plat in two halves), the posts' cells over that (LMMM TIMP, pm_ovl: the gantry stays in front); then the
; band goes onto the V9938's page being built (msx/bikevdp.asm bp_skip) and onto the page shown (vm_copy), as
; msx/liftvdp.asm's job does. A band is made from the tiles and the y alone, so nothing drawn before is trusted.
; The moving part is 80 x 128 from (x - 39, y - 127) (tools/msxpress.py press.npz; the arcade's x and y: the map's
; are 256 less, the page's line the low byte of either): its caps (rows 9-15) and rods
; (x 4-11 and 68-75) over the scenery above the gantry (map rows 34-39), seen through the posts' windows and under
; the open middle in the gantry's rows (41-46); the gantry's top row (40, lines 640-655) hides it whole.
; Its state (PMS; x_lift_init clears it at the map's start), each press 5 bytes: +0 the y drawn (word), +2 the tile
; columns drawn (bits 0-4 of its five; 0: none), +3 the map rows drawn (word: bit k for row 34 + k): the cells drawn
; are those columns by those rows, all at that y. Each tick with no VDP job (bk_tick_d, after the lift's), pm_tick
; finds what a press wants: the columns the page holds whole (lv_page: the V9938's page shown, the V9958's columns
; drawn) by the rows the view's lines meet, at its y now, while it lives (states 1-4). Then one job: the y changed
; (kind 1: the platform's band over the old and the new y, then each cap's), or columns or rows came in (kind 0: a
; sweep of two-row bands over them), or a press gone (state 5) leaves its caps' rows (kind 0 with neither part: the
; tiles alone; its gantry's rows go with its cells, msx/solids.asm sd_show). No job while the press's region meets
; another VDP picture (msx/liftvdp.asm lv_obst: the mover's, a grenade's, the crates' explosion's, the drum's). The
; rows drawn are cut to the rows in view each tick, so a ring row a row job takes (outside the view's lines) is never
; trusted when it comes back into view: it is drawn again.
; (F7t3c, FAR5's room) What a press wants and the bands (pm_need's choice, pm_cols, pm_rows, pm_band) live in FAR16
; (msx/press16.asm), called through msx/isr.asm fx_far; the tick's checks and the job's steps stay here.
        include "press_ram.inc" ; (PMS, PMB, PMJ: shared with msx/press16.asm, FAR16)
        if (LVD-PMB-8) | (PRS-PMJ-14) | (PMS-LF_RAM-56-24) | (PM_BMS-PRS-2*PR_LEN-1)
        error "msx/pressvdp.asm: its RAM meets the magnets', the lift's picture's or the presses'"
        endif

pm_tick:                        ; (bk_tick_d) map 4: the presses' next job, if any (IX, IY kept: the callers'
        ld a,(st_map)           ; loops hold their slots in them)
        cp 4
        if V9K                  ; (jy2) no V9958 job: the V9990 draws the presses from their slots (PRS, msx/press.asm;
        ret                     ; their end, sps_gone, waits for PMS's drawn columns only: none ever)
        else
        ret nz
        endif
        ld a,(PRS+PR_ON)
        or a
        ret z
        ld a,(ed_job)
        or a
        jr nz,pm_pre
        push ix
        push iy
        call pm_first           ; (F7t3h) press 1 first at its spawn (pm_first)
        push af
        call pm_need
        pop bc                  ; (B = the press asked; F as pm_need left it)
        jr nz,pmt1
        ld a,b
        xor 1
        call pm_need
pmt1:
        pop iy
        pop ix
        ret
pm_first:                       ; (F7t3h) A = 1 when press 1 stands (states 1-4) with none of it drawn, else 0: its spawn's
        ld a,(PMS+5+2)          ; job goes before press 0's (on the V9958s press 0's job, asked first in the same tick,
        or a                    ; kept press 1 undrawn 1-2 frames after its spawn: F7t3g's 382/383)
        jr nz,pf0
        ld a,(PRS+PR_LEN)
        dec a
        cp 4
        ld a,1
        ret c
pf0:
        xor a
        ret
pm_pre:                        ; (F7t3e, the spawn lag) a job of the crates' explosion (ed_job 16-26) or of a grenade (32-43)
        cp PM_JOB               ; (F7t3j: a press's job, pm_pree)
        jr nc,pm_pree
        cp 32                   ; gives ed_job, between two of its steps, to a standing press none of it drawn: press 1
        jr nc,ppg               ; spawns mid-screen, as the arcade's does, while the explosion's job runs (it was missing
        sub 16                  ; 4-12 frames), press 0 while a grenade's waits for the V9938's page build. A grenade's
        cp 11                   ; gives it also to a press drawn PM_PRE px or more from its y (the Expert's press 0 lagged
        ret nc                  ; 18 px behind grenades' jobs). The job's step comes back at the press's job's end (pm_bmr)
        jr ppr0
ppg:
        cp 44
        ret nc
        ld a,(is9958)           ; (the V9938's only: there a grenade's job waits out the page build holding ed_job;
        or a                    ; on the V9958 the attempts only spent the Z80's time)
        ret nz
        ld a,(ed_job)
        cp 32
        jr z,ppr0               ; (its first step not issued yet: nothing of it under way)
        ld a,(gn_part)          ; (a copy's second part pending: it goes on first; its union must not meet the press's
        ld hl,vm_vp             ; region: pm_obst)
        or (hl)
        ret nz
ppr0:
        push ix
        push iy
        ld a,(ed_job)
        ld (PM_BMS),a
        xor a
        ld (ed_job),a
        call pm_first
        push af
        call pm_nw
        pop bc
        jr nz,ppr2
        ld a,b
        xor 1
        call pm_nw
ppr2:
        ld a,(ed_job)
        or a
        jr nz,ppr1
        ld hl,PM_BMS            ; (no job: the step back)
        ld a,(hl)
        ld (hl),0
        ld (ed_job),a
ppr1:
        pop iy
        pop ix
        ret
pm_pree:                        ; (F7t3j) press 1 standing with none of it drawn while press 0's job runs with none of its
        cp PM_JOB+8             ; bands on the pages yet (PM_CP bit 0) and no explosion's step held: press 0's job dropped,
        ret nc                  ; press 1's first, as on the other machines (the FS-A1GT's 382-383: press 0's chained job,
        ld a,(PMJ)              ; started just before press 1's spawn, kept it undrawn 2 frames). Dropped jobs leave press
        or a                    ; 0's pages and state as they were. If press 1 takes no job, press 0's starts again and
        ret nz                  ; is not dropped again before a job's end (PM_CP bit 1)
        ld a,(PM_CP)
        or a
        ret nz
        ld a,(PM_BMS)
        or a
        ret nz
        call pm_first
        or a
        ret z
        push ix
        push iy
        xor a
        ld (ed_job),a
        inc a
        call pm_need
        jr nz,ppe1
        ld a,2
        ld (PM_CP),a
        xor a
        call pm_need
ppe1:
        pop iy
        pop ix
        ret
PM_PRE:    equ 12              ; (F7t3e) px off its y that let a drawn press take a grenade's job's turn
pm_nw:                          ; A = a press: pm_need when none of it is drawn, or (a grenade's job held) drawn PM_PRE px
        ld (PMJ),a              ; or more from its y; else Z
        call pm_ixy
        ld c,a
        inc (iy+2)
        dec (iy+2)
        jp z,pm_need
        ld a,(PM_BMS)
        cp 32
        jr c,pnw_no
        ld l,(ix+PR_Y)
        ld h,(ix+PR_Y+1)
        ld e,(iy+0)
        ld d,(iy+1)
        or a
        sbc hl,de
        jr nc,pnw1
        ex de,hl
        ld hl,0
        or a
        sbc hl,de
pnw1:
        ld de,PM_PRE
        or a
        sbc hl,de
        ld a,c
        jp nc,pm_need
pnw_no:
        xor a
        ret
pm_need:                        ; A = a press: NZ when its job started (F7t3c: what it wants is decided in FAR16,
        ld (PMJ),a              ; msx/press16.asm, with the page's map x from lv_page in PMB, PMB+2)
        call lv_page
        ld (PMB),de
        ld (PMB+2),bc
        call pm_ixy             ; (F7t3d, the cost: "skip a press out of view") none of it drawn, and not standing
        ld a,(iy+2)             ; (0: not spawned, 5: gone) or its region (x - 39, 80 px) outside the page's map x:
        or a                    ; no job, without FAR16's work
        jr nz,pmn1
        ld a,(ix+0)
        dec a
        cp 4
        jp nc,pmn_no
        ld l,(ix+PR_X)
        ld h,(ix+PR_X+1)
        ld de,-39-256+80
        add hl,de               ; (past its right)
        ld de,(PMB)
        or a
        sbc hl,de
        jp c,pmn_no
        jp z,pmn_no
        ld de,-80
        add hl,de               ; (its left - the page's first)
        ld de,(PMB)
        add hl,de
        ld de,(PMB+2)
        or a
        sbc hl,de
        jr nc,pmn_no
pmn1:
        ld a,FAR16_BANK
        ld hl,pm_need16
        call fx_far             ; (NZ: a job wanted; IX, IY its press's)
        ret z
        call pm_obst            ; (on the press's region, x - 39, 80 px, lines 544-751, through the lift's job box,
        ld a,(LVD+16)           ; which lv_tick makes again before it reads it)
        or a
        ret z
        call pm_sch             ; (the scroll's work first, as the lift's, with the press's own age: F7t3c)
        jr z,pms1
        xor a
        ret
pm_obst:                        ; (F7t3e) lv_obst without the crates' explosion's box: its
        ld a,(PM_BMS)           ; bands go into the explosion's cache where they meet the box (pm_bmc), and the
        cp 33                   ; explosion's picture is made again over them at the job's end (pm_bmr). A grenade's
        jr c,pob1               ; job under way (pm_pre) keeps the press out while its union meets the press's region
        ld de,(gn_ux)
        ld a,(gn_uw)
        ld b,a
        ld a,(gn_uy)
        ld c,a
        ld a,(gn_uh)
        call lv_rm
        jr z,pob1
        xor a
        ld (LVD+16),a
        ret
pob1:                           ; (bm_on, msx/boom.asm: not checked; every press's job: a press drawn under the box kept
        ld de,(bk_dx)           ; still behind it, 22-35 px off on the V9958s, while the explosion ran) lv_obst without
        ld a,d                  ; the explosion's box (F7t3i: it was cleared in RAM while lv_obst ran, and a VBL there
        and e                   ; showed the checks no explosion: the C-BIOS MSX2+'s 390, its picture taken as wrong)
        inc a
        jr z,pob2
        ld a,(bk_dw)
        ld b,a
        ld a,(bk_dy)
        ld c,a
        ld a,(bk_dh)
        call lv_rm
        jp nz,lvo_no
pob2:
        ld hl,gn_s
        call lvo_gn
        jp nz,lvo_no
        ld hl,gn_s+GS_LEN
        call lvo_gn
        jp nz,lvo_no
        jp lvo2
pms1:
        call pm_band            ; its first band (none: the state set at once)
        jp nc,pm_end0
        ld hl,PM_CP             ; (F7t3j) none of its bands on the pages yet
        res 0,(hl)
        ld a,PM_JOB
        ld (ed_job),a
        or a
        ret
PM_OLD:    equ 12              ; (F7t3c) pm_sch: px off its y that make a press's picture old at once
pmn_no:
        xor a                   ; (Z: none)
        ret
pm_sch:                         ; (F7t3c) bksc_h with the press's own picture's age: on the V9938, while a page build
        ld a,(iy+2)             ; runs, a job runs between its bands once its picture has stood VM_DUE VBLs (vm_tj);
        or a                    ; vm_tj is the last job's end of any object, and the grenades' and the others' jobs
        jr z,psc_new            ; kept it young: the Expert never drew press 0 while the camera scrolled (F7t3b's run
        ld l,(ix+PR_Y)          ; and F7t3c's first). The press's age: PMJ+13, vbl_count at its last job's end; a
        ld h,(ix+PR_Y+1)        ; press none of it drawn, or drawn PM_OLD px or more from its y, as old as VM_DUE
        ld e,(iy+0)
        ld d,(iy+1)
        or a
        sbc hl,de
        jr nc,psc1
        ex de,hl
        ld hl,0
        or a
        sbc hl,de
psc1:
        ld de,PM_OLD
        or a
        sbc hl,de
        ld a,(PMJ+13)
        jr c,psc_set
        ld a,(is9958)           ; (F7t3g) a press PM_OLD px or more behind: on the V9958 only the ring's columns in view
        or a                    ; hold it back, as at its spawn (v58_need's margin columns kept press 1 drawn 17 px
        jr nz,psc_v58           ; behind on the FS-A1GT while the camera scrolled)
psc_old:
        ld a,(vbl_count)
        sub VM_DUE
psc_set:
        ld hl,vm_tj
        ld b,(hl)
        ld (hl),a
        push bc
        call bksc_h
        pop bc
        ld a,b
        ld (vm_tj),a
        ret
psc_new:                        ; (F7t3f) a press none of it drawn (its spawn, mid-screen as the arcade's): the frame
        ld a,(is9958)           ; after its spawn showed the gantry without it. On the V9958 only the ring's columns
        or a                    ; in view hold it back (v58_need asks one more each side: press 1 missed a frame); on
        jr nz,psc_v58           ; the V9938 the scroll's pace rule (tk_x, bksc_c) does not (press 0 missed a frame)
        ld hl,tk_x
        ld b,(hl)
        ld (hl),0
        push bc
        call psc_old
        pop bc
        ld a,b
        ld (tk_x),a
        ret
psc_v58:                        ; NZ when the ring lacks a column of [cx, cx + 16] (the view's)
        call cx_of
        ld l,a
        add a,16
        ld h,a
        ld a,(st_cols)
        dec a
        cp h
        jr c,pv5
        ld a,h
pv5:
        ld b,a
        ld a,(col_hi)
        cp b
        jr c,pv5y
        ld a,(col_lo)
        cp l
        jr z,pv5n
        jr c,pv5n
pv5y:
        or 1
        ret
pv5n:
        xor a
        ret
pm_band:                        ; the job's next band (msx/press16.asm, FAR16): C when one, NC when none is left
        ld a,FAR16_BANK         ; (IX, IY: the press's, from pm_ixy there)
        ld hl,pm_band16
        jp fx_far

pm_ixy:                         ; IX -> PMJ's press's logic, IY -> its state
        ld a,(PMJ)
        ld ix,PRS
        ld iy,PMS
        or a
        ret z
        ld ix,PRS+PR_LEN
        ld iy,PMS+5
        ret


pm_in:                          ; C = a column, HL -> a first and a last column: C when outside them
        ld a,c
        cp (hl)
        ret c
        inc hl
        ld a,(hl)
        cp c
        ret

; --- its job (A = ed_job - PM_JOB, from lv_step): a band's commands, a command a call (one that issues none goes
; on to the next at once), then the next band; the job's end sets the press's state
pm_step:                        ; (IX and IY kept: the feeder runs from pump, inside other objects' slot loops)
        ld a,(is9958)           ; (F7t3i) V9958: a column the ring lacks (v58_need: [cx - 1, cx + 17]) starts first,
        or a                    ; between two of the job's steps; feed_step draws it (feed_one) before the job goes on,
        jr z,pst0               ; and pump leaves the job while it is drawn. Jobs one after another (pm_end's chain)
        ld a,(cj_row)           ; kept v58_columns from running: the FS-A1GT's newest column shown undrawn (388-390).
        cp CJ_END               ; The new column's ring slot holds a column 14 or more left of the view, never one of
        jr c,pst0               ; the job's (lv_page: within [cx - 1, cx + 17])
        call v58_need
        jp nz,v58_columns
pst0:
        push ix
        push iy
        ld b,40                 ; (at most so many steps without a command)
pst1:
        push bc
        call pm_one
        pop bc
        ld a,(ed_job)
        cp PM_JOB               ; (F7t3e: at its end ed_job may hold the crates' explosion's step again, pm_bmr)
        jr c,pst2
        call vdp_busy
        rrca
        jr c,pst2
        djnz pst1
pst2:
        pop iy
        pop ix
        ret
pm_one:
        ld a,(PMB+5)
        or a
        jp z,pm_bg
        dec a
        jp z,pm_rod
        dec a
        jp z,pm_plt
        dec a
        jp z,pm_ovl
        dec a                   ; (F7t3h: the band into the explosion's cache first, then its picture over the band,
        jp z,pm_bmc             ; then the band onto the pages)
        dec a
        jp z,pm_bmo
        dec a
        jp z,pm_cp1
        dec a
        jp z,pm_cp0
        call pm_band            ; (8: the band done)
        ret c
pm_end:                         ; the job's end: the press's state
        call pm_end0            ; (F7t3i: its state first, then ed_job: a VBL between the two showed the checks the
        ld (ed_job),a           ; band drawn at the new y with the old y in PMS and no job: the Expert's 417; A = 0)
        call bp_out
        ld a,FAR16_BANK         ; (F7t3e) the crates' explosion's job step back (msx/press16.asm pm_bmr)
        ld hl,pm_bmr16
        call fx_far
        ld a,(ed_job)           ; (F7t3g) no step given back: the job's press, standing, whose y moved while the job ran
        or a                    ; takes its next job at once (the FS-A1GT's first sweep of press 1 ran 8 ticks and ended
        ret nz                  ; 18 px behind; the frame before the next tick's pm_tick showed it there)
        ld a,(PMJ)              ; (F7t3h) press 1 spawned while press 0's job ran: its job at once, before the chain
        push af
        call pm_first
        or a
        call nz,pm_need
        pop bc
        ret nz
        push bc                 ; (F7t3i) then the other press: the chain kept the job's press's jobs one after another
        ld a,b                  ; while the other stood drawn out of the ring (the HB-F1XDJ's and the C-BIOS MSX2+'s
        xor 1                   ; press 0 drawn at y 715 while its y went to 681: PRESS NOT AT ITS PLACE, 398-419,
        call pm_need            ; once the scroll's columns went first)
        pop bc
        ret nz
        ld a,b
        ld (PMJ),a
        call pm_ixy
        ld a,(ix+0)
        dec a
        cp 4
        jr nc,pme_no
        ld a,(ix+PR_Y)
        cp (iy+0)
        jr nz,pme_go
        ld a,(ix+PR_Y+1)
        cp (iy+1)
        jr z,pme_no
pme_go:
        ld a,(PMJ)
        call pm_need
pme_no:
        xor a
        ret
pm_end0:
        ld a,(vbl_count)        ; (F7t3c: the press's picture's age from here, pm_sch)
        ld (PMJ+13),a
        call pm_ixy
        ld hl,(PMJ+1)
        ld (iy+0),l
        ld (iy+1),h
        ld a,(PMJ+9)
        ld (iy+2),a
        ld hl,(PMJ+10)
        ld (iy+3),l
        ld (iy+4),h
        xor a
        ld (PM_CP),a            ; (F7t3j) a job's end: a press-0 job may be dropped again
        ret

pm_next:                        ; the next phase
        ld hl,PMB+5
        inc (hl)
        xor a
        ld (PMB+6),a
        ld (PMB+7),a
        ret

pm_bmc:                         ; 4 (F7t3e): the band into the crates' explosion's cache where it meets its box (msx/press16.asm
        call pm_next            ; pm_bmc: C, cmd_p set; F7t3h: before the explosion's picture goes over the band)
        ld a,FAR16_BANK
        ld hl,pm_bmc16
        call fx_far
        jp nc,pm_one
        ld a,090h               ; (LMMM, IMP: any x)
        jp pm_go
pm_bmo:                         ; 5 (F7t3h): the explosion's picture on the pages over the band where it meets its box
        call pm_next            ; (msx/press16.asm pm_bmo16: C, cmd_p set)
        ld a,FAR16_BANK
        ld hl,pm_bmo16
        call fx_far
        jp nc,pm_one
        ld a,098h               ; (LMMM, TIMP)
        jp pm_go

pm_rpart:                       ; PMB+6 = a row of the band (0, 1, 2): C when it is one, with B = its map row, C = its
        ld hl,(PMB)             ; first line in the tile (0-15), D = its lines, E = its line in the scratch
        ld a,(PMB+6)            ; (from the band's first)
        or a
        jr z,prp1
        ld a,l                  ; (the band's first line, up to the next tile's)
        and 0F0h
        ld l,a
        ld a,(PMB+6)
        add a,a
        add a,a
        add a,a
        add a,a
        add a,l
        ld l,a
        jr nc,prp1
        inc h
prp1:                           ; HL = this part's first line
        push hl
        ld de,(PMB)
        or a
        sbc hl,de
        ld a,l                  ; (its line in the scratch)
        ld e,a
        ld a,(PMB+2)
        sub l
        pop hl
        jr c,prp_no
        jr z,prp_no             ; (past the band's end: NC)
        ld d,a                  ; D = the band's lines left
        ld a,l
        and 15
        ld c,a
        neg
        add a,16                ; (to the tile's end)
        cp d
        jr nc,prp2
        ld d,a
prp2:
        add hl,hl               ; B = the map row: line / 16
        add hl,hl
        add hl,hl
        add hl,hl
        ld b,h
        scf
        ret
prp_no:
        or a
        ret

pm_bg:                          ; 0: the tiles: PMB+6 the band's row, +7 the column
        call pm_rpart
        jp nc,pm_next
        ld a,(PMB+7)            ; (the first column at a row's start)
        or a
        jr nz,pbg1
        ld a,(PMB+3)
        ld (PMB+7),a
pbg1:
        push bc
        push de
        call pm_ixy
        ld a,(PMB+7)            ; the map column x 2: ((x - 39) / 16 + the column) x 2
        ld l,(ix+PR_X)
        ld h,(ix+PR_X+1)
        ld de,-39-256           ; (the map x: the arcade's x - 256)
        add hl,de
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl               ; H = (x - 39) / 16
        add a,h
        add a,a
        ld c,a
        ld b,0
        pop de
        pop hl                  ; H = the map row, L = its first line in the tile
        push de
        push hl
        ld a,h
        sub 16                  ; (the map's row: the arcade's y - 256, / 16)
        call map_word           ; DE = the cell's word
        ld a,d
        and 1
        ld d,a
        call tc_get             ; A = its slot
        pop hl
        pop de
        ld c,a
        and 15                  ; SX = 16 (slot mod 16)
        rlca
        rlca
        rlca
        rlca
        ld (cmd_p),a
        ld a,c                  ; SY = 512 + 16 (slot / 16) + the first line
        and 0F0h
        add a,l
        ld (cmd_p+2),a
        ld a,2
        ld (cmd_p+3),a
        ld a,(PMB+7)            ; DX = the scratch's x for the column
        call pm_cx
        ld (cmd_p+4),a
        ld a,e                  ; DY = the scratch's line
        ld b,16
        ld c,d
        call pm_dy
        ld a,(PMB+7)            ; (the next column; past the last, the next row)
        inc a
        ld hl,PMB+4
        cp (hl)
        jr z,pbg2
        jr c,pbg2
        ld hl,PMB+6
        inc (hl)
        xor a
pbg2:
        ld (PMB+7),a
        ld a,0D0h               ; (HMMM)
        jp pm_go

pm_cx:                          ; A = a column (0-4): A = its x in the scratch
        add a,a
        add a,a
        add a,a
        add a,a
        add a,PM_SX
        ret
pm_dy:                          ; A = a line of the scratch, B = NX, C = NY: DY, NX, NY into cmd_p
        add a,PM_SY&255
        ld (cmd_p+6),a
        ld a,PM_SY/256
        ld (cmd_p+7),a
        ld a,b
        ld (cmd_p+8),a
        ld a,c
        ld (cmd_p+10),a
        ret
pm_go:                          ; A = the command: cmd_p's other bytes, then issued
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

pm_mrow:                        ; HL = the band's first row of the moving part: its first line - (y - 127)
        ld hl,(PMJ+1)
        ld de,-127
        add hl,de
        ex de,hl
        ld hl,(PMB)
        or a
        sbc hl,de
        ret

pm_rod:                         ; 1: the caps and rods, rows 9-111 (PMB+6: the chunk's line in the band, +7 the rod)
        ld a,(PMJ+3)
        rrca
        jp nc,pm_skip2          ; (no moving part: the posts' cells next)
        ld a,(PMB+6)            ; (the band done: the platform next)
        ld e,a
        ld a,(PMB+2)
        cp e
        jp z,pm_nx1
        jp c,pm_nx1
        call pm_mrow            ; HL = the band's first row (DE spent)
        ld a,(PMB+6)
        ld e,a
        ld d,0
        add hl,de               ; HL = the chunk's row
        ld a,h                  ; (rows under 9: from 9)
        or a
        jp m,prd0
        jp nz,pm_nx1            ; (256 on: none)
        ld a,l
        cp 9
        jr nc,prd1
prd0:
        ld a,l                  ; (the band's line of row 9)
        neg
        add a,9
        add a,e
        ld (PMB+6),a
        ld e,a
        ld hl,PMB+2
        cp (hl)
        jr nc,pm_nx1
        ld l,9
prd1:
        ld a,l
        cp 112
        jr nc,pm_nx1            ; (the rods end at row 111)
        ld c,a                  ; C = the chunk's row
        ld b,a
        ld a,(PMB+2)            ; the band's rows left from here
        sub e
        ld d,a
        ld a,c
        cp 32
        jr nc,prd2
        ld a,32                 ; (rows 9-31: the column's own rows, to row 31)
        sub c
        ld e,a
        ld a,c
        sub 9                   ; (its row in pm_capc)
        jr prd3
prd2:
        ld e,16                 ; (rows 32-111: the rod's 16 rows)
        ld a,7
prd3:
        ld b,a                  ; B = the row in pm_capc
        ld a,112                ; (and never past row 111)
        sub c
        cp e
        jr nc,prd4
        ld e,a
prd4:
        ld a,d
        cp e
        jr nc,prd5
        ld e,a
prd5:                           ; E = the chunk's rows
        ld a,(PMB+7)            ; the rod: 0 column 0's, 1 column 4's, each when in the band's
        ld c,0
        or a
        jr z,prd6
        ld c,4
prd6:
        ld hl,PMB+3
        call pm_in
        jr nc,prd8
prd7:
        call prd_adv
        jp pm_one
prd8:
        ld a,PM_CX
        ld (cmd_p),a
        ld a,b
        add a,PM_CY&255
        ld (cmd_p+2),a
        ld a,PM_CY/256
        ld (cmd_p+3),a
        ld a,c
        call pm_cx
        ld (cmd_p+4),a
        ld a,(PMB+6)
        ld b,16
        ld c,e
        call pm_dy
        call prd_adv
        ld a,098h               ; (LMMM TIMP)
        jp pm_go
prd_adv:                        ; the next rod, or the next chunk (E = this one's rows)
        ld a,(PMB+7)
        xor 1
        ld (PMB+7),a
        ret nz
        ld a,(PMB+6)
        add a,e
        ld (PMB+6),a
        ret
pm_nx1:
        call pm_next
        jp pm_one
pm_skip2:
        ld a,3
        ld (PMB+5),a
        xor a
        ld (PMB+6),a
        ld (PMB+7),a
        jp pm_one

pm_plt:                         ; 2: the platform, rows 112-127, in two halves (PMB+7)
        call pm_mrow            ; HL = the band's first row
        ld de,-112
        add hl,de               ; (its row in pm_plat)
        ld a,(PMB+2)
        ld c,a                  ; C = the lines
        ld e,0                  ; E = the scratch's line
        bit 7,h
        jr z,ppl1
        ld a,l                  ; (rows before 112: the band's line of row 112)
        neg
        ld e,a
        ld a,c
        sub e
        jr c,pm_nx1
        jr z,pm_nx1
        ld c,a
        ld hl,0
ppl1:
        ld a,h
        or a
        jr nz,pm_nx1
        ld a,l
        cp 16
        jr nc,pm_nx1
        ld b,a                  ; B = the first row in pm_plat
        neg
        add a,16                ; (to row 127)
        cp c
        jr nc,ppl2
        ld c,a
ppl2:
        ld a,(PMB+7)
        or a
        ld a,PM_PX
        ld (cmd_p),a
        ld a,b
        jr z,ppl3
        add a,16                ; (the right half: 16 lines under the left)
ppl3:
        add a,PM_PY&255
        ld (cmd_p+2),a
        ld a,PM_PY/256
        ld (cmd_p+3),a
        ld a,(PMB+7)
        or a
        ld a,PM_SX
        jr z,ppl4
        ld a,PM_SX+40
ppl4:
        ld (cmd_p+4),a
        ld a,e
        ld b,40
        call pm_dy
        ld a,(PMB+7)
        inc a
        ld (PMB+7),a
        cp 2
        call nc,pm_next
        ld a,098h
        jp pm_go

pm_ovl:                         ; 3: the posts' cells over rows 41-46 (PMB+6 the band's row, +7 the post)
        ld a,(PMJ+3)
        and 2
        jp z,pm_nx1
        call pm_rpart
        jp nc,pm_nx1
        ld a,b                  ; (map rows 41-46 only)
        sub 41
        jr c,pov_adv
        cp 6
        jr nc,pov_adv
        sub 3                   ; the cell: rows 41-44 the first, 45 the second, 46 the third
        jp nc,pov1
        xor a
pov1:
        add a,a
        add a,a
        add a,a
        add a,a
        add a,PM_OX
        ld (cmd_p),a
        ld a,c
        add a,PM_OY&255
        ld (cmd_p+2),a
        ld a,PM_OY/256
        ld (cmd_p+3),a
        ld a,(PMB+7)            ; the post: 0 column 0, 1 column 4, each when in the band's
        ld c,0
        or a
        jr z,pov2
        ld c,4
pov2:
        ld hl,PMB+3
        call pm_in
        jr c,pov_adv
        ld a,c
        call pm_cx
        ld (cmd_p+4),a
        push de
        call pov_nx
        pop de
        ld a,e
        ld b,16
        ld c,d
        call pm_dy
        ld a,098h
        jp pm_go
pov_adv:
        call pov_nx
        jp pm_one
pov_nx:
        ld a,(PMB+7)
        xor 1
        ld (PMB+7),a
        ret nz
        ld hl,PMB+6
        inc (hl)
        ret

pm_cp1:                         ; 6: the scratch onto the V9938's page being built (none when its build is parked
        ld a,(PM_CP)            ; before the band's lines: its bands to come copy them from the page shown; F7t3j: PM_CP
        or 1                    ; bit 0, a band of the job on the pages, the job no longer dropped)
        ld (PM_CP),a
        ld a,(PMB+6)
        or a
        jr nz,pcp1x
        inc a
        ld (PMB+6),a
        ld a,(PMB+2)
        ld c,a
        ld a,(PMB)
        call bp_skip
        jr c,pm_nx2
        ld c,1
        call pm_gc
pcp1x:
        call vm_copy            ; (F7t3d) done: back to pm_step's loop, which waits for the VDP. Going on to step 5
        ret nc                  ; at once issued its copy over this one while it ran: the V9938 dropped the rest of
        jp pm_next              ; the copy onto the page being built (the Expert's stale caps and rods after a flip)
pm_nx2:
        call pm_next
        jp pm_one
pm_cp0:                         ; 7: onto the page shown
        ld a,(PM_CP)            ; (F7t3j)
        or 1
        ld (PM_CP),a
        ld a,(PMB+6)
        or a
        jr nz,pcp0x
        inc a
        ld (PMB+6),a
        ld c,0
        call pm_gc
pcp0x:
        call vm_copy            ; (F7t3d) done: the next band or the job's end once the VDP is idle (bp_out puts the
        ret nc                  ; build's band into last_cmd, which the split's stop issues again: never while this
        jp pm_next              ; copy runs)
pm_gc:                          ; gc_* for the band (C = the page): the scratch's columns of the band onto it
        xor a
        ld (gc_dir),a
        ld (gn_part),a
        ld (vm_vp),a
        ld a,c
        ld (gc_pg),a
        call pm_ixy
        ld a,(PMB+3)
        add a,a
        add a,a
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld l,(ix+PR_X)
        ld h,(ix+PR_X+1)
        add hl,de
        ld de,-39-256           ; (the map x: the arcade's x - 256)
        add hl,de
        ld (gc_x),hl
        ld a,(PMB)
        ld (gc_y),a
        ld a,(PMB+3)
        ld b,a
        ld a,(PMB+4)
        sub b
        inc a
        add a,a
        add a,a
        add a,a
        add a,a
        ld (gc_w),a
        ld a,(PMB+2)
        ld (gc_h),a
        ld a,b
        call pm_cx
        ld (gc_ox),a
        ld hl,PM_SY
        ld (gc_oy),hl
        ret
