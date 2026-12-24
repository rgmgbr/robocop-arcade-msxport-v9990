# Dossier F9F13: round 6 (the second bonus round), round 10 (the ending), the release candidate

Research only (2026-11-22). V = verified (REA, MAME listing or capture + frame, file:line); I = inferred.
MAME listings: MAME 0.289's debugger `dasm` (REA holds no function for most of this code).
Captures and scripts: `build/dossier/F9F13_bonus2_ending/` (section 6). Earlier study:
`build/archive/night/spec_bonus_ending.md` (the night's R2; its ending capture files are gone, rebuilt here).

## 1. Summary: the steps

Round 6 needs almost nothing new: it is round 3's code and data. The ending, the live BEST PLAYERS table
with its name entry, and the release candidate are the real work.

| # | Step | Work | Checks | Calls |
|---|---|---|---|---|
| 1 | **F9: round 6** | msx/far2.asm fg_next (line ~222: `cp 3` / `jr nz,fg_next`) also accepts round 6; far9.asm's comments. The arcade's energy carry: save energy and maximum at each round's end (`$3BF8`: `$FFB242/3 -> $FFB219/A`, V $3C0C-$3C1C), reload them at each play stage's start (V $3A84-$3A96) and in the bonus round (V $9DDC/$9DE6), refill to the maximum at a new game's start (V $3872 in $3834, called from $359A, which also clears the round byte at $3866) (corrected by verification: was "on a new life (V $3870)": $3870 is a nop and the arcade has no lives; a continue ($3D78 -> $35B8) skips $3834, so what a continue does to the energy is open, I). The POWER bar 1 px a point up to 80 (V, section 6); today a fixed HUD_BAR_N (msx/hud.asm:160-170), energy reset each round (far9.asm:362), st_carry without it (far2.asm:241-252) | the cheat chain round 5 -> 6 -> 7 (map 5); F6's bonus checks per machine; the bar at 40/60/80; the gate | 60-80 |
| 2 | **F13a: the ending** | tools/msxending.py (picture, skyline strip, palette, credits, glyphs, read at build time); a far bank with $1C4C0's six states (section 5); score code $37 (+270,000); fg_next's round 10 runs it | a preview first (section 7); the timeline against section 5; the credits row by row against $1CCC0; VDP time per 4 VBLs on the V9938; a dense dump of the slide, zero glitches | 110-140 |
| 3 | **F13b: BEST PLAYERS, live** | a RAM table from the ROM's defaults ($F0A, V) at power-on; the play-time counter; the name entry after the ending AND after a qualifying game over; tune $3D (not in TUNELIST, V Makefile:244); the attract's BEST PLAYERS (far3.asm bp_screen; msxfront.py BP_TABLE, a constant today) from RAM | the entry against run 3 (section 6); qualifying and non-qualifying game overs; the attract's new row; random power-on RAM | 90-120 |
| 4 | **F13c: the release candidate** | section 4.5's checklist | the checklist | 60-90 |

Total about 320-430 calls. Steps 2 and 3 are independent and may swap. New code goes to far banks: the fixed
code is full (16,360 of 16,384 bytes at TAG=93, V FULL_PORT_PLAN.md:4714).

## 2. The "map"

Neither round has a scrolled map.

- **Round 6** (V REA search: no `$FFB21D` or `$FFB218` reference anywhere in $12B2E-$14400; MAME
  `dasm/main_12b2e.dasm`): the same range screen, the same layout and spawner, TIME 30 with a step every
  72 frames, tune $3A (tune 8), the same rating texts 7/8/9, the same intro text 0 (the map byte is $FF
  for both, table $3EE2). Outside its own block and the object slots it reads only the mode, the random
  byte, the inputs, the camera, the draw lists, the end flag, energy/maximum, the percent and the score
  code (V). **What can differ is only what the player brings in**: energy and maximum (reloaded from
  $FFB219/$FFB21A by $9D76), the score, and the random byte's phase. The DIP "Bonus Stage Energy"
  ($30C004 bit 5, V $135A0: clear halves the gain) applies to both rounds; the port uses High (+20).
  - Capacity gain: table $13656 indexed by (percent BCD AND $1F0) >> 3: 0 for 0-99 %, 20 at 100 % (V
    bytes). `add.b` with no clamp (V $135AC): two perfect rounds give 40 -> 60 -> 80 (I: 255 is never
    reached).
  - The port: `make bonus BOT=0`, `make msxbonus` and msx/far9.asm serve round 6 unchanged.
- **The ending** ($1C4C0): one picture, 144 x 128 px at x 0-143, y 56-183 of MAME's 256 x 240 frame,
  34 colours (V `ending/snap/robocop/0007.png`, frame 1310); the car and RoboCop on BAC06 #1 (map
  copied from $37638), the skyline on BAC06 #2 (two pages, $37838 and $37A38: 512 x 128 px) seen through
  the car's windows (spec R2). The skyline slides left 1 px every 2 frames (V: the moved pixels match at
  dx -30 over 60 frames and -60 over 120, snaps 7-8, 30-31, 7-9). The credits column x 144-255 scrolls up
  1 px every 2 frames (V: 30 px over 60 frames) inside arcade lines 64-191 (spec R2). Tunes $33 (tune 1,
  in the ROM), then $01. No make target exists for any of it.
