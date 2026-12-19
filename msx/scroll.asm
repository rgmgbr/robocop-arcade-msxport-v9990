; msx/scroll.asm (included by msx/game.asm): the play field: the column jobs, the V9958's ring, the
; V9938's pages, the camera.

; --- the column job: the tiles of map column cj_col to (cj_x, cj_page): cj_row counts from cj_first
; to CJ_END (idle there), the map's row cj_row + cj_base (msx/gameinit_far.asm v_init: maps 1 and 5
; rows 2-14, the vertical maps the view's)
col_start:                      ; A = map column; cj_x, cj_page set
        ld (cj_col),a
        ld a,(cj_first)
        ld (cj_row),a
        ret

feed_one:                       ; tiles of the column job, the first if the VDP is idle: one on the V9958;
        call vdp_busy           ; on the V9938 up to 4, each next one waited for (16 x 16 HMMMs of about
        rrca                    ; 0.8 ms: the page being built ready sooner, test90's walk and stop on the
        ret c                   ; MSX2)
        ld a,(is9958)
        or a
        ld b,1
        jr nz,fo_t
        ld b,4
fo_t:   push bc
        call issue_tile
        pop bc
        ld hl,cj_row
        inc (hl)
        ld a,(hl)
        cp CJ_END
        jr nc,fo_end
        dec b
        ret z
fo_w:   push bc
        call vdp_busy
        pop bc
        rrca
        jr c,fo_w
        jr fo_t
fo_end:
        ld a,(cj_col)           ; the column done: the play-field objects on it to be drawn
        jp fo_col_done

col_now:                        ; A = map column: draw it and wait (start-up only)
        call col_start
cn1:
        call feed_one
        ld a,(cj_row)
        cp CJ_END
        jr c,cn1
        jp vdp_wait

