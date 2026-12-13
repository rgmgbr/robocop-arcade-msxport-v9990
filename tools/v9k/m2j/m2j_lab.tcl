# tools/v9k/m2j/m2j_lab.tcl (m2j, 2026-12-13): lab 62's switch on m2c's courses (msx/v9k/v9van.asm, tools/mkrom.py
# --lab 62: Way B's pace). In a session, after tools/v9k/m2c/m2c_pilot.tcl: source this file; cr2_seq [list [list KIND
# PRE OUT/] ...] DONE with the kinds below. At the van's arrival (ED_PH written 2) the lab's VRAM (layer B's lines
# 512-895, 50000h-5BFFFh) is checked for bytes already in use, then the canvas is switched on (LB_ON 5Ah at D296h, its
# set-up flag LB_ST 0) or left off; with ::m2j_dumps a whole V9990 frame is dumped (rg_dump9) 2, 6, 10, 14 and 20 s
# after the arrival. OUT/<course>/m2j_lab.txt: "V t n lab ON vram_nonzero N" and "D t n NAME" (the dumps).
#   m2jon / m2jons     m2c's m2clear (FS-A1GT, seed 41) / m2clears (FS-A1ST, seed 43) with the canvas on
#   m2joff / m2joffs   the same with the canvas off (the lab's code returns at its first test)
#   m2jvr              m2clear with no lab (any build) and one dump 2 s after the van's arrival (the VRAM's use)
set ::m2j_lab_on 0
set ::m2j_dumps 0
set ::m2j_dts {2 6 10 14 20}
set ::M2J_LB 0xD296
proc m2j_put {line} { set f [open [file join $::m2c_out m2j_lab.txt] a]; puts $f $line; close $f }
proc m2j_n {} { expr {[info exists ::m2c_nt] ? $::m2c_nt : -1} }
if {[info procs m2j_arm0] eq ""} { rename k4f_arm m2j_arm0 }
proc k4f_arm {} { m2j_arm0; if {[info exists ::m2c_on] && $::m2c_on} { m2j_arm } }
proc m2j_arm {} {
    set ::m2j_set 0
    debug set_watchpoint write_mem $::rg_label(ED_PH) {} m2j_edph
}
proc m2j_edph {} {
    if {($::wp_last_value & 255) != 2 || $::m2j_set} return
    set ::m2j_set 1
    binary scan [debug read_block "Sunrise GFX9000 VRAM" 0x50000 0xC000] c* l
    set nz 0
    foreach v $l { if {$v} { incr nz } }
    m2j_put [format "V %.4f %d lab %d vram_nonzero %d" [machine_info time] [m2j_n] $::m2j_lab_on $nz]
    if {$::m2j_lab_on} {
        debug write memory $::M2J_LB 0x5A
        debug write memory [expr {$::M2J_LB + 1}] 0
    }
    if {$::m2j_dumps} {
        foreach dt $::m2j_dts { after time $dt [list m2j_dump $dt] }
    }
}
proc m2j_dump {dt} {
    set name [format "m2j_d%02d" $dt]
    m2j_put [format "D %.4f %d %s" [machine_info time] [m2j_n] $name]
    rg_dump9 [file join $::m2c_out $name] - [m2j_n]
}
proc cr2_m2jon {pre o done} { set ::m2j_lab_on 1; set ::m2j_dumps 1; cr2_m2clear $pre $o $done }
proc cr2_m2jons {pre o done} { set ::m2j_lab_on 1; set ::m2j_dumps 0; cr2_m2clears $pre $o $done }
proc cr2_m2joff {pre o done} { set ::m2j_lab_on 0; set ::m2j_dumps 0; cr2_m2clear $pre $o $done }
proc cr2_m2jvr {pre o done} { set ::m2j_lab_on 0; set ::m2j_dumps 1; set ::m2j_dts {2}; cr2_m2clear $pre $o $done }
proc cr2_m2joffs {pre o done} { set ::m2j_lab_on 0; set ::m2j_dumps 0; cr2_m2clears $pre $o $done }
