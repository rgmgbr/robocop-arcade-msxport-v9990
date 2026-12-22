# tools/v9k/eq2/r5isr.tcl (eq2r, 2026-12-22): what the interrupts take of round 5's play, measured on the machine: a walk of tools/v9k/eq2/r5look.tcl on one build after another, with a probe on the
# interrupt's entry in the frames' place. Before sourcing:
#   ::ri_roms {NAME PREFIX ...}  the builds (PREFIX.rom with its labels beside it);  ::ri_out FOLDER
#   ::ri_run RUN (h04)  the walk;  ::ri_end SECOND (80: h04's tick 930, the street and the long floor's crowded left end)
# Each build leaves OUT/NAME/RUN/isr.txt, a line an interrupt: when it came, when the program went on, what had asked for it (the V9958's line 1, its blank 2; the V9990's blank 4, line 8, command 16), where the
# program was; and r5_log.txt (the ticks' times). OUT/LOOK.done when all are over. Then tools/v9k/eq2/r5isr.py. One build takes some 40 s of a lane.
proc ey_on {dir} {                              ;# (r5look.tcl calls it where eyes.tcl would begin to keep frames)
    set ::is_f [open [file join $dir isr.txt] w]
    after time [expr {$::ey_from + 23.0 - [machine_info time]}] is_go
}
proc is_go {} {
    set a 0x38
    if {[reg IM] == 2} { set i [expr {[reg I] << 8 | 0xFF}]; set a [expr {[peek $i] | [peek [expr {$i + 1}]] << 8}] }
    puts $::is_f "# IM [reg IM], entry [format %04X $a]"
    debug set_bp $a {} is_in
}
proc is_in {} {
    set sp [reg SP]
    set ret [expr {[peek $sp] | [peek [expr {($sp + 1) & 0xFFFF}]] << 8}]
    set k [expr {([debug read "VDP status regs" 1] & 1) | ([debug read "VDP status regs" 0] >> 7 & 1) << 1 | ([debug read ioports 0x66] & 7) << 2}]
    debug set_bp -once $ret "\[reg SP\] == [expr {($sp + 2) & 0xFFFF}]" "is_out [machine_info time] $k $ret"
}
proc is_out {t k ret} { puts $::is_f "$t [machine_info time] $k [format %04X $ret]" }
if {[info exists ::ri_roms]} {
    set ::ri_list $::ri_roms
    unset ::ri_roms                             ;# (every run sources this file again, for the probe alone)
    foreach {v d} {ri_run h04 ri_end 80} { if {![info exists ::$v]} { set ::$v $d } }
    set ::lk_eyes [file normalize [info script]]
    set ::lk_no {}
    set ::lk_only {}
    set ::lk_rom ""
    set ::lk_out $::ri_out
    uplevel #0 [list source [file join [file dirname $::lk_eyes] r5look.tcl]]
    set ::bn_queue {}
    foreach {n r} $::ri_list {
        set ::lk_rom $r
        set ::lk_out [file join $::ri_out $n]
        file mkdir $::lk_out
        set q [lk_course $::ri_run]
        regsub {set ::bn_end [0-9.]+} $q "set ::bn_end $::ri_end" q
        lappend ::bn_queue $q
    }
    set ::lk_out $::ri_out
    file delete [file join $::ri_out LOOK.done]
    lappend ::bn_queue lk_end
    bn_qnext
    set ::pause off
}
