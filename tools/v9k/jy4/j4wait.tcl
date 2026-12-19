# tools/v9k/jy4/j4wait.tcl (jy4, 2026-12-18): who waits at map 4's crowd gate (msx/v9k/v9gate4.asm), tick by tick. Part of a ::bn_hook,
# after tools/v9k/jy5/r4crowd.tcl; a line more in OUT/r4_log.txt for each tick in which somebody waits, for tools/v9k/jy4/j4seen.py:
#   "JQ n most no0 no1 q0 q1 apart"   the sprites on the fullest line of the last picture (LINECNT, msx/v9k/v9ram.inc); how many times the
#                                    gate has refused the street queue's head and the one's up high; the records that wait in each
#                                    of the two, the head first, and those apart (with commas; -: nobody)
# Read from the RAM, not from the gate's answers: a man nobody asks for is seen here too.
proc j4w_recs {q} {
    set a [expr {$::rg_label(sp_q) + $q * $::rg_label(SPQ_LEN)}]
    set n [peek $a]
    set h [peek [expr {$a + 1}]]
    set l {}
    for {set i 0} {$i < $n} {incr i} { lappend l [expr {[peek [expr {$a + 2 + ($h + $i) % $::rg_label(SP_WAIT)}]] & 127}] }
    if {$n} { join $l , } else { return - }
}
proc j4w_apart {} {
    set l {}
    for {set i 0} {$i < 7} {incr i} { set r [peek [expr {$::rg_label(sp_ap) + $i}]]; if {$r} { lappend l [expr {$r - 1}] } }
    if {[llength $l]} { join $l , } else { return - }
}
catch {rename j4w_line0 {}}             ;# (a second run in the same interpreter)
rename r4_line j4w_line0
proc r4_line {n k} {
    j4w_line0 $n $k
    if {!$::r4_objs} return
    set w "[j4w_recs 0] [j4w_recs 1] [j4w_apart]"
    if {$w eq "- - -"} return
    binary scan [debug read_block {Main RAM} [expr {9 * 0x4000 + 0x3D00}] 212] cu212 l     ;# (the picture's page 0, segment 9)
    set g [expr {$::rg_label(g_tick) + 4}]
    r4_put "JQ $n [lindex [lsort -integer $l] end] [r4_w $g] [r4_w [expr {$g + 2}]] $w"
}
