; msx/v9k/v9boss9.asm (FAR55, in msx/v9k/v9mach9.asm; ot2, 2026-12-23): map 7's end on the V9990: the boss point, ED-209 with the missile pod ($25), the
; kidnapper $27 and the president $28. The rules are msx/ed25.asm's and msx/kid27.asm's, which both editions share (in this one without what they did
; for the V9938 and the V9958: V9K), the end's states msx/kid27e.asm's in FAR29.
;
; Nothing here waits for a picture. Nobody of the three is drawn yet (step ot2b).
        include "../ed25.asm"
; ED-209 gone (e5_on 3) and none of its missiles in the air: 4, its bytes free, the camera his again (msx/kid27.asm k7_lk). The MSX2 edition's waits
; there until its two pages are given back (msx/ed25pic.asm e7_free)
e7_tick:
        ld a,(e5_on)
        cp 3
        ret nz
        ld a,(m9_shown)         ; (the picture of the run is not there yet: the camera waits, msx/v9k/v9part9.asm)
        cp 3
        ret nz
        ld hl,M26
        ld de,M26_LEN
        ld b,M26_N
e7t1:   ld a,(hl)
        or a
        ret nz
        add hl,de
        djnz e7t1
        ld a,4
        ld (e5_on),a
        ret
x_e7_feed:                      ; (the V9938's job)
        ret
        include "../kid27.inc"
        include "../kid27.asm"

; --- what msx/v9k/v9mach7.asm, v9pic8.asm and v9hud8.asm ask of a boss's file: nothing yet (step ot2b)
b8_eb:                          ; an enemy's shot of another type than 3 and 5
b8_fl:                          ; the flash at a gun
        ret
m8_rob: ret                     ; (DE kept) the big robots' names in layer A
b9_l3:  ret                     ; the missiles, the president, the kidnapper, at H4_L3 (msx/v9k/v9mach7.asm m7_l3)
b8_ovl: dw 0                    ; pieces over page 0
