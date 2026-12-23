; msx/v9k/v9hud8.asm (FAR53, in msx/v9k/v9mach8.asm; oc7, 2026-12-23): on round 8's upper floors the HUD's bottom group, POWER and its bar, is names of
; layer A, not sprites. The arcade's HUD is a layer of its own and costs its sprites nothing; the port's group is five sprites on each of the lines 196 to
; 211, the very lines on which the feet of everybody on RoboCop's floor stand, and the V9990 shows 16 on a line: five less for the crowd.
;
; On 4F, 5F and 6F layer A has nothing to show in the walk (the beams and the spikes $18, $17 stand on 1F to 3F, the two big robots on 7F). So there it
; shows POWER: the same cells that the sprites would show, by twenty names, in their own bank, the layer's scroll standing still. The HUD's own code is as it
; was (msx/v9k/v9hud4.asm, v9hud4q.asm: its table, its pairs of cells): what this file reads is the table's part that it has made, with every picture.
;
; The rule is one number of the camera's height, the same up and down: M8_PW0 to M8_PW1. At 648 the group's lines lie exactly on the slab between 4F's feet
; (y 879) and 3F's ceiling, where nobody's piece reaches; from 649 on 3F's beams (y 896 on) are on the window and need the layer. At 280 6F's turrets (y 543)
; have left the group's lines: it is sprites again before 7F, long before the robots' layer (M4_AR 1), which goes before this one in every case.
; The crowd's gate counts by the same floors (msx/v9k/v9gate8.inc g8_cnt)
        if V9R9
M8_PW0:    equ N9_PW0           ; (ot2b: map 7's: the long lift's stops, between F7's beams and F5's spike)
M8_PW1:    equ N9_PW1
        else
M8_PW0:    equ 281
M8_PW1:    equ 648
        endif
