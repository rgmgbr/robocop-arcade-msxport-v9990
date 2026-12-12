; msx/fojob.asm (included by msx/far18.asm, run from FAR18 since ROOM1, from the engine bank FAR5 from room r1;
; the fixed code's msx/field.asm until then): the play-field objects' job (msx/field.asm's header), verbatim. Its
; callers: feed_step (msx/scroll.asm: FAR18 mapped, fo_feed18), x_cr_feed (msx/crates.asm, run from RAM:
; fo_where18, FAR18 mapped by feed_step before cr_feed) and fo_patch, fo_nbr (msx/fieldnb.asm, run from
; RAM, called from here: ff_strip18, fo_go18, fo_frame18, fo_ent18), through FAR18's jump table.

; fo_feed (the feeder, the VDP idle): the object job's next command, one a call: its strips' captures
; (fo_st 1), the scratch's background (2) and frame (3), the copies onto the page being built (4),
; then onto the shown page or the ring (5); then the next dirty object's job. NZ: a command issued.
fo_feed:
        ld a,(fo_busy)
        or a
        jr nz,ff_step
        ld a,(st_flags)         ; (the vertical maps: F5a's a9's rules first, ff_vfeed)
        rrca
        jp c,ff_vfeed
        ld a,(fo_dirty)
        or a
        ret z
        ld a,(fo_cur)           ; the next dirty object after the last one (in turn: the lowest first
        ld c,a                  ; starved the others while one hopped)
        ld b,FO_N
fof1:
        inc c
        ld a,c
        cp FO_N
        jr c,fof1a
        ld c,0
fof1a:
        ld a,c
        push bc
        call fo_bit
        pop bc
        ld hl,fo_dirty
        and (hl)
        jr nz,fof2
        djnz fof1
        ret
fof2:
        push bc                 ; (a grenade's or the explosion's picture over its rectangle: it waits,
        call fo_gmeet           ; msx/m1far.asm)
        pop bc
        jr nz,ff_wz
ff_take:                        ; C = the object: its job
        ld a,c
        ld (fo_cur),a
        call fo_bit
        cpl
        ld hl,fo_dirty
        and (hl)
        ld (hl),a
        ld a,(fo_cur)           ; (fo_busy: the object + 1 while its job runs: the checks leave it out)
        inc a
        ld (fo_busy),a
        ld a,(fo_cur)
        ld c,a
        ld b,0
        ld hl,fo_wpic           ; the picture it is to show
        add hl,bc
        ld a,(hl)
        ld (fo_jpic),a
        ld hl,fo_wdy
        add hl,bc
        ld a,(hl)
        ld (fo_jdy),a
        ld hl,fo_cap            ; (its captures go to fo_jcap until the job is done: the checks read
        add hl,bc               ; fo_cap and fo_pic as the strips that show its picture drawn)
        ld a,(hl)
        ld (fo_jcap),a
        call fo_strips          ; its strips (fo_sn, fo_s0/fo_sw/fo_sc)
        ld a,1
        ld (fo_st),a
        xor a
        ld (fo_si),a
        ld (fo_pj),a
ff_step:
        ld a,(fo_st)
        cp 2
        jp c,ff_cap
        jp z,ff_bg
        cp 3
        jp z,ff_fr
        jp ff_cp

ff_wz:                          ; (an object waiting for a grenade's or the explosion's picture: Z, nothing
        xor a                   ; issued, so that feed_step goes on to their job, edf: with NZ here the
        ret                     ; feeder stopped short of it, the grenade's last step never came and the
                                ; V9938's build never ended, the game held for good: map 5, F5's b3b gate)
ff_strip:                       ; IX -> strip fo_si, C = fo_si; carry while fo_si < fo_sn
        ld a,(fo_si)
        ld c,a
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld ix,fo_s0
        add ix,de
        ld a,(fo_sn)
        dec a
        cp c
        ccf
        ret

fo_cx:                          ; A = the job's object's cache x, FO_W k (B spoilt)
        ld a,(fo_cur)
        ld b,a
        xor a
        inc b
fcx1:
        dec b
        ret z
        add a,FO_W
        jr fcx1

fo_capbit:                      ; A = a strip: A = its bit, HL -> fo_jcap (B spoilt)
        call fo_bit
        ld hl,fo_jcap
        ret

ff_cap:                         ; 1: the next strip shown somewhere and not captured: captured from there,
        ld a,(fo_pj)            ; then its parts in other objects' rectangles that they have captured
        or a                    ; patched from their caches (fo_patch, RAM code: their background
        jr z,ffa0               ; there is clean, the page may show their pictures)
        call fo_patch
        ret nz
ffa0:
        call ff_strip
        jr nc,ffa9
        ld a,c
        call fo_capbit
        and (hl)
        jr nz,ffa8              ; captured already
        xor a                   ; the ring or the shown page first
        call fo_where
        jr z,ffa2
        ld a,1                  ; else the page being built
        call fo_where
        jr nz,ffa8
ffa2:
        ld hl,fo_cb             ; HMMM: the page -> the cache
        ld (hl),e               ; SX
        inc hl
        ld (hl),d
        inc hl
        call fo_line            ; SY = the rectangle's page line + 256 page
        call fo_cx              ; DX = FO_W k + the strip's offset
        add a,(ix+0)
        ld hl,(fo_x0)
        sub l
        ld (fo_cb+4),a
        xor a
        ld (fo_cb+5),a
        ld hl,(fc_y)
        ld (fo_cb+6),hl
        call fo_nxny            ; NX, NY
        ld a,0D0h
        call fo_go
        ld a,(fo_si)            ; (captured)
        call fo_capbit
        or (hl)
        ld (hl),a
        ld a,1                  ; (its patches next; fo_patch moves fo_si on)
        ld (fo_pj),a
        or a
        ret
ffa8:
        ld hl,fo_si
        inc (hl)
        jr ff_cap
ffa9:
        ld a,(fo_jcap)          ; none captured: none can be drawn (the job done)
        or a
        jp z,ff_done
        ld a,2
        ld (fo_st),a
ff_bg:                          ; 2: the scratch: the cache (all of it)
        call fo_cx
        ld l,a
        ld h,0
        ld (fo_cb),hl           ; SX = FO_W k
        ld hl,(fc_y)
        ld (fo_cb+2),hl
        ld hl,FS_X
        ld (fo_cb+4),hl
        ld hl,(fc_y)
        ld (fo_cb+6),hl
        ld hl,FO_W
        ld (fo_cb+8),hl
        ld hl,FO_H
        ld (fo_cb+10),hl
        xor a
        ld (fo_cb+12),a
        ld (fo_cb+13),a
        ld (fo_nj),a
        ld (fo_si),a
        ld a,3
        ld (fo_st),a
        ld a,0D0h
        call fo_go
        or 1
        ret
ff_fr:                          ; 3: the frames over it (LMMM, TIMP), one a call (fo_nbr, RAM code): in the
        call fo_nbr             ; objects' order (the checks' order: a later one on top), ours whole, the
        ret nz                  ; others' in our strips where they have captured them (rectangles 36 px
        ld a,4                  ; wide, 32 px apart in stage 1's restaurant: they share a few columns)
        ld (fo_st),a
        xor a
        ld (fo_si),a
ff_cp:                          ; 4: the captured strips onto the page being built, 5: onto the shown
        ld a,(fo_st)            ; page or the ring; (FIX27) step 5's first strip may be held (fo_h5: Z, nothing
        cp 5                    ; issued, fo_busy kept: feed_step stops there)
        jr nz,ffc0
        ld a,(fo_si)
        or a
        jr nz,ffc0
        call fo_h5
        jr nc,ffc0
        xor a
        ret
