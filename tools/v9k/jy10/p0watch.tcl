# tools/v9k/jy10/p0watch.tcl (jy10, 2026-12-18): who uses page 0 in a tick. Part of a ::bn_hook of tools/v9k/bn2/bn2.tcl: from tk_go to the next
# picture, outside the interrupts, every read and write of 0000h-3FFFh by code that does not lie there, and every call into page 0:
# counted by (kind, the code's place, its bank at A000h, the address's 64 bytes) in OUT/p0watch.txt at the run's end. ::pw_w {T0 T1 ...}: the
# windows of the run that are watched (default all from the round's first tick).
array set ::pw_c {}
set ::pw_tick 0
set ::pw_on 0
set ::pw_wp {}
set ::pw_vd $::rg_label(V9_DISP)
proc pw_int {} {                       ;# an interrupt's return address on the stack?
    set sp [reg SP]
    for {set i 0} {$i < 40} {incr i 2} {
        set a [expr {$sp + $i}]
        if {$a >= 0xCFCE} break
        set w [expr {[peek $a] + 256 * [peek [expr {$a + 1}]]}]
        if {$w >= $::pw_vd && $w < $::pw_vd + 46} { return 1 }
    }
    return 0
}
proc pw_hit {kind} {
    set pc [reg PC]
    if {[pw_int]} return
    set a $::wp_last_address
    set sp [reg SP]
    set ba [expr {$pc >= 0xA000 && $pc < 0xC000 ? [peek $::rg_label(sh_a)] : 0}]
    if {$pc < 0x4000} {
        set w [expr {[peek $sp] + 256 * [peek [expr {$sp + 1}]]}]
        set k "call [format %04X $pc] from [format %04X $w] $ba"
    } else { set k "$kind [format %04X $pc] $ba [format %04X [expr {$a & 0xFFC0}]]" }
    if {[info exists ::pw_c($k)]} { incr ::pw_c($k) } else { set ::pw_c($k) 1; bn_log "pw $k tick" }
}
proc pw_start {} {
    if {$::pw_on} return
    set ::pw_on 1
    lappend ::pw_wp [debug set_watchpoint read_mem {0x0000 0x3FFF} {[reg PC] >= 0x4000} {pw_hit r}]
    lappend ::pw_wp [debug set_watchpoint write_mem {0x0000 0x3FFF} {[reg PC] >= 0x4000} {pw_hit w}]
}
proc pw_stop {} {
    if {!$::pw_on} return
    set ::pw_on 0
    foreach w $::pw_wp { debug remove_watchpoint $w }
    set ::pw_wp {}
}
debug set_bp $::rg_label(tk_go) {[peek $::rg_label(st_map)] == 4} {pw_start}
debug set_bp $::rg_label(picture) {} {pw_stop}
proc pw_out {} {
    set f [open [file join $::bn_o p0watch.txt] w]
    foreach {k n} [array get ::pw_c] { puts $f "$n $k" }
    close $f
}
after time [expr {$::bn_end - 0.5 - [machine_info time]}] pw_out
