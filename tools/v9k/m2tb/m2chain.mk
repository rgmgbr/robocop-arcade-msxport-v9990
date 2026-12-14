ifndef M2CHAINMK_IN
M2CHAINMK_IN := 1
# tools/v9k/m2tb/m2chain.mk (m2tb, 2026-12-14): map 2's data chain as make targets. The Makefile includes it after
# tools/v9k/map2.mk, whose variables (V9CAP2, V9CAP2Q, V9M2, M2B_RUNS, D2S_RUNS, V9M2F) and targets (v9cap2, v9cap2q,
# v9map2, v9m2f, v9game2) it uses. With it a fresh clone's `make rom` makes every file the V9990 build reads for map 2
# (docs/V9990_PLAN.md, M2TB), in this order:
#   1. MAME runs m2n and m2q (map2.mk's v9cap2 and v9cap2q, about 94 and 70 emulated seconds, capped): build/v9k/mame2;
#   2. map 2's layers (map2.mk's v9map2: tools/v9k/v9layers.py and the snapshot check): build/v9k/map2;
#   3. m2b's parts that d2s and m2f read (build/v9k/m2b_runs): l1l4 (the cells and classes, the layers, the bands, the
#      ROM), synth's L4t, l2l3's cells and fits, the sprites' census and d2s's four fits (M2TB_FITS); m2b's previews,
#      figures and other fits are not the ROM's (build/archive/m2b/m2b.md section 7 makes them);
#   4. d2s (build/v9k/d2s_runs): bank 0, the sprites, the refit, the carry-over, the arena;
#   5. m2f (map2.mk's v9m2f): build/v9k/map2_m2f;
#   6. the van (tools/v9k/m2j2/mkv9van.py): build/v9k/game2/v9van.bin and m2j2.inc; then map2.mk's v9game2 as before
#      (tools/v9k/m2d/mkv9map2.py, which also reads tools/v9k/m2pf3/p3_keys.json, m2i3_hud.py, v9p2), which runs at
#      every build.
# Steps 1-5 follow map 1's capture's rule (K3f): each is made when a file it makes is missing or older than the data
# before it; no tool is among their prerequisites, so the main clone and a build snapshot restored and touched
# (build/archive/handoff/HANDOFF_NOTEBOOK.md, section 3 step 13) never run them again. After an edit of one of their
# tools: `make v9m2chain` makes steps 2-5 again (`make v9cap2 v9cap2q` remakes step 1's MAME runs). The van (6) has its
# tools among its prerequisites: an edit of mkv9van.py remakes it. The files only steps 4-5 read (m2b's run folders,
# d2s's sprites and refit) are .SECONDARY: a build tree without them (the snapshot holds only d2s's bank0, carry and
# arena) stays up to date while the files after them are newer than the data before them. Map 1's data that steps 3-5
# read (build/v9k/map1 and map 1's MAME capture; m2f also build/conv/enemies_spr.inc) are order-only prerequisites: made
# first when missing, their times never remake map 2's. (m2mk) Map 1's v9game needs m2f's sprites2.npz, so m2f comes
# before it (before m2mk m2f waited for v9game: a cycle that stopped a fresh clone's build in v9game).
# absolute run folders: m2b_l4t.py links L4t's layers.npz and layers.json to l1l4's (os.symlink of M2B_RUNS's path; a
# relative one gives broken links)
M2TB_ENV = V9K_MAP=2 M2B_RUNS="$(abspath $(M2B_RUNS))" D2S_RUNS="$(abspath $(D2S_RUNS))"
M2TB_FITS = T1_2b_k00_generic_map_f02,T1_3b_k00_generic_map_f02,T1_2b_k00_generic_F,T1_3b_k00_generic_F
M2TB_M2B = $(M2B_RUNS)/m2b.stamp
M2TB_D2S = $(addprefix $(D2S_RUNS)/,bank0.npz carry.json arena.npz)
M2TB_M2F = $(addprefix $(V9M2F)/,fit.npz hud_swaps.json car.npz sprites2.npz)
M2TB_VAN = $(BUILD)/v9k/game2/v9van.bin
M2TB_CAPS = $(V9CAP2)/v9cap.stamp $(V9CAP2Q)/v9cap.stamp

.PHONY: v9m2chain
.SECONDARY: $(M2TB_M2B) $(D2S_RUNS)/refit.json

# 2. map 2's layers, by a rule on the file the later steps read (map2.mk's stamp rule has the converters among its
# prerequisites: it stays for `make v9win2`)
$(V9M2)/layers.npz: $(M2TB_CAPS)
	$(MAKE) --no-print-directory v9map2

