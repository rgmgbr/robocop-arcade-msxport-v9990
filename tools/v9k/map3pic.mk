ifndef MAP3PIC_IN
MAP3PIC_IN := 1
# tools/v9k/map3pic.mk: the pictures of the code's map 3 (the arcade's round 5, the narcotics factory) for the V9990 edition, step nf3
# (2026-12-19). Read beside the Makefile:
#
#     make -f Makefile -f tools/v9k/map3pic.mk v9game3
#
# build/v9k/game3 from the set, round 4's data (v9game4, whose records, cells and banks round 5 shares) and nf1's captures
# (tools/v9k/map3.mk; $(NF_RUNS), by default ~/msxports-work/v9k/nf1_runs/mame). The form: build/archive/nf3/format.md.
V9MAP3PY = $(wildcard tools/v9k/nf3/*.py)
NF_RUNS ?= $(HOME)/msxports-work/v9k/nf1_runs/mame

.PHONY: v9game3
v9game3: $(BUILD)/v9k/game3/v9game3.json
$(BUILD)/v9k/game3/v9game3.json: $(BUILD)/v9k/game4/v9game4.json $(V9MAP3PY)
	NF_RUNS="$(NF_RUNS)" "$(VPYTHON)" tools/v9k/nf3/mkv9map3.py
endif
