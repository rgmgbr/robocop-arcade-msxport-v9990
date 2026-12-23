# Round 8, OMNI's own building, on the V9990: the plan (2026-12-23)

The user, 2026-12-22: "Que tal continuarmos o port baseando nas regras de desenho do mapa 1 e OPL4 validados no hardware para continuar
sem ficar parado, ao menos?" Rounds 5, 6 and 7 are whole (test ROM 66), round 8 too since test ROM 67, and wait for the user's own test; a fault told of them goes first.

**The names:** the arcade's round 8 is the user's "mapa 8" and **the code's map 6** (`st_map` 6). This plan says "round 8" for the round and
"map 6" for the code. It goes from round 7's last text to round 8's end, and nothing past it: after round 8 this build ends the game as it
does after round 7 today (the record's name entry, then the front).

Marks: **V** verified (code, tables, runs), **I** inferred. W = ~/msxports-work/v9k. The steps are named oc0, oc1, ... (section 4).

**State (04:50):** the arcade is measured (OC1), the ROM has its room (oc0: 12 whole banks, 90 KB for packed streams); oc3 makes the pictures' data, oc2 brings the round into the game. Sections 1 and 3 are corrected by OC1's measures and oc3's first ones.

## 1. What is known

### 1.1 The arcade's round 8 (step oc1: build/archive/oc1/arcade.md and rules.md; docs/dossiers/F11_map6.md, docs/ARCADE_ANALYSIS.md; V)

- **The place:** 512 x 1,024 px, a building of seven floors climbed in a zigzag by six lifts, 128 px a floor. One opaque tile layer holds the whole picture (123 different cells of 16 x 16); the other is never seen. No parallax; no cell and no colour changes in play.
  RoboCop starts at (384, 1248). The camera (x 256-512, y 1008 up to 256) keeps his feet 16 px over the bottom edge and **goes down again whenever he does** (a lift down, a fall). There is no gate at y 760.
- **The round:** the text "Code 3, OCP police. OMNI security in danger.", TIME 5:00, tune $35, 82 spawn records. Its end: "You've saved OMNI.", BONUS 60000,
  "Watch out. ROBOCOP!".
- **Who and what:** 14 people only (ten thugs $01, nine of them out of doorways, two throwers $1D, one street thug $2B, one sniper $0F) and many machines:

| Type | What | How many |
|---|---|---|
| $1F | the wall turret, 16 x 16 (round 7's) | 34, ten of them at y 543 within 416 px |
| $1C | the dome robot, 32 x 32, its bombs, its flame (round 7's) | 16, up to ten alive and eight in the window |
| $11 | the dropping bar (round 5's) | 6 |
| $17 | the floor spike (round 7's) | 6, two groups of three |
| $18 | **new:** the ceiling laser, a beam of 16 x 112 under its emitter | 6, two groups of three, 32 px apart |
| the lift | its cage of 32 x 80 | 6 |
| $2A v2 | **the boss's half:** round 7's robot in olive, energy 50, at (735, 480) | 1 |
| $2C v2 | **the other half:** ED-209 with its gun apart, energy 30, at (287, 480) | 1 |

- **At once:** up to ten dome robots alive (eight in the window), five people, ten of both, nine bombs, twenty shots, seven explosions. Lines over 16 sprites with everybody in: 14 % of the ticks on 5F (dome robots and their bombs, 32 at the most), under 3 % on every other floor.
- **The fight:** at camera y 256 and x 384 or more the boss point; 63 ticks later both robots stand on the top floor, and **from then on the camera is free: he can walk back and take lift 6 down while both live** (their legs show at the top of 6F's picture). $2C walks between x 287 and 431, $2A between 591 and 735, in strides of 16 px, one every 9 ticks: they never meet each other,
  they hide nobody, and lift 6's cage hides a part of $2C. The ENEMY bar shows the stronger one's energy, **3 points a cell**. Each goes in 118 ticks of explosions; the round ends 5 ticks after the second is gone.

### 1.2 Where this edition stands (V)

- **The rules are in the tree:** the MSX2 edition's map 6, released in 1.0.0 and 1.0.1 (its boss bank, far10.asm, far23.asm, far27.asm, far28.asm and others), with its caps and its 25 Hz pictures. The V9990 build has never run them.
- **Nothing of it is drawn on the V9990,** and no V9990 data of it exists. Its grid, spawn list and boss bank are out of the ROM (the Makefile's V9LATER).
- **Drawn already on other rounds:** every person of this round, the turrets, the robots, the spikes, the bars, the lifts of rounds 4 and 5, round 7's boss (the same eight frames as $2A v2's), ED-209 (round 1).
- **The ROM was full** after round 7 (one whole bank and some 19 KB of banks' ends left); step oc0 made the room (3.4).

## 2. When it is done

Section 2 of docs/V9990_ROUND7_PLAN.md holds here word for word, with round 8's names: the pictures dot for dot with the colours nearest the arcade's; the HUD; everybody and everything whole, never over 16 sprites a line, nobody left out, no flicker; the
arcade's rules and moments; the sound at round 1's levels; every screen's change over black; docs/HW_V9990.md and docs/HW_OPL4.md from the first line of code, nothing that no real machine has shown (tools/v9k/sim/kinds.py). The next test ROM with
its two cheat twins and the 8 key at START.

## 3. The design (the main thread, 2026-12-23; corrected by the measures the same morning)

### 3.1 The layers

- **Layer B is the scenery, whole.** The world is 512 px wide, as wide as the name table: no column ever comes in, only rows, as the camera climbs (a ring of 64 rows, as round 5's).
- **Layer A scrolls with it, dot for dot, and holds what stands on the world's grid,** as names: the lasers' beams with their emitters and the spikes (all at (7, 15) modulo 16). They need colours of their own there: in the scenery's bank they would lose 9 to 11 dE. What moves by single dots stays sprites (the people, the bars, the cages, the dome robots). A sprite's own bit puts
  it before or behind the layer: it gives every depth of the arcade's but a grenade's against a laser.
- **Both big robots are layer A, at the same time, and nothing else is in it then:** both stand at (15, 0) modulo 16 in every tick, so each stride is a new set of names and nothing of theirs costs a sprite. While they live, layer A is theirs at camera y under 512, the walk's from there down (oc3).
- **The HUD's bottom group fills the lines of everybody's feet** (lines 196 to 211, the floor on 204: five sprites). By the arcade's own courses and 16 sprites a line, 5F would show 3.9 of its 5.1 people and robots with it and 4.7 without it, and somebody would wait outside in 60 % of its ticks against 22 (build/archive/oc7/room5f.py). Layer A is empty from 4F up to the
  boss point: step oc7 draws POWER there on those floors, once the round stands and is proven with sprites.
- **A hit makes one of them green, not both:** the robot that is hit is drawn by the names of a second, green set of patterns. No colour is written for it, and both can be hit in one tick (oc3).

### 3.2 The colours

Bank 0 the scenery's and the cages', with one cut by the height, at camera y 900 in the first lift: its entry 12 is the teal of 1F's glass bricks under it and the signs' red above, and bank 1's 4, 8, 13 and 14 go from the sniper to the dome robots there. A second cut at camera y 329, in the last lift: entry 9 is the keypads' green light under it and, over it, the yellow of the black and yellow stripes beside the top floor's shaft, the map's only yellow, which had gone to a green (nothing shows on both sides of its cut). Layer A wears bank 1 in the walk; in the fight bank 3: both robots in 12 shared colours and 3 greens (mean loss 1.8 dE; 3.4 and 3.9 with 7 and 8 colours of their own: oc3). The crowd's banks as rounds 4 to 7 have them, so that their cells are shared byte for byte. The user is shown a picture before a colour that the arcade does not have is taken for a
character.

### 3.3 The memory

Round 7's table. Everything of the round is in the V9990's memory before the window opens; nothing is loaded in play.

### 3.4 The ROM

Step oc0 made the room out of what no round reads while it is played: round 1's patterns are packed streams now, unpacked ahead of the set-ups; round 2's streams and the front's layer lie in other banks' ends; two banks of the MSX2 edition (its ending, its cage's drawing on the V9958) are out by a switch, `V9FAROUT`, that brings them back. **Free: 39, 47, 58, 126, 138 and
173-179, and 90 KB in the ends of others for packed streams,** taken by names in the Makefile's `V9R8BANKS`, `V9R8BANK0`, `V9R8TAILS` (docs/ROM_BUDGET.md). The tunes stay as they are: the music is what real machines have shown last.

### 3.5 The code

Round 7's banks as the base, with round 5's climb. Where a table or the map's number serves both rounds, one copy serves both. **Rounds 1 to 7 must then play as in test ROM 66, tick for tick and dot for dot.**

## 4. The steps

| Step | What | After |
|---|---|---|
| **oc0** | The ROM's room (3.4) | - |
| **oc1** | The arcade's round 8 measured in MAME; what our rules cut | - |
| **oc3** | The pictures' data: scenery, machines, both robots, the colours, the previews, the model and the proof against MAME | oc1's runs |
| **oc2** | The round reached from round 7 and by the 8 key, its rules run to the clear | oc0 |
| **oc2b** | The round drawn: the layers, the camera, the HUD, the crowd, then the round's own machines | oc2, oc3 |
| **oc4** | The rules as the arcade's: everybody and everything in, no cap; the crowd's gate | oc1; oc2 |
| **oc5** | The two robots: their rules, their drawing, the end and the texts | oc1; oc2 |
| **ocs** | The sound (the laser's $27 is not in the ROM yet; which others this round asks for, oc1 says) | oc1, oc0 |
| **oc7** | POWER in layer A on 4F to 6F, where the layer holds nothing else: its five sprites a line stand on the lines of everybody's feet (3.1) | oc2b, oc4 |
| **oc8** | The pace of 4F and 5F with everybody alive: more of a tick runs from RAM; a list longer than the sprite table keeps what stands | oc4, oc2b, oc7 |
| **oc6** | All joined; the checks by eyes that did not build it; the test ROM | all |

Their briefs: iCloud build/archive/<step>/. One owner a file at a time: the briefs name the files.

## 5. What each step found

Each step adds its section at the end of docs/V9990_PLAN.md; the plan here keeps only what changes the design.
