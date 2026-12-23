; msx/v9k/v9gate7.asm (FAR47; om2's frame, 2026-12-22, om4's rules): round 7's (map 5, the OMNI headquarters) places in the code that runs
; from RAM, its spawner with the arcade's whole crowd, and the crowd's gate: msx/v9k/v9gate5.asm (FAR43, round 5's) assembled with J7B 1,
; which tools/mkrom.py writes into this bank's main_labels.inc and FAR48's. The jump table is the same (msx/equ.inc r5_offf-r5_rulf); the
; rules' page by msx/v9k/v9rul7.inc, its table at this bank's end. The bank lies among the free banks (Makefile, --fill FAR47=!...:
; tools/mkrom.py), so that no other bank moves.
;
; What is round 7's own there: its memory (msx/ram.inc XS7_A to J7_END), its types (s5_typ, g5_tab), the robots $1C in their two blocks
; (msx/far23.asm), three crates that come (s5_sdt), the ground past the map's ends (j5i_gp). What it has not: the slabs, the clamps and
; their push, the taker's pair.
        include "v9gate5.asm"
        if J7B-1
        error "msx/v9k/v9gate7.asm: J7B is not 1 (tools/mkrom.py)"
        endif
