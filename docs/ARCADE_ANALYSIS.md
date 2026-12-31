# ROBOCOP arcade — findings ledger

Verified facts are kept apart from inferences, and every fact says how it was checked. MAME's
data are the emulator authors' findings: they count here as a cited source until REA or a capture
confirms them.

## Verified

### The set (2026-11-06)

- The user's set (a copy of their `robocop.zip`, SHA-256 `420ca3a0…225006d4`): TorrentZip, 27 files,
  1,281,536 bytes, dated 1996-12-24.
- MAME 0.289's `-verifyroms robocop` matched 25 of its files by CRC-32 and SHA-1. Only the two
  bipolar PROMs were reported missing, because the old dump names them differently and holds them
  at twice their size:
  - `mb7116e.12c` (1024 bytes) for MAME's `mb7116e_a-1.12c` (512 bytes);
  - `mb7122e.17e` (2048 bytes) for MAME's `mb7122e_a-2.17e` (1024 bytes).
- The first half of each old PROM file equals MAME's dump (CRC-32 and SHA-1). Its data are 4-bit:
  every byte is below 16. The second halves differ from the first and are dropped
  (`tools/fixset.py`). After `make set`, MAME reports "romset robocop is good".

### The board, as MAME 0.289's driver describes it (`mame -listxml robocop`)

- Driver `dataeast/dec0.cpp`, set `robocop`: "Robocop (World, revision 4)", 1988, Data East
  Corporation. Status: imperfect (emulation good, save states supported).
- Clones: `robocopw`, `robocopj`, `robocopu`, `robocopu0`, `robocopb` (bootleg), `automat`,
  `automatm`.
- CPUs:
  - MC68000 at 10 MHz (`maincpu`);
  - Rockwell R65C02 at 1.5 MHz (`audiocpu`);
  - Hudson HuC6280 at 1.342329 MHz (`sub`).
- Sound: YM2203 (OPN) at 1.5 MHz, YM3812 (OPL2) at 3 MHz, OKI MSM6295 (ADPCM) at 1 MHz. One
  channel (mono).
- Screen: raster with a 6 MHz pixel clock and 384 × 272 total. The visible area is 256 × 240
  (lines 8..247), at 57.444853 Hz.
- Controls: 2 players, 2 coin slots.
- Devices:
  - three `deco_bac06` tile generators;
  - one `deco_mxc06` sprite generator, with a buffered sprite RAM;
  - one palette;
  - a sound latch (`generic_latch_8`);
  - an MB8421 dual-port RAM.
- The bootleg `robocopb` ("Robocop (World bootleg)") has only the MC68000 and the R65C02: no
  HuC6280.

ROM regions:

| Region | Size | Files (load offset) |
|---|---|---|
| maincpu (68000) | 256 KiB | ep05-4.11c even, ep01-4.11b odd (0); ep04-3 even, ep00-3 odd (0x20000) |
| audiocpu (R65C02) | 32 KiB | ep03-3 (0x8000) |
| sub (HuC6280) | 512 B | en_24_mb7124e.a2 (0x1e00) |
| char | 128 KiB | ep23, ep22 |
| tiles1 | 256 KiB | ep20, ep21, ep18, ep19 |
| tiles2 | 128 KiB | ep14, ep15, ep16, ep17 |
| sprites | 384 KiB in a 512 KiB region | ep07+ep06, ep11+ep10, ep09+ep08, ep13+ep12 (a 64 + 32 KiB pair at each 128 KiB) |
| oki | 64 KiB | ep02 |
| proms | 512 B + 1 KiB | mb7116e_a-1.12c, mb7122e_a-2.17e |

### The picture: headless MAME captures (2026-11-06, `make snap`)

Frames are counted from power-on, at 57.44 Hz.

| Frame | On screen |
|---|---|
| 300 | The "BEST PLAYERS" table, over a dark red picture |
| 900 | "PRIME DIRECTIVES", typed out letter by letter |
| 1800 | The title screen |
| 3000 | Attract play in a street: a brick building with a pizza sign in front of a skyline, RoboCop, explosions. The HUD has 1UP, HI 50000 and TIME 3:00 at the top, and POWER at the bottom. |

The title screen's text, which is the credit line the port must keep:

> THE FUTURE OF LAW ENFORCEMENT — ROBOCOP — DATA EAST — © 1988 DATA EAST CORP. — LICENSED FROM
> OCEAN SOFTWARE LTD. — T.M. & © 1987 ORION PICTURES CORPORATION ALL RIGHTS RESERVED.

## Tools for the code (decided 2026-11-06)

- **MC68000:** REA (Ghidra 12.1.4, `68000:BE:32:default`) on `build/arcade/maincpu.bin` at 0x0
  (`make seeds`; names in `analysis/main_68k.sym`, RAM and I/O in `analysis/ram_68k.tsv`).
- **HuC6280 and R65C02:** MAME's own disassemblers, through its debugger (`make dasm`,
  `tools/mamedasm.lua`). REA cannot decode either CPU:
  - Ghidra has no HuC6280;
  - REA 6.7.0's 6502 is NMOS only ("65C02 ... unsupported in this increment").

  The R65C02 program does use the CMOS and Rockwell instructions. In MAME's listing of
  $8000-$FFFF, which includes data decoded as code, there are 780 BRA, 523 SMB0, 260 SMB1, 137 TSB,
  106 RMB0, 71 TRB and 38 STZ, plus 284 unindexed (zp) loads and stores.

## Stage 2: the board (2026-11-06)

### Verified

**Address maps.** From MAME 0.289's own maps (`make map`). The 68000 side is in
`analysis/ram_68k.tsv`.

- **MC68000:**
  - program ROM;
  - three BAC06 at 0x240000, 0x246000 and 0x24C000 (control and scroll registers, column and row
    scroll RAM, tile maps of 8, 2 and 2 KiB);
  - controls at 0x30C000 and control writes at 0x30C010;
  - palette at 0x310000 and 0x314000 (1024 entries);
  - 16 KiB of RAM at 0xFF8000;
  - 2 KiB of sprite RAM at 0xFFC000 (both also at 0x318000 and 0x31C000);
  - the dual-port RAM at 0x180000, on odd bytes.
- **R65C02:**
  - 2 KiB of RAM at $0000;
  - YM2203 at $0800, YM3812 at $1000;
  - sound latch at $3000, OKI MSM6295 at $3800;
  - ROM at $8000.
- **HuC6280 (physical addresses):**
  - its ROM at 0x000000;
  - 8 KiB of RAM at 0x1F0000;
  - the dual-port RAM at 0x1F2000;
  - its own I/O (PSG, timer, port, IRQ) at 0x1FE800-0x1FF403.

**Vectors.**

- **MC68000:**
  - initial stack pointer $FFC000, reset $122;
  - IRQ6 at $1002, the only interrupt in use (VBL: `irq6_vbl`);
  - every other vector goes to $100, an endless loop.
- **R65C02:** reset $8000, IRQ $8094, NMI $80C9.
- **HuC6280:** reset $FE00, IRQ1 $FE58, timer $FE54, IRQ2 and NMI $FE57.

**The frame (REA).**

- `irq6_vbl` counts VBLs in $FF8004. When the main loop has a frame ready ($FF8006), it:
  - starts the sprite DMA by writing $30C012;
  - updates the three layers from the structures at $FF8498, $FF8928 and $FF8DB8 (0x490 bytes
    apart);
  - then acknowledges by writing $30C018.

  Seven per-frame tasks run on every VBL.
- The main loop ends each frame with `sprites_build` ($1816). It copies up to 252 sprite entries
  from ten lists into the sprite RAM, then sets $FF8006.
- The loop waits with `wait_vbl1` ($17BA, until 1 VBL) or `wait_vbl2` ($17E8, until 2 VBLs). Both
  spin on `addq.w #1,$FF8008; cmpi.w #n,$FF8004; bcs`, 50 cycles a turn.
- The game frame loop waits with `wait_vbl2`, so game logic runs at **57.44 / 2 = 28.72 Hz** in
  light scenes. Both waits clear the VBL count, so a late tick is never caught up (REA 2026-11-12),
  and in map 5's crowd the tasks run every 3-4 frames (below, "Maps 2-7, the bosses, the palettes and
  the tunes").

**Load measured in MAME** (`make load`, attract sequence, two cycles, 2 s windows).

| Phase | Logic frames per VBL | 68000 idle | Most sprite entries in a frame |
|---|---|---|---|
| Text and title screens (mode byte $FF8000 = $08) | 1.00 | 77-99 % | up to 44 |
| Attract play (mode $00) | 0.50 | 48-55 % | 15-30 |

- In attract play, the 68000 is busy about half its time: about 4.5-5.2 million cycles per second.
- Idle is counted as the wait turns (reads of $FF8004, minus one per VBL and one per wait) times
  50 cycles.

**The HuC6280 PROM is a boot loader** (`build/mame/sub.dasm`).

- It switches to high speed (`csh`) and maps:
  - its I/O at logical $0000;
  - its RAM at $2000;
  - the dual-port RAM at $4000.
- It handshakes with the 68000 through DPRAM[0], then copies 0x3F0 bytes from DPRAM[3] to RAM
  $2202 (`tii`).
- If they start with `AD 00` it jumps to $2202; otherwise it halts.
- Its IRQ1 is the MB8421 mailbox, read at DPRAM[$7FF]:
  - below $80, it calls $2261 in the uploaded program;
  - $80 is answered with $7F;
  - $81 runs a RAM test.

**The uploaded program** (`build/mame/subram.dasm`, listed at frame 300).

- A service loop handles DPRAM[0] ($02 restarts the loader) and DPRAM[3] (the $80/$81 handshake).
  It also sends an 18-byte sequence from its table at $224F through DPRAM[2].
- Its mailbox routine at $2261 walks a list of DPRAM[$11] objects of 40 bytes from DPRAM[$12].
  - It skips objects with type 0, flag +$27 bit 0, or a non-zero +$1F.
  - It looks up hit boxes by type ($24DA) and by DPRAM[6] ($248A).
  - It tests each object (X at +2/+3, Y at +6/+7) against the box at DPRAM[7..10] (`jsr $233E`).
  - On a hit it sets +$1F = 4 (type 6: +$27 bit 0) and calls $2465.

**Sound.**

- The R65C02's IRQ handler re-arms YM3812 timer 1 (register 4 = $80, register 2 = $F4,
  register 4 = $01), then calls $8EEB and $82CC.
- Commands from the 68000 come in on the NMI, through the latch at $3000.
- The 68000 writes the latch ($30C014) only from:
  - $1362 (in `vbl_task_sound`, a per-VBL task);
  - $1498, $14B8 and $14D8 (in `vbl_task_sound2`);
  - $19C6.
- The reset sends command 1 ($30C015).

## Stage 3: content and profile (2026-11-06)

### Video formats (MAME 0.289's sources, `build/ref/mame0289/`, not committed)

- **Sprites** (`decmxc06.cpp`): 256 entries of 4 words at $FFC000.
  - word 0: bit 15 on, bit 14 flip Y, bit 13 flip X, bits 12-11 height (1, 2, 4 or 8 cells),
    bits 10-9 width (1, 2, 4 or 8 entries), bits 8-0 Y;
  - word 1: cell code;
  - word 2: bits 15-12 palette, bit 11 flash, bits 8-0 X.

  A cell sits at x = 240 − X − 16·column, y = 240 − Y − 16·row.
  That y is the bitmap's line; MAME's frames (snapshots) show lines 8..247, so a cell's row in a captured frame
  is y − 8. Verified 2026-11-22 (F6f): tools/msxbonus.py placed the bonus round's objects with the frame's
  mapping and drew every one of them 8 lines below MAME's (the floor targets, the plates and the window figures
  fit MAME's snapshots at 0, −8; the crosshair's line on line 191 against 183).
- **Tile maps** (`decbac06.cpp`): one word per tile, with bits 15-12 the palette and bits 11-0 the
  tile.
  - Control register 0 bit 0 selects 8×8 tiles; register 3 is the shape (0 = 4×1, 1 = 2×2,
    2 = 1×4 screens).
  - The game writes text = 8×8, tiles1 and tiles2 = 16×16, all of shape 1. That gives maps of
    64×64 chars and 32×32 tiles (512×512 pixels each).
- **Drawing order** (`dec0_v.cpp`, `screen_update_robocop`): the back tile layer (opaque), then
  the front tile layer, then the sprites, then the text layer. Bit 0 of the priority register
  swaps tiles1 and tiles2.
- **Graphics layouts and palette** (`dec0.cpp`):
  - 4 bit planes, one per quarter of each region;
  - 1024 colours of 24 bits (xBGR_888) in 64 palettes of 16: text 0-255, sprites 256-511, tiles1
    512-767, tiles2 768-1023.
- **Control writes** (`dec0_control_w`): offset 0 priority, 2 sprite DMA, 4 sound latch,
  8 IRQ6 acknowledge, A "mix Psel", C coin lockout.

### Verified

**The protection costs about two thirds of the 68000's busy time.** Measured with MAME's trace,
without loop condensing, over 1 s of attract play (`make profile`):

- 737,385 instructions in all; 329,369 of them are frame waits (about 5.5 M of the 10 M cycles).
- Of the 408,016 busy instructions:

| Routine | Share | What it does |
|---|---|---|
| `prot_send_objects` ($75AE) | 24.8 % | copies a header and the 1200-byte object table to the dual-port RAM, one byte per word, then rings the HuC6280 |
| `prot_recv_objects` ($7638) | 24.8 % | waits for the HuC6280, then copies the hits and the table back |
| `prot_task_sequencer` ($3EEE) | 17.5 % | handshakes for each step of the task order |
| `irq6_vbl` | 9.1 % | mostly its spin until the VBLANK bit clears |
| everything else | 1.3 % or less per routine | the game's own work |

**The HuC6280 orders the game's tasks.**

- `prot_task_sequencer` takes indices from the HuC6280's 18-byte table and calls the 68000 routine
  at that index in `prot_task_table` ($3F38).
- That table has 28 long pointers. Its odd ones are decoys and are never used; the 18 used
  entries are the frame's game tasks (`analysis/main_68k.sym`).
- Together with the hit test (stage 2), this is the whole protection. The 68000's own work is
  what remains: the 18 tasks, the VBL tasks, the sprite list and the layer updates.

**Scene measurements** (`make scene`, attract play in level 1's street, frames 2300-4300,
2 s windows):

| Measure | Range |
|---|---|
| Distinct colours on screen | 107-133 |
| Sprite entries / cells in a frame | 15-30 / 22-49 |
| Most sprite cells (16 px wide) on one line | 7-19 |
| Lines with more than 8 sprite cells | 0-53 per frame |
| Scroll per logic frame | tiles1 2 px, tiles2 1 px (horizontal parallax); text layer fixed |
| Palettes in use | sprites 3-6, tiles1 10-15, tiles2 5 |
| Distinct codes seen over the 2000 frames | text 50, tiles1 238, tiles2 59, sprite cells 395 |

**Graphics in the set** (`tools/gfxcount.py`; distinct means distinct non-empty cells, with flipped
copies counted apart):

| Region | Cells | Non-empty | Distinct | At 4 bpp |
|---|---|---|---|---|
| char (8×8) | 4096 | 3720 | 1096 | 35 KB |
| tiles1 (16×16) | 2048 | 1946 | 1301 | 166 KB |
| tiles2 (16×16) | 1024 | 924 | 474 | 61 KB |
| sprites (16×16) | 4096 | 2625 | 2282 | 292 KB |

**Sprite decoding checked against MAME** (stage 4, `make frame` + `tools/msxproto.py`, frame 3000).

- The 16 sprite entries of the list on screen were rendered from the set's sprite graphics:
  - MAME's layout: plane bits 3-0 from the quarters 1, 3, 0 and 2; left 8 pixels at byte 16 + row,
    right 8 pixels at byte row;
  - with the frame's palette RAM: word = G<<8 | R, ext low byte = B, entry 256 + 16·palette + pen.
- They equal MAME's frame on 100 % of their 2,233 opaque pixels.
- The list on screen is the copy taken at the last DMA ($30C012). The list in $FFC000 at the same
  instant already belongs to the next frame: only 46.7 % matched.
- RoboCop is palette 0: 2 columns of 2 entries of height 2, 32×53 pixels, 20 colours at 3 bits.

**The game has 7 maps and 2 bonus rounds** (REA and the program's bytes, 2026-11-11; this corrects
the 2026-11-06 reading of 6 stages):

- `player_init` ($29CC) starts the stage byte $FFB218 (the map) at 1. `next_round` ($3ECA) sets it
  from `round_table` ($3EE2) by the round $FFB21D: `01 02 FF 04 03 FF 05 06 07 08`. FF is a
  shooting bonus round. `main_loop` adds 1 to the round after each stage ($378A) and after each
  bonus round ($3606).
- So the rounds are: maps 1, 2, bonus, 4, 3, bonus, 5, 6, 7, then the ending.
- At a stage's end ($FFB235 = 7, `cmpi.b #7` at $36E8), `main_loop` compares the map with 7 at
  $36F4.
  - Below 7: the shutter's closing ($2A1A), `stage_text`, `stage_award`, the next round.
  - Map 7: the ending ($1C4C0), then score code $37.
  - Map 7 is played: its block map $301A8, spawn list $10708 and solids $1B144.
- `stage_award` ($3BCC; it was read as `stage_music` on 2026-11-06) is the stage clear's points:
  - it sets $FFB520 = `stage_award_codes`[map] | $80, then calls `score_entry`;
  - `stage_award_codes` is at $3BF0: `00 30 31 32 33 34 35 00`;
  - `score_add` ($1D5C) masks the code with $7F; bit 7 only skips the HUD's redraw;
  - its table $1DBA gives, for maps 1-6: 10,000, 20,000, 40,000, 30,000, 50,000, 60,000 points;
  - map 7 gets code 0; the ending adds code $37, 270,000 points.
- The stage's tune comes from `stage_tune_table` ($3BC4, by map: $33, $35, $33, $35, $33, $35, $37
  for maps 1-7), read by `stage_tune` ($3AEA). The clock comes from `stage_time_table` ($2348, BCD
  by map): 3:00, 3:00, 4:00, 4:00, 4:00, 5:00, 5:00.
- The bonus round: $FF8000 bit 4 selects a loop ($35B8-$3612) that waits one VBL a frame and runs
  $12B2E until $FFB235 is set, then `stage_text`.
- The whole game's plan: docs/FULL_PORT_PLAN.md.

Two more facts about the stage structure:

- `stage_intro_table` ($3CE2: 00 01 02 04 03 05 06 07 08 08, with 3 and 4 swapped) is read by $3CA2,
  which the night's R2 (2026-11-11) read as the BEST PLAYERS name entry. The round's intro text does
  not use it: `intro_text` ($1A6E8) takes its table $1B462 by the map itself (corrected 2026-11-12,
  below).
- The 16-byte player record ($FFB214: score, stage, ...) is swapped with a second one at $FFB224
  by `player_swap`, for two players taking turns.

### Scene density by stage (2026-11-06, `make stages`, `tools/palboxes.py`)

**Method.**

- A scripted player (`tools/mameplay.lua`) plays each stage, started directly: a write tap turns the
  game start's stage byte write ($FFB218 = 1) into N.
- DIPs: Player Energy Very High, Difficulty Easy, continues allowed.
- Inputs: hold right, rapid fire, aim up now and then, jump now and then. A coin and a start every
  ~10 s keep the game going.
- Only frames with RoboCop on screen (sprite palette 0) count: about 107-119 s of play per stage.
- The player never gets far: these are the stages' first stretches, not their bosses.
- "Projectiles" read $FF983B, taken then for the collision list's count of shootable enemies. It is
  the low byte of the projectile count $FF983A (task_17's table $FF983C; corrected 2026-11-12): the
  column counts projectiles, not enemies. Map 5's enemies were measured on 2026-11-12 (below, "Maps
  2-7, the bosses, the palettes and the tunes").

| Stage | Projectiles max / mean | Sprite cells max / mean | Most cells on one line | Frames with a line > 8 |
|---|---|---|---|---|
| 1 | 6 / 2.0 | 83 / 48 | 20 | 96 % |
| 2 | 2 / 0.0 | 105 / 43 | 36 | 94 % |
| 3 | 10 / 4.0 | 125 / 97 | 23 | 100 % |
| 4 | 7 / 4.3 | 105 / 85 | 21 | 100 % |
| 5 | 18 / 5.8 | 141 / 93 | 27 | 99.7 % |
| 6 | 9 / 2.0 | 94 / 53 | 25 | 53 % |

**Who causes the overflow.**

Sprite palettes were named from each stage's densest frame, with cells drawn by palette
(`build/mame/stages_palettes.png`):

- 0 is RoboCop;
- 10 is the common thugs, who come in groups of 3-4 side by side, each 2 cells wide; 12 and 8 are
  other enemies;
- 5 is the police cars;
- 14 is stage 3's staircase and stage 6's pillar;
- 7 is stage 4's crane hook;
- 4 is the barrels, and stage 5's fireball;
- 6 is a device;
- 13 in stage 2 is the rubble $0B's (corrected 2026-11-12; the hostage's dress is her record's
  palette, 9 or 10 in map 2).

Share of the sprite cells on lines with more than 8:

| Stage | RoboCop (0) | Enemies (10, 12, 8) | Props and effects (4, 5, 6, 7, 14) | Other |
|---|---|---|---|---|
| 1 | 4 % | 90 % | 5 % | 1 % |
| 2 | 15 % | 28 % | 30 % | 27 % |
| 3 | 8 % | 48 % | 44 % | 0 % |
| 4 | 9 % | 48 % | 43 % | 0 % |
| 5 | 12 % | 68 % | 19 % | 0 % |
| 6 | 19 % | 38 % | 41 % | 2 % |

The palette names come from one frame per stage, and a palette may serve other objects elsewhere
(4 is barrels in stages 3-4 and a fireball in stage 5).

### Level maps (M1, 2026-11-06)

**Who writes the tile maps.** `make who` (tools/mamewho.lua) charges each write to the 68000's PC,
over frames 2400-2700 of the attract play:

- the front layer's map ($24A000) is written only by `map_put_front` ($443C), 384 times;
- the back layer's map ($24D000) is written only by `map_put_back` ($45F0), 96 times.

They write column by column as the screen scrolls. The front layer is tiles1 and the back layer
tiles2, as the attract frames show: buildings and street in front, the skyline behind.

**The format** (REA, both routines alike). For a world pixel (x = D0, y = D1), with
s = (stage − 1) × 4:

- **Block:** b = blockmap[(y / 256) × 16 + x / 256], a byte, where the block map is the long at
  $20000 + s (front) or $20054 + s (back).
  - A block is 256 × 256 pixels: 16 × 16 tiles of 16 × 16.
  - Block 0 is empty (tile word 0).
  - The block map is 16 blocks wide and 16 high: 256 bytes a stage, up to a 4096 × 4096-pixel
    world.
- **Tile word:** blocks[(b − 1) × 200h + ((y / 16 mod 16) × 16 + x / 16 mod 16) × 2], where blocks
  is the long at $20038 + s (front) or $20070 + s (back). The word holds the BAC06's tile (bits
  11-0) and palette (bits 15-12).
- **Destination:** the BAC06 map in its 32 × 32-tile shape, as two halves of 16 columns: x mod 512
  below 256 goes to the left half, the rest to the right half (+400h).

