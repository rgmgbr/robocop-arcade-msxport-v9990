; msx/far15.asm: the fifteenth far bank (FAR15_BANK: tools/mkrom.py names it after this file), mapped at A000h
; while its code runs: BEST PLAYERS live (step F13b; docs/dossiers/F9F13_bonus2_ending.md section 4.3, V there).
;
; The table: the arcade's ten records of 16 bytes ($FF8ED8; name 8, score 4 BCD, RD a word, the play time's
; minutes and seconds) at hs_tab (msx/ram.inc: the BIOS's KBUF, above restart's clear), the ROM's defaults ($F0A,
; blob BPD's BPD_DEF) copied there whenever its signature or sum is wrong: random power-on RAM, or a BIOS that wrote
; it. The arcade copies them at each boot ($EF2-$F04); here they last from power-on to power-off (a reset keeps them
; where the BIOS leaves the buffer alone).
; The play time ($1586-$15A4): msx/sound.asm x_pcm_vbl counts every VBL while hs_on is set, the arcade's frames
; (57.444853 Hz against the VBL's 59.9227 or 50.1589, in 8.16 fixed point since F13c) into seconds of 58 frames,
; BCD, minutes after 60; from the start (msx/far3.asm fr_go: bt_start) to the record (GAME OVER's end or the
; ending's). VBLs with the interrupts off (the map's loads: 56 at a game's start) are not counted.
; The record ($1DC2E): a score at least the tenth's takes the tenth's place (name 0, score, RD = the map,
; $FFB218, 8 after the ending: "AL", the time) and goes up while it is at least the one above ($1DC84-$1DCA6);
; then restart's front mode 4 (msx/far3.asm x_front): the name entry ($1DEBA, bt_entry) before the attract.
; A score under the tenth's: the attract at once (restart's mode 0, as before).
; Entry points (msx/equ.inc), each reached through kb_map (A = FAR15_BANK, HL = the entry):
;   bt_over   (msx/far2.asm fg_over, after GAME OVER's 4 s) never returns: the record, then restart
;   bt_end    (msx/far13.asm nd_after, F13a's ending after score code $37) the same, RD "AL"
;   bt_start  (msx/far3.asm fr_go) the play time from 0; back to FAR3
;   bt_rows   (msx/far3.asm bp_screen, BPD at 8000h) HL -> the table's rows as bp_type's text; back to FAR3
;   bt_entry  (msx/far3.asm x_front, the front's mode 4, its routine installed, page 1 black and shown, the
;             display still off) the name entry, then the palette black; back to FAR3
        include "main_labels.inc"
        include "v9k/fvmac.inc"
        org FAR_AT
j_bt_over:   jp x_bt_over
j_bt_end:    jp x_bt_end
j_bt_start:  jp x_bt_start
j_bt_rows:   jp x_bt_rows
j_bt_entry:  jp x_bt_entry
j_zj_new:    jp x_zj_new
j_zj_run:    jp x_zj_run
j_zj_need:   jp x_zj_need
j_zr_vram:   jp x_zr_vram
j_fr_isr:    jp x_fr_isr       ; (FZ1) the front's interrupt routine (msx/far3.asm's far call)
        if V9K
j_bk_rows:   jp x_bk_rows
        endif
        if V9K & (LAB != 55)
j_zt_title:  jp x_zt_title     ; (om0)
j_zt_film:   jp x_zt_film
j_zt_pat:    jp x_zt_pat       ; (oc0)
j_zt_pwr:    jp x_zt_pwr
        endif

BT_SIG:    equ 0B7A5h          ; hs_sig when the table is valid
BT_TUNE:   equ 10              ; the entry's tune $3D (msx/sound.asm's number: tools/msxmusic.py MUSIC_MAPS)
; --- RAM of the front's mode 4 (restart has cleared it: maps 2-7's code overlay's room, unused by the front)
BT_W:      equ 0C400h
bt_txt:    equ BT_W            ; the rows' text: 10 x at most 36 bytes, then FFh
bt_x:      equ BT_W+380        ; bt_text's cell
bt_y:      equ BT_W+381
bt_nmap:   equ BT_W+382        ; bt_mkrows: the names' glyph map (a word), the others' (a word), the columns' offset,
bt_omap:   equ BT_W+384        ;   the edited rank (FFh: none)
bt_cofs:   equ BT_W+386
bt_erank:  equ BT_W+387
be_cnt:    equ BT_W+388        ; the entry: the blink's count ($1E0EE's D5),
be_idx:    equ BT_W+389        ;   the stick's 8.8 index into bt_chars (a word, -$20(A6)),
be_tim:    equ BT_W+391        ;   TIME ($9FFF, -$20 a frame: a word, -4(A6)),
be_d3:     equ BT_W+393        ;   the letters left (D3),
be_cur:    equ BT_W+394        ;   -> the letter in the record (A1, a word),
be_cx:     equ BT_W+396        ;   its cell (A0),
be_y:      equ BT_W+397        ;   the row's line,
be_dig:    equ BT_W+398        ;   TIME's digit shown, the letter shown, the blink's phase shown,
be_shown:  equ BT_W+399
be_ph:     equ BT_W+400
be_acc:    equ BT_W+401        ;   the arcade's frames due x 256 (a word), vbl_count at the last look
be_vbl:    equ BT_W+403
bt_gn:     equ BT_W+404        ; bt_mkrows: this row's maps, the name's and the others' (words), the score's leading
bt_go:     equ BT_W+406        ;   digits left to skip
bt_skip:   equ BT_W+408
BT_ROWY:   equ 42              ; the rows' first line (the arcade's 56 + DY), 16 lines apart
BT_EDY:    equ 6               ; (F13c) the entry's rows that much lower (tools/msxfront.py EDY - DY): TIME at the
                               ; arcade's line 8 on our line 0, every row at the arcade's distance from it

; --- the record: GAME OVER's end (the map's RD) or the ending's ("AL"); then restart
x_bt_over:
        ld a,(st_map)           ; ($1DC5E: RD = $FFB218, the map; $3CE2's 3 and 4 are msx/v9k/v9text.asm m2_rec's, which plays here)
        jr q15_bto0
x_bt_end:
        ld a,8                  ; (the ending: map 8, "AL" at $1DE5E)
