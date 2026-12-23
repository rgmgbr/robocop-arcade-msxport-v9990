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
; - who stands behind him: the entries of the sprites' table that bit 5 puts behind layer A, the list's last ones. The arcade draws its objects by
;   their slot in its table, the first one furthest behind, and a new object takes the first free slot of the 30: whoever holds a slot before his
;   as he is made stands behind him, to the end of the fight. The port keeps its objects elsewhere, so the 8 lowest slots are followed from the
;   round's first picture to his making, by the port's own bytes: who comes, who goes, in the arcade's order within a tick (b7_slt).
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
b7_on:     equ m7_b5            ; 1: he stands in the picture being made (M7_W5+4); 2: with B7_EDG's few columns or none of his box on the window
B7_EDG:    equ 248
b7_gn:     equ M7_W5+5          ;   and in his flash
b7_gs:     equ M7_W5+6          ; what his band's run holds: 1 the flash's green
b7_bf:     equ M7_W5+7          ; the picture's first entry behind him
; --- the arcade's slots, until he is made (h5_slt, b7_slt)
b7_st:     equ M7_W5+8          ; 0: no man yet, the round's first tick comes; 2 after it; 3: he is made
b7_th:     equ M7_W5+9          ; word: the camera's x that brings the next of b7_evs,
b7_ei:     equ M7_W5+11         ;   its place there
b7_sa:     equ M7_W5+12         ; the scenery's objects that are there, by b7_evs
b7_hd:     equ M7_W5+13         ; not 0: a slot stays taken after its object's end
b7_lw:     equ M7_W5+14         ; the 8 lowest slots: 0 free, an object's number + 1, or F0h + the ticks that it stays taken
B7_LWN:    equ 8
b7_kn:     equ M7_W5+22         ; who was there at the last picture: a bit an object (b7_new's order)
B7_NEWN:   equ 10
; --- who stands behind him, by the slots as he is made
b7_bh:     equ M7_W5+32         ; bits 0 and 1 the robots, bit 2 men (b7_ml's), bit 7 everybody
b7_bp:     equ M7_W5+33         ;   in the picture being made: 0 while he is not in it
b7_nb:     equ M7_W5+34         ; the men behind him in it: in M4_L1, past those that its count says
b7_ml:     equ M7_W5+35         ; how many men, then their blocks, a word each (B7_LWN at most)
        if (b7_kn != b7_lw+B7_LWN) | (b7_bh != b7_kn+B7_NEWN) | (b7_ml+1+2*B7_LWN > M7_W5+64) | (((M7_W5+63) & 0FF00h) != (M7_W5 & 0FF00h))
        error "msx/v9k/v9boss7.asm: his bytes"
        endif
b7_new:    equ M4_L1            ; who is there now, a bit an object from a byte's bit 0 on (m4_walk makes its list there after this):
B7_IRB:    equ 9                ;   0-5 the scenery's (b7_evs), 9 and 10 the robots,
B7_IFF:    equ 11               ;   11-23 the fixed fighters by their records,
B7_IMN:    equ 24               ;   24-51 the men by their blocks, as m4_walk takes them,
B7_IGR:    equ 52               ;   52-71 the grenades by their places in eb_tab,
B7_IEX:    equ 72               ;   72-79 the explosions
B7_MEN:    equ 2+5+XS_N2+XS_N2B+XS_N7
B7_RON:    equ RBM_AT+2*(SL_LEN-1)      ; the robots' two on flags (msx/far23.asm RB_ON), their blocks from en_type on before them
        if (B7_IFF != B7_IRB+2) | (B7_IMN != B7_IFF+13) | (B7_IGR != B7_IMN+B7_MEN) | (B7_IEX != B7_IGR+EB_N) | (B7_NEWN*8 != B7_IEX+8) | (B7_IMN & 7)
        error "msx/v9k/v9boss7.asm: the objects' numbers"
        endif

        org FAR_AT
        jp b7_set               ; FAR_AT+0 (FAR45's r4_set, at the set's load: page 0 on V9_SEG, R4_SEG's copy just made through page
                                ;   1; every register free but IX, IY): his code and his hooks into map 5's page 0
b7_set: ld hl,b7_ovl
        call m4_lay
        ld hl,4000h+H4_EB       ; the hooks that he shares were laid before his (msx/v9k/v9mach7.asm m7_set): what they held goes to the end of his
        ld de,4000h+h5_oe
        call b7s1
        ld hl,4000h+H4_L3
        ld de,4000h+h5_o3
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
        ld (b7_bp),a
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
        ld a,(b7_bh)
        ld (b7_bp),a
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
        ld d,h
        ld e,l
        ld bc,B7_EDG-1-8*B7_COL ; (ck7a) his box's left edge is at 8 x B7_COL - HL on the window. From B7_EDG on he has 7 columns there at the most: he walks
        add hl,bc               ; past the window's right edge and comes back. He hides next to nobody then, so what gives way on a full line gives way
        ld bc,-(8*N7_BW+B7_EDG-1)       ; as without him (msx/v9k/v9mach7.asm m7_end)
        add hl,bc
        ex de,hl
        jr nc,b7c8
        ld a,2
        ld (b7_on),a
b7c8:   ld a,l                  ; x: its low 3 bits, the next 6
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

; --- his lob (H4_EB, IX = a shot of type 7, kept): one of two pictures by the clock, two ticks each; at its first place, 2 lower, the flash of his mouth for
; its first 8 ticks, four pictures of two. Its age n, 1 in its first picture, is its vy's: -59 x 24 + 64 n (msx/v9k/v9gate5.asm j7_sp, msx/bullets.asm)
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
        inc a
        rrca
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
; --- the arcade's object slots (H4_CAM, by page 0's h5_slt, until he is made: b7_new has who is there now, b7_kn who was at the last picture). In a
; tick the arcade's spawner makes the new ones first (the scenery, the robots, the fixed fighters, the men; in the round's first tick by b7_o1), then
; whoever has ended gives its slot free, then come the grenades and the explosions that the others make; each takes the first free slot. Traced in
; ten of MAME's runs (docs/V9990_PLAN.md, OM5B): every object of the round in its own slot, but where the arcade's 30 slots are full.
; DE -> b7_kn's first byte that is not b7_new's (past the last one: none; this runs from the cartridge, so it looks at no byte before)
b7_slt: ld a,(b7_st)
        or a
        jp z,b7_fst
        ld a,e
        add a,(b7_new-b7_kn)&255
        ld l,a
        ld h,b7_new/256
        push hl
        push de
        ld a,e
        cp (b7_kn+7)&255
        jr nc,b7t3
