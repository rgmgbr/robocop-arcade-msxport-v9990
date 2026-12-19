# tools/v9k/jyt55/chain55.tcl (jyt55, 2026-12-18): rounds 2, 3 and 4 in one run on the ROM as sent, by real keys: round 2 played to
# its real end (tools/v9k/bnt54/clear54.tcl: the 2 key, the clear pilot, no F5), the shooting bonus round by play54.tcl's bot, then
# round 4, the junk yard, by tools/v9k/jy5/r4crowd.tcl's course ::c55_mode (clear), its boss, the arrest, the texts, the name entry and the
# front. So every way from a round into the next is the player's own.
# Before sourcing: clear54.tcl's ::c54_n, ::c54_o, ::c54_m; optionally ::c55_mode, ::c54_tail (340 s from round 2's clear), ::c54_dt (2).
# Writes what clear54.tcl writes, and OUT/BON/r4_log.txt (r4pilot.tcl's).
foreach {v d} {c55_mode clear c54_tail 340 c54_dt 2.0} { if {![info exists ::$v]} { set ::$v $d } }
proc c55_r4 {} {
    set ::r4_mode $::c55_mode
    foreach {v d} {r4_fill 1 r4_after 1 r4_objs 1 r4_dt {} r4_lives {}} { set ::$v $d }
    source $::C54/jy5/r4crowd.tcl   ;# (jy2's pilot jumped at the wall behind the lift for ever when he had passed it on the street)
    proc r4_stop {} {           ;# (the run goes on to the front: its end is clear54.tcl's own)
        if {![info exists ::r4_f]} return
        close $::r4_f
        unset ::r4_f
    }
}
set c55_f [open [file join [file dirname [file dirname [file normalize [info script]]]] bnt54 clear54.tcl]]
set c55_t [read $c55_f]
close $c55_f
set c55_a "source \$::C54/bnt54/play54.tcl"
if {[string first $c55_a $c55_t] < 0} { error "chain55: clear54.tcl's bot not found" }
uplevel #0 [string map [list $c55_a "$c55_a; c55_r4"] $c55_t]
