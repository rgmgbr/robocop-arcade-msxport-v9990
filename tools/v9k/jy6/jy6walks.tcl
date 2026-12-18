# tools/v9k/jy6/jy6walks.tcl (jy6, 2026-12-18): the machines' courses for the pilot (tools/v9k/jy2/r4pilot.tcl), sourced after it
# and after jy6run.tcl.
#   w3       weapon 3 always in hand: its five aims before the belt, press 0 shot while it rises, press 1 while it comes down,
#            the five aims again in the street behind them and past the lift
#   w3rest   press 1 shot first, at rest, then press 0 from between them, on its way down
#   w3life   both presses destroyed, his death, the new life's way past them, shooting
#   sniper   the sniper ($0F) left alive, RoboCop at seven places around him, the lift's top and the girders among them
#   slabs    still under the three slabs, his fist up
# ::j6_wp {WEAPON AMMO} keeps that weapon in his hand; from the tick a press is hit on, every picture of ::J6_NEAR is framed, and
# every V9990 frame (tools/v9k/jy4/burst.tcl, when it is there: ::j6_jyb frames, 0 for none).
if {![info exists ::j6_jyb]} { set ::j6_jyb 0 }
if {$::j6_jyb} { source [file join $::BN_K tools v9k jy4 burst.tcl]; set ::jb_ram 1 }
set ::J6_NEAR 16
set ::j6_wp {}
array set ::j6_ps {0 -1 1 -1}
proc r4l_w {t w {n 0x15}} { set ::j6_wp [list $w $n]; return "" }
proc r4l_press {t k {st 0}} {
    upvar #0 ::r4_st s
    set v [r4_b PRS [expr {$k * $::rg_label(PR_LEN)}]]
    set right [expr {$s(x) < [r4_wl PRS [expr {$k * $::rg_label(PR_LEN) + 1}]]}]
    if {$v >= 4} {
        if {[incr ::j6_gone] > 60} { set ::j6_gone 0; return "" }
        return -
    }
    set ::j6_gone 0
    if {$::r4_n - $::r4_legt > 900} { return "" }
    if {$s(st) != 0} { return - }
    if {$st && $v != $st} { return [expr {($s(aim) < 4) == $right ? "-" : $right ? "R" : "L"}] }
    r4_shoot $t [expr {$right ? "R" : "L"}]
}
proc r4l_aims {t n} {
    upvar #0 ::r4_st s
    set k [expr {($::r4_n - $::r4_legt) / $n}]
    if {$k >= 5} { return "" }
    if {$s(st) != 0} { return - }
    r4_shoot $t [lindex {R UR U UL L} $k]
}
array set ::r4_walks {
    w3 {{r4l_w 3} {r4l_to 470 punch} {r4l_aims 50} {r4l_to 750 punch} {r4l_press 0 2} {r4l_to 862 punch} {r4l_press 1 1} {r4l_aims 50}
        {r4l_to 1000 shoot} {r4l_aims 50} {r4l_to 1250 shoot} {r4l_aims 50} {r4l_to 1470 shoot} {r4l_lift U} {r4l_aims 50} {r4l_to_boss shoot}
        {r4l_aims 50}}
    w3rest {{r4l_w 3} {r4l_to 862 punch} {r4l_press 1 3} {r4l_press 0 1} {r4l_to 807 punch} {r4l_stand 40} {r4l_to 919 punch}
        {r4l_stand 40} {r4l_to 700 punch} {r4l_to 1100 shoot}}
    w3life {{r4l_w 3} {r4l_to 750 punch} {r4l_press 0 3} {r4l_to 862 punch} {r4l_press 1 2} {r4l_die} {r4l_to 1000 shoot} {r4l_die} {r4l_to 1000 punch}}
    sniper {{r4l_spare {15}} {r4l_to 1040 punch} {r4l_stand 260} {r4l_to 1110 punch} {r4l_stand 200} {r4l_to 1170 punch} {r4l_stand 200}
        {r4l_to 1230 punch} {r4l_stand 260} {r4l_to 1470 punch} {r4l_lift U} {r4l_stand 60} {r4l_leap 1430 1468} {r4l_to 1318 punch}
        {r4l_stand 200} {r4l_leap 1250 1316 160} {r4l_stand 200} {r4l_to 1140 punch} {r4l_stand 200}}
    slabs {{r4l_to 1010 punch} {r4l_stand 60 UA} {r4l_to 1045 punch} {r4l_stand 60 UA} {r4l_to 1000 punch} {r4l_stand 200}}
}
catch {rename j6_tick0 {}}               ;# (read again for each run of a queue)
rename r4_tick j6_tick0
proc r4_tick {} {
    if {[llength $::j6_wp] && [r4_b st_map] == 4 && !$::r4_end} {
        poke $::rg_label(wp_cur) [lindex $::j6_wp 0]
        poke $::rg_label(wp_ammo) [lindex $::j6_wp 1]
    }
    foreach k {0 1} {
        set v [r4_b PRS [expr {$k * $::rg_label(PR_LEN)}]]
        if {$v >= 4 && $v != $::j6_ps($k) && $::j6_ps($k) >= 0} {
            set ::j6_burst $::J6_NEAR
            r4_put "Q $::r4_n press $k state $v t [format %.3f [machine_info time]]"
            if {$::j6_jyb && $v == 4} { jb_now press$k $::j6_jyb }
        }
        set ::j6_ps($k) $v
    }
    j6_tick0
}
