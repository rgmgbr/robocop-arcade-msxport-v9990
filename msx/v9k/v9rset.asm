; msx/v9k/v9rset.asm (m2a, 2026-12-12): the V9990 renderer's set-up, moved out of page 0 (msx/v9k/v9r.asm, K3c-TM3B;
; msx/v9k/v9ovf.asm's ovf_round and hy_zero, K4c-K4d) into FAR30 (included at the end of msx/v9k/v9boot.asm), so that
; page 0 keeps 1.5 KB for map 2. It runs once a power-on, a front's end or a round's start, never in a picture:
; page 0's jump table sends v9_init (0100h), v9_round (0109h) and v9_stop (010Ch) here (FAR_AT+18, +21, +27), and
; their only callers are FAR30's (vb_init, v9b_isr, v9b_over), so FAR30 is at A000h. Page 0's routines through its
; jump table (msx/v9k/v9rjt.inc). The code is page 0's, moved as it was (st_load stays there: its 1,312 keys' loop
; in RAM, as the set-up's time was).

lmmm_t: equ v9lmmm             ; (K3f) LMMM's constant registers (msx/game.asm)

v9s_init:                        ; power-on (interrupts off): P1, the palettes, map 1's patterns, the display off. (TM3B)
        call rs_copy            ; (m2a) blob_up and sat_hide into page 0 (OVL0), as fast as before
        xor a                   ; The soft reset (P#7, at power-on only), P#F 0 and the nibble swap table come first, from
        ld (rmph),a             ; msx/v9k/v9boot.asm vb_init (the renderer's room). (K4c) cell_send uploads the sprites'
        call hy_zero            ; cells (no remap). (K4d) the crowds' counts from power-on
        call v9s_stop
        ld hl,rg_p1
        ld a,6
        out (V9_SEL),a
        ld bc,23*256+V9_REG
        otir
        ld a,(sh_8)
        ld (cur8),a
        ld a,(v9_mreq)          ; (m2d) the map asked (power-on 0: map 1's; msx/v9k/v9boot.asm v9b_fend: the round's)
        call v9_mapset          ; its set: the palette, the swaps' runs, the cell blobs, the patterns, the store
        ld a,(cur8)
        jp map8

; --- (m2d) maps as data (docs/V9990_MAP2_PLAN.md T7, m2d; tools/v9k/m2d/v9mt.py). A map's set: its head (the MT in its
; bank 0 at MT_AT, the tables, ENTAB, the records, the index, the keys, the scene table), its patterns and columns and its
; cell blobs. v9_mapset (A = a map; one with no set takes map 1's) loads it with the interrupts off, page 0 on its RAM
; and blob_up and sat_hide in OVL0 (rs_copy): the MT into MV, page 0's sites (mp_patch: the picture's code reads no
; table), the palette (R#14 0, 192 bytes), the swaps' runs into SWRAM, the scene table into scn_tab, the cell blobs'
; banks (cblob), both layers' patterns, the sprite table hidden, LMMM's registers, the store (every key when it holds
; another map's, else to VS_STEND as the caller set it), then R#13 and the Y scrolls from the MT. The callers map their
; bank at 8000h back (cur8). Map 1's set gives the V9990 and the renderer what v9_init gave before (its MT holds the
; values its code was assembled with: tools/v9k/m2d/m2d_sites.py checks it).
mp_banks:                       ; each map's banks (9): the head, the patterns, then its cell blobs' first banks (7)
        db V9H_BANK, V9P_BANK, V9C1_BANK
        if V9_NCBLOB > 1
        db V9C2_BANK
        else
        db 0
        endif
        if V9_NCBLOB > 2
        db V9C3_BANK
        else
        db 0
        endif
        if V9_NCBLOB > 3
        db V9C4_BANK
        else
        db 0
        endif
        if V9_NCBLOB > 4
        error "msx/v9k/v9rset.asm: map 1 holds more than 4 cell blobs (mp_banks)"
        endif
        db 0, 0, 0              ; (slots 4-6: another map's own blobs)
        if V9K_MAP2             ; map 2: its head (ED's old banks, V9H2), its patterns (map 1's until its layers land),
        db V9H2_BANK            ; map 1's cell blobs (slots 0-3: the cells it shares, tools/v9k/m2d/mkv9map2.py) and its own
        if V9K_M2P
        db V9P2_BANK
        else
        db V9P_BANK
        endif
        db V9C1_BANK, V9C2_BANK, V9C3_BANK, V9C4_BANK, V9C5_BANK
        if V9K_M2NC > 1
        db V9C6_BANK
        else
        db 0
        endif
        if V9K_M2NC > 2
        db V9C7_BANK
        else
        db 0
        endif
        if (V9_NCBLOB != 4) | (V9K_M2NC < 1) | (V9K_M2NC > 3)
        error "msx/v9k/v9rset.asm: map 2's cells take map 1's 4 blobs as slots 0-3 and 1-3 of its own (mp_banks)"
        endif
        else
        db V9H_BANK, V9P_BANK, V9C1_BANK, V9C2_BANK, V9C3_BANK, V9C4_BANK, 0, 0, 0
        endif
mp_rtab: db 1, 2, 0FFh, 4, 3, 0FFh, 5, 6, 7, 8   ; msx/gameinit_far.asm round_tab: each round's map

mp_rmap:                        ; A = a round (0: the first), A = the map whose set it shows (1 or 2)
        or a
        jr nz,mpr1
        inc a
mpr1:   cp 11
        jr nc,mps1
        ld e,a
        ld d,0
        ld hl,mp_rtab-1
        add hl,de
        ld a,(hl)
mp_set:                         ; A = a map: A = the map whose set it shows (1, 2 or, jy2, 4)
        jp mps4                 ; (the same 3 bytes as map 2's test before)
mps1:   ld a,1
        ret

v9_mapset:
        call mp_set
        ld c,a                  ; C = the map
        call mp_row             ; (jy2) HL -> its row (mp_banks, mp_bank4)
        jr mpr0
mp_bank3: db V9H3_BANK, 0       ; (nf2, in its old room of 9 bytes: what follows keeps its place) map 3's banks, as mp_bank4: its head
        db V9C1_BANK, V9C2_BANK, V9C3_BANK, V9C4_BANK, V9C5_BANK, V9C6_BANK, V9C7_BANK
mpr0:   push hl                 ; its banks
        ld a,(v9_stmap)
        ld b,a                  ; B = the store's map
        push bc
        if LAB == 55
        ld a,(hl)
        else
        ld a,c                  ; (oc2b) map 6's row is map 5's (mp_row) with a head of its own; (ot2, ot2b) map 7's the same
        cp 6
        ld a,(hl)
        call nc,mpr9
        nop                     ; (ot2b) (what follows keeps its place)
        push af
        endif
        call map8
        ld hl,08000h+MT_AT      ; the MT into MV
        ld de,MV_AT
        ld bc,MT_LEN
        ldir
        if LAB == 55
        pop bc
        pop hl
        ld a,(hl)
        ld (v9_hbank),a
        else
        pop af
        ld (v9_hbank),a         ; (it lies in the MT's bytes)
        pop bc
        pop hl
        endif
        inc hl
        ld a,(hl)
        ld (v9_pbank),a
        inc hl
        push hl                 ; the cell blobs' banks
        push bc
        ld a,(v9_hbank)
        ld hl,MV_AT+MTO_STK_B
        add a,(hl)
        ld (v9_hstk),a
        call mp_patch
        ld a,14                 ; the palette: 192 bytes from R#14 0 (the display off), as v9_init's (TM3B)
        out (V9_SEL),a
        xor a
        out (V9_REG),a
        ld hl,(MV_AT+MTO_PAL)
        set 7,h
        ld bc,192*256+V9_PALP
        otir
        ld hl,(MV_AT+MTO_SW_BLANK)      ; the swaps' runs into RAM (the interrupt maps no bank)
        set 7,h
        ld de,SWRAM
        ld bc,(MV_AT+MTO_SW_LEN)
        ldir
        ld a,(MV_AT+MTO_SCN_B)  ; the scene table into scn_tab (page 0's, map 1's size: v9mt.py checks)
        ld hl,v9_hbank
        add a,(hl)
        call map8
        ld hl,(MV_AT+MTO_SCN_OFF)
        ld de,(MP_TAB+2*MP_N9)
        ld bc,(MV_AT+MTO_SCN_LEN)
        ldir
        pop bc
        pop hl
        push bc
        ld de,cblob             ; the cell blobs' first banks
        ld a,(MV_AT+MTO_NCBLOB)
        ld b,a
mpb1:   ld a,(hl)
        ld (de),a
        inc hl
        inc de
        djnz mpb1
        if V9K_M2P
        ld a,(MV_AT+MTO_PACK)   ; (m2g) packed patterns (map 2's): their ZX0 streams (mp_unz)
        or a
        call nz,mp_unz
        jr nz,mpz1
        endif
        if LAB == 55
        ld a,(v9_pbank)         ; layer A's patterns at 00000h, B's at 40000h
        ld hl,MV_AT+MTO_FA_B
        add a,(hl)
        else
        ld a,(MV_AT+MTO_FA_B)   ; layer A's patterns at 00000h, B's at 40000h: (oc0) map 1's, packed in the ROM, from the
        endif                   ; mapper's segments that msx/v9k/v9zt.asm unpacked them into (A, 0 or 4: the first 8 KiB)
        ld bc,(MV_AT+MTO_FA_N)
        ld e,0
        call blob_up
        if LAB == 55
        ld a,(v9_pbank)
        ld hl,MV_AT+MTO_BA_B
        add a,(hl)
        else
        ld a,(MV_AT+MTO_BA_B)
        endif
        ld bc,(MV_AT+MTO_BA_N)
        ld e,4
        call blob_up
mpz1:   call sat_hide
        ld hl,lmmm_t            ; (K3f) LMMM's constant registers, then the store
        ld de,CMDB
        ld bc,21
        ldir
        pop bc
        ld a,b                  ; the store: every key when it holds another map's (B), or none (power-on)
        cp c
        jr nz,mps2
        dec a                   ; map 1 kept: VS_STEND as the caller set it (v9b_fend: the keys under the front's pages)
        jr z,mps3
mps2:   ld hl,(MV_AT+MTO_NSTORE)
        ld (V9_STEND),hl
mps3:   ld a,c
        call mp_stm             ; (jy2) v9_stmap, and v9_map (MV's MTO_MAP: map 4's set holds map 2's MT yet)
        call r0_stload
        ld hl,mp_regs           ; R#13 and the Y scrolls (R#17-R#18, R#21-R#22) from the MT
        ld b,5
mpg1:   ld a,(hl)
        out (V9_SEL),a
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld a,(de)
        out (V9_REG),a
        djnz mpg1
        ret
mp_regs: db 13
        dw MV_AT+MTO_R13
        db 17
        dw MV_AT+MTO_SCROLL_Y
        db 18
        dw MV_AT+MTO_SCROLL_Y+1
        db 21
        dw MV_AT+MTO_SCROLL_YB
        db 22
        dw MV_AT+MTO_SCROLL_YB+1

        if V9K_M2P
        include "v9zx.inc"      ; (m2g) V9ZX_LEN, then mp_zl: map 2's ZX0 streams (tools/v9k/m2g/mkv9p2.py)
mp_unz:                         ; (m2g) a packed map's patterns (MV's PACK): zx_v9 (msx/v9k/v9unz.asm, at V9ZF_AT) into
        ld a,V9ZF_BANK          ; page 0's RAM (ZX_RAM), then each stream of mp_zl (the VRAM's A18-16 and A15-0, its bank,
        call map8               ; its address at 8000h) unpacked into the V9990's VRAM. A stream lies in one bank
        ld hl,V9ZF_AT
        ld de,ZX_RAM
        ld bc,V9ZX_LEN
        ldir
        ld hl,mp_zl
        ld b,(hl)
        inc hl
mpu1:   push bc
        ld a,(hl)               ; the VRAM's write address
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push hl
        call r0_wadri
        pop hl
        ld a,(hl)               ; its bank (map8 keeps the registers)
        inc hl
        call map8
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push hl
        ex de,hl
        call ZX_RAM
        pop hl
        pop bc
        djnz mpu1
        or h                    ; (NZ: v9_mapset's test)
        ret
        endif

mp_patch:                       ; page 0's sites (MP_TAB) from MV: mp_desc, each its value's offset and kind (0 a byte,
        ld hl,MPD_TAB           ; 1 a byte + the head's bank, 2 a byte + the patterns' bank, 3 a word). (m2k2) mp_desc in page 0
        ld de,MP_TAB
        ld b,MP_N
mpp1:   push bc
        ld c,(hl)
        inc hl
        ld a,(hl)
        inc hl
        push hl
        ex de,hl
        ld e,(hl)
        inc hl
        ld d,(hl)               ; DE = the site
        inc hl
        push hl
        ld b,0
        ld hl,MV_AT
        add hl,bc               ; HL = its value
        ld c,a
        ld a,(hl)
        dec c
        jp m,mpp4               ; 0: the byte
        jr nz,mpp2
        ld hl,v9_hbank          ; 1
        add a,(hl)
        jr mpp4
mpp2:   dec c
        jr nz,mpp3
        ld hl,v9_pbank          ; 2
        add a,(hl)
        jr mpp4
mpp3:   ld (de),a               ; 3: the word
        inc de
        inc hl
        ld a,(hl)
mpp4:   ld (de),a
        pop de
        pop hl
        pop bc
        djnz mpp1
        ret
mp_d0:                          ; (m2k2) mp_desc's room before (70 bytes: 35 sites; now page 0's MPD_TAB, msx/v9k/v9ovf.asm):
                                ; what follows keeps 170de76a's places. (jy2) map 4, the third set:
mps4:                           ; (mp_set) A = a map: itself when it has a set (2, 3, 4, 5), else 1
        if V9K_MAP2
        cp 2
        ret z
        cp 3                    ; (6 and 7 have none yet, and nobody asks for them in this edition)
        ret nc
        endif
        jr mps1a
mp_row: ld hl,mp_bank4          ; A = a set's map (mp_set's): HL -> its 9 banks
        cp 4
        ret z
        ld hl,mp_bank3
        cp 3
        ret z
        ld hl,mp_bank7          ; (om2) map 5's: msx/v9k/v9boot.asm, before M2X_AT; (oc2b) map 6's too, but for the head's bank (mpr0)
        cp 5
        ret nc
        dec a
        ld l,a
        ld h,0
        ld e,l
        ld d,h
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,de               ; x 9
        ld de,mp_banks
        add hl,de
        ret
mps1a:  ld a,1
        ret
mp_stm: ld (v9_stmap),a
        ld (v9_map),a
        cp 3
        ret c
        ld a,FAR35_BANK         ; map 4's own sites in page 0 (msx/v9k/v9map4.asm r4_set; the next set's mp_patch writes
        ld hl,r4_set35          ; them all again), map 3's by it (nf2)
        jp fx_far
        if V9K_MAP2             ; (jy4) map 4: its head; no plain patterns (FAR35's loader sends them: the second bank is
mp_bank4: db V9H4_BANK, 0       ; never read); maps 1's and 2's cell blobs (its own cells lie in the mapper's segments)
        db V9C1_BANK, V9C2_BANK, V9C3_BANK, V9C4_BANK, V9C5_BANK
        if V9K_M2NC > 1
        db V9C6_BANK
        else
        db 0
        endif
        if V9K_M2NC > 2
        db V9C7_BANK
        else
        db 0
        endif
        else
mp_bank4: ds 9, 0
        endif
        if $ > mp_d0+2*35
        error "msx/v9k/v9rset.asm: map 4's set passes mp_desc's old room"
        endif
        ds mp_d0+2*35-$, 0

v9s_stop:                        ; (restart, interrupts off) the V9990's interrupts off, no picture waiting
        ld a,9
        out (V9_SEL),a
        xor a
        out (V9_REG),a
        ld a,7
        out (V9_INT),a
        xor a
        ld (v9_ready),a
        ret

v9s_round:                       ; (isr_install, interrupts off; K3v: msx/v9k/v9boot.asm v9b_rclr cleared its state first) the round's first picture: the cache empty, the
        call rs_copy            ; (m2a) sat_hide into page 0 (OVL0)
        ld a,(sh_8)
        ld (cur8),a
        ld a,(st_map)           ; (m2d) a round of another map than the set loaded: its set first (interrupts off, the
        call mp_set             ; display off: the last round's closing; m2r's texts will carry it, T6)
        ld hl,v9_map
        cp (hl)
        call nz,v9_mapset
        call r0_camregs
        call r0_objcar            ; (K3p) the police car's band from the round's first frame (the street shown)
        ld a,(car_nx)
        ld (car_on),a
        call ovf_round          ; (K4c) the scene's colours, no object in layer A
        ld a,1                  ; (K3i) cols_queue runs whatever the camera
        ld (cq_more),a
        ld a,16                 ; every window column of both layers now (5 a pass)
vr1:    push af
        call r0_colsq
        call r0_colsw
        pop af
        dec a
        jr nz,vr1
        call sat_hide
        ld hl,nxreg
        call r0_scrollw
        ld a,(cur8)
        call map8
        ld a,8                  ; (K3p) the display off until the round's first picture: the arcade shows black before
        out (V9_SEL),a          ; it (MAME on the port's keys: ticks 0-1 black, the street from tick 2), where the
        ld a,002h               ; V9990 showed the bare street for about 2.3 s (T13); the backdrop black meanwhile
        out (V9_REG),a          ; (R#15: v9s_bd)
        ld (v9_r8),a            ; (TM3B) R#8 as written: v9_irq writes R#8 and R#15 only when they change
        ld a,15
        out (V9_SEL),a
        call v9s_bd             ; (EQ1) R#15 and v9_r15 by the map (msx/v9k/v9boot.asm): in the seven bytes of map 1's 17,
        ds 4,0                  ; nothing after them moves
        ld a,V9_IL_BLK          ; (TM2A) the blank's line interrupt first
        call r0_setil
        ld a,12
        out (V9_SEL),a
        xor a
        out (V9_REG),a          ; R#12 IX 0
        ld a,7
        out (V9_INT),a
        ld a,9
        out (V9_SEL),a
        ld a,3
        out (V9_REG),a          ; R#9: IEV and IEH
        ret

rg_p1:  db 05h,0,02h,0,0,0,0,1,0,0,0, V9_SCROLL_Y&255,V9_SCROLL_Y/256,0,0, V9_SCROLL_YB&255,V9_SCROLL_YB/256,0,0, 0Ch,0,0,0
                                ; R#6-R#28: P1 (512 wide, 4 bits), the display off, sprites on, 512 KiB, the
                                ; interrupts off, R#13 layer A bank 1 and B bank 0, the scrolls, R#25 the window 30000h

; --- (K4c, K4d) from msx/v9k/v9ovf.asm
ovf_round:
        xor a
        ld (ovn_new),a
        ld (ovn_old),a
        ld (cv_set),a
        ld (rmph),a
        ld (nobj),a
        ld (rslot),a
        ld hl,HYS               ; (K4d) the hysteresis's table empty (its counts run from power-on: hy_zero)
        ld b,8*HY_N
orr2:   ld (hl),0
        inc hl
        djnz orr2
        ld hl,OVL0
        ld (ovl_new),hl
        ld hl,OVL1
        ld (ovl_old),hl
        ld hl,lmmm_t
        ld de,CMD2
        ld bc,21
        ldir
        ld a,0FFh
        ld (scn_cur),a
        call r0_scnchk
        jp r0_scnapp

hy_zero:                        ; (K4d; v9_init, power-on) the counts of the objects drawn into layer A or left out
        ld hl,0
        ld (v9_ovobj),hl
        ld (v9_ovcut),hl
        ld (ov_pics),hl
        ld hl,hy_nout
        ld b,hy_many+2-hy_nout
hz1:    ld (hl),0
        inc hl
        djnz hz1
        ret

; --- (m2a) the set-up's OTIR and loops from page 0's RAM, as when the set-up was page 0's: from the ROM (the R800 waits on
; every fetch there) the cell blobs' upload took ~50 ms more and map 1's round started 3-4 VBLs later. rs_copy puts
; blob_up and sat_hide at OVL0 (the overlay lists' RAM: the renderer is stopped, interrupts off, and ovf_round leaves
; both lists empty, so no one reads what was there; the first picture writes over it).
rs_copy:
        ld hl,rs_rom
        ld de,rs_ram
        ld bc,rs_end-rs_ram
        ldir
        ret

rs_rom:
        org OVL0
rs_ram:
blob_up:                        ; A = the first bank, BC = the bytes, E = A18-16 (DE 0): whole banks at 8000h
        push bc
        push af
        ld a,e
        ld de,0
        call r0_wadri
        pop af
        pop bc
        if LAB != 55            ; (oc0) A = the first 8 KiB, 0 on, of the patterns in the segments ZT_SEG on, BC = the bytes (blocks
        ld d,b                  ; of 256: tools/v9k/oc0/mkpat.py), read through page 1 (the interrupts are off), whose own
        inc b                   ; segment comes back. The RAM is read faster than the ROM was: BU_W turns of DJNZ after each
        dec b                   ; block give the difference back, so that the set-up takes the time it took and the round opens
        ret z                   ; in the frame it did (tests/test_oc0.py holds the time against the plain build's)
        ld hl,4000h
        srl a
        jr nc,bu1
        ld h,60h
bu1:    add a,ZT_SEG
bu2:    out (0FDh),a
        ld e,a
bu3:    ld bc,V9_VRAM
        otir
        ld b,BU_W
bu4:    djnz bu4
        dec d
        jr z,bu5
        bit 7,h
        jr z,bu3
        ld h,40h                ; (past 7FFFh: the next segment)
        ld a,e
        inc a
        jr bu2
bu5:    ld a,BU_P1
        out (0FDh),a
        ret
BU_W:   equ 170
BU_P1:  equ 4                   ; (page 1's own: the fixed code, msx/turbor.asm code_to_ram)
        ds blob_up+73-$,0       ; (sat_hide keeps its place: the next rounds' set-ups copy it with the page)
        else
bu1:    push af
        push bc
        call map8
        pop bc
        ld hl,08000h
        ld a,b
        cp 020h
        jr c,bu_last
        sub 020h
        ld b,a
        push bc
        ld e,32
bu2:    ld bc,V9_VRAM
        otir
        dec e
        jr nz,bu2
        pop bc
        pop af
        inc a
        ld d,a
        ld a,b
        or c
        ret z
        ld a,d
        jr bu1
bu_last:
        ld e,b
        ld a,c
        or a
        jr z,bu4
        ld b,c
        ld c,V9_VRAM
        otir
bu4:    ld a,e
        or a
        jr z,bu6
bu5:    ld bc,V9_VRAM
        otir
        dec e
        jr nz,bu5
bu6:    pop af
        ret
        endif

sat_hide:                       ; every sprite hidden (D, below the display)
        ld hl,SATBUF
        ld b,125
sh1:    ld (hl),0E0h
        inc hl
        ld (hl),0
        inc hl
        ld (hl),0
        inc hl
        ld (hl),010h
        inc hl
        djnz sh1
        xor a                   ; (K3i) every entry hidden: none to hide at the next table
        ld (sat_top),a
        ld a,3
        ld de,0FE00h
        call r0_wadri
        ld hl,SATBUF
        ld bc,250*256+V9_VRAM   ; 2 x 250
        otir
        ld b,250
        otir
        ret
rs_end:
        if rs_end > OVL1
        error "msx/v9k/v9rset.asm: the set-up's RAM part passes OVL0's list (OVL1)"
        endif
        if ZX_RAM < rs_end      ; (m2g) msx/v9k/v9unz.asm's place above blob_up and sat_hide
        error "msx/v9k/v9rset.asm: ZX_RAM (msx/v9k/v9ram.inc) is below the set-up's RAM part"
        endif
