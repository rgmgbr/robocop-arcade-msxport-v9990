# tools/v9k/m2dth/dth_probe.tcl (m2dth, 2026-12-17): the shutters' switches timed against the V9990's frame, beside
# tools/v9k/m2dth/dth_lane.tcl's dumps. Every run of the listed routines (FAR30's map 1 closing and opening, FAR34's map
# 2 ones) and every V9990 VI (the interrupt dispatcher's entry at V9_DISP with P#6's VI flag in A) go, with the emulated
# time, into DIR/<course>/pics/probe.txt ("S name t" and "V t"); tools/v9k/m2dth/dthsw.py turns them into display
# lines. Before sourcing: ::v46_n (the build's prefix). Source it after dth_lane.tcl's procs exist and before its
# cr2_seq (dth_lane.tcl sources it when ::dth_probe is set).
set ::dp_sites {}
foreach {f b names} [list $::v46_n.far30.labels 56 {v9b_lclose vcl2 vcl_fw vo_bnam vo_ra0 vo_msat vcl4 vcl7 v9b_lopen vo_sh0 vo_shs vo9} \
        $::v46_n.far34.labels 60 {m2_dshow m2_rad m2_dnam m2_dclr m2_lcl m2_rows m2_lopen m2_open m2_sh0 m2_rap m2_dclv m2_drz m2_drzd m2_eclose m2_chase}] {
    set h [open $f]
    set t [read $h]
    close $h
    foreach n $names {
        if {[regexp -line "^$n:\\s+equ \\\$(\[0-9a-fA-F\]+)" $t -> a]} { lappend ::dp_sites $n 0x$a $b
        } elseif {$n eq "vo_shs" && [regexp -line "^vo_sh0:\\s+equ \\\$(\[0-9a-fA-F\]+)" $t -> a]} {
            lappend ::dp_sites vo_shs [format 0x%04X [expr {[scan $a %x] + 50}]] $b
        }
    }
}
# ::dp_extra {name address bank ...}: more sites by address (the instruction after a call, as no label marks it)
if {[info exists ::dp_extra]} { lappend ::dp_sites {*}$::dp_extra }
proc dp_put {s} {
    if {![info exists ::v46_dd] || $::v46_dd eq ""} return
    if {[catch {set f [open $::v46_dd/probe.txt a]; puts $f $s; close $f}]} { catch {close $f} }
}
proc dp_hit {n} {
    set x ""
    if {$n eq "m2_drz" || $n eq "m2_drzd"} { set x " [reg C] [reg iff]" }
    if {$n eq "m2dn1"} { set x " [reg B] [reg iff]" }
    if {$n eq "m2_rap" || $n eq "m2_chase"} { set x " nyreg [expr {[peek 0x17A7] + 256 * [peek 0x17A8]}]" }
    if {$n eq "vcl_fw" && [info exists ::dp_vot]} { set x " vo_t [peek [lindex $::dp_vot 0]] vbl [peek [lindex $::dp_vot 1]]" }
    dp_put "S $n [format %.6f [machine_info time]]$x"
}
proc dp_on {} {
    foreach {n a b} $::dp_sites {
        debug set_bp $a "\[peek 0xF241\] == $b" "dp_hit $n"
    }
    debug set_bp 0xCFD2 {[expr {[reg A] & 1}]} {dp_put "V [format %.6f [machine_info time]]"}
}
if {[info procs dp_conm0] eq ""} {
    rename m2r_conm dp_conm0
    proc m2r_conm {cmd code result op} {
        dp_conm0 $cmd $code $result $op
        if {[llength $cmd] < 2 || $code != 0} { return }
        dp_on
    }
}
