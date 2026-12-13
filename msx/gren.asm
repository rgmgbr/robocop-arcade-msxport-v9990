; msx/gren.asm (included by msx/far.asm, run from the far bank): the bald thrower's grenade drawn into
; the play field by the VDP (tools/msxgren.py's 4 pictures at 1:1 in all their colours: the dark olive
; of entry 0 through a mask). As one sprite it had one colour a line: stripes, then a blob (the user,
; 2026-11-09); the user chose this on build/msx/ROBOCOP_ARCADE_grenade_mockup.png.
;
; A grenade is an enemy bullet (msx/thrower.asm: eb_tab types GR_FLY to GR_ROLL+18, its picture
; +1 - 16, +12 0: not the spark it becomes without an explosion); msx/bullets.asm leaves it off the
; sprite plane. Two can fly at once: two slots hold what each shows. Each tick (gn_tick, from ed_tick in
; every phase) a slot follows its bullet; when the job is free (ed_job 32 on: one VDP job at a time,
; shared with ED-209's and the crates' explosion's) the slot whose grenade moved gets its job: the union
; of its old box and its new one (32 x 32 at most) composed in the scratch (the page shown under the
; union, the old box's clean background from the cache over it, the new box's background into the
; cache, the picture: LMMM AND of its mask, then TIMP of its colours) and copied onto the V9938's page
; being built (its copy made), then onto the page shown (the V9958's ring: two copies where it crosses
; a page's edge), each in one copy: the grenade never goes missing in between. Its end, or a box not
; wholly in the view: the cache back onto the pages. The crates' redraw waits while one is shown
; (GN_ANY, feed_step). Its state lives at GNR (F200h; the stack lies at CE52h-CFCEh since F5's b4c:
; msx/equ.inc STK_TOP), cleared on the stage's first tick (bm_load).

        include "gren_ram.inc"

gn_clear:                       ; (bm_load: the stage's first tick) no slot, nothing drawn; the pictures into VRAM
        ld hl,GNR
        ld b,GN_LEN
gcl1:
        ld (hl),0
        inc hl
        djnz gcl1
        ld a,0FFh
        ld (gn_s),a
        ld (gn_s+GS_LEN),a
        ld (gn_s+1),a
        ld (gn_s+2),a
        ld (gn_s+GS_LEN+1),a
        ld (gn_s+GS_LEN+2),a
        if V9K == 0             ; (m2a) the V9990 edition: GN, GN27 stubs, the lines read nothing,
        ld a,(gn_b)             ; outi_b's V9K chain) (stage 1's or maps 2-7's: msx/far4.asm x_map_set)
        call map8
        endif
        ld hl,08000h
        ld de,(GN_Y-GN_Y/128*128)*128
        ld b,16
gcl2:
        push bc
        ex de,hl
        ld a,GN_Y/128
        call vram_ati
        ex de,hl
        ld b,GN_LINE
        ld c,VDP_DATA
        call outi_b
        push hl
        ld hl,128
        add hl,de
        ex de,hl
        pop hl
        pop bc
        djnz gcl2
        ret

gn_live:                        ; IX -> a bullet: Z when it is a grenade in flight or rolling
        ld a,(ix+0)
        cp GR_FLY
        jr c,gnl_no
        cp GR_ROLL+19
        jr nc,gnl_no
        ld a,(ix+12)
        or a
        ret
gnl_no:
        or 1
        ret

gn_bix:                         ; A = a bullet's index: IX -> it
        ld ix,eb_tab
        or a
        ret z
        ld de,EB_LEN
gbx1:
        add ix,de
        dec a
        jr nz,gbx1
        ret

gn_six:                         ; A = a slot: IY -> it
        ld iy,gn_s
        or a
        ret z
        ld iy,gn_s+GS_LEN
        ret

gn_tick:                        ; (ed_tick, every phase) the slots follow their bullets; a job if one is due
        xor a
        call gtk_end
        ld a,1
        call gtk_end
        ld b,0                  ; each grenade without a slot: a free one (none free: it waits)
gtk1:
        push bc
        ld a,b
        call gn_bix
        call gn_live
        jr nz,gtk3
        pop bc
        push bc
        ld a,(gn_s)
        cp b
        jr z,gtk3
        ld a,(gn_s+GS_LEN)
        cp b
        jr z,gtk3
        ld hl,gn_s
        ld a,(hl)
        inc a
        jr z,gtk2
        ld hl,gn_s+GS_LEN
        ld a,(hl)
        inc a
        jr nz,gtk3
gtk2:
        ld (hl),b
gtk3:
        pop bc
        inc b
        ld a,b
        cp EB_N
        jr c,gtk1
        ld a,(gn_s+2)           ; GN_ANY: a picture drawn (box x not FFFFh), or the motorcycle's
        ld hl,gn_s+GS_LEN+2
        and (hl)
        inc a
        ld hl,BK_ANY            ; (msx/bikevdp.asm)
        or (hl)
        ld (GN_ANY),a           ; (0 none: both FFh)
        ld a,(ed_job)
        or a
        ret nz
        ld a,(gn_rr)            ; a job: this slot, else the other
        push af
        xor 1
        ld (gn_rr),a
        pop af
        call gtk_job
        ret z
        ld a,(gn_rr)
        jp gtk_job

gtk_end:                        ; A = a slot: its bullet no longer a grenade: its end (FEh)
        call gn_six
        ld a,(iy+0)
        cp EB_N
        ret nc
        call gn_bix
        call gn_live
        ret z
        ld (iy+0),0FEh
        ret

gtk_job:                        ; A = a slot: Z when a job started for it
        ld (gn_js),a
        call gn_six
        ld a,(iy+0)
        cp 0FFh
        jr z,gj_no
        cp 0FEh
        jr nz,gj_live
        ld a,(iy+2)             ; its end: its picture off (job 40), or the slot free at once
        inc a
        jr nz,gj_off
        ld (iy+0),0FFh
gj_no:
        or 1
        ret
gj_off:                         ; its picture off (its end, or a box not wholly in the view): (b6f) the job
        ld l,(iy+1)             ; through the scratch, its union the box drawn, none new (gn_nf bit 7), the
        ld h,(iy+2)             ; other slot's picture put back over it where it lies there (gj_go: ED-209's
        ld (gn_ux),hl           ; picture's job over it, a field object's or the drum's: it waits)
        ld a,(iy+3)
        ld (gn_uy),a
        ld a,GN_BW
        ld (gn_uw),a
        ld a,GN_BH
        ld (gn_uh),a
        ld a,080h
        ld (gn_nf),a
        jp gj_go
gj_wait:
        or 1
        ret
gj_live:
        call gn_bix             ; its new box from its bullet: its picture's x - 8 and line - 8 (the
        ld l,(ix+3)             ; sprite it was: msx/bullets.asm eb_place), on the map and the page
        ld h,(ix+4)
        ld de,-WORLD_X0-8
        add hl,de
        ld a,l
        and 1
        ld (gn_no),a
        res 0,l
        ld (gn_nx),hl
        ld l,(ix+6)
        ld h,(ix+7)
        call gy_line            ; (in the play field's lines, else not shown: msx/bullets.asm)
        jr c,gj_hide
        ld (gn_ny),a
        ld a,(ix+1)
        sub 16
        and 3
        ld (gn_nf),a
        ld hl,(gn_nx)           ; wholly in the view?
        call gn_inview
        jr nz,gj_hide
        ld a,(iy+2)             ; drawn as it is now: nothing to do
        inc a
        jr z,gj_union
        ld hl,(gn_nx)
        ld e,(iy+1)
        ld d,(iy+2)
        or a
        sbc hl,de
        jr nz,gj_union
        ld a,(gn_ny)
        cp (iy+3)
        jr nz,gj_union
        ld a,(gn_nf)
        cp (iy+4)
        jr nz,gj_union
        ld a,(gn_no)
        cp (iy+5)
        jr nz,gj_union
        or 1
        ret
gj_hide:                        ; not shown: its picture off, if drawn
        ld a,(iy+2)
        inc a
        jp nz,gj_off
        or 1
        ret
gj_union:                       ; the union of its old box (if drawn) and its new one: 32 x 32 at most.
        ld a,(iy+2)             ; Drawn: the new box at most 14 px across and 16 lines from the old, nearer
        inc a                   ; its grenade (it catches up the next time) when it moved further while the
        jr z,gjc2               ; job was ED-209's (test70: they take the job by turns; taken off first,
        ld e,(iy+1)             ; it blinked)
        ld d,(iy+2)
        ld hl,(gn_nx)
        or a
        sbc hl,de               ; HL = new - old
        bit 7,h
        jr nz,gjc0
        ld bc,15
        or a
        sbc hl,bc
        jr c,gjc1               ; (0 to 14 right: as it is)
        ld hl,14
        jr gjc4
gjc0:
        ld bc,14
        add hl,bc
        jr c,gjc1               ; (1 to 14 left: as it is)
        ld hl,-14
gjc4:
        add hl,de
        ld (gn_nx),hl
gjc1:                           ; (F7h2) the lines in the view's terms, from its first page line (v_eby + 7, as
        ld a,(v_eby)            ; msx/bullets.asm gy_line): on the vertical maps' ring the page lines' raw
        add a,7                 ; difference took the wrong way round (a grenade fallen fast to the floor: its
        ld c,a                  ; box moved up across the view's top and round through the lines out of it,
        ld a,(iy+3)             ; F7h1's top lines in the boss fight)
        sub c
        cp PLAY_H-GN_BH+1
        jp nc,gj_off            ; (its old box not wholly in the view, the camera moved: off, drawn afresh)
        ld b,a
        ld a,(gn_ny)
        sub c
        sub b                   ; A = new - old in the view's lines (C: up)
        ld b,16
        jr nc,gjc3
        cp -16
        jr nc,gjc2              ; (1 to 16 up)
        ld b,-16
        jr gjc5
gjc3:
        cp 17
        jr c,gjc2               ; (0 to 16 down)
gjc5:
        ld a,(iy+3)
        add a,b
        ld (gn_ny),a
        cp 256-GN_BH+1          ; (across the ring's line 255, as gy_line: off, its copies never wrap)
        jp nc,gj_off
gjc2:
        ld hl,(gn_nx)           ; (a union still over 32 x 32: its picture off first, drawn afresh the
        ld (gn_ux),hl           ; next time)
        ld a,(gn_ny)
        ld (gn_uy),a
        ld a,GN_BW
        ld (gn_uw),a
        ld a,GN_BH
        ld (gn_uh),a
        ld a,(iy+2)
        inc a
        jr z,gj_go
        ld l,(iy+1)             ; x: min, then max of the right ends
        ld h,(iy+2)
        ld de,(gn_nx)
        or a
        sbc hl,de
        jr nc,gju1
        add hl,de               ; (old left of new)
        ld (gn_ux),hl
        ex de,hl
        or a
        sbc hl,de               ; HL = new - old
gju1:                           ; (old right of new or the same: HL = old - new; 14 at most, gjc0-gjc4: F7h2,
        ld a,l                  ; the union's 32 columns never passed, its tests gone for FAR's room)
        add a,GN_BW
        ld (gn_uw),a
gju2:
        ld a,(gn_ny)            ; y: likewise
        ld b,a
        ld a,(iy+3)
        sub b
        jr nc,gju3
        neg                     ; (old above new by A)
        ld c,a
        ld a,(iy+3)
        ld (gn_uy),a
        ld a,c
gju3:
        add a,GN_BH
        jp c,gj_off             ; (F7h2: the boxes on both sides of the ring's line 255, its copies never wrap)
        cp 33
        jp nc,gj_off
        ld (gn_uh),a
gj_go:                          ; (FIX41: each wait a ret nz, as gj_wait's NZ; the callers read only Z)
        ld a,(vf_win)           ; (b6v: not while map 2's van's flip waits for its VBL)
        or a
        ret nz
        ld hl,(gn_ux)           ; (ED-209's picture's job over its union: it waits, test70)
        ld a,(gn_uw)
        call eg_meet
        ret nz
        ld hl,(gn_ux)           ; (a play-field object's job over it: it waits, msx/field.asm fo_jmeet)
        ld a,(gn_uw)
        ld b,a
        ld a,(gn_uh)
        ld e,a
        ld a,(gn_uy)
        call fo_jmeet
        ret nz
        ld hl,(gn_ux)           ; (b4h: the flying drum's picture or job there: it waits, msx/field.asm df_meet)
        ld a,(gn_uw)
        ld b,a
        ld a,(gn_uh)
        ld e,a
        ld a,(gn_uy)
        call df_meet
        ret nz
        xor a
        ld (gn_part),a
        call gn_omeet           ; (b6f: gn_nf bit 6, the other slot's picture in the union)
        ld a,32
        ld (ed_job),a
        xor a
        ret

gn_inview:                      ; HL = a box's map x (GN_BW wide): Z when the page shown holds all of it
        ld a,(is9958)
        or a
        jr z,giv38
        bit 7,h                 ; (FIX41) V9958: a box left of the map's x 0 is not in the view, as on the V9938
        jr nz,giv_no2           ; (giv38: x < d_base). Its x then had FFh in its high byte, the slots' mark of none
        push hl                 ; drawn: the next job left its picture on the pages and took it into the cache as
                                ; the new box's background, and its end put that back (map 3's left edge, x 8-12
                                ; for good in TB140's lab). Its columns drawn (col_lo-col_hi)
        call bm_col
        ld b,a
        ld a,(col_lo)
        cp b
        jr z,giv1
        jr nc,giv_no
giv1:
        pop hl
        ld de,GN_BW-1
        add hl,de
        call bm_col
        ld b,a
        ld a,(col_hi)
        cp b
        jr c,giv_no2
        xor a
        ret
giv_no:
        pop hl
giv_no2:
        or 1
        ret
giv38:
        ld de,(d_base)          ; V9938: d_base <= x and x + GN_BW <= d_base + 256
        or a
        sbc hl,de
        jr c,giv_no2
        ld a,h
        or a
        jr nz,giv_no2
        ld a,l
        add a,GN_BW
        jr c,giv_no2
        xor a
        ret

; --- its job (A = ed_job - 32): 32 the page shown under the union into the scratch; 33 the old box's clean
; background from its cache over it; 40 the other slot's likewise where its picture lies in the union (gn_nf
; bit 6); 34 the new box's clean background into the cache; 35-36 slot 0's picture, 41-42 slot 1's (each the
; job's own at its new box, or the other's clipped to the union: slot 1's over slot 0's, as tools/checkframe.py
; draws them; the mask by LMMM AND, the colours TIMP); 37 onto the page being built; 38 onto the page shown;
; 39 drawn, or 43 none drawn (its picture off, gj_off: the union its box, none new, gn_nf bit 7).
; (b6f) Each slot's cache holds its box's clean background. Before, two grenades whose boxes met (a thrower's
; two in flight: map 2's crates, b6x's 304 pictures on the HB-F1XDJ) took each other's picture into their
; caches, and a restore left that picture on the pages after the grenade had gone (where the camera stood
; still, for good); and the picture off's copy of the cache onto the pages cut a hole in the other's.
x_gn_feed:
        cp 15
        jr nc,gjf_end
        add a,a
        ld e,a
        ld d,0
        ld hl,gj_tab
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        jp (hl)
gjf_end:
        xor a
        ld (ed_job),a
        ret
gj_tab: dw gj32, gj33, gj34, gj35, gj36, gj37, gj38, gj39, gj40, gj41, gj42, gj43, gj44, gj45, gj46

; (MAG6) A grenade's union over the crates' explosion's box (shown, its picture on the pages: msx/boom.asm), the
; presses' pm_bmc way (msx/far16.asm x_gbm16). The explosion's next pictures come from its cache, and its end puts the
; cache back: a grenade drawn on the pages only was wiped by them, and its own cache, taken from the page shown, held
; an old explosion picture that its next job put back (MAG5's cause 3). So the job takes the box's part of the union
; from the explosion's cache (the background without its picture; 44, before the old box's clean background), puts
; the scratch with the grenades' pictures into that cache (45) and the explosion's picture on the pages over the
; scratch there (46, LMMM TIMP), before the scratch goes onto the pages: the grenade stays under the explosion's
; pictures until its end, and nothing waits.
gj44:                           ; the explosion's cache over the scratch where the union meets its box
        ld a,33
        ld e,0
        jr gj_bm
gj45:                           ; the scratch (the grenades' pictures in it) into the explosion's cache there
        ld a,46
        ld e,1
        jr gj_bm
gj46:                           ; the explosion's picture on the pages over the scratch there
        ld a,37
        ld e,2
gj_bm:                          ; A = the next step, E = x_gbm16's: its command, or the next step at once
        ld (ed_job),a
        ld a,FAR16_BANK
        ld hl,gbm16
        call fx_far
        jp nc,gj_skip
        ld hl,cmd_p
        jp vdp_cmd_go

gj_union_copy:                  ; gc_* for the union and the scratch; A = the direction, C = the page
        ld (gc_dir),a
        ld a,c
        ld (gc_pg),a
        ld hl,(gn_ux)
        ld (gc_x),hl
        ld a,(gn_uy)
        ld (gc_y),a
        ld a,(gn_uw)
        ld (gc_w),a
        ld a,(gn_uh)
        ld (gc_h),a
        ld a,GN_SX
        ld (gc_ox),a
        ld hl,GN_SY
        ld (gc_oy),hl
        ret

gj32:                           ; the page shown under the union into the scratch
        ld a,1
        ld c,0
        call gj_union_copy
        call gn_copy
        ret nc                  ; (a second part to copy: this step again)
        ld a,44                 ; (MAG6: the crates' explosion's cache next, where the union meets its box)
        ld (ed_job),a
        ret
gj33:                           ; the old box's clean background from the cache over the scratch
        ld a,40
        ld (ed_job),a
        ld a,(gn_js)
        call gn_six
        ld a,(iy+2)
        inc a
        ret z                   ; (none drawn)
        ld l,(iy+1)
        ld h,(iy+2)
        ld de,(gn_ux)
        or a
        sbc hl,de
        ld a,l
        add a,GN_SX
        ld e,a                  ; DX
        ld a,(gn_uy)
        ld b,a
        ld a,(iy+3)
        sub b
        add a,GN_SY-768         ; (GN_SY's line in page 3: DY high byte 3)
        ld d,a
        call gj_cx
        ld l,a
        ld h,GN_Y-768
        ld c,GN_BW
        ld a,0D0h
        jp gn_p3
gj40:                           ; (b6f) the other slot's clean background (its cache, clipped to the union) over
        ld a,34                 ; the scratch, where its picture lies in the union: the union holds no grenade's
        ld (ed_job),a           ; picture now, the new box's background clean for the cache
        ld hl,gn_nf
        bit 6,(hl)
        jr z,gj_skip
        ld a,(gn_js)
        xor 1
        call gj_cxa
        ld l,a
        ld h,GN_Y-768
        ld c,GN_BW
        ld e,0
        ld a,0D0h
        jp gn_ocmd
gj34:                           ; the new box's clean background from the scratch into the cache (none new: none)
        ld a,35
        ld (ed_job),a
        ld a,(gn_nf)
        rla
        jr c,gj_skip
        call gj_newofs          ; L = its x in the scratch, H = its line there (page 3)
        call gj_cx
        ld e,a
        ld d,GN_Y-768
        ld c,GN_BW
        ld a,0D0h
        jr gn_p3
gj35:                           ; slot 0's picture: its mask (LMMM AND: its dark olive 0s)
        ld hl,36*256+0
        ld bc,0*256+091h
        jr gj_spic
gj36:                           ; its colours (LMMM TIMP)
        ld hl,41*256+0
        ld bc,16*256+098h
        jr gj_spic
gj41:                           ; (b6f) slot 1's: its mask
        ld hl,42*256+1
        ld bc,0*256+091h
        jr gj_spic
gj42:                           ; its colours (MAG6: then 45-46, the crates' explosion's cache and picture)
        ld hl,45*256+1
        ld bc,16*256+098h
gj_spic:                        ; H = the next step, L = the slot, B = 0 (the mask) or 16 (the colours), C = the
        ld a,h                  ; command: the job's own picture at its new box (none new: none), or the other
        ld (ed_job),a           ; slot's clipped to the union, where it lies there (gn_nf bit 6)
        ld a,(gn_js)
        cp l
        ld a,c
        ld hl,gn_nf
        jr nz,gsp_o
        bit 7,(hl)
        jr z,gj_pic
gj_skip:                        ; (nothing to issue: the next step at once)
        ld a,(ed_job)
        sub 32
        jp x_gn_feed
gsp_o:
        bit 6,(hl)
        jr z,gj_skip
gj_opic:                        ; A = the command, B = 0 (the mask) or 16 (the colours): the other slot's picture
        push af
        ld a,(gn_js)
        xor 1
        call gn_six
        ld a,(iy+4)
        add a,a
        add a,a
        add a,a
        add a,a
        add a,a                 ; (32 a picture)
        add a,b
        ld l,a
        ld h,GN_Y-768
        ld e,(iy+5)             ; (the picture's offset in its box)
        ld c,16
        pop af
        jr gn_ocmd
gj_pic:                         ; A = the command, B = 0 (its mask) or 16 (its colours)
        push af
        push bc
        call gj_newofs
        ld a,(gn_no)
        add a,l
        ld e,a                  ; DX: the box's x + the picture's offset
        ld d,h
        pop bc
        ld a,(gn_nf)
        and 3
        add a,a
        add a,a
        add a,a
        add a,a
        add a,a                 ; (32 a picture)
        add a,b
        ld l,a
        ld h,GN_Y-768
        ld c,16
        pop af
gn_p3:                          ; HL = SX, SY (its line in page 3), DE = DX, DY (likewise), C = NX, A = the
        ld b,16                 ; command; NY the box's 16 (gn_p3n: B)
gn_p3n:
        ld (cmd_p+14),a
        ld a,l
        ld (cmd_p),a
        ld a,h
        ld (cmd_p+2),a
        ld a,e
        ld (cmd_p+4),a
        ld a,d
        ld (cmd_p+6),a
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
        ld a,c
        ld (cmd_p+8),a
        ld a,b
        ld (cmd_p+10),a
        ld hl,cmd_p
        jp vdp_cmd_go

gn_ocmd:                        ; (b6f) A = a command (0: the test, none issued), L = its source's x, H = its line
        push af                 ; - 768 (page 3), C = its width (GN_BW: the other slot's cache; 16: its picture),
        push hl                 ; E = its offset in the other slot's box: the part of that box (drawn) the union
        ld a,(gn_js)            ; holds, from the source onto the scratch; C (flag): none (nothing issued)
        xor 1
        call gn_six
        ld a,(iy+2)
        inc a
        jr z,gno_no2            ; (none drawn)
        ld l,(iy+1)
        ld h,(iy+2)
        ld d,0
        add hl,de
        ld de,(gn_ux)
        or a
        sbc hl,de               ; (its offset from the union's x)
        ld a,l
        rla
        sbc a,a
        cp h
        jr nz,gno_no2           ; (over 127 px away)
        ld a,(gn_uw)
        ld b,a
        ld a,l
        call gn_clip            ; (x: D in the union, E in the source, A the columns)
        jr c,gno_no2
        pop hl
        ld b,a
        ld a,l
        add a,e
        ld l,a                  ; (SX)
        ld a,d
        add a,GN_SX
        ld e,a                  ; (DX)
        push hl
        push de
        push bc
        ld a,(gn_uh)
        ld b,a
        ld a,(gn_uy)
        ld c,a
        ld a,(iy+3)
        sub c                   ; (its offset from the union's line, modulo 256)
        ld c,GN_BH
        call gn_clip            ; (y)
        pop bc
        jr c,gno_no3
        ld c,b                  ; (NX)
        ld b,a                  ; (NY)
        ld a,d
        add a,GN_SY-768
        ld d,a                  ; (DY)
        ld a,e
        pop hl
        ld e,l                  ; (DX)
        pop hl
        add a,h
        ld h,a                  ; (SY)
        pop af
        or a
        ret z                   ; (the test: NC)
        jp gn_p3n
gno_no3:
        pop hl
gno_no2:
        pop hl
        pop af
        scf
        ret

gn_clip:                        ; (b6f) A = a part's offset from the union's start (signed), C = its size, B = the
        ld e,0                  ; union's: D = its first in the union, E = its first cut off, A = the union's
        bit 7,a                 ; part of it; C (flag): none
        jr z,gcp1
        neg
        ld e,a
        ld a,c
        sub e
        jr c,gcp_no
        jr z,gcp_no
        ld c,a
        xor a
gcp1:
        ld d,a
        ld a,b
        sub d
        jr c,gcp_no
        jr z,gcp_no
        cp c
        jr c,gcp2
        ld a,c
gcp2:
        or a
        ret
gcp_no:
        scf
        ret

gn_omeet:                       ; (b6f; a job's start, its union set) gn_nf bit 6 set and NC when the other
        ld hl,gn_nf             ; slot's picture (its box drawn) meets the union; else C
        res 6,(hl)
        xor a
        ld c,GN_BW
        ld e,a
        call gn_ocmd
        ret c
        ld hl,gn_nf
        set 6,(hl)
        ret

gj_cx:                          ; A = the job's slot's cache's x (each slot its own: two grenades can fly)
        ld a,(gn_js)
gj_cxa:                         ; (b6f: A = a slot)
        or a
        ld a,GN_CX
        ret z
        ld a,GN_CX+GN_BW
        ret
gj_newofs:                      ; L = the new box's x in the scratch, H = its line in page 3
        ld hl,(gn_nx)
        ld de,(gn_ux)
        or a
        sbc hl,de
        ld a,l
        add a,GN_SX
        ld l,a
        ld a,(gn_uy)
        ld b,a
        ld a,(gn_ny)
        sub b
        add a,GN_SY-768
        ld h,a
        ret
gj37:                           ; the scratch onto the page being built (the V9938's, its copy made)
        xor a
        ld c,1
        call gj_union_copy
        call gn_copy
        ret nc
        ld a,38
        ld (ed_job),a
        ret
gj38:                           ; then onto the page shown
        xor a
        ld c,0
        call gj_union_copy
        call gn_copy
        ret nc
        ld a,(gn_nf)            ; (none new: 43)
        rla
        ld a,39
        jr nc,gj38a
        ld a,43
gj38a:
        ld (ed_job),a
        ret
gj39:                           ; (drawn: the slot shows the new box)
        ld a,(gn_js)
        call gn_six
        ld hl,(gn_nx)
        ld (iy+1),l
        ld (iy+2),h
        ld a,(gn_ny)
        ld (iy+3),a
        ld a,(gn_nf)
        and 3
        ld (iy+4),a
        ld a,(gn_no)
        ld (iy+5),a
        xor a
        ld (ed_job),a
        ret
gj43:                           ; (none drawn; its bullet gone: the slot free)
        ld a,(gn_js)
        call gn_six
        ld (iy+1),0FFh
        ld (iy+2),0FFh
        ld a,(iy+0)
        cp 0FEh
        jr nz,gj43a
        ld (iy+0),0FFh
gj43a:
        xor a
        ld (ed_job),a
        ret
