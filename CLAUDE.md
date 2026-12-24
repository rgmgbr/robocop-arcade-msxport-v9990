# Project rules (ROBOCOP arcade → MSX turbo R + V9990 edition)

The shared rules are in the workspace's CLAUDE.md (`msxports/CLAUDE.md`): preservation, credit,
non-commercial, tools, target, conventions, working method. This file adds what is specific to this
edition, including the two workspace rules the user set aside for it.

## Phase
- Feasibility study done 2026-11-30 (`docs/V9990_FEASIBILITY.md`): feasible in the V9990's P1 mode.
- The edition started 2026-11-30 as a fork of robocop-arcade-msxport's main after release 1.0.0 (6387615;
  its code is release 1.0.0's, tag v1.0.0 = 2e1c152 there). Plan and steps: `docs/V9990_PLAN.md`.
- The docs inherited from the fork point (RELEASE_v1.0.0.md, FULL_PORT_PLAN.md, HANDOFF.md, ITCHIO.md, ...)
  describe the MSX2 edition: they are its history, not this edition's state.
- **Map 1 is finished** (the user, 2026-12-12, on test ROM 42: "ficou excelente, muito próximo! podemos dar como
  encerrado o mapa 1 finalmente!"). Its standard is the bar for every later map:
  - the pictures as the arcade's, with the colours nearest the arcade;
  - the HUD at the arcade's places;
  - every enemy the arcade shows, none left out, never over 16 sprites a line, no flicker;
  - the arcade's timing and sound;
  - the round's change and the front;
  - a test ROM checked on every course, validated by the user.
- **Map 1 stays closed as test ROM 44 has it** (the user, 2026-12-12, after CR6: "Estamos gastando orçamento demais para
  uma diferença muito pequena no mapa 1 que ja estava fechado").
  - The known difference: the last gunman up high at the street's end (record 48) comes only once another gunman up high
    is shot. With four of them under the HUD's top group, his lines would pass 16 (CR6).
  - A small difference on a closed map goes into the notes' known differences, not into a new step.
- **Map 1 is the standard of how every map drives the hardware** (the user, 2026-12-20: "todos os mapas precisam seguir os
  padroes que conseguimos no mapa 1 como referencia para o restante de TODOS os outros mapas, incluindo os bonus stage").
  - Map 1 and the front are what real machines have shown right (test ROMs 35 to 39). The later maps were checked in openMSX
    only, and test ROM 56 was broken on a real machine from map 2 on: the V9990's write mask, mended on the front in
    test ROM 35, had never been carried to the code written after it, and openMSX shows no difference.
  - The standard, rule by rule with its sources: `docs/HW_V9990.md` (the picture) and `docs/HW_OPL4.md` (the sound). Read
    them before writing code that touches the V9990, the OPL4 or the way from one round to the next. A way of driving a
    chip that map 1 does not use needs the maker's manual or the reference game behind it, in writing, and is told to
    the user as not yet seen on a real machine.
  - What a real machine shows wrong is mended on every map at once, with a check that refuses it from then on.
  - The checks: `make test`, and the runs of tools/v9k/hv1, hs1 and hr1, which put the real chips' rules into openMSX.
    Every test ROM passes them before it is sent.
  - A round asks the two chips for nothing that no real machine has shown: tools/v9k/sim/kinds.py (docs/HW_V9990.md
    rule 21). A new kind of access is done in a proven way, or listed there with its reason and told to the user.
- **One map at a time** (the user, 2026-12-12: "nunca iremos pular os mapas enquanto nao estiverem finalizados").
  - A later map is never surveyed, planned or built before the current one is finished.
  - Speed comes from more work on the current map only.
  - **The port goes on past round 5** (the user, 2026-12-22, whose own test of round 5 is still to come and with no real
    machine at hand for a while: "Que tal continuarmos o port baseando nas regras de desenho do mapa 1 e OPL4 validados no
    hardware"). Still one round at a time, each finished with its test ROM before the next is looked at. A fault that the user
    or a player tells of round 5, or of any round, goes first.
  - Every new round drives the V9990 and the OPL4 by map 1's rules from its first drawing (the standard above), and its test ROM's
    notes say which rounds no real machine has shown yet.
  - Round 5, the narcotics factory (the code's map 3, the user's "mapa 5"), is whole since test ROM 57 and waits for the
    user's test. Its plan: `docs/V9990_ROUND5_PLAN.md`.
  - Round 6, the second shooting range (the user's "mapa 6"), is the bonus round's own code: step R6 of
    `docs/V9990_PLAN.md`, test ROM 64. It waits for the user's test too.
  - Round 7, the OMNI headquarters (the code's map 5, the user's "mapa 7"), is whole since test ROM 65 (66 mends its last fight) and waits for the
    user's test. Its plan: `docs/V9990_ROUND7_PLAN.md`; its known differences: test ROM 66's notes.
  - Round 8, the inside of OMNI's building (the code's map 6, the user's "mapa 8"), is whole since test ROM 67 and waits for the
    user's test. Its plan: `docs/V9990_ROUND8_PLAN.md`; its known differences: test ROM 67's notes.
  - Round 9, OMNI's tower (the code's map 7, the user's "mapa 9"), the last one, and the arcade's ending are whole since test ROM
    68 and wait for the user's test: the whole game can be played, from START to THE END. Its plan:
    `docs/V9990_ROUND9_PLAN.md`; its known differences: test ROM 68's notes.
- **Map 4, the junk yard (round 4), is finished as test ROM 56 has it** (the user, 2026-12-19: "a rom 56 ficou perfeita.
  continue o port para o proximo nivel"). Its plan and steps: `docs/V9990_MAP4_PLAN.md`; its known differences: test ROM 56's
  notes.
  - Since then, on the user's order of the same day ("sim corrija"): its police car's light turns and its blue and grey
    thrown men keep their colours (docs/V9990_PLAN.md, FX58).
- **The bonus round is finished as test ROM 54 has it** (the user, 2026-12-18: "está perfeito a rom 54. vamos prosseguir o port
  para finalizar o proximo estágio, o ferro-velho"). Its plan and steps: `docs/V9990_BONUS_PLAN.md`; its known differences: test
  ROM 54's notes.
- **Map 2 is finished as test ROM 53 has it** (the user, 2026-12-18: "esta tudo perfeito na rom 53. por que nao
  começamos o bonus stage logo?"). Its plan and steps: `docs/V9990_MAP2_PLAN.md`.
  - Test ROM 53's notes list its known differences: rare pictures past 16 sprites a line in the van's fight, a waiting
    thug that comes into view inside the screen, the doorway thugs whose door has scrolled away.
  - Later fixes for them were built and set aside (m2apt, m2dor, m2lim, m2fin, m2saf: docs/V9990_PLAN.md's ledger). They
    come back only if the user asks.

## The user's decisions (2026-11-30)
- **The target: an MSX turbo R (its R800) with a V9990 at I/O 60h-6Fh, and nothing else.** No MSX2 or
  MSX2+ path and no V9938/V9958 drawing; the turbo R's own V9958 shows only a message. This is the
  user's exception to the workspace's "MSX2 baseline" rule, for this edition only.
- **Our tests in openMSX only.** The user owns no turbo R and no V9990. The user validates candidates in their
  own openMSX (FS-A1GT with the gfx9000 extension). Because openMSX does not model the V9990's waits
  and timing, the code follows the V9990's datasheet where openMSX would not need it, and the OPL4's
  (YMF278B) likewise.
- **Players with the real hardware** (the user, 2026-12-01): from the test ROM with map 1 complete and the front, the
  user sends test ROMs to players who own a turbo R with a V9990 and an OPL4, to test on real hardware. Before such a
  ROM goes out, its V9990, OPL4 and R800 accesses are reviewed against the datasheets, and its notes tell those
  testers what to set up, what to look at and how to report. Until their reports come, the README and every
  release's notes say "tested in emulation only".
- **This repository** is the edition's own: github.com/rgmgbr/robocop-arcade-msxport-v9990, public since
  2026-12-01 (the user's order). Test ROMs for testers go out as its GitHub pre-releases (tag test-N on the commit
  the ROM was built from), with the testers' notes. Never mix it with robocop-arcade-msxport.
- **The HUD as in the arcade:** its layout and places over the play, in its own colours (raster palette swaps).
  The window is **layout A** (the user, 2026-11-30, from K3b's previews): the arcade's visible lines 28-239;
  the HUD's top group at the top of the screen (20 lines lower on the play than in the arcade), the bottom
  group (POWER, ENEMY) at its place.
- **The crowds: every enemy the arcade shows**, with none of the MSX2 edition's caps. Flicker stays barred (zero
  glitches).
- **No character is ever left out** (the user, 2026-12-02: "Não podemos deixar isso acontecer", after enemies vanished
  with map 1's second wave under rule (c); of the three options after K4e the user chose option 1, "1"):

  > When the crowd would pass 16 sprites on a line, the next enemy waits out of the window until there is room (one dies
  > or moves away). Every character is shown, in its own colours, without flicker; in those moments the crowd is a little
  > smaller than the arcade's. It is the rule for every map.

  Rule (c) is gone for characters (RoboCop, the enemies, the hostages): none leaves the picture. The props as before (the
  user's "C e b" of 2026-12-01): (b) only for still props whose colours hold in the scene's shared layer-A bank, any
  other prop (c), with hysteresis so that nothing blinks. The gate is built for map 1 (K4f, msx/v9k/v9gate.asm); each
  later map gets its own step. Not chosen: the skyline giving colour (option 2), flicker (option 3).
- **The street's backlog at its end** (the user, 2026-12-12: "(1) O ED-209 espera"). The thugs still waiting when the
  street ends come in before ED-209, and ED-209 waits until they are gone. Its fight stays without street thugs, as in
  the arcade, so ED-209 comes later than the arcade's by that time.
  - Not chosen: (3), the scroll held while thugs wait.
  - Rejected: (2), the backlog after ED-209 is destroyed. The user: "NENHUM inimigo deve aparecer apos a morte do
    ed-209. ele é o boss. Morreu a fase encerra".
  - So no enemy comes in at or after a boss's death. Its death ends the round, as in the arcade.
  - Before this, those thugs never came, because the round ended first.
- **The dead stay sprites** (the user, 2026-12-12: "Continuam como sprites com ate 3 bandidos ao mesmo tempo"). This was
  their answer to CR3's previews of the dead drawn into layer A: no colour of a body was exact in the scenes' banks, so
  the skin went dark brown and the green jacket khaki.
  - The street shows up to three walkers at once. Four never fit while the dead lie as sprites: 18-19 a line on their
    band.
  - Not chosen: the dead in layer A with a raster palette swap on their lines.
- **The title screen: the MSX2 edition's, unchanged.** It is frozen.
- **The sound:** the MSX2 edition's engine (the study's recommendation; the user did not change it), plus
  **OPL4 support** (the user, 2026-11-30: "vamos incluir o suporte ao OPL4"): with an OPL4 cartridge
  (MoonSound or compatible) found at power-on, the arcade's YM3812 music plays on the OPL4's FM and its OKI
  samples on its wavetable; without one, the MSX2 edition's sound. It is optional, never a requirement.
- **The OPL4's levels** (the user, 2026-12-12, after test ROM 39 ended the real OPL4's silences): the music at the
  chip's own level (msx/equ.inc OPL_BAL 0: F8h -9 dB, the reset's, the carriers as the arcade wrote them), louder against
  the voices and the effects than in the arcade. The voices and the effects are already at full scale, so the arcade's
  balance would need the music lower again: test ROM 39's levels stay.

## The MSX2 edition (upstream)
- robocop-arcade-msxport (msxports/robocop-arcade) stays the edition for every MSX2, MSX2+ and turbo R.
- This repository shares its history up to the fork point. Fixes to the shared logic come over by
  merging or cherry-picking from the remote `upstream` (tags are not fetched). Nothing of this edition
  goes back there unless the user asks.

## The original
- ROBOCOP, © 1988 Data East Corporation, licensed from Ocean Software Ltd.; RoboCop TM & © 1987
  Orion Pictures Corporation (its title screen). MAME 0.289 driver `dataeast/dec0.cpp`, set
  `robocop`, "Robocop (World, revision 4)".
- The user's set lives in `arcade/robocop.zip` (git-ignored; a copy of robocop-arcade's). Never commit
  the set or anything extracted from it.

## Mandatory tools
- The arcade's code: REA MCP with the Ghidra provider, raw-binary mode (main CPU MC68000,
  `68000:BE:32:default`). The sound and protection CPUs' listings come from MAME's own disassemblers
  (`make dasm`), as in robocop-arcade.
- The original's run time: MAME 0.289 from Homebrew core, headless through the Makefile and `tools/*.lua`.
- The MSX side: MSX-AI MCP with headless openMSX (`msx_local_*`), the Panasonic FS-A1GT and FS-A1ST with
  openMSX 22's installed `gfx9000` extension. Only installed machines and extensions.
- The turbo R reference: the MSX turbo R Technical Hand Book (ASCII; a scan, Japanese, images only) in
  reference/MSX-turboR-Technical-Handbook (`make reference`; git-ignored, never commit it). Its English index with
  page numbers: docs/TURBOR_HANDBOOK_INDEX.md; read it in the 10-page chunks under pages/.
- The V9990 reference: Yamaha's V9990 datasheet (the E-version on map.grauw.nl) and openMSX's
  src/video/v9990 source, as the study cites them.
- The OPL4 reference. The user, 2026-12-06: the emulator gives a false sense that things work; follow references that
  work on real machines, the manual and a ROM.
  - **The manual:** Yamaha's YMF278B (OPL4) Application Manual (1994; a scan in English, 71 pages) in
    reference/YMF278B-OPL4-Application-Manual. It is git-ignored: never commit it. manual.txt beside it is its OCR,
    for grep. Its index, with page numbers: docs/OPL4_MANUAL_INDEX.md.
  - **The datasheet:** build/archive/rh1/ocr/ymf278b.txt.
  - **The OPL4 reference ROM:** a game known to play right on real turbo R + V9990 + OPL4 machines, in
    reference/opl4-reference-rom (git-ignored). Its OPL4 code is the model for ours wherever the manual leaves a choice.
    Never commit it or anything from it, and never name it in the repository (as with the V9990's reference game).

## MAME gotchas
- Headless on macOS needs `SDL_VIDEO_DRIVER=dummy SDL_AUDIO_DRIVER=dummy` and the input providers
  set to `none` (Makefile `MAMEENV`, `MAMEHEADLESS`). Every run carries `-seconds_to_run` as a cap.
- Keep a Lua notifier subscription in a global; held by a local, it is garbage-collected.

## Deadlines
- Every wait has a deadline (the user's order, 2026-11-21): gate queues are waited for only with
  `tools/gate/gqwait.py`; shell waits carry a cap; the main thread runs `tools/agentwatch.py` beside
  each agent (thirty minutes with no change wakes it).

## Conventions
- Names and comments: `analysis/*.sym` → `analysis/ghidra_seeds.tsv` (inherited from robocop-arcade; the
  same game). New names found here go here, and to robocop-arcade when they matter there.
- Findings ledger: `docs/ARCADE_ANALYSIS.md` for the arcade; the V9990's facts go into
  `docs/V9990_PLAN.md`'s ledger section, verified facts apart from inferences.
- The ROM's files are named `ROBOCOP_ARCADE_V9990_*`, so they are never mistaken for the MSX2 edition's.
