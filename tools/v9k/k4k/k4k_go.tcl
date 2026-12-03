# tools/v9k/k4k/k4k_go.tcl (K4k, 2026-12-03): K4j's runs (tools/v9k/k4j/k4j_go.tcl: the same arguments, keys and logs)
# plus, in OUT/k4j_ed.txt:
#   "N t tick camxw edin"   ED_PH written 2 (its fight): g_edin, the ticks its entrance waited for room (msx/v9k/v9gate.asm
#                           v9g_edin; msx/equ.inc 3FFBh)
#   "AP t tick camxw place val"   sp_ap written (msx/v9k/v9gate.asm v9g_full: a street record apart, its index + 1;
#                           0 joined)
source [file join [file dirname [info script]] .. k4j k4j_go.tcl]
proc k4k_ph {} { if {$::wp_last_value == 2} { k4j_put "N [k4j_hdr] [peek 0x3FFB]" } }
proc k4k_ap {} { k4j_put "AP [k4j_hdr] [expr {$::wp_last_address - 0x3FF4}] $::wp_last_value" }
if {[info procs k4k_arm0] eq ""} { rename k4f_arm k4k_arm0 }
proc k4f_arm {} {
    k4k_arm0
    debug set_watchpoint write_mem $::rg_label(ED_PH) {} k4k_ph
    debug set_watchpoint write_mem {0x3FF4 0x3FFA} {} k4k_ap
}
# "EI t tick top line count"   ED-209's entrance refused (v9g_edin gi_no): the first line over 16 and its count
proc k4k_ei {} { if {![k4i_far]} return; k4j_put [format "EI %s %d %d %d" [k4j_hdr] [peek [k4i_L g_top]] [expr {([reg hl] & 255) - ([k4i_L GWORK] & 255)}] [reg a]] }
if {[info procs k4k_arm1] eq ""} { rename k4f_arm k4k_arm1 }
proc k4f_arm {} { k4k_arm1; if {[dict exists $::k4f_l30 gi_no]} { debug set_bp [dict get $::k4f_l30 gi_no] {} k4k_ei } }