- **Palette**: dumps `ending/pal_{330,1200,3000}.bin` + `palx_*` (tools/mameframe.lua's format): after
  the fade-in, mid-credits, at the fade-out.

## 3. The "spawn list"

- Round 6: no spawn records. Targets come from bonus_spawner $13C3A with its patterns ($13D18, $13EC4),
  five families of pose tree $16EBA (floor targets, plates, window figures, the burst): all in the port
  since F6/F6c/F6d (msx/far9.asm:1-30, tools/msxbonus.py). Nothing new.
- The ending: no objects; RoboCop's gameplay sprites are gone (the layers are cleared in state 2).

## 4. The new pieces

No new enemy type. The new pieces:

### 4.1 The ending picture and skyline
- Source: the maps at $37638 (pf1) and $37838/$37A38 (pf2), the graphics ROMs, the palette dump,
  rendered as tools/levelmap.py renders maps (I: the same BAC06 format).
- MSX: SCREEN 5, 16 colours: 34 must come down to 15 + black with the CIELAB rule (hue weighted,
  lightness guard), leaving 1-2 entries for the credits' text (3 colours in the column, V). A preview
  first.
- The slide: the 512 x 128 skyline strip kept in VRAM page 2/3; every 4 VBLs (2 arcade steps) an HMMM
  of the window band (about 144 x 90, y 73-162) from the strip at the new x (wrapping at 512: two
  copies), then the car's opaque pixels over it with LMMM + TIMP from a car copy in the hidden page. I:
  about 13 KB of copies, 15-25 ms on the V9938. Fallback if too slow: the slide every 8 VBLs, 4 px
  (same speed, coarser).
- Cost (spec R2, I): 3 banks as tiles, 6 as raw lines; the budget kept ~7 for both bonus rounds and the
  ending (docs/ROM_BUDGET.md:158). 213 of 256 banks held data at TAG=119 (V FULL_PORT_PLAN.md:4783).

### 4.2 The credits
- Table $1CCC0: 169 rows of 12 characters, a row every 8 px (V by verification: 64 text rows of 12 words with the
  character in the high byte, $1C9FA `lsr.w #8`, and 105 empty rows of a single 0 word; $FFFF at $1D392 ends it). The story's font:
  capitals, small letters from $90, `|` = (R), `}` = (C), `~`+$7F a "1988" group. The port's story font
  holds only the characters the story uses (tools/msxfront.py:276): the converter adds the rest.
- MSX: the column's 128-line window HMMMed up 2 px every 4 VBLs (7 KB); a new row typed into the line
  below the window every 8 px with the front's glyph routine. Every name is kept (the shared rules:
  the original's credits).

### 4.3 Score code $37, the round flow, BEST PLAYERS
- **+270,000** (V capture: `$FFB214` 0 -> $00270000 at frame 4010, the frame $1C4C0 returns; table $1DBA
  + 4 x $37). Then round +1 (9 -> 10 in run 3), map 8 (V), `$3CA2` (V MAME `dasm/main_3700.dasm`
  $3758), `$3806`: energy 0, `$3BF8`, the attract (`jmp $1BC`, tune $31; V capture frame 4401 in run
  3). **No second loop** (V).
- `$3CA2` also follows a game over (V $37EE): GAME OVER, $01, $3C, 192 frames, the entry if the score
  qualifies, then the continue offer ($3CEC, DIP $30C004 bit 4). The port has no coins: its game over
  (msx/far2.asm fg_over, line 274) should go GAME OVER -> the entry if it qualifies -> the title (I).
- **The table** (V $1DC2E-$1DCC2, $1DEBA): 10 records of 16 bytes at $FF8ED8-$FF8F77, rank k at $FF8EC8 + 16k (V $1DECA-$1DEE6; the ROM defaults are copied there at
  power-on, V $EF2-$F04: 40 longs to $FF8ED8); $FF8F68 is rank 10: the test compares with it, the new record overwrites it
  ($1DC46-$1DC70) and bubbles up 9 times ($1DC84-$1DCA6) (corrected by verification: was "at $FF8EC8, an 11th scratch at
  $FF8F68"). Fields: name 8 bytes (+0), score BCD long (+8), RD word (+$C: `stage_intro_table` $3CE2[map] = 0 1 2
  4 3 5 6 7 8 8, i.e. the map's place in the play order), the play time minutes and seconds
  (+$E/+$F: $FFB21B/$FFB21C). Qualifies if score >= the 10th's (`cmp.l; bcs`); bubbles up while above.
  Default table in ROM at **$F0A** (V bytes): MURPHY 50000 04, LEWIS 48000 04, ED-209 47000 03,
  SCI-VAX. 46000 03, SWORDMST 43000 03, GANGAN.H 35000 03, STADIUM 32000 02, HERO 31000 02, O.C.P.
  30000 01, POLICE 20000 01, times 00:00. The finished game's RD reads **"AL"** (V run 3, map 8).
- **The entry** (V $1DEBA-$1E0EE): 3 letters, the first 'A'; charset at $1E010, 39 entries: A-Z,
  0-9, space, $8C (rub out), $8D (end). Stick left/right (held, $FF8DD0 bits 2/3) adds -/+ $20 a frame to
  a 8.8 index: **one character every 8 frames**, wrapping. A new press of attack or jump ($FF8DD1 AND
  $30) enters the letter (sound $2D) and the next starts as a copy of it; on $8C it steps back; on $8D it
  ends. TIME 9 to 0: $9FFF - $20 a frame, 128 frames a digit (V code; run 2: 1,369 frames with no input
  including the closing hold). The screen: BEST PLAYERS on black, TIME n at the top right, the row
  white while edited, blue after (V run 3 snaps 53-58). Sounds: $3D at the start, $2D a letter, $01 $01
  at the end (V).
- **Play time** (V MAME `ending/main_1580.dasm` $1586-$15A4): seconds in BCD $FFB21C, a step every
  $39 + 1 frames (`$FFB542`), at $60 cleared with a carry into minutes $FFB21B (abcd). It ran from the
  start through the story and the ending (V log: $FFB21B = 1 at 3602; I: $FFB21C counting from frame 122 = 3602 - 60 x 58, since the log does not record
  $FFB21C: downgraded by verification).
- MSX: about 0.2 bank of code and data (I). The attract's BP rows become generated from RAM by the
  existing typing routine (far3.asm:780-800). Tune $3D into TUNELIST (the music blob re-measured).

### 4.4 Risks
- VDP time for the slide and the credits (V9938); 34 -> 16 colours on a dusk gradient; far-bank room
  for about 3-4 KB of code (I); the energy carry changes later rounds' balance (section 7).

### 4.5 The release-candidate checklist (from robocop2's model)
1. README: the stale status (README.md:3-5: "there are no enemies yet"); Screenshots; Requirements as
   robocop2's (128 KiB VRAM, the RAM size, a 2 MiB Konami SCC device, the device table, the guard's
   message); Playing (controls, the name entry); "Inside the 2 MiB ROM".
2. License and legal: already right (README.md:85-100: Data East 1988, Ocean, Orion 1987, non-commercial,
   removal by issue); LICENSE (MIT) present. The arcade's credits in full; the title frozen.
3. Notes as robocop2's rc8 (`robocop2/build/msx/ROBOCOP2_v1.0.0-rc8-NOTES.txt`): version, date, commit,
   two builds to the same bytes, SHA-256 of release/cheat/cheat-invuln, what is new, what to test, the
   minimum hardware, the SX-2 slot 1 note. Release build: no TEST label, no cheat keys.
4. Tests: four machines from power-on with random RAM; `make test`; the gate with a new reference; the
   cheat chain round 1 -> ending -> entry -> attract; one real map-7 end (section 8).
5. Only the sent files in build/msx; merge, tag, publish, going public: the user's orders. Free (itch.io
   price 0, donations off).

