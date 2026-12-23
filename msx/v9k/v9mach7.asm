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
        include "v9p7.inc"      ; map 5's data in the ROM, its values, its objects' numbers
        include "T7_pens.inc"   ; the windows' black pen

V9R7:      equ 1                ; (msx/v9k/v9hud4q.asm)

        if (EB_LEN != 16) | (en_y != en_x+2)
        error "msx/v9k/v9mach7.asm: the bullets' table or a block's fields moved"
        endif
        if (KEYMAP & 0FFFh) | (SATBUF & 3) | (SLOTPIC & 255)
        error "msx/v9k/v9mach7.asm: h7_pr's tables moved"
        endif

        org FAR_AT
        jp m7_set               ; FAR_AT+0 (FAR45's r4_set, at the set's load: page 0 on V9_SEG, R4_SEG's copy made and msx/v9k/v9r4.asm's pieces
                                ;   over it; every register free but IX, IY)
        jp r4_hudq              ; FAR_AT+3 (page 0's m4_hfx: a changed HUD)
        if $ != r7_hudq49+3
        error "msx/v9k/v9mach7.asm: r4_hudq off msx/v9k/v9ram7.inc"
        endif
m7_set: ld hl,m7_ovl
        jp m4_lay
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
        ld hl,g_ebs             ; (the bullets' entries, the crowd's gate's, go up with the others)
        ld a,(hl)
        add a,c
        ld (hl),a
        inc hl
        ld a,(hl)
        add a,c
        ld (hl),a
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
m7_ent: ld h,0                  ; L = an entry: HL -> it (DE spent; Z kept)
        add hl,hl
        add hl,hl
        ld de,SATBUF
        add hl,de
        ret
        if ((M7_CVM & 255) > 247) | (g_ebe != g_ebs+1) | (21*4 > 128)
        error "msx/v9k/v9mach7.asm: m7_cov's marks cross a page, the bullets' marks moved, or CELLBUF is too short"
        endif
        include "T7_cov.inc"    ; m7_cv0, m7_cv1 (tools/v9k/om2/mkv9p7.py)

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
h7_txt: ld a,1                  ; (H4_TXT, before the first object)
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
h7_far: ld a,FAR49_BANK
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
h7_end: ld hl,(camxw)           ; the list is whole: a flight on the window? Its covering cells
        ld de,-(M7_CX0+112)
        add hl,de
        jr c,h7e1
        ld de,112+255
        add hl,de
        ld de,m7_cv0
        jr h7e2
h7e1:   ld de,M7_CX0+112+255-M7_CX1
        add hl,de
        ld de,m7_cv1
h7e2:   ret nc
        ld hl,m7_cov
        jr h7_far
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
; --- an enemy's shot past the gunmen's bullets (IX = it, kept): msx/v9k/v9r4.asm m4_bul
h7_eb:  ret
h7p9:   push bc                 ; (the green ones, and a table nearly full: that loop; its first bytes, which the jump here took)
        ld e,(hl)
        inc hl
        jp X31_pr_1+3
h7_pr:  ld a,(G_ON)
        or a
        jr nz,h7p9
        ld a,(nsat)
        add a,b
        cp 126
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
        if (h7_cq != M7_CQ) | (h7_qw != M7_QW) | (h7_cv != M7_CV) | (h7cva+1 != M7_CVA) | (h7cvb+1 != M7_CVB) | (h7cvm != M7_CVM)
        error "msx/v9k/v9ram7.inc: M7_CQ, M7_QW, M7_CV or its three are not msx/v9k/v9mach7.asm's"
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
        if $ > M7_R3E
        error "msx/v9k/v9mach7.asm: the third room"
        endif
        if (h7_vi != M7_VI) | (h7_ltz != M7_LTZ)
        error "msx/v9k/v9ram7.inc: M7_VI or M7_LTZ is not msx/v9k/v9mach7.asm's"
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
