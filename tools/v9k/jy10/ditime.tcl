# tools/v9k/jy10/ditime.tcl (jy10, 2026-12-18): how long round 4's page switches keep the interrupts off (the brief: some 20 us at most with the
# display on). Part of a ::bn_hook of tools/v9k/bn2/bn2.tcl beside the pilot. Each stretch of msx/v9k/v9gate4.asm's t4_img that starts with a DI
# and ends with an EI outside the interrupt: from the DI's start to the EI's, by the machine's clock. OUT/ditime.txt: per stretch how many, the
# mean and the most, in us.
set di_f [open $::bn_n.far36.labels]
foreach di_l [split [read $di_f] "\n"] {
    if {[regexp {^(t4_15|t4_09|t4_w|t4p1):\s+equ\s+\$([0-9a-f]+)} $di_l - n a]} { set ::rg_label($n) [expr 0x$a] }
}
close $di_f
foreach {n at to} {t4_15 0 11 t4_09 0 11 t4_w 2 6 t4p1 2 10} {
    set a [expr {$::rg_label($n) + $at}]; set b [expr {$::rg_label($n) + $to}]
    set ::di_n($n) 0; set ::di_s($n) 0.0; set ::di_m($n) 0.0; set ::di_t($n) 0.0
    debug set_bp $a {[peek $::rg_label(st_map)] == 4} "if {\[peek $a\] != 0xF3 || \[peek $b\] != 0xFB} {error {no DI or EI at $n}}; set ::di_t($n) \[machine_info time\]"
    debug set_bp $b {[peek $::rg_label(st_map)] == 4} "di_e $n"
}
proc di_e {n} {
    set d [expr {([machine_info time] - $::di_t($n)) * 1e6}]
    incr ::di_n($n); set ::di_s($n) [expr {$::di_s($n) + $d}]
    if {$d > $::di_m($n)} { set ::di_m($n) $d }
}
after time [expr {$::bn_end - 0.2 - [machine_info time]}] {
    set f [open [file join $::bn_o ditime.txt] w]
    foreach n {t4_15 t4_09 t4_w t4p1} { puts $f [format "%-6s %7d times, mean %5.1f us, most %5.1f us" $n $::di_n($n) [expr {$::di_n($n) ? $::di_s($n) / $::di_n($n) : 0}] $::di_m($n)] }
    close $f
}
