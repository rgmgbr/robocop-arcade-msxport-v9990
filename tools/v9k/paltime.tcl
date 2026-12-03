# tools/v9k/paltime.tcl (TM2A, 2026-12-02): every V9990 palette write (P#1, port 61h) with the beam's place, for
# tools/v9k/paltime.py (docs/V9990_PLAN.md, TM2A: a CPU palette write while the chip draws shows as a dot on the real
# V9990; openMSX does not model it).
# openMSX's V9990 frame is free-running: 262 lines of 2,736 UC ticks (42.95 MHz) in every NTSC mode, so one calibration
# gives its phase for the whole run. For PT_CAL emulated seconds after arming, a condition at every instruction notes
# P#5's VR and HR rising edges ("V t", "H t": the display's end, a line's picture end); then each P#1 write is
# "W t pc status" (status: P#5 at the write, openMSX's own beam model: HR bit 5, VR bit 6). OUT/paltime.txt.
# run: source this file, then pt_run with k4f_run's arguments (tools/v9k/k4f/k4f_go.tcl):
#   pt_run ROM LABELS31 LABELS30 MACHINE OUT SEED END KEYS DUMPS BURSTS
source [file join [file dirname [info script]] k4f k4f_go.tcl]
set ::pt_cal 0.12
proc pt_put {line} { puts $::pt_fh $line }
proc pt_step {} {
    set s [debug read ioports 0x65]
    set hr [expr {($s >> 5) & 1}]
    set vr [expr {($s >> 6) & 1}]
    if {$hr && !$::pt_hr} { pt_put [format "H %.9f" [machine_info time]] }
    if {$vr && !$::pt_vr} { pt_put [format "V %.9f" [machine_info time]] }
    set ::pt_hr $hr
    set ::pt_vr $vr
}
proc pt_calend {} {
    debug remove_condition $::pt_cond
    pt_put [format "C %.9f" [machine_info time]]
    flush $::pt_fh
}
proc pt_w {} { pt_put [format "W %.9f %04X %d" [machine_info time] [reg pc] [debug read ioports 0x65]] }
proc pt_flush {} { flush $::pt_fh; after time 2 pt_flush }
proc pt_arm {} {
    set ::pt_fh [open [file join $::v9r_out paltime.txt] w]
    set ::pt_hr 1
    set ::pt_vr 1
    set ::pt_cond [debug set_condition 1 pt_step]
    after time $::pt_cal pt_calend
    debug set_watchpoint write_io 0x61 {} pt_w
    after time 2 pt_flush
}
proc pt_run {args} {
    if {[info procs k4f_arm0] eq ""} { rename k4f_arm k4f_arm0 }
    proc k4f_arm {} { k4f_arm0; pt_arm }
    k4f_run {*}$args
}
