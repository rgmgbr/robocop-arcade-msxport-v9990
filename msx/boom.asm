; msx/boom.asm (included by msx/far.asm, run from the far bank): the crates' explosion drawn into the
; play field by the VDP (tools/msxboom.py's pictures: the arcade's explosion $0E at 2/3).
; docs/ENGINE2_PLAN.md, "The arcade's crowd": as sprites it gave way to RoboCop and a thug on the same
; lines (8 sprites a line), so a broken crate showed none; the user's choice (2026-11-09): the scenery.
;
; A broken crate asks for it (msx/crates.asm bm_req: the arcade's place, x and y + 24, in BM_Q0, then
; BM_Q1). One is drawn at a time (as the motorcycle's: the user's decision), the next after it. Its tick
; (bm_tick, from ed_tick while ED-209 has not come) takes a request once the crate's cells are drawn
; (cr_jk 0) and steps its pictures as obj_0e does (the first one tick, the others two, $54B2). Its job
; (x_bm_feed, from ed_feed: ed_job 16 on, a VDP command a call, the VDP idle) captures the background
; under its box from the shown page into the cache once; for each picture: the cache into the scratch,
; the picture over it (LMMM, TIMP), the scratch onto the V9938's page being built (once its copy is
; made) and then onto the page shown (the V9958's ring, the V9938's shown page: last, so that a flip
; between the two shows it); at its end the cache back onto them. VRAM page 3's free lines (BM_Y) hold
; the pictures, the cache and the scratch. Its state shares ED-209's bytes (EDR+1-17, unused before it
; comes; ED-209's arrival waits for the explosion's end).

bm_ld:     equ EDR+1           ; 1: its pictures are in VRAM
bm_on:     equ EDR+2           ; 0 none, 2 shown and stepping, 3 being taken off
bm_x:      equ EDR+3           ; word: its box's map x (its left, even)
bm_y:      equ EDR+5           ; its box's page line (its top)
bm_f:      equ EDR+7           ; its picture 1-6 (7: over)
bm_t:      equ EDR+8           ; the picture's ticks left
bm_df:     equ EDR+9           ; the picture on the pages (0: none; tools/checkframe.py reads it)
bm_jf:     equ EDR+10          ; the job's picture
; BM_Q0 (EDR+11) and BM_Q1 (EDR+14): msx/ram.inc

bm_tick:                        ; (ed_tick, ED_PH 0) its pictures into VRAM once; a request taken; its steps
        ld a,(bm_ld)
        or a
        call z,bm_load
        ld a,(bm_on)
        cp 2
        jr z,bmt_step
        ret nc                  ; (3: being taken off)
        if V9K                  ; (TM3F) the V9990 edition draws it from bm_on and bm_f alone (msx/v9k/v9r.asm obj_boom):
        jr bmt_q                ; no V9958 job (the capture, its pictures, the cache back) and no wait for one or for
        endif                   ; the crate's cells' (cr_jk): its pictures are its ticks' whatever the VDP's timing
        ld a,FAR16_BANK         ; none: the next request, once the crate's cells are on the pages, no job under way and
        ld hl,bmq16             ; no grenade's end pending (F7t3h: msx/far16.asm x_bmq16)
        call fx_far
        ret nz
