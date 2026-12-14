# tools/v9k/m2tf/tf_boom.tcl (m2tf, 2026-12-14): item 2's trace (after tools/v9k/m2c/m2c_pilot.tcl): on map 2, each
# write of msx/boom.asm's request and state (BM_Q0 D66Eh-D670h, BM_Q1 D671h-D673h, bm_on D665h, bm_f D66Ah) with the
# round's tick (m2c's n) and the writer's PC, and at each tk_go of ::tf_bt's ranges the four bytes, into ::tf_blog
proc tf_bput {line} { set f [open $::tf_blog a]; puts $f $line; close $f }
proc tf_bw {what} {
    if {[peek 0xE2DA] != 2 || ![info exists ::m2c_nt]} return
    tf_bput [format "W %d %s %02X pc %04X bank %d" $::m2c_nt $what $::wp_last_value [reg PC] [peek 0xF241]]
}
if {[info procs tf_btick0] eq ""} { rename m2c_tick tf_btick0 }
proc m2c_tick {} {
    tf_btick0
    if {![info exists ::m2c_go] || !$::m2c_go} return
    if {![info exists ::tf_barm]} {
        set ::tf_barm 1
        debug set_watchpoint write_mem {0xD66E 0xD673} {} {tf_bw q}
        debug set_watchpoint write_mem 0xD665 {} {tf_bw on}
        debug set_watchpoint write_mem 0xD66A {} {tf_bw f}
    }
    set n $::m2c_nt
    foreach {a b} $::tf_bt {
        if {$n >= $a && $n <= $b} {
            tf_bput [format "T %d on %d f %d q0 %02X%02X" $n [peek 0xD665] [peek 0xD66A] [peek 0xD66F] [peek 0xD66E]]
        }
    }
}
