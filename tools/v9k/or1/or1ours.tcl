# OR1: test ROM 35 (c267b8c2, build/rom/game_v9k_test35.rom) in tools/v9k/ym4/h4.tcl's run (FS-A1GT + gfx9000 +
# moonsound, power-on, START at 15 s, the story, the street's walk to R + 62 s, the mix recorded) with or1io.tcl's log.
source /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/v9k/m1c/tools/openmsx_game.tcl
set ::h4_rom /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/v9k/m1c/build/rom/game_v9k_test35.rom
set ::h4_dir /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/or1_work/ours
set ::h4_q {{ours Panasonic_FS-A1GT+gfx9000+moonsound}}
set ::h4_lab {0x509B 0x0243 0xF2D2 0xF242}
source /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/v9k/m1c/tools/v9k/ym4/h4.tcl
source /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/v9k/m1c/tools/v9k/or1/or1io.tcl
catch {rename or1_h4go {}}; catch {rename or1_h4stop {}}
rename h4_go or1_h4go
proc h4_go {} { or1_h4go; or1_arm $::h4_dir $::h4_tag }
rename h4_stop or1_h4stop
proc h4_stop {} { or1_disarm; or1_h4stop }
file mkdir $::h4_dir
h4_start
