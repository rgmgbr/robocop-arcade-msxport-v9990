; msx/v9k/v9boss7.asm (FAR46; om2's frame, step om5b's code, 2026-12-23): the boss of map 5 (round 7, the OMNI headquarters), ED-209 with his gun
; built in, $2D, on the V9990. His rules are msx/boss5.asm's (FAR26: B5O's bytes); this draws them, once a picture, from their state:
; - his body: layer A alone (the scenery of his place is composed into layer B: docs/V9990_ROUND7_PLAN.md 3.1). A picture of his, 14 x 15 names of
;   8 x 8 dots (build/v9k/game7/boss7n.zx0: segment 11 past the scenery's patterns), stands in the ring of 64 x 64 names at column 36, in rows
;   10-24 or, the second copy, in rows 42-56. A new picture goes into the copy that is not on the screen, and the layer's scroll, which goes to
;   the V9990 in the blank with the sprites, shows it at his place: names, scroll and sprites change together. The window sees 256 dots of the ring's
;   512 and rows 0-27 or 32-59 of its 64, so nothing of him comes in at the other side. While he is not there (before he is made, once he is gone,
;   after the round) the scroll stays msx/v9k/v9r4.asm m4_cam's, 0, 0: rows 0-26, columns 0-31, blank;
; - his flash: entries 7 to 14 of his band's run in RAM (T7_boss.inc: n7_bgreen's bytes for n7_bplain's), changed in the blank that shows the picture;
; - his shots: the lob (type 7) and the cannon's fireball (type 8), with the flashes at their mouths;
; - who stands behind him: the entries of the sprites' table that bit 5 puts behind layer A, the list's last ones.
; What runs every picture lies in map 5's page 0 (M7_R5, msx/v9k/v9ram7.inc), laid at the set's load; its bytes are M7_W5's (0 at a round's start, kept
; at a new life). The bank lies among the free banks (Makefile, --fill FAR46=!...: tools/mkrom.py); AC00h-B7FFh of it is a sound's ($29).

        include "main_labels.inc"
        include "v9k.inc"
        include "v9ram.inc"     ; the renderer's RAM and the V9990's ports
        include "v9rjt.inc"     ; page 0's jump table
        include "v9ram4.inc"    ; page 0, the segments, the hooks
        include "v9ram7.inc"
        include "v9p7.inc"      ; map 5's data in the ROM, its values, its objects' numbers
        include "T7_pens.inc"   ; the windows' black pen

; --- the rules' bytes (msx/boss5.asm; tests/test_om5b.py compares them)
B5O:       equ tc_slot+448
b5_x:      equ B5O              ; word: his feet's x in the world (his y stays B5_Y)
b5_f:      equ B5O+4            ; his picture, 1-8; 0 in the tick that makes him
b5_face:   equ B5O+5            ; 1: he faces left
b5_fl:     equ B5O+19           ; his hit's flash: ticks left
b5_die:    equ B5O+59           ; 0 alive, else his death script; FFh: gone
B5_Y:      equ 479
; --- his place in layer A's ring
B7_COL:    equ 36
B7_ROW:    equ 10               ; (the second copy 32 rows further)
B7_NAM:    equ 0C000h+128*B7_ROW+2*B7_COL       ; its first name in 7xxxxh
B7_PIC:    equ 2*N7_BW*N7_BH    ; a picture's bytes
B7_X0:     equ 1536+8*B7_COL    ; the scroll's x = B7_X0 - (his x + n7_bdx)
B7_CY:     equ 292              ; the window's first line in the world at his place (camyw)
        if (N7_BW != 14) | (N7_BH != 15) | (V7_XB != 1536) | (B7_COL < 33) | (B7_COL+N7_BW > 64)
        error "msx/v9k/v9boss7.asm: his names do not stand on the ring as the code below has them"
        endif
