; msx/far29.asm: the twenty-ninth far bank (FAR29_BANK: tools/mkrom.py's twenty-ninth --far; M6c3c, 2026-11-26), mapped
; at A000h while its code runs: map 6's two robots' logic (msx/boss6l.asm), moved out of FAR20 so that map 6's boss bank
; has room for M6c4. M6_ON 1 builds only (the Makefile adds the bank then). Reached from FAR20 through msx/isr.asm fx_far
; (msx/boss6.asm x_b6_init, x_b6_tick, x_b6_bar). (TB134b) Also restart's clear (msx/rsclr_far.asm x_rs_clr), moved out
; of FAR2 for its room: msx/game.asm restart calls it with this bank at A000h (msx/equ.inc rs_clr, RS_BANK).
; Nothing here maps A000h nor reads B800h-BFFFh (the MSX Pico+ rule).
        include "main_labels.inc"
        org FAR_AT
j29_init:    jp x_b6_init        ; boss6_spawn: both robots
j29_tick:    jp x_b6_tick        ; their tick (A = those still there)
j29_bar:     jp x_b6_bar         ; boss_pair_bar: A = the energy the ENEMY bar shows
j29_rs:      jp x_rs_clr         ; (TB134b: msx/game.asm restart, msx/equ.inc rs_clr) restart's clear
        if M7_ON                ; (F12a) the lifts (msx/lift_far.asm, lifts.inc), out of FAR2 for its room: FAR2's
j29_lfi:     jp x_lift_init      ;   x_lift_init, x_lift_tick and x_lift_go are stubs to these (msx/far2.asm)
j29_lft:     jp x_lift_tick
j29_lfg:     jp x_lift_go
j29_cgm:     jp fcg_in           ; (F12a2) the cages' meeting with the fighters' cells (msx/cgmeet.inc), out of FAR28
j29_cgc:     jp fcg_cache        ;   for map 7's fighters' tables: msx/fighters.inc ff_cgm's stubs
j29_cgs:     jp fcg_side
        if V9K                  ; (ot5) the V9990 edition's end of map 7 stands in FAR58 (msx/v9k/v9ed9.asm)
j29_k7h:     db 0C9h, 0, 0
j29_k7d:     db 0C9h, 0, 0
j29_k7e:     db 0C9h, 0, 0
        else
j29_k7h:     jp x_k7h           ; (F12c15) map 7's $27 (msx/kid27e.asm, out of FAR22 for its room): his hit test,
j29_k7d:     jp x_k7d           ;   dying, then gone (t02_map7's sub-state 6), the end states: FAR_AT+30, +33, +36
j29_k7e:     jp x_k7e           ;   (msx/kid27.asm's stubs)
        endif
        endif
        if M7_ON
        if (j29_k7h-FAR_AT-30) | (j29_k7d-FAR_AT-33) | (j29_k7e-FAR_AT-36)
        error "msx/far29.asm: $27's entries are not FAR_AT+30-36 (msx/kid27.asm's stubs)"
        endif
        endif
        if M7_ON
        if (j29_lfi-FAR_AT-12) | (j29_lft-FAR_AT-15) | (j29_lfg-FAR_AT-18) | (j29_cgm-FAR_AT-21) | (j29_cgc-FAR_AT-24) | (j29_cgs-FAR_AT-27)
        error "msx/far29.asm: the lifts' and cages' entries are not FAR_AT+12-27 (msx/far2.asm's, msx/fighters.inc's stubs)"
        endif
        endif
        include "boss6_eq.inc"
        include "boss6l.asm"
        include "rsclr_far.asm" ; (TB134b) from FAR2
        if M7_ON
        include "lift_far.asm"  ; (F12a) from FAR2
        include "lifts.inc"
CGM_FAR:   equ 1
        include "cgmeet.inc"    ; (F12a2) from FAR28
mul_ac:                         ; HL = A x C (msx/vscroll_far.asm's, for lf_dx)
        ld hl,0
        ld b,8
        ld e,c
        ld d,0
mac1:
        add hl,hl
        rla
        jr nc,mac2
        add hl,de
mac2:
        djnz mac1
        ret
        endif
        if M7_ON
        if V9K = 0
        include "kid27.inc"     ; (F12c15)
        include "kid27e.asm"
        include "talk7.inc"     ; (F12c17) tools/msxtalk.py: talk7's glyphs and script
        endif
        endif
        if $ > 0B800h
        error "msx/far29.asm: code at B800h on (the MSX Pico+ rule)"
        endif
