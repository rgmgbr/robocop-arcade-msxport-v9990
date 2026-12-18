# Map 4, the junk yard, on the V9990: the plan (2026-12-18)

The user, 2026-12-18, on test ROM 54: "está perfeito a rom 54. vamos prosseguir o port para finalizar o proximo estágio, o
ferro-velho". The bonus round is closed as test ROM 54 has it (docs/V9990_BONUS_PLAN.md).

Map 4 here is the arcade's round 4 and the code's map 4. This plan goes from the bonus round's last text to map 4's end, and
nothing past it: after map 4 this build ends the game as it does after the bonus round today (the record's name entry, then the
front). The next round is planned only once the user closes this one.

Marks: **V** verified (code, tables, runs), **I** inferred. W = ~/msxports-work/v9k.

**State:** the plan's first version, with what is known before the surveys. Steps jy1 and jy2 measure the rest; section 3 (the
design) and the building steps are completed from their reports.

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

## 3. The design

To be written from jy1's and jy2's reports. Decided already:

- **Room first, from data nobody sees:** the V9958 pictures above go before anything else. No content is cut, and maps 1 and 2 and
  the bonus round keep their bytes.
- **A map's V9990 data is packed in the ROM** and unpacked when the map starts, into the V9990's VRAM and the turbo R's free RAM. Map 4
  is the first; the format must serve the later maps too, which would not fit raw.
- **Few and large steps.** Map 2 took more than fifty small ones. Here each building step ends with something that runs.
- **The proof is the picture:** MAME's captures against ours at the same state, at places and moments nobody chose by hand.

## 4. The steps

| Step | What | After | Runs |
|---|---|---|---|
| **jy1** | The arcade's round 4 measured: MAME runs (a clear, every enemy alive, deaths), the layers, the order, the objects and their cells, the lines over 16, the key ticks, the pace, the sounds, the screens' changes frame by frame; the list of what our rules cut or simplify | - | MAME |
| **jy2** | The engine and the ROM: where a map plugs in and what map 4 needs there; the room made and proven; the way from the bonus round into round 4; map 4's rules running to the clear, still undrawn; the 4 key | - | lanes a, b |
| later | The pictures' conversion; the drawing; the crowd gate, the boss and the end; the checks; test ROM 55 | jy1, jy2 | |

Their briefs: build/archive/jy1/ and build/archive/jy2/ (iCloud).

## 5. What each step found

Each step adds its section at the end of docs/V9990_PLAN.md; the plan here keeps only what changes the design.
