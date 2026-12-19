; msx/v9k/v9mach5.asm (nf2's frame, nf4's code, 2026-12-19; included at the end of msx/v9k/v9shut4.asm, FAR37): what the
; floors of round 5 (map 3, the narcotics factory) draw beside the crowd and RoboCop: the slabs, the clamps, him held by them, weapon
; 2's and 3's shots, the sniper's fire; and the loops of every picture of map 3: over a record's pieces (h5_pr), over the solids near the
; window (h5_so; msx/v9k/v9pic4.asm draws them, the dropping bar with them). msx/v9k/v9mach4.asm (FAR38, round 4's machines) is the model:
; m5_set lays the pieces (m5_ovl) over map 3's page 0 at the set's load, into the rooms M5_R4 and M5_R4B, and the hooks (msx/v9k/v9ram4.inc
; H4_...); what runs seldom stays in this bank and is called through fx_far. Each object is an ENTAB number at a place of the world
; (tools/v9k/nf3: T5_n3.inc N3_...), by the rules' bytes of the tick that is drawn (build/archive/nf2/iface.md 6).
;
; The depth (docs/V9990_PLAN.md, NF4): the arcade draws the flights in its list 4, among the slabs, the clamps and the explosions, by
; their slots: what comes later stands in front. By flight, from MAME's slots (nf1's 22 runs):
;   flight 1 (x 592-752, y 848-992)      its first slab (record 18) behind it; the two others and the explosions in front
;   flight 2 (x 272-448, y 720-880)      the slabs and the explosions in front
;   flights 3, 4, 5 (y 592-752)          the slabs and the clamps in front, or either; the explosions behind
;   flight 6 (x 1040-1216, y 464-624)    all in front

        include "T5_n3.inc"     ; nf3's numbers alone (tools/v9k/nf2/mkv9p5.py)

M5_BLKN:   equ 5                ; the blocks: the slabs' (0-2), the clamps' (3 the left one, 4 the right one); their on bytes from LF_RAM on
m5_fb:     equ M5_W4            ; EB_N: a fireball's first tick, by its place in eb_tab, then EB_N: the picture that drew it last
        if (EB_LEN != 16) | (2*EB_N > 64) | (LF_RAM & 255) | (en_y != en_x+2)
        error "msx/v9k/v9mach5.asm: the bullets' table, the slabs' on bytes or a block's fields moved"
        endif
        if (KEYMAP & 0FFFh) | (SATBUF & 3) | (SLOTPIC & 255)
        error "msx/v9k/v9mach5.asm: h5_pr's tables moved"
        endif

m5_set: ld hl,m5_ovl            ; (FAR41's r4_set, at the set's load: page 0 on V9_SEG, R4_SEG's copy made and msx/v9k/v9r5.asm's
        jp m4_lay               ;   pieces over it; every register free but IX, IY)
        include "v9lay4.inc"

; --- his shots of weapon 2 (codes 8-15: 8 + his aim; one picture for the whole shot) and of weapon 3 (48 + the direction; the picture by
; the age, two ticks each, the sixth to the end: msx/v9k/v9mach4.asm m6_w3)
m5_sh:  ld a,(pk_f)             ; (nf8) one spent in this very tick (msx/enemies.asm sk_put): the arcade has drawn it at its last place by then
        cp 0C0h                 ; (MAME n5n 3817, n5kr); its spark follows two ticks later
        jr c,m5s0
        ld a,(sk_c)
        ld e,a
        ld d,0
        sub 16                  ; weapon 1's codes are 16-31, weapon 0's 0-7 (msx/v9k/v9r.asm obj_shots)
        ld hl,V9_W1_BASE-16
        jr nc,m5s6
        ld hl,shot_kind3
        add hl,de
        ld e,(hl)
        ld hl,V9_SH_BASE
m5s6:   add hl,de
        ld b,h
        ld c,l
        ld hl,(pk_x)
        ld de,(pk_y)
        call M4_OBJ
m5s0:   ld ix,shots
        ld b,NSHOTS
