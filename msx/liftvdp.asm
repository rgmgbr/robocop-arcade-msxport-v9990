; msx/liftvdp.asm (included by msx/far5.asm, run from FAR5 at A000h; F7b, 2026-11-18): the lifts' pictures drawn into
; the play field by the VDP (option A, the user's choice of 2026-11-12), on the flying drum's pattern (msx/drumvdp.asm).
; Map 4's platform (a lift of look 0; tools/msxlift.py: the arcade's $4CC and $4CD in palette 1, 32 x 16, its row 0
; empty) at the lift's x - 15 and y - 15 (lift_draw $1955A); its logic is msx/lift_far.asm's (task_1B). The cage of maps
; 6-7 (look 1) is msx/cagevdp.asm's (FAR21: lv_tick and lv_step pass it on). Each tick before the drum's (bk_tick_d: ED-209's phase-0 tick), the job's box (lv_want:
; the picture's rows with pixels at its y now, its columns widened to even sides, cut to the view's lines and to the
; columns the page holds, on the V9958 those within 16 px of the view; none where the mover's picture, a grenade's, the
; crates' explosion's or the drum's lies: the drum's rule) against the box drawn. When they differ, the job free (ed_job)
; and the scroll with no column or page build to start first (bk_scroll's bksc_h), its job, ed_job 72-78, a command a
; feeder call (x_bk_feed
; through df_step, the VDP idle; inside a V9938 page build as a mover's):
;   72 the page shown under the union of the two boxes into the scratch (HMMM, vm_copy); 73 the box drawn's background
;   from its cache over it; 74 the job's box's background into the cache; 75 the picture (LMMM TIMP: no entry 0); 76
;   the scratch onto the V9938's page being built (none while its build is parked before those lines: bp_skip); 77
;   onto the page shown; 78 drawn.
; vm_copy splits the copies at the V9958 ring's page edge and the vertical maps' seam (a box across page line 255 is
; not drawn, as the drum). Before a row job takes a ring row, msx/vscroll_far.asm's lv_trim takes its lines out of the
; box drawn, the cache's origin with them. The other VDP objects' jobs wait while its picture drawn or its job's union
; lies over theirs (the fixed code's df_meet; the drum's x_df_tick6 counts it as an obstacle). VRAM (msx/equ.inc LV_*:
; page 3, the field caches' lines, free in map 4, which has no field object): the picture at x 0-31 of 864-879
; (msx/far10.asm loads it at the map's start), its cache at x 0-33 of 880-895, the scratch at x 40-79 of 864-927. Its
; state: LVD (msx/ram.inc), in the dumps' .ramc (tools/checkframe.py draws it).
LVL:       equ LF_RAM          ; (the first lift's slot: +1 its look, +2 x, +4 y; msx/lift_far.asm)

lv_tick:                        ; (bk_tick_d, before the drum's) maps whose first lift is map 4's platform
        ld a,(lf_n)
        or a
        if V9K                  ; (jy2) no V9958 job: the V9990 draws the lifts from their slots (LF_RAM, msx/lift_far.asm:
        ret                     ; their rules never read LVD, what this job drew); the same bytes for the maps without one
        else
        ret z
        endif
        ld a,(LVL+1)
        or a
        if M6_ON                ; (M6a5b: only with map 6 in the ROM; without it main's code byte for byte)
        jr z,lvt0
        dec a                   ; (M6a2: look 1, maps 6-7's cage: msx/cagevdp.asm in FAR21)
        ret nz
        ld a,FAR21_BANK
        ld hl,cg_tick
        jp fx_far
lvt0:
        else
        ret nz
        endif
        ld a,(ed_job)
        or a
        ret nz
        call lv_want
        ld a,(LVD+16)
        or a
        call nz,lv_obst
        ld a,(LVD+3)            ; the job's box against the one drawn (width 0: none)
        or a
        jr nz,lvt1
        ld a,(LVD+16)
        or a
        ret z                   ; (none drawn, none wanted)
        jr lv_job
lvt1:
        ld a,(LVD+16)
        or a
        jr z,lv_job             ; (drawn, none wanted: its end)
        ld hl,LVD
        ld de,LVD+13
        ld b,5                  ; x (word), line, width, lines
lvt2:
        ld a,(de)
        cp (hl)
        jr nz,lv_job
        inc hl
        inc de
        djnz lvt2
        ld a,(LVD+18)           ; and the picture's line
        ld hl,LVD+10
        cp (hl)
        ret z
lv_job:
        call lv_union           ; NZ: over the scratch: the picture drawn off first
        jr z,lvj1
        xor a
        ld (LVD+16),a
        call lv_union
lvj1:
        call bksc_h             ; (the scroll's work first, as a mover's: F5_DESIGN 6.5, bk_scroll's columns and V9938
        ret nz                  ; builds; Z: the job starts, inside a build when it asked for it. Not the row jobs':
                                ; its boxes lie in the view's lines, a row job's outside them, and the row it takes
                                ; leaves the box drawn first, lv_trim. Waiting for them, the platform lagged RoboCop
                                ; by up to 18 px on his ride, the camera's row jobs one after another)
        xor a
        ld (gn_part),a
        ld (vm_vp),a
        inc a
        ld (LV_ANY),a
        ld a,LV_JOB
        ld (ed_job),a
        ret

lv_want:                        ; the job's box (LVD+13 on: msx/ram.inc), width 0 when none
        xor a
        ld (LVD+16),a
        ld hl,(LVL+4)           ; the picture's row 0: y - 15 (its page line the low byte of y - 15 - 256)
        ld de,-15
        add hl,de
        ld a,l
        ld (LVD+18),a
        ld de,(v_eby)           ; its rows with pixels cut to the view's lines, v_eby + 7 to + PLAY_H - 1
        ld bc,7
        ex de,hl
        add hl,bc
        ex de,hl                ; DE = the view's first line
        ld bc,LV_R0
        add hl,bc               ; HL = its first row with pixels
        or a
        sbc hl,de
        add hl,de
        jr nc,lvw1
        ld h,d
        ld l,e
lvw1:
        push hl                 ; (SP) = its first line
        ld hl,PLAY_H
        add hl,de
        ex de,hl                ; DE = past the view's last line
        ld hl,(LVL+4)
        ld bc,LV_R0+LV_ROWS-15
        add hl,bc               ; HL = past its last row
        or a
        sbc hl,de
        add hl,de
        jr c,lvw2
        ex de,hl
lvw2:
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
        dec a                   ; (never across the ring's line 255, as the drum)
        add a,e
        ret c
        ld a,e
        ld (LVD+15),a
        ld hl,(LVL+2)           ; its columns: from the picture's map x (x - 15 - 256), even sides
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
        call lv_page            ; DE = the first map x the page holds for it, BC = past the last
        pop hl
        or a
        sbc hl,de
        add hl,de
        jr nc,lvw3
        ex de,hl
lvw3:
        ex (sp),hl              ; (SP) = the left, HL = past the right
        or a
        sbc hl,bc
        add hl,bc
        jr c,lvw4
        ld h,b
        ld l,c
lvw4:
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
lv_page:                        ; DE = the page's first map x for the lift, BC = past its last: the V9938's page
        ld a,(is9958)           ; shown; the V9958's columns drawn within [cx - 1, cx + 17], v58_columns' range
        or a
        jr z,lvp38
        call cx_of
        ld c,a
        add a,17
        ld b,a
        ld a,c
        or a
        jr z,lvp1
        dec a
lvp1:
        ld c,a                  ; C = cx - 1, B = cx + 17
        ld a,(col_lo)
        cp c
        jr c,lvp2
        ld c,a
lvp2:
        ld a,(col_hi)
        cp b
        jr nc,lvp3
        ld b,a
lvp3:
        ld a,c
        call lv_x16
        ex de,hl
        ld a,b
        inc a
        call lv_x16
        ld b,h
        ld c,l
        ret
lvp38:
        ld de,(d_base)
        ld hl,256
        add hl,de
        ld b,h
        ld c,l
        ret
lv_x16:                         ; HL = A x 16
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ret

lv_obst:                        ; the job's box none when it meets the mover's picture drawn, a grenade's, the crates'
        ld de,(bk_dx)           ; explosion's or the flying drum's (msx/drum6.asm df_obst's rule)
        ld a,d
        and e
        inc a
        jr z,lvo1
        ld a,(bk_dw)
        ld b,a
        ld a,(bk_dy)
        ld c,a
        ld a,(bk_dh)
        call lv_rm
        jr nz,lvo_no
lvo1:
        ld hl,gn_s
        call lvo_gn
        jr nz,lvo_no
        ld hl,gn_s+GS_LEN
        call lvo_gn
        jr nz,lvo_no
        ld a,(ED_PH+2)          ; (bm_on, msx/boom.asm: its box at ED_PH + 3, + 5)
        or a
        jr z,lvo2
        ld de,(ED_PH+3)
        ld a,(ED_PH+5)
        ld c,a
        ld b,BM_W
        ld a,BM_H
        call lv_rm
        jr nz,lvo_no
lvo2:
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
        call lv_rm
        ret z
lvo_no:
        xor a
        ld (LVD+16),a
        ret
lvo_gn:                         ; HL -> a grenade's slot: NZ when its box drawn meets the job's box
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
lv_rm:                          ; DE = a box's map x, B its width, C its first page line, A its lines: NZ when it
        ld h,a                  ; meets the job's box (lines modulo 256)
        ld a,(LVD+17)
        ld l,a
        ld a,(LVD+15)
        neg
        add a,c                 ; (its line - the job's)
        cp l
        jr c,lvr_x
        neg
        cp h
        jr nc,lvr_no
lvr_x:
        ld hl,(LVD+13)
        or a
        sbc hl,de
        jr c,lvr_l
        ld a,h                  ; (the job's box right of its x: within its width?)
        or a
        jr nz,lvr_no
        ld a,l
        cp b
        jr lvr_c
lvr_l:
        ld a,l                  ; (left of it: its x within the job's box?)
        cpl
        ld l,a
        ld a,h
        cpl
        ld h,a
        inc hl
        ld a,h
        or a
        jr nz,lvr_no
        ld a,(LVD+16)
        ld h,a
        ld a,l
        cp h
lvr_c:
        jr nc,lvr_no
        or 1
        ret
lvr_no:
        xor a
        ret

lv_union:                       ; the job's union (LVD+5 on) of the box drawn and the job's box (width 0: none): NZ
        ld a,(LVD+3)            ; when over the scratch
        or a
        jr nz,lvu_d
        ld hl,(LVD+13)          ; (none drawn: the job's box)
        ld a,(LVD+16)
        ld b,a
        ld a,(LVD+15)
        ld c,a
        ld a,(LVD+17)
        jr lvu_set
lvu_d:
        ld a,(LVD+16)
        or a
        jr nz,lvu_two
        ld hl,(LVD)             ; (none wanted: the box drawn)
        ld a,(LVD+3)
        ld b,a
        ld a,(LVD+2)
        ld c,a
        ld a,(LVD+4)
lvu_set:                        ; HL = its map x, B its width, C its first line, A its lines
        ld (LVD+5),hl
        ld e,a
        ld a,c
        ld (LVD+7),a
        ld a,b
        ld (LVD+8),a
        jr lvu_chk
lvu_two:
        ld hl,(LVD)             ; the right: the farther of the two
        ld a,(LVD+3)
        call lvu_r
        push de
        ld hl,(LVD+13)
        ld a,(LVD+16)
        call lvu_r
        pop hl
        or a
        sbc hl,de
        add hl,de
        jr nc,lvu1
        ex de,hl
lvu1:
        push hl                 ; (SP) = past the right
        ld hl,(LVD)             ; the left: the nearer
        ld de,(LVD+13)
        or a
        sbc hl,de
        add hl,de
        jr c,lvu2
        ex de,hl
lvu2:
        ld (LVD+5),hl
        ex de,hl
        pop hl
        or a
        sbc hl,de
        ld a,h
        or a
        jr nz,lvu_big
        ld a,l
        ld (LVD+8),a
        ld a,(LVD+2)            ; the lines: from the higher box's line (modulo 256) to the lower end
        ld b,a
        ld a,(LVD+15)
        sub b                   ; (the job's line - the drawn's)
        cp 128
        jr c,lvu3
        neg                     ; (the job's higher: the drawn's end from its line)
        ld b,a
        ld a,(LVD+4)
        add a,b
        jr c,lvu_big
        ld c,a
        ld a,(LVD+17)           ; (the job's end)
        ld hl,LVD+15
        jr lvu4
lvu3:
        ld b,a                  ; (the drawn's higher or level: the job's end from its line)
        ld a,(LVD+17)
        add a,b
        jr c,lvu_big
        ld c,a
        ld a,(LVD+4)            ; (the drawn's end)
        ld hl,LVD+2
lvu4:
        cp c                    ; the union's lines: the farther end
        jr nc,lvu5
        ld a,c
lvu5:
        ld e,a
        ld a,(hl)               ; its first line: the higher box's
        ld (LVD+7),a
lvu_chk:                        ; E = the lines
        ld a,e
        ld (LVD+9),a
        cp LV_SH+1
        jr nc,lvu_big
        ld a,(LVD+8)
        cp LV_SW+1
        jr nc,lvu_big
        xor a
        ret
lvu_big:
        or 1
        ret
lvu_r:                          ; HL = a map x, A = a width: DE = past its right
        ld e,a
        ld d,0
        add hl,de
        ex de,hl
        ret

; --- its job (A = ed_job - 72, from df_step)
lv_sb:
        if RBV
        cp RB_JOB-72            ; (F10f4: 104 on, map 5's dome robots: msx/rbjob.inc in FAR23)
        jr nc,lv_rb
        endif
        ld a,FAR17_BANK
        ld hl,sb_step17
        jp fx_far
        if RBV
lv_rb:
        ld a,FAR23_BANK
        ld hl,rb_step23
        jp fx_far
        endif
lv_step:
        cp SB_JOB-72            ; (F8b: 96 on, map 3's slabs: msx/far17.asm)
        jr nc,lv_sb
        cp MG_JOB-72            ; (F7t1f: 88 on, map 4's magnets: msx/magvdp.asm in FAR14)
        jp nc,mg_step5
        cp PM_JOB-72            ; (F7t3b: 80 on, map 4's presses: msx/pressvdp.asm)
        jp nc,pm_step
        if M6_ON                ; (M6a5b: only with map 6 in the ROM; without it main's code byte for byte)
        ld c,a
        ld a,(LVL+1)            ; (M6a2: maps 6-7's cage, C = the step)
        or a
        ld a,c
        jr z,lvs0
        ld a,FAR21_BANK
        ld hl,cg_step
        jp fx_far
lvs0:
        endif
        or a
        jr z,lj0
        dec a
        jr z,lj1
        dec a
        jr z,lj2
        dec a
        jr z,lj3
        dec a
        jp z,lj4
        dec a
        jp z,lj5
        jp lj6
lj0:                            ; 72: the page shown under the union into the scratch
        ld a,1
        ld c,0
        call lj_ucopy
        call vm_copy
        ret nc
        ld a,LV_JOB+1
        ld (ed_job),a
        ret
lj1:                            ; 73: the box drawn's background from its cache over it (HMMM: even sides)
        ld a,LV_JOB+2
        ld (ed_job),a
        ld a,(LVD+3)
        or a
        ret z
        ld hl,(LVD)
        ld a,(LVD+2)
        call lj_sxy
        ld a,(LVD+11)           ; (the cache's line: its origin's, lines trimmed off the top skipped)
        add a,LV_CY-768
        ld h,a
        ld l,0
        ld a,(LVD+3)
        ld c,a
        ld a,(LVD+4)
        ld b,a
        ld a,0D0h               ; (HMMM)
        jp lv_cmd
lj2:                            ; 74: the job's box's background into the cache
        ld a,LV_JOB+3
        ld (ed_job),a
        ld a,(LVD+16)
        or a
        jr nz,lj2a
        ld a,LV_JOB+4           ; (none wanted: no picture)
        ld (ed_job),a
        ret
lj2a:
        ld hl,(LVD+13)
        ld a,(LVD+15)
        call lj_sxy
        ex de,hl
        ld de,(LV_CY-768)*256
        ld a,(LVD+16)
        ld c,a
        ld a,(LVD+17)
        ld b,a
        ld a,0D0h
        jr lv_cmd
lj3:                            ; 75: the picture (LMMM TIMP), its columns within the job's box
        ld a,LV_JOB+4
        ld (ed_job),a
        ld hl,(LVD+13)          ; the first column: the farther of the box's left and the picture's
        ld de,(LVD+19)
        or a
        sbc hl,de
        add hl,de
        jr nc,lj3a
        ex de,hl
lj3a:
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
        jr c,lj3b
        ex de,hl
lj3b:
        pop de                  ; DE = its first column's map x, HL = past its last
        or a
        sbc hl,de
        ret c
        ret z
        ld c,l                  ; C = its width
        ex de,hl
        push hl
        ld de,(LVD+19)
        or a
        sbc hl,de
        ld b,l                  ; B = its first column in the picture
        pop hl
        ld a,(LVD+15)
        call lj_sxy
        ld a,(LVD+18)           ; its first row: the job's line - the picture's row 0's
        neg
        ld hl,LVD+15
        add a,(hl)
        add a,LV_PY-768
        ld h,a
        ld l,b
        ld a,(LVD+17)
        ld b,a
        ld a,098h               ; (LMMM TIMP)
lv_cmd:                         ; page 3 to page 3: L = SX, H = SY - 768, E = DX, D = DY - 768, C = NX, B = NY, A = the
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
        ld a,3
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
lj_sxy:                         ; HL = a box's map x, A = its page line: E = its x in the scratch, D = its line - 768
        push bc                 ; (BC kept)
        ld c,a
        ld de,(LVD+5)
        or a
        sbc hl,de
        ld a,l
        add a,LV_SX
        ld e,a
        ld a,(LVD+7)
        neg
        add a,c
        add a,LV_SY-768
        ld d,a
        pop bc
        ret
lj4:                            ; 76: the scratch onto the page being built (none when the build is parked before
        ld a,(LVD+9)            ; the union's lines: its bands to come copy them from the page shown)
        ld c,a
        ld a,(LVD+7)
        call bp_skip
        jr c,lj4s
        xor a
        ld c,1
        call lj_ucopy
        call vm_copy
        ret nc
lj4s:
        ld a,LV_JOB+5
        ld (ed_job),a
        ret
lj5:                            ; 77: then onto the page shown
        xor a
        ld c,0
        call lj_ucopy
        call vm_copy
        ret nc
        ld a,LV_JOB+6
        ld (ed_job),a
        ret
lj6:                            ; 78: drawn: the job's box (width 0: none), the picture's line, the cache's origin 0
        ld hl,LVD+13
        ld de,LVD
        ld bc,5
        ldir
        ld a,(LVD+18)
        ld (LVD+10),a
        xor a
        ld (LVD+11),a
        ld (ed_job),a
        ld a,(LVD+3)
        ld (LV_ANY),a
        jp bp_out
lj_ucopy:                       ; gc_* for the union and the scratch: A = the direction, C = the page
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
        ld a,LV_SX
        ld (gc_ox),a
        ld hl,LV_SY
        ld (gc_oy),hl
        ret
