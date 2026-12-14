# tools/v9k/m2tg/lane_g2.tcl (m2tg, 2026-12-14; m2pf3's tools/v9k/m2pf3/lane_m2.tcl with tools/v9k/m2tg/g2_probe.tcl armed
# when ::g2p_out is set; ::p3_list, when set, the courses: {kind prefix folder/} items, several builds in one batch): map 2's courses on one build, the ones ::p3_plan
# marks sampled by m2pf's PC sampler (no emulated time spent). Before sourcing: ::p3_pre (the build's prefix), ::p3_out
# (the runs' folder, with a trailing /), ::p3_plan (m2pf_plan by machine), ::p3_items (the kinds, in order).
set T [file dirname [file dirname [file normalize [info script]]]]
source $T/m2c/m2c_pilot.tcl
source $T/m2j3/m2j3_lab.tcl
proc m2j3_dump {name} { m2j3_put [format "D %d %s %.4f" [m2j3_n] $name [machine_info time]] }
proc cr2_m2quiets {pre o done} { m2c_kind $pre $o $done QUS quiet $::CR1_S 43 220 }
proc m2k_arm {} {}
set P $::p3_pre
set O $::p3_out
file mkdir $O ${O}prof
set ::m2j3_pre $P
set ::m2pf_dir ${O}prof
set ::m2pf_plan $::p3_plan
set ::m2pf_sw 0
source $T/m2pf/m2pf_prof.tcl
set ::p3_lab [m2pf_labels $P]
m2a_watch_on ${O}maps.txt -1
if {[info exists ::g2p_out]} { source $T/m2tg/g2_probe.tcl }
set L {}
if {[info exists ::p3_list]} { set L $::p3_list } else { foreach k $::p3_items { lappend L [list $k $P $O] } }
cr2_seq $L ${O}lane.done