| Stage | Front block map | Front blocks | Back block map | Back blocks |
|---|---|---|---|---|
| 1 | $2FBA8 | $283A8 (C00h: 6 blocks) | $302A8 | $2EDA8 (600h: 3 blocks) |
| 2 | $2FCA8 | $28FA8 (C00h: 6) | $303A8 | $2F3A8 (shared by stages 2-4) |
| 3 | $2FDA8 | $29BA8 (1200h: 9) | $304A8 | $2F3A8 |
| 4 | $2FEA8 | $2ADA8 (1400h: 10) | $305A8 | $2F3A8 |
| 5 | $2FFA8 | $2C1A8 (C00h: 6) | $306A8 | $2F9A8 (200h: 1) |
| 6 | $300A8 | $2CDA8 (1000h: 8) | $307A8 | $2FBA8 (to be checked: the front block maps' start) |

- Block counts are the gaps between consecutive pointers.
- Each table has a 7th entry ($301A8, $2DDA8, $308A8, $2EDA8).
- The table at $2001C ($309A8, $310A8, $317A8, $323A8, $32AB8, $32FB8, $337B8) is not identified
  yet.
- For the port: a stage is a handful of 256-pixel blocks laid on a grid. The converter reads the
  block maps and blocks straight from the program ROM.

**Stage 1 rebuilt from the ROM** (`make level`, `tools/levelmap.py`, 2026-11-06).

- **Front:** 6 blocks in one row (block map row 1, columns 1-6), 1536 × 256 pixels, 248 distinct
  tiles.
- **Back:** 3 blocks (row 1, columns 1-3), 768 × 256 pixels, 58 distinct tiles. That is half the
  front's width, since it was drawn to scroll at half speed.
- **Check:** the rebuilt front matches 98.1 % of its opaque pixels in MAME's sprite-less frame 3000,
  at world x 608, y 264. The rest is the HUD's text over it ("INSERT COINS!", the TV icon).
- **No parallax** (the user's decision): the back is laid at 1:1 under the front and repeated
  every 768 px. The phase is the smallest that puts every seam behind fully opaque front columns:
  385 for stage 1, which hides both seams behind buildings.

### RoboCop (M2, 2026-11-06)

Read through REA (task_1a and its callers, `analysis/main_68k.sym`, "Player") and checked on a
scripted MAME run (`make playerlog`, `tools/mameplayer.lua`; `tools/playerlog.py` prints the
record whenever the inputs, state or frames shown change).

- **Inputs** (`read_inputs`, $18A2): $FF8DD0 = the joystick, active high: bit 0 up, 1 down,
  2 left, 3 right, 4 attack, 5 jump. $FF8DD1 = newly pressed. Attack held for 48 logic frames
  counts as a new press.
- **The record** at $FFB234 (logged values in brackets):
  - $FFB236 flags: bit 0 a shot in progress, 1 a punch in progress, 4 on a ledge, 6 a state
    change pending (`player_state_apply`), 7 dead.
  - $FFB238 x and $FFB23C y: 16.16 fixed point, world pixels, y growing downwards (the street
    is y 480 in stage 1). $FFB24E/$FFB250: last frame's.
  - $FFB240 the state (table `player_state_table`): 0 on the ground, 1 in the air, 2 a
    48-frame pause, 3 a struggle (attack presses counted), 4 knocked back (by $FFB3C7), 5 the
    stage's end, 6 dying. $FFB241: the next state.
  - $FFB242 the energy (56 at the start with the "very high" setting; 0 → state 6).
  - $FFB244 the move direction, from the joystick through $180E4: 2 right, 6 left, 4 crouch
    (down, with or without a side), 8 none, 0 up (no move); 1, 3, 5, 7 the diagonals of stairs.
  - $FFB245 the aim, through $18164 and $18174: 0 up, 1 up-right, 2 right, 6 left, 7 up-left.
    From 4 up the frames are mirrored.
  - $FFB246 the speed: 8. A move is (dx, dy) of $18350 by direction × speed × 256 in 16.16:
    **2 px a logic frame** walking, as logged.
  - $FFB247 the weapon, $FFB248 its ammunition (BCD, $80 = unlimited), $FFB249 shots on screen.
  - $FFB24C the walk counter: +1 every second logic frame while moving, 0-7.
  - $FFB252 the torso's lift: -11 crouched, else -1 on walk phases 2, 3, 6, 7 (a bob).
  - $FFB253/$FFB25D the punch: four phases of four logic frames.
  - $FFB25E/$FFB260 the screen anchor in MXC06 coordinates: (camera + 256) - position.
- **Camera** ($FF8F7C x, $FF8F7E y; $FF8FA9 lock bits): it keeps $FFB25E within $78..$88, so
  RoboCop's anchor stays 120-136 px from the left edge. In stage 1 it never moves left: walking
  back leaves it where it was. Vertical moves are capped at 6 px a frame.
- **Jump** (state 1, `player_st1`): vertical speed $FFB254 - $FFB258 in 1/256 px.
  - Start: $FFB258 = $580, so -5.5 px a frame.
  - Gravity: +100 a frame, and a fall is capped at 4 px a frame.
  - A jump from the street lasts 28 logic frames and rises 36 px.
  - Sideways: $FFB25A = ±$180 (1.5 px, steered by the joystick in the air) plus $FFB256 (the
    jump's own push, ±$180 when a side was held).
- **No gun at the start.** $FFB3C6 bit 7 means no gun.
  - Attack punches: frames $15, $16, $17, $16, while $FFB236 bit 1 is set.
  - Aiming up is ignored while the bit is set.
  - $FFB3CA bit 0 starts the gun-draw sequence: frames $2F + $FFB24C, four logic frames each,
    sound $4A at its second step. Its end clears bit 7, and from then on attack shoots.
  - Who sets it (REA, fid2 2026-11-14): map 1's state 0 (`t02_map1` $952A, task_02, the tick's last
    task) once the camera's x is $34F and he has no gun ($FFB3C6 bit 7; logged at his x 985: the
    camera 136 px behind him); in maps 2-7 `stage_tune` ($3AEA) at its step 0, the round's first
    tick. The holster's bit 1 is end_holster's ($9A12).
- **Frames** (`player_put_frame`, $191C0; table of 73 records at $196EA; `tools/robocop_frames.py`
  renders them). A record is one bit per piece (two cells tall), the bits for each entry's
  word 2, then per piece: the cell code, dx and dy (signed bytes), until $FFFF.
  - Pieces are 16×16 or 16×32. A piece's left edge is (the anchor) - 16 - dx, and its lower
    cell's top is (the anchor) - 16 - dy. Mirrored, dx becomes -16 - dx.
  - On the ground the legs are $0A + $FFB24C (an 8-frame cycle that stays put when he stops),
    $13 crouched, $14 in the air.
  - The torso: $48 without the gun; $00-$04 with it ($00 forward, $01 up-forward, $04 up; the
    others while turning); $15-$17 punching. It is lowered by $FFB252.
  - $05-$09 are the muzzle flashes (palette 4) and $29-$2E fire. $1E-$28 are crouched and
    knocked poses; $2F-$47 the gun draw and the stage's start and end poses.
- **Shots** (weapon 0; `player_shot_0` $185FE, `task_0d` $11120; measured with
  `make playerlog GUN=1`, which gives the gun at once):
  - 10 slots of 16 bytes at $FFB286: +0 flags (bit 7 in use, bit 5 leftwards), +1 the weapon,
    +2 x and +6 y in 16.16, +$A the aim x 2, +$C the age.
  - Start: the muzzle, (dx, dy) by aim at $186F4: up (4, -64), up-right (28, -60), right
    (20, -44), left (-20, -44), up-left (-16, -60); 11 lower crouched. The shot moves once in the
    tick it is fired.
  - Speed by aim: up (0, -16), up-right (+8.5, -11.25), right (+12, 0), left (-12, 0), up-left
    (-8.5, -11.25). A shot goes when it leaves the screen.
  - Sprites (palette 4): $15E across, $15F up, $160 diagonal (mirrored for the left), centred on
    the shot. The muzzle flash: frame 5 + $18FE4[aim] (= the gun torso + 5), on the tick it fires.
  - Timing (`player_attack`): a press sets $FFB24A = 0, $FFB24B = 1 (weapon 0); the shot is fired
    at once, then $FFB24A counts 3 ticks before another press is taken; three shots at most.
- **The gun draw's trigger** is not RoboCop's x: in map 1 the camera's x $34F (`t02_map1` $952A; MAME
  build/mame/endfx: the draw's frames from 871 with the camera at 850); in maps 2-7 the round's start
  (`stage_tune` step 0). Read 2026-11-14 (fid2).
- **Spawns** (`task_07` $27BC, `obj_spawn` $2822; `tools/spawnlist.py`): a list of 24-byte
  records in trigger order from the pointer $FF8DCC. A record is taken when its trigger point is
  within the camera's view (x in [camera, camera + 256], y likewise and above camera - 48); it
  gives the type and variant, the spawn point (trigger + offset), the first action and some
  parameters. Stage 1's list: $DB28-$DFC0, 49 records (40 was a miscount, corrected 2026-11-13), the end
  mark a trigger x of $FFFF. It
  matches the objects logged in MAME (`make playerlog OBJS=1`) record for record:
  - street thugs ($2B) in twos and threes from both edges, walking 4 px a tick;
  - thugs ($01, variants 1 and 3; variant 4 on ledges at y 319-383);
  - gunmen up high ($02, at y 327-359);
  - a "window gunman" ($07; corrected 2026-12-03 from REA and MAME: the traffic light's red lamp, `obj_07`
    $8C0A, one 16 x 16 cell blinking every 16 ticks; the gunmen in windows are the $02s) and the motorcycle ($05, 8 px a tick; called "the runner" until
    2026-11-09, below);
  - events: $19 at the start (the police car), $1D twice (to be read). (A "$14" seen in the
    object log was not an object: the logger read 40 slots of a 30-entry table; obj_14 is a
    pendulum, an object swinging on an arc of radius 88.)
  - The restaurant's five gunmen up high (variant 2 at x 1087, 1119, 1167 and 1199, y 359, and
    1279, y 327) are up at once: in that logged run (one sample every 4 frames) five were drawn
    in the view (frames 1-2) in 974 of the 1200 samples, from frame 905 to the end, RoboCop
    stopped at x 1202 by the crates (below; the run fired straight ahead, never crouched or
    jumped). Counted from build/mame/player/objects.txt, 2026-11-08.
- **Past the crates** (MAME `make playerlog OBJS=1 LOW=1`: a crouched shot after each one, so his
  punches break the lower crate too; snapshots `SNAP=`, 2026-11-09). Verified in the snapshots and
  the object log:
  - $05 is the motorcycle: a punk riding in from the right on a wheelie at the PIZZA TO GO corner
    (log frames 469-597). Shot, it is replaced by explosions ($0E, frames 577-597: big fireballs)
    and two flying wheels ($06, frames 597-641). Its frame set at $38194 + 4 x 4 holds a woman's
    frames, not the motorcycle's: it has a draw routine of its own (below).
