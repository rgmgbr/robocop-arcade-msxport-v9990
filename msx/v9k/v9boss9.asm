; msx/v9k/v9boss9.asm (FAR55, in msx/v9k/v9mach9.asm; ot2, ot5, 2026-12-23): map 7's end on the V9990: the boss point, ED-209 with the missile pod ($25), its
; missiles, the kidnapper $27, the president $28 and the talk. THE RULES stand in a bank of their own, FAR58 (msx/v9k/v9ed9.asm), which is asked once a tick,
; behind the camera's step (msx/v9k/v9part9.asm); their state, which the drawing reads, is msx/e5_eq.inc's, msx/kid27.inc's and msx/v9k/v9ed9.inc's.
        include "../e5_eq.inc"
        include "../kid27.inc"
        include "v9ed9.inc"
x_e25_vt:                       ; the tick of the map's end (FAR58's first entry; fx_far maps this bank again, msx/isr.asm)
        ld hl,FAR_AT
        ld a,FAR58_BANK
        jp fx_far
x_e7_wo:                        ; (msx/v9k/v9mach7.asm's boss bank's third entry: map 2's van alone asks for it)
        ld hl,et0
        push hl
        ld a,FAR_BANK
        jp mapa
x_e7_feed:                      ; (the V9938's job)
        ret

; ======================================================================================================================
; THE DRAWING (ot5, 2026-12-24; build/archive/ot3/format.md 5, 7 and 8). ED-209 is names of layer A, in bank 3; his shells, his lob, their flashes and the
; missiles, the kidnapper and the president are sprites; the talk's box and its words are names of layer A over the wall. All of it is made from the
; rules' bytes of the tick that is drawn, once a picture.
;
; ED-209: a picture is 15 x 15 names of 8 x 8 dots (build/v9k/r9/rob9n.bin: 30 of them in segment 14, by small numbers), 0 an empty one; its box begins at
; one of the layer's columns 38 to 65, in row 13, and stands on the names' grid at every x and on both sides. The window shows the columns 32 to 63 and two
; dots of the 64th, which is the ring's column 0. When his picture, his side or his place is another than what the layer shows, each of the fifteen rows is
; written from the first name that the old picture or the new one has there to the last one, and the 64th column in one piece: all of it in one blank, the one
; that shows this very picture (M8_NQ), so that no part of him is ever old. That is 515 bytes and 17 lines at the most, over every pair of pictures up to four
; columns apart; his first row stands on the window's line 68, so that a blank that is too short for them would show nothing yet.

; --- the fight's bytes in page 0 (msx/v9k/v9ram7.inc: M7_W5; 0 at a round's start, kept by a new life as layer A's names are)
b9_k:   equ M7_W5+8             ; what the layer shows of him: his picture + 1 (0: nothing),
b9_kf:  equ M7_W5+9             ;   his side (1: he faces left),
b9_kc:  equ M7_W5+10            ;   his box's first column
b9_tr:  equ M7_W5+11            ; the talk: how many of the wall's 14 rows of tiles stand in layer A's rows 4 to 31, with the box
; --- the room at 1C60h (build/archive/ot2/iface.md 3: free on this round): a row while it is made, and what the layer has
b9_ln:  equ 1C60h               ; 96: the layer's columns 32 to 79 of one row, empty beside the picture's 15 names
b9_sr:  equ b9_ln+96            ; 30: the picture's row as segment 14 has it
b9_64:  equ b9_sr+30            ; 30: the 64th column's name of each row
b9_sp:  equ b9_64+30            ; 30: by row what the layer shows of him: its first column, the one behind its last (FFh, 0: nothing)
B9_ROW: equ 13                  ; his box's first row in the layer,
B9_ROWS: equ 15                 ;   its rows, its columns
B9_QN:  equ 520                 ; what he may take of the names' queue, its end mark with it
        if (N9_RCOLS != 15) | (N9_R1ROWS != B9_ROWS) | (N9_R1B != 450) | (N9_R1AT != 0) | (N9_RDX != -55) | (N9_RDXL != -63) | (N9_R1DY != 8*B9_ROW+256-479)
        error "msx/v9k/v9boss9.asm: ED-209's box is not ot3's"
        endif
        if (N9_RSPLIT != 0380h) | (N9_AXFIGHT != 258) | (N9_AYFIGHT != 36) | ((b9_ln & 255)+96 > 255) | ((b9_sr/256) != ((b9_sr+29)/256))
        error "msx/v9k/v9boss9.asm: his names' numbers, the fight's scroll or a row's room"
        endif
        if M8_NQE-B9_QN < M8_NQ
        error "msx/v9k/v9boss9.asm: the names' queue is too short for him"
        endif

m8_rob: ld a,(m9_pt)            ; (msx/v9k/v9pic9.asm n9_pic, in the fight's pictures (2) and in those behind it (3); DE = the queue's next free place, in and out)
        cp 3
        jp z,b9_aft
        ld bc,0                 ; --- C = his picture + 1 (0: he is not there), B = his side, L = his box's first column
        ld l,b
        ld a,(e5_on)
        cp 2
        ld a,0
        jr c,b9o4
        ld a,(e5_die)
        inc a
        jr z,b9o4               ; (gone, and the run's picture is not whole yet)
        dec a
        jr z,b9o1
        push de                 ; dying: his body's frame 1, his gun where the last frame had it: that much lower, and the pictures 24 to 29 are for that
        ld a,(e5_lf)
        ld e,a
        ld d,0
        ld hl,n9_rbob
        add hl,de
        pop de
        ld a,(hl)
        or a
        jr z,b9o2
        add a,24-3              ; (3 or 6 lower)
        jr b9o2
b9o1:   ld a,(e5_f)             ; alive: 3 x (his body's frame - 1) + his gun's, 1 to 3
        dec a
        ld l,a
        add a,a
        add a,l
b9o2:   ld hl,e5_gf
        add a,(hl)
        ld c,a
        ld a,(e5_face)
        and 1
        ld b,a
        ld hl,(e5_x)
        push de
        ld de,65536-257+N9_RDX
        jr z,b9o3
        ld de,65536-257+N9_RDXL
b9o3:   add hl,de
        pop de
        srl h
        rr l
        srl h
        rr l
        srl h
        rr l
        ld a,(V9_HOLD)          ; (green in a hit's tick and in the next one: bank 3's colours alone. Never in the picture that a window opens on: it stands there for
        or a                    ;   half a second, and while a window moves he has his own colours: msx/v9k/v9pic9.asm m9_ow)
        ld a,(e5_fl)
        jr z,b9o4
        xor a
b9o4:   ld (m9_hit),a
        ld a,(b9_k)             ; --- as the layer has him?
        cp c
        jr nz,b9o5
        or a
        ret z
        ld a,(b9_kf)
        cp b
        jr nz,b9o5
        ld a,(b9_kc)
        cp l
        ret z
b9o5:   push hl
        ld hl,M8_NQE-B9_QN      ; (the fight's first four pictures send the run's part, out of sight; he comes 49 ticks after the lock)
        or a
        sbc hl,de
        pop hl
        ret c
        ld a,(b9_k)
        ld h,a                  ; (H = what it shows)
        ld a,c
        ld (b9_k),a
        ld a,b
        ld (b9_kf),a
        ld a,l
        ld (b9_kc),a
        ld (b9r_c+1),a          ; --- what the loop needs: his column, his first name's place in the row,
        sub 32
        add a,a
        add a,b9_ln&255
        ld (b9r_d+1),a
        push de
        push bc
        ld a,h
        or a
        jr nz,b9o7
        ld hl,b9_sp             ;   (nothing of him there yet: no row has a name)
        ld b,B9_ROWS
b9o6:   ld (hl),0FFh
        inc hl
        ld (hl),0
        inc hl
        djnz b9o6
b9o7:   ld hl,b9_ln             ;   the row empty,
        ld de,b9_ln+1
        ld bc,95
        ld (hl),b
        ldir
        pop bc
        ld a,c                  ;   his picture in segment 14 (0: he goes),
        or a
        jr z,b9o9
        ld hl,R4_WIN-N9_R1B
        ld de,N9_R1B
b9o8:   add hl,de
        dec c
        jr nz,b9o8
b9oa:   ld (b9r_p+1),hl
        ld a,b                  ;   his side: a row is read to the right, or from its end back, and the patterns are the others, which are mirrored
        or a
        ld hl,b9_sr
        ld de,0
        ld bc,N9_RB0
        ld a,02Ch               ; (INC L, NOP, NOP)
        jr z,b9ob
        ld l,(b9_sr+28)&255
        ld de,02D2Dh
        ld bc,N9_RB0+N9_RBLK
        ld a,02Dh               ; (DEC L, three times)
b9ob:   ld (b9r_s+1),hl
        ld (b9r_b),a
        ld (b9r_b+1),de
        ld a,c
        ld (b9r_k+1),a
        ld a,b
        ld (b9r_h+1),a
        ld hl,0C000h+128*B9_ROW ;   his first row in the layer
        ld (b9r_a+1),hl
        pop de
        jp b9_rw
b9o9:   ld l,a
        ld h,a
        jr b9oa

; --- after the fight: the wall once more in layer A's rows 4 to 31, which no window shows then, and the talk's box over it, from the kidnapper's end on: a row
; of tiles or some with every picture, as the blank has the time. In the arcade the box stands there whole in one picture: here it does by layer A's y alone,
; 256 lines up, in the picture that the talk's first call belongs to. Its words, and what takes them away, come in the list that the rules leave
; (msx/v9k/v9ed9.asm t7_cur, t7_clr)
b9_aft: xor a
        ld (m9_hit),a
        ld (b9_k),a             ; (his names stand where no window shows them again)
        ld a,(k7_end)
        or a
        ret z
b9t1:   ld a,(b9_tr)
        cp 14
        jr nc,b9t3
        ld hl,M8_NQE-134        ; (its entry, and the queue's end)
        or a
        sbc hl,de
        ret c
        ld a,(m8_left)
        sub 5
        ret c
        ld (m8_left),a
        ld a,(b9_tr)
        call b9_tw
        ld hl,b9_tr
        inc (hl)
        jr b9t1
b9t3:   ld a,(k7_end)
        cp 6
        ret c
        ld a,(t7_td)
        or a
        ret z                   ; (the tick in which he stops: the box comes with the next one)
        ld hl,N9_AYFIGHT
        ld (M2_NYREG),hl
        ld hl,t9_n              ; --- the words
        ld b,(hl)
        ld (hl),0
        inc b
        dec b
        ret z
        push de                 ; (where they begin)
b9t4:   inc hl                  ; the name's address (its high byte 0: all words away), its number less N9_TALK
        ld a,(hl)
        inc hl
        ld c,(hl)
        inc hl
        inc c
        dec c
        jr z,b9t6
        ex de,hl
        ld (hl),128+1
        inc hl
        ld (hl),2
        inc hl
        ld (hl),a
        inc hl
        ld (hl),c
        inc hl
        ld a,(de)
        ld (hl),a
        inc hl
        ld (hl),N9_TALK/256
        inc hl
        ex de,hl
b9t5:   djnz b9t4
        pop hl
        ret
b9t6:   ex (sp),hl              ; all away: the rows that have words, and none of those that came before
        ld d,h
        ld e,l
        ex (sp),hl
        push hl
        push bc
        ld hl,b9_wq
        ld bc,4
        ldir
        ex de,hl
        ld b,N9_BOXW*T9_WRN
        call b9_tk
        ex de,hl
        pop bc
        pop hl
        jr b9t5
b9_wq:  db 128+T9_WRN, 2*N9_BOXW
        dw 0C000h+128*(T9_WR0+T9_TROW)+2*N9_BOXCOL
        if (t9_q != t9_n+1) | (T9_TROW != N9_TROW) | (N9_TALK & 255) | (N9_BOXW*T9_WRN > 255) | (4+2*N9_BOXW*T9_WRN+6*(T9_QN-1)+1 > M8_NQE-M8_NQ)
        error "msx/v9k/v9boss9.asm: the talk's words"
        endif
b9_tk:  ld (hl),0               ; B empty names of the box from HL on
        inc hl
        ld (hl),N9_TALK/256
        inc hl
        djnz b9_tk
        ret

b9_tw:  push de                 ; A = one of the wall's 14 rows of tiles, x 768 to 1023: its two rows of 32 names into the queue at DE, 32 rows of names over their own
        ld l,a                  ;   place in the layer; the box stands in the first seven
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld bc,8000h+N9M_RMAP+16*14
        add hl,bc
        ld b,a
        ex de,hl
        ld (hl),128+2
        inc hl
        ld (hl),64
        inc hl
        ld (hl),0
        inc hl
        add a,0C0h+(N9_BOXROW-32)/2
        ld (hl),a
        inc hl
        ex de,hl
        push bc
        ld a,V9H9_BANK
        call map8
        ld bc,8000h+N9M_TILE
        call b9_tn
        ld bc,8000h+N9M_TILE+4
        call b9_tn
        pop bc
        pop hl
        push de
        ld de,5
        add hl,de               ; (the first name's high byte)
        push hl
        ld c,b
        ld b,64
b9w1:   ld a,(hl)               ; (layer A's half has the wall's patterns N9_AROW further on)
        add a,N9_AROW/256
        ld (hl),a
        inc hl
        inc hl
        djnz b9w1
        pop hl
        ld a,c
        cp N9_BOXH/2
        jr nc,b9w2
        ld de,2*N9_BOXCOL-1
        add hl,de
        ld b,N9_BOXW
        call b9_tk
        ld de,64-2*N9_BOXW
        add hl,de
        ld b,N9_BOXW
        call b9_tk
b9w2:   pop de
        ret
b9_tn:  push hl                 ; HL -> 16 tiles, BC = their first two names' table, DE -> 32 names (msx/v9k/v9pic9.asm n9r1)
        ld a,16
b9n1:   push af
        ld a,(hl)
        inc l
        push hl
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,bc
        ld a,(hl)
        ld (de),a
        inc hl
        inc de
        ld a,(hl)
        ld (de),a
        inc hl
        inc de
        ld a,(hl)
        ld (de),a
        inc hl
        inc de
        ld a,(hl)
        ld (de),a
        inc de
        pop hl
        pop af
        dec a
        jr nz,b9n1
        pop hl
        ret
        if (N9_BOXROW != 36) | (N9_BOXH & 1) | (N9_AROW & 255) | (N9M_RMAP & 15) | (V9R9-1)
        error "msx/v9k/v9boss9.asm: the talk's box is not on the wall's tiles"
        endif

; --- the sprites (msx/v9k/v9mach7.asm m7_l3, behind RoboCop, his shots and the grenades, in front of the crowd): the missiles, the president, the kidnapper
b9_l3:  ld a,(ED_PH)            ; (before the boss point ED-209's bytes hold other things)
        or a
        jr z,b9_men
        ld a,(e5_on)
        cp 2
        jr c,b9_men
        ld ix,M26+M26_LEN*(M26_N-1)
        ld b,M26_N              ; (the later record in front, as the arcade's slots)
b9l1:   push bc
        ld a,(ix+0)
        or a
        call nz,b9_mis
        ld de,65536-M26_LEN
        add ix,de
        pop bc
        djnz b9l1
b9_men: ld a,(k7_on)
        or a
        ret z
        ld a,(k8_f)             ; the president: 6 x (his frame - 1) + his side
        ld hl,k8_fc
        call b9_mn
        ld hl,N9_PRES
        call m7_no
        ld hl,(k8_x)
        ld de,K7_Y
        call M4_OBJ
        ld a,(k7_act)           ; the kidnapper, until he is gone (10)
        cp 10
        ret nc
        ld a,(k7_f)
        ld hl,k7_face
        call b9_mn
        ld hl,N9_KID
        call m7_no
        ld a,(k7_act)           ; green in the tick of his hit and in the next one: his death's first two
        cp 9
        jr nz,b9l2
        ld a,(k7_f)
        cp 5
        jr nz,b9l2
        ld a,(k7_n)
        cp 4
        jr c,b9l2
        xor a
b9l2:   ld hl,(k7_x)
        ld de,K7_Y
        jp z,M4_OBJG
        jp M4_OBJ
b9_mn:  dec a                   ; A = 6 x (A - 1) + (HL)
        ld e,a
        add a,a
        add a,e
        add a,a
        add a,(hl)
        ret
b9_mis: ld a,(ix+M26_AGE)       ; a missile: the flash at its tube in its first eight ticks, four pictures of two (the lob's to the left), where it was
        dec a                   ;   launched, in front of it. On a full line it is what gives way
        cp 8
        jr nc,b9l3
        srl a
        add a,4
        ld hl,N9_LOBF
        call m7_no
        ld l,(ix+M26_LX)
        ld h,(ix+M26_LX+1)
        ld e,(ix+M26_LY)
        ld d,(ix+M26_LY+1)
        ld a,(nsat)
        push af
        call M4_OBJ
        pop bc
        call b9_gv
b9l3:   ld a,(cr_tk)            ; it: by its direction, its fire long and short by turns, tick by tick (the lob's clock, b9b3: in the arcade both go by one)
        rrca
        sbc a,a
        and 16
        add a,(ix+M26_DIR)
        ld hl,N9_MISSILE
        call m7_no
        ld l,(ix+M26_X)
        ld h,(ix+M26_X+1)
        ld e,(ix+M26_Y)
        ld d,(ix+M26_Y+1)
        jp M4_OBJ
b9_gv:  ld a,(nsat)             ; B = the first entry of what has just been drawn: it goes behind everybody on a full line (msx/v9k/v9pic8.asm m8_fir's end)
        cp b
        ret z
        bit 7,b
        ret nz
        ld c,a
        ld hl,m8_fn
        ld a,(hl)
        cp M8_FN
        ret nc
        inc (hl)
        add a,a
        add a,m8_fl&255
        ld l,a
        ld (hl),b
        inc l
        ld (hl),c
        ret

; --- his shots (msx/v9k/v9mach7.asm m7_eb, IX = a shot, kept). The lob (7): one of two pictures by the clock, two ticks each; at its first place, 2 lower, the
; flash of the mouth for its first 8 ticks, four pictures of two. Its age n, 1 in its first picture, is its vy's: -59 x 24 + 64 n (msx/v9k/v9gate5.asm j7_sp,
; msx/bullets.asm). Round 8's rule: msx/v9k/v9boss8.asm b8_lob
b8_eb:  cp 7
        ret nz
        ld a,(ix+12)
        or a
        jr z,b9b1
        ld a,(ix+1)             ; its spark, mirrored when it flew to the left
        cpl
        rrca
        rrca
        and 1
        ld hl,N9_SPARK
        jp m7e6
b9b1:   ld l,(ix+10)
        ld h,(ix+11)
        ld de,59*24
        add hl,de
        add hl,hl
        add hl,hl
        ld a,h
        ld b,a                  ; B = n
        dec a
        cp 8
        jr nc,b9b3
        srl a
        bit 2,(ix+1)            ; (direction 13, to the right: 8 + 5; 11, to the left: 8 + 3)
        jr nz,b9b2
        add a,4
b9b2:   push af
        call b9_org
        inc de
        inc de
        pop af
        push hl
        ld hl,N9_LOBF
        call m7_no
        pop hl
        call M4_OBJ
b9b3:   ld a,(cr_tk)
        inc a
        rrca
        and 1
        bit 2,(ix+1)
        jr nz,b9b4
        add a,2
b9b4:   ld hl,N9_LOB
        jp m7e6
b9_org: push bc                 ; HL, DE = the lob's place (x, y) before its first move of B = n: y less each move's vy (64 less a move back), x less n vx
        ld c,(ix+5)
        ld l,(ix+6)
        ld h,(ix+7)
        ld e,(ix+10)
        ld d,(ix+11)
b9g1:   call b9_sub
        ld a,e
        sub 64
        ld e,a
        jr nc,b9g2
        dec d
b9g2:   djnz b9g1
b9_ox:  pop bc
        push hl
        ld c,(ix+2)
        ld l,(ix+3)
        ld h,(ix+4)
        ld e,(ix+8)
        ld d,(ix+9)
b9g3:   call b9_sub
        djnz b9g3
        pop de
        ret
b9_sub: ld a,c                  ; HL:C less DE (signed; A spent)
        sub e
        ld c,a
        ld a,l
        sbc a,d
        ld l,a
        ld a,h
        sbc a,0
        bit 7,d
        jr z,b9u1
        inc a
b9u1:   ld h,a
        ret
; the flash at his gun, before the shell that he has just shot (msx/v9k/v9ed9.asm e5_ft): in its first tick and in its third, at its first place, which is as
; many moves back (msx/v9k/v9boss8.asm b8_fl)
b8_fl:  push ix
        pop hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,h                  ; A = its record / 16
        ld hl,e5_ft
        ld b,(hl)               ; 3, 2, 1 (+ 128: the shell has struck, the flash stays while its spark does)
        inc b
        dec b
        inc hl
        jr z,b9f0
        cp (hl)
        jr z,b9f1
b9f0:   inc hl
        ld b,(hl)
        inc hl
        cp (hl)
        ret nz
b9f1:   ld a,(e5_on)            ; (nobody shot yet: these bytes hold other things)
        cp 2
        ret c
        ld a,b
        and 7Fh
        ret z
        cp 2
        ret z
        ld b,1                  ; B = its moves, 1 or 3, C = the picture, 0 or 1
        ld c,0
        jr nc,b9f2
        ld b,3
        inc c
b9f2:   ld a,(ix+1)             ; the gun by the direction: 1, 2, 3 facing right; 7, 6, 5 facing left
        dec a
        cp 3
        jr c,b9f3
        neg
        add a,9
        cp 6
        ret nc
b9f3:   add a,a
        add a,c
        push af
        call b9_bk
        pop af
        push hl
        ld hl,N9_EDFL
        call m7_no
        pop hl
        jp M4_OBJ
b9_bk:  push bc                 ; HL, DE = the place (x, y) of the shell IX before its last B moves
        ld c,(ix+5)
        ld l,(ix+6)
        ld h,(ix+7)
        ld e,(ix+10)
        ld d,(ix+11)
b9g4:   call b9_sub
        djnz b9g4
        jp b9_ox

        include "T9_bob.inc"    ; n9_rbob: by his body's frame, how much lower his gun hangs then than in frame 1: 0, 3 or 6

; --- the pieces over page 0 (msx/v9k/v9mach7.asm m7_set, the last ones)
b8_ovl: dw M7_R5, b9a_e-b9a_s
b9a_o:  org M7_R5
b9a_s:
; ED-209's fifteen rows into the names' queue at DE (out: its next free place), by what m8_rob has put into the instructions here: IX = what the layer shows of
; each row, IY = the 64th column's names
b9_rw:  ld ix,b9_sp
        ld iy,b9_64
        ld b,B9_ROWS
b9r0:   push bc
        push de
b9r_p:  ld hl,0                 ; the picture's row in segment 14 (its high byte 0: he goes)
        ld bc,0FFh              ; (C, B = the first column and the one behind the last: none)
        ld a,h
        or a
        jr z,b9r7
        ld de,b9_sr
        ld c,16                 ; (the interrupts are off for 16 bytes at a time)
        ld a,R4_ASEG2
        di
        call M4W1
        ei
        ld c,14
        ld a,R4_ASEG2
        di
        call M4W1
        ei
        ld (b9r_p+1),hl
b9r_s:  ld hl,b9_sr             ; (+ 28 when he faces left)
b9r_d:  ld de,b9_ln             ; (+ 2 x (his column - 32))
        ld b,15
b9r1:   push bc                 ; a name: 0, the empty pattern, stays 0; else what his side adds, and from N9_RSPLIT on N9_RSKIP more (other things stand between)
        ld c,(hl)
        inc l
        ld b,(hl)
b9r_b:  inc l                   ; (DEC L, three times)
        nop
        nop
        ld a,b
        or c
        jr z,b9r3
        ld a,c
b9r_k:  add a,0
        ld c,a
        ld a,b
b9r_h:  adc a,0
        ld b,a
        cp N9_RSPLIT/256
        jr c,b9r3
        jr nz,b9r2
        bit 7,c
        jr z,b9r3
b9r2:   ld a,c
        add a,N9_RSKIP&255
        ld c,a
        ld a,b
        adc a,N9_RSKIP/256
        ld b,a
b9r3:   ex de,hl
        ld (hl),c
        inc l
        ld (hl),b
        inc l
        ex de,hl
        pop bc
        djnz b9r1
        ld hl,(b9r_d+1)         ; the row's first name that is not empty,
b9r_c:  ld bc,15*256+0          ; (C = his box's first column)
b9r4:   ld a,(hl)
        inc l
        or (hl)
        jr nz,b9r5
        inc l
        inc c
        djnz b9r4
        ld c,0FFh
        jr b9r7
b9r5:   ld a,c                  ;   and the one behind its last
        add a,b
        ld b,a
        ld a,(b9r_d+1)
        add a,29
        ld l,a
b9r6:   ld a,(hl)
        dec l
        or (hl)
        jr nz,b9r7
        dec l
        dec b
        jr b9r6
b9r7:   ld a,(ix+0)             ; --- C, B: what the layer shows in this row and what it gets, both in one
        ld (ix+0),c
        cp c
        jr nc,b9r8
        ld c,a
b9r8:   ld a,(ix+1)
        ld (ix+1),b
        cp b
        jr c,b9r9
        ld b,a
b9r9:   inc ix
        inc ix
        ld hl,(b9_ln+64)
        ld (iy+0),l
        ld (iy+1),h
        inc iy
        inc iy
        pop de
        ld a,b
        cp 65
        jr c,b9ra
        ld (b9r_f+1),a          ; (the 64th column has something of him, or had)
        ld a,64
b9ra:   sub c                   ; the entry: the names from the column C on, up to the 63rd
        jr c,b9rb
        jr z,b9rb
        add a,a
        ld b,a
        ex de,hl
        ld (hl),128+1
        inc hl
        ld (hl),b
        inc hl
        ld a,c
        add a,a
        ld c,a
b9r_a:  ld de,0                 ; (the row's address in the layer)
        or e
        ld (hl),a
        inc hl
        ld (hl),d
        inc hl
        ex de,hl
        ld a,c
        add a,(b9_ln&255)-64
        ld l,a
        ld h,b9_ln/256
        ld c,b
        ld b,0
        ldir
b9rb:   ld hl,(b9r_a+1)
        ld bc,128
        add hl,bc
        ld (b9r_a+1),hl
        pop bc
        dec b
        jp nz,b9r0
b9r_f:  ld a,0                  ; the 64th column is the ring's column 0: a piece of its own
        or a
        ret z
        xor a
        ld (b9r_f+1),a
        ld hl,b9_6q
        ld bc,4
        ldir
        ld hl,b9_64
        ld c,2*B9_ROWS
        ldir
        ret
b9_6q:  db 128+B9_ROWS, 2
        dw 0C000h+128*B9_ROW
        if $ > M7_R5E
        error "msx/v9k/v9boss9.asm: its piece leaves page 0's room"
        endif
b9a_e:  org b9a_o+(b9a_e-b9a_s)
        dw 0
