ifndef MAP4MK_IN
MAP4MK_IN := 1
# tools/v9k/map4.mk: map 4 (the arcade's round 4, the junk yard) for the V9990 edition, step jy1 (2026-12-18). Read
# beside the Makefile, whose variables (BUILD, SET, IMG, VPYTHON) and `walk` target it uses:
#
#     make -f Makefile -f tools/v9k/map4.mk <target>
#
# The captures: MAME runs of round 4 through `make walk` (Normal) with the pilot tools/mamewalk_map4.lua (its header
# tells what each mode does), tools/v9k/mamev9k.lua's capture beside it (the sprite list every tick, both layers'
# scroll registers every frame, the palette RAM at tick 40 and every 400, the text RAM every 20 ticks),
# tools/v9k/jy1/jyext.lua's (jy_own.txt: which object made which sprite entries; jy_pal.txt: the palette's writes;
# rec.txt: pictures of every changed frame) and a snapshot every 20 ticks. They go into $(V9M4OUT)/<run>:
# - v9cap4:   j4n, the clear walk: shooting, the boss's right vehicle first, to the arrest and round 5's set-up.
# - v9cap4q:  j4q, the quiet walk: no shot, every enemy alive as long as he can be; 1,500 ticks still at the boss.
V9M4OUT ?= $(BUILD)/v9k/mame4
V9CAP4 ?= $(V9M4OUT)/j4n
V9CAP4Q ?= $(V9M4OUT)/j4q
V9MAP4ENV = V9K_INNER=$(CURDIR)/tools/mamewalk_map4.lua M4_EXT=$(CURDIR)/tools/v9k/jy1/jyext.lua
# $(call v9m4walk,run,mode and its settings,ticks,seconds,pokes[,more walk settings])
v9m4walk = $(MAKE) --no-print-directory walk WALKOUT="$(V9M4OUT)" WALK=$(1) WALKROUND=4 WALKPOKE=$(5) WALKDIFF=normal \
	WALKSNAP=20 WALKPILOT=tools/v9k/mamev9k.lua WALKTICKS=$(3) WALKSECONDS=$(4) $(6) \
	WALKENV="$(V9MAP4ENV) MAMEWALK_M4=$(2)"

.PHONY: v9cap4 v9cap4q

v9cap4: images
	$(call v9m4walk,j4n,clear,5500,240,energy$(comma)clock)
	@touch "$(V9M4OUT)/j4n/v9cap.stamp"
v9cap4q: images
	$(call v9m4walk,j4q,quiet,4000,200,energy$(comma)clock)
	@touch "$(V9M4OUT)/j4q/v9cap.stamp"
endif
