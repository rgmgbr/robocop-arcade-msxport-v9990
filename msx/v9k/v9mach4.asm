; msx/v9k/v9mach4.asm (FAR38, jy6, 2026-12-18): the junk yard's machines (map 4) on the V9990: the presses $1A with their
; gantries' covering cells, the slabs $12, weapon 3's shots, the sniper's fireball, the lift's platform, the rollers $1B, the
; magnets $21. m6_set lays the pieces (m6_ovl) over map 4's page 0 at the set's load: the hooks (msx/v9k/v9ram4.inc H4_...)
; and the loops of every picture; the objects' formulas stay in this bank and are called through fx_far, only when there is
; something to draw near the window (the R800 reads the cartridge slowly). Each object is an ENTAB number at a place of the
; world (tools/v9k/jy3: v9k4e.inc M4_...), by the rules' bytes of the tick that is drawn.
; Also here: h6_pr, the loop over a record's pieces, for every object of map 4.
;
; The depth (docs/V9990_PLAN.md, JY6), front to back: the explosions and HELP (msx/v9k/v9r4.asm m4_l4), the slabs, the presses,
; the covering cells of the gantries over all that comes behind; his shots; the bullets; RoboCop; the lift; the grenades, the
; rollers; the motorcycles; the crowd, the magnets; the solids.
;
; The bank lies among the high blobs (Makefile: --blobhi FAR38=!...), after FAR37; a later far bank must follow it there.

        include "main_labels.inc"
        include "v9k.inc"
        include "v9ram.inc"     ; the renderer's RAM and the V9990's ports
        include "v9rjt.inc"     ; page 0's jump table
        include "v9ovf.inc"
        include "v9ram4.inc"    ; map 4's memory: its page 0, the mapper's segments, the hooks
        include "v9p4.inc"      ; map 4's data in the ROM (tools/v9k/jy4/mkv9p4.py)
        include "v9k4e.inc"     ; its objects drawn by code (tools/v9k/jy3/mkv9map4.py)
        include "far31x.inc"    ; (X31_: page 0's code)

M6_PY0:    equ 670              ; a press at rest: its rods' and its columns' records hang from this y
M6_GX0:    equ 768              ; the gantries' places (m4_gcov0, m4_gcov1): a top row of 5, 16 px apart, from (x, 640),
M6_GX1:    equ 880              ;   then the two posts, 6 rows (tests/test_jy6.py checks the tables against this grid)
M6_GY:     equ 640
M6_GN:     equ 17               ; the places of one gantry
M6_PNR:    equ 896              ; h6_nr's x for both presses: the cameras 449-960
M6_MGS:    equ LF_RAM+56        ; the magnets (msx/magnet.asm MGS, MG_LEN: a state, then at +2 its y, at +4 its x;
M6_MGL:    equ 8                ;   tests/test_jy6.py checks both)

; page 0's RAM of this step. What lasts from one picture to the next lies in OBJB, OBJT and OBJI, the objects' marks of the
; other maps (map 4 makes none: msx/v9k/v9r4.asm takes om_mark's call out of pic_rec); M4_LE's room is the shutters' at each
; opening and closing (msx/v9k/v9shut4.asm S4_W1): only the marks of one picture stand there
M6_NB:     equ OBJB             ; a destroyed press's 10 columns: the world column, its names (14 or 2), the names
M6_NBN:    equ 10*2+2*(4*14+6*2)
m6_fb:     equ OBJI             ; EB_N: a fireball's first tick, by its place in eb_tab, then EB_N: the picture that drew it last
m6_v:      equ m6_fb+2*EB_N
m6_at:     equ m6_v             ; the table's first entry behind the presses
m6_pn:     equ m6_v+1           ; 1: a destroyed press's names wait for the blank (M6_NB)
m6_dn:     equ m6_v+2           ; the destroyed presses' bits (2 the first, 1 the second): their names are in, or waiting
m6_ns:     equ m6_v+3           ; the covering cells: the table's entries with them,
m6_n:      equ m6_v+4           ;   how many,
m6_n1:     equ m6_v+5           ;   how many of them the first gantry's,
m6_oy:     equ m6_v+6           ;   a place's y in its gantry
m6_wc:     equ m6_v+7           ; m6_gone's world column
m6_mk:     equ M4_LE+20h        ; the places touched: a byte a row (rows 1-7; 0 and 8 are none), bit 1 + the column; the
                                ;   second gantry's 16 bytes on
        if (m6_dn != m6_pn+1) | (m6_mk & 31) | (m6_mk+32 > M4_LE+60h) | (M6_NB+M6_NBN > OBJI) | (m6_v+8 > OBJI+2*OB_MAX)
        error "msx/v9k/v9mach4.asm: the machines' RAM overlaps"
        endif
        if (EB_LEN != 16) | (en_y != en_x+2) | (en_x != en_type+1)
        error "msx/v9k/v9mach4.asm: a block's fields moved"
        endif
        if (KEYMAP & 0FFFh) | (SATBUF & 3) | (SLOTPIC & 255)
        error "msx/v9k/v9mach4.asm: h6_pr's tables moved"
        endif

        org FAR_AT
        jp m6_set               ; FAR_AT+0, at the set's load (FAR35's r4_set)
f6_col: jp m6_col               ; C = a column of a destroyed press, its tiles in CELLBUF
f6_prs: jp m6_prs               ; the presses
f6_cov: jp m6_cov               ; the covering cells of the places marked in m6_mk
f6_w3:  jp m6_w3                ; weapon 3's shots
f6_fb:  jp m6_ball              ; IX = a fireball
f6_rol: jp m6_roll              ; the rollers
f6_mag: jp m6_mags              ; the magnets
f6_rnd: jp m6_rnd               ; a round's set-up: the covering cells' words

m6_set: ld hl,m6_ovl
        jp m4_lay
        include "v9lay4.inc"

; --- the presses. One destroyed (state 5): once, its columns' names for the blank that shows this picture (one press a picture)
m6_prs: ld ix,PRS
        ld b,2
m6q1:   push bc
        ld a,(ix+0)             ; 1-4: drawn (4: dying, 8 ticks); 0 not yet
        dec a
        cp 4
        jr z,m6q3
        jr nc,m6q2
        ld l,(ix+1)
        ld h,(ix+2)
        call h6_nr
        call c,m6_press
m6q2:   ld de,PR_LEN
        add ix,de
        pop bc
        djnz m6q1
        ret
m6q3:   ld a,(m6_pn)
        or a
        jr nz,m6q2
        ld hl,m6_dn
        ld a,(hl)
        and b
        jr nz,m6q2
        ld a,(hl)
        or b
        ld (hl),a
        ld c,b                  ; (2 the first, 1 the second)
        call m6_gone
        ld a,1
        ld (m6_pn),a
        jr m6q2

; --- a press, four records by its y (670 at rest, to 755): the platform, its rods' top ends, its rods, what shows through
; its columns and at their feet: only what the gantry in layer A leaves visible
m6_press:
        call m6_t               ; the platform, from (x, y); its own at rest
        ld hl,M4_PMID
        ld a,0
        jr nz,m6p1
        inc a
m6p1:   call m6_py
        call m6_t               ; the rods' top ends, from (x, y): y - 735 more, from 735 on
        sub 735-M6_PY0
        jr nc,m6p2
        xor a
m6p2:   ld hl,M4_PCAP
        call m6_py
        call m6_t               ; the rods, from (x, 670): (751 - y) / 16 more, to 751
        ld c,a
        ld a,751-M6_PY0
        sub c
        jr nc,m6p3
        xor a
m6p3:   rrca
        rrca
        rrca
        rrca
        and 0Fh
        ld hl,M4_PROD
        ld de,M6_PY0
        call m6_pd
        call m6_t               ; the columns and their feet, from (x, 670): y - 670 more
        ld hl,M4_PCOL
        ld de,M6_PY0
        jr m6_pd
m6_py:  ld e,(ix+3)
        ld d,(ix+4)
m6_pd:  ld c,a                  ; HL = the first number, A = what is added, DE = y, the press's x
        ld b,0
        add hl,bc
        ld b,h
        ld c,l
        ld l,(ix+1)
        ld h,(ix+2)
        jp M4_OBJ
m6_t:   ld a,(ix+3)             ; A = y - 670, Z at rest
        sub M6_PY0 & 255
        ret

; --- the gantries' covering cells over whoever stands behind them: h6_end has marked the places that a 16 x 16 piece of
; theirs touches; each gets its cell, in the table right after the presses, the entries behind moved on
m6_cov: ld e,0                  ; E = how many: the marks that are places, of the presses not destroyed
        ld hl,m6_mk+1
        ld a,(PRS)
        call m6_vm
        ld a,e
        ld (m6_n1),a
        ld l,255 & (m6_mk+17)
        ld a,(PRS+PR_LEN)
        call m6_vm
        ld a,e
        or a
        ret z
        ld (m6_n),a
        ld a,(nsat)
        add a,e
        cp 126
        jr c,m6c1
        ld a,125                ; (a full table: its last ones, the farthest back, fall out)
m6c1:   ld (m6_ns),a
        sub e
        ld d,a                  ; D = the old entries that stay
        call m6_sa
        dec hl                  ; HL = the last one's last byte
        ld a,(m6_at)
        ld c,a
        ld a,d
        sub c                   ; A = those that move
        ld d,0
        sla e
        sla e                   ; (DE = 4 x how many)
        ex de,hl
        add hl,de
        ex de,hl                ; DE = its place after the move
        jr z,m6c2
        ld c,a
        ld b,0
        sla c
        rl b
        sla c
        rl b
        call h6_dd              ; (LDDR, in page 0)
m6c2:   ld a,(m6_n)             ; the bullets' entries have moved too (the gate's marks)
        ld c,a
        ld hl,g_ebs
        ld a,(hl)
        add a,c
        ld (hl),a
        ld hl,g_ebe
        ld a,(hl)
        add a,c
        ld (hl),a
        ld a,(m6_at)            ; the cells into the gap
        ld (nsat),a
        ld a,(m6_n1)
        or a
        ld ix,m6_mk+1
        ld hl,M6_GX0
        ld de,h6_gw
        call nz,m6_g
        ld a,(m6_n1)
        ld hl,m6_n
        cp (hl)
        ld ix,m6_mk+17
        ld hl,M6_GX1
        ld de,h6_gw+2*M6_GN
        call nz,m6_g
