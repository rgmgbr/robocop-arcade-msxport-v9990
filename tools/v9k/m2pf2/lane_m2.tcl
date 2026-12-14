# tools/v9k/m2pf2/lane_m2.tcl (m2pf2, 2026-12-13): map 2's courses on one build, the first two sampled by m2pf's PC
# sampler (no emulated time spent). Before sourcing: set ::m2pf2_pre (the build's prefix), ::m2pf2_out (the runs' folder,
# with a trailing /), ::m2pf2_plan (m2pf_plan by machine), ::m2pf2_items (the kinds, in order).
if {[info exists ::m2pf2_l2_on]} return
set ::m2pf2_l2_on 1
set T /Users/rodrigogarcia/msxports-work/v9k/m2pf2/tools/v9k
source $T/m2c/m2c_pilot.tcl
source $T/m2j3/m2j3_lab.tcl
proc m2j3_dump {name} { m2j3_put [format "D %d %s %.4f" [m2j3_n] $name [machine_info time]] }
proc cr2_m2quiets {pre o done} { m2c_kind $pre $o $done QUS quiet $::CR1_S 43 220 }
proc m2k_arm {} {}
set P $::m2pf2_pre
set O $::m2pf2_out
file mkdir $O ${O}prof
set ::m2j3_pre $P
set ::m2pf_dir ${O}prof
set ::m2pf_plan $::m2pf2_plan
set ::m2pf_sw 0
source $T/m2pf/m2pf_prof.tcl
set ::m2pf2_lab [m2pf_labels $P]
m2a_watch_on ${O}maps.txt -1
set L {}
foreach k $::m2pf2_items { lappend L [list $k $P $O] }
cr2_seq $L ${O}lane.done
