# tools/v9k/jy5/r4nogate.tcl (jy5, 2026-12-18): map 4 with its crowd gate open (everyone comes at once, as the arcade), for comparison:
# the gate's way in (msx/v9k/v9gate4.asm J4_GH, in the RAM copy of page 1) becomes SCF, RET. Sourced after r4pics.tcl.
proc rn_go {} {
    set a $::bl36(J4_GH)
    if {[peek $::rg_label(st_map)] == 4 && [peek $a] == 0xE5} { poke $a 0x37; poke [expr {$a + 1}] 0xC9; r4_put "Q 0 gate open" }
    after time 0.03 rn_go
}
after time 0.03 rn_go
