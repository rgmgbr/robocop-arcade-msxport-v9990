; msx/m1far.asm (included by msx/far18.asm since ROOM1, msx/far5.asm's until then): the map 1 fidelity step's code
; that runs with FAR18 at A000h
; (2026-11-14): the ITEM marker (mk_one from msx/crates.asm x_cr_tick, mk_xy and mk_col from
; msx/robosprites.asm robo_sprites) and the grenade as a target (gr_hit from msx/thrower.asm x_gr_tick).
; Its callers map FAR18 themselves; nothing here maps A000h but its calls of FAR10 through msx/ramx.asm f10c.
        include "mark.inc"      ; (tools/msxmark.py: MK_COL)
; --- the ITEM marker (solid_near $1A1EC, solid_draw $19FAE, solid_item_mark $1A2BC; the map 1 fidelity
; step, 2026-11-14): over a stack's crate that holds an item (its pickup's type under 6: crate types 6
; and 7), then over the pickup it leaves (solid_draw's next type: the marker off, on again the tick
; after). On for good once RoboCop is within 64 px across and 112 down, b = 4; then b less 1 when the
; tick count's bits 0-1 are 0 ($FF800A & 3), to 0; shown when its bit 3 is clear (8 ticks of 16) and not
; on a pickup's blink turns. Two sprites, the table's last rows (mk_xy, mk_col: behind every
; sprite, as the solids' list is): $165 at (x - 7, y - 15 - 2b), $166 at (x - 7, y + 1 + 2b) (MAME
; build/m2/m1fid/walk/m1s: 79 of 79 pixels there). One marker at a time: the first stack's.
mk_one:                         ; (msx/crates.asm x_cr_tick, each stack after its drawing; mk_n 0 at its
        ld a,(ix+MK_PTYPE)      ; start) C = a stack, IX -> its record (crates.asm's CR_* offsets, which
        cp 6                    ; it checks equal MK_*): its marker (mk_st), mk_n, mk_wx, mk_wy
        ret nc
        ld hl,cr_st
        call mk_hlc
        ld a,(hl)
        ld b,040h               ; B: 40h its pickup, 0 its crate (the one below)
        bit 2,a
        jr nz,mko1
        ld b,0
        bit 1,a
        ret z
