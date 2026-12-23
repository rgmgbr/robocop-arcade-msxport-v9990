ifndef MAP6MK_IN
MAP6MK_IN := 1
# tools/v9k/map6.mk: map 6 (the arcade's round 8, OMNI's own building) for the V9990 edition, step oc1 (2026-12-23). Read
# beside the Makefile, whose variables (BUILD, SET, IMG, VPYTHON) and `walk` target it uses:
#
#     make -f Makefile -f tools/v9k/map6.mk <target> V9M6OUT=<folder>
#
# The captures are in the form of tools/v9k/map5.mk's: MAME runs of round 8 through `make walk` (Normal) with the pilot
# tools/mamewalk_map6.lua (its WALKS tell what each mode does), tools/v9k/mamev9k.lua's capture (the sprite list every tick, both
# layers' scroll registers every frame, the palette RAM at tick 40 and every 400, the text RAM every 20 ticks) and
# tools/v9k/jy1/jyext.lua's (jy_own.txt: which object made which sprite entries; jy_pal.txt: the palette's writes; rec.txt: pictures of
# every changed frame) and a snapshot every 20 ticks. They go into $(V9M6OUT)/<run>:
# - n8cap:    n8n, the clear walk: shooting, both robots destroyed ($2C first), to round 9's set-up.
# - n8capq:   n8q, the quiet walk: no shot, everybody alive as long as he can be; 1,500 ticks still in the fight.
# - n8capx:   the others (n8capx1 to n8capx3 are its parts, to run side by side):
#     n8t       1F to 4F: spikes and lasers met in every pose, shot, struck at, hit by weapon 3; the turrets left to fire, then shot
#     n8u       the turrets of 5F and 6F, the ten under the top floor among them, left to fire, then shot
#     n8r       the dome robots touched, punched, shot; their bombs; many alive on 5F and 6F
#     n8b       the bars: by weapons 0, 1, 2 and 3 and by the fist
#     n8l       the lifts up, down, halfway, left on their way; the floors' ends; a fall beside a lift
#     n8p       the sniper and his rifle, every pickup and the crate, the weapons in their aims
#     n8ka      $2A killed first
#     n8kb      both killed one soon after the other (their energies poked to 1): 96 ticks; they stood 272 to 288 px apart, out of one shot's reach
#     n8x       both killed with everybody else alive (their energies poked)
#     n8f       the fight from every place: between them, crouched, jumping, at the right of both, at the left; off the top floor by lift 6
#               and back; then both killed from outside
#     n8w, n8w3 weapons 1 and 2, and weapon 3 (poked) against them
# - n8capd:   n8d1-n8d6, the deaths (in lift 2, under a laser, on a spike, by a bomb brought over him by a poke, between the robots, TIME at
#             0) with a continue: the second coin 290 frames after the death's start, every frame recorded (rec.txt) to 150 ticks of
#             the new life; n8go, the spike's death with no continue: the count to 0 and the way out to the demo
# - n8capo:   n8o, the opening: every frame from the round's set-up to tick 120; n8i, round 7 (n7n's keys by pass, $(V9M5RUN)) and its
#             last texts, then round 8's to tick 60
# - n8cape:   n8e, n8n's keys again by pass (occom.py passkeys) and on into round 9
# - n8one:    one walk of the pilot: RUN=<name> MODE=<MAMEWALK_M6's> [TICKS= SECS= POKES= MORE=]
V9M5RUN ?= $(HOME)/msxports-work/v9k/om1_runs/mame/n7n
V9M6REC7 ?= 4800-6500
V9M6REC9 ?= 9300-10500
V9M6OUT ?= $(BUILD)/v9k/mame6
V9MAP6ENV = V9K_INNER=$(CURDIR)/tools/mamewalk_map6.lua M4_EXT=$(CURDIR)/tools/v9k/jy1/jyext.lua
# $(call v9m6walk,run,mode and its settings,ticks,seconds,pokes[,more walk settings])
v9m6walk = $(MAKE) --no-print-directory walk WALKOUT="$(V9M6OUT)" WALK=$(1) WALKROUND=8 WALKPOKE=$(5) WALKDIFF=normal \
	WALKSNAP=20 WALKPILOT=tools/v9k/mamev9k.lua WALKTICKS=$(3) WALKSECONDS=$(4) $(6) \
	WALKENV="$(V9MAP6ENV) MAMEWALK_M6=$(2)"
