# The whole port's ROM budget (2026-11-11)

The question (the user, 2026-11-11): will the complete port, all six stages, fit a 2 MiB ROM? 2 MiB
is the Konami SCC mapper's limit (256 banks of 8 KiB): there is no larger size for this medium.

**Answer: yes, with two economies that cost no quality. They are required: without them the game sat exactly at the limit, and since test58 (below) it is a few banks over.**
With the formats stage 1 uses today the whole game comes to about 256 banks (2.00 MiB, no margin).
With the two economies below it comes to about 218 banks (1.70 MiB): 38 banks (300 KiB, 15 %)
of margin. (2026-11-12, with every type of maps 2-7 and every boss priced: about 212 banks, 205-227;
the last section.)

## Method (`tools/rombudget.py`, reproducible: `make budget`)

Everything is measured from the arcade's own data and priced at what stage 1's conversions actually
cost on the MSX (its blobs in build/conv):

- **Play fields.** Each stage's front and back layers from the 68000 program's block maps
  (docs/ARCADE_ANALYSIS.md, "Level maps"), joined as the port joins them. A joined 16 x 16 cell is
  the front tile alone where it is opaque, the back tile where the front is empty, else the pair.
  The count is an upper bound (two pairs may look alike). Stage 1 gives 371 against the port's 412
  (its props, crates and V9958 cells): the other stages get the same 11 % extra.
- **Objects.** Every type's frame set (the table at $38194), each frame rendered from the sprite
  ROM; a record shared by two types counted once. Frames over 8,000 box pixels are drawn in the
  play field (as ED-209), the others in hardware sprites (as the thugs).
- **Prices.** Hardware-sprite enemies: ENE, 90,112 bytes for about 108,300 box pixels (types 01,
  2B, 02, 1D and the composites 05, 0E, 06): 0.83 bytes a pixel, both facings included.
  Play-field pictures: ED-209, 63,488 bytes for 88,928 pixels (80 %, both facings, its gun and
  smoke): 0.71 bytes a pixel.
