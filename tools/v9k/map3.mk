ifndef MAP3MK_IN
MAP3MK_IN := 1
# tools/v9k/map3.mk: map 3 (the arcade's round 5, the narcotics factory) for the V9990 edition, step nf1 (2026-12-19). Read
# beside the Makefile, whose variables (BUILD, SET, IMG, VPYTHON) and `walk` target it uses:
#
#     make -f Makefile -f tools/v9k/map3.mk <target>
V9M3OUT ?= $(BUILD)/v9k/mame3
V9MAP3ENV = V9K_INNER=$(CURDIR)/tools/mamewalk_map3.lua M4_EXT=$(CURDIR)/tools/v9k/jy1/jyext.lua
# $(call v9m3walk,run,mode and its settings,ticks,seconds,pokes[,more walk settings])
v9m3walk = $(MAKE) --no-print-directory walk WALKOUT="$(V9M3OUT)" WALK=$(1) WALKROUND=5 WALKPOKE=$(5) WALKDIFF=normal \
	WALKSNAP=20 WALKPILOT=tools/v9k/mamev9k.lua WALKTICKS=$(3) WALKSECONDS=$(4) $(6) \
	WALKENV="$(V9MAP3ENV) MAMEWALK_M3=$(2)"

.PHONY: n5cap n5capq n5capx
n5cap: images
	$(call v9m3walk,n5n,clear,6000,280,energy$(comma)clock)
	@touch "$(V9M3OUT)/n5n/v9cap.stamp"
n5capq: images
	$(call v9m3walk,n5q,quiet,5000,240,energy$(comma)clock)
	@touch "$(V9M3OUT)/n5q/v9cap.stamp"
endif