m6c3:   ld a,(m6_at)            ; (a cell not placed, off the window: a hidden entry)
        ld hl,m6_n
        add a,(hl)
        ld hl,nsat
        cp (hl)
        jr z,m6c4
        ld a,(hl)
        inc (hl)
        call m6_sa
        ld (hl),0E0h
        inc hl
        ld (hl),0
        inc hl
        ld (hl),0
        inc hl
        ld (hl),010h
        jr m6c3
m6c4:   ld a,(m6_ns)
        ld (nsat),a
        ret
m6_sa:  ld l,a                  ; HL = entry A's first byte
        ld h,0
        add hl,hl
        add hl,hl
        ld bc,SATBUF
        add hl,bc
        ret
m6_vm:  ld d,03Eh               ; HL -> a gantry's 7 rows, A = its press's state: E more. The top row's five places
        cp 5                    ; (a press destroyed: none)
        jr nz,m6v1
        ld d,0
m6v1:   ld b,7
m6v2:   ld a,(hl)
        and d
        ld (hl),a
        jr z,m6v4
m6v3:   add a,a
        jr nc,m6v3
        inc e
        or a
        jr nz,m6v3
m6v4:   inc l
        ld a,d                  ; the rows below: the two posts'
        and 022h
        ld d,a
        djnz m6v2
        ret
