; msx/solids.asm (included by msx/far6.asm, run from FAR6_BANK at A000h; F5's b4b): maps 2-7's solids, by
; object: task_18's crates, drums and pickups and the bars that drop ($11), docs/F5_DESIGN.md 7.3-7.4,
; MAP2_TRUTH.md 4.8 and 4.10. Map 1 keeps its stacks (msx/crates.asm, run from RAM2); in maps 2-7 RAM2's
; cr_tick, cr_feed and cr_wallj run these (msx/ramx.asm's stubs, written by x_game_init).
; - The blob (tools/mkrom.py solids_blob, from tools/msxlevel.py's .solids; sd_tab: its bank and place):
;   the objects (SO_ROM bytes each), copied to PAL_RAM + SDR_OBJ with their own state after them (SO_LEN);
;   the cells (12 bytes each: column, row, k1, k2, four tiles), read where they lie (sd_bank at 8000h);
;   each map row's first cell (PAL_RAM + SDR_RIX). Their states at H_BLK + SDO_* (the dumps' .ramc: the
;   checks draw them): none of these bytes has a label (map 1's words lie there; tools/gate/trram.py names
;   bytes by labels).
; - The picture: a cell under one or two objects takes, in map_word, the tile of the states they take in
;   the map's words (SO_MP; msx/ramx.asm sd_hook). A state to draw that differs from the one on the pages
;   (SDO_SH) takes the map's words at once and a job copies the cells whose tile changes onto the pages,
;   from the tile cache, as map 1's crates (msx/crates.asm x_cr_feed: cr_jk, cr_jc, cr_js, cr_cb), the page
;   being built first; a cell whose row is not drawn waits for its row's job (map_word draws it then).
; - The ground (ground_probe's $181 and $281: a wall and a floor for him and the walkers, a stop for the
;   bullets and his weapon 0 and 1 shots, a landing for the grenade): msx/ramx.asm sd_in, from gnd_probe
;   and pg_cell on a 0 cell, by SDO_ST.
; - A crate or a drum (solid_punch $1A59C): his fist's box over its box (half 16 x 16) in his states 0-1:
;   not punching, his attack punches (close_any); punching, it breaks: sound $0B, its points; a crate's
;   explosion at (x, y + 24) with $25 (msx/boom.asm bm_req) and its pickup 8 px lower; a drum flies off
;   with none: it flies (b4h, SO-05: df_start, df_fly; drawn by msx/drumvdp.asm), its 4-tick flash left out
;   as map 1's.
; - A pickup (solid_pickup $1A450, solid_timer $1A694): taken when his body touches its box (half 8 x 8):
;   its points, sound $0D, weapon 1 (type 0) or 2 (type 1) with 30 rounds (F7a: 5 weapon 3 with 15, 2 energy
;   + 10, 3 full, 4 the maximum + 8: the port's is fixed); a pickup of its own shown from the start (SO_NEXT
;   FEh: map 4's energy at x 928); else from when he is within 64 x
;   112 px, 320 ticks, then 192 blinking (not drawn 4 ticks of 8), then gone.
; - The ITEM marker (msx/m1far.asm mk_one's rule, on SDO_MK) over a crate that holds an item, then its
;   pickup.
; - A bar (obj_11 $8D02): its stub (frame 1) from the map's start; when he is within 64 px of its x and
;   48 of y + 40, frame 2, then a frame every 2 ticks to its last; 10 ticks after, a target of his punch
;   only: 4 a punch of its 8, sound $0B; killed, 400 points, its explosion at (x, y + 24), hidden at once,
;   its ground gone 2 ticks later. Its box in frame k (hit and ground): x - 8 to x + 8, y - 56 to y - 56
;   + 16k. Its 2-tick flash is left out as the crates'.

SC_LEN:    equ 12              ; a cell in the blob (tools/mkrom.py SC_LEN)
SD_PWAIT:  equ 320             ; (solid_timer: $140 ticks, then $C0 blinking)
SD_PBLINK: equ 192

        include "gren_ram.inc"  ; (b4g: sd_meet reads the grenades' slots and the mover's box drawn)
        include "bike_ram.inc"

sd_ix:                          ; C = an object: IX -> it (BC, DE, HL kept)
        push hl
        push de
        ld l,c
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,PAL_RAM+SDR_OBJ
        add hl,de
        push hl
        pop ix
        pop de
        pop hl
        ret

sd_hlc:                         ; HL += C (A kept)
        push af
        ld a,l
        add a,c
        ld l,a
        jr nc,sdh1
        inc h
sdh1:
        pop af
        ret

x_sd_tick:                      ; (frame.asm's cr_tick, maps 2-7) each tick, after the enemies (close_any):
        if (J4B | J5B) == 0     ; (jy5: in FAR40 it has moved before the objects, msx/v9k/v9gate4.asm J4_PK; nf5: FAR44)
        call w3_tick            ; (F7c: weapon 3's shot)
        endif
        call df_fly             ; (b4h: a flying drum moves first, as task_18's solid_fly in the ticks after
                                ; its punch's; its box to draw from where the tick leaves it)
        if J4B | J5B            ; (hw61r) and the rifle sniper's rifle in the air ($1BE20: task_18 moves it before it asks who is
        ld a,FAR10_BANK         ; near it and who takes it): msx/far10.asm, from the cartridge. In dmk10's room, below
        ld hl,X10_x_rfly
        call fx_far
        endif
        call sdt_go
        if J4B                  ; (jy10) on map 4 both in the rules' page (msx/v9k/v9rul4.inc), by their own banks' way
        ld hl,X10_x_an10-RS10
        ld a,FAR10_BANK
        call fx_far
        ld hl,X12_x_prs12-RS12
        ld a,FAR12_BANK
        call fx_far
        else
        if J5B == 0             ; (nf5: map 3 has neither)
        ld a,(st_map)           ; (C1) maps 6-7 have no animated scenery (tools/levelprops.py ANIM_STAGES: maps 4 and
        cp 6                    ;   5 only, no solid of kind 3): x_an10's scan of their solids is skipped there (0.3 ms
        jr nc,sdt_na            ;   a tick on mapa 8's course, SPD1's; the same RAM, the same pictures)
        ld a,an10&255           ; (F7t1: the animated scenery, msx/far10.asm x_an10)
        call f10c
sdt_na:
        ld a,(st_map)           ; (PACE1: x_prs10 returns at once off map 4)
        cp 4
        jr nz,sdt_np
        ld a,prs10&255          ; (F7t2a: map 4's presses, msx/press.asm in FAR12 through FAR10's x_prs10; in the game
        call f10c               ; since F7t3k, drawn within the lift's 18 px lag on the five machines' frames)
        endif
        endif
sdt_np:
        if (J4B | J5B) == 0     ; (hw61r: it makes rows of the V9958's sprites, which rounds 4 and 5 do not show: msx/v9k/v9pic4.asm)
        ld a,dmk10&255          ; (F7c: a dropped pickup's marker, msx/far10.asm x_dmk10)
        call f10c
        endif
        if M6_ON                ; (M6b3b) the fighters' stream and tables: msx/far28.asm
        ld a,FAR28_BANK
        if J8B                  ; (oc8) in the rules' page (msx/v9k/v9rul8.inc)
        ld hl,X28_x_ff_tick-RS8_28
        else
        ld hl,ff_tick28
        endif
        else
        ld a,FAR23_BANK         ; (F10b) map 5's fixed fighters (msx/far23.asm)
        ld hl,ff_tick23
        endif
        call fx_far
        jp df_want
sdt_go:                         ; each object: his punch, his body, its time, then its drawing and its
m3h_tk: call m3_tk              ; marker (m2h3: cr_tk + 1 there, map 2's phase and b14's pending break: msx/far6.asm)
        nop
        xor a
        ld (mk_n),a
        ld a,(cr_jk+1)
        or a
        ret z
        ld c,0
        ld ix,PAL_RAM+SDR_OBJ
sdt0:   ld de,(rx)              ; (m2pf2) his x, and B the objects left, read again after each object near him
        ld a,(cr_jk+1)
        sub c
        ld b,a
sdt1:                           ; (an object 256 px or more from him across does nothing this tick: the
        ld l,(ix+SO_X)          ; arcade drops a solid that far from the view's centre; his punch, his body
        ld h,(ix+SO_X+1)        ; and the bars' 64 px never reach it, and its state is on the pages)
        or a
        sbc hl,de
        inc h
        ld a,h
        cp 2
        jr c,sdt_n
        ld hl,SO_LEN            ; (m2pf2) a far one: the next at once, sd_tix and the count not touched
        ex de,hl
        add ix,de
        ex de,hl
        inc c
        djnz sdt1
        ret
sdt_n:  ld (sd_tix),ix
        ld a,(ix+SO_KIND)
        or a
        call z,sd_punch
        cp 1
        call z,sd_pick
        if J8B == 0             ; (oc4: round 8's tick before the objects, x_w3b6)
        cp 2
        call z,sd_bar
        endif
        call sd_show
        call sd_mark
sdt2:
        ld ix,(sd_tix)
        ld de,SO_LEN
        add ix,de
        inc c
        ld a,(cr_jk+1)
        cp c
        jr nz,sdt0
        ret

; --- (b4h) the flying drum, SO-05 (V, REA; build/archive/m2/f5/b4g.md 3): solid_draw ($19FAE) turns a broken drum
; $C into $F when its x is left of his ($FFB238), else $E, and solid_fly ($1A1B2) moves it in the same tick: x + 12
; ($E) or - 12 ($F), y - 6, every tick after; it never falls, meets nothing (solid_punch returns for $E and $F; no
; probe's box: ground_probe's 14 entries end at $D) and scores nothing more; solid_gone ($1A33A) ends it when its x or
; y is 256 px or more from the view's centre (the arcade's camera + 128: cam_x + 384, cam_y + 128). MAME (walk r4):
; ticks 387-405 from (860, 449) to (1076, 341), gone at 406; drum 5 (1132, 705) to (1348, 597).
df_start:                       ; IX -> the drum (C its index): it flies (IX, C kept)
        push ix
        ld l,(ix+SO_X)
        ld h,(ix+SO_X+1)
        ld e,(ix+SO_Y)
        ld d,(ix+SO_Y+1)
        ld ix,PAL_RAM+SDR_DF
        ld (ix+DFL_X),l
        ld (ix+DFL_X+1),h
        ld (ix+DFL_Y),e
        ld (ix+DFL_Y+1),d
        ld (ix+DFL_OBJ),c
        ld de,(rx)
        or a
        sbc hl,de
        ld a,0
        adc a,a                 ; (x - his: a borrow, $F)
        ld (ix+DFL_F),a
        ld (ix+DFL_ON),1
        call df_move
        pop ix
        ret
df_fly:                         ; (x_sd_tick's start) its move, then its end
        ld ix,PAL_RAM+SDR_DF
        ld a,(ix+DFL_ON)
        or a
        ret z
        call df_move
        ld l,(ix+DFL_X)         ; x - (cam_x + 384), then y - (cam_y + 128): 256 or more either way, gone
        ld h,(ix+DFL_X+1)
        ld de,(cam_x)
        or a
        sbc hl,de
        ld de,-384
        add hl,de
        call dff_far
        jr nc,dff_off
        ld l,(ix+DFL_Y)
        ld h,(ix+DFL_Y+1)
        ld de,(cam_y)
        or a
        sbc hl,de
        ld de,-128
        add hl,de
        call dff_far
        ret c
dff_off:
        ld (ix+DFL_ON),0
        ret
dff_far:                        ; HL signed: C when -256 < HL < 256
        bit 7,h
        jr z,dff1
        ld a,l
        cpl
        ld l,a
        ld a,h
        cpl
        ld h,a
        inc hl
dff1:
        ld a,h
        cp 1
        ret
df_move:                        ; IX -> its state: x + 12 ($E) or - 12 ($F), y - 6
        ld l,(ix+DFL_X)
        ld h,(ix+DFL_X+1)
        ld de,12
        ld a,(ix+DFL_F)
        or a
        jr z,dfm1
        ld de,-12
dfm1:
        add hl,de
        ld (ix+DFL_X),l
        ld (ix+DFL_X+1),h
        ld l,(ix+DFL_Y)
        ld h,(ix+DFL_Y+1)
        ld de,-6
        add hl,de
        ld (ix+DFL_Y),l
        ld (ix+DFL_Y+1),h
        ret
; Its box to draw (msx/drumvdp.asm df_tick reads it): the arcade's 32 x 48 picture from x - 15 and y - 23 (tools/msxdrum.py:
; MXC06 draws the record $1B27A's columns there), its DF_H lines (from DF_R0 0) wholly in the play field's (gy_line's rule;
; else none), its columns those of the 32 the page shown holds (the V9958's drawn columns, the V9938's d_base + 0-255:
; at the view's edge it shows in part, as the arcade's sprites; none left, none).
df_want:
        ld ix,PAL_RAM+SDR_DF
        ld (ix+DFL_NW),0
        ld a,(ix+DFL_ON)
        or a
        ret z
        ld l,(ix+DFL_Y)
        ld h,(ix+DFL_Y+1)
        ld de,-23
        add hl,de
        ld (ix+DFL_NY),l        ; (its page line: the low byte of y - 23, (y - 23 - 256) mod 256)
        ld a,l                  ; (F7a) never across the ring's line 255 (the vertical maps: its copies do not
        add a,DF_H-1            ; wrap; map 4's wall-top drums fly through it): not drawn that tick, the rule of
        ret c                   ; the bike, the grenade and the explosion (docs/FULL_PORT_PLAN.md 7)
        ld de,(v_eby)
        or a
        sbc hl,de
        ld de,-7
        add hl,de
        ret nc                  ; (its top - the view's first line: from 0 to PLAY_H - DF_H)
        ld a,h
        or a
        ret nz
        ld a,l
        cp PLAY_H-DF_H+1
        ret nc
        ld l,(ix+DFL_X)         ; P = x - 15 - 256: the picture's map x
        ld h,(ix+DFL_X+1)
        ld de,-271
        add hl,de
        push hl
        ld a,(is9958)           ; DE = the page's first map x, BC = past its last
        or a
        jr z,dfw38
        ld a,(col_lo)
        call dfw_x16
        ex de,hl
        ld a,(col_hi)
        inc a
        call dfw_x16
        ld b,h
        ld c,l
        jr dfw0
dfw38:
        ld de,(d_base)
        ld hl,256
        add hl,de
        ld b,h
        ld c,l
dfw0:
        pop hl                  ; HL = P
        push hl
        or a
        sbc hl,de
        add hl,de
        jr nc,dfw1
        ex de,hl                ; (P left of the page: from its first x)
dfw1:
        ex (sp),hl              ; (SP) = its left, HL = P
        ld de,32
        add hl,de
        push hl
        or a
        sbc hl,bc
        pop hl
        jr c,dfw2
        ld h,b                  ; (past the page's last: to it)
        ld l,c
dfw2:
        pop de                  ; DE = its left, HL = past its right
        or a
        sbc hl,de
        ret c
        ret z
        ld a,h
        or a
        ret nz
        ld (ix+DFL_NW),l
        ld (ix+DFL_NX),e
        ld (ix+DFL_NX+1),d
        ld a,e                  ; its first column: left - P = left - x + 271
        sub (ix+DFL_X)
        add a,15
        ld (ix+DFL_NS),a
        ret
dfw_x16:                        ; HL = A x 16
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ret

sd_st:                          ; C = an object: HL -> its state, A = it (SPD5: the sum without sd_hlc's call; the
        push af                 ; flags kept, as sd_hlc kept them)
        ld a,c
        add a,0+(H_BLK+SDO_ST)&255
        ld l,a
        adc a,0+(H_BLK+SDO_ST)/256
        sub l
        ld h,a
        pop af
        ld a,(hl)
        ret

sd_box:                         ; IX -> an object: bx_b = its box, centre (x, y + DE), half (B, A) (C kept)
        push hl
        ld l,(ix+SO_X)
        ld h,(ix+SO_X+1)
        ld (bx_b),hl
        ld l,(ix+SO_Y)
        ld h,(ix+SO_Y+1)
        add hl,de
        ld (bx_b+2),hl
        ld (bx_b+5),a
        ld a,b
        ld (bx_b+4),a
        pop hl
        ret

sd_fist:                        ; (sd_punch, sd_bar) bx_b set: Z his fist misses it or he cannot punch (his
        ld a,(r_state)          ; states 2 on, aiming up); NZ it meets it (C kept)
        cp 2
        jr nc,sdf_no
        ld a,(r_aim)
        or a
        ret z
        push bc
        call fist_box
        call box_hit
        pop bc
        ret
sdf_no:
        xor a
        ret

sd_punch:                       ; IX -> a crate or a drum (C its index): his punch (solid_punch $1A59C); A
        call sd_st              ; kept as its kind (0)
        or a
        jr z,sdp_out
        ld de,0
        ld a,16
        ld b,a
        call sd_box
        call sd_fist
        jr z,sdp_out
        ld a,(r_f236)           ; punching: broken
        bit 1,a
        jr nz,sdp_brk
        ld a,1                  ; else his attack punches
        ld (close_any),a
sdp_out:
        xor a
        ret
sdp_brk:
m3h_brk: call m3_brk             ; (m2h3: sd_st's state 0 there; map 2's crates a tick later, b14: msx/far6.asm)
        nop
        nop
        ld a,00Bh               ; (sound $0B; a crate's explosion's $25 replaces it on FM 2)
        call sfx
        ld a,(ix+SO_TYPE)
        cp 00Ch
        jr nz,sdp_crate
        call df_start           ; (the drum: no explosion; it flies off, b4h)
        jr sdp_pts
sdp_crate:
        ld a,025h
        call sfx
        push bc
        ld l,(ix+SO_X)          ; its explosion (msx/boom.asm), at its x and y + 24
        ld h,(ix+SO_X+1)
        ld e,(ix+SO_Y)
        ld d,(ix+SO_Y+1)
        ex de,hl
        ld bc,24
        add hl,bc
        ex de,hl
        call sd_bmreq
        pop bc
        ld a,(ix+SO_NEXT)       ; its pickup: shown, its time not started
        cp 0FFh
        jr z,sdp_pts
        push bc
        ld c,a
m3h_pk: call m3_pk1             ; (m2h3: sd_st's state 1 there; map 2's a tick later, b14: msx/far6.asm)
        nop
        nop
        ld hl,H_BLK+SDO_PT
        call sd_hlc
        call sd_hlc
        xor a
        ld (hl),a
        inc hl
        ld (hl),a
        pop bc
sdp_pts:
        call sd_pts
        jr sdp_out

sd_bmreq:                       ; HL = x, DE = y: the crates' explosion asked of msx/boom.asm (msx/ram2.asm
        if J4B | J5B            ; bm_req's: the first of BM_Q0 and BM_Q1 free; none free, none)
        jp ex_spawn             ; (jy5) map 4: its table (msx/ram2.asm x4_exs)
        endif
        push hl
        ld hl,(BM_Q0)
        ld a,h
        or l
        ld hl,BM_Q0
        jr z,sbq1
        ld hl,(BM_Q1)
        ld a,h
        or l
        ld hl,BM_Q1
        jr z,sbq1
        pop hl
        ret
sbq1:
        pop bc
        ld (hl),c
        inc hl
        ld (hl),b
        inc hl
        ld (hl),e
        ret

sd_pts:                         ; IX -> an object: its points (none: none; C kept)
        ld e,(ix+SO_PTS)
        ld d,(ix+SO_PTS+1)
        ld a,d
        or e
        ret z
        push bc
        call score_de
        pop bc
        ret

sd_pick:                        ; IX -> a pickup (C its index): his body on it, else its time; A kept (1)
        call sd_st
        or a
        if J5B                  ; (the rifle's points below put spk_out past a jr)
        jp z,spk_out
        else
        jr z,spk_out
        endif
        push hl
        push bc
        call robo_body
        ld de,0
        ld a,8
        ld b,a
        if J5B                  ; (nf5) the rifle's box is 24 x 8 ($1B336's sixth: MAME n5n takes it at 1834, 27 px off)
        ld a,(ix+SO_TYPE)
        cp 5
        ld a,b
        jr nz,spk_bx
        ld b,24
spk_bx:
        endif
        call sd_box
        call box_hit
        pop bc
        pop hl
        jr z,spk_time
        ld (hl),0               ; taken (solid_pickup $1A450): its points, sound $0D, then by its type: 0 and
        ld a,00Dh               ; 1 weapons 1 and 2 with 30 rounds, 5 weapon 3 with 15 (F7a); 2 energy + 10
        call sfx                ; and 3 full, to the maximum (r_emax, UX1b); 4 the maximum + 8 (no clamp),
        ld a,(ix+SO_TYPE)       ; the POWER bar longer
        cp 2
        jr c,spk_w
        cp 5
        jr z,spk_w3
        ld hl,r_energy
        sub 3
        jr c,spk_e10
        jr nz,spk_max           ; (4)
        ld a,(r_emax)           ; (3)
        ld (hl),a
        jr spk_p
spk_max:
        ld hl,r_emax            ; (4) the maximum + 8 ($1A450: no clamp); the strip made again and drawn whole
        ld a,(hl)               ; (the bar's length and the time's place change: msx/hud.asm hud_lay)
        add a,8
        ld (hl),a
        push bc
        ld hl,h_shown
        ld b,32
spk_m1:
        ld (hl),0FFh
        inc hl
        djnz spk_m1
        pop bc
        ld a,0FFh
        ld (h_e),a
        jr spk_p
spk_e10:
        ld a,(hl)
        add a,10
        push hl
        ld hl,r_emax
        cp (hl)
        jr c,spk_e0
        ld a,(hl)
spk_e0:
        pop hl
spk_e1:
        ld (hl),a
        jr spk_p
spk_w3:
        if J5B                  ; (nf5) 1,000 points ($1B3FA's code for type 5: $1DBA + 4 x $2C; MAME n5kl 1834, n5s3 2058): the drop's record
        ld (ix+SO_PTS+1),010h   ; (msx/far10.asm x_drop10) has none, as round 4 keeps it
        endif
        ld a,3
        ld b,015h
        jr spk_w1
spk_w:
        inc a
        ld b,030h
spk_w1:
        ld (wp_kind),a
        ld (wp_cur),a           ; (type 0 weapon 1, type 1 weapon 2, type 5 weapon 3)
        ld a,b
        ld (wp_ammo),a
spk_p:
        call sd_pts
spk_out:
        ld a,1
        ret
spk_time:
        ld a,c                  ; (SPD5) HL = H_BLK+SDO_PT + 2 x C, sd_hlc's two sums without their calls (C the pickup;
                                ; A and the flags are not read after)
        add a,a
        add a,0+(H_BLK+SDO_PT)&255
        ld l,a
        adc a,0+(H_BLK+SDO_PT)/256
        sub l
        ld h,a
        ld e,(hl)
        inc hl
        ld d,(hl)               ; DE = its time, HL -> its high byte
        ld a,d
        or e
        jr nz,spk3
        push hl                 ; not started: is he near (solid_near: 64 x 112 px)?
        ld l,(ix+SO_X)
        ld h,(ix+SO_X+1)
        ld de,(rx)
        or a
        sbc hl,de
        call abs_hl
        ld de,64
        or a
        sbc hl,de
        pop hl
        jr nc,spk_out
        push hl
        ld l,(ix+SO_Y)
        ld h,(ix+SO_Y+1)
        ld de,(ry)
        or a
        sbc hl,de
        call abs_hl
        ld de,112
        or a
        sbc hl,de
        pop hl
        jr nc,spk_out
        ld de,SD_PWAIT+1
spk3:
        dec de
        ld a,d                  ; at 0: blinking (8000h + 192); at 8000h: gone
        or e
        jr nz,spk4
        ld de,08000h+SD_PBLINK
spk4:
        ld a,d
        cp 080h
        jr nz,spk5
        ld a,e
        or a
        jr nz,spk5
        ld (hl),a
        dec hl
        ld (hl),a
        call sd_st
        ld (hl),0
        jr spk_out
spk5:
        ld (hl),d
        dec hl
        ld (hl),e
        jr spk_out

sd_bar:                         ; IX -> a bar (C its index): its drop, its frames, his punch, its end; A kept (2)
        call sd_st
        or a
        jr z,sbr_out
        ld a,(ix+SO_HID)        ; killed: hidden, its ground there 2 ticks, then gone
        or a
        jr z,sbr1
        dec (ix+SO_HID)
        jr nz,sbr_out
        ld (hl),0
        jr sbr_out
sbr1:
        ld a,(ix+SO_T)
        or a
        jr nz,sbr_drop
        push hl                 ; not dropped: he within 64 px of its x and 48 of its y + 40 (sound $2A:
        ld l,(ix+SO_X)          ; an FM key-off, nothing to play)
        ld h,(ix+SO_X+1)
        ld de,(rx)
        or a
        sbc hl,de
        call abs_hl
        ld de,64
        or a
        sbc hl,de
        jr nc,sbr_no
        ld l,(ix+SO_Y)
        ld h,(ix+SO_Y+1)
        ld de,40
        add hl,de
        ld de,(ry)
        or a
        sbc hl,de
        call abs_hl
        ld de,48
        or a
        sbc hl,de
        jr nc,sbr_no
        pop hl
        ld (ix+SO_T),1          ; frame 2 in that tick
        ld (hl),2
        jr sbr_out
sbr_no:
        pop hl
sbr_out:
        ld a,2
        ret
sbr_drop:                       ; a frame every 2 ticks to its last; 10 ticks after the drop, a target
        inc a
        jr z,sbr_d1             ; (its count stays at 255)
        ld (ix+SO_T),a
sbr_d1:
        ld a,(ix+SO_T)          ; frame 2 + (ticks - 1) / 2, its last at most
        dec a
        srl a
        add a,2
        cp (ix+SO_NEXT)
        jr c,sbr_d2
        ld a,(ix+SO_NEXT)
sbr_d2:
        ld (hl),a
        ld a,(ix+SO_T)
        cp 11
        jr c,sbr_out
        if J5B
        call sbr_box
        else
        ld a,(hl)               ; his punch: its box in frame k, (x, y - 56 + 8k), half 8 x 8k
        add a,a
        add a,a
        add a,a
        push hl
        push af
        ld e,a
        ld d,0
        ld hl,-56
        add hl,de
        ex de,hl
        pop af
        ld b,8
        call sd_box
        pop hl
        endif
        call sd_fist
        jr z,sbr_nohit
        ld a,(r_f236)
        bit 1,a
        jr nz,sbr_hit
        ld a,1                  ; not punching: his attack punches
        if J8B
        ld (gr_close),a         ; (oc4: en_update takes it up into close_any)
        else
        ld (close_any),a
        endif
sbr_nohit:
        ld (ix+SO_HIT),0
        jr sbr_out
sbr_hit:
        ld a,(ix+SO_HIT)        ; once a punch
        or a
        jr nz,sbr_out
        inc (ix+SO_HIT)
m3h_bfl: call m3_bfl            ; (m2h3: sound $0B there; map 2's bar flash: msx/far6.asm)
        nop
        nop
        ld a,(ix+SO_HP)
        sub 4
        ld (ix+SO_HP),a
        jr z,sbr_kill
        jr nc,sbr_out
sbr_kill:                       ; killed: 400 points, its explosion at (x, y + 24), hidden at once
        if J8B                  ; (oc4) round 8's holds nobody from its last hit on (MAME n8q 422: struck, he walks on in 423)
        call sd_st
        ld (hl),0
        else
        ld (ix+SO_HID),2
        endif
sbr_k2: call sd_pts
        push bc
        if J5B                  ; (nf5: its explosion's $25: MAME n5q 2119)
        ld a,025h
        call sfx
        endif
        ld l,(ix+SO_X)
        ld h,(ix+SO_X+1)
        ld e,(ix+SO_Y)
        ld d,(ix+SO_Y+1)
        ex de,hl
        ld bc,24
        add hl,bc
        ex de,hl
        call sd_bmreq
        if J8B                  ; (oc4) the arcade's finds a free place in its table behind the bar's on 1F, 2F, 3F and 6F, so it has its turn at once
        jr nc,sbr_k3            ; and its second picture stands from the bar's end on (48 of 56 in fourteen of MAME's runs); on 4F and 5F none is
        ld a,e                  ; free there (25 of 26): picture 1 has its tick. DE = its y, the bar's + 24: 04DFh, 045Fh, 03DFh, 035Fh, 02DFh, 025Fh
        add a,a
        ld a,d
        adc a,0
        cp 3
        jr z,sbr_k3
        dec d                   ; (ot4) nor for map 7's one bar, y 01CFh (all eleven of MAME's runs that break it)
        jr z,sbr_k3
        ld a,l                  ; (msx/ram2.asm x4_exs: HL -> its entry's + 5)
        sub 5
        ld l,a
        ld (hl),2
        inc hl
        ld (hl),2
sbr_k3:
        endif
        pop bc
        jp sbr_out

        if J5B
sbr_box:                        ; HL -> the bar's frame k: bx_b = its box, (x, y - 56 + 8k), half 8 x 8k (HL kept)
        push hl
        ld a,(hl)
        add a,a
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,-56
        add hl,de
        ex de,hl
        ld b,8
        call sd_box
        pop hl
        ret
        endif
sd_show:                        ; C = an object, IX -> it: the state to draw (a pickup on its blink's off
        ld a,(cr_jk)            ; turns, a killed bar: 0) against the one on the pages: a redraw when they
        or a                    ; differ and no other is under way
        ret nz
        call sd_st
        ld b,a
        ld a,(ix+SO_HID)
        or a
        jr z,ssh1
        ld b,0
ssh1:
        ld a,(ix+SO_KIND)
        cp 1
        jr nz,ssh2
        ld a,c                  ; (SPD5) HL = H_BLK+SDO_PT+1 + 2 x C, sd_hlc's two sums without their calls (A and
        add a,a                 ; the flags are not read after; C an object, under SD_CAP)
        add a,0+(H_BLK+SDO_PT+1)&255
        ld l,a
        adc a,0+(H_BLK+SDO_PT+1)/256
        sub l
        ld h,a
        bit 7,(hl)
        jr z,ssh2
        ld a,(cr_tk)
        and 4
        jr z,ssh2
        ld b,0
ssh2:
        ld a,c                  ; (SPD5) HL = H_BLK+SDO_SH + C, sd_hlc's sum without its call (A and the flags
        add a,0+(H_BLK+SDO_SH)&255 ; are not read after)
        ld l,a
        adc a,0+(H_BLK+SDO_SH)/256
        sub l
        ld h,a
        ld a,(ix+SO_GW)         ; (F7c: a dropped pickup, SO_GW FFh, has no cells: no redraw)
        inc a
        jr nz,ssh3
        ld (hl),b
        ret
ssh3:
        ld a,(hl)
        cp b
        ret z
        ld (ix+SO_MP),b         ; the map's words take it at once (sd_hook); the job copies its cells
        ld a,b
        ld (cr_jst),a
        ld a,c
        inc a
        ld (cr_jk),a
        ld a,(cr_tk)            ; (F5x: its first tick, for tools/checkframe.py's lag)
        ld (sd_jt),a
        xor a
        ld (cr_jc),a
        ld (sd_mst),a           ; (F5x2)
        inc a
        ld (cr_js),a
        ret

sd_mark:                        ; C = an object, IX -> it: the ITEM marker (msx/m1far.asm mk_one's rule) over a
        ld a,(ix+SO_KIND)       ; crate that holds an item and then its pickup; one at a time (IX spent)
        if J5B                  ; (nf7) map 3: over the weapon that lies in the open from the start too (becomes $FE: solid_near
        dec a                   ; and solid_item_mark, $1A1EC and $1A2BC, ask for a type up to 10: MAME n5u 1146-1651), as over
        jp z,smk_p              ; a crate, by a byte of its own
        inc a
        else
        or a
        endif
        ret nz
        ld a,(ix+SO_NEXT)
        cp 0FFh
        ret z
        ld e,a                  ; E = its pickup
        push de
        call sd_st
        ld b,0                  ; B: 40h its pickup, 0 its crate
        or a
        jr nz,smk1
        push bc
        ld c,e
        call sd_st
        pop bc
        or a
        jp z,smk_out
        ld b,040h
smk1:
        ld a,c                  ; (SPD5) HL = H_BLK+SDO_MK + C, sd_hlc's sum without its call (A and the flags
        add a,0+(H_BLK+SDO_MK)&255 ; are not read after)
        ld l,a
        adc a,0+(H_BLK+SDO_MK)/256
        sub l
        ld h,a
        ld a,(hl)
        and 040h
        cp b
        jr z,smk2
        ld (hl),b               ; another object (the crate broken): its marker off, solid_near's test from
        jp smk_out              ; the next tick
smk2:
        bit 6,b
        jr z,smk3
        pop de
        push de
        push bc
        ld c,e
        call sd_ix              ; IX -> its pickup
        pop bc
smk3:
        ld e,(ix+SO_X)
        ld d,(ix+SO_X+1)
        bit 7,(hl)
        jr nz,smk5
        push hl
        ld hl,(rx)              ; solid_near: |x - his x| < 64 and |y - his y| < 112
        or a
        sbc hl,de
        call abs_hl
        ld de,64
        or a
        sbc hl,de
        jp nc,smk_no
        ld l,(ix+SO_Y)
        ld h,(ix+SO_Y+1)
        ld de,(ry)
        or a
        sbc hl,de
        call abs_hl
        ld de,112
        or a
        sbc hl,de
        jr nc,smk_no
        pop hl
        ld a,(hl)
        or 084h                 ; on, b = 4
        ld (hl),a
smk5:
        bit 3,(hl)
        jr nz,smk6
        ld a,(cr_tk)
        and 3
        jr nz,smk6
        dec (hl)
        ld a,(hl)
        and 7
        jr nz,smk6
        set 3,(hl)
smk6:
        ld a,(cr_tk)
        and 8
        jr nz,smk_out
        bit 6,(hl)
        jr z,smk7
        pop de                  ; a pickup on its blink's off turns: not drawn
        push de
        push hl
        push bc
        ld c,e
        ld a,c                  ; (SPD5) HL = H_BLK+SDO_PT+1 + 2 x C, sd_hlc's two sums without their calls (C its pickup, SO_NEXT;
                                ; A and the flags are not read after)
        add a,a
        add a,0+(H_BLK+SDO_PT+1)&255
        ld l,a
        adc a,0+(H_BLK+SDO_PT+1)/256
        sub l
        ld h,a
        ld a,(hl)
        pop bc
        pop hl
        bit 7,a
        jr z,smk7
        ld a,(cr_tk)
        and 4
        jr nz,smk_out
smk7:
        ld a,(mk_n)
        or a
        jr nz,smk_out
        ld a,(hl)
        and 7
        add a,a
        ld b,a                  ; B = 2b
        ld l,(ix+SO_X)
        ld h,(ix+SO_X+1)
        ld de,-7
        add hl,de
        ld (mk_wx),hl
        ld l,(ix+SO_Y)
        ld h,(ix+SO_Y+1)
        push hl
        ld de,-15
        add hl,de
        ld e,b
        ld d,0
        or a
        sbc hl,de
        ld (mk_wy),hl           ; $165's top: y - 15 - 2b
        pop hl
        inc hl
        add hl,de
        ld (mk_wy+2),hl         ; $166's: y + 1 + 2b
        ld a,2
        ld (mk_n),a
smk_out:
        pop de
        ret
smk_no:
        pop hl
        jr smk_out
        if J5B
smk_p:  ld a,(ix+SO_NEXT)
        cp 0FEh
        ret nz                  ; (a crate's: its label is its crate's)
        push de
        ld b,0
        call sd_st
        or a
        jp nz,smk1
        jr smk_out              ; taken, or its time over
        endif

x_sd_feed:                      ; (feed_step's cr_feed, the VDP idle) the redraw job's next command: the cells
        ld a,(rj_on)            ; under object cr_jk - 1 whose tile changes, each onto the page being built,
        or a                    ; then onto the shown one or the ring (fo_where), an HMMM from the tile cache
        jr z,sdf_in             ; a call. NZ: one issued; Z: the job done (the state is on the pages), or
        xor a                   ; waiting: a row job pending (its row's tiles come from map_word). b6e: the
        ret                     ; wait said NZ until b6e, and feed_step, taking NZ for a command issued,
sdf_in:                         ; never reached the row job behind it: the row job and the redraw waited for
        ld a,(sh_8)             ; each other (a row a 256 VBLs, at fs0a's sd_wv), the scroll stood still: the
        ld (sd_s8),a            ; V9958's ring showed stale columns, the V9938's camera held. Its
sdf_again:                      ; temporaries are the overlay's (sd_s8, sd_tbc, sd_thl, sd_k1s), not the
        ld a,(cr_jk)            ; stack: feed_step's callers are deep, and the VBL's sound under them
        dec a                   ; reaches F32Ah on the C-BIOS MSX2, 3 bytes over vm_rq
        ld c,a
        ld a,(sd_bank)          ; (F7t1d: mapped again before each of a burst's commands, C set: tc_get's load,
        call map8               ; tc_load, maps its strip at 8000h; the burst read its next cell from that
        call sdf_go             ; strip, found no cell of the object and ended, its last cell's other copy
        jr c,sdf_again          ; never made: the Expert's last roller cell old on the shown page)
        push af
        ld a,(sd_s8)
        call map8
        pop af
        ret
sdf_go:                         ; C = the object, the blob at 8000h
        ld a,(sd_rb)            ; (F7t1c) the animated scenery's cells change in one picture, as the arcade's: at
        or a                    ; its job's start, with no picture waiting (show_pending: the VBL would show the
        jr nz,sdf_g0            ; cells half drawn), a dry pass (sd_rb 1: every cell free of the VDP objects'
        ld a,(cr_js)            ; pictures, sd_meet), then the real one (2), each command issued as the last
        dec a                   ; ends (sdf_cmd), the main program held till the job is done: no picture comes
        ld b,a                  ; between (F7t1b: 5 of 89 pictures showed the rollers' cells in two frames)
        ld a,(cr_jc)
        or b
        jr nz,sdf_g0
        ld a,c
        add a,a
        add a,a
        add a,a
        add a,a
        ld l,a
        ld h,0
        ld de,PAL_RAM+SDR_OBJ+SO_KIND
        add hl,de
        ld a,(hl)
        sub 2                   ; (F5x: the bars too, kind 2: a bar's frame never shown half drawn)
        cp 2
        jr c,sdf_g3
        cp 3                    ; (F10b4: the fixed fighters, kind 5: their own job, msx/far23.asm x_ff_job, which
        jr nz,sdf_g0            ; draws only the changed fighters' cells, each tested once; F10b's walk here took two
        if M6_ON                ; (M6b3b) the fighters' stream and tables: msx/far28.asm
        ld a,FAR28_BANK
        ld hl,ff_job28
        else
        ld a,FAR23_BANK         ; sdf_tile and four sd_meet a cell)
        ld hl,ff_job23
        endif
        jp fx_far
sdf_g3:
        ld a,(show_pending)
        or a
        jp nz,sdf_wait
        inc a
        ld (sd_rb),a
sdf_g0:
        ld a,(cr_jc)
        or a                    ; (PACE2, B3) the walk's start (the job's first call, or its burst's real pass): its
        call z,sdf_rng          ; own cells' range
        ld b,a                  ; B = the cell, HL -> it
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        ld e,l
        ld d,h
        add hl,hl
        add hl,de
        ld de,(sd_cell)
        add hl,de
sdf1:
        ld a,(sd_nc)
        cp b
        jp z,sdf_done
        jp c,sdf_done
        inc hl
        inc hl
        ld a,(hl)               ; k1
        cp c
        jr z,sdf_m2
        inc hl
        ld a,(hl)               ; k2 (a bar's cell: 80h on, never an object's index)
        dec hl
        cp c
        jr z,sdf_m2
        dec hl
        dec hl
sdf_next:
        ld de,SC_LEN
        add hl,de
        inc b
        ld a,b
        ld (cr_jc),a
        ld a,1
        ld (cr_js),a
        jr sdf1
sdf_rng:                        ; (PACE2, B3) A = 0, C = the object, the blob at 8000h: A = cr_jc = its first cell,
        ld hl,(sd_cell)         ; sd_nc its cells' end (sdf1's only bound), from the pair at sd_cell - 2 SD_CAP + 2C
        ld de,-2*SD_CAP         ; (tools/mkrom.py solids_blob checks that the walk's test meets no cell of C
        add hl,de               ; outside it: cr_jc keeps its meaning, the same cells are copied in the same order;
        ld e,c                  ; only other objects' cells before and after go unwalked. 0, 0: none)
        ld d,a
        add hl,de
        add hl,de
        ld a,(hl)
        inc hl
        ld e,(hl)
        ld hl,sd_nc
        ld (hl),e
        ld (cr_jc),a
        ret
sdf_m2:                         ; (HL -> k1; F10b4: the fighters' cells never come here, msx/far23.asm x_ff_job)
        dec hl
        dec hl
sdf_mine:                       ; HL -> the cell: its tile on the pages (SDO_SH) and in the map's words (SO_MP)
        ld (sd_tbc),bc
        ld (sd_thl),hl
        ld de,H_BLK+SDO_SH
        call sdf_tile
        ld (cr_tile),de
        ld hl,(sd_thl)
        ld de,0
        call sdf_tile           ; (DE 0: SO_MP)
        ld bc,(sd_tbc)
        ld hl,(cr_tile)
        or a
        sbc hl,de
        ld hl,(sd_thl)
        jr z,sdf_next           ; the same: not copied
        ld (cr_tile),de
        ld a,(hl)               ; its column and row
        ld (cr_strip+3),a
        push hl
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld (cr_strip),hl        ; (as a play-field object's strip for fo_where: its map x, width, column)
        pop hl
        ld a,16
        ld (cr_strip+2),a
        inc hl
        ld a,(hl)
        dec hl
        ld (cr_row),a
        ld a,(st_flags)         ; (the vertical maps: its row drawn, dr0 to dr1; else its row's job draws it)
        rrca
        jr nc,sdf_rok
        ld a,(cr_row)
        ld de,dr0
        ex de,hl
        cp (hl)
        ex de,hl
        jp c,sdf_side
        ld de,dr1
        ex de,hl
        cp (hl)
        ex de,hl
        jr z,sdf_rok
        jp nc,sdf_side
sdf_rok:
        push bc
        push hl
        ld a,mt10&255           ; (b4g) under a box drawn by the VDP, or a job of theirs half done: not now
        call f10c               ; (msx/far10.asm sd_meet; F7t1c)
        pop hl
        pop bc
        jr z,sdf_free
        ld a,(sd_rb)            ; (F7t1c: a burst's pass starts again from its first cell)
        or a
        jr z,sdf_wait
        xor a
        ld (sd_rb),a
        ld (cr_jc),a
        inc a
        ld (cr_js),a
sdf_wait:
        ld a,(vbl_count)        ; (fs0 tries again at the next VBL)
        ld (sd_wv),a
        xor a                   ; (Z, nothing issued and the job not done: feed_step goes on to its other work;
        ld (sd_mst),a           ; the same cell and side next time, from its start: F5x's sd_mst)
        ret
sdf_free:
        ld a,(sd_rb)            ; (F7t1c: the dry pass issues nothing)
        dec a
        jp z,sdf_side
        ld a,(sd_mo)            ; (F5x) under the mover's box drawn and nothing else: its part into the mover's
        or a                    ; cache, the rest onto the pages (msx/mcell_far.asm)
        jp nz,sdf_mc
        push bc
        push hl
        ld ix,cr_strip
        ld a,(cr_js)
        call sd_fw              ; Z: that page shows it, DE = its x there, fo_pg the page
        pop hl
        pop bc
        jp nz,sdf_side
        ld (cr_cb+4),de         ; DX
        ld a,(cr_row)
        add a,a
        add a,a
        add a,a
        add a,a
        ld (cr_cb+6),a          ; DY = 16 row, on its page
        ld a,(fo_pg)
        ld (cr_cb+7),a
        ld de,(cr_tile)
        call tc_get             ; A = its slot in the tile cache (as issue_tile)
        ld e,a
        and 15
        rlca
        rlca
        rlca
        rlca
        ld (cr_cb),a            ; SX = 16 (slot mod 16)
        ld a,e
        and 0F0h
        ld (cr_cb+2),a          ; SY = 512 + 16 (slot / 16)
        ld a,2
        ld (cr_cb+3),a
        ld hl,16
        ld (cr_cb+8),hl
        ld (cr_cb+10),hl
        xor a
        ld (cr_cb+1),a
        ld (cr_cb+12),a
        ld (cr_cb+13),a
        ld a,0D0h
        ld (cr_cb+14),a
        call sdf_adv
        ld hl,cr_cb
sdf_cmd:
        call vdp_cmd_go
        ld a,(st_map)           ; (F12c36) map 5 from its boss point: the cell into boss 5's band too (msx/boss5.asm
        cp 5                    ; b5_home takes the band once; every bf1 copy put it back over a solid's newer cells
        jr nz,sdf_ci            ; where the boss's box met them: F12c35 2; msx/mcell_far.asm x_sdb19, which issues
        ld a,(ED_PH)            ; its own command once this one ends: NZ or the burst's wait below as before)
        or a
        jr z,sdf_ci
        ld a,FAR19_BANK
        ld hl,sdb19
        call fx_far
sdf_ci:
        ld a,(sd_rb)            ; (F7t1c: the burst's real pass: the next command once this one ends)
        or a
        jr z,sdf_c1
sdf_cw:
        call vdp_busy
        rrca
        jr c,sdf_cw
        scf                     ; (C: x_sd_feed maps the blob again, sets C, the object, and comes back)
        ret
sdf_c1:
        or 1
        ret
sdf_mc:
        push bc
        ld ix,cr_strip          ; (as below: Z, that page shows the cell, DE its x there, fo_pg the page; given to
        ld a,(cr_js)            ; FAR19 in cr_cb+4..7, +7 FFh when not shown: msx/ramx.asm sd_fw maps FAR6 back)
        call sd_fw
        ld (cr_cb+4),de
        ld a,(fo_pg)
        jr z,sdm1
        ld a,0FFh
sdm1:
        ld (cr_cb+7),a
        ld a,FAR19_BANK
        ld hl,mc19
        call fx_far             ; (NZ: a command issued; Z: none, the next side or cell set)
        pop bc
        jp nz,sdf_ci
        jp sdf_go
sdf_side:                       ; not on that page: the next side, else the next cell
        call sdf_adv
        jp sdf_go
sdf_adv:
        ld hl,cr_js
        ld a,(hl)
        or a
        jr z,sda1
        dec (hl)
        ret
sda1:
        inc (hl)
        ld hl,cr_jc
        inc (hl)
        xor a                   ; (F5x2) the next cell: nothing of it in the mover's cache yet (msx/mcell_far.asm
        ld (sd_mst),a           ; sd_mst; a cell left through sdf_side kept bit 7 for the next one)
        ret
sdf_done:                       ; the state is on the pages
        ld a,(sd_rb)            ; (F7t1c) a dry pass done: every cell free, the real pass at once
        dec a
        jr nz,sdd1
        ld a,2
        ld (sd_rb),a
        xor a
        ld (cr_jc),a
        inc a
        ld (cr_js),a
        jp sdf_go
sdd1:
        xor a
        ld (sd_rb),a
        ld hl,H_BLK+SDO_SH
        call sd_hlc
        ld a,(cr_jst)
        ld (hl),a
        xor a
        ld (cr_jk),a
        ret

; --- (b4g) sd_meet, the cells' wait under a VDP object's picture: msx/far10.asm (F7t1c moved it there for room;
; msx/solids.asm calls it through f10c, entry mt10).

sdf_tile:                       ; HL -> a cell (8000h mapped), DE = H_BLK + SDO_SH (its objects' states on the
        inc hl                  ; pages) or 0 (their states in the map's words, SO_MP): DE = its tile (BC, HL
        inc hl                  ; spent; no stack beyond its call)
        ld a,(hl)               ; k1
        call sdf_state
        ld (sd_k1s),a
        inc hl
        ld a,(hl)               ; k2
        inc hl
        cp 0FFh
        jr z,sft_one
        bit 7,a
        jr z,sft_two
        and 07Fh                ; a bar's cell i: f <= i its background, f = i + 1 its foot, else its shaft
        ld b,a
        ld a,(sd_k1s)
        sub b
        jr z,sft_t
        jr c,sft_bg
        dec a
        ld a,1
        jr z,sft_t
        inc a
        jr sft_t
sft_bg:
        xor a
        jr sft_t
sft_two:
        call sdf_state
        neg                     ; (F10b2: 2 bytes less) k2 present: 2
        sbc a,a
        and 2
sft_k1:
        ld b,a
        ld a,(sd_k1s)
        or a
        ld a,b
        jr z,sft_t
        inc a
        jr sft_t
sft_one:                        ; (one object: its state, absent 0, present 1; F7t1: the animated scenery's frame
        ld a,(sd_k1s)           ; 0-3)
sft_t:
        add a,a
        ld c,a
        ld b,0
        add hl,bc
        ld e,(hl)
        inc hl
        ld d,(hl)
        ret
sdf_state:                      ; A = an object, DE = the states' array or 0 (SO_MP): A = its state (HL, DE
        ld c,a                  ; kept; BC spent)
        ld b,0
        ld a,d
        or e
        jr z,sfs_mp
        ex de,hl
        add hl,bc
        ld a,(hl)
        or a
        sbc hl,bc
        ex de,hl
        ret
sfs_mp:
        ex de,hl
        ld l,c
        ld h,b
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld bc,PAL_RAM+SDR_OBJ+SO_MP
        add hl,bc
        ld a,(hl)
        ld hl,0
        ex de,hl
        ret

x_sd_wallj:                     ; (msx/knock.asm, his knock-back: cr_prx his x before its move) a solid's
        ld hl,(rx)              ; ground box 12 px ahead of his feet and 3 up puts him back ($18BB2): Z when it
        ld de,(cr_prx)          ; did, or when he did not move; NZ else (map 1's cr_wall on the solids)
        or a
        sbc hl,de
        ret z
        ld hl,(rx)
        ld de,12
        jr nc,swj1
        ld de,-12
swj1:
        add hl,de
        push hl
        ld hl,(ry)
        ld de,-3
        add hl,de
        ex de,hl
        pop hl
        if J5B                  ; (nf5) any cell of the map that is not 0 too, a flight's as well ($18BB2 asks for the byte alone)
        push hl
        push de
        dec h                   ; BC = its column x 2, A its row
        ld a,l
        and 0F0h
        ld l,a
        srl h
        rr l
        srl h
        rr l
        srl h
        rr l
        ld b,h
        ld c,l
        dec d
        ld a,e
        srl d
        rra
        srl d
        rra
        srl d
        rra
        srl d
        rra
        call map_word           ; (its bits 9-15 the cell's 0-5 and 7, bit 8 the tile's)
        ld a,d
        and 0FEh
        pop de
        pop hl
        jr nz,swj2
        endif
        call sd_in
        ret nz
swj2:
        ld hl,(cr_prx)
        ld (rx),hl
        xor a                   ; (Z)
        if J5B == 0             ; (nf5: $18BD0 writes the whole part alone: the next knock starts from the fraction)
        ld (rx_f),a
        endif
        ret

x_sd_w2new:                     ; (shot_new, weapon 2: wp_cur 2) its shot (MAP2_TRUTH.md 4.9, 2.11): weapon 0's
        ld a,(wp_cur)           ; (F7c: weapon 3's, w3_new)
        cp 3
        jr z,w3_new
        xor a                   ; from the gun's muzzle with weapon 0's speeds, its code 8 + aim (RAM3's
        ld (wp_cur),a           ; shot_vel3; its two sprites: x_sd_w2d, F5's b4c; its own boxes,
        ld a,(r_nshots)         ; shot_boxes2), its slots' marks cleared (sh_hit: it goes through each
        ld b,a                  ; object once), one round of 30 (BCD); at none, weapon 0 again. One alive
        push bc                 ; (x_w_room); its sound $09 (r_attack: 60h + 2)
        call shot_new
        pop bc
        ld a,2
        ld (wp_cur),a
        ld a,(r_nshots)
        cp b
        ret z                   ; (no free slot)
        ld a,(ix+0)
        add a,8
        ld (ix+0),a
w2n_on:
        ld a,1                  ; (its picture: x_sd_w2d from the next picture on)
        ld (w2_on),a
        call w2_bit
        ld (hl),0
        if J5B                  ; (nf5) map 3's, three groups (J5_HIT); (om4) map 5's (J7_HIT)
        if J78
        ld de,J7_HIT-sh_hit
        else
        ld de,J5_HIT-sh_hit
        endif
        add hl,de
        xor a
        ld (hl),a
        inc hl
        inc hl
        inc hl
        ld (hl),a
        inc hl
        inc hl
        inc hl
        ld (hl),a
        if J8B                  ; (oc4) and the fixed fighters' three (msx/far28.asm ffh_sh)
        ld de,J8_FM-J7_HIT-6
        add hl,de
        ld (hl),a
        inc hl
        inc hl
        inc hl
        ld (hl),a
        inc hl
        inc hl
        inc hl
        ld (hl),a
        if NSHOTS-3
        error "msx/solids.asm: J8_FM's groups are not three bytes each"
        endif
        endif
        endif
        if J4B                  ; (jy5) map 4: the crowd slots' marks of this shot too (msx/ram.inc J4_HIT)
        ld de,J4_HIT-sh_hit
        add hl,de
        xor a
        ld (hl),a
        inc hl
        inc hl
        inc hl
        ld (hl),a
        if NSHOTS-3
        error "msx/solids.asm: J4_HIT's second run is not three bytes on"
        endif
        endif
        ld a,(wp_ammo)
        sub 1
        daa
        ld (wp_ammo),a
        ret nz
        xor a                   ; none left: weapon 0
        ld (wp_cur),a
        ld a,080h
        ld (wp_ammo),a
        ret

w3_new:                         ; (F7c; shot_new, wp_cur 3: player_attack's $185EE takes player_shot_0 $185FE for
        xor a                   ; weapon 3 too) weapon 0's shot from the gun's muzzle, its code 48 + its direction
        ld (wp_cur),a           ; (the aim x 2, shot_w3's +$A): RAM3's shot_vel3 at 16 + the direction holds weapon
        ld a,(r_nshots)         ; 1's speeds, $11362[7] = 14336, weapon 3's ($11222); moved by w3_tick, drawn by
        ld b,a                  ; x_sd_w2d (kinds 5-9), once through each object (sh_hit); one round of its 15;
        push bc                 ; its sound $0A (r_attack: 60h + 3)
        call shot_new
        pop bc
        ld a,3
        ld (wp_cur),a
        ld a,(r_nshots)
        cp b
        ret z
        ld a,(ix+0)
        if J5B                  ; (nf5) weapon 3's own muzzle: $186B2 takes the second half of $186F4 (MAME n5n, n5w: 24 px ahead
        ld l,a                  ; of weapon 0's, so that the ball is out of reach two ticks sooner and the next press fires)
        ld h,0
        add hl,hl
        ld de,w3_mz
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        push de
        ld a,e
        ld l,(ix+2)
        ld h,(ix+3)
        call add_signed
        ld (ix+2),l
        ld (ix+3),h
        pop af                  ; (its y's)
        ld l,(ix+5)
        ld h,(ix+6)
        call add_signed
        ld (ix+5),l
        ld (ix+6),h
        ld a,(ix+0)
        endif
        add a,a
        add a,48
        ld (ix+0),a
        if J5B
        jp w2n_on
w3_mz:  db 0,-24, 8,-8, 24,1, 0,0, 0,0, 0,0, -24,1, -12,-10     ; by aim: past weapon 0's (msx/shots.asm muzzle)
        else
        jr w2n_on
        endif

; --- (F7c) weapon 3's shot each tick (shot_w3 $114E2, state 0; x_sd_tick's start: after the enemies' hits, as
; shots_move comes after them): its age + 1 (+$C), x and y + its speed (shot_move: weapon 1's, by its direction),
; gone off the view by shot_offscreen with 288 against weapon 0's 304 (here shots_move's bounds, 16 px short on the
; right and at the bottom), no ground test (shot_fly's is not run), then $3318: the first crate or drum whose box
; (half 16 x 16, sd_punch's) its box (0, 0, 24, 24) meets is broken as by his punch (+$14 bit 0, then solid_punch's
; break: inferred from $33B4, types 6-12, the crates and the drum)
w3_tick:
        ld ix,shots
        ld b,NSHOTS
w3t1:
        ld a,(ix+0)
        cp 0FFh
        if J4B | J5B
        jp z,w3t9
        cp 48
        jp c,w3t9
        else
        jr z,w3t9
        cp 48
        jr c,w3t9
        endif
        push bc
        inc (ix+7)
        and 31
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,shot_vel3
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push hl
        push ix
        pop hl
        inc hl
        call add_88             ; x
        pop hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        push ix
        pop hl
        ld bc,4
        add hl,bc
        call add_88             ; y
        if J4B | J5B            ; (jy5) map 4: shot_w3's own range ($11530, shot_offscreen $11376 with 288): (the camera, the
        ld l,(ix+2)             ; camera + 288] on both axes
        ld h,(ix+3)
        ld de,(cam_x)
        or a
        sbc hl,de
        ld de,-(WORLD_X0+1)
        call w3_rng
        jr nc,w3_kill
        ld l,(ix+5)
        ld h,(ix+6)
        ld de,(cam_y)
        or a
        sbc hl,de
        ld de,-1
        call w3_rng
        jr nc,w3_kill
        call w3_box
        jr w3t8
        else
        ld l,(ix+2)
        ld h,(ix+3)
        ld de,(cam_x)
        or a
        sbc hl,de
        ld de,WORLD_X0+8
        or a
        sbc hl,de
        jr c,w3_kill
        ld de,256-16
        sbc hl,de
        jr nc,w3_kill
        ld l,(ix+5)
        ld h,(ix+6)
        ld de,(v_shy)
        or a
        sbc hl,de
        jr c,w3_kill
        ld de,256-16
        sbc hl,de
        jr nc,w3_kill
        call w3_box
        jr w3t8
        endif
        if J4B | J5B
w3_rng:                         ; C when HL + DE is 0 to 287 (unsigned)
        add hl,de
        ld de,288
        or a
        sbc hl,de
        ret
        endif
w3_kill:
        ld (ix+0),0FFh
        ld hl,r_nshots
        dec (hl)
w3t8:
        pop bc
w3t9:
        ld de,SHOT_LEN
        add ix,de
        if J4B | J5B
        dec b
        jp nz,w3t1
        else
        djnz w3t1
        endif
        ret
w3_box:                         ; IX -> weapon 3's shot: the first intact crate or drum its box meets, broken
        ld a,(cr_jk+1)
        or a
        ret z
        ld l,(ix+2)
        ld h,(ix+3)
        ld (bx_a),hl
        ld l,(ix+5)
        ld h,(ix+6)
        ld (bx_a+2),hl
        ld hl,24*256+24
        ld (bx_a+4),hl
        push ix
        ld c,0
        ld ix,PAL_RAM+SDR_OBJ
w3b1:
        ld a,(ix+SO_KIND)
        or a
        if J5B
        jr nz,w3bar
        else
        jr nz,w3b8
        endif
        call sd_st
        or a
        jr z,w3b8
        ld de,0
        ld a,16
        ld b,a
        call sd_box
        call box_hit
        jr z,w3b8
        call sdp_brk
        jr w3b9
w3b8:
        ld de,SO_LEN
        add ix,de
        inc c
        ld a,(cr_jk+1)
        cp c
        jr nz,w3b1
w3b9:
        pop ix
        ret
        if J8B
x_w3b6: call w3_tick            ; (oc4; msx/v9k/v9gate5.asm j5i_pk) weapon 3's shot, then the bars, both before the objects' ticks: in the
        ld a,(cr_jk+1)          ; arcade's table a bar stands before most of those near it (166 to 61 in fourteen of its runs), so they meet
        or a                    ; the frame that it takes in the same tick (MAME n8q 1424: a robot turned back at the one that closes)
        ret z
        ld c,0
        ld ix,PAL_RAM+SDR_OBJ
w3b61:  ld a,(ix+SO_KIND)
        cp 2
        push ix
        call z,sd_bar
        pop ix
        ld de,SO_LEN
        add ix,de
        inc c
        ld a,(cr_jk+1)
        cp c
        jr nz,w3b61
        ret
        endif
        if J5B
w3bar:  dec a                   ; (nf5) the bar that has dropped: one of its shots takes all its 8 of energy and flies on (MAME n5b3 2259:
        jr z,w3b8               ; the explosion at (1255, 496), $25, 400 points, gone 2 ticks later)
        call sd_st
        or a
        jr z,w3b8
        ld a,(ix+SO_HID)
        or a
        jr nz,w3b8
        ld a,(ix+SO_T)
        cp 11
        jr c,w3b8
        call sbr_box
        call box_hit
        jr z,w3b8
        if J8B
        ld (ix+SO_HID),1        ; (oc4: sd_bar puts it out in this tick)
        else
        ld (ix+SO_HID),3        ; (sd_bar counts it in this tick yet)
        endif
        call sbr_k2
        jr w3b9
        endif

; --- weapon 2's shot as two sprites (F5's b4c, W2-06; tools/msxw2.py: w2_tab). rs_shots made a row a shot,
; weapon 0's sprite for its code; for the shot of weapon 2 (codes 8-15, one at most) this puts its first
; sprite in its slot's row and its second in the first free slot's (x_w_room keeps one: weapon 0 has two
; shots at most beside it), patterns 55 and 56 (the grenade's frames 1-2, never shown: the grenade is drawn
; by the VDP) of the set being written, loaded when they hold another kind (w2_set), and its colour rows in
; w2_col (msx/bullets.asm sh_colours: kinds 80h and 90h). A sprite off the plane's 256 columns is left out,
; as rs_shots leaves out a shot.
W2_PAT:    equ 55
        if W2_PAT+2-MK_SLOT
        error "msx/solids.asm: W2_PAT is not MK_SLOT - 2 (msx/far10.asm's rifle takes 55-57: RF_PAT)"
        endif
x_sd_w2d:                       ; (rs_shots' end, w2_on: msx/ramx.asm's stub) IX, DE, B spent
        if V9K                  ; (m2a) the V9990 edition: never called (msx/frame.asm picture returns before
        ret                     ; robo_sprites, whose rs_shots alone calls sdc_w2d): these V9958 sprites and their
        else                    ; tables w2_tab, w3_tab left out of far6.bin, its room for step m2h (MAP2_PLAN 4.2)
        ld ix,shots
        ld de,sh_tab
        ld b,NSHOTS
w2d1:
        ld a,(ix+0)
        cp 0FFh
        jr z,w2d_n
        cp 48                   ; (F7c: weapon 3's, codes 48-63, kinds 5-9: w3_tab after w2_tab)
        jr nc,w2d_got
        and 0F8h
        cp 8
        jr z,w2d_got
w2d_n:
        push bc
        ld bc,SHOT_LEN
        add ix,bc
        pop bc
        inc de
        inc de
        inc de
        inc de
        djnz w2d1
        xor a                   ; none (it went off the screen): rs_shots' rows as they are
        ld (w2_on),a
        ret
w2d_got:
        push de                 ; its row
        ld a,(ix+0)
        ld c,0
        cp 48
        jr c,w2dg1
        rrca                    ; (weapon 3: its aim, (code - 48) / 2; its kinds 5-9)
        ld c,5
w2dg1:
        and 7
        ld e,a
        ld d,0
        ld hl,w2_kinds
        add hl,de
        ld a,(hl)               ; its kind: x W2_KLEN into w2_tab
        add a,c
        ld (w2_k),a
        ld e,a
        add a,a
        add a,a
        add a,e                 ; x 5
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        ld e,l
        ld d,h
        add hl,hl
        add hl,hl
        add hl,de               ; x 100
        ld de,w2_tab
        add hl,de
        ld (w2_rec),hl
        ld a,(spr_set)          ; the set being written (rs_upload's): its patterns 55-56 this kind's?
        xor 1
        ld e,a
        ld d,0
        ld hl,w2_set
        add hl,de
        ld a,(w2_k)
        inc a
        cp (hl)
        jr z,w2d_col
        ld (hl),a
        ld a,e
        or a
        ld hl,03000h+W2_PAT*32  ; 1F000h + 55 x 32 (set 0), 1E000h + (set 1)
        jr z,w2d3
        ld hl,02000h+W2_PAT*32
w2d3:
        ld a,7
        call vram_ati
        ld hl,(w2_rec)
        ld de,4
        add hl,de
        ld c,VDP_DATA
        call outi32
        call outi32
w2d_col:
        ld hl,(w2_rec)          ; its colour rows (after the offsets and the patterns)
        ld de,68
        add hl,de
        ld de,w2_col
        ld bc,32
        ldir
        ld l,(ix+2)             ; the shot's x on the sprite plane (16 bits): x - WORLD_X0 - spr_base
        ld h,(ix+3)
        ld bc,WORLD_X0
        or a
        sbc hl,bc
        ld bc,(spr_base)
        or a
        sbc hl,bc
        ld (w2_px),hl
        pop de                  ; its row: the first sprite
        ld hl,(w2_rec)
        ld bc,4*W2_PAT*256+080h
        call w2_row
        ld de,sh_tab            ; the first free slot's row: the second
        ld hl,shots
        ld b,NSHOTS
w2d4:
        ld a,(hl)
        cp 0FFh
        jr z,w2d5
        ld a,b
        ld bc,SHOT_LEN
        add hl,bc
        ld b,a
        inc de
        inc de
        inc de
        inc de
        djnz w2d4
        ret                     ; (none: x_w_room keeps one)
w2d5:
        ld hl,(w2_rec)
        inc hl
        inc hl
        ld bc,4*(W2_PAT+1)*256+090h
w2_row:                         ; DE -> a row, HL -> a sprite's offsets (x, y), B its pattern x 4, C its kind;
        push bc                 ; IX -> the shot, w2_px its x on the plane: the row (y, x, pattern, kind),
        ld c,(hl)               ; or hidden (hide_y) off the plane's columns
        ld a,c
        rla
        sbc a,a
        ld b,a                  ; BC = its x offset
        inc hl
        ld a,(hl)               ; its y offset
        ld hl,(w2_px)
        add hl,bc
        pop bc
        add a,(ix+5)            ; the page line (y's low byte) + its offset, less the MSX's line
        dec a
        cp 216
        jr nz,w2r1
        dec a                   ; (216 would end the table: a line up, as rs_shots)
w2r1:
        inc h
        dec h
        jr nz,w2r_off
        ld (de),a
        inc de
        ld a,l
        ld (de),a
        inc de
        ld a,b
        ld (de),a
        inc de
        ld a,c
        ld (de),a
        ret
w2r_off:
        ld a,(hide_y)
        ld (de),a
        inc de
        xor a
        ld (de),a
        inc de
        ld (de),a
        inc de
        ld (de),a
        ret
w2_kinds:                       ; by aim (code - 8): up, up-right, right, (down: none), left, up-left
        db 2, 3, 0, 0, 0, 0, 1, 4
        include "w2_tab.inc"    ; (tools/msxw2.py, build/conv/m27: W2_KLEN, w2_tab)
        include "w3_tab.inc"    ; (F7c, tools/msxw3.py: weapon 3's kinds 5-9, right after w2_tab)
        if w3_tab-w2_tab-5*W2_KLEN
        error "msx/solids.asm: w3_tab does not follow w2_tab's five kinds"
        endif
        if W2_KLEN-100
        error "msx/solids.asm: w2_tab's records are not 100 bytes (tools/msxw2.py)"
        endif
        endif                   ; (m2a: V9K's x_sd_w2d)

; --- (b4f) weapon 2's ten pictures for item D: msx/far10.asm x_w2pv10 since F7b (the room)
