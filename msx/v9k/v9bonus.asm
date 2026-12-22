; msx/v9k/v9bonus.asm (included by msx/far9.asm in the V9K build; bn2, 2026-12-18): the shooting bonus round on the
; V9990, in P1 (docs/V9990_BONUS_PLAN.md). msx/far9.asm keeps the round's rules; here are its set-up, its two texts (the
; intro and the rating, msx/rtext.asm's typing), its interrupts and its pictures. The V9958 keeps the boot's message: only
; its interrupts' registers are written (R#0's IE1, R#19, R#15).

        include "v9bonus.inc"   ; (tools/v9k/bn1/mkv9bonus.py) the round's data: its format, its equates
V9B_VRAM:  equ 60h
V9B_PAL:   equ 61h
V9B_REG:   equ 63h
V9B_SEL:   equ 64h
V9B_STAT:  equ 65h
V9B_INT:   equ 66h
B9_T0P0:   equ 3CD7h            ; page 0's RAM: msx/v9k/v9bflow.asm FB_T0, the black's start by the system timer
B9_MXT:    equ 60               ; (r6) the maximum of energy from which POWER's bar may reach TIME: +20 at 100 % makes ten cells
B9_BLK:    equ 10               ; the black frames between map 2's clear text and the round's (MAME: 10492-10501)
B9_FRT:    equ 4266             ; a V9990 frame in the system timer's counts (3.911 us)
B9_LNP:    equ 227              ; (eq1b) the line of the blank's palette, round 1's V9_IL_BLK: the true vertical blank (lines
                                ; 226-247: docs/V9990_PLAN.md TM2A). The frame's last change leaves the line interrupt there

; --- the RAM (C000h-CCFFh, D100h-DFFFh: no map, no front in this mode; BN, the rules' state, at C400h-C5A7h)
B9R_AT:    equ MAPRAM           ; the routines run from RAM (b9r_rom), then their bytes
B9V:       equ MAPRAM+0380h
b9_t0:     equ B9V              ; word: the black's start
b9_rdy:    equ B9V+2            ; 1: a picture waits for the blank
b9_nv:     equ B9V+3            ; the V9958's frames since the V9990's last VI
b9_hn:     equ B9V+4            ; the line interrupts taken since the VI: line 227's (the blank's palette), then the changes'
b9_ras:    equ B9V+5            ; 1: the range shown: its colours by lines (B9_TR, B9_C1, B9_C2); 3: the display off at the next VI
b9_busy:   equ B9V+6            ; bit 0: the blank's work runs; bit 7: a V9958 frame's music waits for its end
                                ; (B9V+7 to +9: free since eq1b)
b9_nsat:   equ B9V+10           ; the entries the blank sends (this table's, or the last one's if longer)
b9_psat:   equ B9V+11           ; the last table's
b9_tvc:    equ B9V+12           ; vbl_count at b9_tv's start
b9_ldg:    equ B9V+13           ; 1: the loader has work left
b9_lsp:    equ B9V+14           ; word: the loader's stack
b9_msp:    equ B9V+16           ; word: the main program's meanwhile
b9_lbk:    equ B9V+18           ; the loader's bank at 8000h
b9_da:     equ B9V+19           ; 3: the stream's next place: a word, then A18-A16 (80h: RAM)
b9_zo:     equ B9V+22           ; the stream's last offset (256: 0)
b9_shn:    equ B9V+23           ; word: the pictures shown
b9_bk:     equ B9V+26           ; vbl_count at the first black frame before the range
b9_stp:    equ B9V+27           ; the steps (the arcade's frames) since the range came (1UP's blink, the cycles)
b9_owe:    equ B9V+28           ; the arcade's frames not shown yet (msx/far9.asm bn_loop)
b9_cyn:    equ B9V+29           ; the cycle's step shown (0FFh: none yet)
b9_txs:    equ B9V+30           ; the texts shown (TX_*)
b9_pst:    equ B9V+31           ; the colours shown: 0 the text states', 1 the play's (0FFh none yet)
b9_sb:     equ B9V+32           ; the objects' table built last (its page)
b9_spt:    equ B9V+33           ; the one to show (its page)
b9_cnt:    equ B9V+34           ; the entries of the table before
b9_ox:     equ B9V+35           ; word: an object's x while its pieces go in the table
b9_ep:     equ B9V+37           ; word: the lock box's edges' pieces
b9_bx:     equ B9V+39           ; the lock box's frame in the table being built (0: none)
b9_c3:     equ B9V+40           ; the bottom texts' record in use (its low byte)
b9_cur:    equ B9V+42           ; 4 words: the frame's records of colours by lines: its top, its changes 1, 2 and 3
b9_nxt:    equ B9V+50           ; 4 words: the next picture's
b9_lky:    equ B9V+58           ; 3: the crosshair's lines in the names shown: the table's ST_LY, ST_LB and ST_LC
b9_lrw:    equ B9V+61           ; 5: their rows: the horizontal line's, the lock box's edges' (0FFh: none)
b9_lc0:    equ B9V+66           ; the edges' first column, their cells
b9_tmc:    equ B9V+68           ; word: (r6) 2 x the column of TIME's digits (b9_nas)
B9V_LEN:   equ 70
B9O_AT:    equ BV+160           ; (C5E0h-C7FFh, the MSX2 edition's drawing's) the sprite table's code, past the rules' own
                                ; last bytes (mf_pp, BV+136)
B9_RL:     equ MAPRAM+0800h     ; 82: the names' rows for the next blank: n, then each its row and its 64 bytes' address
B9_PL:     equ MAPRAM+0860h     ; 256: the next picture's palette runs: n, then each R#14, its bytes, the bytes
B9_RG:     equ MAPRAM+0A00h     ; 320: the unpacker's ring (its first 256, a page); once the data is loaded, 5 x 64: the
                                ; names' rows with the crosshair's colour (b9_lin)
B9_LST:    equ MAPRAM+0D00h     ; the loader's stack's top (512 bytes)
B9_NA:     equ ERAM             ; 27 x 64: layer A's names as shown, the line not in them
B9_DR:     equ ERAM+06C0h       ; 27: not 0, the row differs from the V9990's (2-6: its names are B9_RG's)
B9_SH:     equ ERAM+06E0h       ; the values shown: HITS (2), TIME, the score (4), POWER, the percent (2),
B9_SHL:    equ 13               ;   the points (2), 1UP
B9_S0:     equ ERAM+0700h       ; 2 x 512, pages: the objects' tables, the last picture's and the one being built: 125
B9_S1:     equ B9_S0+0200h      ;   entries of 4, then:
ST_N:      equ 500              ;   the entries to send,
ST_LY:     equ 501              ;   the crosshair's horizontal line (our line; 0FFh none),
ST_LB:     equ 502              ;   the lock box's frame (0: none),
ST_LC:     equ 503              ;   the crosshair's column,
ST_GF:     equ 504              ;   the gun's frame
B9_R6:     equ ERAM+0B00h       ; the records of colours by lines (b9_rtb): the next change's line (227: the blank's), R#13,
B9_R7:     equ B9_R6+3+4*2+V9B_C2_N     ;   palette runs as B9_PL's: the bottom texts', twice (the cycle's next step goes
B9_R0:     equ B9_R7+3+4*2+V9B_C2_N     ;   into the one not shown); the text states' top and change,
B9_R1:     equ B9_R0+3
B9_R2:     equ B9_R1+3          ;   the play's top,
B9_R3:     equ B9_R2+3+2+V9B_RB0_N+2+V9B_RB1_N+2+V9B_RB2_N      ;   the range's lower part's colours,
B9_R4:     equ B9_R3+3+2+V9B_C1R_N      ;   the gun's, idle and firing
B9_R5:     equ B9_R4+3+2+V9B_C1GI_N
B9_REND:   equ B9_R5+3+2+V9B_C1GF_N
B9_RX:     equ B9_R7-B9_R6      ; (from one to the other: an XOR, both in a page from its start)
        if (B9_REND > ERAM+0F00h) | (B9V_LEN > 128) | (B9_S0 & 0FFh) | (B9_R6 & 0FFh)
        error "msx/v9k/v9bonus.asm: the round's RAM"
        endif