; --- his own bytes in page 0
b7_ck:     equ M7_W5            ; pictures made at his place so far, to 2: the second copy's rows are blank
b7_ot:     equ M7_W5+1          ; the copy that is not on the screen, 0 or 1: the next new picture's
b7_c0:     equ M7_W5+2          ; what each copy holds: 0 nothing yet, else his picture + 1
b7_c1:     equ M7_W5+3
b7_on:     equ M7_W5+4          ; 1: he stands in the picture being made
b7_gn:     equ M7_W5+5          ;   and in his flash
b7_gs:     equ M7_W5+6          ; what his band's run holds: 1 the flash's green
b7_bf:     equ M7_W5+7          ; the picture's first entry behind him

        org FAR_AT
        jp b7_set               ; FAR_AT+0 (FAR45's r4_set, at the set's load: page 0 on V9_SEG, R4_SEG's copy just made through page
                                ;   1; every register free but IX, IY): his code and his hooks into map 5's page 0
b7_set: ld hl,b7_ovl
        call m4_lay
        ld hl,4000h+H4_EB       ; the hooks that he shares were laid before his (msx/v9k/v9mach7.asm m7_set): what they held goes to the end of his
        ld de,4000h+h5_oe
        call b7s1
        ld hl,4000h+H4_L1
        ld de,4000h+h5_o1
        call b7s1
        ld hl,4000h+H4_END
        ld de,4000h+h5_oz
        call b7s1
        ld hl,n7_bplain+15      ; entries 7 to 14 of the band's run, his own colours and the flash's
        ld de,4000h+h5_pl
        ld bc,24
        call m4_cp9
        ld hl,n7_bgreen+15
        ld de,4000h+h5_gr
        ld bc,24
        call m4_cp9
        ld hl,b7_hks
        jp m4_lay
b7s1:   ld bc,3
        jp m4_cp9
        include "v9lay4.inc"

; --- H4_CAM at his place (page 0's h5_cam): his names, the scroll, whether he stands there and in his flash
b7_cam: ld hl,b7_ck             ; the walk's names still lie in rows 32-63: on the screen while the place's first picture is made, away with the second
        ld a,(hl)
        cp 2
        jr nc,b7c1
        inc (hl)
        or a
        call nz,b7_clr
b7c1:   xor a
        ld (b7_on),a
        ld (b7_gn),a
        ld a,(ED_PH)            ; (msx/boss5.asm: 2 from the tick that makes him to the clear)
        cp 2
        ret nz
        ld a,(b5_die)
        inc a
        ret z
        ld a,(b5_f)
        dec a
        cp 8
        ret nc
        ld c,a
        ld a,(b5_face)
        and 1
        rlca
        rlca
        rlca
        or c
        ld c,a                  ; C = his picture, 0-15: 8 x the side + the frame
        ld a,1
        ld (b7_on),a
        ld hl,flow              ; the flash: not while a window comes, stands or opens (the band's black pen is the window's then: msx/v9k/v9mach7.asm h7_vi)
        ld a,(V9_HOLD)
        or (hl)
        jr nz,b7c2
        ld a,(b5_fl)
        or a
        jr z,b7c2
        ld a,1
        ld (b7_gn),a
b7c2:   ld a,(b7_ot)            ; --- the copy on the screen holds this picture?
        xor 1
        ld e,a
        ld d,0
        ld hl,b7_c0
        add hl,de
        ld a,c
        inc a
        cp (hl)
        jr z,b7c4
        ld b,a                  ; no: the other one's turn
        ld a,e
        ld (b7_ot),a
        xor 1
        ld e,a
        ld hl,b7_c0
        add hl,de
        ld a,b
        cp (hl)
        jr z,b7c4               ; (it holds it already)
        ld (hl),a
        push bc
        push de
        ld a,e
        ld hl,R4_WIN+V7_BON_O
        ld de,B7_PIC
        inc c
        jr b7c6
b7c5:   add hl,de
b7c6:   dec c
        jr nz,b7c5
        ld de,B7_NAM
        or a
        jr z,b7c7
        ld de,B7_NAM+128*32
b7c7:   call h5_nam
        pop de
        pop bc
b7c4:   ld b,0                  ; --- the scroll: C = his picture, E = the copy
        ld hl,n7_bdy
        add hl,bc
        ld a,B7_ROW*8-(B5_Y-B7_CY)      ; y: the box's first row - (his y + n7_bdy - the window's first line)
        sub (hl)
        ld (M2_NYREG),a
        ld a,e
        ld (M2_NYREG+1),a
        ld hl,n7_bdx
        add hl,bc
        ld a,(hl)
        neg
        ld l,a
        ld h,0
        ld de,B7_X0
        add hl,de
        ld de,(b5_x)
        or a
        sbc hl,de
        ld a,l                  ; x: its low 3 bits, the next 6
        and 7
        ld (nxreg),a
        srl h
        rr l
        srl h
        rr l
        srl h
        rr l
        ld a,l
        and 3Fh
        ld (nxreg+1),a
        ret