ffc0:
        ld a,(fo_st)
        sub 4
        xor 1
        ld (fo_side),a
ffc1:
        call ff_strip
        jr nc,ffc9
        ld a,c
        call fo_capbit
        and (hl)
        jr z,ffc8               ; not captured: not drawn
        ld a,(fo_side)
        call fo_where
        jr nz,ffc8
        ld (fo_cb+4),de         ; DX
        ld hl,fo_cb+6
        call fo_line            ; DY
        ld a,(ix+0)             ; SX = FS_X + the strip's offset
        ld hl,(fo_x0)
        sub l
        add a,FS_X
        ld (fo_cb),a
        xor a
        ld (fo_cb+1),a
        ld hl,(fc_y)
        ld (fo_cb+2),hl
        call fo_nxny
        call fo_vclip           ; (F10d5) its lines above the view left out
        call om_cut             ; (FIX49, msx/omirror.asm) map 1's ED-209's box: carry, nothing of it; NZ, its
        jr c,ffc8               ;   first part now, its second at the next call
        push af
        ld a,0D0h
        call fo_go
        pop af
        jr nz,ffc7
        ld hl,fo_si
        inc (hl)
ffc7:
        or 1
        ret
ffc8:
        ld hl,fo_si
        inc (hl)
        jr ffc1
