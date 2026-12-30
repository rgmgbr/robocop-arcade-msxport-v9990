PYTHON ?= python3
BUILD ?= build
MAME ?= mame
# The user's copy of the arcade set (never committed). `make set SRC=...` rebuilds it here.
SET := arcade/robocop.zip
SRC ?= $(SET)

FRAMES ?= 600
# Headless MAME: SDL's dummy drivers and no input providers keep it off the macOS desktop (without
# them a run showed up on the user's screen and never exited); every run has an emulated-time cap.
MAMEENV := SDL_VIDEO_DRIVER=dummy SDL_AUDIO_DRIVER=dummy
MAMEHEADLESS := -noreadconfig -video none -sound none -keyboardprovider none -mouseprovider none \
	-joystickprovider none -uifontprovider none -skip_gameinfo
MAXSECONDS ?= 120

IMG := $(BUILD)/arcade
# (REPRO1) MAME's captures that the conversions read, each made by its file rule when it is missing (before `rom`)
FRAME_CAP := $(BUILD)/mame/frame/frame_pal.bin
STAGE_CAP = $(BUILD)/mame/stagepal$(1)/frame_pal.bin

.PHONY: opl4oki v9caped v9game v9inc v9rom v9cap v9map1 v9win v9view v9previews v9k3b v9k3bprev ending look67 look67robots look67props look67ending look67scenery set verify info snap map load scene profile frame stagepal bonus msxbonus mapinfo proto play playerlog audio sound music sfx order stages benchrects framesim who level msxlevel sprites enemies field bike mark rom lab lab6 dasm images seeds test clean film mame walk walk2 v9k
.PHONY: ed25 boss5 missile26 m27magnet m27 m27pal m27sprites m27enemies m27enemies7 m27field m27boom m27gren m27bike m27taker m27robot m27bomb m27w2 m27w3 m27drum m27van m27level m27rifle m27bpj

# A stage's joined play field for the MSX (tools/msxlevel.py; build/conv/stage<N>.til/.map/.pal/.png):
# SCREEN 5 tiles, map and the joint palette (RoboCop at 1-7), in robocop2's formats.
# (build/msx is the iCloud-synced folder for the files sent to the user: candidates only.)
# The stage's still objects (tools/levelprops.py: stage 1's police car; a layer for each VDP) go into its tiles.
# This is stage 1's rule (its palette fitted and frozen); maps 2-7 are converted by m27level, below.
# (F7u) maps 3 and 5 were shown under stage 1's palette (the set st1) until their own steps; this rule still
# converts them against stage1.pal, but the ROM shows both from m27level under their own palettes (M27MAPS:
# map 3 since F8a, map 5 since F10a).
msxlevel: level
	$(VPYTHON) -I tools/levelprops.py "$(SET)" $(IMG)/maincpu.bin $(LEVEL_DUMP)/frame_pal.bin \
		$(LEVEL_DUMP)/frame_palx.bin $(STAGE) $(BUILD)/level/stage$(STAGE)_joined.png \
		$(BUILD)/level/stage$(STAGE)_props.png
	$(VPYTHON) -I tools/msxlevel.py $(BUILD)/level/stage$(STAGE)_joined.png $(LEVEL_DUMP)/frame_pal.bin \
		$(LEVEL_DUMP)/frame_palx.bin $(BUILD)/conv stage$(STAGE) $(BUILD)/level/stage$(STAGE)_props.png \
		$(BUILD)/level/stage$(STAGE)_props58.png $(if $(filter 1,$(STAGE)),,--pal $(BUILD)/conv/stage1.pal)
	$(VPYTHON) -I tools/ground.py $(IMG)/maincpu.bin $(STAGE) $(BUILD)/conv/stage$(STAGE).png $(BUILD)/conv/stage$(STAGE)

# Maps 2-7's look (tools/m27.py; docs/FULL_PORT_PLAN.md 8.6: option A with red), in build/conv/m27: the
# pictures every map 2-7 shares, converted once against the entries those maps' palettes have in common
# (`make m27`), and each map's scenery under its own palette (`make m27level STAGE=N`). Stage 1's
# conversions (build/conv) stay as they are; the object targets read them (--base): RoboCop's delta is
# made against stage 1's blob, the equates the engine assembles must be stage 1's, the motorcycle is
# stage 1's pictures. The arcade's colours come from map 2's palette dump (make stagepal STAGE=2: its
# object palettes 0, 4, 8, 10 and 12 are the same in maps 2-7's dumps). tools/convsets.py lists which
# files each map shows. The rom target does not read build/conv/m27 yet (the engine's step wires it).
M27 := $(BUILD)/conv/m27
M27_DUMP := $(BUILD)/mame/stagepal2
M27_IN = "$(SET)" $(IMG)/maincpu.bin $(M27_DUMP)/frame_pal.bin $(M27_DUMP)/frame_palx.bin $(M27)/pal2.pal $(M27)
# The enemies of the blob EN2, one facing each (tools/msxenemies.py --en2: TYPE[:PAL|:any][@FACE][*SCALE]):
# the thugs $01 in the object palettes 8, 12 and 10, the gunman $02 (the fall of one killed up high, and
# of a $01 killed on a ledge: palette 12 too), $2B, the thrower $1D (stored facing left: the facing the
# arcade shows), the motorcycle $05 (shown as sprites on the ticks its own routine does not run), its
# explosions $0E and its wheels $06, the hostages $04 and the chainsaw thug $09 at 75 % (F5's b3b); map 4's end:
# $29, the man RoboCop arrests (F7h4: at 75 %, EN2's eleventh bank)
# THUG1: THUG100=1 draws $$09, $$0F and $$29 at 100 % (tools/m27.py FREE_FULL, "never a lost colour"). THUG5f made it
# the default (the user's order: the thugs at 100 %); THUG100=0 builds the former 75 %. mkrom.py's default follows it.
THUG100 ?= 1
export THUG100
THUG_S := $(if $(filter 1,$(THUG100)),,*0.75)
M27_TYPES := 01:8 01:12 01:any 02:8 02:12 02:any 2b:any 1d@1 05 0e 06 04:9 04:10 09$(THUG_S) 0f$(THUG_S) 08 12 29$(THUG_S)
m27pal:
	@mkdir -p $(M27)
	$(PYTHON) -I tools/m27.py pal 2 $(M27)/pal2.pal
# RoboCop's maps 2-7 set (robocop_spr.bin, .npz, .png: the reference) and its delta beside stage 1's blob
# (robocop_delta.bin, .inc: the ROM's)
m27sprites: sprites m27pal
	$(VPYTHON) -I tools/msxsprites.py $(M27_IN) --m27 --base $(BUILD)/conv
# The enemies: enemies2.bin, .inc, .npz, .png
m27enemies: enemies m27pal
	$(VPYTHON) -I tools/msxenemies.py $(M27_IN) --m27 --en2 --base $(BUILD)/conv $(M27_TYPES)
# (F12c9) With M7_ON 1: EN2 with map 7's president $28 after the shared types (option A, F12c2's face), converted under
# map 7's own arcade palette (stagepal7: its object palette 5 is not stage 2's): $(M27)/m7/enemies2.*, then the ROM's EN2.
# Only his held frames 5 and 6 (msx/kid27.asm) have pictures of their own; frames 1-4 and 7-9 alias frame 5 (--frames:
# all nine cost a bank more, and the far banks then reached bank 258); a step that shows them drops --frames. Its last
# bank's zero tail is cut at a 2 KiB boundary (tools/mkrom.py tail_slots gives it to the tile strips: a strip bank less),
# and the ROM step places it after the other high blobs (mkrom.py --en2last): the 254 banks of 256 stay 254
m27enemies7: enemies m27pal
	$(VPYTHON) -I tools/msxenemies.py "$(SET)" $(IMG)/maincpu.bin $(M27_DUMP)/frame_pal.bin $(M27_DUMP)/frame_palx.bin \
		$(M27)/pal2.pal $(M27)/m7 --m27 --en2 --base $(BUILD)/conv \
		--arc 28=$(BUILD)/mame/stagepal7/frame_pal.bin,$(BUILD)/mame/stagepal7/frame_palx.bin --frames 28=1,2,3,4,5,6 $(M27_TYPES) 28
	$(PYTHON) -I -c "import sys; p = sys.argv[1]; b = open(p, 'rb').read(); open(p, 'wb').write(b[:-(-len(b.rstrip(bytes(1))) // 2048) * 2048])" \
		$(M27)/m7/enemies2.bin
# The gunman up high's atlas in the object palettes 10 (field.bin, .npz, .png) and 8 (field8.bin, .npz, .png)
m27field: field m27pal
	$(VPYTHON) -I tools/msxfield.py $(M27_IN) --m27 --opal 10 --base $(BUILD)/conv
	$(VPYTHON) -I tools/msxfield.py $(M27_IN) --m27 --opal 8 --base $(BUILD)/conv
# The crates' explosion (boom.bin, .npz, .png) and the grenade (gren.bin, .npz)
m27boom: boom m27pal
	$(VPYTHON) -I tools/msxboom.py $(M27_IN) --m27 --base $(BUILD)/conv
m27gren: gren
	$(VPYTHON) -I tools/msxgren.py "$(SET)" $(M27) --m27 --base $(BUILD)/conv
# The motorcycle: a conversion of its own in maps 2-7's colours, the rider in olive as the arcade's (the blob
# BK27, bike.bin; stage 1's slabs and bike_tab.inc; bike.npz for the checks; bike.png beside the recolour table)
m27bike: bike m27pal
	$(VPYTHON) -I tools/msxbike.py $(M27_IN) --m27 --own --base $(BUILD)/conv
# The hostage taker drawn by the VDP (tools/msxtaker.py, F5's b2): TK27, taker.bin, taker_tab.inc, taker.npz,
# taker.png (the arcade's and the MSX's pictures)
m27taker: m27pal
	$(VPYTHON) -I tools/msxtaker.py $(M27_IN)
# (F12c4) Map 7's kidnapper $27 drawn by the VDP as the taker is (tools/msxkid.py --rom): the blob KD27, kid.bin,
# kid_tab.inc (msx/bikevdp.asm's class $27 with M7_ON 1), kid.npz, kid27.png
# (F12c7) with map 7's own arcade palette (build/mame/stagepal7: palette 2 there is his tan face and olive suit;
# stagepal2's is greys) and option C's entries (tools/msxkid.py SUIT27, SHADE27)
M27_DUMP7 := $(BUILD)/mame/stagepal7
m27kid: m27pal
	$(VPYTHON) -I tools/msxkid.py "$(SET)" $(IMG)/maincpu.bin $(M27_DUMP7)/frame_pal.bin $(M27_DUMP7)/frame_palx.bin \
		$(M27)/pal2.pal $(M27) --rom
# (F10f3) The dome robots' VDP pictures (tools/msxrobot.py): robot<N>.bin (the blob RB<N>), .inc, .npz, .png under map N's
# colours. Maps 5-7 give the same bytes (the arcade's object palettes and the shared entries are the same); the ROM
# takes RB5 with RBV=1 only (a lab build: no drawing job yet, F10f4)
m27robot: m27pal
	$(VPYTHON) -I tools/msxrobot.py "$(SET)" $(IMG)/maincpu.bin $(BUILD)/mame/stagepal5/frame_pal.bin $(BUILD)/mame/stagepal5/frame_palx.bin $(M27)/stage5.pal $(M27) 5
	$(VPYTHON) -I tools/msxrobotf.py $(M27)/robot5.npz $(M27)/robot5f.bin
	$(PYTHON) -I tools/robot6homes.py $(M27)/robot5.bin $(M27)/robot5_pcs.inc $(M27)/robot5_homes6.inc
# (BM3) The dome robots' bomb as the look (C) (tools/msxbomb.py): bomb5.bin (the blob BMB: the ball's two OR sprites, the
# burst's six pictures at 2/3 for the VDP), .inc, .npz, .png under map 5's colours; the ROM takes BMB with RBV=1 only
m27bomb: m27pal
	$(VPYTHON) -I tools/msxbomb.py "$(SET)" $(IMG)/maincpu.bin $(BUILD)/mame/stagepal5/frame_pal.bin $(BUILD)/mame/stagepal5/frame_palx.bin $(M27)/stage5.pal $(M27) 5
# Weapon 2's shot as two sprites a direction (tools/msxw2.py, F5's b4c): w2_tab.inc (msx/solids.asm includes it),
# w2_pv.inc (b4g: its ten pictures for item D as 4-bpp rows), w2.npz for the checks, w2.png (the arcade's pictures
# beside the MSX's)
m27w2: m27pal
	$(VPYTHON) -I tools/msxw2.py "$(SET)" $(M27_DUMP)/frame_pal.bin $(M27_DUMP)/frame_palx.bin $(M27)/pal2.pal $(M27)
# The flying drum, SO-05 (tools/msxdrum.py, F5's b4h): drum.bin (the blob DF27: $E's picture, then $F's, each
# 16-px column mirrored in its place), drum.inc (msx/drumvdp.asm includes it), drum.npz for the checks, drum.png
# (the arcade's and the MSX's pictures); b4f's approved colours (build/m2/f5/b4f/lab/drumprev.py)
m27drum: m27pal
	$(VPYTHON) -I tools/msxdrum.py "$(SET)" $(M27_DUMP)/frame_pal.bin $(M27_DUMP)/frame_palx.bin $(M27)/pal2.pal $(M27)
# map 2's van $0C at 100 % (F5's b6): its pieces in map 2's colours, the blob VAN27 (tools/msxvan.py)
m27van: m27pal
	$(VPYTHON) -I tools/msxvan.py "$(SET)" $(IMG)/maincpu.bin $(M27_DUMP)/frame_pal.bin $(M27_DUMP)/frame_palx.bin $(M27)/pal2.pal $(M27)
# Map 4's lift platform (tools/msxlift.py, F7b): liftpic.inc (msx/far10.asm includes it: the picture msx/liftvdp.asm
# draws), lift.npz for the checks, lift.png (the arcade's picture beside the MSX's); from map 4's palette dump (make
# stagepal STAGE=4) and its scenery's palette (make m27level STAGE=4)
# Map 4's boss set (tools/msxboss4.py, F7f): the two $22 vehicles, their arms, claws and riders at 100 % in map 4's
# colours, the blob BS4 (boss4.bin, boss4.inc, boss4_tab.inc: msx/far11.asm includes it), boss4.npz for the checks,
# boss4.png (the arcade's group beside the MSX's); from map 4's palette dump (make stagepal STAGE=4) and its scenery's
# palette (make m27level STAGE=4)
m27boss4:
	$(VPYTHON) -I tools/msxboss4.py "$(SET)" $(IMG)/maincpu.bin $(BUILD)/mame/stagepal4/frame_pal.bin $(BUILD)/mame/stagepal4/frame_palx.bin $(M27)/stage4.pal $(M27)
m27lift:
	$(VPYTHON) -I tools/msxlift.py "$(SET)" $(BUILD)/mame/stagepal4/frame_pal.bin $(BUILD)/mame/stagepal4/frame_palx.bin $(M27)/stage4.pal $(M27)
# Map 4's presses (tools/msxpress.py, F7t2a; F7t3b): presspic.inc (msx/far16.asm includes it: the pictures
# msx/pressvdp.asm composes), press.npz for the checks, press.png; from map 4's palette dump and its scenery's palette
m27press:
	$(VPYTHON) -I tools/msxpress.py "$(SET)" $(IMG)/maincpu.bin $(BUILD)/mame/stagepal4/frame_pal.bin $(BUILD)/mame/stagepal4/frame_palx.bin $(M27)/stage4.pal $(M27)
# Map 3's falling slabs (tools/msxslab.py, F8b): slabpic.inc (msx/far17.asm includes it), slab.npz for the checks,
# slab.png; from map 3's palette dump and its scenery's palette
# Map 3's boss (tools/msxcrane.py, F8c): the cab, the ball and the operator as VDP pieces (the blob CRN3, crane.inc,
# crane_tab.inc: msx/far25.asm includes it), crane.npz for the checks, crane.png (the preview beside MAME's picture)
m27crane:
	$(VPYTHON) -I tools/msxcrane.py "$(SET)" $(IMG)/maincpu.bin $(BUILD)/mame/stagepal3/frame_pal.bin $(BUILD)/mame/stagepal3/frame_palx.bin $(M27)/stage3.pal $(M27)
m27slab:
	$(VPYTHON) -I tools/msxslab.py "$(SET)" $(IMG)/maincpu.bin $(BUILD)/mame/stagepal3/frame_pal.bin $(BUILD)/mame/stagepal3/frame_palx.bin $(M27)/stage3.pal $(M27)
# Map 3's clamp pair (tools/msxclamp.py, F8b5): clamppic.inc (msx/far17.asm includes it), clamp.npz for the checks,
# clamp.png; from map 3's palette dump and its scenery's palette
m27clamp:
	$(VPYTHON) -I tools/msxclamp.py "$(SET)" $(IMG)/maincpu.bin $(BUILD)/mame/stagepal3/frame_pal.bin $(BUILD)/mame/stagepal3/frame_palx.bin $(M27)/stage3.pal $(M27)
# Maps 6-7's lift cage (tools/msxcage.py, M6a2): cagepic.inc (msx/far21.asm includes it: the picture msx/cagevdp.asm
# draws), cage.npz for the checks, cage.png (the arcade's picture beside the MSX's); from map 6's palette dump (make
# stagepal STAGE=6) and its scenery's palette (make m27level STAGE=6)
m27cage:
	$(VPYTHON) -I tools/msxcage.py "$(SET)" $(BUILD)/mame/stagepal6/frame_pal.bin $(BUILD)/mame/stagepal6/frame_palx.bin $(M27)/stage6.pal $(M27)
# Map 6's robots' own sets (tools/msxboss6.py, M6a5): $2C v2 (ED-209's 8 bodies and 3 guns) and $2A v2 ($2D's 8
# bodies) at 80 %, straight to map 6's palette, one facing stored (the other mirrored while loading): the blobs
# B6C (boss6c.bin) and B6A (boss6a.bin, BS5's strips), their .inc, boss6_cells.inc (the tables, for M6c), boss6.npz
# and boss6.txt; from map 6's palette at the fight (boss6pal's dump when there, else stagepal6's: the same, V)
m27boss6:
	$(VPYTHON) -I tools/msxboss6.py "$(SET)" $(BUILD)/arcade/maincpu.bin $(BUILD)/mame $(M27)
m27: m27sprites m27enemies m27field m27boom m27gren m27bike m27taker m27robot m27bomb m27w2 m27w3 m27drum m27van m27lift m27rifle m27boss4 m27press m27magnet m27slab m27clamp m27crane m27cage m27boss6
# LK67's look previews of maps 5-7 and the ending: pictures and reports in LOOK67, nothing the ROM reads. The robots of
# maps 5-7 at their scales and with other maps' sets reused (tools/msxrobots.py), maps 6-7's cage, laser $18, missile
# $26, kidnapper $27 and president $28 (tools/msxprops67.py), the ending's picture, skyline strip and credits
# (tools/msxending.py), maps 6 and 7's scenery under their palette candidates (tools/scenecmp.py). They read make
# stagepal STAGE=5, 6 and 7's dumps (and make frame's), make level STAGE=6 and 7's pictures and the dossiers' MAME
# captures (DOSSIER: build/dossier, docs/dossiers).
LOOK67 := $(BUILD)/lk67
DOSSIER ?= $(BUILD)/dossier
# (REPRO1) the ending's capture: dossier F9F13's run 2 (its ending/ending.lua, now tools/mameending.lua), made by its
# file rule (below `ending`) when it is missing
ENDING_CAP = $(BUILD)/mame/ending
look67robots: images
	$(VPYTHON) -I tools/msxrobots.py "$(SET)" $(IMG)/maincpu.bin $(BUILD)/mame "$(LOOK67)" --snaps "$(DOSSIER)"
