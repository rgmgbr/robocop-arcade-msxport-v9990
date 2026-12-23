# Round 9, the OMNI tower, and the ending, on the V9990: the plan (2026-12-23)

The user, 2026-12-22: "Que tal continuarmos o port baseando nas regras de desenho do mapa 1 e OPL4 validados no hardware para continuar
sem ficar parado, ao menos?" Rounds 5 to 8 are whole (test ROM 67) and wait for the user's own test; a fault told of them goes first.

**The names:** the arcade's round 9 is the user's "mapa 9" and **the code's map 7** (`st_map` 7), the last one. This plan says "round 9" for the
round and "map 7" for the code. After it the arcade shows **the ending** (its round 10, map 8 in its tables: no play) and then the name entry.
Both come into one test ROM: with it the game is whole, from START to THE END.

Marks: **V** verified (code, tables, runs), **I** inferred. W = ~/msxports-work/v9k. The steps are named ot0, ot1, ... and ote for the ending (section 4).

## 1. What is known

### 1.1 The arcade's round 9 (docs/dossiers/F12_map7.md, checked twice in 2026-11; V where that says V; step ot1 measures what is missing)

- **The place is an L:** a shaft one window wide (x 256-511) and 1,280 px tall (y 512-1791), then a row 768 px wide on top (x 256-1023, y 256-511). The camera goes from (256, 1520) up to y 256, then right to x 768.
- **Seven lifts:** (480, 1768-1656), (288, 1656-1528), (480, 1528-1400), (288, 1400-1272), **the long one with stops** (384, 1272-760: stops at 1144, 1016, 888), (480, 760-632), (288, 632-488); then right on y 479.
- **The round:** its text, TIME 5:00, tune $37, 75 spawn records. Who and what: 35 wall turrets $1F, 12 thugs $01, 11 dome robots $1C, 9 ceiling lasers $18 in groups of three, 4 throwers $1D, a spike $17, a bar $11: all of them drawn already in round 8. And four new ones, below.
- **The set piece on the top floor,** in its order:
  1. at camera x 465 the kidnapper $27 and the president $28 stand at x 736; at camera x 512 the boss point: the camera stops (515), the tune fades, $38 begins; the kidnapper drags the president off to the right;
  2. **ED-209 with a missile pod, $25** (832, 479), energy 60: strides of 16 px, 208 px to the left and back; a burst of three shells every 48 ticks; at a stomp far from RoboCop a **homing missile $26**, near him a lob;
  3. it dies in 30 explosions; tune $39; the camera is free to the right, up to x 768;
  4. the kidnapper comes in from the right, shoots standing, goes back, **leans out beside the president for 16 ticks: the only moment he can be hit**; the president stops RoboCop's shots all the rest of the time;
  5. the kidnapper dies: the clock stops, no jingle; the president walks to RoboCop, 48 px from him both stop, and they talk in a box: "[Nice shooting son ! / What's your name?]", "[Murphy, Alex Murphy!!]" (voice $4B), then STAGE BONUS, RESCUE PRESIDENT - 100000, STAGE CLEAR - 70000, ALL CLEAR - 100000;
  6. the ending.

### 1.2 The arcade's ending (docs/dossiers/F9F13_bonus2_ending.md, sections 4.1, 4.2, 5; V)

A picture of 144 x 128 px (RoboCop and the car, 34 colours) with the city's skyline sliding behind it, a pixel every two frames; the credits rise beside it, a line every two frames, inside lines 64-191; tune $33. Six states: 78 frames of fading out, 82 of fading in, 6 held, 2,705 of credits, 127 of THE END & ALL OVER, 58 of
fading out: 52 seconds. Then +270,000 points, the name entry with tune $3D (RD shows "AL"), BEST PLAYERS, the title.
**The port's own lines,** the user's decisions of 2026-11-24, stand as in the MSX2 edition's ending (tools/msxending.py): after the arcade's credits "UNOFFICIAL / FAN PORT" and "MSX PORT BY / RODRIGO / G. M. GARCIA".

### 1.3 Where this edition stands (V)

- **The rules are in the tree:** the MSX2 edition's map 7, released in 1.0.0 and 1.0.1: msx/ed25.asm ($25, $26), kid27.asm and kid27e.asm ($27, $28, the end's states and the box), far22.asm (the map's boss bank), msx/lift_far.asm (the long lift), far13.asm with tools/msxending.py (the ending on the V9958); models in Python: tools/ed25sim.py.
  With that edition's caps (one dome robot at a time), its scale of ED-209 (80 %; this edition shows the arcade's size) and its 16 colours. The V9990 build has never run them.