- **The motorcycle** (`obj_05` $85C6, REA 2026-11-09; checked against the MAME log above):
  - Its script ($8B50): action 5, then action 6, each with ticks $FF (until an action ends it);
    the actions at $8B38 by +$18 - 1. Action 3 restarts the script; 1 and 4 are not in it.
  - Action 5 ($8A20): 8 px a tick towards RoboCop, frame 2 (the back wheel). In the air it does
    nothing more. On the ground at the view's edge in its way (left: x <= camera + 48; right: x >
    camera + 208) it turns: action 2. Not jumped yet: when the cell 72 px ahead at its own y is $81
    in the low byte (an obstacle: a crate, a drum, the bar; corrected 2026-11-13: not "off the
    street"), or within 72 px of him ahead, it jumps: +$2C set, vy -9, sound $16. Then the wheels
    ($8948: every 3 ticks
    +$39/+$3A toggle). Blocked (+$2D) 4 ticks in a row: action 3.
  - Action 2 ($8706): frame 3 (facing the camera), sound $40, still 8 px a tick its way; blocked:
    it turns round. After 5 ticks (the pair's 4, plus its first) the script goes on.
  - Action 6 ($8988): frame 1, 6 px a tick towards him; it jumps where the cell 72 px ahead is
    exactly $181: a crate or a drum, the solids' ground word (corrected 2026-11-13: not "a moving
    platform").
  - MAME (log above): in at x 863 at 8 px a tick, the jump over RoboCop 55 px from him (y 479 to
    434 and back: -9, then 1 px a tick more, 7 at most, as the gunmen's fall), landed at x 647, the
    turn for 4 ticks, then right at 6 px a tick.
  - Drawn by `draw_05` ($8B54) in three parts: +$39 from $3900A, +$12 from $39086, +$3A from
    $390E6 (later parts on top). +$39 = +$3A always: 1-2 riding (frame 1), 3-4 the wheelie (2),
    5 turning (3; part A the empty record).
  - Its box ($D334: $D4CC, every frame): x, y - 26, half 8 x 26; its touch box the same ($CCD0).
    Energy +$17 = 6 (the spawn record). Points 800 ($1DBA). Its touch ($560E, `obj_step5`): RoboCop
    loses 6 ($599C[5]), it loses 1 ($4D24[5]); $585A[5] = 4 (not negative): it does not bounce,
    RoboCop is knocked back instead ($FFB3C7 = $596E[5] = 32, his state 4).
  - Its death script is at $4FB8 + 4 x type (not type - 1): F2,1 F2,8 F2,1 FF: three explosions
    of kind 2 (type $0C + 2 = $0E, `explosion_spawn` $53D2, sound $25) at x + 16, y - 8; x - 16,
    y - 12; x + 8, y - 4 (MAME), 2 and 9 ticks apart. With +$16 set, `obj_05_hit` ($86F0) throws
    the wheels ($885A) when the script's step 2 begins: two type $06 from x - 16, y - 16, vx +8
    and -8, vy -12, no gravity, for 48 ticks; obj_06 ($8BAA) turns their frame (1-2) every 5
    ticks; draw_06 ($8BE8) from $39182.
  - The explosion ($0E, `obj_0e` $546C, `draw_0e` $54BA from $39716[type - $0D] by +$12): frame
    1 on its first tick, then 2-6 two ticks each (durations $54B2), then gone; palette 4; +$27 0
    (it hurts nothing).
- **The crates' debris** (corrected 2026-11-09 with MAME snapshots, `make playerlog OBJS=1 LOW=1
  SNAP=1225,...`): a broken crate leaves the explosion of kind 2 ($0E, as the motorcycle's) at its
  x and its y + 24; the word $0018 in the list at $1B410 (by type - 6) is that offset, not a kind
  (MAME: $0E at y 455 for the crate at y 431, at y 487 for the one at 463). The punched crate shows
  its 4-tick flash (+$11) as the explosion begins. (Type $24, `obj_24` $AEEE, is something else:
  the claws of map 4's boss, 2026-11-12.)
- **Weapon 1, the crates' pickup** (REA 2026-11-09; MAME `make playerlog GUN=1 WEAPON=1`):
  - `player_attack` ($184D6): a press with no punch due, the ammunition $FFB248 not 0 and fewer
    of his shots on screen ($FFB249) than $185E2[weapon] (3, 1, 1, 1): $FFB24B = $185E6[2w] (1 for
    each weapon) and sound $185E7[2w] ($07, $18, $09, $0A); then the shot routine by weapon
    ($185EE: 0, 2, 3 -> $185FE; 1 -> `player_shot_1` $18636), and for weapons 1-3 the
    ammunition less 1 (BCD); at 0, weapon 0 again with $80 (unlimited).
  - `player_shot_1`: three shots from the muzzle ($186B2), directions aim x 2 + $18684 (0, +1,
    -1) of 16. The shots' flight (`shot_fly` $11274 via $11242 for weapons 0-2): x and y plus
    $11322[direction] (x, y units) x $11362[+$B] ($1123A by weapon: 8 for weapons 0 and 2, 7 for 1
    and 3: 16384 and 14336): weapon 0 right 12 px a tick, up 16 (as measured before), weapon 1 7/8.
  - The pickup ($1A450, type 0): weapon 1 with $30: 30 rounds, BCD (`move.b #$30,$FFB248` at $1A4E4;
    corrected 2026-11-13: the "$48" and the HUD's ":48" of this entry were the capture tool's own
    poke). The HUD's top right shows the weapon's icon (sprite $164) with the count in red, "Full"
    for weapon 0. Weapon 1's shots look thinner (cells
    $168, $169 are likely its in-between directions; not read).
  - $1D (twice, x 1503 and 1695) is a big bald thug in a black vest who throws something ($1E,
    first seen 28 frames after him; not read yet).
  - The stage ends at camera x 1536 (the TV store): a boss ($2C, a big thug, with the ENEMY bar),
    then ED-209 (ENEMY bar again). Stage 2 began at log frame 3509 (camera back to 256, new types
    $03, $04, $09, $0A, $0B, $11).
- **The bald thrower and his grenade, types $1D and $1E** (REA 2026-11-09; checked against the MAME
  object log of `make playerlog OBJS=1 LOW=1`, build/mame/player/objects.txt, frames 1453-1849 and
  3937-4045):
  - Stage 1 has two, variant 1, at the stage's end: triggers 1487 and 1663 (spawn x 1503 and 1695,
    y 479), energy +$17 = 1, palette +$13 = 8 (his pieces carry palette 12 themselves: the blue-clothed
    thugs' palette, type $01 v3). Drawn by `draw_big` ($84FA) from the $38194 frame sets: frames 1-4
    walking, 5-8 the throw (7 lets go), 9-12 hit, falling, down, dead (12: 64 x 16). Points 300 ($1DBA
    + 4 x $1D). Box: the thugs' ($D334 -> $D3E8), touch box the thugs' ($CCD0 -> $CD84); his touch:
    RoboCop loses 3 ($599C[$1D]), he loses 1 ($4D24) and bounces off at 12 px a tick ($585A[$1D] = -1,
    $58B6[$1D] = 12.0), as the street thug.
  - `obj_1d` ($A772): the first tick +$29 = 1, +$27 = 7 (3 for variant 2); a script of (action, ticks)
    pairs by variant at `thrower_scripts` ($A866): variant 1 $A86E = (1, 224), (2, 48), (4, 1); variant
    2 $A874 = (2, 48), (3, 1); the actions at `thrower_actions` ($A878):
    1 ($A888) walk: on its first tick vx = 3.5 to RoboCop's side (+$14 = 1 when he is left of it);
      it ends (+$1A = 0) once 48 < x - camera <= 208, or when the walk's ground probe (`FUN_6306`: no
      ground ahead turns it back) finds +$2D set (obj_after's wall probe, x -+ 10: MAME, the first
      thrower stops at x 1482 against the second crate stack at 1456, +$37 = 2), or in the air; frames
      1-4, one every 4 ticks;
    2 ($A912) throw: its first tick frame 4, vx 0, turned to RoboCop; then the frame + 1 every 3 ticks
      (5, 6, 7, 8, then held at 8); at frame 7 +$38 = 1 and `FUN_A5CE` (the grenade) with D0 = x,
      D1 = y - 48, D2 = (|x - his x| - 32, at least 0) / 64 px a tick his way, D3 = -5.0;
    3 ($A9D2): the script again from its start; 4 ($A9E4): +$2E - 4, back to the pair (2, 48): after
      the walk he throws every 50 ticks ((2, 48) lasts 49, action 4 one more; corrected 2026-11-13).
  - Killed (+$16) before his first throw (+$38 clear): `FUN_A5CE` with (x, y - 32), vx +-2.0 by his
    facing, vy 0: he drops it. Every kill's hop is `FUN_5C64` (called by the damage routine `$4D52`
    at the death): vx = $5CA8[type] away from RoboCop, vy = $5D60[type], in the air (+$2C) with
    gravity (+$27 bit 2) when vy is not 0: types $01, $2B and $1D 3.0 and -10.0 (MAME: about 55 px up
    and 60 back; the death script's first pose held until they land), $02, $05, $1E none. His death
    script ($4FB8 + 4 x $1D -> $5110): (9, 5), (10, 5), (11, 5), (12, 16).
  - `FUN_A5CE` (the grenade's spawn): with $FF8FB9 bit 0 set and a free object (`FUN_896E`): type $1E
    variant 1, x, y, its speeds in +$38 and +$3C (16.16), +$17 = 1, +$28 = 3. (Corrected 2026-11-13:
    obj_1e's first tick sets +$27 = 3, 7 once it rolls: his shots destroy it, for 100 points.)
  - `obj_1e` ($A626): frames 1-4, one every 2 ticks; in flight its own speeds, gravity +$3000 a tick
    (0.1875 px), at most 7.0; it lands on the ground probe's $81, $8C or $8D (the street, y 479: it
    passes the ledge, $82), then rolls 2 px a tick its flight's way for 16 ticks and dies on the 17th
    by `$4D52`:
    its death script ($5098): F2,1, the explosion $0E at x, y + 8 (MAME). Its box ($D0CE -> $D0DE):
    (0, 0, half 4 x 4); its touch costs RoboCop 10 ($599C[$1E]) and kills it (an explosion), paying
    100 points as a shot does. No points when it explodes by itself. MAME: thrown from 92 px it lands
    about 31 px short of RoboCop and rolls the rest of the way to him.
- **ED-209, stage 1's boss, type $2C** (REA 2026-11-09; the MAME object log of `make playerlog OBJS=1
  LOW=1`, frames 1989-2777, and its snapshots at 1995-2770):
  - The camera stops at 1536 (the map's end). The record: variant 1 at x 1856, y 479, energy +$17 =
    11, palette 1; points 1000 ($1DBA + 4 x $2C). The ENEMY bar (`FUN_3418`): $FFB578 = energy / 8 (at
    least 1), then `hud_enemy`.
  - `obj_2c` ($B606): while its energy is 0 (variant 1): +$27 = 0 (no more hits), +$43 (the smoke's
    frame) 1-4, a step every 2 ticks (+$40), and once x <= camera + 192 (+$44 bit 0) action 3;
    the actions ($B946 by +$18, from 0):
    0 ($B688) its first 48 ticks: frame 1, facing by the variant, +$38 = 1 (the gun drawn), the gun at
      (x + 35, y - 74), +$27 = 3, the ENEMY bar; then action +$18 = the variant (1);
    1 ($B6FC) walk left, 2 ($B888) walk right: a stride every 9 ticks (`FUN_B956`: +$1C = 8, x speed
      -/+16.0 for one tick, the frame + 1 when it walks its facing's way, else - 1, 1-8 round; a stomp
      sound when $BDBC[frame] is 0); at |x - its start| >= $B76C[variant] (208, variant 2 144) the
      other way;
    3 ($B8F6) the retreat (its energy 0): strides right every 4 ticks; gone past camera + 336.
    MAME: shot 6 times in its first 48 ticks (11 -> 5), down to 1 by its fifth stride, 0 at frame
    2433; it keeps walking, smoking and silent, then retreats at x 1728 and leaves at 1872: stage 1
    ends without its explosion (the death script $4FB8 + 4 x $2C, F2,2 F2,2 ..., is the other
    variants').
  - Its gun (`FUN_B772`, every tick unless +$42; not while it smokes): +$46 counts 64 down; at 32 it
    aims (`obj_dir16` from (x, y - 80) to RoboCop, $BDC6 by direction: its facing, the shell's
    direction +$45 (1-3 right and down, 5-7 left and down) and the gun's frame +$38 (1 across, 2
    diagonal, 3 down)); at 32, 28 and 24 a shell (`proj_spawn`: type 5, speed 22, direction +$45,
    from x + vx +- ($BE06[frame].dx + $BE26[gun].dx), y + $BE08[frame].dy + $BE28[gun].dy; variant 2
    not while walking left). The gun's place each tick: x + vx +- $BE06[frame].dx (35), y +
    $BE08[frame].dy (-74 to -80). $BE26 by gun frame: (18, 5), (9, 22), (-6, 38).
  - Its shells (projectile type 5: his loss 4, $2335): `task_14`'s frames $3897A -> $38BCE / $38BE6 by
    their age: fireballs palette 4 that grow from a 12 px comet to a 48 x 48 ball. (Contradicted on
    2026-11-12, inferred: `task_14` indexes $3893E by the type, 0-based, which gives $38992 for type 5:
    cells $6A5-$6A8, single 16 x 16 thin red streaks with no age level, as map 7's turrets' type-5
    shells look in MAME; $3897A serves types 3, 4 and 8. Verified on 2026-12-30, MAME's recording
    of round 1's fight: $6A8, $6A6 and $6A7 by the gun's frame, palette 4, and the flash at the gun's
    muzzle with each: "The projectiles" below.)
  - Drawn by `draw_2c` ($BEA0): the body from the $38194 frame set (frames 1-8, 96-112 x 106-112 px,
    20-23 cells of palette 1); the gun ($3AC0E by +$38: 64 x 32, 48 x 48, 32 x 64) at (+$3C, +$3E)
    while +$42 is 0; the smoke ($3BB9E by +$43: four 63 x 48 frames of palette 4) at (x, y +
    $BF40[frame]) while +$43 is set (`obj_draw_at` $7C4E draws a record at ($FF9CEC, $FF9CF0)).
    The smoke's pieces sit at dy 72-88 (each two cells high): the cloud covers its head and torso,
    from 119 to 72 px above its feet (REA and MAME's snapshots, 2026-11-09); $BF40[frame] is the walk's
    bob (0, -3, -6, -6, ...). After its energy's end the gun stays drawn (+$38 the last aim, +$42 0).
  - Its arrival (MAME write watch of $FFB3CD and $FFB3D1, `make playerlog OBJS=1 LOW=1 WATCH=...`): it
    is in no spawn record. The camera stops at the map's end (frame 1860: $FFB3D1 = 1, pc $9578);
    `task_01` ($2B88) then fades the stage's music (sound codes rising by 2 every few ticks up to
    $E0, then 3: $FFB3CD = 1 at frame 1922), waits 30 ticks (sound $C0 at 8 left; $FFB3CD = 2 at
    1986), starts the boss's music ($38; $FFB3CD = 3), and the task at $958C spawns it
    (`ed209_spawn` $B99A: $2C01 at x 1856, y 479; $FFB3CD = 4) about 64 ticks after the stop.
  - After it leaves (frame 2777): the clock stops, "STAGE CLEAR" in the middle of the play field,
    then a black screen with a rating ("Good"), $FFB3CD and $FFB3D1 back to 0 at frame 3410, stage
    2 at 3509.
  - Boxes ($D334 -> $D71A by frame): the head (3, -86 to -92, half 16 x 12) and the body (7, -74 to
    -80, half 20 x 16): RoboCop must shoot up. Its touch ($CCD0 -> $D176): the feet (8, -12, 36, 12),
    the legs (-16, -48, 12, 48), the head (0, -84, 24, 12); it costs him 10 ($599C), it loses 1
    ($4D24), and he is knocked back ($585A = 10: no bounce; $596E = 32).
    In full (REA, step fx73, 2026-12-31, held against eight recorded fights: 17,639 ticks, every hit, punch, touch and
    energy the same; tools/v9k/fx73/edfight.py `rule`), all of them mirrored with its facing (+$14):
    - in a tick, by its places after its step: his shots, his fist, its touch; none of the three from the tick after its
      energy's end on (+$27 = 0): the smoking one goes through him and costs him nothing;
    - its touch goes by its frame: 1/5 $D176, the three boxes above; 2/6 (0, 12, 36, 12), (-32, -48, 16, 48),
      (-8, -84, 32, 12); 3/7 (8, -8, 8, 8), (-8, -24, 8, 16), (-20, -64, 12, 16), (4, -88, 20, 12); 4/8 (-4, -24, 12,
      24), (0, -28, 24, 12), (-12, -48, 12, 32), (4, -88, 20, 12);
    - **his fist reaches it, in a jump alone** (`punch_ok`[$2C] = 1): his fist's box (19, -45, half 11 x 12) ends a pixel
      under its body's when he stands. Within it his attack is a punch ($FFB3C6 bit 2), which costs it 4 (sound $0B, the
      spark at his fist);
    - every shot of weapons 0 and 1 that meets the head's or the body's box is spent and costs it 1, each weapon with its
      own boxes ($CB0E): weapon 1's ($CB96) are larger than weapon 0's.
- **The solids: crates and pickups** (`task_18` $19E3E; REA and MAME write watches, 2026-11-08):
  a second object system of 10 entries of $16 bytes at $FFB3D6 (count $FFB3D5, the next record
  $FFB3D4, bit 7 when the list is done), drawn as sprites of their own.
  - Spawn (`FUN_19ede`): a stage's list at the long $1B01A + (stage - 1) x 4 of 6-byte records
    (x, y, type, the type it becomes when broken, $80+ none), in order, each taken when x and y
    are within 159 px of the view's centre (camera + 128). Stage 1's ($1B036): a stack at x
    1232 (type $0B at y 431 over type $06 at y 463, which becomes type $00) and one at x 1456
    (type $0B at y 431 and y 463). x, y are a crate's centre; a crate is 32 x 32 (box (0, 0,
    16, 16) by type at $1B336; the ground box half 16 x 16 at $1D08 + 4 x type).
  - Solid: `ground_probe`, on a 0 cell, looks inside each active solid's box ($1D08) and returns
    $181 (street-like ground) there. RoboCop's move (`FUN_188ba`, four body probes,
    `FUN_18be4`) puts him back at his last x when a probe is solid: he cannot walk through a
    crate (MAME: player_move at $18302 moved him to x 1204 every frame, $18932 put him back at
    1202), and he can stand on one.
  - Broken by his punch (or by weapon 3: `shot_w3_solids`) (`FUN_1a59c`, types 6 and up but $E/$F): his fist's box ($FFB586,
    the one obj_step4 tests) against the crate's box. When it overlaps and he is not punching,
    $FFB3C6 bit 2 is set (his attack button punches, as near a thug); when he punches: sound
    $0B, a 4-tick flash (+$11), hits + 1 (+$C); at the type's count ($1B408 + type - 6: 1 for
    types 6-$C, 10 for $D) it is broken: +$20 set, the score code $1B3FA[type] (`FUN_1d40`,
    BCD points at $1DBA + 4 x code: type $0B 200, type $06 0), and `FUN_19fae` spawns its
    debris (the list at $1B410: explosion kind 24, `FUN_53d2`), then either becomes its next
    type (y + 8, the entry reset) or is gone. The standing punch (y - 45) reaches the crate on
    top (y 415-446), the crouched one (y - 34) the crate below (y 447-478). Crates do not
    fall.
  - Pickups (types 0-5, `FUN_1a450`): taken when RoboCop's box touches theirs (type 0: half 8 x
    8), each with its score code and sound $0D: type 0 weapon 1 ($FFB247 = 1, $FFB248 = $30: 30
    rounds, BCD), 1 weapon 2 (30), 5 weapon 3 ($15: 15; corrected 2026-11-13: not 48, 48, 21), 2
    energy + 10 (to the maximum), 3 energy full, 4 the
    maximum + 8. Type 0 is one 16 x 16 cell ($164, palette 7) at (-8, -8). A pickup near
    RoboCop starts a 320-tick wait (`FUN_1a694`), then blinks (not drawn on frames with bit 2)
    and goes (`FUN_1a33a`). Codes: type 0 $2B, 500 points.
  - **The sniper's rifle flies** (type 5 with flag bit 2, as `obj_0f_drop` makes it; `$1BE20`, the first of task_18's
    turns for it; REA and MAME, 2026-12-22): up at 2.5 px a tick, each tick's speed $F6/$100 of the last one's, until
    a step is under a pixel; then down, $120/$100, until any ground cell or a solid's ground box lies 8 px under its
    place (`$1C32` with D7.b not 0: the stairs' cells without bit 7 as well). Twice more it goes up, at 1.5625 and
    1.25 ($1BEC6); at the third landing bit 2 goes and y becomes a multiple of 8: 70 ticks over a flat floor, the drop's
    own the first (y 719 at the drop: 716, 714 ... 682 ... 745, 744 ... 732 ... 746 ... 739 ... 744). He may take it at any
    tick of it (`solid_pickup` asks nothing: MAME after 1, 3, 11, 37, 42 and 53 ticks), but nobody is near it
    (`solid_near` returns at once): the ITEM label and the 320 ticks begin when it lies. No sound. Computed by hand it
    is MAME's in every one of 3,998 recorded ticks (30 rifles, maps 3 and 4), to the last bit of y and speed.
    The port: `msx/far10.asm` x_rfly. Dropped on map 4's walkway (y 607) it rises to y 570, the window's lines 15 to 30,
    which are the top HUD band's: its colours there are `msx/v9k/v9map4.asm` q4_rfl's.
  - Frames ($1B16A + 4 x type): type $06 cells $472/$474, type $0B $4A4/$4A6 (two columns of
    two cells, palette 6); MAME snapshots of the stack: build/mame/player/snap (make playerlog
    OBJS=1 SNAP=900,944,1100).
  - Where they come, relative to the view (the list and the trigger rule; stage 1's camera only
    goes right, so a record is taken when the view's right edge reaches its trigger x, the view's
    left edge then at trigger x - 256): the street thugs' offsets are 0, +16 or +32 (just off the
    right edge, 256-288 px from the left one) or -272 and -288 (16 and 32 px left of the view);
    the type $01 thugs the same (+16, +32, -272, -288; v4 +24 on the ledge); the runner +32; the
    gunmen up high are places of the scenery: variant 2 at +16 (just off the right edge, already
    up when it scrolls in), variant 1 at -32 (32 px inside the view, rising); the window gunman
    +9 (corrected 2026-12-03: $07 is the traffic light's red lamp, `obj_07` $8C0A, below; no gunman).
- **The police car** (the spawn list's first record, type $19 at x 295, y 479; MAME's object log
  and its frame records, 2026-11-08): RoboCop's car, parked at stage 1's left end. Verified:
  - its frame set (`tools/enemy_frames.py`, sets[$19 - 1]): 4 frames of 8 pieces; pieces 1-7
    (cells $4CE-$4D8, palette 5) the same in all, the 8th the roof light, palette 4: $4DA,
    $4DB, $4DC, $4DB (bright red and orange; middle red; near black; middle red);
  - +$12 steps 1, 2, 3, 4 every 8 video frames (4 logic ticks); x and y never change; the
    object is removed once the camera is 128 px past it (obj_after's margin);
  - drawn from x 295, y 479 its pieces cover world x 256-335, y 432-479: map columns 0-4, rows
    11-13 (the light: column 0, row 11, its pixels at x 256-262, y 432-435).
  - Its +$28 is 1 (the record), as the thugs', whose list goes before RoboCop's: the car is drawn
    behind him (corrected 2026-11-13: the last sprite entry is on top, "Sprite priority" below).
- **The objects' AI** (`obj_2b` $6A66 as the pattern): a script of (action, ticks) pairs per
  variant (PC-relative tables: actions at $6B40, scripts at $6B44 for type $2B), each action a
  handler; `obj_after` ($76AE) moves the object (16.16 speeds at +$A, +$E), applies gravity and
  removes it off the camera's range (margins by type at $78EA); `obj_step3` ($4A40) tests
  RoboCop's shots against it.
- **Spawns, objects, hits: read for M3** (REA, 2026-11-07; the street thug's part checked in the
  port against openMSX runs, the rest read only):
  - `task_07` takes the records in view one after another; `obj_spawn` puts one in the first free
    object of 30 ($FF8FC8-$FF9837); with none free the record is dropped (the walk goes on).
  - The street thug (`obj_2b`): variant 1's script is one pair, the walk for 255 ticks; on its
    first tick (`FUN_65A6`) it turns to RoboCop's side (his x below its x: left) and keeps
    4 px a tick; frames 1-4, 3 ticks each (`FUN_6B0E`; in the air frame 5); at a ground's end
    `FUN_65CC` turns it back (or jumps, -10 px a tick, when +$2D asks).
  - `obj_after`: x += +$A (or +$32 while bouncing), y += +$E; gone at x <= camera - mx or x >
    camera + 256 + mx (y the same with my), mx = my = 128 for types $01, $02, $2B ($78EA: words x, y
    by type x 4; every type's below, 2026-11-12). Both are asked of the new x and y ($76EE-$7738) before
    the wall's probe ($7762) gives an old x back: who meets a wall with the new x past the margin is gone
    (REA; MAME, round 5's walk h38, tick 230: a chainsaw man at x 387 with the camera at 509. Round 5 does
    so since step HW62; the other types' move, msx/enemies.asm en_move, and the closed rounds' banks ask
    after the wall). Gravity 1 px a tick, at most 7, with the ground probes ($79A2) when +$27 bit 2.
  - Boxes (`FUN_7DC2`): lists of (dx, dy, half w, half h) round a centre, dx mirrored by the
    facing; two overlap when |dx| < w1 + w2 and |dy| < h1 + h2. The thugs' ($D334 -> $D3E8): (0,
    -30, 8, 30), frame 5 (0, -17, 8, 17). RoboCop's shots ($CB0E by weapon and direction): across
    (0, 0, 6, 2), up (0, 0, 2, 8), diagonals two boxes (+-2, -+2, 2, 2). His fist (`task_10`
    $5A90 -> $FFB586): (19, -45, 11, 12), crouched (19, -34, 11, 12), none aiming up. His body
    (`task_08` $59F8 -> $FFB57A, 21 poses at $C92E): standing (0, -26, 4, 26), crouched (0, -20,
    4, 20), in the air (0, -32, 4, 24).
  - Hits: `obj_step3` (his shots: a weapon 0/1 shot is spent, damage by weapon at $4B70: 1, 1,
    4, 12); `obj_step4` (his punch, while punching and in states 0-1: damage 4 once a punch; not
    punching, an enemy within the fist sets $FFB3C6 bit 2 and his attack then punches);
    `obj_step5` (its touch, from its attack box $CCD0, the thugs' as their body, against his
    body: 24 ticks between touches; the thugs die of it ($4D24) and bounce off at 12 px a tick
    ($585A < 0, $58B6), slowing 2 px a tick (`obj_run_c`); his loss $599C: 3).
  - `FUN_4BA2` (damage): +$17 (the energy: 1 for the thugs) less the damage; at 0 +$16 = 1, the
    speeds and the action cleared; +$2B = 2 (a 2-tick flash) for every type but $01.
  - The gun's draw: `player_st0` runs it while $FFB3CA bits 0-1 are set and then gives him the gun
    ($FFB3C6 bit 7 cleared). The writers: `t02_map1` ($952A, camera x $34F), `stage_tune` ($3AEA, maps
    2-7's step 0), end_holster ($9A12, bit 1). `robo_script_table` ($17D00) by the bits: base frame,
    last step, the step left after (the draw $2F, 8, $0400; the holster $38, 15, $0F00); `robo_script_step`
    ($19086) puts the frame and counts 4 ticks a step; `robo_script_sfx` ($17CC0) sends $4A at
    `robo_script_sound` ($17D10: step 1, step 10).
- **RoboCop's losses and death** (REA, 2026-11-07):
  - His energy $FFB242 starts a life at $FFB219, set by `player_init` from the DIP "Player
    Energy" through the table at $2A08: Low 32, Medium 40 (MAME's default), High 48, Very High 56.
  - `FUN_735E` (D7 = the loss): nothing while $FFB54F (a new life's ticks); else $FFB25C = 8 and
    the energy less D7, 0 at least. A street thug's touch costs 3 ($599C).
  - `player_state_check` ($181F2, the end of state 0): energy 0 or the timer $FF8FB6 at 0 ->
    state 6; else the jump's start.
  - `player_st6`: sound $3E, the whole-body frames $22 and $23 (mirrored from aim 4), 8 frames
    each, then $FFB234 bit 0 (the life's end); `player_restart` ($3D78) gives a new life at his
    place, his gun kept, $FFB54F = $80 ($60 with the DIP "Brink Time" short).
  - `player_put_frame`: while $FFB54F he is drawn with MXC06's flash bit (seen every other
    frame); while $FFB25C he is drawn in palette 15, greens (0, 142-230, 0), its count going down
    a frame. $FFB54F goes down once a logic frame ($93FA).
- **Knocked back, state 4** (REA 2026-11-10; ported in msx/knock.asm):
  - Asked by a touch (`obj_step5` $560E): after his loss ($599C[type]), a toucher whose
    $585A[type] (word) is negative bounces off him ($5706: +$32 = $58B6[type], signed by side);
    one at 0 or more, unless $FFB54F, writes $596E[type] into $FFB3C7 when it is 0, negated when his
    x is less than its x ($57DA): the first toucher of a tick decides ($57E8 tst.b, $57EE bne, $57F0; two
    falling beams of round 5 in one tick: to the other side in test ROM 60, step HW61). One at 0 exactly
    ($03, $04: the taker and his hostage) bounces off him too ($57F8), but not while $FFB54F: $57C0, $57C6
    leave before both (REA; MAME, round 5's walk h04 played again with $FFB54F held at $60 from tick 3370:
    the taker's touch at 3378 leaves +$32 and $FFB3C7 at 0, without it 8.0 and -8. Round 5 so since step
    HW62: they hopped off him as he blinked). $596E (46 bytes, types 0-$2D): the bike ($05) and ED-209
    ($2C) 32; types $03, $04 and $0E 8; $0C and $20 48; $12-$14, $16, $21-$25, $2A, $2D 32; $1C 16. The
    explosion $0E never touches (+$27 0). An object does not touch him in his state 4 (`$562C`), nor
    count down its 24 ticks between touches then.
  - `player_hit_check` ($18184): with $FFB3C7 set (and $FFB236 bits 7-6 clear) `player_hit_a`
    ($18268) sets $FFB241 from the table $1828A by the flag's index (0: 2, 1: 3, 2: 5, 4: 4) and
    the change pending ($40) unless that is the state he is in.
  - `player_st4` ($17E2A): once (`FUN_17F06`, $FFB237 bit 7): $FFB254 = 2 (pushed right) or 6
    (left, $FFB3C7 negative), $FFB256 = the distance, $FFB255 = 9, $FFB25A = his x, $FFB258 = 0,
    $FFB3C7 = 0. Every tick (`FUN_183DE`): his last place into $FFB24E/$FFB250; `$182BA` (the tail
    of `player_move`: x += $18350[direction] x speed x 256, the table (+-64, 0) for 2 and 6) moves
    him 2.25 px; then $FFB258 += 10 and x -= $FFB258 / 256 px pushed right (+ pushed left): 32 px
    take 17 ticks. `player_clamp` (an edge of the view) or `FUN_18BB2` (`FUN_18BE4`'s probes ahead:
    a solid puts him back at $FFB24E) set $FFB237 bit 0. Then anchor, camera, frames; with bit 0
    or |x - $FFB25A| >= $FFB256 the change to state 0 is pending. No control, his y unchanged
    (state 0's `player_ground` then lets him fall).
  - The frame (`$1914A`): $1E, $1F while his direction $FFB244 is 4 (crouched), mirrored from aim
    4; the same all along.
- **The gunman up high and the enemies' bullets** (REA and the HuC6280 listing, 2026-11-07):
  - `obj_02` ($6770): variant != 2 rises (frames 6, 7, 3 ticks each; +$18 = $FF); then aims
    (+$18 = 1, +$27 = 3, +$1D = +$38 = 16): `obj_dir16` ($7E2A) gives RoboCop's direction in 16
    steps from the two anchors (0 right, 4 down, 8 left, 12 up: k = the thresholds at $7EC2,
    50, 171, 383, 1287, that |dy| x 256 / |dx| passes; by the quadrant $7ECC right-down k,
    right-up 16 - k, left-down 8 - k, left-up 8 + k; dx 0: 4 or 12); direction / 2 = 2 (down):
    frame 2, facing right; else frame 1, facing left when it is 3-5. +$1D counts to 60 and
    re-aims there once +$38 is past 7; +$1E (the record's) 1: a shot when +$38 reaches 40 and
    +$1D is past 29 (+$38 waits at 40 meanwhile); 2: a burst at +$1D = 30 (or +$38 at 90), 4
    shots 3 ticks apart (+$39, +$21). The bullets go only at the muzzle's direction (2, 4, or 6
    mirrored), whatever the aim. A killed gunman (+$16): +$27 = 4 (gravity and the ground
    probes in `obj_after`); while its frame is 4 (falling) +$1B = $FF while +$2C (in the air),
    0 once landed, which holds the death script's word +$1A until it lands. MAME log: a hop of
    about -5 px a tick, then gravity 1 (at most 7); the port lands him on the street (FLOOR_Y -
    1), an approximation until the ground probes are ported.
  - Its box ($D334 by type -> $D446 by frame): frames 1, 2 (0, -12, 10, 12) ($D44E); the
    thugs' table $D3E8: frames 1-4, 6-8, 10-16 (0, -30, 8, 30), 5 (0, -17, 8, 17), 9 (0, -24,
    8, 24). `obj_step3` tests his shots only while +$27 has bits 0, 1 or 3 (rising, the gunman
    has none: no hits) and the object's y is at least the camera's.
  - The muzzle (`FUN_6B4A`, table $6BB6 by +$1E, type, frame): (dx, dy, speed, direction), dx
    and the direction mirrored by the facing ((8 - d) & 15). The gunman: +$1E 1 frame 1 (15, 7,
    22, 2), frame 2 (1, 22, 22, 4); +$1E 2 frame 1 (18, 10, 22, 2), frame 2 (0, 19, 22, 4).
  - `proj_spawn` ($6FB2) makes a projectile in $FF983C (20 of 40 bytes; the robots' bombs, map 5 on, may take
    a place past them: the 21st in 336 of 8,216 bomb ticks, OM1) when fewer than 20 are
    out, $FF8FB9 bit 0 is set (cleared, `player_loss` takes nothing either: inferred, while he
    is out of play) and its muzzle is in the camera's view (x and y within 256 of $FF8F7C,
    $FF8F7E): type +$1E, speed x the direction's unit at $70D2 (12 bytes a direction: the low
    words of two longs, x and y in 16.16 per unit of speed, then frame, palette 14 and the
    flips): speed 22 gives 4.1 px a tick across, 5.5 down, (2.9, 3.9) at 45 degrees. Its +$1E
    = 4 (a muzzle flash) ends on `task_17`'s first tick for types 1 and 2 ($734A: 0 frames).
  - `task_17`: waits while the gun is drawn ($FFB3CA bits 0-1); with +$1F set it counts it down
    (removed at 0, no move); else it moves them and removes them at x <= camera - 8 or past
    camera + 264, the same for y; then the ground probe (`FUN_1C32`, $81): +$1F = 3 (the
    grenade, type 7, explodes): the spark shows 3 ticks. `task_14` draws them ($3893E by type
    and frame: cells $169 across, $168 diagonal, $16A down, palette 4, centred; with +$1F the
    spark $167).
  - Their hits on RoboCop are the HuC6280's (`prot_send_objects` / `prot_recv_objects`): his body
    box by his pose (the same as `task_08`'s) against each projectile's box by type and direction
    ($24DA: across (0, 0, 8, 2), down (0, 0, 2, 8), diagonals (+-4, +-4, 4, 4)); a hit sets +$1F
    = 4 and takes the type's damage from his energy ($2335: types 1, 2, 4: 2; 3: 30; 5: 4; 6: 10;
    7: 6; 8: 10) with the 8 ticks of flash, as `FUN_735E`.
- **The thugs who stop and shoot, type $01** (`obj_01` $60B2; REA, 2026-11-08):
  - A script by variant at $656A (pointers for variants 1-5) of (action +$18, ticks +$1B) pairs,
    read at +$2E; ticks $FF: until the action ends itself (it clears the word +$1A); the ticks
    count down only on the ground (+$2C clear). Each new step: +$19 = +$1D = 0, +$27 = 7. The
    actions ($653E, 11 of them; the table right after is $656A):
    1 walk to him at 3 px a tick until within $6242[variant] (96 px) of his x; 2 crouch (frame 6,
    still); 3 run off at 5 px a tick (away from him) until out of the camera's range (-32 to
    +288); 4 fire (+$1E 2: bursts as the gunman's, 4 shots 3 ticks apart every 90 ticks; else one
    shot at its first tick); 5 aim, still, facing him: frame 6 (across) when he is above it or dy
    <= dx / 2, else 7 (diagonal) when dx > dy / 2, else 8 (down); 6 jump (y speed -12, in the air,
    frame 9) until it lands; 7 stand (frame 5, facing him); 8 the script again from its start;
    9 walk at 4 px a tick (turned to him at its start); 10 walk at 3 px a tick until it is in the
    camera's view; 11 walk at 3 px a tick (never turned at the camera's range: obj_range_back changes
    nothing, as read below; corrected 2026-11-13).
  - The walks: `obj_ground_walk` ($65CC) and `FUN_66C6` (frames 1-4, 4 ticks each; frame 9 in
    the air). `obj_ground_walk` does nothing in the air (+$2C); a tick after landing (+$47) it
    takes back its saved speed and facing (+$42, +$46), frame 1; walking, it probes the ground
    at (x +- 4 by its speed's sign, y + 1) and turns back where that is not solid (unless +$37
    bit 0): this keeps the ledge thugs on their ledge; asked to jump (+$2D), it probes (x +- 14,
    y - 50) for a wall (turned back there) and else jumps: half its x speed, y speed -10, in the
    air. The gravity and the landing are `obj_after`'s, with its ground probes at $79A2 (read
    2026-12-22: "Read for round 7's rules", below).
  - Stage 1's scripts: v1 (1 to 96 px, 5 for 2, 4 for 12, 9 on), v3 (10 into view, 6 a jump,
    5, 4, 9), v4 on the ledge (11 for 29 ticks, 5 for 2, 4 for 12, 8: again). v2: 1, 7 for 8, 4,
    9; v5: 5 for 16, 4, 8.
  - Its muzzles ($6BB6 -> $6C72 for +$1E 1, $6CF6 for 2; by frame: dx, dy, speed, direction):
    +$1E 1 frame 6 (27, -48, 22, 0), 7 (15, -25, 22, 2), 8 (1, -10, 22, 4); +$1E 2 frame 6 (30,
    -48, 22, 0), 7 (18, -22, 22, 2), 8 (1, -13, 22, 4).
  - Its box (the thugs' table $D3E8): frames 1-4, 6-8, 10-16 (0, -30, 8, 30); 5 (0, -17, 8,
    17); 9 (0, -24, 8, 24).
  - Killed off the street (the probe below not $81: the ledge), it becomes a falling type $02
    (y - 32, variant 1) with the gunman's death (obj_step6).
  - +$18 $FE plays $61E2 (frames 13-16, 5 ticks each: the table's 4 is counted after the tick that
    loads the frame; corrected 2026-11-13); $E0/$E1 (`FUN_696E`) a walk out at 3 px a
    tick for 12 ticks into list 4: neither is set in stage 1's records (maps 2-7's $01 records start
    with $FF: below, 2026-11-12).
  - Read in full (REA, 2026-11-08: obj_01 and its actions, `obj_face` $65A6, `obj_ground_walk`
    $65CC, `obj_walk_frames` $66C6, `obj_range_back` $6686, `obj_after` $76AE):
    - A new pair loads when +$1B is 0 (its handler runs on the same tick), so (action, n) lasts
      n + 1 ticks; $FF never counts. The handlers' first tick is +$19 (the walks) or +$1D (aim,
      fire, jump) at 0. Walk 1 ends within 96 px of his x ($6242 by variant, word: 96 for 1-4);
      walk 10 ends with camera < x <= camera + 256; jump 6 (y speed -12, frame 9) ends the tick
      after it lands; again 8 clears +$1B, +$1D, +$2E, +$2F.
    - `obj_face`: his x below its x (unsigned): speed negated, +$14 = 1; +$42/+$46 = the speed and
      facing. `obj_ground_walk`: nothing in the air; +$47 (in the air at the last tick's end) gives
      back +$42/+$46 and frame 1; a non-solid cell 4 px ahead (y + 1) turns it back (saved again).
      `obj_walk_frames`: +$1D 0: +$1D = 4 and the frame + 1 (past 4: 1), then +$1D - 1; frame 9
      in the air. `obj_range_back`: x <= camera - 32 moving left, or x > camera + 288 moving
      right: +$A and +$14 from +$42/+$46 (the neg/eori before them are overwritten).
    - Fire 4 with +$1E 2: on its first tick +$38 = 90 and +$1B = 16; each tick +$38 < 90 counts,
      else +$38 = 0, +$39 = 16, +$3A = 0; then +$39 < 2 counts, else +$39 = 0 and while +$3A < 4
      a shot: 4 shots 3 ticks apart at once. +$1E 1: one shot on its first tick.
    - `obj_after` (when +$27 bit 2): x and y by their speeds (+$32, the bounce, before +$A); the
      wall probe ($7A5C's first word) keeps x and sets +$2D where solid; in the air and rising:
      y moves, speed + 1.0; else the landing probes (x + 9, x, x - 9; the new y + 1; a dead type
      $02 lands only on $81): ground -> y = ((new y + 1) & ~7) - 1 (the fraction kept), +$2C = 0,
      speed 0; none -> +$2C = 1 (leaving the ground: x speed / 4), speed + 1.0, at most 7.0.
    - The touch ($560E, `obj_step5`): the table $CCD0 by type - 1 (types $01 and $2B share
      $CD84), the boxes by frame; type $01 dies of it ($4D24[1] = 1), his loss 3 ($599C[1]), the
      bounce 12 px a tick ($585A[1] < 0, $58B6[1] = 12.0), as the street thug.
    - Its death script ($4FB8 + 4 x type): (10, 1), (11, 5), (12, 16).
- **The ground probe** (`ground_probe` $1C32, D5 x, D6 y -> D7): the stage's block map at
  $2008C (16 x 16 bytes, a 256-px block each, 0 none) and its cells' bytes at $2001C (256 a
  block: 16 x 16 cells of 16 px). Bit 7: solid; $81 the street (task_17's bullets spark on it,
  `obj_step6` tells the street from a ledge by it). A 0 cell is also checked against the moving
  platforms ($FFB3D6, count $FFB3D5: $181 inside one), then `FUN_2070`. Stage 1
  (`tools/ground.py`, build/conv/stage1_ground.png): the street, $81 from y 480 down, and one
  ledge, $82, at y 384-399 from x 1408 to 1535 (where the type $01 v4 records stand, y 383); no
  gunman stands over it, so all of them fall to the street, and the bullets pass the ledge.
- **The belts: ground cells $8C and $8D** (JY1, 2026-12-18; REA, and MAME with tools/v9k/jy1/jybelt.py). $8C carries to
  the right, $8D to the left:
  - RoboCop: at the end of `player_move_by` ($18308) his ground byte $FFB255, if negative, picks a signed byte of $18374
    by its low nibble: $8C +1, $8D -1 px to his x, a tick. Standing he moves 1 px, walking with the belt 3, against it 1. In
    state 0 only (in the air his move is another routine; knocked back, $FFB255 is 9). Past the last cell the byte stays
    until no probe finds ground: 13 px more, and he falls off the end (run j4p);
  - an object with gravity that lands on the cell (`obj_after` $788C-$789E): x +2 or -2 px a tick, the grenades too;
  - the cells: map 4's conveyor, y 704, x 512-735, and map 5's, y 416, x 1056-1439; $8D is in no map.
- **Death scripts** (`obj_step6` $4DAA): a killed object (+$16 set) follows pairs (pose +$12,
  ticks) from its type's table at $4FB8; $FF removes it, a pose $Fx spawns an explosion
  ($53D2). On the last pose's last ticks +$30 is set (2, then 3) and obj_draw sets MXC06's
  flash bit (the X word's bit 11) in its entries (MAME's object log, 2026-11-08): the chip draws
  them every other video frame, a 28.7 Hz shimmer, not a visible blink. Types $01 and $02 cry out (sounds $48, $49); a type $01 killed on a ledge becomes a
  falling type $02.
- **Projectiles** (`task_17` $7192): a second table at $FF983C ($28-byte entries, count
  $FF983A): enemy bullets, grenades (type 7 explodes on the ground), short effects (type 6, 15
  ticks); moved by their speeds, removed off the camera's range +-8 px.
- **The objects' sprites** (partly read): pieces of 12 bytes (the entry's first word, dy, dx, the
  third word's bits, the code, a fourth word; $FFFF ends), written by `$1282C` into the list at
  $FF9D0C; while an object flashes (+$13) its palette becomes 15. `obj_sprite_one` ($127D4) uses
  the pose table at $16B0C (13 poses: a domed object and its explosion, codes $60A-$62A); it is type
  $1C's own draw, `draw_1c`, the dome robot of maps 5-7 (2026-11-12), not a general routine. The
  thugs' poses go through another table, still to be found (`tools/obj_frames.py` renders a pose
  table). The `who` tap sees no writes to the sprite lists in MAME 0.289 (it does see the object
  table's): the lists' writers are found through REA instead.
- **The enemies' sprites** (found 2026-11-07 with a MAME debugger watchpoint on the objects' list
  that fires on the thugs' cell codes: `wpset ff9d0e,200,w,(wpdata >= 1c0 && wpdata < 290)`; the
  write taps never see these writes). `obj_draw` ($7ABA): A2 the object, A1 a frame record: a count
  word, then 6-byte pieces (a Y word: flags in bits 15-9, dy in the low byte; the cell code; an X
  word: the palette in bits 15-12 (15: the object's, +$13), colour bits 11-8, dx in the low byte).
  Y = camera y + $FF - y + dy, X = camera x + $FF - x + dx (mirrored, by +$14 bit 0 against the
  piece's: -16 - dx); the palette is 15 while +$2B is set (hit). The list is picked by +$28 (table
  $7C2E: $FF9D0C, $FFA30E, $FFA730, $FFAC6C, $FFB78C; limits at $7C42). Twenty callers, one or more
  per type, load a frame table and index it by +$12 - 1 (a second part by +$1E). The thugs' callers
  take the frame set of their type, sets[type - 1] in the table at $38194, then its frame +$12:
  type $01 has 16 frames (set 0, $38248: walking, crouched firing, throwing, standing, hit,
  falling, dead, facing the camera), type $2B 6 (set 42, $3B706: running, jumping, hit).
  `tools/enemy_frames.py` renders them. Checked against MAME (`make playerlog OBJS=1`): predicted
  from +$12, +$14 bit 0 and the position, 145 of 151 type $01 objects and 420 of 517 type $2B on
  screen show those very entries, shifted alike by at most 16 px (the log reads the objects a tick
  after the list shown was built; the rest changed frame in between). The routines found before
  ($1300C, $15052, $1381C's group) draw the shooting bonus and props.
- **The guns** (REA, 2026-11-09, after the user asked where the gunmen's guns were): the objects'
  draw routines are in the table at $5FFC (longs by type - 1). Types $01, $02 and $08 use
  `obj_draw_armed` ($66F8): their frame (sets[type - 1], frame +$12), then, when +$1E is set, a
  second record over it from `gun_frames` ($3848E: longs by type - 1, then frame - 1, then
  +$1E - 1). The same bodies carry several guns: +$1E 1 a pistol (one cell, palette 10), 2 to 5
  one other gun (one cell: a submachine gun), 6 a tank on the back with a hose (two or three
  cells, palette 12; inferred: a flamethrower). Frames without a gun point at an empty record
  ($385E6, no pieces): type $01's frames 1-8 hold one (walking, crouched, aiming), 9-16 none;
  type $02's frames 1-2 (aiming), 3-7 none. Stage 1's spawn list has type $01 with +$1E 1 eight
  times and 2 three times, type $02 with 1 seven times and 2 three times. Verified: the frames
  composed with their gun drawn after (over) the body match a MAME snapshot of stage 1 pixel for
  pixel (frames 1-2, +$1E 1 and 2, both facings; drawn the other way they differ).
  Their height: obj_draw draws an object's lowest row on its y (a piece with dy 0 covers y - 15
  to y), RoboCop's emitter on y - 1 ($FFB260 = camera + 256 - y); on the street the thugs have y
  479 (MAME log: every type $2B and most type $01 samples), RoboCop 480: their soles share a
  line. Their facing: +$14 bit 0 set, they move left (x falling), clear, right (MAME log).
- **Sprite priority** (2026-11-07): `sprites_build` ($1816) copies the lists into the sprite RAM in
  the order of its table at $187A: $FFAF16, $FF9D0C, $FFA30E, $FFA730, $FFB78C, $FFB61E, $FFB080
  (RoboCop's, `player_put_frame`), $FFAB52, $FFB14A, $FFAC6C. MAME 0.289's `robocop` sets
  MXC06's priority callback, and with it `deco_mxc06::draw_sprites` collects the entries forwards
  and draws them backwards with `prio_transpen`, where a pixel a sprite has taken is kept: **the
  last entries end on top** (corrected 2026-11-13: this entry said the first; MAME's pictures
  rendered from the dumped list agree with last-on-top, 0 differing pixels). The thugs (types $01,
  $2B) all have +$28 = 1 (MAME log), a list of $7C2E's copied before his: they are drawn behind
  RoboCop. His shots come after his entries in the shown list (MAME, `make order`, 2026-11-07:
  every frame with a shot, cells $15E-$160, holds it after his and the thugs' entries): they are
  drawn in front of him and the thugs. Their list is $FFB14A (shot_fly loads it), after the
  projectiles' $FFAB52; list 4 ($FFAC6C) comes last: the front.
- **Objects** (`task_19`, $473C): a table at $FF8FC8 of $48-byte entries, the count in $FF8FC6,
  each run by its type (byte 0) through the table at $480A. While the gun is drawn they wait.

### The HUD (2026-11-08, REA on the routines below; the colours from `make play`'s game snapshots)

- **The text layer** at $244000 is 32 columns by 32 rows of words (64 bytes a row): the colour
  palette in bits 12-15, the char in bits 0-11. The screen shows rows 1-30 (row r on display
  lines 8r - 8 to 8r - 1).
- **Texts** (`print_text`, $1B98: D7 = the index into the pointer table at $3BC46). A record is the
  layer address (a long word), then words until $FFFF, with $FFFE going on at the next address. The
  game's texts are ASCII in chars $20-$5F. Text 8 is 1UP (chars $82, $80) at row 3 col 1, text 9 is
  2UP at col 21, text 10 is POWER in a small font (chars $84-$87, palette 5) at row 29 col 9, and
  text 17 is ENEMY (palette 2) at row 30 col 8. Both bars start at col 13 (x 104).
- **POWER** (`hud_power`, $1FF2): one pixel a point of $FFB242. Its cells number $FFB243 / 8 (the
  energy a life by the DIP: 40 makes 5 cells). Char $64 is a full cell, $64 + 8 - r a cell with
  r < 8 points, and $8F an empty one (grey ticks). The bar uses palette 4 (blues), or palette 2
  under 8 points. A full cell's lines are pens 2, 3, 6, 7, 6, 3, 2, 5, which the game shows as
  (1,34,176), (0,71,221), (0,123,230), (90,230,208), the same back up, then grey (90,90,90).
- **ENEMY** (`hud_enemy`, $343A, from the bosses' code at $95B0-$9C46): 8 cells of $64 in palette 2.
  The first shows while the boss (A0) has energy (+$17). Each next one shows while what is left is
  at least $FFB578, which `hud_enemy_init` ($3418; named at $3420 until 2026-11-13) sets to the
  boss's energy / 8, 1 at least.
- **TIME** (`hud_time`, $2292): chars $100-$102 at row 4 col 15. Under them, at row 5 col 13,
  $FF8FB6 shows as M:SS, its first digit blank when 0. Palette 6 is yellow ((230,230,0) and a
  darker (208,208,0)); under 0:30 it is palette 2.
  - `time_init` ($231E) takes the stage's time from $2348 (3:00, 3:00, 4:00, 4:00, 4:00, 5:00). It
    runs at a stage's start ($3960) and in `player_restart` ($3E1A): each life starts with the
    full time.
  - `timer_tick` ($14FA, from `irq6_vbl` at $112C) runs every 57.44 Hz frame while $FF8FB9 bit 0
    is set ($3A3E sets it; the bosses' code clears it). $FF8FB8 counts 57 down, so a second is 58
    frames (1.01 s). The time then drops by a BCD second; at 0:00 bit 1 is set, and
    `player_state_check` ($181F2) sends RoboCop to state 6.
- **The score**: $FFB214 holds 8 BCD digits. `print_bcd8` ($1FBE) prints them at row 3 col 3 in
  palette 0, green (34,195,90), with leading zeros blank except the last two ("00").
  - `score_add` ($1D5C) adds the 4-byte BCD entry of $1DBA indexed by $FFB520, then updates the HI
    score ($FFB522); the score stops at 99999999.
  - `obj_damage` ($4C6A) sets $FFB520 to the dead object's type, plus $30 for types $20 and up.
    That gives the street thug ($2B, entry $5B) 100 points, the thugs who shoot ($01) and the
    gunmen ($02) 200, and types $03 and $05 800.

### The sound driver (2026-11-09; MAME's listing build/mame/audio.dasm, `make sound` captures)

- **Clock and tempo.** The 6502 idles in a loop at $8091; all its work runs in the IRQ (YM3812
  timer 1, re-armed by every IRQ: 12 counts of 96 µs plus the handler's latency, measured 1.18 ms,
  846 Hz) and the NMI (the 68000's command). Each IRQ, $8342 adds the tempo $04:$03 to the 16-bit
  accumulator $02:$01; its carry ($14 = $FF) is a sequencer tick: the 15 channels' durations
  ($0318,x) count those. The tempo is the tune's: $10FF for $33 and $38 (17.5-17.8 ms a tick: the
  IRQ's period moves with the CPU's load), $11FF for $35, $07FF for $32 (fitted: every key on falls
  on a carry). Some effects' channels (bit 7 of $0368,x) count IRQs instead ($0308,x).
- **Commands** (the NMI at $80C9): below $50 queued (16 deep, $45); $50-$7F ignored; $80-$BF the
  tempo's offset ($20 = cmd - $A0, $04 = $25 + $20, $8114); $C0-$DF the music's volume ($21; the
  fade before ED-209 steps it); $E0-$FF $23 = (cmd - $E0) x 2. Played alone (`make sound`,
  tools/mamesound.lua, the 68000's own commands blocked): $01 all off; $02-$04 nothing heard;
  $05-$2F effects on the YM2203 (FM voices 0-2, SSG voices 0-2; $07 his shot: SSG A sweeping down
  plus FM 0); $30 a 0.1 s FM effect (sent before each stage's tune); $31-$3D tunes ($33 stage 1,
  $35 stage 2, $38 ED-209, $3B 5 s and $3C 3 s jingles; $31, $32, $36, $3C and $3D use the YM2203's
  FM voices too); $3E-$4F the OKI's samples. An OKI sample's command starts with a stop byte
  ($8E9F-$8EAB): (~status & $0F) << 3 | the chosen voice's bit, so only the idle voices and the one it
  takes are stopped; a sample still playing goes on (his punch's $3F and a thug's cry $48, sent 70 us
  apart, play together: MAME, `make sound` with the pair "3f+48/70", 2026-11-14).
- **The chips' setup.** The reset writes YM2203 addresses $2D then $2E: prescaler 1/3 (FM), 1/2
  (SSG). The SSG's tone is then 1.5 MHz / (16 TP) (the shot's square wave measured on MAME's
  output: TP $301 gives 4 ms half periods), so the MSX's PSG period is TP x 1.193; an FM voice's
  pitch is fnum x 2^(block-1) x 1.5 MHz / (72 x 2^20). The YM3812: register 1 = 0 (no waveform
  select: sine operators only), no rhythm mode (register $BD carries only the AM and vibrato
  depths, $8C7A-$8C9F), no CSM.
- **Stage 1's tune ($33):** 1402 ticks of intro, then a loop of 2496 ticks (44 s), every voice. Its
  voices: 0 the melody, 2 its echo (+9 ticks, quieter), 3 a counter-line, 1 its echo (+9 ticks),
  4 and 5 chords, 6 the bass, 7 the drums (a feedback-7 noise and a metallic hat), 8 the bass's
  notes again with a kick's attack.
- **ED-209's tune ($38):** 6 ticks, then a loop of 624 ticks (11 s). Voices 0-3 a four-part brass
  chord (one patch), 4 a bass ostinato on B2, 5 its held twin, 8 its echo (+6 ticks, quieter),
  6 a snare, 7 a kick.
- **The YM3812's envelopes** (patches written straight to the chip in MAME, the driver idle): the
  attack, decay and release times of the YM3812 tables (at 3.58 MHz, x 1.19 at 3 MHz), the
  percussive mode (register $20 bit 5 clear) decaying at the release rate from the sustain level:
  tools/msxmusic.py's model. (One voice of a tune heard alone by masking the others' key on in the
  live driver gave voice 6 a level that never decayed; the same writes replayed gave the model's
  decay, and the whole tune matched its replay: the masking's artefact, not the arcade's sound.)

### The sound requests (2026-11-10; REA, MAME `make playerlog OBJS=1 LOW=1 SOUND=1` with each
request's writer, tools/mameplayer.lua "req")

- The game asks for a sound with `move.b #cmd,$FF8DD5` and `jsr $199A` (`snd_send`: it writes the
  latch $30C014 at once, in a game or with the DIP's demo sounds; no queue: corrected 2026-11-13):
  102 sites. Stage 1's walk (124 s), by site:
  - `player_attack` ($18548): his shot at each press, $185E7 by weapon: $07, $18, $09, $0A.
  - `proj_spawn` ($70B4): a projectile's sound by type, the table at $70C8: 0 $0A, 1 $0F, 2 $10,
    3 $0A, 4 $14, 5 $28 (ED-209's shells), 6 $11, 7 $14, 8 $0A, 9 $14, 12 $30.
  - `obj_damage` ($4C66): at its death type 4 $47, the types of $4C90 = 1 ($03, $08, $09, $0F,
    $1D, $27, $28, $2B) $48. `obj_step6` ($4DE8, $4DF6), its death's first step: type $01 on the
    street ($81) $48, off it (it becomes a falling type $02) $49; type $02 $49.
  - `obj_step4` ($5592, $55A0): his punch lands: $3F on the types of $55D6 = 1 (the thugs: $01,
    $02, $03, $08, $09, $0F, $1D, $27, $28, $2B), else $0B.
  - `obj_step3` ($4B2C): his shot on a type of $4C90 = 2 (the bike $05, $0C, $10-$14, $16,
    $21-$24, ED-209 $2C): $1D, which only keys off the YM2203's FM voice 2 (it cuts what plays
    there).
  - `obj_spawn` ($289A, FUN_5F7A): every tenth spawn of a $55D6 type ($FFB552 counts): $45.
  - `explosion_spawn` ($5466): $25. `solid_pickup` ($1A4CE): $0D. `solid_punch` ($1A626): $0B.
  - FUN_18B8A ($18BA0, from `player_ground`): his landing, $06. `player_st0` ($17CF0): the gun
    draw's second step, $4A. `player_st6`: $3E.
  - The bike: action 2 ($873A) $40; its jump (actions 4, 5, 6) $16. `obj_1e` ($A64E): the
    thrower's grenade, its first tick, $08. $8D6A: $2A (keys off FM voice 0); read as `obj_07` until
    2026-11-12, it lies in `obj_11` ($8D02), map 2's dropping bar, which the run reached.
  - ED-209 ($B9BC): a stomp when its frame becomes one of $BDBC's zeros (frames 1 and 5): $20.
    $B9DE, each tick of its fight: every 16 ticks ($FFB554 from its arrival) the step (count / 16)
    of a table chosen by the ENEMY bar's full cells ($FFB550, counted by `hud_enemy` $343A, the
    first cell full while any energy is left): 4-8 cells $BA4C (its words: $44 at step 1, $42 at
    4, $4E at 10), 3 none, 2 $BA5C, 1 $BA6C, 0 $BA8C ($43 at every step: the weaker, the more).
  - `shutter_open` ($2658; its request at $26E6, read as time_init's until 2026-11-13; time_init is
    $231E and sends nothing): $30 at the stage's start and each life; `shutter_close` ($2A1A) asks
    $30 too. `task_02`: after ED-209 leaves
    ($C0, $01) the voice $4C (131 frames later) and the jingle $3B (92 more).
- Played alone, $15, $17, $1D-$1F, $22, $2A and $2C only key an FM voice off (stops), and $02-$04
  nothing.

### The game's flow around the stage (2026-11-10; MAME, `tools/mamestart.lua`, the main program's text records)

Captured headless frame by frame (build/mame/startfx, endfx, overfx*, attract; frames from power-on,
the coin at 200 and the start at 260 unless said):

- **The attract** (no coin, about 4,400 frames a round): BEST PLAYERS with a red RoboCop (typed in,
  sound $2E a letter), PRIME DIRECTIVES typed (720-1040), the holster and the gun, a silhouette, the
  title screen (the logo, THE FUTURE OF LAW ENFORCEMENT, DATA EAST, (c) 1988 DATA EAST CORP., LICENSED
  FROM OCEAN SOFTWARE LTD., T.M. & (c) 1987 ORION PICTURES CORPORATION ALL RIGHTS RESERVED.: frames
  1440-1920), COMMAND typed in green (2000-2160), then a demo of the game (2240-4320).
- **The attract's sounds** (2026-11-11; MAME from power-on, no coin, every command the 68000 sends:
  build/mame/attractsnd; frames from power-on, the first round): $01 at 0, the tune $31 at 10 (a
  looping tune, not "no music" as noted before: 9 YM3812 voices and the YM2203's FM 1, its loop 768
  ticks of 17.4 ms after a 384-tick intro); the static's crackle $2E every 2 frames, 685-707 (TV
  noise between BEST PLAYERS and PRIME DIRECTIVES: black 682-684, grey-blue noise brightening
  688-708, black, the typing from 712) and 1883-2001 (the logo alone from 1876, its faces dark at
  1880-1882, then noisy; at 2002 a noise box behind it, black at 2006); the voice $41 at 774 (the
  directives' "1:"), $2F at 990 (their end; the cursor blinks till 1040), $4A 1089, $07 1307 and
  1324, $24 1332 (the film), $46 1664 (the title complete), $2F 2071 and 2135 (COMMAND.COM), $01 at
  2192 and the demo ($30 2216, $33 2279, its own sounds, $4A 3465 when RoboCop draws his gun). The
  next round: $01 and $31 at 4321. PRIME DIRECTIVES' part lasts 0-44 frames more in later rounds
  (774-990 in the first, 5085-5345 in the second). The tune's last note (a YM3812 key-on) is at frame 1327: it
  stops at the fire's $24 (1332) and the title, the logo and COMMAND.COM have no music (MAME's
  key-ons logged, build/mame/attwav). The mix: the voice $41 11.7 dB over the tune (RMS of frames
  780-980 against 300-680), $46 over silence.
