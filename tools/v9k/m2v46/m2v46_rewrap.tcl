# tools/v9k/m2v46/m2v46_rewrap.tcl (m2v46, 2026-12-14): m2v46_lane2.tcl's source of tools/v9k/m2c/m2c_pilot.tcl brings
# tools/openmsx_game.tcl again, whose rg_dump9_now, v9b_in, v9b_out and v9b_write replace m2v46_lane.tcl's and m2j4_lab's
# wrappers (no .v9pw, m2r's immediate series written). This puts them back (their inner procs, m2j4_in0, m2j4_write0,
# v46_now0 and v46_out0, are the same code as the new ones). m2v46_lane2.tcl sources it after m2c_pilot.tcl.
proc v9b_in {} {
    set st0 [expr {[info exists ::v9b_st] ? $::v9b_st : ""}]
    m2j4_in0
    if {$st0 eq "wait" && $::v9b_st eq "vi"} { m2j4_rec }
}
proc v9b_write {} {
    lassign [lindex $::v9b_q 0] prefix frame tick
    set f [open $prefix.v9pw w]
    if {[llength $::m2j4_base] == 2} { puts $f [format "base %.9f %s" [lindex $::m2j4_base 0] [lindex $::m2j4_base 1]] }
    puts $f [format "vi0 %.9f" $::v9b_vi]
    foreach h $::v9b_hi {
        lassign $h il t pal tout
        puts $f [format "hi %d %.9f %s" $il $t [expr {$tout eq "" ? -1 : [format %.9f $tout]}]]
    }
    puts $f [format "vi %.9f" $::v9b_vi2]
    foreach w $::m2j4_pwl { puts $f [format "w %.9f %d %d" {*}$w] }
    close $f
    m2j4_write0
    if {$::v9b_st eq "vi"} {
        m2j4_rec
    } else {
        set ::m2j4_pwl {}
        set ::m2j4_base {}
        if {[info exists ::m2j4_wp] && $::m2j4_wp ne ""} { catch {debug remove_watchpoint $::m2j4_wp}; set ::m2j4_wp "" }
    }
}
proc rg_dump9_now {prefix frame tick} { if {$::v46_ok} { return [v46_now0 $prefix $frame $tick] }; return $prefix }
proc v9b_out {} { set ::v46_ok 1; set r [catch v46_out0 e]; set ::v46_ok 0; if {$r} { error $e } }