look67props: images
	$(VPYTHON) -I tools/msxprops67.py "$(SET)" $(IMG)/maincpu.bin $(BUILD)/mame "$(LOOK67)" --snaps "$(DOSSIER)"
look67ending: images
	$(VPYTHON) -I tools/msxending.py "$(SET)" $(IMG)/maincpu.bin "$(ENDING_CAP)/pal_1200.bin" "$(ENDING_CAP)/palx_1200.bin" \
		"$(ENDING_CAP)/snap/robocop" "$(LOOK67)"
# a map's scenery under a candidate: $(1) the map, $(2) a or b (tools/m27.py opt), $(3) its folder's tag, $(4) overrides
define LOOK67_SCENE
	$(PYTHON) -I tools/m27.py opt $(1) $(2) "$(LOOK67)/m$(3)/m$(3).pal" $(4)
	$(VPYTHON) -I tools/msxlevel.py $(BUILD)/level/stage$(1)_joined.png $(BUILD)/mame/stagepal$(1)/frame_pal.bin \
		$(BUILD)/mame/stagepal$(1)/frame_palx.bin "$(LOOK67)/m$(3)" stage$(1) --pal "$(LOOK67)/m$(3)/m$(3).pal"
endef
# map 6 under (a) and (b); map 7 under (a), and with entry 8 = 123 (the president's blue: tools/msxprops67.py's search)
look67scenery:
	$(MAKE) level STAGE=6
	$(MAKE) level STAGE=7
	$(call LOOK67_SCENE,6,a,6a,)
	$(call LOOK67_SCENE,6,b,6b,)
	$(call LOOK67_SCENE,7,a,7a,)
	$(call LOOK67_SCENE,7,a,7a8,8=123)
	$(VPYTHON) -I tools/scenecmp.py $(BUILD)/level/stage6_joined.png "$(LOOK67)/scenery6.png" \
		"Map 6: (a) the dark green 010 kept, (b) the lamps' blue 245 kept (1:1)" \
		"(a)=$(LOOK67)/m6a/stage6.png" "(b)=$(LOOK67)/m6b/stage6.png"
	$(VPYTHON) -I tools/scenecmp.py $(BUILD)/level/stage7_joined.png "$(LOOK67)/scenery7.png" \
		"Map 7: (a), and (a) with entry 8 = 123 for the president's suit (1:1)" \
		"(a)=$(LOOK67)/m7a/stage7.png" "(a), 8 as 123=$(LOOK67)/m7a8/stage7.png"
look67: look67robots look67props look67ending look67scenery
# A map's scenery under its own palette (STAGE=2..7): build/conv/m27/stage<N>.til, .map, .pal, .png, .gnd
# and, with the police car of maps 2-5 (its props drawn with the map's own palette dump: make stagepal
# STAGE=N), .v58, .anim, .anim58 and _58.png. tools/msxlevel.py stops if the light's hand map finds no
# colour of its own in the light's cell.
# Map 2's scenery pieces (the rubble and the railings, $0A and $0B: F5's b5) are drawn into its tiles, their opaque
# pixels written to .pieces (tools/levelprops.py), where msx/pieces.asm masks the sprites.
M27_CAR = $(filter 2 3 4 5 6 7,$(STAGE))
m27level: level
	@mkdir -p $(M27)
	$(if $(M27_CAR),$(VPYTHON) -I tools/levelprops.py "$(SET)" $(IMG)/maincpu.bin $(LEVEL_DUMP)/frame_pal.bin \
		$(LEVEL_DUMP)/frame_palx.bin $(STAGE) $(BUILD)/level/stage$(STAGE)_joined.png \
		$(BUILD)/level/stage$(STAGE)_props.png $(M27)/stage$(STAGE).pieces)
	$(VPYTHON) -I tools/msxlevel.py $(BUILD)/level/stage$(STAGE)_joined.png $(LEVEL_DUMP)/frame_pal.bin \
		$(LEVEL_DUMP)/frame_palx.bin $(M27) stage$(STAGE) $(if $(M27_CAR),$(BUILD)/level/stage$(STAGE)_props.png \
		$(BUILD)/level/stage$(STAGE)_props58.png) --m27 $(STAGE)
	$(VPYTHON) -I tools/ground.py $(IMG)/maincpu.bin $(STAGE) $(M27)/stage$(STAGE).png $(M27)/stage$(STAGE)
# Weapon 3's shot (F7c, tools/msxw3.py): frame 0's comet by direction as two sprites (msx/solids.asm x_sd_w2d, kinds 5-9):
# w3_tab.inc, w3.npz for the checks, w3.png (the arcade's six frames by kind beside the MSX's sprites); (F7d) item D's
# pictures of it on map 4: pvw3.inc (msx/pvdp.asm pv_ktab's entries 24-33) and w3_pv.inc (msx/far10.asm loads them)
m27w3: m27pal
	$(VPYTHON) -I tools/msxw3.py "$(SET)" $(IMG)/maincpu.bin $(M27_DUMP)/frame_pal.bin $(M27_DUMP)/frame_palx.bin $(M27)/pal2.pal $(M27)
# The big projectiles' VDP pictures (F10e, tools/msxbigproj.py): a projectile type's frames by direction and age
# ($3893E[type], proj_dirs $70D2) for a VDP mover of the play field, too wide for sprites: map 5's flame (type 6,
# BPJ_STAGE 5), later map 4's growing fireball (BPJ_TYPE=3 BPJ_STAGE=4). bpj<type>.bin (the blob), .inc (its layout),
# .npz (the pictures in MSX entries, for the checks), .png (the arcade over the MSX); from the map's palette dump
# (make stagepal STAGE=N) and its scenery's palette (make m27level STAGE=N), palette 4's hand map. Not in the ROM yet.
BPJ_TYPE ?= 6
BPJ_STAGE ?= 5
m27bpj:
	$(VPYTHON) -I tools/msxbigproj.py "$(SET)" $(IMG)/maincpu.bin $(BUILD)/mame/stagepal$(BPJ_STAGE) $(M27)/stage$(BPJ_STAGE).pal $(BPJ_TYPE) $(M27)
# The rifle sniper's dropped rifle (F7d, tools/msxrifle.py): solid_frames[5], cells $95-$97 in palette 0, as three
# sprites (msx/far10.asm x_rfxy10, x_rfcol10): rifle.inc, rifle.npz for the checks, rifle.png (the arcade's above the
# MSX's); from map 4's palette dump (make stagepal STAGE=4) and its scenery's palette (make m27level STAGE=4)
m27rifle:
	$(VPYTHON) -I tools/msxrifle.py "$(SET)" $(BUILD)/mame/stagepal4/frame_pal.bin $(BUILD)/mame/stagepal4/frame_palx.bin $(M27)/stage4.pal $(M27)
# Map 4's magnet ($21) as a picture of the play field (F7t1b, tools/msxmagnet.py): its frame in map 4's scenery
# palette and the chain's four phase cells (magnet.npz, magnet.txt), and a preview (magnet.png; with MAGSNAPS, a
# folder of tools/mamewalk.lua snapshots, and MAGTRACE, its trace.txt, MAME's pictures beside the model)
m27magnet:
	$(VPYTHON) -I tools/msxmagnet.py "$(SET)" $(IMG)/maincpu.bin $(BUILD)/mame/stagepal4/frame_pal.bin $(BUILD)/mame/stagepal4/frame_palx.bin $(M27)/stage4 $(M27) $(MAGSNAPS) $(MAGTRACE)

# The other maps in the ROM (tools/mkrom.py --map: each one's converted play field, ground and spawn
# list, build/rom/spawn<N>.bin; maps of one 256-line page until the vertical scroll): MAPS.
# (M6d, 2026-11-26) Map 6 (round 8, OCP) is in the product: M6_ON=1 by default, so round 8 follows round 7 and the
# ending follows round 8; the cheat chain's F2 held with F5 (msx/far3.asm) leads to it. M6_ON=0 leaves it out of the
# ROM (no scenery, spawn list or sets of its own; FAR20 (its robots) and FAR21 (its cage) kept as `--far -`, FAR28 and
# FAR29 left out): round 8's map then has no st_tab row and msx/far2.asm fg_next passes over it as over any map not
# converted yet, so the ending follows map 5, as on main before M6d (M6a5-M6d1's product).
M6_ON ?= 1
M6MAP = $(if $(filter 1,$(M6_ON)),6)
# (F12a) Map 7 (round 9, the OMNI tower): M7_ON=1 puts in its scenery (palette (a), its solids: make m27level STAGE=7),
# spawn list, st_tab row (tune 7, 5 minutes), its 7 lifts (the long one checkpointed) with map 6's cage, its types
# (msx/far6.asm ty_m7) and its last scene (the hit, the rescue, the dialogue, then the ending); F1 held with F5 in a
# cheat build leads to it (msx/far3.asm).
# (F12d1, 2026-11-28) Map 7 is in the product: M7_ON=1 by default, so round 9 follows round 8 and the ending follows
# round 9. M7_ON=0 leaves it out of the ROM: the ending follows round 8, as on main before F12d1 (90e69bb), byte for
# byte.
M7_ON ?= 1
# (SND1; TB138, 2026-11-28) SCCFX_ON=1 by default since test138: the in-game effects as SCC voices with PSG noise
# on the MSX2 and the MSX2+ (blob SCX, tools/msxsccfx.py; msx/sound.asm syn_try). The turbo R's R800 keeps the PCM, as
# do the voices, the attract's effects and the jingle. SCCFX_ON=0 builds the PCM-only game of main before TB138.
# (K5) The V9990 edition (V9K_ROM=1) runs on the R800 only: no SCC effects (their blob and code out).
SCCFX_ON ?= $(if $(filter 1,$(V9K_ROM)),0,1)
M7MAP = $(if $(filter 1,$(M6_ON)),$(if $(filter 1,$(M7_ON)),7))
# (REPRO1) map 7's sets join `make m27` here, below M7MAP: a rule's prerequisites are expanded as it is read, and the
# m27 line's own $(if $(M7MAP),m27kid m27enemies7) above it always came out empty
m27: $(if $(M7MAP),m27kid m27enemies7)
MAPS ?= 5 2 3 4 $(M6MAP) $(M7MAP)
# The game (msx/game.asm) as a Konami SCC MegaROM: build/rom/game.rom, or with TAG=n a test build
# showing "TEST n": build/rom/game_test<n>.rom. A test build sent to the user is copied by hand into
# build/msx (iCloud), with its notes and SHA-256. (m2mk) In the V9990 edition TAG=n (0-99) is also the number shown over
# the lives and on the turbo R's screen (msx/equ.inc V9_TESTID, rom.inc's TAG); without TAG the release: no number and
# no test-only code (`if V9_TESTID`)
TAG ?=
# RoboCop's losses x DAMAGE (the arcade's own: 1); his energy a life (the arcade's default, Medium: 40)
DAMAGE ?= 1
ENERGY ?= 40
# The arcade's DIP "Difficulty" (tools/spawnlist.py --diff: easy, normal, hard, hardest): the enemies' energies
# by their class (energy_by_difficulty $5E18), ED-209's, the projectiles' speed ($768A), and the code's own uses of
# rom.inc DIFF (the bosses of maps 4-6, the claws' presses). Normal, the arcade's factory setting: the user's choice
# of 2026-11-25, after test129 (Hard, their choice of 2026-11-14, was "impossible"). mkrom refuses spawn lists made
# with another one.
DIFF ?= normal
# A cheat build for play tests (robocop2's CHEAT and INVULN; with TAG a test build, without it the release's cheat ROM): CHEAT=1 F5 ends the map at once
# (the shutter, the next round), F4 fills RoboCop's energy; INVULN=1 (with CHEAT=1) no hit takes energy,
# no death a life and the time out kills no more. The ROM: build/rom/game_test<n>_cheat.rom (game_cheat.rom untagged).
CHEAT ?=
INVULN ?=
# P7, several logic ticks a picture when the pictures are slow (tools/mkrom.py --cad MAX,ADAPT,DOWN,ONE[,BOSS4];
# msx/far2.asm x_cad_set): by default up to 4 ticks a picture, map 1 up to 3, map 4's boss fight up to 2 (CAD12, the
# user's CAD1 and CAD2 of 2026-11-28; test137 had 3,8,4,2,2); CAD=1,8,5,1 a tick a picture (the control build)
# (jy10, 2026-12-18) the V9990 edition's round 4, street and fight, at most 2 too. Its rules run from RAM since then: a tick takes
# three fifths of the time that it did when jy7 gave the fight 4 (27.7 ticks a second with 2 then). With 4 no picture of any
# course has more than 3 ticks now; with 2 the slowest 5 s keep 28.6 ticks a second or more (the arcade: 28.7 at its best, 22.6
# with everybody alive) and show up to one picture a second more, and the fight keeps 29.8. On a machine a fifth slower than
# openMSX's model 2 gives the arcade's own pace there with 9 to 12 pictures a second, 4 a faster one with 6 to 9
CAD ?= 4,8,4,3,2
# (UX1a, the user's choices of 2026-11-24) MAG: map 4's magnets, 0 off, 1 on with the chain's links standing still, 2 on
# with the chain sliding as the arcade's; with 1 or 2 they run on the R800 only, the picture waiting for theirs (TM1:
# build/archive/m2/pace/tm1.md; 139 of 237 pictures exact, -49 % ticks a second on the FS-A1GT) (UX1a's draft: its whole picture each moving tick lags 2-3 ticks, so the
# product kept them off until a cheaper design: build/archive/m2/f8/ux1a.md; MAG9-S drew 2's moves from precomposed strips
# at the picture's hold, build/archive/m2/f8/mag9s.md; the user played it on the turbo R and chose it for v1.0, 2026-11-29:
# the product uses 2, the MSX2 and MSX2+ keep no magnets); PCMAPS: the maps whose scenery pieces are drawn in front of the
# sprites through their masks (msx/pieces.asm): map 3's stair flights go behind RoboCop, the cheapest way (its 9 banks
# of strips out of the ROM, no masks, no scan)
MAG ?= 2
# (K5) The V9990 edition: no map's pieces (the V9958's sprite masks; 0 names no map).
PCMAPS ?= $(if $(filter 1,$(V9K_ROM)),0,2$(comma)5)
# (TRX1) PCR8: the maps whose pieces mask the sprites on the turbo R's R800 only (map 3's stair flights: the user's
# decision, 2026-11-28), through FAR24's copy of msx/pieces.asm and a 1-bit blob (tools/mkrom.py); empty: none
PCR8 ?= $(if $(filter 1,$(V9K_ROM)),,3)
# A lab build's switch (tools/mkrom.py --lab N: LAB in rom.inc, 0 in the product): the lab numbers of
# docs/F5_DESIGN.md section 9 (91: stage 1's left-facing thugs drawn mirrored in maps 2-7). Never shipped.
LAB ?=
# (BM3h) Map 5's dome robots ($1C, msx/far23.asm, their pictures and bombs in FAR27 and the blobs RB5, RBF, BMB): on in
# the product since BM3h (m5j and b5x exact on the Expert, the HB-F1XDJ and the turbo R). RBV=0: a lab build without them.
# Exported: tools/mkrom.py reads it from the environment.
RBV ?= 1
export RBV
# (M6b2d) Map 6's dome robots live at once (msx/far23.asm rb_room; the others wait in RB_PQ): 1 or 2 (RB_N's blocks);
# all 16 of the climb's records appear from 4 on (m6s1.md), which needs RB_N 4 on map 6 (m6b2d.md). Exported: tools/mkrom.py
# reads it from the environment (tools/labrom.sh: set it in labrom's environment, RB_CAP=1 tools/labrom.sh ...).
# The user chose 1 (2026-11-25, M6b2e): one live robot at a time on map 6.
RB_CAP ?= 1
export RB_CAP
# (K3e) CROWDS=0: maps 1-2's crowd slots off, release 1.0.0's caps (docs/V9990_CROWDS.md): the V9990 build's switch while
# the crowds' lines would carry more than 16 sprites (the V9990 drops the extra pieces)
CROWDS ?= 1
export CROWDS
# The maps that show maps 2-7's set (tools/convsets.py BUILT; docs/FULL_PORT_PLAN.md 3.1: map by map), a
# comma list: their scenery from build/conv/m27 under their own palette (`make m27level STAGE=N`), RoboCop's
# delta, the gunman's atlases, the explosion, the grenade and the bike's colours (`make m27`: tools/mkrom.py
# --m27, msx/far4.asm x_map_set); the others show stage 1's set and palette until their own step
M27MAPS ?= 2,4,3,5$(if $(M6MAP),$(comma)6)$(if $(M7MAP),$(comma)7)
# The maps whose enemies' pictures come from the blob EN2 (tools/mkrom.py --en2: st_tab's st_ebank;
# F5a a5), and the blob (tools/msxenemies.py --en2): the maps that show maps 2-7's set
EN2MAPS ?= $(M27MAPS)
EN2BLOB ?= $(BUILD)/conv/m27/$(if $(M7MAP),m7/)enemies2.bin
comma := ,
# (R12, docs/ROM_ROOM_PLAN.md A1) the blobs' order is their banks' (tools/mkrom.py: a blob never takes a bank whose
# low 6 bits are 3Fh, so one that would straddle bank 191 or 255 starts past it and leaves a hole): blobs of 5
# banks or fewer go before any blob that would straddle 191 or 255. TK27 (2) and VAN27 (3) fill 186-190, which BK27
# left empty when it came first; the far banks go last
# (m2a) The V9990 edition (V9K_ROM=1) leaves out every MSX2-only picture of maps 1-2 and maps 2-7's set: VAN27, DF27,
# BK27, FL27, FL28, BM27, GN27, SPD (RoboCop's maps 2-7 delta: spr_hb stays SPR_BANK, tools/mkrom.py), and map 1's FLD,
# BM and GN, as "@" stubs (NAME_BANK 1, the .inc kept); their readers are gated with V9K, tools/stublint.py checks it.
# Map 1's BIKE and ED stay: the motorcycle's set loads and slab jobs (msx/bikevdp.asm) time ED-209's arrival (msx/ed209.asm
# et_w0 waits for no job left), and el_line still maps ED in that arrival (build/archive/m2a/m2a.md)
M27BLOBS = --m27 $(M27MAPS) --blobhi SPD=$(if $(filter 1,$(V9K_ROM)),@)$(strip $(M27)/robocop_delta.bin) --blobhi FL27=$(if $(filter 1,$(V9K_ROM)),@)$(strip $(M27)/field_z.bin) \
		--blobhi FL28=$(if $(filter 1,$(V9K_ROM)),@)$(strip $(M27)/field8_z.bin) --blobhi BM27=$(if $(filter 1,$(V9K_ROM)),@)$(strip $(M27)/boom.bin) --blobhi GN27=$(if $(filter 1,$(V9K_ROM)),@)$(strip $(M27)/gren.bin) \
		--blobhi TK27=$(if $(filter 1,$(V9K_ROM)),@)$(strip $(M27)/taker.bin) --blobhi VAN27=$(if $(filter 1,$(V9K_ROM)),@)$(strip $(M27)/van.bin) \
		--blobhi DF27=$(if $(filter 1,$(V9K_ROM)),@)$(strip $(M27)/drum.bin) --blobhi BK27=$(if $(filter 1,$(V9K_ROM)),@)$(strip $(M27)/bike.bin) --blobhi BS4=$(if $(filter 1,$(V9K_ROM)),@)$(strip $(M27)/boss4.bin) \
		--blobhi CRN3=$(if $(filter 1,$(V9K_ROM)),@)$(strip $(M27)/crane.bin) $(if $(filter 1,$(RBV)),--blobhi RB5=$(if $(filter 1,$(V9K_ROM)),@)$(strip $(M27)/robot5.bin) --blobhi RBF=$(if $(filter 1,$(V9K_ROM)),@)$(strip $(M27)/robot5f.bin) --blobhi BMB=$(if $(filter 1,$(V9K_ROM)),@)$(strip $(M27)/bomb5.bin))
