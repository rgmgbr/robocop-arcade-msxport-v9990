ifndef MAP3MK_IN
MAP3MK_IN := 1
# tools/v9k/map3.mk: map 3 (the arcade's round 5, the narcotics factory) for the V9990 edition, step nf1 (2026-12-19). Read
# beside the Makefile, whose variables (BUILD, SET, IMG, VPYTHON) and `walk` target it uses:
#
#     make -f Makefile -f tools/v9k/map3.mk <target> V9M3OUT=<folder>
#
# The captures: MAME runs of round 5 through `make walk` (Normal) with the pilot tools/mamewalk_map3.lua (its header tells what
# each mode does), tools/v9k/mamev9k.lua's capture beside it (the sprite list every tick, both layers' scroll registers every
# frame, the palette RAM at tick 40 and every 400, the text RAM every 20 ticks), tools/v9k/jy1/jyext.lua's (jy_own.txt: which
# object made which sprite entries; jy_pal.txt: the palette's writes; rec.txt: pictures of every changed frame) and a snapshot
# every 20 ticks. They go into $(V9M3OUT)/<run>:
# - n5cap:    n5n, the clear walk: shooting, to the crane's end and round 6's set-up.
# - n5capq:   n5q, the quiet walk: no shot, every enemy alive as long as he can be; 1,500 ticks still at the crane.
# - n5capx:   the others (about six minutes in all; n5capx1 and n5capx2 are its halves, to run side by side):
#     n5u       the street to its end, every flight climbed, walked down again and climbed, everybody left alive
#     n5s       each group of slabs met and punched
#     n5s3      each group of slabs shot with weapon 3 (poked)
#     n5c       the first clamps met crouching, the second jumping; windows lost and won
#     n5c3      the first clamps punched while they close, the second destroyed with weapon 3 (poked) while they close
#     n5w       the sniper's shots left to fly, his rifle taken, weapon 3 in its aims
#     n5p       every crate and drum broken, the pickups taken, weapons 2 and 1 in their aims, one pickup left to go
#     n5kl      the cab destroyed at the left end of its way, its operator alive till then
#     n5kr      the operator shot first (from a jump), the cab destroyed at the right end
#     n5ku      400 ticks under the cab, then the cab
#     n5x       the quiet walk to the crane, 500 ticks there, the cab's energy poked to 1 and the cab destroyed
#     n5d1-n5d7 the deaths (the street, the second flight, the top floor, in the clamps, by a slab, by the crane's ball, TIME at 0)
#               with a continue: the second coin 290 frames after the death's start, every frame recorded (rec.txt) to 150
#               ticks of the new life
#     n5go      the street's death with no continue: the count to 0 and the way out to the demo
#     n5o       the opening: every frame from the round's set-up to tick 120
#     n5r       round 4 played before by V9M4PASS (jy1's j4n_passes.txt): every frame from its last text to tick 50
#     n5e       n5n's keys again by pass (tools/v9k/jy1/passkeys.py) and on into round 6, the second shooting range: every frame
#               from the cab's death, over STAGE CLEAR, the closing and the two texts, to 360 frames into the range (it has no
#               logic tick of a street: the run's trace stays empty and tools/walkline.py's last step fails, which is expected)
# - n5capy:   what was still open in the first reports (rules.md 8, arcade.md 13):
#     n5b3      a shot of weapons 1, 2 and 3 (poked) at the bar of the top floor
#     n5y       n5x with nobody on the roof dying of his touch (their energy poked): the crane's fight and its end with them alive
#     n5z       n5y's way, the taker alive, and RoboCop crouched under the ball for 420 ticks
#     n5f       the same with the taker shot in the fight's first ticks: the hostage freed under the crane
V9M3OUT ?= $(BUILD)/v9k/mame3
V9M4PASS ?= $(HOME)/msxports-work/v9k/jy1_runs/mame/j4n_passes.txt
V9MAP3ENV = V9K_INNER=$(CURDIR)/tools/mamewalk_map3.lua M4_EXT=$(CURDIR)/tools/v9k/jy1/jyext.lua
# $(call v9m3walk,run,mode and its settings,ticks,seconds,pokes[,more walk settings])
v9m3walk = $(MAKE) --no-print-directory walk WALKOUT="$(V9M3OUT)" WALK=$(1) WALKROUND=5 WALKPOKE=$(5) WALKDIFF=normal \
	WALKSNAP=20 WALKPILOT=tools/v9k/mamev9k.lua WALKTICKS=$(3) WALKSECONDS=$(4) $(6) \
	WALKENV="$(V9MAP3ENV) MAMEWALK_M3=$(2)"
