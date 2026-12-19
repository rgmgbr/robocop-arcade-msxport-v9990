# tools/v9k/jy10/tickst.tcl (jy10, 2026-12-18): the logic's whole state at every tick of round 4, with the ticks to a picture held, so that two
# ROMs that differ in speed alone can be compared tick by tick (tools/v9k/jy10/tickcmp.py). Part of a ::bn_hook of tools/v9k/bn2/bn2.tcl,
# beside the pilot (tools/v9k/jy2/r4pilot.tcl), whose keys go by the tick.
#   ::ts_hold N   the ticks to a picture (default 2); 0: not held
# OUT/ticks.bin, a record a tick, at gun_ask (near the tick's end, page 0 as the tick sees it): "TKS1", the tick's number (int), the length
# of what follows packed (int), then, zlib: C000h-FFFFh, 0000h-00FFh, 3FC0h-3FFFh.
if {![info exists ::ts_hold]} { set ::ts_hold 2 }
set ::ts_n 0
set ::ts_f [open [file join $::bn_o ticks.bin] w]
fconfigure $::ts_f -translation binary -buffering full -buffersize 262144
proc ts_rec {} {
    incr ::ts_n
    set d [zlib compress "[debug read_block memory 0xC000 0x4000][debug read_block memory 0 256][debug read_block memory 0x3FC0 64]" 1]
    puts -nonewline $::ts_f "TKS1[binary format ii $::ts_n [string length $d]]$d"
}
debug set_bp $::rg_label(gun_ask) {[peek $::rg_label(st_map)] == 4} ts_rec
if {$::ts_hold} {                      ;# main: wait_tick, cad_set, then tick: the picture's ticks as held
    debug set_bp [expr {$::rg_label(main) + 6}] {[peek $::rg_label(st_map)] == 4} {poke $::rg_label(tk_left) $::ts_hold}
}
after time [expr {$::bn_end - 0.2 - [machine_info time]}] {close $::ts_f; set ::ts_f [open /dev/null w]}
