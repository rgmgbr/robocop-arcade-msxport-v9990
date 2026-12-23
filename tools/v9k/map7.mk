ifndef MAP7MK_IN
MAP7MK_IN := 1
# tools/v9k/map7.mk: map 7 (the arcade's round 9, the OMNI tower) for the V9990 edition, step ot1 (2026-12-23). Read
# beside the Makefile, whose variables (BUILD, SET, IMG, VPYTHON) and `walk` target it uses:
#
#     make -f Makefile -f tools/v9k/map7.mk <target> V9M7OUT=<folder>
#
# The captures are in the form of tools/v9k/map6.mk's: MAME runs of round 9 through `make walk` (Normal) with the pilot
# tools/mamewalk_map7.lua (its WALKS tell what each mode does), tools/v9k/mamev9k.lua's capture (the sprite list every tick, both
# layers' scroll registers every frame, the palette RAM at tick 40 and every 400, the text RAM every 20 ticks) and
# tools/v9k/jy1/jyext.lua's (jy_own.txt: which object made which sprite entries; jy_pal.txt: the palette's writes; rec.txt: pictures of
# every changed frame) and a snapshot every 20 ticks. They go into $(V9M7OUT)/<run>:
# - n9cap:    n9n, the clear walk: shooting, $25 destroyed, the kidnapper shot as he leans out, the rescue, to the ending's set-up.
# - n9capq:   n9q, the quiet walk: no shot, everybody alive as long as he can be; the long lift's stops; 1,500 ticks still in the fight.
# - n9one:    one walk of the pilot: RUN=<name> MODE=<MAMEWALK_M7's> [TICKS= SECS= POKES= MORE=]
V9M7OUT ?= $(BUILD)/v9k/mame7
V9MAP7ENV = V9K_INNER=$(CURDIR)/tools/mamewalk_map7.lua M4_EXT=$(CURDIR)/tools/v9k/jy1/jyext.lua
# $(call v9m7walk,run,mode and its settings,ticks,seconds,pokes[,more walk settings])
v9m7walk = $(MAKE) --no-print-directory walk WALKOUT="$(V9M7OUT)" WALK=$(1) WALKROUND=9 WALKPOKE=$(5) WALKDIFF=normal \
	WALKSNAP=20 WALKPILOT=tools/v9k/mamev9k.lua WALKTICKS=$(3) WALKSECONDS=$(4) $(6) \
	WALKENV="$(V9MAP7ENV) MAMEWALK_M7=$(2)"
BOTH9 := energy$(comma)clock

n9one: images
	$(call v9m7walk,$(RUN),$(MODE),$(or $(TICKS),8000),$(or $(SECS),400),$(or $(POKES),$(BOTH9)),$(MORE))
.PHONY: n9one n9cap n9capq
n9cap: images
	$(call v9m7walk,n9n,clear,8000,420,$(BOTH9))
n9capq: images
	$(call v9m7walk,n9q,quiet,8000,420,$(BOTH9))
endif