b7t1:   ld a,e                  ; who came by the spawner
        cp (b7_kn+6)&255
        jr nc,b7t2
        ld a,(de)
        cpl
        and (hl)
        call nz,b7_brt
        inc e
        inc l
        jr b7t1
b7t2:   ld a,(de)               ; (the last men and the first grenades share a byte)
        cpl
        and (hl)
        and 0Fh
        call nz,b7_brt
        ld de,b7_kn+2           ; (the turret 9 comes after the men)
        ld hl,b7_new+2
        ld a,(de)
        cpl
        and (hl)
        and 10h
        call nz,b7_br9
b7t3:   ld a,(ED_PH)
        cp 2
        pop de
        pop hl
        jp z,b7_mde
        push hl
        push de
        ld a,(b7_hd)
        or a
        call nz,b7_hld
b7t4:   ld a,e                  ; who went
        cp (b7_kn+B7_NEWN)&255
        jr nc,b7t5
        ld a,(hl)
        cpl
        ex de,hl
        and (hl)
        ex de,hl
        call nz,b7_dth
        inc e
        inc l
        jr b7t4
b7t5:   pop de                  ; the grenades and the explosions that came
        pop hl
        ld a,e
        cp (b7_kn+7)&255
        jr nc,b7t6
        ld de,b7_kn+6
        ld hl,b7_new+6
        ld a,(de)
        cpl
        and (hl)
        and 0F0h
        jr b7t7
