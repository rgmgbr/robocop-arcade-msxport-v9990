; msx/v9k/v9text.asm (m2r, 2026-12-13; FAR34, included by msx/v9k/v9flow.asm): the round's change on the V9990.
;
; Map 1's clear, as the arcade (docs/ARCADE_ANALYSIS.md; MAME's frames by play, map 1 into map 2): the closing shutter
; with its $30 (5439, msx/v9k/v9boot.asm v9b_eclose, as before), black from 5502, the clear's text typed from 5508 (its
; cursor after the last character; D3's hold, 96 frames: msx/rtext.asm RT_HOLD), shown to 5589, black from 5590 and
; the clear's 10,000 points, round 2's intro typed from 5603, then PLAYER 1 READY? (5681) with the round's opening.
;
; - The texts: msx/rtext.asm's typing (FAR7 x_rt_stage, a character a VBL, the cursor, the attack's skip) with its
;   glyphs drawn into T: layer A's patterns on lines 16-231 (pattern 64 + 32 r + c at row r, column c of the window),
;   the name table's rows 0-26 pointed at it, layer A's scroll 0, black (pixel 1) and the texts' pens 1, 13, 14 (black,
;   red, white: the arcade's) in layer A's palette (R#13's bits 1-0). A display line E (msx/rtext.asm's records, the
;   MSX2's) is T's line E + 2: the V9990's window line E - 14 (the arcade's line - 28: layout A).
; - The V9990's interrupts off from the closing's end (R#9 0, as x_flow_go did before restart): no line's work, no
;   register selected under these routines; the frames are the V9958's VBLs (vbl_count, the sound's), as the MSX2's.
; - Map 2's set (msx/v9k/v9rset.asm v9_mapset, FAR30's v9b_m2s) in the black between the texts, its store's keys not
;   sent there (r0_stload's jump on a RET meanwhile): from key FL_TKEY on in the intro's frames (FL_KEYS a frame,
;   msx/v9k/v9r.asm st_load's loop), keys 0 to FL_TKEY - 1 (rows 0-13 of map 2's store, layer A's lines 16-239: under
;   T) after it. The texts' pens back from map 2's palette, R#17-R#18 map 2's, then round 2 through restart with its
;   clear's mode 2 here (msx/rsclr_far.asm x_rs_clr's, which the V9K build's `and 1` keeps for map 1's restarts): the
;   score with its points, the lives, round 2, the energy and its maximum carried (msx/far2.asm fg_next, st_carry).
; - Round 2's set-up (msx/gameinit_far.asm) then finds map 2's set (v9_map 2: v9s_round passes it, ovf_round runs).

FL_KEYS:   equ 12               ; the store's keys a frame of the intro (map 2's 1,552 - FL_TKEY in its ~140 frames)
FL_TKEY:   equ 224              ; the store's keys under T (rows 0-13: layer A's lines 16-239), sent after the intro
RTX_CB:    equ RTXRAM           ; 21: a command's registers (R#32-R#52)
RTX_T0:    equ RTXRAM+21        ; a wait's first VBL (vbl_count)
RTX_VT:    equ RTXRAM+22        ; the last VBL seen (fl_step)
RTX_KEY:   equ RTXRAM+23        ; 2: the store's next key
RTX_END:   equ RTXRAM+25        ; 2: the keys' end
RTX_JSV:   equ RTXRAM+27        ; 2: r0_stload's jump, kept while v9_mapset runs
RTX_RET:   equ RTXRAM+29        ; a RET: r0_stload's while v9_mapset runs
RTX_MODE:  equ RTXRAM+30        ; restart's mode (0 the front, 4 the next round)
        if RTX_MODE+1 > RTXRAM+RTX_LEN
        error "msx/v9k/v9text.asm: RTXRAM overflows"
        endif

