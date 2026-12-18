; msx/v9k/v9boss4.asm (FAR39, jy4, 2026-12-18): round 4's (map 4, the junk yard) its boss's arena and the arrest's talk (step jy7).
; The bank lies among the high blobs (Makefile: --blobhi FAR39=!...), after FAR38; a later far bank must follow it in the command.

        include "main_labels.inc"
        include "v9k.inc"
        include "v9ram.inc"     ; the renderer's RAM and the V9990's ports
        include "v9rjt.inc"     ; page 0's jump table
        include "v9ovf.inc"
        include "v9ram4.inc"    ; map 4's memory: its page 0, the mapper's segments, the hooks
        include "v9p4.inc"      ; map 4's data in the ROM, its values
        include "v9k4e.inc"     ; its objects drawn by code

        org FAR_AT
        jp m7_set              ; FAR_AT+0 (FAR35's r4_set, at the set's load): its code and its hooks into map 4's page 0
        jp m7_rows
m7_set: ld hl,m7_ovl
        jp m4_lay
        include "v9lay4.inc"
m7_rows:                        ; (msx/v9k/v9shut4.asm, after a new life's opening in the arena, M4_AR 1) layer A's name rows
        ret                     ; (m4_sv) to (m4_sv) + 26, mod 64, held the shutters' picture: the arena's names again
m7_ovl: dw 0                    ; the pieces: msx/v9k/v9lay4.inc