q15_bto0:
        ld (hs_rd),a
        xor a
        ld (hs_on),a            ; (the play time stops: the record takes it)
        call bt_valid
        ld hl,hs_tab+9*16+8     ; ($1DC38: the score under the tenth's: no record)
        ld de,score
        call bt_cmp
        jr c,bto_no
        ld hl,hs_tab+9*16       ; the record over the tenth ($1DC46-$1DC70)
        ld b,8
q15_bto1:
        ld (hl),0
        inc hl
        djnz q15_bto1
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
q15_bto2:
        ld a,(hs_rank)
        or a
        jr z,q15_bto4
        push hl
        ld de,8
        add hl,de
        ex de,hl                ; DE -> its score
        ld hl,-16
        add hl,de               ; HL -> the one above's
        call bt_cmp
        pop hl
        jr c,q15_bto4
        ld d,h
        ld e,l
        ld bc,-16
        add hl,bc               ; HL -> the one above, DE -> the record: swapped
        push hl
        ld b,16
q15_bto3:
        ld c,(hl)
        ld a,(de)
        ld (hl),a
        ld a,c
        ld (de),a
        inc hl
        inc de
        djnz q15_bto3
        pop hl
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
        jr q15_bto2
q15_bto4:
        call bt_seal
        ld a,4                  ; (the front's mode 4: the entry, then the attract)
        jr bt_restart
bto_no:
        xor a                   ; (the attract)
bt_restart:                     ; A = the front's mode: msx/far2.asm fx_restart_m's copy (snd_init under B800h:
        ld (fx_tmode),a         ; the MSX Pico+ rule)
        di
        ld a,SND_BANK
        call map8
        call snd_init
        ld a,SPR_BANK
        call map8
        if V9K                  ; (K10b, as msx/far2.asm fx_restart_m) the V9990 edition's V9958 keeps the boot's message:
        ld a,(RG0SAV)           ; R#0 its own, no line interrupt; R#1 untouched
        else
        ld a,006h               ; R#0: G4, no line interrupt
        endif
        out (VDP_CTRL),a
        ld a,080h+0
        out (VDP_CTRL),a
        if V9K == 0
        ld a,022h               ; R#1: the display off, the VBL interrupt
        out (VDP_CTRL),a
        ld a,080h+1
        out (VDP_CTRL),a
        endif
        ld a,(TB_KIND)          ; (TRB1) a Z80 turbo: the standard clock from here, before the S#1 read and its
        and 3                   ; S1_GAP turns (counted at 3.58 MHz); the game's routines' exits keep it (TB_MODE 1)
        jr z,q15_tb
        ld a,1
        ld (TB_MODE),a
        out (041h),a
q15_tb:
        ld a,1                  ; S#1 read (then S1_GAP turns: the Hotbit's 21/29 us), S#0 too
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a
        in a,(VDP_CTRL)
        ld b,S1_GAP
q15_btr1:
        djnz q15_btr1
        xor a
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a
        in a,(VDP_CTRL)
        im 1
        ld a,(fx_tmode)
        add a,a
        ld b,a
        ld a,(cpu_r8)
        or b
        jp restart

bt_cmp:                         ; C: the 4 BCD bytes at DE under those at HL (the highest first: $1DC3E's cmp.l)
        ld b,4
q15_bcm1:
        ld a,(de)
        cp (hl)
        ret nz
        inc de
        inc hl
        djnz q15_bcm1
        ret

; --- the table checked: its signature and sum, else the ROM's defaults (BPD_DEF, its bank at 8000h meanwhile)
bt_valid:
        ld hl,(hs_sig)
        ld de,BT_SIG
        or a
        sbc hl,de
        jr nz,btv_def
        call bt_sumc
        ld de,(hs_sum)
        or a
        sbc hl,de
        ret z
btv_def:
        ld a,(sh_8)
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
bt_seal:                        ; the signature and the sum after a change
        call bt_sumc
        ld (hs_sum),hl
        ld hl,BT_SIG
        ld (hs_sig),hl
        ret
bt_sumc:                        ; HL = the table's 160 bytes summed
        ld hl,0
        ld de,hs_tab
        ld b,160
q15_hsc1:
        ld a,(de)
        add a,l
        ld l,a
        jr nc,q15_hsc2
        inc h
q15_hsc2:
        inc de
        djnz q15_hsc1
        ret

; --- a game's start (msx/far3.asm fr_go: the arcade's counter from its frame 122, the start's)
x_bt_start:
        call bt_valid
        xor a
        ld (hs_on),a
        ld hl,0
        ld (hs_acc),hl
        ld (hs_sec),hl          ; (hs_sec and hs_min)
        ld (hs_fr),a
        inc a
        ld (hs_on),a
        ld a,FAR3_BANK
        jp mapa

; --- the attract's rows (bp_screen, BPD at 8000h): as tools/msxfront.py made BPD_ROWS from the defaults, from RAM
x_bt_rows:
        call bt_valid
        ld hl,BPD_GW            ; (the names white, the rest green, the columns as the attract's)
        ld (bt_nmap),hl
        ld hl,BPD_GG
        ld (bt_omap),hl
        xor a
        ld (bt_cofs),a
        dec a
        ld (bt_erank),a
        call bt_mkrows
        ld hl,bt_txt
        ld a,FAR3_BANK
        jp mapa

bt_mkrows:                      ; bt_txt: the ten rows ($1DDC2's): FEh, the line, the column; the rank (right
        ld de,bt_txt            ; at column 2), a space, the name's 8 cells, the score right at column 20 (its
        ld hl,hs_tab            ; zeros but the last as spaces, $1DEA8), a space, RD (2 BCD digits, 8 "AL"), a
        ld c,0                  ; space, mm:ss; the columns + bt_cofs; FFh. C = the rank - 1
q15_bmr1:
        push hl
        ld a,0FEh
        ld (de),a
        inc de
        ld a,c
        add a,a
        add a,a
        add a,a
        add a,a
        add a,BT_ROWY
        ld b,a
        ld a,(bt_cofs)          ; (F13c: the entry's, bt_cofs 1, BT_EDY lower)
        or a
        ld a,b
        jr z,q15_bmr0
        add a,BT_EDY
q15_bmr0:
        ld (de),a
        inc de
        ld a,(bt_erank)         ; (the edited row: every cell in the entry's pens)
        cp c
        ld hl,(bt_nmap)
        ld (bt_gn),hl
        ld hl,(bt_omap)
        ld (bt_go),hl
        jr nz,q15_bmr2
        ld hl,BPD_GE
        ld (bt_gn),hl
        ld (bt_go),hl
q15_bmr2:
        ld a,c
        cp 9
        ld a,(bt_cofs)
        jr z,q15_bmr3
        inc a
q15_bmr3:
        inc a
        ld (de),a               ; (column 2 for 1-9, 1 for 10)
        inc de
        ld a,c
        cp 9
        jr nz,q15_bmr4
        ld a,'1'
        call bt_put_o
        ld a,'0'
        jr q15_bmr5
q15_bmr4:
        add a,'1'
q15_bmr5:
        call bt_put_o
        xor a
        call bt_put
        pop hl
        push hl
        ld b,8                  ; the name
q15_bmr6:
        ld a,(hl)
        call bt_put_n
        inc hl
        djnz q15_bmr6
        call bt_lead            ; the score: B = its digits shown (1-8), after 9 - B spaces
        ld a,9
        sub b
q15_bmr7:
        push af
        xor a
        call bt_put
        pop af
        dec a
        jr nz,q15_bmr7
        ld a,8                  ; (the digits from the first shown: 8 - B to skip)
        sub b
        ld (bt_skip),a
        ld b,4
q15_bmr8:
        ld a,(hl)
        rrca
        rrca
        rrca
        rrca
        call bt_digs
        ld a,(hl)
        call bt_digs
        inc hl
        djnz q15_bmr8
        xor a
        call bt_put
        inc hl                  ; RD: its low byte ($1DE56: 2 digits; 8 "AL", $1DE5E)
        ld a,(hl)
        cp 8
        jr nz,q15_bmr9
        ld a,'A'
        call bt_put_o
        ld a,'L'
        call bt_put_o
        jr q15_bmr10
q15_bmr9:
        call bt_bcd
q15_bmr10:
        xor a
        call bt_put
        inc hl
        ld a,(hl)               ; minutes, ':', seconds ($1DE7A)
        call bt_bcd
        ld a,':'
        call bt_put_o
        inc hl
        ld a,(hl)
        call bt_bcd
        pop hl
        ld a,l
        add a,16
        ld l,a
        jr nc,q15_bmr11
        inc h
q15_bmr11:
        inc c
        ld a,c
        cp 10
        jp c,q15_bmr1
        ld a,0FFh
        ld (de),a
        ret
bt_lead:                        ; HL -> 4 BCD bytes: B = the digits from the first nonzero (1 at least); C, HL kept
        push bc
        push hl
        ld b,8
        ld c,4
q15_bld1:
        ld a,(hl)
        and 0F0h
        jr nz,q15_bld9
        dec b
        ld a,(hl)
        and 00Fh
        jr nz,q15_bld9
        dec b
        inc hl
        dec c
        jr nz,q15_bld1
        inc b
q15_bld9:
        pop hl
        ld a,b
        pop bc
        ld b,a
        ret
bt_digs:                        ; A's low nibble: a digit, unless among the skipped leading ones
        and 00Fh
        push af
        ld a,(bt_skip)
        or a
        jr z,q15_bdg1
        dec a
        ld (bt_skip),a
        pop af
        ret
q15_bdg1:
        pop af
        add a,'0'
        jr bt_put_o
bt_bcd:                         ; A = 2 BCD digits, both shown
        push af
        rrca
        rrca
        rrca
        rrca
        and 00Fh
        add a,'0'
        call bt_put_o
        pop af
        and 00Fh
        add a,'0'
bt_put_o:                       ; A = a character in the row's other cells' colour
        push bc
        ld bc,(bt_go)
        jr q15_bpu1
bt_put_n:                       ; A = a character of the name
        push bc
        ld bc,(bt_gn)
q15_bpu1:
        call bt_gl
        pop bc
bt_put:                         ; A = a glyph into the text
        ld (de),a
        inc de
        ret
bt_gl:                          ; A = a character (20h-5Fh, the entry's 8Bh-8Dh), BC -> its colour's map (tools/
        cp 080h                 ; msxfront.py BPD_MAPS): A = its glyph (0: none, a blank cell)
        jr c,q15_bgl1
        sub 030h
q15_bgl1:
        sub 020h
        jr c,q15_bgl0
        cp 040h
        jr nc,q15_bgl0
        push hl
        ld l,a
        ld h,0
        add hl,bc
        ld a,(hl)
        pop hl
        ret
q15_bgl0:
        xor a
        ret

; --- the name entry ($1DEBA; the dossier's run 3): on page 1, black, the arcade's text layer at once
x_bt_entry:
        ld a,BPD_BANK
        call map8
        call bt_valid
        ld hl,BPD_EPAL          ; (the entry's colours: pens 6 and 7 the edited row's, green first)
        call bt_pal
        ld hl,BPD_ETITLE
        call bt_text
        ld hl,BPD_EHEAD
        call bt_text
        ld hl,BPD_ETIME
        call bt_text
        ld hl,BPD_GG            ; (every row green, one column right of the attract's; the edited row in
        ld (bt_nmap),hl         ; the entry's pens)
        ld (bt_omap),hl
        ld a,1
        ld (bt_cofs),a
        ld a,(hs_rank)
        ld (bt_erank),a
        call bt_mkrows
        ld hl,bt_txt
        call bt_text
        ld a,(hs_rank)          ; the record's name: 'A' first ($1DEE8)
        add a,a
        add a,a
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,hs_tab
        add hl,de
        ld (be_cur),hl
        ld (hl),'A'
        ld a,(hs_rank)
        add a,a
        add a,a
        add a,a
        add a,a
        add a,BT_ROWY+BT_EDY
        ld (be_y),a
        ld a,5                  ; (the name's first cell, the entry's columns)
        ld (be_cx),a
        ld hl,09FFFh
        ld (be_tim),hl
        ld hl,0
        ld (be_idx),hl
        ld (be_acc),hl
        ld a,3
        ld (be_d3),a
        xor a
        ld (be_cnt),a
        dec a
        ld (be_dig),a
        ld (be_shown),a
        ld (be_ph),a
        ld a,(vbl_count)
        ld (be_vbl),a
        ld a,'9'                ; (TIME 9 and the 'A' before the display: $1DF98's text)
        ld (be_dig),a
        ld bc,BPD_GG
        call bt_gl
        ld hl,29*256+0
        call bt_cellxy
        ld a,9
        ld (be_dig),a
        ld a,'A'
        ld (be_shown),a
        ld bc,BPD_GE
        call bt_gl
        call be_cell
        ld hl,vbl_count         ; (F13c) the display on right after a VBL, never mid-frame (INT2's raster log: line
        if V9K                  ; 89 of the Expert's first frame). The VBL is counted by be_due, be_vbl kept
        ld a,(be_vbl)           ; (TM3J) at be_vbl's next VBL, the B1 draft's: P1's drawing of the two cells above
        cp (hl)                 ; may end just after it (2.4 ms later than the draft's in openMSX). Then the display
        jr z,q15_bdo1           ; comes on at once while the V9990 is still in that VBL's vertical non-display
        in a,(065h)             ; period (P#5 bit 6, VR: no picture line shown yet), else at the next VBL (on a
        and 040h                ; slower chip; and on one whose VR never shows); the entry's tune and its frames
        jr nz,q15_bdo2          ; then start at the draft's VBLs
        ld a,(hl)
        else
        ld a,(hl)
        endif
q15_bdo1:
        push de                 ; (FZ1) capped at 65,536 polls (over 0.2 s on the R800), then the count moved on here
        ld de,0
q15_fzc1:
        cp (hl)
        jr nz,q15_fzc2
        ex (sp),hl
        ex (sp),hl
        dec de
        ld b,a
        ld a,d
        or e
        ld a,b
        jr nz,q15_fzc1
        inc (hl)
q15_fzc2:
        pop de
q15_bdo2:
        ld bc,06201h            ; the display on
        v_wrreg
        if BT_TUNE
        ld a,BT_TUNE            ; the entry's tune ($3D at $1DC04)
        ld (mus_q),a
        endif
be_loop:
        call be_due
        call be_frame
        ld a,(be_tim+1)         ; (TIME out: the letter dropped, $1DF66)
        or a
        jr z,be_out
        ld a,(be_d3)
        or a
        jr nz,be_loop
        jr be_close
be_out:
        ld hl,(be_cur)
        ld (hl),0
be_close:                       ; ($1E11E) 97 frames of the blink, then sound $01 (silence)
        ld b,97
q15_bcl1:
        push bc
        call be_due
        call be_blink
        pop bc
        djnz q15_bcl1
        call bt_seal
        ld a,MQ_STOP
        ld (mus_q),a
        call bt_pqw             ; (the palette black at a VBL: the attract builds its picture unseen. F13c: written by
        ld hl,FR_PQB            ; the front's routine in the blank, msx/far3.asm fisr_rom, as bp_screen's palette
        ld de,FR_PQB+1          ; after it, which INT2's raster log had on line 38 of a shown frame)
        ld bc,31
        ld (hl),0
        ldir
        xor a
        ld b,32
        call bt_pqs
q15_bcl2:
        call bt_pqw           ; (written: at the next VBL) (FZ1: capped)
        ld hl,st_carry          ; (mode 4 kept the last round's score, lives and round: the next game starts anew,
        ld b,ST_CARRY           ; as after restart's mode 0)
q15_bcl3:
        ld (hl),0
        inc hl
        djnz q15_bcl3
        ld a,ENERGY             ; (UX1b2) the energy and its maximum a new game's: mode 4 keeps them
        ld (r_emax),a           ; (msx/far2.asm x_rs_clr)
        ld (r_energy),a
        xor a
        ld (front_mode),a
        ld a,FAR3_BANK
        jp mapa

be_frame:                       ; an arcade frame of the entry: its inputs ($18A2), the stick, TIME, the letter,
        call read_input         ; the blink, the buttons
        ld a,(joy)              ; ($1DFB0) left held: -$20, under 0 to $26FF
        bit 2,a
        jr z,q15_bf1
        ld hl,(be_idx)
        ld de,-020h
        add hl,de
        jr c,q15_bf0
        ld hl,026FFh
q15_bf0:
        ld (be_idx),hl
q15_bf1:
        call be_setc
        ld a,(joy)              ; right held: +$20, $27xx to 0
        bit 3,a
        jr z,q15_bf3
        ld hl,(be_idx)
        ld de,020h
        add hl,de
        ld a,h
        cp 027h
        jr nz,q15_bf2
        ld hl,0
q15_bf2:
        ld (be_idx),hl
q15_bf3:
        call be_setc
        ld hl,(be_tim)          ; ($1E038) TIME -$20, its digit the high byte's high nibble
        ld de,-020h
        add hl,de
        ld (be_tim),hl
        ld a,h
        rrca
        rrca
        rrca
        rrca
        and 00Fh
        ld hl,be_dig
        cp (hl)
        jr z,q15_bf4
        ld (hl),a
        add a,'0'
        ld bc,BPD_GG
        call bt_gl
        ld hl,29*256+0          ; (column 29, line 0)
        call bt_cellxy
q15_bf4:
        ld hl,(be_cur)          ; ($1E066) the letter at its cell: a space as $8B
        ld a,(hl)
        cp ' '
        jr nz,q15_bf5
        ld a,08Bh
q15_bf5:
        ld hl,be_shown
        cp (hl)
        jr z,q15_bf6
        ld (hl),a
        ld bc,BPD_GE
        call bt_gl
        call be_cell
q15_bf6:
        call be_blink
        ld a,(joy_new)          ; ($1E07A) attack or jump pressed
        and 030h
        ret z
        ld hl,(be_cur)
        ld a,(hl)
        cp 08Ch
        jr z,bb_rub
        cp 08Dh
        jr z,bb_end
        ld a,02Dh               ; a letter: sound $2D, the next cell, a copy of it there
        call sfx
        ld hl,(be_cur)
        inc hl
        ld (be_cur),hl
        ld hl,be_cx
        inc (hl)
        ld a,0FFh
        ld (be_shown),a
        ld hl,be_d3
        dec (hl)
        ret z
        ld hl,(be_cur)
        dec hl
        ld a,(hl)
        inc hl
        ld (hl),a
        ret
bb_rub:                         ; rub out: not at the first letter; the cell left blank, the one before
        ld a,(be_d3)
        cp 3
        ret z
        ld hl,(be_cur)
        ld (hl),0
        dec hl
        ld (be_cur),hl
        xor a
        call be_cell
        ld hl,be_cx
        dec (hl)
        ld a,0FFh
        ld (be_shown),a
        ld hl,be_d3
        inc (hl)
        ret
bb_end:                         ; end: the name as it is
        xor a
        ld (be_d3),a
        ld hl,(be_cur)
        ld (hl),a
        ret
be_setc:                        ; the letter = bt_chars[the index's high byte] ($1DFCC, $1DFFE)
        ld a,(be_idx+1)
        ld e,a
        ld d,0
        ld hl,bt_chars
        add hl,de
        ld a,(hl)
        ld hl,(be_cur)
        ld (hl),a
        ret
be_cell:                        ; A = a glyph at the cursor's cell
        ld hl,(be_cx)           ; (L = be_cx, H = be_y)
        ld b,l
        ld l,h
        ld h,b
        jp bt_cellxy
be_blink:                       ; ($1E0EE) the edited row's pens 6 and 7: green, blue, white, yellow, 4 frames each
        ld hl,be_cnt
        inc (hl)
        ld a,(hl)
        rrca
        rrca
        and 3
        ld hl,be_ph
        cp (hl)
        ret z
        ld (hl),a
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,BPD_ECYC
        add hl,de
        call bt_pqw             ; (F13c: pens 6 and 7 written at the next VBL by the front's routine, never mid-frame:
        ld de,FR_PQB            ; INT2's raster log had them on lines 5, 34 and 0 when a sound's start held up the
        ld bc,4                 ; main program; the edited row may lie on any line 48-199)
        ldir
        ld a,6
        ld b,4
bt_pqs:                         ; (F13c) FR_PQB's first B bytes into the palette from entry A, by msx/far3.asm fisr_rom
        ld (FR_PQI),a           ; at the next VBL: in the blank, never mid-frame (the count last: the routine reads it
        ld a,b                  ; first)
        ld (FR_PQN),a
        ret
bt_pqw:                         ; (F13c) till the palette write waiting is made (FR_PQB free); BC, DE, HL kept
        push de                 ; (FZ1) capped at 65,536 polls (over 0.2 s on the R800), then the write waiting dropped
        ld de,0
q15_fza1:
        ld a,(FR_PQN)
        or a
        jr z,q15_fza2
        ex (sp),hl
        ex (sp),hl
        dec de
        ld a,d
        or e
        jr nz,q15_fza1
        ld (FR_PQN),a
q15_fza2:
        pop de
        ret
be_due:                         ; the next arcade frame (57.44 Hz) from the VBLs: 245/256 a VBL at 60 Hz, 294/256 at
        ld hl,(be_acc)          ; 50 Hz (msx/far9.asm's rule)
        ld a,h
        or a
        jr nz,q15_bdu1
        call bt_vbl1
        jr be_due
q15_bdu1:
        dec h
        ld (be_acc),hl
        ret
bt_vbl1:                        ; the next VBL: its frames into be_acc
        push de                 ; (FZ1) capped at 65,536 polls (over 0.2 s on the R800), then the count moved on here
        ld de,0
        ld a,(be_vbl)
        ld hl,vbl_count
q15_bvw1:
        cp (hl)
        jr nz,q15_fzb1
        ex (sp),hl
        ex (sp),hl
        dec de
        ld b,a
        ld a,d
        or e
        ld a,b
        jr nz,q15_bvw1
        inc (hl)
q15_fzb1:
        pop de
        ld b,a
        ld a,(hl)
        ld (be_vbl),a
        sub b
        ld b,a                  ; (the VBLs since)
q15_bvw2:
        ld hl,(be_acc)
        ld de,245
        ld a,(RG9SAV)           ; (bit 1: a PAL VDP, 50 Hz)
        and 2
        jr z,q15_bvw3
        ld de,294
q15_bvw3:
        add hl,de
        ld (be_acc),hl
        djnz q15_bvw2
        ret

bt_pal:                         ; HL -> 32 palette bytes
        di
        xor a
        v_oc
        ld a,080h+16
        v_oc
        ld bc,02000h+VDP_PAL
        v_otp
        ei
        ret
bt_text:                        ; HL -> a text (FEh, its line, its column; glyphs; FFh) on page 1 at once
        ld a,(hl)
        inc hl
        cp 0FFh
        ret z
        cp 0FEh
        jr nz,q15_btx1
        ld a,(hl)
        ld (bt_y),a
        inc hl
        ld a,(hl)
        ld (bt_x),a
        inc hl
        jr bt_text
q15_btx1:
        push hl
        ld hl,(bt_x)            ; (L = bt_x, H = bt_y)
        ld b,l
        ld l,h
        ld h,b
        call bt_cellxy
        ld hl,bt_x
        inc (hl)
        pop hl
        jr bt_text
bt_cellxy:                      ; A = a glyph (0: the cell black), L = the line, H = the column: page 1's cell
        push af                 ; (VRAM 8000h + 128 line + 4 column; a row a port 99h pair, the interrupts off
        ld a,h                  ; for each)
        add a,a
        add a,a
        ld e,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld d,080h
        add hl,de               ; HL = the cell's first byte
        pop af
        push hl
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,BPD_GLYPH
        add hl,de
        ex de,hl                ; DE -> its 32 bytes
        pop hl
        ld b,8
q15_bcx1:
        push bc
        ld a,h
        rlca
        rlca
        and 3
        di
        v_oc
        ld a,08Eh
        v_oc
        ld a,l
        v_oc
        ld a,h
        and 03Fh
        or 040h
        v_oc
        ld b,4
        ld c,VDP_DATA
q15_bcx2:
        ld a,(de)
        v_ocd
        inc de
        djnz q15_bcx2
        ei
        ld bc,128
        add hl,bc
        pop bc
        djnz q15_bcx1
        ret

bt_chars:                       ; the entry's 39 characters ($1E010): A-Z, 0-9, a space, $8C rub out, $8D end
        db "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 ", 08Ch, 08Dh

; --- (R6, R6b) the pictures loaded once, packed (docs/ROM_ROOM_PLAN.md C1; tools/zxpics.py, tools/zx0.py): ZX0 (version
; 2, dzx0_standard's forward streams) with offsets of at most 256, unpacked to port 98h. robocop2's msx/photo.asm
; pho_unz, read at 8000h here (a far bank's code runs at A000h) and with its byte loops on DJNZ.
; (R6b) A job: a picture's streams in turn (zj_jobs), unpacked in slices, so that the unpacking runs in the time the
; plain build's OTIR took and in the screen's own black and waits after it, never in a black of its own:
;   zj_new   C = a job (0 the story, 1 BEST PLAYERS, 2 the ending, 3 the bonus round): queued, nothing unpacked yet;
;   zj_run   C = a VBL count: unpacked till vbl_count reaches it (checked between two runs and after each 256 bytes
;            of a run: at most about 16,000 T-states late, a quarter of a frame) or to the job's end;
;   zj_need  C = streams: unpacked, with no deadline, till no more than C streams are unfinished.
; Each returns A = the streams unfinished (Z: the job done). Through fx_far; AF', BC, DE, HL spent, IY kept.
; Between the slices the state lives in RAM under the ring; the VRAM's write address is made again at each slice
; from the stream's base and the bytes written (IY while it runs: no interrupt routine changes IY, and the
; caller's code between two slices may set the VRAM's address for its own writes).
; Its RAM: a 256-byte ring of the last bytes written (a copy reads its bytes there, never from VRAM) and the state,
; in the maps 2-7 code overlay's room (MAPRAM + 2ECh-3FFh): free on every screen that loads a packed picture (the
; front's story and BEST PLAYERS, the bonus round, the ending: each after restart's clear, which the next map's
; x_game_init follows with its overlay; the front's own RAM is MAPRAM + 0-167h, the name entry's, the bonus round's
; and the ending's from MAPRAM + 400h). The interrupt routines (msx/far3.asm fisr_rom, msx/far9.asm bisr_rom,
; msx/far13.asm nisr_rom, the music and the effects) keep AF' and IY and never touch the VRAM's address: the bit
; buffer lives in A'.
ZX_RING:   equ RAMX_AT         ; 256 bytes, page-aligned: the ring (E its next place)
ZX_OFF:    equ RAMX_AT-1       ; the last offset's low byte (256: 0)
ZJ_ST:     equ RAMX_AT-2       ; the state: 1 after literals, 2 after a copy, 3 in literals, 4 in a copy, 5 a stream's
                               ;   start, 6 in a zero-run stream (R6c); ZJ_N (msx/equ.inc): the streams unfinished (0: no job)
ZJ_BK:     equ RAMX_AT-4       ; the stream's bank at 8000h
ZJ_E:      equ RAMX_AT-5       ; the ring's next place
ZJ_BIT:    equ RAMX_AT-6       ; the bit buffer (A')
ZJ_DL:     equ RAMX_AT-7       ; the VBL count zj_run stops at
ZJ_STOP:   equ RAMX_AT-8       ; zj_need's: a stream's start waits once ZJ_N is this or less (zj_run: 0)
ZJ_HL:     equ RAMX_AT-10      ; word: the stream's next byte
ZJ_C:      equ RAMX_AT-11      ; in a run: its 256s left (B 0)
ZJ_IY:     equ RAMX_AT-13      ; word: the bytes written in the stream
ZJ_VA:     equ RAMX_AT-16      ; the stream's VRAM base: A15-A0 (word), then A16
ZJ_LST:    equ RAMX_AT-18      ; word: the next stream's entry (zj_jobs)
ZJ_K:      equ RAMX_AT-20      ; (R6c) the stream's kind: 0 ZX0; bit 7 zero runs (zr_tok), bit 6 their zeros skipped
        if ZX_RING & 0FFh
        error "msx/far15.asm: ZX_RING not on a page"
        endif

zj_jobs:                        ; each job: its stream count, then each stream's blob bank, offset, VRAM base (A15-A0,
        dw zjs_story            ; A16, R6c: bit 7 a zero-run stream, bit 6 its zeros skipped: ZJ_K)
        if V9K                  ; (ot0: BEST PLAYERS in more pieces than one, at this bank's end)
        dw zjs_bpk
        else
        dw zjs_bpp
        endif
        dw zjs_end
        dw zjs_bon
zjs_story:                      ; msx/far3.asm fr_spic: a stream a picture of 96 lines, pictures 0 and 1 in page 2 (lines
        db 4                    ; 512, 608), 2 and 3 in page 3 (768, 864)
        if V9K                  ; (ot0) the V9990 edition: each a piece of its own, whole in one bank (tools/v9k/ot0/mkplaces.py)
        db STZ0_BANK
        dw STZ0_AT-08000h, 0
        db 1
        db STZ1_BANK
        dw STZ1_AT-08000h, 03000h
        db 1
        db STZ2_BANK
        dw STZ2_AT-08000h, 08000h
        db 1
        db STZ3_BANK
        dw STZ3_AT-08000h, 0B000h
        db 1
        else
        db STORY_BANK
        dw STZ_0, 0
        db 1
        db STORY_BANK
        dw STZ_1, 03000h
        db 1
        db STORY_BANK
        dw STZ_2, 08000h
        db 1
        db STORY_BANK
        dw STZ_3, 0B000h
        db 1
        endif
zjs_bpp:                        ; msx/far3.asm bp_screen: page 1 from line BP_TOP (R6c: zero runs, skipped: page 1 is
        db 1                    ; black before it loads, fr_cycle's and bp_screen's HMMV done first)
        if V9K
        ds 6                    ; (ot0: zjs_bpk; the code behind it stays where it was)
        else
        db BPP_BANK
        dw BPZ_0, 08000h+128*BP_TOP
        db 0C0h
        endif
zjs_end:                        ; msx/far13.asm x_ending: VRAM 10000h-1CFFFh
        db 1
        db END_BANK
        dw ENZ_0, 0
        db 1
zjs_bon:                        ; msx/far9.asm x_bonus: page 2 the screen, page 3 the atlas
        db 2
        db BON_BANK
        dw BN_BG, 0
        db 1
        db BON_BANK
        dw BN_ATL, 08000h
        db 81h                  ; (R6c: zero runs, written: page 3 holds the map's leftovers)

x_zj_new:
        ld a,c
        add a,a
        ld e,a
        ld d,0
        ld hl,zj_jobs
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld a,c
        ld (zj_id),a
        ld a,(hl)
        ld (ZJ_N),a
        inc hl
        ld (ZJ_LST),hl
        ld a,5
        ld (ZJ_ST),a
        ret

x_zj_need:
        ld a,c
        ld (ZJ_STOP),a
zq1:
        ld a,(ZJ_STOP)
        ld c,a
        ld a,(ZJ_N)
        cp c
        jr z,zq2
        jr c,zq2
        ld a,(vbl_count)        ; (no deadline: 120 VBLs a slice)
        add a,120
        ld c,a
        call zr0
        jr zq1
zq2:
        xor a
        ld (ZJ_STOP),a
        ld a,(ZJ_N)
        or a
        ret

x_zj_run:
        xor a
        ld (ZJ_STOP),a
zr0:
        ld a,c
        ld (ZJ_DL),a
        ld a,(ZJ_N)
        or a
        ret z
        push iy
        ld a,(sh_8)
        push af
        call zj_body
        pop af
        call map8
        pop iy
        ld a,(ZJ_N)
        or a
        ret

zj_body:                        ; a slice: the state taken back, the stream unpacked on till the deadline or its end
        ld a,(ZJ_ST)
        cp 5
        jp z,zj_next
        ld a,(ZJ_BK)
        call map8
        call zj_vram
        ld iy,(ZJ_IY)
        ld hl,(ZJ_HL)
        ld a,(ZJ_ST)
        cp 6
        jp z,zr_tok             ; (R6c) 6: in a zero-run stream
        ld d,ZX_RING/256
        ld a,(ZJ_E)
        ld e,a
        ld a,(ZJ_BIT)
        ex af,af'
        ld a,(ZJ_ST)
        dec a
        jp z,zu_alit            ; 1: after literals
        dec a
        jp z,zu_acp             ; 2: after a copy
        ld a,(ZJ_C)             ; 3, 4: in a run, its 256s left (IY counts the whole run from its start)
        ld b,a
        ld c,0
        add iy,bc
        ld c,b
        ld b,0
        ld a,(ZJ_ST)
        cp 3
        jp z,zl1
        push hl                 ; (4: the copy's source in the ring again)
        jp zc0

zj_vram:                        ; the VRAM's write address: the stream's base + ZJ_IY (A, B, DE, HL spent)
        ld hl,(ZJ_VA)
        ld de,(ZJ_IY)
        add hl,de
        ld a,(ZJ_VA+2)
        adc a,0
        add a,a
        add a,a
        ld b,a
        ld a,h
        rlca
        rlca
        and 3
        or b                    ; A = A16-A14
        v_jvati

zj_eos:                         ; a stream's end
        ld hl,ZJ_N
        dec (hl)
zj_next:                        ; a stream's start (ZJ_LST's entry), unless zj_need's count is reached
        ld a,(ZJ_STOP)
        ld c,a
        ld a,(ZJ_N)
        cp c
        jp z,zj_wait
        jp c,zj_wait
        ld hl,(ZJ_LST)
        ld b,(hl)               ; the blob's first bank
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)               ; DE = the stream's offset in it
        inc hl
        push de
        push bc                 ; (LDI counts BC down)
        ld de,ZJ_VA
        ldi
        ldi
        ldi
        pop bc
        ld (ZJ_LST),hl
        ld a,(ZJ_VA+2)          ; (R6c) the stream's kind apart from A16
        and 0C0h
        ld (ZJ_K),a
        ld a,(ZJ_VA+2)
        and 1
        ld (ZJ_VA+2),a
        pop de
        ld a,d
        rlca
        rlca
        rlca
        and 7
        add a,b
        call map8               ; the stream's bank at 8000h
        ld a,d
        and 1Fh
        or 80h
        ld h,a
        ld l,e                  ; HL -> the stream
        ld iy,0
        ld (ZJ_IY),iy
        push hl
        call zj_vram
        pop hl
        ld a,(ZJ_K)
        or a
        jp nz,zr_new            ; (R6c) a zero-run stream
        ld de,ZX_RING
        ld a,080h
        ex af,af'               ; (the bit buffer: empty)
        ld a,1
        ld (ZX_OFF),a           ; (the last offset: 1)
zu_lit:
        call zx_elias           ; BC = the literals
        add iy,bc
        call zx_cnt
zl1:
        ld a,(hl)
        v_od
        ld (de),a
        inc e
        inc l
        jr z,zl3                ; (HL's next page)
zl2:
        djnz zl1
        dec c
        jr nz,zl4               ; (256 more: the deadline first)
zu_alit:                        ; after literals: the deadline, then 0 a copy from the last offset, 1 a new offset
        ld a,(ZJ_DL)
        ld b,a
        ld a,(vbl_count)
        sub b
        jp p,zs_lit
        ex af,af'
        add a,a
        call z,zx_rl
        jr c,zu_new             ; 1: a copy from a new offset
        ex af,af'
        call zx_elias           ; 0: a copy from the last offset, BC = its length
        jp zc_go
zl3:
        call zx_page
        jr zl2
zl4:
        ld a,(ZJ_DL)
        ld b,a
        ld a,(vbl_count)
        sub b
        ld b,0
        jp m,zl1
        ld a,3
        jr zs_run
zj_wait:                        ; (a stream's start kept for the next slice)
        ld a,5
        ld (ZJ_ST),a
        ret
zs_lit:
        ld a,1
        jr zs_tok
zs_cp:
        ld a,2
zs_tok:                         ; A = the state at a run's boundary
        ld (ZJ_ST),a
        ld (ZJ_HL),hl
        ld (ZJ_IY),iy
        jr zs_com
zs_run:                         ; A = the state in a run, C = its 256s left
        ld (ZJ_ST),a
        ld (ZJ_HL),hl
        ld a,c
        ld (ZJ_C),a
        ld b,c
        ld c,0
        push iy
        pop hl
        or a
        sbc hl,bc
        ld (ZJ_IY),hl           ; (the bytes written)
zs_com:
        ld a,e
        ld (ZJ_E),a
        ex af,af'
        ld (ZJ_BIT),a
        ld a,(sh_8)
        ld (ZJ_BK),a
        ret

zu_new:                         ; (AF' in use) the offset's high part + 1, its data bits inverted
        ld bc,1
zm1:
        add a,a
        call z,zx_rl
        jr c,zm2
        add a,a
        call z,zx_rl
        ccf
        rl c
        rl b
        jr zm1
zm2:
        ex af,af'
        dec b
        jp z,zj_eos             ; (256: the stream's end)
        ld a,c
        and 1
        rrca
        ld c,a                  ; C = (v x 128) & 255 (v 1 or 2: offsets up to 256)
        ld a,(hl)               ; the low byte: (127 - (offset - 1) % 128) x 2 + the length's first bit
        inc l
        call z,zx_page
        srl a
        push af
        ld b,a
        ld a,c
        sub b
        ld (ZX_OFF),a           ; the offset's low byte (256: 0)
        pop af
        ld bc,1
        jr c,zn2                ; (that bit 1: the length - 1 is 1)
        ex af,af'
        add a,a
        call z,zx_rl
        rl c
        rl b
        call ze1                ; (the rest of the Elias code)
zn2:
        inc bc                  ; BC = the length
zc_go:                          ; a copy of BC bytes (1 or more) from the last offset back (1-256): from the ring to
        add iy,bc               ; port 98h and the ring
        call zx_cnt
        push hl
zc0:
        ld a,(ZX_OFF)
        ld l,a
        ld a,e
        sub l
        ld l,a
        ld h,d
zc1:
        ld a,(hl)
        v_od
        ld (de),a
        inc l
        inc e
        djnz zc1
        dec c
        jr nz,zc4
        pop hl
zu_acp:                         ; after a copy: the deadline, then 0 literals, 1 a new offset
        ld a,(ZJ_DL)
        ld b,a
        ld a,(vbl_count)
        sub b
        jp p,zs_cp
        ex af,af'
        add a,a
        call z,zx_rl
        jr c,zu_new
        ex af,af'
        jp zu_lit
zc4:
        ld a,(ZJ_DL)
        ld b,a
        ld a,(vbl_count)
        sub b
        ld b,0
        jp m,zc1
        pop hl
        ld a,4
        jp zs_run

; --- (R6c) a zero-run stream (tools/zxpics.py zr_pack): a byte 1-127 that many literals, sent by OTIR (a run never
; crosses a bank's end); 80h-FFh 1-128 zeros, sent by OTIR from the ring (all zeros: the ZX0 streams before it are
; done) or skipped (ZJ_K bit 6: the page black already, the write address moved on); 0 the stream's end. OTIR's 23
; T-states a byte against ZX0's 55 or so: BEST PLAYERS and the bonus round's atlas in the plain build's time again.
; HL -> the next token at 8000h (its bank mapped), IY the bytes written, the VRAM's write address set; the deadline
; checked before each token (a token: at most 128 bytes, about 3,100 T-states).
zr_new:                         ; A = ZJ_K
        and 40h
        jr nz,zr_tok
        push hl
        ld hl,ZX_RING
        ld de,ZX_RING+1
        ld bc,255
        ld (hl),b
        ldir
        pop hl
zr_tok:
        ld a,(ZJ_DL)
        ld b,a
        ld a,(vbl_count)
        sub b
        jp p,zr_stop
        bit 5,h
        call nz,zr_bank
        ld a,(hl)
        inc hl
        or a
        jp z,zj_eos
        jp m,zr_zero
        ld b,a                  ; 1-127 literals
        ld e,a
        ld d,0
        add iy,de
        bit 5,h                 ; (the token the bank's last byte: its literals in the next bank)
        call nz,zr_bank
        ld c,VDP_DATA
        v_otd
        jp zr_tok
zr_zero:
        sub 07Fh                ; 1-128 zeros
        ld b,a
        ld e,a
        ld d,0
        add iy,de
        ld a,(ZJ_K)
        and 40h
        jr nz,zr_skip
        push hl
        ld hl,ZX_RING
        ld c,VDP_DATA
        v_otd
        pop hl
        jp zr_tok
zr_skip:
        ld (ZJ_IY),iy           ; (zj_vram reads the bytes written from RAM)
        push hl
        call zj_vram
        pop hl
        jp zr_tok
zr_bank:                        ; HL passed 9FFFh: the stream's next bank at 8000h
        ld a,h
        sub 020h
        ld h,a
        ld a,(sh_8)
        inc a
        jp map8
zr_stop:                        ; the deadline: the state kept for the next slice
        ld a,6
        ld (ZJ_ST),a
        ld (ZJ_HL),hl
        ld (ZJ_IY),iy
        ld a,(sh_8)
        ld (ZJ_BK),a
        ret

zx_elias:                       ; BC = an interlaced Elias gamma value (ze1: AF' in use, BC the value so far)
        ld bc,1
        ex af,af'
ze1:
        add a,a
        call z,zx_rl
        jr c,ze2
        add a,a
        call z,zx_rl
        rl c
        rl b
        jr ze1
ze2:
        ex af,af'
        ret

zx_rl:                          ; (AF' in use, the carry the marker that left A) A = the stream's next byte shifted
        ld a,(hl)               ; up, the marker in bit 0, the carry its top bit
        rla
        inc l
        ret nz
zx_page:                        ; L passed FFh: HL's next page, past 9FFFh the stream's next bank at 8000h (HL =
        inc h                   ; 8000h); keeps AF, BC, DE
        bit 5,h
        ret z
        push af
        ld a,(sh_8)
        inc a
        call map8
        ld h,080h
        pop af
        ret

zx_cnt:                         ; BC (1-65535) -> B its low byte (0: 256), C the 256s it begins plus 1: the bytes of
        ld a,c                  ; DJNZ over B, then dec C
        dec bc
        inc b
        ld c,b
        ld b,a
        ret

; --- (R7) the play-field objects' atlases (blobs FLD, FL27, FL28; docs/ROM_ROOM_PLAN.md C, step R7) loaded at a map's
; start (msx/gameinit_far.asm fo_atlas, from x_game_init's fo_init: the display off, the shutter not yet open): each blob
; is one zero-run stream (tools/zxpics.py field) from its bank's start and within that bank, read at 8000h: a byte
; 1-127 is that many literal bytes, 80h-FFh 1-128 zeros (zr_zb), 0 the end; every byte sent by OTIR (23 T-states
; against the plain loop's OUTI 18, a token about 60-110 T). IX = the blob's bank, C = the VRAM address's A16-A14,
; DE its A13-A0; AF, BC, DE, HL spent.
x_zr_vram:
        if V9K                  ; (K3g) the V9990 edition's V9958 keeps the boot's message: no VRAM cleared
        ret
        endif
        ex de,hl                ; (map8 keeps C and HL: fo_atlas's plain loop relied on it)
        push ix
        pop de
        ld a,e
        call map8
        di
        ld a,c
        call vram_at
        ei
        ld hl,08000h
        ld c,VDP_DATA
zrv1:
        ld a,(hl)
        inc hl
        or a
        ret z
        jp m,zrv2
        ld b,a                  ; literal bytes
        otir
        jr zrv1
zrv2:
        ex de,hl                ; zeros: A - 7Fh of them
        sub 7Fh
        ld b,a
        ld hl,zr_zb
        otir
        ex de,hl
        jr zrv1
        if V9K
; --- (TM3G, TM3H) msx/far3.asm bp_rows on the V9990 (BP_DIR set; through zj_far): no VRAM read. A read (BP_DIR 0) copies
; the cursor's two rows (8 pixels) by LMMM to layer A's lines 1552-1553, x 0-7 (the sprite cache's first slot: no front
; command writes it) and sets BP_VS (msx/far3.asm x_front clears it). A write is the B1 draft's: while BP_VS is 0 (no read
; since the front's start) BP_SAVE's RAM bytes, else that copy back by LMMM. The draft's first call on a line (bp_curon
; after FEh, BP_DIR = STY_X: a read address set, then 8 bytes sent) wrote BP_SAVE at its write pointer, the 8 bytes after
; bp_curoff's row 6 (BP_VP): so here as well. (TM3G copied line 1552's bytes back before any read: 34 bytes of noise.)
x_bk_rows:
        ld hl,fx_cmd            ; fx_cmd cleared; HL = the cursor's x, DE = its row 5's line (page 1)
        ld b,15
bkz1:   ld (hl),0
        inc hl
        djnz bkz1
        ld a,(STY_X)
        add a,a
        add a,a
        add a,a
        ld l,a
        ld h,b
        ld a,(STY_Y)
        add a,5
        ld e,a
        ld d,1
        ld a,(BP_DIR)
        or a
        jr nz,bkw
        inc a
        ld (BP_VS),a
        ld (fx_cmd),hl          ; SX, SY: the cursor's row 5
        ld (fx_cmd+2),de
        ld hl,1552
        ld (fx_cmd+6),hl        ; DY (DX 0)
        jr bk_2
bkw:    ld a,(BP_VS)
        or a
        jr z,bkr
        ld a,(BP_DIR)
        cp 040h
        jr nz,bkp
        ld (fx_cmd+4),hl        ; DX, DY: the cursor's row 5
        ld (fx_cmd+6),de
        ld a,e
        inc a
        ld (BP_VP),a            ; (the draft's write pointer after it: row 6, x + 8)
        ld a,l
        add a,8
        ld (BP_VP+1),a
        jr nc,bkw1
        ld hl,BP_VP             ; (x past the line's end: the next line's start, as the draft's linear pointer)
        inc (hl)
bkw1:   ld hl,1552
        ld (fx_cmd+2),hl        ; SY (SX 0)
bk_2:   ld a,2
bk_go:  ld (fx_cmd+10),a        ; NY
        ld a,8
        ld (fx_cmd+8),a         ; NX
        ld a,090h               ; LMMM
        ld (fx_cmd+14),a
        ld hl,fx_cmd
        call FV_CMD
        jp FV_WAIT
bkp:    ld a,(BP_VP)            ; (the first call on a line) the saved rows from the pointer: row 5's 4 bytes, then
        ld (fx_cmd+6),a         ; row 6's
        ld a,1
        ld (fx_cmd+7),a         ; DY (page 1)
        ld a,(BP_VP+1)
        ld (fx_cmd+4),a         ; DX
        ld hl,1552
        call bkp1
        ld hl,fx_cmd+4
        ld a,(hl)
        add a,8
        ld (hl),a
        jr nc,bkp0
        ld hl,fx_cmd+6          ; (past the line's end: the next line's start, as the draft's linear pointer)
        inc (hl)
bkp0:   ld hl,1553
bkp1:   ld (fx_cmd+2),hl        ; SY
        ld a,1
        jr bk_go
bkr:    ld a,l                  ; (BP_VS 0) BP_SAVE's RAM bytes as the draft's: 40h each row's 4 at its address (the
        srl a                   ; V9938 path), the first call on a line its 8 at the write pointer (no address set)
        ld c,a                  ; (C = x / 2)
        ld hl,BP_SAVE
        ld a,(BP_DIR)
        cp 040h
        ld b,8
        jr nz,bkr2
        call bkr1               ; row 5
        inc e                   ; row 6
bkr1:   push hl                 ; DE = a page line, C = x / 2: A = A16-A14, HL = A13-A0 (msx/far3.asm line_addr's)
        ld a,e
        and 07Fh
        srl a
        ld h,a
        ld a,0
        rra
        or c
        ld l,a
        ld a,e
        rlca
        ld a,d
        rla
        call FV_VRAMAT
        pop hl
        ld b,4
bkr2:   v_otd
        ret
        endif
zr_zb:
        ds 128,0

; --- (FZ1) the front's interrupt routine and its installer, from msx/far3.asm (its bank had no room for FZ1's
; fallback clock): x_fr_isr (msx/far3.asm x_front's far call), fisr_rom copied to ISR_RAM
x_fr_isr:                       ; (FZ1: from msx/far3.asm, its room; msx/far3.asm's call through zj_far) IM 2 with the front's routine at ISR_RAM (the table as isr_install's)
        di
        ld hl,IM2_TAB
        ld de,IM2_TAB+1
        ld bc,256
        ld (hl),IM2_VEC
        ldir
        ld hl,fisr_rom
        ld de,ISR_RAM
        ld bc,FISR_LEN
        ldir
        ld a,IM2_TAB/256
        ld i,a
        im 2
        ld a,1                  ; (ours: vdp_busy leaves R#15 at 2, fisr_rom sets it first)
        ld (isr_own),a
        xor a                   ; (F13c: no palette write queued; the map's RAM held a game's)
        ld (FR_PQN),a
        ld a,FR_R19S            ; R#19: the effects' last refill (msx/sound.asm pcm_schf)
        v_oc
        ld a,080h+19
        v_oc
        ld a,016h               ; R#0: G4, IE1 (the effects' line interrupts)
        v_oc
        ld a,080h+0
        v_oc
        if V9K                  ; (K10a) the V9990's frame interrupt: the front's clock (fisr_rom)
        call FV_VION
        endif
        ei
        ret
fisr_rom:                       ; (run at ISR_RAM) a line interrupt: the effects' refill; the VBL: its
        push af                 ; count, the effects' requests and refill, the music (msx/isr.asm)
        push bc
        push de
        push hl
        ld a,1
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a        ; R#15 = 1
        in a,(VDP_CTRL)         ; S#1 (the read acknowledges FH)
        ld c,a
        ld b,S1_GAP             ; (no VDP write closer than 21/29 us to the read that took FH: the
fisg:                           ; Hotbit's, robocop2's SP_GAP; it came 4.7 us after it till F4b-1)
        djnz fisg
        xor a
        out (VDP_CTRL),a
        ld a,08Fh
        out (VDP_CTRL),a        ; R#15 = 0
        rrc c
        jr nc,fis0
        call pcm_fline
        jr fis1
fis0:
        in a,(VDP_CTRL)         ; S#0: acknowledges VBLANK
        rlca
        jr nc,fis1
        if V9K == 0             ; (K10a: the V9990 edition does these at the V9990's frame, fv_vbl)
        ld a,(FR_R2)            ; R#2: the page to show (the story's slides)
        out (VDP_CTRL),a
        ld a,080h+2
        out (VDP_CTRL),a
        ld a,(FR_PQN)           ; (F13c) a palette write queued (fr_pq): made here, in the blank, never mid-frame
        or a
        jr z,fis2
        ld b,a
        ld a,(FR_PQI)
        out (VDP_CTRL),a
        ld a,080h+16
        out (VDP_CTRL),a
        ld hl,FR_PQB
        ld c,VDP_PAL
        otir
        xor a
        ld (FR_PQN),a
fis2:
        ld hl,vbl_count
        inc (hl)
        endif
        call pcm_vbl_go
        call snd_isr
        if V9K                  ; (FZ1) the V9958's frames since the V9990's last VI (fis_nv, in this routine's copy)
        ld hl,ISR_RAM+fis_nv-fisr_rom
        inc (hl)
        endif
fis1:
        if V9K                  ; (K10a) the V9990's frame (its VI): the front's clock, the page it shows, the palette
        in a,(066h)             ; queued (msx/v9k/v9front.asm fv_vbl); the V9958's frame keeps the sound and the effects'
        rrca                    ; lines
        jr c,fisi
        ld hl,ISR_RAM+fis_nv-fisr_rom   ; (FZ1) no VI: from the V9958's 3rd frame without one (never where the VI comes:
        ld a,(hl)               ; one or two of them between two VIs, at 50 or 60 Hz either way) the VI's work here, the
        cp 3                    ; palette written at once (no V9990 blank to wait for), at each V9958 frame till a VI
        jr c,fis9               ; comes: the front's clock goes on when a V9990's VI stops coming
        dec (hl)
        jr fisf
fisi:   xor a
        ld (ISR_RAM+fis_nv-fisr_rom),a
        ld a,1
        out (066h),a
        ld hl,FR_DQB+30         ; (TM2D) the front's palette writes (its direct ones in FR_DQB, fv_vbl's queue FR_PQ*) in
        ld b,16                 ; the true vertical blank, never in the bottom border (the VI comes at the display's
        xor a                   ; end): 16 lines (HR's rises) after it, the interrupts off meanwhile (~1 ms; the effects' line
fisq:   or (hl)                 ; interrupts); FR_DQB's entries first, then fv_vbl's (FR_PQ's after them, their order
        dec hl                  ; till TM2D: a direct write at once, the queue at the next VI). Each wait capped
        dec hl
        djnz fisq
        and 080h
        ld hl,FR_PQN
        or (hl)
        jr z,fisv
        ld b,16                 ; (the interrupts off: a nested one would make the count late, into the top border)
fisw0:  ld c,0
fisw1:  in a,(065h)             ; a line: HR 0, then HR 1
        and 20h
        jr z,fisw2
        dec c
        jr nz,fisw1
fisw2:  in a,(065h)
        and 20h
        jr nz,fisw3
        dec c
        jr nz,fisw2
fisw3:  djnz fisw0
fisf:   di
        ld hl,FR_DQB
        xor a
fisd:   bit 7,(hl)
        jr z,fisd1
        ld e,(hl)
        res 7,(hl)
        inc hl
        ld d,(hl)
        dec hl
        push af
        push hl
        call FV_ENT             ; entry A = E, D (E's bit 7 masked by fv_lut)
        pop hl
        pop af
fisd1:  inc hl
        inc hl
        inc a
        cp 16
        jr nz,fisd
fisv:   call FV_VBL
fis9:
        endif
        pop hl
        pop de
        pop bc
        pop af
        ei
        reti
        if V9K
fis_nv: db 0                    ; (FZ1) the V9958's frames since the V9990's last VI (a variable in ISR_RAM's copy)
        endif
FISR_LEN:  equ $-fisr_rom
        if ISR_RAM+FISR_LEN > SW_RAM
        error "msx/far15.asm: fisr_rom past SW_RAM"
        endif
        if V9K & (LAB != 55)
        include "v9k/v9zt.asm"  ; (om0) the title and the attract's film, packed
        include "bpp0_tab.inc"  ; (ot0) zjs_bpk: BEST PLAYERS' picture in zero-run streams, a piece each (tools/v9k/ot0/mkplaces.py)
        if $ > FV_ROM
        error "msx/far15.asm: the code reaches FV_ROM (msx/equ.inc)"
        endif
        ds FV_ROM-$,0
        include "v9k/v9front.asm"       ; (oc0) the front's VDP layer, assembled for RAM (FV_AT): msx/v9k/v9boot.asm v9b_fv copies it
        org FV_ROM+fv_end-FV_AT
        endif
