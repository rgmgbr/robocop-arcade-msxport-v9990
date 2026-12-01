; msx/guard.asm (included by msx/game.asm): the boot guard, robocop2's rom_guard. The image is 2 MiB;
; a device that holds less wraps, masks or ignores the higher bank numbers and shows another bank in
; the last one's place, without the tag tools/mkrom.py writes at bank 254's 1FF0h. Then a message,
; and the machine stays on it (the BIOS still serves page 0) instead of crashing in the attract's
; pictures (from bank 128 on). So does an SCC+ cartridge whose SCC+ mode an earlier program left on
; (its registers at B800h-BFFFh): a reset clears it, hence the message's last line.
; (M2MFR) The tag sits in bank 254, not in the last bank: the MegaFlashROM SCC+ SD's OPFXSD 1.18 (on its
; ROM disk, run by MultiMente) loads 255 banks of a 2 MiB image and leaves bank 255 erased (FFh). The game
; never maps bank 255; bank 254 still tells a 1 MiB device (it shows bank 126 there).
rom_guard:                      ; (init, right after page2_rom; the interrupts off)
        ld a,254                ; (M2MFR) mkrom.py GUARD_BANK
        ld (BANK_A000),a
        ld hl,0A000h+01FF0h
        ld de,rg_tag
        ld b,8
rg_lp:
        ld a,(de)
        cp (hl)
        jr nz,rg_bad
        inc de
        inc hl
        djnz rg_lp
        ret
rg_bad:
        ei
        call INITXT
        ld hl,rg_msg
rg_pr:
        ld a,(hl)
        or a
rg_stay:
        jr z,rg_stay
        call CHPUT
        inc hl
        jr rg_pr
rg_tag:
        db "RCABANK", 255       ; (tools/mkrom.py GUARD_TAG, at GUARD_BANK's GUARD_AT)
rg_msg:
        db "ROBOCOP needs a 2 MB Konami SCC", 13, 10
        db "MegaROM device (Konami5 mapper).", 13, 10
        db "If yours is one, reset the MSX.", 0
