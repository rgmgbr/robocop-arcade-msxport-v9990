; msx/v9k/v9gate4.asm (FAR36, jy5, 2026-12-18): round 4's (map 4, the junk yard) crowd gate: the user's rule (2026-12-02,
; option 1): when the crowd would pass 16 sprites on a line, the next enemy waits out of the window until there is room;
; every character is shown, in its own colours, without flicker. Map 1's and map 2's gates are FAR24's (msx/v9k/v9gate.asm,
; full); its g2_gate calls here for map 4 (fx_far). The bank lies among the high blobs (Makefile: --blobhi FAR36=!...), at
; ROOMB's end, so that no other bank moves; a later far bank must follow it in the command (tools/mkrom.py numbers them).

        include "main_labels.inc"
        include "v9k.inc"
        include "v9ram.inc"     ; the renderer's RAM (LINECNT, the gate's bytes)
        include "far24x.inc"    ; FAR24's own labels (X24_...)

        org FAR_AT
j_g4_gatef:   jp g4_gate
        if j_g4_gatef-g4_gatef
        error "msx/v9k/v9gate4.asm: j_g4_gatef is not msx/equ.inc's g4_gatef"
        endif

g4_gate:                        ; (g2_gate, st_map 4) C = a slot's queue, its head waiting for a free slot: CY it comes now,
        ld a,1                  ; NC it waits (BC spent; IX, IY, 8000h's bank kept)
        ld (g_on),a             ; (no record dropped: v9g_full, v9g_bike, msx/ram2.asm x_q_exp)
        ld a,(g_tick)           ; a new tick: the street's records apart join its queue as it has room
        ld hl,g_rtk
        cp (hl)
        jr z,g4g1
        ld (hl),a
        push bc
        ld a,FAR24_BANK
        ld hl,X24_g_join
        call fx_far
        pop bc
g4g1:
        scf
        ret
