# tools/v9k/m2k3/m2k3_probe.tcl (m2k3, 2026-12-13): the times around map 2's stretch changes. In a m2clear session,
# after tools/v9k/m2k/m2k_hooks.tcl (with ::m2k3_stpc):  set ::m2k3_plog FILE;  source this file.
# From a new stretch's write (st_cur, M2K3V 17BAh, by scn_chk2) to 40 ms past LOW's switch (mp_swo's operand, 043Ch,
# written by scroll_w2 in the VI handler), FILE gets one line an event, with the machine's time:
#   S st t   scn_chk2 wrote stretch st          P t    v9_pic's entry (a picture starts)
#   C t      wd2h: a bottom cell's build        W hl t scroll_w2 switched LOW's run to the slot at hl
#   X t      wd2h's return from m3_cell (16D2h)
#   I t      v9_irq's entry (every V9990 interrupt: the VI and the line interrupts)
# The addresses are this build's (msx/v9k/v9r.asm v9_pic 04E6h, v9_irq 03ABh; msx/v9k/v9ovf.asm wd2h 16C3h).
set ::m2k3_pon 0
proc m2k3_pl {s} {
    if {!$::m2k3_pon} return
    set f [open $::m2k3_plog a]; puts $f "$s [format %.6f [machine_info time]]"; close $f
}
proc m2k3_ps {} {
    if {[reg pc] < 0x1617 || [reg pc] >= 0x1690 || $::wp_last_value == 255} return
    set ::m2k3_pon 1; m2k3_pl "S $::wp_last_value"
}
proc m2k3_pw {} {
    m2k3_pl "W [format %04X [expr {$::wp_last_value | ([peek 0x043D] << 8)}]]"
    after time 0.04 { set ::m2k3_pon 0 }
}
proc m2k3_p_on {} {
    debug set_watchpoint write_mem 0x17BA {} m2k3_ps
    debug set_watchpoint write_mem 0x043C {} m2k3_pw
    debug set_bp 0x04E6 {} {m2k3_pl P}
    debug set_bp 0x16C3 {} {m2k3_pl C}
    debug set_bp 0x16D2 {} {m2k3_pl X}
    debug set_bp 0x03AB {} {m2k3_pl I}
}
if {[info procs m2k3_arm0] eq ""} { rename m2k_arm m2k3_arm0 }
proc m2k_arm {} { m2k3_arm0; m2k3_p_on }
