# tools/v9k/nf9/c9lab.tcl (nf9, 2026-12-19): the wooden crate on the factory's roof (round 5, the code's map 3) as it goes into layer A and comes
# back (msx/v9k/v9crate5.asm): courses on the roof with every V9990 frame in a row round each switch. Part of a ::bn_hook of tools/v9k/bn2/bn2.tcl,
# after tools/v9k/nf6/c5lab.tcl (the jump to the roof, to x ::c5_jx), tools/v9k/jy4/burst.tcl, tools/v9k/jy4/j4run.tcl and
# tools/v9k/nf4/n4deaths.tcl; tools/v9k/nf4/n4rows.tcl comes behind this one. tools/v9k/nf4/n4chk.py and tools/v9k/nf6/c5chk.py judge every
# picture and frame, tools/v9k/nf4/n4win.py the deaths' windows, tools/v9k/nf9/c9rows.py the crate's own pixels across each switch. ::r5_mode:
#   k_punch    from x 1400 to the right: the crate goes into the layer (camera 1312 on); his punches break it; on past its place
#   k_back     in the layer, then back to flight 6, down it and up again, to the crate and past it (frames of every 3rd picture)
#   k_w0 .. k_w3   that weapon fired at it, crouched and standing, for 90 ticks (weapon 3's shot breaks it)
#   k_crane    past it (it stays whole), to the boss point, the crane's coming; then he stands for 150 ticks
#   k_deaths   three deaths beside it, whole; then it is broken and two more
#   k_over     his last life beside it: GAME OVER, the way out
#   k_time     TIME 0:00 beside it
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
foreach k {0 1 2 3} {
    set ::r5_walks(k_w$k) [list {r5l_jump} {r5l_to 1470 walk} [list r5l_w $k 0x99] {r5l_aim9 90 D} {r5l_aim9 60 -} {r5l_stand 20}]
}
array set ::r5_walks [list \
    k_punch {{r5l_jump} {r5l_to 1500 walk} {r5l_stand 10} {r5l_to 1620 punch} {r5l_stand 10}} \
    k_back {{r5l_jump} {r5l_to 1480 walk} {r5l_stand 5} {r5l_to 1080 punch} {r5l_flight 6 0 punch} {r5l_stand 5} {r5l_flight 6 1 punch} {r5l_to 1500 walk} {r5l_to 1620 punch} {r5l_stand 10}} \
    k_crane {{r5l_jump} {r5l_past9 1650} {r5l_to_boss walk} {r5l_stand 150}} \
    k_deaths {{r5l_jump} {r5l_to 1500 walk} {r5l_kill whole 1} {r5l_kill whole2 1 {} 4} {r5l_kill wfall {$s(st) == 1} {expr {$s(joy) & 0x20 ? "-" : "J"}}} \
        {r5l_to 1600 punch} {r5l_kill gone 1} {r5l_kill gone2 1 {} 4}} \
    k_over {{r5l_jump} {r5l_to 1500 walk} {r5l_over over}} \
    k_time {{r5l_jump} {r5l_to 1500 walk} {r5l_time0 time}}]
