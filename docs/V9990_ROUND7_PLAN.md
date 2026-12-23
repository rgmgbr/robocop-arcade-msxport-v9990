# Round 7, the OMNI headquarters, on the V9990: the plan (2026-12-22)

The user, 2026-12-22: "Que tal continuarmos o port baseando nas regras de desenho do mapa 1 e OPL4 validados no hardware para continuar
sem ficar parado, ao menos?" Rounds 5 and 6 are whole (test ROM 64) and wait for the user's own test; a fault told of them goes first.

**The names:** the arcade's round 7 is the user's "mapa 7" and **the code's map 5** (`st_map` 5). This plan says "round 7" for the round and
"map 5" for the code. It goes from round 6's last text to round 7's end, and nothing past it: after round 7 this build ends the game as it
does after round 6 today (the record's name entry, then the front).

Marks: **V** verified (code, tables, runs), **I** inferred. W = ~/msxports-work/v9k. The steps are named om0, om1, ... (section 4).

**State:** section 3 is the main thread's design before the measures; the steps correct it.

## 1. What is known

### 1.1 The arcade's round 7 (docs/dossiers/F10_map5.md, docs/ARCADE_ANALYSIS.md; V unless marked)

- **The place:** 1,536 x 256 px, one street from left to right, as round 1's: the camera x 256 to 1536, y 256 always. RoboCop starts at (384, 480).
  Two tile layers, the back a quarter as fast.
- **The round:** the text "Emergency call! OMNI Headquarters has been taken.", TIME 4:00, tune $33, 84 spawn records; the boss point is camera x
  1536 (tune $38). Its end: STAGE CLEAR, "Well done. ROBOCOP!", BONUS 50000, "You are a Bad Dude.".
- **Seen on earlier rounds** (this edition draws them): the thugs $01 and $2B, the throwers $1D, the gunmen $02, the jet-pack troopers $08, the sniper
  $0F, the police car $19, the crates, the pickups, weapon 2's and 3's fire.
- **New here:**

| Type | What | Where |
|---|---|---|
| $1F | the wall turret, 16 x 16, 7 ways; bursts of three shells of type 5 (speed 16) | ten, y 335, 351 and 383 |
| $17 | the floor spikes, a column of 16 x 80 that rises and sinks, three out of step | x 727, 743, 759 |
| $1B v3, v4 | moving scenery: a dial of 32 x 16, a light of 16 x 16 | (1247, 431), (1423, 431); (1047, 431) |
| $1C | the dome robot, 32 x 32: walks, stops, opens, throws a bomb (type 4); its flame 32 x 48 | two at the end, x 1679 and 1727 |
| $0A v7, v135 | a stair flight of 112 x 96 and its mirror, in front of every sprite | (983, 431), (1495, 431) |
| $01, $02 with the flamethrower | projectile type 6 | six records |
| $08 in squadrons | four or five a trigger, 26 records, y 335 | x 527 to 1519 |
| $2D | the boss: ED-209 with its gun built in, eight frames of 99-115 x 121-127, palette 1; energy 40; shots of types 7 and 8 | (1856, 479) |

- **The arcade itself passes 16 cells on a line in 45.5 % of its frames here** (I: an older count, on the whole picture): the gate decides how this
  round looks. Up to 30 objects and 21 projectiles; the arcade slows down to 14-18 ticks a second for a minute.
- The crowd stays through the boss's fight: both robots, troopers and gunmen.

### 1.2 Where this edition stands (V)

- **The rules are in the tree:** the MSX2 edition's map 5 (msx/boss5.asm, far23.asm, far27.asm, far28.asm, far10.asm and others), with its caps and its 25 Hz
  pictures: one trooper at a time, one enemy on the street. The V9990 build has never run them.
- **Nothing of it is drawn on the V9990,** and no V9990 data of it exists. Its grid, spawn list and boss bank are out of the ROM (the Makefile's V9LATER).
- **The engine:** rounds 4 and 5's (docs/V9990_MAP4_PLAN.md, docs/V9990_ROUND5_PLAN.md): packed cells unpacked into the turbo R's RAM, a store in both halves of the V9990's
  memory, page 0 of its own with a table of hooks, the crowd's gate, the windows, the rules run from RAM.

## 2. When it is done (map 1's standard, for this round)

1. **The pictures:** both layers pixel-exact with the arcade's parallax; the arcade's depth; the colours nearest the arcade's, never a grotesque swap.
2. **The HUD** at its places, with the ENEMY bar for the boss, weapon 2's and 3's icons and an energy of up to 80 (after a perfect range).
3. **Every enemy and every object the arcade shows,** whole, in its own colours, never over 16 sprites a line, no flicker. When a line has no room, the next
   enemy waits out of view (the user's rule). The troopers' squadrons are this round's own look: how many at once is measured, not guessed.
4. **The rules and the timing:** the key moments at MAME's within the gate's holds; never slower than the arcade at the same place. Every cap of the MSX2
   edition that this machine does not need goes.
5. **The sound:** every tune, voice and effect at the arcade's ticks, with an OPL4 and without one, at round 1's levels.
6. **The screens' order:** round 6's last text, round 7's text, the opening, READY?; a death and the return, on the street, among the spikes and at the boss; a
   game over; the end: STAGE CLEAR, the closing, the texts and the bonus.
7. **The hardware:** docs/HW_V9990.md and docs/HW_OPL4.md from the first line of code. **Nothing that no real machine has shown** (tools/v9k/sim/kinds.py): a new
   kind of access is made in a proven way, or told to the main thread at once.
8. **The test ROM:** 65, from a fresh clone, with its two cheat twins and the 7 key at START.

What the checks of rounds 4 and 5 found holds here from the start: the list at the end of section 2 of docs/V9990_ROUND5_PLAN.md.

## 3. The design (the main thread, 2026-12-22, before the measures)

### 3.1 The layers (put right on 2026-12-22 by om1's measures: docs/V9990_PLAN.md, OM1)

- **Layer A is the front, layer B the back,** as in rounds 1 and 4, with the parallax in x: the back's x = (the camera's x >> 2) + 192, its y stands still. No cell of either changes in play.
- **The two stair flights** are drawn into layer A (they stand still). Everybody but the explosions passes behind them, so their cells are drawn over whoever stands there as sprites: round 4's cover
  routine (its presses' gantries). 5 to 6 cells of 16 x 16 in the mean, 18 at the most, 4 on a line.
- **The spikes, the scenery $1B, the turrets and the dome robots are sprites.** The first plan had the spikes and $1B as cells of layer A: they stand in front of every enemy and behind RoboCop, so enemies would have
  passed before them (474 ticks, up to 738 px). As sprites they cost one a line each.
- **The boss's place:** the camera stands still at x 1536. The scenery there, front over back, is composed into layer B ahead of time and switched in one blank, and **the boss's body is layer A alone, moved by A's
  scroll,** as round 2's van, round 4's vehicles and round 5's cab: it costs no sprite. His stride every 5 ticks is a set of names. **Who is behind him** (crate 8, a robot, gunmen, troopers: by their slot against his) **is a
  sprite behind layer A,** the attribute's bit that real machines have shown in rounds 2 to 4; who is before him stands in front of both layers. So the depth is the arcade's in every tick.

### 3.2 The colours (put right on 2026-12-22 by step om3's data: docs/V9990_PLAN.md, OM3)

Bank 0 for both layers in three scenes (camera x 256, 500, 800; dE 1.4 to 3.0 by stretch); at the boss's place the last one stays, and a band writes eight entries of it for the boss alone above his first line (he 2.6, the scenery 1.7;
no hue swapped). Banks 1 to 3 the crowd's as round 4 has them, so that cells are shared byte for byte; the robots' palette 13 takes bank 1's entries 4, 8, 13 and 14 from camera x 800 on, which only the sniper wears, before that.
The user is shown a picture before any colour that the arcade does not have is taken for a character.

### 3.3 The memory

Round 4's table (docs/V9990_MAP4_PLAN.md 3.3) and its segments of the turbo R's RAM. Everything of the round stands in the V9990's memory at once (om3): the boss's patterns in layer A's rows 8-13 and 112-126, the boss's place in
layer B's rows 18-20, the store in A's rows 28-95 and B's from 26 on. So nothing is loaded in play.

### 3.4 The ROM

Round 7 needs 12 to 13 whole banks (four or five of code, five of head, one of tile maps, the grid, the boss bank) and some 30 KB of packed data. **It
comes from the attract's film and the title's picture** (step om0): 16 banks read only in the front, packed into the ends of the effects' banks, shown the same
to the frame. Rounds 1 to 6 keep their data, their code and their timing.

Done (om0, 2026-12-22): **banks 123-125 and 132-142 are free**, 62,476 bytes of the ends as well. With map 5's grid, spawn list and boss bank back (`V9LATER ?= 6,7`, tried: two of round 5's banks move by themselves and it plays as before) **twelve are left: 125 and 132-142.** A step takes them by adding names to `V9R5BANKS` and `V9R5TAILS` in the Makefile (docs/ROM_BUDGET.md, nf0 and om0).
Since then the round's own code and data took them one by one; **since om4s (2026-12-23) one is left, 138**, and the boss's bank, FAR46, is 142, its code A000h-ABFFh and B800h-BFFFh (between them the spikes' sound $29: docs/ROM_BUDGET.md, om4s).

### 3.5 The code

Round 5's way with round 4's banks as the base: its data in the same form, its own hooks, its own gate tables. What serves two rounds by a table or by the map's
number is shared. **Rounds 1 to 6 must then play as in test ROM 64, tick for tick and pixel for pixel** (tests/test_nf2.py's guard and its later forms).

## 4. The steps

One at a time (the budget is for lasting use), each with something that runs at its end.

| Step | What | After |
|---|---|---|
| **om0** | The ROM's room (3.4) | - |
| **om1** | The arcade's round 7 measured in MAME; what our rules cut | - |
| **om3** | The pictures' data: cells, patterns, the fits by scene, the boss, the previews, the proof against MAME | om1 |
| **om2** | The round reached from round 6 and by the 7 key, its rules run to the clear; the frame for the drawing: banks, page 0, hooks, the loader, both layers, the camera, the HUD | om0, om3 |
| **om4** | The crowd and the objects: slots, gate, squadrons, turrets, spikes, robots, flights, the flamethrower, the caps that go, the sounds | om1, om2, om3 |
| **om5** | The boss, the arena, the end and the texts | om4 |
| **om6** | The checks by eyes that did not build it, and what they find mended | om5 |
| **omt65** | Test ROM 65 with its cheat twins; 66 the same with CK7A's mend of the last fight | om6 |

Their briefs: iCloud build/archive/<step>/. One owner a file at a time: the briefs name the files.

**Where they stand (2026-12-22, midnight):** om0, om1 and om3 done. om2 in two parts: the first (the round in the ROM, reached and played to its end) done; the second
draws it from om3's data. om4 in two halves: the rules' (OM4A: everybody in, against MAME's runs) done before om2's second part, since it needs no picture; the
drawing of the crowd and the objects and the spike's sound after it. om5 in two halves as well: the rules' (OM5A: the boss, the shots, the bombs, the gate's rows) done; his
drawing, the arena and the end after om2.

**Since then (2026-12-23):** the round is drawn from its own data (om2's second part, its first half: the layers, RoboCop, the crowd, the bullets, the flights); the crowd has two sprites a line
more (OM4B: the flying trooper, the HUD's first row). Side by side now, since the user's budget allows it until 2026-12-29: the round's own objects drawn (om2b), the boss drawn (om5b), the sound by map
1's standard (om4s). Files that do not overlap, one merge at a time.

**om2 is whole (2026-12-23, 01:10):** the round's own objects are drawn too (the police car, the turrets, the spikes, the bridge's lights, the robots with their fire and bombs, the
flamethrower's men, the fireball), every dot held against om3's model over the arcade's runs (docs/V9990_PLAN.md, OM2B). The gate's count of them is om4d's, the boss om5b's.

**The gate and the full lines (OM4D):** the crowd's gate counts whatever stands on the street beside the crowd, and on a line that is fuller than 16 all the same the explosions, the
grenades and the shots stand behind everything else for that picture.

**The boss (OM5B):** drawn, with his shots, his flash, his death and the closing. His body is layer A alone, as planned; who stands behind him is known by following the arcade's object
slots from the round's first picture on. While he is there nothing gives way on a full line, since nobody in front of him may come after one behind him in the table.

**The sound (OM4S):** every tune, voice and effect of the round at the arcade's ticks and at round 1's levels, with an OPL4 and without one; nothing new is asked of a chip.

**The round is whole (OM6, 2026-12-23):** joined, checked by three readers who had built none of it (CK7A the picture, CK7B the sound and the passages, CK7C the code as a real machine runs it,
and players who want to win), and out as test ROM 65. The one thing they changed: ED-209 waits 20 seconds at the most for those who are still to come, since he never came for a player who had shot
nobody up on the walls; whoever still waits then comes in during his fight (section 3's "everybody comes in" holds that way). No real machine has run it.

## 5. What each step found

Each step adds its section at the end of docs/V9990_PLAN.md; the plan here keeps only what changes the design.
