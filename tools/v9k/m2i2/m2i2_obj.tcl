# tools/v9k/m2i2/m2i2_obj.tcl (m2i2, 2026-12-13): map 2's objects that FAR33's d3_scl2 draws (msx/v9k/v9draw.asm ds_tk,
# ds_sol, ds_w2, ds_help), for tools/v9k/m2i2/m2i2_objchk.py. Source it after tools/v9k/m2i/m2i_obj.tcl (it needs m2k's
# ::m2k_n and m2i's m2i_osr), with ::m2i2_at {JT_ER TK_RET} (far31's jt_er; FAR33's return after dtk3's call M2OS+3) and
# ::m2i2_ram {ax16 camxw tk_fl cr_tk}. Armed with m2k's hooks at round 2's first tick.
# OUT/m2i2_e.txt:
#   "E n N p P hl HL x X y Y"  each record FAR33 draws through page 0's ent_rec (jt_er: the solids, the bars, the ITEM
#                               marker, weapon 2's shot, the HELP bubble, ds_boom's explosion): N the round's tick (m2k's
#                               n), P v9_npic, HL its ENTAB number, X, Y the anchor's world place (ax16 + camxw, ay16 +
#                               camyw)
#   "K n N pc PC v V"           a write of tk_fl (the taker's flash latch)
if {![info exists ::m2i2_at]} { set ::m2i2_at {0x0145 0xB54A} }
if {![info exists ::m2i2_ram]} { set ::m2i2_ram {0x3917 0x3911 0xE6F9 0xD64C} }
set ::m2i2_buf {}
proc m2i2_w16 {a} { expr {[peek $a] | ([peek [expr {$a + 1}]] << 8)} }
proc m2i2_s16 {v} { expr {$v >= 32768 ? $v - 65536 : $v} }
proc m2i2_put {line} {
    lappend ::m2i2_buf $line
    if {[llength $::m2i2_buf] >= 200} { m2i2_flush }
}
proc m2i2_flush {} {
    if {![llength $::m2i2_buf]} return
    set f [open ${::m2k_out}m2i2_e.txt a]
    puts $f [join $::m2i2_buf "\n"]
    close $f
    set ::m2i2_buf {}
}
proc m2i2_er {} {
    if {[peek 0xE2DA] != 2} return
    lassign $::m2i2_ram ax cx
    set x [expr {[m2i2_s16 [m2i2_w16 $ax]] + [m2i2_w16 $cx]}]
    set y [expr {[m2i2_s16 [m2i2_w16 [expr {$ax + 2}]]] + [m2i2_w16 [expr {$cx + 2}]]}]
    m2i2_put "E n $::m2k_n p [m2i2_w16 0x3902] hl [reg hl] x $x y $y"
}
proc m2i2_kw {} {
    m2i2_put "K n $::m2k_n pc [format %04X [reg pc]] v [peek [lindex $::m2i2_ram 2]]"
}
if {[info procs m2i2_arm0] eq ""} { rename m2k_arm m2i2_arm0 }
proc m2k_arm {} {
    m2i2_arm0
    debug set_bp [lindex $::m2i2_at 0] {} m2i2_er
    debug set_bp [lindex $::m2i2_at 1] "\[peek 0xF241\] == 59" m2i_osr
    debug set_watchpoint write_mem [lindex $::m2i2_ram 2] {} m2i2_kw
}
if {[info procs m2i2_fin0] eq ""} { rename m2c_fin m2i2_fin0 }
proc m2c_fin {args} { m2i2_flush; uplevel 1 [list m2i2_fin0 {*}$args] }
# (m2i2) extra dumps at the round's ticks in ::m2i2_dumpat (named qNNNNN; m2k_hooks.tcl's pNNNNN every ::m2k_every)
if {![info exists ::m2i2_dumpat]} { set ::m2i2_dumpat {} }
if {[info procs m2i2_hook0] eq ""} { rename m2k_hook m2i2_hook0 }
proc m2k_hook {} {
    m2i2_hook0
    if {![info exists ::m2a_lab2t] || [peek $::rg_label(st_map)] != 2} return
    set i [lsearch -exact $::m2i2_dumpat $::m2k_n]
    if {$i >= 0} {
        set ::m2i2_dumpat [lreplace $::m2i2_dumpat $i $i]
        if {$::m2k_n % $::m2k_every != 0} { m2k_dump q[format %05d $::m2k_n] }
    }
}
