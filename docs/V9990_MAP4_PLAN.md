# Map 4, the junk yard, on the V9990: the plan (2026-12-18)

The user, 2026-12-18, on test ROM 54: "está perfeito a rom 54. vamos prosseguir o port para finalizar o proximo estágio, o
ferro-velho". The bonus round is closed as test ROM 54 has it (docs/V9990_BONUS_PLAN.md).

Map 4 here is the arcade's round 4 and the code's map 4. This plan goes from the bonus round's last text to map 4's end, and
nothing past it: after map 4 this build ends the game as it does after the bonus round today (the record's name entry, then the
front). The next round is planned only once the user closes this one.

Marks: **V** verified (code, tables, runs), **I** inferred. W = ~/msxports-work/v9k.

**Closed** (the user, 2026-12-19, on test ROM 56: "a rom 56 ficou perfeita. continue o port para o proximo nivel"). What follows is
its history; a small difference found later goes into the notes' known differences, not into a new step.

**State** (2026-12-19, 00:10): the whole round is drawn and plays by the arcade's rules, from the bonus round's last text to the
arrest, its texts and the front. The steps jy1 to jy10 and JYSTAND (RoboCop on his feet as the window opens after a death, on every
map: the user's order) are merged. The checks by eyes that did not build it are done: jy8 the street, the machines, the deaths and
the screens (nine faults mended), jy9 the fight, the end and the sound (twelve). Test ROM 55 is built, played (JYT55) and sent to the
user: the map waits for their test. Section 3 is the design, made from jy1's and jy2's reports and from measures of the main thread's
own (tools/v9k/jy_design: arena.py, over.py, split.py, on the captures of W/jy1_runs). Section 4 has the steps.

## 1. What is known

### 1.1 The arcade's map 4 (docs/ARCADE_ANALYSIS.md, docs/FULL_PORT_PLAN.md from F7a, V unless marked)

- **The place:** 1,792 x 512 px. Two tile layers: 169 front and 60 back tiles, so a parallax, as on map 1. Two car lifts' worth of
  machinery, a conveyor deck, a lift with its platform, girders up high.
- **The round:** TIME 4:00, tune $35, the intro text "Gangsters in junk yard. Mop them up, ROBOCOP.", 62 spawn records. The end:
  "Super! Robocop!", BONUS 30000, "Protect the innocent.".
- **Seen on maps 1 and 2 already** (this edition draws them): the thugs $01 and $2B, the throwers $1D, the motorcycle $05, the
  hostage pairs $03 and $04, the chainsaw thugs $09, the police car $19, the crates, the drums, the pickups.
- **New here:**
  - $08, the jet-pack trooper ($11564); $0F, the rifle sniper ($11B60, record 29), whose rifle is weapon 3; projectile type 3, a
    growing fireball; weapon 3's own shot ($114E2), a comet that grows into a 46 x 48 ball;
  - $12, the junk slab ($1D744, four); $1A, the press ($903C, two); $1B, the conveyor's rollers (two); $21, the magnet on
    its chain ($927C, three); the lift's platform ($1955A, $196C6);
  - the boss set (boss4_spawn $B3CA): two $22 with $23 and $24, and the thrower $1D v2 riding;
  - the end: $29 and the arrest ($9C5C, $9D3C, the end states at $94AA), with its talk box ($1AE02).

### 1.2 Where this edition stands (V)

- **The rules are in the tree:** the MSX2 edition's map 4, released in 1.0.0 and 1.0.1 (msx/boss4.asm, lift_far.asm, magnet.asm,
  press.asm, far10.asm and others), with its caps and its 25 Hz pictures. The V9990 build has never run them.
- **Nothing of map 4 is drawn on the V9990,** and no V9990 data of it exists. The MSX2 edition's drawers (liftvdp.asm, magvdp.asm,
  pressvdp.asm, b4load10.asm, ...) are V9938 command work: they stay out.
