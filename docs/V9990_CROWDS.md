# The crowds: v1.0.0's caps, and their lifting (K2a, 2026-11-30)

The user's decision for this edition: "multidões, todos os inimigos que possuem no arcade". This file lists
every cap or crowd compromise in v1.0.0's logic, the arcade's value with its source (V verified, I inferred),
and the plan to lift it. K2a built the first structure (crowd slots) and used it for the street thugs of maps 1
and 2. K2b takes the rest.

## 0. In short
- **21 caps or compromises found** (section 1). **Lifted in K2a:** the one street slot for the street thug $2B on
  maps 1 and 2. Map 1's course now brings 22 $2B (v1.0.0: 11; MAME: 22), and map 2's brings 4 (v1.0.0: 0; MAME: 4).
- **Lifted in K2b:** the street walker $01 and the bald thrower $1D take the crowd slots too (msx/enemies.asm
  xs_turn). Map 1's course: $01 9 (MAME 10, K2a 6), $1D 2 (MAME 2, K2a 1), the largest crowd 13 (MAME 14, K2a 11).
  Map 2's: $01 7 (MAME 7, K2a 3), the largest crowd 9 (K2a 5). No tick over 33.4 ms (section 5).
- **The damage x2 is not in v1.0.0.** RoboCop's losses are the arcade's own (x1) on every map (section 4).
- **The logic's time a tick on the R800**, with the crowd slots: map 1 5.5 ms median, 12.0 p99, 9.4 for the
  worst 8 ticks; map 2 6.5 / 11.5 / 11.2. Kept (adding the interrupt, the sound and R = 7 ms): 17.4-19.0 ms median,
  22.0-23.7 ms for the worst 8 ticks, and no tick over 33.4 ms (section 5).
- **What still caps maps 1-2** (section 3): the other street types ($01, $1D, $03 with $04, $09, $05) still share
  the one street slot; the field slots' turns for $02; EB_N 6 against the arcade's 12 on map 1's course; the
  explosions $0E and the grenade objects $1E. Map 1's six crowd slots were all in use at times.

## 1. The inventory
Step: K2a = done here; K2b = the next step. File and label give where the cap lives in v1.0.0.

