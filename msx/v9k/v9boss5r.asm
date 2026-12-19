; msx/v9k/v9boss5r.asm (FAR42, nf2's frame, 2026-12-19; its code is step nf6's): the crane on map 3's roof (round 5, the narcotics
; factory) on the V9990: its cab in layer A (msx/v9k/v9r5.asm: M4_AR 1 stops the columns and shows the last scene), the ball, the
; chain and the operator as sprites. The rules are msx/crane.asm's (FAR25); msx/v9k/v9boss4.asm (FAR39) is the model: the code and the
; hooks go into map 3's page 0 when its set is loaded, into round 4's rooms M4_R6, M4_R6B and M4_R7 (msx/v9k/v9ram4.inc).
;
; The bank lies among the free banks (Makefile, --fill FAR42=!...: tools/mkrom.py). Its place in page 0 and its hooks:
; build/archive/nf2/iface.md.

        include "main_labels.inc"
        include "v9k.inc"
        include "v9ram.inc"     ; the renderer's RAM and the V9990's ports
        include "v9rjt.inc"     ; page 0's jump table
        include "v9ram4.inc"    ; maps 4's and 3's memory: page 0, the segments, the hooks
        include "v9ram5.inc"

        org FAR_AT
        jp c5_set               ; FAR_AT+0 (FAR41's r4_set, at the set's load: page 0 on V9_SEG, R4_SEG's copy just made through page
                                ;   1; every register free but IX, IY): its code and its hooks into map 3's page 0
c5_set: ret                     ; (none yet)
c5_x:                           ; FAR42's end
