ifndef R8PIC_IN
R8PIC_IN := 1
# tools/v9k/r8pic.mk: the pictures of the arcade's round 8 (OMNI's own building, the code's map 6) for the V9990 edition, step oc3
# (2026-12-23). Read beside the Makefile:
#
#     make -f Makefile -f tools/v9k/r8pic.mk v9r8
#
# build/v9k/r8 from the set, rounds 4's, 5's and 7's data (v9game4, v9game3, v9r7, whose records, cells and banks round 8 shares) and oc1's
# captures (the pilot tools/mamewalk_map6.lua; $(OC_RUNS), by default ~/msxports-work/v9k/oc1_runs/mame). The form: build/archive/oc3/format.md.
include tools/v9k/r7pic.mk
V9R8PY = $(addprefix tools/v9k/oc3/,mkv9r8.py oc3com.py oc3_bank0.py oc3_hud.py oc3_layers.py oc3_robots.py oc3_sprites.py oc3_state.py)
OC_RUNS ?= $(HOME)/msxports-work/v9k/oc1_runs/mame

.PHONY: v9r8
v9r8: $(BUILD)/v9k/r8/v9r8.json
$(BUILD)/v9k/r8/v9r8.json: $(BUILD)/v9k/r7/v9r7.json $(V9R8PY)
	OC_RUNS="$(OC_RUNS)" "$(VPYTHON)" tools/v9k/oc3/mkv9r8.py
endif
