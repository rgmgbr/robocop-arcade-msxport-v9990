; msx/rtext.asm (included by msx/far7.asm; b6g): the texts between the rounds, as the arcade's stage_text
; ($1A7E4: after a clear, the shutter closed) and intro_text ($1A6E8: the next round's, before PLAYER 1
; READY?), REA and MAME frame by frame (build/m2/f5/b6g/mame/clear1; docs/ARCADE_ANALYSIS.md, "The texts
; between the rounds"). A frame a character, opaque on black, behind a cursor shown while bit 1 of the
; frame count is set (the arcade's $FF800A, a count of its frame waits; here vbl_count's: 2 VBLs on, 2 off);
; at a line's end its cursor cells are cleared in the next line's first frame; after the last line the
; cursor blinks 32 VBLs in the arcade, RT_HOLD (96) here: the user's departure (2026-11-18, "o TEMPO DE ESPERA de
; uma para a proxima": a finished text holds three times as long; nothing else slower). An attack pressed ends a
; text after its fifth character, or during its hold
; ($FF8DD1 bit 4, read_inputs $18A2: a new press, or one every 48 frames while it is held; b6j: the joystick's
; A in port 1 or port 2, or SPACE). The glyphs and records: the blob RTX
; (tools/msxfront.py rounds; RT_W the white's entry, RT_R BONUS's red), at 8000h meanwhile (8000h's bank
; given back after). The glyphs go into page 0's lines rt_base + their display line, mod 256 on the vertical
; maps (their ring under R#23). CPU writes only, each right after a VBL: a character is whole in the frame
; it first shows (the beam reaches the texts' first line, display line 42, about 6 ms after the VBL).

x_rt_stage:                     ; (msx/far2.asm x_flow_go, through far_go: the shutter closed, the display
        ld a,(sh_8)             ; unscrolled on page 0, rt_t0 = vbl_count at the closing's end) the clear's
                                ; text of st_map from that VBL + 6 (MAME: 6 black frames), on its own
                                ; palette: the shown grade's with RT_W and RT_R (TXT_BUF: the stage is over)
        ld (rt_8000),a
        ld a,RTX_BANK
        call map8
        if V9K                  ; (m2r) msx/v9k/v9flow.asm's: C = 0 the clear's text, 1 the next round's intro (st_map's),
        ld a,2                  ; typed on the V9990's T (msx/v9k/v9text.asm: display line E on T's line E + 2), the
        ld (rt_base),a          ; store's keys in its frames (rt_vbl); its first character's VBL waited for there
        ld hl,RTX_STAGE
        dec c
        jr nz,rtsv
        ld hl,RTX_INTRO
rtsv:   ld a,(st_map)
        call rt_text
        call nz,rt_type
        else
        call pal_of
        ld de,TXT_BUF
        ld bc,32
        ldir
        ld hl,RT_WRB+256*RT_WG
        ld (TXT_BUF+2*RT_W),hl
        ld hl,RT_RRB+256*RT_RG
        ld (TXT_BUF+2*RT_R),hl
        ld hl,TXT_BUF
        di                      ; (the VBL reads both)
        ld (pal_base),hl
        xor a
        ld (grade),a
        ei
        call rt_base_set
        ld a,(st_map)
        ld hl,RTX_STAGE
        call rt_text            ; HL -> the map's text (0: none)
        jr z,rt_done
        push hl
rts1:
        ld a,(rt_t0)            ; (the first character's VBL: the closing's + 6)
        ld b,a
        ld a,(vbl_count)
        sub b
        cp 5
        jr nc,rts2
        call rt_vbl
        jr rts1
rts2:
        pop hl
        call rt_type
        endif
rt_done:
        ld a,(rt_8000)
        jp map8

x_rt_intro:                     ; (msx/gameinit_far.asm, the next round: after isr_install, page 0 black, no
        if V9K                  ; (m2r) none here: round 2's intro is typed by msx/v9k/v9flow.asm before the restart
        if D4_ON                ; into it (the labs' none): the V9958 quiet. (m2r2) D4's start at round 2: its intro
        ld a,(st_map)           ; as by play there (msx/v9k/v9text.asm fl_d4i); (jy2) round 4's (msx/v9k/v9map4.asm), (nf2)
        ld hl,r4_d4i35          ; round 5's (map 3, msx/v9k/v9map5.asm)
        sub 3
        ld b,FAR41_BANK
        jr z,rtiv
        dec a
        ld b,FAR35_BANK
        jr z,rtiv
        ld b,FAR34_BANK
        ld hl,FAR_AT+18
rtiv:   ld a,b
        jp fx_far
        else
        ret
        endif
        else
        ld a,(sh_8)             ; READY? yet) its intro typed on the map's palette with RT_W white (PAL_RAM:
        ld (rt_8000),a          ; the map's grades, or stage 1's copied there; msx/far4.asm x_tx_off puts the
        ld a,RTX_BANK           ; map's own back before the scene shows); returns right after a VBL with the
        call map8               ; intro's lines black again (the caller draws READY? in that frame)
        ld hl,(pal_base)
        ld de,PAL_RAM
        or a
        sbc hl,de
        jr z,rti1
        add hl,de               ; (stage 1's set: its grades, pal_tx with READY?'s edge, into PAL_RAM)
        ld bc,32*GRADES
        ldir
        ld hl,PAL_RAM
        di
        ld (pal_base),hl
        ei
rti1:
        ld hl,PAL_RAM+2*RT_W    ; RT_W white under each grade (shown from the next VBL: the VBL writes 8-15)
        ld b,GRADES
        ld de,32-1
rti2:
        ld (hl),RT_WRB
        inc hl
        ld (hl),RT_WG
        add hl,de
        djnz rti2
        call rt_base_set
        ld a,(st_map)
        ld hl,RTX_INTRO
        call rt_text
        jr z,rt_done
        push hl
        call rt_type
        call rt_vbl             ; (the frame after its last: PLAYER 1 READY?, MAME's 5681)
        pop hl                  ; its lines black: an HMMV a line, the width of its characters and its two
        ld b,(hl)               ; cursor cells (DX, NX in pixels), each done before the beam's line
        inc hl
rti3:
        push bc
        ld a,(hl)
        inc hl
        ld e,a                  ; E = its display line
        ld a,(hl)
        inc hl
        add a,a
        add a,a
        add a,a
        ld (fx_cmd+4),a         ; DX = the column x 8
        inc hl                  ; (its mode: the intros have no tall line)
        ld a,(hl)
        inc hl
        ld c,a
        push hl
        ld b,0
        add hl,bc
        ex (sp),hl              ; (the next line)
        add a,2
        add a,a
        add a,a
        add a,a
        ld (fx_cmd+8),a         ; NX = (count + 2) x 8
        ld a,(rt_base)
        add a,e
        ld e,a                  ; E = its first page line (mod 256)
        neg                     ; (the lines before the ring's wrap: 256 - E, 0 for 0)
        jr z,rti4
        cp 8
        jr nc,rti4
        ld d,a
        call rt_hmmv            ; D lines from E, then 8 - D from line 0
        ld a,8
        sub d
        ld d,a
        ld e,0
        call rt_hmmv
        jr rti5
rti4:
        ld d,8
        call rt_hmmv
rti5:
        pop hl
        pop bc
        djnz rti3
        call vdp_wait
        jp rt_done
        endif

        if V9K == 0             ; (m2r) the V9958's only (the V9990's T: msx/v9k/v9text.asm)
rt_hmmv:                        ; HMMV black (entry 1) of D lines from page 0's line E, at fx_cmd's DX and NX
        push de
        xor a
        ld (fx_cmd+5),a
        ld (fx_cmd+7),a
        ld (fx_cmd+9),a
        ld (fx_cmd+11),a
        ld (fx_cmd+13),a
        ld a,e
        ld (fx_cmd+6),a         ; DY
        ld a,d
        ld (fx_cmd+10),a        ; NY
        ld a,011h
        ld (fx_cmd+12),a
        ld a,0C0h
        ld (fx_cmd+14),a
        ld hl,fx_cmd
        call vdp_cmd
        pop de
        ret

rt_base_set:                    ; rt_base: the page line of display line 0 (VIEW_Y; the vertical maps cur_r23)
        ld a,VIEW_Y
        ld hl,st_flags
        bit 0,(hl)
        jr z,rbs1
        ld a,(cur_r23)
rbs1:
        ld (rt_base),a
        ret

        endif
rt_text:                        ; A = the map, HL = RTX_STAGE or RTX_INTRO -> HL -> its text, Z: none
        add a,a
        ld e,a
        ld d,0
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        or h
        ret

rt_vbl:                         ; the next VBL (the interrupt routine counts them)
        if V9K                  ; (m2r) msx/v9k/v9flow.asm fl_step: the store's next keys, then the next VBL
        if RT_B9                ; (bn2) FAR9's copy, the bonus round's texts: msx/v9k/v9bonus.asm's loader, then the next VBL
        jp b9_tv
        else
        ld a,FAR34_BANK
        ld hl,FAR_AT+6
        jp fx_far
        endif
        else
        ld a,(vbl_count)
        ld b,a
rtv1:
        ld a,(vbl_count)
        cp b
        jr z,rtv1
        ret
        endif

rt_type:                        ; HL -> a text (its line count; by line: its display line, column, mode,
        ld a,(hl)               ; count and glyphs): a character a VBL, then its cursor 32 VBLs, or to an
        inc hl                  ; attack's press
        ld (rt_lines),a
        xor a
        ld (rt_cnt),a
        ld (rt_n),a
        ld (rt_hold),a
        push hl
        call rt_attack          ; (attack's state now: a press held from before is no new one)
        pop hl
rty1:
        ld (rt_ptr),hl
        call rt_vbl
        ld a,(rt_n)             ; (a line just ended: its cursor's cells cleared, the next line's header)
        or a
        jr nz,rty3
        ld a,(rt_cnt)
        or a
        call nz,rt_clear
        ld hl,rt_lines
        ld a,(hl)
        or a
        jr z,rt_blink
        dec (hl)
        ld hl,(rt_ptr)
        ld de,rt_line
        ld bc,4
        ldir                    ; (rt_line, rt_col, rt_mode, rt_n)
        ld (rt_ptr),hl
rty3:
        ld hl,(rt_ptr)
        ld a,(hl)
        inc hl
        ld (rt_ptr),hl
        call rt_cell
        ld hl,rt_col
        inc (hl)
        ld hl,rt_cnt
        inc (hl)
        ld hl,rt_n
        dec (hl)
        ld a,(vbl_count)
        and 2
        ld a,1                  ; (the cursor's glyph)
        call nz,rt_curs
        call rt_attack
        ld hl,(rt_ptr)
        jr z,rty1
        ld a,(rt_cnt)
        cp 5
        jr c,rty1
        ret                     ; (after its fifth: ended)
RT_HOLD:   equ 3*32             ; (b6j, the user's order 2026-11-18: a typed text holds three times the arcade's
                                ; 32 frames before the next screen; the typing and the cursor's blink as the arcade's)
rt_blink:                       ; its cursor RT_HOLD VBLs: this VBL's the first
        ld b,RT_HOLD
rtb1:
        push bc
        ld a,(vbl_count)
        and 2
        jr z,rtb2
        ld a,1
rtb2:
        call rt_curs
        call rt_attack
        pop bc
        ret nz
        dec b
        ret z
        push bc
        call rt_vbl
        pop bc
        jr rtb1
rt_clear:                       ; the cursor's cell and the next blank (a tall line's lower row)
        xor a
        call rt_curs
        ld hl,rt_col
        inc (hl)
        xor a
        call rt_curs
        ld hl,rt_col
        dec (hl)
        ret
rt_curs:                        ; A = a glyph in the cursor's cell (rt_col; a tall line's lower row)
        ld c,a
        ld a,(rt_mode)
        or a
        ld a,(rt_line)
        jr z,rtc1
        add a,8
rtc1:
        ld e,a
        ld a,c
        jr rt_glyph
rt_cell:                        ; A = a glyph at (rt_col, rt_line); a tall line's lower half (A + 1) under it
        ld c,a
        ld a,(rt_line)
        ld e,a
        ld a,c
        push af
        call rt_glyph
        pop af
        ld c,a
        ld a,(rt_mode)
        or a
        ret z
        ld a,(rt_line)
        add a,8
        ld e,a
        ld a,c
        inc a
rt_glyph:                       ; A = a glyph, E = a display line: its 8 rows at rt_col, into page 0's lines
        ld l,a                  ; rt_base + E on, mod 256 (BC, DE, HL spent)
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld bc,RTX_GLYPH
        add hl,bc
        ld a,(rt_base)
        add a,e
        ld e,a
        ld a,(rt_col)
        add a,a
        add a,a
        ld d,a                  ; D = its byte in the line
        ld b,8
        if V9K                  ; (m2r) the V9990's T (msx/v9k/v9text.asm): its line E x 128 + D in layer A's
rtg1:   push bc                 ; patterns (A18-16 0), the address set with the interrupts off (R#0-R#2)
        ld a,e
        rrca
        and 080h
        or d
        ld c,a
        ld a,e
        srl a
        ld b,a
        di
        xor a
        out (064h),a
        ld a,c
        out (063h),a
        ld a,b
        out (063h),a
        xor a
        out (063h),a
        ei
        ld bc,4*256+060h
        otir
        pop bc
        inc e
        djnz rtg1
        ret
        else
rtg1:
        push bc
        push hl
        ld a,e
        and 07Fh
        srl a
        ld h,a
        ld a,e
        rrca
        and 080h
        or d
        ld l,a
        ld a,e
        rlca
        and 1                   ; (A14: the page's lower or upper half)
        call vram_ati
        pop hl
        ld bc,4*256+VDP_DATA
        otir
        pop bc
        inc e
        djnz rtg1
        ret
        endif

rt_attack:                      ; NZ: attack pressed since the last call, a call a VBL (the arcade's $FF8DD1 bit 4,
        ld a,15                 ; read_inputs $18A2: a new press, or one more each 48 frames it is held, $FF8DD4):
        di                      ; the joystick's A in port 1 or port 2, or SPACE (as msx/input.asm read_input: the
        out (0A0h),a            ; interrupts off for each PSG register's select and access only)
        in a,(0A2h)
        and 0BFh                ; (port 1)
        out (0A1h),a
        ei
        ld a,14
        di
        out (0A0h),a
        in a,(0A2h)
        ei
        cpl
        and 010h
        ld c,a
        ld a,15                 ; (b6j) port 2, as the BIOS's GTTRIG selects it: its pin 8 low (b5), b6 set
        di
        out (0A0h),a
        in a,(0A2h)
        and 0DFh
        or 04Ch
        out (0A1h),a
        ei
        ld a,14
        di
        out (0A0h),a
        in a,(0A2h)
        ei
        cpl
        and 010h
        or c
        ld c,a
        ld a,15                 ; (port 1 again, read_input's)
        di
        out (0A0h),a
        in a,(0A2h)
        and 0BFh
        out (0A1h),a
        ei
        ld a,8
        call kb_row
        rrca
        jr c,rta1
        ld c,010h
rta1:
        ld hl,rt_fire
        ld a,(hl)
        ld (hl),c
        ld b,a                  ; (B: the last call's)
        and c
        ld hl,rt_hold
        jr z,rta2
        inc (hl)                ; held over both calls: a press at its 48th
        ld a,(hl)
        cp 48
        jr c,rta3
        ld (hl),0
        or 1
        ret
rta2:
        ld (hl),0
rta3:
        ld a,b
        cpl
        and c
        ret
