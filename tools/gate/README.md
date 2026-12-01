# The gate

Every step of the port passes the same gate: the same runs in openMSX, on the same five machines,
with the same seeds, read by the same analysers. This folder is that gate. It was the harness of
test89-test92's gates (build/archive: w2/gates89, w3/gates90, hold38), copied from folder to folder
with its RAM addresses written as numbers; here every address comes from the ROM's labels, the
folders are passed in, and each analyser ends with one line, `PASS <gate>: <numbers>` or
`FAIL <gate>: <numbers>`.

- `gate.tcl` (with `tl.tcl`, `probes.tcl`, `tr.tcl`, `cheat.tcl`, `boss.tcl`, `queue.tcl`): the runs, in openMSX.
  `boss.py` (b6c) reads the boss scene's logs.
- `*.py`: the analysers (stdlib; only `frames.py` runs tools/checkframe.py, in `~/.venvs/msxports`).
  `palseq.py` (the palette each map shows, from the timing logs) and `texts.py` (READY? on every map as
  on map 1, from the cheat chain's dumps) came with map 2's look (2026-11-14).
- `report.py`: a whole gate as one table, `gate.md`. `negctl.py`: the negative controls.
- `ref_test92.tsv`: test92's numbers and its front's hashes (negctl.py's controls run on test92's run).
  `ref_r1.tsv`: room r1's (2026-11-14, openMSX 21.0; build/archive/m2/room/r1.md).
  `ref_a5_omsx22.tsv`: main's build at F5a's a5 on **openMSX 22.0**, the MCP's version since
  2026-11-14 (build/archive/m2/omsx22/omsx22.md). A gate never compares runs of two openMSX versions:
  their fine timing differs.
  `ref_f1_omsx22.tsv`: main's build after map 1's fidelity step (8f98737, game_f1.rom 11cd151f...,
  openMSX 22.0; build/archive/m2/m1fid/m1fid.md).
  `ref_t95_omsx22.tsv`: main's build after map 2's look (193f562, game_t95.rom 84a76880..., openMSX
  22.0; build/archive/m2/look/look.md, run build/m2/look/gate_t95).
  `ref_test93_omsx22.tsv`: test93 (eb6121d, game_h1.rom ba42f159..., openMSX 22.0;
  build/archive/m2/punch/punch.md, run build/m2/punch/gate_h1).
  `ref_fid2_omsx22.tsv`: main's build after the fidelity step fid2 (0fa33b3, game_t3.rom a102a38d...,
  openMSX 22.0; build/archive/m2/fid2/fid2.md, run build/m2/fid2/gate_t3): Difficulty Hard and the
  round's draw change every scene's course from test93's; the reference of the steps after it.
  `ref_e40_omsx22.tsv`: main's build after a8-a9's merge and the holster's revert (dc2d770, game_e40.rom
  57d6960d..., its cheat build afed132d..., openMSX 22.0; build/archive/m2/f5/b12.md, run
  build/m2/f5/b12/gate_e40, its same-logic records `rec` there with their traces in trace_e40): every
  run's ticks, pictures, holds and raster log a9's own (gate_a9) VBL for VBL, the banks' numbers aside.
  `ref_b1_omsx22.tsv`: main's build after round 2's first step (3a455db: fx_cmd's own bytes, a10's
  line loader, b1; game_b1.rom 2eedc12a..., its cheat build e5c42422..., openMSX 22.0;
  build/archive/m2/f5/b12.md, run build/m2/f5/b12/gate_b1, its records with their traces in trace_b1):
  map 2 parts from e40's at tick 191/196 on purpose (record 2's doorway thug kept), maps 1 and 5 at
  known VDP gates, map 3 the same over every tick.
  `ref_b2_omsx22.tsv`: main's build after round 2's second step (6a4b02e: room r2, b2's hostage pairs;
  game_b2.rom 53359a4e..., its cheat build 387cbf1a..., openMSX 22.0; build/archive/m2/f5/b2.md, run
  build/m2/f5/b2/gate_b2, its records with their traces in trace_b2): map 2 parts from b1's at tick
  199/204 on purpose (the first taker), maps 1 and 5 at known VDP gates, map 3 the same over every tick;
  map 2's speed 9.8-17.6 % under b1's with the pair on screen (the taker's VDP work: to be cut).
  `ref_b3_omsx22.tsv`: main's build after round 2's third step (ba068fc: the pair's feeding cut, the
  pair's look, T1-06, T1-10's street arc; game_b3.rom e8dd8297..., its cheat build 0a92e78a..., openMSX
  22.0; build/archive/m2/f5/b3.md, run build/m2/f5/b3/gate_b3, its records with their traces in
  trace_b3): maps 3 and 5 the same over every tick, map 1 parted at known VDP gates, map 2 at the
  camera's y gate.
  `ref_b3b_omsx22.tsv`: main's build after round 2's fourth step (8930b84: a mover's job inside the
  V9938's page build, the chainsaw thug, the feeder's freeze fixed; game_b3b.rom bf674e2c..., its cheat
  build ea5e0c03..., openMSX 22.0; build/archive/m2/f5/b3b.md, run build/m2/f5/b3b/gate_b3b, replays of
  b3's records in trace_b3): maps 3 and 5 the same over every tick, map 1 parted at known VDP gates, map 2
  at tk_fl (the Expert) and where the chainsaw thug spawns (the HB-F1XDJ, on purpose); map 2's speed -9.5 %
  under b3's (the mover's jobs inside builds: accepted, the plan's b3b review).
  `ref_b4_omsx22.tsv`: main's build after round 2's fifth step (e80a810: the taker's turn, tk_fl masked,
  bw_r's left clip, the ledge thrower up high; game_b4.rom f9d5a03f..., its cheat build 9eed20cc...,
  openMSX 22.0; build/archive/m2/f5/b4.md, run build/m2/f5/b4/gate_b4, replays of b3's records in
  trace_b3): maps 3 and 5 the same over every tick, map 1 parted at bm_on, map 2 at cam_y (the drop's row
  jobs wait for the taker's job).
  `ref_b4b_omsx22.tsv`: main's build after round 2's sixth step (d88f970: the solids of ROM maps, map 2's
  crates, drums, pickups and bars, weapon 2's logic, W2-07; game_b4b2.rom 62c23a47..., its cheat build
  692af4b0..., openMSX 22.0; build/archive/m2/f5/b4b.md, run build/m2/f5/b4b/gate_b4b2, replays of b4's
  records): map 3 the same over every tick, map 1 parted at known VDP gates (417, 465), map 2 at tick 1 (the
  solids' states) and map 5 at W2-07 (the HB-F1XDJ, 406), both on purpose, map 5 at bm_on (the Expert, 107);
  m2s 225 frames (he stays at the bar without a punch).
  `ref_b4c_omsx22.tsv`: main's build after round 2's seventh step (b56855d: the stack under the interrupt
  routine, CE52h-CFCEh; the solids' own greens; weapon 2's shot as two sprites and its HUD icon;
  game_b4c.rom 75db1714..., its cheat build 0a52b80a..., openMSX 22.0; build/archive/m2/f5/b4c.md, run
  build/m2/f5/b4c/gate_b4c, replays of b4b's records): map 3 the same over every tick, map 2 the same over
  every tick on the HB-F1XDJ; the others parted at bm_on (known VDP gates); e_m5 17 % fewer ticks/s from
  54 s on its course after bm_on (one page build 0.75 s at 66.21 s).
  `ref_b4d_omsx22.tsv`: main's build after round 2's eighth step (68a557a: the chainsaw thug's free layouts and
  orange suit, RoboCop's head-down pose for a hostage's death; game_b4d.rom 89ecb9d6..., its cheat build
  b526ccc4..., openMSX 22.0; build/archive/m2/f5/b4d.md, run build/m2/f5/b4d/gate_b4d): PASS, 21 gates; all 8
  same-logic replays the same as b4c's over every tick; the reference of round 2's steps after it.
  `ref_cf2_omsx22.tsv`: main's build after characters first's A and D (b6ed4ca: characters first in the sprite
  table, the projectiles past its 32 entries drawn by the VDP; game_i2.rom c58bfa6a..., its cheat build
  bf4c326c..., openMSX 22.0; build/archive/m2/cf/cf2i.md, run build/m2/cf/cf2i/gate_i2, replays of b4d's
  records): every picture exact. e_n3, x_n3 and x_n5 are the same as b4d's over every tick. The others part at A
  and D's VDP gates (bm_on; sl_blk on e_n2), so the speed, holds and stops are this run's own. The reference of
  cf3a.
  `ref_cf3_omsx22.tsv`: main's build after characters first's B (66a22b7: map 1's palette R3, the texts' edge
  kept; game_t3.rom 7064068b..., its cheat build 07bf2b82..., openMSX 22.0; build/archive/m2/cf/cf3a.md, run
  build/m2/cf/cf3a/gate_t3): every picture exact. Map 1's same-logic replays of main's records differ at tick 1
  on MAPRAM's tile numbers (R3's conversion numbers stage 1's tiles anew; masked, they part at bm_on); the
  time-scripted walks take other courses from 24.4 s, so the speed, holds and stops are this run's own. The
  reference of cf3b and b4e.
  `ref_b4f_omsx22.tsv`: main's build after b4f (f2447aa: D draws weapon 2's shot on map 2; game_b4f.rom 8163331d...,
  its cheat build c9c142e8..., openMSX 22.0; build/archive/m2/f5/b4f.md, run build/m2/f5/b4f/gate_b4f). Its verdict
  against ref_cf4b was FAIL (22 PASS, 4 FAIL, 2 parted), each difference judged in docs/FULL_PORT_PLAN.md, "b4f
  MERGED": map 1's x_m1_042, the ITEM marker's top row, on a course moved by timing (open: product or model); map
  2's start +50 ms (the set-up upload); holds and stops from D's VDP timing.
  `ref_f7j6_omsx22.tsv`: main's build after F7j4-F7j6 (5b1997d: the rifle's flash and tip give way, only with the rifle;
  game_a1.rom f23c0d3a..., its cheat build 2100ce96..., openMSX 22.0; build/archive/m2/f7/f7j4.md to f7j6.md, run
  build/f7j6/gate2/out). Its verdict against ref_f7j was FAIL (23 PASS, 3 FAIL, 4 parted), judged in
  docs/FULL_PORT_PLAN.md, "F7j4-F7j6 MERGED".
  `ref_f7s1_omsx22.tsv`: the build of F7s1, map 4's speed (453c9fd: x_sd_in in registers, sl_copyb a fixed-code
  entry, the boss's cadence option off; game_a1.rom eb953e6b..., its cheat build cc141ede..., openMSX 22.0;
  build/archive/m2/f7/f7s1.md; runs build/f7s1/gate and build/f7s1/gate3). Its verdict against ref_f7j6 was FAIL (28
  PASS, 1 FAIL, 1 parted), judged in docs/FULL_PORT_PLAN.md, "F7s1 MERGED".
  `ref_f7h6_omsx22.tsv`: the build of F7h4-F7h6: map 4's arrest, the boss point's queue fix, and the boss start
  made safe (game_h6.rom 9aa3f1a5..., its cheat build abfffb09..., openMSX 22.0; build/archive/m2/f7/f7h6.md; runs in
  build/f7h6/gate). Its verdict against ref_f7s1 was PASS (30 of 30), noted in docs/FULL_PORT_PLAN.md under
  "F7h4-F7h6 MERGED".
  `ref_f7s2_omsx22.tsv`: the build of F7s2: map 2's STAGE CLEAR and en_rows in registers (game_a1.rom 947cda8c...,
  its cheat build d630893b..., openMSX 22.0; build/archive/m2/f7/f7s2.md; runs in build/f7s2/gate). Its verdict
  against ref_f7h6 was FAIL (23 PASS, 3 FAIL, 4 parted), judged in docs/FULL_PORT_PLAN.md, "F7s2 MERGED".
  `ref_f7s3_omsx22.tsv`: the build of F7s3: robo_rows in registers, restart's RAM clear in FAR2 (game_a1.rom
  5995200c..., its cheat build a24d1b7f..., openMSX 22.0; build/archive/m2/f7/f7s3.md; runs in build/f7s3/gate). Its
  verdict against ref_f7s2 was FAIL (22 PASS, 3 FAIL, 5 parted), judged in docs/FULL_PORT_PLAN.md, "F7s3 MERGED".
  `ref_f7u_omsx22.tsv`: the build of F7u (game_a1.rom, SHA-256 0aa4b5eaf4637736...), from a tree regenerated with make:
  maps.json made by `make mapinfo` (the camera's locks and lifts), maps 3 and 5 against stage1.pal with their police
  car; the new cadence (a tick per 2 VBLs, the odd VBL carried). Against ref_f7s3 (made from a stale tree): 23 PASS,
  3 FAIL (speed, holds, stops: the cadence), 4 parted at known VDP gates (bm_on); every frame exact.
  `ref_room1_omsx22.tsv`: ROOM1's build (f7t3a merged, its presses in lab 85 only; whole modules into FAR18 and FAR19,
  msx/isr.asm fx_far; game_a1.rom ad22dd0813a3b30b..., its cheat build 089c2c35..., openMSX 22.0;
  build/archive/m2/room/room1.md, run build/room1/gate), from a tree regenerated with make. Against ref_f8s: every
  picture exact but g_m1_069.1 (a dump at a new game's start after map 1's game over, in both builds); speed, holds
  and stops on courses that drift with f7t3a's merge (its own build: build/room1/gate_s1); x_ch's step 5 takes a
  passing st_map 0 between map 5 and the ending for the title (f7t3a's merge, not ROOM1's moves). Same logic against
  main differs from tick 1 at f7t3a's moved RAM (H_BLK, the solids' tables from CB36h); against f7t3a's merge (gate_s1) the
  same apart from known VDP gates and map 2's PCR keys (the sprite sets' cache), the pace -0.71 % to +0.64 %.
  `ref_int2_omsx22.tsv`: INT2's build (ROOM1 merged with F13b's FAR15, BEST PLAYERS; game_a1.rom af86e837cf4eb11a...,
  its cheat build 05d3c2d95b02679a..., openMSX 22.0; build/archive/m2/int/int2.md, run build/int2/gate), from a tree
  regenerated with make. Against ref_room1: every picture exact, the front byte for byte; speed, holds and stops on
  courses that drift (F13b's play time counts at every VBL in the ISR, about 120 T); same logic against ROOM1's build
  parts at known VDP gates, e_n5 at the field objects' slot wait (fo_busy, fo_pic) with an enemy's bytes in the same
  tick, map 2's PCR keys as ROOM1's. cheat.tcl's step 5 waits for st_map 0 held 4 s with front_mode not 4 (the
  ending's name entry).
  `ref_int3_omsx22.tsv`: INT3's build (F8a6 merged into INT2's main: map 3 under its own palette, its stair flights
  in front through pieces.asm's masks; game_a1.rom e85b91baa30faf7c..., its cheat build 27c57723802458fc..., openMSX
  22.0; build/archive/m2/int/int3.md, run build/int3/gate), from a tree regenerated with make. Against ref_int2: every
  picture exact (map 3's under its own set), the front byte for byte, the palette by map clean; map 3's pace 10-13 %
  lower (its set and the masks); same logic: map 3 differs from tick 1 at ms_set (its own set), map 2 at its PCR keys,
  map 1 parts at bm_on. Map 1's ticks run up to 0.05 ms apart from tick 3 on, with its code unchanged (FAR2's code 26
  bytes lower): open, so map 1's speed, holds and stops rows drift (INT2's base ROM still gives ref_int2's numbers).
  `ref_int4_omsx22.tsv`: INT4's build (F13c, the front's palette at the VBL; F7t3d, the presses, still behind lab 85;
  F7t2c, the nine-sprite line and the shutter keeping the sprites in FAR24; game_a1.rom 774f44cbee6aac4f..., its cheat
  build 2a77cf48d9e5bfe7..., openMSX 22.0; build/archive/m2/int/int4.md, run build/int4/gate), from a tree regenerated
  with make. Against ref_int3: every picture exact, the front byte for byte (its 35 rows unchanged); the clear's
  shutter keeps the sprites (54 steps of one VBL each, maps 1 and 4 on four machines), and the text after it comes
  1-6 VBLs later on the Z80 machines (C-BIOS MSX2 6); same logic against INT3's build: map 2 and the HB-F1XDJ's map 3
  at the PCR keys, the Expert's map 5 at the field objects' slot wait (fo_busy), map 1 and the HB-F1XDJ's map 5 at
  bm_on and ED-209's gate. Map 1's walks part by a pixel at 27-32 s (its ticks up to 0.1 s apart before), the
  C-BIOS MSX2+'s map 3 walk misses the stairs 2 px behind, so those speed, holds and stops rows drift.
  `ref_int5_omsx22.tsv`: INT5's build (HF1, the shutter and the pieces' frame; F10a2, map 5 under its own set and the
  ground boxes of solid types 8, 9 and $D; F9, round 6; F7t3e-g, the presses still behind lab 85 and x_edt16, the
  explosion's turn before the grenades; game_a1.rom 23dfc86a8c98a232..., its cheat build be2e11a95a298cf3..., openMSX 22.0;
  build/archive/m2/int/int5.md, run build/int5/gate), from a tree regenerated with make. Against ref_int4: every picture
  exact (map 5's under its own set), the front byte for byte, the palette by map clean, round 6 in the cheat chain. Same
  logic against INT4's build, with mask_logic.txt's pieces' range by label (PCR) and the drum's job box masked (INT5):
  maps 2 and 3 the same over every tick but the Expert's map 2, which parts at bm_on like map 1 (x_edt16); map 5 differs
  from tick 1 at its set (ms_set, the overlay). The time-scripted walks drift 2-3 px from 25-40 s into maps 1-3 and map 5
  starts on another course, so the speed, holds and stops rows drift; on the replays' identical courses the pace is
  -1.6 % to +0.3 % on maps 1-3 and -4.3 % (Expert) / -7.7 % (HB-F1XDJ) over map 5's first 300 ticks.
  `ref_int6_omsx22.tsv`: INT6's build (F7t3h: xet_end marks a grenade's slot before its explosion's capture, bm_tick's
  request through FAR16's x_bmq16, the presses still behind lab 85; game_a1.rom 17981317d3327a99..., its cheat build
  f619790d4ef59457..., openMSX 22.0; build/archive/m2/int/int6.md, run build/int6/gate), from a tree regenerated with make.
  Against ref_int5: every picture exact, the front byte for byte (its 35 rows unchanged), the palette by map clean. Same
  logic against INT5's build: maps 2 and 3 the same over every tick on the HB-F1XDJ and map 3 on the Expert; e_n1, e_n2,
  e_n5 and x_n5 part at bm_on (bm_tick's far call), x_n1 at fo_free; on those identical courses the pace is -0.84 % to
  +1.64 %. The time-scripted walks take other courses, so the speed, holds and stops rows drift. The cheat chain's one
  fault (the Expert) is a state line caught between st_round 7 and st_map 5 after round 6 (map 255, round 7): the
  sampler's race, not a third bonus round.
  `ref_int10_omsx22.tsv`: INT10's build on main 390314a (PACE1 and PACE2's cuts in the shared code; map 5's boss $2D live
  in FAR26 with F10d3-F10d6's fixes; game_a1.rom 3c449cfcae4c8c59..., its cheat build 21cd8cbc2dba9bd1..., openMSX 22.0;
  build/archive/m2/int/int10.md, run build/int10/gate), from a tree regenerated with make. Against ref_int9: every
  picture exact (61, 92, 20, 10, 9), the front byte for byte. The base build f1 (test125's code, CR1) run again on this
  harness passes ref_int9's failing rows (e/x/c/p m1, e/x m3). Same logic against f1: maps 2 and 3 on both machines and
  map 5 on the HB-F1XDJ over every tick; e_n1, x_n1 and e_n5 part at bm_on; on those identical inputs the new build is
  1.0-3.3 % faster a tick on the Expert and 2.7-7.2 % on the HB-F1XDJ, its longest ticks no longer. The time-scripted
  walks meet the faster game at other ticks: map 1's courses part at 27.3 s, so its games end earlier (Expert 116.4 s
  against 120.2 s) and the V9938's map 1 window holds 10 passes more (the pace there unchanged, 18.9 ticks/s). Map 5's
  window: Expert 13.4 -> 14.5 ticks/s, HB-F1XDJ 14.9 -> 16.3. The cheat chain's one fault (the Expert) is the sampler's
  race again, a state line between st_round 4 and st_map 4 after round 3.
  `ref_int11_omsx22.tsv`: INT11's build on main c3ed336 (SHOT2's side shot A; RD5b's sync list off the tile cache;
  F10c2-F10c4b's map 5 troopers one at a time, rifle sniper and flamethrower logic; the dome robots behind RBV 0;
  game_a1.rom 5a5e0697af8c1b9b..., its cheat build d6f5a42388b2a59e..., openMSX 22.0; build/archive/m2/int/int11.md, run
  build/int11/gate), from a tree regenerated with make. Against ref_int10: every picture exact (61, 92, 20, 10, 8), the
  front byte for byte. a1 is BM3's z0 (bb8abf1a, main before SHOT2) but for SHOT2's 58 sprite bytes; z0 run on this
  harness fails the same kinds of speed, holds and stops rows. Same logic against test126's code (INT10's a1): maps 2 and
  3 over every tick, but x_n3 parts at en_room; e_n1 and x_n1 part at bm_on; map 5 differs from tick 2, where F10c3's
  jet-pack trooper ($08) is on. Map 5's ticks a second fall 10-19 % in its window (the troopers' cost, F10c2); the
  time-scripted walks of maps 1-3 take other courses after their partings. The cheat chain's fault (the Expert) is the
  sampler's race (round 4 caught on map 255).
  `ref_int12_omsx22.tsv`: INT12's build on main f2f8991 (LIFT1's map 4 presses spawning as their trigger comes into
  view; SPAWN5's and SPAWN5b's spawns: map 3's doorway thugs at their doors, its late street walkers skipped, records 68
  on moving with the camera off map 2, the parked actor back off the nearer edge; map 4's presses drawing their incoming
  columns; game_a1.rom 1aac8cb7843d20c4..., its cheat build 8ae8cae1a3fc102b..., openMSX 22.0;
  build/archive/m2/int/int12.md, run build/int12/gate), from a tree regenerated with make. Against ref_int11: every
  picture exact (61, 92, 20, 10, 8), the front byte for byte. Same logic against test127's code (INT11's a1, which is
  main 62d3685's byte for byte): map 2 over every tick; e_n1 and x_n1 part at known VDP gates (en_room, ED-209's wait);
  map 3 differs at its first $01 thug (SPAWN5's doorway rules); map 5 at tick 168-170, where the parked $1D comes back
  off the view's right edge (SPAWN5b's rule) instead of mid-view. Over the ticks of the same logic the new code costs the
  same (map 1 +0.01 % and +0.03 %, map 2 +0.74 % and 0.00 %), but the fixed code is 39 B longer and single ticks move at
  VDP gates: map 1's longest tick is 19 VBLs on the Expert and the C-BIOS MSX2 (14 before), and the timed walks take other
  courses (p_m1 ends 1.0 s earlier). The turbo R's map 3 shows 22-29 % fewer pictures a second from 123 s: its street
  slot holds visible thugs where test127's held a walker unseen below the view. The cheat chain's faults are the
  sampler's race (rounds 4 and 7 caught on map 255).
  `ref_int13_omsx22.tsv`: INT13's build on main fcb9d95 (BM3g's 32-row cut; FIX23's solids' hold and x_pv_col; BM3h's
  dome robots on, RBV 1; UX1a, UX1b, GUN3/3b and BM3d/3e since ref_int12; game_a1.rom da5dfa220ad4c2f1..., its cheat build
  bc5b737955801d1e..., openMSX 22.0; build/archive/m2/int/int13.md, run build/int13/gate), from a tree regenerated with
  make. Against ref_int12: every picture made exact (map 1 60 of 61: x_m1's game ended at 96.7 s, before its 99.1 s dump),
  the front byte for byte, the cheat chain without a fault. Same logic against test128's code (INT12's a1), with FIX23's
  st_edh (test128's st_spare, the same byte) aliased and masked by hand: e_n4 over every tick; maps 1-3 and x_n4 part at
  known VDP gates (bm_on, en_room); map 5 differs from tick 2 (the robots: BU_LD). Over the ticks before the partings the
  new code costs map 1 +0.6 %, map 2 -0.6/+0.5 %, map 4 +0.7/-0.3 % (the Expert/the HB-F1XDJ), and saves map 3 5.0/7.0 %
  (UX1a's flights behind). The time-scripted walks take other courses: map 1's games end earlier at ED-209's arena (the
  last tick: Expert 110.2 s, HB-F1XDJ 96.7 s), and the Expert's map 3 window scrolls back left from 130 s (19 held
  passes more, 11.7 % fewer ticks a second).
  `ref_int14_omsx22.tsv`: INT14's build on main 998ed38 (the code of b5f8372: Difficulty Normal by default, TB130's
  DIFF ?= normal; the thugs at 100 %, THUG100 1; FIX25's arrest; FIX27 and FIX27e's window gunman; game_a1.rom
  22c0c3c75de6dc7f..., its cheat build c844ebd61bfc8336..., openMSX 22.0; build/archive/m2/int/int14.md, run
  build/int14/gate), from test132's build tree. Against ref_int13 rows 15-17 fail; a Hard twin of the same code
  (DIFF=hard, game_a1h 9e2ed5088e9e521b...) splits each item: Normal alone moves x_m1 and p_m1 (10.7 and 10.4 % fewer
  ticks a second than the twin, p_m1's 299 ms pass) and e_m1's stops (19 more); the code since ref_int13 alone moves
  e_m1's pace (9.4 % under on the twin: the thugs' size, THUG5f's -10.2 %); c_m1 (pace, 317 ms pass, stops), x_m1's
  stops and x_m5's 469 ms pass are both. Three frames rows stay failed for named reasons, each exact on the twin:
  g_m1_102.1 (on Normal its first game ends 5.5 s later, so the dump falls in the new game's story and is made 2.2 s
  late), e_m3_133.4 (FIX28's stale slot 1 rows, open, met on Normal's course) and the cheat chain's `_m6` (FIX25's
  harness row: report.py's CHEAT_MAP wants `_m6` in an M6_ON 0 build). Against itself: 19 PASS, those 3 FAIL; FIX27e's
  earlier run of the same two ROMs passes speed, holds, stops and the R800 against it.
  `ref_int15_omsx22.tsv`: INT15's build on main e02ab3d (FIX28's fresh sprite patterns, FIX29's rj_cmeet by page line;
  the map 6 work since ref_int14 is behind M6_ON 0; game_a1.rom 6d9069897d58af33..., its cheat build 2f482ed3a8068c10...,
  openMSX 22.0; build/archive/m2/f10/fix30.md, run build/fix30/gate), made in FIX30 from FIX29's build tree (labrom's a1,
  a1c and prod equal FIX29's byte for byte). Against ref_int14 rows 15-17 fail with FIX29's numbers: e_m1's game stops
  earlier (its last picture 19.88 s before the end, the reference 17.19 s), e_m3's longest tick 18 VBLs (+4), e_m3's and
  c_m3's longest holds a pass longer, e_m1's and x_m1's stops (e_m1 9 more, 87 VBLs, over the whole run). They are main's
  own: FIX29's build and main's p0 gave identical tick logs on those courses, and FIX28b measured FIX28's cost on identical
  logic and accepted it (the courses part at bm_on and en_room). Every picture exact (rows 2, 3 and 19 pass since FIX28),
  the front byte for byte. Against itself: 22 PASS, 0 FAIL.
  `ref_int16_omsx22.tsv`: M6d's build on branch m6d 2f7228c (mapa 8 on: M6_ON 1 by default, so round 8 follows round 7
  and the ending follows round 8; a test build's key 4 moved into FAR19 for the fixed code's room; game_a1.rom
  a853d3e484cd3545..., its cheat build 5b7b81552973f387..., openMSX 22.0; build/archive/m2/f11/m6d.md, run
  build/m6d/gate), from M6d1's build tree. Against ref_int15 rows 15-17 fail (speed, holds, stops): the time-scripted
  walks part from their first second (e_m1 16 ticks by 24.0 s against 17, c_m1 17 against 18; the same start VBL), and
  the C-BIOS MSX2's map 3 walk climbs the stairs at 124 s (y 992 to 880) and scrolls back left with page builds where
  ref_int15's stood at x 528 from 138 s (c_m3 34.6 % fewer ticks a second over 108.4-149.4 s). The twin without the
  key-4 move (M6d1's m6, b97faa35...) fails the same three rows with the same c_m3 course. Every picture exact (map 1
  61, maps 2, 3 and 5 92, the light 20, the cheat chain 12 with map 6's), the front byte for byte, the cheat chain
  1, 2, 4, 3, 5, 6, 1 on the Expert and the HB-F1XDJ. Against itself: 22 PASS, 0 FAIL.
  `ref_int17_omsx22.tsv`: FIX33's build on branch fix33 a5e48ee (main bffd847 with FIX33: x_pc_init returns at once on
  maps 6-7 and x_ty_ai's guard, in every build, so map 6 no longer spawns a stray dome-robot block at its first tick;
  game_a1.rom 991ccbba102308cf..., its cheat build 39e1ad4ba95c1868..., openMSX 22.0; build/archive/m2/f10/fix33.md,
  run build/fix33/gate), from SP/thug1/bt regenerated by make. Against ref_int16 rows 15-17 fail (speed, holds,
  stops), as FIX31's gate already did (18 PASS, 4 FAIL; its fourth, the frames row's e_m3_135.4, FIX32 fixed): the
  time-scripted walks part, e_m3 108.4-149.4 s has 37.2 % fewer ticks a second (FIX31 35.5 %) and c_m1 7.7 %. Every
  picture exact, the front byte for byte. Against itself: 22 PASS, 0 FAIL.
  `ref_int9_omsx22.tsv`: INT9's build on main 66b9adf with R6c merged and fld_tab in FAR18 (map 3's crane, map 5's
  turrets and spikes, R12's blob order and bike sets, F12b0's FAR22; game_a1.rom 66a4d14b827ab08e..., its cheat build
  47ae68b639139482..., openMSX 22.0; build/archive/m2/int/int9.md, run build/int9/gate), from a tree regenerated with
  make. Against ref_int8: every picture exact (61, 92, 20, 10, 29), the front byte for byte; speed, holds and stops
  differ where the courses part (the Expert's map 1 starts 1 VBL earlier: R6c's story; R12's bike loads), on map 3's
  crane window (C-BIOS MSX2+ -8.3 %) and map 5's fighters (Expert -10.1 %).
  `ref_int8_omsx22.tsv`: INT8's build on main af9a9eb (the presses in the game, crate $A, map 3's clamps and the slab
  block fix, map 2's bar behind the taker, the slab job waiting for a row job, x_sd_init in FAR19; game_a1.rom
  ede2814bc1436589..., its cheat build f3c64f8ecb7a507b..., openMSX 22.0; build/archive/m2/int/int8.md, run
  build/int8/gate), from a tree regenerated with make. Against ref_int6: every picture exact (61, 92, 20, 10, 8), the
  front byte for byte. Same logic against INT6's build: the names q_taken and q_def moved (F8b2: q_pcam gone, q_def 16
  bytes; on map 1 those addresses are MAPRAM's map 1 data, the same bytes in both builds), map 3 has solids since INT6
  (sd_tab's map 3 entry was 0), maps 2 and 5 lost q_pcam; with map 1's moved names masked x_n1 is the same over all
  1331 ticks and e_n1 parts at bm_on (tick 456), e_n2/x_n2 part at a known gate (343/354). The time-scripted walks part
  2 px apart 25-31 s into map 1, so its speed, holds and stops rows compare other courses; map 3's holds grow with its
  clamps (108-149 s: 368-434 ms against 251-301), map 2's with the bar redrawn in one burst (e_m2 317 ms at 54.7 s).
  `ref_f8s_omsx22.tsv`: the build of F8s on main's 7d5d6c3 (the sprite table's fix: RoboCop's rows off the plane take
  no entry; game_a1.rom e7534acdb749a282..., openMSX 22.0; build/archive/m2/f8/f8s.md, run build/f8s), from a tree
  regenerated with make. Against ref_int1: every picture exact; e_n1, x_n1 and e_n2 parted at bm_on only; speed, holds
  and stops on courses where the scripted walks drift 2 px apart from 24-36 s into map 1 (his edge rows cost less).
  `ref_int1_omsx22.tsv`: the integration gate INT1 on main's cdbc5a9 (F7u, the rollers of F7t1d, the ending of F13a;
  game_a1.rom ae12281d9f550795..., its cheat build 6dd8fde24e1df164..., openMSX 22.0; build/archive/m2/int/int1.md, run
  build/int1/gate), from a tree regenerated with make. Against ref_f7u: 24 PASS, 3 FAIL (map 3's speed, holds and stops,
  on courses parted in map 2 at 36.66 s by FAR6's solids timing), 3 parted at known VDP gates (bm_on 345/355, sl_blk
  246); every frame exact, the front byte for byte.
  `ref_f7j_omsx22.tsv`: main's build after F7j (d726ecc: the sniper first in map 4's street queue; game_a1.rom 99bf8966...,
  its cheat build 14460278..., openMSX 22.0; build/archive/m2/f7/f7j.md to f7j3.md, run build/f7j2/gate/out). Its
  verdict against ref_f6d was FAIL (25 PASS, 3 FAIL, 2 parted): the hooks' T-states move maps 1, 3 and 5's courses
  (accepted, docs/FULL_PORT_PLAN.md "F7j MERGED").
  `ref_f6d_omsx22.tsv`: main's build after F6d (e76cea7: every bonus target drawn by the VDP; game_a1.rom 9557fa42..., its
  cheat build 678ddab9..., openMSX 22.0; build/archive/m2/f6/f6d.md, run build/f6d/gate/out). Its verdict against
  ref_f7r2 was FAIL (27 PASS, 3 FAIL), judged in docs/FULL_PORT_PLAN.md, "F6d MERGED". Its FS-A1GT map 3 split rows
  carry an unexplained +18 VDP ticks (F6e).
  `ref_f7r2_omsx22.tsv`: main's build after F7r2 (8bab5e2: the legs aiming up, the head switch's redraw; game_a1.rom
  d56f5d56..., its cheat build 1a88421c..., openMSX 22.0; build/archive/m2/f7/f7r2.md, run build/f7r2/gate/out). Its
  verdict against ref_f7r was FAIL (26 PASS, 2 FAIL, 2 parted), judged in docs/FULL_PORT_PLAN.md, "F7r2 MERGED".
  `ref_f7r_omsx22.tsv`: main's build after F7r (8b2c727: RoboCop holding the rifle; game_a1.rom 334cd5a9..., its cheat
  build 1cb4ed66..., openMSX 22.0; build/archive/m2/f7/f7r.md, run build/f7r/gate/out). Its verdict against ref_f6c
  was FAIL (22 PASS, 4 FAIL, 4 parted), judged in docs/FULL_PORT_PLAN.md, "F7r MERGED": timing partings at known VDP
  gates and a field slot's wait.
  `ref_f6c_omsx22.tsv`: main's build after F6c (24b8b88: the bonus round's plates drawn by the VDP; game_a1.rom
  bcd5782f..., its cheat build a2894531..., openMSX 22.0; build/archive/m2/f6/f6c.md, run build/f6c/gate/out). Its
  verdict against ref_f7h3 was FAIL (27 PASS, 3 FAIL: the Expert's whole courses split after the bonus round),
  judged in docs/FULL_PORT_PLAN.md, "F6c MERGED".
  `ref_f7h3_omsx22.tsv`: main's build after F7h3 (4d3ffb7: the death script at t + 1 ticks a pair; game_a1.rom
  1e46f38b..., its cheat build 7f98bfe6..., openMSX 22.0; build/archive/m2/f7/f7h3.md, run build/f7h3/gate/out). Its
  verdict against ref_f7h2 was PASS (30 PASS; the pace on every shared course +0.000 %).
  `ref_f7h2_omsx22.tsv`: main's build after F7h2 (538bed4: the grenade box's catch-up in the view's lines, the boss set's
  death explosions; game_a1.rom 9be46f36..., its cheat build 513ee6cb..., openMSX 22.0; build/archive/m2/f7/f7h2.md,
  run build/f7h2/gate/out, saved by the agent before its dumps were deleted). Its verdict against ref_f7h1 was
  INCOMPLETE (29 PASS, 0 FAIL, 1 parted: e_n5 at bm_on, faster).
  `ref_f7h1_omsx22.tsv`: main's build after F7h1 (3e4fd94: RoboCop's frames while held; game_a1.rom fcf8f961..., its
  cheat build 214f7123..., openMSX 22.0; build/archive/m2/f7/f7h1.md, run build/f7h1/gate/out). Its verdict against
  ref_f7g was PASS (30 PASS, 0 FAIL, 0 parted; the pace on every shared course +0.000 %).
  `ref_f7g_omsx22.tsv`: main's build after F7g (4fe2d1d: map 4's jet-pack troopers and junk slab, the left-edge rule
  on maps 3-7; game_a1.rom 00942617..., its cheat build e3ebec2a..., openMSX 22.0; build/archive/m2/f7/f7g.md,
  f7g2.md and f7g3.md, run build/f7g/g3/gate/out). Its verdict against ref_f7f was FAIL (23 PASS, 3 FAIL, 4 parted),
  judged in docs/FULL_PORT_PLAN.md, "F7g MERGED": map 1's partings at bm_on, e_n2's EN2 parting, e_n5's field slot;
  the pace on the shared courses -0.50 % to +0.38 %; the FAIL rows compare parted courses.
  `ref_f7f_omsx22.tsv`: main's build after F7f and F7f2 (02bfd82: map 4's boss set, the boss point's eviction, map
  2's van's too; game_a1.rom f83b9e11..., its cheat build 22fc8d35..., openMSX 22.0; build/archive/m2/f7/f7f.md and
  f7f2.md, run build/f7f2/gate/out). Its verdict against ref_f7e was PASS (30 PASS, 0 FAIL, 0 parted); the gate's
  scenes never reach map 4's boss point.
  `ref_f7e_omsx22.tsv`: main's build after F7e (15b9d68: weapon 3's comet whole beside weapon 0, the motorcycle
  VDP-drawn through a clear; game_a1.rom d18ed514..., its cheat build 4d6b8e57..., openMSX 22.0;
  build/archive/m2/f7/f7e.md, run build/f7e/gate/out). Its verdict against ref_f7d was FAIL (24 PASS, 4 FAIL, 2
  parted), judged in docs/FULL_PORT_PLAN.md, "F7e MERGED": e_n1's one byte is the motorcycle's en_hid kept while
  he draws his gun; the partings at bm_on; the pace on identical courses -1.02 % to +0.31 %; the speed, holds and
  stops rows compare parted courses.
  `ref_f7d_omsx22.tsv`: main's build after F7d (5a1d44a: weapon 3 in item D, the dropped rifle in sprites, the
  sniper's muzzle at 75 %; game_a1.rom 5ae9344e..., its cheat build d78af2d5..., openMSX 22.0;
  build/archive/m2/f7/f7d.md, run build/f7d/gate/out). Its verdict against ref_f7c was FAIL (23 PASS, 3 FAIL, 4
  parted), judged in docs/FULL_PORT_PLAN.md, "F7d MERGED": the partings at bm_on and sl_blk; the pace on identical
  courses -0.9 % to +0.6 %; the speed, holds and stops rows compare parted courses.
  `ref_f7c_omsx22.tsv`: main's build after F7c (ffa7934: weapon 3, projectile type 3, the rifle sniper $0F with its
  drop; game_a1.rom 80839c1f..., its cheat build b3239e31..., openMSX 22.0; build/archive/m2/f7/f7c.md, run
  build/f7c/gate/out). Its verdict against ref_f7b was FAIL (23 PASS, 4 FAIL, 3 parted), judged in
  docs/FULL_PORT_PLAN.md, "F7c MERGED": the partings at bm_on and sl_blk; e_n5's map 5 clear on another VBL; the pace
  on identical courses -0.9 % to +0.7 %; the speed, holds and stops rows compare parted courses.
  `ref_f7b_omsx22.tsv`: main's build after F7b (8396c48: map 4's lift drawn by the VDP, FAR10, the camera held over a
  row being replaced, the review's fix of the lift's flag; game_a1.rom 9bd6b7d4..., its cheat build a6794e77...,
  openMSX 22.0; build/archive/m2/f7/f7b.md, run build/f7b/gate_m). Its verdict against ref_f7a was FAIL (22 PASS, 3
  FAIL, 5 parted), judged in docs/FULL_PORT_PLAN.md, "F7b MERGED": the partings at bm_on and the field slot's gate; the
  pace on identical courses -1.1 % to +1.7 %; the speed, holds and stops rows compare parted courses.
  `ref_f7a_omsx22.tsv`: main's build after F7a (350cbde: map 4 in the build as round 4, its first playable version;
  game_a1.rom bc8a8548..., its cheat build 8fd7505d..., openMSX 22.0; build/archive/m2/f7/f7a.md, run
  build/f7/gate/out). Its verdict against ref_f6 was FAIL (27 PASS, 3 FAIL, 0 parted), judged in
  docs/FULL_PORT_PLAN.md, "F7a MERGED": p_m3's speed and stops and e_m5's longest hold come from runs started one VBL
  apart (the maps' set-up moved); every same-logic replay equal over every tick.
  `ref_f6_omsx22.tsv`: main's build after F6 (5d496f5: the shooting bonus round, round 3, between round 2 and the
  next map; game_a1.rom 91ed3c7a..., its cheat build 81de7815..., openMSX 22.0; build/archive/m2/f6/f6.md, run
  build/f6/gate/out). Its verdict against ref_b6p was FAIL (23 PASS, 3 FAIL, 4 parted), each judged in
  docs/FULL_PORT_PLAN.md, "F6 MERGED": maps 3 and 5's windows moved by the bonus round; maps 1-2's courses parted
  at known VDP gates (ED-209's job, bm_on) once restart's new mode test moved the timing. The turbo R's map 3
  holds row is not in it.
  `ref_b6p_omsx22.tsv`: main's build after b6p (d1401b9: no motorcycle takes page 2 back once the van's set-up has
  it; game_p.rom cc0cc97f..., its cheat build 45e0ae52..., openMSX 22.0; build/archive/m2/f5/b6p.md, run
  build/m2/f5/b6p/gate_p). Its verdict against ref_b6k was PASS (30 of 30).
  `ref_b6k_omsx22.tsv`: main's build after b6k (e18d6ed: the scenes moved for the user's longer holds; the hostage
  pair's job no longer waits out its commands on the V9938, maps 2-7; game_k.rom 54f69a97..., its cheat build
  f1e03967..., openMSX 22.0; build/archive/m2/f5/b6k.md, run build/m2/f5/b6k/gate_k). Its verdict against b6k's
  ref_main.tsv (main's 625433c with the scenes moved) was FAIL (25 PASS, 3 FAIL, 2 parted), judged in
  docs/FULL_PORT_PLAN.md, "b6k MERGED": map 2's holds are the hostage fix's trade; map 1's walks parted at bm_on.
  `ref_b6i_omsx22.tsv`: main's build after b6i (45abf2e: the van's stop $1A alone, its commands polled sooner, the
  shot rider's fall, the riders' strip from x 72; game_b6i.rom ecfdd722..., its cheat build 5371a543..., openMSX 22.0;
  build/archive/m2/f5/b6i.md, run build/m2/f5/b6i/gate_i; report.py needs build/conv/m27/van.npz from `make m27van`).
  Its verdict against ref_b6h was FAIL (21 PASS, 3 FAIL, 6 parted), judged in docs/FULL_PORT_PLAN.md, "b6i MERGED":
  the same-logic runs of maps 1, 2 and 5 part at bm_on; map 1's walks moved course after it (c_m1 40-100 s).
  `ref_b6h_omsx22.tsv`: main's build after b6h (f60600c: the van's riders drawn by its job; palseq.py learns the
  texts' colours; game_b6h.rom c039004c..., its cheat build 4ea356b9..., openMSX 22.0; build/archive/m2/f5/b6h.md, run
  build/m2/f5/b6h/gate_h; report.py needs build/conv/m27/drum.npz, stage2.pieces and van.npz (`make m27van`), and
  build/conv/rounds.bin). Its verdict against ref_b6g was PASS (30 of 30, none parted).
  `ref_b6g_omsx22.tsv`: main's build after b6g item 0 and the user's shot across (83bb69a: the texts between the
  rounds; game_b6g.rom b3291e67..., its cheat build a348f53f..., openMSX 22.0; build/archive/m2/f5/b6g.md, run
  build/m2/f5/b6g/gate_g; report.py needs build/conv/m27/drum.npz, stage2.pieces and van.npz, and build/conv/rounds.bin
  from `make front`). Its verdict against ref_b6w was FAIL (23 PASS, 4 FAIL, 3 parted), judged in
  docs/FULL_PORT_PLAN.md, "b6g item 0 MERGED": the palette by map flags the texts' entries 13 and 14 (palseq.py to
  learn them); map 2's forced clear +2.29 s (the texts); moved courses; e_n1, e_n2 part at bm_on, x_n1 at fo_free.
  `ref_b6w_omsx22.tsv`: main's build after b6v and b6w (the van on two alternating pages; D's write repairs draw
  their picture again; game_b6w.rom 0ab26fb9..., its cheat build 563d1d4b..., openMSX 22.0; build/archive/m2/f5/b6v.md
  and b6w.md, run build/m2/f5/b6w/gate_w; report.py needs build/conv/m27/drum.npz, stage2.pieces and van.npz). Its
  verdict against ref_b6f was FAIL (24 PASS, 4 FAIL, 2 parted), judged in docs/FULL_PORT_PLAN.md, "b6v + b6w MERGED":
  e_n5 parts at a field object's gate; the time-scripted walks moved course (x_m1 faster, ends sooner); the Expert's
  map 1 20-40 s and map 5 54-92 s hold 3 passes more (every projectile now drawn by the repairs).
  `ref_b6f_omsx22.tsv`: main's build after b6f item 0 (590cc23: two grenades' caches kept apart, the picture off
  through the scratch; game_g0.rom 4754a7ad..., its cheat build 8097b354..., openMSX 22.0; build/archive/m2/f5/b6f.md,
  run build/m2/f5/b6f/gate_f; report.py needs build/conv/m27/drum.npz, stage2.pieces and van.npz). Its verdict against
  ref_b6x was FAIL (26 PASS, 3 FAIL, 1 parted), judged in docs/FULL_PORT_PLAN.md, "b6f item 0 MERGED": map 2's boss
  frames 13 of 26 (the known class); e_m5 54-92 a hold of 6 passes at camera 454 behind the field objects' jobs (a
  worst case of the V9938's page build that the moved course met: this row keeps it, for the perf step); x_f5 parts
  at fo_free.
  `ref_b6x_omsx22.tsv`: main's build after b6x (82f99b8: sat_buf's rows bounded, the turbo R crash of test101; the
  camera's y never enters an empty front block, task_06's rows; game_x2.rom 087c2269..., its cheat build cc208512...,
  openMSX 22.0; build/archive/m2/f5/b6x.md, run build/m2/f5/b6x/gate_x2; report.py needs build/conv/m27/drum.npz,
  stage2.pieces and van.npz). Its verdict against ref_b6e was FAIL (21 PASS, 5 FAIL, 4 parted), judged in
  docs/FULL_PORT_PLAN.md, "b6x MERGED": map 2's boss frames 13 of 26 (the known class, D in the van's band, other
  moments dumped); the time-scripted walks moved course (item 1's code every tick, cy_block on maps 2 and 3); the
  same-logic runs part at bm_on and a field slot, e_n3, x_n3 and x_n1 the same over every tick.
  `ref_b6e_omsx22.tsv`: main's build after b6e (0afaf59: the scroll's livelock behind map 2's stale ring columns
  fixed; checkframe's van model checks the van while its job writes the free page; game_f1.rom 59af2575..., its
  cheat build 5e44da01..., openMSX 22.0; build/archive/m2/f5/b6e.md, run build/m2/f5/b6e/gate_f1; report.py needs
  build/conv/m27/drum.npz, stage2.pieces and van.npz). Its verdict against ref_b6 was FAIL (28 PASS, 1 FAIL, 1
  parted), judged in docs/FULL_PORT_PLAN.md, "b6e MERGED":
  - map 2's boss frames, 17 of 26 under the stricter van model: D's projectiles under the van's copy and D's stale
    cache, in the van's band (known, about 40 % of the fight's pictures on main too; the next step's);
  - x_n2 parts at tick 378 (bm_on), on purpose: the crates' redraw no longer holds the explosion's start.
  `ref_b6_omsx22.tsv`: main's build after b6, b6b and b6c (43ebfce: map 2's boss point, the van, its crew and the
  map's end; game_b6c.rom 3fe8c074..., its cheat build 43808c38..., openMSX 22.0; build/archive/m2/f5/b6.md, b6b.md
  and b6c.md, run build/m2/f5/b6c/gate_b6c; report.py needs build/conv/m27/drum.npz, stage2.pieces and van.npz).
  Its verdict against ref_b5 was FAIL (22 PASS, 4 FAIL, 4 parted), each difference judged in
  docs/FULL_PORT_PLAN.md, "b6 MERGED":
  - one boss picture (e_bs_3136_wo5) keeps 1 px of D's shot under the van's copy: known, the next step's;
  - the time-scripted walks moved course.
  `ref_b5_omsx22.tsv`: main's build after b5, b5b and b5c (5ef1ad8: map 2's rubble and railings in front of the
  sprites, the motorcycle's map 2 rules; game_b5c.rom 32fa28f8..., its cheat build 84a0534e..., openMSX 22.0;
  build/archive/m2/f5/b5.md, b5b.md and b5c.md, run build/m2/f5/b5c/gate_b5c; report.py needs build/conv/m27/drum.npz
  and stage2.pieces, from `make m27drum` and `make m27level STAGE=2`). Its verdict against ref_b4h was FAIL (21 PASS,
  3 FAIL, 4 parted), each difference judged in docs/FULL_PORT_PLAN.md, "b5 MERGED":
  - map 2's m2 window runs 5.9 % (the Expert) and 6.5 % (the C-BIOS MSX2) fewer ticks a second: the pieces' pass,
    accepted until the perf step;
  - the time-scripted walks moved course.
  `ref_b4h_omsx22.tsv`: main's build after b4h (c20d325: the drum's flight, drawn by its own VDP job; game_b4h.rom
  52394077..., its cheat build 65b76c11..., openMSX 22.0; build/archive/m2/f5/b4h.md, run build/m2/f5/b4h/gate_b4h;
  report.py needs build/conv/m27/drum.npz, from `make m27drum`). Its verdict against ref_b4g was FAIL (21 PASS,
  4 FAIL, 3 parted), each difference judged in docs/FULL_PORT_PLAN.md, "b4h MERGED":
  - e_n5 parts at tick 439 by VDP timing (I);
  - the time-scripted walks moved course.
  `ref_b4g_omsx22.tsv`: main's build after b4g (24182ab: the W2 pictures' OUTI upload; maps 2-7's crates wait only for
  a picture over their cells; game_b4g.rom f0e84111..., its cheat build a40f6bf2..., openMSX 22.0;
  build/archive/m2/f5/b4g.md, run build/m2/f5/b4g/gate_b4g). Its verdict against ref_b4f was FAIL (22 PASS, 3 FAIL,
  3 parted), each difference judged in docs/FULL_PORT_PLAN.md, "b4g MERGED":
  - the time-scripted walks' courses moved (map 2's start 2-3 VBLs shorter, map 1's VDP timing);
  - the replays run tick for tick at the same times;
  - on map 2, bm_on parts sooner on purpose.
  `ref_cf4b_omsx22.tsv`: branch cf4b at dbe74f5 (the second sprite table on maps 1 and 5; game_c2.rom b404dc0e...,
  its cheat build 981a8914..., openMSX 22.0; build/archive/m2/cf/cf4b.md "Stage 2", run build/m2/cf/cf4b/gate_c2),
  saved by the main thread as the base of the steps built on cf4b before its merge. Its verdict against ref_b4e was
  FAIL (17 PASS, 3 FAIL, 8 parted): every picture exact and the VDP rules PASS; speed, holds and stops FAIL on the
  scripted runs, whose courses part from main's at the known VDP gates (bm_on, sl_blk+41). x_m1 40-100's 13.3 %
  under main is not proven to be the course: test97 on the real machines decides (docs/CHARACTERS_FIRST.md).
  `ref_b4e_omsx22.tsv`: main's build after b4e (229a90e: weapon 2's shot in the arcade's gradient, the walkers'
  crate and wall rules; game_t3.rom 6ff3d94b..., its cheat build afc03e66..., openMSX 22.0;
  build/archive/m2/f5/b4e.md, run build/m2/f5/b4e/gate_b4e3). Its verdict against ref_cf3 was FAIL (19 PASS, 5
  FAIL, 4 parted), every difference judged in docs/FULL_PORT_PLAN.md, "b4e MERGED":
  - e_n5 parts at tick 439 on purpose (T1-07);
  - map 1's c_m1_078 is D's spark drawn 4 lines over the model's place at the view's bottom, an older mismatch the
    moved course showed (open: cf4b);
  - the speed rows of the courses that parted;
  - c_m3's longest hold, 1 pass longer.