m6_g:   push de                 ; IX -> a gantry's rows, HL = its x, DE -> its cells' words (h6_gw): its cells
        ld de,M6_GY
        call X31_anchor
        pop de
        xor a
        ld (m6_oy),a
        ld a,(ix+0)             ; the top row's five places (bit 1 the first)
        rrca
        ld bc,5*256             ; (C = the place's x in the gantry)
m6g1:   rrca
        call c,m6_gc
        inc de
        inc de
        push af
        ld a,c
        add a,16
        ld c,a
        pop af
        djnz m6g1
        ld b,6                  ; the two posts' rows
m6g2:   inc ix
        ld a,(m6_oy)
        add a,16
        ld (m6_oy),a
        ld a,(ix+0)
        ld c,0
        bit 1,a
        call nz,m6_gc
        inc de
        inc de
        ld c,64
        bit 5,a
        call nz,m6_gc
        inc de
        inc de
        djnz m6g2
        ret
m6_gc:  push af                 ; DE -> a place's word, C, (m6_oy) = its place: its cell (AF, BC, DE kept)
        push bc
        push de
        ld a,(m6_oy)
        ld b,a
        ex de,hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        call h6_pc
        pop de
        pop bc
        pop af
        ret

; --- a round's or a new life's set-up (interrupts off, the bank at 8000h kept): the covering cells' words into page 0, each
; its record's only piece (msx/v9k/v9r.asm ent_rec, pic_rec: the number's record, its place, a count, the word)
m6_rnd: ld a,(sh_8)
        push af
        ld hl,M4_GCOV
        ld de,h6_gw
        ld b,2*M6_GN
m6y1:   push bc
        push hl
        push de
        add hl,hl
        ld a,(X31_mp_ent+1)     ; (the sites' operands: map 4's tables)
        call m6_bh
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld h,d
        ld l,e
        add hl,hl
        add hl,de
        ld a,(X31_mp_idx+1)
        call m6_bh
        ld b,(hl)
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld a,(X31_mp_rcb+1)
        add a,b
        call map8
        ex de,hl
        inc hl
        pop de
        ldi
        ldi
        pop hl
        inc hl
        pop bc
        djnz m6y1
        pop af
        jp map8
