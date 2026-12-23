ifndef R9PIC_IN
R9PIC_IN := 1
# tools/v9k/r9pic.mk: the pictures of the arcade's round 9 (the OMNI tower, the code's map 7) for the V9990 edition, step ot3
# (2026-12-23). Read beside the Makefile:
#
#     make -f Makefile -f tools/v9k/r9pic.mk v9r9
#
# build/v9k/r9 from the set, round 8's data (v9r8, whose head it stands beside, and behind it rounds 4's, 5's and 7's) and ot1's
# captures (the pilot tools/mamewalk_map7.lua; $(OT_RUNS), by default ~/msxports-work/v9k/ot1_runs/mame). The form: build/archive/ot3/format.md.
include tools/v9k/r8pic.mk
V9R9PY = $(addprefix tools/v9k/ot3/,mkv9r9.py ot3com.py ot3_bank0.py ot3_hud.py ot3_layers.py ot3_robot.py ot3_sprites.py ot3_state.py)
OT_RUNS ?= $(HOME)/msxports-work/v9k/ot1_runs/mame

.PHONY: v9r9
v9r9: $(BUILD)/v9k/r9/v9r9.json
$(BUILD)/v9k/r9/v9r9.json: $(BUILD)/v9k/r8/v9r8.json $(V9R9PY)
	OT_RUNS="$(OT_RUNS)" "$(VPYTHON)" tools/v9k/ot3/mkv9r9.py
endif
