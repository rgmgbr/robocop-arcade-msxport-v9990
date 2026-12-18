; msx/v9k/v9flow.asm (FAR34, m2a, 2026-12-12): the V9990 edition's bank for map 2's flow and logic (steps m2r, m2h,
; m2j, m2t), in the V9K build only (the Makefile's V9K --far list).
; (m2r, 2026-12-13) FAR_AT+3: a round's end (msx/far2.asm x_flow_go's V9K block): map 1's clear into round 2 as the
; arcade (docs/ARCADE_ANALYSIS.md, MAME's frames 5439-5681), msx/v9k/v9text.asm; FAR_AT+6: a text's frame (msx/rtext.asm
; rt_vbl). (m2r2, 2026-12-13) FAR_AT+9-18: map 2's shutters (msx/v9k/v9text.asm's end). (m2r5, 2026-12-13) FAR_AT+24-27:
; STAGE CLEAR on maps 1 and 2 (msx/v9k/v9text.asm's end).

        include "main_labels.inc"
        include "v9k.inc"       ; (m2r) the renderer's equates (v9ram.inc's checks)
        include "v9ram.inc"     ; (m2r) the renderer's RAM (RTXRAM, MV, the store's end)
        include "v9rjt.inc"     ; (m2r) page 0's jump table (r0_stkey, r0_csend, r0_wadri)
        include "v9mt.inc"      ; (m2r) the map table's offsets (MV's R#13, scroll, palette, store layout)

        org FAR_AT
        jp fl_none              ; FAR_AT+0: the stub entry point
        jp fl_go                ; FAR_AT+3 (m2r: msx/far2.asm x_flow_go, a round's end; never back)
        jp fl_step              ; FAR_AT+6 (m2r: msx/rtext.asm rt_vbl, a text's frame)
        jp fl_pic               ; FAR_AT+9 (m2r2: RTXRAM's m2w, after each picture on map 2: msx/v9k/v9text.asm)
        jp m2_lcl               ; FAR_AT+12 (m2r2: a new life's closing on map 2; RTXRAM's m2m enters by fl_pic)
        jp fl_d4s               ; FAR_AT+15 (m2r2: msx/gameinit_far.asm, D4's start at round 2: map 2's shutters on)
        jp fl_d4i               ; FAR_AT+18 (m2r2: msx/rtext.asm x_rt_intro in D4 builds: round 2's intro as by play)
        jp m2_hud               ; FAR_AT+21 (m2r4: v9_pic's HUD call on map 2, fl_hook's patch: FAR30's v9h_hud, then
                                ; the score's and HI's digits past the head's blocks)
        jp sc_arm               ; FAR_AT+24 (m2r5: msx/far2.asm ecl_v9, x_ed_clr's jingle: v9_pic's HUD call to sc_hud)
        jp sc_hud               ; FAR_AT+27 (m2r5: v9_pic's HUD call from the clear on: the map's HUD, then STAGE CLEAR)
fl_none:
        ret

        include "v9text.asm"    ; (m2r) the round's change and its texts on the V9990
        include "v9bflow.asm"   ; (bn2) into the shooting bonus round (round 3) and out of it
