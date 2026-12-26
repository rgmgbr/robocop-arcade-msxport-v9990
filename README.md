# ROBOCOP (Data East, 1988 arcade) — MSX turbo R + V9990 edition

An unofficial, non-commercial fan port of Data East's 1988 arcade game ROBOCOP to the MSX turbo R with a
V9990 video board, by Rodrigo G. M. Garcia.

**Release candidate 1 of 1.0.0 is out** ([v1.0.0-rc1][rc1], 2026-12-26): the whole game, tested in
emulation only so far. This edition starts from the MSX2/MSX2+/turbo R port's release
1.0.0 ([robocop-arcade-msxport](https://github.com/rgmgbr/robocop-arcade-msxport)). It keeps that port's
game logic, ported from the arcade's own program, and replaces its V9938/V9958 drawing with the V9990's
P1 mode, for what the MSX2 could not show:
- the arcade's two scrolling tile layers, with their parallax;
- the arcade's sprites at their full size, from the arcade's own graphics, and every enemy the arcade
  shows at once;
- 15-bit colour;
- the HUD at the arcade's places.

The MSX2 edition (release 1.0.0) remains the one for every MSX2, MSX2+ and turbo R without a V9990.

- The plan: [docs/V9990_PLAN.md](docs/V9990_PLAN.md). The feasibility study:
  [docs/V9990_FEASIBILITY.md](docs/V9990_FEASIBILITY.md).
- Arcade reverse engineering: REA (Ghidra) for the code, MAME for the original's picture, sound and run
  time.
- MSX development and testing: headless openMSX through the MSX-AI MCP.

The arcade ROM set lives in `arcade/` and **must not be committed or distributed**, and neither must
anything generated in `build/`.

## Requirements

- An **MSX turbo R** (Panasonic FS-A1ST or FS-A1GT). The game runs on its R800 only.
- A **V9990 video board** at I/O ports 60h-6Fh, such as Sunrise's GFX9000, in one cartridge slot, with a
  monitor on the board's own video output. The turbo R's own output shows only a message.
- A device that runs a **Konami SCC MegaROM** (the Konami5 mapper) of **2 MiB**, in the other cartridge
  slot, as for the MSX2 edition.

- Optional: an **OPL4 sound cartridge** (MoonSound or compatible) or an **OPL3 cartridge** (at the MoonSound's
  FM ports C4h-C7h or at C0h-C3h). With one, all the music plays on its FM, as the arcade's YM3812 and the
  YM2203's FM voices of its tunes do (the stage clear's jingle too), and on an OPL4 with wave RAM the arcade's
  samples on its wavetable; the sound effects stay on the SCC and the PSG. It is found by its I/O ports, in any
  slot or subslot: on a turbo R both cartridge slots are already taken (the V9990 board and the game), so it
  goes in a slot expander.

## Tested

- **In emulation only:** openMSX 22.0 (the Panasonic FS-A1GT and FS-A1ST with the gfx9000 extension).
- **Not on real hardware yet:** the author owns no turbo R with a V9990. openMSX does not model all of the
  V9990's timing, so the code follows the V9990's and the OPL4's datasheets even where openMSX would not need it.
  From test ROM 18 on, players who own the hardware test it; their reports will be noted here.

## Status

Release candidate 1 of 1.0.0, which is test ROM 70, holds the whole game, the arcade's nine rounds and its ending:
- round 1, the street; round 2, old town; round 3, the shooting bonus round; round 4, the junk yard; round 5, the
  narcotics factory; round 6, the second shooting range; round 7, the OMNI headquarters; round 8, the inside of OMNI's
  building; round 9, OMNI's tower. Every enemy that the arcade shows is in them, and their pictures and their timing are
  checked against the arcade's (MAME);
- the arcade's ending, with its credits whole and this port's own lines after them;
- the front (the title, the attract, START, GAME OVER and BEST PLAYERS' name entry), the story, the texts between the
  rounds and the rounds' openings;
- the arcade's music and voices on an OPL4 when one is found.

No real machine has run it yet, nor rounds 5 to 9 and the ending in any version. The candidate and older test ROMs are
in this repository's [pre-releases][rel], each with its notes. 1.0.0 follows when players with the hardware have tried
the candidate.

## Building from your own arcade set

Nothing of the original is in this repository: the tools read the arcade's data from your own copy of
its ROM set when you build. They need Python 3; numpy and Pillow in the shared venv
`~/.venvs/msxports` (or `VPYTHON=<a python that has them>`); MAME 0.289, which the build runs headless
to capture the arcade's palettes, some of its screens, its sound and its ending; and z80asm 1.8.

```sh
make set SRC=<your robocop.zip>   # your set in MAME 0.289's layout, as arcade/robocop.zip
make verify                       # every ROM checked against MAME's database
make rom                          # today: build/rom/game.rom, the MSX2 edition's release 1.0.0
make test                         # the tools' unit tests
```

From a fresh clone, `make rom` makes everything it reads under `build/` (MAME runs headless 15 times,
each run with a time cap) in about 7 minutes on an Apple silicon Mac.

## Credits

- ROBOCOP: © 1988 Data East Corporation, licensed from Ocean Software Ltd. RoboCop: TM & © 1987 Orion
  Pictures Corporation. So the arcade's title screen states, and the port shows that title screen with
  its credits.
- The arcade's own credits are kept in the ending, as the arcade shows them.
- MSX port: Rodrigo G. M. Garcia, as the port's title screen and its ending name him.

## License and legal

- The port's own source code, tools and documentation in this repository are released under the
  MIT License ([LICENSE](LICENSE)), copyright 2026 Rodrigo G. M. Garcia.
- ROBOCOP is a 1988 arcade game, © Data East Corporation, licensed from Ocean Software Ltd.;
  RoboCop is TM & © 1987 Orion Pictures Corporation (as the game's title screen states). The
  original game's code, graphics, music, sounds and texts belong to their respective rights holders,
  and RoboCop is a trademark of its owners. This project is an unofficial, non-commercial fan port,
  not affiliated with or endorsed by them.
- The repository holds none of the original game's files: the tools read its data from your own copy
  of the arcade ROM set at build time. A released ROM and its screenshots contain material converted
  from the original game; they are distributed free of charge, for non-commercial use only. The port
  has no sales, paid tiers or donations.
- Rights holders who want something removed can open an issue at
  <https://github.com/rgmgbr/robocop-arcade-msxport-v9990/issues>: it will be taken down.

[rc1]: https://github.com/rgmgbr/robocop-arcade-msxport-v9990/releases/tag/v1.0.0-rc1
[rel]: https://github.com/rgmgbr/robocop-arcade-msxport-v9990/releases