b7t6:   ld a,e
        cp (b7_kn+B7_NEWN)&255
        jr nc,b7t8
        ld a,(de)
        cpl
        and (hl)
b7t7:   call nz,b7_brt
        inc e
        inc l
        jr b7t6
b7t8:   ld hl,b7_new
        ld de,b7_kn
        ld bc,B7_NEWN
        ldir
        ret
b7_fst: ld a,(b7_new+B7_IMN/8)  ; the pictures before the round's first tick have nobody but the car; its first man is in the second block
        and 2
        ld (b7_st),a
        ld hl,b7_o1
b7f1:   ld a,(hl)               ; HL -> (a byte of b7_kn, its bits) ..., FFh
        inc hl
        cp 0FFh
        jr z,b7t8
        ld c,(hl)
        inc hl
        push hl
        ld e,a
        ld d,0
        ld hl,b7_kn
        add hl,de
        ld a,(hl)
        cpl
        and c
        push hl
        ld hl,b7_new
        add hl,de
        pop de
        and (hl)
        call nz,b7_br9
        pop hl
        jr b7f1
b7_o1:  db 0,1, 3,2, 1,8, 3,0FDh, 4,0FFh, 5,0FFh, 6,0Fh, 1,10h, 0,0FEh, 1,0E7h, 2,0FFh, 0FFh   ; the car, a man, a turret, the men, a turret
        if (B7_IFF+9 != 20) | (B7_IGR != 52) | (((b7_kn+B7_NEWN) & 0FF00h) != (b7_kn & 0FF00h)) | (((b7_new+B7_NEWN) & 0FF00h) != (b7_new & 0FF00h))
        error "msx/v9k/v9boss7.asm: b7_slt has the numbers by hand, and each table in one page"
        endif
b7_brt: ld c,a                  ; A = the bits of those of a byte that came, DE -> it in b7_kn (DE, HL kept): each into the first free slot, if
        ld a,e                  ; that is one of the lowest
        cp (b7_kn+2)&255
        jr nz,b7b0
        res 4,c
b7b0:   ld a,c
b7_br9: ld c,a
        push hl
        ld a,e
        sub b7_kn&255
        add a,a
        add a,a
        add a,a
        inc a
        ld b,a                  ; B = its number + 1
        jr b7b4
b7b1:   srl c
        jr nc,b7b3
        ld hl,b7_lw
        ld d,B7_LWN
        xor a
b7b2:   cp (hl)
        jr z,b7b5
        inc hl
        dec d
        jr nz,b7b2
        jr b7b6                 ; (no low slot free: nor for the next)
b7b5:   ld (hl),b
b7b3:   inc b
b7b4:   ld a,c
        or a
        jr nz,b7b1
b7b6:   pop hl
        ld d,b7_kn/256
        ret
b7_dth: push hl                 ; A = the bits of those of a byte that went, DE -> it in b7_kn (DE, HL kept)
        push de
        ld c,a
        ld a,e
        sub b7_kn&255
        add a,a
        add a,a
        add a,a
        inc a
        ld e,a
        jr b7d3
b7d1:   srl c
        jr nc,b7d2
        ld a,e
        ld hl,b7_lw
        ld b,B7_LWN
b7d4:   cp (hl)
        jr z,b7d5
        inc hl
        djnz b7d4
        jr b7d2                 ; (it had a higher slot)
b7d5:   ld (hl),0
        sub B7_IGR+1
        cp EB_N
        call c,b7_gre
b7d2:   inc e
b7d3:   ld a,c
        or a
        jr nz,b7d1
        pop de
        pop hl
        ret
