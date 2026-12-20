# tools/v9k/fx58/drift.tcl (fx58, 2026-12-19): the two video chips out of step, as on a real machine, where each has its own clock. In openMSX
# the V9958's blank always stands at the same line of the V9990's picture, so nobody sees there what the sound's work at that blank does to the HUD's
# colours by lines. Part of a ::bn_hook of tools/v9k/bn2/bn2.tcl.
#   ::dr_lines N   the V9958's blank N lines later in the V9990's picture than openMSX has it (0 to 261), from the time ::dr_at on and to the run's end:
#                  the V9958 at 50 Hz (R#9 bit 1, the chip's alone: the game's copy stays) for as many frames as it takes, 313 lines each where the
#                  V9990's have 262
# OUT/drift.txt: "S t K" the frames at 50 Hz asked at t; "E t" the last of them; "P t line n" a sampled sound asked of the OPL4 (msx/opl4/oki.asm ok_cmd),
# the V9990's line then, the command. OUT/irqlong.txt is e8irq.tcl's (the line interrupts that waited over 100 us).
foreach {v d} {dr_lines 0 dr_at 20} { if {![info exists ::$v]} { set ::$v $d } }
set ::dr_f [open [file join $::bn_o drift.txt] w]
fconfigure $::dr_f -buffering line
set ::DR_LN [expr {1368.0 / 21477270.0}]
set ::dr_k 0
while {($::dr_k * 51 - $::dr_lines) % 262} { incr ::dr_k }
set ::dr_c -1
set ::dr_t0 0.0
proc dr_go {} {
    set ::dr_c -1
    if {$::dr_k} { set ::dr_bp [debug probe set_bp VDP.IRQvertical {[debug probe read VDP.IRQvertical]} dr_vbl] }
    set ::dr_vr 0
    set ::dr_cd [debug set_condition 1 dr_first]
}
proc dr_vbl {} {                        ;# (each change holds from the next frame on)
    set r9 [debug read {VDP regs} 9]
    if {$::dr_c < 0} {
        set ::dr_c $::dr_k
        debug write {VDP regs} 9 [expr {$r9 | 2}]
        puts $::dr_f [format "S %.5f %d" [machine_info time] $::dr_k]
    } elseif {[incr ::dr_c -1] == 0} {
        debug write {VDP regs} 9 [expr {$r9 & ~2}]
        debug probe remove_bp $::dr_bp
        puts $::dr_f [format "E %.5f" [machine_info time]]
    }
}
proc dr_first {} {                      ;# the V9990's line 0: its VR falls (tools/v9k/jy4/burst.tcl)
    set vr [expr {[debug read ioports 0x65] & 0x40}]
    if {$::dr_vr && !$vr} { debug remove_condition $::dr_cd; set ::dr_t0 [machine_info time] }
    set ::dr_vr $vr
}
proc dr_line {} {
    set n [expr {([machine_info time] - $::dr_t0) / $::DR_LN}]
    expr {$n - 262 * int(floor($n / 262))}
}
after time [expr {$::dr_at - [machine_info time]}] dr_go
set f [open $::bn_n.snd.labels]
regexp -line {^ok_cmd:\s+equ\s+\$([0-9a-fA-F]+)} [read $f] -> ::dr_ok
close $f
debug set_bp 0x$::dr_ok "\[peek $::rg_label(st_map)\] == $::ir_map && \$::dr_t0 > 0" {
    if {[reg C] >= 0x3E && [reg C] < 0x50} { puts $::dr_f [format "P %.5f %.1f %02X" [machine_info time] [dr_line] [reg C]] }
}
