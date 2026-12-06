# OR1: the OPL4 reference ROM (git-ignored reference/opl4-reference-rom) logged by or1io.tcl from a fresh power-on of
# FS-A1GT + gfx9000 + moonsound, its mapper ASCII16X (the ROM's own header names it; openMSX 22 has it), to 150 s.
# Keys, blind (the V9990's picture is not looked at): RETURN and SPACE taps from 20 s (the menus), then from 36 s every
# 6 s DOWN held 1 s, SPACE held 0.8 s and RETURN (a plunger), and every 0.7 s two groups of flipper candidates
# (SHIFT CTRL GRAPH Z LEFT; / . , RIGHT X). The mix recorded (or1_rec).
source /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/v9k/m1c/tools/openmsx_game.tcl
source /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/v9k/m1c/tools/v9k/or1/or1io.tcl
set ::or1_keys {}
foreach t {20 23 26 29 32} { lappend ::or1_keys [list $t 7 0x80 0.2] }
foreach t {21.5 24.5 27.5 30.5 33.5} { lappend ::or1_keys [list $t 8 0x01 0.2] }
for {set t 36.0} {$t < 148} {set t [expr {$t + 6.0}]} {
    lappend ::or1_keys [list $t 8 0x40 1.0] [list [expr {$t + 1.5}] 8 0x01 0.8] [list [expr {$t + 2.5}] 7 0x80 0.2]
}
for {set t 38.0} {$t < 148} {set t [expr {$t + 0.7}]} {
    lappend ::or1_keys [list $t 6 0x07 0.15] [list $t 5 0x80 0.15] [list $t 8 0x10 0.15]
    lappend ::or1_keys [list [expr {$t + 0.35}] 2 0x1C 0.15] [list [expr {$t + 0.35}] 8 0x80 0.15] [list [expr {$t + 0.35}] 5 0x20 0.15]
}
set ::or1_rec 1
or1_ref {/Users/rodrigogarcia/Library/Mobile Documents/com~apple~CloudDocs/Projects/VSCode Projects/msxports/robocop-arcade-v9990/reference/opl4-reference-rom/opl4ref.rom} ASCII16X /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/or1_work/ref ref 130.0
