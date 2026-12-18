; msx/v9k/v9lay4.inc (jy4, 2026-12-18): m4_lay, for the far banks that lay code over map 4's page 0 (segment R4_SEG: FAR35,
; FAR38, FAR39), at the set's load only: page 0 on the renderer's own segment, where M4W1 is the same. After msx/v9k/v9ram4.inc.
; A list: each piece "dw place, length", then its bytes; a 0 ends it. A piece's code is assembled for its place so:
;       dw PLACE, pc_e-pc_s
; pc_o: org PLACE
; pc_s: ...
; pc_e: org pc_o+(pc_e-pc_s)
m4_lay: ld e,(hl)               ; HL = a list
        inc hl
        ld d,(hl)
        inc hl
        ld a,d
        or e
        ret z
        set 6,d
        ld c,(hl)
        inc hl
        ld b,(hl)
        inc hl
        call m4_cp9
        jr m4_lay
m4_cp9: ld a,i                  ; BC bytes from HL to DE (4000h + the place) in segment R4_SEG, through page 1, the interrupts'
        push af                 ; state kept
        di
        ld a,R4_SEG
        call M4W1
        pop af
        ret po
        ei
        ret
