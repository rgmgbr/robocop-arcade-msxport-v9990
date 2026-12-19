# tools/v9k/jy9/jymodes.tcl (jy9, 2026-12-18): more courses of round 4's fight for tools/v9k/jy2/r4pilot.tcl, sourced after it:
#   held      to the boss point, then no shot: he stands where the claws come down and lets them take him, struggles (every second tick)
#             or not (::jy_mash 0), and goes back there; ::jy_x his place (default 1930), ::jy_n the ticks of it (default 2400)
#   duck      the same, crouching whenever he is free
#   lose      clear2 with no energy given back at the boss: what the fight does to him, to his last life
# ::jy_wp {W AMMO} his weapon from the boss point on (default {}: as it comes); ::jy_hp 1: both vehicles' energy kept at 20
foreach {n v} {jy_x 1930 jy_n 2400 jy_mash 1 jy_wp {} jy_hp 0} { if {![info exists ::$n]} { set ::$n $v } }
proc r4l_held {t n how} {
    upvar #0 ::r4_st s
    if {$::r4_n - $::r4_legt >= $n} { return "" }
    if {$::jy_hp} { foreach o {20 68} { if {[peek [expr {$::r4_g0 + $o}]] < 20 && [peek [expr {$::r4_g0 + $o - 20}]] == 1} { poke [expr {$::r4_g0 + $o}] 20 } } }
    if {$s(st) == 3} { return [expr {$::jy_mash && $t % 2 == 0 ? "A" : "-"}] }
    if {$s(st) != 0} { return - }
    if {abs($s(x) - $::jy_x) > 3} { return [expr {$s(x) < $::jy_x ? "R" : "L"}] }
    expr {$how eq "duck" ? "D" : "-"}
}
proc r4l_weapon {t} {
    if {$::jy_wp ne {}} {
        poke $::rg_label(wp_cur) [lindex $::jy_wp 0]
        poke $::rg_label(wp_ammo) [lindex $::jy_wp 1]
    }
    return ""
}
proc r4l_lose {t order} { set ::r4_keep 0; if {$::r4_st(ar)} { return - }; r4_fight $t $order }
set ::r4_walks(held) [list {r4l_to_boss shoot} {r4l_weapon} [list r4l_held $::jy_n stand]]
set ::r4_walks(duck) [list {r4l_to_boss shoot} {r4l_weapon} [list r4l_held $::jy_n duck]]
set ::r4_walks(lose) {{r4l_to_boss shoot} {r4l_weapon} {r4l_lose {2 1}}}
set ::r4_walks(wclear) {{r4l_to_boss shoot} {r4l_weapon} {r4l_fight {1 2}}}
set ::r4_walks(wclear2) {{r4l_to_boss shoot} {r4l_weapon} {r4l_fight {2 1}}}
