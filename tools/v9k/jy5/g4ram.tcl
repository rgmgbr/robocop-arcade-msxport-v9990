# tools/v9k/jy5/g4ram.tcl (jy5, 2026-12-18): who else touches map 4's own code in page 1's RAM copy (msx/v9k/v9gate4.asm J4_AT, G4_AT:
# rooms of routines that this edition never runs). Sourced after r4crowd.tcl by a run's hook; in OUT/r4_log.txt: "GW PC ADDR V" a
# write there once the round runs, "GR PC ADDR V" a read by code outside them (each PC once; they run by calls from outside, whose
# first fetch is at their own PC). Told and harmless: FAR36's write of J4_LX, and the renderer's reads (PC under 4000h) of what it maps
# in page 1 itself. The gate's loops lay first in RAM that step jy7's box uses, with a byte at CG_HLD, which
# msx/lift_far.asm reads on every map: the lift stood still. This probe found both.
array unset ::g4s
proc g4_seen {w} {
    if {![r5_in]} return
    set p [reg pc]
    if {$w eq "GR" && [g4_in $p]} return
    set k "$w[format %04X $p]"
    if {[info exists ::g4s($k)]} return
    set ::g4s($k) 1
    r4_put [format "%s %04X %04X %d" $w $p $::wp_last_address [peek $::wp_last_address]]
}
proc g4_in {p} { expr {($p >= $::g4a && $p < $::g4b) || ($p >= $::j4a && $p < $::j4b)} }
bn_labels 36
set ::g4a $::bl36(G4_AT)
set ::g4b [expr {$::g4a + $::bl36(g4_ime) - $::bl36(g4_img)}]
set ::j4a $::bl36(J4_AT)
set ::j4b [expr {$::j4a + $::bl36(j4_end) - $::bl36(j4_img)}]
foreach {a b} [list $::g4a $::g4b $::j4a $::j4b] {
    debug set_watchpoint write_mem [list $a [expr {$b - 1}]] {} {g4_seen GW}
    debug set_watchpoint read_mem [list $a [expr {$b - 1}]] "!\[g4_in \[reg pc\]\]" {g4_seen GR}
}
