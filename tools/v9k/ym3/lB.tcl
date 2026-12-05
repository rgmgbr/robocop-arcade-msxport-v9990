# YM3 lane b: tools/v9k/tm3o/ga.tcl's form (YM2's la2.tcl): test ROM 35's idle run and its game to the name entry
catch {foreach {n i} [debug breakpoint list] { debug breakpoint remove $n }}
catch {ti_cancel {*tc_* *rg_* *PACE*}}
# TM3O (TM3M's, its paths) lane a: tools/v9k/tm3i/ti.tcl + tools/v9k/tm3k/play.tcl; test ROM 30 (fresh30's build, 989b84cc) against the candidate
set ::env(SP) /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad
set W /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/ym3_work
set K /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/v9k/tm3c
set OUT G
set LANE b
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
# (TM3M) the forced game over at a logic tick, not at a time: play.tcl's tc_over (lives 1, energy 0 every 0.5 s from
# PLAY + 12.5 s) waits for the game's own death check, which a build's play may not reach (test ROM 30's runs: no death
# in 77 s). Here at the tk_go of tick FO_N (counted from the game's start, as tm2c.tcl's tc_nt), the same tick in both
# builds: lives 1, energy 0 and the death as msx/shots.asm r_jumpcheck's rj0 starts it (r_f236 bit 6, r_next 6).
set ::FO_N 360
proc tc_over {} {}
proc fo_tick {} {
    if {$::tc_s != 3 || $::tc_nt < $::FO_N || [info exists ::fo_done]} return
    set ::fo_done 1; set ::tc_s 4; set ::tc_off 0; set ::tc_abs 0
    poke $::L(lives) 1; poke $::L(r_energy) 0
    poke $::L(r_f236) [expr {[peek $::L(r_f236)] | 0x40}]; poke $::L(r_next) 6
    tc_log [format "OVER %.6f tick %d pc %04X" [machine_info time] $::tc_nt [reg pc]]
}
if {[info procs tc_go_fo] eq ""} { rename tc_go tc_go_fo }
proc tc_go {} { tc_go_fo; unset -nocomplain ::fo_done; debug set_bp $::L(tk_go) {} fo_tick }
tc_init $W/$OUT
set N /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/ym3_work/rom35g/game_v9k_test35
set MM Panasonic_FS-A1GT+gfx9000+moonsound
# the idle run first (110 s from a fresh power-on, no key), then a game to GAME OVER and the name entry (emeas)
set ::tc_q [list [list I35 $N.rom $N $MM 41 idle] [list X35 $N.rom $N $MM 41 emeas]]
uplevel #0 {tc_next}
