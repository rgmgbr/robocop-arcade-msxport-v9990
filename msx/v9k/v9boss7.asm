; msx/v9k/v9boss7.asm (FAR46; om2's frame, 2026-12-22): the boss of map 5 (round 7, the OMNI headquarters), ED-209 with his gun built in,
; $2D, on the V9990. His rules are msx/boss5.asm's (FAR26); step om5 draws him here: his body is layer A alone, moved by its scroll, the
; scenery of his place composed into layer B (docs/V9990_ROUND7_PLAN.md 3.1). The bank lies among the free banks (Makefile,
; --fill FAR46=!...: tools/mkrom.py).

        include "main_labels.inc"
        include "v9k.inc"
        include "v9ram.inc"     ; the renderer's RAM and the V9990's ports
        include "v9rjt.inc"     ; page 0's jump table
        include "v9ram4.inc"    ; page 0, the segments, the hooks
        include "v9ram7.inc"

        org FAR_AT
        jp b7_set               ; FAR_AT+0 (FAR45's r4_set, at the set's load: page 0 on V9_SEG, R4_SEG's copy just made through page
                                ;   1; every register free but IX, IY): his code and his hooks into map 5's page 0
b7_set: ret                     ; (om5)
