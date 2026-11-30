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

## The steps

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
