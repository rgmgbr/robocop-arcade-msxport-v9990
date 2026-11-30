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