- `mask_logic.txt`, `gates_logic.txt`: the same-logic check's masks and known VDP gates.
- tests/test_gate.py: the analysers on synthetic logs (`make test`).

## 1. Running a gate

OUT is the run's folder (build/m2/<step>/gate_<name>), ROMS the folder of `game_<name>.rom` with its
labels (tools/labrom.sh's OUTDIR), TRACE a scratch folder for the same-logic RAM traces (10 MB a run;
not in iCloud). All paths absolute; this project's path has spaces, so brace them in Tcl and quote
them in the shell.

1. Build the ROM and its cheat build, each with its labels beside it:

       tools/labrom.sh "$ROMS" a1 TAG=93
       tools/labrom.sh "$ROMS" a1c TAG=93 CHEAT=1 INVULN=1

2. Start openMSX, headless: MSX-AI `msx_local_boot` with `window=false profile=basic
   config_mode=isolated`. One session, one process; the machines are switched inside it.

3. Queue the runs (`msx_local_cmd`). `gq_go NAME JOBS` runs one list; `gq_seq {NAME JOBS ...}` runs
   several, one after the other, each its own queue with its own files. Each list checks the labels of
   every ROM it is given (and that they are that ROM's: the build's `.bin` files must be its banks),
   takes each ROM's SHA-256 and removes what an earlier run of the same tags left in OUT. The call
   returns at once and the runs go on by themselves. One queue at a time in a session: a second
   `gq_go` while one runs is refused.

       source {<checkout>/tools/gate/gate.tcl}
       gt_init {OUT} {ROMS} {TRACE}
       gq_seq [list gate [gt_jobs gate a1] cheat [gt_jobs cheat a1c] front [gt_jobs front a1]]

   The gate is these three lists, each run whole: the job file's header says `whole` when its jobs
   are `gt_jobs`'s own. report.py fails a list run in part, and calls a list not run INCOMPLETE.

