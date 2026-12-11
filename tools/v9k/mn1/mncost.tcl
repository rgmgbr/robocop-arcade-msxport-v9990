# tools/v9k/mn1/mncost.tcl (MN1, 2026-12-11): the OPL4 monitor's cost per sound tick in a test build: from opl_tick's
# call of FAR16 (msx/opl4/player.asm, its first instruction) to its return, in emulated time (the interrupts that run
# meanwhile count too), FS-A1GT + gfx9000 + moonsound, seed 41, FZ2's walk keys (tools/v9k/k4f/k4f_go.tcl k4f_keys),
# 100 s: OUT/mcost.txt, pairs "microseconds start".
#   set ::mn_base build/rom/game_v9k_test38; set ::mn_out OUT; source tools/v9k/mn1/mncost.tcl
# Test ROM 38's first build: 131 us a tick (median), 1.4-2.0 % of the R800 (10-26 s, 26-100 s); the second (a phrase's
# check only while one plays, a field every 8 ticks): 62 us, 0.8-1.2 %.
set ::mc_dir [file dirname [file normalize [info script]]]
source [file join $::mc_dir .. .. openmsx_game.tcl]
source [file join $::mc_dir .. k4f k4f_go.tcl]
proc mc_lab {file name} {
    set f [open $file r]; set d [read $f]; close $f
    if {![regexp -line "^$name:\\s+equ \\\$(\[0-9a-fA-F\]+)" $d -> h]} { error "$name not in $file" }
    return [expr {"0x$h"}]
}
set ::mc_a0 [mc_lab $::mn_base.snd.labels opl_tick]
set ::mc_a1 [expr {$::mc_a0 + 8}]
set f [open $::mn_base.snd.bin rb]; fconfigure $f -translation binary; seek $f [expr {$::mc_a0 - 0x8000}]
set ::mc_s0 [read $f 8]; set ::mc_s1 [read $f 8]; close $f
binary scan $::mc_s0 H* h
if {![string match 3e??21????cd* $h]} { error "opl_tick does not start with ld a,n; ld hl,nn; call nn (not a test build?): $h" }
set ::mc_t0 0; set ::mc_l {}
proc mc_a {} { set ::mc_t0 [machine_info time] }
proc mc_b {} { if {$::mc_t0 > 0} { lappend ::mc_l [format %.1f [expr {([machine_info time] - $::mc_t0) * 1e6}]] [format %.3f $::mc_t0]; set ::mc_t0 0 } }
proc mc_go {} {
    rg_ram_random 41
    rg_keys [k4f_keys 100 walk]
    debug set_bp $::mc_a0 {[debug read_block memory $::mc_a0 8] eq $::mc_s0} mc_a
    debug set_bp $::mc_a1 {[debug read_block memory $::mc_a1 8] eq $::mc_s1} mc_b
    after time 100 mc_end
}
proc mc_end {} {
    set ::pause on
    file mkdir $::mn_out
    set f [open $::mn_out/mcost.txt w]; puts $f $::mc_l; close $f
}
rg_fresh Panasonic_FS-A1GT+gfx9000+moonsound $::mn_base.rom mc_go
