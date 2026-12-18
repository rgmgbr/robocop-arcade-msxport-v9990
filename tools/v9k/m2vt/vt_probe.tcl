# tools/v9k/m2vt/vt_probe.tcl (m2vt, 2026-12-17): what holds the van's entrance wait (msx/van.asm vt_set, D1) on each
# tick of a course (tools/v9k/m2vt/lane_vt.tcl's kinds). Source it after lane_vt.tcl, with ::vtp_on 1. Breakpoints in
# the build's own code (labels from the course's prefix):
#   FAR24 v9g_blog's entry (the street's queue sp_q and its records apart sp_ap read there), FAR24 gbl_y (v9g_blog's
#   walker on the window: IX), FAR8 vt_xs2's carry exit (vx2w + 29, "ret c": a walker of map 2's first run of crowd
#   slots XS_B2 on the window: IX; taken only with the carry set), FAR8 vts_go (the van comes).
# Writes OUT/<course>/vt_probe.txt: "W n q ap gbl xs" for a tick whose holders differ from the last line's (n the
# round's tick as m2c_log's T lines count it; q sp_q's count, ap the records apart, gbl and xs the slots' blocks or -),
# "G n" at vts_go, "E n" at the course's end.
if {[info procs vtp_arm0] eq ""} { rename k4f_arm vtp_arm0 }
proc k4f_arm {} { vtp_arm0; if {[info exists ::vtp_on] && $::vtp_on && [info exists ::m2c_on] && $::m2c_on} { vtp_arm } }
proc vtp_arm {} {
    lassign $::m2c_cfg pre out mode seed
    set ::vtp_out [file join $out vt_probe.txt]
    file delete $::vtp_out
    set ::vtp_buf {}
    set ::vtp_last {}
    array unset ::vtp_t
    set b24 [m2a_lab $pre.far24.labels FAR24_BANK]
    set b8 [m2a_lab $pre.far8.labels FAR8_BANK]
    set ::vtp_q [m2a_lab $pre.far8.labels sp_q]
    set ::vtp_ap [m2a_lab $pre.far8.labels sp_ap]
    set ::vtp_apn [m2a_lab $pre.far24.labels SP_APN]
    set c24 "\[info exists ::m2a_cur(5)\] && \$::m2a_cur(5) == $b24"
    set c8 "\[info exists ::m2a_cur(5)\] && \$::m2a_cur(5) == $b8"
    debug set_bp [m2a_lab $pre.far24.labels v9g_blog] $c24 vtp_blog
    debug set_bp [m2a_lab $pre.far24.labels gbl_y] $c24 {lappend ::vtp_t($::m2c_nt,g) [format %04X [reg ix]]}
    debug set_bp [expr {[m2a_lab $pre.far8.labels vx2w] + 29}] "$c8 && (\[reg af\] & 1)" {lappend ::vtp_t($::m2c_nt,x) [format %04X [reg ix]]}
    debug set_bp [m2a_lab $pre.far8.labels vts_go] $c8 {vtp_put "G $::m2c_nt"}
    debug set_bp $::rg_label(tk_go) {} vtp_tick
}
proc vtp_blog {} {
    set n 0
    for {set i 0} {$i < $::vtp_apn} {incr i} { if {[peek [expr {$::vtp_ap + $i}]] != 0} { incr n } }
    set ::vtp_t($::m2c_nt,b) [list [peek $::vtp_q] $n]
}
proc vtp_tick {} {
    if {![info exists ::m2c_go] || !$::m2c_go || $::m2c_ended} return
    set t [expr {$::m2c_nt - 1}]
    if {$t < 1 || ![info exists ::vtp_t($t,b)]} return
    lassign $::vtp_t($t,b) q ap
    set g [expr {[info exists ::vtp_t($t,g)] ? [join $::vtp_t($t,g) ,] : "-"}]
    set x [expr {[info exists ::vtp_t($t,x)] ? [join $::vtp_t($t,x) ,] : "-"}]
    array unset ::vtp_t $t,*
    set s "$q $ap $g $x"
    if {$s ne $::vtp_last} { set ::vtp_last $s; vtp_put "W $t $s" }
}
proc vtp_put {line} {
    lappend ::vtp_buf $line
    if {[llength $::vtp_buf] >= 50} { vtp_flush }
}
proc vtp_flush {} {
    if {![llength $::vtp_buf]} return
    set f [open $::vtp_out a]
    puts $f [join $::vtp_buf \n]
    close $f
    set ::vtp_buf {}
}
if {[info procs vtp_fin0] eq ""} { rename m2c_fin vtp_fin0 }
proc m2c_fin {} {
    set e $::m2c_ended
    vtp_fin0
    if {!$e && [info exists ::vtp_out]} { vtp_put "E $::m2c_nt"; vtp_flush }
}