mko1:
        ld hl,mk_st
        call mk_hlc
        ld a,(hl)
        and 040h
        cp b
        jr z,mko2
        ld (hl),b               ; another object (the crate broken: solid_draw's next type): its marker
        ret                     ; off, solid_near's test from the next tick (MAME m1n: 645, 646)
mko2:
        ld e,(ix+MK_BX)         ; DE, HL: its centre
        ld d,(ix+MK_BX+1)
        push hl
        ld l,(ix+MK_BY)
        ld h,(ix+MK_BY+1)
        bit 6,b
        jr z,mko3
        ld e,(ix+MK_PX)
        ld d,(ix+MK_PX+1)
        ld l,(ix+MK_PY)
        ld h,(ix+MK_PY+1)
mko3:
        ex (sp),hl              ; HL -> its state, (SP) = y
        bit 7,(hl)
        jr nz,mko5
        push hl
        push de
        ld hl,(rx)              ; solid_near: |x - his x| < 64 and |y - his y| < 112
        or a
        sbc hl,de
        call abs_hl
        ld de,64
        or a
        sbc hl,de
        pop de
        pop hl
        jr nc,mko_no
        ex (sp),hl
        push hl
        push de
        ld de,(ry)
        or a
        sbc hl,de
        call abs_hl
        ld de,112
        or a
        sbc hl,de
        pop de
        pop hl
        ex (sp),hl
        jr nc,mko_no
        ld a,(hl)
        or 084h                 ; on, b = 4
        ld (hl),a
mko5:
        bit 3,(hl)
        jr nz,mko6
        ld a,(cr_tk)
        and 3
        jr nz,mko6
        dec (hl)
        ld a,(hl)
        and 7
        jr nz,mko6
        set 3,(hl)
mko6:
        ld a,(cr_tk)
        and 8
        jr nz,mko_no
        bit 6,(hl)
        jr z,mko7
        push hl
        ld hl,cr_ptm+1          ; a pickup on its blink turns (ct_show's rule): not drawn
        call mk_hlc
        call mk_hlc
        bit 7,(hl)
        pop hl
        jr z,mko7
        ld a,(cr_tk)
        and 4
        jr nz,mko_no
mko7:
        ld a,(mk_n)
        or a
        jr nz,mko_no
        ld a,(hl)
        and 7
        add a,a
        ld c,a                  ; C = 2b
        ld hl,-7
        add hl,de
        ld (mk_wx),hl
        pop hl                  ; HL = y
        push hl
        ld de,-15
        add hl,de
        ld e,c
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
        ret
mko_no:
        pop hl
        ret

mk_hlc:                         ; HL += C (A spoilt)
        ld a,l
        add a,c
        ld l,a
        ret nc
        inc h
        ret

mk_col:                     ; E = the set: the ITEM marker's colour rows at its place (MK_COL, EC)
        ld a,(mk_n)
        or a
        ret z
        if M7_ON                ; (F12b4) map 7 from $25's spawn (past the boss point, e5_on 2-3; before it ED_PH + 5 is
        ld a,(st_bbank)         ; not $25's): the missiles' (msx/ed25.asm x_e7_wo)
        cp FAR22_BANK
        jr nz,mkc_7
        ld a,(ED_PH)
        or a
        jr z,mkc_7
        ld a,(ED_PH+5)
        cp 2
        ld a,0F1h
        ld hl,van_wo
        jp nc,bb_call
mkc_7:
        endif
        ld a,(ED_PH)            ; (F8c5) map 3's crane from T + 63: the chain's (msx/crane.asm x_ch, A 1)
        cp 2
        jr c,mkc_m
        ld a,(st_bbank)
        cp FAR25_BANK
        ld a,0F1h
        ld hl,van_wo
        jp z,bb_call
mkc_m:
        ld a,(mk_n)
        cp 3                    ; (F7d: mk_n 3, the sniper's dropped rifle, maps 2-7: msx/far10.asm; rf_ld set,
        ld a,rfcol10&255        ; the rifle's pattern 57 where the marker's $165 lies in a set: put back)
        jp z,f10c
        ld a,(rf_ld)
        or a
        ld a,rfbk10&255
        call nz,f10c
        ld a,(mk_place)
        call sw_hgrp            ; (cf4b: a split's rows each at its place)
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,e
        or a
        ld bc,02C00h            ; 1EC00h
        jr z,mkc0
        ld bc,02800h            ; 1E800h
mkc0:
        add hl,bc
        ld a,7
        call vram_ati
        ld hl,mk_rows+3         ; each row's EC byte
        ld b,2
mkc1:
        call sw_hrow            ; (C: not in this pass's table, cf4c)
        jr c,mkc3
        ld a,(hl)
        or MK_COL
        ld c,16
mkc2:
        out (VDP_DATA),a
        dec c
        jr nz,mkc2
mkc3:
        inc hl
        inc hl
        inc hl
        inc hl
        djnz mkc1
        ret

mk_xy:                          ; the ITEM marker's rows (mk_one: mk_n, mk_wx, mk_wy) on
        ld a,(mk_n)             ; the sprite plane: y its top's page line less 1 (216 a line up: the
        or a                    ; table's end), x its x less the plane's left (-32..-1: EC and x + 32);
        ret z                   ; off the plane across: none this tick
        inc a                   ; (F8c5: mk_n 0FFh, map 3's crane from T + 63: the chain's rows, msx/crane.asm x_ch)
        jr z,mk_ch
        dec a
        cp 3                    ; (F7d: the sniper's dropped rifle, msx/far10.asm x_rfxy10)
        jr z,mk_rf
        ld hl,(mk_wx)
        ld de,-WORLD_X0
        add hl,de
        ld de,(spr_base)
        or a
        sbc hl,de
        ld c,0
        ld a,h
        or a
        jr z,mkx1
        inc a
        jr nz,mkx_off
        ld a,l
        cp 0E0h
        jr c,mkx_off
        add a,32
        ld l,a
        ld c,080h
mkx1:
        ld ix,mk_rows
        ld de,mk_wy
        ld b,4*MK_SLOT          ; $165's pattern, then $166's
        call mkx_row
        ld b,4*MK_SLOT+4
mkx_row:                        ; DE -> a top y (word), L = x, C = EC, B = the pattern: the row at IX
        call mk_vis             ; (F8b3) the vertical maps: a sprite with no line on the play field hidden (hide_y)
        jr c,mkx_y
        ld a,(hide_y)
        jr mkx2
mkx_y:
        ld a,(de)
        dec a
        cp 216
        jr nz,mkx2
        dec a
mkx2:
        ld (ix+0),a
        ld (ix+1),l
        ld (ix+2),b
        ld (ix+3),c
        inc de
        inc de
        inc ix
        inc ix
        inc ix
        inc ix
        ret
mkx_off:
        xor a
        ld (mk_n),a
        ret

mk_ch:                          ; (F8c5) A 0F0h: x_ch's flip and rows (mk_n)
        ld a,0F0h
        ld hl,van_wo
        jp bb_call

mk_rf:                          ; (F8b4) the sniper's dropped rifle: its three rows (FAR10's x_rfxy10), then on the
        ld a,rfxy10&255         ; vertical maps all three hidden (hide_y) when none of its 16 lines lies on the play
        call f10c               ; field: as the marker's (mkx_row), its page line's low byte alone put it on the
        ld de,mk_wy             ; view's other side 64 lines under the view (the ring's wrap)
        call mk_vis
        ret c
        ld a,(hide_y)
        ld (mk_rows),a
        ld (mk_rows+4),a
        ld (mk_rows+8),a
        ret

mk_vis:                         ; (F8b3, shared since F8b4) DE -> a sprite's top y (word, map line): C when the map is
        ld a,(st_flags)         ; not a vertical one, or when one of its 16 lines lies on the play field; NC: none
        rrca                    ; does (the ring's wrap would show it on the view's other side). BC, DE, HL kept
        ccf
        ret c
        push hl
        push de
        ex de,hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld hl,(cam_y)           ; the play field's first line: y cam_y + st_viewy (msx/vscroll_far.asm v_lims)
        ld a,(st_viewy)
        add a,l
        ld l,a
        ld a,h
        adc a,0
        ld h,a
        ex de,hl
        or a
        sbc hl,de               ; HL = its top's line on the play field
        ld de,15
        add hl,de
        ld de,PLAY_H+15
        or a
        sbc hl,de               ; C: one of its 16 lines on it (-15 .. PLAY_H - 1)
        pop de
        pop hl
        ret

        if V9K
gr_deck:                        ; (jy5) a grenade rolling on the deck (x 508-733 at y 703, the bullet's y 696: the landing probes of
        ld a,(ix+0)             ; its type, x + 4, then x + 2 as $1C32 leaves A1): x + 2; past its end it falls (obj_after: its
        cp GR_ROLL+1            ; x speed / 4, 1 px a tick more, at most 7) to the floor, y 735 (MAME j4x, ticks 288-296)
        ret c
        cp GR_ROLL+18           ; the tick it lands: its roll's 2 px from the x before its move, not the flight's, and it ends
        call z,grd_go           ; 17 ticks on, not 18 (MAME j4p, ticks 121-138, 179, 276)
        ld l,(ix+6)
        ld h,(ix+7)
        ld a,(ix+11)
        or a
        jr nz,grd_f
        ld de,-(703-7)
        add hl,de
        ld a,h
        or l
        ret nz
        ld l,(ix+3)
        ld h,(ix+4)
        push hl
        ld de,-508
        add hl,de
        ld a,h
        ld e,l
        pop hl
        or a
        ret nz
        ld a,e
        cp 734-508
        jr nc,grd_e
        inc hl
        inc hl
        ld (ix+3),l
        ld (ix+4),h
        ret
grd_e:  sra (ix+9)
        rr (ix+8)
        sra (ix+9)
        rr (ix+8)
        ld (ix+11),1
        ret
grd_f:  ld de,-(735-7)          ; falling
        add hl,de
        jr c,grd_l
        ld a,(ix+11)
        cp 7
        ret nc
        inc (ix+11)
        ret
grd_go: dec (ix+0)
        ld a,(J4_GX)
        ld (ix+2),a
        ld a,(ix+9)             ; (2 or -2)
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld hl,(J4_GX+1)
        add hl,de
        ld (ix+3),l
        ld (ix+4),h
        ret
grd_l:  ld hl,735-7
        ld (ix+6),l
        ld (ix+7),h
        ld (ix+11),0
        ret
        endif
gr_hit:                         ; (msx/thrower.asm x_gr_tick) IX -> a grenade's bullet, in flight or
        if V9K                  ; (jy5) map 4's conveyor carries it too while it rolls (obj_after: the deck's cells $8C, MAME j4p:
        ld a,(st_map)           ; 0 or 4 px a tick there, not 2)
        cp 4
        call z,gr_deck
        endif
        ld l,(ix+3)             ; rolling (obj_1e $A626: +$27 3, then 7): his shots (obj_step3: the
        ld h,(ix+4)             ; first on it spent), his punch (obj_step4: $1E is punchable; within his
        ld (bx_b),hl            ; fist not punching, his attack punches: gr_close), then its touch
        ld l,(ix+6)             ; (obj_step5: he loses 10); each kill or touch pays 100 (its score code;
        ld h,(ix+7)             ; obj_damage at energy 0 pays again): NZ, it ends (its explosion)
        ld de,7                 ; (its y: the bullet's + 7, gr_spawn; its box (0, 0, 4, 4), $D0DE)
        add hl,de
        ld (bx_b+2),hl
        ld hl,00404h
        ld (bx_b+4),hl
        push ix
        call shot_hit
        pop ix
        ld c,0                  ; C: it ends
        call nz,gr_pay
        ld a,(r_aim)            ; his punch (en_hits' 2.): aiming up none
        or a
        jr z,grh_t
        push bc
        call fist_box
        call box_hit
        pop bc
        jr z,grh_t
        ld a,(r_f236)           ; punching (states 0-1): a punch on it, else his attack punches
        bit 1,a
        jr z,grh_c
        ld a,(r_state)
        cp 2
        if V9K
        call c,gr_pun
        else
        call c,gr_pay
        endif
        jr grh_t
grh_c:
        ld a,1
        ld (gr_close),a
grh_t:
        ld a,(r_state)          ; its touch: not while he dies, nor knocked back
        cp 6
        jr z,grh9
        cp 4
        jr z,grh9
        push bc
        call robo_body
        call box_hit
        pop bc
        jr z,grh9
        ld a,10*DAMAGE_X
        push bc
        call robo_loss
        pop bc
        call gr_pay
grh9:
        ld a,c
        or a
        ret
        if V9K
gr_pun: ld a,(st_map)           ; (jy5) on map 4 his punch on a grenade has its spark and sound, as on an enemy (obj_step4 $5570;
        cp 4                    ; MAME j4p, tick 219)
        jr nz,gr_pay
        call pk_set
        ld a,00Bh
        call sfx
        endif
gr_pay:                         ; 100 points, it ends (C)
        ld c,1
        push bc
        ld de,00100h
        call score_de
        pop bc
        ret

fo_gmeet:                       ; (msx/fojob.asm fo_feed, before an object's job) C = the object: NZ while a
        push iy                 ; grenade's or the crates' explosion's picture lies over its rectangle, or
        ld iy,gn_s              ; their job runs there: its job waits (msx/field.asm fo_rmeet)
        call fgm_g
        jr nz,fgm9
        ld iy,gn_s+GS_LEN
        call fgm_g
        jr nz,fgm9
        ld a,(ed_job)           ; a grenade's job: its union
        cp 32
        jr c,fgm1
        cp 48
        jr nc,fgm1
        ld hl,(gn_ux)
        ld a,(gn_uw)
        ld b,a
        ld a,(gn_uh)
        ld e,a
        ld a,(gn_uy)
        call fo_rmeet
        jr nz,fgm9
fgm1:
        ld a,(ED_PH)            ; the crates' explosion (its state at ED_PH + 3 on, msx/boom.asm, while
        or a                    ; ED-209 has not come): drawn (bm_df) or its job under way (16-31)
        jr nz,fgm8
        ld a,(ED_PH+9)
        or a
        jr nz,fgm2
        ld a,(ed_job)
        cp 16
        jr c,fgm8
        cp 32
        jr nc,fgm8
fgm2:
        ld hl,(ED_PH+3)
        ld a,(ED_PH+5)
        ld b,BM_W
        ld e,BM_H
        call fo_rmeet
        jr fgm9
fgm8:
        ld a,(DF_ANY)           ; (b4h) the flying drum's picture (msx/drumvdp.asm), or its job's union while it
        or a                    ; runs (64 on)
        jr z,fgm9
        ld a,(ed_job)
        cp 64
        jr nc,fgm_du
        ld hl,(H_BLK+SDO_DF)
        ld a,(H_BLK+SDO_DF+3)
        ld b,a
        ld e,DF_H
        ld a,(H_BLK+SDO_DF+2)
        jr fgm_dm
fgm_du:
        ld hl,(H_BLK+SDO_DF+5)
        ld a,(H_BLK+SDO_DF+8)
        ld b,a
        ld a,(H_BLK+SDO_DF+9)
        ld e,a
        ld a,(H_BLK+SDO_DF+7)
fgm_dm:
        call fo_rmeet
fgm9:
        pop iy
        ret
fgm_g:                          ; IY -> a grenade's slot: NZ when its picture on the pages meets it
        ld a,(iy+2)
        inc a
        ret z
        ld l,(iy+1)
        ld h,(iy+2)
        ld a,(iy+3)
        ld b,GN_BW
        ld e,16
        jp fo_rmeet

