# tools/v9k/m2j4/m2j4_lab.tcl (m2j4, 2026-12-13): the true raster of a dumped frame, and dumps at every MAME m2n
# snapshot tick of the van's arena (source after tools/v9k/m2c/m2c_pilot.tcl and tools/v9k/m2j3/m2j3_lab.tcl, in a
# session of its own).
#
# - m2j3_lab's dumps at MAME m2n's ticks, matched from the round's own events (T: ED_PH 1, m2n's 1194; D: the van's energy
#   0, m2n's 1644; S: the door 1, m2n's 1724; C: ED_PH 3, m2n's 2082), here at every 20-tick snapshot of m2n from T + 6
#   to 2340 (::m2j4_every, default 20; each tick from the event before it).
# - Each rg_dump9 frame (tools/openmsx_game.tcl: the VRAM at a VI's exit, the bands to the next VI) also writes
#   PREFIX.v9pw: "base TIME 256 numbers" the palette at the frame's VI's entry, "vi0 ENTRY" that VI, "hi LINE ENTRY EXIT"
#   each V9990 line interrupt of the frame (machine times), "vi ENTRY" the next VI's entry, and "w TIME PTR VALUE" every
#   write to the palette port (61h) in between: R#14 as the watchpoint reads it, past the byte (the byte's own address
#   is the one before: R, G, B, then the next entry's R), and the byte. The record starts at the VI's entry, not its
#   exit: a VI's work may run on past the next line interrupts (t01500, t01520: past 227 and 32). openMSX
#   applies a palette write where the beam is when it is made (its V9990 renderer syncs to the write's time), so
#   tools/v9k/m2j4/m2j4_raster.py renders the frame with each line's own palette from these times. The watchpoint is
#   set only for a dump's frame (from its VI's entry to the next VI's entry).
if {[info exists ::m2j4_on]} return
set ::m2j4_on 1
if {![info exists ::m2j4_every]} { set ::m2j4_every 20 }
proc m2j4_range {a b} { set out {}; for {set m $a} {$m <= $b} {incr m $::m2j4_every} { lappend out $m }; return $out }
set ::m2j3_T [m2j4_range 1200 1640]
set ::m2j3_D [m2j4_range 1660 1720]
set ::m2j3_S [m2j4_range 1740 2080]
set ::m2j3_C [m2j4_range 2100 2340]
set ::m2j4_pwl {}
set ::m2j4_base {}
proc m2j4_rec {} {
    set ::m2j4_base [list [machine_info time] [rg_bytes {Sunrise GFX9000 palette} 0 256]]
    set ::m2j4_pwl {}
    if {![info exists ::m2j4_wp] || $::m2j4_wp eq ""} { set ::m2j4_wp [debug set_watchpoint write_io 0x61 {} m2j4_pw] }
}
proc m2j4_pw {} {
    if {![info exists ::v9b_st] || $::v9b_st eq "wait"} return
    lappend ::m2j4_pwl [list [machine_info time] [debug read {Sunrise GFX9000 regs} 14] [expr {$::wp_last_value & 255}]]
}
if {[info procs m2j4_in0] eq ""} { rename v9b_in m2j4_in0 }
proc v9b_in {} {
    set st0 [expr {[info exists ::v9b_st] ? $::v9b_st : ""}]
    m2j4_in0
    if {$st0 eq "wait" && $::v9b_st eq "vi"} { m2j4_rec }
}
if {[info procs m2j4_write0] eq ""} { rename v9b_write m2j4_write0 }
proc v9b_write {} {
    lassign [lindex $::v9b_q 0] prefix frame tick
    set f [open $prefix.v9pw w]
    if {[llength $::m2j4_base] == 2} { puts $f [format "base %.9f %s" [lindex $::m2j4_base 0] [lindex $::m2j4_base 1]] }
    puts $f [format "vi0 %.9f" $::v9b_vi]
    foreach h $::v9b_hi {
        lassign $h il t pal tout
        puts $f [format "hi %d %.9f %s" $il $t [expr {$tout eq "" ? -1 : [format %.9f $tout]}]]
    }
    puts $f [format "vi %.9f" $::v9b_vi2]
    foreach w $::m2j4_pwl { puts $f [format "w %.9f %d %d" {*}$w] }
    close $f
    m2j4_write0
    if {$::v9b_st eq "vi"} {
        m2j4_rec
    } else {
        set ::m2j4_pwl {}
        set ::m2j4_base {}
        if {[info exists ::m2j4_wp] && $::m2j4_wp ne ""} { catch {debug remove_watchpoint $::m2j4_wp}; set ::m2j4_wp "" }
    }
}
# - (item 2) the solids' flash: each write of m3_flt (C8E4h; 1 on a crate's break tick, 2 on a bar's hit) from 0 logs
#   "X n v k" (the tick, the value, m3_fli: the solid's index + 1) into m2j3.txt and, for the first ::m2j4_nfl (8)
#   of them, dumps the next four frames (m2j3_sfK_1-4, 1/60 s apart; a frame shows the picture of a tick drawn
#   before it, so the flash's picture is among them unless its tick's picture is skipped).
if {![info exists ::m2j4_nfl]} { set ::m2j4_nfl 8 }
if {[info procs m2j4_arm0] eq ""} { rename k4f_arm m2j4_arm0 }
proc k4f_arm {} { m2j4_arm0; if {[info exists ::m2c_on] && $::m2c_on} { m2j4_arm } }
proc m2j4_arm {} {
    set ::m2j4_fk 0
    set ::m2j4_flv 0
    set a [expr {[info exists ::rg_label(m3_flt)] ? $::rg_label(m3_flt) : 0xC8E4}]
    set ::m2j4_fli [expr {$a - 1}]
    if {[info exists ::m2j4_fwp]} { catch {debug remove_watchpoint $::m2j4_fwp} }
    set ::m2j4_fwp [debug set_watchpoint write_mem $a {} m2j4_flt]
    if {[info exists ::m2j4_vwp]} { catch {debug remove_watchpoint $::m2j4_vwp} }
    set ::m2j4_vwp [debug set_watchpoint write_mem $::rg_label(ED_PH) {} m2j4_ed]
}
# - (item 4) "V n vbl_count g_tick" at ED_PH's 1 (T: the van's coin seeded from g_tick, before m2j4 from vbl_count)
proc m2j4_ed {} {
    if {($::wp_last_value & 255) != 1} return
    set g [expr {[info exists ::rg_label(g_tick)] ? $::rg_label(g_tick) : 0x3FD4}]
    m2j3_put "V [m2j3_n] [peek $::rg_label(vbl_count)] [peek $g]"
}
proc m2j4_flt {} {
    set v [expr {$::wp_last_value & 255}]
    set old $::m2j4_flv
    set ::m2j4_flv $v
    if {$v == 0 || $old != 0} return
    incr ::m2j4_fk
    m2j3_put "X [m2j3_n] $v [peek $::m2j4_fli]"
    if {$::m2j4_fk <= $::m2j4_nfl} {
        foreach i {1 2 3 4} { after time [expr {$i / 60.0}] [list m2j3_dump [format "sf%d_%d" $::m2j4_fk $i]] }
    }
}