m6_bh:  ld c,a                  ; A = a table's bank, HL = a place in it: mapped, HL -> it
        ld a,h
        rlca
        rlca
        rlca
        and 7
        add a,c
        call map8
        ld a,h
        and 1Fh
        or 80h
        ld h,a
        ret

; --- weapon 3's shots: a code from 48 on is 48 + the direction; the picture by the age, two ticks each, the sixth to the end
; (MAME: the age 1 in its first picture)
m6_w3:  ld ix,shots
        ld b,NSHOTS
m6w1:   push bc
        ld a,(ix+0)
        sub 48
        cp 16
        jr nc,m6w3
        ld c,a                  ; 6 x the direction + the picture
        add a,a
        add a,c
        add a,a
        ld c,a
        ld a,(ix+7)
        srl a
        cp 6
        jr c,m6w2
        ld a,5
m6w2:   add a,c
        ld c,a
        ld b,0
        ld hl,M4_W3
        add hl,bc
        ld b,h
        ld c,l
        ld l,(ix+2)
        ld h,(ix+3)
        ld e,(ix+5)
        ld d,(ix+6)
        call M4_OBJ
m6w3:   ld de,SHOT_LEN
        add ix,de
        pop bc
        djnz m6w1
        ret

; --- the sniper's fireball (a bullet of type 3; IX = it, kept). n = the ticks since it was made, 1 in its first picture, one
; step past the rifle's mouth (msx/bullets.asm: +13 counts the moves after that one, to 2). Its picture is the first to tick
; 4, then one more every 3 ticks, the sixth to its end; the flash stands where it was made, 4 ticks, in front of it; on the
; ground or on him it is the bullets' spark (MAME: j4s, j4w)
m6_ball:
        ld a,(ix+12)
        or a
        jr nz,m6b6
        push ix                 ; its first tick's byte: m6_fb + (IX - eb_tab) / 16
        pop hl
        ld de,-eb_tab
        add hl,de
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld e,h
        ld d,0
        ld hl,m6_fb
        add hl,de
        push hl                 ; seen in the picture before?
        ld e,EB_N
        add hl,de
        ld a,(v9_npic)
        ld c,(hl)
        ld (hl),a
        inc c
        cp c
        pop hl
        ld a,(cr_tk)
        ld b,a
        ld a,(ix+13)
        jr nz,m6b7              ; (no: made since then; a picture shows three ticks at most, so +13's 2 is its third)
        cp 2
        jr nc,m6b1
m6b7:   cpl                     ; its first tick: cr_tk - (+13) - 1
        add a,b
        ld (hl),a
m6b1:   ld a,b
        sub (hl)                ; n
        ld c,a
        cp 5
        jr nc,m6b2
        push bc
        call m6_org             ; the flash, at its place less n steps
        ld a,(ix+1)
        add a,M4_FBF & 255
        ld c,a
        ld b,M4_FBF/256
        call M4_OBJ
        pop bc
m6b2:   ld a,c                  ; (n - 2) / 3, from 0 to 5
        ld b,0
        sub 2
        jr c,m6b4
m6b3:   sub 3
        jr c,m6b4
        inc b
        bit 2,b
        jr z,m6b3
        sub 3                   ; (4: the fifth, or past it the last)
        jr c,m6b4
        inc b
m6b4:   ld a,(ix+1)             ; + 6 x the direction
        ld c,a
        add a,a
        add a,c
        add a,a
        add a,b
        ld c,a
        ld b,0
        ld hl,M4_FB
        add hl,bc
m6b5:   ld b,h
        ld c,l
        ld l,(ix+3)
        ld h,(ix+4)
        ld e,(ix+6)
        ld d,(ix+7)
        jp M4_OBJ
m6b6:   ld hl,M4_SPARK          ; the spark, mirrored with its bullet (directions 5-8): msx/v9k/v9r4.asm m4_bul's
        ld a,(ix+1)
        sub 5
        cp 4
        jr nc,m6b5
        inc hl
        jr m6b5
m6_org: ld a,(ix+5)             ; HL, DE = x, y less C steps (1-4), by its places and steps in 1/256 px
        ld l,(ix+6)
        ld h,(ix+7)
        ld e,(ix+10)
        ld d,(ix+11)
        call m6_bk
        push hl
        ld a,(ix+2)
        ld l,(ix+3)
        ld h,(ix+4)
        ld e,(ix+8)
        ld d,(ix+9)
        call m6_bk
        pop de
        ret
m6_bk:  push bc                 ; HL:A less C times DE (signed); C kept
        ld b,c
        ld c,a
m6k1:   ld a,c
        sub e
        ld c,a
        ld a,l
        sbc a,d
        ld l,a
        ld a,h
        sbc a,0
        bit 7,d
        jr z,m6k2
        inc a
m6k2:   ld h,a
        djnz m6k1
        pop bc
        ret
        if (M4_FBF & 255) > 247
        error "msx/v9k/v9mach4.asm: M4_FBF's nine numbers cross a page"
        endif

; --- the rollers $1B: the belt's two ends, at x 567 and 679, y 719, by the animated solid's state (kind 3, 0-3). The second
; is a frame on: each of the arcade's counts from the tick that brought it in, 74 ticks apart at his walk, 5 a frame (MAME,
; eight runs: a frame on in 1,313 ticks of 1,787, two in 344, none in 130)
m6_roll:
        ld a,(cr_jk+1)
        or a
        ret z
        ld b,a
        ld c,0
        ld hl,PAL_RAM+SDR_OBJ+SO_KIND
        ld de,SO_LEN
