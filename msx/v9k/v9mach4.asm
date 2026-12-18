; msx/v9k/v9mach4.asm (FAR38, jy4, 2026-12-18): round 4's (map 4, the junk yard) its machines: the lift, the presses, the rollers, the magnets, the slabs, the sniper's and weapon 3's fire (step jy6).
; The bank lies among the high blobs (Makefile: --blobhi FAR38=!...), after FAR37; a later far bank must follow it in the command.

        include "main_labels.inc"
        include "v9k.inc"
        include "v9ram.inc"     ; the renderer's RAM and the V9990's ports
        include "v9rjt.inc"     ; page 0's jump table
        include "v9ovf.inc"
        include "v9ram4.inc"    ; map 4's memory: its page 0, the mapper's segments, the hooks
        include "v9p4.inc"      ; map 4's data in the ROM, its values
        include "v9k4e.inc"     ; its objects drawn by code

        org FAR_AT
        ret
