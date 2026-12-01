# M2MFR: release 1.0.0 on the MegaFlashROM SCC+ SD (2026-12-01)

A player reported that 1.0.0 does not work on Manuel Pazos's MegaFlashROM SCC+ SD. Checked in openMSX 22.0
(extension MegaFlashROM_SCC+_SD, its firmware mfrsd.rom with OPFXSD 1.18 on the ROM disk) and with OPFXSD
1.30 from the maker's shop (www.msxcartridgeshop.com, FLASH section).

## How a player loads the ROM (the maker's manual 1.6 and quick start guide)
- The cartridge goes in a primary slot (it holds four subslots: flash ROM, RAM, SD interface; it does not
  work in a slot expander). It boots Nextor from its ROM disk; on an MSX2 MultiMente starts.
- In MultiMente: 2 selects the SD card's drive, RETURN on a .ROM runs the ROM disk's OPFXSD, which flashes
  it; then reset. At the DOS prompt (Q leaves MultiMente): `OPFXSD FILE.ROM` (the mapper is detected; /K5
  forces Konami SCC). ESC held at power-on skips the flashed game.

## Verified
- Both OPFXSD versions detect "Konami SCC" and write a 16 KiB boot block at flash 010000h (the
  MegaFlashROM area's start) and the ROM at 014000h; the boot block sets the offset, and banks 253 and 254
  read back right (no wrap at 8 bits).
- OPFXSD 1.18 loads 255 of the 256 banks (255 marks on its progress line); bank 255 stays erased (FFh).
  OPFXSD 1.30 loads 256: the flash holds the ROM byte for byte.
- rom_guard (msx/guard.asm) read its tag at bank 255's 1FF0h: after OPFXSD 1.18, 1.0.0 and 1.0.1-test1 show
  "ROBOCOP needs a 2 MB Konami SCC MegaROM device" on every machine. This is the report's likely cause.
- After OPFXSD 1.30, 1.0.0 runs on the Expert (cartridge in slot 1), the FS-A1GT and the FS-A1FX; with a
  DDX 3.0 in slot 1 and the cartridge in slot 2 it freezes (M1F500b's disk-first cause, fixed in test1).
  test1 runs on all four.
- On the Expert the BIOS takes the cartridge's 512 KiB RAM (subslot 2) for page 3 (A8h 54h at init); the
  game runs there.

## Fix (test2)
The tag moves to bank 254 (tools/mkrom.py GUARD_BANK; rom_guard maps bank 254). Bank 255 stays empty (its
low 6 bits are 3Fh: no far bank or strip uses it). A 1 MiB device still gets the message (it shows bank
126 there). Checked: test2 flashed with OPFXSD 1.18 runs on the four set-ups above, and as a plain
cartridge on set-up d and the gate's machines (build/archive/m2mfr/m2mfr.md).

## The older MegaFlashROM SCC+
Its manual (1.31): 1024 KB of flash, four 256 KB subslots. A 2 MiB ROM does not fit, so the game cannot
run from it.
