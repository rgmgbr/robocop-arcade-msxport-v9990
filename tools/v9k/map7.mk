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
# - n9capx:   the others (n9capx1 and n9capx2 are its parts, to run side by side):
#     n9t       the lasers of 1648 and 1392 and the spike met in every pose, shot, struck at, hit by weapon 3; the bar by weapon 3
#     n9u       the 35 turrets left to fire, then shot
#     n9r       the throwers left to throw; the dome robots touched, punched, shot; their bombs; many alive on 752 and 624
#     n9l       the lifts up, down, halfway, left on their way; the long one stopped at each of its floors, left on both sides as it moves, ridden
#               again; the floors' ends; the corner of the L, right to the last place before the boss point and back down two lifts
#     n9f       the fight from every place, $25 kept alive: its missiles taken, shot, dodged; crouched, jumping, under it, at both edges; then killed
#               from its right side
#     n9k       the kidnapper and the president shot at whatever they do by weapons 0 to 3; killed by weapon 3
#     n9kn, n9kb  he is hit with RoboCop close by, crouched; with RoboCop behind the president
# - n9capd:   n9d1-n9d10, the deaths (in lift 2, on the long lift between two floors, under a laser, on the spike, by a missile, by $25 close by, by
#             the kidnapper's shot, TIME at 0 in the climb, in the fight, before the kidnapper) with a continue: the second coin 290 frames after
#             the death's start, every frame recorded (rec.txt) to 150 ticks of the new life; n9go, the missile's death with no continue: the count
#             to 0 and the way out to the demo
# - n9capo:   n9o, the opening: every frame from the round's set-up to tick 120; n9i, round 8 (n8n's keys by pass, $(V9M6RUN)) and its
#             last texts, then round 9's to tick 60
# - n9cape:   n9e, n9n's keys again by pass (otcom.py passkeys) and on into the ending: every frame from the kidnapper's death on
# - n9one:    one walk of the pilot: RUN=<name> MODE=<MAMEWALK_M7's> [TICKS= SECS= POKES= MORE=]
V9M6RUN ?= $(HOME)/msxports-work/v9k/oc1_runs/mame/n8n
V9M7REC8 ?= 9300-10900
V9M7REC10 ?= 6800-11400
V9M7OUT ?= $(BUILD)/v9k/mame7
V9MAP7ENV = V9K_INNER=$(CURDIR)/tools/mamewalk_map7.lua M4_EXT=$(CURDIR)/tools/v9k/jy1/jyext.lua
# $(call v9m7walk,run,mode and its settings,ticks,seconds,pokes[,more walk settings])
v9m7walk = $(MAKE) --no-print-directory walk WALKOUT="$(V9M7OUT)" WALK=$(1) WALKROUND=9 WALKPOKE=$(5) WALKDIFF=normal \
	WALKSNAP=20 WALKPILOT=tools/v9k/mamev9k.lua WALKTICKS=$(3) WALKSECONDS=$(4) $(6) \
	WALKENV="$(V9MAP7ENV) MAMEWALK_M7=$(2)"
BOTH9 := energy$(comma)clock

n9one: images
	$(call v9m7walk,$(RUN),$(MODE),$(or $(TICKS),8000),$(or $(SECS),400),$(or $(POKES),$(BOTH9)),$(MORE))
.PHONY: n9one n9cap n9capq n9capx n9capx1 n9capx2 n9capd n9capo n9cape
n9cap: images
	$(call v9m7walk,n9n,clear,8000,420,$(BOTH9))
n9capq: images
	$(call v9m7walk,n9q,quiet,8000,420,$(BOTH9))
n9capx: n9capx1 n9capx2
n9capx1: images
	$(call v9m7walk,n9t,fixed,8000,400,$(BOTH9))
	$(call v9m7walk,n9u,turrets,9000,420,$(BOTH9))
	$(call v9m7walk,n9r,robots,8000,400,$(BOTH9))
	$(call v9m7walk,n9l,lifts,14000,700,$(BOTH9))
n9capx2: images
	$(call v9m7walk,n9f,places,12000,560,$(BOTH9))
	$(call v9m7walk,n9k,kidnap,12000,560,$(BOTH9))
	$(call v9m7walk,n9kn,kid_near,8000,400,$(BOTH9))
	$(call v9m7walk,n9kb,kid_behind,8000,400,$(BOTH9))
# the second coin's frame: a death's first frame (the pilot's note in run.log, "dying at tick T, frame F") + 290, when CONTINUE? counts
V9M7DEATH = $(call v9m7walk,$(1),$(2) MAMEWALK_CONT=$(3),$(5),$(6),$(4))
n9capd: images
	$(call V9M7DEATH,n9d1,die_lift,1298,clock,3000,130)
	$(call V9M7DEATH,n9d2,die_long,2754,clock,3500,150)
	$(call V9M7DEATH,n9d3,die_laser,1116,clock,3000,120)
	$(call V9M7DEATH,n9d4,die_spike,2334,clock,3500,150)
	$(call V9M7DEATH,n9d5,die_missile,4494,clock,5000,220)
	$(call V9M7DEATH,n9d6,die_boss,4452,clock,5500,220)
	$(call V9M7DEATH,n9d7,die_shot,4906,clock,6000,240)
	$(call V9M7DEATH,n9d8,die_time,1470,energy,3500,140)
	$(call V9M7DEATH,n9d9,die_time_boss,4428,energy,4500,220)
	$(call V9M7DEATH,n9d10,die_time_kid,4892,energy,6000,240)
	$(call v9m7walk,n9go,die_missile,5000,220,clock)
n9capo: images
	$(call v9m7walk,n9o,idle M4_REC=100-640,130,60,$(BOTH9),WALKCHANGES=120)
	JY_RUNS="$(dir $(V9M6RUN))" $(VPYTHON) tools/v9k/oc1/occom.py passkeys $(notdir $(V9M6RUN)) > "$(V9M7OUT)/n8n_passes.txt"
	$(call v9m7walk,n9i,after M4_REC=$(V9M7REC8) MAMEWALK_PASS=@$(V9M7OUT)/n8n_passes.txt,60,260,$(BOTH9),WALKCHANGES=50 WALKFROM=8)
n9cape: images
	JY_RUNS="$(V9M7OUT)" $(VPYTHON) tools/v9k/ot1/otcom.py passkeys n9n > "$(V9M7OUT)/n9n_passes.txt"
	-$(call v9m7walk,n9e,after M4_REC=$(V9M7REC10) MAMEWALK_PASS=@$(V9M7OUT)/n9n_passes.txt,360,200,$(BOTH9),WALKCHANGES=50 \
		WALKROUND=10 WALKFROM=9)
endif
