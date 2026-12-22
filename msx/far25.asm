; msx/far25.asm: the twenty-fifth far bank (FAR25_BANK: tools/mkrom.py's twenty-fifth --far; F8c, 2026-11-23), mapped
; at A000h while its code runs: map 3's boss bank (st_bbank: tools/mkrom.py's stages.inc), the crane (msx/crane.asm),
; reached from msx/ed209.asm through the fixed code's bb_call as map 2's van in FAR8. Its jump table first, in
; msx/equ.inc's order (the boss bank's three entries at FAR8's places). The MSX Pico+ rule (B800h-BFFFh) holds: the
; bank's code ends below B800h.
        include "main_labels.inc"
        org FAR_AT
j_vb_tick:   jp x_vb_tick        ; (msx/ed209.asm through bb_call) the crane's tick,
j_vb_feed:   jp x_vb_feed        ;   its picture's job step (A = ex_job)
j_van_wo:    jp x_ch             ; (msx/enemies.asm en_step's van_wo: VN_WO stays 0 on map 3 since GUN3; F8c5) the
                                 ;   chain's sprites: msx/m1far.asm mk_xy (A 0F0h) and mk_col (A 0F1h, E the set)
        include "gren_ram.inc"  ; (the grenades' slots, drawn over the crane's picture; gn_copy's state)
        include "bike_ram.inc"  ; (bk_res, the street actor's home held)
        include "crane.asm"
        include "crane_tab.inc" ; (tools/msxcrane.py, through tools/mkrom.py)
        if V9K
; (eq1s, 2026-12-21; msx/crane.asm vt_set, from T, the boss point, on) The crane's wait in map 1's order (msx/ed209.asm et_wait): the
; round's tune plays on while a record still waits (W5_N, msx/v9k/v9gate5.asm); when none does, its fade, the arcade's 63 ticks, the
; crane with its tune. (Test ROMs 57-59 faded at T, before the wait.) Nobody at T: the fade at T, the crane at T + 63, the arcade's
; ticks. CY: not yet (VQ_T stands at T while somebody waits); Z: now; else the fight's ticks
        if CR_R0 == 0
        error "msx/far25.asm: VQ_WF starts at 0 (msx/crane.asm)"
        endif
kr_wait:
        ld a,(VQ_WF)
        or a
        jr z,kw2
        ld a,(W5_N)
        or a
        ld hl,0FFFFh
        jr nz,kw1
        ld (VQ_WF),a
        ld a,MQ_FADE
        ld (mus_q),a
        inc hl
kw1:    ld (VQ_T),hl
        scf
        ret
kw2:    ld hl,(VQ_T)
        ld de,63
        or a
        sbc hl,de
        ret c
        ret nz
        ld a,(W5_N)             ; (nobody can queue up behind the fade, the camera at its end and the records read: asked all the same)
        or a
        ret z
        ld hl,62
        ld (VQ_T),hl
        scf
        ret
        endif
        if $ > 0B800h
        error "msx/far25.asm: code at B800h on (the MSX Pico+ rule)"
        endif
