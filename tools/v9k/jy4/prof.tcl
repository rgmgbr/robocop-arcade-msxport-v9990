# tools/v9k/jy4/prof.tcl (jy4, 2026-12-18): where the time goes on map 4: the CPU's place every 50 us between two moments of a run.
# Part of a ::bn_hook of tools/v9k/bn2/bn2.tcl. ::pr_w {NAME T0 T1 ...}: OUT/NAME.prof, a line a place: "PC BANK COUNT" (BANK: sh_a for
# A000h-BFFFh, sh_8 for 8000h-9FFFh, p0 and p1 the segments shown in pages 0 and 1, ram from C000h). Read by tools/v9k/jy4/prof.py.
set ::pr_on 0
proc pr_s {} {
    if {!$::pr_on} return
    set pc [reg PC]
    if {$pc >= 0xC000} { set b ram } elseif {$pc >= 0xA000} { set b [peek $::rg_label(sh_a)]
    } elseif {$pc >= 0x8000} { set b [peek $::rg_label(sh_8)] } elseif {$pc >= 0x4000} { set b p1
    } else { set b "p0" }
    incr ::pr_c([format "%04X %s" $pc $b])
    after time 0.00005 pr_s
}
proc pr_go {} { array unset ::pr_c; set ::pr_on 1; pr_s }
proc pr_end {name} {
    set ::pr_on 0
    set f [open [file join $::bn_o $name.prof] w]
    foreach k [lsort [array names ::pr_c]] { puts $f "$k $::pr_c($k)" }
    close $f
}
foreach {n a b} $::pr_w {
    after time [expr {$a - [machine_info time]}] pr_go
    after time [expr {$b - [machine_info time]}] [list pr_end $n]
}