m5s1:   push bc
        ld a,(ix+0)
        sub 8
        cp 8
        jr c,m5s4
        sub 40
        cp 16
        jr nc,m5s3
        ld c,a                  ; 6 x the direction + the picture
        add a,a
        add a,c
        add a,a
        ld c,a
        ld a,(ix+7)
        srl a
        cp 6
        jr c,m5s2
        ld a,5
m5s2:   add a,c
        ld hl,N3_W3
        jr m5s5
m5s4:   add a,a                 ; 2 x his aim
        ld hl,N3_W2
m5s5:   ld c,a
        ld b,0
        add hl,bc
        ld b,h
        ld c,l
        ld l,(ix+2)
        ld h,(ix+3)
        ld e,(ix+5)
        ld d,(ix+6)
        call M4_OBJ
m5s3:   ld de,SHOT_LEN
        add ix,de
        pop bc
        djnz m5s1
        ret

; --- the sniper's fireball (a bullet of type 3; IX = it, kept): msx/v9k/v9mach4.asm m6_ball; its flash has two pictures here, ticks 1-2
; N3_FBF, ticks 3-4 N3_FBF2
m5_ball:
        ld a,(ix+1)
        cp 9                    ; (a direction without pictures: none)
        ret nc
        ld a,(ix+12)
        or a
        jp nz,m5b6
        push ix                 ; its first tick's byte: m5_fb + (IX - eb_tab) / 16
        pop hl
        ld de,65536-eb_tab
        add hl,de
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld e,h
        ld d,0
        ld hl,m5_fb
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
        jr nz,m5b7              ; (no: made since then; a picture shows three ticks at most, so +13's 2 is its third)
        cp 2
        jr nc,m5b1
m5b7:   cpl                     ; its first tick: cr_tk - (+13) - 1
        add a,b
        ld (hl),a
m5b1:   ld a,b
        sub (hl)                ; n, 1 in its first picture
        ld c,a
        cp 5
        jr nc,m5b2
        push bc
        cp 3
        ld hl,N3_FBF
        jr c,m5b8
        ld hl,N3_FBF2
m5b8:   ld e,(ix+1)
        ld d,0
        add hl,de
        push hl
        call m5_org             ; the flash, at its place less n steps
        pop bc
        call M4_OBJ
        pop bc
m5b2:   ld a,c                  ; (n - 2) / 3, from 0 to 5
        ld b,0
        sub 2
        jr c,m5b4
m5b3:   sub 3
        jr c,m5b4
        inc b
        bit 2,b
        jr z,m5b3
        sub 3                   ; (4: the fifth, or past it the last)
        jr c,m5b4
        inc b
m5b4:   ld a,(ix+1)             ; + 6 x the direction
        ld c,a
        add a,a
        add a,c
        add a,a
        add a,b
        ld c,a
        ld b,0
        ld hl,N3_FB
        add hl,bc
m5b5:   ld b,h
        ld c,l
        ld l,(ix+3)
        ld h,(ix+4)
        ld e,(ix+6)
        ld d,(ix+7)
        jp M4_OBJ
m5b6:   ld hl,N3_SPARK          ; the spark, mirrored with its bullet (directions 5-8): msx/v9k/v9r5.asm m4_bul's
        ld a,(ix+1)
        sub 5
        cp 4
        jr nc,m5b5
        inc hl
        jr m5b5
m5_org: ld a,(ix+5)             ; HL, DE = x, y less C steps (1-4), by its places and steps in 1/256 px
        ld l,(ix+6)
        ld h,(ix+7)
        ld e,(ix+10)
        ld d,(ix+11)
        call m5_bk
        push hl
        ld a,(ix+2)
        ld l,(ix+3)
        ld h,(ix+4)
        ld e,(ix+8)
        ld d,(ix+9)
        call m5_bk
        pop de
        ret
m5_bk:  push bc                 ; HL:A less C times DE (signed); C kept
        ld b,c
        ld c,a
m5k1:   ld a,c
        sub e
        ld c,a
        ld a,l
        sbc a,d
        ld l,a
        ld a,h
        sbc a,0
        bit 7,d
        jr z,m5k2
        inc a
m5k2:   ld h,a
        djnz m5k1
        pop bc
        ret

; --- him held by the clamps (r_state 3, r_body $1C). CY: he is drawn, or it is the blink's picture without him (msx/v9k/v9r5.asm m4_robo).
; By the windows won in the grip, 0-2 (ST3_W; FFh: his death asked); the torso a line lower on walk phases with bit 1; caught
; crouching (r_dir 4) his legs $1D, the torso 11 lines lower: msx/v9k/v9boss4.asm m7_hld
m5_hld: ld a,(r_body)
        cp 01Ch
        jr z,m5h0
        or a
        ret
m5h0:   ld a,(r_invul)
        or a
        jr z,m5h1
        ld a,(V9_HOLD)
        or a
        jr nz,m5h1
        ld a,(v9_npic)
        rrca
        jr nc,m5h1
        call X31_orb_hurt
        scf
        ret
m5h1:   call X31_orb_hurt       ; A = his hit's count at the last picture
        cp 5                    ; (his legs and his torso take one each: green for half of it, msx/v9k/v9r5.asm m4r_g)
        ld a,1
        jr nc,m5h2
        ld hl,(ry)              ; high up in the window: his pieces on the top HUD band's lines through N3_TMAP (m4_robo)
        ld de,(camyw)
        or a
        sbc hl,de
        ld de,-N3_TMAP_Y-64
        add hl,de
        ld a,h
        and 80h
m5h2:   ld (G_ON),a
        ld a,(ST3_W)
        cp 3
        jr c,m5h3
        xor a
m5h3:   ld c,a
        ld a,(r_dir)
        cp 4
        ld a,c
        jr nz,m5h4
        add a,6
        jr m5h5
m5h4:   add a,a
        ld c,a
        ld a,(r_walk)
        and 2
        rrca
        or c
m5h5:   ld c,a
        ld b,0
        ld hl,N3_HELD
        add hl,bc
        ld b,h
        ld c,l
        ld hl,(rx)
        ld de,(ry)
        call M4_OBJ
        xor a
        ld (G_ON),a
        scf
        ret

; ======================================================================================================================
; the pieces over map 3's page 0 (msx/v9k/v9lay4.inc)
m5_ovl:
        dw M5_R4, m5a_e-m5a_s
m5a_o:  org M5_R4
m5a_s:
; --- the flights' depth. h5_xb (M5_XB; msx/v9k/v9r5.asm m4_l4): an explosion's entries, from A on, IX = its place in EX5: behind the
; flights or in front of them. h5_bhd (M5_BHD): A = an entry: it and all after it stand behind layer A (bit 5 of an entry's last byte)
h5_xb:  ld c,a
        ld a,(ix+EX4_X+1)
        cp 4                    ; (x from 1024 on: flight 6; the roof, where layer A is the cab's)
        ret nc
        ld l,(ix+EX4_Y)
        ld h,(ix+EX4_Y+1)
        ld de,-760              ; (flights 1 and 2)
        add hl,de
        ret c
        ld a,c
h5_bhd: ld l,a
        ld a,(nsat)
        sub l
        ret z
        ret c
        ld b,a
        ld h,0
        add hl,hl
        add hl,hl
        ld de,SATBUF+3
        add hl,de
        ld de,4
h5b1:   set 5,(hl)
        add hl,de
        djnz h5b1
        ret

; --- a new scene (M5_MID; msx/v9k/v9r5.asm m4_scn): HL = its record. Bank 0's entries 14 and 15 under the HUD's top group are each scene's
; own here: into the first run of MID, which every picture's MID band writes (tools/v9k/nf3/format.md). At a cut nothing on the screen wears
; an entry that changes, so any time in the tick will do
h5_mid: ld de,N3_SC_MID
        add hl,de
        ld de,SWRAM+N3_SC_MIDAT
        ld bc,6
        ldir
        ret

; --- the new cells' copies (store to slot, LMMM) wait for the V9990 in a queue, not the picture for each: a copy takes the V9990 some
; 0.25 ms, and a man in a new pose asks for eight. From H4_TXT to the picture's end only (m5_qn 0: at once, as before). h5_cq (M5_CQ): CMDB
; has SX, SY, DX, DY; what the slots of one picture hold never depends on the order
h5_cq:  ld a,(m5_qn)
        cp 2
        jr nc,h5q1              ; (others wait before it)
        or a
        jr z,h5q3
        in a,(V9_STAT)          ; CE
        rrca
        jp nc,M5_CUT
h5q1:   ld a,(m5_qt)
        ld e,a
        ld d,M5_T4/256
        ld hl,CMDB
        ld bc,8
        ldir
        ld a,e
        and 07Fh
        ld (m5_qt),a
        ld hl,m5_qn
        inc (hl)
        ld a,(hl)
        cp 17                   ; (no place free: one goes out first)
        jr c,h5_qs
        call X31_ce_wait
        jr h5q2
h5q3:   call X31_ce_wait
        jp M5_CUT
h5_qs:  in a,(V9_STAT)          ; one waits: out, if the V9990 is idle (A, BC, DE, HL spent)
        rrca
        ret c
h5q2:   ld hl,m5_qn
        dec (hl)
        ld a,(m5_qh)
        ld l,a
        ld h,M5_T4/256
        ld de,CMDB
        ld bc,8
        ldir
        ld a,l
        and 07Fh
        ld (m5_qh),a
        jp M5_CUT
h5_qw:  call X31_ce_wait        ; (M5_QW)
        ld a,(m5_qn)
        cp 2
        jr c,h5q4
        call h5q2
        jr h5_qw
h5q4:   xor a
h5q5:   ld (m5_qn),a
        ret
h5_txt: ld a,1                  ; (H4_TXT, before the first object)
        jr h5q5

; --- list 4: the clamps $13, the slabs $12, the arcade's later slot in front; green in their hit's flash
h5_l4:  ld ix,fo_blk+(M5_BLKN-1)*SL_LEN
        ld hl,LF_RAM+M5_BLKN-1
h5a1:   push hl                 ; L = the block, from 4 to 0
        ld a,(hl)
        or a
        jr z,h5a9
        ld a,(ix+en_hid-en_on)
        or (ix+en_dead-en_on)
        jr nz,h5a9
        ld a,(nsat)
        push af
        ld a,l
        ld bc,N3_SLAB
        cp 3
        jr c,h5a2
        ld a,(ix+en_face-en_on) ; 2 x the facing + the frame (1 open, 2 shut)
        add a,a
        add a,(ix+en_frame-en_on)
        add a,255 & (N3_CLAMP-1)
        ld c,a
        ld b,(N3_CLAMP-1)/256
h5a2:   ld l,(ix+en_x-en_on)
        ld h,(ix+en_x-en_on+1)
        ld e,(ix+en_y-en_on)
        ld d,(ix+en_y-en_on+1)
        ld a,(ix+en_flash-en_on)
        or a
        push af
        call z,M4_OBJ
        pop af
        call nz,M4_OBJG
        pop bc                  ; (B = its first entry) flight 1's first slab stands behind the flight
        pop hl
        push hl
        ld a,l
        or a
        jr nz,h5a9
        ld a,(ix+en_y-en_on+1)
        cp 3                    ; (y from 768 on)
        jr c,h5a9
        ld a,(ix+en_x-en_on+1)
        cp 2                    ; (x from 512 on)
        ld a,b
        call nc,h5_bhd
h5a9:   ld de,-SL_LEN
        add ix,de
        pop hl
        dec l
        jp p,h5a1
        ret

; --- his shots: any of weapon 2's (codes 8-15) or 3's (48-63)?
h5_sh:  ld hl,shots
        ld b,NSHOTS
        ld de,SHOT_LEN
h5s1:   ld a,(hl)
        sub 8
        cp 8
        jr c,h5s2
        sub 40
        cp 16
        jr c,h5s2
        add hl,de
        djnz h5s1
        ret
h5s2:   ld hl,m5_sh
h5_far: ld a,FAR37_BANK
        jp fx_far
h5_osh: ld a,(ix+0)             ; (msx/v9k/v9r.asm obj_shots, IX = a place of the table) CY: not one of weapon 0's and 1's: free (FFh),
        cp 48                   ; or weapon 2's or 3's, which it would draw as weapon 0's
        ccf
        ret c
        cp 16
        ret nc
        cp 8
        ccf
        ret
h5_eb:  ld a,(ix+0)             ; --- a bullet past the gunmen's: the fireball
        cp 3
        ret nz
        ld hl,m5_ball
        jr h5_far
h5_rob: ld a,(r_state)          ; --- RoboCop: held by the clamps
        cp 3
        ld hl,m5_hld
        jr z,h5_far
        or a
        ret
; --- a record's pieces, every object's of map 3: msx/v9k/v9r.asm's loop (pr_1) is led here: B of them from HL on. With his anchor on the
; screen (0-255 across and down: nearly always) a piece's place is two sums of bytes: right of him or below him they may not carry, left
; of him or above him they must. The others, and those that the screen's edge cuts, go the long way (h5p1, h5p2)
h5p9:   push bc                 ; (the green ones, and a table nearly full: that loop; its first bytes, which the jump here took)
        ld e,(hl)
        inc hl
        jp X31_pr_1+3
h5_pr:  ld a,(G_ON)
        or a
        jr nz,h5p9
        ld a,(nsat)
        add a,b
        cp 126
        jr nc,h5p9
        ld de,(ax16)
        ld a,e
        ld (h5f1+1),a
        ld a,(ay16)
        ld (h5f2+1),a
        ld a,(ay16+1)
        or d
        ld de,h5p1
        jr nz,h5f9
        ld de,h5f0
h5f9:   ld (h5pj+1),de
        jr nz,h5f8
h5f0:   push bc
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
        jr nz,h5f3
h5f1:   ld a,0                  ; x
        add a,c
        ld l,a
        rra
        xor c
        jp m,h5p2
h5f2:   ld a,0                  ; y
        add a,b
        ld h,a
        rra
        xor b
        jp m,h5p2
        ld a,h
        cp 212
        jp nc,h5p2              ; (below the screen: h5p6 leaves it out)
        ld b,h
        ld c,l
        jp h5p7
h5f3:   jp h5p0
h5f8:   jp h5p1
        if $ > M5_R4E
        error "msx/v9k/v9mach5.asm: the floors' code passes its room in page 0"
        endif
        if (h5_xb != M5_XB) | (h5_bhd != M5_BHD) | (h5_mid != M5_MID) | (h5_cq != M5_CQ) | (h5_qw != M5_QW)
        error "msx/v9k/v9ram5.inc: M5_XB, M5_BHD, M5_MID, M5_CQ or M5_QW is not msx/v9k/v9mach5.asm's"
        endif
        if M5_T4 & 255
        error "msx/v9k/v9mach5.asm: the copies' queue does not start a page"
        endif
        if (N3_CLAMP-1)/256 != (N3_CLAMP+3)/256
        error "msx/v9k/v9mach5.asm: the clamps' numbers cross a page"
        endif
m5a_e:  org m5a_o+(m5a_e-m5a_s)

        dw M5_R4B, m5c_e-m5c_s
m5c_o:  org M5_R4B
m5c_s:
; --- the solids near the window (M5_SO; msx/v9k/v9pic4.asm r4_sol): A = how many there are, HL = the routine (in the bank at A000h) that draws
; one: IX -> it, C = its index. The others cost no call
h5_so:  ld (h5r4+1),hl
        ld b,a
        ld hl,(camxw)
        ld de,-64
        add hl,de
        ld (h5r1+1),hl
        ld hl,(camyw)
        ld de,-48
        add hl,de
        ld (h5r3+1),hl
        ld c,0
        ld ix,PAL_RAM+SDR_OBJ
h5r0:   ld l,(ix+SO_X)          ; x - camxw from -64 to 319
        ld h,(ix+SO_X+1)
h5r1:   ld de,0
        or a
        sbc hl,de
        ld a,h
        or a
        jr z,h5r2
        dec a
        jr nz,h5r5
        bit 7,l
        jr nz,h5r5
h5r2:   ld l,(ix+SO_Y)          ; y - camyw from -48 to 463 (the routine's own test is closer)
        ld h,(ix+SO_Y+1)
h5r3:   ld de,0
        or a
        sbc hl,de
        ld a,h
        cp 2
        jr nc,h5r5
        push bc
h5r4:   call 0
        pop bc
h5r5:   ld de,SO_LEN
        add ix,de
        inc c
        djnz h5r0
        ret

; --- a record's pieces, the long way (h5_pr above; msx/v9k/v9mach4.asm h6_pr)
h5p1:   push bc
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
        jr z,h5p2
h5p0:   ld a,(v9_npic)          ; (every other picture)
        rrca
        jr nc,h5po
h5p2:   ld hl,(ax16)            ; C = x's low byte, -15 to 255 (below 0: D's bit 7)
        bit 7,c
        jr z,h5p3
        dec h
h5p3:   ld a,l
        add a,c
        ld c,a
        ld a,h
        adc a,0
        jr z,h5p4
        inc a
        jr nz,h5po
        ld a,c
        cp 0F1h
        jr c,h5po
        set 7,d
h5p4:   ld hl,(ay16)            ; B = y's, -15 to 211
        bit 7,b
        jr z,h5p5
        dec h
h5p5:   ld a,l
        add a,b
        ld b,a
        ld a,h
        adc a,0
        jr z,h5p6
        inc a
        jr nz,h5po
        ld a,b
        cp 0F1h
        jr c,h5po
        jr h5p7
h5p6:   ld a,b
        cp 212
        jr nc,h5po
h5p7:   ld a,d                  ; E = the cell's slot, marked as this picture's
        and 0Fh
        or KEYMAP/256
        ld h,a
        ld l,e
        ld a,(hl)
        or a
        jr z,h5pm
        dec a
        ld e,a
        ld l,a
        ld h,SLOTPIC/256
        ld a,(v9_npic)
        ld (hl),a
h5p8:   ld hl,nsat              ; the table's next entry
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
        jr z,h5pa
        xor 0C0h
h5pa:   bit 7,d
        jr z,h5pb
        or 3
h5pb:   ld (hl),a
        ld a,b                  ; its 16 lines' counts
        cp 212
        jr nc,h5pn
        call X31_pr1
h5po:   ld a,(m5_qn)            ; a copy waits: out, if the V9990 is idle
        cp 2
        call nc,h5_qs
        pop hl
        pop bc
        dec b
h5pj:   jp nz,h5p1              ; (or h5f0)
        ret
h5pn:   add a,16                ; (above the window: from line 0)
        ld b,a
        xor a
        call X31_pr2
        jr h5po
h5pm:   push bc                 ; a cell in no slot: copied from the store
        push de
        call X31_slot_of
        pop de
        pop bc
        jr c,h5po
        ld e,a
        jr h5p8
h5_shs: ld a,(pk_f)             ; (nf8; H4_SH) a shot spent in this tick (m5_sh), or one of weapons 2 and 3
        cp 0C0h
        jp nc,h5s2
        jp h5_sh
        if $ > M5_R4BE
        error "msx/v9k/v9mach5.asm: h5_pr passes its room in page 0"
        endif
        if h5_so != M5_SO
        error "msx/v9k/v9ram5.inc: M5_SO is not msx/v9k/v9mach5.asm's"
        endif
m5c_e:  org m5c_o+(m5c_e-m5c_s)
        dw X31_pr_1, 3
        jp h5_pr

; --- the hooks
        dw H4_TXT, 3
        jp h5_txt
        dw H4_L4, 3
        jp h5_l4
        dw H4_SH, 3
        jp h5_shs
        dw H4_EB, 3
        jp h5_eb
        dw H4_ROB, 3
        jp h5_rob
        dw X31_osh1+1, 7        ; map 1's drawer of his shots (its "ld a,(ix+0)", "cp 0FFh", "jr z,osh2")
        call h5_osh
        db 038h, X31_osh2-(X31_osh1+6)          ; (jr c,osh2)
        nop
        nop
        include "v9crate5.asm"  ; (nf9) the roof's crate in layer A
        dw 0
