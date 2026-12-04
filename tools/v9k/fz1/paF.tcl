# FZ1 lane b: the attract from power-on (TM3O's pa.tcl, SR1's paS33.tcl): test ROM 33 (A33) against FZ1's build (A34)
# to 50.6 s: BEST PLAYERS, PRIME DIRECTIVES, the film, the title, the logo and its static, COMMAND.COM and the second
# bp_screen), test ROM 30 (fresh30's build, 989b84cc) against the candidate (SP/tm3o_work/b31).
set ::env(SP) /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad
set W /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/fz1_work
set K $::env(SP)/v9k/tm3c
set OUT PF
source $K/tools/v9k/tm3i/ti.tcl
proc tc_end_hook {} {}
set ::q_file $W/qa.txt
proc q_log {} { set f [open $::q_file a]; puts $f "next [clock seconds] [llength $::tc_q]"; close $f }
if {1} {
    set b [info body tc_next]
    set old {foreach id [after info] { if {[regexp {^(tc_|rg_)} [lindex [after info $id] 0]]} { after cancel $id } }}
    set b [string map [list $old {ti_cancel {*tc_* *rg_* *PACE*}}] $b]
    proc tc_next {} "q_log\n$b"
}
if {[info procs tc_go_pa] eq ""} { rename tc_go tc_go_pa }
proc tc_go {} { tc_go_pa; ti_cancel {*tc_start* *tc_end*}; after time 51.0 tc_end }
proc tc_fvbl {} [string map {28.80 50.60} [info body tc_fvbl]]
set OUT PF
tc_init $W/$OUT
set T30 $::env(SP)/fresh30/build/rom/game_v9k_test30
set T31 $W/b31/game_v9k_test31
set MM Panasonic_FS-A1GT+gfx9000+moonsound

set ::tc_q [list [list A33 /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/v9k/sr1_fresh/build/rom/game_v9k_test33.rom /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/v9k/sr1_fresh/build/rom/game_v9k_test33 $MM 41 gameA] [list A34 /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/fz1_work/n33/game_v9k_test33.rom /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/fz1_work/n33/game_v9k_test33 $MM 41 gameA]]
uplevel #0 {tc_next}