- **The attract's film** (2026-11-11; MAME's frames 1030-1569 one by one, build/mame/attract3), between
  PRIME DIRECTIVES and the title: black at 1040; RoboCop's thigh and hand at rows 120-215, x 26-91,
  fading in a step every 2 frames (1045-1059); sound $4A at 1089; the thigh's panel opens a step a
  frame (1092-1108); the hand draws the gun up and out a step a frame (1119-1151); the fade out a step
  every 2 frames (1190-1246); black at 1248. The gun (x 126-255, 66 rows) rises 3 rows a frame from
  behind row 111 (1265-1289) to rows 38-103; its hammer moves at 1309; the shots: sounds $07 at 1307
  and 1324, $24 at 1332, the small flash 1310-1311, the big one 1312-1313, and so on to 1332 (the
  slide also moves a pixel or two every frame); black at 1333. The fire rises behind RoboCop's
  silhouette (rows 56-183, the silhouette black at rows 120-183) a step every 3 frames (its edge at
  rows 180, 168, 120, 72, 60, 57, 56: 1334-1352), then brightens a step every 3 frames to cream
  (1355-1370); its flames change every step (35-60 % of the pixels differ from any shift of the last
  step's: no rigid scroll). Black at 1383, one colour over the whole screen at 1390-1391, then the
  title's entrance.
- **The title's entrance** (2026-11-11, the same frames to 1709): its texts typed a cell a frame (spaces
  too) behind a cursor (a white bar, rows 5-6 of its cell, 7 pixels wide): T.M. from 1392, DATA EAST
  1394, (C)1988 DATA EAST CORP.(R) 1403 (its cursor on to cell 31 by 1429), LICENSED FROM 1430, OCEAN
  SOFTWARE LTD. 1443, T.M.&(C)1987 ORION PICTURES 1463, CORPORATION 1486, ALL RIGHTS RESERVED. 1497;
  THE FUTURE OF a cell every 3 frames from 1550 (its cursor from 1547), LAW ENFORCEMENT from 1592 to
  1634. The logo rises under the texts 4 rows a frame (its top at our line 208 at 1420, 48 at 1460,
  a frame's pause, 36 at 1464: the arcade's row 60), drawn first in a dull grey-green (its light
  faces only), then its dark faces in navy; at 1460 the background turns (230, 230, 230) with the
  logo in its colours, then fades every 4 frames through greys ((176, 176, 176) at 1500, (56, 56,
  56) at 1528) to black at 1544; the texts' black shadows stay black meanwhile.
- **The demo** (2026-11-11; the main program, MAME's attract frames, build/mame/attract): stage 1
  played from recorded inputs. `stage_setup` ($38A2) skips PLAYER 1 READY? in the demo (mode bit 1
  clear), points $FFB4B4 at `demo_inputs` ($372B8: longs of an input word, the held inputs in its
  high byte and the new presses in its low, then its ticks; 221 longs, 1,235 ticks) and sets $FFB538
  to $400. `read_inputs_demo` ($196C) puts the current word into $FF8DD0 each tick; `main_loop`
  counts $FFB538 down ($36BE): after 1,024 ticks sound $01 and the attract again at $1BC, with no
  closing (frame 4310 the game, 4320 black, 4330 BEST PLAYERS being typed). $30 at 2216, the
  shutter opening as at a game's start, stage 1's tune $33 at 2279. Through the demo the clock
  stays at 3:00 and the score at 00 (frames 2280-4310; `score_entry` $1D40 adds no points in the
  demo); INSERT COIN! blinks over the play field (red, green, blue). RoboCop walks from the start to
  ALAMO GUNS; he is hit at least once (his green flash at 4310). Every word's new presses are its
  held inputs less the last word's (checked over the 1,024 ticks).
- **The start:** sounds $01, $04, $C0, $01 (261-265), the intro story's tune $32 (271): four pictures
  with typed text, "Riot on the downtown main street!" (to 776), the tune stopped (702).
- **The intro story** (build/mame/introfx, every frame): black to 287; four scenes, each a picture
  sliding in 8 pixels a frame to rows 56-151, x 48 (from above, 160 wide, 288-306; from the right,
  112 wide, 388-413; from the left, 112 wide, 502-521; from below, 160 wide, 599-621), its text
  typed a character a frame, spaces too, behind a cursor (a white bar on rows 5-6 of its cell)
  from rows 152 on, column 6; 15 frames after the last character one frame of (230, 230, 230) over
  the whole screen (377, 485, 585, 701), then black (10, 16, 13, 11 frames). Then "Riot on the
  downtown" / "main street!" typed at rows 88 and 104 (713-746), the cursor blinking to 776. The
  texts: " In the year 1990," / "old Detroit has been" / "overtaken by crime."; " Cop killers are" /
  "running loose." / "Officer Murphy was" / "a victim."; " Murphy is now" / "into part man/" /
  "part machine," / "   ROBOCOP."; "      ROBOCOP" / "The ultimate crime" / "stopper!" /
  "Restore law and" / "order,if you can!". Their font is the text layer's: capitals at their ASCII
  codes, small letters from 90h ('a') on (l and I share a glyph); pens 1 (230, 230, 230), 3 (208, 208,
  208), 4 black. The tune $32 plays 271-702: the YM3812's voices 0-4 (an ostinato of 82 notes, a bass,
  two chord voices, two high notes) and the YM2203's FM channels 0 and 1 (an arpeggio of 41 notes
  each, one 0.11 s behind the other).
- **PLAYER 1 READY?** in green on black, 777-849, steady; black; $30 at 859 (`shutter_open`'s
  request at $26E6; the clock runs from the round's first tick, just before).
- **The shutter's opening**, 861-919, the whole 240 rows (play field and both HUD rows): every
  other row from the centre out (rows 119 - 2k above, 120 + 2k below), 4 a side the first frame and
  2 more each frame, to the edges at 889; one frame with none; then the rows in between (118 - 2k,
  121 + 2k) the same way, ending at 919. Stage 1's tune $33 at 922. No task runs during the opening
  (shutter_open is a loop of frame waits inside the round's second tick; corrected 2026-11-13: one
  tick runs before it, with the first spawns).
- **The stage's end** (control frames, build/mame/endfx): ED-209 gone and the music stopped ($C0,
  $01) at about 2777; from 2781 no control, he holsters his gun: state 0's scripted sequence
  ($FFB3CA bit 1, robo_script_table's $38, 15; $FFB240 is 0 through it, corrected 2026-11-14: not
  `player_st5`), the whole-body frames $38-$47 a step every 8 frames from 2784, each shown 8 frames
  exactly (fid2: build/m2/fid2/mame/hol, the arcade's render of each frame equal to MAME's picture
  pixel for pixel; $47 held from 2904; the holster's sound $4A at 2861); its voice $4C at 2909 and the jingle $3B at 3001 (`task_02`), STAGE CLEAR in
  green over the scene (row 15) with the jingle; the shutter's closing with $30 at 3331, the reverse: the in-between rows from the
  edges in, 2 a side a frame, to 3360 (rows 119 and 120 go with the last step), then the others,
  black at 3390. Then stage_text's "Good Job ROBOCOP!" / "BONUS 10000" / "Standby for next call." is
  typed (cut after "Good Jo" at 3396-3402 by the bot's attack press, which ends a text after its
  fifth character; corrected 2026-11-13), stage 2's intro text
  ("Disturbance in ...", 3412 on), PLAYER 1 READY? (3434-3507) and stage 2's opening (3518 on).
- **One life:** with the energy at 0 (energy zeroed every 60 frames from 860) RoboCop dies at 922
  (his $3E) and the game ends: $C0, $01, the continue tune $3C (955); the scene goes on with him
  lying for about 3.3 s; then over the scene, the HUD gone, CONTINUE? with a count from 9 (its colours
  cycling yellow and red), INSERT COIN, CANCEL PUSH SHOT&JUMP BUTTON; at the count's end (1766)
  $01 and the attract's BEST PLAYERS (1770 on). Attack and jump together (CANCEL) end it at once
  (a short fade, 1304). No GAME OVER is shown with one player.
- **The text records** (the main program, $3C290-$3C3F6): 0024h, the text layer's address (a word
  a cell, 32 a row: row = (address - 4000h) / 64, column its rest / 2; screen y = 8 row - 8), then a
  word a character, the palette in the high byte, the character (ASCII) in the low; FFFFh ends,
  FFFEh goes on below. GAME OVER (row 15, column 12), STAGE CLEAR (15, 11), PUSH START BUTTON!
  (21, 9), CONTINUE? (15, 12), INSERT COIN (21, 11), CANCEL / PUSH SHOT&JUMP BUTTON (24, 5; 25, 8),
  PLAYER 1 (14, 12) and READY? (16, 13), PLAYER 2: palette 0. The title's credits at $37C44-$37D76
  (palette 5). The intro story's texts are not stored this way (not found as ASCII words).
- **Palette 0's pens** (READY?'s pixels against the char ROM): 1 green (34, 195, 90), 3 its edge
  (0, 123, 34), 4 black (the shadow), 0 none.

### Maps 2-7, the bosses, the palettes and the tunes (2026-11-12)

Nine read-only reports of 2026-11-12 (workflow w1; build/archive/w1/, git-ignored) read maps 2-7's new
types, the bosses, the palettes and the tunes. Sources: REA where Ghidra has the function; MAME
0.289's 68000 disassembler where only the tables $480A, $5FFC and $942A reach the code (the seeds now
in analysis/main_68k.sym bring it into Ghidra's next session); the program's data; headless MAME runs
(each map walked or started near its end with the stage tap, read taps on the tasks, every sound
command with its PC). Energies read "record / Easy" where the DIP halves them (the captures and the
port use Easy). The port's side: docs/FULL_PORT_PLAN.md, section 8.

**Shared tables and rules.**
- `obj_type_table` ($480A) and `obj_draw_table` ($5FFC) hold 45 longs each: types $01-$2D.
- `obj_new` ($5C00) makes an object from registers: D0 type << 8 | variant, D1 +$1E << 8 | +$20, D2
  +$13 (palette) << 8 | +$17 (energy), D3 +$1A, D4 +$18 << 8 | +$28, D5 x, D6 y; then
  `energy_by_difficulty` ($5E18, which obj_spawn calls too).
- `energy_by_difficulty` scales +$17 by the DIP Difficulty ($30C004 bits 2-3) and `difficulty_class`
  ($5ED0 by type: 1 for $09, $1C, $1F; 2 for $0C, $10, $16, $22, $25, $2A, $2C, $2D; 3 for $13; 0 the
  others). $0C Normal (the factory's setting) changes nothing; $08 Easy halves classes 1 and 2 (an
  energy of 1 stays 1); $04 Hard: classes 0 and 1 x 1.5 (1 becomes 2); $00 Hardest: class 2 x 1.5,
  every other class x 2 (settled 2026-11-13: REA $5E18 and MAME on all four settings).