m6r1:   ld a,(hl)
        cp 3
        jr z,m6r2
        add hl,de
        inc c
        djnz m6r1
        ret
m6r2:   ld b,0
        ld hl,H_BLK+SDO_ST
        add hl,bc
        ld a,(hl)
        and 3
        push af
        ld c,a
        ld hl,M4_ROLL
        add hl,bc
        ld b,h
        ld c,l
        ld hl,567
        ld de,719
        call M4_OBJ
        pop af
        inc a
        and 3
        ld c,a
        ld b,0
        ld hl,M4_ROLL+4
        add hl,bc
        ld b,h
        ld c,l
        ld hl,679
        ld de,719
        jp M4_OBJ

; --- the magnets $21 with their whole chains: while one drops or rises
m6_mags:
        ld ix,M6_MGS
        ld b,3
m6m1:   push bc
        ld a,(ix+0)             ; (0 not yet; 3 dying, 4 gone: not drawn)
        dec a
        cp 2
        jr nc,m6m2
        ld l,(ix+4)
        ld h,(ix+5)
        push hl
        call h6_nr
        pop hl
        jr nc,m6m2
        push hl
        ld l,(ix+2)
        ld h,(ix+3)
        ld de,M4_MAG_DY
        add hl,de
        ex de,hl
        pop hl
        ld bc,M4_MAG
        call M4_OBJ
m6m2:   ld de,M6_MGL
        add ix,de
        pop bc
        djnz m6m1
        ret

; --- a press destroyed: its gantry leaves layer A. m6_col: the front's column C on its way into the ring, its tiles in
; CELLBUF (words; the world's rows 16-31, then 0-15). m6_gone: the columns the ring may hold already, for the blank of the
; first picture without the press (h6_vbl)
m6_col: ld hl,m4_nop0           ; a count, then (dw the tile column x 32 + the row, dw the tile)
        ld a,c
        cp M4_NOPC1
        jr c,m6l1
        ld hl,m4_nop1
m6l1:   srl c                   ; C = the tile column
        ld b,(hl)
        inc hl
m6l2:   ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push hl
        ex de,hl
        ld e,l                  ; (its low 5 bits: the row)
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,h
        pop hl
        cp c
        jr nz,m6l3
        ld a,e
        and 31
        xor 16
        add a,a
        ld e,a
        ld d,CELLBUF/256
        ld a,(hl)
        ld (de),a
        inc hl
        inc e
        ld a,(hl)
        ld (de),a
        dec hl
m6l3:   inc hl
        inc hl
        djnz m6l2
        ret
        if CELLBUF & 255
        error "msx/v9k/v9mach4.asm: CELLBUF off its page"
        endif

m6_gone:
        ld hl,m4_nop0+3         ; its first place's tile
        ld a,32+M4_NOPC0        ; (the front's first column is the world's 32nd)
        bit 1,c
        jr nz,m6n1
        ld hl,m4_nop1+3
        ld a,32+M4_NOPC1
m6n1:   ld (m6_wc),a
        ld a,V4_FTIL_B
        call map8
        ld de,M6_NB
        ld b,5                  ; its tile columns: the posts' 7 tiles, the top's 1
m6n2:   ld c,7
        ld a,b
        dec a
        and 3
        jr z,m6n3
        ld c,1
m6n3:   push bc
        ld b,0                  ; the tiles' left names, then the right ones
        call m6_nc
        ld b,4
        call m6_nc
        ld b,0
        sla c
        sla c
        add hl,bc
        pop bc
        djnz m6n2
        ret
m6_nc:  push hl                 ; HL -> C places' tiles: a column at DE, the names at B in each tile
        push bc
        ld a,(m6_wc)
        ld (de),a
        inc a
        ld (m6_wc),a
        inc de
        ld a,c
        add a,a
        ld (de),a
        inc de
m6n4:   push bc
        push hl
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        add hl,hl
        add hl,hl
        add hl,hl
        ld c,b
        ld b,0
        add hl,bc
        ld bc,V4_FTIL_A
        add hl,bc
        ldi
        ldi
        ldi
        ldi
        pop hl
        ld bc,4
        add hl,bc
        pop bc
        dec c
        jr nz,m6n4
        pop bc
        pop hl
        ret
        include "T4_m4_nop0.inc"
        include "T4_m4_nop1.inc"

; ======================================================================================================================
; the pieces over map 4's page 0 (msx/v9k/v9lay4.inc)
m6_ovl:
        dw M4_R6, m6a_e-m6a_s
m6a_o:  org M4_R6
m6a_s:
; --- list 4: the slabs, the presses
h6_l4:  ld hl,M4_L1             ; the slabs $12 of the crowd's list drawn and taken out of it (msx/v9k/v9r4.asm m4_one's is
        ld b,(hl)               ; list 1)
        inc hl
        ld d,h
        ld e,l
        inc b
        jr h6a4
