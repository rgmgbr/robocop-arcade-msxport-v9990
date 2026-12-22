; msx/weapons.asm (included by msx/ram2.asm, run from RAM3): the crates' pickup weapon (weapon 1, the
; three-way shot), its counter in the HUD, and the explosion a broken crate leaves.
; docs/ARCADE_ANALYSIS.md, "Weapon 1" and "The crates' debris".
;
; Weapon 1 (the pickup's type 0: $FFB247 = 1, $FFB248 = $30 BCD: 30 rounds, $1A4E4): a press fires a fan of three shots
; from the gun's muzzle (player_shot_1 $18636), in the directions aim x 2 and either side
; ($18684: 0, +1, -1 of 16), at 7/8 of weapon 0's speed (shot_fly's tables $11322 by direction and
; $11362 by weapon: 14336 against 16384), and only when none of his shots is on screen ($185E2: 3 for
; weapon 0, 1 for weapon 1). Each fan costs one of its 30; at none, weapon 0 again ($80: unlimited).
; A shot's code (its first byte) is its aim 0-7 for weapon 0, 16 + its direction for weapon 1: the
; tables below take it for its speed and its sprite (the across, up and diagonal ones of weapon 0:
; the arcade's thin ones for the in-between directions are not converted).

x_w_room:                       ; (r_attack, A = his shots on screen) carry: room for a press
        push bc
        ld c,a
        ld b,1                  ; (weapons 1-3: none on screen, $185E2)
        ld a,(wp_cur)
        or a
        jr nz,wr1
        push hl                 ; (F5's b4c) a shot of weapon 2 still flying (his last round's) takes two of
        ld hl,shots             ; the shots' three sprite rows (msx/solids.asm x_sd_w2d): weapon 0 has two
        ld b,NSHOTS             ; shots on screen with it, not three. (F7e) Weapon 3's last comet (codes
wr2:                            ; 48-63) the same: each counts twice
        ld a,(hl)
        sub 8
        cp 8
        jr c,wr_d               ; (8-15: weapon 2)
        sub 40
        cp 16
        jr nc,wr3               ; (48-63: weapon 3)
wr_d:
        inc c
wr3:
        ld a,l
        add a,SHOT_LEN
        ld l,a
        djnz wr2
        ld b,NSHOTS
        pop hl
wr1:
        ld a,c
        cp b
        pop bc
        ret

