# tools/v9k/m2dor/dor_probe.tcl (m2dor, 2026-12-18): map 2's doorway thugs ($01 whose first action is FFh, +$18: msx/far6.asm
# x_ty_o1s) on the port, from their making to their end, and whether any picture shows them. Source it after a lane's
# harness (k4f's k4f_arm defined; with tools/v9k/m2apt/apt_probe.tcl for the records' reads and queues), with ::dor_on 1;
# it arms at each course's k4f_arm. Writes OUT/dor_probe.txt (OUT the course's folder, ::v9r_out), n the probe's own tick
# (tk_go on map 2, from 1: apt_probe's n) and m the m2c pilot's (-1 when the pilot is off):
#   "M n m t rec slot block x y act ticks camx camy"  a doorway thug made (sp_came with en_act FFh; camx = cam_x + 256,
#                                                     the arcade's camera x; x - camx: its x on the view, 0-255 in it)
#   "S n rec on act ticks fr hid x y camx camy"        its block each tick while it lives (on a change of act, hid or
#                                                     frame, and every 8th tick)
#   "V n m t rec k nobj"                               a picture (msx/v9k/v9r.asm sat_close's end, as tools/v9k/k4m/k4m_go.tcl)
#                                                     that shows it: k its sprite-table entries (OBJT, OBJI)
#   "G n rec pc slot"                                  en_on written 0 while its slot runs (its end: PC the writer's;
#                                                     its tracking ends there, its block free for the next enemy)
#   "Z n rec seen first last"                          its end: the pictures that showed it, the first's and last's n
set ::DOR_XD 400
if {[info procs dor_arm0] eq ""} { rename k4f_arm dor_arm0 }
proc k4f_arm {} { dor_arm0; if {[info exists ::dor_on] && $::dor_on} { dor_arm } }
proc dor_w {a} { expr {[peek $a] | ([peek [expr {$a + 1}]] << 8)} }
proc dor_s {v} { expr {$v >= 32768 ? $v - 65536 : $v} }
proc dor_arm {} {
    if {[info exists ::dor_out]} { dor_flush }
    set ::dor_out [file join $::v9r_out dor_probe.txt]
    file delete $::dor_out
    set ::dor_buf {}
    set ::dor_n 0
    array unset ::dor_trk
    array unset ::dor_seen
    debug set_bp $::rg_label(sp_came) {} dor_came
    debug set_bp $::rg_label(tk_go) {} dor_tick
    debug set_bp [expr {$::rg_label(sc4) + 3}] {[pc_in_slot 3 0]} dor_pic
    debug set_watchpoint write_mem $::rg_label(en_on) {($::wp_last_value & 255) == 0} dor_off
    if {![info exists ::dor_fl]} { set ::dor_fl 1; dor_rflush }
}
proc dor_rflush {} { if {[info exists ::dor_out]} { dor_flush }; after realtime 3 dor_rflush }
proc dor_m {} {
    if {[info exists ::m2c_on] && $::m2c_on && [info exists ::m2c_go] && $::m2c_go} { return $::m2c_nt }
    return -1
}
proc dor_on2 {} { expr {[peek $::rg_label(st_map)] == 2} }
proc dor_came {} {
    if {![dor_on2]} return
    if {[peek $::rg_label(en_type)] != 1 || [peek $::rg_label(en_act)] != 255} return
    set s [peek $::rg_label(cur_slot)]
    if {$s >= 8} { set b [dor_w $::rg_label(xs_ptr)] } elseif {$s < 7} { set b [dor_w [expr {$::rg_label(sl_tab) + 2 * $s}]] } else { set b -1 }
    set r [expr {([reg bc] >> 8) & 255}]
    set cx [expr {[dor_w $::rg_label(cam_x)] + 256}]
    set cy [dor_w $::rg_label(cam_y)]
    set x [dor_s [dor_w $::rg_label(en_x)]]
    set y [dor_s [dor_w $::rg_label(en_y)]]
    dor_put [format "M %d %d %.4f %d %d %04X %d %d %d %d %d %d" $::dor_n [dor_m] [machine_info time] $r $s $b $x $y \
        [peek $::rg_label(en_act)] [peek $::rg_label(en_ticks)] $cx $cy]
    if {$b >= 0} {
        foreach k [array names ::dor_trk] { if {[lindex $::dor_trk($k) 0] == $b} { dor_end $k } }
        set ::dor_trk($r) [list $b $s $::dor_n {} 0 -1 -1]
    }
}
proc dor_end {r} {
    lassign $::dor_trk($r) b s n0 last seen f l
    dor_put "Z $::dor_n $r $seen $f $l"
    unset ::dor_trk($r)
}
proc dor_tick {} {
    if {![dor_on2]} return
    incr ::dor_n
    set cx [expr {[dor_w $::rg_label(cam_x)] + 256}]
    set cy [dor_w $::rg_label(cam_y)]
    foreach r [array names ::dor_trk] {
        lassign $::dor_trk($r) b s n0 last seen f l
        set on [peek $b]
        if {$on == 0 || $::dor_n - $n0 > $::DOR_XD} {
            dor_put "S $::dor_n $r $on - - - - - - $cx $cy"
            dor_end $r
            continue
        }
        # the block's layout is en_on's (msx/ram.inc): offsets from en_on
        set o $::rg_label(en_on)
        set act [peek [expr {$b + $::rg_label(en_act) - $o}]]
        set tk [peek [expr {$b + $::rg_label(en_ticks) - $o}]]
        set fr [peek [expr {$b + $::rg_label(en_frame) - $o}]]
        set hid [peek [expr {$b + $::rg_label(en_hid) - $o}]]
        set x [dor_s [dor_w [expr {$b + $::rg_label(en_x) - $o}]]]
        set y [dor_s [dor_w [expr {$b + $::rg_label(en_y) - $o}]]]
        set key [list $act $hid $fr]
        if {$key ne $last || ($::dor_n - $n0) % 8 == 0} {
            dor_put "S $::dor_n $r $on $act $tk $fr $hid $x $y $cx $cy"
        }
        lset ::dor_trk($r) 3 $key
    }
}
proc dor_pic {} {
    if {![dor_on2] || ![array size ::dor_trk]} return
    set nob [peek $::rg_label(nobj)]; if {$nob > 32} return
    set ns [peek $::rg_label(nsat)]
    set ids {}
    set fs {}
    for {set c 0} {$c < $nob} {incr c} {
        lappend ids [dor_w [expr {$::rg_label(OBJI) + 2 * $c}]]
        lappend fs [peek [expr {$::rg_label(OBJT) + 2 * $c}]]
    }
    lappend fs $ns
    foreach r [array names ::dor_trk] {
        set b [lindex $::dor_trk($r) 0]
        set i [lsearch -exact $ids $b]
        if {$i < 0} continue
        set k [expr {[lindex $fs [expr {$i + 1}]] - [lindex $fs $i]}]
        if {$k <= 0} continue
        lassign $::dor_trk($r) b s n0 last seen f l
        incr seen
        if {$f < 0} { set f $::dor_n }
        lset ::dor_trk($r) 4 $seen
        lset ::dor_trk($r) 5 $f
        lset ::dor_trk($r) 6 $::dor_n
        if {$seen <= 3} { dor_put [format "V %d %d %.4f %d %d %d" $::dor_n [dor_m] [machine_info time] $r $k $nob] }
    }
}
proc dor_off {} {
    if {![dor_on2]} return
    set s [peek $::rg_label(cur_slot)]
    foreach r [array names ::dor_trk] {
        if {[lindex $::dor_trk($r) 1] == $s} {
            dor_put [format "G %d %d %04X %d" $::dor_n $r [reg PC] $s]
            dor_end $r
        }
    }
}
proc dor_put {line} {
    lappend ::dor_buf $line
    if {[llength $::dor_buf] >= 20} { dor_flush }
}
proc dor_flush {} {
    if {![llength $::dor_buf]} return
    set f [open $::dor_out a]
    puts $f [join $::dor_buf \n]
    close $f
    set ::dor_buf {}
}