ffc9:
        xor a
        ld (fo_si),a
        ld hl,fo_st
        inc (hl)
        ld a,(hl)
        cp 6
        jr c,ff_cp
ff_done:                        ; (the VDP idle: the job's last command done) its picture drawn
        ld a,(fo_cur)
        ld c,a
        ld b,0
        ld a,(fo_jpic)
        ld hl,fo_pic
        add hl,bc
        ld (hl),a
        ld a,(fo_jdy)
        ld hl,fo_dy
        add hl,bc
        ld (hl),a
        ld a,(fo_jcap)
        ld hl,fo_cap
        add hl,bc
        ld (hl),a
        xor a
        ld (fo_busy),a
        ld (fo_st),a
        ret                     ; Z (the scroll's turn before the next job: jobs on every tick, a
                                ; killed gunman's hop, kept the V9958's ring from its next column)

fo_h5:                          ; (FIX27, msx/field.asm en_prep_h) carry: hold. A job of no picture (fo_jpic 0) over a
        ld a,(fo_jpic)          ; killed gunman's field slot (en_on 0, en_dead) whose fall sprite slot 1 holds (his x)
        or a                    ; makes its shown copy only once the picture that first draws his sprites is shown
        ret nz                  ; (state 3 and a later burst begun), or 8 VBLs after it began to wait (state 1: then 5)
        ld a,(fo_cur)
        add a,2
        call sl_ptr_a           ; HL -> its block
        push hl
        pop ix
        ld a,(ix+0)
        or a
        ret nz
        ld a,(ix+en_dead-en_on)
        or a
        ret z
        ld a,(sl_blk+SL_LEN)    ; (slot 1 free: he went at once, nothing to wait for)
        or a
        ret z
        ld hl,(sl_blk+SL_LEN+en_x-en_on)
        ld e,(ix+en_x-en_on)
        ld d,(ix+en_x+1-en_on)
        sbc hl,de
        jr nz,fh5n
        ld a,(ix+en_flash-en_on)
        cp 4
        jr nc,fh5n
        or a
        jr nz,fh51
        inc (ix+en_flash-en_on) ; (0 -> 1: held from this VBL)
        ld a,(vbl_count)
        ld (ix+en_close-en_on),a
fh5h:
        scf
        ret
fh51:
        ld b,a                  ; (FIX27e) the 8 VBLs' way out only in state 1, before any picture has drawn him; it
        dec a                   ; goes as state 5, his sprites waiting for this erase (x_hprep)
        jr nz,fh5p
        ld a,(vbl_count)
        sub (ix+en_close-en_on)
        cp 8
        jr c,fh5h
        ld (ix+en_flash-en_on),5
        or a
        ret
fh5p:                           ; (FIX27e) 3 (2 as 3): drawn from the burst whose start en_close keeps (last_tick); the
        ld a,(last_tick)        ; copy goes once a later burst has begun (wait_tick moved last_tick: that burst's picture
        cp (ix+en_close-en_on)  ; is shown). Never by the count, never by show_pending: on the HB-F1XDJ the count ran out
        jr z,fh5h               ; before that picture's VBL (lab3), or no call saw its show_pending (x_k5_t407)
        ld (ix+en_flash-en_on),4
fh5n:
        or a
        ret

x_hprep:                        ; (FIX27, msx/field.asm en_prep_h) the working block in slot 1: a killed gunman ($02)
        ld a,(en_on)            ; whose old field block (en_on 0, his x) still shows his picture (fo_pic) is not
        or a                    ; drawn (en_hid) in state 0 (fo_h5); in state 1 he is (2), unless a column is being
        ret z                   ; drawn, which would go before the held copy
        ld a,(en_dead)
        or a
        ret z
        ld a,(en_type)
        cp 002h
        ret nz
        ld ix,fo_blk
        ld hl,fo_pic
        ld b,FO_N
xhp1:
        ld a,(ix+0)
        or a
        jr nz,xhp2
        ld a,(hl)
        or a
        jr z,xhp2
        ld de,(en_x)
        ld a,(ix+en_x-en_on)
        cp e
        jr nz,xhp2
        ld a,(ix+en_x+1-en_on)
        cp d
        jr z,xhp3
xhp2:
        ld de,SL_LEN
        add ix,de
        inc hl
        djnz xhp1
        ret
xhp3:
        ld a,(ix+en_flash-en_on)
        cp 5
        jr nc,xhp4              ; (FIX27e) 5: his copy went before a picture drew him: not drawn until it is done
        cp 2                    ; (fo_pic 0: this block no longer matches)
        ret nc                  ; (2-4: drawn; FIX27e sets 3, 2 is kept as 3)
        or a
        jr z,xhp4               ; (0: not yet)
        ld a,(cj_row)
        cp CJ_END
        jr c,xhp4
        ld (ix+en_flash-en_on),3 ; (FIX27e) drawn from this tick: this burst's picture draws him, and its copy waits
        ld a,(last_tick)        ; until a later burst begins (fo_h5), so that picture's VBL finds state 3
        ld (ix+en_close-en_on),a
        ret
xhp4:
        ld a,1
        ld (en_hid),a
        ret

fo_strips:                      ; fo_cur's strips: fo_sn (3-4), each its map x (fo_s0, word), width
        ld a,(fo_cur)           ; (fo_sw), column (fo_sc)
        ld c,a
        ld b,0
        ld hl,fo_mx
        add hl,bc
        add hl,bc
        ld e,(hl)
        inc hl
        ld d,(hl)               ; DE = x0
        ld (fo_x0),de
        ld ix,fo_s0
        xor a
        ld (fo_sn),a
fst1:
        ld (ix+0),e             ; the strip's x
        ld (ix+1),d
        ld a,e                  ; its column
        ld h,d
        ld l,e
        srl h
        rr l
        srl h
        rr l
        srl h
        rr l
        srl h
        rr l
        ld (ix+3),l
        ld a,e                  ; width: to the column's end or the rectangle's
        and 15
        neg
        add a,16                ; 16 - (x mod 16)
        ld b,a
        ld hl,(fo_x0)
        ld a,FO_W
        add a,l
        ld l,a
        jr nc,fst2
        inc h
fst2:                           ; HL = x0 + FO_W (the end)
        or a
        sbc hl,de               ; what is left
        ld a,l
        cp b
        jr c,fst3
        ld a,b
fst3:
        ld (ix+2),a
        ld hl,fo_sn
        inc (hl)
        add a,e                 ; the next strip's x
        ld e,a
        jr nc,fst4
        inc d
fst4:
        ld hl,(fo_x0)
        ld bc,FO_W
        add hl,bc
        or a
        sbc hl,de
        jr z,fst9
        jr c,fst9
        ld bc,4
        add ix,bc
        jr fst1
fst9:
        ret

; A strip's place on a page: fo_pg (V9958: the ring's page for its x; V9938: 0 the shown page, 1 the
; page being built), Z when the page shows it (its column drawn), DE = its x there.
fo_where:                       ; IX -> a strip, A = 0 (the ring, or the shown page) or 1 (the build)
        ld (fo_pg),a            ; (b6v: while map 2's van has two pages, vf_on, either VDP: the shown page
        ld a,(is9958)           ; d_page, the build the hidden one, both at d_base; no field object's strip
        or a                    ; meets the van's band, so none waits for its job)
        jr z,fwh38
        ld a,(vf_on)
        or a
        jr nz,fwh38
        ld a,(fo_pg)            ; V9958: the ring only
        or a
        jr nz,fwh_n58
        ld a,(ix+3)             ; drawn: col_lo <= column <= col_hi, not the one being drawn
        ld hl,col_lo
        cp (hl)
        jr c,fwh_n58
        ld hl,col_hi
        cp (hl)
        jr z,fwh1
        jr nc,fwh_n58
fwh1:
        ld hl,cj_col
        cp (hl)
        jr nz,fwh2
        ld a,(cj_row)
        cp CJ_END
        jr nc,fwh2
fwh_n58:
        or 1
        ret
fwh2:
        ld a,(ix+1)             ; ring x = x mod 512: its page and x
        and 1
        ld (fo_pg),a
        ld e,(ix+0)
        ld d,0
        xor a
        ret
fwh38:
        ld a,(fo_pg)
        or a
        jr nz,fwh_b
        ld hl,(d_base)          ; the shown page: d_base <= x and x + w <= d_base + 256
        ld a,(d_page)
        ld (fo_pgv),a
        jr fwh_in
fwh_b:
        ld a,(vf_on)
        or a
        jr z,fwh_bv
        ld hl,(d_base)
        ld a,(d_page)
        xor 1
        ld (fo_pgv),a
        jr fwh_in
fwh_bv:
        ld a,(b_state)          ; the build: its copy made; its new column only once drawn
        cp 2
        jr c,fwh_no
        ld hl,(b_base)
        ld a,(d_page)
        xor 1
        ld (fo_pgv),a
        ld a,(b_state)
        cp 3
        if M6_ON
        jr nc,fwh_in            ; (M6c3: 4, a page built held from the flip for round 8's robots, has its column too)
        else
        jr z,fwh_in
        endif
        push hl                 ; (the new column: b_base / 16 + 15 forwards, b_base / 16 backwards)
        ld a,l
        srl h
        rra
        srl h
        rra
        srl h
        rra
        srl h
        rra
        ld e,a
        ld a,(b_dir)
        dec a
        ld a,e
        jr nz,fwh_b1
        add a,15
fwh_b1:
        pop hl
        cp (ix+3)
        jr nz,fwh_in
        ld a,(cj_row)           ; the new column: drawn once its job is done (b_state is still 2 when
        cp CJ_END               ; fo_col_done marks its objects: refusing it then left a strip of a
        jr c,fwh_no             ; gunman at the right edge undrawn until his picture changed, test24)
fwh_in:                         ; HL = the page's base: base <= x, x + w <= base + 256
        ld e,(ix+0)
        ld d,(ix+1)
        ex de,hl
        or a
        sbc hl,de               ; x - base
        jr c,fwh_no
        ld a,h
        or a
        jr nz,fwh_no
        ld a,l
        add a,(ix+2)
        jr c,fwh_no0            ; past 256 (exactly 256 is fine: carry with A = 0)
fwh_ok:
        ex de,hl                ; DE = x - base
        ld a,(fo_pgv)
        ld (fo_pg),a
        xor a
        ret
fwh_no0:
        or a
        jr z,fwh_ok
fwh_no:
        or 1
        ret

fo_line:                        ; HL -> two bytes: the rectangle's page line + 256 fo_pg (HL += 2)
        push de
        ld a,(fo_cur)
        ld e,a
        ld d,0
        push hl
        ld hl,fo_py
        add hl,de
        ld a,(hl)
        pop hl
        ld (hl),a
        inc hl
        ld a,(fo_pg)
        ld (hl),a
        inc hl
        pop de
        ret

fo_nxny:                        ; NX = the strip's width, NY = FO_H; CLR, ARG 0
        ld a,(ix+2)
        ld (fo_cb+8),a
        xor a
        ld (fo_cb+9),a
        ld (fo_cb+11),a
        ld (fo_cb+12),a
        ld (fo_cb+13),a
        ld a,FO_H
        ld (fo_cb+10),a
        ret

fo_vclip:                       ; (F10d5) a copy onto a page (fo_cb: DY's page line below VIEW_Y): its lines above
        ld a,(st_flags)         ; the view left out, the horizontal maps only (R#23 VIEW_Y: page lines 0 to
        rrca                    ; VIEW_Y - 1 never shown). Map 5's boss keeps bodies' strips there (msx/boss5.asm,
        ret c                   ; tools/msxboss5.py HOMES5: pages 0-1's lines 0-31); the arena's gunmen up high
        ld a,(fo_cb+6)          ; (fo_py 16) copied their cache's lines 16-33 over them, captured before the
        cp VIEW_Y               ; strips were loaded: strip 85's home lost x 92-113, and body 8 facing left
        ret nc                  ; showed without its line 138-145 strip (F10d4: FS-A1GT t875, C-BIOS MSX2+ t850)
        ld b,a
        ld a,VIEW_Y
        sub b
        cp FO_H
        ret nc                  ; (a rectangle wholly above the view: never drawn, as before)
        ld b,a                  ; B = the lines cut
        ld a,VIEW_Y
        ld (fo_cb+6),a
        ld hl,(fo_cb+2)         ; SY: the scratch's line below them
        ld e,b
        ld d,0
        add hl,de
        ld (fo_cb+2),hl
        ld a,(fo_cb+10)         ; NY
        sub b
        ld (fo_cb+10),a
        ret

fo_ent:                         ; A = a picture: IY -> its fld_tab entry, (frame - 1) x 4 + facing x 2 +
        ld c,a                  ; alt; NZ when it has a frame (w not 0)
        and 7
        ret z
        dec a
        add a,a
        add a,a
        ld b,a
        ld a,c
        rrca
        rrca
        and 2
        add a,b
        ld b,a
        ld a,c
        rrca
        rrca
        rrca
        rrca
        and 1
        add a,b                 ; the entry
        add a,a
        add a,a
        add a,a                 ; 8 bytes an entry
        ld l,a
        ld h,0
        ld de,fld_tab
        add hl,de
        push hl
        pop iy
        ld a,(iy+3)             ; w 0: none
        or a
        ret

fo_frame:                       ; the frame's LMMM into fo_cb: carry when there is one (some line left)
        ld a,(fo_jpic)
        call fo_ent
        jr z,fr_none
        ld a,(iy+0)             ; SX, SY
        ld (fo_cb),a
        xor a
        ld (fo_cb+1),a
        ld a,(iy+1)
        ld (fo_cb+2),a
        ld a,(iy+2)
        ld (fo_cb+3),a
        ld a,(iy+3)             ; NX
        ld (fo_cb+8),a
        ld a,(iy+5)             ; DX = FS_X + the frame's x in the rectangle
        add a,FS_X
        ld (fo_cb+4),a
        xor a
        ld (fo_cb+5),a
        ld a,(fo_jdy)           ; its top: the frame's y in the rectangle + dy, clipped to it
        add a,(iy+6)
        ld c,(iy+4)             ; NY
        bit 7,a
        jr z,fcm1
        add a,c                 ; above the rectangle: its lines from -top
        jp m,fr_none
        jr z,fr_none
        ld c,a
        ld a,(iy+4)
        sub c                   ; the lines left out
        add a,(iy+1)
        ld (fo_cb+2),a
        jr nc,fcm0
        ld hl,fo_cb+3
        inc (hl)
fcm0:
        xor a
fcm1:
        ld b,a                  ; top
        add a,c
        sub FO_H
        jr c,fcm2
        jr z,fcm2
        ld d,a                  ; past the bottom
        ld a,c
        sub d
        jr z,fr_none
        jr c,fr_none
        ld c,a
fcm2:
        ld a,c
        ld (fo_cb+10),a
        xor a
        ld (fo_cb+11),a
        ld (fo_cb+9),a
        ld hl,(fc_y)
        ld a,b
        add a,l
        ld l,a
        jr nc,fcm3
        inc h
fcm3:
        ld (fo_cb+6),hl
        call fo_atl
        scf
        ret
fr_none:
        or a
        ret
fo_atl:                         ; the gunman's second atlas (msx/field.asm FLD8_Y; x_map_set's fld8_b): a
        if V9K == 0             ; (m2a: a V9958 command's line; FL28 a stub in the V9990 edition)
        ld a,(fld8_b)           ; palette-8 object's frames FLD8_Y - FIELD_Y0 lines lower than fld_tab says
        or a
        ret z
        ld a,(fo_cur)
        add a,2
        call sl_ptr_a           ; HL -> its block (en_on's layout)
        ld de,en_pal-en_on
        add hl,de
        ld a,(hl)
        cp 8
        ret nz
        ld hl,(fo_cb+2)
        ld de,FLD8_Y-FIELD_Y0
        add hl,de
        ld (fo_cb+2),hl
        endif
        ret

fo_go:                          ; A = the command: fo_cb issued (the VDP idle: fo_feed's caller saw it)
        ld (fo_cb+14),a
fgo1:
        call vdp_busy
        rrca
        jr c,fgo1
        ld hl,fo_cb
        jp vdp_cmd_go

; --- the field objects by rows (F5a's a9, docs/F5_DESIGN.md 6.4 items 3-5), the vertical maps only (fo_feed
; tests st_flags once a job's start: the other maps' path is the one before): an object is captured and
; drawn only while all its rectangle's rows are drawn (dr0-dr1) and none is the row a row job is about
; to take (fo_dep: msx/vscroll_far.asm fo_depart); else it gets no job and nothing of it is drawn.
; dr0-dr1 change only at a row job's end, and no row job starts while an object's job runs, nor
; an object's job while a row job is pending. An object drawn on the ring row a row job is about to
; take is erased first (fo_ers), while that row is still drawn, by a job of picture 0 (its cache into
; the scratch, the others' frames there, the copies: fo_st 2-5; none when none of its strips is on a
; page); it keeps its captures (the map's background) and is dirty, drawn again once all its rows are.
ff_vfeed:
        ld a,(fo_ej)            ; (an erase just done)
        or a
        call nz,ff_ejend
        ld a,(rj_on)
        or a
        jr nz,ff_wait
        ld a,(fo_ers)
        or a
        jr nz,ff_ers
        ld a,(fo_dirty)
        or a
        ret z
        ld a,(fo_cur)           ; the next dirty object, in fo_feed's order
        ld c,a
        ld b,FO_N
ffv1:
        inc c
        ld a,c
        cp FO_N
        jr c,ffv1a
        ld c,0
ffv1a:
        ld a,c
        push bc
        call fo_bit
        pop bc
        ld hl,fo_dirty
        and (hl)
        jr nz,ffv2
        djnz ffv1
        ret
ffv2:
        push bc
        call fo_gmeet
        pop bc
        jp nz,ff_wz
        push bc
        call fo_rowsc           ; Z: its rows all drawn, none departing
        pop bc
        jp z,ff_take
        ld a,c                  ; (no job: not dirty until fo_tick or fo_rdone marks it again; nothing of it
        call fo_bit             ; on the pages. With nothing captured its picture is the one wanted, as a
        cpl                     ; job that finds no strip held makes it (fo_free's test, a slot's garbage
        ld hl,fo_dirty          ; cleared); with captures kept from an erase it stays off)
        and (hl)
        ld (hl),a
        ld b,0
        ld hl,fo_cap
        add hl,bc
        ld a,(hl)
        or a
        jr nz,ff_wait
        ld hl,fo_wpic
        add hl,bc
        ld a,(hl)
        ld hl,fo_pic
        add hl,bc
        ld (hl),a
        ld hl,fo_wdy
        add hl,bc
        ld a,(hl)
        ld hl,fo_dy
        add hl,bc
        ld (hl),a
ff_wait:
        xor a
        ret
ff_ejend:                       ; (after an erase) its object: no erase pending, dirty (its captures kept: the
        xor a                   ; map's background, valid while its rows come back)
        ld (fo_ej),a
        ld a,(fo_cur)
        call fo_bit
        ld b,a
        ld hl,fo_dirty
        or (hl)
        ld (hl),a
        ld a,b
        cpl
        ld hl,fo_ers
        and (hl)
        ld (hl),a
        ret
ff_ers:                         ; the lowest object to erase: a job of picture 0
        ld c,0
ffe1:
        rrca
        jr c,ffe2
        inc c
        jr ffe1
ffe2:
        ld a,c
        ld (fo_cur),a
        inc a
        ld (fo_busy),a
        ld a,1
        ld (fo_ej),a
        ld b,0
        ld hl,fo_cap
        add hl,bc
        ld a,(hl)
        ld (fo_jcap),a
        xor a
        ld (fo_jpic),a
        ld (fo_jdy),a
        ld (fo_si),a
        ld (fo_pj),a
        call fo_strips
        ld a,(fo_jcap)
        or a
        jp z,ff_done            ; (nothing captured: nothing on the pages)
        xor a                   ; (a captured strip on a page: else nothing to erase there)
        ld (fo_si),a
ffe3:
        call ff_strip
        jp nc,ff_done
        ld a,c
        call fo_capbit
        and (hl)
        jr z,ffe4
        xor a
        call fo_where
        jp z,ff_bg
        ld a,1
        call fo_where
        jp z,ff_bg
ffe4:
        ld hl,fo_si
        inc (hl)
        jr ffe3
fo_rowsc:                       ; C = a field object: Z when its rectangle's rows are all drawn and none is
        call fo_rowsy           ; fo_dep's; B = its first row, D = its last (A, E, HL spent)
        ld a,b
        ld hl,dr0
        cp (hl)
        jr c,frc_no
        ld a,(dr1)
        cp d
        jr c,frc_no
        ld a,(fo_dep)
        or a
        ret z
        dec a
        cp b
        jr c,frc_ok             ; (above its first row)
        ld e,a
        ld a,d
        cp e
        jr nc,frc_no            ; (not below its last: one of its rows)
frc_ok:
        xor a
        ret
frc_no:
        or 1
        ret
fo_rowsy:                       ; C = a field object: B = its rectangle's first map row, D = its last (from its
        ld hl,fo_blk+en_y-en_on ; field slot's y, as fo_arrive: y - FO_DY - 256; A, E spent)
        ld de,SL_LEN
        ld a,c
        or a
fry1:
        jr z,fry2
        add hl,de
        dec a
        jr fry1
fry2:
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld hl,-FO_DY-256
        add hl,de               ; its top's map line
        ld a,l
        and 15
        add a,FO_H-1
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld b,h                  ; B = its first row
        rrca
        rrca
        rrca
        rrca
        and 15
        add a,b
        ld d,a                  ; D = its last row
        ret
