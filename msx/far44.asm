; msx/far44.asm: FAR44 (nf2, 2026-12-19), the narcotics factory's type bank: msx/far6.asm (with msx/solids.asm and the rest of it)
; built with J5B 1, map 3's rules, as msx/far40.asm is map 4's. Map 3's st_tab row names it (tools/mkrom.py: st_xbank), and
; msx/v9k/v9gate5.asm r5_on, r5_ram put it at the operands in the RAM code. FAR6 itself (J4B and J5B 0) stays byte for byte what
; rounds 1 and 2 run. tools/mkrom.py writes J4B and J5B into main_labels.inc.
        include "far6.asm"
        if J5B-1
        error "msx/far44.asm: J5B is not 1 (tools/mkrom.py)"
        endif
j5_e44:                         ; its end (a copy of it into a rules' page, as msx/v9k/v9rul4.inc, may take up to here)
        ds FAR_AT+01FFDh-$, 0
j_w3_4:      jp w3_tick         ; (nf5; msx/v9k/v9gate5.asm j5i_pk) weapon 3's shot, before the objects' ticks: at FAR40's place
