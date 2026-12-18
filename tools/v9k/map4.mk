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
# - v9cap4x:  the others, one after the other (about four minutes in all):
#     j4b       the clear walk with the boss's left vehicle destroyed first;
#     j4h       the high way: both presses ridden, the lift up, the girders to the left, the street, the lift up,
#               down and up;
#     j4s       the sniper's eight fireballs, his rifle taken, weapon 3 in its five aims and crouched, a magnet, a drum
#               and the vehicles shot with it;
#     j4c       held by the right vehicle's claw (150 ticks with no press) and the left one's, freed twice, the vehicles
#               destroyed without their claws;
#     j4p       the first junk slab met on the conveyor and punched;
#     j4w       the sniper shot soon, his rifle taken, weapon 3 fired in its five aims, each shot to its end;
#     j4f       his punch at the first magnet and at the first press, their hit boxes within his fist's: neither feels it;
#     j4x       the quiet walk to the boss, 300 ticks there, the vehicles' energy poked to 1 and both destroyed: the
#               map's end with the others still alive;
#     j4d1-j4d5 the deaths (the street, the girder, under a press, at the boss, TIME at 0) with a continue: the second
#               coin 290 frames after the death's start, every frame recorded (rec.txt) to 150 ticks of the new life;
#     j4go      the street's death with no continue: the count to 0 and the way out to the demo;
#     j4o       the opening: every frame from the round's set-up to tick 120;
#     j4r       the bonus round played before (MAMEWALK_PASS's keys), every frame from its results to tick 120;
#     j4e       j4n's keys again by pass (tools/v9k/jy1/passkeys.py) and on into round 5: every frame from the boss
#               set's death to round 5's tick 50.
V9M4OUT ?= $(BUILD)/v9k/mame4
V9CAP4 ?= $(V9M4OUT)/j4n
V9CAP4Q ?= $(V9M4OUT)/j4q
V9MAP4ENV = V9K_INNER=$(CURDIR)/tools/mamewalk_map4.lua M4_EXT=$(CURDIR)/tools/v9k/jy1/jyext.lua
# $(call v9m4walk,run,mode and its settings,ticks,seconds,pokes[,more walk settings])
v9m4walk = $(MAKE) --no-print-directory walk WALKOUT="$(V9M4OUT)" WALK=$(1) WALKROUND=4 WALKPOKE=$(5) WALKDIFF=normal \
	WALKSNAP=20 WALKPILOT=tools/v9k/mamev9k.lua WALKTICKS=$(3) WALKSECONDS=$(4) $(6) \
	WALKENV="$(V9MAP4ENV) MAMEWALK_M4=$(2)"

.PHONY: v9cap4 v9cap4q v9cap4x

v9cap4: images
	$(call v9m4walk,j4n,clear,5500,240,energy$(comma)clock)
	@touch "$(V9M4OUT)/j4n/v9cap.stamp"
v9cap4q: images
	$(call v9m4walk,j4q,quiet,4000,200,energy$(comma)clock)
	@touch "$(V9M4OUT)/j4q/v9cap.stamp"
# the second coin's frame: a death's first frame (the pilot's note in run.log, "dying at tick T, frame F") + 290
V9M4DEATH = $(call v9m4walk,$(1),$(2) MAMEWALK_CONT=$(3),4000,130,$(4))
v9cap4x: images
	$(call v9m4walk,j4b,clear2,7000,300,energy$(comma)clock)
	$(call v9m4walk,j4h,high,5000,260,energy$(comma)clock)
	$(call v9m4walk,j4s,sniper,7000,300,energy$(comma)clock)
	$(call v9m4walk,j4c,claw,9500,380,energy$(comma)clock)
	$(call v9m4walk,j4p,slab,900,60,energy$(comma)clock)
	$(call v9m4walk,j4w,rifle,2500,120,energy$(comma)clock)
	$(call v9m4walk,j4f,fist,1500,80,energy$(comma)clock)
	$(call v9m4walk,j4x,crowd,5000,260,energy$(comma)clock)
	$(call V9M4DEATH,j4d1,die_street,1762,clock)
	$(call V9M4DEATH,j4d2,die_high,2332,clock)
	$(call V9M4DEATH,j4d3,die_press,1432,clock)
	$(call V9M4DEATH,j4d4,die_boss,4056,clock)
	$(call V9M4DEATH,j4d5,die_time,2208,)
	$(call v9m4walk,j4go,die_street,4000,130,clock)
	$(call v9m4walk,j4o,idle M4_REC=100-640,130,60,energy$(comma)clock,WALKCHANGES=120)
	$(call v9m4walk,j4r,idle M4_REC=3080-3880,130,200,energy$(comma)clock,WALKCHANGES=120 WALKFROM=3)
	$(PYTHON) -I tools/v9k/jy1/passkeys.py "$(V9CAP4)" > "$(V9M4OUT)/j4n_passes.txt"
	$(call v9m4walk,j4e,idle M4_REC=8400-10200 MAMEWALK_PASS=@$(V9M4OUT)/j4n_passes.txt,60,260,energy$(comma)clock,WALKCHANGES=50 \
		WALKROUND=5 WALKFROM=4)
	@touch "$(V9M4OUT)/v9cap4x.stamp"

# Map 4's data for the V9990 (step jy3): build/v9k/game4, described in build/archive/jy3/format.md. It reads the arcade's set and
# program, jy1's captures (JY_RUNS, else ~/msxports-work/v9k/jy1_runs/mame), maps 1's and 2's data (v9game, v9game2) and
# step m2f's fits of the sprite banks. JY3_SEEDS: the starts of palette bank 0's fit (more: slower, nearer)
V9GAME4 ?= $(BUILD)/v9k/game4
JY3_PY := $(wildcard tools/v9k/jy3/*.py)
.PHONY: v9game4
v9game4: $(V9GAME4)/v9game4.json
$(V9GAME4)/v9game4.json: $(JY3_PY) $(BUILD)/v9k/game2/v9h.bin $(BUILD)/v9k/game/v9h.bin
	JY3_OUT="$(V9GAME4)" $(VPYTHON) tools/v9k/jy3/mkv9map4.py
endif