x_w1_new:                       ; (shot_new, weapon 1) the fan, and its cost
        xor a                   ; (shot_new's own way for each shot)
        ld (wp_cur),a
        ld c,0
        call w1_one
        ld c,1
        call w1_one
        ld c,0FFh
        call w1_one
        ld a,1
        ld (wp_cur),a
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
w1_one:                         ; C = the direction's offset: a shot, its code 16 + aim x 2 + C
        ld a,(r_nshots)
        ld b,a
        push bc
        call shot_new
        pop bc
        ld a,(r_nshots)
        cp b
        ret z                   ; (no free slot)
        ld a,(r_aim)
        add a,a
        add a,c
        and 15
        add a,16
        ld (ix+0),a
        ret

; His weapon in the HUD: the arcade prints its icon and its shots left at the top right (":30", or
; "Full" for weapon 0). Here the icon and the count go between TIME and 1UP (HUD_WP_X, a blank cell
; either side: the user's choice, 2026-11-09), and only while weapon 1 is his; a boss's ENEMY takes the
; place first.
x_w_chk:                        ; (hud_tick, before its comparison) a new count: a new row
        ld a,(wp_cur)
        ld hl,h_wp
        cp (hl)
        jr nz,wc1
        ld a,(wp_ammo)
        inc hl
        cp (hl)
        ret z
wc1:
        ld a,0FFh               ; (h_e changed: the row is made again)
        ld (h_e),a
        ret

x_w_hud:                        ; (hud_row's end) its latched values, then its cells
        ld a,(wp_ammo)
        ld (h_wa),a
        ld c,a
        ld a,(wp_cur)
        ld (h_wp),a
        ld b,a
        ld a,(h_bon)
        or a
        ret nz
        if TAG                  ; a test build: TEST and its number in the score's place while the
        ld hl,h_score           ; score is 0 (his lives stay; the user's choice, 2026-11-09); then the
        ld a,(hl)               ; final game's strip (TAGSPR 0: no sprite)
        inc hl
        or (hl)
        inc hl
        or (hl)
        inc hl
        or (hl)
        jr nz,wh_tag
        ld hl,h_row+HUD_TAG_X   ; (his lives stay)
        ld (hl),HC_TG_T
        inc hl
        ld (hl),HC_TG_E
        inc hl
        ld (hl),HC_TG_S
        inc hl
        ld (hl),HC_TG_T
        inc hl
        ld (hl),HC_TY_0+TAG/10-10*(TAG/100)    ; (two digits: test 100 shows 00)
        inc hl
        ld (hl),HC_TY_0+TAG-10*(TAG/10)
wh_tag:
        else
        if V9K                  ; (EQ1) a release: the same 32 bytes, for the places after them that are given by number (msx/equ.inc X4_S5, X5_TW, X5_TE, X5_GS)
        jr wh_tag
        ds 30
wh_tag:
        endif
        endif
        ld a,(ED_PH)            ; the stage cleared (ED-209 gone): STAGE CLEAR in the score's place
        cp 3
        jr c,wh_nc
        ld hl,wh_clear
        ld de,h_row+21          ; (to the strip's end: the score's last digit too)
        ld bc,11
        ldir
        ret
wh_nc:
        ld a,b
        or a
        ret z
        ld hl,h_row+HUD_WP_X
        ld (hl),HC_WP_ICON
        cp 2                    ; (weapon 2: its own icon, F5's b4c)
        jr nz,wh_i1
        ld (hl),HC_WP2_ICON
wh_i1:
        inc hl
        if HUD_WP_N == 4
        ld (hl),HC_TR_COL
        inc hl
        endif
        ld a,c
        rrca
        rrca
        rrca
        rrca
        and 15
        add a,HC_TR_0
        ld (hl),a
        inc hl
        ld a,c
        and 15
        add a,HC_TR_0
        ld (hl),a
        ret

wh_clear:
        db HC_TG_S,HC_TG_T,HC_TG_A,HC_TG_G,HC_TG_E,HC_BLANK,HC_TG_C,HC_TG_L,HC_TG_E,HC_TG_A,HC_TG_R

; A broken crate (solid_draw $19FAE): the explosion of the bike's, kind 2, one, at the crate's x and its
; y + 24 ($1B410 by type - 6: the word $0018 is that offset; MAME: $0E at y 455 for the crate at 431;
; here y + 16: the 2/3 explosion's middle is 16 above its position, the arcade's 24),
; in a free sprite slot, slot 1 first (none free: none). Its 4-tick green flash is not drawn (the
; explosion covers the crate).
x_ex_spawn:                     ; HL = x, DE = y
        push hl
        ld ix,sl_blk+SL_LEN
        ld a,(ix+0)
        or a
        jr z,exs1
        ld ix,sl_blk
        ld a,(ix+0)
        or a
        jr z,exs1
        pop hl
        or a                    ; (NC: none)
        ret
exs1:
        push ix
        pop hl
        ld b,SL_LEN
exs2:
        ld (hl),0
        inc hl
        djnz exs2
        pop hl
        ld (ix+0),1
        ld (ix+en_type-en_on),00Eh
        ld (ix+en_x-en_on),l
        ld (ix+en_x+1-en_on),h
        ld (ix+en_svx-en_on),l
        ld (ix+en_svx+1-en_on),h
        ld (ix+en_y-en_on),e
        ld (ix+en_y+1-en_on),d
        ld (ix+en_fire-en_on),e
        ld (ix+en_burst-en_on),d
        ld (ix+en_frame-en_on),1
        ld (ix+en_anim-en_on),1
        ld (ix+en_act-en_on),3  ; (one: ex_at's fourth place, 0, 0; x_ex_ai ends it after it)
        scf                     ; (carry: made)
        ret
