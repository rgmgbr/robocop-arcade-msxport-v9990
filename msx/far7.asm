; msx/far7.asm: the seventh far bank (FAR7_BANK: tools/mkrom.py's seventh --far; F5's b5, FAR2 and FAR6 being
; full), mapped at A000h while its code runs: map 2's scenery pieces in front of the sprites (msx/pieces.asm).
; Its jump table first, in msx/equ.inc's order (mkrom checks it). Nothing here maps A000h: a row's pattern is
; read from its pool (mapped there) by the fixed code's pc_get, which maps this bank back. It maps 8000h (the
; pieces' blob) and leaves it so: its caller (msx/frame.asm picture) needs nothing there. The MSX Pico+ rule (B800h-BFFFh) holds: the bank's code ends far below B800h.
        include "main_labels.inc"
PC_1B:     equ 0               ; (TRX1) msx/pieces.asm as FAR7's: the pre-shifted strips, its keys at PCQ, the fixed
PCGETX:    equ pc_get          ;   code's pc_get and pc_fuse called straight (they map FAR7 back); FAR24's copy:
PCFUSEX:   equ pc_fuse         ;   msx/pieces_r8.asm
        org FAR_AT
        if MAGNETS
j_pc_mask:   jp x_pc_hold        ; (TM1: the R800's wait for the magnets, then x_pc_mask)
        else
j_pc_mask:   jp x_pc_mask        ; (main's picture) the set being written: its patterns masked by the pieces
        endif
j_pc_init:   jp x_pc_init        ; (x_game_init, maps 2-7, through far_go) no set holds masks
j_bk2_ai:    jp x_bk2            ; (b5b: msx/isr.asm bk_ai_x) the motorcycle's tick in maps 2-7
j_scr_init7: jp screen_init      ; (b6v: x_game_init, FAR2, through the fixed code's far_go) the screen's set-up,
j_spr_init7: jp sprites_init     ;   the sprite tables (FAR4's since room r1: its room went to item D)
j_rt_stage7: jp x_rt_stage       ; (b6g: msx/far2.asm x_flow_go, x_game_init, through far_go) the texts
j_rt_intro7: jp x_rt_intro       ;   between the rounds (msx/rtext.asm)
j_bk_land7:  jp x_bk_land        ; (K3o: msx/bike.asm bk_land through f7_call) map 1's motorcycle's landing tick
        if V9K
j_ex_ai7:    jp x_ex7           ; (K3o, msx/bike.asm x_ex_ai through f7_call) the explosions' tick on the V9990
        else
j_ex_ai7:    ret
        nop
        nop
        endif
        include "pieces.inc"    ; (pc_tab: tools/mkrom.py)
        include "pieces.asm"
        include "bike2.asm"
        include "scrinit_far.asm"   ; (b6v: start-up only)
        include "sprinit_far.asm"
RT_B9:     equ 0                ; (bn2) rt_vbl: msx/v9k/v9flow.asm's fl_step
        include "rtext.asm"
        if V9K
x_si_h2:                        ; (jy2; sprites_init on maps 3-7) h_rec2 to m3_pp empty: msx/ramx.asm x_h_step reads the
        ld hl,h_rec2            ; second pair's byte and tk_new on every map with a pair, the renderer m3_tkf, m3_fli and
        ld b,m3_pp+1-h_rec2     ; m3_flt where it draws solids; only map 2's set-up zeroed the first two, and every
        xor a                   ; restart leaves the front's layer there (msx/v9k/v9boot.asm v9b_fv, after the clear): on
sih1:   ld (hl),a               ; map 4 its CAh at h_rec2 became a second hostage at a taker's second turn, and her
        inc hl                  ; block's bytes hung the game
        djnz sih1
        jp sih4
        if m3_pp-h_rec2-6
        error "msx/far7.asm x_si_h2: h_rec2 to m3_pp not seven bytes in a row"
        endif
scr_on4:                        ; (msx/scrinit_far.asm screen_init)
        ld a,FAR36_BANK
        ld hl,r4_onf            ; (msx/v9k/v9gate4.asm r4_on)
        jp fx_far
sih4:   ld a,(st_map)           ; (jy5) map 4: its crowd slots, map 2's (msx/ram.inc XS_N2T: the first run and PS_X; the
        cp 4                    ; front's code lies there at a round's start), and its own bytes, EX4 to J4_END, zeroed;
        jp nz,sih5              ; then the second run (si_xs's xs_clrb)
        ld hl,EX4
        ld bc,J4_END-EX4
        call si_zero
        ld hl,r4_ramf           ; its places in the RAM code (RAM2, RAM3, the overlay: copied just before, at every round's
        ld a,FAR36_BANK         ; set-up): msx/v9k/v9gate4.asm
        call fx_far
sih6:   ld hl,XS_B2
        ld bc,XS_Z2
        jp si_xs
sih5:   cp 3                    ; (nf2) map 3: the same slots, its own bytes (EX5 to J5_END), its places in the RAM code (FAR43's)
        jp nz,sih7
        ld hl,EX5
        ld bc,J5_END-EX5
        call si_zero
        ld hl,r5_ramf
        ld a,FAR43_BANK
        call fx_far
        jr sih6
sih7:   ld hl,r5_ramf           ; (om2) map 5: its places in the RAM code (FAR47's); no first run of crowd slots (the fighters' bytes lie
        cp 5                    ; there: msx/ram.inc FF_ST), the second run (page 0's) empty; (oc2) map 6 the same (FAR51's)
        ld b,FAR47_BANK
        jr z,sih8
        cp 6                    ; (ot2) and map 7 (FAR51 serves both)
        ld b,FAR51_BANK
        jp c,si_xs9
sih8:   ld a,b
        call fx_far
        call xs_clrb
        jp si_xs9
        endif
        if $ > 0B800h
        error "msx/far7.asm: code at B800h on (the MSX Pico+ rule)"
        endif
