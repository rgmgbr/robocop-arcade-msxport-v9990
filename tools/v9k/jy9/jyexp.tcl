# tools/v9k/jy9/jyexp.tcl (jy9, 2026-12-18): the fight's explosions, picture by picture, for jyexp.py: OUT/jyexp.txt, a line for each picture
# that has one: the time, then each of the eight places in use: its number, its state (msx/v9k/v9boss4.asm M7_XS: 0 not judged, 1 shown,
# 129 shown two columns wide, 2 no room so far, 3 taken off), its frame 1-6, its entries on the list, its x and y (the arcade's). Read as the next picture begins. Sourced
# after tools/v9k/jy7/j7.tcl or with msx/v9k/v9boss4.asm's labels in ::bl39.
set ::jye_f [open [file join $::bn_o jyexp.txt] w]
proc jye_log {} {
    if {[machine_info time] < 20 || [peek $::bl35(M4_AR)] == 0} return
    set xs [rg_bytes memory $::bl39(M7_XS) 32]
    set ex [rg_bytes memory $::rg_label(EX4) 64]
    set s {}
    for {set k 0} {$k < 8} {incr k} {
        lassign [lrange $xs [expr {4 * $k}] [expr {4 * $k + 3}]] st fr at n
        if {!$fr} continue
        set q [lrange $ex [expr {8 * $k}] [expr {8 * $k + 5}]]
        append s " $k $st $fr $n [expr {[lindex $q 2] + 256 * [lindex $q 3]}] [expr {[lindex $q 4] + 256 * [lindex $q 5]}]"
    }
    if {$s ne ""} { puts $::jye_f "[format %.4f [machine_info time]]$s"; flush $::jye_f }
}
debug set_bp $::bl35(m4_pic) {} jye_log
