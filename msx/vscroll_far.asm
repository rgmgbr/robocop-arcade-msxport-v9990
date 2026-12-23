; msx/vscroll_far.asm (included by msx/far2.asm): the vertical maps' scroll (F4, docs/
; FULL_PORT_PLAN.md): the camera's vertical axis, the map rows kept drawn and the row jobs. Run from
; FAR2_BANK at A000h; what it calls maps only 8000h.
;
; The play field's pages are rings of 16 map rows (row r at page lines 16 (r mod 16)), R#23 the
; view's first map line & 255 (top = cam_y - 256 + st_viewy). dr0-dr1 are the rows every drawn
; column holds (the V9958's ring columns col_lo-col_hi; the V9938's shown page, and its other page
; once a build has copied it): at most 16, the view's rows and one more each side where the map has
; them. A column job draws dr0-dr1 (cj_first, cj_base); a row the view comes near is drawn by a row
; job, a tile a call while no column job runs, and the camera's y waits for its rows to be drawn.

; --- the camera's vertical axis (player_camera $18772): with nothing pending ($FFB268 = 0), the feet's
; anchor ay = (cam_y + 256 - y) & 511: below L (st_L, $188B2) the camera goes down by L - ay; above L'
; ($C0 in the air, L on the ground) up by ay - L'; the pending clamped to +-128 ($18896), 6 px a tick
; ($18868), the rest pending
x_cam_ydecide:
        if LAB == 94            ; (lab 94, never shipped: the camera's y goes to lab_cy while it is set, 6 px
        ld hl,(lab_cy)          ; a tick; tools in build/m2/f5a/a8a9)
        ld a,h
        or l
        jr z,cyd_lab
        ld de,(cam_y)
        or a
        sbc hl,de
        ld a,h
        or a
        jr z,cyd_lp
        inc a
        jr nz,cyd_lbig
        ld a,l
        cp 080h
        jr nc,cyd_lset
        ld a,080h
        jr cyd_lset
cyd_lp:
        ld a,l
        cp 080h
        jr c,cyd_lset
cyd_lbig:
        bit 7,h
        ld a,07Fh
        jr z,cyd_lset
        ld a,080h
cyd_lset:
        jp cyd_set
cyd_lab:
        endif
        ld a,(cam_yrem)
        or a
        jr nz,cyd_step
        ld hl,(cam_y)
        inc h                   ; + 256
        ld de,(ry)
        or a
        sbc hl,de
        ld a,h
        and 1
        jr z,cyd0
        ld a,0FFh
cyd0:
        ld h,a                  ; HL = ay, 9 bits signed (-256..255)
        ld a,(st_L)
        ld e,a
        ld d,0
        or a
        sbc hl,de               ; ay - L
        bit 7,h
        jr z,cyd_up
        ld a,(cam_lk)           ; (down locked: bit 1)
        and 2
        ld a,0
        jr nz,cyd_set
        ld a,h                  ; ay < L: down by L - ay (at most 127)
        inc a
        jr nz,cyd_p127
        ld a,l
        neg
        jr z,cyd_p127           ; (256)
        jp p,cyd_set
cyd_p127:
        ld a,127
        jr cyd_set
cyd_up:
        add hl,de               ; (ay, 0..255)
        ld a,(r_state)
        dec a
        ld a,0C0h               ; L': $C0 in the air (state 1), L on the ground
        jr z,cyd_u1
        ld a,(st_L)