b7_clr: call r0_cewait          ; layer A's name rows 32-63 blank (msx/v9k/v9boss4.asm m7_clb's command)
        ld hl,b7_ccb
        ld a,32
        call b7cl1              ; its 21 bytes in three parts: a band's interrupt is never held up long
        ld a,39
        call b7cl1
        ld a,46
        call b7cl1
        jp r0_cewait
b7cl1:  ld bc,7*256+V9_REG
        di
        out (V9_SEL),a
        otir
        ei
        ret
b7_ccb: dw 0,0, 512,1920+32, 256,32     ; LMMV over layer B's half (line 1920 on: layer A's name rows)
        db 0, 0Ch
        dw 0FF00h, 0, 0
        db 20h

; --- his lob (H4_EB, IX = a shot of type 7, kept): one of two pictures by the tick; at its first place, 2 lower, the flash of his mouth for its first 8
; ticks, four pictures of two. Its age n, 1 in its first picture, is its vy's: -59 x 24 + 64 n (msx/v9k/v9gate5.asm j7_sp, msx/bullets.asm)
b7_lob: ld a,(ix+12)
        or a
        jr nz,b7l5
        ld l,(ix+10)
        ld h,(ix+11)
        ld de,59*24
        add hl,de
        add hl,hl
        add hl,hl
        ld a,h
        ld b,a                  ; B = n
        dec a
        cp 8
        jr nc,b7l2
        srl a
        bit 2,(ix+1)            ; (direction 13, to the right: 8 + 5; 11, to the left: 8 + 3)
        jr nz,b7l1
        add a,4
b7l1:   push af
        call b7_org
        inc de
        inc de
        pop af
        push hl
        ld hl,N7_LOBF
        call b7_num
        pop hl
        call M4_OBJ
b7l2:   ld a,(cr_tk)
        and 1
        bit 2,(ix+1)
        jr nz,b7l3
        add a,2
b7l3:   ld hl,N7_LOB
b7l4:   call b7_num
        ld l,(ix+3)
        ld h,(ix+4)
        ld e,(ix+6)
        ld d,(ix+7)
        jp M4_OBJ
b7l5:   xor a                   ; its spark
        ld hl,N7_SPARK
        jr b7l4
b7_num: add a,l                 ; BC = HL + A
        ld c,a
        ld a,h
        adc a,0
        ld b,a
        ret
b7_org: push bc                 ; HL, DE = a lob's place (x, y) before its first move of B = n: y less each move's vy (64 less a move back), x less n vx
        ld c,(ix+5)
        ld l,(ix+6)
        ld h,(ix+7)
        ld e,(ix+10)
        ld d,(ix+11)
b7o1:   call b7_sub
        ld a,e
        sub 64
        ld e,a
        jr nc,b7o2
        dec d
b7o2:   djnz b7o1
        pop bc
        push hl
        ld c,(ix+2)
        ld l,(ix+3)
        ld h,(ix+4)
        ld e,(ix+8)
        ld d,(ix+9)
b7o3:   call b7_sub
        djnz b7o3
        pop de
        ret
b7_sub: ld a,c                  ; HL:C less DE (signed; A spent)
        sub e
        ld c,a
        ld a,l
        sbc a,d
        ld l,a
        ld a,h
        sbc a,0
        bit 7,d
        jr z,b7u1
        inc a
b7u1:   ld h,a
        ret
        include "T7_boss.inc"   ; n7_bdx, n7_bdy, n7_bplain, n7_bgreen (tools/v9k/om2/mkv9p7.py)