# each map's spawn list (tools/spawnlist.py: map 1's the blob SPN, the others' build/rom/spawn<N>.bin), one
# recipe line a map (tools/labrom.sh reads them one by one); mkrom refuses a list in an older format
define SPAWN_MAP
	$(PYTHON) -I tools/spawnlist.py $(IMG)/maincpu.bin --stage $(1) --inc $(BUILD)/rom/spawn$(1).inc --diff $(DIFF)

endef
# The maps' facts (tools/mapinfo.py, from the 68000 program): build/conv/maps.json, the camera's locks and the
# lifts tools/mkrom.py builds (F7u: a tree regenerated with make had none, and mkrom built no locks and no lift).
mapinfo: images
	$(PYTHON) -I tools/mapinfo.py $(IMG)/maincpu.bin $(BUILD)/conv/maps.json

# The ending (tools/msxending.py, F13a; msx/far13.asm): the picture, the skyline strip, the palette, the credits' rows
# and glyphs: build/conv/ending/ending.bin (blob END: ending_z.bin, packed by tools/zxpics.py) and ending_tab.inc, from the dossier's MAME capture (its palette
# dump at frame 1200 and its snapshots, the checks'); ENDING_PORTLINE, rows of the port's own after the credits
# ("A|B", 12 characters a row, "" a blank one): the unofficial fan-port line and the port's author (the user's
# choice, 2026-11-24: "colocar meu nome no port")
ENDING_PORTLINE ?= UNOFFICIAL|FAN PORT||MSX PORT BY|RODRIGO|G. M. GARCIA
# (ote) and what the V9990 edition's ending says behind them (tools/v9k/ote/mkv9end.py), a | between two lines or two names: the thanks, each line 12 characters at the most, then the
# testers' names, each whole, under a heading of their own (TESTERS:); one longer than 12 characters goes on in the next line. 52 lines at the most with the fan-port line's six. The arcade's
# letters have A to Z, a to z, 0 to 9, the space and . - & ' / + ( ) : and no accents: the build stops then. The words are the user's (2026-12-24)
ENDING_THANKS ?= Special|Thanks to|Facebook|Community|MSX BRASIL|OFICIAL|for ROM|hardware|testing:
ENDING_TESTERS ?= Carlos A. F. D'Agnone|Julio Kawamoto|Jorge Naruo|Daniel Ferreira|Daniel Ravazzi
ending: images $(ENDING_CAP)/pal_1200.bin
	$(VPYTHON) -I tools/msxending.py "$(SET)" $(IMG)/maincpu.bin "$(ENDING_CAP)/pal_1200.bin" "$(ENDING_CAP)/palx_1200.bin" \
		"$(ENDING_CAP)/snap/robocop" $(BUILD)/conv/ending --rom $(BUILD)/conv/ending $(if $(ENDING_PORTLINE),--portline "$(ENDING_PORTLINE)")
	$(PYTHON) -I tools/zxpics.py ending $(BUILD)/conv/ending/ending.bin $(BUILD)/conv/ending/ending_z.bin
# (REPRO1) the ending's MAME capture (tools/mameending.lua, END_AT=950, no input: frames 948-7550, 131 s of play): the
# palette dumps at t 330, 1200 and 3000, a snapshot a second, log.txt
$(ENDING_CAP)/pal_1200.bin: tools/mameending.lua
	@rm -rf "$(ENDING_CAP)" && mkdir -p "$(ENDING_CAP)"
	cd "$(ENDING_CAP)" && $(MAMEENV) END_AT=950 $(MAME) $(MAMEHEADLESS) -rompath "$(CURDIR)/arcade" -nothrottle \
		-seconds_to_run 200 -autoboot_script "$(CURDIR)/tools/mameending.lua" robocop > run.log 2>&1

# (ROOM1, INT2) The far banks in order: FAR15 is F13b's (BEST PLAYERS); FAR16 and FAR17 kept as `--far -` (map 4's
# leftovers, map 3) until those steps merge; FAR18 (the sprite budget, the play-field objects' job, map 1's ITEM marker) and FAR19 (cold
# code) go after the blobs; FAR20 map 6's robots (M6a4: msx/boss6.asm) and FAR21 map 6's (M6a2: the lifts' cage,
# msx/cagevdp.asm), both with M6_ON=1 only (else `--far -`), and FAR29 their logic (M6c3c: msx/boss6l.asm, M6_ON=1 only); FAR22 map 7's
# (F12b0: msx/far22.asm, $25 and $26's logic); FAR23 (F10b: map 5's fixed fighters, msx/far23.asm); FAR24 (F7t2c: map 4's second
# leftovers, msx/far24.asm) (tools/mkrom.py: the banks past the sound's bank 3Fh)
# (F12b1) With M7_ON 1 (map 7): the blobs ED7 ($25's cells, tools/msxed25.py) and M26 ($26's sprites, tools/msxmiss26.py),
# and their conversions run before the ROM step; map 7's boss bank is FAR22 (tools/mkrom.py boss_bank).
# (REPRO1) What `make rom` reads under build/ beyond its phony prerequisites' outputs, each made by a file rule when it
# is missing, so that one `make rom` in a fresh clone (arcade/robocop.zip only) builds the release's ROM: MAME's captures
# (make frame: stage 1's palette and frame; make stagepal STAGE=N: maps 2-7's palettes; the ending's: ENDING_CAP) and
# maps 2-7's conversions (make m27level STAGE=N for each map of M27MAPS, then make m27 boss5 once: the object targets
# read maps 3-6's scenery). A file already there is kept: after a tool's change, run its target by hand.
$(FRAME_CAP):
	$(MAKE) --no-print-directory frame
$(BUILD)/mame/stagepal%/frame_pal.bin:
	$(MAKE) --no-print-directory stagepal STAGE=$*
M27_LEVELS = $(foreach m,$(subst $(comma), ,$(M27MAPS)),$(M27)/stage$(m).til)
$(M27)/stage%.til:
	$(MAKE) --no-print-directory m27level STAGE=$*
# maps 2-7's sets: one run of make m27 boss5 makes them all (a pattern rule's targets are made by one run of its recipe:
# GNU make 3.81, macOS's, has no grouped targets), after every map's capture and scenery
M27_SET = robocop_delta.bin field.bin field8.bin boom.bin gren.bin taker.bin van.bin drum.bin bike.bin boss4.bin \
	crane.bin boss5.bin liftpic.inc presspic.inc slabpic.inc clamppic.inc cagepic.inc magnetpic.inc rifle.inc w2_tab.inc \
	w3_tab.inc $(if $(filter 1,$(RBV)),robot5.bin robot5f.bin bomb5.bin) $(if $(M6MAP),boss6a.bin boss6c.bin) \
	$(if $(M7MAP),kid.bin m7/enemies2.bin,enemies2.bin)
$(addprefix %/m27/,$(M27_SET)): $(FRAME_CAP) $(foreach n,2 3 4 5 6 7,$(call STAGE_CAP,$(n))) $(M27_LEVELS)
	$(MAKE) --no-print-directory m27 boss5
ROM_M27 = $(if $(M27MAPS),$(M27_LEVELS) $(addprefix $(M27)/,$(M27_SET)))
# (K3d) the fork's product is the V9990 edition: `make rom` builds it (build/rom/game_v9k.rom: the game with the V9990
# renderer and map 1's V9990 data, `make v9game`, which needs MAME's capture: `make v9cap`); `make rom V9K_ROM=0` builds
# release 1.0.0's game as robocop-arcade-msxport does (build/rom/game.rom), which stays reproducible there (tag v1.0.0)
V9K_ROM ?= 1
# (m2tb) map 2's files the V9990 build reads (tools/v9k/m2tb/m2chain.mk makes them): one missing is an error, never a
# ROM without map 2 (the rom rule took them only if they existed until m2tb)
V9K2_ROMFILES = $(addprefix $(BUILD)/v9k/game2/,v9c5.bin v9c6.bin v9c7.bin v9p.bin zxfar.bin zxtit.bin v9van.bin lo7.bin \
	v9zx.inc m2k3.inc m2j2.inc m2i.inc m2i3w.inc)
# (m2a) V9K_POISON=1: a lab build (never sent) whose stubs all name one free bank filled with a marker (tools/mkrom.py
# --poison: build/rom/game_v9k*_poison.rom); tools/v9k/m2a/m2a_watch.tcl counts the maps of that bank on a course: the
# proof that the V9990 path never reads a stub (0 maps). Without it the build is unchanged
V9K_POISON ?=
# (nf0, 2026-12-19; om2: map 5 back) The maps that nobody can play in the V9990 edition yet (the code's numbers 6 and 7: the rounds after
# the OMNI headquarters, whose own map is 5). Their grids and spawn lists (blobs M<n>, S<n>: tools/mkrom.py --later) and their
# boss banks (FAR20 map 6's, FAR22 map 7's; FAR26 is map 5's) stay out of the V9990 edition's ROM, so that round 5 has room; no
# other bank moves. The MSX2 edition's build keeps them all. (FAR21, maps 6 and 7's cage, stays: round 2 runs its cg_trim,
# msx/vscroll_far.asm lv_trim, as tools/v9k/nf0/bankwatch.tcl found.) TO BRING A MAP BACK when its round comes:
# take its number out of this list (V9LATER := 7 for map 6). Its blobs and its boss bank are then at their old places, so
# what --fill put there goes elsewhere by itself (the names stay: NAME_BANK), and mkrom stops if the room is short.
V9LATER ?= 6,7
# $(call V9OUT,MAPS): 1 when every one of the maps MAPS is out of this build's ROM, else empty
V9OUT = $(if $(filter 1,$(V9K_ROM)),$(if $(filter-out $(subst $(comma), ,$(V9LATER)),$(1)),,1))
# (nf0) ROUND 5, the narcotics factory (the code's map 3), in the V9990 edition's ROM. A step adds names to these lists and nothing
# else: mkrom finds the place, prints it, gives it to the code (rom.inc) and stops when there is none (docs/ROM_BUDGET.md has what is free).
# Empty lists change no byte.
V9G3 := $(BUILD)/v9k/game3
# - whole banks, read in play. Code: FARn=!file.asm, the numbers going on from FAR40, each in a free bank of its own. Data: NAME=file, its
#   banks side by side (five at most now), or NAME=file,FIRST,N for N banks of it from its bank FIRST on: NAME_BANK. For instance
#   V9R5BANKS = FAR41=!msx/v9k/v9r5.asm V9H3=$(V9G3)/v9h.bin,0,5 V9H3K=$(V9G3)/v9h.bin,5,1
#   (nf2) FAR41 the round's page 0, its loader and its flow, FAR42 the crane (nf6), FAR43 the crowd's gate, the hooks and the places in
#   RAM (nf5), FAR44 the type bank; R5S the ball's sound $1C (nf5: only A000h-B7BFh of a bank can be played)
#   (om2) ROUND 7, the OMNI headquarters (the code's map 5), the same four: FAR45 its page 0, its loader and its flow, FAR46 the boss (om5),
#   FAR47 the crowd's gate, the hooks and the places in RAM (om4), FAR48 the type bank; (om2b) FAR49 its own objects' drawing, V9H7 its head
V9R5BANKS ?= $(if $(filter 55,$(LAB)),,FAR41=!msx/v9k/v9map5.asm FAR42=!msx/v9k/v9boss5r.asm FAR43=!msx/v9k/v9gate5.asm FAR44=!msx/far44.asm V9H3=$(V9G5)/v9h.bin \
	FAR45=!msx/v9k/v9map7.asm FAR46=!msx/v9k/v9boss7.asm FAR47=!msx/v9k/v9gate7.asm FAR48=!msx/far48.asm FAR49=!msx/v9k/v9mach7.asm V9H7=$(V9G7)/v9h.bin \
	R5S=$(BUILD)/v9k/r5sfx/r5s.bin)
# - the same for what begins with 64 zero bytes (code: org FAR_AT, then ds 64, then its jump table): the only kind that the bank
#   after round 4's sounds takes (their last one ends there, msx/sound.asm ps_refill)
#   (nf2) round 5's tile maps; (om2b) round 7's, with its boss's place's names
V9R5BANK0 ?= $(if $(filter 55,$(LAB)),,V5M=$(V9G5)/v5m.bin V7M=$(V9G7)/maps7.bin)
# - ZX0 streams for the set-up (tools/zx0.py pack), over the ends of the effects' banks: NAME=file, NAME_BANK and NAME_AT its first byte's
#   place, unpacked by msx/v9k/v9tail.asm
#   (nf2) round 5's own cells, layer A's patterns, layer B's in two
#   (om2b) round 7's own cells in two, layer A's patterns, layer B's with the boss's place's and his names, the boss's patterns in three
V9R5TAILS ?= $(if $(filter 55,$(LAB)),,V5CEL=$(V9G5)/cel5.zx0 V5CE6=$(V9G5)/cel6.zx0 V5FRO=$(V9G5)/fro0.zx0 V5BA0=$(V9G5)/bac0.zx0 V5BA1=$(V9G5)/bac1.zx0 \
	V7CE0=$(V9G7)/ce0.zx0 V7CE1=$(V9G7)/ce1.zx0 V7FRO=$(V9G7)/fro0.zx0 V7BPN=$(V9G7)/bpn.zx0 \
	V7BO0=$(V9G7)/bo0.zx0 V7BO1=$(V9G7)/bo1.zx0 V7BO2=$(V9G7)/bo2.zx0)
# - (nf5) the chain's sound $1B, at the end of the crane's bank's playable part (A564h-B7BFh): the bank's code stays under it
#   (eq1s's name entry's letter $2D, Q15S, was at the end of FAR27's until ot0: V9R9SOUNDS)
V9R5FARTAIL ?= $(if $(filter 55,$(LAB)),,--fartail V5S=FAR42:$(BUILD)/v9k/r5sfx/r5s1b.bin)
# - (om4s) round 7's spike $29, over two banks: the end of the boss's bank's playable part (AC00h-B7BFh: FAR46's code stays under it, and may go on from
#   B800h) and the empty start of the bank after it, which holds V4TE at its end (tools/mkrom.py --span puts FAR46 before that bank)
V9R7SPAN ?= $(if $(filter 55,$(LAB)),,--span V7S=FAR46:$(BUILD)/v9k/r7sfx/r7s.bin)
# (om0) the front's two large pictures packed, the title and the attract's film: ZX0 streams over the same ends, after round 5's, unpacked into
# the machine's memory by msx/v9k/v9zt.asm (tools/v9k/om0/mkfront.py). Their 16 banks are rooms but for the two whose ends hold streams of maps 2
# and 4 (V9ZT, V4TE): 14 free banks for round 7 (docs/ROM_BUDGET.md)
V9ZT_ON = $(if $(filter 1,$(V9K_ROM)),$(if $(filter 55,$(LAB)),,1))
V9ZTAILS ?= $(if $(V9ZT_ON),$(foreach k,F0 F1 F2 F3 F4 F5 T0,ZT$(k)=$(BUILD)/v9k/front/zt$(k).zx0))
V9R5ARGS = $(foreach b,$(V9R5BANKS),--fill $(b)) $(foreach b,$(V9R5BANK0),--fill64 $(b)) $(foreach b,$(V9R5TAILS) $(V9ZTAILS),--tail $(b)) $(V9R5FARTAIL) $(V9R7SPAN) $(V9R8ARGS)
# (oc0) ROOM FOR ROUND 8 AND AFTER. What only a set-up reads, or no round of this edition runs, gave its banks (docs/ROM_BUDGET.md has the table):
# - map 1's patterns (blob V9P's first 7 banks), packed: seven streams (V9PATS, tools/v9k/oc0/mkpat.py), unpacked while the power-on's message or the story stands
#   (msx/v9k/v9zt.asm x_zt_pat); the columns that play reads stay where they were (V9PC), and V9P is a room, so that V9P_BANK is the number it was;
# - the front's layer (FAR32's until then) stands at the end of FAR15, and map 2's streams in V9PIECES (its list with them: build/v9k/oc0/v9zx.inc), each whole in one bank;
# - V9FAROUT, the far banks left out until their round comes, by number (13, the ending; 21, the drawing of maps 6 and 7's cage on the V9958). TO BRING ONE BACK take its
#   number out of this list: it has its old place again, what --fill had put there goes elsewhere by itself, and mkrom stops if the room is short;
# - all those banks are "late": only the lists V9R8* below take them, after everything else has its place, so no bank of the rounds before moves
V9FAROUT ?= 13,21
V9PATS = $(foreach k,0 1 2 3 4 5 6,V1P$(k)=$(BUILD)/v9k/oc0/v1p$(k).zx0)
V9PIECES = V9ZF=$(BUILD)/v9k/oc0/v2z.bin V2P0=$(BUILD)/v9k/oc0/v2p0.zx0 V2P1=$(BUILD)/v9k/oc0/v2p1.zx0
# The places that ZX0 streams may take whole (tools/mkrom.py --room NAME[+K]:FROM[-TO][*N]: the smallest that holds one is taken), away from the ends of the effects' banks:
# the ends of the tunes' banks (a tune's page is 6 KB: tools/msxmusic.py PAGE), which a stream crosses as it does the effects', then the ends of other blobs' last banks and of
# far banks. A FROM leaves the code before it some bytes to grow; mkrom stops by the room's name when they are gone: move it up then
V9ROOMS ?= MUS:1800*10 MAP:0C00 FAR49:0D60 V9H+6:0DC0 V9H+5:0F00 FAR15:1400 FAR36:0D00-1D00 M5:1180 FAR19:1280 FAR43:1100-1D00 FAR29:1460 \
	FAR25:1600 FAR14:1600 RAM2:1600 FAR8:1700 R4S:1800*2 FAR42:1800 FAR26:1800 \
	FAR7:1800 FAR38:0880-1080 FAR16:1880 FAR17:1880 FAR37:1880