h6a1:   push bc
        ld c,(hl)
        inc hl
        ld b,(hl)
        inc hl
        push hl
        ld hl,en_type-en_on
        add hl,bc
        ld a,(hl)
        cp 012h
        jr z,h6a2
        ld a,c
        ld (de),a
        inc de
        ld a,b
        ld (de),a
        inc de
        jr h6a3
h6a2:   push de
        ld bc,M4_SLAB
        call h6_xy
        ld hl,M4_L1
        dec (hl)
        pop de
h6a3:   pop hl
        pop bc
h6a4:   djnz h6a1
        ld hl,M6_PNR            ; the presses, while a gantry is near the window
        call h6_nr
        ld hl,f6_prs
        call c,h6_far
        ld a,(nsat)
        ld (m6_at),a
        ret

h6_lif: ld hl,LF_RAM            ; --- the lift's platform
        ld a,(hl)
        or a
        ret z
        inc hl
        ld bc,M4_LIFT
h6_xy:  inc hl                  ; BC = a number, HL -> the byte before its x, y: drawn when near the window
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push de
        ld e,(hl)
        inc hl
        ld d,(hl)
        pop hl
        push hl
        push de
        call h6_nr
        pop de
        pop hl
        ret nc
        jp M4_OBJ

h6_nr:  ld de,(camxw)           ; HL = a world x: CY within 64 px of the window
        or a
        sbc hl,de
        ld de,64
        add hl,de
        ld a,h
        cp 2
        ret
h6_dd:  lddr
        ret

h6_sh:  ld hl,shots             ; --- his shots: any of weapon 3's?
        ld b,NSHOTS
        ld de,SHOT_LEN
h6s1:   ld a,(hl)
        sub 48
        cp 16
        jr c,h6s2
        add hl,de
        djnz h6s1
        ret
h6s2:   ld hl,f6_w3
        jr h6_far
h6_eb:  ld a,(ix+0)             ; --- a bullet past the gunmen's: the fireball
        cp 3
        ret nz
        ld hl,f6_fb
h6_far: ld a,FAR38_BANK
        jp fx_far

h6_l3:  ld hl,679               ; --- list 3: the rollers (x 567, 679: the cameras 232-743)
        call h6_nr
        ld hl,f6_rol
        call c,h6_far
        jp M4_R7+0
h6_l1:  ld a,(camxw+1)          ; --- list 1: the magnets (x 487, 711, 1239)
        cp 5
        ld hl,f6_mag
        call c,h6_far
        jp M4_R7+3
h6_rnd: ld hl,0                 ; --- a round's or a new life's set-up
        ld (m6_pn),hl           ; (and m6_dn)
        jp h6_rn2

; --- the list is whole: the gantries' places that the entries behind the presses touch (|dx|, |dy| < 16), marked in m6_mk
h6_end: ld hl,(camxw)           ; (a gantry on the window: x 768-847, 880-959)
        ld de,-(M6_GX0-255)
        add hl,de
        ret nc
        ld de,-(M6_GX1+80-M6_GX0+255)
        add hl,de
        ret c
        ld de,M6_GX1+80-(M6_GX0-16)
        add hl,de               ; the camera less 752
        ld a,l
        ld (h6e3+1),a
        ld a,h
        ld (h6e4+1),a
        ld hl,m6_mk
        xor a
