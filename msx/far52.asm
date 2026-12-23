; msx/far52.asm: FAR52 (oc2, 2026-12-23; oc4's rules), round 8's type bank: msx/far6.asm (with msx/solids.asm and the rest of it) once more, as
; FAR40, FAR44 and FAR48 are rounds 4's, 5's and 7's, built with J5B, J78 and J8B 1: the arcade's rules as map 3 has them, what round 7 mended
; since, and map 6's own types; without the slabs and the clamps (J5S 0) and without what only the headquarters have (J7B 0). Map 6's st_tab row
; names it (tools/mkrom.py: st_xbank), and msx/v9k/v9gate8.asm puts it at the operands in the RAM code. FAR6 itself stays byte for byte what
; rounds 1 and 2 run. tools/mkrom.py writes the switches into main_labels.inc.
        include "far6.asm"
        if (J8B-1) | (J78-1) | (J5B-1) | J7B
        error "msx/far52.asm: J8B, J78 or J5B is not 1, or J7B is not 0 (tools/mkrom.py)"
        endif
j5_e44:                         ; its end (msx/far48.asm: the rules' page takes a copy up to here)
        ds FAR_AT+01FFDh-$, 0
j_w3_4:      jp x_w3b6-RS8_52   ; (msx/v9k/v9gate5.asm j5i_pk) weapon 3's shot and the bars, before the objects' ticks: at FAR40's place (oc8: in the rules' page)
