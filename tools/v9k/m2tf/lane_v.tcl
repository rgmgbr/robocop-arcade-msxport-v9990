# tools/v9k/m2tf/lane_v.tcl (m2tf, 2026-12-14): map 2's courses on one build with tf_vram.tcl's samples (item 1) and
# tf_cov.tcl's run counts. Before sourcing: ::tf_pre (the build's prefix), ::tf_out (the runs' folder, a trailing /),
# ::tf_items (the kinds, in order: m2clear m2clears m2quiet m2quiets), ::tf_cp (tf_cov's sites).
if {[info exists ::tf_lv_on]} return
set ::tf_lv_on 1
set T [file dirname [file dirname [file normalize [info script]]]]
source $T/m2c/m2c_pilot.tcl
source $T/m2tf/tf_vram.tcl
source $T/m2tf/tf_cov.tcl
proc cr2_m2quiets {pre o done} { m2c_kind $pre $o $done QUS quiet $::CR1_S 43 220 }
file mkdir $::tf_out
m2a_watch_on ${::tf_out}maps.txt -1
tf_cov_on ${::tf_out}cov.txt
set L {}
foreach k $::tf_items { lappend L [list $k $::tf_pre $::tf_out] }
cr2_seq $L ${::tf_out}lane.done
