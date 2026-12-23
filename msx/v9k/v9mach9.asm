; msx/v9k/v9mach9.asm (FAR55, ot2, 2026-12-23): what round 9 (the OMNI tower, the code's map 7) draws beside the crowd, with the pieces of page 0 that
; draw it: round 8's (msx/v9k/v9mach8.asm: msx/v9k/v9mach7.asm with V9R8 1, v9pic8.asm; not v9hud8.asm: POWER stays sprites on this round) once more with V9R9 1 (tools/mkrom.py writes it);
; the picture's part and the camera's stop, msx/v9k/v9part9.asm; and the rules of its end, msx/v9k/v9boss9.asm: this bank is the map's boss bank (tools/mkrom.py boss_bank; the MSX2 edition's is msx/far22.asm,
; which this edition leaves out: half of it is the V9938's work). So the three entries of a boss bank stand before round 7's own (m7_set49).
        include "v9mach7.asm"
        if (V9R8-1) | (V9R9-1)
        error "msx/v9k/v9mach9.asm: V9R8 and V9R9 are not 1 (tools/mkrom.py)"
        endif
        include "v9pic8.asm"
        include "v9part9.asm"
        include "v9boss9.asm"
m9_x:                           ; FAR55's end
        if m9_x > 0C000h
        error "msx/v9k/v9mach9.asm: past the bank's end"
        endif