b7_hld: push hl                 ; the slots that stay taken: a tick less
        ld hl,b7_lw
        ld bc,B7_LWN*256
b7i1:   ld a,(hl)
        cp 0F1h
        jr c,b7i3
        dec a
        cp 0F0h
        jr nz,b7i2
        xor a
b7i2:   ld (hl),a
        or c
        ld c,a
b7i3:   inc hl
        djnz b7i1
        ld a,c
        ld (b7_hd),a
        pop hl
        ret
b7_gre: push bc                 ; A = the place in eb_tab of a grenade that has gone, HL -> its slot: it burst (an explosion came within 8 dots of
        push de                 ; its x): the slot stays taken for 2 ticks more
        push hl
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,eb_tab+3
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld hl,-8
        add hl,de
        ex de,hl
        ld a,(b7_kn+B7_IEX/8)
        cpl
        ld hl,b7_new+B7_IEX/8
        and (hl)
        ld c,a
        ld hl,EX7+2
        jr b7g3
b7g1:   srl c
        jr nc,b7g2
        push hl
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        or a
        sbc hl,de
        ld a,h
        or a
        ld a,l
        pop hl
        jr nz,b7g2
        cp 17
        jr c,b7g4
b7g2:   ld a,l
        add a,8
        ld l,a
b7g3:   ld a,c
        or a
        jr nz,b7g1
        pop hl
        jr b7g5
b7g4:   pop hl
        ld a,0F2h
        ld (hl),a
        ld (b7_hd),a
b7g5:   pop de
        pop bc
        ret
        if (EB_LEN != 16) | (((EX7+64) & 0FF00h) != (EX7 & 0FF00h))
        error "msx/v9k/v9boss7.asm: eb_tab's places are not 16 bytes, or EX7 crosses a page"
        endif
b7_evt: ld a,(b7_ei)            ; the camera has reached the next of b7_evs: the scenery's object that comes or goes there
b7e1:   ld e,a
        ld d,0
        ld hl,b7_evs
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld c,(hl)
        ld (b7_th),de
        ld hl,(camxw)
        or a
        sbc hl,de
        ret c
        ld hl,b7_sa
        ld a,(hl)
        xor c
        ld (hl),a
        ld hl,b7_ei
        ld a,(hl)
        add a,3
        ld (hl),a
        jr b7e1
; The scenery's objects of this map in the arcade ($19 the car, $0A two crates, $1B three on the bridge), which the port has in no table: 0 (295),
; 1 (983), 2 (1495), 3 (1047), 4 (1247), 5 (1423); at each camera x the bit of the one that comes or goes
b7_evs: dw 0
        db 1
        dw 424
        db 1
        dw 656
        db 2
        dw 775
        db 8
        dw 960
        db 10h
        dw 1136
        db 20h
        dw 1167
        db 4
        dw 1176
        db 8
        dw 1375
        db 10h
        dw 1496
        db 2
        dw 0FFFFh
        db 0

b7_mde: ld a,3                  ; he is made: whoever holds a slot before the first free one stands behind him
        ld (b7_st),a
        ld hl,b7_lw
        ld b,B7_LWN
b7m1:   ld a,(hl)
        or a
        ret z
        push hl
        push bc
        call b7_beh
        pop bc
        pop hl
        inc hl
        djnz b7m1
        ld a,80h                ; all taken: his is a high one
        ld (b7_bh),a
        ret
b7_beh: sub B7_IRB+1            ; A = b7_lw's: a robot
        cp 2
        jr nc,b7m2
        inc a
        jr b7m8
b7m2:   sub B7_IMN-B7_IRB       ;   or a man
        cp B7_MEN
        ret nc
        ld hl,b7_run
b7m3:   cp (hl)
        jr c,b7m4
        sub (hl)
        inc hl
        inc hl
        inc hl
        jr b7m3