M8_PWX:    equ 64               ; POWER's part of the group on the screen: five blocks of 16 x 16,
M8_PWY:    equ 196
M8_PWN:    equ 5
M8_PWB:    equ 2                ; in this bank
M8_PENP:   equ 4                ; its black entry, on every line (tests/test_oc7.py): the pen of a window that moves meanwhile
M8_PWR:    equ 42               ; the two rows of names, 42 and 43, nobody else's. With the layer's y scroll at M8_PWS the rows 17 to 44 are on the
M8_PWS:    equ 8*M8_PWR-M8_PWY  ;   window: at these heights of the camera all of them empty but for those two (the spikes' 18 to 27 are wiped at 899)
M8_LPOW:   equ 2                ; the lines of the blank that they take (msx/v9k/v9ram8.inc)
        if (V9_HUD_SLOT0+4*V9_NBTOP != 224) | (P4_R13+1 != M8_PWB) | (M8_PWS != 140) | (M8_LPOW != 2)
        error "msx/v9k/v9hud8.asm: the bottom group's cells, layer A's bank or its rows"
        endif

; --- with every picture, behind the camera (msx/v9k/v9pic8.asm m8_pic, its queue still empty): does layer A have POWER in it? Then its names' entry is the
; queue's first, empty until the list is whole (m8_pwt); in the picture that takes them away it goes out empty. The rows are on the walk's window just past
; both ends, so they are written and wiped in the very blank that changes the scroll and the bank
        if V9R9 = 0             ; (ot2b: msx/v9k/v9pic9.asm n9_pwr)
m8_pwc: ld bc,M8_PENF*11h       ; B = 1: it has; C = the black pen of a window that moves now, twice (msx/v9k/v9shut4.asm s8_pen)
        ld a,(M4_AR)
        or a
        jr nz,m8p1              ; (the big robots')
        ld c,M8_PENW*11h
        ld hl,(cam_y)
        ld de,-M8_PW0
        add hl,de
        jr nc,m8p1
        ld de,M8_PW0-M8_PW1-1
        add hl,de
        jr c,m8p1
        ld bc,100h+M8_PENP*11h
m8p1:   ld a,c
        ld (m8_pen),a
        ld hl,m8_pw
        ld a,(hl)               ; the last picture's (2: there was none, a set-up)
        ld (hl),b
        cp b
        jr nz,m8p2
        or a
        ret z                   ; neither
        jr m8p3
m8p2:   ld a,(M4_AR)            ; the layer changes hands: its bank with this picture's blank (M8_VI, which writes bank 3's colours too), unless it goes to
        or a                    ; the big robots (m8_vw)
        jr nz,m8p3
        ld a,b
        add a,P4_R13
        ld (m8_vp),a
        push bc
        ld hl,n8_b3walk
        ld de,M8_B3
        ld bc,45
        ldir
        pop bc
m8p3:   push bc
        ld hl,m8_pwq
        ld de,M8_NQ
        ld bc,5
        ldir
        ld hl,M8_NQ+4
        ld bc,8*M8_PWN-1
        ldir
        ld (m8_qp),de
        ld hl,m8_left
        dec (hl)
        dec (hl)
        pop bc
        dec b
        ret nz
        ld hl,M8_PWS            ; the layer's own scroll
        ld (M2_NYREG),hl
        ld hl,0
        ld (nxreg),hl
        ret
m8_pwq: db 128+2, 4*M8_PWN      ; two rows, words
        dw 0C000h+128*M8_PWR+2*(M8_PWX/8)
        db 0
        endif

; --- the list is whole, layer A has POWER (m8_beh): the HUD's entries of POWER's part give their cells to the names and go off the window where they
; stand (their cells stay named there: a window's masked cells keep off them, msx/v9k/v9shut4.asm s4_umap), and their lines are the crowd's (LINECNT: who
; gives way, msx/v9k/v9mach7.asm m7_end). Whoever else is in the table stands behind the layer, as he stood behind the sprites. (No loop is longer than it
; has to be: with the crowd of 5F a tick and its picture just fit into two frames, and 0.7 ms more cost one picture in twenty)
m8_pwt: ld a,(M7_E0)            ; the HUD's entries, from the last one on: POWER's stand near the end, behind them only what the top group has added
        add a,a
        add a,a
        ld d,a
        ld h,SATBUF/256
        ld c,0                  ; C = how many are POWER's
m8q1:   ld a,d                  ; D = the entry
        sub 4
        jr c,m8q4
        ld d,a
        ld l,a
        ld a,(hl)
        cp M8_PWY-1
        jr nz,m8q1
        inc l
        inc l
        ld a,(hl)
        sub M8_PWX
        rrca
        rrca
        cp 4*M8_PWN
        jr nc,m8q1
        ld e,a                  ; E = (x - 64) / 4: four bytes of names a block and row
        inc l
        ld a,(hl)
        and 0C0h
        cp 64*M8_PWB
        jr nz,m8q1
        set 4,(hl)
        ld l,d
        ld (hl),0E0h
        inc l
        ld b,(hl)               ; a cell s from 224 on: the patterns n, n + 1, n + 32, n + 33 with n = 6144 + 64 (s / 16) + 2 (s mod 16)
        ld a,e
        add a,(M8_NQ+4)&255
        ld l,a
        ld h,(M8_NQ+4)/256
        ld a,b
        and 15
        add a,a
        bit 4,b
        jr z,m8q2
        or 40h
m8q2:   or 80h
        ld b,01Bh
        ld (hl),a
        inc l
        ld (hl),b
        inc l
        inc a
        ld (hl),a
        inc l
        ld (hl),b
        add a,31
        ld e,a
        ld a,l
        add a,4*M8_PWN-3
        ld l,a
        ld (hl),e
        inc l
        ld (hl),b
        inc l
        inc e
        ld (hl),e
        inc l
        ld (hl),b
        ld h,SATBUF/256
        inc c
        ld a,c
        cp M8_PWN
        jr nz,m8q1
m8q4:   ld hl,LINECNT+M8_PWY
        ld b,4
m8q5:   ld a,(hl)
        sub c
        ld (hl),a
        inc l
        ld a,(hl)
        sub c
        ld (hl),a
        inc l
        ld a,(hl)
        sub c
        ld (hl),a
        inc l
        ld a,(hl)
        sub c
        ld (hl),a
        inc l
        djnz m8q5
        ld hl,(M7_E0)           ; (L; behind the HUD's entries)
        ld a,(nsat)
        sub l
        ret z
        ld c,a
        ld a,l
        add a,a
        add a,a
        add a,3
        ld l,a
        ld h,SATBUF/256
        ld de,4
        ld a,c
        srl a
        srl a
        jr z,m8q7
        ld b,a
m8q6:   set 5,(hl)
        add hl,de
        set 5,(hl)
        add hl,de
        set 5,(hl)
        add hl,de
        set 5,(hl)
        add hl,de
        djnz m8q6
m8q7:   ld a,c
        and 3
        ret z
        ld b,a
m8q8:   set 5,(hl)
        add hl,de
        djnz m8q8
        ret
        if (SATBUF&255 != 0) | ((M8_NQ+4)/256 != (M8_NQ+3+8*M8_PWN)/256) | (LINECNT&255 != 0)
        error "msx/v9k/v9hud8.asm: the table, the line counts or the queue's first entry over a page's end"
        endif

; --- the tick that makes the two big robots (msx/v9k/v9boss8.asm x_b6_vt; page 0 is the rules' page). From it on the group is seven sprites again on 4F
; to 6F, POWER and ENEMY, and more people can be alive there than those lines hold. So whoever RoboCop has left on those floors waits for him out of the
; window once more, as who was never let in does, and comes in by the gate, which counts the seven (msx/v9k/v9gate8.inc g8_cnt). Nobody sees them go: the
; camera is at y 256, and the highest of their heads (6F's, y 575) lies 72 lines under the window
        if V9R9 = 0             ; (ot2: map 6's floors alone)
m8_bck: ld a,(W7_OFF)           ; (the checks against MAME: no gate)
        or a
        ret nz
        push iy
        ld iy,sl_blk+SL_LEN     ; the crowd's slots, the slot 1 first (msx/v9k/v9gate5.asm s5_one)
        ld b,1
        call m8y1
        ld iy,XS7_A
        ld b,XS_N2
        call m8y1
        ld iy,XS_BB
        ld b,XS_N2B
        call m8y1
        ld iy,XS7_B
        ld b,XS_N7
        call m8y1
        pop iy
        ret
m8y1:   ld a,(iy+0)
        or a
        call nz,m8y2
        ld de,SL_LEN
        add iy,de
        djnz m8y1
        ret
m8y2:   ld a,(iy+en_dead-en_on) ; (who is dying is no more)
        or a
        ret nz
        ld l,(iy+en_y-en_on)
        ld h,(iy+en_y-en_on+1)
        ld de,-560
        add hl,de
        ret nc
        add hl,hl               ; H = 0 on 6F (y 623), 1 on 5F (751), 2 on 4F (879)
        ld a,h
        cp 3
        ret nc
        ld e,a
        ld a,(iy+en_type-en_on)
        cp 01Ch
        jr z,m8y3
        cp 001h
        ret nz
        ld a,e
        cp 2
        ret nz
        inc e
m8y3:   ld d,0
        ld hl,m8_bct
        add hl,de
        ld c,(hl)               ; C = a record of his kind and floor
        ld hl,W7_N
        ld a,(hl)
        cp W5_M
        ret nc                  ; (the list is full: he stays)
        inc (hl)
        ld e,a
        ld hl,W5_L
        add hl,de
        ld (hl),c
        ld e,W5_M               ; refused once: he comes in at the window's edge
        add hl,de
        ld (hl),1
        ld (iy+0),d
        ret
m8_bct: db 73+80h, 57, 44+80h   ; build/rom/spawn6.inc's, from 0: a dome robot of 6F, 5F, 4F, a thug of 4F; 80h from the right, across from the lift that
        db 58+80h               ;   brings RoboCop down there
        endif
