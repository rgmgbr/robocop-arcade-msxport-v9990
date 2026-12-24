; msx/v9k/v9boss9.asm (FAR55, in msx/v9k/v9mach9.asm; ot2, ot5, 2026-12-23): map 7's end on the V9990: the boss point, ED-209 with the missile pod ($25), its
; missiles, the kidnapper $27, the president $28 and the talk. THE RULES stand in a bank of their own, FAR58 (msx/v9k/v9ed9.asm), which is asked once a tick,
; behind the camera's step (msx/v9k/v9part9.asm); their state, which the drawing reads, is msx/e5_eq.inc's, msx/kid27.inc's and msx/v9k/v9ed9.inc's.
        include "../e5_eq.inc"
        include "../kid27.inc"
        include "v9ed9.inc"
x_e25_vt:                       ; the tick of the map's end (FAR58's first entry; fx_far maps this bank again, msx/isr.asm)
        ld hl,FAR_AT
        ld a,FAR58_BANK
        jp fx_far
x_e7_wo:                        ; (msx/v9k/v9mach7.asm's boss bank's third entry: map 2's van alone asks for it)
        ld hl,et0
        push hl
        ld a,FAR_BANK
        jp mapa
x_e7_feed:                      ; (the V9938's job)
        ret

; --- what msx/v9k/v9mach7.asm, v9pic8.asm and v9hud8.asm ask of a boss's file: nothing yet (the rules first)
b8_eb:                          ; an enemy's shot of another type than 3 and 5
b8_fl:                          ; the flash at a gun
        ret
m8_rob: ret                     ; (DE kept) the big robots' names in layer A
b9_l3:  ret                     ; the missiles, the president, the kidnapper, at H4_L3 (msx/v9k/v9mach7.asm m7_l3)
b8_ovl: dw 0                    ; pieces over page 0
