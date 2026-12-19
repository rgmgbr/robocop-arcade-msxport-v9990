# tools/v9k/nf9/c9lab.tcl (nf9, 2026-12-19): the wooden crate on the factory's roof (round 5, the code's map 3) as it goes into layer A and comes
# back (msx/v9k/v9crate5.asm): courses on the roof with every V9990 frame in a row round each switch. Part of a ::bn_hook of tools/v9k/bn2/bn2.tcl,
# after tools/v9k/nf6/c5lab.tcl (the jump to the roof, to x ::c5_jx), tools/v9k/jy4/burst.tcl, tools/v9k/jy4/j4run.tcl and
# tools/v9k/nf4/n4deaths.tcl; tools/v9k/nf4/n4rows.tcl comes behind this one. tools/v9k/nf4/n4chk.py and tools/v9k/nf6/c5chk.py judge every
# picture and frame, tools/v9k/nf4/n4win.py the deaths' windows, tools/v9k/nf9/c9rows.py the crate's own pixels across each switch. ::r5_mode:
#   k_punch    from x 1400 to the right: the crate goes into the layer (camera 1312 on); his punches break it; on past its place
#   k_w0 .. k_w3   that weapon fired at it, crouched and standing, for 90 ticks (weapon 3's shot breaks it)
#   k_crane    past it (it stays whole), to the boss point, the crane's coming; then he stands for 150 ticks
#   k_deaths   three deaths beside it, whole; then it is broken and two more
#   k_die      one death beside it (with the rows on from before it: the crate leaves the layer in his first tick of it, and comes back behind the opening)
#   k_over     his last life beside it: GAME OVER, the way out
#   k_time     TIME 0:00 beside it
#   k_again    his last life beside it, GAME OVER, then the next game on round 5 (5 held, START), the roof again, and his punches break it.
#              (two games in one file: tools/v9k/nf9/c9split.py first)
# There is no way back from it to flight 6: on the roof the arcade's grid ($2E44, its second row's 4s) lets the view go to the right alone.
proc k9_st {} { peek [expr {$::rg_label(H_BLK) + $::rg_label(SDO_ST) + 13}] }
proc r5l_aim9 {t n keys} {                      ;# n ticks of KEYS with the trigger down every other two
    upvar #0 ::r5_st s
    if {$::r5_n - $::r5_legt >= $n} { return "" }
    if {$s(aim) >= 4 && $::r5_n - $::r5_legt < 12} { return R }
    return "[expr {$keys eq "-" ? "" : $keys}][expr {$t % 4 < 2 ? "A" : ($keys eq "-" ? "-" : "")}]"
}
proc r5l_past9 {t x} {                          ;# to x over the crate: a jump when it stops him
    upvar #0 ::r5_st s
    if {$s(x) >= $x} { return "" }
    if {$s(st) != 0} { return R }
    if {$::r5_stuck >= 3 && !($s(joy) & 0x20)} { return RJ }
    return R
}
proc k9_press {keys down} {                     ;# KEYS for 0.3 s every two seconds, whatever is held besides the trigger kept, until a game begins
    if {$::r5_v(g9) != 1} return
    set held [string map {A ""} $keys]
    rg_press [expr {$down ? $keys : $held eq "" ? "-" : $held}]
    after time [expr {$down ? 0.3 : 1.7}] [list k9_press $keys [expr {!$down}]]
}
catch {rename k9_flow0 {}}
rename r5_flow k9_flow0
proc r5_flow {} {                               ;# (the pilot's: GAME OVER ends the course; not while a next game is waited for)
    if {[info exists ::r5_v(g9)] && $::r5_v(g9) == 1} { r5_put "Q $::r5_n flow $::wp_last_value t [format %.3f [machine_info time]]"; return }
    k9_flow0
}
proc r5l_game9 {t keys} {                       ;# his last life; KEYS from 8 s after it on; ends in the next game's first tick
    upvar #0 ::r5_st s
    upvar #0 ::r5_v v
    if {$::r5_n == $::r5_legt} {
        set ::r5_keep 0
        set v(g9) 0
        poke $::rg_label(r_energy) 0
        poke $::rg_label(lives) 1
        r5_put "Q $::r5_n last life $s(x) $s(y) cam $s(cx) $s(cy), then a new game"
    }
    if {$v(g9) == 0 && $s(st) == 6} { set v(g9) 1; after time 8 [list k9_press $keys 1] }
    if {$v(g9) == 1 && $s(st) != 6} { set v(g9) 2; set ::r5_keep $::r5_fill; r5_put "Q $::r5_n a new game $s(x) $s(y) lives [r5_b lives]"; return "" }
    return -
}
foreach k {0 1 2 3} {
    set ::r5_walks(k_w$k) [list {r5l_jump} {r5l_to 1470 walk} [list r5l_w $k 0x99] {r5l_aim9 90 D} {r5l_aim9 60 -} {r5l_stand 20}]
}
array set ::r5_walks [list \
    k_punch {{r5l_jump} {r5l_to 1500 walk} {r5l_stand 10} {r5l_to 1620 punch} {r5l_stand 10}} \
    k_crane {{r5l_jump} {r5l_past9 1650} {r5l_to_boss walk} {r5l_stand 150}} \
    k_deaths {{r5l_jump} {r5l_to 1500 walk} {r5l_kill whole 1} {r5l_kill whole2 1 {} 4} {r5l_kill wfall {$s(st) == 1} {expr {$s(joy) & 0x20 ? "-" : "J"}}} \
        {r5l_to 1600 punch} {r5l_kill gone 1} {r5l_kill gone2 1 {} 4}} \
    k_die {{r5l_jump} {r5l_to 1500 walk} {r5l_stand 20} {r5l_kill die 1 {} 60}} \
    k_over {{r5l_jump} {r5l_to 1500 walk} {r5l_over over}} \
    k_time {{r5l_jump} {r5l_to 1500 walk} {r5l_time0 time}} \
    k_again {{r5l_jump} {r5l_to 1500 walk} {r5l_game9 5A} {r5l_stand 60} {r5l_jump} {r5l_to 1500 walk} {r5l_stand 10} {r5l_to 1620 punch} {r5l_stand 10}}]
