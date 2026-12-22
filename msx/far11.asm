; msx/far11.asm: the eleventh far bank (FAR11_BANK: tools/mkrom.py's eleventh --far; F7f), mapped at A000h while its
; code runs: map 4's boss bank (st_bbank: tools/mkrom.py's stages.inc), its boss set (msx/boss4.asm), reached from
; msx/ed209.asm through the fixed code's bb_call as map 2's van in FAR8 (RoboCop's state 3: msx/st3.asm, FAR10). Its
; jump table first, in msx/equ.inc's order (mkrom checks it); the boss bank's three entries at FAR8's places. The MSX
; Pico+ rule (B800h-BFFFh) holds: the bank's code ends below B800h.
        include "main_labels.inc"
        org FAR_AT
j_vb_tick:   jp x_b4_tick        ; (msx/ed209.asm through bb_call) the boss set's tick,
j_vb_feed:   jp x_b4_feed        ;   its picture's job step (A = ex_job)
j_van_wo:    ld a,FAR12_BANK     ; (map 2's van's VN_WO; here map 4's arrest sets it, F7h6) $29's own tick in FAR12,
             ld hl,ar_29         ;   FAR back after it (msx/isr.asm bb_call): msx/far12.asm x_ar_29
             jp kb_map
        include "gren_ram.inc"  ; (the grenades' slots, drawn over the boss's picture)
        include "bike_ram.inc"  ; (bk_res, the street actor's home held; the movers' types)
        include "boss4.asm"     ; (its pieces' table b4_tab: FAR10's, msx/equ.inc B4TAB_AT)
        if V9K
; (eq1s, 2026-12-21; msx/boss4.asm bt_set, from T, the boss point, on) The vehicles' wait in map 1's order (msx/ed209.asm et_wait): the
; round's tune plays on while a record still waits in one of the three queues or apart; when none does, its fade, the arcade's 63 ticks,
; the vehicles with their tune. (Test ROMs 56-59 faded at T, before the wait.) Nobody at T: the fade at T, the vehicles at T + 63, the
; arcade's ticks. CY: not yet (B4Q_T stands at T while somebody waits); Z: now; else the fight's ticks
b4_wait:
        ld a,(B4Q_R)            ; (FFh: the fade is asked)
        inc a
        jr z,b4wb
        call b4_who
        ld hl,0FFFFh
        jr nz,b4wa
        ld a,l
        ld (B4Q_R),a
        ld a,MQ_FADE
        ld (mus_q),a
        inc hl
b4wa:   ld (B4Q_T),hl
        scf
        ret
b4wb:   ld hl,(B4Q_T)
        ld de,63
        or a
        sbc hl,de
        ret c
        ret nz
        call b4_who             ; (nobody can queue up behind the fade, the camera locked and the records read: asked all the same,
        ret z                   ; the user's rule: no enemy comes at or after the boss's death)
        ld hl,62
        ld (B4Q_T),hl
        scf
        ret
b4_who: ld hl,sp_q              ; NZ while one of the three queues or a place apart (msx/v9k/v9gate.asm sp_ap) holds a record (the
        ld a,(hl)               ; arcade's 62 records are all in by T)
        ld de,SPQ_LEN
        add hl,de
        or (hl)
        add hl,de
        or (hl)
        ld hl,sp_ap
        ld b,SP_AP4
b4wc:   or (hl)
        inc hl
        djnz b4wc
        or a
        ret
        endif
        if $ > 0B800h
        error "msx/far11.asm: code at B800h on (the MSX Pico+ rule)"
        endif