| # | Cap or compromise | Where | v1.0.0 | The arcade (V/I, source) | Plan | Step |
|---|---|---|---|---|---|---|
| 1 | **One street slot** | msx/enemies.asm en_update (slots 0-1, eu_slot), sp_slot (C = 0), spq_of; msx/budget.asm's header (two slots) | one street walker at a time; the others wait in the street queue | obj_spawn ($2822) puts each record in the first free object of 30 ($FF8FC8-$FF9837), and drops it when none is free (V: ARCADE_ANALYSIS.md, "Spawns, objects, hits") | crowd slots (section 2) | **K2a for $2B on maps 1-2; K2b for $01 and $1D there; K3l for the motorcycle $05 (map 1)**; the type bank's types ($06, $09, $03 with $04) and maps 3-7 next |
| 2 | The street queue's drops | msx/ram.inc SP_WAIT 8; msx/enemies.asm sq_push (full: the oldest dropped), sp_turn with q_exp (msx/ram2.asm: dropped once the camera has moved 256 px) | records lost while they wait | none: no queue (V, as row 1) | gone once every street type has a crowd slot | K2b |
| 3 | The up-high sprite slot (slot 1) | msx/enemies.asm sp_slot (sps2: $01 variant 4, $1D variant 2) | one at a time | no limit of its own (30 objects; V, row 1) | crowd slots | K2b |
| 4 | The types sp_slot passes over | msx/enemies.asm sp_slot, ty_q_x / ty_has (the map's type bank) | a type that neither the fixed code nor the map's bank plays is dropped | every record spawns (V, row 1); on map 1's MAME walk, 8 $0E, 2 $1E and one $07 spawned, against one $0E in the port (V, section 3) | list them by map (tools/spawnlist.py --stage N, its PORTED column) and port them | K2b |
| 5 | The field slots' turns | msx/field.asm FO_N 5; msx/ram.inc fo_lim; msx/enemies.asm eu_fo (fo_free: a slot waits for its last picture's erase; fo_count against fo_lim) | five gunmen $02 up high at most, and they take turns | $02 up to 11 alive and 9 in view on map 5 (V: ARCADE_ANALYSIS.md, map 5's crowd); on map 1's course, 17 $02 spawned in MAME and 9 in the port (V, section 3) | the gunmen as crowd objects; fo_free's wait goes with the V9958 renderer | K2b |
| 6 | The replacements | msx/ram.inc RP_N 2; msx/enemies.asm rp_add, rp_tick | two pending replacements at most | each dead $02's own replacement (obj_02_again; V: the comment at rp_tick, MAME m1n) | a replacement for every dead $02 | K2b |
| 7 | **M5_CAP 2** | tools/mkrom.py M5_CAP; msx/far6.asm ty_m5; msx/far23.asm x_m5q | map 5's troopers $08 two at once, which plays as one at a time because the street slot is never free (FULL_PORT_PLAN.md, F10c) | $08 up to 17 alive and 11 in view (V: ARCADE_ANALYSIS.md, map 5's crowd) | crowd slots | K2b |
| 8 | **RB_CAP 1** | tools/mkrom.py RB_CAP; msx/far23.asm rb_room, RB_N 2, RB_PQ | map 6's dome robots one at a time: 5 of 16 appear (the user's choice for speed, 2026-11-25) | $1C up to 8 alive on map 6 and 6 on map 7 (V: ARCADE_ANALYSIS.md) | blocks for all of them | K2b |
| 9 | RBV (map 5's dome robots) | tools/mkrom.py RBV; msx/far23.asm x_o1c | on in the product | $1C 2 at once on map 5 (V) | check the count on map 5's course | K2b |
| 10 | FF_SLOTS 24 | tools/mkrom.py FF_SLOTS; msx/ram.inc FF_S (fighters.inc) | maps 6-7's fighters' stream in 24 slots | $1F up to 7 and 14 alive; the stream's peak was 17 on map 6 (V: ARCADE_ANALYSIS.md, m6b1) | likely not binding (I); check it | K2b |
| 11 | **EB_N 6** | msx/ram.inc EB_N, eb_tab (E480h-E4DFh; bcnt at E500h is page-aligned, so the table cannot grow there); msx/bullets.asm | six enemy projectiles | 20 (V: proj_spawn $6FB2 makes one while fewer than 20 are out); up to 12 at once on map 1's course (V, section 3) | 20 entries in the new RAM (section 2) | K2b |
| 12 | Map 3's slabs | msx/far17.asm SB_N 5, SB_NS 3; their blocks swap through en_on (SB_SAV) | three slabs | "the arcade's groups: three at most" (I: far17.asm's comment; to be checked in REA) | none if REA agrees | K2b (check) |
| 13 | Map 5's troopers one at a time | = row 7 | | | | K2b |
| 14 | The dome robots one at a time | = row 8 | | | | K2b |
| 15 | C1 | FULL_PORT_PLAN.md (merged 95d6037); msx/solids.asm:76 | only the free skip of the animated scenery's scan was built: no crowd cap (V) | n/a | nothing to lift | none |
| 16 | CAD1 / CAD2 | Makefile CAD ?= 4,8,4,3,2; msx/far2.asm x_cad_set | a picture every 1-4 ticks (map 1 up to 3); the logic runs every tick | a picture a tick | the renderer's pace, not the logic's: K3 draws a picture a tick (CAD=1,8,5,1) | K3 |
| 17 | The damage x2 | n/a | **not in v1.0.0** (section 4) | x1 | nothing to return | none |
| 18 | The hostage's slot H | msx/enemies.asm sp_turn (h_on: the street slot takes no new enemy while she runs); msx/ramx.asm h_step | one hostage at a time | each $03 has its own $04 (V: ARCADE_ANALYSIS.md, $FF9838) | one H block for each pair | K2b |
| 19 | Map 2's van children | msx/van.asm vr_slot, x_vb_run; msx/enemies.asm en_step (cur_slot 0) and spt_rec (records 68 on) | the street slot and the field slots | objects of their own (V: obj_run_b $49B0) | crowd slots | K2b |
| 20 | Map 4's sniper queue | msx/ramx.asm qx_push, qx_turn; msx/far10.asm x_q_push10, x_q_turn10 | the sniper takes the street slot first | an object of its own | crowd slots | K2b |
| 21 | Weapon 2's once-through marks | msx/enemies.asm w2_bit (sh_hit: one bit a slot, eight bits) | slots 0-7 | each object once (V: obj_step3) | a wider mark; crowd slot k shares slot k - 8's bit (K2a) | K2b |

Two parts of the old renderer change with the crowd slots: map 1's virtual object slots (msx/omirror.asm om_vs: seven,
for ED-209's drawing order) and the draw blocks (db_blk: two). The crowd slots use neither (K2a), and K3's renderer
replaces both.

## 2. The structure (K2a)
- **Crowd slots,** numbered from XS_S = 8 on (7 is the hostage's slot H). Their blocks use en_on's layout and sit in
  RAM those maps leave free (V: tools/ramlint.py --free): map 1 has 6 at CC00h (BITREV's page, which only maps 2-7
  use and msx/gameinit_far.asm builds again at their set-up); map 2 has 9 at C760h. xs_ptr and xs_end are at CE01h,
  in the bytes free on every map between IM2_TAB and PCM_ISR. msx/ram.inc checks that none of them overlap.
- **The lint's map of them (K2b, the RAM fix).** tools/ramlint.py took K2a's blocks for one byte each, live on every
  map (the fixed code names them), and failed make test with three overlaps: BITREV's page on maps 2-7, FF_ST on maps
  5-7, and MAPRAM's map 1. The blocks did not move: they already lay in RAM free on the only map each one lives on,
  and no other RAM is free for them (map 1's only other gap, CFD0h-CFFFh, holds one block; V: `ramlint.py --free`).
  The lint now knows them (SIZE: XS_N1 and XS_N2 x SL_LEN; OWN_NAME: maps 1 and 2; GUARDED: msx/enemies.asm eu_xs and
  msx/sprinit_far.asm sprites_init name them only behind st_map's tests, each read). With their whole length the lint
  checks every byte of them, and it found one more gap of its own: the fighters' FG_* (msx/ram.inc M6b5, C81Eh-C825h,
  inside map 2's blocks) had no owner and fell to maps 2-7; they are the fighters' (maps 5-7, msx/fighters.inc ff_cgm
  behind ff_map; V: rb_init and x_ff_tick return on map 2). A negative control (the blocks moved to CB00h and C0F0h)
  fails the lint. The ROMs are byte for byte K2a's (product 4a3bb4f3..., cheat lab k2c a5fc8e42...), so K2a's runs and
  its MAME figures stand as they are (V).
- **en_update's third loop** (msx/enemies.asm eu_xs) runs each crowd slot as the field slots run theirs. sl_ptr
  gives the working crowd slot's block from xs_ptr, so sl_in and sl_out copy it in and out of en_on.
- **The spawn path by the arcade's rule:** a free crowd slot takes the street queue's head at once (xs_turn) when
  it is a street thug $2B. This follows the arcade's "first free object of 30". It does not take map 2's van
  children (records 68 on: the street slot's), and any other type waits for the street slot as before. The street
  queue is filled and served in the same tick, so a thug the street slot cannot take comes at once, where its
  record puts it.
- **Kept as it is:** each enemy's ported logic (en_step, its AI, move, hits and death run unchanged). Two guards:
  sp_came does not hand a crowd slot to fo_arrive, and en_step moves a killed thug in a crowd slot on (its hop), as
  the street slot does. msx/omirror.asm x_omsp gives a crowd slot no virtual slot, and msx/sprinit_far.asm
  sprites_init frees the crowd slots at the map's set-up.
- **Not by IX (a departure from the brief's "no block swap"), with the evidence:** K1b measured that the swap is
  not where the slots' time goes (V: V9990_SPLIT.md section 6, sl_copy is under every map's top 15). An IX rewrite
  touches 1,750 references to en_on's fields in 36 files (V: grep), and the enemy code already uses IX for the
  spawn records, bike.asm and 32 other `(ix+n)` sites. The ported logic stays byte for byte as it is. The cost of
  keeping the swap (I): the loop copies every crowd slot in and out each tick, free or not (6-9 x 82 LDIs, about
  0.4-0.6 ms a tick). Reading a free slot's en_on in place first removes most of it (K2b).
- **Room for 30 objects and 20 projectiles (not there yet):** they need about 1,230 + 320 bytes. Page 3 has 256
  free bytes on map 1 beside the old renderer (V: ramlint). There are two ways to get it (I):
  - (a) the old renderer's RAM (tools/gate/mask_render.txt: 453 names), once K3's renderer replaces it;
  - (b) on the turbo R, a mapper RAM segment in page 0 during play. The game runs IM 2 from RAM (IM2_TAB CD00h,
    ISR_RAM CFCFh) and calls no BIOS routine in play (V: grep: INITXT, ENASLT and CHGCPU appear only at set-up, in
    the guard and in the labs). msx/turbor.asm already switches pages 1-2 to the RAM slot (3-0).

  Way (b) does not wait for K3. K2b chooses.
- **The old V9958 renderer** draws none of the crowd slots: they are logic only. Its RAM is unchanged. Five courses
  ran on the FS-A1GT with no crash: maps 1 and 2, and two whose course went to map 4 at tick 54. v1.0.0 does the
  same on that course (b_r2b), so that jump is not K2a's.

## 3. Maps 1 and 2 against MAME
**Runs (V).**
- The port: the gate's spd.tcl courses, m1 (map 1) and m2kr (map 2, K1b's). They ran on cheat builds
  (`tools/labrom.sh ROMS NAME TAG=93 CHEAT=1 INVULN=1`): k2c (a5fc8e42...) and v1.0.0's b0c (4daa5b17..., K1b's
  a1c byte for byte), on openMSX 22's FS-A1GT. Each tick, tools/gate/k2probe.tcl logged every slot's type and the
  live bullets.
- The arcade: MAME 0.289's walks of rounds 1 and 2 at Normal (`make walk`; map 1's pilot mamewalk_map1.lua for 4,000
  ticks; map 2's mamewalk_map2.lua with MAMEWALK_M2=clear; energy and clock poked).
- Not the same inputs: the two are compared over the same camera range in world x (tools/k2crowd.py). "Enemies"
  counts the objects except the police car, the scenery and the bar ($19, $0A, $0B, $2C, $11).

| map, camera x | | enemies: median / p90 / max | projectiles: median / p90 / max | spawns by type |
|---|---|---|---|---|
| 1, 256-1537 | MAME | 4 / 6 / 14 | 3 / 7 / 12 | $2B 22, $02 17, $01 10, $0E 8, $06 2, $1D 2, $1E 2, $05 1, $07 1 |
| | K2a | 5 / 7 / 11 | 2 / 6 / 6 | $2B 22, $02 9, $01 6, $0E 1, $06 1, $1D 1, $05 1 |
| | v1.0.0 | 5 / 6 / 7 | 3 / 6 / 6 | $2B 11, $02 9, $01 5, $0E 1, $06 1, $1D 1, $05 1 |
| | K2b | 5 / 8 / 13 | 2 / 6 / 6 | $2B 23, $01 9, $02 9, $1D 2, $05 1, $06 1 |
| 2, 256-651 | MAME | 4 / 11 / 14 | 0 / 1 / 2 | $01 7, $2B 4, $0E 3, $02 1, $03 1, $04 1, $09 1, $1D 1, $1E 1 |
| | K2a | 1 / 2 / 5 | 1 / 2 / 4 | $2B 4, $01 3, $02 1, $03 1, $09 1, $1D 1 |
| | v1.0.0 | 1 / 1 / 3 | 1 / 2 / 4 | $01 3, $02 1, $03 1, $09 1, $1D 1 |
| | K2b | 1 / 4 / 9 | 0 / 0 / 3 | $01 7, $2B 4, $02 4, $03 1, $09 1, $1D 1 |

K2b's rows (V): the cheat lab k2d (d6ca1134...) on the same courses and machine, logs SP/v9k/k2b_out/gate d_r1 and
d_r2 (scratchpad). Map 1's course takes 2,806 ticks over the range (K2a 2,572): the crowd holds RoboCop longer. Its
$2B 23 is one rise more than the records (a slot freed and taken again within the window, I). Map 2's $02 4 against 1
is the course: m2kr stays 2,204 ticks near the start, where each dead gunman's replacement comes again. Map 1's six
crowd slots were all in use at times again (max 6).

The largest crowd by 512-px camera window on map 1 (MAME / K2a / v1.0.0): 6 / 7 / 1, 9 / 6 / 6, 14 / 9 / 7, 8 / 11 / 6.

**The most of each type alive at once** (tools/k2max.py, the same ranges; V):

| map | | $01 | $02 | $1D | $2B | $05 | $06 | $0E | $1E | $07 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | MAME | 4 | 5 | 1 | 6 | 1 | 2 | 2 | 1 | 1 |
| | v1.0.0 | 2 | 5 | 1 | 1 | 1 | 1 | 1 | 0 | 0 |
| | K2a | 2 | 5 | 1 | 6 | 1 | 1 | 1 | 0 | 0 |
| | K2b | 4 | 5 | 1 | 6 | 1 | 1 | 1 | 0 | 0 |
| 2 | MAME | 5 | 1 | 1 | 4 | | | 2 | 1 | |
| | K2b | 4 | 2 | 1 | 2 | | | 0 | 0 | |

On map 1 every street and up-high type now reaches the arcade's most at once but $06; the gunmen $02 reach it too
(5, and 4 alive in 79 % of the course's ticks against MAME's 3 in 80 %): their 9 spawns against 17 are the courses'
kills (each dead gunman's replacement), not the field slots' cap. Map 2's m2kr stays near the start, so its figures
there are the course's.

**The differences that remain, and their causes:**
- **$2B: none.** 22 of 22 on map 1 and 4 of 4 on map 2. Map 1's six crowd slots were all in use at times, so XS_N1 is
  a cap of its own until the room of section 2 comes.
- **$01, $1D, $03 with $04, $09, $05:** still one at a time in the street slot (rows 1 and 18-19). (K3l: $05 takes a
  free crowd slot at once since 2026-12-01: on K3j's course it waited 87 ticks behind the street slot's thug.) Map 2's $01: 3
  against 7.
- **$02:** 9 against 17 on map 1. The causes are the field slots' turns and RP_N (rows 5-6), and the courses' length
  (MAME's pilot stays 4,000 ticks; each kill brings a replacement).
- **Projectiles:** EB_N 6 binds on map 1 (12 at once in MAME; row 11).
- **$0E, $1E, $07:** the explosions and the grenades as objects (row 4). The port makes one $0E (the bike's), keeps
  the thrower's grenade among its own projectiles, and has no $07 (its kind is unread, I).
- **The pace:** the medians differ with the courses (the port's m1 takes 2,572 ticks over the range, MAME's pilot
  4,000; m2kr stays near the start for 2,208 ticks, MAME's pilot 371 ticks). The maxima and the spawns by type are the
  robust part of the comparison.

## 4. The damage
v1.0.0 has the arcade's own damage on every map. DAMAGE ?= 1 (Makefile:284-285) gives DAMAGE_X 1 (tools/mkrom.py,
"the arcade's own: 1, 40"). `git log -S'DAMAGE ?= 2' -- Makefile` finds nothing: DAMAGE has been 1 since it became a
build option (1c96642). Every loss site multiplies by DAMAGE_X: msx/bullets.asm eb_damage, enemies.asm bk_loss,
ed209.asm, boss4/5/6l.asm, crane.asm, ed25.asm and bike.asm. robocop-arcade's CLAUDE.md wrote "extra damage to
RoboCop compensates it, also easy to change" as a study rule. The x2 that was decided on 2026-10-31 was robocop2's,
since this port began on 2026-11-06. Nothing returns: the arcade's damage is already in place where the crowds are
whole, and everywhere else (V).

## 5. The time (R800, FS-A1GT; spdprof's sampling every 0.5 ms, tools/k1bfit.py)
ms a tick: median / p90 / p99 / worst / worst 8 ticks in a row. "Kept" adds the interrupt and the sound at a two-VBL
tick and R = 7 ms for the V9990 renderer (K1b's model). Map 1 runs ticks 2-2572 (K2a) and 2-2830 (v1.0.0): each
course ends at the clear.

| map | build | logic | kept, R = 7 | ticks over 33.4 |
|---|---|---|---|---|
| 1 | v1.0.0 (b0c) | 4.6 / 7.0 / 11.5 / 18.1 / 9.3 | 16.6 / 19.4 / 23.9 / 30.5 / 21.5 | 0 |
| 1 | K2a (k2c) | 5.5 / 7.6 / 12.0 / 16.1 / 9.4 | 17.4 / 20.1 / 24.2 / 28.2 / 22.0 | 0 |
| 2 | v1.0.0 (b0c) | 5.5 / 7.5 / 10.1 / 14.6 / 9.7 | 17.7 / 20.1 / 22.9 / 26.3 / 22.3 | 0 |
| 2 | K2a (k2c) | 6.5 / 8.5 / 11.5 / 17.6 / 11.2 | 19.0 / 21.4 / 24.3 / 30.6 / 23.7 | 0 |
| 1 | K2b (k2d) | 5.5 / 8.0 / 12.1 / 17.7 / 9.5 | 17.6 / 20.2 / 24.2 / 29.4 / 21.6 | 0 |
| 2 | K2b (k2d) | 7.6 / 10.6 / 13.1 / 17.6 / 11.9 | 19.7 / 23.3 / 26.2 / 30.7 / 24.0 | 0 |

K2b's rows: ticks 2-2807 (map 1, to the clear) and 2-2205 (map 2), the split from `tools/renderlint.py --tsv` of K2b's
tree (V).

v1.0.0's rows are K1b's numbers again, to the tenth (V). The logic is about 1 ms more at the median on both maps,
although map 2's course has at most 2 crowd thugs. Most of that is the crowd loop's copies of free slots (I,
section 2). k1bfit's "enemies live" column counts slots 0-6 only, so its fit does not see the crowd slots.

## 6. Left for K2b
1. RAM for 30 objects and 20 projectiles (section 2, way (b) or (a)), then EB_N 20 and the crowd counts beyond
   XS_N1 6 and XS_N2 9.
2. (K2b: $01 and $1D done; K3l: $05 done, xs_turn; its V9958 drawing, bikevdp's actor 0, stays the street slot's.)
   Crowd slots for the type bank's types and the up-high ones. Each one's coupling: the hostage's slot H, the van's
   passenger (en_step at cur_slot 0), the bike's actor 0 (msx/bikevdp.asm), the type bank's slot bits
   (msx/far6.asm:963), weapon 2's marks.
3. The gunmen up high without the field slots' turns and with RP_N's replacements whole (K2b: on map 1 they already
   reach MAME's most at once, 5; maps 3-7's, map 5's 11 above all, need it).
4. Skip a free crowd slot's copy.
5. Maps 3-7: M5_CAP, RB_CAP, RBV, FF_SLOTS, map 3's slabs (REA), map 4's sniper.
6. A map 2 course that walks the map.
7. (K2b) RAM above E000h that `ramlint.py` shows free is not all free: it sizes db_blk (E700h, the old renderer's two
   draw blocks, 2 x DB_LEN = 398 bytes) and shot_vel3 (F180h, 128) as one byte, and RAM3's code (EA49h-F1FFh) is in
   none of its spans. db_blk is way (a)'s first 398 bytes once K3's renderer replaces the old one. m2kr stays within 400 px; m2b and m2g leave map 2 for map 4 at tick 54 on the
   cheat builds, v1.0.0's too.