h6e1:   ld (hl),a
        inc l
        bit 5,l
        jr nz,h6e1
        ld a,(camyw)
        sub 255 & (M6_GY-17)
        ld c,a
        ld a,(nsat)
        ld hl,m6_at
        sub (hl)
        ret z
        ld b,a
        ld l,(hl)
        ld h,0
        add hl,hl
        add hl,hl
        ld de,SATBUF
        add hl,de
h6e2:   ld a,(hl)               ; its y - 1: E = the world's y - 624, 1-127 (mod 256: what is 256 off lies off the window)
        add a,c
        ld e,a
        dec a
        cp 127
        inc hl
        inc hl
        jr nc,h6e7
        ld a,(hl)               ; its x: D = the world's x - 752
        inc hl
h6e3:   add a,0
        ld d,a
        ld a,(hl)
h6e4:   adc a,0
        and 3
        jr nz,h6e8
        push hl
        ld hl,m6_mk
        ld a,d
        cp M6_GX1-M6_GX0
        jr c,h6e5
        sub M6_GX1-M6_GX0       ; (the second gantry)
        ld l,255 & (m6_mk+16)
h6e5:   cp 96
        jr nc,h6e6
        push bc                 ; A = 0-95, E: the columns A / 16 and, past its place, the next; the rows E / 16 the same
        ld d,a
        and 0F0h
        rlca
        rlca
        rlca
        rlca
        ld b,a
        inc b
        ld a,080h
h6k1:   rlca
        djnz h6k1
        ld b,a
        ld a,d
        and 15
        ld a,b
        jr z,h6k2
        add a,a
        or b
h6k2:   ld b,a
        ld a,e
        rrca
        rrca
        rrca
        rrca
        and 7
        add a,l
        ld l,a
        ld a,(hl)
        or b
        ld (hl),a
        ld a,e
        and 15
        jr z,h6k3
        inc l
        ld a,(hl)
        or b
        ld (hl),a
h6k3:   pop bc
h6e6:   pop hl
        jr h6e8
h6e7:   inc hl
h6e8:   inc hl
        djnz h6e2
        ld hl,f6_cov
        jp h6_far
h6_col: ld a,c                  ; --- C = a column of the front: a destroyed press's (64-73, 78-87)?
        sub M4_NOPC0
        cp M4_NOPC1-M4_NOPC0+M4_NOPCN
        ret nc
        ld hl,PRS
        cp M4_NOPC1-M4_NOPC0
        jr c,h6l1
        ld l,255 & (PRS+PR_LEN)
h6l1:   ld a,(hl)
        cp 5
        ret nz
        ld hl,f6_col
        jp h6_far

