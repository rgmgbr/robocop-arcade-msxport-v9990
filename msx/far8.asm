; msx/far8.asm: the eighth far bank (FAR8_BANK: tools/mkrom.py's eighth --far; F5's b6b, FAR7 being full),
; mapped at A000h while its code runs: map 2's boss bank (st_bbank), the van $0C with its crew (msx/van.asm),
; reached from msx/ed209.asm through the fixed code's bb_call. Its jump table first, in msx/equ.inc's order
; (mkrom checks it). The MSX Pico+ rule (B800h-BFFFh) holds: the bank's code ends below B800h.
        include "main_labels.inc"
        org FAR_AT
        if V9K
j_vb_tick:   jp vb_apt           ; (msx/ed209.asm through bb_call) the van's tick (m2apt: vb_apt first, at this bank's end),
        else
j_vb_tick:   jp x_vb_tick        ; (msx/ed209.asm through bb_call) the van's tick,
        endif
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
        if g_edin-sp_ap != 7
        error "msx/far8.asm: sp_ap's places are not 7 (msx/v9k/v9gate.asm SP_APN; m2apt's vb_apt)"
        endif
vb_apt:                         ; (m2apt; j_vb_tick, map 2's every tick after the spawner: msx/ed209.asm x_ed_tick's bb_call)
        ld a,(sp_q)             ; with the street's queue full, a street record apart since the last look: FAR24's g_apt
        cp SP_WAIT              ; (msx/v9k/v9gate.asm) keeps the camera of this tick, its read's, as its first stamp. A
        jp c,x_vb_tick          ; record goes apart only with the queue full, and the queue has room again only through a
        ld hl,sp_ap             ; head taken (g2_cy's look first) or g_bkf (its look first): with room, none is left to
        ld de,G_APK             ; see. Then the van's tick (A, F, BC, DE, HL as x_vb_tick takes them: none read). 7: SP_APN
        ld b,7                  ; (FAR24's)
vba1:   ld a,(de)
        cp (hl)
        jr nz,vba2
        inc hl
        inc de
        djnz vba1
        jp x_vb_tick
vba2:   ld a,FAR24_BANK
        ld hl,g_aptf
        call fx_far
        jp x_vb_tick
        endif
        if $ > 0B800h
        error "msx/far8.asm: code at B800h on (the MSX Pico+ rule)"
        endif