b7m4:   ld b,a
        inc b
        inc hl
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld de,SL_LEN
        jr b7m6
b7m5:   add hl,de
b7m6:   djnz b7m5
        ex de,hl                ; DE = his block
        ld hl,b7_ml
        ld a,(hl)
        inc (hl)
        add a,a
        inc a
        add a,l
        ld l,a
        ld (hl),e
        inc hl
        ld (hl),d
        ld a,4
b7m8:   ld hl,b7_bh
        or (hl)
        ld (hl),a
        ret
b7_run: db 2                    ; the men's blocks in m4_walk's order: how many, the first
        dw sl_blk
        db 5
        dw fo_blk
        db XS_N2
        dw XS7_A
        db XS_N2B
        dw XS_BB
        db XS_N7
        dw XS7_B

; --- H4_L3, before the men, somebody behind him in the picture: their list in two, those in front of him first
b7_spl: xor a
        ld (b7_nb),a
        ld a,(b7_bp)
        rlca
        jr nc,b7p1
        ld a,(nsat)             ; everybody: from here on
        ld (b7_bf),a
        ret
b7p1:   and 8
        ret z                   ; (the robots alone)
        ld hl,M4_L1
        ld b,(hl)
        ld (hl),0
        inc hl
        ld ix,M4_L1+1
        ld iy,M4_L2+1
        inc b
        jr b7p7
b7p2:   ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push hl
        ld hl,b7_ml
        ld c,(hl)
b7p3:   inc hl
        ld a,(hl)
        inc hl
        cp e
        jr nz,b7p4
        ld a,(hl)
        cp d
        jr z,b7p5
b7p4:   dec c
        jr nz,b7p3
        ld (ix+0),e
        ld (ix+1),d
        inc ix
        inc ix
        ld hl,M4_L1
        jr b7p6
b7p5:   ld (iy+0),e
        ld (iy+1),d
        inc iy
        inc iy
        ld hl,b7_nb
b7p6:   inc (hl)
        pop hl
b7p7:   djnz b7p2
        ld a,(b7_nb)
        add a,a
        ret z
        ld c,a
        push ix
        pop de
        ld hl,M4_L2+1
        ldir                    ; (B 0)
        ret
        if M4_L2+1+2*B7_LWN > M4_LE
        error "msx/v9k/v9boss7.asm: the men behind him pass M4_L2's room"
        endif
; --- H4_L1, past the men in front of him: the turrets, the robots in front, the car; then those behind him, and the solids after them
b7_l1:  ld hl,B7_RON
        ld e,(hl)
        inc hl
        ld d,(hl)
        push de
        ld a,(b7_bp)
        rra
        jr nc,b7x1
        dec hl
        ld (hl),0               ; (a robot behind him is not there while the others are drawn)
        inc hl
b7x1:   rra
        jr nc,b7x2
        ld (hl),0
b7x2:   call h5_o1
        pop de
        ld (B7_RON),de
        ld a,(nsat)
        ld (b7_bf),a
        ld a,(b7_nb)
        or a
        jr z,b7x3
        inc a
        ld b,a
        ld a,(M4_L1)
        add a,a
        ld e,a
        ld d,0
        ld hl,M4_L1
        add hl,de
        call M7_ONE             ; HL -> before the first, B = how many + 1
b7x3:   ld a,(b7_bp)
        rra
        push af
        ld a,(B7_RON)
        ld ix,RBM_AT-1
        call c,b7_rbt
        pop af
        rra
        ret nc
        ld a,(B7_RON+1)
        ld ix,RBM_AT-1+SL_LEN-1
b7_rbt: or a
        ret z
        ld hl,r7_rob49          ; (msx/v9k/v9mach7.asm m7_rob: IX = a robot that is there)
        ld a,FAR49_BANK
        jp fx_far
        include "T7_boss.inc"   ; n7_bdx, n7_bdy, n7_bplain, n7_bgreen (tools/v9k/om2/mkv9p7.py)

