# Map 2 on the V9990: the plan (2026-12-12, revised after its review)

**Closed on 2026-12-18 as test ROM 53 has it** (f0531b1c; the user: "esta tudo perfeito na rom 53. por que nao começamos o
bonus stage logo?"). The next round's plan: docs/V9990_BONUS_PLAN.md. m2apt's and m2dor's code was merged after test ROM 53
was built and is out of main again (a85f3d70 restores 6e2d325d's msx/ and tests/); m2lim, m2fin and m2saf were never
merged. To bring the two back: `git diff a85f3d70 5cdd170f -- msx tests` is their code.

Map 2 here is the arcade's round 2 and the code's map 2. This plan covers map 2, with the round's change into it and out
of it, and nothing past it. The user's rule (2026-12-12): "nunca iremos pular os mapas enquanto nao estiverem
finalizados". Map 2's exit hands over to round 3, the shooting bonus round. That round is planned only once map 2 is
finished.

**The user's order** (2026-12-12, on test ROM 42): "ficou excelente, muito próximo! podemos dar como encerrado o mapa 1
finalmente! vamos prosseguir para o proximo mapa 2 e focar no término dele, seguindo os padroes que conseguimos no mapa 1".

**Sources.** This plan rests on the survey's four reports in build/archive/m2p/:
- arcade.md: the arcade, with this survey's MAME runs m2n (the clear) and m2q (every enemy alive);
- msx2.md: what the MSX2 edition built for map 2;
- engine.md: the V9990 engine;
- rom.md: the ROM's room.

Their marks are kept: **V** verified (code, tables, logs, runs), **I** inference. Where a choice below rests on a code fact,
the fact was read again for this plan:
- the ledger's K10a, K4e and K4h sections (the sprites' depth bit, the layers' priority, the canvas);
- the Makefile (the stubs, the far banks' `--far` list, the V9990 targets, `test:`);
- msx/v9k/v9r.asm (the cell-blob limit, `obj_slots`, `obj_boom`);
- the far banks' sizes in test ROM 43's build (SP/v9k/cr5/build/rom/game_v9k_test43.far*.bin);
- CR5's report and CR6's brief (build/archive/cr5, cr6);
- the names in use (section 3).

Section 7 lists the review's points (2026-12-12) and where each is answered.

Paths: MAIN = the main checkout (robocop-arcade-v9990); SP = the session's scratchpad.

---

## 0. Where things stand (V, 2026-12-12)

- **main 86650c5:** CR5 merged. Test ROM 43 is d5b97fbf...; make test gives 190 OK, 18 skipped (build/archive/cr5/cr5.md).
  The survey read main dab7a21 (test ROM 42's code). CR5 added ED-209's wait for the field queue and the join fix in
  msx/ed209.asm, msx/v9k/v9gate.asm, msx/equ.inc, tools/mkrom.py (CR5F), tools/v9k/cr4/cr4_win.py and tools/v9k/cr5/.
- **CR6 runs now, on map 1** (build/archive/cr6/BRIEF_cr6.md; branch cr6 from 86650c5, clone SP/v9k/cr6). Record 48
  comes during ED-209's fight, as in the arcade (the user's option 3, 2026-12-12). It makes **test ROM 44**.
  - Its brief gives no file list. From its items (I), it edits msx/ed209.asm and msx/v9k/v9gate.asm, a build switch
    (tools/mkrom.py, as CR5F did; perhaps msx/equ.inc) and CR4's reserves (tools/v9k/mkv9game.py `write_cr4_reserves`,
    v9cls.inc).
  - It also writes tools/v9k/cr6/ and docs/V9990_PLAN.md, and perhaps docs/ARCADE_ANALYSIS.md (REA on record 48's
    trigger).
  - It takes both openMSX lanes (cr6, cr6b).
- **Map 1 comes first.**
  - CR6 keeps its files and the lanes: no map 2 step edits them while it runs.
  - Map 2's test ROMs are numbered after it: **45** for the first and **46** for the next. If map 1 takes more numbers,
    they are the next free ones.

## 1. Map 2, and what this edition must do for it

### 1.1 The arcade's map 2 (arcade.md)

**The picture.**
- **One tile layer (V).** The back layer has no block on map 2. Its pen 0, black, is the backdrop, and 40.9 % of the
  front's pixels are transparent. There is no parallax.
- **The camera (V).** It goes right along the upper street (x 256-768 at y 256), then down at x 768 (y 256-512), then
  right along the lower street (x 768-1280 at y 512): 1,280 px of travel. From the boss point T it is fixed at
  (1280, 512).
- **The colours (V).** The palette never changes in play. The front shows 16-49 colours in a 256 x 240 window, 47-49 on
  the upper street. The whole screen shows 84-103 colours.

**The depth (V: arcade.md a.3, b.2), back to front.**
1. The black backdrop, then the scenery (the front tile layer).
2. The solids: crates, drums, pickups, the ITEM marker.
3. List 1: most enemies, the bars, the police car, the van's door.
4. List 2: a van passenger on his way out.
5. List 3: the van's body, wheels, smoke and window gunman, its riders, the bike's wheels, the grenades.
6. List 5: records 38-41, 50, 51, 54, 60, 66 and 67, and the passengers once out.
7. RoboCop.
8. The enemies' bullets and shells, then his shots.
9. List 4, in front of every sprite: the rubble $0B, the railings $0A, every explosion $0E, the HELP bubble.
10. The text layer: the HUD, the texts, the shutter.

A passenger stays hidden under the van's body until he passes its edge, and RoboCop stands in front of every part of the
van.

**What lives there (V).**
- 68 spawn records and the van's 10 children (2 riders, 8 passengers): 78 in all.
  - The thugs: $01 (21 records, 12 of them doorway thugs), $2B (11), the gunmen up high $02 (6), the chainsaw thugs $09
    (4), the bald throwers $1D (4).
  - The doorway groups: three thugs at (687, 479) and four at (959, 735), each 32 ticks apart.
  - The two hostage pairs $03/$04, the two motorcycles $05.
  - The two dropping bars $11: only punches hurt them, and the map cannot be passed without punching them.
  - The scenery records: 10 rubble pieces $0B and 3 railing pieces $0A. The police car $19.
  - The solids: crates, drums, and two weapon crates (weapons 1 and 2).
- **The boss, the van $0C** (energy 12), with its riders and its window gunman (shells).
  - During the fight it rocks between about x 1445 and 1546.
  - At energy 0 it rolls to x 1439, opens its door and lets out **8 passengers, one every 33 ticks**.
  - The round clears when the eighth passenger's body is gone.
  - In MAME run m2n: T at tick 1194, the van at T + 63 = 1257, D (its energy 0) at 1644, S (its stop) at 1724, C (the
    clear) at 2082.

**The lines over 16 sprites (V).** As the V9990 counts them (every cell on its 16 lines) / as pixels:

| | All | Without the props | Without the props and the van's body and wheels |
|---|---|---|---|
| MAME run m2n, the whole map | 61.7 % / 38.4 % of the ticks | 39.0 / 32.2 | 7.1 / 2.2 |
| MAME run m2n, the van's arena | 99.4 / 67.7 | 68.9 / 61.3 | 4.2 / 0.3 |
| MAME run m2q, the upper street east | 78.2 / 74.3 | 67.3 / 60.4 | the same |

**The pace (V).** The one reference is the pace.txt of MAME runs m2n and m2q, by 5 s window (T5). Run m2n gives 27.50
ticks a second over the map, and 20.29 in the 5 s before T.

**The sound (V).**
- The tunes: $35, the boss tune $38, the jingle $3B.
- New OKI phrases: $4D, $4F (and $47).
- New effects: $09, $13, $19 with $1A, $2A.

### 1.2 Where this edition stands (main 86650c5, test ROM 43's code)

- **Map 2 is never reached (V).** At map 1's end the V9K flow closes the shutter and goes to the front, and the next game
  starts at round 1.
- **The engine serves one map (V):**
  - one set of blobs, with map 1's constants assembled in;
  - map 1's camera: the parallax at 1/4 and a fixed Y scroll;
  - map 1's special objects;
  - the gate for map 1 only (G_MAPS 01h).
- **Map 2's logic is the MSX2 edition's, and it runs (V).** Its data is in the ROM (M2, S2). It carries 18 caps and cuts of
  the MSX2 edition (msx2.md (b)).
- **What the code draws on map 2 today (V unless marked):**
  - drawn: RoboCop, his shots of weapons 0-1, the bullets, and the types $01, $2B, $1D, $02, $05, $0E;
  - not drawn: the taker, the hostages, the $09s, the solids, the pickups, the ITEM marker, the bars, the props, the car,
    the riders and the van;
  - `obj_ed` tests no map, so a stray ED-209 may show in the van's fight (I);
  - `obj_boom` draws the crates' and the grenades' explosions only with ED_PH 0 and VBM_ON 2, anchored at map 1's fixed y
    ("its page line + 256": msx/v9k/v9r.asm). On map 2, ED_PH is the van's phase (I, Risk 8);
  - `obj_slots` draws map 2's run XS_B2 (XS_N2 slots) but no second run there (XS_BB is map 1's). It draws the hostage's
    H_BLK only while h_on (v9r.asm).
- **The room:**
  - The ROM has 5 whole free banks (V on test ROM 42's map; I that CR5 added none). Map 2's data needs 18-25 with shared
    cells, or 38-42 as a set of its own (I: rom.md calls the cell figures "a forecast from the frame tables").
  - 31-32 banks of MSX2-only data can go (V, the sizes). 8 of them are map 1's ED, whose reader is in msx/ed209.asm
    (CR6's file now).
    - With every MSX2-only blob out, 36-37 banks are free.
    - Without ED, 28-29 are free.
    - m2a's far banks take 1-2 of them (rom.md (d); I for the sums).
  - The renderer's page-0 code has 16-35 bytes free (V).
  - The cell-blob table holds 4 blobs (V: msx/v9k/v9r.asm, "more than 4 cell blobs").
  - Several far banks are nearly full: section 4.2 (V).
- **The shutters (V)** use layer A's spare name rows 0-26. A 512-line map leaves none spare.
- **The tools (V):**
  - MAME's map 2 walks and the V9990 capture work. MAME run m2n reproduces `make walk2`'s r4n.
  - The converters assume map 1 (v9conv asserts a fixed y).
  - The port has no course that walks map 2.

### 1.3 What "map 1's standard" means for map 2 (the acceptance list)

1. **The pictures.**
   - The scenery pixel-exact.
   - The colours nearest the arcade: scene banks by (x, y), raster swaps, never a grotesque colour swap.
   - The arcade's depth (1.1): the props and list 4 in front, the van's arena in its order (T1, T2, D2).
   - No parallax, as in the arcade.
2. **The HUD** at its places (layout A), with weapon 2's icon and the ENEMY bar for the van.
3. **Every enemy:**
   - the 78 records come: never came 0, counting held spawns, the doorway groups included;
   - the window's enemies near MAME's by stretch (arcade.md c.4);
   - never over 16 sprites a line, no flicker, every character in its own colours;
   - no sprite piece cut: v9_miss 0, with every piece of every shown object drawn.
4. **The timing.**
   - The logic runs tick for tick.
   - The key ticks (T, T + 63, D, S, the passengers, C) are MAME's, within the gate's holds.
   - The pace is never slower than the arcade's at the same place (T5).
5. **The sound:** the tunes, the OKI phrases and the effects at the arcade's ticks, with the OPL4 and without it.
6. **The round's change.**
   - Map 1's clear into map 2: the texts, the bonus, the intro, READY?, the gun's draw and the opening.
   - Map 2's end: STAGE CLEAR, the closing, the texts and +20,000.
   - A new life on map 2, and the shutters.
   - A game over on map 2, through the name entry to the front.
7. **The test ROM.**
   - Checked on every course: the idle path from power-on with and without the MoonSound, map 1's courses with no
     regression, map 2's courses, v9check, paltime, the pace and the V9958 quiet check.
   - Also: the FS-A1ST, and a power-on with random RAM (rg_ram_random).
   - Built from a fresh clone.
   - **Before it goes to testers with real machines:**
     - its new V9990, OPL4 and R800 accesses are reviewed against the datasheets, pages cited;
     - its notes tell those testers what to set up, what to look at on map 2 and how to report;
     - the notes say "tested in emulation only".
   - Validated by the user.

---

## 2. Decisions

### 2.1 For the user (only real preferences; previews where it is art)

Each question goes to the user as soon as its facts or previews are ready.

**The default.** Every wait has a deadline, and the port never stops. If no answer has come when the step that needs it
starts, that step builds the recommended option:
- behind a build switch where the option is code;
- the user's later answer flips the switch, or starts the rework given below.

Art is shown before it ships: no test ROM shows a look whose previews the user has not been sent.

**D1. The van's end and the street's backlog.**

The user's map 1 rules:
- "(1) O ED-209 espera": the street's backlog comes in before ED-209;
- "NENHUM inimigo deve aparecer apos a morte do ed-209. ele é o boss. Morreu a fase encerra".

On map 2 the arcade itself goes on after the boss's death (V): the van stops, opens its door, and its 8 passengers come out
one every 33 ticks. In MAME run m2n that is 15.4 s from D to C, 12.6 s of it from the van's stop. The round ends when the
last one is gone.

| Option | What happens | Cost |
|---|---|---|
| **(a) The arcade's sequence (recommended)** | The passengers are the van's own end. The street's backlog at the boss point comes in first, and the van waits for it, as ED-209 does. No other enemy comes in from the van's death on. The round ends when the last passenger is gone | The van comes later than the arcade's by the backlog's wait, as ED-209 does on map 1 |
| (b) The map 1 rule, read literally | The round ends at the van's death | 8 of the arcade's enemies never come, against "every enemy the arcade shows" |

Needed by m2j (the van) and m2t (the gate). **Default:** (a), with a build switch in van.asm's end rule.

**D2. The look of map 2's pictures, the props' depth and the van's arena (the previews of step m2b).**

**Decided (the user, 2026-12-12, option A): design L5.** Step d2s measured it beside L4t (build/archive/d2s/d2s.md; the
ledger's D2S subsection).
- **The layers:** both tile layers on palette bank 0 (R#13 = 00h on map 2, 01h on map 1): the scenery in layer B, the
  props in layer A.
- **The sprites:** banks 1-3, with T12's third bank (bit 14 of a piece's word).
  - RoboCop's bank is V9990 bank 2 at map 1's entries, so he looks the same on both maps.
  - Every character must be at least as near the arcade as under L4t. The hostage's palette is weighted for that (the main
    thread's estimate: build/archive/d2s/main_thread/NOTES.md).
- **The police car:** sprites sharing bank 3, with 6 entries swapped above it.
- **The van's arena:** Way B, its rubble from bank 0 at T.
- **What each step does differently:** d2s.md section 4.
- **D1, D3 and D4 take their defaults.** The user delegated the decisions on 2026-12-12 ("Tome as decisoes por mim
  baseado nos resultados que ja obtivemos no mapa 1"): every open question until the user is back is decided by map 1's
  precedent and recorded with it.

The upper street shows up to 49 colours in a window, against 15 in a V9990 bank. The rubble and the railings stand in front
of every character in the arcade, and are drawn over their boots (V). The van's arena has its own order (1.1).

Our prior is T1 for the streets, with one of T2's ways in the arena. T1 stands only on m2b's figures. The user sees m2b's
previews of every design that holds, the arena included, and approves the look. If the colours look wrong, the fallbacks
are:

| Fallback | What the player sees | Cost |
|---|---|---|
| (B) The rubble and railings as sprites in front, as the arcade draws them | The scenery gets two colour banks | Up to 11 sprites a line on the street and 10 in the arena. Fewer thugs come in at once there, or the rubble gives way on crowded lines (rule (c) for props, with hysteresis) |
| (C) The rubble drawn into the scenery behind the characters | The boots show over the rubble (the MSX2 edition's look, without its masks) | No sprite cost |
| (L2, L3) m2b's other designs | As their previews show | L3 needs the third sprite bank (T12) |

Needed by m2d (map 2's layer data) and m2e (the layers' roles). In the default order m2b's previews come four steps
before m2d (m2a, m2c, m2f and the fit run between).

**Default:** m2b's recommended design. If the user picks another later, the rework is (I, agent-hours):
- (B): 4-5. m2d's layer data again, m2e's bit 5 off, m2f's cells for the props, m2i's props as objects, and m2t's props
  in the gate under "C e b".
- (C): about 2. m2d's props drawn into the scenery; m2e and m2i lighter.
- L2 or L3: 6-8. m2d's data, m2e's layer roles, m2i's props, and for L3 the third sprite bank (T12).

**D3. The texts between the rounds.**

The user's order of 2026-11-18, for reading time ("o TEMPO DE ESPERA ... isso vale para o texto de transicao entre mapas"):
a typed text holds 96 frames (msx/rtext.asm RT_HOLD), against the arcade's 32. This edition inherits it.
- **Kept, unless the user says otherwise (recommended).**
- The alternative is the arcade's 32 frames.

Needed by m2r. **Default:** kept, with RT_HOLD as the switch.

**D4. A start at map 2 in test ROMs only.**

The testers with real machines cannot load savestates, so each test of map 2 would mean playing map 1 first (3 minutes or
more).
- **(a) Recommended:** in test ROMs only, a key held at START (the 2 key) starts at round 2, after round 2's intro. This
  is never in a release, and the product's start is unchanged.
- **(b)** None.

Built by m2r, needed by m2t (test ROM 45). **Default:** (a), behind a test-ROM-only switch.

### 2.2 Technical choices made here, and why

**T1. The props' depth on the streets by P1's "behind layer A" bit (step m2b's designs L1 and L4), if m2b's figures hold.**
- **The facts:**
  - A P1 sprite with bit 5 of its attribute set is drawn behind layer A and over layer B. This is **I until m2b cites the
    page in [DS]**, Yamaha's V9990 datasheet (map.grauw.nl/resources/video/yamaha_v9990_datasheet.pdf; the ledger's K0
    sources).
    - openMSX's P1 converter draws it so, and K10a's composite reproduces it. That is V for openMSX only: the user's rule of
      2026-12-06 takes a chip's behaviour from its documents.
  - Each layer takes one palette bank through R#13 (I until [DS]).
  - Map 2's back layer is empty (V).
- **The design:**
  - the scenery goes into layer B (bank 0), and the rubble and the railings into layer A (bank 1);
  - every play sprite sits behind A (bit 5): the characters, their shots and the bullets pass behind the props and in
    front of the scenery, as in the arcade;
  - **list 4's other sprites stay in front (no bit 5):** every explosion $0E and the HELP bubble (V: list 4 is drawn in
    front of every sprite);
  - **the police car $19 and its light** (list 1) go into layer B's scenery, as K3p drew the car into map 1's street layer,
    or are bit-5 sprites. Never into A, which stands in front of the characters (I);
  - the HUD's sprites stay in front.
- **Why:**
  - the arcade's depth exactly;
  - no sprite for the props (up to 11 a line freed on the street and 10 in the arena), so more thugs fit at once under the
    user's "every enemy" rule;
  - no prop ever vanishes.
- **The cost:**
  - **The scenery's colours.** L1 gives the scenery one bank. L4 also puts the scenery cells away from the props into
    layer A's spare entries.
  - **Layer B and bank 0.** They hold the scenery, so T1 gives up most of what engine.md (0) item 4 counted as map 2's one
    opening:
    - the third sprite bank (T12);
    - the HUD's colours without swaps;
    - the shutters' bitmaps in B;
    - a van canvas on an empty B;
    - part of B's VRAM area, which rom.md (d) counted for a second cell store (m2b's VRAM maps give what is left).

    The characters keep two sprite banks plus A's spare entries.
- **T1 stands only if m2b's figures show all three:**
  1. the characters' colours hold K3b's guards with two sprite banks plus A's spare entries. Map 2's sprites show 59.5
     colours on average and 93 at most, against map 1's 37.2 and 45 (engine.md (b) 6);
  2. the scenery's colours hold K3b's guards, or give way only where no design does better (characters first);
  3. one of T2's ways keeps the arcade's depth in the van's arena.

  Otherwise the user sees the other designs in D2's previews, L3 with the third bank among them.

**T2. The van's body is never sprites, and the arena keeps the arcade's depth.**
- **Why not sprites (V):** with the body as sprites the arena passes 16 in 61-69 % of its ticks; without it, in
  0.3-4.2 % (the table in 1.1). As sprites, the gate would hold the passengers off their 33-tick timing.
- **The order to keep (V: 1.1's list), front to back:** the props, the explosions and the HELP bubble; the shots and
  bullets; RoboCop; the passengers once out and list 5; the van's body, wheels, smoke, window gunman and riders (list 3);
  a passenger on his way out (list 2); most enemies and the van's door (list 1); the scenery.
- **The ways.** m2b measures them, at least one for each design.
  - **Way B, the van drawn into layer B (for L1 and L4):**
    - the body and the wheels are drawn into layer B over the arena's scenery, as a canvas that moves with the van. It
      uses K4h's commands (branch k4h-canvas in MAIN, head dfca022, read only), and restores the scenery behind the van as
      it rocks and rolls;
    - the window gunman, his flash, the smoke and the riders are sprites;
    - the door goes into B at S + 8, when the van stands still;
    - a passenger on his way out, and any list-1 enemy behind the body, is hidden in one of two ways: by a mask (the pixels
      under the body's opaque pixels are cleared in a copy of his patterns each tick), or by edge sprites (the body's own
      pixels over him, as sprites in front of him);
    - the van's colours share bank 0 with the arena's scenery, and the hit flash rewrites the van's own entries.
  - **Way A, the van alone in layer A (for L2 and L3; for L1 and L4 if the arena's props leave A):**
    - from T, when the camera stops at (1280, 512), the arena's scenery goes all into layer B, written between T and the
      van's arrival at T + 63;
    - layer A holds only the van. Its X scroll follows the van's x, so the van needs no redraw as it moves. The wheels'
      two frames are name writes, and the hit flash sets A's bank's entries for 2 ticks;
    - RoboCop, list 5 and list 3's sprites stay in front of A. Lists 1 and 2 go behind it (bit 5), so the body hides the
      passenger on his way out. The door, written into B at S + 8, stays behind him;
    - under L1 and L4, the arena's props leave A. They become sprites in front (up to 10 cells on line 200: arcade.md
      c.3 F), or go into B behind the boots (fallback C's look, in the arena only).
  - R#27's priority area may serve either way, if [DS] confirms what it does (I).
- **What m2b gives for each way:**
  - the lines over 16 on the arena's ticks of MAME runs m2n and m2q;
  - the colours: each bank against K3b's guards;
  - the pixels at a wrong depth against MAME's lists (the aim: none);
  - the VRAM it takes;
  - the work a picture (Way B's canvas against K4h's 4.4 pictures a second on ED-209's fight).
- **m2j builds the way that D2, or its default, picks.** RoboCop stays in front of every part of the van, the passengers
  stay hidden until they pass the body's edge, and the hit flash turns the whole van to palette 15 for 2 ticks.

**T3. Every cap and cut of the MSX2 edition on map 2 is undone** (msx2.md (b), items 1-8, 10-16 and 18).
- Item 8 is included: a killed rider is always seen. The MSX2 edition's call there was forced by the V9938.
- **Item 18 is included:** the doorway groups at (687, 479) and (959, 735) come, each thug 32 ticks after the last (D1-04,
  b12). m2h and m2t check it.
- Item 9 (the riders drawn into the van's picture) is moot.
- Item 17 (the texts' hold) is D3.

**T4. Map 2's end.**
- The arcade's end runs through its texts and +20,000.
- Then the game goes to the front, as map 1's end does today, until round 3's own step. The notes say so.

**T5. The timing.**
- The logic runs tick for tick.
- **The one pace reference** is the pace.txt of MAME runs m2n and m2q (SP/v9k/mp2_runs/arcade/walk/; section 5 copies
  them into build/archive/m2p/runs/), by 5 s window, compared at the same place:
  - the port is never slower than the arcade there;
  - run m2n gives 20.29 ticks a second in the 5 s before T.
- MAP2_TRUTH 8.2's figures (21.7, or 19.0 with every enemy alive, from an older run) are history only.
- The arcade's own lag passes (71 in MAME run m2n) are not imitated.

**T6. The texts between the rounds** are drawn with the arcade's 8 x 8 glyphs, as READY? and GAME OVER already are
(msx/v9k/v9boot.asm `vo_txt`). Each is typed a character a frame with its cursor, at the arcade's rows (arcade.md b.3).

**T7. Map 2's data comes as a per-map set, sized by measure.**
- A head is read at run time; no map constant is assembled into the code.
- It is loaded at the round's change, during the texts, and at the game's start for the starting round's map.
- **The cells** are shared with map 1 where the colours allow (i), or form a set of its own (ii). m2f settles which by its
  measured count, before m2d, and the head is built for that one.
- **If the room is short** (the fit, 3.2), these come in order, never content:
  1. map 1's ED (8 banks), unless m2a could stub it without an edit to msx/ed209.asm: m2d gates its reader there after
     CR6 merges, with the poison proof;
  2. ZX0 for what loads once (the layers' patterns, the head's tables; V9P packs to 27 %, V): m2d puts an R800 unpacker
     into v9_mapset, its time inside the round's texts;
  3. the cells packed in the ROM and unpacked into VRAM at the round's change (rom.md (d): about 25 banks to 9). This
     needs room in VRAM (m2b's maps) and the blitter's reach into B's area, checked in [DS] first;
  4. the SPR split (up to 11 banks, I): a format change in shared code;
  5. the turbo R's free RAM segments (up to 208 KiB on the FS-A1ST, I): a renderer and ISR change.
- MSX2-only data goes first.

**T8. The courses.**
- The product ROM's bots keep RoboCop's energy on every frame (cr4_kr.tcl's way), at Difficulty Normal.
- MAME runs m2n and m2q are the references, cut into the stretches A-F of arcade.md (c):
  - A: the upper street west, cameras 256-447;
  - B: the upper street east, 448-767;
  - C: the walkway and the way down;
  - D: the lower street west, 768-1023;
  - E: the lower street east, 1024-1279;
  - F: the van's arena.

**T9. The motorcycle's kill** shows K3o's three explosions on map 2 too: `x_ex7`, today map 1's only (T5-07).

**T10. Every record in its own colours.** The pictures come in sets for +$13 8, 9, 10, 12 and 15: the palette-8 thugs,
gunmen and throwers, and the teal hostage. Palette 10's set is not used for all of them.

**T11. The rules of map 1 apply on map 2 as written.** Map 2's gate step builds them for map 2:
- the dead stay sprites;
- the next enemy waits out of the window when a line would pass 16 (option 1);
- props follow "C e b" wherever T1 does not already settle them.

**T12. A third sprite bank (engine.md E9) only if m2b's figures ask for it.**
- **When:** the characters' colours fail K3b's guards with two banks, or D2 picks L3.
- **What then:**
  - the generator's side goes to m2f: a second bank bit in the pieces' words (flip Y becomes a stored copy, or the words
    grow), and v9sprites' banks by scene;
  - the renderer's side goes to m2d: `pic_rec` and the SAT's palette field.
- `scn_check` by (x, y) is m2d's in any case.

---

## 3. The steps

**Names.** These were checked with `ls build/archive/<name>`, a grep of the survey's four reports, and a grep of tools/,
docs/, msx/ and the Makefile (V).
- **Taken, and never used for a step here:**
  - m2n and m2q: the survey's MAME runs;
  - m2g, m2k, m2kr and m2s: tools/gate's scenes and records;
  - m2p: this survey;
  - m2 and m2mfr: the MSX2 edition's archive.
- **Shared:** m2b is also a gate scene. Step m2b keeps its name, because its brief and folder exist.
  - m2g and m2k too (2026-12-13): the main thread named m2d's split steps without checking this list. Step m2g was
    merged before it was seen, and step m2k had started, so both keep their names, as m2b did. No file collides: the
    gate scenes are keys in tools/gate/gate.tcl and gatelib.py; the steps' files are tools/v9k/m2g/, tools/v9k/m2k/
    and build/archive/m2g/, m2k/.
- **How to write them:** "MAME run m2n", "MAME run m2q", and "gate scene m2b", "gate scene m2g" and "gate scene m2k".
- **New steps** take a name that no list here holds, checked with `ls build/archive/<name>` and a grep of this plan. Fix
  rounds take m2v onwards.
- **The steps:** m2a-m2f, m2h-m2j, m2l, m2m, m2o, m2r, m2t and m2u. These names have no other use.
- **Fix rounds** after the user's reports on the last test ROM: m2v, m2w, m2x, and so on.
- The main thread adds all these names to SP/v9k/mp2_used_names.txt. This pass may edit only the plan and the briefs.

**Test ROMs:** CR6 makes 44; map 2's are 45 (m2t) and 46 (m2o), or the next free numbers.

The lane hours and agent-hours are estimates (I), from map 1's steps of the same kind.

| Step | Goal | Depends on | Files it touches | Lane h | Agent h | Track |
|---|---|---|---|---|---|---|
| **m2a** | The room. The MSX2-only blobs leave the V9990 build: their readers gated, proven unread on map 1 and from a round-2 lab start, with the poison build left as a make option. The cell blobs go up to 16; 1.5 KB or more free in page 0; two far banks' worth of room for map 2's code; 1 KB or more free in far6.bin; RAM for m2r's texts. The plan goes into the ledger if main lacks it. Nothing seen or heard changes | none; if CR6 merges first, m2a merges main before its own merge | Makefile, tools/stublint.py (new), tools/v9k/m2a/ (new: the poison watch and courses); the readers in msx/ (drum6, van's `vqn3` only, bikevdp, boom, gren, gameinit_far's `fo_init`, fojob, omirror, robosprites, frame, bud_far, far10; solids.asm only to move code under `if V9K`); msx/v9k/v9r.asm, v9ovf.asm, v9ram.inc, v9hud.asm, v9boot.asm; the new far banks' files | 4 | 7 | R |
| **m2b** | Map 2's pictures: MAME runs m2n and m2q as make targets; the converters by map, with the camera's y; the designs L1-L4 measured on the streets and in the arena (T2's ways), each with its VRAM map; the sprites' colour demand with 2 and 3 banks; previews for the user (D2) | none | tools/v9k/map2.mk (new), v9conv.py, v9layers.py, v9hud.py, v9scenes.py, tools/v9k/m2b/ (new) | 0 | 7 | D |
| **m2c** | Map 2's courses on the port and the first checks (3.1). After m2a's merge it also runs m2a's poison build over map 2's whole course | m2a merged; the lanes between CR6's batches | tools/v9k/m2c/ (new) | 5 | 6 | T |
| **m2f** | Map 2's sprites: every type's cells and records, with RoboCop's frames that map 1's keys lack; palette sets 8/9/10/12/15; the re-cut; the banks by scene; the measured cell count and the choice of (i) or (ii); T12's generator side if needed; previews of the characters' colours | m2b | tools/v9k/v9sprites.py, v9recut.py, mkv9game.py (after CR6's merge), tools/v9k/m2f/ (new) | 0 | 7 | D |
| **FIT** | The fit checkpoint (3.2): the main thread, from m2a's, m2b's and m2f's reports | m2a, m2b, m2f | the ledger's note only | 0 | - | - |
| **m2d** | Maps as data: the per-map head (the constants and the scene table) and v9_mapset, at the round's change and at the game's start for `round_map`; the shared set once; map 2's layers (the design D2 or its default picks) and m2f's sprite data in the ROM; `scn_check` by (x, y); T12's renderer side if m2f built it. If the fit asks: ED's stub (after CR6's merge) and ZX0 in v9_mapset | FIT; D2 (or its default) | msx/v9k/v9r.asm, v9ovf.asm, v9hud.asm, v9boot.asm, v9ram.inc; msx/ed209.asm (ED's gate only, if needed); the renderer's new far bank; tools/v9k/mkv9game.py, v9scenes.py; Makefile; tools/mkrom.py | 3 | 7 | E |
| **m2g** | m2d's priority 3 (2026-12-13, the main thread's split after m2d's report): map 2's layers from d2s's L5c (B 920 patterns, A 43, the columns), ZX0 under the unpacker's 256 limit and an R800 unpacker in v9_mapset, the store's place from layer A's size | m2d merged | tools/v9k/m2d/ or tools/v9k/m2g/, tools/v9k/map2.mk, the Makefile, msx/v9k/v9rset.asm, v9boot.asm, v9ram.inc | 2 | 5 | E |
| **m2k** | m2d's priority 4 (the same split), and map 2's swap runs' colours (moved from m2e on 2026-12-13 after m2g's report: the same palette data as the scenes): pic_rec's bit 14 as a site, path (b) by measure, `scn_check` by (x, y), map 2's four scenes in scn_tab, the swap runs (each play band the scene's L5c bank 0, the HUD's bands from m2f's hud_swaps.json), T10's +$13 8 and 9 slots, EBD and EBF in map 2's set | m2g merged | msx/v9k/v9r.asm, v9ovf.asm, v9ram.inc, v9rset.asm, v9hud.asm (its swap runs); m2a's renderer far bank; tools/v9k/m2d/, tools/v9k/m2f/, tools/v9k/m2g/ | 2 | 5 | E |
| **m2k2** | m2k's second round (2026-12-13, after m2k's report: map 1's timing moved, TLC 3,041 -> 3,048 frames): map 1 at zero cost (every m2k addition on map 1's paths through sites, m2d's rule 1), the bank-1 characters on lines 183-211 (the bottom HUD's entries per stretch), the TIME digits (MID's line by map), the bank-1 hit flash, T10's missing variant records | m2k | m2k's files, msx/v9k/v9draw.asm, tools/v9k/m2k/, tools/v9k/m2k2/ | 2 | 4 | E |
| **m2k3** | The bottom band (2026-12-13, m2k2's open priority 2): the bank-1 characters on lines 183-211 keep their colours and the bottom HUD keeps its own, by m2k2's section 3 design: LOW's runs per stretch (A-F, m2f's hud_swaps.json), each bottom block's cells in the stretch's banks, the bottom glyphs' pens remapped per stretch, the rebuild at a stretch change in the same blank; map 1 at zero cost | m2e merged (page 0's room after COLQ) | msx/v9k/v9ovf.asm, v9hud.asm, v9ram.inc, v9rset.asm; tools/v9k/m2d/, m2k/, m2k2/, a new tools/v9k/m2k3/ | 2 | 4 | E |
| **m2k4** | No held picture at map 2's stretch changes (2026-12-13, m2k3's open defect: 8.6-10.6 frames at s 192, 512, 768, 1024, 1280): the next stretch's bottom cells built into the hidden phase over the pictures before the boundary with a faster remap, then all 8 blocks flipped and LOW switched in one blank; map 1 at zero cost | m2k3 merged | msx/v9k/v9ovf.asm, v9draw.asm, v9ram.inc; tools/v9k/m2k3/, a new tools/v9k/m2k4/ | 2 | 3 | E |
| **m2e** | Map 2's camera on the V9990: the Y scroll at the blank, 64-row columns, the layers' roles as the design puts them (sprite bit 5 by map), layer B without parallax, the raster bands' lines that move with cam_y (their colours are m2k's), the shutters out of layer A's rows, the vertical camera's V9K split. v9check, v9vsmame and the viewer by (x, y): the viewer runs through map 2 against MAME | m2d, m2k and m2k2 merged; m2c's first checks; D2 (or its default) | msx/v9k/v9r.asm, v9hud.asm, v9boot.asm, v9view.asm; msx/vscroll_far.asm; tools/v9k/v9check.py, v9vsmame.py, mkv9view.py | 3 | 7 | E |
| **m2h** | Map 2's logic without the MSX2 caps (T3): crowd slots for the pair, the $09s and the van's children; no h_on rule; a slot H for each pair; XS_BB's second run; the doorway groups; the bike's kill; weapon 2 freed at +304; the crate's flash; the way down (CM-02). Its RAM layout is fixed in its first commit | m2c | msx/enemies.asm, ramx.asm, bike.asm, bike2.asm, solids.asm, drum6.asm (far6.bin's sources); msx/ram.inc; tools/ramlint.py | 3 | 6 | L |
| **m2h2** | m2h's second round (2026-12-13, after m2h's report; logic only): the merged build with m2k3 (123a6da6) checked by tick on map 1 and with the full crowd on map 2 (records, colours on every band, the bottom band measured only: m2k4 holds its code); the A858h write into H2_BLK after the clear; a new life and a game over on map 2 (PS_X, h_rec2, tk_new); the logic's remaining cuts b11 (x_ex7's three explosions), b16 (weapon 2 freed at +304), b14 (the crate's flash), the bike's kill, each by tick against MAME (their drawing is m2i's); renderlint's FIX for the crowd loop in place of the `xs_pmp` alias; map 1 at zero cost | m2h merged | m2h's files, msx/game.asm, far6.asm, far8.asm, shots.asm, weapons.asm; tools/renderlint.py, renderlint_known.txt; tools/v9k/m2h/, a new tools/v9k/m2h2/ | 2 | 4 | L |
| **m2h3** | m2h's third round (2026-12-13, m2h2's open items; logic only): b14, the crate's 4-tick flash before it becomes a pickup (MAME m2n slot 1, flags 82h at 912, 83h for 913-916; REA solid_punch $1A59C, solid_draw $19FAE); the motorcycle on map 2 dying mid-jump to three of his shots (port 968-971) where MAME's takes his shots at 968, lives and rides into him at 1012 (REA on the arcade's motorcycle hit test; map 2 as the arcade through map 2's own hooks, map 1's closed: report only); m2i2's logic items: the taker's extra hit at 103 (MAME's hits 102, 109, 117, 207; he dies 89 ticks early, his bubble ends at 117 against 123), the bars' 2-tick and the crates' 4-tick hit flashes, crate 7 and crate B (1184,719) opening 8-9 ticks late, cr_tk's phase one tick ahead of $FF800A (the ITEM marker's blink and steps), records 68-69 of the quiet course 87 ticks after MAME's 1030; map 1 at zero cost | m2r merged (the logic's lane); m2j merged (06bff77: far6.asm and ramx.asm untouched); m2j2 merged (1e93f2e: none of m2h3's files); beside m2j3: no hunk in msx/van.asm (m2j3's); a cause of D's timing that m2j3 finds in shots.asm or weapons.asm comes to m2h3 or a later logic step | the logic's files (msx/bike.asm, bike2.asm, solids.asm, crates.asm, far5.asm, far6.asm, far10.asm, ramx.asm, game.asm, shots.asm, weapons.asm, enemies.asm apart from the van's hunks, ram.inc); analysis/*.sym and ghidra_seeds.tsv; tools/v9k/m2h/, m2h2/, a new tools/v9k/m2h3/; never msx/v9k/, van.asm or far8.asm | 1 | 2 | L |
| **m2r** | The round's change (2026-12-13: first the merged build of m2h2 and m2k4 checked by tick, which is also its baseline; then by play from map 1, D4's start, the new life with map 2's own shutters, the game over, the end). In: map 1's clear text, +10,000, round 2's intro, READY?, v9_mapset(2) during the texts, the gun's draw, the opening. Out: STAGE CLEAR, the closing, the texts, +20,000, then the front. A new life and a game over on map 2. D4's start in test ROMs. Frame by frame against MAME | m2e; D3, D4 (or their defaults) | msx/far2.asm, rsclr_far.asm, game.asm, gameinit_far.asm, rtext.asm, far7.asm; msx/v9k/v9boot.asm or v9text.asm (new); the flow's new far bank; tools/mkrom.py (the test-ROM switch); RAM only in m2a's block (msx/ram.inc only after m2h's merge) | 3 | 7 | E |
| **m2r2** | m2r's second round (2026-12-13, m2r's open items in this order): map 2's own pictures for its opening (READY? over black, the opening composed of map 2's columns), a new life's closing and opening (m2r's life_map2.png: about 2 s of red backdrop and mixed columns), CONTINUE, the game over's name entry and map 2's end closing (end_map2.png: dimmed, mixed), by a map-2 path beside FAR30's map-1 shutters; RoboCop's colours after a new life on map 2 against MAME (magenta in life_map2.png); D4's intro; MAME's pictures beside each text, READY?, STAGE CLEAR and the shutters; map 2's end with its +20,000 seen; a new game on map 1 after a map-2 game, by tick against power-on; map 1 at zero cost | m2r merged | msx/v9k/v9text.asm, v9flow.asm (FAR34), v9boot.asm (FAR30: its shutters' map-2 path only), msx/rtext.asm, far2.asm, gameinit_far.asm; the maps 2-7 overlay; tools/v9k/m2r/, a new tools/v9k/m2r2/ | 2 | 4 | E |
| **m2r3** | m2r2's open items (2026-12-13, in this order): a new life's opening on map 2 shows the backdrop in a rectangle (x 128-255, lines 30-140) where the billboard prop is, in its last frames (m2r2's life.png frame 150: C composed before the prop is in layer A's VRAM); RoboCop's and the HUD's colours after round 2's opening and after a new life, by m2k_hooks' band dumps and m2k_caps.py --top 32 --low against MAME's m2n (m2r's magenta); D4's intro on the product's build (a session without m2c_pilot.tcl); map 2's end on the V9990 against MAME's r4n (frames 4665-5390, STAGE CLEAR, +20,000 seen); a new game on map 1 after map 2's game over against map 1 from power-on, by tick; CONTINUE and the name entry on map 2; the V9958 writes near rtext.asm's rta3 (FAR7 B77Fh) in m2i2's quiet course; map 1 at zero cost | m2r2 merged | msx/v9k/v9text.asm, v9flow.asm (FAR34), msx/rtext.asm; FAR30's m2x table only (10 B left); tools/v9k/m2r2/, a new tools/v9k/m2r3/ | 2 | 4 | E |
| **m2r4** | m2r3's open items (2026-12-13, in this order): the name entry after a record on map 2 (it never runs on the V9990 edition: x_rs_clr's K3c `and 1` keeps front_mode 0; way (a): FAR34 takes map 2's record, about 170 B copied from FAR15, then fl_rs with RTX_MODE 8 gives front_mode 4; map 1 at zero cost; a record cannot come before map 1's clear), the entry against MAME's sheet_entry_run3.png and by keys; the HUD's score on map 2 (4 digits shown: hud_sprites' blocks cover columns 7-10 of HUDG's row 3 only) by a map-2-only path, the HUD's sprites a line counted for m2t; STAGE CLEAR and map 2's end by play (m2j's clear courses) against MAME from t02193; the end's text against a MAME capture by frame (r4n's snaps stop at t02350: the tick stops during the texts); m2r_pl.tcl's poison bank 255 | m2r3 merged | msx/v9k/v9text.asm, v9flow.asm (FAR34), v9hud.asm (the score's and STAGE CLEAR's hunks only), v9boot.asm (FAR30's m2x table, 7 B left), msx/rtext.asm; tools/v9k/m2r/, m2r3/, a new tools/v9k/m2r4/ | 2 | 3 | E |
| **m2r5** | m2r4's open items (2026-12-13, after m2r4's report: the entry and the whole score done; STAGE CLEAR absent on the V9990 on both maps since test ROM 1, x_w_hud writing it only into the MSX2 HUD's row): STAGE CLEAR on both maps as the arcade's (the user, 2026-12-13 ~17:35: "Claro que o mapa 1 precisa do stage clear para passar para a proxima fase, incluir os textos antes do inicio do mapa 2 e etc como o arcade"; map 1 changes from ED-209's death on only, everything before it at zero cost as before): six sprites at row 15, columns 11-21 (lines 92-99, x 88-175), green as MAME's, from the jingle $3B to the closing, by tick against MAME m2n (t02193) and r4f; its letters from the arcade's font by a converter of its own (not mkv9game.py, m2j3's); on map 1 over the TV sign as MAME's endfx, from ED-209's death and the jingle; the change from map 1's clear to map 2 as the arcade's by frame (m2r's figures from the closing's start: ours closing 0-88, clear text 94-142, cursor to 238, black 239-254, intro 256-301, cursor to 397, black 398-434, READY? 435; the arcade 0-63, 69-117, 213, 215-227, 228-273, 369, no black, 370), the death's closing reported only if it shares the code; round 2's slow first seconds (13.4 ticks a second against MAME's 22.06) measured, fixed if the change's own code causes them; the sprites a line counted for m2t; a record made at map 2's end taken while the end leads to the front (T4, until round 3's step) by m2_over's path, then the entry and the front (m2r4's D7 reversed: in this build the game ends there, and a record is taken at a game's end); tools/v9k/v9quiet.tcl picks its debuggable by name (m2r4: the block's label 255 or 0 in e6 and e7); map 1 at zero cost | m2r4 merged (0d5a888); the first free slot (after m2j3 or m2h3), first in the queue | msx/v9k/v9text.asm, v9flow.asm (FAR34), msx/rtext.asm, far2.asm and the closing's code (FAR30's v9b_eclose) for the change; weapons.asm's x_w_hud (one hook, a hunk apart from m2h3's); tools/v9k/v9quiet.tcl; a new tools/v9k/m2r5/ (the letters' converter); small hunks in v9ram.inc, the Makefile and tools/mkrom.py; never v9hud.asm's ENEMY hunk or mkv9game.py (m2j3's) | 2 | 3 | E |
| **m2i** | Map 2's objects drawn, all but the van (3.1), and first the hit flash on bank-1 pieces (m2k2's open item; m2k4's capture switch_st5_2 shows the bike and its rider in RoboCop's flash greens) with the colour checker comparing each character's palette with MAME's record (it passed that picture): `obj_ed` for map 1 only; `obj_boom` on map 2; `obj_slots`' map 2 runs; the new types and variants; the taker, the hostages, the $09s; the solids, pickups, ITEM, the bars, weapon 2; the car and its light; the props as T1 or D2 puts them, list 4 in front; the V9958 couplings gated | m2e, m2f, m2h, m2k4 merged; D2 (or its default) | msx/v9k/v9r.asm, v9ovf.asm, v9hud.asm, v9draw.asm, the renderer's new far bank; msx/pvdp.asm, msx/pieces.asm; tools/v9k/m2k/ (the checker) | 3 | 9 | E |
| **m2i2** | m2i's second round (2026-12-13, m2i's open items in this order): the taker ($03) shown whenever the arcade shows him, with his flash and the HELP bubble (the logic hides him by `tk_first`'s en_hid; the renderer draws him); the solids and crates, the pickups with their blink and the ITEM marker whole, the bars, the drum's flight, weapon 2's shot and its HUD icon, the police car and its light, the lamp; T10's records; v9draw's ovr rows; the props in layer A; the V9958 couplings gated; the held pictures at stretch changes 1 and 4 since m2h2's crowds; the picture rate measured by item (map 2's clear course drew 2,453 pictures at m2k4, 1,928 with m2h2's crowds, 1,857 with m2i; map 1's precedent 27-30 pictures a second, 24-27 in ED-209's fight), with the costs found for the step that raises it; map 1 at zero cost | m2i merged | m2i's files (msx/v9k/v9r.asm, v9ovf.asm, v9ovf.inc, v9hud.asm, v9draw.asm, the renderer's far banks; msx/pvdp.asm, pieces.asm; tools/v9k/m2d/, m2k/, m2i/), a new tools/v9k/m2i2/ | 3 | 7 | E |
| **m2i3** | m2i's third round (2026-12-13, m2i2's open items in this order): weapon 2's HUD icon (its four glyphs in map 2's head; v9hud.asm's wpi_n, 4 B in FAR30, read only while weapon 2 is held, never on map 1: a read watch proves it, as m2r's FAR30 slot); the police car and its light (one of the 2 empty ROM banks for map 2's extra cells; the light's bank-3 swaps on lines 138-143); T10's records; v9draw's ovr rows; the props in layer A; the V9958 couplings gated; switch 1's held picture (5.40 frames against 5.01); map 1 at zero cost | m2i2 merged | m2i2's files; msx/v9k/v9hud.asm (wpi_n and the icon); tools/v9k/mkrom.py's bank list; a new tools/v9k/m2i3/ | 2 | 5 | E |
| **m2j** | The van: its V9938 set-up out of its timing (T + 63/64; with m2h2's logic the van comes at T + 249 to T + 341, so the arrival must not wait on the set-up's leftover time; m2h2's two cheap cuts, x_sd_tk2 gated on a live x_ex7 explosion and x_sm2x inline, if they help); the MSX2 cuts b4-b8 and b10 undone; T2's way; the riders, the gunman, the flash, the smoke, the door, the shells, the ENEMY bar; D1's rule behind its switch; previews of the arena | m2i3, m2h; D1 (or its default) | msx/van.asm (the van's V9938 jobs guarded inside it: msx/ed209.asm untouched, engine.md E6); msx/v9k/ (obj_van, v9cv.asm under Way B); tools/v9k/mkv9game.py (the van's pictures), v9cv.py; msx/far6.asm and msx/ramx.asm only for m2h2's two cheap cuts (x_sd_tk2's gate, x_sm2x inline), each in its own commit | 4 | 8 | E |
| **m2j2** | m2j's second round (2026-12-13, after m2j's report: Way A chosen, the van at T + 63, D1 (a), b4 undone; the van not drawn, its riders unseen while alive): first the arena's depth under Way A (the van alone in layer A; the rubble in front of every character as the arcade's, by a form measured against MAME's lists: m2j's composite strip, a raster change of A's X scroll at the rubble's line if the datasheet defines it, the rubble as sprites, or the rubble in B; chosen by the depth count and its cost in the fight against K4h's precedent); bank 0 at T with the flip (the arena's scenery re-indexed for B0_L5, the change at T measured); the van in A (150 patterns, 1,682 B of ZX0 in bank 248's tail, the store's rows borrowed F16's way; A's X scroll from the van, B's from the camera; the wheels by names; the hit flash; the door into B at S + 8; the fire to the round's end); the window gunman, his flash, the smoke, the riders, the shells as sprites with bit 5 by list (lists 1-2 behind A); b7, b8; the ENEMY bar; D's 416-419 ticks against MAME's 387 by hits; MAME beside at m2n 1340, 1840, 1980; map 1 at zero cost | m2j merged | m2j's files (msx/van.asm, msx/v9k/v9draw.asm, v9ovf.asm, v9ovf.inc, v9hud.asm, the van's files under msx/v9k/, FAR33, tools/v9k/mkv9game.py, tools/v9k/m2d/mkv9map2.py), docs/ROM_BUDGET.md, small hunks in v9ram.inc, the Makefile and tools/mkrom.py; tools/v9k/m2j/, a new tools/v9k/m2j2/ | 4 | 8 | E |
| **m2j3** | m2j2's open items (2026-12-13, after m2j2's report: Way A built, the rubble in B (form d), bank 0's switch at T + 59, the van in layer A from T + 63; m2j2.md section 6), characters first: the van's sprites (the window gunman and his flash, the riders alive, hit and killed, the smoke, the shells) with the bit 5 rule by list in d3_scl2 (lists 1-2 behind A; RoboCop, the shots, lists 3 and 5 in front; a passenger in front once past the body's edge), their cells in bank 248's tail (4,744 B left); b8, b7; the door into B at S + 8 (40 patterns from 1972); the fire and smoke from D to the round's end; the ENEMY bar against MAME by tick; D's 416-419 ticks against MAME's 387 by hits (a fault in van.asm fixed, one elsewhere reported); MAME beside at m2n 1340, 1840 and 1980, tick-matched; m2j2's checks not run (m2k_caps --top 32 --low, the 5 s windows, m2k4_sw, v9_miss, v9quiet, the poison build) and make test in one run; map 1 at zero cost | m2j2 merged (1e93f2e) | m2j2's files (msx/van.asm; enemies.asm for b7 only; msx/v9k/v9draw.asm, v9ovf.asm, v9ovf.inc, v9van.asm and FAR33's other sources; v9hud.asm the ENEMY bar's hunk only; tools/v9k/mkv9game.py, tools/v9k/m2d/mkv9map2.py), docs/ROM_BUDGET.md, small hunks in v9ram.inc, the Makefile and tools/mkrom.py; tools/v9k/m2j/, m2j2/ and a new tools/v9k/m2j3/ | 3 | 7 | E |
| **m2j4** | After m2j3's and m2h3's reports (2026-12-13): RoboCop's feet red, magenta and cyan on map 2 after D (the main thread saw it in m2j3's own pictures at t01840 and t02340; m2k_caps passed them): the cause by dumps and its fix, the verifier taught to compare with MAME's pixels, a sweep of every character's colours in the arena from T to the round's end; the solids' flash in the arcade's sprite palette 15 (m2h3: m3_flt, m3_fli, FAR33 ds_sol, 99 B free); m2k_caps taught the arena's bank 0 after the switch (B0_L5); the van's coin (seeded from vbl_count: its stop 78 / 42 ticks after its energy's 0, MAME 80) drawn as the arcade's per tick if the arcade does so; map 1 at zero cost | m2j3, m2h3 merged (f300c79) | msx/van.asm; msx/v9k/v9draw.asm, v9van.asm and FAR33's other sources; v9hud.asm and v9r.asm only for the feet's cause, map 2 only; tools/v9k/m2k/, m2d/mkv9map2.py, m2j2/, m2j3/ and a new tools/v9k/m2j4/; analysis names; docs/ROM_BUDGET.md; small hunks in v9ram.inc, the Makefile and tools/mkrom.py | 2 | 4 | E |
| **m2h4** | The logic's leftovers on map 2 (2026-12-13, m2j3's and m2h3's open items; logic only): weapon 1's shot boxes (the arcade's $CB0E points weapon 1 at its own boxes at $CB96; the port gives weapon 1 weapon 0's smaller boxes, msx/ram2.asm's j_shot_kind3 and msx/enemies.asm's shot_hit: about 61 ticks of D's lag, m2j3) on map 2 by map 2's own hooks, map 1's closed (its difference reported only); the one-tick wall after a crate breaks (m2h3); the spark at a shot's hit on a bar (m2j4: MAME m2s 340-341, m2s2 807-809; made by the logic on map 2, or reported for m2k5 if only the drawing misses it); the exact-tick pictures (m2h3); the names REA finds into analysis; D's hits by tick against MAME m2n after it; map 1 at zero cost | m2j3, m2h3 merged; beside m2j4 or m2pf | msx/enemies.asm (the shot test's map 2 hook, a hunk apart from the van's), msx/ram2.asm, the crates' files (msx/solids.asm, crates.asm), game.asm, shots.asm, weapons.asm apart from x_w_hud; analysis/*.sym and ghidra_seeds.tsv; a new tools/v9k/m2h4/; never msx/v9k/, van.asm or far8.asm | 1 | 2 | L |
| **m2k5** | The hit flash under the top HUD (2026-12-13, m2j4's open item 1, a real screen fault by D2's design): on map 2 the top group's colours are in bank 2, the bank of the hit flash's greens (2:7, 2:8, 2:12), from the blank down to lines 38, 39 and 43 (HI 32's restores), so a character hit on window lines 0-42 shows grey, red and dark red there (m2clear's $09 at 1540: 280 px on lines 21-42; m2j4_topflash_p01540_4x.png); the fix moves the top group's entries (a HUD block takes one bank's pens) or the flash's (3 entries free on lines 0-42 in bank 1 or 3, written by the blank and put back by MID, the copies of pieces above line 43 sent there), chosen by cost, with map 1's own rule as the target (its top group in banks 0 and 1, not in its flash's bank 3); every character's flash on lines 0-42 by the true raster (m2k_caps --raster --mamepx); the colours' small items if the room allows: the crate's flash in MAME's shades (one green now), the window gunman's flash white (m2f's bank-1 fit: 26 px light grey at t01600); the spark's drawing if m2h4 reports it; map 1 at zero cost | m2j4 merged (390e084); beside m2h4 or m2pf | msx/v9k/v9hud.asm (the top group's swaps), v9ovf.asm, v9draw.asm (the flash's copies), v9ram.inc; tools/v9k/m2f/ (hud_swaps.json), m2k/, m2j4/ and a new tools/v9k/m2k5/; never the logic's files | 2 | 3 | E |
| **m2pf** | Map 2's picture rate, measured (2026-12-13: 20.2-20.5 pictures a second on the clear courses, 16.2 on the FS-A1ST's quiet one; map 1's precedent 27-30, 24-27 in ED-209's fight; the logic's pace 28.8 ticks a second): where the time goes by routine and 5 s window (the crowd's drawing, d3_green's copies, the solids, list 4, the cells' uploads, the bands' runs, the scroll, the logic, the interrupts) on both machines, the courses' drift between builds accounted for; the candidates' savings measured, each with what it would cost; m2i3's item 7: switch 1's held picture on the quiet courses (3.79 frames against 3.09: the characters' first cells in it), the picture after switch 1 on the clear courses (6.0 frames against 5.0), TLE's play 2 +14 frames split between d3_scl3's camera test, m3_cell's dispatch and the top blocks' far calls; m2j2's job between T and the van (25 pictures at 11.7 pictures a second, 21.6 before) and the fight's room for the rubble's exact form (e) (about 5 pictures a second: labs 63 and 64); m2r5's (2026-12-13): round 2's first seconds (11.6 ticks a second: READY? and the opening's 3.1 s hold, the dip to 13 at the camera's first move) and the restart's 13 frames before READY? (x_flow_go's shutdown, the restart, gameinit, v9_round, the opening's compose); no code change | m2h3 merged (its lane); after m2r5's merge (b07d2a9), beside m2j4 | a new tools/v9k/m2pf/ only | 2 | 4 | A |
| **m2pf2** | Map 2's picture rate raised, the logic's half (2026-12-13, split from m2pf's order after m2h4's merge so that it runs beside m2k5): map 2's own logic made cheaper with nothing it does changed, tick by tick (the logic takes 12.9 ms a tick in the van's fight, map 1's ED-209 fight 5.2; each ms a tick is about 1.2 pictures a second): the solids' and shots' early reject (m2pf's candidate 2, 112 ms a second), the ground's probes through map 2's sites (34), the van's logic, ramx.asm's and far6.asm's map 2 routines; sl_copy and the shared routines only through map-2-only copies if the room allows; the logic's logs equal to 2acb836's on every tick but the times (a random value that follows the picture rate is found and reported); m2h4's open item 0 (the broken crate's wall by tick, lane_qf.tcl); map 1 at zero cost | m2pf merged (7bd7d02), m2h4 merged (2acb836); beside m2k5 | the logic's files (msx/far6.asm, solids.asm, crates.asm, ramx.asm, far5.asm, far10.asm, van.asm's logic, pground_far.asm, scroll.asm's map_word, obj01.asm and enemies.asm through map 2's sites only, game.asm, shots.asm, weapons.asm, ram.inc); a new tools/v9k/m2pf2/; never msx/v9k/ | 2 | 4 | E |
| **m2pf3** | Map 2's picture rate raised, the renderer's half: m2pf's candidates 1 (the crowd's unchanged sprites not rewritten), 3 (the crew's and passengers' cells resident in VRAM), 4 (map 2's HUD sprites built only on change), 5 (switch 1's first cells ahead), 6 (the van's pair table kept), 7 (the leftovers), each measured on m2clear and m2clears, on m2pf2's cost model; m2j4's notes (the switches judged by frames a logic tick, m2j4_swtick.py; the flash's d3_green copies); m2h4's flash timings re-checked once the rate rises (the taker's flash at 104 against MAME's 102, RoboCop's to 117-118 against 116: pictures every 2-3 ticks); m2k5's (2026-12-13, by picture-exact dumps, tools/v9k/m2k5/m2k5_lanepic.tcl and m2k5_pictime.py, never at tk_go): at bar 2 a picture carries two ticks (803, 806, 808, 810, 812), so tick 807's picture, the spark's first, is never made (MAME's spark 807-810, the port's screen 808-811); a one-tick flash shows only when a picture closes on its tick (crate 4's at 686; MAME's crates at 915 and 917); the switches by frames a tick on m2k5's build: switch 1 5.78 and switch 2 2.97 over their neighbours, switch 4 2.71 under; the baseline: m2clear 1,741 pictures in 82.06 s on the GT (1,729 before m2k5); FAR33 44 B free after m2k5; then the rubble's form (e) once more: in only if the fight stays at 24 or more with it and it costs 4.4 pictures a second or less (K4h); nothing seen or heard changes, no character, piece or colour gives way; map 1 at zero cost | m2pf2 and m2k5 merged | msx/v9k/v9r.asm (map 2's copies of the writer's path), v9draw.asm, v9ovf.asm, v9hud.asm, v9van.asm and FAR33/FAR34's sources, v9ram.inc; a new tools/v9k/m2pf3/ | 2 | 5 | E |
| **m2y** | The V9958's column job off the van's RAM on map 2 (2026-12-13, m2pf2's finding, a memory fault on main): in each picture's spare time wait_tick > feed_step > feed_one > fo_t > issue_tile > it_w > tc_get still keeps the tile cache's table (tcg4 FFh into tc_slot[a victim's old tile], tcg5 the victim's slot into tc_slot[the new tile]; tc_load loads nothing on this edition), and tc_slot+64..511 is the van's state on map 2 (VN, VR_BLK): on 2acb836's QUS at 1087 FFh into rider 1's en_hitp, at 1088 his en_f1e (he fires no more), and a timing-only lab moves it (map 2's logic follows the picture rate); the writers by PC and tick, what map 2 needs from the job (fo_col_done, bk_slot), the fix on map 2 only (tc_get returning at once by a RAM patch put back off map 2, m2h4's sth_pb, or the job stopped earlier), proved by a write watch, the timing-only lab and the logs by tick, the riders' fire against MAME; map 1's clr_ev, clr_vt and clr_vl (tc_slot+43..52) watched from ED-209's death to the change, fixed there only if hit; m2h4's crate wall by a lab (rx poked at the break's next tick); the other maps' tenants listed only; map 1 at zero cost | m2pf2 and m2k5 merged; beside m2pf3 | msx/far6.asm, far2.asm (item 4 only), far8.asm, ram.inc; tiles.asm, scroll.asm, frame.asm, field.asm, enemies.asm only as RAM-patch sites; a new tools/v9k/m2y/; never msx/v9k/ | 1 | 3 | E |
| **m2tb** | Map 2's data chain as make targets (2026-12-14, split from m2t's fresh-clone build so that it runs beside m2pf3): every product the ROM reads under build/v9k that no rule makes today (build/v9k/game2's blobs and .inc files, d2s_runs with arena.npz, map2, map2_A, map2_m2f, the MAME references they read) gets its maker as a make rule with real prerequisites; on the V9990 build a missing map 2 blob is an error, not the rom rule's silent `$(wildcard)`; proof: a fresh clone of main with an empty build/ makes the product ROM byte-equal (its time and MAME runs), and the notebook's snapshot restore (HANDOFF_NOTEBOOK step 13: build/ restored and touched, 0 MAME runs, checked 2026-12-13 on 9e64d70) still works; no product byte changes, no file under msx/ | m2y merged; beside m2pf3 | Makefile, .gitignore, tools/v9k/ (command-line entry points only; never mkv9map2.py or mkv9van.py), a new tools/v9k/m2tb/ | 0 | 3 | G |
| **m2tg** | Map 2's crowd gate (2026-12-14, split from m2t so that it runs beside m2tb): the m2t section's gate list (G_MAPS 03h, the grounds by map, write_cr4_reserves by map, V9_ENVT by map, the van's room kept ahead as g_ed, the passengers never held, the street's backlog at T by D1, gl_m2 and glc_m2 over XS_BB's second run); measured: over 16 0 on every course (m2pf3's build: 47 of 1,752 pictures on m2clear, 96 of 676 on QUI, the worst line 22 and 31), never came 0, the window's mean count by stretch against MAME m2n and m2q, the holds, the gate's cost a picture well under map 1's 6.9-8.0 ms (m2pf3: at map 1's cost the van's fight would fall from 13.0-13.6 to 9.6-10.3 pictures a second); the pictures by the true raster; map 1's gate unchanged tick by tick | m2pf3 merged; beside m2tb | msx/v9k/v9gate.asm, v9ram.inc, msx/enemies.asm and van.asm (map 2's sites), far6.asm, far8.asm, ram.inc, FAR34's source; tools/v9k/cr4/, tools/v9k/mkv9game.py; a new tools/v9k/m2tg/; never the Makefile or tools/v9k/map2.mk | 4 | 5 | G |
| **m2tf** | m2t's fixes before test ROM 45, the first part (2026-12-14, beside m2tg), in order: the door's patterns over the rubble's composites (VD_P0 1972 against CLR's 26 composites, m2pf3's finding: a fault on main); the break's order (MAME's first explosion frame over the green crate, the flash and the first fireball in one picture at 683; the port's ds_sol before list 4); map 2's own ov_scen before the canvas bit (m2i3: map 1's NT_A rows); the round's start (the black before READY? +25 frames by way (a) or (b) with gameinit's own proof on map 1, round 2's hold 2.97 s with the keys inside READY?'s wait, the restart's 33 frames); TIME's digit a tick after MAME's on map 2 | m2tb merged; beside m2tg | msx/v9k/ but v9gate.asm (v9ram.inc and FAR34 shared with m2tg), msx/van.asm's VD_P0 line only, game.asm, far2.asm, far5.asm, weapons.asm; a new tools/v9k/m2tf/ | 3 | 4 | E |
| **m2ts** | Round 2's start as the arcade's (2026-12-14, m2tf's open item 4 and m2r5's closing, beside m2tg), in order: today's change measured on KRGF and the D4 start on both machines (which frames are black on screen, by routine, against MAME's; the store's keys run after READY? since b07d2a9, so m2r5's 12 + 13 black frames measured again); the black before READY? removed (way (a), the store's keys for the rows no intro character covers sent during the intro; way (b), round 2's set-up moved into the intro's frames; RT_HOLD 96 kept; gameinit's own proof on map 1); round 2's start hold 2.97 s (C composed off the store's rows, for example in layer B's free rows by the blitter, so that C's 224 keys go inside READY?'s wait, about 0.21 s; D's keys after the switch); the restart's frames by routine (m2pf section 3.6); the death's closing set-up (about 0.4 s before its $30, M1D's way: D composed from the death on); every frame against MAME's on both machines | m2tf merged; beside m2tg | msx/v9k/ but v9gate.asm (v9ram.inc and FAR34 shared with m2tg), rtext.asm, gameinit_far.asm, game.asm, far2.asm, far5.asm; tools/v9k/m2r5/ for data only; a new tools/v9k/m2ts/ | 3 | 3 | E |
| **m2ts2** | Round 2's start as the arcade's, the second part (2026-12-14, m2ts's open items, beside m2tg; m2ts merged: way (a), the black before READY? 56 to 46 frames by play and 25 to 15 on D4, counted by time since the dumps at the V9958's VBL are not frames), in order: the hold after READY? (the first tick at READY? + 175 against the arcade's about + 143; vo_store's 448 keys take 26 frames: way (ii), CU_NST and the keys a few a picture as M1D's new life, about 26 frames, or way (i), C composed off the store's rows, about 13); the restart's 31 frames with the interrupts off (fl_rs's snd_init 5.6 frames, flr2's S1_GAP 1.5, the V9958's start tiles 3; the sound across the restart checked first with and without the MoonSound, the OPL4 sequence of test ROM 39 unchanged); the death's closing set-up (about 0.4 s before its $30); the change against MAME's pictures pixel for pixel; way (b) for round 2's set-up before READY? (about 13 frames) if time is left | m2ts merged; beside m2tg2 (made from 0608801, before m2tg's merge) | msx/v9k/ but v9gate.asm (v9ram.inc and FAR34 shared with m2tg2), rtext.asm, gameinit_far.asm, game.asm, far2.asm, far5.asm; never the sound driver; a new tools/v9k/m2ts2/ | 3 | 3 | E |
| **m2tg2** | Map 2's crowd gate, the second round (2026-12-14, m2tg's open items, beside m2ts2; m2tg merged 4fa6114: g2_gate in FAR24 on map 1's rule and paths, map 2's tables in v9cls.inc, vt_xs2 with VAN_BLW 1800; pictures over 16 from 47-96 a course to 0-7, every record on the clear courses, the street's rate from 65 s 22.0 / 16.2 / 14.6 / 10.4 against 28.6 / 23.0 / 23.0 / 13.2 with the logic at 29.4-30.6 ticks a second), in order: the present characters' growth (KRGF's 7: every entry of a character's ids subtracted, then its g2_etab rooms added); the gate's cost at the backlog (14.5-14.7 ms a picture at T) and the street's rate; the solids drawn as sprites (QUI and QUS 717) by the props rule (b)/(c); the bullets (CLS's 3) by map 1's precedent for shots; the van's wait while walkers stay alive (CLR's D 3412 against MAME's 1644 at the cap) by the precedent of "(1) O ED-209 espera"; KRGF in a fresh session | m2tg merged; beside m2ts2 | msx/v9k/v9gate.asm, enemies.asm, van.asm, far6.asm, far8.asm, ram.inc, bullets.asm (item 4 only), tools/v9k/cr4/, mkv9game.py, tools/v9k/m2tg/; v9ram.inc and FAR34 shared (at most 1,000 B); a new tools/v9k/m2tg2/ | 3 | 3 | E |
| **m2t45** | **Test ROM 45** (2026-12-14; m2tg2 and m2ts2 merged, 938443c and 567804d, ROM a53d58e7: the van waits for the street's backlog with no cap and for its walkers up to VAN_BLW; round 2's first tick READY? + 151 frames, the restart 26 frames, the black before READY? 41 by play): the product ROM built from a fresh clone of GitHub's main (`make rom TAG=45` with D4's start), `make test` there; the user's notes, the testers' page and the openMSX script from test ROM 44's sent files (a notes tool as CR6's mknotes44.py); then the play checks on the exact file: by play from map 1 into map 2, D4's start, the idle path, a fresh power-on, both machines with and without the MoonSound, true-raster pictures of map 2 (2026-12-14: **test ROM 45 sent at 05:20**, 7f83121f, from 12f7514 in a fresh clone with `make v9m2f` first (m2mk's cycle) and `make rom TAG=45 D4=1`, since test ROMs need D4=1 for the 2-key start; it showed 43, V9_TESTID unchanged since CR5, as test ROM 44 did; **test ROM 46** from 31dc60d: m2dr's fix and V9_TESTID 46, sent at 05:28, 5b11b5cb; merged f816a78, 05:36: both test ROMs built in fresh clones pass `make test` and the play checks, every course on a fresh machine with random power-on RAM: round 2 by play on both machines with and without the MoonSound, D4's start, KRGF and KRGS 400 s with a death and the new life on map 2, 46's two new lives' closings and openings and the game over, the idle path 110 s on three set-ups, map 1 tick for tick, true-raster pictures of round 2 on the FS-A1GT; found: the number 43, fixed in 46; the fresh clone's build cycle, to m2mk; the score's 10,000s digit after D4's start, to m2hs; not done: true-raster pictures on the FS-A1ST and of 46; m2k_caps.py stops on dump lines with no sprite slots; build/archive/m2t45/m2t45.md) | m2tg2, m2ts2 | tools/v9k/m2t45/ (new), the ledger's M2T45 section; no product file | 2 | 2 | G |
| **m2dr** | The datasheet review before test ROM 45 goes to the real-hardware testers (2026-12-14, m2t's item): every V9990, OPL4, V9958 and R800 access added or changed since test ROM 44's source (85bbdd7), against the V9990 datasheet, the OPL4 manual and the turbo R handbook, with m2r2's switch frames measured by emulated time against the V9990's VI on both machines; small clear faults fixed, the rest reported (merged b21d0fe, 2026-12-14: 208 I/O instructions since 85bbdd7 in 22 groups; 1 fails, fixed by 756aac8: m2_dshow's switch of layer A to D now lands in the V9990's blank, 0.06 ms after VI, where it came 10.8-16.7 ms after and tore the first frame of a new life's closing and of map 2's end; 4 may fail: the closing's late rows of D's names if layer A has content in the view's top rows, the opening's late zeros, the V9990's wait signal for VRAM reads and writes as RH1 #11, map 2's HUD raster palette swaps as RH1 #8; 17 fine; proposed, not built: P1 the closing's sprite table sent in one burst after the switch and then the names, P2 the opening's visible zeros with the interrupts off, P3 map 1's v9b_lclose, report only; not covered: map 2's band lines, m2_eclose, a closing during the van's fight; build/archive/m2dr/m2dr.md) | m2tg2, m2ts2 | the ledger's M2DR section, tools/v9k/m2dr/ (new); a product file only for a fault it fixes | 1 | 2 | G |
| **m2mk** | The build for a fresh clone and the test number (2026-12-14, found by m2t45; first on the notebook): since m2tg (77f1378) tools/v9k/mkv9game.py's write_cr4_reserves2 reads build/v9k/map2_m2f/sprites2.npz while m2f's files wait for v9game (order-only), so `make rom` in a fresh clone stops in v9game after about 8 minutes (FileNotFoundError); break the cycle (m2f_gen.py reads map 1's build/v9k/game/v9c*.bin only for gen.json's count) so that `make rom TAG=N` alone builds a fresh clone byte-equal, proven by a fresh clone; and V9_TESTID (the test number in the HUD and on the turbo R's screen, set by hand in msx/equ.inc until then) taken from TAG, the release's 0 kept (merged 2d42139, 2026-12-14 06:12: a fresh clone's `make rom TAG=44` alone built in 1,376 s with 19 MAME runs, byte-equal to a synced tree's ROM, and `make test` passed; `make rom TAG=46 D4=1` gives test ROM 46's file byte for byte; msx/equ.inc V9_TESTID = TAG, so a test ROM needs no edit of equ.inc and no `make v9m2f` first; the routine's `make rom TAG=44` now shows 44, ROM 92b4324d, 4 bytes from 7e785d69, all the ID's, the zcost reference zc_new26; **open, not m2mk's: the untagged build (the release) does not assemble, before m2mk too**: msx/far6.asm 2610 and 2639, w1_img and tgi_img out of robo_sprites' room (rs_s8), because TAG 0 assembles other code under `if TAG`; a release needs its own step; build/archive/m2mk/m2mk.md; **done by m2rel**, 2026-12-17, merged 6b44faa: the fixed code's six test-only blocks keep their room in every build (TGB_*), opl_tick's far call every tick in every V9990 build; the untagged ROM f07a8f82 boots, plays map 1 and runs the idle path on both machines; the test builds' bytes unchanged; build/archive/m2rel/m2rel.md) | none | the Makefile, tools/v9k/map2.mk, tools/v9k/m2f/, the ROM builder, msx/equ.inc | 0 | 1 | G |
| **m2hs** | Map 2's score loses its 10,000s digit when round 2 starts under 10,000 (2026-12-14, found by m2t45 in test ROMs 45 and 46: after D4's start the HUD shows 0300 for 10,300; by play the score enters round 2 over 10,000 and every digit shows): the cause in m2_hud's block A, the other paths to it (a continue that resets the score; block B when HI passes 100,000), the fix in map 2's code, checked by pictures at the crossing (merged 8829701, 2026-12-14 05:43: **not a fault of the product or of the test ROMs**: with the 2-key start fl_d4s runs fl_hook and m2_hud shows 10300 and 11800, and HI and the score at 100300 from blank; the fault is the m2c courses' lab start, st_carry+5 = 2 at x_game_init's entry, which skips fl_d4s, so **fl_hook never runs on the lab courses CLR, CLS, QUI, QUS, SHO, LIF and OVR: there map 2's opening, a new life's opening, map 2's game over, m2m, m2r, m2_hud and the store's keys run map 1's code**, and a check of those parts needs a by-play or D4 course; CLR's STAGE CLEAR pictures lack the digit for the same reason; the port has no continue (the arcade's resets the score, player_restart $3D78); to m2t2: P1, on D4 builds the lab start through the 2 key, the courses' baselines made again; P2, m2_hud clears hud_ok when M2H_S changes; test ROM 46's notes corrected, that line removed, and sent again; build/archive/m2hs/m2hs.md) | m2t45 | msx/v9k/v9text.asm (m2_hud), the ledger's M2HS section | 1 | 1 | G |
| **m2v46** | Test ROM 46 by play and by D4's start, with true-raster pictures, on the FS-A1GT and the FS-A1ST (2026-12-14, after m2hs: the lab courses never run map 2's flow code) (merged 9c7805e, 2026-12-14 06:05: **two faults on both machines**: (1) one red frame by play at 141.798 s, between map 1's bonus text and round 2's intro, all 192 palette writes of a 64-entry load in the blank before line 0, so the frame shows map 2's palette over the text screen; (2) map 2's end text after STAGE CLEAR typed on black rows while the rows between show map 2's arena tiles scrambled, 182.1-184.6 s from D4's start (layer B at Y 292, R#21/R#22 36/1, R#24 32, R#13 0, against map 1's text R#22 0, R#24 8, R#13 1); two suspects seen once each in samples 0.5 s apart: (3) the van's bullet holes left in the air after STAGE CLEAR, (4) map 2's game over 2.0 s in with the scenery black and the characters drawn in wrong colours; passed: the intro, READY? and the opening, the score's digits, the new lives (m2dr's fix holds), the street and the van's fight, the name entry, BEST PLAYERS and the title, the game over and the attract; the by-play pilots stick at camxw 768 on map 2, a pilot limit; build/archive/m2v46/m2v46.md) | m2hs | tools/v9k/m2v46/, the ledger's M2V46 section | 2 | 1 | G |
| **m2fix** | Test ROM 46's two faults on map 2's paths (2026-12-14, m2v46's findings): fault 2 (the end text over the arena's tiles), then fault 1 (the red frame at the change into map 2), each fixed in map 2's code (map 1's bytes stay), proven on both machines by m2v46's paths with every frame of the event looked at; suspects 3 and 4 frame by frame against MAME, a fix only if clear and small; build/archive/m2fix/m2fix.md (merged a3b850f, 2026-12-14 06:35: **both faults fixed and proven on the FS-A1GT and the FS-A1ST** by m2v46's paths, every frame of each event dumped: fault 2 was map 2's store keys sent into T, the text screen's patterns (fl_go sets RTX_KEY = RTX_END = 0, and fl_key goes on into m2ts's chain when RTX_END equals V9_STEND, CELLBUF's word, 0 at map 2's end), fixed by RTX_KEY = RTX_END = V9_STEND + 1 (+ 2 at FL_IK0): T's foreign bytes 0 in 165 dumps a machine, against 19,262 and 20,071; fault 1 was R#8's display-off taking effect only at the V9990's next frame start, so map 2's palette went into a frame still shown, fixed by fl_v9fr (VR 0, VR 1, VR 0, capped) after fl_doff: 14 frames in a row, none red; round 2's intro one frame later than test ROM 46's; FAR34 only, map 1's bytes 0, ROM 23789ccb, zcost reference zc_new27; **suspect 3 real, not fixed**: the van vanishes 0.23 s after STAGE CLEAR (the frame m2_dshow shows D) while its bullet holes and rear door stay in the air about 0.8 s until the closing covers them (inferred: m2_comp's D lacks the van); suspect 4 the renderer's (one dump over two frames; inferred); left: a latent risk of fault 1's kind at round 2's intro's end (the store's keys FL_IK0-FL_IK1 into T's rows 4-9 right after that fl_doff; one line, `call fl_v9fr`, not made: not seen), m2_over's m2_rad not measured) | m2v46 | map 2's flow code (msx/v9k/), the ledger's M2FIX section | 2 | 1 | G |
| **m2t47** | Test ROM 47 (2026-12-14, after m2fix): test ROM 46 with m2fix's two fixes and the number 47, built in a clone of GitHub's main whose build/ make alone made from nothing (m2mk's proof clone) by `make rom TAG=47 D4=1` and `make test`, its notes by tools/v9k/m2t47/mknotes47.py from 46's sent files (round 2's known list gets m2fix's suspect 3); then its play check (sent at 06:39: b5da5c74, from 21a0bb1, 100 s with no MAME run; merged 2dfe0a8, 2026-12-14 06:54: **passed, no new fault**: the exact sent file on the FS-A1GT and the FS-A1ST, each with the gfx9000 and the MoonSound, fresh machines with random power-on RAM: map 2's end text on black (T's foreign bytes 0 in 330 dumps), no red frame at the change into map 2 (the 14 frames one by one), the 47 above the lives, new lives and the game over on map 2 by play, the attract and a new game after it, the idle path 110-112 s on both machines; every map 2 event on the same tick as m2fix's runs; m2fix's suspects 3 (the van's holes) and 4 (the renderer's two-frame dump) seen again at the same times; not done: the sound, the screens after map 2's end (m2v46 pictured them on 46), IT, MAME, real hardware; build/archive/m2t47/m2t47.md) | m2fix | tools/v9k/m2t47/ | 1 | 0 | G |
| **m2dth** | Test ROM 47's four faults (2026-12-17, the user's report on test ROM 47, which they found "praticamente perfeito ao arcade"): (1) round 2's start on brown before the window opens, (2) the same brown while the window closes and opens at every death on map 2 (the user: "o fechamento e abertura da janela sempre deve ter o fundo preto como no arcade", so map 2's end closing too), (3) garbage at a death in the van's fight, (4) a one-frame glitch at every death, on any map; map 1 only at a death's frames (merged 8b7dd53, 2026-12-17: **1, 2 and 3 fixed and proven** on the FS-A1GT and the FS-A1ST, every frame of each event dumped; **4 fixed at every closing measured** (map 2's 15, map 1's every phase) **and at 15 of map 2's 16 opening ends**; left: (a) one opening end late (GT by play at 162.19 s, rows 43-45 written 2.4-7.5 ms after the VI behind a 4.45 ms run of the V9958's refill: 7, 4 and 1 lines of the frozen copy for one frame; the proposal: clear those rows on the last frozen frame once the beam has passed them, a V9990 line interrupt), (b) the street's darkest brown black while the window moves on the streets (pen 5, the cover's entry, about 3 % of the pixels; the proposal: a palette entry of the cover's own, e.g. layer A on a spare palette bank); found: map 1's end closing after ED-209 switches mid-picture (display line 159, the same in test ROM 44's code; vcl_fw without its vcl_m test would cover it, one frame later; in map 1's range that may change, from ED-209's death on, but not reported: the user's call); **M2FIX's suspect 3 gone too** (the copy from the van's view: map 2's end closing shows the van with its holes until the cover takes it); map 1's code 33 bytes (vcl2's call into vcl_fw), TAG=44 ROM 17b22734, zcost reference zc_new29; build/archive/m2dth/m2dth.md) | m2t47 | msx/v9k/v9text.asm, v9boot.asm, v9van.asm, v9ram.inc (FAR30, FAR34), tools/v9k/m2dth/, the ledger's M2DTH section | 2 | 3 | G |
| **m2t48** | Test ROM 48 (2026-12-17, after m2dth): test ROM 47 with m2dth's fixes and the number 48, built in a fresh clone of GitHub's main by `make rom TAG=48 D4=1` and `make test`, its notes by tools/v9k/m2t48/mknotes48.py from 47's sent files (round 2's known list gets m2dth's items (a) and (b) and loses m2fix's suspect 3, the general list gets map 1's end closing); then its play check on both machines (fresh machines, random power-on RAM, by play and idle) (**sent 14:33**: 8bb06e68, from 52fdc13, a fresh clone from nothing with 19 MAME runs, byte-equal to main's build, `make test` OK; 5 bytes from m2dth's D4 twin, the number's; **the play check passed, no new fault**: m2t47's sessions s1-s3 on the exact bytes, GT and ST with the MoonSound: map 2's end text on black, no red frame at the change into map 2, READY? on black 0.996, the deaths' display-off frames black 1.000, the game over, the idle path 110-112 s with the attract pictured; not done: the sound, IT, MAME, real hardware; build/archive/m2t48/m2t48.md) | m2dth | tools/v9k/m2t48/ | 1 | 0 | G |
| **m2dth2** | What m2dth left of test ROM 47's faults (2026-12-17): (b) the streets' darkest brown black while the window moves (the cover's pen 5) and (a) the last late rows at an opening's end (merged 845ca30, 2026-12-17: **(a) fixed and proven** on 24 opening ends, 16 of the base's courses and 8 more phases, GT and ST: m2_chase zeroes the D rows the play's view shows first in D's last frame, each once the beam has passed it, from VR's fall; the base: 2 of 16 ends showed D rows (DGO 162.191 s, rows 43-46; DVNS 154.564 s, row 54, the van's lower front, which m2dth's dthrows.py missed: it ignores the fine scroll), after: none, 3.10 ms of margin at least; the van fight's play after its opening's end one frame sooner (the base lost a frame there); **(b) not fixed**: no palette room (the sprites use banks 1-3 at every shutter, and some deaths use all 15 of bank 0's pens); the way that keeps every pixel (inferred, not built): the backdrop through both layers under the cover, with a frozen copy of layer B as D is of layer A (about 27 KB of VRAM, about double the shutters' VRAM work, an answer for sprites behind layer A): a map 2 step of its own if the user wants it; TAG=44 f5ec5cd6, map 1 0 bytes, zcost reference zc_new30; build/archive/m2dth2/m2dth2.md) | m2dth | msx/v9k/v9text.asm (FAR34), tools/v9k/m2dth2/, the ledger's M2DTH2 section | 2 | 2 | G |
| **m1end** | Map 1's end closing in the V9990's blank (2026-12-17, the user's order, "Sim corrija", on m2dth's I [M2DTH]: after ED-209 the switch came at display line 159): vcl_fw without its vcl_m test (merged dd36abf: by play on the GT and the ST the switch comes at the next VI, +0.056 ms, where vcl_fw is entered mid-picture; map 1's by-tick checks equal main's line for line; FAR30's vcl_fw 26 bytes; the ledger's M1END section) | m2dth | msx/v9k/v9boot.asm (FAR30), tools/v9k/m1end/ | 1 | 0 | G |
| **m2t49** | Test ROM 49 (2026-12-17, after m2dth2 and m1end): test ROM 48 with their fixes and the number 49, built in W/m2t48 (the clone whose build/ make made from nothing, pulled) by `make rom TAG=49 D4=1` and `make test`, its notes by tools/v9k/m2t49/mknotes49.py from 48's sent files (the known lists lose the late rows and map 1's end closing; the streets' darkest brown stays); then its play check (**sent about 16:00**: 20c5eca2, from 14203d0, byte-equal in W/m2t48 and main, `make test` OK; **the play check passed, no new fault**: m2t47's sessions s1-s3 on the exact bytes, GT and ST with the MoonSound, compared with 48's: map 2's end equal line by line, the deaths and the game over one frame later from map 1's end on (m1end) with the same figures, no red frame at the change into map 2, READY? on black, the idle path and the attract identical to 48's; not done: the sound, IT, MAME, real hardware; build/archive/m2t49/m2t49.md) | m2dth2, m1end | tools/v9k/m2t49/ | 1 | 0 | G |
| **m2s16** | Map 2's lines over 16, the second try (2026-12-17, m2tg2's items 1-2, characters first): (1) the van's fight, its riders and passengers losing a strip (**not fixed**: the gate counts the van's room twice and gives a passenger a walker's class room, so a held passenger never comes and the round never clears; G2_PS kept off); (2) the solids by the props rule (c) with hysteresis (**fixed**: a crate or drum that would push a line over 16 goes out whole, back after 12 pictures with room; KRGF 0 over 16 in 9,900 pictures; on QUI a crate out 0.9 s once); found on the way and **fixed**: the bike's record with the street's queue full dropped the 8 walkers waiting (main's QUI and QUS at tick 951), now the newest waits apart (map 2 only: the main thread kept map 1 on x_sq_head's rule at the merge); merged as ed6711b, build/archive/m2s16/m2s16.md | m2t49 | tools/v9k/m2s16/ | 1 | 0 | G |
| **m2van** | The van's fight with no line over 16 (2026-12-17, m2s16's item 1, characters first): no rider or passenger loses a strip, none left out, the van's end and STAGE CLEAR on every course; m2s16's proposed way (the van's room counted once, a passenger's own lines at the door, a wait bounded by making room) or the agent's own; the passengers' times against MAME's (**fixed**, merged as 5aa12ed: G2_PS 2, a passenger waits inside the van until every line of its way out, fall and landing has room, the van's parts counted once, RoboCop's and his shots' room kept; 0 pictures over 16 on the six courses, the round cleared; the cost: the last passenger 123-185 ticks later than the arcade, STAGE CLEAR 113-175 ticks (4-6 s); a guard of 200 refused decisions, never reached (42 at most); build/archive/m2van/m2van.md) | m2s16 | tools/v9k/m2van/ | 1 | 0 | G |
| **m2t50** | Test ROM 50 (2026-12-17, after m2s16): test ROM 49 with m2s16's two fixes and the number 50, built in W/m2t48 by `make rom TAG=50 D4=1` and `make test`, its notes by tools/v9k/m2t50/mknotes50.py from 49's sent files (round 2's known list: the strips left only on the van's riders and passengers; a crate or drum may go out for under a second); then its play check (**sent 17:50**: 1e1693d3, from efeec41, byte-equal in W/m2t48 and main, `make test` OK; **the play check passed, no new fault**: m2t47's sessions s1-s3 on the exact bytes, GT and ST with the MoonSound: map 2's end closing and text as 49's (about 1 s later), no red frame at the change into map 2, READY? and the deaths on black, the game over, the idle path and the attract identical to 49's; build/archive/m2t50/m2t50.md) | m2s16 | tools/v9k/m2t50/ | 1 | 0 | G |
| **m2brn** | The streets' darkest brown kept while the window closes and opens on map 2 (2026-12-17, the user's order: "sim, comece agora junto com a van", after the main thread's answer that the arcade keeps the open rows in all their colours): READY? at round 2's start and every street death's shutters show pen 5's brown as the play, the closed rows black, the shutters' frames and times as main's, the extra V9990 work within each frame on the real chip (else no change, the measures reported); MAME's frames of the shutters beside; run beside m2van (lane b) (**not built, the ROM unchanged**, merged 03e7478 as the record: MAME keeps the brown in the open rows, 1.3-5.5 % of their pixels, ours 0.0 %; the one way that keeps it, a frozen copy of layer B, needs at least 0.9-1.0 ms more V9990 work a closing frame and 1.6 ms an opening frame, 3.2 ms in the first, while main's shutter frames already end 15.9-16.6 ms into the 16.7 ms frame; a palette way is impossible, every bank's pens in use; **found:** main's own late shutter frames at heavy deaths, DGO's second death closing 4 frames late and opening 5, DST's end closing 2 late frames; the options went to the user: 1 a known difference, or 2 (a) lighter shutter frames, which also ends those late frames, then (b) the copy; build/archive/m2brn/m2brn.md) | m2t50 | tools/v9k/m2brn/ | 1 | 0 | G |
| **m2t51** | Test ROM 51 (2026-12-17, after m2van): test ROM 50 with m2van's fix and the number 51, built in W/m2t48 by `make rom TAG=51 D4=1` and `make test`, its notes by tools/v9k/m2t51/mknotes51.py from 50's sent files (round 2's known list: the van's strips out, the passengers' lateness in); then its play check on lane a (m2brn holds lane b); m2brn's fix goes into test ROM 52 (**sent 19:02**: 7d255de8, from 927e9f1, byte-equal in W/m2t48 and main, `make test` OK; **the play check passed, no new fault**: s1-s3 on lane a as 50's, STAGE CLEAR 3.9 s later by the passengers' waits; build/archive/m2t51/m2t51.md) | m2van | tools/v9k/m2t51/ | 1 | 0 | G |
| **m2vt** | The van's entrance wait without a cap (2026-12-17, found by m2van in its rejected variant D4's CLR: a $1D walker left in sl_blk held the van away for good, so the round could never end; msx/van.asm vt_set, v9g_blog): give it a bound that keeps the arcade's order (the van after the street's last enemies) and never strands the round; main's courses do not meet it (brief: build/archive/m2vt/BRIEF_m2vt.md; lane a) (**no ROM change, merged 89194fa as the record**: the holder in D4's CLR is a bald thrower, record 58 type $1D v1, standing 51 px before RoboCop and throwing every 50 ticks, as the arcade's thrower never walks off; a player ends the wait with one shot: course CLW, D4's CLR keys to tick 1999 then fire, kills him at 2002, the van at 2130, the round cleared at 3166 with all 78 records; on main the van at 2058 and the clear at 3079 instead of 3065 and 4196; main's CLR and CLS courses meet the same thrower in a crowd slot, where the 1800-tick guard brings the van 60 s late: the courses' pilot, not the game; found: a record back from apart is stamped with the camera of its return, msx/enemies.asm sq_push, so record 58 came about 160 px inside the view's right edge; build/archive/m2vt/m2vt.md) | m2van | tools/v9k/m2vt/ | 1 | 0 | G |
| **m2shl** | Map 2's shutter frames made lighter (2026-12-17, the user's order: "Faça", on option 2's first step after m2brn): time each piece of a closing and an opening frame (m2_shut's sprite line clears and list walk, D's line fill, m2_kblk/m2_krst, the interrupts) and lighten them, so that no shutter frame is late on map 2 (DGO's second death, the end closing m2_eclose, round 2's opening, every street death) and room is made for the brown's step (targets: closing frames <= 14.7 ms, opening <= 14.1 ms, the opening's first <= 12.5 ms); the pictures as main's at each shutter step, map 1's path unchanged; after m2vt, on lane b (brief: build/archive/m2shl/BRIEF_m2shl.md) (**done, merged 794b822**: the frames were CPU-bound, FAR34's sprite line work read from the cartridge and walked the list once a line; now once a frame, RTX_CB set once, a group's second line by DY + 2, a FAR34 twin of vo_phase (m2_phase), the loop in page 0's RAM 0EECh-0F14h; no shutter frame late on DGO, DST and DVN, each frame about half its work: closing max 11.65 ms, opening max 12.34, the opening's first 7.5; every step's picture equal to main's, DVN's end closing differs only in the play under it by a one-tick shift; the six courses as main's; map 1 at 0 bytes; TAG=44 1f46d3de, zc_new34; the brown's step fits, its rows made ahead; build/archive/m2shl/m2shl.md) | m2brn, m2vt | tools/v9k/m2shl/ | 1 | 0 | G |
| **m2apt** | A record back from apart walks in as the arcade's (2026-12-17, found by m2vt: such a record is stamped with the camera of its return, msx/enemies.asm sq_push, so on D4's CLR record 58 came about 160 px inside the view's right edge instead of walking in from it): count on main's six courses the records back from apart and where each comes in, against MAME's place for the same record; if any comes inside the view, make it come as the arcade's (from the edge or its place), with no line over 16 and none left out; map 1's path unchanged; after m2shl (2026-12-18: **done, merged 58bf24bb**: on map 2 each thug waiting apart keeps the camera of his first read, put back on his queue entry once he rejoins, so he comes at MAME's -17 on the left edge or walks in from the right edge, record 58 on CLR 107 inside the view -> 255 walking in, MAME 271; map 1 at 0 bytes, TAG=44 4752f4b1, zc_new36; **but 4 of the 9 courses show 1-3 pictures over 16** (CLS up to 19 in the van's fight, the window gunman's legs losing 70, 31 and 31 px; DVN 17; QUI and QUS 17), where main's 0 is its timing's luck (the control build, the stamps' write a nop, has 1 on CLS): **m2lim**; the doorway thugs: **m2dor**; build/archive/m2apt/m2apt.md) | m2vt | tools/v9k/m2apt/ | 1 | 0 | G |
| **m2t52** | Test ROM 52 (2026-12-17, after m2shl): test ROM 51 with m2shl's lighter shutter frames and the number 52, built in W/m2t48 by `make rom TAG=52 D4=1` and `make test`, its notes by tools/v9k/m2t52/mknotes52.py from 51's sent files (the watch paragraph gains the closing and the opening; the van's known bullet says a thrower in the street holds the van until shot); then its play check on lane a (**sent 21:47**: 5ba5a037, from 3db468c, byte-equal in W/m2t48 and main, `make test` OK; **the play check passed, no new fault**: s1 as 51's, the end closing's late steps now on time; s2 as 51's, the second death's opening 4 frames sooner; s3 identical, the idle pictures pixel-equal; build/archive/m2t52/m2t52.md) | m2shl | tools/v9k/m2t52/ | 1 | 0 | G |
| **m2brw** | The streets' darkest brown kept under map 2's shutters (2026-12-17, the user's order, option 2's (b) after m2shl): M2BRN's way (layer B frozen into E_src/E_shown, the cover in pen 0, a FAR34 opening twin, a masked cell for every shown sprite, rows made ahead), the open rows as the play with the brown as MAME's, the closed rows pure black, every shutter frame on time with 1 ms of margin, the van's arena and map 1 unchanged; on lane b (brief: build/archive/m2brw/BRIEF_m2brw.md) (**built, not fit: nothing for the fix list**, merged 288bb502 as the record, tools and ledger only; the way's code on branch m2brw-try in W/m2brw, b7 57588a59: the brown in the open rows as MAME's, 1.30-2.76 % at round 2's opening against MAME's 1.25-2.76, the closed rows pure black, but the deaths' closings have 2 late frames and 2-3 frames past 15 ms, and start 43 and 93 ms later than main's, in every arrangement b4-b7; round 2's opening alone is on time; what would fit: layer B's copy made during RoboCop's fall, not measured; options for the user: 1 round 2's opening alone, 2 the copy in the fall, 3 main's shutters (kept meanwhile, the brown a known difference); found: z80asm reads an operand like E_SH/256 as register e; build/archive/m2brw/m2brw.md) | m2shl | tools/v9k/m2brw/ | 1 | 0 | G |
| **m2gar** | The garbage sprites at map 2's closings in the van's fight (2026-12-17, the user's report on test ROM 52: "apareceu lixo ainda na finalizacao do mapa quando a janela se fecha"; a death in the van fight not tried): at the end closing's set-up (m2_dshow: vo_mprep, vo_msat) table entries 85-114, hidden before, get junk and show (by the window gunman, over the HUD's 52 and lives, by the full icon), seen on CLRD (W/m2gar_runs/e1) and in main before m2shl; inferred: vo_mprep and vo_msat walk all 125 SATBUF entries while the van's RAM part lives at SATBUF + 256 (VZ_RAM, VD_BUF); verify, fix on map 2 only, check the van death's closing and opening; on lane a beside m2brw (brief: build/archive/m2gar/BRIEF_m2gar.md) (**fixed, merged c766c24**: verified, the shutters sent all 125 SATBUF entries (FAR30 vo_msat and m2_sh0's 500-byte send) while past sat_top lie the van's RAM part and the gate's taken props; now FAR34's m2_msat and m2_tsat send the first sat_top entries and hide the rest; garbage frames main/fix: DVN 669/0 (the van death's closing and opening, and the rest of the van's fight), DGO 596/0 (a ghost drum at the second death), DST 142/0, CLRD and CLRDS 236/0; every other pixel as main's; MAME shows nothing there; the six courses byte-equal; map 1 at 0 bytes; TAG=44 58cdc722, zc_new35; build/archive/m2gar/m2gar.md) | m2t52 | tools/v9k/m2gar/ | 1 | 0 | G |
| **m2t53** | Test ROM 53 (2026-12-18, after m2gar; m2apt not in it): test ROM 52 with m2gar's fix and the number 53, and two cheat twins (the user's request, 2026-12-17: `CHEAT=1`, and `CHEAT=1 INVULN=1`, whose build failed until 6e2d325d: the time out's guard moved to msx/cheatkeys.inc, the fixed code being 16382 of 16384 bytes), built in W/m2t48 from 6e2d325 and `make test`; notes by tools/v9k/m2t53/mknotes53.py (round 2's crowd bullet tells m2apt's findings: a waiting thug can come into view inside the screen, doorway thugs whose door has scrolled away are never seen); sent 2026-12-18 about 01:40: f0531b1c (plain), f04c0432 (F5), 39fff5fa (INVUL F5); **the play check passed** (no sprite past the picture's table in 339 + 339 + 525 + 525 dumps, 52's figures elsewhere, the idle runs byte- and pixel-equal) and the cheat ROMs' smoke runs passed (tools/v9k/m2t53/cheat_smoke.tcl: F5 in both, INVUL's energy kept and its clock stopped at 0:01); build/archive/m2t53/m2t53.md | m2gar | tools/v9k/m2t53/ | 1 | 0 | G |
| **m2lim** | No line over 16 with m2apt's fix, whatever the timing (2026-12-18, m2apt's items 1 and 2): the gunmen's bullets in the van's fight (no gate holds an enemy bullet: CLS 3 pictures up to 19, DVN 3 at 17; main at 16 there) and the street's growth with the bike (the gate lets a walker in without the bike's 5 entries on his lines: QUI, QUS 1 at 17); a rule on map 2 that keeps every line within 16 on the nine courses and the control's timing, no character losing a pixel, none left out, the arcade's timing kept as near as can be; map 1 at 0 bytes (2026-12-18: **done, not merged**: the causes verified, the riders' bursts across the window gunmen's lines and the bike not counted in every slot; its rule f6, an enemy bullet comes out only when its whole path has room, held a picture at a time, dropped after 30 ticks, the bike counted in every slot, gives 0 over 16 on the nine courses, the control and three timing variants, 78 of 78 records, no pixel lost, map 1 at 0 bytes; but too slow to ship: 84.5 ms in the rule at worst, CLS ticks 1083-1103 57-120 ms against main's 30-51, 6-30 % fewer pictures, 33-50 % of the shots held 8-18 ticks and 6-18 % dropped; a fourth variant shows 6 pictures at 17-18 from m2van's passenger guard; branch m2lim 4e06d36c; build/archive/m2lim/m2lim.md; the rest: **m2fin**) | m2apt | tools/v9k/m2lim/ | 1 | 0 | G |
| **m2dor** | The doorway thugs (2026-12-18, m2apt's item 3): 24 and 25 at 143 against MAME's 207, 41 at -189 or -321 against 191, 39-41 never seen on main's CLR and QUI (MAME x 941-962): placed at their door with no stamp, they come out after the door has scrolled away; make them come as the arcade's, none never seen (m2apt's draft: W/m2apt_runs/far6_doorway.asm, not built); run in parallel with m2lim from 673f18ce (2026-12-18: **done, merged d344be51**: main made 37 doorway thugs never seen on the nine courses, the fix none; FAR6 only: out of his door when it is in the view, else he waits hidden off the view's edge on his door's side and walks in once his street's line is in the window, no other entry came in that picture and his lines held at most 10 in the last picture, with no door frames; no new picture over 16 (DVN's 3 at the van fight's start are m2lim's); STAGE CLEAR CLR 3866, CLS 3907, CLK 2267; all 78 MAME records come; map 1 at 0 bytes, TAG=44 d4862788, zc_new37; FAR6 93 bytes free; **DST's van never comes on the fix**: its pilot never shoots a bald thrower standing at (1482,735), who now sits in the street slot, which the van's wait (v9g_blog) counts with no time guard, where main had him in a guarded crowd slot: the main thread's decision, the guard for every slot (the van waits at most as long for any walker, and comes as the arcade's does); build/archive/m2dor/m2dor.md) | m2lim | tools/v9k/m2dor/ | 1 | 0 | G |
| **m2fin** | Map 2's last fixes before test ROM 54 (2026-12-18, on m2lim's branch with main's d4537b74 merged: W/m2fin 5b312290, TAG=44 ae1b495b): (1) the van's wait, the main thread's decision: street walkers on the window in any slot for VAN_BLW ticks at most, as vt_xs2c's crowd slots, the backlog in a queue or apart with no cap, map 1's et_wait unchanged, so DST's van comes; (2) the passengers' guard, the main thread's decision: a waiting passenger takes precedence on his lines (no new walker, no new enemy bullet across them until he comes), a last-resort guard only where a deadlock can remain, the props giving way first; (3) m2lim's rule cut to 10 ms a tick at most, no stutter against main, pictures within 5 % of main's; (4) fewer shots held and dropped (QUI and QUS halved at least); the proof on the nine courses, the control, the timing variants and map 1; build/archive/m2fin/BRIEF_m2fin.md (2026-12-18: **done, not merged**: items 1 and 2 proven, DST's van at the cap (3091) and STAGE CLEAR 4031, every passenger after his wait and none by the guard (raised to 1000), 0 over 16 in every van fight; items 3 and 4 not done: m2lim's rule kept, worst tick 66.8 ms, pictures 67-90 % of main's on CLS, shots 34-51 % held and 9-18 % dropped; the proof found QUI's and QUS's 592-608, characters alone at 17-19 a line, up to 329 px lost, on the merged base already, DVN's 1061 at 17 and DVNS's record 66 never made; branch m2fin ee362e75; build/archive/m2fin/m2fin.md; the bullets' rule set aside, the rest: **m2saf**) | m2lim, m2dor | tools/v9k/m2fin/ | 1 | 0 | G |
| **m2saf** | Map 2's characters never lose a pixel whatever the timing, with the arcade's shots (2026-12-18, the main thread's decisions after m2lim and m2fin, from main's 324c741d): a safety net instead of a bullet rule, map 2's enemy bullets after every other sprite in the sprite table, so a line past 16 loses bullet lines only (the V9990's rule verified in the datasheet and openMSX, the arcade's front order checked); no shot held or dropped, the gate counting bullets as on main; the bike's room in every slot (m2lim's f3 part); m2fin's items 1 and 2 again on main; a picture past 16 with characters alone fixed in the gate, none left out; DVNS's record 66 a known difference (as map 1's 48); D1 kept; the proof on the nine courses, the control, the timing variants (QUI and QUS 1-3 ticks later) and map 1; build/archive/m2saf/BRIEF_m2saf.md (2026-12-18: **stopped, unfinished**: the user approved test ROM 53 as it is; branch m2saf 562f69b8 in W/m2saf, built, not proven) | m2fin | tools/v9k/m2saf/ | 1 | 0 | G |
| **m2t54** | Test ROM 54: m2apt, m2dor and m2saf, with the two cheat twins; the play check on every course, 0 over 16; then map 2 is closed (the user, 2026-12-17: once the main thread's tests pass after the fix, the port goes on with the texts before the bonus stage and the bonus stage itself) (2026-12-18: **not made**: map 2 is closed as test ROM 53 has it; test ROM 54 is the bonus round's, docs/V9990_BONUS_PLAN.md) | m2saf | tools/v9k/m2t54/ | 1 | 0 | G |
| **m2t** | Map 2's crowd gate, then **test ROM 45** (2026-12-14: the gate done by m2tg and m2tg2, round 2's start by m2ts and m2ts2, test ROM 45 by m2t45, the datasheet review by m2dr; what is left of this row then goes to m2t2 with m2tg2's and m2ts2's section 4, in their order, and m2dr's P1, P2 and the items it did not cover; m2hs's P1 (the lab courses through the 2 key on D4 builds, so that map 2's flow code runs in them) and P2; the release's untagged build (m2mk's open item: msx/far6.asm's rs_s8 room; done by m2rel, 2026-12-17); m2fix's suspect 3 (the van kept in D's compose through the closing at map 2's end; done by m2dth, 2026-12-17), its latent risk at round 2's intro's end (`call fl_v9fr` after that fl_doff) and m2_over's m2_rad measured; note for the gate's cost: on map 2, scn_tab's room holds M2_LOW0, M2_LOW1, M4V, M2H_S and M2S_K, so only 0EC4h-0F16h, 83 B, is free there): map 2 whole, reached by play from map 1 and by D4's start; the datasheet review (with m2r2's switch frames: D's names after the switch, measured by emutime against the V9990's VI on both machines); map 2's own ov_scen before the canvas bit is set on map 2 (m2i3: ov_scen writes map 1's NT_A rows; traced by m2tf, 2026-12-14: it never runs on map 2 today, every map 2 scene record has class 0, so it is due before the first map 2 scene sets a class); the product ROM built from a fresh clone (done by m2tb, 2026-12-14: `make rom TAG=45` alone in a fresh clone, about 23 minutes and 19 MAME runs on this Mac); m2pf's (2026-12-13): map 1's gate costs 6.9-8.0 ms a picture, so map 2's gate needs a cost a picture well under it or it takes what m2pf2 frees; (to m2ts:) round 2's start holds 2.97 s (READY?'s wait 1.1 s, the shutters 0.9 s, the store's keys 0.42 s): the keys inside READY?'s wait if its glyphs are off the keys' lines (layer A 16-239), 11.2 to about 13.7 ticks a second in the first 5 s (I); the restart's 33 frames by routine (m2pf section 3.6); m2j4's: the break's explosion drawn under its solid in the break's picture (d3_scl2 puts ds_sol before list 4; MAME draws its first frame over the green crate), weighed with the lines over 16 (done by m2tf: ds_sol after list 4; left for the logic's step, msx/boom.asm: MAME's second explosion at 686 and 917, which the port's one-at-a-time boom does not show, and crate 1's break 8 ticks late, 365 against 357; for m2m: the explosion's first frame flat peach against MAME's cream with an orange rim); m2k_caps run with --raster and --mamepx on the gate's dumps; m2r5's items (2026-12-13; to m2ts but the last): the black before READY? at the change into map 2 (+25 frames, none in the arcade: way (a), the store's keys under T sent during the intro for the rows no intro character covers; way (b), round 2's set-up moved into the intro's frames after m2pf's measure; gameinit runs at every game start, so it needs its own zero-cost proof on map 1), the death's closing set-up (about 0.4 s before its $30: M1D's way, D composed from the death on), the lines under STAGE CLEAR (8 of 16 on lines 92-107 on both maps) in the gate's count; m2k5's items (2026-12-13): the crate's break order (MAME draws the flash and the explosion's first fireball in one picture at 683, and at 365 already the explosion; the port draws the flash, then the explosion), with m2j4's item above; the taker's flash 2 ticks late and RoboCop's at 117-118 (m2h4) judged by picture-exact dumps after m2pf3; TIME's digit a tick after MAME's on map 2 (seen by m2k5 at 805; traced by m2tf: the logic changes it at 807 as MAME, and the port draws no picture at 807; map 1's rule, 29 logic ticks a second, kept; a known difference for the notes: MAME's clock counts frames with its lag frames and runs ahead from its first, 70 ticks by 1:50 on CLR); the notes' known differences: the crate's flash in two greens for MAME's four, the window gunman's and the spark's white (181,189,189) for MAME's (230,230,230) (no bank-1 entry free); m2y's items (2026-12-14): the riders' fire against MAME (QUI and QUS: rider 1's 8 shots MAME m2q's to the tick and the pixel, rider 2's extra shot at 1048, the tick of rider 1's first; CLR and CLS: the van 11 ticks after MAME m2n's, 1268 against 1257); record 65's field slot at 1165 follows the picture rate on CLR and CLS (slot 4 or 0; inferred: the V9958's field-object job, FIX27's fo_h5), to watch with m2y's delay lab (tools/v9k/m2y/mklab.py); m2h4's crate wall still open (the lab of m2pf2's section 4, never run); m2pf3's items (2026-12-14): the door's patterns overlap the rubble's composites (msx/van.asm VD_P0 = 1972 assumes 20 composites, 1952-1971; CLR's arena makes 26, 1952-1977, so from the door's steps 5-6, ticks 1603-1604 on CLR, the six composites under the van at screen x 192-239 hold the door's cells; on main too: a fault to fix, the door's patterns from Way A's next free composite VV_NC or VD_P0 past the arena's most; done by m2tf: VD_P0 2048, past VV_NCX, with a build guard); 109 keys still CPU-sent in CLR's round (the store full, V9_NSTORE 1,552); m2pf's candidates 1 and 4 not done (map 1's shared code, no room or site); bar 2's tick 807 still never pictured and MAME's crates at 915 and 917 not pictured; the testers' notes | m2j, m2j2, m2j3, m2j4, m2r, m2r2, m2r3, m2r4, m2r5, m2h, m2h2, m2h3, m2h4, m2k5, m2pf3, m2y, m2tb, m2tg, m2tg2, m2tf, m2ts, m2ts2, m2i2, m2i3, m2pf2, m2k3, m2k4; CR6 merged; D1, D4 (or their defaults) | msx/v9k/v9gate.asm, msx/enemies.asm (the queues' hooks), tools/v9k/mkv9game.py (v9cls.inc, V9_ENVT by map), tools/v9k/m2t/ (new, the notes) | 7 | 9 | G |
| **m2u** | The fidelity audit against MAME: MAP2_TRUTH's 161 IDs with this edition's checks, each done, partly or not, with its evidence. Also the arcade's new facts into docs/ARCADE_ANALYSIS.md, and the new names into analysis/*.sym and ghidra_seeds.tsv. A report, with no fixes | m2t | tools/v9k/m2u/ (new); docs/ARCADE_ANALYSIS.md, analysis/*.sym, analysis/ghidra_seeds.tsv | 5 | 7 | A |
| **m2l** | The timing and the sound against MAME on test ROM 45: the frames of the change in and out, the start, the pace by 5 s window against MAME runs m2n and m2q, the key ticks, every sound request by tick with and without the MoonSound; our faults fixed | m2t | tools/v9k/m2l/ (new); fixes in msx/sound.asm and the logic, only where no other running step holds the file | 4 | 5 | A |
| **m2m** | The colours against MAME on test ROM 45: V9990 dumps beside MAME at the same (x, y), every scene and band, the HUD, every character, the flashes; the fixes, with previews | m2t | tools/v9k/v9layers.py, v9sprites.py, v9hud.py, v9scenes.py | 2 | 4 | A |
| **m2o** | The fixes left from m2l, m2m and m2u; **test ROM 46**; the datasheet review of what changed; the testers' notes; the user's validation | m2l, m2m, m2u | as found | 5 | 7 | A |
| | **Total** | | | **51** | **103** | |

Tracks: R room, D data (pictures), T courses and tools, E engine (renderer, flow, objects), L logic, G gate, A audit.

### 3.1 What each step covers (beyond the table)

**m2a** (brief written): see build/archive/m2a/BRIEF_m2a.md.
- **First:** nothing for the plan. It is in the repository as docs/V9990_MAP2_PLAN.md (the main thread, 2026-12-12).
- **Part 1, the ROM:**
  - the blobs out: VAN27, DF27, BK27, FL27, FL28, BM27, GN27, SPD (the rifle's head checked), and map 1's BIKE, FLD, BM
    and GN;
  - ED only if its reader in msx/ed209.asm (CR6's file) is proven never reached, without an edit there. Otherwise m2d
    stubs it, if the fit asks;
  - each blob becomes an "@" stub with its readers gated, a lint and a poison-bank run. The run covers map 1's courses
    and a lab start at round 2 on the upper street (its drums, crates and first bar);
  - the poison build stays a make option, for m2c's run over map 2's whole course;
  - banks 254-255 stay as they are.
- **Part 2, the code's room:**
  - page 0;
  - the cell blobs;
  - two far banks' worth of room (6 KB or more each): one for the renderer's map 2 drawers (m2d, m2e, m2i, m2j), one for
    the flow and the logic (m2r, m2h, m2j, m2t);
  - far6.bin with 1 KB or more free;
  - a 64-byte block in v9ram.inc for m2r's texts.
- **The figures to report:** the free banks (mkrom's report) against map 2's need; every far bank's size before and after.
- **If CR6 merges first:** m2a merges main, then repeats make rom + make test, the lint, the ROM diff, the poison courses
  and map 1's trace against the merged main's build.

**m2b** (brief written): see build/archive/m2b/BRIEF_m2b.md.
- **The four designs:**
  - L1: the scenery in B, the props in A;
  - L2: the scenery split over A and B, the props as sprites;
  - L3: the scenery in A with three sprite banks;
  - L4: L1 with the scenery away from the props in A.
- **For each design:**
  - the colour figures by stretch A-F;
  - the bands under the vertical camera;
  - the HUD's colours;
  - the ROM banks and a VRAM map;
  - in the arena, T2's ways with their lines, colours, wrong-depth pixels, VRAM and work.
- **The sprites' colour demand:** with two banks plus each design's spare entries, and with three.
- **The previews** go into MAIN/build/v9k/previews_map2, and to the user as D2. They include the arena, the police car and
  list 4's depth.
- **[DS]'s pages** for the depth bit, R#13, the backdrop and R#27.

**m2c.**
- **The lab start:** at round 2 on main's build (st_carry's round set at START by a Tcl write; the gate's cheat).
- **The bots:** a Tcl pilot on RAM positions that walks map 2 as tools/mamewalk_map2.lua's clear mode does:
  - the 8-tick shooting cycle;
  - the standing punch on the first bar at x 770;
  - the crouched punch on crate 7;
  - off the walkway at x 972, then down twice;
  - the second bar;
  - at T, back to x 1336, with jump shots at the window;
  - then the passengers.

  Also: its quiet variant; a course from map 1 (cr4_kr's bot through map 1), ready for when m2r opens the way; a new
  life; a game over.
- **The comparisons with MAME runs m2n and m2q:**
  - the 78 records' spawn ticks, with the gate's holds;
  - the window's enemies by stretch A-F;
  - the lines (v9lines);
  - the pace by 5 s window;
  - T, T + 63, D, S, the passengers and C;
  - the sound requests.
- **The first checks, on the logic only** (msx2.md, "Risks"):
  - whether cam_y goes down the staircases under V9K (`cya_held` on the V9938's drawn rows);
  - VQ_SET and VQ_T at the boss point (whether the van ever comes);
  - ED_PH and a stray `obj_ed`;
  - the V9958's port writes on map 2 (v9quiet.tcl);
  - v9_miss by type;
  - CM-02, the camera's way down.
- **The poison check (after m2a's merge).** m2a's poison build (its make option, its watch in tools/v9k/m2a/) runs over
  map 2's whole course: the drums (DF27), the
  crates, the bike (BK27, bikevdp's class $03), the grenades (GN27), the explosions (BM27), FL27 and FL28, the van's
  arrival (VAN27, `vqn3`) and the passengers. The poison bank must be mapped 0 times. m2d waits for this check.
- **Files:** tools/v9k/m2c/ only.

**m2f.**
- **The types:**
  - $03 with the HELP bubble, $04, $09;
  - $11, $19 with its light;
  - the solids (crates, drums, the flying red drum), the pickups, the ITEM marker;
  - weapon 2's shot in three directions, and its HUD icon ($306C-$306F);
  - the riders $01 v5 and the passengers;
  - the props as the design needs them (patterns for layer A, or sprites);
  - the van's parts for each of T2's ways.
- **RoboCop's frames:** every frame he shows in MAME runs m2n and m2q is checked against map 1's 828 keys, and the
  missing ones are converted. The MSX2 edition needed extra frames for maps 2-7 (SPD: rom.md (a)). Perhaps weapon 2's
  firing, the crouched punch on crate 7 and the drops down the staircases (I).
- **The colours:**
  - picture sets for +$13 8, 9, 10, 12 and 15 (`os_one`'s variants);
  - the sprite banks by scene, with the layers' spare entries;
  - the HUD's entries;
  - T12's generator side, if m2b's figures need it.
- **The re-cut:** v9recut.
- **The lines after the re-cut** on MAME runs m2n and m2q, with the props and the van in or out.
- **The count:** the cells and the banks for (i) and for (ii), measured from the converter's output, not forecast. The
  choice between them, with its reason (the pen maps that (i) needs: rom.md (c)).
- **Previews** of the characters' colours beside MAME: the thugs of palettes 8, 10 and 12, the hostages' dresses, the
  $09, the $1D, the van.
- **tools/v9k/mkv9game.py:** only after CR6's merge (CR4's reserves are CR6's).

**m2d.**
- **The head:** the per-map constants of v9k.inc become a table read from the map's head: V9_PAL, the swap runs, the
  bands, V9_ETYPE, the banks of ENTAB, INDEX and STK, V9_NKEY, V9_NSTORE, V9_NCELL, V9_NCBLOB, the patterns' and the
  columns' sizes, and the Y scroll. The scene table moves out of the page-0 code into the head. It is built for the (i) or
  (ii) that m2f chose.
- **`v9_mapset(m)`:**
  - it loads the palette, the patterns, the store, the swap runs, the scenes and the blobs' banks;
  - it runs with the interrupts on, in the round's change;
  - **`v9b_fend` calls it with the starting round's map (`round_map`), not map 1**, so that m2c's, m2e's and m2i's checks
    in play can start at round 2.
- **The shared set** (RoboCop, his shots, the bullets, the explosions, the HUD's glyphs) is written once.
- **`scn_check` by (x, y);** T12's renderer side if m2f built it.
- **If the fit asks:**
  - ED's stub: its reader in msx/ed209.asm gated with `if V9K == 0`, after CR6's merge, with the lint and the poison
    courses again;
  - ZX0 in v9_mapset: an R800 unpacker, with its load time measured inside the texts.
- **map2.mk** is included into the Makefile.
- **Checks:**
  - map 1's blobs byte-identical except the head's new table;
  - map 1's play unchanged: the same keys give the same trace and the same pictures; the pace, paltime, v9check, the
    quiet check and the idle path hold;
  - a lab start at round 2 loads map 2's set (`round_map`), and its layers show in the viewer and in play at the start's
    place.
- **The gate's uses of v9k.inc** (G_EDY, V9_ENVT) stay assembled for map 1 until m2t.
- **Its far bank budget:** 4.2.

**m2e.**
- **The scroll and the layers:**
  - R#17-R#18 and R#21-R#22 written from cam_y at the blank;
  - columns of 64 rows, so the ring holds the whole 512 lines;
  - the layers as the design (D2 or its default) puts them, with no parallax on map 2;
  - sprite bit 5 by map and by list (T1: list 4's explosions and the HELP bubble in front).
- **The colours:**
  - the raster bands (the scenes' banks, the HUD's swaps) placed by world y - cam_y, each palette write in a true blank
    (TM2D's rule);
  - the HUD's colours as m2b found them.
- **The shutters:**
  - `v9b_open`, `v9b_eclose`, `v9b_lclose`, `v9b_lopen` and `vo_comp` take D and C out of layer A's rows, into the place
    m2b's VRAM map leaves for them under the design. That is K10a's B-mode bitmap only where B is free;
  - map 1's frames unchanged.
- **The vertical camera:** `x_cam_ydecide` split from the V9938's row bookkeeping, as K3e did for `tk_more`, if m2c finds
  it held.
- **The tools:** v9check.py with the Y scroll and map 2's game directory; v9vsmame by (x, y); mkv9view and v9view by
  (x, y).
- **The viewer run:** map 2's layers through the whole course at the arcade's rates, beside MAME.

**m2h.**
- **Its first commit** fixes the RAM layout (XS_BB's second run on map 2, the H slots: names, addresses and sizes in
  msx/ram.inc), builds, and passes tools/ramlint.py. m2i draws from that layout.
- **The crowd slots** take $03 with its $04, every $09, and the van's children (records 68-77): `xs_turn`'s exclusions for
  map 2 go (b1).
- **The hostages:** `spt_q`'s h_on rule goes (b2); a slot H for each pair, if it can bind (b3).
- **The room:** XS_BB's second run on map 2 (E7). The gate's `gl_m2` and `glc_m2` are m2t's.
- **The other cuts:**
  - the doorway groups (item 18): three thugs at (687, 479) and four at (959, 735), each 32 ticks after the last;
  - `x_ex7`'s three explosions on map 2 (b11, T5-07);
  - weapon 2 freed at camera + 304 (b16);
  - the crate's 4-tick flash (b14);
  - CM-02, if m2c finds it.
- **Checked** against MAME runs m2n and m2q with m2c's scripts on a lab build: the spawn ticks, the doorway groups' ticks,
  the objects alive, the projectiles.
- **Not touched:** van.asm (m2j's), vscroll_far.asm (m2e's), v9gate.asm.
- **Its far bank budget:** 4.2 (far6.bin's room comes from m2a).

**m2r.**
- **The change into map 2:**
  - `x_flow_go`'s V9K block follows the arcade: the jingle's end, the closing ($30), black, then map 1's clear text typed
    ("Good Job ROBOCOP!", BONUS 10000, "Standby for next call.") with D3's hold, then $01, black and +10,000;
  - round 2's intro ("Disturbance in old town." / "Restore law and order!"), then PLAYER 1 READY? for 73 frames;
  - v9_mapset(2) during the texts;
  - the gun's draw, the opening, the tune at tick 37.
- **The flow:**
  - `x_rs_clr`'s V9K `and 1` is replaced by the round's own flow;
  - `fg_next`'s st_carry carries the score, the lives, the round and the energy. If st_carry needs a new field, it comes
    after m2h's merge (msx/ram.inc is m2h's).
- **Map 2's end:**
  - the holster, $4A, $4C, STAGE CLEAR (row 15, column 11) and $3B;
  - the closing;
  - "ROBOCOP upholds the law." / "Order is maintained." / BONUS 20000 / "Standby for next call.", then +20,000;
  - then the front (T4).
- **A new life on map 2:** the CONTINUE screen, the shutters, the gun's draw, $35 or $38. **A game over on map 2:** the
  name entry, then the front.
- **D4's start:** behind a test-ROM-only switch (tools/mkrom.py, after CR6's merge). The checks: V9K_ROM=0 stays
  fa191c3c..., and the product's start is unchanged (the ROM with the switch off is byte-equal to the one without it).
- **The texts' drawer** keeps its RAM in m2a's v9ram.inc block.
- **Against MAME:** frame by frame, against r3p's arrival by play (ARCADE_ANALYSIS's frames from map 1 to map 2) and
  against r4n's end.
- **Its far bank budget:** 4.2.

**m2i.**
- **Limits:**
  - `obj_ed` gets its map 1 test;
  - **`obj_boom` draws on map 2.** Its y is in world coordinates under the vertical camera. Its ED_PH test is replaced by
    ED-209's own map 1 test. VBM_*'s RAM is checked against the van's state VN at tc_slot+64;
  - V9_ETYPE's new types are drawn, with the 8/9 variants.
- **`obj_slots`' map 2 runs:** XS_BB's second run on map 2 and each H slot, from m2h's layout (its first commit).
- **The taker:** shown whenever the arcade shows him (`en_hid`'s V9K path), with his HELP bubble.
- **The others:**
  - the hostages, the $09s;
  - the solids, the drum's flight, the pickups with their 320 + 192-tick blink, the ITEM marker whole (b13);
  - the bars and their drop;
  - weapon 2's shot and its HUD icon;
  - the police car with map 2's light: into B or as bit-5 sprites, as m2b chose.
- **The props** as T1 or D2 puts them:
  - layer A's names written at their spawn and at their removal;
  - sprite bit 5 by piece under L4;
  - list 4's explosions and the HELP bubble in front (no bit 5).
- **The V9958 couplings gated:** pvdp.asm's OUT, pieces.asm's `pfw1`/`pq_van`. The V9958 quiet check on map 2.
- **Checks:**
  - every explosion in MAME run m2n is drawn at its place and tick (the crates', the drums', the bar's, the grenades';
    the arena's included);
  - v9_miss 0 with every m2h slot drawn;
  - every piece of every shown object is drawn.
- **Its far bank budget:** 4.2.

**m2j.**
- **The arrival:** the V9938 set-up is taken out of the van's timing (`vt_lock`, `vq_bg`, `vq_load`; b10), so the van's
  first tick is at T + 64 and $38 at T + 63. The van's V9938 jobs are guarded inside van.asm (engine.md E6), so
  msx/ed209.asm stays untouched.
- **The MSX2 cuts undone:**
  - the arena's waiting enemies come (b4);
  - the late motorcycle is not dropped (b5);
  - no street actor is evicted (b6);
  - each passenger comes at S + 40 + 33 n in its own slot (b7);
  - a killed rider is always seen (b8).
- **The drawing** by T2's way, as D2 or its default picked it:
  - the body, the wheels, the window gunman and his flash, the smoke, the door;
  - the hit flash;
  - the riders as sprites;
  - the passengers hidden until they pass the body's edge, and any list-1 enemy behind the body;
  - RoboCop in front.
- **The rest:** the shells (eb type 5); the ENEMY bar; D1's end rule behind its switch.
- **Previews** of the arena beside MAME, at the arcade's depth.
- **Its far bank budget:** 4.2.

**m2t.**
- **The gate, map 2's own step (as K4f-K4m and CR4 were map 1's):**
  - G_MAPS 03h;
  - the grounds by map in world y (the streets at y 479 and 735, the floors at 559-623), with the lines taken from the
    window's y;
  - `write_cr4_reserves` by map: the pair together, the $09's leap (158 px up, 234 across), the throwers' grenades, the
    gunmen's bursts, the bike's jump, the doorway thugs' wait;
  - V9_ENVT by map;
  - the van's room kept ahead, as `g_ed`;
  - the passengers never held, as `g_ahead`'s motorcycle (their 33-tick timing), with D1's end rule;
  - the street's backlog at T, by D1;
  - `gl_m2` and `glc_m2` over XS_BB's second run.
- **Measured:**
  - over 16: 0 on every course;
  - never came: 0, the doorway groups included;
  - the window's mean count by stretch against MAME, and the holds;
  - the gate's cost (k4l_prof) and the pace.
- **Test ROM 45:**
  - V9_TESTID 45; make rom TAG=45 and make test; a fresh clone builds the same ROM.
  - **Sent at once** (the user's order of 2026-12-01, "me deixe testar"). The main thread sends it as soon as the
    fresh-clone build, make test and the idle path from power-on (with and without the MoonSound) pass. The courses'
    results go to the user in a second note.
  - **The courses:**
    - map 1's against test ROM 44;
    - map 2's: clear, quiet, from map 1, a new life, a game over on map 2 through the name entry to the front;
    - the FS-A1ST idle run and a map 2 course on it;
    - a power-on with random RAM (rg_ram_random);
    - v9_miss 0, with every piece of every shown object drawn;
    - v9check, paltime, the pace, the V9958 quiet check.
  - **The review against the datasheets, before the ROM reaches testers with real machines** (CLAUDE.md). Every new
    access is checked, with its page cited:
    - the V9990, against [DS]: the Y scroll in R#17-R#18 and R#21-R#22 at the blank, sprite bit 5, the raster bands that
      move with cam_y, v9_mapset's uploads during the round's change, and the layer-B and layer-A writes for the
      shutters, the van, the door and the car;
    - any changed OPL4 path, against the manual (docs/OPL4_MANUAL_INDEX.md) and the OPL4 reference ROM's practice;
    - the R800's waits.
  - **The notes** (mknotes45.py over test ROM 44's sent files, into SP/send45):
    - what to set up: a turbo R with a V9990 at 60h-6Fh, with an OPL4 and without one, and D4's start (the 2 key held
      at START);
    - what to look at on map 2: the colours, the rubble over the boots, the way down, the van's fight and its
      passengers, the texts between the rounds, no flicker, no missing piece;
    - how to report: the test number on the screen, the machine, the cartridges, a photo or a video, the round and the
      place;
    - "tested in emulation only".
  - A pre-release on GitHub (tag test-45) only on the user's order.

**m2u.**
- **The checklist:** MAP2_TRUTH's 161 IDs (robocop-arcade's build/archive/m2/arcade/MAP2_TRUTH.md, section 10), with the
  MSX2 edition's AUDIT_map2.md as the list of what it left open.
- **Beside it:**
  - every record's spawn tick;
  - every object's behaviour (arcade.md b.1-b.2);
  - every explosion's place and tick;
  - the texts;
  - a lost life and the continue.
- **The arcade's record:**
  - arcade.md's new verified facts go into docs/ARCADE_ANALYSIS.md, in a "Round 2" section: the van's timeline (T + 63,
    D, S, C), the lists' depth, the props, the lost life, the sounds by tick;
  - the new names go into analysis/*.sym and ghidra_seeds.tsv.
- A report only: its fixes are m2o's.

**m2l.**
- **The frames:**
  - the change in;
  - the start: the gun's draw, $4A at tick 4, the tune at 37, control at 38;
  - the pace by 5 s window against MAME runs m2n and m2q;
  - T, T + 63, D, S, S + 40 + 33 n, C, C + 41, C + 65, C + 111;
  - the change out.
- **The sound requests by tick** against sound.txt, with and without the MoonSound:
  - the tunes $35, $38, $3B and $3C;
  - the phrases $3E, $3F, $40, $45, $47, $48, $49, $4A, $4C, $4D, $4F;
  - the effects $06, $07, $08, $09, $0B, $0D, $0F, $10, $13, $16, $18, $19 + $1A, $25, $28, $2A, $30;
  - without the OPL4, MAP2_CMDS' PCM.

**m2m.** As C1 and C2 did for map 1:
- v9vsmame by (x, y) on m2c's courses;
- each scene's bank and each band at every cam_y;
- the HUD;
- every character, the props and the pickups;
- the hit flash on every type but $01;
- the fixes in the data, each previewed before it ships.

**m2o.**
- The fixes left.
- **Test ROM 46:**
  - every course of m2t's list;
  - the datasheet review of every access changed since test ROM 45;
  - the notes (mknotes46.py);
  - the main thread sends it as test ROM 45 was sent.
- Then the user's validation. The user's reports start fix rounds m2v, m2w and so on, with test ROMs 47 and up.

### 3.2 The fit checkpoint (FIT)

- **When:** after m2a's, m2b's and m2f's reports, before m2d.
- **What:** the main thread writes one ledger note. It sets the verified free banks (mkrom's report on main after m2a)
  against the measured need:
  - m2b's banks for the layers of the design that D2, or its default, picks;
  - m2f's cells for (i) or (ii);
  - the heads.
- **If it is short:** T7's order fills it, and m2d's brief names what it must do (ED's stub, ZX0 in v9_mapset).
- **If it is still short:** the main thread brings the figures to the user before m2d. No content is cut.

---

## 4. The tracks

### 4.1 Who owns which file (no two parallel steps on the same file)

| Files | The steps that edit them, in order |
|---|---|
| msx/ed209.asm | CR6; then m2d, ED's gate only, if the fit asks. m2j guards the van's jobs inside van.asm instead (engine.md E6) |
| msx/v9k/v9gate.asm | CR6, then m2t |
| tools/mkrom.py, msx/equ.inc | CR6 (its switch, I); then m2d and m2r (mkrom.py: D4's test-ROM switch) |
| tools/v9k/mkv9game.py, v9cls.inc | CR6 (CR4's reserves, I); then m2f, m2d, m2j, m2t |
| tools/v9k/cr4/, cr5/, cr6/ | CR6 only |
| Makefile | m2a, then m2d |
| msx/v9k/v9r.asm, v9ovf.asm | m2a, m2d, m2e, m2i, m2j |
| msx/v9k/v9ram.inc | m2a (with m2r's block), m2d, m2e, m2i, m2j. m2r writes only inside its block |
| msx/v9k/v9hud.asm | m2a, m2d, m2e, m2i |
| msx/v9k/v9boot.asm | m2a, m2d, m2e, m2r |
| tools/v9k/v9conv.py, v9layers.py, v9hud.py | m2b, then m2m |
| tools/v9k/v9scenes.py | m2b, m2d, m2m |
| tools/v9k/v9sprites.py, v9recut.py | m2f, then m2m |
| msx/van.asm | m2a (`vqn3`'s gate only), then m2j |
| msx/gameinit_far.asm | m2a (`fo_init`'s gate only), then m2r |
| msx/drum6.asm, solids.asm (far6.bin) | m2a (gates, and code moved under `if V9K`), then m2h |
| msx/enemies.asm, ramx.asm, bike.asm, bike2.asm | m2h, then m2t (enemies.asm's hooks) |
| msx/ram.inc | m2h; then m2r, only for st_carry after m2h's merge |
| msx/far2.asm, rsclr_far.asm, game.asm, rtext.asm, far7.asm | m2r |
| msx/vscroll_far.asm; tools/v9k/v9check.py, v9vsmame.py, mkv9view.py | m2e |
| msx/pvdp.asm, msx/pieces.asm | m2i |
| docs/ARCADE_ANALYSIS.md, analysis/*.sym, ghidra_seeds.tsv | CR6 (if it records record 48's trigger, I), then m2u |
| docs/V9990_PLAN.md | every step adds its own ledger section; the main thread merges them |

### 4.2 The far banks' room and the RAM

The far banks are V: test ROM 43's build, SP/v9k/cr5/build/rom/game_v9k_test43.far*.bin, 8,192 B a bank. Which V9990
source is in far30.bin and far32.bin is I (the `--far` order). Banks are named here by their build files: CR5's report
calls far.bin's bank FAR30 and far24.bin's FAR24 (their sizes match). The budgets are this plan's split (I).

| Bank (its sources) | Used / free (B) | Who may add, and how much |
|---|---|---|
| far.bin (msx/far.asm, with ed209.asm) | 8,129 / 63 | nobody: CR6's code is there |
| far2.bin (rsclr_far, gameinit_far, vscroll_far) | 7,276 / 916 | m2e up to 300, m2r up to 500 |
| far5.bin (bikevdp) | 8,148 / 44 | nobody: m2a's gates shrink it |
| far6.bin (the types: solids.asm, drum6.asm) | 8,151 / 41 | m2a frees 1 KB or more in V9K builds; then m2h, within that |
| far7.bin (rtext.asm, far7.asm, bike2.asm, pieces.asm) | 6,123 / 2,069 | m2r up to 1,000, m2h up to 500, m2i up to 500 |
| far24.bin (the gate's bank, CR5's FAR24) | 4,634 / 3,558 | CR6 first; then m2t, all but 500 |
| far30.bin (v9boot.asm, I) | 7,018 / 1,174 | m2a's page-0 moves first; then m2e up to 300 |
| far32.bin (v9front.asm, I) | 1,019 / 7,173 | m2a may take its room for one of the two banks below |
| the renderer's map 2 bank (m2a) | 6 KB or more free | m2d up to 2,000, m2e up to 1,500, m2i up to 2,500, m2j up to 1,500 |
| the flow's and the logic's map 2 bank (m2a) | 6 KB or more free | m2r up to 3,000, m2h up to 2,000, m2j up to 1,500, m2t up to 1,000 |

- A step that needs more asks the main thread, which moves code into a bank with room.
- At each merge, the merging step checks:
  - mkrom's far-bank sizes: no bank over 8,192 B;
  - tools/banklint.py;
  - tools/ramlint.py;
  - the stub lint.
- **The RAM:** each RAM include has one owner per stretch of work (4.1). m2a reserves a 64-byte block in v9ram.inc for
  m2r's texts' drawer. m2h fixes map 2's crowd RAM in its first commit.

### 4.3 The order: one agent at a time by default

**The default order, one agent at a time:**
1. CR6 (map 1, now);
2. m2b;
3. m2a;
4. m2c;
5. m2f;
6. FIT;
7. m2d;
8. m2e;
9. m2h;
10. m2r;
11. m2i;
12. m2j;
13. m2t (test ROM 45);
14. m2u;
15. m2l;
16. m2m;
17. m2o (test ROM 46);
18. the user's validation.

That is about 103 agent-hours (I).

**A second agent** runs only after the main thread has checked the weekly meter, before each start, and found room for it
(the user's rule on tokens). These pairs may overlap:

| Pair | Its rules |
|---|---|
| m2b beside CR6 or m2a | m2b takes no lane and shares no file |
| m2a beside CR6 | one lane at a time; none of CR6's files; m2a merges main after CR6 and repeats its checks before its own merge |
| m2f beside m2c | m2f takes no lane; mkv9game.py only after CR6's merge |
| m2h beside m2e | no shared file; one lane each at most |
| m2h2 beside m2k4 | no shared file (m2h2 touches nothing under msx/v9k/, the Makefile or tools/v9k/m2k*/); one lane each at most; both append to docs/V9990_PLAN.md's end and the main thread merges the two |
| m2i beside m2h2 | no shared file (m2i touches none of the logic's files, m2h2 nothing under msx/v9k/); renderlint_known.txt appended by m2i in its own commit; one lane each at most |
| m2r beside m2i | m2r's V9990 code in v9flow.asm (FAR34) and a new v9text.asm; small separate hunks only in v9r.asm, v9ram.inc, v9boot.asm, the Makefile, tools/mkrom.py; far7.bin's budget (4.2); one lane each at most |
| m2r beside m2i | far7.bin's budget (4.2); m2r's RAM only in m2a's block; one lane each at most |
| m2r beside m2i2 | as m2r beside m2i; m2i's G_RAM (2BE0h-2BFFh) cleared by v9b_rclr on every way into map 2; page 0's map 2 code is full (m2i); one lane each at most |
| m2r2 beside m2i2 | m2r2's code in FAR34 (v9text.asm, v9flow.asm), FAR30's shutters and the flow's files; none of m2i2's (v9ovf.asm, v9ovf.inc, v9draw.asm, v9hud.asm, FAR33, pvdp.asm, pieces.asm); small separate hunks only in v9r.asm, v9ram.inc, the Makefile and tools/mkrom.py; one lane each at most |
| m2r2 beside m2i3 | as m2r2 beside m2i2; in FAR30 m2i3 changes only v9hud.asm's wpi_n in place (4 B), m2r2 only its shutters' map-2 path; one lane each at most |
| m2r3 beside m2j | m2r3's code in FAR34 (v9text.asm, v9flow.asm) and rtext.asm; none of m2j's files (van.asm, v9draw.asm, v9ovf.asm, v9ovf.inc, FAR33, mkv9game.py, v9cv.py, mkv9map2.py, far6.asm, ramx.asm); small separate hunks only in v9ram.inc, the Makefile and tools/mkrom.py; one lane each at most |
| m2j3 beside m2r4 | m2r4's code in FAR34 (v9text.asm, v9flow.asm), v9boot.asm's m2x table and rtext.asm, none of them m2j3's; v9hud.asm in separate hunks (m2r4: the score's and STAGE CLEAR's; m2j3: the ENEMY bar's); small separate hunks only in v9ram.inc, the Makefile and tools/mkrom.py; one lane each at most |
| m2h3 beside m2j3 | no shared file but enemies.asm in separate hunks (the van's passengers, b7, are m2j3's); m2h3: the logic's files of its row; m2j3: none of them, nor shots.asm or weapons.asm; m2h3: never msx/v9k/, van.asm or far8.asm; one lane each at most |
| m2r5 beside m2j3 | m2r5's code in FAR34 and its own converter; none of m2j3's files (van.asm, v9draw.asm, v9ovf.asm, v9ovf.inc, v9van.asm, FAR33, v9hud.asm, mkv9game.py, mkv9map2.py); small separate hunks only in v9ram.inc, the Makefile and tools/mkrom.py; one lane each at most |
| m2r5 beside m2h3 | no shared file (m2h3: the logic's files; m2r5: FAR34, rtext.asm, v9quiet.tcl, its converter); one lane each at most |
| m2j4 beside m2r5 | no shared file (m2r5: FAR34, FAR30's closing, rtext.asm, far2.asm, gameinit_far.asm, weapons.asm's x_w_hud hook, v9quiet.tcl, tools/v9k/m2r*/; m2j4: van.asm, FAR33, v9hud.asm and v9r.asm only for the feet, m2k's tools, tools/v9k/m2j*/); small separate hunks only in v9ram.inc, the Makefile and tools/mkrom.py; one lane each at most |
| m2pf beside m2j4 | m2pf edits no product file (tools/v9k/m2pf/ and its ledger section only; its lab patches stay under tools/v9k/m2pf/); one lane each at most |
| m2h4 beside m2pf | no shared file (m2pf: tools only); m2h4: the logic's files of its row, never msx/v9k/ or van.asm; one lane each at most |
| m2h4 beside m2j4 | no shared file (m2j4: van.asm, FAR33, msx/v9k/, m2k's tools; m2h4: the logic's files of its row); analysis/*.sym and ghidra_seeds.tsv in separate lines; one lane each at most |
| m2k5 beside m2h4 | no shared file (m2k5: msx/v9k/ and the HUD's swap data; m2h4: the logic's files, never msx/v9k/); one lane each at most |
| m2k5 beside m2pf | m2pf edits no product file; one lane each at most |
| m2pf2 beside m2k5 | no shared file (m2pf2: the logic's files, never msx/v9k/; m2k5: msx/v9k/ and the HUD's swap data); one lane each at most |
| m2y beside m2pf3 | no shared file (m2y: the logic's files and RAM-patch sites, never msx/v9k/; m2pf3: msx/v9k/ and FAR33/FAR34's sources); both append to analysis/*.sym, docs/ROM_BUDGET.md and docs/V9990_PLAN.md's end; one lane each at most |
| m2tb beside m2pf3 | no shared file (m2tb: the Makefile and tools' entry points, never msx/ nor mkv9map2.py and mkv9van.py; m2pf3: msx/v9k/ and those two tools' data); m2tb needs no lane |
| m2tg beside m2tb | no shared file (m2tg: the gate's and the queues' sources, tools/v9k/cr4/ and mkv9game.py; m2tb: the Makefile, tools/v9k/map2.mk and tools' entry points, never mkv9game.py); m2tb needs no lane |
| m2tf beside m2tg | no shared file but msx/van.asm's VD_P0 line (m2tf's), msx/v9k/v9ram.inc and FAR34's room (each its own block; m2tf at most 1,500 B of FAR34); one lane each at most |
| m2ts beside m2tg | no shared file but msx/v9k/v9ram.inc and FAR34's room (each its own block; m2ts at most 1,500 B of FAR34, the part m2tf left unused); the lines under STAGE CLEAR in the gate's count stay m2tg's; one lane each at most |
| m2ts2 beside m2tg2 | no shared file but msx/v9k/v9ram.inc and FAR34's room (each its own block; m2ts2 at most 1,350 B, m2tg2 at most 1,000 B); v9gate.asm is m2tg2's; one lane each at most |
| m2t45 beside m2dr | no shared file (m2t45: tools/v9k/m2t45/ and its ledger section, no product file; m2dr: its ledger section, tools/v9k/m2dr/, and only the product files of a fault it fixes, merged after test ROM 45 is sent); one lane each at most (m2t45 lane a, m2dr lane b) |
| m2mk beside m2fix | no shared file (m2mk: the Makefile, tools/v9k/map2.mk, tools/v9k/m2f/, the ROM builder, msx/equ.inc's V9_TESTID; m2fix: map 2's flow code under msx/v9k/ and tools/v9k/m2fix/); m2mk needs no lane, m2fix lane a |
| m2l, m2m and m2u | reports; m2l's and m2m's fixes only in files no other running step holds |

- At most two openMSX instances in all, taken through tools/emulock.py with `--wait`.
- When two overlapping steps merge, the second to merge first merges main, then runs make rom + make test and its own
  checks again (merge only built branches).
- The main thread runs tools/agentwatch.py beside every agent (thirty minutes with no change wakes it), and a capped
  `caffeinate` while agents run unattended.

### 4.4 The critical path

With the pairs above, the longest chain is about 68 agent-hours (I):
- m2a and m2c beside m2b and m2f;
- then FIT, m2d, m2e, m2i, m2j, m2t, m2u, m2o.

m2h and m2r run beside m2e and m2i.

**The user's inputs on the path:**
- D2's previews come from m2b, four steps before m2d needs them (the default order);
- D3 and D4 before m2r;
- D1 before m2j;
- the validation after test ROM 46.

Each has its default (2.1): a missing answer stops nothing.

---

## 5. Now: before and in the first wave

**Before it (the main thread):**
1. Done (2026-12-12): this plan is docs/V9990_MAP2_PLAN.md on main, pointed to from docs/V9990_PLAN.md and CLAUDE.md, so
   every map 2 branch carries it. Each step's ledger section still goes into docs/V9990_PLAN.md.
2. Done (2026-12-12): the survey's scripts and logs are in MAIN/build/archive/m2p/runs/, since SP can be cleared by a reboot. That covers
   SP/v9k/mp2_runs/rom/py/*.py and the .inc and .log files beside them. It also covers SP/v9k/mp2_runs/arcade/m2lines.py,
   m2lines*.txt and *.log, and every file under 5 MB in arcade/walk/m2n and m2q (cfg, keys, pace, sound, timeline,
   trace, run.log, v9k_scroll, v9k_sprites). The snapshots and the .bin dumps stay out. MAME's pictures never go into
   git. This pass may edit only the plan and the briefs, so it did not copy them.
3. Done (2026-12-12): section 3's taken names are in SP/v9k/mp2_used_names.txt.
4. Run tools/agentwatch.py beside each agent.

**The first wave:**
- **m2b, map 2's pictures:** build/archive/m2b/BRIEF_m2b.md. Clone SP/v9k/m2b, branch m2b from main's head (86650c5
  now). It takes no lane, so it may run beside CR6 if the weekly meter has room; otherwise it runs right after CR6.
- **m2a, the room:** build/archive/m2a/BRIEF_m2a.md. Clone SP/v9k/m2a, branch m2a from main's head when it starts. By
  default it starts after CR6's merge, since it shares the lanes and the build with CR6. It runs beside CR6 only if the
  weekly meter has room, and then under its brief's CR6 rules.
- **Next:** m2c, once m2a is merged. Its brief is written then, with CR6's and m2a's merged state in view.

---

## 6. Risks (I unless marked)

1. **The colours of the upper street:** 47-49 in a window (V), against 15 a bank. If no design holds K3b's guards there,
   the scenery's colours give way before the characters' (the user's "characters first"), with previews.
2. **The characters' colours under T1:** map 2's sprites show up to 93 colours (V, engine.md), and T1 leaves them two
   banks. If they do not hold, T1 falls to another design (T12, D2).
3. **The van's arena:** no way may keep the arcade's depth at a cost the lines and the pace allow. Way B's canvas cost 4.4
   pictures a second on ED-209 (V, K4h). Way A costs register writes but moves the arena's props. m2b measures both.
4. **The pace:** the engine report's estimate is 20-28 pictures a second in the busy stretches. The arcade runs 20.29
   ticks a second in the 5 s before T (V: MAME run m2n's pace.txt).
5. **The ROM:**
   - With every MSX2-only blob out, 36-37 banks are free; without ED, 28-29; m2a's far banks take 1-2 of them (V for the
     sizes).
   - The need, 18-25 for (i) or 38-42 for (ii), is a forecast until m2f's count.
   - T7's order is the reserve, and FIT decides before m2d.
6. **Page 0:** if m2a cannot free 1.5 KB, map 2's drawers live in the far bank, at the cost of a bank switch a picture.
7. **The far banks:** four of them have under 100 bytes free (V, 4.2). Parallel steps can each fit and still overflow
   when merged, so each merge checks every bank.
8. **The way down:** the MSX2 edition's camera waited about 2,000 ticks at x 512 in a lab scene (CM-02, V there). It is
   unknown here; m2c checks it.
9. **The vertical camera's hold under V9K** (`cya_held` on the V9938's drawn rows): m2c checks; m2e splits it.
10. **obj_ed and obj_boom** key on ED_PH, which is the van's phase on map 2. No map 2 picture of the van's fight, and no
    explosion on map 2, is trustworthy before m2i.
11. **The raster swaps under a vertical camera:** more bands, each in a true blank (TM2D's rule for real chips), and their
    cost on the R800.
12. **CR6 shares files and lanes** (section 0). A late fix round on map 1 moves the test ROMs' numbers and the baselines
    of every map 2 step running then.
13. **The real machines:** the testers' V9990s and OPL4s. The datasheet review in m2t and m2o follows the datasheets'
    rules, as on map 1, and their reports come once the test ROMs reach them.

---

## 7. The review's points (2026-12-12) and where they are answered

| # | The point | Where |
|---|---|---|
| 1 | Step names m2n, m2q (MAME runs), m2b, m2g (gate scenes) taken | Section 3's names: the steps renamed m2r, m2t, m2u, and fix rounds from m2v. m2k and m2s were found taken too. The list for mp2_used_names.txt goes to the main thread (5, item 3) |
| 2 | CR5's files; baselines after CR5's merge | CR5 is merged (86650c5, V). m2a and m2b branch from it. CR6, now running, takes CR5's place in section 0, 4.1, 4.3 and m2a's brief (its files barred; the merge of main and the checks again) |
| 3 | T1 and T2 in the arena | T2's order and its Ways A and B; T1's condition (3); m2b's brief, section 3b |
| 4 | D2 before m2d and m2e | D2 and its default with the rework costs; the table's dependencies |
| 5 | obj_boom on map 2 | m2i; 1.2 |
| 6 | obj_slots' map 2 runs | m2i, m2h's first commit; m2i after m2h's merge |
| 7 | E9 | T12; m2f, m2d; T1's cost and condition (1) |
| 8 | The fit | 1.2, T7's order, FIT (3.2), m2f's count before m2d, m2d's ED stub and ZX0 |
| 9 | The poison run on map 2 | m2a's round-2 lab start; m2c's poison check; m2d after it |
| 10 | The datasheet review and the testers' notes | 1.3 item 7, m2t, m2o |
| 11 | The plan in git; the survey's runs | Section 5, items 1-2 (the main thread, or m2a's first commit). The copy is the main thread's: this pass may edit only the plan and the briefs |
| 12 | `v9b_fend` and `round_map` | m2d |
| 13 | The far banks' bytes | 4.2; m2a's two banks and far6.bin's room |
| 14 | The RAM includes | 4.1, 4.2; m2a's block for m2r |
| 15 | D4's start | m2r |
| 16 | ed209.asm's owner | 4.1; m2j (E6) |
| 17 | List 4's explosions and HELP; the police car | T1; m2i; m2b's previews |
| 18 | The bit-5 rule from the datasheet | T1's facts marked I until [DS]; m2b's brief cites [DS] |
| 19 | The test ROMs' missing checks | 1.3, m2t, m2o |
| 20 | Send the test ROM at once | m2t, m2o |
| 21 | Deadlines and defaults | 2.1; 4.3 (agentwatch) |
| 22 | m2a's five smaller points | BRIEF_m2a.md |
| 23 | One pace reference | 1.1, T5, Risk 4 |
| 24 | Item 18, the doorway thugs | 1.1, T3, m2h, m2t |
| 25 | RoboCop's frames on map 2 | m2f |
| 26 | ARCADE_ANALYSIS and the names | m2u |
| 27 | One agent at a time | 4.3 |
| 28 | m2b's VRAM maps and df | BRIEF_m2b.md, sections 5 and the rules |
