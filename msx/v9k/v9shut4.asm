; msx/v9k/v9shut4.asm (FAR37, jy4, 2026-12-18): round 4's (map 4, the junk yard) the screens' changes.
; The bank lies among the high blobs (Makefile: --blobhi FAR37=!...), after FAR36; a later far bank must follow it in the command.

        include "main_labels.inc"
        include "v9k.inc"
        include "v9ram.inc"     ; the renderer's RAM and the V9990's ports
        include "v9rjt.inc"     ; page 0's jump table
        include "v9ovf.inc"
        include "v9ram4.inc"    ; map 4's memory: its page 0, the mapper's segments, the hooks
        include "v9p4.inc"      ; map 4's data in the ROM, its values

        org FAR_AT
        jp sh_pic
sh_pic: ld hl,8                 ; the picture's caller in msx/game.asm: [SP+8]
        add hl,sp
        ld e,(hl)
        inc hl
        ld d,(hl)
        push hl
        ld hl,go_v9op
        or a
        sbc hl,de
        pop hl
        jr nz,shp1
        ld (hl),go_v9oq/256
        dec hl
        ld (hl),go_v9oq&255
        jr sh_open
shp1:   push hl
        ld hl,mn_pic+3
        or a
        sbc hl,de
        pop hl
        ret nz
        ld a,(V9_HOLD)
        or a
        ret z
        ld (hl),mn_lq/256
        dec hl
        ld (hl),mn_lq&255
sh_open:
        ld a,(v9_ready)
        or a
        jr nz,sh_open
        di
        ld a,8
        out (V9_SEL),a
        ld a,082h
        out (V9_REG),a
        ld (v9_r8),a
        ld a,7
        out (V9_INT),a
        ld a,9
        out (V9_SEL),a
        ld a,3
        out (V9_REG),a
        xor a
        ld (V9_HOLD),a
        ei
        ld a,(st_one)
        or a
        ret z
        ld a,(st_tune)
        ld (mus_q),a
        ret