- The flags: +$27 bits 0, 1 or 3 make an object a target of his shots and punch (obj_step3 also needs
  its y at least the camera's), bit 1 makes it touch him (obj_step5), bit 2 gives it gravity and the
  ground probes (obj_after). +$29 is "drawn": obj_draw and obj_draw_at draw nothing while it is 0 (a
  $01 waiting on its first action $FF has it clear).
- The tables by type (data read): `touch_loss` $599C (his loss at its touch), $4D24 (1: its own touch
  costs it 1; $09 is skipped by the code), `punch_ok` $4CF6 (1: his fist reaches it),
  `touch_bounce` $585A (< 0 it bounces off at $58B6, > 0 he is knocked back, 0 both),
  `knock_dist` $596E, `sound_class` $4C90 (1 the death cry $48, 2 his shots on it sound $1D),
  `thug_class` $55D6 (1 the spawn voice, the punch's $3F), $4CC8 (0 for $14, $23, $24, $28 and $29:
  they stop his shots and never take damage), `armour_table` $4B74 (below), `death_scripts` $4FB8 (by
  type), `points_table` $1DBA (by score code: the type up to $1F, type + $30 from $20 on). The hit
  boxes $D334, the touch boxes $CCD0 and the frame sets $38194 are by type - 1, then by frame.
- `obj_margins` ($78EA: words x then y, by type x 4; data read): 128 for most types; $03 and $04 y
  64; $07, $0A, $0B, $14, $15, $16 512; $0C 256; $0D, $0E, $1E 64; $1D x 144; $1F, $22, $23, $24 y
  256; $25, $27, $28, $2A, $2C, $2D 3,840 (never removed in practice).
- **Armour** (`obj_step3` $4B36-$4B4C, REA, with the data at $4B74): types $11, $12, $13, $17, $18,
  $1A, $20 and $21 take damage from weapon 3 only among the shots; a weapon 0 or 1 shot is spent on
  them, and the first shot of weapons 0 to 2 that meets one ends the step for this tick ($4B4C bne $4B6C;
  with any other type the next shot is looked at, $4B68 beq $4A78): each such thing takes one shot a tick,
  the others of a burst fly on past it (MAME, 45 walks of round 5: 397 ticks with one $1D; the five with two
  or three have as many slabs or clamps there. Round 5 does so since step HW62; the closed rounds' banks
  spend every shot that meets one in the tick). Of these his punch reaches $11, $12 and $13 alone
  (`punch_ok` $4CF6, read by obj_step4 only; corrected 2026-12-18, JY1): the bar and the clamp lose 4 a
  punch (MAME: map 3's clamp 28 to 0, map 2's bar 8 to 4 to 0), the slab hops away (its own entry below).
  $17, $18, $1A, $20 and $21 never feel his
  fist, and his attack shoots beside them (MAME j4f: 3 punches with the magnet's box in his fist's and 5
  with the press's, never their +$31 bit 0, energy 1). The damage by weapon (`weapon_damage` $4B70): 1, 1, 4, 12.
  The shots of weapons 2 and 3 are not spent: each hits an object once (+$2A keeps the shot's index).
- **Whose a shot is that meets two things in one tick** (REA, step hw63s): the one's whose turn comes first. `task_19`'s
  loop ($4776) gives the objects their turns by their places in the table (30 of $48 bytes at $FF8FC8), upward, and
  `obj_spawn` ($2822) puts a new object into the first free place from the table's start; obj_step3 marks a shot of
  weapons 0 and 1 as spent ($4AFE) at the first object that it meets, and those after it pass it over. So the lower
  place has it, whoever stands in front. MAME, 60 walks of round 5: 14 such shots between somebody of the crowd and a
  slab or a clamp; 10 were the machine's (h19 1716: slab 4, man 6; n5n 2498: clamp 1, runner 5) and 4 the man's
  (h17 1345: man 16, slab 21; h30 805: men 5 and 8, slab 11; h39 2177: man 6, slab 8; h41 2689: man 9, slab 11).
- **One facing in the arcade.** Every type's frames are stored once; +$14 mirrors a whole frame
  against each piece's own flip bit (obj_draw, obj_draw_at). Each left picture is the exact mirror of
  the right one about the object's x (pixel p to 1 - p): checked on all 35 types with frame sets, the
  guns, the bike, the wheels, the explosions and ED-209's parts. Never mirrored: $0C, $11, $12, $15,
  $16, $17, $18, $1A, $1B, $1C (its draw ignores +$14), $21 and the lifts.
- **The draw lists** (+$28; "Sprite priority" above; corrected 2026-11-13: this entry had the order
  reversed): from back to front the solids' $FFAF16, lists 1, 2, 3 and 5, the lifts' $FFB61E,
  RoboCop, the projectiles' $FFAB52, his shots' $FFB14A, list 4. List 4 is in front of every sprite;
  RoboCop is in front of lists 1, 2, 3 and 5.
- **Projectiles** (proj_spawn: speed x $70D2's unit; damage the HuC6280's $2335; sound $70C8):

  | Type | Who | Speed | His loss | Sound |
  |---|---|---|---|---|
  | 1 | the pistols ($01, $02, $03, $27) | 22 | 2 | $0F |
  | 2 | the submachine guns ($01, $02, $08) | 22 | 2 | $10 |
  | 3 | the sniper $0F | 64 (12 px a tick across) | 30 | $0A |
  | 4 | $1C's bomb (bomb_tick $12886, its own arc) | | 1 (proj_hit_robo) | $14 at its launch, $25 |
  | 5 | ED-209's and the van's shells (22), $1F's (16: 3 px a tick across, 4 down) | 16, 22 | 4 | $28 |
  | 6 | the flamethrower (+$1E 6, maps 5 and 7) | | 10 | $11 |
  | 7 | the robots' lobs ($2D, $25) | 24 | 6 | $14 |
  | 8 | $2D's cannon | 64 | 10 | $0A |

- **RoboCop's state 3** (`player_st3` $17DF4 with $17F56 and $17FA8, REA): the struggle while the
  claws ($24) or the clamps ($13) hold him ($FFB3C6 bit 1). Attack presses are counted in windows of
  32 ticks; a window needs $17FA0[difficulty] presses (6, 4 on Easy, 8, 10); three windows won free
  him ($FFB3C6 bit 5); a window lost with none won costs 4 energy (his green flash) or his life.
  $FFB3C8 overrides his x move (player_move_by): the clamps push him to their middle, the claws hold
  him under the arm.
- **Weapons 2 and 3.** Map 2's crate type 7 at (816, 463) becomes solid type 1 (cell $163, palette
  7; `solid_frames` $1B16A: a word of tall-cell bits, a palette word, then (code, dy, dx) until FFFF).
  Touched, it gives weapon 2 with 30 rounds ($30, BCD; not 48: corrected 2026-11-13), score code $2A
  (500 points) and sound $0D; untouched it
  waits 320 ticks, then blinks 192. Weapon 2: a shot a press, at most 1 on screen ($185E2[2]), speed 8
  ($1123A), damage 4, sound $09; the shot a triple bullet ($15C + $15D across, 32 x 16; $156-$157
  up, 16 x 32; $158-$15B diagonal, 32 x 32; palette 4). Weapon 3: $0F's drop (solid type 5, $15 = 15
  shots; corrected 2026-11-13), damage
  12, sound $0A; MAME showed its HUD counter 12, 11, 9 after the pickup in map 4.
  Weapon 3's shots have their own handler (`shot_w3` $114E2, MAME's disassembler, F7a): a shot growing over frames
  0-5 (kept at 5), freed at 288 px from the camera, and no ground test: unlike weapons 0 and 1, it is never spent on
  $81 (shot_fly's ground stop is not run for it).
  - (F7c, REA) Its frame steps on even ages ($113B0 with D6 5, D7 5: frame 0 at age 1, 1 at 2-3, ... 5 from 10). Its
    frames (shot_frames_w3 $1590E by direction) are 48 x 48 grids of nine cells in palette 4: frame 0 a comet of
    14-31 x 16-31 px, then a white-hot ball growing to 46 x 48 (frames 3-5 shared by every direction of a half).
  - Its box is (0, 0, 24, 24) for every direction and frame ($CB0E[3] = $CC86 -> $CCC6).
  - It breaks crates and drums: `shot_w3_solids` $3318, once a tick while it flies, marks the first solid in
    use, not yet hit, of a type $33B4 lists (6-12) whose box meets its own (+$14 bit 0, the solid's hit).
    `solid_punch` ($1A59C) then breaks it without a count, a flash or $0B: +0 bit 5 and the score. (NF1, REA;
    the solid's own box in that test not read.)
  - **A slip that pays points** (NF1, REA and MAME's run n5b3): `solid_punch` does so in every tick while +$14
    bit 0 stands, and only `solid_draw` ($19FAE) ends it, which returns early for a solid outside x camera - 16
    to + 272 (and y the same). The shot reaches farther (288, its box 24), so a crate struck past the view's
    edge pays its points every tick until the view comes to it: two crates $B at x 1344, 281 px from the view's
    left edge, 400 a tick for 85 ticks.
  - shot_offscreen ($11376): kept while camera < x < camera + D6 and the same for y (D6 304 for shot_fly, 288 here);
    the screen's x is x - camera - 16, so weapon 0's shots go 32 px past the right edge, weapon 3's 16.

**The map handlers, the ends and the tunes.**
- `task_02` ($93D6) runs its map's state handler from `t02_maps` ($942A: longs by map, maps 0-1 $944A,
  then $946A to $950A), 8 handlers by $FFB235. State 0's boss point (the camera's x unless said) and
  spawner:

  | Map | State 0 | Boss point | The boss's spawner |
  |---|---|---|---|
  | 1 | $952A | $600 (the gun drawn at $34F) | $B99A, ED-209 |
  | 2 | $95EE | $500, no left | $9FDA, the van |
  | 3 | $9660 | $600, no left | $A518 |
  | 4 | $96F6 | $700, all locks | $B3CA |
  | 5 | $977A | $600 | $C22A |
  | 6 | $980E | y $100 and x $180 or more, all locks | $C1E8 |
  | 7 | $98B8 | $200, all locks | none: $27 spawns $25 |

- At its boss point a handler sets $FFB3D1. `task_01` ($2B88), the same for every map, fades the tune
  ($FFB3CE from $C0 by 2 every 2 ticks, sending $C2-$DE, then $03), waits 30 ticks ($C0 at 8 left),
  sends $38 and sets $FFB3CD = 3; the handler then spawns its boss ($FFB3CD 4): about 63 ticks in
  all.
- The end: when the boss's energy is 0 (maps 1, 3, 5) or no boss is left (maps 4, 6; `boss_pair_bar`
  $9BF6 shows the stronger one's ENEMY bar and returns 1 while either lives), $FF8FB9 bit 0 is
  cleared (no more fire), $2940 clears the projectiles and $5EFE the objects whose $5F4C[type] is 1.
  Once no $0E is left, `stage_clear_go` ($99E6) stops the clock, sets $FFB235 = 1 and sends $C0, then
  $01 (delays $2CA4).
- The end states: 1 $9A12 the holster ($FFB3CA |= 2), 2 $9A22 the voice $4C then 45 ticks, 3 $9A50
  text $D (STAGE CLEAR) and the jingle $3B then 160 ticks, 4 $9A86, 5 $9AA6 the shutter ($1AB20), 6
  $9ABE, 7 $9AC6. Map 4's: $9AC8, $9AD0 ($4C at once, 45 ticks), $9AEE, $9B24 (at its timer's 1 the
  text off and `end4_spawn29` $9D3C, then task_09's arrest), $9B4C, $9B6C, $9AC6. Map 7's: $9A12,
  $9A22, $9B84 (45 ticks, no jingle), $9B9C (task_09's rescue), $9B5C, $9B6C, $9AC6, then the ending.
- `task_09` ($C7E0) clears the joystick during the end and runs its map's special from $C806: map 4
  $C828 (RoboCop driven to $29; within 8 px $FFB3C6 |= $40 and the next state), map 7 $C894 (driven
  to $28; within 48 px the next state).
  - (F7e, REA `end4_arrest` $C828) it acts while the end runs ($FFB235), bit 6 is clear, $29 lives ($FFB758) and its
    action (+$18) is 2 (it stopped within 48 px): within 8 px of it bit 6 and the next state, else the joystick word
    $FF8DD0 = $0400 when $29 is left of him, $0800 when right.
- (F7e, REA $5F4C) the objects a boss's end removes ($5EFE, $5F4C[type] 1) are $1F and $27 only ($13 and $25 are 2):
  the motorcycle $05 and the thugs stay and run on through the end states.
- `boss_voices` ($B9DE) plays a voice every 16 ticks by the lit ENEMY cells ($BA28's tables) in maps
  1, 5, 6 and 7: MAME heard $44 and $42 in map 5; $44, $42 and $4E in map 6; $43, $44 and $42 in map
  7.
- **The tunes** (`move.b #$3x,$FF8DD5`, REA's byte search: 90 sites). `stage_tune` ($3AEA) sends, by
  its steps $FF9D08, $30 (shutter_open's), then $38 when $FFB3CD is not 0, else
  stage_tune_table[map] ($3BC4: $33, $35, $33, $35, $33, $35, $37 for maps 1-7); none in the bonus
  mode; step 0 asks the gun's draw in every map but 1 and step 2 waits for its end (corrected
  2026-11-13); player_restart clears the steps ($3E1E). $39 is map 7's, once $25 and its
  explosions are gone ($99B4); $3A the bonus round's, once at its start (`bonus_tune` $12DAE in
  `bonus_run` $12B2E, then 56 frames); $31 the attract's ($23A) and type $29's first tick ($9C90); $32
  the first round's (`stage_setup`, $3902); $33 the ending's ($1C5D8); $3B the clear's jingle ($9A76,
  $9B14); $3C the continue's ($37D6); $3D at $1DC04 (in $1DBF6). $34 and $36 appear as no immediate
  value.
- **The intro texts** (`intro_text` $1A6E8, REA): the table $1B462 by the map $FFB218 (entry 0 in the
  bonus mode, $FF8000 bit 4): a line count, then per line a text-layer offset and characters in each
  word's high byte (palette 5) until $FFFF, typed a character a frame behind a blinking cursor, then
  32 frames; an attack press after the fifth character ends it. Entries 1-7 are maps 1-7: map 3's is
  "Narcotics factory is / discovered. / Uphold the law.", map 4's "Gangsters / in junk yard. / Mop
  them up, ROBOCOP." (MAME's pictures agree: map 3 a factory, map 4 a junk yard).
- **The texts between the rounds** (b6g, 2026-11-17; REA: `main_loop` $3762-$379C, `stage_text` $1A7E4,
  `intro_text` $1A6E8; MAME every frame, build/m2/f5/b6g/mame/clear1, tools/mamerefute.lua's scene clear with
  REFUTE_FRAMESNAP=1) (V):
  - After a map's clear (maps 1-6): `shutter_close`, the palettes off and the text layer's on again, then
    `stage_text`, then `stage_award` (the points into the score, no sound), the round + 1, `next_round`,
    `round_carry` (sound $01, the palettes off), `stage_setup` with the next round's `intro_text`, then PLAYER 1
    READY?.
  - `stage_text`'s records ($1B7D8 by map; 7-9 the bonus round's ratings): a line count, then by line its
    text-layer offset, a type and its words to FFFFh: type 2 a cell a character (palette 5, the code in the
    high byte), type 1 BONUS's tall digits (palette 3, each word a tile over the tile + 1 below: digit d is
    $AC + 2d), type 0 2 x 2 cells (no record uses it). Map 1: "Good Job ROBOCOP!" (row 12, column 6), BONUS
    (14, 13), "10000" (14, 20), "Standby for next call." (17, 6); map 2: "ROBOCOP upholds the law." (8),
    "Order is maintained." (10), BONUS (12, 13), "20000" (12, 20), "Standby for next call." (15); map 3: "A
    heavy" (10), "blow for criminals." (12), BONUS (14, 13), "40000" (14, 19), "Standby for next" (17), "call."
    (19); map 4: "Super! Robocop!" (10), BONUS, "30000" (12), "Protect the innocent." (15); map 5: "Well done.
    ROBOCOP!", BONUS, "50000", "You are a Bad Dude."; map 6: "You've saved OMNI.", BONUS, "60000", "Watch out.
    ROBOCOP!" (the same rows as map 4's).
  - Both type a character a frame (`wait_vbl1`), spaces too; the cursor (tile $8B, palette 5: pen 1 on rows
    5-6) goes into the next cell (BONUS's digits: the lower row's) whenever bit 1 of $FF800A (the count of
    frame waits) is set, so 2 frames on, 2 off, the phase whatever the count holds; a line's end clears the
    cell after it and the next, and the next line starts in the same frame; after the last line the cursor
    blinks 32 frames. An attack press ends a text after its fifth character (a 2 x 2 text after its ninth), or
    at once during the 32 frames.
  - Palette 5's pens: 1 (230, 230, 230), 3 (208, 208, 208), 4 and 0 black; palette 3's: 6 (230, 17, 56), 4
    (1, 1, 1).
  - The frames (MAME, map 1 to map 2; map 2 to the bonus round): $30 and the closing at 5439 (10314), black
    from 5502 (10377), the first character 6 frames later at 5508 (10383), the last at 5556 (10458), the cursor
    5557-5588 (10459-10490), the text shown to 5589 (10491), $01 at 5588 (10490), black from 5590 (10492); the
    intro's first character 13 frames later at 5603 (the bonus round's 10 frames later, 10502), its last at
    5648, the cursor to 5680, PLAYER 1 READY? at 5681 (no frame between), 73 frames; the score + 10,000 (+
    20,000) when the clear's text ends.

**The palettes.**
- `pal_load` ($116C, in the VBL) serves the request word $FF8DCA, a nibble a layer (text, sprites,
  tiles1, tiles2): nibble n copies set n (128 longs; the pointer tables $160C, $1610, $1648, $1680,
  ext $16AC, $16B0, $16E8, $1720); 15 zeroes the layer (`pal_zero` $174C). `pal_request` ($1AE8, 19
  callers) writes the word and waits until it is served.
- A stage asks `stage_palettes` ($278C) by map: $1111, $2221, $F331, $1441, $5551, $F661, $1771 ($F511
  an 8th). The sprite set is the map's number; maps 3 and 6 zero the back layer's palette. Sprite sets
  1-7 ($202A8, $206A8, $208A8, $20AA8, $20CA8, $20EA8, $210A8) equal MAME's dumps byte for byte.
- Sprite palettes 0, 7-12 and 15 are the same in all seven sets; 4 and 6 differ in one pen. 1 differs
  in maps 2-6 (map 7's is map 1's: ED-209 and its kin, $15, $16, $22-$24), 2 in maps 3-7 ($14, $1B,
  $22, $27), 3 in map 3 (black; the bike's), 5 in map 7 (the car's; $28), 13 in maps 3-7 ($0B), 14 in
  maps 3-7 ($0A, $1A).
- obj_spawn copies the record's byte 12 to +$13 ($2870); obj_draw ($7BBC-$7BE4) gives a piece palette
  15 while +$2B (hit), else its own, but the object's +$13 when its own is 15. Palette-15 pieces: $01,
  $02 (their guns 10, the flamethrower 12), $2B and $04. Fixed: $03 8; $1D 12; $08 10 and 12; $09 11;
  $11 12; $0A 0 and 14; $0B 13; $0F 7 and 11; $17 12; $18 4; $1F 0; $05 3 and 10; $06 3; $0E 4
  (explosion_spawn sets +$13 = 4).
- Palette 8 against 10: pens 1-4 (skin) a step lighter; 5-8 slate grey (10: olive fatigues); 9-12 rust
  orange (10: navy-grey boots and belts); 13 beige (10: red). Palette 8 is on $01 v2 in maps 3-6, one
  $01 v1 in map 7 and four $02 in map 2; most $01 and $02 records carry 10. $05 draws the same pixels
  with +$13 0 (map 1) and 8 (map 2).
- `FUN_9D76` (called at $394E) asks $0001, $000F, then $0EE1 (sprite set 14, tiles1 set 14).

**The police car** is in maps 1-5 only: type $19 v1, the first record of maps 1, 2, 3 and 5 and the
second of map 4 ($DB28, $DFD8, $E650, $F178, $F748), at x 295 on the start floor (y 479, 479, 991,
735, 479), just left of RoboCop's start; maps 6 and 7 have none. obj_19 ($9004) sets +$29 and +$18 to
1 at its first tick, then +$1C counts 3 to 0 and +$12 steps 1-4 (4 ticks a frame), the same in every
map. Its pieces carry palettes 5 (the body, cells $4CE-$4D8) and 4 (the light: $4DA, $4DB, $4DC,
$4DB), the same in maps 1-5; the record's +$13 (8) does not matter.

**Map 5's crowd and the arcade's pace** (MAME, the walks of 2026-11-12):
- In map 5 the object table reaches 30 of 30: up to 26 live targets (+$27 & $B, not dying) and 18 in
  view (frame 1700: 11 $08, 4 $1F, 2 $1D, a grenade); projectiles 20 of 20. At once (alive / in
  view): $08 17 / 11, $02 11 / 9, $1F 5 / 4, the street types 7 in view, $17 3, $1C 2.
- With a pilot (OM1, 2026-12-22, twelve runs): up to 21 people alive, 16 of them in the window; $08 11 at once, $02 10,
  $1F 4; the 20 projectiles all out in 472 ticks, up to 5 grenades beside them.
- task_19, task_17, task_07 and task_08 (read taps on their first words) run once every 3-4 frames
  from map 5's frame 600 to 3300 (25-30 objects, 12-20 projectiles), against 2 before and after, while
  $FF800A and sprites_build keep their pace: the logic runs at about 14-19 ticks a second in map 5's
  busiest part. Map 7: 2.1-2.7 frames at 21-25 objects; map 6: 2.0.
- Maps 6 and 7: $1C up to 8 and 6 alive (6 and 4 in view), its bombs up to 5 and 6 at once; $1F up to
  7 and 14 alive, type-5 shells up to 9 and 15 at once.

**The spawn records' other fields** (the port's spawnlist.py keeps 14 of the 24 bytes): +$18, the
first action: 225 for $02, 255 for $01 in maps 2, 3, 5, 6 and 7; +$1A, a word: 32, 64, 96, 128 or 160
for those $01 (their wait), 16 for $21 in map 4 (its drop's ticks); +$28 1-5, the draw list. A $03
increments $FF9838 into its +$26 and a $04 takes the current $FF9838: each woman belongs to the $03
spawned just before her, under one trigger (obj_spawn, REA).

**Map 2's types.**
- **$03, the hostage taker** (`obj_03` $8002; maps 2-4):
  - a script ($832A) of (action, ticks) pairs by +$2E, the actions at $830A: 1 walk in ($8088: 1.5 px
    a tick to RoboCop's side, frames 1-3 every 4 ticks, until within 88 px of him or a wall; sound
    $4D once when he first comes into view, +$38 then counting to 26); 2 hide ($815E: frame 4,
    still); 3 fire ($8282: one projectile of type +$1E, 1 in both records); 4 show himself ($829C:
    frame 5, leaning out, +$27 7: shootable); 5 recoil ($82DE: the frame + 2); 6 again ($82F8); 7 back
    off ($81A0: 3 px a tick away, frames 1-3 every 3 ticks, until 32 px from where he began or a
    wall); 8 walk away ($8210: 3 px a tick until outside [camera - 32, camera + 288) or a wall).
    Within 80 px of RoboCop, hide and show end at once and skip two pairs;
  - the script: (1, FF), (4, 4) (3, 2) (5, 12) three times, (7, FF), (2, 4) (3, 2) (5, 12), (8, FF),
    (6, 0);
  - +$27 is 4 (not shootable) but from action 4 through the fire and recoil that follow (63 ticks
    for the three shows; corrected 2026-11-13); once his $04 is gone (`obj_find_pair` $84C6, by
    +$26) +$3A = 1 and +$27 = 7 for good;
  - energy 4 (Easy too), 800 points; his touch: RoboCop -3, he -1 and bounces off at 8.0,
    knock-back 8; the death script
    $5080: (8, 5) (9, 16); the hop 3.0 / -10.0; the cry $48, the punch's $3F; margins x 128, y 64;
    boxes (0, -26, 8, 26), frames 5 and 7 (8, -24, 8, 24) and the gun arm (-32, -42, 10, 6);
  - pictures (draw_big, his own palette 8): 9 frames, 7 distinct (1, 2 and 4 alike), 6,482 opaque px;
    48 x 64 standing, 64 x 48 crouched, 64 x 16 dead;
  - MAME (map 2's first pair, log frames 3725-3869): he walks in at -1.5, shows himself at 3757 with
    her bubble on, is shot 4 to 0 by 3789; she runs off at 5 px a tick; his hop 479, 425, 479, then
    frame 9. She is drawn in front of him.
- **$04, the hostage** (`obj_04` $834A; maps 2-4):
  - first tick: action 1, frame 5. Held: with her taker gone or dying she is freed; else +$43 steps
    0-15 (`obj_04_blink` $8526); while his +$27 has bit 0 (shown) +$38 = 1 (the HELP bubble) and +$27
    0; else +$38 0 and +$27 3 (shootable) once his +$38 is 25 or more. She struggles (frames 5-6, 16
    ticks each) and copies his x, y and speeds every tick;
  - freed (`obj_04_free` $83F0): sound $4F, RoboCop's energy + 6 (`player_energy_add` $3244, up to
    his maximum), score code $41 (1,000 points), +$27 0, vx 5.0 to his side, frames 1-3 every 2 ticks
    (corrected 2026-11-13), removed outside [camera - 16, camera + 272) (frame 4 never shown);
  - energy 4; shot, 0 points, her own cry $47 (and every hit on her costs RoboCop 3, her death 1,000
    points, a shake and his state 2: "Map 2's truth" below), the death script $5086: (7, 5) (8, 5)
    (9, 5) (10, 16); no hop; her touch: -1 (4 with the 3 her own loss costs him), knock-back 8; boxes
    (0, -23, 8, 23);
  - `draw_04` ($854A): her frame (7 while +$2B); while +$38, +$43 < 14 and she is alive, the bubble
    `hostage_bubble` ($3A3BA: 48 x 32, palette 4) at her place through obj_draw_at with +$28 4 (in
    front of every sprite: corrected 2026-11-13). She is held with +$14 0, so "Help!" never shows
    mirrored;
  - pictures: palette-15 pieces (her dress: 9 and 10 in map 2, 12 in map 3, 8 in map 4); 9 frames in
    use, 3,147 opaque px.
- **$09, the chainsaw thug** (`obj_09` $11F14; maps 2-4 and the van):
  - each tick +$1C + 1, then the state by +$38 (`obj_09_states` $11F42); dying, the handler does
    nothing (state 7 is never entered: corrected 2026-11-13);
  - 0 ($11F62 into $11B96, $0F's set-up, then frame 1): +$27 7, +$29 1, facing RoboCop (`obj_sides`
    $11BDA), its direction 12 or 4 ($11BD2); 1 ($11FB0) walks in at 3 px a tick in $11322's 16
    directions, a wall reversing it, until 16 <= |x - camera| < 240; 2 ($11F6E) 10 ticks still, turned
    to him; 3 ($122DE) the leap: vy -18, frame 19, x 5.44 px a tick, a wall stopping it; 80 px above
    the take-off +$27 3 and its own gravity of 1 px a tick (7 at most; the rise's step of 13 is
    skipped at the hand-over: peak 158 px, 43 ticks); landed, state 4; 4 ($12028) walks to him at 3
    px a tick, turned to him only with |dy| >= 56 and |dx| >= 192, until |dy| < 56 and 38 <= |dx| <
    42; 5 ($12176) the attack: turned to him, the next of `obj_09_attack_frames`' 16 ($12222: 11, 12,
    9, 10, 9, 10, 9, 10, 11, 12, 14, 13, 14, 13, 14, 13) every 2 ticks, sound $13 on every tick frame
    11 shows, two loops (63 or 64 ticks); 6 ($12242) walks away backwards (still facing him) at 3 px
    a tick: at the view's edge state 2 (another leap), at a wall state 4 (corrected 2026-11-13);
  - the walk's frames every 2 ticks from $12124 (1, 2, 1, 3, 4, 3, 5, 6, 5, 7, 8, 7); the facing is the
    direction's bit 3;
  - energy 8 / 4, 600 points; his touch costs RoboCop 8 (no knock-back, no bounce), and him nothing
    (obj_step5 skips type $09's own loss: corrected 2026-11-13); the
    death script $509C: (15, 5) (16, 5) (17, 5) (18, 16); the hop 3.0 / -10.0; the cry $48. Boxes,
    hit and touch alike: the body (0, -24, 8, 24) and the saw by frame, up to 48 px ahead (frames
    11-12);
  - pictures: 19 frames, palette 11 (its own), 14,268 opaque px: the walk 58 x 48, the saw overhead 32
    x 96, thrust 64 x 48, low 55 x 61, the leap 52 x 84;
  - MAME: spawned left of the view, straight into state 2; the leap rises 158 px and crosses 233.8 px
    in 43 ticks, over RoboCop (the tick-by-tick run of 2026-11-13; the first log sampled every second
    tick).
- **$0A, $0B and $15, scenery** (`obj_scenery` $8C88: +$29 1, nothing else; no ground):
  - `draw_scenery` ($8C90, types $0A and $0B) draws only within [camera - 128, camera + 384) both
    ways; the frame is the variant & $7F, and bit 7 mirrors (+$14 1); list 4: in front of every
    sprite (corrected 2026-11-13);
  - $0A's frames (palette 14; frame 7 palette 0): 1 a landing with stairs down (96 x 96); 2 a broken
    railing piece (32 x 32) and 3 a hanging one (48 x 64), map 2's three records; 4-6 stair flights
    (160 x 144, 176 x 160, 96 x 112: map 3; v133 is v5 mirrored); 7 a grey metal stair (112 x 96: map
    5, v7 and v135);
  - $0B: 8 rubble frames, 16 px tall, 16-64 px wide, palette 13 (map 2);
  - $15 (draw_big): one 192 x 48 frame, a brown girder rail on legs (palette 1), at x 1600-1791, y
    432-479 on map 3's roof; its record's +$28 is 1: list 1, behind RoboCop and, with most enemies in later slots,
    behind them too (corrected 2026-12-19, NF1: "green" and "in front of RoboCop" before; MAME: 342 pictures with him
    over it, none under).
- **$11, the dropping bar** (`obj_11` $8D02; maps 2, 3, 6, 7):
  - first tick: action 1, frame 1. Action 1: when |x - his x| < 64 and |y + 40 - his y| < 48, sound
    $2A (an FM key-off) and action 2: the frame + 1 every 2 ticks to 6 (v1, 96 px) or 5, then action 3
    and +$27 8 (a target);
  - energy 8 (class 0), armoured, 400 points; a shot resting just short of it sounds $1D (one inside
    its ground box ends silently), the punch $0B; the death script
    $50B4: one explosion ($0E at (x, y + 24)); no touch damage; margins 128;
  - his weapons at it (MAME, NF1, run n5b3): 0 and 1 stop at it, 2 flies through it and does it no harm, 3 takes
    the 8 at once and flies on;
  - a ground: ground_probe's object pass ($20FC to $21BC) gives $281 in its frame's box, a wall and a
    floor for RoboCop;
  - pictures: 16 px wide, 16-112 tall (cell $3FE repeated, $3FF its foot; palette 12), its top at y -
    55: it grows down. On the 16-px grid in maps 2, 6 and 7; map 3's (1255, 472) is 1 px off;
  - MAME (map 2): at (791, 439), dropped with RoboCop at x 728 (63 px), a target 10 ticks after the
    trigger (corrected 2026-11-13); RoboCop
    stopped at x 770 while its energy went 8, 4, 0; then the explosion at (791, 463).
- **$0C, the van** (`obj_0c` $1D394, `draw_0c` $9E42; `van_spawn` $9FDA from map 2's state 0):
  - the spawn: $0C v1 at (1616, 735) (+$1E 5, palette 1, energy 12 / 6, +$28 2) and two $01 v5 at
    (1576, 655) and (1600, 655) on its roof (palette 10, +$28 3; the first +$1E 2, the second +$1E 1,
    a pistol: corrected 2026-11-13; pointers $FFB758, $FFB75C);
  - each tick: speeds cleared and the ENEMY bar. Once (`obj_0c_init` $1D3EC): $FFB3CC 1, its rocking
    point +$3C = x - 72, +$40 -12.0, the gun's countdown $FFB76C 96. The drive (`obj_0c_drive`
    $1D450): while x >= +$3C, +$40 = -10.0; +$40 += 0.1875 a tick; vx = +$40 within 2.0 either way: it
    comes in at 2 px a tick and rocks to about x0 - 170 and back (now and then the sign flips,
    $1D534). At the countdown's borrow, obj_muzzle and proj_spawn of type 5 (ED-209's shells, sound
    $28): at its 97th tick, then every 81 ticks (corrected 2026-11-13); $FFB76D animates the window
    gunman and his flash;
  - at energy 0 (`obj_0c_down` $1D698, the tick after: cleared, it never dies; no longer hit nor
    touched from there): smoke, a roll at vx -1.0; at x <= camera + 160 it stops: sounds $19 and $1A
    in that one tick, the door (`obj_0c_stop` $1D58A); 8 ticks later open; then, 40 ticks after the
    stop and every 33 ticks (corrected 2026-11-13), `van_unload_one` ($9F16) lets out the next of
    `van_passengers` ($9F5A, 8 records of 16 bytes) at (x + 40, y - 24) with +$23 bits 1-2: $01 v1
    (palette 10), $01 v2 (8), $09, $01 v4 (12), $09, $1D, $01 v4 (12), $01 v2 (8). $FFB76F counts
    them;
  - the riders (`obj_0c_riders` $1D6F0) take its speeds while alive (+$27 3, +$29 1, +$23 bit 0;
    obj_01 restores them);
  - boxes: hit only at the window gunman ($D59E: (-52, -64, 4, 16)); touch the whole van ($CF3A: (0,
    -42, 80, 42)): RoboCop -1, knocked back 48, the van -1 too. 1,000 points; shots on it sound $1D,
    the punch $0B; margins 256;
  - pictures (its own tables, not $38194): the body 160 x 80 (9,870 px, palette 1, +$28 3), two
    wheels of 32 x 32, 86 px apart (2 frames, palette 2), the window gunman 48 x 32 (palette 10), his
    flash 16 x 16, the back
    door 16 x 64 and 32 x 64 (+$28 1), the smoke 100 x 88 (4 frames, three clouds, palette 4). It
    always faces left;
  - the map's end: all 8 out ($FFB76F = 8) and no object with +$23 bit 1 left (`obj_count_b23` $9BCA):
    the clock stops, $2940, $5EFE, then $99E6.
