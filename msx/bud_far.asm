; msx/bud_far.asm (included by msx/far18.asm, run from FAR18 at A000h since ROOM1, FAR4's until then: msx/budget.asm bud_core and msx/
; robosprites.asm robo_sprites map it): the sprite budget's line work and the projectiles' rows since cf2,
; characters first (docs/CHARACTERS_FIRST.md, the user's decisions of 2026-11-15).
;
; The attribute table, front to back: the explosions' slots (list 4, on top as the arcade draws them), his
; shots and the enemies' bullets that have room on all their 16 lines (tier 1: in front of the characters,
; as the arcade draws them), RoboCop, the enemies (the slot up high, then the street's), the shots and
; bullets whose lines have room for their pixels only (tier 2: behind the characters; the VDP leaves out
; only their empty lines), the ITEM marker. A projectile with no room for its pixels is not a sprite this
; tick (tier 3: shot_hid's bit, the bullet's +13 bit 1). No pair of an enemy is cut for a projectile or the
; marker any more: only where the characters themselves pass 8 on a line (both enemy slots beside him: the
; caps keep him and one enemy within 8) and for the table's 32 (his rows, the enemies', the projectiles
; kept and the marker's: the enemies' pairs go, least gain first, then the projectiles last kept).
;
; The lines are counted from the characters' rows as robo_sprites put them in sat_buf (his, then the
; enemies': a row parked off the plane counts on no line), in the window of the lines of every shot and
; bullet on the plane, and of both enemy slots' rows when they share lines (wl_g).

x_bud:                          ; (bud_core) the characters' rows in sat_buf: n_robo his, n_en the enemies'
        call fl_give            ; (THUG3) his muzzle flash gives way first (NZ: his composition without it)
        jp nz,xb_fl
        if RBV
        call bb_place           ; (BM3) the bombs' balls on the sprite plane
        endif
        xor a
        ld (shot_hid),a
        ld (sh_t2),a
        ld (n_t2),a
        ld (n_pj),a
        ld h,a
        ld l,a
        ld (cut_mask),hl        ; (his pairs are never cut)
        ld (en_cut),hl
        call bw_find            ; the window (b_w0, b_wn: 0 none), NZ: the enemies share lines
        push af
        ld a,(b_wn)             ; its counts cleared, 8 at a time (bcnt is a page of its own)
        or a
        jr z,xb_t
        add a,7
        rrca
        rrca
        rrca
        and 31
        ld b,a
        ld hl,bcnt
        xor a
xb0:
        ld (hl),a
        inc l
        ld (hl),a
        inc l
        ld (hl),a
        inc l
        ld (hl),a
        inc l
        ld (hl),a
        inc l
        ld (hl),a
        inc l
        ld (hl),a
        inc l
        ld (hl),a
        inc l
        djnz xb0
        if TAGSPR
        ld a,4+VIEW_Y           ; the tag's sprites (tag_sat)
        ld c,SPR0
        call add_iv
        endif
        call br_rows            ; the characters' rows on their lines
        pop af
        jr z,xb_c
        cp 2                    ; (THUG5) A 2: his punch's lines alone (pu_win), no enemy gives way at the edge
        jr z,xb_pu
        call bud_edge           ; (F7t2c, both enemies on his lines) over 8: an enemy at the view's edge gives way,
        call bud_chars          ; before any pair is cut; then the characters' own 8 (F7t2c: after bud_chars' cut
        ld a,(n_t2)             ; the count said 8 where the table still had 9: HB-F1XDJ k1S, tick 356). (F12e1) A
        or a                    ; line still at 9 with no enemy's pair left on it (n_t2 set by bud_chars; the two
        call nz,pb_give         ; enemies beside him, every pair of theirs cut: HB-F1XDJ d1184, mapa 9): his pair
        jr xb_c                 ; there shows its one-layer version, THUG5b's narrow (b), so no character's pixel goes