- **Nothing of it is drawn on the V9990,** and none of it is in the ROM: the grid, the spawn list and FAR22 (`V9LATER` 7), FAR13 and FAR21 (`V9FAROUT`), the voice $4B, the ending's picture.
- **The ROM is full:** no whole bank free, 45 KB of places for packed streams and 10 KB at the effects' banks' ends (mkrom's own words on 5f2d1ba2).
- **FAR34 has 10 bytes left and FAR35 5** (docs/ROM_BUDGET.md, oc2): the choices of a new round need a place of their own.

## 2. When it is done

Section 2 of docs/V9990_ROUND7_PLAN.md holds here word for word, with round 9's names: the pictures dot for dot with the colours nearest the arcade's; the HUD; everybody and everything whole, never over 16 sprites a line, nobody left out, no flicker; the arcade's rules and moments; the sound at round 1's levels; every screen's change over black;
docs/HW_V9990.md and docs/HW_OPL4.md from the first line of code, nothing that no real machine has shown (tools/v9k/sim/kinds.py). The next test ROM, 68, holds round 9 and the ending, with its two cheat twins and the 9 key at START.

## 3. The design (the main thread, 2026-12-23, before the measures)

### 3.1 The layers

- **Layer B is the scenery.** The shaft is exactly one window wide: 32 of the name table's 64 columns, the camera at x 256 throughout. So (I) columns 32-63 can hold the top row's x 512-767 from the round's set-up on, unseen, and columns 0-31 can take x 768-1023 while the camera is locked at 515: **rows come in during the climb, as in round 8, and no column in play.** ot1 says whether he can
  ever go back to the left of 512 once the columns are gone, and whether he can ride down again from the top.
- **Layer A in the shaft is round 8's:** the lasers' beams, the spike, POWER where layer A holds nothing else.
- **Layer A in the fight is $25's,** as round 7's and 8's robots are: the camera stands still, and it walks by 16 px, so its places have one remainder modulo 16. The missile, the shells and the lob are sprites. A hit makes it green by a second set of patterns or an exchange of its entries, as ot3's measures say.
- **The kidnapper and the president are sprites,** on the still camera at x 768, with RoboCop and the HUD alone on their lines (I: 16 a line is enough; ot1 counts it).
- **The box of the talk:** names of layer A over the picture, or sprites: ot3 says which.
- **The lifts' cages, the turrets, the robots, the bar:** round 8's, byte for byte.

### 3.2 The colours

Bank 0 the scenery's and the cages', cut by height where one set does not serve all the floors; banks 1 to 3 round 8's, so that the crowd's cells are shared. $25 in layer A's bank. The president's blue and the kidnapper's olive suit: ot3.

### 3.3 The memory

Round 8's table. Everything of the round is in the V9990's memory before the window opens; nothing is loaded in play.

### 3.4 The ROM

Step ot0 makes the room. Estimated need: code four or five banks, the head five (or none, if a head can be a stream unpacked into the machine's memory: ot0 says), grid and spawn list one, the voices and effects of the round one or two, the ending one; streams some 40 KB for the round and 13 KB for the ending.
docs/ROM_BUDGET.md, "What could still be had, for round 9 and the ending", is the list it begins with.

### 3.5 The code

Round 8's banks as the base. **Whatever serves rounds 8 and 9 with a table's difference is one copy,** if rounds 1 to 8 then play as in test ROM 67, tick for tick and dot for dot.

### 3.6 The ending

P1 mode too, by the front's ways (every screen over black, palettes in the blank): the car and RoboCop in one layer, the skyline in the other, the credits as names of the layer that is free beside the picture, or sprites; the arcade's own speed. Its data are streams, its code one bank. The way in from the round's last state, the way out to the name entry.

## 4. The steps

| Step | What | After |
|---|---|---|
| **ot0** | The ROM's room (3.4) | - |
| **ot1** | The arcade's round 9 measured in MAME, from round 8's last text to the ending's first frame; what our rules cut | - |
| **ote** | The ending: its data, its drawing, its sound, the way into the name entry | ot0's first bank |
| **ot3** | The pictures' data: the tower, $25, the missile, the kidnapper and the president, the box, the colours, the previews, the model and the proof against MAME | ot1's runs |
| **ot2** | The round reached from round 8 and by the 9 key, its rules run to the rescue, its last state into the ending | ot0 |
| **ots** | The sound: what this round asks for and the ROM does not have, the four tunes at round 1's levels | ot1, ot0 |
| **ot2b** | The round drawn: the layers, the L's camera, the HUD, the crowd, the round's own machines | ot2, ot3 |
| **ot4** | The rules as the arcade's: everybody and everything in, no cap; the crowd's gate; the long lift | ot1; ot2 |
| **ot5** | $25 and its missiles, the kidnapper, the president, the talk: rules and drawing | ot1; ot2, ot3 |
| **ot6** | All joined; the checks by eyes that did not build it; test ROM 68 | all |

Their briefs: iCloud build/archive/<step>/. One owner a file at a time: the briefs name the files.

## 5. What each step found

Each step adds its section at the end of docs/V9990_PLAN.md; the plan here keeps only what changes the design.