- **$01's variants** (`obj_01` $60B2, REA):
  - first action $FF: while +$18 = $FF it waits +$1B ticks, invisible (+$29 0); +$1B comes from the
    record's +$1A word (map 2's groups 0, 32, 64, 96: one every 32 ticks at one spot). Then +$18 = $FE
    plays `obj_01_intro` ($61E2: (13, 4) (14, 4) (15, 4) (16, 4), 5 ticks each: a thug stepping out
    of a doorway, revealed from the feet up; +$29 1, +$27 0), then the variant's script from its
    start. MAME (map 2, log frames 3705-3741):
    (527, 335), frames 13 to 16;
  - v2 ($6586): (1, FF) (7, 8) (4, 12) (9, FF): four pairs (action 9 never ends: the bytes after it
    are v3's and v4's scripts; corrected 2026-11-13); action 7 kneels (frame 5, stopped, facing him);
  - v5 ($65A0): (5, 16) (4, 12) (8); with +$23 bit 0 it keeps its carrier's speeds and +$27 3 (the
    van's riders, map 3's crane operator);
  - +$1E 6, the flamethrower (maps 5 and 7): obj_01_fire fires bursts only for +$1E 2, any other value
    one projectile of type +$1E: type 6, sound $11; its frames by age ($3893E[6] to $389AA); its
    muzzle $6BB6[5] to $6EAE.
- **$1D v2**: the script $A874 = (2, 48) (3, 1): it throws every 50 ticks where it stands; +$27 3 (no
  gravity), +$28 5 (map 2's at (1407, 591); map 4's boss riders).

**Maps 3 and 4's types.**
- **$08, the jet-pack trooper** (`obj_08` $11564, states by +$38 at $11582; map 4: 3 at y 575, map 5:
  26 at y 335 in groups of 2-4, often placed behind the camera; +$1E 2, palette 10):
  - 0 ($1158E): +$18 bit 1 when it is right of RoboCop, +$27 3 (shot, no gravity), +$29 1;
  - 1 ($115B6) flying: each tick his direction in 16 steps (`dir16_up` $11A46) gives its frame ($1163E
    by variant: 1 straight below, 2 diagonal, 3 across; 2 forced when he is 64 px or more below) and
    its facing ($1168A: left for directions 9-15); then the variant's move: a path word by +$3B
    ($11730 when it starts left of him, $11748 right; v0/v1 `4 FF 4 FF 4 FF 4 FF 12 FF 12 FF`, v2 `4
    FF FF FF 0 FF 4 FF 12 FF 12 FF`), a direction at $11322[dir] x $11760[variant] (2.625 px a tick
    for v0/v1, 3.0 for v2, level), or FF: a stop, state 2 with +$1A 64. A flight ends within 2 px of
    its distance to him ($11A16: 112, 64, 56, 88, 112, 112; v2 $11A2E): it closes in, passes over him
    and backs off. v2's flight 2 is a swoop (8 directions every 4 ticks, $11916 or $1192E), its flight
    4 a climb back to its saved height;
  - 2 ($11AEE) firing: a shot every 4 ticks, 4 shots, then the rest of the 64 ticks; then state 1 with
    +$3B + 1;
  - its shots (obj_muzzle by frame: (0, -8) down, (18, -15) diagonal, (20, -29) across; speed 22):
    projectile type 2, sound $10;
  - energy 2, 500 points; killed, the script $5098 (one explosion, then gone; no hop) and the cry $48;
    its touch: RoboCop -1, itself -1 of its 2, so it dies of its second (corrected 2026-12-18, JY1:
    MAME j4h 1363 and 1455, j4d2 736 and 761); his punch kills it (j4h 1412); no knock-back; the thugs'
    boxes ($D3E8, $CD84). Its y changes only in v2's swoop and climb;
  - pictures (`obj_draw_armed`, its gun record kind 2): 3 frames, 30-36 x 48 (887, 923, 804 px),
    palettes 10 and 12, 9-11 colours on a 16-px line;
  - MAME (map 4): the three fly in at the view's top (y 575, display lines 15-63), keep a formation,
    stop and fire, fly over RoboCop; one died at frame 1,664 (a single explosion).
- **$0F, the rifle sniper** (`obj_0f` $11B60, states by +$38 at $11B8A; one a map: map 4 (1159, 623)
  on the girder, map 3 (751, 751), map 5 (303, 479), map 6 (607, 1247); +$1E 3, energy 8, palette
  10):
  - 0 ($11B96): +$27 7 (shot, touch, gravity and ground probes), frame 5, the side bits (`obj_sides`
    $11BDA: +$18 bits 0-3 RoboCop left, right, above, below; +$14), walking toward him;
  - 1 ($11C60): 1.5 px a tick, frames 1-4 every 4 ticks; it turns at a wall (+$2D) or 40 px from him
    and walks off ledges (it falls: no edge test); every 128 ticks state 2, every second stop firing
    twice;
  - 2 ($11D36): the frame by his direction ($11E60: 5 across, 6 diagonal down, 7 down), +$1C 32; at 16
    a shot if |his y - its y| < 56: projectile type 3, speed 64 (12 px a tick across), sound $0A; at 0
    a second round or back to walking;
  - (F7c) its muzzle (obj_muzzle $6BB6, +$1E 3: $6DD2 by frame - 1): frame 5 (37, -45), 6 (25, -20), 7 (2, -12),
    speed 64, directions 0, 2, 4 (projectile directions: 0 level, 4 down), mirrored by +$14. Its projectile (type 3)
    is drawn as the growing fireball ($3893E[3] = $3897A), not as the pistols' bullet. (F7d, REA task_14 $7410 and
    task_17 $72A8) $3897A is indexed by +$12, the direction's picture from proj_dirs (1 across, 2-4 the slopes, 5
    vertical), then by +$22, its age frame (+ 1 every 3 ticks through +$23 = 2, kept at 5): ages 0-2 a comet by
    direction (31 x 16 across at age 0, as weapon 3's frame 0), ages 3-5 the ball (40 x 42 to 46 x 48), the same
    for every direction; F7c's "by age, then by direction" had the indices swapped. Its
    drop (type 5) is drawn from solid_frames[5] ($1B1DC): cells $95, $96, $97 side by side, palette 0 (a 48 x 16
    rifle; F7d: their pieces' dy -8, dx 8, -8, -24, so x - 23 to x + 24 and y - 7 to y + 8 of the solid). obj_0f
    ($11B60) calls obj_0f_drop while +$16 bit 0 is set; the port (msx/enemies.asm et0) runs no type tick while a
    bounce slides it (obj_run_c), so a sniper killed while bouncing off him drops its rifle a few ticks later, in its
    hop: 45 px up in F7d's walk, and in the arcade (MAME, 2026-12-22, four walks of map 3: 7 ticks after the punch).
  - killed (`obj_0f_drop` $11EA0, once): a solid of type 5 (weapon 3, 15 shots: $15) at (x, y - 32) in the
    solids list ($11F00: flags $84); the death script $50A8: (8, 5) (9, 5) (10, 5) (11, 5) (12, 16);
    the hop 3.0 / -10.0; the cry $48; 800 points. Touch: RoboCop -3, it -1 and bounces off at 12.0;
  - pictures: 12 frames ($3959C-$39702), palettes 7 and 11 (+$13 10 for palette-15 pieces), 9,118
    opaque px; the walk 51-53 x 55-56 with the rifle across;
  - MAME (map 4): it paced on the girder at y 639 and aimed, walked off it (y 639 to 735 in 16 ticks),
    was shot (frames 8-11, the hop); its drop taken: sound $0D, then his shots sound $0A. In map 3 it
    never fired (his |dy| was 97 and 128).
- **$12, the junk slab** (`obj_12` $1D744; map 4 4, map 3 10; energy 1, palette 14, +$28 4):
  - inactive until |x - his x| <= 96; then its direction toward him fixed, +$29 1, +$27 |= $0B; x 1.25
    px a tick and vy + 0.15625 px a tick each tick; falling, the ground probe at its next place: on a
    solid cell in a new, lower 8-px row it bounces (vy -2.25, sound $26); with +$31 bit 1 it hops (vy
    -2.25, $26; $1D88E) the way of bit 2;
  - +$31 bit 1 has two writers (JY1, REA): its own touch (`obj_step5` $5762) and **his punch** (`obj_step4`, its case for
    type $12): the spark, $0B, bit 2 the side away from him ($55AA) and no damage, so a punch never breaks a slab and pays
    nothing. MAME (run j4p, tick 235): falling at 4.78 px a tick, then rising at 2.09, the score the same. Only weapon 3 breaks it;
  - never mirrored; armoured; touch: RoboCop -10, knock-back 32; box (0, -8, 24, 8); killed, an
    explosion, 600 points; one 48 x 14 frame (553 px, cells $3F8-$3FA, palette 11);
  - MAME (map 4): three fall from the junk pile and bounce toward RoboCop, up to 3 in view.
- **$13, the clamp pair** (`obj_13` $48C0 with `obj_13_act` $1D8CC; map 3's two pairs, v1 left and v2
  right under one trigger: (439, 623) + (615, 623), (919, 623) + (1095, 623); energy 28, class 3;
  palette 14, +$28 4):
  - set-up ($1D8FE): frame 1, facing = variant - 1, +$3E 24, its stop at x + 68 (v1) or x - 68 (v2).
    Trigger ($1D93E): with |dy| <= 64 and RoboCop 88 px (16 either way) in front of it, +$29 1; 24
    ticks later frame 2 (the arm up), moving, +$27 8. Moving ($1D9FA): 0.578 px a tick toward the
    middle, sound $19 every 5 ticks, closed at its stop; while moving it pushes him toward the middle
    ($1DAFE: within 16 px in x and 64 in y, $FFB3C8 = the overlap);
  - the pair (`obj_find_tv` $4984 finds the partner by its type.variant word): both closed set
    $FFB3C6 bit 1, his state 3; gripping ($1DA64), a clamp follows his x and plays $0E as his
    struggle's phase changes. $FFB3C6 bit 5 (he broke free; the new life's countdown at $9412 sets it
    too): both take 64 and die; one dying frees him;
  - armoured; touch: RoboCop -8, knock-back 32; boxes: frame 1 four along the diagonal arm, frame 2 (0,
    -40, 4, 40); killed, an explosion, 600 points;
  - pictures: frame 1 60 x 57 (768 px, a wheeled base, the arm leaning), frame 2 32 x 80 (924 px, the
    arm up); palette 12; v2 shows v1's frames mirrored;
  - MAME (map 3): both raised their arms and closed in (v1 439 to 507 in 117 ticks); v2 was punched to
    death (28 to 0 in steps of 4, RoboCop holding weapon 0); sound $19 45 times.
  - (F8b5, REA) gripping, a clamp's x is his x - T (v1) or + T (v2), T = $1DAFA[windows won] = 16, 21, 28, set at
    once as a whole-pixel speed; the push ($1DB32, $1DB5A) is read by `player_move_by` ($182BA): a nonzero
    $FFB3C8 replaces his x step (whole pixels), $FFB3C9 his y step; $3ABE clears it with its neighbours. `obj_13`:
    v1 closed with v2 closed sets $FFB3C6 bit 1; bit 5 set: v1 takes 64 (`obj_damage`), v2 takes 64 and clears
    bit 5; no partner then: bit 1 cleared; a dead clamp with bit 1 set clears it and asks his state 0. Boxes
    ($D334 = $CCD0 for $13, words, the count less one first): frame 1 (12, -8, 8, 8), (-28, -16, 8, 16), (-44, -32,
    8, 16), (-52, -48, 8, 16); frame 2 (0, -40, 4, 40).
  - (hw61, REA; V on MAME's records of 46 walks and three labs: tools/v9k/hw61c/clpush.py) **which step the push takes.** His task runs first,
    then the objects' pass ($473C), which clears $FFB3C8 and in which each closing clamp writes the overlap of his x (after his move)
    and its own (before its move); the second of the two is the one that stays. His next tick uses it inside his move, before
    `player_clamp`, the probes and his shot, by his state: 0, the walk's step ($182D4: 4,123 ticks of 4,123); 1, the jump's own
    1.5 px ($FFB256) alone, the steering ($FFB25A) stays ($18DDE: 268 of 284; the others are the landing, which puts his x back, and
    the jump's set-up, which clears the fraction); 2 and 3, where he has no step, it alone (`player_pushed` $1832C: 18 of 18, 54 of
    54); 4, the knock's 2.25 px, its slowing stays ($183DE: 19 of 19); 6 has no move. So he who jumps against a clamp goes back with
    it by half a pixel a tick, in steps of 0 to 2 px. The view has no part in it. The grip asks for no state ($497A); $18184 puts
    his state 3 before the knock's 4, and takes it from 0, 1, 2 and 4: a man knocked against a closing clamp stays in his knock
    until the pair has him. **Port:** the same since hw61c (msx/v9k/v9gate5.asm J5_AX, J5_PA, J5_KT, J5_CP): in openMSX 16 courses with
    4,815 ticks beside the pairs, his place the arcade's in all but two (h09, 1 px: the right clamp, the objects' last there, loses a
    turn when an object is made ahead of it, $473C; the port does not play that).
  - (hw61, V: tools/v9k/hw61c/clhand.lua's walks) **the closing tick.** $18184 asks for nothing while a change of
    his state waits ($FFB236 bit 6): he who lands (a01 869-871), leaves the ground (p14 1729-1731) or is out of energy (d1c 869-870) in the
    very tick in which the pair closes is in that state for a tick first; the second is then held 5 px up, at y 618, the third dies. A
    pair that closes on a dying man has him all the same: his new life begins in the grip, his state 3 for one tick, and both break in
    the next, 600 points each (d1c 885-887; d2c 877-879, dead 8 ticks before they closed). One that closes on his new life within its 128
    ticks without losses ($FFB54F, counted from its first tick on, the 34 too for which the objects stand while he draws his gun) never
    holds him: $9412 sets bit 5 and asks his state 0 in that very tick, both break in the next and he walks on (e13 1786-1787, 41 ticks
    after; q1c 1410-1411, 128 after); later it holds him as ever (q2c 1411, 129 after; d3c 903, 131). So ends every death from the 8th tick
    of their 117 on. **Port:** the same since hw61c (msx/far17.asm o13f1), and from the same death on: the last 33 of the 128 taken off, as
    the port has no gun draw there (the arcade's objects take a turn more in the new life's first tick, then stand for 34; openMSX: q1c let
    go, q2c held); the grip of a new life a tick earlier, as after a death in it. Before, he was theirs in all of these, held without energy
    too, and a new life had to win its three windows.
  - (F8b6, MAME's continue, V) at his next life the grip comes back for 35 ticks (state 3, the pair at his x -+ 16)
    while the continue's gun draw runs (NF1, run n5d4: 69 frames within one tick of the game, while the window opens; his
    gun is not drawn and $4A not sent); the pair dies when the objects run again. **Port (F8b7): a documented
    difference.** The port has no gun draw at a new life (the user's decision), so the pair dies at once and the
    re-grip is never shown.
- **$1A, the car-lift press** (`obj_1a` $903C, `draw_1a` $9156; map 4 (807, 671) v1 and (919, 671)
  v2; palette 10, +$28 4, energy 1):
  - set-up: +$19 1, +$29 1, frame 1, its gantry's anchor and its bottom (+$38, +$3A = x, y + 80);
    cycle: down at 2.5 px a tick to y + 80 (32 ticks), up at 1 px a tick (80 ticks), then a wait by
    variant ($913A: v1 15, 30, 30, 75 in turn; v2 15, 30, 15, 75); +$27 2; no sound;
  - a ground: ground_probe's object boxes give $381 on its top ((0, -4, 40, 4)): RoboCop stands and
    rides on it. Its underside's touch box ((0, -2, 24, 2)) costs him 128, his death. Armoured, out of
    his punch's reach ("Armour" above): weapon 3 alone kills it, for 2,000 points, with four explosions;
  - draw_1a: its frame (80 x 119: two rods of one repeated 8-px cell row with caps, the platform 80 x
    16 at the bottom; palette 14), then the fixed gantry (`press_gantry` $3A0FC[0]: two posts and a
    top beam, 80 x 112) at (+$38, +$3A) through obj_draw_at;
  - MAME (map 4): the two presses out of phase; RoboCop rode one; a pickup sat on the other's
    platform; neither was destroyed (weapon 0).
- **$1B, animated scenery** (`obj_1b` $918A): +$29 1, its first frame from $91EA by variant (1, 5, 9,
  13), then a frame every 5 ticks through the variant's four; no hits, no ground, no sound. Records:
  map 4 v1 (567, 719) and v2 (679, 719), +$28 3; map 5 v4 (1047, 431), v3 (1247, 431) and (1423, 431).
  Frames 1-8: two curved pieces 110 px apart; 9-12 a 32 x 16 machine with a turning dial; 13-16 its 16
  x 16 half; 3,708 opaque px in all.
- **$21, the magnet on a chain** (`obj_21` $927C; map 4 (487, 511), (711, 495), (1239, 511); +$1A 16,
  palette 10, +$28 1):
  - frame 1, +$29 1, its top +$38 = y; down at 12 px a tick for +$1A ticks (+$27 3; sound $12 when x is
    within camera - 32 to camera + 288, $930A), then up at 8 px a tick (+$27 1) to its top, and again:
    about 41 ticks a cycle (MAME: 523 to 707 and back). `obj_20` ($91F4) is the same with a 3 px a
    tick climb and no sound (not in maps 3-4);
  - armoured, energy 1, out of his punch's reach ("Armour" above): weapon 3 alone kills it; touch box
    (0, -4, 8, 4) at its bottom's middle: RoboCop -20, knock-back 32;
    killed, one explosion (death script $50FE: F2,1 FF) and **1,000 points** (F7t1e, REA: score code $21 + $30,
    $1DBA + 4 x $51 = $1EFE: 00001000h; 500 was wrong); its hit box is the same ($D334 -> $D11C -> $D120), weapon 0
    and 1 shots spent on it with $1D (sound class $4C90 + $21 = 2);
  - drawn by $9332 through `obj_draw_clip` ($7ED0: obj_draw with an unsigned dy, the pieces above the
    view skipped): one 32 x 240 frame, the magnet ($6A2/$6A3, 32 x 16) under one chain cell ($6A4, 6
    px wide) repeated 14 times (tools/enemy_frames.py reads dy signed: wrong for this type).
- **The lifts' pictures** (`lift_draw` $1955A, REA): a lift is drawn when |camera x + 128 - x| < 152
  and |camera y + 128 - y| < 200, from `lift_frames` ($196BE) by its flags' bit 0: map 4's platform
  ($4CC, $4CD; palette 1; 32 x 15) or maps 6-7's cage ($4C4/$4C5 and $4C8/$4C9, two cells tall, at the
  bottom, $4C2 and $4C3 at dy 64; palette 14; 32 x 80, its posts 2-px uniform columns), into the list
  $FFB61E, copied before RoboCop's: behind him, a later entry is on top (corrected 2026-12-18, JY1: RoboCop in front of map
  4's platform in all 41 of MAME's snapshots where they overlap, tools/v9k/jy1/jydepth.py).
  Map 4's platform's record (`lift_platform` $196C6, REA, F7b; V): no tall cell, palette word 1000h, $4CC at dx 0
  and $4CD at dx -16, both dy 0, so the cells lie from x - 15 and x + 1, from y - 15 (y the lift's floor); row 0 of
  both cells is empty: 15 rows with pixels, a handrail (rows 1-2) on posts (rows 3-7, hollow between them) over the
  platform (rows 8-15).

**Maps 5-7's types.**
- **$17, the floor spike** (`obj_17` $8DCE; map 5 3 at x 727/743/759, y 479; map 6 6; map 7 1):
  - frozen unless `obj_in_view_low` ($939A: camera x - 16 < x <= camera x + 272 and camera y - 16 < y
    <= camera y + 336). A 10-step cycle on +$19, timed by `spike_times` ($8E86 by variant): step 0
    hidden (+$29 0, +$27 0) for 90, 60 or 30 + 1 ticks (v1-v3); leaving it, sound $29; steps 1-9 the
    frames of `spike_frames` ($8ED2: 1 2 3 4 5 4 3 2 1), 3 ticks each, +$27 3 (a target, touching).
    Cycles of 118, 88 and 58 ticks: a group's three (16 px apart, v1-v3) rise out of phase;
  - energy 1, armoured, 1,000 points; touch -10 (no knock-back, no bounce, it does not die of it); his fist
    never reaches it (`punch_ok` 0, nor the turret $1F), a shot of weapon 0 is spent on it, weapon 3 goes
    through and breaks it (OM1, MAME); boxes (0, -8f, 8, 8f) for frame f;
  - pictures: one 16 x 80 column (cells $2FC, $2FD, $2FE, $2FF, $2DF; palette 12), frame f its top 16f
    lines with its lowest row on y: 812 opaque px.
- **$18, the ceiling laser** (`obj_18` $8EDC; map 6 6, map 7 9, in groups of three 32 px apart):
  - first tick +$29 1, +$27 1 (a target, no touch), frame 1. Frozen unless `obj_in_view` ($935E). A
    13-step cycle (`laser_times` $8F98 by variant): step 0 the emitter alone for 60, 90 or 30 + 1
    ticks; leaving it, sound $27; steps 1-12 frames 2 3 4 5 three times (`laser_frames` $8FF6), 2
    ticks each, +$27 3: the beam touches (his loss 10). Cycles of 85, 115 and 55 ticks;
  - energy 1, armoured, 500 points. The hit box is the emitter only ((0, -104, 8, 8): y - 111 to y -
    96), the touch box the beam ((0, -48, 8, 48)). So his bullets fly through the beam (108 in MAME, OC1); the emitter
    stops one without a sound (`sound_class` 0; 16); his fist never counts (`punch_ok` 0), nor does a jump of 36 px bring it
    there; weapon 3 breaks it, two of the three by one shot (n8t 2323). Its explosion stands at (x, y - 80), the spikes',
    the turrets' and the grenades' at (x, y + 8), the dome robots' at (x, y), the bars' at (x, y + 24);
  - pictures (palette 4): the emitter $3EB (14 x 16) at dy 96; frames 2-5 add five beam cells and a
    foot ($540-$543). The four beam cells share one 8-px-wide mask and each cell's rows are alike: the
    beam is a bar of one 8-px row in 4 colourings.
- **$1C, the dome robot** (`obj_1c` $12400; map 5 2, map 6 16, map 7 11):
  - each tick: dying sets state 4; the state by +$38 (`robot_states` $12446); +$13 15 while hit, else
    0; unless dying, `robot_random` ($124D6: +$3C = $774B mod ((+$3C x $403) mod $774B));
  - 0 ($12462): +$29 1, +$27 7, facing his side, +$3E 96 (the first walk), the seed $205, then 3.
    3 walk ($12708): 2 px a tick, turned back at a wall or where (x +- 16, y + 1) is not solid, poses
    0/1 every other logic frame, kept facing into the view (`robot_face_in` $124A4); +$3E - 2 a tick,
    at 0 a stop and state 2 with +$40 1 (two bombs). 2 open ($1251E): `robot_open_poses` ($12588: 2 3
    4 5 6 7 7 8) a step every 3 ticks, then `robot_bomb` ($12598) with sound $14, state 5. 5 flame
    ($12618): the second pose +$1F 9-12, 2 ticks each. 6 close ($12666): the poses back; +$40 - 1: at
    0 open again (the second bomb), below 0 walk again with +$3E = the random & 127 (16 at least) and
    the facing from its bit 2. State 1 is never entered; 4 is dead;
  - the bomb: a projectile of type 4 at (x, y - 24), the first of a stop flying right, the second
    left. task_17 hands type 4 whole to `bomb_tick` ($12886): it flies (`bomb_fly` $1293A: x 1.375 px
    a tick, y by +$22 rising, then falling), explodes on solid ground (y - 24) or on him
    (`proj_hit_robo` $5B78: his loss 1) (`bomb_explode` $129EA: sound $25, poses 2-7, the $0E
    explosion's cells, 4 ticks each);
  - energy 8 / 4, 500 points; touch: his loss 1, it loses 1, knock-back 16; boxes (0, -16, 8, 16): 16
    x 32 ($D6DA, $D0A0, the same in every frame); no cry, no hop. A standing RoboCop's shots, 43 px over its
    y, pass over it: 32 of 32 took nothing, the crouched ones hit (OM1, MAME);
  - `draw_1c` ($127D4, read until now as obj_sprite_one): nothing while dying; pose +$12, then pose
    +$1F (the flame, drawn after: behind the body) from `robot_poses` ($16B0C) through `pose_emit`
    ($1282C), never mirrored, palette 15 while +$13. Poses 0-8 32 x 32 (palette 13: a dark red dome on
    grey legs; 0/1 the walk, 2-8 the gun rising), 9-12 32 x 48 (palette 4: the flame, then smoke); the
    bomb (`bomb_poses` $16CF2) an 8 x 8 ball in two colourings, then the explosion. 7,543 opaque px,
    none counted by tools/rombudget.py (its draw does not use $38194).
- **$1F, the wall turret** (`obj_1f` $12A36; map 5 10, map 6 34 (10 at y 543 within 416 px), map 7
  35):
  - each tick +$3A + 1, +$29 bit 0 and +$27 bit 0 set (drawn, a target; no touch); dying sets state 3.
    0: +$1C 120, state 1. 1: every 4 ticks it aims (dir16_up from it to RoboCop, `turret_frames`
    $12ADA: 4 5 6 7 7 7 6 5 4 3 2 1 1 1 2 3), at 0 state 2. 2: every 4 ticks a shot (obj_muzzle with
    `turret_muzzles` $6E92, proj_spawn), 3 shots, then state 0: a burst of 3 type-5 shells 4 ticks
    apart, 124 ticks after the last one's third (OM1, MAME). 3: hidden (the explosion shows);
  - its shells: type 5 at speed 16, sound $28, his loss 4 (MAME: 42 losses of 4 next to type-5 shells
    in map 7). No movement, no ground, no view test; margins 128 x 256; box 16 x 16; energy 2 / 1; 400
    points;
  - pictures (palette 0): frames 1-4 cells $836-$833, frames 5-7 cells $834-$836 with the piece's flip
    bit; 12-14 x 15 px each. Its shells ($3893E[5] to $38992: cells $6A5-$6A8) are thin red streaks.

**Read for round 7's rules** (OM4A, 2026-12-22; REA, each held against OM1's runs of MAME by tools/v9k/om4/r7cmp.py; the runs'
names and ticks in brackets).
- **The aim in 16 ways** (`dir16_up` $11A46: 0 up, 4 right, 8 down, 12 left; the turrets' and the troopers' pictures and shots):
  it divides |dy| by |dx|, then the remainder itself, not the remainder x 65536, by |dx|. The fraction is lost, and only the
  whole quotient q counts: 0 level, 1 two steps from the level, 2 to 5 three, 6 and more straight up or down. One step never comes.
  dx 0: up when he is above it, else right. dy 0: right, or straight down when he is to its left. Tables: $11ACA (1287, 383, 171,
  50, 50), $11AD4 (50, 171, 383, 1287, 1287), the quarters $11ADE (4, 0, 8, 12) and $11AE6 (8, 4, 12, 0). A turret's shots go across
  where the exact slope would send them down (n7p 166), a trooper's too (n7q 398).
- **The ground under an object** (`obj_after` $76AE; its lists by type at $79A2: the wall probe's distance, a count, the landing
  probes' offsets). People ($7A5C): 10; three, x + 9, x, x - 9. The grenade $1E ($7AB2): 5; two, x + 4, x - 4.
  - The first probe that finds a solid cell decides, and its cell tells whether it is a belt: a thrower whose x + 9 is over the floor
    past the belt's end stands still on it (n7q 571, x 1432). The belt takes an object its 2 px in the tick in which it lands, and a
    grenade in the tick of its end (n7s 1513).
  - `ground_probe` spoils A1, the list's pointer, at a cell 0 alone; a missing block and every other cell leave it. Beside map 5's
    bridge no cell is 0, so a grenade rolls 10 px past the bridge's end (n7s 1658); on maps 3 and 4 its second probe is x + 2 instead.
  - A dying $02 lands on cells $81 and on solids ($181, $281) only: on crate 7's top (n7n, y 447), on the first flight's steps.
  - A grenade in the air passes the cells $86 and $87 beside crate 8 and lands on the street at 495; one that rolls comes up at 479.
- **`punch_ok` ($4CF6) on map 5:** 1 for $01, $02, $08, $0F, $1C, $1D, $2B and $2D, 0 for $17, $1B and $1F: his attack 3 to 27 px from
  a turret or a spike is a shot.
- **`task_17` ($7192), the rest of it:** +$20 counts a shot's ticks; a flame (type 6) is gone at 16, before its move: 15 moves. A
  spark (+$1F) counts down without a move. Only a cell $81 or a solid stops a shot, not the belt, not the steps $86 and $87; nothing stops a
  flame. A shot moves in the tick in which it is fired, at its own speed: the sniper's and the cannon's 64, a flame's 32 ($01) or 22 ($02), the
  lob's 24, the turrets' 16, the others' 22. A hit sets +$1F = 4 ($2261), but for type 6 bit 0 of +$27: a flame costs him 10 once
  and flies on through him.
- **Two tables:** 20 places for the shots, 30 for the objects, the grenades ($1E) among these. A full table loses whoever comes.
- **The object that loses a tick:** `task_19`'s loop takes its count at the start. Where an object makes another in a later free
  place, the last one of the table has no turn in that tick (n7s 2357, a thug's walk; troopers of n7s and n7t a tick behind their
  squadron). Nothing in a record tells it: it goes by who has which place.
- **The explosions' places** ($5136 by type, from the object's): $08 (0, -12), $13 (0, -24), $1C (0, 0), $12, $17, $1E and $1F (0, 8).
  A dying $08 or $1C is not drawn while its first one shows.
- **A solid struck out of the view** becomes its item only when the view comes to it (`solid_draw`, as in "A slip that pays points"
  above): crate 8 at (896, 479). `shot_w3_solids` marks one a tick.
- **After his continue** the game stands still for 34 ticks: he draws his gun, and the objects and the shots wait.
- **$FF800A** counts the main loop's waits: after a slow stretch its parity against the ticks is any (the robots' two walk pictures
  go by it).

**Read for round 7's boss, shots and bombs** (OM5A, 2026-12-22; REA, each held against OM1's runs of MAME by tools/v9k/om4/r7cmp.py).
- **The boss's coming:** the camera stops at x 1536 at tick T, his music and he come at T + 63 (n7n 1515, 1578). His last energy is taken at a tick K:
  the enemies' shots, the grenades and the bombs are gone in it (`proj_clear`), his own picture is frame 1 ($4F22), 32 explosions follow at the places
  of $5206 from his feet, never mirrored ($4EE6), $50BC's t + 1 ticks apart, each with sound $25; he is gone at K + 118 and the clear begins at K + 124
  (n7n 2146, 2270). The crowd stays; nobody fires any more. `obj_step6` ($4DAA) keeps the picture's number at 1 for the types flagged at $4F8A.
