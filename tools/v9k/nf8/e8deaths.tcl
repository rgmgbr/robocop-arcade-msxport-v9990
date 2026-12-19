# tools/v9k/nf8/e8deaths.tcl (nf8, 2026-12-19): more of his deaths at the crane, after tools/v9k/nf4/n4deaths.tcl and tools/v9k/nf6/c5deaths.tcl (their
# legs kill him and take every V9990 frame of each window, for tools/v9k/nf6/c5win.py). The crowd's modes want ::c5_rec 104 (msx/v9k's roof: the
# hostage's pair and the thugs behind them come after the jump). Modes (::r5_mode):
#   e_crowd   the round's last records come (a thug or two): in the fight, twice in a row, then by a hit of the game's own while he shoots
#   e_people  MAME's keys from the round's first tick to the crane (::r5_tab n5y's table, ::c5_alive 1: whoever walks on the roof lives on), then three
#             deaths with them round him: energy 0 as the crane comes, again at once, by a hit of the game's own
#   e_air     the ball's own blow while he jumps; then the same beside the cab
#   e_await   TIME 0 while the crane is awaited (the boss point passed, nothing there yet), then again in the fight
#   e_both    the cab's touch takes his last energy and the cab's last one in the same tick
#   e_last    his last life with people alive: GAME OVER
#   e_aw_last the same by TIME 0 while the crane is awaited
#   e_w W     weapon W in his hand against the cab from the crane's making to the round's end
proc c5_jump {} { upvar #0 ::r5_st s; expr {$s(st) == 0 ? "J" : "-"} }
array set ::r5_walks [list \
    e_crowd [concat $::C5_R {{r5l_wait {$s(ed) == 2} R} {r5l_kill crowd1 {[c5_vw 11] >= 90} {c5_shoot $t} 60} {r5l_kill crowd2 1 {} 90} \
        {r5l_hit crowdh {c5_shoot $t} 60}}] \
    e_people {{r5l_sync} {r5l_kill people1 {[c5_vw 11] >= 40} {expr {"-"}} 60} {r5l_kill people2 1 {} 90} {r5l_hit peopleh {expr {"-"}} 60}} \
    e_air [concat $::C5_R {{r5l_wait {$s(ed) == 2} R} {r5l_hit air {c5_jump} 60} {r5l_hit air2 {c5_jump} 60}}] \
    e_await [concat $::C5_R {{r5l_wait {$s(ed) == 1 && [r5_wl ED_PH 3] >= 12} R} {r5l_time0 await 70} {r5l_wait {$s(ed) == 2 && [c5_vw 11] >= 40} R} {r5l_time0 fight 60}}] \
    e_both [concat $::C5_R {{r5l_wait {$s(ed) == 2 && [c5_vw 11] >= 60} R} {r5l_weak 1} {r5l_hit both {expr {[c5_vw 2] > $s(x) ? "RJ" : "LJ"}} 500}}] \
    e_last [concat $::C5_R {{r5l_wait {$s(ed) == 2 && [c5_vw 11] >= 80} R} {r5l_over last}}] \
    e_aw_last [concat $::C5_R {{r5l_wait {$s(ed) == 1 && [r5_wl ED_PH 3] >= 12} R} {e8_last0} {r5l_over0 lastt}}]]
proc e8_last0 {t} { poke $::rg_label(t_min) 0; poke $::rg_label(t_sec) 1; return "" }
proc r5l_over0 {t name} {                       ;# r5l_over with the clock's own death, not energy 0
    upvar #0 ::r5_st s
    upvar #0 ::r5_v v
    if {$::r5_n == $::r5_legt} { set ::r5_keep 0; set v(n4) 0; poke $::rg_label(lives) 1; r5_put "Q $::r5_n last life $name $s(x) $s(y)"; set ::r5_after [expr {$::n4_tail + 2}] }
    if {$v(n4) == 0 && $s(st) == 6} { set v(n4) 1; set v(n4n) $::r5_n; set ::n4_name $name; n4_log dying }
    if {$v(n4) == 1 && $::r5_n - $v(n4n) == 10} { n4_burst $name [expr {int($::n4_tail * 60)}] }
    return -
}
