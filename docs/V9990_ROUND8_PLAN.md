# Round 8, OMNI's own building, on the V9990: the plan (2026-12-23)

The user, 2026-12-22: "Que tal continuarmos o port baseando nas regras de desenho do mapa 1 e OPL4 validados no hardware para continuar
sem ficar parado, ao menos?" Rounds 5, 6 and 7 are whole (test ROM 66) and wait for the user's own test; a fault told of them goes first.

**The names:** the arcade's round 8 is the user's "mapa 8" and **the code's map 6** (`st_map` 6). This plan says "round 8" for the round and
"map 6" for the code. It goes from round 7's last text to round 8's end, and nothing past it: after round 8 this build ends the game as it
does after round 7 today (the record's name entry, then the front).

Marks: **V** verified (code, tables, runs), **I** inferred. W = ~/msxports-work/v9k. The steps are named oc0, oc1, ... (section 4).

**State:** section 3 is the main thread's design before the measures; the steps correct it.

## 1. What is known

### 1.1 The arcade's round 8 (docs/dossiers/F11_map6.md, docs/ARCADE_ANALYSIS.md; V unless marked)

- **The place:** 512 x 1,024 px, a building of seven floors climbed in a zigzag by six lifts, 128 px a floor. One tile layer holds the whole picture (126 different
  cells of 16 x 16); the other is empty (I: its picture has nothing in it). No parallax. The camera goes x 256-512 and y 1008 up to 256. RoboCop starts at (384, 1248).
- **The round:** the text "Code 3, OCP police. OMNI security in danger.", TIME 5:00, tune $35, 82 spawn records. Its end: "You've saved OMNI.", BONUS 60000,
  "Watch out. ROBOCOP!".
- **Who and what:** 14 people only (ten thugs $01, nine of them out of doorways, two throwers $1D, one street thug $2B, one sniper $0F) and many machines:

| Type | What | How many |
|---|---|---|
| $1F | the wall turret, 16 x 16 (round 7's) | 34, ten of them at y 543 within 416 px |
| $1C | the dome robot, 32 x 32, its bombs, its flame (round 7's) | 16, up to 8 alive and 6 in view |
| $11 | the dropping bar (round 5's) | 6 |
| $17 | the floor spike (round 7's) | 6, two groups of three |
| $18 | **new:** the ceiling laser, a beam of 16 x 112 under its emitter | 6, two groups of three, 32 px apart |
| the lift | its cage of 32 x 80 | 6 |
| $2A v2 | **the boss's half:** round 7's robot in olive, energy 50, at (735, 480) | 1 |
| $2C v2 | **the other half:** ED-209 with its gun apart, energy 30, at (287, 480) | 1 |

- **The fight:** at camera y 256 and x 384 or more both robots come at once, on the top floor. The camera goes on following RoboCop over x 256-512. Each robot walks 144 px to and fro in strides of 16 px,
  one every 9 ticks; their boxes never meet, and together they span more than one screen. The ENEMY bar shows the stronger one's energy.

### 1.2 Where this edition stands (V)

- **The rules are in the tree:** the MSX2 edition's map 6, released in 1.0.0 and 1.0.1 (its boss bank, far10.asm, far23.asm, far27.asm, far28.asm and others), with its caps and its 25 Hz pictures. The V9990 build has never run them.
- **Nothing of it is drawn on the V9990,** and no V9990 data of it exists. Its grid, spawn list and boss bank are out of the ROM (the Makefile's V9LATER).
- **Drawn already on other rounds:** every person of this round, the turrets, the robots, the spikes, the bars, the lifts of rounds 4 and 5, round 7's boss (the same eight frames as $2A v2's), ED-209 (round 1).
- **The ROM is full:** one whole bank (138) and some 19 KB of the effects' banks' ends are free. Round 8 needs about 12 banks and 45 KB.

## 2. When it is done

Section 2 of docs/V9990_ROUND7_PLAN.md holds here word for word, with round 8's names: the pictures dot for dot with the colours nearest the arcade's; the HUD; everybody and everything whole, never over 16 sprites a line, nobody left out, no flicker; the
arcade's rules and moments; the sound at round 1's levels; every screen's change over black; docs/HW_V9990.md and docs/HW_OPL4.md from the first line of code, nothing that no real machine has shown (tools/v9k/sim/kinds.py). The next test ROM with
its two cheat twins and the 8 key at START.

## 3. The design (the main thread, 2026-12-23, before the measures)

### 3.1 The layers

- **Layer B is the scenery, whole.** The world is 512 px wide, as wide as the name table: no column ever comes in, only rows, as the camera climbs (a ring of 64 rows, as round 5's).
- **Layer A scrolls with it, dot for dot, and holds what stands on the world's grid of 8 px,** as names: the lasers' beams, the spikes, whatever else the depth allows. A sprite can stand before layer A or behind it, by its own bit. What moves by single dots stays sprites (the people, the bars, the cages, the robots of 32 x 32).
- **Both big robots are layer A, at the same time.** Both walk by 16 px from places that are 15 past a multiple of 16 (735 and 287), at the same height: with A's scroll at the world's plus one dot both lie on the grid of names together, so each stride is a new set of names and nothing of theirs costs a sprite. All pictures of both, both ways, stand in the V9990's memory (I:
  their size, step oc3). ED-209's gun moves apart from its body: names too where its places are on the grid, else sprites.
- **A hit makes one of them green, not both.** The layer has one bank of colours, so each robot has pens of its own in it (7 or 8 each, as round 7's boss has 8), and the flash changes that robot's.

### 3.2 The colours

Bank 0 the scenery's, by floors if one fit does not serve them all. In the fight layer A takes a bank of its own if the sprites there can spare one (the people are gone by then: I); before it, the scenery's. The crowd's banks as rounds 4 to 7 have them, so that their cells are shared byte for byte. The user is shown a
picture before a colour that the arcade does not have is taken for a character.

### 3.3 The memory

Round 7's table. Everything of the round is in the V9990's memory before the window opens; nothing is loaded in play.

### 3.4 The ROM

Step oc0 makes the room, for this round and as much as it can for what comes after it, from what no round reads while it is played: round 1's patterns (55,296 bytes, read once at its set-up, 15 to 16 KB packed), columns of round 2 that are there twice (320, 192 different), code of the MSX2 edition that never runs here (FAR21, FAR28), cells that nothing reads (195, 231). The
tunes (7 to 8 banks) stay as they are: the music is what real machines have shown last.

### 3.5 The code

Round 7's banks as the base, with round 5's climb. Where a table or the map's number serves both rounds, one copy serves both. **Rounds 1 to 7 must then play as in test ROM 66, tick for tick and dot for dot.**

## 4. The steps

| Step | What | After |
|---|---|---|
| **oc0** | The ROM's room (3.4) | - |
| **oc1** | The arcade's round 8 measured in MAME; what our rules cut | - |
| **oc3** | The pictures' data: scenery, machines, both robots, the colours, the previews, the model and the proof against MAME | oc1's runs |
| **oc2** | The round reached from round 7 and by the 8 key, its rules run to the clear; the layers, the camera, the HUD, the crowd | oc0, oc3 |
| **oc4** | The rules as the arcade's: everybody and everything in, no cap; then the machines drawn and the crowd's gate | oc1; oc2 |
| **oc5** | The two robots: their rules, their drawing, the end and the texts | oc1; oc2 |
| **ocs** | The sound (the laser's $27 is not in the ROM yet; which others this round asks for, oc1 says) | oc1, oc0 |
| **oc6** | All joined; the checks by eyes that did not build it; the test ROM | all |

Their briefs: iCloud build/archive/<step>/. One owner a file at a time: the briefs name the files.

## 5. What each step found

Each step adds its section at the end of docs/V9990_PLAN.md; the plan here keeps only what changes the design.
