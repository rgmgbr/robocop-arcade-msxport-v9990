; msx/pground_far.asm (included by msx/far10.asm since F7b, msx/far5.asm's from room r1, msx/far2.asm's before; run
; from FAR10_BANK at A000h through the fixed code's
; pg_*_w): RoboCop on the arcade's ground in the maps other than 1 (map 1 keeps its flat street and
; crates): player_aim's classes ($18036, the tables $180D4 and $180E4), player_move's diagonals ($18350:
; 2 px a tick each way), player_ground ($188BA) and the landing of $18B1E, over the map's ground cells
; (tools/mkrom.py --map: a cell's byte in its map word's bits 9-15). The night's spec:
; build/archive/night/spec_movement.md. Not yet: the solids ($181: map 1's crates only), the shutters
; ($11, $281) and the lifts (the lift task: maps 4, 6, 7). F7t2a: map 4's presses ($1A, $381: prs_in, pg_gh, pg_up, pg_down).

; HL = world x, DE = world y: A = the ground cell's byte there ($FFB254's low byte; 0 outside the map's
; 16 rows). BC kept.
pg_cell:
        push bc
        ld (lf_k+1),hl            ; (a 0 cell: a solid's ground box there, maps 2-7's solids, F5's b4b:
        ld (gp_y),de            ; msx/ramx.asm sd_in; $81 as the arcade's $181 and $281)
        ld bc,-256
        add hl,bc
        jr nc,pgc_no            ; x < 256
        ld a,h                  ; the column, (x - 256) / 16
        cp 16
        jr nc,pgc_no
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,(st_cols)
        ld c,a
        ld a,h
        cp c
        jr nc,pgc_no            ; past the map's last column
        add a,a
        ld c,a
        ld b,0                  ; BC = the column x 2
        ex de,hl
        ld de,-256
        add hl,de
        jr nc,pgc_no            ; y < 256
        ld a,h
        cp 16
        jr nc,pgc_no
        ld a,l
        srl h
        rra
        srl h
        rra
        srl h
        rra
        srl h
        rra                     ; A = the row, (y - 256) / 16
        ld hl,st_rows
        cp (hl)
        jr nc,pgc_no            ; past the map's last row
        call map_word           ; (msx/scroll.asm: from the ROM)
        ld a,d                  ; the word's high byte: bit 7 the cell's bit 7, bits 1-6 its bits 0-5
        ld c,a
        and 080h
        ld b,a
        ld a,c
        rrca
        and 03Fh
        or b
        jr z,pgc_air
        pop bc
        ret
pgc_air:
        ld a,(st_map)           ; (F7t2a) map 4's presses' ground boxes first (ground_objects' $381)
        cp 4
        call z,prs_in
        jr z,pgc_p
        ld a,(cr_jk+1)
        or a
        jr z,pgc_no
        ld hl,(lf_k+1)
        ld de,(gp_y)
        call sd_in
        ld a,081h
        jr z,pgc_out
pgc_no:
        xor a
pgc_out:
        pop bc
        ret
pgc_p:
        ld a,081h
        jr pgc_out

prs_in:                         ; (F7t2a) pg_cell's point ((lf_k+1), (gp_y)) in a press's ground box (states 1-4: x -
        push ix                 ; 40 to x + 40, y - 8 to y, both ends in, $21FC): Z
        ld ix,PRS
        call pri1
        jr z,pri_out
        ld ix,PRS+PR_LEN
        call pri1
pri_out:
        pop ix
        ret
pri1:
        ld a,(ix+0)
        dec a
        cp 4
        jr nc,pri_nz
        ld hl,(lf_k+1)
        ld e,(ix+PR_X)
        ld d,(ix+PR_X+1)
        or a
        sbc hl,de
        ld de,40
        add hl,de
        ld a,h
        or a
        jr nz,pri_nz
        ld a,l
        cp 81
        jr nc,pri_nz
        ld hl,(gp_y)
        ld e,(ix+PR_Y)
        ld d,(ix+PR_Y+1)
        or a
        sbc hl,de
        ld de,8
        add hl,de
        ld a,h
        or a
        jr nz,pri_nz
        ld a,l
        cp 9
        jr nc,pri_nz
        xor a
        ret
pri_nz:
        or 1
        ret

pg_class:                       ; A = a ground byte: A = its class for player_aim (0-7): a solid by
        bit 7,a                 ; $180D4[cell & 15], $10 1, $11 2, the others 0
        jr z,pcl1
        and 0Fh
        ld e,a
        ld d,0
        ld hl,pg_cls
        add hl,de
        ld a,(hl)
        ret
pcl1:
        cp 010h
        ld e,1
        jr z,pcl2
        cp 011h
        ld e,2
        jr z,pcl2
        ld e,0
pcl2:
        ld a,e
        ret

; player_aim ($18036) by the class of his ground, then player_move ($18290): the move by direction
; ($18350), 2 px a tick across and, on stairs, up or down
pg_aim_x:
        ld a,(joy)
        and 0Fh
        ld c,a
        ld a,(r_gun)
        or a
        jr nz,pa1
        res 0,c                 ; no gun: up is ignored
pa1:
        ld a,(r_gnd)
        call pg_class
        add a,a
        add a,a
        add a,a
        add a,a
        add a,c
        ld e,a
        ld d,0
        ld hl,pg_dir
        add hl,de
        ld a,(hl)
        ld (r_dir),a
        cp 4
        jr nz,pa2
        ld a,(r_aim)
        or a
        jr nz,pa2
        ld a,2
        ld (r_aim),a
pa2:
        ld b,0
        ld hl,aim_tab           ; (the fixed code's $18164)
        add hl,bc
        ld a,(hl)
        cp 0FFh
        jr z,pa_mv
        ld hl,r_aim
        cp (hl)
        jr z,pa_mv
        ld (hl),a
        ld hl,r_f236
        res 0,(hl)              ; a turn cancels the shot
pa_mv:
        if V9K                  ; (jy5) the conveyor under him: player_move's end ($18308: x += $18374[cell & 15], the cell $8C
        call pa_mv0             ; + 1, $8D - 1), whether he walks or stands; map 4 alone has the cells
        ld a,(st_map)
        cp 4
        ret nz
        ld a,(r_gnd)
        ld hl,(rx)
        inc hl
        cp 08Ch
        jr z,pa_cv
        dec hl
        dec hl
        cp 08Dh
        ret nz
pa_cv:  ld (rx),hl
        ret
pa_mv0:
        endif
        ld a,(r_dir)            ; (dx, dy) in px, signed bytes, x 256 for 8.8
        add a,a
        ld e,a
        ld d,0
        ld hl,pg_mv
        add hl,de
        ld a,(hl)
        inc hl
        push hl
        or a
        jr z,pam1
        ld d,a
        ld e,0
        call add_rx
pam1:
        pop hl
        ld a,(hl)
        or a
        ret z
        ld d,a
        ld e,0
        jp add_ry

; the four probes of a set (HL -> 8 signed bytes: dx, dy each) at his place: pg_p[0-3]
pg_probes:
        ld de,pg_p
        ld b,4
pgp1:
        push bc
        push de
        ld a,(hl)               ; dx
        inc hl
        push hl
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld hl,(rx)
        add hl,de
        ex (sp),hl              ; (stack: x + dx; HL -> dy)
        ld a,(hl)
        inc hl
        ex (sp),hl              ; (stack: -> the next probe; HL = x + dx)
        push hl
        ld e,a
        rla
        sbc a,a
        ld d,a
        ld hl,(ry)
        add hl,de
        ex de,hl                ; DE = y + dy
        pop hl                  ; HL = x + dx
        call pg_cell
        pop hl                  ; HL -> the next probe
        pop de
        ld (de),a
        inc de
        pop bc
        djnz pgp1
        ret

pg_none:                        ; Z when the four probes found no ground ($18C1C)
        ld hl,pg_p
        ld a,(hl)
        inc hl
        or (hl)
        inc hl
        or (hl)
        inc hl
        or (hl)
        ret

; player_ground ($188BA), on the ground after the move and the clamp: the four probes by direction
; ($18B14, $18C36); none under him: a fall (state 1); a wall at his front (the fourth probe solid, but
; on a slope or a stair cell): x back; then his height from the centre probe: a slope's line, a step's
; top, a stair flight's mask ($18AD4: else x and y back), else the cell's top (y & ~7). Then the jump's
; ban ($181F2): on a slope, or on a stair flight off its top row.
pg_ground_x:
        ld a,(r_dir)
        ld e,a
        ld d,0
        ld hl,pg_set
        add hl,de
        ld a,(hl)
        add a,a
        add a,a
        add a,a
        ld e,a
        ld hl,pg_gp
        add hl,de
        call pg_probes
        ld a,(r_gnd)
        bit 7,a
        jr z,pgg_ns
        and 0Fh                 ; a solid: on a stair's cells ($85, $87, $89, $8B: bits 5, 7, 9, 11 of
        ld b,a                  ; $0AA0) no fall and no wall here
        ld hl,00AA0h
        inc b
        jr pgg_b2
pgg_b1:
        srl h
        rr l
pgg_b2:
        djnz pgg_b1
        bit 0,l
        jr nz,pgg_h
        jr pgg_gen
pgg_ns:
        cp 010h
        jr z,pgg_sl
        cp 011h
        jr nz,pgg_gen
pgg_sl:
        call pg_none            ; a slope: a fall only
        jr z,pgg_fall
        jr pgg_h
pgg_gen:
        call pg_none
        jr z,pgg_fall
        ld a,(pg_p+3)           ; the wall's probe
        rla
        jr nc,pgg_h
        ld hl,(r_lastx)         ; a wall: x back
        ld (rx),hl
        xor a
        ld (rx_f),a
        jp pgg_jb
pgg_fall:                       ; state 1: the fall (F7t2a: on a press's box, the first of the 7 lines down whose
        call pg_on3             ; point below is ground first, $18958)
        jr nz,pgg_f1
        call pg_down
        jp z,pgg_jb
pgg_f1:
        ld hl,r_f236
        set 6,(hl)
        ld a,1
        ld (r_next),a
        jp pgg_jb
pgg_h:                          ; the centre probe's cell: his height
        ld a,(pg_p+1)
        or a
        jr nz,pgh1
        ld hl,(r_lasty)         ; none: y back
        ld (ry),hl
        xor a
        ld (ry_f),a
        jp pgg_jb
pgh1:
        ld (r_gnd),a
        call pg_gh              ; (F7t2a) $FFB254's high byte
        ld a,(r_gnd)
        cp 010h
        ld c,0Fh
        jr z,pgh_sl
        cp 011h
        ld c,0
        jr z,pgh_sl
        cp 012h
        jr z,pgh_step
        cp 085h
        ld b,0
        jr z,pgh_st
        cp 089h
        ld b,32
        jr z,pgh_st
        call pg_on3             ; (F7t2a) a press's box ($3xx): up to its top ($189F8)
        jr nz,pgh_top
        call pg_up
        jr pgg_jb
pgh_top:
        ld a,(ry)               ; else: the cell's top (y & ~7)
        and 0F8h
        ld (ry),a
        jr pgg_jb
pgh_sl:                         ; a slope ($10: C 15, $11: C 0): y = (y & ~15) + ((x & 15) xor C)
        ld a,(rx)
        and 0Fh
        xor c
        ld c,a
        ld a,(ry)
        and 0F0h
        or c
        ld (ry),a
        xor a
        ld (ry_f),a
        jr pgg_jb
pgh_step:                       ; a step ($12): y = (y + 4) & ~15, the ground $81
        ld hl,(ry)
        ld de,4
        add hl,de
        ld a,l
        and 0F0h
        ld l,a
        ld (ry),hl
        xor a
        ld (ry_f),a
        ld a,081h
        ld (r_gnd),a
        jr pgg_jb
pgh_st:                         ; a stair flight ($85: B 0, $89: B 32): his place on its mask, else back
        ld a,(ry)
        and 0Fh
        add a,a
        add a,b
        ld e,a
        ld d,0
        ld hl,pg_mask
        add hl,de
        ld a,(rx)               ; bit (x & 15) of the big-endian word
        and 0Fh
        cp 8
        jr nc,pgh_s1
        inc hl                  ; (bits 0-7: the low byte, the word's second)
        jr pgh_s2
pgh_s1:
        sub 8
pgh_s2:
        ld b,a
        ld a,(hl)
        inc b
        jr pgh_s4
pgh_s3:
        rrca
pgh_s4:
        djnz pgh_s3
        rrca
        jr c,pgg_jb             ; (on the mask)
        ld hl,(r_lastx)
        ld (rx),hl
        ld hl,(r_lasty)
        ld (ry),hl
pgg_jb:                         ; the jump's ban: on a slope, or on a stair flight but its top row
        ld a,(r_gnd)
        ld b,1
        cp 010h
        jr z,pgj1
        cp 011h
        jr z,pgj1
        ld b,0
        cp 085h
        jr z,pgj2
        cp 089h
        jr nz,pgj1
pgj2:
        ld a,(ry)
        and 0Fh
        jr z,pgj1
        inc b
pgj1:
        ld a,b
        ld (pg_nojump),a
        ret

; $18B1E in the air: the probes by rising or falling and facing ($18C46 + 8 x ($FFB237 & 3)); the side
; probes (1, 3, 4) on a solid: x back; falling, the centre probe on a solid: he lands (y & ~7, state 0,
; sound $06)
pg_air_x:
        ld a,(r_f237)
        and 3
        add a,a
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,pg_ap
        add hl,de
        call pg_probes
        ld a,(pg_p)
        ld hl,pg_p+2
        or (hl)
        inc hl
        or (hl)
        rla
        jr nc,pga1
        ld hl,(r_lastx)         ; a side probe on a solid: x back
        ld (rx),hl
        xor a
        ld (rx_f),a
pga1:
        ld a,(r_f237)
        bit 1,a
        ret z                   ; (rising)
        ld a,(pg_p+1)
        bit 7,a
        ret z
        ld (r_gnd),a            ; he lands
        call pg_gh              ; (F7t2a: on a press's box, up to its top, $18BA8)
        call pg_on3
        jr nz,pga2
        call pg_up
        jr pga3
pga2:
        ld a,(ry)
        and 0F8h
        ld (ry),a
        xor a
        ld (ry_f),a
pga3:
        ld hl,r_f236
        set 6,(hl)
        xor a
        ld (r_next),a
        ld a,006h
        jp sfx

pg_cls:                         ; $180D4: a solid's class by its cell & 15
        db 0, 0, 0, 0, 7, 5, 0, 3, 7, 6, 0, 4, 0, 0, 0, 0
pg_dir:                         ; $180E4: the direction by class (16 a class) and joystick
        db 8, 0, 4, 8, 6, 6, 4, 8, 2, 2, 4, 8, 8, 8, 8, 8
        db 8, 0, 4, 8, 5, 8, 5, 8, 1, 1, 8, 8, 8, 8, 8, 8
        db 8, 0, 4, 8, 7, 7, 8, 8, 3, 8, 3, 8, 8, 8, 8, 8
        db 8, 0, 4, 8, 6, 6, 6, 8, 2, 1, 2, 8, 8, 8, 8, 8
        db 8, 0, 4, 8, 6, 7, 6, 8, 2, 2, 2, 8, 8, 8, 8, 8
        db 8, 0, 4, 8, 6, 8, 5, 8, 1, 1, 8, 8, 8, 8, 8, 8
        db 8, 0, 4, 8, 7, 7, 8, 8, 2, 8, 3, 8, 8, 8, 8, 8
        db 8, 0, 4, 8, 6, 6, 6, 8, 2, 2, 2, 8, 8, 8, 8, 8
pg_gh:                          ; (F7t2a, map 4) r_gh: 3 when the centre probe's point, (x, y) on the ground and
        ld a,(st_map)           ; falling, lies in a press's box (the arcade's $381: its cell 0 there, I), else 0
        cp 4
        ret nz
        ld hl,(rx)
        ld (lf_k+1),hl
        ld hl,(ry)
        ld (gp_y),hl
        call prs_in
        ld a,3
        jr z,pgh3
        xor a
pgh3:
        ld (r_gh),a
        ret

pg_on3:                         ; (F7t2a) Z when he stands on a press's box (map 4, r_gh 3)
        ld a,(st_map)
        cp 4
        ret nz
        ld a,(r_gh)
        cp 3
        ret

pg_up:                          ; (F7t2a, $189F8) on a press's box: his y up while the point above it is ground;
        ld hl,(ry)              ; the fraction 0
pgu1:
        ld (ry),hl
        dec hl
        push hl
        ex de,hl
        ld hl,(rx)
        call pg_cell
        pop hl
        or a
        jr nz,pgu1
        ld (ry_f),a
        ret

pg_down:                        ; (F7t2a, $18958) off a press's box: Z at the first of y .. y + 6 whose point below
        ld hl,(ry)              ; is ground (the fraction 0); none: NZ, y + 6
        ld b,7
pgd1:
        ld (ry),hl
        inc hl
        push hl
        push bc
        ex de,hl
        ld hl,(rx)
        call pg_cell
        pop bc
        pop hl
        or a
        jr nz,pgd2
        djnz pgd1
        inc a                   ; (NZ)
        ret
pgd2:
        xor a
        ld (ry_f),a
        ret

pg_mv:                          ; $18350 x 8: (dx, dy) in px by direction 0-8
        db 0, 0, 2, -2, 2, 0, 2, 2, 0, 0, -2, 2, -2, 0, -2, -2, 0, 0
pg_set:                         ; $18B14: the ground probes' set by direction (5-7: set 1)
        db 0, 0, 0, 0, 0, 1, 1, 1, 0
pg_gp:                          ; $18C36: the ground's probes (dx, dy): the front, the centre, the back, the wall
        db 12, 0, 0, 0, -12, 0, 12, -3
        db -12, 0, 0, 0, 12, 0, -12, -3
pg_ap:                          ; $18C46: in the air, by $FFB237 & 3 (bit 0 facing left, bit 1 falling)
        db -12, -56, 0, -56, 12, -56, 12, 0
        db 12, -56, 0, -56, -12, -56, -12, 0
        db -12, 0, 0, 0, 12, 0, 14, -1
        db 12, 0, 0, 0, -12, 0, -14, -1
pg_mask:                        ; $18AD4: the stair flights' places by row (big-endian words, bit x & 15):
        db 0FFh, 0FFh, 060h, 000h, 030h, 000h, 018h, 000h       ; "/" ($85)
        db 00Ch, 000h, 006h, 000h, 003h, 000h, 001h, 080h
        db 000h, 0C0h, 000h, 060h, 000h, 030h, 000h, 018h
        db 000h, 00Ch, 000h, 006h, 000h, 003h, 000h, 003h
        db 0FFh, 0FFh, 000h, 006h, 000h, 00Ch, 000h, 018h       ; "\" ($89)
        db 000h, 030h, 000h, 060h, 000h, 0C0h, 001h, 080h
        db 003h, 000h, 006h, 000h, 00Ch, 000h, 018h, 000h
        db 030h, 000h, 060h, 000h, 0C0h, 000h, 0C0h, 000h
