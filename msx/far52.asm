; msx/far52.asm (FAR52, oc2, 2026-12-23): round 8's type bank, msx/far6.asm once more (as FAR40, FAR44 and FAR48 are rounds 4's, 5's and 7's)
; built with J8B 1. Map 6's st_tab row names it (tools/mkrom.py: st_xbank), and msx/v9k/v9gate8.asm puts it at the operands in the RAM code.
; FAR6 itself stays byte for byte what rounds 1 and 2 run. Its rules are the MSX2 edition's (map 6 on map 2's rules, ty_new) until the round's
; own come (step oc4). tools/mkrom.py writes J8B into main_labels.inc.
        include "far6.asm"
        if J8B-1
        error "msx/far52.asm: J8B is not 1 (tools/mkrom.py)"
        endif
