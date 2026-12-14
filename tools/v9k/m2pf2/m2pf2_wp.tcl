# tools/v9k/m2pf2/m2pf2_wp.tcl (m2pf2, 2026-12-13): QUS (the ST machine's quiet course) on one build with writes of
# 0FFh to the working slot's en_hitp/en_f1e and to the riders' first block logged with the writer's PC and the stack's
# top words, by tick. Before sourcing: ::m2pf2_pre (the build's prefix), ::m2pf2_out (the folder, trailing /),
# ::m2pf2_wa (the addresses watched), ::m2pf2_wt0 ::m2pf2_wt1 (the ticks logged).
set T /Users/rodrigogarcia/msxports-work/v9k/m2pf2/tools/v9k
source $T/m2c/m2c_pilot.tcl
source $T/m2j3/m2j3_lab.tcl
proc m2j3_dump {name} { m2j3_put [format "D %d %s %.4f" [m2j3_n] $name [machine_info time]] }
proc cr2_m2quiets {pre o done} { m2c_kind $pre $o $done QUS quiet $::CR1_S 43 220 }
proc m2k_arm {} {}
set P $::m2pf2_pre
set O $::m2pf2_out
file mkdir $O
set ::m2j3_pre $P
set ::m2pf2_wf [open ${O}wp.txt w]
proc m2pf2_wpw {} {
    set n [m2j3_n]
    if {$n < $::m2pf2_wt0 || $n > $::m2pf2_wt1} return
    set sp [reg SP]
    set s {}
    for {set i 0} {$i < 8} {incr i} {
        lappend s [format %04X [expr {[peek [expr {$sp + 2*$i}]] + 256*[peek [expr {$sp + 2*$i + 1}]]}]]
    }
    puts $::m2pf2_wf [format "W %d %04X %02X PC %04X IX %04X %s" $n $::wp_last_address $::wp_last_value [reg PC] [reg IX] $s]
    flush $::m2pf2_wf
}
# (the course's machine is made by the run: the watchpoints set at its arm, as m2c's own hooks)
if {[info procs m2pf2_arm0] eq ""} { rename k4f_arm m2pf2_arm0 }
proc k4f_arm {} {
    m2pf2_arm0
    foreach a $::m2pf2_wa { debug set_watchpoint write_mem $a {} m2pf2_wpw }
}
m2a_watch_on ${O}maps.txt -1
cr2_seq [list [list m2quiets $P $O]] ${O}lane.done
