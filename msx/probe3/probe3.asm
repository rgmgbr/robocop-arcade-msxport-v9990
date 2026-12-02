; msx/probe3/probe3.asm: ROBOCOP V9990 PROBE PR3 (2026-12-02): the 16 KiB plain ROM's header and loader (no mapper). It copies the
; code (msx/probe3/p3_ram.asm, assembled for C000h as probe_ram.bin) into RAM, keeps the probe's slot at E000h and jumps there.
; Built by `make probe3` into build/msx/ROBOCOP_V9990_PROBE3.ROM (PR2's loader, unchanged).
        org 4000h
        db "AB"
        dw ld_init
        dw 0,0,0
        db 0,0,0,0,0,0
ld_init:
        di
        ld hl,pl_bin
        ld de,0C000h
        ld bc,pl_end-pl_bin
        ldir
        in a,(0A8h)             ; the probe's slot (page 1), F000SSPP
        rrca
        rrca
        and 3
        ld e,a
        ld d,0
        ld hl,0FCC1h            ; EXPTBL
        add hl,de
        bit 7,(hl)
        ld a,e
        jr z,ld_1
        ld hl,0FCC5h            ; SLTTBL: the subslot register's value for this slot
        add hl,de
        ld a,(hl)
        and 0Ch
        or e
        or 80h
ld_1:   ld (0E000h),a
        jp 0C000h
pl_bin: incbin "probe_ram.bin"
pl_end:
