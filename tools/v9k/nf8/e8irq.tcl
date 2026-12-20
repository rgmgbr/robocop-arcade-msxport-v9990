# tools/v9k/nf8/e8irq.tcl (nf8, 2026-12-19): how long an interrupt waits for the code in round 5's play: from the moment the CPU's line is
# pulled (openMSX's probe CPU.pendingIRQ: the V9958's vertical blank, the V9990's lines) to the moment it is taken (CPU.acceptIRQ), by the machine's
# clock (round 5's: ::ir_map, 3 by default; step fx58 on map 4). A stretch with the interrupts off shows in it in whichever file it stands; so does the interrupt's own work, when a second one comes
# in it. Part of a ::bn_hook of tools/v9k/bn2/bn2.tcl.
# OUT/irq.txt: how many, the mean and the most in us, how many over 20, 40, 100 us; then each place that ran when the line was pulled and kept
# it waiting over 12 us: the play or a window (the display held, the round's end), who pulled it (V, H, 9, F
# below), the bank and the PC (a page of 256 bytes), how many, the most, when. OUT/irqlong.txt: every one over 100 us in the play that the V9990 had
# pulled: when, how long, its blank (VI) or its line (HI with the line asked for: the HUD's bands), the place.
if {![info exists ::ir_map]} { set ::ir_map 3 }
set ::ir_n 0; set ::ir_s 0.0; set ::ir_m 0.0; set ::ir_on 0; set ::ir_o {0 0 0}; set ::ir_t 0.0; set ::ir_w {}; set ::ir_l {}; array unset ::ir_p
proc ir_up {} {
    if {$::ir_on || [peek $::rg_label(st_map)] != $::ir_map} return
    set ::ir_on 1
    set ::ir_t [machine_info time]
    set pc [reg PC]
    if {$pc >= 0xC000} { set b ram } elseif {$pc >= 0xA000} { set b a[peek $::rg_label(sh_a)]
    } elseif {$pc >= 0x8000} { set b 8[peek $::rg_label(sh_8)] } elseif {$pc >= 0x4000} { set b fix } else { set b p0 }
    set q {}
    foreach {p n} $::ir_src { if {[debug probe read $p]} { append q $n } }
    set ::ir_v ""
    if {[string match "*9*" $q]} {
        set r {Sunrise GFX9000 regs}
        set ::ir_v [expr {[debug read ioports 0x66] & 1 ? "VI" : ""}][expr {[debug read ioports 0x66] & 2 ? "HI [expr {[debug read $r 10] + 256 * ([debug read $r 11] & 1)}]" : ""}]
    }
    set ::ir_w [list "[expr {[peek $::rg_label(flow)] || [peek $::rg_label(V9_HOLD)] ? "window" : "play"}] $q $b" $pc]
}
proc ir_in {} {
    if {!$::ir_on} return
    set ::ir_on 0
    set d [expr {([machine_info time] - $::ir_t) * 1e6}]
    incr ::ir_n; set ::ir_s [expr {$::ir_s + $d}]
    if {$d > $::ir_m} { set ::ir_m $d }
    foreach i {0 1 2} m {20 40 100} { if {$d > $m} { lset ::ir_o $i [expr {[lindex $::ir_o $i] + 1}] } }
    if {$d > 12} {
        lassign $::ir_w b pc
        if {$d > 100 && $::ir_v ne "" && [string match "play*" $b]} { lappend ::ir_l "[format %.4f [machine_info time]] [format %.1f $d] us $::ir_v $b [format %04X $pc]" }
        set k "$b [format %02Xxx [expr {$pc >> 8}]]"
        if {![info exists ::ir_p($k)]} { set ::ir_p($k) {0 0.0 {} {}} }
        lassign $::ir_p($k) n m at w
        if {$d > $m} { set m $d; set at [format %04X $pc]; set w [format %.4f [machine_info time]] }
        set ::ir_p($k) [list [incr n] $m $at $w]
    }
}
set ::ir_cpus {}
set ::ir_src {}                 ;# who pulls it: V the V9958's vertical blank, H its line, 9 the V9990, F the OPL4's timers
foreach p [debug probe list] {
    foreach {m n} {VDP.IRQvertical V VDP.IRQhorizontal H *GFX9000*.IRQ 9 *MoonSound*.IRQ F} { if {[string match $m $p]} { lappend ::ir_src $p $n } }
    if {[string match "*.pendingIRQ" $p]} { lappend ::ir_cpus $p; debug probe set_bp $p "\[debug probe read $p\]" ir_up }
    if {[string match "*.acceptIRQ" $p]} { debug probe set_bp $p {} ir_in }          ;# (it has no value to read)
}
catch {rename bn_done_ir {}}
rename bn_done bn_done_ir
proc bn_done {} {
    set f [open [file join $::bn_o irq.txt] w]
    puts $f [format "%d interrupts on map $::ir_map: mean %.1f us, most %.1f us; over 20 us %d, over 40 us %d, over 100 us %d (%s)" $::ir_n [expr {$::ir_n ? $::ir_s / $::ir_n : 0}] $::ir_m {*}$::ir_o $::ir_cpus]
    set l {}
    foreach k [array names ::ir_p] { lappend l [list [lindex $::ir_p($k) 1] $k [lindex $::ir_p($k) 0] [lindex $::ir_p($k) 2] [lindex $::ir_p($k) 3]] }
    foreach q [lsort -real -decreasing -index 0 $l] { puts $f [format "%7.1f us at most, %5d times, %s, the longest from %s at %s s" [lindex $q 0] [lindex $q 2] [lindex $q 1] [lindex $q 3] [lindex $q 4]] }
    close $f
    set f [open [file join $::bn_o irqlong.txt] w]
    puts $f [join $::ir_l "\n"]
    close $f
    bn_done_ir
}
