# The turbo R + V9990 edition: plan (2026-11-30)

The plan follows the feasibility study (`docs/V9990_FEASIBILITY.md`, "The effort" and "The decisions for the
user"), changed where the user's answers of 2026-11-30 differ from its recommendations. Map numbers are the
code's; the arcade's rounds are: 1 = map 1, 2 = map 2, 3 and 6 = the shooting bonus round, 4 = map 4,
5 = map 3, 7 = map 5, 8 = map 6, 9 = map 7.

## The user's answers to the study's decisions

| Study's decision | Study's recommendation | The user's answer (2026-11-30) | What it changes |
|---|---|---|---|
| 1. Go or not | Go, once 2 is answered | Go (implied by the answers below) | — |
| 2. Real hardware | A tester or a purchase before the first candidate | **openMSX only:** "teste real está fora do projeto, não tenho o hardware para testar" | Every README and release says "tested in emulation only". The code follows the datasheet's waits even where openMSX does not need them. K0's probe ROM is kept for anyone with real hardware, not for the release. The user validates in their own openMSX. |
| 3. The repository | A branch here | **A new repository**, "praticamente um fork": robocop-arcade-msxport-v9990 | This repository. Logic fixes come from `upstream` by merge; the logic's history forks at 6387615. |
| 4. The HUD | H1, a band under the play | **"HUD como no arcade"** | The arcade's layout at its places over the play (H2). Built with sprites; if the HUD's lines cannot hold the crowds' sprites as well, a raster split for the HUD's band (H2b) after previews. |
| 5. The title | v1.0.0's, converted unchanged | **The same title screen** | As recommended. It stays frozen. |
| 6. The crowds | v1.0.0's caps first, raised map by map | **"multidões, todos os inimigos que possuem no arcade"** | No caps. The enemies' slots rewrite comes first (K2), and the sprite pass is built for full crowds from map 1 on. |
| 7. The sound | v1.0.0's engine | Not changed | As recommended. |
| 8. Rules and name | Record the target; name it | **robocop-arcade-msxport-v9990** | Recorded in msxports/CLAUDE.md and CLAUDE.md here. The ROM files: `ROBOCOP_ARCADE_V9990_*`. |

- **The window and the HUD (the user, 2026-11-30, from K3b's previews): layout A.** The arcade's visible lines
  28-239 (the top 28 lines of sky go); the HUD's top group (1UP and score, HI, TIME, the icon) at the top of the
  V9990's screen, 20 lines lower on the play than in the arcade; POWER and ENEMY at their places. K3b's figures:
  the HUD's colours by raster palette swaps (2 pairs merged), 7 sprites a line on the HUD's lines, no play sprite
  lost.

## The user's question: redrawn sprites and maps, and parallax

- **Parallax: yes.** P1's two layers scroll on their own, as the arcade's two tile layers do (V: study [B], [F]).
  The arcade's parallax returns in maps 1, 4 and 5 (V: study [A]).
- **The sprites and the maps need no redrawing: they convert from the arcade's own graphics** (V: study [C]):
  - an arcade sprite cell and a V9990 sprite are both 16 × 16 at 4 bits a pixel, so every cell comes over pixel
    for pixel, at full size, with every animation frame (2,282 distinct cells, 292 KB, one facing);
  - an arcade tile of 16 × 16 is four P1 patterns of 8 × 8, so the maps come over as name tables
    (1,376 tile and palette pairs, at most 172 KB);
  - the V9990 cannot mirror a sprite, so the other facing is a stored or built copy.
- **What does not come over exactly is colour** (V: study [A], [C]):
  - one 15-colour bank a layer, where the arcade gives each tile its own palette: 1-7 % of the front layer's
    pixels are visibly off;
  - four banks of 16 colours on screen in all (61 visible), against the arcade's 100-144, so the sprites'
    palettes are merged per scene.
  - Where a merged colour looks wrong, a pixel touch-up is possible, as a preview for the user first.
- **The other limits:** 212 lines against the arcade's 240, as in v1.0.0; 16 sprites a line against up to 36
  cells (see the crowds below); no text layer, so the HUD is drawn with sprites.

## The crowds over 16 sprites a line

**The user's choice (2026-11-30), from K4b's previews (build/v9k/previews_k4b/street_index.png): (b).** After the
re-cut, the overflow on a line over 16 is drawn into layer A, with layer A's 15-colour bank fitted per scene to the
scenery and those objects (K4b's worst street picture: the objects at mean dE 11.2, the scenery 0.1). The whole
map is measured first; where the scenery would visibly lose colour, (c) applies there: those objects left out.

The arcade passes 16 cells on a line in 17.0 / 27.2 / 45.5 % of the frames of maps 2 / 3 / 5 (up to 36 on one
line), and in at most 1.6 % elsewhere; map 5 passes 125 cells in 1.85 % of its frames (V: study [A]). The bosses,
the bonus rounds and the maps' later parts are unmeasured (I). With no caps and no flicker, the means are, in this
order (I):
1. **Props into layer A:** objects the arcade draws as sprites but which stay put on the scenery become tiles of
   the front layer.
2. **Objects drawn into layer A's patterns:** on a line still over 16, the lowest-priority objects are drawn by
   the V9990's command engine into patterns of the front layer, kept for them.
3. **A sprite table rewritten mid-frame** by the line interrupt, for frames over 125 cells (map 5).

If a map still cannot show its crowd whole at the arcade's pace, the measurements go to the user before any
other choice: caps are the user's decision.

**K4a's measurement (2026-11-30; the ledger's K4a): means 1 and 2 are colour changes on map 1.** P1 gives each layer
one 16-colour bank (R#13), and map 1's layer A bank holds the street's 15 greys, 14-15 of them shown on every band where
the crowds stand. An object drawn into layer A takes those colours: the thugs and the gunmen (palette 10) would show 69 %
of their pixels past K3b's guard (mean dE 33), ED-209 54 % (11.5), the crates 17 % (20.5). So neither means is built
before the user sees previews and decides. What passes 16 (cheat labs on the FS-A1GT, two rounds of map 1 each):
- **crowds off** (the test ROMs): never in the street; in ED-209's fight 29 % of its pictures, lines 72-79, up to 25:
  four gunmen up high (3 a line each), ED-209's smoke (up to 6) and its body's top row (4-5). MAME's capture of the
  fight never passes 14 on those lines, so the port's load there is a fidelity question first (I: the capture's ED-209
  hardly smokes; a MAME run with ED-209 smoking settles it);
- **crowds on:** the street too, in about 10 % of its pictures, lines 136-191, up to 23: six street thugs side by side
  are 12-18 sprites alone (MAME's street: 73 of 1,137 ticks over 16, most 21; 24 counting only cells with a pixel on
  the line).

The colour-safe parts (objects re-cut where their cells overlap; a table order that drops only sprites with no pixel on
the crowded line) reach 0 on neither (I: 330 of 3,708 lines at most, by the sprites' x-ranges). The user's decisions:
(a) the drawn objects in layer A's colours; (b) layer A's bank shared per band or per scene between the scenery and the
drawn objects (both lose colours there: previews); (c) a cap of the user's choosing on a line's load; and before them,
ED-209's fight against MAME with ED-209 smoking. Means 2's time (I): about 4.6 ms a picture for each moving 32 x 64
object (K0's 1.117 us a dot, the scenery's copy and the cells with TP).

**K4b (2026-11-30; the ledger's K4b): ED-209's fight is faithful, and the re-cut clears it.** A MAME run in which ED-209
smokes, with the gunmen up high left alone as the port's runs leave them (build/v9k/mame/m1ed), carries the same load as
the port on lines 72-79: ED-209's rows at the same lines (76 for its walking frames, 82 for 1 and 5, in both), its
smoke from line 62 with 6 sprites on line 78, four gunmen with 12; counted as the V9990 counts (every cell on its 16
lines) the arcade's own fight passes 16 in 29 % of its ticks (most 23), counting pixels never (most 16). No fidelity
difference was found, so nothing was changed there. The pictures are now re-cut to their pixels (tools/v9k/v9recut.py:
the same pixels, banks, flash and depth order; 6,517 pieces become 4,984): with the crowds off map 1 has no line over
16 (the fight's 666 pictures over 16 before); with the crowds on the fight has none either, and the street keeps 98
pictures over 16 (about 2 %; most 22: six thugs side by side), down from 173-185. The previews of means (a)-(c) for that
street are in build/v9k/previews_k4b (the main checkout's); the test ROMs keep CROWDS=0.

**K4e (2026-12-02; the ledger's K4e): the user's order, no character left out; the means not found at the cross street.**
The user saw enemies vanish with the second wave at the start of map 1 (rule (c)) and ordered that no character is ever
left out. The main thread's means, the overflow drawn into a canvas in layer B with B in front of A from line 128 (R#27),
fails its first check: at the cross street under the traffic light (cameras 513-1023, lines 60-187) the back's skyline
shows through the front on the crowd's lines, and the user's spot is there (4 of the run's 5 leaves at cameras 575-621).
There both layers' banks are full on those lines, and the skyline in any other bank moves by a mean dE of 13-20, so what
gives way there is the user's choice: the back's colours, the characters' colours, or (c) stays. Elsewhere (cameras
336-520 and 1016-1152) the canvas would hold. Nothing was built; the test ROMs keep (c).

**K4f (2026-12-02; the ledger's K4f): the user's option 1, the crowd gate, built for map 1.** The user chose option 1
("1"): "When the crowd would pass 16 sprites on a line, the next enemy waits out of the window until there is room (one dies
or moves away). Every character is shown, in its own colours, without flicker; in those moments the crowd is a little
smaller than the arcade's. It is the rule for every map." Not chosen: the skyline giving colour (2), flicker (3). Rule (c)
no longer takes out an enemy or a hostage; props give way as before ("C e b"). The gate (msx/v9k/v9gate.asm) sits where every
enemy of map 1 comes in, the spawn queues: a queue's head comes into a free slot only when every line of its first picture
stays within 16 less a margin (6 for the street's walkers, 3 for the others), counting the last picture's lines without its
enemies, every live enemy's cells, the head's own, each walker's room to die (4 a line lying) and the motorcycle about to
come (never held). Map 1, the K-steps' walk on the product ROM: no line over 16, no character left out; at the user's spot 7
enemies waited (1-76 ticks), 15 from the start to camera 1137. **Open:** a cheat-lab long run still passes 16 (17-18) in
12 pictures of ED-209's fight (ED-209, its bullets, two walkers). Later maps: their own steps (G_MAPS, their never-held
types).

## The steps

Map 1's steps are below. Map 2's plan (2026-12-12; the arcade's round 2) is its own file: `docs/V9990_MAP2_PLAN.md`.
Each step's findings still go into this file's ledger.

Each step is one agent with a brief, one at a time, lean (token-efficiency); the main thread reviews, merges
and pushes. The steps start after the weekly budget's reset (2026-12-01 07:00).

| Step | Work | Days (I, the study's) |
|---|---|---|
| K0 | The bench: the arcade set copied in; the FS-A1GT and FS-A1ST with gfx9000 booted in the gate; the V9990's dump (VRAM, registers, palette); tools/v9990screen.py renders a dump; the ROM's name; a probe ROM for real hardware (optional, for any tester) | 1-2 |
| K1 | The logic/render split on v1.0.0's code (mask_render, the render lint, trram against v1.0.0 on the FS-A1GT); an R800 profile by part, with a lab build with the caps off on maps 2, 3 and 5 (the study's review, finding 7) | 2-3 |
| K2 | The crowds' logic: the enemies' slots as many as the arcade's, every cap removed, checked against MAME on the same courses; the R800's time with the full crowds | 3-5 |
| K3 | Map 1 on the V9990: the driver, both layers and the parallax, the sprite pass for full crowds (the means above), the palette banks, the HUD at the arcade's places, the tick and the PCM, the converters' P1 outputs, the checker's model. The first sight of the edition | 4-6 |
| K4 | Map 2 and the bonus round | 2-3 |
| K5 | Map 4: the magnets as sprites or tiles | 2-3 |
| K6-K9 | Maps 3, 5, 6 and 7, and the bonus round's second run | 6-10 |
| K10 | The ending, BEST PLAYERS, the title (v1.0.0's, unchanged) and the front | 1-2 |
| K11 | A release candidate: the README's Requirements, the notes ("tested in emulation only"), the user's validation in their openMSX | 1-2 |
| | **Total** | **22-36** |

## OPL4 (the user's decision, 2026-11-30)

The user: "vamos incluir o suporte ao OPL4". The arcade's sound (V: docs/ARCADE_ANALYSIS.md, "Clock and tempo",
"Commands", "The chips' setup"):
- **YM3812 (OPL2):** the tunes' voices, with sine operators only and no rhythm mode;
- **YM2203 (OPN):** the effects ($05-$2F, FM 0-2 and SSG 0-2), plus FM voices in tunes $31, $32, $36, $3C and $3D;
- **OKI MSM6295:** the samples ($3E-$4F, 64 KiB of ADPCM).

The OPL4's FM part covers the YM3812, so the tunes can play as the arcade's (I until measured). Its wavetable can play
the OKI's samples from the cartridge's RAM, at no cost to the R800 (I). The YM2203's FM is another kind of FM, so its
parts stay approximated (I); its SSG is the MSX's PSG, exact as in v1.0.0 (V).

The OPL4 is optional: it is detected at power-on, and without it the sound is v1.0.0's. On a turbo R it needs a slot
expander. Like the V9990, it is tested in openMSX only (its moonsound extension).

**The second FM bank stays** (the user, 2026-12-03: "ok, manteremos"). The reference game uses only FM bank 0 in play
(TM3A). Our tunes use bank 1 too: the YM2203's voices in tunes $31, $32, $36, $3C and $3D play as three OPL3
four-operator voices there. In bank 0 they would take 6 of its 9 channels from the YM3812's tunes. Moving them would
change those tunes: as PSG squares (v1.0.0's way), or as wavetable samples, which need more sample RAM than every
board has. Yamaha's YMF278B and YMF262 have both banks. So this is revisited only if a tester reports missing
instruments.

| Step | Work |
|---|---|
| S0 | The study and a probe: the chips' roles measured in MAME; the OPL4 (FM, wavetable, sample RAM, ports, waits); the music's path (the arcade's register writes replayed, or its 6502 driver ported); the YM2203's parts; the samples; openMSX's moonsound on the FS-A1GT with the gfx9000; the effort |
| S1 | The OPL4 path, after S0: the detection, the music, the samples, the effects |

## Progress (2026-11-30)

Reports: build/archive/<step>/<step>.md (git-ignored; the facts are in this ledger and the docs named).

| Step | Done | Result |
|---|---|---|
| K0 | the bench | `Panasonic_FS-A1GT+gfx9000` in the gate (the FS-A1ST too since its ROMs were installed, overlay config mode); the V9990 dump; tools/v9990screen.py against an independent model |
| K1, K1b | the split, the R800's time | docs/V9990_SPLIT.md, renderlint; v1.0.0's logic 4.6-10.5 ms a tick (median), 9.3-14.7 worst |
| REPRO1 | upstream's fresh-clone build | `make rom` in a fresh clone builds release 1.0.0's ROM byte for byte (merged upstream) |
| K2a, K2b | the crowds' structure, maps 1-2 | docs/V9990_CROWDS.md (21 caps); map 1's street thugs 22 of 22 as MAME's; switched off (CROWDS=0) in the test ROMs until the overflow over 16 a line is drawn |
| K3a, K3b | map 1's data and the window | layers pixel-exact, parallax at 1/4; props keep their hues; the HUD in its own colours by raster palette swaps; layout A |
| K3c-K3f | the renderer in the game | test ROMs 1-4: map 1 on the V9990; the old V9958 renderer out; 20 pictures and 28 ticks a second; map 1's objects mostly drawn; `make rom` builds the V9990 edition from a fresh clone |
| S0, S1ab, S1c, S1d | OPL4 | the arcade's YM3812 music on an OPL4's or OPL3's FM; the OKI phrases on the wavetable; the voices at the arcade's balance; tunes $31/$32/$3C/$3D's YM2203 voices as OPL3 4-op (the user: "ficou muito bom com o OPL4") |
| K4a | the lines over 16 on map 1, measured | tools/v9k/v9lines.tcl and .py; crowds off: ED-209's fight over 16 in 29 % of its pictures; crowds on: the street too (about 10 %); layer A's one bank (the street's greys) makes means 1-2 colour changes: the user's decisions (above); no renderer change, the test ROMs keep CROWDS=0 |
| K4b | ED-209's fight against MAME (faithful); the pictures re-cut to their pixels | tools/v9k/v9recut.py (mkv9game.py; the fight's lines 72-79 weighed first), tools/v9k/mamewalk_m1ed.lua (ED-209 smoking); crowds off: no line over 16 on map 1; crowds on: the street 98 pictures over 16 (most 22), the fight none; the previews of (a)-(c); test ROM 5 (CROWDS=0) |

The test ROMs and their scripts are in build/msx. The user's openMSX needs the script to pick the V9990's output by
name (`set videosource` to the value matching GFX9000, a second after the reset); `cycle videosource` did not work
there.

**Next:** test 4b (the V9958 keeps its message: test 3's V9958 showed map 1's first picture standing still); the pace of
30 pictures a second; the user's decisions on the lines over 16 (K4a: means 1-2 recolour the drawn objects on map 1) and ED-209's fight against MAME with ED-209 smoking; the glass shards and the weapon
group; then map 2 and the others in the arcade's order; the stills (the title unchanged, the story, the film, the
ending); the ROM's diet (254 of 256 banks used today: the V9958-only and Z80-only data go); OPL4: the plain OPL3
cartridge's 4-op voices, the FM effects as samples (previews first).

## The risks carried from the study

- **No real-hardware test** (the user's choice): openMSX models neither the V9990's waits nor its real timing.
  The datasheet's rules are followed instead, and real-hardware reports are welcome once the repository is open.
- **The PCM ring's slack against the V9990's uploads** (the study's review): the effects' PCM must not starve while
  the R800 feeds the V9990. K3 measures it.
- **The R800's time with the arcade's crowds** is unmeasured: K1 and K2 measure it before the renderer is built.
- **The effort** may be optimistic (the study's review): the estimate is revisited after K3.

## The ledger (V9990 facts for this edition)

Verified facts (V) apart from inferences (I), with their sources. The study's facts are in
`docs/V9990_FEASIBILITY.md`; new ones go here as the steps find them.

Sources added by K0: **[DS]** Yamaha's V9990 datasheet (map.grauw.nl/resources/video/yamaha_v9990_datasheet.pdf),
page 5, "Description of terminals, 1) CPU interface" (read in the study's [B]); **[PM]** the V9990 programmer's
manual's transcription (msxbanzai.tni.nl/v9990/manual.html): an HTML page with no page numbers, cited by its
section; **[OM]** openMSX 22.0's source (tag RELEASE_22_0, src/video/v9990); **[K0]** the bench (build/archive/k0/k0.md).

### K0: the bench (2026-11-30)

- **V [K0]:** the gate's machine `Panasonic_FS-A1GT+gfx9000` (tag v) runs: the ROM in slot 1 as a 2 MiB Konami SCC
  ROM, slot 2 free; the GFX9000 takes no slot, only I/O 60h-6Fh (openMSX's slotmap and iomap; its gfx9000.xml has
  no slot). `Panasonic_FS-A1ST+gfx9000` (tag w) does not start: its firmware is not installed in MSX-AI's isolated
  home.
- **V [K0]:** the test ROM ran on the R800 (GETCPU 1) from a fresh machine with random RAM and random V9990 VRAM
  and palette, set P1 from the power-on state and later B1, and its seven dumps (two P1 scenes, one B1 scene at
  4 bits) match tests/v9k_model.py pixel for pixel. The renderer broken on purpose differs: the nibble order
  (44,448 pixels), 17 sprites a line (248), no back-sprite mask (31 and 87), no bitmap interleave (50,804).
- **V [K0], openMSX 22.0, the R800, code and data in RAM, interrupts off, P1 with display and sprites on, each run
  started at the V9990's vertical blank (the timer's count is 3.9102 us):**

  | Transfer | Counts | Time |
  |---|---|---|
  | OTIR to P#0, 16,384 bytes | 8,041 | 1.919 us a byte (521 KB/s) |
  | 16 unrolled OUTIs to P#0, 16,384 bytes | 8,203 | 1.958 us a byte |
  | Palette: R#14 = 0, then 192 bytes to P#1; 16 times | 1,524 | 372 us an upload (1.94 us a byte) |
  | LMMM 16 x 16 with its 21 register writes and the CE wait; 16 in a row | 624 | 152.5 us each (in the blank: the display-off rate) |
  | LMMM 256 x 64 | 4,680 | 18.30 ms (1.117 us a dot over the blank and the display) |

  The copy was exact (VRAM 1C000h-1DFFFh = 18000h-19FFFh). P#5's VR (bit 6) rises once a frame.
- **I [K0]:** the model reads the manual's sprite priority as "the first listed sprite with a colour at a pixel is
  the one picked; behind the front layer it is hidden there, and later sprites do not show through"; openMSX does
  the same (renderSprites). B1's colour index 0 (palette or backdrop?) is not in [PM]: openMSX shows the palette's
  entry (rasterBP4); the bench leaves index 0 out. The title's conversion must settle it.

### The V9990's waits and access rules that openMSX does not model (K0)

Each rule as the source states it (V), then what the edition's code does (the bench's routines in msx/v9k/v9test.asm
already do it; K3's driver keeps it).

1. **VRAM writes wait for the chip.** "If writing to this port has taken place before completion of data write in
   VRAM, a WAIT signal is output" (V: [PM] P#0); /WAIT "becomes active (Low) while VDP is busy when reading or writing
   is executed from CPU" (V: [DS] p. 5). openMSX writes at once (V: [OM] V9990VRAM.cc writeVRAMCPU). The code assumes
   no rate: openMSX's 1.92 us a byte is a lower bound for every budget (I).
2. **VRAM reads.** A P#0 read "before data preparation" waits, and "When VRAM read address has been modified to
   prepare the VRAM address data at completion of data write to R#5, it must be written in R#5" (V: [PM] P#0). The
   code: a read address written in full, R#5 last, then the reads.
3. **The full address every time.** "Always the full address must be written. Specifying partial addresses will not
   work correctly" (V: [PM] "Access of VRAM"). The code: R#0, R#1, R#2 (or R#3-R#5) at every address change
   (v9_wadr), never a partial update; one address change is 4 OUTs.
4. **The palette.** R#14's two low bits are a ternary counter (R, G, B); "Setting these counter bits to 3 manually
   will cause the next palette write to be ignored"; "changes to either Red, Green or Blue values take effect
   immediately"; a P#1 read waits "till the data has been prepared" (V: [PM] "Access of palette", P#1). The code:
   R#14 written (low bits 0) before each upload, whole entries of 3 bytes, and uploads in the vertical blank (a
   colour changed during the display shows half-written on the lines drawn meanwhile: I).
5. **The command data port.** "Access to this port when the status TR bit is 0 while the command is being executed
   will result in an output of WAIT signal"; TR "is reset through P#2 access" (V: [PM] P#2, P#5; [DS] p. 5). The
   code: a stream through P#2 (LMMC, LMCM, CMMC) polls TR before each byte; the edition uses LMMM and LMMV, which
   need none.
6. **The command engine's flags.** "As soon as execution is started, the status CE is set to 1 and upon completion,
   it is reset to 0. Furthermore, the interrupt flag CE is set to 1" (V: [PM] "Command execution method"); the
   interrupt flags are "not reset automatically, 1 should be written to the applicable bit to reset it" (V: [PM]
   "Interrupt"). The code: a command's registers (R#32-R#52) are written only while CE is 0, R#52 (OP) last (the
   manual sets the parameters before the command and defines no change during one: I); the CE interrupt flag is
   cleared by writing 1 to P#6 bit 2.
7. **VRAM access while a command runs.** The CPU's P#0 and P#2 accesses are paced by /WAIT (V: [DS] p. 5); no source
   read gives the CPU's share of the VRAM cycles beside the command engine (the study's [B], R1). openMSX serves the
   CPU at once and times the engine by its own tables (V: [OM] V9990CmdEngine.cc). The code: uploads beside a running
   command are allowed (the chip waits) but their speed is unknown, so the driver's budget keeps them apart where it
   can (I).
8. **The order of the ports.** P#4 selects a register (bit 7 WII and bit 6 RII stop the number going up); P#3 then
   writes or reads it and the number goes up (V: [PM] P#3, P#4); the address registers come before P#0's data (V:
   [PM] "Access of VRAM"). The code: a P#4-P#3 run and an address-then-P#0 run are never split by another routine
   that uses the same ports (the selected register and the address are the chip's state, one for everyone): either
   the main code runs them with interrupts off, or the interrupt handler touches no P#0, P#3 or P#4 (I).
9. **The reset.** P#7 SRS: "Writing 1 will set all ports except this one in power ON reset state. 0 should be
   written to cancel it" (V: [PM] P#7). The code: 1, then 0 (v9_reset), then every register written: nothing relies
   on a power-on value, and every VRAM byte a picture shows is written first (the gate fills VRAM at random).
10. **openMSX's own gaps that the code steers around** (V: the study, "The openMSX set-up"): no /WAIT or VRAM access
   slots; ADVN and CMMK not implemented; R#8's display enable taken at the next frame; P1's command coordinates marked
   TODO (a line is 128 bytes, as K0's copy confirms).

### K3a: map 1's pictures on the V9990 (2026-11-30)

Sources added by K3a: **[K3a]** the step's run (build/archive/k3a/k3a.md): MAME's capture of map 1
(tools/v9k/mamev9k.lua beside map 1's pilot, 9,000 ticks, 18,082 frames of play), the converters (tools/v9k/v9layers.py,
v9sprites.py, the rule in v9conv.py), the viewer ROM (msx/v9k/v9view.asm) on the gate's `Panasonic_FS-A1GT+gfx9000`.

- **V [K3a]: map 1's layers never scroll vertically:** both y registers hold 256 in every frame of play. The front's x
  register is the camera's x modulo 512 (256 to 1536 unwrapped), the back's 256 + (camera x - 256) / 4 modulo 512 (256
  to 576): the parallax at a quarter. With the arcade's world laid in P1's name tables at (world column mod 64, world
  row mod 64), the registers' 9-bit values go to R#19-R#20 and R#23-R#24 unchanged: the viewer's dumps match MAME's
  pictures at six camera positions (CIE76 dE over the window 3.3-5.4, the HUD's text included, which the V9990 does
  not draw yet).
- **V [K3a]: map 1 in P1's data:** layer A (the front, one block row of 256 lines, x 256-1791) 923 patterns of 8 x 8
  (29,536 bytes); layer B (the back, x 256-1023) 196 patterns (6,272 bytes). Both far under the budgets (8,160 and
  7,680).
- **V [K3a]: map 1's sprites:** the walk drew 1,119 (cell, palette) pairs of 728 cells; with RoboCop's whole frame table,
  1,272 pairs: 162,816 bytes at one facing. 282 of the 1,296 drawn variants are flipped in X, 2 in Y. A tick's list,
  clipped to the window, never passed 125 sprites (ticks 0-1400).
- **V [K3a], the colours (CIE76 dE as the V9990 shows a 5-bit colour, weighted by pixels):** layer A at 15 colours of
  84: mean 3.39, 1.92 % of the pixels over 15, 0.15 % over 25; layer B at 16 of 27: mean 1.57, none over 15; the
  sprites at 24 colours (banks 2 and 3, 6 of bank 3 kept for the HUD) of 128: mean 5.49, 2.25 % over 15, 0.04 % over
  25; no hue turned past 45 degrees anywhere. Per arcade palette: RoboCop (0) 4.5, ED-209 (1) 5.2, the thugs (10)
  4.7, palettes 3, 4 and 7 (props) 13-16. The HUD's rows hold 19 colours: at 6 entries, mean 16.1.
- **The window, K3a's choice (I, from V counts):** the V9990's 212 lines show the arcade's raster lines 36-247 (its
  visible lines 28-239), the bottom 212 of 240. The camera keeps RoboCop's feet at visible line 216 on map 1 (232 on
  the maps whose anchor is 16), and the bottom 14 lines are the band where the arcade prints POWER and ENEMY (text
  rows 29-30). The top 28 lines held 0.016 % of the capture's sprite pixels. The cost: the score, HI and TIME rows
  (text rows 2-5, visible lines 8-39) must come down at least 20 lines.
- **I [K3a]:** each arcade palette maps whole to one bank (a cell drawn with two palettes is two V9990 cells: the
  feasibility's 292 KB counted cells, not pairs). openMSX writes VRAM at once: the viewer's records that upload a
  scene's first cells would overrun a frame on a real chip (K0's rule 1); the dumps are taken per record, so the
  pictures hold.

### K3b: the props' colours, the HUD and the window (2026-11-30)

Sources added by K3b: **[K3b]** the step's runs (build/archive/k3b/k3b.md): the converters with the hue and lightness
guard (tools/v9k/v9conv.py), the HUD's converter (tools/v9k/v9hud.py), the viewer ROMs of the window layouts A, B and C
(`make v9k3b`) on the gate's `Panasonic_FS-A1GT+gfx9000` (list v9k3b3: dumps 23/23 each, the R800), tools/v9k/v9k3b.py.

- **V [K3b]: the props K3a saw lose their hue are two things.** (1) The shops' poster and TV screens are layer A tiles,
  not sprites (at tick 620 the only sprites besides the characters are the crate, palette 6, and two bullets, 4): their
  cool blue-greys (123,142,142), (90,104,104), (56,71,71), (17,34,34) were fitted to warm olive greys, 2.31 % of layer
  A's pixels, which K3a's guard did not count (it looked only at chroma 10 or more). (2) Sprite palettes 3 (glass
  shards: never still), 4 (fire, explosions and bullets; its still cells are debris lying in the boss fight) and 7 (one
  falling object, 49 ticks): greys shown teal, a cream shown grey, a wheel's greys shown brown and gold.
- **V [K3b], the means measured** (the sprites' pixels of ticks 0-1400; "breaks" = the new guard: a hue turned past 45
  degrees with both chromas 4 or more, a grey shown with chroma 10 or more, chroma 15 or more shown grey, or a lightness
  moved past 20, over dE 5): K3a 5.49 mean dE, 0.6 % breaks; the HUD's 6 entries out of bank 3 (d) 4.19, 0.34 %; with
  the hue guard in the fits 4.02, 0 hue breaks but 0.38 % lightness; (b) per scene (the street to tick 1114, ED-209 from
  1115) 3.58 and 2.91; (a) props into layer A reaches none of the breaks (palette 3 is never still, 7 falls, 4's still
  cells are the boss fight's debris; the crate and palette 5 are still but already near, dE 6-7). **Chosen: (d) with the
  guard on hues and lightness** in every fit (layers and sprites): the sprites 4.24, 0.73 % over 15, no break; palette
  3 16.2 to 3.6, 4 14.3 to 8.7, 7 13.0 to 12.0; layer A 3.75 (K3a 3.39), 0 breaks (2.31 %); layer B 1.55. Its cost:
  none at run time (the HUD's colours move to the raster swaps below).
- **V [K3b]: tools/msxhud.py's char_pens reads the text characters' planes in order; MAME's dec0 charlayout takes them
  as quarters 0, 2, 1, 3** (bits 1 and 2 swapped): 5,818 of 5,818 HUD pixels of three snapshots match MAME's colours
  with the swap, 53 % without. The MSX2 edition used the shapes only. K3a's HUD colours were read with the wrong pens:
  with the right ones its 6 shared entries give mean dE 17.4 (51 % over 15).
- **V [K3b], the HUD as sprites** (2 x 2 characters a cell, the arcade's places; window A: the top group from line 0,
  the bottom group at 196-211): 7 sprites a line on the top group's first 16 lines, 5 on the next 16, 7 on the bottom
  group; 126 distinct cells over the run. With the play's sprites, no line of window A over the capture's 9,000 ticks
  loses a play sprite to the HUD (the play alone passes 16 in 234 ticks); window C's bottom group (12 a line) would cost
  7,868 sprite-lines in ticks 0-1400.
- **V [K3b], the raster swaps (window A, openMSX 22, the R800, the line interrupt through the BIOS's 0038h and
  H.KEYI):** banks 0 and 1 are the layers' only (play sprites use 2 and 3), map 1 never scrolls vertically, so the
  entries no layer pixel shows on lines 0-35 (bank 0: 4-15; bank 1: 14-15) and 192-211 (bank 1: 3-15) are fixed. The
  blank's write (81 bytes) ends 44 lines before line 0; the line interrupt at 32 (R#10-R#11 IL, R#12 IX = 0, R#9 bit 1
  IEH; the flag P#6 bit 1, cleared by writing 1) reaches the handler 68 us after 0038h and its write (42 bytes) spans
  lines 33.0-35.6; the one at 192 reaches it 51.5 us after and spans 192.8-195.0. A byte costs 2.1-3.5 us with the code
  and tables in the ROM (K0's 1.94 was in RAM).
- **V [K3b], zero glitches:** in all 18 previews (3 windows x 6 camera positions), rendered with the palettes the frame
  showed (dumped after each swap), no pixel but the HUD's sprites' changes on the rows a swapped palette shows, and none
  changes on the rows a write spans.
- **V [K3b], the HUD's colours:** window A, the HUD's text pixels at the arcade's place against the V9990's, mean dE
  0.48-1.19 a picture (0 % over 15); the top group's 16 colours have 14 free entries there, so two pairs of one hue
  merge (yellows dE 11.3, greens 14.5); the bottom group's 13 are exact. B: 12 free entries, four pairs merge; C: none
  merge, but the bottom group takes 12 sprites a line.
- **I [K3b]:** the margin after the top band's write is 0.38 lines (the entries come back into use at line 36): the
  edition's driver should take the line interrupt in its own handler (page 0 in RAM, or IM 2) rather than through the
  BIOS, which costs 50-70 us. The free entries are fixed only while a map does not scroll vertically: on the others the
  driver picks them per frame.

### K4a: the lines over 16 sprites on map 1 (2026-11-30)

Sources added by K4a: **[K4a]** the step's runs (build/archive/k4a/k4a.md): tools/v9k/v9lines.tcl (every picture's
object groups in the sprite table and its lines' counts; a line over 16 logged with its entries) and v9lines.py, on
cheat labs of main 7f43bd1's sources (`CROWDS=N tools/labrom.sh OUT NAME CHEAT=1 INVULN=1 TAG=93`: crowds on
b062844d..., off 26155df6...), `Panasonic_FS-A1GT+gfx9000`, seed 41, 230 s: the shooting walk, then right and fire,
two rounds of map 1 with ED-209's fight in each; MAME's capture of map 1 (K3a's build/v9k/mame/m1/v9k_sprites.txt,
9,000 ticks: 1,137 without ED-209, the street, and 7,863 with it, its fight), each cell counted on the window's
lines.

- **V [K4a], the port** (pictures of map 1 / with a line over 16 / the most on a line):

  | lab | the street | ED-209's fight |
  |---|---|---|
  | crowds on, run 1 | 1,794 / 173 / 23 | 2,107 / 585 / 26 |
  | crowds on, run 2 (the same ROM and seed) | 1,869 / 185 / 22 | 2,056 / 532 / 25 |
  | crowds off | 1,992 / 0 / at most 16 | 2,336 / 666 / 25 |

- **V [K4a], what is on those lines:**
  - the street (crowds on): lines 136-191, 2,002-2,152 lines over 16 a run. Their sprites, a mean a line: the street
    thugs $2B 12.1-12.4 (2 sprites wide; 4 when one lies dead, 64 x 16 on its feet's line), RoboCop 2.2-2.3 (up to 7:
    two of his cells twice at the same place, t 227.09), the walkers $01 1.6-1.8, the crates 0.8-0.9, bullets 0.5-0.6,
    $1D 0.3-0.4. Six thugs side by side made 20 with RoboCop (t 15.07);
  - ED-209's fight (crowds on or off): lines 72-79 (1,376-1,785 lines a run), up to 25-26: the four gunmen up high $02
    (the field slots; 3 a line each, their body's 2 and the gun's cell) 11.2-11.4, ED-209's body 4.4-4.5 (its top
    row, y 76), its smoke 0.8-1.0 (6 at most: three puffs of 2 x 2), bullets, a walker $01. The renderer lists ED-209
    last, so its top row and smoke are what the V9990 drops there, in the test ROMs too.
- **V [K4a], MAME's capture:** the street has a line over 16 in 73 of 1,137 ticks (most 21), and in 24 counting only
  the cells with a pixel on that line (most 19); ED-209's fight in 3 of 7,863 (most 19), and in none counting pixels
  (most 14; on line 76, 14 at most). ED-209's cells (palette 1) begin at line 80; palette 4 (fire, smoke, bullets)
  covers lines 64-79 in 2,732 cell-ticks only.
- **I [K4a]:** the port's ED-209 fight carries more on lines 72-79 than the capture: the smoke (the pilot's ED-209
  hardly smokes) and the body's top row (76 against 80). A MAME run with ED-209 smoking compares them.
- **V [PM], [OM]: one palette bank a layer.** "P1 layer "A" ... use offset specified in R#13 PLTO3-2. P1 layer "B" ...
  PLTO5-4" ([PM], colour specification); openMSX takes palA and palB from R#13's offset and 13 bits of the name entry
  for the pattern number (V9990PxConverter.cc). "Up to 16 sprites can be displayed on one horizontal line" ([PM]).
- **V [K4a], layer A's colours:** map 1's bank 0 is the street's 15 greys; the front layer shows 14-15 of them on every
  band where the crowds stand (lines 72-95: 15; 136-191: 14; at ED-209's camera, 1536: 12-14), so no entry is free for
  a drawn object's colours. The sprites drawn with bank 0's nearest colours (CIE76, K3b's guard; mean dE / pixels over
  15 / breaks): ED-209 (palette 1) 11.5 / 33 % / 54 %; RoboCop (0) 12.7 / 48 % / 37 %; the thugs and gunmen (10)
  33.1 / 94 % / 69 %; palette 12 29.7 / 77 % / 69 %; the crates (6) 20.5 / 97 % / 17 %; fire and bullets (4)
  53.8 / 94 % / 94 %. As sprites today: 4.24, 0.73 %, none (K3b).
- **V [K4a], the overlap inside an object:** re-cut into the fewest 16-pixel columns their x-ranges need on a line,
  the objects would bring 330 of the 3,708 crowds-on lines over 16 to 16 (an upper bound: x-ranges, not pixels).
- **I [K4a], means 2's time:** with K0's 1.117 us a dot (LMMM during the display), a moving 32 x 64 object costs its
  scenery's copy and its cells with TP, 2 x 2,048 dots, about 4.6 ms a picture, plus its name-table entries in the
  blank; two thugs in a crowd picture, about 9 ms of the 50 of 20 pictures a second.
- **V [K4a], the gate:** tools/labrom.sh passes its MAKEVAR=VALUE to `make -n rom` only, and mkrom.py reads CROWDS
  from the environment: a crowds-off lab is `CROWDS=0 tools/labrom.sh ...` (with `CROWDS=0` as an argument the lab was
  the crowds-on ROM byte for byte). Two runs of one ROM and seed differ (picture counts 3,901 and 3,925): the figures
  above give both.

### K4b: ED-209's fight against MAME, the re-cut (2026-11-30)

Sources added by K4b: **[K4b]** the step's runs (build/archive/k4b/k4b.md): MAME's run build/v9k/mame/m1ed (`make walk
WALK=m1ed ... WALKPILOT=tools/v9k/mamev9k.lua` with V9K_INNER=tools/v9k/mamewalk_m1ed.lua and MAMEWALK_M1UP=0), the cheat
labs of the FS-A1GT (seed 41, 230 s, K4a's keys) and test ROM 5 on the FS-A1ST.
- **V [K4b], ED-209's hits:** his shots across pass under its boxes (msx/ed209.asm's ed_hits; MAME: a pilot that jumps and
  shoots took it from 34 to 15 in 1,800 ticks); the run set its energy to 0 at tick 2868 (printed as the fallback) and
  it smoked 72 ticks, then left.
- **V [K4b], the fight's place:** the port's ED-209 records (tools/v9k/mkv9game.py, mxc06_cells) match MAME's cells at
  the anchor (x - cam_x, y - cam_y) for all 8 frames: the top row is at line 76 for frames 3, 4, 7, 8 and 82 for 1 and 5
  in both. K4a's "80" came from the capture's mix of frames. Its smoke starts on line 62 in both, 6 sprites on line 78.
- **V [K4b], MAME's fight counted as the V9990 counts** (window A, each cell on its 16 lines): before the smoke 510 of
  1,738 ticks over 16 (most 21), during it 47 of 72 (most 23: palette 10's gunmen 13, the smoke 6, ED-209 4, on line
  78); counting only pixels: never (most 16). The port's worst (K4a): gunmen 12, smoke 6, body 4-5, plus bullets and a
  walker of the play: the same load, no fidelity difference.
- **V [K4b], the re-cut** (tools/v9k/v9recut.py, checked on every record: the same pixels in the same banks in both
  flash phases): 6,517 pieces to 4,984; 1,292 cells (3 blobs), 2,543 store keys (1,536 in VRAM). Its own check and
  tests/test_v9recut.py.
- **V [K4b], the lines over 16 after the re-cut** (cheat labs, as K4a's): crowds off: none on map 1 (4,798 pictures);
  crowds on: the street 98 pictures (1,251 lines, most 22; e2B 13.5 a line), the fight none (4,240 pictures). Without
  the fight's weighting (the first re-cut) the fight kept 5-8 pictures at 17-19 on line 77.
- **V [K4b], the pace:** crowds off 22.0 pictures and 27.7 ticks a second, crowds on 19.5 and 27.6 (K4a: 19.9 and 27.7,
  17.9 and 27.5): fewer sprites, fewer cells to copy.

### K4c: map 1's scenes and the overflow into layer A, (b) (2026-12-01; not finished)

Sources added by K4c: **[K4c]** build/archive/k4c/k4c.md; tools/v9k/v9scenes.py (build/v9k/game/v9k_scenes.inc,
scenes.json, build/v9k/previews_k4c); msx/v9k/v9ovf.asm; same-logic runs of test ROMs 6 and 7 (tools/gate/tr.tcl,
trram.py) on the FS-A1GT+gfx9000.
- **V [K4c], K5's open question:** test 6 never puts bank 1 at 8000h through map8 (0 calls in 120 s with keys, 0 idle);
  test 7 does (5,634 with keys, 220 idle): from en_rec (msx/budget.asm, the V9958 sprite budget, en_prep's epf0: 4,227)
  reading K5's stubbed ENE, pmp_fed's bank restores after it, and hud_draw once (the stubbed HUD). **The logic is equal:**
  trram with mask_render.txt (less the labels these builds lack, plus the OPL4 player's RAM OPLR..OPLR+127, the sound's
  fade timed by the frames) PASS over 3,099 ticks with keys and 2,662 idle. The readers are render-side and masked.
- **V [K4c], map 1's front layer and the bank swap:** layer A's patterns keep one set of indices for the map, so a
  scene can only change entry colours, and only entries no pixel shows when it begins or ends (else a pixel the arcade
  keeps changes). The window (camxw 256-1536) shows 9-15 of the 15 entries at every camera; the cuts with the fewest
  are camxw 752 (9 shown) and 1232 (11). Three scenes: 256-744, 752-1224, 1232-1536 (ED-209's fight in the last).
- **V [K4c], the fit** (the entries shown at a cut keep today's colour; the others fitted to the scenery and the
  objects that may move there, palettes 10, 12, 15 and 5, 6; the scenery kept to a mean dE of 0.5, 0.5 % over 15, 0.1 %
  breaks): scene 0 entries 10, 15 changed, scenery 0.23 / 0 % / 0, objects 19.6 / 66.8 % over 15 / 1.06 % breaks; scene 1
  entries 5, 14, scenery 0.32 / 0.39 % / 0, objects 15.9 / 43.5 % / 1.06 %; scene 2 entries 5, 14, scenery 0.06 / 0.2 % / 0,
  objects 15.6 / 62.9 % / 1.06 %. No scene needs (c) by the scenery rule, but the objects get far less than K4b's
  preview of (b) (11.2 / 27 %), which re-indexed the scenery freely: a swap cannot. A first fit without the mean cap
  moved a wall's beige to olive (mean 2.3 but visible): the cap stays.
- **V [K4c], the renderer (msx/v9k/v9ovf.asm):** objects marked by class (enemies, props, never moved), taken out from
  the last listed up while a line is over 16 (later objects over them too; never-moved ones keep them in), drawn into a
  canvas of layer A patterns (lines 1840-2031, two sets; remap slots 1824-1839; the store's second region now 1792-1823)
  by LMMM (the scenery's 8 x 8 patterns, then the cells remapped by the CPU, with TP), the name table pointed at it in
  the blank and put back after. **It crashes the game at the first in-game scene change** (camxw 752, 20.36 s in the
  cheat lab, seed 41): 0.13 s later SP is 5846h at camv_rdy_w/v58_regs (msx/scroll.asm) with page 0 on the BIOS; no
  code ran inside the remap tables; the cause is not found. Before it (11-20 s) 0 lines over 16 and v9check's tiles and
  swaps clean on the bursts. No test ROM 8 was released.
- **V [K4c], z80asm:** an `equ` whose expression names a label defined later (here an include's) evaluates to 0
  silently: v9k_scenes.inc is included first.

### K4d: map 1's crowds on, (c) and (b) as the user chose; the crash (2026-12-01)

Sources added by K4d: **[K4d]** build/archive/k4d/k4d.md; the runs SP/v9k/k4d_runs (gtL2, gtK2, gtI2, crash2-5).
- **V [K4d], K4c's crash:** not the stack's depth: en_prep (msx/budget.asm, the V9958's budget, still run) overran e_tl's
  16 pairs with the crowds on, then e_m, and wrote CUR_SW..SW_DUE; the VBL armed the V9958's second table, ISR_RAM jumped
  to SW_RAM (empty on the R800), RST 38h's BIOS routine never cleared the V9990's interrupt and the nested interrupts
  took the stack down. Fixed under V9K (appends capped, sw_arm a ret).
- **V [K4d], (b) for props:** map 1's props (palettes 5, 6) in the scenes' fitted banks: 7.57 / 11.76 / 5.77 mean dE, 14.2 /
  14.12 / 1.37 % over 15, lightness moved on 0.21 %: none holds, so map 1 keeps one bank and the props get (c).
- **V [K4d], (c) with hysteresis:** 0 pictures with a line over 16 (GT lab 3,945 pictures, test 8 with keys 200 s and
  idle 100 s); 22 and 35 leaves, 0 toggles, 12-25 pictures out (means 15.6 and 14.6); v9check 0 faults (150 dumps).
- **V [K4d], the pace:** 16.8 pictures and 28.7 ticks a second (GT lab, 60-180 s; K4b's 18.0-18.2 and 29.0).
- **I [K4d]:** the FS-A1ST was not run (its firmware is missing from the lane's profile).
- **V [K3h]: the V9958's leftovers.** With the crowds on, map 1's V9990 build still ran the V9958's sprite budget
  (en_prep/en_rec), ED-209's V9958 picture (ed_want's job) and the grenades' (gn_tick): out of V9K builds (renderlint's
  V9K_OUT), the pace 17.1 -> 20.2 pictures a second (29.2 ticks) on the FS-A1GT, 19.7 on the FS-A1ST. One tick and one
  picture still take about 43 ms (v9_pic 28, the enemies' slots 8, the interrupts 5): build/archive/k3h/k3h.md.
- **V [K3h]: the weapon group** is the arcade's hud_weapon ($1A398): icon lists $1B2A6, digits $1B30E (20AC + 2d),
  ':' 20AA/20AB, "Full" 20C2 20C0 / 20C3 20C1; MAME's text layer agrees (ticks 20-1340).
- **V [K3i]: the pace.** pcm_isr_rom (the effects' V9958 line-interrupt routine in ISR_RAM) lacked isr8_rom's V9990
  check: a V9990 flag that came while it was installed looped the R800 through it (17.4 ms of each 49 ms picture). With
  the check, and the renderer's columns, SAT, HUD and LINECNT work cut (12.6 ms a picture from 27.1), map 1 with the
  crowds on shows a picture every tick: 29.25 pictures and 29.33 ticks a second on the FS-A1GT and the FS-A1ST.
- **V [K3i]: logic waits for the V9958's columns and ED-209's V9958 load** (trram): without them the crates' explosion
  never started and ED-209's fight began at count 64 against 90; they stay until the logic gets their completions.
- **V [K3i]: MAME's palette-3 sprites on map 1 are the biker's motorcycle and wheel**, not the glass shards (K3b).
### K3j: map 1 against the arcade, the long runs; test ROM 11 (2026-12-01)

Sources added by K3j: **[K3j]** build/archive/k3j/k3j.md; the port's record gtA (test 11, `Panasonic_FS-A1GT+gfx9000`,
the gate's course m1 in tr.tcl's rec mode: the keys and the state a tick, 3,412 ticks) and its replay on the FS-A1ST;
MAME's run of the same keys (`make walk` with MAMEWALK_KEYS from gtA's keys one tick later, tools/v9k/mamev9k.lua over
a pilot that gives none: snapshots every 2 ticks); v9run.tcl's runs gtS (the same course's pictures every 0.5 s and the
sound commands queued, `sfx`), gtI/stI (no key from the reset, 185 s) and gtL/stL (340 s: the course, ED-209's fight
with lab keys, A every 5 s from 220 s). Previews: build/v9k/previews_k3j (index.png: MAME beside the port).

- **V [K3j], the course is the arcade's to tick 215:** with the port's keys a tick later in MAME (MAME's tick T + 1 =
  the port's T; the port's tick 1 is MAME's line 1), the camera and RoboCop's x and y are equal on ticks 1-215, and the
  energies and scores too, but for the round's first group (below).
- **V [K3j], the differences found (the port's; not fixed in K3j, the budget):**
  - **the police car** ($19, palette 5, cells $4CE-$4DB at world x 256-335): MAME draws it on ticks 1-74; the V9990
    build never does (the pairs at camera 256). I: the V9990 layers are the arcade's tile layers, which do not hold it
    (it is sprites there), and the logic's slots give the renderer no object for it;
  - **the round's first three street thugs** come a tick late: MAME takes them at tick 1 (x 507, 523, 539), the port at
    tick 2; they walk 4 px behind and touch RoboCop a tick later (energy and score a tick later at ticks 29-37). The
    next groups match tick and place (tick 152: x 635, 651);
  - **RoboCop's landing tick:** MAME keeps x on it (tick 216: 659, 477 -> 659, 480), the port moves him by the air
    speed (659 -> 662): the courses part there by 3 px;
  - **the bike** ($05) comes at tick 338, camera 768 in the port, at tick 251, camera 591 in MAME (I: after the
    landing's 3 px the courses differ, but not by 177 px of camera: the record's take or its slot, to find);
  - **TIME:** the arcade's clock is 3:00 at line 0 and 2:58 by tick 26 (it runs during the round's start); the
    port's starts at its first tick and counts 29 ticks a second (the rule kept): it shows 1-2 s more at the same tick;
  - **the end of the energy:** both lose the last of it at ticks 395-401; the arcade (one credit) ends the game; the
    port goes on (tick 405: energy 40, in place) and, at later losses, restarts the round from its start or begins a
    new game (gtL: new games at 130 s and 170 s). I: release 1.0.0's rule for a machine without coins.
- **V [K3j], the sound commands** (gtS against MAME, the port's course a tick ahead from tick 100): the effects match
  code for code ($48 at 29, 33, 37 in both; $3F/$48 169/170; $45 195/196; $48 207-209/208-210; $06 215/216; $48 251);
  MAME's $30 and $33 at ticks 2 and 3 are the port's $30 at its tick 0 and its tune started by the music player, not
  through `sfx` (I). The OPL4 was not in the gate's machines: the commands are the logic's, the same with it (I).
- **V [K3j], the glass shards:** MAME's map 1 draws sprite palettes 0, 1, 3, 4, 5, 6, 7, 10, 12 and 15 only (K3a's
  9,000 ticks and K3j's 415): 3 is the biker, 5 the police car, 6 the crates, 7 the pickup; `obj_07` ($8C0A, REA) is a
  window figure whose frame toggles 1/2 every 16 ticks. No glass object exists on map 1: nothing to draw.
- **V [K3j], the piece beside a falling gunman:** the arcade's falling gunman up high ($02, frame 4) lists a separate
  gun cell ($271, $277, $279, $27A, palette 10) beside the body, and palette-4 sparks ($169, $16C) where the shots hit
  (MAME's lists at ticks 449, 583-746): the port's frame records come from the same lists; kept.
- **V [K3j], the V9990's own differences on map 1** (no fix): 212 lines (the arcade's 28-239); the HUD's top group 20
  lines lower (layout A); the colours fitted to the banks (K3b); characters left out of a picture whole where a line
  would pass 16 sprites (K4d's (c)).
- **V [K3j], the long runs (test 11):** no key for 185 s, GT and ST: 5,211 ticks on both, v9check 9 and 6 dumps, 0
  faults; 340 s with keys (deaths at ED-209's fight, two new games, the round restarted), GT and ST: 9,477 ticks on
  both, v9check 29 and 8 dumps, 0 faults; gtS 28 dumps, 0 faults. ED-209 beaten and its retreat: K3i's labs on test
  10's code (test 11 differs by its number only).
- **V [K3j], the user's list for map 1** (build/archive/k3j/USER_LIST_2026-12-01.md, found during the step): checked
  only RoboCop's pistol shots walking and jumping, at the same camera on ticks 58-208 (MAME | port, 3x:
  previews_k3j/shots.png): his frames, places and the shots' pictures match. **Not checked yet:** the other weapons and
  aims, every enemy's bullets by angle (muzzle, first place, path), the bike's pictures and crash (it comes late in the
  port, above), the explosions of every kind, the punch's spark, the grenades: each needs a MAME course to its moment.
### K3m: map 1's list, part two: the HUD's bars, the bike, the explosions (2026-12-01)

Sources added by K3m: **[K3m]** build/archive/k3m/k3m.md; REA on hud_power $1FF2, hud_enemy $343A, hud_enemy_init
$3418, draw_05 $8B54, xrefs of $1FF2 ($363A: every pass); MAME walks k3m_mame/pw ($FFB242 poked before each pass, 40-0)
and bk (the bike's +$17 set to 1 before tick 253), on K3l's gtC keys; the port's runs SP/v9k/k3m_g (P: the bars poked at
v9_pic; B, B3: the gate's m1 keys, bursts at 241-290 and 274-324; B2: the bike's en_hp set to 1; I: no key 90 s);
previews build/v9k/previews_k3m (index.png).
- **V [K3m], the bars' cause:** POWER's empty cell was char $6C: K3f's glyphs were $64-$6C, but hud_power writes $8F (the
  grey ticks) for a cell with no point ($64 full, $64 + 8 - r for 1-7). ENEMY's bar was drawn as POWER's (5 cells of 8
  points, partial cells): hud_enemy draws 8 cells of $2064, the first while the boss has energy (+$17), each next one
  while what is left is at least $FFB578 (b_step), the others blank. Fix (4b833b4): the glyphs $64-$6B then $8F
  (mkv9game.py), hud_build's ENEMY by hud_enemy's rule, b_step in hsig_t.
- **V [K3m], the bars against MAME:** POWER at every value 40-0 (5 cells; red under 8) equal to MAME's pictures with the
  same value; ENEMY at b_hp 40-0 (b_step 5): the cells by the rule, pictures equal to MAME's ED-209 fight at 8, 7, 6, 5
  and 0 cells (m1 capture 1080, 1200, 1240, 1280; m1ed 2880); 1-4 cells: no MAME picture (the same glyph).
- **V [K3m], the blocks:** the capture's columns (8-20) covered map 1's bars; POWER's 10 cells (r_emax 80) reach column
  22: the bottom group now covers 8-22 (20 blocks of 20; an empty block takes no sprite).
- **I [K3m], HUDM and HUDP:** HUDM is rebuilt with a block's cells (hud_cells) and read only by hs_build, which runs
  whenever a block changed; v9_pic builds only after the last picture was shown (v9_ready): the pair written is never
  the shown one. No fault found by reading; none seen in the runs.
- **V [K3m], the real hit:** MAME's 310 (13 -> 7, red); the port's bar turns red at 312: the touch comes 1-2 ticks later
  (K3l's open item), the bar's picture is right at each value.
- **V [K3m], the bike drawn:** the bike sets en_hid for the V9958 (bikevdp), os_one skipped it: now hidden $05 and $0E
  are drawn (4b833b4). Its pictures 3-4 (251-260), 5 (the turn, 280) and 1-2 (285 on) at MAME's tick and place (same
  camera); the wheels at MAME's 276, their spread at 280 equal.
- **V [K3m], its hit flash:** obj_draw $7ABA draws every piece in palette 15 while +$2B; the bike's pieces are palettes 3
  and 10, so K3f built no flash variant. Added for $05 (a64b057; keys 2,582 -> 2,656, OVL0 2A70h, OV_MAX 70). **I:** not
  yet seen in a picture (no burst on a flash tick).
- **V [K3m], the bike's touch (shared logic, not fixed):** MAME: each touch costs the bike 1 (+$17 6 -> 5 at 265, 5 -> 4
  at 310, RoboCop -6 each time); the port: 6 -> 1 at its first touch (266-268) and dead at the second (311: its
  explosions from 312 while MAME's rides on); the port's punch spark at 312. **I:** his punch lands on the bike in the
  port, not in the arcade; msx/bike.asm and the punch are release 1.0.0's: upstream has it too.
- **V [K3m], the explosions:** the slot explosions' places in the logic are the arcade's less 8 (ex_at, x_ex_spawn: the
  MSX2's 2/3 picture); the V9990 draws them at 1:1, so os_one now draws them 8 lower (4b833b4): the bike's first at
  MAME's place (265). The bike's three come one at a time (release 1.0.0's choice, M4): MAME 265, 267, 276 (11 ticks
  each, overlapping), the port 265, 276, 287 (a logic change for this edition: left). Not checked: the crates', the
  boom before ED-209, ED-209's, the grenades' (no same-keys course reaches them).
- **V [K3m], also seen:** RoboCop's hit flash (green, MAME 267-270, 312-314) is not drawn on the V9990.
- **V [K3m], checks (final ROM e7d1fd39...):** v9check 0 faults (P 82, B3 101, B2 141, I 3 dumps; the first ROM's
  P, B, B2, B3, I too), 0 lines over 16; no key from the reset for 90 s on the GT: 2,368 ticks (29.97 a second), IM 2,
  SP CFB3h; `make rom`, `make test` (187, OK, 16 skipped). V9_TESTID left at 12.

### K3l: map 1's timing against the arcade (2026-12-01)

Sources added by K3l: **[K3l]** build/archive/k3l/k3l.md; the port's records gtB and gtC (test 12, GT, the gate's m1
course in rec mode, 3,415 ticks); MAME's walks of their keys at the same tick (the port's tick k is now MAME's tick k:
its line T + 1 is MAME's line T); REA on $17D6C, $18B1E, $18B48, $18BE4 and the probe table $18C46.

- **V [K3l], the first group a tick late:** the arcade's round starts with a logic tick before its shutter opens
  (stage_tune's step 0; shutter_open runs inside the second tick, 58 frames with no task): the spawner takes records
  0-3 and the thugs step once (MAME line 1: 507, 523, 539). The port's first tick was the arcade's second. Fix
  (8cc0f11, msx/game.asm): one tk_go after the set-up. Now the same tick and place, their touches too.
- **V [K3l], the landing:** $18B1E's probes in the air are $18C46 + 8 x ($FFB237 & 3) (falling, facing right: (-12, 0),
  (0, 0), (12, 0), (14, -1)); $18B48: a side probe on a solid puts x back to $FFB24E (his x before the tick's moves),
  then the centre probe lands him. On the street the side probes are in the ground on the landing tick, so x stays
  (MAME 216: 659). The keys were the same there (R). The map-1 path (msx/shots.asm sa_one) lacked it, pg_air_x
  (maps 2-7) has it. Fix (8cc0f11): x back on every landing there.
- **V [K3l], TIME:** the arcade's $14FA counts every frame from time_init (3 frames before its first tick) through the
  shutter's: 2:59 with 42 frames left at the second tick's end, a second off at the decrement past 0 (58 frames). The
  port's clock ran from its first tick. Fix (8cc0f11): 34 hud_clock steps after the first tick. The seconds change on
  MAME's ticks (2:58 at 24, 2:57 at 53, 2:56 at 82; checked to 300).
- **V [K3l], the bike's take:** the motorcycle $05 waited for the street slot (release 1.0.0's one street slot; K2a/K2b
  lifted it for $2B, $01, $1D only); a thug held it for 87 ticks. Fix (d109934, this side only, xs_turn): a free crowd
  slot takes it at once. Now MAME's tick 251, camera 591, x 871.
- **V [K3l], energy out:** release 1.0.0's three lives (README, "Differences from the arcade"): kept, by design.
- **V [K3l], upstream:** the first tick, the clock and the landing are release 1.0.0's logic (robocop-arcade 74f9ac0:
  the same game.asm start, time_init and sa_one): 8cc0f11 touches only msx/shots.asm and msx/game.asm. The bike's wait is
  upstream's own cap (one street slot): not a fault there.
- **V [K3l], the next difference:** the courses are equal to tick 311 (were 215). At 310 the bike touches him (MAME:
  -6 energy, state 4 at 311); the port's state 4 comes at 313 (x 784 against 785 at 312). Not fixed.
- **I [K3l]:** the V9990 renderer skips hidden objects (os_one, en_hid) and the bike sets en_hid (bikevdp draws it on
  the V9958): it would not be drawn on the V9990 (K3k's pictures; not looked at).
- **V [K3l], checks:** no course is unchanged against main (every round's start changed); trram gtB (35 steps) against
  gtC (34): the same logic over the 2,333 ticks with the same keys; no key from the reset for 90 s on the GT: 2,366
  ticks, IM 2, SP CFC1h; `make rom TAG=12` and `make test` (187, OK, 16 skipped).

### K3k: map 1's pictures against the arcade, the user's list; test ROM 12 (2026-12-01)

Sources added by K3k: **[K3k]** build/archive/k3k/k3k.md; the runs SP/v9k/k3k_g (gtC: the gate's m1 keys, the course
of K3j's MAME run b, bursts at ticks 0-13, 169-177, 367-393; gtI/stI no key 90/60 s; gtL the long course 115 s; gtX
a CHEAT=1 INVULN=1 lab of test 12 to ED-209's fight); previews build/v9k/previews_k3k (index.png: MAME | V9990).
- **V [K3k], the enemies' bullets were drawn by their direction as if it were a kind:** obj_bullets took eb_tab's +1
  (the direction 0-15, msx/bullets.asm) as the V9958's kind: 9 of 16 directions showed another picture, 9-13 none, the
  spark (+12) the bullet, the grenade's frames 16-19 two wrong and two missing. Fixed: the arcade's own pictures by
  direction (task_14 $73A2: $3893E by type, then proj_dirs' picture +$12 and flips +$14/+$15): types 0-2 $169 across,
  $168 the slopes, $16A down; type 5 (ED-209's shells) $6A8 across and the shallow slope, $6A6, $6A7, $6A5 down; the
  spark $167 (but type 6); the grenade by +1 - 16.
- **V [K3k], weapon 1's shots** (the three-way gun, map 1's pickup) are cells $150-$154 by direction (shot_frames
  $1583E[1]), mirrored X on the left half, Y on the lower (MAME: $151 X, $153 Y); the port drew the pistol's. Fixed
  (records by direction, the shot's code 16-31). Not seen in a run (no course picks the gun up).
- **V [K3k], his punch's spark:** punch_spark_at ($5BBA, from obj_step4 $5570 and solid_punch $1A618) puts it at his
  fist's box's centre 12 px further on his side (x +- 31, y - 45 or crouched - 34); player_spark ($19260, his task)
  shows $167 palette 4 for 4 ticks. MAME (same keys): the punch at 170, the spark 171-174; the port the same 4
  pictures with the course's one-tick lead, at the same place (previews_k3k/6_punch_spark.png). V9K only (the MSX2
  edition keeps the user's "no hit sparks" of 2026-11-14).
- **V [K3k], the police car** ($19: 12 cells of palette 5, the light $4DA/$4DB/$4DC/$4DB of palette 4) drawn as a prop
  at (295, 479) while on screen, its light by an_phase; class 2 ((c) leaves it out first).
- **V [K3k], the renderer's RAM:** the new pictures' keys (2,582) passed the key map's room (OVL0 2A00h): OVL0 2A40h,
  OV_MAX 72 (map 1's scenes are all (c)).
- **I [K3k], left:** the enemies' bullets' muzzle flash ($389CE by type: $16C across, $16B slopes, $16D down; 2 ticks at
  the first place; not types 5-6; MAME 367-368); his shots' hit spark (shot_spark $1146A, frame 4 $167, 2-3 ticks:
  the port frees the shot at once, a logic change); the bike not seen in the port's pictures at 367-393 (it comes at
  338, K3l), its crash and the grenades not reached on the same keys.
- **V [K3k], checks:** v9check 0 faults (gtC 86 dumps, gtI 2, stI 1, gtL 94 of 95: d087.0 caught no frame, the round's
  restart; gtX 121); IM 2, SP CFABh-CFBFh at each run's end; a picture a tick (gtL: 30 ticks and 30 pictures a
  second at 20-22 s); `make rom TAG=12`, `make test` (187, OK, 16 skipped).

### K3r: map 1's crowds and bullets at the arcade's counts; the turbo R's message by V9_TESTID (2026-12-01)

Sources added by K3r: **[K3r]** build/archive/k3r/k3r.md; runs SP/v9k/k3r_g (go.tcl, seq.tcl: trA-trC gtQ's course by
tools/gate/tr.tcl play mode, 2,700 ticks, his energy held, against MAME's SP/v9k/k3p_mame/q with SP/v9k/k3r_w/cmpr.py,
K3p's cmpq.py with the crowd's two runs; trS, trS2 the RAM surveys on K3q's ROM; vU, vI, vIst the checks); REA (Ghidra)
on obj_07 $8C0A, the handler table $4806 and the drawers' table $5FFC.
- **V [K3r], the bullets (V9K):** EB_N 20, the arcade's table (proj_spawn $6FB2). eb_tab stays at E480h and runs to
  E5BFh, over the V9958's sprite tables (msx/swfar.asm SW_IA E500h, SW_IB E540h, PL E580h, bcnt's page), which this
  edition never runs: msx/frame.asm picture returns before robo_sprites, and the survey trS (K3q's ROM, gtQ's course,
  every read and write by the game's code after the first tick) found none in E500h-E5EFh. Map 5's bombs DBM_S0-S1
  follow eb_tab (E5C0h-E5DFh); E5F0h-E5FFh (the split's state, CUR_R5 to SW_PASS) is live and untouched. EB_NV (6)
  sizes what stays the V9958 path's (pv_slot and PV_N, sat_buf, msx/bud_far.asm, swfar.asm, pvdp.asm) and the flames'
  FF_AGE with pj_fire's slots (maps 5-7 keep six flames: left for their steps); in the MSX2 edition EB_NV is EB_N.
  tools/ramlint.py lists the overlaps in ALLOW with that reason; map 4's FC_HD (msx/far24.asm, the V9958's cells) is
  among them: map 4's V9990 step must give it RAM of its own.
- **V [K3r], map 1's crowd slots (V9K):** XS_N1 12 (6 before), in two runs: XS_B1 CC00h-CCF5h (XS_NA 6, as before) and
  XS_BB 0004h-00F9h, page 0's RAM: the renderer's mapper segment V9_SEG (8) below its code (V9R_AT 0100h). Street
  types at once: 13 (the street slot and 12). msx/enemies.asm eu_xs, xs_adv (msx/bike2.asm's walk) and the renderer's
  obj_slots go from the first run's last slot to XS_BB; xs_clrb clears the second run at sprites_init.
- **V [K3r], why page 0 is safe:** page 0 shows segment 8 from game_init's end to the next restart (msx/game.asm: restart
  puts the BIOS back first). The play calls no BIOS routine (grep: INITXT, CHPUT, RSLREG, ENASLT, CHGCPU only at the
  start, in the guard and in the labs; GTSTCK and GTTRIG unused), runs IM 2 from page 3 (IM2_TAB CD00h, ISR_RAM), and
  the V9990's stubs (frame.asm picture, v9_vecst, v9b_isr, v9b_boot) save and give back A8h, so page 0 stays on that
  RAM; the renderer never uses 0000h-00FFh (its code from 0100h, its RAM from 2000h). xs_clrb switches page 0 with the
  interrupts off (IM 1 would take 0038h from that RAM before isr_install). Checked by watchpoints over trC, vU, vI and
  vIst: the game's code never touched 0004h-00F9h with page 0 on the BIOS after the set-up, and never read page 0
  outside the second run while it showed the RAM (the hits were the BIOS's own boot reads, cpu_detect's MSXVER,
  hc_page's CGTABL, RDPRIM's, and v9b_boot's V9_MARK, which wants the RAM).
- **V [K3r], refuted plan:** segment 8's 2C10h-2F7Fh first held the tables (trA): msx/v9k/v9ovf.asm's OVL0, OBJT, OBJB,
  OBJI and HYS (K4c, K4d) live there; the bullets took junk at tick 3 and the machine crashed (SP FFFBh). The survey
  trS2 then found no free page-3 run of 410 bytes or more on map 1 (the tile cache D100h-D5FFh is written in play).
- **V [K3r], the same keys (trB, trC: ROM 730b3d9a...):** RoboCop equal to tick 647 (K3q 562): the shot of tick 555
  is fired, 8 bullets live at 563 (MAME 7-8), his loss at 563 as MAME's. Every object equal to tick 236 (K3q 197): at
  198 eight street thugs, as MAME's. From 237 MAME's $07 has no port object; without it, equal to tick 311. At 312 the
  bike's explosion is the port's own (its $0E 8 px up, K3q) and a thug at x 891 moves a tick early (MAME 887; left).
  RoboCop at 648: x 1,206 against 1,203 in a jump (left). On the course: at most 9 street types at once (8 of the 12
  crowd slots), 9 bullets (tick 975); MAME's 12 street types at 877 come after the courses part (port 9).
- **V [K3r], item 2, MAME's $07 (REA):** obj_07 ($8C0A; the handler table $4806 + 4 x type) moves nothing and fires
  nothing: every 16 ticks (+$1B from $10) it turns +$12 between pictures 1 and 2 and sets +$29 (its picture changed).
  Its drawer is $8C32 (the table $5FFC + 4 x type; no Ghidra function there, not read). The sym's "a gunman in a
  window" is not borne out (I: a still, two-picture prop at (824, 304)). The port has none because map 1's record 12
  is a type neither the fixed code nor map 1's bank plays (docs/V9990_CROWDS.md row 4). Not fixed: its pictures for
  the V9990 and a slot (left).
- **V [K3r], item 3, the top crate:** on trB, cr_st goes from 3 to 2 at tick 531 (close_any 527-530): the top crate
  breaks the tick MAME's does. Left: MAME's explosion is an object $0E at (1232, 455) for 531-541, the port's crate
  break has none in its slots (its own picture; not compared). **I:** K3q's vC replayed gtQ's keys by time (m1L),
  where RoboCop is not on MAME's course.
- **V [K3r], item 6:** msx/v9k/v9boot.asm's message takes the number from V9_TESTID (moved to msx/equ.inc, still 14):
  "ROBOCOP V9K TEST14" (the ROM's bytes), "ROBOCOP V9K" with V9_TESTID 0.
- **V [K3r], checks (ROM 730b3d9a...):** v9check 0 faults (vU 130 dumps, coherence 0; vI 3; vIst 3); v9_ovf 0,
  v9_ovmax 0, v9_miss 0 (no line over 16); no key 92 s: 2,427 ticks, IM 2, SP CFBFh (GT) and CFBDh (ST); 29.97 ticks a
  second (30-91 s) on the GT and the ST; gtQ's course on the GT 29.96 a second, 29.97 at the crowds (540-600, 840-900),
  its worst 30 ticks 28.76 at 2,217 (K3q's ROM 28.79 there: not this step's); `make rom`, `make rom TAG=14`, `make
  test` (187, OK, 16 skipped); the fixed code 16,069 (315 free). Not rerun: the police car's pixel check. Left: the
  pictures of item 5 and their pairs (MAME's crates 528-540 are in SP/v9k/k3p_mame/qs/snap; the port's trD took 0
  of its 4 tick dumps).

### K3q: map 1 on the same keys toward the round's end: three shared-logic fixes, two caps found (2026-12-01)

Sources added by K3q: **[K3q]** build/archive/k3q/k3q.md; the port replaying K3p's gtQ record (tools/gate/tr.tcl play
mode, its first 2,700 ticks, his energy held at 40 at each tk_go: SP/v9k/k3q_g, runs trf1-trf3) against MAME on the
same keys (SP/v9k/k3p_mame/q, POKE energy) with K3p's cmpq.py (the car $19 left out); REA (Ghidra) on task_19 $473C,
obj_run_c $59CA, obj_after $76AE, obj_step6 $4DAA, t02_map1 $952A. Previews: build/v9k/previews_k3q (8 pairs,
index.png; MAME left, the V9990 right).
- **V [K3q], obj_run_c ($59CA):** task_19 runs it instead of the handler while +$32 is not 0 (K3p's I refuted: it never
  runs the handler). From above 0 (subi.l #$20000, bcc) reaching 0 keeps +$0A, only a borrow past 0 clears both, and
  obj_after ($76AE) moves the object by +$0A in that tick; from below 0 (addi.l #$20000, bvc) no overflow ever comes, so
  the clear at $59DA never runs: the speed is kept, and past 0 the next tick's step from above clears both.
- **V [K3q], obj_step6 ($4DAA):** a dying object at step 1 (+$18) of a type of $4F5C ($01, $03, $09, $0F, $1D, $2B) in the
  air (+$2C) returns at once: its first pose held, no tick counted, +$0A kept; else +$0A cleared on the ground only, then
  the count. MAME: the first punched thug's frame 6 (tick 1) from tick 29 to his landing at 51, bounce ticks too; frame 7
  at 52-57, frame 8 at 58-74, gone at 75.
- **V [K3q], tick 35 fixed (shared, 0655e1d):** en_death cleared en_vx every tick and x_dh gave it back only in ticks the
  handler runs, so in the tick the bounce ended it moved 0; x_dh also held the second pose and the bounce ticks counted
  (his body gone 5 ticks early, tick 70). Now en_slow is obj_run_c, en_death keeps en_vx in the air and holds the first
  pose of $4F5C's types, x_dh only gives the speed back: every object equal to tick 197.
- **V [K3q], tick 403 fixed (shared, 4ca3238):** t02_map1 ($952A) sets $FFB3CA bit 0 at the tick's end once cam x >= $34F
  with $FFB3C6 bit 7 set (MAME line 403: sc 01, RoboCop and the objects moved in that tick); sg1 asked it after the tick's
  camera_apply, a tick early. Now frame.asm gun_ask at tk_go's end, whatever his state: the draw spans 403-438 in both.
- **V [K3q], tick 460 fixed (shared, d9d7abd):** MAME's gunman of record 19 (variant 2, x 1,087, 3 px right of the view) is
  up at once and his fire count ($1E) runs from his spawn (his shot at 446); sp_turn's F8b rule (a gunman within 16 px
  right of the view rises) made him rise for 8 ticks, his shot at 454. The rule now applies only when the camera has
  moved since his record came into view: RoboCop equal to tick 562.
- **V [K3q], tick 198 (objects), not fixed:** MAME spawns records 10 and 11 in one tick and shows 8 thugs $2B at once; the
  port's street thugs have sprite slot 0 and map 1's 6 crowd slots (CC00h-CCF5h), 7, so record 11 waits in the queue. On
  gtQ's course MAME shows at most 8 $2B, 11 street thugs ($2B, $01; tick 877) and 6 gunmen (686) at once. tools/ramlint.py
  --free 1:41 finds only CFD3h-CFFFh on map 1: more crowd slots need RAM (a K2-like step).
- **V [K3q], tick 563 (RoboCop), not fixed:** EB_N is 6 (eb_tab E480h, 16 bytes each, bcnt at E500h), the arcade's table 20;
  MAME holds 7-8 bullets at 555-563 (12 at most on the course). The shot of tick 555 (from 1199, 378, down) finds the six
  full, the port's next comes at 559, and MAME's hit at 563 does not happen. **I:** EB_N 8 would end at E500h if
  E4E0h-E4FFh is free (not checked).
- **V [K3q], not compared:** MAME's $07 (obj_07, record 12) at (824, 304) from tick 237 has no object in the port's slots; the
  bike $05 is the port's own representation (tick 312: its wheels $0E 8 px apart in y). Not looked at.
- **V [K3q], item 3:** the crates' explosion, ticks 528-540 (RoboCop equal there; run vC: gtQ's time keys, energy held, a
  burst of 40 frames from 28.55 s): MAME's top crate ($0B) breaks at 531 and its explosion $0E (1232, 455) shows 531-541;
  the port's crate does not break on those ticks: left (cause not looked at). The grenades (MAME 727), ED-209's bullets
  (1,064 on) and explosion (2,540-2,597) and a spent shot's last picture come after the courses part: left.
- **V [K3q], checks (ROM a5eec22c...):** v9check 0 faults (vU 130 dumps, vI 3; coherence 0: no blinking); at most 13
  sprites a line (v9_ovmax 0, ov_pics 0); the police car's 727 grey pixels from tick 5 on (0 at tick 0, the black start);
  no key 92 s: 2,427 ticks, IM 2, SP CFBFh; 29.97 ticks a second (30-91 s); `make rom`, `make rom TAG=14`, `make test`
  (187, OK, 16 skipped); the fixed code 15,993 (391 free); V9_TESTID 14.
- **I [K3q], robocop-arcade (the same shared code):** its same-logic refs would part on every course with a killed thug or
  thrower (the first pose held to the landing, the body gone later), a bounce's end (its step; a thug bounced left keeps
  his walk), map 1's gun draw (a tick later) and map 1's window gunmen just right of the view (up at once): its refs
  are to be recorded again, with its own checks.
### K3p: map 1's police car in layer A, the fourth cell blob, the same keys to the end of map 1, the round's black start (2026-12-01)

Sources added by K3p: **[K3p]** build/archive/k3p/k3p.md; tools/v9k/v9car.py; the runs SP/v9k/k3p_g (vU0 main 8ac44a1 and
vU1, vU2 k3p: the gate's m1 keys, a burst of 130 frames over ticks 0-64; vI1, vI2 no key 92 s; tr gtP (m1 then K3o's walk
right shooting, 7,068 ticks) and gtQ (the same with his energy held at 40 at each tk_go, 8,436 ticks); vE gtQ's course
with bursts at its events); MAME on the port's records (SP/v9k/k3p_mame u, p, q with POKE energy, qs snapshots);
SP/v9k/k3p_w (carcheck.py, cmpq.py). Previews: build/v9k/previews_k3p (24 pairs, index.png; MAME left, the V9990 right).
- **V [K3p], the user's report (the car vanishes while the first three thugs are punched down beside it):** reproduced on
  main 8ac44a1: the crowds' rule (c) left the car (13 sprites, class 2) out of 18 of the 130 pictures (ticks ~55-63, the
  renderer's ov_pics 0 -> 9). A second fault on main: since K3o the cells are 1,569 (four blobs of 512) but the ROM and
  the renderer's table held three: cells 1,536-1,568, the car's among them, were read from another bank (garbage pixels).
- **V [K3p], the fourth blob (V9K, a5d7eaa):** V9C4 in the ROM (Makefile), cblob 4 entries at 3CA0h (VARS9+34's 3 bytes
  ran into v9_wait), mkv9game removes stale blobs.
- **V [K3p], the car in layer A (V9K, a5d7eaa; the plan's means 1, "of the same kind" as (b)):** the car never moves, so
  tools/v9k/v9car.py draws frame 1's body and its roof light over the scenery's tiles at the sprites' place (world x 256-335,
  lines 140-187 of the window), 37 new patterns, and the light's four phases as 16 patterns (941-956) whose 2 x 2 names
  the blank writes (car_vbl); obj_car draws no sprite. Its colours: all 15 entries of layer A's bank show at its cameras,
  but entries 7 and 15 are unused by the scenery on lines 120-191 at every camera that shows it: a raster swap at line
  120 (V9_CAR_IL, after MID; the LOW swap at 192 rewrites entries 3-15) gives them its two main greys (8, 8, 8) and
  (4, 4, 4), exact; black is entry 1; the rest go to their nearest entry: over its pixels mean dE 0.91, p95 4.1, 1.7 %
  over 15, 1.3 % lightness moved over 20 (its highlights (23, 23, 23) and (27, 27, 27) -> (15, 16, 16); the light's dark
  red (12, 1, 1) -> (12, 5, 0); preview 0_car_colours_sprites_vs_layerA.png). No sprite of it is left, so no character
  gives way to it. On the user's scene (vU1, vU2): the car in all 130 pictures (its grey pixels 727 in each), the band on,
  0 car sprites, at most 14 sprites a line, ov_pics 0; v9check 0 faults (130 + 134 dumps; it knows the light's patterns).
- **V [K3p], the same keys to the end of map 1 (item 1):** MAME driven by the port's record (the keys a tick) equals the
  port: RoboCop (x, y, state, energy) on ticks 1-402; every object (type, x, y; the car excepted, the renderer's) on
  ticks 1-34. K3o's "equal to 311" compared RoboCop and the bike only. Without help both lose all his energy at tick 405
  and MAME's logic ticks stop there (I: the game over, no coin); with his energy held on both sides, MAME's round ends at tick 2,599 (ED-209 destroyed).
- **V [K3p], the first divergence, not fixed (budget):** tick 35, the second thug punched up and back (sprite slot 0,
  block E225h): his push (block +25: 8, 6, 4, 2, 0 by 2 a tick) gives x steps +6, +4, +2 in both; at the tick it reaches 0
  the port moves 0, MAME moves its flight's vx (+3, MAME's object +$0A); from then on 3 px behind. **V:** the thug is
  dying (en_dead 1) and block +24-25 is en_bounce (8.8); msx/enemies.asm et0 runs en_slow instead of the type's handler
  (en_ai, whose en_fall moves the flight +3) while the bounce is not 0 at the tick's start, so on the tick it reaches 0
  nothing moves it. **I:** the arcade's obj_run_c goes on to the handler in the tick the bounce ends (not read in REA:
  budget). Shared logic (robocop-arcade has the same code); not fixed: a change there moves every map's bounces and must
  be checked on the gate's courses. RoboCop's first difference, tick 403 (he stops at x 984, MAME 986), was not looked
  at (I: a consequence).
- **V [K3p], the round's start (item 3, V9K, 2943d53):** MAME on the port's keys shows black at the round's ticks 0 and 1
  and the street from tick 2; the V9990 showed the bare street about 2.3 s before its first picture (T13). Now the
  display stays off with a black backdrop (R#15 17: bank 1's entry 1; bank 0's entry 0, the backdrop, is a grey) until
  the blank that shows the first picture (vU2: 9.5 and 10.5 s black, R#8 02h).
- **V [K3p], T13's green figure and orange-brown thugs:** the green figure is RoboCop's own hit flash (energy lost),
  green in MAME too at the same ticks (pairs 0_after_t33, t40); the knocked-back thugs' orange-brown matches MAME's
  (0_after_t40, t50).
- **I [K3p], item 2 on gtQ's course (the courses parted at 35/403):** pairs of the same kind of event, not the same
  moment: the crates' explosion (MAME 531-535: no port explosion at those ticks), the grenade (thrown MAME 727, port
  733), ED-209's bullets (1064, 1132): not compared tick by tick. ED-209's explosion (MAME 2,540-2,597) has no port
  picture (its course never destroys it). The spent shot's last picture: not done.
- **V [K3p], checks (final ROM dce84965...):** v9check 0 faults (vU2 134, vI2 3); no line over 16 (v9_ovmax 0, at most 14
  a line; the long course vE, 158 dumps to tick 1,196 with the crowds' (c) at work: 0 faults, at most 16 a line; its dump
  at 8.5 s caught no frame); no key 92 s: 2,427 ticks, IM 2, SP CFBDh; the pace 29.95 pictures and ticks a second (vU2, 20-29 s);
  `make rom`, `make test` (187, OK, 16 skipped); the fixed code 16,381 (unchanged); V9_TESTID 13.

### K3o: map 1's list, part three: the bullets' angles in pictures, the grenades, the bike, the flashes (2026-12-01)

Sources added by K3o: **[K3o]** build/archive/k3o/k3o.md; REA on obj_step4 $54F2, obj_step5 $560E, punch_ok $4CF6,
touch_self_loss $4D24, obj_05 $85C6, obj_05_act5 $8A20, obj_after $76AE, solid_pickup $1A450; MAME o (the port's record
gtO's keys a tick, snapshots 250-335), lv (v9cap's course, snapshots at the bullets, the grenade, the explosions); the
port's runs SP/v9k/k3o_g (tr gtO; vH, vH2, vB, vB2, vL, vI, vI2). Previews: build/v9k/previews_k3o (40 pairs, index.png).
- **V [K3o], the same keys a tick:** the gate's m1 keys are timed in seconds; on main they reach the port 2 ticks later
  than on K3l's ROM (the record's first R at 94, MAME c's at 92). MAME driven by the port's own record (gtO's keys a tick)
  is equal to it on ticks 1-311 (RoboCop x, y, state, energy; the bike x, y, energy), 1-409 but the dying bike's type.
- **V [K3o], the bike's touch damage:** as the arcade's. On the same keys a tick MAME's bike also goes 6 -> 1 at 267 (his
  punch 4 and its touch 1 in one tick: punch_ok[$05] = 1, obj_05 sets +$27 7, REA) and dies at its second touch, 312, in
  both. K3m's "rides on" compared the port with MAME's c course, whose keys came 2 ticks earlier. No fix needed there.
- **V [K3o], its landing tick (shared logic, fixed a0e1cd4):** obj_after's wall probe ($7A5C's word 42, a line over the
  new y) meets the street when the move takes the falling bike below it: x kept (MAME 278: 663 as at 277); the port moved
  8 px, its second touch 2 ticks late. Now the probe in FAR7 (msx/bike2.asm x_bk_land, through RAM3's f7_call): the courses
  equal to 311. Upstream has the same code (msx/bike.asm b5a, msx/obj01.asm o1_wall's map-1 return): it has it too (I).
  Maps 2-7's bike (bike2.asm, o1_wall after en_fall) may share it (not looked at).
- **V [K3o], the bike's three explosions (V9K, fixed):** the second in a free crowd slot of map 1 at the first's third
  tick, this slot going on as the third at the first's end with the wheels: +0, +2, +11 ticks (MAME 265, 267, 276; the
  wheels 276), RAM log vB/vB2 bk_log.txt; no free crowd slot: one at a time. x_ex_ai's body moved to FAR7 (x_ex7) on the
  V9990 build.
- **V [K3o], his hit's flash (V9K, fixed):** player_put_frame draws him in palette 15 while $FFB25C; MAME on the same keys
  shows it in the 8 pictures after the loss's (313-320 for 312; 268-275 for 267). The converter makes his compositions
  and bodies in palette 15 (ENTAB V9_ROBOG, V9_BODYG; 410 keys: 2,659 -> 3,069), obj_robo draws them while the last
  picture's r_hurt was not 0: the port's pictures green at 313-320 (V, green pixels counted on both sides).
  KEYMAP grew: OVL0 2A70h -> 2C10h, OV_MAX 70 -> 36 (map 1 uses no override; maps 2-7's (b) props will want room back).
- **V [K3o], the bullets in pictures:** the gunmen's 0, 8, 2, 6, 4 and ED-209's 5 at their first picture (the muzzle
  flash) and two ticks on, beside MAME's; ED-209's 6 beside its mirror 2, its 7 ($6A8) not fired in the port's course
  (I: by construction). Different courses: the same kind of event, not the same moment.
- **I [K3o], the grenades:** the port's first grenade (vL, its burst of 35 pictures) beside MAME's 781-846: thrown, flying;
  not compared tick by tick (no same-keys course reaches the thrower).
- **V [K3o], map 1's weapons (REA):** solid_pickup gives weapon 1 for solid 0, 2 for 1, 3 for 5 (30, 30, 15 rounds);
  map 1's crates drop solid 0 once (x 1232) and nothing else; MAME's 9,000 ticks: weapons 0 (8,361 ticks) and 1 (640) only.
- **Left [K3o]:** the crates', the boom's and ED-209's explosions not paired; the spent shot's last picture (budget).
- **V [K3o], checks (final ROM f4b250a5...):** v9check 0 faults (vH2 200, vB2 110, vI2 3; the earlier ROM's vH 131,
  vB 80, vL 453, vI 3), no line over 16 (ovmax 0); no key 90 s: 2,368 ticks, IM 2, SP CFADh; `make rom`, `make test`
  (187, OK, 16 skipped). The fixed code 16,381 of 16,384 (unchanged); RAM3 holds f7_call and two stubs.

### K3n: map 1's shots and bullets against MAME (2026-12-01)

Sources added by K3n: **[K3n]** build/archive/k3n/k3n.md; previews build/v9k/previews_k3n.

#### 2. His shots (V, same keys, tick by tick)
- Found: the port freed his shots at camera + 264 (the arcade's shot_offscreen keeps them to camera + 304) and map 1
  skipped the ground test: weapon 1 fired again at tick 28 (MAME 40); the fan's down-right shot flew through the street.
- Fixed (shared logic, upstream the same lines): map 1's bounds (camera, camera + 304] on both axes; the $81 test on
  map 1. Now equal (cell, flips, place) on 555 of 567 ticks (weapon 1) and 565 of 567 (pistol), every pose. The 14 left
  are one picture: the arcade draws a spent shot in the tick it is spent; the port frees it first (left: a picture).
- The muzzle flash: his composition's frames, the same in the pairs.

#### 3. His shots' hit spark (V)
MAME: $167, palette 4, one tick, two ticks after the tick a shot is spent, at its place (hits and the street; not 2-3
ticks). Fixed (this edition only, msx/enemies.asm sk_put through the punch's spark): C3h on the street, CBh after a
hit (one step on: the port tests a hit before the move). Pairs at ticks 19-21 (w1_spark_*, w0_spark_*).

#### 4. The enemies' bullets
MAME's 9,000 ticks of map 1 (make v9cap) give every angle the arcade fires there:

| enemy | direction | MAME's cell (tracks) | step a tick | port's cell | flash (MAME = port) |
|---|---|---|---|---|---|
| gunmen (types 1-2) | 0 right | $169 (11) | (4, 0) | $169 | $16C, 2 ticks |
| gunmen | 8 left | $169 X (4) | (-4, 0) | $169 X | $16C X |
| gunmen | 2 right-down | $168 (6) | (3, 4) | $168 | $16B |
| gunmen | 6 left-down | $168 X (665) | (-3, 4) | $168 X | $16B X |
| gunmen | 4 down | $16A (167) | (0, 6) | $16A | $16D |
| ED-209 (type 5) | 7 | $6A8 X (247) | (-4, 2) | $6A8 X | none |
| ED-209 | 6 | $6A6 X (99) | (-3, 4) | $6A6 X | none |
| ED-209 | 5 | $6A7 X (2) | (-2, 5) | $6A7 X | none |
| ED-209 | 1-3 (facing right) | not fired in MAME's play | | $6A8, $6A6, $6A7 | none |

- The cells: the port's records come from the same tables (task_14 $3893E, proj_dirs $70D2); K3n drops their Y flip
  (FUN_74BA flips X only: +$15 mirrors the offset). V by construction; in a picture only the left one (pairs 366-374).
- The flash: **fixed** (this edition): $389CE's cells, the bullet's X flip, at the first place, its first two ticks, types
  1-2 (not ED-209's). V against MAME's counts; not yet seen in a V9990 picture.
- The first place: **fixed** (shared logic, upstream the same order): the arcade's bullet is one step past its flash in its
  first picture (task_17 moves it after the objects' task); the port moved it a tick later. eb_fire now moves it once.
- The path: eb_vel from $70D2 x 22, MAME's steps above (I: equal by construction; not compared tick by tick).

#### Checks (V)
v9check 491 dumps, 0 faults (vw1 158, vw0 158, vI 3, vC 31, vL 141), no line over 16, no miss. No key from the reset
for 90 s (vI): IM 2, SP CFBDh (every run CFA7h-CFBFh). The pace: 2,366 pictures in 4,874 frames, 29.1 a second. `make
rom`, `make test` (187, OK, 16 skipped). The fixed code is 16,381 of 16,384 bytes.

#### Left (I)
The spent shot's last picture; the bullets' flash and angles 2, 4, 6 and ED-209's in a V9990 picture (vL's dumps
every 0.5 s were not searched); maps 2-7's shot bounds; the bullets' and the ground test's other maps.

### D1: the start-up as robust as release 1.0.1's (2026-12-01)

Sources: **[D1]** build/archive/d1/d1.md; tools/v9k/startup.tcl and startup.py (tools/gate/README.md, "The V9990 edition's
start-up"). Release 1.0.1 of the MSX2 edition fixed two start-up faults that this edition shares (docs/M1F500.md,
docs/M2MFR.md): a disk ROM that the BIOS starts before the game, and the MegaFlashROM SCC+ SD's OPFXSD 1.18.
- **V [D1], the fixed code's room:** 16,381 -> 15,960 bytes, 424 free (a TAG=201 build: 16,031, 353 free; `make rom TAG=n`
  fits again). Nothing moved to a far bank: six routines return at once in this edition (`if V9K / ret`), and their MSX2
  bodies, assembled but never run, now sit in the conditional's `else`: tk_more 29 bytes, sw_arm 28, tc_load 129, vram_at
  17, vram_ati 23, en_prep 225 (451 in all; upstream's fixes took 28, this edition's hook block 2). What the edition runs
  is unchanged: no new far call, nothing new run from the ROM on the R800 (the fixed code still runs from its RAM copy,
  turbor.asm code_to_ram). tools/renderlint.py takes en_prep's `if V9K / ret / else` beside `/ endif`.
- **V [D1], upstream's fixes (cherry-picked with -x: 31a495e, 1aabf0d, b1deb10, 7305ae3, d5f7a9b):** init writes the four
  bank registers (5000h, 7000h at once; 9000h, B000h after page2_rom): the DDX 3.0's RAM search writes 711Ch, and here
  code_to_ram would otherwise copy bank 0 as the fixed code's second half. The guard's tag at bank 254's 1FF0h (tools/mkrom.py
  GUARD_BANK). rg_fresh_go keeps this edition's MACHINE+EXT (`ext`, the ROM in slot 1); upstream's disk-first form is now
  `+@EXT` (`exta EXT`, the ROM in slot 2), and queue.tcl's GT_DISK reads Gradiente_Expert20+@DDX_3.0.
- **V [D1], this edition's init needs more hooks than upstream's:** msx/v9k/v9boot.asm v9b_boot calls INITXT and CHPUT after
  restart has zeroed page 3's RAM (the V9958's message at power-on), where a ROM started first keeps its work area; upstream's
  note ("INITXT and CHPUT run before the wipe") does not hold here. init makes every hook from H.KEYI to H.KYEA RET
  (FD9Ah-FDD5h, 12 hooks, one LDIR). The hooks the BIOS entered after init on the FS-A1GT and FS-A1ST (startup.tcl's
  breakpoints, every set-up): H.KEYI and H.TIMI 145 (idle) or 149 (played) times (the front's IM 1 phases, game_init before
  isr_install), H.CHPU 108 and H.INIP once (v9b_boot's message), H.KEYC and H.KYEA twice in the played runs (the key scan
  in a short IM 1 phase about 48 s in). From isr_install on, the V9990's IM 2 set-up calls no BIOS hook.
- **V [D1], bank 254:** main's ROM keeps nothing in banks 252-254 (all FFh) and only the tag in bank 255. Now bank 254 holds
  the tag alone and bank 255 is empty: OPFXSD 1.18's missing bank holds nothing the game reads.
- **V [D1], the turbo R's set-up d:** tools/gate/v9k.tcl GT_V9D, Panasonic_FS-A1GT+gfx9000+moonsound+@DDX_3.0; startup.tcl
  runs it beside the slot expander, the MegaFlashROM SCC+ SD and the plain set-up.
- **V [D1], the runs** (openMSX 22, MSX-AI's overlay mode; fresh machines, random RAM and V9990 VRAM, the gfx9000 and the
  moonsound; idle 90 s, played 75 s with the shooting walk; OK = IM 2, SP in CFxxh and the V9990's frames moving, and the
  played runs in map 1 from init + 20 s):

  | Set-up | Machine | Main 8ac44a1 (release 1.0.0's start-up) | D1 idle | D1 played |
  |---|---|---|---|---|
  | a: DDX 3.0 in slot 1, ROM in slot 2 | FS-A1GT | **frozen**: IM 1, SP EEABh, the V9990's display off, V9_VBL stuck; the CPU in the DDX's ROM (slot 1 in page 1) | OK, init 9.13 s | OK |
  | b: slot expander in slot 1, DDX 3.0 in 1-0, ROM in 1-1 | FS-A1GT | not run | OK, init 9.14 s | OK |
  | c: MegaFlashROM SCC+ SD, flashed by its ROM disk's OPFXSD 1.18 (tag found in the flash at 211FF0h) | FS-A1GT | not run | OK, init 4.96 s | OK |
  | p: the ROM alone in slot 1 | FS-A1GT | not run | OK, init 4.91 s | OK |
  | a | FS-A1ST | not run | - | OK |

  The five V9990 pictures at init + 60 s (the played runs) show map 1 in play: RoboCop facing two thugs, the HUD (TIME 2:50,
  POWER), the same scene on every set-up.
- **V [D1], the logic:** trram, main's ROM (f4b250a5...) recorded and D1's (408ce124...) replayed on map 1's gate course
  (FS-A1GT+gfx9000, 130 s): PASS, 3,509 ticks, no unmasked byte differs (masked: pal_base's address, the renderer's queue).
  `make rom`, `make test` (187, OK, 16 skipped).
- **V [D1]:** the DDX 3.0 delays the game's init by 4.216 s on the FS-A1GT (GT_V9D_DT; upstream's GT_DT_D 4.239 s on the
  Expert).
- **Left [D1]:** a disk ROM that also searches page 2 (init sets 9000h and B000h too: not met in openMSX); Nextor-based
  interfaces started first; the guard's message on a 1 MiB device (unchanged code).

### K3s: the user's three findings in test ROM 14: his shots, the grenade's explosion, ED-209's flash (2026-12-01)

Sources added by K3s: **[K3s]** build/archive/k3s/k3s.md; REA on draw_2c $BEA0, obj_draw $7ABA, obj_draw_at $7C4E; the
runs SP/v9k/k3s_g (go.tcl: a line a logic tick and a picture, dense dumps while he fires, while a grenade or the explosion
is on, while ED-209 is on): R14 test ROM 14 (d24c2e4d) and K1 the K3s ROM on one course (the gate's m1 keys to 30 s, a pose
cycle 30-46 s, the walk right shooting to 130 s, his energy held at 40 a tick), L1 and L0 K3n's shots lab on the K3s ROM
(the same keys as MAME's w1 and w0), I1 no key 92 s; MAME's snapshots of K3n's labs and K3p's qs (no new MAME run).
Previews: build/v9k/previews_k3s (index.png; MAME left, the V9990 right).
- **V [K3s], his shots were never drawn (item 10):** msx/v9k/v9r.asm obj_shots read sh_tab, the V9958's sprite rows that
  rs_shots builds inside robo_sprites, and this edition's picture (msx/frame.asm, `if V9K`) never runs robo_sprites: on
  test ROM 14 the rows were 0 in all 3,487 pictures of R14, so each picture recorded three shot sprites (kind 0, ENTAB 985)
  at the window's corner (ax16 8, ay16 7) and none of his shots (1,052 pictures had shots in the logic). K3n's "shots in
  pictures" were its logic records; its V9990 pictures held only the muzzle flash (his composition's).
- **V [K3s], fixed (V9K, 724aeef):** obj_shots reads shots (code, x, y) as the bullets are read: anchor on (x, y), the
  picture by shot_kind3 (weapon 1's by the code 16-31, as before), none when more than a cell off the window (the arcade
  keeps a shot to camera + 304). L1 and L0 against MAME's w1 and w0 at the same ticks: the three-way shots and the pistol's
  at each pose (standing, crouched, up, up-right, left, up-left, jumping, walking) in MAME's places (previews 1a, 1b, 1d);
  K1 against R14 in normal play: the shots drawn where test ROM 14 drew none (1c). sh_tab's old y formula (VIEW_Y added,
  not taken) would have put them 34 lines low: anchor's is the bullets' and RoboCop's.
- **V [K3s], no explosion of msx/boom.asm showed (item 11):** obj_boom gave anchor the box's page line (VBM_YB less
  V9_BM_DY, 0-255) as the world's y (camyw is 292 on map 1): every such explosion (the crates', and the grenade's before
  ED-209 comes, bm_reqc) was drawn 256 lines above the window. R14: bm_on 2 with bm_f 1-6 at ticks 999-1006 (the grenade
  that touched him at 998) and at the crates' (532-545, 600-610), nothing on the screen.
- **V [K3s], fixed (V9K, ab4dc8a):** the page line + 256. K1: the grenade's explosion at 998-1005 (its white flash, then
  the red balls darkening, as MAME's 759-765 on K3p's qs course), the crates' at 941-951 and 967 on (preview 2, 2b). The
  grenade's throw, flight and roll were drawn already (V9_GR_BASE's four frames, K3k). **I:** its depth (under RoboCop:
  obj_boom comes after obj_robo) not checked against the arcade's lists; the two courses differ (the same kind of moment).
- **V [K3s], ED-209's flash, the arcade's rule (item 12, REA):** draw_2c draws the body with obj_draw and the gun and the
  smoke with obj_draw_at; both put every piece in palette 15 while the object's +$2B is not 0 (else +$13, or the piece's
  own when it is 15). A hit sets +$2B to 2 (FUN_4BA2): two ticks a hit. MAME t1064 on K3p's qs: ED-209 green. The port's
  logic keeps the counter (msx/ed209.asm ex_fl: ed_damage 2, ed_fight one less a tick; ed_init zeroes EDO, so no
  power-on byte reaches it: T14's fault cannot come back through it).
- **V [K3s], why the V9990 shows none, left (budget and room):** obj_ed draws ED-209 from V9_ED_BASE, V9_EDG_BASE and
  V9_SM_BASE only; the converter makes no palette-15 picture of ED-209 (K3o made RoboCop's: ROBOG, BODYG). The fix is
  K3o's way: ED-209's body, gun and smoke records in palette 15 (mkv9game.py) and obj_ed taking them while ex_fl. Its cost:
  about 478 more keys (ED-209's group holds 478: I, the same pieces in palette 15) and their cells (about 61 KB, a fifth
  cell blob and a cblob entry); KEYMAP has 15 bytes before OVL0 (V9_NKEY 3,069 at 2000h, OVL0 2C10h) and OV_MAX 0 would
  free only 432: room the RAM plan (K3r) must give first. A palette swap cannot stand in: in ED-209's pictures bank 3 also
  holds the window gunmen's and the thugs' colours (K1's sprite tables, pE01199-pE01318).
- **V [K3s], checks (the K3s ROM, 210ea2f8...):** v9check 0 faults (K1 413 dumps, L1 276, L0 273, I1); no line over 16
  (ovf 0, ovmax 0) and no miss in K1, L1, L0; hy_ntog 0 (no object came back and left again within 25 pictures: no
  blinking), (c) at work in K1 (ov_pics 184, 12 leaves); the police car: its layer-A patterns in every dump that shows it
  (v9check's tiles, 0 bad), no car sprite; I1 (no key from the reset, 92 s): IM 2, SP CFBDh, 2,427 ticks; the pace: L1 and
  L0 599 pictures in 20.0 s of play (29.9 a second); `make rom`, `make rom TAG=14` (code 16,064: 320 bytes free) and `make test` (187 tests, OK (skipped=16)) pass. The fixed code 15,993 of 16,384 (unchanged: K3s
  changed only FAR31's renderer). V9_TESTID 14.

### K3t: map 1's police car with every colour of the arcade's; the traffic light's blink (2026-12-01)

Sources: **[K3t]** build/archive/k3t/k3t.md; tools/v9k/v9car.py; runs SP/v9k/k3t_g (vC the user's scene, vI no key 92 s,
vL the long course m1L with his energy held, dumps every 0.25 s from 100 s); MAME SP/v9k/k3t_mame (lt, lt2: taps on the
palette RAM and both tile RAMs); SP/v9k/k3t_w (ways.py, carrun.py). Previews: build/v9k/previews_k3t (0_index_car.png).
- **V [K3t], the reference:** the arcade's car drawn from its cells in MAME's palette (draw order as the list) equals
  MAME's snapshot at tick 2 (camera 256) pixel for pixel; 21 colours (20 in 5 bits) over its 4 light phases, 7,976 px.
- **V [K3t], the ways against it (mean dE, max, px over dE 5):** K3p (main) 4.15, 52.4, 2,482; (a1) 8 merges of the
  band's scenery colours 0.79, 39.1, 94, but 35 % of the band's scenery pixels move (mean dE 14.7); (a2) 6 bands of 8
  lines 1.53, 54.9, 623 (6 swaps a picture); (b) layer B, 15 fitted 0.66, 23.3, 78; (c) each pixel in the layer whose
  bank holds its colour 0.59, 30.6, 6 (two colours, 6 px, to their nearest). Layer A is opaque over the whole window at
  the car's cameras (256-400) and on lines 120-191; the back's columns 32-47 are never seen on the car's lines.
- **V [K3t], (c) implemented (baf6a37):** bank 0's 15 entries (the swap at V9_CAR_IL, from SWRAM; the blank puts
  1-3 back), layer A's black and entries 7, 15; layer B's x scroll = layer A's + 8 while the window shows the car
  (obj_car), the body in the back's columns 33-42 (76 layer-B patterns), the light's names in both layers by phase.
  vC: the car in every street picture (1,993 of 1,994 px exact), 13 sprites a line at most, v9_ovmax 0, v9check 0 (130);
  vI: 2,427 ticks, IM 2, 29.97 pictures a second; renderer +1 byte.
- **V [K3t], the traffic light:** no palette or tile write after the round's load (MAME taps, ticks 3-700). The red is
  object $07 (obj_07 $8C0A): +$12 1<->2 every 16 ticks (+$1B), frame 1 cell $8B (palette 4, flipped) at (829, 289),
  frame 2 none; spawn $DC48 at the trigger (815, 304): MAME's walk tick 253 (camera 560), lit 269-284, 301-316, ...
  The port had no $07. Fixed (af86ca4): its bright core (16 of 32 px, all on the light's black) is layer A's entry 7
  (free on the top band's lines map-wide), black or red (25) by the blank's last run, obj_lmp writing the red byte;
  the light's foot (16 px of entry 7, lines 32-39) takes entry 10 (4, 6, 7). vL: v9check 0 picture faults (one dump
  caught no frame), lit by (t + 3) & 16 in 23 of 24 dumps (one a picture late at a boundary).
- **I [K3t], the lamp's phase:** the round's tick's, equal to MAME's when the lamp spawns at tick 253 modulo 32 (its
  walk); vL spawned it at tick 142, 15 ticks off the arcade's rule. The exact rule (a tick kept at its trigger) needs
  about 17 bytes: the renderer has 4 left (main had 36 before REMAP2's alignment; code end 1DDCh).

### K10a: the front and the round's opening on the V9990 (2026-12-01)

Sources added by K10a: **[K10a]** build/archive/k10a/k10a.md; the runs SP/v9k/k10a_g (r1 idle 182 s and release 1.0.0's ROM
on the same FS-A1GT, m1; r2 the attract's timelines of both; r5, r6 (moonsound), r9 the flow; r7 (moonsound) play and
v9check; r8 the FS-A1ST); MAME's frames 776-930 of a start (tools/mamestart.lua, the coin at 200, the start at 260).
Previews: build/v9k/previews_k10a (index.png; MAME left, the V9990 right; the last pair release 1.0.0's title against
the V9990's).
- **V [K10a], the front (059c208, 5afa586):** msx/far3.asm and msx/far15.asm keep release 1.0.0's logic; each V9938 port
  access is a macro (msx/v9k/fvmac.inc; the V9K 0 build's bytes unchanged) calling the front's layer (msx/v9k/v9front.asm,
  FAR32, copied to C700h at every restart: MAPRAM's part only the play uses). The V9990 in B1, 4 bits a pixel, 256 wide:
  the V9938's VRAM address is the V9990's byte address (two pixels a byte, the left one high, as openMSX's BP4), so every
  byte lands on the same pixels; HMMV/LMMV as LMMV, HMMM/LMMM/YMMM as LMMM, HMMC as LMMC, the logical operations as truth
  tables; the page and R#23 as SCAY rolled by 256 lines; the palette's 3 bits as 5 (0, 4, 9, 13, 18, 22, 27, 31); BL as
  R#8's DISP. The front's clock is the V9990's frame (fisr_rom's exit: vbl_count, the page, the queued palette); the
  V9958's keeps the sound. The V9958 keeps the boot's message (TEXT1: R#0 00h/10h, R#1 70h in every run).
- **V [K10a], pixel-exact:** the title on the V9990 (run 1, 40 s) and release 1.0.0's V9958 page on the same machine (m1,
  35 s): 212 of 212 lines equal, the palettes equal after the conversion; every static screen of the attract matched one
  of release 1.0.0's (212/212); the moving ones partly (different moments of the cycle).
- **V [K10a], the stills back in the ROM:** TITLE, STORY, BPP, BPD, FILM1, FILM2 (no longer `@` stubs): banks 123-143 (21:
  TITLE 123-127, STORY 128-129, BPP 130, BPD 131, FILM1 132-135, FILM2 136-143); FAR32 (bank 61) and FAR33 (bank 62)
  were free; the blobs after them moved (MUS 128 -> 144, V9H 168 -> 192, S7 223 -> 246).
- **V [K10a], the flow (r5, r6, r9; FS-A1GT with and without the moonsound; r8 the FS-A1ST):** power-on, the attract, a
  start in BEST PLAYERS (14 s) and one at the title, the story, round 1's opening, play, a game over (forced in r5, r6,
  r9: lives 1, energy 0; r7's walk lost its lives at 63.5 s), the front's attract again (restart's mode 0), a start at
  the title, round 1's opening again. Map 1's end still starts round 1 again (mode 2, msx/rsclr_far.asm). IM 2 and SP
  CFxxh in the front and in play; no key for 182 s on the GT (r1): the attract cycling, IM 2, SP CFC3h.
- **V [K10a], a short press missed:** a 0.2 s press during BEST PLAYERS' closing (fx_close, about 0.9 s that read no
  input) does not start the game, as in release 1.0.0 (the same code); a longer one does.
- **V [K10a], the attract's cycle:** 37.36 s on the V9990 against release 1.0.0's 37.50 s on the same machine (r2,
  FR_R2 polled every 20 ms over 200 s: the title -3.6 frames, BEST PLAYERS -5, the film -5, the logo +3.5 a cycle).
  **I:** the R6b load constants or the waits' clock; not looked into (budget).
- **V [K10a], the round's opening against MAME (MAME's frames 776-930; r6, r7):** PLAYER 1 READY? at the arcade's places
  in layout A's window (rows at the window's lines 75 and 91: the arcade's 103 and 119 less 28; x 96 and 104) and
  colours ((34, 195, 90) and its edge (0, 123, 34), 5 bits (4, 24, 11) and (0, 15, 4)); the shutter as MAME's: every
  other line from the arcade's centre (its lines 119 and 120: the window's 91 and 92) out, 4 a side the first frame, 2
  each after, 60 a side (29 frames), a frame, the lines between (29): the shown lines equal to MAME's frames 861, 862,
  863, 864, 865, 866 and 882 (0 lines differ), the other sampled pairs within 1-5 lines (MAME sampled every 2-4 frames);
  59 frames as MAME's 861-919. Release 1.0.0's 212-line shutter (centre 105.5, 53 frames) stays the MSX2 edition's.
- **V [K10a], how:** the first tick's picture is uploaded with V9_HOLD (msx/v9k/v9r.asm: the display stays off), then
  composed from the V9990's P1 state (msx/v9k/v9comp.asm, FAR33, run from RAM segment 9 at page 0 with the interrupts
  off: V9990PxConverter.cc's P1 rules: layer B with its pixel 0 the backdrop, layer A's non-zero pixels, the first 16
  sprites of a line in table order with the disabled ones counted, behind layer A by bit 5) into a B-mode bitmap (BP6:
  the same 64 entries, so the raster swaps keep its colours) at physical 8000h/48000h; READY? drawn into the shown bitmap
  (physical 10000h/50000h) with the V9990's interrupts off (entries 62-63 meanwhile, put back); the shutter copies lines
  (LMMM) in the V9990's blank; then P1 with the same picture. The composite against v9990screen.py's P1 render of the same
  VRAM and palette: 0 pixels differ.
- **V [K10a], the timing:** READY? 73 frames, black 9, $30 and the clock running, 2, the shutter 59, the tune 3 later
  (release 1.0.0's x_st_open). Tick 1 now runs before READY? with t_run 1 (release 1.0.0's order: x_st_open's t_run,
  then tk_go) and its picture after it (robo_frames_comp: r_comp one tick earlier than before). **I:** no logic change at
  tick 2 (no bullet yet); trram not run (budget).
- **V [K10a], the extra black:** the compose takes 1.66-1.76 s (V9_HOLD set to B mode, r6-r9) before READY?, after the
  set-up's own black; the arcade shows READY? right after the riot text. Left: faster composing.
- **V [K10a], checks (final ROM 49f78007...):** `make rom`, `make rom TAG=15` (code 16,165), `make test` (187, OK, 16
  skipped; banklint 0 hits; renderlint PASS: tools/renderlint.py counts fvmac's macros as VDP touches); the fixed code
  16,094 (290 free); the pace 599 ticks in 20.000 s (29.95 a second, r7); v9check 18 dumps (a 12-dump burst among them),
  0 with faults (r7). V9_TESTID 15.
- **Left [K10a]:** GAME OVER's screen and the record (the name entry) after a game over (x_flow_go still restarts at
  once); the attract's 7-9 frames a cycle; the compose's time; the real-hardware review of the layer (palette writes in
  the blank and register runs with the interrupts off follow the datasheet; P#0 streams with no wait are unverified).

### K3v: the renderer's room, map 1's traffic light as the user chose (K3u's (c)), ED-209's green flash (2026-12-01)

Sources: **[K3v]** build/archive/k3v/k3v.md; tools/v9k/v9light.py (rewritten for way (c)); runs SP/v9k/k3v_g (go.tcl: vL the
long course m1L with his energy held, dumps 100-170 s every 0.25 s and to 300 s every 2 s, a dump 0.04 s after each of
ED-209's hits; vC the car scene; vI, vIst no key); SP/v9k/k3v_w (an2.py, an3.py: the back's rows; ana.py). Previews:
build/v9k/previews_k3v (MAME left, the V9990 right: ED-209 hit and between hits).
- **V [K3v], room (0571f90, 5670093):** the HUD's code (hud_build, hud_sprites and theirs, 949 bytes) and v9_round's clears
  (about 100) run from FAR30 (msx/v9k/v9hud.asm, included by msx/v9k/v9boot.asm; v9_pic calls v9h_hud through fx_far at
  FAR_AT+12; v9b_isr calls v9b_rclr before v9_round); they reach put_raw, mul16 and cell_vram through the renderer's jump
  table (010Fh-0115h); the RAM map is msx/v9k/v9ram.inc. OVL0-OVL1 and HSAT moved below REMAP2 (1BB0h-1DFFh), HYS, OBJB,
  OBJT, OBJI to 2F00h-30FFh: KEYMAP may run to 2EFFh (3,836 keys; 3,069 before K3v, 3,625 after ED-209's flash). The code
  ends near 1B06h at the head (about 170 bytes before OVL0; 0 before). FAR30 3,035 of 8,192 bytes. The fixed code unchanged
  (16,152). VRAM: the back's patterns 40000h-45FFFh (the light's 486 from 273).
- **V [K3v], the light, way (c) (8df27f0):** as K3u's row 4: K3u's greedy colours; layer A's 13, 10 (lines 0-54) and 7, 14,
  15 (36-54); the back's bank 0 1, 3 (lines 0-30, the blank's; MID puts them back) and 6, 7, 8 (36-43; K3u's 1, 3, 4: no
  back pixel shows 6-8 on lines 28-63 at cameras 545-847, an3.py, while 1 and 3 show from lines 44 and 46); runs counted in
  by lt_cnt in the blank of the picture that shows the light (camxw 545-847); restore at V9_IL_LT (55). The back's part is a
  block of its ring (rows 36-41, 9 columns) written each picture by lt_vbl at the light's x in the back (800 + cam_x/4 -
  cam_x), 8 phases of 54 patterns: no scroll split. The back's rows 36-41 are sky over x 341-647 (asserted). Conversion
  against the arcade's light: mean dE 2.59, max 19.8, 110 of 943 over dE 5 (K3u's (c): 2.58, 19.8, 109).
- **V [K3v], a fault left:** the block's edge columns are light patterns (sky only), so each column the block leaves keeps a
  sky-only light pattern where the stream has its sky (pattern 0): pixel-identical (all 66 left in vL's ring are entry 2
  only) but v9check's tiles flag them (257 of 362 vL dumps, 6-162 names). Fix: lt_vbl writes the back's own sky name (0) at
  the block's edges and for the leaving block (the ninth phase dropped).
- **I [K3v], the light in openMSX against MAME: not measured.** vL's dumps at 100-170 s came after the camera had passed the
  light (ED-209 by tick 1,000, 65 s); ana.py's MAME crop matching failed. Next: dumps at cameras 545-847, lightrun.py.
- **V [K3v], ED-209's flash (49ea703):** its 16 body, 6 gun and 8 smoke records in palette 15 (V9_EDFL 1,550, laid out as
  V9_ED_BASE..V9_SM_BASE+8), obj_ed adds edfo while ex_fl (ED_FL, tc_slot+19). +556 keys, +278 cells (the fourth blob 5
  banks; the ROM's last free bank is 253). vL: 16 hits (ticks 1,000-1,947); one dump (tick 1,649) shows it green (2,932
  green pixels against 288 in the others; the 0.04 s delay mostly missed the 2 ticks). Power-on: ed_init zeroes EDO.
- **Checks:** `make rom`, `make rom TAG=16`, `make test` (187, OK, 16 skipped) pass; ovf 0, ovmax 0, miss 0, hy_ntog 0 in
  every dump (vL 362, vC 130); vL's end: SP CFABh, IM 2. **Not done:** the idle runs (vI's end event never came, as K3u's vL;
  vIst cut short) and so the 29/s pace on the GT and the ST; vC ended at once (ticks 1): v9check not run on it. V9_TESTID 16.

### K10b: START at the arcade's pace, the border black in play, GAME OVER and the name entry (2026-12-01)

Sources: **[K10b]** build/archive/k10b/k10b.md; runs SP/v9k/k10bw (m1: the phase timer, B0 before and B1 after; m2: GAME OVER;
m3: A the FS-A1GT + gfx9000 + moonsound, START from the attract at 75 s; S the FS-A1ST; N the GT without the moonsound;
I idle 90 s; m4/m5: idle at 54-66 s); MAME's start.txt (build/archive/k10a's: the start at 260). Marks: V verified, I inference.
- **V [K10b], main a88fece did not build:** RH2's capped fv_wait and F16's black entry 0 together put msx/v9k/v9front.asm 5
  bytes past FV_LEN (fv_9c across CB00h). c0ec8b6: F16's write keeps R#14 = 0 from fv_rg's run (6 bytes less; fv_end CAFFh).
- **V [K10b], the arcade's START (MAME):** the start at frame 260, the story's tune $32 at 271, READY? at 777, $30 at 859: the
  arcade shows its intro story (about 9.0 s) before READY?; it does not open at once. The port's story keeps release 1.0.0's
  holds (the user's 2026-11-18 order: 45 frames a scene, the riot's cursor 96: 3.07 s more than the arcade's).
- **V [K10b], the phases (GT, seed 41, START at 10 s from the title; m1 B0 -> B1):** START to the story's first picture 0.98 ->
  0.55 s (the plain build's load wait gone on the V9990: the arcade's 28 frames, 0.49 s); the story 11.70 s both; the story's
  end to READY? 2.14 -> 0.55 s (v9_init 0.31, the set-up 0.14, the first tick and its upload 0.07, the compose 1.59 -> during
  READY?, READY? drawn 0.03); START to READY? 14.82 -> 12.79 s (A from the attract 12.83); START to play 17.25 -> 15.77 s.
- **V [K10b], the compose during READY? (f1d1df1):** msx/v9k/v9comp.asm reads P1's data in B mode (the CPU's address A is
  the byte (A & 1) x 40000h + A / 2: vc_radr moves the bank to A0, every other byte read), takes R#15 and R#17-R#25 from
  v9b_open (vo_cinit passes them), writes C as B mode's own lines, a line a call (vo_cline: the interrupts on between); the
  composite against the P1 render (k10bcmp.py, B1's dump as P1 came back): 0 of 54,272 pixels differ. READY? stays till the
  compose ends: 1.76 s (the arcade's 73 frames: 1.27 s).
- **V [K10b], the border (f1ff4ac):** layer B's entry 0 (the backdrop, R#15 0 in play) black, its 15 others fitted beside it
  (tools/v9k/v9layers.py: 27 colours, mean dE 1.58, was 1.55; max 9.0, was 11.2; no colour lost); no raster swap writes
  entry 0 (the HUD's take 1-15, the car's bank 0's 1-15, the lights' layer A's 7). bcheck.py on 39 dumps of A, S, N, I (play,
  READY?, GAME OVER, the front): 0 border lines not black.
- **V [K10b], GAME OVER and the name entry (88f4e5e):** x_flow_go on a game over: msx/v9k/v9boot.asm v9b_over (his last
  picture 2 s with the continue's tune, the shutter's sound, black, GAME OVER on black 4 s in B mode), then bt_over (bt_restart
  keeps the V9958's message as fx_restart_m): A and S (800,000 set at x_flow_go) the name entry at rank 1, then the attract; N
  (300) the attract. Release 1.0.0's closing shutter is left out (it would need the compose with the swaps stopped).
- **V [K10b], checks (final ROM c26ccbea...):** three lives lost in A, S, N (his energy 0 every 3 s); IM 2 in all 2,500 play
  polls of each; the pace 300 ticks in 10.0 s; v9check 18 dumps, 0 with faults (tiles, swaps, store); idle 90 s: IM 2 from
  11 s (IM 1 in the boot), SP CFA9h-CFC7h; `make rom`, `make rom TAG=16` (7e83b465...), `make test` (187, OK, 16 skipped).
- **V [K10b], found, not fixed:** idle, seed 9: at 60.0 s the attract shows B1's page 2 (SCAY 512: the film's raw data or the
  power-on VRAM) for under 0.25 s between BEST PLAYERS' closing and PRIME DIRECTIVES; the same on B0 (without K10b's items);
  test ROM 16's 1-s samples missed or lacked it. **I:** FR_R2 at page 2 for a frame at that change.
- **Left [K10b]:** a faster compositor (READY? to 73 frames); the 0.55 s black (v9_init and the set-up write P1's VRAM, which
  the story's B1 addresses cannot reach); the closing shutter before GAME OVER; the attract's cycle (item 5, not looked into);
  page 2's flash in the attract.

### M17 (2026-12-01): K3v merged and finished, the checks K3v skipped, test ROM 17

Sources: **[M17]** build/archive/m17/m17.md; runs SP/v9k/m17_g (m17_L.tcl: L, map 1's long course as K3v's vL, every
picture's edfo logged; m17_go.tcl: G, I2, I3, S, N as T16's; m17_go2.tcl: G2, the game over; m17_go3.tcl: B, bursts while
firing); SP/m17w (m17an.py, m17light.py). Previews: build/v9k/previews_m17.
- **V [M17], the merges:** K3v's msx/v9k/v9ram.inc takes F16's V9_STEND; msx/v9k/v9boot.asm included v9k.inc twice (F16's
  and K3v's: 344 duplicate equates), K3v's dropped. FAR30's FAR_AT+12 was taken by K3v (v9h_hud) and K10b (v9b_over):
  v9h_hud moved to FAR_AT+15. The front's overflow of a88fece: K10b's fix kept.
- **V [M17], the light's leftover names (f822ddb):** lt_vbl writes the back's sky name 0 at the block's edge columns and,
  once, for the block the light leaves; the ninth block of sky patterns dropped (432 patterns). Run L, 582 dumps: tiles_bad
  0 in all (K3v: 257 of 362 with faults); swap_px 0; ovf, ovmax, miss, hy_ntog 0.
- **V [M17], K10b's black entry 0 and the light:** tools/v9k/v9light.py's guards (bank 0's 1, 3 and 6-8 unused by the back
  on the light's lines at its cameras) hold on K10b's refitted bank; no swap writes entry 0.
- **V [M17], the light against MAME (L, cameras 600-776, 22 dumps):** the lamp lit at ticks 165-171, 195-203, 225-238,
  262-267 and dark between (16-tick phases); the body and the lamp as K3u's row 4 beside MAME's t412/t414
  (2_traffic_light_vs_mame_x3.png). The HUD's top group (layout A) covers part of the light at some cameras.
- **I [M17]:** the per-dump dE against MAME's light (6.9 and 7.2 in the clearest dumps, up to 32 elsewhere) counts the
  HUD's digits and the sprites over it; not separated.
- **V [M17], ED-209's flash against MAME:** MAME (K3p's qs trace, 16 hits): +$2B is 1 for exactly one tick a hit (never 2
  at the trace's point). Test ROM 17 (L, 65 hits): one green picture for 52, two for 13 (one picture longer than the
  arcade). At each fight's start 16-21 pictures are built with ED_FL nonzero and no hit, while ED-209 is not drawn (no
  green pixels in those pictures, checked at 56.8-57.4 s before the main merge).
- **I [M17]:** the two-picture hits are those whose ed_damage comes after ed_fight's decrement in the tick (msx/ed209.asm);
  a renderer-side rule (green only when ED_FL rose since the last picture) would give the arcade's one tick.
- **V [M17], the pace:** S (FS-A1ST) and N (FS-A1GT) identical, 29.87-29.96 pictures and ticks a second over the first 16 s
  of play (29.9-30.0 by the 1-s samples); L (GT, 300 s): 28.6-30.1 a 10-s window, median 29.0; the V9990's frames 59.92 a
  second.
- **V [M17], idle 90 s with no key:** I2 (GT + moonsound) and I3 (ST): the front runs (17 distinct pictures of 18), SP in
  CFxxh, IM 2 at the end; no play reached.
- **V [M17], the play check (G, G2, on the GT + moonsound):** START to play 15.87 s; the energy's 0 at play + 16.5, 30.7 and
  42.7 s; GAME OVER shown, then BEST PLAYERS 6.9 s after the last; IM 2 in every play poll, SP CFA1-CFCD; v9check 0 faults
  in G's, S's and N's play dumps (store_bad 0). L: store_bad only in the opening's pictures and the round's first 0.4 s
  (27.2-30.4 s, and at its two restarts), 0 after; the picture at 30.4 s shows no garbage.
- **I [M17], RoboCop's shots:** none caught in flight (B: bursts of 12 frames at play + 4.1 and 6.5 s): a sprite (pattern 69,
  palette 2) at his gun for the 2 firing ticks a press; the impact sparks are drawn on the thugs he hits. MAME's trace: the
  player's shot state lasts 3 ticks a press (84 of 100 presses). Whether the arcade shows a shot in flight: open, to be
  compared picture by picture.

### K3w (2026-12-01): the grenade a target, the new life's blink, his lives in the HUD, ED-209's flash, his shots in flight; test ROM 18

Sources: **[K3w]** build/archive/k3w/k3w.md; REA (Ghidra) on obj_1e $A626, obj_step4 $54F2, obj_step5 $560E; MAME
SP/v9k/k3w_mame P and S (K3p's q keys to ticks 788 and 865, then a punch at the falling grenade, crouched fire); runs
SP/v9k/k3w_g (lab.tcl G1, G2: grenades held in his shot's path or his fist; lab2.tcl A1, lab3.tcl A2: the K3w ROM's labs, the
blink, the HUD, ED-209's edlog, his shots; k3w_go.tcl: M17's battery on test ROM 18). Previews: build/v9k/previews_k3w.
- **V [K3w], the arcade's grenade:** obj_1e sets +$27 3 on its first tick, 7 once it rolls (its own end after 18 ticks of
  roll, no points); obj_step4 punches an object with +$27 & 0Bh, punch_ok and his aim not 0 (in his fist and not
  punching: $FFB3C6 |= 4, his attack punches); obj_step5 touches with +$27 bit 1 (in flight too). MAME: P, his punch at
  tick 793 destroys the falling grenade at (1438, 429), 11 px ahead and 51 up (+100, $0E); S, a crouched shot destroys
  the dropped grenade (th_dead, (1656, 447) at 872) at 875 (+100).
- **V [K3w], the port's logic is the arcade's (release 1.0.0's, no shared fault):** msx/m1far.asm gr_hit, from
  msx/thrower.asm x_gr_tick in eb_update's loop over all EB_N 20 bullets: a grenade held 24 px ahead of his shot is shot
  (gr_pay's caller B966h, +100); held in his fist, his attack punches it (B985h, +100); held at MAME's P place (+12, -56)
  it is punched (A1 tick 594). Not EB_N 20 (the hit test is the grenade's own, slots 0 and 3 in the labs), not a crowd
  slot (a grenade is a bullet).
- **V [K3w], the cause, this edition's (a7e21c7, V9K):** msx/v9k/v9r.asm obj_bullets anchored the grenade's records (the
  arcade's $1E pictures from the object's place) at the bullet's place, the object's y - 7: it showed 7 px above the box
  his shots and fist meet. Now at y + 7. **I:** the MSX2 edition draws it with its lowest row on the object's y
  (msx/gren.asm), so it does not have this fault (its code read, not run).
- **V [K3w], the new life (ce41652, V9K):** sd_life's r_invul (128 ticks) and its no loss, no knock-back run on this
  edition (shared); obj_robo now draws nothing on odd v9_npic while r_invul (his body, gun flash and hit flash together),
  as msx/robosprites.asm rs_hd on spr_set's parity. A1: after each life lost, he shows in every other picture (previews 2).
- **V [K3w], his lives (c391b42, V9K):** row 3's 1UP gives way to GL_TOP_LIFE (tools/msxhud.py LIFE_ICON in the top
  group's colours: white (28, 28, 28), the jaw (25, 21, 11), the visor black, the corners clear) and the lives beyond this
  one in the HUD's digits; msx/game.asm v9hsig holds lives. A1: 2 at the start, 1 after one life, 0 on the last; the test
  number stays on row 2 (previews 3).
- **V [K3w], ED-209's flash (953d85d, V9K):** green only while ED_FL is 2, the hit's own tick (ed_damage comes after
  ed_fight's decrement). A1: 22 hits, one green picture each (M17: 13 of 65 had two). The MSX2 edition flashes while
  ex_fl is not 0 (ed_want's ex_nfl): two ticks a hit, the same difference from the arcade (not changed there).
- **V [K3w], his shots in flight:** A2 (the gate's m1 keys): the shot of tick 367 flies 14 ticks (x 1063 to 1231); burst
  pictures 16-28 show it each picture at its height, moving with it (previews 5). **I:** the frames' ticks are taken from
  the time; the streak sits about two ticks ahead of that estimate.
- **V [K3w], checks (test ROM 18, d838551a...):** v9check 0 faults in G2's, S's and N's play dumps; G2's game-over
  dumps have store_bad 224 (entries 256-258), as M17's test 17 G2 (GAME OVER's B mode, not K3w's); the counters of all 231
  dumps: ovf 0, ovmax 0, miss 0; S and N 29.93 ticks and 30.00 pictures a second (play + 1 to 16 s); I2 and I3 idle 90 s:
  the front runs, IM 2, SP CFBBh and CFB3h; G2 to GAME OVER and the front (6.9 s after the last life), IM 2 in all 1,287
  play polls; `make rom` (code 16,187), `make rom TAG=18` (16,258), `make test` (187, OK, 16 skipped). The renderer's
  code +26 bytes (its last label 1B34h, OVL0 1BB0h). V9_TESTID 18 (bd30911).

### TM1 (2026-12-02): the V9990's and the OPL4's set-up as a reference game that runs on real hardware does it; test ROM 20
The reference: a turbo R + V9990 + OPL4 game that runs on real hardware (another author's work in progress), read in
openMSX's debugger (its disassembler at I/O watchpoints, FS-A1GT + gfx9000 + moonsound); REA has no Z80 back end.
Report: build/archive/tm1/tm1.md (git-ignored). Nothing of the reference is in this repository.
- **V [the reference]:** it finds the V9990 by VRAM: R#0-R#2 0, 55h and AAh to P#0, R#3-R#5 0, two P#0 reads
  compared (on the Z80, its accesses 3.35 us apart). It reads no register back anywhere: its scroll registers go out by
  OTIR from a RAM copy, its P#3 is only written. It resets the chip (P#7 2 then 0, P#F 0) and writes its registers
  (P#4 then P#3, one by one) twice: on the Z80 at power-on and again on the R800 later, with no wait after the reset
  either time; its VRAM, palette and register runs on the R800 are as fast as ours (1.4-2.2 us a byte, OTIR). IM 1:
  P#5 read, P#6 read, each flag (CE, VI, HI) cleared by writing its bit to P#6; R#9 written with the interrupts off.
- **V [the reference, OPL4]:** before every access it polls status (C4h) bits 1-0, BUSY and LD, with no deadline
  (only its detection has one: 65,536 polls); FM 105h = 02h then wave register 2's ID; a timer-2 measure (its FT2
  flag polled without a deadline); the wave RAM test by writing and reading back; the wave RAM's upload by OUTs to
  7Fh with no poll (2.5 us a byte); in play its FM writes are timed by the system timer (7 counts apart), no poll.
- **V [ours, before TM1]:** the detection read R#27 back; a restart's warm path read R#25 back; v9b_open (PLAYER 1
  READY?) read R#15, R#17-R#25 and palette entries 62-63 back, then wrote R#17-R#20 and the entries from them: on a board
  that does not return registers that is a wrong scroll for the whole round. The rest matched: P#7 and P#F, R#6 05h,
  R#7 0, R#8 02h (512 KiB), the palette by R#14 0 and 192 bytes, the R800's set-up, the IRQ's acknowledge by P#6.
- **Changed [TM1]:** the detection by VRAM read-back, each access about 5 us apart (vb_gap); the warm path by
  msx/turbor.asm v9_cold (a byte of the fixed code: code_to_ram copies its 1 at every power-on and reset, v9b_boot
  clears it once the V9990 is set up); v9b_open takes R#15 from v9_r15 (VARS9+46, written with R#15 in v9_round and
  v9_irq), R#17-R#25 from rg_p1's values with nxreg's x scrolls, entries 62-63 from the head's palette (no swap run or
  scene colour reaches past entry 31: verified on build/v9k/game/v9h.bin). The OPL4's waits (fm_bz, okl_bz) test bits
  1-0 as the reference does (an OPL3's are 0); their deadlines stay. Kept: the R800 for the set-up (the reference's
  second set-up is the R800's too), our BUSY poll after each wave-RAM byte (slower than the reference, safer).
- **V [checks]:** make rom TAG=20 and make test (187 tests, OK); openMSX, fresh FS-A1GTs with random RAM: gfx9000 +
  moonsound, no key 90 s (the front; opl_on 16h); the same with the shooting walk: ticks 525 at 45 s and 1,139 at 74 s,
  a game over and the warm restart, the next round's interrupts at 84.8 s, the same ticks, registers, palette and
  pictures as test ROM 19 on the same seed and keys but the test number; gfx9000 alone, no key 30 s; no gfx9000: the
  refusal text.
- **I:** the remaining reads of the V9990 are VRAM (the detection, the compose), P#5 (the boot's 2 s wait, CE polls)
  and P#6; a board that fails those is not covered by the reference's evidence either.

### K4e (2026-12-02): the layer-B canvas for map 1's overflow checked; check (a) fails at the cross street, not built

Sources: **[K4e]** build/archive/k4e/k4e.md (the main checkout's); tools/v9k/k4e/ (check_a.py, check_a2.py, check_a3.py on
build/v9k/map1_A/layers.npz; vram_holes.py and leaves.py on the run; k4e_go.tcl, the run); the run spot1: `make rom` of main
cbd266f (2546e807...), a fresh FS-A1GT + gfx9000 + moonsound, seed 41, START at 10 s, the K-steps' walk from 26 s (right and
right+fire every 0.2 s, a jump every 25th), each leave of (c) logged at hy_leave with the sprite table and the objects, band
dumps at the first leaves. Previews: build/v9k/previews_k4e (the user's spot before; no after).
- **V [K4e], the user's spot:** play from about 41 s; (c)'s first leaves at 45.81 s (camera 458: an enemy, 7 entries, lines
  134-197, bank 3), 47.35 and 47.39 s (cameras 575-577: two enemies, 6 entries each, lines 124-187, bank 3), 48.82 and
  48.85 s (camera 621: an enemy of 7 entries, lines 134-197, bank 3, and one of 13, lines 140-202, banks 2 and 3); 3 returns
  by 49.5 s. Before (c) lines 172-187 carry 17-18 sprites: RoboCop and five or six enemies. Four of the five leaves are at
  the cross street's cameras.
- **V [K4e], (a) fails.** The converted map (layer A's indices on the window's lines, y scroll 292): layer A is transparent on
  lines 60-187 at cameras 513-1023 (the cross street under the traffic light, world x 768-1020: 192-381 pixels a line) and
  on lines 60-128 at cameras 1153-1536 (x 1153-1535; lines 124-128 at 1235-1502); layer B shows non-black pixels through
  every one of them (12 of bank 0's entries on lines 128-187). On VRAM (the run): at camera 621, 6,032 transparent pixels
  of layer A on lines 120-187, each over a non-black back pixel; at camera 458 none. A canvas in front of layer A (R#27 PRY
  2) with B's rows pointing at it would show the backdrop there instead of the skyline.
- **V [K4e], the cross street's colours in another bank** (the back's pixels seen through the gap, lines 124-187, cameras
  513-1023; CIE76 dE of the shown colours): sprite bank 2 mean 13.3 (20.5 % over 15), bank 3 20.2 (95 %), layer A's bank
  1 13.5 (26.8 %); every pixel over dE 5. On those lines layer A shows 14 of its bank's 15 entries, layer B 12 of 15.
- **V [K4e], (b) holds:** [PM] "When in P1 mode, layer "A" is selected at SX9=0 and layer "B" at SX9=1" (DX9 likewise) and
  "In P1 mode, writing is prohibited on the side not specified as the transfer destination. (Layer "A":R#46, Layer
  "B":R#47)"; [OM] V9990P1::addressOf takes x bit 9 as A18 and the write mask's byte by A18; v9lmmm's mask is FFFFh.
- **V [K4e], (c):** 4 of the 5 leaves use bank 3 only, 1 banks 2 and 3. **(d):** 2 of 5 top at line 124; with y scroll 292
  B's row 52 covers lines 124-131 (rows 52-62 show lines 124-211), and PRY's region starts at 128, so only their entries from
  line 128 down could go. **(e):** the car shows while camxw < 336 (obj_car: 295 + V9_CAR_X1), its colours in layer B's bank
  from line 120; no leave of the run under 336. **(f):** the line interrupts are 32, then 55 (the light, cameras 545-847),
  120 (the car) or 192: a canvas's write would be one more stop at 121-127 where neither shows. **(g):** not measured.
- **I [K4e]:** in P1 a line has two layer banks besides the sprites' 16; at the cross street both are full on the crowd's
  lines, so a 17th sprite there has no place in its own colours unless the back's colours (or the characters') give way.
  Where layer A is opaque from line 121 (RH2's drift of 1.5 lines included) to 211 and the car is gone, cameras 336-520 and
  1016-1152 (25 % of the course), the canvas as proposed stands.
- **I [K4e]:** the code's (c) takes out only the object and its id (ovf_pick's (c) path); "every later object over it" is
  (b)'s rule (opk_b), which a canvas under every sprite would need.

### K4f (2026-12-02): the crowd gate, the user's option 1, on map 1; (c) for props only; test ROM 21

Sources: **[K4f]** build/archive/k4f/k4f.md (the main checkout's); msx/v9k/v9gate.asm; tools/v9k/k4f/k4f_go.tcl (a run's
log: each hold at g_came, each picture with a line over 16 at sat_close's sc5 with the sprite table and the objects, (c)'s
leaves at hy_leave, a sample every 0.5 s) and k4f_log.py (its summary). Runs on fresh machines + gfx9000 + moonsound, random
power-on RAM, START at 10 s, the K-steps' walk from 26 s: spot4 (the product ROM of this commit, FS-A1GT, seed 41, the walk to
62 s, end 70 s, bursts of 3 dumps at 47.3-51 s and one at 48.86 s), long2 (the cheat lab CHEAT=1 INVULN=1 TAG=93 of this
commit, FS-A1GT, seed 45, the walk to 300 s: round 1 three times, ED-209's fight twice), idle2 (test ROM 21 itself, FS-A1GT,
seed 47, no key, 90 s); with the street's margin at 3: spot3 (FS-A1GT, seed 41), st1 (FS-A1ST, seed 43), long1 (the cheat
lab, 300 s). Previews: build/v9k/previews_k4f (1_user_spot_pair.png: K4e's before at camera 621, the same camera after).
- **V [K4f], where map 1's enemies come in:** every one through the spawner's queues (msx/enemies.asm: the spawner fills
  sp_q's queues, 0 the street's, 1 up high, 2 the field's; sp_turn, and xs_turn for the crowd slots, let spt_q pop a queue's
  head into a free slot; spt_rec, en_spawn). A street enemy is placed at its edge and walks in (spt_rec: moved by the camera's
  move since its record came into view); a gunman up high rises in the view. msx/ram2.asm x_q_exp drops a waiting enemy whose
  record went out of reach, never on a gated map (g_on). K4e's leaves (objects 4, 6, 7) were enemies of the crowd slots
  (CC00h + k x 29h) and the street slot (E225h); the runs' types on the crowd's lines: $2B, $01 and $05.
- **V [K4f], the gate** (FAR30's v9g_gate, asked by spt_q through g_hook): one decision a queue a tick (g_tick, g_ref); a head
  refused stays in its queue (not spawned: never seen, never acting) and is asked again the next tick. A line's count for the
  head's first picture (frame 1): LINECNT (the last picture as shown) less that picture's class-1 entries (OBJT, SATBUF), plus
  every live enemy's cells now (any x: one that came and has not walked in yet counts), the head's cells, each walker's room
  to die (g_feet: $2B, $01, $1D and the head, 4 a line on its feet's band less its lowest row's cells) and the motorcycle
  ahead (g_ahead: a $05 among the spawner's next 4 records within 768 pixels, never held). It comes when every line stays
  within 16 - G_MARGIN_W (6) for the street's queue, 16 - G_MARGIN (3) for the others.
- **V [K4f], determinism:** a decision reads the last picture, so tk_more (msx/frame.asm, v9g_more) draws the picture before
  any tick that may decide (a queue holds an enemy, or the spawner's next record is within the next tick's reach). spot3
  (FS-A1GT, seed 41) and st1 (FS-A1ST, seed 43), the same ROM and keys: the same 14 holds at the same times, cameras and waits;
  long1's first pass (the cheat lab) the same to 55.1 s.
- **V [K4f], never held:** $05 (the motorcycle and its rider), $03 and $04 (the hostage's taker and the hostage), map 2's van
  children (records 68 on, for map 2's step) (g_never). RoboCop, his shots, ED-209, the police car, the props, the crates'
  explosion and the boss's arrival never come through the queues.
- **V [K4f], the margin:** 2 and 4 (spot2) without g_feet and g_ahead: lines over 16 at the cross street (spot2: 17 pictures,
  most 19: the motorcycle, 4-5 a line, over the thugs; walkers dying together, 4 a line each). 3 with them: none in spot3 and
  st1, but long1 23 pictures (17-18): walkers closing in on RoboCop's line and dying there (three lying, two standing and
  RoboCop: 18), once at camera 1066, and ED-209 with its bullets and two walkers. The street's queue at 6 (this commit): spot4
  none; long2 12, all in ED-209's fight at camera 1536 (94.8 s, 181.5-181.6 s, 199.1-199.6 s; 17-18 on lines 141-175):
  ED-209 5-7, its bullets 2-6, RoboCop 1-3 and two walkers (2 + 2 standing, or 4 + 4 lying).
- **V [K4f], (c)** (ovf_pick skips class 1): characters taken out: spot4 0, long1 0, long2 0;
  props: spot4 0, long1 1, long2 0.
- **V [K4f], the holds** (ticks, 28.7 a second): spot4 15 (1-76, mean 27.3), 7 at the cross street (cameras 513-1023: 76, 1,
  1, 42, 40, 12, 43); long2 64 holds (waits 1-424 ticks, mean 49.7, median 38); (c) took out 0 props and 0 characters; the longest two, 420 and 424 ticks (14.6-14.8 s), are walkers held through ED-209's fight.
- **V [K4f], pace:** spot4 29.49 pictures and 29.53 ticks a second (46-70 s; test ROM 20: 29.3); spot3 28.9 and 29.0 (42-52
  s); st1 28.6 and 28.7.
- **V [K4f], pictures:** tools/v9k/v9check.py: spot4 13 dumps, 0 faults (8 coherent pairs); spot3 24 play dumps, 0 (14
  pairs); long2 13 play dumps, 0 (its burst at 250 s caught the round's change: no frame). The pair at camera 621: RoboCop,
  the motorcycle and its rider coming in from the left, a thug lying; test ROM 20 had left enemies out there.
- **V [K4f], idle and machines:** test ROM 21 with no key from the reset, 90 s: IM 2, SP CF95-CFC7, no crash. The FS-A1ST
  (st1, the street's margin at 3): the FS-A1GT's holds, no line over 16, IM 2, SP CF99-CFCD.
- **V [K4f], test ROM 21:** build/rom/game_v9k_test21.rom of this commit, SHA-256 9b0c649c35cab48e245d25c42a565775f0c9e0ac810fa667359a45be462ebefa; make test: 187 tests OK
  (16 skipped); no new test (the gate's checks are the runs above).
- **I [K4f]:** a held street enemy comes from its edge and walks in, as any waiting enemy does; no mid-screen pop was seen in
  the dumps (not every hold was pictured).
- **I [K4f], open:** ED-209's fight still passes 16 in the cheat lab (about a second in each fight): walkers that came while
  ED-209's lines had room, then its bullets grew. Next: hold the street's queue while ED-209 is on the window (it is never
  held, and its fight waits for no walker), or keep its bullets' room; then a long run with none.
- **I [K4f], not K4f's:** long1's dumps at the third pass's first pictures (250.0 s) had 426-448 keys of the sprites' store
  unlike the converter's (v9check's store), the picture right (RoboCop, a thug, the car): the store's reload after the
  round's opening, in progress.

### K4g (2026-12-02): ED-209's fight within 16 sprites a line, its room kept ahead; test ROM 22

Sources: **[K4g]** build/archive/k4g/k4g.md (the main checkout's); msx/v9k/v9gate.asm (g_edon, g_edadd, g_edsub, g_shsub,
the static count and g_cert); tools/v9k/mkv9game.py (V9_EDENV); tools/v9k/k4g/k4g_go.tcl (K4f's run log plus, every 0.5 s,
the spawner's three queues, their heads' waits and ED_PH), k4g_log.py and k4g_chain.tcl (runs one after another, each
with a deadline). Runs (fresh machines + gfx9000 + moonsound, random power-on RAM, START at 10 s, the K-steps' walk from
26 s): L1, L2 (the cheat lab CHEAT=1 INVULN=1 TAG=93 of this commit, FS-A1GT, seeds 45 and 46, 300 s: round 1 three
times), L3 (the same on the FS-A1ST, seed 48); PG, PS (test ROM 22, normal play, FS-A1GT seed 41 and FS-A1ST seed 43,
160 s); SP (test ROM 22, K4f's spot4: seed 41, the walk to 62 s, end 70 s); P21 (test ROM 21, PG's keys, 100 s); SN (L1's
keys, dumps at rounds 2 and 3's openings); ID2, IS (test ROM 22, no key, 92 s, FS-A1GT seed 47 and FS-A1ST seed 49).
- **V [K4g], ED-209's room** (V9_EDENV, made by mkv9game from the re-cut records): the most sprites its picture puts on a
  line, by the line's dy from its feet, over its body's frames 1-8 and facings, its gun's frames 1-3 (at EDGUN) or none,
  its smoke's 1-4 (at SMDY) or none, normal or flashing: 137 lines (dy -125 to +11; its feet on window line 187, ED_Y 479
  less camyw 292); 12 at most (dy -92 to -80: body, gun, smoke); 6 on its legs' lines (dy -56 to +4), 7-8 at dy -44 to
  -32 (the gun down); its top rows (dy -124 to -104) 0-4 without the smoke, 2-10 with it. Its shells: 3 in flight at
  most (FUN_B772's volley of 3 every 64 ticks; MAME's capture of map 1, K3a, 9,000 ticks: 3 at most, in 1,816 ticks, and
  3 on a line at most), on every line from dy -83 down (the gun's place y - 80 at most + 5, less 8: a cell centred; they
  only fall).
- **V [K4g], the gate with it:** from cam_x at CAM_MAX (camxw 1536, msx/ed209.asm et_wait: ED_PH 0 there) through ED_PH 1
  and 2, until ED_PH 3 (gone), a head's lines count ED-209's room and 3 shells on the shells' lines, in place of its last
  picture's entries (msx/v9k/v9r.asm marks them: g_eds-g_ede around obj_ed, g_ebs-g_ebe around obj_bullets; a bullet
  object of type 5 there is a shell). They are counted first with the head's own cells and death room only (the static
  count, no picture read): over 17 - margin there, the head is refused for good while the room is kept (g_cert: refused
  again at once each tick, and tk_more draws no picture for it).
- **V [K4g], why the street's walkers wait through the fight** (the reserve cannot hold them): on ED-209's legs' lines
  (window lines 131-191) its picture puts 6 a line (7-8 where its gun points down) and its shells 3; the street's queue
  keeps 6 free (K4f), so the lines may hold 10 before the walker, and a walker is 2 a line standing, 4 lying on its feet's
  band. Even with no margin: 6 + 3 + RoboCop's 2 + a walker lying 4 = 15 on that band, 16 with RoboCop's wider legs, 17
  with one bullet: no room can be promised there while ED-209 can fire. Every street walker is refused by the static
  count while ED-209 is there; one comes as it leaves (ED_PH 3), the others stay queued as the stage ends. The gunmen up
  high and the field's (queues 1 and 2) were not held in these runs.
- **V [K4g], the long runs** (lines over 16 / characters left out / props left out / holds, their waits in ticks):
  L1 0 / 0 / 0 / 50, 1-1,432 (mean 93.7); L2 the same as L1 (the seed changes only the power-on RAM, which the game clears);
  L3 0 / 0 / 0 / 49, 1-1,432 (mean 95.6). The longest two (1,417 and 1,432 ticks, 49-50 s) are street walkers held
  through ED-209's fights, coming as it left; without them the longest is 110. Queued at a fight's start: 7 street
  walkers and 2 up high (waiting for the up-high slot, not the gate); at round 1's end 5 street walkers never came. K4f's
  long2: 64 holds, 1-424, and 12 pictures with 17-18 a line.
- **V [K4g], test ROM 22 in normal play:** PG (FS-A1GT) and PS (FS-A1ST) the same: 32 holds (1-106, mean 35.0), ED-209's
  fight from 72.5 s (ED_PH 2) until RoboCop's last life ended at 87.5 s, a second game's fight from 137.5 s to the run's
  end at 160 s: 0 lines over 16, 0 characters left out, IM 2, SP CF75-CFCD. P21 (test ROM 21, the same keys): 21 holds
  (1-107), 0 over 16 in that run.
- **V [K4g], the user's spot (SP):** 15 holds (1-76 ticks, mean 27.4; K4f's spot4 27.3), 7 at the cross street (cameras
  589-989: 76, 1, 1, 42, 40, 13, 43; spot4 had 12 for the sixth), 0 lines over 16, 0 left out.
- **V [K4g], pictures:** v9check 0 faults on SP's 7 dumps, PG's 6 play dumps (70-86 s, 5 in the fight), L1's 11 play
  dumps (80-100 s, the first fight; 218-226 s, the second's end); PG's 90-s dump falls in the GAME OVER pause after the
  play's last picture (87.5 s: 224 store keys unlike, no play picture), its later ones and L1's others in the rounds'
  changes (no frame captured).
- **V [K4g], pace** (pictures and logic ticks a second): the street (46-60 s) PG 29.14 (P21 29.21); SP 29.45 and 29.49
  (46-70 s; spot4 29.49 and 29.53); ED-209's fight PG 28.92 (75-87 s; P21 27.50), L1 29.00 (75-90 s; K4f's long2 27.40).
  The fight is faster: no walkers on the window, and the held head's answer kept.
- **V [K4g], idle** (test ROM 22, no key from the reset, samples to 91.5 s): ID2 (FS-A1GT) IM 2, SP CF8D-CFC7; IS
  (FS-A1ST) IM 2, SP CF93-CFC7; the front runs (the harness writes no result file at an idle run's end, as in K4f's
  idle2: the chain's marker says so).
- **V [K4g], K4f's store note:** SN, L1's keys, dumps every 0.1-0.4 s at rounds 2 and 3's openings: store_bad 416-448 in
  the opening's pictures (camxw 0), 151 and 354 in the round's first picture (144.2 s and 244.0 s: npic 1, no tick yet),
  0 from 1 s on (145.0, 147, 150, 245.0, 247, 250, 253, 255.5 s). The pictures are right (RoboCop, the police car, a thug:
  SN/sheet.png): the known transient of M17 ("the opening's pictures and the round's first 0.4 s"), the store's reload
  after the opening; its unlike keys are not used by the pictures shown.
- **V [K4g], the rest of the never-held list:** the police car and the crates are props (class 2: (b) or (c) as before,
  never a character's line); map 1 has no hostage ($03, $04 come on maps 2-7); the crates' explosion (V9_EXPL_BASE's 6
  frames) is 3 a line at most (dy -47 to +8 from its place), only before ED-209 (ED_PH 0), in place of the crate it
  breaks; his shots are 3 in flight at most, one cell each on his gun's line. Within the margins: none passed 16 in the
  runs.
- **V [K4g], test ROM 22:** build/rom/game_v9k_test22.rom of this commit (V9_TESTID 22), SHA-256
  ec7229e0f5a6e69125b6fd163011e7f91fc3b0cdb28ee8ceb52ce0cdfc1cfa10; make rom, make rom TAG=22, make test: 187 tests OK
  (16 skipped); its notes ("New since test 21"), Tcl and testers' notes in the clone's build/msx.
- **I [K4g]:** the fight's crowd is smaller than the arcade's (its street walkers come after ED-209); the reserve covers
  only the walkers that come from the camera at CAM_MAX on: walkers alive from before stay, and none passed 16 in these
  runs. Later maps' ED-209s (maps 5-7) get their own steps.
- **Correction [K4h]:** "the arcade's walkers come during the fight" (K4g's brief and the line above) was an inference.
  MAME's capture of the fight (m1ed, 1,756 ticks) shows **no street thug during ED-209's fight**, only the gunmen up
  high. The street walkers our gate holds at ED-209's arrival are a backlog of earlier holds.

### K4h (2026-12-02): ED-209's lower body in a layer-B canvas; built, not merged

Sources: **[K4h]** build/archive/k4h/k4h.md (the main checkout's); branch k4h-canvas (local, not pushed; head dfca022 on
055fb6b): tools/v9k/v9cv.py, msx/v9k/v9cv.asm, tools/v9k/k4h/.
- **V [K4h], the checks:**
  - (a) layer A is opaque on every window pixel of lines 100-211 at CAM_MAX (camera 1536);
  - (b) ED-209's pixels on lines >= 128 are all in sprite bank 2, its flash's all in bank 3 (a bank swap);
  - (c) MAME draws nothing behind ED-209 (its smoke in front of RoboCop);
  - (d) layer B's command lines 512-1919 are free;
  - (e) openMSX syncs R#13 and the X scroll mid-frame, not R#27.
- **V [K4h], the arcade's fight:** no street thug in the whole fight (MAME m1ed), only the gunmen up high. Ours (test ROM
  22): none during the fight, 1 at ED-209's death (the backlog released at ED_PH 3).
- **V [K4h], the DIP switches:** the port runs MAME's defaults for the set robocop: Difficulty Normal, Player Energy
  Medium, losses x1, Brink Time Normal.
- **V [K4h], the holds by stretch, test ROM 22** (holds/ticks; before the cross street, the cross street, after it, the
  fight):
  - L1: 14/121, 18/671, 16/1045, 2/2849;
  - PG (normal play): 9/97, 13/433, 10/591, 0;
  - SP: 4/40, 7/216, 4/155.

  So in normal play, 32 holds and about 1,121 ticks (39 s) of later entries over the round, most from the cross street
  on.
- **I [K4h], not merged:**
  - the canvas did not let the street walkers in (ED-209's sprite part, its gun and the pieces across line 128, reaches
    line 157);
  - the fight's pace in normal play fell to 24.5 pictures a second (test ROM 22: 28.9);
  - k4h_edcmp.py found no canvas-on picture equal to test ROM 22's, so ED-209's picture is not verified;
  - and the arcade shows no street thug in the fight anyway.

  Test ROM 22's fight stays. The canvas code is kept on the local branch for later maps.

### PR3 (2026-12-02): the palette and OPL4 probe for the first tester's FPGA V9990

Sources: **[PR3]** build/archive/pr3/pr3.md; msx/probe3/, `make probe3`, tools/probe/pr3run.tcl. ROBOCOP_V9990_PROBE3.ROM
(16 KiB, SHA-256 63443c75a9ff64b23a51812263be56c16661d0ddc8878cff2d76306e90f827d7), reproduced by a fresh clone.
- **V [PR3], what the first tester's PR2 showed:** VRAM, registers, commands and interrupts are right on his FPGA V9990;
  palette read-backs were wrong (67 and 64 of 192); no OPL4 answered at C4h then.
- **V [PR3], the reference game in openMSX:**
  - it stays in P1 (R#6 05h, R#13 01h) through its title and attract;
  - it writes the palette only from its line interrupt at line 227, in the blank.

  Ours writes the palette mid-picture (the play's raster swaps) and shows the front in B1 at 4 bits.
- **V [PR3], our OPL4 detection** (msx/opl4/player.asm oi_tst) is stricter than the reference's: a 100 us BUSY deadline,
  the flags' reset and a timer-1 IRQ test before the wave ID. Fix: the wave ID first, a longer BUSY deadline.
- **Open [PR3]:** the tester's photos.

### TM2B (2026-12-02): the OPL4 and the start-up as the reference game does them

Sources: **[TM2B]** build/archive/tm2b/tm2b.md; **[DS4]** Yamaha's YMF278B datasheet (map.grauw.nl's
yamaha_ymf278b.pdf, a 20-page scan, read through OCR; not in the repository); **[OM4]** openMSX 22's
src/sound/YMF278B.cc, YMF262.cc. Clone branch tm2b, f93dece (the code).
- **V [DS4] p. 7, the waits:** after an address write or a data write, "56 master clock cycles (for FM) or 88 cycles
  (for PCM) are needed before the next write cycle or read cycle": 1.65 and 2.60 us at 33.8688 MHz. Nothing else is
  given (no read wait, no per-byte memory figure; the memory interface's write cycle is 600 ns).
- **V [DS4] p. 13, the status:** bit 7 IRQ, 6 FT1, 5 FT2, 1 LD, 0 BUSY. BUSY "is valid while NEW2 = 1" and is 1 while an
  address or data is written; LD "is valid while NEW2 = 1", reads 1 (status 02h) at the first status read after NEW2 is
  set, then 0, then 1 while a wave table header loads. No duration is given for either.
- **V [DS4] p. 9, 11-12:** 105h NEW2 opens the wave registers and the status's BUSY and LD; 04h RST resets /IRQ and
  FT1-FT2, MT1-MT2 mask the flags, ST1-ST2 start the timers (80.8 and 323.1 us steps); wave register 2: the ID (bits
  7-5), the header base, the memory type, the memory access (bit 0); 3-5 the address, 6 the memory's data.
- **V [OM4]:** BUSY for 56 / 88 master clocks after FM / wave accesses, 28 (0.83 us) after a write to registers 3-6
  ("confirmed on real HW"), LD for 10,000 (295 us) after a header load; it shows BUSY and LD whatever NEW2 is, never
  reads C4h as FFh, ignores wave writes with NEW2 0 (reads work).
- **V [TM2B], the start-up in openMSX** (FS-A1GT + gfx9000, power-on to the title's first picture, V9990 R#8 DISP on):
  test ROM 20's OPL4 code (main 6340a63) 8.75 s with no OPL4, 10.78 s with one, 26.91 s when its status reads BUSY and
  LD during the wave RAM's load (a forced-status build), 8.75 s when C4h reads FFh (the OPL4 missed); now 8.76 s,
  10.44 s, 10.68 s, and 10.43 s with C4h FFh (the OPL4 found by its ID, driven with fixed waits).
- **V [TM2B], unchanged sound:** the wave RAM after the load identical (134,368 bytes), the 304 wave register writes
  of 40 s identical, 170 of 176 FM registers' value sequences identical (the 6 others: a write repeated at a tune's
  restart, the title 0.34 s earlier); the forced-FFh build's writes identical to the normal run's. The street's pace
  29.0 pictures a second (433 in 46-61 s), test ROM 20's code 29.0 (433) on the same run. 90 s with no key: IM 2, SP
  CFB5h. make test: 187 OK (16 skipped).
- **I [TM2B], tester 3's black V9990:** his OPL4 is the only one test ROM 20 finds, so his is the only start-up that
  loads the wave RAM, polling C4h before each of 134,368 bytes with the V9990 black; a status that shows BUSY during
  the load costs about 120 us a byte (18 s). Not proven: his turbo R's own screen keeping our V9958 message and the
  title coming after about 25 s would confirm it.
- **Changed [TM2B]:** the OPL4 found by its wave ID after 105h = 03h (C4h polled at most 250 ms only when it answers;
  an FFh status found too, op_fix), no timer test for it, its timers masked and IRQ reset before the interrupts; fixed
  waits after every FM and wave access (no poll in play); the load's bytes without a status read; the boot's 2 s by
  the system timer; 5 us after a VRAM address in the compose.
- **Open [TM2B]:** the front's and v9_init's CE waits (65,536 polls each) unchanged; the load runs from the ROM
  (about 1.4 s in openMSX; from RAM, as the reference, about 0.5 s).

### TM2C (2026-12-02): the first tester's FPGA V9990, its known bugs worked around with no change on real chips

Sources: **[TM2C]** build/archive/tm2c/tm2c.md; tools/v9k/tm2c.tcl and tools/v9k/tm2c.py (the runs: SP/v9k/tm2c_runs).
The bug list comes from the core's authors and from its derivative's: **tiny9990** by Shinobu Hashimoto (buppu3;
github.com/buppu3/tnCart, rtl/src/peripheral/video/tiny9990, as in Albert Herranz's (herraa1) msx-vdpcartproto-v9990),
**V9990TANG 0.3beta** by Papipapito, and **MSX-V9990-WonderTang** by Angel Rodriguez Prada (DIFFERENCES.md section 1,
CHANGELOG 0.5), which checked each bug against Yamaha's manual. Each bug below was checked in tiny9990's own source.
Marks: V verified, I inference.
- **V [TM2C], met: the palette's entry 0.** t9990_palette.sv 166: the palette memory's address is the write's only
  while the registered write enable is up, else the last P#1 read's (t9990_port.sv 639; 0 at a reset, 604; P#7's SRS
  resets the port, t9990.sv 106 and 151): on the board each write also lands in that entry. v9_init's reset (v9r.asm
  91-93) came before its 192-byte upload (123) and every later write (the front's, the play's swaps): entry 0, the
  front's colour 0 and border, took the last colour written (the tester's blue screen, test ROM 20). **Fix:**
  msx/v9k/v9boot.asm vb_init (appended; vb_found and v9b_fend call it in v9_init's place): v9_init, one read of entry
  48, then entry 0 written again from the play's palette. Entry 48 never shows: colour 0 of P1's bank 3; R#15 is 0 or
  17; the front's B1 uses entries 0-15; the B-mode pictures have no pixel 48. No other code reads the palette.
- **V [TM2C], met: R#18's R256.** t9990_bitmap.sv 171 (4 bits, 256 wide, R256) takes Y[7:0] only (Y = SCAY + the line,
  84): every page rolls inside page 0's lines. The front showed its pages as SCAY = page x 256 rolled by 256
  (v9front.asm fv_scrq): the tester's title (page 1) came out as page 0, where the front loads and draws (I: his
  "shapes right, colours wrong, flickering"). **Fix:** no roll (R#18 = the page; fv_rg's 040h now 0); the front's R#23
  is always 0 (msx/far3.asm fr_regs), so no shown line passes its page's end, and tiny9990 then reads Y[11:0] (173).
- **V [TM2C], in the layer, not used: P#2 without TR.** t9990_port.sv 658: a P#2 byte is taken only while the engine
  asks for one, and /WAIT covers P#0 and P#1 only (471). The layer sent HMMC as LMMC with its bytes to P#2 unpolled,
  but the front's data has no HMMC (tools/msxfront.py and msxfilm.py emit HMMM, HMMV, LMMM). Its bytes now wait for TR
  (fv_p2: at most 65,536 reads; K0 rule 5).
- **V [TM2C], not met:** colour 0 in BP2/BP4/BP6 (t9990_bitmap.sv 365, 383: R#15's entry shows): the front's R#15 is
  0 (R#7 only 0, msx/far3.asm fr_regs), and in the B-mode pictures colour 0 can only be the play's backdrop, entry 0,
  black as R#15's 17; P#6's CE read as 1 while a command runs (t9990_port.sv 872): no code tests P#6's bit 2 (v9_irq
  bits 0-1, v9_gate `and 3`, fisr_rom bit 0); a P#6 write losing an event of the same instant (888-894): each write
  acknowledges the bit just read, microseconds after its event, the next enabled one lines (HI) or a frame (VI) away,
  CE's interrupt off (I: no coincidence); R#17/R#21 mid-picture: the play writes no R#17, R#18, R#21, R#22, the front
  only in fv_vbl (its frame interrupt) or with the display off; R#27 in P1 (t9990_pattern.sv 322, 342: 0 read as 4):
  ours is 0 (rg_p1), the core's borders fall past the 256 x 212 picture; TP with a partial WM: WM is FFFFh in every
  command; LMCM and POINT: never issued; P#0 without a read buffer: the boot's two bytes and the compositor's reads
  (v9comp.asm) are of data no command is drawing then (I); the write-only registers and the palette's read-back (blue
  for green): nothing reads them (TM2C's read of entry 48 drops its value); DY after a block command: every command
  writes R#32-R#52 whole.
- **V [TM2C], met, left:** P1's sprites a line higher on tiny9990 (harmless; a fix would move them on the chip).
- **V [TM2C], the ROM:** against test ROM 22 (main 6340a63 with TAG=22 reproduces it: ec7229e0...), only FAR30 (vb_init
  and its two calls' operands) and FAR32 (the front's layer: 1,021 of FV_LEN's 1,024 bytes; jr where in range) change.
  The renderer (FAR31) and FAR30's play code (v9hud, v9gate) are byte-identical at the same addresses.
- **V [TM2C], openMSX (FS-A1GT + gfx9000, seed 41; test ROM 22 against the same with TM2C, frame-aligned dumps rendered
  by tools/v9990screen.py):** idle 110 s with the moonsound, 109 of 109 pictures identical (the title, BEST PLAYERS,
  PRIME DIRECTIVES, the film, COMMAND.COM); a game without and with the moonsound, 155 of 155 and 165 of 165 identical
  (the attract, the story, READY?, the shutter, 12.5 s of the street, GAME OVER, the name entry at rank 1, the attract
  again), every flow event at the same time; the pace 299 (300 with the moonsound) logic ticks in 10 s in both; idle at
  90 s IM 2, SP CFBDh and CF91h (test ROM 22: CFB3h, CF8Fh). A first game run poked the game over once: test ROM 22's
  game went on (the same ROM, inputs and poke ended it in the second run): the harness, not the ROM.
- **Not run [TM2C]:** the simulation of tiny9990 on our ROM's start (V9990TANG's testbench): no simulator installed, the
  testbench, 17 sources and an openMSX port trace to make; it could not show the palette's bug anyway.
- **For TM2A and TM2B:** nothing in their parts. v9_init stays the only V9990 reset, vb_init after it (both calls); a
  palette read anywhere else must be of entry 48 (or be followed by one), else that entry takes every later write.

### TM2A (2026-12-02): no palette write while the V9990 draws (the play's raster swaps); built, not finished

Sources: **[TM2A]** build/archive/tm2a/tm2a.md; tools/v9k/paltime.tcl and paltime.py (every P#1 write placed on the
beam), tools/v9k/v9win.py --plan (the bands against the entries' windows). Runs (FS-A1GT + gfx9000, K4f's walk, seed 41):
B1 main 6340a63's build (test ROM 22's palette code), 100 s; A2 this branch with 4 bytes a line; A3 with 3, 160 s (the
street, the light, the car, ED-209's fight, two GAME OVERs, two openings).

- **V [TM2A], Yamaha's datasheet (E-version):** P1's line is 1,368 master clocks (21.477 MHz, 63.7 us): the picture 1,024,
  the right border 56, the right blank 32, the horizontal sync 100, the left blank 100, the left border 56 (p. 102): the
  true horizontal blank is 232 clocks (10.8 us) in one piece, 56 clocks after the picture's end. NTSC's frame 262 lines:
  the picture 212, the bottom border 14, the bottom blank 4, the vertical sync 3, the top blank 15, the top border 14 (the
  vertical blank 22 lines); PAL's 313: 212, 37, 5, 3, 15, 41 (23 lines; p. 103). P#5's VR and HR mark the vertical and
  horizontal non-display periods, the borders included (p. 76). IL counts from the picture's first line; R#12's IX in
  64-clock units. The pages read give no rule for palette writes during display.
- **V [TM2A], openMSX 22 (V9990DisplayTiming):** the same line (2,736 ticks of 42.95 MHz); its true blank 60-292 clocks
  after the picture's end, its bottom border 15 lines; IX from the line's sync, 256 clocks before the picture (the
  datasheet and the core: from the picture's start). bandw waits for HR's fall and rise, so it is right either way.
- **V [TM2A], the core (t9990_timing.sv, from the brief):** DA = !VR && !HR (the picture), DE = HD && VD (the borders
  included); its palette is dual-ported (no dots there).
- **V [TM2A], the R800 in openMSX:** OTIR to P#1 2.0 us a byte in display lines, 1.7 us in the vertical blank, with a
  3.3-us stall about every 32 us (6 % of the gaps); the HR poll's spread about 2 us. With 4 bytes a line (A2) 15 % of the
  bands' bytes fell in the left border (up to 360 clocks): **N = 3 bytes a blank** (worst case: the poll 2 + 2 gaps 4 +
  one stall 3.3 = 9.5 us of 10.8).
- **The inventory, 14 sources:** in play and the rounds' changes (11, all changed): v9_init's palette (192 bytes, now
  3 a line in the lines' blanks), the blank's runs (~130 bytes, now at the line interrupt at 227, VR checked), the
  scene's direct entries (6, now a run of the blank's), MID (45), the light's MID runs (27, now its own table MIDL, 54),
  LT (48, now 24), CAR (51), LOW (39), v9b_open's READY (6), its restore (6) and GAME OVER's (6) colours (vb_palw, in the
  vertical blank). Not changed (the brief): vb_bdark (start-up, 3), the front's fv_ent and fv_vbl.
- **V [TM2A], before (B1):** 717,417 writes, 596,465 in the drawn area, in 3,922 of 3,938 frames: 152 a frame (at most
  232), about 310 a picture.
- **V [TM2A], after (A3):** 1,100,228 writes, 5,950 in the drawn area in 716 of 6,342 frames: the front's 2,915 and
  vb_bdark's 6 (not changed); the blank's runs in the two openings (22-24 s, 92-94 s: 2,462; another mode, the line
  interrupt at 227 lands in its border); bandw 569 (0.09 a frame: a third byte past the blank after a stall); 33,936 of
  the bands' bytes within 1 us of the blank's edges.
- **V [TM2A], the windows:** v9win --plan, every camera of map 1, the HUD's sprites: MID lines 30-44, MIDL 30-47, LT
  55-62, CAR 119-135 (layer A's two car entries change at the car's line by design), LOW 183-195: every entry changes on
  lines showing neither its old nor its new colour (three rewritten with their own colour). Latency (A3): MID one line
  late in 35 of 6,032 frames, LOW in 55 of 4,990; the blank's line interrupt late only in the openings.
- **V [TM2A], pace (pictures a second):** the street (32-46 s) B1 29.64, A2 28.71, A3 28.43; ED-209's fight (60-72 s)
  B1 29.08, A2 28.67, A3 28.58. Below test ROM 22's (29.14, 28.92): the polling costs 28 lines a frame at the normal
  cameras, 39 at the light's, 45 at the car's (1.8-2.9 ms).
- **V [TM2A], pictures (A3's 15 dumps):** v9check tiles 0, the store as known (GAME OVER's pause, the opening);
  swap_px 1,700-2,100 a play dump: its model takes a band as one mid-line change on all its lines, so it counts entries
  shown on the band's lines away from their own change line; the per-entry check is v9win --plan. Not done: the
  same-tick comparison with test ROM 22, the 90-s idle run (A3's samples: IM 2, SP CFA5-CFC9).
- **Left (I):** the pace (options: a line interrupt for each line of a band instead of polling between the blanks; fewer
  band bytes by re-indexing the HUD's colours; CAR's 45 bytes into MID at the car's cameras); the openings (skip the
  bands and the blank while the opening's mode shows line 227, or its own line); bandw's 0.09 a frame.

### TM2D (2026-12-03): the palette writes in the true blanks finished; test ROM 23
Sources: **[TM2D]** build/archive/tm2d/tm2d.md; the runs in SP/v9k/tm2d_runs (FS-A1GT + gfx9000, seed 41): D1 and D2,
K4f's walk for 160 s with tools/v9k/paltime (D1 before the openings' and the front's fixes); TC, tools/v9k/tm2c.tcl
runs O1-O3 test ROM 22, M1-M3 main 8c90cbd (built here), N1-N3 this branch (paltime on the N runs; mode idle, game, game
with the moonsound).
- **Changed [TM2D]:**
  - bandw: HR's rise read by a 4-instruction loop (B its cap, V9_BANDW), the HR 0 wait falling into it; the entry's
    3 bytes by OUTI (36 master clocks apart; OTIR's 42).
  - v9_irq: while V9_HOLD holds (the round's opening) an HI is acknowledged and nothing else. v9b_open: R#9 = IEV only
    through the shutter; at step 5 the HI flag cleared, the hold off, then IEH and EI.
  - The front: fv_ent's direct writes queued in FR_DQB (fvp2); the front's interrupt writes them and FR_PQ (fv_vbl)
    16 HR rises after VI, the interrupts off meanwhile; x_front's black palette by vb_palw (FAR30 v9b_fblk);
    vb_bdark and vb_init's palette by vb_palw. TM2C's rules kept (v9_init the only reset, vb_init after it, the
    palette read of entry 48).
- **V [TM2D], found (D1):** 3,509 writes in the drawn area. The openings' 3,348 by swap: the HI flag is set at line
  V9_IL_BLK with IEH off too, and the shutter's VI came with it, so v9_irq ran the blank's runs at VI time in the
  borders. The front's 161 by fv_ent at 8.8, 79 and 146 s: its 16-line wait with the interrupts on, made late by a
  nested interrupt (the writes in the top border and on lines 8-15).
- **V [TM2D], the writes (paltime):** D2, 160 s of round 1 (the street, the light, the car, ED-209's fight, the game
  overs and the openings after them): 1,075,470 writes, **0 in the drawn area** (TM2A's A3: 5,950). N1 (110 s idle: the
  title, the attract, the story): 54,729, 0. N2 (the story, READY?, the shutter, the street, GAME OVER, the name entry,
  the attract): 163,323, 0. N3 (the same with the moonsound): 165,396, 0.
- **V [TM2D], bandw's bytes (D2), master clocks after the picture's end (the true blank 60-288):** the first 75-195,
  the second 111-237, the third 147-285; third at 270 or later 33 of 158,842, at 280 or later 6. The margin at the end
  is 3 clocks at worst in openMSX (an R800 refresh stall in the wait). A 2-cycle earlier start (margins 9 and 9) needs
  two bytes the renderer lacks (it ends at OVL0 - 1).
- **V [TM2D], the pace** (pictures a second, K4f's walk; the street 32-46 s, ED-209's fight 60-72 s): B1 (main
  6340a63, test ROM 22's palette code) 29.64 and 29.08; A3 (TM2A) 28.43 and 28.58; D2 28.43 and 28.42. **Not at the
  baseline.** The logic ticks the same: 299 in the street's 10 s in main and here.
- **Inference [TM2D], the pace:** the band lines' polling (one line a band entry) is the cost. A line interrupt a band
  line costs the R800 interrupt path (the stub, P#6 read and acknowledge, R#14, IL: about 10 I/O of ~1.9 us, plus the
  lateness check) for each line, so it would win back about half; R#13's palette offsets (a register write a band in
  place of 3 bytes an entry) would win it all but need the palette laid out in 16-entry banks (mkv9game). Neither built.
- **V [TM2D], idle 90 s (N1):** IM 2, SP CFB1h and CFA1h at 90 and 90.5 s.
- **V [TM2D], the OPL4 (N3):** by 90 s 12,436 FM and 137,963 wave port writes (main 12,528 and 137,963; test ROM 22
  12,468 and 137,963): found and playing. Without one: 2 FM and 1 wave write (TM2B's ID probe).
- **V [TM2D], the pictures (tm2c.py; this branch's vertical-blank writes moved to the next frame's top):** against
  main 8c90cbd, the game 127 of 155 identical, with the moonsound 95 of 165; against test ROM 22, 47 of 75 and 95 of
  165 (test ROM 22 against main itself: 55 of 75 and 131 of 165, TM2B's start-up). The differing ones:
  - the front's start and the opening, by time: the title's display on at 8.824 s (main 8.759), READY? 50 ms and PLAY
    20 ms later (vb_palw waits for the vertical blank: vb_bdark, vb_init, x_front's black, the opening's entries);
  - the play: a steady 2,282-2,292 pixels on rows 30-31 and 140-191. rg_dump9's record holds the palette at the line
    interrupts' entries (main: lines 32, 120, 192; here 30 and 227), and bandw writes one entry a line after the
    entry, so the record misses the per-line writes. In the same dumps the next frame's top palette is identical (23
    of 23 against main, 15 of 15 against test ROM 22), the VRAM in 17 of 23.
  So the bands' colours are **not shown identical** by this harness; a capture of each P#1 write's value and line is
  needed. (Inference: identical by TM2A's v9win --plan; TM2D changed no run and no line, only the place in the blank.)
- **Test ROM 23:** 479132c (V9_TESTID 23), `make rom TAG=23`, `make test` (187 OK, 16 skipped); SHA-256
  fa25f80beef77495fedc33fcfa30e45f9d8f91c1509ff77cedcd894a16dafdc1 (the same bytes on a second build).

### TM2D, the main thread's review (2026-12-03): the bands' slack against a late line interrupt
- **V, the build:** a fresh clone of 03e3f2b, `make rom TAG=23`: the same SHA-256 (fa25f80b...); `make test` 187 OK
  (16 skipped).
- **V, v9win --plan with every band moved by whole lines** (its `place` shifted): on time every band fits. One line late:
  MID, LT and CAR still fit; MIDL breaks at the light's cameras (bank 0's 8, 1 and 3 on lines 36, 44 and 46) and LOW at
  layer A's 3 (line 196, the first with its bottom-HUD colour). Two lines late: also MIDL's bank 0 7, LT's layer A 13 and
  LOW's layer A 15. One line early: LOW breaks (layer A's 12 on line 190).
- **V, how often a band is late (paltime --bands, TM2D's run D2):** on time or one line late; one line late in about 1 %
  of the frames (MID 33 and LOW 43 bursts of about 5,000). The tool counts the blank after line L's picture as line L+1
  when the byte is more than 92 clocks past the picture's end, so its 0 and 1 are both on time.
- **V, the narrowest windows:** at the light's cameras, layer A's 14-15 and bank 0's 6-8 change on lines 30-35 at the
  latest (the light's own colours from line 36), bank 0's 6 and layer A's 15 not before line 30. With MIDL's 18 entries
  from line 30, an earliest-deadline search finds no order with a line of slack. LOW: layer A's 3 on 190-195, 12 on
  191-204, 15 up to 195; the order layer A's 4-11, 3, 15, 12-14 leaves every entry 3 lines of slack (2 runs more).
- **V, SWRAM:** 383 of its 384 bytes (V9_GLYPH - V9_SW_BLANK). Each extra run costs 2 bytes.
- **Inference, the risk left in test ROM 23:** in a frame whose band starts a line late, one line shows one entry's old
  colour: line 196 (the bottom HUD's top line) or line 36 at the light's cameras; in openMSX about 1 % of the frames. On
  the real machines the line interrupt comes 256 master clocks later in the line (IX, TM2A). Also, the turbo R's V9958
  runs on its own clock, so its interrupts drift across the V9990's frame (the split's wait i8_wait, pcm_split_go,
  isr_vbl): a band can be late more often, and by more than a line, for some seconds every few minutes. openMSX keeps
  the two frames locked, so it cannot show this.
- **Next (TM2E):**
  - two lines of slack for every entry:
    - LOW's runs reordered;
    - MIDL from an earlier line at the light's cameras (its own line interrupt), or the top HUD's colours re-indexed
      off the light's entries;
  - SWRAM's room: the three same-colour entries dropped (bank 0's 2 in MIDL; layer A's 11-12 in LT, with scn_apply's
    copy split), which also gives back 3 lines of pace;
  - the bands' lateness measured with the two frames drifting (the V9958 at 50 Hz in a lab build), and the V9958's
    interrupt paths shortened where they hold a band back;
  - then the pace (R#13's palette offsets or a line interrupt for each band line).

### TM2E: the bands with slack, the two clocks drifting, test ROM 24 (2026-12-03)

- **V [TM2E], the slack** (tools/v9k/v9slack.py; tools/v9k/v9win.py `--late N`: the plan with every band N lines late,
  at every camera of map 1; v9win now knows the bottom HUD's bars, layer A's 10 and 11 from lines 196-205, which
  hud.npz lacks): test ROM 23 (7e026e8) MIDL 0 and LOW 0 lines late; now MID 7, MIDL 3, LT 3, CAR 4, LOW 3.
  `v9win.py --plan --late 3` fits.
- **V [TM2E], the bands' contents:** MIDL drops bank 0's 2 (the blank's own colour, asserted in tools/v9k/mkv9game.py);
  LT drops layer A's 11-12 (the blank's colours; msx/v9k/v9ovf.asm scn_apply's copy split, checked at assembly time).
  SWRAM 384 of 384 bytes. Orders: MIDL (1,7,1) (0,7,2) (0,6,1) (1,14,2) (0,1,1) (0,9,7) (0,3,3); MID (0,9,7) (1,14,2)
  (1,7,1) (0,4,5); LOW (1,7,5) (1,13,3) (1,3,4) (1,12,1); LT (1,10,1) (1,13,2), then its own.
- **V [TM2E], no split wait in this edition:** msx/isrfar.asm isr8_rom's FH branch calls pcm_split_go at once (msx/equ.inc
  SPLIT_R19E: the FH comes on the split's line itself); the V9958 shows only the message. The sound's lines and the
  music's tick unchanged.
- **V [TM2E], a freeze found in the drift lab:** at 63 s ISR_RAM held `jp CF00h`, IFF 0, PC 24A9: msx/sound.asm
  arm_split's three LDIs into ISR_RAM ran inside the refill's interrupts-on window (rfi_on), and a V9990 interrupt
  between them jumped through a half-written vector. Fix: set_isr writes the vector with one LD, into V9_NEST while
  V9_GATE holds ISR_RAM (head_pcm uses it too). After it no freeze in 160 s of the drift lab.
- **V [TM2E], the drift lab** (msx/gameinit_far.asm, LAB=90 only, never shipped: the V9958 at 50 Hz against the V9990's
  60 Hz, so its interrupts sweep the V9990's frame; tools/v9k/paltime.py `--isr`, markers at the dispatcher, isr8_rom,
  PCM_ISR and V9_GATE): test ROM 23's code, play to 62.5 s: bands up to 2 lines late (11 bands, all held by isr8_rom's
  split wait), the dispatcher up to 1.59 lines after the line interrupt, then the freeze. TM2E, play to 73.9 s: 0
  writes in the drawn area, the dispatcher at most 0.83 line late, bands at most 1 line late (held by PCM_ISR 88,
  isr8_rom 31, other 22): within the slack of 3.
- **V [TM2E], test ROM 24's walk** (FS-A1GT + gfx9000, seed 41, K4f's walk, 160 s): 0 palette writes in the drawn area
  in 5,832 frames; in the play the bands at most 2 lines late (MID/MIDL 37 frames, LOW 11).
- **V [TM2E], the bands' colours line by line** (tools/v9k/palline.py; tools/v9k/paltime.tcl now logs R#14's pointer and
  each P#1 value): the walk's 90 dumps: every play picture identical to the on-time plan's, with every band 1, 2 and
  3 lines late too, and to test ROM 22's design lines (MID 32, LT 55, CAR 120, LOW 192). Drift lab: "palline: 90 dumps, 2 with a band late; 3 variant(s) DIFFER". The check
  covers timing, not content: a band that never runs is invisible to it (v9win checks the content).
- **V [TM2E], the bands the walk ran:** play frames with LT's writes (lines 56-70): test ROM 24's walk 0, test ROM 23's D2 0; with CAR's (lines 120-140): 0 and 0. The same bands in both ROMs.
- **V [TM2E], the front and the opening** (TM2D's tm2c harness, against TM2D's runs of test ROM 23): N1 (no key from the
  reset) 109 pictures identical; N2 and N3: the play pictures differ only in the test number (28 pixels, lines 0-7,
  x 17-23; one picture 7 more in the top HUD, the play's timing); 8 of N3's 80 pictures after GAME OVER differ (**I:**
  its 8 in the bitmap mode, R#6 82h: the next point). paltime N1-N3: 0 writes in the drawn area. Idle: S 90.00 IM 2 SP
  CFA7, S 90.50 IM 2 SP CFA1. MoonSound (N3's machine at 90.7 s, the front): FM registers 156 non-zero, 5 channels
  keyed on; wave registers 62 non-zero, 1 keyed on.
- **V [TM2E], open: the bands go on after the play ends** (test ROMs 23 and 24 alike). In the walk, 50 frames from
  74.39 s and from 139.71 s (test ROM 23's D2: 75.0 and 145.0 s), the V9990 already shows the bitmap screen (R#6 82h,
  its own 64 colours) while the band routine still runs: MID at line 55 and LOW at about line 203 (their line
  interrupts answered 20-28 lines late; what holds them there not measured), the blank's runs skipped. At 75.0 s three
  of the picture's entries (bank 1's 7, 14, 15) were rewritten with other colours. The drift lab's 92 bytes in the
  drawn area after its play's end are these writes. The fix, not made here: stop the bands (the V9990's line
  interrupt) before the switch to the bitmap screen.
- **V [TM2E], the pace** (K4f's walk, k4f_log.txt's pictures; the street 32-46 s, ED-209's fight 60-72 s): test ROM 23
  (TM2D's D2) 28.43 and 28.42; test ROM 24 28.79 and 28.75; B1 (test ROM 22's palette code) 29.64 and 29.08. **Still
  below B1.** Not tried (the budget): a line interrupt for each band line, R#13's offsets.
- **V [TM2E], test ROM 24:** V9_TESTID 24, `make rom TAG=24`, `make test` (187 tests OK);
  ROBOCOP_ARCADE_V9990_test24.ROM SHA-256 323a6d8758c0b4850faba56e91d98983ea2f8560f0bd0fffaf5aaf771a904086 (built from ab7395c's tree; the commit after it changes only a
  test and this ledger).

### TM2F: no line work after the play ends (GAME OVER); test ROM 24 rebuilt (2026-12-03)

- **V [TM2F], the mechanism** (tools/v9k/paltime.py's `--isr` markers in TM2E's walk log, test ROM 24 as TM2E built it):
  v9b_over's switch (74.39 s) writes R#9 = 0 and clears P#6, but the V9990 goes on setting VI and HI (the dispatcher's
  flags 5 and 6). After it, per 0.1 s: 36 PCM_ISR entries (6 a frame: the shutter sound's PCM lines), 12 of them into
  the dispatcher, and 12 dispatcher entries from isr8_rom (2 a frame: the V9958's VBL and the split's FH). With V9_HOLD
  0, v9_irq's HI path ran the swap and the bands (504 bytes per 0.1 s, PCs 04C1 and 04F7-04FB) till 75.21 s, when the
  shutter sound's lines ended: the 50 frames. After that only isr8_rom's two entries a frame, each with one flag, which
  never take the band machine past its first step (no writes). The same from 139.71 s.
- **V [TM2F], the fix:** V9_HOLD 2 (msx/ram.inc: out of the play) in msx/v9k/v9boot.asm v9b_over's DI block (with R#9
  = 0, before B mode; v9_ready (VO_RDY) cleared there too: no picture's VRAM on another screen), in msx/far2.asm xfg_v0's
  (map 1's end, R#9 = 0), and in v9b_boot at every restart after restart's RAM clear (the front, the name entry and the
  round's set-up: v9_round's R#9 = 3 comes before msx/game.asm's V9_HOLD 1). msx/game.asm (K10a) still sets 1 at the
  round's start and v9b_open's end clears it. msx/v9k/v9r.asm v9_irq unchanged: its HI path skips the line work while
  V9_HOLD is non-zero, its VI path does a picture's work only when one waits (none is made out of the play: only
  set_il and the frame counts). The renderer (bank 60) is the same bytes as TM2E's; only banks 31 (FAR2) and 59 (FAR30)
  differ. A check inside v9_irq did not fit: the renderer's code ends 2 bytes below OVL0 (1BAEh, OVL0 1BB0h).
  R#9's writers: v9_init (rg_p1: 0, after v9_stop), v9_stop (0), v9_round (3, V9_HOLD 2 till msx/game.asm's 1),
  v9b_open (0, 1, 3 under V9_HOLD 1, 0 at its end), v9b_over (0: 2), v9b_fend (0, then v9_init), xfg_v0 (0: 2);
  msx/v9k/v9view.asm (2) is the scene viewer's, not the game's. The mode (R#6): v9b_over, v9b_open, v9_init and the
  front (msx/v9k/v9front.asm, under msx/far3.asm fisr_rom, which polls P#6 itself and never enters v9_irq).
- **V [TM2F], writes in the drawn area** (FS-A1GT + gfx9000, seed 41; tools/v9k/paltime.py): K4f's walk, 180 s (three
  plays, GAME OVER at 74.73 and 144.40 s, the openings at 91.5 and 161.2 s) 0 in 6,940 frames with writes; the drift lab
  (LAB=90, 160 s, the play's end and GAME OVER at 74.75 s included) 0 in 3,016 frames (TM2E: 92 bytes); N1 0, N2 0, N3
  0 (tools/v9k/tm2c.tcl's runs, paltime armed in each).
- **V [TM2F], no swap or band write out of the play:** from each GAME OVER's switch to the next play's first frame the
  renderer's palette PCs (swap 04C1, bandw and bw_run 04F7-04FB) write only v9_init's 192-byte palette load at the
  front's end (91.50 and 161.17 s; bw_run, in the lines' blanks), never from v9_irq. After the switch: v9b_over's 6
  bytes (GAME OVER's colours, vb_palw), v9b_fblk's 48, then the front's.
- **V [TM2F], GAME OVER's pictures** (N3, + moonsound; 45 dumps every 2 V9990 frames from the switch at 46.029 s, then
  g00.25-g03.75 every 0.5 s; tools/v9990screen.py): the first, the display off, all black (R#15 17, entry 17 black);
  from 0.067 s on every picture black with GAME OVER in READY?'s green (4, 24, 11) and edge (0, 15, 4), 54,117 + 140 +
  15 pixels, the same in all 52 dumps; entries 17, 62 and 63 unchanged. Against TM2E's N3 (tools/v9k/tm2c.py): 155
  pictures identical, 10 differ (g07.75-g10.75, g22.75, g23.25, g35.75, in the name entry's and the attract's
  animation). **I:** a timing phase, not content: GAMEOVER (the display on) comes 5 ms sooner (46.069 against 46.074 s:
  no bands take the clear's time), the front's clock is the same (FRONT 50.180 s in both), and the dumps are timed from
  GAMEOVER; the 10 that differ are exactly those taken less than 5 ms after their request (a front frame before TM2E's),
  none taken later differs.
- **V [TM2F], palline** (tools/v9k/palline.py, `--late 3`): the walk "90 dumps, 1 with a band late; every variant matches
  the plan" (1, 2 and 3 lines late); the drift lab "90 dumps, 2 with a band late; every variant matches the plan".
- **V [TM2F], the bands 2 lines late** (item 3): in the walk (paltime's bursts) MID 46 frames, LOW 9. The holder
  (a per-instruction log of the PCs while P#6's HI waits for the dispatcher, the play's first 0.7 s): v9b_open's
  vo_store (F16: the store's keys sent again after the shutter), its vs_key run from VS_RAM (3D00h) with the
  interrupts off a line at a time: 29 waits of 0.25-0.82 line in the play's first 0.4 s, each with IFF 0. In the walk
  43 of MID's 56 late bursts (a count of first writes 2 lines after the band's line) fall in the three plays' first
  0.75 s; PCM_ISR holds 10, other code 3; LOW's 19: other code. Not shortened: vs_key's runs need the interrupts off
  (v9_irq's VI path sets the VRAM address too), splitting them costs code in v9b_open, and those bands stay within the
  slack (palline clean 3 lines late).
- **V [TM2F], idle** (N1, no key from the reset): S 90.00 IM 2 SP CFA7, S 90.50 IM 2 SP CFA1; 109 pictures identical to
  TM2E's N1. N2: 75 pictures identical (its forced death does not end that game, as in TM2E's N2).
- **V [TM2F], the OPL4** (N3's machine at 93.3 s, the front): FM registers 158 non-zero, 7 channels keyed on; wave
  registers 62 non-zero, 1 keyed on.
- **V [TM2F], the pace** (K4f's walk, tools/v9k/k4f/k4f_log.py): the street (32-46 s) 28.79, ED-209's fight (60-72 s)
  28.67 (TM2E 28.79 and 28.75). **I:** this walk's play is not TM2E's (its GAME OVERs at 74.73 and 144.40 s against
  74.39 and 139.71 s; the random word follows the start-up's timing, v9b_boot's two more instructions); the play's
  code is the same bytes (FAR30's moved by 5), and tm2c's PACE is TM2E's (N2 299, N3 300 ticks in 10 s).
- **V [TM2F], test ROM 24 rebuilt:** V9_TESTID 24, `make rom TAG=24`, `make test` (187 tests OK, 16 skipped);
  ROBOCOP_ARCADE_V9990_test24.ROM SHA-256 0c5f000f17aab19047bf86fa0a102fb330285454a6f935015520d8a20e16ad94; build/msx's
  notes: the GAME OVER item out of "Known missing or wrong", "New since test 23" and the testers' "What to look at"
  (GAME OVER's screen) added, the HUD's room "up to 3 lines late" kept (palline clean in both runs).

### K4i (2026-12-03): map 1's enemies at the arcade's times (stopped at the budget)

- **Runs** (tools/v9k/k4i: k4i_go.tcl logs the gate's refusals, the spawn records queued and let out, the keys and each
  picture's most sprites a line, and replays each hold with its enemy let in at once (k4i_cf); k4i_log.py; k4i_mame.py
  compares entry ticks with MAME 0.289 driven by the port's keys). FS-A1GT/ST + gfx9000 + moonsound; PG, PS the walk
  160 s; SP the user's spot; L1-L3 the cheat lab (CHEAT=1 INVULN=1 TAG=93) 300 s. Stretches as K4h's.
- **V [K4i], before (test ROM 24's code, 0c5f000f):** PG 38 holds; each let in alone on the same keys passed no line over
  16 (38 of 38). Holds/ticks by stretch: PG before 9/98, cross 13/458, after 13/631, fight 0; L1 16/150, 18/700,
  21/1039, fight 2/2832; SP 5/46, 7/207, 4/181. Never came: PG 17 at its GAME OVER; L1 15 and 16 in its two passes.
- **V [K4i], enemies lost before:** the motorcycle's record (msx/bike.asm x_sq_head) reset the street's queue to the bike
  alone, dropping every walker waiting (5 a pass at the user's spot, records 7-11); a full street queue dropped its
  oldest; at ED-209's arrival the street's backlog (L1: 6) waited through the fight and the round ended with it
  queued; 2 up-high records wait for the one up-high slot in every pass.
- **V [K4i], MAME before (L1's keys; the courses part at tick 688):** 32 records both spawned; later than the arcade
  (records, ticks summed, longest): before 9, 310, 130; cross 6, 607, 167; after 4, 3088, 1469; fight 0. 17 records
  the arcade spawned were never let out in that pass (5 the bike's drops, rec0 a prop, rec12 $07 not ported; M1W: rec12 is the traffic light's red lamp, a palette blink since K3t, no object).
- **V [K4i], the margin is needed together:** the street's margin 2 (builds T2, T3): pictures over 16 PG 41 and 16
  (most 21 and 20: camera 621-677 the bike, 5 thugs and RoboCop; 924-938 five walkers, $02, $01), SP 20 and 3, L1 5,
  L3 12. A line rose by 6 after an entry at 14 or less: each hold alone is not needed, but several entries converge on
  RoboCop's line, so G_MARGIN_W stays 6 (K4f's).
- **Code (branch k4i):** V9_HOLD lets the round's opening enemies come at once (2 of SP's 3 'need' holds were the first
  ticks' stale LINECNT); v9g_bike puts the bike at the street queue's head and keeps the walkers behind it
  (G_MARGIN_B 6 while the bike or an explosion is on the street); a full street queue keeps its next record (sp_idx
  back one) instead of dropping one; ED-209's arrival waits for the street's backlog (v9g_edwait: the queue empty and no
  street walker on the window; G_EDCAP 200 ticks); g_edon leaves the street's queue without ED-209's room before
  ED_PH 1. The cheat keys moved to msx/cheatkeys.inc (far19 in cheat builds: the tagged lab's FAR3 was 53 bytes over).
- **V [K4i], after (that code, G_MARGIN_W 6; ROM ffdd330a, not sent):** 0 pictures over 16 in SP, PG, PS, L1, L2, L3
  and TM2F's walk. Holds/ticks: PG 8/72, 12/554, 36/1408; L1 4/36, 6/275, 18/759; SP 4/36, 6/274, 9/362 (more than
  before: the walkers the bike dropped now wait and come). PG's 59 holds each passed no line over 16 alone. MAME (L1's
  keys, taken to tick 1486; the courses part at 669): 43 records both spawned; later: before 13, 1778, 287; cross 9,
  2340, 346; after 11, 3209, 391; not let out 6 (rec0, rec12, 2 up high, 2 field).
- **V [K4i], the blocker: ED-209 never came** in any final run: the camera at CAM_MAX and ED_PH 0 to the run's end (L1-L3
  300 s, PG and PS 160 s). L1's queues: street 0, up high 2, field 2 (the field head waiting 6,645 ticks: two records
  at camera 1536). With the street's margin 2 (T3) ED-209 came at 82 s with the field queue empty. The cap did not end
  it. **I:** its counter (ED_PH+2, ed_cnt's high byte) is rewritten before ED_PH 1, or ED-209's arrival waits on the
  two field records (ED-209's room reserved for the field queue at CAM_MAX while the street's walkers fill the lines).
  Not isolated within the budget: **test ROM 25 was not made.**
- **V [K4i], pace (k4i harness, PG):** 46-60 s 27.79 pictures a second (test ROM 24: 28.14); 75-87 s 24.00 (28.33,
  where test ROM 24 was in the fight with the backlog held; here the street's end with it in). Not TM2F's harness.
- **V [K4i], idle, OPL4, tests:** no key from the reset (the uncapped build): IM 2, SP CFAF at 90 s; the OPL4 found and
  playing (9,314 FM and 135,431 wave port writes by 90 s). make test: OK (16 skipped).
- **Next:** take ED-209's wait back to test ROM 24's (et_wait's g_edwf call, g_edon's and v9g_more's street change),
  keeping the opening, the bike and the full-queue changes (0 over 16 up to CAM_MAX), or count the wait in a free byte of
  the gate's block and find the field records' part; then the fight in each run, the pace in TM2F's harness, test ROM 25.

### K4j (2026-12-03): ED-209's arrival wait, map 1's characters, test ROM 25 (stopped at the budget)

Branch k4j (scratchpad clone SP/v9k/k4i), from k4i's df0d680. Stopped at the budget: **test ROM 25 built but not sendable**
(the cheat lab L1/L2: 6 pictures with a line over 16, 10.6 s into round 1's second pass; cause not isolated).

- **V [K4j], the cause** (C_L1: K4i's lab ROM, L1's keys, 110 s, tools/v9k/k4j/k4j_go.tcl's write watch): at tick 784 (the camera's
  end) v9g_edwait's `inc (hl)` (PC B604) wrote bm_on (ED_PH+2) 1; ED_PH stayed 0 to the end. bm_on was then written only by
  13 crates' explosions (2 at AE31, bm_tick taking a request; 3 at A659/AE72; 0 at AFD4), each followed one tick after its
  end by B604's 1: et_wait (and the cap's count) ran only in those ticks. bm_tick treats 1 as none (it takes requests) and
  the renderer draws the explosion at bm_on 2 only: no stray picture, the 13 explosions were requested ones. Fixed builds:
  bm_on written 0, 2 and 3 only in every run.
- **The counter:** g_edw, a word at 3FF4h (page 0's RAM past V9_MARK's 4 bytes; g_edk 3FF6h the case). Nothing else names
  3FF4h-3FFFh (grep); the write watch over every run (PG, PS, SP, L1-L3 300 s) saw only msx/game.asm's round opening
  (408F-4095) and v9g_edwait (B5D6, B621, B627). Cleared at the round's opening and at ED_PH 1.
- **G_MARGIN_B removed** with its g_bot writes (g_over's C 11 for the street either way).
- **Code:** ED-209 waits for the street's queue and no walker on the street (K4i's test), its room kept from ED_PH 1 for
  every queue (K4i: from the camera's end for the queues up high); the up-high queue's ledge walkers ($01 4, $1D 2) take
  free crowd slots on map 1 (msx/enemies.asm xs_up); G_EDCAP 360 counted ticks. A first try waited for every queue: record
  48 (a gunman up high waiting for room) kept ED-209 away until RoboCop died.
- **ED-209's arrivals** (final build): PG and PS by the cap at 87.7 and 87.9 s (the street's queue empty, walkers still on
  the street; RoboCop died in the fight at 101 and 108 s, as test ROM 24's at 94 s); L1, L2 by the cap twice; L3 by the
  cap, then by the backlog's end (302 ticks). With the cap at 600 (build K) PG and PS reached GAME OVER at 102 and 105 s
  before ED-209 came (the walkers on the street kill RoboCop; the count pauses during explosions).
- **Lines over 16:** final build PG 0 (most 15), PS 0 (15), L3 0 (15), **L1 and L2 6 (most 18): 176.2 s line 174 (17), 176.2 s line 172 (18), 176.3 s line 172 (17), 176.3 s line 172 (17), 176.5 s line 172 (17), 176.5 s line 172 (17)**,
  10.6 s into round 1's second pass (the stage's clear at 152.4 s, the restart at 165.6 s), not at ED-209: not isolated
  (build K's L1, whose second pass began at 179.3 s, had none); SP (build K: the same play before the camera's end) 0. Build K (cap
  600): 0 in all (most 16). TM2F's walk: not counted by its harness.
- **The never-let-out records** (MAME 0.289 on K_L1's keys): rec0 $19 a prop (on the screen ticks 1-35, gone 92): not a
  character. rec12 $07 the window gunman, not ported (spawn 147 at 824,304; on the screen 147-309; gone 685): a step of its
  own. (Corrected by M1W: rec12 is not a gunman but the traffic light's red lamp, obj_07, K3r/K3t; this edition shows it
  as a palette blink since K3t, with no object in the slots, so the comparisons count it as never let out.) rec31, rec34 ($01 4, the ledge): the arcade has three at once (records 30, 31, 34: on the screen 580-1159, 596-1125,
  612-1936); now let out at ticks 593 and 609 (the arcade's 594, 610). rec45, rec48 ($02, gunmen up high; the arcade's
  spawns 736 and 752, on the screen to the round's end): rec45 comes at the camera's end (tick 918: queued late behind the
  full street queue's stall, K4i's no-drop rule); rec48 waits for room (14 a line with margin 3: the ledge's walkers and the
  other gunmen up high) and never came in any pass.
- **MAME, entry ticks** (L1's keys to tick 1486; courses part at 661): records both spawned 46 (test ROM 24: 32); later than
  the arcade (records, ticks summed, longest): before 13, 1782, 288; cross 9, 2394, 323; after 12, 3387, 346; fight 0
  (test ROM 24: 9, 310, 130; 6, 607, 167; 4, 3088, 1469). Not let out: 3 (rec0, rec12, rec48; test ROM 24: 17).
  k4i_mame.py's fight stretch began at MAME's camera 1792, never reached: fixed to 1536 (no record spawns there).
- **Holds/ticks by stretch** (before, cross, after, fight): test ROM 24 PG 9/98, 13/458, 13/631, 0; L1 16/150, 18/700,
  21/1039, 2/2832; SP 5/46, 7/207, 4/181. Final: PG 7/58, 12/557, 35/1436, 0; L1 10/89, 13/556, 33/1368, 0; SP (K) 4/36,
  6/277, 9/325.
- **Characters that never came** (held at their round's end): test ROM 24 PG 17, L1 15 and 16; final PG 1, PS 1, L1 1 and
  3 (2 walkers still queued at the cap, and rec48), L3 1, SP 0.
- **v9check:** every burst dump is flagged, as in K4i's F_PG and F_L1 (24 of 24): PG 16 of 30 and L1 22 of 33 by swap_px
  alone; the others not broken down (budget). **paltime** (TM2F's walk, final ROM): 0 writes in the drawn area.
- **Pace: not measured reliably.** k4f_log.py's window arguments did not apply in this harness; the picture log gives PG's
  fight (90.3-100 s, RoboCop's death within it) 10.7 pictures a second against test ROM 24's 28.8 (73.5-83.5 s, a clean
  fight): to be measured in TM2F's harness before any sending.
- **Idle and OPL4:** the final chain's idle run stalled (its wrapper did not arm in the reused session); K4j's first build
  (the same idle path): t 90.00 fm 9314 wave 135431 im 2 sp CFAF pc C7B1. make test: 187 OK, 16 skipped.
- **V [K4k], the lines over 16 (K4j's 6, L1/L2 176.2-176.5 s, lines 172-174):** RoboCop 2, the motorcycle ($05) 4, four
  street thugs ($2B: 2 lying 4 wide, 2 standing) on those lines; no ledge walker. The gate let record 9 in at tick 2744
  with 10 on line 172 (margin 6) while the motorcycle was in its jump over RoboCop (msx/bike.asm b5_jump, en_air), its
  cells 45 lines higher; it landed at tick ~2755 (+4) and the count rose to 19-22 with no entry. The fix: g_live counts
  an object in the air also where it lands (G_GND, map 1's street y 479: the jump, a walker's jump, a gunman's fall).
  The exact K4j run did not replay in a new session (the courses part at tick 647), so the cause was read from K4j's
  own logs (N_L1's R and O lines) and the bike's slot traced in a replay (ISO).
- **Code (branch k4k):** K4j's v9g_edwait, g_edw, g_edk and G_EDCAP removed; g_edon test ROM 24's (ED-209's room from
  the camera's end, every queue); ED-209's entrance (msx/ed209.asm et_come at count 15 -> v9g_edin): waits while its
  V9_EDENV most a line with the window's content (last picture's counts, live enemies, landings; no shells, no deaths'
  rooms, g_nof) passes 16 on a line, G_EDIN 150 ticks at most, counted in g_edin (3FFBh). The street's records beyond
  its full queue wait apart (sp_ap, 7 places at 3FF4h, v9g_full; g_join from v9g_more, lowest index first, the camera
  of the join) and the spawner goes on. Two dead ends on the way: one place apart (a second street record held the
  spawner: records 45, 48 never came); fx_far spends BC (the street records' cameras went to queue 2's words).
- **V [K4k], runs** (build b45d8de; FS-A1GT/ST + gfx9000 + moonsound; tools/v9k/k4k/k4k_go.tcl): pictures over 16:
  0 in PG (most 16), PS, L1, L2, L3 (300 s, 3 passes, most 15), SP and TM2F's walk.
- **V [K4k], ED-209** (ticks from the camera's end to ED_PH 2; test ROM 24: 64): PG 216 and 219 (its entrance's 150,
  the bound); PS 64 (0); L1/L3 75 (8), 68 (0), 219 (150); L2 217, 214 (150, 150). **I:** the entrance check is
  conservative: its refusals read 21-25 on window line 172 (V9_EDENV's most of any frame), yet every entrance at the
  bound showed no line over 16; ED-209 walks in from x 1856, off the view. Next: its first pictures' own cells.
- **V [K4k], records** (first pass): 31 and 34 at 585-589 and 601-605 (the arcade's 594, 610); 45: PG 728, L2 750, L1 1937
  (after the fight; the arcade's 736); 48: PG 736 (the arcade's 752), else waits for room to the round's end.
- **V [K4k], never came** (queued at the round's end): PG 8, PS 10, L1 9 and 9, L2 9 and 9, SP 0 (test ROM 24: PG 17,
  L1 15 and 16; K4j: 1-3): the street's backlog at the camera's end waits through ED-209's fight (its room kept).
- **V [K4k], MAME** (X_L1's keys to tick 1486, courses part at 652): 32 records both spawned; later than the arcade
  (records, ticks summed, longest): before 13, 1732, 244; cross 5, 1053, 299; after 2, 95, 48; fight 0; not let out 17
  (test ROM 24: 9/310/130, 6/607/167, 4/3088/1469, not let out 17; K4j: 13/1782/288, 9/2394/323, 12/3387/346, 3).
  Holds/ticks by stretch (before, cross, after, fight): PG 6/85, 12/469, 19/863, 0; L1 11/84, 17/800, 25/1131, 4/5171;
  SP 4/36, 6/275, 9/325.
- **V [K4k], v9check** (the same bursts on test ROM 24 and 25, the same harness): every dump flagged by swap_px in both;
  dumps with another fault: PG 3 of 30 (24: 6 of 30), L1 0 of 33 (24: 3 of 33). Not matched dump by dump (budget).
- **V [K4k], paltime** (TM2F's walk): 0 writes in the drawn area. **Idle** (fresh session, no key, 90 s): IM 2, SP
  CFAF; the OPL4 found and playing (9,314 FM, 135,431 wave writes). make test: 187 OK, 16 skipped.
- **V [K4k], pace** (pictures a second from the 0.5 s samples): TM2F's harness, the street 32-46 s 27.93 (test ROM 24
  28.79), 60-72 s 23.92 (28.67), the fight 74-86 s 23.42; the k4f harness PG against test ROM 24's run: 60-72 s 24.33
  (27.42), 74-86 s 27.00 (28.25). **I:** more walkers on the window at the street's end (none dropped, the ledge's three,
  the kept backlog) and the gate's landing count; not broken down (budget).
- **Test ROM 25:** V9_TESTID 25, `make rom TAG=25` (b45d8de); ROBOCOP_ARCADE_V9990_test25.ROM SHA-256
  531a40c0362e00f870340fc94600dbcc7d0c3e34e567beb5080657851ddf3419, its notes and tcl in the clone's build/msx (notes revised:
  New since test 24, Known missing or wrong). The main thread reviews them; the pace drop and ED-209's conservative
  entrance are open.
- **Test ROM 25:** V9_TESTID 25, `make rom TAG=25`; ROBOCOP_ARCADE_V9990_test25.ROM SHA-256
  04a44417b66367a906ec1b59c04e38dc9def6388e239b0aed2843fc71aa890a9 and its 3 files in the clone's build/msx (notes drafted,
  "New since test 24" and "Known missing or wrong" updated). **Not sendable** until L1's lines over 16 in the second pass are explained and fixed and the pace is
  measured; in normal play ED-209 still comes by the cap with walkers on the street (the arcade: none in its fight; how
  it clears them not found).

### K4l (2026-12-03): ED-209's arrival by its own cells, the pace measured and partly recovered, test ROM 26

Branch k4l (scratchpad clone SP/v9k/k4i), from k4k's 0b6db32; not pushed. Runs in SP/v9k/k4l_runs (W_* test ROM 26 and its
lab, W_TW2 the same code with ID 25; P24/P25, R*/T* the profiles); builds SP/v9k/k4l_b0 (test ROM 25's code), k4l_b2 (ID 25),
k4l_b3 (test ROM 26).
- **The profile** (tools/v9k/k4l: k4l_prof.tcl samples the R800's PC every 0.2 ms of emulated time in TM2F's walk, with
  each picture's sprites and records and each full gate evaluation; k4l_prof.py names the samples by routine and part;
  k4l_pace.py the pictures and ticks a second). **V [K4l], 60-72 s, ms a picture, test ROM 25 / 24:** the renderer 17.07 /
  17.20 with 63.1 / 74.2 sprites and 16.8 / 17.4 records a picture; the gate 10.69 / 0.79; the enemies 5.69 / 4.87; the
  interrupts and sound 5.42 / 4.71; the scroll 0.08 / 3.37; all 41.8 / 34.8 (23.92 / 28.76 pictures a second). At 32-46 s
  the gate 9.76 / 5.54. **V:** one full evaluation of a waiting head a tick (queue 0, the street's, in 391 of 391 ticks at
  32-46 s; queue 2, the field's, in every tick at 60-86 s), each about 10 ms; its band adds (16 lines a cell) 2.8 ms of it.
  **I:** the loss is more work for the same characters (heads that wait through the street's end and ED-209's fight, which
  test ROM 24 dropped), not more characters: test ROM 24 drew more sprites a picture there. (The renderer's samples in the
  first runs were lost to pc_in_slot's "true" in a %d: fixed, T25/T26 have them.)
- **Code:** ED-209's arrival (v9g_edin, gi_x): its arrival picture, standing at x 1856 from count 16 to its first stride,
  has its leftmost cell of any frame, gun and smoke at V9_EDLX (-61, tools/v9k/mkv9game.py) from its feet: wholly right of
  the window at CAM_MAX (screen x 259), it puts no cell there and comes at once; its cells come onto the window with its
  strides, the queues' heads kept off its lines (g_edon); else K4k's count. The gate's counts as differences in GWORK
  (g_band +d at a band's first line, -d after its last; g_lines, g_edadd, gi_env add each line's change; g_over and gi6 sum
  them up): every line's count the same mod 256. g_pv 3FFDh. V9_TESTID 26.
- **V [K4l], ED-209:** ED_PH 2 at count 64 with no wait (63 ticks from the first logged tick at the camera's end) in every
  first pass: PG, PS, L1, L2, L3; g_edin 0 at every arrival, the second passes' too.
- **V [K4l], pace** (TM2F's walk, the same ticks as test ROM 25's stretches): the street (ticks 169-560) 28.93 pictures a
  second (test ROM 25 27.93, test ROM 24 28.79); its end (ticks 923-1210) 24.26 (23.92, 28.70). The fight: the walk's
  RoboCop dies in it before 74 s (test ROM 24's too); the k4f harness PG: 60-72 s 26.75 (24.33, 27.42), 74-86 s 22.75
  (27.00 with ED-209 at 77.9 s, 28.25).
- **V [K4l], lines over 16:** PG 0 (most 16), PS 0, SP 0 (most 15); **L1 4, L2 5, L3 4 (most 18): 150.13-150.47 s, lines
  172-174, round 1's second pass at camera 589-621** (street records 13, 8 and 9 let in at ticks 2632-2649, the motorcycle's
  scene; K4j's 176.2 s case was there too). Not isolated: the earlier ED-209 ends the first pass at 139.7 s, so the second
  pass runs another course than K4k's. TM2F's walk: not counted by its harness.
- **V [K4l], never came:** PG 8, PS 8, L1 8 and 8, L2 8 and 8, L3 8 and 8, SP 0, TM2F's walk 0 (K4k: PG 8, PS 10, L1 9 and 9,
  L2 9 and 9, SP 0). Holds/ticks by stretch (before, cross, after, fight): PG 8/72, 12/574, 18/779, 0; L1 11/83, 18/835,
  26/1183, 2/3101; SP 4/36, 6/268, 9/330 (K4k: PG 6/85, 12/469, 19/863, 0; L1 11/84, 17/800, 25/1131, 4/5171; SP 4/36, 6/275,
  9/325). MAME not run again (budget).
- **V [K4l], v9check** (K4k's bursts): every dump flagged by swap_px, as test ROM 25's. Other faults: PG 3 dumps at 87.0 s,
  store_bad 224 (keys 256-258), the fault test ROM 25's PG has at 95.0 s (ED-209's fight); L1 3 dumps at 150.0 s with canvas
  54 (counted, not a mismatch). No new kind of fault.
- **V [K4l], paltime** (TM2F's walk, test ROM 26): every palette write in the lines' horizontal blanks (75-285 clocks after
  the picture's end; the blank 60-288): 0 in the drawn area. **Idle** (no key from power-on, 90 s): IM 2, SP CFAF; the OPL4
  found and playing (9,314 FM, 135,431 wave writes). make test: 187 OK, 16 skipped.
- **Pictures against test ROM 25: not matched tick by tick.** The walk's dumps are taken at fixed times and the faster
  pace moves the ticks: 6 of 90 identical (24.0-31.5 s), the rest at other ticks. The holds differ too (TM2F's walk 38/1527
  against 40/1468): a decision reads the last picture, and the pictures fall on other ticks. **I:** the gate's sums are the
  same by construction; a tick-matched comparison needs dumps by tick.
- **Options left for the pace** (the waiting head's evaluation, about 8 ms a tick now): count each live enemy's lines
  from a per-record table of its cells' first lines instead of walking its cells; skip the quick refusals' far calls
  (v9g_gate is called for every free slot, about 0.7 ms a tick: a g_ref test in msx/enemies.asm g_hook, 4-6 bytes of main
  code); decide a waiting head every second tick (later entries by a tick at most: not exact).
- **Test ROM 26:** V9_TESTID 26, `make rom TAG=26` (9356155); ROBOCOP_ARCADE_V9990_test26.ROM SHA-256
  09001f854a768fe95bf7f58c211329d234ec3cd5f79849c0d926179f311037e7, its notes and tcl in the clone's build/msx (New since
  test 25, Known missing or wrong, the testers' Speed line). **Open before sending:** the labs' 4-5 pictures over 16 in
  round 1's second pass.

### K4m (2026-12-03): the motorcycle's scene closed by each enemy type's room, the gate's cost cut, test ROM 26 rebuilt

Branch k4m from k4l (8b2942d); the code is 098c229; not merged.

- **V [K4m], the cause:** in msx/v9k/v9gate.asm `G_GND: equ G_EDY` stood before G_EDY's definition, and z80asm assembles
  an equate naming one defined further down as 0 (gl_one's `ld de,G_GND` was `11 00 00`). K4k's landing count never
  worked: an enemy in the air or dying was counted only where it was. L1's case (round 1's second pass, ticks 2632-2649,
  cameras 589-621): the motorcycle (record 13) and thugs 8 and 9 came with line 172 predicted at 4, while the bike was in
  its jump (lines 76-155) and two thugs were flung up (lines 88-160); at ticks 2670-2679 lines 172-174 showed 17-18:
  RoboCop 1-2, the landed bike 5-6, the two thugs falling and lying 3-4 each, two more thugs 2 each. The death room also
  went on the current frame's lowest band only, and frames lower than the first (the bike's lines 134-197) were missed.
- **V [K4m], the fix:** `G_GND: equ 479`, with an assembly-time check against G_EDY. Each enemy's room comes from its
  type's envelope (V9_ENVT in the head bank, made by tools/v9k/mkv9game.py: the most cells a line over every picture of
  the type, as an upper bound of at most 6 pieces; $0E's merged into $05's), counted where the enemy is and, when it is
  above the street and in the air, dying or within 64 px of it, on the street too; the waiting head and the motorcycle
  ahead by the same tables. The per-cell walk (g_pic, g_rec, g_span, g_cells, g_feet) is no longer called.
- **V [K4m], the sweep** (tools/v9k/k4m: k4m_go.tcl logs each "it comes" decision's per-line prediction and every
  picture's line counts and objects; k4m_sweep.py compares them): 16 courses from power-on (as good as savestates here:
  the runs are deterministic and map 1 reads no random word, so the courses differ by their keys), five key variants
  (later steps, jumps, standing and firing, backing up) in each of round 1's three passes, plus the plain walk. 15
  crossed the motorcycle's scene (19 crossings, 1088 pictures with the bike, most 13 on a line): **0 pictures over 16**.
  The same courses on K4l's code: 5 pictures over 16.
- **V [K4m], left to the margin:** 108 decisions had a line where the following pictures showed more than predicted
  (most 7): RoboCop's own moves (3-5 cells), the props (C760, FF02, FF03), the shots and bullets, the bike's wheels ($06)
  and explosions in the crowd's slots ($0E). The street's margin (6) covered them in every course. RoboCop's room is not
  modelled (his entries in the picture carry no reliable object id). A second sweep, chained after the idle job, ran
  with that job's procedures (no keys, no decision log): discarded.
- **V [K4m], the gate's cost:** besides the tables, a queue refused in this tick waits before the pushes (g_ref,
  g_rtk). TM2F's walk (k4l_prof): 6.16 ms a picture at 32-46 s (K4l 9.76, test ROM 24 5.54), 0.63 at 60-72 s (K4l
  10.69, test ROM 24 0.79).
- **V [K4m], the pace** (pictures a second; K4l and test ROM 24 in brackets): TM2F's walk 29.93 at 32-46 s (28.93,
  28.79) and 29.00 at 60-72 s (24.08, 28.70); PG 28.58 at 60-72 s (26.75, 27.42) and 25.92 at 74-86 s, ED-209's fight
  (22.75, 28.25). Intervals (mean, sd, max, ms): the walk at 32-46 s 33.5, 5.0, 57.0 (test ROM 24 34.7, 5.9, 72.3), at
  60-72 s 34.4, 10.4, 85.7 (34.7, 10.5, 89.7); PG's fight 38.5, 12.1, 102.8 (K4l 36.9, 13.4, 108.1).
- **I [K4m], PG's fight is not the waiting heads:** no queue waits in it (holds 0), so turns would not help; its cost
  lies elsewhere. Open: profile the fight.
- **V [K4m], verification (k4m_b2, the same bytes as test ROM 26):** lines over 16: 0 in L1, L2, L3 (300 s, most 16),
  PG, PS (160 s, most 14), SP (most 14) and the sweep; TM2F's walk is not measured by line (its run logs no line
  counts). ED-209: count 64 (63 ticks after the camera's end) at every run's first arrival; its entrance waited 0 at
  every arrival. Never came: PG 9, PS 9, L1, L2 and L3 9 and 8, SP 0, TM2F's walk 0: **one more than K4l's at round 1's
  first end** (a queue-2 head queued at camera 1477). v9check: swap_px (every run, as K4l's), store_bad (PG 3 dumps,
  the walk 9), canvas (the walk 13): K4l's kinds, none new. paltime: 0 writes in the drawn area (0 of 6354 frames).
  90 s with no key from a fresh power-on: IM 2, SP CFA1-CFC3. The OPL4 found and playing (FM 9314 and wavetable 135431
  writes by 90 s). make test: OK (16 skipped).
- **I [K4m], the extra one that never came:** the landings and deaths now counted keep the street's lines full longer
  near its end; a smaller street margin would let it in, but the margin is what covers the unmodelled 7 above. The
  main thread's call.
- **Test ROM 26:** rebuilt from 098c229 (`make rom TAG=26`, `make test`), SHA-256
  e1cb5e1d030022caf68bc48d21dffac28fef788d3a9c3fa26ae4da38497b67fc; its notes updated in the clone's build/msx (not
  sent).

### TM3A (2026-12-03): every V9990 and OPL4 access against the reference game's; the play's palette with no write during the picture

Sources: **[TM3A]** build/archive/tm3a/tm3a.md (git-ignored); tools/v9k/tm3a/ (tm3a_io.tcl, tm3a_go.tcl, iocmp.py,
oplpoll.py, palcount.py).

**The runs:**
- openMSX, FS-A1GT + gfx9000 + moonsound.
- Every access to 60h-6Fh, C4h-C7h and 7Eh-7Fh, with P#5's VR/HR at that access:
  - P: the picture;
  - H: the horizontal non-display period;
  - V: the vertical one.
- O1, test ROM 26 with K4f's walk (100 s): power-on, the front, the opening, the car's, the light's and the street's
  cameras, ED-209's fight, GAME OVER's switch.
- O2, test ROM 26 with no key (75 s).
- REF, the reference game (110 s): power-on, its title and attract, its play (its V9990 dump at 109 s shows it;
  rendered in the scratchpad only).
- Not traced: our name entry (the front's code).

**V [TM3A], the reference game:**
- **The palette:** written only in the vertical blank (its line interrupt at 227), or with the display off at power-on.
- **The line interrupt:** IL is written once (227).
- **The mode:** R#6 05h (P1) from power-on through title, attract and play.
- **Resets:** P#7 at power-on only (two set-ups).
- **VRAM reads:** only its detection's two.
- **Interrupts:** R#9 IEV, IEV+IECE, IEV+IEH+IECE.
- **P#5:** about 15 reads a frame in play.
- **VDP commands:** LMMM, LMMV and BMXL, issued during the picture too.
- **VRAM writes through P#0:** during the picture too (about 257 a frame).
- **The scroll registers:** in the vertical blank.
- **The OPL4:** 1-3 status polls (C4h) before every wave register access in play; FM writes in play with no poll,
  timed.

**V [TM3A], the differences of test ROM 26 (12 of 19 kinds):**
- **The palette in the true horizontal blanks:** the bands, 110-185 bytes a frame; v9_init's load 3 a line. **0 during
  the picture.**
- **R#14 during the picture:** 5-6 a frame.
- **IL rewritten 3-5 times a frame:** 27, 55, 119, 183, 227.
- **P#5 polls:** 390-600 a frame in play, mostly during the picture; 1,100-1,150 in the front.
- **P#7 reset at each round's set-up.**
- **B modes for the front (81h), the opening and GAME OVER (82h).**
- **VRAM reads:** the front about 10 a frame, the opening about 715.
- **The palette read** (TM2C's entry 48).
- **R#9 without IECE.**
- **R#8 and R#15 rewritten every picture.**
- **The OPL4's wave registers written with no poll in play:** 170 of 204 addresses, all 204 data.
- **FM array 1 used in play.**

Already the reference's: the commands, P#0's writes during the picture, the scroll registers, 6Fh, no register
read-back, the FM timing, the wave-RAM upload with no poll, the set-up (TM1, TM2B).

**V [TM3A], the play's colours with one palette a picture** (palcount.py on this commit's build/v9k; identical to test
ROM 26's):
- **The HUD:** 18 colours.
- **The characters:** 30. Banks 2-3: every entry used by their arcade palettes. The HUD shares 3 colours with them.
- **The layers:** 9-32 colours a picture.
- **971 of map 1's 1,281 cameras need more than 60 colours** (64 entries, less each bank's transparent 0):
  - the car's 256-335: 70-72;
  - the light's 545-847: 68-76;
  - the street's 513-544, 848-1020 and 1153-1535: 61-73.
- **Layer A needs more than its 15 entries** at 5 car cameras (16) and 191 light cameras (16-18).
- **Within 60 by count:** 336-512, 1021-1152 and 1536 (ED-209's fight). Their fit by bank is not shown: the HUD's cells
  mix black with its own colours.

So **no allocation keeps every colour with no palette write during the picture**. No previews were made (the user's
update: zero colour change).

**I [TM3A], what would keep them:**
- the bands in the true horizontal blanks (test ROMs 23-26), the only way to show more than 60 colours a picture;
- or a per-picture allocation where the count fits, with the bands elsewhere.

R#13 switches and moving HUD pieces into the layers do not change the count.

**I [TM3A], the plan:**
- **Without the user's choice:**
  - P#7 only at power-on;
  - the OPL4's wave registers polled in play;
  - R#8 and R#15 written on change;
  - LMMM copies instead of VRAM reads;
  - v9_init's palette in the vertical blank;
  - the front, the opening and GAME OVER in P1, pixel-identical (checked with tm2c.py);
  - TM2C's palette read kept.
- **The bands:** the user's choice, against the testers' reports on test ROM 24's horizontal-blank writes.
- **The pace without the bands:** about B1's 29.64 and 29.08 pictures a second (TM2A, TM2E). The logic ticks do not
  change.

### TM3B (2026-12-03): the reference game's ways where nothing seen or heard changes (TM3A's plan A); test ROM 27

- **Code (branch tm3b):**
  - **#5, the soft reset at power-on only:** msx/v9k/v9boot.asm vb_init takes A (1 from v9b_boot's power-on path, 0 from
    v9b_fend: the front's end after the story, after each GAME OVER and after round 1's end). With 0 it writes no P#7: a
    command still running ends first (P#5 CE, capped at 65,536 reads), then v9_init's R#6-R#28 (rg_p1) rewrite the
    state with the display off. P#F 0 and the nibble table moved from v9_init to vb_init (the renderer had 2 bytes
    below OVL0; 5 now).
  - **TM2C's rule, now:** the power-on reset is the only one; vb_init reads entry 48 after v9_init at both calls; with
    no later reset tiny9990's read entry stays 48 (the second read reads the same entry).
  - **#11:** msx/opl4/player.asm wv_w calls wv_bz before each of its two accesses: C4h bits 1-0 polled clear (op_s4),
    okc2's deadline (200 counts of the system timer, 782 us); past it op_fix is set (fixed waits from then on, as
    oi_bz). The FM writes unchanged.
  - **#10:** v9_irq writes R#8 only when v9_r8 (VARS9+47, new; v9_round stores 02h, v9b_open's end 82h) is not 82h, and
    R#15 only when v9_r15 is not 0.
  - **v9_init's palette:** 192 bytes by OTIR from R#14 0 right after rg_p1 (the display off), not bw_run's 3 a line.
  - **#7:** no read replaced (below).
- **The method:** tick-locked walks (SP/tm3b_work/go.tcl; tools/v9k/tm3b): K4f's runs (seed 41, FS-A1GT + gfx9000 +
  moonsound, START at 10 s), but in the play each tick's input is set at msx/input.asm ri3 from the tick's number
  (right, right+fire every 6 ticks, a jump every 25th), so a build whose timing moves sees the same keys at the same
  ticks; every V9990/OPL4 access logged (tm3a_io.tcl); a V9990 frame (rg_dump9, its bands) after the upload of each
  picture whose tick is a multiple of 30; the logic's bytes E020h-E03Fh each tick. Test ROM 26 (e1cb5e1d) against
  TM3B's lab (V9_TESTID 26, 1711353d); test ROM 27 differs from that lab in 4 bytes (banks 29 and 59: the number).
- **V [TM3B], the play identical:** the walk (200 s: three plays, two GAME OVERs, two restarts) and the cheat lab
  (CHEAT=1 INVULN=1, 300 s: round 1's end twice, three plays): every play starts at the same moment in both builds;
  ticks 1595/1595/56 and 2392/2392/1739, the logic's bytes identical at every tick; 95 and 193 frames rendered
  (tools/v9990screen.py, bands included) all identical. The raw dumps differ only in sprite cells not on the picture
  (2-17 bytes: the next picture's cells being sent) and once R#0-R#1 (the write address).
- **V [TM3B], the sound:** from the first play on, each of the 206 OPL4 data registers' write sequence identical
  (values and order). Before the play one note more in FM A4h/B4h at 26.0 s (the walk's first keys in the story: the
  title tune's phase, I below).
- **V [TM3B], the new ways (io.txt):** P#7 written at 7.44 s only (test ROM 26: also at each front's end, 38.28,
  116.27, 194.05 s); R#8 never written by v9_irq in play (test ROM 26: 3,245 times), R#15 once a play (3,245); the
  palette's set-up load 192 bytes at once from v9_init's OTIR with the display off, 441 of its 768 writes (4 loads) in
  the picture's period, as the reference game's power-on load (142 of 624 there); every play palette write in a blank
  (0 in the picture, as test ROM 26); 960 wave accesses from wv_w in the walk (1,620 in the lab), each after a C4h read
  with BUSY and LD clear.
- **V [TM3B], the OPL4 poll's cost:** a phrase's key-off to key-on 547 us mean in test ROM 26, 823 us now (+276 us
  mean, +368 most: about 27 us a polled access in openMSX, the code read from the ROM); 80 phrases in 200 s (0.007 a
  frame), so about 2 us a frame on average and 0.37 ms in a frame with a phrase.
- **V [TM3B], the forced BUSY** (op_s4 and okc2 forced to 03h, tools/opl4/oplforce.py; 110 s): the play went on; its
  23 wave registers' and 183 FM registers' sequences equal the normal run's over the same span.
- **V [TM3B], the front** (tools/v9k/tm2c.tcl, game mode, + moonsound): 76 pictures identical, 9 differ (d013.0-d017.5,
  28-46 pixels): the high-score table's and the story's typing one character ahead, the same text. START 15.000,
  READY 27.919, PLAY 30.940 s and PACE 300 in both. **I:** the power-on set-up is about 3.8 ms shorter (the palette at
  once), so the front can start a V9990 frame earlier; its typing then leads by a frame until START. The old run's
  forced death did not end its game (as TM2F's N2), so GAME OVER's dumps exist in the new run only; GAME OVER's path is
  covered by the walks.
- **V [TM3B], idle** (a fresh session, test ROM 27, no key 110 s): S 90.00 IM 2 SP CF9B, S 90.50 IM 2 SP CFA3. The
  OPL4 at 110 s: FM registers 111 non-zero, wave registers 58, 1 keyed on. No OPL4 (FS-A1GT + gfx9000): PACE 299, GAME
  OVER at 41.0 s. No V9990 (FS-A1GT): "NO V9990 (GFX9000) FOUND AT I/O 60H. THIS EDITION NEEDS AN MSX TURBO R WITH A
  V9990."
- **V [TM3B], the pace** (k4f_log.py on the walks): 55-68 s 28.92 pictures and 28.85 ticks a second, 80-98 s 27.50 and
  27.44, 135-150 s 28.87 and 28.87, in both builds.
- **#7, for TM3C (no read replaced):** none has a RAM/ROM source or a VDP copy giving every picture the same:
  - the front (msx/far3.asm through msx/v9k/v9front.asm fv_inird, 24,360 reads in a walk): td_row reads the picture's
    row under a line of text to merge the glyphs' pixels (an LMMM with TP from an off-screen strip could do it);
    bp_rows keeps the 8 bytes under the story's cursor (an LMMM copy could keep them);
  - the opening's compositor (msx/v9k/v9comp.asm, 1,000 + 41,472 + 325,632 + 23,040 reads a round): the sprite table
    (SATBUF holds it, but in V9_SEG while VO_SEG is in page 0), the name rows, the patterns' lines and the sprites' cells
    of the P1 picture, only in VRAM whole; 4-bit P1 data into 8-bit B lines is no LMMM's work. Gone when the opening
    shows P1 itself (TM3C).
  - the detection's 2 reads stay (the reference's way).
- **Test ROM 27:** V9_TESTID 27, `make rom TAG=27`, `make test` (187 tests OK, 16 skipped);
  ROBOCOP_ARCADE_V9990_test27.ROM SHA-256 24e26524aea9fa8afe19bacb0667499d30a1fef119a47efa688dce84d533add4; its 4 files in
  the clone's build/msx, "New since test 26" in the notes (for the main thread's review).

### TM3D (2026-12-03): the play's palette with no write during the picture: the allocations, every colour that changes, and previews

Branch tm3d (clone SP/v9k/tm3d, from main 9726fa1). No change to msx/. Tools: tools/v9k/tm3d/ (tm3d_lib.py: map 1's
colours by camera and element, the dumps rendered with each pixel's source; alloc.py: allocations A, B and C;
preview.py: the previews and swatch sheets; tables.py: the tables below). Previews: build/archive/tm3d/preview/.

**In short.** No allocation keeps the arcade's colours. Each one changes colours that test ROM 26 (and test ROM 27,
whose pictures are identical) shows as the arcade does:
- **A, the HUD gives way:** the scenery stays, except 4 front colours and 7 back colours (the traffic light's, the car's
  red, and 4 back greys that merge with them). The HUD changes 31 colours in its 8 elements. Three of them read as
  other colours: TIME's yellow becomes green (dE 58.5); the ENEMY bar's magenta becomes grey (dE 77.7); the POWER
  bar's light blue becomes dark blue and its cyan white (dE 37-61). Lost colours: at most 26 in one picture (3 of them near-invisible, dE under 3: the HUD's black,
  white and dark red as the characters' (1,1,1), (27,27,27) and (12,1,1)). It changes 2.8-9.2 % of a picture's pixels.
- **B, the scenery gives way:** the HUD stays exact and takes 20 entries. Layer A keeps 7 entries of its own and layer B
  only 3. 14 front colours and 32 back colours change (worst dE 31.8 and 39.9): the signs, the bricks, the sky and the
  city flatten. Lost colours: at most 27 in one picture. It changes 8.8-39.5 % of a picture's pixels.
- **C, a mix** (the score, TIME and both bars exact; the icon, its screen, Full and the labels give way): the HUD's
  exact colours take 17 entries, and layer B keeps only 2. So C changes 9 front, 33 back and 14 HUD colours. Lost
  colours: at most 38 in one picture. It changes 6.0-39.1 % of a picture's pixels. It beats neither A nor B.
- **Recommendation: keep the bands (test ROM 27 as it is).** They write nothing during the picture, and they are the
  only way to show the arcade's colours. If a tester's real V9990 shows dots with the horizontal-blank writes (test ROMs
  23-27), A is the fallback with the fewest changes. Its three worst HUD colours could then be kept by spending scenery
  entries, a variant not previewed here.

**What was measured**, and two corrections to TM3A's model

- **The model** (tools/v9k/tm3d/tm3d_lib.py, after TM3A's palcount.py): for each of map 1's 1,281 cameras, the colours
  that test ROM 26's bands show in each element, with their pixels.
  - Layer A and layer B take each line's palette from the build's runs: the blank's, MID or MIDL, LT, CAR and LOW, at
    the design lines.
  - The HUD comes from hud.npz's 448 snapshots, split into 8 elements by place: the top line (the lives, the score,
    HI), TIME, the icon, its blue screen, Full (the gun), the POWER/ENEMY labels, the POWER bar and the ENEMY bar. The
    bars' cells are split by colour family.
  - The characters' 30 colours (banks 2-3) never change.
  - Per class, layer A needs 15 colours in the street (the fight is camera 1536, in this class), 16 at the car and 18
    at the light. Layer B needs 15, except at the light (below).
- **Correction 1, the light's block in layer B.** TM3A's count used layers_final.npz's back, which has no light block.
  At the light's cameras (545-847), layer B also shows the light's block, which lt_vbl writes into the back's ring:
  - 5 colours: (11,7,0), (4,2,0), (2,2,0), (0,0,4) and (9,9,7), with 97, 86, 3, 2 and 2 pixels a picture in the walk's
    dumps;
  - so layer B needs up to 20 colours there, not 15;
  - the model adds them at every light camera (an inference from the dumps at cameras 627-808).
- **Correction 2, the dumps' band record (verify the verifier).** rg_dump9 records the bands from the moment the dump
  starts, so a dump's first band is MID's palette:
  - tools/v9990screen.py renders every play dump of test ROMs 23-27 with the top HUD in the play's colours (grey text
    where the screen shows green and yellow);
  - 36 of the 288 dumps (the light's and the car's cameras, and the round's start) also lack the LT, CAR and LOW bands:
    their bottom HUD renders in the play's colours;
  - the gate's renders of those test ROMs therefore never showed the top HUD as the screen does;
  - the previews rebuild each line's palette from v9h.bin's runs, as the bands write it. They take the characters'
    colours and the lamp's phase from the dump.
- **The rule for every allocation:**
  - one palette a picture, written in the vertical blank (line 227's runs);
  - each element's colours map to one colour over the whole of map 1, so a HUD colour never switches with the camera,
    and a scenery colour never switches inside a scene;
  - the entries are counted camera by camera: a merged colour holds one entry over the cameras where any of its colours
    shows, and entries are reused only between cameras;
  - the cost is v9conv.py's: CIELAB with a and b weighted 1.6, the lightness tolerance, and K3b's hue and lightness
    guard;
  - the scenery's merges take the nearest pairs first, until every camera fits;
  - the HUD's colours that give way go to the nearest colour loaded in every picture (the characters' bank 2 or 3,
    whichever costs the element less);
  - "Reads as another colour?" flags a hue turned past 30 degrees (both chromas 15 or more), a colour shown grey, a
    lightness moved past 20, or K3b's guard.
- **Lost colours:** distinct arcade colours shown as one colour in the same picture. Every one is counted, with the
  characters' 30 colours counted as always on screen, so the count is an upper bound. Near-invisible losses (the
  worst member under dE 3, such as the HUD's black as the characters' (1,1,1)) are listed apart from visible ones.

**Report and previews:** build/archive/tm3d/tm3d.md (every changed colour and lost colour per allocation, the plan for TM3E) and build/archive/tm3d/preview/ (test ROM 26 | A | B | C at 2x, the changed pixels under each, the light's lamp phases, the swatch sheets); the allocations' data build/archive/tm3d/alloc.json.

**The user's decision (2026-12-03, after these previews): the bands stay** ("Manter as faixas").
- Every colour stays the arcade's, as test ROM 27 shows it.
- If a real V9990 shows a fault on the bands' lines, the question comes back, with allocation A as the fallback.
- TM3E (the bands removed) is not done.

## TM3C (2026-12-03): the opening and GAME OVER in P1, the V9990 access audit, the PowerGraph finding

Branch tm3c (from main a42f362, test ROM 27's code). Test ROM 28: SHA-256
46d92ec90e66af751aac015f84ce441bcc579c6fd56aab3982efe3338144764c (build/msx, not sent).

What changed (verified by the runs below):
- PLAYER 1 READY?, the shutter and GAME OVER are drawn in P1: R#6 stays 05h from the round's set-up to GAME OVER.
  The play's first picture is composed from the column stream into layer A's lines 256 (C) and 512 (D) with LMMM
  (msx/v9k/v9boot.asm vo_comp); the shutter copies C's lines into D one line a frame (vo_copy) and masks the play's
  sprites through free cache cells (vo_mprep, vo_cell: a slot up to 175 with no key and not in the sprite table;
  the HUD's slots 176-255 untouched); the texts are sprites in free cache cells (vo_txt). Every command writes all
  21 registers (vo_go). msx/v9k/v9comp.asm and its far segment are gone; the opening and GAME OVER read no VRAM.
- READY? holds its designed 73 frames (test ROM 27's compositor overran it to about 108): play starts about 0.57 s
  sooner. One constant restores the old length if wanted.
- Not done: the title, the attract, the story and the name entry are still B1 with their VRAM reads (24,360 a
  front pass, at one PC); so R#6 is not 05h on the front and P#0 is read after detection there.

Verified:
- make rom TAG=28 and make test pass.
- tools/v9k/tm2c.tcl: READY?, every compared shutter frame and GAME OVER render identical to test ROM 27 (62 of 62
  dumps); READY?'s first frame 27.929 s against 27.919 s (the poll's step).
- Tick-locked walks (tools/v9k/tm3b form): the logged logic bytes (E020h-E03Fh) are identical every tick in plays 1
  and 2; pictures identical to tick 540.
- OPL4 register sequences identical over test ROM 27's length; without OPL4 the game plays to GAME OVER.
- Pace, plays 1-2: 27.57 logic ticks and 27.58 pictures a second (test ROM 27: 27.31 and 27.32).
- P#2: no port 62h in the code. VRAM reads: detection's 2, then only the front's.

Open (not resolved):
- From play tick 570 the pictures differ at the same logic tick: the crates' explosion (test ROM 27: 9 sprites;
  TM3C: 5), the pickup above the crates (shown by 27 at ticks 600, 630 and 660, not by TM3C), and 22 pixels at
  y 92-125, x 106-132 from tick 780. Test ROMs 26 and 27 agree with each other; only TM3C differs. Both pictures
  are clean (no stray cells). Inference, not verified: the explosion starts through ED-209's VDP job (msx/boom.asm:
  ed_job 16, its picture wanted only with the job idle), so it depends on timing as well as ticks, and the shorter
  READY? moves that timing. Not ruled out: state the opening leaves to the renderer. Next: log bm_on, bm_f and
  cr_st every tick in both builds, or walk with READY? at 27's length.
- Not run (budget): paltime, 90 s idle from a fresh power-on, the run without a V9990.

Audit, V9990 accesses against the FPGA core's notes and the datasheet:
| Access | Difference | Where | Action |
|---|---|---|---|
| P#0 reads | the FPGA has no read buffer (new data where the chip gives the old) | detection 2; the front's B1 pictures | opening and GAME OVER: removed; front: left (next step) |
| P#2 | a read with TR 0 gives stale data on the FPGA | not used | none |
| R#18/R#22 bit 0 (scroll Y at 256 or more) | older cores of the same line wrapped the vertical scroll inside the first 256 lines | play: SCAY = SCBY = 292 | in the bands: reported, not changed (the bands stay) |
| R#22 bits 7-6 | undocumented layer switches on the FPGA | written 0 | none |
| Command end | the opening's command waits: not checked against P#6's CE flag | | |
| R#6 B1/P1 switch | a mode change mid-session on the FPGA | opening and GAME OVER | removed there; front left |

PowerGraph's wrong layer B (inferred, no board here): a core that drops bit 8 of SCBY (R#22 bit 0) shows name rows
4-30 for layer B, which the game never writes: wrong tiles in layer B in the whole game while layer A is right. The
reference ROM keeps both scroll Ys under 256 with layer B's patterns at 40000h the same way. Proposed fix (not done:
the scroll writes belong to the bands): the play's names at rows 4-30 (ROW0 4, V9_SCROLL_Y 36 in
tools/v9k/mkv9game.py and mkv9view), R#18 and R#22 bit 0 then 0, and the opening's lines moved with them.

### TM3F (2026-12-03): the crates' explosion by ticks, layer B's scroll under 256, test ROM 28

Branch tm3f (from tm3c 18ed9b7): 9895e3f (the explosion), 79c6558 (layer B's scroll), then this ledger. Test ROM 28:
SHA-256 50cd5a67020faeca2989a82d522f845fc68b1b6b6ab5548b233ce3bff44268e7 (the clone's build/msx, 4 files; not sent). Runs: SP/tm3f_work.

1. The crates' explosion: cause verified, fixed, proved at two timings
- Cause: msx/boom.asm bm_tick took a request only with the crate's cells' V9958 job done (cr_jk 0) and no V9958 job
  running (ed_job), and ended only after its V9958 job's steps (ed_feed: a command a pump call, the VDP idle): paced by
  the V9958 and the pump, not by ticks. Logged every tick (E020h-E03Fh, D620h-D67Fh, E9F8h-E9FFh; walk.tcl): with the
  same logic, test ROM 27 and TM3C's draft start the second crate's explosion at tick 569 (break 558), TM3C's code
  with READY? at 108 frames at 565; the first crate's at 457 (break 450).
- TM3C's other differences follow: the crowd gate counts the explosion's sprites, so a thug waited 128 ticks, not 129
  (k4f_log H), and from there the thugs and a window gunman's bullet differ. TM3C's "pickup" at 600-660 is a thug; its
  22 pixels from 780 are that bullet. No pickup appears in these walks (no lower crate is broken).
- TM3C's final draft (READY? 73) matches test ROM 27 in openMSX (94 of 94 dumps) by chance; on a real machine the start
  moves with the timing (test ROMs 26-28 alike).
- Fix (9895e3f, V9990 edition only): bm_tick takes a request at once and steps it by the ticks alone (no V9958 job, no
  wait); x_edt16 takes none. Its first picture is the break's tick (450, 558), then pictures 2-6 two ticks each, as
  obj_0e. The arcade's begins as the crate breaks, with its flash (docs/ARCADE_ANALYSIS.md); not checked against MAME
  frame by frame.
- Proof, READY? at 73 and at 108 frames: the explosion's state identical every tick; the gate's holds identical; every
  dump showing its own tick (the renderer's tick, .v9vars bytes 2, 6, 32) identical, 90 of 90. The other 4 caught the
  next tick's picture (108's 480 is 481, 73's 600 is 601). A renderer-delay build did not fit page 0: not run.
- Against test ROM 27: logic bytes (E020h-E03Fh) identical every tick, plays 1-2 (1,595 ticks each); pictures differ
  where intended (the explosion 7-11 ticks sooner, then the gate's thug and the bullet): 36 of 94 dumps.

2. The scroll (79c6558): layer B only
- Layer B's names at rows 4-30, SCBY 36 (R#22 bit 0 clear): V9_NT_B, NT_B_HI, V9_SCROLL_YB from tools/v9k/mkv9view.py
  ROW0_B; rg_p1 and vo_rgk write it; tools/v9k/v9check.py reads B at its rows.
- Layer A stays at rows 36-62, SCAY 292: the opening's and GAME OVER's view of D uses layer A's rows 0-26 (vo_bmap,
  vo_ra0), and two 27-row views do not fit under line 256. The reported fault was layer B's (layer A right at 292).
  Moving A too needs the opening redesigned (D on rows 4-30, the play's names written back at the shutter's end).
- Pictures: the final build against the fix-only build, 94 of 94 dumps identical (plays 1-2).
- Opening and GAME OVER (tools/v9k/tm2c.tcl), test ROM 27 against the final build:
old vs new: 58 pictures identical, 26 differ, 81 dumps in one run only; R#6 (display on) {'off': 21, '81': 34, '05': 29}
  differs: d029.5 (8673 pixels)
  differs: d030.0 (19242 pixels)
  differs: d030.5 (11750 pixels)
  differs: d031.0 (1624 pixels)
  differs: d031.5 (3112 pixels)
  differs: d032.0 (4457 pixels)
  differs: d032.5 (4500 pixels)
- The final build with and without the OPL4:
new vs nopl: 46 pictures identical, 108 differ, 10 dumps in one run only; R#6 (display on) {'off': 18, '81': 99, '05': 37}
  differs: d009.5 (9089 pixels)
  differs: d010.0 (4721 pixels)
  differs: d011.0 (9823 pixels)

3. The other runs (the final build)
- paltime (100 s, PT): faults by display line 0:49, 1:46, 2:48, 3:46, 4:47, 5:10, 260:21, 261:47; the band lines'
  writes all in blanks. Not compared with test ROM 27's: to check before sending.
- Idle: 110 s with no key from a new machine's power-on (tm2c idle; the same openMSX process, not a new one): IM 2,
  SP CF9F-CFC3.
- No V9990 (FS-A1GT alone): "NO V9990 (GFX9000) FOUND AT I/O 60H. THIS EDITION NEEDS AN MSX TURBO R WITH A V9990."
- OPL4: the game plays without it (tm2c nopl). Register sequences not compared for the final build (its walk's I/O
  log stayed empty); the sound code is untouched.
- Pace, plays 1-2: 27.57 ticks and 27.59 pictures a second (test ROM 27: 27.31 and 27.33).
- make test: pass. make rom TAG=28: FAR within 8,192 bytes (the first version was 19 bytes over).

Test ROM 28 notes: the explosion and the back layer's scroll in "New since test 27", READY?'s 1.8 s out of "Known
missing or wrong", the script's first line says test ROM 28. The main thread reviews them.

## TM3G (2026-12-03): the front in P1 kept on a branch, TM3F's open checks, test ROM 28 as TM3F built it

Test ROM 28 stays TM3F's build (bee949d's code, rebuilt bit for bit at f82818d). The front in P1 is on branch tm3g-p1
(6aa24ac) and is not in test ROM 28: its runs showed two faults that are still open.

Verified:
- P1's command coordinates: X bit 9 picks the layer (x 0-255: layer A's pattern lines; 512-767: layer B's) and bit 8 is
  not used. openMSX's V9990CmdEngine (V9990P1::addressOf: `(x & 0x200) << 9`) and an FPGA clone's blitter (address
  {X[9], Y[10:0], X[7:3], 00}) agree. tm3g-p1's first build took x 256-511 for layer B, so its fills landed in layer A
  (a fill meant for 7EF80h was found at 3EF80h). Fixed on the branch.
- openMSX's command timing in P1 (V9990CmdEngine.cc, LMMV_TIMING and LMMM_TIMING, display on, sprites off): 25 and 52
  clocks of 42.95 MHz a pixel, against B1's 6 and 9 at 4 bpp. The story's page clears (LMMV 256 x 212: 31.6 ms against
  7.6 ms) and its picture copies take 4 to 6 times as long. In tm3g-p1's run the title came up at the draft's frame
  (10.484 s) and the story's pictures matched, but its transitions at 18.0, 20.0-20.5 and 23.0 s showed later and the
  front ended 200 ms late (READY 28.129 s against 27.929 s). The play matched once aligned (PACE 299 ticks in 10 s).
- The cursor (the name entry and the high-score table, msx/far3.asm bp_rows): its first call on a line (bp_curon
  straight after `ld (STY_X),a`) comes with A = STY_X, not 0, so it writes the saved rows back before saving any. The
  V9938 path writes BP_SAVE's RAM bytes (0 at first). tm3g-p1's LMMM path copies line 1552's power-on bytes instead:
  34 bytes of noise on the high-score page, at 5 cursor places.

To finish the front in P1 (a later step):
- the cursor: a save area that is 0 from power-on and that the play never writes (line 1552 is in the sprite cache),
  written back first just as the V9938 path does;
- the story's timing: the slower commands must not move a picture. One way to measure first: a page being shown that is
  cleared whole could be cleared with the display off (both show only the backdrop, entry 0). Else the user decides
  whether the later transitions are acceptable.

Item 2, layer A's scroll in the play: it stays at Y 292 (rows 36-62). The opening's view of D holds layer A's rows 0-26
while the play's rows are filled, so the play's rows cannot start under row 32 unless the opening's view moves to 256 or
more (TM3F, 79c6558). The front in P1 also uses rows 0-53 of layer A.

TM3F's open checks, on test ROM 28:
- paltime (100 s, the same walk, seed 41): test ROM 28 and test ROM 27 alike. 314 writes in the drawn area, all from
  BPD_DE+356 at 7.4446 s (the power-on palette, as the display goes off), by display line 0:49, 1:46, 2:48, 3:46, 4:47,
  5:10, 260:21, 261:47 in both. No palette write on a picture line that 27 does not make. The rest: near 04E9 (8,078
  against 7,966) and near 04ED (4,103 against 3,927), all in the blanks (test ROM 28's walk has 63 more frames with
  writes: READY? is 35 frames shorter).
- The opening and GAME OVER against test ROM 27, aligned at READY?'s end (tools/v9k/tm2c.tcl ::tc_shift): the front is
  identical and so is every GAME OVER picture. The play's pictures differ by 12-37 pixels (inference: the test number on
  the screen), and by 1,437 and 436 at 32.5 and 33.5 s (the crates' explosion, TM3F).
- OPL4: from power-on to round 1, the same accesses on each port (143,017 writes). Round 1's first 60 s: 12,966 writes
  against 12,946, on the same ports, 98 % alike in order (inference: test ROM 28's play starts 35 frames earlier).
- Pace (the walk, 40-60 s): 26.75 ticks and 26.70 pictures a second (test ROM 27: 26.10 ticks).
- Idle: 110 s with no key from power-on, in a new openMSX process: IM 2, SP CF9B-CFC1, 109 pictures, no tick.
- make test: pass.

## PR4 (2026-12-03): the probe sent with test ROM 28

Branch pr4 (from tm3g 5b56f06). `make probe4`: build/msx/ROBOCOP_V9990_PROBE4.ROM (16 KiB plain ROM, no mapper; PR2's
loader and tools/probe/mkprobe.py; the RAM code 6,672 bytes) and ROBOCOP_V9990_PROBE4.txt (the testers' page, PR3's
form). Sources: msx/probe4/ (probe4.asm, p4_ram.asm, p4_opl.asm, p4_text.asm); openMSX's checks:
tools/probe/pr4run.tcl with tools/probe/pr1render.py and tools/v9990screen.py. `make probe3` and `make probe` (PR2)
rebuild byte-identical (63443c75..., fecc21e6..., as MAIN/build/msx).

What it does, in order (every wait capped; about 20 s from power-on to the summary in openMSX):
1. Test ROM 28's start-up, with the game's steps copied (the routines live in banks the probe does not have): the
   OPL4's ports read raw first (PR3); the R800 (cpu_detect); the V9990 found by 55h/AAh at 00000h read back (vb_tr,
   about 5 us between accesses); entry 17 black in the vertical blank and R#15 17 (vb_bdark, vb_palw: VR 0, VR 1, 16 HR
   rises); the boot's 2 s by E7h; vb_bdark again; P#7's soft reset (power-on only); P#F 0; R#9 0, P#6 7; R#6-R#28 in
   one OTIR run with the display off (rg_p1: P1, SCAY 292, SCBY 36); the palette's 192 bytes by OTIR with the display
   off; the patterns by P#0 in P1 (layer A at 00000h, B at 40000h); every sprite hidden (sat_hide's bytes); entry 48 read
   (tiny9990's rule), entry 0 again in the blank. Not copied: the V9958's screen work, the nibble table, st_load (the
   sprite store; no sprite is shown). The OPL4 as opl_init (TM2B): C4h; if not FFh, BUSY|LD polled clear for 250 ms at
   most (oi_bz), else op_fix 1; 105h = 03h; the wave ID; an OPL4's timers stopped; then (TM3B) 4 bytes written into the
   wave memory at 200000h and 5 read back, each access after BUSY|LD read clear (wv_bz, 782 us). Each wait's time is
   on the summary.
2. Chip or FPGA: R#0-R#5, R#13, R#14 written (3A55Ah, 23CC3h, 01h, C0h) and read through P#4 with WII and RII; P#4
   read right after the reset and after the set-up. All FFh: "V9990: YAMAHA CHIP"; R#0, R#1, R#3, R#4, R#13 as written:
   "V9990: FPGA (TINY9990 FAMILY)"; else "V9990: UNKNOWN", the bytes shown in each case (the third-party core's notes:
   write-only registers read back, P#4 0 after a reset).
3. VRAM signatures at 00000h, 40000h, 7C000h, 7E000h, all written, then read back (display off).
4. P#0 reads: 1,024 bytes at 60000h by INIR on the R800, then on the Z80 (CHGCPU 80h), then the R800 again.
5. The bands (picture 1, P1, layer A 256 x 212 of stripes; R#13 01h; B blank): an IM 2 routine (a 257-byte table)
   with v9_irq's line work: at 227 the blank's run (45 bytes by swap's OTIR, when VR shows), at 27, 55, 119, 183 a band
   by bandw (an entry in each line's horizontal blank: HR 0, HR 1, 3 loops, 3 OUTIs; waits capped at 64 reads), the
   VI setting line 227 again. Unlike the game, every frame has both the light's line (55) and the car's (119); the
   entries and colours are the probe's (8, 3, 3 and 8 entries a frame: 22 lines of writes). The picture shows each
   band's entries above it in their old colours and below it in their new ones, and is black on the bands' lines
   (26-36, 54-59, 118-123, 182-192). Counted over 10 s after a second's calibration: each line interrupt's time after
   VI (the system timer, read at the routine's entry) against its earliest, late by 1, 2, 3+ lines; the frames; the
   interrupts missing, extra or foreign; the waits past their caps (blanks missed); HR read 0 right after an entry's
   third byte (a write outside the blank); VR 0 at 227.
6. Layer B's grid (pictures 2 and 3): B's patterns 0-703 (the back's range, the light's 273 on included) and A's 0-703,
   each tile's line 0 the layer's colour (B yellow, A cyan), lines 1 and 6 its 256-block (red, green, blue), lines 2-5
   its low byte in bits (2 pixels a bit), line 7 B's black; 704/705 an orange chequer (the marker) and a blank. B's
   names: 22 rows of tiles 0-703 from row 5 (a: test ROM 28's, SCBY 36) or row 37 (b: test ROMs 20-27's, SCBY 292),
   every other row the marker; A's names as the game keeps them (rows 36-62, SCAY 292): rows 59-62 its tiles 0-31,
   256-287, 512-543, 672-703, rows 37-58 blank, the rest the marker. Both pictures are the same when the board is
   right; orange shows a board that takes other rows.
7. The summary on the turbo R's screen (24 lines, the RESULT CODE: bit 0 first, shown as 8 hex digits), then pictures
   1 (8 s, the bands running), 2 and 3 (6 s each) forever, line 21 naming the one on.

The RESULT CODE's bits: 0 no V9990 (its tests skipped); 1 a set-up wait past its cap; 2 a VRAM signature wrong; 3 P#0
reads wrong on the R800; 4 on the Z80 (or not made); 5 an FPGA of the tiny9990 family; 6 neither chip nor that FPGA;
7 line interrupts late by a line or more; 8 horizontal blanks missed; 9 HR 0 after a write; 10 line interrupts missing
or extra, VR 0 at 227, or no frame counted; 11 foreign interrupts; 12 no OPL4; 13 its status not used (C4h FFh or
BUSY|LD past 250 ms); 14 a wave access past its 782 us; 15 the wave memory not read back; 16 C4h answered at one time
(start, R800) and not at the other; 17 no R800 confirmed; 18 the system timer stopped.

Verified (openMSX 22, lane b, MSX-AI overlay; tools/probe/pr4run.tcl; SP/v9k/pr4/build/probe4/run1 and run2):
- FS-A1GT + gfx9000 + moonsound: RESULT CODE 0000 0000. "V9990: YAMAHA CHIP": R#0-5, R#13, R#14 FF, P#4 FF after the
  reset and after the set-up (openMSX reads write-only registers and P#4 as FFh). Signatures right; P#0 reads 0 wrong
  on the R800 and on the Z80. OPL4: raw C4h-C7h 00, 7Eh FF, 7Fh 00 at both times; C4h 00, BUSY|LD clear in 15 us, ID
  20, found; the wave memory read back 5A A5 3C C3 (then 00), the longest wait 11 us, no timeout. Waits in the blank
  15,011, 17,032 and 15,054 us; the 2 s wait ended on time.
- The bands: 599 frames in 10 s, 2,997 line interrupts all on time (the latest 0.2 lines after the earliest), none
  missing, extra or foreign, 13,189 entries written (22 a frame), no blank missed, no HR 0 after a write, VR 1 at every
  227; after VI: 227 at 14.9 lines, 27 at 76.8, 55 at 104.9, 119 at 168.9, 183 at 232.9 (a frame 261.8: the timer's
  step). The same at the end of the run (1,553 frames, the later band pictures included).
- Without moonsound: 0000 1000 (bit 12 only; every OPL4 port FFh, the status not used, ID FF). FS-A1GT alone: 0000
  1001 (no V9990, no OPL4; the detection's first byte FF). FS-A1ST + gfx9000: 0000 1000, the rest as the FS-A1GT's.
- The pictures (tools/v9990screen.py on the dumps): picture 1's stripes with black gaps at screen lines 26-36, 54-59,
  118-123, 182-192 (the dumps hold one palette, so the per-line colours are not in them); pictures 2 and 3 identical
  pixel for pixel on both machines, no orange; B's 704 tiles and A's 4 rows in their colours.
- make test passes. A fresh clone's `make probe4` gives the same SHA-256.

Not verified / limits:
- openMSX models no V9990 waits or bus collisions, and the late, missed and outside-the-blank counters were never
  non-zero here: their paths ran only with zero counts. Real boards are the test.
- "HR 0 after the third byte" catches a write that runs into the next line's picture; a write in the border (HR 1)
  is not told apart from one in the true blank.
- The probe's routine reads the system timer at its entry before the line work (a few us the game does not spend).

## TM3H (2026-12-03): the front in P1 not finished (one frame late after GAME OVER); test ROM 28 stays TM3F's build

Branch tm3h: tm3g (5b56f06), tm3g-p1's commit cherry-picked (27232a8), the cursor and the story's timing (b770edd), this
ledger. The pictures were compared with tools/v9k/tm2c.tcl's runs on the FS-A1GT with the gfx9000 extension, a dump at
every frame where VRAM, the registers or the palette changed, against the draft (TM3F's build, 50cd5a67).

### What changed (b770edd)
- **The cursor** (bp_rows; msx/far15.asm x_bk_rows, reached through FAR_AT+27: FAR3 was full, now 8,141 of 8,192
  bytes):
  - x_front sets BP_VS to 0: no rows saved yet. Until the first save, a write-back writes BP_SAVE's RAM bytes (0 from
    power-on) through the V9938 layer, as the V9938 path does. Line 1552's power-on bytes are never written back.
  - A save copies rows 5-6 under the cursor to line 1552 by LMMM (VRAM to VRAM: no read) and sets BP_VS; a write-back
    then copies them back by LMMM.
  - A line's first call (A = STY_X) writes the 8 saved bytes where the B1 draft's linear write pointer stands (BP_VP:
    row 6's line, x + 8, carried to the next line past x 255), as one or two LMMMs.
- **The story's timing** (msx/far3.asm):
  - fs_dark: the palette black at its VBL, then one clear of 256x468 (page 0 and page 1's 212 lines; the V9938 layer's
    HMMV, an LMMV on the V9990). fr_go's call (fsd_k) sets the black palette only.
  - fs_slide: each step's commands start at a VBL counted from the step's start (STY_T0), the CPU waits for their end
    (CE), and the page shows at the step's second VBL, as in the draft. fs_pal waits for the commands first.

- **renderlint** (the ledger's commit): its FIX marks fs_dark, fsd_k, x_bk_rows, bkr and bkw as the renderer's (they
  draw through fx_go and the V9938 layer's calls, which its heuristic does not see); x_bk_rows is recorded as an entry
  point (FAR15's jump table, as the other x_ routines); the cursor's loop label bkc1 is now bkz1 (bikevdp.asm has a
  bkc1). make test passes.

### Verified
- **The front from power-on** (the title, the attract, the high-score page, the story): 1,003 of 1,004 dumped frames
  identical to the draft's at the same frame; START 15.000, READY 27.929 and PLAY 30.374 s, as the draft's. The one
  that differs, at 12.900 s (14 pixels): the draft shows the high-score page's typing cursor bar for one frame at a
  line's first place, where its B1 merge (about 5.25 ms) crosses a VBL; the P1 copy (about 1.8 ms) does not.
- **The front after GAME OVER** (dumps only after GAME OVER: with dumps over the first front, the play diverged): one
  frame late from the high-score page on. The display on at 49.800 s against 49.785 s; the typing's events 16.7 ms
  later at every VBL count (VBL 36: 50.405 against 50.388 s; VBL 129: 51.952 against 51.935 s); 1,091 of 2,275 dumped
  frames differ (the changing ones, shifted by one frame).
- **Not reached or not run** (the front is not finished): the name entry (both builds entered the front in mode 0
  after GAME OVER), the front after the reset button (the run's reset did not fire), the io trace, paltime, the
  OPL4's sequences, the walks, idle, no OPL4, no V9990, the pace.

### Inferences
- The lag after GAME OVER: x_front clears the V9938 layer's 1,024 lines with two LMMVs of 256x512, the display off,
  about 55 ms at openMSX's P1 rate, against the draft's one B1 HMMV of 36.6 ms. Nothing anchored to a VBL follows
  before bp_screen takes its first VBL (D), so the extra 18 ms cross a VBL. From power-on the same clear moves no
  picture: x_front starts at another phase of its frame there (not measured).
- The margins, from openMSX's P1 rates with the display on (LMMV 25, LMMM 52 cycles of 42.95 MHz a pixel), not
  measured per transition: the story's largest slide step (LMMV 160x10 and LMMM 160x96, about 19.5 ms) ends about
  13.9 ms before its frame, under the aim of its own time to spare; the 112x96 steps (about 13 ms) about 20 ms;
  fs_dark's clear (about 69.7 ms) at least 97 ms before the next colours.

### Test ROM 28
- It stays the draft: TM3F's build, SHA-256 50cd5a67020faeca2989a82d522f845fc68b1b6b6ab5548b233ce3bff44268e7, with
  TM3F's notes (this step's edits to them undone). The 4 files are in the clone's build/msx.

### Next, for the front in P1
- An anchor for bp_screen's first VBL, counted from the front's first VBL, with the draft's counts after GAME OVER,
  after the name entry and after the reset (measured first), or a clear that no picture waits for.
- The story's largest slide step drawn ahead in rows not shown, so that its margin reaches its own time.
- Then the brief's whole check list: the name entry at every cursor place, the reset, the io trace, paltime, the
  OPL4, the walks, idle, no OPL4, no V9990, the pace.
- tools/v9k/tm3h: th.tcl (tm2c.tcl's runs with the front's events, the commands and a dump per changed frame; its
  reset mode does not fire yet) and cmpf.py (the dumps paired by time and compared).

## TM3I (2026-12-03): the front in P1 at the draft's frames after GAME OVER and after the reset; the name entry still one frame late in 3 frames, so test ROM 28 stays TM3F's build

Branch tm3i from tm3h (2a6ecbe), clone SP/v9k/tm3c. openMSX, FS-A1GT + gfx9000 + moonsound, seed 41, against TM3F's build
(the B1 draft, 50cd5a67).

**Verified: why TM3H's front came one frame late after GAME OVER.** Not the clear (TM3H's inference):
- x_front comes 0.5 ms before a vertical retrace there (49.628869 s); msx/v9k/v9boot.asm v9b_fblk waits for the retrace's
  rise (vb_palw). TM3H ran the front's views' 5 commands (vf_p1) before that wait: it missed the draft's retrace and took
  the next (the palette black at 49.647052 s against the draft's 49.630363), and everything after it moved one frame.
- From the ei to fr_isr the draft takes 124.65 ms after GAME OVER, 124.76 at power-on: its whole-VRAM clear 36.7 ms (B1),
  the title 62.9, the credit 24.9. TM3H's P1: the clear 55.1 ms (two LMMVs), the title 62.9, the credit 7.1 (commands):
  0.65-1.07 ms longer in all.

**The fix (msx/far3.asm x_front, msx/v9k/v9boot.asm):**
- Before the retrace's wait only the draft's own work (P1's 19 registers: the B1 draft's fv_init wrote its 19 there).
- After it, layer B's lines 0-511 (the V9938's pages 2-3) cleared by one LMMV (all 21 registers), not waited for.
- At x_front's ei (v9b_fview, FAR30 +36): the turbo R's system timer read (I/O E6h-E7h, 3.911 us a tick; STY_T0 holds
  it till fr_isr), the views' commands (after layer B's clear), then layer A's lines 212-511 in three LMMVs (44, 128 and
  128 lines), the last not waited for: the title's lines 0-211 are written whole by the CPU meanwhile.
- Before fr_isr (v9b_ftw, FAR30 +39): till 31,836 ticks (124.51 ms) from the ei, so that fr_isr comes at the draft's
  time whatever P1's commands take, as long as they end by then; later, at once (a wrap past 256 ms would wait once more).
- fr_isr: power-on 10.481538 s against 10.481604 (66 us earlier, 2.6 ms after its frame's start); after GAME OVER
  49.779116 against 49.779087 (29 us later, 0.38 ms before the next frame). The display on at 49.785 s, as the draft's.

**Windows (openMSX):** after GAME OVER the work from the ei to the wait takes about 83 ms of the 124.5 ms (layer B's clear
ends about 2 ms after the ei; the views 1.5 ms; layer A's three 2.4 + 6.9 + 6.9 ms, the last under the title; the credit's
two commands): 42 ms to spare. At twice openMSX's command time, about 1.6 ms (layer B's clear, 55 ms from the retrace,
would end 30 ms after the ei). At power-on the OPL4's set-up leaves layer B's clear 1.7 s.

**Not done: the story's largest slide step.** Its margin stays 13.9 ms against its 19.5 ms of commands: its page is hidden
only from the frame that shows the other one, so more needs a third page (a view on layer A's lines 512-723 and the slide
in three pages), not started for want of calls.

**The frames (tools/v9k/tm3i/ti.tcl, a dump per changed frame; tools/v9k/tm3h/cmpf.py):**
- From power-on (the title, the attract, its pages, the story), against TM3H's draft run: 1,003 of 1,004 identical; the
  accepted cursor bar at 12.900 s (14 pixels).
- After GAME OVER (the high-score page, the typing, the attract): 970 of 971 identical. The one at 52.2005 s (10 pixels,
  a 3x7 cursor bar at x 19-21, y 42-48) comes 2.42 s after bp_screen's start, as the accepted one at power-on: the
  draft's B1 merge across a VBL.
- **The name entry: 1,121 of 1,124 identical; 3 frames one frame late** (the new frame is the draft's previous one):
  - 50.1966 s, the entry's first picture (4,264 pixels): msx/far15.asm x_bt_entry draws the page, then turns the display
    on at the next VBL; P1's drawing ends one VBL later than the draft's (26 frames from bt_entry against 25);
  - 50.2801 and 50.8475 s, the edited row's blink colours (349 pixels, y 48-54): its palette change one frame late, twice.
  - The fix to come: the display on at a VBL count from be_vbl (the draft's), with P1's drawing shorter than the draft's
    by its own time; the blink's palette writes queued before the heavier frames.
- The reset: the reset now fires (PC 0000h, both builds); the frames' comparison (SP/tm3i_work/R, dr against nr) had not ended at the report: not checked.

**The rest (the final build, b2):**
- The walk (tools/v9k/tm3b, against TM3G's FINW): the logic bytes identical at every tick of 3 plays (1,595, 1,595, 111);
  3,103 pictures uploaded at the same ticks; the 96 frames rendered identical (their VRAM and R#3-R#4 differ: the
  draft's VRAM reads and its front's leftovers outside the play's patterns).
- VRAM reads: the draft 24,362 (24,360 at its front's merge), the new build 2 (the detection's).
- The OPL4 (the walk's io trace, power-on through round 1 and two more plays): 206 data registers written in both, the
  same counts (FM 16,277 and 4,050, wave 137,868); 203 registers' sequences identical, 3 differ: FM registers 141 and 149
  (one write counted under the other: 18/21 against 17/22) and wave register 6 (an order difference at its 110th value).
  Not located in time.
- Paltime: 316 writes in the drawn area against the draft's 314, all at the power-on set-up (PC 0173h, 7.44 s, the
  display off), lines 0-5 and 260-261; the rest the same.
- The pace: 299 ticks in 10 s in every game run, as the draft's.
- Not run (the brief: stop at the first fault): idle 110 s, no OPL4, no V9990.

**The tools (tools/v9k/tm3i/ti.tcl):** th.tcl's runs with E lines after GAMEOVER too, the epoch, fr_isr, fr_title,
txt_draw; `after info` gives lines "after#N: time T command": th.tcl's word loop cancelled tc_start and tc_poll, and its
reset failed when tm2c.tcl's PACE event (quotes) broke `lindex`; ti_cancel takes the id by regexp. Mode entry: the score
99,999,990 and front_mode poked to 4 at x_front after GAMEOVER (the test ROMs' x_rs_clr clears modes 2-4, K3c: a score
alone never reaches the name entry), attack pressed 1.5-6.5 s after its first VBL; mode reset: the reset button at 33 s
after 18 s of play, START at 48 s.

**Test ROM 28: TM3F's build** (50cd5a67020faeca2989a82d522f845fc68b1b6b6ab5548b233ce3bff44268e7), its 4 files in
build/msx with TM3F's notes, unchanged.

## TM3J (2026-12-03): the name entry's first picture at the draft's frame; its blink still one frame late twice, so test ROM 28 stays TM3F's build

Branch tm3j from tm3i (f0160f9), clone SP/v9k/tm3c. openMSX, FS-A1GT + gfx9000 + moonsound, seed 41, against TM3F's build
(the B1 draft, 50cd5a67). The final build: 9fad8c18 (V9_TESTID 28; make test passed).

**1. The name entry (msx/far15.asm x_bt_entry).** The display now comes on at be_vbl's next VBL, the draft's: P1's two
cells after be_vbl end 1.26 ms after that VBL in openMSX (the draft's 1.06 ms before it), so the display comes on at once
while the V9990 is still in that VBL's vertical non-display period (P#5 bit 6, VR), else at the next VBL (a slower chip,
or one whose VR never shows). The entry's first picture is now at the draft's frame (50.1966 s).
- **Verified: 1,122 of 1,124 frames identical** (typing included); **2 differ: 50.2801 and 50.8475 s** (349 pixels each,
  y 48-54: the edited row's blink colours, one frame late).
- **Verified, why:** the entry's tune is asked (mus_q) right after the display's switch: 50.18134 s against the draft's
  50.18002. The music ticks at the V9958's VBL (msx/isr.asm), about 0.5 ms after the V9990's in openMSX (about 50.1806 s):
  it takes the draft's request, not ours, so the tune starts one V9958 VBL later (50.1972 s). Its start holds the main
  program about 60.8 ms in both builds: the entry's first two blink colours land at the VBLs of 50.2644 and 50.2811 s
  against 50.2478 and 50.2644; the tune's later 43 ms tick moves frame 62's colour (VBL 50.8485 against 50.8318).
- Tried and reverted: the V9958 VBL's music left due by V9_BUSY bit 0 and made by the main program after the request
  (build 29934415): the tune still started at 50.1972 and the entry's pictures changed from 50.1966 on (290 frames):
  V9_BUSY is read on the V9990's side too.
- **To do:** ask the tune at the draft's V9958 VBL, for example the two cells and the display's switch with the
  interrupts off (the V9958's VBL held till the request: check first that bt_cellxy's rows leave them off), or P1's
  entry page drawn at least 2.5 ms faster (be_vbl must stay in the same frame).

**2. The reset** (SP/tm3j_work/R): the draft against TM3I's build: 1,102 of 1,103 frames identical; one at 44.2478 s,
14 pixels (x 16-22, y 47-48: the draft's dark green bar for one frame, none in ours), the size of the accepted cursor
bar at power-on. The final build's own reset run (SP/tm3j_work/F3 nR) had not been compared at the report.

**3. The OPL4's 3 sequences of TM3I:**
- **Wave register 6: identical.** The io trace keeps a run of writes as its first and last values: with the middle
  values unknown, all 135,328 writes agree (36,916 positions with both values known). TM3I's "order difference" was
  the trace's form.
- **FM registers 141 and 149: from the runs.** At 103.0216 s the music writes channel 8's registers (op_c 8; the C8h
  write follows); a V9990 interrupt (CFFDh, P#6 06h) comes at owr2's first instruction in both builds. The draft's
  traced walk (TM3G's FINW) wrote 8 to 8Dh (channel 5's carrier); the same draft ROM's walk without the io trace (P3D,
  tools/v9k/tm3j/p3.tcl) writes 95h there, as the new build does traced and untraced (P3N): the draft's 8Dh is that
  run's own, and 95h is the channel the stream asks for.
- **Open:** the final build's traced walk (NEWW3) against FINW shows 6 registers apart: 141 and 149 as above, and
  113, 52, 85, 184 at 68.52 s and 96.67-102.9 s, which TM3I's walk (only the entry's code differs) did not show. Not
  located: a second traced walk of each build would tell the runs from the build.

**4. Accepted:** the story's largest slide step keeps its 13.9 ms margin. openMSX's P1 command rates
(V9990CmdEngine.cc LMMV_TIMING and LMMM_TIMING) are per mode, which suggests measured values; 13.9 ms on 19.5 ms of
commands covers a chip up to about 1.7 times slower.

**The rest (the final build):**
- From power-on: 1,003 of 1,004 frames identical (the accepted bar at 12.8999 s, 14 pixels). READY 27.929, PLAY
  30.374 s, the pace 299 ticks in 10 s: as the draft's.
- The io trace (the walk, 3 plays): R#6 05h only (7 writes, the first at 7.4446 s); P#0 reads 2 (the detection, 5.046 s);
  no P#2 access; 14,117 commands, each with all 21 registers.
- Not read at the report (the runs are in SP/tm3j_work): after GAME OVER (F3 nB), the final build's reset (F3 nR),
  paltime (PTN3), the walk's logic bytes (NEWW3), idle 110 s, no OPL4 and no V9990 (I4).

**Test ROM 28: TM3F's build** (50cd5a67020faeca2989a82d522f845fc68b1b6b6ab5548b233ce3bff44268e7), its 4 files in
build/msx with TM3F's notes, unchanged.

## Test ROM 28 and probe 4 sent (2026-12-03, the main thread)

Sent to the user together, for the one round of real-hardware tests:
- **Test ROM 28 = TM3F's build,** SHA-256 50cd5a67020faeca2989a82d522f845fc68b1b6b6ab5548b233ce3bff44268e7. A fresh clone
  of main (bd5fef1) builds the same ROM. In it:
  - the front still in B1, with its VRAM reads;
  - the opening and GAME OVER in P1;
  - the crates' explosion by ticks;
  - layer B's scroll under 256;
  - READY? at 73 frames.
- **Probe 4 (PR4),** SHA-256 b5bb548985b5405661106401fba3436af82654d25a84ed16909c8e40aa1b1c83.
- **The notes,** with the main thread's edits:
  - the test number in "How to report";
  - "may need" for layer B's scroll (an inference);
  - the probe's paragraph;
  - the credit line in full.

**The front in P1 (TM3G-TM3J) is not in test ROM 28.** It is kept on branch tm3j (ae020a2), pushed so that it is not
lost. Open on it:
- the name entry's blink, one frame late twice: the entry's tune is asked after the V9958's VBL;
- the traced walk's four further OPL4 registers (113, 52, 85, 184), not located;
- not read on its final build: after GAME OVER, the final reset, paltime, the walk's logic bytes, idle, no OPL4 and no
  V9990.

It goes into a later test ROM once those close. The probe's P#0 read counts (result bits 3 and 4) will tell how much
the FPGA boards need it.

## C1 (2026-12-03): round 1's wrong colours (the car, the bottom HUD, the back) fixed; test ROM 29

**The user's report on test ROM 28** (their openMSX, FS-A1GT + gfx9000 + moonsound): the police car's colours and the
bottom HUD's wrong; the back's colours wrong and changing during the play. Two updates from the user during the step:
only those colours are checked (RoboCop's green, the arcade's hit flash, is not); the user saw it first in test ROM 28.

**Verified (openMSX, each test ROM as sent, on the product's path: a fresh power-on, the front, START, the story, the
round's start with the car; every V9990 palette write and line interrupt logged with the beam's line):**
- Test ROM 22 takes four line interrupts a frame at the car's start (32, 120 the car, 192 the bottom band); test ROMs 23,
  27 and 28 only two (227 the blank's runs, 27 MID): no car band and no bottom band. Every test ROM's bytes agree: 14-22
  assemble the car's line as 120 and the light's as 55; 23-28 as 0.
- **The cause:** TM2A (319849a, first in test ROM 23) wrote `V9_BL_LT: equ V9_IL_LT` and `V9_BL_CAR: equ V9_CAR_IL-1`
  into build/v9k/game/v9k.inc before the two names are defined there (v9light.py's and v9car.py's equates come further
  down), and the assembler took them as 0. At the light's and the car's cameras the line interrupt after MID went to
  line 0, which the next VI replaces: neither their band nor the bottom band ran. So the car kept layer A's free
  entries (light grey, white), the bottom HUD kept the play's colours (the POWER bar brown) and, at the light's
  cameras, the light's entries stayed on the far layer below its lines (grey and white buildings, light cyan sky)
  until the window passed it. Other cameras were right (ED-209's fight: the POWER bar blue).
- **The user's "first in 28":** test ROMs 23-27 run the same way in openMSX (27's car scene is light grey with the POWER
  bar brown on the same path); what 28 changed was not this.
- **Why the checks missed it:** they compared each build with the one before; and tools/v9990screen.py's band renders
  are not openMSX's picture for TM2A's builds (TM3D's preview notes saw the missing bands and blamed the dump). On test
  ROM 28's car scene they differ from the palette openMSX holds on each line (tools/v9k/palline.py, rebuilt from every
  write) by 1,235 pixels (the top HUD among them); palline's picture is the reference for colour verdicts until the
  renderer's band model is redone.

**The fix (35b2925):** mkv9game.py writes the two lines as numbers (55, 119) and refuses an equate that names one
defined further down the include; tests/test_v9equ.py checks every equate of v9k.inc that names another as assembled in
both units that include it (far30, far31), with a negative control; it fails on test ROM 28's build. Test ROM 29
differs from test ROM 28 in three bytes: the two lines and the ROM's number.

**Checks (test ROM 29's code):**
- Product path: four line interrupts a frame at the car's start (227, 27, 119, 183), no palette write in the drawn area;
  palline's picture (openMSX's own palette by line) has the car dark grey with its light bar, the POWER bar blue and the
  top HUD in its colours, as MAME's frame at the same camera; test ROM 28's has the car light grey and the bar brown.
- Tick-locked walk (TM3G's FINW form) against test ROM 28's: the logic bytes identical at every tick of both full plays
  (1,595 ticks each; the third cut by the run's end); the light's band at line 55 and the car's at 119 now run; the
  only drawn-area palette writes are the round's set-up loads at PC 0173h (the power-on's, as test ROM 27's walk, and the
  restart's), unchanged code; the bands' writes all in horizontal or vertical blanks.
- Per pixel against TM3D's per-camera model (the arcade's colours by camera, the build's band lines): the bottom HUD 0
  wrong pixels in every scene of the walk (the car, the light's 6 cameras, the street, the end at camera 1536) for
  test ROM 29, 402-473 for test ROM 28 at the car's and the light's cameras (the check catches the fault); the
  scenery's wrong pixels at the light's cameras fell from 3,982-5,849 to 651-2,752 (the rest equal in both builds at
  every other camera: the model's top-band lines, see the renderer above). Not verified pixel by pixel for the top HUD
  and the scenery's top lines: palline's pictures show them right.
- No key for 110 s from power-on in a new openMSX process: running (the state at 90, 90.5 and 110 s); without the OPL4:
  round 1 to GAME OVER; the pace on the product path 299 ticks in 10 s (test ROM 28: 299); make test 190 tests OK.
- Not run: no-V9990 (the code that shows the turbo R's message is byte-identical to test ROM 28's); ED-209's fight and
  the round's end on the cheat lab (no code they run changed: the bands at their cameras are MID and LOW as before).

## Test ROM 29 sent (2026-12-03, the main thread)
- **The build:** a fresh clone of 0238c05 builds the same ROM (SHA-256 fe80aec7...4e64); make test: 190 tests OK.
  Against test ROM 28 the ROM differs in three bytes: 3AD01h (the ROM's number), 78436h (55, the light's line) and
  78448h (119, the car's line).
- **The top lines at the light's cameras:** C1's per-camera sheet, drawn with the band renderer, showed the top HUD and
  the building's top lines in red and blue there. palline (openMSX's own palette by line) on C1's walk dumps shows them
  right at ticks 30 (the car), 150, 180, 240 and 300 (the light). There every band burst is on time or one line late,
  and every variant matches the plan. So the red and blue come from the renderer, as C1 found at the car.
- **The notes:** C1's files, plus the testers' report line "the test number (29)", and the .txt's last line says that a
  fresh clone of main builds the same ROM. The probe stays probe 4.

## C2 (2026-12-03): the window at round 1's start in the play's colours (the police car, and the HUD); test ROM 30

**The user's report on test ROM 29:** "na abertura da janela (antes do jogo iniciar) o carro ainda continua com as cores
trocadas. o resto está OK": while the window opens at round 1's start, the police car light grey and white.

**Verified (openMSX, test ROM 29 as sent, the product's path: power-on with random RAM, the front, START, the story,
READY?, the shutter, the play, with the MoonSound; every P#1 byte, R#14 pointer and R#9 write with the beam's place, every
V9990 interrupt's entry, and a band dump at each of the 200 VIs from READY?, rendered by tools/v9k/palline.py's actual
palette by line):**
- The frames: READY? 73 (no palette write), 12 black, the shutter 58 (8, 12, ... 202 lines open), 3, then the play.
- Test ROM 29 writes no palette byte from READY? to the play's first frame. v9b_open runs the window with IEV only
  (TM2D) and V9_HOLD 1, so v9_irq does no line's work, and every line shows the layers' colours: the palette then equals
  MID's run in every entry.
- **The cause:** TM3C put the opening in P1 on the play's own layers and palette but kept TM2D's "no runs, no bands"
  for the shutter, which was meant for test ROM 27's B mode (a picture with its own colours). So the car's band entries
  (bank 0's 1-15, layer A's 7 and 15) kept the layers' light grey and white. **The HUD had the same fault:** the TIME and
  the scores grey and the POWER bar brown in the window's last frames. The last shutter frame differs from the play's
  first frame (the same picture, no index differs) in 3,428 pixels: 1,766 on the car's lines, 974 on lines 0-26, 483
  below line 188, 207 on lines 27-45. MAME shows the car and the HUD in their colours through the shutter.

**The fix (msx/v9k/v9boot.asm v9b_open):** at READY?'s end the hold is lifted and IEH set with IEV, so every frame of the
window runs the play's line work (the blank's runs at 227, MID 27, the car 119, LOW 183) and has the play's colours
on each line. Step 5 no longer clears the HI flag. Line 227 passes during step 5 (its R#9 write is 9 lines later), and
in the first build the cleared flag left one frame in the last band's colours. Now that interrupt comes at step 5's EI,
still in the vertical blank. V9_TESTID 30 (test ROM 29's was still 28, so its HUD number showed 28).
- **Not taken: a band for the car alone,** as the brief asked. In v9_irq it needs about 80 bytes, and the renderer's
  page-0 code has 4 bytes left below OVL0 (that build failed there). It would also keep the HUD grey and brown in the
  window, with a jump of 1,600 pixels at the play's first frame.

**Checks (test ROM 30, 989b84cc...75da):**
- **palline, 200 frames from READY?, against test ROM 29's:**
  - READY? is identical. The lines still closed stay black, and the open lines per frame are identical in every frame.
  - The full shutter frames equal test ROM 29's first play frame except for 17 pixels, the HUD's test number.
  - The play's frames are identical to test ROM 29's except for those 17 pixels.
  - Every variant matches the plan in all 200 dumps (27 with a band 1-2 lines late; test ROM 29: 21).
  - The car in the window is as MAME's frames of the round's start: dark grey with its light bar.
- **paltime:** 0 writes in the drawn area (test ROM 29: 0), all in the blanks. The step 5 frame's blank runs are at lines
  236-240.
- **No OPL4, product path with PLAY taken at the first tick:**
  - Test ROMs 29 and 30 are identical: READY? 22.907, PLAY 25.868, the same PC and ticks at +2 s and +12 s, 299 ticks
    in 10 s, GAME OVER 40.977, the front 45.073.
  - tools/v9k/tm2c.tcl takes PLAY at V9_HOLD 0, which now comes at READY?'s end. Its forced death then fell 1.2 s
    early and never came. tm2c_c2.tcl takes PLAY at the play's first tick.
- **Tick-locked walk (FINW) against C1's (test ROM 29's code):** the logic bytes are identical at every tick (1,595 +
  1,595 + 100), and the V9990 and OPL4 accesses are the same.
- **Open:** play 1's last tick comes 2 frames later than in C1's walk, and play 2's 4 frames later. The walk's plays
  start without the opening, so a restart's window is the likely place: the bands add about 3 ms a frame to the shutter's
  work. Not verified. The first window, at round 1's start, keeps every frame.
- **The rest:**
  - no key for 110 s from power-on in a new openMSX process: running;
  - make test: 190 tests OK;
  - the play's pace: 299 ticks in 10 s, as test ROM 29.

## Test ROM 30 sent (2026-12-03, the main thread)
- **The build:** a fresh clone of 7428603 builds the same ROM (SHA-256 989b84cc...75da); make test: 190 tests OK.
- **C2's open item** was the walk's plays ending 2 and 4 frames later than test ROM 29's. The main thread compared
  each tick's time in C1's walk and C2's (tb.txt):
  - Verified: neither walk has a window inside its plays. The only long gap is the play's start: 3,120.6 ms in test
    ROM 29 against 3,120.7 in test ROM 30 in play 1, and 0.7 ms longer in play 2.
  - Verified: no tick takes a whole frame more in test ROM 30. The largest single difference is 13 ms, and test ROM
    30 is the faster build there. The offset builds up in sub-frame steps between ticks 399 and 568.
  - Verified, on the product path without the OPL4: READY?, PLAY, GAME OVER and the front come at the same times in
    both builds, and the pace is 299 ticks in 10 s in both.
  - Inference: the logic runs back to back in that stretch, and it starts from the play's sub-millisecond difference
    in phase. It is not a window, and the logic bytes are identical at every tick.
- **The notes:** C2's files; the .txt's last line says that a fresh clone of main builds the same ROM. The probe stays
  probe 4.

## TM3K (2026-12-03): main merged into the front in P1; the OPL4 as test ROM 30's; the blink tried with the interrupts held crashes the machine, so no test ROM 31

Branch tm3k from tm3j (ae020a2), main 50f5bf7 merged (84a914a: v9b_open merged with no conflict, C2's change kept; the
ledger main's). Clone SP/v9k/tm3c. openMSX, FS-A1GT + gfx9000 + moonsound, seed 41; the B1 draft is TM3F's build
(50cd5a67); test ROM 30 is 989b84cc.

**1. The blink: tried, crashes. The try is on branch tm3k-di (one commit on the merge, not on tm3k).**
- The try (msx/far15.asm x_bt_entry): the interrupts off from be_vbl's count through the two cells (bt_cellni: bt_cellxy
  without its EI), the display's switch and the tune's request. The VI (P#6 bit 0) and VR (P#5 bit 6) choose between the
  display at once and the next VBL, and the EI comes after the request. renderlint refused a wait with an unconditional
  jump inside x_bt_entry (it starts a new routine), so the wait counts to be_vbl + 1 or + 2. Build bcf9cf1f (V9_TESTID
  31; make test 190 OK).
- Verified: the display came on with VR set, and the request came before the EI with the V9958's VBL pending, as planned.
- **Verified: the machine crashed 0.2 ms later** (tools/v9k/tm3k/cr2.tcl, every instruction from 50.1641 s). At the EI the
  V9958 had its line interrupt (FH) and its VBL pending, and the V9990 its VI. fisr_rom took FH (pcm_fline, pcm_split),
  nested the VBL (pcm_vbl_go, pcm_vbl), then FH again, then the VI (fv_vbl). The main program came back at 3F0Dh, and the
  next interrupt, 15 ms later, jumped to 0000h. At the run's end: PC 0038h, IM 1, SP 2DC1h, no front frame after the
  entry's display-on.
- Inference: the effects' chain on the V9958 (its line interrupt and its VBL) cannot be held over a cell's drawing
  (about 17 ms from be_vbl's count here), nor taken in that order. Holding the interrupts is ruled out; the way left is
  P1's entry page drawn at least 2.5 ms faster, so that the cells end before the V9990's VBL.

**2. The OPL4: the final build's sequences are test ROM 30's.** Traced walks of 200 s (TM3G's FINW form;
tools/v9k/tm3j/oplreg.py):
- the draft against itself (FINW and a second walk, D2): 206 alike;
- the final build against itself: the session's first walk (N1) against the second and third (N2, N3): 13 differ
  (a50-a200, 96.7-145 s); N2 against N3: 206 alike. These are the runs' differences: the first walk after a boot differs;
- **N2 against test ROM 30's walk (C2's WC2): 206 alike.** Against the draft: 32 differ, as test ROM 30's own walk
  against the draft (32; C1's walk against the draft: 31). That is C1's and C2's play timing (play 2 starts 84 ms and
  play 3 283 ms later than in the draft), not the front;
- the sound requests (tools/v9k/tm3k/pq.tcl, the walk to 125 s): the 31 music requests (mus_q) and the 286 effect
  requests (the sfx queue) are taken at the same ticks as test ROM 30's;
- TM3J's six registers (TM3J's build, before the merge) were not run again.

**3. The checks (build bcf9cf1f, the crashing try: they hold for everything but the name entry):**
- The frames against the draft (tools/v9k/tm3i/ti.tcl, cmpf.py): from power-on 1,003 of 1,004 identical (the accepted bar
  at 12.8999 s); the reset 1,102 of 1,103 (the 14-pixel bar at 44.2478 s, as TM3J); after GAME OVER not concluded (the
  forced game over came one frame earlier than in the draft's run, and the shift was not settled); the name entry
  crashed.
- The io trace (N1): R#6 05h only (7 writes, the first at 7.4446 s); P#0 read twice (the detection, 5.046 s); no P#2
  access; 14,117 commands, each with all 21 registers.
- The walk's logic bytes: identical at every tick of the 3 plays (1,595, 1,595, 100) against FINW (N1 and N2); the plays
  start at test ROM 30's times (38.73, 116.06, 193.51 s).
- Paltime (PTN against the draft's PTD): faults on drawn lines 316 against 314, all on lines 0-5 and 260-261 (the
  power-on set-up, the display off), as TM3I.
- Palline (actual palette by line): play 1's walk dumps (ticks 30-1590: the car at 30, the light at 150-300) against
  test ROM 30's (WC2): in every dump only the HUD's test number differs (41-45 pixels, lines 0-7, x 17-23). The window
  at round 1's start (SP/tm3k_work/O31, C2's run) was made but not compared.
- The pace: 299 ticks in 10 s (PLAY 30.374 s, the draft's). make test: 190 tests OK.
- Not run: idle 110 s, no OPL4, no V9990.

**4. The harness (tools/v9k/tm3k/play.tcl).** C2 lifts V9_HOLD at READY?'s end, so tm2c.tcl's PLAY came 1.2 s early.
play.tcl takes PLAY at V9_HOLD's second write of 0 after READY (the shutter's end: 30.374 s, the draft's), and pokes
lives 1 only once: poked every 0.5 s, it let RoboCop come back for 77 s and GAMEOVER never came. tm2c.tcl's tc_next
`after info` loop failed once at gameA's end (the PACE event's quotes): ti_cancel instead. C2's c2pt.tcl replaces the
tm2c procs of a session: run it last or alone.

**Test ROM 31: not built.** Branch tm3k holds the merge, TM3J's name entry (the blink one frame late twice) and these
tools; the try is on tm3k-di.

## TM3L (2026-12-03): the blink tried with the entry's two cells written straight to the V9990: they end before the VBL, but the entry's pictures then differ; TM3J's entry kept; no test ROM 31

Branch tm3l from tm3k (a423847), clone SP/v9k/tm3c; the try on branch tm3l-fast (4560839). openMSX, FS-A1GT + gfx9000 +
moonsound, seed 41; the B1 draft is TM3F's build (50cd5a67), its front runs TM3J's (SP/tm3j_work/F4); test ROM 30 is
989b84cc. Runs in SP/tm3l_work; the harness in tools/v9k/tm3l.

**1. The blink.**
- **Measured** (tools/v9k/tm3l/pr.tcl on TM3K's head, run E0): the entry's 323 cells take 1.18 ms each in openMSX (the
  layer's port 99h pairs); be_vbl is read 1.57 ms before the V9990's VBL; the two cells after it take 2.72 ms (1.26 and
  1.47) and end 1.23 ms after that VBL; the tune's request (50.164648 s) comes after the music tick (50.163699 s).
- **Ruled out:** a faster path for every cell. The 321 cells before be_vbl would end many frames sooner and move
  be_vbl's frame, so the entry's first picture would move too.
- **Tried (tm3l-fast):** bt_cellxf (msx/far15.asm). It draws bt_cellxy's cell with its rows written straight to the
  V9990's R#0-R#2 and P#0: the layer's port writes, in its order, with the layer's R#14 kept. It is used only for
  x_bt_entry's two cells after be_vbl. Build 56f62889 (V9_TESTID 31; run F/ne2).
  - **Verified:** the cells end before the VBL. The V9990's VBL is at 50.163276 s, the display comes on at 50.163315 s
    and the tune is asked at 50.163351 s; the music tick takes the request at 50.163602 s, as in the draft.
  - **Verified:** but the entry's pictures differ from its first picture on. Against TM3K's head with the same timing
    (E0, game over at the same 45.498 s): 158 of 182 frames differ, about 1,500 pixels each (1,516 at 50.1800 s).
    Against the draft, aligned (see 2): 290 frames differ, 50.1966-55.0206 s.
  - **Not located** within the budget. Inference: that count is the size of the edited row, which suggests its pens
    6-7 (the blink's colours) rather than the two cells.
- **Kept: TM3J's entry** (tm3l's code is tm3k's). **Verified:** its frames against the draft, aligned (F/de against
  E0/ne0: the entry's first 182 frames, both blinks included): 180 identical. **50.2801 and 50.8475 s differ, 349
  pixels each** (y 48-54: the edited row's blink colours, one frame late), as in TM3J.

**2. The harness.**
- **Verified:** TM3K's forced game over (tools/v9k/tm3k/play.tcl) does not always come. GAMEOVER came in 5 of 8 runs:
  45.498 s, and 40.477 s without the OPL4. In the other 3 (n0, ne, ne1) RoboCop never died after OVER (42.874 s), and
  in the first run without the OPL4 he never died after 37.853 s.
- **Settled in the comparison:** the draft's runs (F4) have GAMEOVER at 45.513 s, one V9990 frame later (bt_entry at
  49.780261 against 49.763612 s). tools/v9k/tm3h/cmpf.py's SHIFT -0.0167 pairs the draft's frames with ours one frame
  earlier.
- **Verified:** tm2c.tcl's tc_next `after info` loop stopped the queue again at gameA's end (the PACE event pending). In
  the session it was replaced by ti.tcl's ti_cancel.

**3. The checks.** Build 56f62889 unless said. Its fast path runs only in the name entry, so the results hold for
tm3l's code everywhere but the entry (the code after bt_chars moved 120 bytes).
- **The frames against the draft:**
  - from power-on: 1,003 of 1,004 identical (the accepted bar at 12.8999 s, 14 pixels);
  - after the reset: 1,102 of 1,103 (the 14-pixel bar at 44.2478 s);
  - **after GAME OVER: not concluded.** gameB against the draft, aligned: 1,993 of 2,268 identical, 275 differ: 52.2005
    s (10 pixels), then the attract at 72.23-74.39 s and 81.29-82.74 s (937 to 26,521 pixels a frame). The entry's
    code is not run there;
  - the name entry: see 1.
- **The window at round 1's start** (palline, 200 frames from READY? against test ROM 30's run c2w/O30): only the HUD's
  test number differs (62 dumps; lines 0-7, x 17-23; 3,462 pixels in all).
- **The play:**
  - palline at the car and the light (play 1's walk dumps, N3 against WC2): only the HUD's test number differs (45
    pixels, lines 0-7, x 17-23) in every dump;
  - the walks' logic bytes are identical at every tick of the 3 plays (1,595, 1,595 and 100 ticks) against the draft's
    FINW and against WC2; the plays start at 38.73, 116.06 and 193.51 s.
- **The OPL4:** N2 against WC2: 206 alike; N2 against N3: 206 alike. N1 (the session's first walk) against N2: 13
  differ, as in TM3K.
- **The io trace** (N1): R#6 05h only (7 writes, the first at 7.4446 s); P#0 read twice (5.046 s); no P#2 access;
  14,117 commands, each with all 21 registers.
- **Paltime** (PTN against the draft's PTD): faults on drawn lines, 316 against 314, all on lines 0-5 and 260-261 (the
  power-on set-up, the display off), as in TM3I and TM3K.
- **Idle:** no key for 110 s from a fresh power-on, in a new openMSX process: IM 2, SP CFC3, the front running.
- **No OPL4:** GAME OVER at 40.477 s and the front again at 44.703 s. **No V9990:** the refusal text.
- **The pace:** 299 ticks in 10 s (PLAY 30.374 s); 300 without the OPL4.
- **make test:** OK (skipped=18).

**Test ROM 31: not built.** The frames after GAME OVER are not concluded, and the fast path changes the entry's
pictures. Branch tm3l holds TM3K's code (the blink one frame late twice), this ledger and the harness. The try is on
tm3l-fast. To do:
- locate bt_cellxf's difference, or rebuild tm3l with V9_TESTID 31 and run its entry;
- settle gameB's attract differences (a run whose game over comes at the draft's 45.513 s, or the draft run again in
  the same session).

## TM3M (2026-12-03): after GAME OVER against test ROM 30, with the game over forced at the same tick: 273 frames still differ, so they come from the front in P1, not from the play's timing; no test ROM 31

Branch tm3m from tm3l (30c1ebe), clone SP/v9k/tm3c: V9_TESTID 31 (e3335a7), nothing else in the code. Build 29612459
(make rom TAG=31: test tag TEST31; not sent). Test ROM 30: SP/fresh30's build (989b84cc, the SHA of MAIN/build/msx's).
openMSX, FS-A1GT + gfx9000 + moonsound, seed 41, tools/v9k/tm3i/ti.tcl + tools/v9k/tm3k/play.tcl; gameB on lane a and
the entry on lane b, each ROM after the other in one session (tools/v9k/tm3m/ga.tcl, gb.tcl); runs in SP/tm3m_work.

**1. The harness.**
- **Verified:** play.tcl's forced game over (lives 1, energy 0 every 0.5 s from PLAY + 12.5 s) never came with test ROM
  30: OVER at 42.874 s, no death till the run's end at 120 s (gameB and entry alike). It waits for the game's own check
  (msx/shots.asm r_jumpcheck), which runs in some of RoboCop's states only.
- **Settled:** ga.tcl and gb.tcl force it at the tk_go of logic tick 360 (tm2c.tcl's tc_nt): lives 1, energy 0, and the
  death as r_jumpcheck's rj0 starts it (r_f236 bit 6, r_next 6). tm2c.tcl's tc_next loop over `after info` is replaced by
  ti.tcl's ti_cancel.
- **Verified:** in the four runs OVER at 42.853899 s (tick 360), GAMEOVER at 45.433 s, BTOVER at 49.430 s; in the entry
  runs MODE4 at 49.545383 s and x_bt_entry at 49.697 s: the same frames in both ROMs.

**2. After GAME OVER against test ROM 30** (G/B30 against G/B31, cmpf.py, no shift):
- **Verified:** 2,259 frames paired, 1,986 identical, 273 differ: 52.1170 s (10 pixels), then the attract at 72.14-74.3 s
  (937 pixels and more) and 81.2-82.66 s (up to 7,471 pixels a frame); 61 runs in all (SP/tm3m_work/cmp_G.txt).
- **So the draft's differences come from the front in P1, not from the play's timing:** TM3L's (275 frames: 52.2005 s,
  72.23-74.39 s, 81.29-82.74 s, against the draft, aligned) are the same ones, 0.065-0.085 s earlier with this game over.
- **Verified,** the front's events after GAMEOVER (416 in each run): the first divergence is at the front's start.
  fr_title comes at 49.5875 s in the candidate against 49.6078 s. zj_end comes at 49.7369 s (vbl_count 2) against
  49.7048 s (vbl_count 0): two frames later. bp_type then runs at the same times (from 50.3050 s).
- **Not located** within the budget (50 tool calls): which of the P1 front's steps after a game makes the 52.1 s frame
  and the attract's title sequence at 72.1 s and 81.2 s differ. No change made to the front.

**3. The name entry** (E/e30 against E/e31, the same run form): 1,124 frames paired, 1,122 identical; 50.1966 and
50.7641 s differ, 349 pixels each: the two accepted blink frames (TM3L's 50.2801 and 50.8475 s with its game over).

**4. make test:** OK (skipped=18).

**Test ROM 31: not built** (no files): the frames after GAME OVER differ from test ROM 30's in 273 frames, and their
cause in the front in P1 is not fixed. To do:
- locate the post-game front's difference: from x_front's epoch (49.547 s, the same in both) to zj_end (2 frames later in
  the candidate), and the attract's title steps at 72.1 s and 81.2 s (fr_title, fs_slide, fs_pal: the .ev E lines);
- fix it, run tools/v9k/tm3m/ga.tcl and gb.tcl again (with the same tick-360 game over), then test ROM 31.

## TM3N (2026-12-03): the 273 frames after GAME OVER are the attract's own in P1, from power-on as well: the play leaves nothing behind; P1's commands in openMSX are slower than B1's (the film, the logo's static); no fix, no test ROM 31

Branch tm3n from tm3m (8153d6a), clone SP/v9k/tm3c: no code change; tools/v9k/tm3n/pa.tcl (the attract from power-on
with no key, test ROM 30 against the candidate b31, 29612459) and cmpev.py (two runs' events paired). Runs in
SP/tm3n_work (openMSX, FS-A1GT + gfx9000 + moonsound, seed 41, lane a).

**1. What the play leaves.**
- **Verified** (the front's dumps): R#6-R#28 at the front after GAME OVER are power-on's (R#6 05h, R#8 42h then C2h,
  R#9 01h, R#13 00h, R#15 00h, R#21 F8h, R#25 0Ch, R#26-R#28 00h); at 81.2-82.1 s layer A's page-1 view (rows 0-26,
  columns 32-63) has no wrong name, page 1 holds the logo alone and is shown (R#20 20h) from 81.22 s.
- **Verified:** the earlier runs never reached the film. tools/v9k/tm3i/ti.tcl's gameA presses START at 15 s (the
  story; its dumps 10.3-28.8 s), the reset run starts a game at 48 s, and the film starts at fr_title + 21.1 s.

**2. From power-on with no key** (pa.tcl: gameA's START cancelled, the dumps 29.0-46.0 s; tools/v9k/tm3h/cmpf.py):
- **Verified:** 1,019 frames paired, 826 identical, 193 differ: the film at 32.93-35.09 s (16 runs) and the logo's
  static at 41.99-43.47 s (44 runs). 59 of these 60 runs are TM3M's after GAME OVER one for one: 39.217 s later, the
  same frame and pixel counts (937, 14,421, 26,521, ... 7,471). The 60th is one more static frame (43.4725 s).
- **Verified,** the events (cmpev.py): the film's step at vbl 63 ends with fs_pal at vbl 66 in the candidate against 64
  (32.9462 s against 32.9108 s; after GAME OVER 72.1633 against 72.1280 s); the next cycle's bp_screen comes two VBLs
  later (47.877 s, vbl 193, against 47.844 s, 191; after GAME OVER at 87.06 s, the same).
- **Verified,** the first run (the dumps at 10.3-28.8 s, BEST PLAYERS and PRIME DIRECTIVES): 1,096 of 1,097 identical;
  12.8999 s differs (14 pixels), TM3L's accepted bar. Its twin after GAME OVER is the 52.117 s frame (10 pixels): both
  at fr_title + 2.530 s.

**3. The cause.**
- **Verified** (openMSX 22, src/video/v9990/V9990CmdEngine.cc, the copy in build/archive/rh1/sources): a command's
  rate in UC ticks (42.95 MHz) a pixel, sprites off: P1's LMMV 25 in the display area and 9 outside it or with the
  display off, LMMM 52 and 18; B1's at 4 bits LMMV 6 and 6, LMMM 9 and 9. R#8's DISP takes effect at the next frame's
  start.
- **Verified** (the events): a 212-line page fill takes 23-26 ms in P1 in the film against 7.7-8.0 ms in B1. The film's
  step at vbl 63 (pages 1 and 2 black, a 4-line copy, a 46 x 63 copy, then its palette) takes 52 ms in P1 against 17 ms,
  so its palette comes two VBLs later. The reveal's copies of 64-127 lines take 20-40 ms in P1 against 3-7 ms, so some
  of its page changes come a VBL later.
- **Verified:** the bp_screen fill after GAME OVER takes 39.9 ms to zj_end against 11.6 ms at power-on, because the
  display-on write before it takes effect at a frame start that comes during the fill after GAME OVER (the V9990's frame
  phase at x_front) and after it at power-on. Its picture is the same (fr_pq at the same VBL in both builds).
- **Inference:** the static one frame later comes from the title's countdown (fr_loop, a VBL at a time). After the
  film, page 1's fill, which the logo's copy waits for (lg_prep), holds the CPU about 30 ms in P1 (8 ms in B1), so
  the countdown starts a VBL later.

**4. No fix** (none was made): the play leaves nothing that the front must undo, so the brief's fix in the front's path
after a game has no target. The film's step at vbl 63 needs about 52 ms of P1 commands before the VBL that shows it
(17 ms in B1): openMSX's P1 rates cannot give it. **Test ROM 31: not built** (no files). The other checks were not run
again (no code change).

**For the main thread's decision:**
- (A) accept the P1 attract's later frames as a known difference: the film's palette and page changes one or two VBLs
  late at its step at vbl 63 and in the reveal, and the logo's static a frame later. Nothing else differs.
- (B) keep test ROM 30's B1 front.
- (C) a P1-specific film and title. The countdown would be counted from the film's end (the logo's 44 runs, inference),
  and the clears done ahead in idle frames. Even then the step at vbl 63 cannot reach the draft's VBL in openMSX
  unless its two page fills are avoided.

## TM3O (2026-12-03): the P1 attract on test ROM 30's frames (the film's slow commands into hidden pages ahead, its palettes not waiting, the countdown from the film's end, the logo's clear only its lines); test ROM 31 not built (checks unfinished within the budget)

Branch tm3o from tm3n (63a9e23), clone SP/v9k/tm3c: 76a0e58 (the change, tools/v9k/tm3o's runs) and this ledger. Build
ba741212 (make rom TAG=31; not sent): only bank 32 (the front's code) and the film's banks 139-142 differ from TM3M's
candidate 29612459. Runs in SP/tm3o_work (openMSX, FS-A1GT + gfx9000 + moonsound, seed 41).

**1. Feasible (item 3), made.**
- tools/msxfilm.py: the silhouette's steps (1334-1352) and the reveal's (1420-1464) start their commands at the VBL from
  which their page is hidden (the last step's VBL; 1420's 3 VBLs before it), so P1's slow copies get 2-3 frames instead
  of 1; each page is shown at the same frame as before (05 after a wait to the step's VBL less one). At 1333 only page
  2's lines 0-87 are cleared (the gun and its shots drew nowhere else in pages 1-2), page 1's lines 0-87 with step
  1337's commands from 1334 (page 1 hidden since 1332): test ROM 30 showed page 2 whole with the silhouette's palette
  at 1334, and so does P1 now.
- msx/far3.asm (V9K): the film's palettes by fs_paln, without fs_pal's wait for the command (B1's film never waited);
  fr_loop's countdown less the VBLs since the film's end (P1's page-1 fill held the CPU past the next VBL, B1's did not);
  fr_logo's end clears only the logo's lines 36-91 of page 1 (the rest black since lg_prep). renderlint: fs_paln is a
  new entry point (tools/renderlint_known.txt).

**2. The checks (verified unless said).**
- The attract from power-on with no key, dumps 10.3-50.6 s (tools/v9k/tm3o/pa.tcl, through the second bp_screen) against
  test ROM 30: 2,404 frames paired, 2,402 identical; 12.8999 s (14 pixels) and 50.2647 s (13 pixels) differ, the
  accepted cursor bar at bp_screen + 2.417 s in both cycles. The second bp_screen at the same VBL (191) in both.
- After GAME OVER (ga.tcl): 2,259 paired, 2,258 identical; 52.1170 s (10 pixels), the accepted bar. Test ROM 30's
  last 5 frames (87.41-87.48 s) have no pair: the run's tail. The bp_screen after the attract at 87.061 s in both.
- The name entry (gb.tcl): 1,124 paired, 1,122 identical; 50.1966 and 50.7641 s (349 pixels each), the accepted blink.
- A fresh session's first run never gets ga/gb's forced game over (e30 first: no OVER in 120 s): ga.tcl and gb.tcl now
  start with a throwaway run (x31); B30, B31, e30 and e31 all OVER at tick 360 (42.853899 s).
- The reset: test ROM 30's run R30 is void (it followed the throwaway 'rmeas' run in its session: 400 dumps of 1,103).
  R31 against TM3L's draft run F/dR (the B1 front): 1,103 paired, 1,102 identical; 44.2478 s (14 pixels), the bar.
- The walks (wb.tcl): N2's logic log identical to TM3L's N2; N1's lacks TM3L's N1's S samples at 31.5-38 s (lines
  63-76); PTN's logic and V9990 logs identical to TM3L's PTN; its paltime.txt differs (not analysed).
- Not verified: the io trace's rules (tools/v9k/tm3j/ioch.py does not read N1/io.txt's form); the OPL4's sequences.
- Idle: no key for 110 s from a fresh power-on in a new openMSX process: IM 2, SP CFBF, the front running at 110 s.
- No OPL4 (FS-A1GT + gfx9000): not finished within the budget. No V9990: not finished within the budget.
- The pace: 299 ticks in 10 s (B31, e31). make test: OK (renderlint with fs_paln's entry).

**3. Test ROM 31: not built** (the 80-call budget). To do: test ROM 30's reset run again (alone, or after a gameA run),
the io rules on N1/io.txt, paltime's difference, then test ROM 31 (tools/v9k/tm3o/mknotes.py: blink note only).

## TM3P (2026-12-03): TM3O's unfinished checks (the reset, the walks, paltime, the io rules, the OPL4, no OPL4, no V9990) all pass; test ROM 31 built from a fresh clone

Branch tm3p from tm3o (1d0cae3), clone SP/v9k/tm3c; no code change. Runs in SP/tm3p_work (two openMSX lanes, FS-A1GT +
gfx9000 + moonsound unless said, seed 41) on TM3O's build ba741212, the final build. The harness: tools/v9k/tm3p.

**2. The reset: verified.** Test ROM 30's R30 again, after a gameA run (A30) in a fresh session (rsp.tcl): its events as
R31's (START 15.000, READY 27.929, PLAY 30.374, RESET 33.000, START 48.000, READY 60.929, PLAY 62.154, END 70.000, 248
ticks). Against TM3O's R31: 1,103 frames paired, 1,102 identical; 44.2478 s (14 pixels), the accepted bar.

**3. The walks: verified** (wbp.tcl: N1, N2, PTN in a fresh session, then test ROM 30's PTN as PT30).
- N1's S samples: the harness. The new N1, again the session's first walk, has all 399 samples (31.5-38 s included) and
  its k4f_log.txt is byte-identical to TM3L's N1. TM3O's N1 files were damaged in the writing: io.txt has 3 interleaved
  lines at 30.25-36.57 s (two writers on one file), tb.txt lacks play 1's R line (13 lines differ), k4f_log.txt lacks
  21 samples (31.5-38.0 and 39.0-42.0 s). TM3O's N2 and PTN are whole.
- The logic bytes (tb.txt, 32 bytes a tick): N1 and N2, 3,290 ticks each, identical at every tick to TM3L's N1 and N2
  and to test ROM 30's walk (c2w/WC2); the plays start at 38.7303, 116.0636 and 193.5126 s in all. PTN's k4f_log,
  v9r_log and v9r_res are identical to TM3L's PTN; against PT30, v9r_log and v9r_res identical, k4f_log only in 35
  samples' SP at 9.5-38.0 s (the front and the opening, the front's code), none from the round's start.

**4. Paltime: verified.**
- Against TM3L's PTN: identical (18,823,865 bytes, as TM3K's). TM3O read its file while the walk's paltime channel was
  still open (nothing closes it after the walk; its last buffered bytes reach the file at a flush or the session's end:
  TM3O's file is 13 min younger than its DONE). Here the file lacked 1,113 bytes until the channel was flushed.
- Against test ROM 30 (PT30, the same walk): power-on to 8.6 s, 198 writes, same times and values (the writer at A69F
  for A439: moved with the front's bank); 8.6-10.0 s, 51 writes, same values, under 1 us apart; START to the round
  (10.0-38.73 s: the front's START path, READY?, the opening window), 13,884 writes in both by the same RAM writer
  (CA33/CA39/CA3F for CA14/CA1A/CA20, 31 bytes on), 10,125 of them 1-12 us apart and 208 positions in another order:
  the band interrupt's latency follows the main code, the P1 front's instead of B1's; all in the blanks, and the frames
  there match test ROM 30's (item 2's reset run, START to PLAY + 3.8 s). The round (38.7303-100.0 s): 679,029 writes,
  identical in time and value (writers A556/A69F for A2F0/A439). 39 writes past 100.0 s only in PTN: the run's tail.
- Drawn lines: PTN 316 writes, PT30 314, all by BPD_DE+356 at the power-on set-up (7.4446 s, 2 frames, the display
  off) on display lines 0-5 and 260-261 in both: no write on a drawn line where test ROM 30 has none.

**5. The io rules: verified** (the new N1/io.txt, no damaged line; tools/v9k/tm3j/ioch.py reads it as is): R#6 05h only
(7 writes, the first at 7.4446 s); P#0 read twice (5.046 s, the start-up check); no P#2 access; 14,117 commands, each
with all 21 registers.

**6. The OPL4: verified.** N2 against test ROM 30's walk (WC2): 206 registers' sequences alike, 0 differ; against TM3L's
N2: 206 alike.

**7a. No OPL4, no V9990: verified** (iap.tcl). FS-A1GT + gfx9000: a session's first run never gets the forced game over
(as TM3O found): noms played round 1 to 120 s, no fault. noms2 and noms3: READY 22.907, PLAY 25.353, OVER 37.853, GAME
OVER 40.477, the front at 44.703 s (as TM3L's noms3); noms3's watchpoints on the film's bank selects (132-143): the
film read from 62.213 to 82.321 s, then nothing to 96.0 s, where the front still runs (PC A012, SP CFC3, IM 2). FS-A1GT
alone: the refusal text at 9 s, identical to TM3L's.

**7. Test ROM 31: built.** The fresh clone SP/tm3p_fresh (`git clone -b tm3p`, arcade/robocop.zip copied): make rom, make rom TAG=31 and make test (OK (skipped=16)) pass; its ROM's SHA-256 ba741212b2d0bb276c4f1f206148c5ca92d12480b25a7b4df4be6c66e307cb7a equals the clone's build (TM3O's ba741212). On screen: the HUD shows 31 above the lives (N1's play dump at tick 30; test ROM 30's walk shows 30 there), the turbo R's own screen "ROBOCOP V9K TEST31" (noms2's end). The 4 files, in SP/v9k/tm3c/build/msx (tools/v9k/tm3o/mknotes.py from test ROM 30's notes as sent; the blink under "Known missing or wrong"): ROBOCOP_ARCADE_V9990_test31.ROM, ROBOCOP_ARCADE_V9990_test31.txt, ROBOCOP_ARCADE_V9990_test31_TESTERS.txt, robocop_v9990_test31.tcl.

## Test ROM 31 sent and published with probe 4 (2026-12-03, the main thread)
- **The build:** tm3p (d53e97e) merged into main as ca68263. A fresh clone of main builds the same ROM (SHA-256
  ba741212...7cb7a); make test: 190 tests OK (16 skipped). `make probe4` gives probe 4's ROM unchanged (b5bb5489...1c83).
- **Sent to the user,** then published on the user's order ("publique ambos no release"): one pre-release, test-31, with
  the test ROM's four files and probe 4's two.
- **Text fixes before publishing** (no ROM changed):
  - probe 4's page says it comes with test ROM 31 and starts the V9990 and the OPL4 exactly as test ROM 31 does.
    Verified: test ROM 31's start-up is test ROM 28's plus vf_pon after vb_init, which sets up the front's views and
    starts no chip. Picture 2's set-up a is test ROM 31's; the probe's own screen still calls it test ROM 28's;
  - the testers' page: real machines have tried test ROM 20, so this round is not their first test;
  - the notes' last line: built from main.
- **The files' SHA-256:**
  - the ROM: ba741212b2d0bb276c4f1f206148c5ca92d12480b25a7b4df4be6c66e307cb7a;
  - the notes: 898b560962232b3c7f40862549bf6fe345a562a06f72fd896d26291bed7476b9;
  - the testers' page: bdabea3c060ca7a9debdbbd1de501e32c9682b8a082fcb659d011e60967e6596;
  - the openMSX script: 6eda3ed350a251b25a3e959d794246755a5f944d6fd3310a8cadc0ed89345c28;
  - probe 4's ROM: b5bb548985b5405661106401fba3436af82654d25a84ed16909c8e40aa1b1c83;
  - probe 4's page: 88148a82998b3e0e16bc2187774435fa1c74be92598f8f05c9bf0bf17fbfe92a.
- **Is a new probe needed?** No. This is the main thread's judgement, told to the user.
  - Probe 4 covers what the reports on test ROM 20 left open: chip or FPGA, the VRAM, the bands, layer B and the OPL4.
  - Test ROM 31 starts the chips as test ROM 28 does.
  - What test ROM 31 adds, the front drawn by P1's commands, is not in the probe. The testers see it on the title and
    the attract.
  - A probe of P1's commands comes only if a report shows the front wrong on a board.

## M1W (2026-12-03): round 1's "window gunman" (record 12) is the traffic light's red lamp, shown since K3t: nothing to port; where the arcade closes the window

Branch m1w (scratchpad clone SP/v9k/m1w, from main d48111c). Sources: REA (Ghidra, build/arcade/maincpu.bin), MAME 0.289
(tools/v9k/m1w/mamecont.lua and rows.py; the run in SP/m1w_work/cont), K3j, K3r, K3t-K3v, robocop-arcade's tag v1.0.0.

- **V [M1W], record 12 is not a gunman.** The record ($DC48, tools/spawnlist.py): type $07 variant 1, trigger (815, 304),
  at (824, 304), palette 4 (+$13), energy 0 (+$17). Its handler `obj_07` ($8C0A, REA, 11 instructions): when +$1B is 0,
  +$12 turns between 1 and 2, +$29 1, +$1B 16; then +$1B - 1. It never moves, fires or tests a hit. Its frames ($3921A):
  1 = $39222, one piece (cell $8B, palette 4, flipped); 2 = $385E6, no piece. One 16 x 16 cell, shown 16 ticks of every
  32: the traffic light's red lamp (MAME's picture: build/v9k/previews_k3t/7_traffic_light_phases.png, lit at tick 412,
  dark at 414).
- **V [M1W], the facts the brief gave him belong to others.** The 48 x 32 gunman in palette 10, hit only at $D59E
  (-52, -64, 4, 16), firing ED-209's shells, is the van's window gunman: part of map 2's $0C. The MSX2 edition's "window
  gunman" (FIX27, msx/field.asm) is the gunman up high ($02) in his window; release 1.0.0 plays no $07 either (its
  tools/spawnlist.py: PORTED 01 02 05 1D 2B).
- **V [M1W], this edition already shows record 12:** K3t (af86ca4) made the lamp layer A's entry 7, red or black by the
  blank's last run; K3u keeps its phase from the trigger's tick, as the arcade's spawn; K3v (8df27f0) draws the whole light
  as the user chose (K3u's row 4). Nothing has touched V9_LMP_RED since af86ca4. The comparisons count rec12 as never let
  out only because no object stands for it in the port's slots (as rec0, the police car).
- **I [M1W]:** test ROM 31's notes ("the gunman in a window early in round 1 is not in the game yet") come from K4j's label
  (the sym's early name "window gunman" for $07, refuted by K3r). Round 1's gunmen in windows are records 19-48 ($02,
  from x 1087); every one comes but rec48 (K4k: at 736 in PG, the arcade's 752; elsewhere it waits for room to the
  round's end, one of the known characters that never came).
- **Nothing ported; the ROM unchanged:** `make rom TAG=31` from this branch gives build/rom/game_v9k_test31.rom, SHA-256
  ba741212b2d0bb276c4f1f206148c5ca92d12480b25a7b4df4be6c66e307cb7a: test ROM 31's bytes (untagged game_v9k.rom
  48bfa3bb...84a2); make test: 190 tests, OK (16 skipped). The brief's checks (logic bytes, the gate, paltime, the io rules, the
  OPL4, the front, idle, no OPL4, no V9990, the pace) are TM3P's, on this same ROM. Changed: tools/spawnlist.py's name for
  $07, the labels in docs/ARCADE_ANALYSIS.md and K4i's and K4j's lines; added tools/v9k/m1w.
- **V [M1W], the closing window in the arcade (for M1C).**
  - REA: `shutter_close` ($2A1A) has two callers: `main_loop` $3762 (after a map's clear, maps 1-6, before stage_text) and
    `player_restart` $3D78 (a continue: a new life at his place, before its `shutter_open`). None at the game's end:
    CONTINUE?'s count runs out into BEST PLAYERS with no shutter, and no GAME OVER shows with one player (docs/ARCADE_ANALYSIS.md,
    "One life").
  - MAME, a continue (mamecont.lua, every frame, frames from power-on: coin 200, start 260, energy 0 at 860; $3E 922;
    $C0, $01 953-954; $3C 955; coin 1301, start 1340): $30 at 1404; the first black rows at 1407; the even rows from the
    top (0, 2, ...) and the odd ones from the bottom (239, 237, ...), 2 a side a frame, meet at the centre at 1436;
    then the other rows from the edges in, 2 a side a frame, all 240 rows black at 1467 (63 frames after the $30). Rows
    226-239 were black already (the HUD gone under CONTINUE?). $30 again at 1481, the opening from 1483 (the same frames
    reversed).
  - MAME, the round's end (docs/ARCADE_ANALYSIS.md, "The stage's end", build/mame/endfx): STAGE CLEAR and the jingle $3B at
    3001, $30 at 3331, the same order (the in-between rows from the edges in, 2 a side a frame, to 3360, rows 119-120 with
    the last step; then the others), black at 3390; then stage_text. **I:** the continue's capture puts the first rows 3
    frames and the black 63 frames after the $30, the round end's notes 59: M1C measures the round's end frame by frame,
    as TM3C did for the opening.

## M1C (2026-12-04): the closing shutter in P1 at map 1's end and at a new life; not finished, no test ROM 32

### MAME (verified)
- **A continue** (M1W's tools/v9k/m1w/mamecont.lua snapshots, frames from power-on): $30 at 1404; rows from 1407, one
  step a frame: the top's even rows 0-118 and the bottom's odd rows 239-121, 2 a side (1407-1436); rows 119 and 120
  (1437); the top's odd rows 1-115 and the bottom's even rows 238-124, 2 a side (1438-1466); rows 117 and 122 (1467):
  all 240 black after 61 frames. No open row changes meanwhile: the picture is frozen (the CONTINUE? scene, HUD gone).
  Black to 1482; the opening's $30 at 1481, its rows from 1483 (4 a side, then 2, as the round's opening).
- **The round's end** (robocop-arcade's build/mame/endfx snapshots, snapshot i = control frame 3300 + i, matching the
  ledger's 3360 and 3390): the same 61 frames of rows, 3330-3390, frozen; its $30 at 3331, a frame after the first rows.
  A new MAME run (mameplayer LONG=1) died before the clear: not captured again.
- M1W's 63 and 59 frames are the $30's places: 3 frames before the rows at a continue, 1 after them at the round's end.
- Never at the game's end (M1W). Not in scope: the arcade shows no GAME OVER with one player; this edition does.

### Before M1C (test ROM 31, openMSX run A3)
- A new life: sd_life's $30, the new life at once, no shutter. Map 1's end (flow forced to 1): no $30, no shutter, then
  the front (R#8 C2, V9_HOLD 2 at 100 s). M1C's build behaves the same after its closing.

### What changed (branch m1c)
- msx/v9k/v9boot.asm: v9b_eclose (map 1's end, from msx/far2.asm xfg_v0) and v9b_lclose (a new life, from
  msx/cold_far.asm sd_life): layer A's picture composed into D (vo_comp), switched in a blank with each shown sprite on a
  masked cell (whole copies), then MAME's 61 frames of rows (D's line black, each masked cell's line clear) with the
  bands running. v9b_lopen (msx/game.asm after the new life's first picture): v9b_open's shutter without READY?, its
  $30 at least 14 frames after the closing's end. A new life's $30 is now played by the closing, after its preparation,
  2-3 frames before the rows.
- msx/v9k/v9gate.asm moved to FAR24 (msx/far24.asm; msx/equ.inc g_*f at FAR_AT+15..+27; 5 callers): FAR30 had 390 bytes.

### Checks (openMSX FS-A1GT + gfx9000 + moonsound, seed 41)
- Build 817aeb80 (the $30 still sd_life's), 752 dumps of every V9990 frame through two closings and the openings after:
  the rows as MAME's (the last three steps as 1465-1467; the bottom's first rows already black in the play's picture);
  open rows changed while closing: 0 at the new life, 2 at the round's end (band lines); palline: every variant matches
  the plan in all 752 dumps (58 with a band 1-2 lines late, as known). The new life's opening: 8 rows, then 4 a frame.
  The round's end: first rows 58.441 s, $30 58.450 s (MAME 3330, 3331).
- Final build 6291c560 ($30 moved): the closing's and the opening's $30s 1.76 s apart (MAME 1.28 s). Its dumps were
  lost (the harness's dump hooks removed before the run).
- Walk N1 (final build): R#6 05h only, P#0 read twice (start-up), no P#2, 31,558 commands all with 21 registers.
- Walks N1/N2 (final build) against TM3P's: tools/v9k/tm3b/tb_cmp.py reported only the OPL4's counts (the logic bytes not compared, open): N1: OPL4 data writes: old FM0 16275 FM1 4050 wave 137868; new 16826 3839 137344 wave accesses after the play start: old 6740 (after a clear status read 3860), new 5340 (3180); new without: ['108.1738 w 126 2', '108.1738 r 12; N2: OPL4 data writes: old FM0 16288 FM1 4050 wave 137868; new 16826 3839 137344 wave accesses after the play start: old 6740 (after a clear status read 3860), new 5340 (3180); new without: ['108.1905 w 126 2', '108.1905 r 12;
- make test: OK (build 817aeb80).

### Open, so no test ROM 32
- The new life's black between closing and opening is about 42 frames (MAME 14): the new picture, vo_store and the
  opening's composition fall in it. Its closing starts about 0.39 s after test ROM 31's $30 (the preparation first).
- Not run on the final build: dense dumps, the front from power-on, idle 110 s, no OPL4, no V9990, the pace, paltime;
  the OPL4 sequences not compared (oplreg shows the added $30s and the shift).
- Inference: map 1's layer A has no objects (all (c) scenes), so vo_comp's picture is layer A's; (b) scenes need ovr's.

## M1D (2026-12-04): the new life's black as the arcade's; the closing's start and the round end's last frame still open; no test ROM 32

### Measured (M1C's final build 6291c560, openMSX, a line per V9990 frame)
- A new life: closing's last rows, then vo_store (C's and D's store rows: 19-20 frames), time_init, the new picture, then
  v9b_lopen (vo_comp of C: about 16 frames; 891 LMMM at about 0.3 ms each in openMSX), its $30 about 42 frames after.
- The closing's preparation (D composed, masked cells) about 23 frames before its $30. It cannot run in the play: the
  play's cache misses copy cells from the store under D (msx/v9k/v9r.asm cell_up).

### What changed (branch m1c)
- C is composed behind the closing's rows (msx/v9k/v9boot.asm vo_cstep: a quarter column, 7 LMMM, a frame; the rest
  after the last row, display off). camxw saved (V9_CAM, renderer RAM VARS9+34, free since K3p); v9b_lopen keeps C when
  the camera is the closing's, else composes it.
- The store's rows under C and D come back only at the opening's end (vo9), as at the round's opening. Meanwhile the
  renderer uploads every cache miss by the CPU (cell_up's V9_NSTORE operand, msx/v9k/v9ram.inc CU_NST, set to 0;
  msx/v9k/v9r.asm checks its place).
- vo_comp takes column and row ranges (vo_cmpr).

### Checks (FS-A1GT + gfx9000 + moonsound, seed 41, M1C's harness A: dumps of every V9990 frame)
- **Run A** (half columns, 14 LMMM a frame):
  - the same timing;
  - 4 open rows torn at the new life (159, 151, 19, 25): a step caught by a VI.
- **Run B** (quarter columns, build 7a476398):
  - **The new life:**
    - the closing's $30 at 46.957 s, its rows 57 visible steps;
    - its last rows at 47.994 s;
    - the opening's $30 at 48.228 s: 14 frames of black, as MAME's (1467-1481);
    - the $30s 1.271 s apart (MAME 77 frames);
    - the opening's rows from 48.277 s, 54 steps (8, then 4 a frame), as the round's;
    - open rows changed while closing: 0.
  - **The round's end:**
    - $30 58.462 s;
    - 2 rows (117, 122) differ in the last dump (59.442): the last step was in progress at the last VI, and x_flow_go's
      shutdown then cut the frame's bands. Unchanged from M1C. Not fixed.
  - **palline:** 753 dumps, 92 with a band late; every variant matches the plan.
- In both runs the kill at 34 s did nothing, as in M1C's run A, and the clear at 88 s fell before play. So each run has
  one course of each, not two.

### Open, so no test ROM 32
- **The closing's start:** its $30 is still 0.43 s after test ROM 31's (46.527 s in run A3). D's composition comes
  first.
  - A way: compose D from the death on, with the CPU path set then.
  - It needs the camera fixed through the death, and its cost on the death's pace measured.
- **The round's end's last frame:** see Run B above.
- **Not run on the final build:**
  - the gate's pace (item 4), paltime's drawn-area rule, the io rules;
  - the walks' logic bytes, the OPL4's sequences;
  - the front from power-on, idle, no OPL4, no V9990, make test.
- **Inference, unverified:** cell_up's CPU path (cu_cpu, st_key, cell_send) uploads any key as st_load does. The
  sprites' shapes in the new life's opening were not compared.

## M1E (2026-12-04): the round end's last frame whole; the checks only in part; no test ROM 32

### What changed (branch m1c, 9baa972)
- The round end's last frame (M1D's (b)): the frame of the closing's last rows and two more run with every band, then
  the display goes off in a blank, before x_flow_go's shutdown (msx/v9k/v9boot.asm). V9_TESTID 32 (msx/equ.inc).
- tools/v9k/m1e: the closings' harness with the sprites' slots (hE.tcl: beside each dump a .v9slot, the renderer's
  SLOTKEY at 3100h-32FFh), slots.py, the checks' chains (kchain.tcl, kpost.sh, wE.tcl, paE.tcl, iaE.tcl, idE.tcl,
  chb.tcl, clean.tcl); mknotes32.py: test ROM 32's notes, testers' page and script from test ROM 31's as published
  (--late-close adds (a)'s line).

### Checks (openMSX FS-A1GT + gfx9000 + moonsound, seed 41; the build 5890663a)
Verified:
- The round end, runs A and B (a dump every V9990 frame): the closing's last step (rows 117 and 122) at 59.459 s (A)
  and 65.466 s (B); every later dump has its 212 rows black, and the last one no band burst (palline: 0 pixels off the
  plan). Rows changed while closing (torn or not frozen): 0 in both. palline: A 351 dumps, B 350, every variant as the
  plan.
- The round end's closing rows: the first step closes the arcade's rows 229 and 231 (MAME's third step); the last three
  are MAME's last three (109 111 128 130, 113 115 124 126, 117 122).
- The new life's sounds, runs K and K2 (the harness's deaths at 46.0 s and 56.0 s): the closing's $30 at 46.957 s and
  56.935 s, 0.42 s after the life is lost (46.540 s, 56.520 s); the opening's at 48.228 s (as in M1D's run) and
  58.209 s.
- The new life's sprites, run K2 (K's course again, with the slots' dumps: 445 dumps, 45.958-59.108 s;
  tools/v9k/m1e/slots.py): every sprite whose slot the cache manages shows its key's cell (620 shown, bad 0); the
  cache's misses in the window, 5 at 46.025 s and 4 at 46.292 s, have no key in the store's rows under D.
- The io rules, runs A, B and K: R#6 05h only; P#0 read twice (5.046 s, the start-up check); P#2 never; every command
  (3952, 3952, 8136) with all 21 registers.
- paltime, runs A, B and K: faults only on display lines 0-5 and 260-261 (from 8 s: about 24 a line), the lines of the
  writes with the display off that test ROMs 30 and 31 have (TM3P); none on another line.
- make test passes in a fresh clone of 9baa972; its test ROM 32 is the branch's,
  5890663a8d3b9de5d1a4f4e273d143890e8e9f2b521f19f580aa32cecce3b12b.

Inferred, not verified:
- tools/v9k/m1c/ana.py's "as MAME 0 of 57" pairs our steps with MAME's 61 by index. MAME's steps that close only rows
  already black in the window's bottom rows (237 239, 233 235, and the second pass's 236 238, 232 234) change nothing
  here, so the two lists are shifted by them; only the first three and the last three steps were read.

Not done:
- (a) The new life's closing start: not tried. M1D's timing stays (0.43 s after test ROM 31's $30, M1D);
  mknotes32.py --late-close writes its line in "Known missing or wrong".
- (d) The sprites with fixed patterns (no key: 8802 of the 9422 shown in K2): slots.py compares them with the window's
  first dump, not with the same frames' sprites before the closing; 6016 differ by that measure, which is no verdict.
  One course only, and K2's dumps end at 59.108 s, before its second opening ends.
- palline on the new life: run K has no dumps palline reads; K2's palette log has a broken line at 59.140 s (written
  with the disk full), so palline stops (ValueError) and ana.py has no pictures: the new life's rows and colours were
  not read on this build.
- The gate in FAR24: the cheat lab build (RBV 1) overflows msx/far3.asm (8196 bytes, over a bank's 8192) at test ROM
  31's code and at the branch's, so test ROM 32's courses did not run; test ROM 31's ran in part (K31_PG, K31_SP,
  K31_TW; PS and T stopped at their start), and their analysis failed for lack of disk.
- The walks' logic bytes (tb_cmp.py) and the OPL4's sequences: not run.
- The front from power-on: run (PF/A32), but tools/v9k/tm3h/cmpf.py failed in seq() against test ROM 31's A31, and
  the dumps were then deleted for the disk.
- Idle (110 s, a fresh session), no OPL4, no V9990: not run.

### Open, so no test ROM 32
- The disk: the volume had 0.5-1.5 GiB free through the step (the scratchpad holds over 80 GB of earlier steps'
  runs); openMSX's writes failed ("no space left on device"), and run K2 went on past its END, logging, until stopped.
- Then: the cheat build's 4 bytes; (a) if tried; (d)'s fixed patterns against the frames before the closing, on two
  courses; the checks above not done; then test ROM 32 with mknotes32.py.

## M1G (2026-12-04): the new life's closing start measured, not changed; the new life checked on two courses; the lab build fits

Branch m1c (clone SP/v9k/m1c, not pushed), head after this section; the product build is still 5890663a (V9_TESTID 32,
`make rom TAG=32` rebuilt after the lab change: the same SHA-256). Branch lab31 (d48111c + the lab change). Runs:
SP/m1g_work (T31, T32: the death's timing; mame: the camera; N1: the new life's two courses; lab31, lab32: the cheat
ROMs). Tools: tools/v9k/m1g.

### (a) The closing's start: measured, kept as 1f78519's (no code changed)
Verified (openMSX, FS-A1GT + gfx9000 + moonsound, seed 41, tools/v9k/m1g/tmG.tcl: a line per V9990 frame; test ROM 31
and 5890663a, the same course; their kill at 56.0 s took, the one at 46.0 s did not in these two runs):
- The death: r_state 6 at 56.004 s, sd_life at 56.508 s: 30 V9990 frames, 16 ticks, a picture every 2 frames (15 in
  the 30 frames), the same times on both ROMs.
- Test ROM 31's $30 at 56.508 s (sd_life); 5890663a's at 56.935 s, 25 frames later.
- 5890663a after sd_life: vo_comp (D) 368 ms (22 frames), vo_bnam 9 ms, vo_umap 3 ms, vo_mprep 18 ms, vo_mfull 23 ms,
  the switch and vo_msat, then the $30; the rows' loop 24 ms after it.
- wait_tick's idle time in the death (main to main+3): 345 ms of its 504 ms (68 %), on both ROMs.
- MAME (tools/v9k/m1g/mamecam.lua over M1W's mamecont.lua): the camera words $FF8F7C and $FF8F7E stay 256, 256 from
  frame 840 to 1500 (the death's $3E at 922, the closing's $30 at 1404, the opening's at 1481). The port's camxw: 256
  through the death. RoboCop had not walked in either, so this shows no move, not that none can happen. REA not opened.
Why not built (inference from the numbers above):
- D's composition takes 368 ms; the death's whole idle time is 345 ms, in the lightest scene (RoboCop standing at the
  street's start). Spread over the idle time only, D is not finished at sd_life; spread over more, the death's
  pictures lose their pace (each takes about 11 ms of its 33).
- With D unfinished, its rest and the masks (44 ms) follow the $30: the rows at least 5 frames after it instead of 3,
  more with more enemies. Building it with the four keep checks did not fit the 30 calls.
- So the closing's $30 stays 0.39-0.42 s after the life is lost; mknotes32.py --late-close keeps its line.

### The new life checked whole (5890663a; run N1, tools/v9k/m1g/hG.tcl = M1E's hE.tcl with the slots' dumps)
Kills at 46.0 s (camera 256) and 56.0 s (camera 456: RoboCop walked right 50.0-53.5 s); a dump every V9990 frame from
0.5 s before each kill to 6.5 s after its life was lost (903 dumps). Verified:
- Course 1: life lost 46.540 s; closing $30 46.957 s; 57 visible steps from 47.026 s (rows 229 231, MAME's third) to
  47.994 s (117 122; the last three as MAME's); 14 frames black; opening $30 48.228 s (1.271 s after the closing's);
  its rows 48.277-49.229 s, 54 steps (8, then 4 a frame).
- Course 2: life lost 56.520 s; closing $30 56.905 s; steps 56.972-57.940 s (the same rows); opening $30 58.179 s
  (1.274 s after); its rows 58.224-59.175 s, 54 steps.
- Open rows changed while closing: 0 and 0 (tools/v9k/m1c/ana.py on palline's renders).
- palline: 903 dumps, 104 with a band late; every variant matches the plan.
- Sprites in keyed slots (tools/v9k/m1e/slots.py): bad 0 (its 3658 "bad" are all keyless slots against the window's
  first dump).
- (d) The keyless sprites. The brief's premise does not hold for all of them (msx/v9k/v9r.asm slot_of keys the
  cache's slots 0-175; the masked cells are taken from those (msx/v9k/v9boot.asm vo_cell, from vo_fc down) and lose
  their keys at vo_inval; the HUD's slots from V9_HUD_SLOT0 176 alternate in pairs and are rewritten when the HUD
  changes). Against the dump 0.5 s before each kill, keyless slots 152-175 (masked cells) and 176-243 (the HUD: the
  POWER bar at the death and at the new life) differ, by design. So two checks instead (tools/v9k/m1g/sprchk.py):
  - outside the shutters, every slot shown in two dumps in a row keeps its 16 lines: 4647 and 6488 pairs, changed 0;
  - in the shutters, each shown entry's 16 lines equal the same entry's in the frozen picture (the closing: the last
    dump before its $30; the opening: the first after its last step) or are blank: the closings 22528 lines each, the
    openings 17280 and 23040; other 0; no entry moved or new.
- v9check (K4m's arguments) after each opening (228 and 230 dumps): tiles_bad or store_bad only in the first 33 and 30
  (49.245-49.779 s, 59.192-59.676 s): the store's rows under C and D coming back (vo9's vo_store), and in the first 2-3
  of them tiles_bad (layer A still on C, its view at 0: the checker's camera 0 and 512); those frames' renders equal
  the opening's last frame. No cache miss in those windows (misses at 50.096-50.497 s and 59.792 s, none under D).
  After them: no fault but swap_px. canvas counts layer A's objects, not a fault.
- The io rules (tools/v9k/tm3j/ioch.py): R#6 05h only (3 writes); P#0 read twice (5.046 s, the start-up check); P#2
  never; 8225 commands, all with the 21 registers.
- paltime: faults only on display lines 0-5 and 260-261 (the display-off writes since TM3P); none on another line.
Not done: the round's opening was not dumped, so its store restore was not compared with the new life's.

### The lab build fits
- The cause: msx/far3.asm is a full bank (8192 bytes) in the product; a cheat build added its slot j_cheat_keys (3
  bytes) and a stub's ret (8196).
- The change (all under `if CHEAT`): FAR3 has no cheat slot; every cheat build's F5 and F4 are FAR19's (msx/far19.asm:
  an untagged build's j_gk_far19 slot jumps to x_cheat_keys, msx/cheatkeys.inc there; msx/input.asm lab_keys maps
  FAR19 and calls gk_far19). msx/equ.inc's cheat_keys is unused.
- m1c: `make rom CHEAT=1 INVULN=1` builds (RBV 1); `make rom TAG=32` keeps 5890663a. A tagged lab build (`make rom TAG=93 CHEAT=1
  INVULN=1`) builds too. lab31 (d48111c + the same
  change): its cheat ROM builds; `make rom TAG=31` keeps test ROM 31's ba741212.
- The cheat ROMs, with their labels: SP/m1g_work/lab32 (ea59a63f), SP/m1g_work/lab31 (822731a4). F5 in round 1 ends
  the map on both (tools/v9k/m1g/ckeys.tcl: flow 1 at once).

## M1H (2026-12-04): the last checks fail (the gate after a new life, the walks); no test ROM 32

Branch m1c (clone SP/v9k/m1c, not pushed); the product build is still 5890663a (V9_TESTID 32). Runs: SP/m1h_work.
Tools: tools/v9k/m1h; tools/v9k/tm3h/cmpf.py fixed; tools/v9k/m1e/mknotes32.py --late-restart.

### The gate in FAR24 (K4m's courses): fails
Verified (openMSX FS-A1GT/FS-A1ST + gfx9000 + moonsound; test ROM 31 ba741212 with lab31 822731a4, the branch's
5890663a with lab32 ea59a63f read with FAR24's labels as FAR30's; tools/v9k/m1h/post.sh, SP/m1h_work/post_gate.txt):
- Lines over 16 sprites: test ROM 31 0 in PG, PS, SP, T, L1-L3 (most 14); the branch PG 22 pictures (most 28), PS 22
  (most 28), SP 2 (most 18), T and L1-L3 0.
- Every over-16 picture follows a new life's opening (PG 89.76-90.81 s and 92.56-93.38 s, SP 67.20-67.24 s), display
  lines 140-182.
- At a new life's first tick after the closing every queued enemy comes out in that tick: PG tick 1177 (87.94 s) 9
  (queue 0 records 33-43, queue 2 record 48), SP tick 576 (62.88 s) 9 (queue 0 records 15-24, queues 5 and 6 records
  25, 26). Test ROM 31 at the same new life (SP) lets records 15, 16, 17, 18, 22 in one at a time (61.29-69.06 s).
- Inference, not verified: the closing keeps its lists in LINECNT's RAM (3D00h: VO_USE, msx/v9k/v9boot.asm), so the
  gate's first decision after it reads those instead of the last picture's line counts (the round's opening does the
  same, but its queues start empty: v9b_open zeroes g_wt and g_ref). To try: the counts kept or rebuilt, or no gate
  decision until a picture's counts, after v9b_lclose and v9b_lopen.
- ED-209's first arrival: count 64 (63 ticks after the camera's end), entrance waited 0, in PG and PS on both ROMs.
- Never came: test ROM 31 PG 9, PS 9, SP, T, L1-L3 0; the branch PG 3, PS 3 (camera 1536), SP, T, L1-L3 0: no more.
- Pace (pictures a second, test ROM 31 first): the street 32-46 s (T) 29.82, 29.82; its end 60-72 s (T) 26.96, 27.81,
  (PG) 29.26, 20.65; ED-209's fight 74-86 s (PG) 26.87, 26.95. PG's 60-72 s holds the branch's first new life (no
  picture 61.22-64.57 s); the courses are keyed by time, so after the first death they are no longer test ROM 31's.
- L1, L2 and L3 give the same numbers (seeds 45, 46, 48) on each ROM.

### The walks (tm3b's tick-locked walks, 200 s; N31 test ROM 31, N32 the branch; SP/m1h_work/tb_cmp.txt): fail
- RoboCop's bytes (E020h-E03Fh) identical through tick 1472 of each play; the new lives at ticks 888 and 1253 pause
  the logic 3.39 s and 3.44 s, the bytes equal after them. At tick 1473 the branch sets r_next 6 (he dies; GAME OVER),
  test ROM 31 does not (r_state 0, he walks on to tick 1595). Plays: 1595 ticks and 1488.
- The enemies' bytes (D620h-D67Fh, E9F8h-E9FFh; logged, not compared by tb_cmp.py) differ from tick 476 (57.8 s),
  before any closing: one object's update a tick later (the branch's 477-478 = test ROM 31's 476-477); 328 ticks
  differ in play 1. Cause not found; inference: a gate decision a tick apart (it decides right after a picture).
- REA (build/arcade/maincpu.bin, Ghidra): shutter_close $2A1A calls only wait_vbl1 $17BA (waits for the vblank count
  $FF8004, clears it) and the sound command $199A ($30), between its row writes ($0100 from $FF8098 up and $FF8298
  down, 4 a frame); no task runs in it: the arcade's logic stops during the closing, as ours.
- The OPL4's sequences: not comparable while the walks diverge (registers 206 and 206, sequences identical 40, differ
  166; FM0 writes 16288 and 16697, wave 137868 and 137344).

### The play's restart after each opening (no code changed)
- MAME (m1h_mame.lua: per frame the shutter's row-table writes, read_inputs' and the objects' writes): the round's
  opening $30 at 859, rows 860-920, the first tick 921; a continue's $30 at 1481, rows 1482-1542, the first tick 1543:
  1 frame after the last row.
- Ours (tmH.tcl, tmH2.tcl): the round's $30 29.304 s, 62 steps to 30.354 s, vo_store 30.422 s, the first tick
  30.886 s (0.53 s, about 32 frames, after the last step); a new life's $30 48.228 s, last row 49.229 s, vo_inval
  49.279 s, vo_store 49.350 s, the first tick 49.804 s (0.575 s, about 34 frames). Test ROM 31's notes do not cover it:
  mknotes32.py --late-restart adds "after the window opens, the play starts about half a second later than in the
  arcade".

### The front, idle, no OPL4, no V9990, the HUD: pass
- The front from power-on (pa.tcl's run): test ROM 31 run again (PF31/A31) against 5890663a (PF/A32): 2404 frames
  paired, 2404 identical. cmpf.py: a tag may be another folder's run (DIR/TAG); M1E's call failed in seq() because
  A31 was not in OUT (TM3O's A31 dumps are gone).
- Idle (110 s, fresh power-on, a new openMSX process): IM 2, SP CF9F-CFC5; the OPL4 playing (FM 9314, wavetable 135431
  writes by 90 s, K4m's numbers).
- No OPL4: GAME OVER at 37.85 s, the front running to 120 s; the second run to 80.98 s.
- No V9990: the refusal text (s_none, no test number by design: s_ntr and s_v9k carry it). With the V9990, the turbo
  R's own screen: "ROBOCOP V9K TEST32". The HUD shows 32 (K32_TW at 52.5 s, rendered).
- Fresh clone of m1c (beada4e) from GitHub, make rom TAG=32 and make test: make rom TAG=32 builds 5890663a8d3b9de5d1a4f4e273d143890e8e9f2b521f19f580aa32cecce3b12b (5890663a: the same) ; make test was stopped unfinished at the step's end (M1E's fresh clone of 9baa972 passed it)

### Open, so no test ROM 32
- The gate after a new life (every queued enemy at once, up to 28 sprites on a line).
- The walks: the enemies' tick apart from 57.8 s and RoboCop's death at tick 1473; find what moves the decision.
- Then the courses, the walks and the OPL4's sequences again; test ROM 32 with mknotes32.py --late-close --late-restart.

## M1I (2026-12-04): the gate after a new life fixed; the walks' early difference explained; no test ROM 32

Branch m1c (clone SP/v9k/m1c, not pushed), the fix in ebee843. Product build 983999224504da077d15e042026d2efecfd10c34af0caa7c1866aa1d9d8b9054 (V9_TESTID 32); lab build (CHEAT=1 INVULN=1) a7dd027c. Runs: SP/m1i_work. Tools: tools/v9k/m1i (gl.tcl: the tick-locked walks with every gate call logged; ana.py: two walks compared; romdiff.py: two builds part by part; oplseq.py: the OPL4's register sequences).

### The gate after a new life: fixed
Verified (tm3b's tick-locked walks, 200 s, FS-A1GT + gfx9000 + moonsound; W31 test ROM 31 ba741212, W32 5890663a, W33 98399922):
- Test ROM 31 at the new life (play 1, tick 887, sd_life's tick): the gate reads 3D00h = the death's last picture's counts (picture 886's hash); the street's head refused. Tick 888: the picture after tick 887.
- 5890663a: tick 887's gate calls come after v9b_lclose, inside sd_life's tick, with V9_HOLD A9h (a new life's hold, bit 7): gg_on took any hold as the round's opening and let every head in without counts (8 calls); 3D00h held VO_USE. Tick 888 (after v9b_lopen) read vs_key's code (vo_store at VS_RAM = 3D00h). M1H's inference was the second half.
- The fix: msx/v9k/v9gate.asm gg_on lets heads in only for V9_HOLD 1-7Fh (the round's opening); msx/v9k/v9boot.asm lc_keep and lc_back keep LINECNT (256) at LC_SAVE 2F80h (GWORK and OBJB, each written before it is read) from v9b_lclose's start to its end (vcl9, after vo_inval) and from v9b_lopen's start to its end (vo9, after vo_store; the round's opening as before). The round's opening and the round end's closing unchanged: the round's first tick holds 1, then the gate reads what test ROM 31's reads (the walks' gate lines equal from tick 1).
- W33 against W31: every gate line (verdicts, the counts g_lines reads, GWORK at g_over) equal in order in plays 1 and 2 (3634 and 3634), through both new lives (ticks 887-888, 1252-1253). RoboCop's bytes equal through both plays (1595 ticks each); 5890663a's GAME OVER at tick 1473 is gone.
- K4m's courses (98399922; the lab build with FAR24's labels as FAR30's): lines over 16: 0 in PG, PS, SP, T, L1-L3 (most 14). SP's new life: the waiting records come one at a time with test ROM 31's waits (53, 28, 58, 40 ticks), 3.24 s later (the closing's and opening's pause). Never came: PG 9, PS 9, SP, T, L1-L3 0 (test ROM 31 the same). ED-209: 63 ticks after the camera's end, its entrance waited 0, on both. Pace (pictures a second, test ROM 31 first): T 32-46 s 29.82, 29.82; T 60-72 s 26.96, 27.36; PG 74-86 s 26.87, 27.01; PG 60-72 s holds the new life's pause: outside it 29.26, 28.75 (the courses are keyed by time: after a death they are no longer the same play).

### The walks' early difference (tick 476): explained; not the gate
- The gate's verdicts and counts at ticks 440-480 are equal (83 and 83; 42 pictures with the same counts), and so to the new life.
- The bytes M1H took for the enemies' (D620h-D67Fh, E9F8h-E9FFh) are the play-field objects' drawing job (msx/field.asm, fojob.asm, fieldnb.asm: fo_cb, fo_jcap, fo_pj, fo_nj, xf_*, fo_si) and the crates' and explosion's state. The job issues one V9938 command per feed_step call in the idle time, so its state at a tick's sample moves with the CPU's timing.
- The timing: the branch's ticks fall later (0.3 ms at tick 476, 16-24 ms by tick 580); the V9938's command queue (cmd_t, last_cmd) differs from tick 467, the cadence (tk_n, tk_left) from 541 and 548.
- Its one logic effect: v9g_more (tk_more, run only between a burst's ticks, so by the cadence) calls g_join, which puts a street record waiting apart into the queue with the camera of the moment: test ROM 31 at tick 582 (camera 040Ah), the branch at tick 606 (0410h). The queues are equal after that; only that record's camera word (sp_qc+6) differs, and it stays queued to each play's end (the queue full, its head refused). The enemies' slots (en_*, sl_blk, sp_q, sp_idx) are equal in both plays.
- No cheap way back to the old timing: the per-picture cost is msx/game.asm's V9_HOLD test after each picture (M1C's opening hook, 20 bytes), and the field job reacts to any shift.
- The builds part by part (romdiff.py, test ROM 31's build against 98399922): far32 identical; far3-far18, far20-far23, far25-far29, far31, ramx, snd: relocated words only (the fixed code moved by game.asm's 20 bytes). code: those 20 bytes, the jr across them, the gate's call sites' bank (FAR30 to FAR24) and slots (18 to 15, 21 to 18, 30 to 24, 33 to 27), sd_life's call (3 bytes more); far: ED-209's et_come (bank, slot 27 to 21); far2: x_flow_go's call (8 bytes); far24: the gate's slots (21 bytes) and the gate (2051 bytes); far30: the gate out, the closings in. Not explained yet: far19 (4 bytes at 120; inference: M1G's change to FAR19's slot) and ram2 (1 byte at 3329, 13 to 14). The gate's code against FAR30's old code byte by byte: not done (its verdicts and counts are equal in the walks).

### The OPL4's sequences: not passed
- FM (ports C5h, C7h; each register's values in order): no write added or missing through both new lives up to 96.8 s of W33 (the closings' and openings' $30 writes no FM register). From 96.8 s (tick about 1413, after the second new life; 6.7 s of pauses by then) 1820 FM writes differ. Cause not found (not ED-209's phases: ticks 723 and 787, the same on both).
- The wavetable (port 7Fh): cut by the 200 s run, and the sample data's blocks are logged in other run lengths.

### The new life on one course (N1: tools/v9k/m1g/hG.tcl on 98399922; the kill at 46.0 s did not take, the one at 56.0 s did: life lost 56.520 s)
- The opening: 54 steps 58.224-59.175 s (8 rows, then 4 a frame), M1G's course 2's.
- palline: 1050 dumps, 33 with a band late; every variant matches the plan.
- v9check: the last dumps without tiles_bad or store_bad (swap_px only); the dumps right after the opening not reviewed.
- The io rules: R#6 05h only (3 writes), P#0 read twice (5.046 s), P#2 never, 5341 commands, all with the 21 registers. paltime: faults only on display lines 0-5 and 260-261.
- The sprites (tools/v9k/m1e/slots.py): failed to run (it needs the real FAR30 labels: VO_D).

### Not done, so no test ROM 32
- The front from power-on (pa.tcl): run on 98399922 (SP/m1i_work/PF/A32), not compared (M1H's test ROM 31 dumps, PF31/A31, are gone). Idle 110 s: not run.
- A fresh clone of m1c at ebee843: make rom TAG=32 builds 983999224504... (the same SHA-256); make test ran to its end: test rc=0 (/var/folders/pf/n_y9y79j6q78q37dp_bmnr100000gn/T/tmpzj4ac7s8).
- Next: the FM difference from tick about 1413 (log the music's commands and the driver's channels on both); the gate's code byte by byte; far19's and ram2's bytes; slots.py with the real labels; the front and idle; then test ROM 32.

## M1J (2026-12-04): the last checks on 98399922 pass; test ROM 32 made

Runs: SP/m1j_work. Tools: tools/v9k/m1j (jw.tcl: M1I's walks with the music's and the sounds' commands logged; sndcmp.py: two walks' commands by logic tick and their FM streams tune by tune; fmorph.py: cut FM address/data pairs; gatecmp.py: the gate's code label by label after relocation; jC.tcl: the music tick's nesting probe; the lane files, anaJ.sh, post.sh); tools/v9k/m1g/sprchk.py takes its windows as arguments.

### The OPL4: pass (the same commands at the same ticks); the FM's difference explained
- Walks (tm3b's tick-locked walks, 200 s, FS-A1GT + gfx9000 + moonsound): J31 test ROM 31 (ba741212), J33 98399922. Logged by logic tick: mus_q's writes, sfx's ring writes, op_tune's writes, ok_cmd (the wavetable's commands at the VBL).
- Requests, effects and tunes: 599 equal in order (value, play, tick). The branch adds only the closings' $30: SQ 48 at ticks 887 and 1252 of each play (at 887: 72.565 s, the closing's, and 73.906 s, the opening's; test ROM 31 one, 72.077 s). The driver's takes: 21 equal. The wavetable: 504 equal in order, plus the same four $30s. Test ROM 31's last 19 events (play 2's end, from 190.9 s) lie past J33's 200 s.
- The FM from 96.8 s: the request 4 (the continue's tune, msx/far2.asm) at play 1's last tick, 1595, on both. Tune 2 (request 2 at tick 786: 68.59 s and 68.60 s) plays on through both new lives; the request comes 28.15 s into it on test ROM 31 (96.73 s) and 34.79 s into it on the branch (103.39 s): the two closings (ticks 887-888: 3.35 s against 0.06 s; 1252-1253: 3.37 s against 0.07 s). Cut at the tune starts (op_tune's writes, 24 in common), the FM writes are equal register by register in 1770 segments; in play 1's tune-2 segment test ROM 31's writes are a prefix of the branch's (47 registers); play 2's the same, but for two registers (below).
- Found (pre-existing, not fixed): the music tick is re-entered at tune starts. J33n (98399922's walk again, x_snd_tick's entry and return logged, ran to 15485 s): entered while running 423 times, depth 2, only at tune starts (the front's requests and ticks 1, 786 and 1595 of each play); both entries come from snd_isr (snd_isr+16, 43E4h, on both stacks; the inner one's holds sh_8 = 7F3Fh, the sound bank already mapped, then CFFDh). When the inner tick falls between an FM address write and its data, the data goes to the register the inner tick addressed last: cut pairs (fmorph.py) J31 2 (96.757 s and 174.089 s: the continue's tune), J33 3 (the same two, and 152.612 s: play 2's tick-786 tune start, register 71h's 216 written to 55h). Inference: snd_isr runs with interrupts on (msx/isr.asm) and nothing stops a second interrupt's music call while a tune start's OPL4 writes run (iv_clock's jr z,snd_isr once V9_BUSY is clear, or msx/v9k/v9r.asm's deferred call). To fix in a later step: a re-entry guard in snd_isr (a nested call marks the tick due and returns; the outer runs it at its end), or each FM pair with interrupts off.
- Also: in play 2's front after GAME OVER, test ROM 31's request 3 came 0.633 s after request 5; 0.516 s in its play 1 and in both of the branch's plays.

### The ROM diff (test ROM 31's build against 98399922): explained
- far19 (4 bytes at 120, 3 bytes more): msx/cold_far.asm sd_life (in FAR19), M1C's change: `ld a,030h; call sfx` became `ld a,FAR30_BANK; ld hl,FAR_AT+45; call fx_far` (v9b_lclose, the new life's closing, which sounds the $30).
- ram2 (1 byte at 3329, 13 to 14): msx/weapons.asm (in RAM2) `ld (hl),HC_TY_0+TAG-10*(TAG/10)`: the HUD's test number's last digit, 1 to 2.
- The gate (gatecmp.py; msx/v9k/v9gate.asm's labels, test ROM 31's FAR30 B633h-BE22h against FAR24 A153h-A943h): 125 labels; 83 bodies identical, 42 differ only by 71 relocated words; only gg_on differs (18 to 19 bytes: M1I's fix).

### The new life on one course (N1, M1I's hG run on 98399922): pass
- The kill at 46.0 s did not take; at 56.0 s: life lost 56.520 s, the closing's $30 56.905 s, the opening's 58.178 s.
- tools/v9k/m1e/slots.py with the real FAR30 labels: bad 0 among the keyed sprites (27106 shown). Its 5111 fixed-pattern flags are keyless slots that change by design: the HUD's pairs (176-243, from 46.175 s) and the shutter's masked cells (170-175, from 56.889 s); sprchk.py checks those.
- tools/v9k/m1g/sprchk.py (56.0, 56.905, 57.940, 58.179, 59.175): 5353 slot pairs, changed 0; the closing's 22528 lines (frozen 13312, blank 9216), other 0; the opening's 21120 (12151, 8969), other 0; moved or new 0.
- v9check: store faults 56.505-56.872 s (the closing's preparation); tiles, canvas and store 56.889-59.225 s (the shutter); store only 59.242-59.676 s (vo_store bringing the store's rows back); none 59.692-63.013 s (200 dumps). Canvas counts (not faults) 45.5-51.7 s.
- palline: 1050 dumps, 33 with a band late; every variant matches the plan. paltime: faults only on display lines 0-5 and 260-261. The io rules: R#6 05h only (3 writes), P#0 read twice (5.046 s), P#2 never, 5341 commands, all with the 21 registers.

### The front, idle, no OPL4, no V9990, the screens: pass
- The front from power-on (pa.tcl): test ROM 31 (PF/A31) against 98399922 (PF/A32, run again: M1I's dumps were gone): 2404 frames paired, 2404 identical.
- Idle 110 s from a fresh power-on, in a new openMSX process: IM 2, SP CFBF-CFC7 at its end; the OPL4 playing (FM 9314, wavetable 135431 writes by 90 s, K4m's numbers).
- No OPL4 (FS-A1GT + gfx9000, two runs): the play from 25.35 s, GAME OVER (its dumps from 43.77 s), on to 80.98 s, IM 2.
- No V9990 (FS-A1GT): "NO V9990 (GFX9000) FOUND AT I/O 60H. THIS EDITION NEEDS AN MSX TURBO R WITH A V9990."
- The turbo R's own screen: "ROBOCOP V9K TEST32"; the HUD shows 32 (N1 at 50.0 s).

### Test ROM 32
- No build input changed since ebee843 (only tools), so M1I's fresh-clone build stands: 983999224504da077d15e042026d2efecfd10c34af0caa7c1866aa1d9d8b9054 (make rom TAG=32; make test rc=0).
- tools/v9k/m1e/mknotes32.py --late-close --late-restart from MAIN/build/msx's test ROM 31 files; the 4 files in the clone's build/msx: ROBOCOP_ARCADE_V9990_test32.ROM, ROBOCOP_ARCADE_V9990_test32.txt, ROBOCOP_ARCADE_V9990_test32_TESTERS.txt, robocop_v9990_test32.tcl. The notes read once.
- Open: the music tick's re-entry at tune starts (above), in test ROM 31 too; on a real OPL4 it may put an FM data byte in the wrong register for a moment.

## SR1 (2026-12-04): the music tick's re-entry guard; test ROM 33

Branch sr1 from m1c (ff8c6b4), clone SP/v9k/m1c, not pushed. Runs: SP/sr1_work. Tools: tools/v9k/sr1 (regfile.py: the music ticks and the OPL4's FM register file at the old walk's nests; mknotes33.py); the probes SP/sr1_work/sprobe.tcl (x_snd_tick's entries and returns as M1J's jC.tcl; snd_isr entered with the interrupts on, or while a tick runs).

### The fix
- msx/isr.asm snd_isr (V9K): a call while a tick runs adds one to SND_RUN and returns (`ld hl,SND_RUN / ld a,(hl) / inc (hl) / or a / ret nz`): no bank changed, no driver code run. The running call's snd_tick is now msx/sound.asm x_snd_run (j_snd_tick's target, after the tables so that no other code of the sound bank moves): x_snd_tick, then with the interrupts off `dec (SND_RUN)`; while ticks are due, `ei` and the next one; back with the interrupts off and SND_RUN 0; snd_isr then maps the banks back, now through pcm_back (the fixed code had 4 bytes free; net +1 byte there).
- SND_RUN = CE50h (msx/ram.inc): in PCM_ISR's room (CE10h-CE51h) past its routine, which is 64 bytes in this edition (PCM_ISR_LEN 40h; msx/sound.asm now stops the build if the routine reaches SND_RUN), under OM_RAM (CE52h). Restart's clear (C000h-F37Fh, msx/rsclr_far.asm) zeroes it at power-on; nothing else refers to it. tools/ramlint.py allows it beside pcm_isr_code.
- Cost a frame (Z80 T-states; the R800 takes fewer cycles): the guard 37, the tail through pcm_back 28 more, x_snd_run's call and test 63.
- The callers enter with the interrupts off: iv_clock (the V9958 VBL routine: msx/isr.asm's only ei on that path is snd_isr's; pcm_vbl_go comes back through rfi_off's di), msx/v9k/v9r.asm v9_irq (di before the call), far3.asm fis2, far9.asm bis1, far13.asm nis2 (right after pcm_vbl_go). Measured: snd_isr never entered with the interrupts on (0 in every walk).
- Other ways into the driver while a tick runs: the effects' line interrupts write only SCC channel 2 (never the music's) and no PSG or OPL4 port; a nested VBL's x_pcm_vbl writes the OPL4's wavetable (ok_cmd, ports 7Eh-7Fh, which opl_tick never writes) and the PSG (syn_tick); ok_jg and the play's sfx write only queues (mus_q, the sfx ring). Inference, not changed: with no OPL4, a VBL inside a tick could cut the SCC music's PSG pairs with syn_tick's; the walk with no OPL4 had no call inside a tick.
- msx/equ.inc V9_TESTID 33: `make rom TAG=` sets only RAM2's digit; V9_TESTID sets the HUD's number and the turbo R's message.

### The re-entry: pass
- S33 (test ROM 33's walk, 200 s, FS-A1GT + gfx9000 + moonsound, M1J's jw.tcl with the io trace and the probes): 11262 music ticks, all at depth 1. The guard counted 12 calls (one each), at the (play, tick) where test ROM 32 nested in S32 (the same walk on 98399922 again: 12 at depth 2): the front's tick 0 twice, ticks 1, 786 and 1595 (three times) of each play.

### The ticks and the commands: pass
- 11262 music ticks on both (by play 1663, 4988, 4611 on both).
- sndcmp.py: requests, effects and tunes 603 equal in order by (play, tick); the driver's takes 21 equal; the wavetable's commands 508 equal.

### The FM: pass, the differences explained
- fmorph.py: cut pairs S32 1 (187.440 s: bank 0's address 34h followed by A7h; play 2's last tick, the continue's tune; M1J's J33 had 3), S33 0.
- sndcmp.py's segments (cut at the 24 tune starts): 1782 register sequences equal; the 7 segments that differ (3, 8, 9, 13, 18, 19, 23) all begin at a tune start where S32 nested; there S32 has the inner ticks' extra values (70 sequences of which S33's is a prefix, 20 others). FM data writes S32 16849 (bank 0) and 3619 (bank 1), S33 16760 and 3619.
- The register file after the ticks (regfile.py: the writes applied as the chip takes them, the ticks paired by order): nests 2, 3, 7, 8 equal; nests 1, 4, 5, 6, 9 differ in 3-6 registers of the new tune's first step, none of them a cut pair's (nest 1: 55h, 95h, B8h, C8h; nest 4: 35h, 55h, 75h, 92h, A8h, B8h; nest 5: 55h, A8h, B8h). Inference: S32's inner tick ran inside op_cmd's set-up of the new tune and wrote them from its half-set-up state; S33's counted tick runs after the set-up. Nests 10-12 (187.4-194.3 s): from the continue's tune at play 2's end, S33's front runs 2 frames later than S32's (the commands equal by play and tick), so pairing by order compares other moments there: not checked register by register.

### The logic: pass
- tb_cmp.py: RoboCop's E020h-E03Fh identical at every tick of both plays (1595 each; the plays at 38.73 s and 122.75 s on both).
- M1I's ana.py (tb.txt without the new lines, with the labels): the gate's decisions and counts equal (play 1: 1081 and 1845 lines). Bytes that differ: pal_base (E355h, from tick 1: a pointer into the fixed code, 1 byte higher), the VDP's queue (last_cmd, cmd_t, sp_qc, tk_n), and from tick 398 the field objects' idle-time job (fo_nj, fo_jcap, fo_cb, fo_pj, fo_si, xf_*) with BM_ON/BM_Q bytes in 8 ticks: the gate's known timing dependence (M1I). Pictures uploaded 3007 and 3005 (2990 at the same tick); 8 of 100 frame dumps differ in VRAM.

### The ROM diff (romdiff.py; test ROM 32 rebuilt at ebee843 in SP/sr1_work/b32: 98399922)
- code: snd_isr's guard (7 bytes in at 43D4h) and its tail (jp pcm_back); 557 relocated words; o1_acts (6F1Ah, now 6F1Bh), a table of words that each point 1 byte higher (romdiff reads it as small blocks).
- far banks and ramx: relocated words only (far32 identical); far30 also the turbo R's message's two digits (2 to 3) and the HUD's last digit (6 to 7): V9_TESTID; ram2: TAG's digit (14 to 15).
- snd: j_snd_tick's target (809Ah to 9698h, x_snd_run), x_snd_run's 12 bytes at the end, 13 relocated words.
- The final ROM differs from the build the walks ran (44bea0d4, V9_TESTID 32) only in those 3 bytes of far30.

### The front, idle, no OPL4, no V9990
- The front from power-on (pa.tcl): PF/A33 against test ROM 32 (PF/A32, run again: M1J's dumps were gone): 2404 frames paired, 2404 identical. Pass.
- Idle 110 s from a fresh power-on in a new openMSX process: IM 2, SP CFC1-CFC7 at its end. Pass.
- No OPL4 (S33n, FS-A1GT + gfx9000, the walk to 140 s): play 1 from 22.69 s, GAME OVER, the front, play 2 from 106.28 s; 7789 ticks, depth 1 only. Pass.
- No V9990 (FS-A1GT): "ROBOCOP V9990 EDITION / NO V9990 (GFX9000) FOUND AT I/O 60H. THIS EDITION NEEDS AN MSX TURBO R WITH A V9990." The refusal shows no test number (as test ROM 32's).
- On screen: the walks ran with V9_TESTID still 32 (the turbo R showed "ROBOCOP V9K TEST32"); the final ROM holds "ROBOCOP V9K TEST33" and the HUD's digits 3 and 3 (the 3 bytes above). Not yet seen on a capture of the final ROM (the step's tool budget).

### Test ROM 33
- A fresh clone of sr1 (SP/v9k/sr1_fresh): make rom TAG=33 builds c59bcb92f646e9d55d4fe814662043e96ed18b25361be5d127ddb98d78833c9f; make test rc 0, to its end.
- tools/v9k/sr1/mknotes33.py from test ROM 32's files in MAIN/build/msx; the 4 files in the clone's build/msx: ROBOCOP_ARCADE_V9990_test33.ROM, ROBOCOP_ARCADE_V9990_test33.txt, ROBOCOP_ARCADE_V9990_test33_TESTERS.txt, robocop_v9990_test33.tcl. The notes read once.

## FZ1 (2026-12-04): the front's crash at BEST PLAYERS on an FPGA V9990, found and fixed; test ROM 34
Branch fz1 (SP/v9k/m1c, from sr1 14bde98, not pushed): 9f4508d (the fix, the fallback clock, the caps, tools/v9k/fz1), 910e050
(V9_TESTID 34), then this ledger. Runs: SP/fz1_work (tools/v9k/fz1/fz.tcl: every 1/60 s the PC, IFF, SP, vbl_count, FR_PQN, the
V9990's R#9, P#6, P#5; a breakpoint at ISR_RAM when the front's routine runs with its 2nd and 3rd bytes not its own).

### Reproduced: the two frames drifting (V)
- No freeze in openMSX's locked frames: test ROM 31's and 33's builds, the front from power-on, base, cmdtiming broken, random RAM
  (seeds 1-3), the Z80 start ('1' held): the same front events and 5740 commands in 130 s in each.
- Drift, both builds, every run: (a) the V9958 at 50 Hz from power-on (R#9 and RG9SAV bit 1 each 1/60 s: TM2E's lab 90 carried
  into the front): at 9.2439 s the front's routine entered with ISR_RAM+1..2 = E9 CF (V9_GATE, CFE9h) instead of C5 D5, the
  interrupted PC 8639h (the SND bank: an effect's refill inside rfi_on's interrupts-on window), HL CFE9h; then PCs 0004h, 0114h,
  07E4h (the BIOS) and a freeze (IFF 0) at 11.26 s. (b) The V9990 at 50 Hz (its R#7 PAL bit), the V9958 at 60: the same at
  9.5783 s, two glyphs into the ranking's typing; at 9.594 s PC 0340h, SP F37Eh, then a loop in the BIOS with IFF 0.
- The cause (V): msx/sound.asm rfi_on (RH2/F2) writes V9_GATE over ISR_RAM+1..2 and enables the interrupts for an effect's refill
  (w_pcm_vbl, w_pcm_split); rfi_off puts the bytes back. Written for the play, where ISR_RAM is a jump (C3h). In the front
  ISR_RAM holds fisr_rom's code (F5 C5 D5 E5 ...): it read "push af / jp (hl)" while a refill ran, and an interrupt there (a V9990
  VI, or a V9958 line interrupt pushed into the window) jumped through HL. Refills run only while an effect plays; BEST PLAYERS'
  typing is the front's first effect.
- (I) The tester's V9990 frame (60.3 Hz) drifts a third of a frame a second against the V9958's (59.9 Hz), so a VI soon lands in
  a refill's window; openMSX keeps one phase and never did. far9's bisr_rom and far13's nisr_rom (bonus rounds, ending) had the
  same hazard; the fix covers them (x_pcm_front sets pcm_fr for all three).

### The fix (V: built, run)
- rfi_on: with pcm_fr set, no gate and no ei (the refill with the interrupts off, as fisr_rom calls it: x_pcm_vbl's rule);
  rfi_off then finds no V9_GATE. The play (pcm_fr 0) unchanged but for the test (Z80: 45 T-states a refill).
- far3 had 4 bytes left: fr_isr and fisr_rom moved to msx/far15.asm (x_fr_isr; entry fr_isr = FAR_AT+27, bk_rows now +30),
  called through zj_far. ISR_RAM's copy: the same code, 157 bytes with the fallback clock (room 225).
- The fallback clock: fis_nv (in ISR_RAM's copy) counts the V9958's frames since the V9990's last VI; from the 3rd without one
  the VI's work (FR_DQB's entries, fv_vbl) runs from the V9958's frame, at each one till a VI comes. (I) Never where the VI
  comes: at most 2 V9958 frames between two VIs at 50-60 Hz either way.
- Caps, 65,536 polls each ((I) over 0.2 s on the R800): far3 fx_vbl/fx_vblc (then vbl_count moves on), zj_end (fx_vbl a step),
  fs_slide's fsv_t (zj_end's), fr_waitz, fr_pq (then the waiting palette write dropped); far15 bt_pqw and the table's clear
  (likewise), bt_vbl1 and the entry's first VBL (the count moves on). fv_wait was capped already.

### Checks (the code of test ROM 34; the runs on its build with V9_TESTID 33, 309ca4da)
- The front from power-on (tools/v9k/fz1/paF.tcl, cmpf.py): test ROM 33 against FZ1: 2404 frames paired, 2404 identical. Pass.
- Every variant, 130 s of attract (3 cycles), START, 35 s of play: base, cmdtiming broken, both drifts, Z80, random RAM 1-3,
  moonsound: 0 freezes, 0 gate entries, 5809 front commands (V9990 at 50 Hz: 4582), 568-576 logic ticks (417). The one still
  stretch (3.1 s) is the game start's load, in the base run too. Pass.
- A game (ti.tcl emeas, 30 s of play): READY? 22.91 s, PLAY 24.13, GAME OVER 56.75, the record 60.74, the name entry 60.97, the
  front 61.38; events after: bp_screen fx_hmmv zj_end fr_isr fr_pq fr_isr bp_type txt_draw bp_type txt_draw fr_isr bp_type txt_draw fr_isr
- Idle 110 s, fresh openMSX: END 110.0000 frames 6592 freezes 0 maxstill 210 nc 4513 nt 0 gates 0 vbl 176 pc C9A9 sp CFBD im 2 iff 7
- No V9990: "ROBOCOP V9990 EDITION / NO V9990 (GFX9000) FOUND AT I/O 60H. THIS EDITION NEEDS AN MSX TURBO R WITH A V9990."
- The io rules (tools/v9k/tm3j/ioch.py, the walk SP/fz1_work/PT): not finished
- paltime (the same walk): not finished
- make test (fresh clone): FAILED or not finished; make rom TAG=34: the clone 674bfb1573984ddbbb0253048c46350ac67114cd0bfebb0c2408d598701921d1, the fresh clone 674bfb1573984ddbbb0253048c46350ac67114cd0bfebb0c2408d598701921d1.
- Not done (budget): the HUD's number in play was dumped (g33) but not rendered; the turbo R's text read on the base build
  failed (TEXT1 vpeek at 5 s); get_screen read the refusal above.

### Test ROM 34: none: a check did not pass or did not finish

## FZ2 (2026-12-04): test ROM 34's last checks; no test ROM 34 (two checks not done)
Branch fz1 (clone SP/v9k/m1c, from 5a611f3, not pushed). Runs: SP/fz2_work. Tools: tools/v9k/fz2 (jw2.tcl: M1J's walk with
SR1's probes and paltime, ok_cmd's and op_tune's places from the labels; fz2.tcl: FZ1's fz.tcl with the game's path; gdana.py).

### The builds (V)
- make rom TAG=34 in the clone: 674bfb1573984ddbbb0253048c46350ac67114cd0bfebb0c2408d598701921d1.
- A fresh clone of fz1 at 5a611f3 (SP/v9k/fz2_fresh): make rom TAG=34 gives the same; make test rc 0, run to its end
  (banklint, ramlint, renderlint, 169 unit tests ok).

### The walk against test ROM 33: pass (one inference)
S34 (test ROM 34's build, 674bfb15) against S33 (test ROM 33's walk run again on SR1's rom33g: S33's io trace had been
deleted): M1J's walk, 200 s, FS-A1GT + gfx9000 + moonsound, the io trace. The walk's far30 labels are the gate's (far24's
with FAR30_BANK 35h), as SR1's rom33g; jw.tcl's fixed ok_cmd (92D4h) is 92DEh in test ROM 34, so jw2.tcl reads it.
- (V) The plays at 38.73 s and 122.75 s on both, 1595 ticks each. RoboCop's bytes (E020h-E03Fh) identical at every tick;
  tb_cmp: the logic bytes identical at all 1595 ticks of both plays.
- (V) The enemies' slots: the gate's decisions (play 1, ticks 1-887: 1081 and 1081) and its counts lines (1845, 1845)
  equal; the waits before ticks 2, 888 and 1253 equal. Bytes that differ, from tick 387 (both plays alike): E298h, E29Ah
  (1137 ticks), E29Ch (1014), E050h-E05Ah and E0A8h-E0B2h (43-138), D620h's block from tick 394, E9F8h from 396. Labels:
  E298h sp_qc+2, E29Ah sp_qc+4, E29Ch sp_qc+6, E050h cmd_t, E0A8h last_cmd, D620h fo_cb+9, D658h xf_mx, E9F8h fo_si. (I) The gate's known timing dependence (M1I; SR1 saw the same kind from tick 398); not traced byte by byte here.
- (V) Pictures uploaded 3005 and 3007, 3002 at the same (play, tick); all 100 frame dumps differ in VRAM ((I) at least the
  HUD's test number, 32 in rom33g; not checked pixel by pixel).
- (V) Sound: 11262 music ticks on both (1663, 4988, 4611 by play), all at depth 1 (no nesting; the guard's counted calls
  12 on both); requests, effects and tunes 603 equal in order by (play, tick); the driver's takes 21 equal; the
  wavetable's commands 508 equal; the FM by tune 1872 sequences equal, none parting; FM writes 40758 on both; the OPL4's
  206 data registers' sequences identical; fmorph.py's cut pairs 0 on both.
- (V) The io rules (ioch.py), S34 as S33: R#6 05h only (6 writes, the first at 7.445 s), P#0 read twice (5.046 s), P#2
  never, 30093 commands, all with the 21 registers.
- (V) paltime: S34 1,480,971 palette writes; 637 flagged in the drawn area (picture or border), in 4 of 8437 frames, all on
  display lines 0-5 and 260-261 (the first at 7.4446 s, the front's set-up); none on lines 6-259. By line S34 94 97 96 94
  97 12 52 95, S33 94 98 97 94 97 13 51 95: M1J's and TM3O's accepted state ("faults only on display lines 0-5 and
  260-261"). Strictly, neither ROM has no write in the border lines: the main thread judges.

### The drift through the rest of the front: not done
- (V) GD2 (the V9990 at 50 Hz, 220 s): START at 10 s, then the play with no key ran to the end (4806 logic ticks) without
  GAME OVER: the record, the name entry and the attract after them were not reached. What it covered: the front from
  power-on with BEST PLAYERS' typing (9 glyphs) under the drift: 0 freezes, 0 gate entries, rfi_on with pcm_fr set 1887
  times (8.84-24.61 s), all with the interrupts off; 13186 samples, SP CF93h-F378h (F0xxh only at boot), IFF 7 in 10408,
  0 in 2773 (longest 115 samples, at boot); the end: PC 41ADh, SP CFCDh, IM 2, IFF 7.
- (V) GD1 (the V9958 at 50 Hz) is void: its 1/60 s sampler stopped after the first sample (the cause not found; GD2 ran
  the same script on the other lane), so the drift (written at each sample) and the freeze detector did not run. Its
  other probes: 0 gate entries, rfi_on with pcm_fr set 1604 times, all with the interrupts off; alive at 220 s.
- The bonus rounds' and the ending's routines (bisr_rom, nisr_rom): test ROM 34 cannot reach them (after round 1 the game
  starts round 1 again: test ROM 33's notes, "Known missing or wrong"); not run.

### On screen
- (V) The turbo R's screen (S34, 20 s): "ROBOCOP V9K TEST34 / THE PICTURE IS ON THE V9990 (GFX9000) OUTPUT. / openMSX:
  set videosource + TAB".
- The HUD's 34: not rendered: palline.py found no dumps in the walk ((I) it reads k4f's timed dumps; the walk has tick dumps).

### Test ROM 34: none
Not done: the drift through GAME OVER and the name entry (both drifts), the HUD's 34. mknotes34.py's "New in test ROM 34"
is now the brief's three points (committed, not run). Next: the drift runs with a play that ends (the walk's keys), both
drifts on lane b, about 260 s each; the HUD from a tick dump.
- Harness notes: paltime.tcl sources k4f_go.tcl, so it goes before jw.tcl (sourced after, it replaced the walk's k4f_arm:
  the first runs on both lanes were void); the walk's far30 labels must be the gate's; dumps and io traces deleted.

## FZ3 (2026-12-04): the drift through GAME OVER and the name entry, the HUD's 34: pass; test ROM 34 made
Branch fz1 (clone SP/v9k/m1c, from 06d19ec, not pushed). Runs: SP/fz3_work. Tools: tools/v9k/fz3 (fz3.tcl: FZ1's fz.tcl
with FZ2's probes, TM3O's forced death at logic tick 360, ti.tcl's way into the name entry, V9990 dumps, a guarded
sampler; fzana.py). Every run: FS-A1GT + gfx9000, no moonsound, test ROM 34's build (674bfb15), power-on, START at 10 s,
no key in play.

### Verified
- make rom TAG=34 in the clone: 674bfb1573984ddbbb0253048c46350ac67114cd0bfebb0c2408d598701921d1.
- FZ2's void GD1 explained: a session's first poke loads openMSX's _disasm.tcl, whose "namespace import disasm::*" fails
  there ("can't import command peek16: already exists"). Under the drift the first poke is in the 1/60 s sampler, which
  stopped. D1 logged the same error at its first sample (0.0167 s) and went on under fz3.tcl's guard. In D2 the first
  poke was the forced death's at tick 360, lost the same way; the second try (tick 810) worked. fz3.tcl's fz_go now
  takes the error in a catch.
- A game over does not reach the name entry in test ROM 34 with a score under the tenth's: D1 and D2 went from the
  record (x_bt_over) to the attract. The test ROMs' restart also clears front modes 2-4 (msx/rsclr_far.asm K3c). D3 and
  D4 reach it as ti.tcl's entry mode does: the score 99,999,990 set with the forced death, and front_mode 4 at x_front's
  entry after the record.
- D3 (drift: the V9958 at 50 Hz) and D4 (drift2: the V9990 at 50 Hz), 150 s each:
  - the death at 38.06 and 42.69 s; the record at 45.79 and 49.33 s (score 99999990); the entry at 46.02 and
    49.56 s; the entry ends (BEST PLAYERS) at 51.97 and 56.13 s;
  - the letters: attack at 1.50, 3.15 and 4.50 s, each with its effect 2Dh queued (3 in each run). D4's 4th press
    (5.95 s) fell in the entry's closing and queued nothing; D3's came after the end and was held back. The dumps show
    the name: "A", then "AFH" (D3) and "ADF" (D4; the held right moves fewer letters at 50 Hz), TIME 9 to 7 or 8;
  - after the entry: BEST PLAYERS with the new name first (332 typing events), the film (69.49 and 77.04 s), BEST
    PLAYERS again (89.33 and 100.74 s, 332 typing events), the film, BEST PLAYERS (126.70 and 145.36 s);
  - the rendered dumps (tools/v9990screen.py): the entry with its letters; BEST PLAYERS typed over the RoboCop picture,
    then complete with the new first row; the film's picture;
  - 0 freezes, 0 gate entries; rfi_on with pcm_fr set 11,717 and 13,854 times, all with the interrupts off; samples
    8990 of 8990, the longest gap 1/60 s; SP CF93h-F378h, none outside C000h-F380h; IFF 7 in 7583 and 7342 samples,
    0 in 1407 and 1645, 3 in 0 and 3; at the end IM 2, IFF 7, SP CFBDh and CFB9h;
  - the longest still stretch is at boot (0-4.2 s and 0-5.1 s);
  - the longest stretches with the interrupts off: D3 270 samples at 29.53-34.02 s in play (ticks 104-238 moving),
    PCs 04D7h-04DDh (bw_w1 to bw_to); D4 219 samples at 83.0-86.6 s in the film (vbl_count moving), PCs in ISR_RAM's
    copy (CFDBh, CFE5h, CFE9h) and 8757h.
- D1 (drift) and D2 (drift2), 180 s each, the same path without the entry (the record, then the attract): 0 freezes, 0
  gate entries; rfi_on with pcm_fr set 14,707 and 15,280 times, all with the interrupts off; samples 10,788 of 10,788;
  SP CF93h/CF8Dh-F378h, none outside; 4 and 3 BEST PLAYERS pages after the record, each with 332 typing events.
- The HUD's 34: the V9990 dumped in play at tick 300 (each run's hud dump), rendered: "34" at the HUD's top left above
  RoboCop's lives, where test ROM 33's notes put "33" (where 1UP was). The digits' top rows are on the picture's first line.
  The dump's single palette has no bands, so the render's HUD colours are the play's.

### Inferred
- The interrupts-off stretches are code doing its work with the interrupts off, not stalls: the ticks and vbl_count move
  through them. In play it is the bands' line wait; in the film at 50 Hz, the front's interrupt routine.
- Test ROM 33 shows "33" in the same place: the HUD's code is the same, only V9_TESTID differs. Not rendered here.

### Test ROM 34: made
In the clone's build/msx: ROBOCOP_ARCADE_V9990_test34.ROM (674bfb1573984ddbbb0253048c46350ac67114cd0bfebb0c2408d598701921d1),
ROBOCOP_ARCADE_V9990_test34.txt, ROBOCOP_ARCADE_V9990_test34_TESTERS.txt, robocop_v9990_test34.tcl (tools/v9k/fz1/mknotes34.py
from test ROM 33's files as sent). Both notes read once: "New in test ROM 34" in three plain points; test ROM 33's section
as "Also in this ROM (new in test ROM 33, which was not published)", above test ROM 32's; "Built from branch fz1"; no
other game's or tester's name.
Not covered (as FZ2): the bonus rounds' and the ending's routines (bisr_rom, nisr_rom), which test ROM 34 cannot reach.
Dumps and logs over 20 MB deleted; kept in SP/fz3_work: ana.txt, D1-D4.spec.txt, sheet.png, hud34_top.png.

## Test ROM 34 sent and published (2026-12-04, the main thread)
- **The build:** fz1 (ba5d82f, with sr1 and m1c under it) fast-forwarded into main. From FZ2's fresh clone (06d19ec:
  make rom TAG=34 gives 674bfb15...21d1, make test passed) to this commit only docs/ and tools/v9k/fz3 changed. A fresh
  clone of this commit builds the same ROM.
- **Sent to the user,** then published on the user's order ("Publique"): the pre-release test-34, with the test ROM's
  four files exactly as sent. No text changed: the notes still say "Built from branch fz1", which main now holds.
- **The files' SHA-256:**
  - the ROM: 674bfb1573984ddbbb0253048c46350ac67114cd0bfebb0c2408d598701921d1;
  - the notes: 6cf71a9b6f03eff9e428e8f9d2902aaaab40428c1ced892835f8fa1d34fa0182;
  - the testers' page: 32da731f47e9f048d2bdfd31cedb67671c62c14d3a5aea78a2cd6b0cad77b02a;
  - the openMSX script: 30ac532a350393df2c221c0547f5ce0f244194a85f0d39ee6b8870c11fe26505.
- **Is a new probe needed?** No. The user asked; this is the main thread's judgement.
  - Test ROM 34 starts the V9990 and the OPL4 with test ROM 31's code. Since d48111c, v9_init (msx/v9k/v9r.asm) has
    gained only an assembly-time check, and v9_reset (msx/v9k/v9test.asm), msx/opl4/* and msx/far16.asm are unchanged.
  - What test ROM 34 fixes, the front's crash when the two frames drift, hangs on the V9990's frame rate against the
    V9958's. Probe 4's bands test already measures it: 603 V9990 frames in 10 s on a tester's FPGA board, the fact
    that led FZ1 to the cause.
  - Testers who have run probe 4 need not run it again. Probe 4's files are unchanged.
- **The pages:**
  - probe-4's page now says it comes with test ROM 34 (before it, test ROM 31) and starts the chips as test ROMs 31
    and 34 do;
  - test-31's page opens with a note: test ROM 34 replaces it, since test ROM 31 can stop at the high-score table.

## A second tester's report on test ROM 31 (2026-12-04, relayed by the user)
- **The report** (the user's words, translated): on test ROM 31 the music was missing for a good part of the game, and
  some other sound effects seemed to come at random during the play.
- **Probe 4 on the same machine** (the tester's photo, build/archive/reports): RESULT CODE 0000 0000, all as expected.
  - **The machine:** the turbo R with the R800 confirmed; the probe ran in slot 1-0; the timer was right.
  - **The V9990:** Yamaha's chip; the VRAM signatures and the P#0 reads were right.
  - **The OPL4:** found (ID 20); BUSY/LD clear in 15 us; its wave memory written and read back (5A A5 3C C3), with the
    longest wait 7 us and no timeout.
  - **The bands:** 599 V9990 frames in 10 s; line interrupts 2995 on time, none late, missing or extra; no blank missed;
    no other interrupt.
  - **The shortest frame, 261.8 lines:** this is fmin, the shortest gap between two VIs. Interrupt latency counts in it,
    so it is not a rate. 599 frames in 10 s is the V9958's 59.9 Hz: no evidence of drift on this machine.
- **Inference, not verified: the music tick's re-entry at tune starts.** M1J found it; SR1 fixed it in test ROM 33, so
  the fix is in test ROM 34.
  - In openMSX the inner tick ran inside op_cmd's set-up of the new tune. It wrote 3-6 of the first step's registers
    from a half-set-up state (SR1's nests 1, 4 and 5: 55h, 95h, B8h, C8h and others).
  - A stream writes only the values that change, so a wrong value can stay for the whole tune.
  - openMSX runs the V9990 and the V9958 from one clock. On a real machine each chip has its own crystal, so the nested
    call can land elsewhere in the set-up. There it can spoil more of the tune (instruments silent until the next tune)
    and leave values in wrong registers (stray notes).
- **Next:** the tester plays test ROM 34 the same way. If the music still goes missing, the report should say when it
  starts to play, and whether the stray sounds are extra sounds or missing ones.

## The first tester's report on test ROM 34 (2026-12-04, relayed by the user)
- **The report** (the user's words, translated): the tester with the FPGA V9990 (tiny9990 family, the same board as the
  12-02 and 12-04 reports) played test ROM 34. On that V9990 several colours were swapped. No photos yet.
- **V, from the report:** test ROM 31's freeze in the front did not stop the play on that board.
  - **Not known yet:** whether the front ran with no key through BEST PLAYERS' typing, the place where test ROM 31 froze.
- **V, a static check of test ROM 34's code (main 8784ff8): TM2C's palette workaround is intact.**
  - **The bug it covers:** on tiny9990 each palette write also lands in the entry of the last P#1 read.
  - **The only V9990 palette read** is vb_init's read of entry 48 (msx/v9k/v9boot.asm). The bands and the other palette
    uploads only write (OTIR, OUTI).
  - **The only P#7 write** (the soft reset) is on vb_init's power-on path (TM3B's rule).
  - **So** every palette write's second landing is entry 48, which never shows.
  - **The two other block reads** (msx/v9k/fvmac.inc v_ind, msx/far2.asm) read the V9958's port 98h.
- **Inference, not verified:** which screens and lines show the swapped colours is not known. These are the places
  where the board may differ from the chip and from openMSX:
  - **the bands:** the play writes the palette during the picture, while the reference game writes its own only in the
    blank (PR3);
  - **the picture's lines against the line interrupts:** tiny9990 shows P1's sprites a line higher (TM2C). TM2E checked
    the bands up to 3 lines late, not early;
  - **the front's colours** in P1, since test ROM 31.
- **The user's decision (2026-12-04):** wait for more reports on test ROM 34 before any adjustment; then the port goes
  on map by map.
- **Next:** the tester's photos or a video of the swapped colours. The useful facts:
  - which screens show them;
  - whether they come in horizontal strips;
  - whether they stay or change from picture to picture;
  - whether the front ran through BEST PLAYERS with no key.

### The first tester's video of test ROM 34 (2026-12-04, from the user)
Sources: build/archive/reports/test34_tester1_fpga.mp4 (85 s, a phone's recording of both screens), its stills there;
**[WT]** the MSX-V9990-WonderTang fork's notes (SP/t9990src/wondertang: CHANGELOG.md 0.5 of 2026-11-27,
DIFFERENCES.md line 22), the tiny9990 family's sources as in TM2C.
- **V, no freeze:** the front from the boot; BEST PLAYERS typed three rows (MURPHY, LEWIS, ED-209) in about 2.5 s, past
  test ROM 31's freeze point; then START, the story, the opening and about 55 s of play.
  - **Not seen:** a whole table, because START came first.
- **V, wrong colours (against openMSX and the arcade):**
  - **The border around the play window is blue.** On the chip it is entry 17, VO_BLACK, black in every band.
  - **Some backgrounds are blue,** black on the chip: around the story's RoboCop picture, and a blank screen for
    1.5 s before BEST PLAYERS.
  - **In the street,** the wall above FOXY LADY and the door on its right are blue, tan and dark on the chip.
  - **Right:** the bricks, the signs, RoboCop, the thugs, the HUD's digits and the POWER bar.
  - **The same blue** fills that screen before the game runs (the board's own state; the turbo R shows its loader
    then).
- **V [WT], the board's bug, as the core's authors describe it:** after a reset, writing a colour left remains in entry 0;
  the background and the border came out blue instead of black. It came from tiny9990: the palette memory's address
  changed at the same instant the write closed. The simulation did not show it; it was found by measuring on the board.
  The fork's 0.5 fixed it ("Entry 0 is no longer corrupted", tested on the board).
- **I, why TM2C's workaround is not enough on this board.**
  - **The assumption:** TM2C moved the read address to entry 48, on the reading that each write's second landing is
    exactly the read address.
  - **A race:** when the address changes as the write closes, the second landing can mix bits of the entry written and
    of 48. That gives entry 0 from writes to entries 1-15, and entry 17 from odd entries below 32.
  - **The bands** write the palette in every picture, so the damage is renewed in each one.
- **I, no fix on our side that leaves the other machines as they are.** Each write would need a palette read of its
  own entry first, so that the address does not change when the write closes. That costs the bands' blank time on every
  machine, against the dots rule of TM2A.
- **The user (2026-12-04):** "o que me preocupa é ficar fazendo pequenas correções para cada um específico, e isso causar
  glitches em outras máquinas ou na maioria": no fixes for one board that risk the others.
- **The board, from the probes (the user, 2026-12-04: no need to ask the tester).**
  - **V:** probe 4 identified it as an FPGA of the tiny9990 family (RESULT CODE 0000 1020).
  - **V:** PR2's palette read-backs on it were wrong in 64 and 67 of 192 bytes (PR3).
  - **I:** 64 is one component in each of the 64 entries, the core's green read as blue. The fork fixed that bug as well
    (WT: "Reading green through P#1 no longer returns blue"), so the board's core predates the fork's fixes.
- **Proposed:**
  - no change to the game for this;
  - the next testers' notes say that FPGA boards whose tiny9990 core predates the fix show blue backgrounds and some
    wrong colours;
  - the board's maker or a core update is the remedy.

## YM1 (2026-12-04): the white story pictures on Yamaha's V9990 and the play's hiss (no fix yet)

**Status:** stopped at the 90-call budget. No fix, no test ROM 35: neither cause is verified. Branch ym1 (clone
SP/v9k/m1c, from main 3b31a08; not pushed) holds the step's tools (tools/v9k/ym1) and this ledger.

Sources: [DS] Yamaha's V9990 datasheet (E-version; OCR of the whole PDF in SP/ym1_work/v9990_full.txt), [PM] the V9990
programmer's manual text (SP/v9k_manual.txt), [OM] openMSX 22's V9990CmdEngine.cc, [T9] tiny9990's
t9990_blit_addr.sv, [REF] TM3A's trace of the reference game (5,613 commands), [R1] this step's run: test ROM 34 on
FS-A1GT + gfx9000 + moonsound from power-on, START at 44 s, every V9990 port write logged
(tools/v9k/ym1/ym1run.tcl; 3,233 commands), [RP] tools/v9k/ym1/replay.py (the log replayed on the run's VRAM dump).

### The white pictures

#### Verified
- `make rom TAG=34` in the clone: 674bfb1573984ddbbb0253048c46350ac67114cd0bfebb0c2408d598701921d1 (the brief's).
- **[R1] The front's P1 commands:** every one with WM FFFFh. LMMM within layer A 2,833 (552 with TP), LMMV on A 284
  and on B 14, LMMM within B 36, and **66 LMMM from layer B to layer A** (SX9 1, DX9 0): the story's four pictures
  (44.56-51.88 s, e.g. picture 1's last S(512,0) D(48,298) N(160,96), 15.5 ms in openMSX), and the attract's gun and
  silhouette scenes and the title's logo (31.79-35.04 s).
- **[REF] The reference game in P1** (R#6 05h, as ours): never a copy across the layers (SX9 = DX9 in all 5,613
  commands), and WM always the destination layer's byte only (00FFh for layer A, FF00h for layer B), never FFFFh.
- **[DS] p. 74 and the SX/DX pages:** "When in P1 mode, screen 'A' is selected at SX9=0 and screen 'B' at SX9=1" (DX9
  likewise); "In P1 mode, writing is prohibited on the side not specified as the transfer destination. (Screen 'A':
  R#46, Screen 'B': R#47)"; P#0: "If writing to this port has taken place before completion of data write in VRAM, a
  WAIT signal is output"; CSR/CSW cycle time 8 TC at least. [OM] and [T9] take X bit 9 as the layer and write only
  the destination's layer whatever the WM.
- **Where white comes from:** the film's flash fills layer B's lines 0-211 with colour 15 (LMMV FC FFFFh, 33.75 s) and
  layer A's lines 256-467 (33.73 s). At START, openMSX's layer B holds FFh in 56 % of picture 1's region and 86 % of
  picture 2's; the story's pictures are unpacked over it by the CPU (P#0, 40000h-4DFFFh) at 44.04-46.36 s.
- **[RP] V0** (openMSX's rules) reproduces the story picture for picture. **V1** (WM taken literally: both layers
  written), **V2** (no crossing: the source read from the destination's layer) and **V3** (both) give black or broken
  pictures, never white rectangles: none of them alone is the chip's behaviour.
- **The title's logo** (right in the video) is itself a copy from layer B to layer A (S(528,256) D(16,292) N(232,56) at
  35.04 s); its source was written by the CPU into layer B at 31.5-32.6 s, with the display on (as the story's), about
  a third of its bytes in the frame's blank (the story's: about half). Only 1,506 of picture 1's bytes were written
  while a command ran (openMSX's timing), none of pictures 2-4's.
- **P#0's pace:** the reference game writes P#0 faster (median 1.96 us a byte) than the front (2.9 us for the logo).
- **Not compared: the video's attract film.** The main thread's stills at 16, 20 and 28 s show PRIME DIRECTIVES, black
  and white, not the scenes named; openMSX's film is in SP/ym1_work/rp/attract.png (28.5-36 s).

#### Inferences, ranked
1. **On the Yamaha chip the story's pictures were not in layer B when they were copied**, so the copies showed the
   film's white fill; picture 1's left strip (its source columns 0-47) is the part that was. What removed them is not
   verified: the logo's source, written the same way 2.6 s before its copy, survived. The difference between the two:
   between the story's unpack and its copies, the page clears (fs_dark: LMMV of layer A's lines 0-467) and the slides'
   fills and copies run on layer A, with WM FFFFh, at the same addresses as the pictures in layer B.
2. **WM FFFFh against the datasheet's P1 rule** (the reference game masks the other layer every time): if the chip
   writes both layers, those commands overwrite the pictures in layer B (V1). V1 alone gives black, so the rule would
   need a second effect (for instance what the other layer receives) to give white.
3. **Copies across the layers** (never in the reference game): unlikely alone, since the logo comes out right.

#### The fix proposed (not made): the reference game's way, for every machine
- WM = the destination layer's byte (fv_exec: DX9 0 → 00FFh, 1 → FF00h).
- The V9938's pages 2-3 in layer A's lines 512-1023 (fv_adr A16 → 10000h, fv_tr and the NY split gone), so that no
  copy crosses the layers and no front data lives in layer B; page 2's view (shown at 22.2 s, the static) in PNT(A)'s
  rows 27-53, columns 32-63 (msx/v9k/v9boot.asm vf_pon). openMSX's pictures stay identical by construction: check with
  [RP] V0 against a run of the new ROM and with tools/v9k/tm3o/pa.tcl + tm3h/cmpf.py.
- **A probe settles the mechanism in one round:** a byte pattern written into layer B and read back; an LMMV with WM
  FFFFh on layer A and layer B's bytes read back; a copy from B to A read back; each as a result code on screen.

### The play's hiss

#### Verified
- **openMSX's sound** (SP/ym1_work/s_ms.wav and s_no.wav: random main RAM, START at 30 s, the story, the street to 110 s;
  tools/v9k/ym1/floor.py, the quietest 50 ms above 4 kHz each second): **with the moonsound** the story's floor is
  -66 to -68 dB and the play's -57 to -79 (mostly -62 to -68): **no floor that comes in the play only.** Without it the
  play has a steady -52 dB floor (the story -55, the attract's first seconds -74).
- **No code writes the turbo R's PCM ports A4h/A5h** (msx/ searched): its MUTE, SEL and FILT stay as the BIOS left them,
  the same in the front and the play.
- **The OKI phrases on the OPL4** (msx/opl4/oki.asm, okiload.asm): each loops on a zero written after it; $4B plays on
  the wavetable only with 256 KiB of wave RAM or more; the headers are written by the loader.

#### Inferences, ranked
1. A source that openMSX renders silent or does not model and that runs in the play only: the effects that stay
   v1.0.0's (the SCC's PCM, its channels and line interrupts) on the flash cartridge's SCC, or a PSG channel (the
   steady -52 dB floor of the run without the moonsound shows that the play holds something on at a low level there).
2. The turbo R PCM path: ruled out as a play-only cause (never written).
3. Random wave RAM: unlikely (the phrases' loops and headers are written).
- **Next:** per-channel recordings (openMSX's record_channels) of the play with the moonsound, to name the channel
  that is on between effects.

### Disk and lanes
- SP/ym1_work: the V9990 dumps deleted after the analysis; kept: r1.log, the recordings (under 20 MB each) and the sheets in SP/ym1_work/rp. Lane a released, openMSX shut down.

## YM2 (2026-12-05): the story's white pictures on Yamaha's V9990 (the datasheet's write mask), the hiss's channel, test ROM 35

**Status:** stopped at the 75-call budget. The fix is made and committed: branch ym2, clone SP/v9k/m1c, 087b3a9, then
this ledger. Not pushed. **No test ROM 35:** item 3's frame checks with START are not verified, and item 5's checks are
not all done. **The hiss's channel is not named.**

Sources:
- [R1] YM1's port log of test ROM 34: FS-A1GT + gfx9000 + moonsound, from power-on, START at 44 s.
- [AN] tools/v9k/ym2/an.py.
- [SH] tools/v9k/ym2/shadow.py: the P1 commands replayed on [R1]. Each command marks the other layer's bytes at the
  destination's offsets as written, whatever the value.
- [DS] Yamaha's V9990 datasheet.
- [V] The video's stills: SP/yamvid/out/story.png and sheet.png, and the logo at 23-27 s (SP/ym2_work/vid).

### Item 2: what the story's unpack does differently

### Verified
- **P#0's pace [AN]:** the story's unpack is the slowest of the three. The datasheet's minimum cycle of 8 TC (about
  0.37 us) is never approached.
  - **The story** (44.0-46.5 s; 52,928 bytes in 1,009 runs). Over the 2,000-byte runs (exact): 14.3 us a byte at least,
    16.0 median. Over every run of 8 bytes or more (an upper bound): 12.1 at least, 19.9 median. No run under 0.5 us.
  - **The logo** (31-33 s; 22,960 bytes): 2.53 at least, 3.55 median (upper bounds).
  - **The reference game** (from YM1): 1.96 median.
- **The loop:** msx/far15.asm zj_run's ZX0 loops, zl1 for literals and zc1 for copies. Each byte is a `call FV_DATA`
  (jp, `out (60h),a`, ret) between the ring's load and store, with the Elias decoding between runs.
- **The address set-ups (R#0-R#2):** every set-up is P#4 = 0, followed at once by R#0, R#1 and R#2, with nothing in
  between: 951 of 951 in the story's window and 470 of 470 in the logo's. Each runs with the interrupts off (fv_adr's
  fv_dis).
  - **In the story's window:** a median of 4 bytes after each set-up (the typed glyph rows between the unpack's
    slices), 12,288 at most.
  - **In the logo's window:** a median of 22.
- **Between the unpack's chunks:**
  - the frame interrupt's scroll writes (P#4 17, R#17-R#24): 147;
  - its palette writes: 32 to R#14 and 96 to P#1;
  - P#6: 147;
  - 13 commands.

  Nothing else writes R#0-R#2.
- **Where the bytes land:** every picture's source is in layer B before the commands that copy it. The copies'
  other-layer writes then cover exactly the parts that came out white.
  - **Picture 1** (40000h-42FFFh, layer B lines 0-95) is written at 44.041-44.389 s, before its slide
    (44.558-44.840 s).
  - **Pictures 2-4** are written at 44.398-46.358 s. fs_dark's clear (an LMMV of layer A's lines 0-467) follows at
    46.613 s, then their slides at 46.80-51.88 s.
  - **No unpack chunk matches the edge.** A linear stream of 128-byte lines cannot leave a column edge through all 96
    lines.
  - **Picture 1's slide** copies S(512,y) to D(48,y') with WM FFFFh. The other layer's bytes at the destination's
    offsets are layer B's columns 48-207, on lines 0-121 and 256-393.
  - **The replay [SH] of picture 1:** its last copy (44.8245 s) reads source columns 48-159 after such writes, and
    columns 0-47 never (70.0 % of the source). That is the video's right left strip.
  - **Pictures 2-4:** every copy reads a source whose every pixel was written so, because fs_dark covers layer B's
    lines 0-467. In the video they are whole white rectangles.
- **The ranking:**
  1. **WM FFFFh.** [DS] p. 74: in P1, "writing is prohibited on the side not specified as the transfer destination
     (Screen 'A': R#46, Screen 'B': R#47)". The reference game masks the other layer every time. This difference matches
     the white parts and the right strip.
  2. **Nothing the datasheet names** in the pace, the set-ups or the interrupt's traffic. The story's unpack is slower
     than the logo's, which came out right, and its set-ups are as protected.

### Inferences
- **The value is not determined.** Which value the chip writes into the other layer is not known; it showed white in
  the story.
- **The logo does not settle it.** Under the same replay, the logo's last step read 35.7 % written-over source, and the
  title's copy at 37.99 s read a page 0 written over entirely. Yet the video's logo looks right. The value may depend
  on the command (a copy within one layer, a copy across the layers, a fill).

### Item 3: the fix, for every machine (087b3a9)
- **The code:** msx/v9k/v9front.asm fv_exec sets WM at fve9, after fv_tr and the NY split, from the destination's DX9:
  0 gives 00FFh (layer A, R#46), 1 gives FF00h (layer B, R#47). That is the datasheet's rule and the reference game's
  practice. openMSX and tiny9990 write the destination's layer alone.
- **The builds:**
  - the fix with TAG=34: 4d7e73d1ec8bf792b2721bb0e312c842acf061bb37f7cc2076bbf9a227d7506b;
  - TAG=35: 5d432ffe9c57ed2261c165fb68fa24c61000eb7c3c3bde8ea74aeab84163e2ce;
  - a fresh clone's `make rom TAG=35`: the same 5d432ffe..., with arcade/ linked: the original's data is not in git;
  - the fresh clone's `make test`: 190 tests, OK (26 skipped).
- **openMSX's frames, test ROM 34 against the fix with TAG=34:**
  - **The attract from power-on:** no START, to 51 s: BEST PLAYERS, PRIME DIRECTIVES, the film, the title's logo,
    COMMAND.COM and BEST PLAYERS again. Run in tools/v9k/fz1/paF.tcl's form and compared with cmpf.py: 2,404 frames
    paired, **2,404 identical.**
  - **Not verified:** with START (gameA: the story to READY?), a game to GAME OVER and the attract (gameB), and the name
    entry (entry). These runs were made in tools/v9k/tm3o/ga.tcl's form, in SP/ym2_work/G2, dumps kept.
    - cmpf.py stopped on every one of them with "ValueError: not enough values to unpack (expected 3, got 2)"; not
      diagnosed.
    - Byte for byte, with R#46-R#47 left out, the dumps differ from the first command after power-on: gameA 232 of
      1,003 frames from 10.497 s, gameB 470 of 2,198, entry 121 of 1,124. Not explained. Whether the pictures differ is
      not known.
- **Test ROM 35's own runs:**
  - a game reached GAME OVER (45.43 s), and the name entry (bt_entry 49.70 s);
  - the idle run's 120 s ended, but its freeze figures were not read;
  - the V9958's text was not read: get_screen at 3 s answered "Screen mode 6 not supported";
  - the walk for the io rules and paltime (tools/v9k/tm3o/wb.tcl's form) never started its first walk: SP/ym2_work/N1
    is empty.

### Item 4: the hiss's channel: not named
- hiss.tcl's first two runs called `record_channels start -prefix` and recorded nothing.
- It now calls `record_channels all -prefix`. That rerun was chained after the walk, which never ended, so it did not
  run.

### Test ROM 35: none
- **Why:** the frame checks with START are not verified, and the io rules, paltime, the idle figures and "TEST35" on
  both screens were not done within the budget.
- **Ready for it:** tools/v9k/ym2/mknotes35.py generates the notes, the testers' page and the openMSX script from test
  ROM 34's.

### Next
1. **cmpf.py's error on ga.tcl-form runs.** Render the pairs at 10.497 s and later from SP/ym2_work/G2's dumps. If the
   pictures are the same, the fix's frames are proven.
2. **The rest of the checks:** the wb.tcl walk (its tm3g_work/walk.tcl set-up), hiss.tcl, the idle run's figures and
   test ROM 35.

### Lanes and disk
- Both lanes are released, and openMSX is shut down.
- The dumps of SP/ym2_work/G (a stuck first run) and of P (the attract compare, done) are deleted. G2's are kept for
  item 1 of the next step.

### After YM2: the main thread (2026-12-05)
- **V, the frames with START:** openMSX's frames of the fix (its TAG=34 build, V9_TESTID 34) against test ROM 34, from
  YM2's runs in SP/ym2_work/G2 (tools/v9k/tm3h/cmpf.py):

  | Run | What it covers | Frames identical |
  |---|---|---|
  | gameA | START, the story, READY? | 1,004 of 1,004 |
  | gameB | a game to GAME OVER, the attract again | 2,200 of 2,200 |
  | entry | the name entry | 1,124 of 1,124 |

  With YM2's attract (2,404 of 2,404), **the fix changes nothing that openMSX shows.**
  - The byte differences YM2 counted are in nothing shown.
  - **YM2's "ValueError" was its shell loop.** The Bash tool's shell is zsh, where `set -- $p` does not split words.
    cmpf.py runs with explicit arguments and ~/.venvs/msxports/bin/python3.
  - The dumps are deleted; the results are in SP/ym2_work/main_thread_cmpf.txt.
- **V, the test number:** the TAG=35 build still held "ROBOCOP V9K TEST34". `TAG` names the files only. The number shown
  on the turbo R's screen and in the HUD is V9_TESTID (msx/equ.inc), bumped by hand for each test ROM: 35 in 1d835fd.
- **V, test ROM 35:** `make rom TAG=35` on ym2 gives c267b8c211ba7379217f52d9a4f2a9c8acea1a4de2105acad44a0091c2b770e1.
  - The ROM holds "ROBOCOP V9K TEST35" twice.
  - A fresh clone builds the same.
  - `make test`: 190 tests, OK (16 skipped).
- **The notes,** from tools/v9k/ym2/mknotes35.py: "New in test ROM 35" (the story's pictures, the V9990 manual's rule).
  Two items are added to Known and to the testers' page:
  - FPGA boards whose tiny9990 core predates the fork's 0.5 palette fix show a blue border, blue backgrounds and a few
    wrong colours: the board's core, not the game. This is the proposal under "The first tester's video of test ROM 34".
  - The play's hiss, heard with test ROM 34 on one turbo R with Yamaha's chip and an OPL4: not found yet, and openMSX
    does not reproduce it.
- **Sent to the user, not published.** The checks still open go to YM3 (build/archive/ym3/BRIEF_ym3.md):
  - the io rules and paltime;
  - "TEST35" on both screens;
  - idle from power-on;
  - a game and the name entry on this build;
  - the hiss.

## YM3 (2026-12-05): test ROM 35's remaining checks; the play's hiss (build/archive/ym3/ym3.md)
- (V) **Test ROM 35 (c267b8c2) passed every check:**
  - the io rules: R#6 05h only, P#0 read twice, P#2 never, 30,093 commands with their 21 registers;
  - WM: fv_exec's 1,638 commands all WM 00FFh with DX9 0 (none to layer B in the walk); the play's 28,424 commands
    and 31 others at the front's times (LMMM within layer B at 8.66 s and after a game) keep WM FFFFh;
  - paltime: test ROM 34's faults line by line (lines 0-5 and 260-261 only);
  - "ROBOCOP V9K TEST35" on the turbo R's screen at 20 s, and "35" on the HUD;
  - idle 110 s from power-on: alive, the pictures changing, the interrupts on;
  - GAME OVER 45.433 s and the name entry 49.697 s.
- (V) **The video's hiss gap (84-88 s) is the ED-209's entry:** the ENEMY bar, a black frame, and in openMSX about 3 s
  with no music between the street's tune and the ED-209's.
- (V) **openMSX's per-channel recordings (tools/v9k/ym3/h3.tcl, chan.py): no channel holds a floor between sounds in
  the play.**
  - Play-only channels: the SCC's ch3 (the effects outside $3E-$4F) and FM ch6-ch9 (the play's tunes).
  - The OKI's wave slots are silent between phrases. The PSG never sounds.
  - With the MoonSound's wave RAM random at power-on, every figure is identical.
  - record_channels names files by the device's name; the cartridge SCC's is the ROM's whole path, and openMSX died.
- (V) **okiload's pace and the loop:**
  - okiload polls BUSY/LD and writes at least 10.6 us a byte in openMSX's timing (the datasheet: 2.60 us).
  - The datasheet's text says nothing of the loop's end or interpolation. openMSX's model reads the zero again.
- (I) **The ranking:** 1. the play's tunes on the real OPL4's FM; 2. the effects' SCC channel on the tester's
  cartridge; 3. the machine's own noise under the play's load. No fix and no test ROM 36. The SCC-random run did not
  run.

## YM4 (2026-12-05): the play's hiss, the arcade's own FM sound or not (build/archive/ym4/ym4.md)
**Verdict (b): no fix, no test ROM.** Branch ym4 (from ym3's 7d0d09b), not pushed. Tools: tools/v9k/ym4 (mame_ym4.sh,
h4.tcl, h4io.tcl, hseg.py, regcmp.py, io2vgm.py).

### Verified
- **The arcade in MAME 0.289** (mame_ym4.sh). Three runs:
  - `make audio`'s walk with -wavwrite;
  - the same walk with MAMEPLAYER_MUTE=fx, the YM3812 alone;
  - tools/mamesound.lua's $32, $33 and $38, each alone.

  The 8-16 kHz band's floor (hseg.py: the 10th percentile of 0.25-s frames, in dBFS), the YM3812 alone:

  | Segment | The floor | The median |
  |---|---|---|
  | The story's $32 | -62.4 | -61.9 |
  | The street's $33 | -62.4 | -58.7 |
  | The fade | -113.1 | |
  | The ED-209's $38 | -80.2 | -62.1 |

  - Each tune alone: -56.0, -62.1 and -81.3.
  - No rise from the story to the street; the ED-209's tune is 18 dB under the story's.
  - The arcade's whole mix has a steady floor in the play, but from its effects (the gunfight from 30 s), not its
    music.
- **The port in openMSX:** test ROM 35 on FS-A1GT + gfx9000 + moonsound, the mix recorded whole (h4.tcl). The floors:
  - the front's tune 05: -59.0;
  - the story's 03: -68.3;
  - the street's 01: -68.9, with the effects;
  - the ED-209's 02: -67.1, with the effects.

  No FB7 floor either.
- **The port's FM writes** (h4io.tcl's log of C4h-C7h; regcmp.py against the tunes run). The documented changes are
  taken out first: op_lvl's TL + 10 on the carriers, the fade's steps, C0h's 30h.
  - **The ED-209's tune:** every value written to 20h-95h and C0h-C8h is one the arcade writes in $38 (429 writes).
  - **The street's tune:** seven writes clear channel 2 once: 00h to 22h, 25h, 62h, 65h, 82h and 85h, and C2h = 30h.
  - **FB and CNT by channel** are the arcade's. Every channel is CNT 0 in the play's tunes.
  - **The pace:** the shortest gaps between FM accesses, in openMSX's R800 timing, are 13.0 us from a select to its
    data and 32.0 us from a data byte to the next. The datasheet asks for 1.65 us.
- **The other candidates:**
  - the F-numbers are scaled for the OPL4 FM's 49,516 Hz, so they set only the pitch;
  - op_lvl (OP_LVL 10, 7.5 dB) acts on the carriers only, clamped at 3Fh;
  - the mix, F8h = 36h (the FM at -18 dB) and F9h = 00h, is written once at power-on and is the same in the front and
    the play.

### Inferred
- (I) By MAME's ymfm, the arcade's board plays these tunes with no hiss.
- (I) What is left:
  - the real OPL4's FM may render the arcade's FB7 patches unlike both emulators' cores;
  - or YM3's ranks 2-3: the effects' SCC channel, or the machine's own analog noise.

  Separating them needs a recording made on the hardware, or a model of the real OPL3/OPL4 chip.

### Not done
- **ymfm's YMF278B playing the port's writes.** io2vgm.py makes the VGM files, but MAME 0.289's vgmplay needs chip ROMs
  that are not here (ym2413_instruments.bin, ym2608_adpcm_rom.bin, dl-1425.bin).
- **openMSX's FM alone.** Setting the other devices' `<name>_volume` to 0 left the mix identical: they were not muted.

### Lanes and disk
- Lane a is released and openMSX is shut down. No MAME run is left.
- SP/ym4_work holds 92 MB, with nothing over 20 MB.

## Test ROM 35 published (2026-12-05, the main thread)
- **The build:** ym4 (68d9363, with ym3 and ym2 under it) fast-forwarded into main. From ym2's 93fb495 (a fresh clone's
  make rom TAG=35 gives c267b8c2...70e1, make test passed) to this commit only docs/ and tools/v9k/ym3, ym4 changed,
  none of them an input of make rom or make test. A fresh clone of this commit builds the same ROM.
- **Published:** the pre-release test-35, with the test ROM's four files exactly as sent to the user. No text changed:
  the notes still say "Built from branch ym2", which main now holds.
- **The files' SHA-256:**
  - the ROM: c267b8c211ba7379217f52d9a4f2a9c8acea1a4de2105acad44a0091c2b770e1;
  - the notes: e80bca498bbb1de46e7860325a996373e50defee0b43ea8e2fb82a96464276dd;
  - the testers' page: 08b9e496695c5b02ea243d1f5809f29f69cac1f4f6ef91deaf31907725a8c89f;
  - the openMSX script: 39271c6373de7ec5a99e83ee0daac872eb8973c5fafb18c1db23cad193d697e7.
- **Is a new probe needed?** No. The user asked; this is the main thread's judgement.
  - Since test ROM 34 (8784ff8) only msx/equ.inc (V9_TESTID) and msx/v9k/v9front.asm (fv_exec's write mask) have
    changed. Test ROM 35 starts the V9990 and the OPL4 with test ROM 34's code, which is test ROM 31's.
  - What test ROM 35 fixes shows on the screen, in the story after START. A player sees it; no probe measures it.
  - Testers who have run probe 4 need not run it again. Probe 4's files are unchanged.
- **The pages:**
  - probe-4's page now says it comes with test ROM 35 (before it, test ROMs 31 and 34) and starts the chips as test
    ROMs 31, 34 and 35 do;
  - test-34's page opens with a note: test ROM 35 replaces it, since on Yamaha's V9990 chip test ROM 34 shows the
    story's pictures as white rectangles.

## The testers on test ROM 35 (2026-12-06, the main thread)
- **The user, after the last tester's reports:**
  - "acredito que resolvemos tudo relacionado a v9990! tudo perfeito funcionando": the V9990 is right on the testers'
    machines.
  - "porém a OPL4 continua com problemas. som falhando e ruídos de fundo": with an OPL4, sounds fail and there is a
    background noise.
- **A tester's video of test ROM 35** (the user's, 2026-12-05): build/archive/reports/test35_turbor_gt.mp4 (131.9 s;
  a turbo R FS-A1GT). It shows the front, the story's pictures (right, not white) and the street.
- **The user's order:** take references that work on real machines, the manual and a ROM. Reverse-engineer an OPL4
  game's code and ours, and bring ours as close to it as possible.
  - The manual is now in reference/ (docs/OPL4_MANUAL_INDEX.md), and the OPL4 reference ROM in
    reference/opl4-reference-rom (both git-ignored).
  - The next steps: OR1 compares the reference ROM's OPL4 code and ours against the manual, and OR2 fixes ours.

## OR1 (2026-12-06): the OPL4 on real machines: the manual and the OPL4 reference ROM against test ROM 35 (build/archive/or1/or1.md)
Branch or1 (clone SP/v9k/m1c, from 59a661c): tools/v9k/or1 (or1io.tcl, the port log; or1refrun.tcl; or1ours.tcl;
or1an.py) and the manual's rules (docs/OPL4_MANUAL_INDEX.md). No code in msx/ changed.

### Verified
- **The video of test ROM 35** (a turbo R FS-A1GT, a phone's microphone).
  - There is no music in the story (39-53 s) or the street (57-120 s): neither the chords nor the melody of openMSX's
    $32 or $33 recording.
  - The effects are there: the gunshots' shape, the story's beeps.
  - The 8-16 kHz floor in the play is 12-15 dB over the front's and about 30 dB over the room's, steady, with no music
    playing.
- **The end of round 1 writes nothing new to the chip.**
  - x_opl_res writes the carriers' TL and B0h.
  - The jingle $3B is a tune whose first tick writes the same per-channel registers as every tune.
  - The globals come only from snd_init, the same at every call.
  - Every snd_init clears SNDR and SFXR and runs opl_init again.
  - SND_RUN (CE50h) and V9_BUSY (CE0Fh) gate the music. They lie outside those areas, and only restart's clear zeroes
    them. Neither can stay stuck for minutes: SND_RUN's increment wraps; v9_irq zeroes V9_BUSY.
  - rg_ram_random covers every 64-KiB block of the main RAM.
- **The OPL4 reference ROM** (openMSX log; mapper ASCII16-X).
  - Detection: C4h ≠ FFh.
  - Start-up: 105h = 03h first, then wave 20h-F9h = 0 (218 writes), F8h = 1Bh, 02h = 10h, FM 04h = 60h/80h.
  - The load: 02h = 11h, one 06h select, OTIR of a header + sample image (0.61 s, interrupts off, start-up only),
    02h = 10h.
  - Every access: BUSY (bit 0) polled before the select and before the data, with no deadline and no LD.
  - The FM part is not used (3 writes in 130 s).
  - A sound: TL 7Fh + level direct, key off + pan, OCT, FN, WN, TL + level direct, key on about 50 us after WN (no LD
    wait).
  - Every sound ends with a key-off (1044 key-ons, 1068 key-offs, no damp).
  - Play writes come from a main-program routine in RAM, with interrupts on.
  - Headers: DL/D2R FFh, RC/RR 0Fh.
- **Ours** (test ROM 35, the same log).
  - We poll BUSY and LD before NEW2.
  - The ID read comes 32 us after NEW2.
  - F8h = 36h and F9h = 00h only with wave RAM.
  - Wave slots 4-23 are never written.
  - The FM has fixed waits and no status.
  - A phrase stays keyed on, looping on its zero.
- **REA cannot open Z80 code:** its raw-binary architectures are 6502, x86, x86_64, arm, arm64 and m68k. The
  reference's routines were read from their bytes.

### Inferred
- **The top fault** (no music until round 1's end) is not explained by the chip's registers. Left: (A) the player
  not running, (B) the wrong kind detected at power-on, (C) a muted chip. A probe showing opl_on, op_fix, op_on,
  mus_q, SND_RUN, V9_BUSY and the FM writes a second decides it.
- **The play's hiss** is not the FM tune in this run. First suspect: the OKI slots left keyed on.
- **Real-chip risks at power-on:**
  - status 06h before NEW2, so our 250 ms poll and op_fix 1;
  - an ID read during the post-NEW2 LD;
  - an unwritten F8h, slots 4-23 and the test registers on a chip that was not reset.

### OR2's plan (or1.md section 4)
- The probe and the gates cleared at snd_init.
- The reference's start-up: wave 20h-F9h = 0, F8h and F9h always, BUSY-only polls.
- The FM cleared by the manual.
- BUSY before every select and data.
- The reference's phrase order with no LD wait, and a key-off at each phrase's end.
- Levels unchanged.

## OR2 (2026-12-06): the OPL4 driven the manual's way and the OPL4 reference's; test ROM 36
Verified (openMSX 22, Panasonic_FS-A1GT + gfx9000 + moonsound):
- Test ROM 35 under 19 power-on conditions (the RAM filled with 00h, FFh, 55h, AAh, E5h, rg_ram_random under 6 seeds; the
  chip not reset: F8h at 3Fh and another value, the wave slots keyed on, the test registers nonzero, the FM at random, all
  together, all together with the RAM at FFh; tools/v9k/or2/or2cond.tcl, or2cond.py): every run the same, the attract's
  first tune at 10.48 s and its FM in every second. No "effects only": the top fault is not reproduced in openMSX.
- Test ROM 35 leaves a chip that was not reset as it found it (21 wave slots left keyed on, the test registers kept), and
  keys no phrase's slot off. Test ROM 36 under the worst condition: no slot keyed on, the test registers 00h, F8h 36h, the
  music from the first tune (10.55 s).
- Every RAM byte the music's path reads (V9_BUSY, SND_RUN, V9_HOLD, SNDR's sh_8, sh_a, mus_q, opl_on, OPLR, op_on, op_fix,
  SFXR's pcm_pal) lies in C000h-F37Fh, which restart's clear zeroes in every mode; snd_init or the tick sets each before
  its first read. None is set only by the way out of round 1.
- The start-up at every snd_init: 105h = 03h, then BUSY and LD polled with a deadline before the ID; whatever opl_on comes
  out (1-3) the chip is defined: the FM of both banks by the manual (20h-BFh = 0, C0h-C8h = 30h, C9h-F5h = 0, 01h-03h, 08h,
  BDh = 0, 104h = 38h), and for opl_on 1-2 the wave part (00h-01h = 0, every slot damped and keyed off, 20h-F9h = 0, F8h,
  F9h, 02h = 10h). The test registers are written 0 although the OPL4 reference never writes them: the manual's normal
  operation (p. 17) needs them 0.
- Every OPL4 register access, FM and wave, follows a BUSY poll before the select and before the data, with a deadline
  (fm_bz about 100 us, okl_bz about 400 us; then fixed waits only); the fixed wait after each access stays (at least
  3.07 us, more than BUSY's 2.60 us, so a poll split by an interrupt routine's write is still safe); the phrases' writes
  run with interrupts off. In the walk of test ROM 36 (attract and round 1): 62,997 polls, no timeout; the wave memory's
  bytes alone go unpolled at a fixed pace, as the reference's.
- The phrases in the reference's order (TL 7Fh + level direct, key off, octave, F-number, wave number, level, key on), no
  LD wait, each slot keyed off (TL 7Fh, then key off) by a countdown of its length / 128 x 5/4 + 2 ticks: in the walk 61
  phrases keyed off 0.086-0.564 s after their end, 8 cut by the next phrase, none early.
- Against test ROM 35: the requests, tunes, effects, wavetable phrases and ticks equal and in order, the FM writes the
  same; the frames identical (shifted 0.070 s: each snd_init takes 65-130 ms longer in openMSX); idle 120 s, a game to
  the name entry, paltime and the V9990's io rules as before. Test ROM 36: 7203452a (a fresh clone gives the same).
Inferred (not shown):
- The top fault: at the first snd_init after power-on the chip comes from its reset with NEW2 clear, and test ROM 35
  polled the status before NEW2 (up to 250 ms, then fixed waits) and read the ID 32 us after NEW2 with no poll. That is
  the one difference between power-on and the way out of round 1 that our RAM does not explain; openMSX answers at once
  in any state. Test ROM 36 no longer depends on it.
- The hiss: wave slots left keyed on after their phrases and a chip left in test mode are the first suspects; test ROM 36
  removes both. The testers' reports decide.

## Test ROM 36 published (2026-12-06, the main thread)
- **The build:** or2 (09f97f5, with or1 under it) fast-forwarded into main. From 8a55ce1, test ROM 36's build, to 09f97f5
  only docs/V9990_PLAN.md and tools/v9k/or2/mknotes36.py changed, neither an input of make rom or make test. A fresh
  clone of 09f97f5 gives the same ROM with make rom TAG=36, and its make test passes.
- **The last checks on the final ROM** (OR2c, build/archive/or2c/or2c.md), all passed:
  - idle for 120 s from a fresh power-on: the interrupts on at the end, the front's last ten pictures all different,
    and 1,093 of 1,093 frames identical to test ROM 35's with OR2's known 0.07 s shift;
  - a game to GAME OVER and the name entry: every event at the time of OR2's first build (GAME OVER 45.598 s, the name
    entry 50.015 s). The queued run did not take the forced death, as on OR2's first build: the harness's fault, not
    the ROM's; run alone, it did;
  - the worst condition (or2.md 1.2): the attract's first tune (05h) at 10.55 s, with FM writes in every second of it;
  - the V9958's message at 20 s: "ROBOCOP V9K TEST36".
- **The HUD's "36":** OR2c's render could not tell its second digit from an 8. The main thread settled it from the
  code and the font:
  - the HUD writes glyph GL_TOP_0036 (10 in build/rom/v9k.inc, the arcade's char 36h), by the same expression that
    gives the 6 of the V9958's message, which OR2c read;
  - in the arcade's font, chars 36h and 38h have the same outline and differ only in their shading.
- **Published:** the pre-release test-36, with the test ROM's four files exactly as sent to the user.
- **The files' SHA-256:**
  - the ROM: 7203452a7eb1e56468db29974e4910b30cddd864949ecc798c9cbd3d979e7fd6;
  - the notes: be971d8b2eb1802e8be4ccfb34a3b2c75a1d20d20ee0f743c9339d52252259a7;
  - the testers' page: 4b132e3340b141da6629c263667959ff848cf220bb1ad7af7928b070aae3fe87;
  - the openMSX script: 129f110664af62cc5191e1619af6d1c6f71171b3c68c0c806ebc504b05ce6dfd.
- **No probe with test ROM 36.**
  - The V9990 is right on the testers' machines.
  - Test ROM 36 starts the OPL4 in a new way, which probe 4 does not.
  - The test ROM is itself the test: its notes ask the testers whether the music plays from the first power-on, and
    whether the hiss is there with and without the OPL4.
- **The pages:**
  - test-35's page opens with a note: test ROM 36 replaces it;
  - probe-4's page opens with a note: it is not needed for test ROM 36.

## PR5 (2026-12-07): probe 5, the OPL4's sound tests (build/archive/pr5/pr5.md)
The probe ROM (make probe5: build/msx/ROBOCOP_V9990_PROBE5.ROM and its notes ROBOCOP_V9990_PROBE5.txt); not sent, not
published. On the user's order the probe is about the OPL4 only: no game option, nothing of the V9990 tested, the game's
V9990 set-up never run; a V9990, when there, only shows the same text as the MSX VDP.
- **The build:** LAB 55 of the game's build (make rom LAB=55 TAG=36). The game's own sound code and data (snd_init,
  pcm_front, snd_isr, sfx, the music, the OKI phrases and their load) run under the probe's program: a loader in bank 253
  (msx/probe5/p5.asm) copies it into page 0's RAM at 0100h (p5_main.asm, p5_tb.asm, p5_opl.asm, p5_txt.asm; IM 1). Under
  LAB 55 only, the sound code reads its timebase through P5J_T6, P5J_T7, P5J_TMR and writes its figures into P5H (0080h).
  Test ROM 36 is unchanged (make rom TAG=36: 7203452a); make test passes.
- **Any machine:** an MSX2, MSX2+ or turbo R, with or without a V9990: the CPU (R800 or Z80), the VDP (V9938, V9958), 50
  or 60 Hz and the V9990 found at run time. The timebase: the turbo R's system timer (E6h, E7h; the BIOS's version 3);
  elsewhere a soft timer whose step is calibrated against the VBL (no E6h or E7h read, no MULUB or MULUW on a Z80). Every
  poll has a deadline; the waits count VBLs, each VBL with a deadline of 25 ms (MISS). The text: SCREEN 5 on the MSX VDP
  (32 x 26 characters, the BIOS's font), P1 on the V9990 (test ROM 28's set-up order) from 2 s after the start.
- **The steps** (the summary 163 s after the start on the turbo R, 171 s on a Z80):
  1. the start-up as test ROM 36's (snd_init, then the front's sound start), timed on a turbo R;
  2. the music in three parts of 15 s, each followed by the spoken "ROBOCOP" ($46): the attract's tune (5); the ED-209
     fight's, asked for as the game asks (a fade, then 2 after 64 ticks); the attract's again;
  3. the phrases, the voice ($46) and the punch ($3F), five of each way A (test ROM 36's: sfx and the tick) and way B
     (the manual's: LD polled clear after the tone's write, at most 1 ms, before TL and the key on);
  4. the street tune (1) with the punch each second, at F8h 36h, 24h and 1Bh, 12 s each;
  5. the silence: every slot damped and keyed off; 5 s at F8h 36h and F9h 00h, 5 s at 3Fh and 3Fh;
  then the summary, for a photo.
Verified (openMSX, the final ROM 1e7a0d03; tools/v9k/pr5/p5run.tcl and p5check.py):
- Six machines: FS-A1GT + gfx9000 + moonsound, FS-A1GT + moonsound, FS-A1FX + moonsound (MSX2+), Expert 2.0 + moonsound
  (MSX2, 60 Hz), C-BIOS MSX2 EU + moonsound (50 Hz), C-BIOS MSX2 EU alone. On each, every screen shows the probe's text
  (the V9990's too), and the summary is reached.
- With the moonsound: opl_on 16h (640 KB of wave RAM), the ID 30h; 18 phrases loaded and read back with 0 bad bytes (on a
  Z80 the first 2 KiB of each), the signature 4F 4B 49 12. In each part 1,029-1,043 ticks and 1,616-1,709 FM writes, the
  first 2-4 VBLs after the request, the voice after each; registers 2, F8h and F9h 30h, 36h, 00h after each part. Way A:
  LD still set at the key on, 10 of 10. Way B: LD clear after 296 us (turbo R) to 308-312 us (Z80), none late. No
  deadline passed. On the turbo R the start-up takes 1,492 ms, the load 1,399 ms, the longest phrase 138 ms.
- The requests are the game's: 5, FEh, 2 (2.1 s later), 5, FFh, then 1 for step 4. 59 key ons, all of the voice (13) and
  the punch (46). The mix writes: snd_init's (F8h 36h, F9h 00h), step 4's 36h, 24h, 1Bh and back, step 5's and back.
- Without the moonsound: NO OPL4 (C4h reads FFh), the summary 11 s after the start, no request.
- The sound (openMSX's soundlog, each second's RMS): step 2's music -39 to -43 dBFS; step 3's voice -27, the punch -33;
  step 4's A -32, B -31, C -29 (the punch included); step 5 silent. openMSX's OPL4 has no noise floor, so step 5 says
  nothing of real chips.
- The shots never play on the OPL4: the game's effects (the YM2203's) play on the game cartridge's SCC, through the MSX's
  own sound. The OPL4's wave part plays only the OKI phrases ($3E-$4F), its FM part the music.
- F8h 36h is the FM at -18 dB on both sides (3 dB a step: 24h -12 dB, 1Bh -9 dB, 3Fh off); F9h 00h is the wave part at
  0 dB.
- On the turbo R 1-2 of about 9,200 VBL waits a run ended by their deadline (MISS); none on a Z80.
Inferred (not shown):
- The turbo R's MISS: a VBL whose interrupt came late or whose flag was lost. Each costs at most 25 ms of a wait.
- On a Z80 the load cannot be timed: it runs with the interrupts off, and the soft timer advances only when read. The
  summary says so.
Not checked: real machines; the Sony HB-F1XD, HB-F1XDJ and HB-F500P (ROMs missing in the MCP's openMSX set-up).
Hooks for PR6 (not built):
- the jump table at P5J (0100h): T6, T7, TMR, and BBF, BBW, BBR (ret stubs), called after each OPL4 access when P5BB is 1
  (player.asm's FM write and wave accesses; okiload.asm okl_wr, okl_rd);
- P5_VAR (P5H+30) picks the start-up from p5_mtab (only p5_seq, test ROM 36's, now);
- the text module (p5_txt.asm): the 32 x 26 buffer, p5_show to both screens, SCREEN 5's bitmap for a QR code.

## PR5b (2026-12-08): probe 5B, the review's fixes (build/archive/pr5b/pr5b.md)
Probe 5 was reviewed (build/archive/pr5/pr5_review.md: no blocker, but defects that could make the photo state false
things). PR5b fixes them on branch pr5b. make probe5 (or probe5b) gives build/msx/ROBOCOP_V9990_PROBE5B.ROM (SHA-256
3a7bf410..., after the verifiers' fixes below; the first build was a957cbe1...) and its notes ROBOCOP_V9990_PROBE5B.txt
(61fc4f58...; before question 7's change ce758c03..., first 55af42f2...); not sent, not published. The summary's line 2 shows the build ID, BUILD 41BFH (first
F8B0H): the CRC-16 (CCITT) of the program as copied to RAM (tools/v9k/pr5b/p5bid.py computes it from the ROM). Test ROM
36 is unchanged (make rom TAG=36: 7203452a); every change to the game's files is under LAB 55 or a comment. make test
passes (190 tests, 18 skipped).
- **The fixes, by the review's IDs:**
  - D1: no deadline is an equality. Limits of 128 counts or less are met by "cp n / jr c" (the soft step is capped at
    229 counts a read); oi_rdy (P5J_RDY under LAB 55) and way B's LD wait end on 255 or a wrap of the 8-bit count
    (p5_dl), the saturated value stored, LATE or FIX set. tools/v9k/pr5b/p5bdl.py models it.
  - D2: NO OPL4 FOUND only for opl_on 0; 1 and 3 say FM AT C4H / C0H, OPL4 ID NOT SEEN, with register 2's raw byte and
    the ID bits. Step 2 runs for any opl_on but 0 (no voice below 6), step 5 for 1-2 (and 6 on), steps 3-4 for 6 on.
  - D3: JIFFY (FC9Eh) read at the loader's entry; T+ (the time since the BIOS's start) on every screen, each step's
    start on the summary (lines 23-24); S#0's F polled while the interrupts are off, those VBLs counted.
  - D4: FM timer 1 (array 0, C4h/C5h, or C0h/C1h with opl_on 3) at each part's start and 1 s later, interrupts off,
    FT1 polled with a deadline, then IRQ reset and the timers masked and stopped: FM TIMER OK/NO (line 18).
  - D6: below opl_on 6 step 2's voice is not played (VOICE: NO WAVE RAM, NOT PLAYED). D7: A: NO WAIT (TEST ROM 36),
    B: LD WAIT, the manual's p. 19 [16] cited (it bars only some registers during a header's load, not TL or the key on).
  - D8: the 18 wave headers (200000h-2000D7h) read back with the game's rule (register 6 selected before every read, the
    latch's read dropped when OKL_LAT is 1) against okl_one's 12 bytes, on their own row (line 14); $4B's skipped with
    128 KiB. The signature and the phrases keep PR5's readback (register 6 selected once): a machine where only one of
    the two works shows it (U10).
  - N1: "<1 POLL", "1 POLL", "255+", "65535+", "--" for a voice never started, FIX C0H for the C0h path, the wave rows
    hidden with no wave RAM. N2: only bits 7-5 as the ID, the raw byte shown. N3: the B starts whose first read saw LD
    counted (LD SET n OF m), LATE saturated. N4: step 5 writes DAMP (40h) to 68h-7Fh before the key offs. N6, N7, N9:
    comments corrected (the SCC runs as in test ROM 36; the mix's 3 dB steps, PDF p. 24 [21]), "~" before a Z80's
    estimated microseconds. N10: the build ID, hex values marked H, MISS per step, the A row named for what it reads.
  - U1: past 64 foreign interrupts in a row with no VBL, p5_isr returns without EI and counts INT STUCK (line 5); the
    verifiers' deadline-1 changed it (below). U2:
    p5v_vbl read again before a MISS is counted. U3: register 2 read a second time for the display (ID2), opl_on
    untouched. U4: on a version-3 BIOS E7h must count (10 steps or more over 1-2 frames) before the system timer is
    used; the timer in use on line 5. U5: per-phrase load times in 24 bits, through each bank, those over 200 ms
    counted. U7: the loader writes a pattern at 0000h of the RAM it maps into page 0 and looks for it at C000h (page 3)
    and 4000h (page 1); if it shows there, it tries the mapper's segments 3, 0, 1, 2 for page 0 (FCh), else it stops
    with a message.
  - The notes: plain English, the video from power-on to the summary, the Q2 and Q3 grids, the TIME row, how the probe
    was started and when (question 1), Q4's "no difference" and "all too quiet", the listening chain (question 7),
    OPL_ON 01H/03H, FM TIMER NO on a re-creation, T+, "~", A and B, the SCC, what a clean run clears (D12).
Verified (openMSX 22, MSX-AI lane a; tools/v9k/pr5b/p5brun.tcl and p5bcheck.py; the first build's ROM a957cbe1):
- Six machines reached the summary, each screen equal to the probe's text buffer (the MSX VDP's SCREEN 5 bitmap read
  back against the font; the V9990's layer A names), the build ID F8B0H on each: FS-A1GT + gfx9000 + moonsound (163.6 s
  from power-on), FS-A1GT + moonsound (163.2 s), FS-A1FX + moonsound (172.8 s), Expert 2.0 + moonsound (172.4 s), C-BIOS
  MSX2 EU + moonsound (50 Hz, 172.2 s), C-BIOS MSX2 EU alone (NO OPL4 FOUND, 16.5 s).
- With the moonsound: opl_on 16h, register 2 20h/30h (ID 1/1), FM TIMER OK six times, 18 phrases loaded, the signature
  and 18 headers read back with 0 bad bytes, every phrase too (on a Z80 the first 2 KiB of each), way A's LD read set
  after the tone 10 of 10, way B's LD set at its first read 46 of 46 and clear after 289 us (turbo R; ~183 us estimated
  on a Z80), none late, no MISS, no INT STUCK, no deadline passed.
- PR5's turbo R start-up figures were each one 256 ms wrap short (U5): SND_INIT 1,750 ms (not 1,492), LOAD 1,656 ms
  (not 1,399), the longest phrase 353 ms (not 138); openMSX's own watch of snd_init gives 1,753 ms. The R800 loads
  134,052 bytes at about 12.4 us a byte.
- Three more runs: a held V9990 interrupt injected 20 s in (U1; the FS-A1GT's R800 only): INT STUCK 255+, the summary
  still reached, step 2's music stopped (P1 T449, P2 T6, P3 T9) and way A's starts with it (A: 0 OF 0); an OPL3 at
  C4h (opl_on 01H: FM AT C4H, OPL4 ID NOT SEEN, register 2 FFh, steps 2 and 5) and an OPL3 at C0h (opl_on 03H, FIX
  C0H, step 2 only).
- T+ against the emulated time from power-on: a constant 3-5 s on the FS-A1GT, FS-A1FX and Expert (the BIOS's clock
  starting late), within 1 s on C-BIOS; it moves less than about 1 s over a run.
- The deadline model (p5bdl.py): on a Z80 at 2.0-8.0 MHz every deadline ends within 2 x its limit in the soft timer's
  counts (fm_bz's and p5_wbz's 26 counts at 1.9997 x the worst); on the turbo R's E6h/E7h within one count over it;
  every P5_SIN the clamp allows ends with no count wrapping first. In real time a Z80's soft counts are estimates: fm_bz's
  26 counts (102 us) can take 357 us at 2.2 MHz. PR5's exact-255 rule never ends at 13 calibrations between 2.0 and
  8.0 MHz.
Inferred (not shown):
- On a real chip, way B's LD SET count and the header rows will tell whether LD rises at once (U11) and whether the
  readback rules agree (U10); openMSX shows only that both work there.
Errata to PR5's section above (and pr5.md): the start-up, the load and the longest phrase on the turbo R are 1,750,
1,656 and 353 ms (U5); way B is not "the manual's" way (D7); PR5's step 5 keyed off without DAMP (N4); F8h's table is
on PDF p. 24 [21] (N7); the SCC is not off: the sound's tick turns it on as in test ROM 36, at volume 0 (N6).
Not checked: real machines; the Sony HB-F1XD, HB-F1XDJ and HB-F500P (ROMs missing in the MCP's openMSX set-up);
re-creations of the OPL4 (none in openMSX); a real held interrupt (only the injected one); a flash cartridge's menu as
the start; the review's D9, D12 (the game's context), N5, N8, U6, U8, U9, U10 and U11 (PR6's).
After the verifiers (2026-12-08): three independent checks of the first build (a review of the diff, an audit of the
deadlines with its own model and openMSX runs, a run of their own) found two major defects. Both are fixed in the final
build (ROM 3a7bf410..., notes 61fc4f58... after question 7's change below, BUILD 41BFH):
- diff-1 and deadline-3: D4's teardown wrote RST (0480h) before the mask and stop (0460h), the reverse of oi_tst's and
  opl_init's order. A chip or core that keeps IRQ set until the next RST could hold /INT after each FM TIMER check, and
  the probe would then stop the music by itself. Now 0460h, then 0480h: RST is the last write.
- deadline-1: U1's limit did not free a Z80 from a held /INT. A VBL inside a run of foreign entries cleared the count,
  and snd_isr's EI let a nested run in, so the main program never ran again (FS-A1FX at 3.58 MHz and 60 Hz, C-BIOS at
  50 Hz, injected at 20 s: no summary by 420 s). Now:
  - only p5_w1 (the main program) clears the count;
  - once INT STUCK, every foreign entry returns at once without EI;
  - the waits run the VBL's work (pcm_vbl_go, snd_isr) through p5_fpw while the interrupts are off, so the music goes on;
  - p5_cal and p5_vbe poll S#0's F after an INT STUCK.
- diff-2: the notes' OPL_ON 01H and 02H lines are corrected: test ROM 36 plays the voices on the SCC there.
- The notes' question 7 no longer asks about speakers that go to standby by themselves, nor for a second run with
  headphones. The user, 2026-12-08: the physical speakers are not the cause, since other ROMs play right on the same
  set-ups. The analyses' checkers had rejected that idea too. Question 7 keeps where the sound comes out and into what,
  which the balance (question 4) needs.

Verified on the final ROM (openMSX 22, lane a, pr5b_verify/main_recheck/dl_run.tcl with the new build's addresses):
- **A V9990 /INT held from 20 s:**
  - FS-A1FX at 3.58 MHz and 60 Hz: the summary at 189.6 s, against the control's 174.3 s. The music is complete (P1-P3
    T1037-1040, W1616-1709), STUCK 255+, SP 9563.
  - C-BIOS MSX2 EU at 50 Hz: the summary at 185.5 s.
- **The same /INT held from 14 s,** on the FS-A1FX at 2.0 MHz: the summary at 192.7 s, the music complete, STUCK 2.
- **FS-A1GT + gfx9000 + moonsound:** the summary at 163.5 s, with the first build's figures (the E6H timer, SND_INIT
  1751 ms, LOAD 1656 ms).
- **C-BIOS MSX2 EU with no OPL4:** NO OPL4 FOUND at 16.5 s.
- **Expert + OPL3Cartridge_Moonsound_compatible:** "FM AT C4H, OPL4 ID NOT SEEN", the music on that FM, FM TIMER OK, the
  summary at 88.5 s.
- **A /INT held from before the probe starts** (4 s on the FS-A1FX at 2 MHz) hangs the BIOS's own handler, with the PC in
  the BIOS, before the probe ever runs. That is outside the probe's reach.

Left as they are (minor, not fixed):
- deadline-2: on a Z80 the short BUSY limits take up to about 3.6 times their time in real time. They are bounded, and
  nothing hangs.
- deadline-4: a narrow case in which E7h wraps, on a turbo R that sees no VBL.
- deadline-5: the label NO VBL after an INT STUCK during the calibration.
- run-1: on a Z80, T+ runs about 0.4 s behind JIFFY.
- run-2: placeholders on step 2's live lines.
- Line 26's FIX after the C0h path, explained in the key.

## Probe 5B published (2026-12-08, the main thread)
- **The build:** pr5b (b4d2567, with pr5 under it) fast-forwarded into main. The ROM was built from bf15f81. A fresh
  clone of bf15f81 gives the same ROM with make probe5, test ROM 36's ROM (7203452a...) with make rom TAG=36, and its
  make test passes. From bf15f81 to b4d2567 only docs/V9990_PLAN.md and the notes changed. The notes are
  msx/probe5/ROBOCOP_V9990_PROBE5B.txt, which make probe5 copies and does not assemble.
- **Published:** the pre-release probe-5b, with the probe's two files exactly as sent to the user.
- **The files' SHA-256:**
  - the ROM: 3a7bf4107d54fc4dfeaf52916f3cf40270ee51b540bc83d0dcca24a3eb5cd123 (BUILD 41BFH on its summary);
  - the notes: 61fc4f58addce48edaa9f894a33fed0004ea11d8272c75182d5d096ee5feeefc.
- **The pages:**
  - probe-4's page: under its opening note, a pointer to probe 5B for the OPL4;
  - test-36's page opens with a note: probe 5B comes with it, for the OPL4.
- **What the reports decide** (inferred, not shown):
  - if the testers hear everything in the probe from a power-on, the faults come only with the game's own screens and
    timing, and the next step is a test ROM that records the game's OPL4 accesses;
  - if the probe fails too, its summary's figures narrow the cause.

## Probe 5B on an MSX2+ with an emulated OPL4 (2026-12-08, the user's run)
The user ran the published probe 5B (BUILD 41BFH) on their SX-2, an FPGA MSX2+: a Z80 at 3.54 MHz, 60 Hz, a V9958, no
V9990. Their MSX Pico+ (firmware v2.13) held the probe's ROM and emulated a MoonSound with 256 KiB of sample RAM. The
probe started from the cartridge's menu, 44 s after power-on. The summary's photo is in build/archive/pr5b/. Shown:
- **The OPL4 found as test ROM 36 finds it:** OPL_ON 0AH (256 KiB), register 2 20H on both reads, ID 1/1.
- **The start-up:** SND_INIT ~3685 ms and LOAD ~3669 ms, the soft timer's estimates on a Z80. It loaded 18 phrases,
  134,052 bytes.
- **The memory:**
  - the signature 4FH 4BH 49H 12H read back with no read latch (LAT 0);
  - 18 phrases checked (2 KiB each), 0 bad;
  - 18 headers, 0 bad.
- **The music:** complete in all three parts. P1 T1041 W1621, P2 T1030 W1709, P3 T1041 W1621; openMSX's runs gave
  T1037-1040 and W1616-1709. FM TIMER OK at every check.
- **No wait was ever needed:**
  - WAIT FM 0, RDY <1 POLL, WV 0;
  - LD never seen set: A 0 of 10, B 0 of 46, B's wait <1 poll.
- **The mix registers** (F8h, F9h) read back FFH: this emulation does not return them.
- **No VBL missed** in any step (MISS 0 0 0 0 0); STUCK 0, SP 0, LN 0. The steps at T+ 0:44, 0:50, 1:50, 2:37 and 3:15;
  the end at 3:27.
- **The user:** everything played ("funcionou tudo"). The levels were very low on this machine (open; the probe does
  not measure loudness).
- **The cartridge's sample RAM** was set to 0 KiB at first. The probe then said NO WAVE RAM, and the game would play its
  voices on the SCC there.

Inferred (not shown):
- On this emulation the start-up, the loading and the music work from a power-on, as in openMSX.
- Neither shows the real chip's timing: BUSY and LD are never set there. A fault that comes from writing while a real
  YMF278B is busy or still loading a header cannot show on either. The real-chip testers' reports decide.
- An emulated OPL4 needs its sample RAM set: 128 KiB holds round 1's phrases, 256 KiB holds every phrase.

## Probe 5B on a real turbo R with a V9990 and a real OPL4 (2026-12-10, a tester's report and video)
A tester filmed a whole run of the published probe 5B (BUILD 41BFH) on a real turbo R: the R800 at 60 Hz, a V9958, a
V9990, a real OPL4 with 2 MiB of wave RAM. The probe started from a flash cartridge's menu.
- **The tester's report (through the user):** the first run after power-on was silent, with no sound at all. After
  a reset, the probe ran again and everything played.
- **The video is that second run, after the reset.** It runs 170 s, filmed by a phone at the TV, with its sound, and
  is in build/archive/pr5b/. T+ on the screens = the video's time + 26 s. Shown on the
screens (the summary read from the video's frames):
- **The OPL4 found:** OPL_ON 42H (2048 KiB), register 2 20H then 30H (the ID, then opl_init's bit 4), ID 1/1;
  C4H 00H 00H 00H, NOW 00H, FIX 0.
- **The start-up:** SND_INIT 2374 ms, LOAD 2248 ms (the system timer). LOADED 18, LONGEST 480 ms, one phrase over
  200 ms. WAIT FM 0, RDY 7, WV 0.
- **The memory:** the signature 4FH 4BH 49H 12H, LAT 0; 18 phrases checked, 0 bad; 18 headers, 0 bad.
- **The music:** P1 T1037 W1616 F3, P2 T1027 W1709 F2, P3 T1037 W1616 F3 (the first FM write 2-3 VBLs after each
  request), each P1 V02H. FM TIMER OK at all six checks.
- **The mix registers read back:** F8h 36h, F9h 00h after each part; register 2 30H at the end.
- **LD on the real chip:**
  - A: LD read set right after the tone's write, 10 of 10;
  - B: LD set 46 of 46, none late; LD's wait 281 us on average, 292 us at most.
  - The manual gives about 300 us for a header's load.
- **The timing:** the steps at T+ 0:31, 0:35, 1:33, 2:18, 2:55, the end at 3:06. MISS 0 0 0 0 0, SP 0, LN 0, STUCK 0;
  END FM WAIT 0, FIX 0.
- **Not shown:** the tester's written answers (which level in step 4, a hiss in step 5).

Measured from the video's sound (the mid channel's RMS; a phone in the room, so levels are relative):
- **The music:** heard in all three parts from their first second, 20-25 dB over the probe's own silences (step 5).
- **The voice ("ROBOCOP"):** heard after each part, 15-20 dB over the music.
- **Step 3:** 5 of 5 heard in each group, at equal levels within a group:
  - group 1, the voice, way A: T+ 1:39-1:48;
  - group 2, the voice, way B: T+ 1:51-2:00;
  - group 3, the punch, way A: T+ 2:03-2:07;
  - group 4, the punch, way B: T+ 2:10-2:14.
  - A and B are equal in level.
- **Step 4:** the music between the punches (the median of 50 ms frames) was:
  - A (F8h 36h): -46.2 dB;
  - B (24h): -40.3 dB;
  - C (1Bh): -35.5 dB.
  - That is +5.9 and +4.8 dB, against the register's +6 and +3 dB.
  - The punch's peaks stayed at -24 to -26 dB. The music sits about 21 dB under them at A (test ROM 36's level), 15 dB
    at B and 11 dB at C.
- **Step 5:** both halves are at the room's level: medians -67.2 dB (the game's mix) and -68.9 dB (muted). No
  broadband hiss. Faint narrow lines near 3.2 kHz and 9.4-9.8 kHz appear in the first half (and in step 1) and are gone
  in the muted half.

Inferred (not shown):
- **The probe reproduces S1.** BRIEF_pr5.md: the OPL4 is silent after power-on and fine after a reset. The fault is
  therefore in the power-on path that the probe shares with test ROM 36: the OPL4's state after power-on, and what
  opl_init and x_ok_load read and write at that time. It is not in the game's interrupts, the V9990 or the game's own
  sequence.
- **The first run most likely wrote nothing to the OPL4.** The run after the reset loaded the 18 phrases again
  (LOADED 18, LOAD 2248 ms), and x_ok_load skips the load when it reads its signature at 2000F8h. So the first run most
  likely left no signature: it did not find the OPL4 or its wave RAM, or its writes did not land. This holds unless the
  cartridge's memory loses its content at a reset, which is not known.
- **After a reset, the shared code works on a real chip.** It runs from the loading through every tune and phrase,
  with the chip's real BUSY and LD timing (LD 281 us, against the manual's ~300 us). Way A, test ROM 36's way, plays.
- **A suspect, to be checked against the first run's figures:** the chip not fully cleared by the power-on's reset
  (for instance, the cartridge's clock starting late against the slot's /RESET), while the reset button clears it.
  Then opl_init's first status read (C4h FFh: nothing there, so oi_c0) or its ID read (register 2) fails, leaving
  opl_on at 0 or 1: no load and no tune.
- **S3:** at test ROM 36's level the music sits about 21 dB under the OPL4's punch. The tester's choice in step 4
  decides. The SCC's shots were not measured (D11).

Open, for the user's decision:
- **The first run's figures.** The tester leaves the machine off for a minute, powers it on, and starts the probe as
  before. The tester then photographs step 1's results (rows 4-10) and the summary. After that, the reset and a second
  run, its summary photographed too.
  - Also: did the silent run go through steps 2-5 with the counters moving, or show NO OPL4 FOUND and jump to the
    summary?
- **The fix then goes into opl_init's power-on path,** in both the probe and the game, on the user's order.

## Probe 5B's silent start is intermittent (2026-12-10, the tester's report through the user)
- **Shown (the tester's words, through the user):**
  - The first run after a power-on was silent.
  - After the reset, everything played: that run is the video.
  - 24 hours later, after a power-on, everything played again.
  - The tester will not be asked to run the same probe again (the user's decision).
- **The manual:**
  - /IC's reset pulse must last at least 3000 master clock cycles: about 89 us at 33.8688 MHz (p. 62 [PDF 65]).
  - /IC clears the registers (p. 35 [PDF 38]).
- **Inferred (not shown):** the fault fits a chip that some power-ons leave uncleared. The cartridge's clock starts
  after the slot's /RESET has ended, so the chip keeps random register contents. The reset button always clears it,
  because the clock is running by then. opl_init then trusts its first answers:
  - one status read (op_s1: FFh, so oi_c0);
  - one ID read, after oi_rdy's 1 ms (otherwise oi_o3);
  - no retry and no proof that the chip obeys.
  - A chip left with random contents can fail any of these, and then the sound stays off until the next snd_init.
  - In test ROM 36 the sound came back mid-session with no reset. So a later start-up can reach the chip.
- **Proposed, for the user's decision: opl_init's power-on hardening (test ROM 37, no new probe).**
  - Do the reset's work by hand before the detection: 105h NEW/NEW2, the timers stopped and their flags reset, the test
    registers 0.
  - Retry the detection for up to about 1 s, and only when an answer is wrong.
  - Check FM timer 1 as the proof, and redo the start-up if it fails.
  - Have the later snd_inits retry when no OPL4 was found.
  - Add a black box to the test builds: the attempts and the first status and ID read, shown beside the test ID.
  - Check it in openMSX with injected wrong answers (each kind), plus the usual machines with and without an OPL4.

## PW1 (2026-12-10): the OPL4's start-up in attempts, its proof, the watch, the load read back; test ROM 37 (build/archive/pw1/pw1.md)
The design (BRIEF_pw1.md with its Addendum 1: the OPL4 was found by its ID in every silent start, so the chip answers but
does not work yet):
- **msx/opl4/pwdet.asm (FAR16) x_pw_det**, called by opl_init at every snd_init (interrupts off): attempts. Each is test
  ROM 36's detection (C4h; 105h = 03h; oi_rdy; the ID) and then the FM timer 1 proof (the flags reset and read 0, timer
  1 started, its overflow read as C0h within a deadline, the flags and the IRQ reset again; the interrupts off only from
  the timer's start to its stop, the IRQ never left asserted). A failed attempt does the reset's work by hand (105h 00h
  then 03h, 04h 60h then 80h, FM 01h = 0 in both arrays, wave 00h-01h = 0, op_fix 0) and waits 10 ms. Bounds: 90
  attempts at the first opl_init after a power-on or a reset (about 1 s), 3 at a later one, 3 whenever every C4h read
  gave FFh. The outcomes are test ROM 36's (the ID right: an OPL4, opl_on 2, even without the proof; a wrong ID: oi_o3,
  then oi_c0).
- **x_pw_tick (the watch)**, from opl_tick while pw_wt is nonzero (an OPL4 kept without its proof): every 60 VBLs the
  reset's work and the proof. When the proof passes: op_fix 0, the start-up's registers again (oi_set without its 12 ms
  wait, F8h, oi_fm), no load, and the current tune restarted through mus_q (a pending request or a fade under way keeps
  its meaning). Until the phrases load the voices take v1.0.0's SCC path (opl_on below 6: msx/opl4/oki.asm ok_cmd's
  pq_c1).
- **msx/opl4/okiload.asm:** after the load the signature (20h:OKL_MAG) is read back; if wrong, the wave RAM counts as
  absent (opl_on &= 3, F8h = 1Bh) and the next snd_init loads again.
- **The black box (test builds only):** msx/ram.inc pw_boot, pw_bk, pw_sec (PW_RAM = PC_FRM-5, above restart's clear,
  zeroed by x_tb_detect after a power-on or a reset); msx/v9k/v9hud.asm hud_pw shows three digits after the test number,
  blank after a clean start. "9SS": the boot's OPL4 failed its proof and the watch saw it work at its SS-th run (one a
  second from the first run of the tick, about 12.5 s after the power-on in openMSX; 99 = 99 or more). Otherwise "KAD":
  K the boot's first failure (0 none, 1 C4h FFh, 2 BUSY and LD stuck, 3 a wrong ID, 4 the proof; plus 4 if the boot
  ended without its proof passed), A the boot's attempts (9 = 9 or more), D 1 if the OPL4 was found only at a later
  snd_init, plus 2 if a load's signature read back wrong.
- **Room:** the sound bank 6051 bytes (ends 97A3h, below OP_PGT 97C8h); FAR16 4586 bytes (ends B1E9h, below B800h).

Verified (openMSX 22, Panasonic_FS-A1GT + gfx9000 + moonsound; the faults by tools/v9k/pw1/pw1.tcl, summed by pw1sum.py):
- Clean: 1 attempt, x_pw_det 0.666 ms; the music from the first tune; no watch; the HUD's three digits blank.
- C4h FFh on the first attempt only: found at the second (HUD 37120).
- C4h FFh always: 3 attempts, 20.07 ms more than test ROM 36; oi_c0 (HUD 37530). With no MoonSound: 20.07 ms more at
  each snd_init.
- A wrong ID always: 891 ms at the boot (90 attempts), 20.6 ms at later snd_inits; oi_o3's OPL3 (HUD 37790).
- The proof failing always, the ID right: the phrases loaded (opl_on 16) and kept; the watch ran 32 times, about 1.16 ms
  each (HUD 37890).
- The dead chip (the proof and the readback forced to fail for 20 s): 90 attempts (981 ms), the readback wrong (opl_on
  2, the voices on the SCC path); the watch's ninth run passed at 20.54 s, its redo took 57.1 ms and the tune restarted
  at 20.60 s; the game's snd_init at 40.2 s loaded the phrases (opl_on 16) (HUD 37909).
- C4h FFh at the boot only: the OPL4 found at the next snd_init and the phrases loaded (1658 ms in openMSX); the pause
  there about 1.75 s longer in openMSX (HUD 37531).
- Against test ROM 36 (seed 41): the idle run from a fresh power-on (110 s, rg_ram_random): its 1093 front frames
  identical; a game to its forced game over (tick 360), the high-score page and the attract: 2196 frames identical (3
  more of test ROM 37's after the run's end unpaired); a game to the name entry: every event at the same time (PLAY
  30.509, the game over 43.004, GAMEOVER 45.598, BTOVER 49.597, ENTRY 50.015, FRONT 50.435); a frame of the play (PLAY +
  4 s): 29 pixels differ, all in x 17-23, y 0-7, the test number's second digit. The turbo R's screen shows "ROBOCOP V9K
  TEST37".
- make test passes (banklint with it); make probe5 builds. Test ROM 37: 2a37730d (make rom TAG=37).
Not met, not run:
- The watch's run costs about 1.1 ms in openMSX (the target was 0.5 ms) and the redo 57 ms (the target 5 ms; the full
  register set-up, with the interrupts on, once, when the chip comes alive).
- The walk's checks (sndcmp against test ROM 36, ioch, paltime) were not run: FZ2's walk (tools/v9k/m1j/jw.tcl through
  tools/v9k/paltime.tcl's k4f_go.tcl) stops in k4f_arm0, which looks up g_came in FAR30's labels; msx/v9k/v9gate.asm is
  no longer in FAR30. The first emeas run of test ROM 37 missed its forced game over (the harness's hook did not fire);
  its rerun with a log line in the hook fired at tick 360, as test ROM 36's.
Inferred (not shown):
- The real chip's times differ: with LOAD's 2248 ms (probe 5B), the late find's pause about 2.35 s.
- (Superseded by the review below: the watch no longer writes 105h.) A chip whose timer never passes the proof but plays
  got the reset's work once a second from the watch (105h 00h then 03h among it) while the music played: a click or a
  lost note each second was possible on a real chip.

### PW1's review (the main thread, 2026-12-10)
- **The change (00b147d):** the watch's reset work leaves 105h alone (msx/opl4/pwdet.asm pwd_cw: pwd_clr without 105h
  00h then 03h). A chip that plays while its proof fails keeps NEW and NEW2; the watch's other writes (04h 60h then 80h,
  FM 01h = 0 in both arrays, wave 00h-01h = 0) put values that a working chip already holds. The attempts at the boot
  and at each snd_init keep the full pwd_clr (nothing plays there).
- **Verified** (openMSX 22, Panasonic_FS-A1GT + gfx9000 + moonsound):
  - The eight fault runs again on the reviewed build (tools/v9k/pw1/pw1.tcl): every outcome, end state and HUD code as
    before (37___, 37120, 37909, 37530, 37790, 37890, 37531, 37530). 105h was written 878 times against 960: the watch's
    two writes a run are gone (8 runs in the dead chip's case, 33 in the failing proof's). The watch's run takes 0.98 ms
    (about 1.16 ms before); the redo still takes 57.1 ms.
  - FZ2's walk (the attract and round 1, 200 s, seed 41, the io trace and paltime) on test ROM 36, on test ROM 37, and
    on test ROM 37 with the proof failing always (pfall: the watch runs every second from 12.5 s to the end):
    - **sndcmp, 36 against 37:** equal and in the same order: the plays (1,595 ticks each), the requests, effects and
      tunes (603), the drivers' takes (21) and the wavetable phrases (508). The FM writes differ in two ways:
      - timer 1's registers 02h and 04h at each snd_init (the proof);
      - where the game slips one VBL against the music (the segments start 17, 33, 16, 16 and 50 ms later; the fade
        at play 1 tick 722 comes at 66.664 s against 66.647 s). The same writes then interleave one VBL apart, for
        example a fade step against a note (register 54h: 44 against 56 once).
    - **ioch:** the three walks alike. R#6 {5: 6}; P#0 read twice at 5.046 s; P#2 never; 30,078 commands (30,077 with
      pfall), none without all 21 registers.
    - **paltime:** writes in the drawn area: 634 (36), 633 (37), 633 (37 pfall). All are BPD_DE+356's at the start
      (7.44 s, 4 frames), on display lines 0-5 and 260-261 as before (counts within 5). The watch's proof, with the
      interrupts off, put no palette write in the drawn area.
    - **37 pfall:**
      - 105h was written only at the boot's attempts (8-9 s: 269) and at the snd_inits (38, 109-110, 123 and 194 s:
        64), never by the watch. FM 01h was written 296 times (9 in the clean walk).
      - The plays are equal.
      - 16 voice requests (value 81, every 60 logic ticks from play 1 tick 638) come one logic tick later, up to 0.2 s
        later. The game slips about one VBL every 7.5 s against test ROM 37's clean walk: the watch costs about 1 ms
        a second.
- **The harness:** tm3g_work/walk.tcl's clone (v9k/tm3c) is gone, so copies point at this clone (SP pw1_work/walk_p.tcl,
  gl_p.tcl, jw_p.tcl and jw2p2.tcl). The gate's labels come from FAR24 (pw1_work/wcommon.tcl's tb_run, with FAR24_BANK
  for the gate's log), because M1C moved msx/v9k/v9gate.asm there. The second walk in one session wrote its io lines
  into tb.txt; they were split afterwards. The walks' traces were deleted after these figures (summaries in pw1_work/keep).
- **The build:** a fresh clone of pw1 at 00b147d builds the same test ROM 37, SHA-256
  3522bd2126b95487d8840d1a95c1ceb2977bb74c766894627ca091370e675c16 (make rom TAG=37), and make test passes (190 tests,
  18 skipped). That ROM replaces 2a37730d, which was never sent. The notes come from tools/v9k/pw1/mknotes37.py run
  with that SHA, with no barred words.
- **Inferred (not shown):**
  - On a chip that never passes the proof (no timer seen) but plays, the watch runs for the whole game. It costs about
    1 ms a second, and the game may slip one VBL every few seconds.
  - On the testers' chips the proof passes once the chip works: probe 5B read FM TIMER OK at all six checks on a real
    OPL4, and at every check on the user's emulated OPL4. So the watch runs only while the chip is not yet working.
- **Published:** test ROM 37 as the pre-release test-37 (2026-12-10), with its notes, the testers' page and the openMSX
  script. The pages of test-36, probe-5b and probe-4 point to it.

## Test ROM 37 on a real turbo R with a real OPL4 (2026-12-11, a tester's video through the user)
The report (through the user): the problem persists, nothing changed. The video (210.8 s, a phone at the TV, with its
sound) is in build/archive/t37real/ with the spectrograms and the scripts. It is one session from a power-on: the flash
cartridge's menu (0-4 s), the attract, START at about 64 s, the story, map 1's street from 83 s, RoboCop's death at about
108 s, ED-209 from about 116 s, its end at about 165 s, the stage clear's jingle (169.6-175 s), then the front again
(BEST PLAYERS at 177 s, PRIME DIRECTIVES, the story's pictures, the title).

Shown (the video's frames and sound against openMSX: test ROM 37 from a power-on, FS-A1GT + gfx9000 + moonsound, START
at 60 s; in the attract the video = openMSX + 6.44 s):
- **The HUD's black box after "37" is blank:** the boot found the OPL4 at its first attempt, the timer proof passed,
  the wave RAM's signature read back right, and no later snd_init changed that.
- **No OPL4 sound at all from the power-on to about 108 s.**
  - The attract: no tune (the floor at -79 dB where openMSX's music sits near -57 dB), and none of its voices ($41,
    $4A, $46 at their aligned times: the room's floor in the spectrogram).
  - The story's tune and voices: absent.
  - The street's tune: absent from 86 to 107 s. The cross-correlation with openMSX's street tune at its lag is about 0;
    a synthetic test finds the tune at 0.25-0.55.
  - The SCC's effects play at their times.
- **At RoboCop's death the OPL4 comes back.**
  - His cry ($3E, slot 3) is heard at 108.1-108.85 s: the session's first OPL4 sound.
  - The street tune is heard from 108.9 s at the latest. The high band, where the cry has nothing, shows its lines from
    108.85-108.9 s; before 108.7 s the street's noise masks that band.
  - The tune comes back at the phase it had from its start at 83.5 s: it ran unheard.
- **From there everything plays:** the street tune till its fade (about 116 s); ED-209's tune (its 10.96 s loop
  found); ED-209's voices ($44, $45, $4E, $43, $4C); the jingle.
- **After the stage's end, silent again.**
  - The front's BEST PLAYERS page plays only its typing (the SCC).
  - No attract tune.
  - No "ROBOCOP" voice at the title. openMSX has it 3.6 s before the logo's shine; the video has the shine at 208.3 s and
    nothing before it.
- **A coincidence in time.**
  - The street tune ($33: an intro of 1402 ticks of 17.52 ms, then its loop) enters its loop part at 108.08 s, within
    0.05 s of the cry.
  - Its tick 1401 rewrites the voices of channels 1-2 only (22 writes); its tick 0 wrote 8 channels (88 writes).
  - The attract's tune ($31, an intro of 6 ticks) and ED-209's ($38, 5) write all their voices at tick 0 and none at
    their loops.
- **openMSX, the death forced at 90 s (r_next 6):**
  - The OPL4 gets only the cry's seven wave writes (53h FFh, 6Bh 00h, 3Bh E3h, 23h 65h, 0Bh 80h, 53h 05h, 6Bh 80h) and
    its key-off 0.785 s later (53h FFh, 6Bh 00h). These are the same kind as the attract's phrases on slot 3.
  - sd_life's $30 goes to the SCC.
  - With random main RAM (seed 1), openMSX plays normally.

Inferred (not shown):
- **The chip answers and still sounds nothing.** It gives its ID, its timer and its RAM's bytes back. So the fault
  comes after the detection: in the state our start-up leaves, or in how the chip takes the play's writes. PW1's
  hardening, for a chip that does not answer, does not reach it.
- **Every snd_init seen in this session left the OPL4 silent:** the boot's, START's, and after the stage's end
  fx_restart's and x_front's. The silence ended at the death, or at the street tune's loop part, which coincides.
- **The chip's state before snd_init matters.** After a reset, a start-up works (probe 5B). Silent here: after a
  power-on, and after playing.
- **Ruled out:**
  - a warm-up (it went silent again after the stage's end);
  - the CHA/CHB bits (set in both banks);
  - only the louder tunes being heard (the tunes' levels are alike);
  - random main RAM (openMSX, seed 1).
- **Not known:** what snd_init leaves that a death could undo. In openMSX the death writes nothing special.
- **Not monitored by test ROM 37:**
  - op_fix: one BUSY deadline passed stops the polling till the next snd_init;
  - the status's bits during play;
  - whether the chip keeps the play's writes (the wave part's registers read back: the manual, p. 8, "PCM and MIX
    register can be read");
  - F8h, F9h and 02h during play.
- **Open, for the user's decision:** a test build whose black box watches the chip during play and shows it on the
  HUD, with a recovery when the chip stops taking writes.

## MN1 (2026-12-11): test ROM 38, the OPL4 monitor on the turbo R's own screen
The user's idea (2026-12-11): show the measurements on the turbo R's own video output, not on the V9990's HUD. The V9958
keeps the boot's TEXT1 screen and nothing else writes it after the boot (tests/test_v9quiet.py), so its rows 2-24 hold
the monitor: msx/opl4/pwmon.asm in FAR16, assembled only in the V9990 edition's test builds (V9K and V9_TESTID nonzero);
msx/v9k/v9boot.asm writes its labels at power-on.
- **What it shows:**
  - CHIP: 02h, F8h, F9h and the status read back; the write test (slot 23's 37h, a slot never keyed on: the value
    written, the value read back); op_fix.
  - PLAY: opl_on, op_tune, op_on, op_fade; op_fdt, op_lvl, the black box (pw_bk), the boot's attempts (pw_boot).
  - KEY and TL: channels 0-8's B0h value and carrier TL as the player wrote them (the FM part cannot be read back).
  - POS: channel 0's stream position and op_acc.
  - S0-S3: the OKI slots' registers read back (TN, FN, OC, TL; KY, LF, AR, DL; RR, AM) and ok_cnt.
  - The log, nine lines (the newest marked ">", wrapping), each with the RTC's time:
    - INIT: each snd_init's detection (the outcome, PD_N, PD_K, op_fix, pw_bk, pw_wt, the count since power-on);
    - LOAD: x_ok_load's end (opl_on, pw_bk, op_fix, then 02h, F8h, F9h read back);
    - TUNE: a request in mus_q (it, op_tune, op_on, op_fade);
    - PHRS: a phrase's start (the slot; its TN, TL, KY, AR, DL, RR once LD clears; the status);
    - FIX!: op_fix set (the status);
    - WRIT: the write test failed (written, read, the status);
    - REGS: 02h, F8h or F9h off their values (the three, opl_on).
- **Its writes to the OPL4:** slot 23's 37h only. No timer proof: its 235 us with the interrupts off would delay the
  V9990's bands. Each V9958 access sequence runs with the interrupts off, at most 7 accesses (56 us).
- **Its RAM:** six bytes of release 1.0.0's music player, unused with an OPL (SNDR+7 to +10, +12, +13). The log's next
  line and the start-ups' count are in the V9958's VRAM (0700h, 0701h).
- **Repairs nothing:** no recovery and no op_fix change, so the fault shows as in test ROM 37.

Shown (openMSX, FS-A1GT + gfx9000 + moonsound):
- **The screen** (tools/v9k/mn1/mnrun.tcl, mntxt.py), from a power-on, no key for 60 s, START at 60 s, RoboCop's death
  forced at 90 s; seed 7 and none:
  - INIT at the boot (02 01 00 00 80 00 01), LOAD 2 s later (16 80 00 30 36 00);
  - the attract's TUNE 05 and its phrases on slot 3 (AR F0: the header loaded);
  - after START, two INIT and LOAD pairs in one second (counts 2 and 3: two snd_inits), TUNE 01, the street's
    phrases on slot 0;
  - the death's cry: PHRS 03 80;
  - CHIP 30 36 00 00 throughout; the write test's values equal; FX 00.
- **FZ2's walk against test ROM 37** (200 s, seed 41; pw1_work's harness):
  - the requests, effects and tunes (603), the driver's takes (21) and the wavetable's commands (508) are equal in
    order;
  - the FM streams are equal but where the pace moved a tune's segment boundary (124 registers a prefix, 4 other; test
    ROMs 36 and 37 had 10 other);
  - ioch: the same;
  - paltime: 639 writes in the drawn area against 633, all the known start-up fault BPD_DE+356 at 7.43 s; the bands
    at most 2 lines late in both (434 bursts 2 lines late against 407).
- **The pace:** each 1595-tick play takes 0.44-0.46 % longer than test ROM 37's (+0.29 s).
- **The cost** (tools/v9k/mn1/mncost.tcl: opl_tick's FAR16 call to its return, interrupts meanwhile included). The
  code runs from the cartridge's ROM, where the R800 is slow.
  - First build (a phrase's check every tick, a field every 4 ticks): 131 us a tick (median), 1.4-2.0 % of the
    R800, the pace 0.6 % slower.
  - Final build (the check only while a phrase plays or just ended, a field every 8 ticks: all of them in 3.6 s):
    62 us, 0.8-1.2 %.
- make test passes (190 tests, 18 skipped), from the fresh clone too.

Inferred (not shown):
- The monitor's reads go through the same BUSY polling and waits as the game's own; on a real chip they could still
  change its timing a little.
- A V9990 board that shows both pictures on one output (a Video9000 type) may hide the monitor; the testers' page asks
  for the turbo R's own connector.

**Test ROM 38:** 5aa6436fa19323a7e84f690244d23b5ed10182eab0ecfcb77bd79f2594fe2aa3 (branch mn1 at b25b877, make rom
TAG=38 from a fresh clone, the same as the work clone's; make test), with its notes, the testers' page (how to see
and film the monitor) and the openMSX script (robocop_monitor, robocop_game), from tools/v9k/mn1/mknotes38.py over
test ROM 37's as sent, in build/msx; the runs' summaries in build/archive/mn1. Sent to the user, not published.
- **Published:** test ROM 38 as the pre-release test-38 (2026-12-11, the user's order), with its notes, the
  testers' page and the openMSX script. The pages of test-37 and test-36 point to it; probe-5b's and probe-4's say
  they are not needed for it.

## Test ROM 38 on a real turbo R with a real OPL4 (2026-12-11, a tester's video through the user)

The video (5:00; build/archive/t38real with its pictures and scripts): the monitor on the turbo R's own screen, filmed
on a TV, the room's sound; the game's picture not filmed. The user: the sound stopped after RoboCop's death, at 4:14.

Shown (the monitor read frame by frame; the room's sound measured: tools in t38real/tools, floor.txt):
- **Three games** by the monitor's clock: game 1 from 19:23:06 to map 1's end (MQ_STOP at 19:24:46), the front,
  game 2 from 19:25:49 to its game over (19:27:01-03), the front, game 3 from 19:27:26. The video's 4:10.5 is
  19:27:02 (the cry, below).
- **Every start-up** in the video (INIT 06 to 0F): the OPL4 at the first attempt, no failure, the proof passed
  (pw_wt 0), op_fix 0, the black box 80; every LOAD 42 80 00 30 36 00 (the phrases kept, the signature right).
- **In every frame read** (19:22:52 to 19:27:50): CHIP 30 36 00 00, the write test's two values equal, FX 00; no
  FIX!, WRIT or REGS line.
- **The sound worked** from the video's start (the story's tune 3 at 0:01-0:11: its notes in the spectrogram)
  through game 1, the front (tune 5 by 2:12, the "ROBOCOP" voice at 2:19) and game 2.
- **The game over:** the fade (TUNE FE at 19:27:01), the cry ($3E, PHRS 03 80 at 19:27:02, heard at 4:10.5), the
  fade's end and the continue's tune (TUNE 04 at 19:27:03). From 4:11.0 the room's floor (the phone's gate, about
  -81 dB): no OPL4 sound till 4:36.
- **Within the silence:**
  - two start-ups as above (INIT 0C and 0D, 19:27:09-10);
  - TUNE 05, then at once TUNE 03 (the story: heard at 0:01-0:11, now at the floor);
  - the player playing: at 19:27:06 tune 4, keys on in 8 channels, carrier TLs 03h-17h, fade 0, level 0A; at
    19:27:13 tune 3, keys on, its position moving;
  - short sounds: the story's typing clicks and two upward sweeps (4:13, 4:33).
- **The end of the silence:** MQ_STOP at 19:27:20, two start-ups (0E, 0F at 19:27:22-23), TUNE 01 at 19:27:26, the
  street's phrases from 19:27:27 ($48, then $3F with them at 19:27:29). The sound is back from 4:37: the floor at -38 to
  -59 dB as in game 1, and game 3's first 10 s match game 1's at 256.9 s (the start-ups are 257 s apart).
- **The phrases' TN** (their TL as build/conv/oki_tab.txt): 80 $3E, 81 $3F, 83 $41, 85 $43, 87 $45, 88 $46, 8A $48,
  8B $49, 8C $4A, 8E $4C.

Inferred (not shown):
- The short sounds within the silence are the SCC's and the PSG's (their shapes); the OPL4's sound was cut, theirs
  was not.
- During the silence the chip took every access, kept every register that can be read right, and passed two complete
  start-ups (every register of both parts written again); the silence went on. So it is not the chip's state as the
  program sets it: not a lost write, a stuck BUSY, a lost wave RAM, the mix registers or the player.
- What no program can read is left: the FM's sound as it leaves the synthesis, and everything after the chip (its DAC,
  the cartridge's output, the room's audio chain).
- The pattern is that of an auto-mute or a noise gate. The sound was cut at a moment of near silence (the fade's
  end) and came back with loud voices (test ROM 37: the cry; test ROM 38: the street's start). In test ROM 37 the
  OPL4 was silent from the power-on until the cry.
- Not proven: the tester's set-up is unknown (the OPL4 cartridge's model, how its sound reaches the speakers).
- Asked through the user: the cartridge and its audio path. One check settles it: headphones at the cartridge's own
  jack while the speakers are silent.

## Test ROM 38's video against probe 5B's and test ROM 37's: what brings the OPL4 back (2026-12-11, the main thread)
The user's answers to the questions above: the cartridge is a Tecnobytes OPL4 (its audio path not known); the tester plays
other OPL4 games on the same machine (two were named) and none goes silent, so the fault is in this port. Measured from
the archived videos (build/archive/t38real, build/archive/pr5b; 20 ms and 50 ms frames of the phone's sound).
Shown:
- **The balance on the real chip equals openMSX's.** Probe 5B's step 4 (the street tune, a punch each second, the FM's
  mix at 36h, 24h, 1Bh): the punch's peak (the highest 50 ms frame) over the music's median between the punches, in dB.
  | F8h | openMSX, full band | real chip, full band | openMSX, 400-2500 Hz | real chip, 400-2500 Hz |
  |---|---|---|---|---|
  | 36h | 24.3 | 23.5 | 18.2 | 19.4 |
  | 24h | 17.9 | 17.2 | 12.2 | 12.9 |
  | 1Bh | 13.7 | 13.0 | 7.5 | 9.0 |
  - So the music is not quieter on the real chip than in openMSX or the arcade (S1d): within 1.5 dB.
- **Test ROM 38, the silence's end.** Game 3's street tune started about 4:33.7 (game 1's onset at 0:16.76 plus the
  start-ups' lag, 256.9 s) and was not heard until 4:37.04. There the level jumps from the room's floor (about -80 dB)
  to -18.6 dB, the same frame level as game 1's event at 0:20.00; the monitor logs PHRS $3F (slot 2, TL 0.8 dB) at
  19:27:29, at that moment. The tune is heard from that frame on. A $48 (slot 0, TL 3.8 dB) logged at 19:27:27 falls on
  an event at 4:35.62 that peaks at -39.4 dB and drops back to the floor; nothing else comes back then.
- **Test ROM 38, during the silence** (the frame at 19:27:13): CHIP 30 36 00 00, the write test 72/72, FX 00; PLAY 42 02
  01 00, LV 0A, BX 80; KEY and TL of a tune playing; the four slots keyed off (their registers 0 after the INIT, the
  tone numbers kept). Two snd_inits fell in the silence (0C/0D at 19:27:09-10, 0E/0F at 19:27:22-23), each writing every
  register of both parts; it went on through both.
- **Test ROM 37** (its section above): the attract's voices $41 and $4A (TL 7.5 dB) and $46 (TL 3.8 dB), slot 3, did not
  bring the sound back; the cry $3E (TL 0.8 dB), slot 3, did.
- **What brought it back, both videos:** a phrase at TL 0.8 dB ($3E on slot 3, $3F on slot 2), never the music, never a
  phrase at TL 3.8 dB or more.
- **Not every silence ends the sound.** In test ROM 38's first game, tunes started after 1.1-3 s of silence (0:15.68,
  2:05.68, 2:58.30) and were heard from their first notes.
- **The loop and the end of our phrases** follow the manual (p. 27: the end = the samples less one, inverted) and a
  report from a real machine (msx.org, 2014: the loop at the length less one, or the real chip reads past the end): our
  loop is the length less one, on a zero.
Inferred (not shown):
- **The chip keeps playing through the silence.** The registers that can be read back stay right, the music player's
  state moves as in a normal play, and two complete start-ups do not end it. So the cut is after the chip's digital
  output, on the OPL4's own audio path (the SCC's effects were heard meanwhile in both videos).
- **The cut is level-dependent.** It reopens only with the port's loudest voices, which reach the PCM's full scale,
  and stays open with the music once open. The music sits 16.5 dB under the chip's own level (S1d: the FM's mix at
  -18 dB against the reset's -9 dB, the carriers 7.5 dB lower), so on its own it never reopens it. Other OPL4 games play
  their FM at the usual level (not measured here).
- **Not the cause:** a voice left sounding (the slots read keyed off, and the sound came back on a different slot from
  the one that played before the silence); a register left wrong (two start-ups); the phrases' loop (above); the mix
  registers (read back right).
- **The test:** the music at the chip's own level (LV1). If the OPL4 then never goes silent, the balance against the
  voices is the user's decision (the voices cannot go over full scale).

## LV1 (2026-12-11): test ROM 39, the OPL4's music at the chip's own level
- **The change:** msx/equ.inc OPL_BAL 0 (1: the arcade's balance, S1d). x_ok_load's F8h becomes OPL_MIX (1Bh, the FM at
  -9 dB, the chip's reset value; 36h with OPL_BAL 1), and so do pwdet.asm's redo and the monitor's REGS check. OP_LVL
  becomes 10 x OPL_BAL: the carriers keep the arcade's TL. The voices stay as they were (F9h 0 dB, oki_tab's TLs). The
  music is 16.5 dB louder; against the voices that is 16.5 dB off the arcade's balance.
Shown (openMSX, FS-A1GT + gfx9000 + moonsound, from a power-on, seed 7: no key for 60 s, START, RoboCop's death forced
at 90 s; the same run with test ROM 38; tools: SP lv1/lvrun.tcl, t39tools/segcmp.py):
- **The levels** (the median of 50 ms frames, test ROM 39 against 38): the attract's tune +16.5 dB, its second part
  +17.0, the story's tune +17.1, the street's tune +17.1, after the death +16.6 and +17.1. No sample clips in openMSX's
  output (the highest peak -8.6 dBFS).
- **The monitor:** CHIP 30 1B 00 00, the write test equal, FX 00; LV 00; no REGS or FIX! line; INIT and LOAD at each
  snd_init, the death's PHRS 03 80.
- **make test:** 190 tests, OK (18 skipped), in the work clone and in the fresh clone.
Inferred (not shown):
- openMSX mixes the MoonSound's FM and wave parts as separate sound devices, so its output cannot show the chip's own
  sum clipping. Scaled by the voices' full scale (the cry's peak), the music's highest peaks now come near the chip's
  full scale, so a loud voice over loud music may clip on the real chip. The testers' page asks about it.
**Test ROM 39:** 466d3ba64f7a2e38caabf068d52920ccbafe1ba642e56faddf6ac7b426697011 (branch lv1 at 5b61fa8, make rom TAG=39;
a fresh clone builds the same; make test), with its notes, the testers' page and the openMSX script from
tools/v9k/lv1/mknotes39.py over test ROM 38's as sent (no barred word, no long line), in build/msx. Sent to the user,
not published.
- **Published:** test ROM 39 as the pre-release test-39 (2026-12-11, the user's order), with its notes, the
  testers' page and the openMSX script. The pages of test-38, test-37 and test-36 point to it; probe-5b's and
  probe-4's say they are not needed for it.

## Test ROM 39 on a real turbo R with an OPL4 (2026-12-12, the user's report)
- **V (the user, from the tester's machine):** "o problema foi sanado": the OPL4's sound no longer goes silent. The levels
  are higher than the arcade's: the music against the voices and the effects.
- **The user's decision (2026-12-12):** keep test ROM 39's levels (OPL_BAL 0) and go on with the port.
- **The user's question (2026-12-12): could the voices and the effects come up to the music instead, for the arcade's
  balance?** Not by levels:
  - each OKI phrase is stored with its peak at full scale (tools/opl4/okiwave.py), the loudest at TL 0-0.8 dB, and the
    PCM mix F9h is at 0 dB, its most;
  - the shots play at the SCC's full (tools/msxsfx.py).
  Only a lower music would give back the arcade's balance, and the low music is what test ROM 39 removed. The manual
  (printed p. 21, PDF p. 24; p. 12, PDF p. 15): after a reset F8h is -9 dB and F9h 0 dB "to balance the FM sound and PCM
  volume", so test ROM 39's mix is the chip's own default. Offered to the user: the voices compressed (louder without
  passing full scale; their timbre changes a little), previews first.
- **Corrected (2026-12-12, the user's question on the window's sound):** "not by levels" holds only for the loudest
  sounds. The other effects play under the SCC's full (the shutter $30 at volume 3 of 15, eleven effects at 2), and the
  quieter phrases' TL goes up to 7.5 dB ($41, $4A): those can come up. FX1, below.

## FX1: with an OPL4 the effects and the OKI's phrases up by the music's rise (test ROM 40, 2026-12-12)
- **The user (2026-12-12):** "com relacao aos efeitos, por que nao podemos subir mais? por exemplo o efeito de janela se
  abrindo no inicio mal da para escutar agora depois desse ajuste", then "as vozes do robocop e do ed-209 tambem sobem?"
- **The change**, only with an OPL4 (opl_on's bits 1-0 = 2; bits 6-2 hold its wave RAM, so the test masks them).
  msx/equ.inc OPL_UP = 22 x (1 - OPL_BAL) steps of 0.75 dB, 16.5 dB: the music's rise in test ROM 39.
  - **An effect's SCC volume** goes through msx/sound.asm fx_up (x 10^(16.5/20), 15 at most) at pq_take, the only
    writer of PS_VOL. 1 becomes 7 ($28), 2 becomes 13 (eleven effects), 3 to 6 become 15 (nine: $11, $12, $13, $14,
    $16, $20, $24, $2F, $30). The shutter $30 rises 3 → 15, +14.0 dB. His shots ($04, $07, $09, $18) were at 15.
  - **An OKI phrase's TL** is lowered by OPL_UP, floored at 0 (msx/opl4/oki.asm okc1), so every phrase plays at TL 0.
    The rises: $41 and $4A 7.5 dB; $43 4.5; $42, $46 and $48 3.8; $45 and $49 3.0; $3E, $3F and $47 0.8. The others
    were at 0.
  - **Without an OPL4** (none, or an OPL3's FM only) nothing changes.
- **Inference:** where they are not capped, the effects come back to test ROM 38's balance against the music. The capped
  ones come back less, and the phrases at most 7.5 dB, so they stay under the arcade's balance against the music: one
  SCC voice at full and TL 0 are the ceilings. Among the effects the quieter come close to the loudest: the enemies'
  shots $0A, $0F and $10 at 13, against his at 15.
- **Verified (2026-12-12):** make rom TAG=40 and make test (190 OK, 18 skipped) on branch fx1 and in a fresh clone of it,
  the same ROM, SHA-256 870c9259effc40883722e3c82b688cd96c17a63ef159aab2d1cd0baa587a75fe; sent to the user with its
  notes (tools/v9k/fx1/mknotes40.py over test ROM 39's as sent). pq_take's B and C (now the volume's index) are dead
  after it: its one way in is pcm_req's tail from x_pcm_vbl's queue loop, which reloads them; SCCFX_ON is 0 in this
  edition, so every SCC effect's volume goes through PS_VOL.
- **Verified in openMSX (2026-12-12; tools/v9k/fx1 fxrun.tcl, fxcmp.py, fxenv.py; build/archive/fx1):** four runs from
  a power-on (FS-A1GT + gfx9000, seed 7, START at 60 s, a death at 90 s, 121 s), test ROMs 40 and 39 each with and
  without the MoonSound, logging every PS_VOL and PS_CMD write, every OPL4 TL write (7Eh = 50h-67h, its value at 7Fh)
  and every tune.
  - **With the MoonSound:** the same 98 effect starts in the same order, each test ROM 40 volume fx_up of test ROM 39's.
    The window's $30 at the round's start is 15 against 3, and the sound's 0.6 s after it 58.5 dB against 44.6 (no
    other sound then): +13.9 dB. The seven phrase starts write 01h (TL 0) against 05h, 15h and 29h. The start-up's 00h
    clears and every other OPL4 write come at the same times, within the log's 0.1 ms.
  - **Without it:** the same 106 effect starts, volumes and tunes, within 0.1 ms. The 50 ms loudness envelopes agree to
    0.01 dB on average and 0.2 dB at the 99th percentile; the sound is offset by at most one sample (23 us). FX1's opl_on
    test adds a few cycles, so the PCM's samples move by that much: not audible.
- **Reviewed against the manual (2026-12-12):**
  - **The value:** register 50h-67h holds TL in D7-D1 (24, 12, 6, 3, 1.5, 0.75 and 0.375 dB) and LD in D0, "1" setting
    the level at once (printed p. 21, PDF p. 24). So 01h is 0 dB with level direct, and test ROM 39's 29h was 7.5 dB.
    The OPL4 reference ROM writes 01h, 41h and 61h there for its sounds (OR1: build/archive/or1/or1.md), so it plays
    at TL 0 too.
  - **Only the value changed:** the order and the waits of the writes are as before (okc1).
  - **Unknown:** neither the manual nor the datasheet says what the chip's digital mix does past full scale. The
    datasheet gives the output as 16-bit two's complement, not whether it saturates or wraps. Phrases at TL 0 or
    0.8 dB could already sound together before (his punch $3F with $4B or $4C). With FX1, a punch with a thug's cry
    ($48 at 3.8 dB before) is up to 3.8 dB louder.
  - **Testers' check:** whether any sound comes out distorted or too loud. The notes ask it.

## CR1 (2026-12-12): map 1's crowd against the arcade measured; RoboCop's room built and verified, no gain; no test ROM 41

Branch cr1 (clone SP/v9k/cr1, from d070f25; not pushed): the tools and this section, with test ROM 39's code. Branch
cr1-robo (cr1 and one commit): the experiment below, not adopted. Runs: SP/v9k/cr1_runs. Tools: tools/v9k/cr1
(cr1_go.tcl: K4m's courses with each gate evaluation's parts logged, the lab's chain with a 15-course sweep; cr1_ana.py:
the window's counts against MAME and the holds' parts; cr1_post.sh: K4m's numbers a run). Report: build/archive/cr1/cr1.md.

### Test ROM 39's code against the arcade
- **V:** `make rom TAG=39` gives 466d3ba6 (test ROM 39 as sent); the untagged build is another ROM (the tag moves code).
  The tagged lab (TAG=93 CHEAT=1 INVULN=1) no longer fits (main code 16385 bytes); the untagged lab (tools/labrom.sh
  with CHEAT=1 INVULN=1) builds.
- **V, entries** (L1's keys in MAME 0.289, round 1, energy kept; the two courses part at tick 714): records spawned by
  both 30; later than the arcade (records, ticks summed, longest): before the cross street 13, 3192, 500; the cross
  street 6, 1076, 419; after it 1, 24, 24. Spawned by the arcade before tick 714 and not let out in that pass: records
  23, 24, 27, 28, 32, 33, 35 (besides record 0, a prop, and 12, the lamp).
- **V, on the window** (types 01, 02, 03, 05, 1D, 2B; the arcade's on its 256 columns, ours in the pictures; ticks
  1-713): before the cross street the arcade 3.76, the port 2.01 (fewer in 60 % of the ticks); the cross street 6.33
  and 5.00 (67 %); after it (53 ticks) 8.60 and 8.06 (30 %); all 5.43 and 3.99 (61 %).
- **V, never came:** PG 9, PS 9 (8 street records at cameras 1101-1475, 1 field record), L1 16 (8 at each of the two
  rounds' ends in its 300 s), SP 0: the street's backlog at the camera's end, refused for good (g_cert) while ED-209's
  room is kept.
- **V, the holds** (PG; each refused evaluation's first line at its limit): the street's queue 1476; that line's
  prediction 12.2 = the head 2.8 + the last picture 5.4 - its enemies 2.6 + the live rooms 6.2 + the motorcycle ahead
  0.4, against the limit 11 (margin 6); the most shown there after it 7.5 (surplus 2.0, from -3 to 10); lines 168-175
  623 times, 136-143 323, 152-159 248, 120-127 128. Up high 155 at 14 (lines 24-31, surplus 2.9). The field 1165 at 15
  on lines 0-7 (the HUD's top group 7 + three gunmen's rooms 6 + the head 2; surplus 4.3, at least 3).
- **V, what the margin covers** (k4m_sweep.py on PG, PS, SP, L1): 90 decisions with a later picture over the
  prediction, by 6 at most (RoboCop 3-5, props scrolling in, bullets, his shots), none on a line near 16. On an
  untagged build's PG log, margin 3 would have let 448 of the street's 1634 refusal ticks through, margin 2 all of up
  high's.
- **V, pace:** TM2F's walk 29.85 pictures a second at 32-46 s (intervals 33.5 / 4.6 / 58.8 ms), 23.16 at 60-72 s (a
  new life's pause in it); PG's fight 26.76 (37.4 / 9.9 / 99.9). Lines over 16: 0 (most 14). ED-209 63 ticks after the
  camera's end, its entrance waited 0. In the lab the rounds end at 143.3 and 240.1 s.

### The experiment (branch cr1-robo; built as ff7e4dcb with V9_TESTID 41, never sent)
- **Code:** RoboCop's room counted in place of his last picture's entries (msx/v9k/v9gate.asm g_robo: the last object
  before g_ebs with 3 entries at least; V9_ENVT's 3Fh from tools/v9k/mkv9game.py RTY, his poses' most a line: 1 at dy
  -127..-112, 3 at -111..-49, 4 at -48..-33, 5 at -32..-22, 3 at -21..-14, 2 at -13..9), at his y and, while he is
  above it, at the ground's line; G_MARGIN_W 6 -> 3; ED-209's static test kept at 6 (G_MARGIN_E). The renderer has no
  byte left for a mark of his first entry (6 bytes reached OVL0).
- **V:** without G_MARGIN_E (the first build) the street's heads were no longer refused for good in ED-209's fight,
  which ran at 20.88 pictures a second; with it at 26.34.
- **V, safe:** 0 pictures over 16 in PG, PS, SP (most 14), L1-L3 (most 15, 14, 14) and the 15 sweep courses (most 14;
  keys varied from 45.5, 150.0 and 246.5 s, each group through a whole street: its cross street, the motorcycle,
  ED-209's arrival); the first build likewise in the same 21 runs (L3 most 16). (c) leaves 0. Decisions over their
  prediction: PG, PS and SP 22, by 4 at most (test ROM 39 on PG, PS, SP and L1: 90, by 6).
- **V, no gain:** holds PG 43 / 2403 ticks (test ROM 39: 35 / 2124); never came PG 9, PS 9 (9, 9), L1-L3 17 each (9 and
  8 at the two rounds' ends; the first build 18), the sweep's courses 9 at each round's end they reach; ED-209 as in
  test ROM 39. In the lab the rounds end later (150.5 and 253.7 s).
- **V, cost:** TM2F's walk 29.49 at 32-46 s (-1.2 %); PG's fight 26.34 (-1.6 %); the gate (k4l_prof, ms a picture)
  6.31 -> 7.57 at 32-46 s, 7.75 -> 8.57 at 60-72 s, 7.74 -> 8.36 at 74-86 s. make test: OK.
- **Not run on it:** MAME's entries and the window's means (the lab's keys changed with the build), v9check, paltime's
  count, the idle run, the OPL4.
- **I:** RoboCop's own room (3-5 a line over his body) takes about what the margin's cut frees, so the heads are
  refused about as often. The binding rooms are the walkers' (4 a line on their feet's band, kept for one lying or
  dying). More entries with none vanishing need smaller proven rooms (what a walker can still show from its state; the
  gunmen's rooms on the HUD's lines, surplus at least 3), or the user's decision on the street's backlog at its end.
- **V (the main thread, 2026-12-12, after the user asked why three thugs show at the round's start): street walkers at
  once on the window.** From CR1's runs of test ROM 39 (k4m_pics.txt, the types $01, $1D and $2B in each picture after
  the round's opening):
  - PG: 1 in 40 % of the pictures, 2 in 42 %, 3 in 16 %, 4 in 11 pictures;
  - L1: 1 in 58 %, 2 in 22 %, 3 in 19 %, 4 in 44 pictures.

  The opening's first group is three $2B at once (K4i: the heads come with nothing on the window yet). So cr1.md's
  inference "at most two walkers fit the street's band" does not describe the picture. The hold is the gate's worst case:
  every walker counted as if lying 4 a line, plus the margin, on the head's lines.

## CR2 (2026-12-12): map 1's street backlog; the user's way (A) in test ROM 41 (e37b5574)

Report: build/archive/cr2/cr2.md. Branch cr2 from main 376bb39.
- **Verified, the arcade:** player_camera ($18772) follows RoboCop unless cam_lock ($FF8FA9) bits stop it (task_06
  $4170: the map's edges and script locks; task_03 $2CF6: lock_grids by the camera's place); t02_map1 ($952A) locks all
  at camera $600 and spawns ED-209; nothing there reads the enemies: the camera never stops for enemies on round 1.
- **Verified, test ROM 40:** 13 records a round never come in L1 (8 queued and 7 apart at the camera's end, tick 829),
  14 in PG and PS; CR1's k4i_log counted only those still queued (8-9). At ED-209's gone 23, 24, 27, 28 came in.
- **Verified, the ways (lab options CR2W 1-3, CR2N, CR2T, CR2V; over 16 0 in every run, the sweeps included):** (A)
  ED-209 waits: ends only when the walkers behind RoboCop die (the lab's walk leaves two throwers, $1D 35 and 44,
  alive: 46 and 47 wait for good, the prediction 14-15 on line 172 against 7-11 shown). (B) after ED-209: the same
  stall before the clear. (C) the scroll waits: capped at 90 ticks no gain; uncapped every street record came, the
  scroll held up to 9-10 s at a time (RoboCop at the right edge), the clear 42.7-58.0 s later. The first (A) and (C)
  builds' g_edon refused every street head from the round's start (CY left set at ED_PH 0): fixed before the runs.
- **The user:** way (A); later, no enemy at or after ED-209's death.
- **Test ROM 41 (CR2W 1, tools/mkrom.py's default; CR2W 0 = test ROM 40 byte-equal):** msx/ed209.asm et_wait decides
  the hold once a round at the street's end (on when the street's queue or the apart list holds a record: G_CR2) and
  holds ED-209's arrival until both are empty and no street walker is on the window (v9g_blog); g_edon keeps its room
  only from ED_PH 1; msx/v9k/v9gate.asm v9g_gate lets no queue's head in on map 1 from ED-209's energy 0 (ex_hp,
  tc_slot+15) through ED_PH 3-4. make rom TAG=41 e37b5574e0cf1cf0a07dfcd3044b46bf2582e4a30647c0810a3b9d37d1e0550d,
  make test 190 OK (18 skipped).
- **Verified, test ROM 41's runs:** with a player that shoots on both sides (KRL lab 5 rounds, KRG GT + MoonSound and
  KRT GT, energy kept, 3 rounds each) never came only 48 a round; ED-209's fight 249-536 ticks after the camera's end
  (about 8.5-18 s; the arcade 63); TIME 2:13-2:26 at its arrival, 0:00 stays (no death from it); entries from ED-209's
  death 0 in all 10 cleared rounds; the round's end 6-16 s later. The lab's walk (L1-L3) and the product's walk with
  energy kept (KRS) stall with the throwers alive. Over 16: 0 everywhere (L1-L3 and the sweep 14, KRL 15, KRG 16).
  paltime as test ROM 40's (lines 0-5, 260-261); v9check as test ROM 40's but one dump inside a new life's shutter
  (tiles); idle 110 s from a power-on: IM 2 throughout. T 29.85 pictures a second at 32-46 s (29.85).
- **Not done:** record 48 (a field gunman, queue 2) still never comes: its head's prediction 15 on line 4 (the HUD's 7,
  its room 2, the live gunmen's 6); a proven smaller room on the HUD's lines (the brief's step 3) is the next step.

## CR3 (2026-12-12): three street walkers at once, the exact worst case and the gate's accounting; the dead in layer A (a study)

Branch cr3 (clone SP/v9k/cr3, from b1d17cf; not pushed): tools/v9k/cr3 and this section; no product code changed. Runs:
SP/v9k/cr3_runs. Report: build/archive/cr3/cr3.md; previews (x3, arcade-derived, not committed): build/archive/cr3/previews.
Inputs: CR1's runs (test ROM 39's code: C_PG, C_PS, C_SP; its lab: A_L1; MAME on L1's keys), MAME's opening on L1's keys,
REA (Ghidra) on maincpu.bin. No openMSX run (CR2 held both lanes).

### The worst case on the walkers' lines
- **V:** map 1's street is one line: world y 479 = window line 187 always (cam_y 256 on a one-page map, camyw = cam_y + 36).
  The walkers' cells make a band, dy -15..+13.
- **V (tools/v9k/cr3/cr3_frames.py, mkv9game's own cells):** the 4 a line on dy -15..0 is the lying frame alone ($2B 8,
  $01 12, $1D 12, the death scripts' last poses; $2B and $01 share it). Living frames 2 a line at most but $01's 6 (3 on
  -37..-34); the dying poses $2B 7 and $01 11 put 3 on -13..0, $1D 11 3 on -31..-16.
- **V, the other contributors' bounds:** RoboCop's room (cr1-robo) 3 on dy -15..-14, 2 on -13..+9, 5 on -32..-22; his
  shots 3 and never below dy -26 (NSHOTS, muzzle -64..-44, +11 crouched); props 0 for the characters (rule (c) takes a
  class-2 object out of a line over 16; back after HY_HOLD 12 pictures with room); the motorcycle 5-6; a gunman fallen on
  the street 2; ED-209 fills its legs' lines; the HUD's bottom group 5 (7 at times) from line 196 (dy +9). Bullets have no
  bound a line in the code (20 in flight).
- **V (MAME, L1's keys, tools/v9k/cr3/cr3_mame.py):** projectiles on one line: the lying band (world 464-479) 3 at most,
  the walkers' body band 6; one shooter's burst 4 on a line. Muzzles from the shooter's y: $01 -48 across, -25 falling 45
  degrees, -10 down, +2 crouched across; $02 +7/+10 falling 45 degrees, +19/+22 down. Map 1's $01 and $02 carry pistols
  and submachine guns (+$1E 1, 2).
- **V:** CR1's pictures with three walkers: at most 14 a line (the opening: three $2B lying, 12, and RoboCop 2).
- **V (from the bounds):** three walkers of the worst mix with RoboCop and his shots: 15 on dy -15..-14, 14 on -13..0, 16
  on -37..-34 and -31..-26: **three are guaranteed while nothing else reaches their lines**; one bullet or spark, the
  motorcycle, an explosion or a fallen gunman there breaks it. Four: 18-19 on the lying band, never with the dead as
  sprites.

### The accounting (for the build after CR2's merge; cr3.md A2)
- In gg_go, `g_lines` and `g_satsub` give way to: the HUD's entries (g_hud), RoboCop's room (cr1-robo's g_robo), his
  shots (3 above his y - 26), every bullet in flight with the lines it will cross (eb_tab; a falling one to the street + 16,
  its spark), each shooter's bullets to come as part of its room (new V9_BULT: a $01 4 or 1 by its gun on dy -56..+9, a
  gunman 2 or 1 from its muzzle down to the street), the explosion now and 3 a line on each crate on the window; props
  nothing ((c)); G_MARGIN_W = G_MARGIN = 0. The opening and ED-209's tests as now.
- **I, cost:** about 40-60 band adds in place of the 128-line walk; +0.5 to +1.5 ms on the gate's 6-8 ms a picture (CR1's
  g_robo alone: +0.6 to +1.3).

### The replay (tools/v9k/cr3/cr3_replay.py on CR1's cr1_parts.txt and k4m_pics.txt)
- **V, L1's first pass (ticks 1-713),** each live $01 at 4 on dy -56..+9, each gunman at 2 below it: 78 of 997 refusals
  come in; 6 heads earlier by 231 ticks (before the cross street 144, the cross street 87); the window's mean at most
  2.01 -> 2.50 before the cross street (MAME 3.76), 5.00 -> 5.24 on it (6.33), all 3.99 -> 4.31 (5.43). It also holds 5
  of the 11 heads margin 6 let in (a burst's worst case did not fit). PG's run: 154 of 2,796, ten $2B by 307 ticks, all
  before the cross street.
- **V:** without the shooters' reserve, 943 of PG's refusals would come in: not safe (a burst puts 4 on a line).
- **Not shown by a replay:** the cascade, the safety (only the built ROM's runs), the bullets' paths, pistol or submachine
  gun per $01, the pace.

### The dead in layer A
- **V (REA):** death_scripts $4FB8: $2B poses 6, 7, 8 for 2, 6, 17 ticks; $01 10, 11, 12 the same; $1D 9-12 for 6, 6, 6,
  17; $02 3, 4, 5 for 11, 17, 17. obj_step6 ($4DAA) holds the first pose while in the air; the last pose sets +$30 2, and
  at its count 8 bit 0 (MXC06's flash bit: drawn every other video frame, 28.7 Hz) for its last 9 ticks.
- **V (MAME):** a $2B or $01: 23 ticks flung up (to y 424) and back, then poses 7 and 8 still at y 479 for 6 and 17 ticks,
  removed 46 ticks after the kill; $1D 56. Bodies lying still at once: 4 at most (9 ticks). The port draws the dead
  steadily (msx/enemies.asm en_death, the user's decision of 2026-11-08).
- **V (tools/v9k/cr3/cr3_colours.py):** in all three scenes' layer-A banks no colour of a lying picture is exact; dE mean
  10.8-15.4, 26-53 % of the pixels over 15, 2-3 hue breaks; the tan skin goes dark brown (the user's rule). Only 2-6
  entries a scene may change (K4c), too few for a body's 13-14 colours.
- **V:** a body covers 16-18 of layer A's patterns (the lying band's two 8-aligned rows); four bodies 72.
- **I:** 2-3 ms of the R800 to draw a body in (K4c's canvas path), 0.05 ms to restore; layer A sits under every sprite,
  so the body stays behind the living and over the street. K4c's canvas crashed at its first scene change (never found).
- **V (rooms):** with the dead in layer A the lying band takes 2-3 a walker: four fit (14 and 16), five do not; the replay
  gains 7 heads by 335 ticks instead of 6 by 231 on L1's first pass.

## CR4 (2026-12-12): map 1's crowd gate by exact reserves before the cross street; test ROM 42 (d4ba8242)

The brief: build CR3's design A2 (exact reserves, margin 0, limit 16 on every queue) for three street thugs at once with
no enemy left out (build/archive/cr4/BRIEF_cr4.md, report cr4.md).

Verified:
- tools/v9k/mkv9game.py `write_cr4_reserves` -> build/v9k/game/v9cls.inc: each character class's most sprites a line
  for the rest of its life (ENVT frames smeared over its proven travel: death hops 55 px, the $01's jump 78 px, falls to
  the street, the motorcycle's jump 45 px; gunmen's bullets and flashes by gun). msx/v9k/v9gate.asm, while camxw < 560
  (G_CR4X): the HUD as drawn plus G_HUDM 2, RoboCop's room (jumps; the crates' zone camxw 640-1472), his shots (weapon
  1's fan), each bullet to the end of its path, every living character's reserve, ED-209's shells, the explosion, the
  motorcycle ahead, the candidate's reserve; margin 0. From camxw 560 on, test ROM 41's gate (margins 6 and 3).
  FAR24 bank 53 2550 -> 4625 bytes.
- The exact gate on the whole street (62a7975): over 16 0 in 27 runs, but the window after the cross street fell to
  1.70 and 1.16 enemies (test ROM 41 2.85, 6.88), ED-209 never came in KRG/KRT and 18 records never came. Kept only
  before the cross street (cb3692d).
- Test ROM 42 against 41, the same courses: over 16 0 in every run (PG, PS, KRG, KRT, T, L1-L3, c1A-c3E, KRL, KRS,
  idle, TW), most a line 14 (41: up to 16). Before the cross street (PG) mean 2.68 enemies (2.11), three walkers in
  73.7 % of the pictures (26.3 %), KRS 78.1 % (26.3 %); cross 2.75 (2.85); after 6.90 (6.88). L1 against MAME: before
  2.13 (2.01; the arcade 3.76), cross 5.00 (5.01; 6.33), after 8.18 (8.14; 8.58).
- KRL: ED-209 418-464 ticks after the camera's end (41: 249-420), TIME 2:16-2:20 at arrival (2:19-2:26); nothing queued
  at ED_PH 1-4, so no entry at or after ED-209's death. Never came: record 48 only, as in test ROM 41.
- Pace (T): 29.79 and 29.33 pictures a second at 32-46 and 60-72 s (41: 29.86, 29.42). paltime and v9check as test ROM
  41's (v9check: no tile fault in a framed dump).
- KRGF/KRTF (product ROM, energy kept on every frame, tools/v9k/cr4/cr4_kr.tcl): 3 rounds cleared each, ED-209 344-535
  ticks after the camera's end (41's KRG/KRT 276-536), TIME 2:15-2:25 at arrival, no entry from its death, 48 only
  never came, over 16 0. Idle 110 s without the MoonSound: IM 2 to the end, as with it.
- KRS after twd in one openMSX session logs no pictures (twd leaves its hooks armed): run it alone, as lane41s.tcl did.

Inferences:
- The exact reserves of every living character at once leave too little room on the window's upper lines once the
  cross street's gunmen up high and the crates' zone are counted; hence the hybrid.
- Record 48 ($02 v2, gun 2, y 359) needs its 2 sprites, 2 for each other living gunman up high, the HUD's top group (7)
  and RoboCop's upward shots (3) on those lines: it fits only with at most one other gunman up high alive.
- KRG/KRT as CR2 ran them (energy restored at each key change) ended by game overs at the street's end, ED-209 never
  coming: a burst of hits within 0.2 s there takes more than RoboCop's 40 points.

Unproven (margins kept there only): G_HUDM 2; the $06/$0E debris' travel; the crates' zone's 320 px lead; the gate
after the cross street.

## CR5 (2026-12-12): ED-209 waits for the field gunman near the street's end; test ROM 43 (d5b97fbf)

Brief: build/archive/cr5/BRIEF_cr5.md; report: build/archive/cr5/cr5.md. Map 1's record 48 ($02 v2, gun 2, y 359,
trigger 1727), the field gunman up high near the street's end, never came in test ROMs 40-42.

Verified facts:
- The hold (msx/ed209.asm et_wait, msx/v9k/v9gate.asm v9g_blog; tools/mkrom.py CR5F 1, 0 = test ROM 42's code: 4
  bytes apart from d4ba8242, the test number's): decided once a round at the camera's end, on if the street's queue,
  those apart or the field slots' queue (queue 2) holds a record. While on, each tick those apart join the street's
  queue as it has room (g_join), then ED_PH 1 waits while the street's queue, the field queue or the apart list holds a
  record or a street walker is on the window. Not waited for: the ledge's queue (empty at every street's end measured),
  the gunmen up high on the window. g_cert/v9g_edin, ED-209's room from ED_PH 1 only and no entry from its energy 0 as
  before. FAR30 8125 -> 8129 bytes, FAR24 4625 -> 4634.
- A bug since test ROM 41, fixed: g_join ran only on a street read with the queue full or between two ticks of one
  picture (v9g_more from tk_more). At the street's end, at one tick a picture, those apart stayed apart for good and
  ED-209 never came: KRTU (GT, the gunmen up high shot) round 2 on test ROM 42 and on test ROM 43 before the fix
  (byte-equal logs), records 41, 43, 44, 46, 47; TIME ran out at 320.0 s and RoboCop lost a life.
- TIME 0:00 kills RoboCop, in the arcade (REA, maincpu $181F2: energy $FFB242 <= 0 or the clock $FF8FB6 = 0 -> $181D0,
  $FFB236 bit 6, state 6) and in the port (msx/shots.asm r_jumpcheck). CR2's "no death at 0:00" was an inference.
- The gunmen up high shot (product ROM, energy on every frame; KRGU GT + MoonSound, KRTU GT, KRLU lab, 600 s): 11
  rounds, 48 came at the camera's end (camxw 1536) 1.9-8.6 s after it, once one of 36, 42, 45 was shot (two others
  alive on the window in 10 of 11: CR4's "at most one other alive" does not hold). ED_PH 1 13.3-20.0 s after the
  camera's end, TIME 2:10-2:21; rounds cleared at TIME 1:13-1:39. Never came 0, over 16 0 (most 14), no entry from
  ED-209's death. KRGU's runs equal test ROM 42's: shot while the backlog still comes, 48 came there too.
- Never shooting up (KRGF, KRG, KRT, KRS): ED-209 never comes; 48 refused while the three gunmen up high stand on the
  window (up to 9605 ticks); TIME 0:00 at 199.9-231.3 s kills RoboCop with no hit, the new life finds the same wait
  (0:00 again at 377.9-394.6 s). KRS: also 46 and 47 queued, refused for room. On test ROM 42, KRG and KRT: ED-209 in
  every round 9.7-16.5 s after the camera's end, 48 never came.
- Over 16 0 in every run: L1-L3 (lab, no up shots: they end with 48 and two street records queued), c1A-c3E, KRLU,
  KRGU, KRTU, KRGF, KRG, KRT, KRS, PG, PS (most 14). PG/PS: game over at the street's end with 48 queued, as 42's.
- Pace (T, cr1_post.sh): 29.86 and 29.37 pictures a second at 32-46 and 60-72 s, as test ROM 42's with the same tool.
  paltime as 42's (faults only on lines 0-5 and 260-261: 47, 48, 47, 48, 48, 12; 20, 48). v9check (TW, 90 dumps):
  tiles 0 in all, store faults in 16, as 42's. Idle 110 s from the power-on: with MoonSound the log byte-equal to
  42's; without it IM 2 to the end, SP CFBD-CFC1.
- CR4's review (build/archive/cr4/cr4_review.json), its verified findings: from camxw ~446 to 559 the exact path
  refuses every $2B head even on an empty window (the motorcycle's lookahead 6, RoboCop's room 5 and his shots 4 make
  15 on world lines 447-454, a head's 2 make 17), so the heads wait for test ROM 41's gate at 560. The motorcycle is
  counted only once it is among the spawner's next 4 records (from about camxw 446): thugs that came in before carry no
  room for it, as in test ROM 41's gate; no run showed more than 11 on its lines. Units: G_CR4X compares camxw with
  560 (cam_x 304), not cr1_ana.py's "before the cross street" (cam_x < 560, camxw < 816): CR4's 2.68 enemies "before"
  (cr4_win.py) is camxw < 560, its 2.13 against the arcade's 3.76 (cr1_ana.py) camxw < 816. Comments, docstring and
  test ROM 43's notes corrected, the ROM unchanged. Refuted: the boundary mix; the thrower's grenade not reserved for
  a queued $1D head (it cannot happen before camxw 560); the B800h guard; the notes' "earlier or later".
- The street's end, harder in test ROM 42? Not reproduced: CR2's own KRG and KRT on test ROM 42 (energy back at each
  key change) died at no street's end; the bursts there are the throwers' grenades (-10), the most within 0.2 s 13 on
  42 and 20 in any CR5 run (RoboCop: 40). CR4's game overs came from another course (after PG/PS in one session: keys
  apart from tick 24, camera's end tick 875 against 821). The arcade on CR4's keys: ED-209 63 ticks after the camera's
  end, 4 hits (10 points) before it, then 28 (124), the most within 0.2 s 14. Report only; nothing changed.
- A fresh clone of branch cr5 builds d5b97fbf (make rom TAG=43); make test: 190 tests, OK (18 skipped).

Inferences:
- The field queue's wait costs nothing to a player who shoots up while the street's backlog comes in; it holds
  ED-209 only where a gunman up high would otherwise be left out. A player who never shoots up loses a life at each
  TIME-out: the arcade's ED-209 comes at its time whatever the gunmen up high do, so that is the hold's price.

## CR6 (2026-12-12): ED-209 no longer waits for the field gunman; no proven room for him in its fight; test ROM 44 (147dd074)

Brief: build/archive/cr6/BRIEF_cr6.md; report: build/archive/cr6/cr6.md. The user's option 3 (2026-12-12): record 48
(the last gunman up high, $02 v2 at (1743, 359), trigger 1727) comes during ED-209's fight, as in the arcade, and
ED-209 no longer waits for him.

Verified facts:
- The arcade (REA, maincpu task_07 $27BC): a record is taken when camera x ($FF8F7C) <= its trigger x <= camera x + 256
  and camera y ($FF8F7E) <= trigger y <= camera y + 256, trigger y > camera y - 48. Record 48 is due from camera x 1471,
  65 px before the camera's end (1536).
- MAME 0.289 walks (Difficulty Normal, energy poked; tools/v9k/cr6/cr6_mame.py): record 48 spawns at camera 1471-1472
  on every course, before ED-209: on CR4's KRG keys 32 ticks before the camera's end and 95 before ED-209; on the KRGU
  and KRTU keys 197 and 260. He stands at (1743, 359), frames 1-2, and fires (64 shots in KRG42's fight); never shot,
  he stays through the fight with the other three gunmen up high (all four on the view at ED-209 +0, +300, +600 ticks).
  Shot (KRGU tick 993, KRTU 1036), he falls y 359 -> 479 in 22 ticks (frames 3, 4; +1..+7 a tick), lies in frame 5 and
  is gone 39 ticks after the hit. Fights (ED-209's arrival to its energy 0): 955 ticks (KRGU), 1158 (KRTU), 1256
  (KRG42). Standing and firing every 2 or 11 ticks (F2, F11), ED-209 was still alive at tick 2600, 1654 ticks after its
  arrival (22 hits, the fire rate made no difference).
- The hold (tools/mkrom.py CR6F 1; 0 = test ROM 43's code, d5b97fbf byte-equal with TAG=43): msx/ed209.asm et_wait and
  msx/v9k/v9gate.asm gbl_all no longer test the field slots' queue (queue 2); CR5's g_join on every tick of the wait
  stays; the street's queue, those apart and a street walker on the window still hold ED_PH 1. Record 48's way in is
  test ROM 41's gate from camxw 560 on, as before; from ED_PH 1 on K4g's static ED-209 room counts too, and no head
  comes from ED-209's energy 0.
- The exact count (tools/v9k/cr6/cr6_room.py: CR4's reserves, v9game.json cr4.cls; V9_EDENV; the HUD 7 a line on lines
  0-15 and 6 on 16-31; chud 2): record 48's whole-life reserve spans window lines 4-211 (2 a line on 4-68, 5 on 69-93,
  4 on 94-187, 3 on 188-203, 1 below); ED-209's room lines 62-198, at most 13, its shells 3 from line 104. In ED-209's
  fight the reserves without record 48 make 23 a line on his lines with no other gunman up high, 26/29/32 with 1/2/3;
  with him 27-36, over 16 on lines 98-165: no fight has a proven room for him. ED-209 without sprites: 16 with no other
  gunman up high, 19 with one. The HUD's top group without sprites changes no binding line; K4h's lower-body canvas
  covers lines 128 on only (the peak is on lines 100-102). Before ED-209, with no street walker: 14/16/20/24 for 0-3
  other gunmen up high; with one walker 15/18.
- Test ROM 44 (make rom TAG=44) = 147dd0749bf1d762a974407b6bf11e963ea36a05fbbca659cffc50551a68a0d2; code 16381 bytes;
  make test: 190 tests, OK (18 skipped); a fresh clone of branch cr6 builds the same ROM.
- Test ROM 44's runs (tools/v9k/cr5/cr5_kr.tcl, cr5_ana.py, tools/v9k/cr6/cr6_fight.py; energy kept):
  - KRGU, KRTU (shoot up): as test ROM 43's. Record 48 came 1.9-8.1 s after the camera's end, once one of records 36,
    42 and 45 was shot, 9.8-20.3 s before ED_PH 2; ED_PH 1 16.1-20.0 s after the end (TIME 2:10-2:19); fights 33.7-46.4
    s; every round cleared; never came 0.
  - KRG (= KRGF: byte-equal logs), KRT (never shoot up): ED_PH 1 9.7-16.5 s after the camera's end (TIME 2:15-2:25; test
    ROM 42's 12.6-16.5 and 9.7-14.1), fights 35.5-45.4 s, every round cleared (TIME 1:27-1:42), no TIME-out. Record 48
    never came in any round: 3 of 3 in KRG, 4 of 4 in KRT (the 4th round unfinished at the run's end).
  - KRLU (lab): record 48 came in all 5 rounds. KRS, KRF ({RA R}), L1-L3, PG, PS: the street's own stall as before
    (46, 47 and 48 queued; ED-209 never came where the throwers stay behind RoboCop; TIME 0:00 cost a life at 231-232 s).
  - Over 16: 0 in every run (the 15-course sweep, L1-L3, KRLU, KRG, KRGF, KRT, KRGU, KRTU, KRS, KRF, PG, PS, TW); the
    most a line 14. In fight pictures the most a line 13-14, on lines 0-90 at most 14 (KRG, record 48 out) and 12 with
    record 48 in (KRGU). Entries from ED-209's energy 0: 0 everywhere.
  - Pace (T) 29.86 and 29.37 pictures a second (32-46 s, 60-72 s), as test ROM 43; paltime's faults by display line as
    test ROM 43's; the idle path with and without the MoonSound: k4f logs byte-equal to test ROM 43's; v9check (TW): 81
    dumps with a frame, tiles 0 bad, store faults in 16 (as in CR5), 9 dumps without a frame.
- CR6W 1 (a lab build, not proven: in the fight the field queue's head counts ED-209 by its last picture, as the gate
  counts the rest, margin 3): KRG, KRGF, KRT: record 48 still never came (2-3 rounds each), the most a line 15; KRGU and
  KRTU as test ROM 44. Not in the product.

Inferences:
- With the three other gunmen up high alive (a player who never shoots up), neither the exact count nor test ROM 41's
  margins find room for record 48 before ED-209 or in its fight. The binding lines are the gunmen's falls (each one's
  whole-life reserve, 4-5 a line on lines 69-187) on ED-209's and RoboCop's lines; only a change that takes the falls or
  ED-209 off the sprites, with the others gone, gives a proven room, and none measured gives one with them alive.
- The fight's length does not decide his entry: in the fight he never has room, whatever its length; before it he
  comes once another gunman up high is shot.
- Test ROM 44 is test ROM 43 for a player who shoots up; for one who never does it is test ROM 42's behaviour (ED-209
  on time, record 48 left out) without test ROM 43's TIME-out.

## M2A (2026-12-12): room for map 2 in the ROM and in the code; no test ROM

Brief: build/archive/m2a/BRIEF_m2a.md; report: build/archive/m2a/m2a.md. Branch m2a: m2a1 (the ROM's banks: the stubs,
the gates, tools/stublint.py, V9K_POISON) and m2a2 (the code's room: page 0, FAR33, FAR34, the blobs, RTXRAM) merged,
then the integration (hud_draw's gate, far6.bin's room), then the review's fixes (b581c92: the harness's first poke;
5b4b3b6: stublint's holes, the tick-locked courses through ED-209's fight, the game-over course, the watch). Baseline:
main 9aba439 (test ROM 44, 147dd074).

Verified facts:
- **The free banks:**
  - 229-253, 25 in a row, in `make rom TAG=44` (6984e548; a fresh clone builds the same ROM);
  - m2a's empty banks: 126, 228-253, 255. 228 is S7's second half (allocated, all FFh), and 126 is allocated (all 00h);
  - the baseline's: 126, 187-191, 253, 255;
  - banks 254 and 255 are unchanged;
  - the OPL streams are in banks 61, 62, 127, 190 and 191.
- **Page 0:** the renderer's code ends at 15ABh, **1,541 bytes** below OVL0 (1BB0h); it ended at 1BABh.
  - The set-up moved to msx/v9k/v9rset.asm in FAR30: v9_init, v9_round, v9_stop, rg_p1, ovf_round and hy_zero, plus
    blob_up and sat_hide, which rs_copy copies into OVL0 at each v9_init and v9_round.
  - The canvas, ED-209's pieces, the crates' explosion, the punch's spark and the muzzle flash moved to FAR33.
  - 0100h, 0109h and 010Ch jump to FAR30's FAR_AT+18, +21 and +27.
- **The new far banks:**
  - FAR33: msx/v9k/v9draw.asm, build/rom/<rom>.far33.bin, bank 59, 1,407 bytes, **6,785 free**;
  - FAR34: msx/v9k/v9flow.asm (a stub table, for m2r, m2h, m2j, m2t), build/rom/<rom>.far34.bin, bank 60, 4 bytes,
    **8,188 free**;
  - both come through the Makefile's `--far` list (no mkrom.py change for them).
- **far6.bin's room:** 8,151 bytes (41 free) became 6,820 (**1,372 free**). x_sd_w2d's body and its tables (weapon 2's
  V9958 sprites: w2_tab, w3_tab, w2_row, w2_kinds) are under `if V9K == 0`: the V9990 edition never calls them, as
  frame.asm `picture` returns before robo_sprites.
- **Every far bank's size**, in bytes, before → after (bank numbers 30-61 → 27-60):

  | far banks | before | after |
  |---|---|---|
  | FAR1-FAR4 | 8125, 7276, 8015, 6697 | 8113, 7245, 8015, 6697 |
  | FAR5-FAR8 | 8148, 8151, 6123, 4845 | **8175 (17 free)**, **6820**, 6123, 4781 |
  | FAR9-FAR12 | 7415, 5957, 6144, 3681 | 7415, 5957, 6144, 3675 |
  | FAR13-FAR17 | 3891, 5648, 3005, 5857, 6138 | unchanged |
  | FAR18 | 7738 | 7680 |
  | FAR19-FAR29 | 4420, 5375, 5017, 6139, 7532, 4628, 5426, 6137, 3040, 6098, 4993 | unchanged |
  | FAR30 | 7018 | 7547 (645 free) |
  | FAR31, FAR32 | 7936, 1019 | unchanged |
  | FAR33, FAR34 | - | 1407, 4 |

- **The blob limit:** 16. cblob is at 38E0h (VS_CBLOB; it was at 3CA0h with 4), and blob numbers are masked with
  `and 0Fh`. Map 1 makes 4.
- **The RAM block for m2r:** RTXRAM equ 3CC0h, 64 bytes (RTX_LEN), in msx/v9k/v9ram.inc. The asm's own checks there
  guard it and cblob: CMDB+21 <= car_on, edfo+2 <= RTXRAM and RTXRAM+RTX_LEN <= LINECNT; HUDP+V9_NBLK+1 <= cblob and
  cblob+16 <= VARS9. tools/ramlint.py proves nothing here: it reads C000h-FFFFh only, not page 0's renderer RAM.
- **Bank numbers:** FAR33 is bank 59 and FAR34 bank 60. 6dd495f's message says 62 and ecbbca4's subject 253 (written
  before the merge; 253 is the poison bank).
- **Who maps bank 1:** nobody in play. The cartridge's start maps it once at 6000h (PC 4021h). With a MoonSound, okl4
  (msx/opl4/okiload.asm, PC AF06h in FAR16) maps it once at 8000h at power-on, for SM7. hud_draw's map at each map's
  start is gone (msx/hud.asm: the HUD bank read under `if V9K == 0`).
- **The poison make option:**
  - `make rom TAG=N V9K_POISON=1` (tools/mkrom.py --poison): every stub names the highest free bank below the guard
    (253), filled with "M2A POISON BANK ";
  - the watch is tools/v9k/m2a/m2a_watch.tcl (`m2a_watch_on OUTFILE BANK`);
  - its courses include lab2 (round 2's lab start) and idles (FS-A1ST); tools/v9k/m2a/m2a_go.tcl is a real game over:
    the TIME set to 0:03 once, the lives to 1 at that death's last step, then the game's own course to the record
    (x_bt_over; the course sets the score to 800,000: rank 1) and the attract (the front's mode 0);
  - it flags every map of the poison bank or above, and of bank 1 but 6000h's own (msx/game.asm init, PC 4021h); the
    guard's map of its tag (bank 254 at A000h, from rom_guard) is counted apart.
  - On KRGF, KRTF, lab2, the idles with and without the MoonSound, the FS-A1ST's, PG, PS, a 297 s game-mode run and the
    game over with and without the MoonSound, it saw 0 maps of a stub of this step. The only poison map was okl4's SM7.
  - lab2: RoboCop's x reached 995 at 60.78 s (the camera at 768, the upper street's end, from 58.70 s); 162 of the
    course's 181 losses are at x 990 or more, from 60.78 s to its end at 400 s.
  - The name entry does not come in this edition: after a game over msx/rsclr_far.asm x_rs_clr keeps the front's mode
    0 (`and 1`, K3c). The record is kept; its entry (mode 4, x_bt_entry) is never run.
- **Stubbed in V9K_ROM=1 builds:** VAN27, DF27, BK27, FL27, FL28, BM27, GN27, SPD, FLD, BM, GN. Map 1's BIKE and ED stay:
  - the V9K path reaches ED's el_start;
  - skipping BIKE's set loads moved map 1's ticks a VBL.
- **tools/stublint.py** (with tests/test_stublint.py, 16 tests: one negative control per kind of hole) runs in `make
  test`: 206 tests OK, 16 skipped. Since the review it scans both branches of a mixed `V9K` expression (`if V9K * X`),
  follows equate aliases of a stub's names, looks for an include beside its file too (one found nowhere is an error
  unless it is on its list of 59 generated ones) and scans the generated tables naming a stub when built. Bank reads
  through a table or a number are left to the poison watch. tests/test_v9equ.py runs on the latest TAG build's labels
  (it was skipped in every TAG build) and covers FAR33 and FAR34.
- **Map 1 per tick:** with the cadence forced to one tick a picture (frame.asm cad_set), both builds run 2 lives of
  1,453 ticks with the same logic. The only bytes that differ are relocated bank numbers and pointers, and the V9958
  feed's never-shown state. 26 of 27 pictures at every 50th tick are byte-equal.
- **Through ED-209's fight** (the review's fix: tools/v9k/m2a/m2a_tl.tcl tle, the cadence forced, RoboCop's energy
  kept, KRGF's keys at the street's end, 245 s; tools/v9k/m2a/m2a_tlc.py; 147dd074 against 6984e548, one session):
  - ED-209 comes, fights and retreats at the same ticks in both (ED_PH 1 at 1091, 2 at 1155, 3 at 2485; life 1 is
    2,761 ticks);
  - the logged RAM differs only in ED-209's cell loader (ed_lk, ed_ll, ed_src, ed_vl, ed_vx, ed_bud, ed_mask's high
    byte, ed_sbk at one tick), at 16 ticks of 1109-1146 (17 in life 2), and nowhere from 1147 on. The loader runs partly
    in wait_tick's idle time (x_ed_idle), so it follows the timing. ed_sbk is compared as ED_BANK + k (ED_BANK 10h
    became 0Fh);
  - 112 pairs of pictures (every 50th tick, every 25th while ED-209 is in, the first 24 with RoboCop's punch's spark):
    86 byte-equal, 19 differing only in bytes no rendered pixel shows, 7 where one run's dump caught the next picture
    (rg_dump9 takes the next blank's), **0 differences shown**. The spark's 24 pairs are at the same ticks in both: 21
    byte-equal, 0 shown;
  - tools/v9k/v9check.py like for like: 112 dumps each, tiles_bad 0 and store_bad 0 in both, canvas counts in 13 of both,
    74 lines identical and 38 differing only in swap_px.
- **Map 1's timing is not test ROM 44's:**
  - power-on: +0.35 ms (paltime: the start-up's palette load now from FAR30, 321 writes at lines 4-13 against 318 at
    260-5);
  - each round's set-up: +0.6 ms. In the tick-locked walk it crossed a frame, and the opening came a frame later;
  - the play: +8 frames per 1,452 pictures (3,041 against 3,033; in heavy pictures); through ED-209's fight (the TLE
    above) 6,026 frames against 6,008 for 2,760 pictures (+0.30 %), and 5,041 against 5,029 for 2,295 in life 2;
  - so KRGF's and T's time-driven logs differ from test ROM 44's, and T's pace is 29.82 and 29.24 (29.86 and 29.37
    before). With the fixed harness (below), KRGF of 6984e548 splits from 147dd074's at tick 29 (a time-driven key at
    a tick's edge: the play runs a frame behind; the first 5 losses come at the same ticks, one or two frames later,
    the 6th elsewhere) and runs 8,583 ticks in 400 s against 8,769. That run is the baseline of later steps' KRGF
    comparisons.
- **Accepted as a known difference of map 1.** The main thread decided this on 2026-12-12, under the user's delegation
  ("Tome as decisoes por mim baseado nos resultados que ja obtivemos no mapa 1"), and under the user's rule for the closed
  map: small differences go to the known differences, never to new steps.
  - Map 1's logic and pictures are test ROM 44's: the TLC and TLE comparisons above show 0 differences.
  - Its pace is about 0.3 % lower: T runs at 29.82 and 29.24 ticks a second, against 29.86 and 29.37.
  - A round's opening comes one frame later, and the power-on takes 0.35 ms more.
  - (I) The source of the extra frames is not located.
- **The harness lost a session's first poke** (found in the review's fix; tools/openmsx_game.tcl, b581c92). openMSX 22
  loads peek, peek16, poke and the rest of scripts/_disasm.tcl at the first call of one of them, and `info commands`
  lists none before. The harness made its own peek and peek16 when it found none, so the load at the session's first
  poke failed ("can't import command peek16: already exists"), with that poke. The first course of each session lost its
  first poke: KRGF's first energy refill at tick 22 (its keys other from tick 24), the TLE's at tick 26, the game-over
  course's TIME. Now openMSX's own are loaded first. With the fix, KRGF of 147dd074 gives the same logs first and
  second in a session (k4i_keys, k4i_pics, k4m_pics, k4j_ed, k4f_log, cr5_ev, cr5_hits, cr5_fo, cr1_parts), the same
  as CR6's sixth course of its session (o_44) to the 400 s end. Logs made before it compare only between runs at the
  same place in their sessions, as m2a's did (KRGF first in every session compared).
- **`make rom V9K_ROM=0` fails on main 9aba439 as on m2a** (msx/sound.asm 2336, 2339). With SCCFX_ON=0, both trees build
  the same ROM (9b0fa537).
- **The quiet check:** every V9958 write, in the baseline as in m2a, comes from the OPL4 monitor's 8 sites (MN1's
  pwmon.asm, in every V9K build: V9_TESTID 43); none from elsewhere.

Inferences:
- The extra frames' source is not located (the review: the earlier inference named map 1's canvas, which never runs on
  map 1). Map 1's three scenes have flags 0 (build/v9k/game/v9k_scenes.inc), so ovf_draw never reaches dc_go there.
  FAR33's code costs 0.01 ms a picture (k4l on T). On the TLE, K4l's sampler lost 71 % of its samples (87.4 of 122.7
  ms a picture; likely crowded out by the course's breakpoints, a 1 KB log line a tick), so its groups cannot place a
  0.3 % difference: the groups it did see differ by 0.04 ms a picture at most (render 11.77/11.73, gate 7.98/7.97, isr
  5.94/5.98), apart from label moves (sw1 into RJ_VY6, boss4.asm). Likely many small costs (page 0's hops to FAR33 and
  FAR30, the set-up from the ROM) whose sum crosses a frame now and then in heavy pictures. No player sees them.
- Undoing Part 2's moves would not give test ROM 44's time-driven logs back: Part 1's gates alone split KRGF (at tick
  2661, under the old harness).
- The edition's logic follows the timing (the cadence, tk_more's burst cut, VBL-counted timers). So any change of the
  R800's time on map 1's path splits a time-driven course. Byte-equal KRGF and T logs need cycle-equal code on map 1's
  path.
- SM7's load from a stub bank at power-on (map 7's effect 4Bh) is a latent bug for map 7's step; harmless before it.

Open, for later steps (not this step's faults):
- `make rom V9K_ROM=0` and the probe ROM (`make rom LAB=55 TAG=36`) fail on main 9aba439 as on m2a (msx/sound.asm 2336
  and 2339; the V9K sound bank leaves 2 bytes). With SCCFX_ON=0 both trees build 9b0fa537.
- FAR5 has 17 bytes free: room is needed there before map 2's bike step.
- The Makefile's ROM step passes only V9C1-V9C4 (--blobhi): to extend when map 2's blobs come. LAB 55's --farx takes
  FAR33's place and no FAR34 is built: it needs a FAR34 stub once FAR34 has callers.

## M2B (2026-12-12): map 2's pictures measured: the captures, the converters by map, the layer designs, the van's arena; L4t and Way B recommended

Brief: build/archive/m2b/BRIEF_m2b.md; report: build/archive/m2b/m2b.md; previews: build/v9k/previews_map2 (index.png
and figures.txt, `make -f Makefile -f tools/v9k/map2.mk v9prev2`). Parts base, ds, l1l4, l2l3, arena, sprites and synth
(tools/v9k/m2b/). No openMSX, no REA; MAME 0.289 headless only. The designs: L1 (scenery in B, props in A, the play's
sprites behind A by PR1 but list 4's), L4 (L1 with the scenery cells 16 px or more from every prop box in A where they
gain; a play sprite behind A only when its 16 x 16 box meets a prop's, so the picture is L1's), L4t (L4 with every cell
the HUD's top band shows kept in B; this step's variant), L2t (scenery split over A and B, the top
band's cells in B, props as sprites coloured from bank 0), L3 (scenery in A, B empty, a third sprite bank).

Verified facts:
- The captures (map2.mk v9cap2, v9cap2q): MAME run m2n (ticks 0-2355) repeats the survey's in every data file (the van's
  energy 0 at tick 1644, the clear at 2082); m2q runs ticks 0-1117. The converters by map (V9K_MAP=2: v9conv, v9layers,
  v9hud, v9scenes): map 2's front over x 256-1535, y 256-767 in one bank of 15 + black, 827 patterns, 160 columns of 64
  rows; the back has no block; the front rebuilt at each snapshot's scroll registers equals MAME's in 172 of 174
  snapshots (the two others are tick 0, black). Map 1 unchanged: make v9game gives the 34 files of base's
  map1_sha256.txt (build/v9k/game, map1, map1_A and the ROM) byte for byte, checked again at the step's end.
- Yamaha's documents: [DS] (the V9990 catalog, LSI-2199902) is silent on these facts; they come from [AM], the "V9990
  E-VDP-III Application Manual" (LSI-2499903, 1992.09; printed page = PDF page - 6; SHA-256 4bc9443a...8f8a72):
  - PR1 (SAT byte 3, bit 5) puts a sprite behind the front screen and over the rear one; PR0 hides it; SC5-SC4 pick its
    palette bank ([AM] p. 32, PDF 38; p. 30, PDF 36). With R#27 = 0 layer A is the front everywhere: T1's prior holds.
  - R#13: layer A's bank is bits 1-0 (PLTO3-2), layer B's bits 3-2 (PLTO5-4); the sprites do not use R#13 (p. 83, PDF
    89; p. 20, PDF 26). The backdrop (R#15) lies under the rear screen (p. 84, PDF 90; p. 32).
  - R#27: B in front from display line 64, 128 or 192 down and/or from dot 64, 128 or 192 rightwards, the union of the
    two; inside it a PR1 sprite is behind B and over A (p. 85, PDF 91; p. 29, PDF 35). It cannot follow a moving object.
  - The blitter: SX9/DX9 pick the screen, linear addresses reach all 512 KiB, write masks R#46 (VRAM0, A) and R#47
    (VRAM1, B) (p. 51-53, PDF 57-59). The ledger's ym1/ym2 "[DS] p. 74" for P1's write mask is [AM] p. 53 (PDF 59).
- The scenery (each world pixel window A shows once; mean / p95 dE, share past K3b's guards): L1 (the base bank)
  A 2.44/8.5 0.079 %, B 2.47/8.5 0.044 %, C 1.85/7.3 0, D 2.02/7.5 0.028 %, E 2.07/6.8 0.036 % (L3 the same but A
  2.42/8.5 0.077 %); L4 0 past (A 2.23/5.5,
  B 2.17/7.3); L4t 0 past (A 2.29/7.5, B 2.31/8.3, C 1.74/6.8, D 1.86/6.7, E 2.01/4.7; 743 cells in A against L4's
  1,168); L2t 0 past (A 2.26/5.3, B 2.15/5.9).
- The props ($0A, $0B: 38 still cells, 18 colours): in 15 entries 0.94-1.26 mean dE by stretch, in 8 entries 2.88-3.37
  (max 11.4), none past the guards at any k from 4 to 15. The police car $19: L1 (in B, entries 11-14 swapped on its
  lines) 4.68/7.3 with 0.457 % past (9 px of the emblem's blue shown grey); L4 and L4t (27 of its 44 cells in A)
  4.35/7.3, 0 past.
- The HUD by raster swaps (top group 17 colours, bottom 13; one entry a line in the blank, TM2D): L4t exact on A, B and
  E; C top 5 merges (max dE 22.4) and bottom 2 (16.1); D top 4 (16.1); swap slack 2 lines or more. L4: 5-7 top merges
  on A-D (max 42.3). L1: C bottom 8 merges (mean 15.6, max 50.4), B bottom slack 1 line. L2t: one merge on A and B
  (dE 10), exact elsewhere. L3: bank 1 holds 2-5 of the top group, so bank 0 (its third sprite bank)
  must take the rest on the bands.
- The sprites (T1's demand: 100 colours in 11 palettes; window A shows 60.4 sprite colours a tick on average, at most 83
  in m2n and 91 in m2q, against map 1's 42.1 and 52 by the same count): two banks with each palette's weight at least
  2 %: mean dE 5.97, p95 12.0, none past (RoboCop 4.81, the hostage's teal dress 8.04, the chainsaw thug 9.25); with
  K3b's own weights 5.79 and 0.005 % past (the pickups' pen 2 only, tan shown dark brown). Three banks: 4.03 with the
  floor, none past (RoboCop 1.78). With the props and the car among the sprites: two banks 6.44 and 0.319 % past (every
  thug's white shown beige), three banks 5.13 and 0.018 % (the pickups). The hit flash (palette 15, 6 greens): 6.01 in
  two banks, no break.
- Lines over 16 (every sprite on all its 16 lines): with the props out of the sprites (T1), the ticks with a line over 16
  fall from 42.2 to 18.7 % (m2n B), 54.8 to 12.1 % (m2n E), 78.2 to 67.3 % (m2q B) and 90.1 to 25.3 % (m2q E). L2 and
  L3 keep the props among the sprites, with the arcade's figures.
- The depth on the streets (A-E, every tick of both runs, against the arcade's list order): T1 0 px with list 4's order
  (an explosion or the HELP bubble goes behind A when a prop cell listed after it meets its box); with list 4 always in
  front, 421 px in m2n ticks 248-254 (B). L3 with the props drawn into A: 3,284-16,241 px a stretch (the boots over the
  rubble).
- The van's arena (m2n ticks 1194-2355, m2q 967-1117; the arcade's depth is its list order in 65 of 65 snapshots): Way B
  (the van drawn into layer B, the props in A, masks and list 4's order) 0 px wrong, a line over 16 on 4.1 and 25.2 % of
  the ticks (most 22 and 21); Way A (the van alone in A, the props as sprites) and Way R (the van alone in B, R#27 =
  04h) 0 px, 27.8 and 72.8 % (most 26 and 28); the props in B behind the boots 70,710 and 14,375 px. Way B redraws
  40.0 % of m2n's pictures, 19,725 dots on average (22.0 ms at K0's rate), at most 30,976, in 67,840 B of VRAM. The van
  holds the guards with 7 codes or more (6: 0.547 % past).
- ROM (8 KiB banks, raw / ZX0): L1 55,936 B (9) / 17,362 (3); L4 79,104 (12) / 21,617 (3); L4t 75,520 (12) / 20,435 (3);
  L2t 68,608 (9) / 17,688 (3); L3 47,104 (6) / 17,081 (3); rom.md (c) estimated 6-7 banks raw.
- MXC06's flash bit is w2 & 0x800 (docs/ARCADE_ANALYSIS.md), not w0 & 0x1000 (m2bapi.py corrected). Every measure drew
  each listed entry, so no figure changes.

Inferences:
- The recommendation, by the brief's order, and D2's default: L4t on the streets, Way B in the van's arena, two sprite
  banks. T1's three conditions hold under L4 and L4t (the characters hold K3b's guards in two banks, the scenery is 0 %
  past, Way B keeps the arena's order); under L1 the second fails. L3's third bank brings the characters nearer the
  arcade (RoboCop 1.8-2.0 against 4.8), but the props then go back among the sprites or the boots show over the rubble,
  and its bank 0 carries the HUD's colours on the bands. The user decides in D2.
- Way B's canvas cost comes from openMSX's command rates (K0). Scaled from K4h's 4.4 pictures a second, it loses about
  4.5-5 pictures a second in the arena and about 11 while the van moves; K4h's canvas was never merged. m2j measures it
  first, with Way A as the fallback (0 px, no canvas, more enemies held).
- List 4's order needs the port's list 4 in the arcade's slot order (REA, m2i). The HUD's bottom group in the arena
  under Way B (the van's pixels reach window line 192, the arena's rubble lies on the bottom band) is not measured.
- When the chip takes R#13, R#27, palette and scroll writes, the patterns' clear code and P1's XY blitter mapping: [AM]
  is silent; a real chip or a reference ROM decides.

### D2S (2026-12-12): design L5 measured beside L4t (both layers on palette bank 0, three sprite banks)

Brief: build/archive/d2s/BRIEF_d2s.md; report: build/archive/d2s/d2s.md; previews: build/v9k/previews_map2/l5 (index.png;
MAME | L4t + two sprite banks | L5 + three, the sprites in each design's converted colours). Tools: tools/v9k/m2b/d2s/
(bank0, sprites, refit, carry, arena, prev). No openMSX, REA or MAME run: m2b's captures and run folders only. L5 is L1
with R#13 = 00h: the scenery in B, the props ($0A, $0B) in A, both on bank 0; the sprites take banks 1-3; the depth rule
is L4t's.

Verified facts:
- Bank 0 on the streets (each cell: mean / p95 dE, share past K3b's guards; scenery, then props):
  - L5a (L1's bank as it is): the scenery is L1's (A 0.079 %, B 0.044 %, D 0.028 %, E 0.036 % past); the props kept to
    entries 1-15 (a layer-A pixel cannot be index 0) fail on every stretch: 8.5-13.4 % past. With black allowed they give
    m2b's L3ii figures exactly, with 277 prop pixels black.
  - L5b: one joint fit, the props weighted 8 (of 1-64: every weight holds the props' guards; 8 gives the lowest scenery
    mean); every weight keeps L1's lamp light past on A and B (cream and tan shown grey and rust), so a guard pass weights
    the colours past 10 times more (of 10, 30, 100, 300, all 0 past: the least joint cost under the original weights).
  - L5c (L5b with map 1's scene rule, cuts at s 512, 768, 1144; 2, 4 and 3 entries rewritten, 27 B): scenery A 3.01/8.5,
    B 2.83/8.5, C 1.88/7.3, D 2.11/7.3, E 2.23/5.9, 0 past; props A 3.75/9.6, B 5.45/9.7, C 6.07/9.7, D 5.17/9.7, E 3.27/9.6,
    0 past. L4t: scenery 2.29/7.5, 2.31/8.3, 1.74/6.8, 1.86/6.7, 2.01/4.7; props 2.96-3.37. Every pair of frames in a row
    (7,558 frames of m2n and m2q, 6 scene changes): 0 pixels change colour, none drawn from another scene's entries.
- The sprites' three banks (m2bspr_fit's model, the 2 % floor). The palettes that reach the HUD's top band: 3, 4, 10,
  11, 12; bank 0's own entries free there are 3-4 a stretch. L5_top_m1robo (one bank for palettes never on the top band,
  holding map 1's 12 colours for RoboCop): bank 1 {0, 15, 7}, bank 2 {4, 11, 9, 3}, bank 3 {10, 12, 8, 6}; all 4.41/11.5,
  0 past (L4t 5.97/12.0; m2b's free three-bank fit 4.03); RoboCop 2.56/6.0 against the arcade and dE 0 on every pen
  against map 1's build (L4t: 4.81, and 3.36 weighted, 17.64 on pen 7 against map 1); the chainsaw thug 5.31 (9.25),
  palette 10's thugs 3.22 (4.53), the hit flash 3.50 (6.07), the palette-12 thugs 8.00-8.29 (8.01-8.31), the crates 7.74
  (8.53), the hostage's dress 11.22/26.6 (8.04/13.6). An assignment with the motorcycle in bank 3 (+1.4 % objective) keeps
  the hostage at 9.14 and the palette-12 thugs at 5.1-5.3, with palette 10 at 4.39 and the motorcycle 6.42/20.5.
- The HUD (m2b's rule, every tick of both runs): under L5_top_m1robo exact on A-F (top free 30, 22, 25, 41, 20, 27;
  bottom 52, 32, 21, 43, 50, 44; slack 6 lines or more); counting every pen of a palette on the band, only B's bottom
  group merges one colour (dE 16.1). m2b's free three-bank fit merges 4 top colours on B (16.1) and 6 on E (23.7). The
  arena under L4t: 29 and 44 free, exact (m2b's open item).
- The police car under L5: in B with bank 0's 5 entries free on its lines swapped, 5.08/13.2, 0 past; as sprites sharing
  bank 3 (6 entries free on its lines), 2.52/5.6, 0 past, no line over 16 in its 193 ticks (most 13).
- The arena under L5 (Way B): the rubble from the scenery's 8 entries fails (8.835 % past); the joint refit of bank 0 at
  T (the van's 7 entries kept) holds: rubble weight 1, scenery 2.36/7.5, rubble 5.75/11.7, door 2.79/8.4; weight 32:
  2.58/8.7, 2.55/7.5, 2.54/8.4. Depth 0 px at m2n 1340, 1840, 1980.
- Depth on the streets with list 4's order 0 px (m2n 248-254, m2q 249). ROM under L5c: 59,008 B raw (9 banks), 19,259 B
  ZX0; with the 4 scene banks and the car's 15 sprite cells 61,120 B, at most 21,371 B ZX0 (L4t 75,520 and 20,435).
  Layer A 43 patterns (L4t 276), layer B 920 (a tile under two scenes' banks takes two patterns).
- The piece's word after K3f (mkv9game.py): the key in bits 0-11 (flips are keys), bit 12 bank 3, bit 13 the flash;
  bits 14-15 unused. `put_s` already writes any bank 0-3 into the SAT's byte 3. engine.md E9's stored flip copies or
  wider words are not needed.
- Map 1 unchanged: make v9game gave base's 34 SHA-256 values at the step's end.

Inferences:
- L5 (L5c + L5_top_m1robo + the car as sprites + Way B's joint bank 0) holds K3b's guards everywhere, and fits the
  characters-first priority better than L4t: RoboCop identical to round 1, the HUD exact, most characters nearer; the
  scenery (+0.1 to +0.7 mean by stretch), the props (+0.4 to +2.7), the hostage's dress and the arena's rubble pay.
- The third bank: bit 14 = bank 1 on map 2's records only (map 1's records and R#13 = 01h unchanged), about 4
  instructions in `pic_rec`, 0 B of ROM or VRAM; RoboCop's bank as V9990 bank 2 on map 2 with map 1's entries, so his
  cells and records are shared. About m2f +1-2, m2d +1, m2i +1-2 agent-hours (the plan's L3 rework: 6-8).
- The HUD's swaps hold for MAME's two runs; another play could draw a pen they never drew on a band (the stricter count
  is the margin). The car's swap lines above 144 per entry, the blank's budget beside the HUD's, and when the chip takes
  R#13 and palette writes ([AM] is silent) are open.

## M2F (2026-12-12): map 2's sprites under design L5: the final banks, the HUD's lists, the car as sprites, the records, the re-cut and the count

Brief: build/archive/m2f/BRIEF_m2f.md; report: build/archive/m2f/m2f.md; previews: build/v9k/previews_map2/m2f (index.png;
MAME | the final fit, 3x). Tools: tools/v9k/m2f/ (fit, hud, car, gen, prev; `make -f Makefile -f tools/v9k/map2.mk v9m2f
v9m2fprev`), mkv9game.py's `piece_word` (T12). No openMSX, REA or MAME run: m2b's captures and m2b's and d2s's run
folders. The data for the next steps (git-ignored, converted from the arcade's): build/v9k/map2_m2f (fit.npz,
hud_swaps.json, car.npz, sprites2.npz).

Verified facts:
- **The sprite banks** (d2s's model; the start L5_top_m1robo; 38 assignments, its moves and swaps, each with the fit
  weights raised by character until no listed character is above its L4t figure; each bank the best of seeds 1-3): 19 of
  156 fits meet the rule (no pixel past K3b's guards, RoboCop as map 1 shows him, every character at or below L4t); the
  least objective (689.78 million) is L5_top_m1robo's assignment with the hostage's palette 9 weighted 3 times. V9990
  bank 1 {3 the motorcycle, 4 the effects, 9 the hostage, 11 the chainsaw thug} (a piece's bit 14), bank 2 {0 RoboCop,
  15 his hit flash, 7 the pickups} (map 1's 12 colours at entries 1-6, 9-11, 13-15; 7, 8, 12 fitted), bank 3 {6 the
  crates, 8, 10, 12 the thugs} (bit 12). All 4.49 / 10.7, 0 past. Mean dE (L4t; d2s's L5): RoboCop 2.56 (4.81; 2.56),
  the hostage 7.92 (8.04; 11.22), the chainsaw thug 6.54 (9.25; 5.31), $01 palette 8 6.48 (6.49), $01 palette 12 6.09
  (8.26; 8.25), $02 palette 8 5.74 (5.80), $02 palette 12 6.03 (8.31; 8.29), $1D 6.58 (8.01; 8.00), $03 5.65 (5.70),
  the hit flash 3.50 (6.07; 3.50); by palette: 3 5.15 / 15.5, 4 4.13, 6 7.64, 7 3.72, 10 3.25.
- **The HUD's lists** (window lines 0-35 and 192-211, stretches A-F, every tick of m2n and m2q; a HUD block takes its
  pens from one bank; the swaps' slack 2 lines or more first): exact on A-F both ways ("observed" and "by palette");
  free top 30, 20, 24, 40, 20, 25 and bottom 40, 32, 20, 43, 50, 44 (A's bottom without the car's bank-3 entries); HUD
  sprites a line: top 8 and 6 on every stretch (L4t's 8/6), bottom 8 on A-C and F, 10 on D, 11 on E (L4t's 7); one
  top block (row 1, column 14) in two banks; slack top 90, 57, 92, 58, 19, 3, bottom 4, 3, 4, 2, 2, 2. Sprites-first
  lists give bottom 7-8 but slack -1 to 1 on D-F.
- **The lines over 16 after the re-cut** (each object's cells re-cut as one picture, every sprite on its 16 lines; the
  props and the van out, with the HUD's sprites): m2n A 0, B 6.7, C 1.4, D 0.7, E 2.1, F 0.2 % of the ticks (most 19);
  m2q A 0, B 47.5, C 12.3, D 24.2, E 1.2, F 0 % (most 26). Without the HUD 0-0.8 % on m2n but B 6.0, and m2q B 45.5, C
  7.6, D 24.2. Before the re-cut (m2b's T1 figures, matched): m2n B 18.7, E 12.1; m2q B 67.3, E 25.3. With the props in:
  m2n B 29.9, E 28.9, F 20.8; with the van in on F: 32.2 (m2n) and 15.2 (m2q).
- **The police car** (193 ticks, stretch A, shown down to window line 187): bank 3's entries 1, 5, 6, 10, 13 and 15 are
  free on its lines and on the 6 lines above 144, entry by entry; its 12 cells (palette 5) and its light's 3 (palette 4)
  take them with the 9 others shared: 1.71 / 5.6, max 33.9, 0 past. Stretch A's bottom swaps (from line 183) took 3:10
  and 3:15 while the car shows: those entries left A's bottom lists, and no clash remains. The blank: 26 distinct
  entries (17 top, 13 bottom put back, 6 the car's; map 1's blank run writes 27).
- **RoboCop's frames:** the 124 cells he shows in the two runs are all in map 1's records (67 of his table's 73 frames);
  no frame added.
- **The records** (each (type, +$13) the traces show, every frame of its set in both facings, +$13 15 for a type seen
  flashing; the composites, solids, shots as map 1's): $01 (8, 10, 12; variants 1-5, the riders' 5 too), $02 (8, 10,
  12), $03 (10), $04 (9, 10), $05, $06, $09 (10, 12), $0E, $11 (12), $1D (8, 10), $1E, $2B (10); round 2's stacks' solids
  0, 1, 6, 7, 11 and 12 (the standing drum $C) and the flying drum's two pictures $E and $F; weapon 2's shot $156,
  $158, $15A, $15C, $15D by direction. 1,204 records, 2,810 keys, 924 pieces with bit 14.
- **The count** (the re-cut's cells, 128 B each, one facing): 1,437 cells; RoboCop's own 438 (219 his palette 0, map
  1's records and pens; 219 his hit flash, in bank 2 here and bank 3 on map 1, so not map 1's bytes); the others 999,
  2 of them byte for byte in map 1's v9c blobs; the car 15. (ii) map 2's own set: 1,233 cells (999 + 15 + 219), 157,824
  B, 20 banks of 8 KiB; (i) shared: 1,231 cells, 20 banks. Before the re-cut, of 940 (cell, palette) pairs, 421 are
  map 1's too, 4 shown the same, 417 only with a pen map. 181 of RoboCop's 219 palette-0 cells are found in map 1's
  v9c blobs.
- **T12:** mkv9game.piece_word: key bits 0-11, bit 12 bank 3, bit 13 the flash, bit 14 bank 1; map 1's records keep
  their bytes: make v9game gave map 1's 33 SHA-256 values unchanged.
- **Path (b)** (msx/v9k/v9ovf.asm ov_ent: `and 3; sub 2; add a,REMAP2/256`): a bank-1 entry gives page 1Dh (HSAT's
  page), so a bank-1 sprite on path (b) would take a wrong remap.

Inferences:
- Path (b) for m2d: a third 256-B table (REMAP1, page aligned, off 1D00h-1DFFh), `sub 2; jr nc,+2; ld a,REMAP1/256 -
  REMAP2/256` before the add (+4 B, 2-4 R800 cycles a piece on path (b)), its fill beside REMAP2/3's (`ld de,REMAP1;
  call ov_tab16`, +6 B; +16 B a scene in scn_tab), or bank-1 sprites kept off path (b) (about 7 B and 4-6 cycles a
  candidate, the hostage, the chainsaw thug, the motorcycle and the effects never on the canvas). On map 2 the three
  tables map into bank 0's entries (layer A's bank there).
- The HUD's lists hold for the two runs' plays; "by palette" is the margin. The extra bottom HUD sprites cost up to 4.7
  points of the ticks with a line over 16, which T11's waiting rule absorbs (no character lost, no flicker).
- The 38 palette-0 cells of RoboCop not found in map 1's v9c blobs are map 1's by construction (the same records, pens
  and re-cut); whether the blobs hold every key is m2d's check when the head shares them.
- The ITEM marker and the HELP bubble, if they are not frames of $03 or $04, are open (no type of theirs in the traces).

## FIT (2026-12-12): the fit checkpoint before m2d: map 2 needs about 31 banks after ZX0, 26 are free; ED's stub and ZX0 fill it

The main thread's note (docs/V9990_MAP2_PLAN.md 3.2), from m2a's, d2s's and m2f's reports.

- **The room (V, mkrom's report on main after m2a's merge e18a50c):** banks 229-253 (25 in a row) and bank 190, 26 banks.
  Bank 253 carries m2a's poison marker in the poison build (V9K_POISON=1). The poison proof stays available, so m2d keeps
  one free bank for it or moves the marker.
- **The need (map 2, design L5, cell set (ii)):**
  - the cells: 1,233 cells, 157,824 B, 20 banks (V, m2f);
  - the layers (L5c): 59,008 B raw in 9 banks plus 2,112 B (V, d2s); after ZX0 at most 21,371 B, 3 banks (V, d2s);
  - the head (I, from map 1's layout in mkv9game.py's v9h: a tables bank, ENTAB, the records, the index, the keys):
    - m2f's 1,204 records take 30,204 B, 4 banks when packed as map 1's are (none crossing a bank);
    - the index takes 3,612 B and the keys 5,620 B;
    - with the tables' bank and ENTAB, about 8 banks. Map 1's head is 64,594 B, 8 banks.
  - RoboCop's 38 palette-0 cells that m2f did not find byte-equal in map 1's blobs: at most 4,864 B more, if m2d's check
    finds them missing (I).
  - In all, 37 banks raw; 31 with ZX0 on the layers.
- **Short by 5 banks (6 with the poison bank kept), so T7's first two steps apply:**
  1. **ED's stub (banks 15-22):**
     - m2a found that the V9K path reaches el_start, because ED-209's fight start waits for that load. The stub
       therefore needs a gate in msx/ed209.asm, which m2d adds with the poison proof.
     - Map 1 is closed, so its logic stays test ROM 44's: TLC/TLE with 0 shown differences, KRGF by tick.
     - If skipping the load moves only frames (ED-209's start a few frames sooner, the same ticks), m2a's rule applies:
       a known difference of map 1.
     - If it moves the logic, the gate keeps the transfer's length: the same bytes from a one-bank stub, which frees
       7 banks.
  2. **ZX0 for the layers' patterns (9 banks to 3):** an R800 unpacker in v9_mapset, its time inside the round's texts.
- **With both:** 34 banks free (33 with the poison bank kept) against 31, so 2-3 banks spare. The 7-bank form of step 1
  leaves 32 free against 31.
- T7's steps 3-5 are not needed for map 2. If m2d measures more than this, T7's next step comes in its order, on the
  figures, before any content is touched.

## M2C (2026-12-13): map 2's courses on the port from the lab start, against MAME m2n and m2q; the first checks; the poison check; no test ROM

Brief: build/archive/m2c/BRIEF_m2c.md; report: build/archive/m2c/m2c.md. Tools: tools/v9k/m2c/ (m2c_pilot.tcl, the
pilot and its logs on K4f's harness with m2a's round-2 lab start; m2c_ana.py, the comparisons against MAME's files).
Product ROM game_v9k_test44 6984e548 (unchanged), poison build 54851c15 (`make rom V9K_POISON=1`). openMSX: FS-A1GT +
gfx9000 (+ MoonSound) and FS-A1ST + gfx9000. MAME: runs m2n (the clear) and m2q (every enemy alive), build/v9k/mame2.

Verified facts:
- **The pilot reaches map 2's clear from the lab start.** FL_CLEAR at tick 2818 (FS-A1GT, seed 41) and 2838 (FS-A1ST,
  seed 43). The product and the poison builds give byte-equal logs on the same course. A new life works (energy 1 at
  tick 300 on the upper street, the new life at 320 with lives 2, energy 40), and so does a game over (FL_OVER at 319,
  no name entry, as m2a found). Map 1's course cr4_kr KRGF keeps its 10 logs byte-equal to m2a's in their first lines up
  to map 1's clear (ED_PH 4 at tick 8583); after it the game goes to round 1 (rsclr's V9K block), not to map 2.
- **The events, the clear against m2n:**
  - T 1194 / 1194;
  - the van's set-up done at T+84 / T+63 (VQ_T held at 62 from T+61 to T+83);
  - D 1677 / 1644 and S 1755 / 1724;
  - the eight passengers one at a time, +32 to +476 ticks late;
  - C 2541 / 2082.
- **The records.**
  - The clear: the port made 61 of MAME's 62 character records; the other 16 records are props and solids, which are not
    spawned. Record 66 was never made, and 29 was made and gone in the same tick (670).
    - Holds: 29 253, 28 245, 14 55, 27 46, 15 41, 16 27, 17 16 ticks.
    - Records 14-17 waited behind slot H.
  - The quiet course against m2q: 44 of MAME's 54 made. Records 42, 43 (the second taker and hostage), 45, 46, 50, 51, 61, 62, 63 and
    66 were never made, and 29 was made and gone at once.
    - Holds of 119-226 ticks: records 14-20 behind slot H (h_on from tick 70 to 278); 22-41 behind queue 0's head, a $09.
- **The characters in view, mean by stretch (port / MAME).**
  - The clear: about MAME's, except C (1.8 / 3.1).
  - The quiet course: B 4.7 / 6.7, C 2.4 / 5.8, D 2.9 / 5.2, F 3.5 / 6.2.
- **The sprites a line** (the port's SAT line counts): the share of pictures over 16, HUD in and out alike.
  - The clear: C 0.5 % (most 17) and E 3.5 % (most 18), every other stretch 0.
  - The quiet course: C 0.6 % (17).
  - MAME's cells: B 42.2 %, E 54.8 %, F 99.4 % (m2n).
- **The pace.** 29.8-30.2 ticks a second in every 5 s window but the first (11.6). The 5 s before T run at 29.80 against
  MAME's 20.29.
- **The sounds.** The same codes and first ticks for most effects.
  - Never asked: $19 (MAME 1724), $03 (T+31) and $2A.
  - Six codes appear only in the port, at MAME's first ticks of six others.
  - The music goes through mus_q: 06 at 36, FE at T, 02 at T+84, FF at C, 0B at C+112.
- **The first checks.**
  - cam_y follows down the staircases: it leaves 256 at tick 511 (MAME 519) and reaches 512 at 678 (685). cya_held was
    hit 11 ticks with no hold.
  - CM-02: no stall (C took 224 ticks against 220).
  - The van: VQ_SET 1 at T+47, 2 at T+51, 3 at T+82, 4 at T+83; ED_PH 2 and vn_on 1 at x 1616, hp 12, at T+84.
  - obj_ed was called 2576 times with would_draw 0.
  - v9_miss: $04 v1 281 pictures and $09 v1 900 in the clear; 200 and 266 in the quiet course.
- **The V9958 is written on map 2 every frame from tick 1.**
  - isr_vbl's iv_vert (4402h R#23, 4417h R#2) and iv_fh (4420h-4431h) run on st_flags bit 0 (the vertical maps), before
    K3g's V9K gate.
  - The split routine in RAM (D010h-D0AFh) writes R#1, R#2, R#8, R#17 and R#23, port 9Bh, and the palette through port
    9Ah: 94,544 writes in the clear.
  - At the round's set-up, before tick 1, port 98h is written at A512h-A52Bh and B77Fh (5,408 writes).
- **The poison check.** Over the clear, the quiet course, the new life, the game over and the FS-A1ST's clear, the stub
  bank (253) is mapped once a course: at power-on, by okl4 (PC AF06h in bank 42, SM7: m2a's pre-existing site). Map 2's
  code never maps it, and nobody maps bank 1 in play.

Inferences:
- Behind the holds and losses are the MSX2 edition's caps:
  - one slot H;
  - one up-high slot: records 28 and 29 waited behind record 26, and 66 never came;
  - one street slot for the type-bank types, where xs_turn takes only a crowd-type head. In the quiet course no enemy
    dies, so queue 0's records wait to the arena.
  No queue overflowed (at most 7 waiting), so sq_push dropped none. That is m2h's work (T3), with map 2's crowd gate
  (G_MAPS 01h, off on map 2) for m2t. Under the user's rule (no character left out) none of the holds may stay.
- Record 29 was made at last (tick 670) after the camera had gone down the stairs, and it left at once through sp_win
  (outside the camera's y window): it was never seen.
- The low line counts come from map 2's missing pictures ($03, $04, $09, the van, the riders, the solids, the props):
  m2i's.
- The six port-only codes are re-codes of $07, $0F, $10, $09, $18 and $28 (by first tick): m2l's to confirm.
- The camera sits 28 lines lower than MAME's in the first drop (421 against 393 at tick 655): m2e's to check.
- `after frame` never fires in these headless sessions, so cr4_fill's per-frame refill likely never ran in earlier steps.
- The pace is map 1's known difference: the arcade's slowdown is not reproduced.

Decisions, by the user's delegation of 2026-12-12 and map 1's precedent:
- The lab start carries a new game's lives (3); it left them at 0.
- The energy is refilled each tick on the clear and quiet courses (cr4's fill).
- The clear shoots only the passengers once the van stops (the MAME lua's rule).
- The van's window gunman is approximated by jump shots while the van drives.
- The FS-A1ST runs seed 43 (CR1's precedent).

## M2D (2026-12-13): maps as data (the head's map table and v9_mapset), ED's one-bank stub, map 2's sprite set in the ROM; no test ROM

Brief: build/archive/m2d/BRIEF_m2d.md; report: build/archive/m2d/m2d.md. Tools: tools/v9k/m2d/ (v9mt.py, the map table
and the sites' tables; mkv9map2.py, map 2's set from m2f's; m2d_sites.py, each site's value against the assembled
operand). Product ROM game_v9k_test44 d42710af (main's 6984e548 before); poison build 0d011af5. openMSX: FS-A1GT +
gfx9000 (+ MoonSound) and FS-A1ST + gfx9000, K4f's harness with m2a's courses (krgf, tlc, tle, idle, idles, lab2).

Verified facts:
- **The map table (MT).** 128 B at 1F80h of each head's bank 0 (98 used): the per-map fields (the cell blobs' count,
  the patterns' blobs, the palette, the swaps, the store, the scene table's place, the Y scrolls, R#13) and the values
  of 34 page-0 sites. v9_mapset (FAR30) copies it into MV (page 0, 1AEAh), writes each site's operand (mp_patch: the
  sites' addresses at MP_TAB, 1B6Ah-1BAFh, under OVL0), the palette, the swaps, the scene table (into page 0's own
  240 B scn_tab), the cell blobs (cblob), both layers' patterns, the store and R#13 and the scrolls. It runs at the
  front's end (the starting round's map, from st_carry+5) and in v9s_round when the round's map differs.
- **Map 1's code is unchanged.** FAR31's image differs from main's only in MP_TAB (70 B); every one of the 34 sites
  holds map 1's assembled operand (m2d_sites.py: 0 differ). FAR30 7,547 -> 7,946 B (246 free).
- **ED's one-bank stub.** Under V9K, el_start takes `ld a,ED_BANK` for `add a,ED_BANK` (the same size and cycles): the
  transfer keeps its length and time from ED's first bank; ED's blob is its first 8 KiB (bank 15) and banks 16-22 are
  map 2's (V9H2). On the TLE course the only logic byte that differs is BM_Q0+0, the transfer's source bank (main ED_BANK
  + k, now ED_BANK, + 1 on a crossing), from tick 1107 to the end; ED_PH, the frames and the pictures are the same.
- **Map 2's set (mkv9map2.py, from m2f's set (ii)).** 1,437 cells: 183 equal (with flips) to one of map 1's and shown
  from map 1's blobs (cblob slots 0-3), 1,254 its own in V9C5-V9C7 (20 banks, 228-247). 1,204 records, 2,810 keys.
  Its head is 46,896 B, 6 banks (16-21): bank 0 the palette (fit.npz, at map 1's V9_PAL), map 1's swap runs, ROBO, BODY,
  ETYPE, records and the MT; bank 1 ENTAB (2,646 entries); bank 2 the index; bank 3 the keys; records in every tail.
  ENTAB keeps map 1's shared numbers: EB, SH, GR, W1, ROBOG and BODYG filled from m2f's index in map 1's order; the
  explosions at EXPL_BASE (702); map 2's types around them (01 0, 02 288, 03 414, 04 576, 05 738, 06 1550, 09 1730,
  11 2072, 1D 2198, 1E 2414, 2B 2486), weapon 2's shot at 2630.
- **The ROM.** Banks that differ from main's product: 16-22 (map 2's head; 22 padding), 27 (ED's gate), 56 (FAR30),
  57 (FAR31's MP_TAB), 165 (map 1's MT), 172 (map 1's scene table, appended to its head), 227 (padding after S7),
  228-247 (map 2's cells). No other bank moves (mkrom --blobend: after the maps' blobs). Free: 22, 126, 248-252; 253
  stays the poison marker, 255 empty.
- **Map 1 by tick (each course as a session's first, as m2a said).** KRGF: cr2_log, cr5_*, k4i_keys, k4i_pics, k4m_pics,
  v9r_* byte-equal to main's; k4f_log differs in its stack samples and in 5 events 0.1 ms later in the same ticks (the
  play's first frame, tick 2660, tick 5632). TLC: 0 differing ticks in 3 plays, 29 picture pairs equal, 0 shown
  differences. TLE: BM_Q0 alone (above), 112 picture pairs equal, 0 shown differences. The idle path (no keys from
  power-on, 110 s) on the FS-A1GT and the FS-A1ST: logs equal but for the stack samples.
- **A KRGF after a TLE in the same session differs from a session's first** (seen with the builds before and after map
  2's set alike: their logs equal each other's), so KRGF is compared only as a session's first course.
- **The poison check.** lab2, idles and tle on the poison build: 1 map of bank 253 each, at PC AF06h in bank 42 (m2c's
  known site: the OKI load at power-on with a MoonSound); the product's lab2: 0.
- **Round 2 from the lab start (lab2, product).** v9_mapset loads map 2's set: MV's MT map 2, cblob 182 192 200 208
  228 236 244, R#13 00h; the play runs to 400 s (30 ticks a second). The characters show map 2's pictures in map 2's
  sprite colours; the scenery is map 1's patterns in map 2's palette (map 2's layers are not built yet), and bank-1
  pieces show in bank 2's colours (pic_rec's bit 14 is not read yet).
- **The lints and tests.** banklint 0 hits, ramlint 0 new overlaps, stublint 0 (v9mt, v9mtd, v9mts added to its
  GENERATED list), make test 206 tests OK (16 skipped), make rom TAG=44 builds.

Inferences:
- 0.1 ms at the game's start is v9_mapset's extra work over the old inline set-up (the MT, the sites, the scene table).
- 7 banks are free for map 2's layers (5 in a row). L5's patterns with ZX0 take about 3 (d2s: 21,371 B unbounded); the
  columns are not counted yet. If the layers need more, T7's next step comes in its order.
- Not in map 2's set: EBD and EBF (the enemies' bullets by direction and their muzzle flash) and ED's region: those
  ENTAB numbers hold FFFFh, which pic_rec skips. T10's +$13 8 and 9 variants (182 entries) have no slot in
  obj_slots' palette rule (10, 12, 15).

## M2G (2026-12-13): map 2's layers (L5c) in the ROM, packed with ZX0, with an R800 unpacker in v9_mapset; no test ROM

Brief: build/archive/m2g/BRIEF_m2g.md; report: build/archive/m2g/m2g.md. Tools: tools/v9k/m2g/ (mkv9p2.py, map 2's
layers as map2.mk's v9p2; m2g_caps.py, round 2's dumps against L5c and MAME m2n), msx/v9k/v9unz.asm (zx_v9). Product
ROM game_v9k_test44 170de76a (d42710af before); poison build 1740b9f9. openMSX: FS-A1GT + gfx9000 and FS-A1ST + gfx9000,
m2a's courses (krgf, tlc, tle, idle, idles, lab2).

Verified facts:
- **L5c's layers as a build product.** Layer B 920 patterns (29,696 B), layer A 43 (2,048 B; its pattern 0 clear), 84 A
  cells: d2s's carry figures, its pixels rebuilt with 0 differing and its unbounded ZX0 sizes reproduced (B 14,796 B,
  A 755 B).
- **The columns.** Both layers over the box's 160 world columns (32-191): 64 entries a column in the ring's order
  (entry j = world y 8 j mod 512), 128 B, 64 a bank: 320 columns, 40,960 B, V9P2 (banks 248-252) whole. The renderer
  reads 27 entries from entry 36 (the new site mp_cof, V9_COFF 72; map 1's operand 8000h) at the stride V9_CSTRIDE 128
  (site mp_nr2); a model of its read gives 0 differing entries.
- **A layer's span must cover every column the camera walks.** cq_layer skips a column outside its layer's span
  (`sub b / jr c,cq_next`) and the name table keeps what it held. The first build took layer A's used columns (64-189):
  at camera 262 the window's columns 32-63 kept map 1's names (864 of 945 A entries differ, 858 past A's 43 patterns),
  at camera 495 108 of 972. Over the box (map 1's precedent: its A spans 32-223), 0 differ at cameras 262, 495, 768.
- **ZX0 with offsets of at most 256** (zx_v9's ring): A 801 B; B in three streams by 1 KiB VRAM rows: rows 0-15 7,968 B
  (bank 22), rows 16-23 5,374 B (bank 126, after the title's 27,136 B), rows 24-28 3,668 B (FAR32's end, after zx_v9
  and A's stream). 17,811 B for 31,744 B of patterns.
- **zx_v9** (162 B): v9_mapset's mp_unz copies it from FAR32's end (V9ZF_AT) to ZX_RAM (1CA0h, HSAT - 192) and calls it
  for each mp_zl entry (bank, address, VRAM A18-0 through r0_wadri); its 256-B ring is SATBUF (3400h; sat_hide rebuilds
  it after). Streams never cross a bank. Packed maps only (MTO_PACK); map 1 keeps blob_up.
- **The load at round 2** (lab2, the same on both machines): v9_mapset 1.530 s (FS-A1GT 38.9026-40.4323 s), of which
  the unpacking 0.239 s and the store's load (1,552 of 2,810 keys) most of the rest. Map 1's at power-on: 1.210 s.
- **Round 2's dumps** (camera 262, 495, 768; ticks 44, 149, 545): the VRAM's patterns of both layers byte-equal to L5c's;
  every walked name entry in the box equal to the columns (A and B 945, 972, 972), none past a layer's pattern count.
- **The colours.** The head's palette bank 0 is L5c's scene 0 (m2f's fit left it black: 15 of 16 differed). At run
  time every band's bank 0 still differs from it in 15 of 16 entries: map 1's swap runs, copied into map 2's head,
  rewrite it. Layer B scrolls at map 1's parallax (256 + cam_x/4).
- **The ROM against d42710af.** Banks that differ: 16 and 22 (map 2's head; B's first stream), 56 (FAR30: mp_unz and
  mp_zl, 8,035 B, 157 free), 57 (FAR31: MP_TAB 2 B lower, MP_N9 35), 58 (FAR32's end), 126 (after the title), 165 (map
  1's MT: one byte, the new site's operand), 247 (V9C7's unused tail, FFh to 00h), 248-252 (the columns). Every other
  blob of map 1 the same (TITLE too). Whole banks left: none (254 of 256 hold data; 253 the poison marker, 255 empty).
  Tails left: FAR32 2,542 B, map 2's head bank 21 2,256 B, bank 126 258 B, bank 22 224 B.
- **Map 1 unchanged.** m2d_sites: map 1's 35 sites hold their assembled operands. KRGF as a session's first course
  against m2a's e5 baseline: cr1_parts, cr2_log, cr5_ev/fo/hits, k4i_keys, k4i_pics, k4m_pics, k4m_yes, v9r_log,
  v9r_res byte-equal; k4f_log and k4j_ed differ in stack samples and in events 0.1 ms later in the same ticks (38.939 s,
  153.355 s, 278.931 s). TLC against d42710af's run: 0 differing ticks in 3 plays, frames 3,041 = 3,041, 29 picture
  pairs equal, 0 shown. TLE: 0 differing ticks but the run's last (2296 of play 2, where the baseline's log line is cut),
  frames 6,026 and 5,041 equal, 112 pairs equal, 0 shown, the punch's spark 24 equal. The idle path from power-on (110 s,
  no keys) on the FS-A1GT and FS-A1ST: equal to m2d's but for stack samples and the harness's run-end line.
- **The poison check.** On the poison build, lab2, idles and tle map bank 253 once each, at PC AF06h in bank 42 (m2c's
  known OKI load at power-on); the product's lab2 (both machines) and idle courses: 0.
- **The lints and tests.** banklint 0, ramlint 0 new, renderlint PASS, stublint 0 (v9zx added to GENERATED), make test
  206 OK (16 skipped), make rom TAG=44 builds.

Inferences:
- Without m2e's swap runs for map 2, map 2 shows in map 1's band colours; with L5c's bank 0 in every band, the dumps
  show L5c's picture at layer A's place and layer B at the parallax's (build/archive/m2g/m2g_cam*.png).
- The 0.1 ms in map 1's events is v9_mapset's MTO_PACK test.

Decisions (the user asleep; by map 1's precedent):
- Columns of 64 rows in ring order, read 27 from row 36 through a site (d2s's format, m2e's "columns of 64 rows"; m2d's
  sites).
- Both layers over the box: map 1's layer A spans its course.
- One ZX0 stream per bank region (the brief's option); a 256-B ring (msx/far15.asm zx_unz); zx_v9 run from RAM (m2a's
  rs_copy: the R800's ROM fetches are slow).
- The store from layer A's size (tools/v9k/mkv9game.py's rule): from line 16, 95 rows, 1,552 keys.
- The head's bank 0 = L5c's scene 0 (map 1's head carries its first scene's colours).
- FAR32's end (the plan's 4.2: unassigned) and bank 126 after the title's bytes (fr_title reads its 27,136 B only; the
  title's bytes and banks unchanged) for the streams that did not fit banks 22 and 248-252.

## M2K (2026-12-13): map 2's colours (characters, bands and scenes, HUD, T10, EBD/EBF); not mergeable until map 1 is zero-cost; no test ROM
Report: build/archive/m2k/m2k.md. Branch m2k, commit ce13a03. ROM 8c453b3c (not sent).

**Built:**
- Bit 14 selects bank 1 in pic_rec (site mp_b14).
- REMAP1, filled from the MT's RM1.
- The scene table moved to SCNBUF (1500h, 320 B). scn_check's key is camxw + camyw (site mp_scy).
- Map 2's swap runs:
  - BLANK: the scene, the direct entries, fit bank 1 and the HUD top in bank 2;
  - MID: fit bank 2;
  - LOW: map 1's;
  - CAR and LT: empty.
- The HUD's top group in bank 2 (MT HUDPB, HUDRM; hc_rm).
- T10's pv 3 slots.
- EBD/EBF in map 2's set.
- tools/v9k/m2k (hooks and colour checks).

**Verified (V):**
- **V [M2K]:** round 2's clear on the FS-A1GT, 72 dumps:
  - RoboCop, the thugs and the bank-1 types each show in their own bank.
  - 1,413 of 178,529 character pixels differ. All of them are bank-1 characters on lines 183-211, where LOW's bottom-HUD colours are in bank 1.
- **V [M2K]:** every band's bank 0 is L5c's scene by camxw + camyw.
- **V [M2K]:** the cuts at s 512, 768 and 1144:
  - every frame shows one scene in all its bands;
  - the blank's runs end 14.8 to 30.2 lines before line 0.
- **V [M2K]:** the window pixels that change colour at the cuts are 12, about 3,300 and about 9,100. MAME changes 0. Layer B is still at map 1's x.
- **V [M2K]:** the top HUD group is right on lines 0-26. Its pixels below line 27 (TIME's digits) take bank 2's play colours from MID.
- **V [M2K]:** map 1's sites and logic:
  - map 1's 38 sites equal the assembled operands;
  - V9H differs only in 5 MT bytes, at map 1's values;
  - TLC's logic differs at 0 ticks.
- **V [M2K]:** map 1's timing moved:
  - TLC frames 3,041 → 3,048;
  - TLE has 19 and 18 ticks with logic differing;
  - KRGF diverges from its 5th PH line.
- **V [M2K]:** the idle path on both machines, the poison build (only PC AF06h in bank 42), the lints and make test (206 OK, 16 skipped) all pass.

**Inferred (I):**
- **I [M2K]:** map 1's timing moved because of the cycles the step adds to map 1's paths: pic_rec's cp/jr per piece, hud_put's lookup per cell, hc_rm, the os_p3 detour and scn_check's jr. These must be made zero-cost on map 1, through sites map 1 leaves as they were, before a merge.
- **I [M2K]:** the bank-1 hit flash was not seen in the clear course. The T10 slots filled with pv 0's show the base colours.

## M2K2 (2026-12-13): map 1 at zero cost under m2k's map 2 colours; MID's line on map 2; no test ROM
Report: build/archive/m2k2/m2k2.md. Branch m2k2 (from m2k's dafa57e), commits 8d29041 and the ledger's. ROM 27fcb489 (not
sent).

**Built:**
- Map 1's code is 170de76a's byte for byte at its places: page 0 to 15ABh (scn_tab back at 0E29h), FAR30's HUD code
  (m2k's hud_put lookup and hc_rm left FAR30), FAR33 but ov_ent's 4 bytes (size-neutral).
- Map 2 through 13 sites whose map 2 values point into a page-0 jump table M2JT (15B0h): put_s2 (bit 14: bank 1),
  m2_om8 (os_one past mp_hd2's map8, with T10's pv 3), scn_chk2 (camxw + camyw), put_raw2 (HUDPB), wadr2 (m2k's hc_rm);
  scn_check's table, key and scene-table place; MID's line (mp_blm: map 1 27, map 2 32).
- MV stays at 1AE8h; MP_TAB (1A04h) and mp_desc (1A66h) moved below it, out of FAR30 (its 70 B kept as zeros).
- Map 2's scene table and REMAP1 in one copy (SCNBUF 17C0h, REMAP1 1900h): v9mt.py computes REMAP1; RM1 left the MT.
- tools/v9k/m2k2: zcost.py (the byte check against a reference ROM), krgfcmp.py, lab.py.

**Verified (V):**
- **V [M2K2]:** against 170de76a, the ROM differs in banks 16-21 (V9H2), 56 (FAR30), 57 (FAR31), 59 (FAR33), 165 (V9H) and
  247 (V9C7). FAR30: 4 set-up operands (v9_mapset's scene-table place, mp_patch's mp_desc, MP_TAB and MP_N) and
  mp_desc's old 70 B (zeros, never run). FAR31: equal below M2JT. FAR33: ov_ent's 4 bytes. V9H: 25 MT bytes.
  m2d_sites: map 1's 48 sites equal the assembled operands.
- **V [M2K2]:** ov_ent never runs on maps 1 and 2: every scene's drawn classes (c_k) are 0, so ovf_draw marks no object,
  g_c0 stays 0FFh and odr3 returns before odr4 (d3_canvas, ov_ent's only way in).
- **V [M2K2]:** against 170de76a's own runs (m2g's b2 and a2): TLC 0 ticks differ in 3 plays, frames 3,041 = 3,041, the
  V9958 feed equal; TLE 0 and 0 ticks, frames 6,026 and 5,041 equal; KRGF (a session's first course) byte-equal but 2
  stack samples; idle 110 s from power-on on the FS-A1GT and FS-A1ST equal but one stack sample each. Against
  m2a_runs/fix/e5/km/KRGF: m2g's result exactly.
- **V [M2K2]:** the poison build maps bank 253 only at PC AF06h in bank 42 (lab2, idles, tle); the product's idles 0.
- **V [M2K2]:** map 2, m2clear on the FS-A1GT, 72 dumps: 1,850 of 178,445 character pixels differ, in 27 dumps, all
  bank-1 characters on lines 183-211 (LOW, open); 0 HUD pixels of 124,423 differ with MID at 32; no character pixel
  differs on lines 27-31; the TIME digits are yellow as MAME's (m2k2_time_cam768.png).
- **V [M2K2]:** lints (banklint 0, ramlint 0 new, stublint, renderlint PASS) and make test (206 OK, 16 skipped).

**Inferred (I):**
- **I [M2K2]:** a character in bank 2 on lines 27-31 would take the HUD's top colours on map 2; none was there in the 72
  dumps. m2f's per-line swaps (one entry a line from 32) are the way if one is seen.
- **I [M2K2]:** the bottom band's fix needs per-stretch LOW runs and the bottom cells' banks and pens per stretch; map 2's
  put_raw2, wadr2 and scn_chk2 are where they go, at no cost to map 1.

## M2E (2026-12-13): map 2's camera on the V9990: the Y scroll, 64-row columns, the V9958 gate, the vertical camera's split, sprite bit 5; no test ROM
Report: build/archive/m2e/m2e.md. Branch m2e (from main's 16aeb0b), commits 01aa97e and the ledger's. ROM bf2543bd (not
sent).

**Built:**
- Five new map sites (MP_N9 48 -> 53), each in front of a map 1 call or jump, whose map 2 values point into M2JT (15B0h):
  mp_jcq (jt_cq: cols_queue -> cq_set2), mp_scw (v9_irq: scroll_w -> scroll_w2), mp_cam (v9_pic: cam_regs ->
  cam_regs2), mp_scl (v9_pic's end: sat_close -> sat_close2) and mp_cqc (cq1's COLQ cap: map 1 5, map 2 V9_CQ2 = 2).
  v9mt.py places the MT's site bytes past offset 128 in PAD2's 6 bytes (SITE_SPANS): 84 of 86 B used.
- Map 2's page-0 code past M2JT: cam_regs2 (layer B's X = camxw, no parallax; nyreg = camyw & 511), scroll_w2 (R#17-R#18
  and R#21-R#22 from nyreg at the blank, after map 1's scroll_w; cq_more set when COLQ is full), cq_set2 (the round's
  opening fills the window through the queue), sat_close2 (bit 5 on every play entry, hud_n to nsat, but list 4's
  [l4_s, l4_e); list 4's bounds reset each table). It ends at 1707h; scn_key is at 17BEh.
- mkv9p2.py: map 2's columns are 64 rows, entry j = world y 8j mod 512 (V9_NROWS 64, V9_COFF 0, NT_A C000h, NT_B E000h,
  SCROLL_Y and SCROLL_YB 292); its read64 check compares the 64 entries with the layers' rows.
- The V9958 gate (V9K only, same-size replacements in code map 1 never runs): ivv1 `ret/nop/nop` (iv_vert: no R#23,
  R#2, r19_adj), iv_fh `ret/nop` (no R#15 pair), x_isr_copy's xic_r8 copies isr8_rom (not isr8v_rom, the vertical maps'
  MSX2 split) to D000h. msx/isrfar.asm (included by far2.asm) holds the last.
- The vertical camera apart from the V9938's rows: x_cam_yapply's cya3 jumps to cya4s under V9K (no cy_rows, so no
  cya_held hold for rows the V9990 never draws).
- tools/v9k/m2e: m2e_probe.tcl (vmap hits, the window at each picture's blank), m2e_wincheck.py, dropcmp.py,
  m2e_b5.py, m2e_b5pic.py; zcost.py's class vmap (code, FAR2).

**Verified (V):**
- **V [M2E]:** zcost against 27fcb489: 0 bytes differ outside the sites, map 2's page 0 (FAR31 414 B, all at or above
  M2JT), the set-up's tables (FAR30 2 B: a v9_mapset copy length of 2 B a site, 64h -> 6Eh, and mp_patch's MP_N 30h -> 35h;
  FAR30's 1 site byte) and vmap (code 5 B, FAR2 5 B).
  m2d_sites: map 1's 53 sites equal the assembled operands.
- **V [M2E]:** vmap's four places (ivv1, iv_fh, xic8v, cya3) are never run on map 1: 0 hits in KRGF, TLC, TLE, the idle
  courses on the FS-A1GT and the FS-A1ST, and the poison build's idles and tle. On map 2 (lab2, poison build): ivv1 and
  iv_fh 21,539 each, xic8v 1, cya3 164.
- **V [M2E]:** against m2k2's runs: TLC 0 ticks differ in 3 plays, frames 3,041 = 3,041, the V9958 feed equal; TLE 0 and
  0 ticks, frames 6,026 and 5,041 equal (a second run's play 2 differs only at its last tick, whose log line the course's
  end cut); KRGF, a session's first course, equal but 3 stack samples (k4f_log's S lines at 8.0, 8.5 and 38.5 s); idle
  110 s from power-on equal but 2 (FS-A1GT) and 1 (FS-A1ST) stack samples. Poison: the product's idle and idles 0 maps
  of bank 253; the poison build's lab2, idles and tle one each, at PC AF06h in bank 42.
- **V [M2E]:** map 2, m2clear on the FS-A1GT, 2,606 pictures: every name entry the window shows (4,536,620, layers A
  and B) equals the columns of v9p.bin, and the scroll registers equal the camera (B's X = camxw), camyw 292-548 in 72
  values; 0 wrong.
- **V [M2E]:** the blank's work from the VI: at most 4.92 ms; 125 pictures over 3.0 ms, all after an x move (two
  64-row columns).
- **V [M2E]:** beside MAME m2n by tick the window equals the arcade's (cam x, cam y) in 1,687 pictures; cam_y leaves 256
  at tick 511 (MAME 519) and differs in 95 sampled ticks, 3 of them at the same RoboCop y. No cya_held hold is left
  (tick 530: ay 28, was -12).
- **V [M2E]:** colours (m2k_caps --top 32, 72 dumps): characters differ only in the bottom band's bank 1 (1,064 px,
  m2k3's); HUD 0; the cut frames change 0 pixels (m2k2: 3,102-9,147; MAME 0).
- **V [M2E]:** sprite bit 5: set on all 2,053 play entries, clear on all 1,277 HUD entries (74 dumps); layer A hides
  sprite pixels in 45 of 62 dumps (p00250: 187 px, boots and a lying body behind the street's rubble).
- **V [M2E]:** the V9958 on map 2: iv_vert's, iv_fh's and the D0xxh routine's writes are gone, and its registers and
  palette never change. Left: port 98h writes at A512h-A520h and A52Bh (t 31.4 s, the set-up, in RAM at A000h: no far
  unit's code), msx/rtext.asm's rt_glyph (FAR7 B77Eh, 5,408 writes from t 33.2 s: the round's texts) and the test
  build's OPL4 monitor (B5E3h-B6C2h, every map).
- **V [M2E]:** far banks: FAR30 8,035, FAR31 7,936 B, none over 8,192; banklint 0, ramlint 0 new, stublint, renderlint
  PASS; make test 206 OK, 16 skipped.

**Inferred (I):**
- **I [M2E]:** the blank's late writes (past about 3.18 ms) are column writes after the registers and the SAT; openMSX
  does not model the V9990's waits, so the budget on the chip is not proven. Map 2's worst blank (128 entries) is under
  map 1's (135).
- **I [M2E]:** the stack-sample differences come from the set-up's longer mp_patch (53 sites) at power-on.
- **I [M2E]:** the shutters (v9b_open, v9b_eclose, v9b_lclose, v9b_lopen, vo_comp) cannot leave layer A's rows on map 2 at
  zero cost: they are FAR30 code that map 1 runs, with no page-0 call to redirect. vo_bmap writes D's names into rows
  0-26, vo_comp uses map 1's columns and SCAY 292, and the restore writes R#17-R#20 from map 1's 292: right at the
  round's opening (cam_y 256), wrong for a new life below the first drop. m2r's.
- **I [M2E]:** the arcade's rubble in front of the characters stands on m2b's T1; the MAME frame beside p00250 does not
  settle it (the boots stand where the rubble is thin).

## M2K3 (2026-12-13): map 2's bottom band: the bank-1 characters on lines 183-211 and the bottom HUD in their own colours, by stretch; no test ROM
Report: build/archive/m2k3/m2k3.md. Branch m2k3 (from main's 4f4104a), commits 8c31ef5 (the code), 5d43553 (the checks)
and the ledger's. ROM 3eb797ef (not sent); poison build ab091622.

**Built:**
- tools/v9k/m2k3/m2k3_low.py: from m2f's hud_swaps.json, per stretch A-F (s = camxw + camyw - 548 from 0, 192, 512, 768,
  1024, 1280): the 13 HUD pens' (bank, entry), LOW's writes in m2f's line order (min slack 2-4), the bottom cells' two
  banks (part 0 the text's, part 1 the other: A [0,2], B [1,2], C [0,2], D [3,2], E [3,2], F [1,2]), the runs (56-64 B,
  LOW_MAX 66) and the pens' nibble tables; build/v9k/game2/m2k3.inc and m2k3_low.json.
- mkv9map2.py: the BLANK restores every entry any stretch writes (8 runs, 197 B; bank 2 entry 1 and bank 3's 1-15 new;
  bank 0's 14-15 at SC_MID_OFF 159, so scn_apply's write stays right); MIDL = MID; LOW = stretch A's run (boot value);
  V9_HPB2/3 = A's banks.
- v9ovf.asm (page 0, map 2 only, past M2JT): scn_chk2 finds the stretch from scn_key and, at a change, copies the new
  run into the LOW slot the interrupt does not read (M2_LOW0/M2_LOW1 in scn_tab's 240 B, free on map 2) through FAR33's
  m3_new, which also sets the cells' banks (MTO_HUDPB+2/3) and forces the 8 bottom blocks' rebuild (HUDL 0FFh, hud_ok 0);
  wadr2 sends a bottom cell's first row to FAR33's m3_cell (the pens remapped to the stretch's entries per part, the
  part's HUDM bit kept right); scroll_w2 switches mp_swo's operand to the new slot in the VI that shows the picture with
  the new cells (sw_pend, sw_new). st_cur, sw_pend, sw_new at M2K3V (17BAh). Page 0: 64 B left (177Ah-17B9h).
- v9draw.asm (FAR33): d3_m2k3 at FAR_AT+1800h (jp m3_new, jp m3_cell), the code and m2k3.inc; FAR33 7,296 B.
- Checks: m2k_caps.py --low (LOW line by line as bandw writes it, the stretch found from the bands; the HUD's pixels
  checked through the stretch's pens; the shown table's HUD count, not the RAM's); m2k_hooks.tcl stK_J dumps
  (::m2k3_stpc, ::m2k3_stj); m2k3_probe.tcl (a stretch change's times); zcost.py class m2k3; stublint knows m2k3.inc.

**Verified (V):**
- **V [M2K3]:** zcost against bf2543bd (main's test 44): banks 16 (V9H2), 57 (FAR31: map 2's code past M2JT, 354 B) and
  59 (FAR33: m2k3's part, 719 B) differ; FAR30, the code and FAR2 equal; 0 bytes outside the classes. m2d_sites: map
  1's 53 sites equal. The MT 84 of 86 B (no new site).
- **V [M2K3]:** map 2, m2clear on the FS-A1GT (147 dumps) and m2clears on the FS-A1ST (147 dumps), to the clear: 0 of
  365,342 character pixels differ (54,652 in bank 1), 0 of 254,513 HUD pixels, on every band; the stretch found in
  every dump (A 12, B 20, C 18, D 16, E 18, F 63); the cut frames' pixel changes 0.
- **V [M2K3]:** the switches frame by frame (a5, 12 frames from each stretch's request, 77 dumps): A->B between frames 7
  and 8, B->C, C->D and E->F between 8 and 9, D->E between 9 and 10; every frame 0 HUD and 0 character pixels differ:
  the cells and LOW change in the same blank.
- **V [M2K3]:** a stretch change's picture is held: from scn_chk2's request to LOW's switch 144-176 ms (8.6-10.6 frames,
  against about 2.2 a picture); its 16 bottom cells cost m3_cell 81-87 ms (3.6-9.9 ms each, from ROM) and map 1's path
  (hud_cells, cell_vram) 35-38 ms. Five holds on the course (s 192, 512, 768, 1024, 1280); at 512 and 768 the cut waits
  for the same picture (old scene with the old picture: 0 pixel changes).
- **V [M2K3]:** map 1: TLC 0 ticks differ (3 plays), frames 3,041 = 3,041; TLE 0 and 0 ticks, frames 6,026 and 5,041
  equal (against m2k2's b1); KRGF (a session's first course) against m2g's b2: every log equal but 3 stack samples in
  k4f_log; idle 110 s from power-on, FS-A1GT and FS-A1ST, against m2k2's a2: equal but 2 and 1 stack samples; the
  poison build maps bank 253 only at PC AF06h in bank 42 (lab2, idles, tle), the product's idle and idles 0.
- **V [M2K3]:** banklint 0, ramlint 0 new overlaps, stublint, renderlint PASS; make test 206 OK, 16 skipped; make rom
  gives 3eb797ef again.

**Inferred (I):**
- **I [M2K3]:** the hold is the one defect left: the 16 cells in one picture. Its fix: build the next stretch's bottom
  cells into their hidden phase over the pictures before the boundary (one or two blocks a picture, from a faster
  remap in page 0 or with zero bytes skipped), then flip the 8 blocks and switch LOW in one blank; a block that map 1's
  hud_cells rebuilds meanwhile falls back to today's rebuild.
- **I [M2K3]:** ENEMY (pen 12) shows only in F (b_on is set by the van at camera x 1280), so E leaves it out; if a later
  step shows ENEMY earlier, E needs a pen-12 entry (a third bank for block 14 in m2f's list).

**Decisions (the user's delegation, map 1's precedent):**
- E drops pen 12 (precedent: map 1's HUD shows ENEMY only with the boss, K3 lists).
- Part 0 takes the text's bank, part 1 the other; two banks a stretch (map 1: two cells a block, banks 0 and 1).
- The BLANK restores every stretch's entries (map 1's TM2E: the blank restores what the bands write).
- The new run goes into the slot the interrupt does not read and switches with the picture (map 1's K4c: a scene's
  colours with its first picture).

## M2H (2026-12-13): map 2's characters without the MSX2 edition's caps; map 1 at zero cost; no test ROM

m2h's report: build/archive/m2h/m2h.md. Courses from the lab2 start against MAME m2n (the clear) and m2q (the quiet
course), with m2c_ana.py --records, on the build 7f0b4d7a (FS-A1GT and FS-A1ST).

**Verified (V):**
- **V [M2H]:** the RAM on map 2: 15 crowd slots (cur_slot 8-22): 9 at XS_B2 (C760h-C8D0h) and 6 at XS_BB (page 0,
  0004h-00F9h, map 1's K3r run); a second slot H, H2_BLK C079h-C0A1h (after PCQ), with h_rec2 C8E0h and tk_new C8E1h;
  the passengers' marks PS_X C8D1h-C8DFh. ramlint: 0 new overlaps (RBV 0 and 1, with --m6 --m7).
- **V [M2H]:** records held (made after due): 0 in the clear course (m2c: 12, the longest 29 by 253 ticks and 28 by 245),
  0 in the quiet course and 0 on the FS-A1ST. Characters MAME has and the port never made: none in the clear course
  (m2c: 66), and in the quiet course only 68 and 69, the van's riders (m2c: 42, 43, 45, 46, 50, 51, 61, 62, 63, 66).
- **V [M2H]:** records that MAME makes on one tick are made on one tick: 45-46, 49-51, 54-55, 61-63 and 65-66, each 8
  ticks after MAME's, as the course's T is (1202 against 1194). None comes 32 ticks after another.
- **V [M2H]:** the van's eight passengers come at S + 41 + 33n (MAME S + 40 + 33n), 1819-2050 in the clear course (m2c:
  +32 to +476, one at a time through the street slot). The clear comes at 2121 (MAME 2082, m2c 2541); FL_CLEAR at 2399
  (m2c 2818).
- **V [M2H]:** the van is made at T + 185 (1387; MAME T + 63, m2c T + 84). Its set-up's background job (ex_job 20) ran
  1229-1354 (125 ticks) in the clear course and 1024-1118 in the quiet one, which ends before it is done; in m2c's
  runs it ran 31-33 ticks.
- **V [M2H]:** the pace: the slowest 5 s window is 29.4 ticks a second (clear) and 29.6 (quiet), against MAME's 28.72.
- **V [M2H]:** pictures with a line over 16 sprites: clear course C 1.1 % of 181 and E 4.1 % of 145 (at most 17 and 18
  on a line); quiet course B 10.3 % of 117 (at most 23); 0 elsewhere.
- **V [M2H]:** the way down with MAME's keys: RoboCop leaves y 480 at tick 523 (MAME 518), and cam_y leaves 256 at 524
  (519). His walking step (2 px a tick) and his fall's curve match tick by tick. His x is 2-4 px behind MAME's
  throughout the walk: the port moves on the tick after an R that follows a D.
- **V [M2H]:** map 1 at zero cost (7f0b4d7a):
  - bytes: zcost.py finds 0 bytes outside the sites, and m2h_zcost finds 0 outside m2h's hooks (36 B), tails and the
    overlay;
  - m2h_cov's 22 sites all count 0 in krgf, tlc, tle, idle, idles and the poison idles and tle, and 556,735 in lab2;
  - TLC: 1,453 ticks with 0 differing, and 3,041 = 3,041 frames;
  - TLE: 2,761 and 2,296 ticks with 0 differing, and 6,026 and 5,041 frames equal;
  - KRGF (the first course), idle and idles: 0 logs differ beyond times and stack samples;
  - the poison check matches the known result.
- **V [M2H]:** one PC outside m2h's code wrote H2_BLK's bytes on map 2. That PC is A858h, seen in the clear courses
  (which run past the clear) and not in the quiet one. No far unit has an instruction there that writes C079h-C0A1h.

**Inferred (I):**
- **I [M2H]:** the van's set-up is slower because its job steps in the tick's idle time (feed_step; x_vb_feed declines
  the pump's calls), and the uncapped crowd takes more of each tick. m2j owns the set-up.
- **I [M2H]:** the write at A858h comes from RAM code at A000h (a set-up's) after the clear. H2 is never live in these
  courses, since the pairs never overlap in MAME's runs.
- **I [M2H]:** the way down's +5 comes from RoboCop's shared walking logic (map 1's, which is closed). m2e's -8 was
  measured with the capped crowd.

**Decisions (the user's delegation of 2026-12-12, by map 1's precedents):**
- D1, 15 crowd slots. Precedent: K3r's second run (plan E7).
- D2, a free crowd slot takes queue 0's head of any type but the taker ($03), records 68-77 included, else queue 1's
  head. Precedent: K2a/K2b/K3l/K4j and the arcade's first free object.
- D3, the taker is made at once in the street slot, and its actor moves to a free crowd slot. Precedent: map 4's
  q_park (F7j).
- D4, on map 2 h_on stays 0, and h_rec is FFh while she runs. Precedent: the user's 2026-12-02 rule.
- D5, a second slot H for an overlapping pair, its spawn waiting for her taker's first ticks (tk_new). It is map 2's
  only: hq_put keeps h_rec on maps 3-7.
- D6, the passengers go in crowd slots with their way-out ticks (PS_X), and the clear waits for them (vue_x), as
  vu_end waits on VN_PS. Precedent: the arcade's S + 40 + 33n.
- D7, the van's set-up is m2j's.
- D8, the way down's +5 stays as it is (map 1's logic).

## M2K4 (2026-12-13): map 2's stretch changes without a held picture: the bottom blocks built ahead, flipped with LOW in one blank; no test ROM
Report: build/archive/m2k4/m2k4.md. Branch m2k4 (from main's c5a0ef4), commits ac065ba (the code), c1d5229 (the checks)
and the ledger's. ROM 2971529f (not sent); poison build f3468389.

**Built:**
- v9ovf.asm (page 0, map 2 only, past M2JT): m2rm at M2JT+27 (15CBh) remaps CELLBUF's 128 B through two nibble tables
  in one page (H the page, C the high nibbles', B the low's), zero bytes skipped, and returns the cell's OR. scn_chk2
  hands the stretch and s to FAR33's m4_chk every picture (the slot choice, sw_new and sw_pend moved there); wd2h calls
  m3_cell. Page 0's code ends at 1782h: 56 B left (1782h-17B9h).
- v9ram.inc: M4V at M2_LOW1+66 (0EADh, in scn_tab's 240 B, free on map 2): pb_st (the stretch the blocks are built
  for), pb_v (the blocks built), sw_fl (the blocks flipped in this picture), pb_m (their HUDM masks, 8 B), scratch;
  21 B, 87 B left before scn_key. M4_AHEAD 160.
- v9draw.asm (FAR33, d3_m2k3 at B800h: jp m4_chk, jp m3_cell):
  - m4_pre: while the next stretch starts within 160 of s, one bottom block a picture is built into its hidden phase
    with the next stretch's banks and pens (m4_blk: both parts, CELLBUF remapped by m2rm, 16 rows each through wadr's
    page 0 entry, M2_WADR 0148h, so wadr2's site is not taken).
  - m4_chk at a change: st_cur, sw_new, m3_new (the run and the cells' banks). The built blocks flip (HUDP, HUDM from
    pb_m); a block not built whose glyphs are known is built now (m4_blk); unknown glyphs (0FFh, a round's start) take
    map 1's whole path as in m2k3 (hud_ok 0). m4_hud then rebuilds the HUD's SAT part, line counts and hud_n exactly
    as hs_build, hud_put, put_raw2 and put_raw do. sw_pend: LOW switches in the blank that shows that picture.
  - m3_cell (map 1's path for a bottom cell): clears the block's pb_v bit (map 1's path changed it: built ahead again
    the next picture); for a block flipped in this picture it writes into the hidden phase and restores HUDP (the
    shown phase is never written).
  - m2k3_low.py: m2k3_from (each stretch's first s); the nibble tables 64-aligned (each stretch's in one page).
  - FAR33 7,936 B as placed: the drawers' room below B800h unchanged (4,737 B), m2k3's and m2k4's part B800h-BEFFh,
    256 B left above.
- Checks (tools/v9k/m2k4): m2k4_sw.py (the frames of the pictures at each change against the 5 before and 5 after),
  m2k4_cmp.py (the same places across builds), m2k4_parts.py (a picture's parts: head, HUD, rest; blocks built
  ahead, cells by map 1's path), m2k4_frames.py (the old and new stretch's frames), m2k4_probe.tcl.

**Verified (V):**
- **V [M2K4]:** zcost against 3eb797ef (main's c5a0ef4): banks 57 (FAR31: map 2's page 0, 442 B) and 59 (FAR33:
  m2k3's part, 1,428 B) differ; FAR30, the code and FAR2 equal; 0 bytes outside the classes. m2d_sites: map 1's 53
  sites equal. The MT 84 of 86 B (no new site).
- **V [M2K4]:** no picture is held at a stretch change. m2clear on the FS-A1GT and m2clears on the FS-A1ST give the
  same figures: the switch pictures take 2.94, 3.06, 2.00, 4.38 and 7.01 frames (s 192, 512, 768, 1024, 1280), against
  the most of the 5 pictures before and 5 after 4.24, 4.15, 3.03, 4.66 and 7.13. m2k3: 10.5, 9.8, 9.5, 12.2, 13.1;
  m2k2 (no switch work) at the same places 2.8, 2.7, 1.6, 4.1, 4.2. Course: median 2.01 frames a picture, p90 3.19.
- **V [M2K4]:** the switch pictures' HUD part 0.8-1.1 ms, but E->F's 17.5 ms: there a hit changed block 16 (POWER's
  end) in the switch picture itself, so map 1's path rebuilt it, redirected into the hidden phase (once in the run).
  A block built ahead costs about 7.45 ms; m3_cell 1.76 ms a cell (median; m2k3 4.3-5.3 ms). In m2clear 51 blocks
  were built ahead and 486 bottom cells went by map 1's path.
- **V [M2K4]:** colours. m2clear (FS-A1GT, 187 dumps): 0 of 477,350 character pixels and 0 of 317,805 HUD pixels
  differ; m2clears (FS-A1ST): 0 and 0. The band-entry check flags only the cut frames, with 0 pixels differing. The
  changes frame by frame (12 frames each, both machines): A->B, B->C and C->D show the old run in frame 0 only, D->E
  and E->F in frames 0-2 (m2k3: 8-10 frames); every frame 0 character and 0 HUD pixels differ.
- **V [M2K4]:** the pace by 5 s window against MAME m2n: 29.6-30.2 ticks/s in every window from 5 s on (m2k3
  29.4-30.2; MAME 20.29-28.72); the first window 11.60 (m2k3 11.40, MAME 22.06: the round's start, no change there);
  the course 28.99 (m2k3 28.90).
- **V [M2K4]:** map 1: TLC 0 ticks differ, frames 3,041 = 3,041; TLE 0 and 0 ticks, frames 6,026 and 5,041 (against
  m2k2's b1); KRGF (a session's first course) equal to m2k3's b1 beyond stack samples, and against m2g's b2 the same 3
  stack samples as m2k3's; idle from power-on, FS-A1GT and FS-A1ST, equal to m2k3's a2 beyond stack samples; the
  poison build maps bank 253 only at PC AF06h in bank 42 (lab2, idles, tle), the product's idle and idles 0.
- **V [M2K4]:** banklint 0 (29 far units), ramlint 0 new overlaps, stublint, renderlint PASS; make test 206 OK, 16
  skipped; make rom gives 2971529f again.
- **V [M2K4]:** a lane's done file comes before openMSX flushes its last course's tl.txt: TLE compared before the
  shutdown showed one tick differing (the log cut at a 4 KiB boundary), 0 after it. Compare after the shutdown.

**Inferred (I):**
- **I [M2K4]:** the camera never goes back within round 2 (22 course logs), so blocks are built toward the next
  stretch only; a change no block was built for (none seen) builds the known blocks at the change (at most 5 blocks
  shown, about 37 ms), and unknown glyphs take map 1's path, as m2k3.
- **I [M2K4]:** with the camera at most 9 px a tick (6 seen), 160 gives 17 pictures or more for the 5 non-empty
  blocks. A block that map 1's path changes in that span is built ahead again the next picture: before s 1280 hits
  did so in the 3 pictures before the change (and the change built it once more), within those pictures' own costs.
- **I [M2K4]:** (the code) scn_chk2 sets st_cur to 0FFh whenever scn_cur is 0FFh (ovf_round, a round's start; m2k3),
  so a round's first picture takes the change's path with no block counted as built, and pb_v, pb_st are reset
  there; m4_chk runs before the HUD in every picture (scn_chk2 has no other exit) and clears sw_fl first, so the
  power-on RAM or map 1's scn_tab in that room is never read as m2k4's state.

**Decisions (the user's delegation, map 1's precedent):**
- FAR33's own builder (m4_blk) builds the blocks ahead, not map 1's hud_cells through fx_far: hud_cells has no fixed
  entry (its address differs between builds) and an entry in FAR30 would move map 1's bytes (m2k2 and m2k3: map 2's
  code reached only through sites and M2JT, map 1's bytes unchanged).
- The remap runs in page 0 RAM (m2k2's wadr2: map 2's per-row work in page 0's map-2 code).
- The variables in scn_tab's room past the LOW slots (m2k3: LOW's two slots there, map 2's own RAM).
- The cells, their SAT entries and LOW change in one blank; m4_hud rebuilds the HUD's SAT part with the flip
  (K4c: a scene's colours with its first picture; TM2E: the blank restores what the bands write).
- The work is spread one block a picture before the change (map 1's ED-209: its cell loader spreads the cells over
  many ticks, partly in wait_tick's idle time, not in one picture).
- A block flipped in the picture that map 1's path then rebuilds is written into the hidden phase (map 1's HUD: two
  phases, the shown one never written; zero glitches).

## M2H2 (2026-12-13): map 2's logic, second round (m2h's merged build checked, H2_BLK, new life, b11, b16); no test ROM

m2h2's report: build/archive/m2h2/m2h2.md. The merged build 123a6da6 (main after m2h, m2k3) and m2h2's final build
6954a18a, on the FS-A1GT and the FS-A1ST, with the lab2 courses against MAME m2n (the clear) and m2q (the quiet course).

**Verified (V):**
- **V [M2H2]:** map 1 at zero cost, the same on 123a6da6 and 6954a18a: m2h_cov's sites (22, then 27 with m2h2's six)
  count 0 in krgf, tlc, tle, idle and idles, and in the poison idles and tle; TLC 1,453 ticks (two plays) with 0
  differing and 3,041 = 3,041 frames; TLE 2,761 and 2,296 ticks with 0 differing, 6,026 and 5,041 frames equal; KRGF
  (the session's first course), idle (110 s) and idles: every log equal but 3, 2 and 1 stack samples; the poison
  build maps its poison bank once, the known map at PC AF06h in bank 42 at power-on. m2h2_zcost: 0 bytes outside
  m2h's and m2h2's hooks (44 B), tails (406 B) and the overlay (388 B).
- **V [M2H2]:** map 2 on both machines, both builds: records held 0, none lost in the clear courses; in the quiet ones
  only 68 and 69 (the van's riders, the course ends first). m2k_caps (--top 32 --low): 0 differing character pixels
  and 0 HUD pixels in every dump (final: 140 dumps, 366,876 and 238,649 pixels; 139 dumps, 368,042 and 236,662 on the
  FS-A1ST); band entries differ only in the cut frames, as m2k3's (cut1's swap changes 0 pixels).
- **V [M2H2]:** H2_BLK (C079h-C0A1h) is written outside m2h's code only by the BIOS's RAM test at power-on (7D62h,
  7D65h), by the restart's clear (A858h, FAR29 x_rs_clr's ldir at A857h, bank 55: C000h-F37Fh zeroed, h_rec2 too) at
  power-on, after FL_CLEAR and after the game over, and by map 1's set-up on a new game (A6DFh, FAR2). None while map
  2's slot H lives.
- **V [M2H2]:** a new life on map 2 (the lifeclr course): deaths at 84 (h_rec FFh) and 1991 (a passenger out), new
  lives at 130 and 2032 with h_rec, h_rec2, tk_new and PS_X as the play left them; the clear comes (0 held, none
  lost). A game over on map 2 (401) goes to the front and a new game on map 1 (round 1, 3 lives), where m2h's and
  m2h2's map 2 sites count nothing over 985 ticks.
- **V [M2H2]:** b11, the motorcycle's kill: the port's second explosion comes at D + 2 and the wheels at D + 11, with
  $25 at D, D + 2 and D + 11, as MAME's (m2n: D 1012; explosions at D, D + 2 and D + 11, wheels at D + 11). The kill
  itself: the port's at 971 in the clear course (987 in lifeclr), three of his shots mid-jump; MAME's at 1012, the
  motorcycle riding into him (energy 40 to 34) after its jump took his shots at 968.
- **V [M2H2]:** b16: his shots' last place before they are freed, from the camera: the most dx is 302-304 for each
  weapon, none over 304, in the port as in MAME (weapon 2: 30 shots, dx 3-304, 20 past 263; MAME 29, dx 3-302, 20 past
  263). Before m2h2, maps 2-7 freed them past camera + 263.
- **V [M2H2]:** the van comes later on 6954a18a: T + 341, T + 338 and T + 249 (clear, clear on the FS-A1ST, lifeclr)
  against T + 191, T + 187 and T + 189 on 123a6da6, and T + 314 on a variant with b16 off. Its set-up's background job
  (ex_job 20) waited for column jobs until T + 49 and took 121 steps on 121 of 255 ticks; on 123a6da6 it started at
  T + 10 and took its 121 steps on 84 of 145 ticks.

**Inferred (I):**
- **I [M2H2]:** the van's later set-up comes from the time m2h2's map 2 code takes every tick (x_sd_tk2's check of 16
  slots, the shots' bounds through FAR6), since the set-up's steps run in the tick's leftover (M2H's I). The cost
  itself was not measured.
- **I [M2H2]:** the motorcycle's kill mid-jump comes from the course (b16's shots reach it; the merged build's and the
  variant's motorcycle was never killed), not from m2h2's code after the kill.

**Decisions (the user's delegation of 2026-12-12, by map 1's precedents):**
- D1, H2_BLK stays where m2h put it: its other writers never run while it lives. Precedent: m2h's layout.
- D2, msx2.md's "the motorcycle's kill" is b11 (x_ex7's three explosions): one item.
- D3, b11 on map 2: FAR6's solids tick (after en_update) finds x_ex7's explosion at its third tick in the street slot
  or a crowd slot and makes the second one in a free crowd slot, with $25, as map 1's x7_two does in XS_B1.
  Precedent: map 1's x7_two and the arcade's first free object.
- D4, b16 on map 2 only: maps 3-7 keep their bounds. Precedent: K3n (map 1's shot_offscreen) and one map at a time.
- D5, renderlint's FIX names map 2's crowd loop the logic's, and it calls pump by its name. Precedent: map 1's loop.
- D6, b14 (the crate's flash) is not built: the step's budget. Its MAME facts are in the report.
- D7, the van's later set-up stays with m2j. Precedent: M2H's D7.

## M2I (2026-12-13): map 2's objects, part 1: the hit flash, XS_BB's crowd, the hostages, list 4; no test ROM

Report: build/archive/m2i/m2i.md. Product ROM 49f98453 (not sent). Commits add1ee3, f9fa308, 97fbaf8 and this section.

**Verified (V):**
- **V [M2I]:** the arcade's flash. obj_draw $7ABA at $7BBC draws every piece in palette 15 while +$2B is set.
  Otherwise each piece uses its own palette, or +$13 when its own is 15. MAME's lists show palette 15 at T and T+1.
- **V [M2I]:** the cause of the own-colour flashes on map 2.
  - tools/enemy_frames.py:97 (`obj_pal if pal == 15 else pal`) and tools/v9k/m2f/m2f_gen.py:222-228 (flash records with
    opal 15) kept the fixed-palette pieces of $03, $09, $11 and $1D in their own palettes.
  - MAME draws them in palette 15 ($03 at 102-103, $09 at 407-408, $11 at 339-340, $1D at 1955-1956).
- **V [M2I]:** the fix, ETYPE bit 5 (GREEN_FIX).
  - m2_om8 sets G_ON; put_s2 calls FAR33 d3_green, which makes a green copy of the cell through cell_send's remap
    (GT1, GT3).
  - The renderer's choice equals en_flash in every picture: 0 wrong of 1,773, 1,857, 730 and 729 (clear and quiet,
    FS-A1GT and FS-A1ST).
- **V [M2I]:** d3_scl2 (from sat_close2) draws XS_BB's 6 slots and H_BLK and H2_BLK, then list 4 in front of layer A.
  - List 4 is the $0E queued by m2_om8, then msx/boom.asm's explosion at its world y.
  - obj_boom's map 2 rows are FFFFh. v9_miss is 0 in the four courses.
  - The boom at 250: x 127-143 against MAME's 142; its bottom at line 193 against 195.
- **V [M2I]:** map 1 at zero cost.
  - zcost against fe8a146: 0 bytes outside the classes; FAR31 437 B (map2) and FAR33 3,281 B (m2k3); m2d_sites
    unchanged.
  - TLC: 0 ticks, 3,041 frames. TLE: 0 and 0 ticks, 6,026 and 5,041 frames.
  - KRGF equals m2k4's to the byte. The idle path (both machines) equals m2k4's.
  - The 7 new routines run 0 times on map 1 in KRGF, TLC, TLE, idle, idles, and the poison build's lab2, idles and tle.
    lab2's map 2 part counts them (put_s2 391,210).
  - The poison bank is mapped only at AF06h in bank 42.
- **V [M2I]:** colours, records and pace.
  - m2k_caps `--top 32 --low`: 0 character and 0 HUD pixels in every dump of the four courses.
  - Records: 62/62 and 54/54 made in both, 0 held.
  - Pace from 5 s: 29.4-30.4 ticks/s; the whole ST clear course 28.85, main's 28.89.
- **V [M2I]:** m2k4_sw on the ST clear course marks switch 1's picture HELD: 5.40 frames against 4.92. Main's fe8a146
  holds it too (5.33 against 4.92), and also switch 4 (4.57 against 4.16), with its blocks built at the same ticks.
- **V [M2I]:** map 1's flash, for the known differences only. mkv9game.py:437-449 flashes a type only through its
  palette-15 pieces: $1D never flashes, and mixed types flash in part. MAME m1 flashes 02, 05, 1D, 1E (not green), 2B
  and 2C.

**Inferred (I):**
- **I [M2I]:** switch 1's held picture comes from m2h2's crowds, which make the pictures around it heavier. m2i adds
  0.07 frames there.
- **I [M2I]:** the port's flashes that MAME does not show within 3 ticks (20 of 33 on the GT) come from the fights'
  drift.
- **I [M2I]:** the taker ($03) is missing because tk_first sets en_hid (far6.asm:156), and the V9990 renderer has no
  drawing for him. Read from the source, not traced.

**Decisions (the user's delegation of 2026-12-12, by map 1's precedents):**
- D1, green copies at run time (cells ahead: 25.6 KB against 16 KB free). Precedent: m2k's hc_rm remap in wadr2.
- D2, GREEN_FIX $03, $09, $11, $1D. Precedent: the arcade's $7BBC rule.
- D3, obj_boom's map 2 rows emptied, no site (the MT's 2 bytes kept). Precedent: mkv9map2.py's ENTAB.
- D4, list 4 in front of layer A. Precedent: the arcade's list order and map 1's obj_boom.
- D5, d3_m2k3 at FAR_AT+0C00h. Precedent: m2k3's class by its label.
- D6, map 1's flash fault is reported only. Precedent: "closed map: no new steps" (the user, 2026-12-12).
- D7, G_RAM in KEYMAP's tail past map 2's keys (2BE0h-2EFFh, cleared at round start). Precedent: M2JT's page-0 tables.
- Open, in order: 4 (the taker and HELP), 5 (props and solids, the car and its light), 6 (T10), 7 (ovr rows),
  8 (props in layer A), 9 (the V9958 couplings).

## M2R (2026-12-13): the round's change on the V9990: map 1's clear into round 2 by play, map 2's end, D4's start; no test ROM

The report: build/archive/m2r/m2r.md. FAR34 (msx/v9k/v9text.asm, 877 B) types the round's clear text on the V9990 (T,
layer A's own patterns as a bitmap), adds the points at its end, and from map 1 sets map 2 (v9_mapset(2) through
FAR30's free slot) in the black, types round 2's intro while map 2's store keys load, then restarts into round 2 with
st_carry and the energy carried (fl_rs: restart's steps and x_rs_clr's mode-2 clear, then rs_det). msx/rtext.asm's V9K
parts type into the V9990; msx/far2.asm's xfg_v0 calls FAR34; D4 (test ROMs) in msx/gameinit_far.asm.

**Verified (V):**
- **V [M2R]:** KRGF's pilot (seed 41) clears map 1 at tick 2,659 (138.2578 s) on the GT and the ST, then plays round 2
  to 450 s on both; every VBL's state of the change (1,500 VBLs) equal on both but the sampled bank.
- **V [M2R]:** frames from the closing's start (the texts typed whole): closing 0-88, clear text 94-142, its cursor to
  238, black 239-254, intro 256-301, its cursor to 397, black 398-434, READY? 435. The arcade with D3: 0-63, 69-117,
  213, 215-227, 228-273, 369, none, 370.
- **V [M2R]:** +10,000 when the clear text ends (5,900 -> 15,900); lives 3 and energy 40/40 carried.
- **V [M2R]:** no V9958 port write from m2r's code (watchpoint 98h-9Bh by PC, fl_go to the course's end).
- **V [M2R]:** zcost against 49f98453: FAR30 5 B (FAR_AT+30's slot) and FAR2 32 B (xfg_v0) besides FAR7, FAR9 and
  FAR34; far31, far33, code none. m2r's routines run 0 times on map 1 before its clear (KRGF's first 2,659 ticks, TLC, TLE's first play, idle and idles on both machines).
- **V [M2R]:** TLC: 0 ticks differ from 0d893567 (1,453 + 1,453); TLE: play 1 0 of 2,761 (to map 1's clear), its play 2
  is round 2 now (the old build's new game); idle and idles: every common log equal.
- **V [M2R]:** D4 at x_game_init (0.36 s after the front's end): round 2's set-up at 40.58 s as the lab's, ticks to
  200 s; the product with D4 off byte-equal (the D4 build differs in FAR2 only).
- **V [M2R]:** map 2's end: its text typed whole ("ROBOCOP upholds the law. / Order is maintained. / BONUS 20000 /
  Standby for next call."); by play (KRGF's pilot, E070h at 1 every 5 s on map 2) the front 4.5 s after fl_go.
- **V [M2R]:** a new life on map 2 (lab life): lives 3 -> 2, play on; its closing and opening red and mixed (map 1's
  shutters, FAR30). A game over on map 2: the front 6.7 s after the death. No hang in either.
- **V [M2R]:** the poison build into round 2 by play: the poison bank only at AF06h in bank 42, the guard's 254 at
  410Ch (rom_guard). Lints and make test pass. Product 6a5dba09, D4 317d309a.
- **V [M2R]:** before the fix, the black phases showed map 2's entry 17 (red, (24,3,1)) as the backdrop: R#15 = 0.
- **V [M2R]:** D4 asked at v9b_fend (map 2 as v9_mreq at the front's end) stalled the start (no tick from 38 s).
- **V [M2R]:** round 2's opening by play uses map 1's v9b_open: READY? over map 2's entry 1 (dark olive) and an opening
  of mixed columns; the lab's start shows the same.
- **V [M2R]:** round 2's ticks: none from its first (146.0 s) to 148.6 s (READY?, opening), 26.4 a second to 154 s,
  11.6 from 153 to 157.5 s (the first scroll), then 30; its first 5 s: 13.4 a second (lab 11.60, MAME 22.06).

**Inferred (I):**
- **I [M2R]:** the closing's 88 frames (arcade 63) are v9b_eclose's own (map 1's, unchanged); every later frame carries
  the +25.
- **I [M2R]:** D4's stall at v9b_fend: v9_init with map 2 asked and only the front's keys (VS_KF); 1,024 maps of bank 0
  at 8000h and A000h. Not traced further.

**Decisions (the user's delegation of 2026-12-12, by map 1's precedents):**
- D1, T a layer A bitmap. Precedent: TM3C's D. D2, the code in FAR34 (FAR7: 21 B free under B800h). Precedent: the
  Pico+ rule. D3, fl_rs bypasses x_rs_clr (byte-identical). Precedent: map 1 at zero cost. D4, v9_mapset(2) through
  FAR30's free slot, r0_stload on a RET meanwhile. Precedent: M2JT's page-0 tables. D5, the V9990's interrupts off,
  vbl_count's pace. Precedent: x_flow_go's shutdown (K10a). D6, map 2's end: text, points, the front. Precedent: T4.
  D7, D4 at x_game_init (the lab's place). Precedent: m2a's lab2. D8, R#15 = 0. Precedent: the play's backdrop.
- Open, in order: 1 map 2's opening, new life, CONTINUE and game over pictures (a map-2 path beside FAR30's map-1
  shutters); 2 D4's intro; 3 MAME's pictures side by side; 4 map 2's end against MAME; 5 the new game on map 1 after a
  map-2 game by tick.

## M2I2 (2026-12-13): map 2's objects, part 2: the taker and HELP, the solids, the ITEM marker, the bars, weapon 2's shot; no test ROM

The step's report: build/archive/m2i2/m2i2.md. Product ROM `make rom TAG=44` a3377baa (not sent).

**Verified (V):**
- **V [M2I2]:** FAR33's d3_scl2 draws the new objects after H2_BLK, from the logic's state only: ds_tk (the taker $03
  from sl_blk's two street slots through os_one, en_hid 0 and his flash for that call), ds_sol (the bars $11 in their
  +$13 12 set, the crates, drums and pickups, the ITEM marker, the flying drum $E/$F), ds_w2 (weapon 2's shot, its
  entries moved to the HUD's end, where obj_shots puts the others) and, in list 4, ds_help (the HELP bubble while the
  hostage's en_land is set). FAR33 6,033 B of 8,192.
- **V [M2I2]:** the taker had no picture because his spawn record's +$1E is 1 (build/rom/spawn2.bin records 3 and 42,
  byte 12) and map 2's ENTAB held his pictures as kind 0 only; mkv9map2.py now gives kinds 1-2 kind 0's records.
- **V [M2I2]:** the bar's records are its +$13 12 set (pv 1, ENTAB 2444 on); its pv 0 set is empty. MAME m2n shows the
  bar in palette 12 from tick 261, palette 15 only at 339-340 (its 2-tick hit flash, left out by the logic).
- **V [M2I2]:** m2f's fit loses two solid colours: weapon 2's pickup's red tip (palette 7 pen 4, (28,0,4) shown as bank
  2's (15,9,4), dE 61) and crate 6's green frame (palette 6 pen 13, (0,15,0) as bank 3's (11,11,4), dE 46). MAME m2n's
  palettes 6 and 7 are the same at ticks 40-1600. Overlay pieces (bank 1 entry 1, bank 2 entry 7: dE 13) bring them back.
- **V [M2I2]:** against MAME m2n/m2q (m2i2_objchk.py, both machines): the taker in every picture MAME has him, with his
  hostage (105 of 114 pictures; the rest his death after the logic's fourth hit), place median 2 px; his flash in the
  pictures of the hit's two ticks; the bubble at 101-110 and 114-117 (MAME 101-111, 114-123); the solids near the
  screen within 1-3 ticks of MAME; the flying drum at MAME's place every tick (dx, dy 0); weapon 2's shot median 0 px.
- **V [M2I2]:** map 1 at zero cost: zcost.py 0 bytes outside the map 2 classes; TLC 0 ticks differ, 3,041 frames each;
  TLE 0/0 ticks, 6,026 and 5,041 frames; KRGF and both idle paths equal but the stack samples (as m2i's); a TLC course
  with breakpoints on the 15 map 2 routines hits none, the lab2 course after it in the same session hits all.
- **V [M2I2]:** map 2's checks on both machines: records 62/62 clear (0 held); m2k_caps `--top 32 --low` 0 character and
  0 HUD pixels in every dump; the flash choices 0 bad; banklint, ramlint --m6 --m7, renderlint (+ self-test), stublint and
  206 unit tests pass.
- **V [M2I2]:** the picture rate (m2i2_rate.py, against m2i's courses of the same main): ST clear 21.71 -> 20.17
  pictures/s, GT clear 20.82 -> 20.47, ST quiet 18.04 -> 16.22; the logic's pace unchanged (28.8 ticks/s).
- **V [M2I2]:** m2k4_sw: switch 1's picture still HELD on both machines (5.40 frames against 5.01); the others OK.
- **V [M2I2]:** the quiet course's records 68-69 ($01, MAME tick 1030) come after the course's end (tick 1118) on both
  machines; m2i's build made them at 1117. Held 0 in both.
- **V [M2I2]:** krgf (cr5_kr.tcl) redefines k4f_arm: m2i_cov.tcl's breakpoints are not armed for the courses after it
  in the same session. m2i's b1 batch (krgf first) proved nothing for its tlc and tle.

**Inferred (I):**
- **I [M2I2]:** the ITEM marker's blink and steps come one tick before MAME's because cr_tk runs one ahead of the
  arcade's $FF800A (the logic's phase, not the renderer's).
- **I [M2I2]:** the rate's loss on the ST clear course is spread over the pictures with the new objects (the solids'
  windows lose 1.2-3.2 pictures/s); the 55-70 s windows lose more though they draw few new records, which points at the
  course's own drift after tick 110 (the van's record set 9 ticks later), not measured.

**Decisions (the user's delegation of 2026-12-12, by map 1's precedents):**
- D1, the taker through os_one with en_hid and en_flash set for that call only. Precedent: m2i's ds_h for the hostages.
- D2, his flash for the two ticks from tk_fl. Precedent: the arcade's palette 15 at T and T+1 (MAME m2n).
- D3, the solids behind every character. Precedent: solid_draw's list $FFAF16 (the back-most) and map 1's obj_crates.
- D4, the marker's blink by the logic's cr_tk (sd_mark's rule). Precedent: "draw what logic gives" (the brief).
- D5, weapon 2's shot at the HUD's end with the other shots. Precedent: v9_pic's obj_shots right after the HUD.
- D6, the bubble in list 4. Precedent: draw_04's list 4 and m2i's D4.
- D7, overlay pieces where a bank loses a solid's colour (dE over 25). Precedent: "never lose a colour" (2026-11-24).
- D8, the taker's kinds 1-2 as kind 0 in the data. Precedent: m2k's T10 fill of a set's missing pictures.
- Open, in order: weapon 2's HUD icon, the police car and its light, then items 3-7 (T10, ovr rows, props in layer A,
  the V9958 couplings, switch 1's held picture).

## M2R2 (2026-12-13): map 2's own shutters, backdrop and game over; D4's intro; no test ROM

Report: build/archive/m2r2/m2r2.md. Branch m2r2 from main d057a34.

**Verified:**
- Map 2's round opening, a new life's closing and opening, map 2's end's closing and its game over run in FAR34
  (msx/v9k/v9text.asm: m2_open, m2_lcl, m2_lopen, m2_eclose, m2_over), reached through page 0's jumps r0_pic,
  r0_mul16 and r0_round pointed at RTXRAM stubs (m2w, m2m, m2r: RTXRAM+31-63) by fl_hook at map 1's clear (fl_go,
  after fl_treg) or at D4's start, and pointed back by fl_unhk (the game over, map 2's end). FAR30's v9b_open,
  v9b_eclose, v9b_lclose and v9b_lopen are byte for byte main's: the product ROM differs from main's (a6b29089) in bank
  56 at BFB0h-BFF5h only (m2x_tab, 70 bytes, run only from FAR34) and in bank 60 (FAR34); zcost: 70 bytes "other",
  all m2x_tab.
- D (the closing's copy of layer A's view, names 2048 + 32 r + c on layer A's rows 28-54, SCAY 224) must not have
  names before layer A is switched to it: map 2's camera shows rows 28-54 (camy 292: rows 36-63). Main's order (names
  first) showed them on the play's view for 5 frames of a new life's closing (7 lines changed, rows 51 and 54). Now
  the names go in after the switch, row by row from the top (64 bytes about 0.14 ms a row; a row's 8 lines take
  0.51 ms), and come off right after the switch back, from the view's top row (m2_dclv).
- The backdrop: v9_round writes R#15 = 17 (map 1's black: bank 1's entry 1); on map 2 entry 17 is a red. The round's
  change showed a red display-off for 12 frames (410-421 of the change's dumps) and a red backdrop through the
  opening. m2_rnd (after v9_round, through r0_round) writes R#15 = 0 (map 2's black); m2_sh0 writes R#15 = 0 with
  the play's view after an opening (a new life's left m2_lcl's 5 for 35 frames).
- D's black is entry 5, (3,2,0), in every map-2 scene (bank 0 has no other black but entry 0, which is
  transparent on both layers); the backdrop is 5 while the display is off between a new life's closing and opening.
- By play (GT, m2rgo): round 2's opening black (display off) 398-421, D black with PLAYER 1 READY? from 422, the
  lines opened 508-565 each either D's black or the held picture; a new life's closing 0-72 (layer A on D at 10),
  display off 73-77, opening 78-155, the play's view and backdrop 0 at 156; the game over (GAME OVER 4 s on bank 0
  black), then the front's flow and a new game on map 1.

**Inferred:**
- A frame's dump taken while D's names are going in (the change's frame 10 of a new life: rows 50-54 still 0) is
  not what the V9990 shows: the rows are written from the blank on, ahead of the lines that show them.
- The dumps of these courses hold no band palettes (rg_dump9's bands): their HUD and sprite colours are the
  palette at the dump's moment, not the bands'; RoboCop's colours after the opening need m2k_hooks' dumps.

**Decisions (the user's delegation, 2026-12-12, by map 1's precedent):**
- D's black = entry 5. Precedent: map 1's VO_BLACK, the black of every band, the darkest pen the scene has.
- The hooks only from map 1's clear or D4's start (zero cost: m2a's sites rule; MT full).
- The backdrop entry 0 on map 2 (the play's black, as v9_irq's first upload sets it on map 1).
- Lane b3 (the final product, 8843369b): TLC 0 ticks differ, frames 3,041 equal; TLE play 1 0 of 2,761, frames
  6,026 equal; KRGF's keys and pictures equal for 2,659 lines (the clear), its log for 3,354; m2r2's routines 0 runs
  in TLC and idle, first after the clear in KRGF and TLE; the ST by play as the GT (m2_open 145.748 s, m2_lcl
  152.315, m2_lopen 153.611, m2_over 169.376); the poison build maps the poison bank only at AF06h (bank 42) and
  the guard's 254 at boot.
- Open, in order: a new life's opening shows the backdrop where the billboard prop is (C composed before it); the
  colours after an opening with band dumps (m2k_caps); D4's intro; map 2's end against r4n; a new game on map 1
  after map 2's game over by tick; CONTINUE and the name entry; the switch's race measured (emutime against VI).

## M2I3 (2026-12-13): map 2's objects, part 3: weapon 2's HUD icon, the police car and its light, the V9958 kept quiet; no test ROM

The step's report: build/archive/m2i3/m2i3.md. Product ROM `make rom TAG=44` 2e324607 (not sent).

**Verified (V):**
- **V [M2I3]:** MAME m2n/m2q give weapon 2 in round 2 ($306E/$306C over $306F/$306D: m2n from tick 400, m2q from 300);
  weapon 3 never; round 1 only weapons 0 and 1.
- **V [M2I3]:** weapon 2's icon is FAR33's m3_top: wadr2 sends the top group's blocks there (its old inline hc_rm is
  mt_rm now, page 0's 20 B left as a hole so wd2h keeps 1724h); while wp_cur is 2, block 9's part 0 is m3_wpi (128 B,
  tools/v9k/m2i3/m2i3_hud.py from the char ROM, MAME's palette and map 1's top-group colours) and hmask's bit 0 shows it.
  wpi_n (FAR30, map 1's data) is not changed, so no read watch was needed. MAME | V9990 at the icon: 0 pixels differ.
- **V [M2I3]:** the car's 15 cells took one more ROM bank (V9C7 244-248, V9P2 249-253: 255 of 256 banks hold data;
  docs/ROM_BUDGET.md); 4 records V9_CAR_BASE+0-3 (frame = the light's code $4DA/$4DB/$4DC/$4DB), map 2's SW_CAR run its
  6 swapped bank-3 entries.
- **V [M2I3]:** map 2's car reuses map 1's car path: FAR33's ds_car (from d3_scl3, after d3_scl2) adds its record while
  camxw < 295 + V9_CAR_X1 and sets car_nx; the line interrupt's car band at line 119 swaps the 6 entries, the blank puts
  them back. Its sprites take bit 5 (behind layer A), last in the SAT (behind every character: the arcade's list 1).
- **V [M2I3]:** car_vbl's cv_q writes map 1's 8 light names (layer A 7DB40h-7DBC2h, B 7EB42h-7EBC4h) on map 2 too; ds_car
  queues 8 override records (kc_ovr: the map's own names from the column ring, the bank v9_pbank + the MT's relative
  fcb/bcb, a kind-2 site) that ovr_write puts back in the same blank. A first build mapped the raw MT byte: code bytes
  as names (garbage at window x 0-15, lines 140-155); fixed. Every NT entry the rings hold equals V9P2's in every dump.
- **V [M2I3]:** the car against MAME m2n in four courses: 0 of 92,969 (ST clear dumps) car pixels in the wrong colour,
  place equal (zoomed at ticks 20-100), gone at camxw 338 as in MAME.
- **V [M2I3]:** the roof light's frame follows an_phase (map 1's rule, 4 ticks a frame): 20 of 44 dumps show MAME's
  frame. MAME holds $4DB for ticks 1-38 (the round's opening), then cycles $4DC, $4DB, $4DA, $4DB from tick 39, 2 ticks
  ahead of the port's.
- **V [M2I3]:** T10's filled slots never show in round 2: MAME m2n/m2q draw $04 only with +$13 9 and 10, kind 0, never
  flashing, and $1D only with +$13 8 and 10, kind 0; the filled slots are $04's +$13 12 and flash sets and both types'
  kinds 1-2.
- **V [M2I3]:** the props ($0A railings, $0B rubble: 13 in m2n, the same in m2q) spawn with every layer-A column of theirs
  past the window's right edge (18 px or more on the tick before) or below it; the 3 removed before a run's end go 510 px
  left of the camera. Layer A's static names (m2g) show each one exactly while MAME does.
- **V [M2I3]:** the canvas's override builder (ov_scen, map 1's NT_A rows) never runs on map 2 (0 calls of ov_ent and
  ovs8 in every map 2 course); map 2's only override records are the car's, with map 2's own names.
- **V [M2I3]:** the V9958 writes on map 2 were weapon 2's pictures for the MSX2 drawer (pvload_far.asm w2pv, FAR19, at
  map 2's start: 107 rows of 8 OUTIs and 97 address pairs; vram_ati is a V9K exit, so they landed in TEXT1's screen at
  the pointer's place). A V9K exit at w2v0 (2 bytes, w2v1 and all after it at their places) ends them; pvdp.asm's OUT and
  pieces.asm's pfw1/pq_van wrote nothing in any course. What tools/v9k/v9quiet.tcl still lists is the OPL4 monitor's (test
  builds only, MN1) and, in m2i2's quiet course only, rtext.asm's rta3 (FAR7, the round's texts).
- **V [M2I3]:** map 1 at zero cost: zcost against a6b29089 lists FAR31's wadr2 (class map2, 39 B), FAR33 (class m2k3,
  945 B), FAR19's 2 bytes at w2v0+4, FAR30's mp_banks+0Ah (map 2's row: V9P2 248 -> 249) and map 2's data banks. TLC, TLE
  play 1 and both idle paths equal to the merged main's (m2r2's b0); KRGF equal to map 1's clear (tick 2,659), the new
  round's set-up 9.7 ms shorter (the gate's skipped V9958 accesses). None of the new routines runs on map 1 (TLC), all
  but mt_wp and kc_full run on map 2 in the same session (lab2); mt_wp runs on the clear courses.
- **V [M2I3]:** TLE's play 2 (round 2 since m2r) against the merged main's: 2,449 ticks, 0 logic bytes differ; 5,700
  frames against 5,684.
- **V [M2I3]:** m2k4_sw on the final build: no switch picture held on either clear course (switch 1 5.73/5.72 frames
  against 6.01/6.02); on both quiet courses switch 1 is held (3.79 against 3.09; GT's switch 2 too, 8.25 against 8.08), as
  in m2i2's build (3.81 against 3.10). The quiet courses' switch 1 is the first picture with the new stretch's
  characters (the busiest line 10 -> 13-14 sprites at tick 142). On the clear courses the switch picture itself is no
  shorter than before (5.41 -> 5.73 frames): the rule passes because the picture after it takes 6.0 frames (5.0 before).
- **V [M2I3]:** TLE's play 2 by tick against the merged main's: round 2's set-up 10.5 ms shorter (the gate), +1.6 frames
  at its first picture, +2.0 while the camera scrolls past the car (ticks 64-84), +13.9 over ticks 108-2,449 (0.26 %).

**Inferred (I):**
- **I [M2I3]:** the switch picture's own work (m4_chk: m3_new's 66-byte copy, 8 flips, m4_hud) is about a tenth of a
  frame by its instructions; the held pictures come from the characters entering at the stretch's start (their first
  cells), which m2pf should measure.
- **I [M2I3]:** the +13.9 frames after the car are this step's per-picture work on map 2 (d3_scl3's camera test,
  m3_cell's dispatch, the top blocks' far calls); not split by measure (m2pf).

**Decisions (the user's delegation of 2026-12-12, by map 1's precedents):**
- D1, weapon 2's icon colours by K3b's nearest rule in the top group's entries (pen 5 (15,0,4) as entry 7 (11,0,0),
  dE 14.6, 2 px). Precedent: K3b's guards for the HUD.
- D2, wpi_n left as it is; the icon keyed on wp_cur in map 2's code. Precedent: map 1 at zero cost.
- D3, the car on map 1's car band (line 119) and bit-5 sprites last in the SAT. Precedent: D2 (L5)'s "bit-5 sprites" and
  K3p's band.
- D4, the light by an_phase. Precedent: K3k/K3p (map 1's car light).
- D5, no T10 records added. Precedent: m2i2's D8 (a set's slots the arcade never shows keep pv 0's).
- D6, no names written for the props, and ov_scen left map 1's. Precedent: the brief's "where two ways give the same
  picture, take the cheaper one".
- D7, the gate in pvload_far.asm (outside the brief's named files: the measured writer is there). Precedent: K3g's
  V9K exits (tests/test_v9quiet.py).
- D8, on map 2 cv_q's 8 light names undone by override records in the same blank rather than stopped (stopping cv_q
  needs a site in map 1's page 0; the MT has 2 bytes). Precedent: the brief's "add no site", map 1 at zero cost.
- D9, pvdp.asm's OUT and pieces.asm's pfw1/pq_van left ungated: they never wrote in any course, and a gate would change
  map 1's code. Precedent: map 1 at zero cost; the cheaper of two ways with the same picture.
- Open, in order: switch 1's held picture on the quiet courses (with m2pf's measure); the light's phase against MAME's
  (frozen through the opening, then 2 ticks apart), if the user wants it closer than map 1's.

## M2J (2026-12-13): map 2's van, round 1: Way B's pace measured (Way A chosen), the van at T + 63, D1 (a), b4; no test ROM

The step's report: build/archive/m2j/m2j.md. Product ROM `make rom TAG=44` 8f6896ec (not sent). The van is still not
drawn: item 3 (Way A), item 5's b7 and b8, and item 6's pictures go to round 2 (m2j2).

**Verified (V):**
- **V [M2J]:** Way B's canvas, as lab 62 draws it (msx/v9k/v9van.asm, LAB 62 only: each picture the union of the old and
  new boxes restored from a clean band, LMMM, then the van's 176 x 88 with TP, two canvases in layer B's ring halves,
  the command engine waited for), costs 58 ms a picture while the van rocks, 70 ms while it rolls and 8 ms while it stands
  (GT; ST the same): 6.74 against 11.09 pictures a second in the fight with the V9938 set-up still running, about 9.8 on
  item 2's base. Map 1's precedent is 24-27 in ED-209's fight, so Way B cannot come near it: **Way A** (m2b's fallback;
  K4h's canvas left out of map 1 for its pace).
- **V [M2J]:** on the V9990 edition the van comes at T + 63 on both machines (clear courses: T 1205, the van and its two
  riders 1268; quiet courses 967 and 1030), against T + 297 (GT) and T + 282 (ST) before. msx/van.asm sets VQ_SET 4 and
  VQ_T -1 at T (no V9938 set-up: vq_load never runs, so b5's dropped motorcycles and b6's evicted street actor are gone
  too, and b10), and vn_want returns at once (no V9938 picture job).
- **V [M2J]:** the pace in the arena with no V9938 work (clear courses, GT / ST): the fight 22.82 / 23.08 pictures a
  second (15.81 / 12.64 before), the roll 29.00 / 29.04, the stop and the passengers 23.67 / 23.94; the course 22.66 /
  22.86 (20.41 / 19.66).
- **V [M2J]:** D1 (a) is in msx/van.asm's T + 63 rule (VAN_D1 1): the van waits while v9g_blog (FAR24) says the street's
  backlog lasts, VQ_T counting on, VAN_BLW 300 ticks at most. In the four courses the backlog was empty at T + 63; no
  record but the van's 10 children was made after T (riders 68-69 at T + 63, passengers 70-77 at S + 41 + 33 n; MAME
  S + 40 + 33 n). The round still ends after the last passenger (C, then FL_CLEAR).
- **V [M2J]:** b4 undone on the V9990 edition (sp_q no longer emptied at the van's arrival). No mover's hold writes the
  van's RAM there: bk_slot writes tc_slot only for a tile the cache holds, and tc_load loads none.
- **V [M2J]:** a first form counted D1's wait in VQ_PC/VQ_PL (ED_PH + 9): ramlint found it met boom.asm's bm_df and bm_jf
  on map 2. The final form counts with VQ_T (no RAM).
- **V [M2J]:** Way A's van, measured (tools/v9k/m2j/v9vana.py, the arcade's draw_0c parts in d2s's B0_L5): the body and
  both wheel frames are 150 layer-A patterns (4,800 B raw, 1,682 B ZX0), 172 names a frame, 18 cells rewritten when the
  wheels turn; colours 3.22 / 8.4 mean / p95 dE in the van's 7 entries 9-15, the hit flash 3.45 / 11.8 in B0_flash_L5's.
- **V [M2J]:** VRAM at the arena (a dump 2 s after the van's arrival, tools/v9k/m2j/m2j_vram.py): layer A names patterns
  0-42 only (00000h-007FFh), layer B 0-913 (40000h-473FFh), the sprites' window 30000h-37FFFh (R#25 0Ch). Layer A's
  area is allocated whole by design (tools/v9k/mkv9game.py: the store's lines 16-1535 and 1792-1823, the remap slots
  1824-1839, the canvases 1840-2031, VF_ZA at 1984; the sprite window; the table at 3FE00h). m2b's Way B map (the van at
  46800h) lies inside today's B patterns.
- **V [M2J]:** map 1 at zero cost: zcost against 28c27e09 lists FAR8 (bank 34, msx/van.asm) only; FAR8's sites
  x_vb_tick, vt_set, vts_go, vn_init and vn_want ran 0 times on map 1 before the clear in 7 courses (KRGF, TLC, TLE, idle
  GT/ST, M2QS, M2GS; x_vb_tick ran after it); TLC and TLE play 1 0 ticks differ and frames equal, KRGF equal to the
  clear, idle equal but one stack sample, as main's baseline; poison 0. The V9958 kept quiet (the same 8 boot writers).

**Inferences (I):**
- **I [M2J]:** Way A's VRAM: its 4,800 B of patterns must borrow about 3 of the store's rows (48 keys) in the arena, as
  the front borrows the store's rows and vo_store gives them back (F16), or the canvases if the arena leaves them free.
- **I [M2J]:** the arena's rubble (layer A, window lines 180-187) must leave A under Way A: kept in front of the van and
  the boots by a composite strip in A (about 6,000 px of commands a moved picture), or put into B (m2b: 70,710 px at a
  wrong depth over 1,136 m2n ticks), or made sprites (27.8 % of the ticks pass 16 on a line: the gate would hold the
  passengers). The strip keeps the depth and the crowd: m2j2's choice, by map 1's rule (characters first).
- **I [M2J]:** bank 0 at T (B0_L5: the scenery's black + 8 entries) needs the arena's B patterns re-indexed from scene 3's
  bank; to change no picture between frames it goes with a flip (a re-indexed copy of the arena's names in the ring's
  other half, B's Y scroll + 256 and the palette in one blank).
- **I [M2J]:** the ROM room for the van's data: V9C7's last bank (248) has 7,040 B free (55 cell slots): tools/mkrom.py
  --blobtail NAME=V9C7:file puts it there.

## M2R3 (2026-12-13): m2r2's leftovers on map 2: a new life's opening, the front after map 2's game over and end, the checks; no test ROM

Report: build/archive/m2r3/m2r3.md. Branch m2r3 from main e43db5c. Product ROM `make rom TAG=44` f56448fa (not sent).

**Verified (V):**
- **V [M2R3]:** a new life's opening on map 2 showed the backdrop in a rectangle (x 128-255, lines 30-140, the billboard
  prop's place) in its last frames: m2_comp composed C from names that held D's (2048 and up: the closing's copy, gone by
  then). Its loop (m2ct1) now skips them; m2_lopen writes R#15 = 0 from the opening's display-on. m2r2_chk on a1's new
  lives (GT and ST, above and below the drop): no rectangle; the mixed lines left are the switch frames (m2t) and the
  transition lines.
- **V [M2R3]:** RoboCop's and the HUD's colours after round 2's opening and after a new life: m2k_caps on 70 band dumps,
  0 character, 0 HUD and 0 band entries differ; the car 0 of 46,356 px. m2r's and m2r2's magenta was their single-palette
  dumps' (rg_dump9_now), not the screen's.
- **V [M2R3]:** D4's intro on the final D4 build (cd7bd3b6) in a session without m2c_pilot.tcl: fl_hook 38.70 s, fl_d4i
  40.57, m2_open 43.51 on GT and ST alike; the intro typed whole, 610 px as by play (ST, 142.6-145.0 s, the same blink),
  its last frame 0 px from by play's on both machines.
- **V [M2R3]:** the front after map 2's game over and after map 2's end showed garbage: map 2's play and shutters leave
  every lasting view's name 0 (layer B's page 2 and row 58, layer A's page 1 and its scratch row 27; map 1's TLE dumps
  have them). FAR34's m2_vpon calls FAR30's vf_pon (power-on's) through a new m2x entry (M2X_VPON = M2X_AT+70, `jp
  vf_pon`, 3 B; M2X_END +73; FAR30 8,185 B, 7 B left) before m2_over's record and before map 2's end's restart. After it
  the views have 0 wrong names; the front shows BEST PLAYERS, the story and "Riot on the downtown main street!".
- **V [M2R3]:** map 2's end (m2c's clear lab, GT and ST): fl_go 130.35/128.33 s, m2_eclose once, the closing, the
  black, then "ROBOCOP upholds the law. / Order is maintained. / BONUS 20000 / Standby for next call." typed whole (1,109
  px, then its cursor blinking), fl_award's st_map x 10,000 with the display off, m2_vpon, the front from about 135 s.
- **V [M2R3]:** STAGE CLEAR is not drawn in the lab's end: on map 2 it comes from the van's end (msx/van.asm, ENEMY off:
  x_w_hud's STAGE CLEAR row, as ED-209's clear on map 1), which the lab skips. MAME m2n shows it from tick 2,193 over the
  van; m2n's snaps end at t02340, with no frame of the end's text.
- **V [M2R3]:** a new game on map 1 after map 2's game over, by tick against map 1 from power-on (TLG's play 3 against
  TLE's play 1): 2,761 = 2,761 ticks, ED-209 1,091-2,761 in both, 6,026 = 6,026 frames; 112 picture pairs and 24 spark
  pairs, 0 shown pixels differ. The RAM that differs: fx_line E0C1h and fx_src E0C3h at every tick (power-on 69h, a new
  game 00: the MSX2 edition's shutter state from FAR2/FAR3 fx_close, never read on the V9990) and ED-209's cell loader
  bytes D66Ah-D675h at ticks 1,109-1,146 (equal again from 1,147: the loader's budget follows the time).
- **V [M2R3]:** the record's name entry never runs after a record on map 2 (GT: x_bt_over 175.46 s, q15_bto4 175.465,
  the record inserted; x_bt_entry 0 runs; the front shows the attract). The cause: x_rs_clr (msx/rsclr_far.asm) starts
  with `and 1` in V9K builds (K3c, test ROM 1: always a new game), so restart's front_mode is 0 after any mode and
  bt_restart's mode 4 never reaches x_front's `cp 4` (msx/far3.asm). The entry was ported to the V9990 (FAR15's TM3J
  display-on rule) but has not run since K3c's mask. docs/V9990_MAP2_PLAN.md asks for "the name entry, then the front".
- **V [M2R3]:** no CONTINUE screen on the V9990 edition, as the MSX2 edition's release 1.0.0 (no coins: GAME OVER, the
  record, the title).
- **V [M2R3]:** the V9958 writes near rta3 (m2i2's FAR7 B77Fh, 5,408 port-98h writes) were rt_glyph's V9958 path; m2r
  (f071b3b, not in m2i2's branch) gave it its V9990 path. tools/v9k/v9quiet.tcl over every course of the final builds (the
  texts, the intro, the game over, the front, the end) lists only block 42's 8 sites (FAR16 opl4/pwmon.asm: the OPL4
  monitor of the test builds, MN1).
- **V [M2R3]:** on map 2 the HUD's score shows 4 digits (15,900 as "5900", 20,400 as "0400"; MAME "20800"); no line holds
  more than 11 sprites.
- **V [M2R3]:** map 1 at zero cost on the final build: banks 56 and 60 differ from main's (28c27e09); zcost against
  zc_new8: 3 B "other", FAR30 BFF6h-BFF8h (M2X_VPON), never run on map 1. TLC 0 of 1,453 ticks in both plays (3,041
  frames equal); TLE's play 1 0 of 2,761 (6,026 frames equal); KRGF's keys and pictures equal for 2,659 lines (the clear),
  its log for 3,354; the idle runs equal but one stack sample (CFB1h/CFB5h). Coverage: the map-1-only courses run 0 of 32
  sites; every other course's first runs come after the clear; m2_vpon and m2x_vp run past it. The poison build maps bank
  255 only at AF06h (bank 42), the guard's 254 at boot. banklint 0 hits, ramlint 0 new overlaps (RBV 0 and 1),
  renderlint PASS, stublint 0, make test 206 OK (16 skipped).

**Inferred (I):**
- **I [M2R3]:** the HUD's 4 digits: hud_sprites' score blocks cover columns 7-10 only; map 1's score stays under 10,000
  before its clear, so map 1 never shows it.
- **I [M2R3]:** STAGE CLEAR on map 2 shows at the van's end once m2j's van runs its end (van.asm's b_on path).
- **I [M2R3]:** the name entry's fix, two ways: FAR34 takes map 2's record (x_bt_over's insertion and bt_seal copied, about
  170 B, then fl_rs with RTX_MODE 8: front_mode 4 at x_front), zero cost by construction, m2r's restart copy for mode 2
  its precedent; or x_rs_clr's V9K mask `and 1` -> `and 9` (the same value for every mode but 4), 1 byte of code run at
  power-on, outside m2r3's files.

**Decisions (the user's delegation of 2026-12-12, by map 1's precedents):**
- D1, C's composition skips D's names; R#15 = 0 from the opening's display-on. Precedent: m2r2's D names only while layer
  A shows D, and its backdrop entry 0 on map 2.
- D2, the front's views back by power-on's own vf_pon through the m2x table (3 of its 10 B), not a FAR34 copy. Precedent:
  m2r2's m2x_tab; the cheaper of two ways with the same picture.
- D3, no CONTINUE screen. Precedent: release 1.0.0's (no coins).
- D4, nothing stopped for the V9958 during the texts: nothing of the game's writes there now. Precedent: m2i3's D9.
- D5, fx_line/fx_src and ED-209's loader bytes are the listed RAM of the new game's by-tick check (never read on the
  V9990; a budget by time). Precedent: m2r2's and m2i3's by-tick checks.
- D6, the name entry listed open, not fixed here (the fix copies FAR15's record path into FAR34 or changes a byte run on
  map 1, then needs the entry's first V9990 check against MAME); the HUD's digits left to v9hud.asm's owner. Precedent:
  the brief's "if outgrown, finish what holds, list the rest as open in order" and its file list.
- Open, in order: the name entry after a record on map 2 (above), then its picture against MAME's
  (robocop-arcade/build/dossier/F9F13_bonus2_ending/sheet_entry_run3.png); the HUD's score on map 2 (4 digits); STAGE
  CLEAR at the van's end against m2n's t02193+ (m2j); the end's text against a MAME capture that holds it; m2r_pl.tcl's
  cr2_m2rpp sets ::m2a_poison 253 (the builds' poison bank is 255: it flags data bank 253's maps too).

## M2J2 (2026-12-13): map 2's van, round 2: the arena's depth (form d), bank 0 at T with the flip, the van in layer A

Step m2j2 (branch m2j2 from main's 2953714; report build/archive/m2j2/m2j2.md). Product ROM `make rom TAG=44`, not sent.

- **V [M2J2] the arena's depth, measured** (tools/v9k/m2j2/m2j2_depth.py on m2b's arena.py, against MAME m2n and m2q's
  lists; wrong-depth pixels): (a) the lines rule 5,699 / 3,271; (a) WA2's box 30,703 / 3,492; (a) the box with the van's
  cells 8,444 / 1,597; the bound 2,317 / 1,237; (c) 0 / 0 but 27.8 % / 72.8 % of the ticks pass 16 sprites on a line
  (it holds characters: out); (d) 70,710 px in 1,136 ticks / 14,375 in 151; (e) 6 / 307; (f) 419 / 631 but 135 / 79
  ticks pushed past 16 (out); (g) 45,352 / 2,439 and 80.6 % / 72.2 % of the ticks past 16 (out).
- **V [M2J2] the strip's pace** (labs 63 and 64, FAR33, the product unchanged; tools/v9k/m2j2/m2j2_rate.py): the pixel
  strip costs 4.86 / 5.22 pictures/s in the fight (GT / ST: 18.09 / 17.73 against 22.95), the 12-cell composite 5.19 /
  5.26. Both pass K4h's 4.4 pictures/s.
- **Decision [M2J2] (the brief's rule, K4h's precedent): form (d).** The rubble goes into layer B at the switch (its
  cells laid over their B cells), behind every sprite: a known difference, 70,710 px over m2n's 1,136 arena ticks.
  (b) is out: the V9990 Application Manual does not define a mid-screen scroll write (m2b). (e) stays the exact form if
  m2pf frees about 5 pictures/s (I).
- **V [M2J2] Way A built** (msx/v9k/v9van.asm, FAR33, from m4_chk each picture; v9_ready is 0 there, so the blank
  leaves the VRAM pointers and SATBUF alone): from T, layer B's 28 window rows copied to the ring's other half (+ 1024),
  map 2's 29 rows of B patterns re-indexed into n + 1024 (48000h-4FFFFh: no in-play owner past 47400h) through a
  256-byte table in RAM, layer A's 20 rubble cells laid over B into patterns 1952 on, layer A's rows 32-63 emptied, the
  van's frame-1 names (rows 46-56), its 150 patterns into layer A's canvas lines 1840-1879 (5 ZX0 streams, 1,790 B, the
  ring at SATBUF, two a picture), then the switch in one blank: layer B's Y + 256 (page 0's nyregb), layer A at the
  van, bank 0 = B0_L5 (a scene record of ours at VN+47: scn_ptr, scn_pend). After it: layer A's rows 0-31 emptied, the
  frame-2 names (rows 14-24): the wheels' turn is layer A's Y. Each picture: layer A's X from vn_x, the hit flash
  (B0_flash_L5's entries 9-15 while vn_fl), RoboCop, the shots, the sparks and the bullets in front of layer A.
- **V [M2J2] the switch, by tick** (m2c clear courses, both machines): the job from T (tick 1205), the switch at 1264
  (T + 59), the van at 1268 (T + 63); the colour change between the frames before and after it, the layers alone:
  7,977 of 54,272 px, dE mean 0.79 (0.117 over all pixels), p95 1.59, max 2.03, none over 5 (GT and ST the same).
- **V [M2J2] the pace:** T to the van 11.7 pictures/s (21.6 before: the job's 25 pictures), the fight 22.95 (22.87-23.13
  before), the roll 29.3, stopped 26.7: no cost in the fight.
- **V [M2J2] map 1 costs nothing** (product build 4a1214b1; W/m2j2_runs/m1, 7 courses on both machines):
  - TLC: 0 of 1,453 ticks differ in both plays, and the 3,041 frames are equal.
  - TLE play 1: 0 of 2,761 ticks differ, and the 6,026 frames are equal. Play 2 is round 2.
  - KRGF: the keys and pictures are equal for 2,659 lines (map 1's clear), and its log for 3,354 lines (to 140.00 s).
  - The idle runs I and IS: equal but for one stack sample (CFB1h/CFB5h), as in m2j and m2r3.
  - vv_hook, vv_front, vs7 and vr0: 0 runs on map 1 before the clear in every course.
    - The map-1-only courses run none. Every other course's first runs come after m2s.
    - FAR33 itself is mapped on map 1, for its other code.
  - zcost against zc_new9: 0 bytes of map 1's code differ outside the sites, map 2's page 0, the set-up's tables and vmap.
  - The lints:
    - banklint: 0 hits;
    - ramlint `--m6 --m7`: 0 new overlaps;
    - renderlint: PASS, with its self-test;
    - stublint: exit 0.
  - The tests: 206 OK, 16 skipped.
- **Not run [M2J2]**, so open for m2j3 on its final build: m2k_caps `--top 32 --low`, the pace by 5-s window, m2k4_sw,
  v9_miss, v9quiet and the poison build.
- **I [M2J2]:** in the frames before the van's spawn the van's RAM is the tile cache's (vn_on and vn_fl not yet set):
  Way A reads them only from ED_PH 2 (a first build showed a stray green van there).
- **Open [M2J2] for m2j3:** the door (B, S + 8), the fire and smoke (D to the round's end), item 4 (the van's sprites:
  the window gunman and his flash, the smoke, the riders, the shells; the bit-5 rule by list; b7, b8), item 5 (ENEMY),
  item 6 (D's timing), item 7 (MAME beside at m2n 1340, 1840 and 1980, tick-matched).

## M2R4 (2026-12-13): map 2's name entry, the HUD's whole score, STAGE CLEAR and the end against MAME; no test ROM

Report: build/archive/m2r4/m2r4.md. Branch m2r4 from main 894c1f7. Product ROM `make rom TAG=44` ca6e0bfb (not sent).

**Verified (V):**
- **V [M2R4]:** after map 2's game over with a record, the name entry runs as the arcade's. FAR34's m2_over takes the
  record as FAR15's x_bt_over does: m2_btv (bt_valid: signature M2_BSIG and sum, else the defaults), m2_bcmp (bt_cmp
  against the tenth), the insertion, m2_bseal/m2_bsum (bt_seal). Then RTX_MODE 8 and fl_rs give front_mode 4, and
  x_front's `cp 4` runs FAR15's entry unchanged. e6 (n3), from power-on: m2_over 169.34 s, m2bo4 175.465, x_bt_entry
  175.88 on GT and ST.
  - GT, typed "MSX": the name bytes 4D 53 58 at rank 10, the end's blink after the third letter, then the table "10 MSX
    20900 02 02:26", PRIME DIRECTIVES and the title.
  - ST, no key: TIME 9 to 0 in about 23 s, the letter dropped, the row's name empty.
  - Both match MAME's sheet_entry_run3.png and entry/ (snaps 53-65) in layout, TIME, cursor, blink and table; the table's
    rows are green (33, 181, 74), as MAME's.
  - e8, with the score forced to 123,400 on map 2: the record at rank 1 (128,400), shown whole in the entry and the table.
- **V [M2R4]:** fl_rs never cleared RTX_MODE. Since 8 is also D4's "intro owed" (m2r2), a D4 test ROM would have typed
  round 2's intro at round 1 of the new game after a map-2 record. fl_rs now clears it once read (4 B).
- **V [M2R4]:** map 1 never needs the entry: the tenth is POLICE at 20,000, and map 1 gives at most 8,900 before its
  clear (49 records worth 7,900, ED-209's 1,000). With the clear's 10,000, map 2 starts at 18,900 at most, and there is
  no continue to carry a score.
- **V [M2R4]:** a new game after the entry (TLGR: the score put at 25,900 at m2_btv, the entry, the attract, the new
  game), against TLE's play 1 from power-on: 2,761 = 2,761 ticks, 6,026 = 6,026 frames, 112 picture pairs with 0 shown
  px differing.
  - The RAM that differs is m2r3's list: fx_line E0C1h, fx_src E0C3h, ED-209's loader bytes D66Ah-D675h at ticks
    1,109-1,146.
  - The frames a picture shift by one in 36 pictures each way, with equal totals (TLG, with no record: 15).
- **V [M2R4]:** map 2's HUD shows every digit the game reaches. The arcade prints the score as 8 digits at row 3 from
  column 3, and HI at row 2 from column 13 (print_bcd8 $1FBE).
  - On map 2, fl_hook patches v9_pic's HUD far call (V9P_HUDC 0516h: FAR30 FAR_AT+15, v9h_hud) to FAR34's FAR_AT+21
    (m2_hud), only when it holds map 1's bytes; fl_unhk puts it back.
  - m2_hud runs v9h_hud, then two sprites right after the HUD's:
    - block A: row 3's columns 5-6, the score's 100,000s and 10,000s, x 40;
    - block B: row 2's columns 14-15, HI's 1,000,000s and 100,000s, x 112.
  - Their cells go into the part-1 slots of blocks 1 and 2 (the score's columns 7-10, digits only, part 1 zeros), each
    written into a partner's new pair before the picture that shows it.
  - Both partners are rebuilt when the score's two highest BCD bytes change (M2H_S, 0EC2h).
  - Measured columns: MAME r4f frame 4860 has the score in cells 6-10 and HI in 16-20; the V9990 the same with five
    digits, and cells 5-10 and 15-20 with 123,400.
  - The first picture after a forced change shows the whole new value: no mixed digits.
- **V [M2R4]:** m2k_caps --top 32 --low (MAP1 e6/TLC/p1t00400, MAME m2n, m2f's car):
  - five-digit scores: 167 play dumps, 280,824 HUD px, 0 differ; 0 character, band and scenery px.
  - six digits: 31 play dumps, 52,420 HUD px, 0 differ.
  - The dumps inside openings (103 and 6: the opening's own sprite table, pattern numbers falling from 175) are outside
    its model.
- **V [M2R4]:** the HUD's sprites a line:
  - lines 0-15: 7 under 10,000, 8 from 10,000 (block A), 9 from 100,000 (A and B);
  - TIME's lines 16-31: 6; the bottom group: 6.
  - With the characters, lines 0-15 held 12 at most in 198 play dumps.
- **V [M2R4]:** the cost on map 2. TLE's play 2 ran 2,435 ticks in the time main runs 2,447 (0.5 %). The first build,
  which rebuilt the blocks on every HUD change, cost 2.9 %.
- **V [M2R4]:** STAGE CLEAR is not drawn on the V9990, on map 1 (test ROM 44) or map 2.
  - x_w_hud (msx/weapons.asm) writes it into the MSX2 HUD's h_row (the V9958) only.
  - The V9990 HUD (v9hud.asm hud_build) builds its rows from the logic's values. Its glyph set lacks S, T, A, G, C, L
    and R.
  - Map 1's dumps 3-9 s after ED_PH 3 (129.0 and 133.38 s) and TLE's p1t02600-02725 show none; MAME's endfx shows it
    over the TV sign.
  - Map 2 by play (m2j's clear courses: ED_PH 3 at C, 112.77 s on GT): none in the band dumps of ticks 2,186-2,336 or
    3-9 s after C; MAME m2n shows it from t02193.
  - This refutes I [M2R3]'s "at the van's end once the van runs its end": the van (msx/van.asm) is not at fault.
- **V [M2R4]:** m2j's clear courses on n3 (e7), against m2j's f1:
  - the records are equal: 78 of 78 in MAME, 62 made, none missing, 0 held;
  - C at 2,069 (GT) and 2,109 (ST) against MAME's 2,082; the jingle $3B at 2,182 and 2,221 against 2,193; no v9_miss;
  - the end's pictures are md5-identical to n2's (e4).
- **V [M2R4]:** the end by frame against MAME r4f (tools/v9k/m2r4/mamewalk_m2r4.lua, MAMEWALK_CHANGESFROM 4860: 232
  snaps up to round 3's set-up at 5390). GT e7, fl_go 122.0366 s:

  | | V9990 | MAME |
  |---|---|---|
  | The closing | 63 frames from +0.153 s (1.05 s) | 62 (1.08 s) |
  | The black | 7 frames (0.12 s) | 5 (0.09 s) |
  | The text's first character, after the closing's first frame | 1.168 s (+1.321 s after fl_go) | 1.166 s |
  | The typing | one character a frame, whole at +2.590 s | one a frame, to about frame 5360 |
  | Then | m2_vpon at +4.176 s (1.59 s after the text), the front from +5 s, BEST PLAYERS from +6 s | round 3's set-up 0.52 s after the text |

  - ST is the same (fl_go 123.3387 s, m2_vpon +4.175 s).
  - The text's rows and colours match MAME's. The closing's cover is dark brown (3, 2, 0) against MAME's black: m2r2's
    decision.
- **V [M2R4]:** map 1 at zero cost on n3 (ca6e0bfb):
  - zcost against zc_new10: only bank 60 (FAR34) differs, "map 1 code differs at 0 bytes outside sites, map 2's page 0,
    the set-up's tables and vmap";
  - TLC 0 of 1,453 ticks in both plays (3,041 frames equal); TLE's play 1 0 of 2,761 (6,026 frames equal);
  - KRGF equal for 2,659 picture lines, 2,806 keys, 3,395 log lines and 63 hits, then map 2's change (HUD lines 0-15:
    8 sprites against 7);
  - idle GT and ST equal but times and stack samples;
  - coverage: TLC and both idle courses run 0 of the 11 FAR34 sites, and every other course's first runs come after fl_go
    and fl_hook;
  - the poison build maps bank 255 only at AF06h (bank 42), the guard's 254 at boot;
  - tools/v9k/v9quiet.tcl lists only block 42's OPL4 monitor (6 port-98h sites, 2 address sites) over every course, the
    entry and the end included;
  - banklint 0 hits, ramlint --m6 --m7 0 new overlaps, renderlint PASS (self-test caught both), stublint 0;
  - make test 206 OK (16 skipped);
  - FAR34 3,674 B (+603), FAR30 8,185 B unchanged, no far bank over 8,192 B.

**Inferred (I):**
- **I [M2R4]:** MAME's six-digit layout is taken from print_bcd8's columns; no MAME capture holds a six-digit score.
- **I [M2R4]:** the score's 1,000,000 and up (columns 3-4) and HI's 10,000,000s (column 13) are never reached on map 2,
  so they are not shown.
- **I [M2R4]:** the frame shifts of TLG and TLGR, with equal totals, are the new game's VBL phase.
- **I [M2R4]:** map 2's 28 entries on line 172 (M2GO's p8/p9_07140, 16 shown) are its crowd without the gate (m2t's),
  not the HUD's.
- **I [M2R4]:** in e6 and e7, v9quiet.tcl's vq_watch took the last "* romblocks" debuggable in `debug list`, which was
  another one: block labels 255 or 0, and no x_flow_go flow+8 checks. Its periodic checks ran.

**Decisions (the user's delegation of 2026-12-12, by map 1's precedents):**
- D1, way (a): FAR34 takes map 2's record, RTX_MODE 8 gives front mode 4. Precedent: m2r's restart copy for mode 2 and the
  brief's choice; map 1 costs nothing by construction.
- D2, the digits through a RAM patch of v9_pic's HUD call by fl_hook, guarded by map 1's bytes, undone by fl_unhk.
  Precedent: m2r2's page-0 jump patches in fl_hook/fl_unhk.
- D3, the blocks' cells in the part-1 slots of the digit-only blocks 1 and 2 (all 80 HUD slots are assigned). Precedent:
  hud_cells' pair rule (never a shown slot).
- D4, the blocks rebuilt only when the score's two highest BCD bytes change (0.5 % on map 2, not 2.9 %). Precedent:
  hud_build's hud_same, and good speed everywhere.
- D5, fl_rs clears RTX_MODE once read. Precedent: m2r2's one-shot RTX_MODE 8.
- D6, STAGE CLEAR stays a known difference of the V9990 edition on both maps. Precedent: map 1 closed as test ROM 44 has
  it, validated without STAGE CLEAR (small differences on a closed map go to known differences), and map 2 follows map
  1's line.
  - The options for the user:
    - (1) keep it, at no cost;
    - (2) map 2 only: six sprites at row 15, columns 11-21 (lines 92-99), in green; their cells in the digit-only blocks'
      part-1 slots while the HUD stands still; the letters from the arcade's font by a converter under tools/v9k/m2r4/
      with Makefile and mkrom.py hunks; about 0.5 KB in FAR34; m2t counting 6 sprites on those lines; about a step;
    - (3) both maps: a change to map 1, the user's alone.
- D7, map 2's end goes to the front without the entry, even with a record. Precedent: T4 (until round 3's own step).
- D8, the sixth and seventh digits checked with a forced score (123,400), as play never reaches them. Precedent: m2r3's
  forced record score.
- D9, columns past 999,999 not shown. Precedent: the head's blocks cover what map 1 can reach.
- D10, the closing's dark-brown cover kept. Precedent: m2r2's decision (map 2's bank 0 has no black but entry 0).
- Open, in order:
  1. STAGE CLEAR (D6's options, the user's call).
  2. The record at map 2's end (D7, round 3's step).
  3. m2l: the end's 1.59 s hold against MAME's 0.52 s, and the jingle's ticks.
  4. v9quiet.tcl's choice of debuggable.

## M2H3 (2026-12-13): map 2's logic, third round (the shots' order, the taker, b14, the flashes, cr_tk); no test ROM

m2h3's report: build/archive/m2h3/m2h3.md. Its build 4b1b845f (main 6dda535's f63df76e and m2h3's commits 2510975,
57c26e3, f0686b7), on the FS-A1GT and the FS-A1ST, with m2c's clear and quiet courses against MAME m2n and m2q. The
port's T, C, Z and B lines at tk_go n hold the state tick n - 1 left (one tick subtracted below); its D lines
(en_damage) fall in tick n.

**Verified (V):**
- **V [M2H3]:** the arcade's order (REA, MAME m2n): task_0d moves his shots before task_19 tests them. The taker is hit
  at 102 by shot 8 at x 530, its place after that tick's move (518 at the end of 101). The port's tk_go runs en_update
  before shots_move, so every map's tests saw the shots a tick late. map 2's FAR6 types (the taker $03, the hostage $04,
  $09) now test them at their moved place (m3_sbx, ths2's hook in FAR6). The fixed code's types ($01, $02, $05, $2B)
  keep the lag, as map 1 does.
- **V [M2H3]:** the taker, both machines: hits at 102, 109, 117 and 207, MAME's. His action, frame, energy and x are
  MAME's at every tick from 98 to 206, and his fall from 207 to 240 (x, y, frame). Before: 101, 103, 110, 118 (an extra
  hit on the tick he became shootable, then dead 89 ticks early). The $09 hits that both courses share came a tick
  earlier (409 -> 408; 422 -> 421, MAME's 421).
- **V [M2H3]:** solid_draw ($19FAE) draws a solid in palette 15 while +$11 is set, then, once broken, turns it into its
  next type 8 px lower (or removes it) in the same call. So a 1-punch crate is one picture in palette 15 on its break
  tick, and its pickup comes from the next tick. MAME m2n's flags 82h -> 83h at 912/913 are the ITEM marker's done bit,
  not a 4-tick flash.
  - The port now keeps the broken crate's state for its break tick's picture (m3_brk). The next solids tick (m3_tk,
    m3_fin) removes it and shows its pickup.
  - The 917 crate's pickup counts 320 at the end of 918 and 319 at the end of 919, MAME's ticks. Before, it was a tick
    early.
  - m3_fli (the solid's index + 1) and m3_flt (pictures left: 1 for a crate's break, 2 for a bar's hit) mark the flash
    for the renderer.
- **V [M2H3]:** cr_tk is $FF800A on map 2: (n - 1) mod 256 at the end of tick n. The ITEM marker steps at 901, 905, 909
  and 913, MAME's. Before: 900, 904, 908, 912.
- **V [M2H3]:** the records, both machines: 0 held and none lost in all four courses. Every MAME character is made
  (62 of 78 by the port in the clear courses, 54 of 70 in the quiet ones). Records 68 and 69 of the quiet course are
  made at 1030, MAME m2q's 1030, in the baseline too: m2j's T + 63 closed m2h2's 87 ticks.
- **V [M2H3]:** m2k_caps (--top 32 --low --car): 0 differing character pixels, 0 HUD pixels and 0 car pixels (6,489)
  on both clear courses' dumps.
- **V [M2H3]:** map 1 at zero cost:
  - m2h3_zcost against zc_new12: 0 bytes outside the hooks (22 B), the tail (247 B) and the overlay. m2k2's zcost.py:
    0 bytes.
  - TLC: 1,453 ticks twice, 0 differing, 3,041 = 3,041 frames. TLE's play 1: 2,761 ticks, 0 differing, 6,026 = 6,026
    frames. Its play 2 is map 2 (cr_tk a step lower from its tick 2, this step's phase).
  - KRGF: every log equal to map 1's clear (tick 2,659), against m2j2's 4a1214b1. idle and idles: 0 logs differ
    beyond times and stack samples.
  - m2h3's ten sites count 0 in TLC, idle and idles. In KRGF, TLE and TLGR they run only in the map 2 part (m3h_tk =
    eux_h, m2h's map-2 tick site: 7,529, 2,407, 3,269). Positive control: lab2, 10,469.
  - The poison build maps bank 255 only at PC AF06h in bank 42, and 254 only through rom_guard at boot (lab2, idles,
    tle).
  - banklint, ramlint (--m6 --m7) and renderlint (with its self-test) pass, as does stublint. No far bank is over
    8,192 B (the largest is FAR30, at 8,185). `make rom TAG=44` and `make test` (206 tests) pass in one run.
- **V [M2H3]:** a new game after map 2's game over and the entry (TLGR) against TLE's play 1:
  - 2,761 = 2,761 ticks and 6,026 = 6,026 frames (15 pictures took a frame more, 15 a frame fewer: the VBL phase);
  - the RAM differs only in the known list: fx_line E0C1h, fx_src E0C3h, and ED-209's loader D66Ah-D675h (ticks
    1,135-1,146). m2h3's C8E2h-C8E6h are zeroed by x_rs_clr.

**Inferred (I):**
- **I [M2H3]:** the motorcycle (item 3) dies at 971 to the pilot's punch (4), which meets it a tick late. The bike is
  made at 956 against MAME's 955, and its shots hit at 967 and 968 against MAME's 957 and 966's three. MAME's bike takes
  its touch at 970 and lives to 1012. Its hit and touch boxes ($D4CC, $CE68: (0, -26, 8, 26)) are the port's eh_bike
  box. The fixed code's order (shared with map 1) and the course explain it: reported, not changed.
- **I [M2H3]:** crates 7 (816,463) and B (1184,719) break 8 and 9 ticks after MAME's:
  - crate 7: MAME's RoboCop steps to x 772 at 356 while punching, and the port's stays at 770 until 360;
  - crate B: 2 px short, its A presses shots until close_any.
  This is RoboCop's shared logic.
- **I [M2H3]:** at a crate's break tick + 1, until cr_tick removes it, the pending crate is still a wall for RoboCop
  and the walkers (sd_in reads SDO_ST); MAME's is gone. RoboCop's x, y and state equal the baseline's at every tick to
  1,728, so it never showed in these courses.
- **I [M2H3]:** the van's coin (msx/van.asm vn_coin) is seeded from vbl_count at the van's start (van.asm 157-160). So
  its path depends on the frames before it. Same keys and same RoboCop to 1,685 and 1,728, yet:
  - the van's x differs from 1,366;
  - D -> S lasts 78 ticks, against 42 at f63df76e (MAME 80);
  - the passengers come 42 ticks after MAME's, not 3.

**Decisions (the user's delegation of 2026-12-12, by map 1's precedents):**
- D1, the moved shots only for map 2's FAR6 types; the fixed code's lag is reported. Precedent: one map at a time and
  map 1 closed (small differences on a closed map go to known differences); the brief's "report only".
- D2, b14 as logic: the crate's state a tick longer and its pickup a tick later, the flash as marks for the renderer.
  Precedent: m2i2's flash by the logic's state; the brief's "logic only".
- D3, the bar's flash for 2 pictures and the crate's for 1, as MAME's palette 15 at 339-340 and solid_draw's one call.
  Precedent: fidelity by default.
- D4, cr_tk's phase on map 2 only (m3_tk's skip on its first solids tick). Precedent: map 1 closed; map 2 through its own
  hooks.
- D5, the motorcycle and crates 7 and B unchanged (known differences of the shared code). Precedent: M2H D8 and the
  closed map.
- D6, the pending crate's wall at tick + 1 left open (it never showed; budget). Precedent: the brief's "finish what
  holds; the rest becomes m2h4".

**Open, in order (m2h4 or the main thread):**
1. The renderer (main thread, msx/v9k/ FAR33 ds_sol): while m3_flt is not 0, draw solid m3_fli - 1 (C960h + 16 x
   index) in the arcade's sprite palette 15 (solid_draw's $F000 word): 1 picture on a crate's break tick (it keeps its
   state), 2 on a bar's hit.
2. The pending crate's wall at tick + 1: remove it before robocop's tick (a map-2 hook before sd_in's first call), or
   skip m3_pc - 1 in sd_in.
3. Pictures at the exact ticks (MAME's snapshots every 20 ticks, the dumps every 25): the crate's break (917), the
   motorcycle's jump (966-971), the taker's hits (102, 109, 117).
4. The van's coin seed (m2j3's): from the round's tick, not vbl_count, so the van's path does not move with the frames.

## M2J3 (2026-12-13): map 2's van, round 3: its sprites, the door, the fire, ENEMY, D's timing, MAME beside; no test ROM

Step m2j3 (branch m2j3 from main's 0a806d9; report build/archive/m2j3/m2j3.md). Product ROM `make rom TAG=44`
675cd154f754cd23aaef945857e88d4c4c14e37b6bad9049d340506744e8aa17, not sent.

- **V [M2J3] the van's sprites** (lanes c1-c3 and f/g, courses m2clear (FS-A1GT, seed 41) and m2clears (FS-A1ST, seed 43),
  tick for tick the same; pictures beside MAME m2n's, tools/v9k/m2j3/m2j3_pics.py): the window gunman (2 frames), his
  flash, the two riders alive, hit and killed (their blocks, b8: each death seen to its end), the smoke's 4 frames every
  3 ticks from D + 1 (MAME's cadence: from D + 1 to the round's end), the hit flash's green copies on list 3. Bit 5 by list
  (vv_part, FAR33; vn_sort, FAR8): lists 1-2 behind layer A, RoboCop, the shots, lists 3 and 5 in front, a passenger
  behind the body (list 2) until past its edge. The most sprites on a line in the arena: 17 at tick 1932 (both courses)
  and 2004 (m2clears), 16 at 1376, 1964, 1968, 2000, 2001, 2016; m2j2's baseline 14 (the van's sprites off). The lines
  over 16 go to m2t's gate.
- **V [M2J3] b7:** no enemy of the arena gives its slot up (VN_WT 0, no vn_evict); the passengers are queued at
  S + 39 + 33 n and made at S + 40 + 33 n (8 made in crowd slots 8-11 at 1766 + 33 n; MAME's at S + 40 + 33 n).
- **V [M2J3] the door:** frames 1 and 2 of draw_0c's $39978 in layer B (VV_DOOR, 37 cells, patterns 1972-2008), frame 1
  at S + 2 and frame 2 from S + 10 (the pictures at 1728 and 1736-1742; MAME's door frame 1 at S, open at S + 8): the
  shown half's names copied into the ring's first half from D + 1 (one step a picture, 7 rows a step), the flip at S
  (VV_DH 1) and back at S + 8; nothing else names layer B in the arena (m2j3's dumps 1271-2327).
- **V [M2J3] ENEMY:** the bar is min(8, energy) cells from the van's first tick in both; the word stays to the round's end
  (MAME 2100-2340) on the V9990 (b_on kept; the V9938 build unchanged).
- **V [M2J3] D's timing, the hits:** MAME m2n: 12 hits at 1313, 1338, 1339, 1368, 1369, 1405, 1434, 1490, 1518, 1555,
  1582, 1644 (the van's first tick 1257: + 56 ... + 387), weapon 1 (the 3-way gun), a loss of 1 each, two double hits
  (a side shot on the tick after the centre's). The port: 12 single hits at 1326 ... 1684 (+ 58 ... + 416, the van's
  first tick 1268). The window's box (-52, -64, 4, 16) is the arcade's (analysis/main_68k.sym d59e), one hit a tick as
  obj_step3. The arcade's $CB0E points weapon 1 at its own boxes ($CB96, REA read_bytes): up (0, 0, 4, 8), the
  diagonals (2, -3, 4, 8) + (-2, 4, 4, 8) and (2, -3, 4, 4) + (-2, 2, 4, 4), across (2, 2, 8, 4); the port gives weapon 1
  weapon 0's ($CB1E: across (0, 0, 6, 2), diagonals 2 x 2): msx/ram2.asm j_shot_kind3 maps codes 16-31 to weapon 0's
  kinds and msx/enemies.asm shot_hit takes shot_boxes for both weapons. MAME's hits at 1368 (the centre, dx -13) and at
  1339 and 1369 (the side shot, dy -25) fall outside weapon 0's boxes.
- **I [M2J3] D's timing:** tools/v9k/m2j3/m2j3_boxes.py replays the port's own shots (m2j3_lab's S lines) against the
  window: with weapon 0's boxes it gives the port's hits within a tick; with the arcade's weapon 1 boxes the van would die
  at 1623 (+ 355), 61 ticks sooner (two double hits and wider reach), 32 ticks before MAME's + 387. So the boxes explain
  about 61 ticks and the courses' play (when the volleys come) the other -32. No fault in msx/van.asm. The fault is in
  msx/ram2.asm and msx/enemies.asm (the logic's: it touches map 1's weapon 1 too, which is closed): for the logic's step.
- **V [M2J3] the pace** (tools/v9k/m2j3/m2j3_pace.py, 5 s windows of emulated time, m2clear; m2j2's w3 in brackets): the
  fight 11.8 (16.2), 22.4 (26.0), 26.4 (27.5); the van moving 24.5 (28.6); the passengers 24.0 (27.2), 14.6 (20.0), 27.8
  (28.8), 30.0 (30.0), 30.3 (29.7) pictures a second. Map 1's precedent: 27-30, 24-27 in ED-209's fight. By routine
  (m2j3_lab's Z lines, ms a picture): vv_spr 1.2-3.4, vv_part 1.0-2.7 (the sort and the marks), the cells' uploads 4.3 a
  picture in the fight's first window and 5.5 in the passengers' second (v9_pic 32.5 and 30.7 ms there, 17.6-21.0
  elsewhere). The longest pictures: 11.29 frames at 1271 (Way A's switch; m2j2 10.87) and 9.74 at 1327 (the first hit's
  flash). For m2pf (measure) and m2pf2 (raise).
- **V [M2J3] checks on the final build:** zcost 0 bytes outside the classes (banks 16-21, V9H2's map 2 records, map 2's
  data only); m2k_caps `--top 32 --low --car --mame m2n` on 117 dumps of m2clear: 0 character px (390,389 checked, the
  van's sprites among them) and 0 HUD px differ, 0 car px, the flash's choice right in all 1,731 pictures; the band
  entries and the scenery differ only in the arena's 54 dumps (1280-2340), where bank 0 is Way A's B0_L5 from T + 59
  (the dumps' bank 0 = v9van.bin's colours), which m2k_caps's model (L5c's bank by the course) does not know; m2k4_sw: no
  picture held at the 5 switches; v9_miss 0; v9quiet: the van's code writes nothing to the V9958 (the writers are block
  42's at the course's start, m2j2's own: the same sites; m2clears the same counts).
- **V [M2J3] map 1 at zero cost:** against m2j2's own runs (W/m2j2_runs/m1, the brief's baseline): TLC equal (plays 1 and
  2: 0 logic bytes, the same frames), TLE play 1 equal (2,761 ticks, the same 6,026 frames; play 2 is map 2's), KRGF's
  k4f log equal for 3,404 lines, to 151.9 s (map 1's clear at 138.3 s), I and IS (90 s with no key, both machines) 0 logs
  differ; run counts (m2r_cov): x_vb_tick, vn_init, vn_want, vn_flist, vn_sort, vn_dstep, vv_hook, vv_front, vs7, vr0,
  vv_spr, vv_part and vs9 0 on map 1 in every course, the positive control vv_hook, vv_spr and vv_part 2,443-7,857 times
  after the clear (138.3 / 142.6 s) in the four courses that reach map 2; banks 16-21 never mapped in TLC and the idle
  courses (map 2's set-up names V9H2_BANK: msx/v9k/v9rset.asm). The poison build: one map of bank 255 a course, at boot
  (AF06h in bank 42, SP 10E5h: m2k2's known one), none from FAR8, FAR33 or page 0. banklint, ramlint --m6 --m7,
  renderlint (+ two known entries, vd_cell and vso_b) and its self-test, stublint: pass; `make test`: 206 tests OK.
- **Decisions [M2J3] (the user's delegation, map 1's precedent):**
  - The gunman, his flash and the smoke as records of map 2's set, the riders from their own blocks (b8): as m2i2's HELP
    and MARK records and m2i3's car (map 2's characters through the records' path); characters first (no layer lost).
  - Bit 5 by the objects' own marks and one partition of the sprite table (the front entries first): the V9990's rule
    that the first sprite in the table takes the pixel (tools/v9990screen.py), as m2i3's car (its bit 5 entries last).
  - b7: no eviction on the V9990: "no character is ever left out" (the brief, map 1's crowds); the passengers a tick
    earlier in the queue so that they come at MAME's S + 40 + 33 n (fidelity by default).
  - The door by a flip of layer B's ring halves in one blank, its copy one step a picture from D + 1: m2j2's switch in
    one blank (no torn picture) and Way A's job by steps.
  - ENEMY to the round's end: fidelity by default (MAME m2n); STAGE CLEAR stays m2r4's (its D6).
  - D's timing: van.asm unchanged (no fault there); weapon 1's boxes reported for the logic, not fixed (the brief's rule;
    map 1 is closed: shot_hit is map 1's too).
  - The pace measured by routine, not raised here: the plan's m2pf (measure) and m2pf2 (raise), as map 1's K4 steps
    measured before choosing.
- **Open, in order:** the arena's pace (the fight's first 5 s and the passengers' second 5 s: m2pf, m2pf2); the lines
  over 16 at 1932 and 2004 (m2t's gate); m2k_caps's model of Way A's B0_L5 in the arena (the scenery and bank 0 there,
  m2t's gate); weapon 1's shot boxes ($CB96) in msx/ram2.asm and msx/enemies.asm (the logic's step, map 2 only if map 1
  stays closed).

## M2R5 (2026-12-13): STAGE CLEAR on maps 1 and 2, map 1's closing on the arcade's frame, map 2's record; no test ROM

- **V [M2R5] the arcade:** end state 3 ($9A50) writes text $D, STAGE CLEAR, and sends the jingle $3B at once (m2r4's
  REA reading). Its letters are the text font's (ep23+ep22), palette 0: green (34, 195, 90), edge (0, 123, 34), black
  shadow, row 15, columns 11-21 (the arcade's lines 120-127, x 88-175). tools/v9k/m2r5/mksclr.py's cells match MAME's
  pixels 704 of 704 (m2n t02200, t02240, t02320; endfx 0012).
- **V [M2R5] the V9990's STAGE CLEAR:** msx/far2.asm x_ed_clr's event sound goes through ecl_v9 (the bank's end), which
  with $3B calls FAR34's sc_arm; v9_pic's HUD call goes to sc_hud until fl_go (sc_off). Six sprites at y 92, x 88-168, in
  the part-1 slots of HUD blocks 3-8 (no map shows them: the top group's blocks 3-8 show part 0 only, checked in map 2's
  sprite table), each re-sent into a block's new pair when the block flips (m2_hud's rule). The colours in three entries
  no character shows from the clear on: map 1 bank 3 pens 7, 8, 15 (entries 55, 56, 63); map 2 bank 1 pens 5, 13, 14
  (entries 21, 29, 30; bank 1 holds the effects, the hostage, the bikes and the chainsaw thug: from the van's death on
  only the fire's 11 and 15 show, every 20th tick of m2clear checked).
  - Map 2's VBL swap (msx/v9k/v9view.asm hud_blank, SWRAM's blank runs) rewrites entries 21, 29 and 30 every frame (a
    palette-port watchpoint, PC 0368h): sc_swp writes STAGE CLEAR's colours into those runs too. After the clear the entry
    or the front comes, and the next round's v9_mapset copies the runs again.
  - Map 2's put_raw is put_raw2, which maps the bank through the MT's HUDPB (2, 2, 0, 2): sc_hud sets each sprite's
    byte 3 bank after the call.
  - The renders: 704 of 704 pixels within 4 a channel of the arcade's colours, map 1 (TLE) and map 2 (GT, ticks 2240 and
    2320). Sprites a line on lines 84-107 with STAGE CLEAR on: at most 8 on both maps (its 6, ED-209's smoke's 2 on map 1,
    the van's fire's 2 on map 2).
- **V [M2R5] map 1's closing on the arcade's frame:** v9b_eclose's set-up (D composed, the shown sprites on masked cells)
  takes 25-27 VBLs before its $30 (TLE 25, KRGF 27; the $30 a VBL after the rows' start). ecl_v9 adds ECL_V9S, 28 VBLs, to
  clr_vt at the jingle on map 1: the shutter's event comes that much earlier and the $30 falls 330-331.5 VBLs after the
  jingle (KRGF, TLE; the arcade 3001 -> 3331 = 330). The picture is still by then (his holster's step ends at VBL 127).
  Map 2's closing (m2_eclose, 63 frames) and the death's (v9b_lclose: the same vcl0 code, no shift) are unchanged.
- **V [M2R5] the change by frame (KRGF, FS-A1GT; frames from fl_go, minus 27 for the arcade's from its $30):** the $30 1
  (0), black 62 (63), the clear text 69-117 (69-117), its cursor to 213 (213), black 214-229 (215-227), the intro 231-276
  (228-273), its cursor to 372 (369), black 373-397 (none), READY? 398 (370): +28, from main's +53. The ST equal by
  vbl_count at fl_go, the rows and the end.
- **V [M2R5] map 2's clear courses (m2clear GT, m2clears ST):** m2c_ana: MAME 78 of 78, the port 62, none missing, 0
  held (made - MAME at most 42: main's ROM b03cf070 gives the same on this course, its van's riders). m2k_caps --top 32
  --low: 0 character pixels in 119 dumps on each machine; HUD pixels differ only in the 8 dumps with STAGE CLEAR, its own
  164 + 22 + 209 (outside m2k_caps's model, as m2r4's openings). Against main's ROM, m2c_log is byte-equal to 115.816 s
  (ED_PH 3 at 114.39 s).
- **V [M2R5] map 2's end with a record:** fl_go's map 2 path ends with m2_rec (m2_over's record tail): BONUS 20000 to
  40,400, then BEST PLAYERS with the record at place 6. This reverses m2r4's D7.
- **V [M2R5] v9quiet:** vq_watch takes "<carta's path> romblocks"; x_flow_go's check fires (116.217 s, flow+8 at
  124.2 s on map 2's clear course).
- **V [M2R5] map 1 at zero cost:** zcost against zc_new13 (b03cf070): banks 28 and 60 differ; FAR2's 33 B outside the
  classes are ecl_s+5 (the call's operand) and ecl_v9's code, which run counts show never run before ED_PH 3 (x_ed_clr,
  ecl_s+4, ecl_v9, ecl_v9a and sc_* 0 in TLC and both idle courses; first after ED_PH 3's first write in KRGF, TLE,
  m2rqs and m2r2gs; bank 60 never at A000h in TLC or the idle courses). Against W/m2j2_runs/m1: TLC 0 of 1,453 ticks,
  3,041 frames equal; TLE play 1 0 of 2,747 common ticks (it ends 14 ticks sooner), one more frame at tick 2596 (STAGE
  CLEAR's first picture, at the jingle); KRGF's k4f log equal to 133.0 s (ED_PH 3 at 129.0 s); I and IS: 0 logs differ.
  TLE's play 2 (map 2) differs from its tick 2 (cr_tk one lower): round 2 starts 28 VBLs sooner.
- **I [M2R5]:** the remaining +25 before READY? is the keys under T (12 frames; they overwrite T's patterns, so they
  cannot go in the texts' time as T is laid out) and the restart with round 2's set-up (13 frames, outside the change's
  code). Round 2's first 5 s (KRGF): 11.6 ticks a second (READY? and the opening 3.1 s, then 30 a second, then 13 at the
  camera's first move; m2r: 13.4; MAME 22.06): the opening's and the scroll's, not the change's.
- **Decisions [M2R5] (the user's delegation of 2026-12-12, each with its precedent):**
  - STAGE CLEAR as six sprites in the part-1 slots of HUD blocks 3-8: m2r4's option (2), m2_hud's partner slots.
  - Its exact colours in free entries, written while no pixel shows them and put back after the closing: READY?'s VO_G
    entries 62-63 (K0's rule).
  - Armed by x_ed_clr's jingle: the arcade's state 3 shows the text with $3B; the call's 3 bytes kept (m2r's xfg_v0).
  - Map 1's closing set-up taken from the wait before the shutter, not made faster: FAR30 has 7 B free, and M1D found
    that D cannot be composed in play (cell_up copies under D). The arcade's frames by event (ecl_tab's own rule).
  - Map 2's record through m2_over's tail (m2_rec): m2r4's D1.
  - stublint's GENERATED takes sclr.inc: m2i's, m2i3's and m2j2's generated includes.
- **Open, in order:** the black before READY? (+25: the keys under T, the restart; m2t, after m2pf's measure); round 2's
  first seconds (m2pf); the death's closing set-up (about 23-27 VBLs before its $30, M1D's, unchanged here).


## M2J4 (2026-12-13): map 2: RoboCop's colours (the pictures' model), the solids' flash, m2k_caps taught, the van's coin; no test ROM

Step m2j4 (branch m2j4 from main's f300c79; report build/archive/m2j4/m2j4.md). Product ROM `make rom TAG=44`
2cf3c5457b75701884e3ab132c18d86bbf1c040b09f0f48515b5061481c82ca9, not sent.

- **V [M2J4] RoboCop's feet on the screen are grey, as MAME's.** The red, magenta and cyan of m2j3's pictures
  (m2j3_vs_t01840.png, m2j3_vs_t02340.png) are the pictures' model. A dump's bands hold the palette at the next
  interrupt's entry, and tools/v9990screen.py draws each band from its first line, so the bottom band shows all 13 of
  LOW's writes (stretch F: RoboCop's bank-2 pens among them) from line 183. The writes' times (tools/v9k/m2j4/
  m2j4_lab.tcl: a watchpoint on port 61h from the frame's VI entry, R#14 with each byte) put HI 183's 13 writes at line
  positions 183.90-195.89, one a line in each line's blank (in force 184-196), HI 32's bank-2 restores (2:2-2:15) at
  32.93-45.85 and HI 227's in the blank. openMSX applies a palette write where the beam is; drawn so
  (tools/v9k/m2j4/m2j4_raster.py) the feet are grey at t01840 and t02340. Seen on every build since LOW's stretch F
  (4a1214b1, 675cd154, b03cf070 and this one), both machines: 33-35 dumps a course with a character's pen off on lines
  183 and down in the bands' model, 0 in the true raster. The magenta TIME and score at the top of m2j3's pictures are
  the same model's (the top band switched at 32 where the screen restores bank 2 one entry a line to 46).
- **V [M2J4] the sweep** (tools/v9k/m2j4/m2j4_vsmame.py: every character in the arena against MAME m2n's pixels at the
  same tick; a fault is a colour of 4 px or more farther than 56 from all of MAME's sprite colours at that tick, palette
  15 always allowed; a suspect is a matched character's colour of 12 px or more where MAME shows mostly another), 58
  dumps a course from MAME 1200 to 2340: true raster 0 faults on 4a1214b1, 675cd154, b03cf070 (CLR and CLS) and the
  final build (CLR and CLS: 408 characters, 178 matched, 71,894 px); one suspect a course, t01600, the window gunman's
  flash cell (pen 1:5 (181,189,189) where MAME shows (230,230,230), 26 px: m2f's bank-1 fit). The bands' model, as the
  positive control: 62-71 faults in 33-35 dumps a course (RoboCop's feet: (230,16,107), (90,230,206), (230,74,206)).
- **V [M2J4] m2k_caps** (tools/v9k/m2k/m2k_caps.py): --raster (the dump's true raster from PREFIX.v9pw, and the (line,
  entry) pairs where its own model differs: 6,293-6,297 on 58 dumps, all at the top, HI 32's one-a-line restores of bank
  2 against the model's switch at 32, no pixel shown differently), --mamepx (the sweep's verdicts beside its own), bank
  0 in stretch F from Way A's switch: d2s's B0_L5 (B0_flash_L5 while the van flashes) when R#22 bit 0 is set or, with
  the course's m2j3.txt, from VV_PH 8's first tick + 2 (the door's steps show layer B's first half: R#22 bit 0 clear,
  B0_L5 still in force; t01700 on the final build). On the final build: 0 character, 0 HUD, 0 band and 0 scenery pixels
  differ on 58 arena dumps a machine. On lane g (the m2clear course with m2k_hooks, 191 dumps every 20 ticks and at the
  switches, the same play as the lab's: equal hit, event, key and ED logs; W/m2j4_runs/f/g): HUD 0, the car 7,964 px
  with 0 differing; character pixels 141 at p01540 (the next item); band entries only in the cut frames (st2 and cut1 at
  467, st3 at 685, cut3 at 1099; b03cf070's lane the same entries at 468, 685 and 1099), where a scene's new bank 0
  waits for the picture that shows it (m2k3, m2k4); 35 scenery px in st3_0 and st3_1, the old picture's top rows at Y
  scroll 29 in their own bank 0 (b03cf070's dump caught scroll 33), above the window at st3_2 (scroll 36, the new bank
  0).
- **V [M2J4] the solids' flash** (FAR33 ds_sol's dso_ent, +29 B): while m3_flt is not 0, solid m3_fli - 1 is drawn with
  G_ON 1, so page 0's put_s2 draws its bank-1 and bank-3 pieces through d3_green's copies in bank 2's greens (2:7, 2:8,
  2:12; GMAP1, GMAP3), as m2i's hit flash and m2j3's crew. Beside MAME m2s and m2s2 (m2n's walk, snapshots at the
  ticks): a bar's hit green in two pictures (339-340 and 806-807, MAME's the same), a crate's break in one (683, 686,
  365), the bar's last hit in none (355: it goes at once, as in MAME). The bar shows two greens, (0,230,0) and
  (0,148,0), where MAME shows (0,208,0) and (0,142,0); the crate one, (0,197,0), where MAME shows four, (0,159,0) to
  (0,208,0) (GMAP3 maps bank 3's entries by palettes 8 and 12's votes; the crate's palette 6 pens merge into entries 1,
  5, 10 and 11).
- **V [M2J4] the hit flash under the top HUD (found by lane g, open):** on map 2 the blank writes bank 2's 1-15 with the
  top group's colours (tools/v9k/m2d/mkv9map2.py: map 1's top group in bank 2, m2k) and HI 32 puts back 2-15 one a line,
  so the flash's greens 2:7, 2:8 and 2:12 hold the HUD's colours down to lines 38, 39 and 43. The m2clear course shows a
  $09 in its hit flash at 1540 (en_flash 1) on window lines 21-68: on the true raster (the lab's writes of the same
  course) 280 of its green copy's pixels on lines 21-42 show (11,11,11) 122, (28,2,7) 92 and (11,0,0) 66, where the
  arcade draws palette 15's greens (build/archive/m2j4/m2j4_topflash_p01540_4x.png: MAME t01540 | the bands' model | the
  true raster). MAME m2n and m2q never draw palettes 0, 7 or 15 on window lines 0-42 (palette 15's highest cell at
  window line 48), so m2f's lists (bank 2 free on the top band in every stretch) hold for the arcade's two runs; d2s's
  inference foresaw this case ("another play could draw a pen they never drew on a band"). Since m2i's green copies, on
  every build; this course shows it since the van's seed (none in b03cf070's lane's dumps). Map 1's top group is in
  banks 0 and 1 (its blank's runs (0, 4) and (1, 14), mkv9map2.py), not in its flash's bank 3.
- **V [M2J4] seen beside the flash, the same on b03cf070:** the break's explosion is drawn under its solid (d3_scl2 puts
  ds_sol's entries before list 4's: the lower SAT entry wins), so MAME's first frame over the green crate (683, 357)
  shows only at its top edge; no spark at a shot's hit on a bar (MAME 340-341, 807-809).
- **V [M2J4] the van's coin:** the arcade's is $FF8008 bit 0 (obj_0c_flip $1D534: the velocity negated when ($FFB76C &
  $2F) = 0 and $FF8008 is even); $FF8008 gets +1 each 50-cycle turn of the frame waits (wait_vbl1 $17BA, wait_vbl2
  $17E8) and + $FF800A (their count) at each wait's end: the arcade's own spare time, no generator of its own.
  msx/van.asm seeds its LFSR from g_tick (the logic's ticks, mod 256) at T on the V9990, not from vbl_count. The courses
  (m2c_ana): GT and ST give the same van (seed 181 on both, vbl_count 171 and 169): D 1685, S 1740, C 2084 (MAME 1644,
  1724, 2082); b03cf070 (vbl_count's seed): D 1687, S 1766, C 2109. The seed-only build (0820462360c8a563, no flash)
  gives the same events as the final. D to S: 55 ticks (MAME 80, b03cf070 79); the van stops at the same place. 0 held,
  none lost, both machines; the passengers 16 ticks after MAME's (b03cf070 42).
- **V [M2J4] map 1 at zero cost:** zcost against main_logs/zc_new13: banks 34 and 59 differ; FAR33's 2,591 B all in
  class m2k3; FAR8's 2 B are the seed's operand in x_vb_tick (A068h). TLC equal (plays 1 and 2), TLE play 1 equal (6,026
  frames; play 2 is on map 2: its logic equal to b03cf070's on all 2,405 ticks), KRGF equal to map 1's clear (138.3 s;
  against b03cf070 to 151.3 s, on map 2), I and IS 0 logs differ, against W/m2j2_runs/m1. Run counts: ds_sol, dso_bar,
  dso3, dso_rec, dso_ent, ds_df, d3_green, d3_scl2, vv_spr, x_vb_tick and vn_coin 0 before map 1's clear in all seven
  courses; thousands after it in the four that reach map 2 (the positive control). TLC and the idle courses never map
  banks 16-21 or 34. The poison build: one map of bank 255 a course (AF06h in bank 42), the guard's 254 none.
- **V [M2J4] checks:** `make rom TAG=44` and `make test` (206 OK, 16 skipped) in one run; no far bank over 8,192 B; 255
  of 256 banks hold data; banklint, ramlint --m6 --m7, renderlint (and its self-test) and stublint pass; v9_miss 0;
  v9quiet: the same writers as b03cf070's, no new one. m2k4_sw (W/m2j4_runs/f/sw_g.log, sw_gb.log): switch 2 marked held
  on the final build (8.98 frames against its neighbours' most 7.35), not on b03cf070 (8.56 against 8.98) or m2j3's
  (8.34 against 8.84). The switch picture carries 3 ticks on all three (2.99, 2.85 and 2.78 frames a tick); its
  neighbours carry 3 a picture here and 4 on b03cf070, as the pictures fall against the logic's ticks (ticks 0-1275
  reached within -0.11 to +0.02 s of b03cf070's). By frames a tick, switch 1 exceeds its neighbours on every build
  (5.74-5.78 against 2.3-3.5) and switch 4 here and on b03cf070.
- **I [M2J4]:** that openMSX's per-write palette timing matches the real V9990 for a write in a line's blank (the
  datasheet puts palette writes in force at once; HI 183's writes are timed to each line's blank by msx/v9k/v9r.asm
  bandw); that the g_tick seed's 181 is a value the arcade could give (its coin has no fixed sequence to match).
- **Decisions [M2J4] (the user's delegation, map 1's precedent):**
  - The feet: no game change; the picture tools and the checker draw the true raster (precedent: "verify the verifier",
    m2k3's TM2A rule that a write is in force where the beam is).
  - The sweep's rule: foreign colours are faults, a wrong colour where MAME shows another is a suspect to look at,
    palette 15 always allowed (precedent: m2i's flash, whose ticks follow the course's play).
  - Item 3: bank 0 from Way A's switch by R#22 bit 0 and VV_PH (precedent: m2j2's switch at T + 59).
  - The flash through G_ON's copies (precedent: m2i's hit flash by remap, m2j3's crew); the crate's one green kept, a
    known difference (precedent: m2f's fit, "the colours nearest within the banks").
  - The explosion's order and the bar's spark: not changed here, to later steps (precedent: "fix only what was
    reported", a step's scope).
  - The coin: the logic's ticks, not the frames (precedent: the port's logic by the arcade's ticks, TIME = 29 ticks a
    second; m2h3's note). The gunman's flash pen (t01600, 26 px): m2f's fit, not changed.
  - The hit flash under the top HUD: recorded, not fixed here (the fix moves the top group's or the flash's entries:
    D2's banks and the HUD's swaps, outside this step's files; precedent: the brief's "finish what holds, list the rest
    as open", and map 1's flash kept out of the top band's banks as the target).
  - m2k4_sw's held verdict at switch 2: the ticks' grouping, not a slower switch (b03cf070 first, as the brief says; the
    switch picture's frames a tick within 0.14 of b03cf070's).

## M2PF (2026-12-13): map 2's picture rate by routine and 5 s window, on b07d2a9; no product change, no test ROM
Report: build/archive/m2pf/m2pf.md (its tables beside it). Tools: tools/v9k/m2pf/ (m2pf_prof.tcl, a PC sample every 0.2
ms of emulated time; m2pf_prof.py and m2pf_classes.txt, routines and classes by window; m2pf_w5.sh, the tables;
m2pf_lab.py, labs 63 and 64 rebased in a scratch copy). Courses: m2clear (GT), m2clears (ST), m2quiet (GT), m2quiets
(ST), map 1's KRGF, TLE, TLC; b07d2a9 = ROM 8ef8f9db.
- **V [M2PF] the sampler costs nothing:** m2clear's k4i_pics.txt is byte-equal with and without it.
- **V [M2PF] the product unchanged:** `make rom TAG=44` gives 8ef8f9db (b07d2a9's ROM) and `make test` passes in the
  same run (206 tests, 16 skipped).
- **V [M2PF] the slow windows (pictures a second, GT / ST):** round 2's first 5 s 11.4 / 11.4 (ticks 11.2-11.4; MAME
  22.06); the first stretches 10-20 s into the round 18.6, 15.6 / 18.6, 15.8 (quiet courses 10.8 / 11.2 at 10-15 s,
  12.0-14.0 at 25-40 s); T to the van 10.7 / 10.7; the fight 11.2, 22.4, 26.0 / 11.2, 22.4, 26.2 by 5 s; the
  passengers' second 5 s 14.0 / 14.4. Map 1 on b07d2a9: street 27.6-29.7, ED-209's fight 24.8-27.2 (KRGF, TLE).
- **V [M2PF] the fight's first 5 s by class** (GT, 89.3 ms a picture, 29.2 ticks a second; ST within 0.1 ms): logic
  20.6 (sl_copy 4.7), isr 19.7, bands 11.3, solids 10.0, crowd 9.5, cells 4.5, HUD 3.7, render 3.4, ground 3.0, chip 1.8,
  scroll 1.0, list 4 0.4; 110 of 25,000 samples unnamed. Map 1's ED-209 fight (KRGF): 36.8-39.4 ms a picture, logic
  5.2, gate 6.9-7.5, isr 6.4-7.0, crowd 6.0-6.8, bands 4.5-4.8.
- **V [M2PF] T to the van:** 23 pictures at 10.7 a second, 93.3 ms each; the van's job vt_run + vtt1 5.7 ms and the
  unpacker 1.6 ms a picture, the rest the fight's classes. The passengers' second window: 71.4 ms a picture.
- **V [M2PF] the drift:** m2j3's 675cd154 gives m2j3's van phases exactly; b07d2a9 gives up to 0.6 a second less or
  more per window on the same course (FAR2 and FAR34 differ, FAR31/FAR33/FAR8/code byte-equal; the first logic
  difference at tick 119).
- **V [M2PF] round 2's start (KRGF):** the hold from the first picture (142.10 s) to the play's first tick (145.07 s):
  READY?'s wait 1.1 s, the shutters about 0.9 s, the store's keys 0.42 s (vs_key at 3D00h, 144.65-145.07 s); then
  27-30 a second, 8-15 at the camera's first move (150-153 s). The restart's set-up after the intro's end: 33 frames
  (v9boot 4, gameinit 2, the V9958's tiles 3, the ISR's loads 6, the camera's columns 8, the first HUD 6.5).
- **V [M2PF] switch 1:** on the quiet courses 3.79 frames against 3.08 / 3.09 (held: the stretch's first 8 cells about 6
  ms and the sound's peak about 8 ms); on the clear courses 5.78 / 5.71, the next 6.4 / 6.3.
- **V [M2PF] form (e) on b07d2a9:** m2j2's lab block no longer links (v9draw.asm calls the product's vv_hook, vv_spr,
  vv_front, vv_part); moved unchanged to FAR34 (m2pf_lab.py), lab on against off over the fight (von 1): lab 63 costs
  3.98 / 4.31 pictures a second (GT / ST), lab 64 4.43 / 4.47; the strip's R800 time about 56-64 ms a second (GT: the
  cells' class, ce_wait).
- **I [M2PF] the model:** the fight's first 5 s = fixed 347 ms a second (isr 221, bands 127) + the logic 377 (12.9 ms a
  tick at 29.2 ticks) + the pictures 271 (24.2 ms each): 11.4 a second (11.2 measured). On map 2 the logic keeps 29-30
  ticks a second, several a picture; on map 1 it runs one a picture.
- **I [M2PF] the candidates** (bounds from the profile, none measured by a lab): the crowd's unchanged sprites (-4.8 ms a
  picture), the solids' early reject (-56 ms a second, FAR6), resident cells (-3.5), the HUD on change (-2.5; 8.6 at a
  switch), switch 1's cells ahead (3.79 to about 3.4 frames), the van's pair table (T to the van, 10.7 to 11.4), the
  leftovers (-1.5). All at their bounds the fight's first 5 s reaches about 27, at half about 17. Shared code (isr, the
  sound, the bands, sl_copy, page 0's writers) only through map 2's sites.
- **I [M2PF] (e) after the candidates:** over the fight its 57-64 ms a second make 3.5-3.9 pictures at today's 16.4 ms a
  picture and 4.8-8 at the 8-12 ms the candidates aim at; in the fight's first 5 s about 27 at their bounds becomes about
  23 with it (map 1's floor 24).
- **I [M2PF] map 2's gate (m2t):** map 1's costs 6.9-8.0 ms a picture; at that cost the fight's first 5 s goes from 11.2
  to about 8.8 today, from 27 to about 17 at the candidates' bounds.
- **Decisions [M2PF] (the user's delegation of 2026-12-12, each with its precedent):**
  - the windows from the round's start and each van phase's first tick: m2i2's and m2j3's tables;
  - map 1's reference from KRGF and TLE (TLC forces the cadence): the brief's 27-30 and 24-27;
  - the savings bounded by the profile, measured by m2pf2's own steps: K4l's profile first;
  - (e) measured with m2j2's block moved to FAR34, lab on against off in one build: m2j2's method;
  - (e) stays out, the rubble in layer B as the known difference, measured again on m2pf2's result: m2j2's rule (K4h's
    4.4 pictures a second) and map 1's boss-fight floor of 24;
  - the order for m2pf2: the fight first (24-27), then the stretches (27-30), by saving per byte (the ROM full).
- **Open, in order:** m2pf2 (candidates 1-7, each measured on m2clear and m2clears, map 1 by zcost), then (e) once more;
  m2t (the gate's cost a picture, round 2's hold, the restart's 33 frames); the logic's step (12.9 ms a tick in the
  fight: sl_copy 1.8, the solids and shots 3.8, the van 1.3, the ground 1.2).

## M2H4: map 2's logic, fourth round (weapon 1's boxes, the broken crate's wall, the punch's spark) (2026-12-13)

The brief: build/archive/m2h4/BRIEF_m2h4.md; the report: build/archive/m2h4/m2h4.md. Map 2 only; map 1 at zero cost
(only FAR6's map 2 tail changes; the page-1 patch is made on map 2's solids tick and put back off map 2).

**Verified (REA, MAME, runs):**
- obj_step3 ($4A40) takes a shot's boxes at $4A8E: $CB0E's long by its weapon (+1), then that table's long by its
  direction (+$0A); its x goes into a cleared D0, so box_hit ($7DC2) never mirrors a shot's dx. $CB0E's longs: $CB1E,
  $CB96, $CC0E, $CC86 (weapons 0-3); only obj_step3 reads $CB0E, only $CB0E's table points at $CB96.
- $CB96 (weapon 1, the 3-way) by direction 0-15 (0 up, clockwise): $CBD6 (0, 0, 4, 8) at 0 and 8; $CBE0 (2, -3, 4, 8),
  (-2, 4, 4, 8) at 1-3 and 9-11; $CBF2 (2, 2, 8, 4) at 4 and 12; $CBFC (2, -3, 4, 4), (-2, 2, 4, 4) at 5-7 and 13-15
  (read twice). Weapon 0's $CB1E: $CB5E, $CB68, $CB7A, $CB84 by twos (the port's shot_boxes, by its kinds).
- Map 1's weapon 1 (crates.inc's stack 0 at x 1232, pickup type 0) keeps weapon 0's boxes: a known difference.
- solid_punch ($1A59C) calls punch_spark_at ($5BBA) on a landing punch on solid types 6 and up but $E and $F, then
  sound $0B: the spark MAME shows at the bars (m2s 340-343, m2s2 and m2s4 807-810, gone at 344 and 811: player_spark's
  four ticks) is his punch's. The port's map 2 solids never made it; now m3_brk (crates, drums) and m3_bfl (bars) call
  pk_set (map 1's crates' ctp4 precedent): the port's pk_vis 80-83 at 340-343 and 807-810, MAME's ticks.
- Weapon 1 on the van (CLR = CLS, the lua's clear course): its first five hits at +57, +83, +84, +113, +114 from its
  first tick (1268), MAME m2n's at +56, +81, +82, +111, +112 from 1257: the 3-way's double hits come now (main had single
  hits at +83 and +113). Its energy 0 at 1597 (+329; main 1685, +417; MAME 1644, +387).
- The taker's hits (102, 109, 117) and the bike's (967, 968, 971) equal on both builds: weapon 1's boxes change none.
- Coverage: m4_* and W1_GO run on map 2's courses (W1_GO 1774 on CLR, 15 on the cut replays); robo_sprites 0 on
  every course; sth_pb 21 A1 68 at the round's first tick, CD 2C 58 from its second.

**Inferences:**
- The broken crate's wall goes at the break's next tick now (m4_pc: its bit out of the 96 row masks; x_sd_in reads only the masked solids). Not proven by tick yet: no course of ours walks into a crate's place at that tick (the lua's courses crouch two ticks after a punch); the forced course m4qF (tools/v9k/m2h4/m2h4_obs.tcl) needs its lane's m2a_watch_on (the map 2 start) and has not run.
- MAME's later van hits (+148, +177, +233, +325, +387) differ from the port's (+176, +211, +236, +262, +263, +298, +329)
  by the course (the van's path from 1366, m2j3's area), not by the boxes.
- The V9990 dumps taken at tk_go n + 1 show tick n's picture or the next by the frame's phase (807's spark, 971's
  explosion, TIME's change a tick after MAME's at 808).

**Decisions (precedent):**
- Weapon 1's own boxes on map 2 only, through FAR6's tail and a RAM patch made after map 1 (the renderer's fl_hook /
  fl_unhk RAM patches; map 1 closed as test ROM 44). Map 1's weapon 1 stays as it is: a known difference (the user's
  rule for closed maps).
- The spark through pk_set, as map 1's crates (K3k/K3n's player_spark, MAME's ticks there).
- The crate's wall: its bit out of the rows' masks at the break; its state and its flash's picture kept (m2h3's b14).

## M2K5 (2026-12-13): map 2: the top HUD group off the flash's entries, the crate's shades, POWER's first line, the spark; no test ROM

Step m2k5 (branch m2k5 from main's 741a36c; report build/archive/m2k5/m2k5.md). Product ROM `make rom TAG=44`
72f8e5c12da43b35ebf80bb3c5322ca9b8b31145796a298c168af87e2661d4a3, not sent.

- **V [M2K5] the fault (m2j4's open item 1):** on main (9ff85963) the blank (HI 227) wrote bank 2's entries 1-15 with
  the top group's colours and MID (HI 32) put back 2-15 one a line, so the flash's greens (2:7, 2:8, 2:12: d3_green's
  copies and palette 15's records) held HUD colours down to lines 38-43. m2clear's window gunman ($09) hit at 1537 on
  lines 20-36: 330 flash pixels on window lines 0-42, 50 green and 280 grey, dark red and red ((11,11,11) 122, (11,0,0)
  66, (28,2,7) 92: m2j4's 280) on the true raster (tools/v9k/m2k5/m2k5_fx.py on m2k5_top.tcl's fx dumps).
- **V [M2K5] the way chosen, the top group's entries moved (way a):** part 0 (map 1's bank-0 cell, pens 4-15) stays in
  bank 2 with its pens 7, 8 and 12 at entries 1, 2 and 3; part 1 (pens 14-15, the blues) goes to bank 1's 4 and 8, the
  hostage's only entries (palette 9: window line 142 and down in MAME m2n and m2q; tools/v9k/m2k5/m2k5_pens.py: no other
  record uses them); the greens are never written on map 2. msx/v9k/v9draw.asm m3_top remaps both parts' cells through
  M5_T0 (18 B); MID puts back bank 2's 1-3, 5-6, 9-11, 13-15, then bank 1's 4 and 8 (13 writes for 14, 52 B for 45); the
  blank's runs keep their places and their writes (the values change). Cost: FAR33 +26 B (8,148 B, 44 free), V9H2 +7 B;
  no new raster write (one fewer at HI 32).
- **V [M2K5] the remap's time:** m3_top's first remap (a nibble loop through M5_T0 for every byte) cost map 2 3.2 % of
  its pictures (m2clear GT: 1,674 against main's 1,729 over the same 82.06 s; the score's cells come several at once).
  The final loop turns each pixel pair by RRD and leaves a clear pair (0) alone (20 B a byte's turn for 32; every byte
  value of both parts' pens gives the old loop's result, by simulation): 1,741 pictures (21.21 a second, main 21.07),
  every 5 s window within -0.2 and +0.6 of main's; part 1's cells, remapped before by m2k's hc_rm, now cost less than
  there.
- **I [M2K5] way (b), the flash's entries moved (not chosen):** three entries of bank 1 or 3 written by the blank and
  put back by MID (+3 writes at each), and the pieces above line 43 sent to that bank: a test by piece in d3_green's
  copies and in palette 15's records' path, and a second flash map; more code and more raster writes than (a).
- **V [M2K5] the proof, true raster, m2clear (GT) and m2clears (ST):** the $09 at 1537: 330 green pixels on lines 0-42,
  0 other, on both machines (fx1_0, fx1_1); m2k_caps --top 32 --low build/v9k/game2/m2k3_low.json --raster --mamepx: 0
  character pixels differ in 193 dumps a machine (main: 840, from fx1_0, fx1_1 and p01540); the HUD's only in the STAGE
  CLEAR dumps (m2r5's model, as main's), band entries only in the cut frames and under STAGE CLEAR, the scenery's only
  st3_0's 35 px (a cut's frame, as main's), the car 7,964 px with 0 differing; the MAME sweep (m2j4_meta's 58 dumps a
  machine): 0 faults, one suspect (t01600's 26 px, the gunman's white below). m2k5_low.py 0 late writes; 0 held and none
  never made (m2c_ana --records, 78 of 78); v9_miss 0; v9quiet the same V9958 writers as main's; by frames a tick
  (m2j4_swtick.py) switches 1 and 2 over their neighbours as on main (5.78, 2.97; main 5.78, 2.99), switch 4 under (main
  over).
- **V [M2K5] the top group unchanged:** 118 pairs of the periodic dumps (main | m2k5, every 20 ticks, stretches A-F):
  139,295 top-group pixels of the same pattern show the same colour; the 4 that differ are p00900's score digit (1700
  against 1800 at that dump: a glyph, the course's score). Picture m2k5_top_stretches.png.
- **V [M2K5] the bottom group's first line (found by the true raster):** POWER's top line (window line 196, map 1's pen
  15) showed 14 px in another colour (yellow in stretch D, orange in E) in about one dump in ten on main's build (13 of
  its 193: cut2_2, cut2_3, gf8_2, p00940, st4_1, st4_2; p00980, gf12_1, gf12_2, p01080, p01120, s1180, p01200): LOW's
  13th write is in force from line 196 only when its three bytes go out in line 195's blank, and its blue byte fell past
  it in those frames (any write's bytes straddle a line in some frames: tools/v9k/m2k5/m2k5_low.py counts them by
  write). The group shows map 1's pens 3, 4 and 15 on its first line in every stretch (579 dumps of three courses), so
  tools/v9k/m2k3/m2k3_low.py swaps a last write of those pens with the latest write before it that is not one: D ends
  3:4, 3:6, 3:5 (60 B), E ends 2:3, 3:1, 2:4 (66 B, LOW_MAX); A, B, C and F unchanged; m2k3_nib's place unchanged.
  m2k5_low.py: 0 late writes on the final build (main: D's 3:6, E's 3:1). Picture m2k5_bottom_line196_5x.png.
- **V [M2K5] the crate's flash (item 2):** MAME draws it in four greens: (0,176,0) 70, (0,159,0) 60, (0,208,0) 55 and
  (0,195,0) 36 px at 683 (under the first fireball), 72, 59, 55, 42 at 686; main one, (0,197,0) (GMAP3 voted by palettes
  8 and 12 only, the entries they never take to 2:12). The entries 8 and 12 never take (1, 5, 6, 13) now take the votes
  of bank 3's other palettes drawn through these copies (the crates' 6, the van crew's 10), the same rule: 6 and 13 to
  2:7 (0,148,0). The crate's pen 9 (MAME's (0,159,0)): at 683 (0,197,0) 793 and (0,148,0) 160 px (main 953 and 0); at
  686 (crate 4) 844 and 170 (main 1,014 and 0); at 365 700 and 245 (main 851 and 94), (0,230,0) 68 on both. Palettes 8
  and 12's entries unchanged (their votes first). Pictures m2k5_crate_683_686_4x.png, m2k5_crate_365_4x.png.
- **V [M2K5] the crate's other shades stay a known difference:** its pens share bank 3's entries 1, 5, 10 and 11 with
  the thugs (palettes 8, 10, 12), whose votes keep them; 94 px of its pen 12 (types 6 and 7) show (0,148,0) where MAME
  shows (0,208,0) (entry 3:3, the thugs' vote). A crate-only map needs a third 256-byte page (GT1 and GT3's form) and
  code: no room (FAR33 44 B).
- **V [M2K5] the window gunman's flash white stays a known difference:** palette 4's pen 11 maps to bank 1's entry 5
  (m2f's fit), (181,189,189) where MAME's flash shows (230,230,230) (26 px at t01600, the sweep's one suspect). Bank 1
  has no free entry: 4 and 8 the hostage's (and now part 1's on the top lines), the rest shared by palettes 3, 4, 9 and
  11, so a white there changes another character's colour. The spark's white (below) is the same entry.
- **V [M2K5] the spark (item 3; m2h4's report gives its 807 picture to the drawing):** on m2h4's 748bd13d, a dump at
  each picture's close with nothing else queued (tools/v9k/m2k5/m2k5_lanepic.tcl; m2k5_pictime.py: every spk dump on
  time). Bar 1: one picture a tick (336-345); the spark (pk_vis 80h-83h) in pictures 340-343, MAME's place and drawing.
  Bar 2: the pictures close at ticks 803, 806, 808, 810, 812, 813, none at 807; pk_vis 0 in 806 (pk_f 80h), 81h in 808,
  83h in 810, 0 in 812, so the spark shows 808-811 against MAME's 807-810: its place and drawing MAME's in 808,
  obj_spark draws pk_vis 80h too (bar 1's 340). The drawing needs no change; tick 807's missing picture is the rate
  (m2pf2). Its colours: MAME's red, orange, peach (230,176,123), cream (230,208,176) and white; the port's (197,25,8),
  (230,107,0), (230,189,148) for both the peach and the cream, and (181,189,189) for the white (1:5, the gunman's).
  Pictures m2k5_spark_bar1_338_342.png, m2k5_spark_bar2_805_809.png.
- **V [M2K5] the dumps' timing:** rg_dump9 serves its queue one dump a frame, so a dump is its picture's only when
  nothing was queued before it: m2h4's 807 dump (taken at tk_go) and this step's first 340 dumps (behind m2j3_lab's sf
  dumps) showed the next picture (RoboCop crouching, the bar no longer green). m2k5_pictime.py flags them (LATE:
  captured after the next picture's close).
- **V [M2K5] seen for the logic steps (not changed here):** near bar 2 the port's pictures carry two ticks (803-813); at
  805 the port's course differs (the taker flashing, a body on the floor); crate 1's flash picture is at 365 where
  MAME's 365 already shows the explosion; at 683 MAME shows crate 5's flash and its first fireball in one picture, the
  port the flash, then the explosion; a one-tick flash shows only when a picture closes on its tick (crate 4's at 686: a
  picture on main's build and on the final build, none on this step's a2b781aa, whose pictures were 683, 685, 687).
- **V [M2K5] map 1 at zero cost (72f8e5c1; KRGF, TLC, TLE and idle on the GT, idles, m2rqs and m2r2gs on the ST):**
  zcost (main's 9ff85963, W/main_logs/zc_new15): banks 16 and 59 differ, FAR33's 2,077 B all in class m2k3, 0 bytes
  outside. TLC (plays 1-2) and TLE's play 1 equal to m2h4's 748bd13d (main's map 1) by tick and frame (1,453 and 2,747
  ticks; 3,041 and 5,999 frames); against m2j2's m1 the same as m2h4's (TLE's +1 frame at 2596 and its 14 ticks fewer:
  m2r5's); KRGF's k4f_log equal for 3,340 lines (133.0 s, m2r5's point); I and IS 0 logs differ. Run counts: m3_top,
  mt_p0, mt_rm, mt_r1, m3_cell, d3_m2k3, vv_spr, ds_sol and d3_green 0 on TLC, idle and idles, and from the round's
  change (fl_go) on in KRGF, TLE, m2rqs and m2r2gs (m3_top 102-686: the positive control). Pictures: TLC's 29 dumps
  byte-equal to m2j2's; TLE's 111 byte-equal to m2j2's but the 8 at 2525-2725 (m2r5's closing: 2600, 2650 and 2725
  byte-equal to m2r5's own run). The poison build (V9K_POISON=1; lab2, idles, TLE): one map of bank 255 a course, PC
  AF06h in bank 42 (the known one), the guard's 254 none. Lints: banklint 0, ramlint --m6 --m7 0 new overlaps,
  renderlint PASS (its self-test catching both), stublint 0; no far bank over 8,192 B; `make rom TAG=44` and `make test`
  in one run (206 tests OK, 16 skipped).
- **Decisions [M2K5] (the user's delegation of 2026-12-12, each with its precedent):**
  - way (a), the top group's entries moved off the flash's: map 1's rule (its top group off its flash's bank 3), by
    its purpose: no entry the flash draws carries HUD colours; part 0 stays in bank 2 on entries the flash never uses;
  - part 1 in bank 1's 4 and 8, the hostage's: m2f's lists (a top-band entry free in every stretch), checked against
    MAME m2n and m2q (she is never above window line 142);
  - the remap made cheap in the same step (RRD, clear pairs skipped): the rate is m2pf2's to raise, never this step's to
    lower (map 1's K4l and m2pf's measures);
  - LOW's last write off the first line's pens: m2k3's stretch rule (characters' slack kept at 2 or more) and zero
    glitches (a pixel the arcade keeps must not change between pictures);
  - the crate's pen 9 to 2:7 and its other shades left: characters first (the thugs' votes kept), no room for a third
    table (the ROM full, docs/ROM_BUDGET.md);
  - the gunman's white and the spark's left: no character loses a colour for another's (D2's banks, m2f's fit);
  - the spark's drawing unchanged: fidelity checked by picture-exact dumps before any change (verify the verifier).
- **Open, in order:** m2pf2: tick 807's picture (two ticks a picture at bar 2) and the one-tick flashes the grouping
  drops (crate 4 at 686 on one build, MAME's crates at 915 and 917); m2t: the crate's break order (MAME's flash and
  first fireball in one picture), the taker's and RoboCop's flash pictures (m2h4's items 3); the crate's four greens
  and the gunman's white only with a free entry or table (known differences until then).

## M2PF2: map 2's logic made cheaper, the rate's logic half (2026-12-13); no test ROM

The brief: build/archive/m2pf2/BRIEF_m2pf2.md; the report: build/archive/m2pf2/m2pf2.md. Map 2 only; map 1 at zero cost
(only FAR6 changes, a bank map 1 never maps). The renderer's half is m2pf3's.

**Verified (runs, m2pf's sampler, by-tick logs):**
- The baseline, 2acb836 (748bd13d): the van fight's first 5 s (CLR, FS-A1GT) 10.20 pictures a second, 29.80 ticks, the
  logic (classes logic + solids + ground) 378.8 ms a second = 12.71 ms a tick; FS-A1ST 11.40 pictures, 12.68 ms a tick.
  m2pf's b07d2a9 had 12.9 ms a tick there: m2h4 moved the logic's cost by no measurable amount.
- Three savings, FAR6 only (+78 B), each measured on its own (the whole round's samples, both machines alike):
  S1, m3_sbx's map 2 shots tested against the solids' boxes only when within reach (a shot of codes 0-31 at least the
  box's half width + 40 px from it can meet it in no box and no move of this tick: shot_vel3's |vx| <= 12, 13 with
  add_88's carry; shot_boxes', shot_boxes2's and w1_img's |dx| + half w <= 24): its routines 2.49 -> 1.27 ms a second.
  S2, sdt_go's objects 256 px or more from him passed at once (the loop's own test first): 12.0 -> 10.7 ms a second.
  S3, x7_run's free blocks and blocks of another type than 0Eh passed without x7_one's call: 6.4 -> 4.4 ms a second.
- The logic a second, 2acb836 -> m2pf2: the fight's first 5 s 378.8 -> 369.9 ms (FS-A1GT), 380.5 -> 368.6 (FS-A1ST);
  the passengers' second 5 s 347.3 -> 332.6 and 345.9 -> 332.8; the pictures there 10.20 -> 11.60 and 11.40 -> 11.60,
  14.20 -> 15.40 and 14.40 -> 15.40. Round 2 in all: 1,657 -> 1,685 pictures (FS-A1GT), 1,669 -> 1,688 (FS-A1ST).
- The logs by tick (m2c_log, cr5_hits, cr5_ev, k4i_keys, k4j_ed, cr2_log) of CLR, CLS and QUI equal 2acb836's but for
  times, the renderer's camxw and the van's fields before vn_init (von 255: VN's bytes then are the tile cache's).
- **QUS (the FS-A1ST's quiet course) moves, and it moves on 2acb836 too:** a timing-only lab (2acb836 with a delay loop
  in x_sd_tk2, no logic changed) moves it exactly as S2 and S3 do (two more rider shots, effects 52 at 1089 and 1092,
  bullets in E550h and E570h); S1 alone does not move it. The cause, by a write watch on 2acb836's QUS: at tick 1087 the
  V9958's column job, run in the spare time (wait_tick > feed_step > feed_one > fo_t > issue_tile > it_w > tc_get,
  msx/tiles.asm tcg4: tc_slot[the victim's old tile] = FFh), writes FFh into rider 1's en_hitp (VR_BLK+27, D25Fh), and at
  1088 into his en_f1e (D263h): he fires no more. The van's state lives in the tile cache's RAM (VN = tc_slot+64, VR_BLK
  = VN+260, both to tc_slot+512: msx/van.asm), taken as free from the set-up's end; on the V9990 edition tc_load loads
  nothing, but tc_get still keeps tc_slot, tc_tile and tc_ref for every tile the column job asks for. How much of that
  work a picture's spare time holds decides which van bytes are hit and when: the van's logic follows the picture rate.

- Map 1 at zero cost: only FAR6 differs from 2acb836 (zcost.py), and FAR6 is never mapped on map 1 (bank 32 at A000h 0
  times on TLC, I, IS and the poison IS); TLC, TLE's play 1, KRGF to 133.0 s, I and IS equal by tick to m2j2's
  baseline (m2h4's results); this step's routines run 0 times on those courses and on lab2 (map 2) m3_sbx 21,788,
  sdt0 122,206, x7r_n 157,020; poison: bank 255 only at AF06h in bank 42, the guard's 254 at boot.
- The forced course m4qF (m2h4's lane, with m2a_watch_on) reaches round 2 now: breaks at ticks 283, 494, 699, 739 and
  763, equal on both builds; RoboCop punches from about 30 px and its six R ticks take him 10 px, so it never meets the
  broken crate's place at the break's next tick: m2h4's open item 0 stays open.

**Inferences:**
- Any change of map 2's picture rate (m2pf3's renderer savings too) moves the column job's writes and with them the van's
  riders, their shots and what follows. The arcade has nothing like it (its riders' +$1E comes from their record).
- The same writes may hit other van fields (vn_x, vn_hp, VN_PS ...) on other courses; and tc_slot's other tenants on
  other maps (clr_ev at tc_slot+43, B5Q_SET at tc_slot+404) if the column job runs while they live. Not checked.

**Decisions (precedent):**
- S1 rejects at + 40 against shot_hit's PACE1 reject at + 33: the reach of one tick's move added (PACE1's precedent:
  a miss that leaves nothing behind; th_sboxes's own miss, Z and A 0).
- S2 keeps sd_tix and the count for the near objects only: the far ones never read them (the loop's precedent).
- The column job's writes into the van's RAM not fixed here: the fix is a logic change in shared code map 1 runs
  (msx/tiles.asm or msx/scroll.asm's feed, outside this step's files), so it is reported, not hidden (the brief; m2j4's
  coin moved to g_tick by its own step). The fix proposed: on the V9990 edition the column job's tile bookkeeping off
  on maps 2-7 (a page-1 RAM patch of tc_get made after map 1, as m2h4's sth_pb), proved by tick against a build whose
  QUS no longer moves with a timing-only lab.

## M2Y: the V9958's column job off the van's RAM on map 2 (2026-12-14); no test ROM

The brief: build/archive/m2y/BRIEF_m2y.md; the report: build/archive/m2y/m2y.md. Clone W/m2y, branch m2y from main's
9e64d70 (m2k5 and m2pf2 merged); runs in W/m2y_runs. The fix's build cb97e0e4 (W/m2y_runs/f1); the head's product ROM
in the report (not sent).

**Verified:**
- **V [M2Y] the writers** (tools/v9k/m2y/m2y_wp.tcl: a write watch on tc_slot D100h-D2FFh and tc_tile D300h-D4FDh, by PC
  and bank and tick; main's 92ed5662 on CLR, CLS, QUI and QUS): tc_get's bookkeeping (tcg4+5: FFh into tc_slot[a victim's
  old tile]; tcg5+5: the victim into tc_slot[the new tile]; tcg5+1/+3: tc_tile) for its two callers on map 2, the column
  job (it_w+7: 1,263-1,526 calls a course) and the solids' cells (msx/solids.asm sdf_free+58: 44-83); FAR5's bk_slot
  (+34: FFh into tc_slot[a held slot's tile]; +20/+24: tc_tile) for the mover's holds (ticks 70-1,061); the rest is the
  van's own code, the clear's (ecl_m, ecl_n, vue_e1 at D12Bh-D133h from the van's death on), tc_init, the map change
  (xr_clr, hcg1, flr2) and the van's set-up (PC 359Ah, page 0, before vn_init).
- **V [M2Y] why the job runs while the van lives:** the camera stops at x 1024 (cx 64) and the V9958's ring lags it (it
  is fed only in the spare time): at vn_init col_hi is 76 (CLR) or 64 (QUS), the map's last column 79, so the job draws
  columns for 157 ticks after vn_init on CLR (1268-1425) and to QUS's end (1030-1116); with the timing-only lab (2,000
  turns in x_sd_tk2, m2pf2's d1) col_hi is 28 at vn_init and the job runs through the whole van fight (CLR 1268-2271).
  The camera does not move then; the job stops only when the ring holds [cx - 1, cx + 17] or the map's last column.
- **V [M2Y] the hits on main's head:** tc_get's writes into tc_slot+64-511 from vn_init on: CLR 5 (tcg5, 1285-1383), QUS
  4 (1062-1116); with the delay lab (7eb46e42) CLR 80 and CLS 81 (1268-2240). The positive control, 2acb836's QUS
  (748bd13d): tcg4+5 FFh into D25Fh at 1087 and D263h at 1088 (rider 1's en_hitp, en_f1e), m2pf2's, 13 writes from vn_init
  on. On main's head none of these courses' logged logic changed: the bytes hit there were none the logs follow.
- **V [M2Y] the fix** (msx/far6.asm m4_w1on, from map 2's first solids tick; TG_GO at 5853h in the turbo R's RAM copy of
  page 1): 0 writes by tc_get or bk_slot into tc_slot from vn_init on, on CLR, CLS, QUI and QUS, with and without the delay
  (d1 1462156a); the only ones are the start-up's at tick 0 (before the hook; 61 into tc_slot+64-511, before the van's
  set-up). bk_slot's tc_slot writes: 0 (tc_tile FFFFh from the hook on). TG_GO runs in 441-518 ticks a course.
- **V [M2Y] what the job's work is for on map 2:** fo_col_done (66-80 runs a course) sets fo_dirty for the field objects
  whose strips lie in the column done (fo_dirty's nonzero writes 1,884-2,117 a course), the V9958's field jobs; the fix
  keeps the job's flow (cj_row, cj_col, col_lo, col_hi, fo_col_done, the V9958's commands), only tc_get's body is
  skipped (its callers use A alone: it_w, sdf_free, mcell_far's mc_go). bk_slot reads tc_tile[the slot], never tc_slot.
  The scroll's own state lives at E001h-E008h, outside the tile cache.
- **V [M2Y] the logs by tick, main vs the fix** (m2c_log, cr5_hits, cr5_ev, k4i_keys, k4j_ed, cr2_log): equal on CLR, CLS,
  QUI and QUS but for m2c_log's T fields 17-20 (von, vx, vhp, vnp) before vn_init, the tile cache's bytes there (now the
  start-up's: vx 122 where main had 255), and camxw. The records: 62 made of 62 on CLR and CLS; 0 held, 0 lost.
- **V [M2Y] the timing-only lab:** QUI and QUS equal with and without the delay, on the fix and on main, but for camxw
  (P and PH lines). CLR and CLS differ by the delay on both builds alike: record 65 ($02 v1, a gunman up high) made at
  tick 1165 in field slot 4 (cur_slot 6) without it, field slot 0 (cur_slot 2) with it; and the clear's VBL-timed events
  (cr5_ev S at 2022 or 2023; the course's end 2297, 2298 or 2299).
- **V [M2Y] the riders' fire** (tools/v9k/m2y/m2y_fire.py: each eb_fire with the working slot's $01 v5, rider 1 at the
  van's x - 40, rider 2 at x - 16; MAME's fired lines matched by tick, source and direction), the same on main and the fix:
  QUI and QUS rider 1 8 shots (1048-1057, 1083-1092), all 8 MAME m2q's to the tick and the pixel; rider 2 3 shots (1048,
  1079, 1110), 1079 and 1110 MAME's, 1048 not in MAME. CLR and CLS (the van at 1268, MAME m2n's at 1257: + 11) rider 1 7
  shots (1286-1295, 1321-1327), rider 2 8 (1286 ... 1446): MAME's two bursts at 1275-1284 and 1306-1313 come 11 ticks
  earlier from 2-4 px off; rider 2's 1317 and 1348 match MAME's 1306 + 11 and 1337 + 11.
- **V [M2Y] map 1:** zcost.py against W/main_logs/zc_new18: only bank 32 (FAR6) differs, 0 bytes outside the classes;
  FAR6 at A000h 0 times on TLC, I, IS and the poison IS; TLC plays 1-2 equal (1,453 ticks, the frames equal), TLE play 1
  equal on its 2,747 ticks with m2pf2's frames, KRGF's k4f_log equal for 3,340 lines to 133.0 s, I and IS equal (against
  W/m2j2_runs/m1); TG_GO, m4_w1on and m4w_tg 0 runs on TLC, I and IS (lab2, map 2: 563, 10,468, 10,468).
- **V [M2Y] map 1's tenant** (tools/v9k/m2y/m2y_clr.tcl, tc_slot+0-63 with st_map and ED_PH): tc_get's and bk_slot's
  writes there on map 1 only at ED_PH 0 (the street, before ED-209's arrival: 116 a course on KRGF, KRGS and TLE, 23 of
  them into clr_ev-clr_vl; 250 on TLC and 348 on TLES, which never reach him); from his arrival (ED_PH 1) through his
  death (3) and the clear (4) to the change into map 2: 0, on KRGF (FS-A1GT and FS-A1ST) and TLE (FS-A1GT); the clear's
  own writes there 796-799 (ED_PH 3). TLE on the FS-A1ST (TLES) never reached ED-209 (its walk is the FS-A1GT's): no
  measure. Map 1 unchanged. On map 2 (main's head) the job also wrote tc_slot+0-63 once from vn_init on (CLR, CLS, QUS;
  14 times with the delay), the clear's bytes there; 0 with the fix.
- **V [M2Y] the rate** (tools/v9k/m2y/m2y_rate.py: pictures by 5 s window): CLR 1,685 -> 1,690 pictures (the windows
  within 0.8 a second: the van's first ones 11.80 -> 12.20 and 19.60 -> 20.40), CLS 1,686 -> 1,680: no change beyond the
  windows' noise; the job's work stays (the fix skips only tc_get's bookkeeping).

**Inferences:**
- **I [M2Y]** Record 65's field slot follows the picture rate through the V9958's field-object job, which runs in the spare
  time here too (FIX27's erase before a killed gunman's handover: msx/field.asm fo_handover, msx/fojob.asm fo_h5): present
  on main and on the fix alike, not the tile cache's writes. Its effect on these courses is the slot's index alone (the
  same record, place and state).
- **I [M2Y]** The clear's events move with the picture rate because the clear is timed by VBLs (clr_vt, clr_vl): by design
  (m2r5's clear by frame).
- **I [M2Y]** The other maps' tenants of tc_slot and tc_tile (B4, RF_*, B5Q_SET, B6O, CG_ST, K7SL, KID; map 3's crane VN)
  meet the same bookkeeping if the column job or a hold runs while they live: those maps' steps. TG_GO puts tc_get back at
  its first call off map 2, so maps 3-7 keep main's behaviour.

**Decisions (precedent):**
- D1, form A (tc_get returns at once on map 2, a RAM patch put back off map 2), not form B (the job stopped at feed_step):
  only the bookkeeping goes; fo_col_done, the job's flow and the callers' registers stay. Precedent: m2h4's sth_pb and
  W1_GO; m2pf2's proposal.
- D2, tc_tile set to FFFFh when the hook goes on: bk_slot writes tc_slot only for a slot holding a tile. Precedent:
  msx/ed25pic.asm's unlink of the slots before $25's spawn (F12b2's foreign write by tcg4).
- D3, tc_get's 3 bytes changed with the interrupts off and their state kept (ld a,i / di / jp po): the restore runs in
  tc_get's own call, which the pump's jobs may make on other maps (pmp_fd's note). Precedent: m4_w1on's operand-first
  order, made atomic here.
- D4, map 1 unchanged: the watch's 0 writes from ED-209's arrival on (the brief's rule).
- D5, record 65's slot and the clear's VBL timing reported, not changed: present on main, not the tile cache's (fix only
  what was reported; m2pf2's precedent of reporting a second cause).
- Open: m2h4's open item 0, the broken crate's wall lab (item 5): not run in this step's time.

## M2PF3: map 2's picture rate, the renderer's half (2026-12-14); no test ROM

The brief: build/archive/m2pf3/BRIEF_m2pf3.md; the report: build/archive/m2pf3/m2pf3.md. Map 2 only; map 1 at zero cost
(banks 19-21, map 2's head, never mapped on map 1; FAR33's moved code never run there).

**Verified (runs in W/m2pf3_runs, m2pf's sampler, by-tick logs, dumps at each picture's own frame):**
- One saving, candidate 3 as **the store's order** (map 2's data only, tools/v9k/m2d/mkv9map2.py store_swaps): 654 keys
  cell_up sent by the CPU (the most sent first, over CLR, CLS, QUI and QUS) take the store places of keys no course
  loaded ([VS_KF 496, V9_NSTORE 1,552)), with the same flips; the records' pieces renamed. CPU uploads a picture on
  CLR: the fight 4.31 -> 0.11, the passengers 4.59 -> 0.03, the round 1.43 -> 0.07; the fight's cells class
  4.99 -> 2.78 ms a picture, chip 1.86 -> 0.81.
- Rates, base 92ed5662 -> 7fbaa0f1 (FS-A1GT CLR / FS-A1ST CLS): T to the van 10.66 -> 14.03 / 10.66 -> 12.38; the
  fight's first 5 s 11.60 -> 13.00 / 11.80 -> 13.60; the passengers' second 5 s 14.80 -> 17.40 / 15.20 -> 17.20; round
  2 1,684 -> 1,751 / 1,685 -> 1,751 pictures; no 5 s window slower.
- **The door's step read vn_sm before vn_init:** m2j3's vn_dstep (msx/van.asm) starts the door when vn_sm is not 0.
  Until vn_init (T + 63) vn_sm holds the tile cache's FFh, written at tick 122 by tcg4. The base reached Way A's step 9
  at T + 73; candidate 3 alone reached it at T + 59, and the door began at T + 60. Its cells went over the rubble's
  composites under the van from T + 70 on: grey bars, not in MAME. Fixed in msx/v9k/v9van.asm vs9: the door's step
  only from ED_PH 2 (+7 B in FAR33).
- Pictures by the true raster, base against final: 255 of 264 common ticks equal on the FS-A1GT, 255 of 261 on the
  FS-A1ST. The rest:
  - RoboCop's hit flash in the other phase (the flash is every other picture by v9_npic);
  - the shot's one-tick spark, pictured on one build only;
  - Way A's switch 8 ticks sooner.
  m2k_caps --raster --mamepx: char, hud and band 0 differing on all four sets. v9_miss 0, v9_ovmax 22 as the base's.
- The logic: cr5_hits, cr5_ev, k4i_keys and k4j_ed equal the base's on CLR, CLS, QUI and QUS. m2c_log differs only in
  the van's fields while von is 255 and one camera word. QUS did not move.
- **The door's patterns overlap the rubble's composites, on the base too.** VD_P0 = 1972 assumes the rubble makes 20
  composites (1952-1971); CLR's arena makes 26 (1952-1977). From the door's steps 5-6 (T + 398, ticks 1603-1604), the
  six composites named under the van at screen x 192-239 hold the door's cells (the base's patterns 1972-1977 at 1821
  differ from 1418's).
- The dumps asked at sat_close's entry (m2k5_spk.tcl) can show the older picture: rg_dump9 takes the next VI's exit,
  and a VI between sat_close's entry and the ready mark leaves the last picture up (the base's 307 equalled m2pf3's
  306). tools/v9k/m2pf3/lane_pic.tcl asks at the ready mark; p3_same.py keeps a dump only if it was taken between its
  picture's show and the next.
- m2k5's items at the new rate (CLR):
  - Tick 807 still unpictured: bar 2's spark picture is still not made.
  - Crate 4's 686 is pictured; MAME's 915 and 917 are not, on either build.
  - Switch 1's picture: 5.76 -> 4.92 frames a tick (the neighbours' most 3.36 -> 2.86); switch 4's excess
    0.82 -> 0.24.
- m2h4's: the taker's flash first pictured at 102 (base 103), MAME's 102; RoboCop's 114-120 on both builds.

**Inferences:**
- The 654 cold keys are cold on other courses too: only four courses were probed. A course that loads one pays the
  CPU's upload, as the base paid for the hot ones; the pixels are the same.
- The crowd gate (m2t) at map 1's 6.9-8.0 ms a picture would take the fight to 9.6-10.0 (GT) or 9.9-10.3 (ST)
  pictures a second, and the slowest street window to 12.0-12.5. The model (fixed costs a second, renderer a picture)
  fits m2pf3's windows within 2 %.

**Decisions (precedent):**
- The store's order rather than new VRAM: the store is map 1's own path (K3f, F16), and its unread places are the
  cheapest resident room.
- The door's guard: vr0's own ED_PH 2 tests before it reads the van's state, and the brief's rule that nothing seen
  changes.
- Not done here:
  - The door's overlap: it is in msx/van.asm, outside this step's files, and on the base too; reported, as m2pf2
    reported the column job.
  - Candidates 1 and 4: both need shared code that map 1 runs (page 0's per-piece path, FAR30's hud_sprites).
  - Candidate 6: worth at most 0.4 ms a picture.
  - Form (e): K4h's rule's first condition (24 pictures a second) already fails at 13.0-13.6.
## M2TB: map 2's data chain as make targets (2026-12-14); no product change, no test ROM

A fresh clone's `make rom` now makes every file the V9990 build reads for map 2, from the arcade set and MAME's runs.
Before this step map 2's data came only from the build tree: hand-run tools, copied run folders, and the rom rule's
`$(wildcard)`, which gave a ROM without map 2 when the files were missing. The rules live in tools/v9k/m2tb/m2chain.mk,
which the Makefile includes after tools/v9k/map2.mk (left unchanged). The report is build/archive/m2tb/m2tb.md.

**The chain, in make's order** (`make rom` runs it through v9inc's v9game2; each step only when a file it makes is
missing or older than the data before it):
1. MAME runs m2n and m2q: map2.mk's `$(V9CAP2)/v9cap.stamp` and `$(V9CAP2Q)/v9cap.stamp` (v9cap2, v9cap2q: `make walk`
   with MAMEENV, MAMEHEADLESS and -seconds_to_run 150 and 100) into build/v9k/mame2.
2. Map 2's layers: `build/v9k/map2/layers.npz` from the captures, by `make v9map2` (v9layers.py with V9K_MAP=2, then
   m2bcheck.py).
3. m2b's parts that d2s and m2f read: `build/v9k/m2b_runs/m2b.stamp`. It runs l1l4common, l1l4_layers, l1l4_bands and
   l1l4_rom, then m2b_l4t.py into synth/l4t, then l2l3cells and l2l3fit, then m2bspr_census.py. Last comes
   m2bspr_fit.py with M2BSPR_ONLY set to the four fits d2s reads: T1_2b_k00_generic_map_f02, T1_3b_k00_generic_map_f02,
   T1_2b_k00_generic_F and T1_3b_k00_generic_F.
4. d2s in build/v9k/d2s_runs: d2s_bank0.py (bank0.npz, bank0.json), then d2s_sprites.py and d2s_refit.py
   (refit.json), then d2s_carry.py (carry.json) and d2s_arena.py (arena.npz, arena.json).
5. m2f: build/v9k/map2_m2f's fit.npz, hud_swaps.json, car.npz and sprites2.npz, by one run of map2.mk's `v9m2f`.
6. The van: build/v9k/game2/v9van.bin and m2j2.inc from tools/v9k/m2j2/mkv9van.py. This step also has its tools among
   its prerequisites: mkv9van.py, m2j/v9vana.py, tools/vanframes.py and zx0.py.

After that, map2.mk's v9game2 runs at every build, as before: mkv9map2.py, m2i3_hud.py, v9p2, then v9inc's v9mt.py.
Since m2pf3, mkv9map2.py also reads tools/v9k/m2pf3/p3_keys.json, the store's order. Its store_swaps skips the swaps
when the file is missing, so the file is a prerequisite of v9game2: a missing one is an error.

**The rules' form:**
- Steps 1-5 have data prerequisites only, like map 1's capture (K3f).
- m2b's and d2s's tools get their run folders as absolute paths. m2b_l4t.py links L4t's layers.npz and layers.json
  to l1l4's by M2B_RUNS's own path, so a relative one gives broken links: the first fresh clone stopped there.
- m2b's run folders, d2s's refit.json and sprites.json are .SECONDARY. A tree without them stays up to date: the build
  snapshot holds only d2s's bank0.npz, bank0.json, carry.json and arena.npz.
- Map 1's data that the chain reads is an order-only prerequisite: build/v9k/map1/sprites.npz, map 1's MAME capture,
  m2f_gen.py's build/v9k/game/v9c1-4.bin and build/conv/enemies_spr.inc.
- To remake after an edit of a tool of steps 2-5: `make v9m2chain`. It runs make's -W on m2n's stamp: steps 2-6 again,
  every file kept until it is remade, and no MAME run.
- On the V9990 build a missing map 2 file is an error before mkrom, with its name. The files checked are V9K2_ROMFILES:
  game2's v9c5-7, v9p, zxfar, zxtit, v9van and lo7 .bin, and v9zx, m2k3, m2j2, m2i and m2i3w .inc. v9inc's three
  `if [ -f ]` copies are now one plain cp.

**Verified (V):**
- **V [M2TB]** Steps 3-5 run again here from the build's mame2 and map2, in 873 s: m2f_fit 355 s, d2s_refit 182 s,
  d2s_arena 69 s, m2bspr_fit 53 s, d2s_bank0 52 s, m2bspr_census 48 s, l2l3fit 38 s.
  - Byte-equal to the build's: every d2s file and every map2_m2f file.
  - Byte-equal to m2b's archive (build/archive/m2b/runs): l1l4 (runs.pkl, layers, bands, rom), synth's L4t and the
    census.
  - The four fits are equal but for their run time ("seconds"). The archive's two _F fits also lack two keys that the
    current m2bspr_fit.py writes (objective, start).
  - l2l3's fits.json lacks the L2h and L2t variants, which d2s does not read: bank0 is byte-equal without them.
- **V [M2TB]** v9game2's tools, v9mt.py and mkv9van.py, run again, give every build/v9k/game2 file byte-equal.
- **V [M2TB]** A file trace (tools/v9k/m2tb/m2trace.py, Python's audit hook) of every tool of the chain gives its
  inputs:
  - mkv9map2.py reads map 1's build/v9k/game, map2/layers.npz, the four map2_m2f files and d2s's bank0.npz;
  - m2i3_hud.py reads the arcade set and m2n's palette dumps at tick 400;
  - mkv9p2.py reads d2s's bank0.npz and carry.json;
  - mkv9van.py reads the set, maincpu.bin, stagepal2's frame_pal and frame_palx, and d2s's bank0.npz and arena.npz;
  - d2s_sprites.py and d2s_refit.py also read map1/sprites.npz;
  - m2bspr_census.py also reads map 1's MAME capture (mame/m1);
  - m2f_gen.py also reads build/v9k/game/v9c1-4.bin and build/conv/enemies_spr.inc;
  - no step writes outside its own folders.
- **V [M2TB]** In W/m2tb, which has W/main's build tree and file times:
  - On 61d2e53, `make rom TAG=44` takes 101 s with the rules and 100 s with main's Makefile. Both give cb97e0e4, with
    no MAME run, and the commands differ only in v9inc's cp.
  - After main's e6d3e2e (m2pf3) was merged, one `make rom TAG=44` gives main's 8c21b197 in 100 s, with no MAME run.
- **V [M2TB]** The first fresh clone (61d2e53 with the rules) stopped at m2b_l4t.py after 541 s and 19 MAME runs:
  - The cause: L4t's links to l1l4's layers were broken under a relative M2B_RUNS. The rules now pass absolute paths.
  - Continued with the fix, it took 954 s more, with no MAME run, and gave cb97e0e4.
  - Against W/main's tree, every file of mame/m1, mame2, map1, map1_A, map2, map2_m2f and d2s_runs is byte-equal.
    Exceptions are the MAME runs' run.log, timeline.txt and trace.txt, which hold the clone's path.
  - map2_A is not made: the ROM never reads it (v9win2's window A, m2b's).
  - game2's v9h.bin and lo7.bin differ, because main had moved on to m2pf3's store order.
- **V [M2TB]** The notebook's restore follows HANDOFF_NOTEBOOK section 3 step 13: W/main's build/ copied into a fresh
  clone of m2tb, every file touched, the test ROM removed. In both runs no MAME ran and no step of the chain ran again:
  - on a9c7c9a it gave cb97e0e4 in 100 s;
  - on 55a16ab, after the merge, it gave 8c21b197 in 103 s.

- **V [M2TB]** A fresh clone of 55a16ab (main's e6d3e2e with m2tb) with an empty build/:
  - `make rom TAG=44` gives 8c21b197f6dba79a86df9debdb56e49ccd4c0401a5c3acad8a3f87ec49dc9371, main's product ROM,
    in 1,374 s (22.9 min) with 19 MAME runs. 17 of the runs are map 1's and the arcade's references, two are m2n and
    m2q. The build/ is 546 MB.
  - Against W/main's build/, every file both hold is byte-equal except MAME's run.log and the v9k captures'
    timeline.txt and trace.txt (the clone's path).
  - The files only W/main holds are other targets' and not the ROM's:
    - the MSX2 edition's build (V9K_ROM=0: rom/game.*, rom/*_tab.inc copies);
    - the lab builds (rom/game_v9k*, game_v9k_test44_poison.*) and conv/sccfx.* (SCCFX_ON);
    - map2_A (v9win2, m2b's window A) and an old far24g label file.
- **V [M2TB]** `make rom TAG=44` and `make test` in one run in W/m2tb: the ROM 8c21b197, 206 tests OK (16 skipped), no
  MAME run.

**For m2t (test ROM 45's fresh-clone build):**
- A fresh clone of main after m2tb's merge needs only `make rom TAG=45`, about 23 minutes on this Mac. No hand-copied
  file and no two-step `make v9game2` first are needed.
- A new hand-run tool whose output the ROM reads needs a rule in m2chain.mk, made from data, and a new game2 file that
  mkrom reads goes into V9K2_ROMFILES. m2t's own data in mkv9game.py (v9cls.inc, V9_ENVT) needs none: v9game runs at
  every build.
- After an edit of an m2b, d2s or m2f tool, `make v9m2chain`, then the snapshot re-packed (handoff pack.sh).
- On the notebook the restored snapshot needs no MAME (V above). A fresh clone there needs MAME 0.289 and this numpy for
  the same bytes (I below).

**Inferences (I):**
- **I [M2TB]** The m2b parts keep their bytes on any Mac that has this numpy and Python (3.14.8), because the npz files
  carry no time. A newer numpy may change the fits' floating-point search: d2s's and m2f's files would then differ, and
  so would the ROM's map 2 banks.
- **I [M2TB]** The build tree's mame2 came from MAME 0.289. A different MAME on the notebook could make other captures
  in a fresh clone. The restored snapshot never runs MAME (V above).

**Decisions (precedent):**
- D1: no tool among steps 1-5's prerequisites. In W/main the tools' checkout times (12-12 23:51) are newer than the
  hand-made data (12-12 18:01-22:46), so tool prerequisites would remake the whole chain on the first build there, MAME
  excepted. Precedent: map 1's capture's rule (K3f: made once, `make v9cap` again).
- D2: .SECONDARY for the folders the snapshot lacks. Precedent: REPRO1's rule, under which a fresh clone builds
  everything and a full tree nothing more.
- D3: the van's rule keeps its tools as prerequisites: it takes under 1 s, and m2pf3 may change mkv9van.py. Precedent:
  map 1's conversion stamps ($(V9CONV)).
- D4: only what d2s and m2f read. That leaves out 95 of the 99 fits, l2l3's L2h and L2t variants, l1l4_lines and the
  previews. Precedent: the rom rule makes only the ROM's inputs; previews have their own targets (v9previews, v9prev2,
  v9m2fprev).
- D5: map2.mk unchanged. Its v9map2.stamp rule lists the converters, so the chain uses map2/layers.npz instead.
  Precedent: D1, and the brief's rule that tools/v9k/ takes only entry points.
- D6: data that steps 3-5 read but every build remakes, or that is map 1's, is an order-only prerequisite: map 1's
  stamp, v9game, enemies and images. It is made first when missing, and its time never remakes map 2's. Precedent: the
  closed map 1 keeps its bytes; K3f's stamps.
- D7: the fresh clone is of branch m2tb, that is main's head with m2tb's commits; main's head alone has no chain to
  test. After main moved (m2pf3), main was merged in and the proof was made again against main's new ROM, 8c21b197,
  as the main thread asked.
- D8: `make v9m2chain` uses make's -W on m2n's stamp, so every file stays until it is remade. Precedent: never lose
  work.

## M2TF: m2t's first fixes, the door's patterns and the break's order (2026-12-14); no test ROM

The brief: build/archive/m2tf/BRIEF_m2tf.md; the report: build/archive/m2tf/m2tf.md. Map 2 only; map 1 at zero cost
(zcost against main's 8c21b197: banks 34 and 59 differ, FAR8's 8 bytes never run on map 1, FAR33's 2,858 B in class
m2k3). The product ROM d20900d7 (`make rom TAG=44` and `make test`, 206 tests OK), not sent.

**Verified (runs in W/m2tf_runs; CLR and QUI on the FS-A1GT, CLS and QUS on the FS-A1ST):**
- **V [M2TF] The door's patterns over the rubble's composites (m2pf3's finding), fixed.** msx/van.asm VD_P0 1972 ->
  2048: the door's 40 patterns are 2048-2087, past msx/v9k/v9van.asm's VV_NCX (2048, the composites' cap), with an
  assembly-time guard there. Map 2's B patterns take 1024-1951 (n + 1024, n < 928) and the composites 1952 up to
  VV_NCX, so the door's range is past both by construction.
  - tools/v9k/m2tf/tf_vram.py on every tick from ED_PH's first write to the round's end (patterns 1952-2111 and B's
    names): CLR and CLS make 26 composites (1952-1977, VV_NC 1978), QUI and QUS 26 too; the composites byte-equal from
    the arena's set-up (tick 1248 on CLR and CLS, 1015 on QUI and QUS) to the round's last tick (2297, 1118); the door's patterns
    change only at its steps (VV_DS 6 at tick 1606: 15 patterns; VV_DS 7 at 1608: 22); no name past 1951 but the
    composites' (at most 52) and the door's (at most 37). The quiet courses never open the door.
  - The base (main) fails the same check: composites 1972-1977 rewritten with the door's steps 6 and 7 (CLR at 1605
    and 1607 on the FS-A1GT, CLS at 1606 and 1608 on the FS-A1ST).
  - Pictures by the true raster on CLR: the grey bars under the van (base: the box (192,180)-(239,187) from 1609 to
    1961) are gone; m2tf shows the ground there, as MAME m2n at 1620, 1640, 1820 and 1960.
- **V [M2TF] The break's order, fixed.** msx/v9k/v9draw.asm d3_scl2 draws the solids (ds_sol: the bars, the crates
  with their ITEM marker, the flying drum) after list 4 (the explosion, the help), so a break's explosion lies over its
  crate in the sprite table, as MAME's draw_04 lists; the solids' entries still lie past E, behind layer A. FAR33
  8,157 B (+2: push de / pop de around the call).
  - Picture-exact dumps (m2k_hooks/lane_pic.tcl), base against m2tf on CLR: 52 common ticks, 19 equal; the 33 others
    are the breaks (360-361, 367-372, 683-686: the explosion over the crate) and the door's box (1609-1961). m2tf's
    GT against its ST: 54 common ticks, all equal.
  - At 683 m2tf shows MAME's order: the explosion's first frame over the green crate. At 686 MAME shows crate 4's own
    explosion beside it; the port shows one explosion at a time (msx/boom.asm: crate 4's request waits to 695).
  - The port breaks crate 1 at 365 and MAME at 357 ($25 at 355 and 357 in MAME, 355 and 365 in the port): the logic's,
    not the picture's.
- **V [M2TF] Map 2's ov_scen never runs today.** Map 2's scene table (SCNBUF 17C0h, four 80-byte records) and Way A's
  record (VV_REC D16Fh) hold c_k (byte 2, the classes ovf_draw takes into the canvas) 0 on all 35 samples of CLR and
  QUI; dc_go and ov_scen run 0 times on CLR, CLS, QUI and QUS. ovf_draw returns before dc_go when c_k is 0, so no
  picture shows map 1's NT_A rows on map 2 and none can while c_k stays 0. No change.
- **V [M2TF] TIME on map 2 follows map 1's rule.** tools/v9k/m2tf/tf_time.tcl against MAME m2n's ck: of 71 values,
  37 change on the same tick (3:00, 2:58 at 24 ... 2:23 at 1039); 2:59 at port tick 1, MAME's 2 (the opening's 34
  hud_clocks, msx/game.asm k3l_clk); from MAME's first lag frame (1053; 71 lag frames in all) MAME's clock, which counts
  frames (timer_tick $14FA), runs ahead: MAME's 1067 against the port's 1068 ... 1:50 at MAME's 1926 against the
  port's 1996. At 805-809 the port had no picture at
  807 (806 shows 2:32, 808 shows 2:31), MAME's 807 shows 2:31: the digit a tick after is the picture rate. No change.
- **V [M2TF] Map 1 unchanged.** TLC, TLE, KRGF, I and IS against m2j2's baselines (tools/v9k/m2tf/cmp1.sh): equal as
  main's. Against main's own build (TLC, TLE): 0 logic bytes differ, the frames equal, the dumps 174/174 and 666/666
  byte-equal. Run counts on map 1 before its clear: 0 for vn_dstep, vds_f, vds_s, d3_scl2, ds_sol, vv_front and
  vv_part on KRGF, TLC, TLE, I and IS; their first runs on KRGF at 142.09 s and on TLE at 146.48 s, both on map 2
  (ED-209's death at 127.46 s and 130.53 s). The positive controls: lab2 (map 2) 9,708 runs of d3_scl2 and ds_sol;
  CLR and CLS vn_dstep 796, vds_f 2, vds_s 72. The change's dumps on TLE (every VBL from fl_go's first run, the
  round's change) byte-equal to main's from c0000 to c0225, up to map 2's first picture (146.49 s).
- **V [M2TF] Map 2's logic unchanged:** m2pf2_logcmp CLR, CLS, QUS equal on every log; QUI equal but for the
  renderer's camera word (3911h, the picture's) in the P line at 968 and the PH line at 967 (1276 against 1274).
  0 held, 0 dropped, 0 gone; v9_miss 0; v9quiet's writers as main's (42 CLR/CLS, 26 QUI/QUS).
- **V [M2TF]** Poison build 4b3538ea: bank 255 mapped only at PC AF06h in bank 42, the guard's 254 once at boot.
  banklint, ramlint (--m6 --m7), renderlint (with its self-test) and stublint clean. No far bank over 8,192 B.

**Inferences (I):**
- **I [M2TF]** The change into map 2 through KRGF is as TLE's (its change dumps were not compared with main's; the
  changed routines' first runs there are on map 2, at 142.09 s).
- **I [M2TF]** ov_scen stays unrun through the change from map 1 too: map 2's records come with c_k 0 (dc_go's count was
  not taken on KRGF or TLE).
- **I [M2TF]** Item 4 (the round's start) in the allowed files: the store's keys (msx/v9k/v9boot.asm vo_store, 448
  keys, 0.42 s) put back the store's rows under C (layer A lines 256-467) and D (512-723). D shows READY? (its sprites
  over D's black) and m2_comp composes C during READY?'s 73 frames (msx/v9k/v9text.asm m2_open, m2op4), so the keys
  cannot go inside the wait while C and D stay there. A way: C composed elsewhere (layer B's free rows, the blitter)
  so that C's 224 keys go during the wait (about 0.21 s). The black before READY? (+25 frames) needs msx/rtext.asm
  (way a) or msx/gameinit_far.asm (way b), outside this step's files.

**Decisions (precedent):**
- D1: VD_P0 a fixed range past VV_NCX, not the next free composite. The door's cells then never depend on a course's
  composites, and the guard makes the build fail if the cap passes it. Precedent: map 1's fixed pattern ranges
  (V9_NSTORE's guards), the brief's own second way.
- D2: the solids after list 4, so the explosion lies over its crate as MAME draws it; on a line over 16 the solids give
  way before the characters. Precedent: the characters first (the user, 2026-11-15); MAME's draw_04 order.
- D3: one explosion at a time kept (msx/boom.asm, not this step's): crate 4's second explosion at 686 and the late
  break of crate 1 go to the logic's step. Precedent: the MSX2 edition's boom (one at a time), fix only what was
  reported.
- D4: item 3 no change: unreachable while c_k is 0. Precedent: m2i3's finding (map 1's rows), fix only what shows;
  the fix belongs with the first map 2 scene that sets a class.
- D5: item 5 no change: the rule is map 1's (TIME = 29 logic ticks a second, the user's 2026-11-28); the digit's
  tick is the picture's.
- D6: item 4 left open with its plan: its ways need files outside this step's list, and the change's frames stay
  main's (V above). Precedent: the brief's "finish what holds, list the rest as open in this order".

## M2TS: round 2's start: the change measured by frame, the store's keys under T in the intro's frames (2026-12-14); no test ROM
Report: build/archive/m2ts/m2ts.md (the pictures beside it). Tools: tools/v9k/m2ts/ (ts_pl.tcl, the probes: the $30s,
the ticks, the sites, ED-209's death, the change's dumps on D4 from fl_d4i; ts_chg.py, the frames by time and each dump's
picture classed; ts_piccmp.py, two dump series picture for picture; lane_m1.tcl and cmp1.sh, map 1's checks; lwait.sh).
Builds: main's d20900d7 (b0) and b2 = 7e92fb18 (the product), their D4 builds, the poison build 3c263448.

**Verified (V):**
- **V [M2TS] the dumps are not frames.** m2r_pl's change dumps come at each V9958 VBL interrupt; from fl_rs to x_rt_intro
  the interrupts are off (the restart and round 2's set-up): 537 ms with no dump on the GT (31-32 frames). m2r5's "black
  373-397, 25 frames" counted dumps. By time (VBL period 16.700 ms, frames from the closing's $30) the black before READY?
  was 56 frames on main, on the FS-A1GT and the FS-A1ST alike.
- **V [M2TS] the change by frame** (by play, the texts typed whole, m2r's m2rpq course as m2tsg/m2tss; GT = ST to the
  frame; main -> b2; the arcade's with D3 from docs/ARCADE_ANALYSIS.md): ED-209's death (ED_PH 3) -553 (about -554); black
  61-69 (from 63); the clear text 70-213 (69-213); black 214-230 (215-227); the intro 231-372 (228-369); **black 373-428
  (56) -> 373-418 (46)** (none); **READY? 429 -> 419** (370: +59 -> +49), 73 frames (73); black 502-514 -> 492-504; the
  $30 511 -> 501 (READY? + 82, the arcade's + 82); the shutter's first lines 515 -> 505 (+86, the arcade's +84); the
  opening's store (vo_store) 578 -> 568; **the first tick after the opening 604 -> 594** (READY? + 175; the arcade's
  about + 143: +91 -> +81).
- **V [M2TS] D4's start** (frames from fl_d4i, the intro's black): black 2-13, the intro 14-155 (the arcade's 13-155),
  **black 156-180 (25) -> 156-170 (15)** (none), READY? 181 -> 171 (156), the $30 263 -> 252, the first tick 355 -> 345;
  GT = ST.
- **V [M2TS] the black by routine** (main, GT by play, m2pf's sampler from 136 s; frames from the $30): 373-385 the store's
  keys under T (flg2's 224: fl_key, cell_up's CPU upload cu_fx1 50 ms, cu_ln 60 ms); 385-416 with no VBL interrupt: fl_rs's
  snd_init (385.5-391: the OPL4's init and samples, fm_*, oms1, okd1, okl_*), flr2 (24.4 ms), v9boot's vbs1 (61.8 ms),
  gameinit (gi_r, x_cr_init, gi_b1), the V9958's start tiles (vb_bios, map_word, vdp_cmd_go: 3 frames), gameinit's
  snd_init (401.5-407.3), v9b_rclr, the camera's columns (cq1, cw3, mp_nr3: 8 frames); 417-428 a set-up tick, the first
  picture's HUD (hp1, cv1, mt_r1-2, m2r1: 7 frames), the first picture (425.5), m2_open's steps before READY? (m2pw1,
  m2dn2, vtx5: 3 frames).
- **V [M2TS] the intro's glyphs** lie on T's rows 5-8 (store rows 2-4, keys 32-79), by play and on D4 (the dumps at its
  end); the clear text's on rows 7-13.
- **V [M2TS] way (a) built** (msx/v9k/v9text.asm, FAR34 only): fl_tfree points T's name rows 0-3 and 10-26 at pattern
  FL_IBLK (T's row 4, black, inside the rows that wait) before the display is on (fl_tseti); fl_key's chain sends, in the
  intro's frames, keys FL_TKEY to the store's end, then 0-31, then 80-223; after the intro only 32-79 (48 keys, 2 frames
  instead of 12-13). On D4 (fl_d4i) the same chain from key 0. Map 1's clear text keeps fl_tset.
  - The pictures (ts_piccmp, b2 against main): from fl_go to the intro's last frame 400 of 400 equal by play (GT, ST),
    155 of 155 on D4; READY?, its black and the shutter equal shifted by 10 dumps (212 of 215 by play to dump 640: the
    3 that differ are play pictures after the first tick; D4 357 of 460, the play after its first tick: the courses'
    keys come by time from round 2's set-up). The intro's first frame (230) has the display off in b2 where main showed
    T's black: black on screen in both.
  - b1 (fl_tfree after the display on) showed 41 non-black pixels on screen rows 176-183 at frame 230 (a name half
    written: pattern 3C0h, the store's cells): fixed by fl_tseti in b2.
  - With the intro cut by an attack press (KRGF, TLE), its few frames carry few keys and the rest go after it, as on
    main: every dump of the change black, text or READY? (m1's chg1, chg3); KRGF's PH and Z lines at 141.53 s 1 ms
    later (fl_tfree), after ED-209's death.
- **V [M2TS] map 1 at zero cost** (b2): zcost against zc_new21 (d20900d7): bank 60 only, 0 bytes outside the classes;
  bank 60 never at A000h on TLC, I, IS and tloff; TLC, TLE, KRGF, I and IS against m2j2's baselines as main's (cmp1.sh's
  output equal to m2tf's but KRGF's two lines at 141.53 s); TLC and TLE dumps 174/174 and 666/666 byte-equal with
  main's build; the run counts of fl_key, fl_tfree, fl_tseti, fl_tsn, fl_tset 0 on TLC, I, IS, tloff, first on KRGF at
  139.28 s and on TLE at 143.68 s (ED-209's death 127.46 s and 130.53 s; fl_tfree and fl_tseti on map 2).
- **V [M2TS] map 2's logic unchanged:** m2pf2_logcmp CLR, CLS, QUI, QUS against main's (m2tf's v1): every log equal
  but k4j_ed's last line on CLR and CLS (the course's last sampled PC A1C2h -> A1BCh: FAR34's fl_wait 6 B lower). The
  lab starts never run fl_tfree or fl_tseti; map 2's end runs fl_key 341 times and fl_tset once (RTX_KEY = RTX_END = 0).
- **V [M2TS]** Poison build 3c263448: bank 255 only at PC AF06h in bank 42; the guard's 254 at boot. banklint, ramlint
  (--m6 --m7), renderlint (with its self-test) and stublint clean. FAR34 4,751 B (+108); no far bank over 8,192 B.
  `make rom TAG=44` and `make test` in one run: 206 tests OK (16 skipped), the product 7e92fb18 (not sent).

**Inferences (I):**
- **I [M2TS]** The 2 frames of keys left (store rows 2-4) lie under the intro's glyphs: they can only follow its last
  frame.
- **I [M2TS] item 3 (the 26 frames of vo_store's 448 keys):** both C (the shutter's source: vo_phase's vo_copy copies its
  lines into D) and D (READY?'s and the shutter's screen) are on screen until the shutter's end. Ways: (i) m2tf's, C off
  the store's rows (a map-2 vo_copy in FAR34; FAR30's stays map 1's), C's 224 keys in READY?'s wait (-13 frames); (ii)
  the play from the shutter's end with cell_up's CU_NST at C's first key (every key from there CPU-uploaded, M1D's way
  for a new life), the 448 keys a few a picture through V9P_HUDC's call (m2r5's sc_hud's way), CU_NST back after them
  (-26 frames, the first second's pictures slower). To check first: the store's mapping (V9_ST_R1, V9_ST_Y1) and the
  door's patterns from VD_P0 2048 (D's lines 512-519).
- **I [M2TS] item 4 (the restart's 31 frames):** the port's own candidates are fl_rs's snd_init (5.6 frames with the
  MoonSound; gameinit's snd_init runs again 11 frames later and the intro is silent after the clear's $01), flr2's
  S1_GAP wait (1.5 frames) and the V9958's start tiles (3 frames, shared set-up). The sound's state across the restart
  needs m2l's check with and without the MoonSound before a cut.

**Decisions (the user's delegation of 2026-12-12, each with its precedent):**
- D1: way (a), not (b): (a) takes 10 frames in FAR34 alone (the change and D4 only); (b)'s frames are the restart's and
  gameinit's, shared with map 1's start, 31 of them with the interrupts off. Precedent: m2r5's D7, the closed map's rule.
- D2: T's other rows on one black pattern of T's row FL_IT0 (inside the rows that wait), fixed for map 2's intro with a
  build check of the key range against T's rows. Precedent: m2tf's D1 (a fixed range with a guard).
- D3: fl_tset split so that the intro's names go in with the display off (b1's frame 230). Precedent: K0's rule (writes
  only where no pixel shows them); zero glitches.
- D4: the frames counted by time, the dumps' numbers only as their index. Precedent: m2pf's sampler by emulated time.
- D5: items 3, 4 and 5 left open with their measures and plans. Precedent: the brief's order ("finish what holds, list
  the rest as open"), m2tf's D6.
- D6: the change timed by play on m2r's course with the texts typed whole (m2tsg, m2tss) and on D4, not on KRGF: KRGF's
  attack press cuts the texts, which MAME's record shows whole; KRGF and TLE checked for clean frames on b2. Precedent:
  m2r's m2rpq, the change's course against MAME's record (docs/ARCADE_ANALYSIS.md, D3).

## M2TG: map 2's crowd gate (2026-12-14); no test ROM

The brief: build/archive/m2tg/BRIEF_m2tg.md; the report: build/archive/m2tg/m2tg.md. Map 2 only; map 1 at zero cost
(FAR24's new code and tables past map 1's last byte, v9g_gate+5's six bytes and FAR8's van code never run on map 1).

**What was built:**
- msx/v9k/v9gate.asm g2_gate (FAR24, bank 50), from v9g_gate's no-gate path (v9g_gate+5: `jp g2_gate`, which g_map's
  CY skips on map 1). Map 1's picture path (K4m) on map 2's grounds: a queue's head comes when every window line of its
  reserve's band stays within 16 less a margin (2 for the street's queue, 1 for the others) with:
  - the last picture's counts (LINECNT; the main loop builds no picture inside a tick);
  - less RoboCop and his shots in it (g2_shs), plus their room from his y: map 1's cr0 (every picture of his, his
    jump's 42 px) and cs0, or cs1 while weapon 1's fan may fly (g2_wp, g_zone's choice);
  - the van's room in its life (ED_PH 2: M2_VAN by window line);
  - the motorcycle and the hostage's pair about to come (g2_ahc; never held);
  - the head's reserve: CR4's room for the rest of its life by type, variant, gun and y (write_cr4_reserves2, from
    map 2's own pictures: tools/v9k/mkv9game.py, appended to v9cls.inc), or, once refused G2_PAT (30) times, its
    type's pictures at its y alone (g2_etab).
- One decision a queue a picture, one entry a picture (g2_yes). Never held: the van's children (records 68 on: the
  riders and the eight passengers), $05, $03 and $04. D1's end rule: from the van's energy 0 (ED_PH 2 with vn_hp 0, or
  ED_PH 3) a queued head is dropped.
- msx/van.asm vt_set (D1): the van also waits while a street walker of XS_B2 is on the window (vt_xs2: v9g_blog's
  walkers, which read sl_blk, fo_blk, XS_B1 and XS_BB but not XS_B2); the wait's cap VAN_BLW 300 -> 1800 ticks.

**Verified (runs in W/m2tg_runs on gz, the final build, ROM 16d85488: the same code as g10's e6887df3 with map 2's
tables before its code; rz its courses in a fresh session, byte-equal to g10's rg on CLR, CLS, QUI and QUS; rgp the
sampled ones):**
- Pictures over 16 sprites on a line (tools/v9k/m2tg/m2tg_over.py, every picture's LINECNT):
  - CLR (FS-A1GT) 0 of 3,246.
  - KRGF (map 1 into map 2, a fresh session) 7 of 9,550, at most 18: ticks 3075-3083, line 172 (at 3077: $2B C7B2h
    and C7DBh 4 sprites each, $09 C760h 3, $1D C789h 2, solids C960h 3 and C980h 2; RoboCop not on it). No entry in
    that window (the gate refused from tick 3038 on): records 14-17 ($09, $1D, $2B, $2B) came in ticks 3002-3006, one
    a picture, each against a picture that showed the ones before; 70 ticks on, the four share that line. The gate reserves the newcomer's whole life but only the present characters'
    current pictures: their growth (pose to pose, walking into one band) is the margins' alone.
  - KRGF in a session after other courses never reached map 2 (rg's 6,831 pictures): only fresh sessions count.
  - CLS (FS-A1ST) 3 of 3,258, at most 17: ticks 3124 and 3128, window lines 57-66, the van's riders' bullets (9-10 on
    one band) beside an up-high $02 and $1D on the window since tick 1538 or before; tick 3652, line 148, the
    passengers' phase ($09 3, $1D 4, RoboCop and his shots 8).
  - QUI and QUS 1 each, 17 at tick 717: RoboCop and the solids 10, the hostage's taker and his hostage 7; no character
    the gate holds is on that line.
- Records (tools/v9k/m2c/m2c_ana.py against MAME's m2n and m2q):
  - CLR and CLS: every one of MAME's 78 made (62 by en_spawn, all in both); never came 0.
  - QUI and QUS (RoboCop idle, 40.5 s): 11 still queued at the course's end, none dropped or lost: 41, 45, 46, 50, 51,
    55, 57, 58 and 63 in the street's queue (3-7 ahead of each), 68-69 the riders (the van still in its D1 wait).
  - Holds (made after due): CLR 43, the longest 63 ($01) 428 ticks, 41 385, 40 381, 39 374, 51 355, 55 ($2B) 313;
    CLS 44, the longest 63 425.
- Events, MAME / port (CLR): T 1194 / 1202, D 1644 / 3412, S 1724 / 3433, C 2082 / 3777. The van waits the 1800-tick
  cap: two street walkers (C760h $09, C789h $1D) stay on the window, the pilot's shots being MAME's.
- In view, mean by stretch, MAME / port: CLR A 2.2 / 2.0, B 3.6 / 1.7, C 3.1 / 2.4, D 2.8 / 0.8, E 4.8 / 3.6,
  F 3.6 / 4.5; QUI A 2.1 / 1.7, B 6.7 / 2.3, C 5.8 / 3.0, D 5.2 / 1.6, E 6.3 / 2.9, F 6.2 / 4.2.
- The gate's cost a picture (m2pf's sampler, class gate) where it decides (45-95 s): FS-A1GT mean 6.38 ms, at most
  14.65 (80-85 s, the street's backlog at T); FS-A1ST 6.54 and 14.51. From 95 s (the D1 wait: v9g_blog only) 0.23-0.45
  ms; from the van's arrival 0.00-0.07 ms.
- v9_miss 0 on CLR, CLS, QUI and QUS; v9quiet's writers the same eight in bank 42 as m2pf3's.
- Map 1 (tools/v9k/m2tg/lane_m1.tcl, cmp1.sh; W/m2tg_runs/m1 and z on gz and its poison build 23ab1067):
  - zcost against test 44's 8c21b197: banks 34 and 50 differ; 0 bytes outside the classes. FAR24 differs inside map
    1's old length only at A15Bh-A160h; FAR8 is map 2's van only.
  - Run counts on map 1 before its clear: 0 for v9g_gate+5, g2_gate, g2_go, g2_drop, g2_dr, FAR8's j_vb_tick,
    j_vb_feed, j_van_wo, x_vb_tick, x_vb_feed, x_vb_run, vt_set and vt_xs2 (TLC, I, IS; KRGF and TLE first run them
    after fl_go, on map 2). Positive controls: lab2 5,283 runs of g2_gate from 45.5 s, tloff 156,401.
  - Against main's own runs (W/m2pf3_runs/m1, test 44): TLC, I and IS equal in every file; KRGF's and TLE's logs
    equal through map 1's clear (k4f_log to KRGF's 146.93 s and TLE's 146.5 s stack sample, both on map 2), k4m_yes
    equal. Against m2j2's baseline: TLC equal; TLE play 1 equal on its 2,747 common ticks (14 sooner: m2h4's), play 2
    from m2r5's STAGE CLEAR; KRGF's k4f_log equal for 3,340 lines (to 133.0 s); I and IS equal: m2pf3's results.
  - Poison: bank 255 mapped only at PC AF06h in bank 42 (once on lab2, IS and TLE) and the guard's 254 at boot.
  - Lints: banklint 0 hits in 29 far units; ramlint and --m6 --m7 0 new overlaps; renderlint PASS, its self-test
    caught both; stublint rc 0; make test 206 tests OK (16 skipped). No far bank over 8,192 B (FAR30 8,185).
- Pictures by the true raster (tools/v9k/m2pf3/lane_pic.tcl; m2k_caps.py --raster --mamepx by tools/v9k/m2tg/caps.sh):
  9 dumps on the FS-A1GT (CLR ticks 300, 600, 1113, 1538, 2000, 3124, 3300, 3500, 3750) and 9 on the FS-A1ST (CLS
  600, 1538, 3122-3128, 3300, 3652, 3654). Character, HUD, band and scenery pixels differing: 0 on all 18; the hit
  flash's choices 0 bad. MAME's frame is picked by the camera, so after a hold this checks the colours and the
  pieces, not the same moment.
- The sprite the V9990 leaves out on the lines over 16 (the 17th in the table's order): a rider's entry on CLS 3124
  and 3128 (lines 61-66; both riders whole in the zoomed pictures), a bullet's on CLS 3652, a solid's on QUI 717, a
  solid's two entries (C980h) on KRGF 3077.
- m2k_caps.py stops on a hit flash's dump with no slots (its dump line too short): the runs above went through a
  folder without the gfN dumps (W/m2tg_runs/pic/gzgx, gzsx).

**Tried and dropped (measured):**
- CR4's whole-life reserves for every live character, the logic alone: 1 over 16 but 26 records never came.
- The characters' rooms now in place of the picture's (G2_SAT): 0-3 over 16, 11-20 never came (the second layers
  are class 0 objects, counted twice).
- Several entries between two pictures: 27-46 over 16.
- The van's room from T: the D1 backlog never drains (14 never came).
- Without the patience rule (G2_PAT): the street's gunmen 38-41 never fit beside RoboCop's room and his shots.
- The van's cap at 600 ticks: CLR 1 over 16 (the passengers' phase), CLS 3.
- A refused queue decided every other picture (G2_PAT 15 or 30): the gate's cost 3.0-4.2 ms a picture on average,
  6.2-8.2 at most, but 8-13 pictures over 16 on the four courses.

**Inferences:**
- CLS's three pictures over 16 come from the bullets, which the gate does not make: the riders fire 9-10 at once on
  one band. A rule for the bullets (a shot waits for room on its band) would need msx/bullets.asm or the gunmen's fire,
  outside this step's files.
- The van's lateness (D 1768 ticks after MAME's) is the pilot's: a player who kills the two walkers brings the van as
  soon as the backlog is in (the last regular entry came at tick 1538).
- QUI's tick 717 is map 2's solids drawn as sprites beside the pair: m2t's props rule.

**Decisions (precedent):**
- Map 1's picture path (K4m) rather than the logic alone: the logic-only variants left 11-26 records out, and map 1's
  street part after the cross street decides by its last picture.
- RoboCop's and his shots' rooms in place of the picture's: map 1's CR4 lists (cr0, cs0, cs1), the margins 2 and 1
  in place of map 1's 6 and 3, which carried RoboCop's growth.
- The patience rule: the user's words ("waits until there is room: one dies or moves away") and CR6's newcomer rule.
- The van's room only in its life: map 1's g_edon keeps ED-209's once its backlog wait is over.
- VAN_BLW 1800: map 1's et_wait has no cap; 1800 ticks only against a deadlock.
- The van's children never held: they leave the van at the arcade's 33-tick timing, and the brief counts the doorway
  groups among those that must come. D1's end rule: the user's order of 2026-12-12 (no enemy after a boss's death).
- One decision a queue every picture rather than every other one: on CLR, CLS, QUI and QUS 5 pictures over 16 against
  8-13, at map 1's cost (the variants' KRGF ran in used sessions, not measured).

## M2TG2: map 2's crowd gate, the second round (2026-12-14); no test ROM

The brief: build/archive/m2tg2/BRIEF_m2tg2.md; the report: build/archive/m2tg2/m2tg2.md (runs in W/m2tg2_runs, W =
~/msxports-work/v9k). The product ROM, 1dda7203..., differs from main's 344b0961 in bank 34 only (FAR8: item 5's van
wait); the gate's code tried is behind G2_GROW, off.

**Verified (main's ROM: runs rf0, rf0k, rkf, rfp, pic; the final build equals it tick by tick: runs r6, r6m, below):**
- Over 16 by course (tools/v9k/m2tg/m2tg_over.py; the left-out entries by owner: tools/v9k/m2tg2/m2tg2_17.py), m2tg's
  branch build (rz) -> main's ROM:
  - CLR 0 -> 2 (17): ticks 3485 and 3584, line 145. The 17th entry is a van rider's (VR_BLK, D244h). On the line:
    RoboCop and his shots 7, the street and field slots 5-6, the riders 2, bullets 1-2.
  - CLS 3 -> 2 (17): 3584 line 145, a passenger's (XS_B2 C789h); 3651 line 156, a rider's.
  - Each of these four comes in the van's fight, one or two ticks after a passenger's entry (records 70 at 3484, 73
    at 3583, 75 at 3649).
  - QUI and QUS 1 -> 0.
  - KRGF in a fresh session 7 -> 8 (17-18): 3075-3083 (lines 172-187) and 3191 (line 156). All 42 left-out entries
    are the solid C980h's. On line 172 the characters make 13 of the 18 entries (two $2B 4 each, $09 3, $1D 2).
  - CLK (new: CLR with the walkers shot while the van waits, tools/v9k/m2tg2/m2tg2_kw.tcl) 2 (17): 1980, a rider's;
    2045, a passenger's (XS_B2 C7B2h) on lines 145-151.
- Never came: 0 on CLR, CLS and CLK (78 of 78). QUI and QUS: records 46, 50, 51, 55, 57, 58, 61 and 62 still in the
  street's queue at the course's end, 68 and 69 with the van in D1; lost 0, dropped 0.
- Events, port (MAME): CLR and CLS T 1202 (1194), D 3434 (1644), S 3444 (1724), C 3788 (2082); the van at D1's cap
  (two street walkers alive). CLK: D 1753 (1644, +109), S 1807 (+83), C 2149 (+67).
- Holds: 43 records held on CLR, CLS and CLK; the longest record 63 ($01), 417-424 ticks. The window's mean by
  stretch on CLR, port / MAME: A 2.0 / 2.2, B 1.7 / 3.6, C 2.4 / 3.1, D 0.8 / 2.8, E 3.6 / 4.8, F 4.5 / 3.6.
- The gate's cost and the rate (m2pf's sampler, rfp: FS-A1GT CLR / FS-A1ST CLS) against m2tg's (rgp): to the van
  (45.57-150.57 s) the rate within 0.6 pictures a second in every 5 s window, the gate within 0.6 ms a picture but
  in FS-A1ST's 75.57 s window (1.08 ms less): at 70.57 s 9.44 / 9.12 ms a picture, 16.6 / 17.0 pictures a second;
  at T (80.57 s) 14.72 / 15.09 ms, 10.4 / 9.8 pictures a second; 95.57-140.57 s 0.43-0.46 ms; the van's window 0.07-0.08 ms. From 150.57 s the gate
  costs 0.00-0.02 ms and the rate differs by up to 4.2 pictures a second (the van's fight, m2tf's and m2ts's
  changes). Ticks 29.6-30.2 a second.
- Pictures by the true raster (tools/v9k/m2pf3/lane_pic.tcl, m2k_caps.py --raster --mamepx): FS-A1GT CLR 1113,
  3484, 3485, 3584, and FS-A1ST CLS 1538, 3583, 3584, 3651: character, HUD and band pixels differing 0 (the check
  matches MAME's frame by the camera: after a hold it checks each character's colours and pieces, not the moment).
- Item 1's variant (G2_GROW 1: every entry of a character's slot id out of the last picture's count, its type's
  pictures at its y in, g2_etab, and where it lands by map 1's gl_one rule): KRGF 0 over 16, QUI and QUS 0-1, CLR
  0-1; but 14 records never came on CLR and CLS with margins 2/1 (b1), 11 with 0/0 (b2), 14 with 1/0 (b3); the
  window's mean 1.0-1.7 (MAME 2.2-4.8).
- Item 4's variant b5 (the passengers, records 70-77, wait for room as every enemy, out of D1's end rule): CLR 3 over
  16 (3127, lines 61-66: the riders' bullets 11-12 a line, the second rider's entries left out), CLS 1 with 8 records
  never made, CLK 4 (2028-2037, a passenger's and a rider's).
- A code change in the gate moves the course: b5's CLS is main's to tick 82, where a picture closes 0.1 ms later;
  record 2 comes a tick later, and the holds differ from there. In b5's CLS records 41-58 waited from ticks 677-1055
  to the van's death: VAN_BLW let the van in with them queued (D 3403) and D1's end rule dropped them.
- Item 6: tools/v9k/m2tg/lane_g2.tcl drops m2krgf from a session's later batch (rf0k: OUT/KRGF.refused); a fresh
  session's first batch (rkf) reaches map 2 (9,574 pictures).
- zcost of main's source (G2_GROW 0, f0) against W/main_logs/zc_new23/game_v9k_test44: the two ROMs are equal.
- Item 5's change (msx/van.asm vt_set: the backlog's wait, g_blogf, first and with no cap; then msx/far8.asm vt_xs2c:
  the walkers' wait, m2tg's vt_xs2, VAN_BLW ticks at most from T + 63): only bank 34 differs from main's (A0BDh-A0D1h in
  vt_set, which keeps its length, and vt_xs2c's 14 B at B595h; FAR8 5,539 B). CLR, CLS, QUI, QUS and CLK equal to
  main's tick by tick but for the T lines' times (0.1 ms from tick 1269, the van's wait); KRGF in a fresh session
  equal in every file (krgfcmp: 0 logs differ). zcost against zc_new23: bank 34 only, 0 bytes outside the classes.
- Map 1 on the final build (tools/v9k/m2tg2/lane_m1.tcl, runs m1 and z): TLC, I and IS equal to m2tg's and m2pf3's
  tick by tick; TLE and KRGF equal through map 1 (their first difference from m2tg's at 156.90 s and 161.67 s, on map
  2, past their round change at 142.19 s and 137.79 s). The run counts of map 2's routines (FAR33's vs9, FAR24's g2_*,
  FAR8's entries, vt_set, vt_xs2, vt_xs2c) are 0 on TLC, I and IS (x_bt_over 2 on TLC, as m2tg's); bank 34 is never
  at A000h there. The positive control, lab2: g2_gate 156,401, vv_front 10,319 (vt_set 0 there too, as in m2tg's lab2:
  the lab ends before the van; the van's wait runs on CLR, CLS and CLK). The poison build: bank 255 only at AF06h in
  bank 42 and the guard's 254 at boot, as m2tg's. The round change's samples (chg1, chg3, chg9) equal m2ts's (W/m2ts_runs/m1)
  for 517 VBLs, through map 1, the change and round 2's start to 146.94 s and 151.34 s, where the gate begins (m2ts's branch
  had none); STAGE CLEAR's (sclr1, sclr3, sclr9) equal m2tg's and m2pf3's. The dumps were deleted after these figures.
- The final make (make rom TAG=44 and make test in one run): banklint 0 hits in 29 far units, ramlint --m6 --m7 0 new
  overlaps, renderlint PASS and its self-test's faults caught, stublint, 206 tests OK (16 skipped). The product ROM's
  SHA-256: 1dda720381f7f1f6425f391f6c8dd0f86beb3874aff2506cacefc3211c62685e.

**Inferred:**
- The over-16 pictures left on the clear courses are the van fight's: the passengers come at the arcade's 33-tick
  timing (never held) while RoboCop's jump shots put 7-8 of his entries on their line. One entry of a rider or a
  passenger is left out on one line (CLK 2045: on 7 lines) for one picture.
- KRGF's are the solids': they come last in the table since m2tf, so no character loses a piece to them. Their fix is
  the props rule (c) with its hysteresis in FAR33's ds_sol (msx/v9k/v9draw.asm), a file outside this step's.
- Never came 0 on the clear courses holds on main's ROM, but not under every timing: the street's head can wait
  until the van's death while the characters on the window stay alive (the pilot shoots as MAME's inputs did).

**Decisions, each with its precedent:**
- Item 1: m2tg's count of the present characters (their current pictures) kept. Precedent: the user's rule, every
  character comes; map 1's "props 0 for the characters" (CR3): the props give way, the characters are not held for
  them.
- Item 5: the van waits for the street's backlog with no cap, as ED-209 does (the user's "(1) O ED-209 espera";
  map 1's et_wait has no cap), so that no queued record is dropped at its death (D1's end rule; "no character is ever
  left out"); and for map 2's street walkers with VAN_BLW 1800 as the deadlock guard only. A player who kills the
  walkers gets the van 109 ticks after MAME's (CLK).
- Item 4: map 1 keeps the shots within 16 by the shooters' rooms (CR3, CR4: every bullet to the end of its path,
  each shooter's bullets to come in its room) and never delays a bullet, so msx/bullets.asm is unchanged. Holding the
  passengers (b5) was rejected.
- Item 6: KRGF only in a session's first batch.

**Open, in order:**
1. The solids by the props rule (c), with hysteresis, in FAR33's ds_sol (35 B free: its code in FAR24 or FAR8
   through fx_far).
2. The van's fight: the passengers' and RoboCop's lines (the riders' room with their bullets in M2_VAN, or the
   passengers' doorway times against the lines).
3. The street's head held for long while the window's characters stay alive (b5's CLS: records 41-58, more than 2,400
   ticks). Since item 5's change the van waits for them, so they are no longer dropped, but they and the van come late.
4. The gate's cost: the picture's part of the pass once a picture for every queue (14.7-15.1 ms at T).
## M2TS2: round 2's start, the second part: the opening's store keys after it, no snd_init in the next round's restart (2026-12-14); no test ROM
Report: build/archive/m2ts2/m2ts2.md (the pictures beside it). Tools: tools/v9k/m2ts2/ (ts2_chg.py, the change by frame
with the opening's end at vo_store or m2s_arm and the ticks a second from READY?; ts2_pics.py, two dump series picture
for picture with a time window; ts2_slots.py, every shown sprite's cell against the map's key cells and the store's keys
against the converter's; snd_pl.tcl and snd_cmp.py, every sound chip's registers and the wave RAM across the restart;
ts2_strip.py; lane_m1.tcl, cmp1.sh and lwait.sh, m2ts's with m2ts2's routines). Builds: main's 7e92fb18 (b0, m2ts's b2),
b1 = 4ee0087b (item 1), b2 = 30b4e64d (items 1-2, the product), b2's D4 d6ed5ba8 and poison e0b76630.

**Verified (V):**
- **V [M2TS2] the store's mapping and the door's patterns.** Map 2's store: V9_ST_Y1 16, V9_ST_R1 95, V9_NSTORE 1,552
  (build/v9k/game2/v9k.inc): keys 0-1519 on layer A's lines 16-1535, 1520-1551 from line 1792; the slots at 1536-1791. C
  (lines 256-467) lies on keys 240-463, D (512-723) on 496-719: 448 keys, 464-495 between them never written. The door's
  patterns VD_P0 2048-2087 are layer B's (msx/van.asm vd_pa: 40000h + n / 32 x 1 KiB), not layer A's: D's lines 512-519
  in layer A are M2_DPAT's (D's own names), so the door never meets the store or D.
- **V [M2TS2] way (ii) built** (FAR34 only): m2_sh0 ends the round's opening at the shutter's end (m2s_arm: CU_NST and
  M2S_K at C's first key, M2_C - V9_ST_Y1); m2_hud (v9_pic's HUD call) runs m2s_tick: 8 keys a picture (fl_key's send:
  r0_stkey, fl_line, r0_csend), CU_NST at the next key owed, C's rows then D's, then MTO_NSTORE; a CU_NST moved by
  another (a new life's closing) ends them. A new life's opening keeps vo_store (m2_sh0's other path); fl_hook zeroes
  M2S_K when it hooks map 2.
- **V [M2TS2] the change by play** (m2tsg on the FS-A1GT, m2tss on the FS-A1ST, the texts typed whole; GT = ST to the
  frame; frames from the closing's $30; main -> b2): the restart with no VBL interrupt 375-405 (31) -> 375-400 (26); **the
  black before READY? 373-418 (46) -> 373-413 (41)**; READY? 419 -> 414 (the arcade's 370); the $30 501 -> 496 (READY? +
  82 both); the shutter's first lines 505 -> 500 (+86); the opening's end (vo_store, m2s_arm) 568 -> 563; **the first tick
  594 (READY? + 175) -> 565 (READY? + 151)**, the arcade's about + 143; the store's rows whole at 685 (READY? + 271: the
  first tick + 2.0 s, 60 ticks). Without the MoonSound (m2tst, the GT alone): the restart 23 -> 22 frames, the black 38 ->
  36, READY? 411 -> 409, the first tick 586 -> 560 (+175 -> +151).
- **V [M2TS2] the ticks a second in READY?'s first 5 s** (m2pf's window from READY?'s first frame): 12.6 -> 14.8 (by second
  0, 0, 3, 30, 30 -> 0, 0, 15, 29, 30), on the GT, the ST and without the MoonSound: the 8 keys a picture cost no tick.
- **V [M2TS2] the pictures** (ts2_pics, b2 against main by play): from fl_go to the restart 403 of 403 dumps equal (GT,
  ST); from the restart to the shutter's end 164 of 164 equal, one dump later in b2; the play's first 51 dumps (no key
  yet): 38 equal shifted by the first tick's 23 dumps, 10-11 found within 8 dumps, 1-2 not found (dump 606, 62 pixels:
  RoboCop's step and the car one scroll step on, a tick main never pictured; on the ST also dump 598). ts2_slots on every
  dump from the opening's end to 1,500 (GT, ST, GT without the MoonSound): **0 garbage sprites** (no shown sprite's cell
  is one of the store's places under C and D at the opening's end, the places that are no key's cell); the store's keys
  off fall by 8 a picture from 445 (keys 240-719, the 32 between C and D never written) to 0 at m2st9 and stay 0. main:
  the same checks, 0 garbage. b1 (item 1 alone) gave the same figures (a1).
- **V [M2TS2] the sound across the restart** (snd_pl.tcl: every chip's registers at fl_rs, each snd_init's entry and
  return, the $30 and the first tick; main and b2 by play, the GT with and without the MoonSound):
  - at fl_rs no chip has a key on (the OPL4's FM B0h-B8h and wave 68h-7Fh, MSX-MUSIC 20h-28h), the PSG's volumes are 0;
    the SCC as after any snd_init with the MoonSound (its 5 channels on at volume 15, unchanged by both calls on main);
  - main: fl_rs's snd_init 93.8 ms with the MoonSound (23.7 ms without), gameinit's 177 ms after it (95.2 ms);
  - b2: gameinit's snd_init 177.3 ms after fl_rs's entry, as main's second; in between the chips keep the intro's end
    (no key on, the PSG at 0): main's differ there only in registers that make no sound (the FM operators, the wave
    slots' pitch, level and rates, keyed off; the PSG's R#15, the joystick port);
  - **after gameinit's snd_init every register of every chip (PSG 16, SCC 80h-8Fh, MSX-MUSIC 64, FM 512, wave 256) and the
    wave RAM's CRC are equal to main's**, with and without the MoonSound; at the $30 and the first tick too, but the wave
    register 37h (slot 23's F-number low, keyed off), which differs between the GT and the ST of b2 as well (6e, 5c, 66).
- **V [M2TS2] D4's start** (m2tsd, m2tsds; frames from fl_d4i; GT = ST): READY? 171 on both builds; the opening's end
  319 (vo_store, m2s_arm); **the first tick 345 (READY? + 174) -> 321 (+150)**; the store whole at 437-439; the ticks in
  READY?'s first 5 s 12.6 -> 15.0. The pictures: 321 of 321 dumps equal to the opening's end; the play's first 51 dumps
  40 equal at +24, 9 within 8, 2 not found (328, 336: 159 and 9 pixels; looked at: the same scene, poses by time);
  ts2_slots 0 garbage in 15,831 (GT) and 15,822 (ST) shown sprites, dumps 320-1,500.
- **V [M2TS2] the restart's 26 frames by routine** (b2 by play, m2pf's PC sampler, the GT with the MoonSound): fl_rs
  141.4290 s, x_game_init 141.5188 s, x_rt_intro 141.8610 s (432 ms). fl_rs to gameinit 89.8 ms: the renderer's checksum
  (FAR30's vb_sum, vbs1: every warm restart sums FAR31's renderer against the mark in RAM, RH2/F1) 61.8 ms; the RAM clear
  after flr2 (the LDIRs over C000h-F37Fh but st_carry) 24.4 ms: these are the 24.4 ms m2pf put under flr2, its DJNZ
  takes nothing; v9b_fv 2.2 ms. gameinit to x_rt_intro 342.2 ms: snd_init (player, okiload) 97.6 ms; the renderer's
  start 130.4 ms (wadr_i 40.4, wadr_x 9.8, cw3 29.2, cq1 26.6); the set-up 62.4 ms (vb_bios 10.6 and vdp_cmd_go 8.6, the
  V9958's start tiles; v9b_rclr 8.8, gi_b1 8.0, gi_r 5.4); the crowd 16.4, the solids 13.0, the scroll 9.4.
- **V [M2TS2] the death's closing on map 2** (m2rlife on b2, the GT): sd_life and v9b_lclose at 57.0245 s (the last tick
  57.0239 s), the closing's $30 at 57.4765 s: 27 frames (0.452 s) after sd_life; map 1's 25 (M1E) are unchanged. With
  m2pf's sampler (the same death): the death (energy 0 at 56.4991 s to sd_life: 17 ticks, 16 pictures at 30.5 a second)
  32.8 ms a picture, its wait for the tick (wt1, wait_tick, vp0) 0.59 ms (1.8 %: about 9 ms in all); sd_life to the $30
  452 ms: D's composition (FAR30's vo_comp) 354 ms (voce1's CE waits 154, vo_go's register writes 79, the tile loop vcm7*
  86), the bands 57 ms, the ISR 38 ms. Not built (D6).
- **V [M2TS2] map 2's labs** (b2 against main's run): CLR, CLS, QUI and QUS equal tick for tick (m2c_log, cr5_hits,
  cr5_ev, k4i_keys, cr2_log); k4j_ed's last line only, the stop's code address (FAR34's code after fl_rs +7 B).
- **V [M2TS2] map 1 at zero cost** (b2 30b4e64d, poison e0b76630; the report's section 3): zcost bank 60 only, 0 bytes
  outside the classes; TLC 0 of 1,453 ticks, TLE 0 of 2,747 (one more frame at 2596 as main's), I and IS 0 logs differ,
  KRGF equal to main's run through ED-209's death to the restart (141.44 s against 141.53 s); the 13 routines' run counts
  0 on TLC, I, IS, tloff and lab2, first runs after ED-209's death (KRGF 139.28 s, TLE 143.68 s), m2s_send 448 on map 2;
  bank 60 at A000h only after ED-209's death; the poison build's 255 only at AF06h in bank 42, the guard's 254 at boot;
  TLC 188 of 188 and TLE 666 of 666 dump files equal to main's; v9quiet equal to main's to the check before ED-209's
  death; banklint 0, ramlint 0 new (RBV 0, 1), renderlint PASS with its self-test, stublint 0; `make rom TAG=44 && make
  test` 206 OK (16 skipped), SHA-256 30b4e64d78d6345be13848fce239d21d0abc1971e67bc84562e7b3187ffd2b3b.

**Inferences (I):**
- **I [M2TS2]** the chips' state between fl_rs and gameinit's snd_init needs no init on a real OPL4: no slot is keyed on
  (68h-7Fh bit 7 clear: the release to silence, the YMF278B manual pp. 21-22, the envelope p. 22), and gameinit's
  x_snd_init writes the same sequence from any state (it runs after the front's tune at every game start, the order and
  waits of test ROM 39 unchanged). openMSX shows the same registers after it; the real chip was not run.
- **I [M2TS2]** the dumps not found within 8 (606, 598) are pictures of ticks main never pictured (the first second's
  pictures come at other ticks), not a fault: their sprites are key cells (ts2_slots) and the scenery is the scroll's.
- **I [M2TS2]** a new life's opening on map 2 keeps vo_store's 26 frames (map 1's M1D way); m2s_tick would serve it too.
- **I [M2TS2]** a death while keys are owed (the play's first 2.0 s) ends them: vcl0 (msx/v9k/v9boot.asm) sets CU_NST to 0
  at a new life's closing, so m2s_tick stops (CU_NST no longer M2S_K) and the new life's vo_store sends all 448. Not run:
  RoboCop starts the round at full energy.

**Decisions (the user's delegation of 2026-12-12, each with its precedent):**
- D1: way (ii), not (i): it takes 24 frames of the 32 (the first tick at READY? + 151 against the arcade's about + 143),
  in FAR34 alone, at no tick's cost; (i) would take about 13 and needs C off the store (VRAM that layer A's lines do not
  have free). Precedent: M1D's new life (CU_NST and the CPU's uploads till the opening's end, vo9).
- D2: 8 keys a picture (56 pictures, 2.0 s), CU_NST at the next key owed. Precedent: m2r5's sc_hud (the clear's cells a
  few a picture through the HUD's call), fl_key's FL_KEYS a frame.
- D3: the round's opening only; a new life's opening keeps vo_store. Precedent: the brief's item (round 2's start), map
  1's M1D (vo9 after a new life), closed map 1 untouched.
- D4: fl_rs's snd_init skipped only on the next round's restart (RTX_MODE 4): the front's (0) and the record's (8) keep
  it (a tune may play there: far3.asm's "a tune's notes and noise held meanwhile"). Precedent: the brief's rule (drop a
  call only where the remaining call leaves the chips in the same state), checked by every register.
- D5: the restart's other candidates left, measured by routine (V below): the renderer's checksum (62 ms, RH2's guard),
  gameinit's work (map 1's start too), the RAM clear. Precedent: m2ts's D1 (map 1's shared code), the closed map's rule,
  RH2's real-hardware guard.
- D6: item 3 (the death's closing set-up) measured, not built: on map 2 D's 354 ms meet about 9 ms of idle time in the
  death (map 1's lightest scene had 345 ms against 368, M1E), so D composed during the death would take its pictures from
  30 to about 18 a second; m2t has D's commands issued a few a picture (the V9990 copying while the R800 plays) to
  measure, or the notes' LATE line. Precedent: M1E's "why not built", the closed map's rule (map 1's frames before
  ED-209's death unchanged).
- D7: items 4 (the change against MAME's pictures, pixel for pixel) and 5 (way (b)) left open for m2t, in the report's
  section 4's order. Precedent: the brief's deadline (the report by 05:30).

## M2DR: the datasheet review before test ROM 45 (2026-12-14); no test ROM
Report: build/archive/m2dr/m2dr.md (the verdict table in RH1's form). Tools: tools/v9k/m2dr/ (ioscan.py, the I/O
instructions added between two commits; m2dr_sw.tcl and swcheck.py, m2r2's switch frames timed against the V9990's VI,
with R#8, the names of layer A's rows 28-54 and D's pixels at each switch). Builds: main's a53d58e7 (12f7514), n1 =
87cf7259 (fix 1, 756aac8). Runs: ~/msxports-work/v9k/m2dr_runs b1 (main, GT and ST), b2 (main, GT, the rows' content),
b3 (n1, GT and ST): the courses m2rgo and m2r2gs (round 2 by play, two new lives, the game over).

**Verified (V):**
- **V [M2DR] the review's scope:** 208 I/O instructions added since 85bbdd7 (test ROM 44's source) in 9 files, in 22
  groups: fails 1 (fixed), may fail 4 (two of them RH1's #8 and #11, unchanged), fine 17. msx/opl4/ has no change since
  85bbdd7.
- **V [M2DR, OM] the V9990's frame in P1** (openMSX 22 V9990.cc, V9990DisplayTiming.hh; R#7 0 and R#16 0 read back): a
  line 63.695 us, a frame 262 lines; VI at the frame's line 240; the frame's start 22 lines after VI (1.401 ms), where
  R#18's and R#22's high scroll bits are latched (R#17 and R#21 take effect when written); display line 0 50 lines after
  VI (3.185 ms).
- **V [M2DR] fix 1:** map 2's closing (m2_dshow, every new life on map 2 and map 2's end) switched layer A to D
  mid-display on main: m2_rad's R#17-R#20 at 10.8-16.7 ms after VI (display lines 119-212; GT 11.685 and 10.760 ms, ST
  16.671 and 14.473 ms), its R#18 0 not latched for that frame (map 2's camyw 292: R#18 1). The cause: a single vo_frame
  after frames of work returns at once on a stale vo_t. m2_dshow now sets vo_t from V9_VBL before it (m2_sh0's way): the
  switch 0.059-0.067 ms after VI on both machines (n1). Bank 60 (FAR34) only, +6 bytes; make test passes (ramlint 0 new
  overlaps); zcost against zc_new24: map 1's code 0 bytes.
- **V [M2DR] fix 1 by picture:** the first new life's closing, display off and opening on n1 equal main's pictures frame
  for frame, at the same index or one later (257 frames to the play; tools/v9k/m2dr/lifecmp.py on the new-life dumps of
  lanes b4 and b5, GT); m2r2_chk finds the same lines on both (the switch frame's 8, a dump while D's names go in).
- **V [M2DR] the closing's names after the switch** (n1): D's rows 0-17 (display lines 0-143) named 3.3-4.0 ms after
  the beam passed them (M2X_MSAT takes 6.1 ms before m2_dnam); in the four closings measured those rows of D hold no
  pixel (D's pixels in rows 22, 23 and 26 only, named in time) and the names they show meanwhile are 0.
- **V [M2DR] the opening's switch** (m2_sh0): m2_rap 0.059-0.069 ms after VI, the table's 500 bytes before line 0. The
  zeros of the shown rows (m2_dclv, from the view's top) come after the beam on 3 of 6 openings on main (up to 3.04 ms)
  and 3 of 6 on n1 (up to 0.50 ms): m2_dclv starts 3.3-5.0 ms after the switch. One late row had pixels (main, GT: row 50,
  0.173 ms: D's row 22, 18 nonzero bytes).
- **V [M2DR, PM] VRAM reads:** "When VRAM read address has been modified ... it must be written in R#5"; reading P#0
  "before data preparation" outputs WAIT ([PM] P#0). Every new read set-up writes R#3-R#5 in one run, R#5 last, with the
  interrupts off; the reads then rely on *WAIT, as the writes do (RH1 #11).
- **V [M2DR] the VI handler writes no VRAM while v9_ready is 0** (msx/v9k/v9r.asm v9_irq: V9_VBL counted, then `ret z`
  on v9_ready before scroll_w and the uploads): the picture build's and the shutters' CPU transfers with the interrupts
  on are safe from it; HI writes only R#10-R#14 and P#1.
- **V [M2DR] the commands added** (ov_cmd, lb_send, vs6, fl_cmd, m2_go): CE polled first (capped), R#32-R#52 in one run
  with the interrupts off, R#52 last.
- **V [M2DR, HB] the V9958 work added:** fl_rs's R#0, R#15, S#1 and S#0 accesses and port 41h are x_flow_go's (map 1's);
  m2y's column job adds no port access. The S1990 gives the V9958 its waits on the R800 ([HB] PDF 22).

**Inferred (I):**
- **I [M2DR]** what a real V9990 shows for an R#17 write mid-screen ([PM]'s notes: the layer "starts over", unconfirmed);
  either way main's closing frame is torn below the switch's line.
- **I [M2DR]** the closing's late rows (rows 0-17) and the opening's (shown rows) change the picture only where layer A
  has content there at that frame (the van at a closing: its names at rows 46-50 are the view's rows 9-14), for one
  frame; on a real turbo R the V9958's VBL comes at every phase against the V9990 (RH1 #8), so the opening's delay varies.
- **I [M2DR]** the skipped snd_init (m2ts2) is the same on a real OPL4: its registers are static, no key is on across
  the restart, and gameinit's snd_init is test ROM 39's sequence; only the release tails of the clear's key-offs run
  11 frames longer.
- **I [M2DR]** map 1's v9b_lclose (FAR30, closed: reported only) has the same single vo_frame after vo_comp and the
  masked cells, so its vo_ra0 may land mid-display; there D's names are written before the switch and D is the view's
  copy, so the torn frame shows the same picture if the chip applies R#17 from its line on (openMSX), not if it restarts
  the layer.

**Proposed, not built:** P1 (m2_dshow's names before the beam: the table built in RAM before the switch and sent with
OTIR after it, then the names; or the names before M2X_MSAT, if no sprite needs the table moved first), P2 (m2_dclv's shown rows with the
interrupts off right after the table, if the HUD's first band allows 2.3 ms), P3 (map 1's v9b_lclose: report only).
Not covered: map 2's band lines against their swaps (RH1 #8's class), m2_eclose's switch (map 2's end, not reached by
these courses; the same m2_dshow), a closing during the van's fight.
## M2T45: test ROMs 45 and 46, map 2 whole (2026-12-14); test ROMs 45 and 46
Report: build/archive/m2t45/m2t45.md (the pictures beside it, the sent files in send45/ and send46/). Tools:
tools/v9k/m2t45/ (mknotes45.py and mknotes46.py, the sent files from the previous test ROM's; romdiff.py, two ROMs'
bytes by bank with far labels; mkp45.sh, a lane's build folder; lane45.tcl and lane46.tcl, the play checks in one
cr2_seq session; pic45.tcl, lane_pic.tcl with this build's FAR33 sites; lwait.sh; check45.py, a session in brief).
Builds: test ROM 45 = 7f83121f4db2968359a5cd9bf1bd238f2489e8c027eb0919e40540ef3c956456 (12f7514, `make rom TAG=45 D4=1`),
without D4 77b60211; test ROM 46 = 5b11b5cbf105669f4c7317263790e02423acbf30f2c2fc1e5782bc44659c7aef (31dc60d: m2dr's fix
756aac8 and V9_TESTID 46, `make rom TAG=46 D4=1`), each from a fresh clone of GitHub's main; `make test` 206 OK (18
skipped) on both.

**Verified (V):**
- **V [M2T45] a fresh clone of main does not build with make alone** (12f7514, 31dc60d): `make rom TAG=45 D4=1` stops in
  v9game after 503 s (mkv9game.py write_cr4_reserves2: no build/v9k/map2_m2f/sprites2.npz, read since m2tg 77f1378);
  `make v9game2` first stops too (m2f's files take `| v9game enemies`): a cycle. map2.mk's `make v9m2f` first (368 s),
  then `make rom` (104 s): the ROM equals this clone's, built on main's build/, byte for byte.
- **V [M2T45] D4 needs `D4=1`:** the Makefile's `--d4` (line 439) sets rom.inc's D4_ON; the 2-key start is assembled only
  under it (gameinit_far.asm, rtext.asm). TAG=45 without D4 against main's TAG=44: 1 byte, 034D01h (RAM2, the MSX2 HUD's
  TAG digit 10h -> 11h); zcost against zc_new24: 0 bytes outside sites. The D4 build adds banks 28 (FAR2, x_game_init's
  block and the code 1Fh on after it), 33 (FAR7) and 35 (FAR9).
- **V [M2T45] the number:** V9_TESTID (msx/equ.inc) was 43 from CR5 (8a4682c) to 31dc60d, so test ROMs 44 and 45 showed 43
  above the lives and "ROBOCOP V9K TEST43" on the turbo R's screen (7128Dh, 712A5h, 71377h); TAG sets only the RAM2
  byte. 31dc60d sets 46: test ROM 46 has TEST46 there and "46" in round 2's HUD.
- **V [M2T45] test ROM 45 by play and idle** (lane a, every course a fresh machine with rg_ram_random): into round 2 on the
  GT and the ST with the MoonSound (TSG, TSS: 15,900 and 3 lives on arriving, 20,300 at 163.2 s) and without it (TST, TSN:
  15,000); D4 on both (TSD, TSDS: fl_d4i 40.57 s, score 0); KRGF and KRGS 400 s (a death on map 2 at 318.2 s, the new
  life 319.5 s, ticking at the end); idle 110 s on GT + MS, ST + MS and GT (I, IS, IT; IV and IVS with pictures every
  5 s: the attract, no garbage); TLC on the D4 build and the build without it: tick for tick (2,906), 29 dumps byte-equal.
  No crash line in any course. KRGF as a session's 12th course never reached round 2 (fl_go 0): first in its session it did.
- **V [M2T45] round 2's true-raster pictures** (CLR on the GT, pic45.tcl, m2k_caps --raster --mamepx, 53 dumps): 0
  character px, the car 0 of 5,481 px, crate-flash choices 0 bad; HUD and band differences only in the 4 STAGE CLEAR
  pictures (395 HUD px and 16 band lines each: the green text, outside the tool's model). Looked at: the start, both
  streets, the motorcycle, the van's fight, STAGE CLEAR over the stopped van.
- **V [M2T45] the HUD's 10,000s digit with the 2-key start:** CLR's score shows 9200 (tick 1020), then "0000", "0800",
  "0300", "0400" (ticks 1090-1289) and "5300" ... "9600" to round 2's end, in the VRAM (v9sheet) as in the raster: block
  A (row 3's columns 5-6, M2R4) never comes. By play the score enters round 2 over 10,000 and shows whole (KRGS: "20300"
  with 00020300 in RAM). Not fixed (a product change); in test ROM 46's known lists.
- **V [M2T45] test ROM 46** (session c46): M46GO and M46GS (round 2 by play, the keys muted from the change, GT and ST
  with the MoonSound): m2_lcl 2, m2_lopen 2 (first 151.2 s and 152.5 s), m2_over 1 (168.84 s), no crash; TSD and TSDS as
  test ROM 45's; I, IS, IT 110 s. Against test ROM 45: banks 26, 56 (the ID's 4 bytes) and 60 (the fix) only.
- **V [M2T45] m2k_caps.py stops** (IndexError, line 281) on a `dump` line whose slots are empty (lane_pic's crate-flash
  dumps at tick 523, a scene's switch); the run's list without those lines gave the figures.

**Inferences (I):**
- **I [M2T45]** fault 3 comes from m2_hud's block A when round 2 starts under 10,000: M2R4's checks had the score over
  10,000 from round 2's start (by play, or a forced 123,400). By play it shows only if a continue resets the score below
  10,000 (not checked).
- **I [M2T45]** test ROM 46's closing switch is m2dr's measured timing (0.059-0.067 ms after VI): its FAR34 is m2dr's
  build's, which differs from 46 in FAR30's ID bytes only (the main thread's comparison).
- **I [M2T45]** the fresh-clone cycle needs only m2f's order-only v9game broken: m2f_gen.py reads map 1's v9c*.bin for
  gen.json's count alone, which the ROM does not read (the fresh build's equal SHA).

## M2HS (2026-12-14): map 2's score without its 10,000s digit on course CLR

**The answer.** The product never had the fault, and test ROMs 45 and 46 do not have it with their 2 key either. Map 2's
HUD call (msx/v9k/v9text.asm m2_hud: blocks A and B, M2R4) is installed by fl_hook, and fl_hook runs on both ways into
round 2: by play (fl_go, at map 1's clear) and D4's start (fl_d4s, the 2 key held at x_game_init). Course CLR, and every
m2c course (CLR, CLS, QUI, SHO, LIF, OVR: m2c_kind's lab2), starts round 2 with m2a's lab start instead. That start writes
st_carry+5 = 2 at x_game_init's entry. In a D4 build, x_game_init's D4 branch then finds the round already set
(`ld a,(st_carry+5) / or a / jr nz,gi_d4`) and skips fl_d4s; a product build has no D4 code at all. So no fl_hook runs, and
v9_pic's HUD call stays map 1's (FAR30's v9h_hud): no m2_hud, no block A or B, for the whole round. No product change was
made: main's ROM (make rom TAG=44) stays 7e785d69168d8df23932c1e25e71059e8182e75c426d300f31cdd1f2bef99a4d.

**Verified (V):**
- **V [M2HS] the three starts** (tools/v9k/m2hs/m2hs_probe.tcl on the D4 build of 95b2e98, make rom TAG=44 D4=1, ROM
  999f0662...; FS-A1GT + GFX9000, seed 41, the shooting walk; the score set at round 2's tick 250; W/m2hs_runs/d4, lab,
  d4hi):
  - d4 (the 2 key held at x_game_init): V9P_HUDC is 3C:A015 (FAR34's m2_hud) from the round's first picture. M2H_S was
    written at the first picture (power-on bytes 01 16, then 00 00) and at the 10,000 crossing (tick 316, score
    00 01 01 00: 00 00, then 00 01). The VRAM render shows "10300" at tick 357 and "11800" at tick 600 (block A's "1").
  - lab (st_carry+5 = 2 at x_game_init, as CLR): V9P_HUDC stays 38:A00F (FAR30's v9h_hud) for all 1,093 pictures,
    m2_hud is called 0 times, and M2H_S keeps its power-on bytes 01 16. HUDG row 3 holds the "1" (column 6: glyph 05),
    but no sprite shows it: the render shows "0300" at tick 349 and "2000" (12,000) at tick 600, as m2t45's CLR
    pictures do.
  - d4hi (99,900 at tick 250, the 100,000 crossing at tick 316, HI following the score): block A shows "10" and block B
    "1": the score "100300" and HI "100300" at tick 356, "101800" for both at tick 600.
- **V [M2HS, REA] the arcade's continue resets the score:** player_restart ($3D78, a continue's new life at his place)
  calls player_init ($29CC: score $FFB214 = 0, stage 1), then puts back only $FFB218 (the stage), $FFB21D and $FFB21E.
  So in the arcade a continue in round 2 restarts the score at 0 in round 2.
- **V [M2HS] the port has no continue:** a game over (msx/far2.asm fg_over; on map 2 fl_go's m2_over) shows GAME OVER,
  the record if there is one, then the title. A new game starts at round 1, and round 2 is then reached by play
  (fl_go's fl_hook).

**Inferred (I):**
- **I [M2HS]** the other ways into round 2 with the score under 10,000 (a low score at map 1's end, score_sub's
  penalties) take the by-play path, so fl_hook is installed and the crossing works as in run d4. A by-play crossing from
  a blank block A was not run; m2t45's KRGS showed by play the 1 to 2 change.
- **I [M2HS]** m2c's lab courses run none of fl_hook's map-2 code: v9_pic's m2w (fl_pic: m2_open, m2_lopen, FL_M2OV),
  m2m (m2_lcl), m2r (m2_rnd), m2_hud and m2s_tick (m2ts2's store keys). fl_hook sets all of them together, and its
  V9P_HUDC patch was never seen in run lab. Checks of those parts on CLR, CLS, QUI or QUS saw map 1's code.
- **I [M2HS]** why CLR's STAGE CLEAR pictures still lack the digit: sc_arm moves the HUD call to sc_hud, which calls
  m2_hud on map 2. Its first call there finds M2H_S stale and marks both partners for a rebuild (HUDL's FFh). But that
  picture's HUD inputs are unchanged (hud_ok 1), so hud_build takes its hud_same exit and hud_sprites never compares the
  blocks. No partner flips, block A's cell is never written, and M2H_S is then up to date. In the product, m2_hud runs from
  the round's first picture (hud_ok 0), so its check and hud_build's always see a score change in the same picture.
  Not run to STAGE CLEAR here.

**Proposed, not built:** P1 (the courses): m2c's lab start on D4 builds holds the 2 key at x_game_init instead of writing
st_carry+5 (m2hs_probe.tcl's d4 mode), so that map 2's hooks run; the courses' tick baselines then start again (D4's
intro). P2 (hardening, optional, FAR34 only, no change in the product's pictures): m2_hud clears hud_ok when M2H_S
changes, so that its HUDL FFh request never meets hud_same.
Not covered: the true raster (m2k_caps --raster) at the crossing (only the VRAM render, v9990screen.py); a by-play
crossing from blank in round 2.

## M2V46 (2026-12-14): test ROM 46's map 2 as the player sees it; no test ROM

Test ROM 46's exact file (build/msx, SHA-256 5b11b5cb...7aef) on fresh FS-A1GT and FS-A1ST with the gfx9000 and the
MoonSound, random power-on RAM, by play (KRGF, KRGS, M2GO, M2GS) and from D4's start (TSD, TSDS; CLRD, CLRDS: the 2 key
held at x_game_init's entry with m2c's clear pilot, no st_carry write, so fl_hook runs). Whole V9990 frames at map 2's
flow events (tools/v9k/m2v46/m2v46_lane.tcl, m2v46_lane2.tcl; true raster by tools/v9k/m2v46/v46_sheet.py), looked at.
Report and pictures: build/archive/m2v46/m2v46.md.

**Verified (V):**
- **V [M2V46] fault 1, one red frame by play:** at 141.798 s on M2GO (GT) and M2GS (ST), between map 1's bonus text and
  round 2's intro, the whole screen is red with the text dim. In the 14 frames in a row from 141.698 s, only this one is
  red: the text on black before it, black after it (R#8 02h, display off, from 141.815 s). Its 192 writes to port 61h (a
  64-entry palette load) fall 40.6-50.0 lines after the VI, before line 0, so the whole visible frame shows map 2's
  palette over the text screen. With the keys held (KRGF, KRGS) the texts are cut; D4's start has no bonus text.
- **V [M2V46] fault 2, map 2's end text over scrambled tiles:** from D4's start (CLRD on the GT, CLRDS on the ST), after
  STAGE CLEAR (fl_go and m2_eclose 180.58 s / 180.55 s), "ROBOCOP upholds the law. / Order is maintained. / BONUS 20000 /
  Standby for next call." is typed on black rows. All the other rows show map 2's arena tiles, scrambled, from 182.1 s to
  184.6 s. R#8 82h. R#21-R#24 36, 1, 0, 32 (layer B at Y 292) and R#13 0, against map 1's clean bonus text: 36, 0, 0, 8
  and R#13 1.
- **V [M2V46] passed:** round 2's intro, READY? and the opening by play and from D4's start; the HUD from the first play
  picture; the score's 10,000s digit from D4's start (9900 -> 10100 at 84.12 s) and by play (15,900 at the start,
  19,500 -> 20,100 at 163.1 s); new lives on map 2 (M2GO, M2GS, KRGF, KRGS, TSD): the closing's first eight frames in a row
  whole, the opening; the street and the van's fight with every character whole (CLRD, CLRDS); after map 2's end the
  entry (rank 6, 35,000), BEST PLAYERS, PRIME DIRECTIVES, the holster, the title, the boot text; map 2's game over
  (GAME OVER, then the attract, a new game at round 1).
- **V [M2V46] seen once at 0.5 s steps, not measured:**
  - map 2's end at 181.10 s (GT) / 181.07 s (ST): the van gone, its bullet holes left in the air, before the closing;
  - map 2's game over at 170.87 s (both): the scenery black, the characters still drawn in wrong colours (RoboCop red
    and green, the chainsaw man's legs green), the HUD with POWER in blue.
- **V [M2V46] by play the walk stalls:** KRGF and KRGS (map 1's walk) keep RoboCop at camxw 768 from 162 s, until the
  TIME 0:00 deaths at 318 s and 496 s. The van and map 2's end are reached only with m2c's pilot.
- **V [M2V46] tool:** m2c_pilot.tcl sources tools/openmsx_game.tcl again, which replaces m2j4_lab's v9b_in and
  v9b_write wrappers (frames without .v9pw) and any rg_dump9_now wrapper. m2v46_rewrap.tcl puts them back. The kr
  courses run in a session after m2c_pilot.tcl died on map 1 (RED, REDS in s2: no energy fill).

**Inferred (I):**
- **I [M2V46]** fault 1 is v9_mapset(2)'s palette load made one frame before the change's display-off: the same kind of
  fault as m2r2's red display-off, which R#15 = 0 fixed for the backdrop. Here the text screen's own pens take map 2's
  colours.
- **I [M2V46]** fault 2 is map 2's end screen (m2_eclose's path, run only through fl_hook) leaving layer B on map 2's rows,
  where map 1's text screen has a cleared area. The m2c lab courses (CLR) never ran this path (m2hs), so it was never
  seen before. Not read in the source.
- **I [M2V46]** the scrambled rows are drawn by tools/v9990screen.py from the dumped VRAM and registers, the renderer every
  step uses; no openMSX screenshot was taken.
## M2MK: the build for a fresh clone, and the test number from TAG (2026-12-14); no test ROM

Branch m2mk from main's 054413c (clone ~/msxports-work/v9k/m2mk); the proof's fresh clone ~/msxports-work/v9k/m2mk_runs/fresh
of m2mk's head 07285ea (cloned from the step's clone, the untracked `arcade` link only, build/ empty); runs in
~/msxports-work/v9k/m2mk_runs (progress.txt is the step's log). No emulator. Commits: c7c067b (the cycle), 07285ea (the
number). Report: build/archive/m2mk/m2mk.md.

**Verified (V):**
- **V [M2MK] the cycle:** tools/v9k/mkv9game.py write_cr4_reserves2 (m2tg, 77f1378) reads build/v9k/map2_m2f/sprites2.npz,
  and tools/v9k/m2tb/m2chain.mk's m2f rule took `| v9game enemies`, since m2f_gen.py read map 1's store
  (build/v9k/game/v9c*.bin, v9game's output). It read it only for gen.json's count (in_m1: robocop_cells_in_map1_store,
  other_cells_in_map1_store, i_shared), and no file of the repository reads gen.json (grep: m2f_gen.py alone names it).
- **V [M2MK] the fix (c7c067b):** m2chain.mk gives v9game the prerequisite `$(V9M2F)/sprites2.npz`, beside the m2f rule
  (the Makefile's own v9game rule is read before map2.mk defines V9M2F, and a rule's prerequisites are expanded as it is
  read); the m2f rule's order-only prerequisites are `images enemies $(V9M1)/v9map1.stamp $(M2TB_CAPS)` (what its tools
  read besides its normal prerequisites) in place of `v9game enemies`; m2f_gen.py's count leaves out map 1's store (those
  three figures; the rest of gen.json and sprites2.npz unchanged).
- **V [M2MK] the order** (`make -n rom TAG=44` in the fresh clone, build/ empty): map 1's capture and conversions, map 2's
  MAME runs, v9map2, m2b, d2s, m2f (v9m2f), then mkv9game.py, mkv9map2.py, mkrom.py.
- **V [M2MK] the proof:** in the fresh clone (build/ empty) `make rom TAG=44` alone rc 0 in 1,376 s (22 min 56 s, 19 MAME
  runs; m2f 06:03:20-06:09:25, then mkv9game.py at 06:09:29), SHA-256
  92b4324df3109cdecabf0ae5387e270ea718cf5e07c32393e5e48a262534e09c, the step's clone's `make rom TAG=44` byte for byte
  (cmp); then `make test` rc 0 in 65 s, 206 tests OK (16 skipped). The fresh m2f's sprites2.npz equals the synced tree's
  (made by m2f_gen.py before m2mk) array by array (1,437 cells, 2,810 keys, 1,204 records, the index, banks and pen map).
- **V [M2MK] an incremental build:** after `touch tools/v9k/m2f/m2f_gen.py`, `make --debug=b -n rom TAG=44` remakes only
  the phony targets every build runs (images, level, msxlevel ... v9game, v9game2, v9p2, v9inc, rom) and no file of map
  2's chain, and `make -n` lists the same commands as before the touch; `make rom TAG=44` rc 0 in 104 s, 92b4324d. After
  `touch tools/v9k/mkv9game.py` the same (v9game is phony: mkv9game.py runs at every build, and m2f no longer waits for
  it); 100 s, 92b4324d. No tool is among map 2's steps 1-5's prerequisites (m2tb's rule, for the restored and touched
  snapshot): after an edit of an m2b, d2s or m2f tool, `make v9m2chain`.
- **V [M2MK] the number (07285ea):** msx/equ.inc `V9_TESTID: equ TAG`, rom.inc's TAG (tools/mkrom.py --tag, the
  Makefile's TAG): msx/game.asm includes rom.inc before equ.inc, and every other assembly reads V9_TESTID from
  main_labels.inc, so none refers to it forward. tools/mkrom.py: V9_TESTID in ZERO_OK (0 in an untagged build), and with
  --v9k a tag outside 0-99 refused (the HUD and the turbo R's message show two digits; `--tag 100` rc 2).
- **V [M2MK] `make rom TAG=44`** (the merges' reference) shows 44. Against main's 7e785d69 (zc_new25's) it differs in 4
  bytes, all in bank 56 (FAR30, msx/v9k/v9boot.asm): 071292h (s_ntr+73h), 0712AAh (mnl0+11h, the OPL4 monitor's label)
  and 07137Ch (s_v9k+15h, "ROBOCOP V9K TEST44"), 36h -> 34h each, and 07170Ah (hsg3+1Ch, the HUD's units glyph)
  0Ah -> 08h. zcost against zc_new25: those 4 bytes as 'other', nothing else; `make test` 206 tests OK (16 skipped),
  ramlint 0 new overlaps (RBV 0 and 1). The ROM: 92b4324df3109cdecabf0ae5387e270ea718cf5e07c32393e5e48a262534e09c.
- **V [M2MK] `make rom TAG=46 D4=1`** gives 5b11b5cbf105669f4c7317263790e02423acbf30f2c2fc1e5782bc44659c7aef: test ROM 46's
  file in the iCloud folder's build/msx (ROBOCOP_ARCADE_V9990_test46.ROM), byte for byte.
- **V [M2MK] without TAG** V9_TESTID is 0, the release's: no number and no test-only code (`if V9_TESTID`: the OPL4
  monitor, the black box). The Makefile's notes make an untagged `make rom` the release's ROM; msx/v9k/v9boot.asm has
  "in a release (V9_TESTID 0)"; the plan's m2mk row "the release's 0 kept". Before m2mk an untagged build carried the
  hand-set number (46) and that code.
- **V [M2MK] the untagged build stops, before m2mk too:** `make rom` without TAG ends in msx/far6.asm's checks (lines 2610
  and 2639: "w1_img out of robo_sprites' room (57E7h..rs_s8)", "tgi_img past robo_sprites' room (rs_s8)"), with m2mk's
  equ.inc (V9_TESTID 0) and with main's 054413c equ.inc (V9_TESTID 46) alike. TAG 0 assembles other main code (msx/input.asm,
  hud.asm, isr.asm and enemies.asm under `if TAG`), which moves rs_s8; V9_TESTID is read only in FAR16 (msx/far16.asm and
  the opl4/okiload.asm, pwdet.asm and pwmon.asm it includes), FAR30 (msx/v9k/v9boot.asm, v9hud.asm) and the sound's bank
  (msx/opl4/player.asm), none in the main code. The clone's last untagged ROM was made on 2026-12-12 at 21:02.

**Inferences (I):**
- **I [M2MK]** a release (untagged) build needs its own step for the main code's room (FAR6's pictures in robo_sprites'
  room under TAG 0's main code); not in m2mk's scope.
- **I [M2MK]** the notebook's fresh clone gives these bytes only with MAME 0.289 and the same Python and numpy (m2tb's
  caveat); with the snapshot restored and touched, `make rom TAG=44` runs no MAME, as before.

## M2FIX (2026-12-14): test ROM 46's two faults on map 2's paths fixed; no test ROM

Branch m2fix from main's 9c7805e; the fix dd83b1c (msx/v9k/v9text.asm, FAR34 only). Builds: `make rom TAG=44`
738df8e6137cdff8f1a4b5c4efdc6f3d19eafaf4493e7786760e6a8247d3c8c7 (zcost against zc_new25/game_v9k_test44: bank 60 only,
map 1's code 0 bytes; `make test` passes, ramlint 0 new overlaps) and its D4 twin (`D4=1`, 9446c80d...a382) for the
courses. m2v46's paths on fresh FS-A1GT and FS-A1ST with the gfx9000 and the MoonSound, random power-on RAM
(tools/v9k/m2fix/m2fix_lane.tcl: CLRD, CLRDS from D4's start with m2c's clear pilot; M2GO, M2GS by play), every frame of
the events dumped; figures by tools/v9k/m2fix/fxstat.py. Report: build/archive/m2fix/m2fix.md.

**Verified (V):**
- **V [M2FIX] fault 2's cause:** in test ROM 46's end-text frames, layer A's names show T (row 0's first name 64) and T's
  pattern lines 16-231 hold the store's cells on T's rows 0-3 and 10-26 (m2v46's kept dumps: 182.1 s rows 4-9 and 26 still
  black, 183.1 s rows 24-26 written too), the order of fl_key's m2ts chain (keys 0-31, then 80-223; 32-79 kept). fl_go
  sets RTX_KEY = RTX_END = 0; fl_key goes on into its chain when RTX_END equals V9_STEND, and V9_STEND (3C6Ah) is a
  word of CELLBUF here, not a set-up's (msx/v9k/v9ram.inc), 0 at the van's end.
- **V [M2FIX] fault 2 fixed:** map 2's end branch of fl_go sets RTX_KEY = RTX_END = V9_STEND + 1 (+ 2 when that is FL_IK0),
  where the chain cannot start. CLRD (GT) and CLRDS (ST): the end text on black as map 1's in every dump, 165 a machine
  from 181.87-181.90 s to 184.80-184.84 s (each 1/60 s; 12 single frames between dumps), T's bytes outside the pens 1,
  13, 14: 0 in all (test ROM 46: 19,262 and 20,071), black 98-100 %. A store write into T would stay (T is filled once), so
  0 in the last dump proves none in the gaps. The last dump of each ("B", its window to the next VI 0.48 s on) renders
  BONUS 20000 green: m2_vpon's 96 palette writes come 0.20 s after the display-off (185.04 s GT, 185.00 s ST), so that
  colour is the renderer's (the window's last palette), not a shown frame.
- **V [M2FIX] fault 1's cause and fix:** fl_doff's R#8 02h is taken at the V9990's next frame start, and v9_mapset(2)'s
  64-entry load came in the same frame's blank after that start (test ROM 46: 192 writes in the frame of VI 141.798 s,
  R#8 on). fl_v9fr (after fl_doff, before v9_mapset) waits for the display period, the vertical blank and the next
  display period (VR, P#5 bit 6; each wait capped). Now the 192 writes fall in the frame of VI 141.8148 s, 4.9-5.5 ms
  after its VI (GT and ST, both sessions), with R#8 02h; the 14 frames from 141.698 s: the bonus text on black (7), black
  (7); no red pixel beyond the text's own red (0.2 %) in any. GT and ST alike in s1 and s2.
- **V [M2FIX] timing:** the black between the texts starts as before (141.8148 s); round 2's intro and all after it come one
  frame later than test ROM 46's on the same course (fl_d4i 144.945 s against 144.928 s, m2_open 145.089 s against
  145.072 s, GT and ST): fl_v9fr's wait (one or two frames) is counted in the intro's 12 VBLs from RTX_T0, but v9_mapset's
  interrupts-off frames are not, so the sum lands one VBL later in this phase.
- **V [M2FIX] suspect 3 (map 2's end):** on both machines the van vanishes 0.23 s after fl_go (GT 180.798 -> 180.815 s,
  ST 180.765 -> 180.781 s), when m2_dshow shows D (layer A's view composed from its names); its bullet holes (sprites) and
  its rear door stay, with RoboCop and STAGE CLEAR, until the closing's rows cover them (about 0.8 s, 45 frames). Not
  compared with MAME (m2n's run ends at STAGE CLEAR). Not fixed.
- **V [M2FIX] suspect 4 (map 2's game over):** the picture with black scenery and the characters in wrong colours is one
  dump (GT 170.8853 s, ST 170.8520 s) whose window spans two V9990 frames (its next VI unrecorded: m2_over's DI and
  m2_ioff). R#8 per VBL: 82h at 170.8858 s, 02h at 170.9203 s. Bank 0's black (m2_palw) is written at 170.9030 s, 16 lines
  after the frame's VI, after R#8 02h and after the held picture's last line; the next frame is black, then GAME OVER.
- **V [M2FIX] tools:** session s1 ran CLRD and CLRDS before M2GO and M2GS; m2c's pilot kept RoboCop's energy into the kr
  courses (no death on map 2), so s2 ran M2GO and M2GS alone in a fresh openMSX (as m2v46's s3).

**Inferred (I):**
- **I [M2FIX]** suspect 4 is the renderer's, not a shown frame: the black pens come after the held frame's display, and the
  display-off is taken at the next frame's start (R#8 02h written before it), so no frame shows them with the display on.
  Within the held frame, m2_rad's R#17-R#20 change mid-display may show D's rows below that line for that one frame (R#17
  is taken per line, m2dr); not measured.
- **I [M2FIX]** suspect 3: the van is drawn on layer A by its own path, not in the names m2_comp reads, so D lacks it; its
  holes are sprites on the masked cells. A fix (the van in D's compose) is not small. Not read further.
- **I [M2FIX]** a latent risk of fault 1's kind at round 2's intro's end: fl_doff, then at once the store's keys
  FL_IK0-FL_IK1 into T's rows 4-9 (the intro's glyphs). In both runs fl_doff came 0.6 ms after the V9990's VI (VI
  144.4682 s, flg1 144.4688 s), before the frame's start, so that frame was off; a later phase would show those rows'
  cells for one frame. The same fl_v9fr after that fl_doff would close it (READY? up to two frames later). Not changed:
  not seen.

## M2T47 (2026-12-14): test ROM 47's play check; test ROM 47 (sent at 06:39)

Test ROM 47's exact file (build/msx/ROBOCOP_ARCADE_V9990_test47.ROM, SHA-256 b5da5c74...2260: `make rom TAG=47 D4=1` from
GitHub's main 21a0bb1 in a clone whose build/ make made from nothing) on fresh FS-A1GT and FS-A1ST, each with the gfx9000
and the MoonSound, random power-on RAM, in three sessions of one lane (tools/v9k/m2t47/m2t47_lane.tcl: s1 CLRD, CLRDS = D4's
2-key start + m2c's clear pilot; s2 M2GO, M2GS = by play; s3 I, IS, IV, IVS = the idle path), with m2fix's dense series
(tools/v9k/m2fix/m2fix_lane.tcl) and figures (tools/v9k/m2fix/fxstat.py). Report and pictures: build/archive/m2t47/m2t47.md.
**Passed: no new fault.**

**Verified (V):**
- **V [M2T47] map 2's end text on black:** CLRD (GT) and CLRDS (ST), 165 dumps each every 1/60 s from 181.90/181.87 s to
  184.84/184.80 s: T's bytes outside the pens 1, 13, 14 are 0 in all 330, black 98-100 %; the text typed whole; +20,000 at
  184.838 s (GT), 184.804 s (ST).
- **V [M2T47] no red frame at the change into map 2:** M2GO (GT) and M2GS (ST) by play, the 14 frames from 141.698 s: 7 of the
  bonus text on black (R#8 82h, red 0.002 = the text's own), 7 black (R#8 02h from 141.8148 s).
- **V [M2T47] the test number 47** above the lives in map 2's play (53.35 s, both machines) and in the new lives' frames.
- **V [M2T47] new lives and the game over on map 2 by play:** lives lost at 151.18 s and 159.61 s (ST 159.53 s), openings at
  152.49 s and 160.97 s (ST 160.92 s), the game over at 168.857 s (ST 168.827 s), GAME OVER on black from 170.97 s, then the
  attract and a new game at map 1 (the course's keys) by 199.86 s.
- **V [M2T47] the idle path:** no key from the reset for 110 s (I, IS) and 112 s (IV, IVS, a picture every 5 s) on both
  machines: no game tick, no freeze; the attract's screens (BEST PLAYERS, PRIME DIRECTIVES, the holster, the title with the
  port's credit, the boot text, the noise screen, the title's flash). IV and IVS render the same pictures.
- **V [M2T47] the same course as M2FIX's on test ROM 44's D4 twin:** every map 2 flow event on the same logic tick, the times
  within 0.2 ms (the openings 0.1-0.2 ms earlier).
- **V [M2T47] the known faults as M2FIX recorded them:** the van vanishes 0.23 s after STAGE CLEAR (GT 180.798 -> 180.815 s,
  ST 180.765 -> 180.781 s), its holes and rear door left until the closing covers them (suspect 3, open); the game over's
  two-frame dump at GT 170.8853 s, ST 170.8520 s (suspect 4).
- **V [M2T47]** the turbo R's own V9958 on CLRD/CLRDS: 31,775/31,787 writes, 13 "faults", "message no", as M2FIX's CLRD.

**Inferred (I):**
- **I [M2T47]** suspect 4 is the renderer's and suspect 3 is D's compose without the van (M2FIX's readings, unchanged); the
  V9958 writes are the test ROM's OPL4 monitor.

**Not done:** the sound (not listened to or measured); the name entry, BEST PLAYERS and the title after map 2's end were not
pictured here (the run went on to 258.6 s in the attract; m2v46 pictured them on test ROM 46); IT (GT without the
MoonSound); MAME; real hardware.

## M2REL: the release's untagged build assembles (2026-12-17); no test ROM

Branch m2rel from main's 98d59ef (clone ~/msxports-work/v9k/m2rel); runs in ~/msxports-work/v9k/m2rel_runs (progress.txt
is the step's log); lane b (msx-ai-b) for the courses. Commit: 8c748a8 (the fix). Report: build/archive/m2rel/m2rel.md.

**Verified (V):**
- **V [M2REL] what TAG 0 assembles differently:** rom.inc's TAG (tools/mkrom.py --tag; 0 without it) and msx/equ.inc
  V9_TESTID (TAG's, since m2mk). `if TAG`: in the fixed code six blocks (msx/isr.asm before iv_spr 25 bytes,
  msx/input.asm lab_keys 16 and read_input's call of it 3, msx/enemies.asm en_step 7, msx/hud.asm hcl2 12 and hud_update
  8: 71 bytes), RAM3's TEST in the score's place (msx/weapons.asm), FAR19's test keys and key 4 (msx/far19.asm). `if
  V9_TESTID`: FAR16 (the black box, the OPL4 monitor: msx/opl4/okiload.asm, pwdet.asm, pwmon.asm), FAR30
  (msx/v9k/v9boot.asm: the monitor's labels, the number on the turbo R's screen; v9hud.asm: the number over 1UP, hud_pw)
  and the sound bank (msx/opl4/player.asm opl_tick). tag.inc's patterns are 128 zero bytes without TAG (the same size);
  TAGSPR is 0 in every build.
- **V [M2REL] the first stop, FAR6:** the untagged main labels against TAG=44's, by address: the shift grows to 25, 41,
  44, 51, 63 and 71 bytes at iv_spr, read_input, ri_sp, et0, hud_update and hu0, so robo_sprites came at 57BBh and rs_s8
  at 5843h (57E7h and 586Fh in a test build). msx/far6.asm's w1_img (83 bytes, m2h4 946c503) and tgi_img (27, m2y
  d029cba) from W1_AT 5800h end at 586Eh, one byte under a test build's rs_s8; an untagged build left 67 bytes there,
  and both guards (msx/far6.asm lines 2610 and 2639) stopped it.
- **V [M2REL] the second stop, the sound bank:** with FAR6 assembled, msx/sound.asm's guard "the sound bank reaches the
  OPL pages' table (97C8h)": opl_tick's release path (pw_wt's test, then the far call: 14 bytes) is 6 bytes longer than
  the test builds' far call every tick (MN1 b25b877: 8 bytes), and a test build's bank ends at 97C6h (SND_END).
- **V [M2REL] the fix (8c748a8):** each of the fixed code's six blocks has an `else` for a release with its room, so the
  fixed code has one layout in every build: jr over NOPs where the code runs through (isr 25: jr iv_spr and 23 NOPs, not
  reached on the V9990 edition, whose VBL jumps to iv_clock before it; en_step 7: jr and 5; hud_update 8: jr and 6), ret
  and NOPs (hcl2: ret and 11), NOPs (lab_keys 16: nothing calls it; read_input's call 3). Each size is a constant
  (TGB_IV, TGB_LK, TGB_RI, TGB_EN, TGB_HC, TGB_HU) that the test builds check (`if $-start-TGB_x` then error). opl_tick
  takes the far call every tick in every V9K build (`if V9K`, was `if V9K * V9_TESTID`) and x_pw_tick
  (msx/opl4/pwdet.asm) reads pw_wt first in every V9K build (the test builds after mn_tick, as before).
- **V [M2REL] the test builds' bytes:** `make rom TAG=44`
  23789ccbdf8bc66c23b69c673f4f76c8fbabf7dc547638bdc9fd42cda532a283 (zcost against W/main_logs/zc_new27/game_v9k_test44:
  0 bytes); `make rom TAG=47 D4=1` b5da5c74c3ce6e60d7b6743885823a34a6babe32b8b3870d046cb522447c2260, cmp equal to test
  ROM 47's file (build/msx).
- **V [M2REL] the release:** `make rom` rc 0, build/rom/game_v9k.rom
  f07a8f82da1e21726b4e3537a56547a6c32d127a851717be18f52c0cfd304b46; rom.inc TAG 0, CHEAT 0, INVULN 0, D4_ON 0, LAB 0 (no
  D4 start, no lab or cheat code); `make rom CHEAT=1` (the release's cheat ROM) rc 0 too. Against test ROM 44 bank by
  bank: banks 0-1 (the fixed code) differ in 71 bytes, all inside the six blocks, and every label both builds have has
  one address (TAG and V9_TESTID aside; iv_d0 and lab_keys only in the test build); the sound bank (3Fh) is test ROM
  44's byte for byte. Differ besides: bank 26 (RAM2's, RAM3's code: 986 bytes), 42 (FAR16: 2,227), 45 (FAR19: 3,361) and
  56 (FAR30: 7,246), whose own labels move. No other assembly reads them: tools/mkrom.py gives every bank only
  main_labels.inc and checks each jump table against msx/equ.inc's entry points.
- **V [M2REL] the courses** (tools/v9k/m2rel/m2rel_lane.tcl: tools/v9k/v9run.tcl's fresh machines, random power-on RAM
  and V9990 VRAM; pictures by tools/v9k/v9sheet.py, tools/v9990screen.py): PG, FS-A1GT + gfx9000 + MoonSound (seed 41,
  72 s, SPACE at 10 s, then the walk from 26 s): the attract at 12 s (the SPACE at 10 s before it: black at 9.5 s), the
  game started by the walk's fire at 26.0 s (the story at 30 s), map 1's play 42-72 s (785 ticks); PS, FS-A1ST + gfx9000
  without the MoonSound (seed 43): the game started by the SPACE at 10 s (the story 12-22 s), play 26-72 s (1,263
  ticks); IG and IS (the same machines, no key from the reset, 62 s, a dump every 5 s): no logic tick, the attract (BEST
  PLAYERS, PRIME DIRECTIVES, the holster, the logo, the title with the port's credit at 40 s on both, the boot text, the
  noise screen), SP CFxxh at every dump from 8-10 s; LG and LS (the same machines, seeds 51 and 53, the walk to 242 s, a
  dump every 10 s): lives lost, the game over (LS: GAME OVER at 90 s and 170 s), the attract and new games by the walk's
  fire, map 1's play again (4,014 and 4,476 ticks).
- **V [M2REL] no test number:** at 42.0 s PG's picture and CG's (test ROM 44's ROM, the same machine, seed and keys)
  differ in 64 pixels, all at x 9-23, y 0-7: the "44" over the lives (tools/v9k/m2rel/hudcmp.py); at every course's end
  the turbo R's own V9958 shows "ROBOCOP V9K", "THE PICTURE IS ON THE V9990 (GFX9000) OUTPUT." and "openMSX: set
  videosource + TAB" in the release, "ROBOCOP V9K TEST44 OPL4 MONITOR" and the monitor's fields in test ROM 44.
- **V [M2REL] the checks:** `make test` 206 tests OK (16 skipped); `tools/ramlint.py --m6 --m7` 0 new overlaps (RBV 0
  and 1).

**Inferences (I):**
- **I [M2REL]** before m2mk an untagged build took opl_tick's test path (V9_TESTID was set by hand, 46), so the sound
  bank's stop showed only once FAR6 assembled (the assembly ends at the first bank that fails). The release's cheat
  build stopped at FAR6 too before this step (lab_keys in, isr's block out: robo_sprites 25 bytes lower); not built on
  the old tree.
- **I [M2REL]** the release's opl_tick is the test ROMs' (FAR16 mapped for x_pw_tick every tick, as in every test ROM
  since 38, MN1, on the testers' real OPL4s too), not the pw_wt test before the far call that it would have had; the
  release's other own paths are those the test-only code's absence leaves (s_v9k's text, x_pw_det's `ld a,c` and `ret`,
  x_ok_load's end into okl_wr).

**Not done:** the sound (not listened to or measured); the release past map 1's street (ED-209's fight, the round's
change, maps 2-7, the name entry); real hardware.

## M2DTH (2026-12-17): test ROM 47's four faults at round 2's opening and at RoboCop's deaths; no test ROM

Branch m2dth from main's 98d59ef. The four faults the user found in test ROM 47 (b5da5c74): (1) round 2's opening on
brown, (2) the same brown while the window closes and opens at every death on map 2 (the user's order: the closing and
the opening always on black, as in the arcade; so map 2's end closing too), (3) garbage in the van's fight when RoboCop
dies, (4) one frame of garbage at every death, on any map. The code: msx/v9k/v9text.asm (FAR34, map 2), msx/v9k/v9boot.asm
(FAR30: vcl_fw, map 1), msx/v9k/v9ram.inc (constants) and msx/v9k/v9van.asm (checks). Courses: tools/v9k/m2dth/dth_lane.tcl
on fresh FS-A1GT and FS-A1ST with the gfx9000 and the MoonSound (m2v46's harness, random power-on RAM): DGO, DGS by play;
DVN, DVNS a death in the van's fight with the van on; DVAN, DVANS a death 250 ticks into the van's phase; DST, DSTS a street
death from D4's start; DM1, DM1S and DM1T44-53 map 1's deaths at other phases; every frame of each event dumped (1/61 s
apart) and compared by tools/v9k/m2dth/dthdiff.py, the switches timed against the V9990's VI by tools/v9k/m2dth/dth_probe.tcl
(dthsw.py, dthrows.py, dthnames.py). The base: test ROM 44's D4 twin from 98d59ef on the same courses (b7, b9). Report and
sheets: build/archive/m2dth/m2dth.md.

**Verified (V):**
- **V [M2DTH] faults 1 and 2's cause:** the shutters drew their cover in pen 5 (M2_PEN 05555h) and gave the display-off
  frames the backdrop R#15 5 (M2_BLK); entry 5 is the street's dark brown (3, 2, 0) (rendered (25, 16, 0)) and the arena's
  (9, 7, 4). The base: READY? at round 2's start on brown (0.996 of the frame, the text the rest), a street death's closing
  and opening to brown, its display-off frames all brown (1.000).
- **V [M2DTH] faults 1 and 2 fixed:** M2_BLK 0 (entry 0, black in all of map 2's scenes); the cover in pen 10 in the van's
  arena (scn_ptr on Way A's record: its entry 10 is (0, 0, 0) in every band) and pen 5 elsewhere (m2_pen); that pen's
  entry black in SWRAM's blank run and in the palette at READY? (m2_open), from the closing's first rows (m2_rows) and at a
  new life's opening (m2_lopen), and put back from scn_ptr's record at the switch to the play (m2_sh0, m2_krst). After:
  READY? on black (black 0.996, brown 0.000) on both machines, by play (DGO, DGS) and from D4's start (DVN, DVNS); every
  death's closing and opening on black (the display-off frames black 1.000; brown at most 0.062, the street's own pixels
  in the play); map 2's end closing after STAGE CLEAR on black (DGS, DST, DSTS, DVN, DVNS, DVAN). The play's frames before
  and after are the base's.
- **V [M2DTH] the price of 1 and 2:** while the window closes and opens, the street's own pen-5 pixels (its darkest brown,
  about 3 % of the play's pixels) show black: the cover's entry is theirs. The arena's pen 10 is black in its bands
  anyway.
- **V [M2DTH] fault 3's causes (the base's VRAM, b0v):** (a) D's names on layer A's rows 28-54 overwrote the van's wheel
  frame 1 (rows 46-56): 153 of its names gone after the closing; (b) D was composed from the camera's scroll (camxw,
  camyw) and skipped every name from 2048, so the van (layer A's names from 7360, at nxreg/nyreg) was not in D: in the
  closing's first frame only its wheels' row was left, then nothing; (c) the new life's ovf_round restarted Way A (vh0:
  VV_PH, VV_DH, VV_DS when scn_cur is 0FFh) with scn_ptr on the street's record: after the opening the van was gone, came
  in again from the right about 5.5 s after the opening's end, and its hit flash showed it all green (161.6-162.4 s).
- **V [M2DTH] fault 3 fixed:** D composed from the van's view (nxreg, nyreg; m2_rap's and m2_dclv's rows from M2_NYREG),
  only D's own names (2048 to 2911) skipped; the van's frame 1 rows written again from its grid (V9VN_AT, bank V9VN_BANK)
  when m2_dclv zeroes them (m2_vrow) and before C's compose at a new life's opening (m2_vgrs); Way A's state (VV_PH, VV_K,
  VV_R0, VV_NC, VV_DH, VV_DS) kept at the closing (m2_vkeep: Way A's record +22 to +28, marker +29) and put back after
  ovf_round's restart (m2_rnd), scn_ptr on Way A's record (scn_pend). After (DVN on the GT, DVNS on the ST): the van stays
  in its place through the closing (in D), the display-off frames, the opening and the play after it (40 pictures to
  +12 s); no green van. Map 2's end closing shows the van with its holes until the cover takes it (M2FIX's suspect 3 gone).
- **V [M2DTH] fault 4's causes:** map 2: the closing's first frame named D's rows after the masked cells' table, from
  6.40-7.32 ms after the VI (display lines 50-65) in every closing measured (base: DGO 151.35 and 159.83 s, DVN 152.05 and
  185.83 s), so the top 50-65 lines showed layer A's own rows for that frame; the opening's end zeroed D's rows after the
  picture's table (2.3 ms, interrupts off) and the interrupts (base DGO 162.196 s: from 5.05 ms, rows 36-45 late, a band
  of D at the view's top). Map 1: vcl2's vo_frame returned at once on a stale vo_t (stale at every closing measured), so
  layer A's switch (R#17-R#20 at once, R#18 at the next frame's start) came where vcl2 arrived: base DM1T46, DM1T51,
  DM1T53 at display lines 135, 62 and 12 (in the blank in DM1 and DM1S; DM1T44 and DM1T49 come to vcl_fw in the blank).
- **V [M2DTH] fault 4 fixed:** map 2: m2_dshow switches (m2_rad) and names D (m2_dnmk) at the VI, its first 6 rows with
  the interrupts still off (to about 2.1 ms, in the blank), then the masked cells' table with them on; m2_sh0 switches
  (m2_rap) and zeroes D's rows in the view's order at once, the first 7 with the interrupts off (to 2.41 ms, as the
  table's upload was), then the picture's table with the interrupts on (vo_msat's way; at the opening's end the masked
  cells are whole copies: the same sprites). Map 1: vcl_fw before vcl2's switch: vo_t stale and the beam in the display:
  vo_t taken, so vo_frame waits for the next VI; in the blank or vo_t fresh, as before. After: all 15 closings measured
  (GT and ST, the street, the arena, map 2's end) switch 0.057-0.066 ms after the VI and name all 27 rows before the beam
  reaches them; 15 of 16 opening ends zero every shown row before the beam; map 1's DM1T46, DM1T51, DM1T53 switch at the
  next VI (+0.052-0.058 ms), DM1 and DM1S as before (in the blank, 19 us later: vcl_fw's instructions). Map 1's opening
  ends switch back (vo_shs) at VI+0.05 ms in every death measured, base and after; v9b_lopen's vo_ra0 runs with the display
  still off (DM1T53 after: display line 19, R#8 02h): not shown.
- **V [M2DTH] what is left of fault 4:** DGO's third opening end (162.191 s, the GT, the moment of the base's worst): 4.45
  ms of interrupts right after the 7 rows (the V9958's refill and the V9990's blank run, from 2.41 ms), so rows 43-45
  (display lines 56-72) are partly late: 7, 4 and 1 lines show D's rows for that frame (the base there: 80 lines and more).
- **V [M2DTH] map 1's frames:** where vcl_fw waits (DM1T46, DM1T51, DM1T53), the death's closing starts one frame later and
  the rest follows one frame later (the new life's switch 49.764 against 49.748 s); the tick records (k4f_log's R lines)
  are the base's, one frame later, until the course's keys (by time) fall on other ticks. DM1 and DM1S, each pair run
  first in a fresh session (the base's b7 against b10): all 650 dumps of each (both deaths, 480 and 170) have the base's
  VRAM, registers and palette; only the band records' times differ, by about 1 us, in 7 (GT) and 3 (ST) dumps at the
  closings' start.
- **V [M2DTH] checks:** `make rom TAG=44` 17b2273474cbceed87b55f0ac75474f2d5ae700db2de7e975ceec50c0d7e37ed (its D4 twin
  1af8bdf3438a41d8d14f8b1d9ad65f370547976be42804edc9a4061f70a4b041); `make test` passes (206 tests, 16 skipped);
  `tools/ramlint.py --m6 --m7`: 0 new overlaps (204 and 206 known); zcost against zc_new27/game_v9k_test44: banks 56
  (FAR30) and 60 (FAR34), map 1's code 33 bytes, all fault 4's: vcl2+18h (the call's operand, AA86h -> BF63h: vo_frame ->
  vcl_fw) and vcl_fw's 31 bytes at BF63h (FAR30's zero padding). Map 1's by-tick checks (W/nb1_runs/lane_m1.tcl on this
  build's prefix, cmp_nb1.sh) give main's results: TLC 1453 ticks and 3041 frames equal, TLE's play 1 equal on its 2747
  ticks, KRGF's k4f_log equal for 3340 lines, I and IS 0 logs differ.
- **V [M2DTH] tools:** in a session that ran map 2's pilot courses first (m2c), map 1's next courses were not the base's
  runs: b6's DM1 lost the palette writes' records (.v9pw "w" lines) in its first series, so dthdiff renders those frames in
  the bands' wrong colours (b3 the same; its dumps are the base's), and b6's DM1S differs from the base in VRAM in all 480
  dumps of its first series. Run first in a fresh session (b10), both are the base's (above). Compare map 1's runs only
  from courses run first in their session.
- **V [M2DTH]** the blink after each new life (RoboCop gone one frame in three for about 4 s: DVAN 99.8-103.6 s, DGO
  164.8-165.9 s) is the game's: the base's at the same times and sizes (DGO dth2).

**Inferred (I):**
- **I [M2DTH]** what is left of fault 4 comes when the V9958's refill runs long (3.5 ms against 0.4-0.9 ms) in the switch's
  frame; on real machines the V9958's phase against the V9990's differs, so any opening's end may meet it. A way out: the
  last D frame zeroes the rows the play's view shows first once the beam has passed them in D's view (rows 36-44 are shown
  from line 64 there), so none is left to race; it needs the beam's line (a V9990 line interrupt). Not done. More rows with
  the interrupts off is no way out: the blank's run (V9_IL_BLK, frame line 15) waits for the EI and swaps only in VR, so
  an EI after about 3 ms would leave the top band in the last band's colours for that frame.
- **I [M2DTH]** map 1's end closing (vcl_m 0, after ED-209) also switches mid-display (DGO 138.223 s, 13.33 ms, display line
  159; the base the same): not a death, left as it is (map 1 closed). vcl_fw without its vcl_m test would cover it (one
  frame later at map 1's end).

**Not done:** MAME (the arcade's closing and opening on black is the user's report); the sound; real hardware.

## M2DTH2 (2026-12-17): the shutters' black over the street's darkest brown, and the last late rows at an opening's end; no test ROM

Branch m2dth2 from main's 52fdc13 (`make rom TAG=44` 17b2273474cbceed87b55f0ac75474f2d5ae700db2de7e975ceec50c0d7e37ed, its
D4 twin 1af8bdf3438a41d8d14f8b1d9ad65f370547976be42804edc9a4061f70a4b041: the base). Two items M2DTH left: (b) the street's
darkest brown (pen 5, (3, 2, 0)) shows black while the window moves (READY? at round 2's start, a street death's closing,
display-off frames and opening), because the cover is pen 5 and its entry is black then; (a) fault 4's last case, rows of
D still on the play's view at an opening's end. The user's words that still hold: "o fechamento e abertura da janela
sempre deve ter o fundo preto como no arcade"; zero glitches. The code: msx/v9k/v9text.asm (FAR34, map 2 only). Courses:
M2DTH's tools/v9k/m2dth/dth_lane.tcl (DGO and DGS by play; DST, DSTS a street death from D4's start; DVN, DVNS a death in
the van's fight with the van on; DVAN, DVANS a death 250 ticks into the van's phase), fresh FS-A1GT and FS-A1ST with the
gfx9000 and the MoonSound, random power-on RAM, every frame of each event dumped; the base's lane b0, the final build's
a4 (m2dth2_runs; a1-a3 the tries). Report and sheets: build/archive/m2dth2/m2dth2.md.

**Verified (V):**
- **V [M2DTH2] (b), the price measured (b0):** DGO's second street death (159.82-163.26 s, dthdiff.py --brown): pen 5's
  colour is 3.2 % of the picture before the closing and 3.3 % after the opening, 0.0 % from the closing's first frame to
  the switch back. Counted from the views' names (tools/v9k/m2dth2/dthpens.py, one frame of each shutter: the 60th of
  each death's series, the 100th of round 2's opening): at the display-off frames of DGO's second and third deaths the
  scene has 1,859 and 1,147 pen-5 pixels (3.4 and 2.1 % of the picture), all layer B's (layer A empty there); round 2's
  opening, mid-shutter, 549 of layer B's beside the cover's 7,680. In the van's arena (DVAN) the cover is pen 10 (black
  in scene 4's bands): pen 5 (6.0 %) keeps its colour there.
- **V [M2DTH2] (b), no room in the palette:** at those six frames the sprites shown use banks 1, 2 and 3, and bank 0 too
  at four (3 sprites at DGO's first death, DST's death and round 2's opening; 15 in the arena), so no bank is free to
  give layer A (R#13 bits 1-0) and the cover. Bank 0's pens that neither layer shows in the
  play's band (lines 32-182): DGO's first death 8 only, its second and third none (all 15 are layer B's), DST's death 2, 3,
  8, 10, 13, 15, round 2's opening 2, 8, 10, 13, the arena 3, 9, 11-15. Entries 2, 8 and 10 are swapped in the top band
  (8 is its black). So no pen of bank 0 is free at every street shutter: a cover entry of its own would change scene
  pixels at some death.
- **V [M2DTH2] (b): not changed** (no code). After: the same frames' brown and black shares as the base's, frame for frame.
- **V [M2DTH2] (a), the base (b0; tools/v9k/m2dth2/dthchase.py: every D row against the beam in both views, the fine
  scroll counted, a row's writes done when the next row starts):** 16 opening ends, the switch 0.054-0.065 ms after the
  VI; two with D's rows on the play's view: DGO 162.191 s (the GT, R0 36 fine 4: rows 43-46, 8, 8, 5 and 2 lines, after
  m2_dclv's 7 rows with the interrupts off the pending interrupts ran for 4.45 ms) and DVNS 154.564 s (the ST, the van's
  fight, R0 32 fine 7: row 54, 4 lines; the van's rows take 0.65 ms, and 3.8 ms of interrupts). The other 14 had 0.47-2.58
  ms to spare. M2DTH's dthrows.py counted DVNS's as none: it takes row k of the run from line 8k, without the fine scroll
  (the rows start 4-7 lines higher).
- **V [M2DTH2] (a) fixed:** m2_chase runs in D's last frame (vo_phase's last vo_frame returns at its VI with no rows
  copied in it: D whole on screen, the base's own wait for the switch) and zeroes the D rows the play's view shows first,
  max(28, R0) to min(46, R0 + 27), each once D's view has shown its last line: from the picture's start (the turbo R's
  timer E6h-E7h, 3.911 us a count, read right after P#5's VR is seen to fall), row 28 + k from 24 + 8k lines (16 lines to
  spare), and no row started past 212 lines less 0.85 ms from the last timer read before a VR still 1, so none runs into
  the next VI. m2_chv stamps the VI (the timer, then VR) before a new life's cells leave the cache (vo_inval, 2.2-3.4 ms
  at the deaths): when that ends past VR's fall, the end comes from the stamp (3.2 ms sooner, fewer rows). VR 0 at the
  stamp, or no fall within 3.9 ms: no chase (the base's way). m2_dclv skips the rows done and keeps its first 7 with the
  interrupts off only when the chase did fewer than 10. After (a4, the same 16 opening ends): none ahead of the beam
  (1.08 ms or more past each row's last line), none late (3.10 ms or more to spare), every row 28-54 zeroed once, the switch
  0.054-0.067 ms after the VI (the base's). The chase did 11 rows on the streets (R0 36), 15 in the van's view (R0 32), 8
  and 12 where vo_inval ended past VR's fall (DGO 162.191 s: then 4.8 ms of interrupts after m2_dclv's 7 rows, rows 52-54
  with 3.1 ms to spare; DVN and DVNS 154.564 s: 4.0 and 3.2 ms).
- **V [M2DTH2] (a), more phases (a5, the final build):** 8 more courses, the street's death after 300, 375, 525 and 600
  ticks on the GT and 300 and 525 on the ST, and the van's fight's death 90 (GT) and 150 (ST) ticks in: their 8 death
  openings (and 8 more D4-start openings, the DST/DSTS phase) with none ahead, none late, the switch 0.058-0.065 ms after
  the VI. Three (525 and 600 on the GT, 525 on the ST, 69.27-69.29 s) show the street at R0 50 (nyreg 404): no chase
  there (R0 past 46), m2_dclv's rows with the interrupts off are the view's D rows 50-54 first, 2.51 ms to spare. The
  views seen on map 2's opening ends: nyreg 292 (R0 36), 263 (R0 32, the van) and 404 (R0 50), no other.
- **V [M2DTH2] the tries:** a1, the chase in one more frame: none ahead or late, but the switch 0.75-3.14 ms after the VI
  and the events a frame later; a2, from the VI's stamp with its end 14.5 ms past it: none ahead or late, but where
  vo_inval started it 2.2-3.4 ms late it ran into the next VI (with the V9958's interrupt there) and the switch came
  0.73-2.95 ms after the VI (DVNS 154.567 s: 0.23 ms before the picture); a3, from VR's fall with its end 11.2 ms: the
  switch at the base's time, DGO 162.191 s with 1.67 ms to spare; a4 (the end 12.65 ms): above.
- **V [M2DTH2] the pictures, base (b0) against after (a4):** every dump of the 8 courses on its true raster, the switch
  frames as the beam shows them (tools/v9k/m2dth2/dthcmp.py): 8,363 pairs, 7,886 equal (DGO, DGS, DST, DSTS, DVAN and
  DVANS all, READY? and every death's closing, display-off frames and opening included). The 477 others are DVN's and
  DVNS's after the van fight's opening end (from 0.45-0.47 s past the switch): the play there runs one frame sooner than
  the base's (of the dth1 series' frames past the switch, DVN's 310: 168 equal, 109 equal to the base's next one, 33 at
  another moment of the van and the shots; DVNS's 308: 162, 118 and 28); DVNS's STAGE CLEAR (m2_eclose) 32.8 ms sooner, DVN's at the
  base's time. There m2_dclv's last row came 14.4 ms after the VI in the base, 10.9 ms after it in a4. dthdiff.py's SPIKE
  flags only the switch frames' dumps in a4 (DVN 2458, DVNS 6222): taken at the VI before the switch, they show D's view
  with the chased rows zeroed, which the display never shows (the switch comes 0.06 ms later, in the blank).
- **V [M2DTH2] checks:** `make rom TAG=44` f5ec5cd6cde2707d1c1bfe9958a4f79c4a176a3e7eb1338067607e5f58e97b8b (its D4 twin
  2122815e98e013ce132cdc294e4e68458caa527f4dd19c04499245851f824b86); `make test` passes (206 tests, 16 skipped);
  `tools/ramlint.py --m6 --m7`: 0 new overlaps (204 and 206 known); zcost against zc_new29/game_v9k_test44 (main's
  17b22734): bank 60 (FAR34) only, map 1's code 0 bytes. Map 1's by-tick checks (W/nb1_runs/lane_m1.tcl on this build's
  prefix, run first in a fresh session; cmp_nb1.sh) give main's results: TLC 1453 ticks and 3041 frames equal, TLE's play
  1 equal on its 2747 ticks, KRGF's k4f_log equal for 3340 lines, I and IS 0 logs differ.
- **V [M2DTH2] tools:** tools/v9k/m2dth/dth_probe.tcl also logs m2_drzd and m2_chase (m2_rap and m2_chase with nyreg);
  tools/v9k/m2dth2/dthchase.py (the rows against the beam), dthcmp.py (two runs frame against frame), dthshown.py (a
  switch frame as the beam shows it, base and after), dthpens.py (each layer's pens, the sprites' banks), dwait.sh.

**Inferred (I):**
- **I [M2DTH2] (b), the way that keeps every pixel:** the backdrop. Under the cover both layers transparent, so R#15's
  entry 0 (black on map 2) shows: D's cover in pen 0, and layer B frozen too into a copy of its own (E: its names in layer
  B rows the play's view does not show, saved and put back; its scroll switched with A's), its cover in pen 0. Its costs:
  E's patterns in VRAM (27 rows of 32 names, 27 KB; layer B's patterns use rows 0-28 and 32-60 of 240 on map 2: room
  likely, not checked), the closing's copy of B and the opening's compose and row copies for B (a FAR34 twin of FAR30's
  vo_phase: the shutters' VRAM work about doubled each frame), and the sprites: one set behind layer A (SAT bit 5) would
  show on the backdrop under a transparent cover (how the shutters treat the sprites now: not checked). A step of its own.
- **I [M2DTH2] (a), what is left:** the switch stays exposed, as the base's, to a run of interrupts across the VI; the chase
  adds at most a row's rest to it (0.65 ms with the van's rows). Rows go late again only with a run of interrupts over
  about 7 ms right after m2_dclv's rows (4.8 ms the longest seen). A view with R0 44-46 (not seen) would chase only 1-3
  rows and leave row 54 to the interrupts after m2_dclv's 7 rows: with a 4.8 ms run, at most a few lines late (the base
  worse there); M2_CHK 21 (row 49, still before the end) would cover it, not built. On a real V9990, VR falls at the
  picture's start (the datasheet: the borders are in VR); were it the top border's start, 14 lines sooner, the 16 lines to
  spare would cover it.
- **I [M2DTH2]** the van fight's play one frame sooner after its opening end: the base's first play frame there came one
  VI later, its work after m2_dclv (14.4 ms) passing the next VI (that work not timed).

**Not done:** (b)'s way; MAME (the arcade's closing and opening on black is the user's report); real hardware.

## M1END (2026-12-17): map 1's end closing switches in the V9990's blank (the user's order); no test ROM

Branch m1end from main's 84eac96 (clone ~/msxports-work/v9k/m1end; the main thread; runs in ~/msxports-work/v9k/m1end_runs).
The user, 2026-12-17 ("Sim corrija"), on m2dth's finding I [M2DTH]: map 1's end closing (after ED-209, vcl_m 0) switched
layer A to D in the middle of the picture (m2dth's DGO 138.223 s, display line 159), the one-frame glitch m2dth fixed at
the deaths; that part of map 1 (from ED-209's death on) may change. The code: msx/v9k/v9boot.asm vcl_fw without its vcl_m
test (FAR30: 7 bytes less; the rest of vcl_fw moved up into its own padding before M2X_AT, which does not move).

**Verified (V):**
- **V [M1END] fixed:** DGO (FS-A1GT) and DGS (FS-A1ST), by play, with m2dth's probe (tools/v9k/m1end/m1end_dth.tcl, the D4
  twin): vcl_fw is entered at 138.2232 s (display line 159) and 138.2223 s (display line 144), with the beam in the
  display, and vo_ra0 (the switch) comes at the next VI, +0.056 ms and +0.057 ms (the blank), on both machines; the
  closing's rows (vcl4) follow from 138.2325 s. m2dth's DGO on the same code with vcl_m's test: vo_ra0 at 138.223 s,
  display line 159.
- **V [M1END] checks:** `make rom TAG=44` f5acc67eea69f2676a529ebeb0091eefb460ab6b2ba12ed2cc7da7b6e5bcf1e4 (its D4 twin
  1497de1b525447984feab19961f58c2918f69f56616476a4ca7ca65d74b9a30d); `make test` 206 tests (16 skipped); ramlint `--m6
  --m7` 0 new overlaps; zcost against zc_new29: FAR30 only, vcl_fw's 26 bytes (BF64h-BF81h). Map 1's by-tick checks
  (nb1's lane on this build, run first in a fresh session; W/m1end_runs/cmp_m1.sh): the comparison's whole output equals
  main's (nb1's run, cmp_nb1.sh) line for line: TLC 1453 ticks and 3041 frames equal, TLE's play 1 equal on its 2747
  ticks, KRGF's k4f_log equal for 3340 lines, I and IS 0 logs differ.

**Inferred (I):**
- **I [M1END]** where vcl_fw waits (the beam in the display and vo_t stale), map 1's end closing and all that follows (the
  passage into round 2) come one V9990 frame (16.69 ms) later; with vo_t fresh or the V9990 in its blank, as before.
  KRGF and TLE log the same ticks as main: their end closings did not take the wait, or it falls past their compared lines.

**Not done:** the sound; MAME; real hardware.

## M2S16 (2026-12-17): map 2's lines over 16, the second try: the van's fight (not fixed), the solids by the props rule (c), the bike's full queue; no test ROM

Branch m2s16 from main's 14203d0 (clone W/m2s16, runs W/m2s16_runs; W = ~/msxports-work/v9k). The brief:
build/archive/m2s16/BRIEF_m2s16.md; the report: build/archive/m2s16/m2s16.md. The product ROM (`make rom TAG=44`)
415a7e7025baf5aba0fbee11256a3a0cde9648e2e9942b4ca3eb6ea10ca9abe7, its D4 twin
85a2e4d448d4854906a89709361e2617bc0ddd0b9e03dc766fbfdec116e6dc2d; main's 2e3f022d.

**Verified (V):**
- **V [M2S16] main's lines over 16** (run b0, main's ROM, a fresh session; tools/v9k/m2s16/lane_s16.tcl: KRGF first, then
  CLR, CLS, CLK, QUI, QUS; tools/v9k/m2tg/m2tg_over.py, tools/v9k/m2tg2/m2tg2_17.py): CLR 2 (3485, 3584), CLS 2 (3584,
  3651), CLK 2 (1980, 2045), QUI 0, QUS 0, KRGF 0 (10,048 pictures: m2tg2's eight solid pictures [M2TG2] do not come on
  main's timing). Each 17th entry is a van rider's (VR_BLK) or a passenger's (XS_B2), lines 145-151 and 156.
- **V [M2S16] the solids by the props rule (c)** (msx/v9k/v9gate.asm s16_sol, FAR24 BE00h, called by FAR33's ds_sol after
  each solid and the flying drum, ds16; its state S16_T, map 2's page 0 RAM 0EC4h-0EEBh in scn_tab's room): a solid
  whose entries would put a window line over 16 is taken out of the table whole (its entries, their LINECNT counts, its
  object marks) and comes back once its lines have had room S16_HOLD (12, map 1's HY_HOLD) pictures in a row. On the
  final build (run b4): no solid's entry left out on any course; one solid taken out, on QUI (FS-A1GT): the crate at
  C9F0h (map 2's object 9), pictures 514-525 (ticks 717-745), back in picture 526 (tick 747), once out, once back
  (tools/v9k/m2s16/s16_probe.tcl). QUS (FS-A1ST): none.
- **V [M2S16] rule (b) does not apply to it:** the crate's three colours (bank 3, pens 1, 5, 13: RGB (18,17,11),
  (11,11,4), (7,7,0) of 31) are in none of map 2's four scenes' layer-A banks (build/v9k/d2s_runs/bank0.npz banks_c;
  tools/v9k/m2s16/s16_colours.py on the dump of tick 715).
- **V [M2S16] the pictures** (tools/v9k/m2pf3/lane_pic.tcl, m2k_caps.py --raster --mamepx; FS-A1GT QUI): the final
  build's ticks 713-750 (8 pictures) and main's 714-750 (8): character, HUD and band pixels differing 0. The crate is
  missing from 717 to 745 (a walker passes where it stood) and back at 747; sheets in build/archive/m2s16/sheets.
- **V [M2S16] the bike's full queue dropped every walker waiting:** the bike's record (type $05) read with the street's
  queue full went to msx/bike.asm x_sq_head (msx/enemies.asm sq_bike, v9g_bike's NC), which leaves the bike alone in
  the queue. A watchpoint on the queue's count (tools/v9k/m2s16/s16_wq.tcl; CLR on item 2's first build, run w1): 8 -> 1
  at tick 1177, PC x_sq_head; records 41, 45, 46, 50, 51, 55, 57 and 58 never came on CLR, CLS and CLK there. Main's QUI
  and QUS (run b0): the queue full from tick 911, the bike (record 67) at 951; the eight never made, 46, 50, 51, 55, 57,
  58, 61 and 62, are the eight queued then: dropped, not still waiting at the course's end as [M2TG2] read them.
- **V [M2S16] the bike's fix** (FAR24 g_bkf at BF00h, through msx/ram2.asm x_sqh2, RAM3's sq_head entry): on a gated map
  with a place apart (sp_ap, K4k's), the queue's newest walker waits apart and the bike goes at the queue's head with the
  others behind it (v9g_bike); otherwise x_sq_head's rule. The fix alone on main (run bK, ROM bbb5774b): CLR, CLS and CLK
  equal main's tick by tick to their ends (4,065, 4,065 and 2,427 ticks), KRGF 0 over 16 in 10,048 pictures as main;
  QUI and QUS differ from tick 953 on, records 46, 50, 51, 55 and 57 come, 58 and 61-63 wait to the course's end (no
  drop), and 2 pictures go over 16 (969, 1006: a crowd walker's 17th entry, XS_B2 C7DB, with XS_B2 8-10 and the street
  slots 4-5 on the line). On the final build (b4): at CLR's 1177 record 58 waits apart, the bike is made at 1178, 58
  rejoins at 1179; none never made on CLR, CLS and CLK; QUI and QUS 0 over 16.
- **V [M2S16] item 1's variant G2_PS 1** (the passengers, records 70-77, through the gate as every head, from their place
  by g2_psy, never dropped; run b3): 0 over 16 on every course, but no passenger came on CLR, CLS and CLK, so the van's
  end, which waits for the eighth, never came: the round was not cleared. The gate's parts (tools/v9k/m2tg/g2_probe.tcl,
  run g3, from tick 3530): record 70's head (type $01, y 736) reserved lines 61-188 (type $01's class, up to 7 a line),
  over the last picture's 9 at line 156, RoboCop's +1, his shots' +4 and the van's room +5: 26 at line 156 against 16.
  Kept off (G2_PS 0, no bytes).
- **V [M2S16] the final build against main** (b4 against b0): item 2's time moves every map 2 course from tick 84 (the
  camera 2 px behind: a picture closes later); the holds and the records' times differ from there. Over 16: CLR 2 (3672,
  3676, a rider's), CLS 0, CLK 4 (1904 a rider's; 1970 and 1972 the second rider's, D26Dh, and a passenger's; 2035 a
  rider's), QUI 0, QUS 0, KRGF 0 (9,900 pictures); none never made on CLR, CLS and CLK; QUI and QUS 57, 58 and 61-63
  queued at the course's end (no drop), 68 and 69 with the van in D1. Events: CLS T 1202, D 3434, S 3444, C 3788 (main's); CLR D 3412, S 3433, C 3777;
  CLK D 1736, S 1830, C 2173.
- **V [M2S16] checks:** `make rom TAG=44` 415a7e70 and its D4 twin 85a2e4d4; `make test` 206 tests (16 skipped) OK; ramlint
  `--m6 --m7` 0 new overlaps; zcost against zc_new31: banks 26 (RAM2), 50 (FAR24) and 59 (FAR33) differ, FAR30 and FAR31
  0 bytes, FAR33 2,650 bytes all of class m2k3, "map 1 code differs at 0 bytes". Map 1's by-tick checks
  (tools/v9k/m2s16/lane_m1.tcl, the first batch of a fresh session; W/nb1_runs/cmp_nb1.sh): the output equals main's
  (W/m1end_runs/cmp_nb1_main.txt) but in map 2's parts (TLE's play 2, KRGF's lines after 3340): TLC 1453 ticks and 3041
  frames equal, TLE's play 1 equal on its 2747 ticks, KRGF's k4f_log equal for 3340 lines, I and IS 0 logs differ.
  Coverage in those five courses: g_bkf 0; ds16 and s16_sol from map 2's first pictures only (KRGF 142.0101 s, TLE
  146.4010 s; fl_pic's first 141.8721 and 146.2630 s), 0 in TLC, I and IS.

**Inferred (I):**
- **I [M2S16] the van's fight** (item 1, not fixed): on lines 145-151 and 156 RoboCop and his shots take 7-8 entries, the
  riders 2, the passengers 2-5, the street and field slots 2-4, bullets 1-3; the riders and passengers come after them in
  the table, so they lose the 17th. A passenger can be held only with the van's room counted once (the last picture's
  count holds the riders already), the passenger's own lines instead of type $01's class, and a bounded wait, so that the
  van's end cannot stall. Not built.
- **I [M2S16]** the crate's absence is seen: 12 pictures, about 0.9 s.
- **I [M2S16]** map 1's street queue is never full when its bike comes in normal play (g_bkf 0 in the five courses).

**Not done:** item 1; the sound; MAME; real hardware.

**At the merge (the main thread, 2026-12-17):**
- **V [M2S16-M]** g_bkf (msx/v9k/v9gate.asm) starts with `ld a,(st_map) / dec a / jr z,gbk_old`: on map 1 the bike's
  record with the street's queue full keeps x_sq_head's rule (gbk_old, its copy), as test ROM 44 has it. Map 1 is closed
  and changes only from ED-209's death on (the user, 2026-12-12), and m2s16's I above was not proven for every course.
  The 7-byte room was not in RAM3 (msx/ram2.asm's x_sqh2: ds -6), so the test is in FAR24. ROM (`make rom TAG=44`)
  fcd93b59 (m2s16's 415a7e70 + the test).
- **V [M2S16-M]** m2s16's six map 2 courses on fcd93b59 (W/m2s16_runs/mf, tools/v9k/m2s16/lane_s16.tcl, one fresh session,
  KRGF first): every log equal to b4's (415a7e70) but two lines, CLS's k4f_log sample at 83.00 s (SP CFC9 against CFCB)
  and QUI's hold at 75.590 s (75.589).

## M2VAN (2026-12-17): map 2's van fight within 16 a line: the passengers wait for room on their own lines; no test ROM

Branch m2van from main's efeec41 (clone W/m2van, runs W/m2van_runs; W = ~/msxports-work/v9k). The brief:
build/archive/m2van/BRIEF_m2van.md; the report: build/archive/m2van/m2van.md. The product ROM (`make rom TAG=44`)
0a13fd4a8d2795ca16cf11a8f88ec17fe2427cf3e033c8e5aece72b6b4c6eb93, its D4 twin
34db0a9af62bbc3f2a67b2dc4221e6b82f3abde39fe1a1c43478f943f703d6df; main's fcd93b59.

**Verified (V):**
- **V [M2VAN] main's fault in the true raster** (tools/v9k/m2pf3/lane_pic.tcl on main's ROM, each course a fresh session,
  replaying W/m2s16_runs/mf's courses tick by tick: m2c_log's T lines equal; tools/v9k/m2van/m2van_lines16.py, the
  table order of tools/v9990screen.py's renderSprites rule, and m2van_lostpix.py, the picture rendered again with no line
  limit): CLR 3672, 17 entries on lines 145-151, entry 77 lost there; 3676, entry 79 lost on 145-151, 18 pixels missing
  (x 224-228, y 145-150, beside the passenger at the door). CLK 1904 (17 on 145-151, entry 77), 1970 (18 on 141-151,
  entries 61, 62, 64, 65), 1972 (19 on 145-151, entries 59, 61, 62, 65: 68 pixels missing, x 92-226, y 147-151: a strip
  at the van's front and one of the passenger's), 2035 (18 on line 156, entries 76, 77). The other four of those
  pictures lose entries whose pixels on those lines are clear or under earlier entries: 0 pixels missing.
- **V [M2VAN] whose lines they are** (tools/v9k/m2van/m2van_door.py on main's CLR, CLS and CLK): on the door's fullest
  line (window lines 141-156) RoboCop and his shots take 2-8 entries, the van's group (riders, gunman, smoke) 1-3, the
  field pair ($02) 1-3, the bullets 0-3, the passengers (street and crowd slots) 1-8. Every line over 16 came when a
  passenger came out as RoboCop's volley (+4) crossed those lines.
- **V [M2VAN] the design** (msx/v9k/v9gate.asm G2_PS 2; FAR24 g2_kid B9F1h, gk_p1 BA37h, g2c_pdoor BA9Dh): g2_go sends
  a head of records 70-77 to g2_kid in place of gg_yes (the riders, 68-69, still come at once). One decision a picture
  (g_ref). Its own lines from its door's y (g2_psy: the van's ground + its record's y; g2c_pdoor: 2 sprites a line on
  y-74..y-47, 3 on y-46..y+8, 2 on y+9..y+24, 1 on y+25..y+34, the most of each line over the eight passengers of CLR,
  CLS and CLK on run r0: tools/v9k/m2van/m2van_penv.py), plus the last picture's counts (g_lines: the van's group, the
  bullets and the street as drawn; the van's room M2_VAN is not added, so it counts once), with RoboCop and his shots
  taken out as drawn and put back by their room from his y (g2_shs, g2c_crob, g2c_cs0/cs1 by g2_wp, as for every head).
  It comes when every line stays within 16 (gov0, C = 17 - G2_PSM, G2_PSM 0), else it waits (gg_no). The guard: after
  G2_PSW (200) refused decisions of the head (g_wt, reset when it comes) it comes. The common pass keeps main's bytes, so
  every other head keeps main's times.
- **V [M2VAN] the six courses** (run f, tools/v9k/m2s16/lane_s16.tcl, one fresh session, KRGF first; m2tg_over.py,
  m2tg2_17.py): no picture over 16 on any: KRGF 9,900 pictures, CLR 3,211, CLS 3,195, CLK 1,819, QUI 736, QUS 737. CLR,
  CLS, CLK: no record left out (MAME's 78 of 78 taken or made, the port's 62 made), STAGE CLEAR at ticks 3919, 3915,
  2363 (main's 3777, 3788, 2173). QUI, QUS: 57, 58, 61, 62, 63, 68 and 69 never made, as on main's.
- **V [M2VAN] the logic against main's** (tools/v9k/m2van/m2van_tcmp.py, m2c_log's T lines without the times; W/m2s16_runs/mf):
  QUI and QUS equal on all 1,118 ticks; KRGF's, QUI's and QUS's logs (k4f_log, cr2_log, cr5_ev, m2c_log, k4m_pics)
  byte-equal to main's. CLR equal to tick 3473, CLS to 3517, CLK to 1870: there the first passenger it holds and main
  lets in (CLR's and CLK's record 70; CLS's 70 comes on time, its 71 is held). After that only the passengers' times
  differ, and what follows from them. Records 70-77 after S (the van stopped; MAME's and main's S+40+33n):
  CLR 42, 86, 134, 174, 253, 292, 353, 408; CLS 40, 94, 138, 177, 254, 294, 353, 394; CLK 43, 94, 146, 208, 296, 338,
  396, 456 (tools/v9k/m2van/m2van_ps.py). STAGE CLEAR at S+486, S+471, S+533 (MAME S+358; main S+344, 344, 343).
- **V [M2VAN] the guard is never reached:** the refused decisions of records 70-77: CLR 2, 8, 17, 18, 42, 20, 27, 34;
  CLS 0, 12, 19, 22, 37, 22, 26, 20; CLK 3, 11, 24, 30, 42, 20, 22, 32 (at most 42 of 200).
- **V [M2VAN] the solids keep m2s16's rule:** run f's s16_probe (s16p.txt) equals m2s16's b4.
- **V [M2VAN] the pictures** (true raster: lane_pic.tcl and m2k_caps.py --raster --mamepx through tools/v9k/m2van/caps.sh;
  CLK through tools/v9k/m2van/pic_clk.tcl; each course a fresh session; m2c_log's T lines equal to run f's and to
  main's): m2van's CLR 18 pictures (each passenger's first two pictures, and its pictures at main's 3672 and 3676: 3673,
  3676), CLS 16 (each passenger's first two) and CLK 22 (each passenger's first two, and at main's 1904, 1970, 1972 and
  2035: 1904, 1906, 1971, 1973, 2035, 2037): no line over 16 (at most 14, 15 and 13 a line), 0 pixels missing. Main's
  CLR 18, CLS 16 and CLK 18 (each passenger's first two, and the pictures over 16): the fault above, and on CLS up to
  16 a line, none lost. m2k_caps: character, HUD and band pixels differing 0 on all 108. Sheets in
  build/archive/m2van/sheets.
- **V [M2VAN] the checks:** `make test` 206 tests OK (16 skipped); `python3 -I tools/ramlint.py --m6 --m7` 0 new
  overlaps (RBV 0: 204 known, RBV 1: 206 known); zcost against W/main_logs/zc_new32/game_v9k_test44 (fcd93b59): only
  bank 50 (FAR24) differs, "map 1 code differs at 0 bytes outside sites, map 2's page 0, the set-up's tables and vmap";
  FAR24's 633 bytes differ from B8EAh to BC5Eh: no label below g2_gate (B85Ah) moved, s16_sol (BE00h) and g_bkf (BF00h)
  in place.
- **V [M2VAN] map 1** (tools/v9k/m2van/lane_m1.tcl, the first batch of a fresh session; W/nb1_runs/cmp_nb1.sh;
  W/m2van_runs/cmp_nb1_m2van.txt): its output equals m2s16's (W/m2s16_runs/cmp_nb1_m2s16.txt), so it equals main's
  (W/m1end_runs/cmp_nb1_main.txt) but in map 2's parts, as m2s16's did: TLC 1453 ticks and 3041 frames equal, TLE's play
  1 equal on its 2747 ticks, KRGF's k4f_log equal for 3340 lines, I and IS 0 logs differ. Coverage in those five
  courses: g2_kid, gk_p1, g2_psy and g_bkf 0; ds16 and s16_sol from map 2's first pictures only.
- **V [M2VAN] two designs rejected on their runs:** R0 (RoboCop by room, margin 0, checks added to the common pass; ROM
  17bd31c7, run r0): no line over 16 and the round cleared, but every passenger came by the 200-decision guard, about 250
  ticks apart (CLR's STAGE CLEAR at 5515). D4 (RoboCop as drawn, margin 4; ROM 3d4867f9, run d4): CLS 1 picture over 16
  (3768, a passenger's entry), and on CLR the van never came: the common pass's other timing left a $1D walker in sl_blk
  on the window, and the van's D1 wait (msx/van.asm vt_set, v9g_blog: no cap) held for good.

**Inferred (I):**
- **I [M2VAN]** the passengers come up to 137 (CLR), 123 (CLS) and 185 (CLK) ticks later than the arcade's (about 5-6 s),
  and STAGE CLEAR 113-175 ticks later: the cost of keeping every line within 16 with the room of RoboCop's volley kept.
  Everyone else on the door's lines is on the window already (RoboCop and his shots, the van's group, the field pair,
  the bullets, the earlier passengers), and no other head comes from the van's energy 0 (D1's end rule), so no one else
  can wait in the passengers' place.
- **I [M2VAN]** the guard (200 refused decisions, about 400 ticks) would let a passenger in without room; it is there only
  so that the round always ends.
- **I [M2VAN]** g2c_pdoor is the most of eight passengers on three courses; a pose another play brings beyond it would be
  counted short. Not seen on the six courses.
- **I [M2VAN]** the van's D1 wait without a cap (D4's CLR) is main's too: a play with another timing could meet it. Not
  seen on main's or m2van's courses; outside this item.

**Not done:** a test ROM; the sound; MAME at the same moments (from the van on the courses' times differ from MAME's,
so m2k_caps' MAME panel shows another moment); real hardware.

## M2BRN (2026-12-17): the street's darkest brown under the shutters, as in the arcade: measured, not built; no test ROM

Branch m2brn from main's c3c4dcb (`make rom TAG=44` fcd93b59e372a5adcfee7ee4d7ae0938fc54f8467f0d977c436efb3854ce8983, its
D4 twin e66de19bdf007b67205862962b3e0191075a887189bf1fc0187a035126df3f50: the base). The user's order (2026-12-17, "sim,
comece agora junto com a van", after "O mais fiel é manter o marrom"): M2DTH2's item (b), the street's darkest brown
(pen 5, (3, 2, 0)) black while the window closes and opens on map 2's streets, to be as in the arcade, with the shutters'
frames at main's times and the extra V9990 work inside each frame on the real chip. Courses: M2DTH's dth_lane.tcl on lane
b (W/m2brn_runs), the base only: DST (b0: round 2's opening from D4's start at 44.83 s, map 2's end closing at 181.92 s)
and DGO in a fresh openMSX (b0g: by play, round 2's opening at 146.59 s after map 1's clear, street deaths with their
closings at 151.38 and 159.82 s and openings at 152.66 and 161.19 s), with three more probe sites (::dp_extra): m2ro5
(FAR34's m2_rows loop head, before each closing frame's wait), vop1 (FAR30's vo_phase loop head, before vo_frame) and
m2lo3 (m2_lopen's wait for its $30). MAME 0.289 (robocop, one snapshot a changed frame): round 2's opening (make walk,
MAMEWALK_ROUND 2, MAMEWALK_CHANGES 120) and a street death with a continue (MAMEWALK_PILOT tools/v9k/m2brn/mdeath.lua: right
to tick 120, then his energy 0 until he dies; tools/mamewalk.lua's new MAMEWALK_CONT 900: a coin at frame 900 and the start
60 frames later). Tools: tools/v9k/m2brn/ (brnload.py, brnsheet.py, mshut.py, mdeath.lua). Report and sheets:
build/archive/m2brn/m2brn.md.

**Verified (V):**
- **V [M2BRN] the arcade (MAME, tools/v9k/m2brn/mshut.py):** round 2's opening, frames 304-364: the closed rows exactly
  black (0, 0, 0) in every frame; the darkest brown (34, 17, 1) in the open rows of all 59 frames with open rows, 1.25-2.76
  % of their pixels (2.41 % at f304, 12 rows open); the play after it 1.25 %. The street death's closing (the
  continue's), frames 1028-1088 (61), black 1087-1103, opening 1104-1164: closed rows black, the brown in every frame with
  open rows, 3.79-5.53 % of their pixels at the closing (8.20 % in its last, 2 rows open) and 3.88-5.18 % at the opening
  (the play before 3.77 %). So the arcade's open rows keep the brown and only the closed rows are black. (One life a credit in MAME's set: a death gives CONTINUE?, and the continue shows the closing and the opening.)
- **V [M2BRN] the base's price (dthdiff.py --brown):** pen 5's colour, (25, 16, 0) as rendered, is 0.000 of the picture
  in every shutter frame of DGO's round 2 opening (146.59-147.62 s) and of both deaths' closings and openings
  (151.38-153.70 and 159.82-162.31 s); 1.2-1.3 % of the picture around round 2's start and 2.6-3.1 % around the deaths.
- **V [M2BRN] the shutters' frames are full (tools/v9k/m2brn/brnload.py; each hit's time after the VI before it = that
  frame's work, interrupts included; the frame 16.688 ms, the VIs' median):**
  - closings: DGO's first death 61 frames on time, mean 7.98 ms, max 15.91 ms; its second death 6 frames late (the work
    past the next VI) and 2 caught up (two frames' rows in one VI), its 61 frames over 64 VIs, the on-time frames' max
    16.58 ms; DST's end closing (m2_eclose) 2 late and 3 caught up (one at its entry), max 15.90 ms.
  - openings (FAR30's vo_phase; its two phases' joint is one step of 2 by design): DGO's round 2 opening mean 8.55 ms,
    max 16.39 ms; its first death's mean 8.80, max 14.19 ms; its second death's 9 frames late and 4 caught up (60 frames
    over 65 VIs), on-time max 16.35 ms; DST's round 2 opening (from D4) mean 8.12, max 13.52 ms. The first frame (8 lines)
    12.6-13.9 ms.
  - So in openMSX the base's shutters already reach the frame's end, and in DGO's second death they pass it: 4 frames late
    at the closing's end and 5 at the opening's (not the order; not changed).
- **V [M2BRN] no palette way (four dumps of DGO, 149.79-159.57 s):** the sprites shown use banks 1-3 at every dump and
  bank 0 too at two (at 150.73 s 37 shown: banks 0: 3, 1: 11, 2: 14, 3: 9); layer B's names use all 15 pens of bank 0 at
  every dump, as M2DTH2 found.
- **V [M2BRN] layer B's free VRAM on map 2 (DST's dumps from D4's start):** layer B's pattern lines 0-231 and 256-495 in
  use, 512-1919 power-on bytes (1,408 lines, 5,632 patterns), 1920-2047 the name tables.
- **V [M2BRN] checks:** no product source changed: `make rom TAG=44` fcd93b59 and `make rom TAG=44 D4=1` e66de19b, main's
  own (zcost and map 1's by-tick checks equal by construction).

**Inferred (I):**
- **I [M2BRN] the way that keeps the brown** (M2DTH2's (b), made lazy): D's cover in pen 0 over the black backdrop, and
  layer B's view frozen into tiles of its own in layer B's free lines (29 rows of 33 tiles, the 33rd column's apart), its
  view names re-pointed to them and put back after; each closed line cleared in D and in that copy, each opened line copied
  into both (a FAR34 twin of FAR30's vo_phase and vo_copy); no m2_kblk.
  - Its least cost, with the copy made beforehand, at openMSX's P1 rates (LMMV 25, LMMM 52 clocks of 42.95 MHz a pixel;
    21 register writes at 1.92 us): about 0.24 ms more a closed line (an LMMV 256 x 1 and 8 x 1), 0.9-1.0 ms a closing
    frame; about 0.4 ms more an opened line (LMMM 256 x 1 and 8 x 1), 1.6 ms an opening frame, 3.2 ms in its first.
  - The copy itself: an LMMM 8 x 8 a tile (~0.14 ms), about 4.6 ms a row; as the rows close, one row a frame in the
    closing's first 30 frames; at once, about 135 ms (8 frames), time the closing's start does not have (it would move
    the shutter).
  - Against the base's loads: DGO's first closing's 15.91 ms frame and its round 2 opening's 16.39 ms frame pass the
    16.69 ms frame even at the least cost; the second death's late frames would grow. The way slows the shutters, so it
    is not built (the brief's rule).
- **I [M2BRN]** our datasheet's OCR gives no command speeds; openMSX's rates are per mode (likely measured). A chip
  slower than openMSX would make it worse, so the margin must come from lighter shutter frames first.
- **I [M2BRN] the sprites under a transparent cover:** each closed line clears that line of each listed sprite's masked
  cell (m2_shut), but a sprite with no masked cell found keeps its own cell, shown whole: under pen 0 it would show on
  the black rows (today the opaque cover hides it when it is behind layer A). The way would need a masked cell for every
  shown sprite, or such a sprite hidden on its closed lines.
- **I [M2BRN]** the pieces of a shutter frame's work are not timed apart (per closed line D's LMMV, each listed sprite's
  16 x 1 LMMV and COLQ's walk; the interrupts' sound and the HUD's swaps). To make room for the way: time them, then
  lighten them (a step of its own), then the way (another).

**Not done:** the fix (no ROM change); the base's late shutter frames (DGO's second death, DST's end closing); real
hardware.

## M2VT (2026-12-17): the van's entrance wait never strands round 2: the player ends it; no ROM change, no test ROM

Branch m2vt from main's 07e1309 (clone W/m2vt, runs W/m2vt_runs; W = ~/msxports-work/v9k). The brief:
build/archive/m2vt/BRIEF_m2vt.md; the report: build/archive/m2vt/m2vt.md. No product source changed: `make rom TAG=44`
0a13fd4a8d2795ca16cf11a8f88ec17fe2427cf3e033c8e5aece72b6b4c6eb93 and its D4 twin (`make rom TAG=44 D4=1`)
34db0a9af62bbc3f2a67b2dc4221e6b82f3abde39fe1a1c43478f943f703d6df, main's own. m2van's rejected variant D4 (ROM
3d4867f9, its prefix W/m2van_runs/pD4, copied to W/m2vt_runs/pD4) is another thing than the D4 twin.

**Verified (V):**
- **V [M2VT] the stall reproduces:** course CLR on m2van's variant D4 (tools/v9k/m2vt/lane_vt.tcl, run v1, FS-A1GT, seed
  41) equals m2van's run d4 on all 6,376 ticks (tools/v9k/m2van/m2van_tcmp.py): the van never comes, round 2 never ends;
  TIME 0:00 at tick 5186 (cr5_ev Z) and a life lost at 5203 change nothing.
- **V [M2VT] what holds it** (tools/v9k/m2vt/vt_probe.tcl, breakpoints in the build's own code: FAR24 v9g_blog's entry and
  gbl_y, FAR8 vt_xs2's carry exit at vx2w + 29 and vts_go; runs p1, p2, tick by tick equal to v1 and to m2van's f):
  - D4 CLR: from T + 63 (1265) the street's queue holds 8 records and 3 wait apart; the queue is empty at 1610; from then
    to the end v9g_blog's only holder is gbl_y with IX = E225h, the street slot (sl_blk), record 58. vt_xs2c is never
    reached (vt_set returns while v9g_blog gives CY).
  - main's CLR: the queue is empty at 1613; v9g_blog gives no CY from then; vt_xs2c's holders are C760h (1613-1715) and
    C7B2h (1716-3064), record 58 in map 2's first run of crowd slots (XS_B2); vts_go at 3065 = T + 63 + VAN_BLW: on
    main's CLR and CLS (run f: the van's ED_PH 2 at 3066 on both) the van comes only by vt_xs2c's 1800-tick guard, 1,808
    ticks after MAME's (1257).
- **V [M2VT] the walker:** record 58, the bald thrower $1D v1 (R line at 1049; Q 1059 with 7 ahead; pushed into the street's
  queue again at 1178 on D4, 1179 on main, after the bike's record 67 came with the queue full: m2s16's g_bkf; made at
  1403 on D4, 1391 on main, 201 and 189 ticks after T). He stands at (1385, 735) on D4 (main: (1383, 735)) to the end: x - camera 105, on the
  street's ground, 51 px in front of RoboCop (1334, 736), facing him. msx/thrower.asm as the arcade's obj_1d: th_scr1
  (1, 224) (2, 48) (4, 1), action 4 back to (2, 48): a grenade every 50 ticks for good, no walk off; energy 1 (2 on Hard).
  CLR's pilot (tools/v9k/m2c/m2c_pilot.tcl m2c_fight) never fires before the van has come: it stands at x 1320-1346 facing
  right and keeps RoboCop's energy at its most (541 energy losses after 1403 on D4's CLR, cr5_hits).
- **V [M2VT] the player ends it** (course CLW: CLR's keys to tick 1999, then while ED_PH is 1 the pilot turns to the
  nearest live enemy on the street and fires, as CLK does from the boss point):
  - D4: T lines equal to CLR's to 1999; the pilot fires from 2000; the thrower's death cry ($48) at 2002, his grenades stop;
    his body holds v9g_blog to 2057; then vt_xs2c's C789h, the chainsaw $09 (punched, $3F at 2060 and 2076, dead at
    2076, its body to 2129); the van at 2130 (vts_go, the boss tune, records 68-69); D 2443, S 2497, the passengers
    2542-2817, C 2889, FL_CLEAR 3166; MAME's 78 records of 78 taken or made, none never made (tools/v9k/m2c/m2c_ana.py).
    One picture with 17 on a line (2828, the passengers' fight: variant D4's own fault, for which m2van rejected it).
  - main: T lines equal to main's CLR (m2van's f) to 1999; the thrower's death cry at 2002; his body holds vt_xs2c to
    2057; the van at 2058 (main's CLR: 3065); D 2287, S 2329, C 2802, FL_CLEAR 3079 (main's CLR: 4196); 0 pictures over
    16 (of 2,207); 78 of 78, none never made.
  - Course CLK (the walkers shot from the boss point) on variant D4 (m2van's d4): the van at 1549, FL_CLEAR 2519.
- **V [M2VT] the arcade** (MAME m2n, tools/mamewalk.lua with tools/mamewalk_map2.lua's pilot; timeline.txt): the boss
  point at 1194; the boss sequence $FFB3CD 0 to 1 at 1225, 1 to 2 at 1256, 2 to 4 at 1257 with van_spawn (the van and its
  two riders): no wait for anyone. Alive then: record 61, the chainsaw $09, on the street in view (killed at 1275); record
  57, a street thrower $1D v1 (spawned at 1027 at (1055, 735); grenades from x 1160 at 1113, 1163, 1213, then the same
  50-tick rhythm to the end; never killed nor gone to the round's end; x 1160 is 120 px left of the camera's 1280: out of view); record 60, the ledge's thrower $1D
  v2; the gunmen up high (records 49, 56, 65). The arcade's record 58 was killed in his first tick (1041) by the lua's
  walk fire.
- **V [M2VT] the window's slots on map 2:** v9g_blog's XS_B1 pass reads CC00h, BITREV's page on maps 2-7 (x_game_init
  fills each byte with its bits reversed): its six blocks' type bytes are 80h, 54h, CAh, 3Eh, A5h, 73h, none of $2B, $01,
  $1D, so that pass never holds the van; XS_BB's pass reads map 2's second run of crowd slots. The probe's gbl_y exits on
  map 2 gave only real slots (E225h).
- **V [M2VT] the gate keeps no van room while the van waits:** msx/v9k/v9gate.asm g2k6 adds M2_VAN only at ED_PH 2.
- **V [M2VT] a record back from apart is stamped with the camera of its return** (msx/enemies.asm sq_push, "with the
  camera of the moment"; msx/v9k/v9gate.asm g_join): record 58's stamp is 1178's camera (port 992), not 1049's (832),
  so he came about 160 px inside the view's right edge (x - camera about 111) and his walk ended on his first tick. From the edge he
  would have walked to x - camera 208 and stood there throwing, on the window just the same.
- **V [M2VT] the checks** (the ROM byte-equal to main's): `make test` 206 tests OK (16 skipped); `python3 -I
  tools/ramlint.py --m6 --m7` 0 new overlaps (RBV 0: 204 known, RBV 1: 206 known); zcost against
  W/main_logs/zc_new33/game_v9k_test44: no bank differs, "map 1 code differs at 0 bytes". The six courses and map 1's
  by-tick checks are main's (run f, W/m1end_runs) by the ROM's identity; main's CLR run again here (p1) equals f's on
  all 4,196 ticks.

**Inferred (I):**
- **I [M2VT] the round cannot be stranded by a real play.** What can hold v9g_blog's wait (no cap): a record in the
  street's queue or apart (they come as slots and room free up: no van room is kept then, and a head refused 30 times
  counts only its own pictures), or a walker of types $2B, $01 (not v4), $1D (not v2) with its x in (camera - 16, camera
  + 272], dying ones until their bodies go. $2B and $01 walk away by themselves (the arcade's scripts end in walks at 4
  px a tick; obj_after takes them 128 px past the view's edges) or die of their touch; the thrower $1D v1 never leaves
  (in the arcade either) but stops in the view's middle (49 <= x - camera < 209, msx/thrower.asm th_walk; the crates of
  cr_in are map 1's two stacks, none on map 2's lower street), on the street, and one shot kills him. On map 2 at T no
  walker of another floor was in that x range on any course (the upper street's records are at x 639-1023; the ledge's
  are $1D v2 and $01 v4 and the gunmen up high $02, none of which holds the wait). So every holder walks off, or is in view and can be shot.
- **I [M2VT]** a thrower who stopped in the band before T could drift to x - camera -16..0 as the camera scrolls on, and
  hold the wait from the view's left edge, half shown; RoboCop's shots go past the edges (the arcade's weapon 0 frees them
  32 px past the right edge), so he can still be hit. Not seen on any course.
- **I [M2VT]** which slot a held record lands in decides the bound: the street slot or XS_BB, no cap (D4's CLR); XS_B2,
  VAN_BLW's 1800 ticks (main's CLR and CLS). For a player who shoots, both end at once; the guard is reached only by a
  course that never shoots before the van.

**Not done:** a fix (none needed: the player ends every wait); the courses CLR and CLS changed to shoot before the van
(their reference results would move); a test ROM; real hardware.

## M2SHL (2026-12-17): map 2's shutter frames made lighter: no frame late on any measured shutter, room for the brown's step; no test ROM

Branch m2shl from main's e58d53a (clone W/m2shl, runs W/m2shl_runs; W = ~/msxports-work/v9k). The user's order
(2026-12-17, "Faça"): M2BRN's option 2, its first step: each map 2 shutter frame's work lighter, its pieces timed first.
The brief: build/archive/m2shl/BRIEF_m2shl.md; the report: build/archive/m2shl/m2shl.md, the sheets beside it. Base: main's
`make rom TAG=44` 0a13fd4a8d2795ca16cf11a8f88ec17fe2427cf3e033c8e5aece72b6b4c6eb93, its D4 twin
34db0a9af62bbc3f2a67b2dc4221e6b82f3abde39fe1a1c43478f943f703d6df. After: `make rom TAG=44`
1f46d3de6223d480ee78eaa5f84bf73583f32f39cd99a405a610e6c5c8c4ffc2, D4 twin
d7c8d4310c4aea9eb4c91080ee1392b16e5ddccd8a349f8f0c2e7c1911497d72. Courses (lane b, each in a fresh openMSX 22.0, the
FS-A1GT): M2DTH's dth_lane.tcl through tools/v9k/m2shl/shl_lane.tcl (DGO by play: round 2's opening at 146.59 s, street
deaths at 151.38 and 159.82 s; DST from D4: round 2's opening at 44.83 s, a street death at 62.85 s, the end closing at
192.83 s; DVN from D4: a death in the van's fight with the van in layer A at 153.08 s, the end closing at 189.81 s),
m2s16's six courses (lane_s16.tcl) and map 1's lane (lane_m1.tcl).

The change (FAR34, map 2 only; FAR30's vo_phase and vo_copy, map 1's, as they were):
- A closing frame (m2_rows, m2_shf): its four lines in two groups (A the top's two, B the bottom's), D's line fills
  first in main's order, then one walk of COLQ's list for all four (main walked it once a line), the sprites' 16 x 1
  commands on one RTX_CB set once a frame (main zeroed and rewrote its 21 bytes before each), a group's second line by
  DY + 2, and in the second phase one 16 x 3 command for both lines of a group (the line between them, cleared in the
  first phase, cleared again).
- An opening (m2_sh0's two calls of m2_phase, FAR34's twin of vo_phase on FAR30's own vo_line, vo_n and vo_left, M2V+42,
  +43, +60): the same lines in the same frames (4 iterations the first frame, 2 after), C's line copies (LMMM 256 x 1)
  not waited for after their writes (each command waits for CE first; fl_ce at the return), then the same walk (LMMM
  16 x 1, or 16 x 3 in the second phase, from each sprite's cell lines, SY + 2 for a group's second line).
- The list's loop and each sprite command's run (CE polled, then R#32-R#52 with the interrupts off, R#52 last) run in
  page 0's RAM: m2_rws, 41 bytes copied from FAR34 to M2SH_RAM (0EECh-0F14h: scn_tab's free room on map 2, past S16_END
  and below M2S_K; the assembler checks both) at each walk.

**Verified (V):**
- **V [M2SHL] the pieces of main's frames** (tools/v9k/m2shl/shlpieces.py on the lane's probe: the VI, each outermost
  interrupt's entry and return, the frame loop's sites; ms a frame, mean/max): DGO's second death's closing: load
  9.48/16.58, interrupts (the game's, CPU) 4.06/12.34, D's line commands (CPU) 0.70/0.82, the CPU's waits for the V9990
  in them 0.07/0.08, the list's walk with the sprites' commands (CPU) 8.17/14.15, the waits in the sprites' commands
  (V9990) 0.45/1.34, 21.3/50 commands; its opening (FAR30's vo_phase): load 9.51/16.35, interrupts 4.32/11.65, the line
  copies 0.52/1.17 CPU and 1.79/3.93 waits (vo_go waits for each LMMM 256 x 1's end), the walk 6.37/9.85 CPU and 1.95/4.77
  waits. The walk's CPU: 15.2 us an entry and line (main walks the list once a line) plus 135 us a sprite command: the
  cartridge's code bytes (the R800 reads them at about 1 us a byte in openMSX's turbo R). So the frames are CPU-bound.
- **V [M2SHL] the frames after (tools/v9k/m2brn/brnload.py, the on-time frames' busy time from the VI, interrupts in):**

  | shutter | main: frames late; mean / max ms | m2shl: late; mean / max ms |
  |---|---|---|
  | DGO first death's closing (151.38 s) | 0; 7.98 / 15.91 | 0; 4.01 / 8.74 |
  | DGO second death's closing (159.82 s) | 6 late, 2 caught up, 4 VIs lost; 9.77 / 16.58 | 0; 5.32 / 11.65 |
  | DST street death's closing (62.85 s) | 0; 8.40 / 16.39 | 0; 4.13 / 8.96 |
  | DST end closing, m2_eclose (192.83 s) | 2 late, 2 caught up; 8.02 / 16.57 | 0; 4.22 / 7.78 |
  | DVN van death's closing (153.08 s) | 2 late, 2 caught up; 9.39 / 13.74 | 0; 4.71 / 8.91 |
  | DVN end closing (main 189.81 s) | 2 late, 2 caught up; 8.68 / 15.89 | 0 (189.79 s); 4.34 / 7.97 |
  | DGO round 2's opening (146.59 s) | 0; 8.55 / 16.39 (first frame 12.7) | 0; 3.25 / 7.50 (3.4) |
  | DGO first death's opening (152.66 s) | 0; 8.80 / 14.19 (13.9) | 0; 4.16 / 8.49 (7.1) |
  | DGO second death's opening (main 161.19 s) | 9 late, 4 caught up, 5 VIs lost; 10.39 / 16.35 (first late) | 0 (161.12 s); 5.91 / 12.34 (7.2) |
  | DST round 2's opening from D4 (44.83 s) | 0; 8.12 / 13.52 (12.6) | 0; 3.12 / 6.38 (3.3) |
  | DST street death's opening (64.13 s) | 2 late, 2 caught up; 9.19 / 14.76 (13.6) | 0; 4.74 / 10.96 (4.4) |
  | DVN van death's opening (154.43 s) | 5 late, 4 caught up, 1 VI lost; 10.97 / 16.01 (first late) | 0; 5.70 / 10.53 (7.5) |

  (Late: a step 2 VIs after the one before; caught up: 2 steps in one VI; lost: the VIs past the shutter's own count. An opening's
  joint between its phases is a VI without a step by design, and DVN's end closing starts with 2 steps in one VI, in
  both runs; the max is the on-time frames'.) The pieces after, DGO's second death:
  closing walk 2.01/4.79 ms CPU, sprite waits 0.11/0.46, D's lines 0.42/0.47 and 0.14/0.68; opening walk 2.14/5.24,
  waits 0.32/1.40, line copies 0.44/0.96 and 0.29/1.83; the interrupts inside the frames' work 2.43/5.34 and 2.51/6.13
  (main's 4.06/12.34 and 4.32/11.65: fewer of them fall inside a shorter frame; their code is unchanged). A sprite
  command's CPU is 86-89 us (the 21 register writes 40 us of it; a least-squares fit on 60 frames each of three
  closings); the list's loop runs in RAM in the walk's fixed part, 0.32-0.52 ms a frame with the copy.
- **V [M2SHL] the pictures, step by step (tools/v9k/m2shl/shlstep.py: each after dump inside a shutter against main's
  dumps of the same shutter showing the same step count, on the true raster):** DGO 256 equal, 46 where main was late
  (no main dump at that step, or main's at a VI with its frame still running), 0 differing; DST 221 equal, 22 late, 0
  differing; DVN 154, 60 and 28, the 28 all in the end closing: what lies under the shutter differs there from its first frame on (rows 1-24 and
  204-210, 341 px at the first step, 178 by the 19th, then none), the play's last picture, after the logic's one-tick shift below; its steps are
  main's. Sheets frame by frame (tools/v9k/m2shl/shlsheet.py, build/archive/m2shl/sheets): every frame where main was on
  time is equal but those 28; where main was late the after shows the step on time.
- **V [M2SHL] the logic:** the six courses (lane_s16.tcl on the after's TAG=44, KRGF first in a fresh session) against
  main's run W/m2van_runs/f (0a13fd4a): CLR, CLS, QUI and QUS every log byte-equal (k4f_log, cr2_log, cr5_ev, m2c_log,
  k4m_pics); KRGF all but two of k4f_log's 0.5 s samples' SP (320.0 and 320.5 s, inside a death's shutter, the CPU then
  elsewhere in the lighter frame); CLK's m2c_log equal on all ticks; after its end closing the events at tick 2641
  (cr2's PH, cr5's Z, k4j_ed's P and B) 29.1 ms sooner (PH 136.3778 s, main's 136.4069 s): main's end closing ran 29 ms
  longer; so the V9938's writes counted to the run's end are 1-4 fewer (vq_io, vq_res 19,705 against 19,709, m2c_sum)
  and three of k4f_log's SP samples differ (132.5, 133.0 and 136.5 s). The summary (tools/v9k/m2s16/s16_sum.sh)
  equals main's: 0 pictures over 16 on all six, no record of MAME's never made on CLR, CLS and CLK, the round cleared (C 3919, 3915,
  2363). DGO: equal to its second death, then 5 ticks ahead at the same time (cr5's S at 167.45 s, tick 3055, main's at
  167.43 s, tick 3050; the game over's PH at 174.20 s, tick 3070, main's at 174.19 s, tick 3065): main lost 4 frames at
  that closing and 5 at its opening.
  The game over's map 1 that follows (192-200 s) runs as main's, time included, but for the ticks' running count. DST:
  every event and tick equal, only SP samples inside the shutters differ. DVN: every tick's content equal but tick 3810's
  (record 76, a van passenger, made a tick later than main's), the ticks one frame sooner from the van death's opening
  on (main lost a VI there), and m2c_lines' sprites-a-line records at other ticks (M2VAN's passengers wait for room on
  the pictures as built, so the render's timing moves them); at most 16 sprites on a line in both runs, in DST too.
- **V [M2SHL] map 1** (lane_m1.tcl's KRGF, TLC, TLE, I and IS in a fresh session, W/nb1_runs/cmp_nb1.sh): the output is
  identical, line for line, to main's own run of 0a13fd4a (W/m2van_runs/cmp_nb1_m2van.txt), so it differs from
  W/m1end_runs/cmp_nb1_main.txt (an older main) only in map 2's parts, as m2van's did.
- **V [M2SHL] M2SH_RAM's writers** (DVN with a write watch on 0EECh-0F16h, every write logged with its PC and bank):
  FAR34's copy in m2_walk (PC AC12h, 9,922 writes, 44.84-190.80 s) on map 2; before it only FAR30's (bank 56): a clear
  at 7.35 s (43 bytes) and v9_mapset's scene table copies at 7.43 and 38.36 s (43 bytes each, the same), all before
  round 2's opening at 44.83 s; none from an interrupt or from other code on map 2.
- **V [M2SHL] checks:** `make rom TAG=44` and `make rom TAG=44 D4=1` as above; `make test` 206 tests OK (16 skipped);
  `python3 -I tools/ramlint.py --m6 --m7` 0 new overlaps (RBV 0: 204 known, RBV 1: 206 known); zcost against
  W/main_logs/zc_new33/game_v9k_test44: only bank 60 (FAR34) differs, "map 1 code differs at 0 bytes"; FAR34 5660 ->
  6114 bytes. No new VRAM; new RAM only M2SH_RAM's 41 bytes (page 0, map 2's room); FAR30's three opening variables
  shared.

**Inferred (I):**
- **I [M2SHL] room for the brown's step (M2BRN's way, its least cost +0.9-1.0 ms a closing frame, +1.6 an opening
  frame, +3.2 the opening's first):** the brief's bounds hold on every measured shutter: the closings' max 11.65 ms (<=
  14.7), the openings' 12.34 (<= 14.1), the openings' first frames 7.5 (<= 12.5). Margins: 3.0, 1.8 and 5.0 ms.
- **I [M2SHL] the layer B copy (~135 ms whole, 4.6 ms a tile row), M2BRN's plan:** at a closing each side's lines move
  4 lines a frame in the first phase, so the two sides enter a new tile row a frame on average: E_shown's rows there,
  one a frame, have room when a first-phase frame's load is at most 16.69 - 1.0 - 4.6 = 11.09 ms, true of every
  first-phase frame measured but one (DGO's second death, 11.65 ms); with the rows a row or two ahead (the plan makes
  the bottom rows in the 3 frames before the first rows; 197-330 ms pass from m2_lcl's or m2_eclose's entry to the
  first rows) it fits. E_src's rows in the second phase, one a frame: its frames at most 9.0 ms, room. At round 2's
  opening, E_src whole in READY?'s 73 frames; at a street death, if E_src must be made again, the 283-351 ms from the
  closing's last frame to the opening's first (part of it the new life's first picture). Not measured: the 3 frames
  before the first rows, READY?'s frames and the free time in those intervals.
- **I [M2SHL]** the frames are measured in openMSX: its V9990 and its turbo R timing (the R800's slow cartridge reads)
  are no proof of the real machine. The heaviest part left is the sprite commands' set-up in FAR34 (about 50 us each of
  ROM code); more of it in RAM would cut it again.

**Not done:** the brown's step (the next one); real hardware; a test ROM.

## M2GAR (2026-12-17): map 2's shutters show no sprite the last picture did not send (test ROM 52's garbage); no test ROM

Branch m2gar from main's 0225818 (clone W/m2gar, runs W/m2gar_runs; W = ~/msxports-work/v9k). The user's report on test
ROM 52 (2026-12-17): garbage when the window closes at map 2's end after the van; not known whether a death in the van's
fight shows it too. The brief: build/archive/m2gar/BRIEF_m2gar.md; the report: build/archive/m2gar/m2gar.md, its sheets
beside it. Base: main's `make rom TAG=44` 1f46d3de6223d480ee78eaa5f84bf73583f32f39cd99a405a610e6c5c8c4ffc2, its D4 twin
d7c8d4310c4aea9eb4c91080ee1392b16e5ddccd8a349f8f0c2e7c1911497d72. After (ad55692): `make rom TAG=44`
58cdc722c178130cb9ae254fd06ec08ae3f4425d724113768615a91322519473, D4 twin
49f892f7b66e9203dc03c6ccb95e5ac4e55c5ca8f39718a4c6be643374142da8. Courses (lane a, each in a fresh openMSX 22.0, the
FS-A1GT; CLRDS the FS-A1ST): M2DTH's DVN, DST (D4 twin) and DGO (TAG=44) through tools/v9k/m2gar/gar_lane.tcl (M2SHL's
lane with SATBUF's 500 bytes, sat_top, sat_n and nsat logged at m2_dshow, m2_open and m2_lopen), M2FIX's CLRD and CLRDS
(tools/v9k/m2fix/m2fix_lane.tcl), m2s16's six courses and map 1's lane; MAME 0.289's walks r4f (W/refs) and gar_vdth.

The change (FAR34 only; FAR30's vo_mprep, vo_mfull and vo_msat, map 1's, as they were): m2_msat, vo_msat's twin, sends
SATBUF's first sat_top entries, each shown one on its masked cell from COLQ's list, then the entries from sat_top to 124
hidden (m2_hide: E0h, 0, 0, 10h, sat_close's); m2_tsat, at m2_sh0's end in place of the 500-byte otir, sends the first
sat_top entries as they are and the rest hidden. m2_dshow, m2_open and m2_lopen call m2_msat in place of M2X_MSAT.
m2_shown is vo_shown's copy. SATBUF is never written. FAR34 6114 -> 6216 bytes (bank 60).

**Verified (V):**
- **V [M2GAR] the cause.** SATBUF holds the picture's table in its first sat_top entries and hidden ones up to sat_n
  (msx/v9k/v9r.asm sat_close); the blank sends sat_n entries, so VRAM's entries past them stay hidden. FAR30's vo_msat
  (M2X_MSAT) and m2_sh0's end sent all 125 entries; those past sat_top that vo_shown passes (Y not 211-239, byte 3's bit 4
  clear) got masked cells from vo_mprep and showed as sprites no picture had sent. SATBUF at each shutter (gar_sat.txt):
  - DVN's van death closing (m2_dshow 152.749 s, sat_top 51), its opening (m2_lopen 154.208 s, 53) and the end closing
    (189.494 s, 56): entries 85-114 are byte for byte the van's RAM part (msx/v9k/v9van.asm VZ_RAM = SATBUF + 256, vv_ram's
    copy of vz_rom, 204 bytes: 3500h-35CBh), 21 of them shown by vo_shown's rule; those from sat_top to 84 and 115-124
    hidden.
  - DST's end closing (192.531 s, 56): entries 90-114 not hidden (the same bytes as DVN's), 18 shown; 56-89 hidden.
  - DGO's second street death, its closing (159.573 s, 62) and opening (160.943 s, 60): entries 62-79 not hidden, all 18
    shown: x 200-231, y 139-187, cells 126-131, palette bank 1: a drum. The play's last picture before the closing (0812,
    159.788 s) shows no drum there; main's closing does from its first masked frame (0813, 159.804 s).
  - Round 2's opening (43.341 s on DVN and DST, 145.106 s on DGO), DGO's first death (151.180 s, 152.484 s) and DST's
    street death (62.634 s, 63.980 s): every entry past sat_top hidden.
- **V [M2GAR] main's pictures** (tools/v9k/m2gar/garsat.py: VRAM's table at 3FE00h, an entry at or past max(sat_top,
  sat_n) shown):
  - DVN 669 of 1027 dumps: every dump from the van death's closing's first masked frame (153.079 s) to the run's end
    (193.839 s) but 5 in the black between the closing and the opening (154.331-154.398 s), so the closing, the opening,
    the van fight's play after it and the end closing. 21 such entries, 6 of them on the screen (x, line): 12, 1 over the
    lives; 135, 1 at the top centre; 204, 1 and 204, 9 over the HUD's "Full" box; 3, 54 beside the left window's gunman;
    -11, 204 at the bottom left (465 pixels at 0864_p, 177.344 s).
  - DST 142 of 1026: its end closing and after (192.830-196.519 s).
  - DGO 596 of 1653: from the second death's closing's first masked frame (0813, 159.804 s) through its opening and the
    play after it to the game over (170.035 s), but 5 in the black between the closing and the opening (161.023-161.090
    s). Entries 62-79 from the closing; a table of 65 entries wrote 62-64 at 167.267 s, 65-79 stayed to 170.035 s.
  - CLRD 236 of 339 and CLRDS 236 of 339: from the end closing's first masked frame (185.771 and 185.738 s) to the run's
    end; the 170 dumps after the closing (M2FIX's endf series) hold them in VRAM with the fix's pictures.
  - The main thread's run e1 (test ROM 52, CLRD): the same 21 entries from 0105_ecl (0104_ecl without).
- **V [M2GAR] the fix's pictures:** 0 such dumps in the five courses (4,384 dumps). Main against the fix, pair by pair on
  the true raster (garsat.py --cmp, tools/v9k/m2dth2/dthcmp.py's pairs): 4,384 pairs, 3,100 equal, 1,284 differing only
  inside main's sprites past its table (16 x 16 at their places), 0 differing elsewhere (DGO 1,094 / 559 / 0, DVN
  470 / 557 / 0, DST 970 / 56 / 0, CLRD 283 / 56 / 0, CLRDS 283 / 56 / 0). SATBUF's logs equal at every shutter, at the
  same times.
- **V [M2GAR] the shutters' pace** (tools/v9k/m2brn/brnload.py, m2ro5 and m2ph1): every closing and opening of DVN, DST
  and DGO as main's within 0.02 ms (mean and max), 0 frames late in both. The end closings' steps start 2-3 ms sooner
  (DVN 189.790 s against main's 189.793 s, DST 192.828 s against 192.830 s); main's DVN end closing had two steps in one
  VI (59 VIs), the fix's none (60), with the same pictures.
- **V [M2GAR] the logic:** the six courses' 98 log files byte-equal to main's (W/m2shl_runs/f4, on 1f46d3de); s16_sum.sh's
  summary the same: 0 pictures over 16, no record of MAME's never made on CLR, CLS and CLK, the round cleared there (C at
  ticks 3919, 3915, 2363). Map 1: lane_m1.tcl's cmp_nb1.sh output identical to main's (W/m2shl_runs/cmp_nb1_m14.txt):
  TLC plays 1-2 equal (1,453 ticks), TLE play 1 equal (2,747), KRGF's k4f_log equal for 3,340 lines, I and IS 0 logs
  differ; against W/m1end_runs/cmp_nb1_main.txt 20 lines differ, all past map 1's end, as M2SHL's.
- **V [M2GAR] map 1's code:** zcost against W/main_logs/zc_new34/game_v9k_test44: only bank 60 (FAR34), "map 1 code differs
  at 0 bytes". `make test` 206 OK (16 skipped); ramlint --m6 --m7 0 new overlaps (204 and 206 known).
- **V [M2GAR] the arcade** (MAME 0.289): r4f's end closing after the van (frames 5217-5276): the play's sprites only
  (RoboCop, the gunmen, the van and its fires, STAGE CLEAR, the HUD), masked line by line. A death in the van's fight
  (gar_vdth: r4f's keys, tools/v9k/m2gar/mvdeath.lua's energy 0 from tick 1401, a continue at frame 3650): the closing at
  frames 3778-3837, black to 3853, the opening from 3854, the play's sprites only. A street death (M2BRN's brn_cont,
  frames 1028-1088 and 1104-1164): the same. No sprite at the places of main's.

**Inferred (I):**
- **I [M2GAR]** SATBUF's entries 64-84 were hidden at the van's shutters because a table of 85 or more entries after the
  van's set-up wrote them (not checked). The van's RAM part is copied anew before each use (vs2 and vs6 call vv_ram) and
  msx/van.asm's VD_BUF (SATBUF + 256) is a per-call buffer, so the bytes past the table hold no lasting state; the fix
  does not write them anyway.
- **I [M2GAR]** DGO's drum is a solid the 16-a-line gate took out (msx/v9k/v9gate.asm s16_out: nsat back to its first
  entry, its bytes left in SATBUF), so main showed on its lines more than the gate let through.
- **I [M2GAR]** the end closings' sooner steps: m2_msat walks sat_top entries and hides the rest, vo_msat walks 125.
- **I [M2GAR]** the same on real hardware: the bytes come from the CPU's table and its sends, with no openMSX timing in it.
- **I [M2GAR]** FAR30's vo_mprep still lists the entries past sat_top and gives them masked cells (main's work, invisible
  now; vo_inval evicts them as before). Map 1's own shutters (FAR30) walk 125 entries too; not checked (map 1 closed).

**Not done:** real hardware; a test ROM.

## M2BRW (2026-12-17): the street's darkest brown kept under map 2's shutters: built and measured, not fit (frames late); no test ROM

Branch m2brw from main's 3db468c (clone W/m2brw, runs W/m2brw_runs; W = ~/msxports-work/v9k). The user's order
(2026-12-17, "Faça"): M2BRN's option 2, its second step: M2BRN's way built on map 2's street path only (m2_pen's street
case, layer B's scroll layer A's), the brown (pen 5, (3, 2, 0); MAME's (34, 17, 1)) kept in the open rows of every
shutter frame, the closed rows pure black, the van's arena on its pen-10 cover as before, every frame on time with 1 ms
to spare. The brief: build/archive/m2brw/BRIEF_m2brw.md; the report: build/archive/m2brw/m2brw.md, its sheets and
measures beside it. Base: main's ROM as M2SHL left it (`make rom TAG=44`
1f46d3de6223d480ee78eaa5f84bf73583f32f39cd99a405a610e6c5c8c4ffc2, D4 twin
d7c8d4310c4aea9eb4c91080ee1392b16e5ddccd8a349f8f0c2e7c1911497d72). Course: M2DTH's DGO through
tools/v9k/m2shl/shl_lane.tcl on lane b, each build in a fresh openMSX 22.0 (the FS-A1GT): round 2's opening at 146.59 s
after map 1's clear, street deaths with closings at 151.38 and 159.82 s and openings at 152.66 and 161.12 s (b0g: the
base, M2SHL's ROM). MAME's figures are M2BRN's. Tools: tools/v9k/m2brw/brwcmp.py (a build's shutter frames against the
base's, dump for dump: closed rows, leaks, the brown's share of the open rows) and tools/v9k/m2brw/regscan.py (below).
The way's code is kept on branch m2brw-try (b7), not for the fix list.

The way (FAR34, map 2 only), as built:
- Layer A: D's closed lines in pixel 0 (the backdrop's black, R#15 entry 0) instead of the pen; m2_kblk and m2_krst not
  used, so entry 5 keeps the scene's brown.
- Layer B: each view row's tiles copied into its own pattern row of E_shown (layer B's lines 768-991) and the row's names
  pointed there (saved first at lines 736-763), so that a closed line is one LMMV 256 x 1 on E_shown and one on D, and an
  opened line one LMMM 256 x 1 from E_src (lines 512-735, the same layout) and C's line into D as main's.
- b4: M2BRN's layout (33 columns a row, tile 0 split by the fine x), rows made from both ends while the frame's time is
  below 13 ms after its VI (e_ahead), else when a line needs them (e_must); E_src composed at a new life's m2_lopen and at
  round 2's opening (under READY?'s black).
- b5: each row's distinct tiles only (at most 32 slots a row; the names point at their slots), counted for every row in
  the two frames before the rows (a row over 32: main's way); E_src made in the closing's second phase from the saved
  names, the rest at its end (display off); a new life with the same view (scroll and the names' key) needs no copy: D
  and E_shown are already clear (m2_dblk's fill skipped), the names point at E_shown again. b6: b5 without the count
  (a measure only: a row over 32 would break it). b7: b5 with a bounded CE wait (e_cel) around round 2's opening's long
  fills; its frames and times are b5's to the dump.
- RAM: CELLBUF's last 10 bytes (3C76h-3C7Fh; VC_V+117 is main's last), LINECNT's 130 bytes (EBUF, DBUF, kept by
  lc_keep/lc_back around a new life's shutters as main's and rebuilt by every picture), page 0's padding past nyregb
  (17ABh-17B3h; v9ovf.asm checks it), M2SH_RAM as m2_walk shares it (98 bytes of RAM code at E_LAT = DBUF + 64).

**Verified (V):**
- **V [M2BRW] z80asm reads an 8-bit operand that begins with a register's letter and "_" as that register, and drops
  the rest without a word** (a test file through Homebrew's z80asm, the Makefile's): `ld a,E_SH/256` is 7Bh (ld a,e),
  `add a,E_SH/256` 83h, `cp E_SH/256` BBh, `ld b,E_SH/256` 43h, `ld a,H_X` 7Ch, `ld (hl),e_x & 255` 73h; right are
  `ld a,EW_SH/256` (3Eh 03h), `ld a,+E_SH/256`, `ld a,(E_SH)`, `ld hl,E_SH`, `ld de,E_SH+1`, `jp nz,e_x`, `call e_x`,
  `jr`, `djnz`. tools/v9k/m2brw/regscan.py finds such operands: over every msx/*.asm and msx/*.inc it found 17, all in
  this step's code (renamed EW_*), none in main's. They had put b1-b3's tiles and clears at wrong lines (b3's READY?
  showed layer B's own tiles, its names on patterns 0-863 and E_shown's power-on bytes): b1-b3's pictures do not count,
  their loads do (the same commands at other places).
- **V [M2BRW] the pictures (brwcmp.py against b0g):** every shutter frame's closed rows are black, with no pixel of the
  play or of a sprite: every "leak" row is a row the base had closed a frame or more sooner (the later starts below;
  b4g 3 and 16 rows, b7g 184 and 722 over its two street deaths), and the "early" rows are the openings' delay. The
  brown's share of the open rows (b4g): round 2's opening 1.30-2.76 % (mean 1.67; MAME's 1.25-2.76 %), the first
  death's closing 2.91-3.85 % (3.15) and opening 2.91-3.64 % (3.09), the second's 3.00-5.00 % (3.52) and 2.57-4.25 %
  (3.46) (MAME's death, at another place of the street: 3.79-5.53 % and 3.88-5.18 %); the base's 0.000. b7g's groups:
  the first death 2.57-6.45 % (3.55), the second 2.87-8.98 % (3.47). Two exceptions in the counts: READY?'s dump 0038
  in b6g and b7g (below), and in b7g one dump of the game over's closing (170.001 s: 12 rows behind the base's, 9
  ahead), whose closing is not m2_rows's (no probe hit there; 0.00 % brown in the base and the build alike).
- **V [M2BRW] the loads (tools/v9k/m2brn/brnload.py; frame 16.688 ms; late = the frame's work passed the next VI,
  caught up = two frames' rows in one):**

  | Build | DGO 1st death closing | 2nd death closing | round 2 opening | 1st death opening | 2nd death opening |
  |---|---|---|---|---|---|
  | b0g (base) | 0 late; 4.01/8.74 ms | 0 late; 5.32/11.65 | 3.25/7.50 | 4.16/8.49 | 5.91/12.34 |
  | b4g | 1 late, 1 caught up; 8.40/16.06, 2 over 15 ms | 3 late, 3 caught up; 6.47/13.59 | 4.07/8.90 | 5.51/12.48 | 1 late; 6.67/12.59 |
  | b5g, b7g | 0 late, 1 caught up; 10.55/16.02, 3 over 15 | 2 late, 2 caught up; 10.09/15.81, 2 over 15 | 4.07/8.90 | 5.56/11.91 | 6.97/14.08 |
  | b6g | 1 late, 2 caught up; 10.17/15.68, 1 over 15 | 3 late, 3 caught up; 11.89/14.80 | 4.07/8.90 | 5.55/12.75 | 6.75/14.17 |

  (mean/max of the frames on time). The shutters' times (the probe's sites, s): the base's closings start (m2_rows) at
  151.377 and 159.821 and the openings' $30 (m2_sh0) come at 152.630 and 161.098; b4: 151.393, 159.840, 152.703,
  161.170 (E_src composed at m2_lopen: +72 ms); b5 and b7: 151.420, 159.914 (the rows' count in the two frames before
  them: +43 and +93 ms), 152.666, 161.201; b6: 151.396, 159.818, 152.649, 161.118. Round 2's opening runs at the base's
  time in every build (m2ph1 146.588 s, m2_sh0 146.555): READY?'s 73 frames hold its copy.
- **V [M2BRW] where the time goes (b4g and b5g, per frame: the commands before and after the sprites' walk):** at the
  second death's closing the walk issues 34-53 commands a frame from frame 6, the copy runs at its 13 ms cap from frame
  1, and from frame 12 a row the frame's lines need is not made: e_must makes it first (33-69 commands before the walk)
  every other frame, and those frames end 16.8-36.8 ms after their VI.
- **V [M2BRW] openMSX's costs (this step's probes):** LMMM 8 x 8 in the display 0.215 ms (in FAR34 or in RAM alike: the
  V9990's model, not the R800, sets it), LMMM 256 x 1 0.73 ms in the display and 0.15 ms in a blank, LMMV 256 x 1 0.38
  and 0.10 ms. A row's names read (66 port reads) and its distinct tiles counted cost 1.3-1.6 ms of R800 time (b5's
  count of 27 rows took 43 ms over its two frames).
- **V [M2BRW] the view's tiles (DGO's dumps, tools on W/m2brw_runs/src):** the window's 27 rows of 33 columns show
  323-484 distinct tiles a view (at most 30 in a row), 547-813 runs of equal names.
- **V [M2BRW] READY?'s dump 0038 (145.453 s) in b6g and b7g:** its VRAM (taken at the VI) holds D's lines 0-139 clear,
  line 140 half, lines 150-211 still in the pen (e_rop's 212-line LMMV of D under way; dump 0037 had it at line 50,
  dump 0039 has D clear), and its palette log writes entry 5 back to the brown (m2_krst, e_rop's) 8.60 ms after the VI
  in b6g and 8.74 ms in b7g: b7's e_cel (fl_ce up to 8 times) moved it by 0.14 ms, so both waits ended when CE read
  clear, not at fl_ce's 65,536-poll limit. brwcmp.py's render (that VRAM with the palette's writes by line) shows lines
  140-211 brown (72 "leak" rows, 83 % brown). b4g (its e_rop slower) writes the entry at 145.517 s, D clear by then.
- **V [M2BRW] that band is the render's model, not a frame's picture** (k9: b7's ROM on DGO again, a breakpoint at
  m2_krst's entry: W/m2brw_runs/lane_k9.tcl and k9_hook.tcl, copies in build/archive/m2brw/measures/): its first hit,
  e_rop's (E_ON still 0), comes at 145.46146 s with P#5 = 02h (CE 0, the engine idle) and D's 212 lines all 0 in the
  VRAM read there ("Sunrise GFX9000 VRAM", the lanes' layout). The fill had ended before entry 5 turned brown: no line
  of D in the pen was shown brown; the lines the beam passed before were black (entry 5 still black). brwcmp.py's
  render takes the whole frame's VRAM at the VI, before the fill's last 72 lines.

**Inferred (I):**
- **I [M2BRW] why no arrangement fits:** a closing's lines enter a new view row about once a frame on each side from its
  8th frame, so the copy needs about a row a frame then; at a 13 ms cap a heavy closing (DGO's second death, its sprites'
  walk) leaves less than that, rows are forced and frames go late, whatever the copy's layout: the distinct tiles halve
  the copies, but the CPU's per-row work (names read and counted) takes back most of it. A cap below 13 ms (the 1 ms
  margin) leaves still less.
- **I [M2BRW] what would fit:** layer B's copy made before the closing starts, while RoboCop falls (the camera still),
  so that the closing's frames only clear lines (+0.4 ms a frame as M2BRN measured) and E_src is the same copy; or a
  chip faster than openMSX's model in the display (the datasheet gives no command speeds). Round 2's opening alone fits
  now (b4g-b7g: on time, the brown as MAME's).
- **I [M2BRW]** brwcmp.py (and dthdiff.py's renders) can show such a band wherever a long command runs across a VI;
  a breakpoint read, as k9's, tells the frame's picture.
- **I [M2BRW]** the R800's turbo R timing and openMSX's V9990 command speeds are no proof of the real machine: the
  loads above are openMSX's.

**Not done:** nothing for the fix list (the frames late); the six courses, map 1's lane, DST and DVN on the way's builds
(no candidate); the game over's closing (not m2_rows's); real hardware.

## M2APT (2026-12-18): map 2's street walkers back from waiting apart come in from their edge, as the arcade's; no test ROM

(Out of main since a85f3d70, 2026-12-18: map 2 is closed as test ROM 53 has it. The code: `git diff a85f3d70 5cdd170f -- msx tests`.)

Branch m2apt from main's 62bd63a (clone W/m2apt, runs W/m2apt_runs; W = ~/msxports-work/v9k). The user's last item
before map 2 closes (2026-12-17): a thug who waited in the queue and was pushed into it again comes in inside the view
instead of walking in from the edge as in the arcade (M2VT's record 58). The brief: build/archive/m2apt/BRIEF_m2apt.md;
the report: build/archive/m2apt/m2apt.md, its sheets beside it. Base: main's `make rom TAG=44`
58cdc722c178130cb9ae254fd06ec08ae3f4425d724113768615a91322519473, its D4 twin
49f892f7b66e9203dc03c6ccb95e5ac4e55c5ca8f39718a4c6be643374142da8. After (79ce00c): `make rom TAG=44`
4752f4b1d6490b6b10d43da53974df07aebf589d0a7f0491fa92e63297c5794f, D4 twin
88f094eb042b2a2d980f6ec328b71a2613dc9d544965553c742ec75101af65a4. A control build, not committed
(W/m2apt_runs/control.diff: the same code with gap_fx's `ex de,hl` a `nop`, so the looks run and put no stamp back):
7f715e09afe625516ac70d61e3fe4f527032e3816d13ce735d123909843f4cc5. Courses (lane a, each batch in a fresh openMSX 22.0,
the FS-A1GT; CLS, QUS and IS the FS-A1ST), each with tools/v9k/m2apt/apt_probe.tcl: m2s16's six
(tools/v9k/m2s16/lane_s16.tcl, KRGF first; runs b1 main, c4 the fix, c4c the control); M2DTH's DGO on TAG=44 (b2, c4g)
and DST, DVN on the D4 twin (b3, c4d; tools/v9k/m2dth/dth_lane.tcl); map 1's lane (tools/v9k/m2apt/lane_m1.tcl, m1v4);
the pictures through tools/v9k/m2t45/pic45.tcl (pcm, pcf, pqm, pqf); MAME 0.289's m2n
(build/v9k/mame2/m2n/timeline.txt).

The change (FAR24 and FAR8; v9g_full, g_join and v9g_more, shared with map 1, as they were): each place apart keeps its
record's first camera stamp, and a look puts it back on the record's queue entry once the record has joined the queue.
- RAM: G_APK (msx/equ.inc 1710h, 7 bytes: map 2's copy of sp_ap at the last look; the 20 bytes hc_rm left in map 2's
  page 0 image, msx/v9k/v9ovf.asm checks the place) and G_APC (3CB2h-3CBFh, 7 words: each place's first stamp; page 0's
  free bytes from edfo + 2 to RTXRAM, msx/v9k/v9ram.inc checks them). The page 0 image's load writes G_APK's zeros at
  round 2's set-up, where rs_round clears sp_ap; G_APC is written before it is read.
- FAR24's g_apt (BF5Ah; j_g_aptf at BEFDh, msx/equ.inc g_aptf): a place whose sp_ap byte differs from G_APK's: the
  record G_APK held has joined, so its queue entry (found from the street queue's head over its count) takes G_APC's
  word in sp_qc; a record new apart there takes cam_x, the camera of the tick it went apart (v9g_full puts it apart in
  its read's tick).
- The looks: g2_cy at g2_gate's end (its pop iy, pop ix, ret moved there; on CY, a head that comes, g_apt first, so the
  head's stamp that msx/enemies.asm spt_q reads next is its first one); gbk_m2a at g_bkf's map 2 part (before the bike's
  rule moves the queue's newest apart); gbk_m2b (that walker's place takes its record and its entry's stamp); FAR8's
  vb_apt (j_vb_tick, map 2's every tick after the spawner): with the street's queue full and sp_ap not G_APK, g_apt
  through fx_far. A record goes apart only with the queue full, and the queue has room again only through a head taken
  or g_bkf, each with its look first.
- FAR24 8026 -> 8180 bytes (bank 50), FAR8 5539 -> 5577 (bank 34; vb_apt at B5A3h). Two designs rejected on their runs:
  a look at each call of the gate (113,620 calls on KRGF's map 2) moved map 2's pictures from its 55th tick; a wrapper's
  call and return at each call from tick 227 on CLR. The first design (1d5d809) ran its look in g_join and v9g_full,
  shared with map 1.

**Verified (V):**
- **V [M2APT] the cause.** v9g_full puts a street record read with the queue full apart (sp_ap); g_bkf moves the queue's
  newest walker apart for the bike; g_join brings each back through msx/enemies.asm sq_push, which stamps the camera of
  that moment (sp_qc); spt_rec places a street walker at its x + (camera now - stamp), clamped at the street's end (x
  1535). Main's stamps for the records back (apt_probe's Q and K lines): 2-164 pixels past the camera of their read, so
  a walker due beyond the right edge came inside the view and one due at the left edge came further out.
- **V [M2APT] the records back from apart** (tools/v9k/m2apt/apt_ana.py: x on the view at the record's first tick, 0 the
  view's left edge; main / the fix / MAME):
  - CLR, CLS, CLK, DST, DVN: 27 ($09) -51 (DST, DVN -41) / -17 / -17; 55 ($2B) -19 / -17 / -17; 58 ($1D) 107 (CLS 105) /
    255 / 271; 61 ($09) 159 / 255 / 271; 62 ($01) 175 / 255 / 287; 63 ($01) 191 / 255 / 303. Each walks in: 58 at 251,
    241, 227 the next ticks. 31 and 32 ($2B: -33, -49) were stamped at their read on main too; 24 and 25 (doorway thugs,
    act FFh: 143 / 143 / 207) are placed at their door, with no stamp.
  - QUI, QUS: 17 ($2B) -63 / -17 / -17; 19, 20 ($01) -75, -79 / -17 / -17; 23 ($01) -83 / -17 / -17; 27 ($09) -65 / -17
    / -17; 30 -17 / -17 / -17; 55 -19 / -17 / -17; 41 (doorway) -321 / -189 / 191; 57, 58, 61, 62 and 63 never made on
    main (the course ends), 58, 62 and 63 on the fix. KRGF: 17 ($2B) -62 / -16 / -17. DGO: none apart.
  - Every record back has its read's camera as its stamp on the fix (CLR 27 464, 55 768, 58 832, 61-63 912).
- **V [M2APT] the writes** (apt_probe's W lines, watchpoints on G_APK and G_APC): only the page 0 image's load (bank 56,
  PC A184h, zeros at 1710h-1716h at each course's set-up) and FAR24's g_apt and gbk_m2b (bank 50).
- **V [M2APT] the pictures** (pic45.tcl on main's and the fix's ROM, CLR and QUI each in a fresh session; m2c_log's T
  lines equal to runs b1 and c4; tools/v9k/m2apt/caps.sh and apt_sheet.py): CLR's record 58 on main at tick 1391 stands
  in the view's middle before RoboCop; on the fix at 1403 it walks in from the right edge (ticks 1401-1411), as 61, 62
  and 63 do (sheets clr_rec58, clr_rec61, clr_rec62, clr_rec63). m2k_caps: character, HUD and band pixels differing 0 on
  all 63 pictures. QUI's 17-23 and CLR's 27 come at y 479, above the window then (camyw 485-541): no picture shows their
  first ticks.
- **V [M2APT] the logic against main's** (tools/v9k/m2apt/apt_tcmp.py, m2c_log's T lines). Main against the control (the
  looks' cost only): camxw from CLR's and CLK's tick 274, CLS's 92, QUI's and QUS's 161; the rest from 427 (CLR, CLS,
  CLK) and 338 (QUI, QUS), where a record is made a tick later. The control against the fix (the stamps only): every
  field equal to CLR's tick 1379, CLS's and CLK's 1355, QUI's and QUS's 503, the ticks where the first records back with
  their kept stamps come and act. DGO (no record apart): every log equal to main's but three lines (a picture and an R
  line a tick later, a sample's count); 3,106 pictures on both.
- **V [M2APT] the round:** STAGE CLEAR on CLR, CLS and CLK at ticks 3919, 3890 and 2243 (main's 3919, 3915, 2363; MAME
  2082); no record of MAME's never made there (78 of 78 taken or made, the port's 62 made). QUI and QUS never made 58,
  61, 62, 63, 68 and 69 by the course's end (main's 57, 58, 61, 62, 63, 68 and 69).
- **V [M2APT] lines over 16** (tools/v9k/m2tg/m2tg_over.py): main 0 on the nine courses. The fix: CLR, CLK, KRGF, DST
  and DGO 0; CLS 3 pictures (ticks 3134-3139, worst 19 on lines 58-66: 9 enemy bullets, RoboCop jumping and his shots,
  the two gunmen up high, $09 and $1D, in the van's fight; the limit takes 70, 31 and 31 pixels of the window gunman's
  legs, x 29-47, y 59-66: run pls, tools/v9k/m2van/m2van_lostpix.py), DVN 3 (3132-3138, 17 on lines 57-66: the same
  mix), QUI and QUS 1 (tick 1006, 17 on lines 172-184: three $2B walkers, the bike's 5 entries, a $01, 2 more). The
  control: CLS 1 (tick 3133, 17: 9 bullets, his shots, RoboCop, the two gunmen), its other five courses 0 (DST, DVN and
  DGO not run on it). Main at the same moment of the van's fight is at the limit: 16 a line in 7 pictures of DVN (ticks
  3147-3156) and 10 of DST (3162-3175).
- **V [M2APT] map 1:** lane_m1.tcl's five courses on the fix against main's run W/m2gar_runs/f_m1 (main's ROM): TLC's,
  I's and IS's logs byte-equal; KRGF's and TLE's equal through map 1 and into map 2, to 145.574 s and 149.144 s (map 2
  from 141.872 and 146.263 s). Coverage: vb_apt from map 2's first tick (141.8832 and 146.2741 s), g2_cy from 146.28 and
  150.97 s, g_apt from 146.67 and 151.28 s; g_bkf, gbk_m2a and gbk_m2b 0; all 0 on TLC, I and IS. W/nb1_runs/cmp_nb1.sh:
  as main's (W/m2gar_runs/cmp_nb1_f1.txt) but in map 2's parts (TLE's play 2, KRGF's lines after its first 3340).
- **V [M2APT] the checks:** `make test` 206 OK (16 skipped); `python3 -I tools/ramlint.py --m6 --m7` 0 new overlaps (204
  and 206 known); zcost against main and W/main_logs/zc_new35/game_v9k_test44: banks 34 (FAR8) and 50 (FAR24) only, "map
  1 code differs at 0 bytes outside sites, map 2's page 0, the set-up's tables and vmap".
- **V [M2APT] the arcade** (m2n timeline): MAME spawns a street record at its read (58 at x 1359 with the camera at
  1088, 271 past it). The port's walker waits in its queue and comes at the same distance from the camera as at its read
  (sp_turn's shift from the stamp); past the street's end the clamp keeps it at x 1535, so 58 and 61-63 come 16-48
  pixels nearer than the arcade's, walking in from the edge.

**Inferred (I):**
- **I [M2APT]** the lines over 16 on CLS, DVN, QUI and QUS are not the stamps' own: the van's fight counts the bullets
  as drawn when it lets a passenger in (M2VAN) and no gate holds a bullet, so a jump through 9 bullets passes 16; main
  stood at 16 there and the control's timing alone passes it on CLS. QUI's is M2S16's open item, the present characters'
  growth on the street, with the walkers back at the edge at the arcade's time.
- **I [M2APT]** the doorway thugs 39-41 are never seen on main's CLR and QUI (their door out of the view at their turn,
  MAME shows them at x 941-962): placed at their door with no stamp, outside this item. A rule that brings them from the
  edge on their door's side is drafted in W/m2apt_runs/far6_doorway.asm, not built.
- **I [M2APT]** the same on real hardware: the stamps are the CPU's own bytes, with no openMSX timing in them.

**Not done:** the 16-a-line rule on the van's fight's bullets and on the street's growth (above); the control on DST,
DVN and DGO; the doorway thugs; a test ROM; real hardware.

## M2DOR (2026-12-18): map 2's doorway thugs come out of their door when it is in the view, else walk in from the view's edge; none made and never seen; no test ROM

(Out of main since a85f3d70, 2026-12-18: map 2 is closed as test ROM 53 has it. The code: `git diff a85f3d70 5cdd170f -- msx tests`.)

Branch m2dor from main's 673f18ce (clone W/m2dor, runs W/m2dor_runs; W = ~/msxports-work/v9k). M2APT's item 3: a doorway
thug ($01 whose record's +$18 is FFh: hidden in his door for his wait, then out of it, docs/F5_DESIGN.md) waits for room
in his queue like any other and was placed at his door when his turn came, so he came out after his door had scrolled
away. The brief: build/archive/m2dor/BRIEF_m2dor.md; the report: build/archive/m2dor/m2dor.md, the sheets beside it. Base:
main's `make rom TAG=44` 4752f4b1d6490b6b10d43da53974df07aebf589d0a7f0491fa92e63297c5794f, D4 twin
88f094eb042b2a2d980f6ec328b71a2613dc9d544965553c742ec75101af65a4. After: `make rom TAG=44`
d4862788d22c759e09a28f4df89eae270ac80848dcba7abc5e1f7149f7d30d91, D4 twin
dc0a1c970477dbed5abfc0fa069b5ee90e37ba3c753f6e095947c5578ff4ea54. Courses (lane a, each batch in a fresh openMSX 22.0, the
FS-A1GT; CLS, QUS and IS the FS-A1ST), each with tools/v9k/m2dor/dor_probe.tcl and tools/v9k/m2apt/apt_probe.tcl: m2s16's
six (tools/v9k/m2s16/lane_s16.tcl, KRGF first; runs b0 main, f1r a first build, f2r the fix), M2DTH's DGO on TAG=44 (b0g,
f2g) and DST, DVN on the D4 twin (b0d, f2d); map 1's lane (tools/v9k/m2apt/lane_m1.tcl, m1f2); the pictures through
tools/v9k/m2t45/pic45.tcl (pcm, pcm2, pcf, pcf2); MAME 0.289's m2n and m2q traces (build/v9k/mame2/*/trace.txt).

The change (FAR6 only, msx/far6.asm; map 2 only, st_map 2): a doorway thug's door is in the view when its x is in the
view's columns and its feet on window lines DOR_L (24) to 211.
- tos1 (en_spawn's x_ty_o1s) ends in tos_m2: made with his door out of the view, he is marked (en_ph: 1 his door left of
  the view's middle, 2 right of it; en_ph is 0 from obj_spawn's zeroed block and unused before his script starts) and his
  door's wait is cut to 31 ticks at most (records 24 and 25, made together, keep their 31-tick stagger).
- o1d_fe (his wait over) calls dor_fe first: on map 2 with his door out of the view now (the camera went on during his
  wait), he is marked and stays hidden (FFh).
- o1_door's FFh path jumps to dor_t while marked: hidden each tick; his street is the upper one (M2_G1 479) while the
  camera is above DOR_CY (351: its rests are 256 on the upper street, 336 with RoboCop on the walkway, 512 on the lower
  street), else the lower one (M2_G2 735); a thug whose y is above that street (a ledge's door, 335 or 351, or the upper
  street's once the camera is down) waits on it; his x just off the view's edge on his side (cam_x + 241, dx -15, or
  cam_x + 528, dx 272: the sprite out of the view, and on the window's x for v9g_blog and msx/van.asm vt_xs2, so the van
  waits for him), the other edge where his street's ground is not there (msx/obj01.asm gnd_probe), where he is if
  neither; a ledge's thug there becomes a street thug (variant 4 -> 1). When his wait is over, his street's feet line is
  in the window (DOR_L-211), no entry has come in this picture (g2_pic and g_ref: the gate's one entry a picture) and
  every line of the last picture's LINECNT from y - 63 to y + 13 (type $01's pictures, g2c_e01) holds DOR_LIM (10 = 16 -
  G2_MW 2 - his 4) at most, he comes: the picture's entry taken (g2_pic, g_ref FFh as g2_yes), frame 16 so that o1d_out
  ends his door's frames at once, FEh; the next tick his script starts (turned to RoboCop) and he walks in.
- FAR6 7799 -> 8099 bytes (bank 32, 93 free): tos_m2 BE84h, dor_fe BE9Dh, dor_in BEAFh, dor_ln BED6h, dor_edge BEF0h,
  dor_t BF08h; the hooks in tos1, o1_door and o1d_fe add 2, 7 and 4 bytes. No RAM of its own. Its equates of the
  renderer's and the gate's bytes (dor_lc LINECNT, dor_np v9_npic, dor_zf g2_pic, dor_ref g_ref, dor_g1, dor_g2) are
  checked against FAR31's and FAR24's labels by tests/test_m2dor.py, with DOR_LIM against G2_MW.
- A first build (f1, 036f01d0) waited on the lower street only once the camera was past DOR_CY and kept the doors' whole
  waits: KRGF's 28 and 29 (RoboCop on the walkway, the camera resting at 336) waited at their ledge to the course's end,
  never seen, and QUI's 40 and 41 waited 63 and 95 ticks at the edge, past the course's end.

**Verified (V):**
- **V [M2DOR] the cause on main** (dor_probe's M, S, V and G lines; tools/v9k/m2dor/dor_ana.py): the twelve doorway
  records (2; 10-12; 24, 25; 28, 29; 38-41; doors at (527,335), (687,479), (911,479), (847,351), (959,735)) are made 32
  to 587 ticks after due (their queues: the street queue behind walkers, the queue up high behind record 26; the gate's
  reserve phase, G2_PAT). 37 of the nine courses' doorway records were made and never seen: 24 and 25 (CLR, CLS, CLK,
  QUI, QUS, DST, DVN: their door on the upper street 14-38 lines above the window, the camera going down; they stand
  there until removed), 29 (all but DGO; KRGF's 28 too: the ledge above the window), 40 and 41 (made 135-321 pixels left
  of the view: removed by en_move in their first tick). 39 came out of his door 67-71 pixels left of the view and walked
  in 87-132 ticks after made. DGO's 2 and 10-12 were all seen; KRGF's 24 and 25 never came (the course ends).
- **V [M2DOR] after:** every doorway record made on the nine courses is seen (tools/v9k/m2dor/dor_tab.py's tables, main
  beside the fix beside MAME's, in the report). CLR: 24 from the right edge on the lower street at 681 (43 pictures), 25
  at 708 (6, then killed), 29 from the left edge on the upper street at 584 (63), 39 from the left edge at 996 (main's
  1051), 40 at 1090 (43), 41 at 1111 (41); CLS, CLK and DVN the same within 5 ticks, DST 6-17 ticks later (its camera 16
  ticks behind CLR's); DVN's 28 (his door at the window's top: feet line 10 at main's making, above DOR_L) from the left
  edge on the upper street at 538 (99 pictures; main's showed 1, at the window's top); QUI and QUS: 24, 25 and 29 on the
  lower street at 511-542, 38-41 from the left edge at 810, 928, 1081 and 1099 (the course ends at 1118); KRGF: 28 and 29
  on the upper street from the left edge at 612 and 684 (159 and 169 pictures). The others, their door in the view at
  their making and at their wait's end (2 and 10-12 on every course but QUI's and QUS's 11 and 12; 28 on CLR, CLS, CLK,
  QUI, QUS and DST; 38 on CLR, CLS, CLK, DST and DVN), come out of their door within 4 ticks of main's (DST's 28 at 528,
  main's 532). QUI's and QUS's 11 and 12, whose door left the view in their wait (x 3 and 1 at making), walk in from the
  left edge with no door frames, 20 ticks before main's came out of their door off the view. QUI's 38 (QUS's at the same
  ticks), queued at 508 behind 5 records on both builds and at the street queue's head from 509, is taken at 806, main's
  at 585 (apt_probe's K lines): nothing comes on the street between 509 and 805 on the fix, while 24, 25 and 29 are on
  the lower street until 609-615.
- **V [M2DOR] the pictures** (pic45.tcl on main's and the fix's ROM, CLR, each in a fresh session; tools/v9k/m2apt/
  apt_sheet.py: build/archive/m2dor/sheets/clr_rec29.png, clr_rec24_25.png, clr_rec39_41.png): main's 29 at (847,351)
  and 24, 25 at (911,479) drawn by no entry, the fix's walking in from the edges; m2k_caps (--raster --mamepx):
  character, HUD and band pixels differing 0 on all 28 pictures (14 of each build).
- **V [M2DOR] the round:** STAGE CLEAR on CLR, CLS and CLK at ticks 3866, 3907 and 2267 (main's 3919, 3890, 2243; MAME
  2082), DVN 3963 (main's 3939); MAME's 78 records all taken or made there (the port's 62 made), none made after the
  van's T + 63, no doorway thug alive then (their last ends at 1259). QUI and QUS end before 51, 55, 57, 58, 61, 62, 63,
  68 and 69 come (main's 58, 61, 62, 63, 68 and 69): the doorway thugs now shown hold their crowd slots longer.
- **V [M2DOR] DST's van never came** on the fix (the course's 240 s cap, VQ_T 4502): DST's clear pilot gives no key
  from tick 1330 and leaves a bald thrower ($1D variant 1) standing at (1482,735) on the window. On main he stood in a
  crowd slot of XS_B2, which msx/van.asm vt_xs2c counts with VAN_BLW's 1800-tick guard, so main's van came at T + 63 +
  1800 (3081); on the fix's timing he stands in the street slot (sl_blk), which v9g_blog (CR2V 1) counts with no cap.
  No doorway thug is alive then; the van's rule is M2VT's, unchanged.
- **V [M2DOR] lines over 16** (tools/v9k/m2tg/m2tg_over.py), main / the fix: KRGF, CLR, CLK, DST, DGO 0 / 0; CLS 3 / 0;
  QUI, QUS 1 / 0; DVN 3 / 3 (the fix's at ticks 3124-3128, 17-18 on lines 58-66: 9-10 enemy bullets, the $09 and the
  $1D up high, RoboCop and his shots, at the van's fight's start, as main's at 3132-3138; no $01 on those lines). The
  first build: CLR 4 (3132-3140, the same mix).
- **V [M2DOR] the logic against main's** (tools/v9k/m2apt/apt_tcmp.py, m2c_log's T lines): CLR and CLK every field equal
  to tick 605, at 606 a count of characters in the view (the rule moved 29 to the upper street's left edge, hidden, at
  551: the T line has no enemy's place); CLS camxw (the last picture's camera) from 306, the rest to 605; QUI camxw from
  332, the rest to 335 (QUI's 11 above at 336), QUS to 335. Before the rule acts the fix runs a few more cycles a tick
  (the hooks, tos_m2 and dor_fe at each doorway thug), so pictures close at other times: camxw only. DGO (every doorway
  thug's door in the view): its doorway records made at main's ticks, its logs equal to main's but for the time stamps,
  three 0.5 s samples' fields (a tick and the stack's sample), an R line and a key's repeat flag a tick later; 3,106
  pictures on both. KRGF (in the map 1 lane and m2s16's) equal to main's to 148.0095 s, past rec 2's making (147.97 s).
- **V [M2DOR] map 1:** lane_m1.tcl's five courses on the fix against main's run W/m2apt_runs/m1v4 (main's ROM 4752f4b1):
  TLC's, I's and IS's logs byte-equal; KRGF's and TLE's equal through map 1 and into map 2, to 148.0095 s and 154.5788 s
  (map 2 from 141.87 and 146.26 s). Coverage: tos_m2, dor_fe and dor_t 0 on TLC, I and IS; on KRGF from 147.9716 s
  (tos_m2), 147.9718 (dor_fe), 164.92 (dor_t), on TLE from 152.18 s. W/nb1_runs/cmp_nb1.sh: as main's
  (W/m2apt_runs/cmp_nb1_m2apt_v4.txt) but in map 2's parts (TLE's play 2, KRGF's lines after its first 3340).
- **V [M2DOR] the checks:** `make test` 208 OK (16 skipped; tests/test_m2dor.py's 2 new); `python3 -I tools/ramlint.py
  --m6 --m7` 0 new overlaps (204 and 206 known); zcost against W/main_logs/zc_new36/game_v9k_test44: bank 32 (FAR6) only,
  "map 1 code differs at 0 bytes outside sites, map 2's page 0, the set-up's tables and vmap".
- **V [M2DOR] the arcade** (MAME m2n, m2q): each doorway thug comes out of his door while it is in the view, 31-32 ticks
  after the one before him (24 at 413, 25 at 444, x 205 and 167 on the view, line 187; 28 and 29 at 427 and 458 on the
  ledge, line 59, until the camera goes down at 677; 38-41 at 678-773, x 155-191).

**Inferred (I):**
- **I [M2DOR]** the stand-ins are the arcade's places as near as the port's waits allow: a door left behind by the camera
  is beside the view, so its thug comes from that side, as the arcade's thug who came out on time and was left behind
  would walk back into the view; the upper street and the ledge never come back once the camera is down, so their late
  thugs come on the street in the window. Known differences for the notes: a late doorway thug walks in from the view's
  edge with no door frames; 24, 25 and 29 may come on the lower street, and the ledge's 28 and 29 as street thugs.
- **I [M2DOR]** DST's stall is the van's wait meeting a thrower the pilot never shoots: a player who shoots him lets the
  van in; the 1800-tick guard covers XS_B2's walkers but not the street slot's (v9g_blog), on main too with another
  timing.
- **I [M2DOR]** QUI's 38 waits for the gate's room on the lower street, fuller with 24, 25 and 29 and then their bodies
  (the dead stay sprites): the crowd rule's wait, as the later records (51, 55, 57) that QUI's and QUS's courses end
  before.
- **I [M2DOR]** the room test reads the last picture's counts with RoboCop and his shots as drawn (not the gate's whole
  reserve for them), with a margin of 2 and a doorway thug's 4 a line on all his lines: on the nine courses no picture
  passed 16 through it; a fan fired into his lines in the picture after his entry is the case it does not reserve.
- **I [M2DOR]** the same on real hardware: the rule is the CPU's own logic, LINECNT the renderer's own count.

**Not done:** a test ROM; the van's guard for the street slot's walkers (M2VT's rule, outside this step); real hardware.

## M2LIM (2026-12-18): map 2's enemy bullets wait for room on their whole path; the bike counted in every slot: 0 over 16 on every course but one variant, too slow to ship; no test ROM

(Kept here as the record of branch m2lim, 4e06d36c, which is not merged: its rule was too slow to ship. Its tools are in
tools/v9k/m2lim/. The main thread's next step, M2SAF, takes another way for the bullets.)

Branch m2lim from main's 8d94ee9b: f3 d4e3a685, f6 84925ad6, cf8db021 (a RAM name), tools and this section after them
(clone W/m2lim, runs W/m2lim_runs; W = ~/msxports-work/v9k). The brief: build/archive/m2lim/BRIEF_m2lim.md (no line over
16 sprites on map 2 with M2APT's fix, whatever the timing); the report: build/archive/m2lim/m2lim.md. Base: main's
`make rom TAG=44` 4752f4b1d6490b6b10d43da53974df07aebf589d0a7f0491fa92e63297c5794f, D4 twin
88f094eb042b2a2d980f6ec328b71a2613dc9d544965553c742ec75101af65a4. The fix f6: TAG=44
fde80820386cca76d3904bdc2bc25e0d5aa436fd9864fa847ea0425930978f15 (the same after cf8db021), D4 twin
98756f8af24f6642107af4620bb92f35f7771130504ae7921fe3c3fe38cc234c. The control c6 (f6 with M2APT's control change,
gap_fx's `ex de,hl` a `nop`; not committed): f8e6cfcfc827ea3336cd4dea80ed4b20b9a91e1c48c071231e0c0df944bd4cf5, D4
1fbb73d3ed1998bcd27360be7527f6dec48bebc969279d372910b5c81b3a54d6. Earlier: f3 (d4e3a685) 717d87d9.../6ca34f3c...; f4 and
f5 not committed (their sources: W/m2lim_runs/*_f4.asm, *.asm_f5). Courses on lane b, each batch in a fresh openMSX 22.0
with tools/v9k/m2lim/lim_probe.tcl: m2s16's six (KRGF first, CLR, CLS, CLK, QUI, QUS), M2DTH's DGO (TAG=44), DST and DVN
(D4 twin), DVN's timing variants DVNS (the FS-A1ST, seed 43) and DVN61 (the death a tick later), CLS's timing variants
(m2c's replay RPS1, the FS-A1ST, seed 43, keys a tick later): f6v (f3's CLS keys), f6v2 (f6's own CLS keys); map 1's lane
(tools/v9k/m2apt/lane_m1.tcl); the pictures (tools/v9k/m2t45/pic45.tcl); the rule's time (tools/v9k/m2lim/lim_time.tcl).

The change (map 2 only; map 1 never runs it):
- FAR8 (bank 34, 5577 -> 6068 bytes, to B7B4h: 76 left under the Pico+ rule's B800h): j_vb_tick (map 2's every tick,
  after the enemies) enters ml_vb: it marks eb_tab's taken records (ML_SNP), runs vb_apt and the van's tick through
  fx_far, then ml_tick: each bullet of types 1-2 made this tick stays only with room on every line it will take (ml_rm),
  else its record's 12 bytes wait in ML_H (5, oldest first) and its record is freed. A waiting bullet is tried once a
  picture (ML_SEEN: v9_npic) in the first free record, as eb_fire would make it then, ML_CAP 30 ticks at most, then
  dropped (as the arcade drops a shot with its 20 records full); one made in the van's tick (a rider's) moves with the
  van while it waits. None waits at the round's opening, while RoboCop dies or at the van's clear: the list is emptied.
  ml_rm: no room while an entry the gate let in is not drawn yet (g_ref FFh in the picture of its decision), else four
  far calls: FAR24's ml_room (the span: the cell's 6 lines above to 21 below; for a bullet moving up or down, on to the
  window's edge it moves to, 128 lines at most; its cell and muzzle flash), FAR12's ml_pth1 (every line of its own path
  on the span; N, the bullets in flight moving up or down; ml_snc: the bullets made since the last picture, not among
  its objects, with their cells and flashes), FAR24's ml_room2 (the last picture's counts, RoboCop and his shots out as
  drawn and in by their room from his y, the motorcycle's room: g2_bkr), FAR12's ml_pr2 (room when every line stays
  within 16 less N, 1 at least; else ml_pair for each bullet in flight moving up or down: the lines it takes while it
  is within 16 lines of the tested one in the next 64 ticks (ML_KM), 8 more each side; then room when every line stays
  within 16).
- FAR12 (bank 38, 3675 -> 4579 bytes): the entries j_ml_pth1f and j_ml_pr2f at AF00h and AF03h (msx/equ.inc ml_pth1f,
  ml_pr2f), the code to B1E2h; 1565 bytes left under B800h.
- FAR24 (bank 50): ml_room, ml_room2 and their entries j_ml_room2f (BDFAh) and j_ml_roomf (BDFDh), 165 bytes left before
  them; g2_bkr (the gate's g2_ahc): the motorcycle ($05) while it lives, in the street slot or one of map 2's crowd
  slots (XS_B2's 9, XS_BB's 6), counts its room (g2c_c05) at its y, besides its entries in the last picture.
- RAM (map 2's: `tools/ramlint.py --free 2`): ML_NH C0A2h, ML_SK, ML_SNP (3), ML_H C0A7h-C0F6h, ML_T C0F7h-C0FBh,
  ML_SEEN C0FEh, ML_MSK C0FFh-C101h (the names there, LF_RAM, SBR, FR_R2, STY_PAGE, are maps 3-7's, the front's and the
  story's); tools/ramlint.py gives ML_* to map 2.

**Verified (V):**
- **V [M2LIM] the causes on main** (run v0, main's build on CLS and QUI: its logs and pictures byte-equal to M2APT's c4;
  tools/v9k/m2lim/lim_who.py). CLS ticks 3134, 3136, 3139 (18, 19, 18 on window lines 61, 64, 64): the window gunman $09
  (street slot E225h, 2), the gunman up high $1D (E24Eh, 2), 10-11 enemy bullets, the van's rider (VR_BLK D244h's class
  0 objects, 3-4; D26Dh 1). The rider (cur_slot 6, then 3) fires bursts straight across (type 2, direction 8, every 3
  ticks from y 607), which keep table y 50 (lines 51-66) for about 56 ticks. DVN 3132, 3135, 3138 (17): the same mix.
  QUI 1006, line 172 (17): $01 (C760h, 2), the motorcycle (E225h, 5), a lying $2B (C789h, 4), two $2B (2 each), RoboCop
  2: the motorcycle (record 67, made at 952 in the street slot) is no longer ahead and not yet drawn when records 46 and
  50 come. The control c1's DST (1214-1261, 17-19 on lines 153-184): the motorcycle in crowd slot C7B2h.
- **V [M2LIM] the builds before f6.** f3 (the bullet's first tick only; the motorcycle in every slot): 0 over 16 but DST
  (3884, 18: two bullets falling, direction 4, from the gunman at (1311, 626), into RoboCop's band). f4 (every bullet's
  whole path, counted by the bullets and by the gate): 18-24 % of the shots dropped, DST still 17 at 3669 (a character
  moving into a full band). f5 (its own path and where the bullets in flight meet it): CLR at 28.05 ticks/s against
  f3's 29.21.
- **V [M2LIM] lines over 16 on f6** (tools/v9k/m2tg/m2tg_over.py): 0 on KRGF, CLR, CLS, CLK, QUI, QUS, DGO, DST, DVN,
  DVNS, DVN61 (main: CLS 3, worst 19; DVN 3; QUI 1; QUS 1). DVN again alone in a fresh session: its pictures, logs and
  probe byte-equal to the first run's. The control c6: CLR, CLS, CLK, DST, DVN 0. CLS's variant f6v: 0.
- **V [M2LIM] the variant f6v2: 6 pictures over 16, not from the bullets.** Ticks 5045, 5065, 5637, 5654, 5687, 5701
  (17-18 on lines 152-156): $01 (C7B2h, 2-3), two $02 (E929h, E9A4h, 1-2), two $09 (C760h 1-3, E225h 3-4), two $1D
  (C789h, E24Eh, 1-3), RoboCop 2-3, the van's rider 1; bullets only at 5045 (2: 15 without them). The van's passengers 7
  and 8 (records 76, 77) came at 4944 and 5604, 201 and 200 pictures after the one before: M2VAN's deadlock guard (G2_PSW
  200 refused decisions, then a passenger comes; msx/v9k/v9gate.asm gk1). RoboCop stands at x 1340 from about tick 1500
  (the replayed keys no longer fit), his energy kept by the pilot; the van lives to the course's end (6261 ticks).
- **V [M2LIM] the pictures** (tools/v9k/m2van/m2van_lostpix.py; build/archive/m2lim/m2lim_cls_main.png, _cls_fix,
  _qui_main, _qui_fix): CLS 3130-3139, main's 3134, 3136, 3139 lose 70, 31 and 31 pixels (the window gunman's legs, x
  29-47, y 59-66), f6's 3131, 3134, 3137 none; QUI, main's 1006 loses 70 (x 21-30, y 172-184, a walker's leg beside the
  motorcycle), f6's 1003, 1005, 1007 none.
- **V [M2LIM] the round on f6:** 78 of 78 records taken or made on CLR, CLS, CLK, DST, DVN, DVNS and DVN61; STAGE CLEAR
  at CLR 3967, CLS 3875, CLK 2279, DST 4023, DVN 3967, DVNS 3907, DVN61 4031 (MAME 2082; main CLR 3919, CLS 3890, CLK
  2243). QUI and QUS (they end before the van): 45 made (main 48, f3 46), never 51, 55, 57, 58, 61-63, 68, 69 (main never
  58, 61-63, 68, 69). The control c6: 78 of 78 on CLR, CLS, CLK and DVN, clear at 3956, 3862, 2315 and 3951; on c6's
  DST the van never came (records 68-77 never made; the van's wait stranded the pilot, as f3's CLS). f6v: the van came
  but was never hurt (records 70-77 never made).
- **V [M2LIM] the cost in shots** (tools/v9k/m2lim/lim_cost.py; MAME makes every bullet at its shot): made, held at
  their tick, dropped: CLR 440, 40.7 %, 5.7 % (let in after 9.1 ticks on average, 30 at most); CLS 416, 36.1 %, 7.2 %;
  CLK 206, 47.1 %, 8.7 %; QUI 38, 47.4 %, 18.4 %; QUS 38, 50.0 %, 18.4 %; DGO 5, 1 held 29 ticks, none dropped; DST 432,
  32.6 %, 8.3 %; DVN 428, 35.3 %, 9.1 %; DVNS 421, 33.3 %, 10.7 %; DVN61 440, 33.4 %, 11.6 %; c6 CLR, CLS, CLK, DST, DVN
  7.3, 8.9, 7.7, 3.4, 9.2 % dropped; f6v 29.5 %, f6v2 40.6 % (RoboCop standing at the van). Mostly two shooters: the
  gunman up high at the street's end (direction 6 from (1437, 569); CLR 176 made, 64 held, 10 dropped) and the falling
  shots (direction 4 from (1311, 626); CLR 149, 64, 2). f3 dropped 2-6 %.
- **V [M2LIM] the cost in time** (tools/v9k/m2lim/lim_time.tcl and lim_time.py on f6's CLS, its pictures byte-equal to
  f6's run): the rule takes 1.7 ms a tick on average in ticks 1-1100, 3.3 ms in 1100-2600 and 5.0 ms in the van's fight
  (3000-3500), of a 34.4 ms tick (the interrupts taken meanwhile included); 156 ticks over 17 ms, 21 over 34 ms, the
  longest 84.5 ms (tick 1095, 5 room tests). Ticks 1083-1103 last 57-120 ms against main's 30-51 ms: a stutter.
  Pictures a tick on CLS: 0.604 against main's 0.645 (1-1100), 0.707 against 0.808 (1100-2600), 0.516 against 0.732
  (3000-3500), 0.582 against 0.692 (3500-4000); c6 the same (0.528 in 3000-3500); QUI 0.607 against 0.643. Ticks a
  second: CLR 29.09 (f3 29.21), CLS 29.10 (f3 29.04), CLK 28.57 (f3 28.83), QUI 27.50 (main 27.54).
- **V [M2LIM] where the time goes** (tools/v9k/m2lim/lim_parts.tcl, a mark at each part's entry, in
  W/m2lim_runs/lane_f6p.tcl on f6's CLS, its pictures byte-equal to f6's run): 1119 room tests and 2016 pairs in 4152
  ticks; a test takes 8.7 ms on average: FAR24's ml_room 0.73 ms (GWORK cleared, the cell and flash), FAR12's ml_pth1
  0.70 (its path, N) and ml_snc 1.14 (the picture's objects looked at, the bullets made since), g_lines 1.21 (the last
  picture's counts), g2_shs to g2_bkr 1.69 (RoboCop and his shots, their room), g2_bkr 0.34, the quick count 0.46, the
  pairs 1.68 (0.93 ms a pair), the last count 0.71. The worst tick (1095: 5 tests, 24 pairs) spent 49.2 ms in the pairs
  and 30 ms in the rest.
- **V [M2LIM] f3's time** (lim_time.tcl on f3's CLS, its pictures byte-equal to f3's run; it strands at the van's wait):
  the rule takes 0.9 ms a tick on average in ticks 1-1100, 1.5 ms in 1100-2600 and 1.3-1.5 ms after; 2 ticks over
  17 ms, none over 34 ms, the longest 19.1 ms (tick 1488, 4 tests); ticks over 60 ms 32, 13, 0 and 1 in the four
  stretches against main's 36, 16, 0 and 13.
- **V [M2LIM] the logs against main** (tools/v9k/m2apt/apt_tcmp.py): CLS's first difference at tick 75 (camxw), then 110
  (the gate's walker counts nw/ne: main 4/4, f6 3/3); QUI's at 79 (camxw), then 95. The rule's first hold: tick 343 on
  CLS, 603 on QUI.
- **V [M2LIM] map 1** (lane_m1.tcl's five courses on f6 against main's run W/m2gar_runs/f_m1): TLC's, I's and IS's files
  byte-equal (main's run no longer has TLC's 29 VRAM dumps), and none of m2lim's code runs on them; KRGF's and TLE's
  equal to 142.0170 s and 146.4079 s (map 2's first pictures at 142.0173 and 146.4082 s; ml_vb from 141.8832 and
  146.2741 s, in the round's change, with main's x_vb_tick), the other files of TLE's 111 dumps equal (main's run
  no longer has their VRAM files). W/nb1_runs/cmp_nb1.sh: as main's
  (W/m2gar_runs/cmp_nb1_f1.txt, W/m2apt_runs/cmp_nb1_m2apt_v4.txt) but in map 2's parts.
- **V [M2LIM] the checks** (f6 with cf8db021): `make rom TAG=44` fde80820..., `make test` 206 OK (16 skipped; renderlint
  PASS once ML_PIC became ML_SEEN: its picture pattern took far8's ml_t0 for a renderer routine), tools/banklint.py 0
  hits in 29 far units, `python3 -I tools/ramlint.py --m6 --m7` 0 new overlaps (204 and 206 known), zcost against
  W/main_logs/zc_new36/game_v9k_test44: banks 34, 38 and 50 only, "map 1 code differs at 0 bytes outside sites".

**Inferred (I):**
- **I [M2LIM]** the stutters and the fewer pictures are the rule's time (c6's equal rates rule out the timing's luck):
  about 7 ms a test that is the same for every test in a picture (the last picture's counts, RoboCop's room, the
  motorcycle's, the picture's objects: about 4.4 ms of it), and 0.93 ms a pair, stepped tick by tick (up to 64 ticks).
  Three cuts would bring the worst tick from 84 ms to about 10: the picture's part counted once a picture and kept
  (only the bullets let in since added), the pairs in a closed form (their first and last tick within 16 lines from
  their distance and relative speed, one division each, then the lines between), and two tests a tick at most (the
  others tried the next tick).
- **I [M2LIM]** the logs' first difference (camxw at 75) is the pictures' timing: before any hold, the rule's per-tick
  work moves the pictures, and the gate decides once a picture.
- **I [M2LIM]** f6v2's case is M2VAN's guard meeting a crowd that never thins (RoboCop standing, his energy kept, nobody
  killed for 200 pictures); a player who stands and survives at the van can see it. It needs a rule of its own (the
  passengers wait while the crowd stays, or the crowd's other queues wait while a passenger comes by the guard).

**Not done:** the three cuts above and their proof on every course and variant; the passengers'
guard; fewer drops (QUI and QUS 18 %); a test ROM; real hardware.

## M2FIN (2026-12-18): the van waits for the street's walkers in any slot, 1800 ticks at most; a waiting passenger's lines are his; the rule's time and shots not cut; no test ROM

(Kept here as the record of branch m2fin, ee362e75, which is not merged: it stands on m2lim's rule. Its tools are in
tools/v9k/m2fin/. Its items 1 and 2 are taken again on main by M2SAF.)

Branch m2fin from 5b312290 (m2lim's 4e06d36c with main's d4537b74, m2dor, merged; clone W/m2fin, runs W/m2fin_runs; W =
~/msxports-work/v9k). The brief: build/archive/m2fin/BRIEF_m2fin.md; the report: build/archive/m2fin/m2fin.md, the
picture sheets beside it (sheets/). Base b0 (5b312290 itself, built in W/m2fin_b0): `make rom TAG=44` and its D4 twin
built and run as the final build. Final build g6 (commits db083fd4 and 4819cf03): `make rom TAG=44`
5530c661e316b965f697f77a642f121086dc52a067e90fba5e2b3ef836e238bc, D4 twin
d005954b5c7cec9b53afdc67725b91e756bded98a7ad61082504d190035ccbf4; its control cg6 (gap_fx's `ex de,hl` a `nop`, m2apt's
control) fca71c1a79bb9499423f7c57ab34aae6a1ebc38ff8c4dd88d70483d6e5f89cfd, D4 twin
c8df1023faed501d14ea9e1115b544f1dce544d50806aaa8c0a8afef48206982. Courses, each batch in a fresh openMSX 22.0 (lanes a
and b, the FS-A1GT; CLS, QUS, DSTS, DVNS and the RPS1 replays the FS-A1ST): m2s16's six (tools/v9k/m2s16/lane_s16.tcl,
KRGF first, with tools/v9k/m2lim/lim_probe.tcl and lim_time.tcl: g6r); M2DTH's DGO on TAG=44 and DST, DSTS, DVN, DVNS,
DVN61 on the D4 twin (tools/v9k/m2dth/dth_lane.tcl, with tools/v9k/m2fin/pw_probe.tcl: g6all); CLS's timing variants
RPS1 with f6v's keys (W/m2lim_runs/cls3_keys_p1.txt: g6v; b0v the base) and f6v2's (cls6_keys_p1.txt: g6v2); the
control's CLR, CLS, CLK (cg6r) and DST, DVN (cg6dr); map 1's lane (tools/v9k/m2apt/lane_m1.tcl: m1g6); the pictures
(tools/v9k/m2t45/pic45.tcl: pic_g6_*, main's pic_main_*); tools/v9k/m2lim/lim_parts.tcl on CLS (g6p). Figures:
tools/v9k/m2tg/m2tg_over.py, tools/v9k/m2c/m2c_ana.py --records (MAME's m2n, m2q), tools/v9k/m2lim/lim_cost.py and
lim_time.py, tools/v9k/m2van/m2van_lostpix.py, and this step's tools/v9k/m2fin/*.py (over_ids, perm_part, van_own,
vanfight, pics_rate, parts).

The change:
- **The van's wait (item 1; msx/van.asm vt_set, FAR8's vt_wt, FAR24's vt_blq):** from T + 63 the van waits while a
  record of the street waits in its queue or apart, with no cap (vt_blq: those apart join the queue, g_join, then
  v9g_blog's test; map 1's et_wait keeps v9g_blog as it was), then while a street walker is on the window in any of map
  2's slots (vx2a over sl_blk, fo_blk, XS_B2, XS_BB), VAN_BLW (1800) ticks at most from T + 63. Before, vt_xs2c capped
  XS_B2's walkers only and v9g_blog counted the street slot (sl_blk) with no cap (M2DOR's DST: no van in 240 s).
- **The passengers' lines (item 2; FAR24's g2_kid, g2_pwo; FAR12's ml_pwt, ml_pwc; RAM ML_PW-ML_PWD C102h-C105h):** a
  van's passenger (records 70-77) refused room holds his own lines (his way out, his fall and his landing as g2_kid
  counts them, ML_PWT-ML_PWB on the window): from his first refusal no other head comes on them (g2_pwo in g2_go) and no
  grenade is thrown (ml_pwt frees a grenade made in this tick, type GR_FLY with +12 and +13 0, before it is drawn); from
  G2_PSB (30) refusals no enemy bullet whose lines take one comes either (ml_pwc in ml_pr2, ML_PWD). ML_PW is 3 at each
  refusal and one less a picture (FAR12's ml_pwt, called from FAR8's ml_t0 each map 2 tick): it lapses 2 pictures after
  the last refusal. The guard G2_PSW (refusals before he comes anyway) 200 -> 1000. db083fd4's step G2_PSR (RoboCop and
  his shots as drawn from 50 refusals) is gone: it let 4 passengers in over 16 on f6v2's keys (19 a line).
- **Room:** FAR8 6068 -> 6123 bytes (21 of 6144 free: vt_wt, the fx_far call in ml_t0); FAR12 4579 -> 4666 (1478 free:
  ml_pwt, ml_pwc's ML_PWD test, the entry j_ml_pwtf AF06h); FAR24 165 -> 59 bytes free before its entries (vt_blq,
  g2_pwo, g2_kid's lines, the entry j_vt_blqf BDF7h); FAR6 (93 free), FAR33 and the fixed code (16382 of 16384)
  unchanged.
- **Tried and dropped:** f7/f8 (the rule moved whole into FAR12: one bank call a tick, two room tests a tick, the pairs'
  meetings in closed form, the line loops from RAM; side branch m2fin-r12, 4f2e3468, off the fix list): pictures over
  16 on CLR 3, CLK 2, QUI/QUS 5, DST/DSTS 1, DVN/DVNS/DVN61 4, more shots held and dropped than f6 (CLR 56 % / 19 %),
  28.7 ms in its worst tick. g3 (bullets held from the first refusal): the van's fights dropped 31-39 % of their shots
  (b0 7-8 %); g4 (the hold narrowed to his lines over 16): 17.6-24.6 % and a 17 on CLK at 2048; g5 (grenades from the
  30th refusal too): 17 a line for two pictures on f6v2's keys (a grenade's lob over the passenger's lines).

**Verified (V):**
- **V [M2FIN] lines over 16** (m2tg_over.py; g6 / b0 / main d4537b74 (M2DOR's f2) / f6): KRGF, CLR, CLS, CLK, DGO, DST,
  DSTS, DVNS 0 on g6; QUI 5 and QUS 4 (17-19 a line at ticks 592-608) on g6 and 4/4 on b0, 0 on main and f6; DVN and
  DVN61 1 on g6 (17 at tick 1061 in the street), 0 on b0 and f6, 3 on main (3124-3128); b0 also CLR 3 and CLK 3
  (1103-1227) and DVNS 1 (1224). CLS with f6v's keys 0 on g6, with f6v2's keys 0 on g6 (f6 6, db083fd4's g1 8, worst
  19). The control cg6: CLR, CLS, CLK, DST 0, DVN 1 (the same tick 1061).
- **V [M2FIN] QUI's 592-608** (tools/v9k/m2fin/over_ids.py; line 172 at tick 600: 19): RoboCop 2, four $01 crowd walkers
  (XS_B2 C7B2h 4 and C8A8h 4, XS_BB 002Dh 4 and 0056h 2), the hostage's taker ($03, sl_blk) 2 and the hostage ($04,
  H_BLK) 1. At 584 (the pair made, on time: g_never) the line held 9, the walkers at 2 each; XS_BB 002Dh came at 588;
  the walkers' frames grew to 4 a line by 600. The street's queue let 14 records in at ticks 501-509 (k4f_log's E lines:
  13-17, 19, 20, 22-25, 27, 30, 31), the camera at x 768. The pictures (m2van_lostpix.py, sheets/pic_g6_qu2.png): 57,
  82, 252, 145 and 329 pixels lost at 592, 596, 600, 604, 608 on the walkers' and the pair's legs (lines 172-187);
  main's (pic_main_qu2.png) 0 lost at 594-608.
- **V [M2FIN] the van comes** (cr2_log's PH lines; ED_PH 1 the trigger T, 2 the van, 3 the clear): g6 CLR
  1202/3065/3922, CLS 1212/3075/3912, CLK 1202/1541/2342, DST 1228/3091/4031, DSTS 1228/3091/3964, DVN and DVN61
  1212/3075/3910, DVNS 1212/3075/3930, DGO and KRGF 1224/1288/2382, f6v2's keys 1217/3238 (the course's end at 6289
  first: the last passenger still waiting). DST's van at T + 63 + VAN_BLW (3091): at 3000 a $09 in the street slot
  (1349,735), a bald thrower in XS_B2 (1482,735) and one up high (1407,591), three doorway gunmen ($02) standing; main's
  DST had no van in 240 s. STAGE CLEAR (PH 3) beside main's and f6's: CLR 3922 (3866, 3967), CLS 3912 (3907, 3875), CLK
  2342 (2267, 2279), DST 4031 (none, 4023), DVN 3910 (3963, 3967); MAME 2082. The control: CLR 3943, CLS 3946, CLK 2376,
  DST 3990, DVN 3910.
- **V [M2FIN] f6v's keys strand the van, on the base too:** g6 and b0 (b0v) to the course's end (6343, 6352): ED_PH 1,
  three records in the street's queue (sp_q 3) refused room; on the window three bald throwers ($1D at (1407,591) up
  high, (1334,735), (1482,735)) and three doorway gunmen ($02 at (1455,559), (1231,607), (1311,607)), RoboCop standing
  at (1360,736) with no key. f6's van came at 3066 on those keys.
- **V [M2FIN] records** (m2c_ana --records): MAME's 78 all made on CLR, CLS, CLK, DST, DSTS, DVN and DVN61 (the port's
  62 through en_spawn); DVNS: record 66 ($01, the queue up high) never made on g6 (and g3; made on b0): queued at 1172
  behind 60 (in at 1214), then refused to the van's death (D1's end rule drops it), the slot up high (E24Eh) held from
  1300 to the round's end by a bald thrower ($1D variant 2 at (1407,591)) the pilot never shoots. QUI and QUS end (1118)
  before 41, 45, 46, 50, 51, 55, 57, 58, 61, 62, 63, 68 and 69 come (main's and f6's from 51: 51, 55, 57, 58, 61-63, 68,
  69).
- **V [M2FIN] the passengers** (pw_probe's K and G lines): on DST, DSTS, DVN, DVNS, DVN61 and the control's five courses
  all eight passengers came after a wait, none by the guard; refusals 60-133 a course, at most 14-26 in a row; f6v2's
  keys: 6 came after a wait, the 7th still waiting at the end (630 refusals in a row), none by the guard. Grenades not
  made while a passenger waited: 4-8 a course (DST 6, DSTS 7, DVN 6, DVNS 8, the control's CLR 8, CLS 8, CLK 4), 103 on
  f6v2's keys; each at a thrower's hand ((1407,536), (1483,680), (1334,680)) or where a thrower killed before his throw
  drops it (y 696). The part the player cannot clear on a passenger's way (perm_part.py: RoboCop's room and his shots'
  room, the van's own pictures as drawn, one passenger's way): 14-15 at most a line on g6's van fights (CLR, CLS, CLK,
  DST, DSTS, DVN, DVNS, f6v2's keys); 17 for a few pictures on g1 with f6v2's keys (tick 3629, line 155: the van's D244
  at 5).
- **V [M2FIN] the shots** (lim_cost.py; held share, mean wait in ticks, dropped share; f6's in brackets): CLR 39.2 %
  10.3 8.7 % (40.7 9.1 5.7), CLS 39.2 9.3 10.1 (36.1 8.9 7.2), CLK 50.0 11.6 18.4 (47.1 11.7 8.7), QUI 51.2 14.0 14.6
  (47.4 18.3 18.4), QUS 51.2 16.8 14.6 (50.0 18.0 18.4), DST 33.6 10.0 10.1 (32.6 10.1 8.3), DSTS 39.7 8.5 8.9, DVN 41.6
  9.1 10.2 (35.3 8.0 9.1), DVNS 42.8 8.1 10.3 (33.3 10.5 10.7), DVN61 41.6 9.1 10.2 (33.4 9.7 11.6); b0 CLR 43.3 9.5
  9.6, CLS 43.6 9.5 10.7, CLK 56.6 10.7 15.7, QUI and QUS 53.7 15.9 12.2. QUI's shooter at (1089,633) still loses 4 of
  his 8. In the van's fights (vanfight.py): CLR 4.0 %, CLS 13.8 %, CLK 11.5 % dropped (b0 7.2, 7.8, 7.3; f6 8.5, 9.2,
  10.3).
- **V [M2FIN] the time** (lim_time.py, pics_rate.py; CLS's stretches 1-1100, 1100-2600, 3000-3500, 3500-4000; main's
  f2r and f6's f6t/f6r beside): the rule's mean 1.72, 3.48, 5.29, 4.74 ms (f6 1.66, 3.27, 4.99, 3.70), its worst tick
  66.8 ms (1047; f6 84.5 at 1095); ticks over 60 ms 53, 50, 23, 26 (main 38, 25, 18, 15; f6 43, 28, 28, 18); the
  longest tick 116, 120, 93 ms in the last three (main 146, 147, 79); pictures a tick 0.582, 0.685, 0.500, 0.504 (main
  0.644, 0.811, 0.746, 0.678; f6 0.604, 0.707, 0.516, 0.582); ticks a second 29.62 (main 29.93, f6 29.74). QUI: the
  rule's mean 1.69 ms, worst 43.6; over 60 ms 59 (main 41, f6 36); pictures a tick 0.591 (main 0.628, f6 0.606); 29.59
  ticks a second (main 29.89). lim_parts (CLS, g6p): 1226 tests at 11.07 ms each (f6 1119 at 10.72): glines 1.26, shs
  1.77, snc 1.17, pairs 1.85 (0.93 ms each), room 0.74, pth1 0.71, final 0.75, quick 0.47, bkr 0.31.
- **V [M2FIN] the pictures** (m2van_lostpix.py, lost pixels in red): CLS 3131, 3135, 3139 0 lost (main's 3131, 3133,
  3135, 3137 0); QUI 1004, 1006 0 (main's 1003, 1006 0); QUI 592-608 as above.
- **V [M2FIN] map 1** (m1g6 against main's W/m2dor_runs/m1f2): TLC's 159 files, I's 7 and IS's 7 byte-equal; none of
  this step's code or the rule's runs on them (cov.txt: vt_wt, vt_blq, g2_pwo, g2_kid, ml_pwt, ml_pwc 0); KRGF's logs
  equal to 146.45 s, TLE's to 150.50 s (map 2 from 141.87 and 146.26 s); W/nb1_runs/cmp_nb1.sh's output as main's
  (W/m2dor_runs/cmp_nb1_m2dor.txt) but in map 2's parts (TLE's play 2, KRGF's lines after its first 3340). zcost against
  W/main_logs/zc_new37/game_v9k_test44: banks 34 (FAR8), 38 (FAR12), 50 (FAR24) differ, "map 1 code differs at 0 bytes
  outside sites, map 2's page 0, the set-up's tables and vmap".
- **V [M2FIN] the checks:** `make rom TAG=44` and its D4 twin build; `make test` 208 OK (16 skipped); banklint 0 hits in
  29 far units; `python3 -I tools/ramlint.py --m6 --m7` 0 new overlaps (204 and 206 known); renderlint PASS.

**Inferred (I):**
- **I [M2FIN]** QUI's case is the gate's, not the passengers' or the bullets': walkers let in below the window count
  nothing on it (g2_cspan) and walkers on it count as drawn, so 14 records let in off the window at 501-509 and the
  camera's way down bring four walkers onto the lower street's lines, where their frames grow by 2 a line each and the
  hostage's pair comes on time (never held, its room ahead counted by g2_ahc only for heads the gate decides). On f6
  (m2lim without m2dor) the same records came at the same ticks with none over 16: m2dor's doorway thugs (24, 25 and 29
  on the lower street since M2DOR) and m2lim's holds together change who stands there. A fix belongs to the gate: count
  a walker on the window by its pictures' most at its y (its reserve), and a walker let in below the window against the
  lines it will take when the camera arrives.
- **I [M2FIN]** DVN's 1061 is a bullet fired with room (1042) whose path walkers let in later cross (the gate counts the
  bullets as drawn): the base's mix on another timing (b0's CLR/CLK 1103-1227, DVNS 1224), changed here only by the
  cycles m2fin's code adds to each tick.
- **I [M2FIN]** no deadlock remains but the one the guard covers: everything on a passenger's way but RoboCop's room and
  his shots', the van's own pictures and his own way is cleared by the player or leaves (the bullets fly off, the
  walkers walk on, the passengers already out are shot); those three came to 17 once (g1), so the guard stays at 1000
  refusals (about two minutes of pictures), never reached on the courses (at most 630 in a row).
- **I [M2FIN]** f6v's strand is D1's rule (the street's backlog with no cap) meeting a pilot who stops shooting: a
  player who shoots the throwers and gunmen lets the queue in and the van comes. A cap on the backlog for the van would
  end it without the player; that is the main thread's decision (D1).
- **I [M2FIN]** the same on real hardware: the waits and the grenades' rule are the CPU's own logic.

**Not done:** item 3 (the rule's time: worst tick 66.8 ms against the 10 ms target; more ticks over 60 ms than main's +
2 in every stretch; pictures a tick 67-90 % of main's on CLS, 94 % on QUI); item 4 (shots: CLK and two of the van's three
fights drop more than f6, QUI 14.6 % against the 9 % target); QUI's and QUS's 592-608 and DVN's 1061 (the base's);
DVNS's record 66; a test ROM; real hardware.

## BN1 (2026-12-18): the bonus round's pictures for the V9990, exact to the arcade but for 12 shades of the targets; the data and their proof; no test ROM

Branch bn1 from main's 13e62ac2 (clone W/bn1, runs W/bn1_runs; W = ~/msxports-work/v9k). The design and the parts:
docs/V9990_BONUS_PLAN.md, sections 2-4. The brief, the report, the table of the changes between the screens
(transitions.md) and the preview sheet: build/archive/bn1/. Step bn2 writes the code that shows them.

- tools/v9k/bn1/mkv9bonus.py (`make v9bonus`, run by the V9990 `rom` target): the set, the 68000's program and MAME's
  palette -> build/v9k/bonus/: the patterns (ZX0), the tables and v9bonus.inc, whose header documents every byte and
  every line where the palettes may change. tools/mkrom.py --blobtail lays them in the tails of banks 222, 216, 227 and
  224.
- tools/v9k/bn1/bn1.lua: MAME's round frame by frame (RAM, palettes, sprite buffer, snapshots, the random word as the
  spawners read it), from map 2's end or at once, with no player, a bot, a random one, one who holds his locks, or given
  keys.
- tools/v9k/bn1/p1model.py: the V9990's P1 picture drawn from the ROM's packed files, against MAME's. rules.py: the
  round's rules, against MAME's RAM, and the sprites a line. sheet.py: the preview. tests/test_bn1.py: 7 tests (11 s),
  each shown to fail on a wrong byte of the data it covers.

**Verified (V):**
- **V [BN1] the picture:** the model, drawn from the packed files, against MAME's snapshot of every frame that has one
  in twelve runs, 5 bits a channel: 25,599 frames (20,151 of the shooting, 3,871 with the lock box in its six shown
  sizes). 0 pixels differ but for: the 12 listed colours of the targets; the lock box beyond the range, where our text
  rows stand closer than the arcade's; a burst on TIME OVER's first frame, below. In every frame the palettes' changes
  fell on another line of their allowed ranges.
- **V [BN1] the colours:** the range, the gun, the flash, the burst, the crosshair, the lock's greens and every text are
  exact. The targets have 23 colours and black: 12 changes to the nearest (V.cost: CIELAB, the hue weighted), dE 11.9 at
  most (2 pixels of a window figure), 5.7 averaged over the poses' changed pixels, 2.9 for the one that covers the most
  (25,28,28 -> 24,27,27). Every one stays a blue-grey beside its own.
- **V [BN1] the order, front to back:** the text layer (the scope's frame, HITS and its digits), the crosshair's lines
  and the lock box in one colour, the gun, the targets and the bursts from the last slot to slot 0, the range. The HITS
  box is in the range. Seen with the lines over the digits (run F, +350 to +1394), the label (+327 to +1402) and the
  frame's ticks.
- **V [BN1] nothing is clipped:** the gun and the carts end at the arcade's line 215 by their own cells; the lock box's
  large sizes go on over the black rows, behind the texts.
- **V [BN1] the lock box:** squares of 8, 8, 16, 32 with 24, 32, 40 and 48 px each way round (cx - 1, cy - 1) for the
  frames 0-6 ($173C6's third tree); size 6 at the lock's first beep, one less every 4 frames, down to 1: frame 0 is
  never reached. The squares from 16 up lack their first corner's pixel.
- **V [BN1] the cycles:** TARGET takes $13724's palettes (0, 2, 4, 6, 5, 0, 2, 4) at every 4th frame, red first at +287.
  PERFECT SHOOTER! has its own (2, 4, 0, 2, 4, 6, 5, 0), every 8th frame, white first. With the maximum at 60 POWER
  shows 7 cells and ends 1 pixel short. No screen change fades.
- **V [BN1] the rules in Python** equal MAME's RAM on every frame of 13 runs (27,226 frames: the 15 slots' state,
  family, frame, place, lock and hit, the crosshair, the gun, the box, the hits): the bot, six random players, three who
  hold their locks, the tour, no player. Attack held for 48 frames fires again (read_inputs, $18A2), as msx/input.asm
  has it.
- **V [BN1] the sprites a line:** 15 at most, whatever the player does and the random bytes give: the line 1, the lock
  box 2, the gun firing 4, four near carts 8 (rules.py bound(): every spawn's worst choice at every tick, every target
  alive, each counted as itself or as its burst, whichever has more). 20,000 random rounds of six kinds of players (44.6
  million frames): 15 on 4 frames, 13 or fewer on the others; 61 sprites in all at most. The first pieces passed it: 19
  on lines 180-198, four near carts, the gun and the box's edges (64 frames of 6.7 million). The middle of the box's
  edges went into layer A: every edge lies 8 k lines from the crosshair's line, so the line's own cells serve.
- **V [BN1] the lines of the changes** (the same rounds): the plates and the window figures end at our line 113, the
  carts begin at 126, the gun at 158, the bursts end at 191; so no entry is written while a pixel uses it.
- **V [BN1] the ROM's room:** 20,940 bytes in four tails that held 0: V9BT 5,154 (1,984 left in bank 222), V9B1 6,062
  (804 in 216), V9B2 6,781 (136 in 227), V9B3 2,943 (3,855 in 224). `make rom V9K_ROM=1 D4=1 TAG=53` with the data
  differs from test ROM 53's D4 build in those bytes only. VRAM: 5,120, 15,360 and 22,528 bytes of patterns.

**Inferred (I):**
- **I [BN1]** the same picture on the real V9990: the model follows openMSX's rules for P1 (tools/v9990screen.py) and
  the datasheet's limits (16 sprites a line, 125 in all), not a real chip.

**Known differences from the arcade:** the 12 shades; our text rows (HI and 1UP on one row, TARGET, POWER and TIME on
one: the MSX2 edition's layout, approved); TIME OVER's first frame, which still has the last shooting picture's
sprites: the letters' two whites take entries 6 and 7 of bank 0 from the burst, so a burst alive on that very frame (run
G; 18 of 240 simulated rounds) shows its two palest colours, cream and peach, as white for 17 ms. Everything else of
that frame is exact.

**Left:** the code (bn2), the test ROM (bnt54).

## BN2 (2026-12-18): map 2's end leads into the shooting bonus round, played on the V9990 as the arcade's; no test ROM

Branch bn2 from main's 13e62ac2 with bn1's 160a3a78 merged (clone W/bn2, runs W/bn2_runs; W = ~/msxports-work/v9k). The
brief, the report and the picture sheets: build/archive/bn2/. The plan: docs/V9990_BONUS_PLAN.md. Step bnt54 makes the test
ROM.

- **msx/v9k/v9bflow.asm** (FAR34): the way in from map 2's end (fb_go) and out to the name entry or the front (fb_end), the
  test builds' 3 key (fb_d4). The round is the restart's front mode 3, as in the MSX2 edition, through a restart of its own
  (fb_rs): the sound's RAM goes through it, no snd_init (fl_rs's takes 93 ms twice: the text would have come late).
- **msx/v9k/v9bonus.asm** (included by msx/far9.asm, FAR9): the two texts, the data's loader in the intro text's frames, the
  round's interrupt routine, the pictures. The sprite table's code and the interrupt routine run from RAM.
- **msx/far9.asm**: the rules as they were. The MSX2 drawing is out of V9K builds; the MSX2 half is line by line the
  released one (tests/test_bn2.py). In the V9K half only: the rating's texts in $1A806's order, the gun's own sound row, the
  tune's speed.
- **tools/v9k/bn2/mkbnsfx.py** (run by the Makefile's v9inc): the round's four sounds from `make sfx`'s capture ->
  build/v9k/bonus/bnf1.bin, bnf2.bin (the tails of banks 25 and 214) and sfx_tabv.inc (the effects' table with four rows
  changed: V9K builds only).
- **tools/v9k/bn2/**: bn2.tcl and bnqueue.tcl (runs on a fresh machine), bnrun.tcl and bnrun.py (a MAME run's stick and
  random bytes put into the ROM, every step's state, table and picture compared), bnshot.tcl and shot.py (a frame as the
  screen shows it, line by line), bntext.py (the texts by frame), bnfront.tcl (the front after the round), bnsame.tcl/.py
  (two builds frame by frame), bntick.tcl (a game by tick), bnports.tcl (every port and register written), bnsnd.tcl/.py
  (each sound heard), bntune.tcl/.py (the tune by tick). tests/test_bn2.py: 9 tests, each shown to fail.

**Verified (V):**
- **V [BN2] the way in:** map 2's clear text's last frame, 10 black frames, then the bonus text a character a frame: all 54
  on the arcade's own frames (MAME 10502 on). The text stays 96 frames, as the other rounds' (the user, 2026-11-18; the
  arcade's 32). Then 2 black frames, the score alone for 2, the range without its texts for 1, the first whole picture, as
  MAME. The energy, its maximum, the score and the lives are carried in.
- **V [BN2] the rules and the pictures:** 20 whole rounds on the final code, 60,812 steps (an arcade frame each), against
  MAME's with the same stick and random bytes: no player, the bot, three random players, one who holds his locks, the tour,
  all targets hit, the refill; on an FS-A1GT with an OPL4 and an FS-A1ST without one. Four of them by play from the power-on
  (map 1, map 2, the round), two of these on the product build itself; two with the stick's moves as keys pressed. The
  rules' state: 0 steps differ. What the V9990 holds behind every picture (its patterns, both layers' names, the sprite
  table, the palette and R#13 on four lines) is bn1's model's: 0 of 60,812 pictures differ. 930 pictures as the screen shows
  them, pixel by pixel against MAME's snapshots: nothing but bn1's 12 listed colours.
- **V [BN2] 60 pictures a second:** a picture is made in 0.97-1.28 ms, 5.3 at most, and ready at line 244 of 262 at the
  latest (the round's first; 232 after it, with an OPL4; 141 on the FS-A1ST): none late in 60,812. 4.2-4.3 % of the
  V9990's frames show no new picture, as the arcade's 57.44 Hz on a 59.92 Hz screen must.
- **V [BN2] the writes:** names, sprites and scrolls in the blank (the rows done 16 lines after the VI, 34 before the
  picture), no palette byte on a line of the picture but on entries not shown there, R#6 05h only, the scrolls 0, no write of
  P#2, no read of the VRAM. The round's first picture writes its last 450 bytes of names during lines 0-15, for rows 19-25
  (130 lines ahead of the beam).
- **V [BN2] the sprites:** 13 a line at most in those rounds, 53 entries; bn1's bound over every round there can be is 15.
- **V [BN2] the sounds:** $0F, $0C, $23 and $2B were silent or missing rows in the MSX2 edition's table but $0F. All four
  are heard, with an OPL4 and without: each request matches its samples in a recording of the effects' channel (0.97 at
  the median), 18 ms after it as every effect, at the arcade's steps plus one. The requests' counts and steps are MAME's.
  $03 is silence in the arcade too.
- **V [BN2] the tune $3A speeds up in the arcade:** its sequencer's tick is 16.56 ms for 19 s, then shorter from bar to
  bar, 9.1 ms at the end (MAME's capture), so that it ends with TIME 0. Both engines play a tune at one speed: on the SCC it
  ended 5 s after TIME OVER, on an OPL4 it ran 15 % quick at first. b9_tmp now sets their step by TIME: within 48 ms of the
  arcade's tick for tick all along, its end 24 ms from it, on both. The MSX2 edition has the fault.
- **V [BN2] the rating:** the arcade's $1A806 shows text 7 from 100 %, text 8 from 50 %, else text 9. msx/far9.asm had the
  first and the last swapped since the MSX2 edition: "Excellent" for nothing hit. Right here; the MSX2 edition has the fault.
- **V [BN2] after the round:** the name entry with a record, else the front, as test ROM 53 after map 2: 340 instants over
  84 s compared with main's build; the play's time (it now has the round's seconds) and free counters' phases are all that
  differs. A new game then is a first game: 1,900 ticks of map 1, 4,124 frames, 38 pictures, 0 differences shown. No key at
  all from map 2's end on: the round, the name entry, the front and its demo run for 177 s. A cheat build's F5 ends the
  round at once, in the shooting and in the results.
- **V [BN2] maps 1 and 2:** map 2 from the power-on to its clear text's last frame equals main's build in 3,086 frames (the
  V9990's memory, registers and palette, the RAM, the time). zcost against test ROM 44 (W/main_logs/zc_new38): 0 bytes of
  their code; what differs is the six tails, FAR9, four rows of the effects' table and, in FAR34, 6 bytes of fl_go (the
  hook) and 246 new ones at its end.
- **V [BN2] the room:** the fixed code 0 bytes more (2 free). FAR9 8,102 of 8,192; FAR34 8,182 of 8,192; the sound bank the
  same size; the tails of banks 25 (5,056 bytes) and 214 (4,210) besides bn1's four. 255 of 256 banks hold data, as before.

**Inferred (I):**
- **I [BN2]** the same on a real V9990: the writes follow the datasheet's rules above, but only openMSX was seen. The
  sounds were measured, not listened to.

**Known differences from the arcade:**
- bn1's: 12 shades of the targets, the text rows' places (the MSX2 edition's layout), and on TIME OVER's first picture a
  burst's two palest shades white for 17 ms.
- The lock box goes behind the texts of our rows 0, 25 and 26, which stand closer than the arcade's.
- The texts: one white (the arcade's second, 3 levels darker, is the first), the phase of the cursor's and of 1UP's blink,
  the intro text's 96 frames. The attack in its first 13 characters adds up to 5 black frames: the data is still loading.
- One effect at a time on the SCC's slot: the lock's beep is on another voice in the arcade, here it cuts the gun's and
  they alternate. $23 is cut at 0.64 s of 0.94. At full scale $2B stays 8.7 dB and $23 1.7 dB under the arcade's balance.
- After the rating the game ends as after map 2 in test ROM 53: round 4 does not exist yet.

**Left:** the test ROM (bnt54). For the MSX2 edition, if a 1.0.2 comes: the rating's order and the tune's speed.

## BNT54 (2026-12-18): test ROM 54, the shooting bonus round, and its play check; test ROM 54 (sent at 12:10)

Test ROM 54 and its two cheat twins (F5; F5 with invulnerability), built from main's 69fc7f8a in a fresh clone (W/m2t48). The
report, the checksums and the picture sheets: build/archive/bnt54/.

- **tools/v9k/m2t54/mknotes54.py:** the notes. From this test ROM on they say what the ROM is and what is new in it; they no
  longer carry every earlier list.
- **tools/v9k/bnt54/play54.tcl:** a bot that plays the round with the real cursor keys and SPACE.
- **tools/v9k/bnt54/clear54.tcl:** round 2 from the 2 key to its real end (m2c's clear pilot: the van's fight, its eight men, no
  F5), then the round with that bot, its results, the rating, the name entry and the front, in one run.

**Verified (V):**
- **V [BNT54] the build:** the fresh clone and main give the same plain ROM; `make test` 222 OK (7 skipped).
- **V [BNT54] rounds 1 and 2 are test ROM 53's:** the two D4 ROMs differ in 12 banks. Six hold the round's data (bytes that were 0). The
  others: FAR9 (the round), four rows of the effects' table, the 3 key in FAR2 (35 bytes; the rest of the bank moved by them), map 2's
  way out in FAR34, and the test number (5 bytes in two banks).
- **V [BNT54] round 2 finished by play leads into the round,** on the FS-A1GT and the FS-A1ST (both with an OPL4): STAGE CLEAR, the text,
  its 20,000 points, the round's text 4.5 s after the clear, the round, the results, "Excellent!", the name entry with 59,500 and
  59,800 points, BEST PLAYERS, the attract, the title. bn2's runs by play had ended the maps by F5 or its poke.
- **V [BNT54] the other runs:**

| Run | Machine | Result |
|---|---|---|
| The 3 key, the bot | FS-A1GT, OPL4 | 40 of 40: PERFECT SHOOTER!, 20,000 points, POWER's most 40 to 60 |
| The 3 key, the bot for a third of the round | FS-A1GT, OPL4 | 5 of 35: 14 %, 2,800 points, "Too bad."; no record, the front |
| The F5 ROM: F5 in round 1, round 2 and the round | FS-A1GT, OPL4 | 30,300 points and 31 of 40 energy come in; then the name entry |
| The invulnerable F5 ROM, the bot | FS-A1ST, no OPL4 | 31 of 37: 83 %, 16,600 points, "Not too bad."; TIME runs to 00 |
| No key for 150 s | FS-A1ST, no OPL4 | the attract goes round |
| The reset in the middle of the round | FS-A1GT, OPL4 | the front, and a new game plays round 1 |

- **V [BNT54] more hits than targets is the arcade's:** 38 of 37 gave 100 %. At TIME OVER a target still bursting goes off
  "presented" ($13348) though its hit counts; $133B2 holds the percent at 100, as s21 does.
- **V [BNT54] the story plays before the 3 key's round:** the key is read 12.8 s after START, and the attack does not skip the story. A
  first run that let the key go at 5 s started round 1. The notes say so.

**Inferred (I):**
- **I [BNT54]** round 2's clear comes 7 ticks later than in the same course on test ROM 53 (4,187 against 4,180) because the 3 key's
  code moves the start of play by 0.1 ms: the first difference is the camera of one drawn picture, at tick 293.

**Left:** the user's test. Nobody has listened to the round yet, and no real V9990 has run it.

## JY1 (2026-12-18): map 4, the junk yard, measured in the arcade, and what the port's rules cut there; no ROM change, no test ROM

Map 4's first step (docs/V9990_MAP4_PLAN.md): the arcade's round 4 in MAME, for the steps that convert its pictures and draw it here, and the
rules of msx/ compared with it. The reports, the sheets and every script's printed result: build/archive/jy1/ (arcade.md, rules.md,
sheets/, out/). The captures: W/jy1_runs/mame, 277 MB. The port was not run: what it does is read in the code (main's ea284cb9).

- **tools/mamewalk_map4.lua, tools/v9k/map4.mk:** the pilot and its runs, `make -f Makefile -f tools/v9k/map4.mk v9cap4 v9cap4q v9cap4x
  V9M4OUT=<folder>`:
  - j4n the clear walk with the arrest, j4q every enemy alive, j4h the high way, j4s the sniper and weapon 3, j4c held by the claws, j4b the
    other boss order, j4x the end with the others alive, j4p a slab punched on the conveyor, j4w weapon 3's five aims, j4f his punch at a
    magnet and at a press;
  - j4d1-j4d5 the deaths, j4go a game over, j4o the opening, j4r the bonus round into round 4, j4e round 4 into round 5.
- **tools/v9k/jy1/:** the measures. jycom.py reads a run and jyproof.py proves it; one script a question: jymap, jydepth, jyobjs, jycells,
  jycolours, jybanks, jylines, jyblines, jypress, jyboss, jybelt, jyhits, jytimes, jysound, jyscreens, jysheets. jyext.lua records the screens'
  changes frame by frame, passkeys.py replays a run's keys.
- **tests/test_jy1.py:** the belts' cells and steps, the sniper's fireball made of weapon 3's cells, and what his punch reaches and a touch
  costs by type, from the program's data alone (with a build tree); a byte changed is noticed. The Python tests: 227 OK (23 skipped for want
  of a full build in this clone).

**Verified (V):**
- **V [JY1] the proof:** both layers, the sprite lists and the text drawn by our scripts give MAME's picture back in every pixel of 1,712 of
  1,920 snapshots over sixteen runs. The others are the black first tick or a HUD character caught while it changed. All 62 spawn records are
  taken.
- **V [JY1] the layers:** a front and a back that moves a quarter of it, in x and y, and every sprite in front of both. No cell and no palette
  entry changes in play. The one write is the arrest's talk box (224 x 112, the window's lines 0-107). 561 front and 217 back patterns of 8 x 8:
  24,896 bytes raw. 88 colours; one bank of 15 for both layers loses a mean dE of 1.7-3.7 by stretch.
- **V [JY1] the sprites' colours:** map 2's three banks hold them as on map 2, but for palettes 1 (the lift, the boss's vehicles), 2 (the rollers,
  the tracks) and 14 (the presses). In the scenery's bank these three lose 3.1-6.5 and the scenery 2.8-4.9.
- **V [JY1] the cells:** 349 new ones of 16 x 16, 44,672 bytes raw, with the hit flash made at run time as map 2's; 721, 92,288 bytes, with the
  green ones stored. 856 of 1,176 (cell, palette) pairs are in maps 1 and 2's sets.
- **V [JY1] the lines** (% of the ticks with a line over 16, counted in pixels; the most on a line):

| Where | The clear walk | Every enemy alive | Who |
|---|---|---|---|
| The boss's arena | 48.8 (31) | 86.1 (31); 36 while a vehicle blows up | two vehicles of 112 x 144 with their arms and claws; without them 0 and 1.9 |
| The pit | 11.3 (22) | 46.4 (22) | two presses in front of him; with their gantry in the front layer 0.3 and 4.9 % of the ticks with a press in view, from 7.7 and 33.0 |
| The lift | 0 (10) | 29.4 (28) | thugs $01 and $2B, chainsaw men |
| The rest | 0-2.1 (18) | 1.9-33.6 (23) | the crowd |

- **V [JY1] the arena stands still:** the camera does not move there, and no tick of any run moves both vehicles (1 px, every second tick or every
  tick, at most).
- **V [JY1] the depth:** he is in front of the lift, the magnets, the vehicles, the arms and both claws, and behind the presses, the slabs, the
  explosions and the bullets (MAME's own pixels).
- **V [JY1] the time:** 28.5 ticks a second, 2 late passes in 4,446 ticks; with every enemy alive 21.3-25.7 for some 5 s. The boss point at tick
  1465, the vehicles at 1528, the last one gone at 4023, STAGE CLEAR at 4077, the arresting man at 4236, the end at 4446 (156.0 s).
- **V [JY1] a death keeps the world:** after the continue he stands where he fell, and every enemy, grenade and machine goes on from its place.
- **V [JY1] two sounds do not exist here:** $26 (a slab's bounce) and $0E (the claws' grip). Their captures are in build/mame/sfx.
- **V [JY1] two rules were never ported** (docs/ARCADE_ANALYSIS.md, "The belts" and $12):
  - the conveyor (ground cell $8C) carries RoboCop 1 px a tick to the right and the enemies 2; here it is a floor. Map 5 has one too;
  - his punch knocks a slab away from him, with no damage and no points; here it breaks it, for 600.
- **V [JY1] his fist and the touches are wrong in three more places** (REA's tables by type, MAME; the ledger's "Armour", $08, $22):
  - it never reaches a press or a magnet in the arcade (punch_ok $4CF6); here it breaks them, for 2,000 and 1,000 points;
  - it kills a jet-pack trooper in the arcade, whose own touch takes 1 of his 2; here his record has TF_NOPUNCH and a loss of 99;
  - a vehicle loses 1 at each touch of its body; here nothing.
  Every other number of msx/far6.asm's records for map 4 (losses, knock-backs, bounces, points, margins, boxes) is the arcade's
  (tools/v9k/jy1/jyhits.py).
- **V [JY1] the port's caps on map 4:** one enemy on the street and one up high at a time. The arcade has more than two at once in 57 % of the
  clear walk's ticks and 78 % with everyone alive, 12 and 16 at most. At the boss point the port drops whoever waits or is out of the view. It
  draws two explosions at most; the arcade has seven.
- **V [JY1] faults in the rules as written,** in the MSX2 edition too (far12, boss4, press and pground_far are its files, byte for byte):
  - the arrest's clock (msx/far12.asm AR_*) counts VBLs where the arcade counts ticks of two: STAGE CLEAR 2.65 s instead of 5.54, the jingle
    cut, the talk at twice the speed;
  - the vehicles' voice $4D at 48, 112 and 240 instead of 80, 144 and 272 ticks;
  - the claws' 800 points missing at a vehicle's death (3,400 for a whole group);
  - his shots of weapons 0 and 1 pass the presses, which stop them in the arcade.
- **V [JY1] eleven corrections made for map 2 are behind `st_map` 2 tests** and map 4 does not have them (rules.md section 3).

**Inferred (I):**
- **I [JY1] the arena:** front and back in one layer (45 colours, dE 1.7) and the bodies in the other. With the upper street's crowd alive the
  arms must go there too, or the waiting rule holds somebody: without the bodies 72.9 % of its ticks are still over 16.
- **I [JY1] the round can stay on STAGE CLEAR:** the arresting man waits for the street slot (msx/far12.asm ar_s3). An enemy alive in it when
  the last vehicle goes, with the keys off, holds the end for as long as he stays. Read, not run; the MSX2 edition has the same code.
- **I [JY1] the boss set's RAM:** the tile cache's bookkeeping (tc_get) writes there on map 4, as it did into the van's (M2Y's V); its switch is
  one of the eleven.
- **I [JY1]** map 4's cells pack to some 16 KB at map 2's rate.

**The old documents.** docs/ARCADE_ANALYSIS.md is corrected in fourteen places (marked JY1). Two others stay as history:
- docs/FULL_PORT_PLAN.md is wrong where it puts the claws in front of him (3467, 3502, 3620, 3641) and the lift's platform (356);
- docs/dossiers/F7t2_map4_rest.md 4.1 is wrong that one punch breaks a press.

For analysis/main_68k.sym, when it is next written:
- 4b74: "his punch damages them too" is so for $11 and $13 only: $12 hops away; $17, $18, $1A, $20 and $21 are out of its reach ($4CF6).
- 55aa punch_slab: type $12 under his fist: +$31 bit 1, and bit 2 the side away from him; no damage.
- 18308 player_belt: player_move_by's tail: x += the signed byte of player_belt_steps by $FFB255's low nibble, if $FFB255 is negative.
- 18374 player_belt_steps: 14 signed bytes: $C +1, $D -1, else 0.
- 788c obj_belt: obj_after's landing on a cell $8C adds 2 to x, on $8D takes 2.

**For the MSX2 edition, if a 1.0.2 comes:** the arrest's clock, the arresting man's wait, the conveyor, his punch (the slab, the presses, the
magnets, the troopers), the troopers' and the vehicles' own loss at a touch, the vehicles' voice and the claws' points.

**Left:** not measured are the difficulties other than Normal and player 2's turn. How many enemies the 16 sprites a line hold back, and for how long, is for the gate's step, by its replay on these runs' object traces.

## JY2 (2026-12-18): 20 banks free for the next maps; round 4 runs from the bonus round's end to its own clear, undrawn yet; no test ROM

Branch jy2 from main's af035183 (clone W/jy2, runs W/jy2_runs; W = ~/msxports-work/v9k). The brief, the survey engine.md (where a
map plugs in, the V9990's memory, the turbo R's RAM, the load's time, how map 4's data should be kept) and the report:
build/archive/jy2/. The room's figures: docs/ROM_BUDGET.md. What the arcade does there: step jy1's (build/archive/jy1/).

- **The room** (3de8fde0): the V9958 pictures that this edition never shows went out, 21 banks. One of them now holds FAR35.
- **msx/v9k/v9map4.asm** (FAR35, bank 14, a far bank among the blobs; 692 bytes): the way in from the bonus round (r4_in: the
  V9990 set up as at the front's end, the text, the restart), the 4 key's text, the round's points and the game's end, map 4's own
  sites in page 0, the two empty layers, a new life's closing, STAGE CLEAR in the arrest.
- **The set:** map 4 takes map 2's patterns, cells and palette until its own are in the ROM. Both layers are black. What map 2's
  set holds is drawn: RoboCop, his shots, the thugs, the explosions, the HUD, the shutters.
- **The shared rules, in V9K builds only:** the V9958's jobs of the lift, the presses, the magnets and the dialogue box return at
  once; the boss's clock does not wait for a V9938 set-up (msx/boss4.asm), so the vehicles come 63 ticks after the boss point, as
  the arcade's; the enemies in the street's queue then come into the fight (up to 8; the records past it, the sniper's call and a
  parked actor are dropped at the boss point, as in the MSX2 edition); the arm and the claws let his shots through, as the arcade's.
- **The arrest** (msx/far12.asm): with an enemy alive in the street slot the arresting man waited for it for ever, RoboCop's keys
  off. That enemy now goes to slot 1, or leaves when it is taken too. Nobody new comes in the arrest. The MSX2 edition has the
  same code.
- **The hostage's pair** (map 4's records 54 and 55), two faults of this edition's own, found by a course that clears the street:
  - It never came. msx/far6.asm tyq_m2 (m2h) looked up the map's number in place of the taker's type, so his record made one of
    map 3's slabs (its sound $45 was in the logs) and the hostage waited for ever. Now tyq_tk loads the type. The same slip on
    map 2 (a taker's record while its 15 crowd slots are busy) is mended with the same two bytes.
  - With the pair alive for 4 s the game crashed. Every restart copies the front's layer to C700h-CAFFh after the RAM's clear
    (msx/v9k/v9boot.asm v9b_fv), and the second pair's byte (h_rec2, C8E0h) was zeroed for map 2 only: its CAh became a second
    hostage at the taker's second turn. Now the slots' set-up zeroes h_rec2 to m3_pp on maps 3-7 (msx/far7.asm x_si_h2).
- **The tile cache's books are off on map 4** (r4_tg, as map 2's M2Y): the boss set lives in their RAM, and a motorcycle that
  comes into the fight would write over it.
- **tools/v9k/jy2/:** r4pilot.tcl (round 4's courses by keys, every object's type, place and state a tick), r4ports.tcl (every
  V9990 and V9938 port), ramown.tcl/.py (who writes, or reads, each byte of RAM), r4new.tcl/.py (a new game after round 4 against
  a first one), r4arrest.tcl, r4bike.tcl (the two faults above made to happen), fvread.tcl (the bytes under the front's layer that
  a round reads before it writes them), mapend.tcl (F5 for a build without it: the product's), roomwatch.tcl (the mapper),
  segs.tcl (the RAM's segments), sprhead.py, bankdiff.py.
  tests/test_jy2.py: 19 tests, each shown to fail.

**Verified (V):**
- **V [JY2] the way in:** the rating over, the bonus round goes to black, then "Gangsters in junk yard. Mop them up, ROBOCOP."
  typed a character a frame, the opening, READY?. The first character comes 19 VBLs after the $01 that ends the tune (the
  arcade's: 16 frames; about 38 ms late). The score, the lives, the energy and its maximum come in (20,000 points, 60 of 60 in the
  run). The 4 key gives the same.
- **V [JY2] the round's courses,** each from START to its end with no hang. Both machines: the same state of RoboCop and of every
  object on every tick.

| Course | Ticks | FS-A1GT | FS-A1ST |
|---|---|---|---|
| The way most players go, the right vehicle first, to the texts and the front | 2,583 | yes | yes |
| The left vehicle first | 3,130 | yes | yes |
| 157 ticks still, then the left vehicle first (another crowd) | 3,250 | yes | yes |
| The street cleared on the way: the hostage's pair comes, he is shot, she runs | 4,499 | yes | yes |
| No shot from the lift to the boss: the pair alive at the boss point and in the fight | 3,921 | yes | yes |
| The pair passed by, alive until he leaves | 4,412 | yes | yes |
| A death beside the pair, the return, then the clear | 4,587 | yes | yes |
| The high way: the presses, the lift, the girders, the magnets, the boss point | 2,482 | yes | yes |
| A death on the street, high up, under a press, in the fight, each with the return | 786, 2,261, 555, 1,983 | yes | yes |
| No shot: punches only | 2,638 | yes | yes |
| No key | 8,396 (287 s) | yes | 5,947 (202 s) |

- **V [JY2] every enemy of the round's list was met alive** in these courses: each type and variant of its 62 records. The lift, the
  presses, the rollers and the magnets have their own lines in the log.
- **V [JY2] the pair is drawn:** the taker, the hostage, the HELP bubble, his green hit, her run (map 2's set holds them).
- **V [JY2] against the arcade:** the boss point comes at tick 1,509 of the first course (MAME's pilot, another course: 1,465).
  The lift's rides are MAME's tick by tick.
- **V [JY2] the end:** STAGE CLEAR and its jingle, the arrest's steps, the closing, "Super! Robocop!", 30,000 points, "Protect the
  innocent.", then the record's name entry (RD 04) or the front, as test ROM 54 had them after the bonus round. A game over on
  round 4: GAME OVER, the name entry, the front.
- **V [JY2] the arrest with an enemy alive:** the build before the correction stood still for 30 s in the arrest's state 3. Now
  the round ends at tick 2,582 with one enemy there, with both slots taken, and with RoboCop killed in the arrest (a life less, the
  arrest goes on), and at 4,499 with the taker and his hostage there.
- **V [JY2] a motorcycle in the fight:** before, its held slots wrote 110 bytes into the tables on the street and none in the
  fight; now none at all. The fault itself was not seen in this edition: the change is a precaution.
- **V [JY2] a new game after round 4's real clear is a first game:** round 1, 1,783 ticks, and round 2, 1,500 ticks, RoboCop and
  every enemy (round 1 again on the last build). Test ROM 54's own first games part into kinds by the moment of START (3 on round
  1, 6 on round 2 in 74 games).
  Round 1's game is one of them; of 13 games of round 2, 12 are, and one is another mix of the same three differences.
- **V [JY2] after a whole game** (F5 through rounds 1, 2 and the bonus round) round 4 is the 4 key's, tick by tick, the
  pair's course too.
- **V [JY2] the product's own ROM** (`make rom TAG=44`, no D4, no cheats): a whole game from the power-on, rounds 1 and 2 ended by
  mapend.tcl, the bonus round run to its end with no key, round 4 played to its clear, its texts and the front. On the FS-A1GT
  2,583 ticks, on the FS-A1ST 4,499 with the pair: 0 differ from the 4 key's. With no key for 240 s its front and demos are
  test ROM 54's: 13,751 frames, 0 differences in the time, the V9990's memory, its registers and its palette; in the RAM only a
  return address on the stack (code that moved) and the test builds' clock.
- **V [JY2] without an OPL4** (both machines): the clear, the pair, the high way and a death in the fight, each on to the front: the
  ticks are those with an OPL4. Only the arrest, whose clock counts VBLs, ends a tick earlier (2,582, 4,498).
- **V [JY2] rounds 1, 2 and the bonus round are test ROM 54's:** the bonus round truly played, 5,404 frames, 0 differences (the
  time, the V9990's memory, its registers, its palette). Round 1, 4,241 frames: 17 in the closing of his death come up to 68 us
  apart. Round 2, 4,144: 2 come up to 41 us apart, while the set loads. The pictures of those frames are equal (40 of 40, 16 of
  16). zcost: 0 bytes of map 1's code.
- **V [JY2] the room:** a build whose empty banks are filled with a marker, and the mapper watched: 0 maps of them in round 1, in
  round 2 whole, in the bonus round, in round 4's clear and high courses, in the name entry and the front; the same ticks as the
  normal build.
- **V [JY2] the V9990's rules in round 4** (both machines): P1 only (no write of R#6), no P#2, no register write with the
  interrupts on or while a command runs, the scrolls in range. VRAM is read only by the shutters (3,564 bytes of names, as on map
  2). The clear's course and the pair's.
- **V [JY2] the V9938 draws nothing in round 4:** of its registers only R#15 and R#19 are written (the sound's), and the test
  builds' monitor's.
- **V [JY2] the RAM:** every byte written on map 4 has one owner but those that both sides write by design (ramown.py names them:
  seven variables, two fields of the taker's, the tile cache's books at the round's start). No byte under the front's layer is
  read before the round writes it, in 12 courses (fvread.tcl: it named 3 on the build before).
- **V [JY2] the RAM free on map 4:** tools/ramlint.py has 0 new overlaps. Its --free 4:8 list offered the presses' 22 bytes and
  h_rec2, tk_new and m3_tkf, which map 4 uses: mended, with two tests. The list now, 783 bytes in 9 runs (C760h-C8DFh is the
  longest, 384), against every write of three courses: none is written but C16Fh-C176h, cleared by the round's set-up.
- **V [JY2] the mapper:** 13 segments (1-3, 5-7, 9-15) are never touched on either machine, in round 4 either: filled with two
  patterns, 0 bytes changed from the title to the front after the clear, and the play was the same to 0.1 ms.

**Inferred (I):**
- **I [JY2]** the same on a real V9990: only openMSX was seen.
- **I [JY2]** round 4's pace with its pictures: today the two layers send nothing.
- **I [JY2]** map 5: its RB_SAV (C8C0h-C8E8h) lies over h_rec2 and tk_new, which the pairs' step reads on every map. The step that
  brings map 5 must part them.

**Left for map 4's next steps** (the arcade's side: build/archive/jy1/arcade.md and rules.md):
- Its own set: patterns, cells, the palette, the scenes, both layers. Its sites and its scene check already have their place
  (r4_set, page 0's m4skc).
- Not drawn: the lift's platform, the presses, the magnets, the rollers, the vehicles with their arms, claws and riders, the
  arresting man, the dialogue box, and every type that map 2's set does not hold. Their rules run; r4pilot.tcl logs their places.
- The crowd: one enemy on the street and one up high at a time (the arcade: 16 at most). So the pair comes only when nobody else
  holds the street; in the arcade it is there before the boss. With a gate of its own, $29 gets a place of his own too.
- m3_tkf stays 0 on map 4 (map 2's first solids tick): the rule that leaves a crate out where a line holds more than 16 sprites
  has no hysteresis there yet.
- The rules that jy1 found different: the arrest twice as fast, the voice $4D 32 ticks early, the sounds $26 and $0E, the
  conveyor, his punch on slabs, presses and magnets, two explosions at most, ten corrections still behind map 2's tests.
- About 97 store keys go in after the text, in black. Map 4's own set will have its own count.
- Known, left as it is (map 2 is closed): at round 2's first tick two bytes of the front's layer (m3_pc, m3_pp) are taken for a
  broken crate and its pickup. The two writes fall at C298h and C26Ah, in the V9958's mirror table, which nothing reads (V: the
  readers of C200h-C2FFh listed over 84 s of round 2). The layer's bytes at m3_tkf and m3_fli (C8E2h, C8E3h) are 0
  today, as round 2's first tick needs them: a change in msx/v9k/v9front.asm before its offset 1E7h can move others there.

## JY3 (2026-12-18): map 4's pictures as the V9990's data, with a model that draws from them; no ROM change, no test ROM

Map 4's third step (docs/V9990_MAP4_PLAN.md): both layers, every sprite, the colours, the HUD's bands and the arena, in build/v9k/game4. The reports, outside
the repository: build/archive/jy3/ (format.md: every byte; pictures.md: the figures; previews/: sixteen pairs "arcade | V9990").

- **`make -f Makefile -f tools/v9k/map4.mk v9game4`** (32 s) makes everything from the arcade's set, jy1's captures and maps 1 and 2's data.
- **tools/v9k/jy3/:** mkv9map4.py writes the files; jy3_layers, jy3_bank0 (the scenes' fit), jy3_sprites, jy3_press, jy3_car, jy3_hud and jy3_arena make their parts; jy3com reads
  the sources.
- **The model, v9pic4.py:** the V9990's picture of a moment (a run and a tick, or a json of the camera and the objects) from the files alone, read as the engine reads
  them. jy3_proof.py compares it with the arcade, jy3_lines.py counts the sprites a line, jy3_pair.py draws the pairs.
- **tests/test_jy3.py:** 15 tests of the form, without numpy (skipped without a build tree).

**Verified (V):**
- **V [JY3] the proof:** 1,940 moments of sixteen runs, 105 million pixels: none missing, none out of place, none of another object. 1,118 pixels are the same object's in
  another entry (one a bullet, and one tick of his flash). In the arena 6,729 moments: one with 5 pixels wrong (a grenade across a vehicle's body and arm).
- **V [JY3] the size:** 108,627 bytes packed, 13.3 banks: the head 48,540 (1,241 records), 623 own cells 26,049, the layers' patterns 16,079 (834 front, 154 back), the arena's
  12,749, the tile maps 3,151 (10,456 raw), the arena's names 2,059.
- **V [JY3] the colours:** mean dE of the scenery A 4.6, B 4.1, C 4.6, D 4.4, E 4.2, F 3.2, G 2.7 (jy1's forecasts 4.9, 4.3, 4.6, 4.3, 3.9, 2.9, 2.8); the machines 3.8 to 7.0, the presses
  the most; RoboCop 2.3-3.1, the crowd 2.7-6.5.
- **V [JY3] four scenes of bank 0,** by the camera's x alone: 256, 1000, 1520, 1792. No pixel of the window changes at a cut, in any run (map 2's cuts: 12, 3,300 and 9,100).
- **V [JY3] banks 1 to 3 are map 2's but for three entries of bank 1:** two browns for palette 11 at 4 and 8, and white at 10 for weapon 3's fire. All 45 entries are in use.
- **V [JY3] the top HUD group's part 1 is in bank 0 on map 4** (entries 14 and 15): no scenery needs them on the window's lines 0-33, and bank 1's two are worn by people up
  on the girders.
- **V [JY3] the lines,** % of the ticks with a line over 16 and no gate (the most on a line): A 12.3 (21), B 6.3 (21), C 7.1 (25), D 9.6 (21), E 13.6 (30), F 4.0 (20), G 5.5 (27). With whole
  presses and covers B had 39; with the vehicles' arms as sprites G had 23.5.
- **V [JY3] RoboCop jumps into the HUD's lines:** from a press at its top (y 662) his head reaches window line 21, where bank 2 holds the HUD's colours until line 45. His pieces of bank 2 that start above it
  go through a map of 16 bytes to bank 1 (M4_TMAP): at most 2 in a picture, one new copy a tick. With it, over every tick of the sixteen runs, one thing is left in a band's colour: the sign below.
- **V [JY3] a press by height:** four small records by formulas of y hold only what its gantry, in the front layer, leaves visible: at most 5 sprites a line, no cover of its own.
- **V [JY3] the arena:** layer A holds the vehicle that moves with its arm and claws (868 of 896 patterns), layer B the scenery with the one at rest (253 of 512). The claws
  move at nearly every tick and stand open only 10 % of the time: no set of names alone can show them, so they are put together in a box of 64 x 40 dots of patterns.
- **V [JY3] the arena never asks for the street's keys** (20,189 ticks of seven runs), whose rows its patterns take: 14 in A and 8 in B, the plan's numbers the other way round.
- **V [JY3] the hit flash by remap** gives another of the three greens to 2 pixels in 10,000; most in the motorcycle (68 % of its own) and the taker (25 %).

**Inferred (I):**
- **I [JY3] the box's price:** five copies, 4.8 to 6.2 ms of commands a picture, from the costs a dot of section 3.3 of the map's plan. Not measured.
- **I [JY3] if the arena's crowd is too small with the gate:** the still vehicle's arm in layer B too takes the quiet walk from 24 % of its ticks over 16 to 4, for about 660
  patterns in B (11 rows; it has 8) and some 3 ms more a picture.
- **I [JY3]** the bigger losses cannot be seen as another hue at play's distance: judged by eye on sixteen pairs, at three times the size.

**Known differences:** the farthest bluish houses on the horizon and the sky's dither take the sky's one colour; one crate's yellow frame is cream; the presses, the lift's tower and the
concrete have fewer shades. A pickup's ITEM sign at the window's left edge while the lift rises takes the bottom HUD band's
colours (7 ticks of j4s, 85 pixels).

## JY5 (2026-12-18): map 4's rules as the arcade's: the whole crowd with its gate, the explosions, the conveyor, the punch, the arrest, the points, two sounds; no test ROM

Map 4's fifth step (docs/V9990_MAP4_PLAN.md). What the old rules cut, and what became of each row: build/archive/jy1/rules.md, its last section. The brief, the interface for
the drawing and the report: build/archive/jy5/ (outside the repository).

- **The crowd:** map 2's 15 places (`XS_B2`, `XS_BB`) beside the two old ones, the hostage in `H_BLK`, the four riders in `R_BLK`, the arresting man in `AR_BLK`. Any type in any
  place. Nobody is dropped, parked or sent away; the vehicles wait until nobody waits.
- **The gate** (msx/v9k/v9gate4.asm, FAR36): every second tick, the head of each queue comes in when no line of its room reaches 16 with the last picture's counts (`LINECNT`:
  everything the V9990 was given), those let in but not on the window yet, the slabs that fall, RoboCop's jump and his place on the street while he is over it, and the bodies in the
  air where they come down. Never held: the throwers on their ledges, the slabs, the motorcycle. After 30 refusals the growth is left out; after 125 he comes whatever the count.
- **Where he comes in:** at his record's place while it lies 264-311 px from the view's left edge or 9-56 px left of it; else at the edge he was to come from, where there is ground
  on his record's level; else at the other one; else down on the street. The sniper waits for his girder.
- **Map 4's own type bank, FAR40** (msx/far40.asm): msx/far6.asm, msx/solids.asm and the rest built a second time with `J4B` 1. `FAR6` stays test ROM 54's.
- **The places in the RAM copies:** `r4_on` puts 15 places into page 1's copy on map 4 and takes them back on the others; `r4_ram` puts ten into RAM2, RAM3 and the overlay after every
  copy. No shared code asks for the map's number.
- **The explosions:** a table of eight (`EX4`), stepped at the tick's start: picture 1 for a tick, 2 to 6 for two each.
- **The sounds $26 and $0E** (blob R4S, 2 banks; tools/v9k/jy5/mkr4sfx.py), as step bn2 made the bonus round's.
- **tools/v9k/jy5/:** r4sync.tcl plays a MAME run's keys on the port, r5cmp.py compares the two tick by tick (r5gren.py the grenades, r5obj.py the machines, booms.py the
  explosions, r5end.py the arrest); g4_replay.py chooses the gate on the arcade's runs, r4crowd.tcl, r4pics.tcl and r5pics.py measure it in the game, r4nogate.tcl opens it; r12code.py
  compares the code of rounds 1 and 2 with test ROM 54's, r12same.tcl and .py their play; r4hooks.tcl and .py the places put and taken back; g4ram.tcl who touches them.
- **tests/test_jy5.py:** 12 tests.

**Verified (V):**
@@V@@

**Inferred (I):**
- **I [JY5] real machines:** the rules write no V9990 and no OPL4 register of their own; the gate's time is the R800's, which openMSX models.
- **I [JY5] a destroyed press's four explosions** are from the code ($5102) alone: no MAME run destroys one.

**Lessons for the next map:**
- **A crowd's gate makes time a rule.** It decides once a picture, so a few instructions more a tick change who comes in, with no rule changed. Round 2 parted from test ROM 54 at tick 254 by one
  test for the slots' number. Code that a closed map runs must keep its bytes: a later map's rules go into a bank of its own or into the RAM copies on that map alone.
- **`CG_HLD` (CB93h) is read on every map:** with bit 0 or 1 set the lift stands still (msx/lift_far.asm `x_lift_go`). A loop of the gate lay over it, and jy7's box lies there.
- **A run's first machine in an openMSX session starts some 5 us later** than the next ones: a comparison to the microsecond needs a short run before it.

**Known differences:**
@@D@@

## JY6 (2026-12-18): map 4's machines drawn: the presses, the lift, the rollers, the magnets, the slabs, weapon 3's shots, the sniper's fireball; a faster loop for every object of the map; no test ROM

Map 4's sixth step (docs/V9990_MAP4_PLAN.md), plugged into step jy4's hooks; the pictures are step jy3's, the rules step jy5's. The report, outside the repository:
build/archive/jy6/ (report.md; sheets/).

- **msx/v9k/v9mach4.asm (FAR38):** `m6_set` lays its page 0 parts (M4_R6, 192Ah-1AE2h; M4_R6B, 12E0h-13F3h) over map 4's page 0 at the set's load: the hooks `H4_L4`, `SH`, `EB`,
  `LIFT`, `L3`, `L1`, `END`, `COL`, `VBL`, `RND` and the loops of every picture. The objects' formulas stay in the bank and are called (`fx_far`) only when there is something
  near the window.
- **A press** (`PRS`, states 1-4): `M4_PMID`, `M4_PCAP`, `M4_PROD`, `M4_PCOL` by jy3's formulas of its y. **Its gantry's covering cells:** at `H4_END` every entry of the table
  behind the presses marks the places of the gantry (17 each) that its 16 x 16 dots touch; each marked place gets its cell, right behind the presses in the table, the rest moved on.
- **A press destroyed** (state 5): its ten columns of names without the gantry (`m4_nop0`, `m4_nop1`: 136 bytes) go into layer A's ring in the blank of the first picture without
  it; a column that scrolls in later is made without it (`H4_COL`).
- **The slabs $12** leave the crowd's list 1 and are drawn in list 4. **Weapon 3's shots** (codes 48 on, by direction and age): two bytes of map 1's drawer of his shots
  leave them to `f6_w3`. **The fireball** (bullet type 3): its age from the tick it was made in (a byte a bullet), its flash four ticks where it was made.
- **The records' loop, `h6_pr`,** for every object of map 4 (RoboCop, the crowd, the shots, the solids, the machines): map 4's copy of `pr_1` (msx/v9k/v9r.asm) jumps to it. It clips
  first, then looks the slot up and writes the entry itself. What has the green of a hit's flash or RoboCop's head in the top HUD band (`G_ON`), and a table nearly full, still
  take the old loop. Maps 1, 2 and the bonus round have their own copy of page 0: nothing changes there.
- **The depth,** front to back: the explosions and HELP; the slabs; the presses; the covering cells; his shots; the bullets and the fireball; RoboCop; the lift; the grenades and
  the rollers; the motorcycles; the crowd and the magnets; the solids.
- **RAM:** what lasts between pictures lies in the objects' marks of the other maps (`OBJB`, `OBJT`, `OBJI`: 3000h-309Bh, 30C0h-30EFh), which map 4 does not make. A step that
  wants those marks on map 4 must move it. 1C20h-1C3Fh only within a picture.
- **tools/v9k/jy6/:** jy6run.tcl records every picture of a run (the objects as drawn, the rules' bytes, the table, the slots, the lines' counts) with frames at every Nth one;
  jy6walks.tcl has the machines' courses; jy6chk.py checks the machines against the rules' bytes, their order, the table, the covering cells and the counts, and compares the
  frames with jy3's model (`--over`: who stands on the lines past 16).
- **tests/test_jy6.py:** 15 tests (10 need numpy): the facts of other files that the code counts on; the gantries' grid, the records' words and a destroyed press's names against the
  model; the checker itself: a right picture passes, seven wrong ones are each reported.

**Verified (V):**
- **V [JY6] the proof** on the merged ROM of the four steps (a3dd72a7: jy4's drawer with the quick HUD, jy5's last gate, jy7's arena): eleven courses on the turbo R (FS-A1GT; three on
  the FS-A1ST): 20,594 pictures, no machine missing, late, too many or at a wrong depth, every entry, cell, bank and line count right. 1,829 frames at every Nth picture equal jy3's
  model in every pixel; of 980 V9990 frames in a row (the presses ridden, the lift, the street, presses destroyed) 970 do, and none goes back to an older picture. The other ten show one
  picture whose table was full (below). The HUD's own squares (step jy4's) and the boss's arena (step jy7's) are left out. The same courses passed before, without the gate (23,535
  pictures, 1,751 frames), with its first form (19,696 and 1,741) and with the old loop (21,973 and 1,618).
- **V [JY6] the table's 125 entries** were all taken in one picture of those 20,594 (the lift going down, nobody shot, camera 1332): the last in it, half a crate, was not shown for ten
  frames. In the courses that shoot (high, clear) the table holds 103 at most.
- **V [JY6] what the courses show:** every number of the presses (114; the 115th is empty), the rollers and weapon 3 (30); the magnets at x 487, 711 and 1239; the lift from y 616 to
  744; the fireball's nine directions, six ages where the window lets it live so long; the presses destroyed at rest, rising and coming down, then a death, then a new game: whole
  again.
- **V [JY6] no tear where a press goes:** its names are in while the beam is at least 69 lines above their rows.
- **V [JY6] the covering cells:** 15 in a picture at most, 7 on a line (the two gantries' top rows).
- **V [JY6] the machines' sprites a line,** most: the two presses 10 (one 5), the slabs 9 (three at once, 3 each), the rollers 4, the fireball with its flash 4, the magnets 4, weapon
  3's ball 3, the lift 2. Alone with the HUD (5-8) they pass 16 only where three slabs fall together by the press at x 919 (17-19): 23 pictures of the 20,594, 5-7 in a row.
- **V [JY6] the lines over 16:** with step jy5's gate 233 of the 20,594 pictures (1.1 %), the most 29 (nobody shot, at the lift; 24 in the shot course); without it 849 of 23,535 (3.6 %),
  the most 28.
- **V [JY6] the time** (turbo R, the interrupts taken out): a piece whose cell is in its slot costs 54 us in `h6_pr`, 96 in the old loop; one off the window 14 for 55; one with a new
  cell 510 (the wait for the copy before it is most of it); a record's look-up 30; a covering cell 81 for 250. The machines' hooks take 0.7 ms of a picture (median),
  7.8 ms (95 %), 13.8 at most. Where the presses are ridden a picture comes every 39 ms, with the old loop 57, without any machine 35; in the shot course there 49, 73 and 38.
- **V [JY6] the round's pace on the merged ROM** (FS-A1GT): the course that rides both presses holds 28.5-30.2 ticks a second everywhere past the opening, a picture every 35-61 ms but at
  cameras 512-639 (90) and 1024-1151 (109). The shot course falls to 28.2 and 26.8 at cameras 1024-1151 and 1152-1279 (a picture every 90 and 144 ms, of which its build 22 and 33: the
  rules take the rest).
- **V [JY6] maps 1, 2 and the bonus round:** the ROM with and without this file differs in one bank (FAR38's), which only map 4's set enters.
- **V [JY6] the arcade's order** (jy1's recordings): an explosion stands in front of a press on 238 ticks and behind it on 115, over the slabs always; the slabs stand in front of
  the press at x 919 on 650 ticks, behind it on 343; an enemy stands in front of a magnet on 1,572 ticks, behind it on 106. The port always takes the first.
- **V [JY6] the arcade's rollers** are two counters: the second one is a frame on in 1,313 ticks of 1,787, two in 344, none in 130. The port's is always one frame on.

**Inferred (I):**
- **I [JY6] the second roller's distance** is the time between the two spawns, 74 ticks in most runs (75, 77 and 195 seen), 5 a frame: a slower player would see another.
- **I [JY6] real machines:** the order and the number of the writes follow jy4's path; nothing here waits for the V9990 in a way of its own.

**Known differences:** the rollers' distance and the explosions', slabs' and magnets' order above; the pillars of the press at x 919, which lose their top 16 lines while the three slabs
fall past them behind the HUD's lines (5-7 pictures, about a quarter of a second: 18 on a line, none of them the crowd's).

**For a later step, if wanted:** the gate could also hold a head back while the last picture's table has over some 120 entries: then it would never be full.
