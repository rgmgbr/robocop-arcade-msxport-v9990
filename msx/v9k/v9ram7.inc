; msx/v9k/v9ram7.inc (om2, 2026-12-22): what map 5 (round 7, the OMNI headquarters) has of its own in the memory that
; msx/v9k/v9ram4.inc lays out for map 4. Equates only; after msx/v9k/v9ram4.inc. Round 7 runs in round 4's own segments and places
; (page 0 in R4_SEG, M4_JT, H4_TAB, M4_W1: the same addresses, so that FAR34 and FAR37 serve the three rounds), and the three are
; never in memory together. The "7" is the round's number: st_map is 5 (msx/v9k/v9map7.asm).
;
; The main RAM on this map (msx/ram.inc) is not maps 3's and 4's: the row table takes C000h-C01Fh, the fixed fighters $17 and $1F
; (msx/fighters.inc) C080h-C0EBh and C760h-C840h, where maps 2 to 4 have their first run of crowd slots (XS_B2): map 5 has none there.
;
; --- (om2b) the mapper's segments that hold other data than round 4's (msx/v9k/v9load4.asm unpacks round 7's streams into them): 7 layer A's
; patterns; 11 layer B's, the boss's place's behind them (V7_PLA_O) and the names of his pictures behind those (V7_BON_O); 12, 13, 14 his patterns.
; The whole round is in the V9990's memory from the set-up on: nothing is loaded in play
R7_CSEG7:  equ 6                ; the own cells' pages 7 and 8 (round 4's R4_CSEG4 and R4_FSEG1)
R7_CSEG8:  equ 10
;
; The V9990's memory (build/archive/om3/format.md 5), in rows of 16 lines: layer A's half 0-6 the front's patterns, 8-13 and 112-126 the boss's, 14-27
; the windows' D, 28-95 the store, 96-111 the slots, 127 the sprite table; layer B's half 0 the back's patterns, 2-3 the names that the windows
; keep, 4-17 the windows' C, 18-20 the boss's place's patterns, 26-119 the store, 120-127 the names: in both layers the walk's are rows 32-63 (the
; world's y 256-511), layer B's rows 0-26, columns 0-31, hold the boss's place, layer A's rows 0-31 nothing.
; M4_AR (msx/v9k/v9ram4.inc) is 1 in every picture at the boss's place (the camera at V7_XB), made anew by each picture's m4_cam
;
; --- map 5's rooms in page 0 for the code and the bytes of the steps that draw
M7_R1:     equ M4_R6            ; 192Ah-1AE6h (445 B): msx/v9k/v9mach7.asm's
M7_R1E:    equ M4_R6E
M7_R2:     equ M4_R6B           ; 12E0h-13FFh (288 B): the same
M7_R2E:    equ M4_R7
M7_R5:     equ M4_R7            ; 1400h-15AFh (432 B): the boss's (step om5)
M7_R5E:    equ M4_R7E
        if V9R8
M7_R3:     equ M4_HRE           ; (oc2b) 2122h-212Fh (14 B): behind the quick HUD's loops, the count over 16 alone
M7_R3E:    equ M7_R3+14
        else
M7_R3:     equ 2B41h            ; 2B41h-2B6Ch (44 B): past this map's last key (KEYMAP + P4_NKEY: msx/v9k/v9map7.asm asks)
M7_R3E:    equ M4_HR
        endif
                                ; 3000h-30FFh: the objects' marks of rounds 1 and 2, which page 0 does not make here: bytes that last from one
                                ;   picture to the next, 0 at a round's start (msx/v9k/v9map7.asm r4_rs); a new life keeps them from 3080h on (the
                                ;   lines' counts lie at 2F80h-307Fh while the windows move: msx/v9k/v9boot.asm LC_SAVE)
M7_Q:      equ 3000h            ; 3000h-307Fh: the copies' queue, 16 of 8 bytes, empty between two pictures
M7_W:      equ 3080h            ; 3080h-30BFh: msx/v9k/v9mach7.asm's bytes
M7_W5:     equ 30C0h            ; 30C0h-30FFh: the boss's (step om5)
m7_qn:     equ M7_W             ; the queue: 0 off (outside the picture's objects), else the copies that wait + 1,
m7_qh:     equ M7_W+1           ;   its first one's and
m7_qt:     equ M7_W+2           ;   its next free place, from M7_Q
m7_at:     equ M7_W+3           ; the picture's first entry behind the flights' covering cells
m7_n0:     equ M7_W+4           ; m7_cov's: the first covering cell at the table's end
m7_fb:     equ M7_W+5           ; m7_bal's: 2 x EB_N, a fireball's first tick and the picture that drew it last, by its place in eb_tab
m7_tu:     equ M7_W+45          ; m7_fx's: a turret's energy and its hit's two ticks, by its record (13)
m7_bx:     equ M7_W+58          ; m7_l3's: the bridge's three lights, each one's ticks from 1 on (0, a round's start: not yet there),
m7_tkl:    equ M7_W+61          ;   cr_tk at the last picture
m7_gs:     equ M7_W+62          ; (om4d) the grenades' entries, the first and the one behind the last (m7_end)
m7_ge:     equ M7_W+63
        if m7_ge+1 > M7_W5
        error "msx/v9k/v9ram7.inc: v9mach7.asm's bytes reach the boss's"
        endif
; --- routines of msx/v9k/v9mach7.asm in the first room (checked there), and m4_cut of msx/v9k/v9r4.asm (checked there)
M7_CQ:     equ M7_R1            ; a new cell's copy, in CMDB (m4_cu): to the V9990, or into the queue while it copies
M7_QW:     equ M7_R1+87         ;   all that wait copied, the V9990 idle (the picture's end)
M7_CV:     equ M7_R1+183        ; the flight's cells that the table's entries touch
M7_CVA:    equ M7_CV+18         ;   its operands: the low and the high byte of camxw - the flight's x + 16
M7_CVB:    equ M7_CV+21
M7_CVM:    equ M7_CV+93         ;   its marks: 8 bytes, a row above the grid first
M7_SO:     equ M7_R2            ; the walk over the solids near the window (A of them, HL = the routine for each)
        if V9R8
M7_OV:     equ M7_R3            ; (oc2b: no band on map 6)
        else
M7_VI:     equ M7_R3            ; (m4_vi, at the boss's place) his band's black pen by whether a window comes
M7_LTZ:    equ M7_R3+12         ;   black from here on: a window
M7_OV:     equ M7_R3+30         ; (om4d) CY: a line has more than 16 sprites,
        endif
M7_E0:     equ M7_OV+4          ;   the explosions' first entry,
M7_OVL:    equ M7_OV+8          ;   its loop: from the line at HL on, B lines, A 16
m7_b5:     equ M7_W5+4          ; (om5b) not 0: the boss stands in the picture being made (msx/v9k/v9boss7.asm). 1: on the window, nothing goes behind those behind him
        if V9R8                 ; (oc2) round 8: this file, msx/v9k/v9map7.asm and v9mach7.asm once more, in banks of its own: FAR50 for FAR45, FAR53 for FAR49,
M7_MAP:    equ 6+V9R9           ;   behind the entries of a map's boss bank there; (ot2) round 9: once more, in FAR54 and FAR55
        if V9R9
m9_ask:    equ vf_ux            ; the part of round 9's picture (0 to 3), asked for,
m9_shown:  equ vf_uw            ;   and shown (msx/v9k/v9part9.asm); bytes of map 2's van (msx/ram.inc), zeroed at every map's start
M7_FA:     equ FAR54_BANK
M7_FM:     equ FAR55_BANK
M9_FP:     equ FAR57_BANK       ; (ot2b) its own layers and the changes of its parts (msx/v9k/v9pic9.asm)
        else
M7_FA:     equ FAR50_BANK
M7_FM:     equ FAR53_BANK
        endif
M7_FG:     equ FAR51_BANK
m7_set49:  equ FAR_AT+9
        else
M7_MAP:    equ 5                ; the map (st_map),
M7_FA:     equ FAR45_BANK       ;   the bank of its page 0, its loader and its flow, the bank of msx/v9k/v9mach7.asm, its gate's
M7_FM:     equ FAR49_BANK
M7_FG:     equ FAR47_BANK
m7_set49:  equ FAR_AT           ; (M7_FM) its pieces laid,
        endif
r7_hudq49: equ m7_set49+3       ;   the HUD's quick way, round 7's (msx/v9k/v9hud4q.asm with V9R7 1)
r7_rob49:  equ m7_set49+6       ;   and a robot of msx/v9k/v9mach7.asm m7_bot's for the boss's drawing (msx/v9k/v9boss7.asm b7_rbt)
M7_SC0:    equ 4                ; X31_scn_cur's first scene (msx/v9k/v9r4.asm m4_scn: 4, 5, 6)
M7_CUT:    equ 11D0h            ; CMDB's command to the V9990
M7_ONE:    equ 10C5h            ; (om5b) m4_one's loop: B less 1 men of the list, HL -> before the first one's pointer
