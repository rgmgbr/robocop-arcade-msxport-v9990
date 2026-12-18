# tools/v9k/jy2/ramown.tcl (jy2, 2026-12-18): who writes each byte of the work RAM: for a map's rules that use areas which
# the V9990 renderer, its gate or its texts took since (tools/v9k/jy2/ramown.py reads it). A hook of tools/v9k/bn2/bn2.tcl,
# beside a pilot's. ::ro_map: only while st_map is this (default 4). Writes OUT/ramown.txt at the run's end: "ADDR CLASS
# COUNT PC" (hex; the PC of the class's first write), CLASS the bank at A000h or 8000h the code runs in, "fix" the fixed
# code at 4000h-7FFFh, "p0" page 0, "ram" code in page 3. The stack's own pushes (an address within 256 bytes of SP) are
# left out. ::ro_rd {FIRST LAST}: who reads this range too ("R ADDR CLASS COUNT PC"; block copies count as reads).
if {![info exists ::ro_map]} { set ::ro_map 4 }
array unset ::ro_n
array unset ::ro_pc
proc ro_w {} {
    if {[peek $::rg_label(st_map)] != $::ro_map} return
    set a $::wp_last_address
    set sp [reg SP]
    if {$a >= $sp - 2 && $a < $sp + 256} return
    set pc [reg PC]
    if {$pc >= 0xC000} { set c ram } elseif {$pc >= 0xA000} { set c [peek $::rg_label(sh_a)]
    } elseif {$pc >= 0x8000} { set c [peek $::rg_label(sh_8)] } elseif {$pc >= 0x4000} { set c fix } else { set c p0 }
    if {[info exists ::ro_n($a,$c)]} { incr ::ro_n($a,$c) } else { set ::ro_n($a,$c) 1; set ::ro_pc($a,$c) $pc }
}
array unset ::ro_m
array unset ::ro_mp
proc ro_r {} {
    if {[peek $::rg_label(st_map)] != $::ro_map} return
    set a $::wp_last_address
    set pc [reg PC]
    if {$pc >= 0xC000} { set c ram } elseif {$pc >= 0xA000} { set c [peek $::rg_label(sh_a)]
    } elseif {$pc >= 0x8000} { set c [peek $::rg_label(sh_8)] } elseif {$pc >= 0x4000} { set c fix } else { set c p0 }
    if {[info exists ::ro_m($a,$c)]} { incr ::ro_m($a,$c) } else { set ::ro_m($a,$c) 1; set ::ro_mp($a,$c) $pc }
}
proc ro_out {} {
    set f [open [file join $::bn_o ramown.txt] w]
    foreach k [lsort [array names ::ro_m]] {
        lassign [split $k ,] a c
        puts $f [format "R %04X %s %d %04X" $a $c $::ro_m($k) $::ro_mp($k)]
    }
    foreach k [lsort [array names ::ro_n]] {
        lassign [split $k ,] a c
        puts $f [format "%04X %s %d %04X" $a $c $::ro_n($k) $::ro_pc($k)]
    }
    close $f
}
debug set_watchpoint write_mem {0xC000 0xF37F} {} ro_w
if {[info exists ::ro_rd]} { debug set_watchpoint read_mem $::ro_rd {} ro_r }
if {[info procs ro_done0] ne ""} { rename ro_done0 "" }       ;# (an earlier run's, in a queue: bn2.tcl defines bn_done anew)
rename bn_done ro_done0
proc bn_done {} { ro_out; ro_done0 }
