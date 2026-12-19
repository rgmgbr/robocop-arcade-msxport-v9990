# tools/v9k/jy8/places.tcl (jy8, 2026-12-18): round 4, RoboCop where the game has him lower than the street (his feet on the bottom HUD
# band's lines), as a player can stand there. Part of a ::bn_hook of tools/v9k/bn2/bn2.tcl, after tools/v9k/jy5/r4crowd.tcl,
# tools/v9k/jy4/burst.tcl and tools/v9k/jy4/j4run.tcl (its ::j4_every takes the frames).
#   r4l_at X TICKS KEYS ?WALK?   to X, from either side; then KEYS held for TICKS
#   r4l_put X Y                  put there at once (the knock-back's place in the pit's edge, which comes seldom by itself)
set ::j8p_at -1
proc r4l_at {t x n keys {walk punch}} {
    upvar #0 ::r4_st s
    if {$::r4_n == $::r4_legt} { set ::j8p_at -1 }
    if {$::j8p_at < 0} {
        if {abs($s(x) - $x) > 2 || $s(st) != 0} { return [r4_goto $t $x $walk] }
        set ::j8p_at $::r4_n
        r4_put "Q $::r4_n at $s(x) $s(y) cam $s(cx) $s(cy)"
    }
    expr {$::r4_n - $::j8p_at >= $n ? "" : $keys}
}
proc r4l_put {t x y} {
    foreach {a v} [list rx $x ry $y] { poke $::rg_label($a) [expr {$v & 255}]; poke [expr {$::rg_label($a) + 1}] [expr {$v >> 8}] }
    r4_put "Q $::r4_n put $x $y"
    return ""
}
array set ::r4_walks {
    p_pit {{r4l_at 770 20 -} {r4l_at 807 120 -} {r4l_at 860 20 D} {r4l_at 919 120 -} {r4l_at 976 20 -} {r4l_at 1034 10 -}
           {r4l_at 988 30 - ""} {r4l_at 988 30 D ""} {r4l_at 986 20 L ""} {r4l_at 984 30 - ""} {r4l_at 1034 6 -} {r4l_put 1010 746} {r4l_stand 30}
           {r4l_stand 30 D} {r4l_put 1022 746} {r4l_stand 20} {r4l_stand 30 J}}
    p_lift {{r4l_at 1440 10 -} {r4l_at 1474 60 -} {r4l_at 1474 30 D} {r4l_at 1480 60 -} {r4l_at 1480 30 D} {r4l_at 1484 30 L} {r4l_lift U} {r4l_stand 30}
            {r4l_stand 20 D} {r4l_lift D} {r4l_stand 60} {r4l_lift U} {r4l_at 1560 10 -}}
}
