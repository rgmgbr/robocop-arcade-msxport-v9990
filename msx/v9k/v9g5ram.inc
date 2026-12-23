; msx/v9k/v9g5ram.inc (nf2, 2026-12-19; a file of its own since ot4, 2026-12-23): the crowd bank's r5_ram, at the round's set-up. msx/v9k/v9gate5.asm takes it
; in once: before the spawner, or (J8B: FAR51) behind the rules' page's piece.
r5_ram:                         ; map 3's places in RAM2, RAM3 and the overlay
        ld hl,r5_tab
        ld b,(r5_tabe-r5_tab)/5
r5rm1:  ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push bc
        ld bc,3
        ldir
        pop bc
        djnz r5rm1
        if J78
        ld hl,XS7_A             ; its first and third runs of crowd slots free, no explosion, no mark, its bytes 0 (the second run:
        ld bc,J7_END-XS7_A      ; msx/far7.asm sih7),
        else
        ld hl,XS_B5             ; its third run of crowd slots free,
        ld bc,XS_N5*SL_LEN
        endif
        call r5_z
        call s5_so0             ; no solid has come yet (msx/sdinit_far.asm has set them all: before this)
        if J8B
        call s8_rw
        endif
        xor a
        ld (XG_OFF),a
        ld hl,W5_L              ; nobody waits
        ld bc,2*W5_M
r5_z:   ld (hl),0
        inc hl
        dec bc
        ld a,b
        or c
        jr nz,r5_z
        ret