map_word:                       ; (maps 2-7) A = a row, BC = a column x 2: DE = its cell's word, from
        ld (mw_row),a           ; the ROM (map_load's row table at MAPRAM: a row's bank in the map's
        push hl                 ; blob in bits 13-15, its offset in 0-12), or a solid's tile (F5's b4b,
        ld l,a                  ; msx/ramx.asm sd_hook); BC, HL and sh_8 kept
        ld h,MAPRAM/512         ; (PACE1: MAPRAM + 2A, MAPRAM a multiple of 512: asserted at it0)
        add hl,hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        ex de,hl
        add hl,bc               ; (a row never crosses a bank's end)
        ld a,(sh_8)
        push af
        ld a,h
        rlca
        rlca
        rlca
        and 7
        ld e,a
        ld a,(st_mbank)
        add a,e
        call map8
        ld a,h
        and 01Fh
        or 080h
        ld h,a
        ld e,(hl)
        inc hl
        ld d,(hl)
        pop af
        call map8
        pop hl
mw_sd:  ld a,(cr_jk+1)          ; (jy10: on map 4 a ret here, its rules ask for the ground alone: msx/v9k/v9gate4.asm j4_hook)
        or a
        ret z
        jp sd_hook

issue_tile:
        ld a,(cj_row)
        ld hl,cj_base
        add a,(hl)
        ld (cj_mrow),a          ; the map's row
issue_tile_m:                   ; (the row jobs: cj_mrow set, msx/vscroll_far.asm)
        ld a,(st_one)
        or a
        jr nz,it0
        ld a,(cj_col)           ; (maps 2-7: from the ROM)
        add a,a
        ld c,a
        ld b,0
        ld a,(cj_mrow)
        call map_word
        jr it_w
it0:
        if MAPRAM&511
        error "msx/scroll.asm: MAPRAM not a multiple of 512 (map_word, it0)"
        endif
        ld a,(cj_col)
        ld l,a
        ld h,MAPRAM/512
        add hl,hl
        ld a,(cj_mrow)
        or a
        jr z,it2
        ld b,a
        ld de,(st_cols2)
it1:
        add hl,de
        djnz it1
it2:
        ld e,(hl)
        inc hl
        ld d,(hl)
it_w:
        ld a,d                  ; DE = the tile (bits 9-15: the ground's, the other maps', tools/mkrom.py
        and 1                   ; --map)
        ld d,a
        call tc_get             ; A = its slot in the tile cache (tiles.asm)
        ld e,a
        and 15
        rlca
        rlca
        rlca
        rlca
        ld (cmd_t),a            ; SX = 16 (slot mod 16)
        ld a,e
        and 0F0h
        ld (cmd_t+2),a          ; SY = 512 + 16 (slot / 16)
        ld a,2
        ld (cmd_t+3),a
        ld a,(cj_x)
        ld (cmd_t+4),a          ; DX
        ld c,16
        ld a,(st_flags)         ; (maps 1 and 5: the last row's lines above the strip only)
        rrca
        jr c,it3
        ld a,(cj_row)
        cp CJ_END-1
        jr nz,it3
        ld c,CJ_LASTNY
it3:
        ld a,(cj_mrow)
        rlca
        rlca
        rlca
        rlca
        and 0F0h
        ld (cmd_t+6),a          ; DY = (16 row) & 255, on page cj_page
        ld a,c
        ld (cmd_t+10),a         ; NY
        ld a,(cj_page)
        ld (cmd_t+7),a
        ld hl,cmd_t
        jp vdp_cmd_go

feed_step:                      ; the VDP's next bit of play-field work, never waiting on it: a column
        ld a,(pv_due)           ; (cf2d: the projectiles drawn by the VDP, their picture's job before all:
        and 010h                ; msx/pvdp.asm x_pv_run, its commands one after another; cf2e: a repair of
        call nz,pv_fix_i        ; another object's command over their boxes first, once the VDP is idle)
        ld a,(pv_due)
        rrca
        jr nc,fs_nd
        ld a,(vf_win)           ; (b6v: not while the van's flip waits for its VBL)
        or a
        call z,pv_run_w
fs_nd:
        ld a,(cj_row)           ; being drawn first (the screen's edge never waits for the column it
        cp CJ_END               ; shows next), then a play-field object's job (its next command,
        jr nc,fs0               ; field.asm), then the scroll's next work
        ld a,(is9958)
        or a
        jp nz,feed_one
        ld a,(b_state)
        cp 2
        jr nz,fs0
        ld a,(bp_in)            ; (the V9938's build under way: a mover's job let in between two of its
        or a                    ; bands runs first, then the build goes on: F5's b3b, docs/F5_DESIGN.md
        jp z,feed_one           ; 6.5)
        jp edf
fs0:
        ld a,(cr_jk)            ; a stack of crates' cells to redraw (a broken crate goes at once), not
        or a                    ; under the crates' explosion (msx/boom.asm: its end restores what it
        jr z,fs1                ; captured; then the cells)
        ld a,(BM_ON)            ; (or a grenade's, msx/gren.asm, or the mover's)
        ld hl,GN_ANY
        or (hl)
        jr z,fs0a
        ld a,(st_map)           ; (b4g) maps 2-7: under a grenade's or the mover's picture only the cells it
        cp 2                    ; covers wait (msx/solids.asm sd_meet), one try a VBL (sd_wv: the VBL of the
        jr c,fs1                ; last cell held); (FIX23) under the explosion's too, sd_meet's test of its box from
fs0a:                           ; its request to its end (map 5's turret waited 13 ticks for a boom 40 px off it);
                                ; map 1 waits for the explosion's end as before
        ld a,(st_map)
        cp 2
        jr c,fs0b
        ld a,(vbl_count)
        ld hl,sd_wv
        cp (hl)
        jr z,fs1
fs0b:
        call vdp_busy
        rrca
        ret c
        ld a,FAR18_BANK          ; (x_cr_feed calls fo_where, msx/fojob.asm in FAR5)
        call mapa
        call cr_feed
        ret nz
fs1:
        ld a,(fo_busy)          ; a play-field object's job (its next command), or a new one
        or a
        jr nz,fs1j
        ld a,(fo_dirty)
        or a
        jr z,fs_scroll
        ld a,(is9958)           ; V9958: a column the ring lacks starts before a new job (the camera
        or a                    ; never waits for the ring: a killed gunman's hop, a job on every
        jr z,fs1j               ; tick, kept the edge's column from starting, test25's first build)
        call v58_need
        jr nz,fs_scroll
fs1j:
        call vdp_busy
        rrca
        ret c
        ld a,FAR18_BANK          ; (the objects' job: msx/fojob.asm, in FAR5)
        call mapa
        call fo_feed18
        ret nz
        ld a,(fo_busy)          ; (none issued: the jobs done; the scroll's next work may start)
        or a
        ret nz
fs_scroll:
        call edf                ; ED-209's picture (its job, a command at a time: msx/ed209.asm)
        ret nz
        ld a,(is9958)
        or a
        jr z,fs38
        ld a,(cj_row)
        cp CJ_END
        jp c,feed_one
        ld a,(st_flags)         ; (the vertical maps: a row job first, msx/vscroll_far.asm)
        rrca
        jp nc,v58_columns
        call vrows_w
        ret nz
        jp v58_columns
fs38:
        ld a,(st_flags)
        rrca
        jr nc,fs38a
        call vrows_w
        ret nz
fs38a:
        ld a,(b_state)
        cp 1
        jr z,fs38_copy
        cp 2
        ret nz
        ld a,(cj_row)
        cp CJ_END
        jp c,feed_one
        ld a,3                  ; (FIX23) the column done, then item D's pictures that meet it drawn there (msx/pvdp.asm
        ld (b_state),a          ; x_pv_col: they were kept out of it while it was built), before the flip may show it
        ld a,FAR4_BANK
        ld hl,pv_col4
        jp fx_far
fs38_copy:                      ; the flip that freed the other page must be on screen first
        ld a,(flip_wait)
        or a
        ret nz
        call vdp_busy
        rrca
        ret c
        jp v38_copy

pv_fix_i:                       ; (cf2e) x_pv_fix once the VDP is idle (its bands done)
        call vdp_busy
        rrca
        ret c
pv_fix_w:                       ; (cf2e) msx/pvdp.asm x_pv_fix in FAR4, the caller's banks kept (BC, DE, HL
        push bc                 ; kept: vdp_cmd_go's HL; cf2g: IX and IY too, every VDP object's job calls
        push de                 ; vdp_cmd_go, maps 2-7's solids and movers with IX and IY in use: the repair's
        push hl                 ; frame in IX made the replays of map 2 crash)
        push ix
        push iy
        ld hl,(sh_8)
        push hl
        ld a,FAR4_BANK
        call mapa
        call pv_fix4
        pop hl
        ld a,l
        call map8
        ld a,h
        call mapa
        pop iy
        pop ix
        pop hl
        pop de
        pop bc
        ret

pv_run_w:                       ; (cf2d) msx/pvdp.asm x_pv_run in FAR4, the caller's banks kept
        push ix                 ; (sh_8, sh_a; cf2g: IX and IY too)
        push iy
        ld hl,(sh_8)
        push hl
        ld a,FAR4_BANK
        call mapa
        call pv_run4
        pop hl
        ld a,l
        call map8
        ld a,h
        call mapa
        pop iy
        pop ix
        ret

vrows_w:                        ; (far calls into msx/vscroll_far.asm)
        ld a,FAR2_BANK
        call mapa
        jp v_rows
camv_app_w:
        ld a,FAR2_BANK
        call mapa
cva_j:  jp camv_app             ; (jy10: on map 4 both in the rules' page: msx/v9k/v9rul4.inc)
camv_dec_w:
        ld a,FAR2_BANK
        call mapa
cvd_j:  jp camv_dec
camv_rdy_w:
        if M6_ON                ; (M6c3) round 8's fight on the V9938: a page built held from the flip while a robot's
        ld a,(st_bbank)         ;   picture meets its new column (msx/boss6.asm x_b6_rv)
        cp FAR20_BANK
        jr nz,cvw0
        ld a,(ED_PH)
        cp 2
        jr nz,cvw0
        ld a,FAR20_BANK
        ld hl,b6_rv
        call fx_far
cvw0:
        endif
        ld a,FAR2_BANK
        call mapa
        jp camv_rdy

cx_of:                          ; A = cam_x / 16 (bits 4-11; PACE1: HL and the flags not kept)
        ld hl,(cam_x)
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,h
        ret

; --- V9958: the ring
; (v58_start: msx/gameinit_far.asm, in the far bank FAR2 since F1, docs/FULL_PORT_PLAN.md)

v58_target:                     ; A = map column: cj_x, cj_page of its ring slot
        push af
        and 15
        rlca
        rlca
        rlca
        rlca
        ld (cj_x),a
        pop af
        rrca
        rrca
        rrca
        rrca
        and 1
        ld (cj_page),a
        ret

v58_regs:                       ; B = R#26 = (ring + 7) / 8, C = R#27 = 8 R#26 - ring (ring = cam_x mod 512)
        ld hl,(cam_x)
        ld a,h
        and 1
        ld h,a
        ld de,7
        add hl,de
        srl h
        rr l
        srl h
        rr l
        srl h
        rr l                    ; L = coarse (0-64)
        ld a,l
        and 63
        ld b,a
        ld a,l
        add a,a
        add a,a
        add a,a
        ld c,a
        ld a,(cam_x)
        ld d,a
        ld a,c
        sub d
        and 7
        ld c,a
        ret

v58_need:                       ; NZ when the ring lacks a column of [cx - 1, cx + 17] (v58_columns' range)
        call cx_of
        ld l,a
        add a,17
        ld h,a                  ; (the map's last column, else cx + 17)
        ld a,(st_cols)
        dec a
        cp h
        jr c,vnd1
        ld a,h
vnd1:
        ld b,a
        ld a,(col_hi)
        cp b
        jr c,vnd_yes
        ld a,l
        or a
        jr z,vnd2
        dec a
vnd2:
        ld b,a
        ld a,(col_lo)
        cp b
        jr z,vnd_no
        jr c,vnd_no
vnd_yes:
        or 1
        ret
vnd_no:
        xor a
        ret

v58_columns:                    ; keep [cx - 1, cx + 17] drawn, one new column at a time
        ld a,(cj_row)
        cp CJ_END
        ret c                   ; a column is still being drawn
        call cx_of
        ld l,a                  ; L = cx
        add a,17
        ld h,a                  ; (the map's last column, else cx + 17)
        ld a,(st_cols)
        dec a
        cp h
        jr c,v58c1
        ld a,h
v58c1:
        ld b,a                  ; B = the highest column wanted
        ld a,(col_hi)
        cp b
        jr nc,v58c_left
        inc a
        ld (col_hi),a
        push af
        call v58_target
        pop af
        call col_start
        ld a,(col_hi)
        sub 31
        ret c
        ld b,a
        ld a,(col_lo)
        cp b
        ret nc
        ld a,b
        ld (col_lo),a
        ret
v58c_left:
        ld a,l
        or a
        jr z,v58c2
        dec a                   ; cx - 1
v58c2:
        ld b,a                  ; B = the lowest column wanted
        ld a,(col_lo)
        cp b
        ret z
        ret c
        dec a
        ld (col_lo),a
        push af
        call v58_target
        pop af
        call col_start
        ld a,(col_lo)
        add a,31
        ld b,a
        ld a,(col_hi)
        cp b
        ret c
        ld a,b
        ld (col_hi),a
        ret

; --- V9938: two pages, R#18 and the page builds
; (v38_start: msx/gameinit_far.asm, in the far bank FAR2 since F1, docs/FULL_PORT_PLAN.md)

v38_regs:                       ; B = R#2 (the shown page), C = R#18 (shift d_base - cam_x)
        ld a,(d_page)
        rrca
        rrca
        rrca                    ; page bit to bit 5
        or 01Fh
        ld b,a
        ld hl,(d_base)
        ld de,(cam_x)
        or a
        sbc hl,de               ; s = d_base - cam_x (-7..+8)
        ld a,l
        add a,7
        xor 7
        and 15
        ld c,a
        ret

v38_copy:                       ; HMMM: the shown page shifted by 16 px into the other one
        ld hl,cmd_page
        ld de,cmd_p
        ld bc,15
        ldir
        ld a,(st_flags)         ; (the vertical maps: the whole page, its 16 rows)
        rrca
        jr nc,vc1
        xor a
        ld (cmd_p+2),a
        ld (cmd_p+6),a
        ld (cmd_p+10),a
        inc a
        ld (cmd_p+11),a         ; (NY 256)
vc1:
        ld a,(d_page)
        ld (cmd_p+3),a          ; SY = 256 shown page
        xor 1
        ld (cmd_p+7),a          ; DY = 256 other page
        ld (cj_page),a
        ld a,(b_dir)
        dec a
        jr nz,vw_left
        ld a,16                 ; right: page x 16-255 -> 0-239, the new column at 240
        ld (cmd_p),a
        ld a,240
        ld (cj_x),a
        ld hl,(b_base)
        ld de,240
        add hl,de
        jr vw_go
vw_left:
        ld a,16                 ; left: page x 0-239 -> 16-255, the new column at 0
        ld (cmd_p+4),a
        xor a
        ld (cj_x),a
        ld hl,(b_base)
vw_go:
        ld a,l                  ; map column = HL / 16
        srl h
        rra
        srl h
        rra
        srl h
        rra
        srl h
        rra
        push af
        ld hl,cmd_p
        call vdp_cmd_go
        pop af
        call col_start
        ld a,2
        ld (b_state),a
        ret
cmd_page:                       ; HMMM 240 x PLAY_H, the play field's lines (SX, the pages, DX filled in):
        db 0,0,VIEW_Y,0, 0,0,VIEW_Y,0, 240,0, PLAY_H,0, 0, 0, 0D0h  ; never the strip under them

; --- the camera (player_camera, $18772): it keeps RoboCop's anchor within 136 px of the left edge,
; moving at most 6 px a tick; in stage 1 it never moves back.
camera_decide:
        ld a,(st_flags)         ; (the vertical maps: both axes with the arcade's locks, far)
        rrca
        jp c,camv_dec_w
        if CR2W == 3
        ld a,FAR24_BANK         ; (CR2, a lab build) the scroll waits while CR2N or more of map 1's street records wait
        ld hl,g_scwf            ; (msx/v9k/v9gate.asm v9g_scw); RoboCop walks on to the view's edge (r_clamp)
        call fx_far
        jr nc,cd_go
        xor a
        ld (cam_rem),a
        ld (cam_step),a
        ret
cd_go:
        endif
        ld a,(cam_rem)
        or a
        jr nz,cd_step
        ld hl,(rx)
        ld de,WORLD_X0+136
        or a
        sbc hl,de
        ld de,(cam_x)
        or a
        sbc hl,de               ; HL = (anchor) - 136
        jr c,cd_step
        jp m,cd_step
        ld a,h
        or a
        ld a,0FFh
        jr nz,cd_set
        ld a,l
cd_set:
        ld (cam_rem),a
cd_step:
        ld a,(cam_rem)
        cp 7
        jr c,cd_all
        ld a,6
cd_all:
        ld (cam_step),a
        ld b,a
        ld a,(cam_rem)
        sub b
        ld (cam_rem),a
        ret

camera_apply:                   ; cam_x += cam_step, within [0, st_cam_max]
        ld a,(st_flags)         ; (the vertical maps: both axes, msx/vscroll_far.asm)
        rrca
        jp c,camv_app_w
        ld a,(cam_step)
        or a
        ret z
        ld e,a
        ld d,0
        ld hl,(cam_x)
        add hl,de
        ld de,(st_cam_max)
        push hl
        scf
        sbc hl,de
        pop hl
        jr c,ca1
        ex de,hl
ca1:
        ld a,(is9958)
        or a
        jr z,ca38
        ld (cam_x),hl
        ret
ca38:                           ; the shown page reaches [d_base - 8, d_base + 7]
        ld de,(d_base)
        push hl
        or a
        sbc hl,de
        ld a,l
        add a,8
        cp 16
        pop hl
        jr nc,ca38_flip
        ld (cam_x),hl
        ret
ca38_flip:
        ld a,(b_state)
        cp 3
        jr nz,ca38_wait
        ld (cam_x),hl
        ld a,1
        ld (flip_wait),a
        ld a,(d_page)
        xor 1
        ld (d_page),a
        ld hl,(b_base)
        ld (d_base),hl
        ld de,16                ; the next build, in the same direction (right in stage 1)
        add hl,de
        ld (b_base),hl
        ld a,1
        ld (b_state),a
        ld hl,(b_base)          ; no build beyond the stage
        ld de,(st_cam_max)
        scf
        sbc hl,de
        ret c
        xor a
        ld (b_state),a
        ret
ca38_wait:                      ; not built yet: the camera waits at the page's edge
        ld hl,(d_base)
        ld de,7
        add hl,de
        ld (cam_x),hl
        ret

sdh_ff:                         ; (F10b; msx/ramx.asm sd_hook's: the overlay has no room; F10b2: its work in FAR23, 10
        ex de,hl                ; bytes here) A = 40h + a fixed fighter, HL -> its cell's words: DE = its tile, NZ
        ld c,a                  ; (msx/far23.asm x_ff_hook through fx_far: BC spent, sd_hook's fighter path restores
        if M6_ON                ; (M6b3b) the fighters' stream and tables: msx/far28.asm
        ld hl,ff_hook28
        ld a,FAR28_BANK
        else
        ld hl,ff_hook23         ; it)
        ld a,FAR23_BANK
        endif
        jp fx_far
