# tools/v9k/jy6/jy6walks.tcl (jy6, 2026-12-18): the machines' courses for the pilot (tools/v9k/jy2/r4pilot.tcl), sourced after it
# and after jy6run.tcl.
#   w3       weapon 3 always in hand: its five aims before the belt, press 0 shot while it rises, press 1 while it comes down,
#            the five aims again in the street behind them and past the lift
#   w3rest   press 1 shot first, at rest, then press 0 from between them, on its way down
#   w3life   both presses destroyed, his death, the new life's way past them, shooting
#   w3new    both presses destroyed, his last life lost, a new game: round 4 again (its 4 key), the presses whole, ridden
#   sniper   the sniper ($0F) left alive, RoboCop at seven places around him, the lift's top and the girders among them
#   slabs    still under the three slabs, his fist up
#   rides    every V9990 frame of six stretches: both presses ridden (the second magnet drops beside the first), the lift up
#            and down, the street between them
#   balls    the fireball in its nine directions (the rifle has five: level, 45 degrees down, down), at two places: every ::j6_bt
#            ticks one put into eb_tab as the sniper's shot leaves it (msx/far10.asm of_shot), the rules move it from there on
# ::j6_wp {WEAPON AMMO} keeps that weapon in his hand; from the tick a press is hit on, every picture of ::J6_NEAR is framed, and
# every V9990 frame (tools/v9k/jy4/burst.tcl: ::j6_jyb frames, 0 for none).
if {![info exists ::j6_jyb]} { set ::j6_jyb 0 }
source [file join $::BN_K tools v9k jy4 burst.tcl]
set ::jb_ram 1
set ::J6_NEAR 16
set ::j6_wp {}
array set ::j6_ps {0 -1 1 -1}
proc r4l_w {t w {n 0x15}} { set ::j6_wp [list $w $n]; return "" }
proc r4l_burst {t name n} { jb_now $name $n; return "" }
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
    w3new {{r4l_w 3} {r4l_to 750 punch} {r4l_press 0 3} {r4l_to 862 punch} {r4l_press 1 2} {r4l_new} {r4l_to 750 punch} {r4l_stand 40}
        {r4l_to 862 punch} {r4l_stand 40} {r4l_press 1 1} {r4l_stand 60}}
    sniper {{r4l_spare {15}} {r4l_to 1040 punch} {r4l_stand 260} {r4l_to 1110 punch} {r4l_stand 200} {r4l_to 1170 punch} {r4l_stand 200}
        {r4l_to 1230 punch} {r4l_stand 260} {r4l_to 1470 punch} {r4l_lift U} {r4l_stand 60} {r4l_leap 1430 1468} {r4l_to 1318 punch}
        {r4l_stand 200} {r4l_leap 1250 1316 160} {r4l_stand 200} {r4l_to 1140 punch} {r4l_stand 200}}
    rides {{r4l_to 807 punch} {r4l_stand 30} {r4l_burst ride1 150} {r4l_stand 130} {r4l_to 919 punch} {r4l_burst ride2 150} {r4l_stand 130}
        {r4l_burst street 100} {r4l_to 1470 punch} {r4l_burst lift1 150} {r4l_lift U} {r4l_stand 30} {r4l_burst lift2 150} {r4l_lift D}
        {r4l_stand 30}}
    balls {{r4l_to 470 punch} {r4l_bt 18} {r4l_stand 330} {r4l_bt 0} {r4l_to 1040 punch} {r4l_bt 18} {r4l_stand 330} {r4l_bt 0} {r4l_stand 30}}
    slabs {{r4l_to 1010 punch} {r4l_stand 60 UA} {r4l_to 1045 punch} {r4l_stand 60 UA} {r4l_to 1000 punch} {r4l_stand 200}}
}
# his last life lost, then a new game: the front's button every two seconds, the 4 key held
set ::j6_over 0
proc r4l_new {t} {
    if {$::j6_over == 3} { set ::j6_over 0; set ::r4_keep 1; return "" }
    if {!$::j6_over} { set ::j6_over 1; set ::r4_keep 0; poke $::rg_label(lives) 1; poke $::rg_label(r_energy) 1 }
    return -
}
proc j6_again {a} {
    if {$::j6_over != 2} return
    rg_press [expr {$a ? "4A" : "4"}]
    after time [expr {$a ? 0.2 : 1.8}] [list j6_again [expr {!$a}]]
}
catch {rename j6_flow0 {}}
rename r4_flow j6_flow0
proc r4_flow {} {
    if {$::j6_over == 1 && $::wp_last_value == $::rg_label(FL_OVER)} {
        r4_put "Q $::r4_n game over t [format %.3f [machine_info time]]"
        set ::j6_over 2
        j6_again 0
        return
    }
    if {$::j6_over != 2} { j6_flow0 }
}
set ::j6_bt 0
set ::j6_bk 0
set ::J6_UNITS {{48 0} {45 24} {34 45} {24 59} {0 64} {-19 59} {-34 45} {-45 24} {-48 0}}
proc r4l_bt {t n} { set ::j6_bt $n; return "" }
proc j6_ball {k} {
    upvar #0 ::r4_st s
    for {set i 0} {$i < $::rg_label(EB_N)} {incr i} {
        set a [expr {$::rg_label(eb_tab) + 16 * $i}]
        if {[peek $a]} continue
        lassign [lindex $::J6_UNITS $k] ux uy
        set vx [expr {64 * $ux}]; set vy [expr {64 * $uy}]
        set x [expr {256 * ($s(cx) + ($k < 4 ? 24 : $k > 4 ? 232 : 60)) + $vx}]
        set y [expr {256 * ($s(cy) + ($k % 8 ? 76 : 126)) + $vy}]
        set o 0
        foreach b [list 3 $k [expr {$x & 255}] [expr {$x >> 8 & 255}] [expr {$x >> 16}] [expr {$y & 255}] [expr {$y >> 8 & 255}] [expr {$y >> 16}] \
                [expr {$vx & 255}] [expr {$vx >> 8 & 255}] [expr {$vy & 255}] [expr {$vy >> 8 & 255}] 0 0 0 0] { poke [expr {$a + $o}] $b; incr o }
        return
    }
}
catch {rename j6_tick0 {}}               ;# (read again for each run of a queue)
rename r4_tick j6_tick0
proc r4_tick {} {
    if {$::j6_over == 2 && [r4_b st_map] == 4 && [r4_wl cam_x] < 64} {
        set ::j6_over 3
        r4_put "Q $::r4_n a new game t [format %.3f [machine_info time]]"
    }
    if {[llength $::j6_wp] && [r4_b st_map] == 4 && !$::r4_end} {
        poke $::rg_label(wp_cur) [lindex $::j6_wp 0]
        poke $::rg_label(wp_ammo) [lindex $::j6_wp 1]
    }
    if {$::j6_bt && $::r4_n % $::j6_bt == 0 && !$::r4_end} { j6_ball $::j6_bk; set ::j6_bk [expr {($::j6_bk + 1) % 9}] }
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
