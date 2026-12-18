# tools/v9k/bnt54/clear54.tcl (bnt54, 2026-12-18): round 2 played to its real end (the van's fight, its eight men; no F5) and on
# into the shooting bonus round, its results, its rating, the name entry and the front, on the ROM as sent, in one run.
# bn2's runs by play ended the maps early (F5 or its poke); this is the player's own way in.
# - Round 2: D4's start (the 2 key) and tools/v9k/m2c/m2c_pilot.tcl's clear pilot, as tools/v9k/m2v46/m2v46_lane2.tcl's CLRD (the
#   energy kept at its most until the round ends). At fl_go with st_map 2 the pilot and its energy stop.
# - The bonus round: tools/v9k/bnt54/play54.tcl's bot (real keys), with tools/v9k/bn2/bn2.tcl's log (OUT/BON/bn_log.txt) and a picture as shown
#   every ::c54_dt seconds (OUT/BON/sNNN.NNN.*, for tools/v9k/bn2/shot.py); then no key to the end.
# Before sourcing: ::c54_n (the lane's build prefix, made by tools/v9k/m2t45/mkp45.sh), ::c54_o (the runs' folder, a trailing /), ::c54_m
# (G: FS-A1GT, seed 41; S: FS-A1ST, seed 43; both with the gfx9000 and the MoonSound); optionally ::c54_tail (seconds from 12 s after
# FL_CLEAR to the end, 130), ::c54_dt (1). The done file: ${::c54_o}c54.done.
foreach {v d} {c54_m G c54_tail 130 c54_dt 1.0} { if {![info exists ::$v]} { set ::$v $d } }
set ::C54 [file dirname [file dirname [file normalize [info script]]]]
set ::v46_n $::c54_n
set ::v46_o $::c54_o
set ::v46_list {}
source $::C54/m2v46/m2v46_lane.tcl
set ::v46_o2 $::c54_o
set ::v46_list2 {}
source $::C54/m2v46/m2v46_lane2.tcl
# bn2.tcl's procedures without its start; its pictures through the dump procedure the harness keeps (v46_now0)
proc c54_read {f} { set h [open $f]; set t [read $h]; close $h; return $t }
set t [c54_read $::C54/bn2/bn2.tcl]
set k [string first "foreach \{n i\} \[debug breakpoint list\]" $t]
if {$k < 0} { error "clear54: bn2.tcl's start not found" }
uplevel #0 [string map [list "source \$::BN_K/tools/openmsx_game.tcl" "" "source \[file join \$::BN_DIR bnshot.tcl\]" "" \
    "source \[file join \$::BN_DIR bnqueue.tcl\]" "" "\[info script\]" $::C54/bn2/bn2.tcl] [string range $t 0 [expr {$k - 1}]]]
uplevel #0 [string map {rg_dump9_now v46_now0} [c54_read $::C54/bn2/bnshot.tcl]]
# m2v46's own dumps off, its marks kept
proc v46_ser {args} {}
proc v46_fr {args} {}
proc v46_d {args} {}
proc v46_per {args} {}
set ::c54_on 0
proc v46_ev {n} {
    v46_mark $n
    if {$n eq "fl_go" && [peek 0xE2DA] == 2 && !$::c54_on} { set ::c54_on 1; c54_arm }
}
proc c54_arm {} {
    m2c_fin
    rg_press -
    set ::bn_n $::c54_n
    set ::bn_o ${::c54_o}BON
    file mkdir $::bn_o
    foreach f [glob -nocomplain -directory $::bn_o *] { file delete $f }
    bn_labels 9
    bn_labels 34
    foreach {far l c} {
        34 fb_go {bn_log "fb_go: map 2's end [bn_state]"}   34 fl_rs {bn_log "fl_rs"}
        34 fb_end {bn_log "fb_end [bn_state]"}              34 m2_rec {bn_log "m2_rec map [peek $::rg_label(st_map)]"}
        9 x_bonus {bn_log "x_bonus"}                        9 b9_type {set ::bn_ch 0; bn_log "b9_type"}
        9 rt_cell {bn_char}                                 9 b9lr4 {bn_log "loaded"}
        9 b9_doff {bn_log "display off"}                    9 b9_don {bn_log "display on"}
        9 bn_init {bn_log "bn_init"}                        9 bn_over {bn_log "bn_over [bn_state]"}
        9 bn_next {bn_log "bn_next [bn_state]"}             9 bn_step {bn_sub}
    } { bn_bp $far $l $c }
    debug set_bp $::rg_label(restart) {} {bn_log "restart"}
    bn_log [format "fl_go: round 2 cleared by play, tick %d" $::m2c_nt]
    bn_tick
    source $::C54/bnt54/play54.tcl
    for {set i 0} {$i * $::c54_dt < $::c54_tail} {incr i} { after time [expr {$i * $::c54_dt + 0.01}] c54_shot }
}
proc c54_shot {} { bn_shot [file join $::bn_o [format s%07.3f [machine_info time]]] bn_state }
proc m2c_endf {} {
    if {$::v46_xt < 1} { incr ::v46_xt; after time $::c54_tail m2c_endf; return }
    unset -nocomplain ::m2c_fend
    v9r_end
}
proc cr2_c54 {pre o done} {
    v46_go $o C54
    foreach {v d} {v46_red 0 v46_xt 0 m2r_d4 0 m2r_q 0 m2r_go 0} { set ::$v $d }
    if {$::c54_m eq "G"} { m2c_kind $pre $o $done C54 clear $::CR1_G 41 460 } else { m2c_kind $pre $o $done C54 clear $::CR1_S 43 460 }
}
cr2_seq [list [list c54 $::c54_n $::c54_o]] ${::c54_o}c54.done
