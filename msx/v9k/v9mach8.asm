; msx/v9k/v9mach8.asm (FAR53, oc2, 2026-12-23): what round 8 (OMNI's own building, the code's map 6) draws beside the crowd, with the pieces of page
; 0 that draw it: msx/v9k/v9mach7.asm (FAR49, round 7's) once more with V9R8 1 (tools/mkrom.py writes it); and the two robots of its end,
; msx/v9k/v9boss8.asm: this bank is the map's boss bank (tools/mkrom.py boss_bank; the MSX2 edition's is msx/far20.asm, which this edition leaves
; out: what it holds is the V9938's and V9958's work). So the three entries of a boss bank stand before round 7's own (m7_set49).
        include "v9mach7.asm"
        if V9R8-1
        error "msx/v9k/v9mach8.asm: V9R8 is not 1 (tools/mkrom.py)"
        endif
        include "v9pic8.asm"    ; (oc2b) the round's layers and what else it draws
        include "v9hud8.asm"    ; (oc7) POWER in layer A on the upper floors
        include "../boss6_eq.inc" ; the robots' records and the fight's bytes (msx/boss6l.asm, FAR29, shares them)
        include "v9boss8.asm"
m8_x:                           ; FAR53's end
        if m8_x > 0C000h
        error "msx/v9k/v9mach8.asm: past the bank's end"
        endif
