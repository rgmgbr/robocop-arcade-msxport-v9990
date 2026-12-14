# tools/v9k/m2k5/m2k5_spk.tcl (m2k5, 2026-12-13): his punch's spark on map 2 by picture (m2h4's open item 1: the bar's
# spark at tick 807). Source it after tools/v9k/m2i/m2i_obj.tcl (its m2i_close, at each picture's close) and
# tools/v9k/m2k/m2k_hooks.tcl (::m2k_n, the round's tick; m2k_dump), and for the true raster tools/v9k/m2j4/m2j4_lab.tcl.
# Each picture closed on map 2 at a tick of ::m2k5_spk_t (default 336-345 and 803-813): "spk n N pv V pf F px X py Y"
# into m2k_dumps.txt (pk_vis, pk_f, pk_x, pk_y as the picture drew them: msx/v9k/v9r.asm obj_spark draws while pk_vis
# is not 0) and the dump spkN (rg_dump9 takes the next frame, which shows this picture when no other dump is queued
# before it: its .v9 time must come before the next picture's "spk" line; tools/v9k/m2k5/m2k5_lanepic.tcl's lanes queue
# none).
if {![info exists ::m2k5_spk_t]} {
    set ::m2k5_spk_t {}
    foreach {a b} {336 345 803 813} { for {set i $a} {$i <= $b} {incr i} { lappend ::m2k5_spk_t $i } }
}
if {[info procs m2k5_close1] eq ""} { rename m2i_close m2k5_close1 }
proc m2i_close {} {
    m2k5_close1
    if {[peek 0xE2DA] != 2 || [lsearch -exact $::m2k5_spk_t $::m2k_n] < 0} return
    set pk [expr {[info exists ::rg_label(pk_f)] ? $::rg_label(pk_f) : 0xCE08}]
    m2k_put "spk n $::m2k_n pv [peek [expr {$pk + 1}]] pf [peek $pk] px [k4f_w16 [expr {$pk + 2}]] py [k4f_w16 [expr {$pk + 4}]] t [format %.4f [machine_info time]]"
    m2k_dump spk[format %05d $::m2k_n]
}
