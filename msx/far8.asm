; msx/far8.asm: the eighth far bank (FAR8_BANK: tools/mkrom.py's eighth --far; F5's b6b, FAR7 being full),
; mapped at A000h while its code runs: map 2's boss bank (st_bbank), the van $0C with its crew (msx/van.asm),
; reached from msx/ed209.asm through the fixed code's bb_call. Its jump table first, in msx/equ.inc's order
; (mkrom checks it). The MSX Pico+ rule (B800h-BFFFh) holds: the bank's code ends below B800h.
        include "main_labels.inc"
        org FAR_AT
j_vb_tick:   jp x_vb_tick        ; (msx/ed209.asm through bb_call) the van's tick,
j_vb_feed:   jp x_vb_feed        ;   its picture's job step (A = ex_job)
j_van_wo:    jp x_vb_run         ; (msx/enemies.asm en_step) a passenger's way out of the van (b6b)
        include "gren_ram.inc"  ; (b6v: the grenades' slots, drawn over the van's picture; gn_copy's state)
        include "bike_ram.inc"  ; (b6v: bk_res, the street actor's home held)
        include "van.asm"
        include "van_tab.inc"   ; (tools/msxvan.py, through tools/mkrom.py)
        if V9K
vue_x:                          ; (m2h, msx/van.asm vu_end; after van_tab.inc: the van's code and data stay where they were) NZ when the queue up high holds a passenger or one of map 2's crowd slots
        ld c,1                  ; does (msx/ram.inc PS_X, msx/ramx.asm x_xs_turn2 marks it)
        call vue_q
        ret nz
        ld hl,PS_X
        ld b,XS_N2T
        xor a
vux1:
        or (hl)
        inc hl
        djnz vux1
        or a
        ret
        endif
        if V9K & VAN_D1
vt_xs2c:                        ; (m2tg2, D1: msx/van.asm vt_set) CY while map 2's street walkers keep the van waiting
        ld hl,(VQ_T)            ; (vt_xs2), VAN_BLW ticks at most from T + 63 (the deadlock guard; the backlog before it
        ld de,63+VAN_BLW        ; has no cap, as map 1's et_wait). Here, past van_tab.inc, so that FAR8's code and tables
        or a                    ; stay at their places
        sbc hl,de
        jp c,vt_xs2
        or a
        ret
        endif
        if V9K
vd_row:                         ; (HV1, 2026-12-20, msx/van.asm vds_c, a step of the van's door) A:DE = a row of layer B's names:
        call vd_radr            ; to the row 32 rows from it, read whole into RAM (VD_BUF's room, SATBUF's second half: free
        push de                 ; while v9_ready is 0), then written, never both in turn on P#0 (docs/HW_V9990.md rule 10).
        ld hl,VD_BUF            ; Here, past the bank's tables, so that its code and tables stay at their places
        ld bc,128*256+V9_VRAM
        inir
        pop de
        ld a,d
        xor 10h                 ; - 32 rows
        ld d,a
        ld a,7
        call r0_wadr
        ld hl,VD_BUF
        ld bc,128*256+V9_VRAM
        otir
        ret
        endif
        if $ > 0B800h
        error "msx/far8.asm: code at B800h on (the MSX Pico+ rule)"
        endif
