# tools/v9k/jy5/r4pics.tcl (jy5, 2026-12-18): what the V9990 was given and what map 4's crowd gate did, in round 4's log. Sourced after
# r4crowd.tcl (or r4sync.tcl) by a run's hook; more lines in OUT/r4_log.txt:
#   "J n most line over nsat"   a picture: the most sprites a line has (LINECNT as the picture leaves it), that line, the lines over 16
#   "JW n hex"                  one with a line over 16: its sprite table (SATBUF, nsat entries)
#   "W n q rec most y late"     the gate refuses queue q's head for the first time: the most sprites counted on one of its lines, the
#                               world line, 1: what grows left out
#   "w n q rec waited x"        it comes after so many refusals: where it is put (65535: its record's place)
#   "WC n mean most"            the gate's decisions of the last 60 ticks: their microseconds (from g4_go to its end)
set ::rp_npic 0x3902
set ::rp_nsat 0x3915
set ::rp_held ""
set ::rp_t0 0
set ::rp_us {}
proc rp_pic {} {
    if {![r5_in]} return
    binary scan [debug read_block memory 0x3D00 212] cu* c
    set m 0; set l 0; set o 0; set i 0
    foreach v $c { if {$v > $m} { set m $v; set l $i }; if {$v > 16} { incr o }; incr i }
    set n [peek $::rp_nsat]
    r4_put "J $::r4_n $m $l $o $n"
    if {$o} { binary scan [debug read_block memory 0x3400 [expr {4 * $n}]] H* h; r4_put "JW $::r4_n $h" }
}
proc rp_head {q} {
    set a [expr {$::rg_label(sp_q) + $q * $::rg_label(SPQ_LEN)}]
    return [expr {[peek [expr {$a + 2 + [peek [expr {$a + 1}]]}]] & 127}]
}
proc rp_no {} {
    if {![r5_in]} return
    set q [peek $::bl36(g_q)]
    set r [rp_head $q]
    if {$r in $::rp_held} return
    lappend ::rp_held $r
    set n [peek $::bl36(g_n)]
    binary scan [debug read_block memory 0x2F80 $n] cu* c
    set m 0; set l 0; set i 0
    foreach v $c { if {$v > $m} { set m $v; set l $i }; incr i }
    r4_put "W $::r4_n $q $r $m [expr {[r4_w $::bl36(g4_w0)] + $l}] [peek $::bl36(g4_late)]"
}
proc rp_yes {} {
    if {![r5_in]} return
    set q [peek $::bl36(g_q)]
    set d [reg de]
    set x [r4_wl G4_X]
    set r [rp_head $q]
    set i [lsearch -exact $::rp_held $r]
    if {$i >= 0} { set ::rp_held [lreplace $::rp_held $i $i] }
    if {$d || $x != 65535} { r4_put "w $::r4_n $q $r $d $x" }
}
proc rp_us1 {} {
    lappend ::rp_us [expr {1e6 * ([machine_info time] - $::rp_t0)}]
    if {[llength $::rp_us] >= 60} {
        set s 0; set m 0
        foreach v $::rp_us { set s [expr {$s + $v}]; if {$v > $m} { set m $v } }
        r4_put "WC $::r4_n [format %.0f [expr {$s / [llength $::rp_us]}]] [format %.0f $m]"
        set ::rp_us {}
    }
}
bn_labels 36
debug set_watchpoint write_mem $::rp_npic {} {rp_pic}
bn_bp 36 g4_no {rp_no}
bn_bp 36 g4y9 {rp_yes}
bn_bp 36 g4_go {set ::rp_t0 [machine_info time]}
bn_bp 36 g4_end {rp_us1}