fl_go:                          ; a round's end, FL_CLEAR (interrupts on, the V9990's as in play)
        ld a,FAR30_BANK         ; the closing shutter with its $30 (v9b_eclose: map 1's, as before)
        ld hl,FAR_AT+42
        call fx_far
        di                      ; the V9990's interrupts off, its flags cleared (x_flow_go's before restart), no line's
        ld a,9                  ; work, no picture
        out (V9_SEL),a
        xor a
        out (V9_REG),a
        ld a,7
        out (V9_INT),a
        ld a,15                 ; the backdrop entry 0, the play's, black in every map's palette (the closing's 17 is
        out (V9_SEL),a          ; bank 1's entry 1: map 2's is red, shown while the display is off: b5's frames 245
        xor a                   ; and 405)
        out (V9_REG),a
        ld a,2
        ld (V9_HOLD),a
        xor a
        ld (v9_ready),a
        ld (RTX_MODE),a
        ld hl,0
        ld (RTX_KEY),hl
        ld (RTX_END),hl
        ld a,(vbl_count)
        ld (RTX_T0),a           ; (the closing's last frame: black, the first character 6 VBLs on)
        ld (RTX_VT),a
        ei
        ld a,(st_map)
        dec a
        jr z,flg0
        call fl_tset            ; map 2's end: its clear text (MAME's r4n; "ROBOCOP upholds the law.", BONUS 20000) and
        ld c,5                  ; its points, then the front (docs/V9990_MAP2_PLAN.md T4; RTX_MODE 0: restart as before)
        call fl_wait
        ld c,0
        call fl_text
        call fl_step
        call fl_doff
        call fl_award
        jp fl_rs
