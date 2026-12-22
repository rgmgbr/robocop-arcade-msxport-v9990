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
;   T) after it. (m2ts) Of those, only the store's rows under the intro's glyphs (rows 2-4, keys FL_IK0 to FL_IK1 - 1:
;   T's rows FL_IT0-FL_IT1) wait for its end: T's other rows show one black pattern of row FL_IT0 (fl_tfree) and their
;   keys go in the intro's frames after the others (fl_key's chain). The texts' pens back from map 2's palette, R#17-R#18 map 2's, then round 2 through restart with its
;   clear's mode 2 here (msx/rsclr_far.asm x_rs_clr's, which the V9K build's `and 1` keeps for map 1's restarts): the
;   score with its points, the lives, round 2, the energy and its maximum carried (msx/far2.asm fg_next, st_carry).
; - Round 2's set-up (msx/gameinit_far.asm) then finds map 2's set (v9_map 2: v9s_round passes it, ovf_round runs).

FL_KEYS:   equ 12               ; the store's keys a frame of the intro (map 2's 1,552 - FL_TKEY in its ~140 frames)
FL_TKEY:   equ 224              ; the store's keys under T (rows 0-13: layer A's lines 16-239), sent after the intro
FL_IK0:    equ 32               ; (m2ts) the keys under round 2's intro's glyphs: store rows 2-4 (layer A's lines 48-95,
FL_IK1:    equ 80               ;   T's rows 4-9; its glyphs on rows 5-8, the dumps' at its end, by play and on D4)
FL_IT0:    equ 4                ; (m2ts) T's rows kept on their own patterns in the intro (the others on FL_IBLK)
FL_IT1:    equ 9
FL_IBLK:   equ 64+32*FL_IT0     ; (m2ts) the black pattern T's other rows show: row FL_IT0's first (pixel 1, fl_tset's)
        if (FL_IK0 != 16*((16+8*FL_IT0-16)/16)) | (FL_IK1 != 16*((16+8*FL_IT1+8-16)/16)) | (FL_IK1 > FL_TKEY)
        error "msx/v9k/v9text.asm: FL_IK0-FL_IK1 are not the store's rows under T's rows FL_IT0-FL_IT1"
        endif
RTX_CB:    equ RTXRAM           ; 21: a command's registers (R#32-R#52)
RTX_T0:    equ RTXRAM+21        ; a wait's first VBL (vbl_count)
RTX_VT:    equ RTXRAM+22        ; the last VBL seen (fl_step)
RTX_KEY:   equ RTXRAM+23        ; 2: the store's next key
RTX_END:   equ RTXRAM+25        ; 2: the keys' end
RTX_JSV:   equ RTXRAM+27        ; 2: r0_stload's jump, kept while v9_mapset runs
RTX_RET:   equ RTXRAM+29        ; a RET: r0_stload's while v9_mapset runs
RTX_MODE:  equ RTXRAM+30        ; restart's mode (0 the front, 4 the next round; m2r2: 8 D4's start, its intro owed;
                                ; m2r4: 8 after map 2's game over with a record, the front's mode 4: the name entry)
RTX_W:     equ RTXRAM+31        ; (m2r2) 11: m2w, page 0's v9_pic jump's target on map 2 (fl_hook)
RTX_M:     equ RTXRAM+42        ; (m2r2) 15: m2m, page 0's mul16 jump's
RTX_R:     equ RTXRAM+57        ; (m2r2) 5: m2r, page 0's v9_round jump's
RTX_IR:    equ RTXRAM+62        ; (m2r2) 2: v9_round's return in FAR30's v9b_isr (vbi_r), for fl_pic
        if RTX_IR+2 > RTXRAM+RTX_LEN
        error "msx/v9k/v9text.asm: RTXRAM overflows"
        endif

fl_go:                          ; a round's end, FL_CLEAR (interrupts on, the V9990's as in play)
        ld a,(flow)             ; (m2r2) map 2's game over (fl_pic's FL_M2OV): m2_over, then the record as before
        cp FL_M2OV
        jp z,m2_over
        call sc_off             ; (m2r5) v9_pic's HUD call back (STAGE CLEAR's sprites stay in the picture the closing shuts)
        ld a,(st_map)           ; (m2r2) map 2's end: its shutters off, its own closing (m2_eclose: its columns and its
        dec a                   ; black)
        jr z,flg_e1
        call fl_unhk
        call m2_eclose
        jr flg_e2
flg_e1: ld a,FAR30_BANK         ; the closing shutter with its $30 (v9b_eclose: map 1's, as before)
        ld hl,FAR_AT+42
        call fx_far
flg_e2: call sc_rest             ; (m2r5) STAGE CLEAR's colours back (the display black)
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
        ld hl,(V9_STEND)        ; (m2fix) no store key in map 2's end texts: RTX_KEY = RTX_END = V9_STEND + 1 (+ 2 when
        inc hl                  ; that is FL_IK0), where fl_key's chain cannot start (it goes on from a range that ends
        ld a,l                  ; at V9_STEND or at FL_IK0). V9_STEND is CELLBUF's word here, not a set-up's: 0 at the
        xor FL_IK0 & 0FFh       ; van's end, so the 0 set above sent the store's keys 0-31 and 80-223 into T's rows 0-3
        or h                    ; and 10-26 over the texts' black (test ROM 46: map 2's tiles, scrambled, between the
        jr nz,flg_e3            ; text rows)
        inc hl