- **His shots:** type 8 from $6F92 (58 px before him, 52 to 58 up, by his body's picture), speed 64; type 7, the lob, from $BE06 less (40, 34).
- **The movers of `task_17` by type ($7324):** only type 7 has one ($7578): vy + 0.25 before its move, 7.0 at most; its picture is 1 or 2 by bit 1 of
  $FF800A. On a cell $81 or a solid it is gone with an explosion of kind 2 in its place, sound $25 ($72F0).
- **The HuC6280's boxes of the shots ($24DA):** types 0 to 5 and 8 the bullets' by direction; 6 (0, 0, 16, 16); 7 (0, 0, 2, 2) ($2592).
  Its losses ($2335) for types 1 to 8: 2, 2, 30, 2, 4, 10, 6, 10.
- **A robot's bomb (type 4) is tested twice against him.** `proj_hit_robo` ($5B78): his loss 1, the box by its pose from $6F54, (0, 0, 8, 8) in flight,
  (0, 0, 24, 24) in the burst. And the HuC6280's test, which takes the whole table: box (0, 0, 8, 2), loss 2, once a bomb, in flight or in its burst
  (n7n 1587 and 1907, n7r 935 and 1348, n7w2 998). The fight's losses of 3 of the first walk were the two in one tick.
- **While he dies the enemies go on:** `proj_spawn` ($6FB2) asks only for the clock ($FF8FB9 bit 0), a free place of 20 and the view; `player_loss` ($735E)
  nothing but $FFB54F and the clock; `obj_step5` ($562C) only that he is not in state 4. So shots, touches and grenades hit him on (n7d5 1673 to 1682,
  n7d1 163), his energy 0 at the least. **At the new life** (`player_restart` $3D78: `objs_end_clear` $5EFE, `proj_clear` $2940) every shot, bomb and grenade
  is gone; the explosions stay (n7d1 167, n7d2 249, n7d4 1615, n7d5 1683).
- **`task_17` waits only while he draws or holsters his gun.** At the clear he holsters for 64 ticks (n7n 2271 to 2334); then the robots' bombs go on
  while STAGE CLEAR stands.
- **The sound of a hit** (`sound_class` $4C90 by type): 2, his shots sound $1D, only for $05, $0C, $10 to $14, $16, $21 to $24 and $2C; 1, the cry $48, for
  $03, $08, $09, $0F, $1D, $27, $28, $2B and $39 to $3F; the turrets, the spikes, the robots, $2A, $2D and $25 are silent. No recording of round 7 has a $1D.
- **The gunmen of the windows** ($02 v1: records 25 to 32, 48, 52 and 78 to 81) rise in their windows, in the view, up to eight at once (n7n 601: action
  FFh, picture 6 for 8 ticks). Their feet are at y 303 or 367; there is no ground beside the windows.

**Read for round 8's rules** (OC4, 2026-12-23; REA, each held against OC1's runs of MAME by tools/v9k/oc4/r8cmp.py; the runs' names and ticks in brackets).
- **Objects are made in the air:** `task_19` lets each fall to its floor in its first ticks. So the robot $1C of record 82, at (423, 639), 16 px under 6F's floor, falls
  through to 5F (y 751) and walks there.
- **The dome robot ($1C) always turns back into the view:** beyond the camera's edges it walks to the other side. Its picture is not drawn once it dies (`draw_1c` $127D4): its
  explosion alone shows.
- **One table of 20 places** (`proj_spawn` $6FB2) holds the enemies' shots and the robots' bombs; the explosions and the grenades are objects. Full, nothing is made, and nothing waits: which
  turret gets the last place goes by the objects' order (n8l 3725, 3737). The objects run first and `task_17` frees places after them, so a place that falls free in a tick is taken in the next.
- **The olive robot's lob** ($2A, type 7) leaves an explosion that hurts (+$27 = 2, $7302 to $7306): box $CF5C (0, 0, 24, 24), his loss 1, a knock of 8, once.
- **A bar's ground** ($2070, its table $21BC) is as wide as its picture of the moment, for people as for him.
- **The lifts:** he takes one at |dx| < 16, on either side; a jump off it clears both ride bits ($18CEC), so that at a stop it does not pull him back (n8l 3341).
- **The boss point:** the camera's locks come a tick after the step that reaches it (n8n 385, 387 px).
- **The pause between two touches** (`obj_step5` $560E, +$36) belongs to each object: set to 24 at a touch, taken down one a tick from the next tick on without a test, so 25 ticks from touch to touch
  (a spike, n8t 147 and 172, 235 and 260, 323 and 348), and 0 as soon as +$27's bit 1 goes: a spike that sinks, a laser that goes out. Two spikes side by side each have their own.
- **An object without its turn** (the last of the table in a tick in which another is made before it: "The object that loses a tick", above) does not test his shots either: a shot that would
  have met it flies on (n8p 947: out of the window; 968: it meets the sniper a tick later). Turrets, spikes and lasers lose turns as people do (n8n: the laser at x 599 fires four ticks late by
  the four turns lost before); given back in the comparison, their shots are the arcade's to the tick (n8l 216 hits of 217, n8p 174 of 174).
- **A grenade** takes the first free place of the table: behind its thrower's it has its first tick at once, with its sound $08, before it a tick later; its whole flight is then a tick apart.
- **An explosion** ($0E) too: behind its maker's place its frames are 2, 2, 3, 3 to 6, 6 from the maker's end on, else 1, 2, 2, 3, 3 to 6, 6. A bar's (fourteen runs): 2 first on 1F, 2F, 3F and 6F, 48 times of 56; 1 first
  on 4F and 5F, 25 of 26, no place being free behind the bar's.
- **A bar hit and not broken** has palette 15 in two pictures: the punch's tick and the next (21 of 21 in n8b, n8n, n8q, n8t; the flash byte itself stands in the first alone).
- **The bars and the robots:** which of the two moves first goes by their places too; on these runs the bar stands before the robot near it 166 times, after it 61 times.
- **The sounds:** one $28 for every shell made (n8t 228, n8u 293, n8r 507); a robot's death sounds $14 out of the view as well.

**The bosses.**
- **Map 3: $16, $14 and $01 v5** (`boss3_spawn` $A518: $16 v1 at (1855, 431), palette 1, energy 30 /
  15, +$28 2; $14 v1 at (1816, 320), palette 10, energy 1, +$28 3; $01 v5 at (1847, 407), +$1E 2, its
  pointer at $FFB758):
  - `obj_16` ($A25E): frame 1, vx -2.5, the ENEMY bar; it runs left to x < 1631, right at 2.5 to 1769,
    then left at 2.0, and so on; +$3A starts the ball's pump. Each tick the ball (found by $4984 with
    $1401) hangs from its boom: the pivot (x - 36 + vx, y - 102 + vy). `crane_pump` ($A376): a
    crossing of the bottom adds 0.75 to the ball's angular speed; the chain's radius steps by 8 between
    88 and 136 on some swings (sound $1B at 96). The operator rides the cab (+$27 3, its speeds, +$23
    bit 0). At its death `crane_kill_op` ($A580) kills the operator ($F0) and `crane_drop_ball`
    ($A5A6) removes the ball at the script's step 4. Box: the cab's window ($D65E: (-16, -56, 16,
    24)); touch boxes (-8, -72, 24, 24) and (24, -24, 40, 24). 2,500 points. One frame, 96 x 112
    (4,435 px; palettes 1 and 11), never turned;
  - `obj_14` ($A048): the angle +$38 starts at 64 of 256 (down), its angular speed 2.5, the pivot (x,
    y - 136), the radius 88, +$27 3; each tick the speed moves 0.156 toward angle 64 and the angle by
    the speed; its place = the pivot + the radius x the sine (`sin_cos` $A456, quarter wave $A496);
    sound $1C at each change of side. Never damaged: it stops shots ($1D); touch -4, knock-back 32.
    `draw_14` ($A13E): its frame (32 x 32, palette 2), then a chain link ($424, 8 x 9) every 8 px from
    the pivot to under the radius - 8, straight into the sprite list: radius / 8 - 1 links, 10 at 88, 16 at 136, each
    where the ball would be at that radius (corrected 2026-12-19, NF1: 11 and 17 before; 3,931 ticks of six fights).
    Its box, for his shots ($D64C) and for its touch ($D00A): (0, 0, 16, 16);
  - MAME (map 3): the set came at frames 600-660; the cab over x 1630-1852, the ball over x 1570-1811
    and y 271-417; the operator fell in about 2 s; the cab destroyed at 1020, the end states from
    1320;
  - MAME (2026-12-19, NF1: tools/v9k/nf1/nfcrane.py, nine fights, 6,488 ticks): the cab turns at ticks 91, 147
    and every 70 after, at x 1632 and 1768; the pump starts with the second turn; the ball's place x 1519-1804,
    y 396-448; the chain is let out in three swings to the left out of four, a step on every even count of the
    passes and in on the odd ones ($A376 tests $FF800A bit 0; a late pass counts, so one right after the crane's
    coming puts every throw a tick earlier); $1B as the radius leaves 96, $1C each time the ball passes its
    lowest point; the operator fires at ticks 18, 21, 24, 27 and every 35 after; $4D at 49, 113 and 241; every
    knock (85) is the cab's two touch boxes' or the ball's, 24 ticks apart for a part; crouched he is under the
    plain swing, and a throw reaches him. Nobody is taken away when the crane comes, and the clear waits for
    nobody: the hostage, her taker and a thrower can stay to the round's end (run n5y). From the cab's energy 0:
    the operator falls in the next tick, the ball goes at 12, the cab at 118, the sounds stop at 123, $4C at
    188, STAGE CLEAR at 234.
- **Map 4: two $22 with their $23, $24 and $1D v2** (`boss4_spawn` $B3CA spawns both groups at once,
  then $FFB3CC 1):
  - group 1, right of the view: $22 v1 (2127, 607; energy 20 / 10, +$27 7) at $FFB784, its arm $23
    (2079, 543) at $FFB758, its claws $24 v1 (2095, 559) and v2 (2063, 559), its riders (2127, 567)
    and (2167, 559). Group 2, left: $22 v2 (1711, 607) at $FFB788, its arm (1759, 543) at $FFB76C,
    claws v1 (1743, 559) and v2 (1775, 559) with +$14 1, riders (1711, 567) and (1671, 559). The
    riders have +$47 1 and energy 2;
  - `obj_22` ($A9F6, actions $AD38): 0 ($AA5A) home, facing = variant - 1, vx -0.5 or +0.5, the bar
    (v1); 1 ($AAB0) drives in 80 px (v1 to 2047, v2 to 1791); 2 ($AADE) waits for its turn ($FFB780:
    v1 first), then +$3A cycles 1-3, the claws snap (+$19 1), vx from $AB44 (v1 -0.5, -0.5, -1.0; v2
    +0.5, +1.0, +0.5), its riders throw (+$45 0); 3 ($AB74) drives out 96 px from home while its
    partner lives (160 alone); 4 ($ABD2) waits 64 ticks; 5 ($AC44) drives back ($AC14) and passes the
    turn. The tracks ($ACC0): frames 1-2 every 2 ticks while it moves. The grab ($ACEE): in actions
    3-5 with its grabs on, RoboCop within 2 px of x -+ 48 stops it and the claws grab (+$19 2).
    `v22_group` ($B1EC): the riders, claws and arm follow it. Its death ($B2F6): its riders killed,
    its claws destroyed ($4BC8), its arm idled, the turn passed; $B5D8 removes the arm. Box: the
    driver's window only ((-8, -76, 8, 20)); touch boxes (16, -16, 48, 16) and (24, -48, 40, 16): he
    loses 4 and is thrown back 32, the vehicle loses 1 ($4D24; JY1, MAME j4n 2427, j4b 1981, j4s 3220).
    2,000 points;
  - `obj_23` ($AD50): down at 4.0 to the vehicle's y - 40 (grabs off) or to RoboCop's y - 48 (he is
    caught within 4 px of its x), then up at 2.0 to the vehicle's y - 88; $AEA4 gives its claws its
    vy. Never damaged;
  - `obj_24` ($AEEE, actions $AF34, on its vehicle's turn): 1-2 ($AF4A) snap open 17 px at 1.5 a tick
    and close; 3 ($B046) the catch: $FFB3C6 |= 2 (his state 3), $FFB3C8 = the arm's x - his; 4 ($B080)
    the claws follow his struggle ($B1AC by $FFB254 & 3, sound $0E); at his escape ($FFB3C6 bit 5)
    the grabs go off, the arm rises and the claws are destroyed. Never damaged; 400 points;
  - the riders (thrower $A772, v2 = (2, 48) (3, 1)) ride (obj_1d restores the vehicle's speeds), throw
    every 49 ticks, and hold frame 5 while their vehicle is parked;
  - pictures: $22's 2 frames (112 x 144) differ only in the tracks (364 px, rows 120-143): one body of
    112 x 120 plus two track strips; palettes 1 (green in map 4), 2 and 11; v2 is v1 mirrored. $23 32 x
    96 (870 px). $24's frames 1 and 2 are the two claws (32 x 32), not mirror images;
  - MAME (map 4): both groups at frame about 660; v1 drove in at 0.5 px a tick while its riders threw;
    v1 destroyed at about 1020, v2 (after a missed grab) at about 1440; the end states from 1680, $29
    at 2100.
  - (F7f, REA: obj_22 and its actions, v22_group, v22_dead, v22_drop_arm, obj_23, v23_carry, obj_24, v24_snap,
    v24_catch, v24_hold, boss4_spawn; the tables read) the vehicle's speeds: the drive in $AAA4 (v1 -0.5, v2 +0.5);
    out by the cycle +$3A 1-3 $AB44 (v1 -0.5, -0.5, -1.0; v2 +0.5, +1.0, +0.5) and back $AC14 (the same, the other
    way). Act 2 starts its turn ($FFB780 0 becomes 1), the riders' hold off (+$45 0); act 3 runs only on its turn and
    stops 96 px from home (160 with the partner dead, its pointer cleared by v22_dead), then 64 ticks still (act 4),
    then back (act 5) to home: the riders hold (+$45 1) and the turn passes while the partner lives. The tracks'
    frame steps every other tick while vx is not 0. The grab ($ACEE, acts 3-5, grabs on): RoboCop within 2 px of
    x -48 (v1) or +48 (v2): vx saved in +$3C, vx 0, +$19 2, +$3B 1 (its actions stop while +$3B).
  - v22_group: the riders take the vehicle's speeds and +$47 = its +$45; the claws its vx and flash, and (no grab under
    way) their action = its +$19; the arm its vx and flash, and its vy (0) unless a grab is under way or its grabs
    are off. The arm (obj_23): 1 vy 4.0; 2 down while its y <= his y - 48 (grabs off: the vehicle's y - 40), then
    within 4 px of his x the claws' action 3 (the catch), else 3: vy -2.0; 4 up till its y <= the vehicle's y - 88:
    grabs on, the vehicle's vx back, +$3B 0, +$19 1; grabs off, down again (it bobs). The claws (obj_24) act only
    on their vehicle's turn (+$14 + 1 = $FFB780): 1 and 2 the snap, 1.5 a tick ($B036: -1.5 or +1.5 by (+$14 ^
    variant - 1); $B03E the other way) till 17 px (11 moves), then back as far, the close's first move in the open's
    last tick; at a grab's end (action 2) claw v1 starts its arm (action 1); 3 the catch: $FFB3C6 |= 2, $FFB3C8 the
    arm's x less his; 4 the hold: x = the arm's x + $B1AC[windows won & 3] (group 1: claw v1 +10, +15, +22, +13;
    claw v2 -12, -16, -24, -15; group 2: -12, -17, -25, -17 and +9, +14, +21, +17), sound $0E when the index
    changes; his escape (bit 5): +$47 1 (grabs off for good), the vehicle's vx back, the arm up, both claws
    destroyed (obj_damage_direct).
  - Its death: v22_dead (the riders killed by obj_damage, the claws destroyed, +$27 0, the turn the other's), then
    the death script $50BC ($4FB8 + 4 x $22): 32 pairs (F2: an explosion, then 2, 4 or 6 ticks: 86 ticks), the arm
    removed after the fourth pair (v22_drop_arm: +$18 4, +$1A 0). The riders ($1D v2, thrower_act2 $A912): a throw
    stops at frame 5 while +$47 (their vehicle parked), the script still counting; riding (+$23 bit 0) obj_1d puts
    the carrier's speeds back after the action, +$27 3 (4 when dying).
  - RoboCop's state 3 (player_st3 $17DF4): his frames $1C (legs; $1D when $FFB244 is 4) and $19 + windows won
    (torsos, $1911A), no shot, no move but $FFB3C8's; $17F56 at its entry: $FFB254 0, the window's ticks and
    presses from $17FA0 by the Difficulty (32 ticks; 6 Normal, 4 Easy, 8 Hard, 10 Hardest); FUN_17FA8 each tick: a
    window lost takes a won one back, or with none won 4 energy (his flash $FFB25C 2) or, at 4 or less, his life
    (state 6, $FFB254 FFh); three won: bit 5 (escaped) and state 0. touch_loss ($599C by type) 4 for $22, $23, $24;
    knock_dist ($596E) 32.
  - (F7f2, REA read_bytes) the arm's and claws' boxes (dx, dy, half width, half height; x mirrored for v2): the arm
    $D144 (type $23's hit boxes, $D334 + 4 x $22): (0, -8, 16, 8) and (8, -48, 8, 48); claw frame 1 $D162: (8, -16, 8,
    16), frame 2 $D16C: (-8, -16, 8, 16). Their touch boxes ($CCD0 + 4 x $22 = $CD58) point at the same $D144. $4CC8
    is 0 for $23 and $24: a shot of his that meets them is spent there, no damage (sound $1D by sound_class); the
    arm touches him with them while its vehicle's grabs are off (+$27 3, the bobbing arm), loss 4, knocked 32.
  - The hit flash's colours (map 4's palette dump, build/mame/stagepal4): object palette 15 is greens, pens 1-15
    (0, 230, 0), (0, 208, 0), (0, 195, 0), (0, 176, 0), (0, 159, 0), (0, 142, 0), then the same steps again; by the
    converters' rule (tools/msxbike.py colours: map 4's entries as shown, LAB_W, the lightness guard) each is
    nearest to map 4's entry 15 (36, 182, 36), distance 49-1307, the next entry (2 or 8) 5104 or more.
- **Map 4's end: $29** (`obj_29` $9C5C, actions $9C72): `end4_spawn29` ($9D3C, end state 4 at its
  timer's 1) puts $29 v1 at (camera + 128 -+ 176, 607), the side away from RoboCop. 0: frame 1, sound
  $31, $FFB758 = it, vx 2.0 toward him. 1: it walks (frames 1-4, every 5 ticks) to within 48 px of
  him, then frame 9. 2: at $FFB3C6 bit 6, vy -4.0 (he is lifted), frame 10. Meanwhile task_09's $C828
  drives RoboCop's joystick to it. Never damaged, never hit (+$27 0). 6 distinct frames (32 x 64 or 48
  x 48), palette 11, a brown coat. MAME: he walked in from x 1766 to 1986 (RoboCop at 2032) and was
  lifted at frame 2400; the text "(I got you.)" was typed, then "(T...".
