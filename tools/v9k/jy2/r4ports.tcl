# tools/v9k/jy2/r4ports.tcl (jy2, 2026-12-18): tools/v9k/bn2/bnports.tcl's watch of the V9990's ports with round 4's phases:
# 0 before it, 1 from its text (FAR35's r4_in from the bonus round, r4_d4i by the 4 key) to its end, 2 after it (FAR34's
# m2_rec). A hook of tools/v9k/bn2/bn2.tcl, beside tools/v9k/jy2/r4pilot.tcl; OUT/bn_ports.txt at the run's end.
# And the V9938's ports (98h-9Bh) by phase: OUT/r4_vdp.txt, "PHASE w|r PORT COUNT PC BANK [R#N | address]" (port 99h's second
# writes name the register; a map's V9938 drawing would show as registers other than R#15 and R#19, or as 98h's writes from
# elsewhere than the test builds' monitor, msx/opl4/pwmon.asm in FAR16).
source [file join [file dirname [file normalize [info script]]] .. bn2 bnports.tcl]
bn_labels 35
bn_bp 35 r4_in {set ::bp_ph 1}
bn_bp 35 r4_d4i {set ::bp_ph 1}
bn_bp 34 m2_rec {set ::bp_ph 2}
array unset ::r4_vd
set ::r4_latch -1
proc r4_vdp {w} {
    set port [expr {$::wp_last_address & 0xFF}]
    set what ""
    if {$port == 0x99 && $w eq "w"} {
        if {$::r4_latch < 0} { set ::r4_latch $::wp_last_value; return }
        set v $::wp_last_value
        set what [expr {$v & 0x80 ? "R#[expr {$v & 0x3F}]" : "address"}]
        set ::r4_latch -1
    } elseif {$port == 0x98 || $port == 0x99} { set ::r4_latch -1 }
    set pc [reg PC]
    if {$pc >= 0xC000} { set c ram } elseif {$pc >= 0xA000} { set c [peek $::rg_label(sh_a)]
    } elseif {$pc >= 0x8000} { set c [peek $::rg_label(sh_8)] } elseif {$pc >= 0x4000} { set c fix } else { set c p0 }
    set k "$::bp_ph $w [format %02X $port] [format %04X $pc] $c $what"
    if {[info exists ::r4_vd($k)]} { incr ::r4_vd($k) } else { set ::r4_vd($k) 1 }
}
debug set_watchpoint write_io {0x98 0x9B} {} {r4_vdp w}
debug set_watchpoint read_io {0x98 0x9B} {} {r4_vdp r}
if {[info procs bp_done0] ne ""} { rename bp_done0 "" }       ;# (an earlier run's, in a queue)
rename bn_done bp_done0
proc bn_done {} {
    bp_end
    set f [open [file join $::bn_o r4_vdp.txt] w]
    foreach k [lsort [array names ::r4_vd]] {
        lassign $k ph w p pc c what
        puts $f "$ph $w $p $::r4_vd($k) $pc $c $what"
    }
    close $f
    bp_done0
}
