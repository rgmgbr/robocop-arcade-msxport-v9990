# tools/v9k/m2v46/m2v46_lane2.tcl (m2v46, 2026-12-14): map 2 to its end on test ROM 46 from D4's start, in the session of
# m2v46_lane.tcl (sourced first: its dumps at map 2's flow events). tools/v9k/m2c/m2c_pilot.tcl's clear course (the pilot
# that plays map 2 as tools/mamewalk_map2.lua plays it on MAME: the street, the van's fight, the passengers; the energy
# kept), started as a player of a test ROM starts round 2: the 2 key held at x_game_init's entry for 1 s (fl_d4s, so
# fl_hook installs map 2's own flow code), not m2a's lab start (st_carry+5 written there, which skips fl_hook: m2hs).
# m2c's end 12 s after FL_CLEAR is put back by 80 s, so that the closing, the bonus text, the name entry and the title
# are seen. Kinds: v46clrd (FS-A1GT + gfx9000 + MoonSound, seed 41) and v46clrds (FS-A1ST + gfx9000 + MoonSound, seed 43),
# 420 s; v46red, v46reds (below). Before sourcing: ::v46_n, ::v46_o2 (the runs' folder, a trailing /), ::v46_list2.
set C2 [file dirname [file dirname [file normalize [info script]]]]
source $C2/m2c/m2c_pilot.tcl
source $C2/m2v46/m2v46_rewrap.tcl
proc m2a_lab2_hit {} {
    debug remove_bp $::m2a_lab2bp
    unset ::m2a_lab2pre
    set ::m2a_lab2t [machine_info time]
    keymatrixdown 0 0x04
    after time 1 {keymatrixup 0 0x04}
    set f [open $::m2a_lab2out a]
    puts $f "D4: the 2 key held at x_game_init's entry at [format %.4f $::m2a_lab2t] s for 1 s (no st_carry write)"
    close $f
    after time 5.0 m2a_lab2_cam
}
if {[info procs v46_endf0] eq ""} { rename m2c_endf v46_endf0 }
proc m2c_endf {} {
    if {$::v46_xt < 1} { incr ::v46_xt; after time 80 m2c_endf; return }
    v46_endf0
}
# (the red frame) RED, REDS: m2r's M2GO course (by play, the keys muted from fl_go: the texts typed whole) to 150 s with 14
# frames in a row from fl_go + 3.9 s, across the bonus text's end and the display's off (FS-A1GT, FS-A1ST + MoonSound)
set ::v46_red 0
if {[info procs v46_ev1] eq ""} {
    rename v46_ev v46_ev1
    proc v46_ev {n} {
        v46_ev1 $n
        if {$n eq "fl_go" && $::v46_red && [peek 0xE2DA] != 2 && ![info exists ::v46_e(red)]} { set ::v46_e(red) 1; after time 3.9 {v46_fr red 14} }
    }
}
proc cr2_v46red {pre o done} { v46_go $o RED; set ::v46_red 1; set ::m2r_d4 0; set ::m2r_q 1; set ::m2r_go 1; cr5_kr1 $pre $o $done RED $::CR1_G 41 150 0 1 }
proc cr2_v46reds {pre o done} { v46_go $o REDS; set ::v46_red 1; set ::m2r_d4 0; set ::m2r_q 1; set ::m2r_go 1; cr5_kr1 $pre $o $done REDS $::CR1_S 41 150 0 1 }
proc cr2_v46clrd {pre o done} { v46_go $o CLRD; set ::v46_red 0; set ::v46_xt 0; set ::m2r_d4 0; set ::m2r_q 0; set ::m2r_go 0; m2c_kind $pre $o $done CLRD clear $::CR1_G 41 420 }
proc cr2_v46clrds {pre o done} { v46_go $o CLRDS; set ::v46_red 0; set ::v46_xt 0; set ::m2r_d4 0; set ::m2r_q 0; set ::m2r_go 0; m2c_kind $pre $o $done CLRDS clear $::CR1_S 43 420 }
file mkdir $::v46_o2
m2a_watch_on ${::v46_o2}maps.txt -1
m2r_cov_on ${::v46_o2}cov.txt
cr2_seq $::v46_list2 ${::v46_o2}lane.done