4. Wait only with `tools/gate/gqwait.py`. Every wait has a deadline: a bare
   `until [ -f "$OUT/gate_res.txt" ]` waited a day on 2026-11-20 for two lists that had never
   started. Start it right after `gq_seq`/`gq_go` has returned, in the background (the Bash tool's
   `run_in_background`), naming the lists in their order. It always exits, and you act on its exit:

       python3 tools/gate/gqwait.py "$OUT" gate cheat front

   - Exit 0: every list finished. It prints a line as each list ends, with the job lines that are
     not `ok` (an `ERROR {...}` is a run the harness could not make or that measured nothing: a label,
     a machine, a dump not made, a breakpoint that never fired, a start round never applied, a
     timeout; it fails the gate). Each result line in OUT/NAME_res.txt ends with
     `rom=<SHA-256> machine=<machine> list=<queue>`, and the file's last line is
     `END <queue>: <n> jobs, the queue finished`.
   - Exit 4: a deadline. Possible causes:
     - a list did not start within 90 s (its `gq_go` failed: the call's reply says why);
     - no job ended for 660 s (queue.tcl ends a job after GQ_TIMEOUT, 600 s, so a silent queue is
       dead);
     - a list ran over 3600 s;
     - 3 job ERRORs came in a row;
     - openMSX is gone;
     - a list ended `ABORTED`;
     - the files are an earlier run's.

     It has stopped the queue's own openMSX: only the process named in OUT/NAME_pid.txt, and only
     while it is openMSX. It has written OUT/NAME_stall.txt: why, the jobs ended and left, and the
     lists not run. Then `msx_local_shutdown` (it releases the stopped openMSX) and `msx_local_boot`
     a fresh one. Run the stalled list and the lists after it again, once, whole. A second stall ends
     the gate there: report it as STALL with the stall file and go on with the step's other work.
     Never wait again without a deadline.

   The three lists take 1-11 minutes: 24 + 4 + 5 runs, a few seconds each. A run's first machine
   start can take longer.

5. Lists run alone, the same way: `gq_go NAME JOBS`, then `gqwait.py "$OUT" NAME`.

6. When the step asks for them (each its own `gq_go NAME ...`, or several in one `gq_seq`, and a
   `gqwait.py` of their names):

   | Jobs | What |
   |---|---|
   | `[gt_jobs extra a1]` | map 2 to its end without a shot, a dump a second (5 runs, 225 frames) |
   | `[gt_jobs probes a1]` | the Expert's map 2 with the VDP probe (`e_m2v_vp.txt`) and the starving probe (`e_m2w_st.txt`) |
| `[gt_jobs course a1c]` | (F8c6) map 3 from its start to the crane's death on the Expert, steered by rules (steer.tcl's `SR_M3`), the cheat build, a dump every 6 ticks (`e_c3_steer.txt`: the rules met; `e_c3_keys.txt`: a record to replay) |
   | `[gt_jobs rec base]` | the same-logic records on the build the step started from (8 runs) |
   | `[gt_jobs play a1 n]` | their replays on the new build, tags `<l>_n<map>`; `rec` must be in OUT first |