# ROUND 8 (the code's map 6) and what comes after it: the same lists as round 5's and 7's above, placed after them. V9R8BANKS whole banks (FARn=!file.asm, the numbers going on
# from FAR49; NAME=file, side by side), V9R8BANK0 what begins with 64 zero bytes, V9R8TAILS ZX0 streams (NAME=file: into V9ROOMS, then over the ends of the effects' banks)
#   (oc2) ROUND 8, OMNI's own building (the code's map 6): FAR50 its page 0, its loader and its flow (msx/v9k/v9map7.asm once more), FAR51 the crowd's gate, the hooks and the
#   places in RAM, FAR52 the type bank, FAR53 what page 0 draws beside the crowd, the two robots and their fight (the map's boss bank); M6 and S6 its grid and its spawn list,
#   as mkrom writes them (the map stays in V9LATER: its old places are rounds 5's and 7's banks'); (ot0) both in one bank, the list first: V9JOINED
#   (ocs) R8S the laser's beam $27: all that a bank can play (A000h-B7BFh), its end is free
#   (oc2b) V9H8 its head, five banks side by side, the scenery's maps behind it in the last one (V8M_BANK: build/rom/v9p8.inc)
V9R8BANKS ?= $(if $(filter 55,$(LAB)),,FAR50=!msx/v9k/v9map8.asm FAR51=!msx/v9k/v9gate8.asm \
	M6=$(BUILD)/rom/map6_map.bin \
	R8S=$(BUILD)/v9k/r8sfx/r8s.bin V9H8=$(V9G8)/v9h.bin)
V9R8BANK0 ?=
#   (oc2b) round 8's own cells, the scenery's patterns, layer A's of the walk with the last of the big robots', the robots' two others, the robots' names
V9R8TAILS ?= $(if $(filter 55,$(LAB)),,V8CE9=$(V9G8)/ce9.zx0 V8CEA=$(V9G8)/cea.zx0 V8SCN=$(V9G8)/scn.zx0 V8WR2=$(V9G8)/wr2.zx0 V8RB0=$(V9G8)/rb0.zx0 V8RB1=$(V9G8)/rb1.zx0 V8RBN=$(V9G8)/rbn.zx0)
V9R8ARGS = $(if $(V9ZT_ON),$(foreach b,$(V9ROOMS),--room $(b)) $(foreach b,$(V9PIECES),--piece $(b)) $(foreach b,$(V9PATS) $(V9R8TAILS),--stream $(b)) \
	--late V9P --late TITLE+3 --then $(foreach b,$(V9R8BANKS),--fill $(b)) $(foreach b,$(V9R8BANK0),--fill64 $(b))) $(V9R9ARGS)
# (ot0) ROOM FOR ROUND 9 (the code's map 7) AND THE ENDING. The same lists once more, in a part of their own (a second --then): what is named here is placed after all that
# rounds 1 to 8 and the front have, so nothing of them moves for it (docs/ROM_BUDGET.md has the table):
# - V9R9LATE, the banks that were given for it: rooms (--blob NAME=~N; NAME=~N@file keeps the numbers of what stood there, whose code still runs and reads not a byte of it);
# - V9R9PIECES, what those banks held that is still read, cut to pieces (tools/v9k/ot0/mkplaces.py);
# - for round 9 and the ending: V9R9BANKS whole banks (FARn=!file.asm, NAME=file), V9R9BANK0 what begins with 64 zero bytes, V9R9TAILS ZX0 streams
V9OT0 = $(BUILD)/v9k/ot0
# - V9JOINED, the maps whose spawn list stands before their grid in one blob M<n> (tools/mkrom.py --joined): round 8's take one bank instead of two;
# - V9DEAD, the stretches of the far banks' code that nothing of this edition runs, each with its reason: left out where they lie, and rooms;
# - V9JOINS, two far banks in one: what V9DEAD leaves of the first stands at its own places in stretches of the second that V9DEAD names, and the first one's bank is free
#   (tools/mkrom.py --join; no byte of either moves, two entries of msx/equ.inc's lists changed places for it);
# - V9R9SOUNDS, what the sound player reads (whole in what is played of a bank): the name entry's letter, at the end of FAR27's bank until then (tools/v9k/eq1s/mkq15sfx.py);
# - V9R9ROOMS, the other empty ends of banks (a FROM as in V9ROOMS; ot2b: not the last 2 KB of the OPL4 streams' pages, BANK+61:1800*2 and BANK+190:1800 until then:
#   tools/mkrom.py gives those pages their banks only while each is empty to its end, so the first stream that stood there left the OPL4 without a page);
V9R9LATE = BIKE0 FAR32 STORY BPP BPD0
V9JOINED = 6,7
V9DEAD = tools/v9k/ot0/dead.txt
V9JOINS = FAR12=FAR18 FAR27=FAR16
V9R9SOUNDS = Q15S=$(V9OT0)/q15s.bin
V9R9ROOMS ?= SFX+58:0D00-2000 SPN:1800 S5:1800 FAR46:0800-0C00 FAR46:1800 V7M:1BE0 R8S:1800 FAR51:1400-1C00 FAR47:1340-1DC0 FAR53:1B40 FAR45:1C80 V9H7+4:1B40 V9H8+4:18C0 \
	M2:1A00 S4:0420-0BC0 R5S:1800-1FF0 FAR10:1980 FAR28:1800 FAR33:0680-0C00 FAR34:19C0-1FE0
V9R9PIECES = BPD=$(V9OT0)/bpd.bin $(foreach k,0 3 1 2,STZ$(k)=$(V9OT0)/stz$(k).bin) $(foreach k,0 1 2 3,BPP$(k)=$(V9OT0)/bpp$(k).bin) BIKEH=$(V9OT0)/bikeh.bin
# - V9R9MOVES, blobs that stand in other banks than their place in the row, only their numbers changed: round 4's streams (V4A, into the story's four) and its code (FAR35), so
#   that banks 10 to 15 are free side by side; V9R8LATER, round 8's banks that are placed with them and not with V9R8BANKS, so that the two banks behind its head are free:
#   V9R9NEXT, round 9's own head there (it reads round 8's tables where they stand: docs/ROM_BUDGET.md). V9R9LAST: as V9R9LATE, but not given to the moved ones either
V9R9MOVES ?= V4A FAR35
V9R8LATER ?= FAR52=!msx/far52.asm FAR53=!msx/v9k/v9mach8.asm
V9R9NEXT = V9H9=V9H8
V9R9LAST = ED V9P+5 V9P+6
#   (ot2) ROUND 9 (the code's map 7): FAR54 its page 0, its loader and its flow (msx/v9k/v9map7.asm a third time), FAR55 what page 0 draws beside the crowd and the map's
#   boss bank ($25, the kidnapper, the president); its crowd's gate and its type bank are round 8's (FAR51, FAR52: one copy); M7 its spawn list and its grid behind it
#   (ote) THE ENDING: FAR56 its code and its tables (msx/v9k/v9end.asm); V9ENP its picture, ZX0 streams that map 2's unpacker takes, each whole in one bank (pieces);
#   tools/v9k/ote/mkv9end.py writes them and the tables (build/v9k/end)
#   (ot2b) FAR57 round 9's own layers and the changes of its parts (msx/v9k/v9pic9.asm); V9H9 its head, behind round 8's (V9R9NEXT)
#   (ot5) FAR58 the rules of its end (msx/v9k/v9ed9.asm), which FAR55 asks once a tick
V9R9BANKS ?= $(if $(filter 55,$(LAB)),,FAR54=!msx/v9k/v9map9.asm FAR55=!msx/v9k/v9mach9.asm FAR56=!msx/v9k/v9end.asm FAR57=!msx/v9k/v9pic9.asm \
	FAR58=!msx/v9k/far58.asm M7=$(BUILD)/rom/map7_map.bin V9H9=$(V9G9)/v9h.bin)
V9ENP = $(foreach k,0 1 2 3 4 5 6,V9EN$(k)=$(BUILD)/v9k/end/end$(k).zx0)
#   (ots) R9S its two sounds, the missile $21 and the talk's voice $4B: from the end of M7's second bank through a bank of their own behind it (--behind)
V9R9BEHIND ?= $(if $(filter 55,$(LAB)),,R9S=M7:$(BUILD)/v9k/r9sfx/r9s.bin)
V9R9BANK0 ?=
#   (ot2b) round 9's own cells, the scenery's patterns, the talk's, the pod's, the names of ED-209's pictures, in pieces that the places hold; the rest it reads from round 8's
V9R9TAILS ?= $(if $(filter 55,$(LAB)),,R9CB=$(V9G9)/cb.zx0 R9CC=$(V9G9)/cc.zx0 R9CD=$(V9G9)/cd.zx0 R9S0=$(V9G9)/s0.zx0 R9TK=$(V9G9)/tk.zx0 R9S1=$(V9G9)/s1.zx0 R9CG=$(V9G9)/cg.zx0 \
	R9PA=$(V9G9)/pa.zx0 R9PB=$(V9G9)/pb.zx0 R9RN=$(V9G9)/rn.zx0)
V9R9ARGS = $(if $(V9ZT_ON),$(if $(V9JOINED),--joined $(V9JOINED)) $(foreach b,$(V9R9LATE),--late $(b)) $(foreach b,$(V9JOINS),--join $(b)) --then --dead $(V9DEAD) $(foreach b,$(V9R9ROOMS),--room $(b)) \
	$(foreach b,$(V9R9SOUNDS),--sound $(b)) $(foreach b,$(V9R9PIECES) $(V9ENP),--piece $(b)) \
	$(foreach b,$(V9R9LAST),--late $(b)) $(foreach b,$(V9R9MOVES),--move $(b)) $(foreach b,$(V9R8LATER),--fill $(b)) --then $(foreach b,$(V9R9NEXT),--next $(b)) $(foreach b,$(V9R9TAILS),--stream $(b)) $(foreach b,$(V9R9BANKS),--fill $(b)) $(foreach b,$(V9R9BANK0),--fill64 $(b)) $(foreach b,$(V9R9BEHIND),--behind $(b)))
rom: msxlevel sprites enemies hud field ed209 $(if $(filter 1,$(V9K_ROM)),v9ed1) boom gren bike mark music sfx opl4music opl4oki front film msxbonus talk mapinfo ending $(if $(M7MAP),ed25 missile26) $(if $(filter 1,$(SCCFX_ON)),sccfx) $(ROM_M27) $(if $(filter 1,$(V9K_ROM)),v9inc)
	@mkdir -p $(BUILD)/rom
	$(PYTHON) -I tools/zxpics.py field $(BUILD)/conv/field.bin 96 $(BUILD)/conv/field_z.bin
	$(if $(V9ZT_ON),$(PYTHON) -I tools/v9k/om0/mkfront.py $(BUILD)/conv $(BUILD)/v9k/front)
	$(if $(V9ZT_ON),$(PYTHON) -I tools/v9k/oc0/mkpat.py $(BUILD)/v9k/game $(BUILD)/v9k/game2 $(BUILD)/v9k/oc0 && cp $(BUILD)/v9k/oc0/v9zx.inc $(BUILD)/rom/)
	$(if $(V9ZT_ON),$(PYTHON) -I tools/v9k/ot0/mkplaces.py $(BUILD)/conv $(BUILD)/v9k/q15sfx/q15.bin $(V9OT0))
	$(if $(V9ZT_ON),$(VPYTHON) -I tools/v9k/ote/mkv9end.py --portline "$(ENDING_PORTLINE)" --thanks "$(ENDING_THANKS)" --testers "$(ENDING_TESTERS)" && cp $(BUILD)/v9k/end/v9end.inc $(BUILD)/v9k/end/v9endq.inc $(BUILD)/rom/)
	$(if $(M27MAPS),$(PYTHON) -I tools/zxpics.py field $(M27)/field.bin 96 $(M27)/field_z.bin)
	$(if $(M27MAPS),$(PYTHON) -I tools/zxpics.py field $(M27)/field8.bin 71 $(M27)/field8_z.bin)
	$(PYTHON) -I tools/spawnlist.py $(IMG)/maincpu.bin DB28 --inc $(BUILD)/rom/spawn1.inc --diff $(DIFF)
	$(foreach m,$(MAPS),$(call SPAWN_MAP,$(m)))
	$(if $(filter 1,$(V9K_ROM)),$(PYTHON) -I tools/v9k/m2r5/mksclr.py arcade/robocop.zip $(BUILD)/v9k/game/sclr.inc)
	$(if $(filter 1,$(V9K_ROM)),@for f in $(V9K2_ROMFILES); do [ -f "$$f" ] || { echo "rom: map 2's $$f is missing (make v9game2)" >&2; exit 1; }; done)
	$(if $(filter 1,$(V9K_ROM)),$(PYTHON) -I tools/v9k/jy2/sprhead.py $(BUILD)/conv/robocop_spr.bin $(BUILD)/v9k/spr_head.bin --banks 11)
	$(PYTHON) -I tools/mkrom.py $(BUILD)/conv/stage1 96 msx/game.asm \
		$(BUILD)/rom/game$(if $(filter 1,$(V9K_ROM)),_v9k)$(if $(TAG),_test$(TAG))$(if $(filter 1,$(D4)),_d4)$(if $(filter 1,$(CHEAT)),_cheat)$(if $(filter 55,$(LAB)),_probe5)$(if $(filter 1,$(V9K_POISON)),_poison).rom $(if $(TAG),--tag $(TAG)) \
		$(if $(filter 1,$(D4)),--d4) $(if $(filter 1,$(V9K_POISON)),--poison) $(if $(filter 1,$(CHEAT)),--cheat) $(if $(filter 1,$(INVULN)),--invuln) --damage $(DAMAGE) --energy $(ENERGY) --diff $(DIFF) --cad $(CAD) $(if $(LAB),--lab $(LAB)) --mag $(MAG) --pcmaps $(PCMAPS) $(if $(PCR8),--pcr8 $(PCR8) )\
		--blob SPR=$(if $(filter 1,$(V9K_ROM)),$(BUILD)/v9k/spr_head.bin --blob $(if $(filter 55,$(LAB)),ROOMA=~11,V9H4=$(V9G4)/v9h.bin --blob V4A=$(V9G4)/v4a.bin --blob FAR35=!msx/v9k/v9map4.asm),$(BUILD)/conv/robocop_spr.bin) \
		--blob ENE=$(if $(filter 1,$(V9K_ROM)),@)$(strip $(BUILD)/conv/enemies_spr.bin) \
		--blob HUD=$(if $(filter 1,$(V9K_ROM)),@)$(strip $(BUILD)/conv/hud.bin) \
		--blob FLD=$(if $(filter 1,$(V9K_ROM)),@)$(strip $(BUILD)/conv/field_z.bin) \
		--blob ED=$(if $(filter 1,$(V9K_ROM)),$(if $(V9ZT_ON),~1@)$(BUILD)/v9k/ed1.bin --blob V9H2=$(BUILD)/v9k/game2/lo7.bin,$(BUILD)/conv/ed209.bin) \
		--blob BM=$(if $(filter 1,$(V9K_ROM)),@)$(strip $(BUILD)/conv/boom.bin) \
		--blob GN=$(if $(filter 1,$(V9K_ROM)),@)$(strip $(BUILD)/conv/gren.bin) \
		--blob $(if $(V9ZT_ON),BIKE0=~2,BIKE=$(BUILD)/conv/bike.bin) \
		--blob SPN=$(BUILD)/rom/spawn1.bin \
		--ram2 msx/ram2.asm --ramx msx/ramx.asm --far msx/far.asm --far msx/far2.asm --far msx/far3.asm --far msx/far4.asm --far msx/far5.asm --far msx/far6.asm --far msx/far7.asm --far msx/far8.asm --far msx/far9.asm --far msx/far10.asm --far msx/far11.asm --far msx/far12.asm --far msx/far13.asm --far msx/far14.asm --far msx/far15.asm --far msx/far16.asm --far msx/far17.asm --far msx/far18.asm --far msx/far19.asm $(if $(filter 1,$(M6_ON)),$(if $(call V9OUT,6),--far -,--far msx/far20.asm) --far msx/far21.asm,--far - --far -) $(if $(call V9OUT,7),--far -,--far msx/far22.asm) --far msx/far23.asm --far msx/far24.asm --far msx/far25.asm $(if $(call V9OUT,5),--far -,--far msx/far26.asm) $(if $(filter 1,$(RBV)),--far msx/far27.asm,$(if $(filter 1,$(M6_ON)),--far -)) $(if $(filter 1,$(M6_ON)),--far msx/far28.asm --far msx/far29.asm) $(if $(V9ZT_ON),$(if $(V9FAROUT),--farout $(V9FAROUT))) --snd msx/sound.asm --sfx $(BUILD)/conv/sfx.bin --opl $(BUILD)/conv/opl4.bin \
		--blobhi TITLE=$(if $(V9ZT_ON),~4,$(BUILD)/conv/title.bin) --blobhi STORY=$(if $(V9ZT_ON),~2,$(BUILD)/conv/story_z.bin) \
		--blobhi BPP=$(if $(V9ZT_ON),~1,$(BUILD)/conv/bpp_z.bin) --blobhi $(if $(V9ZT_ON),BPD0=~1,BPD=$(BUILD)/conv/bp_data.bin) \
		--blobhi FILM1=$(if $(V9ZT_ON),~4,$(BUILD)/conv/film1.bin) --blobhi FILM2=$(if $(V9ZT_ON),~8,$(BUILD)/conv/film2.bin) \
		--blobhi MUS=$(BUILD)/conv/music.bin $(if $(EN2MAPS),--blobhi EN2=$(if $(filter 1,$(V9K_ROM)),@)$(strip $(EN2BLOB)) --en2 $(EN2MAPS)) $(if $(M7MAP),--en2last --blobhi SM7=$(if $(filter 1,$(V9K_ROM)),@)$(strip $(BUILD)/conv/sfx_m7.bin)) \
		$(if $(M27MAPS),$(M27BLOBS)) --blobhi RTX=$(BUILD)/conv/rounds.bin $(if $(filter 1,$(V9K_ROM)),$(if $(filter 55,$(LAB)),--blobhi ROOMB=~10,--blobhi V4B=$(V9G4)/v4b.bin --blobhi R4S=$(BUILD)/v9k/r4sfx/r4s.bin --blobhi ROOMB=~1 --blobhi FAR36=!msx/v9k/v9gate4.asm --blobhi FAR37=!msx/v9k/v9shut4.asm --blobhi FAR38=!msx/v9k/v9mach4.asm --blobhi FAR39=!msx/v9k/v9boss4.asm --blobhi FAR40=!msx/far40.asm)) --blobhi BON=$(if $(filter 1,$(V9K_ROM)),@)$(strip $(BUILD)/conv/bonus/bonus_z.bin) --blobhi END=$(if $(filter 1,$(V9K_ROM)),@)$(strip $(BUILD)/conv/ending/ending_z.bin) $(if $(filter 1,$(SCCFX_ON)),--blobhi SCX=$(BUILD)/conv/sccfx.bin) \
		$(if $(M27MAPS),--blobhi BS5=$(if $(filter 1,$(V9K_ROM)),@)$(strip $(M27)/boss5.bin)) $(if $(M6MAP),--blobhi B6A=$(if $(filter 1,$(V9K_ROM)),@)$(strip $(M27)/boss6a.bin) --blobhi B6C=$(if $(filter 1,$(V9K_ROM)),@)$(strip $(M27)/boss6c.bin)) \
		$(if $(M7MAP),--blobhi ED7=$(if $(filter 1,$(V9K_ROM)),@)$(strip $(BUILD)/conv/ed25.bin) --blobhi M26=$(if $(filter 1,$(V9K_ROM)),@)$(strip $(BUILD)/conv/miss26.bin) --blobhi KD27=$(if $(filter 1,$(V9K_ROM)),@)$(strip $(M27)/kid.bin)) \
		$(foreach m,$(MAPS),--map $(m)=$(if $(filter $(m),$(subst $(comma), ,$(M27MAPS))),$(M27),$(BUILD)/conv)/stage$(m)) $(if $(filter 1,$(V9K_ROM)),--v9k $(if $(V9LATER),--later $(V9LATER)) $(V9R5ARGS) --far msx/v9k/v9boot.asm --far msx/v9k/v9r.asm --far $(if $(V9ZT_ON),-,msx/v9k/v9front55.asm) $(if $(filter 55,$(LAB)),--farx msx/probe5/p5.asm ,--far msx/v9k/v9draw.asm --far msx/v9k/v9flow.asm )--blobhi V9H=$(BUILD)/v9k/game/v9h.bin --blobhi V9P=$(if $(V9ZT_ON),~7 --blobhi V9PC=$(BUILD)/v9k/oc0/v9pc.bin,$(BUILD)/v9k/game/v9p.bin) --blobhi V9C1=$(BUILD)/v9k/game/v9c1.bin --blobhi V9C2=$(BUILD)/v9k/game/v9c2.bin $(if $(wildcard $(BUILD)/v9k/game/v9c3.bin),$(if $(wildcard $(BUILD)/v9k/game/v9c3.bin),--blobhi V9C3=$(BUILD)/v9k/game/v9c3.bin)) $(if $(wildcard $(BUILD)/v9k/game/v9c4.bin),--blobhi V9C4=$(BUILD)/v9k/game/v9c4.bin) $(foreach b,V9C5=v9c5 V9C6=v9c6 V9C7=v9c7 V9P2=v9p,--blobend $(word 1,$(subst =, ,$(b)))=$(BUILD)/v9k/game2/$(word 2,$(subst =, ,$(b))).bin) $(if $(V9ZT_ON),,--fartail V9ZF=FAR32:$(BUILD)/v9k/game2/zxfar.bin) --fartail V9B3=FAR11:$(BUILD)/v9k/bonus/v9b3.bin $(if $(filter 55,$(LAB)),,--fartail V4TD=FAR38:$(V9G4)/V4TD.bin) $(if $(V9ZT_ON),,--blobtail V9ZT=TITLE:$(BUILD)/v9k/game2/zxtit.bin) --blobtail V9VN=V9C7:$(BUILD)/v9k/game2/v9van.bin $(foreach b,V9BT=S4:v9bt V9B1=S2:v9b1 V9B2=SPR:v9b2 V9F1=SPN:bnf1 V9F2=S5:bnf2,--blobtail $(word 1,$(subst :, ,$(b))):$(BUILD)/v9k/bonus/$(word 2,$(subst :, ,$(b))).bin) $(if $(filter 55,$(LAB)),,$(foreach b,V4TA=M4 V4TB=S3 V4TC=M3 V4TE=FILM2 V4TF=RTX,--blobtail $(b):$(V9G4)/$(word 1,$(subst =, ,$(b))).bin)))

