# Round 5, the narcotics factory, on the V9990: the plan (2026-12-19)

The user, 2026-12-19, on test ROM 56: "a rom 56 ficou perfeita. continue o port para o proximo nivel". The junk yard is closed as
test ROM 56 has it (docs/V9990_MAP4_PLAN.md).

**The names:** the arcade's round 5 is the user's "mapa 5" and **the code's map 3** (`st_map` 3). This plan says "round 5" for the round
and "map 3" for the code. It goes from round 4's last text to round 5's end, and nothing past it: after round 5 this build ends the game as it
does after round 4 today (the record's name entry, then the front). What comes next is planned only once the user closes this one.

Marks: **V** verified (code, tables, runs), **I** inferred. W = ~/msxports-work/v9k. The steps are named nf0, nf1, ... (section 4).

**State** (2026-12-19, 17:30): steps nf0 to nf9 are done and merged; test ROM 57 (docs/V9990_PLAN.md, NFT57) has the whole round and waits for the user's
test. Section 3 is corrected by what the first steps measured (marked nf0 to nf3).

**Since step R6** (2026-12-22, test ROM 64; the user's order to go on, CLAUDE.md) round 5 no longer ends the game: its texts and its points over, round 6 comes, the
shooting range again (docs/V9990_PLAN.md, R6).

## 1. What is known

### 1.1 The arcade's round 5 (docs/dossiers/F8_map3.md, docs/ARCADE_ANALYSIS.md; V unless marked)

- **The place:** 1,536 x 768 px, five floors in a zigzag: the street (y 992), then y 880, 752, 624 and the top floor (y about 480), which leads
  out to the roof and the crane under a teal sky. RoboCop starts at (384, 992), the camera at (256, 752); the boss point is camera (1536, 256).
- **One tile layer, and no back layer** (V, tools/levelmap.py: the back's block map is empty): 126 distinct tiles of 16 x 16 in nine blocks of 256 x
  256. So no parallax. Two floors stand on the screen at once, each with its own crowd.

| World y | Blocks used (world x) |
|---|---|
| 256-511 | 1024-1791 |
| 512-767 | 256-1279 |
| 768-1023 | 256-767 |

- **The six stair flights** ($0A, 160 x 144, 176 x 160 and 96 x 112 px) are sprites that the arcade draws over everybody: who climbs is seen through the
  flight's mesh. Only slabs, clamps and explosions can stand before a flight, by their slot (nf1). The rail $15 (192 x 48) on the roof stands behind everybody
  (but a chainsaw man in an earlier slot: nf1).
- **The round:** TIME 4:00, tune $33, the text "Narcotics factory is discovered. Uphold the law.", 117 spawn records. Its end: STAGE CLEAR, its texts,
  BONUS 40000.
- **Seen on rounds 1, 2 and 4 already** (this edition draws them): the thugs $01 and $2B, the throwers $1D, the chainsaw thugs $09, the hostage pair
  $03 and $04, the sniper $0F, the slabs $12, the dropping bar $11, the police car $19, the crates, the drums, the pickups, weapon 3's fire.
- **New here:** the slabs in groups of two and three; the clamps $13, two pairs, which catch him (his state 3, as the claws of round 4) and push him; the flights;
  the crane: the cab $16 (96 x 112), its ball $14 on a chain (32 x 32, the chain 10 to 16 links) and the operator $01 v5 in the cab.

### 1.2 Where this edition stands (V)

- **The rules are in the tree:** the MSX2 edition's map 3, released in 1.0.0 and 1.0.1 (msx/crane.asm, msx/far17.asm x_o13 and others), with its caps and
  its 25 Hz pictures. The V9990 build has never run them.
- **Nothing of it is drawn on the V9990,** and no V9990 data of it exists.
- **After round 4** the game goes to the name entry.
- **The engine that round 4 brought** takes a map as data: packed cells unpacked into the turbo R's RAM, a store in both halves of the V9990's memory, page 0 of its
  own with a table of hooks, the crowd's gate, the windows, the rules run from RAM at 28 to 30 ticks a second (iCloud build/archive/jy4/iface.md, jy5/iface.md, jy3/format.md,
  jy10/report.md).
- **The ROM is full:** one whole bank is free (159).

## 2. When it is done (map 1's standard, for this round)

1. **The pictures:** the scenery pixel-exact, the flights over the crowd as in the arcade; the colours nearest the arcade's, never a grotesque swap.
2. **The HUD** at its places, with the ENEMY bar for the crane and weapon 3's icon.
3. **Every enemy and every object the arcade shows,** whole, in its own colours, never over 16 sprites a line, no flicker. When a line has no room, the next
   enemy waits out of view (the user's rule).
4. **The rules and the timing:** the key moments at MAME's within the gate's holds; the pace never slower than the arcade's at the same place. Every cap of the
   MSX2 edition that this machine does not need goes.
5. **The sound:** every tune, voice and effect at the arcade's ticks, with an OPL4 and without one.
6. **The screens' order:** round 4's last text, round 5's text, the opening, READY?; a death and the return, on every floor, on a flight, in the clamps and at the crane; a
   game over; the end: STAGE CLEAR, the closing, the texts and the bonus.
7. **The test ROM:** from a fresh clone, with its two cheat twins and the 5 key at START, checked as test ROMs 55 and 56.

**What the checks of round 4 found, to be right here from the start** (iCloud build/archive/jy8 and jy9, report.md). Every one was seen by a player's eye or would have been:

- the window after a death opens on him standing, with his gun in his hand, in every case (his blink as a new life must not hide him in it);
- a window opens and closes over black only, with nothing left on the screen;
- STAGE CLEAR and the HUD's bands borrow palette entries: nobody on the screen may use them then;
- a band's colours in force on its own line: no `di` over 20 us while the display is on;
- a still thing (crate, drum, bar) never goes away whole for want of room: it loses a line at most;
- on a full line the bullets give way before a man does, and a man before RoboCop;
- nobody let in inside a wall, or on ground that is not his record's;
- his green after a hit 4 ticks (8 only when he is thrown back), the vehicle's green on all its parts, every shot of a tick counted;
- caught crouching, he stays crouched; the explosions of a broken hold are shown;
- a tune that ends leaves no note (OPL4), and the round's tune stops at the arcade's frame;
- with no key at all nothing freezes, and the reset button at any moment gives a fresh round 1.

## 3. The design (the main thread, 2026-12-19, before the measures)

### 3.1 The layers

- **Layer B holds the walls** (the arcade's tile layer, with the rail $15 drawn into it). **Layer A holds the six flights** and nothing else on the floors: pen 0 everywhere
  between them. Both scroll with the camera, 1:1.
- **Everybody the arcade draws before the flights is a sprite behind layer A** (bit 5 of its attributes, as in round 4's arena); the HUD and whatever the arcade draws after the
  flights stand in front. So a flight costs no sprite, and no line over 16 comes from it.
- **On the roof layer A is free** (the last flight ends at about x 1,215, I; the camera stands at 1,536): **the cab of the crane is layer A there,** moved by A's scroll, as map 2's van. Its
  hit flash is another palette bank or other names. The ball, the chain and the operator are sprites, each before or behind layer A as the arcade draws it.
- **The windows are round 4's** (msx/v9k/v9shut4.asm): layer A shows D, its own view as a bitmap, whose lines go black or come back over layer B. Here that view is the flights or nothing, so the
  black lines cover the walls and everybody behind layer A by themselves. Only what stands in front of A (the HUD, the texts, what the arcade draws after the flights) needs the masked cells.

### 3.2 The vertical ring

The world is 768 lines high and the V9990's name table holds 512. It is enough as it is, with no row ever sent in play (V, the blocks' table in 1.1): for every x under 1,024 only y 512 to 1023
is used, and from 1,024 on only y 256 to 767. A column is therefore sent whole, its 64 rows in ring order (name row = y / 8 modulo 64), with the 512 lines that its x has. The scroll is the
camera's y modulo 512.

### 3.3 The colours

- Bank 0 for the walls, by scene: the floors, and the roof with its sky. Banks 1 to 3 are the crowd's as round 4 has them, so that its cells are shared byte for byte.
- The flights are the arcade's palette 14, the slabs 11, the clamps and the bar 12, the ball and its chain 2, the rail 1, the cab 1 and 11 (V, NF1 and NF3: the captures' sprite lists; the plan first had the slabs and the clamps in 14).
  So the slabs, the clamps and the bar are plain sprites in round 4's banks 1 to 3; the walls, the flights, the cab and the ball with its chain are in bank 0, by three scenes: the floors, the top floor with its sky, the roof
  (section NF3 of docs/V9990_PLAN.md).
- The cab's hit flash is a second set of its names shown through palette bank 2 (NF3).
- The sky is in view from the moment the camera climbs to the top floor (world y under 368, x from 1,024 on): from the arcade's camera y 363 up, on flight 6. A change of scene must not be seen; the cut is at 420.
- On every floor the ground is the window's line 204, so his boots and the men's legs stand on POWER's own lines (196-203): the bar has five entries of bank 2 that nobody wears down there (NF3).

### 3.4 The memory

- The V9990, in rows of 16 lines (64 patterns, or 16 cells). The store has 2,832 places, every key in VRAM as in round 4. If nf3's counts ask for other borders, it says so.

| Half | Rows | What |
|---|---|---|
| A | 0-13 | the flights' patterns and the cab's, up to 896 |
| A | 14-27 | the windows' D |
| A | 28-95, 112-126 | store, 1,328 places: the busiest keys |
| A | 96-111 | the sprites' 256 slots |
| A | 127 | the sprite table |
| B | 0-9 | the walls' and the rail's patterns, up to 640 |
| B | 10-11 | the names that the windows keep |
| B | 12-25 | the windows' C |
| B | 26-119 | store, 1,504 places |
| B | 120-127 | the name tables |

- A copy from B's half to A's has the write mask 00FFh, into B's FF00h (a fault that only a real machine shows).
- The turbo R: round 4's segments, loaded with round 5's data at its set-up. The rules run from RAM from the start (jy10's way).

### 3.5 The ROM (as step nf0 left it: docs/ROM_BUDGET.md, its last section)

Round 5 needs about 10 whole banks and some 40 KB of packed data. **They come from places that no closed round reads in play** (V: section NF0 of docs/V9990_PLAN.md):

- the grids, the spawn lists and the boss banks of maps 5, 6 and 7: out of the ROM until their round comes (the Makefile's V9LATER). Banks 46, 48, 52, 213 and 223-227;
- bank 159 but for its first 64 bytes and bank 254 but for its last 16;
- **the last 2 KB of each of the 59 banks of effects** (64-122): only A000h-B7FFh of such a bank can be played, so 120,832 bytes stand empty. Packed streams lie there one after another, and the loader
  unpacks them where they are (msx/v9k/v9tail.asm): nothing is gathered in RAM.

The blobs S2 to S7, which this plan first took for the V9958's tile strips, are the maps' spawn lists: S2, S3 and S4 are rounds 2, 5 and 4's and stay. The strips left this ROM at step K5.

Round 5 takes four code banks (FAR41 to FAR44), five for the head, one for the tile maps and some 20 KB of streams in the tails; round 4's streams of cells are shared. Bank 47 stays: round 2 calls it.

Rounds 1, 2, 3 and 4 keep their data, their code and their timing (a build with a marker in those banks, rounds 1 to 4 played: none is mapped).

### 3.6 The code

Round 4's banks (FAR35 to FAR40) are the base of round 5: its data in the same form, its own hooks, its own gate tables. Where round 4's code can serve both rounds by a table or by the map's number, it is shared;
**round 4 must then play as in test ROM 56, tick for tick and pixel for pixel** (nf2 makes the guard that proves it). Rounds 1, 2 and the bonus round keep every byte that they run (tools/v9k/jy5/r12code.py, in `make test`).

## 4. The steps

| Step | What | After | Emulator |
|---|---|---|---|
| **nf0** | The room of 3.5, with the packer and the loader's gathering | - | openMSX b |
| **nf1** | The arcade's round 5 measured in MAME; what our rules cut | - | MAME |
| **nf2** | Round 5 reached from round 4 and by the 5 key, its rules run to the clear; the frame for the drawing (banks, page 0, hooks); the guard of round 4 | - | openMSX a |
| **nf3** | The pictures: first a draft complete in form, then the fits, the previews, the proof against MAME | nf1's captures for the fits | none |
| **nf4** | The drawing: the loader, the two layers, the zigzag camera, the scenes, the HUD, the windows, RoboCop and the crowd behind the flights, the slabs, the clamps, the bar | nf2, nf3's draft, nf0 | openMSX |
| **nf5** | The rules: the crowd's slots and gate on two floors, the caps that go, the clamps and the slabs as the arcade's, the sounds, the rules from RAM | nf1, nf2 | openMSX |
| **nf6** | The crane and the end: the cab in layer A, the ball, the chain, the operator, STAGE CLEAR, the texts | nf2, nf3's draft | openMSX |
| **nf7** | The checks by eyes that did not build it: the floors, the flights, the clamps, the deaths, the screens | nf4, nf5 | openMSX |
| **nf8** | The same for the crane, the end and the sound | nf5, nf6 | openMSX |
| **nft57** | Test ROM 57 with its cheat twins | all | openMSX |

Their briefs: iCloud build/archive/<step>/. One owner a file at a time: the briefs name the files.

## 5. What each step found

Each step adds its section at the end of docs/V9990_PLAN.md; the plan here keeps only what changes the design.