- **Sound.** All 55 commands with sound, 54 s, in the effects' format: 8-bit PCM at 7,849.9 Hz,
  6,144 bytes a bank (the MSX Pico+'s B800h rule leaves the last 2 KiB of each bank unused). Stage
  1's 31 commands take 40 banks today. The 13 tunes ($31-$3D) at stage 1's size per tick.

## The stages (measured)

| Stage | Size (px) | Joined tiles | Front / back tiles | Types it spawns |
|---|---|---|---|---|
| 1 | 1536 x 256 | 371 (port: 412) | 320 / 60 | 01 02 05 07 19 1D 2B |
| 2 | 1280 x 512 | 279 | 279 / 0 | + 03 04 09 0A 0B 11 |
| 3 | 1536 x 768 | 128 | 128 / 0 | + 0F 12 13 15 |
| 4 | 1792 x 512 | 273 | 169 / 60 | + 08 1A 1B 21 |
| 5 | 1536 x 256 | 184 | 139 / 14 | + 17 1C 1F |
| 6 | 512 x 1024 | 126 | 126 / 19 | + 18 |

The spawn lists by stage: the table at $DB0C ($DB28, $DFD8, $E650, $F160, $F748, $FF40). Bosses
and children come from code (type $2C, ED-209; the big types $25, $2A/$2D and $22 are in no list).

Not a ROM matter, but found here: stages 2, 3, 4 and 6 also scroll **vertically** (512 to 1,024
pixels high; stage 6 is a vertical stage 512 wide). The engine scrolls one 256-line page today.

## The budget (banks of 8 KiB)

| Part | Banks | Basis |
|---|---|---|
| Code: fixed 2, RAM 1, far 6, sound 1, stage logic 2 | 12 | stage 1: 6 |
| RoboCop's sprites (all his frames) | 12 | measured |
| HUD | 1 | measured |
| Tiles: about 1,511 for the six stages | 24 | counted |
| Maps (a bank a stage) and spawn lists | 9 | stage 1: 2 |
| Enemies in sprites: 317,638 box pixels | 32 | every type, at stage 1's price |
| Big objects and bosses in the play field: 472,534 pixels | 41 | at ED-209's price |
| Composites, props, effects outside the frame sets | 20 | stage 1: 10 |
| Sound effects: all 55 commands, 54 s | 69 | stage 1's 31: 40 |
| Tunes: the 13 | 8 | stage 1's 2: 9,219 bytes |
| Front: title, story, attract, bonus stage, ending | 28 | stage 1's: 10 |
| **Total, the formats as they are** | **256** | **2.00 MiB** |
| The effects' unused 2 KiB a bank, holding the tile strips | -17 | |
| Play-field pictures kept in one facing, mirrored when loaded | -21 | |
| **Total with the two economies** | **218** | **1.70 MiB** |

## The two economies

1. **The effects' banks' last 2 KiB.** The effects' PCM fills 6,144 bytes of each bank: with bank 3Fh
   at 9000h the MSX Pico+ answers B800h-BFFFh with the SCC's registers, so the player never reads
   there. A tile strip (16 tiles, 2,048 bytes: the tile cache's unit) fits each of those holes
   exactly, read with the bank at 8000h (9800h-9FFFh is plain ROM in any bank but 3Fh). The 69
   effects banks hold 1,104 tiles: most of the game's. No quality lost; fewer distinct banks in use,
   which also helps the Pico+'s bank cache.
2. **One facing for the play-field pictures.** The VDP cannot mirror, so ED-209 keeps both facings'
   cells in ROM and loads the other facing's when it turns. Mirroring a cell's bytes while loading
   it (each row reversed, the two pixels of each byte swapped through a 256-byte table) halves
   these pictures in ROM, at the cost of slower loads at a turn. No quality lost.

## Reserves, if a later stage needs more

- The hardware-sprite enemies in one facing too, mirrored at their upload (about -15 banks; costs
  the upload time each tick, to be measured on the Z80).
- The tiles run-length coded per strip (about -6 banks; costs the cache's loading time).
- The voices' PCM at a lower rate (about -10 banks; costs some clarity: the user's decision).

## Uncertainty

The tiles, the stages' sizes and the sound are counted. The enemies and bosses are priced at stage
1's rates: a stage with more colourful enemies needs more sprite layers, so allow 10-15 % either
way there. The bonus stage, the ending and the composites outside the frame sets are estimates
(28 and 20 banks). With the economies the margin, 38 banks, covers that uncertainty about twice.

Each new stage's real cost will be added to this table as it is converted.

## Measured since

**test58 (2026-11-11).** The ROM is 1 MiB: 125 of its 128 banks in use (stage 1, the whole front,
stage 1's 31 effects and its tunes). The front's pictures and film take 26 banks (title 4, story 6,
BEST PLAYERS 4, the attract's film with the title's entrance 12: tools/msxfilm.py) of the 28
allowed for the whole front, and the bonus stage and the ending are still to come. At the story's
price (a full-screen picture about 1.5 banks) they need an estimated 4-10 banks, so the front ends
at about 30-36 banks: 2-8 over its line. The totals become:

| | Banks | MiB |
|---|---|---|
| The formats as they are | 258-264 | 2.02-2.06: over the limit |
| With the two economies | 220-226 | 1.72-1.77: 30-36 banks of margin |

A further reserve found in test58's ROM: about 137 KiB of padding at the ends of partly used banks
outside the effects' 2 KiB holes (each object starts a bank of its own: banks 43-52 are half
empty). Packing the later stages' objects recovers part of it.

**test59 (2026-11-11).** The ROM is 2 MiB now: the attract's five sounds took the effects to 52
banks (64-115), the tunes' blob to 3 (the attract's $31), and the front's blobs moved past the
effects (TITLE 116, STORY 120, BPP 128 after the SCC bank 127 skipped, BPD 131, FILM1 132, FILM2
136-143). In use: about 144 banks of 256 for stage 1 and the whole front; the projection above
stands (the attract's sounds were counted in the 55 commands' 69 banks).

**Map 7 (2026-11-11).** The game has seven maps, not six (docs/ARCADE_ANALYSIS.md, "The game has 7
maps"). The table above leaves map 7 out: about 202 joined tiles (3.5 banks) and a map bank, plus its
types ($27, $28 and the ED-209 variant $25, about 100,000 px). With the economies the projection
becomes about 226-232 banks of 256. It is re-measured when the stage descriptor exists (step F3 of
docs/FULL_PORT_PLAN.md).

**Map 2 converted (2026-11-11).** Its palette came from MAME in its play (`make stagepal STAGE=2`), its
play field from the program's maps (tools/levelmap.py: no back layer, black under the front), the
conversion with stage 1's entries 1-7 (RoboCop's sprites shared) and the flash's 15 fixed
(tools/msxlevel.py): 80 x 32 cells, 274 distinct tiles (35,072 bytes, 4.3 banks; the projection's 279).
Its palette awaits the user's look (build/msx/ROBOCOP_ARCADE_stage2_palette.png).

## Measured: test80 (2026-11-12), and the projection with the real numbers

The user's order (2026-11-12): "Preste atenção no orçamento da ROM. Não podemos ultrapassar os 2MB!"
Every build now prints the banks that hold data (tools/mkrom.py: "ROM budget").

**test80: 144 banks of 256 hold data, 112 are empty** (60-62, 119, 126-127, 149-254; bank 255 holds
only the boot guard's 8 bytes).
- Of the used banks, 31.8 banks' worth is padding at bank ends:
  - the effects' 2 KiB holes (52 banks, by design: the MSX Pico+'s B800h rule);
  - each blob starting a bank of its own (banks 43-52 half empty, map 5's map and spawn list a bank
    each).

**To come, at the formats used today** (the night's real sizes for the maps and the tunes):

| Part | Banks |
|---|---|
| Maps 2, 3, 4, 6, 7: tiles as strips (5, 2, 4, 2, 3) | 16 |
| Their maps' words (1, 2, 1, 1, 2) and spawn lists (a bank each) | 12 |
| The other maps' tunes (the music blob from 3 to 10 banks: $35 10 KB, $37 15 KB, $3A, $39) | 7 |
| The new enemy types in sprites (the 32 projected, stage 1's 11 in) | ~21 |
| The bosses and big objects in the play field (the 41 projected, ED-209's 8 in) | ~33 |
| Composites, props, lifts, shutters (the 20 projected, 10 in) | ~10 |
| The other effects (the 69 projected, 52 in) | ~17 |
| The bonus rounds and the ending | ~7 |
| **Total** | **~123: over the 112 empty banks** |

**The economies are required, before the content that needs them:**

| Economy | Banks saved | When |
|---|---|---|
| E1: the maps' tile strips in the effects' 2 KiB holes (a hole holds one strip of 16 tiles, read at 8000h: 9800h-9FFFh is plain ROM in any bank but 3Fh) | ~16 (the new maps' tiles need no bank of their own) | before maps 2-7 go in |
| E3: small blobs packed several to a bank (maps' words, spawn lists, the front's small ones) | ~8 | with maps 2-7 |
| E2: play-field pictures in one facing, mirrored while loaded (ED-209 included) | ~21 | before the bosses |

**With the three: ~78 banks to come against 112 empty, a margin of ~34 banks (13 %).** The reserves
stay as above (sprite enemies in one facing about -15, tiles run-length coded about -6, the
voices' rate about -10: the user's call).


## E1 done: test81 (2026-11-12)

**test81: 134 banks of 256 hold data, 122 empty** (test80: 144). The tile strips no longer have banks
of their own: tools/mkrom.py places each map's strips (2 KiB, 16 tiles) in free 2 KiB slots and
writes their places (build/rom/strips.inc, a bank and an offset a strip). stage_set copies the
map's table into RAM (st_strips, 64 bytes), and tc_load reads a strip's bank and offset from it
(4 T more a tile load).
- The slots, in this order:
  1. the room after the blobs below the effects (stage 1's own data: banks its play selects anyway,
     so its strips add few new banks to a cartridge's page cache);
  2. the effects' 2 KiB holes (the B800h rule);
  3. the music's holes (its 6 KiB pages);
  4. the room after the blobs above the effects;
  5. whole banks after the last blob, 4 slots each, only when the others run out.
- Never in a code bank, a bank whose low 6 bits are 3Fh, or bank 255 (the guard's tag). Each slot
  is checked empty before a strip goes in.
- Map 1's 26 strips: 17 in the room after its own blobs (banks 2, 26, 28, 36-38, 45-47), 9 in the
  effects' holes (64-72). Map 5's 11: holes 73-83. 44 slots stay free for the other maps' 62 strips.
- The pictures are unchanged: map 1's 75 frames exact on the five machines, map 5's frames exact.

**E3 is mostly done by E1.** The room after each blob, in whole 2 KiB slots, now holds strips, so
packing the small blobs several to a bank would win only what is left under 2 KiB a blob. It is
dropped unless a later count needs it.

## Measured: test88-test89 (2026-11-12)

- test88 (maps 1, 2, 3 and 5): **139 banks of 256 hold data, 117 empty.** Map 2 took 2 banks (its
  words, its spawn list) and 18 strips in free slots; map 3 3 banks (its words, 9 KiB, and its spawn
  list) and 8 strips.
- test89 with map 4 too: 142 banks, 114 empty (its words and spawn list; 16 strips in slots).
- The free 2 KiB slots run out with maps 6 and 7 (15 left after map 4 against their 20 strips):
  mkrom then takes whole banks after the last blob, 4 strips each (about 2 banks).
- Maps 6 and 7 to come: about 2 banks each (words, spawn list) plus those strip banks, so about 147
  banks with every map's scenery, against the projection's line for maps 2-7 (16 + 12 = 28 banks
  from 144): the economies hold.

## The research of 2026-11-12: costs by map and type, and the total

From the w1 reports (build/archive/w1/, git-ignored). The tunes and the car were measured with mkrom
in the research's folders; the rest is estimated at stage 1's prices with one facing stored.
docs/FULL_PORT_PLAN.md, section 8, has each type's way.

**Measured.**
- test89 (maps 1-5's scenery, stage 1, the whole front, 52 effects banks): 142 banks of 256 hold data.
- **The map tunes:** the music blob grows from 3 to 10 banks (81,920 bytes; tunes 1-5 byte-identical;
  every bank's last 2 KiB empty, the B800h rule). As `--blobhi` it sits at banks 144-153, and RAM2,
  FAR, FAR2 and FAR3 move down to 46-49: 149 banks hold data, and the music's 6 KiB pages leave 22
  free strip slots. `--blob` would fit too, but `--far` banks must stay below the sound bank 63:
  blobhi keeps banks 50-62 for the type code.
- **The police car in maps 2-5:** 104 more tiles (6 strips) go into those free slots (16 left), with
  2,304 bytes of V9958 rows inside the maps' own banks and 288 bytes of light data: still 149.
- **Map 2's five new sounds** ($13 0.77 s, $19 0.36 s, $1A 0.55 s, $4D 1.26 s, $4F 0.68 s): 28,451
  bytes, 4.7 effects banks. **$27 and $29** (maps 5-7): about 16 KB, 3 banks.
- **$1C** (maps 5-7) is missing from tools/rombudget.py's count: its draw uses its own pose table,
  not the $38194 sets. 7,543 opaque and 15,360 box pixels, priced below.

**One facing** (the user's decision 6: every new type stored in one facing and mirrored by code). The
arcade's left pictures are exact mirrors of its right ones, so nothing is lost.
- New sprite types: the projection's ~21 banks become about 11 (inferred from stage 1's measured
  ratio: its 204 pictures share only 19 of their 1,427 pool entries between the two facings).
- Play-field pictures: the bosses' costs below are already one facing. ED-209's own blob in one facing
  (E2) saves 3.9 banks; the bike's would save 3 (not counted). Both only if the mirrored loads give
  today's pixels: their look is frozen.
- Stage 1's sprite enemies stay in both facings (their look is frozen); one facing would save 4.8
  banks there.

**Palette option A** (docs/FULL_PORT_PLAN.md 8.6): one conversion of the shared objects for maps 2-7
against a pinned core of 4 entries, about 10 banks (sprites 6.5, RoboCop's flash set 1.3, shots and
bullets 0.1, the field gunman in palettes 10 and 8 1.5, the grenade and the crates' explosion 0.4, the
bike remapped by a 16-byte table while loading 0); about 18 with both facings. Option B, each map its
own conversions: about 48 banks, over the margin.

**The new types, one facing (estimated):**

| Map(s) | Types and banks | Banks | Code (KiB) |
|---|---|---|---|
| 2 | $03 0.8; $04 1.2 (4 dress palettes); $09 1-1.5; $0A, $0B 0.4 and $11 0.45 (tiles, in strips); weapon 2 under 0.1; the van $0C 1.4; the mirror tables 0.06 | 5.3-5.9 | 6-7 |
| 4 and 3 | $08 0.3; $0F 1.5-1.75; $12 0.05; $13 0.4; $15 up to 0.6; $1A 1.2; $1B 0.25-0.5; $21 under 0.1; the lifts 0.1 | 3.9-4.9 | 7-8 |
| 5-7 | $17 0.1; $18 0.1; $1C 1.0; $1F 0.06 | 1.3 | 2.2, plus the shared still and mover code |
| The bosses of maps 3-7 | $16 0.4-0.6; $14 and its chain 0.1-0.2; $22 with $23, $24 and the riders 0.8-1.9; $29 0.5; $2D 3.7; $2C v2 and $2A v2 0 (shared); $25 3.5; $26 0.3; $27 0.5; $28 0.4-0.7 | 10.5-12 (+7 if maps 5 and 6's robots need their own colours) | 12-13 |

**The total against the 2 MiB (256 banks):**

| Part | Banks |
|---|---|
| test89 | 142 |
| The map tunes as --blobhi (measured) | +7 |
| The police car in maps 2-5 (measured: in the music's holes) | 0 |
| Maps 6 and 7's scenery: words, spawn lists, their strips past the free slots | about +6-7 |
| Palette option A | about +10 |
| Map 2's types | about +5.5 |
| Maps 3 and 4's types | about +4.5 |
| Maps 5-7's types | about +1.3 |
| The bosses of maps 3-7 | about +11 |
| ED-209's blob in one facing (E2) | -3.9 |
| The type code (about 30 KiB in far banks 50-62) | about +4 |
| The other effects (the projection's; map 2's 4.7 and $27/$29's 3 measured among them) | about +17 |
| The bonus rounds and the ending | about +7 |
| **Total** | **about 212 (205-220); up to about 227 with second conversions for maps 5 and 6's robots** |

That leaves a margin of about 30-50 banks of the 256, against the 2026-11-12 projection's ~34: the
one-facing rule and option A's single conversion pay for the new content. The reserves stay as above
(tiles run-length coded about -6, the voices' rate about -10: the user's call).

## Measured: the maps 2-7 set (2026-11-13)

Option A with red, converted (`make m27`, build/conv/m27; docs/FULL_PORT_PLAN.md section 6, "C"). The
ROM does not hold it yet (the engine's step wires it): these are the files' sizes.

| File | Bytes | Banks | What |
|---|---|---|---|
| enemies2.bin (the blob EN2) | 57,344 (53,904 used) | 7 | the enemies in one facing: 14 entries, 136 pictures, 946 sprites: $01 in palettes 8, 12 and 10; $02 in 8, 12 and 10 with the bursts' gun; $2B; $1D; $05; $0E; $06 |
| robocop_delta.bin | 16,384 (11,648 used) | 2 | RoboCop's maps 2-7 set beside stage 1's blob: a head (2,470 bytes), 50 of his 252 records (6,145), 62 new sprites (2,976) |
| field.bin, field8.bin | 12,288 each (71 of their 96 lines used: 9,088) | 3 as one blob, 4 as two | the gunman up high's atlas in the object palettes 10 and 8, both facings |
| boom.bin | 2,604 | 1 with the grenade | the crates' explosion |
| gren.bin | 1,024 | | the grenade |
| bike_remap.inc | 16 (code data) | 0 | the motorcycle: stage 1's 6 banks, recoloured while loading |
| **The set** | **101,932 (87,356 used: 10.7 banks)** | **13** | |

- Against the estimate of about 10 (the research's option A: 6.5, 1.3, 0.1, 1.5, 0.4, 0): 13 banks as
  blobs, each from a bank's start; their tails leave room for about 5 of E1's 2 KiB strip slots (EN2's
  1, the delta's 2, the explosion's and grenade's 2).
- What the formats saved: the enemies in both facings (the w4 study's form) took 12 banks without
  $05, $06 and $02 in palette 12, EN2 takes 7 with them (one facing; its pool starts right after its
  records, which alone saves a bank). RoboCop's whole maps 2-7 set is 12 banks, its delta 2. A
  conversion of the bike in maps 2-7's own colours would be 6 more.
- Still to choose in the engine's step: the two atlases as they are, or one facing each (docs/F5_DESIGN.md
  2.4): the 8 right-facing pictures of a palette are 2,995 bytes with their widths made even, against
  12,288, so both palettes would fit one bank instead of 3; that form needs an atlas layout of its own
  (today's has 6 of its 16 pictures at an odd x and 12 of odd width) and its loader's table.
- Map 2 under its own palette with the police car: 297 tiles, 19 strips (the ROM's map 2 today, under
  stage 1's palette and without the car: 274 tiles, 18 strips): one more 2 KiB slot.
- The total's line "Palette option A: about +10" becomes +13 (measured); the projection moves from
  about 212 to about 215 banks.

## Measured: map 2's look (2026-11-14)

The maps 2-7 set in the ROM for map 2 (tools/mkrom.py --m27, msx/far4.asm x_map_set; build/archive/m2/
look/look.md): 148 -> 169 of 256 banks hold data (TAG=93 lab build l2).

| Blob | Banks | What |
|---|---|---|
| EN2 | 7 | the enemies in one facing (EN2MAPS = M27MAPS = 2) |
| SPD | 2 | RoboCop's delta, its records' banks rebased by mkrom for the place it got |
| FL27, FL28 | 2 + 2 | the gunman's atlases, object palettes 10 and 8 (two blobs: each from a bank's start; their tails hold E1's strips) |
| BM27, GN27 | 1 + 1 | the explosion, the grenade |
| BK27 | 2 (6 until R12: three set-facings a bank since) | the motorcycle's own conversion (the rider in olive: the option closest to the arcade's map 2; the recolour table's 0 banks left a grey rider) |
| map 2's scenery | 0 | 19 strips with the car (18 before) in E1's free slots (43 left) |
| **In all** | **+21** | |

- Against the 2026-11-13 measure (+13, the set without the bike): +6 the bike, +2 the atlases and the
  explosion with the grenade as four blobs (two as one blob each would save them: a reserve of 2 banks,
  their loaders then reading from an offset). The projection of the whole port moves from about 215 to
  about 223 (213-238): under 235, the bike's conversion and the four blobs (8 banks) being the first
  things to take back (the table, one facing: the reserves below) if the reserves are needed.

## The rule while the port goes on (2026-11-14, told to the user)

Room r1's build: 148 of 256 banks hold data (1.16 MiB), 108 empty. The projection of the whole port
stays about 215 (205-230).

- Each map's step measures its real cost when it is finished, and this projection is redone with
  the measured number.
- If the projection passes 235 banks, the lossless reserves come first, before the next map:
  - the tiles run-length coded;
  - stage 1's sprite thugs in one facing, mirrored at upload (the same pixels);
  - the bike in one facing;
  - the front's pictures compressed (title, story, films; an estimate of -7 to -14, not measured).
- Only if that is not enough is the user asked about the voices' lower rate.
- No content is cut to fit.

## Measured: the fidelity step fid2 (2026-11-14)

RoboCop's holster laid out together (tools/msxsprites.py coherent_layouts: no pixel the arcade keeps
changes colour between its frames) no longer shares sprites with the draw's frames ($2F-$37: 206 of its
296 until then): the pool 1,341 -> 1,545 sprites, the blob SPR 12 -> 14 banks, and the blobs after it two
banks later. **171 -> 173 of 256 banks hold data** (TAG=93 lab build t3; build/archive/m2/fid2/fid2.md).
Laying the draw's frames out the same way would likely share most of them again (inferred, not measured)
and end the draw's own changes between frames (293 pixels), but those are frozen pictures: the user's call.

The user (2026-11-14), after the previews: "não gostei dos novos sprites dele sacando ou guardando a
arma. mantenha como estava". The holster's layout is reverted (the commit after 3a3e026): RoboCop's
blob is stage 1's approved conversion again, SPR 12 banks, **173 -> 171 of 256**. The draw's frames
were never changed.

## Measured: R7, room for map 7's president (2026-11-27)
- **Before** (f12c9, 97bbc7f): the M7_ON 1 ROM with $28 did not build: the far banks reached bank 256 (254 is the last
  usable); tile strips 167, 2 slots left. M7_ON 0: 239 of 256 banks hold data, the last far bank 239.
- **After** (r7): M7_ON 1 with $28 builds, the last far bank 250: **4 banks spare**; 250 of 256 hold data; strips 167,
  0 slots left. M7_ON 0: 236 of 256 hold data, the last far bank 236.
- **How:** the play-field atlases FLD, FL27 and FL28 (loaded once at a map's start, the display off) as zero-run streams,
  2 banks to 1 each (tools/zxpics.py field, msx/far15.asm zr_vram); KD27's zero tail cut (its 2 slots to the strips: a
  strip bank less). None of C3's boss pictures loads behind black. Report: build/archive/m2/room/r7.md.

## Measured: V9990 edition, m2i3, map 2's police car (2026-12-13)
- **Before** (main d057a34, product ROM a6b29089): **254 of 256 banks hold data**, banks 253 and 255 empty. Map 2's own
  cells (V9C5-V9C7, 64 cells a bank): 1,274 of 1,280 slots in 20 banks (V9C7 in 244-247), V9P2 (map 2's layers' columns)
  in 248-252.
- **After** (m2i3): the car's 15 cells take one more bank: map 2's own cells 1,289 in 21 banks (V9C7 in 244-248), V9P2 in
  249-253. **255 of 256 banks hold data**; bank 255 is the only one empty.
- **Bank 255 holds no product data:** OPFXSD 1.18 loads 255 banks, and a bank whose low bits are 3Fh puts the SCC at
  9800h-9FFFh when it is mapped at 8000h-9FFFh. The poison lab build (V9K_POISON=1) takes the highest free bank under
  the guard (254), and bank 255 when none is left (tools/mkrom.py).
- **The ROM is full.** Any later step that needs a bank must first make room (packing or sharing), not take one.

## Measured: V9990 edition, m2j, map 2's van, round 1 (2026-12-13)

- No bank changed: FAR8 (msx/van.asm, bank 34) is 4,818 B (4,799 before). 255 of 256 banks still hold data.
- The van's Way A pictures (round 2, m2j2), measured by tools/v9k/m2j/v9vana.py: the body and both wheel frames, 150
  patterns, 4,800 B raw, 1,682 B with ZX0; the door's frames come on top. The room: V9C7's last bank (248) has 7,040 B
  free (55 cell slots), reached by tools/mkrom.py --blobtail (V9ZT's way).

## Measured: V9990 edition, m2j2, map 2's van in layer A (2026-12-13)

- V9VN (tools/v9k/m2j2/mkv9van.py, `--blobtail V9VN=V9C7`): 2,296 B at the end of V9C7's last bank (bank 248, from
  9708h): B0_L5's colours (45 B), the flash's (21 B), the two wheel frames' grids (2 x 220 B) and the van's 150 patterns
  as 5 ZX0 streams (1,790 B, a row of 32 patterns each). Bank 248 keeps 4,744 B free (37 cell slots) for m2j3's cells.
- FAR33 (bank 59): 7,796 B, 400 B free (m2j2's Way A: 1,274 B). FAR8 (bank 34): 4,821 B (+3). Page 0's map 2 code: 9 B
  left before M2OS (17ABh-17B3h). 255 of 256 banks still hold data.

## Measured: V9990 edition, m2j3, map 2's van: its sprites and its door (2026-12-13)

- **Bank 248 (V9C7's last):** V9C7 4,224 B (33 cells: the 9 m2i3 left there and m2j3's 24, tools/v9k/m2j3/m2j3_extra.py: the
  window gunman's two frames, his flash, the smoke's four), then 449 B free, then V9VN 3,519 B from 9241h to the bank's
  end (m2j2's 2,296 B and the door's VV_DOOR, 1,223 B: frames 1 and 2 as 15 and 22 cells laid over the scenery's).
- **V9H2 (banks 16-22, build/v9k/game2/lo7.bin):** map 2's set gains 7 records (1233-1239, M2_VAN = 3070); banks 16-21
  differ, bank 22 and BIKE (23) do not. Map 2's data only: never mapped on map 1 (m2j3's map 1 lane, maps.txt).
- **FAR33 (bank 59):** 8,093 B, 99 B free (+297: vv_spr, vv_part, vs9). **FAR8 (bank 34):** 5,441 B, 2,751 B free
  (+620: vn_flist, vn_sort, the door's vn_dstep, b7). Page 0: unchanged (9 B left before M2OS). FAR30 and FAR34: not
  touched (m2r4's).
- 255 of 256 banks still hold data. zcost against main's e7769e56: 0 bytes outside the classes.

## Measured: V9990 edition, m2r5, STAGE CLEAR on maps 1 and 2, the change's closing (2026-12-13)

- **FAR34 (bank 60):** 4,643 B, 3,549 B free (+969 B from main's 3,674 B):
  - STAGE CLEAR's code: sc_arm, sc_off, sc_rest, sc_hud, sc_cell, sc_swp, and the two entries FAR_AT+24 and +27;
  - its data: the six cells' masks, 288 B (tools/v9k/m2r5/mksclr.py, build/v9k/game/sclr.inc), the pens by map and the
    three colours, 17 B;
  - m2_rec, map 2's end into m2_over's record tail: 0 B (a label, and a jump for a jump).
- **FAR2 (bank 28):** 7,277 B, 915 B free (+32 B from 7,245 B). ecl_v9 at the bank's end, after every older byte:
  the sound, then STAGE CLEAR's arming with the jingle, and map 1's closing set-up (ECL_V9S, 25 VBLs) taken from
  the wait before the shutter's event. x_ed_clr's call keeps its 3 bytes (its operand changes).
- **RAM:** SC_ST, SC_PH and SC_T at 3CA0h-3CA2h (msx/v9k/v9ram.inc; 3CA3h stays free). No VRAM area: the cells go
  into the part-1 slots of HUD blocks 3-8, which no map shows.
- Bank 248 (V9C7's last) keeps its 449 B. 255 of 256 banks still hold data. No far bank is over 8,192 B: the largest
  is FAR30, unchanged, at 8,185 B.

## Measured: V9990 edition, m2j4, map 2's solids' flash and the van's coin (2026-12-13)

- **FAR33 (bank 59):** 8,122 B, 70 B free (+29: ds_sol's dso_ent, the solid in its hit's flash through G_ON's green copies).
  Every label past ds_sol moves by 29 B (vv_spr 0BD6Bh -> 0BD88h); the labels before it do not.
- **FAR8 (bank 34):** 5,441 B, unchanged in size: the van's coin seed reads g_tick, not vbl_count (the same `ld a,(nn)`).
- No other bank changed in size; 255 of 256 banks still hold data.

## Measured: V9990 edition, m2h4, map 2's weapon 1 boxes, the broken crate's wall, the punch's spark (2026-12-13)

- **FAR6 (bank 32):** 7,645 B, 547 B free (+214 B from 7,431 B), all in m2h3's map 2 tail (from m3_sbx on; no byte
  before it moves): w1_img (weapon 1's four box lists and their pointers by direction, 83 B with W1_GO's code), m4_tk,
  m4_w1on, m4_sbx, m4_brk, m4_bfl and m4_pc.
- **Page 1, the turbo R's RAM copy:** w1_img's copy at 5800h-5852h on map 2, inside robo_sprites' room (57E7h-586Eh),
  which the V9990 edition never runs (msx/frame.asm's picture returns before its call; robo_sprites' run count 0 on every
  course); shot_hit's sth_pb (667Bh, 3 B) is patched there and put back off map 2. No ROM byte of page 1 changes.
- No other bank changed; 255 of 256 banks still hold data; the largest far bank stays FAR30 at 8,185 B.

## Measured: V9990 edition, m2k5, map 2's top HUD group off the hit flash's entries (2026-12-13)

- **FAR33 (bank 59):** 8,148 B, 44 B free (+26: M5_T0, the top group's pen table of both parts, 18 B, and m3_top's
  remap of both parts' cells by RRD in place of m2k's hc_rm loop for part 1). Every label from m3_top on moves by 26 B
  (vv_spr 0BD88h -> 0BDA2h); the labels before M5_T0 (0B832h) do not. m2k3's LOW runs grow inside their 64-byte
  alignment (stretch D 60 B, E 66 B: +4, +2), so m2k3_nib keeps its place (0B180h); GMAP3's 16 B change in place.
- **V9H2 (bank 16, map 2's head):** the swap runs' MID is 52 B (+7: 13 writes in 6 runs for 14 in 1); the blank's runs
  keep their layout (SC_MID_OFF 159). SW_LOW 443, SW_CAR 509, SW_LT 538 (+7 each); the area still ends before V9_GLYPH
  (578). Map 2's data only.
- No other bank changed; 255 of 256 banks still hold data. zcost against main's 9ff85963 (W/main_logs/zc_new15):
  banks 16 and 59 differ, FAR33's 2,077 B all in class m2k3; 0 bytes outside the classes.

## Measured: V9990 edition, m2pf2, map 2's logic made cheaper (2026-12-13)

- **FAR6 (bank 32):** 7,723 B, 469 B free (+78 B from 7,645 B): S1, m3_sbx's early miss (m5h_far, m5_far, m5_miss:
  +49 B); S2, sdt_go's far objects passed at once (+16 B); S3, x7_run's free blocks and blocks of another type passed
  without x7_one's call (+13 B). FAR6 is never mapped on map 1 (m2a_watch's maps by page on the map-1-only courses), so
  the bytes it moves (from sdt_go on) cost map 1 nothing.
- No other bank changed; 255 of 256 banks still hold data; the largest far bank stays FAR30 at 8,185 B.

## Measured: V9990 edition, m2y, the V9958's column job off the van's RAM (2026-12-14)

- **FAR6 (bank 32):** 7,799 B, 393 B free (+76 B from 7,723 B): m4_w1on's tc_get hook (49 B: tgi_img's copy, tc_tile's
  FFFFh fill, the jp TG_GO with the interrupts' state kept) and tgi_img itself (27 B), copied at map 2's first solids
  tick to TG_AT (5853h-586Dh, robo_sprites' room in the turbo R's RAM copy of page 1, after m2h4's w1_img: 1 B left
  before rs_s8). FAR6 is never mapped on map 1 (m2a_watch's maps by page on TLC, I and IS: bank 32 at A000h 0 times).
- msx/tiles.asm: a comment at tc_get's first instruction (the patch site); no byte changed.
- No other bank changed (zcost.py against W/main_logs/zc_new18: only bank 32 differs, 0 bytes outside the classes);
  255 of 256 banks still hold data; the largest far bank stays FAR30 at 8,185 B.

## Measured: V9990 edition, m2pf3, map 2's store order and the door's step after vn_init (2026-12-14)

- **V9H2's head (banks 19-21, map 2's STKEY and records):** 654 keys swapped in place (tools/v9k/m2d/mkv9map2.py
  store_swaps, tools/v9k/m2pf3/p3_keys.json): a key that cell_up sent by the CPU, the most sent first, takes the place of
  a store key no course loaded, with the same flips; the records' pieces renamed. No size changes (2,606, 1,983 and
  1,861 bytes differ in banks 19, 20, 21); V9_NSTORE stays 1,552.
- **FAR33 (bank 59):** 8,155 B, 37 B free (+7: vs9's guard, the door's step only from ED_PH 2). Every label from vr0 on
  moves by 7 B (vv_spr 0BDA2h -> 0BDA9h).
- No other bank changed; 255 of 256 banks still hold data; the largest far bank stays FAR30 at 8,185 B. zcost against
  main's 92ed5662 (W/main_logs/zc_new18): banks 19, 20, 21 and 59 differ, FAR33's 751 B all in class m2k3; 0 bytes
  outside the classes.

## Measured: V9990 edition, m2tf, the door's patterns and the break's order (2026-12-14)

- **FAR8 (bank 34):** 5,441 B, unchanged in size; 8 bytes differ (vn_dstep's four `ld de,VD_P0` operands: msx/van.asm
  VD_P0 1972 -> 2048).
- **FAR33 (bank 59):** 8,157 B, 35 B free (+2: d3_scl2's push de / pop de around ds_sol, now after list 4). Every label
  from ds_vvs on moves by 2 B (ds_sol 0B556h -> 0B558h, vv_spr 0BDA9h -> 0BDABh, vv_front 0BD93h -> 0BD95h).
- No other bank changed; 255 of 256 banks still hold data. zcost against main's 8c21b197 (W/main_logs/zc_new20): banks
  34 and 59 differ, FAR33's 2,858 B all in class m2k3; 0 bytes outside the classes.

## Measured: V9990 edition, m2ts, round 2's start: the store's keys under T in the intro's frames (2026-12-14)

- **FAR34 (bank 60):** 4,751 B, 3,441 B free (+108 B from main's 4,643 B; the 1,500 B the brief gave m2ts beside m2tg:
  108 used). msx/v9k/v9text.asm: fl_tfree (T's rows without the intro's glyphs on one black pattern), fl_tseti and
  fl_tsn (fl_tset split so that the names go in before the display is on), fl_key's chain (the store's end, then keys 0
  to FL_IK0 - 1, then FL_IK1 to FL_TKEY - 1), fl_go's and fl_d4i's ranges. Every FAR34 label from fl_key on moves.
- No other bank changed; 255 of 256 banks still hold data; the largest far bank stays FAR30 at 8,185 B. zcost against
  main's d20900d7 (W/main_logs/zc_new21): bank 60 only; 0 bytes outside the classes (bank 60 is never at A000h on map 1
  before ED-209's death: m2a_watch's maps on TLC, I, IS and tloff).
## Measured: V9990 edition, m2tg, map 2's crowd gate (2026-12-14)

- **FAR24 (bank 50):** 7,040 B, 1,152 B free (+2,412 B from 4,628 B), all past map 1's last byte (0B214h): map 2's
  reserves, 1,606 B (tools/v9k/mkv9game.py write_cr4_reserves2, appended to build/v9k/game/v9cls.inc after map 1's
  tables), then map 2's gate, 806 B (msx/v9k/v9gate.asm g2_gate on). Inside map 1's old length only v9g_gate+5's 6 bytes
  differ (A15Bh-A160h: `jp g2_gate` and three nops in the no-gate path, which map 1 never runs).
- **FAR8 (bank 34):** 5,525 B, 2,667 B free (+84 B from 5,441 B): vt_xs2 and its call in vt_set's D1 wait (map 2's van
  only; every label after the call moves).
- No other bank changed; 255 of 256 banks still hold data; the largest far bank stays FAR30 at 8,185 B. zcost against
  test 44's 8c21b197 (W/main_logs/zc_new20): banks 34 and 50 differ; 0 bytes outside the classes in the renderer's
  banks and the fixed code.

## Measured: V9990 edition, m2tg2, map 2's crowd gate, the second round (2026-12-14)

- **FAR8 (bank 34):** 5,539 B, 2,653 B free (+14 B from 5,525 B): vt_xs2c at the bank's end (B595h, past van_tab.inc).
  vt_set's D1 block keeps its 29 B (a jr over 6 free bytes), so no FAR8 label moves.
- **FAR24 (bank 50):** 7,040 B, 1,152 B free, unchanged. Item 1's code (g2_cid, g2_live, g2l_one, g2_blks) assembles
  only with G2_GROW 1 (+205 B: 7,245 B).
- FAR34 and msx/v9k/v9ram.inc untouched. No other bank changed; 255 of 256 banks still hold data; the largest far bank
  stays FAR30 at 8,185 B. zcost against main's 344b0961 (W/main_logs/zc_new23): bank 34 only; 0 bytes outside the
  classes.

## Measured: V9990 edition, m2ts2, round 2's start: the opening's store keys after it, no snd_init in the next round's restart (2026-12-14)

- **FAR34 (bank 60):** 4,917 B, 3,275 B free (+166 B from m2ts's 4,751 B; the 1,350 B the brief gave m2ts2 beside m2tg2:
  166 used). msx/v9k/v9text.asm: m2s_arm, m2s_tick and m2s_send (the store's rows under C and D sent 8 keys a picture
  through m2_hud after the round's opening, with cell_up's CU_NST at the next key owed), m2_sh0's round path (no vo_store),
  fl_hook's M2S_K reset, fl_rs's skip of snd_init on the next round (RTX_MODE 4). Every FAR34 label from fl_rs's flr0 on
  moves.
- **RAM:** msx/v9k/v9ram.inc M2S_K (2 B, 0F17h): the top of scn_tab's room, map 2's RAM past M2H_S (a build check).
- No other bank changed; 255 of 256 banks still hold data; the largest far bank stays FAR30 at 8,185 B. zcost against
  main's 7e92fb18 (W/main_logs/zc_new22): bank 60 only; 0 bytes outside the classes (bank 60 is never at A000h on map 1
  before ED-209's death: m2a_watch's maps on TLC, I, IS and tloff).

## Measured: V9990 edition, bn2, the shooting bonus round (2026-12-18)

- **Fixed code (bank 0):** 16,382 of 16,384 B, unchanged.
- **FAR9 (bank 35):** 8,102 B, 90 B free. The MSX2 edition's drawing of the round is out of the V9K build;
  msx/v9k/v9bonus.asm is in: the texts, the loader, the round's interrupt routine and the sprite table's code (both copied to
  RAM), the pictures, the tune's speed (66 B).
- **FAR34 (bank 60):** 8,182 B, 10 B free: msx/v9k/v9bflow.asm, the way in from map 2's end and out of the round.
- **FAR2 (bank 42):** unchanged in the product; +35 B in D4 builds (the 3 key at START).
- **The sound bank (bank 63):** 6,086 of 6,088 B, the same size: four rows of sfx_tab ($02, $0C, $23, $2B).
- **Tails that held 0** (mkrom --blobtail): V9F1 in bank 25 (SPN): $23, 5,056 B at A400h-B7BFh; V9F2 in bank 214 (S5): $0C
  and $2B, 4,210 B up to B7BFh; bn1's V9BT, V9B1, V9B2 and V9B3 in banks 222, 216, 227 and 224, as in its entry of
  docs/V9990_PLAN.md (20,940 B).
- **RAM:** nothing new of the maps'. The round uses C000h-CCFFh and D100h-DFFFh, where no map and no front lives in the
  front's mode 3 (msx/v9k/v9bonus.asm's head), and page 0's FB_T0 (2 B on RTX_KEY's, free then).
- 255 of 256 banks hold data, as before; the OPL4's streams did not move.

## Measured: V9990 edition, jy2, the room for map 4 and the maps after it (2026-12-18)

- **21 of 256 banks are empty** (255 held data before): **4-13** (10 side by side), **155-164** (10 side by side) and 255
  (the last bank: a card that holds 255 banks does not have it, so no product's data goes there). **20 for map 4's data.**
- **The later maps' V9958 pictures out** ("@" stubs of the Makefile's V9K recipe, their readers gated): BS4 (map 4's boss, 3
  banks), CRN3 (map 3's), RB5 and BMB (map 5's robots and bombs), BS5 (map 5's boss, 3), M26 (map 7's missile): 10 banks.
- **RoboCop's V9958 blob SPR cut to its head** (tools/v9k/jy2/sprhead.py): 2,470 bytes at their old place in bank 3 (the index,
  the lookups the rules read, the shots), its other 11 banks free: 10 for data, one for FAR35. Bank 3 has 5,722 bytes free.
- **FAR35 (bank 14), map 4's code:** msx/v9k/v9map4.asm, 692 of 8,192 B. A far bank among the blobs (`--blob
  FAR35=!file.asm`), because the far banks' row ends below the sound's bank; it is assembled last and calls FAR30, FAR31,
  FAR33 and FAR34 by their labels (build/rom/farNNx.inc, written by tools/mkrom.py).
- **Nothing moved:** the Makefile's `ROOMA=~10` and `ROOMB=~10` (tools/mkrom.py: a room, N empty banks kept where a blob was)
  keep every blob after them at its bank, and the OPL4's streams at theirs. Only RTX (the rounds' texts, 1 bank) moved, from
  160 to 154, so that 155-164 are in a row. A later map's blob takes a room's place: `--blob NAME=file --blob ROOMA=~(10 - n)`.
- The room alone (3de8fde0): 224 of the 256 banks byte-equal to test ROM 54's build. The others: the 22 empty then, RTX's, its number
  in FAR7 and FAR9 (3 bytes), five bytes never run in FAR10, the number of BMB in a routine never run in FAR18, and the code of
  maps 3 and 5-7 (FAR22, FAR23, FAR25, FAR26, FAR27).
- With round 4's way as well, 214 of the 256 banks are byte-equal to test ROM 54's D4 build. The other 42: the 21 empty ones, the
  SPR head's (3), RTX's (154), FAR35's (14) and the code of FAR2 (the 4 key, D4 builds only), FAR5 (2 bytes: the lift's and the
  presses' V9958 jobs return at once), FAR6 (9 bytes: the hostage's taker, JY2 in docs/V9990_PLAN.md), FAR7, FAR9, FAR10, FAR11,
  FAR12, FAR14, FAR18, FAR19, FAR22, FAR23, FAR25, FAR26, FAR27, FAR30 (77 bytes), FAR31 (48) and FAR34 (61). The page-0 code of
  map 4 lies in three old rooms of zeros (hc_rm's, MP_TAB's, mp_desc's), so no label of maps 1 and 2 moved.
- **Step jy5's three banks (2026-12-18).** FAR36: map 4's rules and its gate (msx/v9k/v9gate4.asm). R4S, two banks of ROOMB's: map 4's sounds $26 and $0E
  (tools/v9k/jy5/mkr4sfx.py; only A000h-B7FFh of a sound's bank can be played, so the two take 12,224 B of it and $26 loses its last 60 ms, under -30 dB).
- Free code room now (bytes up to C000h): FAR35 7,500; FAR27 5,285; FAR15 5,188; FAR12 4,527; FAR13 4,301; FAR19 3,759; FAR29 3,199;
  FAR21 3,175; FAR25 2,898; FAR20 2,817; FAR8 2,653; FAR32 2,589; FAR14 2,544; FAR16 2,335; FAR22 2,321; FAR7 2,291; FAR10 2,235; the
  rest under 2,200. The V9990's own far banks are full: FAR30 7, FAR33 4, FAR34 10.
- zcost against W/main_logs/zc_new40: 0 bytes of map 1's code outside the sites and the set-up.

## Measured: V9990 edition, nf0, the room for round 5 (2026-12-19)

- **Free whole banks: 46, 48, 52, 213 and 223-227 (five side by side), and two with a rule:** 159 from its byte 64 on, 254 but for its last 16 bytes. 90,032 bytes in eleven banks; before this step 159 was the only one known.
  - 52, 46 and 48 were FAR26, FAR20 and FAR22, the boss banks of the code's maps 5, 6 and 7, which nobody can play in this edition yet.
  - 213 and 223-227 held the grids and spawn lists of those maps (blobs M5 to M7, S6, S7; S5's bank, 214, keeps the bonus round's V9F2).
  - Bank 159 begins with the last 64 zero bytes of round 4's sound $0E (msx/sound.asm ps_refill reads them in the bank after blob R4S): they must stay 0.
  - Bank 254 holds msx/guard.asm's tag at 1FF0h, read once at power-on, and nothing else.
- **No bank of a blob moved.** Three packed files did, each to another bank's end, where its loader finds it by name: the bonus round's V9B2 (from 227 to bank 3, behind SPR's head) and V9B3 (from 224 to 37, behind FAR11's code), round 4's V4TD (from 226 to 162,
  behind FAR38's code). The bonus round's sprites are cut into V9B1 and V9B2 at another row for that (tools/v9k/bn1/mkv9bonus.py TAIL_MAX).
- **The ends of the effects' banks: 120,832 bytes,** the last 2 KiB of banks 64 to 122, which cannot be played. Streams lie there one after another with no gap and are unpacked in place by msx/v9k/v9tail.asm: no RAM, 58 bytes of code more than round 4's unpacker,
  6 % more time on the FS-A1ST.
- **How a step takes room** (the Makefile, above the rom rule; mkrom finds the place, names it in rom.inc and stops when there is none):
  - `V9R5BANKS`: code (`FARn=!file.asm`, the next number) and data read in play (`NAME=file`, its banks side by side; `NAME=file,FIRST,N` for a part of it). Bank 254 goes last, to an item of up to 8,176 bytes;
  - `V9R5BANK0`: the same for what begins with 64 zero bytes, the only kind that bank 159 takes;
  - `V9R5TAILS`: ZX0 streams (`NAME=file.zx0`: NAME_BANK, NAME_AT, NAME_LEN).
- **The crane's two sounds (nf5, 2026-12-19):** $1C (the ball at its lowest point, 6,080 bytes) in bank 254, $1B (the chain let out, 4,700 bytes) in FAR42's bank, 48, at A564h-B7BFh, the end of what the effects' window plays: FAR42's code (1,204 bytes now) must end before A564h
  (`--fartail`: tools/mkrom.py stops the build). Since then a piece of data of known length takes the short bank 254 first when it fits, so that the whole banks stay for code. Both are whole but for $1C's last 50 ms, under -33 dB (tools/v9k/nf5/mkr5sfx.py).
- Round 5 as nf2 and nf3 have it on 2026-12-19 takes four banks of code, five for the head (40,803 of 40,960 bytes), one for the tile maps and about 20 KB of the ends.
- **How a map comes back when its round is built:** take its number out of `V9LATER` in the Makefile (`V9LATER ?= 6,7` brings map 5 back). Its grid, its spawn list and its boss bank then stand at their old banks again, and what `--fill` had put there goes elsewhere by itself,
  if the room is still enough. The six lists pack to 7,471 bytes (tools/zx0.py: M5 1,353, M6 2,362, M7 2,229, S5 549, S6 513, S7 465), if a later round would rather have them from the ends of the effects' banks.
- Looked at and left: BIKE, SPN and ED (round 1 reads all three in play); FAR21 (bank 47: round 2 runs its cg_trim, msx/vscroll_far.asm lv_trim); FAR28 (bank 54: rounds 2 and 4 call it in play). In a V9990 build both hold mostly code that never runs:
  gated, each would have some 7.9 KB of room for code (an estimate: not built).

## Measured: V9990 edition, hv1, every map drives the V9990 as map 1 does (2026-12-21)

- **315 bytes in six banks** differ from test ROM 58 (D4, plain): 23 write masks at their places (banks 1, 35, 56, 60), STAGE CLEAR's colours (bank 60), the van's copies (banks 34, 59). No other routine moved.
- FAR34 (bank 60): sc_pal, 72 bytes at B950h, in the zeros before BFF0h; 1,624 of them are left.
- FAR33 (bank 59): the arena's copies (msx/v9k/v9vanr.asm), 116 bytes at A57Fh, in the zeros before m2k3's part (AC00h); 1,549 of them are left.
- FAR8 (bank 34): vd_row, 31 bytes at B5A3h, past the bank's tables: 5,570 bytes now, 574 left up to B800h.

## Measured: V9990 edition, om0, the room for round 7 (2026-12-22)

- Test ROM 64 (round 6): 255 of 256 banks hold data; 99,310 bytes of the effects' banks' ends are left.
- **14 whole banks are free: 123-125 (three side by side) and 132-142 (eleven).** They held the title and the attract's film, which are ZX0 streams at the effects' banks' ends now (`V9ZTAILS` in the Makefile, after
  round 5's; docs/V9990_PLAN.md, OM0). **62,476 bytes of the ends are left.**
- 126 and 143, the last banks of the two pictures, stay: their ends hold V9ZT (map 2) and V4TE (map 4). A room whose blob had a `--blobtail` keeps its last bank by itself (tools/mkrom.py). Before those streams 2,818
  and 3,931 bytes are empty.
- No bank of any blob, far bank or `--fill` item moved; the OPL4's streams are where they were. Bank by bank against test ROM 64 only the front's code (29, 41), the ends of 74-92, the two pictures' own banks and the test's
  number (26, 56) differ: the rounds are the same bytes.
- Code: FAR3 (bank 29) 8,056 of 8,192 bytes; FAR15 (bank 41) 3,405, so 4,787 are left there.
- **What could give more room later:** the tunes with copies from further back (MUS: 7 to 8 banks), map 2's patterns V9P2 (4 to 5), the parts of ED (bank 15) and BIKE (23, 24) that round 1 does not read, cells that nothing
  reads (195, 231), code of the MSX2 edition that never runs here (about 9 banks, spread over many): estimates, not built.

## Measured: V9990 edition, om2b, round 7 drawn from its own data (2026-12-23)

- **Round 7's banks** (`V9R5BANKS`, `V9R5BANK0`, `V9R5TAILS` in the Makefile): the head `V9H7` 132-136 (its records, cells and tables), the tile maps `V7M` in bank 46, the code FAR45 to FAR49 in 137-141, seven streams (`V7CE0`, `V7CE1`, `V7FRO`, `V7BPN`, `V7BO0` to `V7BO2`:
  43,252 bytes) at the effects' banks' ends.
- **Left in the ROM: one whole bank, 142 (since om4s, below, 138), and 19,224 bytes of the ends.** Rounds 8 and 9 need more: what could give it stands at the end of om0's list above.
- **Left in round 7's code:** FAR45 (page 0's pieces, the loader, the flow) 810 bytes, FAR46 (the boss's drawing) 8,188 before step om5b (since om4s, below, 5,120 in two pieces), FAR47 (the gate, the ticks' rules) 3,265 at B118h, FAR49 (this round's own drawing and its quick HUD) 5,088.
- **Page 0 in a picture (segment 9):** `M7_R1` 1 byte, `M7_R2` 14, `M7_R3` 14; the boss's rooms `M7_R5` (432) and `M7_W5` (64) are step om5b's.

## Measured: V9990 edition, om4s, the spikes' sound over two banks (2026-12-23)

- **One whole bank is free: 138.** FAR46 (the boss's) moved from it to 142, the bank before 143; nothing else moved: against the build before, only bank 63 (the row $29), 137 (FAR46's number in map 5's list), 138, 142 and 143's first 3,931 bytes differ.
- **$29, 6,939 bytes, over two banks** (`--span V7S=FAR46:...` in the Makefile's `V9R7SPAN`): 3,008 at the end of what the effects' window plays of FAR46's bank (AC00h-B7BFh; AC00h-B7FFh with the 64 bytes that the
  player may read past it) and 3,931 at the start of bank 143, which `--blobtail V4TE` had kept and left empty there. The player goes from the one to the other by itself (msx/sound.asm: past B7BFh on from A000h of the next bank).
- **FAR46's code has A000h-ABFFh and B800h-BFFFh, 5,120 bytes** (`ds 0B800h-$` before the second part). tools/mkrom.py stops the build when it reaches between them, and says so by name. `--span V7S=FARn:...` with another
  of the round's one-bank codes moves the sound's first part there.
- What a later sound could take the same way: bank 126's start (2,818 bytes, before V9ZT), with bank 125's end.

## Measured: V9990 edition, oc0, the room for round 8 (2026-12-23)

- **12 whole banks are free: 173-179 (seven side by side), 39, 47, 58, 126 and 138** (before this step 138 alone), **and 91,967 bytes of places for packed streams:** 72,743 in the ends of other banks, 19,224 at the effects' banks' ends.
  Round 8 asks for 12 banks and 45 KB.
- **No bank of the rounds moved.** What went, and where it is now:

| Bank | Held | Now |
|---|---|---|
| 173-179 | map 1's patterns, the first seven banks of `V9P`, which nothing but a set-up reads | seven ZX0 streams, `V1P0` to `V1P6`, 16,547 bytes (banks 131, 45, 41, 213, 124, 42, 213: `V9PATS`) |
| 126 | `V9ZT`, map 2's streams | cut anew (tools/v9k/oc0/mkpat.py), each whole in one bank: `V2P0` 4,763 bytes (24), `V2P1` 4,280 (38), the list and the short ones `V9ZF` 963 (42): `V9PIECES` |
| 58 | FAR32, the front's layer | the end of FAR15 (bank 41) |
| 39 | FAR13, the ending as the V9958 draws it | out by a switch, below |
| 47 | FAR21, maps 6 and 7's cage as the V9958 draws it | out by the same switch; cg_trim, the one routine of it that a round runs (round 2), stands at FAR2's end (msx/cagetrim.asm) |

- **How a step takes the room** (the Makefile, above the rom rule: three lists, empty at this step, after all the lists of the rounds before; oc2 and ocs, below, fill the first):
  - `V9R8BANKS`: whole banks. Code `FARn=!msx/v9k/x.asm`, the numbers going on from FAR49; data `NAME=file`, its banks side by side, NAME_BANK the first. The longest item takes 173 on;
  - `V9R8BANK0`: the same for what begins with 64 zero bytes (tile maps);
  - `V9R8TAILS`: ZX0 streams, `NAME=file.zx0`, unpacked by msx/v9k/v9tail.asm's ldt from NAME_BANK and NAME_AT, as `V9R5TAILS`. tools/mkrom.py takes the smallest place that holds a stream whole, in the list's order, so one more at the end moves none before
    it; what no place holds goes over the effects' banks' ends. It prints the banks and places left.
  - Tried with contents of round 8's size (five codes, a head of five banks, tile maps, a grid, ten streams of 46 KB): all in, no bank left, 45,887 bytes of places left, and nothing but empty bytes of the ROM before it is written.
- **The places** (`V9ROOMS`; a place's name and its first byte, so that the code or data before it can still grow up to there; mkrom stops by that name when it does more):

| Bytes | Bank, from | After |
|---|---|---|
| 20,480 | 144-153, 9800h each, one run | the ten banks of tunes, whose pages are 6 KB |
| 5,120 | 2, 8C00h | round 1's map |
| 4,672 and 4,352 | 171, 8DC0h; 170, 8F00h | round 1's head (`V9H`) |
| 4,096 and 4,096 | 160, 8D00h; 157-158, 9800h each | FAR36; round 4's sounds |
| 2,816 | 122, 8D00h | the last bank of the effects |
| 2,560 each | 51, 40, 26, 9600h | FAR25, FAR14, the RAM's code |
| 2,304 to 1,920 each | 34, 129, 123, 53, 52, 33, 162, 43, 161 | FAR8, the story, FAR43, FAR27, FAR26, FAR7, FAR38, FAR17, FAR37 |
| 807 in all | 42, 45, 213, 41, 38, 24, 131, 124 | what the streams of this step left |

- **A far bank that is out, and how it comes back.** `V9FAROUT ?= 13,21` in the Makefile, as `V9LATER` for the maps: take the number out and the bank stands where it stood, byte for byte test ROM 66's (tried: each alone and both). Nobody else has its place yet;
  once `V9R8BANKS` has taken it, the item goes to another free bank by itself, and mkrom stops when there is none.
  - **FAR13, the ending** (msx/far13.asm, tools/msxending.py): 3,891 bytes, bank 39. In it: the arcade's six states with their times, the credits' lines and their colours, the moves of the skyline. Its one caller, msx/far9.asm x_bonus for round 10, is not reached in
    this edition: the game ends before it. Its picture (blob END, 12,878 bytes packed) was not in this edition's ROM before either.
  - **FAR21, the cage** (msx/far21.asm, msx/cagevdp.asm): 5,017 bytes, bank 47. While it is out msx/pvload_far.asm lv_load returns at once: maps 6 and 7, whose cage would call it, draw theirs on the V9990.
- **Against test ROM 66 these banks differ:** 24, 38, 42, 45, 124, 131, 213 (streams in their empty ends; in 45 also lv_load, 7 bytes), 28 (FAR2: cg_trim at its end and its call), 29 (FAR3, the front: 8,083 of 8,192 bytes), 41 (FAR15: 5,115 bytes of code, then a stream), 56 (FAR30: the
  set-up's reader of the patterns, 121 bytes), 26 (the test's number); 39, 47, 58, 126 and 173-179 are empty.
- **What could still be had, for round 9 and the ending** (measured where a figure stands, none built; in the order in which I would take them):
  - `STORY` and `BPP` (banks 128-130, side by side): ZX0 streams already, 22,210 bytes, read by the front alone (msx/far15.asm zj). As `--stream`s they give three banks for 22 KB of the places. The price: zj must go from 9FFFh to 9800h of the next bank as ldt does, and the
    story's and BEST PLAYERS' clocks must be held to the frame. With `BPD` (131, 5,194 bytes, plain, four readers in the front and the name entry) a fourth;
  - the MSX2 edition's code, bank by bank, the way FAR21 went (its living part to another bank's end, `if` round its callers): in 24 games by chance through rounds 1 to 7, FAR25 ran 20 bytes (a table of returns), FAR11 20 and gave 402 to be read, FAR4 235, FAR14 417, FAR12 902, FAR17 1,077.
    Those six live in about 3 KB: up to five banks. What a game by chance does not reach must be read in the source, and round 8's own rules asked for first (they stand in FAR10, FAR23, FAR27 and FAR28 as well);
  - round 2's columns `V9P2` (249-253): 192 of 320 are different: two banks for an index that play would read once a column; three with half columns. It touches a reader that runs in play;
  - `BIKE` (23, 24): about 160 of its bytes were read in those games: one bank, if its head is cut as `SPR`'s was;
  - the tunes with copies from further back (`MUS`, 7 to 8 banks, om0's estimate): the sound must stay the same write by write;
  - the cells of banks 195 and 231: read in none of 24 games, but round 1's and 2's tables of keys name some of them: not proven;
  - small places not in `V9ROOMS`: 254 (2,032 bytes), 222 (1,982), 215 (1,536), 212 (1,152), 216 (802), 248 (452), and the ends of the OPL4's banks 61, 62 and 190 (2 KB each).

## Measured: V9990 edition, ocs, the laser's sound (2026-12-23)

- **$27, 6,080 bytes, a bank of its own** (`R8S` in the Makefile's `V9R8BANKS`: A000h-B7BFh, all that the effects' window plays of a bank; its last 2,112 bytes, from B7C0h on, are free for a packed stream, the first 64 of them read by the player past the sound's end and not played).
- **After it, of oc0's twelve banks:** FAR50 to FAR53 (four), M6 and S6 (two; 6,232 and 1,394 bytes, so one bank could hold both), R8S (one): **five side by side are left for round 8's head** (35.8 KB), whose last bank has room for its tile maps (3.1 KB).

## Measured: V9990 edition, oc2, round 8's code (2026-12-23)

- **Six of oc0's twelve banks** (`V9R8BANKS`; mkrom gives the numbers, which move when the list changes: here with ocs's `R8S` in it):

| Bank | What | Left at its end |
|---|---|---|
| 126 | FAR50, msx/v9k/v9map8.asm: page 0, the loader, the flow (round 7's FAR45 once more) | 1,066 bytes |
| 138 | FAR51, msx/v9k/v9gate8.asm: the gate and the round's rules (OC4's) | its log has the figures |
| 173 | FAR52, msx/far52.asm: the type bank (msx/far6.asm once more; OC4's) | the same |
| 174 | FAR53, msx/v9k/v9mach8.asm: what page 0 draws beside the crowd (FAR49 once more), the fight (msx/v9k/v9boss8.asm); the map's boss bank | 5,272 bytes |
| 39 | M6, the grid, 6,232 bytes | 1,960 |
| 58 | S6, the spawn list, 1,394 bytes | 6,798 |

- **Left:** 175 to 179, five side by side, for OC3's head and maps; 72,743 bytes of places for streams.
- **Page 0 in a picture (segment 9) on round 8:** `M7_R5` whole (432 bytes), 115 at the end of `M7_R1` (1A74h), 101 before `M7_CUT` (116Bh), 14 at the end of `M7_R2`, 256 at 1C60h and 80 at 18B0h; for variables `M7_W5` (64), 80 at 33B0h, 151 from 0E6Bh to 0F18h but for the 23 at 0EADh. Proven with A5h in them: thirteen courses,
  the play and the V9990's memory the same.
- **Against the build before, of the banks that rounds 1 to 7 run** only these differ, each in the choice of a bank by the map or in a bank's number: 14 (FAR35, 31 bytes), 28 (FAR2, 62), 30 (FAR4, 1), 33 (FAR7, 26), 45 (FAR19, 1), 50 (FAR24, 16), 56 (FAR30, 1), 60 (FAR34, 16), 137 (FAR45, 31), 160 (FAR36, 37).
- **FAR34 has 10 bytes left and FAR35 5:** the next round's choices need a place of their own.

## Measured: V9990 edition, ot0, the room for round 9 (2026-12-23)

- **Ten whole banks and 79 KB of places,** out of a ROM that held data in every bank. No byte that any earlier round runs or reads moved inside its bank; only banks' numbers changed.
- **Whole banks moved, by their numbers alone** (tools/mkrom.py --late, --move): FAR35 to 58, FAR52 to 23, FAR53 to 24, round 4's streams V4A to 128-131. Free then: 10 to 15 side by side, 23 and 24, 178 and 179 right behind round 8's head.
- **Dead stretches** (tools/v9k/ot0/dead.txt, tools/mkrom.py --dead): code of the far banks that only the MSX2 edition or the V9958's drawing runs. It is left out where it lay: a ret at its start, the rest a room for streams, pieces and sounds. Every line names its first and last label and says why; mkrom stops when a name stands elsewhere or a set-up copies a piece of it into the RAM.
- **Two far banks in one** (--join): FAR12's living code stands in FAR18's bank and FAR27's in FAR16's, at their own places, in stretches that are dead there.
- **Round 9's head shares round 8's** (--next V9H9=V9H8): its own two banks stand right behind round 8's five, so that a table's bank is a fixed distance away and no read costs a T-state more. V9H9_BANK = V9H8_BANK + 5.
- **The proof that the stretches are dead:** tools/v9k/ot0/deadrun.py plays games by chance on the small machine, which records every byte of the cartridge that is fetched or read. In 108 games of all rounds, the front and the ending (72 on the F5 twin, 36 on the plain build; about ten hours of play) no byte of any of the 38 stretches ran, and none was read as a table; of what is left of those banks a third ran. What the games do not reach is held by the reasons in the list.
- **Looked at and left** (the reserve, should a bank be wanted): FAR14 into FAR17; the set-ups' copies of page 0 and of the rules as streams: two banks for 14.4 KB of places, 2 KB net, for a reader in three set-ups. A head shared with rounds 5 or 7 has no place in a 256 KB machine's RAM: all sixteen segments are full in play.
- **What is left after round 9:** no whole bank; the places that tools/mkrom.py prints at a build's end.

## Measured: V9990 edition, ot2, round 9's code (2026-12-23)

- **Four banks** (`V9R9BANKS`, behind round 9's head's place; the numbers move with the list):

| Bank | What | Left at its end |
|---|---|---|
| 178 | FAR54, msx/v9k/v9map9.asm: page 0, the loader, the flow (round 8's FAR50 once more), 7,782 bytes | 410 bytes |
| 179 | FAR55, msx/v9k/v9mach9.asm: what page 0 draws beside the crowd (round 8's FAR53 without its robots), the picture's part, the map's boss bank, 7,698 bytes | 494 bytes, the fight's (OT5) |
| 23, 24 | M7, the spawn list and the grid behind it, 12,441 bytes (`V9JOINED`) | 3,943 bytes |

- **No bank for the gate and the types:** FAR51 and FAR52 serve rounds 8 and 9 as one copy.
- **Left in the banks that the round touched:** FAR30 7 bytes, FAR34 10, FAR35 9: nothing more by the map can be chosen there without taking bytes back. FAR29 is 327 bytes shorter (the V9958's drawing of the talk and the lifts' question for it are out, `if V9K`).
- **Page 0 in a picture (segment 9) on round 9,** by marks (no byte read, written or run from the first tick to the round's end in fifteen courses): `M7_R5` whole and 14 before it (13F2h-15AFh, 446 bytes), 1C60h-1D5Fh (256), 1A71h-1AE6h (118), 116Bh-11CFh (101), 21C6h-2223h (94), 18B0h-18FFh (80); for variables `M7_W5` (30C0h, 64) and 33B0h-33FFh (80).
- **The mapper's segments 7 and 11 to 14** hold the patterns' streams of the set-up and are read by nobody in play; 1, 2, 3, 5, 6 and 10 are the own cells' pages (`m4_segs`), read in play whenever a cell of theirs is fetched; 8 is the renderer's own.

## Measured: V9990 edition, ote, the arcade's ending (2026-12-24)

- **One bank:** FAR56 (msx/v9k/v9end.asm; 10 now, the numbers move with the list `V9R9BANKS`): 4,035 bytes, 4,157 left; with the thanks and the testers' names of test ROM 69 (32 lines, 47 signs) 5,263, 2,929 left; with 52 lines of a few signs 5,495.
- **Seven streams** of the picture (`V9ENP`, each whole in one bank, in places that were empty): 48,628 bytes packed to 7,815.
- **Left for later streams:** 70,402 bytes of places. FAR2 has 13 bytes more at its end (the 0 key of the test builds), FAR9 none.
- The MSX2 edition's ending (FAR13, its picture END) stays out (`V9FAROUT`).

## Measured: V9990 edition, ot2b, round 9's drawing (2026-12-24)

- **One bank of code:** FAR57 (msx/v9k/v9pic9.asm: the layers, the ring, the grid, the lifts' cages, the top row's names, bank 3's colours, the windows' pens), 2,805 bytes. FAR55 holds
  the rest that round 9 draws, 3,525 bytes: round 8's drawing (v9mach8.asm, v9pic8.asm) assembled once more, without what FAR57 does instead. FAR54 (the crowd, the HUD, the loader) has
  7,734 bytes, 458 left.
- **Two banks of data:** V9H9, 16,384 bytes. With OTS's sounds (the section after this one) **no bank is free any more:** 255 of 256 hold data, and 255 stays empty (a card that holds 255 banks does not
  have it). What comes next lives in what is left: code behind FAR57 (5,387 bytes), FAR55 (4,667), FAR58 (4,179) and FAR54 (458); data in the rooms for streams below.
- **Ten streams,** 21,944 bytes: the set-up unpacks each once. They stand behind other blobs (`V9R9TAILS`: the first of the scenery's behind V8RB1, bank 118) and in the rooms of
  `V9R9ROOMS`. The room behind round 8's drawing bank begins at 1B40h now (FAR53 grew by 131 bytes: the gun's flash); 46,244 bytes of rooms are left for later streams.
- **Two rooms were none:** BANK+61:1800*2 and BANK+190:1800 (the last 2 KB of the OPL4 streams' pages). tools/mkrom.py gives those pages their banks only while each is empty to its end.
- **Page 0 in a picture (segment 9) on round 9:** the queue of names `M8_NQ` begins at 222Bh (533 bytes, round 8's 540), the seven bytes before it are the cages' places (`m9_cs`); the
  drawing's variables are the 80 bytes from `M8_W` (2560h) on, all taken.
- **What a blank carries:** 28 lines for names, less an eighth of the last picture's sprites: a place of the ring 9, a cage that moved 6 (12 when its old box is wiped too), a beam 4, the
  spike 3.

## Measured: V9990 edition, ots, round 9's own sounds (2026-12-24)

- **One bank** (12): r9s.bin, 7,911 bytes ($21 with its zeros 3,523, $4B 4,388), begins at the end of round 9's list and grid (M7, 12,441 bytes) in their second bank and fills the one behind it (`--behind R9S=M7:...`, tools/mkrom.py): 1,831 bytes at 1099h of bank 11, 6,080 in
  bank 12. The effects' player reads a bank up to 17C0h only: 2,048 bytes from 1800h on are left in each of the two (mkrom's list of places for streams does not count them).
- **M7 is in banks 10 and 11 now**, FAR54, FAR55, FAR56 and FAR58 in 23, 24, 178 and 179: the numbers move with the list, and the code that names them follows. But for those numbers no bank that rounds 1 to 8 run is changed.
- **Free banks:** 13 to 15 (three; four before). 252 of 256 hold data. Places for streams: 70,402 bytes, as before.
- **FAR16** (bank 42; the phrases' loader): 8 bytes left below B800h. **FAR58** (the rules of round 9's end): its code ends at AFACh, 2,131 bytes left below B800h, 4,179 to C000h.

## Measured: V9990 edition, ot4, round 9's crowd and its gate (2026-12-24)

- **No new bank.** FAR51 (the gate, the hooks and the crowd's page of rounds 8 and 9) has 5,102 bytes of code now, 18 left before its room for streams, which begins at 1400h (`V9R9ROOMS`; 1000h before). A longer gate takes the next 1 KB of that room.
- FAR52 (the types), FAR23, FAR27 and FAR28 let map 7 in by a changed comparison each. Nothing of C000h to FFFFh is taken.

## Measured: V9990 edition, ot5, round 9's last fight, the rescue and the talk (2026-12-24)

- **No new bank.** FAR55 has 4,823 bytes, 3,369 left (3,525 and 4,667 before): ED-209's names, the shots', the missiles' and the men's pictures, the talk's box and letters. FAR58, the rules and the windows' change of view (v9winv.asm, 130 bytes, for rounds 4 to 9), has 4,294 bytes, 3,898 left to C000h, 1,850 of them below B800h.
- T9_talk.inc (tools/v9k/ot5/mktalk9.py: the talk's letters as names) is 46 bytes in FAR58.
- **Page 0 in a picture (segment 9):** nothing new is taken. The queue of names `M8_NQ` has 533 bytes: 413 at the most in play with ED-209 on the stage (491 reckoned over every pair of his pictures; 520 are his), 529 without him, in the climb.
- **Page 0 in a window (rounds 4 to 9):** `M4_SW`, 40 bytes at 1C20h, holds layer A's next view and the frame routine's piece that writes it; the walk's loop before it (`S4_W1`) must end there. 24 bytes are free behind it (1C48h to 1C5Fh).
- FAR37 (the windows of rounds 4 to 9) has 6,233 bytes of its 6,272: 39 left, as before.

## Measured: V9990 edition, fx71, the flash at ED-209's gun and the whole double shot (2026-12-30)

- **No new bank.** Round 1's pictures: 1,829 cells of the 1,856 that the V9990 holds for them (tools/v9k/mkv9game.py stops past it): 30 of the street thug's in palette 12 out, the flash's in. Round 2's own cells:
  1,316 of 1,316. **No cell more fits in round 2** unless another leaves.
- **FAR33** (bank 59): its first part ends at A676h; the room for streams behind it begins at 0680h (`V9R9ROOMS`; 0600h before), 1,408 bytes, of which the streams take what they took.
- **Page 0:** `obj_bullets` with `obj_robs` ends where `obj_bullets` ended, at `obu_flash` (0C0Bh), to the byte; `obj_shots` has the length that it had. Rounds 4 to 9 lay their own code over fixed places of page 0:
  no label there has moved.
- A change of round 1's or round 2's cells wants a whole `make rom`: rounds 4 to 9 take equal cells from them by their place.

## Measured: V9990 edition, fx72, ED-209's shell as a phrase of the OPL4's (2026-12-30)

- **No new bank and no new sample:** the shell's bytes are the effects' own (`$28`, 2,063 with its zeros). In the OPL4's wave memory they take 2,000 bytes behind $4B's: 136,052 bytes in all, of 262,144.
- **The sound bank** (3Fh): 6,077 bytes, 11 left before the OPL pages' table (97C8h); 4 before this step. x_snd_init's two clears of the RAM are one loop now, which gave the room.
- **FAR16** (bank 42; the phrases' loader): 6,140 of 6,144 bytes below B800h, 4 left (8 before).

## Measured: V9990 edition, fx73, round 1's ED-209 by the arcade's own boxes (2026-12-31)

- **No new bank.** **FAR** (bank 27): 8,165 bytes of 8,192 (8,113 before: the touch by frame, 52 bytes more, stands at its end), 27 left. Its new code stands in the 80 bytes of `ed_touch` (3 left) and in the room of the
  V9958's picture behind `ed_want` (197 bytes, 30 left), which this edition never ran: every other label of the bank has its place.