- **After the bonus round** the game goes to the name entry (msx/v9k/v9bflow.asm fb_end).
- **The ROM is full:** 255 of 256 banks hold data, and the fixed code has 2 bytes free. What can go without touching any content or
  any closed map (measured on test ROM 54's build, to be proven by jy2):
  - RoboCop's V9958 sprites (SPR, banks 3-14), but for the head the rules read: about 11 banks;
  - later maps' V9958 pictures (BS4, CRN3, RB5, BMB, BS5, M26: banks 154-159 and 161-164): 10 banks;
  - the V9990's own sprite cells (52 banks) pack to about 36 % (ZX0), if a map's cells are unpacked when it starts.

## 2. When it is done (map 1's standard, for this map)

1. **The pictures:** both layers pixel-exact with the arcade's parallax; the colours nearest the arcade's, never a grotesque swap;
   the arcade's depth.
2. **The HUD** at its places, with weapon 3's icon and the ENEMY bar for the boss set.
3. **Every enemy and every object the arcade shows,** whole, in its own colours, never over 16 sprites a line, no flicker. When a
   line has no room, the next enemy waits out of view (the user's rule).
4. **The rules and the timing:** tick for tick our rules; the key moments at MAME's within the gate's holds; the pace never slower
   than the arcade's at the same place. Every cap of the MSX2 edition that this machine does not need goes.
5. **The sound:** every tune, voice and effect at the arcade's ticks, with an OPL4 and without one.
6. **The screens' order:** the bonus round's rating, round 4's text, the opening, READY?; a death and the return, at any place and
   in the boss's fight; a game over; the end: the arrest, STAGE CLEAR, the closing, the texts and the bonus.
   - The window opens and closes over black, always, with nothing left on the screen and no wrong picture in between. These are
     the faults the user found on map 2 (test ROMs 47 to 52): they are checked here before any test ROM goes out.
7. **The test ROM:** built from a fresh clone, its checks as test ROM 53's and 54's (the idle path, random power-on RAM, the FS-A1ST,
   with and without an OPL4, maps 1, 2 and the bonus round unchanged), with its two cheat twins and the 4 key at START.

## 3. The design (the main thread, 2026-12-18)

Decided before the surveys, and still so:

- **Room first, from data nobody sees:** the V9958 pictures go before anything else. No content is cut, and maps 1 and 2 and
  the bonus round keep their bytes.
- **A map's V9990 data is packed in the ROM** and unpacked when the map starts. Map 4 is the first; the format must serve the later
  maps too, which would not fit raw.
- **Few and large steps.** Map 2 took more than fifty small ones. Here each building step ends with something that runs.
- **The proof is the picture:** MAME's captures against ours at the same state, at places and moments nobody chose by hand.

### 3.1 The layers

- **Layer A is the front, layer B the back,** with the arcade's parallax in x and y (the back moves a quarter). Every sprite is in
  front of both in play (V, jy1). Columns of 64 rows in a ring, as map 2's.
- The arena (3.5) is the one place where the layers change their parts.

### 3.2 The colours

- **Bank 0 holds both layers and the machines' palettes 1, 2 and 14** (the lift and the vehicles, the rollers and the tracks, the
  presses), fitted by scene. Banks 1 to 3 are map 2's sprite banks as they are, so its cells are shared byte for byte.
- The cost, the mean dE by stretch (V, jy1): the scenery A 4.9, B 4.3, C 4.6, D 4.3, E 3.9, H 3.4, F 2.9, G 2.8; the machines 3.1 to
  6.5. Map 2's, which the user took as perfect, are 1.9 to 3.0 and, for its props, 3.3 to 6.1.
- **One bank for the whole height, not two** (V, split.py): a second colour change on the street at its best line brings the scenery
  from 4.8 to 3.7 (A), 3.6 to 3.4 (B), 4.4 to 3.3 (C), 4.3 to 3.6 (D). But the machines cross the line, so they keep only the 4
  entries common to both, and go from 4.3 to 11.3, 6.8 to 10.3, 6.7 to 10.1, 4.9 to 5.9. Not worth it.
- The police car as on map 2 (sprites, bank 3's free entries). The HUD's top group in bank 2 and its LOW run by stretch, as map 2's.

### 3.3 The V9990's memory (rows of 16 lines: 64 patterns, or 16 cells of 16 x 16)

| Half | Rows | What |
|---|---|---|
| A | 0-13 | front patterns, up to 896, with the gantries' composed tiles (3.4) |
| A | 14-27 | the shutters' canvases T and D |
| A | 28-95, 112 | store: the busiest keys |
| A | 113-126 | keys of the street only, later the vehicles' patterns |
| A | 96-111 | the sprites' slots |
| A | 127 | the sprite table |
| B | 0-3 | back patterns |
| B | 4-17 | canvas C |
| B | 18-25 | keys of the street only, later the arena's data |
| B | 26-119 | store |
| B | 120-127 | the name tables |

- The store is 185 rows, 2,960 keys: every key of map 4 in VRAM, so no cell comes from the ROM in play.
- Keys seen on the street only (the sniper, the jet-packs, the car, the presses, the magnets, the rollers, the crates) sit in the rows
  the arena takes over: 14 in A and 8 in B (jy3 turned the first split round: the bodies with their flash need 550 patterns of A, the arm's
  two strips 320, layer B's picture 390). The busiest keys sit in A, where a copy needs no other half.
- **A copy from B's half to A's has the write mask 00FFh** (jy2; a fault that only a real machine shows).

### 3.4 The objects

- **The presses:** the gantry stands still, so it goes into the front layer. Its cells are drawn as covering sprites only over whoever
  stands behind it: a general "cover" routine, which the arena uses too. Platform and rods are sprites. Once weapon 3 destroys a press,
  its columns are drawn again without it.
- **Everything else is sprites,** in the arcade's order (arcade.md, section 4): lists 1, 2 and 3, the lift, RoboCop, the bullets, the shots,
  list 4 (presses, slabs, explosions, HELP), the text.
- **The hit flash** is made at run time, as map 2's. The vehicles' flash in bank 0 likewise.

### 3.5 The arena (stretch G: the camera stands at 1792, 384 until the end)

The two vehicles are 112 x 144 px each; with them as sprites 56 to 88 % of the ticks pass 16 sprites a line (V). They never move in the
same tick and never overlap in a pixel (V, over.py: 11 px apart at the least on the walk). At rest only 48 px of each are visible.

- **The scenery, front over back, is composed into layer B** ahead of time and switched in one blank at the boss point.
- **The moving vehicle's body is layer A,** moved by A's scroll: no blit a tick (map 2's van, "Way A"). Its arm and claws go into a small
  strip of A's patterns, two copies, one shown while the other is written. Its green flash is other names.
- **The still vehicle** is composed once a turn into B's hidden quadrant and shown by B's scroll. Its bobbing arm is sprites. In the
  entrance (160 ticks) the second vehicle is sprites.
- **The crowd goes behind layer A** by the sprites' priority bit, with the cover routine over the still vehicle.
- What is left, in % of the ticks with a line over 16, and the most on a line (V, arena.py, whole cells, no explosions):

| Drawn by the layers | j4n | j4q | j4c | j4x | j4s | j4b |
|---|---|---|---|---|---|---|
| both bodies | 20.6 | 84.3 | 2.4 | 24.9 | 17.6 | 3.7 |
| both bodies, the moving one's arm and claws (the design) | 0.4 (19) | 8.3 (20) | 0.0 (17) | 3.0 (22) | 0.3 (19) | 0.0 (16) |
| everything of both | 0.0 (13) | 5.1 (20) | 0.0 (15) | 2.2 (19) | 0.0 (13) | 0.0 (15) |

- The explosions are sprites. One that has no room for its whole life is not shown: a known difference.
- **The crowd at the boss point:** whoever is alive stays and fights on, as in the arcade. Those the gate still holds come in first.
  Nobody comes in at or after the boss's death (the user's rule).

### 3.6 The rules

rules.md (iCloud build/archive/jy1) lists what our rules cut. What changes for map 4, and for map 4 only:

- the crowd's own slots (9 + 6, as map 2's) and a gate of its own (map 2's `g2_gate` is the model): the user's rule of the crowd that
  waits out of view;
- the arrest at the arcade's pace, and a place of his own for its man, so that the round can never hang on STAGE CLEAR;
- the jet-packs and the slabs no longer one at a time; the conveyor carries him 1 px a tick and the enemies 2;
- his punch and his touch by type, the claws' 800 points, the presses that stop only weapons 0 and 1, the vehicles' voice at the arcade's
  times, the sounds $26 and $0E;
- map 2's eleven corrections, opened to map 4 where the arcade is the same.

### 3.7 The data between the steps (build/v9k/game4, the `v9game4` target of tools/v9k/map4.mk)

- v9h.bin (the head), v9k.inc and v9k_scenes.inc in map 2's formats.
- Cell ids 0-2047 are map 1's, 2048-3583 map 2's, 4096 on map 4's own. Map 4's own cells are unflipped, 128 B each, in ZX0 pages of 16 KB
  less the first 64 bytes (127 cells a page).
- The patterns as ZX0 streams, each inside one bank. The columns raw, 64 rows each (224 front, 80 back).
- An include with the numbers of the records drawn by code and not through ETYPE.
- The ROM: 20 banks are free for data (4-13, 155-164), FAR35 (bank 14) holds map 4's code, bank 255 is no place (jy2). What map 4 takes: 19 to 22 with the
  head at 58 KB (jy3), so the small streams go into the far banks' tails (some 40 KB in pieces).

## 4. The steps

| Step | What | After | Emulator |
|---|---|---|---|
| **jy1** | The arcade's round 4 measured; what our rules cut | - | done |
| **jy2** | The engine and the ROM: the room, the way into round 4, its rules run to the clear, undrawn, the 4 key | - | done |
| **jy3** | The pictures: the data of 3.7, first a draft that is complete in format, then the fits, the previews, the proof against MAME, the arena's data | jy1 | done |
| **jy4** | The engine draws map 4: the loader with packed cells and the second store, the camera with the parallax, the columns, the scene's and the HUD's colours, the shutters, the crowd and RoboCop | jy2, jy3's draft | done |
| **jy5** | The rules of 3.6: the slots, the gate, the corrections, the two sounds | jy2 | done |
| **jy6** | The other objects: the lift, the presses with their gantry and the cover routine, the rollers, the magnets, the slabs, weapon 3 | jy4 | done |
| **jy7** | The arena, the arrest and the end | jy4, jy5 | done |
| **jy10** | The crowd faster: what a tick and a picture cost in the fullest places, then round 4's cap of ticks to a picture | jy4, jy5 | done |
| **jy9** | The checks of section 2 in the fight, the end and the sound; the real machine's rules, by reading | jy7 | done |
| **jy8** | The checks of section 2 in the street, the machines, the deaths there and the screens | jy10 | done |
| **jystand** | After a death the window opens on him standing, on rounds 1 and 2 too (the user, 2026-12-18) | - | done |
| **jyt55** | Test ROM 55 with its cheat twins: the fresh clone, the whole game by keys, the idle path, the notes | all | done: the user's test |
| **jytime** | TIME red under 0:30, on rounds 1, 2 and 4 (the user, 2026-12-19) | - | done |
| **jyt56** | Test ROM 56: test ROM 55 with step jytime, and its cheat twins | jytime | done (2026-12-19); the user closed the map on it |

Their briefs: iCloud build/archive/<step>/. One owner a file at a time: the briefs name the files.

## 5. What each step found

Each step adds its section at the end of docs/V9990_PLAN.md; the plan here keeps only what changes the design.
