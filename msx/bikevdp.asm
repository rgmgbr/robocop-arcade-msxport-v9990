; msx/bikevdp.asm (included by msx/far5.asm, run from the engine bank FAR5 since room r1; FAR's before,
; reached from FAR's ED-209 code through the fixed code's bk_tick_w, bk_clear_w and bk_feed_w): the motorcycle drawn into the play
; field by the VDP at 90 % of the arcade's (tools/msxbike.py's pictures in the stage's colours; the
; user's choice, 2026-11-10: in sprites, one colour a line of 16 pixels, it came out in grey and black
; bands). docs/ENGINE2_PLAN.md, "The motorcycle drawn by the VDP at 90 %".
;
; Its logic stays msx/bike.asm's (the street's slot 0, type $05), which keeps it off the sprite plane
; (en_hid). Each tick (bk_tick, from ed_tick before ED-209 comes) its box follows the slot: its
; picture's rectangle (bk_pics), clipped to what the page shown holds (the V9958's drawn columns
; col_lo-col_hi: the ring's new columns always come outside them; the V9938's d_base + 0-255), its
; sides even (the HMMM copies go by bytes). When the box or the picture changed and the VDP's job is
; free (ed_job: one job at a time, shared with ED-209's, the crates' explosion's and the grenades'),
; its job (ed_job 48 on, a command each call from the feeder, the VDP idle) composes the union of the
; old box and the new one in the scratch: the page shown under it; the old box's clean background
; from the cache over it; the new box's into the cache; the picture's slabs (LMMM, TIMP); then copies
; the scratch onto the V9938's page being built (its copy made) and onto the page shown (on the ring
; in two copies across a page's edge: msx/gren.asm gn_copy). Its end (the slot no longer the bike): the
; cache back onto the pages.
;
; VRAM: the current set's slabs (one action's pictures in one facing: tools/msxbike.py packs every
; set into page 0's lines 0-31, 256 x 32) in a band the display never shows: in maps 1 and 5 page 0's
; lines 0-31 (above the play field); on the vertical maps, whose pages are rings that show every line,
; page 2's lines 640-671, the tile cache's rows 8-9 (BK_BY: F4b-2); loaded by the CPU when the set
; changes, the VDP's job free and idle. The scratch (BK_SX, BK_SY: 112 x 96) and the cache (BK_CX,
; BK_CY: 80 x 80) in page 2's tile cache too: those slots (67 of 255, and the band's 32 on the vertical
; maps) are held (tc_ref 2: msx/tiles.asm's clock passes them) from the bike's first tick to its
; picture's end. Its state: BKR (F224h-F23Fh, after the grenades'), its temporaries BKT (the effects'
; second slot, F2FAh).
;
; F5a's a8 (docs/F5_DESIGN.md 6.2-6.5): the generalised mover. The street slot's object, when its type
; has a class (vm_ctab: its pictures, its sets' bank, how its picture is read from its slot, its homes),
; is actor 0, drawn by the code below with BKR as its block and vm_cls .. vm_by (msx/ram.inc) for its
; class, its cache's origin, the rows test's cut and its home (the cache, its tile slots held and its
; slabs' band, by the map's kind). On the vertical maps its box is cut to the rows the ring holds
; (dr0-dr1: bk_box) and may cross the ring's seam (page line 255 to 0: vm_copy splits its copies);
; before a row job takes a ring row under it, msx/vscroll_far.asm's vm_trim takes those lines out of the
; box drawn (its cache's origin moves); no job starts while a row job is pending (bk_scroll). A grenade
; or the crates' explosion drawn where its union is stays over it: the job takes their pictures out of
; the scratch before it captures its background (step 55) and puts them back over its picture, their
; caches taken again from what is under them now (step 56); its end goes the same way when one meets
; its box. Actors past 0 (another slot's mover) wait for a type that needs one and for VRAM for a second
; home (map 2's page 2 holds one street actor's home besides the field caches).

        include "bike_ram.inc"

VM_DUE:    equ 6                ; (F5's b3b) VBLs a mover's picture may stand before its job runs inside a
                                ; V9938 page build (bk_scroll)

bk_clear:                     ; (bm_load: the stage's first tick) nothing drawn, nothing held
        xor a                   ; (b4h: nor the flying drum's: msx/sdinit_far.asm x_sd_init clears its state)
        ld (DF_ANY),a
        ld hl,BKR
        ld b,BKR_LEN
bkc1:
        ld (hl),0
        inc hl
        djnz bkc1
        xor a
        ld (bk_feed),a          ; (the temporaries' flag: 0, power-on RAM)
        ld hl,bp_req            ; (F5's b3b: no job inside a page build, no build parked; b4: no request)
        ld b,vm_rq+1-bp_req
bkc0:
        ld (hl),a
        inc hl
        djnz bkc0
        ld hl,vm_cls            ; (the mover's: no actor, its temporaries 0)
        ld b,vm_oh+1-vm_cls
bkc2:
        ld (hl),a
        inc hl
        djnz bkc2
        ld a,0FFh
        ld (bk_set),a
        ld (bk_dx),a
        ld (bk_dx+1),a
        ret

; --- the tick (ed_tick, ED_PH 0); nothing while its job runs (the job reads the boxes, the union and
; the set; the blocks stay held)
bk_tick:
        ld a,(ed_job)
        cp 48
        jr c,bkt0
        cp 64                   ; (b4h: 64 on, the flying drum's job: msx/drumvdp.asm)
        jr nc,bkt0
        ld hl,bk_jt             ; (a job of its under way: one tick more)
        inc (hl)
        ret
bkt0:
        ld ix,sl_blk            ; actor 0, the street's slot: its object's class (B)
        if M7_ON
        ld a,(st_map)           ; (F12c4) map 7 from the boss point (ED_PH 1 on): $27's own slot (msx/kid27.asm
        cp 7                    ; k7_slot), the street's slot otherwise
        jr nz,bkt0m
        ld a,(ED_PH)
        or a
        jr z,bkt0m
        ld ix,tc_slot+K7SL_OFF  ; (msx/kid27.asm K7SL)
bkt0m:
        endif
        call vm_class
        ld a,(vm_cls)
        or a
        jr nz,bkt0a
        or b                    ; (no actor: one comes with an object of a class, its home its class's
        ret z                   ; for the map's kind; no set in its band yet)
        ld (vm_cls),a
        call vm_home
        ld a,0FFh
        ld (bk_set),a
        jr bkt0b
bkt0a:
        cp b                    ; (its object gone, or another in the slot: its picture off, then its
        jp nz,bkt_none          ; home free)
bkt0b:
        ld a,(ix+SL_DEAD)
        or a
        jr z,bkt0c
        ld a,(vm_one)           ; (dying: its picture off, but for a class drawn while it dies: the taker)
        bit 1,a
        jp z,bkt_none
bkt0c:
        ld a,(bk_res)
        or a
        call z,bk_hold
        call vm_frame           ; its picture and facing (bk_np, bk_nf: its class's reader; NC none)
        jp nc,bkt_none
        call bk_pic             ; HL -> its pictures' entry
        ld a,(hl)               ; its set: in the bands?
        ld b,a
        ld a,(bk_set)
        cp b
        jr z,bkt1
        ld a,(bk_feed)          ; (loaded in the tick only, the VDP's job free; on the vertical maps the
        or a                    ; VDP idle too: a tile's copy may be reading the band's slots)
        ret nz
        ld a,(ed_job)
        or a
        ret nz
        ld a,(st_flags)
        rrca
        jr nc,bkt_ld
        push bc
        call vdp_busy
        pop bc
        rrca
        jr nc,bkt_ld
        push hl                 ; (F5's b4: busy with a command that keeps off the band, as the V9938's
        push bc                 ; build's bands or a row job's tiles, the set loads anyway: behind the
        call bk_bandok          ; scroll's work the taker's turn left his picture 35-65 px behind, b3b's
        pop bc                  ; gate m2s 71 s)
        pop hl
        ret nc
bkt_ld:
        push hl
        ld a,(vm_one)           ; (one facing stored, the taker: a few slabs a tick, the picture shown kept
        and 1                   ; and no job until the set is whole: tk_load)
        jp nz,bkt_tl
        ld a,b
        call bk_load
        pop hl
bkt1:
        call bk_box             ; the new box (NZ: not shown)
        jp nz,bkt_none
        ld a,(bk_dx+1)          ; drawn as it is now: nothing to do
        inc a
        jr z,bkt_job
        ld hl,bk_dx
        ld de,bk_nx
        ld b,7
bkt2:
        ld a,(de)
        cp (hl)
        jr nz,bkt_job
        inc hl
        inc de
        djnz bkt2
        ld a,(st_one)           ; (F5x) maps 2-7: a solid's cell put into its cache asks the picture again (msx/
        or a                    ; mcell_far.asm; sd_mrq is the overlay's: map 1's words lie there)
        ret nz
        ld a,(sd_mrq)
        or a
        ret z
bkt_job:
        ld a,(ed_job)
        or a
        ret nz
        ld hl,st_edh            ; (FIX23) a solid's cell held by the last job's union (msx/far10.asm sd_meet): this
        or (hl)                 ; tick's job waits, the cell drawn first under the picture drawn (sd_mo); a tick at
        ld (hl),0               ; most each time (map 2's p_m2: a turret's cell waited 59 ticks, a job of the
        ret nz                  ; taker's under way at each of its 115 tries)
        call bk_union           ; NZ: too far from the old one: that one off first
        jr nz,bkt_off
        ld hl,(bk_ux)           ; (b4h: the flying drum's picture or job where its union is: it waits, the
        ld a,(bk_uw)            ; fixed code's df_meet, before bk_scroll may ask a V9938 build to park)
        ld b,a
        ld a,(bk_uh)
        ld e,a
        ld a,(bk_uy)
        call df_meet
        ret nz
        call bk_scroll          ; (the scroll's work first)
        ret nz
        ld a,(bk_jt)            ; (the job's ticks: the next picture as far ahead)
        cp 4
        jr c,bkj1
        ld a,3
bkj1:
        ld (bk_k),a
        xor a
        ld (bk_jt),a
        ld (bk_sl),a
        ld (bk_part),a
        ld (gn_part),a
        ld (vm_vp),a
        ld (vm_ov),a
        ld (vm_ej),a
        ld a,(bk_nf)            ; (a flashing picture's job: the latch drawn, F5's b3)
        and 2
        jr z,bkj2
        xor a
        if LAB != 98            ; (lab 98, never shipped: the latch kept, the flash at rest for checkframe)
        ld (tk_fl),a
        endif
bkj2:
        xor a
        ld (vm_rq),a
        ld a,(st_one)           ; (F5x: the cache's news shown by this job, maps 2-7)
        or a
        jr nz,bkj3
        ld (sd_mrq),a
bkj3:
        ld a,48
        ld (ed_job),a
        ret
bkt_tl:
        ld a,b
        call tk_load
        pop hl
        ret c                   ; (still loading)
        jp bkt1
bkt_none:                       ; no bike to show: its picture off, then the blocks free
        ld a,(bk_dx+1)
        inc a
        jr z,bkt_free
bkt_off:
        ld a,(ed_job)
        or a
        ret nz
        call bk_scroll
        ret nz
        xor a
        ld (gn_part),a
        ld (vm_vp),a
        ld (vm_ov),a
        call vm_omeet           ; (an over-object on its box: its end through the scratch, 49 on: the
        ld a,60                 ; union its box, no new one)
        jr nc,bkto1
        ld a,1
        ld (vm_ej),a
        ld a,49
bkto1:
        ld (ed_job),a
        xor a
        ld (vm_rq),a
        ret
bkt_free:
        xor a
        ld (BK_ANY),a
        call vm_class           ; (its object still in the slot, not shown: its home kept)
        ld a,(vm_cls)
        cp b
        ret z
        ld a,(bk_res)           ; (its home's slots freed while vm_cls still names its class: bk_slots
        or a                    ; finds the home by it)
        call nz,bk_free
        xor a
        ld (vm_cls),a
        ret

bk_scroll:                      ; NZ when the scroll has work to start first: on the vertical maps a row job
        ld a,(st_flags)         ; pending (F5a's a8, docs/F5_DESIGN.md 6.5); the V9958's ring lacks a column
        rrca
        jr nc,bksc_h
        ld a,(rj_on)
        or a
        jr z,bksc_h
        ld a,(vbl_count)        ; (F5's b4: a row job pending and the picture due, VM_DUE: the next row job
        ld hl,vm_tj             ; waits for its job, vm_rq: on the drop's rows the taker's picture stood 1 s
        sub (hl)                ; after his turn, b3b's gate m2s 71 s)
        cp VM_DUE
        jr c,bksc1
        ld a,(vbl_count)
        inc a
        ld (vm_rq),a
        jr bksc1
bksc_h:
        ld a,(is9958)           ; (the camera never waits for the ring: the bike's jobs one after another
        or a                    ; kept its columns from starting, test41's first build), the V9938's page
        jp nz,v58_need          ; copy waits to be issued (the camera waits for it) or is under way: its
        ld a,(b_state)          ; 25.6 KB take the VDP 150 ms, and a job started then drew where the bike
        cp 1                    ; had been 4-5 ticks before (test43's first build)
        jr z,bksc1
        cp 2
        jr nz,bksc0
        ld a,(cj_row)           ; F5's b3b (docs/F5_DESIGN.md 6.5): while the build's copy and column run
        cp CJ_END               ; (its bands, then its cells), a job whose picture has stood VM_DUE VBLs
        jr nc,bksc_c            ; runs between two of its bands (vdp_busy parks the build at a band's
        ld a,(vbl_count)        ; end, the job's end puts it back: bp_out), so that the picture never
        ld hl,vm_tj             ; stands still through a whole build (b3: up to 500 ms on map 2); the
        sub (hl)                ; build longer by that job's VDP time only. Its copy onto the page being
        cp VM_DUE               ; built (bj52) gives the bands already made the new picture, the bands to
        jr c,bksc1              ; come take it from the page shown
        ld a,1
        ld (bp_req),a
        ld (bp_in),a
        jr bksc0
bksc_c:
        ld a,(tk_x)             ; and, while the camera needs it soon (tk_x: within PACE_D px of the shown
        or a                    ; page's edge, msx/far2.asm x_cad_set), not even in a gap of its bands: a job
        jr nz,bksc1             ; there made the build late and held the camera 0.3 s (the Expert, test93)
        call vdp_busy
        rrca
        jr c,bksc1
bksc0:
        xor a
        ret
bksc1:
        or 1
        ret

bk_pic:                         ; HL -> the bk_pics entry of (bk_np, bk_nf): set, width, height, ax, ay
        ld a,(bk_np)
        dec a
        add a,a
        ld b,a
        ld a,(bk_nf)
        and 1                   ; (bit 1: the hit flash, F5's b3)
        add a,b
        ld l,a
        add a,a
        add a,a
        add a,l                 ; 5 a picture
        ld l,a
        ld h,0
        ld de,(vm_pics)         ; (its class's pictures' table)
        add hl,de
        ret

bk_box:                         ; HL -> the picture's entry: the new box from the slot (IX): Z shown, NZ not
        inc hl
        ld a,(hl)               ; its width,
        ld (bk_pw),a
        inc hl
        ld a,(hl)               ; height (the cache's lines at most),
        ld (bk_nh),a
        push hl
        ld hl,vm_ch
        cp (hl)
        pop hl
        jr z,bkb_h
        jp nc,bkb_no
bkb_h:
        xor a                   ; (the picture's lines above the box: the vertical maps' rows test)
        ld (vm_nvt),a
        inc hl
        ld c,(hl)               ; anchor x,
        inc hl
        ld b,(hl)               ; anchor y
        ld l,(ix+SL_Y)          ; its line: y - WORLD_Y0 - ay, within the play field's lines (in the air,
        ld h,(ix+SL_Y+1)        ; bk_k ticks of its speed ahead, as x)
        ld a,(ix+SL_AIR)
        or a
        ld a,(ix+SL_VY+1)
        call nz,bk_ahead
        ld de,-WORLD_Y0
        add hl,de
        ld a,l
        sub b
        ld l,a
        ld a,h
        sbc a,0
        ld h,a                  ; (HL: its map line)
        ld a,(st_flags)
        rrca
        jp c,bkb_v
        ld a,h
        or a
        jp nz,bkb_no
        ld a,l
        cp VIEW_Y
        jp c,bkb_no
        ld (bk_ny),a
        ld b,a
        ld a,(bk_nh)
        add a,b
        jp c,bkb_no
        cp VIEW_Y+PLAY_H+1
        jp nc,bkb_no
bkb_x:
        ld l,(ix+SL_X)          ; its map x: x - WORLD_X0 - ax, where it will be when the picture shows:
        ld h,(ix+SL_X+1)        ; bk_k ticks (the last job's) of its speed ahead (test42 drew it where it
        ld a,(ix+SL_VX+1)       ; had been: 18-30 px behind)
        call bk_ahead
        ld de,-WORLD_X0
        add hl,de
        ld b,0
        or a
        sbc hl,bc
        ld (bk_px),hl
        call bk_range           ; the part shown: from max(its left, the range's) ...
        ld (bk_rr),de
        ld de,(bk_px)
        call bk_max
        ld (bk_vl),hl
        res 0,l                 ; (the box: that, even)
        ld (bk_nx),hl
        ld hl,(bk_px)           ; ... to min(its right, the range's)
        ld a,(bk_pw)
        ld e,a
        ld d,0
        add hl,de
        ld de,(bk_rr)
        call bk_min
        ld de,(bk_vl)
        or a
        sbc hl,de
        jr c,bkb_no
        jr z,bkb_no
        ld a,h
        or a
        jr nz,bkb_no
        ld a,l
        ld (bk_vw),a
        add hl,de               ; the box's right: the part's, rounded up to even
        inc hl
        res 0,l
        ld de,(bk_nx)
        or a
        sbc hl,de
        ld a,h
        or a
        jr nz,bkb_no
        ld a,(vm_cw)            ; (the cache's width at most)
        cp l
        jr c,bkb_no
        ld a,l
        ld (bk_nw),a
        xor a
        ret
bkb_no:
        or 1
        ret
bkb_v:                          ; the vertical maps: the picture's lines (HL: its top's map line) cut to the
        ld (bk_ptr),hl          ; rows the ring holds, dr0-dr1 (F5a's a8, docs/F5_DESIGN.md 6.4: the box may
        ld a,(dr0)              ; go past the view and across the ring's seam): the box's top (its page
        call vm_row16           ; line: the map line's low byte), its height, the picture's lines above it
        ld de,(bk_ptr)          ; (vm_nvt). bk_ptr and bk_v are bk_load's, free here
        or a
        sbc hl,de               ; HL = the rows' first line - the picture's top
        jr c,bkbv1              ; (the picture's top within the rows)
        ld a,h
        or a
        jr nz,bkb_no
        ld a,l
        ld (vm_nvt),a           ; (its lines above the rows: cut)
        add hl,de               ; (the box's top: the rows' first line)
        jr bkbv2
bkbv1:
        ex de,hl                ; (the box's top: the picture's)
bkbv2:
        ld (bk_v),hl
        ld a,(dr1)              ; its height: the picture's lines from the box's top (nh - vt), at most
        inc a                   ; to the rows' end (16 (dr1 + 1))
        call vm_row16
        ld de,(bk_v)
        or a
        sbc hl,de
        jr c,bkb_no
        jr z,bkb_no
        ld a,(vm_nvt)           ; (B: C holds the anchor x for bkb_x)
        ld b,a
        ld a,(bk_nh)
        sub b
        jr c,bkb_no
        jr z,bkb_no
        inc h
        dec h
        jr nz,bkbv4             ; (256 lines or more to the rows' end)
        cp l
        jr c,bkbv4
        ld a,l
bkbv4:
        ld (bk_nh),a
        ld a,(bk_v)
        ld (bk_ny),a
        jp bkb_x
vm_row16:                       ; HL = 16 A
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ret
bk_ahead:                       ; HL += A (signed px a tick) x bk_k; BC kept
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld a,(bk_k)
        or a
        ret z
bka1:
        add hl,de
        dec a
        jr nz,bka1
        ret
bk_max:                         ; HL = max(HL, DE), unsigned
        or a
        sbc hl,de
        add hl,de
        ret nc
        ex de,hl
        ret
bk_min:                         ; HL = min(HL, DE), unsigned
        or a
        sbc hl,de
        add hl,de
        ret c
        ex de,hl
        ret

bk_range:                       ; HL = the left, DE = the right (exclusive): the map x the page shown holds
        ld a,(is9958)
        or a
        jr z,bkr38
        ld a,(col_lo)           ; V9958: its drawn columns
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,(col_hi)
        inc a
        ld e,a
        ld d,0
        ex de,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ex de,hl
        ret
bkr38:
        ld hl,(d_base)          ; V9938: the page shown
        ld de,256
        ex de,hl
        add hl,de
        ex de,hl
        ret

bk_union:                       ; the union of the box drawn (if any) and the new one: NZ when over the
                                ; scratch (BK_UW x BK_UH)
        ld hl,(bk_nx)
        ld (bk_ux),hl
        ld a,(bk_ny)
        ld (bk_uy),a
        ld a,(bk_nw)
        ld (bk_uw),a
        ld a,(bk_nh)
        ld (bk_uh),a
        ld a,(bk_dx+1)
        inc a
        ret z
        ld hl,(bk_dx)           ; left: the lesser
        ld de,(bk_nx)
        ld a,h
        cp d
        jr nz,bku1
        ld a,l
        cp e
bku1:
        jr c,bku2
        ex de,hl
bku2:
        ld (bk_ux),hl
        ld hl,(bk_dx)           ; right: the greater
        ld a,(bk_dw)
        ld e,a
        ld d,0
        add hl,de
        push hl
        ld hl,(bk_nx)
        ld a,(bk_nw)
        ld e,a
        add hl,de
        pop de
        ld a,h
        cp d
        jr nz,bku3
        ld a,l
        cp e
bku3:
        jr nc,bku4
        ex de,hl
bku4:
        ld de,(bk_ux)
        or a
        sbc hl,de
        ld a,h
        or a
        ret nz
        ld a,l
        cp BK_UW+1
        jr nc,bku_no
        ld (bk_uw),a
        call vm_ybase           ; top: the lesser; bottom: the greater, from the first line of the rows
        ld a,(bk_dy)            ; the ring holds (C; 0 on the maps of one page): the vertical maps' page
        sub c                   ; lines go round at the ring's seam (F5a's a8)
        ld b,a
        ld a,(bk_ny)
        sub c
        ld d,a
        cp b
        jr c,bku5
        ld a,b
bku5:
        ld e,a                  ; E = the top
        add a,c
        ld (bk_uy),a
        ld a,(bk_dh)            ; (their last lines: at most 255 from C)
        dec a
        add a,b
        ld b,a
        ld a,(bk_nh)
        dec a
        add a,d
        cp b
        jr nc,bku6
        ld a,b
bku6:
        sub e
        cp BK_UH
        jr nc,bku_no
        inc a
        ld (bk_uh),a
        xor a
        ret
bku_no:
        or 1
        ret

; --- the tile cache's blocks: the home's three rectangles of slots 16 r + c (the home record's HM_SLOTS: the band's
; rows on the vertical maps, the cache's, the scratch's; slot 255 is none)
bk_hold:
        ld a,1
        ld (bk_res),a
        ld c,2                  ; (2: held, msx/tiles.asm's clock passes it)
        jr bk_slots
bk_free:
        xor a
        ld (bk_res),a
        ld c,0                  ; (0: free)
bk_slots:                       ; C = each slot's reference value; their tiles no longer held
        push bc
        call vm_hrec            ; HL -> the home's record
        pop bc
        ld de,HM_SLOTS
        add hl,de
        ld b,3
bks0:
        push bc
        ld a,(hl)               ; its first row (FFh: none), last row, first column, last column
        inc hl
        ld d,(hl)
        inc hl
        ld e,(hl)
        inc hl
        ld b,(hl)
        inc hl
        push hl
        cp 0FFh
        jr z,bks4
        ld h,a                  ; H = the row
bks1:
        ld l,e                  ; L = the column
bks2:
        push bc
        push de
        push hl
        ld a,h
        add a,a
        add a,a
        add a,a
        add a,a
        add a,l
        call bk_slot
        pop hl
        pop de
        pop bc
        ld a,l
        inc l
        cp b
        jr nz,bks2
        ld a,h
        inc h
        cp d
        jr nz,bks1
bks4:
        pop hl
        pop bc
        djnz bks0
        ret
bk_slot:                        ; A = a slot, C = its reference value: tc_tile[slot] FFFFh, tc_slot[its tile] FFh
        cp TC_SLOTS
        ret nc
        ld l,a
        ld h,0
        ld de,tc_ref
        add hl,de
        ld (hl),c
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
        ret z
        ld hl,tc_slot
        add hl,de
        ld (hl),0FFh
        ret

; --- a set's slabs into the bands (A = 2 x set + facing; the CPU, the VDP's job free; IX kept)
bk_seta:                        ; A = 2 x set + facing: its bank at 8000h, IY -> its table there (6 bytes,
        ld hl,vm_one            ; then BK_SLAB a slab: tools/msxbike.py); its class's blob's first bank (the
        bit 0,(hl)              ; motorcycle's bk_b: stage 1's BIKE or maps 2-7's BK27, msx/far4.asm x_map_set)
        jr nz,bks_1
        push de                 ; (R12: three set-facings a bank; bike_tab.inc bk_dir, 3 bytes a set and
        ld e,a                  ; facing: its bank from the blob's first, its table's offset in it; A, HL
        add a,a                 ; spent, DE kept)
        add a,e
        ld e,a
        ld d,0
        ld hl,bk_dir
        add hl,de
        ld a,(vm_bk)
        add a,(hl)
        call map8
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld iy,08000h
        add iy,de
        pop de
        ret
bks_1:                          ; (one facing stored, the taker: the set's own bank, the facing's table at
        srl a                   ; 8000h or 8200h: tools/msxtaker.py)
        push af
        ld hl,vm_bk
        add a,(hl)
        call map8
        ld iy,08000h
        pop af
        ret nc
        ld iy,08200h
        ret
bk_load:
        ld (bk_set),a
        if V9K                  ; (m2a) the V9990 edition, maps 2-7 (ms_set bit 0): no V9958 band to load (BK27 a stub
        ld a,(ms_set)           ; there): the set is the band's at once, bk_tick's state and jobs as before (msx/v9k/
        rrca                    ; v9r.asm draws it). Map 1's BIKE loads as before: its time in the tick is map 1's
        ret c                   ; (ED-209's arrival waits for the motorcycle's jobs, msx/ed209.asm et_w0)
        endif
        xor a                   ; (its pixels as stored; F5's one-facing classes load the other facing
        if LAB == 96            ; mirrored: ld_mir)
        ld a,(st_one)           ; (lab 96, never shipped: every set loaded mirrored in maps 2-7, its band
        cpl                     ; checked against the model, tools/ldmir_check.py)
        and 1
        endif
        ld (vm_mir),a
        ld a,(bk_set)
        call bk_seta            ; (its bytes from its offset)
        ld l,(iy+1)
        ld h,(iy+2)
        ld de,08000h
        add hl,de
        ld (bk_ptr),hl
        ld b,(iy+5)
        ld a,(vm_one)           ; (one facing stored, the taker: the facing's table loads its first L slabs,
        and 1                   ; the first K of them mirrored, the bubble's plain; its other entries share
        jr z,bkl0               ; those slabs: tools/msxtaker.py)
        ld b,(iy+4)
        ld a,(iy+3)
        ld (vm_mir),a
bkl0:
        ld de,6
        add iy,de               ; IY -> its first slab: x, y (word), width, height, first row, picture, column
bkl1:
        push bc
        ld l,(iy+1)             ; its VRAM line: its y (tools/msxbike.py: under 32) in the home's band (vm_by:
        ld h,(iy+2)             ; page 0's line 0 on the maps of one page, page 2's 640 on the vertical maps)
        ld de,(vm_by)
        add hl,de
        ld (bk_v),hl
        ld b,(iy+4)             ; its rows, a line apart
bkl2:
        push bc
        ld hl,(bk_v)            ; A = A16-A14 (the line / 128), HL = A13-A0 ((the line mod 128) x 128 + x / 2)
        ld a,l
        rla
        ld a,h
        rla
        and 7
        push af
        ld a,l
        and 127
        srl a
        ld h,a
        ld a,l
        rrca
        and 128
        ld l,a
        ld a,(iy+0)
        srl a
        or l
        ld l,a
        pop af
        call vram_ati
        ld hl,(bk_v)
        inc hl
        ld (bk_v),hl
        ld hl,(bk_ptr)
        ld a,(iy+3)
        srl a
        ld b,a
        ld c,VDP_DATA
        ld a,(vm_mir)
        or a
        jr nz,bkl3
        call outi_b
        jr bkl4
bkl3:
        call ld_mir
bkl4:
        ld (bk_ptr),hl
        pop bc
        djnz bkl2
        ld de,BK_SLAB
        add iy,de
        ld a,(vm_one)           ; (the taker: his mirrored slabs counted down)
        and 1
        jr z,bkl5
        ld hl,vm_mir
        ld a,(hl)
        or a
        jr z,bkl5
        dec (hl)
bkl5:
        pop bc
        djnz bkl1
        ret

; --- (F5's b2) a one-facing class's set loaded a few slabs a tick (the taker's live set is 5 KB: at once it
; took a tick of 6 VBLs on the MSX2, mirrored): TK_LN slabs a call, its state in tk_lset, tk_lsl, tk_lptr
; and vm_mir (the mirrored slabs left), bk_set the set only once it is whole. A = 2 x set + facing; carry:
; not yet whole (bk_tick draws nothing meanwhile: the band holds parts of two sets)
TK_LN:     equ 8                ; (F5's b4: 5 took his turn 5 ticks)
tk_load:
        if V9K                  ; (m2a) the V9990 edition: no V9958 band (TK27 a stub there): the set whole at once
        ld (bk_set),a
        ld a,0FFh
        ld (tk_lset),a
        or a                    ; (NC: whole)
        ret
        endif
        ld hl,tk_lset
        cp (hl)
        jr z,tkl1
        ld (hl),a               ; (another set: from its first slab)
        call bk_seta
        ld a,(iy+3)
        ld (vm_mir),a
        ld l,(iy+1)
        ld h,(iy+2)
        ld de,08000h
        add hl,de
        ld (tk_lptr),hl
        xor a
        ld (tk_lsl),a
tkl1:
        ld a,(tk_lset)
        call bk_seta
        ld a,(tk_lsl)
        ld b,a
        ld a,(iy+4)
        sub b                   ; (its slabs left)
        ld c,a
        ld a,TK_LN
        cp c
        jr c,tkl2
        ld a,c
tkl2:
        push af
        add a,b
        ld (tk_lsl),a
        ld l,b                  ; IY -> slab B: 6 + BK_SLAB B
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,6
        add hl,de
        ex de,hl
        add iy,de
        ld hl,(tk_lptr)
        ld (bk_ptr),hl
        pop af
        or a
        ld b,a
        call nz,bkl1            ; (bk_load's loop: B slabs from IY, bytes from bk_ptr)
        ld hl,(bk_ptr)
        ld (tk_lptr),hl
        ld a,(tk_lset)          ; whole: the set's in the band
        call bk_seta
        ld a,(tk_lsl)
        cp (iy+4)
        ret c                   ; (slabs left: carry)
        ld a,(tk_lset)
        ld (bk_set),a
        ld a,0FFh
        ld (tk_lset),a
        or a
        ret

; --- the line loader (docs/F5_DESIGN.md 2.4, F5's a10): a slab's row written mirrored, its bytes from
; the last through ldtab (x_game_init's nibble swap, maps 2-7): the row's pixels in the other order. The
; VRAM address set (vram_ati); HL -> the row's first byte, B its bytes (1-255): HL past them on return
; (A, B, DE spent; C kept). 54 T a byte: well apart for the VDP
ld_mir:
        push hl
        ld e,b
        ld d,0
        add hl,de
        ex (sp),hl              ; (the row's end, returned)
        add hl,de
        dec hl
        ex de,hl                ; DE -> its last byte
        ld h,LDT_HI
lmr1:
        ld a,(de)
        dec de
        ld l,a
        ld a,(hl)
        if V9K == 0             ; (m2a: no V9958 write in the V9990 edition, msx2.md (c); unreachable there: bk_load)
        out (VDP_DATA),a
        endif
        djnz lmr1
        pop hl
        ret

; --- its job (A = ed_job - 48): 48 the page shown into the scratch where the union is not the old box
; (up to four strips; all of it when none was drawn); 49 the old box's clean background from the cache;
; 50 the new box's into the cache; 51 the picture's slabs (LMMM, TIMP; one a call); 52 onto the V9938's
; page being built; 53 onto the page shown; 54 drawn. 60-61 its end: the cache onto the pages; 62 none
; drawn. A call goes on with the next steps at once while they issue no command (another picture's
; slab, an empty strip, the V9958's page being built): the VDP waits for the feeder less.
x_bk_feed:
        if RBV
        ld a,(ed_job)           ; (F10f4c4) the robots' job (map 5) started in the fight's set-up (RJ_SU: cut to the page
        cp RB_JOB               ; shown, msx/rbjob.inc sb_hc) while the band's cells go (ex_job 20): feed_step's calls to
        jr nz,xbk0              ; the band's next cell (msx/boss5.asm b5_tile, through bb_call as msx/ed209.asm x_ed_feed
        ld a,(RJ_SU)            ; calls it; bb_call maps FAR back and returns to x_ed_feed's caller), unless the job waits
        or a                    ; for a tile load (RJ_WT, feed_step's); the pump's calls, which the band's step declines,
        jr z,xbk0               ; to the robots. The set-up keeps its pace; the band and the job never meet. (In FAR5:
        ld a,(RJ_WT)            ; FAR, x_ed_feed's bank, has 10 bytes free)
        or a
        jr nz,xbk0
        ld a,(ex_job)
        cp 20
        jr nz,xbk0
        pop hl                  ; (x_ed_feed's caller's return: the pump's is pmp_fed)
        push hl
        ld de,pmp_fed
        or a
        sbc hl,de
        jr z,xbk0
        ld a,20
        ld hl,vb_feed
        jp bb_call
xbk0:
        ld a,(ed_job)           ; (A: the job's step, as x_ed_feed left it)
        sub 48
        endif
        ld hl,bp_req            ; (its first command: the build parked by now, or not to be: F5's b3b)
        ld (hl),0
        call bk_step
bkf1:
        call vdp_busy           ; (a command issued: the next step at the next call)
        rrca
        jr nc,bkf2
        ld a,(bp_in)            ; (but inside a page build its commands one after another, the VDP never
        or a                    ; idle in it: the build longer by the job's VDP time only, F5's b3b)
        jr nz,bkf3
        ret
bkf3:                           ; (b6k) on maps 2-7 no more: it took about a tenth of the Z80's time at map 2's
        ld a,(st_map)           ; hostage pair on the V9938; the next feed_step or pump issues the next step, the
        cp 2                    ; build parked till the job's end as before. Map 1 keeps it: its bike's jobs
        ret nc                  ; without it held the camera 22 passes more in its first 20 s
bkf4:
        call vdp_busy
        rrca
        jr nc,bkf2
        ld a,(bp_in)
        or a
        jr nz,bkf4
        ret
bkf2:
        ld a,(ed_job)
        sub 48
        ret c
        if RBV
        cp RB_JOB-48            ; (F10f4c3) the robots' job (map 5): a step that declined in the pump (a tile to load,
        jr c,bkf5               ; msx/rbjob.inc sbs_tile) is not called again at once: it issued nothing and would
        ld hl,RJ_WT             ; decline again for ever (f10f4c3.md 1: the HB-F1XDJ's m5j stopped at 72.6 s in this
        bit 0,(hl)              ; loop); feed_step's call loads the tile
        ret nz
bkf5:
        endif
        call bk_step
        jr bkf1
bks_df:
        sub 16
        jp df_step
bk_step:
        cp 16                   ; (b4h: 64 on, the flying drum's job: msx/drumvdp.asm)
        jr nc,bks_df
        or a
        jp z,bj48
        dec a
        jp z,bj49
        dec a
        jp z,bj50
        dec a
        jp z,bj51
        dec a
        jp z,bj52
        dec a
        jp z,bj53
        dec a
        jp z,bj54
        dec a
        jp z,bj55
        dec a
        jp z,bj56
        sub 4
        jp z,bj60
        dec a
        jp z,bj61
        dec a
        jp z,bj62
        xor a
        ld (ed_job),a
        ret

bk_ucopy:                       ; gc_* for the union and the scratch; A = the direction, C = the page
        ld (gc_dir),a
        ld a,c
        ld (gc_pg),a
        ld hl,(bk_ux)
        ld (gc_x),hl
        ld a,(bk_uy)
        ld (gc_y),a
        ld a,(bk_uw)
        ld (gc_w),a
        ld a,(bk_uh)
        ld (gc_h),a
        ld a,BK_SX
        ld (gc_ox),a
        ld hl,BK_SY
        ld (gc_oy),hl
        ret
bk_dcopy:                       ; gc_* for the box drawn and the cache, onto page C
        xor a
        ld (gc_dir),a
        ld a,c
        ld (gc_pg),a
        ld hl,(bk_dx)
        ld (gc_x),hl
        ld a,(bk_dy)
        ld (gc_y),a
        ld a,(bk_dw)
        ld (gc_w),a
        ld a,(bk_dh)
        ld (gc_h),a
        ld a,(vm_cx)            ; (the home's cache, from its origin)
        ld (gc_ox),a
        ld hl,(vm_cy)
        ld a,(vm_org)
        ld e,a
        ld d,0
        add hl,de
        ld (gc_oy),hl
        ret

bj48:                           ; the union's background from the page shown into the scratch, but the
        ld a,(bk_dx+1)          ; old box's (from the cache: 49): the strips left, right, above and below
        inc a                   ; it; all of the union when none was drawn
        jr nz,bj48s
        ld a,1
        ld c,0
        call bk_ucopy
        call vm_copy
        ret nc                  ; (its second part next: this step again)
        jr bj48e
bj48s:
        ld a,(bk_part)
        cp 4
        jr nc,bj48e
        call bk_strip
        jr z,bj48n              ; (empty)
        call vm_copy
        ret nc
bj48n:
        ld hl,bk_part
        inc (hl)
        ret
bj48e:
        xor a
        ld (bk_part),a
        ld a,55                 ; (the over-objects' pictures out of the scratch next)
        ld (ed_job),a
        ret
bk_strip:                       ; strip bk_part of the union less the old box: gc_* (from the page shown
        ld a,1                  ; into the scratch) and NZ, or Z when empty
        ld (gc_dir),a
        xor a
        ld (gc_pg),a
        ld a,(bk_part)
        or a
        jr z,bks_l
        dec a
        jr z,bks_r
        dec a
        jr z,bks_t
        ld a,(bk_dy)            ; below: x dx, width dw, line dy + dh, height uy + uh - (dy + dh)
        ld b,a
        ld a,(bk_dh)
        add a,b
        ld b,a
        ld a,(bk_uy)
        ld c,a
        ld a,(bk_uh)
        add a,c
        sub b
        ret z
        ld c,a
        jr bks_m
bks_t:                          ; above: x dx, width dw, line uy, height dy - uy
        ld a,(bk_uy)
        ld b,a
        ld a,(bk_dy)
        sub b
        ret z
        ld c,a
bks_m:
        ld hl,(bk_dx)
        ld a,(bk_dw)
        jr bks_s
bks_l:                          ; left: x ux, width dx - ux, line uy, height uh
        ld hl,(bk_dx)
        ld de,(bk_ux)
        or a
        sbc hl,de
        ret z
        ld a,l
        ex de,hl
        jr bks_f
bks_r:                          ; right: x dx + dw, width ux + uw - (dx + dw), line uy, height uh
        ld hl,(bk_dx)
        ld a,(bk_dw)
        ld e,a
        ld d,0
        add hl,de
        push hl
        ld hl,(bk_ux)
        ld a,(bk_uw)
        ld e,a
        add hl,de
        pop de
        or a
        sbc hl,de
        ret z
        ld a,l
        ex de,hl
bks_f:
        push af
        ld a,(bk_uy)
        ld b,a
        ld a,(bk_uh)
        ld c,a
        pop af
bks_s:                          ; HL = its map x, A its width, B its line, C its height
        ld (gc_x),hl
        ld (gc_w),a
        ld a,b
        ld (gc_y),a
        ld a,c
        ld (gc_h),a
        ld de,(bk_ux)           ; the scratch's place: BK_SX + x - ux, BK_SY + line - uy
        or a
        sbc hl,de
        ld a,l
        add a,BK_SX
        ld (gc_ox),a
        ld a,(bk_uy)
        ld c,a
        ld a,b
        sub c
        ld l,a
        ld h,0
        ld de,BK_SY
        add hl,de
        ld (gc_oy),hl
        or 1
        ret
bj49:                           ; the old box's clean background from the cache over the scratch
        ld a,50
        ld (ed_job),a
        ld a,(bk_dx+1)
        inc a
        ret z                   ; (none drawn)
        ld hl,(vm_cy)           ; SY = the home's cache's line + its origin (vm_org)
        ld a,(vm_org)
        ld e,a
        ld d,0
        add hl,de
        push hl
        ld hl,(bk_dx)           ; DX = BK_SX + its x - the union's
        ld de,(bk_ux)
        or a
        sbc hl,de
        ld a,l
        add a,BK_SX
        ld e,a
        ld a,(bk_uy)            ; DY = BK_SY + its line - the union's
        ld b,a
        ld a,(bk_dy)
        sub b
        ld l,a
        ld h,0
        ld bc,BK_SY
        add hl,bc
        ex de,hl                ; DE = DY, L = DX
        ld a,(bk_dw)
        ld c,a
        ld a,(bk_dh)
        ld b,a
        ld a,(vm_cx)
        ld h,a
        ld a,l
        jr bk_hmmm              ; (SX the cache's x, SY on the stack; DX A, DY DE; NX C, NY B)
bj50:                           ; the new box's clean background from the scratch into the cache
        ld a,(vm_ej)
        or a
        jr z,bj50a
        ld a,56                 ; (an end through the scratch: no new box, no slabs)
        ld (ed_job),a
        ret
bj50a:
        ld a,51
        ld (ed_job),a
        call bk_srng            ; (the new picture's entries: bk_sl, bk_part)
        ld hl,(bk_nx)           ; SX = BK_SX + its x - the union's
        ld de,(bk_ux)
        or a
        sbc hl,de
        ld a,l
        add a,BK_SX
        ld h,a                  ; (H = SX)
        ld a,(bk_uy)
        ld b,a
        ld a,(bk_ny)
        sub b
        ld e,a
        ld d,0
        push hl
        ld hl,BK_SY
        add hl,de
        ex (sp),hl              ; (SY on the stack, H = SX)
        ld de,(vm_cy)           ; DX, DY: the home's cache (its origin 0 from now)
        ld a,(bk_nw)
        ld c,a
        ld a,(bk_nh)
        ld b,a
        ld a,(vm_cx)
bk_hmmm:                        ; HMMM: SX H, SY on the stack, DX A, DY DE, NX C, NY B
        ld (cmd_p+4),a
        xor a
        ld (cmd_p+1),a
        ld (cmd_p+5),a
        ld (cmd_p+9),a
        ld (cmd_p+11),a
        ld (cmd_p+12),a
        ld (cmd_p+13),a
        ld a,h
        ld (cmd_p),a
        pop hl
        ld (cmd_p+2),hl
        ld (cmd_p+6),de
        ld a,c
        ld (cmd_p+8),a
        ld a,b
        ld (cmd_p+10),a
        ld a,0D0h
        ld (cmd_p+14),a
        ld hl,cmd_p
        jp vdp_cmd_go

bj51:                           ; the next slab of the new picture (LMMM, TIMP), clipped to the part shown
        ld a,(bk_sl)            ; (its entries only: bk_sl to bk_part, bk_srng's; F5's b3)
        ld hl,bk_part
        cp (hl)
        jp nc,bj51_end
        ld a,(bk_set)
        call bk_seta
        ld a,(bk_sl)
        inc a
        ld (bk_sl),a
        dec a
        ld l,a                  ; IY -> slab A: 6 + BK_SLAB A (16 bits: the taker's tables pass 31 slabs,
        ld h,0                  ; F5's b2)
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,6
        add hl,de
        ex de,hl
        add iy,de
        ld a,(iy+6)             ; (another picture's slab: none to draw; bit 7: a composite's bubble entry,
        and 07Fh                ; F5's b3)
        ld hl,bk_np
        cp (hl)
        ret nz
        ld hl,(bk_vl)           ; its columns c0 to c0 + w against the part shown, v0 = vl - px to v0 + vw:
        ld de,(bk_px)           ; from s = max(c0, v0) to min(c0 + w, v0 + vw)
        or a
        sbc hl,de
        ld a,(iy+7)
        cp l
        jr nc,bj51a
        ld a,l
bj51a:
        ld c,a                  ; C = s
        ld a,(bk_vw)
        add a,l
        ld b,a
        ld a,(iy+7)
        add a,(iy+3)
        cp b
        jr c,bj51b
        ld a,b
bj51b:
        sub c
        ret c                   ; (none of it shown)
        ret z
        ld (cmd_p+8),a          ; NX
        ld a,c                  ; SX = the slab's x + s - c0
        sub (iy+7)
        add a,(iy+0)
        ld (cmd_p),a
        ld a,(st_flags)         ; (the maps of one page: the box is the picture's lines, as before a8)
        rrca
        jr nc,bj51p
        ld a,(vm_nvt)           ; its rows within the box (the rows test's cut vt, F5a's a8): from
        ld b,a                  ; s' = max(r0, vt) to min(r0 + h, vt + nh)
        ld a,(iy+5)
        cp b
        jr nc,bj51c
        ld a,b
bj51c:
        ld e,a                  ; E = s'
        ld a,(bk_nh)
        add a,b
        ld d,a                  ; D = vt + nh
        ld a,(iy+5)
        add a,(iy+4)
        cp d
        jr c,bj51d
        ld a,d
bj51d:
        sub e
        ret c                   ; (none of its rows in the box)
        ret z
        ld (cmd_p+10),a         ; NY
        ld a,e
        sub (iy+5)
        ld l,a                  ; SY = the home's band (vm_by) + the slab's y + s' - r0
        ld h,0
        ld a,(iy+1)
        add a,l
        ld l,a
        ld a,(iy+2)
        adc a,h
        ld h,a
        push de
        ld de,(vm_by)
        add hl,de
        ld (cmd_p+2),hl
        pop de
        ld a,e                  ; (its row in the box: s' - vt)
        sub b
        ld e,a
        ld l,c                  ; DX = BK_SX + px + s - ux
        ld h,0
        push de
        ld de,(bk_px)
        add hl,de
        ld de,(bk_ux)
        or a
        sbc hl,de
        pop de
        ld a,l
        add a,BK_SX
        ld (cmd_p+4),a
        ld a,(bk_uy)            ; DY = BK_SY + the box's line - the union's + s' - vt
        ld b,a
        ld a,(bk_ny)
        sub b
        add a,e
        jr bj51q
bj51p:
        ld l,(iy+1)             ; SY = the slab's y (page 0's lines 0-31)
        ld h,(iy+2)
        ld (cmd_p+2),hl
        ld l,c                  ; DX = BK_SX + px + s - ux
        ld h,0
        ld de,(bk_px)
        add hl,de
        ld de,(bk_ux)
        or a
        sbc hl,de
        ld a,l
        add a,BK_SX
        ld (cmd_p+4),a
        ld a,(iy+4)             ; NY = its height
        ld (cmd_p+10),a
        ld a,(bk_uy)            ; DY = BK_SY + the picture's line - the union's + the slab's first row
        ld b,a
        ld a,(bk_ny)
        sub b
        add a,(iy+5)
bj51q:
        ld l,a
        ld h,0
        ld de,BK_SY
        add hl,de
        ld (cmd_p+6),hl
        xor a
        ld (cmd_p+1),a
        ld (cmd_p+5),a
        ld (cmd_p+9),a
        ld (cmd_p+11),a
        ld (cmd_p+12),a
        ld (cmd_p+13),a
        ld b,098h               ; LMMM, TIMP; flashing (bk_nf bit 1; a composite's bubble entry excepted, bit
        ld a,(bk_nf)            ; 7 of its picture: the hostage's bubble does not flash with him) TNOT, then
        and 2                   ; the same slab again TOR: every pixel of it 15, the hits' green, as ED-209's
        jr z,bj51o              ; (msx/ed209.asm ej_op; F5's b3). vm_vp, vm_copy's part, is 0 in step 51
        bit 7,(iy+6)
        jr nz,bj51o
        ld hl,vm_vp
        ld a,(hl)
        xor 1
        ld (hl),a
        ld b,09Ah               ; (its second pass: TOR)
        jr z,bj51o
        ld b,09Ch               ; (its first: TNOT, and this slab again)
        ld hl,bk_sl
        dec (hl)
bj51o:
        ld a,b
        ld (cmd_p+14),a
        ld hl,cmd_p
        jp vdp_cmd_go
bj51_end:
        xor a                   ; (step 48's strip again)
        ld (bk_part),a
        ld a,56                 ; (the over-objects' pictures back over it next)
        ld (ed_job),a
        ret
bk_srng:                        ; (F5's b3) the new picture's entries in its set's table: bk_sl its first, bk_part
        if V9K                  ; (m2a) the V9990 edition, maps 2-7 (ms_set bit 0): no table (BK27, TK27 stubs), no
        ld a,(ms_set)           ; entries: bj51 draws none. Map 1's (BIKE) as before, its jobs' count map 1's
        rrca
        jr nc,bsr_1
        xor a
        ld (bk_sl),a
        ld (bk_part),a
        ret
bsr_1:
        endif
        ld a,(bk_set)           ; one past its last (both N when it has none). bj51 drew from entry 0 and passed
        call bk_seta            ; every other picture's, a feeder call each (the taker's table: 44 entries, 4-6 a
        ld b,(iy+5)             ; picture's: 41 calls of about 800 T a job). Step 48 is over: bk_part is free
        push iy
        pop hl
        ld de,12                ; (entry 0's picture: 6 + 6)
        add hl,de
        ld de,BK_SLAB
        ld c,0
        ld a,0FFh
        ld (bk_sl),a
        xor a
        ld (bk_part),a
        or b
        jr z,bsr3
bsr1:
        ld a,(hl)               ; (bit 7: a composite's bubble entry)
        and 07Fh
        push hl
        ld hl,bk_np
        cp (hl)
        pop hl
        jr nz,bsr2
        ld a,(bk_sl)
        inc a
        jr nz,bsr1a
        ld a,c
        ld (bk_sl),a
bsr1a:
        ld a,c
        inc a
        ld (bk_part),a
bsr2:
        add hl,de
        inc c
        djnz bsr1
bsr3:
        ld a,(bk_sl)            ; (none: from the end)
        inc a
        ret nz
        ld a,c
        ld (bk_sl),a
        ld (bk_part),a
        ret
bj52:                           ; the scratch onto the page being built (the V9938's, its copy made)
        ld a,(bk_uh)
        ld c,a
        ld a,(bk_uy)
        call bp_skip            ; (none when the build is parked before the union's lines: its bands to
        jr c,bj52s              ; come copy them from the page shown, after 53)
        xor a
        ld c,1
        call bk_ucopy
        call vm_copy
        ret nc
bj52s:
        ld a,53
        ld (ed_job),a
        ret
bj53:                           ; then onto the page shown
        xor a
        ld c,0
        call bk_ucopy
        call vm_copy
        ret nc
        ld a,54
        ld (ed_job),a
        ret
bj54:                           ; (drawn: the box drawn is the new one, its background at the cache's top)
        ld a,(vm_ej)
        or a
        jr nz,bj62              ; (an end through the scratch: none drawn)
        ld hl,bk_nx
        ld de,bk_dx
        ld bc,7
        ldir
        ld hl,(bk_px)
        ld (bk_dpx),hl
        xor a
        ld (vm_org),a
        ld a,(vm_nvt)
        ld (vm_dvt),a
        ld a,1
        ld (BK_ANY),a
bj_next:                        ; the job's end: the next one at once if the bike has moved meanwhile (not
        xor a                   ; at its next tick: the picture lags the bike less)
        ld (ed_job),a
        call bp_out
        ld a,1
        ld (bk_feed),a
        push ix
        call bk_tick
        pop ix
        xor a
        ld (bk_feed),a
        ret
bj60:                           ; its end: the cache onto the page being built
        ld a,(bk_dh)
        ld c,a
        ld a,(bk_dy)
        call bp_skip            ; (as 52)
        jr c,bj60s
        ld c,1
        call bk_dcopy
        call vm_copy
        ret nc
bj60s:
        ld a,61
        ld (ed_job),a
        ret
bj61:                           ; then onto the page shown
        ld c,0
        call bk_dcopy
        call vm_copy
        ret nc
        ld a,62
        ld (ed_job),a
        ret
bj62:                           ; (none drawn)
        ld a,0FFh
        ld (bk_dx),a
        ld (bk_dx+1),a
        xor a
        ld (BK_ANY),a
        ld (vm_ej),a
        ld (vm_org),a
        ld (vm_dvt),a
        jp bj_next
bk_bandok:                      ; (F5's b4) C when the command in progress (last_cmd and the bands it has
        ld a,(last_cmd+13)      ; left: cmd_left) keeps off the slabs' band (vm_by, 48 lines): its SY's
        and 8                   ; and its DY's lines; an upward one (DIY) is not judged (NC)
        ret nz
        ld hl,(last_cmd+10)
        ld de,(cmd_left)
        add hl,de
        ld b,h
        ld c,l                  ; BC = its lines
        ld hl,(last_cmd+2)
        call bko_y
        ret nc
        ld hl,(last_cmd+6)
bko_y:                          ; HL = a line Y, BC its lines: C when [Y, Y + BC) misses [vm_by, vm_by + 48)
        ld de,(vm_by)
        push hl
        add hl,bc
        dec hl
        or a
        sbc hl,de               ; (its last line before the band: carry)
        pop hl
        ret c
        ld a,e
        add a,48
        ld e,a
        jr nc,bko1
        inc d
bko1:
        or a
        sbc hl,de               ; (Y at the band's end or past it: no carry)
        ccf
        ret
bp_skip:                        ; (F5's b3b) A = a rectangle's first page line, C its lines: C when a page
        ld e,a                  ; build is parked before them (its bands to come copy them; none across the
        ld a,(bp_pk)            ; vertical maps' seam): its copy onto the page being built not needed
        or a
        ret z
        ld a,e
        add a,c
        jr nc,bpk1
        jr nz,bpk_no
bpk1:
        ld a,(bp_sv+6)          ; (the build's last band: DY's line + NY, the next band's first line)
        ld hl,bp_sv+10
        add a,(hl)
        ld b,a
        ld a,e
        cp b
        ccf
        ret
bpk_no:
        or a
        ret
bp_out:                         ; (F5's b3b) a job's end, the VDP idle: its picture's time (vm_tj); a page
        ld a,(vbl_count)        ; build it ran inside goes on: its bands back, the next one issued
        ld (vm_tj),a
        ld hl,bp_in
        xor a
        ld (hl),a
        inc hl                  ; (bp_pk)
        or (hl)
        ret z
        ld a,(pv_due)           ; (cf2g) the job's last command over a box item D drew: repaired now, before
        and 010h                ; the build's bands come back into last_cmd, where x_pv_fix reads the command
        call nz,pv_fix_w        ; (map 2's taker: its picture left over a bullet, unrepaired, on the V9938)
        ld (hl),0
        ld hl,bp_sv
        ld de,last_cmd
        ld bc,19
        ldir
        jp vdp_busy             ; (idle, cmd_left nonzero: band_next, the band issued)

; --- the actor's class and home (F5a's a8, docs/F5_DESIGN.md 6.2 items 2-3, 6.3)
vm_class:                       ; IX -> a logic slot: B = its object's class (vm_ctab's index + 1; 0: the slot
        ld b,0                  ; free, or its type no class's); A, C, DE, HL spent
        ld a,(ix+0)
        or a
        ret z
        ld a,(ix+SL_TYPE)
        ld c,a
        ld hl,vm_ctab
        ld de,VC_LEN
vmc1:
        ld a,(hl)
        or a
        jr z,vmc2               ; (the table's end)
        inc b
        cp c
        ret z
        add hl,de
        jr vmc1
vmc2:
        ld b,a
        ret
vm_cent:                        ; HL -> the actor's class's entry (vm_cls 1 on); DE, A spent
        ld a,(vm_cls)
        ld hl,vm_ctab-VC_LEN
        ld de,VC_LEN
vce1:
        add hl,de
        dec a
        jr nz,vce1
        ret
vm_home:                        ; its class's sets' first bank (the value of its RAM byte, the map's set-up's),
        call vm_cent            ; pictures' table and reader into vm_bk, vm_pics, vm_rdr, its home's first
        inc hl                  ; HM_SLOTS bytes (st_flags bit 0: the vertical maps') into vm_cx .. vm_by
        ld e,(hl)               ; (VC_PICS)
        inc hl
        ld d,(hl)
        ld (vm_pics),de
        inc hl
        ld e,(hl)               ; (VC_BANK)
        inc hl
        ld d,(hl)
        ld a,(de)
        ld (vm_bk),a
        inc hl
        ld e,(hl)               ; (VC_PIC)
        inc hl
        ld d,(hl)
        ld (vm_rdr),de
        call vm_hrec
        ld de,vm_cx
        ld bc,HM_SLOTS
        ldir
        call vm_cent            ; (one facing stored: F5's b2)
        ld de,VC_ONE
        add hl,de
        ld a,(hl)
        ld (vm_one),a
        ld a,0FFh               ; (no set being loaded)
        ld (tk_lset),a
        xor a                   ; (no flash latched: F5's b3)
        ld (tk_fl),a
        ret
vm_hrec:                        ; HL -> the actor's home record (its class's, for the map's kind)
        call vm_cent
        ld de,VC_HOME
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld a,(st_flags)
        rrca
        ret nc
        ld de,HM_LEN
        add hl,de
        ret
vm_frame:                       ; IX -> the slot: its class's picture reader (bk_np, bk_nf; NC: none)
        ld hl,(vm_rdr)
        jp (hl)
bk_frame:                       ; the motorcycle's: its frame 1-5 and its facing
        ld a,(ix+SL_FRAME)
        dec a
        cp 5
        ret nc
        inc a
        ld (bk_np),a
        ld a,(ix+SL_FACE)
        and 1
        ld (bk_nf),a
        scf
        ret
tk_frame:                       ; the taker's (F5's b2): his frame (2 and 4 drawn as 1: the same pixels) and
        ld a,(ix+SL_FRAME)      ; his facing; the picture + 9 while his hostage's HELP bubble shows (the slot
        dec a                   ; H's en_land: msx/far6.asm ho_tick; never with the death's frames 8-9)
        cp 9
        ret nc
        ld e,a
        ld d,0
        ld hl,tk_fmap
        add hl,de
        ld e,(hl)
        cp 7
        jr nc,tkf1
        ld a,(h_on)
        or a
        jr z,tkf1
        ld a,(H_BLK+en_land-en_on)
        or a
        jr z,tkf1
        ld a,9
        add a,e
        ld e,a
tkf1:
        ld a,e
        ld (bk_np),a
        ld a,(ix+SL_FACE)       ; (F5's b3) a hit's flash: msx/far6.asm th_dmg latches it (tk_fl: his en_flash
        and 1                   ; would flash his hostage's sprites, drawn through his slot's draw block);
        ld e,a                  ; the next job draws it (bit 1 of bk_nf: the picture differs from the one
        ld a,(tk_fl)            ; drawn, a job comes) and clears the latch: drawn once, a job long
        or a
        jr z,tkf3
        set 1,e
tkf3:
        ld a,e
        ld (bk_nf),a
        scf
        ret
tk_fmap:                        ; his frames 1-9: their pictures (tools/msxtaker.py)
        db 1, 1, 3, 1, 5, 6, 7, 8, 9
        if M7_ON
kd_frame:                       ; (F12c4) $27's: his frame 1-7 (tools/msxkid.py --rom: pictures 1-7) and facing
        ld a,(ix+SL_FRAME)
        dec a
        cp 7
        ret nc
        inc a
        ld (bk_np),a
        ld a,(ix+SL_FACE)
        and 1
        ld (bk_nf),a
        scf
        ret
kd_bank:   db KD27_BANK        ; (tools/mkrom.py: the first bank of the blob KD27)
        include "kid_tab.inc"
        endif
vm_ybase:                       ; C = the first page line of the rows the ring holds (16 dr0's low byte) on the
        ld c,0                  ; vertical maps, 0 on the maps of one page
        ld a,(st_flags)
        rrca
        ret nc
        ld a,(dr0)
        add a,a
        add a,a
        add a,a
        add a,a
        ld c,a
        ret

; --- vm_copy (F5_DESIGN 6.2 item 5, 6.4 item 6): gn_copy split at the vertical maps' ring seam (page line
; 255 to 0): the lines to 255 first, then from line 0, the scratch's or the cache's side that many lines
; on (each part in two at the V9958's page edge: up to four HMMMs). NC: called again for the next part
vm_copy:
        ld a,(st_flags)
        rrca
        jp nc,gn_copy
        ld a,(gc_y)
        ld b,a
        ld a,(gc_h)
        add a,b
        jp nc,gn_copy           ; (within the page)
        jp z,gn_copy            ; (to line 255 exactly)
        ld c,a                  ; C = the lines past the seam
        ld a,(vm_vp)
        or a
        jr nz,vmcp2
        ld a,(gc_h)             ; part 1: from gc_y to line 255
        push af
        sub c
        ld (gc_h),a
        call gn_copy
        pop bc
        ld a,b
        ld (gc_h),a
        ret nc                  ; (its second x part to come)
        ld a,1
        ld (vm_vp),a
        or a                    ; (NC: the part past the seam next)
        ret
vmcp2:
        ld a,(gc_h)             ; part 2: line 0 on, C lines; the other side past part 1's lines
        sub c
        ld e,a
        ld d,0
        ld hl,(gc_oy)
        push hl
        add hl,de
        ld (gc_oy),hl
        ld a,(gc_y)
        push af
        xor a
        ld (gc_y),a
        ld a,(gc_h)
        push af
        ld a,c
        ld (gc_h),a
        call gn_copy
        pop bc
        ld a,b
        ld (gc_h),a
        pop bc
        ld a,b
        ld (gc_y),a
        pop hl
        ld (gc_oy),hl
        ret nc
        xor a
        ld (vm_vp),a
        scf
        ret

; --- the over-objects (F5_DESIGN 6.2 item 6): the grenades' two slots (msx/gren.asm) and the crates'
; explosion (msx/boom.asm) stay over a mover. Its job takes their pictures out of the scratch where they
; meet its union (step 55: each one's cache's part over it) before it captures its background, and after
; its slabs takes their caches' parts again from the scratch (what is under them now) and puts their
; pictures back over it (step 56). Their own jobs share ed_job: none runs between these steps.
bj55:
        ld a,(vm_ov)
        or a
        jr nz,bj55c
        call vm_oany            ; (none drawn: steps 55 and 56 pass at once)
        jr nz,bj55c
        ld a,12
        ld (vm_ov),a
        ld a,49
        ld (ed_job),a
        ret
bj55c:
        ld a,(vm_ov)
        cp 3
        jr nc,bj55e
        inc a
        ld (vm_ov),a
        dec a
        call vm_obj
        ret nc
        call vm_isect
        ret nc
        ld a,(vm_ov)
        dec a
        call vm_ocache          ; HMMM: its cache's part -> the scratch
        call vm_opos
        call vm_src
        call vm_spos
        call vm_dst
        ld a,0D0h
        jp vm_ocmd
bj55e:
        ld a,(vm_ov)            ; (12: none drawn, kept for 56)
        cp 12
        jr z,bj55f
        xor a
        ld (vm_ov),a
bj55f:
        ld a,49
        ld (ed_job),a
        ret
bj56:                           ; vm_ov: the object x 4 + its phase: 0 its cache's part from the scratch,
        ld a,(vm_ov)            ; 1 the grenade's mask (AND) or the explosion's picture (TIMP), 2 the
        cp 3*4                  ; grenade's colours (TIMP)
        jr nc,bj56e
        ld c,a
        and 3
        ld b,a                  ; B = the phase
        cp 3
        jr nc,bj56n
        ld a,c
        cp 2*4+2
        jr nc,bj56n
        rrca
        rrca
        and 3                   ; A = the object
        push bc
        call vm_obj
        call c,vm_isect
        pop bc
        jr nc,bj56n
        ld hl,vm_ov
        inc (hl)
        ld a,b
        or a
        jr nz,bj56p
        call vm_spos            ; phase 0: HMMM the scratch's part -> its cache
        call vm_src
        ld a,(vm_ov)
        rrca
        rrca
        and 3
        call vm_ocache
        call vm_opos
        call vm_dst
        ld a,0D0h
        jp vm_ocmd
bj56n:
        ld a,(vm_ov)
        and 0FCh
        add a,4
        ld (vm_ov),a
        ret
bj56e:
        xor a
        ld (vm_ov),a
        ld a,52
        ld (ed_job),a
        ret
bj56p:                          ; phase 1 or 2: its picture over the scratch
        ld a,(vm_ov)
        rrca
        rrca
        and 3
        cp 2
        jr z,bj56b
        ld a,(iy+5)             ; a grenade (IY: vm_obj's): its 16-px picture at its box's x + its offset
        ld hl,(vm_obx)
        ld e,a
        ld d,0
        add hl,de
        ld (vm_obx),hl
        ld de,(vm_ox)
        call bk_max             ; from max(the part's x, the picture's) ...
        push hl
        ld hl,(vm_obx)
        ld de,16
        add hl,de
        push hl
        ld hl,(vm_ox)
        ld a,(vm_ow)
        ld e,a
        ld d,0
        add hl,de
        pop de
        call bk_min             ; ... to min(their rights)
        pop de
        ld (vm_ox),de
        or a
        sbc hl,de
        ret c                   ; (none of the picture there: no command)
        ret z
        ld a,l
        ld (vm_ow),a
        ld a,(iy+4)             ; its picture's x: 32 f, its colours 16 on
        and 3
        rrca
        rrca
        rrca
        dec b
        ld c,091h               ; (phase 1: the mask, LMMM AND)
        jr z,bj56g
        add a,16
        ld c,098h               ; (phase 2: the colours, LMMM TIMP)
bj56g:
        ld d,a
        ld hl,GN_Y
        push bc
        call vm_opos
        call vm_src
        call vm_spos
        call vm_dst
        pop bc
        ld a,c
        jp vm_ocmd
bj56b:                          ; the explosion: its picture on the pages (bm_df) over the scratch, TIMP
        ld a,(ED_PH+9)
        ld b,a
        xor a
bj56c:
        dec b
        jr z,bj56d
        add a,BM_W
        jr bj56c
bj56d:
        ld d,a
        ld hl,BM_Y
        call vm_opos
        call vm_src
        call vm_spos
        call vm_dst
        ld a,098h
        jp vm_ocmd

vm_oany:                        ; NZ when a grenade's or the crates' explosion's picture is on the pages
        ld a,(gn_s+2)
        ld hl,gn_s+GS_LEN+2
        and (hl)
        inc a
        ret nz                  ; (a grenade's box drawn: its x not FFFFh)
        ld a,(ED_PH)
        or a
        jr nz,voa_no
        ld a,(ED_PH+9)          ; (bm_df)
        or a
        ret
voa_no:
        xor a
        ret
vm_omeet:                       ; (its picture taken off) the union := the box drawn: C when an over-object's
        ld hl,(bk_dx)           ; picture meets it
        ld (bk_ux),hl
        ld a,(bk_dy)
        ld (bk_uy),a
        ld a,(bk_dw)
        ld (bk_uw),a
        ld a,(bk_dh)
        ld (bk_uh),a
        xor a
vmm1:
        push af
        call vm_obj
        call c,vm_isect
        jr c,vmm2
        pop af
        inc a
        cp 3
        jr c,vmm1
        ret
vmm2:
        pop af
        scf
        ret
vm_obj:                         ; A = an over-object (0-1 the grenades' slots, 2 the crates' explosion): C when
        cp 2                    ; its picture is on the pages: HL its box's map x, A its page line, B its
        jr z,vmo_bm             ; width, C its height (IY -> its grenade slot)
        ld iy,gn_s
        or a
        jr z,vmo1
        ld iy,gn_s+GS_LEN
vmo1:
        ld a,(iy+2)
        inc a
        ret z                   ; (none drawn)
        ld l,(iy+1)
        ld h,(iy+2)
        ld a,(iy+3)
        ld bc,GN_BW*256+GN_BH
        scf
        ret
vmo_bm:
        ld a,(ED_PH)            ; (its bytes are ED-209's once it comes)
        or a
        ret nz
        ld a,(ED_PH+9)          ; (bm_df: its picture on the pages, 0 none; bm_x, bm_y)
        or a
        ret z
        ld hl,(ED_PH+3)
        ld a,(ED_PH+5)
        ld bc,BM_W*256+BM_H
        scf
        ret
vm_isect:                       ; HL = an over-object's box's map x, A its page line, B its width, C its
        ld (vm_obx),hl          ; height: C when it meets the union, vm_ox .. vm_oh the part they share
        ld (vm_oby),a           ; (lines from the first of the rows the ring holds: the seam)
        push bc
        ld de,(bk_ux)
        call bk_max
        ld (vm_ox),hl
        pop bc
        push bc
        ld hl,(vm_obx)
        ld e,b
        ld d,0
        add hl,de
        push hl
        ld hl,(bk_ux)
        ld a,(bk_uw)
        ld e,a
        add hl,de
        pop de
        call bk_min
        ld de,(vm_ox)
        or a
        sbc hl,de
        pop bc
        jr c,vmi_no
        jr z,vmi_no
        ld a,l
        ld (vm_ow),a
        push bc
        call vm_ybase           ; C = the rows' first page line
        ld a,(vm_oby)
        sub c
        ld d,a                  ; D = its top
        ld a,(bk_uy)
        sub c
        ld e,a                  ; E = the union's top
        ld a,c
        pop bc
        push af
        ld a,d
        cp e
        jr nc,vmi1
        ld a,e
vmi1:
        ld h,a                  ; H = the part's top
        ld a,c
        dec a
        add a,d
        ld l,a                  ; L = its last line
        ld a,(bk_uh)
        dec a
        add a,e                 ; the union's last line
        cp l
        jr c,vmi2
        ld a,l
vmi2:
        sub h
        jr c,vmi_no2
        inc a
        ld (vm_oh),a
        pop af
        add a,h
        ld (vm_oy),a
        scf
        ret
vmi_no2:
        pop af
vmi_no:
        or a
        ret
vm_ocache:                      ; A = an over-object: D = its cache's x, HL = its line (page 3)
        ld hl,BM_Y
        ld d,BM_CX
        cp 2
        ret z
        ld hl,GN_Y
        ld d,GN_CX
        or a
        ret z
        ld d,GN_CX+GN_BW
        ret
vm_opos:                        ; D = the x of the object's box in a VRAM picture (its cache's, its picture's),
        push hl                 ; HL = its line: E = the shared part's x there, HL = its line (BC spent)
        ld hl,(vm_ox)
        ld bc,(vm_obx)
        or a
        sbc hl,bc
        ld a,l
        add a,d
        ld e,a
        ld a,(vm_oby)
        ld b,a
        ld a,(vm_oy)
        sub b
        pop hl
        add a,l
        ld l,a
        ret nc
        inc h
        ret
vm_spos:                        ; E = the shared part's x in the scratch, HL = its line
        ld hl,(vm_ox)
        ld de,(bk_ux)
        or a
        sbc hl,de
        ld a,l
        add a,BK_SX
        ld e,a
        ld a,(bk_uy)
        ld b,a
        ld a,(vm_oy)
        sub b
        ld l,a
        ld h,0
        ld bc,BK_SY
        add hl,bc
        ret
vm_src:                         ; SX E, SY HL
        ld a,e
        ld (cmd_p),a
        xor a
        ld (cmd_p+1),a
        ld (cmd_p+2),hl
        ret
vm_dst:                         ; DX E, DY HL
        ld a,e
        ld (cmd_p+4),a
        xor a
        ld (cmd_p+5),a
        ld (cmd_p+6),hl
        ret
vm_ocmd:                        ; A = the command: NX vm_ow, NY vm_oh; issued (the VDP idle)
        ld (cmd_p+14),a
        ld a,(vm_ow)
        ld (cmd_p+8),a
        ld a,(vm_oh)
        ld (cmd_p+10),a
        xor a
        ld (cmd_p+9),a
        ld (cmd_p+11),a
        ld (cmd_p+12),a
        ld (cmd_p+13),a
        ld hl,cmd_p
        jp vdp_cmd_go

; --- the classes and their homes (F5_DESIGN 6.2 item 3, 6.3). A class: the logic type it draws, its
; pictures' table (5 bytes a picture and facing: set, width, height, ax, ay), the RAM byte holding its
; sets' first bank, its picture reader (IX -> the slot: bk_np, bk_nf; NC none), its homes (the maps of one
; page', then the vertical maps'). A home: its cache's x, line (word), widest and highest box, its slabs'
; band's first VRAM line (word), then three rectangles of tile slots held while it lives (first and
; last row, first and last column; first row FFh: none). The scratch (BK_SX, BK_SY: BK_UW x BK_UH) is
; every class's.
VC_PICS:   equ 1
VC_BANK:   equ 3
VC_PIC:    equ 5
VC_HOME:   equ 7
VC_ONE:    equ 9               ; bit 0: one facing stored (bk_seta: a set's bank holds a table per facing,
VC_LEN:    equ 10              ; the other facing's slabs loaded mirrored); bit 1: drawn while it dies (its
                               ; death's frames: the taker's; the bike's death is its explosions); F5's b2
        if (VC_PICS-1) | (VC_BANK-3) | (VC_PIC-5)
        error "msx/bikevdp.asm: vm_home reads a class's entry in its order"
        endif
HM_SLOTS:  equ 7
HM_LEN:    equ 19
vm_ctab:
        db VM_TY0               ; the motorcycle (msx/bike.asm, the street slot's $05)
        dw bk_pics, bk_b, bk_frame, bk_homes
        db 0
        db VM_TY1               ; the hostage taker (msx/far6.asm tk_tick, the street slot's $03; F5's b2:
        dw tk_pics, tk_bank, tk_frame, tk_homes    ; the blob TK27 of tools/msxtaker.py, its tables
        db 3                    ; and its first bank in taker_tab.inc, written by tools/mkrom.py)
        if M7_ON
        db VM_TY2               ; (F12c4) map 7's kidnapper $27 (msx/kid27.asm k7_slot fills his slot K7SL): the blob
        dw kd_pics, kd_bank, kd_frame, tk_homes    ; KD27 of tools/msxkid.py --rom, the taker's homes (no taker
        db 3                    ; on map 7)
        endif
        db 0                    ; (the end)
vm_ctend:
        if vm_ctend-vm_ctab-(2+M7_ON)*VC_LEN-1
        error "msx/bikevdp.asm: msx/van.asm vq_mover knows two movers' types (VM_TY0, VM_TY1)"
        endif
tk_homes:                       ; the taker's (docs/F5_DESIGN.md 6.3, map 2's): his cache at x 32-143, lines
        db TK_CX                ; 672-767 (112 x 96: the tile cache's rows 10-15, columns 2-8; his box with
        dw TK_CY                ; the HELP bubble is up to 104 x 88), the scratch's slots (rows 10-15,
        db TK_W, TK_H           ; columns 9-15), his slabs in page 2's lines 624-671 (rows 7-9, 6 KB: the
        dw TK_BY                ; live set 5 KB); the maps of one page the same (no taker there yet)
        db 7, 9, 0, 15, 10, 15, 2, 8, 10, 15, 9, 15
        db TK_CX
        dw TK_CY
        db TK_W, TK_H
        dw TK_BY
        db 7, 9, 0, 15, 10, 15, 2, 8, 10, 15, 9, 15
TK_CX:     equ 32
TK_CY:     equ 672
TK_W:      equ 112
TK_H:      equ 96
TK_BY:     equ 624
        if (TK_W > BK_UW) | (TK_H > BK_UH) | (TK_CX + TK_W > BK_SX) | (TK_CY + TK_H > 768) | (TK_BY + 48 > TK_CY)
        error "msx/bikevdp.asm: the taker's home past the scratch, page 2 or his band"
        endif
bk_homes:                       ; the motorcycle's: its cache at x 64-143, lines 688-767 (80 x 80: the tile
        db BK_CX                ; cache's rows 11-15, columns 4-8), the scratch's slots (rows 10-15, columns
        dw BK_CY                ; 9-15); its slabs in page 0's lines 0-31 on the maps of one page (above the
        db BK_W, BK_W           ; play field), in page 2's lines 640-671 (rows 8-9, F4b-2) on the vertical
        dw 0                    ; maps
        db 11, 15, 4, 8, 10, 15, 9, 15, 0FFh, 0, 0, 0
        db BK_CX
        dw BK_CY
        db BK_W, BK_W
        dw BK_BY
        db 8, 9, 0, 15, 11, 15, 4, 8, 10, 15, 9, 15
