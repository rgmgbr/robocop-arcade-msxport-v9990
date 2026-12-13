# tools/v9k/m2j2/m2j2_lab.tcl (m2j2, 2026-12-13): Way A's van on m2c's courses (source after tools/v9k/m2c/m2c_pilot.tcl
# and tools/v9k/m2j/m2j_lab.tcl). OUT/<course>/m2j2.txt: "E t n v" (ED_PH written), "P t n v" (Way A's step VV_PH,
# msx/v9k/v9van.asm, written), "D t n NAME" (a dump: rg_dump9 OUT/<course>/m2j2_NAME). Dumps: the 8 frames from the
# switch's step (VV_PH 8: the blank after shows it) and 1, 2, 4, 8 and 12 s after the van's arrival (ED_PH 2).
#   m2jw    m2clear (GT, seed 41)        m2jws   m2clears (ST, seed 43)
proc m2j2_put {line} { set f [open [file join $::m2c_out m2j2.txt] a]; puts $f $line; close $f }
proc k4f_arm {} { m2j_arm0; if {[info exists ::m2c_on] && $::m2c_on} { m2j2_arm } }
proc m2j2_arm {} {
    set ::m2j2_vv [expr {$::rg_label(tc_slot) + 114}]
    set ::m2j2_sw 0
    debug set_watchpoint write_mem $::m2j2_vv {} m2j2_ph
    debug set_watchpoint write_mem $::rg_label(ED_PH) {} m2j2_ed
}
proc m2j2_ph {} {
    set v [expr {$::wp_last_value & 255}]
    m2j2_put [format "P %.4f %d %d" [machine_info time] [m2j_n] $v]
    if {$v == 8 && !$::m2j2_sw} {
        set ::m2j2_sw 1
        for {set i 0} {$i < 8} {incr i} { after time [expr {$i / 60.0}] [list m2j2_dump [format "sw%d" $i]] }
    }
}
proc m2j2_ed {} {
    set v [expr {$::wp_last_value & 255}]
    m2j2_put [format "E %.4f %d %d" [machine_info time] [m2j_n] $v]
    if {$v == 2 && $::m2j2_sw < 2} {
        set ::m2j2_sw 2
        foreach dt {1 2 4 8 12} { after time $dt [list m2j2_dump [format "v%02d" $dt]] }
    }
}
proc m2j2_dump {name} {
    m2j2_put [format "D %.4f %d %s" [machine_info time] [m2j_n] $name]
    rg_dump9 [file join $::m2c_out m2j2_$name] - [m2j_n]
}
proc cr2_m2jw {pre o done} { set ::m2j_lab_on 0; set ::m2j_dumps 0; cr2_m2clear $pre $o $done }
proc cr2_m2jws {pre o done} { set ::m2j_lab_on 0; set ::m2j_dumps 0; cr2_m2clears $pre $o $done }