7. `msx_local_shutdown`. Never attach to or kill another openMSX.

8. The report, from the checkout the ROM was built from (checkframe's model must be the ROM's).
   It first deletes iCloud Drive's stale conflict copies ("<name> 2.txt") in the run and trace folders
   and stops on any other copy (tools/gate/icloud_dups.py: the repository lives in iCloud, and a
   glob had picked one up):

       python3 tools/gate/report.py "$OUT" --roms "$ROMS" --ref tools/gate/ref_int26_omsx22.tsv --trace "$TRACE"

   It removes `OUT/gate.md` and `OUT/an/` first, writes them again, and ends with `PASS gate: ...`,
   `FAIL gate: FAIL ...` or `FAIL gate: INCOMPLETE ...` (a gate not run: a list, a run or a reference
   missing; or a same-logic replay PARTED). Same-logic replays in OUT become gates of the table;
   `extra`'s frames are extra rows, counted in the verdict like the others. `--front-dumps DIR` (the
   reference run's dumps) shows a front moment that differs pixel by pixel.

   **Partings:** a build whose timing moved can part from the reference at a known VDP gate (bm_on,
   cam_y: a wait for a VDP job's end). From there its scripted walks are other games, so speed, holds
   and stops can fail on rows that compare different courses (a life lost or a map ended at another
   moment). Such a step is judged as room r1 was (build/archive/m2/room/r1.md, "The gate"):
   - the rows whose course stayed the same must equal the reference's;
   - the page builds' lengths, compared build by build before the parting;
   - the direction of the partings.
   The judgement is written in the step's report; the table's verdict stays as printed.

9. Once for a harness change, and whenever a gate's own code changed: `python3 tools/gate/negctl.py
   "$OUT" --roms "$ROMS" --rom a1 --cheat a1c --ref tools/gate/ref_test92.tsv --trace "$TRACE" --work
   "$TRACE/negctl"` (needs the three standard lists and the `rec` and `play ... s` runs of the same ROM
   in OUT; its broken copies, 60 MB, go to --work). Every gate must fail on its broken copy: 45
   controls (negctl.py's docstring lists them; F5a's step 0, 2026-11-14, added the 40th, a FAR5 file
   of another build beside the ROM: on test92's run 40 of 40; map 2's look added 41-45, which need a
   build whose map 2 shows maps 2-7's set: since then the run must be such a build's, a run of an
   older build fails them).

A step's new reference: `report.py ... --save-ref FILE` writes this run's speed, holds, stops, R800
slots and front hashes (never into the `--ref` file itself: report.py refuses). Save one only from a
run whose differences from the last reference are explained.

### The runs

Tags are `<machine>_<run>`: `e` Gradiente_Expert20 (MSX2), `x` Sony_HB-F1XDJ_128K_Lite (MSX2+), `g`
Panasonic_FS-A1GT (turbo R), `c` C-BIOS_MSX2, `p` C-BIOS_MSX2+.
`d` Gradiente_Expert20+@DDX_3.0 (M1F500b, 2026-12-01): the Expert with the DDX 3.0 disk interface in slot 1 and the
ROM in slot 2, so that the BIOS starts a disk ROM before the game (the Sony HB-F500P's case: release 1.0.0 froze
there). queue.tcl's GT_DISK: map 1's walk in the gate list (the Expert's keys and dumps; its game starts GT_DT_D =
4.239 s, 254 VBLs, later, so its course is its own) and the front with no key in the front list (the Expert's
moments + GT_DT_D). Each run is a freshly powered machine
with random RAM (the seed), the Z80 at 3,579,545 Hz, unthrottled.

**The bonus round (F6, 2026-11-18).** Round 3, the shooting bonus round (msx/far9.asm), now comes between map 2 and
map 3: a scene's moments after its second forced clear come GT_B later again (gate.tcl: 3,596.72 VBLs on the Z80
machines, 3,592.70 on the turbo R; the round played with no input), map 3's log begins after it, report.py's map 3
and 5 windows move by it; the cheat chain taps F5 in the bonus round, then on map 3 (cheat.py: maps 1, 2, 3, 5, 1);
the boss scene's end is 560 s.

**Map 4 (F7a, 2026-11-18).** Round 4, map 4, now comes after the bonus round, then round 5 (map 3). The time-scripted
scenes with two forced clears or more (m3, m5 and their kin) and the boss scene pass over it as the builds before it
did: when fg_next leaves the bonus round (st_round 3), gate.tcl's gt_skip4 (a breakpoint, no emulated time) sets the
round to 4 first, so fg_next takes round 5 and map 3 restarts on the reference's VBL; their windows and the boss
scene's end stay as they were. The cheat chain plays map 4: after the bonus round, map 4 in play, a dump at +1.5 s
(`_m4`), F5 at +2.2 s, then map 3 as before (cheat.py: maps 1, 2, 4, 3, 5, 1; since M6a2 map 6 after map 5 in a build with it, M6_ON=1 since M6a5: 1, 2, 4, 3, 5, 6, 1); its READY? dumps are one more.

**Round 6 (F9, 2026-11-22).** Round 6, the second bonus round (round 3's code and data), now comes between map 3
(round 5) and map 5 (round 7). The time-scripted scenes and the boss scene pass over it as over round 4: gt_skip4 also
sets round 5 to 6 when fg_next leaves map 3, so map 5 restarts on the reference's VBL. The cheat chain plays it: after
F5 on map 3 it waits for round 6 on map 255 (a fault if map 5 comes first), taps F5 there every 3 s from 3 s after
it came, then map 5 as before; cheat.py checks that the bonus rounds seen (rounds 1-9 on map 255) are 3 and 6
(--bonus). The same-logic runs (tr.tcl) do not pass over it: a course that clears map 3 differs from a reference
made before F9.

**The user's longer holds (b6k, 2026-11-18).** The table gives test92's seconds; the runs now take them moved
by the holds the user ordered for reading time (b6j, 625433c): map 1 starts 184 VBLs (3.071 s) later (the
intro story's four pictures 30 VBLs more each, the riot's text 64 more), and a map after N forced clears N x 128
VBLs (2.136 s) later again (the clear's text and the next intro, 64 more each). The inputs (the keys after
the start press, the forced clears, the cheat chain's second F5) move by these exact VBLs (gate.tcl
`gt_late`), so the game meets them where it met them before; the dumps, windows, logs and ends by the same
shifts rounded to 0.1 s (queue.tcl `gt_mv`, report.py `WINDOWS`): map 1's dumps at 27.1-99.1 s and its windows
23.1-43.1 and 43.1-103.1 s, to 133.1 s (the turbo R's last dump 106.1 s since FIX28: its new game's story too, which on Normal still showed at 102.1 s); map 2's
dumps at 53.2-67.2 s, its window 35.2-68.2 s, its log from 27.6 s for 2,428 frames; map 3's 69.3-83.3 s,
48.3-89.3 s, from 45.2 s for 2,528; map 5's 69.5-99.5 s, 63.5-101.5 s, from 59.3 s for 2,428 (a log begun
inside a round change starts as early as before its second text and ends where it ended); the light's dumps
at 23.6, 24.6, 25.6 and 27.1 s, to 29.1 s; the watchers at 33.1 s. A run started at round 2, 5 or 7 (the
records' m2kr, m3t, m5t) shows that round's intro after the story too: 64 VBLs more (248 in all); the records
end at 133.1, 104.1, 74.1 and 89.1 s. A timing log's first line gives R#1 as it was when the log began (`# start R1=<v>`): immscan.py
takes the display bit from it until the log's first R#1 write.

| Run | Machines (seeds) | What it does | Logs |
|---|---|---|---|
| `m1` | e 11, x 22, g 33, c 44, p 55 | map 1's shooting walk (tools/openmsx_walk.tcl) to 130 s; dumps at 24-96 s every 6 s (the turbo R: 24-60, 66, 96 s) | ticks, pics, mus, log, hold, dumps |
| `m2` | e 5, x 6, g 7, c 9, p 8 | map 1 cleared by force at 24 s, map 2's drop, to 63 s; dumps at 48-62 s every 2 s | + tl from 24.5 s, 2,300 frames |
| `m3` | the same | cleared at 24 and 36 s, map 3's stairs, to 82 s; dumps at 62-76 s | + tl from 40 s, 2,400 frames |
| `m5` | e 5, x 6 | cleared at 24, 36 and 48 s, map 5, to 92 s; dumps at 60-90 s every 6 s | + tl from 52 s, 2,300 frames |
| `p1` | as `m1` | map 1's start, RoboCop standing, to 26 s; dumps at 20.5, 21.5, 22.5, 24 s | light, dumps |
| `wt` | e, x | the watchers' positive control: at 30 s a routine in RAM breaks the three rules of `checks` on purpose | the result line |
| `fr` | as `m1` | the front with no key to 76 s: dumps at seven moments a machine (queue.tcl FRONT_AT: inside phases where VRAM's shown area holds 1.5 s or more), the title's two whole (FRONT_STILL) | dumps |
| `ch` | e 11, x 22 | the cheat build's F5 chain; each round's PLAYER 1 READY? dumped (x_st_open + 0.6 s, at the VBL's end) | cheat, dumps `_m1 _m2 _m5 _m1b`, `_rdy1` to `_rdy5` |
| `bs` | e 5, x 6 | (b6c, in the cheat list) map 2's boss point on the cheat build: round 2 from the start, a plan a logic tick at a time (boss.tcl BS_PLAN: b5c's scene bw, b6's fight) through the van's fight, its fall, the passengers' way out and the clear to map 3, about 400 s (10 s of real time); dumps while the van is on (the first picture of the van drawn 120 ticks or more after the last, 10 at most), at a passenger's way out (VN_WO 15, 5) and at the clear's third tick | boss (`TAG_bs.txt`'s END line: the clear and map 3 reached), Frames, map 2's boss (every dump its `TAG_dumps.txt` lists, checkframe's van model: `--conv` with van.npz) |
| `m2s` | as `m2` | map 2 to its end without a shot, to 100 s; a dump a second at 55-99 s | as `m1` |
| `r<map>`, `<n><map>` | e 5, x 6 | same logic: map 1 (130 s), map 2 from round 2 (100 s), map 3 from round 5 (70 s), map 5 from round 7 (85 s) | keys, st, ram header; TRACE/TAG.ram |

Files in OUT, by run: `TAG_ticks.txt` (a line a logic tick, at `tk_go`: time, VBL count, ED-209's
phase, camera x, st_map, flow), `TAG_pics.txt` (a line a picture shown, at `vh_applied`),
`TAG_mus.txt` (the tunes asked), `TAG_log.txt` (the game's state every 0.5 s), `TAG_hold.txt` (every
pass of `tick`, with its map and flow, and of `tk_go` over the play window), `TAG_tl.txt` (the raster
timing log, tl.tcl's header tells its tokens; each VBL with the map), `TAG_dumps.txt` (the dumps made:
the time, the map, the round, flow), `dumps/TAG_<s>.*` (VRAM, registers, palette, RAM: what
tools/checkframe.py reads).

### One analyser by hand

    python3 tools/gate/frames.py --labels "$ROMS/game_a1" --map 1 --index "$OUT/e_m1_dumps.txt" "$OUT/dumps/e_m1_0*.vram"
    python3 tools/gate/front.py --ref tools/gate/ref_test92.tsv --still 35.1,73 --run e_fr "$OUT"/dumps/e_fr_*.vram
    python3 tools/gate/sprlines.py --labels "$ROMS/game_a1" "$OUT/dumps/e_m3_*.vram"
    python3 tools/gate/split.py --frames 2300 --map 2 "$OUT"/[excp]_m2_tl.txt
    python3 tools/gate/immscan.py "$OUT"/[excp]_m[235]_tl.txt
    python3 tools/gate/gap3.py --labels "$ROMS/game_a1" "$OUT"/[excp]_m[235]_tl.txt
    python3 tools/gate/idelay.py --labels "$ROMS/game_a1" "$OUT"/[excp]_m[235]_tl.txt
    python3 tools/gate/r800cmp.py --ref tools/gate/ref_test92.tsv --run g_m2 "$OUT/g_m2_tl.txt" --run g_m3 "$OUT/g_m3_tl.txt"
    python3 tools/gate/checks.py "$OUT"/*_res.txt
    python3 tools/gate/tunes.py "$OUT"/*_m[1235]_mus.txt
    python3 tools/gate/light.py --labels "$ROMS/game_a1" "$OUT"/*_p1_light.txt
    python3 tools/gate/speed.py --ref tools/gate/ref_test92.tsv --map 2 --end 63 --run e_m2 30 63 "$OUT/e_m2_ticks.txt" "$OUT/e_m2_pics.txt"
    python3 tools/gate/holds.py --ref tools/gate/ref_test92.tsv --map 2 --end 63 --run e_m2 30 63 "$OUT/e_m2_hold.txt"
    python3 tools/gate/stops.py --ref tools/gate/ref_test92.tsv --map 2 --end 63 --run e_m2 30 63 "$OUT/e_m2_ticks.txt" "$OUT/e_m2_pics.txt"
    python3 tools/gate/cheat.py --labels "$ROMS/game_a1c" "$OUT"/*_ch_cheat.txt
    python3 tools/gate/trram.py --labels "$ROMS/game_base" --labels-b "$ROMS/game_a1" --map 1 --trace "$TRACE" "$OUT/e_r1_ram.txt" "$OUT/e_n1_ram.txt"

Each one's docstring is its manual (`head -40 tools/gate/<name>.py`). Exit 0 is PASS, 1 FAIL, 3 PARTED
(same logic), 2 "the gate cannot judge" (a missing label, log or file, a line it cannot read: also
printed as FAIL). By hand, give each analyser the map and the end its scene has (report.py does).

### m6check: the map 6 steps' checks (M6b3b, 2026-11-25)

`tools/gate/m6check.py` runs the checks every map 6 step owes (each step had rebuilt them by hand, 20-30 tool calls)
and prints one verdict table. openMSX is driven only through the MCP, so it has three phases around the lanes:

    python3 tools/gate/m6check.py prep TREE BT WORK      # TREE the branch's checkout, BT its build tree, WORK scratch
    (msx_local_cmd "source {WORK/lane_a.tcl}" on one lane, "source {WORK/lane_b.tcl}" on the other: both return at once)
    python3 tools/gate/m6check.py wait WORK              # in the background: gqwait.py on both lanes; it always exits
    python3 tools/gate/m6check.py verdict WORK           # the table, then "PASS m6check: ..." or "FAIL m6check: ..."

- **prep** (each step capped): make rom and make test with M6_ON 0 and 1 (banklint, ramlint); tools/labrom.sh's prod, a1
  (TAG=93), a1c (TAG=93 CHEAT=1 INVULN=1), m6 (TAG=93 M6_ON=1) and m6c (TAG=93 M6_ON=1 CHEAT=1 INVULN=1: cheat.tcl's
  chain sets map 1's clock to 0:03 and wants 3 lives on every map; without INVULN the time out kills, and the chain
  stops at step 2: M6b3's "fault"); cmp of prod, a1 and a1c against main's references; the gate's ROMs (game_base,
  main's a1; game_m6; game_m6c), the records and the two lanes' drivers.
- **Lane a:** same logic, maps 1, 2, 3, 5 (`gt_jobs play m6 n`) and 4 (play4), e and x, replayed on m6 against the
  records on main's a1. **Lane b:** the cheat list on m6c: the chain 1, 2, 4, 3, 5, 6, 1, its frames and READY? texts,
  map 2's boss point.
- **verdict:** report.py's rows for the runs and the cheat list; trram.py for the 10 same-logic pairs, with
  mask_logic.txt plus mask_m6.txt (the fighters' FF block: M6_ON 1's stream keeps their logic in slots). report.py's
  "Too fast, VDP audit, MSX Pico+ watch" is INFO: its positive control (wt) belongs to the gate list.
- **Main's references** live in MAIN/build/m6ref (git-ignored): roms/ (prod, a1, a1c, and base: a1 with its labels and
  banks, SHA256SUMS.txt), rec/ (the records' result files, SHA.txt: the ROM they were made on) and trace/ (their RAM
  traces, gzipped). The records are made once and reused while main's a1 is unchanged. After a merge that changes
  main's M6_ON 0 product: build main's prod, a1 and a1c with labrom.sh, then `m6check.py ref ROMDIR`; the next prep
  finds no records of the new a1 and lane a records them first (lists rec and rec4); the verdict keeps them in REF.
  ROMDIR holds prod/game_prod.rom, a1/game_a1.rom (with a1's labels and banks) and a1c/game_a1c.rom, not labrom's flat
  folder. Since FIX29's follow-up, `ref` checks that layout (and `--rec`'s a1) before it touches REF: FIX28's and
  FIX29's first calls, given a flat folder, had emptied build/m6ref/roms.
- **By map (M6b3c).** mask_m6.txt's words carry the map they hold on: on map 1 the whole MAPRAM block is compared by
  address (trram.py's pairing words, `=@A..B?NAME=V`: map 1's words lie where maps 2-7 keep overlays whose labels
  M6_ON 1 moved, BU_DL and RB_SAV to C8C0h, FF_JOB onwards by FF_MAX 40); the FF block is masked on maps 2-7 only;
  C760h-C8FFh (the stream, RB_SAV, BU_DL) on maps 2-5 only, where main never writes it (M6b3c's write watchpoint over
  the 10 courses). The row "C760h-C8FFh unused by main" checks main's records for that on every run.
- **Partings.** A same-logic course PARTED at a known VDP gate (gates_logic.txt) is accepted, as the gate list accepts
  it; the table says so, and the last line counts them.
- **Map 5's fighters by record.** Their FF block is masked, so m6check compares main's FS_* of each record with the
  slot the m6 build holds it in (FF_ST, FF_OWN), at every tick it is live, up to trram's parting; FF_MP/FF_SH (the
  picture's pace: the stream's ff_pic walks the records) are counted apart.
- **Map 5's dome robots by block (M6S2d).** M6_ON 1 keeps their RAM at RBM_AT/RBM_B (M6b2b), inside C760h-C8FFh, where
  main keeps it at LF_RAM to LF_RAM + 97 and MAPRAM + 73-127; the gate reads no far23 labels, so trram named main's RB_TK
  "PMS+2" and failed map 5 at tick 2. mask_m6.txt masks main's copy on map 5, and m6check compares RB_BLK to RB_TK
  (far23's labels of each build) by offset at every tick up to trram's parting. Its negative control (m6's block read one
  byte off) fails all 234 ticks of e_n5.

### m7check: the map 7 steps' checks (F12a, 2026-11-26)

`tools/gate/m7check.py` is m6check adapted to a main that has map 6 (M6d, M6_ON 1), with map 7's flag M7_ON. The same
three phases (prep, the two lanes' `source`, wait, verdict) and the same rows, with these differences:

    python3 tools/gate/m7check.py prep TREE BT WORK      # make rom/test with M7_ON 0 and 1; labrom prod, a1, a1c, m7, m7c
    python3 tools/gate/m7check.py wait WORK              # in the background, as m6check's
    python3 tools/gate/m7check.py verdict WORK

- **The builds:** m7 (TAG=93 M7_ON=1) and m7c (TAG=93 M7_ON=1 CHEAT=1 INVULN=1) in place of m6 and m6c; prod, a1 and a1c
  (M7_ON 0, the product's) must equal main's byte for byte.
- **REF** is MAIN/build/m7ref (`--ref`, `$M7CHECK_REF`): main's prod, a1, a1c and the records on main's a1, set by
  `m7check.py ref ROMDIR` as m6check's (F12a set it from main facbad5: prod 8596e9628d8d, a1 4680a4342813, a1c
  2fa0f2b8853f; the records were made by the first run's lane a and kept).
- **The masks:** when REF's a1 has map 6 (its labels' M6_ON 1), mask_logic.txt plus mask_m7.txt (empty: m7 and main
  share map 6's RAM layout, so the FF block and C760h-C8FFh are compared). The rows "C760h-C8FFh unused by main" and
  "Map 5's fighters by record" are dropped (INFO): their premise, an M6_ON 0 main, is gone. With an M6_ON 0 REF, m6check's
  masks and rows come back.
- **One tick short:** a replay exactly one tick shorter than its record, the same over every tick it has, is accepted
  and the row says so: the harness's edge at the record's end (e_n3: 768 of 769, on M6d's records and again on F12a's).
  Two ticks short still fail.
- **The cheat chain:** 1, 2, 4, 3, 5, 6, 7, 1 when m7c has map 7 (its map blob's label M7_BANK: cheat.tcl's step 4.9,
  the dump `_m7`), else 1, 2, 4, 3, 5, 6, 1.
- **Proof (F12a):** on main (facbad5) PASS, 31 checks; the negative control (a copy of that run, 16 bytes of e_n2's replay
  flipped at tick 747 and x_n1's replay cut by two ticks) FAIL on exactly those two rows.

## 2. What each verdict means

Every gate is told which map and which moment it judges (report.py, from each job: the scene's map,
m1 1, m2 2, m3 3, m5 5, the records' by their round; its windows; its run's end; the VBLs its timing
log asked): a log, a window, a dump or a trace of another map, out of play (flow not 0) or of another
moment fails that gate, whatever its numbers.

| Gate | PASS means | A FAIL means |
|---|---|---|
| `runs` (the ROM) | every queue ended (its result file's last line), every job has one result line naming the SHA-256 of the ROM in ROMS and the machine its job asked, the labels are that ROM's (its `.bin` files its banks: code, far, far2, far3, ram2, snd, and far4 to far7 in a build whose labels name FAR4_BANK to FAR7_BANK, room r1 on, and the maps 2-7 overlay's `.ramx.bin` in RAM2's bank at RAMX_SRC, F5a's a4 on), the standard lists were run whole | results of another ROM, of a queue that did not end, a missing result, labels of another build, a list run in part: nothing of the table can be trusted |
| `frames` | every dump is a picture of its scene's map in play, made within 1 s of the second it was asked for, and is, pixel by pixel, what the conversions and the RAM say it must show (the verdict line ends in "): exact" and says "palette grade" and "HUD exact"): the play field (the top left too), the border the display uncovers (R#7 entry 1, the V9958's mask on), the HUD strip with tools/msxhud.py's colours, the stage's palette under the grade in RAM; every dump asked for was made. The count is of pictures (dumps made at one instant are one). Since map 2's look the set is the dump's map's (checkframe `auto`: tools/convsets.py, stage 1's for map 1 and the maps not yet BUILT, build/conv/m27's for the others), each gunman up high drawn from his object palette's atlas, and each enemy sprite's picture the one its type, +$13, +$1E, frame and facing make in the set's blob (never the engine's DR_PIC alone) | pixels differ (checkframe names the box and writes `<dump>_diff.png`), a palette that is not the grade's ("NOT grade"), a register wrong ("NOT exact: R#7 ..."), a picture its logic does not make ("PICTURE NOT AS ITS TYPE MAKES IT"), the enemies' blob not the map's set's ("SET NOT AS ITS MAP'S"), a label missing ("the check cannot judge"), another map, out of play, a dump made late, or a dump missing |
| `front` | at each of the front's moments (seven a machine) VRAM's shown area, with the registers that choose it, is the reference's byte for byte, and at the title's still moments the palette, every display register and the rendered picture too | the frozen front changed: a picture, a text, its timing by more than its phase allows (`--front-dumps` shows where) |
| `split` | every frame with the display on at line 199 has its one split: its display off inside line 199 after the latch and before line 200's, its display on before line 203's; no register or colour that acts at once inside line 199's active area or in the strip's glyph lines; no other display off and on in the picture (a set-up's lasts 30 frames or more); each log has the VBLs its job asked and is of its scene's map | a line of the play field or of the HUD would show the wrong page, scroll or colours, or blank, on a real machine: the HUD glitch family (test88, test89); a frame without its split; a log cut short |
| `palseq` | every palette write of the timing logs (all five machines) is the colour the map of its frame shows (its set's .show.pal or .pal under the default grade; entry 11 also the texts' edge, tools/convsets.py TX_EDGE), and every write inside the split's band (lines 199-203) the HUD's | a frame with another map's colour (a stale palette after a map change), the HUD's colours in the play field, a wrong grade |
| `texts` | the cheat chain's READY? dumps: every round's display lines 0-199 equal map 1's, RGB pixel for pixel, and the chain reached a map of maps 2-7's set | READY? or PLAYER 1 does not look as on map 1 on some map (its edge red: entry 11 the map's) |
| `immscan` | no write that acts at once (R#2, R#7, R#23, R#25-R#27, the palette) lands in a shown line with the display on, anywhere in the frame | the same family, outside the split: a VBL's write that came late, a set-up made with the display on |
| `gap3` | after every S#1 read that may take FH the next port 99h write is 21 us or more later and its register byte 29 us or more (the VBL's entry read, which cannot take FH, apart) | the Hotbit would lose that write: dots, a line above the HUD (test44-46). openMSX shows nothing |
| `idelay` | every log has its splits and no display off came late; the number is how long the worst DI section of the main program held the split's interrupt, and the margin left before line 200's latch | a DI section grew: the split is late in some frames; or a log without a split |
| `r800cmp` | the turbo R's split writes land where the reference's did (12 VDP ticks), and every frame with the display on has its one split (split.py's frame by frame count, without its at-once rules: the R800's last palette write lands in line 203) | the R800's routine or what runs before it changed its timing: look at the slots that moved (the R800's split has almost no room left); or a frame without its split |
| `checks` | no VRAM access too fast for the VDP, no VDP access of the main program the interrupt could split, nothing read at B800h-BFFFh with the SCC mapped, every run of the harness ended whole, and the three watchers counted in their positive control (`wt`) | lost VRAM bytes on a real VDP; a torn register pair; the MSX Pico+ rule broken; the harness itself failed (then nothing of that run counts); or a watcher that no longer fires (its zeros prove nothing) |
| `tunes` | each map asks for the arcade's tune first, and each scene's log has a tune asked on its own map | a map's tune table or its start changed; a scene that never reached its map |
| `light` | every row the police car's light writes comes from FAR2's phase data, with FAR2 mapped | the bank at A000h was another's: garbage pixels at the car (test84-89) |
| `speed` | per run and window (and a window of the whole run): ticks a second, pictures a second, the longest gap between two pictures and the longest tick (every one counted, none left out), the time without a picture (gaps over 0.5 s summed) and the seconds from the window's last picture and last tick to its end are not worse than the reference's beyond the tolerances (5 %, 10 %, +34 ms, +2 VBLs, +0.5 s); every tick of a play window on the scene's map in play; a row the reference lacks fails | slower, a stop (0.9 s or less), a game that stopped for good, another map or moment, or a scene that changed: look, explain, and only then save a new reference |
| `holds` | the V9938's held passes (the whole game stopped while a page is built) are not more than the reference's (+2 passes) nor longer (+0); the longest gap between passes of `tick`, their gaps over 0.5 s and the last pass before the window's end not worse than the reference's (+34 ms, +0.5 s); every pass on the scene's map in play | the user's "anda e para": the page build fell behind the camera again; or the game stopped |
| `stops` | pictures that came 7-30 VBLs late with one tick run are not more than the reference's (+2, +12 VBLs lost); the pauses (gaps over 30 VBLs, none left out) no more, their VBLs and the last picture before the window's end not worse (+30 VBLs); every tick on the scene's map in play | freezes of another cause than the page build; a long stop; a game that stopped for good |
| `cheat` | the cheat build's F5 chain goes through its maps to the title and a new game, energy 40 and 3 lives throughout, one map a press | the play-test build misleads its tester |
| `same logic` | two builds given the same inputs a tick agree on every byte that is logic over every tick of the record (the replay runs to the record's end), every logic byte of the record has its counterpart by name in the other build, and both start on the scene's map | "unexplained": a byte of the logic changed that no gate accounts for; a replay short of its record; a renamed or missing variable; the start round not applied. PARTED (not a PASS, the gate INCOMPLETE): the builds part at a known VDP gate (gates_logic.txt); the tick, the bytes and the gate's own bytes with their values are the evidence to read |
| `gate` (report.py) | every row above, and every extra row, passed | `FAIL`: one failed. `INCOMPLETE`: none failed, one was not run or PARTED |

## 3. test92's numbers (the reference)

test92 (`make rom TAG=92`, SHA-256 15deafb8e265834fa52713d2a6cefddaaf14da98b1ce178ea7cae91b6a58177e;
its cheat build 5bc106fd...), run with this harness on 2026-11-13 after g0_check's fixes (the three
standard lists and the same-logic records and replays on itself: `PASS gate: 26 gates PASS, 0 FAIL`;
build/archive/m2/room/g0.md, "Fixes after the check"). ref_test92.tsv was saved from that run; every
number it shares with the reference of the run before the fixes is the same (424 of 424).

| Gate | test92 |
|---|---|
| runs | 47 runs in 4 queues (gate 24, cheat 2, front 5, same 16), each result with the ROM's SHA-256 and its machine; the labels the ROMs' |
| frames | map 1 61 of 61 pictures (13 a machine, the turbo R 9), maps 2, 3 and 5 92 of 92, the light 20 of 20, the cheat chain 8 of 8; no "NOT grade"; every one its scene's map in play, made within 1 s of its second |
| front | 35 moments (7 a machine), each the reference's byte for byte (the title's 9 whole pictures too) |
| split | 23,142 frames with the display on at line 199 in 10 logs (23,403 judged), each with its one split (Expert, HB-F1XDJ, C-BIOS MSX2 and MSX2+: maps 2 and 3; Expert, HB-F1XDJ: map 5); none without, double, early or late; 4 display offs for a set-up (map 2's round change, 63-66 frames); display off 199/634 to 199/1144, display on 202/358 to 202/868 |
| immscan | 0 in a shown line with the display on (247,422 in the blank lines, 258,902 in the vertical blank, 82 in map 2's set-up frames with the display off) |
| gap3 | 103,464 reads, none under 21/29 us; least 29.1 us and 34.6 us (iv_fh, fx_restart); 23,136 VBL entry reads outside the rule (16.5/22.1 us) |
| idelay | 23,156 splits, worst delay 69.7 T (99.9 %: 58.0 T), least margin to the latch 65.0 T |
| r800cmp | 49 slots (34 on map 2, 15 on map 3), 6 VDP ticks from test90's; every frame with the display on has its split (2,196 of 2,299 frames on map 2, 2,398 of 2,398 on map 3) |
| checks | too fast 0, audit clean, Pico+ 0 on every run (the front's too); the watchers' control counted 56 and 54 accesses too fast (of 1,920 writes 12 T-states apart), its pair and its read |
| tunes | map 1: 1, map 2: 6, map 3: 1, map 5: 1; each scene's log with its own map's |
| light | 597 writes (111-138 a machine), all FAR2's bytes |
| cheat | maps 1, 2, 5, 1 in play (map 3 skipped by the held F5's second press), the title, a new game |
| same logic | test92 replayed on itself: no logic byte differs over the records' every tick in 8 runs (10,257 ticks). Against the control (CAD=1,8,5,1, build/m2/room/rom): PARTED at bm_on on map 1 (ticks 436 and 444) and map 5 (171, 170), at cam_y on map 2 (490, 741), each with its gate's bytes as evidence; map 3 the same over the records' every tick (969 and 1,105) |

Speed, holds and stops, run by run (ref_test92.tsv has them all):

| Run | Window | Ticks/s | Pictures/s | Longest gap | Longest tick | Holds (passes, VBLs) |
|---|---|---|---|---|---|---|
| Expert map 1 | 20-40 s | 19.6 | 16.9 | 167 ms | 11 VBLs | 19 (28, 84) over 20-130 s |
| | 40-100 s | 14.0 | 8.2 | 268 ms | 13 VBLs | |
| HB-F1XDJ map 1 | 20-40 s | 22.3 | 17.0 | 134 ms | 7 VBLs | none |
| | 40-100 s | 14.9 | 7.8 | 250 ms | 10 VBLs | |
| FS-A1GT map 1 | 20-40 s | 29.9 | 29.9 | 67 ms | 3 VBLs | none |
| | 40-60 s | 28.9 | 28.8 | 83 ms | 5 VBLs | |
| C-BIOS MSX2 map 1 | 20-40 s | 19.0 | 17.2 | 350 ms | 21 VBLs | 21 (36, 108), one of 6 passes |
| | 40-100 s | 13.5 | 8.2 | 251 ms | 13 VBLs | |
| C-BIOS MSX2+ map 1 | 20-40 s | 22.6 | 16.9 | 134 ms | 7 VBLs | none |
| | 40-100 s | 15.2 | 7.9 | 250 ms | 10 VBLs | |
| Expert map 2 | 30-63 s | 19.4 | 13.6 | 167 ms | 9 VBLs | 4 (5, 15) |
| HB-F1XDJ map 2 | 30-63 s | 22.0 | 13.3 | 184 ms | 8 VBLs | none |
| FS-A1GT map 2 | 30-63 s | 29.9 | 29.9 | 67 ms | 3 VBLs | none |
| C-BIOS MSX2 map 2 | 30-63 s | 19.3 | 13.5 | 184 ms | 10 VBLs | 5 (8, 24) |
| C-BIOS MSX2+ map 2 | 30-63 s | 22.1 | 13.4 | 184 ms | 8 VBLs | none |
| Expert map 3 | 41-82 s | 18.9 | 9.6 | 184 ms | 9 VBLs | none |
| HB-F1XDJ map 3 | 41-82 s | 21.1 | 10.2 | 200 ms | 9 VBLs | none |
| FS-A1GT map 3 | 41-82 s | 29.6 | 29.6 | 50 ms | 3 VBLs | none |
| C-BIOS MSX2 map 3 | 41-82 s | 18.9 | 9.5 | 184 ms | 9 VBLs | none |
| C-BIOS MSX2+ map 3 | 41-82 s | 20.2 | 9.3 | 184 ms | 8 VBLs | none |
| Expert map 5 | 54-92 s | 15.1 | 12.1 | 367 ms | 23 VBLs | 2 (7, 21), one of 6 passes |
| HB-F1XDJ map 5 | 54-92 s | 20.2 | 10.7 | 184 ms | 7 VBLs | none |

The holds' windows are now the play windows (map 1's 20-40 and 40-100 s, from the 20-130 s probe).
Each scene also has a window of its whole run (from 8 s to its end: the forced clears' 4.7-5.3 s
without a picture are in it, and the turbo R's map 1 game over, 21.7 s), judged on the time without a
picture and the last picture and tick before its end. A held pass under test92's pace takes 3 VBLs,
not 2: the Expert's 5 held passes on map 2 are 15 VBLs (0.25 s).

The extra walk (`m2s`) fails as an extra row now counts: the HB-F1XDJ's and the C-BIOS MSX2+'s frames
at 69 and 70 s are not exact (7-11 pixels at map x 974-977, display lines 73-79), and the walk clears
map 2 at about 84 s (83.8 s on the HB-F1XDJ): its dumps after that show map 3, not its scene's.

## 4. Limits

What openMSX does not model, so no gate here can see it (the rules come from the user's machines):

- **The V9938's R#18 fault** (Hotbit): R#18 or R#23 changed while a VDP command runs corrupts the
  command (dots). The code stops the command first (msx/vdp.asm cmd_stop); a change of that code, of
  the bands or of the split's order needs the Hotbit.
- **The writes lost after an S#1 read** (Hotbit): `gap3` measures the gap the rule asks for; whether a
  given V9938 needs 21/29 us or more is the real machine's to say.
- **FH lost to polls**: a real V9938 misses latched line matches polled at some phases. The code takes
  FH by interrupt; no gate checks that a new poll was not added.
- **The MSX Pico+**: `checks` watches the read rule (B800h-BFFFh with bank 3Fh at 9000h); the Pico+'s
  page cache and its other habits are not modelled.
- **Too fast** is openMSX's model of the VDP's access slots, counted only with its setting
  `too_fast_vram_access` at `real` (the gate sets it, and `wt` shows it counts: of 1,920 VRAM writes
  12 T-states apart in the game, the display and the sprites on, 54-56 were lost; 32 such writes
  during the front were not). A real V9938's slots are the model's only as far as openMSX knows them.
- **Power-on RAM**: every run fills the RAM from a seed, one pattern a run, not every pattern.
- **The raster model** is openMSX 21's (gatelib.py: a line is 1,368 ticks, R#1 acts from the next
  line's latch at tick 144 + 4 (h - 7), the active area is 258-1282 + 4 (h - 7), an IRQ probe fires
  0-200 ticks late and the grid comes from the earliest VBL probe). Another openMSX version: check
  those numbers before trusting `split`, `immscan` and `idelay`. The standard runs are 60 Hz machines
  (262 lines a frame); a 50 Hz machine's timing log needs the analysers' `lines` set to 313, which
  their command lines do not offer yet.
- **The split's own numbers** are the split's design (msx/isrfar.asm): its FH at the end of display
  line 197, R#1 = 34 and 98 for the display off and on, the play field's last line 199. A split
  moved or written otherwise shows as frames without their split or as late display offs: a FAIL
  that asks for the analysers to follow, not a silent pass. A display off of 30 frames or more is
  taken for a set-up (test92's round change: 63-66 frames); a shorter one is a black flash.
- **The front's moments** lie inside phases where VRAM's shown area holds 1.5 s or more on each
  machine (test92); a change of the front that moves those phases (by the user's order) needs them
  measured again (queue.tcl FRONT_AT, FRONT_STILL). The attract's colours cycle every VBL, so its
  palette is compared only at the title's still moments; the intro story (after a key) is not dumped.
- **The turbo R's map 1 walk** ends in a game over (its game runs faster than the walk's keys were
  made for): at 63.8 s on Normal (test92 to test93), at 72.4 s in ED-209's fight on Hard (fid2 on), a
  new game's first picture at 94.3 s. Its windows end at 60 s, its dumps are 24-60, 66 (the fight) and
  96 s (the new game; 90 s up to F5a's a8, which fell in Hard's game over: report.py WINDOWS_TAG,
  queue.tcl's job list), the whole-run window holds the rest.

What the analysers trust:

- **`frames` draws what the engine's logic holds.** checkframe builds the expected picture from the
  RAM of the dump: the camera, each object's place, the cuts the sprite budget made, the HUD's latched
  values; since map 2's look an enemy sprite's picture is looked up from its slot's logic (type, +$13,
  +$1E, frame, facing) and must be DR_PIC, and a gunman up high's atlas is his palette's. A wrong logic
  passes: an enemy in the wrong place, a wrong frame of the right enemy, a sprite the budget dropped, a
  thug that should not be there. It checks that the VDP shows what the engine's logic means, not that
  the logic is the arcade's. Fidelity is section 3.1's audit (REA, MAME beside the port), not this gate.
  The field objects' pictures (fo_pic) may lag their logic while a job waits: they are drawn as fo_pic
  says.
- **`palseq` allows entry 11 to be map 1's on any map** (READY?, PLAYER 1, GAME OVER): that READY?
  shows it is `texts`'s; that the scene shows the map's own is `frames`'s (a dump's palette is the
  map's under the grade). GAME OVER on maps 2-7 is no gate's (no standard scene ends a game on map 2:
  map 2's look checked it in a lab, build/archive/m2/look/look.md).
- `frames` checks the instants dumped (13 a walk, 9 on the turbo R, 8 a scene), each where the VBL has
  just shown a picture. A glitch between two dumps, or one that lasts less than a picture, is not seen; the split
  between the play field and the HUD is not in a dump at all (that is `split`'s and `immscan`'s).
- A dump's RAM is read at the labels' addresses from E000h (tools/openmsx_game.tcl rg_dump,
  tools/checkframe.py): if VARS moves, both must follow. The gate does not guess then: each dump's
  map, read from its RAM, must be the one the run wrote down when it made the dump (read in openMSX
  by the label), or the frame fails.
- **`gap3`'s "took FH"** is a proxy: an FH IRQ rose since the last S#1 read. It is exact while IE1 is
  on. Its one exemption (the VBL's entry read) is found by the labels isr_rom and is_gapx.
- **`speed`, `holds`, `stops`** compare with a reference run of the same scenes. A scene that
  changes (new enemies in map 2) moves the numbers honestly: the FAIL asks for a look, and the new
  reference is saved once the difference is explained. They are one way (faster passes), and a gap
  over a second is counted in VBLs from the time (the VBL count starts again with a round).
- **The walk's game over** comes after the windows on the Expert (110.7 s), the HB-F1XDJ (101.6 s)
  and the C-BIOS MSX2+ (116.4 s): a game that stops in the game over is seen only by the whole-run
  window's last tick, and a front that fails to come after it is not seen at all (the front gate
  starts from power-on).
- **`same logic`** says two builds agree, not that either is right. PARTED is an attribution from
  gates_logic.txt (every differing byte one a rule names, that rule's own gate bytes differed at that
  tick or the one before), with its evidence printed: read it. After the builds part nothing more is
  compared, so a parting is never a PASS. A name in mask_logic.txt masks the label's bytes up to the
  next label: a new variable put right after a masked one is masked with it (and a new variable of
  the replay's build is listed, not judged: its effect shows in the record's bytes). A replay holds
  the last tick's keys through a round's change, where the record's keep changing by the clock: the
  replay's time may differ there by microseconds (map 2's replays do), its logic does not.
- **The cheat chain** checks the cheat build, a different ROM from the candidate.
- openMSX's own boot scripts stay as they are in a run (the cassette player and the MSX joysticks are
  plugged, reverse collects its snapshots); the harness removes only its own breakpoints and timers.

## 5. Changing the harness

- A new address: use `[L name]`, `[B name]`, `[W name]` and add the label to `GT_NEED` in gate.tcl.
  tests/test_gate.py fails when the two disagree, and when a file here writes an address of the ROM
  as a number. `gt_labels` refuses a ROM that lacks a listed label, before any run.
- A new gate: an analyser with `run(...) -> (ok, gate, text, lines)` and `run_main`, a row in
  report.py (given the map and the moment it judges), a negative control in negctl.py, synthetic
  cases in tests/test_gate.py, a line in section 2.
- A new scene or map: its keys in `gt_keys`, its job in `gt_jobs`, its map in gatelib.SCENE_MAP, its
  windows in report.py (`WINDOWS`, `GATE_SCENES`). Never change a standing scene's keys, clears or
  seeds: the runs stop being comparable with every gate before (its dumps' seconds may move: a dump
  only reads).
- The Tcl traps (build/archive/m2/AGENT_RULES.md): a new session has no procs; breakpoints and timers
  survive between runs (`gt_clean`); a breakpoint's condition that fails does so silently (hence
  `gt_fault` and the `ERROR` in a result line); openMSX's expr has no max(); "012" is octal there.

## 6. The V9990 edition's machines and bench (K0, 2026-11-30)

### The machines
The edition runs on an MSX turbo R with a GFX9000 (docs/V9990_PLAN.md). Its machines are named
`MACHINE+EXTENSION` wherever a job takes a machine (tools/openmsx_game.tcl `rg_fresh`):

| Tag | Machine | Notes |
|---|---|---|
| `v` | `Panasonic_FS-A1GT+gfx9000` | runs (openMSX 22.0, MSX-AI's isolated home) |
| `w` | `Panasonic_FS-A1ST+gfx9000` | defined, but does not start: its firmware (`fs-a1st_firmware.rom`) is not installed in the isolated home, so the machine switch fails (K0's run w_k0) |

- `rg_fresh` switches to the machine, inserts the ROM in slot 1 (`carta`) as a Konami SCC ROM (the edition's
  2 MiB ROM), then runs `ext gfx9000` (openMSX 22's installed extension). As on the gate's other machines, the
  machine is freshly powered with random RAM: `rg_ram_random SEED` fills the main RAM and, on these machines,
  `rg_v9_random` fills the V9990's VRAM and palette (openMSX starts its VRAM as 00h/FFh halves; a real chip's
  holds anything), so a picture shows only what the program wrote.
- **Slots (K0's `slotmap` and `iomap`, OUT/v_k0_slotmap.txt):** the ROM in slot 1 (slota), slot 2 (slotb) free;
  the GFX9000 takes **no slot**: its config (share/extensions/gfx9000.xml) is a V9990 at I/O 60h-6Fh only
  ("port 60-6F: I/O Sunrise GFX9000"). The FS-A1GT's own devices: 0-0 BIOS and BASIC, 0-2 MSX-MUSIC, 0-3 the
  opening ROM, 3-0 the RAM, 3-1 the sub-ROM and kanji driver, 3-2 the FDC, 3-3 the firmware.
- Any job kind runs there by naming the machine: `{g ROM Panasonic_FS-A1GT+gfx9000 v_m1 ...}`.
- Never `renderer` or `videosource`: headless openMSX shows no V9990 picture, and a renderer would open a window.

### The dump
On a machine with a V9990 every `rg_dump` (every gate dump: `gt_shown`, `rg_dump_at`, ...) also writes, beside
the V9958's files, `rg_dump9 PREFIX FRAME TICK`:
- PREFIX.v9vram: the 512 KiB of `Sunrise GFX9000 VRAM`, in the chip's order (P1 linear, the bitmap modes
  interleaved);
- PREFIX.v9regs: the 64 registers (`Sunrise GFX9000 regs`), as numbers;
- PREFIX.v9pal: the palette (`Sunrise GFX9000 palette`): R, G, B, 0 an entry, 256 numbers;
- PREFIX.v9: `time T frame F tick K`. In a gate run F is the gate's count of pictures shown (`::gt_np`) and K its
  count of logic ticks (`::gt_nt`); `rg_dump9` called by itself takes them as arguments ("-" when unknown).

`python3 tools/v9990screen.py PREFIX OUT.png [--scale 2]` renders a dump: P1 (both layers, their scroll, R#27's
priority region, the backdrop, the palette banks, the sprites with the 16-a-line rule and their priority bit) and
B1 at 2, 4 and 6 bits a pixel and 16 bits direct, transcribed from openMSX 22.0's src/video/v9990 (its docstring
cites the lines).

### The bench
The test ROM (msx/v9k/v9test.asm, `make v9k`: build/v9k/game_v9test.rom, .labels, .frames) draws three scenes
whose every pixel follows from tools/v9k/v9scene.py, and times the R800's uploads. One list, on each machine of
`::GT_V9`, each job a fresh machine:

    source {<checkout>/tools/gate/gate.tcl}
    gt_init {OUT} {<checkout>/build/v9k} {TRACE}
    gq_go v9k [gt_jobs v9k v9test]

and `python3 tools/gate/gqwait.py "$OUT" v9k` in the background, as for every list. Each job (`v9_go`,
tools/gate/v9k.tcl) dumps the frames listed in game_v9test.frames into OUT/dumps/TAG_fNNNN (the tick is the scene),
writes OUT/TAG_slotmap.txt and OUT/TAG_v9res.txt (GETCPU and the timer's counts: a count is 3.9102 us), and ends
`ok` when the ROM finished on the R800 with every dump made. Then:

    V9K_DUMPS="$OUT/dumps" python3 -I -m unittest discover -s tests -p test_v9990screen.py -v

checks every dump against tests/v9k_model.py's pictures (drawn from the scene description and the manual's rules,
not from the renderer), the command engine's copy, and the negative controls. A new reference run's fixtures:
`python3 tools/v9990screen.py --fixture OUT/dumps/v_k0_fNNNN tests/data/v9k/v_k0_fNNNN.json.gz` (the bytes the
picture reads, a few KB), which `make test` checks with no openMSX.
### The V9990 edition's start-up (D1, 2026-12-01)

Release 1.0.1 of the MSX2 edition fixed two start-up faults that this edition shares (docs/M1F500.md, docs/M2MFR.md):
a disk ROM that the BIOS starts before the game (its H.TIMI hook on the game's RAM; its RAM search writing the game's
6000h bank register, 711Ch) and the MegaFlashROM SCC+ SD's OPFXSD 1.18, which loads 255 of a 2 MiB ROM's 256 banks.
`tools/v9k/startup.tcl` runs a game ROM on the turbo R's set-ups, each with the gfx9000 and the moonsound, on fresh
machines with random RAM; `tools/v9k/startup.py` judges its log (its docstring and the Tcl file's header are the manual):

- `a` the disk-first set-up, the turbo R's form of set-up `d` (tools/gate/v9k.tcl GT_V9D,
  `Panasonic_FS-A1GT+gfx9000+moonsound+@DDX_3.0` wherever a job takes a machine): the DDX 3.0 in slot 1, the ROM in slot 2;
- `b` a slot expander in slot 1: the DDX 3.0 in subslot 1-0, the ROM in 1-1;
- `c` the MegaFlashROM SCC+ SD flashed by its ROM disk's OPFXSD 1.18 (`su_flash`, M2MFR's way);
- `p` the ROM alone in slot 1.

A run is idle (90 s: at its end IM 2, SP in CFxxh, the V9990's frames moving) or played (the shooting walk, 75 s: map 1
with IM 2 from init + 20 s, a V9990 dump at 60 s to look at); the BIOS hooks entered after init are counted. Release
1.0.0's start-up (main before D1, 8ac44a1) freezes on `a`: the control.

    source {<checkout>/tools/v9k/startup.tcl}
    su_init {OUT}
    set jobs [list [list ai Panasonic_FS-A1GT [su_set a {ROM}] 2 idle 502 {LABELS}] \
                   [list cp Panasonic_FS-A1GT [su_set c] {1 0} play 510 {LABELS}]]
    su_flash Gradiente_Expert20 {OUT/sd.img} {DIR} {opfxsd rom.rom} [list su_run $jobs]    ;# DIR holds ROM.ROM
    python3 tools/v9k/startup.py OUT/su_log.txt