## 5. The set piece: the ending's states ($1C4C0, a step a VBL)

V capture run 2 (`ending/log.txt`, frames from power-on; $FFB235 = 7 at 950). The state boundaries below are the
verification run's (the same route with the state byte $243800 and $FF8930 logged: frames as MAME's frame notifier
sees them; SP/verify/F9F13_bonus2_ending/run/log.txt):

| Frames | State | What |
|---|---|---|
| 951 | $2C62 | sound $C0 (the music's volume), delays, $2CA4 |
| 953-1030 (78) | 1 | every palette group fades to black, -4 a frame ($1BECC) |
| 1031-1112 (82) | 2 | layers cleared, the maps copied, **tune $33** at 1030 (sent by state 1's last step, $1C5D8), fade in +4 a frame ($1BF9E) |
| 1113-1118 (6) | 3 | hold: a counter of 8 ($1C71A), but the state is entered and left inside steps ($1C6F0 falls into $1C704, $1C736 into $1C744) (corrected by verification: was 8 frames) |
| 1119-3823 (2,705, 47.1 s; 169 rows x 8 px x 2 frames = 2,704) | 4 | credits up 1 px / 2 frames ($1C996); skyline +1 / 2 frames ($1C96A, `$FF8930`); lines outside 64-191 hidden by a per-line x scroll ($1C898) |
| 3824-3950 (127) | 5 | THE END & ALL OVER held (V snaps 49-51; $1C784 waits $80 steps); the skyline keeps sliding ($1C77E calls $1C96A; $FF8930 steps every 2 frames up to 3950) |
| 3951-4008 (58) | 6 | **sound $01** (at 3950, $1C79E), fade to black; the state byte 0 at 4009 |
| 4010 | | +270,000, round 10, map 8 |
| 4011 | | **$3D**, the entry |

(Corrected by step ote, 2026-12-24, on every frame of a capture: in state 4 the skyline's x is (frame - 1119) / 2, whole dots, and frame 3825, state 5's second, moves it by two: the arcade counts that step twice. The rest of the
table holds.)

On the MSX: arcade steps from the VBL accumulator as far9.asm:20-21; fades in 3-bit palette steps; the
per-line hiding becomes the column copy's clean window (64-191).

## 6. MAME reference

All under `build/dossier/F9F13_bonus2_ending/` (run from inside each folder; `-noreadconfig -video
none -sound none`, the input providers none, `-nothrottle`, `-seconds_to_run` capped):

- `dasm/dasm.lua` (`-debug -debugger none`, `MAMEDASM_MAIN="12b2e,18d2 9d76,200 1c4c0,800 1dbf6,500
  3700,200 3ca2,60"`): the bonus, its set-up, the ending, the table and entry, main_loop's end.
- `ending/ending.lua`: **the route to the ending.** Coin f60, start f120; the game's first write of 1 to
  $FFB218 becomes 7 (map 7); RoboCop's energy held at the maximum until END_AT; at END_AT `$FFB235 =
  7`, so main_loop ($36E8, V) takes the map-7 path ($36F4 `cmpi.b #7,$FFB218`). `ROUND9=1` also writes
  the round byte $FFB21D = 8 at END_AT - 1 (the round byte is 0-based and the game's start resets it
  after the tap, so it must be written late). `ENTRY_KEYS="a-b:bits,..."` holds joystick bits ($30C001
  active low: 1 up, 2 down, 4 left, 8 right, 16 attack, 32 jump) over frames counted from END_AT. Snap
  k = frame END_AT + 60(k-1); palette dumps; `log.txt` of sound commands ($30C014) and variables.
  - `ending/` = run 2: END_AT=950, no input (round byte not raised: RD shows 02). Sheet:
    `sheet_ending_run2.png` (the picture, credits, THE END, the entry with TIME 9 and 5).
  - `entry/` = run 3: END_AT=950, ROUND9=1, `ENTRY_KEYS="3100-3195:8,3200-3201:16,3220-3267:8,3280-3281:16,3300-3339:8,3350-3351:16"`
    (enters M, S, X). Sheet: `sheet_entry_run3.png` (the letters, the blue row, the attract's BEST
    PLAYERS with the new row "MSX 270000 AL 01:07", PRIME DIRECTIVES).
  - Run 1 (END_AT=1300, no energy hold): RoboCop died first; `sheet_gameover_run1.png` shows the
    arcade's GAME OVER, CONTINUE? 9..0, then the attract (a non-qualifying score: no entry).
- `hud80/hud80.lua`: map 1 with the maximum 80 (f900): `hud80_strip.png`; bar row y 224, x 104-183 at
  80/80, 104-147 at 44/80; 104-143 at 40/40 (`ending/snap/robocop/0000.png`). Round 6 needs no capture.

## 7. Look questions for the user (previews first)

1. The ending picture in 16 colours (34 in the arcade): a preview of the arcade frame beside the MSX
   conversion, with the credits' colours.
2. The skyline's slide: at the arcade's speed if the V9938 allows; otherwise 4 px every 8 VBLs, or
   still. Shown in a short preview build.
3. The energy carry between rounds (the arcade's, V) with the bar growing to 80 px: the user's
   open question since F6 ("energy carry"). Fidelity by default says yes.
4. A port line after the arcade's credits (for example "MSX version: an unofficial fan port"), or none:
   new text, so the user's call.

## 8. Unknowns still open

- Map 7's own end (task_09's special $C894, the president, tune $39, no $3B) before $1C4C0: this route
  forces $FFB235. Settle in F12 by a played or poked map-7 run to the boss's death.
- The entry's cursor and blink ($1E066, $1E0EE): a dense snapshot run of `entry/` (END_AT+3060-3460).
- The slide's and credits' VDP cost: measure in openMSX at step 2.
- The tile route's exactness: compare a render with `ending/snap/robocop/0007.png`.
- The port's RAM requirement for the README (I: 64 KiB).

## Verification

Independent check, 2026-11-22, by a second agent (REA on the main CPU program, MAME 0.289's listings in
`build/dossier/F9F13_bonus2_ending/`, the captures there, one headless MAME run of my own:
`SP/verify/F9F13_bonus2_ending/run/` = the ending route, END_AT=950, with $243800 and $FF8930 logged).

- **Claims checked: 74.** 17 about the port and the docs (msx/far2.asm:222-223 and 241-252, 274; msx/hud.asm:167
  `ld b,HUD_BAR_N`; msx/far9.asm:1-30, 20-21, 362; msx/far3.asm:785 bp_screen; tools/msxfront.py:276 and 347
  BP_TABLE; Makefile:244 TUNELIST without $3D; README.md:3-5 and 85-100; FULL_PORT_PLAN.md:4714 and 4783;
  ROM_BUDGET.md:158): all right. 57 about the arcade, among them: $3C0C/$3C16, $3A84-$3A99 (REA bytes: `lea $FFB236`,
  $FFB219/A to +$C/+$D), $9DDC/$9DE6, $13656 (10 words 0, then 20), $135A0-$135AC (REA bytes), no $FFB21D/$FFB218 in
  $12B2E-$143FC, $3EE2 (01 02 FF 04 03 FF 05 06 07 08 08 08), the defaults at $F0A (all ten names, scores and RDs),
  $1DBA + 4 x $37 = $00270000, $3714-$3758, $3806-$3830, $37A0-$37EE (sounds $01 and $3C, $BF + 1 = 192 frames),
  $3CEC (DIP bit 4), $3CE2 (0 1 2 4 3 5 6 7 8 8), the record fields and `cmp.l; bcs`, the charset (39 entries),
  the stick (bits 2/3, -/+$20, wrap at $27), $FF8DD1 AND $30, $2D, the copy of the previous letter, $8C/$8D, $9FFF,
  $1586-$15A4 ($39 + 1 = 58 frames a second, matching $FFB21B = 1 at 3602), $36E8/$36F4 (REA bytes), the ending's
  states and routines, every sound frame in the log (951 $C0, 1030 $33, 3950 $01, 4011 $3D, 5380 $01 $01, 4401 $31),
  +270,000 at 4010, the credits table (169 rows, parsed), the picture (144 x 128 at x 0-143, y 56-183, 34 colours in
  snap 0007), the credits column (3 colours), the slide (dx -30 snaps 7-8; my run: $FF8930 +1 every 2 frames from 1120
  to 3950, 1,416 steps, wrapping at 512), the POWER bar (x 104-143 at 40/40, 104-183 at 80/80, 104-147 at 44/80), the
  entry sheet (MSX 270000 AL 01:07, white then blue, PRIME DIRECTIVES).
- **Wrong: 3, all corrected in place** (marked "corrected by verification"):
  1. Section 1: the refill to the maximum is at a new game's start ($3872 in $3834, called from $359A), not "on a new
     life (V $3870)" ($3870 is a nop; the arcade has no lives).
  2. Section 4.3: the table's ten records are at $FF8ED8-$FF8F77 (rank k at $FF8EC8 + 16k), not "at $FF8EC8 with an
     11th scratch at $FF8F68": $FF8F68 is rank 10, which the qualifying test reads and the new record replaces. An
     implementer following the old text would have built an 11-record table and an off-by-one rank.
  3. Section 5: state 3 holds 6 frames, not 8 (its counter is 8, but the state starts and ends inside steps); the
     table's frame columns were also inconsistent (1112 + 8 + 2,704 + 128 = 3,952, not 3,950). Replaced with the
     boundaries my run logged; state 5 also keeps the skyline sliding, now stated.
- **Unconfirmed: 1, downgraded to I**: "$FFB21C counting from frame 122" (the log never records $FFB21C; 122 is
  derived from 3602 - 60 x 58). Upgraded: the credits table's row count and format, from "spec R2" to V.
- Not checked (left as written, mostly I or the spec's): the BAC06 map addresses $37638/$37838/$37A38, the per-line
  hiding by $1C898 (only the call at $1CA9A is seen), the timer's -$20 a frame (consistent with run 2's 1,369
  frames), the cost estimates and the MSX designs.
- **Verdict: reliable after these corrections.** The arcade facts that drive code (energy carry, bonus gain, score
  code, entry rules, defaults, ending states and timings, credits format) hold; the one error that would have
  produced wrong code was the table's layout (item 2), now fixed. The port-side references are exact.