# 3. m2b's parts in build/archive/m2b/m2b.md section 7's order, only those d2s and m2f read: of the sprites' 99 fits
# the four d2s reads, l2l3fit without its L2h and L2t variants, no l1l4_lines (lines.json: the previews' only)
$(M2TB_M2B): $(V9M2)/layers.npz $(M2TB_CAPS) | images $(V9M1)/v9map1.stamp
	@mkdir -p $(M2B_RUNS)
	$(M2TB_ENV) $(VPYTHON) -I tools/v9k/m2b/l1l4/l1l4common.py
	$(M2TB_ENV) $(VPYTHON) -I tools/v9k/m2b/l1l4/l1l4_layers.py
	$(M2TB_ENV) $(VPYTHON) -I tools/v9k/m2b/l1l4/l1l4_bands.py
	$(M2TB_ENV) $(VPYTHON) -I tools/v9k/m2b/l1l4/l1l4_rom.py
	rm -rf $(M2B_RUNS)/synth/l4t
	$(M2TB_ENV) $(VPYTHON) -I tools/v9k/m2b/synth/m2b_l4t.py $(abspath $(M2B_RUNS))/synth/l4t
	$(M2TB_ENV) $(VPYTHON) -I tools/v9k/m2b/l2l3/l2l3cells.py
	$(M2TB_ENV) $(VPYTHON) -I tools/v9k/m2b/l2l3/l2l3fit.py
	$(M2TB_ENV) $(VPYTHON) -I tools/v9k/m2b/sprites/m2bspr_census.py $(M2B_RUNS)/sprites
	$(M2TB_ENV) M2BSPR_ONLY=$(M2TB_FITS) $(VPYTHON) -I tools/v9k/m2b/sprites/m2bspr_fit.py $(M2B_RUNS)/sprites 4
	@touch $@

# 4. d2s, in its report's order (build/archive/d2s/d2s.md section 1)
$(D2S_RUNS)/bank0.npz: $(M2TB_M2B)
	@mkdir -p $(D2S_RUNS)
	$(M2TB_ENV) $(VPYTHON) -I tools/v9k/m2b/d2s/d2s_bank0.py
$(D2S_RUNS)/refit.json: $(D2S_RUNS)/bank0.npz | $(V9M1)/v9map1.stamp
	$(M2TB_ENV) $(VPYTHON) -I tools/v9k/m2b/d2s/d2s_sprites.py
	$(M2TB_ENV) $(VPYTHON) -I tools/v9k/m2b/d2s/d2s_refit.py
$(D2S_RUNS)/carry.json: $(D2S_RUNS)/refit.json
	$(M2TB_ENV) $(VPYTHON) -I tools/v9k/m2b/d2s/d2s_carry.py
$(D2S_RUNS)/arena.npz: $(D2S_RUNS)/refit.json
	$(M2TB_ENV) $(VPYTHON) -I tools/v9k/m2b/d2s/d2s_arena.py

# 5. m2f (one run of v9m2f makes its four files: a pattern rule's targets are made by one run of its recipe, as the
# M27_SET rule in the Makefile)
# m2f also reads map 1's sprites (build/v9k/map1/sprites.npz: v9map1), build/conv/enemies_spr.inc (enemies), the arcade's
# program (images) and both runs' traces: order-only (map 1 is closed: its files keep their bytes; their times never
# remake map 2's). (m2mk) Not v9game: m2f_gen.py no longer reads map 1's store (build/v9k/game/v9c*.bin), and v9game
# needs m2f's sprites2.npz (below), so the two were a cycle (a fresh clone's v9game ran first and stopped)
$(addprefix %/map2_m2f/,fit.npz hud_swaps.json car.npz sprites2.npz): $(D2S_RUNS)/bank0.npz $(D2S_RUNS)/refit.json \
		$(D2S_RUNS)/arena.npz $(M2TB_M2B) | images enemies $(V9M1)/v9map1.stamp $(M2TB_CAPS)
	$(MAKE) --no-print-directory v9m2f

# (m2tg, m2mk) map 1's v9game (tools/v9k/mkv9game.py write_cr4_reserves2: the crowd gate's reserves for map 2, the tail
# of build/v9k/game/v9cls.inc) reads m2f's sprites2.npz: m2f is made first
v9game: $(V9M2F)/sprites2.npz

# 6. the van, remade when its tools change (m2pf3's data, for one)
$(M2TB_VAN): tools/v9k/m2j2/mkv9van.py tools/v9k/m2j/v9vana.py tools/vanframes.py tools/zx0.py $(call STAGE_CAP,2) \
		$(D2S_RUNS)/bank0.npz $(D2S_RUNS)/arena.npz | images
	@mkdir -p $(dir $@)
	$(VPYTHON) -I tools/v9k/m2j2/mkv9van.py "$(SET)" $(IMG)/maincpu.bin $(call STAGE_CAP,2) \
		$(BUILD)/mame/stagepal2/frame_palx.bin $(D2S_RUNS) $(dir $@)

# map2.mk's v9game2 (run at every build, as before) after the files it reads; m2pf3's store order
# (tools/v9k/m2pf3/p3_keys.json, which mkv9map2.py's store_swaps reads: without it the swaps were skipped) is a
# committed input, so a missing one is an error here
M2TB_KEYS = tools/v9k/m2pf3/p3_keys.json
v9game2: $(V9CAP2)/v9cap.stamp $(V9M2)/layers.npz $(M2TB_D2S) $(M2TB_M2F) $(M2TB_VAN) $(M2TB_KEYS)

# Steps 2-5 again from step 1's captures (after an edit of one of their tools), the files kept until each is remade
v9m2chain:
	$(MAKE) --no-print-directory -W $(V9CAP2)/v9cap.stamp $(M2TB_M2F) $(M2TB_D2S) $(M2TB_VAN)
endif
