; msx/v9k/v9gate8.inc (oc4, 2026-12-23): the crowd's gate of round 8 (map 6, OMNI's own building), in the place of round 7's in
; msx/v9k/v9gate5.asm: g5_gate is asked for everybody who has come, in the arcade's order, in every tick (s5put).
G5_PX:     equ g_wt             ; word: where he comes in: FFFFh his record's place, else its x
G5_BS:     equ g_bot            ; 1: this tick's lines are counted
G5_HN:     equ g_n              ; the floors where somebody waits in this tick

g5_gate:                        ; HL -> an entry of W5_L: CY he comes now, at (G5_PX), NC he waits; C = his record (the rest spent)
        ld a,(hl)
        and 07Fh
        ld c,a
        ld hl,0FFFFh
        ld (G5_PX),hl
        scf
        ret