h6_vbl: ld a,(m6_pn)            ; --- the blank of the first picture without a press: its columns that the ring holds, the
        or a                    ; rows 16-29 of the names (the window's lines 92 on: the beam is far above)
        ret z
        xor a
        ld (m6_pn),a
        ld hl,M6_NB
        ld b,10
h6v1:   push bc
        ld c,(hl)
        inc l
        ld b,(hl)
        inc l
        ld a,c
        and 3Fh
        ld e,a
        ld d,RING_F/256
        ld a,(de)
        cp c
        jr nz,h6v4
        sla e
        ld d,0C8h               ; (7C000h + 16 x 128)
h6v2:   ld a,7
        call r0_wadr
        ld a,(hl)
        out (V9_VRAM),a
        inc l
        ld a,(hl)
        out (V9_VRAM),a
        inc l
        ld a,e
        add a,128
        ld e,a
        jr nc,h6v3
        inc d
h6v3:   djnz h6v2
        jr h6v5
h6v4:   ld a,b
        add a,a
        add a,l
        ld l,a
h6v5:   pop bc
        djnz h6v1
        ret
m6a_x:
        if $ > M4_R6E
        error "msx/v9k/v9mach4.asm: the machines' code passes its room in page 0"
        endif
m6a_e:  org m6a_o+(m6a_e-m6a_s)
        if (RING_F & 255) | (M6_NB & 255)
        error "msx/v9k/v9mach4.asm: the ring or the names off their page"
        endif

        dw M4_R6B, m6b_e-m6b_s
m6b_o:  org M4_R6B
m6b_s:
; --- a record's pieces, every object's of map 4: msx/v9k/v9r.asm's loop (pr_1) is led here. HL -> the first piece, B = how
; many, ax16 and ay16 its object's place. 54 us a piece for 96 there (turbo R, its cell in a slot); one off the window 14 for
; 55, and it takes no slot. What has the green of a hit's flash or stands in the top HUD band's lines (G_ON), and a table
; nearly full, stay there
h6p9:   push bc                 ; (that loop's first bytes, which the jump to h6_pr took)
        ld e,(hl)
        inc hl
        jp X31_pr_1+3
h6_pr:  ld a,(G_ON)
        or a
        jr nz,h6p9
        ld a,(nsat)
        add a,b
        cp 126
        jr nc,h6p9
h6p1:   push bc
        ld e,(hl)               ; the word: the cell's key, bits 12 and 14 its bank, 13 MXC06's flash
        inc hl
        ld d,(hl)
        inc hl
        ld c,(hl)               ; its place in the object
        inc hl
        ld b,(hl)
        inc hl
        push hl
        bit 5,d
        jr z,h6p2
        ld a,(v9_npic)          ; (every other picture)
        rrca
        jr nc,h6po
h6p2:   ld hl,(ax16)            ; C = x's low byte, -15 to 255 (below 0: D's bit 7)
        bit 7,c
        jr z,h6p3
        dec h
h6p3:   ld a,l
        add a,c
        ld c,a
        ld a,h
        adc a,0
        jr z,h6p4
        inc a
        jr nz,h6po
        ld a,c
        cp 0F1h
        jr c,h6po
        set 7,d
h6p4:   ld hl,(ay16)            ; B = y's, -15 to 211
        bit 7,b
        jr z,h6p5
        dec h
h6p5:   ld a,l
        add a,b
        ld b,a
        ld a,h
        adc a,0
        jr z,h6p6
        inc a
        jr nz,h6po
        ld a,b
        cp 0F1h
        jr c,h6po
        jr h6p7
h6p6:   ld a,b
        cp 212
        jr nc,h6po
h6p7:   ld a,d                  ; E = the cell's slot, marked as this picture's
        and 0Fh
        or KEYMAP/256
        ld h,a
        ld l,e
        ld a,(hl)
        or a
        jr z,h6pm
        dec a
        ld e,a
        ld l,a
        ld h,SLOTPIC/256
        ld a,(v9_npic)
        ld (hl),a
h6p8:   ld hl,nsat              ; the table's next entry
        ld a,(hl)
        inc (hl)
        ld l,a
        ld h,SATBUF/1024
        add hl,hl
        add hl,hl
        ld a,b
        dec a
        ld (hl),a
        inc l
        ld (hl),e
        inc l
        ld (hl),c
        inc l
        ld a,d                  ; the word's bits 14, 12: 00 bank 2, 01 3, 10 1, 11 0; bits 7-6 of the entry's last byte
        and 10h
        add a,a
        add a,a
        add a,80h
        bit 6,d
        jr z,h6pa
        xor 0C0h
h6pa:   bit 7,d
        jr z,h6pb
        or 3
h6pb:   ld (hl),a
        ld a,b                  ; its 16 lines' counts
        cp 212
        jr nc,h6pn
        call X31_pr1
h6po:   pop hl
        pop bc
        dec b
        jp nz,h6p1
        ret
h6pn:   add a,16                ; (above the window: from line 0)
        ld b,a
        xor a
        call X31_pr2
        jr h6po
h6pm:   push bc                 ; a cell in no slot: copied from the store
        push de
        call X31_slot_of
        pop de
        pop bc
        jr c,h6po
        ld e,a
        jr h6p8
h6_pc:  ld hl,0100h             ; DE = a word, C, B = its place from ax16, ay16: one piece
        push hl
        push hl
        jp h6p2
h6_rn2: ld hl,f6_rnd
        call h6_far
        jp M4_R7+6
h6_gw:  ds 2*2*M6_GN            ; the covering cells' words (m6_rnd)
m6b_x:
        if $ > M4_R7
        error "msx/v9k/v9mach4.asm: h6_pr passes its room in page 0"
        endif
m6b_e:  org m6b_o+(m6b_e-m6b_s)
        dw X31_pr_1, 3
        jp h6_pr

; --- the hooks
        dw H4_L4, 3
        jp h6_l4
        dw H4_SH, 3
        jp h6_sh
        dw H4_EB, 3
        jp h6_eb
        dw H4_LIFT, 3
        jp h6_lif
        dw H4_L3, 3
        jp h6_l3
        dw H4_L1, 3
        jp h6_l1
        dw H4_END, 3
        jp h6_end
        dw H4_VBL, 3
        jp h6_vbl
        dw H4_COL, 3
        jp h6_col
        dw H4_RND, 3
        jp h6_rnd
        dw X31_osh1+5, 2        ; map 1's drawer of his shots: past the free ones (0FFh) weapon 3's too (48 on), which it
        db 48, 030h             ; would draw as weapon 0's (cp 0FFh, jr z: cp 48, jr nc)
        dw 0
