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
