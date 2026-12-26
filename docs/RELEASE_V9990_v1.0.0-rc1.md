# ROBOCOP (Data East, 1988 arcade) for the MSX turbo R + V9990: 1.0.0, release candidate 1

An unofficial, non-commercial fan port of Data East's 1988 arcade game ROBOCOP to the MSX turbo R with a V9990 video
board, by Rodrigo G. M. Garcia. Free of charge: no sales, paid tiers or donations. ROBOCOP © 1988 Data East
Corporation, licensed from Ocean Software Ltd.; RoboCop TM & © 1987 Orion Pictures Corporation. The port is not
affiliated with or endorsed by them.

**A candidate for release 1.0.0, tested in emulation only.** The whole game is in it, but no real turbo R with a V9990
has run it yet. If you own one, your report tells what still has to change before 1.0.0 (see "Please report").

Released 2026-12-26. It is test ROM 70: that number stands above RoboCop's lives and on the turbo R's own screen.

## What it holds

- **The whole game:** the arcade's nine rounds in its order, the ending with the arcade's credits whole and this
  port's own lines behind them, and BEST PLAYERS with the name entry.
- **The arcade's picture on the V9990:** its two scrolling layers, its sprites at their full size and in their own
  colours, and the HUD at its places.
- **The sound:** with an OPL4, the arcade's music on its FM and the arcade's voices on its wavetable; without one, the
  MSX2 edition's sound on the SCC and the PSG.

## The three ROMs

| File | What it is | SHA-256 |
|---|---|---|
| ROBOCOP_ARCADE_V9990_test70.ROM | the game | 0a6d7f276a8aff60284d1c99056ba1cfb6ef7a476f5b422250bd154b35a8a4d1 |
| ROBOCOP_ARCADE_V9990_test70_cheat_F5.ROM | the same game with two keys more: F5 ends the round at once, F4 fills RoboCop's energy | a0374ac963bb70b4143b38c27b10dc54d859656eaba7588158cff7bf2da7a115 |
| ROBOCOP_ARCADE_V9990_test70_cheat_INVUL_F5.ROM | the F5 one in which RoboCop also loses no energy and no life | 78e81e3055c51aebb269ac7579963dfddb965f3e31f1e7a19c130cc0f94da1f6 |

Each is a Konami SCC MegaROM of 2 MiB. All three can start at a later round: hold its key (2 to 9 on the keyboard's top
row) down from START until the round's text appears, 13 to 17 seconds; 0 is the ending alone, until RoboCop's car
appears.

Beside them:
- **ROBOCOP_ARCADE_V9990_test70_TESTERS.txt**, for players with the real machine: setting up, what to look at, how to
  report. Please read it first.
- **ROBOCOP_ARCADE_V9990_test70.txt**, the notes: what each test ROM changed and every known difference, round by round.
- **robocop_v9990_test70.tcl** and its two cheat twins: a set-up script for openMSX for each ROM.

## What you need

- An **MSX turbo R** (Panasonic FS-A1ST or FS-A1GT).
- A **V9990 video board** at I/O 60h-6Fh with 512 KiB of VRAM (a GFX9000 or compatible), with a monitor on the board's
  own video output (NTSC, 60 Hz, 15.7 kHz).
- A device that runs a **Konami SCC MegaROM of 2 MiB**.
- Optional: an **OPL4 sound cartridge** (a MoonSound or compatible).

On an MSX1, an MSX2, an MSX2+ or a turbo R without a V9990 the ROM shows a text on the machine's own screen and stops.
For those machines, from the MSX2 on, there is the MSX2 edition:
<https://github.com/rgmgbr/robocop-arcade-msxport/releases>.

**In openMSX** (22.0, with the FS-A1GT's system ROMs and the MoonSound's): put a ROM and its script in one folder, open
the console (F10) and type `source "<folder>/robocop_v9990_test70.tcl"`.

## Tested

- **In emulation:** openMSX 22.0, the FS-A1GT with a MoonSound and the FS-A1ST without an OPL4, each round and the
  ending; the arcade's reference for every comparison is MAME 0.289 (set robocop, "Robocop (World, revision 4)").
- **On real hardware: not yet.** Players have tried test ROMs 20, 31, 34 to 39 and 56, which held rounds 1 to 4 at the
  most, and their reports led to many of the changes made since. No real machine has run this candidate, nor rounds 5
  to 9 and the ending in any version. openMSX does not reproduce all of the V9990's timing.

## Known differences from the arcade

The full list, round by round, is in ROBOCOP_ARCADE_V9990_test70.txt. The ones you are most likely to notice:
- where a crowd would not fit on the screen's lines, the next enemy waits out of sight until there is room, so the
  fullest places hold fewer enemies at once than the arcade's;
- about 26 to 30 pictures a second as a rule, for moments fewer where the screen is full (10 to 17 in round 2's busiest
  part, 12 in round 4's, 13 in round 9's with an OPL4); the game itself keeps its speed;
- the effects share one channel, so a new one ends the one before it where the arcade plays several together;
- in rounds 1 and 2, with an OPL4, the scenery can jump for a sixtieth of a second when the screen closes after a lost
  life or opens again;
- HI starts at 50000 again in every new game;
- the ending is 14.5 seconds longer than the arcade's, for this port's own lines.

## Please report

Open an issue at <https://github.com/rgmgbr/robocop-arcade-msxport-v9990/issues> and tell:
- the machine, the V9990 board, the OPL4 board or none, the device that ran the ROM, and which slot each was in;
- what you saw or heard, in which round and place, and how often; a photo or a video helps most;
- also when everything was right: that is worth as much.

## Credits and legal

Special thanks to the Facebook community MSX BRASIL OFICIAL for testing the ROMs on real hardware. The ending names
the testers.

The port's own code, tools and documentation are under the MIT License. The ROMs hold material converted from the
original game, distributed free of charge for non-commercial use only. Built from the commit tagged v1.0.0-rc1.

Rights holders who want something removed can open an issue at
<https://github.com/rgmgbr/robocop-arcade-msxport-v9990/issues>: it will be taken down.
