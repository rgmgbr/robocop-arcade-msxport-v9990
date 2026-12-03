# tools/v9k/k4j/k4j_go.tcl (K4j, 2026-12-03): K4i's runs (tools/v9k/k4i/k4i_go.tcl: the same arguments, keys and logs)
# plus, in OUT/k4j_ed.txt:
#   "A t tick camxw wait case q0 q1 q2"  ED-209's arrival decided (msx/v9k/v9gate.asm gw_come): the ticks it waited (g_edw),
#                                        the case (1 the backlog's end, 2 the cap) and the three queues' counts
#   "P t tick camxw ph q0 q1 q2"         ED_PH written (1 the arrival, 2 the fight, 3 gone, 4 the stage's clear)
#   "B t tick camxw val pc"              ED_PH+2 (bm_on, the crates' explosion's flag) written: its first 60 writes
#   "T t tick camxw n"                   et_wait entered: its first 3 times, then every 500th (n the count)
#   "W t tick pc"                        g_edw..g_edk (3FF4h-3FF6h) written from a PC not seen before (the write watch)
source [file join [file dirname [info script]] .. k4i k4i_go.tcl]
proc k4j_put {line} { k4i_put k4j_ed.txt $line }
proc k4j_q {} {
    set q $::rg_label(sp_q); set l $::rg_label(SPQ_LEN)
    return "[peek $q] [peek [expr {$q + $l}]] [peek [expr {$q + 2 * $l}]]"
}
proc k4j_hdr {} { format "%.4f %d %d" [machine_info time] $::v9r_nt [k4f_w16 0x3911] }
proc k4j_come {} { if {![k4i_far]} return; k4j_put "A [k4j_hdr] [k4f_w16 0x3FF4] [reg a] [k4j_q]" }
proc k4j_ph {} { k4j_put "P [k4j_hdr] $::wp_last_value [k4j_q]" }
proc k4j_bm {} {
    if {[incr ::k4j_nb] > 60} return
    k4j_put [format "B %s %d %04X" [k4j_hdr] $::wp_last_value [reg pc]]
}
proc k4j_tw {} {
    set n [incr ::k4j_nt]
    if {$n <= 3 || $n % 500 == 0} { k4j_put "T [k4j_hdr] $n" }
}
proc k4j_ww {} {
    set pc [format %04X [reg pc]]
    if {[info exists ::k4j_pc($pc)]} return
    set ::k4j_pc($pc) 1
    k4j_put "W [k4j_hdr] $pc"
}
if {[info procs k4j_arm0] eq ""} { rename k4f_arm k4j_arm0 }
proc k4f_arm {} {
    k4j_arm0
    set ::k4j_nb 0; set ::k4j_nt 0; array unset ::k4j_pc
    set ph $::rg_label(ED_PH)
    debug set_watchpoint write_mem $ph {} k4j_ph
    debug set_watchpoint write_mem [expr {$ph + 2}] {} k4j_bm
    if {[info exists ::rg_label(et_wait)]} { debug set_bp $::rg_label(et_wait) {} k4j_tw }
    debug set_watchpoint write_mem {0x3FF4 0x3FF6} {} k4j_ww
    if {[dict exists $::k4f_l30 gw_come]} { debug set_bp [dict get $::k4f_l30 gw_come] {} k4j_come }
}
