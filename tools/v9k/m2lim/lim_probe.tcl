# tools/v9k/m2lim/lim_probe.tcl (m2lim, 2026-12-18): map 2's enemy bullets, for the lines over 16 of the van's fight and
# the street. Source it after a lane's harness (k4f_arm defined), with ::lim_on 1 and ::lim_pre (the build's prefix, for
# its FAR8 labels); it arms at each course's k4f_arm. Breakpoints in the build's own code:
#   msx/bullets.asm ebf2 + 3 (eb_fire's record taken, past its pops: A the direction, C the type, HL x, DE y, IX the record)
#   msx/far8.asm m2lim's rule, when the build has it (ml_hold: a bullet of this tick held; ml_let: a held one let in;
#   ml_drop: a held one dropped at the cap; ml_full: one of this tick dropped, ML_HN waiting; FAR8 at A000h), or
#   (m2fin) msx/far12.asm's, the same labels with FAR12 at A000h
# Writes OUT/lim_probe.txt (OUT the course's folder, ::v9r_out); m the m2c pilot's tick (m2c_log's T lines; -1 when off):
#   "F m slot type dir x y rec ret"   a bullet made (slot: cur_slot, the shooter's working slot; rec: its eb_tab record 0-19;
#                                     ret: the return address on the stack, eb_fire's caller)
#   "H m rec type dir x y"            a bullet held (its record emptied, its copy waiting)
#   "L m rec type dir x y wait"       a held bullet let in (wait: the ticks it waited)
#   "D m type dir x y wait"           a held bullet dropped at the cap
#   "X m rec type dir x y"            a bullet of this tick dropped (no room, ML_HN already waiting)
#   "E m"                             the course's end (m2c_fin)
if {[info procs lim_arm0] eq ""} { rename k4f_arm lim_arm0 }
proc k4f_arm {} { lim_arm0; if {[info exists ::lim_on] && $::lim_on} { lim_arm } }
if {[info procs lim_fin0] eq ""} { rename m2c_fin lim_fin0 }
proc m2c_fin {} {
    if {[info exists ::lim_out] && [info exists ::lim_buf]} { lim_put "E [lim_m]"; lim_put [lim_z]; lim_flush }
    lim_fin0
}
# (the by-play courses, DGO: no m2c_fin; the harness's v9r_end flushes)
if {[info procs lim_v9e0] eq "" && [info procs v9r_end] ne ""} {
    rename v9r_end lim_v9e0
    proc v9r_end {args} {
        if {[info exists ::lim_out] && [info exists ::lim_buf]} { lim_put "E [lim_m]"; lim_flush }
        lim_v9e0 {*}$args
    }
}
# (the course's end: the street's queue count and the records apart, msx/v9k/v9gate.asm gbl_all's look)
proc lim_z {} {
    set ap {}
    for {set i 0} {$i < 7} {incr i} { lappend ap [peek [expr {$::rg_label(sp_ap) + $i}]] }
    set wn [expr {[info exists ::lim_wn] ? $::lim_wn : -1}]
    return "Z [lim_m] sp_q [peek $::rg_label(sp_q)] sp_ap $ap ed_ph [peek $::rg_label(ED_PH)] sl0 [peek $::rg_label(sl_blk)] [format %02X [peek [expr {$::rg_label(sl_blk) + 1}]]] foreign_writes $wn"
}
proc lim_lab {path name} {
    set f [open $path r]
    set d [read $f]
    close $f
    if {![regexp -line "^${name}:\\s+equ\\s+\\\$(\[0-9a-fA-F\]+)" $d -> hex]} { return -1 }
    return [expr {"0x$hex"}]
}
proc lim_arm {} {
    if {[info exists ::lim_out] && [info exists ::lim_buf]} { lim_flush }
    set ::lim_out [file join $::v9r_out lim_probe.txt]
    file delete $::lim_out
    set ::lim_buf {}
    if {[info exists ::m2c_on] && $::m2c_on && [info exists ::m2c_cfg]} { set pre [lindex $::m2c_cfg 0] } else { set pre $::lim_pre }
    set ::lim_eb $::rg_label(eb_tab)
    debug set_bp [expr {$::rg_label(ebf2) + 3}] {} lim_fire
    set b8 [lim_lab $pre.far8.labels FAR8_BANK]
    # (m2fin) the rule in FAR12 (msx/far12.asm ml_tick), m2lim's in FAR8: each label where the build has it
    foreach {lab p} {ml_hold lim_hold ml_let lim_let ml_drop lim_drop ml_full lim_full} {
        foreach f {far8 far12} {
            set a [lim_lab $pre.$f.labels $lab]
            if {$a < 0} continue
            set bk [lim_lab $pre.$f.labels [string toupper $f]_BANK]
            debug set_bp $a "\[info exists ::m2a_cur(5)\] && \$::m2a_cur(5) == $bk" $p
            break
        }
    }
    # (::lim_wwatch 1: every write to the rule's RAM, ML_NH .. ML_H's end, by code other than FAR8's ml_vb .. ml_rm)
    set ::lim_w0 [lim_lab $pre.far8.labels ml_vb]
    set ::lim_w1 [lim_lab $pre.far8.labels ml_rm]
    set ::lim_b8 $b8
    set ::lim_wn 0
    set m0 [lim_lab $pre.far8.labels ML_NH]
    if {[info exists ::lim_wwatch] && $::lim_wwatch && $m0 >= 0 && $::lim_w0 >= 0} {
        set m1 [expr {[lim_lab $pre.far8.labels ML_H] + [lim_lab $pre.far8.labels ML_HN] * [lim_lab $pre.far8.labels ML_HL] - 1}]
        debug set_watchpoint write_mem [list $m0 $m1] {} lim_wr
    }
}
proc lim_wr {} {
    if {![lim_on2]} return
    set pc [reg pc]
    if {[info exists ::m2a_cur(5)] && $::m2a_cur(5) == $::lim_b8 && $pc >= $::lim_w0 && $pc <= $::lim_w1 + 8} return
    incr ::lim_wn
    if {$::lim_wn <= 40} { lim_put [format "W %d %04X %04X %d" [lim_m] $pc $::wp_last_address [expr {[info exists ::m2a_cur(5)] ? $::m2a_cur(5) : -1}]] }
}
proc lim_m {} {
    if {[info exists ::m2c_on] && $::m2c_on && [info exists ::m2c_go] && $::m2c_go} { return $::m2c_nt }
    return -1
}
proc lim_on2 {} { expr {[peek $::rg_label(st_map)] == 2} }
proc lim_s16 {v} { expr {$v >= 32768 ? $v - 65536 : $v} }
proc lim_fire {} {
    if {![lim_on2]} return
    set ix [reg ix]
    set sp [reg sp]
    set ret [expr {[peek $sp] | ([peek [expr {$sp + 1}]] << 8)}]
    lim_put [format "F %d %d %d %d %d %d %d %04X" [lim_m] [peek $::rg_label(cur_slot)] [expr {[reg bc] & 255}] \
        [expr {([reg af] >> 8) & 255}] [lim_s16 [reg hl]] [lim_s16 [reg de]] [expr {($ix - $::lim_eb) / 16}] $ret]
}
# (m2lim's rule: IX -> the record or the held copy, laid out as eb_tab's: +0 type, +1 direction, +3 x, +6 y; A = the wait)
proc lim_rec {ix} {
    set t [peek $ix]
    set d [peek [expr {$ix + 1}]]
    set x [lim_s16 [expr {[peek [expr {$ix + 3}]] | ([peek [expr {$ix + 4}]] << 8)}]]
    set y [lim_s16 [expr {[peek [expr {$ix + 6}]] | ([peek [expr {$ix + 7}]] << 8)}]]
    return "$t $d $x $y"
}
proc lim_hold {} { lim_put "H [lim_m] [expr {([reg ix] - $::lim_eb) / 16}] [lim_rec [reg ix]]" }
proc lim_let {} { lim_put "L [lim_m] [expr {([reg ix] - $::lim_eb) / 16}] [lim_rec [reg iy]] [expr {([reg af] >> 8) & 255}]" }
proc lim_drop {} { lim_put "D [lim_m] [lim_rec [reg iy]] [expr {([reg af] >> 8) & 255}]" }
proc lim_full {} { lim_put "X [lim_m] [expr {([reg ix] - $::lim_eb) / 16}] [lim_rec [reg ix]]" }
proc lim_put {line} {
    lappend ::lim_buf $line
    if {[llength $::lim_buf] >= 50} { lim_flush }
}
proc lim_flush {} {
    if {![llength $::lim_buf]} return
    set f [open $::lim_out a]
    puts $f [join $::lim_buf \n]
    close $f
    set ::lim_buf {}
}