xb_pu:                          ; (THUG5, the user's (a)) beside his punch's 5, a band of the enemy's at 9 shows its
        call bud_chars          ; pair that gains least as its one-layer version, and only while the punch shows:
        call pb_give            ; (THUG5b: a line still at 9, his pair there shows one layer, the narrow (b))
        ld hl,(en_cut)          ; cut_hold (msx/budget.asm) does not hold that cut (cut_hn FFh, cut_ht 0: its ch_less
        ld a,h                  ; drops to this tick's count, so the tick after the punch shows both layers again)
        or l
        jr z,xb_c
        xor a
        ld (cut_ht),a
        dec a
        ld (cut_hn),a
xb_c:
        call bud_tiers          ; each shot's and bullet's place
        jr bud32
xb_t:
        pop af
bud32:                          ; the table's 32: his rows, the enemies' shown (their parked rows take none),
        ld ix,r_nb              ; the marker's; over, an enemy's pair goes (any band, least gain first; a
        call rows_sum           ; shown slot's: one row less each), then x_pjr leaves out the last projectiles
        ld (b_rrows),a          ; past the 32 (tier 3). cf4b: no pair is cut for a projectile (p32, cf3b);
        ld a,(n_robo)           ; with them over the 32, a second table switched at a line may hold all
        ld hl,n_en              ; (maps 1 and 5 on the Z80: sw_can, the line planned after x_en_room)
        add a,(hl)
        ld hl,mk_n
        add a,(hl)
        ld c,a
        ld hl,n_pj
        add a,(hl)
        cp 32-SPR0+1
        ret c
        call sw_can
        ret nz
        ld a,c                  ; (no split: the projectiles counted, as before cf4b; p32 only where a
        ld hl,n_pj              ; split runs: cf4c)
        add a,(hl)
b32_cut:
        sub 32-SPR0
        ret c
        ret z
        ld (wl_lo),a            ; (the rows over)
        ld de,0                 ; the pairs of a slot with no row shown are not cut (cut, they free none)
        ld a,(db_blk+DR_NROWS)
        or a
        jr nz,b32a
        ld a,(e_m0)
        call mask_w
        ex de,hl
b32a:
        ld a,(db_blk+DB_LEN+DR_NROWS)
        or a
        jr nz,b32b
        ld a,(e_m)
        call mask_w
        push hl
        ld a,(e_m0)
        call mask_w
        ld a,l
        cpl
        ld l,a
        ld a,h
        cpl
        ld h,a
        pop bc
        ld a,l
        and c
        or e
        ld e,a
        ld a,h
        and b
        or d
        ld d,a
b32b:
        ld (wl_g),de
b32c:
        ld de,(en_cut)
        ld hl,(wl_g)
        ld a,e
        or l
        ld e,a
        ld a,d
        or h
        ld d,a
        ld c,0FFh
        ld hl,e_tl
        ld a,(e_m)
        ld b,a
        call pick_pair
        cp 0FFh
        ret z
        ld c,a
        call bit_of
        ld de,(en_cut)
        ld a,e
        or l
        ld e,a
        ld a,d
        or h
        ld d,a
        ld (en_cut),de
        ld hl,e_tl
        ld b,0
        add hl,bc
        add hl,bc
        ld a,(hl)
        ld ix,e_nb
        call band_dec
        ld hl,wl_lo
        dec (hl)
        jr nz,b32c
        ret

sw_can:                         ; (cf4b, bud32) NZ: a second table may hold the picture (maps 1 and 5 on the
        ld a,(st_flags)         ; Z80: SW_SV 1, its line planned after x_en_room)
        rrca
        jr c,swc0
        ld a,(cpu_r8)
        or a
        jr nz,swc0
        inc a
        ld (SW_SV),a
        ret
swc0:
        xor a
        ret

x_cut32:                        ; (cf4b: robo_sprites' sw_plan_go, no line holds the split) the 32's cuts
        ld a,(n_robo)
        ld hl,n_en
        add a,(hl)
        ld hl,mk_n
        add a,(hl)
        jp b32_cut

mask_w:                         ; A = m (0-16): HL = its m low bits
        ld hl,0
        or a
        ret z
        ld b,a
mw1:
        scf
        adc hl,hl
        djnz mw1
        ret

xb_fl:                          ; (THUG3) the flash gives way: his composition without it, then his rows, the
        pop hl                  ; enemies' and the budget made again from robo_sprites' rsm0, as msx/far10.asm
        pop hl                  ; x_flg10's xfg_re does (budget's and robo_sprites' returns dropped: x_bud is
        xor a                   ; reached only from robo_sprites' call budget, through bud_core's jp; r_flh 0:
        ld (r_flh),a            ; fl_give passes at once the second time)
        call robo_frames_comp
        jp rsm0

; (THUG3, 2026-11-24) The thugs $09, $0F and $29 at 100 % take up to 4 sprites a line (tools/m27.py FREE_FULL), and
; RoboCop's compositions take 4 a line but where his muzzle flash adds a 5th (tools/msxsprites.py: the flash's own
; boxes). Where such a line meets 4 of the enemies' rows, the flash gives way, never a character's layer: NZ when
; he shows the flash (r_flh) and a band of his with 5 rows or more (his rows of one band share one y and follow one
; another in sat_buf: robo_rows) has a line that the enemies' rows (sat_buf after his; a parked row on no line)
; bring to 9 or more. Z otherwise. bcnt's first 16 bytes are its scratch (x_bud clears its window's lines first).
fl_give:
        ld a,(r_flh)
        or a
        ret z
        ld a,(n_en)
        or a
        ret z
        ld a,(n_robo)
        or a
        ret z
        ld b,a
        ld ix,sat_buf
flg1:                           ; a run of his rows on one y: C rows
        ld a,(ix+0)
        ld c,0
flg2:
        inc c
        inc ix
        inc ix
        inc ix
        inc ix
        dec b
        jr z,flg3
        cp (ix+0)
        jr z,flg2
flg3:
        call cp_hide            ; (hidden: on no line)
        jr z,flg4
        ld e,a
        ld a,c
        cp 5
        ld a,e
        jr c,flg4
        call fl_line
        ret nz
flg4:
        ld a,b
        or a
        jr nz,flg1
        ret
fl_line:                        ; A = a run's y, C = its rows: NZ when the enemies' rows bring one of its 16 lines
        push bc                 ; to 9 or more with his (B kept)
        ld c,a
        ld de,bcnt              ; D[0-15]: each of the band's lines, the enemies' rows starting (+1) or
        xor a                   ; ending (-1) there
        ld b,16
fll0:
        ld (de),a
        inc e
        djnz fll0
        ld a,(n_robo)
        add a,a
        add a,a
        ld l,a
        ld h,sat_buf/256        ; (a page) the enemies' rows
        ld a,(n_en)
        ld b,a
fll1:
        ld a,(hl)
        call cp_hide
        jr z,fll3
        sub c                   ; its y less the band's: lines d to d + 15 of the band's 0-15
        cp 16
        jr c,fll2
        add a,15                ; d -15 to -1 (carry): lines 0 to d + 15
        jr nc,fll3
        inc a
        ld e,a
        ld a,(de)
        dec a
        ld (de),a
        xor a
fll2:
        ld e,a
        ld a,(de)
        inc a
        ld (de),a
fll3:
        inc l
        inc l
        inc l
        inc l
        djnz fll1
        ld e,0
        ld b,16
        ld hl,0                 ; L the running count, H the most
fll4:
        ld a,(de)
        add a,l
        ld l,a
        cp h
        jr c,fll5
        ld h,a
fll5:
        inc e
        djnz fll4
        pop bc
        ld a,h
        add a,c
        sub 9                   ; NZ (A 1) from 9 on, Z (A 0) under it
        sbc a,a
        inc a
        ret

bw_find:                        ; b_w0, b_wn: the lines of every shot and bullet on the plane, and of both
        ld hl,0FFh              ; enemy slots' rows when they share lines (then NZ); b_wn 0: none. Lines
        ld (wl_lo),hl           ; relative to hide_y + 24 (R#23 - 16: a row on the plane has its first
        ld a,(db_blk+DR_NROWS)  ; line in 1-215 of them)
        or a
        jp z,bwf_no
        ld a,(db_blk+DB_LEN+DR_NROWS)
        or a
        jp z,bwf_no
        ld a,(n_robo)
        add a,a
        add a,a
        ld l,a
        ld h,sat_buf/256        ; the slot up high's rows
        push hl
        ld a,(db_blk+DB_LEN+DR_NROWS)
        call wr_rows
        ld hl,(wl_lo)
        ld (wl_g),hl            ; (its lines: L first, H end; H 0: none)
        ld hl,0FFh
        ld (wl_lo),hl
        pop hl
        ld a,(db_blk+DB_LEN+DR_NROWS)
        add a,a
        add a,a
        add a,l
        ld l,a                  ; the street slot's
        ld a,(db_blk+DR_NROWS)
        call wr_rows
        ld hl,(wl_lo)           ; L, H: the street slot's lines
        ld de,(wl_g)            ; E, D: the slot up high's
        ld a,h
        or a
        jr z,bwf_no
        ld a,d
        or a
        jr z,bwf_no
        ld a,e
        cp h
        jr nc,bwf_no
        ld a,l
        cp d
        jr nc,bwf_no
        ld a,e                  ; they share lines: the window holds both
        cp l
        jr nc,bwf1
        ld l,a
bwf1:
        ld a,d
        cp h
        jr c,bwf2
        ld h,a
bwf2:
        ld (wl_lo),hl
        ld a,1
        jr bwf3
bwf_no:
        ld hl,0FFh
        ld (wl_lo),hl
        call pu_win             ; (THUG5) A 2: his 5 a line (the punch) beside an enemy's rows (their lines in the window)
bwf3:
        ld (wl_g),a
        ld hl,sh_tab            ; his shots' rows
        ld a,NSHOTS
        call wr_rows
        ld ix,eb_tab            ; the bullets on the plane
        ld b,EB_NV
bwf4:
        bit 0,(ix+13)
        jr z,bwf5
        ld a,(ix+14)
        call wr_add
bwf5:
        ld de,EB_LEN
        add ix,de
        djnz bwf4
        if RBV
        call bb_win             ; (BM3) the balls' lines
        endif
        if TAGSPR
        ld a,3+VIEW_Y
        call wr_add
        endif
        ld hl,(wl_lo)
        ld a,h
        or a
        jr z,bwf6
        sub l
        ld (b_wn),a
        ld a,(hide_y)
        add a,24
        add a,l
        ld (b_w0),a
        ld a,(wl_g)
        or a
        ret
bwf6:
        xor a
        ld (b_wn),a
        ret

; (THUG5, 2026-11-25, the user's (a)) RoboCop's punch torsos $15 and $17 (msx/robosprites.asm fr_torso: phases 0 and 2)
; take 5 sprites on one band with no flash; the thugs at 100 % take up to 4 a line. Where the two meet on a line, the
; enemy's band there shows its pair that gains least as its one-layer version (bud_chars, which otherwise runs only when
; both enemy slots share lines). pu_win: with no flash shown (r_flh 0: fl_give has made its choice) and a run of 5 rows
; or more of his on one y (his compositions with 5 a line and no flash: the punch torsos, and whole-body frames $24 and
; $26 of SPR_BODY, thug5.md section 1; the picture's own rows, so a held composition is judged as shown), the enemies'
; rows' lines go into the window and A = 2 (x_bud then skips bud_edge: no enemy gives way). Else A = 0. HL, DE, BC, IX
; not kept.
pu_win:
        ld a,(n_en)
        or a
        ret z
        ld a,(r_flh)
        or a
        jr nz,puw0
        ld a,(n_robo)
        or a
        ret z
        ld b,a
        ld ix,sat_buf
puw1:                           ; a run of his rows on one y: C rows
        ld a,(ix+0)
        ld c,0
puw2:
        inc c
        inc ix
        inc ix
        inc ix
        inc ix
        dec b
        jr z,puw3
        cp (ix+0)
        jr z,puw2
puw3:
        call cp_hide            ; (hidden: on no line)
        jr z,puw4
        ld a,c
        cp 5
        jr nc,puw5
puw4:
        ld a,b
        or a
        jr nz,puw1
puw0:
        xor a
        ret
puw5:
        ld a,(n_robo)
        add a,a
        add a,a
        ld l,a
        ld h,sat_buf/256        ; (a page) the enemies' rows, after his
        ld a,(n_en)
        call wr_rows
        ld a,2
        ret

; (THUG5b, 2026-11-25, the main thread's call on thug5.md's residual: the narrow (b)) Where (a) leaves a line at 9 (the
; enemy's band has no pair left on it: $09's thrust frames 11/12 beside legs $13's punch), the VDP would leave out the
; thug's last row there, a hole ("no sprite piece ever cut"). There, and only while it lasts, his pair whose 16 lines
; hold that 9 and that gains least (his record's tail, tools/msxsprites.py: rank 0 first) shows its one-layer version:
; the A's row takes the tail entry's pool (row_src: rs_upload's colour rows), the B's row is parked (off its lines'
; counts, as bde_park), cut_mask's bit t says so (tools/checkframe.py draws the tail's a1 there) and x_pjc's pb_pat
; writes the tail's pattern into the A's slot after rs_upload. A colour changes; no piece is cut. Up to 3 pairs, while
; a row of his with a pair holds a line at 9. HL, DE, BC, IX not kept; b_at is its scratch (bud_chars' is done);
; the 8000h bank as it was.
pb_give:
        ld a,(sh_8)             ; (the 8000h bank given back: bud32's cuts and en_upload read the enemies' records
        push af                 ; there after it)
        ld b,3
pbg1:
        push bc
        call pb_one
        pop bc
        jr z,pbg2
        djnz pbg1
pbg2:
        pop af
        jp map8
pb_one:                         ; Z: no pair of his cut; NZ: one cut
        ld a,(n_robo)
        or a
        ret z
        ld a,(r_comp)
        call rec_of             ; his record at 8000h (rec_tail's window): HL -> m, B = n
        ld a,(hl)
        or a
        ret z                   ; no pair of his
        inc hl
        ld (b_at),hl            ; -> his main entries
        call pb_rtail           ; (THUG5c) rec_tail: his tail, after them
        ld c,0FFh               ; the least rank so far
        ld hl,0
        push hl                 ; the best A row (0: none)
        ld ix,sat_buf
        ld a,(n_robo)
        ld b,a
pbo1:
        ld a,(ix+0)
        call cp_hide
        jr z,pbo2
        inc a                   ; its first line (br_rows')
        push bc
        call band_max           ; A: the most on its 16 lines (0: under 9 on each)
        pop bc
        cp 9
        jr c,pbo2
        call pb_ent             ; A = its entry's info
        bit 7,a
        jr z,pbo2               ; not a pair's A
        call pb_tail            ; HL -> its tail entry, A = t
        push hl
        call pb_isc
        pop hl
        jr nz,pbo2              ; its pair already cut
        ld de,4
        add hl,de
        ld a,(hl)               ; its rank
        cp c
        jr nc,pbo2
        ld c,a
        pop hl
        push ix
pbo2:
        ld de,4
        add ix,de
        djnz pbo1
        pop hl
        ld a,h
        or l
        ret z                   ; none
        push hl
        pop ix                  ; IX -> the A's row
        call pb_ent
        call pb_tail            ; HL -> the tail entry t, A = t
        push hl
        ld hl,1                 ; cut_mask's bit t
        or a
        jr z,pbc2
pbc1:
        add hl,hl
        dec a
        jr nz,pbc1
pbc2:
        ld de,(cut_mask)
        ld a,h
        or d
        ld h,a
        ld a,l
        or e
        ld l,a
        ld (cut_mask),hl
        pop hl                  ; the tail entry's pool (bank, offset) into the A's row_src row
        push ix
        pop de                  ; (sat_buf a page: E the row's offset, row_src's row the same)
        ld a,e
        ld de,row_src
        add a,e
        ld e,a
        jr nc,pbc3
        inc d
pbc3:
        ldi
        ldi
        ldi
        ld a,(ix+2)             ; the B: the row of the slot after the A's
        add a,4
        ld c,a
        ld ix,sat_buf
        ld a,(n_robo)
        ld b,a
pbc4:
        ld a,(ix+2)
        cp c
        jr z,pbc5
        ld de,4
        add ix,de
        djnz pbc4
        jr pbc6
pbc5:
        ld a,(ix+0)
        call cp_hide
        jr z,pbc6
        inc a                   ; parked: off its 16 lines' counts
        ld c,0FFh
        call add_iv
        ld a,(hide_y)
        ld (ix+0),a
pbc6:
        or 1                    ; NZ: one cut
        ret
pb_ent:                         ; IX -> a row of his (the record at 8000h, b_at -> its main entries): A = the info of
        ld a,(ix+2)             ; its slot's entry (6 bytes: dy, dx, pool bank and offset, info)
        rrca
        rrca
        and 3Fh
        ld l,a
        ld h,0
        ld e,l
        ld d,h
        add hl,hl
        add hl,de
        add hl,hl
        ld de,(b_at)
        add hl,de
        ld de,5
        add hl,de
        ld a,(hl)
        ret
pb_isc:                         ; A = t: NZ when cut_mask's bit t is set (BC kept)
        push bc
        ld b,a
        inc b
        ld hl,(cut_mask)
pbi1:
        srl h
        rr l
        djnz pbi1
        sbc a,a
        pop bc
        or a
        ret
pb_tail:                        ; A = a pair's A's info (80h + t): HL -> the tail entry t (5 bytes: pool bank and
        and 3Fh                 ; offset, band, rank), A = t
        push af
        ld l,a
        ld h,0
        ld e,l
        ld d,h
        add hl,hl
        add hl,hl
        add hl,de
        ld de,(rec_tail)
        add hl,de
        pop af
        ret
pb_rtail:                       ; (THUG5c) HL -> his main entries, B = n: rec_tail = HL + 6n, his record's tail
        push bc                 ; (tools/msxsprites.py FORMAT: db n, m; the n main entries, 6 bytes each; then the
        push hl                 ; m tail entries, 5 bytes each). Nothing else writes rec_tail: left at 0, pb_tail
        ld l,b                  ; read "the tail" from 000Fh on, in the BIOS, and the A's slot showed stray bytes
        ld h,0                  ; and colours (THUG5b's failing pictures). HL, BC kept; DE spent
        ld e,l
        ld d,h
        add hl,hl
        add hl,de
        add hl,hl
        pop de
        push de
        add hl,de
        ld (rec_tail),hl
        pop hl
        pop bc
        ret

wr_rows:                        ; HL -> rows (4 bytes, y first), A = their count: their lines into the window
        or a
        ret z
        ld b,a
wrr1:
        ld a,(hl)
        push hl
        call wr_add
        pop hl
        inc hl
        inc hl
        inc hl
        inc hl
        djnz wrr1
        ret

wr_add:                         ; A = a sprite's y: its 16 lines into the window (wl_lo, wl_hi), unless no
        ld hl,hide_y            ; line of it is on the plane (hide_y's among them)
        sub (hl)
        sub 23                  ; (y + 1) - (hide_y + 24)
        ret z
        cp 216
        ret nc
        ld hl,wl_lo
        cp (hl)
        jr nc,wra1
        ld (hl),a
wra1:
        add a,16
        inc hl
        cp (hl)
        ret c
        ld (hl),a
        ret

br_rows:                        ; the characters' rows (sat_buf: his, the enemies') on their lines, a run of
        ld a,(n_robo)           ; rows on one y at a time
        ld hl,n_en
        add a,(hl)
        ret z
        ld b,a
        ld ix,sat_buf
br1:
        ld a,(ix+0)
        ld c,0
br2:
        inc c
        inc ix
        inc ix
        inc ix
        inc ix
        dec b
        jr z,br3
        cp (ix+0)
        jr z,br2
br3:
        push bc
        call cp_hide
        jr z,br4
        inc a
        call add_iv
br4:
        pop bc
        ld a,b
        or a
        jr nz,br1
        ret

bud_chars:                      ; each enemy band: over 8 on a line (the characters alone), its pair that
        ld a,(e_nb)             ; gains least goes to its one-layer version (none left: n_t2 FFh, and x_bud's
        or a                    ; pb_give gives one of his pairs instead; x_en_room may let a dying enemy go)
        ret z
        ld b,a
        ld ix,e_bands
bch1:
        push bc
bch2:
        ld a,(ix+0)
        call band_max
        cp 9
        jr c,bch3
        ld (b_at),hl
        ld c,(ix+0)
        call cut_pair_c
        jr nz,bch2
        ld (n_t2),a             ; (F12e1) none left, A FFh: x_bud's pb_give (n_t2 is free till bud_tiers clears it)
bch3:
        inc ix
        inc ix
        pop bc
        djnz bch1
        ret

bud_edge:                       ; (F7t3c, F7t2c) a line over 8 before bud_chars (F7t2a3's thug
        ld a,(e_nb)             ; riding a press by RoboCop, slot 1's column at the view's edge the 9th; the VDP
        or a                    ; left out a row of the whole enemy in sight): an enemy whose anchor is off the
        ret z                   ; plane gives way this tick (x_en_room's rule, F7t3a's try there never ran: its
        ld b,a                  ; rows parked, off their lines' counts, DR_ON 0 as x_en_room's), slot 1's first
        ld ix,e_bands
bde1:
        push bc
        ld a,(ix+0)
        call band_max
        pop bc
        cp 9
        jr nc,bde_go
        inc ix
        inc ix
        djnz bde1
        ret
bde_go:
        ld a,(n_robo)
        add a,a
        add a,a
        ld l,a
        ld h,sat_buf/256        ; (slot 1's rows first, then slot 0's)
        ld a,(db_blk+DB_LEN+DR_AX+1)
        or a
        jr z,bde_s0
        ld ix,db_blk+DB_LEN
        jr bde_park
bde_s0:
        ld a,(db_blk+DR_AX+1)
        or a
        ret z
        ld a,(db_blk+DB_LEN+DR_NROWS)
        add a,a
        add a,a
        add a,l
        ld l,a
        ld ix,db_blk
bde_park:                       ; HL -> the slot's rows, IX -> its draw block
        ld a,(ix+DR_ON)
        or a
        ret z
        ld b,(ix+DR_NROWS)
        ld (ix+DR_ON),0
bdp1:
        ld a,b
        or a
        ret z
        ld a,(hl)
        call cp_hide
        jr z,bdp2
        push bc
        push hl
        inc a                   ; (its first line, as br_rows counts it)
        ld c,0FFh
        call add_iv
        pop hl
        pop bc
        ld a,(hide_y)
        ld (hl),a
bdp2:
        inc l
        inc l
        inc l
        inc l
        dec b
        jr bdp1

bud_tiers:                      ; each shot on the plane, then each bullet: tier 1 when its 16 lines have room
        xor a                   ; (a sprite before the characters), else tier 2 when the lines of its pixels
        ld (n_t2),a
        ld ix,sh_tab
        ld c,1                  ; have room (sh_t2, +13 bit 2: after them), else tier 3 (shot_hid, +13 bit 1:
        ld b,NSHOTS             ; no sprite this tick)
bt1:
        push bc
        ld a,(ix+0)
        call cp_hide
        jr z,bt9
        ld a,(pv_sh)            ; (cf2d: drawn by the VDP for its life: tier 3, msx/pvdp.asm)
        and c
        jr nz,bt3
        ld e,(ix+3)             ; (its kind)
        if LAB == 95            ; (lab 95, never shipped: weapon 2's sprites always tier 3, D's: b4f)
        bit 7,e
        jr nz,bt3
        endif
        ld a,(ix+0)             ; (its y: cf2d's test above took A, and every shot was judged at y 0, tier 1
        call bt_one             ; with its lines never counted: a 9th sprite on them, cf2e)
        pop bc
        push bc
        jr z,bt8
        dec a
        jr nz,bt3
        ld a,(sh_t2)
        or c
        ld (sh_t2),a
        ld hl,n_t2
        inc (hl)
        jr bt8
bt3:
        ld a,(shot_hid)
        or c
        ld (shot_hid),a
        jr bt9
bt8:
        ld hl,n_pj
        inc (hl)
bt9:
        inc ix
        inc ix
        inc ix
        inc ix
        pop bc
        sla c
        djnz bt1
        ld ix,eb_tab
        ld bc,EB_NV*256+1        ; (C: the bullet's bit in pv_eb)
bt11:
        push bc
        bit 0,(ix+13)
        jr z,bt19
        ld a,(pv_eb)            ; (cf2d: drawn by the VDP for its life: tier 3)
        and c
        jr nz,bt13
        call eb_kind
        ld e,a
        ld a,(ix+14)
        call bt_one
        jr z,bt18
        dec a
        jr nz,bt13
        set 2,(ix+13)
        ld hl,n_t2
        inc (hl)
        jr bt18
bt13:
        set 1,(ix+13)
        ld hl,eb_cnt
        dec (hl)
        jr bt19
bt18:
        ld hl,n_pj
        inc (hl)
bt19:
        ld de,EB_LEN
        add ix,de
        pop bc
        sla c
        djnz bt11
        if RBV
        jp bb_tiers             ; (BM3) then the balls
        else
        ret
        endif

bt_one:                         ; A = a projectile's sprite y, E = its kind: Z (A 0) tier 1, its 16 lines
        inc a                   ; counted; NZ: A 1 tier 2, its lines under 8 counted; A 2 tier 3
        ld (wl_lo),a            ; (its first line: the window's bytes are free once it is found)
        ld b,16
        push de
        call lines_ok
        pop de
        jr nz,bto2
        ld a,(wl_lo)
        ld c,1
        call add_iv
        xor a
        ret
bto2:
        ld a,e
        call pj_pix             ; D = its first line with pixels, E = to its last
        ld a,(wl_lo)
        add a,d
        ld b,e
        call lines_ok
        ld a,2
        ret nz
        ld a,(wl_lo)
        call add_sat
        ld a,1
        or a
        ret

lines_ok:                       ; A = a first line, B = lines (1-16): Z when each of them holds under 8 sprites
        ld hl,b_w0              ; (the window holds every projectile's lines)
        sub (hl)
        ld l,a
        ld h,bcnt>>8
        ld a,(b_wn)
        ld c,a
lok1:
        ld a,l
        cp c
        jr nc,lok2
        ld a,(hl)
        cp 8
        jr nc,lok_no
lok2:
        inc l
        djnz lok1
        xor a
        ret
lok_no:
        or 1
        ret

add_sat:                        ; A = a first line: one more sprite on each of its 16 lines that holds under 8
        ld hl,b_w0              ; (a tier 2 row: the VDP leaves it out where 8 are before it; no line passes
        sub (hl)                ; 8 for x_en_room's test)
        ld l,a
        ld h,bcnt>>8
        ld a,(b_wn)
        ld c,a
        ld b,16
as1:
        ld a,l
        cp c
        jr nc,as2
        ld a,(hl)
        cp 8
        jr nc,as2
        inc (hl)
as2:
        inc l
        djnz as1
        ret

pj_pix:                         ; A = a projectile's sprite kind: D = its pattern's first row with pixels, E =
        bit 7,a                 ; its rows to its last (SPR_SHOTS' record in the head's bank; weapon 2's
        jr nz,pjx16             ; sprites, kinds 80h and 90h: all 16)
        push af
        ld a,(spr_hb)
        call map8
        pop af
        ld l,a
        ld h,0
        ld e,l
        ld d,h
        add hl,hl
        add hl,de
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl               ; 48 kind
        ld de,08000h+SPR_SHOTS
        add hl,de               ; its pattern: rows 0-15 the left half, 16-31 the right
        ld de,0FF00h            ; D: the first row with pixels (FFh none), E: the last + 1
        ld c,0
pjx1:
        ld b,(hl)
        push hl
        ld a,l
        add a,16
        ld l,a
        adc a,h
        sub l
        ld h,a
        ld a,(hl)
        or b
        pop hl
        jr z,pjx3
        ld a,d
        inc a
        jr nz,pjx4
        ld d,c
pjx4:
        ld e,c
        inc e
pjx3:
        inc hl
        inc c
        ld a,c
        cp 16
        jr c,pjx1
        ld a,d
        inc a
        jr z,pjx16
        ld a,e
        sub d
        ld e,a
        ret
pjx16:
        ld de,16
        ret

; --- the projectiles' rows (robo_sprites, after the characters' in sat_buf) and their colour rows
x_pjr:                          ; DE -> after the characters' rows: tier 1's rows (n_s1 shots, then n_b1
        xor a                   ; bullets), then tier 2's; n_sh and n_eb count both tiers'. Within the table's
        ld (n_sh),a             ; 32: one past it is left out (tier 3)
        ld (n_eb),a
        ld a,(n_robo)
        ld hl,n_en
        add a,(hl)
        ld hl,mk_n
        add a,(hl)
        add a,SPR0-32
        neg
        jp p,pjr0
        xor a
pjr0:
        ld hl,SW_SV             ; (cf4b: a split holds every projectile it planned)
        inc (hl)
        dec (hl)
        jr z,pjr0a
        ld a,63
pjr0a:
        ld (wl_hi),a            ; (the room left)
        ld c,0
        call pjr_t
        ld a,(n_sh)
        ld (n_s1),a
        ld a,(n_eb)
        ld (n_b1),a
        ld a,(n_t2)
        or a
        ret z
        ld c,1
pjr_t:                          ; C = 0 (tier 1) or 1 (tier 2): its shots' rows, then its bullets'
        ld ix,sh_tab
        ld b,1                  ; (the shot's bit)
pjr1:
        ld a,(ix+0)
        call cp_hide
        jr z,pjr3
        call pj_shtier
        jr nz,pjr3
        ld hl,wl_hi
        ld a,(hl)
        or a
        if LAB != 97            ; (lab 97, never shipped: every shot and bullet the VDP's, cf2h's ring pictures)
        jr nz,pjr2
        endif
        ld a,(shot_hid)         ; (no room: tier 3)
        or b
        ld (shot_hid),a
        ld a,b
        cpl
        ld hl,sh_t2
        and (hl)
        ld (hl),a
        jr pjr3
pjr2:
        dec (hl)
        ld a,(ix+0)
        ld (de),a
        inc de
        ld a,(ix+1)
        ld (de),a
        inc de
        ld a,(ix+2)
        ld (de),a
        inc de
        xor a
        ld (de),a
        inc de
        ld hl,n_sh
        inc (hl)
pjr3:
        inc ix
        inc ix
        inc ix
        inc ix
        sla b
        ld a,b
        cp 1<<NSHOTS
        jr c,pjr1
        ld a,c                  ; (the bullets' +13 bits 0-2 wanted: 1 tier 1, 5 tier 2)
        add a,a
        add a,a
        inc a
        ld c,a
        ld ix,eb_tab
        ld b,EB_NV
pjr5:
        ld a,(ix+13)
        and 7
        cp c
        jr nz,pjr6
        ld hl,wl_hi
        ld a,(hl)
        or a
        if LAB != 97
        jr nz,pjr7
        endif
        set 1,(ix+13)           ; (no room: tier 3)
        res 2,(ix+13)
        ld hl,eb_cnt
        dec (hl)
        jr pjr6
pjr7:
        dec (hl)
        ld a,(ix+14)
        ld (de),a
        inc de
        ld a,(ix+15)
        ld (de),a
        inc de
        call eb_kind
        add a,EB_SLOT-5
        add a,a
        add a,a
        ld (de),a
        inc de
        xor a
        ld (de),a
        inc de
        ld hl,n_eb
        inc (hl)
pjr6:
        push de
        ld de,EB_LEN
        add ix,de
        pop de
        djnz pjr5
        if RBV
        jp bb_rows              ; (BM3) then the balls' rows
        else
        ret
        endif

pj_shtier:                      ; B = a shot's bit, C = a tier (0, 1): Z when the shot is a sprite of that tier
        ld a,(shot_hid)
        and b
        ret nz                  ; (tier 3)
        ld a,(sh_t2)
        and b
        jr z,pst1
        ld a,1
pst1:
        cp c
        ret

x_pjc:                          ; E = the set: the projectiles' colour rows at their places, tier 1's from
        if RBV
        ld a,(st_map)           ; (FIX39b) maps 5-7, on every picture and before any colour row: the ball's patterns in
        cp 5                    ;   this set (bb_v7, BB_V). In bb_cols its write moved the VDP's address under the rows
        jr c,pjc_v              ;   (one table: sw_hrow sets none; the ball's rows went into pattern 45), and a picture
        push de                 ;   with no projectile's row passed it by. Maps 5 and 6 too: test139's replay (the user's,
        call bb_v7              ;   map 5), the up-high slot's 14 entries (32-45) over 41-44 there for good
        call bb_hide            ; (FIX48) then a left-out ball's rows hidden by their y
        pop de
pjc_v:
        endif
        ld hl,(cut_mask)        ; (THUG5b: first his cut pairs' patterns, pb_pat)
        ld a,h
        or l
        call nz,pb_pat
        ld a,(n_s1)             ; sh_place, tier 2's from p2_place (each its shots', then its bullets'; the
        ld hl,n_b1              ; bullets' EC bit on every line); a tier with no row passed by
        add a,(hl)
        jr z,pjc_2
        ld a,(sh_place)
        ld c,0
        call pjc_t
pjc_2:
        ld a,(n_sh)
        ld hl,n_eb
        add a,(hl)
        ld hl,n_s1
        sub (hl)
        ld hl,n_b1
        sub (hl)
        ret z
        ld a,(p2_place)
        ld c,1
pjc_t:
        call sw_hgrp            ; (cf4b: a split's rows each at its place, sw_hrow)
        push de
        push bc
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,e
        or a
        ld bc,02C00h            ; 1EC00h
        jr z,pjc0
        ld bc,02800h            ; 1E800h
pjc0:
        add hl,bc
        ld a,7
        call vram_ati
        ld a,(spr_hb)           ; (their colour rows: the head's, x_map_set's bank)
        call map8
        pop bc
        ld ix,sh_tab
        ld b,1
pjc1:
        ld a,(ix+0)
        call cp_hide
        jr z,pjc3
        call pj_shtier
        jr nz,pjc3
        call sw_hrow            ; (C: not in this pass's table, cf4c)
        jr c,pjc3
        push bc
        ld l,(ix+3)             ; the kind
        bit 7,l                 ; (80h, 90h: weapon 2's sprites, their rows in w2_col: msx/solids.asm
        jr nz,pjc_w2            ; x_sd_w2d)
        ld h,0
        ld e,l
        ld d,h
        add hl,hl
        add hl,de
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl               ; 48 kind
        ld de,08000h+SPR_SHOTS+32
        add hl,de
pjc_o:
        ld c,VDP_DATA
        call outi16
        pop bc
pjc3:
        inc ix
        inc ix
        inc ix
        inc ix
        sla b
        ld a,b
        cp 1<<NSHOTS
        jr c,pjc1
        ld a,c
        add a,a
        add a,a
        inc a
        ld c,a
        ld ix,eb_tab
        ld b,EB_NV
pjc5:
        push bc
        ld a,(ix+13)
        and 7
        cp c
        jr nz,pjc7
        call sw_hrow            ; (C: not in this pass's table, cf4c)
        jr c,pjc7
        call eb_kind
        ld l,a
        ld h,0
        ld e,l
        ld d,h
        add hl,hl
        add hl,de
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl               ; 48 kind
        ld de,08000h+SPR_SHOTS+32
        add hl,de
        ld a,(ix+13)
        and 080h
        ld c,a
        ld b,16
pjc6:
        ld a,(hl)
        or c
        out (VDP_DATA),a
        inc hl
        djnz pjc6
pjc7:
        ld de,EB_LEN
        add ix,de
        pop bc
        djnz pjc5
        if RBV
        call bb_cols            ; (BM3) then the balls' colour rows
        endif
        pop de
        ret
pjc_w2:
        ld a,l
        add a,(w2_col&255)-080h
        ld l,a
        ld h,w2_col/256
        jr pjc_o

; --- (F7c, the fixed code's room) moved here from msx/budget.asm and msx/bullets.asm: their only callers are this
; bank's (msx/bud_far.asm, msx/pvdp.asm)
cut_pair_c:                     ; C = an enemy band's first line: its uncut pair that gains least goes to
        ld hl,e_tl              ; its one-layer version (en_cut; the band a row less, on its lines too):
        ld a,(e_m)              ; NZ when there was one
        ld b,a
        ld de,(en_cut)
        call pick_pair
        cp 0FFh
        ret z
        call bit_of
        ld de,(en_cut)
        ld a,e
        or l
        ld e,a
        ld a,d
        or h
        ld d,a
        ld (en_cut),de
        push ix
        ld ix,e_nb
        ld a,c
        call band_dec
        pop ix
        ld a,c
        ld c,0FFh
        call add_iv
        or 1
        ret

        include "ebkind.asm"    ; (ROOM1: its own file, FAR4 holds a copy for msx/pvdp.asm)

        if RBV
; --- (BM3) the dome robots' bombs' balls on maps 5 and 6 (FIX36b: 6 too, as the arcade's proj_frames_3; map 7: none yet) (the look C, build/archive/m2/f10/bm2.md): each flying bomb's ball
; as two sprites, A then B with CC (tools/msxbomb.py: patterns BB_PAT + 2 x pose (A) and + 1 (B), the colour rows
; bb_col; its 16 x 16 box at (x + BB_DX0, y + BB_DY0)), in the projectiles' tiers after the bullets: tier 1 when its 16
; lines have room for both sprites, tier 2 when its pixels' lines have, else tier 3 (none this tick: the characters'
; layers first). Its flags (DBM_SP + k, eb_tab +13's bits) and its sprite's y (DBM_SY + k) are made at x_bud's start;
; its x is made again where its rows are written (bb_xy). Maps 5-7 only (ret c: st_map FFh, the bonus rounds' and the
; ending's, never reaches msx/budget.asm's x_bud).
bb_place:                       ; (x_bud's start) each ball's flags and its sprite's y
        ld a,(st_map)
        cp 5
        ret c                   ; (FIX36b) maps 5-7: the robots of maps 6 and 7 fire them too (maps 1-4: as before)
        ld c,0
bbp1:
        push bc
        call bb_xy              ; CY: A = its y, H = its flags
        pop bc
        ld b,0
        ld e,a
        ld a,0
        jr nc,bbp2
        ld a,h                  ; (FIX39) map 7 too: its patterns 41-44 are time-shared with the up-high slot (bb_v7)
bbp2:
        ld hl,DBM_SP
        add hl,bc
        ld (hl),a
        ld hl,DBM_SY
        add hl,bc
        ld (hl),e
        inc c
        ld a,c
        cp 4
        jr c,bbp1
        ret

bb_xy:                          ; C = a ball (0-3), IX kept: CY when it flies on the sprite plane: A = its sprite's y,
        push ix                 ; L = its x, H = its flags (bit 0, bit 3 the pose, bit 7 EC)
        call bbx
        pop ix
        ret
bbx:
        ld b,c                  ; (FIX39) B: the entry, for map 7's lobs (bb_lob)
        ld a,c
        add a,a
        add a,bb_sl&255
        ld l,a
        ld a,0
        adc a,bb_sl>>8
        ld h,a
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        push hl
        pop ix                  ; IX -> its slot
        ld a,(ix+0)
        cp DBM_T
        jr nz,bbx_l7
        bit 7,(ix+11)           ; (the burst: the VDP's)
        jr nz,bbx_l7
        call bbx_pl
        ret c
bbx_l7:                         ; (FIX39; FIX45, FIX46: maps 5-7) else the entry's lob, a type-7 bullet ($25's on map 7,
        ld e,a                  ;   $2D's on map 5, $2A's on map 6: v2a_attack $C0CA's proj_spawn D6 $0718). One arcade
        ld a,(st_map)           ;   picture by type: tile $0612 or $0613 at (x - 8, y - 8), as the bomb's; its pose by the
        cp 7                    ;   tick count's bit 1 (REA $7578: +$12 1, or 2 while $FF800A & 2 is 0; here RB_TK's,
        ld a,e                  ;   FAR23's count of the ticks, its phase the port's own)
        jr z,bbx_lb             ;   map 7: A not kept, as FIX39
        push de                 ;   (FIX39b, FIX45, FIX46) maps 5-6 (bbx's caller returns on maps 1-4): A kept (E) when
        call bbx_lb             ;   no lob is drawn, so DBM_SY + k is as before (bb_place stores it). (FIX46) map 5's
        pop de                  ;   $2D lob is the ball too, as the arcade's (build/archive/m2/tb/fix46.md: its cost)
        ret c
        ld a,e
        or a
        ret
bbx_lb:
        call bb_lix             ;   (FIX45) B: the lob's index, the entries before B that draw no bomb this tick: the
        call bb_lob             ;   lobs take the entries the bombs leave free, in order (map 6 shares the 4 entries)
        jr nz,bbx_no
        call bbx_pl
        ret nc
        push af
        ld a,h
        and 081h                ; (its plane bit and EC; bit 6: a lob, for tools/checkframe.py)
        or 040h
        ld h,a
        ld a,(RBM_AT+2*(SL_LEN-1)+2)    ; (msx/far23.asm RB_TK, M6_ON: RB_BLK RBM_AT, RB_N 2: +1 a tick on maps 5-7)
        and 2
        xor 2                   ; pose 1 ($0613) while the count's bit 1 is 0
        add a,a
        add a,a
        or h
        ld h,a
        pop af
        ret
bbx_pl:                         ; IX -> a slot (eb_tab's layout): CY when its ball's box is on the sprite plane
        ld l,(ix+6)             ; its box's lines (y + BB_DY0, 16) on the plane: y + BB_DY0 + 8 - v_eby in 0 to
        ld h,(ix+7)             ; PLAY_H + 14, as msx/bullets.asm eb_place's y - v_eby for a sprite centred on y
        ld de,BB_DY0+8
        add hl,de
        ld de,(v_eby)
        or a
        sbc hl,de
        jr c,bbx_no
        ld a,h
        or a
        jr nz,bbx_no
        ld a,l
        cp PLAY_H+15
        jr nc,bbx_no
        ld l,(ix+3)             ; x + BB_DX0 - WORLD_X0 - the plane's left (-32 to -1: EC and x + 32)
        ld h,(ix+4)
        ld de,BB_DX0-WORLD_X0
        add hl,de
        ld de,(spr_base)
        or a
        sbc hl,de
        ld c,1
        ld a,h
        or a
        jr z,bbx3
        inc a
        jr nz,bbx_no
        ld a,l
        cp 0E0h
        jr c,bbx_no
        add a,32
        ld l,a
        ld c,081h
bbx3:
        ld a,(ix+11)            ; (the flight's pose: bit 1 -> bit 3)
        and 2
        add a,a
        add a,a
        or c
        ld h,a
        ld a,(ix+6)             ; its sprite's y: its box's top - 1, never 216
        add a,BB_DY0-1
        cp 216
        jr nz,bbx4
        dec a
bbx4:
        scf
        ret
bbx_no:
        or a
        ret

bb_win:                         ; (bw_find) each ball on the plane: its 16 lines into the window
        ld a,(st_map)
        cp 5
        ret c                   ; (FIX36b) maps 5-7: the robots of maps 6 and 7 fire them too (maps 1-4: as before)
        ld hl,DBM_SP
        ld b,4
bbw1:
        bit 0,(hl)
        jr z,bbw2
        push hl
        push bc
        ld de,DBM_SY-DBM_SP
        add hl,de
        ld a,(hl)
        call wr_add
        pop bc
        pop hl
bbw2:
        inc hl
        djnz bbw1
        ret

bb_tiers:                       ; (bud_tiers' end) each ball on the plane: tier 1 when its 16 lines have room for both its
        ld a,(st_map)           ; sprites (both counted on them), else tier 2 when the lines of its pixels have (add_sat
        cp 5                    ; twice), else tier 3 (bit 1: no sprite this tick)
        ret c                   ; (FIX36b) maps 5-7: the robots of maps 6 and 7 fire them too (maps 1-4: as before)
        ld b,0
bbt1:
        ld hl,DBM_SP
        ld a,l
        add a,b
        ld l,a
        bit 0,(hl)
        jr z,bbt9
        push bc
        push hl
        ld de,DBM_SY-DBM_SP
        add hl,de
        ld a,(hl)
        inc a
        ld (wl_lo),a            ; its first line
        ld b,16
        call lines_ok7
        jr nz,bbt3
        ld a,(wl_lo)
        ld c,2
        call add_iv
        pop hl
        jr bbt8
bbt3:
        ld a,(wl_lo)
        add a,BB_PY0
        ld b,BB_PYN
        call lines_ok7
        pop hl
        jr nz,bbt4
        set 2,(hl)
        push hl
        ld a,(wl_lo)
        call add_sat
        ld a,(wl_lo)
        call add_sat
        pop hl
        ld a,(n_t2)
        inc a
        ld (n_t2),a
        jr bbt8
bbt4:
        set 1,(hl)
bbt8:
        pop bc
bbt9:
        inc b
        ld a,b
        cp 4
        jr c,bbt1
        ret

lines_ok7:                      ; lines_ok for two sprites: Z when each of the lines holds under 7
        ld hl,b_w0
        sub (hl)
        ld l,a
        ld h,bcnt>>8
        ld a,(b_wn)
        ld c,a
lo71:
        ld a,l
        cp c
        jr nc,lo72
        ld a,(hl)
        cp 7
        jp nc,lok_no
lo72:
        inc l
        djnz lo71
        xor a
        ret

bb_rows:                        ; (x_pjr, C = 1 tier 1, 5 tier 2; DE -> the next row) each ball of the tier: its two
        ld a,(st_map)           ; rows (A, then B), with room for both (wl_hi), else tier 3
        cp 5
        ret c                   ; (FIX36b) maps 5-7: the robots of maps 6 and 7 fire them too (maps 1-4: as before)
        ld ix,DBM_SP
        ld b,0
bbr1:
        ld a,(ix+0)
        and 7
        cp c
        jr nz,bbr6
        push bc
        push de
        ld c,b
        call bb_xy              ; CY: A = its y, L = its x, H = its flags (IX kept)
        pop de
        pop bc
        jr nc,bbr4
        push af
        ld a,(wl_hi)
        sub 2
        jr c,bbr3
        ld (wl_hi),a
        pop af
        push bc
        ld c,a
        ld a,h
        and 8
        add a,BB_PAT*4
        ld b,a
        call bb_row
        ld a,b
        add a,4
        ld b,a
        call bb_row
        pop bc
        ld hl,n_eb
        inc (hl)
        inc (hl)
        jr bbr6
bbr3:
        pop af
bbr4:
        set 1,(ix+0)            ; (no room, or gone: tier 3)
        res 2,(ix+0)
bbr6:
        inc ix
        inc b
        ld a,b
        cp 4
        jr c,bbr1
        ret
bb_row:                         ; DE -> a row: C its y, L its x, B its pattern
        ld a,c
        ld (de),a
        inc de
        ld a,l
        ld (de),a
        inc de
        ld a,b
        ld (de),a
        inc de
        xor a
        ld (de),a
        inc de
        ret

bb_cols:                        ; (x_pjc, C = 1 tier 1, 5 tier 2) each ball of the tier: its two colour rows (B's with CC;
        ld a,(st_map)           ; EC on every line with its flags' bit 7), each placed by the split's row hook
        cp 5
        ret c                   ; (FIX36b) maps 5-7: the robots of maps 6 and 7 fire them too (maps 1-4: as before)
        ld b,0
bbc1:
        ld hl,DBM_SP
        ld a,l
        add a,b
        ld l,a
        ld a,(hl)
        and 7
        cp c
        jr nz,bbc6
        push bc
        ld a,(hl)
        and 080h
        ld e,a
        ld a,(hl)
        and 8
        add a,a
        add a,a
        ld hl,bb_col
        add a,l
        ld l,a
        jr nc,bbc1a
        inc h
bbc1a:
        push hl                 ; (FIX39; FIX39b maps 5-7) the set's patterns 41-44 the up-high slot's: the ball's rows
                                ;   transparent, its flags left out (tools/checkframe.py draws none); its planes are
                                ;   hidden by their y (FIX48: bb_hide), as a split's pass B finds the flags left out
                                ;   and writes no colour row of its
        ld a,(up_set)
        ld hl,BB_V
        add a,l
        ld l,a
        ld a,(hl)
        pop hl
        or a
        jr nz,bbc1b
        push hl
        ld hl,DBM_SP
        ld a,l
        add a,b
        ld l,a
        set 1,(hl)
        pop hl
        ld hl,bb_z
bbc1b:
        ld d,2
bbc2:
        push de
        push hl
        call sw_hrow            ; (C: not in this pass's table, cf4c)
        pop hl
        pop de
        jr c,bbc4
        ld b,16
bbc3:
        ld a,(hl)
        or e
        out (VDP_DATA),a
        inc hl
        djnz bbc3
        jr bbc5
bbc4:
        ld a,l
        add a,16
        ld l,a
        jr nc,bbc5
        inc h
bbc5:
        dec d
        jr nz,bbc2
        pop bc
bbc6:
        inc b
        ld a,b
        cp 4
        jr c,bbc1
        ret

bb_sl:                          ; the bombs' slots, in msx/far27.asm dbm_sl's order
        dw DBM_S0,DBM_S1,DBM_S2,DBM_S3
bb_col:                         ; the ball's colour rows (pose 0 A, B, pose 1 A, B)
        include "bomb5_col.inc"
bb_z:                           ; (FIX39) a ball's two rows transparent
        ds 32,0

bb_lob:                         ; (FIX39, map 7) B = an entry (0-3): IX -> the B-th type-7 bullet without its spark in
        ld ix,eb_tab            ; eb_tab's order ($25's lob), Z; NZ none. Its +13 made 0: it leaves the bullets' plane
        ld c,EB_NV               ; (their tiers, rows, colour rows and msx/pvdp.asm's D), eb_cnt one less
bl1:
        ld a,(ix+0)
        cp 7
        jr nz,bl2
        ld a,(ix+12)
        or a
        jr nz,bl2
        ld a,b
        or a
        jr z,bl3
        dec b
bl2:
        ld de,EB_LEN
        add ix,de
        dec c
        jr nz,bl1
        or 1
        ret
bl3:
        ld a,(ix+13)
        ld (ix+13),0
        rrca
        jr nc,bl4
        ld hl,eb_cnt
        dec (hl)
bl4:
        xor a
        ret

bb_lix:                         ; (FIX45) B = an entry (0-3) -> B = its lob's index: the entries before it whose flags
        ld a,b                  ; (DBM_SP + j, as bb_place stored them this tick; bb_tiers' bits 1-2 aside) are not a
        or a                    ; drawn bomb's (bit 0 without bit 6). A, D, HL spent; C, E kept
        ret z
        ld d,a
        ld b,0
        ld hl,DBM_SP
blx1:
        ld a,(hl)
        and 041h
        cp 1
        jr z,blx2
        inc b
blx2:
        inc hl
        dec d
        jr nz,blx1
        ret

bb_v7:                          ; (FIX39, maps 5-7 since FIX39b; x_pjc's start since FIX39b, after both slots' en_upload into the set up_set) BB_V + the set:
        push bc                 ; (bb_cols' C, the tier, kept)
        call bv0
        pop bc
        ret
bv0:
        ld a,(up_set)           ; 1 while its patterns BB_PAT-BB_PAT+3 are the ball's. The up-high slot drawn: its
        ld e,a                  ; picture's entries decide (past BB_PAT - 1: 0, the ball gives way in this set; else the
        ld d,0                  ; ball's, written again if they were not). Not drawn: the ball's written again, the
        ld hl,BB_V              ; slot's key for the set cleared (en_upload sends its next picture whole)
        add hl,de
        ld a,(db_blk+DB_LEN+DR_NROWS)
        or a
        jr z,bv3
        ld a,(db_blk+DB_LEN+DR_SLOT)
        ld c,a
        ld a,(db_blk+DB_LEN+DR_N)
        add a,c
        cp BB_PAT+1
        jr c,bv2
        ld (hl),0
        ret
bv2:
        ld a,(hl)
        or a
        ret nz
        ld (hl),1
        jr bv4
bv3:
        ld a,(hl)
        or a
        ret nz
        ld (hl),1
        ld hl,db_blk+DB_LEN+DR_SETPIC
        add hl,de
        add hl,de
        ld (hl),0FFh
        inc hl
        ld (hl),0FFh
bv4:
        ld a,(sh_8)
        push af
        ld a,BMB_BANK
        call map8
        ld hl,03000h+BB_PAT*32
        ld a,e
        or a
        jr z,bv5
        ld hl,02000h+BB_PAT*32
bv5:
        ld a,7
        call vram_ati
        ld hl,08000h
        ld b,8
bv6:
        push bc
        ld c,VDP_DATA
        call outi16
        pop bc
        djnz bv6
        pop af
        jp map8

bb_hide:                        ; (FIX48; x_pjc's start, after bb_v7) the set's patterns BB_PAT-BB_PAT+3 the up-high
                                ;   slot's (BB_V + up_set 0): every ball on the plane (its two rows its tier's last, in
                                ;   dbm_sl's order, as bb_rows wrote them; the lobs too) hidden by its rows' y, hide_y
                                ;   (display line 217, never 216): in sat_buf, for a split's table B that pass B's
                                ;   x_sat writes from it, and in this pass's table, which x_sat wrote before x_pjc (at
                                ;   the row's place v, a split's at SW_IA's index for v). Every plane keeps its place.
                                ;   bb_cols' transparent rows were not enough: a split's pass B found the ball's flags
                                ;   left out (pass A's bit 1), wrote no colour row of its, and table B showed the
                                ;   slot's patterns in old colours (build/archive/m2/tb/fix47b.md, class A)
        ld a,(st_map)
        cp 8
        ret nc                  ; (maps 5-7 only)
        ld a,(SW_PASS)
        or a
        ret nz                  ; (a split's pass B: sat_buf holds them hidden)
        ld a,(up_set)
        ld e,a
        ld d,0
        ld hl,BB_V
        add hl,de
        ld a,(hl)
        or a
        ret nz
        ld a,(n_s1)             ; tier 1's rows: n_s1 shots, n_b1 bullets (its balls the last of them), after the
        ld hl,n_b1              ; characters' in sat_buf, from sh_place in the table's order
        add a,(hl)
        ld b,a
        ld a,(n_robo)
        ld hl,n_en
        add a,(hl)
        add a,b
        ld e,a                  ; E: the row past them in sat_buf
        ld a,(sh_place)
        add a,b
        ld d,a                  ; D: past them in the table's order
        push de
        ld c,1
        call bh_t
        pop de
        ld a,(n_sh)             ; tier 2's: after tier 1's in sat_buf, from p2_place in the order (none: no ball of
        ld hl,n_s1              ; tier 2 has its rows)
        sub (hl)
        ld b,a
        ld a,(n_eb)
        ld hl,n_b1
        sub (hl)
        add a,b
        ret z
        ld b,a
        add a,e
        ld e,a
        ld a,(p2_place)
        add a,b
        ld d,a
        ld c,5
bh_t:                           ; C: the tier's flags (1, 5), D, E: past its rows (the order's, sat_buf's): each ball
        ld hl,DBM_SP+3          ;   of the tier, from the last, its two rows hidden
        ld b,4
bht1:
        ld a,(hl)
        and 7
        cp c
        jr nz,bht2
        call bh_row
        call bh_row
bht2:
        dec hl
        djnz bht1
        ret
bh_row:                         ; D, E: past a row (the order's, sat_buf's): both one less, that row's y hide_y (BC, HL
        dec d                   ; kept)
        dec e
        push hl
        push bc
        ld a,e
        add a,a
        add a,a
        ld l,a
        ld h,sat_buf>>8
        ld a,(hide_y)
        ld (hl),a
        ld c,d
        ld a,(SW_MODE)
        or a
        jr z,bhr1
        ld l,d                  ; (a split: its index in table A, FFh none)
        ld h,SW_IA>>8
        ld c,(hl)
        ld a,c
        inc a
        jr z,bhr9
bhr1:
        ld a,(up_set)           ; this pass's attribute table (x_sat's 1EE00h, 1EA00h)
        add a,a
        add a,a
        xor 02Eh
        ld h,a
        ld a,c
        add a,a
        add a,a
        ld l,a
        ld a,7
        call vram_ati
        ld a,(hide_y)
        out (VDP_DATA),a
bhr9:
        pop bc
        pop hl
        ret
        if (sat_buf & 255) | (SW_IA & 255)
        error "msx/bud_far.asm bb_hide: sat_buf and SW_IA are taken as page-aligned"
        endif
        endif

pb_pat:                         ; (THUG5b) E = the set: each pair of his that cut_mask names (pb_give), its tail entry's
        push de                 ; pattern into its A's slot of that set, after rs_upload wrote the A's. The set's
        ld d,0                  ; patterns are then keyed to no composition (set_comp FFh): rs_upload writes them all
        ld hl,set_comp          ; again the next time it fills that set (the tick after the conflict shows the A's)
        add hl,de
        ld (hl),0FFh
        ld hl,03000h            ; the set's pattern table, 1F000h or 1E000h (rs_upload's): its low 14 bits in b_at
        ld a,e
        or a
        jr z,ppa0
        ld hl,02000h
ppa0:
        ld (b_at),hl
        ld a,(sh_8)             ; (the 8000h bank, given back at the end)
        push af
        ld a,(r_comp)
        call rec_of             ; HL -> m, B = n
        inc hl
        call pb_rtail           ; (THUG5c) rec_tail: his tail
        ld c,0                  ; the entry's slot x 4
ppa1:
        push bc
        push hl
        ld de,5
        add hl,de
        ld a,(hl)               ; its info
        bit 7,a
        jr z,ppa3
        and 3Fh
        ld b,a
        inc b
        ld hl,(cut_mask)
ppa2:
        srl h
        rr l
        djnz ppa2               ; carry: bit t
        jr nc,ppa3
        call pb_tail            ; HL -> the tail entry (the record at 8000h)
        push hl
        ld l,c                  ; the slot's address: the table + 8 x (slot x 4)
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,(b_at)
        add hl,de
        ld a,7
        call vram_ati
        pop hl
        ld a,(hl)               ; its pool entry (bank, offset: the first 32 bytes, the pattern), all three bytes
        inc hl                  ; read before the pool's bank is mapped at 8000h over the record (THUG5c: the
        ld e,(hl)               ; offset was read from the pool's bank, so 32 stray bytes went into the A's slot)
        inc hl
        ld d,(hl)
        add a,SPR_BANK
        call map8
        ld a,d
        add a,080h
        ld h,a
        ld l,e
        ld c,VDP_DATA
        call outi32
        ld a,(r_comp)           ; his record at 8000h again
        call rec_of
ppa3:
        pop hl
        pop bc
        ld de,6
        add hl,de
        ld a,c
        add a,4
        ld c,a
        djnz ppa1
        pop af
        call map8
        pop de
        ret
