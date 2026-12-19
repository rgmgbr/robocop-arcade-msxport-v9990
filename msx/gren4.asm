; msx/gren4.asm (included by msx/far18.asm, last; jy5, 2026-12-18): map 4's grenades ($1E) as the junk yard has them: the belt that
; carries one while it rolls, and his punch on one with its spark and sound. msx/thrower.asm x_gr_tick calls gr_hit4 in place of
; msx/m1far.asm gr_hit on map 4 alone (its RAM copy's call changed by msx/v9k/v9gate4.asm r4_ram): the other maps' grenades run
; the bytes they ran before, at their places
x_gr_hit4:                      ; IX -> a grenade's bullet, in flight or rolling: NZ, it ends (its explosion)
        call gr_deck
gr4_h:  ld l,(ix+3)             ; (msx/m1far.asm gr_hit, the same: his shots, his punch, its touch)
        ld h,(ix+4)
        ld (bx_b),hl
        ld l,(ix+6)
        ld h,(ix+7)
        ld de,7
        add hl,de
        ld (bx_b+2),hl
        ld hl,00404h
        ld (bx_b+4),hl
        push ix
        call shot_hit
        pop ix
        ld c,0                  ; C: it ends
        call nz,gr_pay
        ld a,(r_aim)            ; his punch: aiming up none
        or a
        jp z,grh_t
        push bc
        call fist_box
        call box_hit
        pop bc
        jp z,grh_t
        ld a,(r_f236)           ; punching (states 0-1): a punch on it, else his attack punches
        bit 1,a
        jp z,grh_c
        ld a,(r_state)
        cp 2
        jp nc,grh_t
        call pk_set             ; its spark and sound, as on an enemy (obj_step4 $5570; MAME j4p, tick 219)
        ld a,00Bh
        call sfx
        call gr_pay
        jp grh_t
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
        ld de,0-(703-7)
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
grd_f:  ld de,0-(735-7)          ; falling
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
x_gr_hit5:                      ; (nf5) map 3's: no belt there (no cell 8Ch); the tick it lands, its roll of 17 ticks from the x before its
        ld a,(ix+0)             ; move (grd_go, by the copy that map 3 keeps: J5_GX), his punch's spark and sound as above
        cp GR_ROLL+18
        jp nz,gr4_h
        dec (ix+0)
        ld a,(J5_GX)
        ld (ix+2),a
        ld a,(ix+9)             ; (2 or -2)
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld hl,(J5_GX+1)
        add hl,de
        ld (ix+3),l
        ld (ix+4),h
        jp gr4_h
