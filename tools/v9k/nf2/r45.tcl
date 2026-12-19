# tools/v9k/nf2/r45.tcl (nf2, 2026-12-19): round 4 played to its clear and round 5 after it, in one run: the way in by play. A ::bn_hook of
# tools/v9k/bn2/bn2.tcl (a D4 build's 4 key, or a whole game before it). It runs two pilots on the same machine: tools/v9k/jy2/r4pilot.tcl
# (::r4_mode, its log OUT/r4_log.txt) and tools/v9k/nf2/r5pilot.tcl (::r5_mode, OUT/r5_log.txt: its "B" line is what round 5 starts with);
# the run ends by round 5's. Set before it, besides theirs: ::r45_tail, seconds after round 4's clear that a frame is taken at.
# OUT/r45.txt: "4 ..." what he had at round 4's clear; "5 ..." at round 5's first tick: score, lives, energy, its maximum, the weapon, its shots,
# the map's and the round's numbers.
if {![info exists ::r45_tail]} { set ::r45_tail {} }
set ::R45_DIR [file dirname [file normalize [info script]]]
source [file join $::R45_DIR .. jy2 r4pilot.tcl]
source [file join $::R45_DIR r5pilot.tcl]
proc r45_put {k} {
    set f [open [file join $::bn_o r45.txt] a]
    puts $f [format "%s t %.3f score %02x%02x%02x%02x lives %d energy %d emax %d weapon %d ammo %x map %d round %d" $k [machine_info time] \
        [r5_b score] [r5_b score 1] [r5_b score 2] [r5_b score 3] [r5_b lives] [r5_b r_energy] [r5_b r_emax] [r5_b wp_cur] [r5_b wp_ammo] \
        [r5_b st_map] [r5_b st_round]]
    close $f
}
proc r4_fin {} {
    r4_put "Q $::r4_n end t [format %.3f [machine_info time]]"
    close $::r4_f
    unset ::r4_f
    r45_put 4
    foreach t $::r45_tail { after time $t [list bn_shot [file join $::bn_o [format e%06.2f $t]] bn_state] }
}
proc r45_tick {} { if {$::r5_on && !$::r45_on} { set ::r45_on 1; r45_put 5 } }
set ::r45_on 0
debug set_bp $::rg_label(tk_go) {} r45_tick
