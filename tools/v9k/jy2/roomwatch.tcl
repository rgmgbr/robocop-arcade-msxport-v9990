# tools/v9k/jy2/roomwatch.tcl (jy2, 2026-12-18): tools/v9k/m2a/m2a_watch.tcl's watch of the mapper with more banks flagged:
# the rooms that jy2 opened (a poison build fills them with the marker, tools/mkrom.py NAME=~N) and bank 3 (RoboCop's V9958
# blob, cut to its head: each place that maps it is listed, for tools/stublint.py's DEAD list to be checked against).
#   source tools/v9k/jy2/roomwatch.tcl          (it sources m2a_watch.tcl unless that is there already)
#   set ::rw_rooms {{4 14} {155 164}}           the rooms' first and last banks (the builder prints them)
#   m2a_watch_on OUTFILE 255                    then any run; OUTFILE as m2a_watch.tcl's, with "room maps N" a course
if {[info procs m2a_watch_on] eq ""} {
    source [file join [file dirname [file normalize [info script]]] .. m2a m2a_watch.tcl]
}
if {![info exists ::rw_rooms]} { set ::rw_rooms {{4 14} {155 164}} }
proc rw_in {v} {
    foreach r $::rw_rooms { if {$v >= [lindex $r 0] && $v <= [lindex $r 1]} { return 1 } }
    return 0
}
proc m2a_hit {} {
    set a $::wp_last_address
    set v [expr {$::wp_last_value & 0xFF}]
    set pg [expr {$a >> 14}]
    if {(([debug read ioports 0xA8] >> (2 * $pg)) & 3) != 1} { incr ::m2a_other; return }
    set seg [expr {$a >> 13}]
    set ::m2a_cur($seg) $v
    incr ::m2a_w
    set k [format %04X [expr {$seg << 13}]],$v
    if {[info exists ::m2a_c($k)]} { incr ::m2a_c($k) } else { set ::m2a_c($k) 1 }
    if {$v == 1 || $v == 3 || ($::m2a_poison > 1 && $v >= $::m2a_poison) || [rw_in $v]} {
        set pc [reg PC]
        set ps [expr {$pc >> 13}]
        set in ram
        if {$ps >= 2 && $ps <= 5} { set in [expr {[info exists ::m2a_cur($ps)] ? $::m2a_cur($ps) : "?"}] }
        set s "$v [format %04X [expr {$seg << 13}]] [format %04X $pc] $in [format %04X [peek16 [reg SP]]]"
        if {[info exists ::m2a_s($s)]} { incr ::m2a_s($s) } else { set ::m2a_s($s) 1 }
    }
}
if {[info procs rw_block0] eq ""} { rename m2a_block rw_block0 }
proc m2a_block {} {
    set t [rw_block0]
    if {$t eq ""} { return "" }
    set n 0
    foreach k [array names ::m2a_c] { if {[rw_in [lindex [split $k ,] 1]]} { incr n $::m2a_c($k) } }
    return "$t  room maps $n ($::rw_rooms)\n"
}