bmt_q:  ld hl,(BM_Q0)           ; (test ROMs 26-28: its start waited 7-11 ticks for the V9958's jobs, by their timing;
        ld a,h                  ; the arcade's begins as the crate breaks)
        or l
        ret z
        ld de,BM_DX-WORLD_X0    ; its box: its map x (even), its page line
        add hl,de
        res 0,l
        ld a,(BM_Q0+2)
        add a,BM_DY
        if V9K
        ld d,a
        else
        push hl
        push af
        ld b,BM_W
        ld e,BM_H
        call fo_jmeet           ; (a play-field object's job over its box: it waits, msx/field.asm)
        pop de
        pop hl
        ret nz
        push hl                 ; (b4h: the flying drum's picture or job over its box: it waits, df_meet)
        push de
        ld a,d
        ld b,BM_W
        ld e,BM_H
        call df_meet
        pop de
        pop hl
        ret nz
        endif
        ld (bm_x),hl
        ld a,d
        ld (bm_y),a
        ld hl,(BM_Q1)           ; (the next moves up)
        ld (BM_Q0),hl
        ld a,(BM_Q1+2)
        ld (BM_Q0+2),a
        ld hl,0
        ld (BM_Q1),hl
        ld a,1
        ld (bm_f),a
        ld (bm_t),a
        ld (bm_jf),a
        ld a,2
        ld (bm_on),a
        xor a
        ld (bm_df),a
        if V9K == 0
        ld a,16                 ; (its job: the capture, then its first picture)
        ld (ed_job),a
        endif
        ret
bmt_step:
        ld a,(bm_f)
        cp 7
        jr nc,bmt_end
        ld hl,bm_t
        dec (hl)
        jr nz,bmt_want
        ld (hl),2
        inc a
        ld (bm_f),a
bmt_want:                       ; (the VDP idle of its job: the picture wanted, or its end)
        if V9K
        ld a,(bm_f)             ; (TM3F: 7, gone at once)
        cp 7
        ret c
        xor a
        ld (bm_on),a
        ret
        else
        ld a,(ed_job)
        or a
        ret nz
        ld a,(bm_f)
        cp 7
        jr nc,bmt_off
        ld hl,bm_df
        cp (hl)
        ret z
        ld (bm_jf),a
        ld a,17
        ld (ed_job),a
        ret
        endif
bmt_end:
        ld a,(ed_job)
        or a
        ret nz
bmt_off:
        ld a,3
        ld (bm_on),a
        ld a,24
        ld (ed_job),a
        ret

bm_load:                        ; its pictures (the blob BM, BM_LINE bytes a line) into VRAM line BM_Y on
        if V9K == 0             ; (m2a) the V9990 edition: BM, BM27 stubs, the lines read nothing,
        ld a,(bm_b)             ; outi_b's V9K chain) (stage 1's or maps 2-7's: msx/far4.asm x_map_set)
        call map8
        endif
        ld hl,08000h
        ld de,(BM_Y-BM_Y/128*128)*128   ; (A13-A0 of line BM_Y; A16-A14: BM_Y / 128)
        ld b,BM_H
bml1:
        push bc
        ex de,hl
        ld a,BM_Y/128
        call vram_ati
        ex de,hl
        ld b,BM_LINE
        ld c,VDP_DATA
        call outi_b
        push hl
        ld hl,128
        add hl,de
        ex de,hl
        pop hl
        pop bc
        djnz bml1
        ld a,1
        ld (bm_ld),a
        call bk_clear_w         ; (the motorcycle's, msx/bikevdp.asm in FAR5)
        jp gn_clear             ; (and the grenades', msx/gren.asm)

; its job's steps (A = ed_job - 16): 16 the capture, 17 the cache into the scratch, 18 the picture over
; it, 19 onto the page being built, 20 onto the page shown, 21 drawn; 24 and 25 the cache back onto them,
; 26 gone
x_bm_feed:
        or a
        jr z,bj16
        dec a
        jr z,bj17
        dec a
        jr z,bj18
        dec a
        jp z,bj19
        dec a
        jp z,bj20
        dec a
        jp z,bj21
        sub 3
        jp z,bj24
        dec a
        jp z,bj25
        dec a
        jp z,bj26
        xor a
        ld (ed_job),a
        ret
bj16:                           ; the background under its box, from the page shown into the cache (all of
        ld a,17                 ; the box on it, else no explosion: a cache in part would show)
        ld (ed_job),a
        xor a
        call bm_where
        jr nz,bm_none
        ld a,b
        or a
        jr nz,bm_none
        ld a,c
        cp BM_W
        jr nz,bm_none
        call bm_yin
        jr nz,bm_none
        ld a,e
        ld (cmd_p),a
        xor a
        ld (cmd_p+1),a
        ld a,(bm_y)
        ld (cmd_p+2),a
        ld a,d
        ld (cmd_p+3),a
        ld hl,BM_CX
        ld (cmd_p+4),hl
        ld hl,BM_Y
        ld (cmd_p+6),hl
        ld a,0D0h               ; HMMM
        jr bm_tail
bm_none:
        xor a
        ld (ed_job),a
        ld (bm_on),a
        ld (bm_df),a
        ret
bj17:                           ; the cache into the scratch
        ld a,18
        ld (ed_job),a
        ld hl,BM_CX
        ld de,BM_SX
        ld c,BM_W
        ld a,0D0h
        jr bm_p3
bj18:                           ; its picture over it (LMMM, TIMP)
        ld a,19
        ld (ed_job),a
        ld a,(bm_jf)
        ld b,a
        xor a
bj18a:
        dec b
        jr z,bj18b
        add a,BM_W
        jr bj18a
bj18b:
        ld l,a
        ld h,0
        ld de,BM_SX
        ld c,BM_W
        ld a,098h
bm_p3:                          ; HL = SX, DE = DX in page 3's line BM_Y, C = NX, A = the command
        ld (cmd_p),hl
        ld (cmd_p+4),de
        ld hl,BM_Y
        ld (cmd_p+2),hl
        ld (cmd_p+6),hl
bm_tail:                        ; A = the command, C = NX: BM_H lines, and go
        ld (cmd_p+14),a
        ld a,c
        ld (cmd_p+8),a
        xor a
        ld (cmd_p+9),a
        ld (cmd_p+11),a
        ld (cmd_p+12),a
        ld (cmd_p+13),a
        ld a,BM_H
        ld (cmd_p+10),a
        ld hl,cmd_p
        jp vdp_cmd_go
bj19:                           ; the scratch onto the page being built (the V9938's, its copy made)
        ld a,20
        ld (ed_job),a
        ld a,1
        jr bj_scr
bj20:                           ; then onto the page shown
        ld a,21
        ld (ed_job),a
        xor a
bj_scr:
        call bm_where
        ret nz
        ld a,b
        add a,BM_SX
        jr bj_put
bj21:                           ; (the VDP idle again: the picture is on the pages)
        ld a,(bm_jf)
        ld (bm_df),a
        xor a
        ld (ed_job),a
        ret
bj24:                           ; its end: the cache onto the page being built, then the page shown
        ld a,25
        ld (ed_job),a
        ld a,1
        jr bj_cache
bj25:
        ld a,26
        ld (ed_job),a
        xor a
bj_cache:
        call bm_where
        ret nz
        ld a,b
        add a,BM_CX
bj_put:                         ; A = SX in page 3's line BM_Y: onto the page D at x E, C wide
        ld l,a
        ld h,0
        ld (cmd_p),hl
        ld hl,BM_Y
        ld (cmd_p+2),hl
        ld a,e
        ld (cmd_p+4),a
        xor a
        ld (cmd_p+5),a
        ld a,(bm_y)
        ld (cmd_p+6),a
        ld a,d
        ld (cmd_p+7),a
        ld a,0D0h
        jr bm_tail
bj26:                           ; (gone)
        xor a
        ld (bm_df),a
        ld (bm_on),a
        ld (ed_job),a
        ret

bm_where:                       ; A = 0 (the V9958's ring, the V9938's page shown) or 1 (the V9938's page
        ld c,a                  ; being built, once its copy is made): Z when the page shows some of the
        ld a,(is9958)           ; box: D = the page, E = its x there, C = the width shown, B = the box's
        or a                    ; part cut on the left
        jr z,bw38
        ld a,c                  ; V9958: the ring only, while it holds the box's columns
        or a
        jp nz,bw_no
        ld hl,(bm_x)
        call bm_col
        ld hl,col_lo
        cp (hl)
        jp c,bw_no
        ld hl,(bm_x)
        ld de,BM_W-1
        add hl,de
        call bm_col
        ld hl,col_hi
        cp (hl)
        jr z,bw58
        jp nc,bw_no
bw58:
        ld hl,(bm_x)            ; ring x = x mod 512: its page, its x (a crate's box crosses no page's
        ld a,h                  ; edge, tools/msxboom.py's stage has none there; a grenade's may: then
        and 1                   ; none, as on the V9938's page shown, its copies never split; F4b-2)
        ld d,a
        ld e,l
        ld a,l
        add a,BM_W
        jr nc,bw58a
        jp nz,bw_no
bw58a:
        ld bc,BM_W
        xor a
        ret
bw38:
        ld a,c
        or a
        jr nz,bw_b
        ld de,(d_base)
        ld a,(d_page)
        jr bw_in
bw_b:
        ld a,(b_state)
        cp 2
        jr c,bw_no
        ld de,(b_base)
        ld a,(d_page)
        xor 1
bw_in:                          ; DE = the page's base, A = the page
        push af
        ld hl,(bm_x)
        or a
        sbc hl,de               ; HL = its x on the page (signed)
        pop de                  ; (D = the page)
        ld bc,BM_W
        bit 7,h
        jr z,bw_r
        ld a,h                  ; left of it: the part cut (less than its width), or none shown
        inc a
        jr nz,bw_no
        ld a,l
        neg
        cp BM_W
        jr nc,bw_no
        ld b,a
        ld a,BM_W
        sub b
        ld c,a
        ld hl,0
bw_r:
        ld a,h
        or a
        jr nz,bw_no             ; (256 on)
        ld e,l
        ld a,(is9958)           ; (the V9938's page being built: its new column at x 240 not yet; stage
        or a                    ; 1 goes right)
        jr nz,bw_r2
        ld a,(b_state)
        cp 2
        jr nz,bw_r2
        ld a,(d_page)
        xor d
        jr z,bw_r2
        ld a,(b_dir)            ; (a left build, map 2's way back: its new column at 0-15, the copy from 16:
        inc a                   ; F5's b4, as gn_copy since b3b)
        jr nz,bw_rr
        ld a,16
        sub l
        jr c,bw_r2
        jr z,bw_r2
        cp c                    ; (A = the part in the column)
        jr nc,bw_no
        ld h,a
        add a,b
        ld b,a
        ld a,c
        sub h
        ld c,a
        ld e,16
        ld l,e
        ld h,0
        jr bw_r2
bw_rr:
        ld a,l
        cp 240
        jr nc,bw_no
        ld a,240
        sub l
        cp c
        jr nc,bw_ok
        ld c,a
        jr bw_ok
bw_r2:
        ld a,l
        add a,c
        jr nc,bw_ok
        jr z,bw_ok
        ld a,l                  ; past 256: what is left
        neg
        ld c,a
bw_ok:
        xor a
        ret
bw_no:
        or 1
        ret

bm_yin:                         ; (the vertical maps, F4b-2) Z when its box's page lines are all among the
        ld a,(st_flags)         ; view's (from (v_eby - 249) & 255, PLAY_H of them) and not across the
        rrca                    ; ring's line 255 (its copies never wrap); maps 1 and 5: Z (DE kept)
        jr c,bmy_v
        xor a
        ret
bmy_v:
        ld a,(v_eby)
        sub 249
        ld l,a                  ; (the view's first page line)
        ld a,(bm_y)
        ld h,a
        add a,BM_H
        jr c,bmy_no
        ld a,h
        sub l
        add a,BM_H
        jr c,bmy_no
        cp PLAY_H+1
        jr nc,bmy_no
        xor a
        ret
bmy_no:
        or 1
        ret

bm_col:                         ; HL = a map x: A = its column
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
