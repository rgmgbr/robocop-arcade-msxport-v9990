; msx/v9k/v9ram4.inc (jy4, 2026-12-18): map 4's memory on the V9990's side, for msx/v9k/v9map4.asm (FAR35) and the banks
; that hang from it (FAR37-FAR39). Equates only; after msx/v9k/v9ram.inc.
;
; The turbo R's mapper in map 4's round (512 KB or 256 KB, the DRAM mode's: segments 0-15 at least; 0, 4 and 8 the
; game's): page 0 shows segment 9, map 4's own copy of the renderer (msx/v9k/v9r4.asm), from the round's set-up to
; its last picture; the sprites' own cells lie in 1, 2, 3, 5, 6 (127 a segment, from 0080h, 128 bytes each), the layers'
; patterns in 7, 10 (the front's) and 11 (the back's), from 0080h, the arena's in 12-14; 15 is page 0 while a tick runs, the rules'
; page (msx/v9k/v9rul4.inc). What a segment has past its data is free. Another segment is reached
; through page 1: interrupts off, OUT (0FDh), the segment, the copy, OUT (0FDh), 4 (R4_P1, the fixed code's RAM copy: its
; routines, map8 and fx_far among them, are away meanwhile). In play the interrupts stay off for at most 32 bytes' copy:
; the palette's bands need their line interrupts on time.
R4_SEG:    equ 9                ; map 4's page 0
R4_RSEG:   equ 8                ; the renderer's own (msx/v9k/v9boot.asm V9_SEG)
R4_P1:     equ 4                ; page 1's own segment
R4_CSEG0:  equ 1                ; the own cells' segments
R4_CSEG1:  equ 2
R4_CSEG2:  equ 3
R4_CSEG3:  equ 5
R4_CSEG4:  equ 6
R4_FSEG0:  equ 7                ; the front's patterns (V4_FRO0_N bytes, then V4_FRO1_N)
R4_FSEG1:  equ 10
R4_BSEG:   equ 11               ; the back's (V4_BAC0_N)
R4_ASEG0:  equ 12               ; the arena's, unpacked by the loader after the rest: layer A's patterns in two halves
R4_ASEG1:  equ 13               ;   (V4_ARA_N bytes each),
R4_ASEG2:  equ 14               ;   layer B's (V4_ARB_N)
                                ; (15: R4_RUL, msx/v9k/v9rul4.inc)
R4_WIN:    equ 4080h            ; a segment's 0080h through page 1
R4_WM:     equ 00FFh            ; the write mask of every copy whose destination is layer A's half of the V9990's memory
                                ; (the sprites' slots, 30000h: lines 1536 on, lie there), whatever half its source is in;
                                ; FF00h for layer B's half. openMSX does not model a wrong one (tests/test_jy4.py checks)

; --- page 0 in the renderer's own segment (V9_SEG), between two rounds: the loader (msx/v9k/v9load4.asm) in the keys' table's
; room (2000h-2BDFh: a round's start clears it)
R4_LDR:    equ 2000h            ; a row of the store: 16 lines of 128 bytes
R4_LD:     equ 2800h
R4_LDS:    equ 2BE0h            ; its stack's top

; --- page 0 in segment 9
M4_RS:     equ 1B68h            ; (in both copies, msx/v9k/v9ovf.asm) ovf_round's scene check on map 4: FAR35's r4_rs
M4W1:      equ 1B70h            ;   A = a segment: page 1 on it, LDIR, page 1 back (interrupts off)
M4O1:      equ 1B79h            ;   the same, OTIR and E - 1 times 256 bytes more (B, C, HL as OTIR's)
M4_VAR:    equ 1B85h            ; map 4's variables (43 bytes), 0 at a round's start
m4_p1:     equ M4_VAR           ;   word: m4_walk's next place in M4_L1
m4_p2:     equ M4_VAR+2         ;   word: in M4_L2
m4_cnx:    equ M4_VAR+4         ;   1: the picture being built shows the police car (car_on at its blank)
M4_AR:     equ M4_VAR+5         ;   the arena's switch (step jy7): 1 its layers: the last scene, the last HUD stretch
m4_tkt:    equ M4_VAR+6         ;   the taker's hit flash: the tick it ends at, 1 while it holds
m4_tkf:    equ M4_VAR+7
m4_kb:     equ M4_VAR+8         ;   m4_green's: the piece's bank code
M4_VAR_N:  equ 43
m4_sv:     equ M4_VAR+9         ;   the shutters': D's first name row
m4_wpo:    equ M4_VAR+10        ;   the HUD's: the weapon of the last picture's icon
m4_wpk:    equ M4_VAR+11        ;   the pair (+ 1) of block 0 that holds the left half of weapon 3's icon (0 none)
m4_wpc:    equ M4_VAR+12        ;   1: the top band's pen 8 is weapon 3's lilac
m4_wpn:    equ M4_VAR+13        ;   what changes with this picture, at its VI: 1 to the others' grey, 2 to the lilac, 4 STAGE
                                ;   CLEAR's entries back (the colours: m4_wpb)
m4_scr:    equ M4_VAR+14        ;   4: STAGE CLEAR has gone off (r4_scof): m4_wpn's 4 with the next picture
m4_gd:     equ M4_VAR+15        ;   the bank of r4_grn's copy
m4_gt0:    equ M4_VAR+17        ;   what GT0 holds: 3 bank 0's greens, 4 M4_TMAP's (FFh neither yet)
m4_hok:    equ M4_VAR+18        ;   the HUD's quick way (msx/v9k/v9hud4q.asm): 1 HSAT, HLINE and hud_n hold the two digit blocks too
h4q_t:     equ M4_VAR+19        ;   its temporaries: the table to build again, a block's mask before, its slot, its mask, its
h4q_m:     equ M4_VAR+20        ;   characters ORed
h4q_s:     equ M4_VAR+21
h4q_k:     equ M4_VAR+22
h4q_z:     equ M4_VAR+23
m4_nb:     equ M4_VAR+24        ;   the quick HUD's tables by the map (msx/v9k/v9hud4q.asm): 0, on map 3 the stretches before its own,
m4_np2:    equ M4_VAR+25        ;   and what makes its stretches have no part 1 (0 on map 4)
m4_wc:     equ M4_VAR+27        ;   the windows' by the map (msx/v9k/v9shut4.asm), word: how far down C lies from S4_C (0 on map 4),
m4_ws:     equ M4_VAR+29        ;   word: the kept names from S4_SV
M4_R13:    equ M4_VAR+31        ;   (EQ1; round 4's) R#13 for the picture being made, bits 0-3; bit 6: the talk's row of text goes out with it;
                                ;   the byte after it: what R#13 holds (msx/v9k/v9r4.asm m4_r13, at the VI that shows the picture)
m8_pen:    equ M4_R13           ;   (oc7; map 6's, which has no use for the two bytes) the black pen, twice, of a window that moves now, by the bank
                                ;   that layer A shows (msx/v9k/v9hud8.asm m8_pwc; msx/v9k/v9shut4.asm s8_pen)
m4_wpb:    equ M4_VAR+33        ;   (EQ1; round 4's: round 5's is M5_WPB) what m4_wpn's picture puts into the blank's runs, ready in RAM: pen
                                ;   8's 3 bytes, STAGE CLEAR's two entries' (msx/v9k/v9hud4.asm r4_wpv)
        if M4_VAR_N < 42
        error "msx/v9k/v9ram4.inc: m4_wpb past map 4's variables"
        endif
M4_L1:     equ 1BB0h            ; m4_walk's lists (the set-up's routines' room): a count, then the slots' blocks: list 1's (24
M4_L2:     equ 1BE4h            ;   at most), list 2's (8)
M4_LE:     equ 1C00h            ;   1C00h-1C5Fh free after the set-up
M4_SW:     equ M4_LE+20h        ;   in a window, behind the walk's loop (msx/v9k/v9shut4.asm S4_W1): layer A's next view and what the frame routine does with it
                                ;   (msx/v9k/v9winv.asm)
X58_ARM:   equ FAR_AT+3         ; FAR58's entries for the windows: av_arm,
X58_OLD:   equ FAR_AT+6         ;   av_old
GT0:       equ 1E00h            ; the hit flash's pens by the piece's bank: a byte's two pens at once (REMAP2's, REMAP3's
                                ;   rooms; GT0 shared with RoboCop's head in the top HUD band, by r4_grn alone: m4_gt0)
GT2:       equ 1F00h            ; (GT1 2D00h, GT3 2E00h: msx/v9k/v9ovf.inc)
        if V9R8                 ; (oc2b) map 6's keys reach 2B90h: in the empty places of their map (msx/v9k/v9ram8.inc)
M4_HR:     equ 20B0h
        else
M4_HR:     equ 2B6Dh            ; 2B6Dh-2BDEh: the quick HUD's loops, past the last key (KEYMAP + P4_NKEY), laid with the set:
        endif
M4_HCM:    equ M4_HR            ;   the next block of 20 whose characters have changed
M4_HQI:    equ M4_HR+51         ;   a character's 32 bytes into a quarter of CELLBUF
M4_HUP:    equ M4_HR+65         ;   CELLBUF into the V9990's memory at 3:DE
M4_HPT:    equ M4_HR+92         ;   HSAT's entries of a block to its shown pair's slots
M4_HRE:    equ M4_HR+114        ; (2BE0h-2BFFh G_RAM, 2C00h-2CFFh GDIR: the hit flash's, msx/v9k/v9ovf.inc)
M4_R7:     equ 1400h            ; 1400h-15AFh (432 B): page 0 room for step jy7
M4_R7E:    equ 15B0h

; --- page 0's routines for the hooks: a jump table at a fixed place (piece 10 of msx/v9k/v9r4.asm)
M4_JT:     equ 0FD7h
M4_OBJ:    equ M4_JT+0          ; BC = an object's number (v9k4e.inc M4_...), HL, DE = its place in the world (x, y): its
                                ;   record's pieces into the table's next entries (behind all that was drawn before); AF, BC,
                                ;   DE, HL spent, IX, IY kept, the bank at 8000h changed
M4_OBJG:   equ M4_JT+3          ; the same in the hit flash's green
M4_SCSW7:  equ 61               ; (EQ1) where the blank's runs hold bank 2's entries 7 and 12 (from V9_SW_BLANK, as M4_WPSWP;
M4_SCSW12: equ 76               ;   tests/test_eq1m.py asks the ROM's table)
M4_ROW:    equ 0F81h            ; (EQ1; round 4's) in the blank: M4_TXR's row of 28 names to the V9990 (msx/v9k/v9r4.asm m4_row, checked there)
M4_TXR:    equ 0CB44h           ;   the row, made by msx/v9k/v9boss4.asm m7_txt5 (the box's commands' room, M7_Q: none while they talk): its
                                ;   write address in 7xxxxh (word), then the names' low bytes; M4_TXH: their high byte
M4_TXH:    equ 01Ch
M4_F35:    equ 05BCh            ; HL = an entry of the round's own bank (FAR35; FAR41 on map 3): m4_f35, checked in both sources

; --- the hooks' table: a RET each (and two free bytes) until their owner's set-up writes a JP over it. Called from m4_pic
; (msx/v9k/v9r4.asm) at their depth, front to back, with the interrupts on, page 0 on segment 9, IX and IY free, any bank
; at 8000h; what they draw goes through page 0's anchor and ent_rec (msx/v9k/v9rjt.inc r0_anchor, r0_entrec)
H4_TAB:    equ 1900h
H4_CAM:    equ H4_TAB+0         ; after the camera and the scene, before the columns: nxreg, nyreg, tmpw may be changed
H4_TXT:    equ H4_TAB+3         ; in front of everything but the HUD
H4_L4:     equ H4_TAB+6         ; list 4: the presses, the slabs (in front of the explosions and HELP)
H4_SH:     equ H4_TAB+9         ; his shots of weapon 3 (after his other shots)
H4_EB:     equ H4_TAB+12        ; IX = a bullet of type 3 or more than 6 (eb_tab's entry): the sniper's fireball; IX kept
H4_ROB:    equ H4_TAB+15        ; RoboCop: CY when the hook has drawn him (held by a claw)
H4_LIFT:   equ H4_TAB+18        ; the lift's platform
H4_L3:     equ H4_TAB+21        ; list 3 past the grenades: the rollers, the vehicles and their riders
H4_L2:     equ H4_TAB+24        ; list 2 past the motorcycles: the arms
H4_L1:     equ H4_TAB+27        ; list 1 past the enemies: the magnets, the claws
H4_END:    equ H4_TAB+30        ; past the solids: the list is whole (nsat its entries, LINECNT its lines' counts)
H4_VBL:    equ H4_TAB+33        ; in the blank that shows the picture, after the scroll, the sprite table and the columns;
                                ;   the interrupts on, V9_BUSY 1
H4_COL:    equ H4_TAB+36        ; C = a column of the front (from its first), CELLBUF its 32 tiles (words; the world's rows
                                ;   16-31, then 0-15), before its names are made: the presses destroyed
H4_RND:    equ H4_TAB+39        ; the round's or a new life's set-up, the interrupts off
H4_N:      equ 14
M4_R6:     equ H4_TAB+3*H4_N    ; 192Ah-1AE6h (445 B): page 0 room for step jy6
M4_R6E:    equ v9_mreq
M4_R6B:    equ 12E0h            ; 12E0h-13FFh (288 B): jy6's too, the records' loop (the end of msx/v9k/v9r4.asm's piece 10's room)

; --- FAR35's entries past msx/equ.inc's
r4_rs35:   equ FAR_AT+24        ; M4_RS's
r4_sol35:  equ FAR_AT+27        ; the solids
r4_hud35:  equ FAR_AT+30        ; C = the HUD's stretch, DE = camxw: a new one, or the next one near
r4_cell35: equ FAR_AT+33        ; a HUD cell's bank and pens
r4_grn35:  equ FAR_AT+36        ; a piece's green copy
r4_pat35:  equ FAR_AT+39        ; the layers' patterns from their segments (after a text in layer A)
r4_wpx35:  equ FAR_AT+42        ; weapon 3's icon's left half
r4_wpv35:  equ FAR_AT+45        ; C = m4_wpn's bits: their colours ready in RAM for the picture's VI
r4_tab35:  equ FAR_AT+48        ; the HUD's part of the sprite table from HUDM and HUDP
r4_hudq37: equ FAR_AT+6         ; (FAR37) a changed HUD, the quick way
m8_win53:  equ FAR_AT+24        ; (oc2b) FAR53's (msx/v9k/v9mach7.asm's jump table, msx/v9k/v9pic8.asm m8_win): what map 6's windows change of the colours, C = what
