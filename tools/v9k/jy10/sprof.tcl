# tools/v9k/jy10/sprof.tcl (jy10, 2026-12-18): where the time goes on map 4, with who called whom: the CPU's place and its stack
# every ::sp_dt seconds between two moments of a run. Part of a ::bn_hook of tools/v9k/bn2/bn2.tcl. ::sp_w {NAME T0 T1 ...}.
# OUT/NAME.sprof: the RAM (C000h-FFFFh, page 1, the mapper's segments 9 and 15) as it stood at T0, then a record a sample: PC, SP, the banks at
# A000h and 8000h, page 0's segment (port 0FCh), ::sp_n bytes of the stack. Read by tools/v9k/jy10/sprof.py.
if {![info exists ::sp_dt]} { set ::sp_dt 0.0001 }
set ::sp_n 160
set ::sp_on 0
proc sp_s {} {
    if {!$::sp_on} return
    set sp [reg SP]
    set s [expr {[debug read ioports 0xFC] & 31}]
    puts -nonewline $::sp_f "[binary format ssccc [reg PC] $sp [peek $::rg_label(sh_a)] [peek $::rg_label(sh_8)] $s][debug read_block memory $sp $::sp_n]"
    after time $::sp_dt sp_s
}
proc sp_go {name} {
    set ::sp_f [open [file join $::bn_o $name.sprof] w]
    fconfigure $::sp_f -translation binary -buffering full -buffersize 262144
    puts -nonewline $::sp_f "SPR2[debug read_block memory 0xC000 0x4000][debug read_block memory 0x4000 0x4000][debug read_block {Main RAM} 0x24000 0x4000][debug read_block {Main RAM} 0x3C000 0x4000]"
    set ::sp_on 1
    sp_s
}
proc sp_end {} { set ::sp_on 0; close $::sp_f }
foreach {n a b} $::sp_w {
    after time [expr {$a - [machine_info time]}] [list sp_go $n]
    after time [expr {$b - [machine_info time]}] sp_end
}