; ======================================================================================================================
; his piece over map 5's page 0 (msx/v9k/v9lay4.inc), then the hooks
b7_ovl:
        dw M7_R5, b7a_e-b7a_s
b7a_o:  org M7_R5
b7a_s:
h5_cam: ld a,(M4_AR)            ; (H4_CAM) the walk has nothing of his
        or a
        ret z
        ld hl,b7_cam
h5_far: ld a,FAR46_BANK
        jp fx_far

h5_vbl: ld a,(b7_gn)            ; (H4_VBL: the blank that shows the picture, before his band's line) his band's colours. No bank is mapped here
        ld hl,b7_gs
        or a
        jr nz,h5v1              ; (the flash's: with each picture, whose VI has put the windows' pen among them back: h7_vi)
        cp (hl)
        ret z
        ld (hl),a
        ld hl,h5_pl
        ld de,SWRAM+M7_LTPEN-12
        ld bc,12
        ldir
        inc hl                  ; (that pen is h7_vi's)
        inc hl
        inc hl
        ld de,SWRAM+M7_LTPEN+3
        ld c,9
        ldir
        ret
h5v1:   ld (hl),a
        ld hl,h5_gr
        ld de,SWRAM+M7_LTPEN-12
        ld bc,24
        ldir
        ret
h5_pl:  ds 24,0                 ; (b7_set)
h5_gr:  ds 24,0

h5_eb:  ld a,(ix+0)             ; (H4_EB, IX = a shot of an enemy, kept: 3 or more) his lob; his cannon's ball is the sniper's, picture and flash
        cp 7
        jr z,h5e1
        cp 8
        jr nz,h5_oe
        ld (ix+0),3
        call h5_oe
        ld (ix+0),8
        ret
h5e1:   ld hl,b7_lob
        jr h5_far
h5_oe:  ds 3,0                  ; (b7_set: what the hook held)

h5_nam: ld b,N7_BH              ; HL = a picture's names in segment R4_BSEG, through page 1, DE = their place in 7xxxxh: 28 bytes a row, 8 a turn (the
h5n1:   push bc                 ; interrupts never off for long)
        push de
        ld a,7
        call r0_wadr
        ld b,3
h5n2:   push bc
        ld b,8
        call h5_out
        pop bc
        djnz h5n2
        ld b,2*N7_BW-24
        call h5_out
        pop de
        ld a,e                  ; a row down
        add a,128
        ld e,a
        jr nc,h5n3
        inc d
h5n3:   pop bc
        djnz h5n1
        ret
h5_out: ld c,V9_VRAM
        ld a,R4_BSEG
        ld e,1
        di
        call M4O1
        ei
        ret

h5_l1:  call h5_o1              ; (H4_L1) past the enemies, the turrets and the robots: the solids, behind him
        ld a,(nsat)
        ld (b7_bf),a
        ret
h5_o1:  ds 3,0

h5_end: ld a,(b7_on)            ; (H4_END, before the flights' covering cells move the entries) he stands there: the entries from b7_bf on behind layer A
        or a
        jr z,h5_oz
        ld hl,b7_bf
        ld a,(nsat)
        sub (hl)
        jr z,h5_oz
        ld b,a
        ld l,(hl)
        ld h,0
        add hl,hl
        add hl,hl
        ld de,SATBUF+3
        add hl,de
        ld de,4
h5z1:   set 5,(hl)
        add hl,de
        djnz h5z1
h5_oz:  ds 3,0
        if $ > M7_R5E
        error "msx/v9k/v9boss7.asm: the piece passes its room in page 0"
        endif
b7a_e:  org b7a_o+(b7a_e-b7a_s)
        dw 0

b7_hks: dw H4_CAM, 3
        jp h5_cam
        dw H4_VBL, 3
        jp h5_vbl
        dw H4_EB, 3
        jp h5_eb
        dw H4_L1, 3
        jp h5_l1
        dw H4_END, 3
        jp h5_end
        dw 0
b7_x:                           ; FAR46's end so far
        if ($ > 0AC00h) & ($ <= 0B800h)
        error "msx/v9k/v9boss7.asm: code in the sound's room, AC00h-B7FFh of FAR46"
        endif