flg_e3: ld (RTX_KEY),hl
        ld (RTX_END),hl
        call fl_v9fr            ; (EQ1) a whole frame of the closing's black before T is made: round 5's D lies on T's own rows of names, and
                                ; a display-off that the sound held over a frame's start leaves D shown till the next (in the 5 VBLs below)
        call fl_tset            ; map 2's end: its clear text (MAME's r4n; "ROBOCOP upholds the law.", BONUS 20000) and
        ld c,5                  ; its points, then the front (docs/V9990_MAP2_PLAN.md T4), through the name entry after a
                                ; record (m2r5: m2_rec, RTX_MODE 8; none: 0, restart as before)
        call fl_wait
        ld c,0
        call fl_text
        call fl_step
        call fl_dofw            ; (EQ1) a whole frame of black before what follows changes the page (map 3's end: the front's views)
        ld hl,r4_end35          ; (jy2) the clear's points, and map 4's end: FAR35's (msx/v9k/v9map4.asm: the front, never
        call f35                ; back here); (12 bytes as before, so that nothing after them moves)
        jp fb_go                ; (bn2) map 2's: the shooting bonus round next (msx/v9k/v9bflow.asm)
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
        call fl_v9fr            ; (m2fix) a frame of the V9990's begun with the display off before map 2's palette goes in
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
        call fl_tseti           ; T black on map 2's palette, its pens, the display on (m2ts: T's rows without the intro's
                                ; glyphs on one black pattern, fl_tfree: their keys in its frames)
        ld c,12                 ; its first character 13 VBLs after the black's first (MAME's 5603)
        call fl_wait
        ld c,1
        call fl_text
        call fl_step            ; (its last VBL shown: READY? next, MAME's 5681)
        call fl_dofw            ; (EQ1) and a whole frame of it before T's rows and pens change
flg1:   call fl_key             ; the keys left (fl_key's chain: to the store's end, then T's rows without glyphs)
        jr c,flg1
        ld hl,FL_IK0            ; (m2ts) then the store's rows under the intro's glyphs only
        ld (RTX_KEY),hl
        ld hl,FL_IK1
        ld (RTX_END),hl
flg2:   call fl_key
        jr c,flg2
        call fl_treg            ; map 2's pens and R#17-R#18 back
        call fl_hook            ; (m2r2) map 2's shutters on (page 0's v9_pic and mul16 jumps: msx/v9k/v9text.asm's end)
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
        ld a,9                  ; mode 2 here, then restart on at rs_det, msx/game.asm); (m2r4) 8: the same clear (the
                                ; MSX2 edition's x_rs_clr keeps st_carry and the energy for modes 2-4), front_mode 4,
                                ; rs_det's front: x_front's name entry (msx/far15.asm bt_entry), then the attract
        out (V9_SEL),a
        xor a
        out (V9_REG),a
        ld a,7
        out (V9_INT),a
        ld a,2
        ld (V9_HOLD),a
        ld a,(RTX_MODE)         ; (m2ts2) the next round's restart (4: map 1's clear into round 2) runs no snd_init here:
        cp 4                    ; the chips are silent from the clear's $01 through the intro, and gameinit's snd_init (its
        jr z,flr0               ; x_snd_init, 11 frames on, the interrupts still off) writes every chip from that state
        ld a,SND_BANK
        call map8
        call snd_init
flr0:   ld a,SPR_BANK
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
        xor a                   ; (m2r4) and cleared: m2_over's 8 is no D4 start's intro owed (fl_d4i) at the next round
        ld (RTX_MODE),a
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
        ld hl,(RTX_KEY)         ; (m2ts) the intro's chain: a range ending at the store's end goes on with keys 0 to
        ld de,(RTX_END)         ; FL_IK0 - 1, one ending at FL_IK0 with FL_IK1 to FL_TKEY - 1 (T's rows without the
        or a                    ; intro's glyphs, fl_tfree); any other range ends there
        sbc hl,de
        jr c,flk1
        ld hl,(V9_STEND)
        or a
        sbc hl,de
        ld hl,0
        ld bc,FL_IK0
        jr z,flk0
        ld hl,FL_IK0
        or a
        sbc hl,de
        jr nz,flk9
        ld hl,FL_IK1
        ld bc,FL_TKEY
flk0:   ld (RTX_KEY),hl
        ld (RTX_END),bc
        jr fl_key
flk9:   or a
        ret
flk1:   add hl,de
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

fl_tfree:                       ; (m2ts; the display off, T black) T's name rows 0-26 but FL_IT0-FL_IT1 on pattern FL_IBLK
        ld de,0C000h            ; (7C000h: layer A's names, 128 bytes a row, as fl_tset's): the same black picture,
        ld bc,27*256            ; their store rows free for the keys (C the row)
ftf1:   ld a,c
        cp FL_IT0
        jr c,ftf2
        cp FL_IT1+1
        jr c,ftf4
ftf2:   push bc
        ld a,7
        di
        call r0_wadri
        ei
        ld b,32
ftf3:   ld a,FL_IBLK & 0FFh
        out (V9_VRAM),a
        ld a,FL_IBLK >> 8
        out (V9_VRAM),a
        djnz ftf3
        pop bc
ftf4:   ld hl,128
        add hl,de
        ex de,hl
        inc c
        djnz ftf1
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
        call fl_tsn
fl_ton: call fl_ce
        ld b,082h               ; the display on
        jr flr8
fl_tseti:                       ; (m2ts) fl_tset for round 2's intro: T's rows without its glyphs on FL_IBLK (fl_tfree)
        call fl_tsn             ; before the display is on (a name half written would show another pattern for a frame)
        call fl_tfree
        jr fl_ton
fl_tsn: call fl_doff            ; (fl_tset's but the display on)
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
        ret
fl_dofw: call fl_doff           ; (EQ1) the display off, then fl_v9fr: map 1's order at its clear text's end, for the texts of
                                ; rounds 2, 4 and 5 too (test ROM 59 changed their page, pens or scroll at once)
fl_v9fr:                        ; (m2fix) after fl_doff: the V9990's display period (VR 0, P#5 bit 6), its vertical blank
        ld bc,3*256             ; (VR 1, in which the frame starts and takes R#8's display bit: openMSX's
flv1:   ld de,0                 ; V9990::frameStart), then the next frame's display period (VR 0), each wait capped at
flv2:   in a,(V9_STAT)          ; 65,536 polls. Test ROM 46: map 1's black text screen was shown once in map 2's palette
        and 40h                 ; (pixel 1 = entry 17, red), its 192 writes in the blank after the frame's start, the
        cp c                    ; display off only from the next frame
        jr z,flv3
        dec de
        ld a,d
        or e
        jr nz,flv2
flv3:   ld a,c
        xor 40h
        ld c,a
        djnz flv1
        ret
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
        dw 000FFh, 01111h, 0    ; WM (HV1: layer A's half alone), FC (pixel 1), BC
        db 20h                  ; OP: LMMV
fl_tblk: dw 0,0, 0,16, 256,216  ; T: layer A's lines 16-231
fl_pblk: db 0,0,0               ; black
fl_prw:  db 28,2,7, 28,28,28    ; the arcade's red (230,17,56) and white (230,230,230), 5 bits

; --- (m2r2, 2026-12-13) map 2's shutters: the round's opening, a new life's closing and opening, the game over and the
; end's closing on the V9990 as FAR30's map-1 shutters (msx/v9k/v9boot.asm v9b_open, v9b_lclose, v9b_lopen, v9b_over,
; v9b_eclose: those stay map 1's, byte for byte), with map 2's own parts: C and D composed from layer A's names as the
; V9990 shows them (m2_comp: map 2's 64-row columns, both layers at camxw and camyw mod 512; map 1's compose reads map
; 1's column stream), D's names on layer A's rows 28-54 (zeros in every map-2 column, zeros again after) shown with
; SCAY 224 (map 1's rows 0-26 are map 2's play), D's black pixel 5 (entry 5, (3, 2, 0): the darkest colour every map-2
; scene and band holds; map 1's pixel 1 is map 2's dark olive (4, 4, 2), and no entry of bank 0 is black in scenes 0-2),
; the backdrop entry 5 while the display is off between a new life's closing and opening (map 1's 17 is map 2's red),
; the game over on every pen of bank 0 black (nothing else shown), and layer A's view back at camyw mod 512 with the
; table. FAR30's steps that know no map (the masked cells, the frames, the rows copied from C, the store's keys, the
; texts' sprites) through its exports (msx/v9k/v9ram.inc M2X).
; - On map 2 only (map 1 at zero cost: nothing here runs before map 1's clear): fl_hook (map 1's clear, after map 2's
;   set; D4's start) points page 0's v9_pic and mul16 jumps at RTXRAM's m2w and m2m, fl_unhk points them back (map 2's
;   end, its game over: the front next); a reset copies the renderer again (msx/v9k/v9boot.asm v9_cold).
;   - m2w: after each picture, fl_pic: the round's opening (msx/game.asm go_v9op: m2_open, then go_v9oq, past FAR30's), a
;     new life's opening (mn_pic with V9_HOLD set: m2_lopen, then mn_lq), the game over (FL_OVER: FL_M2OV, which
;     msx/far2.asm x_flow_go's xfg_v0 brings to fl_go: m2_over, then the record as before).
;   - m2m: FAR30's v9b_lclose (msx/cold_far.asm sd_life) runs to its vcl2's compose, whose first mul16 comes from vo_cmpr
;     (camxw is 256 on: a column of the stream in every view; nothing shown changed yet): m2_lcl from there, then back to
;     sd_life (FAR30's frames dropped).

FL_M2OV:   equ 3                ; flow: map 2's game over (fl_pic, from FL_OVER)
M2_C:      equ 256              ; FAR30's C and D (msx/v9k/v9boot.asm VO_C, VO_D, VO_DPAT: its checks)
M2_D:      equ 512
M2_DPAT:   equ 2048
M2_DROW:   equ 28               ; D's first name row (SCAY 224)
M2_DEND:   equ M2_DPAT+27*32    ; (m2dth) past D's names (27 rows of 32)
M2_DNK:    equ 6                ; (m2dth) the closing's first frame: D's first rows named with the interrupts off (m2_dnmk)
M2_DK:     equ 7                ; (m2dth) the opening's end: the view's first D rows zeroed with the interrupts off (m2_dclv)
; (m2dth2) m2_chase: a D row r (28 + k) is zeroed in D's last frame once the timer (E6h-E7h, 3.911 us a count) is
; M2_CHT0 + M2_CHTK k past the picture's start, read just after P#5's VR (the vertical non-display period, the borders
; included: the datasheet p. 76) is seen to fall: the row's 8 lines from line 8k and M2_CHM more, 1368 / 21477270 s a line
; (16.286 counts; M2_CHTK a row over 8 of them, so the margin grows with k). No row is started past the end, M2_CHEA
; past the last timer read before a VR still 1 (the next VI is 212 lines past the picture's start, so later than that
; read by 212 lines or more): a van's row (0.65 ms) ends 0.2 ms or more before the VI, so the chase adds no more than a
; row's rest to the switch's time whatever the interrupts do. When a new life's cells out of the cache (2-3.5 ms) end
; past VR's fall, that read is m2_chv's stamp at the VI: the end 3.2 ms sooner, fewer rows (m2_dclv the rest). Its bytes
; are the compose's (m2_comp's: not run from D's last frame to m2_dclv's end).
M2_CHM:    equ 16               ; the margin past a row's last line, in lines
M2_CHT0:   equ (8+M2_CHM)*16+(8+M2_CHM)*286/1000+1
M2_CHTK:   equ 131
m2_ch0:    equ M2V_CMP          ; word: the timer at D's last frame's VI (m2_chv's stamp), then the chase's end
m2_cha:    equ M2V_CMP+2        ; VR at the stamp (m2_chv), then the first row m2_chase zeroes (m2_cha to m2_chn - 1
m2_chn:    equ M2V_CMP+3        ;   done; m2_dclv skips them); the next one
m2_chl:    equ M2V_CMP+4        ; the last one
m2_cht:    equ M2V_CMP+5        ; word: the next one's time (the timer's count)
M2_CHK:    equ 18               ; the last row m2_chase zeroes: 28 + M2_CHK (10.7 ms past the picture's start)
M2_CHEA:   equ 212*16+212*286/1000-218          ; the end: 212 lines less 0.85 ms (a van's row and 0.2 ms) past the last VR 1
M2_CHVW:   equ 1000             ; VR's fall waited for 3.9 ms past the stamp at most (the blank: 50 lines, 815 counts)
M2_CHV:    equ 10               ; the chase's rows from the view's top past which m2_dclv keeps the interrupts on
        if (M2_CHTK*125 < 16286) | (m2_cht+2 > M2V_CMP+8) | (M2_CHT0 < 391) | (M2_CHEA < M2_CHT0+M2_CHK*M2_CHTK)
        error "msx/v9k/v9text.asm: m2_chase's count a row under 8 lines, its end before its last row, or its bytes past the compose's"
        endif
M2_BLK:    equ 0                ; the backdrop between a new life's closing and opening: (m2dth) entry 0, map 2's black
; (m2dth) The shutters' black. Test ROM 47 covered the window with pixel 5, entry 5's own colour: (3, 2, 0) on the streets
; and (9, 7, 4) in the van's arena, brown on screen (the user, 2026-12-17: "o fechamento e abertura da janela sempre deve
; ter o fundo preto como no arcade"). Bank 0 has no other black on the streets (entry 0 is clear on both layers), so there
; entry 5 is black while the shutters run: in the blank's scene run (SWRAM + 3: entries 3-15, which the blank writes at
; every VBL; no band writes entry 5) from a closing's first rows, READY? and a new life's opening to the shutter's switch,
; then the scene's again (scn_ptr's record). The arena's bank (Way A's record, from its switch) has entry 10 black in every
; band: the cover is pixel 10 there (forced black too: the van's hit flash paints entries 9-15).
M2_KSW:    equ SWRAM-6          ; entry n's 3 bytes in the blank's scene run at M2_KSW + 3 n (SWRAM + 3: entry 3)
M2_SCPD:   equ M2_SCNP-1        ; (m2dth) scn_pend
VN_M2REC:  equ tc_slot+M2_VREC  ; (m2dth) Way A's VV_REC (msx/v9k/v9van.asm)
VN_M2PH:   equ VN_M2REC+M2_VPH  ; (m2dth) Way A's VV_PH, VV_K, VV_R0, VV_DH, and m2dth's kept bytes and marker
VN_M2K:    equ VN_M2REC+M2_VK
VN_M2R0:   equ VN_M2REC+M2_VR0
VN_M2DH:   equ VN_M2REC+M2_VDH
VN_M2SV:   equ VN_M2REC+M2_VSV
VN_M2MK:   equ VN_M2REC+M2_VMK
        if (M2_VVR1 < M2_DROW) | (M2_VVR1 >= M2_DROW+27) | (M2_VVR1+M2_VVH > 64) | (M2_VVPB < M2_DEND)
        error "msx/v9k/v9text.asm: the van's wheel frame 1 off D's rows, or its patterns in D's names (m2dth)"
        endif
m2_fx:     equ M2V_CMP          ; the compose's fine x, first column, first row, fine y, tile column, tile row, the
m2_c0:     equ M2V_CMP+1        ;   row's first line on the window, its lines (FAR30's vo_comp's bytes: not run on map 2)
m2_r0:     equ M2V_CMP+2
m2_fy:     equ M2V_CMP+3
m2_t:      equ M2V_CMP+4
m2_k:      equ M2V_CMP+5
m2_y:      equ M2V_CMP+6
m2_ny:     equ M2V_CMP+7
m2_sy:     equ M2V_T            ; (vo_t: no frame waited during the compose) the row's first source line
M2_JPRI:   equ pcm_s+14         ; (EQ1) the effect that plays: its priority (msx/sound.asm PS_PRI)
M2_NB:     equ COLQ+80h         ; (EQ1) 128: the compose's row of names (COLQ is empty then: the last picture is shown, the shutter's
        if ((M2_NB & 255) != 80h) | (M2_NB+128 > HUDG)          ; list comes after)
        error "msx/v9k/v9text.asm: M2_NB is not the upper half of a page of COLQ's"
        endif

fl_hook:                        ; map 2's shutters on (any caller; page 0 on its RAM meanwhile, the interrupts off): page
        ld a,i                  ; 0's v9_pic and mul16 jumps at m2w and m2m, their own targets kept in m2w's and m2m's
        push af                 ; operands
        di
        in a,(0A8h)
        push af
        or 3
        out (0A8h),a
        ld hl,(r0_pic+1)
        ld de,RTX_W
        or a
        sbc hl,de
        jr z,flh9               ; (on already)
        ld hl,flh_w
        ld bc,flh_e-flh_w
        ldir
        ld hl,(r0_pic+1)
        ld (RTX_W+1),hl
        ld hl,(r0_mul16+1)
        ld (RTX_M+11),hl
        ld hl,(r0_round+1)
        ld (RTX_R+1),hl
        ld a,FAR30_BANK         ; vo_cmpr's return from mul16 (FAR30's vcm_mr), v9b_isr's from v9_round (vbi_r)
        ld hl,M2X_VCM
        call fx_far
        ld a,l
        ld (RTX_M+3),a
        ld a,h
        ld (RTX_M+8),a
        ld (RTX_IR),de
        ld hl,RTX_W
        ld (r0_pic+1),hl
        ld hl,RTX_M
        ld (r0_mul16+1),hl
        ld hl,RTX_R
        ld (r0_round+1),hl
        ld hl,0                 ; (m2ts2) no store keys owed (m2s_tick) till a round's opening's end
        ld (M2S_K),hl
        ld a,(V9P_HUDC+1)       ; (m2r4) v9_pic's HUD call to m2_hud (FAR34), when it is map 1's as assembled
        cp FAR30_BANK
        jr nz,flh9
        ld hl,(V9P_HUDC+3)
        ld de,FAR_AT+15
        or a
        sbc hl,de
        jr nz,flh9
        ld a,FAR34_BANK
        ld (V9P_HUDC+1),a
        ld hl,FAR_AT+21
        ld (V9P_HUDC+3),hl
flh9:   pop af
        out (0A8h),a
        pop af
        ret po
        ei
        ret
fl_unhk:                        ; map 2's shutters off: page 0's jumps back
        ld a,i
        push af
        di
        in a,(0A8h)
        push af
        or 3
        out (0A8h),a
        ld hl,(r0_pic+1)
        ld de,RTX_W
        or a
        sbc hl,de
        jr nz,flh9              ; (off already)
        ld hl,(RTX_W+1)
        ld (r0_pic+1),hl
        ld hl,(RTX_M+11)
        ld (r0_mul16+1),hl
        ld hl,(RTX_R+1)
        ld (r0_round+1),hl
        ld a,(V9P_HUDC+1)       ; (m2r4) v9_pic's HUD call back to FAR30's v9h_hud
        cp FAR34_BANK
        jr nz,flh9
        ld a,FAR30_BANK
        ld (V9P_HUDC+1),a
        ld hl,FAR_AT+15
        ld (V9P_HUDC+3),hl
        jr flh9
flh_w:  call 0                  ; m2w (RTX_W): v9_pic, then fl_pic (FAR34)
        ld a,FAR34_BANK
        ld hl,FAR_AT+9
        jp fx_far
flh_m:  ex (sp),hl              ; m2m (RTX_M): mul16 (RTX_M+11) unless the call is vo_cmpr's (vcm_mr: RTX_M+3, +8),
        ld a,l                  ; then fl_pic (m2_lcl); A and F are mul16's own (msx/v9k/v9r.asm: its ld a,l first)
        cp 0
flh_ml: jr nz,flhm1
        ld a,h
        cp 0
flhm1:  ex (sp),hl
        jp nz,0
flh_mj: jr flh_w+3
flh_r:  call 0                  ; m2r (RTX_R): v9_round (RTX_R+1), then fl_pic (m2_rnd)
        jr flh_w+3
flh_ir: dw 0                    ; RTX_IR: vbi_r
flh_e:
        if (flh_e-flh_w != 33) | (RTX_M != RTX_W+11) | (RTX_R != RTX_M+15) | (RTX_IR != RTX_R+5) | (flh_m-flh_w != 11) | (flh_ml-flh_m != 4) | (flhm1-flh_m != 9) | (flh_mj-flh_m != 13) | (flh_r-flh_w != 26) | (flh_ir-flh_w != 31)
        error "msx/v9k/v9text.asm: m2w and m2m are not RTXRAM's 33 bytes"
        endif

fl_pic:                         ; m2w, m2m and m2r's, by the call under fx_far's return and bank ([SP+4]): vo_cmpr's
        ld hl,4                 ; mul16 (m2_lcl), v9b_isr's v9_round (m2_rnd), else a picture's: the round's opening, a
        add hl,sp               ; new life's or the game over
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld a,(RTX_M+3)
        cp l
        jr nz,flp0
        ld a,(RTX_M+8)
        cp h
        jp z,m2_lcl
flp0:   ld de,(RTX_IR)
        or a
        sbc hl,de
        jr z,m2_rnd
        ld a,(V9_HOLD)
        ld hl,flow
        or (hl)
        ret z                   ; (the play)
        ld hl,8                 ; the picture's caller in msx/game.asm: [SP+8] (fx_far's return and bank, frame.asm's
        add hl,sp               ; picture's return and slot under it)
        ld e,(hl)
        inc hl
        ld d,(hl)
        push hl
        ld hl,go_v9op
        or a
        sbc hl,de
        pop hl
        jr nz,flp1
        ld (hl),go_v9oq/256     ; the round's opening: m2_open, then past FAR30's
        dec hl
        ld (hl),go_v9oq&255
        jp m2_open
flp1:   push hl
        ld hl,mn_pic+3
        or a
        sbc hl,de
        pop hl
        ret nz
        ld a,(V9_HOLD)
        or a
        jr z,flp2
        ld (hl),mn_lq/256       ; a new life's opening (the closing held the display): m2_lopen, then past FAR30's
        dec hl
        ld (hl),mn_lq&255
        jp m2_lopen
flp2:   ld a,(flow)             ; the game over: FL_M2OV for x_flow_go (fl_go)
        cp FL_OVER
        ret nz
        ld a,FL_M2OV
        ld (flow),a
        ret

m2_rnd:                         ; the round's start on map 2 (m2r, interrupts off: v9b_isr's); (EQ1) the backdrop is entry 0
                                ; already (msx/v9k/v9boot.asm v9s_bd)
        call m4_rnd             ; (m2dth) a new life in the van's fight with the van in layer A: Way A's state as m2_lcl
        ret z                   ; kept it (v9_round's ovf_round ran its first steps again, vh0 and vs0: the van out of
        nop                     ; layer A some 25 pictures, test ROM 47's garbage), and its record's colours (ovf_round's
        ld a,(VN_M2MK)          ; scene check took the street's). (jy2) m4_rnd: ED_PH's test, and map 4's round start
        cp 5Ah
        ret nz
        push bc
        push de
        push hl
        xor a
        ld (VN_M2MK),a
        ld hl,VN_M2SV
        ld de,VN_M2PH           ; VV_PH, VV_K
        ldi
        ldi
        ld de,VN_M2R0           ; VV_R0, VV_NC
        ldi
        ldi
        ldi
        ld de,VN_M2DH           ; VV_DH, VV_DS
        ldi
        ldi
        ld hl,VN_M2REC
        ld (M2_SCNP),hl
        ld a,1
        ld (M2_SCPD),a
        pop hl
        pop de
        pop bc
        ret
m2_vkeep:                       ; (m2dth) a new life's closing in the van's fight: Way A's state kept (VN_M2MK 5Ah) when
        call m4_edph            ; the van is in layer A, else VN_M2MK 0 (before ED_PH its bytes are the tile cache's)
        or a
        ret z
        call m2_van
        ld a,0
        jr nz,m2vk1
        ld hl,VN_M2PH
        ld de,VN_M2SV
        ldi
        ldi
        ld hl,VN_M2R0
        ldi
        ldi
        ldi
        ld hl,VN_M2DH
        ldi
        ldi
        ld a,5Ah
m2vk1:  ld (VN_M2MK),a
        ret
m2_van:                         ; (m2dth) Z: the van in layer A (ED_PH non-zero, Way A past its switch: VV_PH 8 or 9); A
        call m4_edph            ; (jy2: 0 on map 4, whose vehicles' state lies there)
        or a
        jr z,m2vn1
        ld a,(VN_M2PH)
        cp 8
        jr c,m2vn1
        xor a
        ret
m2vn1:  or 1
        ret

m2_pen:                         ; (m2dth) the shutters' pen: A = its entry, DE = its LMMV colour (pixel 10 in the van's
        push hl                 ; arena, Way A's record shown: entry 10 black in its every band; else pixel 5); HL kept
        ld hl,(M2_SCNP)
        ld de,VN_M2REC
        or a
        sbc hl,de
        pop hl
        ld a,5
        ld de,05555h
        ret nz
        ld a,10
        ld de,0AAAAh
        ret
m2_blkw:                        ; (EQ1) till this frame's blank's run is out (hud_st: the line interrupts taken since the VI) or the next
        ld de,2000h             ; VI has come (vo_t: the last frame waited for); 8,192 looks at most (some 80 ms)
mbw1:   ld a,(hud_st)
        or a
        ret nz
        ld a,(V9_VBL)
        ld hl,M2V_T
        cp (hl)
        ret nz
        dec de
        ld a,d
        or e
        jr nz,mbw1
        ret
m2_kblk:                        ; (m2dth) the pen's entry black in the blank's scene run, which writes it at every VBL; (EQ1) in
        call m2_kadr            ; the play that run alone does it, at line V9_IL_BLK of the next blank, past the border
        xor a                   ; (docs/HW_V9990.md rule 7): test ROM 59 also wrote the palette here, right after the VI, while
        ld (hl),a               ; the border is drawn. C = its R#14 for the openings, before which no run comes; A, DE, HL spent
        inc hl
        ld (hl),a
        inc hl
        ld (hl),a
        ret
m2_krst:                        ; (m2dth) the pen's entry the scene's again (scn_ptr's record: entries 1-15 from +35) in the run;
        call m2_kadr            ; (EQ1) which writes it in the next blank
        ex de,hl                ; DE = the run's 3 bytes
        ld a,c
        rrca
        rrca                    ; A = the entry
        ld l,a
        add a,a
        add a,l                 ; 3 x entry
        ld hl,(M2_SCNP)
        add a,35-3
        add a,l
        ld l,a
        jr nc,m2kr1
        inc h
m2kr1:  ld bc,3                 ; HL = the record's 3 bytes
        ldir
        ret
m2_kadr:                        ; HL = the pen's entry's 3 bytes in the blank's scene run, C = the entry x 4 (R#14)
        call m2_pen
        ld l,a
        add a,a
        add a,l                 ; 3 x entry
        add a,M2_KSW & 255
        ld l,a
        ld h,M2_KSW >> 8
        jr nc,m2ka1
        inc h
m2ka1:  call m2_pen
        add a,a
        add a,a
        ld c,a
        ret

fl_d4s:                         ; (D4's start at round 2, msx/gameinit_far.asm) map 2's shutters on, its intro owed
        call fl_hook
        ld a,i
        push af
        di
        in a,(0A8h)
        push af
        or 3
        out (0A8h),a
        ld a,8
        ld (RTX_MODE),a
        jp flh9

fl_d4i:                         ; (D4 builds, msx/rtext.asm x_rt_intro: the round's set-up, page 0 on the BIOS) round 2's
        in a,(0A8h)             ; intro as by play (fl_go's) when D4's start owes it: T, the text, black, the store's
        push af                 ; keys under T again (m2ts: those under no glyph in the intro's frames), map 2's pens
                                ; and R#17-R#18
        or 3
        out (0A8h),a
        ld a,(RTX_MODE)
        cp 8
        jr nz,fld9
        xor a
        ld (RTX_MODE),a
        ld a,(vbl_count)
        ld (RTX_T0),a
        ld (RTX_VT),a
        ld hl,0                 ; (no store's key before T's: all sent at the set-up)
        ld (RTX_KEY),hl
        ld (RTX_END),hl
        call fl_tseti           ; T black on map 2's palette, its pens, the display on (m2ts: T's rows without the intro's
                                ; glyphs on one black pattern, fl_tfree)
        ld hl,0                 ; (m2ts) their keys again in the intro's frames: 0 to FL_IK0 - 1, then (fl_key's chain)
        ld (RTX_KEY),hl         ; FL_IK1 to FL_TKEY - 1
        ld hl,FL_IK0
        ld (RTX_END),hl
        ld c,12                 ; its first character 13 VBLs after the black's first (as by play)
        call fl_wait
        ld c,1
        call fl_text
        call fl_step
        call fl_dofw
fld0:   call fl_key             ; (m2ts) the chain's keys left, then those under the intro's glyphs again
        jr c,fld0
        ld hl,FL_IK0
        ld (RTX_KEY),hl
        ld hl,FL_IK1
        ld (RTX_END),hl
fld1:   call fl_key
        jr c,fld1
        call fl_treg
fld9:   pop af
        out (0A8h),a
        ret

m2f:    ld a,FAR30_BANK         ; HL = a FAR30 export (M2X), its argument in C
        jp fx_far

m2_rdyw:                        ; the last picture's upload (VO_RDY 0), 60 frames at most
        ld a,(vbl_count)
        ld c,a
        ld b,60
m2rw1:  ld a,(v9_ready)
        or a
        ret z
        ld a,(vbl_count)
        cp c
        jr z,m2rw1
        ld c,a
        djnz m2rw1
        ret

m2_ioff:                        ; (interrupts off) the V9990's interrupts off, its flags cleared
        ld a,9
        out (V9_SEL),a
        xor a
        out (V9_REG),a
        ld a,7
        out (V9_INT),a
        ret
m2_ion:                         ; (interrupts off) its flags cleared, IEV and IEH (the bands)
        ld a,7
        out (V9_INT),a
        ld a,9
        out (V9_SEL),a
        ld a,3
        out (V9_REG),a
        ret

m2_rad:                         ; (interrupts off) layer A on D: R#17-R#20 224, 0, 0, 0 (D's names on rows 28-54)
        ld a,17
        out (V9_SEL),a
        ld a,M2_DROW*8
        out (V9_REG),a
        xor a
        out (V9_REG),a
        out (V9_REG),a
        out (V9_REG),a
        ret
m2_rap:                         ; (interrupts off) layer A's own view: R#17-R#18 page 0's nyreg (msx/v9k/v9ovf.asm
        ld a,17                 ; cam_regs2's camyw mod 512; m2dth: the van's in its fight, msx/v9k/v9van.asm vr0),
        out (V9_SEL),a          ; R#19-R#20 nxreg's
        ld hl,(M2_NYREG)
        ld a,l
        out (V9_REG),a
        ld a,h
        and 1
        out (V9_REG),a
        ld hl,(nxreg)
        ld a,l
        out (V9_REG),a
        ld a,h
        out (V9_REG),a
        ret

m2_wadr:                        ; the VRAM write address A:DE (A = bits 18-16), the interrupts on after
        push af
        di
        xor a
        out (V9_SEL),a
        jr m2ad1
m2_wadrd:                       ; (m2dth) m2_wadr with the interrupts left as they are (off: m2_dnmk's and m2_drzd's)
        push af
        xor a
        out (V9_SEL),a
        ld a,e
        out (V9_REG),a
        ld a,d
        out (V9_REG),a
        pop af
        out (V9_REG),a
        ret
m2_radr:                        ; the VRAM read address A:DE (R#3-R#5)
        push af
        di
        ld a,3
        out (V9_SEL),a
m2ad1:  ld a,e
        out (V9_REG),a
        ld a,d
        out (V9_REG),a
        pop af
        out (V9_REG),a
        ei
        ret

m2_cb0: ld hl,RTX_CB            ; the command's 21 bytes zeroed
        ld b,21
m2cb1:  ld (hl),0
        inc hl
        djnz m2cb1
        ret
m2_go:  ld (RTX_CB+20),a        ; A = OP: RTX_CB's command (vo_go's: every register written, the engine idle first)
        ld a,0Ch
        ld (RTX_CB+13),a        ; LOP: the source
        ld hl,000FFh
        ld (RTX_CB+14),hl       ; WM: layer A's half alone (HV1)
        call fl_ce
        di
        ld a,32
        out (V9_SEL),a
        ld hl,RTX_CB
        ld bc,21*256+V9_REG
        otir
        ei
        ret
m2_fill:                        ; LMMV: HL = the first line, B lines, 256 wide, DE = the colour (FC)
        push de
        push hl
        push bc
        call m2_cb0
        pop bc
        pop hl
        ld (RTX_CB+6),hl        ; DY
        ld a,1
        ld (RTX_CB+9),a         ; NX 256
        ld a,b
        ld (RTX_CB+10),a        ; NY
        pop de
        ld (RTX_CB+16),de       ; FC
        ld a,20h
        jp m2_go

m2_c64: ld a,l                  ; A = (HL / 8) mod 64
        srl h
        rra
        srl h
        rra
        srl h
        rra
        and 63
        ret

m2_comp:                        ; HL = C's or D's first line: layer A's view composed there, as the V9990 shows it (its
        push hl                 ; names at 7C000h: column (X / 8 + t) mod 64 at x 8 t - X mod 8, row (Y / 8 + k) mod 64
        ld b,212                ; at y 8 k - Y mod 8, X and Y its scroll; window lines 0-211): first all 0, then each name
        ld de,0                 ; not 0 by LMMM from its pattern ((n mod 32) x 8, (n / 32) x 8: map 2's are 0-63)
        call m2_fill
        pop hl
        ld (M2V_CD),hl
        ld a,(nxreg)            ; (m2dth) X and Y as shown: R#19-R#20 (nxreg) and R#17-R#18 (page 0's nyreg), the
        ld (m2_fx),a            ; camera's on the streets (camxw, camyw mod 512), the van's in its fight (test ROM 47's D
        ld a,(nxreg+1)          ; was the camera's there: no van in the closing)
        ld (m2_c0),a
        ld hl,(M2_NYREG)
        ld a,l
        and 7
        ld (m2_fy),a
        call m2_c64
        ld (m2_r0),a
        xor a
        ld (m2_k),a
m2cr:   ld a,(m2_k)             ; row k: its window lines and its source's first line
        or a
        jr nz,m2cr1
        ld a,(m2_fy)            ; (row 0: its lines fy to 7 at 0)
        ld (m2_sy),a
        ld c,a
        ld a,8
        sub c
        ld (m2_ny),a
        xor a
        ld (m2_y),a
        jr m2cr3
m2cr1:  add a,a
        add a,a
        add a,a
        ld hl,m2_fy
        sub (hl)
        cp 212
        ret nc                  ; (past the window: done)
        ld (m2_y),a
        ld c,a
        ld a,212
        sub c
        cp 8
        jr c,m2cr2
        ld a,8
m2cr2:  ld (m2_ny),a
        xor a
        ld (m2_sy),a
m2cr3:  call fl_ce              ; (EQ1; docs/HW_V9990.md rule 10) row (m2_r0 + m2_k) mod 64's 64 names whole into RAM: no command
        ld a,(m2_r0)            ; running, an address of its own, one run; then the row's commands, as rounds 4 and 5
        ld hl,m2_k              ; (msx/v9k/v9shut4.asm s4_rd). Test ROM 59 set the address while the last row's last command
        add a,(hl)              ; could still run, and read a name, ran its command and read on
        and 63
        ld c,a
        call m2_dza             ; A:DE = 7C000h + 128 x the row
        call m2_radr
        ld hl,M2_NB
        ld bc,128*256+V9_VRAM
        inir
        xor a
        ld (m2_t),a
m2ct:   ld a,(m2_c0)            ; tile t's: column (c0 + t) mod 64 (M2_NB's low byte is 80h)
        ld hl,m2_t
        add a,(hl)
        add a,a
        or M2_NB & 255
        ld l,a
        ld h,M2_NB >> 8
        ld e,(hl)
        inc l
        ld d,(hl)
        ld a,d
        cp M2_DPAT/256          ; (m2r3) D's names (2048 on, rows 28-54: m2_dblk writes them before both openings'
        jr nc,m2ct4             ; compose, and this view can show those rows) are the play's zeros there; read as
        or e                    ; tiles they put D's black into C (m2r2's life.png, frame 150: x 128-255, lines 0-140)
        call nz,m2_tile
        jr m2ct2
m2ct4:  cp M2_DEND/256          ; (m2dth) D's are 2048 to M2_DEND - 1 only: the van's (M2_VVPB on) are composed
        jr c,m2ct2
        jr nz,m2ct5
        ld a,e
        cp M2_DEND & 255
        jr c,m2ct2
m2ct5:  call m2_tile
m2ct2:  ld hl,m2_t
        inc (hl)
        ld a,(hl)
        cp 33
        jr c,m2ct
        ld hl,m2_k
        inc (hl)
        jp m2cr
m2_tile:                        ; DE = tile t's name (row k): its part by LMMM (msx/v9k/v9boot.asm vcm7's)
        push de
        call m2_cb0
        pop de
        ld a,e                  ; SY = (n / 32) x 8 + the row's first source line
        and 0E0h
        ld l,a
        ld h,d
        srl h
        rr l
        srl h
        rr l
        ld a,(m2_sy)
        add a,l
        ld l,a
        jr nc,m2ti1
        inc h
m2ti1:  ld (RTX_CB+2),hl
        ld hl,(M2V_CD)          ; DY = C's or D's + y
        ld a,(m2_y)
        add a,l
        ld l,a
        jr nc,m2ti2
        inc h
m2ti2:  ld (RTX_CB+6),hl
        ld a,(m2_ny)
        ld (RTX_CB+10),a        ; NY
        ld a,e                  ; SX: (n mod 32) x 8
        and 31
        add a,a
        add a,a
        add a,a
        ld e,a
        ld a,(m2_t)
        or a
        jr nz,m2ti3
        ld a,(m2_fx)            ; t 0: from fx, 8 - fx wide, at x 0
        ld c,a
        add a,e
        ld (RTX_CB+0),a
        ld a,8
        sub c
        ld (RTX_CB+8),a
        jr m2ti5
m2ti3:  cp 32
        jr nz,m2ti4
        ld a,(m2_fx)            ; t 32: fx wide at 256 - fx (fx 0: not shown)
        or a
        ret z
        ld (RTX_CB+8),a
        neg
        ld (RTX_CB+4),a
        ld a,e
        ld (RTX_CB+0),a
        jr m2ti5
m2ti4:  add a,a                 ; 8 t - fx, 8 wide
        add a,a
        add a,a
        ld hl,m2_fx
        sub (hl)
        ld (RTX_CB+4),a
        ld a,e
        ld (RTX_CB+0),a
        ld a,8
        ld (RTX_CB+8),a
m2ti5:  ld a,40h                ; LMMM
        jp m2_go

m2_dnam:                        ; D's names on layer A's rows 28-54 (row 28 + r, column c: pattern 2048 + 32 r + c)
        ld hl,M2_DPAT
        ld c,0
        jr m2dn0
m2_dnmk:                        ; (m2dth) the same, the first M2_DNK rows with the interrupts kept off (m2_dshow's DI, from
        ld hl,M2_DPAT           ; the VI: 6 rows in about 2 ms, in the V9990's blank as m2_sh0's DI was), the others on
        ld c,M2_DNK
        jr m2dn0
m2_dclr:                        ; those rows 0 again (map 2's columns' zeros)
        ld hl,0
        ld c,0
m2dn0:  ld de,0C000h+M2_DROW*128
        ld b,27
m2dn1:  push bc
        ld a,c
        or a
        ld a,7
        jr z,m2dn5
        call m2_bli
        call m2_wadrd           ; (m2dth) the interrupts still off
        pop bc
        dec c
        push bc
        jr m2dn6
m2dn5:  call m2_wadr
m2dn6:  ld bc,32*256+V9_VRAM
m2dn2:  out (c),l
        out (c),h
        ld a,h
        or l
        jr z,m2dn3
        inc hl
m2dn3:  djnz m2dn2
        ld a,e
        add a,128
        ld e,a
        jr nc,m2dn4
        inc d
m2dn4:  pop bc
        djnz m2dn1
        ret

m2_bli:                         ; (EQ1) between two rows named with the interrupts off (from the VI to line 248 or so): the blank's line's
        in a,(V9_INT)           ; interrupt, if it waits (alone: no frame's), served as the dispatcher would (msx/v9k/v9boot.asm
        and 3                   ; v9_vecst), so that the blank's runs go out in the blank. Test ROM 59: at the closing's rows' end, 120
        cp 2                    ; palette bytes in the upper border, which is drawn (docs/HW_V9990.md rule 7). A = 7 after; BC, DE,
        ld a,7                  ; HL kept
        ret nz
        push bc
        push de
        push hl
        in a,(0A8h)
        push af
        or 3
        out (0A8h),a
        call r0_irq
        pop af
        out (0A8h),a
        pop hl
        pop de
        pop bc
        ld a,7
        ret
m2_dclv:                        ; D's names off with layer A on its own view (m2_rap's): its rows from the view's top,
        ld hl,(M2_NYREG)        ; each before the picture's lines reach it (as m2_dshow's), then the others; called with
                                ; the interrupts off (m2_sh0's DI), it turns them on (m2dth)
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,h
        and 63
        ld c,a                  ; C = the view's top row (nyreg / 8)
        ld a,(m2_cha)           ; (m2dth2) none with the interrupts off when m2_chase did the view's first M2_CHV rows:
        ld b,a                  ; the next is shown from line 8 M2_CHV - 7 or later (8 ms after the VI), and the chase
        ld a,(m2_chn)           ; may have held the switch past the VI (a row at most), so that the blank's run (it
        sub b                   ; waits for the EI) keeps its time
        ld l,0
        cp M2_CHV
        jr nc,m2dv0
        ld l,M2_DK              ; (m2dth) L = the rows still to zero with the interrupts off (m2_sh0's DI from the VI:
m2dv0:  ld b,64
m2dv1:  ld a,c                  ; 7 rows by 2.3 ms after it, in the V9990's blank as its table's upload was), so that no
        sub M2_DROW             ; interrupt holds the view's first rows past the beam (test ROM 47's table first, then an
        cp 27                   ; interrupt: a row of D at the view's top for a frame; m2dth's first build, its rows on
        jr nc,m2dv3             ; at once: 3.5 ms of interrupts at the third opening's end of a course, its rows 37-43
        ld a,(m2_cha)           ; late). (m2dth2) The rows m2_chase zeroed (m2_cha to m2_chn - 1) are skipped
        dec a
        cp c
        jr nc,m2dv4
        ld a,(m2_chn)
        dec a
        cp c
        jr nc,m2dv3
m2dv4:  push hl
        ld a,l
        or a
        jr z,m2dv2
        call m2_bli
        call m2_drzd
        pop hl
        dec l
        jr m2dv3
m2dv2:  call m2_drz             ; (the interrupts on: m2_wadr's)
        pop hl
m2dv3:  inc c
        res 6,c
        djnz m2dv1
        ei
        ret

m2_chv:                         ; (m2dth2) at D's last frame's VI (vo_phase's return): m2_ch0 the timer, then m2_cha
        call m2_tim             ; VR (40h: the blank still, so the picture starts past m2_ch0 and the next VI 212 lines
        ld (m2_ch0),hl          ; past that; 0: the picture on, or no VR: no chase)
        in a,(V9_STAT)
        and 40h
        ld (m2_cha),a
        ret
m2_chase:                       ; (m2dth2) D's last frame (from its VI, vo_t its stamp; the interrupts on): the D rows the
        ld a,(m2_cha)           ; play's view shows (max(28, R0) to min(46, R0 + 27), R0 = nyreg / 8 mod 64) zeroed in
        ld b,a                  ; order, each once D's view has shown its last line (from VR's fall: never before the
        ld hl,(M2_NYREG)        ; beam), so that none is left to race the beam after the switch. M2DTH left one opening
        add hl,hl               ; end of 16 with rows 43-45 late: after its first 7 rows, 4.45 ms of interrupts (the
        add hl,hl               ; V9958's refill, 3.5 ms against 0.4-0.9). Done till the end (m2_ch0) or the frame's
        add hl,hl               ; (V9_VBL past vo_t); the rest after the switch (m2_dclv: from line 88 of the play on the
        add hl,hl               ; streets when the chase ran from VR's fall)
        add hl,hl
        ld a,h
        and 63
        ld c,a                  ; C = R0
        ld a,M2_DROW
        cp c
        jr nc,mch1
        ld a,c
mch1:   ld (m2_cha),a           ; the first: max(28, R0)
        ld (m2_chn),a
        ld a,b                  ; VR 0 at the stamp: none (m2_dclv's way)
        or a
        ret z
        ld a,c                  ; the last: min(28 + M2_CHK, R0 + 27) (R0 0: 27, none; R0 past 28 + M2_CHK: none)
        add a,27
        cp M2_DROW+M2_CHK
        jr c,mch2
        ld a,M2_DROW+M2_CHK
mch2:   ld (m2_chl),a
        ld hl,(m2_ch0)          ; the end from the stamp, then from each timer read before a VR still 1
        ld de,M2_CHEA
        add hl,de
        ld (m2_ch0),hl
        push hl
mch3:   call m2_tim
        in a,(V9_STAT)
        and 40h
        jr z,mch4
        ld de,M2_CHEA
        add hl,de
        ld (m2_ch0),hl
        pop de                  ; no fall M2_CHVW past the stamp: none (m2_dclv's way)
        push de
        or a
        sbc hl,de
        ld de,M2_CHVW
        or a
        sbc hl,de
        jr c,mch3
        pop de
        ret
mch4:   pop de
        call m2_tim             ; the picture's start before this read: m2_cht = it + M2_CHT0 + M2_CHTK k, k = the first - 28
        ld de,M2_CHT0
        add hl,de
        ld a,(m2_cha)
        sub M2_DROW
        jr z,mch6
        ld b,a
        ld de,M2_CHTK
mch5:   add hl,de
        djnz mch5
mch6:   ld (m2_cht),hl
mch7:   ld a,(m2_chl)           ; past the last: done
        ld hl,m2_chn
        cp (hl)
        ret c
mch8:   ld a,(V9_VBL)           ; the frame's end: the rest after the switch
        ld hl,M2V_T
        cp (hl)
        ret nz
        call m2_tim
        ex de,hl                ; DE = the timer
        ld hl,(m2_ch0)          ; past the end (an interrupt held the chase): the rest after the switch
        or a
        sbc hl,de
        ret m
        ret z
        ld hl,(m2_cht)          ; the row's time yet?
        or a
        sbc hl,de
        jr z,mch9
        jp p,mch8
mch9:   ld a,(m2_chn)
        ld c,a
        call m2_drz             ; (the interrupts on; the van's frame 1 names again in its rows)
        ld hl,m2_chn
        inc (hl)
        ld hl,(m2_cht)
        ld de,M2_CHTK
        add hl,de
        ld (m2_cht),hl
        jr mch7
m2_tim:                         ; (m2dth2) HL = the turbo R's system timer: E7h, E6h, then E7h again till it holds (the
        in a,(0E7h)             ; handbook: one byte at a time, the count moves between reads)
        ld h,a
        in a,(0E6h)
        ld l,a
        in a,(0E7h)
        cp h
        jr nz,m2_tim
        ret

m2_drzd:                        ; (m2dth) m2_drz with the interrupts kept off (m2_dclv's first rows)
        push bc
        call m2_dza
        call m2_wadrd
        jr m2dz0
m2_drz:                         ; layer A's row C (28-54): its 32 names 0; BC kept
        push bc
        call m2_dza
        call m2_wadr
m2dz0:  ld bc,64*256+V9_VRAM
        xor a
m2dz1:  out (c),a
        djnz m2dz1
        pop bc
        push bc                 ; (m2dth) a row of the van's wheel frame 1 (M2_VVR1 on): its names again
        ld a,c
        sub M2_VVR1
        cp M2_VVH
        jr nc,m2dz9
        ld b,a
        call m2_van
        ld a,b
        call z,m2_vrow
m2dz9:  pop bc
        ret
m2_dza:                         ; (m2dth) A:DE = layer A's row C's names (7C000h + 128 C)
        ld a,c
        rrca
        ld e,a
        and 1Fh
        or 0C0h
        ld d,a
        ld a,e
        and 80h
        ld e,a
        ld a,7
        ret
m2_vgrs:                        ; (m2dth) the van's wheel frame 1 names, its rows M2_VVR1 on (msx/v9k/v9van.asm vs5's)
        xor a
m2vs1:  push af
        call m2_vrow
        pop af
        inc a
        cp M2_VVH
        jr c,m2vs1
        ret
m2_vrow:                        ; (m2dth) A = a row of the van's frame 1 grid: its M2_VVW names at layer A's row
        push af                 ; M2_VVR1 + A (vv_grid's: a grid byte n, pattern M2_VVPB - 1 + n; 0 none); A, F, BC,
        add a,M2_VVR1           ; DE, HL spent
        rrca
        ld e,a
        and 1Fh
        or 0C0h
        ld d,a
        ld a,e
        and 80h
        ld e,a                  ; DE = 0C000h + 128 x row (7C000h + the row's)
        ld a,7
        call m2_wadr
        pop af
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        ld d,h
        ld e,l
        add hl,hl
        add hl,hl
        add hl,de               ; 20 a row
        ld de,V9VN_AT+M2_VVG1
        add hl,de
        ld a,(sh_8)
        push af
        ld a,V9VN_BANK
        call map8
        ld bc,M2_VVW*256+V9_VRAM
m2vr1:  ld a,(hl)
        inc hl
        or a
        jr z,m2vr2
        add a,(M2_VVPB-1) & 255
        out (V9_VRAM),a
        ld a,(M2_VVPB-1) >> 8
        adc a,0
        out (V9_VRAM),a
        djnz m2vr1
        jr m2vr3
m2vr2:  out (V9_VRAM),a
        out (V9_VRAM),a
        djnz m2vr1
m2vr3:  pop af
        jp map8

m2_dblk:                        ; (vo_bmap's) D black (the shutters' pen: m2_pen) and its names, every sprite hidden, the
        call m2_dnam            ; texts' sprites from entry 0
        ld hl,M2_D
        ld b,212
        call m2_pen
        call m2_fill
        xor a
        ld (M2V_NS),a
        ld a,3
        ld de,0FE00h
        call m2_wadr
        ld b,125
m2db1:  ld a,0E0h               ; (msx/v9k/v9r.asm sat_hide's)
        out (V9_VRAM),a
        xor a
        out (V9_VRAM),a
        out (V9_VRAM),a
        ld a,10h
        out (V9_VRAM),a
        djnz m2db1
        ret

; (m2gar) The sprite table at map 2's shutters: only the entries the last table used (sat_top). SATBUF holds the
; picture's table in its first sat_top entries and hidden ones up to sat_n (msx/v9k/v9r.asm sat_close); the blank sends
; those sat_n, so VRAM's entries past them stay hidden. SATBUF's bytes past them are not the table's: in the van's fight
; its second half is the van's RAM part (msx/v9k/v9van.asm VZ_RAM, vv_ram's copy; entries 64-115), on the street the
; entries a table left (DGO's second death: 62-79). FAR30's vo_msat and m2_sh0's 500 bytes sent all 125: the bytes
; that read as shown sprites showed as garbage at the closings and openings, and after an opening in the play (test ROM
; 52: the end closing after the van). Now the first sat_top entries as before, then the rest hidden (sat_close's E0h 0
; 0 10h, VRAM's own there). SATBUF is not written. FAR30's vo_mprep still lists every entry vo_shown passes in the table's
; order (the cache's eviction, vo_inval, walks the same list): the first records are the first sat_top entries'.
m2_msat:                        ; vo_msat's twin: the texts away, the table with each shown entry on its masked cell
        ld a,3                  ; (VO_SPL's records at COLQ, in the table's order: Y, cell, masked cell), the entries
        ld de,0FE00h            ; from sat_top on hidden
        call m2_wadr
        ld hl,SATBUF
        ld de,COLQ+3
        ld a,(sat_top)
        or a
        jr z,m2_hide
        ld b,a
m2ms1:  call m2_shown
        ld a,(hl)
        out (V9_VRAM),a
        inc hl
        ld a,(hl)
        jr c,m2ms2
        ld a,(de)
        inc de
        inc de
        inc de
m2ms2:  out (V9_VRAM),a
        inc hl
        ld a,(hl)
        out (V9_VRAM),a
        inc hl
        ld a,(hl)
        out (V9_VRAM),a
        inc hl
        djnz m2ms1
m2_hide:                        ; the entries from sat_top to 124 hidden (the VRAM's write address at sat_top's)
        ld a,(sat_top)
        sub 125
        ret nc
        neg
        ld b,a
        ld c,V9_VRAM
        ld de,0E000h
        ld a,10h
m2hd1:  out (c),d
        out (c),e
        out (c),e
        out (c),a
        djnz m2hd1
        ret
m2_tsat:                        ; the picture's table at an opening's end (the VRAM's write address at 3FE00h set):
        ld hl,SATBUF            ; SATBUF's first sat_top entries as they are, the rest hidden
        ld c,V9_VRAM
        ld a,(sat_top)
        cp 64
        jr c,m2tt1
        ld b,0                  ; (64 entries: 256 bytes)
        otir
        sub 64
m2tt1:  add a,a
        add a,a
        jr z,m2_hide
        ld b,a
        otir
        jr m2_hide
m2_shown:                       ; FAR30's vo_shown: HL = a table entry (kept): NC when the picture shows it (Y not
        ld a,(hl)               ; 211-239, its bit 4 of byte 3 clear); A and F only
        sub 211
        cp 240-211
        ret c
        inc hl
        inc hl
        inc hl
        ld a,(hl)
        dec hl
        dec hl
        dec hl
        and 10h
        ret z
        scf
        ret

; (m2shl) A frame of map 2's shutters, made lighter (main's m2_shut walked the sprites' list once for each line, and
; zeroed the command's 21 bytes before each command; FAR30's vo_copy, which map 1 keeps, waits for each command's end).
; The frame's lines come in two groups (C = group A's first window line, D = group B's; each group a line and the line
; 2 below it): E's bits 0 and 1 A's first and second, bits 2 and 3 B's, bit 7 the kind (1 the opening's copy from C, 0
; the closing's clear). The lines' commands first, in main's order, then one walk of the list for all of them
; (m2_walk): the same commands as main's, with the same registers, the frame's VRAM as main's at its end. Every command
; waits for CE first (m2_go) and writes R#32-R#52 whole. The list's loop and the sprites' commands' run go in page 0's
; RAM (m2_rws at M2SH_RAM, copied at each walk): the R800 reads the cartridge's code bytes slowly (~1 us a byte here).
m2_shf:                         ; a closing frame (m2_rows): D's lines in the shutters' pen (m2_pen), then each listed
        push de                 ; sprite's masked cell's line on them clear (main's m2_shut)
        push bc
        call m2_pen             ; DE: the pen's colour
        call m2_fset
        pop bc
        pop de
        ld a,c                  ; main's order: A's first, A's second, B's second, B's first
        bit 0,e
        call nz,m2_fln
        ld a,c
        add a,2
        bit 1,e
        call nz,m2_fln
        ld a,d
        add a,2
        bit 3,e
        call nz,m2_fln
        ld a,d
        bit 2,e
        call nz,m2_fln
        push de
        push bc
        call m2_wset
        pop bc
        pop de
        jp m2_walk
m2_fset:                        ; DE = the colour: RTX_CB for D's lines (main's m2_fill: LMMV 256 x 1, DY 512 + the line)
        push de
        call m2_cb0
        pop de
        ld (RTX_CB+16),de       ; FC
        ld a,M2_D/256
        ld (RTX_CB+7),a
        ld a,1
        ld (RTX_CB+9),a         ; NX 256
        ld (RTX_CB+10),a        ; NY 1
        ret
m2_fln:                         ; A = a window line: D's line (RTX_CB from m2_fset); BC, DE kept
        push bc
        push de
        ld (RTX_CB+6),a         ; DY
        ld a,20h                ; LMMV
        call m2_go
        pop de
        pop bc
        ret
m2_lset:                        ; RTX_CB for C's lines into D's (FAR30's vo_copy: LMMM 256 x 1, SY 256 + y, DY 512 + y)
        call m2_cb0
        ld a,M2_C/256
        ld (RTX_CB+3),a
        ld a,M2_D/256
        ld (RTX_CB+7),a
        ld a,1
        ld (RTX_CB+9),a         ; NX 256
        ld (RTX_CB+10),a        ; NY 1
        ret
m2_oln:                         ; A = a window line: C's line into D's (RTX_CB from m2_lset); BC, DE kept
        push bc
        push de
        ld (RTX_CB+2),a         ; SY
        ld (RTX_CB+6),a         ; DY
        ld a,40h                ; LMMM
        call m2_go
        pop de
        pop bc
        ret
m2_wset:                        ; RTX_CB for m2_walk's commands: 16 x 1 on a masked cell's line (DY 1536 on), E bit 7 the
        call m2_cb0             ; opening's LMMM (SY 1536 on too), else the closing's LMMV (SX and SY 0); FC, ARG, BC 0;
        ld a,16                 ; OP, LOP and WM as m2_go writes them (m2_wcn issues the commands)
        ld (RTX_CB+8),a         ; NX 16
        ld a,1
        ld (RTX_CB+10),a        ; NY 1
        ld a,0Ch
        ld (RTX_CB+13),a        ; LOP: the source
        ld hl,000FFh
        ld (RTX_CB+14),hl       ; WM: layer A's half alone (HV1)
        ld a,1536/256
        ld (RTX_CB+7),a
        ld b,20h                ; LMMV
        bit 7,e
        jr z,m2ws1
        ld (RTX_CB+3),a
        ld b,40h                ; LMMM
m2ws1:  ld a,b
        ld (RTX_CB+20),a        ; OP
        ret
m2_rws:                         ; (copied to M2SH_RAM, run there: the R800 reads the cartridge's bytes slowly, page 0's
        ld a,c                  ; RAM fast, as FAR30's vs_key in VS_RAM) M2RW: the list's loop, B = the entries left,
        sub (hl)                ; C and D the groups' first lines + 1, E m2_shf's flags, HL -> an entry (its Y): a hit
        cp 18                   ; goes to m2wa or m2wb in FAR34 (mapped while it runs), which come back to M2RW2 and
        jp c,m2wa               ; M2RW3. Only relative jumps inside it
m2rs2:  ld a,d                  ; M2RW2
        sub (hl)
        cp 18
        jp c,m2wb
m2rs3:  inc hl                  ; M2RW3
        inc hl
        inc hl
        djnz m2_rws
        ret
m2rsg:  in a,(V9_STAT)          ; M2RG: RTX_CB's command (m2_go's): CE polled first (once here, then m2_cew's, 65,536
        rrca                    ; times at most in all, fl_ce's), R#32-R#52 in one run with the interrupts off, R#52
        jp c,m2_cew             ; last; HL, BC spent
m2rsg1: di                      ; M2RG1
        ld a,32
        out (V9_SEL),a
        ld hl,RTX_CB
        ld bc,21*256+V9_REG
        otir
        ei
        ret
m2rse:
M2RW:   equ M2SH_RAM
M2RW2:  equ M2SH_RAM+m2rs2-m2_rws
M2RW3:  equ M2SH_RAM+m2rs3-m2_rws
M2RG:   equ M2SH_RAM+m2rsg-m2_rws
M2RG1:  equ M2SH_RAM+m2rsg1-m2_rws
        if m2rse-m2_rws != M2SH_LEN
        error "msx/v9k/v9text.asm: m2_rws is not M2SH_LEN bytes (msx/v9k/v9ram.inc)"
        endif
m2_cew: ld hl,0FFFFh            ; (M2RG's) CE still 1: polled 65,535 times more at most
m2cw1:  in a,(V9_STAT)
        rrca
        jp nc,M2RG1
        dec hl
        ld a,h
        or l
        jr nz,m2cw1
        jp M2RG1
m2_walk:                        ; the listed sprites (COLQ: n, then each Y, cell, masked cell) on the frame's lines (C, D,
        ld a,(COLQ)             ; E: m2_shf's); RTX_CB from m2_wset. A sprite is on line L when d = (L - Y - 1) mod 256
        or a                    ; is below 16 (its line d there): on a group's lines when u = (L + 1 - Y) mod 256, L the
        ret z                   ; group's first, is below 18 (the second's d = u, the first's u - 2). The loop and the
        push bc                 ; commands' run in page 0's RAM (m2_rws), copied at each walk
        push de
        ld hl,m2_rws
        ld de,M2SH_RAM
        ld bc,M2SH_LEN
        ldir
        pop de
        pop bc
        ld hl,COLQ
        ld b,(hl)
        inc hl
        inc c
        inc d
        jp M2RW
m2wa:   push de                 ; group A: its lines in D's bits 0-1
        push af
        ld a,e
        and 3
        ld d,a
        pop af
        call m2_wm
        pop de
        jp M2RW2
m2wb:   push de                 ; group B: its lines into D's bits 0-1
        push af
        ld a,e
        rrca
        rrca
        and 3
        ld d,a
        pop af
        call m2_wm
        pop de
        jp M2RW3
m2_wm:                          ; A = u (below 18), D the group's lines (bits 0-1), E bit 7 the kind and bit 6 the merge,
        push bc                 ; HL the entry: its commands on them (none when its masked cell is its own cell: shown
        push hl                 ; whole); BC, DE, HL kept
        ld c,a
        inc hl
        ld a,(hl)               ; its cell
        inc hl
        cp (hl)                 ; its masked cell
        jr z,m2wm9
        ld a,d                  ; both lines on it (d = u - 2 and u): with the merge one command of 3 lines from the
        cp 3                    ; first's d (the line between them, done in the other phase, written again as it is),
        jr nz,m2wm2             ; else the first's command, then the same 2 lines below (D bit 7: m2_wcn's second run)
        ld a,c
        sub 2
        jr c,m2wm2
        cp 14
        jr nc,m2wm2
        ld b,3
        bit 6,e
        jr nz,m2wm8
        ld b,1
        set 7,d
m2wm8:  call m2_wcn
        jr m2wm9
m2wm2:  ld a,c                  ; the second line: d = u
        bit 1,d
        jr z,m2wm1
        cp 16
        call c,m2_wc
m2wm1:  ld a,c                  ; the first: d = u - 2
        bit 0,d
        jr z,m2wm9
        sub 2
        call nc,m2_wc
m2wm9:  pop hl
        pop bc
        ret
m2_wc:  ld b,1                  ; A = d, HL -> the masked cell (HL - 1 the cell), E bit 7 the kind: the command (B lines
m2_wcn: push bc                 ; from line d) on the masked cell (vo_cxy's x (A mod 16) x 16, y 1536 + (A / 16) x 16 +
        push hl                 ; d): the closing's LMMV FC 0 (main's m2_shut), the opening's LMMM from the cell's lines
        ld c,a                  ; (FAR30's vo_copy); then CE polled 65,536 times at most (fl_ce's) and R#32-R#52 in one
        ld a,b                  ; run with the interrupts off, R#52 last (m2_go's); D bit 7: again 2 lines below; BC, HL kept
        ld (RTX_CB+10),a        ; NY
        ld a,(hl)
        ld b,a
        add a,a
        add a,a
        add a,a
        add a,a
        ld (RTX_CB+4),a         ; DX
        ld a,b
        and 0F0h
        add a,c
        ld (RTX_CB+6),a         ; DY
        bit 7,e
        jr z,m2wc1
        dec hl
        ld a,(hl)
        ld b,a
        add a,a
        add a,a
        add a,a
        add a,a
        ld (RTX_CB+0),a         ; SX
        ld a,b
        and 0F0h
        add a,c
        ld (RTX_CB+2),a         ; SY
m2wc1:  call M2RG                ; (page 0's RAM: m2_rws)
        bit 7,d                 ; (m2_wm's two lines) the same command 2 lines below: DY, and SY at the opening
        jr z,m2wc4
        res 7,d
        ld hl,RTX_CB+6
        inc (hl)
        inc (hl)
        ld hl,RTX_CB+2
        bit 7,e
        jr z,m2wc1
        inc (hl)
        inc (hl)
        jr m2wc1
m2wc4:  pop hl
        pop bc
        ret
m2_phase:                       ; C = the set's line above the centre: map 2's twin of FAR30's vo_phase (map 1 keeps it),
        ld a,c                  ; the same lines in the same frames: 60 iterations, 4 the first frame and 2 each after,
        add a,32                ; each the line M2V_LINE - 32 (none above the window) and 183 - that one (215 - M2V_LINE,
        ld (M2V_LINE),a         ; none past the window), M2V_LINE 2 less each; it returns after the frame wait past the
        ld a,60                 ; last. Two iterations a pass: their lines (in vo_phase's order), then the sprites' on
        ld (M2V_LEFT),a         ; them (m2_walk); no wait for a command's end (each waits for CE first), the engine idle
        ld a,2                  ; at the return
        ld (M2V_N),a            ; (the passes a frame)
m2ph1:  ld hl,M2X_FRAME
        call m2f
        ld a,(M2V_N)
        ld b,a
m2ph2:  ld a,(M2V_LEFT)
        or a
        jp z,fl_ce
        sub 2
        ld (M2V_LEFT),a
        push bc
        ld a,(M2V_LINE)
        ld c,a                  ; v
        ld e,80h                ; the copy
        bit 0,c
        jr nz,m2ph6
        ld e,0C0h               ; (the second phase, C = 90: the merge, the lines between opened in the first)
m2ph6:  sub 32
        jr c,m2ph3
        set 1,e                 ; A's second: v - 32 (the pass's first top line)
        sub 2
        jr c,m2ph3
        set 0,e                 ; A's first: v - 34
m2ph3:  ld a,215
        sub c
        cp 212
        jr nc,m2ph4
        set 2,e                 ; B's first: 215 - v
m2ph4:  ld a,217
        sub c
        cp 212
        jr nc,m2ph5
        set 3,e                 ; B's second: 217 - v
m2ph5:  ld a,c
        sub 4
        ld (M2V_LINE),a
        ld a,215
        sub c
        ld d,a
        ld a,c
        sub 34
        ld c,a
        call m2_opf
        pop bc
        djnz m2ph2
        ld a,1
        ld (M2V_N),a
        jr m2ph1
m2_opf:                         ; an opening's pass (m2_shf's C, D, E): C's lines into D's in vo_phase's order (A's
        push de                 ; second, B's first, A's first, B's second), then the sprites'
        push bc
        call m2_lset
        pop bc
        pop de
        ld a,c
        add a,2
        bit 1,e
        call nz,m2_oln
        ld a,d
        bit 2,e
        call nz,m2_oln
        ld a,c
        bit 0,e
        call nz,m2_oln
        ld a,d
        add a,2
        bit 3,e
        call nz,m2_oln
        push de
        push bc
        call m2_wset
        pop bc
        pop de
        jp m2_walk

m2_rows:                        ; A = 0 (the end: its $30 with the first rows) or 3 (a new life): the closing's 61
        ld (M2V_CLM),a          ; frames (v9b_lclose's vcl4-vcl6): the top's even rows from 0 and the bottom's odd from
        xor a                   ; 239, 2 a side a frame (30 frames), 119 and 120, the top's odd from 1 and the bottom's
        ld (M2V_CLK),a          ; even from 238 (29), then 117 and 122
        call m2_blkw            ; (EQ1) this frame's blank past: (m2dth) the pen black in the run of the next one's, the first
        call m2_kblk            ; rows' (the run writes it, however late the main program comes after the VI)
m2ro5:  ld hl,M2X_FRAME
        call m2f
        ld a,(M2V_CLK)          ; (m2shl) the frame's lines in two groups (m2_shf): A the top's two, B the bottom's
        cp 30
        jr c,m2roa
        jr z,m2roc
        cp 60
        jr z,m2rol
        sub 31                  ; rows c + 1, c + 3, 238 - c, 236 - c (c = 4 (k - 31)): A the window's lines c - 27 and
        add a,a                 ; c - 25 (none above row 28), B 208 - c and 210 - c; bit 6, the merge: the lines between
        add a,a                 ; each group's two closed in the first phase
        ld c,a
        sub 27
        ld b,a
        ld l,208
        ld h,4Ch
        jr m2rog
m2roa:  add a,a                 ; rows c, c + 2, 239 - c, 237 - c (c = 4 k): A c - 28 and c - 26, B 209 - c and 211 - c
        add a,a
        ld c,a
        sub 28
        ld b,a
        ld l,209
        ld h,0Ch
m2rog:  ld a,c
        cp 28
        jr c,m2roh
        ld a,h
        or 3
        ld h,a
m2roh:  ld e,h
        ld a,l
        sub c
        ld d,a
        ld c,b
        jr m2roe
m2roc:  ld c,91                 ; rows 119 and 120
        ld d,92
        jr m2rom
m2rol:  ld c,89                 ; rows 117 and 122
        ld d,94
m2rom:  ld e,05h
m2roe:  call m2_shf
        ld a,(M2V_CLK)          ; the end: its $30 with the first rows
        ld c,a
        ld a,(M2V_CLM)
        or c
        jr nz,m2ro6
        ld (M2_JPRI),a          ; (EQ1; A = 0) without an OPL4 the jingle holds the effects' one slot for 340 VBLs with priority 3,
        ld a,030h               ; and the $30 comes 330 after it: it takes the place of the jingle's last tenth of a second
        call sfx
m2ro6:  ld hl,M2V_CLK
        inc (hl)
        ld a,(hl)
        cp 61
        jr c,m2ro5
        ret

m2_dshow:                       ; the closing's first frame: D (this camera's layer A) and its names, every shown sprite
        ld hl,M2_D              ; on a masked cell (a whole copy), layer A on D and the table on the masked cells in
        call m2_comp            ; the V9990's blank, then D's names (none before: map 2's view can show rows 28-54)
        ld c,2
        ld hl,M2X_UMAP
        call m2f
        ld hl,M2X_MPREP
        call m2f
        ld hl,M2X_MFULL
        call m2f
        ld a,(V9_VBL)           ; (m2dr) vo_t this frame's, as m2_sh0's: the compose and the masked cells take frames, and
        ld (M2V_T),a            ; vo_frame returned at once on the stale vo_t (the switch at 10.8-16.7 ms after VI:
        ld hl,M2X_FRAME         ; mid-display, R#17 then and R#18 not latched; build/archive/m2dr/m2dr.md)
        call m2f
        di
        call m2_rad
        call m2_dnmk            ; rows 28-54 = the window's lines from the top: each row (64 bytes, ~0.3 ms) before the
        ei                      ; picture's lines reach it (8 lines in 0.51 ms; the blank's 3.2 ms first). (m2dth) Before
        jp m2_msat              ; the table on the masked cells (m2gar: vo_msat's twin), not after it: test ROM 47 named
                                ; D's first rows 6.4-7.1 ms after the VI (display lines 50-62), so the closing's first
                                ; frame showed the play's rows 28-47 there (the street's props gone, the van's wheels in
                                ; its fight); the masked
                                ; cells are whole copies, so the table's switch in the display shows the same sprites.
                                ; The first M2_DNK rows with the interrupts still off (m2_dnmk): none holds them

m2_lcl:                         ; a new life's closing (m2m: v9b_lclose's lc_keep, camera and upload's wait done; the
        call m2_vkeep           ; stack: fx_far's 2 words, vo_cmpr's return and 2 AFs, vcl2's return, sd_life's fx_far;
        call m2_dshow           ; m2dth: the van's state kept)
        ld a,030h               ; its $30 now, the rows 3 frames after it
        call sfx
        ld hl,M2X_FRAME
        call m2f
        ld hl,M2X_FRAME
        call m2f
        ld a,3
        call m2_rows
        ld a,(vbl_count)        ; its end's frame: the masked cells out of the cache, COLQ empty again, the display off
        ld (M2V_T0),a           ; (the backdrop D's black), held (V9_HOLD: bit 7 and vbl_count's 7 bits) till the new
        ld hl,M2X_INVAL         ; life's picture (fl_pic: m2_lopen)
        call m2f
        xor a
        ld (COLQ),a
        ld hl,M2X_FRAME
        call m2f
        di
        ld a,8
        out (V9_SEL),a
        ld a,002h
        out (V9_REG),a
        ld a,15
        out (V9_SEL),a
        ld a,M2_BLK
        out (V9_REG),a
        ld (v9_r15),a           ; (the play's backdrop 0 again at its first upload after the opening)
        ld a,(M2V_T0)
        or 80h
        ld (V9_HOLD),a
        ei
        ld hl,M2X_FRAME         ; (EQ1) the frame that the display-off came in at its end: D's names whole till then, whichever
        call m2f                ; way the chip takes R#8's display bit (at once, or with a frame's start)
        call m2_dclr            ; (the display off) D's names off; C is made at the opening (V9_CRDY 0)
        xor a
        ld (M2V_CRDY),a
        ld hl,M2X_LCBK          ; the death's last picture's counts back (lc_back)
        call m2f
        ld hl,12                ; back to sd_life
        add hl,sp
        ld sp,hl
        ret

m2_eclose:                      ; map 2's end (fl_go): v9b_eclose's rows, its $30 with the first, then the display off
        call m2_rdyw            ; (black); interrupts on
        call m2_dshow
        xor a
        call m2_rows
        xor a
        ld (COLQ),a
        ld b,3
m2ec1:  push bc
        ld hl,M2X_FRAME
        call m2f
        pop bc
        djnz m2ec1
        di
        ld a,8
        out (V9_SEL),a
        ld a,002h
        out (V9_REG),a
        ld a,15
        out (V9_SEL),a
        xor a
        out (V9_REG),a
        ei
        ld hl,M2X_FRAME         ; (EQ1) as m2_lcl's
        call m2f
        jp m2_dclr

m2_open:                        ; the round's opening on map 2 (fl_pic: msx/game.asm's first picture, V9_HOLD 1; v9b_open's
        xor a                   ; steps): the round's queues empty
        ld hl,g_wt
        ld b,6
m2op0:  ld (hl),a
        inc hl
        djnz m2op0
        ld (g_ref),a
        call m2_rdyw            ; 1. the first picture's upload (V9_HOLD: the display stays off)
        di                      ; 2. READY? at once, the V9990's interrupts off; entries 62-63 kept, READY?'s there
        call m2_ioff
        ld a,(sh_8)
        push af
        ld a,(v9_hbank)
        call map8
        ld hl,08000h+V9_PAL+3*62
        ld de,M2V_PAL
        ld bc,6
        ldir
        pop af
        call map8
        ld hl,m2_rdyc
        ld b,6
        ld a,62*4
        call m2_palw
        call m2_kblk            ; (m2dth) the pen's entry black: D's black under READY?; at once, in the same blank
        ld hl,m2_zero
        ld b,3
        ld a,c
        call m2_pald
        call m2_rad             ; layer A on D, the display still off
        ei
        ld c,1                  ; the cells free for the texts and the shutter
        ld hl,M2X_UMAP
        call m2f
        call m2_dblk            ; D black, every sprite hidden
        ld hl,M2X_RDY           ; PLAYER 1, READY?
        call m2f
        call fl_ton             ; the display on, (EQ1) D's fill at its end
        ld a,(vbl_count)
        ld (M2V_T0),a
        xor a
        ld (M2V_LIFE),a
        ld hl,M2_C              ; 3. C: the first tick's picture's layer A, the masked cells ready; READY? 73 frames
        call m2_comp
        ld hl,M2X_MPREP
        call m2f
        ld a,(M2V_T0)
        ld c,a
m2op4:  ld a,(vbl_count)
        sub c
        cp 73
        jr c,m2op4
        call m2_msat            ; the texts away (the picture's table on the masked cells: blank yet; m2gar: vo_msat's
                                ; twin), the entries back, the V9990's interrupts on (the bands)
        di
        ld hl,M2V_PAL
        ld b,6
        ld a,62*4
        call m2_palw
        xor a
        ld (V9_HOLD),a
        call m2_ion
        ei
        ld c,9
        ld hl,M2X_WAIT
        call m2f
        jp m2_sh0

m2_lopen:                       ; a new life's opening on map 2 (fl_pic: V9_HOLD from m2_lcl; v9b_lopen's steps)
        ld hl,M2X_LCKP          ; the new life's first picture's counts kept
        call m2f
        call m2_rdyw            ; 1. its upload (the display off)
        ld a,(V9_HOLD)          ; the closing's end
        and 7Fh
        ld (M2V_T0),a
        ld a,1
        ld (M2V_LIFE),a
        di                      ; 2. the V9990's interrupts off, layer A on D
        call m2_ioff
        call m2_rad
        ei
        ld c,2                  ; any cell not in the table
        ld hl,M2X_UMAP
        call m2f
        call m2_van             ; (m2dth) the van's wheel frame 1 names back (m2_lcl's m2_dclr), then C before D's
        call z,m2_vgrs          ; names (they cover the van's rows 46-54), the display still off
        ld hl,M2_C              ; C for this camera
        call m2_comp
        xor a
        ld (M2V_CRDY),a
        call m2_dblk            ; D black, every sprite hidden
        call m2_kblk            ; (m2dth) the pen's entry black; (EQ1) the display stays off till the blank's run has written it
                                ; (m2_sh0): the backdrop's black till then, D's after
        di                      ; (m2r3) the play's backdrop (entry 0) under D's black, which covers the window: the
        ld a,15                 ; lines opened show the play's own black where both layers are clear (m2_lcl's 5 is
        out (V9_SEL),a          ; the display-off's black)
        xor a
        out (V9_REG),a
        ld (v9_r15),a
        ei
        ld hl,M2X_MPREP
        call m2f
        call m2_msat            ; the table on the masked cells (blank; m2gar: vo_msat's twin)
        di                      ; the hold off, IEV and IEH: the bands
        xor a
        ld (V9_HOLD),a
        call m2_ion
        ei
        ld e,20                 ; the $30 14 frames after the closing's end (20 frames at most)
m2lo3:  ld a,(vbl_count)
        ld hl,M2V_T0
        sub (hl)
        and 7Fh
        cp 14
        jr nc,m2_sh0
        push de
        ld c,1
        ld hl,M2X_WAIT
        call m2f
        pop de
        dec e
        jr nz,m2lo3

m2_sh0:                         ; both openings' shutter (v9b_open's vo_sh0): the $30, the clock running (the round's),
        ld a,030h               ; every other line from the centre out, then the lines between; layer A's own view and
        call sfx                ; the picture's table in the V9990's blank: the same picture
        ld a,(M2V_LIFE)
        or a
        jr nz,m2s1
        ld a,1
        ld (t_run),a
m2s1:   ld c,2
        ld hl,M2X_WAIT
        call m2f
        ld a,(M2V_LIFE)         ; (EQ1) a new life's: the display on, D's black (the round's opening showed READY? there). The
        or a                    ; V9990's interrupts are on since m2_lopen's end, so a blank's run has passed: the pen is black
        call nz,fl_ton
        ld a,(V9_VBL)
        ld (M2V_T),a
        ld c,91                 ; (m2shl) map 2's twin of vo_phase
        call m2_phase
        ld hl,M2X_FRAME
        call m2f
        ld c,90
        call m2_phase
        call m2_chv             ; (m2dth2) the VI's stamp, before a new life's cells out of the cache (2-3.5 ms)
        ld a,(M2V_LIFE)
        or a
        jr z,m2s2
        ld hl,M2X_INVAL         ; (a new life's: its masked cells out of the cache)
        call m2f
m2s2:   ld a,(V9_VBL)           ; (m2dth) the switch at the next VI: vo_t this frame's (the last phase and a new life's
        ld (M2V_T),a            ; masked cells can take past a frame, and vo_frame returns at once on a stale vo_t)
        call m2_chase           ; (m2dth2) this frame shows D whole (vo_phase returns at its last frame's VI, with no line
        call m2_blkw            ; copied in it): its rows the play's view shows zeroed behind the beam, then the switch at
        call m2_krst            ; the next VI, (m2dth) in whose blank the pen's entry is the scene's again: (EQ1) put into the
        ld hl,M2X_FRAME         ; run before that VI, so that it is in time however late the main program comes after it
        call m2f
        di
        call m2_rap
        ld a,15                 ; the play's backdrop (entry 0: black) with its view (m2_lcl's 5 and m2_rnd's 0 before)
        out (V9_SEL),a
        xor a
        out (V9_REG),a
        ld (v9_r15),a
        ld a,9                  ; IEV and IEH (no flag cleared: v9b_open's)
        out (V9_SEL),a
        ld a,3
        out (V9_REG),a
        xor a
        ld (V9_HOLD),a
        ld (COLQ),a
        ld a,082h
        ld (v9_r8),a
        call m2_dclv            ; D's names off at once, the rows this view shows first (layer A on it since this blank;
        ld a,3                  ; m2dth: its first rows with the interrupts still off, then on)
        ld de,0FE00h            ; (m2dth) then the table (SATBUF: the picture's, 500 bytes) at 3FE00h, the interrupts on
        call m2_wadr            ; (vo_msat's way). Test ROM 47 sent it first (some 2.3 ms with the interrupts off): with
        call m2_tsat            ; an interrupt after it, the first rows were named past the beam (a row of D at the view's
                                ; top for a frame); the masked cells' table shows the same sprites (whole copies, the
                                ; opening's last phase), so the table's switch in the display shows the same picture.
                                ; (m2gar) SATBUF's first sat_top entries, the rest hidden (m2_tsat)
        ld c,3
        ld hl,M2X_WAIT
        call m2f
        ld a,(M2V_LIFE)         ; (m2ts2) the round's opening: the play from here, the store's rows under C and D sent
        or a                    ; after it (m2s_tick)
        jr z,m2s_arm
        ld hl,(MV_AT+MTO_NSTORE)  ; cell_up's store again, its rows under C and D sent again (vo9)
        ld (CU_NST),hl
        ld hl,M2X_STORE
        call m2f
        ld hl,M2X_LCBK          ; (a new life's: its first picture's counts back)
        jp m2f

; --- (m2ts2) round 2's opening's store keys after it (M1D's way for a new life, m2ts's way (ii)). FAR30's vo_store sent
; the store's rows under C (layer A's lines 256-467) and D (512-723), 448 keys, in 26 frames before the first tick. The
; round's opening now ends at the shutter's end: cell_up's store operand (CU_NST) at C's first key, so that every key
; from it is uploaded by the CPU (cu_cpu, from its blob: K3e's), and m2_hud (v9_pic's HUD call, every picture) sends
; M2S_N keys a picture, C's rows then D's, CU_NST at the next key owed (the keys below it are the store's again: C's
; sent, the rows between C and D never written), then the map's own (MTO_NSTORE). A new life's closing that moves CU_NST
; (M1D: 0) ends them: its opening's vo_store sends all 448 (m2_sh0's other path). D4's start the same (m2_open).
M2S_N:     equ 8                ; the keys a picture
        if (M2S_K < M2H_S+2) | (M2S_K+2 > M2_LOW0+240) | (M2_C+224 > M2_D) | (M2_C & 15) | (M2_D & 15)
        error "msx/v9k/v9text.asm: M2S_K off scn_tab's free top, or C and D not whole store rows apart"
        endif
m2s_arm:                        ; the round's opening's end: CU_NST and M2S_K at C's first key (M2_C - V9_ST_Y1)
        ld hl,M2_C
        ld de,(MV_AT+MTV_mp_sy1)
        or a
        sbc hl,de
        ld (CU_NST),hl
        ld (M2S_K),hl
        ret
m2s_tick:                       ; m2_hud's: M2S_N of the keys owed, while CU_NST is M2S_K
        ld hl,(M2S_K)
        ld a,h
        or l
        ret z
        ld de,(CU_NST)
        sbc hl,de               ; (NC: or)
        jr nz,m2s_off
        ld a,(sh_8)
        push af
        ld b,M2S_N
m2st1:  push bc
        ld hl,(M2S_K)           ; the key's row's line (rows of 16 from V9_ST_Y1, D's last below V9_ST_R1's)
        ld de,(MV_AT+MTV_mp_sy1)
        add hl,de
        ld de,M2_C+224
        or a
        sbc hl,de
        jr nz,m2st2
        ld hl,M2_D              ; past C's rows: D's first key
        ld de,(MV_AT+MTV_mp_sy1)
        sbc hl,de               ; (NC: the sbc's Z)
        ld (M2S_K),hl
        jr m2st3
m2st2:  ld de,M2_D-M2_C
        sbc hl,de               ; (C set in C's rows, where it is never 0; exact in D's)
        jr z,m2st9              ; past D's rows: every key sent
m2st3:  ld hl,(M2S_K)
        call m2s_send
        ld hl,(M2S_K)
        inc hl
        ld (M2S_K),hl
        pop bc
        djnz m2st1
        ld (CU_NST),hl          ; the keys below it the store's again
        pop af
        jp map8
m2st9:  pop bc
        pop af
        call map8
        ld hl,(MV_AT+MTO_NSTORE)  ; cell_up's store whole (vo9's)
        ld (CU_NST),hl
m2s_off:
        ld hl,0
        ld (M2S_K),hl
        ret
m2s_send:                       ; HL = a key: its cell into its store place (fl_key's flk1)
        push hl
        call r0_stkey           ; (tmpw) = its cell id x 4 + flips
        pop hl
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
        jp r0_csend

m2_over:                        ; map 2's game over (fl_go, FL_M2OV): v9b_over's (his last picture held 2 s, the
        call fl_unhk            ; shutter's sound, black, GAME OVER on black for 4 s) on every pen of bank 0 black
        ld a,4                  ; (nothing else shown: layer B's scene too), then the record (msx/far15.asm bt_over)
        ld (mus_q),a            ; as x_flow_go's (the continue's tune)
        ld c,120
        ld hl,M2X_WAIT
        call m2f
        ld a,030h
        call sfx
        di
        call m2_ioff
        ld a,2                  ; out of the play (v9b_over's: no line's work, no picture waiting)
        ld (V9_HOLD),a
        xor a
        ld (v9_ready),a
        ld a,8                  ; the display off, the backdrop black (entry 0)
        out (V9_SEL),a
        ld a,002h
        out (V9_REG),a
        ei
        call fl_v9fr            ; (EQ1) a whole frame of it before D's view and the pens change, as after the texts
        di
        call m2_rad
        ld a,15
        out (V9_SEL),a
        xor a
        out (V9_REG),a
        ld hl,m2_zero           ; bank 0 black (entries 0-15), GAME OVER's colours in 62-63 (READY?'s)
        ld b,48
        xor a
        call m2_palw
        ld hl,m2_rdyc           ; (EQ1) in the same blank, as round 1's one run: a second wait for a blank kept the interrupts off
        ld b,6                  ; for up to 34 ms, a tick of the tune and the end of the shutter's sound lost
        ld a,62*4
        call m2_pald
        ei
        ld c,0
        ld hl,M2X_UMAP
        call m2f
        call m2_dblk
        ld hl,M2X_OVR
        call m2f
        call fl_ton
        ld c,240
        ld hl,M2X_WAIT
        call m2f
        call m2_dclr            ; (bank 0 black: nothing shows) D's names off
        call m2_vpon            ; (m2r3) the front's lasting views back (the record's name entry, then the front)
        ld a,FL_OVER
        ld (flow),a
                                ; (m2r4) the record as msx/far15.asm x_bt_over's (bt_over, never run here since K3c: x_rs_clr's
                                ; `and 1` keeps restart's front mode 0), then fl_rs: RTX_MODE 8 (the front's mode 4: x_front's
                                ; name entry, bt_entry, then the attract) after a record, 0 (the attract at once) without one
m2_rec:                         ; (m2r5) map 2's end comes here too (fl_go: the game ends there in this build, T4)
        ld a,(st_map)           ; ($1DC5E: RD = $FFB218, where $3CA2 has put $3CE2[map], the round's place in the game's order: the
        cp 3                    ; maps 3 and 4 the other way round, every other map its own number)
        jr c,m2rd
        cp 5
        jr nc,m2rd
        xor 7
m2rd:   ld (hs_rd),a
        xor a
        ld (hs_on),a            ; (the play time stops: the record takes it)
        call m2_btv
        ld hl,hs_tab+9*16+8     ; ($1DC38: the score under the tenth's: no record)
        ld de,score
        call m2_bcmp
        ld a,0
        jr c,m2bo9
        ld hl,hs_tab+9*16       ; the record over the tenth ($1DC46-$1DC70): name 0, the score, 0, RD, the time
        ld b,8
m2bo1:  ld (hl),0
        inc hl
        djnz m2bo1
        ex de,hl
        ld hl,score
        ld bc,4
        ldir
        xor a
        ld (de),a
        inc de
        ld a,(hs_rd)
        ld (de),a
        inc de
        ld a,(hs_min)
        ld (de),a
        inc de
        ld a,(hs_sec)
        ld (de),a
        ld a,9                  ; up while at least the one above ($1DC84-$1DCA6)
        ld (hs_rank),a
        ld hl,hs_tab+9*16
m2bo2:  ld a,(hs_rank)
        or a
        jr z,m2bo4
        push hl
        ld de,8
        add hl,de
        ex de,hl                ; DE -> its score
        ld hl,-16
        add hl,de               ; HL -> the one above's
        call m2_bcmp
        pop hl
        jr c,m2bo4
        ld d,h
        ld e,l
        ld bc,-16
        add hl,bc               ; HL -> the one above, DE -> the record: swapped
        ld b,16
m2bo3:  ld c,(hl)
        ld a,(de)
        ld (hl),a
        ld a,c
        ld (de),a
        inc hl
        inc de
        djnz m2bo3
        ld hl,hs_rank
        dec (hl)
        ld hl,hs_tab
        ld a,(hs_rank)
        add a,a
        add a,a
        add a,a
        add a,a
        ld e,a
        ld d,0
        add hl,de
        jr m2bo2
m2bo4:  call m2_bseal
        ld a,8                  ; (2 x the front's mode 4: the entry, then the attract)
m2bo9:  ld (RTX_MODE),a
        jp fl_rs
m2_bcmp:                        ; (far15.asm bt_cmp) C: the 4 BCD bytes at DE under those at HL (the highest first)
        ld b,4
m2bc1:  ld a,(de)
        cp (hl)
        ret nz
        inc de
        inc hl
        djnz m2bc1
        ret
M2_BSIG:   equ 0B7A5h           ; (far15.asm BT_SIG) hs_sig when the table is valid
m2_btv:                         ; (far15.asm bt_valid) the table's signature and sum, else the ROM's defaults (BPD_DEF)
        ld hl,(hs_sig)
        ld de,M2_BSIG
        or a
        sbc hl,de
        jr nz,m2bv1
        call m2_bsum
        ld de,(hs_sum)
        or a
        sbc hl,de
        ret z
m2bv1:  ld a,(sh_8)
        push af
        ld a,BPD_BANK
        call map8
        ld hl,BPD_DEF
        ld de,hs_tab
        ld bc,160
        ldir
        pop af
        call map8
        xor a
        ld (hs_on),a
m2_bseal:                       ; (far15.asm bt_seal) the signature and the sum after a change
        call m2_bsum
        ld (hs_sum),hl
        ld hl,M2_BSIG
        ld (hs_sig),hl
        ret
m2_bsum:                        ; (far15.asm bt_sumc) HL = the table's 160 bytes summed
        ld hl,0
        ld de,hs_tab
        ld b,160
m2bs1:  ld a,(de)
        add a,l
        ld l,a
        jr nc,m2bs2
        inc h
m2bs2:  inc de
        djnz m2bs1
        ret

; --- (m2r4) map 2's HUD: the score's and HI's digits that the head's blocks lack. The blocks (msx/v9k/v9hud.asm, the head's
; table) show the score's columns 7-10 and HI's 16-21: map 1's score stays under 10,000 and its HI at 50,000. The arcade
; prints both as 8 digits (print_bcd8 $1FBE: the score at row 3 from column 3, its leading zeros blank but the last two).
; On map 2, v9_pic's far call to FAR30's v9h_hud (V9P_HUDC: msx/v9k/v9r.asm's place, map 1's code never moves) comes here
; instead (fl_hook writes its bank and address, fl_unhk puts them back): v9h_hud, then two blocks of their own, M2H_A (row
; 3's columns 5-6: the score's 100,000s and 10,000s) and M2H_B (row 2's columns 14-15: HI's 1,000,000s and 100,000s),
; their sprites right after the HUD's (in front of the play's, counted on their lines as the HUD's). Each is a part-0 cell
; (the digits' glyphs are part 0 only, pens 4-6) in the part-1 slot of its partner's shown pair: blocks 1 and 2 (the
; score's columns 7-10: digits only, so their part-1 cells, written as zeros, never show). A partner that flips (hud_cells:
; its new pair's two cells, part 1's zeros) has its block's cell written into that pair right after, before the picture
; that shows it: never into a shown slot. Both blocks' digits come from the score's two highest BCD bytes (HI: the score
; past 50,000, hud_build's): when they change, both partners are built again (HUDL's FFh), so that they flip with them.
V9P_HUDC:  equ 0516h            ; v9_pic: ld a,FAR30_BANK / ld hl,FAR_AT+15 / call fx_far (game_v9k.far31: vp1 + 23)
M2H_PA:    equ 1                ; block A's partner (columns 7-8 of rows 2-3)
M2H_PB:    equ 2                ; block B's (columns 9-10)
m2_hud:
        call m2s_tick           ; (m2ts2) the round's opening's store keys owed, M2S_N a picture
        ld hl,score             ; the score's two highest bytes as at the last picture (M2H_S), else both partners built
        ld de,M2H_S             ; again
        ld a,(de)
        cp (hl)
        jr nz,m2hu0
        inc hl
        inc de
        ld a,(de)
        cp (hl)
        jr z,m2hu1
m2hu0:  ld hl,(score)
        ld (M2H_S),hl
        ld a,0FFh
        ld (HUDL+4*M2H_PA),a
        ld (HUDL+4*M2H_PB),a
m2hu1:  ld a,(HUDP+M2H_PA)      ; the partners' phases before v9h_hud
        ld b,a
        ld a,(HUDP+M2H_PB)
        ld c,a
        push bc
        ld a,FAR30_BANK
        ld hl,FAR_AT+15
        call fx_far
        pop bc
        ld a,(HUDP+M2H_PA)      ; B, C not 0: that partner flipped
        xor b
        ld b,a
        ld a,(HUDP+M2H_PB)
        xor c
        ld c,a
        or b
        jr z,m2hu4
        ld a,(sh_8)
        push af
        push bc
        ld a,HEAD
        call map8
        pop bc
        push bc
        ld a,b
        or a
        jr z,m2hu2
        xor a                   ; block A: row 3's columns 5-6 at its bottom
        ld (GLY4),a
        ld (GLY4+1),a
        ld hl,(HUDG+32+5)
        ld (GLY4+2),hl
        ld c,M2H_PA
        call m2h_cell
m2hu2:  pop bc
        ld a,c
        or a
        jr z,m2hu3
        ld hl,(HUDG+14)         ; block B: row 2's columns 14-15 at its top
        ld (GLY4),hl
        xor a
        ld (GLY4+2),a
        ld (GLY4+3),a
        ld c,M2H_PB
        call m2h_cell
m2hu3:  pop af
        call map8
m2hu4:  ld c,M2H_PA
        ld hl,HUDG+32+5
        ld e,40
        call m2h_spr
        ld c,M2H_PB
        ld hl,HUDG+14
        ld e,112                ; (into m2h_spr)
m2h_spr:                        ; C = the partner, HL -> the block's two glyphs, E = x: its sprite (none while blank)
        ld a,(hl)
        inc hl
        or (hl)
        ret z
        ld a,(nsat)
        cp 125
        ret nc
        ld a,c
        ld (blk_k),a            ; (put_raw2's group on map 2: the top one)
        xor a
        ld (pbank),a            ; (part 0's bank)
        call m2h_slot
        ld c,e
        ld b,0
        ld de,0                 ; (the top group's line 0)
        jp r0_putraw
m2h_slot:                       ; A = partner C's part-1 slot in its shown pair (B, HL lost)
        ld hl,HUDP
        ld b,0
        add hl,bc
        ld a,(hl)
        add a,a
        inc a
        ld b,a
        ld a,c
        add a,a
        add a,a
        add a,b
        add a,V9_HUD_SLOT0
        ret
m2h_cell:                       ; C = the partner: GLY4's part-0 cells into its part-1 slot (HEAD at 8000h; hud_cells')
        push bc
        ld b,0
m2hc1:  push bc
        ld hl,GLY4
        ld e,b
        ld d,0
        add hl,de
        ld a,(hl)
        ld de,v9zero
        or a
        jr z,m2hc3
        dec a
        ld l,a
        ld h,0
        ld e,l
        ld d,h
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,de               ; 65 a glyph
        ld de,08000h+V9_GLYPH
        add hl,de
        ld de,v9zero
        bit 0,(hl)
        jr z,m2hc3
        inc hl
        ex de,hl
m2hc3:  ld hl,CELLBUF           ; (hc_place's) 32 bytes at DE into its quarter B (0 TL, 1 TR, 2 BL, 3 BR)
        ld a,b
        and 1
        add a,a
        add a,a
        ld c,a
        ld a,b
        and 2
        add a,a
        add a,a
        add a,a
        add a,a
        add a,a
        add a,c
        ld c,a
        ld b,0
        add hl,bc
        ld b,8
m2hc4:  push bc
        ld bc,4
        ex de,hl
        ldir
        ex de,hl
        ld bc,4
        add hl,bc
        pop bc
        djnz m2hc4
        pop bc
        inc b
        ld a,b
        cp 4
        jr c,m2hc1
        pop bc
        call m2h_slot
        ld e,a                  ; (cell_vram's) the slot's 16 rows of 8 bytes at 3:DE, 128 apart
        and 0Fh
        add a,a
        add a,a
        add a,a
        ld c,a
        ld a,e
        rrca
        rrca
        rrca
        rrca
        and 0Fh
        add a,a
        add a,a
        add a,a
        ld d,a
        ld e,c
        ld hl,CELLBUF
        ld b,16
m2hc5:  push bc
        ld a,3
        call m2_wadr
        ld bc,8*256+V9_VRAM
        otir
        ld a,e
        add a,128
        ld e,a
        jr nc,m2hc6
        inc d
m2hc6:  pop bc
        djnz m2hc5
        ret
        if (CELLBUF & 255) | (V9_HUD_SLOT0 & 3) | (M2H_PB >= V9_NBTOP) | (M2H_S+2 > M2_LOW0+240)
        error "msx/v9k/v9text.asm: m2_hud takes CELLBUF at a page, the HUD's slots in fours, top partners, M2H_S in scn_tab"
        endif

m2_vpon:                        ; (m2r3) the front's lasting views (FAR30's vf_pon, power-on's: layer B's page 2 and
        ld a,i                  ; row 58, layer A's page 1 and its scratch row 27), which map 2's play and shutters
        push af                 ; overwrite; x_front builds page 0's view from them (m2r3's front dumps after map 2's
        di                      ; game over: every view's name 0, the name entry not shown). The interrupts off
        ld hl,M2X_VPON          ; meanwhile, as at power-on (its address and command runs), then as they were
        call m2f
        pop af
        ret po
        ei
        ret

m2_palw:                        ; (FAR30's vb_palw's twin) B bytes from HL into the palette from R#14 = A, in the
        ld c,a                  ; vertical blank: VR's rise (the display's end), then 16 lines (HR's rises); the
        ld a,i                  ; interrupts off meanwhile and put back as they were; every wait capped
        push af
        di
        push bc
        ld de,0
m2pw0:  in a,(V9_STAT)          ; VR 0, then VR 1
        and 40h
        jr z,m2pw1
        dec de
        ld a,d
        or e
        jr nz,m2pw0
        jr m2pw4
m2pw1:  in a,(V9_STAT)
        and 40h
        jr nz,m2pw2
        dec de
        ld a,d
        or e
        jr nz,m2pw1
        jr m2pw4
m2pw2:  ld d,16
m2pw3:  ld e,0
m2pw3a: in a,(V9_STAT)          ; a line: HR 0, then HR 1
        and 20h
        jr z,m2pw3b
        dec e
        jr nz,m2pw3a
        jr m2pw4
m2pw3b: in a,(V9_STAT)
        and 20h
        jr nz,m2pw3c
        dec e
        jr nz,m2pw3b
        jr m2pw4
m2pw3c: dec d
        jr nz,m2pw3
m2pw4:  pop bc
        ld a,14
        out (V9_SEL),a
        ld a,c
        out (V9_REG),a
        ld c,V9_PALP
        otir
        pop af
        ret po
        ei
        ret
m2_pald:                        ; (EQ1) m2_palw at once: the caller is in the blank, past the border (right after an m2_palw)
        ld c,a
        ld a,i
        push af
        di
        push bc
        jr m2pw4
m2_rdyc: db 4,24,11, 0,15,4      ; READY?'s green and edge (msx/v9k/v9boot.asm vo_rdy's)
m2_zero: ds 48,0                 ; bank 0 black (the game over)

; --- (m2r5, 2026-12-13) STAGE CLEAR on maps 1 and 2, as the arcade's: its end states' text $D with the jingle $3B (state
; 3, $9A50: docs/ARCADE_ANALYSIS.md), row 15, columns 11-21, palette 0 (green, edge, black shadow), over the play until the
; closing's rows cover it (MAME: m2n's text layer from t02200, the jingle at 2193; endfx's map 1 over the TV sign).
; - msx/far2.asm x_ed_clr (the clear's events from the silence after ED-209's death on map 1, after the van's end on map
;   2: ED_PH 3 on) calls sc_arm with its jingle $3B (ecl_tab's event 3, ecl_v9): v9_pic's HUD call (V9P_HUDC, page 0) to
;   sc_hud. The MSX2 edition's STAGE CLEAR (msx/weapons.asm x_w_hud into h_row) never runs in this build: msx/frame.asm's
;   V9K picture has no hud_update. Before ED_PH 3 nothing of this runs: map 1's code and RAM are the product's to
;   ED-209's death.
; - sc_hud: the map's own HUD (FAR30's v9h_hud on map 1, m2_hud on map 2), then, from the jingle on (clr_ev 4: ecl_tab's
;   event 3 sent), six sprites at x 88-183, line SC_Y, in front of the play's (right after the
;   HUD's, counted on their lines as the HUD's). Their cells are the letters of tools/v9k/m2r5/mksclr.py (the arcade's
;   text ROMs: build/v9k/game/sclr.inc), in the part-1 slots of the shown pairs of the HUD's blocks SC_B0 to SC_B0+5 (row
;   2-3's HI and score columns 12-21, rows 4-5's TIME: part 0 only, so their part-1 cells never show; m2_hud's partners
;   are blocks 1 and 2). A block that flips (hud_cells: its new pair, part 1 zeros) gets its cell again in its new pair
;   before the picture that shows it (m2_hud's rule): never a shown slot.
; - The colours: the arcade's green, edge and black (5 bits, READY?'s vo_rdy) in three entries of a sprite bank that no
;   character shows at the clear (sc_pens by map, measured: tools/v9k/m2r5/sclr_lines.py), written at the first picture
;   (no pixel shows them: K0's rule; HV1: each in a line's blank, msx/v9k/v9bflow.asm sc_pal) and put back from the map's palette after the closing (sc_rest, the display black).
; - fl_go (the closing's start) puts the HUD call back (sc_off); the closing (FAR30's v9b_eclose, m2_eclose) closes
;   STAGE CLEAR's sprites with the picture, as any shown sprite.
        include "sclr.inc"      ; (SC_CELLS, SC_TEXT_X, SC_TEXT_Y: tools/v9k/m2r5/mksclr.py)
SC_B0:     equ 3                ; the first of the six blocks whose part-1 slots hold the cells
SC_Y:      equ SC_TEXT_Y        ; the sprites' first line (the cells' rows 0-7: the arcade's lines 120-127)
sc_pens:   db 3, 7, 8, 15       ; map 1: sprite bank 3, pens 7, 8, 15 for green, edge, shadow (entries 55, 56, 63)
           db 1, 5, 13, 14      ; map 2: sprite bank 1 (the effects, the hostage, the bikes, the chainsaw thug), pens 5,
                                ; 13, 14 (entries 21, 29, 30): from the van's death on only the fire's 11 and 15 show
           db 2, 12, 7, 4       ; (jy9) map 4: sprite bank 2, pens 12, 7 (a hit flash's two darker greens, entries 44, 39: they
                                ; take STAGE CLEAR's meanwhile) and 4 (black): map 2's are the living enemies', HELP's and the
                                ; shots' there, which the arcade leaves alive to the end: they went green
sc_rgb:    db 4,24,11, 0,15,4, 0,0,0   ; the arcade's green (34, 195, 90), edge (0, 123, 34) and black, 5 bits (vo_rdy's)

sc_arm:                         ; (msx/far2.asm ecl_v9: x_ed_clr's jingle $3B) v9_pic's HUD call to sc_hud, once
        ld a,(st_map)           ; (maps 1 and 2; jy2: and 4, whose set is map 2's yet: no map left out)
        dec a
        cp 2
        nop
        ld a,i                  ; (page 0 on its RAM meanwhile, the interrupts off: fl_hook's)
        push af
        di
        in a,(0A8h)
        push af
        or 3
        out (0A8h),a
        ld a,(V9P_HUDC+1)       ; map 1's (FAR30's v9h_hud) or map 2's (FAR34's m2_hud): to sc_hud; armed: left
        ld hl,(V9P_HUDC+3)
        ld de,FAR_AT+15
        cp FAR30_BANK
        jr z,sqa1
        cp FAR34_BANK
        jp nz,flh9
        ld de,FAR_AT+21
sqa1:   or a
        sbc hl,de
        jp nz,flh9
        ld a,FAR34_BANK
        ld (V9P_HUDC+1),a
        ld hl,FAR_AT+27
        ld (V9P_HUDC+3),hl
        ld a,1
        ld (SC_ST),a
        xor a
        ld (SC_PH),a
        jp flh9

sc_off:                         ; (fl_go, the closing's start) the HUD call back: map 1's, or map 2's m2_hud (fl_unhk's after)
        ld a,i
        push af
        di
        in a,(0A8h)
        push af
        or 3
        out (0A8h),a
        ld a,(V9P_HUDC+1)
        cp FAR34_BANK
        jp nz,flh9
        ld hl,(V9P_HUDC+3)
        ld de,FAR_AT+27
        or a
        sbc hl,de
        jp nz,flh9
        ld hl,FAR_AT+21
        ld a,(st_map)
        dec a
        ld a,FAR34_BANK
        jr nz,sqo1
        ld hl,FAR_AT+15
        ld a,FAR30_BANK
sqo1:   ld (V9P_HUDC+1),a
        ld (V9P_HUDC+3),hl
        jp flh9

sc_rest:                        ; (fl_go, after the closing: the display black) STAGE CLEAR's entries back from the map's
        ld a,(SC_ST)            ; palette, STAGE CLEAR off
        cp 2
        ld a,0
        ld (SC_ST),a
        ret nz
        call sc_map
        ld a,(sh_8)
        push af
        ld a,(v9_hbank)
        call map8
        ld b,3
sqr1:   push bc
        ld a,b
        call sc_ent
        ld b,3
        call fl_pals
        pop bc
        djnz sqr1
        pop af
        jp map8

sc_swp:                         ; the blank's runs (SWRAM: their count, then each R#14, 3n, the bytes: msx/v9k/v9view.asm
        ld hl,SWRAM             ; hud_blank's swap at every VBL; map 2's cover bank 1's entries) take STAGE CLEAR's
        ld b,(hl)               ; colours where they cover its entries (map 1's entries are in none). After the clear the
        inc hl                  ; entry or the front comes, whose round start copies the runs again (v9_mapset)
sqw1:   ld a,b
        or a
        ret z
        push bc
        ld a,(hl)
        inc hl
        rrca
        rrca
        and 03Fh
        ld c,a                  ; C = the run's first entry
        ld a,(hl)
        inc hl
        ld (SC_T),a             ; its bytes (3n)
        ld b,3
sqw2:   push bc
        push hl
        ld a,b
        call sc_ent
        sub c
        jr c,sqw3               ; below the run
        ld e,a
        add a,a
        add a,e
        ld e,a                  ; 3 (the entry - the first)
        ld a,(SC_T)
        dec a
        cp e
        jr c,sqw3               ; past the run
        ld d,0
        add hl,de
        ex de,hl                ; DE -> the entry's bytes in the run
        ld a,b                  ; HL = sc_rgb + 3 (B - 1)
        dec a
        ld l,a
        add a,a
        add a,l
        ld l,a
        ld h,0
        ld bc,sc_rgb
        add hl,bc
        ld bc,3
        ldir
sqw3:   pop hl
        pop bc
        djnz sqw2
        ld a,(SC_T)
        ld e,a
        ld d,0
        add hl,de               ; the next run
        pop bc
        dec b
        jr sqw1

sc_map:                         ; IX -> the map's pens (sc_pens)
        ld ix,sc_pens
        ld a,(st_map)
        dec a
        ret z
        ld ix,sc_pens+4
        dec a
        ret z
        ld ix,sc_pens+8
        ret
sc_ent:                         ; A = 1, 2, 3 (green, edge, shadow): A = its entry (16 x the bank + the pen); IX kept
        push ix
        ld e,a
        ld d,0
        add ix,de
        ld a,(ix+0)
        pop ix
        ld e,a
        ld a,(ix+0)
        add a,a
        add a,a
        add a,a
        add a,a
        add a,e
        ret

sc_hud:                         ; (v9_pic's HUD call, FAR_AT+27, armed by sc_arm) the map's HUD, then STAGE CLEAR
        ld a,(st_map)
        dec a
        jr nz,sqh0
        ld a,FAR30_BANK
        ld hl,FAR_AT+15
        call fx_far
        jr sqh1
sqh0:   call m2_hud
sqh1:   ld a,(SC_ST)
        or a
        ret z
        ld a,(clr_ev)           ; (the jingle $3B sent: x_ed_clr's events 0-3 done)
        cp 4
        ret c
        call sc_map
        ld a,(SC_ST)
        cp 2
        jr z,sqh4
        ld a,2                  ; the first picture: the colours, the six cells
        ld (SC_ST),a
        ld b,3
sqh2:   push bc
        ld a,b
        call sc_ent
        ld c,b                  ; HL = sc_rgb + 3 (B - 1)
        dec c
        ld b,0
        ld l,c
        ld h,b
        add hl,hl
        add hl,bc
        ld bc,sc_rgb
        add hl,bc
        ld b,3
        call sc_pal             ; (HV1: in a line's blank; fl_paln wrote them while the V9990 draws)
        pop bc
        djnz sqh2
        call sc_swp
        ld hl,SC_CELLS
        ld c,0
sqh3:   push bc
        call sc_cell
        pop bc
        inc c
        ld a,c
        cp 6
        jr c,sqh3
        jr sqh6
sqh4:   ld hl,SC_CELLS          ; a later picture: a block flipped since its cell went in gets it in its new pair
        ld c,0
sqh5:   push bc
        push hl
        ld a,(SC_PH)
        ld b,c
        inc b
sqh5a:  rrca
        djnz sqh5a
        ld a,0
        rla
        ld hl,HUDP+SC_B0        ; (z80asm takes "low" and "high" for IX's halves: no such operators here)
        ld e,c
        ld d,0
        add hl,de
        ld e,a
        ld a,(hl)
        and 1
        cp e
        pop hl
        push hl
        call nz,sc_cell
        pop hl
        ld de,48
        add hl,de
        pop bc
        inc c
        ld a,c
        cp 6
        jr c,sqh5
sqh6:   ld hl,HUDP+SC_B0+5      ; SC_PH: the six blocks' phases now
        ld b,6
        ld c,0
sqh6a:  ld a,(hl)
        rra
        rl c
        dec hl
        djnz sqh6a
        ld a,c
        ld (SC_PH),a
        ld c,0                  ; the six sprites
sqh7:   ld a,(nsat)
        cp 125
        ret nc
        push bc
        ld a,c
        add a,SC_B0
        ld (blk_k),a            ; (put_raw2's group on map 2: the top one)
        ld c,a
        call m2h_slot           ; A = the slot (B, HL lost)
        ld e,a
        ld a,(ix+0)
        ld (pbank),a
        pop bc
        push bc
        ld a,c
        add a,a
        add a,a
        add a,a
        add a,a
        add a,SC_TEXT_X
        ld c,a
        ld b,0
        ld a,e
        ld de,SC_Y
        call r0_putraw
        ld a,(nsat)             ; byte 3's bank as sc_pens has it (map 2's put_raw2 maps the bank through the MT's
        dec a                   ; HUDPB, banks 2 and 0 only)
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        ld de,SATBUF+3
        add hl,de
        ld a,(ix+0)
        rrca
        rrca
        ld e,a
        ld a,(hl)
        and 03Fh
        or e
        ld (hl),a
        pop bc
        inc c
        ld a,c
        cp 6
        jr c,sqh7
        ret

sc_cell:                        ; C = cell c, HL -> its 48 bytes, IX -> the map's pens: into block SC_B0 + c's part-1 slot of
        push hl                 ; its shown pair (rows 0-7 its letters, 8-15 zeros); HL past its bytes after
        ld a,c
        add a,SC_B0
        ld c,a
        call m2h_slot           ; A = the slot (B, HL lost): 3:DE = 30000h + 2048 (slot / 16) + 8 (slot mod 16)
        ld e,a
        and 0Fh
        add a,a
        add a,a
        add a,a
        ld c,a
        ld a,e
        rrca
        rrca
        rrca
        rrca
        and 0Fh
        add a,a
        add a,a
        add a,a
        ld d,a
        ld e,c
        pop hl
        ld b,16
sqc1:   push bc
        push de
        ld a,3
        call m2_wadr
        pop de
        pop bc
        push bc
        push de
        ld a,b
        cp 9
        jr c,sqc2
        ld b,(hl)               ; the left 8 pixels: the green's, the edge's and the shadow's masks' high bytes
        inc hl
        inc hl
        ld c,(hl)
        inc hl
        inc hl
        ld d,(hl)
        dec hl
        dec hl
        dec hl
        call sc_8px
        ld b,(hl)               ; the right 8: their low bytes
        inc hl
        inc hl
        ld c,(hl)
        inc hl
        inc hl
        ld d,(hl)
        inc hl
        call sc_8px
        jr sqc3
sqc2:   ld b,8
        xor a
sqc2a:  out (V9_VRAM),a
        djnz sqc2a
sqc3:   pop de
        ld a,e
        add a,128
        ld e,a
        jr nc,sqc4
        inc d
sqc4:   pop bc
        djnz sqc1
        ret
sc_8px:                         ; B, C, D: 8 pixels' green, edge and shadow bits (bit 7 the left): 4 bytes out, 2 a byte
        push hl
        ld e,4
sq8a:   call sc_px
        add a,a
        add a,a
        add a,a
        add a,a
        ld l,a
        call sc_px
        or l
        out (V9_VRAM),a
        dec e
        jr nz,sq8a
        pop hl
        ret
sc_px:  xor a                   ; the next pixel's pen (the map's: IX+1 green, IX+2 edge, IX+3 shadow), or 0
        sla d
        jr nc,sqp1
        ld a,(ix+3)
sqp1:   sla c
        jr nc,sqp2
        ld a,(ix+2)
sqp2:   sla b
        ret nc
        ld a,(ix+1)
        ret
        if (SC_B0 + 5 >= V9_NBTOP) | (SC_B0 <= M2H_PB) | (SC_TEXT_X + 80 > 255)
        error "msx/v9k/v9text.asm: STAGE CLEAR's blocks are top blocks past m2_hud's partners, its x within 8 bits"
        endif
