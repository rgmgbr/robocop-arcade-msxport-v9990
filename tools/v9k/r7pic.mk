ifndef R7PIC_IN
R7PIC_IN := 1
# tools/v9k/r7pic.mk: the pictures of the arcade's round 7 (the OMNI headquarters, the code's map 5) for the V9990 edition, step om3
# (2026-12-22). Read beside the Makefile:
#
#     make -f Makefile -f tools/v9k/r7pic.mk v9r7
#
# build/v9k/r7 from the set, rounds 4's and 5's data (v9game4, v9game3, whose records, cells and banks round 7 shares) and om1's captures
# (tools/v9k/map5.mk; $(OM_RUNS), by default ~/msxports-work/v9k/om1_runs/mame). The form: build/archive/om3/format.md.
include tools/v9k/map3pic.mk
V9R7PY = $(wildcard tools/v9k/om3/*.py)
OM_RUNS ?= $(HOME)/msxports-work/v9k/om1_runs/mame

.PHONY: v9r7
v9r7: $(BUILD)/v9k/r7/v9r7.json
$(BUILD)/v9k/r7/v9r7.json: $(BUILD)/v9k/game3/v9game3.json $(V9R7PY)
	OM_RUNS="$(OM_RUNS)" "$(VPYTHON)" tools/v9k/om3/mkv9r7.py
endif
