# tools/v9k/nft57/chain57.tcl (nft57, 2026-12-19): rounds 2, 3, 4 and 5 in one run on the ROM as sent, by real keys: tools/v9k/jyt55/chain55.tcl
# (round 2 to its real end, the shooting bonus round, round 4) and then round 5, the narcotics factory, by tools/v9k/nf2/r5pilot.tcl's course
# ::c57_mode (clear), its crane, STAGE CLEAR, the texts, (r6: from test ROM 64 on) round 6, the shooting range again by the same bot, the name entry and
# the front. So every way from a round into the next is the player's own.
# Before sourcing: clear54.tcl's ::c54_n, ::c54_o, ::c54_m; optionally ::c57_mode, ::c55_mode, ::c54_tail (640 s from round 2's clear), ::c54_dt (2).
# Writes what chain55.tcl writes, and OUT/BON/r5_log.txt (r5pilot.tcl's).
foreach {v d} {c57_mode clear c54_tail 640 c54_dt 2.0} { if {![info exists ::$v]} { set ::$v $d } }
proc c57_r5 {} {
    set ::r5_mode $::c57_mode
    foreach {v d} {r5_fill 1 r5_after 1 r5_objs 1 r5_dt {} r5_lives {} r5_pics {} r5_then 0} { set ::$v $d }
    source $::C54/nf2/r5pilot.tcl
    proc r5_stop {} {           ;# (the run goes on to the front: its end is clear54.tcl's own)
        if {![info exists ::r5_f]} return
        close $::r5_f
        unset ::r5_f
    }
}
set c57_f [open [file join [file dirname [file dirname [file normalize [info script]]]] jyt55 chain55.tcl]]
set c57_t [read $c57_f]
close $c57_f
# (clear54.tcl's own cap, 460 s of the machine's time, would come in the middle of round 5: 800 here)
set ::c57_cap [list { 41 460 } { 41 800 } { 43 460 } { 43 800 }]
foreach {c57_a c57_b} [list {[list $c55_a "$c55_a; c55_r4"]} {[concat [list $c55_a "$c55_a; c55_r4; c57_r5"] $::c57_cap]} {[info script]} \
        [list [file join [file dirname [file dirname [file normalize [info script]]]] jyt55 chain55.tcl]]] {
    if {[string first $c57_a $c57_t] < 0} { error "chain57: chain55.tcl's $c57_a not found" }
    set c57_t [string map [list $c57_a $c57_b] $c57_t]
}
uplevel #0 $c57_t
