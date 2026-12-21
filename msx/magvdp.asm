; msx/magvdp.asm (included by msx/far14.asm after msx/magnet.asm, run from FAR14 at A000h; F7t1f, 2026-11-22): map 4's
; magnets drawn into the play field by the VDP, behind RoboCop as the arcade's (his sprites lie over the scenery).
; F7t3b's press model (msx/pressvdp.asm): no cache of the page. Each band (one map row, 16 lines) is composed in the
; presses' scratch (msx/equ.inc PM_SX, PM_SY; one VDP job at a time) from the map's tiles under it (HMMM from the tile
; cache, msx/tiles.asm tc_get: the map's words, so a roller's frame now), the chain's cell at its phase over them (LMMM
; TIMP, one or two parts: a line L's cell row is (L - y - 1) mod 16), the magnet over that (LMMM TIMP); then the band
; goes onto the V9938's page being built (bp_skip's rule) and onto the page shown (gn_copy, assembled here).
; The arcade's frame (tools/msxmagnet.py, magnetpic.inc): the magnet 32 x 16 at (x - 15, y - 15), the chain's 14 cells
; of 16 x 16 above it at x - 7, tile-aligned (the map's column C = (x - 263) / 16), its pixels within x 4-11 of the
; column. The map's x and lines are the arcade's less 256.
; (UX1a, MG_SLIDE 1: tools/mkrom.py --mag 2, a draft: its picture lags 2-3 ticks) The chain slides with the magnet, as the arcade's: a line
; L shows the cell's row (L - y - 1) mod 16 (one or two parts, F7t1f's), and a new y redraws the whole picture (mv_dok).
; (F7t1g, MG_SLIDE 0) The chain is drawn as the map's cells: a map line L shows the cell's row L mod 16 (the arcade's (L - y - 1)
; mod 16 at y = the start y, 511 or 495: y = 15 mod 16), so the links above the magnet stay as they are while it moves
; and its joint shows the cell's row (y + 1) mod 16 (y moves by 12 and 8: 4 phases); the arcade's chain slides with it.
; Each tick only the change is drawn (mv_dok, mv_rowset): the rows of the chain's top that it left or reached, and the
; rows of the old and new magnet (its lines y - 15 to y of both, the chain's cells it passed with them), each band cut
; to the changed lines (MGL); the rest of the chain stays. A whole picture is drawn only when one is wanted where none
; is, when the page or the view brings in columns or rows not drawn, or when it goes.
; (MAG7, 2026-11-29) The flying drum is a solid, drawn into the solids' list $FFAF16, the first sprites_build copies:
; behind every object, the magnets included (REA: ARCADE_ANALYSIS "Sprite priority"). Its job no longer stops a magnet's
; (mv_go); the bands draw it between the tiles and the chain (mv_dst) and keep its cache free of the magnet; after its
; own job over a magnet that magnet's whole picture is drawn again before the picture is shown (mv_dfx, mh_lag).
MGR:       equ LF_RAM+52       ; C134h: each magnet's last row drawn (a map row), after PM_BMS (C133h, F7t3e's; r_gh C132h);
                               ; MG_DC holds the columns drawn (bits 5-7: C - 1, C, C + 1) and the first row (bits 0-4:
                               ; map 4's map is 512 lines, rows 0-31)
MGJ:       equ PMB             ; the job (the presses' band: theirs only while their job runs, scratch otherwise): +0
                               ;   the magnet, +1 the y drawn before it (MG_DY's), +2 the row, +3 the last row, +4 the
                               ;   step, +5 its counter, +6 the page's columns (MG_DC's bits), +7 the row's band: bits
                               ;   0-1 its first column, 2-3 its last, bit 7 the chain's 8 px alone (FFh: none)
MGL:       equ LF_RAM+55       ; C137h (F7t1g): the job's band lines (bits 4-7 the first, 0-3 the last; 0Fh a whole row);
                               ;   between mv_dok and the job's start, 80h when only the change is drawn
MV_PX:     equ PM_OX           ; the pictures (mv_load): the magnet x 160-191 of 880-895, the chain's cell x 192-207
MV_PY:     equ PM_OY+16        ;   (msx/equ.inc: the magnets' share of page 3, beside the presses' pictures)
MV_CX:     equ MV_PX+32
MG_DFPY:   equ 672             ; (MAG7) msx/drumvdp.asm DF_PY and DF_CY (FAR5's): the drum's picture and cache lines
MG_DFCY:   equ 719
MG_LAG:    equ 16              ; px off its y: the job before the grenades', and old at once for bksc_h
VM_DUE:    equ 6               ; (msx/bikevdp.asm's, FAR5: VBLs a picture stands before its job runs inside a build)
        if (MGR+3-MGL) | (MGL+1-MGS) | (PM_BMS+1-MGR)
        error "msx/magvdp.asm: MGR and MGL are not the 4 bytes between PM_BMS and the magnets' slots"
        endif

; --- the tick's want
mv_want1:                       ; (F7t1h: x_mg_tick's end, no far call) MG_WANT 1 when a magnet has a picture drawn or
        if V9K                  ; (jy2) no V9958 job: the V9990 draws the magnets from their slots (MGS, msx/magnet.asm)
        xor a
        ld (MG_WANT),a
        ret
        nop
        else
        ld ix,MGS               ; lives within 64 px of the screen: mv_scan's whole test then runs once a tick, from
        ld b,3                  ; mg_late5 (msx/far5.asm: map 4, MG_WANT and ed_job 0 tested first)
        endif
mwn1:
        ld a,(ix+MG_DY)
        or a
        jr nz,mwn_yes
        ld a,(ix+MG_ST)
        dec a
        cp 2
        jr nc,mwn2
        ld l,(ix+MG_X)
        ld h,(ix+MG_X+1)
        ld de,(cam_x)
        or a
        sbc hl,de
        ld de,-(256-64)
        add hl,de               ; (x - cam_x - 192: 0 to 383 within 64 px of the screen)
        ld de,384
        or a
        sbc hl,de
        jr c,mwn_yes
mwn2:
        ld de,MG_LEN
        add ix,de
        djnz mwn1
        xor a
        ld (MG_WANT),a
        ret
mwn_yes:
        ld a,1
        ld (MG_WANT),a
        ret
x_mv_tick:                      ; (msx/drumvdp.asm bk_tick_d through FAR5's mg_late5, after the presses': MG_WANT set,
        xor a                   ; ed_job 0) the tick's one scan and its job (IX, IY kept)
        ld (MG_WANT),a
        push ix
        push iy
        call mv_scan
        if (LAB == 90) | (LAB == 98) | (LAB == 83)
        call nz,mv_sdum         ; (UX1a2's calibration, labs 90 and 98: every magnet wanting, no job)
        else
        if MG_SLIDE
        call nz,mf_tick         ; (MAG9-S: no job for a magnet the strips draw at the picture, msx/magfast.asm)
        else
        call nz,mv_go
        endif
        endif
        pop iy
        pop ix
        ret

; --- (TM1, 2026-11-28) the turbo R's magnets: each picture drawn on its tick
; The magnets exist only when the R800 runs (msx/frame.asm tk_go calls x_mg_tick on cpu_r8 alone). UX1a's draft (MG_SLIDE)
; started one job a tick (x_mv_tick), so with the whole picture redrawn at each new y the magnets were drawn 2-3 ticks
; late. Here msx/frame.asm picture, before show_set, waits while a job runs or a magnet wants one: the jobs one after
; another (mv_scan, mv_go), the VDP fed between them (feed_step through fx_keep: the ring's columns first, then the
; job's next command, FAR5's lv_step). It ends when every magnet is drawn at its y, after MH_VBL VBLs, or after MH_TRY
; refusals (the ring first, or something over its region: lv_obst).
; (MAG5, 2026-11-29) Another object's job under way holds the picture only while a live magnet's picture stands off its
; y (mh_lag): the presses' jobs (ed_job 80-87) take 115-150 ms each on the FS-A1GT, and the hold waited them out with
; every magnet drawn (49 holds of 629 over 50 ms on UX1a's course). MH_VBL 12 -> 30: a magnet that lags waits out a
; press's job and the one chained after it (pm_end): at 12 the hold gave up at 190-200 ms in 10 holds, and one of them
; showed magnet 1 drawn 48 px above its y (UX1a's course, tick 250: MAG4's dump 247).
MH_VBL:    equ 30
MH_TRY:    equ 64
x_mv_hold:
        ld a,(st_map)
        cp 4
        ret nz
        if MG_SLIDE
        call mf_all             ; (MAG9-S) the moves the strips can draw, drawn first (msx/magfast.asm)
        endif
        push ix
        push iy
        ld a,(vbl_count)
        ld c,a                  ; (C: the first VBL; B: the refusals left; both on the stack between the calls)
        ld b,MH_TRY
mh1:
        push bc
        call mv_dfx             ; (MAG7) a drum's job ended over a magnet: its whole picture wanted
        ld a,(ed_job)
        or a
        jr z,mh_scan
        cp MG_JOB
        jr z,mh_feed            ; (the magnets' job: the VDP fed on to its end)
        call mh_lag             ; (MAG5) another object's job: the picture waits only while a drawn magnet lags
        jr z,mh_end
        jr mh_feed
mh_scan:
        call mv_scan            ; (none: the magnet lagging most)
        jr z,mh_end             ; (each drawn at its y: the picture may be shown)
        call mv_go
        ld a,(ed_job)
        or a
        jr nz,mh_feed           ; (its job started)
        pop bc                  ; (refused)
        dec b
        jr z,mh_out
        push bc
mh_feed:
        ld hl,feed_step
        call fx_keep
        pop bc
        ld a,(vbl_count)
        sub c
        cp MH_VBL
        jr c,mh1
        jr mh_out
mh_end:
        pop bc
        ld b,24                 ; (MAG8) a solid's redraw under way (msx/solids.asm x_sd_feed, cr_jk) goes on now, before
mhe1:                           ; the picture, while it steps: a cell that waited for a magnet's job (x_mv_meet) tries
        call mh_fd              ; again at once, not at the next VBL (sd_wv). e_r4 on the FS-A1GT (MAG 2): a blinking
        jr nz,mhe2              ; pickup under magnet 0 shown with 1 of its 2 cells new at t486. It stops when the redraw
        or a                    ; is done, makes no step (a cell under a picture: it waits as before) or after 24 feeds
        jr z,mh_out
        if MG_SLIDE
        push bc                 ; (MAG10) no step: a cell under a magnet's picture drawn waits (x_mv_meet), while that
        call mh_free            ; magnet's job had drawn its band from the map's new tile: the cell shown half new
        pop bc                  ; (e_r4 t612 on the FS-A1GT, 3 px at magnet 0's left edge). Each magnet drawn over the
        jr z,mh_out             ; cell forgets its columns (mv_dfx's way), the cell is drawn now over it, and the hold's
        call mh_fd              ; loop draws the magnet's whole picture again over the cell. A cell that still makes no
        jr nz,mhe3              ; step waits as before (the magnet's picture is whole: its columns are drawn again at
        or a                    ; the next want)
        jr nz,mh_out
mhe3:
        ld b,MH_TRY
        jp mh1
        else
        jr mh_out
        endif
mhe2:
        djnz mhe1
mh_out:
        pop iy
        pop ix
        ret
mh_fd:                          ; (MAG10, MAG8's feed) one feed of the solid's redraw, the VDP idle first: NZ when it
        push bc                 ; stepped (cr_jc moved) and goes on; Z with A 0 when it is done, Z with A non-zero when
mhf1:                           ; it made no step
        call vdp_busy
        rrca
        jr c,mhf1
        ld hl,(cr_jc)           ; (cr_jc, cr_js: its place)
        push hl
        ld a,(vbl_count)
        dec a
        ld (sd_wv),a
        ld hl,feed_step
        call fx_keep
        pop de
        pop bc
        ld a,(cr_jk)
        or a
        ret z
        ld hl,(cr_jc)
        sbc hl,de               ; (carry clear: or a)
        ret
        if MG_SLIDE
mh_free:                        ; (MAG10) the waiting cell (cr_strip, cr_row): each magnet drawn over it (mvm_one, no
        ld bc,0                 ; job running) forgets its columns (MG_DC bits 5-7); NZ when one did (IX, IY changed)
mhr1:
        push bc
        call mv_ixb
        pop bc
        push bc
        call mvm_one
        pop bc
        jr z,mhr2
        ld a,(ix+MG_DC)
        and 1Fh
        ld (ix+MG_DC),a
        inc c
mhr2:
        inc b
        ld a,b
        cp 3
        jr c,mhr1
        ld a,c
        or a
        ret
        endif
mv_dfx:                         ; (MAG7) once the drum's job is over (not ed_job 64-70), its union (msx/drumvdp.asm DFD + 5:
        ld a,(ed_job)           ; map x, line, width, lines; width 0 once taken here): every magnet drawn whose columns
        sub 64                  ; (map x - 279, 48 px) meet it forgets its columns (MG_DC bits 5-7, MG_DY kept). Its old
        cp 7                    ; box came back from its cache over the magnet, its new one went over it, and its cache
        ret c                   ; took the magnet's pixels: mv_want then wants the whole picture, mv_dst draws the drum
        ld a,(H_BLK+SDO_DF+8)   ; under the chain and the magnet and puts the tiles into its cache, and the hold waits
        or a                    ; for it (mh_lag)
        ret z
        ld ix,MGS
        ld b,3
mdx1:
        push bc
        ld a,(ix+MG_DY)
        or a
        jr z,mdx2
        ld hl,(H_BLK+SDO_DF+5)
        ld a,(H_BLK+SDO_DF+8)
        ld c,a
        ld b,0
        add hl,bc
        ex de,hl                ; (DE: past the union's last x)
        ld l,(ix+MG_X)
        ld h,(ix+MG_X+1)
        ld bc,-279
        add hl,bc
        push hl
        or a
        sbc hl,de
        pop hl
        jr nc,mdx2
        ld bc,48
        add hl,bc
        ld de,(H_BLK+SDO_DF+5)
        or a
        sbc hl,de
        jr c,mdx2
        jr z,mdx2
        ld a,(ix+MG_DC)
        and 1Fh
        ld (ix+MG_DC),a
mdx2:
        ld bc,MG_LEN
        add ix,bc
        pop bc
        djnz mdx1
        xor a
        ld (H_BLK+SDO_DF+8),a
        ret
mh_lag:                         ; (MAG5) NZ when a live magnet (states 1-2) is drawn (MG_DY) at a y other than its own
        ld ix,MGS               ; (mv_want's E: the low byte of y - 480), or not drawn with its columns (map x - 279,
        ld b,3                  ; 48 px) meeting the view's x (cam_x, 256 px): a picture never shown without it
mhl1:
        ld a,(ix+MG_ST)
        dec a
        cp 2
        jr nc,mhl2
        ld a,(ix+MG_DY)
        or a
        jr nz,mhl_y
        ld l,(ix+MG_X)
        ld h,(ix+MG_X+1)
        ld de,48-279
        add hl,de
        ld de,(cam_x)
        or a
        sbc hl,de               ; (HL: its columns' end less cam_x; in view for 1-303)
        bit 7,h
        jr nz,mhl2
        ld a,h
        or l
        jr z,mhl2
        ld de,-304
        add hl,de
        jr c,mhl2
        or 1
        ret
mhl_y:
        ld e,a
        ld a,(ix+MG_DC)         ; (MAG7) its columns forgotten (mv_dfx): its whole picture to come
        and 0E0h
        jr nz,mhl_y2
        inc a
        ret
mhl_y2:
        ld a,(ix+MG_Y)
        sub 480 & 255
        cp e
        ret nz
mhl2:
        ld de,MG_LEN
        add ix,de
        djnz mhl1
        xor a
        ret
        if (LAB == 90) | (LAB == 98) | (LAB == 83)
mv_sdum:                        ; (UX1a2) B = the magnet (mv_scan's): its state as drawn, as mv_go leaves it at its
        ld a,3                  ; job's end; lab 90 (and 83) then the strips' commands (self-copies of their size: the chain's
msd0:                           ; 8 px over the rows in view, the magnet's 32 x 28 block, onto the page shown and, on
        push af                 ; the V9938 while a build runs, the page being built; polled), lab 98 none; then the
        call msd_mag            ; next magnet wanting, 3 at most
        pop af
        dec a
        ret z
        push af
        call mv_scan
        jr z,msd_x
        pop af
        jr msd0
msd_x:
        pop af
        ret
msd_mag:
        call mv_ixb
        call mv_want            ; (D the page's columns, E the y wanted)
        ld hl,00FFh
        ld a,e
        call mv_rr
        ld a,(ix+MG_DY)
        call mv_rr              ; (L to H: the new picture's rows and the old one's in view)
        ld (iy+0),h
        ld (ix+MG_DY),e
        ld a,e
        or a
        jr z,msd1
        ld a,d
        rrca
        rrca
        rrca
msd1:
        or l
        ld (ix+MG_DC),a
        if (LAB == 90) | (LAB == 83)
        ld a,h
        cp l
        ret c                   ; (no row in view)
        sub l
        add a,a
        add a,a
        add a,a
        add a,a
        add a,12                ; (the strip: the rows' lines less the magnet's row, and the move's 12)
        jr nc,msd2
        ld a,252
msd2:
        ld b,a
        if LAB == 83
        ld l,(ix+MG_Y)          ; (lab 83: C FFh when the magnet is over the scenery, map rows 20 on: y 576 on)
        ld h,(ix+MG_Y+1)
        ld de,-576
        add hl,de
        sbc a,a
        ld c,a
        endif
        ld hl,msd_tab
        call msd_one            ; the chain's strip onto the page shown
        call msd_one            ; the magnet's block
        if LAB == 83
        push hl
        ld hl,msd_lmt
        call msd_lm             ; (over the scenery: the magnet's LMMM TIMP, its tiles' copy being the block's)
        pop hl
        endif
        ld a,(is9958)
        or a
        jr nz,msd_w
        ld a,(b_state)
        or a
        jr z,msd_w
        call msd_one            ; onto the page being built
        call msd_one
        if LAB == 83
        push hl
        ld hl,msd_lmt+15
        call msd_lm
        pop hl
        endif
msd_w:
        call vdp_busy           ; (the last one done)
        rrca
        jr c,msd_w
        endif
        ret
        if (LAB == 90) | (LAB == 83)
msd_one:                        ; HL -> a command's 15 bytes (NY 0: B lines): issued once the VDP is idle (HL past
        push bc                 ; them, B kept)
msd_o1:
        call vdp_busy
        rrca
        jr c,msd_o1
        ld de,cmd_p
        ld bc,15
        ldir
        pop bc
        push hl
        push bc
        ld a,(cmd_p+10)
        or a
        jr nz,msd_o2
        ld a,b
        ld (cmd_p+10),a
msd_o2:
        ld hl,cmd_p
        call vdp_cmd_go
        pop bc
        pop hl
        ret
msd_tab:                        ; SX SY DX DY NX NY, CLR ARG CMD (HMMM): pages 0 and 1, x 128
        dw 128,40,128,40,8,0
        db 0,0,0D0h
        dw 128,140,128,140,32,28
        db 0,0,0D0h
        dw 128,296,128,296,8,0
        db 0,0,0D0h
        dw 128,396,128,396,32,28
        db 0,0,0D0h
        if LAB == 83
msd_lm:                         ; (lab 83) C FFh: HL's command issued as msd_one's
        ld a,c
        or a
        ret z
        jp msd_one
msd_lmt:                        ; the magnet's LMMM TIMP, 32 x 16, pages 0 and 1
        dw 128,160,128,160,32,16
        db 0,0,098h
        dw 128,416,128,416,32,16
        db 0,0,098h
        endif
        endif
        endif

mv_scan:                        ; NZ when a magnet wants a job: B = the one lagging most, C = its lag (255: none
        ld a,(st_map)           ; drawn, or gone); first each one's state cut to the page and the view
        cp 4
        jr nz,mvs_no
        ld a,(ed_job)
        or a
        jr nz,mvs_no
        call mv_dfx             ; (MAG7)
        call mv_page            ; the page's map x (F7t1h: msx/liftvdp.asm lv_page's, here): DE its first, HL past
        ld (MGJ),de             ; its last
        ld (MGJ+2),hl
        ld hl,(v_eby)           ; the view's rows (msx/press16.asm pm_rows' lines less 256: the map's)
        ld de,7-256
        add hl,de
        push hl
        call mv_row16
        ld (MGJ+4),a
        pop hl
        ld de,PLAY_H-1
        add hl,de
        call mv_row16
        ld (MGJ+5),a
        ld a,0FFh               ; +6 the magnet chosen (FFh none), +7 its lag
        ld (MGJ+6),a
        xor a
        ld (MGJ+7),a
        ld ix,MGS
        ld iy,MGR
        ld b,0
mvs1:
        push bc
        call mv_want
        jr z,mvs2
        ld a,(MGJ+7)
        cp c
        jr nc,mvs2              ; (the first of equals)
        pop af
        push af
        ld (MGJ+6),a
        ld a,c
        ld (MGJ+7),a
mvs2:
        ld de,MG_LEN
        add ix,de
        inc iy
        pop bc
        inc b
        ld a,b
        cp 3
        jr c,mvs1
        ld a,(MGJ+7)
        ld c,a
        ld a,(MGJ+6)
        ld b,a
        inc a                   ; (FFh: Z, none)
        ret
mvs_no:
        xor a
        ret

mv_page:                        ; (F7t1h: msx/liftvdp.asm lv_page without FAR5's far call) DE = the page's first map x,
        ld a,(is9958)           ; HL = past its last: the V9938's page shown; the V9958's columns drawn within
        or a                    ; [cx - 1, cx + 17], v58_columns' range
        jr nz,mpg58
        ld de,(d_base)
        ld hl,256
        add hl,de
        ret
mpg58:
        call cx_of
        ld c,a
        add a,17
        ld b,a
        ld a,c
        or a
        jr z,mpg1
        dec a
mpg1:
        ld c,a                  ; C = cx - 1, B = cx + 17
        ld a,(col_lo)
        cp c
        jr c,mpg2
        ld c,a
mpg2:
        ld a,(col_hi)
        cp b
        jr nc,mpg3
        ld b,a
mpg3:
        ld a,b
        inc a
        call mpg_x16
        push hl
        ld a,c
        call mpg_x16
        ex de,hl
        pop hl
        ret
mpg_x16:                        ; HL = A x 16
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ret

mv_want:                        ; IX -> a slot, IY -> its MGR: its state cut; D = the page's columns of its three, E =
        ld l,(ix+MG_X)          ; its picture's y wanted (less 480; 0: none in view); NZ when it wants a job, C = its
        ld h,(ix+MG_X+1)        ; lag (1-255). MGJ+0-5: the page's map x and the view's rows (mv_scan's)
        ld de,-279
        add hl,de               ; (column C - 1's map x)
        ld bc,3*256
mvw1:
        push hl
        ld de,(MGJ)
        or a
        sbc hl,de               ; (left of the page: not held)
        ccf                     ; (MAG4) NC there: rr c takes 0. With jr c the carry went in set, so a magnet left of
        jr nc,mvw2              ; the page kept its columns as held and was drawn into the V9958 ring 512 px on
        pop hl
        push hl
        ld de,16
        add hl,de
        ex de,hl
        ld hl,(MGJ+2)
        or a
        sbc hl,de               ; (past its last: not held)
        ccf
mvw2:
        rr c                    ; (C: held; bits 7, 6, 5 after three: columns 2, 1, 0)
        pop hl
        ld de,16
        add hl,de
        djnz mvw1
        ld a,c
        rlca
        rlca
        rlca
        and 7
        ld d,a                  ; D = the page's columns
        ld a,(ix+MG_DC)         ; the cut: the columns drawn the page still holds, the rows drawn in view
        rlca
        rlca
        rlca
        and 7
        jr nz,mvw_c1
        or (ix+MG_DY)           ; (MAG7) its columns forgotten with a picture drawn (mv_dfx: a drum's job went over
        jr z,mvw_clr            ;   it): still drawn, none of its columns, so its whole picture is wanted (the old
        ld a,d                  ;   y's rows with the new: mv_dok)
        or a
        jr z,mvw_clr
        xor a
        jr mvw_c2
mvw_c1:
        and d
        jr z,mvw_clr
mvw_c2:
        rrca
        rrca
        rrca
        ld c,a                  ; (the columns, bits 5-7)
        ld a,(ix+MG_DC)
        and 1Fh
        ld b,a                  ; (the first row)
        ld a,(MGJ+4)
        cp b
        jr c,mvw3
        ld b,a
mvw3:
        ld a,b
        or c
        ld (ix+MG_DC),a
        ld a,(MGJ+5)
        cp (iy+0)
        jr nc,mvw4
        ld (iy+0),a
mvw4:
        ld a,(iy+0)
        cp b
        jr nc,mvw5
mvw_clr:
        xor a
        ld (ix+MG_DY),a
        ld (ix+MG_DC),a
mvw5:
        ld e,0                  ; the y wanted: alive (states 1-2) and some of it in view
        ld a,(ix+MG_ST)
        dec a
        cp 2
        jr nc,mvw6
        ld a,d
        or a
        jr z,mvw6
        ld l,(ix+MG_Y)
        ld h,(ix+MG_Y+1)
        ld bc,-480
        add hl,bc
        ld a,l
        push af
        push de
        ld de,-15
        call mv_rw              ; (its chain's first row past the view's last: not in view)
        pop de
        ld b,a
        ld a,(MGJ+5)
        cp b
        jr c,mvw5x
        pop af
        push af
        push de
        ld de,224
        call mv_rw              ; (its last row before the view's first)
        pop de
        ld c,a
        ld a,(MGJ+4)
        ld b,a
        ld a,c
        cp b
        jr c,mvw5x
        pop af
        ld e,a
        jr mvw6
mvw5x:
        pop af
mvw6:
        ld a,(ix+MG_DY)
        cp e
        jr nz,mvw_yes
        or a
        ret z                   ; (none, none drawn)
        ld a,(ix+MG_DC)         ; (the same y: columns the page holds now not drawn)
        rlca
        rlca
        rlca
        and 7
        cpl
        and d
        ret z
        ld c,1
        ret
mvw_yes:
        ld c,255
        or a
        jr z,mvw_lag            ; (none drawn)
        ld b,a
        ld a,e
        or a
        jr z,mvw_lag            ; (gone, or out of view)
        sub b
        jr nc,mvw7
        neg
mvw7:
        ld c,a
mvw_lag:
        or 1
        ret

mv_go:                          ; B = the magnet (mv_scan's): its job, unless something stands over its region
        ld a,b
        ld (MGJ+6),a
        call mv_ixb
        call mv_want            ; (D, E again; C its lag)
        ld a,c
        ld (MGJ+7),a
        call mv_dok             ; (F7t1g) only the change, or the whole picture (MGL until the job starts)
        ld (MGL),a
        ld hl,00FFh             ; H = the last row, L = the first: the new picture's rows and the old one's in view
        ld a,e
        call mv_rr
        ld a,(ix+MG_DY)
        call mv_rr
        ld a,h
        cp l
        ret c                   ; (none)
        push de
        push hl
        ld l,(ix+MG_X)          ; the lift's job box on the region (lv_obst's): column C - 1, 48 px, the rows
        ld h,(ix+MG_X+1)
        ld de,-279
        add hl,de
        ld (LVD+13),hl
        pop hl
        push hl
        ld a,l
        rlca
        rlca
        rlca
        rlca
        and 0F0h
        ld (LVD+15),a
        ld a,48
        ld (LVD+16),a
        ld a,h
        sub l
        inc a
        rlca
        rlca
        rlca
        rlca
        ld (LVD+17),a
        ld a,(DF_ANY)           ; (MAG7) the flying drum is no obstacle: the bands draw it under the magnet (mv_dst)
        push af
        ld a,(ED_PH+2)          ; (MAG8) nor the crates' explosion (bm_on): the bands draw its picture over the magnet
        push af                 ; (mv_bxp); MAG7's order left magnet 0 drawn 32-96 px off its y for 14 ticks under one
        xor a                   ; (UX1a's course, the FS-A1GT, MAG 2, once the drum ran first)
        ld (DF_ANY),a
        ld (ED_PH+2),a
        ld a,FAR5_BANK
        ld hl,lv_obst5
        call fx_far
        pop af
        ld (ED_PH+2),a
        pop af
        ld (DF_ANY),a
        ld a,(LVD+16)
        or a
        jr z,mvg_no
        ld hl,(LVD+13)          ; (MAG5) a play-field object's job over the region: it waits (msx/field.asm fo_jmeet,
        ld b,a                  ; the grenades' rule). The bands come from the map's words, so they drew a solid's new
        ld a,(LVD+17)           ; cells before its own job did (UX1a's course, 58-62: the drum shot beside magnet 0,
        ld e,a                  ; "object 1's redraw: 2 of 6 cells new")
        ld a,(LVD+15)
        call fo_jmeet
        jr nz,mvg_no
        ld a,(MGJ+7)            ; the scroll's work first (msx/bikevdp.asm bksc_h), the picture old at once when it
        cp MG_LAG               ; lags MG_LAG px (F7t3c's pm_sch: other objects' jobs keep vm_tj young)
        ld a,(vm_tj)
        ld b,a
        jr c,mvg1
        ld a,(vbl_count)
        sub VM_DUE
        ld (vm_tj),a
mvg1:
        push bc
        ld a,FAR5_BANK
        ld hl,bksc_h5
        call fx_far
        pop bc
        ld a,b
        ld (vm_tj),a
        jr nz,mvg_no
        pop hl
        pop de
        ld a,(MGJ+6)            ; the job: the magnet, the y drawn before, the rows, the page's columns
        ld (MGJ+0),a
        ld a,(ix+MG_DY)
        ld (MGJ+1),a
        ld a,l
        ld (MGJ+2),a
        ld a,h
        ld (MGJ+3),a
        ld (iy+0),a
        ld a,d
        ld (MGJ+6),a
        ld (ix+MG_DY),e         ; (its state: the picture at the y wanted once the job ends)
        ld a,e
        or a
        jr z,mvg2
        ld a,d
        rrca
        rrca
        rrca
mvg2:
        or l                    ; (the columns in bits 5-7, the first row in 0-4)
        ld (ix+MG_DC),a
        xor a
        ld (MGJ+4),a
        ld (MGJ+5),a
        ld a,MG_JOB
        ld (ed_job),a
        ld a,(MGL)              ; (F7t1g) only the change: MGJ+6 bit 7 (the rows L to H hold the old picture's rows
        or a                    ; and the new one's: the rows between the two changes are passed over, mv_rowset)
        jp z,mv_rowset
        ld hl,MGJ+6
        set 7,(hl)
        jp mv_rowset
mvg_no:
        pop hl
        pop de
        ret

mv_dok:                         ; (F7t1g) IX, IY, D, E as mv_want leaves them: A = 80h when only the change needs
        ld a,(ix+MG_DY)         ; drawing (a picture drawn, a new y in view, every column the page holds drawn, every
        or a                    ; row of the old picture in view drawn), else 0 (the whole picture)
        jr z,mvk_f
        ld b,a
        ld a,e
        or a
        jr z,mvk_f              ; (gone, or out of view)
        cp b
        jr z,mvk_f              ; (the same y: columns or rows to add)
        if MG_SLIDE
        jr mvk_f                ; (UX1a) the chain slides with the magnet: a new y redraws its whole picture
        endif
        ld a,(ix+MG_DC)
        rlca
        rlca
        rlca
        and 7
        cpl
        and d
        jr nz,mvk_f             ; (a column the page holds not drawn)
        push de
        ld hl,00FFh
        ld a,(ix+MG_DY)
        call mv_rr              ; (L to H: the old picture's rows in view)
        pop de
        ld a,(ix+MG_DC)
        and 1Fh
        ld b,a
        ld a,l
        cp b
        jr c,mvk_f              ; (a row of it before the first drawn)
        ld a,(iy+0)
        cp h
        jr c,mvk_f              ; (past the last drawn)
        ld a,80h
        ret
mvk_f:
        xor a
        ret

mv_rr:                          ; A = a y drawn (0: none): L = the lesser of L and its first row in view, H = the
        or a                    ; greater of H and its last (its chain's top to its bottom, cut to the view)
        ret z
        push de
        push hl
        push af
        ld de,-15
        call mv_rw
        ld b,a
        ld a,(MGJ+4)
        cp b
        jr nc,mvr0
        ld a,b
mvr0:
        ld c,a                  ; C = its first row in view
        pop af
        ld de,224
        call mv_rw
        ld b,a
        ld a,(MGJ+5)
        cp b
        jr c,mvr1
        ld a,b
mvr1:
        pop hl
        pop de
        cp h
        jr c,mvr2
        ld h,a
mvr2:
        ld a,c
        cp l
        ret nc
        ld l,a
        ret

mv_rw:                          ; A = a y drawn (less 480), DE = an offset: A = (A + DE) / 16, a map row (DE -15: the
        ld l,a                  ; chain's top line, y - 239 less 256; 209 the magnet's, y - 15; 224 its last, y)
        ld h,0
        add hl,de
mv_row16:                       ; A = HL / 16 (HL under 4096)
        srl h
        rr l
        srl h
        rr l
        srl h
        rr l
        srl h
        rr l
        ld a,l
        ret

mv_ix:                          ; IX -> the job's magnet's slot, IY -> its MGR
        ld a,(MGJ)
        ld b,a
mv_ixb:                         ; B = a magnet: IX -> its slot, IY -> its MGR
        ld ix,MGS
        ld iy,MGR
        ld a,b
        or a
        ret z
        ld de,MG_LEN
mvx1:
        add ix,de
        inc iy
        djnz mvx1
        ret

mv_rowset:                      ; MGJ+7 for the row MGJ+2: the band's columns, or the chain's 8 px alone, or none; MGL
        call mv_ix              ; its lines. (F7t1g) The whole picture: the row's lines less the head band's (mv_hb,
        ld a,0Fh                ; drawn apart once the rows reach it); only the change (MGJ+6 bit 7): the row's lines
        ld (MGL),a              ; in the chain's top change, else (no head band) in the magnets' change; between the
        ld a,(MGJ+6)            ; two, on to the magnets' change's first row
        rlca
        jp c,mvr_dl
        call mv_hbok
        jp nc,mvr_f
        call mv_hb              ; (cut with this row as the first: the same lines in it)
        ld a,b
        or a
        jp z,mvr_f
        ld a,(MGJ+2)
        call mv_x16
        or a
        sbc hl,de               ; HL = its first line less the row's
        ld a,b
        dec a
        ld c,a                  ; C = its lines - 1
        bit 7,h
        jr nz,mvh_lo            ; (it starts before the row)
        ld a,h
        or a
        jp nz,mvr_f
        ld a,l
        cp 16
        jp nc,mvr_f             ; (it starts past the row)
        or a
        jr z,mvh_lo
        dec a                   ; (the row's lines before it)
        ld (MGL),a
        jp mvr_f
mvh_lo:                         ; (it starts at the row's first line or before: the row's lines after its last)
        ld e,c
        ld d,0
        add hl,de
        bit 7,h
        jp nz,mvr_f             ; (it ends before the row)
        ld a,h
        or a
        jp nz,mvr_none
        ld a,l
        cp 15
        jp nc,mvr_none          ; (it covers the row)
        inc a
        rlca
        rlca
        rlca
        rlca
        or 15
        ld (MGL),a
        jp mvr_f
mvr_dl:
        call mv_mm
        push bc
        ld l,c                  ; the top's change: lines min - 239 to max - 240 (the map's: y drawn + 224 + k)
        ld h,0
        ld de,-16
        add hl,de
        ex de,hl
        ld l,b
        ld h,0
        ld bc,-15
        add hl,bc
        ld a,(MGJ+2)
        ld c,a
        call mv_seg
        jr c,mvr_dk
        call mv_hbok            ; (the magnets' change in the head band: not here)
        pop bc
        push bc
        jr c,mvr_dj
        ld l,c                  ; the magnets' change: lines min - 15 to max
        ld h,0
        ld de,224
        add hl,de
        ex de,hl
        ld l,b
        ld h,0
        ld bc,209
        add hl,bc
        ld a,(MGJ+2)
        ld c,a
        call mv_seg
        jr c,mvr_dk
mvr_dj:
        pop bc
        ld l,b
        ld h,0
        ld de,209
        add hl,de
        call mv_row16           ; (none: before the magnets' change, on to its first row, if the job reaches it)
        ld hl,MGJ+2
        cp (hl)
        jr c,mvr_none
        jr z,mvr_none
        ld (hl),a
        inc hl
        cp (hl)
        jp c,mv_rowset
        jp z,mv_rowset
mvr_none:
        ld a,0FFh
        ld (MGJ+7),a
        ret
mvr_dk:
        pop bc
        ld (MGL),a
mvr_f:
        ld a,(MGJ+2)
        ld c,a
        ld a,(ix+MG_DY)
        call mv_inm
        jr z,mvr_w
        ld a,(MGJ+1)
        call mv_inm
        jr z,mvr_w
        ld a,(MGJ+6)            ; (a chain's row: column C's 8 px, if the page holds it)
        and 2
        ld a,0FFh
        jr z,mvr_s
        ld a,85h
mvr_s:
        ld (MGJ+7),a
        ret
mvr_w:
        call mvr_cols           ; (a magnet's row: the page's columns, the first to the last)
        jr mvr_s
mvr_cols:                       ; A = the page's columns of the three as a band (bits 0-1 the first, 2-3 the last; FFh
        ld a,(MGJ+6)            ; none)
        and 7
        ld a,0FFh
        ret z
        ld a,(MGJ+6)
        ld b,0
        rrca
        jr c,mvw_k1
        inc b
        rrca
        jr c,mvw_k1
        inc b
mvw_k1:
        ld a,(MGJ+6)
        ld e,2
        bit 2,a
        jr nz,mvw_k2
        dec e
        bit 1,a
        jr nz,mvw_k2
        dec e
mvw_k2:
        ld a,e
        rlca
        rlca
        or b
        ret

; (F7t1g) The head band: the old and new magnets' lines (min - 15 to max, 32 at most: the two within 16 px; one of
; them when the other is none), cut to the view (the rows MGJ+2 to MGJ+3). When the rows reach its first row it is
; drawn apart (MGJ+6 bit 6 once; its rows in MGJ+7 bit 6, the row's offset k in MGJ+4 bits 4-5): each row's part into
; the scratch at its place in the band (mv_sb), then the band onto the pages in one copy (two across page line 255),
; so no picture shows half the old magnet and half the new one.
mv_hbok:                        ; C (carry) when the head band applies (IX the job's magnet)
        call mv_mm2
        ld a,c
        sub b
        cp 17
        ret
mv_mm2:                         ; B, C as mv_mm, one of them none: the other
        call mv_mm
        ld a,b
        or a
        ret nz
        ld b,c
        ret
mv_hb:                          ; HL = the head band's first map line, B = its lines (0: none in view)
        call mv_mm2
        ld l,c
        ld h,0
        ld de,224
        add hl,de
        push hl                 ; (its last)
        ld l,b
        ld h,0
        ld de,209
        add hl,de
        ld a,(MGJ+2)
        call mv_x16
        call mv_max
        ex (sp),hl
        ld a,(MGJ+3)
        call mv_x16
        ld a,e
        or 15
        ld e,a
        call mv_min
        pop de
        or a
        sbc hl,de
        ld b,0
        ex de,hl
        ret c
        ld a,e
        inc a
        ld b,a
        ret
mv_x16:                         ; DE = A x 16 (A a row, 0-31)
        rlca
        rlca
        rlca
        rlca
        ld e,a
        and 0Fh
        ld d,a
        ld a,e
        and 0F0h
        ld e,a
        ret
mv_max:                         ; HL = the greater of HL and DE
        or a
        sbc hl,de
        add hl,de
        ret nc
        ex de,hl
        ret
mv_min:                         ; HL = the lesser of HL and DE
        or a
        sbc hl,de
        add hl,de
        ret c
        ex de,hl
        ret
mv_hbrow:                       ; the head band's row MGJ+2 + k: MGL its lines in the band, MGJ+7 its columns + 40h
        call mv_ix
        call mv_hb
        ld a,b
        dec a
        ld e,a
        ld d,0
        ex de,hl
        add hl,de
        ex de,hl                ; (HL its first line, DE its last)
        ld a,40h
        ld (MGJ+7),a            ; (mv_row's k)
        call mv_row
        ld c,a
        call mv_seg
        jp nc,mvr_none
        ld (MGL),a
        call mvr_cols
        cp 0FFh
        jp z,mvr_none
        or 40h
        ld (MGJ+7),a
        ret
mv_row:                         ; A = the row composed: MGJ+2, + k in the head band (HL kept)
        ld a,(MGJ+7)
        cp 0FFh
        jr z,mvrw0
        and 40h
        jr z,mvrw0
        ld a,(MGJ+4)
        rrca
        rrca
        rrca
        rrca
        and 3
        push hl
        ld hl,MGJ+2
        add a,(hl)
        pop hl
        ret
mvrw0:
        ld a,(MGJ+2)
        ret
mv_sb:                          ; A = the scratch line of the row's line 0: 0, in the head band 16 R - its first line
        ld a,(MGJ+7)
        and 40h
        ret z
        push hl
        push de
        push bc
        call mv_hb
        call mv_row
        call mv_x16
        ex de,hl
        or a
        sbc hl,de
        ld a,l
        pop bc
        pop de
        pop hl
        ret
mv_hbmid:                       ; C (carry) in the head band before its last row (its copies after its last row's part)
        ld a,(MGJ+7)
        and 40h
        ret z
        call mv_hb
        ld a,b
        dec a
        ld e,a
        ld d,0
        add hl,de
        call mv_row16
        ld c,a
        call mv_row
        cp c
        ret
mv_cband:                       ; the band's copy: HL = its first map line, A = its first scratch line, B = its lines
        ld a,(MGJ+7)
        and 40h
        jr z,mcb_row
        call mv_hb
        xor a
        ret
mcb_row:
        ld a,(MGJ+2)
        call mv_x16
        call mv_e0
        ld l,a
        ld h,0
        add hl,de
        call mv_n
        ld b,a
        jp mv_e0
mv_mm:                          ; (F7t1g) B = the lesser of the y drawn before the job (MGJ+1) and its new one (MG_DY),
        ld a,(MGJ+1)            ; C = the greater (less 480)
        ld b,(ix+MG_DY)
        cp b
        ld c,a
        ret nc
        ld c,b
        ld b,a
        ret
mv_seg:                         ; (F7t1g) HL = a change's first map line, DE = its last, C = a row: C (carry) and A =
        push hl                 ; the row's lines in it (bits 4-7 the first, 0-3 the last); NC none
        call mv_row16
        pop hl
        cp c
        jr z,msg1
        jr nc,msg_no            ; (it starts past the row)
        ld b,0
        jr msg2
msg1:
        ld a,l
        and 15
        ld b,a
msg2:
        ex de,hl
        push hl
        call mv_row16
        pop hl
        cp c
        jr c,msg_no             ; (it ends before the row)
        ld a,15
        jr nz,msg3
        ld a,l
        and 15
msg3:
        ld e,a
        ld a,b
        rlca
        rlca
        rlca
        rlca
        or e
        scf
        ret
msg_no:
        or a
        ret
mv_e0:                          ; (F7t1g) A = the band's first line (MGL)
        ld a,(MGL)
        rrca
        rrca
        rrca
        rrca
        and 15
        ret
mv_n:                           ; (F7t1g) A = the band's lines (MGL; B kept)
        push bc
        call mv_e0
        ld b,a
        ld a,(MGL)
        and 15
        sub b
        inc a
        pop bc
        ret
mv_cut:                         ; (F7t1g) E = a part's first band line, D = its last: cut to the band's lines (MGL);
        call mv_e0              ; NC none; else C, E its first, B its lines (C, HL kept)
        cp e
        jr c,mcu1
        ld e,a
mcu1:
        ld a,(MGL)
        and 15
        cp d
        jr nc,mcu2
        ld d,a
mcu2:
        ld a,d
        sub e
        jr c,mcu_no
        inc a
        ld b,a
        scf
        ret
mcu_no:
        or a
        ret
mv_inm:                         ; A = a y drawn (0: none), C = a row: Z when the row meets the magnet's lines
        or a
        jr z,mvi_no
        ld b,a
        push bc
        ld de,209
        call mv_rw
        pop bc
        cp c
        jr z,mvi_yes
        jr nc,mvi_no            ; (its first row past this one)
        ld a,b
        push bc
        ld de,224
        call mv_rw
        pop bc
        cp c
        jr c,mvi_no             ; (its last before this one)
mvi_yes:
        xor a
        ret
mvi_no:
        or 1
        ret

; --- its job (FAR5's lv_step for ed_job MG_JOB, through mg_step5): a command a call; a step that issues none goes on
x_mv_step:                      ; (IX and IY kept: the feeder runs from pump, inside other objects' slot loops)
        push ix
        push iy
        ld b,40                 ; (at most so many steps without a command)
mvp1:
        push bc
        call mv_one
        ld a,(ed_job)
        or a
        jr z,mvp2p
        call vdp_busy           ; (F7t1h) one look: idle, its next step now; busy, the next one at the next pump or
        rrca                    ; feed_step (no polls)
        jr nc,mvp4              ; (none issued, or done)
mvp2p:
        pop bc
        jr mvp2
mvp4:
        pop bc
        djnz mvp1
mvp2:
        pop iy
        pop ix
        ret
mv_one:
        ld a,(MGJ+7)
        inc a
        jr z,mv_nrow            ; (a row with no band)
        call mv_ix
        ld a,(MGJ+4)
        and 0Fh                 ; (bits 4-5: the head band's row)
        jp z,mv_bg
        dec a
        jp z,mv_dst             ; (MAG7: the drum first, then mv_ch1)
        dec a
        if MG_SLIDE
        jp z,mv_ch2             ; (UX1a: the chain's second part)
        else
        jp z,mv_next2           ; (F7t1g: the chain is one part)
        endif
        dec a
        jp z,mv_mag
        dec a
        jp z,mv_cp1
        dec a
        jp z,mv_cp0
mv_nrow:                        ; 6: the next row (the head band's, then the rows'), or the job's end
        call mv_ix
        ld a,(MGJ+7)
        cp 0FFh
        jr z,mvn_rows
        and 40h
        jr z,mvn_rows
        call mv_hbmid           ; (in the head band: its next row, or its end)
        jr nc,mvn_hbe
        ld a,(MGJ+4)
        add a,10h
        and 30h
        ld (MGJ+4),a
        xor a
        ld (MGJ+5),a
        jp mv_hbrow
mvn_hbe:
        ld a,0FFh
        ld (MGJ+7),a
mvn_rows:                       ; (the head band when the rows reach its first row: once)
        ld a,(MGJ+6)
        and 40h
        jr nz,mvn_r1
        call mv_hbok
        jr nc,mvn_r1
        call mv_hb
        ld a,b
        or a
        jr z,mvn_r1
        call mv_row16
        ld hl,MGJ+2
        cp (hl)
        jr nz,mvn_r1
        ld hl,MGJ+6
        set 6,(hl)
        xor a
        ld (MGJ+4),a
        ld (MGJ+5),a
        jp mv_hbrow
mvn_r1:
        ld hl,MGJ+2
        ld a,(hl)
        inc a
        ld (hl),a
        inc hl
        cp (hl)
        jr z,mvn1
        jr nc,mv_end
mvn1:
        xor a
        ld (MGJ+4),a
        ld (MGJ+5),a
        jp mv_rowset
mv_end:
        xor a
        ld (ed_job),a
        ld a,FAR5_BANK          ; (a page build it ran inside goes on: msx/bikevdp.asm bp_out)
        ld hl,bp_out5
        jp fx_far
mv_next2:                       ; (no chain on the row) to the magnet's step
        ld a,(MGJ+4)
        and 30h
        or 3
        ld (MGJ+4),a
        xor a
        ld (MGJ+5),a
        ret
mv_next:                        ; the next step
        ld hl,MGJ+4
        inc (hl)
        xor a
        ld (MGJ+5),a
        ret

mv_bg:                          ; 0: the tiles, a column a command (MGJ+5: the next column + 1; 0 the first), each
        ld a,(MGJ+7)            ; cut to the band's x (mv_se)
        and 3
        ld c,a
        ld a,(MGJ+5)
        or a
        jr z,mvb1
        dec a
        ld c,a                  ; C = the column (0-2)
mvb1:
        ld a,(MGJ+7)
        rrca
        rrca
        and 3
        cp c
        jp c,mv_next            ; (past the last)
        ld a,c
        add a,2
        ld (MGJ+5),a
        push bc
        ld l,(ix+MG_X)          ; the map's column (x - 279) / 16 + the column, x 2
        ld h,(ix+MG_X+1)
        ld de,-279
        add hl,de
        call mv_row16
        add a,c
        add a,a
        ld c,a
        ld b,0
        call mv_row
        call map_word           ; DE = the cell's word (A = the map's row, BC = its column x 2)
        ld a,d
        and 1
        ld d,a
        call tc_get             ; A = its slot
        pop bc
        ld l,a
        and 0F0h                ; SY = 512 + 16 (slot / 16) + the band's first line
        ld b,a
        call mv_e0
        add a,b
        ld (cmd_p+2),a
        ld a,2
        ld (cmd_p+3),a
        push hl
        call mv_se              ; D, E: the band's x
        ld a,c                  ; B = the column's first x in the band (16 k), its part: the greater of it and D to
        rlca                    ; the lesser of 16 k + 16 and E
        rlca
        rlca
        rlca
        ld b,a
        cp d
        jr nc,mvb2
        ld a,d
mvb2:
        ld c,a                  ; C = the part's first x
        ld a,b
        add a,16
        cp e
        jr c,mvb3
        ld a,e
mvb3:
        sub c
        ld (cmd_p+8),a          ; NX
        ld a,c
        add a,PM_SX
        ld (cmd_p+4),a          ; DX
        pop hl
        ld a,l
        and 15                  ; SX = 16 (slot mod 16) + the part's x in the tile
        rlca
        rlca
        rlca
        rlca
        add a,c
        sub b
        ld (cmd_p),a
        call mv_n               ; (the band's lines)
        ld (cmd_p+10),a
        call mv_sb
        ld b,a
        call mv_e0
        add a,b
        add a,PM_SY&255
        ld (cmd_p+6),a
        ld a,0D0h               ; (HMMM)
        jp mv_iss
mv_se:                          ; the row's band (MGJ+7): D = its first x, E = past its last, from column C - 1's x 0:
        ld a,(MGJ+7)            ; the chain's 8 px x 20-27; else the magnet's x 8-39 cut to the page's columns
        bit 7,a
        jr z,mse1
        ld de,20*256+28
        ret
mse1:
        ld b,a
        and 3
        ld d,8
        jr z,mse2
        rlca
        rlca
        rlca
        rlca
        ld d,a
mse2:
        ld a,b
        rrca
        rrca
        and 3
        ld e,40
        cp 2
        ret z
        inc a
        rlca
        rlca
        rlca
        rlca
        ld e,a
        ret

mv_d:                           ; HL = d, the y drawn's map line less the row's first (FF00h: none drawn)
        ld a,(ix+MG_DY)
        or a
        ld hl,0FF00h
        ret z
        ld l,a
        ld h,0
        ld de,224
        add hl,de
        call mv_row
        call mv_x16
        or a
        sbc hl,de
        ret
mv_dch:                         ; C when the chain meets the row (its lines d - 239 to d - 16): E = its first line in
        call mv_d               ; the band, B = its lines, D = the cell's row there (F7t1g: the band's line, the map's
                                ; cells; cut to the band's lines, MGL)
        ld a,h
        or a
        jr nz,mvd_no
        ld a,l
        cp 16
        jr c,mvd_no
        cp 255
        jr nc,mvd_no
        ld c,a
        sub 239
        jr nc,mvd1
        xor a
mvd1:
        ld e,a
        ld a,c
        sub 16
        cp 15
        jr c,mvd2
        ld a,15
mvd2:
        ld d,a
        call mv_cut
        ret nc
        if MG_SLIDE
        ld a,e                  ; (UX1a) the arcade's cell row at the band's line E: (L - y - 1) mod 16 (C = d, kept
        sub c                   ; by mv_cut), the chain sliding with the magnet
        dec a
        and 15
        ld d,a
        scf
        else
        ld d,e
        endif
        ret
mvd_no:
        or a
        ret
mv_dst:                         ; (MAG7) 1: the flying drum between the map's tiles and the chain, as the arcade's (the
        ld a,(MGJ+5)            ; solids' list $FFAF16 is sprites_build's first, behind every object's list: the
        cp 2                    ; magnet $21's +$28 is 1-5). Where its box drawn (msx/drumvdp.asm DFD) meets the row's
        jp nc,mv_ch1            ; band: MGJ+5 0, the band's tiles there into its cache (LMMM: its cache never keeps a
        call mv_dov             ; magnet's pixels); 1, its picture over them (LMMM TIMP); 2, the chain (mv_ch1)
        jr c,mvt1
        ld a,2
        ld (MGJ+5),a
        jp mv_ch1
mvt1:
        ld a,h
        ld (cmd_p+8),a
        ld a,l
        ld (cmd_p+10),a
        ld a,(MGJ+5)
        or a
        jr nz,mvt2
        inc a
        ld (MGJ+5),a
        ld a,b
        ld (cmd_p),a
        ld a,d
        ld (cmd_p+2),a
        ld a,PM_SY/256
        ld (cmd_p+3),a
        ld a,c
        ld (cmd_p+4),a
        ld a,e
        add a,MG_DFCY&255
        ld (cmd_p+6),a
        ld a,MG_DFCY/256
        ld (cmd_p+7),a
        ld a,90h                ; (LMMM)
        jp mv_isd
mvt2:
        ld a,2
        ld (MGJ+5),a
        ld a,c
        ld (cmd_p),a
        ld a,e
        add a,MG_DFPY&255
        ld (cmd_p+2),a
        ld a,MG_DFPY/256
        ld (cmd_p+3),a
        ld a,b
        ld (cmd_p+4),a
        ld a,d
        ld (cmd_p+6),a
        ld a,98h                ; (LMMM TIMP)
        jp mv_iss
mv_dov:                         ; (MAG7) C (carry) when the drum's box drawn meets the row's band (IX the job's magnet):
        ld a,(DF_ANY)           ; B = the part's scratch x, C = its column in the drum's picture and cache, D = its
        or a                    ; scratch line (low byte), E = its row in them, H = its width, L = its lines
        jp z,mdo_no
        ld hl,(H_BLK+SDO_DF)
        ld a,h
        and l
        inc a
        jp z,mdo_no             ; (none drawn)
        ld e,(ix+MG_X)
        ld d,(ix+MG_X+1)
        ex de,hl
        ld bc,-279
        add hl,bc               ; (column C - 1's map x: the band's x 0)
        ex de,hl
        or a
        sbc hl,de
        ld bc,64
        add hl,bc               ; (HL: the box's x in the band + 64)
        ld a,h
        or a
        jp nz,mdo_no
        ld a,l
        cp 64+48
        jp nc,mdo_no
        ld c,a                  ; C = its x + 64
        ld a,(H_BLK+SDO_DF+3)
        add a,c
        ld b,a                  ; B = past its last + 64
        push bc
        call mv_se              ; (D, E: the band's x)
        pop bc
        ld a,d
        add a,64
        cp c
        jr nc,mdo1
        ld a,c
mdo1:
        ld h,a                  ; H = the part's first x + 64
        ld a,e
        add a,64
        cp b
        jr c,mdo2
        ld a,b
mdo2:
        sub h
        jp c,mdo_no
        jp z,mdo_no
        ld l,a
        ld a,h
        sub c
        ld d,a
        ld a,(H_BLK+SDO_DF+4)
        and 3Fh
        add a,d
        ld c,a                  ; C = its column in the drum's picture
        ld a,h
        add a,PM_SX-64
        ld b,a                  ; B = its scratch x
        ld h,l                  ; H = its width
        push bc
        push hl
        call mv_row             ; (the band's first page line: the map's line mod 256)
        rlca
        rlca
        rlca
        rlca
        and 0F0h
        ld b,a
        call mv_e0
        add a,b
        ld b,a
        call mv_n
        ld c,a                  ; B = the band's first page line, C = its lines
        ld a,(H_BLK+SDO_DF+2)
        ld e,a
        ld a,b
        sub e
        cp DF_H
        jr nc,mdo3
        ld e,a                  ; (the band begins in the box: E = the box's row there)
        ld d,0
        ld a,DF_H
        sub e
        cp c
        jr c,mdo4
        ld a,c
        jr mdo4
mdo3:
        ld a,e
        sub b
        cp c
        jr nc,mdo_n2            ; (the box begins past the band)
        ld d,a                  ; D = the band's line there, E = the box's row 0
        ld a,c
        sub d
        cp DF_H
        jr c,mdo3a
        ld a,DF_H
mdo3a:
        ld e,0
mdo4:
        pop hl
        ld l,a                  ; L = its lines
        pop bc
        push hl
        call mv_sb
        ld h,a
        call mv_e0
        add a,h
        add a,d
        add a,PM_SY&255
        ld d,a                  ; D = its scratch line
        pop hl
        scf
        ret
mdo_n2:
        pop hl
        pop bc
mdo_no:
        or a
        ret

mv_bov:                         ; (MAG8) mv_dov's test for the crates' explosion's picture on the pages (msx/boom.asm: ED_PH 0,
        ld a,(ED_PH)            ; bm_on 2-3, bm_df its picture, its box bm_x, bm_y, BM_W x BM_H): C (carry) when it meets
        or a                    ; the row's band; B, D, E, H, L as mv_dov's, C its column in its picture and cache
        jp nz,mbo_no
        ld a,(ED_PH+2)
        cp 2
        jp c,mbo_no
        cp 4
        jp nc,mbo_no
        ld a,(ED_PH+9)
        or a
        jp z,mbo_no
        ld hl,(ED_PH+3)
        ld e,(ix+MG_X)
        ld d,(ix+MG_X+1)
        ex de,hl
        ld bc,-279
        add hl,bc               ; (column C - 1's map x: the band's x 0)
        ex de,hl
        or a
        sbc hl,de
        ld bc,64
        add hl,bc               ; (HL: the box's x in the band + 64)
        ld a,h
        or a
        jp nz,mbo_no
        ld a,l
        cp 64+48
        jp nc,mbo_no
        ld c,a                  ; C = its x + 64
        ld a,BM_W
        add a,c
        ld b,a                  ; B = past its last + 64
        push bc
        call mv_se              ; (D, E: the band's x)
        pop bc
        ld a,d
        add a,64
        cp c
        jr nc,mbo1
        ld a,c
mbo1:
        ld h,a                  ; H = the part's first x + 64
        ld a,e
        add a,64
        cp b
        jr c,mbo2
        ld a,b
mbo2:
        sub h
        jp c,mbo_no
        jp z,mbo_no
        ld l,a
        ld a,h
        sub c
        ld c,a                  ; C = its column in its picture and cache
        ld a,h
        add a,PM_SX-64
        ld b,a                  ; B = its scratch x
        ld h,l                  ; H = its width
        push bc
        push hl
        call mv_row             ; (the band's first page line: the map's line mod 256)
        rlca
        rlca
        rlca
        rlca
        and 0F0h
        ld b,a
        call mv_e0
        add a,b
        ld b,a
        call mv_n
        ld c,a                  ; B = the band's first page line, C = its lines
        ld a,(ED_PH+5)
        ld e,a
        ld a,b
        sub e
        cp BM_H
        jr nc,mbo3
        ld e,a                  ; (the band begins in the box: E = the box's row there)
        ld d,0
        ld a,BM_H
        sub e
        cp c
        jr c,mbo4
        ld a,c
        jr mbo4
mbo3:
        ld a,e
        sub b
        cp c
        jr nc,mbo_n2            ; (the box begins past the band)
        ld d,a                  ; D = the band's line there, E = the box's row 0
        ld a,c
        sub d
        cp BM_H
        jr c,mbo3a
        ld a,BM_H
mbo3a:
        ld e,0
mbo4:
        pop hl
        ld l,a                  ; L = its lines
        pop bc
        push hl
        call mv_sb
        ld h,a
        call mv_e0
        add a,h
        add a,d
        add a,PM_SY&255
        ld d,a                  ; D = its scratch line
        pop hl
        scf
        ret
mbo_n2:
        pop hl
        pop bc
mbo_no:
        or a
        ret
mv_ch1:                         ; 1: the chain (F7t1g: one part, the cell's rows the band's lines; UX1a, MG_SLIDE: its
        call mv_dch             ; first part, the cell from its row D on, as F7t1f's)
        jp nc,mv_next2
        if MG_SLIDE
        ld a,16
        sub d
        cp b
        jr c,mvc1
        ld a,b
mvc1:
        ld c,a
        ld a,d
        ld h,e
        jr mv_chc
mv_ch2:                         ; 2: (MG_SLIDE) its second part (the cell's row 0 on), when the first reached the cell's end
        call mv_dch
        jp nc,mv_next
        ld a,16
        sub d
        cp b
        jp nc,mv_next
        ld c,a
        ld a,e
        add a,c
        ld h,a
        ld a,b
        sub c
        ld c,a
        xor a
        else
        ld c,b
        ld a,d
        ld h,e
        endif
mv_chc:                         ; A = the cell's row, H = the band's line, C = lines: the chain's 8 px LMMM TIMP
        add a,MV_PY&255
        ld (cmd_p+2),a
        ld a,MV_PY/256
        ld (cmd_p+3),a
        ld a,MV_CX+4
        ld (cmd_p),a
        ld a,PM_SX+16+4
        ld (cmd_p+4),a
        call mv_sb
        add a,h
        add a,PM_SY&255
        ld (cmd_p+6),a
        ld a,8
        ld (cmd_p+8),a
        ld a,c
        ld (cmd_p+10),a
        if MG_SLIDE
        call mv_next            ; (to the second part)
        else
        call mv_next2
        endif
        ld a,98h                ; (LMMM TIMP)
        jp mv_iss
mv_mag:                         ; 3: the magnet (its lines d - 15 to d); (MAG8) MGJ+5 1-2: the explosion over it (mv_bxp)
        ld a,(MGJ+5)
        or a
        jp nz,mv_bxp
        call mv_d
        ld a,h
        or a
        jp nz,mv_bx0
        ld a,l
        cp 31
        jp nc,mv_bx0
        ld c,a
        sub 15
        jr nc,mvm1
        xor a
mvm1:
        ld e,a
        ld a,c
        cp 15
        jr c,mvm2
        ld a,15
mvm2:
        ld d,a
        call mv_cut             ; (C kept: d)
        jp nc,mv_bx0
        ld a,b
        ld (cmd_p+10),a
        ld a,e
        sub c
        add a,15+(MV_PY&255)
        ld (cmd_p+2),a
        ld a,MV_PY/256
        ld (cmd_p+3),a
        ld a,MV_PX
        ld (cmd_p),a
        ld a,PM_SX+8
        ld (cmd_p+4),a
        call mv_sb
        add a,e
        add a,PM_SY&255
        ld (cmd_p+6),a
        ld a,32
        ld (cmd_p+8),a
        call mv_bx1             ; (MAG8: the explosion's part at the next call)
        ld a,98h
        jp mv_iss
mv_bx1:                         ; (MAG8) the magnet's command issued: the explosion's part at the next call
        ld a,1
        ld (MGJ+5),a
        ret
mv_bx0:                         ; (MAG8) no magnet's lines in the band: the explosion's part at once
        call mv_bx1
mv_bxp:                         ; (MAG8) where the crates' explosion's picture drawn meets the band (mv_bov), as the
        call mv_bov             ; arcade's (explosion_spawn's list 4, the front, over the magnet's): MGJ+5 1, the band's
        jp nc,mv_next           ; part (tiles, drum, chain, magnet) into its cache (LMMM: the cache never keeps its own
        ld a,h                  ; pixels, and its next picture and its end put back the magnet as drawn now); 2, its
        ld (cmd_p+8),a          ; picture over the band (LMMM TIMP); then the copies (steps 4, 5)
        ld a,l
        ld (cmd_p+10),a
        ld a,(MGJ+5)
        cp 2
        jr nc,mbx2
        inc a
        ld (MGJ+5),a
        ld a,b
        ld (cmd_p),a
        ld a,d
        ld (cmd_p+2),a
        ld a,PM_SY/256
        ld (cmd_p+3),a
        ld a,c
        add a,BM_CX
        ld (cmd_p+4),a
        ld a,e
        add a,BM_Y&255
        ld (cmd_p+6),a
        ld a,BM_Y/256
        ld (cmd_p+7),a
        ld a,90h                ; (LMMM)
        jp mv_isd
mbx2:
        ld a,(ED_PH+9)          ; (its picture's x: (bm_df - 1) BM_W)
        ld h,a
        xor a
mbx3:
        dec h
        jr z,mbx4
        add a,BM_W
        jr mbx3
mbx4:
        add a,c
        ld (cmd_p),a
        ld a,e
        add a,BM_Y&255
        ld (cmd_p+2),a
        ld a,BM_Y/256
        ld (cmd_p+3),a
        ld a,b
        ld (cmd_p+4),a
        ld a,d
        ld (cmd_p+6),a
        call mv_next
        ld a,98h                ; (LMMM TIMP)
        jp mv_iss
mv_iss:                         ; A = the command: cmd_p's other bytes (SY's set), then issued
        push af
        ld a,PM_SY/256
        ld (cmd_p+7),a
        pop af
mv_isd:                         ; (MAG7) the same, DY's page set (cmd_p+7: the drum's cache, page 2)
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

mv_cp1:                         ; 4: onto the V9938's page being built (none when its build is parked before the band:
        call mv_hbmid           ; its bands to come copy it; msx/bikevdp.asm bp_skip's rule; none on the V9958; F7t1g:
        jp c,mv_nrow            ; none when no build runs, b_state 0: the next build copies the page shown); in the
        ld a,(MGJ+5)            ; head band before its last row, no copy yet
        or a
        jr nz,mvq1              ; (under way)
        ld a,(is9958)
        or a
        jr nz,mvq_nx
        ld a,(bp_pk)
        or a
        jr nz,mvk0
        ld a,(b_state)
        or a
        jr z,mvq_nx
        jr mvq1
mvk0:
        call mv_cband           ; (the band's first page line and its lines)
        ld e,l
        ld a,l
        add a,b
        jr nc,mvk1
        jr nz,mvq1
mvk1:
        ld a,(bp_sv+6)          ; (the build's last band: DY's line + NY, the next band's first line)
        ld hl,bp_sv+10
        add a,(hl)
        ld b,a
        ld a,e
        cp b
        jr nc,mvq_nx
mvq1:
        ld c,1
        jr mv_cpy
mvq_nx:
        call mv_next
        jp mv_one
mv_cp0:                         ; 5: onto the page shown
        ld c,0
mv_cpy:                         ; C = the page: the band's copy, in two parts across page line 255 (MGJ+5: 0 the first
        ld a,(MGJ+5)            ; to start, 1 under way, 2 the second to start, 3 under way, 4 done); after a command
        cp 4                    ; issued, back to x_mv_step's loop, which waits for the VDP before the next (F7t3d's
        jp nc,mv_next           ; fix: one issued over the other while it ran lost the rest of the first on the V9938)
        rrca
        jr c,mvy_go
        and 1
        ld b,a
        push bc
        call mv_gc
        pop bc
        jr c,mvy_st
        ld a,(MGJ+5)            ; (none: on to the next part)
        add a,2
        ld (MGJ+5),a
        jr mv_cpy
mvy_st:
        ld hl,MGJ+5
        inc (hl)
mvy_go:
        call gn_copy
        ret nc                  ; (gn_copy's second part next)
        ld hl,MGJ+5
        inc (hl)
        ret
mv_gc:                          ; C = the page, B = the part (0, 1): gc_* for the band's copy (the scratch's x D to E onto
        push bc                 ; it: mv_se; its lines from page line 255's past at page line 0); NC: none
        call mv_cband
        pop de                  ; (D the part, E the page)
        ld c,a                  ; C = its first scratch line
        ld a,l
        ld (gc_y),a
        neg
        jr z,mgc1
        cp b
        jr c,mgc2
mgc1:
        ld a,b
mgc2:
        ld (gc_h),a             ; (its lines before page line 256)
        bit 0,d
        jr z,mgc3
        ld h,a
        ld a,b
        sub h
        ret z                   ; (no second part: NC)
        ld (gc_h),a
        ld a,c
        add a,h
        ld c,a
        xor a
        ld (gc_y),a
mgc3:
        ld a,e
        ld (gc_pg),a
        ld b,0
        ld hl,PM_SY
        add hl,bc
        ld (gc_oy),hl
        xor a
        ld (gc_dir),a
        ld (gn_part),a
        ld (vm_vp),a
        call mv_se
        ld l,(ix+MG_X)
        ld h,(ix+MG_X+1)
        ld bc,-279
        add hl,bc
        ld c,d
        ld b,0
        add hl,bc
        ld (gc_x),hl
        ld a,d
        add a,PM_SX
        ld (gc_ox),a
        ld a,e
        sub d
        ld (gc_w),a
        scf
        ret

; --- the pictures into page 3 at the map's start (msx/pvload_far.asm x_w2pv19 through fx_far: the screen off, the
; VDP idle): tools/msxmagnet.py's magnetpic.inc at MV_PX, MV_PY (the magnet's 16 rows of 16 bytes, then the chain's
; cell's 16 rows of 8)
x_mv_load:
        ld a,(st_map)
        cp 4
        if V9K                  ; (HW59) the V9990 edition draws the magnets from its own patterns: none into the V9958, whose
        ret                     ; screen (the boot's message; a test ROM's monitor) they spoiled from round 4 on. One byte for one
        else
        ret nz
        endif
        ld hl,mgp_mag
        ld de,MV_PY*128+MV_PX/2
        ld bc,16*256+16
        call mvl_rect
        ld de,MV_PY*128+MV_CX/2
        ld bc,16*256+8
mvl_rect:                       ; HL -> rows of C bytes, B rows, DE = the VRAM address less its top bit (page 3: blocks
        push bc                 ;   6-7): row by row, 128 bytes apart (msx/far16.asm pml_rect's)
        push de
        ld a,d
        rlca
        rlca
        and 3
        add a,4
        ld b,a
        ld a,d
        and 03Fh
        ld d,a
        ex de,hl
        ld a,b
        call vram_ati
        ex de,hl
        pop de
        pop bc
        push bc
        ld b,c
        ld c,VDP_DATA
        otir
        pop bc
        push hl
        ld hl,128
        add hl,de
        ex de,hl
        pop hl
        djnz mvl_rect
        ret
        include "magnetpic.inc"
        if mgp_end-mgp_mag-(16*16+16*8)
        error "msx/magvdp.asm: magnetpic.inc's size is not 16 x 16 + 16 x 8 bytes"
        endif
        if MGP_LEFT+15
        error "msx/magvdp.asm: magnetpic.inc's magnet does not start at x - 15 (tools/msxmagnet.py)"
        endif
        if (MV_PY/128-(MV_PY+15)/128) | (MV_PX+48 > PM_OX+56)
        error "msx/magvdp.asm: the magnets' pictures leave their share of page 3"
        endif

; --- (sd_meet, msx/far10.asm, through fx_far) a solid's cell (cr_strip's map x, cr_row its map row, 16 x 16) under a
; magnet's picture drawn or its job's band region: NZ, the cell waits (this job draws the map's word there)
x_mv_meet:
        ld a,(st_map)
        cp 4
        jr z,mvm_4
        xor a                   ; (F10b2) Z on the other maps: their NZ held every solid's job for ever (map 2's
        ret                     ; cr_jk 11 from 50 s in INT6's e_m2 dumps; map 5's fighters' from their first)
mvm_4:
        push ix
        push iy
        ld b,0
mvm_l:
        push bc
        call mv_ixb
        pop bc
        push bc
        call mvm_one
        pop bc
        jr nz,mvm_x
        inc b
        ld a,b
        cp 3
        jr c,mvm_l
        xor a
mvm_x:
        pop iy
        pop ix
        ret
mvm_one:                        ; IX -> a slot, B its number: NZ when the cell meets column C - 1 to C + 1 over the rows
        ld a,(ed_job)           ; drawn while its job runs; else (F7t1g: the rest of the chain is not drawn again) the
        cp MG_JOB               ; picture's own pixels there: the magnet's rows by the three columns, the chain's rows
        jr nz,mvo0              ; by its 8 px (x 4-11 of column C); the tiles elsewhere in the rows drawn are free
        ld a,(MGJ)
        cp b
        ld c,1
        jr z,mvo1
mvo0:
        ld a,(ix+MG_DC)
        and 0E0h
        jr z,mvo_no
        ld c,0
mvo1:
        ld l,(ix+MG_X)
        ld h,(ix+MG_X+1)
        ld de,-279
        add hl,de
        ex de,hl
        ld hl,(cr_strip)        ; (the cell's map x - column C - 1's: within 0-47, or the cell's within 16 left)
        or a
        sbc hl,de
        ld de,15
        add hl,de
        ld a,h
        or a
        jr nz,mvo_no
        ld a,l
        cp 48+15
        jr nc,mvo_no
        ld e,a                  ; (E: that + 15)
        ld a,(ix+MG_DC)         ; (its map row within the rows drawn)
        and 1Fh
        ld d,a
        ld a,(cr_row)
        cp d
        jr c,mvo_no
        ld d,a
        ld a,(iy+0)
        cp d
        jr c,mvo_no
        dec c
        jr z,mvo_yes            ; (its job runs)
        ld c,d
        push de
        ld a,(ix+MG_DY)
        call mv_inm             ; (the magnet's lines meet the row)
        pop de
        jr z,mvo_yes
        ld a,e                  ; (the chain's 8 px: the cell's x - column C's within -11 to 11)
        sub 20
        cp 23
        jr nc,mvo_no
        ld a,(ix+MG_DY)
        push af
        push de
        ld de,-15
        call mv_rw              ; (its chain's first row)
        pop de
        ld c,a
        pop af
        ld a,d
        cp c
        jr c,mvo_no
        ld a,(ix+MG_DY)
        push de
        ld de,208
        call mv_rw              ; (its last: y - 16)
        pop de
        cp d
        jr c,mvo_no
mvo_yes:
        or 1
        ret
mvo_no:
        xor a
        ret