flg0:   call fl_tset            ; T black on map 1's palette, the texts' pens, the display on
        ld c,5
        call fl_wait
        ld c,0                  ; map 1's clear text (MAME's 5508-5589)
        call fl_text
        call fl_step            ; (its last VBL shown)
        call fl_doff            ; black (5590), the clear's points
        call fl_award
        ld a,(vbl_count)
        ld (RTX_T0),a
        ld a,(sh_8)             ; map 2's set: v9_mapset (FAR30 v9b_m2s), its store's keys left to the intro's frames
        push af
        ld hl,(V9R_AT+25)
        ld (RTX_JSV),hl
        ld a,0C9h
        ld (RTX_RET),a
        ld hl,RTX_RET
        ld (V9R_AT+25),hl
        ld a,FAR30_BANK
        ld hl,FAR_AT+30
        call fx_far
        ld hl,(RTX_JSV)
        ld (V9R_AT+25),hl
        pop af
        call map8
        ld hl,FL_TKEY
        ld (RTX_KEY),hl
        ld hl,(V9_STEND)
        ld (RTX_END),hl
        ld a,2                  ; round 2's intro (rt_text: st_map's)
        ld (st_map),a
        call fl_tset            ; T black on map 2's palette, its pens, the display on
        ld c,12                 ; its first character 13 VBLs after the black's first (MAME's 5603)
        call fl_wait
        ld c,1
        call fl_text
        call fl_step            ; (its last VBL shown: READY? next, MAME's 5681)
        call fl_doff
        ld hl,(V9_STEND)        ; the keys left, then those under T
        ld (RTX_END),hl
flg1:   call fl_key
        jr c,flg1
        ld hl,0
        ld (RTX_KEY),hl
        ld hl,FL_TKEY
        ld (RTX_END),hl
flg2:   call fl_key
        jr c,flg2
        call fl_treg            ; map 2's pens and R#17-R#18 back
        ld a,1                  ; (st_map back: x_rs_clr's mode 2 clears it anyway)
        ld (st_map),a
        ld hl,score             ; st_carry: the score, the lives, the next round (msx/far2.asm fg_next)
        ld de,st_carry
        ld bc,4
        ldir
        ld a,(lives)
        ld (de),a
        inc de
        ld a,(st_round)
        inc a
        ld (de),a
        ld a,4                  ; the front's mode 2
        ld (RTX_MODE),a
fl_rs:                          ; restart: x_flow_go's and fx_restart_m's shutdown (msx/far2.asm), then the front
        di                      ; (RTX_MODE 0: restart as before) or the next round (4: restart's start and its clear's
        ld a,9                  ; mode 2 here, then restart on at rs_det, msx/game.asm)
        out (V9_SEL),a
        xor a
        out (V9_REG),a
        ld a,7
        out (V9_INT),a
        ld a,2
        ld (V9_HOLD),a
        ld a,SND_BANK
        call map8
        call snd_init
        ld a,SPR_BANK
        call map8
        ld a,(RG0SAV)
        out (VDP_CTRL),a
        ld a,080h+0
        out (VDP_CTRL),a
        ld a,(TB_KIND)
        and 3
        jr z,flr1
        ld a,1
        ld (TB_MODE),a
        out (041h),a
flr1:   ld a,1
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a
        in a,(VDP_CTRL)
        ld b,S1_GAP
flr2:   djnz flr2
        xor a
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a
        in a,(VDP_CTRL)
        im 1
        ld a,(RTX_MODE)         ; (page 0's: read before restart's page 0 change)
        ld b,a
        ld a,(cpu_r8)
        or b
        cp 4
        jp c,restart
        ld sp,STK_TOP           ; restart's start (msx/game.asm)
        ld b,a
        in a,(0A8h)
        and 0FCh
        out (0A8h),a
        ld a,b
        ex af,af'
        exx                     ; x_rs_clr's mode 2 (msx/rsclr_far.asm): all but st_carry, the energy and its maximum
        ld hl,r_energy
        ld de,r_emax
        ld c,(hl)
        ex de,hl
        ld b,(hl)
        ex de,hl
        exx
        ld hl,0C000h
        ld de,0C001h
        ld bc,st_carry-0C000h-1
        ld (hl),0
        ldir
        ld hl,st_carry+ST_CARRY
        ld de,st_carry+ST_CARRY+1
        ld bc,0F37Fh-st_carry-ST_CARRY
        ld (hl),0
        ldir
        exx
        ld (hl),c
        ex de,hl
        ld (hl),b
        exx
        ex af,af'
        ld b,a
        and 1
        ld (cpu_r8),a
        ld a,b
        rrca
        and 07Fh
        ld (front_mode),a
        jp rs_det

fl_wait:                        ; until C VBLs after RTX_T0 (the store's keys meanwhile)
        ld a,(RTX_T0)
        ld b,a
        ld a,(vbl_count)
        sub b
        cp c
        ret nc
        push bc
        call fl_step
        pop bc
        jr fl_wait

fl_text:                        ; C = 0 the clear's text, 1 the intro: msx/rtext.asm x_rt_stage (FAR7)
        ld a,FAR7_BANK
        ld hl,rt_stage7
        jp fx_far

fl_step:                        ; a text's VBL: the store's next keys (FL_KEYS), then the next VBL (vbl_count's, 0.15 s at
        ld a,(sh_8)             ; most: the deadline)
        push af
        ld b,FL_KEYS
fls1:   push bc
        call fl_key
        pop bc
        jr nc,fls2
        djnz fls1
fls2:   pop af
        call map8
        ld hl,RTX_VT
        ld bc,0
fls3:   ld a,(vbl_count)
        cp (hl)
        jr nz,fls4
        dec bc
        ld a,b
        or c
        jr nz,fls3
        ld a,(vbl_count)
fls4:   ld (hl),a
        ret

fl_key:                         ; C: the store's next key sent (msx/v9k/v9r.asm st_load's loop); NC: none left
        ld hl,(RTX_KEY)
        ld de,(RTX_END)
        or a
        sbc hl,de
        ret nc
        add hl,de
        push hl
        call r0_stkey           ; (tmpw) = its cell id x 4 + flips
        pop hl
        push hl
        ld a,l
        and 0Fh
        add a,a
        add a,a
        add a,a
        push af                 ; its x in bytes
        call fl_line
        xor a                   ; the address = line x 128: A18-16 = line / 512
        srl h
        rr l
        rra
        ld d,l
        ld e,a
        ld a,h
        ld (dsth),a
        pop af
        or e
        ld e,a
        call r0_csend
        pop hl
        inc hl
        ld (RTX_KEY),hl
        scf
        ret

fl_line:                        ; HL = a key: HL = its store line (msx/v9k/v9r.asm st_line, MV's V9_ST_R1 and V9_ST_Y1)
        srl h
        rr l
        srl h
        rr l
        srl h
        rr l
        srl h
        rr l
        ld a,(MV_AT+MTV_mp_sr1)
        ld b,a
        ld a,l
        sub b
        jr c,fll1
        ld l,a
        ld de,1792
        jr fll2
fll1:   ld de,(MV_AT+MTV_mp_sy1)
fll2:   ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,de
        ret

fl_award:                       ; the clear's points (msx/far2.asm stage_award: maps 1-2, 10,000 and 20,000)
        ld a,(st_map)
        ld hl,score+1
        add a,(hl)
        daa
        ld (hl),a
        dec hl
        ld a,(hl)
        adc a,0
        daa
        ld (hl),a
        ret

fl_tset:                        ; (the display off) T: black, its names, the texts' pens, layer A's scroll 0, the display on
        call fl_doff
        ld hl,fl_tblk           ; (LMMV pixel 1)
        call fl_cmd
        ld hl,64
        ld de,0C000h            ; (7C000h: layer A's names, 128 bytes a row)
        ld b,27
flt1:   push bc
        ld a,7
        di
        call r0_wadri
        ei
        ld b,32
flt2:   ld a,l
        out (V9_VRAM),a
        ld a,h
        out (V9_VRAM),a
        inc hl
        djnz flt2
        ex de,hl
        ld bc,128
        add hl,bc
        ex de,hl
        pop bc
        djnz flt1
        call fl_pbank           ; the pens 1, 13, 14 of layer A's palette: black, red, white
        push af
        inc a
        ld hl,fl_pblk
        ld b,3
        call fl_paln
        pop af
        add a,13
        ld hl,fl_prw
        ld b,6
        call fl_paln
        di                      ; R#17-R#20 0 (layer A's scroll)
        ld a,17
        out (V9_SEL),a
        xor a
        out (V9_REG),a
        out (V9_REG),a
        out (V9_REG),a
        out (V9_REG),a
        ei
        call fl_ce
        ld b,082h               ; the display on
        jr flr8
fl_doff:
        ld b,002h               ; R#8: the display off (the backdrop, R#15 17: black on both maps)
flr8:   di
        ld a,8
        out (V9_SEL),a
        ld a,b
        out (V9_REG),a
        ei
        ret

fl_pbank:                       ; A = 16 x layer A's palette (MV's R#13, bits 1-0)
        ld a,(MV_AT+MTO_R13)
        and 3
        add a,a
        add a,a
        add a,a
        add a,a
        ret

fl_paln:                        ; A = an entry, HL -> B bytes (R, G, B: 5 bits each) into the palette from it (R#14)
        add a,a
        add a,a
        di
        push af
        ld a,14
        out (V9_SEL),a
        pop af
        out (V9_REG),a
        ld c,V9_PALP
        otir
        ei
        ret

fl_treg:                        ; map 2's own pens back (its palette in the head's bank, v9_mapset's) and R#17-R#18 (MV)
        ld a,(sh_8)
        push af
        ld a,(v9_hbank)
        call map8
        call fl_pbank
        push af
        inc a
        ld b,3
        call fl_pals
        pop af
        add a,13
        ld b,6
        call fl_pals
        pop af
        call map8
        di
        ld a,17
        out (V9_SEL),a
        ld a,(MV_AT+MTO_SCROLL_Y)
        out (V9_REG),a
        ld a,(MV_AT+MTO_SCROLL_Y+1)
        out (V9_REG),a
        ei
        ret
fl_pals:                        ; A = an entry, B bytes from the map's palette (MV's PAL, the head's bank at 8000h)
        push af
        ld l,a
        ld h,0
        ld e,l
        ld d,h
        add hl,hl
        add hl,de
        ld de,(MV_AT+MTO_PAL)
        add hl,de
        set 7,h
        pop af
        jr fl_paln

fl_cmd:                         ; HL -> SX, SY, DX, DY, NX, NY: LMMV pixel 1 (msx/v9k/v9boot.asm vo_go's registers, all
        ld de,RTX_CB            ; written)
        ld bc,12
        ldir
        ld hl,fl_cmdt
        ld bc,9
        ldir
        call fl_ce
        di
        ld a,32
        out (V9_SEL),a
        ld hl,RTX_CB
        ld bc,21*256+V9_REG
        otir
        ei
fl_ce:  ld de,0                 ; CE polled 65,536 times at most (vo_ce's)
flce1:  in a,(V9_STAT)
        rrca
        ret nc
        dec de
        ld a,d
        or e
        jr nz,flce1
        ret
fl_cmdt: db 0, 0Ch              ; ARG, LOP (the source)
        dw 0FFFFh, 01111h, 0    ; WM, FC (pixel 1), BC
        db 20h                  ; OP: LMMV
fl_tblk: dw 0,0, 0,16, 256,216  ; T: layer A's lines 16-231
fl_pblk: db 0,0,0               ; black
fl_prw:  db 28,2,7, 28,28,28    ; the arcade's red (230,17,56) and white (230,230,230), 5 bits
