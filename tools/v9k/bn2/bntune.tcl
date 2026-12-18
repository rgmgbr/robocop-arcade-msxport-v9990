# tools/v9k/bn2/bntune.tcl (bn2): the round's tune tick by tick, a hook of bn2.tcl: OUT/bt.txt, "T start" when the tune 8 is
# asked, then a line a sound tick of the game: "T o STEP" the OPL4's accumulator (op_step), "T s PAL ACC" the SCC's extra
# step (mus_pal and its accumulator). bntune.py puts the ticks they make beside the arcade's.
set ::bt_f [open [file join $::bn_o bt.txt] w]
set ::bt_on 0
debug set_watchpoint write_mem $::rg_label(mus_q) {} {
    if {$::wp_last_value} { puts $::bt_f [format "%.6f %s" [machine_info time] [expr {$::wp_last_value == 8 ? {start} : {stop}}]] }
}
debug set_watchpoint write_mem [expr {$::rg_label(OPLR) + 120}] {} {
    if {[peek $::rg_label(opl_on)]} { puts $::bt_f [format "%.6f o %d" [machine_info time] [expr {[peek [expr {$::rg_label(OPLR) + 121}]] + 256 * [peek [expr {$::rg_label(OPLR) + 122}]]}]] }
}
debug set_watchpoint write_mem $::rg_label(mus_acc) {} {
    if {![peek $::rg_label(opl_on)]} { puts $::bt_f [format "%.6f s %d %d" [machine_info time] [peek $::rg_label(mus_pal)] $::wp_last_value] }
}
after time [expr {$::bn_end - 0.02}] {close $::bt_f}
