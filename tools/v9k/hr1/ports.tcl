# tools/v9k/hr1/ports.tcl (HR1, 2026-12-20): which I/O ports each round uses besides the V9990's (60h-6Fh), the V9958's (98h-9Bh) and the OPL4's (7Eh, 7Fh, C4h-C7h),
# which steps hv1 and hs1 hold to map 1: a port, or a direction, that map 1 never uses is one no real machine has shown right. Source it in ::bn_hook:
#   ... set ::bn_hook {source tools/v9k/hr1/ports.tcl; pt_on; after time END-1 {pt_dump FILE}}
array unset ::pt_c
proc pt {d} {
    if {[machine_info time] < 5} return
    set k "[peek $::rg_label(st_round)] $d [format %02X [expr {$::wp_last_address & 255}]]"
    if {![info exists ::pt_c($k)]} { set ::pt_c($k) 0; set ::pt_f($k) "[format %04X [reg PC]] bank [format %02X [peek $::rg_label(sh_a)]] v [expr {[info exists ::wp_last_value] ? [format %02X $::wp_last_value] : "--"}]" }
    incr ::pt_c($k)
}
proc pt_on {} {
    foreach r {{0x00 0x5F} {0x70 0x7D} {0x80 0x97} {0x9C 0xA7} {0xA9 0xC3} {0xC8 0xFF}} {
        debug set_watchpoint write_io $r {} {pt w}
        debug set_watchpoint read_io $r {} {pt r}
    }
}
proc pt_dump {file} { set f [open $file w]; foreach k [lsort [array names ::pt_c]] { puts $f "$k $::pt_c($k) $::pt_f($k)" }; close $f }
