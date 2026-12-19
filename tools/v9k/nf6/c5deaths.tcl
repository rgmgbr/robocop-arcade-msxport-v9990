# tools/v9k/nf6/c5deaths.tcl (nf6, 2026-12-19): his deaths at the crane, with every V9990 frame of each window, for tools/v9k/nf6/c5win.py. Part of
# a ::bn_hook of tools/v9k/bn2/bn2.tcl, after tools/v9k/nf6/c5lab.tcl (the jump to the roof), tools/v9k/jy4/burst.tcl, tools/v9k/jy4/j4run.tcl
# (::j4_every 0) and tools/v9k/nf4/n4deaths.tcl, whose legs kill him and take the frames. Modes (::r5_mode):
#   c_before    20 ticks after the boss point (the crane comes in his next life), then twice in a row as it comes in
#   c_ball      the ball's own blow takes his last energy (he stands still), then the operator's fire, then beside the cab (he jumps at it)
#   c_hit       under the ball, in the cab's green flash, his shots on it all the way
#   c_end       in the cab's explosions, with the cab gone, and before the silence; then to the round's end
#   c_time      TIME 0 in the fight
#   c_over      his last life: GAME OVER
proc c5_v {o} { peek [expr {$::r5_vn + $o}] }
proc c5_vw {o} { r5_w [expr {$::r5_vn + $o}] }
proc r5l_weak {t hp} { poke [expr {$::r5_vn + 13}] $hp; poke $::rg_label(b_hp) $hp; return "" }       ;# the cab's energy
proc r5l_wait {t cond {keys -}} {
    upvar #0 ::r5_st s
    if {[expr $cond] || $::r5_n - $::r5_legt > 900} { return "" }
    return $keys
}
set ::C5_R {{r5l_jump} {r5l_mkx2 1668}}
proc r5l_mkx2 {t x} {                           ;# to x, short of the boss point; the new life's ticks without losses end there
    upvar #0 ::r5_st s
    if {$s(st) != 0} { return - }
    if {$s(x) < $x - 1} { return R }
    poke $::rg_label(r_invul) 0
    return ""
}
proc c5_shoot {t} {                             ;# at the cab, whichever side it is on
    upvar #0 ::r5_st s
    set d [expr {[c5_vw 2] - 16 - $s(x)}]
    set k [expr {abs($d) < 24 ? "U" : $d > 0 ? ($d > 90 ? "R" : "UR") : ($d < -90 ? "L" : "UL")}]
    return $k[expr {$t % 4 < 2 ? "A" : ""}]
}
array set ::r5_walks [list \
    c_before [concat $::C5_R {{r5l_kill before {$s(ed) == 1 && [r5_wl ED_PH 3] >= 20} {expr {"R"}} 4} \
        {r5l_kill comes {$s(ed) == 2 && [c5_vw 11] >= 22} {expr {"-"}} 3} {r5l_kill again 1 {} 60}}] \
    c_ball [concat $::C5_R {{r5l_wait {$s(ed) == 2} R} {r5l_hit ball {expr {"-"}} 70} {r5l_hit fire {expr {"-"}} 70} \
        {r5l_hit cab {expr {[c5_vw 2] > $s(x) ? "RJ" : "LJ"}} 60}}] \
    c_hit [concat $::C5_R {{r5l_wait {$s(ed) == 2} R} {r5l_kill green {[c5_v 14] == 2 && [c5_vw 2] < 1760} {c5_shoot $t} 60} \
        {r5l_kill green1 {[c5_v 14] == 1 && [c5_vw 2] < 1760} {c5_shoot $t} 60}}] \
    c_end [concat $::C5_R {{r5l_wait {$s(ed) == 2 && [c5_vw 11] >= 60} R} {r5l_weak 1} {r5l_kill blows {[c5_v 0] == 2 && [c5_vw 17] >= 30} {c5_shoot $t} 400}}] \
    c_gone [concat $::C5_R {{r5l_wait {$s(ed) == 2 && [c5_vw 11] >= 60} R} {r5l_weak 1} {r5l_kill gone {[c5_v 0] == 3} {c5_shoot $t} 400}}] \
    c_time [concat $::C5_R {{r5l_wait {$s(ed) == 2 && [c5_vw 11] >= 80} R} {r5l_time0 time}}] \
    c_over [concat $::C5_R {{r5l_wait {$s(ed) == 2 && [c5_vw 11] >= 100} R} {r5l_over over}}]]
