# tools/v9k/r6.mk: round 6, the second shooting range (step r6, 2026-12-22). Read beside the Makefile:
#
#     make -f Makefile -f tools/v9k/r6.mk r6cap R6OUT=<folder>
#
# r6cap: MAME's range with the maximum of energy at 60 from the start and every target hit (tools/v9k/r6/max80.lua): the maximum
# goes to 80, POWER's bar to ten cells. <folder>/bonus.txt has a line a frame, <folder>/snap the pictures.
R6OUT ?= $(BUILD)/mame/bonus80
.PHONY: r6cap
r6cap:
	@rm -rf "$(R6OUT)" && mkdir -p "$(R6OUT)"
	cd "$(R6OUT)" && $(MAMEENV) MAMEBONUS_BOT=0 R6LUA="$(CURDIR)/tools/mamebonus.lua" $(MAME) $(MAMEHEADLESS) \
		-rompath "$(CURDIR)/arcade" -nothrottle -seconds_to_run 100 \
		-autoboot_script "$(CURDIR)/tools/v9k/r6/max80.lua" robocop
