# tools/v9k/map2.mk: map 2 (the arcade's round 2) for the V9990 edition, step m2b (2026-12-12). Read beside the
# Makefile, whose variables (BUILD, SET, IMG, VPYTHON, V9K_WIN) and `walk` target it uses:
#
#     make -f Makefile -f tools/v9k/map2.mk <target>
#
# - v9cap2:  MAME run m2n: round 2 to its clear through `make walk` (tools/mamewalk_map2.lua MAMEWALK_M2=clear: the walk
#            shooting, the van fought in jump shots; Normal; energy and clock poked; make walk2's r4n), with
#            tools/v9k/mamev9k.lua's capture beside it (the sprite lists every tick, both layers' scroll registers every
#            frame, the palette RAM at tick 40 and every 400, the text RAM every 20 ticks) and a snapshot every 20
#            ticks: build/v9k/mame2/m2n. The run ends at round 3's set-up (about 94 emulated seconds).
# - v9cap2q: MAME run m2q: the same way with no shots (MAMEWALK_M2=quiet: every enemy lives as long as it can), 1,800
#            ticks (the keys end 150 ticks after the boss point): build/v9k/mame2/m2q.
# - v9map2:  map 2's front layer over its whole world (V9K_MAP=2 tools/v9k/v9layers.py: one 15-colour bank fitted over
#            what window A shows along both runs' camera courses, black at entry 0; the back checked empty), and
#            the conversion checked against every snapshot of both runs (tools/v9k/m2b/base/m2bcheck.py):
#            build/v9k/map2.
# - v9win2:  window A on map 2 (build/v9k/map2_$(V9K_WIN)): the layers again with V9K_WIN, the window's lines at
#            each camera (x, y) (window.npz), the HUD's colours along the camera's course (v9hud.py) and the scenes
#            by (x, y) with their banks refitted (v9scenes.py).
# - v9prev2: the index of map 2's previews (build/v9k/previews_map2/index.png) and the figures as a table beside it
#            (figures.txt), by tools/v9k/m2b/synth/m2bindex.py from the parts' previews there (l4t/, l1l4/, l2l3/,
#            arena/, sprites/: made by each part's *_prev.py, build/archive/m2b/m2b.md lists them). The figures are
#            collected from the parts' run folders (V9M2BRUNS: their JSON outputs) into figures.json when those are
#            present; otherwise figures.json is read as it stands.
# Map 1 is untouched: V9K_MAP defaults to 1 in every converter.
V9CAP2 ?= $(BUILD)/v9k/mame2/m2n
V9CAP2Q ?= $(BUILD)/v9k/mame2/m2q
V9M2 ?= $(BUILD)/v9k/map2
V9M2W = $(BUILD)/v9k/map2_$(V9K_WIN)
V9PREV2 ?= $(BUILD)/v9k/previews_map2
V9M2BRUNS ?= $(BUILD)/v9k/m2b_runs
V9CAP2SECONDS ?= 150
V9CAP2QSECONDS ?= 100
V9MAP2CONV := tools/v9k/v9layers.py tools/v9k/v9conv.py tools/v9k/m2b/base/m2bcheck.py
V9MAP2WALK = $(MAKE) --no-print-directory walk WALKOUT=$(BUILD)/v9k/mame2 WALKROUND=2 WALKPOKE=energy,clock \
	WALKDIFF=normal WALKSNAP=20 WALKPILOT=tools/v9k/mamev9k.lua

.PHONY: v9cap2 v9cap2q v9map2 v9win2 v9prev2

v9cap2: images
	$(V9MAP2WALK) WALK=$(notdir $(V9CAP2)) WALKTICKS=2700 WALKSECONDS=$(V9CAP2SECONDS) \
		WALKENV="V9K_INNER=$(CURDIR)/tools/mamewalk_map2.lua MAMEWALK_M2=clear"
	@touch $(V9CAP2)/v9cap.stamp
v9cap2q: images
	$(V9MAP2WALK) WALK=$(notdir $(V9CAP2Q)) WALKTICKS=1800 WALKSECONDS=$(V9CAP2QSECONDS) \
		WALKENV="V9K_INNER=$(CURDIR)/tools/mamewalk_map2.lua MAMEWALK_M2=quiet"
	@touch $(V9CAP2Q)/v9cap.stamp
$(V9CAP2)/v9cap.stamp:
	$(MAKE) --no-print-directory -f Makefile -f tools/v9k/map2.mk v9cap2
$(V9CAP2Q)/v9cap.stamp:
	$(MAKE) --no-print-directory -f Makefile -f tools/v9k/map2.mk v9cap2q

v9map2: images $(V9CAP2)/v9cap.stamp $(V9CAP2Q)/v9cap.stamp
	@mkdir -p $(V9M2)
	V9K_MAP=2 $(VPYTHON) -I tools/v9k/v9layers.py "$(SET)" $(IMG)/maincpu.bin $(V9CAP2) $(V9M2) $(V9CAP2Q)
	V9K_MAP=2 $(VPYTHON) -I tools/v9k/m2b/base/m2bcheck.py "$(SET)" $(V9M2) $(V9CAP2) $(V9CAP2Q)
	@touch $(V9M2)/v9map2.stamp
$(V9M2)/v9map2.stamp: $(V9CAP2)/v9cap.stamp $(V9CAP2Q)/v9cap.stamp $(V9MAP2CONV)
	$(MAKE) --no-print-directory -f Makefile -f tools/v9k/map2.mk v9map2

v9win2: images $(V9M2)/v9map2.stamp
	@mkdir -p $(V9M2W)
	V9K_MAP=2 V9K_WIN=$(V9K_WIN) $(VPYTHON) -I tools/v9k/v9layers.py "$(SET)" $(IMG)/maincpu.bin $(V9CAP2) $(V9M2W) $(V9CAP2Q)
	V9K_MAP=2 V9K_WIN=$(V9K_WIN) $(VPYTHON) -I tools/v9k/v9hud.py "$(SET)" $(V9CAP2) $(V9M2W)/layers.npz $(V9M2W)
	V9K_MAP=2 V9K_WIN=$(V9K_WIN) $(VPYTHON) -I tools/v9k/v9scenes.py $(V9M2W) $(V9M2W) $(V9CAP2)
	@touch $(V9M2W)/v9win.stamp

v9prev2:
	@mkdir -p "$(V9PREV2)"
	$(VPYTHON) -I tools/v9k/m2b/synth/m2bindex.py "$(V9PREV2)" "$(V9M2BRUNS)"
