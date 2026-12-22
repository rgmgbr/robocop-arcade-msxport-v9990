; msx/v9k/v9ram5.inc (nf2, 2026-12-19): what map 3 (round 5, the narcotics factory) has of its own in the memory that
; msx/v9k/v9ram4.inc lays out for map 4. Equates only; after msx/v9k/v9ram4.inc. Round 5 runs in round 4's own segments and
; places (page 0 in R4_SEG, M4_JT, H4_TAB, M4_W1: the same addresses, so that FAR34 and FAR37 serve both), and the two rounds
; are never in memory together.
;
; The turbo R's mapper: the arena's three segments are round 5's: layer B's second half, two more pages of own cells.
R5_BSEG1:  equ 12               ; layer B's patterns past R4_BSEG's (V4_BAC1_N bytes; round 4's R4_ASEG0)
R5_CSEG5:  equ 13               ; the own cells' sixth and seventh page (round 4's R4_ASEG1, R4_ASEG2)
R5_CSEG6:  equ 14
                                ; (15: R4_RUL, the rules' page, when msx/v9k/v9gate5.asm makes one)
                                ; Free whole today: 6 (round 4's fifth page of cells: none of it is asked for here), 10 (layer A's
                                ;   patterns end in 7), 14 (the own cells end in 13)
;
; The V9990's memory (docs/V9990_ROUND5_PLAN.md 3.4), in rows of 16 lines: layer A's half 0-13 the flights' patterns and the cab's,
; 14-27 the windows' D, 28-95 and 112-126 the store, 96-111 the slots, 127 the sprite table; layer B's half 0-9 the walls' patterns,
; 10-11 the names that the windows keep, 12-25 the windows' C, 26-119 the store, 120-127 the names. Round 4's engine has the same
; borders but for layer B's three: round 4 keeps the names at row 2 and C at rows 4-17 (msx/v9k/v9shut4.asm S4_SV, S4_C), round 5
S5_SV:     equ 160              ; here: layer B's half, lines 160-191
S5_C:      equ 192              ; lines 192-415
S5_BPAT:   equ 640              ; the most patterns of layer B (its half's first 160 lines)
S5_APAT:   equ 896              ; of layer A
; --- map 3's own variables in page 0 (msx/v9k/v9ram4.inc M4_VAR: 0 at a round's start, kept at a new life)
m5_late:   equ M4_VAR+26        ; 0 until the flight that the arcade makes two floors up is there, then what m4_col adds to its columns
m5_bh:     equ M4_VAR+31        ; the picture's first entry behind layer A (msx/v9k/v9r5.asm m4_endh)
m5_v4:     equ M4_VAR+32        ; 6 bytes for the drawing of the floors (step nf4):
m5_qn:     equ m5_v4            ;   the copies' queue (msx/v9k/v9mach5.asm h5_cq): 0 off (outside the picture's objects), else the copies that wait + 1,
m5_qh:     equ m5_v4+1          ;   its first one's and
m5_qt:     equ m5_v4+2          ;   its next free place, from M5_T4
M5_WPB:    equ m5_v4+3          ; (EQ1) 3 bytes: the top band's pen 8 for the blank's runs, ready in RAM (msx/v9k/v9hud4.asm r4_wpv)
m5_ec:     equ M4_VAR+38        ; (hw63) which edge of layer A's flights is not there yet: 0 flight 3's (flight 5's comes after it),
                                ;   M5_EC5-M5_EC3 flight 5's, M5_ECX none (msx/v9k/v9r5.asm m5_edg)
m5_v6:     equ M4_VAR+39        ; 4 of the crane's (step nf6), which took none
; --- map 3's rooms in page 0 for the code and the bytes of the steps that draw (build/archive/nf2/iface.md 3)
M5_R4:     equ M4_R6            ; 192Ah-1AE6h (445 B): the floors' objects (nf4; a list laid by msx/v9k/v9mach5.asm m5_set),
M5_R4E:    equ M4_R6E
M5_R4B:    equ M4_R6B           ; 12E0h-13FFh (288 B): nf4's too
M5_R4BE:   equ M4_R7
M5_XB:     equ M5_R4            ; (nf4; both are msx/v9k/v9mach5.asm's) an explosion's entries from A on, IX its place in EX5: their depth
M5_BHD:    equ M5_R4+19         ; A = an entry: it and all after it stand behind layer A
M5_MID:    equ M5_R4+44         ; (nf4) HL = a scene's record: its own entries 14 and 15 under the HUD's top group into MID's run
M5_CQ:     equ M5_R4+57         ; (nf4) a new cell's copy, in CMDB (msx/v9k/v9r5.asm m4_cu): to the V9990, or into the queue while it copies
M5_QW:     equ M5_R4+144        ;   all that wait copied, the V9990 idle (the picture's end)
M5_CUT:    equ 1219h            ; m4_cut, msx/v9k/v9r5.asm's own (checked there): CMDB's command to the V9990
M5_SO:     equ M5_R4B           ; the walk over the solids near the window (A of them, HL = the routine for each)
M5_R6:     equ M4_R7            ; 1400h-153Fh (320 B): the crane's (nf6; msx/v9k/v9boss5r.asm c5_set)
M5_R6E:    equ 1540h
M5_ED:     equ M5_R6E           ; (hw63) 1540h-15AFh (112 B): the edges of flights 3 and 5 (msx/v9k/v9r5.asm's piece 14)
M5_EDE:    equ M4_R7E
M5_R6B:    equ 2AC0h            ; 2AC0h-2B6Ch (173 B): nf6's too, past this map's last key (round 4 has 256 keys more)
M5_R6BE:   equ M4_HR
M5_RK:     equ M5_R6B           ; (nf9 took it) the roof's crate in layer A (msx/v9k/v9crate5.asm rk_cam): a picture's start, then H4_CAM
M5_RKE:    equ M5_R6BE
                                ; 3000h-30FFh: the objects' marks of rounds 1 and 2, which page 0 does not make here: bytes that last
                                ;   from one picture to the next, 0 at a round's start:
M5_T4:     equ 3000h            ; 3000h-307Fh: nf4's, but lost at each new life (msx/v9k/v9boot.asm LC_SAVE: the lines' counts while
                                ;   the windows move): the copies' queue, 16 of 8 bytes, empty between two pictures
M5_W4:     equ 3080h            ; 3080h-30BFh: nf4's, kept at a new life
M5_W6:     equ 30C0h            ; 30C0h-30FFh: nf6's, the same (both 0 at a new life too: msx/v9k/v9map5.asm r4_rs)
M5_R13:    equ M5_W6+1          ;   R#13 for the picture being made (msx/v9k/v9boss5r.asm c5_r13), what it holds behind it: msx/v9k/v9r5.asm m4_r13
rk_in:     equ M5_W6+3          ;   (nf9) the roof's crate: its number + 1 (msx/v9k/v9pic4.asm q4_one) while the picture has it in layer A, else 0
rk_nm:     equ M5_W6+4          ;   1: its names stand in the ring