; --- the data's bases (tools/v9k/bn1/mkv9bonus.py; build/v9k/bonus/v9bonus.inc documents it)
B9T:       equ V9BT_AT          ; the tables, at 8000h with V9BT_BANK there
B9_AH:     equ 4                ; layer A's patterns from number 1024 on (VRAM 08000h: above T's)
B9_LNT:    equ 138              ; the line interrupts: the text states' R#13 (lines 136-142 are the same in both banks);
B9_LNA:    equ 120              ;   the play's: the range's lower colours (9 lines' blanks, from line 114 on),
B9_LNB:    equ 137              ;   R#13, then the gun's colours (15, before line 158),
B9_LNC:    equ 191              ;   the bottom texts' colours (9, before line 200)

b9_go:                          ; (msx/game.asm's restart, the front's mode 3: interrupts off, IM 1, page 0 on the BIOS)
        in a,(0A8h)             ; the black's start (page 0's RAM)
        ld b,a
        or 3
        out (0A8h),a
        ld hl,(B9_T0P0)
        ld a,b
        out (0A8h),a
        ld (b9_t0),hl
        ld a,SND_BANK           ; (hs1) the sound's whole start-up in the black, then the effects as the front's (msx/far3.asm
        call map8               ; x_front): docs/HW_OPL4.md. (Its 95 ms: the text 4 frames after the arcade's.) Under B800h:
        call snd_init           ; the MSX Pico+ rule
        call pcm_front
        ld a,2                  ; (HW61) ISR_RAM's routine is a jump here: the refills' gate (b9_ion) as in the other rounds
        ld (pcm_fr),a
        ld a,SPR_BANK
        call map8
        if $ > 0B800h
        error "msx/v9k/v9bonus.asm: snd_init's call past B7FFh (the MSX Pico+'s SCC window)"
        endif
        call b9_ion             ; the round's interrupt routine
        call b9_tset            ; the V9990: P1's registers, T black, the texts' pens
        call b9_ld0             ; the round's data, loaded in the texts' frames
        ld a,0FFh               ; (a cheat build's F5: msx/far19.asm's cheat keys want a map)
        ld (st_map),a
        call b9_don
b9_tw:  call rt_vbl             ; the text's first character B9_BLK frames after the black's first: rt_type's first VBL
b9tw1:  in a,(0E7h)             ; is the next. (eq1b) The timer's high byte read again until it holds, as msx/v9k/v9boot.asm
        ld h,a                  ; vb_tmr: the count moves between the reads
        in a,(0E6h)
        ld l,a
        in a,(0E7h)
        cp h
        jr nz,b9tw1
        ld de,(b9_t0)
        or a
        sbc hl,de
        ld de,B9_FRT*(B9_BLK-1)-B9_FRT/2
        or a
        sbc hl,de
        jr c,b9_tw
        ld hl,RTX_BONUS
        call b9_type
        call b9_in              ; the range
        jp bn_loop

b9_in:                          ; the range comes as the arcade's (MAME 1176-1181, 657-662): 2 black frames, the score alone
        ld a,(vbl_count)        ; for 2, the range without its texts for 1, then the round's first step with all
        ld (b9_bk),a
        call b9_lda             ; the data loaded to its end
        ld a,V9BT_BANK
        call map8
        call b9_tcl             ; T black again, for the rating (black over black: it may begin at once)
        call b9_mkr
        xor a
        call b9_naf             ; layer A: empty cells and the score
        call b9_shr
        ld hl,B9_NA+2*3
        ld de,score
        call b9_bcd
        call b9_lst
        ld b,1                  ; (eq1b) a whole frame with the display off before the page's names and colours change, as
        call b9_wt              ; msx/v9k/v9text.asm fl_v9fr (T's fill mostly takes it: 18 ms by openMSX)
        ld hl,B9_RL             ; its rows, at once
        call b9_rwr+B9D
        call b9_ce
        di                      ; the text states' colours in bank 0, the others black: the range not seen yet (layer B on
        ld a,13                 ; one of them)
        out (V9B_SEL),a
        ld a,0+V9B_R13P
        out (V9B_REG),a
        ld a,14
        out (V9B_SEL),a
        xor a
        out (V9B_REG),a
        ld hl,B9T+V9B_PT
        ld bc,48*256+V9B_PAL
        otir
        ld b,144
b9in1:  xor a
        out (V9B_PAL),a
        djnz b9in1
        ei
        ld b,2
        call b9_wt
        ld a,(vbl_count)        ; (a text ended early, by the attack: the data may have come later; the screens' frames
        sub 2                   ; from this one on all the same)
        ld (b9_bk),a
        call b9_don             ; (the score alone)
        ld b,3
        call b9_wt
        ld hl,B9_PL             ; the range with the next frame: banks 1-3, the line interrupt on
        ld (hl),1
        inc hl
        ld (hl),64
        inc hl
        ld (hl),144
        inc hl
        ex de,hl
        ld hl,B9T+V9B_PT+48
        ld bc,144
        ldir
        xor a
        ld (b9_pst),a
        ld (B9_RL),a
        call b9_ptr
        di
        ld a,4                  ; (a line interrupt before the next VI, which arms line 227's: nothing)
        ld (b9_hn),a
        ld a,2
        out (V9B_INT),a
        ld a,9
        out (V9B_SEL),a
        ld a,3
        out (V9B_REG),a
        ld a,1
        ld (b9_ras),a
        ld (b9_rdy),a
        ei
        ld b,4
        call b9_wt
        call bn_init            ; the round's first step and its picture
        ld a,0FFh
        ld (bn_acc),a           ; (a step the next frame: bn_loop's accumulator)
        call b9_nas
        call bn_step
        jp bn_pic
b9_wt:                          ; until frame B after the first black one
        ld a,(b9_bk)
        ld c,a
        ld a,(vbl_count)
        sub c
        cp b
        ret nc
        push bc
        call b9_tv
        pop bc
        jr b9_wt

b9_type:                        ; HL -> RTX_BONUS's word: its text typed on T, then black (the display off)
        push hl
        ld a,(sh_8)
        ld (rt_8000),a
        ld a,RTX_BANK
        call map8
        ld a,2                  ; (as the other rounds' texts: msx/rtext.asm x_rt_stage)
        ld (rt_base),a
        pop hl
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        call rt_type
        call rt_vbl             ; (its last frame shown)
        call b9_doff
        ld a,(rt_8000)
        jp map8
bn_type:   equ b9_type

b9_black:                       ; (bn_over) the range gone. (eq1b) As round 1's end: the display off with the VI itself (b9_vi), then
        ld a,3                  ; a whole frame, the range's lines and colours kept, before a register, a name or a pen changes
        ld (b9_ras),a           ; (docs/HW_V9990.md rule 4: nobody knows when the chip takes the display bit); then T black for
        call bn_vbl             ; the rating (two black frames; MAME: one, 3844)
        call bn_vbl
        call b9_tnm
        jp b9_don
b9_off:                         ; (bn_next: a cheat build's F5 from the range too) no more work for the V9990's frames
        di
        xor a
        ld (b9_ras),a
        ld (b9_rdy),a
        ei
        jp b9_doff

b9_tv:                          ; a text's frame (msx/rtext.asm rt_vbl): the loader until the next VBL
        ld a,(vbl_count)
        ld (b9_tvc),a
        ld a,(b9_ldg)
        or a
        jr z,b9tv1
        push ix
        ex af,af'
        push af
        ex af,af'
        ld a,(sh_8)
        push af
        ld a,(b9_lbk)
        call map8
        call b9_rs+B9D
        pop af
        call map8
        ex af,af'
        pop af
        ex af,af'
        pop ix
b9tv1:  ld hl,b9_tvc
b9tv2:  ld a,(vbl_count)
        cp (hl)
        jr z,b9tv2
        ret

; --- the loader (bn1's blob: b9_ltab's parts), a second thread with its own stack: b9_tv gives it the texts' frames
b9_ld0: ld hl,b9_ldr            ; ready to start (b9_rs takes AF', IX, DE, BC and its address from its stack)
        ld (B9_LST-2),hl
        ld hl,B9_LST-10
        ld (b9_lsp),hl
        ld a,1
        ld (b9_ldg),a
        ret
b9_lda: ld a,(b9_ldg)           ; its work to the end
        or a
        ret z
        call b9_tv
        jr b9_lda
b9_ldr: ld hl,v9b_zt            ; bn1's streams: the part (0 layer B's patterns, 1 layer A's, 2 the sprites'; 0FFh: no
b9lr1:  ld a,(hl)               ; more), its place in the part, its length, its bank, its address
        cp 0FFh
        jr z,b9lr2
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        inc hl
        inc hl
        ld c,4                  ; the part's base: 40000h, 08000h (B9_AH), 30000h
        or a
        jr z,b9lr3
        ld c,3
        dec a
        jr nz,b9lr3
        ld c,a
        set 7,d
b9lr3:  ld (b9_da),de
        ld a,c
        ld (b9_da+2),a
        ld a,(hl)
        ld (b9_lbk),a
        inc hl
        push hl
        call map8
        pop hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push hl
        ex de,hl
        call b9_unz+B9D
        pop hl
        jr b9lr1
b9lr2:  ld a,V9B3_BANK          ; layer B's names, raw: 27 rows (7E000h, 128 bytes a row)
        ld (b9_lbk),a
        call map8
        ld hl,V9B3_AT+V9B_NB
        ld de,0E000h
        ld b,27
b9lr4:  push bc
        ld a,7
        di
        call b9_wadr
        ei
        ld bc,64*256+V9B_VRAM
        otir
        ex de,hl
        ld bc,128
        add hl,bc
        ex de,hl
        push hl
        call b9_yl+B9D
        pop hl
        pop bc
        djnz b9lr4
        xor a
        ld (b9_ldg),a           ; done: the main program's turn for good
        jp b9_yn+B9D
        include "v9bonus_z.inc"

bn_vbl:    equ b9_tv
; --- the V9990's set-up for a text: the display off, P1's registers, T black, its names, the pens
b9_tset:
        call b9_tnm
        ld a,3                  ; no sprite: every entry below the picture (msx/v9k/v9rset.asm sat_hide)
        ld de,0FE00h
        di
        call b9_wadr
        ei
        ld b,125
b9t3:   ld a,0E0h
        out (V9B_VRAM),a
        xor a
        out (V9B_VRAM),a
        out (V9B_VRAM),a
        ld a,010h
        out (V9B_VRAM),a
        djnz b9t3
b9_tcl: call b9_ce              ; T: LMMV pixel 1 on layer A's lines 16-231
        ld hl,b9_tblk
        call b9_cmd
        jp b9_ce
b9_tnm:                         ; the display off, the registers, T's names and pens
        call b9_doff
        di
        xor a                   ; (no colours by lines)
        ld (b9_ras),a
        ld (b9_rdy),a
        ld a,6
        out (V9B_SEL),a
        ld hl,b9_regs
        ld bc,23*256+V9B_REG
        otir
        ei
        ld hl,64                ; its names: rows 0-26, columns 0-31 (7C000h, 128 bytes a row)
        ld de,0C000h
        ld b,27
b9t1:   push bc
        ld a,7
        di
        call b9_wadr
        ei
        ld b,32
b9t2:   ld a,l
        out (V9B_VRAM),a
        ld a,h
        out (V9B_VRAM),a
        inc hl
        djnz b9t2
        ex de,hl
        ld bc,128
        add hl,bc
        ex de,hl
        pop bc
        djnz b9t1
        di                      ; the pens: entry 0 (the backdrop) and 1 black, 13 red, 14 white
        ld a,14
        out (V9B_SEL),a
        xor a
        out (V9B_REG),a
        ld hl,b9_tpal
        ld bc,48*256+V9B_PAL
        otir
        ei
        ret

b9_don: ld a,082h               ; the display on
        jr b9_r8
b9_doff:
        ld a,002h
b9_r8:  ld b,a
        ld a,i
        di
        push af
        ld a,8
        out (V9B_SEL),a
        ld a,b
        out (V9B_REG),a
        pop af
        ret po
        ei
        ret

b9_wadr:                        ; (interrupts off) the VRAM write address A (A18-A16), DE
        push af
        xor a
        out (V9B_SEL),a
        ld a,e
        out (V9B_REG),a
        ld a,d
        out (V9B_REG),a
        pop af
        out (V9B_REG),a
        ret

b9_ce:  ld de,0                 ; no command running (65,536 polls at most)
b9ce1:  in a,(V9B_STAT)
        rrca
        ret nc
        dec de
        ld a,d
        or e
        jr nz,b9ce1
        ret
b9_cmd:                         ; HL -> R#32-R#52 (21 bytes), no command running
        ld a,i
        di
        push af
        ld a,32
        out (V9B_SEL),a
        ld bc,21*256+V9B_REG
        otir
        pop af
        ret po
        ei
        ret
b9_tblk:   dw 0,0, 0,16, 256,216        ; SX, SY, DX, DY, NX, NY
        db 0, 0Ch               ; ARG, LOP (the source)
        dw 000FFh, 01111h, 0    ; WM (HV1: layer A's half alone), FC (pixel 1), BC
        db 20h                  ; LMMV
b9_regs:   db 05h, 0, 02h, 1    ; R#6-R#9: P1 (512 wide, 4 bits), NTSC, the display off, the frame's interrupt on
        db 0, 0, 0, 0           ; R#10-R#13: no line, both layers' palettes bank 0
        db 0, 0, 0              ; R#14-R#16: the backdrop entry 0
        db 0, 0, 0, 0, 0, 0, 0, 0       ; R#17-R#24: the scrolls 0
        db 0Ch, 0, 0, 0         ; R#25: the sprites' patterns; R#26-R#28 as msx/v9k/v9rset.asm rg_p1
        if $-b9_regs-23
        error "msx/v9k/v9bonus.asm: b9_regs is not R#6-R#28"
        endif
b9_tpal:   ds 13*3, 0
        db 28,2,7, 28,28,28, 0,0,0      ; the arcade's red and white (msx/v9k/v9text.asm fl_prw)

; --- the interrupts
b9_ion:                         ; IM 2, the routine in RAM (B9R_AT, entered from ISR_RAM), both chips' interrupts on
        di
        ld hl,b9r_rom
        ld de,B9R_AT
        ld bc,B9R_LEN
        ldir
        ld hl,b9o_rom
        ld de,B9O_AT
        ld bc,B9O_LEN
        ldir
        ld hl,IM2_TAB
        ld de,IM2_TAB+1
        ld bc,256
        ld (hl),IM2_VEC
        ldir
        ld a,0C3h
        ld (ISR_RAM),a
        ld hl,B9R_AT
        ld (ISR_RAM+1),hl
        ld hl,b9_gt             ; (HW61) V9_GATE's own bytes there: msx/sound.asm rfi_on, for the refill at the music tick's end (sr_end)
        ld de,V9_GATE
        ld bc,b9i1-b9_gt
        ldir
        ld a,IM2_TAB/256
        ld i,a
        im 2
        ld hl,b9_rdy            ; (the state but b9_t0)
        ld de,b9_rdy+1
        ld bc,B9V+B9V_LEN-1-b9_rdy-1
        ld (hl),0
        ldir
        ld a,1
        ld (isr_own),a
        ld a,FR_R19S            ; the V9958's: R#19 the effects' last refill (msx/sound.asm pcm_schf), R#0 its own
        out (VDP_CTRL),a        ; with IE1 (TEXT1: the boot's message)
        ld a,080h+19
        out (VDP_CTRL),a
        ld a,(RG0SAV)
        or 010h
        out (VDP_CTRL),a
        ld a,080h+0
        out (VDP_CTRL),a
        ld a,7                  ; the V9990's: its frame
        out (V9B_INT),a
        ld a,9
        out (V9B_SEL),a
        ld a,1
        out (V9B_REG),a
        ei
        ret

; The routines run from RAM at B9R_AT: a label L of them is L+B9D there.
b9r_rom:
B9D:       equ B9R_AT-b9r_rom
b9_isr:                         ; the interrupt routine: the V9990's line and frame first; else the V9958's line (the
        push af                 ; effects' refill) or frame (the effects, the music), as the front's (msx/far15.asm
        in a,(V9B_INT)          ; fisr_rom)
        and 3
        jr z,b9i1
b9i0:   push bc
        push de
        push hl
        call b9_v9+B9D
        pop hl
        pop de
        pop bc
        pop af
        ei
        reti
b9_gt:                          ; ISR_RAM's routine while a V9958 refill runs with the interrupts on (msx/v9k/v9boot.asm
        push af                 ; v9_gate's way): the V9990's line interrupt served, so the colours by lines keep their lines;
        in a,(V9B_INT)          ; any other back with the interrupts off, still pending: it comes again after the refill ((HW61)
        and 2                   ; its frame's too: the whole blank's work ran inside the refill). b9_ion copies it to V9_GATE as well
        jp nz,b9i0+B9D
        pop af
        reti
b9i1:   push bc
        push de
        push hl
        push ix                 ; (the refill and the music may leave IX changed; the round's code holds a slot in it)
        ld a,1
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a        ; R#15 = 1
        in a,(VDP_CTRL)         ; S#1 (the read acknowledges FH)
        ld c,a
        ld b,S1_GAP
b9i2:   djnz b9i2
        xor a
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a        ; R#15 = 0
        rrc c
        jr nc,b9i3
        call b9_gon+B9D
        call pcm_fline
        call b9_gof+B9D
        jr b9i9
b9i3:   in a,(VDP_CTRL)         ; S#0: acknowledges VBLANK
        rlca
        jr nc,b9i9
        ld hl,b9_nv             ; (msx/far15.asm FZ1) the V9990's frame not seen for 3 of the V9958's: its work here, so
        inc (hl)                ; that the round goes on should a VI stop coming
        ld a,(hl)
        cp 3
        jr c,b9i5
        dec (hl)                ; ((eq1b) at each V9958 frame from the third on till a VI comes, as msx/far15.asm: the count
        call b9_vi+B9D          ; went back to 0 here, and the round went on at a third of its speed)
b9i5:   call b9_gon+B9D
        call pcm_vbl_go
        call b9_gof+B9D
        ld hl,b9_busy           ; amid the blank's work: the music at its end
        bit 0,(hl)
        jr z,b9i4
        set 7,(hl)
        jr b9i9
b9i4:   call snd_isr
b9i9:   pop ix
        pop hl
        pop de
        pop bc
        pop af
        ei
        reti
b9_gon: ld hl,b9_gt+B9D
        ld (ISR_RAM+1),hl
        ei
        ret
b9_gof: di
        ld hl,B9R_AT
        ld (ISR_RAM+1),hl
        ret

; (eq1b) The palette as round 1 writes it (msx/v9k/v9r.asm v9_irq, docs/HW_V9990.md rule 7): the VI arms the line interrupt for
; line 227, whose routine writes the top's entries, then a new picture's, VR asked first and the interrupts off, by line 237 at
; the latest; then the changes amid the picture. Until test ROM 59 the turbo R's system timer said when: its two bytes were read
; one after the other, and one frame in ten the writes began too early, in the bottom border.
b9_v9:                          ; (interrupts off) the V9990's: HI, the frame's next change of colours
        in a,(V9B_INT)
        ld b,a
        bit 1,b
        jr z,b9v1
        ld a,2
        out (V9B_INT),a
        ld a,(b9_ras)
        or a
        jr z,b9v1
        push bc
        call b9_hir+B9D
        pop bc
b9v1:   bit 0,b
        ret z
        ld a,1                  ; VI: the picture's end (the bottom border)
        out (V9B_INT),a
        xor a
        ld (b9_nv),a
b9_vi:  xor a                   ; (its work; from b9i3 too)
        ld (b9_hn),a
        ld hl,vbl_count
        inc (hl)
        ld a,(b9_ras)
        or a
        ret z                   ; (a text: no more; b9_rdy is 0 there too)
        ld a,1                  ; the blank's work, the interrupts on (the V9958's refills keep their lines) but in each
        ld (b9_busy),a          ; register run
        ld a,(b9_rdy)
        or a
        jr z,b9v6
        ld hl,b9_nxt            ; (the new picture's colours by lines)
        ld de,b9_cur
        ld bc,8
        ldir
b9v6:   ld hl,(b9_cur)          ; the top's bank; the next line interrupt: the palette's
        ld b,0+B9_LNP
        call b9_rgl+B9D
        ld a,(b9_ras)           ; (b9_black) the display off from the frame that begins here on
        rra
        rra
        jr nc,b9v8
        ld a,8
        out (V9B_SEL),a
        ld a,2
        out (V9B_REG),a
b9v8:   ei
        ld a,(b9_rdy)
        or a
        jr z,b9v5
        ld a,(b9_nsat)          ; the sprite table (3FE00h), the entries in use or just left
        or a
        jr z,b9v3
        di
        ld a,3
        ld de,0FE00h
        call b9_wad+B9D
        ei
        ld a,(b9_spt)
        ld h,a
        ld l,0
        ld c,V9B_VRAM
        ld a,(b9_nsat)
        cp 64
        jr c,b9v2
        ld b,0                  ; (64 entries: 256 bytes)
        otir
        sub 64
b9v2:   add a,a
        add a,a
        jr z,b9v3
        ld b,a
        otir
b9v3:   ld hl,B9_RL
        call b9_rwr+B9D         ; the names' rows
b9v5:   ld bc,0840h             ; line 227's interrupt waited for (its palette goes with this picture), while the frame's
b9p1:   ei                      ; blank lasts (VR 1; 2,112 turns at most). (EI in each turn: b9_gt leaves the interrupts off
        ld a,(b9_hn)            ; when a V9958 interrupt comes amid a refill)
        or a
        jr nz,b9p3
        bit 3,b                 ; (VR asked only after the first 64 turns, some 3 lines: whether the chip raises it with the
        jr nz,b9p5              ; VI's flag or later in the line is not known, round 1 asks it at line 227 alone, and a 0 read
        in a,(V9B_STAT)         ; there sent a frame without a new picture its palette at once, in the bottom border)
        and 40h
        jr z,b9p4
b9p5:   dec bc
        ld a,b
        or c
        jr nz,b9p1
b9p4:   di                      ; none came (a VI served past line 227, or by the V9958's frames): now, an entry in each
        ld a,(b9_hn)            ; line's blank (unless it came between the two tests)
        or a
        call z,b9_hir+B9D
b9p3:   di
        ld hl,b9_busy
        ld a,(hl)
        ld (hl),0
        rla
        call c,snd_isr          ; the music a V9958 frame left meanwhile
        ld a,(b9_rdy)
        or a
        ret z
b9v7:   xor a                   ; (the new picture on the screen from here: tools/v9k/bn2/bnrun.tcl counts them)
        ld (b9_rdy),a
        ld hl,(b9_shn)
        inc hl
        ld (b9_shn),hl
        ret

b9_rwr:                         ; HL -> rows (B9_RL's form): each row's 64 bytes to layer A's names (7C000h, 128 a row)
        ld b,(hl)
        inc hl
        ld a,b
        or a
        ret z
b9w1:   push bc
        ld a,(hl)
        inc hl
        ld c,(hl)
        inc hl
        ld b,(hl)
        inc hl
        push hl
        ld h,b
        ld l,c
        ld e,0
        srl a
        rr e
        or 0C0h
        ld d,a
        ld a,7
        di
        call b9_wad+B9D
        ei
        ld bc,64*256+V9B_VRAM   ; (line 227's interrupt may come amid them: it does not touch P#0 or its address)
        otir
        pop hl
        pop bc
        djnz b9w1
        ret

b9_hir:                         ; (interrupts off) the frame's next line interrupt: 0 the blank's palette, 1-3 the changes amid
        ld hl,b9_hn             ; the picture
        ld a,(hl)
        cp 4                    ; (a fifth: none)
        ret nc
        inc (hl)
        add a,a
        ld e,a
        ld d,0
        ld hl,b9_cur
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        call b9_reg+B9D
        ld a,e
        or a
        jr nz,b9_chr
        call b9_pal+B9D         ; line 227: the top's entries, then the new picture's
        ld a,(b9_rdy)
        or a
        ret z
        ld hl,B9_PL
b9_pal: in a,(V9B_STAT)         ; VR 0 (an interrupt so late that a picture is drawn again): an entry in each line's blank
        and 40h
        jr z,b9_chr
        ld b,(hl)               ; HL -> palette runs: their count, then each R#14, its bytes, the bytes
        inc hl
        ld a,b
        or a
        ret z
b9p2:   push bc
        ld a,14
        out (V9B_SEL),a
        ld a,(hl)
        out (V9B_REG),a
        inc hl
        ld b,(hl)
        inc hl
        ld c,V9B_PAL
        otir
        pop bc
        djnz b9p2
        ret

b9_reg: ld b,(hl)               ; (interrupts off) HL -> a record: its next change's line to R#10 (R#11 0), its banks to R#13
b9_rgl: ld a,10                 ; (B = another line)
        out (V9B_SEL),a
        ld a,b
        out (V9B_REG),a
        xor a
        out (V9B_REG),a
        inc hl
        ld a,13
        out (V9B_SEL),a
        ld a,(hl)
        out (V9B_REG),a
        inc hl
        ret
b9_chr: ld b,(hl)               ; HL -> palette runs, as b9p2's: an entry in each line's blank (msx/v9k/v9r.asm bandw: a palette
        inc hl                  ; write while the V9990 draws shows as a dot)
        ld a,b
        or a
        ret z
b9c1:   push bc
        ld a,14
        out (V9B_SEL),a
        ld a,(hl)
        inc hl
        out (V9B_REG),a
        ld d,(hl)               ; D = the run's bytes left
        inc hl
        ld c,V9B_PAL
b9c2:   ld a,d
        sub 3
        ld d,a
        ld e,64
        ld b,e
b9c3:   in a,(V9B_STAT)         ; HR 0: the line's picture
        and 20h
        jr z,b9c4
        dec e
        jr nz,b9c3
b9c4:   in a,(V9B_STAT)         ; HR 1: its end
        and 20h
        jr nz,b9c5
        djnz b9c4
        pop bc                  ; (a wait past its cap: the rest left for this picture)
        ret
b9c5:   ld a,3                  ; past the right border
b9c6:   dec a
        jr nz,b9c6
        outi
        outi
        outi
        ld a,d
        or a
        jr nz,b9c2
        pop bc
        djnz b9c1
        ret

b9_wad:                         ; (interrupts off) the VRAM write address A (A18-A16), DE
        push af
        xor a
        out (V9B_SEL),a
        ld a,e
        out (V9B_REG),a
        ld a,d
        out (V9B_REG),a
        pop af
        out (V9B_REG),a
        ret

; The unpacker (msx/v9k/v9unz.asm's way): HL -> a ZX0 stream (version 2, tools/zx0.py's "standard" form, offsets of at most
; 256) in the bank at 8000h, its plain bytes to b9_da through a ring of 256, by pages; after each page the main program's
; turn when its frame has come (b9_yl). AF, BC, DE, HL, AF' spent.
b9_unz:
        ld de,B9_RG             ; E: the ring's next place
        ld a,1
        ld (b9_zo),a
        ld a,080h
        ex af,af'               ; the bit buffer: empty
zb_lit: call zb_eli+B9D         ; literals: BC of them; B its low byte (0: 256), C the 256s it begins plus 1
        ld a,c
        dec bc
        inc b
        ld c,b
        ld b,a
zb_l1:  ld a,(hl)
        ld (de),a
        inc hl
        inc e
        call z,b9_fp+B9D
        djnz zb_l1
        dec c
        jr nz,zb_l1
        ex af,af'               ; after literals: 0 a copy from the last offset, 1 from a new one
        add a,a
        call z,zb_rl+B9D
        jr c,zb_new
        ex af,af'
        call zb_eli+B9D         ; BC = its length
zb_cp:  push hl                 ; a copy of BC bytes from the last offset back, from the ring (B, C as above)
        ld a,c
        dec bc
        inc b
        ld c,b
        ld b,a
        ld a,(b9_zo)
        ld l,a
        ld a,e
        sub l
        ld l,a
        ld h,d
zb_c1:  ld a,(hl)
        ld (de),a
        inc l
        inc e
        call z,b9_fp+B9D
        djnz zb_c1
        dec c
        jr nz,zb_c1
        pop hl
        ex af,af'               ; after a copy: 0 literals, 1 a copy from a new offset
        add a,a
        call z,zb_rl+B9D
        jr c,zb_new
        ex af,af'
        jr zb_lit
zb_new: ld bc,1                 ; (the bit buffer in A) the offset's high part + 1, its data bits inverted
zb_m1:  add a,a
        call z,zb_rl+B9D
        jr c,zb_m2
        add a,a
        call z,zb_rl+B9D
        ccf
        rl c
        rl b
        jr zb_m1
zb_m2:  ex af,af'
        dec b
        jr z,zb_end             ; (256: the stream's end)
        ld a,c
        and 1
        rrca
        ld c,a                  ; (v x 128) & 255: v 1 or 2
        ld a,(hl)               ; the low byte: (127 - (offset - 1) % 128) x 2 + the length's first bit
        inc hl
        srl a
        push af
        ld b,a
        ld a,c
        sub b
        ld (b9_zo),a            ; the offset's low byte (256: 0)
        pop af
        ld bc,1
        jr c,zb_n2              ; (that bit 1: the length - 1 is 1)
        ex af,af'
        add a,a
        call z,zb_rl+B9D
        rl c
        rl b
        call zb_e1+B9D
zb_n2:  inc bc                  ; BC = the length
        jr zb_cp
zb_end: ld a,e                  ; what the ring still holds
        or a
        ret z
        ld b,a
        jr b9_fl
zb_eli: ld bc,1                 ; BC = an interlaced Elias gamma value (zb_e1: the bit buffer in A, BC the value so far)
        ex af,af'
zb_e1:  add a,a
        call z,zb_rl+B9D
        jr c,zb_e2
        add a,a
        call z,zb_rl+B9D
        rl c
        rl b
        jr zb_e1
zb_e2:  ex af,af'
        ret
zb_rl:  ld a,(hl)               ; (the marker left A, the carry its bit) A = the next byte shifted up, the marker in bit
        inc hl                  ; 0, the carry its top bit
        rla
        ret
b9_fp:  push bc                 ; the ring's page full: to its place, the registers kept (E 0)
        push de
        push hl
        ld b,0
        call b9_fl+B9D
        pop hl
        pop de
        pop bc
        ret
b9_fl:  ld hl,B9_RG             ; B bytes (0: 256) from the ring's start to b9_da
        ld de,(b9_da)
        ld a,(b9_da+2)
        rla
        jr c,b9f2
        rra
        di
        call b9_wad+B9D
        ei
        push bc
        ld c,V9B_VRAM
        otir
        pop bc
        ld hl,b9_da             ; (the address on: 19 bits)
        ld a,b
        or a
        jr z,b9f1
        add a,(hl)
        ld (hl),a
        jr nc,b9_yl
b9f1:   inc hl
        inc (hl)
        jr nz,b9_yl
        inc hl
        inc (hl)
        jr b9_yl
b9f2:   ld c,b                  ; (RAM)
        ld b,0
        ld a,c
        or a
        jr nz,b9f3
        inc b
b9f3:   ldir
        ld (b9_da),de
b9_yl:  ld a,(vbl_count)        ; the main program's frame come: its turn (AF, HL spent, the rest kept)
        ld hl,b9_tvc
        cp (hl)
        ret z
b9_yn:  push bc
        push de
        push ix
        ex af,af'
        push af
        ex af,af'
        ld (b9_lsp),sp
        ld sp,(b9_msp)
        ret
b9_rs:                          ; the loader's turn, from where it left
        ld (b9_msp),sp
        ld sp,(b9_lsp)
        ex af,af'
        pop af
        ex af,af'
        pop ix
        pop de
        pop bc
        ret
B9R_LEN:   equ $-b9r_rom
        if b9i1-b9_gt != V9_ILH-V9_GATE
        error "msx/v9k/v9bonus.asm: b9_gt is not of v9_gate's length"
        endif
        if B9R_AT+B9R_LEN > B9V
        error "msx/v9k/v9bonus.asm: the RAM routines past B9V"
        endif

; --- a picture of the state the steps left (msx/far9.asm bn_loop): the texts and the values as they are now, the crosshair
; and the objects as the step before had them: the arcade's sprites come from its buffer, a frame after its text layer.
; Made in RAM while the last one shows; the blank sends it (b9_vi).
bn_pic:
        push ix
        ld a,(sh_8)
        push af
        ld a,V9BT_BANK
        call map8
        call b9_tex
        call b9_val
        call B9O_AT
        call b9_lin
        call b9_lst
        call b9_col
        pop af
        call map8
        pop ix
        ld a,1
        ld (b9_rdy),a
bnp9:   ret

b9_naf:                         ; layer A's names: every cell pattern A, every row to send
        ld hl,B9_NA
        ld bc,0+27*32
        ld e,a
bna1:   ld (hl),e
        inc hl
        ld (hl),0+B9_AH
        inc hl
        dec bc
        ld a,b
        or c
        jr nz,bna1
bna2:   ld hl,B9_DR
        ld b,27
bna3:   ld (hl),1
        inc hl
        djnz bna3
        ret
b9_nas:                         ; layer A's names: the round's static screen (V9B_NA), no text, no value shown yet
        ld hl,B9T+V9B_NA
        ld de,B9_NA
        ld bc,27*32
bns1:   ld a,(hl)
        inc hl
        ld (de),a
        inc de
        ld a,0+B9_AH
        ld (de),a
        inc de
        dec bc
        ld a,b
        or c
        jr nz,bns1
        ld hl,2*27              ; (r6) TIME: with a maximum of 60 from the first range (all hit there) this one can end at 80, and
        ld a,(bn_max)           ; POWER's bar takes ten cells then, columns 13-22 (MAME, tools/v9k/r6/max80.lua): the arcade has TIME
        cp B9_MXT               ; on the row above, here it is on the bar's. So TIME stands a column to the right from the round's start
        jr c,bns1a
        ld hl,B9_NA+25*64+2*26+1        ; its label, columns 22-26, to 23-27
        ld de,B9_NA+25*64+2*27+1
        ld bc,2*5
        lddr
        xor a                   ; column 22: the empty cell
        ld (B9_NA+25*64+2*22),a
        ld hl,2*28
bns1a:  ld (b9_tmc),hl
        call bna2
b9_shr: ld hl,B9_SH             ; (the values' shadows: none)
        ld b,0+B9_SHL
bns2:   ld (hl),0FFh
        inc hl
        djnz bns2
        xor a
        ld (b9_txs),a
        ld (b9_stp),a
        ld (b9_owe),a
        ld (b9_cnt),a
        dec a
        ld hl,b9_lky            ; (no line shown)
        ld b,8
bns3:   ld (hl),a
        inc hl
        djnz bns3
        ld a,0+B9_S0/256
        ld (b9_sb),a
        inc a
        ld h,a
        ld l,0+ST_N-256         ; (nothing built yet)
        xor a
        ld (hl),a
        inc hl
        ld (hl),0FFh
        ld b,3
bns4:   inc hl
        ld (hl),a
        djnz bns4
        ret

b9_rw:                          ; A = a row -> DE = its names in RAM, marked to send (AF, DE spent)
        push hl
        ld e,a
        ld d,0
        ld hl,B9_DR
        add hl,de
        ld (hl),1
        ld h,e
        ld l,0
        srl h
        rr l
        srl h
        rr l                    ; HL = row x 64
        ld de,B9_NA
        add hl,de
        ex de,hl
        pop hl
        ret

; --- the texts: those of bn_txt that came or went (V9B_X...: row, column, count, names)
b9_tex:
        ld a,(bn_txt)
        ld c,a
        rla                     ; (TARGET: from the shooting's fourth step on)
        jr nc,tx0
        ld hl,(bn_k)
        ld a,h
        or a
        jr nz,tx0
        ld a,l
        cp 4
        jr nc,tx0
        res 7,c
tx0:    ld a,c
        ld hl,b9_txs
        xor (hl)
        ld (hl),c
        ret z
        ld d,a                  ; D = the changed ones, C = the ones to show
        ld hl,b9_ttb
        ld b,9                  ; (the ninth: TARGET's line's end, with the fifth)
        bit 4,d
        ld e,0
        jr z,tx1
        inc e                   ; E bit 0: the ninth changed
tx1:    ld a,b
        dec a
        jr nz,tx2
        ld d,e
        ld a,(bn_txt)
        rlca
        rlca
        rlca
        rlca
        ld c,a                  ; (bit 4 in bit 0)
tx2:    rr c
        sbc a,a                 ; 0FFh to show, 0 to hide
        rr d
        jr nc,tx4
        push bc
        push de
        push hl
        ld c,a
        ld e,(hl)
        inc hl
        ld h,(hl)
        ld l,e
        ld a,(hl)               ; the text's row
        inc hl
        call b9_rw
        ld a,(hl)
        inc hl
        add a,a
        add a,e
        ld e,a
        ld b,(hl)
        inc hl
tx3:    ld a,(hl)
        inc hl
        and c
        ld (de),a
        inc e
        ld a,0+B9_AH
        ld (de),a
        inc de
        djnz tx3
        pop hl
        pop de
        pop bc
tx4:    inc hl
        inc hl
        djnz tx1
        ret
b9_ttb:                         ; by TX_* bit
        dw B9T+V9B_XPLAY, B9T+V9B_XREAD, B9T+V9B_XGO, B9T+V9B_XOVER, B9T+V9B_XTGT, B9T+V9B_XPTS, B9T+V9B_XPERF
        dw B9T+V9B_XTGTH, B9T+V9B_XPCT

; --- the values, as they differ from the ones shown
b9_val:
        ld a,(bn_hon)           ; HITS: its two big digits (rows 14-15, columns 3-4); off: their cells empty
        or a
        ld bc,0FEFEh
        jr z,za1
        ld bc,(bn_hit)          ; C the tens, B the units
za1:    ld hl,(B9_SH)
        or a
        sbc hl,bc
        jr z,za2
        ld (B9_SH),bc
        ld a,15
        call b9_rw
        ld a,14
        call b9_rw
        ld hl,2*3
        add hl,de
        ld de,B9_AH*256+V9B_BIG0
        ld a,c
        push bc
        call b9_big
        pop bc
        ld a,b
        call b9_big
za2:    ld a,(bn_t)             ; TIME (row 25, columns 27-28, (r6) or 28-29: b9_nas)
        bit 7,a
        jr z,za3
        xor a
za3:    ld hl,B9_SH+2
        cp (hl)
        jr z,za5
        ld (hl),a
        ld b,a
        ld a,25
        call b9_rw
        ld hl,(b9_tmc)
        add hl,de
        ld a,b
        ld b,0+V9B_DIG5-1
za4:    inc b
        sub 10
        jr nc,za4
        ld (hl),b
        inc hl
        inc hl
        add a,0+V9B_DIG5+10
        ld (hl),a
za5:    ld hl,score             ; the score (row 0, columns 3-10), the record with it (columns 13-20)
        ld de,B9_SH+3
        ld b,4
za6:    ld a,(de)
        cp (hl)
        jr nz,za7
        inc hl
        inc de
        djnz za6
        jr za9
za7:    ld hl,score
        ld de,B9_SH+3
        ld bc,4
        ldir
        xor a
        call b9_rw
        ld hl,B9_NA+2*3
        ld de,score
        call b9_bcd
        ld de,score             ; HI: 50,000, or the score past it (msx/v9k/v9hud.asm's)
        ld a,(de)
        or a
        jr nz,za8
        ld a,(score+1)
        cp 5
        jr nc,za8
        ld de,b9_hi
za8:    ld hl,B9_NA+2*13
        call b9_bcd
za9:    ld hl,B9_SH+7           ; POWER: the maximum / 8 cells from column 13 (row 25), 0-8 points each; drawn when the
        ld a,(bn_en)            ; energy changes, not with the maximum (the arcade's: 7 cells at 60, MAME 3684)
        cp (hl)
        jr z,zj4
        ld (hl),a
        ld c,a
        ld a,(bn_max)
        rrca
        rrca
        rrca
        and 1Fh
        ld b,a
        ld a,25
        call b9_rw
        ld hl,2*13
        add hl,de
zj2:    ld a,c
        sub 8
        jr nc,zj3
        ld a,c                  ; (the last points: 0-7, then none)
        ld c,0
        jr zj3a
zj3:    ld c,a
        ld a,8
zj3a:   add a,0+V9B_BAR
        ld (hl),a
        inc hl
        inc hl
        djnz zj2
zj4:    ld hl,(bn_pce)          ; the percent (rows 8-9, columns 15-17) with TARGET's line
        ld a,(bn_txt)
        ld c,a
        bit 4,c
        jr nz,zj5
        ld hl,0FFFFh
zj5:    ld de,(B9_SH+8)
        or a
        sbc hl,de
        jr z,zj8
        add hl,de
        ld (B9_SH+8),hl
        push bc
        ld a,9
        call b9_rw
        ld a,8
        call b9_rw
        ex de,hl                ; DE = the percent, HL -> row 8
        ld bc,2*15
        add hl,bc
        ld b,d                  ; B = the hundreds, C = the two digits
        ld c,e
        ld de,B9_AH*256+V9B_BIG2
        ld a,b
        or a
        jr z,zj6
        inc a
        jr nz,zj7
zj6:    ld a,0FEh               ; (no hundred, or no percent shown: blank)
zj7:    cp 0FEh
        jr z,zj7a
        dec a
zj7a:   push bc
        call b9_big
        pop bc
        ld a,b
        inc a
        ld a,0FEh
        jr z,zj7b
        ld a,c
        rrca
        rrca
        rrca
        rrca
        and 0Fh
zj7b:   push bc
        call b9_big
        pop bc
        ld a,b
        inc a
        ld a,0FEh
        jr z,zj7c
        ld a,c
        and 0Fh
zj7c:   call b9_big
        pop bc
zj8:    ld hl,(bn_pts)          ; the points (row 15, columns 20-24) with BONUS POINTS =, from the sub-state 2.4 on
        bit 5,c
        jr z,zj8a
        ld a,(bn_sub)
        cp 4
        jr c,zj8a
        cp 6
        jr nz,zj9
zj8a:   ld hl,0FFFFh
zj9:    ld de,(B9_SH+10)
        or a
        sbc hl,de
        jr z,zc9
        add hl,de
        ld (B9_SH+10),hl
        ld a,15
        call b9_rw
        ld a,h
        and l
        inc a                   ; Z: none shown
        push af
        push hl
        ld hl,2*20
        add hl,de
        ex de,hl                ; DE -> its names
        pop hl
        pop af
        jr nz,zc1
        ld b,5
zc0:    xor a
        ld (de),a
        inc de
        inc de
        djnz zc0
        jr zc9
zc1:    ld c,0                  ; (C: a digit shown)
        ld ix,b9_dec
        ld b,5
zc2:    push de
        ld e,(ix+0)
        ld d,(ix+1)
        inc ix
        inc ix
        ld a,0FFh
zc3:    inc a
        or a
        sbc hl,de
        jr nc,zc3
        add hl,de
        pop de
        or a
        jr nz,zc4
        or c
        jr nz,zc3a
        ld a,b
        dec a
        jr z,zc4                ; (the last one always)
        xor a
        jr zc5
zc3a:   xor a
zc4:    ld c,1
        add a,0+V9B_DIG0
zc5:    ld (de),a
        inc de
        inc de
        djnz zc2
zc9:    ld a,(b9_stp)           ; 1UP: 32 steps on, 32 off ($FF800A's bit 5 in the arcade)
        and 20h
        ld hl,B9_SH+12
        cp (hl)
        ret z
        ld (hl),a
        ld b,a
        xor a
        call b9_rw
        ld hl,B9T+V9B_XUP1+3
        inc e
        inc e
        ld a,b
        neg
        sbc a,a                 ; (0FFh to show)
        ld b,a
        and (hl)
        ld (de),a
        inc hl
        inc e
        inc e
        ld a,b
        and (hl)
        ld (de),a
        ret
b9_dec: dw 10000, 1000, 100, 10, 1
b9_hi:  db 0, 5, 0, 0

b9_big:                         ; A = a digit (0FEh: none), DE = the digits' first pattern, HL -> its upper cell: both
        push de                 ; halves, HL -> the next column
        cp 0FEh
        jr nz,zg1
        ld de,B9_AH*256
        call zg3
        ld de,B9_AH*256
        jr zg2
zg1:    add a,a
        add a,e
        ld e,a
        jr nc,zg1a
        inc d
zg1a:   call zg3
        inc de
zg2:    push hl
        ld bc,64-2
        add hl,bc
        call zg3
        pop hl
        pop de
        ret
zg3:    ld (hl),e
        inc hl
        ld (hl),d
        inc hl
        ret

b9_bcd:                         ; DE -> 4 BCD bytes, high first; HL -> 8 cells of the names: the leading zeros blank, the
        ld b,8                  ; last two digits always
        ld c,0
zk1:    ld a,(de)
        bit 0,b
        jr z,zk2
        inc de
        jr zk3
zk2:    rrca
        rrca
        rrca
        rrca
zk3:    and 0Fh
        jr nz,zk5
        or c
        jr nz,zk4
        ld a,b
        cp 3
        jr c,zk4
        xor a
        jr zk6
zk4:    xor a
zk5:    ld c,1
        add a,0+V9B_DIG0
zk6:    ld (hl),a
        inc hl
        inc hl
        djnz zk1
        ret

; --- the sprite table: the crosshair's vertical line, the lock box, the gun, the targets from the last slot down; built
; now for the next picture, the last one built to show (the first in the table is in front). A picture's longest work: it
; runs from RAM at B9O_AT (b9_ion copies it there): a label L of it is L+B9O.
; Every piece's line is right in the table's 8 bits: the objects' y and their pieces' dy give -34 to 230 (tests/test_bn2.py).
b9o_rom:
B9O:       equ B9O_AT-b9o_rom
        ld a,(b9_sb)
        ld (b9_spt),a
        xor 2
        ld (b9_sb),a
        ld d,a
        ld e,0
        xor a
        ld (b9_bx),a
        ld hl,(bn_k)            ; (none of the shooting's set-up either: the arcade's first ones are its first step's)
        ld a,h
        or l
        jr z,ob0
        ld a,(bn_hide)
        or a
        jr z,ob1
ob0:    ld c,0FFh               ; none (the states without objects: the last ones one picture more, as the arcade's)
        jp ob9+B9O
ob1:    ld a,(bn_cx+1)          ; the vertical line: 12 sprites
        dec a
        ld c,a
        ld hl,256*7+12
ob2:    ld a,h
        ld (de),a
        add a,16
        ld h,a
        inc e
        ld a,0+V9B_LV
        ld (de),a
        inc e
        ld a,c
        ld (de),a
        inc e
        ld a,20h
        ld (de),a
        inc e
        dec l
        jr nz,ob2
        ld a,(bn_lk)            ; the lock box, by its size (bn_lsz 6 to 1; 0: the step that locked, none yet)
        rrca
        jr nc,ob3
        ld a,(bn_lsz)
        ld (b9_bx),a
        add a,a
        jr z,ob3
        ld c,a
        ld b,0
        ld hl,B9T+V9B_LB
        add hl,bc
        push bc
        call ob_l+B9O           ; its corners and sides
        ld a,(bn_cy+1)
        ld b,a
        call ob_c+B9O
        pop bc
        ld hl,B9T+V9B_LE        ; the middle of its edges: pieces on the rows behind the texts (layer A on the others: b9_lin)
        add hl,bc
        add hl,bc
        add hl,bc
        add hl,bc
        ld c,(hl)               ; C, B = k, the second k: they lie 8 k lines from the crosshair's line
        inc hl
        ld b,(hl)
        inc hl
        inc hl
        inc hl
        push bc
        call ob_l+B9O
        ld (b9_ep),hl
        pop bc
        push bc
        ld a,c
        call ob_e+B9O
        pop bc
        ld a,b
        call ob_e+B9O
ob3:    ld hl,B9T+V9B_GI        ; the gun under the crosshair's x
        ld a,(GUN+S_FR)
        or a
        jr z,ob4
        ld hl,B9T+V9B_GF
ob4:    ld b,208
        call ob_c+B9O
        ld ix,bn_slot+14*SL     ; the targets
        ld b,0+NT
ob5:    push bc
        ld a,(ix+S_F)
        and 0A0h
        cp 080h
        jr nz,ob7
        ld c,(ix+S_FAM)
        ld b,0
        ld hl,fam_base
        add hl,bc
        ld a,(ix+S_FR)
        add a,a
        add a,(hl)
        bit 6,(ix+S_F)
        jr z,ob5a
        inc a
ob5a:   bit 6,(ix+S_F1)
        jr z,ob6
        add a,60
ob6:    ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld bc,B9T+V9B_PO
        add hl,bc
        ld b,(ix+S_Y)
        ld c,(ix+S_X)
        ld a,(ix+S_X+1)
        or a
        jr nz,ob6b
        ld a,c                  ; (their pieces: dx -10 to 7)
        sub 10
        cp 239
        jr nc,ob6a
        call pf+B9O
        jr ob7
ob6a:   xor a
ob6b:   call ps+B9O
ob7:    ld bc,-SL
        add ix,bc
        pop bc
        djnz ob5
        ld a,(bn_cy+1)          ; the horizontal line: our line cy - 25 (V9B_NL's cells: b9_lin)
        sub 25
        ld c,a
ob9:    ld a,d                  ; DE -> the entry past the last: A = the entries
        rra
        ld a,e
        rra
        rra
        and 7Fh
        ld hl,b9_cnt
        ld b,(hl)
        ld (hl),a
        ld h,a                  ; H = this table's, B = the one's before: that many more hidden
ob10:   ld a,h
        cp b
        jr nc,ob11
        ld a,0E0h
        ld (de),a
        inc e
        xor a
        ld (de),a
        inc e
        ld (de),a
        inc e
        ld a,10h
        ld (de),a
        inc de
        inc h
        jr ob10
ob11:   ld a,(b9_sb)            ; what goes with the table
        inc a
        ld d,a
        ld e,0+ST_N-256
        ld a,h
        ld (de),a
        inc e
        ld a,c
        ld (de),a
        inc e
        ld a,(b9_bx)
        ld (de),a
        inc e
        or a                    ; (the column only with a box: the line's row does not depend on it)
        jr z,ob12
        ld a,(bn_cx+1)
        dec a
        rrca
        rrca
        rrca
        and 1Fh
ob12:   ld (de),a
        inc e
        ld a,(GUN+S_FR)
        ld (de),a
        ld a,(b9_spt)           ; the shown one's entries to send
        inc a
        ld d,a
        ld e,0+ST_N-256
        ld a,(de)
        ld (b9_nsat),a
        ret

ob_l:   ld c,(hl)               ; HL -> an offset from V9B_LB -> HL = its place
        inc hl
        ld b,(hl)
        ld hl,B9T+V9B_LB
        add hl,bc
        ret
ob_e:   or a                    ; A = a k: the edges 8 k lines above and below
        ret z
        push af
        call ob_e1+B9O
        pop af
        neg
ob_e1:  add a,a
        add a,a
        add a,a
        ld hl,bn_cy+1
        add a,(hl)
        ld b,a
        sub 25                  ; its line: 0-15 and 200-215 only (from -33 to 231)
        cp 16
        jr c,ob_e2
        sub 200
        cp 16
        ret nc
ob_e2:  ld hl,(b9_ep)
ob_c:   ld a,(bn_cx+1)          ; HL -> the gun's or the lock box's pieces (dx -49 to 47), B = its y
        ld c,a
        sub 49
        cp 160
        ld a,0
        jr nc,ps
pf:     ld a,(hl)               ; HL -> pieces (dy, dx, pattern, attribute; ended by a dy of 80h), the object at x = C,
        cp 80h                  ; y = B, all of them within the sides; DE -> the table's next entry
        ret z
        inc hl
        add a,b
        ld (de),a
        inc e
        inc e
        ld a,(hl)
        inc hl
        add a,c
        ld (de),a
        dec e
        ld a,(hl)
        inc hl
        ld (de),a
        inc e
        inc e
        ld a,(hl)
        inc hl
        ld (de),a
        inc de
        jr pf
ps:     ld (b9_ox+1),a          ; the same at the picture's sides, A = x's high byte: x in the table's 10 bits, the pieces
        ld a,c                  ; past them left out
        ld (b9_ox),a
ps1:    ld a,(hl)
        cp 80h
        ret z
        inc hl
        push bc
        push hl
        add a,b
        ld (de),a
        ld a,(hl)
        ld c,a
        rla
        sbc a,a
        ld b,a
        ld hl,(b9_ox)
        add hl,bc
        ld a,h
        or a
        jr z,ps2
        inc a
        jr nz,ps3
        ld a,l
        cp 0F1h
        jr c,ps3
ps2:    ld b,h
        ld c,l
        pop hl
        inc hl
        inc e
        ld a,(hl)
        inc hl
        ld (de),a
        inc e
        ld a,c
        ld (de),a
        inc e
        ld a,b
        and 3
        or (hl)
        inc hl
        ld (de),a
        inc de
        pop bc
        jr ps1
ps3:    pop hl
        inc hl
        inc hl
        inc hl
        pop bc
        jr ps1
B9O_LEN:   equ $-b9o_rom
        if (B9O_AT+B9O_LEN > B9_RL) | (mf_pp+2 > B9O_AT)
        error "msx/v9k/v9bonus.asm: the sprite table's code past B9_RL"
        endif

; --- the crosshair's colour in layer A: the horizontal line across its row, and the middle of the lock box's edges, 8 k lines
; above and below it, so on the same line of their cells (V9B_LE; on rows 2-24). Each such row is made in a buffer of its own,
; B9_RG + 64 x its number in b9_lrw, when it or what is under it changed.
b9_lin:
        ld a,(b9_spt)
        inc a
        ld h,a
        ld l,0+ST_LY-256
        ld de,b9_lky
        ld bc,0300h             ; C: 1, it moved
ln0:    ld a,(de)
        cp (hl)
        jr z,ln1
        ld c,1
        ld a,(hl)
        ld (de),a
ln1:    inc hl
        inc de
        djnz ln0
        dec c
        call z,ln_new
        ld hl,b9_lrw            ; the rows to make
        ld b,0
ln2:    ld a,(hl)
        inc a
        jr z,ln3
        dec a
        ld e,a
        ld d,0
        push hl
        ld hl,B9_DR             ; (nothing changed there: the V9990 holds it)
        add hl,de
        ld a,(hl)
        or a
        jr z,ln2a
        ld a,b
        add a,2
        ld (hl),a
        ld a,e
        push bc
        call ln_row
        pop bc
        ld a,(b9_txs)           ; (TIME OVER's first picture: the text in front of the line)
        and TX_OVER
        jr z,ln2a
        ld hl,B9_NA+64*13+2*12
        ld de,B9_RG+2*12
        ld a,(b9_lrw)
        cp 13
        jr nz,ln2a
        push bc
        ld bc,2*9
        ldir
        pop bc
ln2a:   pop hl
ln3:    inc hl
        inc b
        ld a,b
        cp 5
        jr c,ln2
        ret

ln_new: ld hl,b9_lrw            ; the rows it leaves go out again as they are
        ld b,5
nw1:    ld a,(hl)
        ld (hl),0FFh
        inc hl
        inc a
        jr z,nw2
        dec a
        call b9_rw
nw2:    djnz nw1
        ld a,(b9_lky)
        inc a
        ret z
        dec a
        rrca
        rrca
        rrca
        and 1Fh
        ld c,a                  ; C = the line's row
        ld de,b9_lrw
        call nw_r
        ld a,(b9_lky+1)         ; the box's frame
        add a,a
        ret z
        add a,a
        add a,a
        ld hl,B9T+V9B_LE
        add a,l
        ld l,a
        jr nc,nw3
        inc h
nw3:    push hl
        call nw_k               ; k
        pop hl
        inc hl
        push hl
        call nw_k               ; the second k
        pop hl
        inc hl
        ld b,(hl)               ; B = the span: the columns c - B to c + B, of 0-31
        ld a,(b9_lky+2)
        ld c,a
        sub b
        jr nc,nw4
        xor a
nw4:    ld (b9_lc0),a
        ld d,a
        ld a,c
        add a,b
        cp 32
        jr c,nw5
        ld a,31
nw5:    sub d
        inc a
        ld (b9_lc0+1),a
        ret
nw_k:   ld a,(hl)               ; HL -> a k (0: none): the rows C + k and C - k, if they are 2-24
        or a
        ret z
        push af
        add a,c
        call nw_c
        pop af
        neg
        add a,c
nw_c:   ld b,a
        sub 2
        cp 23
        ret nc
        ld a,b
        jr nw_s
nw_r:   ld a,c
nw_s:   ld (de),a               ; DE -> the list's next place: the row A in it, to send
        inc de
        push de
        call b9_rw
        pop de
        ret

ln_row:                         ; A = a row, B = its number: its names with the colour in the cells of the line's (number 0:
        push bc                 ; all, else the edges')
        push af
        ld bc,B9_NA
        call b9_x64
        ex de,hl
        pop af
        pop bc
        push bc
        push af
        ld a,b
        push de
        ld bc,B9_RG
        call b9_x64
        ex de,hl
        pop hl
        push de
        ld bc,64
        ldir                    ; the row as it is
        pop de
        pop af
        ld l,a                  ; HL -> its cells' versions with the line
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld bc,B9T+V9B_NL
        add hl,bc
        pop bc
        inc b
        dec b
        ld b,32
        jr z,lr1
        ld bc,(b9_lc0)          ; (C the first column, B the cells)
        ld a,c
        add a,a
        add a,e
        ld e,a
        ld a,c
        ld c,b
        ld b,0
        add a,l
        ld l,a
        jr nc,lr0
        inc h
lr0:    ld b,c
lr1:    ld a,(b9_lky)
        and 7
        ld c,a                  ; C = the line of the cells
lr2:    inc e
        ld a,(de)
        dec e
        cp 0+B9_AH+1
        jr z,lr4                ; HITS' digits: V9B_BIGL + 8 x (2 x digit + half) + the line
        ld a,(hl)
        add a,c
lr3:    ld (de),a
        inc hl
        inc e
        inc de
        djnz lr2
        ret
lr4:    ld a,(de)               ; (A: the digit x 2 + the half)
        add a,a
        add a,a
        add a,a
        add a,0+V9B_BIGL-256
        add a,c
        jr lr3
        if (V9B_BIG0 != 256) | (V9B_BIGL-256+8*19+7 > 255) | (B9_RG & 63)
        error "msx/v9k/v9bonus.asm: HITS' digits with the line"
        endif
b9_x64: ld h,a                  ; HL = BC + 64 x A
        ld l,0
        srl h
        rr l
        srl h
        rr l
        add hl,bc
        ret

b9_lst:                         ; the rows that differ, into the blank's list: each its names in RAM
        ld hl,B9_DR
        ld de,B9_RL+1
        ld b,0
ls1:    ld a,(hl)
        or a
        jr z,ls3
        ld (hl),0
        push hl
        push bc
        ld c,a
        ld a,b
        ld (de),a
        inc de
        dec c
        jr z,ls2
        ld a,c                  ; (2 + a buffer's number)
        dec a
        ld bc,B9_RG
        jr ls2a
ls2:    ld bc,B9_NA
ls2a:   call b9_x64
        ld a,l
        ld (de),a
        inc de
        ld a,h
        ld (de),a
        inc de
        pop bc
        pop hl
ls3:    inc hl
        inc b
        ld a,b
        cp 27
        jr c,ls1
        ld hl,0-B9_RL-1         ; their count: (DE - B9_RL - 1) / 3
        add hl,de
        ld a,l
        ld b,0FFh
ls4:    inc b
        sub 3
        jr nc,ls4
        ld a,b
        ld (B9_RL),a
        ret

; --- the colours: the state's 64 when it changes (the play's while the table shown holds objects, else the text states'),
; the cycles, the records of colours by lines
b9_col:
        xor a
        ld (B9_PL),a
        ld a,(b9_spt)
        inc a
        ld h,a
        ld l,0+ST_LY-256
        ld a,(hl)
        inc a                   ; (0FFh: none)
        jr z,co1
        ld a,1
co1:    ld hl,b9_pst
        cp (hl)
        jr z,co3
        ld (hl),a
        or a
        ld hl,B9T+V9B_PT
        jr z,co2
        ld hl,B9T+V9B_PP
co2:    ld de,B9_PL
        ld a,1
        ld (de),a
        inc de
        xor a
        ld (de),a
        inc de
        ld a,192
        ld (de),a
        inc de
        ld bc,192
        ldir
        ld a,0FFh
        ld (b9_cyn),a
co3:    ld a,(bn_st)            ; TIME OVER's first picture, with the last objects: its white in two of the burst's
        cp 2                    ; entries
        jr nz,co3c
        ld a,(b9_pst)
        or a
        ld hl,B9T+V9B_PT+6*3
        ld a,6*4
        jr nz,co5
co3c:   ld a,(b9_txs)           ; a cycling text shown?
        ld c,a
        and TX_TGTH+TX_PERF
        jr z,b9_ptr
        ld hl,(bn_k)            ; TARGET: V9B_CY's step (k / 4) mod 8
        ld a,l
        ld de,B9T+V9B_CY
        bit 6,c
        jr z,co4
        ld de,B9T+V9B_CP        ; PERFECT SHOOTER!: white (step 7) till k is 8, then V9B_CP's step (k / 8) mod 8, a frame
        ld a,h                  ; later while the points are paid out
        or a
        jr nz,co3a
        ld a,l
        cp 8
        ld a,7*8
        jr c,co3b
co3a:   ld a,(bn_sub)
        cp 5
        ld a,l
        jr nz,co3b
        dec a
co3b:   rrca
co4:    rrca
        rrca
        and 7
        ld hl,b9_cyn
        cp (hl)
        jr z,b9_ptr
        ld (hl),a
        ld l,a
        add a,a
        add a,l
        add a,a
        ld l,a
        ld h,0
        add hl,de
        ld a,(b9_pst)
        or a
        jr z,co4a
        ld a,(b9_c3)            ; the play: the first two colours of the bottom texts' record not in use, then that one
        xor 0+B9_RX
        ld (b9_c3),a
        add a,3+2
        ld e,a
        ld d,0+B9_R6/256
        ld bc,6
        ldir
        jr b9_ptr
co4a:   ld a,0+V9B_CY_P         ; the text states: entries 13 and 14 of bank 0
co5:    ld de,B9_PL             ; (HL -> two entries' colours, A = R#14)
        ex af,af'
        ld a,1
        ld (de),a
        inc de
        ex af,af'
        ld (de),a
        inc de
        ld a,6
        ld (de),a
        inc de
        ld bc,6
        ldir
b9_ptr: ld a,(b9_pst)           ; the four records of the picture
        or a
        ld hl,b9_ptt
        ld de,b9_nxt
        ld bc,8
        jr z,cp1
        ld hl,b9_ptp
cp1:    ldir
        or a
        ret z
        ld a,(b9_c3)
        ld (b9_nxt+6),a
        ld a,(b9_spt)           ; (the gun's colours by the frame in the table shown)
        inc a
        ld h,a
        ld l,0+ST_GF-256
        ld a,(hl)
        or a
        ret z
        ld hl,B9_R5
        ld (b9_nxt+4),hl
        ret
b9_ptt: dw B9_R0, B9_R1, B9_R1, B9_R1
b9_ptp: dw B9_R2, B9_R3, B9_R4, B9_R6

b9_mkr:                         ; the records of colours by lines, into RAM
        xor a                   ; (B9_R6's low byte)
        ld (b9_c3),a
        ld hl,b9_rtb
        ld de,B9_R6
        ld b,8
mk1:    push bc
        ldi                     ; its next change's line, R#13, its runs' count
        ldi
        ld a,(hl)
        ldi
        or a
        jr z,mk3
        ld b,a
mk2:    push bc
        ldi                     ; a run: R#14, its bytes, its colours' place in the tables
        ld a,(hl)
        ldi
        ld c,(hl)
        inc hl
        ld b,(hl)
        inc hl
        push hl
        ld h,b
        ld l,c
        ld c,a
        ld b,0
        ldir
        pop hl
        pop bc
        djnz mk2
mk3:    pop bc
        djnz mk1
        ret
; The bottom texts' nine colours, one a line from line 191 on (the bursts' own, no longer shown there: tools/v9k/bn1), the
; texts from line 200 on. (eq1b) In the order of the first line that shows each of them (13, 14, 9 and 11: 201; 6-8: 200;
; 10: 202; 12: 203), so that every one is there 3 lines or more ahead, as round 1's (tools/v9k/mkv9game.py): 13 and 14 came
; last, 2 lines and 1 ahead. b9_col's cycle changes the first run's two.
b9_rtb: db B9_LNP, V9B_R13L, 4
        db V9B_CY_P, 2*3
        dw B9T+V9B_C2+7*3
        db V9B_C2_P+4*5, 3
        dw B9T+V9B_C2+5*3
        db V9B_C2_P, 5*3
        dw B9T+V9B_C2
        db V9B_C2_P+4*6, 3
        dw B9T+V9B_C2+6*3
        db B9_LNP, V9B_R13L, 4
        db V9B_CY_P, 2*3
        dw B9T+V9B_C2+7*3
        db V9B_C2_P+4*5, 3
        dw B9T+V9B_C2+5*3
        db V9B_C2_P, 5*3
        dw B9T+V9B_C2
        db V9B_C2_P+4*6, 3
        dw B9T+V9B_C2+6*3
        if (V9B_C2_N != 27) | (V9B_C2_P != 24) | (V9B_CY_P != V9B_C2_P+4*7)
        error "msx/v9k/v9bonus.asm: b9_rtb's order is of the entries 6-14"
        endif
        db B9_LNT, V9B_R13P, 0
        db B9_LNP, V9B_R13L, 0
        db B9_LNA, V9B_R13P, 3
        db V9B_RB0_P, V9B_RB0_N
        dw B9T+V9B_RB0
        db V9B_RB1_P, V9B_RB1_N
        dw B9T+V9B_RB1
        db V9B_RB2_P, V9B_RB2_N
        dw B9T+V9B_RB2
        db B9_LNB, V9B_R13P, 1
        db V9B_C1R_P, V9B_C1R_N
        dw B9T+V9B_C1R
        db B9_LNC, V9B_R13L, 1
        db V9B_C1GI_P, V9B_C1GI_N
        dw B9T+V9B_C1GI
        db B9_LNC, V9B_R13L, 1
        db V9B_C1GF_P, V9B_C1GF_N
        dw B9T+V9B_C1GF

; The tune's speed (every step). The arcade's speeds up as the time runs out: a tick of its sequencer takes 16.56 ms for
; 19 s, then less from bar to bar, 9.1 ms at the end (MAME's captures), so that it ends with TIME 0. Both engines play a
; tune at one speed: a tick a frame on the SCC and the PSG (it ended 5 s after TIME OVER), its mean on an OPL4 (15 % quick
; at first). So their own steps, the 50 Hz one (mus_pal: a 256th of a tick more a frame) and the OPL4's (op_step: 1000h a
; tick a frame), are set here by TIME: the tune stays within 2.2 ticks (22 ms) of the arcade's. (At 50 Hz: as it was.)
b9_tmp:
        ld a,(RG9SAV)
        and 2
        ret nz
        ld a,(bn_t)
        cp B9_TPN
        jr c,b9tp1
        ld a,B9_TPN-1
b9tp1:  ld hl,b9_tps
        add a,l
        ld l,a
        jr nc,b9tp2
        inc h
b9tp2:  ld l,(hl)               ; the ticks over one a frame, x 256
        ld a,(opl_on)
        or a
        jr nz,b9tp3
        ld a,l
        ld (mus_pal),a
        ret
b9tp3:  ld h,1                  ; (the tunes' voices' RAM is the OPL4 player's then: msx/ram.inc OPLR)
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld (B9_OPS),hl
        ret
B9_OPS:    equ OPLR+121         ; msx/opl4/player.asm op_step
B9_TPN:    equ 18
b9_tps: db 186,193,196,171,139,116,94,79,64,52,38,26,17,16,16,16,5,2         ; TIME 0-16, 17 on

b9_bxa:    equ B9T+V9B_BX       ; the targets' boxes (msx/far9.asm box_of), with V9BT_BANK at 8000h
