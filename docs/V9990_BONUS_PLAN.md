# The shooting bonus round (round 3) on the V9990: the plan (2026-12-18)

The user, 2026-12-18, on test ROM 53: "esta tudo perfeito na rom 53. por que nao começamos o bonus stage logo?" Map 2 is
closed as test ROM 53 has it (docs/V9990_MAP2_PLAN.md). The order for this stage (2026-12-17): "vamos continuar com o
port, inserindo os proximos textos que precedem o bonus stage e a implementação do próprio".

**Closed on 2026-12-18 as test ROM 54 has it** (2b375372; the user: "está perfeito a rom 54. vamos prosseguir o port para
finalizar o proximo estágio, o ferro-velho"). The next round's plan: docs/V9990_MAP4_PLAN.md.

This plan covers round 3 and nothing past it. Round 4 is not planned here: after the bonus round this build ends the game
as it does after map 2 today (the record's name entry, then the front).

**Round 6, the second shooting range, is this same round** (step R6, 2026-12-22, docs/V9990_PLAN.md): since then the range also comes after round 5, with
the energy and the maximum that he brings, and the game goes on to round 4 after round 3 only. What differs is POWER's bar, which can reach ten cells there, and TIME's
place beside it.

Marks: **V** verified, **I** inferred.

## 1. What exists

- **The arcade:** robocop-arcade's build/archive/night/spec_bonus_ending.md (the rules, the timings, the sounds, from the
  68000 and MAME), docs/ARCADE_ANALYSIS.md (the texts between the rounds), docs/FULL_PORT_PLAN.md (F6, F6c, F6d, F6f, F9,
  UX1b), docs/dossiers/F9F13_bonus2_ending.md.
- **The MSX2 edition's round:** msx/far9.asm (bank 35), complete and approved. Its rules are the 68000's, an arcade frame a
  step (57.44 Hz): they stay. Its drawing (from bn_pic on, V9938 commands between two pages) does not: here the V9990
  draws, in P1.
- **The conversion:** tools/msxbonus.py from `make bonus BOT=0` (build/mame/bonus0): the pose tree $16EBA, the boxes $1794C,
  the tables.
- **The entry:** msx/far2.asm fg_next asks the front's mode 3 for rounds 3 and 6, and msx/game.asm restart sends mode 3 to
  FAR9. This edition never gets there: msx/v9k/v9text.asm fl_go ends map 2 with its clear text, its points and m2_rec.

## 2. What is measured (V, 2026-12-18, MAME's capture bonus0 and the 68000's pose tree)

- **The picture** (arcade lines): HI on 8-15, 1UP on 16-23, the range with its green scope frame on 24-215, TIME on 216-223,
  TARGET and POWER on 224-231.
- **The order, front to back** (bn1, MAME's buffer and every frame of five rounds): the text layer (the scope frame, HITS and
  its digits, every text), the crosshair's two lines and the lock box (one colour), the gun, the targets and the bursts from the
  last slot down to slot 0, the range. The HITS box itself is in the range (the tile layer), behind everything: only its label
  and digits are text. The vertical line runs inside the range only. The gun and the targets end at the frame's lower line by
  their own cells and places: nothing clips them. The lock box's large sizes go past the range, over the black lines.
- **The range's colours** (5 bits a channel, the text layer's with them): 24; lines 24-152 hold 16, lines 153-215 hold 12.
- **The objects:** every pose is at most 2 sprites of 16 px wide; the gun is 2, and 4 while it fires; 76 cells, 118 with both
  facings. Colours: 49 (the carts 23, the plates 13, the window figures 10, the gun 12, firing 14, the burst 10), and
  the lock's greens 6. A pose uses 4 to 14.

## 3. The design

- **P1 as everywhere**, both scrolls 0, 60 pictures a second, every change in the vertical blank.
- **Layer A is the arcade's text layer**, in front of everything: the scope frame, HITS and its digits, the labels, the score,
  TIME, TARGET, POWER, every text. Its other cells are empty, rows 0, 25 and 26 too (bn1: the arcade has no clip there; the
  range is empty on those rows, so they are black).
- **The crosshair's horizontal line is in layer A too,** as cells: 8 patterns (the line on row 0 to 7 of an empty cell),
  and for a cell that holds part of the frame, HITS' label or its digits the same cell with the line behind its pixels, so the
  order is the arcade's everywhere. A move rewrites the old row's and the new row's names (64 bytes each).
- **The vertical line is 12 sprites** in a column, one on each line.
- **The lock box:** its corners and sides are sprites, at most 2 a line; the middle of its two horizontal edges goes into layer A
  with the crosshair's own cells (every edge lies 8 k lines from the crosshair's line, so on the same line of its cells). As
  sprites alone the edges passed 16 a line (19) among four near targets and the gun, in 1 frame of 100,000.
