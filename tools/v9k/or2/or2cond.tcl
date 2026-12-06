# tools/v9k/or2/or2cond.tcl (OR2, 2026-12-06): a test ROM's attract from a fresh power-on on FS-A1GT + gfx9000 + moonsound
# under the real machines' conditions, one run a condition (a new machine each: openMSX's power-on), for
# tools/v9k/or2/or2cond.py.
# Usage: set ::or2_rom ROM; set ::or2_dir DIR; set ::or2_end SECONDS; set ::or2_q {{TAG RAM CHIP} ...}
#   RAM: - (openMSX's own power-on RAM); a byte in hex (every 64 KiB block of the Main RAM debuggable filled with it);
#        rN (tools/openmsx_game.tcl rg_ram_random N: every block, and the V9990's VRAM).
#   CHIP: - or a list, applied at 1.0 s (before the ROM's first snd_init), through the MoonSound's register debuggables
#        (a chip a previous program left, not reset): rnd (the FM's 512 registers at random, seed 5), key (every wave
#        slot keyed on at TL 0 with a ROM tone, every FM channel of both banks keyed on at full level), tst (the test
#        registers: wave 00h-01h, FM 01h and 101h at FFh), f8m (F8h 3Fh: the FM muted), f8v (F8h 09h, F9h 12h).
#   source tools/openmsx_game.tcl and this file; or2_start. DIR/ALLDONE at the end.
# DIR/or2.log, per run: RUN, DBG (the MoonSound's debuggables), NEW t v (each 105h write), MQ t v (mus_q, nonzero),
# FMS/WVS (the FM's and the wave part's data writes in each second from power-on), END (opl_on, op_fix, op_on, SND_RUN,
# V9_BUSY), FMR/WVR (the registers at the end, hex).
proc or2_log {s} { set f [open $::or2_dir/or2.log a]; puts $f $s; close $f }
proc or2_t {} { format %.4f [machine_info time] }
proc or2_start {} { file mkdir $::or2_dir; or2_next }
proc or2_next {} {
    if {![llength $::or2_q]} { set f [open $::or2_dir/ALLDONE w]; puts $f done; close $f; set ::pause on; return }
    set ::or2_q [lassign $::or2_q e]
    lassign $e ::or2_tag ::or2_ram ::or2_chip
    rg_fresh Panasonic_FS-A1GT+gfx9000+moonsound $::or2_rom or2_go
}
proc or2_dbg {pat} { foreach d [debug list] { if {[string match -nocase $pat $d]} { return $d } }; return "" }
proc or2_fill {b} {
    set blk [string repeat [binary format c $b] 65536]
    set size [debug size {Main RAM}]
    for {set a 0} {$a < $size} {incr a 65536} { debug write_block {Main RAM} $a $blk }
}
proc or2_go {} {
    if {[string match r* $::or2_ram]} { rg_ram_random [string range $::or2_ram 1 end] } elseif {$::or2_ram ne "-"} { or2_fill [expr {"0x$::or2_ram"}] }
    set ::or2_fmd [or2_dbg *moon*fm*reg*]; set ::or2_wvd [or2_dbg *moon*wave*reg*]
    or2_log "RUN $::or2_tag ram $::or2_ram chip {$::or2_chip} ramsize [debug size {Main RAM}]"
    set dl {}; foreach d [debug list] { if {[string match -nocase *moon* $d]} { lappend dl "$d:[debug size $d]" } }
    or2_log "DBG [join $dl { | }]"
    array unset ::or2_fm; array unset ::or2_wv; set ::or2_s2 -1; set ::or2_stopped 0
    debug set_watchpoint write_io 0xC5 {} {incr ::or2_fm([expr {int([machine_info time])}])}
    debug set_watchpoint write_io 0xC6 {} {set ::or2_s2 $::wp_last_value}
    debug set_watchpoint write_io 0xC7 {} {incr ::or2_fm([expr {int([machine_info time])}]); if {$::or2_s2 == 5} { or2_log "NEW [or2_t] [format %02X $::wp_last_value]" }}
    debug set_watchpoint write_io 0x7F {} {incr ::or2_wv([expr {int([machine_info time])}])}
    debug set_watchpoint write_mem 0xF242 {} {if {$::wp_last_value} { or2_log "MQ [or2_t] [format %02X $::wp_last_value]" }}
    if {$::or2_chip ne "-"} { after time 1.0 or2_chip }
    after time $::or2_end or2_stop
}
proc or2_w {d a v} { debug write $d $a $v }
proc or2_chip {} {
    set fm $::or2_fmd; set wv $::or2_wvd
    if {"rnd" in $::or2_chip} { expr {srand(5)}; for {set a 0} {$a < 512} {incr a} { or2_w $fm $a [expr {int(rand() * 256)}] } }
    if {"key" in $::or2_chip} {
        for {set s 0} {$s < 24} {incr s} {
            or2_w $wv [expr {0x20 + $s}] 0x00; or2_w $wv [expr {0x38 + $s}] 0x00; or2_w $wv [expr {0x08 + $s}] [expr {16 + 9 * $s}]
            or2_w $wv [expr {0x50 + $s}] 0x01; or2_w $wv [expr {0x68 + $s}] 0x80
        }
        foreach b {0 0x100} {
            for {set o 0} {$o < 0x16} {incr o} {
                or2_w $fm [expr {$b + 0x20 + $o}] 0x21; or2_w $fm [expr {$b + 0x40 + $o}] 0x00
                or2_w $fm [expr {$b + 0x60 + $o}] 0xF0; or2_w $fm [expr {$b + 0x80 + $o}] 0x0F
            }
            for {set c 0} {$c < 9} {incr c} {
                or2_w $fm [expr {$b + 0xC0 + $c}] 0x31; or2_w $fm [expr {$b + 0xA0 + $c}] 0x80; or2_w $fm [expr {$b + 0xB0 + $c}] 0x31
            }
        }
    }
    if {"tst" in $::or2_chip} { or2_w $wv 0 0xFF; or2_w $wv 1 0xFF; or2_w $fm 1 0xFF; or2_w $fm 0x101 0xFF }
    if {"f8m" in $::or2_chip} { or2_w $wv 0xF8 0x3F }
    if {"f8v" in $::or2_chip} { or2_w $wv 0xF8 0x09; or2_w $wv 0xF9 0x12 }
    binary scan [debug read_block $wv 0 256] H* w; binary scan [debug read_block $fm 0 512] H* f
    or2_log "SET [or2_t] WVR $w"; or2_log "SET [or2_t] FMR $f"
}
proc or2_stop {} {
    if {$::or2_stopped} return
    set ::or2_stopped 1
    set l {}; for {set s 0} {$s < $::or2_end} {incr s} { lappend l [expr {[info exists ::or2_fm($s)] ? $::or2_fm($s) : 0}] }
    or2_log "FMS $l"
    set l {}; for {set s 0} {$s < $::or2_end} {incr s} { lappend l [expr {[info exists ::or2_wv($s)] ? $::or2_wv($s) : 0}] }
    or2_log "WVS $l"
    or2_log "END [or2_t] opl_on [format %02X [peek 0xF24F]] op_fix [peek 0xF2CE] op_on [peek 0xF2C5] SND_RUN [peek 0xCE50] V9_BUSY [format %02X [peek 0xCE0F]] V9_HOLD [peek 0xCE05]"
    binary scan [debug read_block $::or2_wvd 0 256] H* w; binary scan [debug read_block $::or2_fmd 0 512] H* f
    or2_log "WVR $w"; or2_log "FMR $f"
    catch {foreach {n i} [debug watchpoint list] { debug watchpoint remove $n }}
    foreach line [split [after info] \n] { if {[string match {*or2_*} $line] && [regexp {^(after#[0-9]+):} $line -> id]} { catch {after cancel $id} } }
    after realtime 0.3 or2_next
}