; ======================================================================================================================
; his piece over map 5's page 0 (msx/v9k/v9lay4.inc), then the hooks
b7_ovl:
        dw M7_R5, b7a_e-b7a_s
b7a_o:  org M7_R5
b7a_s:
h5_cam: ld a,(b7_st)            ; (H4_CAM) the arcade's slots, until he is made
        cp 3
        call c,h5_slt
        ld a,(M4_AR)            ; the walk has nothing of his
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

h5_l3:  call h5_o3              ; (H4_L3) before the men
        ld a,(b7_bp)
        or a
        ret z
        ld hl,b7_spl
        jr h5l4
h5_o3:  ds 3,0

h5_l1:  ld a,(b7_bp)            ; (H4_L1) past the men: the turrets, the robots; the solids behind him, or whoever else is
        or a
        jp m,h5_o1              ; (everybody: b7_bf stands)
        ld hl,b7_l1
h5l4:   jp nz,h5_far
        call h5_o1
        ld a,(nsat)
        ld (b7_bf),a
        ret
h5_o1:  ds 3,0

; --- the arcade's slots (h5_cam): who is there now, a bit an object (b7_new), against the last picture's. Somebody has come or gone: b7_slt
h5_slt: ld hl,(camxw)
        ld de,(b7_th)
        or a
        sbc hl,de
        ld hl,b7_evt
        call nc,h5_far
        ld iy,b7_new+1
        ld a,(b7_sa)
        ld (iy-1),a
        ld c,40h                ; (the second byte's bit 0 is nobody's; a byte is whole when the 1 falls out)
        ld hl,h5_grp
h5s1:   ld e,(hl)               ; a group: its first byte,
        inc hl
        ld d,(hl)
        inc hl
        ld b,(hl)               ;   how many,
        inc hl
        ld a,(hl)               ;   from what value + 1 on it is there (FFh never),
        ld (h5s2+3),a
        inc hl
        ld a,(hl)               ;   how far to the next one
        inc hl
        push hl
        ex de,hl
        ld e,a
        ld d,0
h5s2:   ld a,(hl)
        inc a
        cp 2
        ccf
        rr c
        jr nc,h5s3
        ld (iy+0),c
        inc iy
        ld c,80h
h5s3:   add hl,de
        djnz h5s2
        pop hl
        ld a,l
        cp h5_gre&255
        jr nz,h5s1
        ld de,b7_kn
        ld hl,b7_new
        ld b,B7_NEWN
h5s4:   ld a,(de)
        cp (hl)
        jr nz,h5s5
        inc de
        inc hl
        djnz h5s4
        ld a,(ED_PH)            ; nobody: a slot that stays taken for a tick, or he himself?
        and 2
        ld hl,b7_hd
        or (hl)
        ret z
h5s5:   ld hl,b7_slt
        jp h5_far
h5_grp: dw B7_RON
        db 2, 2, 1
        dw FF_ST
        db 13, 2, 1
        dw sl_blk
        db 2, 2, SL_LEN
        dw fo_blk
        db 5, 2, SL_LEN
        dw XS7_A
        db XS_N2, 2, SL_LEN
        dw XS_BB
        db XS_N2B, 2, SL_LEN
        dw XS7_B
        db XS_N7, 2, SL_LEN
        dw eb_tab
        db EB_N, GR_FLY+1, EB_LEN
        dw EX7
        db 8, 2, 8
h5_gre:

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
        dw H4_L3, 3
        jp h5_l3
        dw H4_L1, 3
        jp h5_l1
        dw H4_END, 3
        jp h5_end
        dw 0
b7_x:                           ; FAR46's end so far
        if ($ > 0AC00h) & ($ <= 0B800h)
        error "msx/v9k/v9boss7.asm: code in the sound's room, AC00h-B7FFh of FAR46"
        endif
