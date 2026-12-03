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
# (TM2E) W's last field the byte written; "P t v" each write of R#14 (the palette pointer, P#4's selection followed
# with its auto-increment), for tools/v9k/palline.py; with ::pt_isr set to {ENTRY EXIT} (isr8_rom's V9958 path and its
# last EI, in RAM: tools/v9k/paltime.py --isr-at) the interrupts' paths: "D t flags" at the V9990's dispatcher
# (V9_DISP, P#6's flags), "8 t" and "9 t" at isr8_rom's V9958 path and its end, "Q t" at PCM_ISR, "G t" at V9_GATE.
proc pt_w {} { pt_put [format "W %.9f %04X %d %d" [machine_info time] [reg pc] [debug read ioports 0x65] $::wp_last_value] }
proc pt_sel {} { set ::pt_sel [expr {$::wp_last_value & 0x3F}]; set ::pt_inc [expr {!($::wp_last_value & 0x80)}] }
proc pt_reg {} {
    if {$::pt_sel == 14} { pt_put [format "P %.9f %d" [machine_info time] $::wp_last_value] }
    if {$::pt_inc} { set ::pt_sel [expr {($::pt_sel + 1) & 0x3F}] }
}
proc pt_mark {c {v ""}} { pt_put [format "%s %.9f%s" $c [machine_info time] $v] }
proc pt_flush {} { flush $::pt_fh; after time 2 pt_flush }
proc pt_arm {} {
    set ::pt_fh [open [file join $::v9r_out paltime.txt] w]
    set ::pt_hr 1
    set ::pt_vr 1
    set ::pt_cond [debug set_condition 1 pt_step]
    after time $::pt_cal pt_calend
    debug set_watchpoint write_io 0x61 {} pt_w
    set ::pt_sel 0
    set ::pt_inc 1
    debug set_watchpoint write_io 0x64 {} pt_sel
    debug set_watchpoint write_io 0x63 {} pt_reg
    if {[info exists ::pt_isr]} {
        debug set_bp 0xCFD2 {} {pt_mark D " [debug read ioports 0x66]"}
        debug set_bp [lindex $::pt_isr 0] {} {pt_mark 8}
        debug set_bp [lindex $::pt_isr 1] {} {pt_mark 9}
        debug set_bp 0xCE10 {} {pt_mark Q}
        debug set_bp 0xCFE9 {} {pt_mark G}
    }
    after time 2 pt_flush
}
proc pt_run {args} {
    if {[info procs k4f_arm0] eq ""} { rename k4f_arm k4f_arm0 }
    proc k4f_arm {} { k4f_arm0; pt_arm }
    k4f_run {*}$args
}
