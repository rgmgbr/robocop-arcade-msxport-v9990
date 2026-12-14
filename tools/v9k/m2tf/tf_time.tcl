# tools/v9k/m2tf/tf_time.tcl (m2tf, 2026-12-14): items 3 and 5 (after tools/v9k/m2c/m2c_pilot.tcl). At each tk_go of
# round 2 (m2c's n): "C n t_min t_sec t_sub t_run" when TIME's minutes or seconds changed (and at the first tick), into
# ::tf_tlog; at the first tick "S scn_cur K flags F0 F1 F2 F3" (byte 2 of SCNBUF's four 80-byte records, 17C0h: the
# classes ovf_draw takes into the canvas, msx/v9k/v9ovf.asm c_k) and at every 100th tick "s n scn_cur K c_k" (the
# shown record's byte 2 through scn_ptr 3932h... read from the labels as ::tf_sp).
proc tf_tput {line} { set f [open $::tf_tlog a]; puts $f $line; close $f }
if {[info procs tf_ttick0] eq ""} { rename m2c_tick tf_ttick0 }
set ::tf_tprev ""
proc m2c_tick {} {
    tf_ttick0
    if {![info exists ::m2c_go] || !$::m2c_go} return
    set n $::m2c_nt
    set m [peek $::rg_label(t_min)]
    set s [peek $::rg_label(t_sec)]
    set v "$m $s"
    if {$v ne $::tf_tprev} {
        set ::tf_tprev $v
        tf_tput [format "C %d %02X %02X %d %d" $n $m $s [peek $::rg_label(t_sub)] [peek $::rg_label(t_run)]]
    }
    if {$n == 1 || $n % 100 == 0} {
        set fl {}
        foreach k {0 1 2 3} { lappend fl [peek [expr {0x17C0 + 80 * $k + 2}]] }
        set sp [expr {[peek $::tf_sp] | ([peek [expr {$::tf_sp + 1}]] << 8)}]
        tf_tput [format "S %d scn_cur %d flags %s scn_ptr %04X c_k %d" $n [peek 0x3947] $fl $sp [peek [expr {$sp + 2}]]]
    }
}
