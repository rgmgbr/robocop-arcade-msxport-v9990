# tools/v9k/bn2/bnsame.tcl (bn2, 2026-12-18): what the V9990 holds at every V9958 frame, for two builds' runs compared
# line by line (bnsame.py): 6 ms after each write of vbl_count (well inside the V9990's picture, its blank's uploads done), "f T VRAM REGS PAL RAM" (its CRC-32s: the V9990's 512 KB, its registers,
# its palette, the RAM from C000h to F37Fh). Sourced by tools/v9k/bn2/bn2.tcl's ::bn_hook; OUT/bn_same.txt. ::bs_t0, ::bs_t1: from and to
# (seconds; 0 and the run's end). "m T LABEL" the marks: map 2's end (msx/v9k/v9flow.asm fl_go) and the V9990's other events' lines.
if {![info exists ::bs_t0]} { set ::bs_t0 0 }
if {![info exists ::bs_t1]} { set ::bs_t1 $::bn_end }
set ::bs_fh [open [file join $::bn_o bn_same.txt] w]
proc bs_crc {d} { format %08x [expr {[zlib crc32 $d] & 0xFFFFFFFF}] }
set ::bs_open 1
proc bs_fr {} {
    if {!$::bs_open} return
    set t [machine_info time]
    if {$t < $::bs_t0 || $t > $::bs_t1} return
    puts $::bs_fh [format "f %.6f %s %s %s %s" $t [bs_crc [debug read_block {Sunrise GFX9000 VRAM} 0 0x80000]] \
        [bs_crc [debug read_block {Sunrise GFX9000 regs} 0 64]] [bs_crc [debug read_block {Sunrise GFX9000 palette} 0 256]] \
        [bs_crc [debug read_block memory 0xC000 0x3380]]]
}
proc bs_mark {l} { puts $::bs_fh [format "m %.6f %s" [machine_info time] $l] }
debug set_watchpoint write_mem $::rg_label(vbl_count) {} {after time 0.006 bs_fr}
bn_bp 34 fl_go {bs_mark fl_go}
bn_bp 34 fl_rs {bs_mark fl_rs}
after time [expr {$::bn_end - 0.02}] {set ::bs_open 0; close $::bs_fh}