BOTH5 := energy$(comma)clock

.PHONY: n5cap n5capq n5capx n5capx1 n5capx2 n5capo n5cape n5capy

n5cap: images
	$(call v9m3walk,n5n,clear,6000,280,$(BOTH5))
	@touch "$(V9M3OUT)/n5n/v9cap.stamp"
n5capq: images
	$(call v9m3walk,n5q,quiet,5000,240,$(BOTH5))
	@touch "$(V9M3OUT)/n5q/v9cap.stamp"
n5capx: n5capx1 n5capx2 n5capo n5cape
n5capx1: images
	$(call v9m3walk,n5u,flights,7000,300,$(BOTH5))
	$(call v9m3walk,n5s,slabs,5000,240,$(BOTH5))
	$(call v9m3walk,n5s3,slabs3,5000,240,$(BOTH5))
	$(call v9m3walk,n5c,clamps,4500,220,$(BOTH5))
	$(call v9m3walk,n5c3,clamps3,4500,220,$(BOTH5))
	$(call v9m3walk,n5w,rifle,3500,200,$(BOTH5))
	$(call v9m3walk,n5p,solids,6000,280,$(BOTH5))
	@touch "$(V9M3OUT)/n5capx1.stamp"
# the second coin's frame: a death's first frame (the pilot's note in run.log, "dying at tick T, frame F") + 290, when CONTINUE?
# counts; the crane's death comes with a score for the ranking, whose name entry comes before CONTINUE? (frames 8345-9713)
V9M3DEATH = $(call v9m3walk,$(1),$(2) MAMEWALK_CONT=$(3),$(5),$(6),$(4))
n5capx2: images
	$(call v9m3walk,n5kl,cab_left,6500,290,$(BOTH5))
	$(call v9m3walk,n5kr,cab_right,6500,290,$(BOTH5))
	$(call v9m3walk,n5ku,cab_under,6000,280,$(BOTH5))
	$(call v9m3walk,n5x,crowd,6000,260,$(BOTH5))
	$(call V9M3DEATH,n5d1,die_street,917,clock,2500,100)
	$(call V9M3DEATH,n5d2,die_flight,1779,clock,2500,100)
	$(call V9M3DEATH,n5d3,die_top,5261,clock,4000,160)
	$(call V9M3DEATH,n5d4,die_clamps,2975,clock,3000,120)
	$(call V9M3DEATH,n5d5,die_slab,1817,clock,2500,100)
	$(call V9M3DEATH,n5d6,die_crane,9780,clock,5500,230)
	$(call V9M3DEATH,n5d7,die_time,2269,,3000,130)
	$(call v9m3walk,n5go,die_street,4000,130,clock)
	@touch "$(V9M3OUT)/n5capx2.stamp"
n5capo: images
	$(call v9m3walk,n5o,idle M4_REC=100-640,130,60,$(BOTH5),WALKCHANGES=120)
	$(call v9m3walk,n5r,idle M4_REC=8400-10200 MAMEWALK_PASS=@$(V9M4PASS),60,260,$(BOTH5),WALKCHANGES=50 WALKFROM=4)
	@touch "$(V9M3OUT)/n5capo.stamp"
n5capy: images
	$(call v9m3walk,n5b3,bar3,3500,160,$(BOTH5))
	$(call v9m3walk,n5y,crowd2,4500,220,$(BOTH5))
	$(call v9m3walk,n5z,crowd3,5000,240,$(BOTH5))
	$(call v9m3walk,n5f,freed,5000,240,$(BOTH5))
	@touch "$(V9M3OUT)/n5capy.stamp"
n5cape: images
	$(PYTHON) -I tools/v9k/jy1/passkeys.py "$(V9M3OUT)/n5n" > "$(V9M3OUT)/n5n_passes.txt"
	-$(call v9m3walk,n5e,idle M4_REC=9250-10900 MAMEWALK_PASS=@$(V9M3OUT)/n5n_passes.txt,60,191,$(BOTH5),WALKCHANGES=50 \
		WALKROUND=6 WALKFROM=5)
	@touch "$(V9M3OUT)/n5cape.stamp"
endif