BOTH8 := energy$(comma)clock

n8one: images
	$(call v9m6walk,$(RUN),$(MODE),$(or $(TICKS),8000),$(or $(SECS),380),$(or $(POKES),$(BOTH8)),$(MORE))
.PHONY: n8one n8cap n8capq n8capx n8capx1 n8capx2 n8capx3 n8capd n8capo n8cape
n8cap: images
	$(call v9m6walk,n8n,clear,8000,400,$(BOTH8))
n8capq: images
	$(call v9m6walk,n8q,quiet,8000,400,$(BOTH8))
n8capx: n8capx1 n8capx2 n8capx3
n8capx1: images
	$(call v9m6walk,n8t,fixed,8000,400,$(BOTH8))
	$(call v9m6walk,n8u,turrets,8000,400,$(BOTH8))
	$(call v9m6walk,n8r,robots,8000,400,$(BOTH8))
	$(call v9m6walk,n8b,bars,6000,300,$(BOTH8))
n8capx2: images
	$(call v9m6walk,n8l,lifts,9000,450,$(BOTH8))
	$(call v9m6walk,n8p,items,8000,400,$(BOTH8))
	$(call v9m6walk,n8f,places,9000,480,$(BOTH8))
n8capx3: images
	$(call v9m6walk,n8ka,fight_a,7000,380,$(BOTH8))
	$(call v9m6walk,n8kb,fight_both,6000,380,$(BOTH8))
	$(call v9m6walk,n8x,crowd,7000,380,$(BOTH8))
	$(call v9m6walk,n8w,weapon12,7000,380,$(BOTH8))
	$(call v9m6walk,n8w3,weapon3,7000,380,$(BOTH8))
# the second coin's frame: a death's first frame (the pilot's note in run.log, "dying at tick T, frame F") + 290, when CONTINUE? counts
V9M6DEATH = $(call v9m6walk,$(1),$(2) MAMEWALK_CONT=$(3),$(5),$(6),$(4))
n8capd: images
	$(call V9M6DEATH,n8d1,die_lift,1963,clock,3000,130)
	$(call V9M6DEATH,n8d2,die_laser,1367,clock,3000,100)
	$(call V9M6DEATH,n8d3,die_spikes,995,clock,3000,100)
	$(call V9M6DEATH,n8d4,die_bomb,2497,clock,4000,130)
	$(call V9M6DEATH,n8d5,die_boss,6459,clock,5000,200)
	$(call V9M6DEATH,n8d6,die_time,1500,,3000,130)
	$(call v9m6walk,n8go,die_spikes,4000,110,clock)
n8capo: images
	$(call v9m6walk,n8o,idle M4_REC=100-640,130,60,$(BOTH8),WALKCHANGES=120)
	$(PYTHON) -I tools/v9k/jy1/passkeys.py "$(V9M5RUN)" > "$(V9M6OUT)/n7n_passes.txt"
	$(call v9m6walk,n8i,idle M4_REC=$(V9M6REC7) MAMEWALK_PASS=@$(V9M6OUT)/n7n_passes.txt,60,260,$(BOTH8),WALKCHANGES=50 WALKFROM=7)
n8cape: images
	JY_RUNS="$(V9M6OUT)" $(VPYTHON) tools/v9k/oc1/occom.py passkeys n8n > "$(V9M6OUT)/n8n_passes.txt"
	-$(call v9m6walk,n8e,after M4_REC=$(V9M6REC9) MAMEWALK_PASS=@$(V9M6OUT)/n8n_passes.txt,360,183,$(BOTH8),WALKCHANGES=50 \
		WALKROUND=9 WALKFROM=8)
endif
