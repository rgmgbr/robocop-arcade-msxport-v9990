; msx/v9k/v9gate8.asm (FAR51; oc2's frame, 2026-12-23, oc4's rules): round 8's (map 6, OMNI's own building) places in the code that runs from
; RAM, its spawner with the arcade's whole crowd, and the crowd's gate: msx/v9k/v9gate5.asm (FAR43, round 5's; FAR47, round 7's) assembled with
; J8B and J78 1, which tools/mkrom.py writes into this bank's main_labels.inc and FAR52's. The jump table is the same (msx/equ.inc
; r5_offf-r5_rulf); the rules' page by msx/v9k/v9rul8.inc, its table at this bank's end. The bank lies among the free ones (Makefile,
; --fill FAR51=!...: tools/mkrom.py), so that no other bank moves.
;
; What is round 8's own there: its types (s5_typ), its solids' list (s5_sdt), the ground's blocks (j5i_gp, j5p2), his ground on a lift (j8i_pg),
; and the gate (msx/v9k/v9gate8.inc). Its memory is round 7's (msx/ram.inc XS7_A to J7_END, J8_FM on).

        include "v9gate5.asm"
        if (J8B-1) | (J78-1) | J7B
        error "msx/v9k/v9gate8.asm: J8B or J78 is not 1, or J7B is not 0 (tools/mkrom.py)"
        endif
