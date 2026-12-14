# tools/v9k/m2y/m2y_clr.tcl (m2y, 2026-12-13): map 1's tenant of the tile cache's RAM, the stage's clear (clr_ev, clr_vt,
# clr_vl: tc_slot+43-52, D12Bh-D134h; msx/far2.asm x_ed_clr) and ED-209's object (EDO, tc_slot+0-62). On every machine
# made from m2y_clr_on on (openMSX's `machine NAME`, as tools/v9k/m2h/m2h_cov.tcl), a write watch on tc_slot+0-63
# (D100h-D13Fh): every write there by tc_get (msx/tiles.asm) or FAR5's bk_slot, and every write into D12Bh-D134h by any
# writer, one a line: "W course time st_map ED_PH addr value PC bank F|o" (F: tc_get's or bk_slot's).
#   m2y_clr_on OUT PRE    PRE: the build's prefix (its labels)
proc m2y_clr_on {out pre} {
    set ::m2y_co [open $out w]
    set ::m2y_ctg0 [m2a_lab $pre.labels tc_get]
    set ::m2y_ctg1 [m2a_lab $pre.labels tc_load]
    set ::m2y_cbk0 [m2a_lab $pre.far5.labels bk_slot]
    set ::m2y_cf5 [m2a_lab $pre.far5.labels FAR5_BANK]
    set ::m2y_ced [m2a_lab $pre.labels ED_PH]
    set ::m2y_csm [m2a_lab $pre.labels st_map]
    set ::m2y_ck 0
    if {[lsearch -exact [trace info execution machine] {leave m2y_clrm}] < 0} { trace add execution machine leave m2y_clrm }
}
proc m2y_clrm {cmd code result op} {
    if {[llength $cmd] < 2 || $code != 0} { return }
    incr ::m2y_ck
    puts $::m2y_co "M $::m2y_ck [lindex $cmd 1]"
    flush $::m2y_co
    debug set_watchpoint write_mem {0xD100 0xD13F} {} m2y_clrw
}
proc m2y_clrw {} {
    set a $::wp_last_address
    set pc [reg PC]
    set b -1
    if {$pc >= 0xA000 && [info exists ::m2a_cur(5)]} { set b $::m2a_cur(5) } elseif {$pc >= 0x8000 && [info exists ::m2a_cur(4)]} { set b $::m2a_cur(4) }
    set f [expr {($pc >= $::m2y_ctg0 && $pc < $::m2y_ctg1) || ($b == $::m2y_cf5 && $pc >= $::m2y_cbk0 && $pc < $::m2y_cbk0 + 40)}]
    if {!$f && ($a < 0xD12B || $a > 0xD134)} { return }
    puts $::m2y_co [format "W %d %.4f %d %d %04X %02X %04X %d %s" $::m2y_ck [machine_info time] [peek $::m2y_csm] [peek $::m2y_ced] \
        $a $::wp_last_value $pc $b [expr {$f ? "F" : "o"}]]
}
