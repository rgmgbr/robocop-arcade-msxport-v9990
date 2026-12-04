# TM3P lane b (TM3O's rs.tcl): test ROM 30's reset run after a gameA run in a fresh session (TM3L's fa2.tcl order)
set ::env(SP) /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad
set W /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/tm3p_work
set K /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/v9k/tm3c
set OUT R
set LANE r
source $K/tools/v9k/tm3i/ti.tcl
source $K/tools/v9k/tm3k/play.tcl
proc tc_end_hook {} {}
set ::q_file $W/q$LANE.txt
proc q_log {} { set f [open $::q_file a]; puts $f "next [clock seconds] [llength $::tc_q]"; close $f }
if {1} {
    set b [info body tc_next]
    set old {foreach id [after info] { if {[regexp {^(tc_|rg_)} [lindex [after info $id] 0]]} { after cancel $id } }}
    set ::q_mapped [string first $old $b]
    set b [string map [list $old {ti_cancel {*tc_* *rg_* *PACE*}}] $b]
    proc tc_next {} "q_log\n$b"
    set ::tc_next_q 1
}
tc_init $W/$OUT
set T30 $::env(SP)/fresh30/build/rom/game_v9k_test30
set T31 /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/tm3o_work/b31/game_v9k_test31
set MM Panasonic_FS-A1GT+gfx9000+moonsound
set ::tc_q [list [list A30 $T30.rom $T30 $MM 41 gameA] [list R30 $T30.rom $T30 $MM 41 reset]]
tc_next