- **The targets, the gun and the burst are sprites** behind layer A, in the arcade's order after the line and the box.
- **Layer B is the range,** still.
- **The colours** (bn1): two changes a picture by the line interrupt, on lines where both settings give the same picture. The
  first, from our line 136: the range's bank (R#13, lines 136-142), the range's lower colours and the gun's; the second, on lines
  192-199: the bottom texts' colours over the burst's. The gun, the burst, the crosshair, the lock's greens, the range and every
  text are exact. The targets have 23 colours and black: bank 3 holds black and 14 of them, bank 2 nine more entries for the
  plates and the window figures above line 114; the others go to the nearest one (listed in build/archive/bn1/bn1.md).
- **At most 16 sprites on every line,** measured over the round's rules, not one course: nothing left out, no flicker.
  As built: 15 at most whatever a player does (docs/V9990_PLAN.md, BN1).
- **The layout is the MSX2 edition's** (approved, frozen): arcade lines 24-215 on our 8-199; HI and 1UP on our lines 0-7;
  TARGET, POWER and TIME on our 200-207; 208-211 black. Inside it every object at the arcade's place (the MSX2 edition's
  carts, plates and crosshair sit 8 lines low; here they do not).
- **What the MSX2 edition left out comes in:** the lock box's shrink (7 sizes, 4 frames each), TARGET's and PERFECT
  SHOOTER!'s colour cycles.
- **The sound:** tune $3A (the MSX's 8) from GO!, and $0F, $0C, $23, $2B, $03, with and without an OPL4. The arcade speeds the tune
  up as TIME runs out: so do both engines here (msx/v9k/v9bonus.asm b9_tmp).

## 4. The data (bn1 makes it, bn2 uses it)

tools/v9k/bn1/mkv9bonus.py writes build/v9k/bonus/: the raw parts, the packed blob and v9bonus.inc (its equates and
tables). Every number in the parts is local (0 up); the loader adds the bases it chooses.

As built (bn1, 2026-12-18; build/v9k/bonus/v9bonus.inc documents every byte):

| Part | Content | Place |
|---|---|---|
| B | layer B's patterns, 32 B each, in rows of 32 (1,024 B a row, in VRAM order), number 0 empty: 151 | V9B1 (S2's tail), ZX0 |
| A | layer A's patterns the same way: 0 empty, 1 black, 2-9 the line on row 0-7, the static screen's cells, their versions with the line, the characters, from 256 on the big digits (HITS', the percent's, HITS' with the line): 456 | V9B1, ZX0 |
| S | the sprites' patterns, 128 B each, in rows of 16 (2,048 B a row, in VRAM order): 174, the poses cut again to their own pixels | V9B2 and V9B3 (S7's and S6's tails), ZX0 |
| names B | layer B's names, 27 rows of 32 words | V9B3, raw |
| tables | layer A's static names and their first versions with the line (27 x 32 bytes each); the poses by pid and again locked (16 B each: 1-4 pieces of dy, dx, pattern, attribute); the gun's two frames; the lock box by frame (its sprites, its edges in layer A); the hit boxes; the two palettes; the changes' colours; the cycle's; the texts | V9BT (S4's tail), raw, 5,154 B |

The ROM has room in the tails of the banks (docs/ROM_BUDGET.md: the spawn banks S2-S7 hold about 1.4 KB each, the effects'
banks end at 1800h). Bank 255 stays empty.

## 5. The steps

| Step | What | After | Runs |
|---|---|---|---|
| **bn1** (done 12-18) | The pictures: MAME's runs for what section 3 leaves open (the order, the colour cycles, the box's sizes, the changes between the screens frame by frame), the converter, the palettes, a model of our picture that gives MAME's frames back pixel by pixel, the sprites a line over the round's rules, the blob in the ROM, the preview | - | MAME |
| **bn2** (done 12-18) | The texts before and after, the flow from map 2's end, the round on the V9990 with msx/far9.asm's rules, the HUD, the sound, the cheats' F5, a D4 start at the bonus round (the 3 key at START) | bn1's data format | lanes a, b |
| **bnt54** (done 12-18) | Test ROM 54 with its two cheat twins, the play check, the notes | bn2 | lanes a, b |

What each step built and measured: docs/V9990_PLAN.md, BN1, BN2 and BNT54.

## 6. What proves it

- The pictures: our frames against MAME's at the same state, pixel by pixel in 5 bits, the differences only those the
  palette report lists.
- The rules: our log against MAME's bonus.txt with the same keys and the same random bytes: every target's family, frame,
  place and time, the hits, the percent, the points, the energy.
- No line over 16 sprites and no picture late, in every run; the round's length as the arcade's.
- The texts: each character's frame against MAME's.
- Maps 1 and 2: their code at 0 bytes of difference but the hook at map 2's end (tools/v9k/m2k2/zcost.py), map 2's end up to its
  last text frame as test ROM 53's, and a new game after the bonus round as a first one.
- On real hardware (docs/V9990_PLAN.md, TM3C's audit): scrolls under 256, no P#2, no VRAM read, register runs whole with
  the interrupts off, the palette written in the blank or on entries not shown.