# The whole port's ROM budget (tools/rombudget.py, docs/ROM_BUDGET.md): every stage's tiles and every
# object type's frames from the arcade's data, priced at stage 1's conversions
budget: images
	@mkdir -p $(BUILD)/budget
	$(VPYTHON) -I tools/rombudget.py arcade/robocop.zip $(IMG)/maincpu.bin --json $(BUILD)/budget/budget.json

# The front end (tools/msxfront.py): the arcade's texts in its font (PLAYER 1, READY?, GAME OVER,
# PUSH START BUTTON!), its title screen (MAME's frame 1840 of the attract: tools/mamestart.lua, no
# coin) and its intro story (frames 306, 413, 521 and 621 with the coin at 200 and the start at 260):
# build/conv/front.inc, title.bin, story.bin; rounds.bin and rounds.inc, the texts between the rounds (b6g:
# stage_text's and intro_text's records, msx/rtext.asm); story.bin and bp_pic.bin packed (tools/zxpics.py, R6: blobs
# STORY and BPP from story_z.bin and bpp_z.bin)
$(BUILD)/mame/front/title.png: tools/mamestart.lua
	@rm -rf $(BUILD)/mame/front && mkdir -p $(BUILD)/mame/front/intro
	cd $(BUILD)/mame/front && $(MAMEENV) MAMESTART_NOCOIN=1 MAMESTART_AT=1840 MAMESTART_SPAN=1 MAMESTART_EVERY=1 $(MAME) $(MAMEHEADLESS) \
		-rompath "$(CURDIR)/arcade" -nothrottle -seconds_to_run 60 -autoboot_script "$(CURDIR)/tools/mamestart.lua" robocop > run.log 2>&1
	cp $(BUILD)/mame/front/snap/robocop/0000.png $@
	rm -rf $(BUILD)/mame/front/snap
	cd $(BUILD)/mame/front && $(MAMEENV) MAMESTART_FRAMES=306,413,521,621 $(MAME) $(MAMEHEADLESS) \
		-rompath "$(CURDIR)/arcade" -nothrottle -seconds_to_run 60 -autoboot_script "$(CURDIR)/tools/mamestart.lua" robocop > run2.log 2>&1
	for f in 0000:306 0001:413 0002:521 0003:621; do cp $(BUILD)/mame/front/snap/robocop/$${f%%:*}.png $(BUILD)/mame/front/intro/$${f##*:}.png; done
	rm -rf $(BUILD)/mame/front/snap
	cd $(BUILD)/mame/front && $(MAMEENV) MAMESTART_NOCOIN=1 MAMESTART_FRAMES=44 $(MAME) $(MAMEHEADLESS) \
		-rompath "$(CURDIR)/arcade" -nothrottle -seconds_to_run 60 -autoboot_script "$(CURDIR)/tools/mamestart.lua" robocop > run3.log 2>&1
	cp $(BUILD)/mame/front/snap/robocop/0000.png $(BUILD)/mame/front/bestplayers.png
# The attract's film (tools/msxfilm.py): the arcade's frames 1030-1569 one by one (MAME, no coin:
# tools/mamestart.lua), RoboCop's holster, the gun rising and firing, his silhouette before the fire:
# build/conv/film1.bin and film2.bin (blobs FILM1 and FILM2, msx/far3.asm fr_film)
$(BUILD)/mame/attract3/snap/robocop/0679.png: tools/mamestart.lua
	@rm -rf $(BUILD)/mame/attract3 && mkdir -p $(BUILD)/mame/attract3
	cd $(BUILD)/mame/attract3 && $(MAMEENV) MAMESTART_NOCOIN=1 MAMESTART_AT=1030 MAMESTART_SPAN=680 MAMESTART_EVERY=1 \
		$(MAME) $(MAMEHEADLESS) -rompath "$(CURDIR)/arcade" -nothrottle -seconds_to_run 60 \
		-autoboot_script "$(CURDIR)/tools/mamestart.lua" robocop > run.log 2>&1
film: $(BUILD)/mame/attract3/snap/robocop/0679.png
	$(VPYTHON) -I tools/msxfilm.py $(BUILD)/mame/attract3/snap/robocop $(BUILD)/conv
front: $(BUILD)/mame/front/title.png
	$(VPYTHON) -I tools/msxfront.py arcade/robocop.zip $(BUILD)/mame/front/title.png $(BUILD)/mame/front/intro \
		$(BUILD)/mame/front/bestplayers.png $(IMG)/maincpu.bin $(BUILD)/conv
	$(PYTHON) -I tools/zxpics.py story $(BUILD)/conv/story.bin $(BUILD)/conv/story_z.bin
	$(PYTHON) -I tools/zxpics.py bpp $(BUILD)/conv/bp_pic.bin $(BUILD)/conv/bpp_z.bin

# The tunes (tools/msxmusic.py): the arcade's, each alone in MAME (tools/mamesound.lua: stage 1's $33
# for 300 s, ED-209's $38 for 150 s, ...; then the other maps' $35 and $37, the bonus round's $3A and
# map 7's $39), onto the SCC and the PSG: build/conv/music.bin (10 tunes in 10 banks, blob MUS after the
# effects: --blobhi), music_tab.inc. tools/mkrom.py's st_tune gives each map its tune. The V9990 edition has an
# eleventh (HW62: --v9k), the arrest's of round 4, in the last bank's room.
TUNELIST := 33:300,38:150,3b:8,3c:6,32:11,31:60,35:300,37:300,3a:120,39:120,3d:30
$(BUILD)/mame/tunes/sound.txt: tools/mamesound.lua
	@rm -rf $(BUILD)/mame/tunes && mkdir -p $(BUILD)/mame/tunes
	cd $(BUILD)/mame/tunes && $(MAMEENV) MAMESOUND_LIST="$(TUNELIST)" $(MAME) $(MAMEHEADLESS) -rompath "$(CURDIR)/arcade" -nothrottle \
		-wavwrite sound.wav -seconds_to_run 3600 -autoboot_script "$(CURDIR)/tools/mamesound.lua" robocop > run.log 2>&1
music: $(BUILD)/mame/tunes/sound.txt
	$(VPYTHON) -I tools/msxmusic.py build --maps $(if $(filter 1,$(V9K_ROM)),--v9k) $(BUILD)/mame/tunes/sound.txt $(BUILD)/conv

# The effects and voices (tools/msxsfx.py): every command $05-$30, the stage's jingle $3B and the OKI's
# $3E-$4F, each alone in MAME (tools/mamesound.lua), as the SCC's 8-bit PCM: build/conv/sfx.bin,
# sfx_tab.inc (docs/SOUND_PLAN.md, "The sound effects"). Then the pairs the arcade sends in one frame
# and the port plays as one sound (tools/msxsfx.py PAIRS): his punch's $3F with a thug's cry, $48 70 us
# after it and $49 453 us after it (map 1's MAME walk), last so that every other recording stays as it was
FXLIST := $(shell python3 -c "print(','.join(f'{c:02x}:4' for c in list(range(5,0x31))+list(range(0x3e,0x50)))+',3b:7')"),3f+48/70:4,3f+49/453:4
$(BUILD)/mame/sfx/sound.txt: tools/mamesound.lua
	@rm -rf $(BUILD)/mame/sfx && mkdir -p $(BUILD)/mame/sfx
	cd $(BUILD)/mame/sfx && $(MAMEENV) MAMESOUND_LIST="$(FXLIST)" $(MAME) $(MAMEHEADLESS) -rompath "$(CURDIR)/arcade" -nothrottle \
		-wavwrite sound.wav -seconds_to_run 3600 -autoboot_script "$(CURDIR)/tools/mamesound.lua" robocop > run.log 2>&1
sfx: $(BUILD)/mame/sfx/sound.txt
	$(VPYTHON) -I tools/msxsfx.py build $(BUILD)/mame/sfx $(BUILD)/conv

# The in-game effects as SCC voices with PSG noise for the MSX2 and the MSX2+ (tools/msxsccfx.py, step SND1, the
# speed plan's S1): build/conv/sccfx.bin, sccfx.inc and sccfx.txt (the checks). PREVIEWS=dir also renders, on
# robocop2's SCC and PSG models (../robocop2/tools), each effect beside the arcade's and a listening sheet.
# Not in the ROM until the user approves the previews.
.PHONY: sccfx
sccfx: $(BUILD)/mame/sfx/sound.txt
	$(VPYTHON) -I tools/msxsccfx.py $(BUILD)/mame/sfx $(BUILD)/conv $(if $(PREVIEWS),--previews $(PREVIEWS))

# Map 4's arrest dialogue (tools/msxtalk.py, F7h4): talk.inc, the two lines of talk4 at the arcade's row and
# columns and their glyphs (the arcade's font in map 4's palette entries); msx/far12.asm types them
talk:
	$(VPYTHON) -I tools/msxtalk.py "$(SET)" $(IMG)/maincpu.bin $(BUILD)/conv

# The HUD (tools/msxhud.py, layout C): the arcade's text-layer characters it prints, as SCREEN 5 cells
# in the HUD's colours: build/conv/hud.bin, .inc and a preview (hud.png); its bar's length from ENERGY
hud: images
	$(VPYTHON) -I tools/msxhud.py "$(SET)" $(BUILD)/conv $(ENERGY)

# M3: the enemies' sprites (tools/msxenemies.py): build/conv/enemies_spr.bin, .inc, .npz and a preview
# (enemies.png), for stage 1's types: the thugs $01 and $2B, the gunman $02, the motorcycle $05, its
# explosions $0E and wheels $06, the bald thrower $1D (his grenade is a bullet: tools/msxsprites.py)
enemies: images
	$(VPYTHON) -I tools/msxenemies.py "$(SET)" $(IMG)/maincpu.bin $(BUILD)/mame/frame/frame_pal.bin \
		$(BUILD)/mame/frame/frame_palx.bin $(BUILD)/conv/stage1.pal $(BUILD)/conv 01 2b 02 01:12 05 0e 06 1d

# The ITEM marker's two sprites (tools/msxmark.py, the map 1 fidelity step): build/conv/mark.inc (its
# colour, matched as the game shows the stage's palette), mark_pat.inc (its patterns), mark.npz
mark: images
	$(VPYTHON) -I tools/msxmark.py "$(SET)" $(BUILD)/mame/frame/frame_pal.bin $(BUILD)/mame/frame/frame_palx.bin \
		$(BUILD)/conv/stage1.show.pal $(BUILD)/conv

# The motorcycle drawn by the VDP at 90 % (tools/msxbike.py): build/conv/bike.bin, bike_tab.inc, bike.png
bike: images
	$(VPYTHON) -I tools/msxbike.py "$(SET)" $(IMG)/maincpu.bin $(BUILD)/mame/frame/frame_pal.bin \
		$(BUILD)/mame/frame/frame_palx.bin $(BUILD)/conv/stage1.pal $(BUILD)/conv

# Engine 2: the play-field objects' frames (tools/msxfield.py: the gunman up high's atlas)
field: images
	$(VPYTHON) -I tools/msxfield.py "$(SET)" $(IMG)/maincpu.bin $(BUILD)/mame/frame/frame_pal.bin \
		$(BUILD)/mame/frame/frame_palx.bin $(BUILD)/conv/stage1.pal $(BUILD)/conv

# ED-209's body for the play field (tools/msxed209.py): build/conv/ed209.bin, .inc, _tab.inc and a preview
ed209: images
	$(VPYTHON) -I tools/msxed209.py "$(SET)" $(IMG)/maincpu.bin $(BUILD)/mame/frame/frame_pal.bin \
		$(BUILD)/mame/frame/frame_palx.bin $(BUILD)/conv/stage1.pal $(BUILD)/conv

# Map 5's boss $2D (tools/msxboss5.py; F10d): $(M27)/boss5.bin (the blob BS5: the right facing's 8 bodies at 80 %, the
# left mirrored while loading), boss5.inc, boss5_tab.inc, boss5.npz and a sheet; the preview with BOSS5_PREVIEW=PNG
# (walk1's snapshots beside it); msx/far26.asm draws it (F10d3)
BOSS5_SNAP ?= $(BUILD)/dossier/F10_map5/walk1/snap
boss5: images
	$(VPYTHON) -I tools/msxboss5.py "$(SET)" $(IMG)/maincpu.bin $(BUILD)/mame $(M27) $(if $(BOSS5_PREVIEW),--preview $(BOSS5_PREVIEW) --snap $(BOSS5_SNAP)/t00800.png$(comma)$(BOSS5_SNAP)/t01000.png)

# Map 7's ED-209 with a missile pod ($25, tools/msxed25.py; F12b0): build/conv/ed25.bin (the blob ED7: one facing's
# 15 cells, the other mirrored while loading), ed25.inc, ed25_tab.inc, ed25.npz and a sheet (map 1's ED-209 first:
# the remap check reads its cells)
ed25: ed209 $(call STAGE_CAP,7)
	$(VPYTHON) -I tools/msxed25.py "$(SET)" $(IMG)/maincpu.bin $(BUILD)/mame $(BUILD)/conv $(BUILD)/conv

# $25's homing missile $26 and its launch flash in sprites (tools/msxmiss26.py; F12b0): build/conv/miss26.bin, .inc
missile26: images $(call STAGE_CAP,7)
	$(VPYTHON) -I tools/msxmiss26.py "$(SET)" $(IMG)/maincpu.bin $(BUILD)/mame $(BUILD)/conv

# The thrower's grenade for the play field (tools/msxgren.py): build/conv/gren.bin, .inc, .npz
gren: images
	$(VPYTHON) -I tools/msxgren.py "$(SET)" $(BUILD)/conv

# The crates' explosion for the play field (tools/msxboom.py): build/conv/boom.bin, .inc, .npz and a preview
boom: images
	$(VPYTHON) -I tools/msxboom.py "$(SET)" $(IMG)/maincpu.bin $(BUILD)/mame/frame/frame_pal.bin \
		$(BUILD)/mame/frame/frame_palx.bin $(BUILD)/conv/stage1.pal $(BUILD)/conv

# M2: RoboCop's sprites (tools/msxsprites.py): build/conv/robocop_spr.bin, .inc and .png (a preview)
sprites: images
	$(VPYTHON) -I tools/msxsprites.py "$(SET)" $(IMG)/maincpu.bin $(BUILD)/mame/frame/frame_pal.bin \
		$(BUILD)/mame/frame/frame_palx.bin $(BUILD)/conv/stage1.pal $(BUILD)/conv

# A stage's play field rebuilt from the program ROM's maps (tools/levelmap.py; build/level): the
# front, the back and the two joined (no parallax). The palette comes from the stage's own palette RAM
# dump (LEVEL_DUMP): make frame's for stage 1 (attract play), which is also checked against that frame's
# sprite-less snapshot; make stagepal's for the others (build/mame/stagepal<N>: with stage 1's dump
# their colours come out wrong).
STAGE ?= 1
LEVEL_DUMP = $(if $(filter 1,$(STAGE)),$(BUILD)/mame/frame,$(BUILD)/mame/stagepal$(STAGE))
level: images $(LEVEL_DUMP)/frame_pal.bin
	$(VPYTHON) -I tools/levelmap.py "$(SET)" $(IMG)/maincpu.bin $(LEVEL_DUMP)/frame_pal.bin \
		$(LEVEL_DUMP)/frame_palx.bin $(STAGE) $(BUILD)/level $(if $(filter 1,$(STAGE)),--check $(BUILD)/mame/frame/snap/robocop/0001.png)

# Who writes a memory range, by 68000 PC, during the attract play (tools/mamewho.lua):
# make who WHO=24a000-24a7ff [WHOFROM=2400 WHOTO=2700]
WHO ?= 24a000-24a7ff
WHOFROM ?= 2400
WHOTO ?= 2700
who:
	@mkdir -p $(BUILD)/mame
	cd $(BUILD)/mame && $(MAMEENV) MAMEWHO_START=$(word 1,$(subst -, ,$(WHO))) MAMEWHO_END=$(word 2,$(subst -, ,$(WHO))) \
		MAMEWHO_FROM=$(WHOFROM) MAMEWHO_TO=$(WHOTO) MAMEWHO_STRIDE=$(WHOSTRIDE) MAMEWHO_PLAY=$(WHOPLAY) $(MAME) $(MAMEHEADLESS) -rompath "$(CURDIR)/arcade" \
		-nothrottle -seconds_to_run 120 -autoboot_script "$(CURDIR)/tools/mamewho.lua" robocop

# The simulated game frame (msx/bench/framesim.asm + RoboCop's sprite attributes + the thugs'
# rectangles) assembled with z80asm into build/proto/framesim.bin, to load at 0D000h in openMSX.
framesim: benchrects
	$(PYTHON) -I tools/framesim_sat.py > $(BUILD)/proto/framesim_sat.inc
	{ cat msx/bench/framesim.asm; cat $(BUILD)/proto/framesim_sat.inc; cat $(BUILD)/proto/bobrects.inc; } > $(BUILD)/proto/framesim_full.asm
	z80asm -o $(BUILD)/proto/framesim.bin $(BUILD)/proto/framesim_full.asm

# Silhouette rectangles of the thugs' real frames (from make stages' dumps) and the benchmark source
# with them, ready for msx_local_asm_load (build/proto/bobrects_full.asm).
benchrects:
	$(PYTHON) -I tools/bobrects.py "$(SET)" $(BUILD)/mame $(BUILD)/proto 10 24
	{ grep -v '^;' msx/bench/bobrects.asm; cat $(BUILD)/proto/bobrects.inc; } > $(BUILD)/proto/bobrects_full.asm

# Each stage started directly (stage select by a write tap), about 100 s of scripted play each
# (build/mame/stage<N>/summary.txt).
STAGEFRAMES ?= 7000
stages:
	for s in 1 2 3 4 5 6; do \
		rm -rf $(BUILD)/mame/stage$$s && mkdir -p $(BUILD)/mame/stage$$s && \
		(cd $(BUILD)/mame/stage$$s && $(MAMEENV) MAMEPLAY_STAGE=$$s MAMEPLAY_FRAMES=$(STAGEFRAMES) $(MAME) $(MAMEHEADLESS) \
			-rompath "$(CURDIR)/arcade" -nothrottle -seconds_to_run 200 \
			-autoboot_script "$(CURDIR)/tools/mameplay.lua" robocop > run.log 2>&1); \
	done

# A scripted play-through measuring the scene density by stage (build/mame/play; tools/mameplay.lua).
PLAYFRAMES ?= 138000
# The arcade in a window with sound, for comparisons by eye: the one MAME run that is not headless
# (the user's). The port's keys (tools/mame_keys.cfg): arrows, SPACE attack, M jump; 5 a coin, 1 the
# start. MAME's own files (settings, F12 snapshots, Shift+F7 / F7 states) go to build/mame/window.
mame:
	mkdir -p $(BUILD)/mame/window
	cd $(BUILD)/mame/window && $(MAME) robocop -rompath "$(CURDIR)/arcade" -window -skip_gameinfo \
		-ctrlrpath "$(CURDIR)/tools" -ctrlr mame_keys -cfg_directory cfg -nvram_directory nvram \
		-snapshot_directory snap -state_directory sta -input_directory inp

play:
	@rm -rf $(BUILD)/mame/play && mkdir -p $(BUILD)/mame/play
	cd $(BUILD)/mame/play && $(MAMEENV) MAMEPLAY_FRAMES=$(PLAYFRAMES) $(MAME) $(MAMEHEADLESS) \
		-rompath "$(CURDIR)/arcade" -nothrottle -seconds_to_run 2500 \
		-autoboot_script "$(CURDIR)/tools/mameplay.lua" robocop

# RoboCop's record under scripted inputs (tools/mameplayer.lua): build/mame/player/player.txt;
# LONG=1 walks right for a minute instead, firing and jumping; GUN=1 gives the gun and shoots each way;
# OBJS=1 walks the stage firing, logging the object table (build/mame/player/objects.txt).
# LOW=1 (with OBJS=1) adds a crouched shot after each one: his punches break the crates.
# WEAPON=n (with GUN=1) gives weapon n (48 shots) instead of weapon 0.
# WATCH=ffb540,ff8fa9 logs those bytes' changes with the writer's PC (build/mame/player/watch.txt).
playerlog:
	@rm -rf $(BUILD)/mame/player && mkdir -p $(BUILD)/mame/player
	cd $(BUILD)/mame/player && $(MAMEENV) MAMEPLAYER_LONG=$(LONG) MAMEPLAYER_GUN=$(GUN) MAMEPLAYER_OBJS=$(OBJS) MAMEPLAYER_LOW=$(LOW) MAMEPLAYER_WEAPON=$(WEAPON) MAMEPLAYER_WATCH=$(WATCH) MAMEPLAYER_CLEAR02=$(CLEAR02) MAMEPLAYER_SNAP=$(SNAP) MAMEPLAYER_SOUND=$(SOUND) $(MAME) $(MAMEHEADLESS) -rompath "$(CURDIR)/arcade" -nothrottle \
		-seconds_to_run 600 -autoboot_script "$(CURDIR)/tools/mameplayer.lua" robocop > run.log 2>&1

# The arcade's sound as heard (MAME's -wavwrite) on playerlog's walk with OBJS=1 LOW=1, the one
# SOUND=1 captures: build/mame/audio/stage1.wav; MUTE=fx keeps the music alone (stage1_nofx.wav: the
# YM2203 and the OKI silenced), MUTE=music the effects alone (stage1_nomusic.wav; tools/mameplayer.lua).
audio:
	@mkdir -p $(BUILD)/mame/audio && rm -rf $(BUILD)/mame/audio/cfg
	cd $(BUILD)/mame/audio && $(MAMEENV) MAMEPLAYER_OBJS=1 MAMEPLAYER_LOW=1 MAMEPLAYER_MUTE=$(MUTE) $(MAME) $(MAMEHEADLESS) -rompath "$(CURDIR)/arcade" -nothrottle \
		-wavwrite stage1$(if $(MUTE),_no$(MUTE)).wav -seconds_to_run 600 -autoboot_script "$(CURDIR)/tools/mameplayer.lua" robocop > run.log 2>&1

# Every sound command alone (tools/mamesound.lua): build/mame/sound/sound.txt (the chips' writes
# with the sequencer's tick) and sound.wav; SNDLIST="33:240,38:120" (hex command:seconds).
SNDLIST ?= 33:10
sound:
	@rm -rf $(BUILD)/mame/sound && mkdir -p $(BUILD)/mame/sound
	cd $(BUILD)/mame/sound && $(MAMEENV) MAMESOUND_LIST="$(SNDLIST)" $(MAME) $(MAMEHEADLESS) -rompath "$(CURDIR)/arcade" -nothrottle \
		-wavwrite sound.wav -seconds_to_run 3600 -autoboot_script "$(CURDIR)/tools/mamesound.lua" robocop > run.log 2>&1

# The arcade's reference walk of a round, a trace line every logic tick, for the port's fidelity audit
# (tools/mamewalk.lua: its header says how the round is set, what a tick and a lag pass are, how the keys
# are read, and lists every variable): $(WALKOUT)/$(WALK)/trace.txt, sound.txt, keys.txt, raw.txt, snap/,
# then tools/walkline.py's timeline.txt (every spawn, death, sound, score and state change) and pace.txt
# (logic ticks a second by 5 s window). make walk WALK=name WALKROUND=2 [WALKFROM=1: reached by play]
# [WALKKEYS="0 R 120 [R*3 RA*2]" or @file] [WALKPILOT=tools/mamewalk_map2.lua WALKENV="MAMEWALK_M2=clear"]
# [WALKPOKE=energy,clock] [WALKTICKS=2000] [WALKSNAP=30] [WALKSNAPAT=12,57] [WALKCHANGES=120] [WALKDIFF=easy
# WALKENERGY=medium].
# From a worktree: WALKSET (the set's folder), WALKPROG (maincpu.bin) and WALKOUT point at the main checkout's.
WALK ?= walk
WALKOUT ?= $(BUILD)/walk
WALKSET ?= $(CURDIR)/arcade
WALKPROG ?= $(IMG)/maincpu.bin
WALKROUND ?= 2
WALKFROM ?=
WALKKEYS ?=
WALKPILOT ?=
WALKENV ?=
WALKPOKE ?=
WALKTICKS ?= 2000
WALKSNAP ?= 30
WALKSNAPAT ?=
WALKCHANGES ?=
WALKDIFF ?= easy
WALKENERGY ?= medium
WALKSECONDS ?= 900
# names not in analysis/main_68k.sym yet, for the timeline's PCs (a file of its lines)
WALKSYMS ?=
walk:
	@rm -rf "$(WALKOUT)/$(WALK)" && mkdir -p "$(WALKOUT)/$(WALK)"
	cd "$(WALKOUT)/$(WALK)" && $(MAMEENV) MAMEWALK_ROUND=$(WALKROUND) MAMEWALK_FROM=$(WALKFROM) MAMEWALK_KEYS="$(WALKKEYS)" \
		MAMEWALK_PILOT="$(if $(WALKPILOT),$(CURDIR)/$(WALKPILOT))" MAMEWALK_POKE=$(WALKPOKE) MAMEWALK_TICKS=$(WALKTICKS) \
		MAMEWALK_SNAPEVERY=$(WALKSNAP) MAMEWALK_SNAPAT=$(WALKSNAPAT) MAMEWALK_CHANGES=$(WALKCHANGES) MAMEWALK_RAW=1 \
		MAMEWALK_DIFF=$(WALKDIFF) \
		MAMEWALK_ENERGY=$(WALKENERGY) $(WALKENV) $(MAME) $(MAMEHEADLESS) -rompath "$(WALKSET)" -nothrottle \
		-seconds_to_run $(WALKSECONDS) -autoboot_script "$(CURDIR)/tools/mamewalk.lua" robocop > run.log 2>&1
	@cat "$(WALKOUT)/$(WALK)/run.log"
	$(PYTHON) -I tools/walkline.py timeline "$(WALKOUT)/$(WALK)" "$(WALKPROG)" --sym analysis/main_68k.sym \
		$(if $(WALKSYMS),--sym "$(WALKSYMS)") --out "$(WALKOUT)/$(WALK)/timeline.txt"
	$(PYTHON) -I tools/walkline.py pace "$(WALKOUT)/$(WALK)" > "$(WALKOUT)/$(WALK)/pace.txt"
	@tail -1 "$(WALKOUT)/$(WALK)/pace.txt"

# Map 2's reference walks (round 2; difficulty Easy and energy 40, the port's; his energy and the clock kept
# but in r1): r1 the start, every frame that changes from the round's set-up to tick 120 (r1p: reached by
# playing round 1, from its last pass); r2 right at the port's scene timing with no shot (the gate's m2s:
# left 20.16 s after the first tick, right again at 26.16 s); r2q the pilot's quiet walk (an attack only at
# what blocks him), r3 its walk shooting to the boss point and 150 ticks on (r3p: reached by play; r3k: r3's
# keys.txt run again), r4 the whole map to its clear, r4w the same with the van left alone for 480 ticks,
# r4n r4 at the factory's Difficulty (Normal), r4s r4n for 4,000 ticks with standing shots only (the van's
# window is over them: no hit once weapon 1 is spent). The comparisons print how many lines are equal.
WALK2 := $(MAKE) --no-print-directory walk WALKROUND=2 WALKPOKE=energy,clock
M2PILOT := WALKPILOT=tools/mamewalk_map2.lua
walk2:
	$(WALK2) WALK=r1 WALKPOKE= WALKTICKS=130 WALKCHANGES=120 WALKSNAP=0
	$(WALK2) WALK=r1p WALKFROM=1 WALKPOKE= WALKTICKS=130 WALKCHANGES=120 WALKSNAP=0
	$(WALK2) WALK=r2 WALKKEYS="0 R 20.16s L 26.16s R" WALKTICKS=2000
	$(WALK2) WALK=r2q $(M2PILOT) WALKENV="MAMEWALK_M2=quiet" WALKTICKS=6000
	$(WALK2) WALK=r3 $(M2PILOT) WALKENV="MAMEWALK_M2=shoot" WALKTICKS=6000
	$(WALK2) WALK=r3p WALKFROM=1 $(M2PILOT) WALKENV="MAMEWALK_M2=shoot" WALKTICKS=6000
	$(WALK2) WALK=r3k WALKKEYS="@../r3/keys.txt" WALKTICKS=6000
	$(WALK2) WALK=r4 $(M2PILOT) WALKENV="MAMEWALK_M2=clear" WALKTICKS=9000
	$(WALK2) WALK=r4w $(M2PILOT) WALKENV="MAMEWALK_M2=clear MAMEWALK_M2HOLD=480" WALKTICKS=9000
	$(WALK2) WALK=r4n $(M2PILOT) WALKENV="MAMEWALK_M2=clear" WALKTICKS=9000 WALKDIFF=normal
	$(WALK2) WALK=r4s $(M2PILOT) WALKENV="MAMEWALK_M2=clear MAMEWALK_M2STAND=1" WALKTICKS=4000 WALKDIFF=normal
	-$(PYTHON) -I tools/walkline.py cmp "$(WALKOUT)/r3" "$(WALKOUT)/r3p"
	-$(PYTHON) -I tools/walkline.py cmp "$(WALKOUT)/r3" "$(WALKOUT)/r3k"
	-$(PYTHON) -I tools/walkline.py cmp "$(WALKOUT)/r1" "$(WALKOUT)/r1p"
	-$(PYTHON) -I tools/walkline.py cmp "$(WALKOUT)/r4" "$(WALKOUT)/r4n"

# The shown sprite list's order around his shots (tools/mameorder.lua): build/mame/order/order.txt
order:
	@rm -rf $(BUILD)/mame/order && mkdir -p $(BUILD)/mame/order
	cd $(BUILD)/mame/order && $(MAMEENV) $(MAME) $(MAMEHEADLESS) -rompath "$(CURDIR)/arcade" -nothrottle \
		-seconds_to_run 300 -autoboot_script "$(CURDIR)/tools/mameorder.lua" robocop > run.log 2>&1

# MSX picture prototypes of the captured frame (build/proto): SCREEN 5/8/12 VRAM images and previews,
# the frame's sprites from the set, RoboCop's MSX2 hardware-sprite estimate. Needs numpy and Pillow.
VPYTHON ?= $(HOME)/.venvs/msxports/bin/python
proto: frame
	$(VPYTHON) -I tools/msxproto.py "$(SET)" $(BUILD)/mame/frame $(BUILD)/proto

# One game frame for the MSX prototypes (build/mame/frame): full and sprite-less snapshots, palette
# and sprite RAM (tools/mameframe.lua).
FRAMEAT ?= 3000
# A stage's palette RAM as it plays (tools/mamestagepal.lua: a game started with the stage byte forced),
# for its conversion: build/mame/stagepal<STAGE>/frame_pal.bin, frame_palx.bin and a snapshot.
# (REPRO1) STAGEPALWAIT: the frames between the stage's start of play and the dump; maps 2-7's conversions in the
# ROM come from dumps at 1500 (frame 1631: their stagepal.txt of 2026-11-11; the script's own default, 120, gives map
# 2's roof light no colour of its own and m27level stops)
STAGEPALWAIT ?= 1500
stagepal:
	@rm -rf $(BUILD)/mame/stagepal$(STAGE) && mkdir -p $(BUILD)/mame/stagepal$(STAGE)
	cd $(BUILD)/mame/stagepal$(STAGE) && $(MAMEENV) MAMESTAGEPAL_STAGE=$(STAGE) MAMESTAGEPAL_WAIT=$(STAGEPALWAIT) $(MAME) $(MAMEHEADLESS) \
		-rompath "$(CURDIR)/arcade" -nothrottle -seconds_to_run 120 \
		-autoboot_script "$(CURDIR)/tools/mamestagepal.lua" robocop

# The bonus round's screen, pictures and tables for msx/far9.asm (tools/msxbonus.py, from `make bonus BOT=0`):
# build/conv/bonus/bonus.bin (blob BON: bonus_z.bin, packed by tools/zxpics.py), bonus.inc, bonus_tab.inc, bonus_preview.png
msxbonus: $(BUILD)/mame/bonus0/bonus.txt
	@mkdir -p $(BUILD)/conv/bonus
	$(VPYTHON) -I tools/msxbonus.py "$(SET)" $(IMG)/maincpu.bin $(BUILD)/mame/bonus0 $(BUILD)/conv/bonus
	$(PYTHON) -I tools/zxpics.py bonus $(BUILD)/conv/bonus/bonus.bin $(BUILD)/conv/bonus/bonus.inc $(BUILD)/conv/bonus/bonus_z.bin
$(BUILD)/mame/bonus0/bonus.txt:
	$(MAKE) bonus BOT=0

# The shooting bonus round (round 3; step F6, tools/mamebonus.lua): a game whose first stage is forced to
# a bonus round, played with no input (BOT=0) or by a bot (BOT=1); build/mame/bonus<BOT>: snapshots, the
# palette, a sprite-less frame and bonus.txt, a line a frame (tools/msxbonus.py reads bonus0)
BOT ?= 0
bonus:
	@rm -rf $(BUILD)/mame/bonus$(BOT) && mkdir -p $(BUILD)/mame/bonus$(BOT)
	cd $(BUILD)/mame/bonus$(BOT) && $(MAMEENV) MAMEBONUS_BOT=$(BOT) $(MAME) $(MAMEHEADLESS) \
		-rompath "$(CURDIR)/arcade" -nothrottle -seconds_to_run 150 \
		-autoboot_script "$(CURDIR)/tools/mamebonus.lua" robocop

frame:
	@rm -rf $(BUILD)/mame/frame && mkdir -p $(BUILD)/mame/frame
	cd $(BUILD)/mame/frame && $(MAMEENV) MAMEFRAME_AT=$(FRAMEAT) $(MAME) $(MAMEHEADLESS) \
		-rompath "$(CURDIR)/arcade" -nothrottle -seconds_to_run 120 \
		-autoboot_script "$(CURDIR)/tools/mameframe.lua" robocop

# Where the 68000's busy time goes: MAME's trace over attract play, by routine (build/mame/profile.txt).
TRACEFROM ?= 3000
TRACEFRAMES ?= 57
profile:
	@mkdir -p $(BUILD)/mame
	cd $(BUILD)/mame && rm -f trace68k.txt && $(MAMEENV) MAMETRACE_FROM=$(TRACEFROM) MAMETRACE_FRAMES=$(TRACEFRAMES) \
		$(MAME) $(MAMEHEADLESS) -rompath "$(CURDIR)/arcade" -nothrottle -seconds_to_run 200 -debug -debugger none \
		-autoboot_script "$(CURDIR)/tools/mametrace.lua" robocop
	$(PYTHON) -I tools/traceprof.py $(BUILD)/mame/trace68k.txt $(BUILD)/rea/procedures.tsv analysis/main_68k.sym 25 \
		> $(BUILD)/mame/profile.txt
	rm -f $(BUILD)/mame/trace68k.txt

# Scene measurements of the attract play (build/mame/scene.txt): colours, sprites per line,
# scroll speeds, palettes, tile codes (tools/mamescene.lua).
SCENEFROM ?= 2300
SCENETO ?= 4300
scene:
	@mkdir -p $(BUILD)/mame
	cd $(BUILD)/mame && $(MAMEENV) MAMESCENE_FROM=$(SCENEFROM) MAMESCENE_TO=$(SCENETO) $(MAME) $(MAMEHEADLESS) \
		-rompath "$(CURDIR)/arcade" -nothrottle -seconds_to_run 280 \
		-autoboot_script "$(CURDIR)/tools/mamescene.lua" robocop > scene.txt

# MAME's listings of the HuC6280 PROM and the R65C02 program (build/mame/{sub,audio}.dasm).
dasm:
	@mkdir -p $(BUILD)/mame
	cd $(BUILD)/mame && $(MAMEENV) $(MAME) $(MAMEHEADLESS) -rompath "$(CURDIR)/arcade" -seconds_to_run 20 \
		-debug -debugger none -autoboot_script "$(CURDIR)/tools/mamedasm.lua" robocop

# The 68000's logic rate, idle share and sprite count through the attract sequence
# (build/mame/load.txt; MAMELOAD_FRAMES frames, one line every MAMELOAD_STEP).
LOADFRAMES ?= 6900
load:
	@mkdir -p $(BUILD)/mame
	cd $(BUILD)/mame && $(MAMEENV) MAMELOAD_FRAMES=$(LOADFRAMES) $(MAME) $(MAMEHEADLESS) \
		-rompath "$(CURDIR)/arcade" -nothrottle -seconds_to_run 200 \
		-autoboot_script "$(CURDIR)/tools/mameload.lua" robocop > load.txt

# MAME's address maps of the three CPUs (build/mame/maps.txt).
map:
	@mkdir -p $(BUILD)/mame
	cd $(BUILD)/mame && $(MAMEENV) $(MAME) $(MAMEHEADLESS) -rompath "$(CURDIR)/arcade" -seconds_to_run 20 \
		-autoboot_script "$(CURDIR)/tools/mamemap.lua" robocop > maps.txt

# The CPU images for REA (maincpu.bin at 0x0, audiocpu.bin at 0x8000, sub.bin = the HuC6280 PROM).
images:
	$(PYTHON) -I tools/arcadeimg.py "$(SET)" $(IMG)

seeds: images
	$(PYTHON) -I tools/ghidra_seeds.py $(IMG)/maincpu.bin analysis/main_68k.sym analysis/ghidra_seeds.tsv

# Rebuilds the set in MAME 0.289's layout (old dumps carry the two PROMs at double size).
set:
	$(PYTHON) -I tools/fixset.py "$(SRC)" "$(SET)"

# Checks every ROM of the set against MAME's database (CRC-32 and SHA-1).
verify:
	$(MAME) -noreadconfig -rompath arcade -verifyroms robocop

# MAME's description of the board: CPUs, sound chips, screen, ROM regions.
info:
	@mkdir -p $(BUILD)/mame
	$(MAME) -noreadconfig -listxml robocop > $(BUILD)/mame/robocop.xml

# Headless snapshots of the original at the given frames (build/mame/snap/robocop/*.png).
snap:
	@mkdir -p $(BUILD)/mame
	cd $(BUILD)/mame && $(MAMEENV) MAMESNAP_FRAMES="$(FRAMES)" $(MAME) $(MAMEHEADLESS) \
		-rompath "$(CURDIR)/arcade" -nothrottle -seconds_to_run $(MAXSECONDS) \
		-autoboot_script "$(CURDIR)/tools/mamesnap.lua" robocop

# (LINT1) The far banks' bank safety (tools/banklint.py): no far bank calls a fixed routine that leaves another
# bank at A000h (map 3's crash, CR1); tests/test_banklint.py runs it too, with CR1's line as its negative control
banklint:
	$(PYTHON) -I tools/banklint.py

# (BM3e) The RAM map's overlaps (tools/ramlint.py): no two names share a byte while both can be live on a map (map 5's
# work met four: RD5b, BM1b, F10f4b, BM3d); tests/test_ramlint.py runs it too, with BM3d's rf_xb as its negative control
ramlint:
	$(PYTHON) -I tools/ramlint.py $(if $(filter 1,$(M6_ON)),--m6) $(if $(filter 1,$(M7_ON)),--m7 --build $(BUILD))

# (K1) The logic/render split's lint (tools/renderlint.py, docs/V9990_SPLIT.md): the logic routines touch no VDP port
# and name the renderer only at v1.0.0's entry points (tools/renderlint_known.txt); --selftest is its negative control
renderlint:
	$(PYTHON) -I tools/renderlint.py
	$(PYTHON) -I tools/renderlint.py --selftest

# (m2a) The V9990 edition's stubs (tools/stublint.py): no stub's bank and no picture bank variable (bm_b, gn_b, fld_b,
# fld8_b, bk_b, spr_hb) read outside `if V9K == 0`, but for its lists of routines dead in the V9K build; tests/test_stublint.py
# is its negative control
stublint:
	$(PYTHON) -I tools/stublint.py

test: banklint ramlint renderlint stublint
	$(PYTHON) -I -m unittest discover -s tests -v

# The V9990 bench's test ROM (K0, 2026-11-30): msx/v9k/v9test.asm with the data tools/v9k/mkv9test.py encodes from
# tools/v9k/v9scene.py -> build/v9k/game_v9test.rom (a 2 MiB Konami SCC ROM), .labels and .frames, for the gate's
# list v9k (tools/gate/README.md, "6. The V9990 edition's machines and bench"); tests/test_v9990screen.py checks
# the renderer with the run's dumps (V9K_DUMPS) and with tests/data/v9k's fixtures
v9k:
	@mkdir -p $(BUILD)/v9k
	$(PYTHON) -I tools/v9k/mkv9test.py msx/v9k/v9test.asm $(BUILD)/v9k

# K3a: map 1 on the V9990 (docs/V9990_PLAN.md). v9cap: MAME's run of map 1 with tools/v9k/mamev9k.lua beside map 1's
# pilot (the sprite lists, the scroll registers, the palette and text RAM; snapshots every 20 ticks). v9map1: the
# layers' and the sprites' converters (build/v9k/map1). v9view: the viewer ROM that replays the run on the V9990
# (build/v9k/view/game_v9view.rom; the gate's v9 job dumps its frames). v9previews: the previews from the gate's dumps.
V9CAP ?= $(BUILD)/v9k/mame/m1
V9OUT ?= $(BUILD)/v9k/view/run
V9PREV ?= $(BUILD)/v9k/previews
# The file rules (K3f, REPRO1's rule: one `make rom` from a fresh clone builds the V9990 edition): the capture's stamp
# $(V9CAP)/v9cap.stamp (made once; `make v9cap` runs it again), map 1's conversions' stamp build/v9k/map1/v9map1.stamp
# and each window's build/v9k/map1_W/v9win.stamp (`make v9win V9K_WIN=W`: v9k3b's part of window W without its viewer).
V9CAPSTAMP = $(V9CAP)/v9cap.stamp
V9M1 := $(BUILD)/v9k/map1
V9CONV := tools/v9k/v9layers.py tools/v9k/v9sprites.py tools/v9k/v9hud.py tools/v9k/v9conv.py
v9cap: images
	$(MAKE) --no-print-directory walk WALK=$(notdir $(V9CAP)) WALKOUT=$(patsubst %/,%,$(dir $(V9CAP))) WALKROUND=1 \
		WALKPOKE=energy,clock WALKDIFF=normal WALKTICKS=9000 WALKSNAP=20 WALKSECONDS=900 WALKPILOT=tools/v9k/mamev9k.lua \
		WALKENV="V9K_INNER=$(CURDIR)/tools/mamewalk_map1.lua"
	@touch $(V9CAPSTAMP)
$(V9CAPSTAMP):
	$(MAKE) --no-print-directory v9cap
# K4b: map 1 with ED-209 smoking (tools/v9k/mamewalk_m1ed.lua: the gunmen up high left alone, as the port's runs
# leave them; jumps and shots at ED-209, its energy set to 0 at 1,800 ticks after the boss point if it still has some):
# build/v9k/mame/m1ed, beside v9cap's capture (the same files)
v9caped: images
	$(MAKE) --no-print-directory walk WALK=m1ed WALKOUT=$(BUILD)/v9k/mame WALKROUND=1 WALKPOKE=energy,clock WALKDIFF=normal \
		WALKTICKS=4500 WALKSNAP=10 WALKSECONDS=400 WALKPILOT=tools/v9k/mamev9k.lua \
		WALKENV="V9K_INNER=$(CURDIR)/tools/v9k/mamewalk_m1ed.lua V9K_PWD=$(CURDIR) MAMEWALK_M1UP=0"
v9map1: images
	@mkdir -p $(V9M1)
	$(VPYTHON) -I tools/v9k/v9layers.py "$(SET)" $(IMG)/maincpu.bin $(V9CAP) $(V9M1)
	$(VPYTHON) -I tools/v9k/v9sprites.py "$(SET)" $(IMG)/maincpu.bin $(V9CAP) $(V9M1)/layers.npz $(V9M1)
	$(VPYTHON) -I tools/v9k/v9hud.py "$(SET)" $(V9CAP) $(V9M1)/layers.npz $(V9M1)
	@touch $(V9M1)/v9map1.stamp
$(V9M1)/v9map1.stamp: $(V9CAPSTAMP) $(V9CONV)
	$(MAKE) --no-print-directory v9map1
V9K_WIN ?= A
v9win: images
	@mkdir -p $(BUILD)/v9k/map1_$(V9K_WIN)
	V9K_WIN=$(V9K_WIN) $(VPYTHON) -I tools/v9k/v9layers.py "$(SET)" $(IMG)/maincpu.bin $(V9CAP) $(BUILD)/v9k/map1_$(V9K_WIN)
	cp $(V9M1)/sprites.npz $(V9M1)/sprites.json $(BUILD)/v9k/map1_$(V9K_WIN)/
	V9K_WIN=$(V9K_WIN) $(VPYTHON) -I tools/v9k/v9hud.py "$(SET)" $(V9CAP) $(BUILD)/v9k/map1_$(V9K_WIN)/layers.npz $(BUILD)/v9k/map1_$(V9K_WIN)
	@touch $(BUILD)/v9k/map1_$(V9K_WIN)/v9win.stamp
$(BUILD)/v9k/map1_%/v9win.stamp: $(V9M1)/v9map1.stamp
	$(MAKE) --no-print-directory v9win V9K_WIN=$*
v9view: v9map1
	$(VPYTHON) -I tools/v9k/mkv9view.py msx/v9k/v9view.asm msx/v9k/v9test.asm $(V9CAP) $(BUILD)/v9k/map1 $(BUILD)/v9k/view
v9previews:
	$(VPYTHON) -I tools/v9k/v9previews.py $(BUILD)/v9k/view $(V9OUT)/dumps $(V9CAP) $(BUILD)/v9k/map1 $(V9PREV)

# K3b: the props' colours (the hue and lightness guard), the HUD (tools/v9k/v9hud.py: sprites of the arcade's text
# characters, its colours by raster palette swaps) and the window layouts A, B, C (tools/v9k/v9conv.py WINDOWS).
# v9k3b: each layout's data and viewer ROM into build/v9k/gk3b (game_v9vA.rom, ...), for the gate's list
#   gq_go v9k3b [list [list v9 v9vA Panasonic_FS-A1GT+gfx9000 v_k3bA 41] [list v9 v9vB ...] [list v9 v9vC ...]]
# with ::V9_END 150 and gt_init build/v9k/gk3b/$(V9K_RUN) build/v9k/gk3b; v9k3bprev: the previews, the swaps' lines, the
# zero-glitch check and the index images from that run (K3A_VIEW: a K3a run's build/v9k/view, for the before pictures).
V9K_RUN ?= run
K3A_VIEW ?= $(BUILD)/v9k/view
v9k3b: v9map1
	@mkdir -p $(BUILD)/v9k/gk3b
	for W in A B C; do \
	  $(MAKE) --no-print-directory v9win V9K_WIN=$$W && \
	  V9K_WIN=$$W $(VPYTHON) -I tools/v9k/mkv9view.py msx/v9k/v9view.asm msx/v9k/v9test.asm $(V9CAP) $(BUILD)/v9k/map1_$$W $(BUILD)/v9k/view_$$W && \
	  for e in rom labels frames; do cp $(BUILD)/v9k/view_$$W/game_v9view.$$e $(BUILD)/v9k/gk3b/game_v9v$$W.$$e; done || exit 1; \
	done
v9k3bprev:
	V9K_RUN=$(V9K_RUN) $(VPYTHON) -I tools/v9k/v9k3b.py $(BUILD) $(V9CAP) $(K3A_VIEW) $(K3A_VIEW)/run/dumps $(V9PREV)_k3b

# VRAM LAB 5 for real machines (msx/lab.asm, tools/mklab.py; docs/PORT_PLAN.md "Real machines")
lab:
	@mkdir -p $(BUILD)/rom
	$(PYTHON) -I tools/mklab.py $(BUILD)/rom/vramlab5.rom

# LAB 6 for real machines: the second sprite table switched at a line (msx/lab6.asm; docs/PORT_PLAN.md
# "Real machines", LAB 6)
lab6:
	@mkdir -p $(BUILD)/rom
	$(PYTHON) -I tools/mklab.py $(BUILD)/rom/lab6.rom msx/lab6.asm

clean:
	rm -rf $(BUILD)

# The MSX turbo R Technical Hand Book (ASCII; a scan: 201 pages of images, no text layer), fetched on the user's
# order (2026-11-30) into the git-ignored reference/ (third-party text: never commit it). The MSX2 Technical
# Handbook stays in robocop2/reference (msxports/CLAUDE.md).
TRTH_URL = https://hansotten.file-hunter.com/uploads/files/MSX_turboR_technical_hand_book.pdf
TRTH_SHA = 2f5554d639d4a475be7ccf4a8ef261e522ab30d826d1be0c84d5dbec9855fa7d
TRTH = reference/MSX-turboR-Technical-Handbook/MSX_turboR_technical_hand_book.pdf
.PHONY: reference
TRTH_PAGES = reference/MSX-turboR-Technical-Handbook/pages
reference: $(TRTH) $(TRTH_PAGES)/trth_p001-010.pdf
$(TRTH_PAGES)/trth_p001-010.pdf: $(TRTH)
	swift tools/trth_split.swift $(TRTH) $(TRTH_PAGES) 10
$(TRTH):
	@mkdir -p $(dir $@)
	curl -sSL --max-time 900 -o $@.part "$(TRTH_URL)"
	echo "$(TRTH_SHA)  $@.part" | shasum -a 256 -c -
	mv $@.part $@

# Yamaha's YMF278B (OPL4) Application Manual (docs/OPL4_MANUAL_INDEX.md): the user's copy, put in the git-ignored
# reference/ by hand (it cannot be fetched). Its OCR (manual.txt) is made when the PDF is there.
OPL4MAN = reference/YMF278B-OPL4-Application-Manual/YMF278B_OPL4_Application_Manual.pdf
reference: $(if $(wildcard $(OPL4MAN)),$(dir $(OPL4MAN))manual.txt)
$(dir $(OPL4MAN))manual.txt: $(OPL4MAN)
	swift tools/pdf_text.swift $< > $@.part
	mv $@.part $@

# The OPL4 study (docs/OPL4_STUDY.md): the sound CPU's writes to its three chips with their IRQ and tick
# (tools/opl4/mameopl.lua) and MAME's output, every tune, every effect and every OKI sample command alone:
# $(BUILD)/opl4/cap/opl.txt and opl.wav (44.1 kHz). About 700 s of emulated time, capped.
OPL4LIST ?= 31:30,32:12,33:80,34:15,35:100,36:15,37:100,38:20,39:70,3A:30,3B:7,3C:6,3D:10,05:2,06:2,07:2,08:2,09:2,0A:2,0B:2,0C:2,0D:2,0E:2,0F:2,10:2,11:2,12:2,13:2,14:2,15:2,16:2,17:2,18:2,19:2,1A:2,1B:2,1C:2,1D:2,1E:2,1F:2,20:2,21:2,22:2,23:2,24:2,25:2,26:2,27:2,28:2,29:2,2A:2,2B:2,2C:2,2D:2,2E:2,2F:2,30:1,3E:3,3F:3,40:3,41:3,42:3,43:3,44:3,45:3,46:3,47:3,48:3,49:3,4A:3,4B:3,4C:3,4D:3,4E:3,4F:3
.PHONY: opl4cap
opl4cap:
	@rm -rf $(BUILD)/opl4/cap && mkdir -p $(BUILD)/opl4/cap
	cd $(BUILD)/opl4/cap && $(MAMEENV) MAMEOPL_LIST="$(OPL4LIST)" $(MAME) $(MAMEHEADLESS) -rompath "$(CURDIR)/arcade" -nothrottle \
		-samplerate 44100 -wavwrite opl.wav -seconds_to_run 1200 -autoboot_script "$(CURDIR)/tools/opl4/mameopl.lua" robocop > run.log 2>&1

# S1a (docs/OPL4_STUDY.md section 8): the tunes the port plays (msx/sound.asm's mus_q 1-10: $33, $38, $32,
# $3C, $31, $35, $37, $3A, $39, $3D), each alone and long enough for its loop to show twice ($37's is 6240
# ticks), then stage 1's tune faded as task_01 does ($C2-$DE every 2 of the 68000's frames, then $C0), then
# (S1f) the clear's jingle $3B (the port's effect without an OPL, the OPL player's tune 11 with one):
# $(BUILD)/opl4/tunes/opl.txt and opl.wav. About 770 s of emulated time, capped.
OPL4TUNES ?= 33:80,38:24,32:12,3C:6,31:32,35:100,37:250,3A:45,39:120,3D:30,33:8,$(shell python3 -c "print(','.join('+%02X:0.0348' % c for c in range(0xC2, 0xDE, 2)))"),+DE:3,+C0:3,3B:8
.PHONY: opl4tunes opl4music
opl4tunes: $(BUILD)/opl4/tunes/opl.txt
$(BUILD)/opl4/tunes/opl.txt: tools/opl4/mameopl.lua
	@rm -rf $(BUILD)/opl4/tunes && mkdir -p $(BUILD)/opl4/tunes
	cd $(BUILD)/opl4/tunes && $(MAMEENV) MAMEOPL_LIST="$(OPL4TUNES)" $(MAME) $(MAMEHEADLESS) -rompath "$(CURDIR)/arcade" -nothrottle \
		-samplerate 44100 -wavwrite opl.wav -seconds_to_run 1200 -autoboot_script "$(CURDIR)/tools/opl4/mameopl.lua" robocop > run.log 2>&1
# S1a: the tunes' streams for the OPL4's FM or an OPL3's (tools/opl4/opl4music.py, checked tick by tick against
# the capture): $(BUILD)/conv/opl4.bin (blob OPL, placed by tools/mkrom.py --opl) and opl4_tab.inc (the F-numbers)
opl4music: $(BUILD)/opl4/tunes/opl.txt
	$(PYTHON) -I tools/opl4/opl4music.py build $(BUILD)/opl4/tunes/opl.txt $(BUILD)/conv

# (S1c) The OKI's phrases on an OPL4's wavetable (tools/opl4/okiwave.py): release 1.0.0's own PCM of $3E-$4F (make sfx)
# loaded at power-on (msx/opl4/okiload.asm); each command's OKI voice from MAME's writes, its level from MAME's RMS,
# OKI_DB more for the balance against the FM: $(BUILD)/conv/oki_tab.inc (msx/opl4/oki.asm), oki_tab.txt
OKI_DB ?= 0
opl4oki: sfx
	$(VPYTHON) -I tools/opl4/okiwave.py build $(BUILD)/mame/sfx $(BUILD)/conv $(OKI_DB)

# The OPL4 study's probe ROM (msx/opl4/probe.asm, 32 KiB, for openMSX's FS-A1GT with an OPL4 or the OPL3
# cartridge): tune $33's first $(OPL4PROBE_S) s from `make opl4cap` and OKI phrase $(OPL4PHRASE), made by
# tools/opl4/opl4cap.py probe into $(BUILD)/opl4/probe/probe.rom.
OPL4PROBE_S ?= 12
OPL4PHRASE ?= 10
.PHONY: opl4probe
opl4probe:
	@mkdir -p $(BUILD)/opl4/probe
	$(PYTHON) tools/opl4/opl4cap.py probe $(BUILD)/opl4/cap/opl.txt $(SET) 33 $(OPL4PROBE_S) $(OPL4PHRASE) $(BUILD)/opl4/probe
	cp msx/opl4/probe.asm $(BUILD)/opl4/probe/
	cd $(BUILD)/opl4/probe && z80asm -o probe.bin probe.asm && $(PYTHON) -c "d = open('probe.bin', 'rb').read(); \
		assert len(d) <= 32768, len(d); open('probe.rom', 'wb').write(d + bytes([255]) * (32768 - len(d))); print('probe.bin', len(d))"

# K3c: the V9990 test ROM (map 1 on the V9990, docs/V9990_PLAN.md): v9game, map 1's renderer data
# (tools/v9k/mkv9game.py from K3b's window A conversions, $(V9MAP)); v9rom, the game with V9K_ROM=1 (mkrom --v9k: the
# renderer msx/v9k/v9boot.asm and v9r.asm as the far banks FAR30-FAR31, its data as the blobs V9H, V9P, V9C1-3, and
# the blobs the test ROM never shows stubbed: the title, the story, the films, the bonus round, the ending, maps
# 6-7's bosses) into build/rom/game_v9k.rom
V9MAP ?= $(BUILD)/v9k/map1_A
V9STUBS := TITLE STORY BPP BPD FILM1 FILM2 BON END ED7 SM7 B6A B6C KD27 RBF TK27
v9game: $(V9CAPSTAMP) $(if $(filter $(BUILD)/v9k/map1_%,$(V9MAP)),$(V9MAP)/v9win.stamp)
	$(VPYTHON) -I tools/v9k/mkv9game.py "$(SET)" $(IMG)/maincpu.bin $(V9CAP) $(V9MAP) $(BUILD)/v9k/game
	$(VPYTHON) -I tools/v9k/v9scenes.py $(V9MAP) $(BUILD)/v9k/game $(V9CAP) $(BUILD)/v9k/previews_k4c
# (jy4) map 4, the junk yard: jy3's data ($(V9G4): tools/v9k/jy3/mkv9map4.py from the round's captures, target v9game4 of
# tools/v9k/map4.mk), placed by tools/v9k/jy4/mkv9p4.py: the head (blob V9H4), V4A, V4B, the ends of six blobs' last
# banks (V4TA-V4TF); its equates and tables for msx/v9k/v9map4.asm and the banks with it
V9G4 := $(BUILD)/v9k/game4
# (nf2) map 3, the narcotics factory (round 5): nf3's data ($(V9G3): tools/v9k/map3pic.mk) placed by tools/v9k/nf2/mkv9p5.py in $(V9G5);
# its banks and streams are in V9R5BANKS, V9R5BANK0 and V9R5TAILS (the rom rule's head)
V9G5 := $(BUILD)/v9k/game5
# (om2b) map 5, the OMNI headquarters (round 7): om3's data ($(BUILD)/v9k/r7: tools/v9k/r7pic.mk) placed by tools/v9k/om2/mkv9p7.py in $(V9G7);
# its banks and streams are in the same three lists
V9G7 := $(BUILD)/v9k/game7
# (oc2b) map 6, OMNI's own building (round 8): oc3's data ($(BUILD)/v9k/r8: tools/v9k/r8pic.mk) placed by tools/v9k/oc2b/mkv9p8.py in $(V9G8);
# its banks and streams are in V9R8BANKS and V9R8TAILS
V9G8 := $(BUILD)/v9k/game8
# (ot2b) map 7, the OMNI tower (round 9): ot3's data ($(BUILD)/v9k/r9: tools/v9k/r9pic.mk) placed by tools/v9k/ot2b/mkv9p9.py in $(V9G9);
# its banks and streams are in V9R9BANKS and V9R9TAILS
V9G9 := $(BUILD)/v9k/game9
v9inc: v9game v9game2 v9game4 v9game3 v9r7 v9r8 v9r9 v9bonus sfx
	@mkdir -p $(BUILD)/rom
	$(VPYTHON) -I tools/v9k/m2d/v9mt.py $(BUILD)/v9k/game $(BUILD)/v9k/game2 $(V9G4)
	$(VPYTHON) -I tools/v9k/jy4/mkv9p4.py $(V9G4)
	cp $(V9G4)/v9p4.inc $(V9G4)/v9k4e.inc $(V9G4)/T4_*.inc $(V9G4)/jy3low.inc $(V9G4)/jy3hud.inc $(BUILD)/rom/
	$(VPYTHON) -I tools/v9k/nf2/mkv9p5.py $(BUILD)/v9k/game $(V9G4) $(V9G3) $(V9G5)
	cp $(V9G5)/v9p5.inc $(V9G5)/T5_*.inc $(BUILD)/rom/
	$(VPYTHON) -I tools/v9k/om2/mkv9p7.py $(BUILD)/v9k/game $(V9G4) $(BUILD)/v9k/r7 $(V9G7)
	cp $(V9G7)/v9p7.inc $(V9G7)/T7_*.inc $(BUILD)/rom/
	$(VPYTHON) -I tools/v9k/oc2b/mkv9p8.py $(BUILD)/v9k/game $(V9G4) $(V9G7) $(BUILD)/v9k/r8 $(V9G8)
	cp $(V9G8)/v9p8.inc $(V9G8)/T8_*.inc $(BUILD)/rom/
	$(VPYTHON) -I tools/v9k/ot2b/mkv9p9.py $(BUILD)/v9k/game $(V9G4) $(V9G7) $(V9G8) $(BUILD)/v9k/r9 $(V9G9)
	cp $(V9G9)/v9p9.inc $(V9G9)/T9_*.inc $(BUILD)/rom/
	$(VPYTHON) -I tools/v9k/ot5/mktalk9.py $(BUILD)/conv/talk7.inc $(BUILD)/v9k/r9/v9k9.inc $(IMG)/maincpu.bin $(BUILD)/rom/T9_talk.inc
	cp $(BUILD)/v9k/game/v9k.inc $(BUILD)/rom/v9k.inc
	cp $(BUILD)/v9k/game/v9k_scenes.inc $(BUILD)/rom/v9k_scenes.inc
	cp $(BUILD)/v9k/game/v9mt.inc $(BUILD)/v9k/game/v9mtd.inc $(BUILD)/v9k/game/v9mts.inc $(BUILD)/rom/
	cp $(BUILD)/v9k/game2/v9zx.inc $(BUILD)/v9k/game2/m2k3.inc $(BUILD)/v9k/game2/m2j2.inc $(BUILD)/rom/
	$(VPYTHON) -I tools/v9k/bn2/mkbnsfx.py $(BUILD)/mame/sfx $(BUILD)/conv $(V9BON)
	cp $(V9BON)/v9bonus.inc $(V9BON)/v9bonus_z.inc $(V9BON)/sfx_tabv.inc $(BUILD)/rom/
	$(VPYTHON) -I tools/v9k/jy5/mkr4sfx.py $(BUILD)/mame/sfx $(V9BON)/sfx_tabv.inc $(BUILD)/v9k/r4sfx $(BUILD)/rom
	$(VPYTHON) -I tools/v9k/nf5/mkr5sfx.py $(BUILD)/mame/sfx $(BUILD)/rom/sfx_tabv.inc $(BUILD)/v9k/r5sfx
	$(VPYTHON) -I tools/v9k/eq1s/mkq15sfx.py $(BUILD)/mame/sfx $(BUILD)/rom/sfx_tabv.inc $(BUILD)/v9k/q15sfx
	$(VPYTHON) -I tools/v9k/om4/mkr7sfx.py $(BUILD)/mame/sfx $(BUILD)/rom/sfx_tabv.inc $(BUILD)/v9k/r7sfx
	$(VPYTHON) -I tools/v9k/ocs/mkr8sfx.py $(BUILD)/mame/sfx $(BUILD)/rom/sfx_tabv.inc $(BUILD)/v9k/r8sfx
	$(VPYTHON) -I tools/v9k/ots/mkr9sfx.py $(BUILD)/mame/sfx $(BUILD)/rom/sfx_tabv.inc $(BUILD)/v9k/r9sfx
	$(VPYTHON) -I tools/v9k/fx72/mkshell.py $(BUILD)/mame/sfx $(BUILD)/conv $(BUILD)/rom/sfx_tabv.inc $(BUILD)/rom/oki_shell.inc
v9rom:
	$(MAKE) --no-print-directory rom V9K_ROM=1
# bn1 (2026-12-18, docs/V9990_BONUS_PLAN.md): the shooting bonus round (round 3) as the V9990's data, from the set, the
# program and MAME's palette of `make bonus BOT=0`: $(BUILD)/v9k/bonus (v9bonus.inc documents it); the packed files go to the
# ends of blobs S4, S2 and SPR (rom's --blobtail V9BT, V9B1, V9B2) and of far bank FAR11 (--fartail V9B3)
# (bn2) its sounds $0C, $23 and $2B, which the effects' set leaves out, and its gun's row: bnf1.bin and bnf2.bin, in the
# tails of SPN and S5 (V9F1, V9F2), and sfx_tabv.inc, the effects' table with them (v9inc: tools/v9k/bn2/mkbnsfx.py)
# (jy5) map 4's $26 and $0E: $(BUILD)/v9k/r4sfx/r4s.bin, blob R4S, two of ROOMB's banks; their rows put into build/rom's sfx_tabv.inc
# (v9inc: tools/v9k/jy5/mkr4sfx.py)
# (nf5) round 5's $1B and $1C: $(BUILD)/v9k/r5sfx (V5S, R5S), their rows put into the same file (tools/v9k/nf5/mkr5sfx.py)
# (eq1s) the name entry's letter $2D: $(BUILD)/v9k/q15sfx (Q15S), its row put into the same file (tools/v9k/eq1s/mkq15sfx.py)
# (om4s) round 7's spike $29: $(BUILD)/v9k/r7sfx (V7S), its row put into the same file (tools/v9k/om4/mkr7sfx.py)
# (ocs) round 8's laser $27: $(BUILD)/v9k/r8sfx (R8S), its row put into the same file (tools/v9k/ocs/mkr8sfx.py)
# (fx72) ED-209's shell $28 at the arcade's level against the music: its row in the same file, and its byte as an OPL4's phrase, oki_shell.inc
# (tools/v9k/fx72/mkshell.py)
# (ots) round 9's missile $21 and the talk's voice $4B: $(BUILD)/v9k/r9sfx (R9S), their rows put into the same file (tools/v9k/ots/mkr9sfx.py)
V9BON := $(BUILD)/v9k/bonus
.PHONY: v9bonus
v9bonus: $(V9BON)/v9bonus.inc
$(V9BON)/v9bonus.inc: tools/v9k/bn1/mkv9bonus.py tools/v9k/bn1/arc.py $(BUILD)/mame/bonus0/bonus.txt | images
	@mkdir -p $(V9BON)
	$(VPYTHON) -I tools/v9k/bn1/mkv9bonus.py arcade/robocop.zip $(IMG)/maincpu.bin $(BUILD)/mame/bonus0 $(V9BON)

# PR1: the probe ROM for testers with real hardware (msx/probe/, a 16 KiB plain ROM, no mapper): the machine, the
# V9990 (registers, VRAM writes and reads at every pace, palette, command engine, interrupts) and the OPL4 on one
# summary screen of the turbo R's own output: build/msx/ROBOCOP_V9990_PROBE.ROM and its testers' instructions.
# openMSX's checks: tools/probe/pr1run.tcl and tools/probe/pr1render.py.
.PHONY: probe
probe:
	@mkdir -p $(BUILD)/probe $(BUILD)/msx
	cp msx/probe/*.asm $(BUILD)/probe/
	cd $(BUILD)/probe && z80asm -o probe_ram.bin probe_ram.asm && z80asm -o probe.bin probe.asm
	$(PYTHON) -I tools/probe/mkprobe.py $(BUILD)/probe $(BUILD)/msx/ROBOCOP_V9990_PROBE.ROM
	cp msx/probe/ROBOCOP_V9990_PROBE.txt $(BUILD)/msx/

# PR3 (2026-12-02): the palette and OPL4 probe ROM for the first tester's FPGA V9990 (msx/probe3/, a 16 KiB plain ROM
# like PR2's, its loader and tools/probe/mkprobe.py reused): T1 the palette written and read back in the blank, in the
# middle of the picture and with the display off (P1 and B1 at 4 bits), T2 the play's own swap, T3 two test pictures
# on the V9990 (5 s each, forever), T4 the OPL4 (raw reads, the reference game's way, the game's own detection); one
# summary on the turbo R's own screen. openMSX's checks: tools/probe/pr3run.tcl, tools/probe/pr1render.py.
.PHONY: probe3
probe3:
	@mkdir -p $(BUILD)/probe3 $(BUILD)/msx
	cp msx/probe3/*.asm $(BUILD)/probe3/
	cd $(BUILD)/probe3 && z80asm -o probe_ram.bin p3_ram.asm && z80asm -o probe.bin probe3.asm
	$(PYTHON) -I tools/probe/mkprobe.py $(BUILD)/probe3 $(BUILD)/msx/ROBOCOP_V9990_PROBE3.ROM
	cp msx/probe3/ROBOCOP_V9990_PROBE3.txt $(BUILD)/msx/

# PR5 (2026-12-07): ROBOCOP V9990 PROBE 5, the OPL4 probe for the testers (build/archive/pr5/BRIEF_pr5.md and its addenda):
# test ROM 36's game ROM (TAG 36) built with LAB 55, every bank of the sound where test ROM 36 has it (the sound's code and
# data, the OKI's phrases, the OPL4's streams at their product places). Init jumps to msx/probe5/p5.asm (FAR33, in a free
# bank past the blobs: mkrom --farx, P5X_BANK its second) in place of the game: it calls cpu_detect, puts page 0 on RAM and
# runs the probe from there on any MSX2, MSX2+ or turbo R, a V9990 only as a second screen: the start-up timed, the music
# in three parts as the game asks for it, the phrases two ways, the balance, the silence, a summary. The hooks (LAB 55
# only) in msx/opl4/player.asm, oki.asm and okiload.asm; test ROM 36's bytes unchanged.
# PR5b (2026-12-08, build/archive/pr5b/BRIEF_pr5b.md): ROBOCOP V9990 PROBE 5B, the review's fixes (`make probe5b` the same).
# build/msx/ROBOCOP_V9990_PROBE5B.ROM and its notes.
.PHONY: probe5 probe5b
probe5 probe5b:
	$(MAKE) --no-print-directory rom LAB=55 TAG=36
	@mkdir -p $(BUILD)/msx
	cp $(BUILD)/rom/game_v9k_test36_probe5.rom $(BUILD)/msx/ROBOCOP_V9990_PROBE5B.ROM
	cp msx/probe5/ROBOCOP_V9990_PROBE5B.txt $(BUILD)/msx/
	shasum -a 256 $(BUILD)/msx/ROBOCOP_V9990_PROBE5B.ROM $(BUILD)/msx/ROBOCOP_V9990_PROBE5B.txt

# PR4 (2026-12-03): the probe ROM sent with test ROM 28 (msx/probe4/, a 16 KiB plain ROM like PR3's, its loader and
# tools/probe/mkprobe.py reused): test ROM 28's start-up (the V9990's detection and set-up, the OPL4's detection and
# wave accesses), chip or FPGA by the write-only registers read back, VRAM signatures, P#0 reads at the R800's and the
# Z80's speed, the play's palette bands counted over 10 s on a P1 picture, layer B's grid with both scroll set-ups; the
# summary on the turbo R's own screen. openMSX's checks: tools/probe/pr4run.tcl, tools/probe/pr1render.py.
.PHONY: probe4
probe4:
	@mkdir -p $(BUILD)/probe4 $(BUILD)/msx
	cp msx/probe4/*.asm $(BUILD)/probe4/
	cd $(BUILD)/probe4 && z80asm -o probe_ram.bin p4_ram.asm && z80asm -o probe.bin probe4.asm
	$(PYTHON) -I tools/probe/mkprobe.py $(BUILD)/probe4 $(BUILD)/msx/ROBOCOP_V9990_PROBE4.ROM
	cp msx/probe4/ROBOCOP_V9990_PROBE4.txt $(BUILD)/msx/

# (m2d) map 2 on the V9990: its set (tools/v9k/m2d), the ED stub, and the map 2 steps' targets
include tools/v9k/map2.mk
# (m2tb) map 2's data chain as make targets: tools/v9k/m2tb/m2chain.mk (docs/V9990_PLAN.md, M2TB)
include tools/v9k/m2tb/m2chain.mk
# (jy1, jy3) map 4's captures and data
include tools/v9k/map4.mk
# (nf1, nf3) map 3's: the factory's, which starts from map 4's
include tools/v9k/map3pic.mk
# (om3) map 5's (round 7's): from maps 3's and 4's
include tools/v9k/r7pic.mk
# (oc2b) and round 8's: v9r8
include tools/v9k/r8pic.mk
# (ot2b) and round 9's: v9r9
include tools/v9k/r9pic.mk
# (jy4) map 4's data starts from maps 1's and 2's heads: their makers, for a make -n with nothing built
$(BUILD)/v9k/game/v9h.bin: | v9game ;
$(BUILD)/v9k/game2/v9h.bin: | v9game2 ;