cyd_u1:
        ld e,a
        or a
        sbc hl,de               ; ay - L'
        ld a,0
        jr c,cyd_set
        jr z,cyd_set            ; (ay <= L': none)
        ld a,(cam_lk)           ; (up locked: bit 3)
        and 8
        ld a,0
        jr nz,cyd_set
        ld a,l
        cp 128
        jr nc,cyd_m128
        neg                     ; up by ay - L'
        jr cyd_set
cyd_m128:
        ld a,080h               ; (-128)
cyd_set:
        ld (cam_yrem),a
cyd_step:
        ld a,(cam_yrem)
        or a
        jp m,cyd_neg
        cp 7
        jr c,cyd_s
        ld a,6
        jr cyd_s
cyd_neg:
        cp 0FAh                 ; (-6)
        jr nc,cyd_s
        ld a,0FAh
cyd_s:
        ld (cam_ystep),a
        ld b,a
        ld a,(cam_yrem)
        sub b
        ld (cam_yrem),a
        ret

; --- player_camera's horizontal axis on the vertical maps, both ways ($18772): the locks first
; (task_03's 128-px grid at RoboCop's place and task_06's block locks from the last move: cam_lk);
; with nothing pending ($FFB266 = 0), ax = 256 - (his x - the view's left): under $78 right by $78 - ax,
; over $88 left by ax - $88, where its lock lets it; 6 px a tick, the rest pending; then the y axis
x_camv_decide:
        push ix
        call cxd_go
        pop ix
        ret
cxd_go:
        call cl_grid
        ld hl,cam_blk
        or (hl)
        ld (cam_lk),a
cxd_lk:                         ; (nf5: map 3's entry, its locks in cam_lk: msx/v9k/v9gate5.asm j5i_cd)
        ld a,(cam_rem)
        or a
        jr nz,cxd_step
        ld hl,(cam_x)
        inc h
        inc h                   ; (cam_x + 512: the view's left world x + 256)
        ld de,(rx)
        or a
        sbc hl,de               ; ax (signed)
        ld de,078h
        or a
        sbc hl,de               ; ax - $78
        jp p,cxd_l
        ld a,(cam_lk)           ; right by $78 - ax, unless locked (bit 0)
        rrca
        ld a,0
        jr c,cxd_set
        ld a,h
        inc a
        ld a,127
        jr nz,cxd_set
        ld a,l
        neg
        jp p,cxd_set
        ld a,127
        jr cxd_set
cxd_l:
        ld de,078h-088h
        add hl,de               ; ax - $88
        ld a,h
        or a
        jp m,cxd_0              ; (under $88)
        or l
        jr z,cxd_0
        ld a,(cam_lk)           ; left by ax - $88, unless locked (bit 2)
        and 4
        jr nz,cxd_0
        ld a,h
        or a
        jr nz,cxd_m127
        ld a,l
        cp 128
        jr nc,cxd_m127
        neg
        jr cxd_set
cxd_m127:
        ld a,081h
        jr cxd_set
cxd_0:
        xor a
cxd_set:
        ld (cam_rem),a
cxd_step:
        ld a,(cam_rem)          ; 6 px a tick each way
        or a
        jp m,cxd_neg
        cp 7
        jr c,cxd_s
        ld a,6
        jr cxd_s
cxd_neg:
        cp 0FAh
        jr nc,cxd_s
        ld a,0FAh
cxd_s:
        ld (cam_step),a
        ld b,a
        ld a,(cam_rem)
        sub b
        ld (cam_rem),a
        jp x_cam_ydecide

mul_ac:                         ; HL = A x C
        ld hl,0
        ld b,8
        ld e,c
        ld d,0
mac1:
        add hl,hl
        rla
        jr nc,mac2
        add hl,de
mac2:
        djnz mac1
        ret

cl_ent:                         ; IX -> the map's cl_tab entry (camlocks.inc: the grid, its columns,
        ld a,(st_map)           ; the blocks, their columns)
        dec a
        ld c,6
        call mul_ac
        ld de,cl_tab
        add hl,de
        push hl
        pop ix
        ret

cl_grid:                        ; A = task_03's lock nibble at RoboCop's place (0 off its grid)
        call cl_ent
        ld a,(ix+0)
        or (ix+1)
        ret z
        ld hl,(ry)              ; the row, (y - 256) / 128
        dec h
        add hl,hl
        ld a,h
        cp 32
        jr nc,clg0
        ld b,a
        ld hl,(rx)              ; the column, (x - 256) / 128
        dec h
        add hl,hl
        ld a,h
        cp (ix+2)
        jr nc,clg0
        push af
        ld a,b
        ld c,(ix+2)
        call mul_ac
        pop af
        ld e,a
        ld d,0
        add hl,de
        ld e,(ix+0)
        ld d,(ix+1)
        add hl,de
        ld a,(hl)
        ret
clg0:
        xor a
        ret

cb_used:                        ; B = a block row, C = a block column: NZ when the map's front block
        push bc                 ; there is used (cl_tab's blocks; outside them: not); IX kept
        ld a,c
        cp (ix+5)
        jr nc,cbu0
        ld a,b
        push bc
        ld c,(ix+5)
        call mul_ac
        pop bc
        ld e,c
        ld d,0
        add hl,de
        ld e,(ix+3)
        ld d,(ix+4)
        add hl,de
        ld a,(hl)
        pop bc
        or a
        ret
cbu0:
        pop bc
        xor a
        ret

cx_block:                       ; HL = a new cam_x: task_06's cut. The view (256 x 256 from cam_x + 256,
        ld a,l                  ; cam_y) out of the empty front blocks at its top and bottom rows: to
        or a                    ; the left block's start when the right one is empty there (right
        ret z                   ; locked), to the right one's when the left one is (left locked)
        push hl
        call cl_ent
        ld a,(ix+3)
        or (ix+4)
        jr z,cxb_ok
        pop hl
        push hl
        ld c,h
        inc c                   ; the right block column
        call cb_rows
        jr nz,cxb_l
        ld hl,cam_blk
        set 0,(hl)
        pop hl
        ld l,0
        ret
cxb_l:
        pop hl
        push hl
        ld c,h                  ; the left one
        call cb_rows
        jr nz,cxb_ok
        ld hl,cam_blk
        set 2,(hl)
        pop hl
        ld l,0
        inc h
        ret
cxb_ok:
        pop hl
        ret
cb_rows:                        ; C = a block column: NZ when used at the view's top and bottom rows
        ld hl,(cam_y)
        dec h
        ld b,h                  ; (cam_y - 256) / 256
        call cb_used
        ret z
        ld hl,(cam_y)
        dec h
        ld de,255
        add hl,de
        ld b,h
        jp cb_used

cy_block:                       ; HL = the camera's new y (x_cam_yapply): task_06's rows ($4224-$42D2): a step
        push hl                 ; up whose view's new top row, or down whose new bottom row, meets an empty front
        call cl_ent             ; block in the view's columns stops at the 16-px line (-(cam_y & 15) up, -cam_y & 15
        ld a,(ix+3)             ; down: the block's edge) and locks that way for the next decision (cam_blk bit 3
        or (ix+4)               ; up, bit 1 down; the arcade's $FF8FA9). HL = the new y, cut. b6x: without it, the
        jr z,cyb_ok             ; camera rose into map 2's empty top row by the van's crates (RoboCop on one, 32 px
        ld a,(cam_ystep)        ; up), and cx_block's cut then threw the view, and RoboCop with it (r_clamp), 254 px
        rla                     ; to the left: the user's "he vanishes and comes back" (test101)
        pop hl
        push hl
        dec h                   ; (y - 256)
        jr c,cyb_r              ; (up: the top row)
        ld de,255
        add hl,de               ; (down: the bottom row)
cyb_r:
        ld b,h                  ; the row
        ld a,(cam_x+1)
        ld c,a                  ; the view's left column
        call cb_used
        jr z,cyb_cut
        ld a,(cam_x)
        or a
        jr z,cyb_ok             ; (one column)
        inc c                   ; its right one
        call cb_used
        jr z,cyb_cut
cyb_ok:
        pop hl
        ret
cyb_cut:
        pop hl
        ld hl,cam_blk
        ld a,(cam_ystep)
        rla
        ld a,(cam_y)
        jr nc,cyb_dn
        set 3,(hl)              ; up: to the line cam_y & ~15
        and 0Fh
        neg
        jr cyb_st
cyb_dn:
        set 1,(hl)              ; down: to the next 16-px line
        neg
        and 0Fh
cyb_st:
        ld (cam_ystep),a
        ld e,a
        add a,a
        sbc a,a
        ld d,a
        ld hl,(cam_y)
        add hl,de
        ret

; --- the camera's apply on the vertical maps: x (cam_x += cam_step, signed, within [0, st_cam_max],
; task_06's cut; the V9938's pages both ways), then y
x_camv_apply:
        push ix
        call cxa
        call x_cam_yapply
        pop ix
        ret
cxa:
        xor a
        ld (cam_blk),a
        ld a,(cam_step)
        or a
        ld hl,(cam_x)
        jr z,cxa3               ; (no step: the cut still sets its locks)
        ld e,a
        ld d,0
        bit 7,a
        jr z,cxa1
        dec d
cxa1:
        add hl,de
        bit 7,h
        jr z,cxa2
        ld hl,0
cxa2:
        ld de,(st_cam_max)
        or a
        sbc hl,de
        add hl,de
        jr c,cxa3
        ex de,hl
cxa3:
        call cx_block
        ld a,(is9958)
        or a
        jr z,cxa38
        ld (cam_x),hl
        ret
cxa38:                          ; V9938: the shown page covers [d_base - 8, d_base + 7]; past it the
        ld de,(d_base)          ; page built on that side if ready (a flip), else its edge
        push hl
        or a
        sbc hl,de
        ld a,l
        add a,8
        cp 16
        pop hl
        jr nc,cxa_fl
        ld (cam_x),hl
        ret
cxa_fl:
        ld b,a                  ; (bit 7: the left side)
        ld a,(b_state)
        cp 3
        jr nz,cxa_w
        push hl
        ld hl,(b_base)
        ld de,(d_base)
        or a
        sbc hl,de
        ld a,h
        xor b
        rla                     ; (C: the build is on the other side)
        pop hl
        jr c,cxa_w
        ld (cam_x),hl
        ld a,1
        ld (flip_wait),a
        ld a,(d_page)
        xor 1
        ld (d_page),a
        ld hl,(b_base)
        ld (d_base),hl
        ld a,(cam_step)
        jp b_next
cxa_w:
        ld hl,(d_base)
        ld de,7
        bit 7,b
        jr z,cxw1
        ld de,-8
cxw1:
        add hl,de
        ld (cam_x),hl
        ret

b_next:                         ; A = a step (its sign): the V9938's next build on that side of d_base,
        ld hl,(d_base)          ; none past the map (b_state 0)
        ld de,16
        ld c,1
        or a
        jp p,bnx1
        ld de,-16
        ld c,0FFh
bnx1:
        add hl,de
        bit 7,h
        jr nz,bnx_none
        push hl
        ld de,(st_cam_max)
        scf
        sbc hl,de
        pop hl
        jr nc,bnx_none
        ld (b_base),hl
        ld a,c
        ld (b_dir),a
        ld a,1
        ld (b_state),a
        ret
bnx_none:
        xor a
        ld (b_state),a
        ret

; --- the V9938's tick hold on the vertical maps (cam_ready38's): NZ while the page this tick's x step
; needs is not built; an idle or ready build on the other side of the step turned to its side first
x_camv_ready:
        push ix
        call cvr_go
        pop ix
        ret
cvr_go:
        ld a,(cam_step)
        or a
        ret z
        ld b,a
        ld a,(b_state)
        cp 2
        jr z,cvr1               ; (one in progress: kept)
        or a
        jr z,cvr0               ; (none: one on the step's side, if the map has it)
        push bc
        ld hl,(b_base)
        ld de,(d_base)
        or a
        sbc hl,de
        ld a,h
        xor b
        rla
        pop bc
        jr nc,cvr1
cvr0:
        push bc
        ld a,b
        call b_next
        pop bc
cvr1:
        ld a,b
        ld e,a
        ld d,0
        bit 7,a
        jr z,cvr2
        dec d
cvr2:
        ld hl,(cam_x)
        add hl,de
        bit 7,h
        jr z,cvr3
        ld hl,0
cvr3:
        ld de,(st_cam_max)
        or a
        sbc hl,de
        add hl,de
        jr c,cvr4
        ex de,hl
cvr4:
        ld de,(d_base)
        or a
        sbc hl,de
        ld a,l
        add a,8
        cp 16
        jr nc,cvr5
        xor a
        ret
cvr5:
        ld a,(b_state)          ; (built: Z; none to come: Z, the camera waits at the edge; else NZ)
        cp 3
        ret z
        or a
        ret

; --- cam_y += cam_ystep within [256, st_cymax], held (the step pending again) while the view's rows
; there are not all drawn (dr0-dr1)
x_cam_yapply:
        ld a,(cam_ystep)
        or a
        ret z
        ld e,a
        ld d,0
        bit 7,a
        jr z,cya1
        dec d
cya1:
        ld hl,(cam_y)
        add hl,de
        ld de,256
        or a
        sbc hl,de
        add hl,de
        jr nc,cya2
        ex de,hl                ; (256 at least)
cya2:
        ld de,(st_cymax)
        or a
        sbc hl,de
        add hl,de
        jr c,cya3
        ex de,hl                ; (st_cymax at most)
cya3:
        call cy_block           ; (b6x) task_06's rows: no view in an empty front block
        push hl
        if V9K                  ; (m2e) the V9990 edition: every row of the map is in its name tables (msx/v9k/v9ovf.asm
        jp cya4s                ; cam_regs2), so the V9938's rows (dr0-dr1, the row jobs) hold no camera; as K3e split
        else                    ; tk_more (m2c: cya_held held it on 11 ticks of the first drop, RoboCop 28 px low)
        call cy_rows            ; B = the view's first row there, C = its last
        endif
        ld a,(dr0)
        dec a
        cp b
        jr nc,cya_held          ; (dr0 > first)
        ld a,(dr1)
        cp c
        jr c,cya_held           ; (dr1 < last)
        ld a,(rj_on)            ; (F7b) nor while a row job draws over a row the view would show: the row its ring row
        or a                    ; held (rj_row - 16 below dr1, + 16 above dr0) stays in dr0-dr1 until the job's end.
        jr z,cya4s              ; Map 4's lift ridden down, then up: map row 31's black cells over row 15 at the view's
        ld a,(rj_row)           ; top while the camera turned back up
        ld e,a
        ld a,(dr1)
        cp e
        ld a,e
        jr c,cya5
        add a,32
cya5:
        sub 16                  ; A = the row leaving the ring: held when the view's first <= it <= its last
        cp b
        jr c,cya4s
        ld e,a
        ld a,c
        cp e
        jr nc,cya_held
cya4s:
        ld a,(st_map)           ; (FIX42) map 3: nor while the slabs' job begun after a row's end under a slab runs
        cp 3                    ; (SB_HLD 1), nor while that row's slab cells lack their picture in the rows the view
        jr nz,cya4              ; would show (SB_HLD 2: cy_slab)
        ld a,(SB_HLD)
        rrca
        jr c,cya_held
        or a
        jr z,cya4
        call cy_slab
        jr nz,cya_held
cya4:
        pop hl
        ld (cam_y),hl
        jp v_lims
cya_held:
        pop hl
        ld a,(cam_ystep)
        ld hl,cam_yrem
        add a,(hl)
        ld (hl),a
        ret

; --- (FIX42) map 3's slabs and the rows coming in. A row job's end puts its row in dr0-dr1 (vr_done) and the next
; row job may start at once; the slabs' job never starts while rj_on (msx/far17.asm sb_job, FIX34), so the camera
; showed the new row without the slab over it (e_c3: the Expert's ticks 2184-2187, 274 px). sb_rdone (vr_done): a
; drawn slab or clamp with cells in the row just drawn that its picture lacks sets SB_HLD 2; the next slabs' job sets
; 1 at its start and 0 at its end (msx/far17.asm); x_cam_yapply holds while 1, and while 2 when such cells lie in
; the rows the view would show
sb_rdone:
        ld a,(st_map)
        cp 3
        ret nz
        ld a,(rj_row)
        ld b,a
        ld c,a
        call cy_slab
        ret z
        ld a,2
        ld (SB_HLD),a
        ret
cy_slab:                        ; B-C: map rows: NZ when a drawn entry of msx/far17.asm's SB_D (LF_RAM + 5, 5 entries) has
        push bc                 ; cells in them the page holds but its picture lacks (sb_stale, dr0-dr1 set to B-C for
        push ix                 ; the calls; BC, IX kept, DE, HL spent)
        ld hl,(dr0)
        push hl
        ld a,b
        ld (dr0),a
        ld a,c
        ld (dr1),a
        ld ix,LF_RAM+5
        ld c,0
cys1:
        push bc
        ld a,FAR17_BANK
        ld hl,sb_st17
        call fx_far
        pop bc
        jr nz,cys2
        ld de,5
        add ix,de
        inc c
        ld a,c
        cp 5
        jr c,cys1
        xor a
cys2:
        pop hl
        ld (dr0),hl
        pop ix
        pop bc
        ret

; --- the sprites' limits at the camera: v_eby = cam_y + st_viewy - 7 (the world y of the play field's
; line -15, + 264: a bullet's top line's), v_shy (his shots' lowest y: v_eby, WORLD_Y0 + 8 in maps 1
; and 5), hide_y (a hidden row's y: R#23 + 216, display line 217, never 216; HIDE_Y in maps 1 and 5)
v_lims:
        ld hl,(cam_y)
        ld a,(st_viewy)
        ld e,a
        ld d,0
        add hl,de
        ld de,-7
        add hl,de
        ld (v_eby),hl
        ld a,(st_flags)
        rrca
        jr c,vl1
        ld hl,WORLD_Y0+8
        ld (v_shy),hl
        ld a,HIDE_Y
        ld (hide_y),a
        ret
vl1:
        ld (v_shy),hl
        ld hl,(cam_y)
        ld a,(st_viewy)
        add a,l
        add a,216
        cp 216
        jr nz,vl2
        inc a
vl2:
        ld (hide_y),a
        ret

cy_rows:                        ; HL = a camera y: B = the view's first map row, C = its last
        ld de,-256
        add hl,de
        ld a,(st_viewy)
        ld e,a
        ld d,0
        add hl,de               ; top
        push hl
        call vin_row
        ld b,a
        pop hl
        ld de,PLAY_H-1
        add hl,de
        call vin_row
        ld c,a
        ret

; --- the row job (feed_step, the vertical maps, no column job running): NZ while it has work (a tile
; issued, or one to issue with the VDP busy), Z with none
x_vrows:
        ld a,(rj_on)
        or a
        jr nz,vr_go
        call vr_want
        ret z
vr_go:
        ld a,(is9958)
        or a
        jr nz,vr_t
        ld a,(rj_pass)          ; V9938: the pages flipped under it: the row again from the start
        or a
        jr nz,vr_t
        ld a,(d_page)
        ld hl,rj_page
        cp (hl)
        jr z,vr_t
        xor a
        ld (rj_on),a
        or 1
        ret
vr_t:
        call vdp_busy
        rrca
        jp c,vr_nz              ; (the VDP busy: later)
        ld a,(rj_col)           ; the tile at rj_row, rj_col
        ld (cj_col),a
        ld b,a
        ld a,(is9958)
        or a
        jr z,vr_38
        ld a,b
        call v58_target         ; (the ring's column)
        jr vr_iss
vr_38:
        ld a,(rj_base)          ; (the page's column: x 16 (col - its first))
        ld c,a
        ld a,b
        sub c
        add a,a
        add a,a
        add a,a
        add a,a
        ld (cj_x),a
        ld a,(rj_page)
        ld (cj_page),a
vr_iss:
        ld a,(rj_row)
        ld (cj_mrow),a
        call issue_tile_m
        ld hl,rj_col
        inc (hl)
        ld a,(rj_end)
        cp (hl)
        jr nz,vr_nz             ; (more columns)
        ld a,(is9958)           ; V9938: the other page too once a build has copied the shown one
        or a
        jr nz,vr_done
        ld a,(rj_pass)
        or a
        jr nz,vr_done
        ld a,(b_state)
        cp 2
        jr c,vr_done
        inc a                   ; (pass 1)
        ld (rj_pass),a
        ld a,(d_page)
        xor 1
        ld (rj_page),a
        ld hl,(b_base)
        call vr_cols
        jr vr_nz
vr_done:
        ld a,(rj_row)           ; the row drawn: dr0-dr1 take it (16 rows at most: the ring's)
        ld b,a
        ld a,(dr1)
        cp b
        jr nc,vr_up
        ld a,b                  ; (a row below)
        ld (dr1),a
        sub 15
        jr c,vr_set
        ld c,a
        ld a,(dr0)
        cp c
        jr nc,vr_set
        ld a,c
        ld (dr0),a
        jr vr_set
vr_up:
        ld a,b                  ; (a row above)
        ld (dr0),a
        add a,15
        ld c,a
        ld a,(dr1)
        cp c
        jr c,vr_set
        ld a,c
        ld (dr1),a
vr_set:
        call dr_jobs
        call fo_rdone           ; (the field objects on the rows' change: F5a's a9)
        call sb_rdone           ; (FIX42) map 3: a slab over the row
        xor a
        ld (rj_on),a
vr_nz:
        or 1
        ret


vr_want:                        ; the next row the view wants (its rows and one each side, in the
        ld a,(vm_rq)            ; map) that dr0-dr1 lacks: NZ with the row job set up, Z with none. A mover's
        or a                    ; due job that met the last row job waits no more: none for 6 VBLs after its
        jr z,vrw0               ; request (vm_rq, msx/bikevdp.asm bk_scroll: F5's b4)
        dec a
        ld b,a
        ld a,(vbl_count)
        sub b
        cp 6
        jr nc,vrw0
        xor a
        ret
vrw0:
        ld hl,(cam_y)
        call cy_rows
        ld a,b
        or a
        jr z,vrw1
        dec b                   ; (one more above)
vrw1:
        ld a,(st_rows)
        dec a
        cp c
        jr z,vrw2
        if M6_ON
        ld a,c                  ; (M6c2d) round 8's fight: at lift 2's bottom (the view's last row 23) no margin row
        cp 23                   ; below, so the robots' rows (map rows 8-14) stay in the ring and their frozen
        jr nz,vrw1m             ; pictures whole on the ride (M6c2c: row 8 left at the bottom and came back as tiles,
        ld a,(st_map)           ; the rest of the pictures stale)
        cp 6
        jr nz,vrw1m
        ld a,(ED_PH)
        cp 2
        jr z,vrw2
vrw1m:
        endif
        inc c                   ; (one more below)
vrw2:
        ld a,(dr1)
        cp c
        jr nc,vrw_up
        inc a                   ; the row under dr1
        jr vrw_go
vrw_up:
        ld a,(dr0)
        or a
        jr z,vrw_none            ; (row 0 drawn: none above)
        dec a
        cp b
        jr c,vrw_none            ; (the row above dr0 not wanted)
        jr vrw_go
vrw_none:
        xor a
        ret
vrw_go:
        ld (rj_row),a
        call fo_depart          ; (the field objects on the ring row it takes erased first: F5a's a9;
        ret z                   ; Z: the row job waits for them, none set up yet)
        ld a,(rj_row)
        call vm_trim            ; (the movers' box drawn leaves the ring row it takes: F5a's a8)
        ld a,(rj_row)
        call lv_trim            ; (F7b: the lift's picture drawn too)
        xor a
        ld (rj_pass),a
        ld a,(is9958)
        or a
        jr z,vrw_38
        call cx_of              ; V9958: the ring's columns, cut to [cx - 1, cx + 17]: all of them get it
        ld b,a
        or a
        jr z,vrw3
        dec b
vrw3:
        ld a,(col_lo)
        cp b
        jr nc,vrw4
        ld a,b
        ld (col_lo),a
vrw4:
        ld a,b
        add a,18
        ld b,a
        ld a,(col_hi)
        cp b
        jr c,vrw5
        ld a,b
        ld (col_hi),a
vrw5:
        ld a,(col_lo)
        ld (rj_col),a
        ld a,(col_hi)
        inc a
        ld (rj_end),a
        jr vrw_on
vrw_38:
        ld a,(d_page)           ; V9938: the shown page's 16 columns
        ld (rj_page),a
        ld hl,(d_base)
        call vr_cols
vrw_on:
        ld a,1
        ld (rj_on),a
        or a
        ret

vr_cols:                        ; HL = a page's base (map x): its columns as the job's, the map's only
        call vin_row            ; (/ 16)
        ld (rj_base),a
        ld (rj_col),a
        add a,16
        ld b,a
        ld a,(st_cols)
        cp b
        jr nc,vrc1
        ld b,a
vrc1:
        ld a,b
        ld (rj_end),a
        ret

; --- vm_trim (F5a's a8, docs/F5_DESIGN.md 6.4 item 3): A = the row a row job is about to draw; the map row
; its ring row holds now (r - 16 or r + 16, at an end of dr0-dr1, out of the view) leaves the mover's box
; drawn: its lines there go out of the box (at its top, its cache's origin moves on: vm_org) with no VDP
; work, as the row job writes over them; a box wholly there is no longer drawn. No mover's job runs here
; (feed_step reaches the row jobs with ed_job 0) and none starts until the row is drawn (bk_scroll).
vm_trim:
        and 15
        add a,a
        add a,a
        add a,a
        add a,a
        ld c,a                  ; C = the ring row's first page line
        ld a,(bk_dx+1)
        inc a
        ret z                   ; (none drawn)
        ld a,(bk_dy)
        sub c
        cp 16
        jr nc,vtr_b
        neg                     ; its top in the row: 16 - (dy - C) lines out at the top
        add a,16
        ld b,a
        ld a,(bk_dh)
        sub b
        jr c,vtr_gone
        jr z,vtr_gone
        ld (bk_dh),a
        ld a,(bk_dy)
        add a,b
        ld (bk_dy),a
        ld a,(vm_org)
        add a,b
        ld (vm_org),a
        ld a,(vm_dvt)
        add a,b
        ld (vm_dvt),a
        ret
vtr_b:
        ld a,(bk_dh)            ; its last line in the row: (last - C) + 1 lines out at the bottom
        ld b,a
        ld a,(bk_dy)
        add a,b
        dec a
        sub c
        cp 16
        ret nc
        inc a
        ld c,a
        ld a,b
        sub c
        jr c,vtr_gone
        jr z,vtr_gone
        ld (bk_dh),a
        ret
vtr_gone:
        ld a,0FFh
        ld (bk_dx),a
        ld (bk_dx+1),a
        xor a
        ld (BK_ANY),a
        ld (vm_org),a
        ld (vm_dvt),a
        ret

; --- lv_trim (F7b): A = the row a row job is about to draw: the lift's picture drawn (msx/liftvdp.asm, LVD) leaves
; that ring row's lines as vm_trim's box does, its cache's origin (LVD+11) moving with its top; none left: none drawn.
; No job runs then (feed_step feeds edf before the rows). (M6a2) With map 6 in the ROM (M6_ON, tools/mkrom.py) done in
; FAR21 (msx/cagevdp.asm x_cg_trim, C = the row) on every map: it trims the cage's second block (CG2) too, and FAR2
; has no room for both. (M6a5) Without map 6 (the product: FAR21 is `--far -`, an empty bank) F7b's own code, main's
; byte for byte.
lv_trim:
        if M6_ON
        ld c,a
        if FAROUT21             ; (oc0) FAR21 left out: its routine in this bank (msx/far2.asm's end), called the same way
        ld a,FAR2_BANK          ; (cycle for cycle: through a jump like that of FAR21's table)
        ld hl,cgt_jp
        else
        ld a,FAR21_BANK
        ld hl,cg_trim
        endif
        jp fx_far
        else
        and 15
        add a,a
        add a,a
        add a,a
        add a,a
        ld c,a                  ; C = the ring row's first page line
        ld a,(LVD+3)
        or a
        ret z                   ; (none drawn; 0 in maps without lifts)
        ld a,(LVD+2)
        sub c
        cp 16
        jr nc,ltr_b
        neg                     ; its top in the row: 16 - (line - C) lines out at the top
        add a,16
        ld b,a
        ld a,(LVD+4)
        sub b
        jr c,ltr_gone
        jr z,ltr_gone
        ld (LVD+4),a
        ld a,(LVD+2)
        add a,b
        ld (LVD+2),a
        ld a,(LVD+11)
        add a,b
        ld (LVD+11),a
        ret
ltr_b:
        ld a,(LVD+4)            ; its last line in the row: (last - C) + 1 lines out at the bottom
        ld b,a
        ld a,(LVD+2)
        add a,b
        dec a
        sub c
        cp 16
        ret nc
        inc a
        ld c,a
        ld a,b
        sub c
        jr c,ltr_gone
        jr z,ltr_gone
        ld (LVD+4),a
        ret
ltr_gone:
        xor a
        ld (LVD+3),a
        ld (LV_ANY),a
        ret
        endif

; --- the field objects by rows (F5a's a9, docs/F5_DESIGN.md 6.4 items 3-4). fo_depart (vrw_go: A = the row a
; row job is about to draw): the map row its ring row holds now (r - 16 below dr1, r + 16 above dr0, when
; drawn) leaves the pages; each field object with strips captured meeting it is to be erased first, while
; that row is still drawn (fo_ers, its picture-0 job in msx/fojob.asm), and no object meeting it is drawn
; meanwhile (fo_dep: that row + 1). Z: the row job waits (none set up); NZ: none to erase, it goes on.
; fo_rdone (vr_done, the row drawn): each object meeting it, with a picture wanted or drawn, is dirty
; (its job may capture it now: the counterpart of fo_col_done).
fo_depart:
        ld c,a
        ld a,(dr1)
        cp c
        jr nc,fdp_up
        ld a,c                  ; (a row below: r - 16, when drawn)
        sub 16
        jr c,fdp_none
        ld hl,dr0
        cp (hl)
        jr c,fdp_none
        jr fdp_go
fdp_up:
        ld a,c                  ; (a row above: r + 16, when drawn)
        add a,16
        jr c,fdp_none
        ld b,a
        ld a,(dr1)
        cp b
        jr c,fdp_none
        ld a,b
fdp_go:
        inc a
        ld (fo_dep),a
        ld c,0
        ld e,0                  ; E = the objects to erase
fdp1:
        push de
        ld e,c
        ld d,0
        ld hl,fo_cap
        add hl,de
        ld a,(hl)
        or a
        jr z,fdp2
        ld hl,fo_pic            ; (a picture drawn: nothing of it on the pages else)
        add hl,de
        ld a,(hl)
        and 7
        jr z,fdp2
        call fo_rowsk           ; B = its first row, D = its last
        ld a,(fo_dep)
        dec a
        cp b
        jr c,fdp2
        ld e,a
        ld a,d
        cp e
        jr c,fdp2
        pop de
        ld a,c
        call fo_bit
        or e
        ld e,a
        push de
fdp2:
        pop de
        inc c
        ld a,c
        cp FO_N
        jr c,fdp1
        ld a,e
        or a
        jr z,fdp_none
        ld hl,fo_ers
        or (hl)
        ld (hl),a
        ld a,e
        ld hl,fo_dirty
        or (hl)
        ld (hl),a
        xor a
        ret
fdp_none:
        xor a
        ld (fo_dep),a
        or 1
        ret
fo_rdone:
        ld c,0
fdn1:
        call fo_rowsk           ; B = its first row, D = its last
        ld a,(rj_row)
        cp b
        jr c,fdn3
        ld a,d
        ld hl,rj_row
        cp (hl)
        jr c,fdn3
        ld e,c
        ld d,0
        ld hl,fo_wpic
        add hl,de
        ld a,(hl)
        ld hl,fo_pic
        add hl,de
        or (hl)
        jr z,fdn3
        ld a,c
        call fo_dirt
fdn3:
        inc c
        ld a,c
        cp FO_N
        jr c,fdn1
        ret
fo_dirt:                        ; A = a field object: dirty
        call fo_bit
        ld hl,fo_dirty
        or (hl)
        ld (hl),a
        ret
fo_rowsk:                       ; C = a field object: B = its rectangle's first map row, D = its last (from its
        ld hl,fo_blk+en_y-en_on ; field slot's y, as fo_arrive: y - FO_DY - 256; A, E, HL spent)
        ld de,SL_LEN
        ld a,c
        or a
fsk1:
        jr z,fsk2
        add hl,de
        dec a
        jr fsk1
fsk2:
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld hl,-FO_DY-256
        add hl,de
        ld a,l
        and 15
        add a,FO_H-1
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld b,h
        rrca
        rrca
        rrca
        rrca
        and 15
        add a,b
        ld d,a
        ret

dr_jobs:                        ; the column jobs draw dr0-dr1
        ld a,(dr0)
        ld c,a
        ld a,(dr1)
        sub c
        inc a
        ld b,a
        ld a,CJ_END
        sub b
        ld (cj_first),a
        ld b,a
        ld a,c
        sub b
        ld (cj_base),a
        ret
