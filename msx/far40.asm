; msx/far40.asm: FAR40 (jy5, 2026-12-18), the junk yard's type bank: msx/far6.asm (with msx/solids.asm and the rest of it) built
; with J4B 1, map 4's rules. Map 4's st_tab row names it (tools/mkrom.py: st_xbank), and msx/v9k/v9gate4.asm r4_ram puts it at
; the overlay's operands. FAR6 itself (J4B 0) stays test ROM 54's byte for byte: round 2 runs as it did to the microsecond, and its
; crowd's gate decides by the picture that is up (tests/test_jy5.py compares the bank). tools/mkrom.py writes J4B into main_labels.inc:
; 1 for this bank, 0 for every other.
        include "far6.asm"
        if J4B-1
        error "msx/far40.asm: J4B is not 1 (tools/mkrom.py)"
        endif
j4_e40:                         ; (jy10) its copy's end (msx/v9k/v9rul4.inc)
        ds FAR_AT+01FFDh-$, 0
j_w3_4:      jp w3_tick-RS40    ; (msx/v9k/v9gate4.asm j4i_pk) weapon 3's shot, before the objects' ticks
