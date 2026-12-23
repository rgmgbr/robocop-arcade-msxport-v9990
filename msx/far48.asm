; msx/far48.asm: FAR48 (om2, 2026-12-22; om4's rules), the OMNI headquarters' type bank: msx/far6.asm (with msx/solids.asm and the rest of
; it) built with J5B and J7B 1: the arcade's rules as map 3 has them (msx/far44.asm), with map 5's own types and without the slabs and the
; clamps (J5S 0). Map 5's st_tab row names it (tools/mkrom.py: st_xbank), and msx/v9k/v9gate7.asm r5_on, r5_ram put it at the operands in
; the RAM code. FAR6 itself (J4B, J5B and J7B 0) stays byte for byte what rounds 1 and 2 run. tools/mkrom.py writes the three into
; main_labels.inc.
        include "far6.asm"
        if (J7B-1) | (J5B-1)
        error "msx/far48.asm: J7B or J5B is not 1 (tools/mkrom.py)"
        endif
j5_e44:                         ; its end (a copy of it into a rules' page, as msx/v9k/v9rul4.inc, may take up to here)
        ds FAR_AT+01FFDh-$, 0
j_w3_4:      jp w3_tick         ; (nf5; msx/v9k/v9gate5.asm j5i_pk) weapon 3's shot, before the objects' ticks: at FAR40's place
