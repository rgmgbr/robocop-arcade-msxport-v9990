ifndef MAP5MK_IN
MAP5MK_IN := 1
# tools/v9k/map5.mk: map 5 (the arcade's round 7, the OMNI headquarters) for the V9990 edition, step om1 (2026-12-22). Read
# beside the Makefile, whose variables (BUILD, SET, IMG, VPYTHON) and `walk` target it uses:
#
#     make -f Makefile -f tools/v9k/map5.mk <target> V9M5OUT=<folder>
#
# The captures: MAME runs of round 7 through `make walk` (Normal) with the pilot tools/mamewalk_map5.lua (its header tells what each
# mode does), tools/v9k/mamev9k.lua's capture beside it (the sprite list every tick, both layers' scroll registers every frame, the
# palette RAM at tick 40 and every 400, the text RAM every 20 ticks), tools/v9k/jy1/jyext.lua's (jy_own.txt: which object made which
# sprite entries; jy_pal.txt: the palette's writes; rec.txt: pictures of every changed frame) and a snapshot every 20 ticks. They
# go into $(V9M5OUT)/<run>:
# - n7cap:    n7n, the clear walk: shooting, to the boss's end and round 8's set-up.
# - n7capq:   n7q, the quiet walk: no shot, every enemy alive as long as he can be; 1,500 ticks still at the boss.
# - n7capx:   the others (n7capx1 to n7capx3 are its parts, to run side by side):
#     n7t       the turrets left to fire, then shot; the spikes met in three poses, shot, punched and hit with weapon 3
#     n7s       the troopers' squadrons left alive at stops, then shot alone
#     n7f       the flamethrowers of both kinds met in three poses, then shot
#     n7r       the dome robots touched, punched, their bombs on him and beside him; both beside the boss, he before and under it in
#               several poses
#     n7rf      both robots shot before the boss comes (their energy poked to 1), then the boss alone
#     n7p       the police car, the sniper and his rifle, crate 7 and weapon 2 in its aims, the crates 8
#     n7kr      he goes through the boss to its right side; it is destroyed at the right end of its way (x 1840; n7n's at x 1664)
#     n7x       the boss's fight and the round's end with everybody else alive (their energy poked)
#     n7w2, n7w3   weapons 2 and 3 (poked) against the boss
# - n7capd:   n7d1-n7d6, the deaths (the street, the spikes, a flame, a bomb brought over him by a poke, the boss, TIME at 0) with a
#             continue: the second coin 290 frames after the death's start, every frame recorded (rec.txt) to 150 ticks of the new
#             life; n7go, the street's death with no continue: the count to 0 and the way out to the demo
# - n7capo:   n7o, the opening: every frame from the round's set-up to tick 120; n7i, round 6 (the second shooting range, no key)
#             before: every frame from its last text to tick 50
# - n7cape:   n7e, n7n's keys again by pass (tools/v9k/jy1/passkeys.py) and on into round 8
# - n7one:    one walk of the pilot: RUN=<name> MODE=<MAMEWALK_M5's> [TICKS= SECS= POKES= MORE=]
V9M5REC6 ?= 2400-3720
V9M5REC8 ?= 4500-6400
V9M5OUT ?= $(BUILD)/v9k/mame5
V9MAP5ENV = V9K_INNER=$(CURDIR)/tools/mamewalk_map5.lua M4_EXT=$(CURDIR)/tools/v9k/jy1/jyext.lua
# $(call v9m5walk,run,mode and its settings,ticks,seconds,pokes[,more walk settings])
v9m5walk = $(MAKE) --no-print-directory walk WALKOUT="$(V9M5OUT)" WALK=$(1) WALKROUND=7 WALKPOKE=$(5) WALKDIFF=normal \
	WALKSNAP=20 WALKPILOT=tools/v9k/mamev9k.lua WALKTICKS=$(3) WALKSECONDS=$(4) $(6) \
	WALKENV="$(V9MAP5ENV) MAMEWALK_M5=$(2)"
BOTH7 := energy$(comma)clock

n7one: images
	$(call v9m5walk,$(RUN),$(MODE),$(or $(TICKS),6000),$(or $(SECS),280),$(or $(POKES),$(BOTH7)),$(MORE))
.PHONY: n7one n7cap n7capq n7capx n7capx1 n7capx2 n7capx3 n7capd n7capo n7cape
n7cap: images
	$(call v9m5walk,n7n,clear,6000,240,$(BOTH7))
n7capq: images
	$(call v9m5walk,n7q,quiet,5000,240,$(BOTH7))
n7capx: n7capx1 n7capx2 n7capx3
n7capx1: images
	$(call v9m5walk,n7t,fixed,6000,280,$(BOTH7))
	$(call v9m5walk,n7s,squads,4500,280,$(BOTH7))
	$(call v9m5walk,n7f,flames,4500,240,$(BOTH7))
n7capx2: images
	$(call v9m5walk,n7r,robots,6000,280,$(BOTH7))
	$(call v9m5walk,n7rf,robots_first,6000,280,$(BOTH7))
	$(call v9m5walk,n7p,solids,5000,240,$(BOTH7))
	$(call v9m5walk,n7x,crowd,5000,280,$(BOTH7))
n7capx3: images
	$(call v9m5walk,n7kr,boss_right,6000,280,$(BOTH7))
	$(call v9m5walk,n7w2,weapon2,5000,240,$(BOTH7))
	$(call v9m5walk,n7w3,weapon3,5000,240,$(BOTH7))
# the second coin's frame: a death's first frame (the pilot's note in run.log, "dying at tick T, frame F") + 290, when CONTINUE?
# counts; the bomb's and the boss's deaths come with a score for the ranking, whose name entry comes before CONTINUE? (+ 1,659)
V9M5DEATH = $(call v9m5walk,$(1),$(2) MAMEWALK_CONT=$(3),$(5),$(6),$(4))
n7capd: images
	$(call V9M5DEATH,n7d1,die_street,955,clock,2500,100)
	$(call V9M5DEATH,n7d2,die_spikes,1119,clock,2500,100)
	$(call V9M5DEATH,n7d3,die_flame,1093,clock,2500,100)
	$(call V9M5DEATH,n7d4,die_bomb,5374,clock,4000,180)
	$(call V9M5DEATH,n7d5,die_boss,5510,clock,4000,180)
	$(call V9M5DEATH,n7d6,die_time,2327,,3000,130)
	$(call v9m5walk,n7go,die_street,4000,130,clock)
n7capo: images
	$(call v9m5walk,n7o,idle M4_REC=100-640,130,60,$(BOTH7),WALKCHANGES=120)
	@echo "0 -" > "$(V9M5OUT)/n7i_passes.txt"
	$(call v9m5walk,n7i,idle M4_REC=$(V9M5REC6) MAMEWALK_PASS=@$(V9M5OUT)/n7i_passes.txt,60,260,$(BOTH7),WALKCHANGES=50 WALKFROM=6)
n7cape: images
	$(PYTHON) -I tools/v9k/jy1/passkeys.py "$(V9M5OUT)/n7n" > "$(V9M5OUT)/n7n_passes.txt"
	-$(call v9m5walk,n7e,idle M4_REC=$(V9M5REC8) MAMEWALK_PASS=@$(V9M5OUT)/n7n_passes.txt,360,191,$(BOTH7),WALKCHANGES=50 \
		WALKROUND=8 WALKFROM=7)
endif