- **Map 4's end states** (F7h3; REA and MAME's disassembler, t02_maps $94AA) (V): the boss set's death calls
  stage_clear_go (the clock stops, $FFB235 = 1, the music silenced). State 1 ($9AC8) goes on at once (no holster, as
  maps 2-3's $9A12 has); 2 ($9AD0) voice $4C, 45 ticks; 3 ($9AEE) text $D (STAGE CLEAR, layer $2443D6) and the jingle
  $3B, 160 ticks; 4 ($9B24) at the timer's 1 the text off and `end4_spawn29`, then it waits; task_09's `end4_arrest`
  ($C828), while $29's action is 2: RoboCop's joystick word $FF8DD0 $0400 or $0800 till he is within 8 px, then
  $FFB3C6 bit 6 (the lift) and state 5 ($9B4C: $FFBD8E = 1); 6 ($9B6C) `end_talk` ($1AB20) till $FFBD8E = 2; 7 the
  round's end (the shutter). Nothing else reads bit 6 (REA search: only $9D12 and $C832): RoboCop has no pose of his
  own for it; he stands (task_09 clears the inputs while $FFB235 is set).
- **The dialogue** (`talk_type` $1AB68, maps 4 and 7 only) (V): its first call draws a box into the 16-px layer
  $24A000 (`talk_box` $1AE02: 7 rows of 14 tiles from the view's (16, 32), 224 x 112 px, tile $356B in map 4), then
  types a character a logic tick into the text layer, the cursor (tile $8B, palette 5) after it. Map 4's script
  ($1BC80): "(I got you.)" at text row 10, column 10 (one-cell letters, palette 5, no sound), 32 ticks with the cursor
  blinking ($FF800A bit 0), the text cleared, "(Take me to Dick Jones.)" at row 10, column 4, then the end (a line's
  end with the offset FFFF returns -1). The parentheses are the font's '[' and ']'; small letters are codes $90-$A9.
- **A death script's pace** (`obj_step6`, MAME; build/archive/m2/f7/f7h3.md) (V): a pair lasts t + 1 logic ticks. Its
  count is set to t when the pair is read and the next pair is read a tick after the count reaches 0 (a $03 thug
  killed on map 2: its pair (pose, 16) ended 17 ticks after it began). The bosses' script $50BC: 118 ticks.
- **Map 5: $2D; map 6: $2A v2** (`obj_2a` $BFD2, actions $C1DC):
  - `boss5_spawn` ($C22A): $2D v1 at (1856, 479), +$1E 8 (its muzzle table), energy 40 / 20, +$28 1.
    0 ($BFF0): frame 1, facing left, the bar; it waits 64 ticks (v1) or 120 (v2). 1 ($C048) walks
    left: a 16-px stride (vx -16 for a tick) every 5 ticks (v1) or 9 (v2), frames 1-8 forward or back
    by its facing (`robot_stride5` $BF90); at |x - home| = $C0C4[variant] (224, 144) 2 ($C162) walks
    right the same way, then 1 again. The attack (`v2a_attack` $C0CA), at a stride's tick on a stomp
    frame (1 and 5): turned to RoboCop; walking left a type-8 shot from the cannon's tip (58, -52 to
    -58), speed 64, direction 0 (8 mirrored); walking right a type-7 lob from (x -+ 5, y - 108 to
    -114), speed 24, direction 11 or 13. Boxes and touch boxes ED-209's ($D71A, $D176). Its death:
    the explosions' script; the stomp $20 and the voices are ED-209's. 4,000 points ($2D), 6,000
    ($2A);
  - it faces RoboCop's x of the same tick (his task runs before the objects': OM1, MAME);
  - pictures: 8 frames, 93-104 x 111-117 (48,707 px; corrected 2026-12-22, OM1), palette 1, every piece flipped (stored once). A
    side view with the twin cannon forward, not a front view; 68-73 % of each frame's pixels equal
    ED-209's same frame. Palette 1 differs: in map 5 13 of its 16 entries (a dark green robot), in map
    6 entries 8-15 (olive); map 7's is map 1's;
  - MAME (map 5): it came at frame 480 and waited 64 ticks, walked 1856 to 1632 in 16-px strides,
    turned, stomped ($20), shot walking left ($0A) and lobbed walking right ($14); voices $44 and $42;
    destroyed at about 880, the explosions to 1100, the end states from 1120.
- **Map 6: $2C v2 and $2A v2** (`boss6_spawn` $C1E8: $2A v2 at (735, 480), energy 50 / 25; $2C v2 at
  (287, 480), energy 30 / 15). In state 4 $FFB540 is cleared every tick: the camera follows RoboCop
  over x 256-512 (MAME: 387, 512, 256, 486). $2C v2 (obj_2c $B606) is ED-209 but: it walks right
  first (its first action is its variant), its range is 144, it fires no shells walking left, and it
  dies by the explosions' script (no smoke, no retreat). $2A v2 waits 120 ticks, walks 144 px, a stride
  every 9 ticks. $9BF6 ($2A02, $2C02) shows the stronger one's bar; the voices play. (OC1, MAME, ten fights:)
  - a cell of the bar is worth 3 points: each robot's first tick writes its energy / 8 to $FFB578, $2C's (30 / 8) last. So the bar is
    full until the stronger one is under 24, and the voices change with the cells;
  - both stand at (15, 0) modulo 16 in every tick; from the first explosion of its death on a robot shows its frame 1 ($4F22), and the
    explosions' places ($5206) are never mirrored ($4EE6: they belong to the feet, whichever way it faced);
  - his bullets ring ($1D) on $2C, never on $2A (`sound_class` 2 and 0); his standing fist (its top at y - 57) passes a pixel under the
    lower box of either (its end at y - 58);
  - he can leave: with the locks at 0 lift 6 takes him down (n8f), they walk on, and $2C's way ends over the
    lift's shaft (x 287): its touch boxes reach 24 px under its feet, and coming up he was thrown at y 538.
- **Map 7: $27, $28, $25 and $26:**
  - $27 and $28 come from the spawn list (records $10DE0 and $10DF8), both at (736, 479): $27 energy 1,
    +$1E 1 (a pistol); $28 energy 32 (class 0);
  - `obj_27` ($C45C, actions $C4B4): 0 faces left, $FFB758 = it; 1 waits for |camera x - x| < 224; 2
    spawns $25 (`spawn_25` $C75E: $25 v1 at (832, 479), energy 60 / 30) and walks right 256 px at 2 px
    a tick (frames 1-3 every 3 ticks), dragging $28 (its vx copied each tick); 3 waits for camera x
    768; 4 sound $41, +$27 4 (no hits), 48 ticks; 5 walks left at 1.5 px a tick for 16-47 ticks (at
    random, $FF8008); 6 stops and fires (8 ticks); 7 walks right to camera + 224; 8 kneels (frame 4),
    fires, +$27 5 (a target) for 16 ticks, then 5 again. It turns to RoboCop every tick; at its death
    $FFB758 = 0. Its shots leave ($6CAE by `obj_muzzle`) at (36, -46), frame 3 (36, -47), kneeling
    (50, -46), speed 22 (MAME: all 33 shots of ten runs). **Hit by a shot or by RoboCop's fist** it cries
    $48 (the fist's $3F with it), shows frame 5 for 6 ticks, 6 for 6 and 7 for 17, lying, and is gone at
    the 29th (ot1, 2026-12-23; a run of 2026-11 that forced the hit had shown nothing);
  - `obj_28` ($C6CA): $FFB75C = it, frame 5; held, frames 5-6 every 9 ticks; while $27 fights (action
    4 on), +$27 0 while $27 kneels, else 1: he stops RoboCop's shots and takes no damage; freed
    ($FFB758 0) in end state 4, he walks to RoboCop at 1.5 px a tick (`v28_walk` $C780: frames 1-4,
    every 5 ticks);
  - `obj_25` ($BA9C, actions $BE94): 0 ($BABA) 48 ticks, the gun drawn, the bar; 1 ($BB22) and 2
    ($BE38) walk 208 px each way, a stride every 5 ticks. Its gun (`v25_attack` $BB84) is ED-209's
    FUN_B772 counting from 48 (a burst of 3 type-5 shells at speed 22 every 48 ticks), never stopped.
    At a stride's tick on a stomp frame the walk pauses 24 ticks (+$41); at +$41 = 3, a $26 from the
    pod (x -+ 1, 11 or 21 in turn, y - 88 to -94) when RoboCop is 144 px or more away (or the variant
    is 2), else a type-7 lob. Drawn by draw_2c with ED-209's gun ($3AC0E), no smoke. 8,000 points;
  - `obj_26` ($C24C, `draw_26` $C3F2): first tick +$27 3 (it can be shot down), direction 12 (up), its
    target RoboCop's place, sound $21; its launch flash ($3ACE0: 4 frames of 32 x 32) at the launch
    point; every 5 ticks (its count is reloaded with 4) it turns a step of 16 toward his y - 32 (y - 48
    when $FFB249 is 4, which it never is: that is the count of his shots on screen, at most 3; v2 toward
    its saved target); speed 24 (4.5 px a tick across, 6 up or down); palette 4; frame = the direction
    + 1, + 16 on every other tick (the flame); it dies on solid ground or touching him (his loss 10): one explosion. 200 points. 32
    records of 16 x 16, 18 distinct; draw_26 clears +$14;
  - `t02_map7` ($98B8): at camera x 512 all locks (it stands at 515, at 514 when he comes at an even x); with $FFB3CD 4 the bar and the voices for $25; $25
    and its explosions gone: $39, $FFB3CD 5, only "no left" (the camera goes on to 768). In sub-state
    5, $28 gone sets RoboCop's energy to 0 every tick; $27 gone: $FFB3CD 6, $28's +$27 0, frame 1,
    facing left, end state 1 (without $C0/$01). While $27 lives and the camera is at 768 or more: no
    left. The level's clock ($FF8FB9) runs on after $25's end and stops as $27 is gone;
  - pictures: $25 8 frames, 96-112 x 121-127 (41,811 px), palette 1, every piece flipped, 80-83 % of
    its pixels ED-209's (the pod differs), with ED-209's gun. $27 7 frames (5,714 px, palette 2, a green
    suit): walk 48 x 64, kneel 48 x 48, hit, lying 64 x 32 and 64 x 16. $28 9 frames (4,787 px, palette
    5, a blue suit): walk, held, crouch, fall;
  - MAME (map 7): $27 and $28 come at camera x 464, their records' trigger x 720 (ot1; "485" here was a
    run set down beside them); $25 at frame 540 (camera 515); $27 dragged $28
    736 to 992; $25 waited 48 ticks and walked 832 to 624 and back; at range (RoboCop at about 540) 17
    missiles in about 2,000 frames, each rising from about y 391 to 319, then curving down onto him;
    close, lobs; $25 destroyed at about 1140, then $39 and the camera to 768; $27 cried ($41), danced,
    and was shot kneeling at about 1800; end states 1-7 followed.

### Map 2's truth (2026-11-13)

Round 2 (map 2) read again from the 68000 program and measured tick by tick in MAME, for the port's
map 2 and its audit: five sheets, two refutations (one against the code, one against 26 MAME runs
reached by play on the machine's own DIP switches) and a last pass that settled what they left open.
The one document with every number, its evidence and the audit's checklist is
build/archive/m2/arcade/MAP2_TRUTH.md (git-ignored: it quotes the original's tables); the tools are
tools/mamewalk.lua (`make walk`, `make walk2`), mametick.lua, mameobjtrace.lua, mamevan.lua,
mamerefute.lua and their readers. What follows is what is new or corrects the entries above (each
corrected in place and dated). Sources: REA (assembly of task_19, obj_step3, obj_step5, obj_09_leap,
obj_range_back, stage_tune, timer_tick, shot_fly, solid_draw, explosion_spawn, sprites_build and the
routines named), the program's data, the HuC6280's listing (build/mame/subram.dasm), MAME 0.289's
driver source, and the MAME runs under build/m2/arcade/.

**The machine's settings and the tick.**
- MAME's defaults for `robocop` (dec0.cpp:1369-1387; $30C004 reads $FF7F): Player Energy Medium (40),
  Difficulty Normal ($30C004 & $0C = $0C), Brink Time Normal. On Normal energy_by_difficulty returns
  at once: every enemy has its record's energy (map 2: $09 8, the van 12; map 1's ED-209 22). The
  port's captures of 2026-11-06 to 11-12 forced Easy. Enemy projectiles are scaled too ($768A: x 1 on
  Easy and Normal, x 1.25 Hard, x 1.5 Hardest). Exactly (REA $768A, fid2 2026-11-14): the speed byte
  plus its half (Hardest) or its quarter (Hard), asr.b each, so 22 becomes 27 on Hard and 33 on
  Hardest; every projectile of proj_spawn ($6FB2, 16 callers) but type 7, the lobbed grenades of $25
  ($BD90) and $2A ($C142); the grenade $1E is an object (grenade_spawn), never scaled. MAME on Hard
  (build/m2/arcade/refute/hard, map 2; build/m2/fid2/mame/r1h, map 1): the thugs, gunmen, street thugs
  and throwers spawned with 2 and killed in two steps, the bullets 5.0625 px a tick across, 6.75 down,
  (3.586, 4.746) diagonal, the van's shell 27/22 of Normal's too. The port plays Hard since fid2 (the
  user's choice): tools/spawnlist.py --diff, the Makefile's DIFF. The grace after a continue ($FFB54F) is $80 ticks,
  $60 with Brink Time Less. No DIP changes RoboCop's losses.
- task_19 runs, for each live object: its handler (obj_run_c while it bounces, obj_run_b while +$23
  bit 2), its age, obj_after, then steps 2-5 unless it is dying, then step 6, also in the kill's
  tick: a type $01's cry comes in that tick, and a kill and a touch in one tick pay the points twice
  (MAME: 1,600 for a bike, 400 for a $01). A thug that dies of its own touch pays its points.
- task_19 reads the count of live objects once: an object made during the loop into a slot ahead (a
  grenade, an explosion, a passenger) takes a count and the table's last live object skips that tick
  (31 object-ticks lost in a 2,143-tick walk, 107 in another). The arcade's own accident.
- The play loop runs the tasks only when the VBL has taken the last sprite list: a tick that outlasts
  its two frames costs four. Map 2 runs 28.72 ticks a second but in its last stretch before the boss
  point: 21.7 there (19.0 with every enemy alive: 23-27 objects and up to 17 projectiles). A tick
  overruns with 30 or more objects plus projectiles in a fifth of the cases, with 34 or more in most.

**The start, the clock, the continue.**
- Every map but 1 starts with the gun's draw: stage_tune's step 0 sets $FFB3CA bit 0, step 1 is
  shutter_open ($2658: sound $30, 58 frames inside the round's second tick, no task meanwhile), step
  2 waits for the draw and then sends the tune. The draw is 9 steps of 4 ticks (table $17D00), sound
  $4A at tick 4; the bit is set for 35 ticks; task_19 runs in the first of them (the tune's step is
  1) and returns for the next 34: the objects stand still on ticks 2-35. The tune comes at tick 37,
  control at tick 38: $4A 65 frames and the tune 131 frames after the $30, at a tapped start, at a
  real arrival from map 1 and after a continue alike. Before the first tick the screen shows the
  intro text, then PLAYER 1 and READY? alone (no HUD, no scenery) for 73 frames.
- A clock second is 58 frames (57 counted, the second taken on the frame after). The clock runs from
  the round's first tick.
- A continue (player_restart): his place, the camera, the objects and the spawn pointer kept, the
  projectiles and the grenades cleared, the score zeroed, the clock full, weapon 0, the gun drawn
  again, the tune from its start ($38 when $FFB3CD is not 0).
- Map 2's texts (decoded): the intro "Disturbance in old town." (row 10) / "Restore law and order!"
  (row 12); after the clear "ROBOCOP upholds the law." / "Order is maintained." / "BONUS" "20000" /
  "Standby for next call.", then the 20,000 points; the next round is the bonus round.

**The spawner.**
- Map 2's list is 68 records ($DFD8-$E637), every one taken, in order, in every walk (28 objects at
  most). 12 records carry the first action $FF (not 11). The record's byte 11 (+$20) is read by no
  instruction of the program (two masked searches of $2000-$1FFFF; only obj_02_again copies it).
- spawn_voice's count $FFB552 is cleared by stage_setup and obj_new does not add to it: $45 at
  records 14, 26, 41 and 56.
- obj_margins confirmed in play: 128 for most, the thrower 144 across, the pair 64 down.

**Who is in front.** The last entry of the sprite RAM is on top ("Sprite priority", corrected). From
back to front: the solids, list 1, lists 2 and 3, list 5, the lifts, RoboCop, the enemies'
projectiles, his shots, list 4. So the rubble and railings ($0A, $0B), the explosions and the HELP
bubble are over every sprite, RoboCop is over every enemy of lists 1, 2, 3 and 5, the crates and
pickups under everything. Within a list a higher slot is in front (task_05 walks the table
forwards). obj_draw holds each list to 191, 131, 131, 84 and 191 entries.

**The enemies' bullets on RoboCop** are the HuC6280's test ($2261-$2334), with three tables that sit
in maincpu.bin (the HuC address + $B570): the projectile's box by type and direction (a pistol or
submachine-gun bullet across: half 8 x 2; straight down: 2 x 8; diagonals 4 x 4 offset 4 px), his
body's box by pose, and his loss by type (2 for types 1 and 2, 4 for the van's shell, 30 for the
sniper's). $CADA, read as the bullets' box until now, is the bombs' (projectile type 4).

**The touch** (obj_step5, read whole): the 24-tick pause +$36 is counted only while the object has
its touch bit, RoboCop is not knocked back and the object is not bouncing, and it is cleared
whenever the touch bit is clear: the hostage taker, who has the bit only while he shows himself,
touches again 13 ticks later in play. Type $09's own loss is skipped. A type whose touch_bounce is
exactly 0 ($03, $04) both knocks him back and bounces.

**Map 2's types** (beyond the entries above, corrected in place):
- $01: the first action $FF hides him for his wait, then frames 13-16 show 5 ticks each (he steps out
  of a doorway of the scenery), the script at S + 21 (+ the wait - 1); action 11 is never turned at
  the camera's range (obj_range_back loads back what it had just negated); gun 2's fire action lasts
  17 ticks (bullets at its ticks 0, 3, 6, 9); variant 2's action 7 kneels 9 ticks and fires from the
  kneel. Type $01 has no hit flash.
- $02: the rise is 4 + 4 ticks; gun 2 bursts at the aim + 14, 17, 20, 23, then every 60; gun 1 at +
  24, + 74, + 134, then every 60; record 44's replacement comes 24 ticks into his death with energy 1
  on every Difficulty; a killed gunman has no hop.
- $1D and $1E: a throw every 50 ticks; the grenade is a target from its first tick (100 points shot
  or touching him, 0 when it ends by itself after 16 ticks of roll); the thrower's box is low in
  frame 5.
- $05: in action 5 it jumps when the cell 72 px ahead at its y is $81-like (a crate, a drum, the
  bar) or RoboCop is within 72 px; the turn lasts 5 ticks; in action 6 it jumps each $181 cell ahead.
- The solids: a crate's pickup comes 8 px lower with one explosion 24 px lower; type $C is a red
  drum (300 points) that flies off 12 px a tick across and 6 up with no explosion (solid_draw skips
  its debris); crate 7 at (816, 463) is reached by a crouched punch only (MAME: 41 standing presses
  fire over it); pickups give 30 rounds and wait 320 ticks, then blink 192 (the word at +$12); a
  crate that holds an item and its pickup show a blinking "ITEM" marker (cells $165, $166) once he
  is within 63 px (solid_item_mark $1A2BC).
- Weapon 2: one shot alive, damage 4, not spent on a hit (each object once, +$2A), no ground test.
  Weapons 0 and 1: a shot is also spent where its point enters $81 ground (shot_fly), in silence.
- $11: a target 10 ticks after its trigger; its hit box and its ground box ($281) are the same;
  weapon 0 and 1 shots never hurt it and get sound $1D only when they rest just short of it.
- $03 and $04: he is a target for 63 ticks in a row; a show, fire and recoil is 21 ticks; he backs
  off 36 px; the cycle is 159 ticks with RoboCop still. She can be shot only while he hides and only
  if his walk-in counted 25 ticks in view (+$38): not with RoboCop where the camera leaves him. The
  release: $4F, + 6 energy, 1,000 points, her run's frames every 2 ticks. A shot hostage: every hit
  costs RoboCop 3; her death takes 1,000 points off the score (score_sub $1F3A), shakes both layers
  4 px for 30 ticks (task_0f) and holds RoboCop 49 ticks in state 2 (frame $20), sound $47.
- $09: energy 8 on Normal; the leap's rise is 18, 17, 16, 15, 14, 12, 11 ... (peak 158 px, 43 ticks,
  233.8 px across); the attack is 63 or 64 ticks with $13 on both ticks of each frame 11; he backs
  away facing RoboCop; a hit changes nothing but his energy and a 2-tick flash.
- $0C: its turning line is x0 - 72 = 1544 and it rocks between about 1445 and 1546 (a swing of 107
  ticks without a flip; four flip chances a gun cycle, the coin $FF8008 bit 0); a shell at its 97th
  tick and every 81; the voice $4D at its ages 48, 112, 240 (vehicle_voice $3494, also type $16; type
  $22's ages are 80, 144 and 272: JY1, REA $3594 and MAME); hit at the window only (a straight shot
  from the ground passes 3 px under it; a jump shot or weapon 1's rising shot hits); its touch costs it 1 too; the whole van flashes; no death script: at
  0 it pays 1,000, and from the next tick is neither hit nor touched; it stops at x 1439 with $19
  and $1A in one tick, the door opens 8 ticks later, a passenger comes 40 ticks after the stop and
  every 33. A passenger (obj_run_b) walks right 16 ticks at 2 px a tick 24 px above the street (not
  hit, list 2), falls 8 ticks (list 5) and runs its own handler from its 26th tick. The riders never
  come down; the second has a pistol (a bullet every 31 ticks), the first bursts every 35.
- The end: $FFB3CD = 4, $FFB76F = 8 and no live object with +$23 bit 1: the clock stops, the
  projectiles and grenades go; the van, its riders and the map's other enemies stay. End states at C
  + 1 (the holster), C + 65 ($4C), C + 111 (STAGE CLEAR, $3B), C + 272.

**An explosion** ($0E) shows 11 ticks (frame 1 one tick, 2-6 two each; 10 when its slot is ahead of
its maker's), palette 4, list 4 (the front), sound $25.

### The projectiles: their cells' places, the flash at ED-209's gun, their order in the list (fx71, 2026-12-30)

- **V (REA `ed209_gun_flash` $BF52): the flash at ED-209's gun.** `task_14` ends each projectile whose first word is $0502 (type 5 with +$01 = 2: ED-209's shells) by a call of $BF52, after its
  picture or its spark ($74A6). While +$25 is set and +$24 is under 2 it draws the record $3AC74[(+$26 - 1) x 2 + (+$24)], palette 4, at the shell's first place (+$18, +$1A), mirrored as the shell:
  +$26 is the gun's frame (1 across, 2 the slope, 3 down), +$24 the picture (0: four or five cells, 1: one to three). The other projectiles' flash is $389CE's, one cell, while +$1E counts.
- **V (MAME, round 1, 9,000 ticks, 349 shells): the first picture is there in the first tick of every shell, none in the second, the second picture in the third.** One shell struck him in its first
  tick: the flash stayed, in its first picture, for the four ticks of the spark.
- **V (the same 349): a shell's first place** from ED-209's is $BE06 by his frame and $BE26 by the gun's, to the dot. In his frame 1: 53, 44 and 29 before him, 69, 52 and 36 above his feet, for the gun
  across, on the slope and down.
- **V (MAME, rounds 1 and 2): where the cells stand.** An enemy's projectile, its spark and its flash have their cell from (-7, -7) of their place (5,561 bullets, 1,289 shells, 1,653 sparks and 1,733
  flashes that stood alone; six sparks between two projectiles left out). RoboCop's shots have theirs from (-8, -8): weapon 0 (209), weapon 1 (202) and weapon 2 (below).
- **V (MAME, rounds 1 and 2): their order in the list.** The gunmen's bullets (25,310), ED-209's and the van's shells (7,609), their flashes and sparks come after RoboCop's cells: they are in front of him.
  A grenade ($1E, an object) comes before him: behind him. The flash at ED-209's gun comes after its own shell: in front of it.
- **V (REA $1583E; MAME, round 2, a run with weapon 2 in his hand): weapon 2's shot**, the double one that goes through the enemies (`shot_frames`[2], one record in every frame of its flight): two halves of
  16 x 16 one after the other up, down and across; on every slope two entries of 16 x 32 side by side, of which 23 x 24 dots are drawn. Up, both slopes up and across, in 190 ticks: the list's cells and no
  other, from (-8, -8). Three directions share each slope's picture.

### Not measured yet

- The levels after the attract play's part of level 1. They need a play-through method: inputs
  from Lua plus a found "power" variable. (Maps 2-7 were walked, or started near their bosses, with
  the stage tap on 2026-11-12: above.)
- A breakdown of the game's own work by task.

## Inferred (to be verified)

- **Video:** the three BAC06 layers serve as one 8×8 text layer and two 16×16 layers, with a
  12-bit palette. This comes from MAME's dec0 video code, not from `-listxml`. To be confirmed by
  the layer structures in REA, and by captures with layers switched off.
- **Protection = collision.** The HuC6280's uploaded program is the hit test of one box (the
  player's shot, by its shape index DPRAM[6]) against the enemy list. The 68000 fills that list
  and reads the hits back. The bootleg `robocopb` runs without the HuC6280, so that work fits on
  the main CPU. On the MSX it is ordinary game logic.
- **Sound tick:** timer 1 at $F4 is 12 × 80 µs, about 1 kHz. Whether the music sequencer advances
  on every tick is to be measured.
- (Refuted 2026-11-13: "the game queues sound commands and sends them from the VBL tasks". snd_send
  $199A writes the latch at once: "The sound requests" above.)
- **A shooting bonus.** `stage_text` ($1A7E4) has texts 7-9, chosen by a score ($FFB4EA ≥ $100,
  ≥ $50, else) when $FF8000 bit 4 is set. In `main_loop`, that bit selects the frame loop that
  waits one VBL instead of two. This looks like a bonus stage with a rating; how many there are
  and where they come is still to be read.
- **Sprite entries:** an MXC06 entry is one column of 1, 2, 4 or 8 cells of 16×16 (MAME's video
  code), so 30 entries can cover more than 30 cells.
- **Maps 2-7 and the bosses (2026-11-12; the facts above, "Maps 2-7, the bosses, the palettes and
  the tunes"):**
  - (Settled 2026-11-13, "Map 2's truth": the hostage is in front of her taker because task_05
    walks the table forwards and a later sprite entry is on top; the van's 1,000 points are paid by
    obj_damage at energy 0.)
  - (Settled 2026-12-18, JY1: the junk slab's hop flag, +$31 bit 1, is written by his punch and by its own touch, not by his
    shots; $12 above.)
  - $1B's frames 1-8 are the rollers at the ends of map 4's conveyor deck (JY1: they are; the deck carries whoever stands on
    it, "The belts" above).
  - $1C's bomb rises about 75 px in 28 ticks, falls for about 22, and lands about 70 px away on flat
    ground (computed from its speeds).
  - $1F keeps aiming and firing out of view (it has no view test); proj_spawn drops a shell whose
    muzzle is out of the camera's window.
  - The projectile table $FF983C is the HuC6280's list of DPRAM[$11] 40-byte objects (30 entries:
    prot_send_objects' 1,200 bytes).
  - (Settled 2026-11-13: $3494 is `vehicle_voice`, sound $4D at three ages of the van, the crane cab
    and the tracked vehicle, not the ENEMY bar's refresh.) The wrecking ball's chain radius changes
    on conditions in
    $A3EC-$A454 (not read); the ball swings past the horizontal (its y range in MAME).
  - $3D ($1DC04) is the name entry's tune; FUN_9D76's palettes serve a scene outside the maps' play.
  - $27 is Dick Jones, the kidnapper of the OMNI president ($28).
  - (Settled 2026-12-18, JY1: a $22 group's destruction scores 3,400: 2,000 at its energy 0 and, a tick later, 300 for each
    rider still there and 800 for the two claws, unless he has had these at an escape; the arm pays nothing. MAME: j4x, ticks
    1500-1501 and 1995-1996.)
  - ED-209's type-5 shells look like the turrets' red streaks ($38992), not growing fireballs (the
    ledger's ED-209 entry contradicted: to recheck on an ED-209 capture).
  - (Settled 2026-11-13: the Difficulty table, "Shared tables and rules" above.)

**Map 4's magnet $21, run time (F7t1b, 2026-11-22; MAME tools/mameobjtrace.lua and tools/mamewalk.lua, V).** Record 3
(x 487): the drop starts at its spawn (y 511), 17 ticks at +12 (to 715), then 26 ticks at -8 (to 507), then 17 down
(to 711) and 25 up (to 511): a 43 + 42 tick cycle, y mod 8 always 3 or 7. Sound $12 ($932C) at each drop's start.
+$27 is 3 down, 1 up. Its records' +$28 is 1, and the shown sprite list puts its cells $6A2-$6A4 before RoboCop's:
it is behind him. The rollers $1B (v1, x 567): frames 1, 2, 3, 4 in turn, a step every 5 logic ticks (once 6 in
the walk), the first at its spawn's tick.
