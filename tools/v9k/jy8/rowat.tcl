# tools/v9k/jy8/rowat.tcl (jy8, 2026-12-18): round 4, frames in a row where the round is fullest: ::j8_rowat {CAMERA N ...}: the first time that
# the arcade's camera x is CAMERA or more, N frames of the V9990 in a row (tools/v9k/jy4/j4run.tcl's j4_row). Part of a ::bn_hook, after
# tools/v9k/jy5/r4crowd.tcl and j4run.tcl. tools/v9k/jy8/j8pace.py reads them.
if {![info exists ::j8_rowat]} { set ::j8_rowat {900 200 1040 200 1170 240 1300 240} }
set ::j8_ra $::j8_rowat
catch {rename j8r_tick0 {}}
rename r4_tick j8r_tick0
proc r4_tick {} {
    j8r_tick0
    if {[llength $::j8_ra] && !$::r4_end && $::r4_n > 5 && [r4_wl cam_x] + 256 >= [lindex $::j8_ra 0]} {
        bn_log "row of [lindex $::j8_ra 1] at camera [expr {[r4_wl cam_x] + 256}] tick $::r4_n"
        j4_row [lindex $::j8_ra 1]
        set ::j8_ra [lrange $::j8_ra 2 end]
    }
}
