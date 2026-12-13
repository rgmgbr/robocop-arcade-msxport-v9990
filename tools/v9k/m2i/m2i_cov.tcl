# tools/v9k/m2i/m2i_cov.tcl (m2i, 2026-12-13): m2i's new routines counted on a session's courses (map 1 at zero cost:
# every count 0 on map 1's courses). Source it after the courses' harness (tools/v9k/m2a/m2a_tl.tcl or
# tools/v9k/m2c/m2c_pilot.tcl), with ::m2i_covf the log and ::m2i_cov the {NAME PC BANK} list (BANK -1: page 0; else
# the bank at A000h, sh_a F241h): each name's first 3 hits on each map append "NAME t T map M" (st_map E2DAh) to the log,
# ::m2i_n(NAME,MAP) counts them all; the file stays empty when none runs.
proc m2i_hit {k} {
    # counted in ::m2i_n(NAME,MAP); the first 3 hits of each name and map logged (the courses run on at full speed)
    set m [peek 0xE2DA]
    if {![info exists ::m2i_n($k,$m)]} { set ::m2i_n($k,$m) 0 }
    if {[incr ::m2i_n($k,$m)] > 3} return
    set f [open $::m2i_covf a]; puts $f "$k t [format %.4f [machine_info time]] map $m"; close $f
}
if {[info procs m2i_arm1] eq ""} { rename k4f_arm m2i_arm1 }
proc k4f_arm {} {
    m2i_arm1
    foreach {k pc b} $::m2i_cov {
        debug set_bp $pc [expr {$b < 0 ? {} : "\[peek 0xF241\] == $b"}] [list m2i_hit $k]
    }
}
