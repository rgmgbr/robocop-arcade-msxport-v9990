; msx/v9k/v9mach7.asm (FAR49, om2b, 2026-12-22): what round 7 (the code's map 5, the OMNI headquarters) draws beside the crowd and RoboCop, and the
; loops of every picture of that round: the new cells' copies in a queue, a record's pieces the quick way, the walk over the solids near the
; window (msx/v9k/v9mach5.asm's, round 5's: the same code at this round's places), weapon 2's and 3's shots, the stair flights' covering cells.
; m7_set lays the pieces (m7_ovl) over map 5's page 0 at the set's load, into the rooms M7_R1 to M7_R3 (msx/v9k/v9ram7.inc), and the hooks
; (msx/v9k/v9ram4.inc H4_...); what runs seldom stays in this bank and is called through fx_far. The bank lies among the free banks (Makefile,
; --fill FAR49=!...: tools/mkrom.py). Each object is an ENTAB number at a place of the world (tools/v9k/om3: v9p7.inc N7_..., M4_... where the number
; is round 4's), by the rules' bytes of the tick that is drawn.
;
; The depth, front first (build/archive/om3/format.md 7, measured on MAME's lists): the HUD; the explosions; the flights' covering cells; his shots; the
; enemies' shots; his spark; RoboCop; the grenades; the enemies by slot; the solids.

        include "main_labels.inc"
        include "v9k.inc"
        include "v9ram.inc"     ; the renderer's RAM and the V9990's ports
        include "v9rjt.inc"     ; page 0's jump table
        include "v9mt.inc"
        include "far30x.inc"
        include "far31x.inc"    ; FAR31's own labels (page 0's code)
        include "far34x.inc"
        include "v9ovf.inc"
        include "v9ram4.inc"    ; page 0, the segments, the hooks
        include "v9ram7.inc"
        if V9R8
        if V9R9
        include "v9p9.inc"      ; (ot2b) map 7's
        include "v9ram8.inc"
        include "T9_pens.inc"   ; the windows' black pens
        else
        include "v9p8.inc"      ; (oc2b) map 6's
        include "v9ram8.inc"
        include "T8_pens.inc"   ; the windows' black pens
        endif
        else
        include "v9p7.inc"      ; map 5's data in the ROM, its values, its objects' numbers
        include "T7_pens.inc"   ; the windows' black pen
        endif

V9R7:      equ 1                ; (msx/v9k/v9hud4q.asm)

        if (EB_LEN != 16) | (en_y != en_x+2)
        error "msx/v9k/v9mach7.asm: the bullets' table or a block's fields moved"
        endif
        if (KEYMAP & 0FFFh) | (SATBUF & 3) | (SLOTPIC & 255)
        error "msx/v9k/v9mach7.asm: h7_pr's tables moved"
        endif

        org FAR_AT
        if V9R8                 ; (oc2) round 8's: the map's boss bank (tools/mkrom.py boss_bank), its three entries first (msx/far25.asm's order)
        if V9R9                 ; (ot2) round 9's: msx/v9k/v9part9.asm, v9boss9.asm
j_vb_tick:   jp m9_vt
j_vb_feed:   jp x_e7_feed
j_van_wo:    jp x_e7_wo
        else
j_vb_tick:   jp x_b6_vt         ; (msx/ed209.asm through bb_call) the boss point, the fight, the clear
j_vb_feed:   jp x_b6_feed       ;   the V9958's job: none here
j_van_wo:    jp x_b6_wo         ; (msx/enemies.asm en_step's van path) the street slot's tick goes on
        endif
        endif
        jp m7_set               ; FAR_AT+0 (FAR45's r4_set, at the set's load: page 0 on V9_SEG, R4_SEG's copy made and msx/v9k/v9r4.asm's pieces
                                ;   over it; every register free but IX, IY)
        jp r4_hudq              ; FAR_AT+3 (page 0's m4_hfx: a changed HUD)
        if $ != r7_hudq49+3
        error "msx/v9k/v9mach7.asm: r4_hudq off msx/v9k/v9ram7.inc"
        endif
        jp m7_rob               ; FAR_AT+6 (FAR46's b7_rbt: IX = a robot behind the boss, A not 0)
        if $ != r7_rob49+3
        error "msx/v9k/v9mach7.asm: m7_rob off msx/v9k/v9ram7.inc"
        endif
        if V9R9
        jp m8_rob               ; FAR_AT+18 (FAR57's n9_pic, in the fight and after it, DE = the queue's next free place, in and out: msx/v9k/v9boss9.asm)
        if $ != m9_rob55+3
        error "msx/v9k/v9mach7.asm: m8_rob off msx/v9k/v9ram8.inc"
        endif
        endif
        if V9R8
        if V9R9 = 0
        jp m8_names             ; FAR_AT+18 (msx/v9k/v9map7.asm r7_names: a set-up's names; msx/v9k/v9pic8.asm)
        jp m8_pic               ; FAR_AT+21 (msx/v9k/v9r4.asm m4_pcq: a picture's)
        if $ != m8_pic53+3
        error "msx/v9k/v9mach7.asm: m8_names or m8_pic off msx/v9k/v9ram8.inc"
        endif
        jp m8_win               ; FAR_AT+24 (FAR37's s8_win: the windows)
        if $ != m8_win53+3
        error "msx/v9k/v9mach7.asm: m8_win off msx/v9k/v9ram4.inc"
        endif
        endif
m7_set: ld hl,m7_ovl
        call m4_lay
        ld hl,m8_ovl
        call m4_lay
        ld hl,b8_ovl            ; (oc5) the two robots' (msx/v9k/v9boss8.asm)
        jp m4_lay
        else
m7_set: ld hl,m7_ovl
        jp m4_lay
        endif
        include "v9lay4.inc"

; --- his shots of weapon 2 (codes 8-15: 8 + his aim; one picture for the whole shot) and of weapon 3 (48 + the direction; the picture by
; the age, two ticks each, the sixth to the end): msx/v9k/v9mach5.asm m5_sh
m7_sh:  ld a,(pk_f)             ; (nf8) one spent in this very tick (msx/enemies.asm sk_put): the arcade has drawn it at its last place by then
        cp 0C0h                 ; (MAME n5n 3817, n5kr); its spark follows two ticks later
        jr c,m7s0
        ld a,(sk_c)
        ld e,a
        ld d,0
        sub 16                  ; weapon 1's codes are 16-31, weapon 0's 0-7 (msx/v9k/v9r.asm obj_shots)
        ld hl,V9_W1_BASE-16
        jr nc,m7s6
        ld hl,shot_kind3
        add hl,de
        ld e,(hl)
        ld hl,V9_SH_BASE
m7s6:   add hl,de
        ld b,h
        ld c,l
        ld hl,(pk_x)
        ld de,(pk_y)
        call M4_OBJ
m7s0:   ld ix,shots
        ld b,NSHOTS
m7s1:   push bc
        ld a,(ix+0)
        sub 8
        cp 8
        jr c,m7s4
        sub 40
        cp 16
        jr nc,m7s3
        ld c,a                  ; 6 x the direction + the picture
        add a,a
        add a,c
        add a,a
        ld c,a
        ld a,(ix+7)
        srl a
        cp 6
        jr c,m7s2
        ld a,5
m7s2:   add a,c
        ld hl,N7_W3
        jr m7s5
m7s4:   add a,a                 ; 2 x his aim
        ld hl,N7_W2
m7s5:   ld c,a
        ld b,0
        add hl,bc
        ld b,h
        ld c,l
        ld l,(ix+2)
        ld h,(ix+3)
        ld e,(ix+5)
        ld d,(ix+6)
        call M4_OBJ
m7s3:   ld de,SHOT_LEN
        add ix,de
        pop bc
        djnz m7s1
        ret

; --- the stair flights: whoever stands behind one is hidden by its covering cells, sprites of the flight's own picture in front of him (format.md 4,
; 7): one for each cell of the flight's grid that a piece of anybody behind it touches, everybody but the explosions (m7_at on). They are drawn at the
; table's end, as any object, then turned to their place before those (msx/v9k/v9pic4.asm r4_solb's way). DE = the flight's table (T7_cov.inc)
        if V9R8 = 0             ; (oc2: map 6 has no flight that hides anybody)
m7_cov: ex de,hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push hl                 ; its rows
        push de                 ; its x
        ld hl,(camxw)           ; x in the grid + 16 = a sprite's x on the window + (camxw - the flight's x + 16)
        ld bc,16
        add hl,bc
        or a
        sbc hl,de
        ld a,l
        ld (M7_CVA),a
        ld a,h
        ld (M7_CVB),a
        ld hl,M7_CVM            ; no cell marked
        ld b,8
        xor a
m7c1:   ld (hl),a
        inc l
        djnz m7c1
        ld a,(nsat)
        ld (m7_n0),a            ; where the covering cells begin
        ld b,a
        ld a,(m7_at)
        ld l,a
        ld a,b
        sub l
        ld b,a
        call nz,m7_ent
        call nz,M7_CV           ; each entry's cells marked
        pop de
        pop iy
        ld ix,M7_CVM+1          ; (the marks' row 0 is above the grid)
        ld hl,M7_CVY
m7c2:   ld a,(iy+0)             ; a row: HL = its y, DE = the flight's x, IY -> its columns and its first cell's number
        and (ix+0)
        jr z,m7c5
        push de
        push hl
        add a,a
        ld b,a                  ; B = the marks, L = the cells: a column a turn, from bit 7 on; H = the next cell's number, DE = its x
        ld l,(iy+0)
        sla l
        ld h,(iy+1)
m7c3:   bit 7,l
        jr z,m7c4
        bit 7,b
        jr z,m7c6
        push bc
        push de
        push hl
        ld c,h
        ld b,0
        ld hl,N7_COVER
        add hl,bc
        ld b,h
        ld c,l
        ld hl,6                 ; (the row's y, under these three)
        add hl,sp
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ex de,hl
        call M4_OBJ
        pop hl
        pop de
        pop bc
m7c6:   inc h
m7c4:   sla b
        ld a,e
        add a,16
        ld e,a
        jr nc,m7c7
        inc d
m7c7:   sla l
        jr nz,m7c3
        pop hl
        pop de
m7c5:   ld bc,16
        add hl,bc
        inc ix
        inc iy
        inc iy
        ld a,l
        cp (M7_CVY+96)&255
        jr nz,m7c2
        ld a,(nsat)             ; --- C = how many, to their place
        ld hl,m7_n0
        sub (hl)
        ret z
        ld c,a
        neg                     ; (the groups' marks go up with the others)
        ld e,a
        ld hl,g_ebs
        call m7_dn
        ld hl,m7_gs
        call m7_dn
        ld a,(m7_n0)
        ld l,a
        call m7_ent
        push hl
        ld a,c
        add a,a
        add a,a
        ld c,a
        ld b,0
        push bc
        ld de,CELLBUF
        ldir                    ; aside
        dec hl
        ex de,hl                ; DE -> the table's last byte
        ld a,(m7_at)
        ld c,a
        ld a,(m7_n0)
        sub c
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        ld a,h
        ld b,a
        ld a,l
        ld c,a
        pop ix                  ; (their bytes)
        pop hl
        dec hl
        lddr
        inc hl
        ex de,hl
        push ix
        pop bc
        ld hl,CELLBUF
        ldir
        ret
        endif
m7_ent: ld h,0                  ; L = an entry: HL -> it (DE spent; Z kept)
        add hl,hl
        add hl,hl
        ld de,SATBUF
        add hl,de
        ret
        if ((M7_CVM & 255) > 247) | (g_ebe != g_ebs+1) | (m7_ge != m7_gs+1) | (21*4 > 128)
        error "msx/v9k/v9mach7.asm: m7_cov's marks cross a page, the groups' marks moved, or CELLBUF is too short"
        endif

; --- (om4d, 2026-12-23) the picture's end (H4_END): the flights' covering cells, then what gives way. The V9990 leaves out what a line has past its 16th
; sprite, the table's last entries: those would be a man, a machine or a covering cell. So the explosions, the grenades, and the shots of both sides with
; their sparks and the robots' bombs, each group for itself when one of it stands on such a line, go to the table's end for this picture, behind the
; solids, the shots last of all. (The crowd's gate counts the men, the machines, the covering cells and the explosions: msx/v9k/v9gate5.asm.) On map 6 the
; dome robots' fires go before them, each one for itself: who breathes it keeps his sprites (msx/v9k/v9pic8.asm m8_fir). Rounds 4
; and 5 move the enemies' shots alone (msx/v9k/v9pic4.asm r4_solb). Not while the boss hides somebody (msx/v9k/v9boss7.asm b7_cam)
m7_end:
        if V9R8
        ld a,(m8_bh)            ; (oc2b) a beam or a spike near the window: who stands behind it is behind layer A
        or a
        call nz,m8_beh
        ld a,(m7_at)            ; (no covering cells on map 6: the shots begin behind the explosions)
        else
        ld a,(nsat)
        push af
        ld hl,(camxw)           ; a flight on the window? Its covering cells
        ld de,-(M7_CX0+112)
        add hl,de
        jr c,m7n1
        ld de,112+255
        add hl,de
        ld de,m7_cv0
        jr m7n2
m7n1:   ld de,M7_CX0+112+255-M7_CX1
        add hl,de
        ld de,m7_cv1
m7n2:   call c,m7_cov
        pop bc
        ld a,(nsat)
        sub b
        ld hl,m7_at
        add a,(hl)
        endif
        ld (g_ebs),a            ; the shots begin behind the covering cells, his own first (g_ebe, their end: m7_bmb's)
        if V9R8 = 0             ; (oc2b: on map 6 every sprite stands before the big robots)
        ld a,(m7_b5)            ; (om5b) the boss stands there: the table's last entries are who is behind layer A. An entry in front of it past those
        dec a                   ; would be hidden by theirs where he hides them (openMSX; no manual says): nothing gives way, and they lose what is lost
        ret z                   ; (ck7a: 2 is not 1: he is past the window's edge, but for 7 columns at the most)
        endif
        if V9R8                 ; (oc8) the list may have grown past the table's 125 (M8_OVER): with two floors of robots, their fires and nine bursts it came to
        xor a                   ; 128, and the crate behind them all was left out for a picture. So whatever the lines say the shots stand at the table's end
        ld (m7_n0),a            ; then, and what is past the 125th entry falls out there: a piece of the last robot's burst
        call M7_OV
        call c,m7n3
        ld a,(nsat)
        cp 126
        ret c
        ld a,(m7_n0)
        and 4
        jr nz,m7nz              ; (they have gone there)
        ld hl,(g_ebs)
        ld c,l
        ld a,h
        cp c
        call nz,m7_rt
m7nz:   ld a,125
        ld (nsat),a
        xor a                   ; (its first byte is the 129th entry's: the blank asks it for columns, and this map has none)
        ld (COLQ),a
        ret
        else
        call M7_OV
        ret nc                  ; (no line has more than 16)
        xor a
        ld (m7_n0),a            ; the groups that stand on one: 1 the explosions, 2 the grenades, 4 the shots
        endif
m7n3:   ld a,l                  ; HL -> such a line's count, B = the lines from it to the window's end: the band's lines, D = its first less 16, E = how many
        sub 16                  ; + 15: an entry (its y less 1) is on it when that less D is under E
        ld d,a
        ld e,15
m7n4:   inc e
        inc l
        dec b
        jr z,m7n5
        ld a,(hl)
        cp 17
        jr nc,m7n4
m7n5:   push hl
        push bc
        ld a,(M7_E0)
        ld c,a
        ld a,(m7_at)
        ld b,1
        call m7_tc
        ld hl,(m7_gs)
        ld c,l
        ld a,h
        ld b,2
        call m7_tc
        ld hl,(g_ebs)
        ld c,l
        ld a,h
        ld b,4
        call m7_tc
        if V9R8
        call m8_ftc             ; (oc2b) the dome robots' fires on the band
        endif
        pop bc
        pop hl
        inc b
        dec b
        jr z,m7n6
        ld a,16
        call M7_OVL             ; another band?
        jr c,m7n3
m7n6:
        if V9R8
        call m8_frt             ; (oc2b) they go first: behind the solids, in front of the others that give way
        endif
        ld a,(m7_n0)
        rra
        jr nc,m7n7
        ld a,(M7_E0)
        ld c,a
        ld a,(m7_at)
        call m7_rt
        ld e,a                  ; (the others' places go down by them)
        ld hl,m7_gs
        call m7_dn
        ld hl,g_ebs
        call m7_dn
m7n7:   ld a,(m7_n0)
        and 2
        ld hl,(m7_gs)
        ld c,l
        ld a,h
        call nz,m7_rt
        ld a,(m7_n0)
        and 4
        ret z
        ld hl,(g_ebs)
        ld c,l
        ld a,h
m7_rt:  sub c                   ; the entries C up to A (one at least) to the table's end, in their order, 32 at a time (CELLBUF): A = how many
        push af
m7n8:   push af
        cp 32
        jr c,m7n9
        ld a,32
m7n9:   ld b,a
        call m7_ro
        pop af
        sub 32
        jr z,m7na
        jr nc,m7n8
m7na:   pop af
        ret
m7_ro:  push bc                 ; B entries from C on (32 at most; BC kept)
        ld a,(nsat)
        sub b
        sub c
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        push hl                 ; the bytes behind them
        ld l,c
        call m7_ent
        ld a,b
        add a,a
        add a,a
        ld c,a
        ld b,0
        push hl
        push bc
        ld de,CELLBUF
        ldir                    ; aside
        pop ix
        pop de
        pop bc
        ld a,b
        or c
        jr z,m7nb
        ldir                    ; those behind them down to their place,
m7nb:   push ix
        pop bc
        ld hl,CELLBUF
        ldir                    ; and they behind those
        pop bc
        ret
m7_tc:  sub c                   ; the entries C up to A: one of them on the band (D, E)? Then the group's bit, B, is marked (DE kept)
        ret z
        push bc
        ld b,a
        push de
        ld l,c
        call m7_ent
        pop de
m7t2:   ld a,(hl)
        sub d
        cp e
        jr c,m7t3
        inc hl
        inc hl
        inc hl
        inc hl
        djnz m7t2
        pop bc
        ret
m7t3:   pop bc
        ld hl,m7_n0
        ld a,(hl)
        or b
        ld (hl),a
        ret
m7_dn:  ld a,(hl)               ; two marks at HL less E
        sub e
        ld (hl),a
        inc hl
        ld a,(hl)
        sub e
        ld (hl),a
        ret
        if LINECNT & 255
        error "msx/v9k/v9mach7.asm: LINECNT does not start a page"
        endif
        if V9R8 = 0
        include "T7_cov.inc"    ; m7_cv0, m7_cv1 (tools/v9k/om2/mkv9p7.py)
        endif

; ======================================================================================================================
; the round's own objects (build/archive/om3/format.md 7), each in its place of the list: what stands in front of what is measured on the arcade's lists
; (om1's runs, wherever the dots of two pictures meet): the enemies' shots by their places in the table, the robots' bombs behind them, RoboCop, the
; grenades, the spikes and the bridge's lights, the enemies, the turrets and the robots, the police car. (A turret and a man of the crowd stand in
; either order in the arcade, by the slots they happen to have: the man in front here, as in most of its pictures.) Called through fx_far by the hooks.

; --- an enemy's shot past the gunmen's bullets (H4_EB, IX = it, kept): the sniper's fireball (3), a turret's shell (5), a flame (6). Types 7 and
; 8 are the boss's
m7_eb:  ld a,(ix+0)
        if V9R9 = 0             ; (ot2b: no sniper on map 7)
        cp 3
        jp z,m7_bal
        endif
        cp 5
        if V9R8 & (V9R9 = 0)
        jp nz,b8_eb             ; (no flame on map 6; oc5: 7 and 8 are the big robots', msx/v9k/v9boss8.asm)
        call b8_fl              ; (oc5) the flash at ED-209's gun
        else
        if V9R9                 ; (ot2b) map 7 has all three: the shell, a thug's flame, ED-209's lob (msx/v9k/v9boss9.asm)
        jr z,m7e0
        cp 6
        jp nz,b8_eb
        else
        jr z,m7e3
        cp 6
        ret nz
        endif
        ld a,(ix+1)             ; a flame: 6 x its direction + the step by its age (1 in its first tick), which last 4, 2, 2, 2, 2, 3 ticks
        cp 9
        ret nc
        ld c,a
        add a,a
        add a,c
        add a,a
        ld c,a
        ld a,(ix+14)
        sub 3
        jr nc,m7e1
        xor a
m7e1:   srl a
        cp 6
        jr c,m7e2
        ld a,5
m7e2:   add a,c
        ld hl,N7_FLAME
        jr m7e6
        if V9R9
m7e0:   call b8_fl              ; (the flash at ED-209's gun)
        endif
        endif
m7e3:   ld a,(ix+12)
        or a
        jr nz,m7e4
        ld a,(ix+1)             ; a shell, by its direction
        cp 16
        ret nc
        ld hl,N7_SHELL
        jr m7e6
m7e4:   ld hl,N7_SPARK          ; the spark of a shot that a wall has stopped, mirrored with it (directions 5-8): msx/v9k/v9r4.asm m4_bul's
        ld a,(ix+1)
        sub 5
        cp 4
        sbc a,a
        and 1
m7e6:   call m7_no
m7e7:   ld l,(ix+3)
        ld h,(ix+4)
        ld e,(ix+6)
        ld d,(ix+7)
        jp M4_OBJ
m7_no:  add a,l                 ; BC = HL + A
        ld c,a
        ld a,h
        adc a,0
        ld b,a
        ret

; the sniper's fireball: msx/v9k/v9mach5.asm m5_ball. Its picture by its age n, 1 in its first one; its flash at its first place, ticks 1-2 N7_FBF,
; ticks 3-4 N7_FBF2. m7_fb: its first tick, by its place in eb_tab, then (EB_N on) the picture that drew it last
        if V9R9 = 0
m7_bal: ld a,(ix+12)
        or a
        jr nz,m7e4
        ld a,(ix+1)
        cp 9                    ; (a direction without pictures: none)
        ret nc
        push ix                 ; its byte: m7_fb + (IX - eb_tab) / 16
        pop hl
        ld de,65536-eb_tab
        add hl,de
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld e,h
        ld d,0
        ld hl,m7_fb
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
        jr nz,m7l1              ; (no: made since then; a picture shows three ticks at most, so +13's 2 is its third)
        cp 2
        jr nc,m7l2
m7l1:   cpl                     ; its first tick: cr_tk - (+13) - 1
        add a,b
        ld (hl),a
m7l2:   ld a,b
        sub (hl)
        ld c,a                  ; C = n
        cp 5
        jr nc,m7l4
        push bc
        cp 3
        ld hl,N7_FBF
        jr c,m7l3
        ld hl,N7_FBF2
m7l3:   ld a,(ix+1)
        ld b,c
        push bc
        call m7_no
        pop hl                  ; (H = n)
        push bc
        ld b,h
        call m7_org             ; the flash, at its place less n steps
        pop bc
        call M4_OBJ
        pop bc
m7l4:   ld a,c                  ; (n - 2) / 3, from 0 to 5
        ld c,0
        sub 2
        jr c,m7l6
m7l5:   sub 3
        jr c,m7l6
        inc c
        bit 2,c
        jr z,m7l5
        sub 3                   ; (4: the fifth, or past it the last)
        jr c,m7l6
        inc c
m7l6:   ld a,(ix+1)             ; + 6 x its direction
        ld b,a
        add a,a
        add a,b
        add a,a
        add a,c
        ld hl,N7_FB
        jp m7e6
m7_org: ld a,(ix+5)             ; HL, DE = x, y less B steps (1-4), by its places and steps in 1/256 px
        ld l,(ix+6)
        ld h,(ix+7)
        ld e,(ix+10)
        ld d,(ix+11)
        call m7_bk
        push hl
        ld a,(ix+2)
        ld l,(ix+3)
        ld h,(ix+4)
        ld e,(ix+8)
        ld d,(ix+9)
        call m7_bk
        pop de
        ret
m7_bk:  push bc                 ; HL:A less B times DE (signed); B kept
        ld c,a
m7k1:   ld a,c
        sub e
        ld c,a
        ld a,l
        sbc a,d
        ld l,a
        ld a,h
        sbc a,0
        bit 7,d
        jr z,m7k2
        inc a
m7k2:   ld h,a
        djnz m7k1
        pop bc
        ret
        endif

; --- the robots' bombs (H4_ROB: behind the enemies' shots, in front of RoboCop; NC, he is drawn by msx/v9k/v9r4.asm): msx/far27.asm x_dbm_tick's slots
; (om5b) None in the ticks in which the shots wait (J7_SQ: he draws his gun, or puts it away at the round's end): the arcade's task that moves them
; draws them too (MAME n7n: a bomb thrown at 2284, still and unseen until 2334)
m7_bmb: ld a,(J7_SQ)
        and 3
        jr nz,m7b0
        if V9R8
        ld hl,m8_bms            ; (oc2b) map 6's nine places (msx/ram.inc DBM_N6)
        ld b,DBM_N6
m8bm1:  ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push hl
        push bc
        push de
        pop ix
        call m7b1
        pop bc
        pop hl
        djnz m8bm1
        else
        ld ix,DBM_S0
        call m7b1
        ld ix,DBM_S1
        call m7b1
        ld ix,DBM_S2
        call m7b1
        ld ix,DBM_S3
        call m7b1
        endif
m7b0:   ld a,(nsat)             ; (om4d) the shots' group ends here (m7_end)
        ld (g_ebe),a
        or a
        ret
m7b1:   ld a,(ix+0)
        cp DBM_T
        ret nz
        ld l,(ix+6)
        ld h,(ix+7)
        ld a,(ix+11)
        bit 7,a
        jr z,m7b3               ; in flight: one of two pictures (+11 bit 1)
        ld c,a
        ld a,(ix+10)            ; its burst's calls: none yet, the ball once more where it was: on the ground (bit 6: not his body) 24 lower than its
        or a                    ; place is by now
        jr z,m7b2
        rrca                    ; else one of the explosion's six, the fourth part of the calls, a dot left of its place and 23 below
        rrca
        and 7
        ld e,a
        add a,a
        add a,e
        add a,a
        inc a
        ld c,a
        ld b,0
        if N7_EXPL
        error "msx/v9k/v9mach7.asm: the explosion's pictures are not the numbers' first"
        endif
        ld de,23
        add hl,de
        ex de,hl
        ld l,(ix+3)
        ld h,(ix+4)
        dec hl
        jp M4_OBJ
m7b2:   ld a,c
        bit 6,a
        jr nz,m7b3
        ld de,24
        add hl,de
m7b3:   ex de,hl
        and 2
        rrca
        ld hl,N7_BOMB
        call m7_no
        ld l,(ix+3)
        ld h,(ix+4)
        jp M4_OBJ

; --- behind the grenades (H4_L3): the floor's spikes, the bridge's lights
m7_l3:  ld a,(nsat)             ; (om4d) the grenades' group ends here (m7_end)
        ld (m7_ge),a
        if V9R9
        jp b9_l3                ; (ot2b) behind him, his shots, the sparks and the grenades, in front of the crowd: ED-209's missiles, then the president,
        endif                   ; then the kidnapper (msx/v9k/v9boss9.asm)
        if V9R8
        ret                     ; (oc2b: map 6's spikes and beams are layer A's: msx/v9k/v9pic8.asm m8_gr)
        else
        ld bc,3*256+M7_SPK
        ld ix,m7_fit+4*M7_SPK
        call m7_ff
; The lights $1B: the one at x 1047 shows pictures 13 to 16, the two dials 9 to 12, a step every 5 ticks, each from the second one on as it comes in
; (MAME: the camera at 775, 959, 1135 or past it). The rules' solid for them stands still on this map (msx/solids.asm x_sd_tick leaves out
; msx/far10.asm x_an10): m7_bx = the ticks of each one's round, 1 to 20 (0: not yet), m7_tkl the tick of the last picture. They run on through his
; death into the new life, as the arcade's (MAME n7d4 1597-1651)
        ld a,(cr_tk)
        ld hl,m7_tkl
        ld b,(hl)
        ld (hl),a
        sub b
m7x1:   sub 20                  ; C = the ticks since then (none while he draws his gun: nobody's run)
        jr nc,m7x1
        add a,20
        ld c,a
        ld a,(r_seq)
        and 3
        jr z,m7x2
        ld c,0
m7x2:   ld hl,m7_bx
        ld ix,m7_lit
        ld b,3
m7x3:   push bc
        push hl
        ld hl,(camxw)
        ld e,(ix+0)
        ld d,(ix+1)
        or a
        sbc hl,de
        ex de,hl
        pop hl
        ld a,0
        jr c,m7x4
        or (hl)
        jr z,m7x3b              ; (it has just come: 1)
        add a,c
        cp 21
        jr c,m7x4
        sub 21
m7x3b:  inc a
m7x4:   ld (hl),a
        or a
        jr z,m7x8
        ld a,e                  ; (DE: how far the camera is past its coming) left of the window by now: only its ticks go on
        sub 0+M7_LTO&255
        ld a,d
        sbc a,M7_LTO/256
        jr nc,m7x8
        ld a,(hl)
        dec a
m7x5:   push hl
        ld e,1                  ; (its second picture first, four round)
m7x6:   sub 5
        jr c,m7x7
        inc e
        jr m7x6
m7x7:   ld a,e
        and 3
        add a,(ix+2)
        ld hl,N7_BOX
        call m7_no
        ld l,(ix+3)
        ld h,(ix+4)
        ld de,431
        call M4_OBJ
        pop hl
m7x8:   ld de,5
        add ix,de
        inc hl
        pop bc
        djnz m7x3
        ret
M7_LTO:    equ 288+32               ; (a light is 288 px at most from where the camera calls it, its pictures reach 16 to the right)
m7_lit: dw 775                  ; each light: the camera as it comes, its first picture past N7_BOX, its x
        db 4
        dw 1047
        dw 959
        db 0
        dw 1247
        dw 1135
        db 0
        dw 1423
        endif

; --- behind the enemies (H4_L1): the turrets, the robots with their fire, the police car
m7_l1:
        if V9R8                 ; (oc2b) map 6: the turrets alone (its dome robots are men of the crowd: h8_om8)
        jp m8_tur
        else
        ld bc,3*256
        ld ix,m7_fit
        call m7_ff
        ld bc,7*256+6
        ld ix,m7_fit+4*6
        call m7_ff
        ld a,(RBM_AT+2*(SL_LEN-1))              ; (msx/far23.asm RB_BLK, RB_ON: two blocks from en_type on, then the two en_on)
        ld ix,RBM_AT-1
        call m7_rob
        ld a,(RBM_AT+2*(SL_LEN-1)+1)
        ld ix,RBM_AT-1+SL_LEN-1
        call m7_rob
        ld hl,(camxw)                           ; the car at (295, 479), its roof light by an_phase (msx/v9k/v9map7.asm r4_rnd)
        ld de,295+P4_CAR_X1
        or a
        sbc hl,de
        ret nc
        ld a,(an_phase)
        and 3
        ld hl,N7_CAR
        call m7_no
        ld hl,295
        ld de,479
        jp M4_OBJ
        endif
m7_rob: or a                    ; a robot: its fire over its open picture, then itself; both green in the tick after a hit alone (MAME n7s 2358, n7n 1341)
        ret z
m7_ro1:                         ; (oc2b) IX = one that is there
        ld a,(ix+en_hid-en_on)
        or a
        ret nz
        ld a,(ix+en_f1e-en_on)
        sub 9
        cp 4
        ld hl,N7_RFIRE
        if V9R8
        call c,m8_fir           ; (oc2b) its entries noted: past 16 on a line the fire gives way (m7_end)
        else
        call c,m7r2
        endif
        ld a,(ix+en_frame-en_on)
        dec a
        cp 9
        ret nc
        ld hl,N7_ROBOT
        if V9R8
        call m8_rtop            ; (oc2b) under the weapon's icon: N8_ROBTOP (msx/v9k/v9pic8.asm)
        endif
m7r2:   call m7_no
        ld a,(ix+en_flash-en_on)
        ld l,(ix+en_x-en_on)
        ld h,(ix+en_x-en_on+1)
        ld e,(ix+en_y-en_on)
        ld d,(ix+en_y-en_on+1)
m7r3:   dec a
        jp z,M4_OBJG
        jp M4_OBJ

; --- the fixed fighters (msx/fighters.inc: FF_ST a byte a record, FF_S its slot's five): B records from C on, IX -> their places
        if V9R8 = 0
m7_ff:  ld h,FF_ST/256
        ld a,c
        add a,FF_ST&255
        ld l,a
m7f1:   ld a,(hl)               ; waiting (0), gone (FFh), or 1 + its slot
        dec a
        cp FF_SLOTS
        jr nc,m7f2
        push hl
        push bc
        call m7_fx
        pop bc
        pop hl
m7f2:   inc l
        inc c
        ld de,4
        add ix,de
        djnz m7f1
        ret
m7_fx:  ld l,a                  ; A = its slot, C = its record
        add a,a
        add a,a
        add a,l
        ld l,a
        ld h,0
        ld de,FF_S
        add hl,de
        ld b,(hl)               ; (its ticks in bits 4 and 5)
        inc hl
        inc hl
        inc hl
        ld a,(hl)               ; its picture, 1 on (0: a spike that is down)
        dec a
        cp 7
        ret nc
        ld d,a
        inc hl
        ld e,(hl)               ; its energy
        ld a,c
        sub M7_SPK
        cp 3
        ld a,d
        ld hl,N7_SPIKE
        jr c,m7f8
; A turret is green in the tick of a hit that leaves it alive and in the next one (MAME n7t 199, 230, 297). The rules keep no count of it: a picture that
; finds less energy than the one before does. m7_tu, by record: its energy in bits 4 to 7, bit 2 while the two ticks run, bits 0-1 its own ticks' count then
        push af
        ld a,b
        rrca
        rrca
        rrca
        rrca
        and 3
        ld d,a                  ; D = its ticks' count
        ld b,0
        ld hl,m7_tu
        add hl,bc
        ld a,e
        add a,a
        add a,a
        add a,a
        add a,a
        ld e,a
        ld a,(hl)
        and 0F0h
        cp e
        jr z,m7f4
        ld a,e
        jr c,m7f3               ; (more than before: it has just come)
        or 4
        or d
m7f3:   ld (hl),a
m7f4:   ld b,0
        bit 2,(hl)
        jr z,m7f6
        ld a,d
        sub (hl)
        and 3
        cp 2
        jr nc,m7f5
        inc b
        jr m7f6
m7f5:   res 2,(hl)
m7f6:   pop af
        ld hl,N7_TURRET
        jr m7f9
m7f8:   ld b,0
m7f9:   push bc
        call m7_no
        pop af                  ; (A = 1: green)
        ld l,(ix+0)
        ld h,(ix+1)
        ld e,(ix+2)
        ld d,(ix+3)
        jp m7r3
M7_SPK:    equ 3                ; the spikes' first record
m7_fit: dw 535,383, 439,351, 583,383, 727,479, 743,479, 759,479, 1031,335       ; the records' places (tools/mkrom.py's ff_tab.inc ff_m5: tests/test_om2b.py)
        dw 1095,335, 1159,335, 1383,335, 1431,335, 1479,335, 1543,335
        if ((FF_ST+13)/256 != FF_ST/256) | (EB_N != 20) | (en_type != en_on+1)
        error "msx/v9k/v9mach7.asm: the fixed fighters' or a block's bytes moved"
        endif
        endif

        if (V9R8 = 0) | V9R9    ; (oc2b: nobody has one on map 6; ot2b: on map 7 thugs $01 alone)
; --- a gunman with the flamethrower ($01, $02, their gun 6: h7_om8, IX = his slot): his own records in place of the types' table's, green while his hit's
; ticks run
m7_tnk: ld a,(ix+en_frame-en_on)
        dec a
        add a,a
        ld c,a
        if V9R9
        ld hl,N9_TANK1          ; in olive, or in palette 8's suit
        ld b,2*16
        ld a,(ix+en_pal-en_on)
        cp 8
        jr nz,m7t1
        ld hl,N9_TANK8
        else
        ld hl,N7_TANK1
        ld b,2*16
        ld a,(ix+en_type-en_on)
        dec a
        jr z,m7t1
        ld hl,N7_TANK2
        ld b,2*7
        endif
m7t1:   ld a,c
        cp b
        ret nc
        ld a,(ix+en_face-en_on)
        and 1
        add a,c
        call m7_no
        ld l,(ix+en_x-en_on)
        ld h,(ix+en_x-en_on+1)
        ld e,(ix+en_y-en_on)
        ld d,(ix+en_y-en_on+1)
        ld a,(ix+en_flash-en_on)
        or a
        jp nz,M4_OBJG
        jp M4_OBJ
        endif

; ======================================================================================================================
; the pieces over map 5's page 0 (msx/v9k/v9lay4.inc)
m7_ovl:
        dw M7_R1, m7a_e-m7a_s
m7a_o:  org M7_R1
m7a_s:
; --- the new cells' copies (store to slot, LMMM) wait for the V9990 in a queue, not the picture for each: a copy takes the V9990 some
; 0.25 ms, and a man in a new pose asks for eight. From H4_TXT to the picture's end only (m7_qn 0: at once, as before). h7_cq (M7_CQ): CMDB
; has SX, SY, DX, DY; what the slots of one picture hold never depends on the order (msx/v9k/v9mach5.asm h5_cq)
h7_cq:  ld a,(m7_qn)
        cp 2
        jr nc,h7q1              ; (others wait before it)
        or a
        jr z,h7q3
        in a,(V9_STAT)          ; CE
        rrca
        jp nc,M7_CUT
h7q1:   ld a,(m7_qt)
        ld e,a
        ld d,M7_Q/256
        ld hl,CMDB
        ld bc,8
        ldir
        ld a,e
        and 07Fh
        ld (m7_qt),a
        ld hl,m7_qn
        inc (hl)
        ld a,(hl)
        cp 17                   ; (no place free: one goes out first)
        jr c,h7_qs
        call X31_ce_wait
        jr h7q2
h7q3:   call X31_ce_wait
        jp M7_CUT
h7_qs:  in a,(V9_STAT)          ; one waits: out, if the V9990 is idle (A, BC, DE, HL spent)
        rrca
        ret c
h7q2:   ld hl,m7_qn
        dec (hl)
        ld a,(m7_qh)
        ld l,a
        ld h,M7_Q/256
        ld de,CMDB
        ld bc,8
        ldir
        ld a,l
        and 07Fh
        ld (m7_qh),a
        jp M7_CUT
h7_qw:  call X31_ce_wait        ; (M7_QW)
        ld a,(m7_qn)
        cp 2
        jr c,h7q4
        call h7q2
        jr h7_qw
h7q4:   xor a
h7q5:   ld (m7_qn),a
        ret
h7_txt: ld a,(nsat)             ; (H4_TXT, before the first object: the explosions come first)
        ld (M7_E0),a
        ld a,1
        jr h7q5

; --- his shots: any of weapon 2's (codes 8-15) or 3's (48-63)?
h7_sh:  ld hl,shots
        ld b,NSHOTS
        ld de,SHOT_LEN
h7s1:   ld a,(hl)
        sub 8
        cp 8
        jr c,h7s2
        sub 40
        cp 16
        jr c,h7s2
        add hl,de
        djnz h7s1
        ret
h7s2:   ld hl,m7_sh
h7_far: ld a,M7_FM
        jp fx_far
h7_osh: ld a,(ix+0)             ; (msx/v9k/v9r.asm obj_shots, IX = a place of the table) CY: not one of weapon 0's and 1's: free (FFh),
        cp 48                   ; or weapon 2's or 3's, which it would draw as weapon 0's
        ccf
        ret c
        cp 16
        ret nc
        cp 8
        ccf
        ret
; --- the flights: from the first entry after list 4's (the explosions, in front of the flights) on, everybody is behind them
h7_l4:  ld a,(nsat)
        ld (m7_at),a
        ret
h7_lft:
        if V9R8
        ld hl,m8_cag            ; (oc2b) the lifts' cages first, in front of the people
        call h7_far
        endif
        ld a,(nsat)             ; (om4d; H4_LIFT, behind RoboCop) the grenades' first entry
        ld (m7_gs),a
        ret
h7_end: ld hl,m7_end            ; the list is whole
        jr h7_far
        if V9R8 = 0
h7_cv:  ld a,(hl)               ; (M7_CV, m7_cov's) HL -> B entries of the table: the cells of the flight's grid that each touches into h7cvm, a
        inc hl                  ; byte a row: 40h the first column, 1 the seventh (80h: left of the grid), the first byte the row above it
        inc hl
        sub M7_CVY-V9_SCROLL7-16
        cp 111
        jr nc,h7cv9
        ld c,a                  ; C = y in the grid + 15 (E = x + 16)
        inc hl
        ld a,(hl)
        dec hl
        rrca
        sbc a,a
        ld d,a                  ; (FFh: x below 0)
        ld a,(hl)
h7cva:  add a,0
        ld e,a
h7cvb:  ld a,0
        adc a,d
        jr nz,h7cv9
        bit 7,e
        jr nz,h7cv9
        push hl
        ld h,h7cvt/256
        ld a,e
        rrca
        rrca
        rrca
        rrca
        and 7
        add a,h7cvt&255
        ld l,a
        ld a,e
        and 0Fh
        ld a,(hl)
        jr z,h7cv1
        inc l
        or (hl)
h7cv1:  ld e,a                  ; its columns
        ld a,c
        inc a
        rrca
        rrca
        rrca
        rrca
        and 0Fh
        add a,h7cvm&255
        ld l,a
        ld a,e
        or (hl)
        ld (hl),a
        ld a,c
        rrca
        rrca
        rrca
        rrca
        and 0Fh
        add a,(h7cvm&255)+1
        ld l,a
        ld a,e
        or (hl)
        ld (hl),a
        pop hl
h7cv9:  inc hl
        inc hl
        djnz h7_cv
        ret
h7cvt:  db 80h,40h,20h,10h,8,4,2,1,0
h7cvm:  ds 8,0
        if (h7cvt/256) != ((h7cvm+8)/256)
        error "msx/v9k/v9mach7.asm: h7_cv's bytes cross a page"
        endif
        if (h7_cv != M7_CV) | (h7cva+1 != M7_CVA) | (h7cvb+1 != M7_CVB) | (h7cvm != M7_CVM)
        error "msx/v9k/v9ram7.inc: M7_CV or its three are not msx/v9k/v9mach7.asm's"
        endif
        endif
; --- an enemy's shot past the gunmen's bullets (IX = it, kept): msx/v9k/v9r4.asm m4_bul
h7_eb:  ld hl,m7_eb
        jr h7fr
h7_rob: ld hl,m7_bmb
        jr h7fr
h7_l3:  ld hl,m7_l3
        jr h7fr
        if V9R8 = 0
; --- a man of the crowd (msx/v9k/v9r.asm os_vis at its types' table: M2JT+3, for msx/v9k/v9ovf.asm's m2_om8; A = the table's bank, HL -> his type's
; row): with the flamethrower he has records of his own
h7_om8: ld b,a
        ld a,(ix+en_f1e-en_on)
        cp 6
        ld a,b
        jp nz,X31_m2_om8
        ld a,(ix+en_type-en_on)
        cp 3
        ld a,b
        jp nc,X31_m2_om8
        pop de                  ; (os_vis's rest is not wanted)
        ld hl,m7_tnk
        jr h7fr
        else
; --- (oc2b) a man of the crowd (msx/v9k/v9r.asm os_vis at its types' table: M2JT+3; A = the table's bank, HL -> his type's row, IX = his slot): map 6's
; dome robot $1C is one (oc4: msx/v9k/v9gate8.inc), with round 7's own numbers and its fire in front of it
h8_om8: ld b,a
        ld a,(ix+en_type-en_on)
        if V9R9
        dec a
        jr z,h9o1
        cp 01Ch-1
        else
        cp 01Ch
        endif
        ld a,b
        jp nz,X31_m2_om8
        pop de                  ; (os_vis's rest is not wanted)
        ld hl,m7_ro1
        jr h7fr
        if V9R9
h9o1:   ld a,(ix+en_act-en_on)  ; (ot2b) a thug who waits behind his door ($01's action FFh) is not drawn: the rules say so with his first tick, which the
        inc a                   ; round's opening holds back for a second (MAME: 5,734 of 5,734 ticks unseen)
        jr z,h9o2
        ld a,(ix+en_frame-en_on)
        cp 10                   ; one with the flamethrower has records of his own, but flying dead (10 to 12) he is the gunless man
        ld a,b
        jp nc,X31_m2_om8
        ld a,(ix+en_f1e-en_on)
        cp 6
        ld a,b
        jp nz,X31_m2_om8
        pop de
        ld hl,m7_tnk
        jr h7fr
h9o2:   pop de
        ret
        endif
        endif
h7_l1:  ld hl,m7_l1
h7fr:   jp h7_far
h7p9:   push bc                 ; (the green ones, and a table nearly full: that loop; its first bytes, which the jump here took)
        ld e,(hl)
        inc hl
        jp X31_pr_1+3
h7_pr:  ld a,(G_ON)
        or a
        jr nz,h7p9
        ld a,(nsat)
        add a,b
        if V9R8
        cp 126+M8_OVER          ; (oc8) (m7_end)
        else
        cp 126
        endif
        jr nc,h7p9
        ld de,(ax16)
        ld a,e
        ld (h7f1+1),a
        ld a,(ay16)
        ld (h7f2+1),a
        ld a,(ay16+1)
        or d
        ld de,h7p1
        jr nz,h7f9
        ld de,h7f0
h7f9:   ld (h7pj+1),de
        jr nz,h7f8
h7f0:   push bc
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
        jr nz,h7f3
h7f1:   ld a,0                  ; x
        add a,c
        ld l,a
        rra
        xor c
        jp m,h7p2
h7f2:   ld a,0                  ; y
        add a,b
        ld h,a
        rra
        xor b
        jp m,h7p2
        ld a,h
        cp 212
        jp nc,h7p2              ; (below the screen: h7p6 leaves it out)
        ld b,h
        ld c,l
        jp h7p7
h7f3:   jp h7p0
h7f8:   jp h7p1
        if $ > M7_R1E
        error "msx/v9k/v9mach7.asm: the first piece passes its room in page 0"
        endif
        if (h7_cq != M7_CQ) | (h7_qw != M7_QW)
        error "msx/v9k/v9ram7.inc: M7_CQ or M7_QW are not msx/v9k/v9mach7.asm's"
        endif
        if M7_Q & 255
        error "msx/v9k/v9mach7.asm: the copies' queue does not start a page"
        endif
m7a_e:  org m7a_o+(m7a_e-m7a_s)

        dw M7_R2, m7c_e-m7c_s
m7c_o:  org M7_R2
m7c_s:
; --- the solids near the window (M7_SO; msx/v9k/v9pic4.asm r4_sol): A = how many there are, HL = the routine (in the bank at A000h) that draws
; one: IX -> it, C = its index. The others cost no call
h7_so:  ld (h7r4+1),hl
        ld b,a
        ld hl,(camxw)
        ld de,-64
        add hl,de
        ld (h7r1+1),hl
        ld hl,(camyw)
        ld de,-48
        add hl,de
        ld (h7r3+1),hl
        ld c,0
        ld ix,PAL_RAM+SDR_OBJ
h7r0:   ld l,(ix+SO_X)          ; x - camxw from -64 to 319
        ld h,(ix+SO_X+1)
h7r1:   ld de,0
        or a
        sbc hl,de
        ld a,h
        or a
        jr z,h7r2
        dec a
        jr nz,h7r5
        bit 7,l
        jr nz,h7r5
h7r2:   ld l,(ix+SO_Y)          ; y - camyw from -48 to 463 (the routine's own test is closer)
        ld h,(ix+SO_Y+1)
h7r3:   ld de,0
        or a
        sbc hl,de
        ld a,h
        cp 2
        jr nc,h7r5
        push bc
h7r4:   call 0
        pop bc
h7r5:   ld de,SO_LEN
        add ix,de
        inc c
        djnz h7r0
        ret

; --- a record's pieces, the long way (h7_pr above; msx/v9k/v9mach4.asm h6_pr)
h7p1:   push bc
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
        jr z,h7p2
h7p0:   ld a,(v9_npic)          ; (every other picture)
        rrca
        jr nc,h7po
h7p2:   ld hl,(ax16)            ; C = x's low byte, -15 to 255 (below 0: D's bit 7)
        bit 7,c
        jr z,h7p3
        dec h
h7p3:   ld a,l
        add a,c
        ld c,a
        ld a,h
        adc a,0
        jr z,h7p4
        inc a
        jr nz,h7po
        ld a,c
        cp 0F1h
        jr c,h7po
        set 7,d
h7p4:   ld hl,(ay16)            ; B = y's, -15 to 211
        bit 7,b
        jr z,h7p5
        dec h
h7p5:   ld a,l
        add a,b
        ld b,a
        ld a,h
        adc a,0
        jr z,h7p6
        inc a
        jr nz,h7po
        ld a,b
        cp 0F1h
        jr c,h7po
        jr h7p7
h7p6:   ld a,b
        cp 212
        jr nc,h7po
h7p7:   ld a,d                  ; E = the cell's slot, marked as this picture's
        and 0Fh
        or KEYMAP/256
        ld h,a
        ld l,e
        ld a,(hl)
        or a
        jr z,h7pm
        dec a
        ld e,a
        ld l,a
        ld h,SLOTPIC/256
        ld a,(v9_npic)
        ld (hl),a
h7p8:   ld hl,nsat              ; the table's next entry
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
        jr z,h7pa
        xor 0C0h
h7pa:   bit 7,d
        jr z,h7pb
        or 3
h7pb:   ld (hl),a
        ld a,b                  ; its 16 lines' counts
        cp 212
        jr nc,h7pn
        call X31_pr1
h7po:   ld a,(m7_qn)            ; a copy waits: out, if the V9990 is idle
        cp 2
        call nc,h7_qs
        pop hl
        pop bc
        dec b
h7pj:   jp nz,h7p1              ; (or h7f0)
        ret
h7pn:   add a,16                ; (above the window: from line 0)
        ld b,a
        xor a
        call X31_pr2
        jr h7po
h7pm:   push bc                 ; a cell in no slot: copied from the store
        push de
        call X31_slot_of
        pop de
        pop bc
        jr c,h7po
        ld e,a
        jr h7p8
h7_shs: ld a,(pk_f)             ; (nf8; H4_SH) a shot spent in this tick (m7_sh), or one of weapons 2 and 3
        cp 0C0h
        jp nc,h7s2
        jp h7_sh
        if $ > M7_R2E
        error "msx/v9k/v9mach7.asm: h7_pr passes its room in page 0"
        endif
        if h7_so != M7_SO
        error "msx/v9k/v9ram7.inc: M7_SO is not msx/v9k/v9mach7.asm's"
        endif
m7c_e:  org m7c_o+(m7c_e-m7c_s)
        dw M7_R3, m7d_e-m7d_s
m7d_o:  org M7_R3
m7d_s:
        if V9R8 = 0             ; (oc2b: no band on map 6)
h7_vi:  ld a,(V9_HOLD)          ; (m4_vi, a new picture at the boss's place, the interrupts off) his band writes bank 0's entries 3 to 14 from line
        ld hl,flow              ; 55 on, the windows' black pen among them: its own dark grey there while he plays, black while a window
        or (hl)                 ; comes, stands or opens (a new life's first picture, the round's end)
        ld hl,h7_ltp
        jr z,h7vi1
h7_ltz: ld hl,h7_ltb            ; (msx/v9k/v9r4.asm m4_w, msx/v9k/v9map7.asm r4_lcl: a window from here on) black
h7vi1:  ld de,SWRAM+M7_LTPEN
        ld bc,3
        ldir
        ret
h7_ltp: db M7_LTR, M7_LTG, M7_LTB
h7_ltb: db 0, 0, 0
        endif
h7_ov:  ld hl,LINECNT           ; (om4d; M7_OV) CY: a line of the window has more than 16 sprites: HL -> its count, B = the lines from it to the end
        ld bc,212*256+0         ; (M7_E0, C's byte: the explosions' first entry in the table)
        ld a,16
h7o1:   cp (hl)                 ; (M7_OVL)
        ret c
        inc l
        djnz h7o1
        ret
        if $ > M7_R3E
        error "msx/v9k/v9mach7.asm: the third room"
        endif
        if V9R8 = 0
        if (h7_vi != M7_VI) | (h7_ltz != M7_LTZ)
        error "msx/v9k/v9ram7.inc: M7_VI, M7_LTZ are not msx/v9k/v9mach7.asm's"
        endif
        endif
        if (h7_ov != M7_OV) | (h7_ov+4 != M7_E0) | (h7o1 != M7_OVL)
        error "msx/v9k/v9ram7.inc: M7_OV and its two are not msx/v9k/v9mach7.asm's"
        endif
m7d_e:  org m7d_o+(m7d_e-m7d_s)
        dw X31_pr_1, 3
        jp h7_pr

; --- the hooks
        dw H4_TXT, 3
        jp h7_txt
        dw H4_L4, 3
        jp h7_l4
        dw H4_SH, 3
        jp h7_shs
        dw H4_EB, 3
        jp h7_eb
        dw H4_ROB, 3
        jp h7_rob
        dw H4_LIFT, 3
        jp h7_lft
        dw H4_L3, 3
        jp h7_l3
        dw H4_L1, 3
        jp h7_l1
        dw M2JT+3, 3
        if V9R8
        jp h8_om8
        else
        jp h7_om8
        endif
        dw H4_END, 3
        jp h7_end
        dw X31_osh1+1, 7        ; map 1's drawer of his shots (its "ld a,(ix+0)", "cp 0FFh", "jr z,osh2")
        call h7_osh
        db 038h, X31_osh2-(X31_osh1+6)          ; (jr c,osh2)
        nop
        nop
        dw 0
        include "v9hud4q.asm"   ; (om4c) the HUD's quick way, round 7's
m7_x:                           ; FAR49's end
