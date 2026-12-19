# tools/v9k/nf7/n7deaths.tcl (nf7, 2026-12-19): round 5, his deaths where step nf4's lists (tools/v9k/nf4/n4deaths.tcl) do not go, with every V9990
# frame of each window, for tools/v9k/nf4/n4win.py. Part of a ::bn_hook, after n4deaths.tcl (its legs are used here). ::r5_mode:
#   x_down    in the middle of flights 1, 3, 5 and 6 on the way down
#   x_jump    in a jump: from a flight, under a ceiling, over a drum; standing on a drum
#   x_edge    while something changes in the picture: the flights that come late (camera x 439 and 535), the view that climbs by itself (camera x 1024),
#             the scene's change on flight 6 (camera y 420), beside the bar, beside the hostage's pair
#   x_hit     by a hit of the game's own (he dies in its flash): on each floor, on flights 2, 5 and 6
#   x_push    pushed by the clamps, not held yet: the first pair, then the second one
#   x_time    at TIME 0:00: on flight 2, in a jump, on the roof
#   x_hit2    the same on flight 6 and on the roof
#   x_over5, x_overc, x_overr    his last life: on flight 5, held by the clamps, on the roof;  x_name: on flight 2 with 61,200 points (he enters his name)
proc r5l_pushed {t x name {after 40}} {         ;# he stands at x between the two of a pair till one has pushed him by 6 pixels
    upvar #0 ::r5_st s
    upvar #0 ::r5_v v
    if {$::r5_n == $::r5_legt} { set v(px) "" }
    if {$v(px) eq "" && abs($s(x) - $x) > 2 && $::r5_n - $::r5_legt < 500} { return [expr {$s(x) < $x ? "R" : "L"}] }
    if {$v(px) eq ""} { set v(px) $::r5_n }
    if {![info exists v(n4)] && abs($s(x) - $x) < 6 && $s(st) != 3 && $::r5_n - $v(px) < 400} { return "-" }
    r5l_kill $t $name 1 {} $after
}
proc r5l_points {t d} {                          ;# the score (msx/ram.inc score: four bytes of BCD)
    set i 0
    foreach b $d { poke [expr {$::rg_label(score) + $i}] $b; incr i }
    return ""
}
set ::N7_JF {expr {$s(joy) & 0x20 ? "-" : "J"}}
array set ::r5_walks [list \
    x_down [list {r5l_flight 1 1 punch} {r5l_flight 1 0 punch 940} {r5l_kill down1 1} {r5l_flight 1 1 punch} {r5l_flight 2 1 punch} {r5l_flight 3 1 punch} \
        {r5l_flight 3 0 punch 690} {r5l_kill down3 1} {r5l_flight 3 1 punch} {r5l_flight 4 0 punch} {r5l_flight 5 1 punch} {r5l_flight 5 0 punch 690} \
        {r5l_kill down5 1} {r5l_flight 5 1 punch} {r5l_flight 6 1 punch} {r5l_flight 6 0 punch 560} {r5l_kill down6 1} {r5l_flight 6 1 punch}] \
    x_jump [list {r5l_to 410 punch} [list r5l_kill ondrum {$s(st) == 0 && $s(y) < 975 && $s(x) > 412} {expr {$s(joy) & 0x20 ? "R" : "RJ"}}] \
        {r5l_flight 1 1 punch 940} [list r5l_kill jumpf1 {$s(st) == 1} $::N7_JF] {r5l_flight 1 1 punch} {r5l_flight 2 1 punch 820} \
        [list r5l_kill jumpf2 {$s(st) == 1} $::N7_JF] {r5l_flight 2 1 punch} {r5l_to 420 punch} [list r5l_kill jump752 {$s(st) == 1 && $s(y) < 730} $::N7_JF] \
        {r5l_flight 3 1 punch} {r5l_to 400 punch} [list r5l_kill jump624 {$s(st) == 1 && $s(y) < 600} $::N7_JF]] \
    x_edge [concat [r5_way punch 0 0] [list [list r5l_kill late3 {$s(cx) <= 441 && $s(cy) == 640} {expr {"L"}}]] [r5_way punch 1 2] \
        [list [list r5l_kill late5 {$s(cx) >= 533 && $s(cy) == 512} {r5_goto $t 712 punch}]] {{r5l_flight 4 0 punch} {r5l_flight 5 1 punch}} \
        [list [list r5l_kill climb {$s(cx) == 1280 - 256 && $s(cy) < 490} {r5_goto $t 1180 punch}] \
              [list r5l_kill scene {$s(cy) <= 421 && $s(cy) > 300 && $s(y) < 624} {r5l_flight $t 6 1 punch}]] [r5_way punch 5 5] \
        [list [list r5l_kill bar {$s(x) >= 1206} {r5_goto $t 1230 punch}] {r5l_to 1290 punch} \
              [list r5l_kill pair {[n4_near S0 64] || [n4_near H 64]} {r5_goto $t 1500 walk}]]] \
    x_hit [concat {{r5l_to 380 punch} {r5l_hit h992 {expr {"-"}}}} [r5_way punch 0 0] {{r5l_hit h880 {expr {"-"}}} {r5l_hit hf2 {r5l_flight $t 2 1 punch}}} \
        [r5_way punch 1 1] {{r5l_hit h752 {expr {"-"}}}} [r5_way punch 2 2] {{r5l_hit h624 {expr {"-"}}}} [r5_way punch 3 3] {{r5l_hit sniper {expr {"-"}}} \
        {r5l_hit hf5 {r5l_flight $t 5 1 punch}}} [r5_way punch 4 4] {{r5l_hit hf6 {r5l_flight $t 6 1 punch}}} [r5_way punch 5 5] \
        {{r5l_to 1300 punch} {r5l_hit hroof {expr {"-"}}}}] \
    x_hit2 [concat [r5_way punch 0 4] {{r5l_hit hf6 {r5l_flight $t 6 1 punch}}} [r5_way punch 5 5] {{r5l_to 1300 punch} {r5l_hit hroof {expr {"-"}}}}] \
    x_push [concat [r5_way punch 0 2] {{r5l_to 541 punch} {r5l_pushed 480 push1} {r5l_flight 4 0 punch} {r5l_flight 5 1 punch} {r5l_to 1021 punch} {r5l_pushed 960 push2}}] \
    x_time [concat [r5_way punch 0 0] {{r5l_flight 2 1 punch 820} {r5l_time0 time2}} [r5_way punch 1 5] {{r5l_to 1300 punch} {r5l_time0 timeroof}}] \
    x_over5 [concat [r5_way punch 0 3] {{r5l_flight 5 1 punch 700} {r5l_over over5}}] \
    x_overc [concat [r5_way punch 0 2] {{r5l_to 541 punch} {r5l_held 531 12} {r5l_over overc}}] \
    x_name [concat [r5_way punch 0 0] {{r5l_flight 2 1 punch 820} {r5l_points {0x00 0x06 0x12 0x00}} {r5l_over name}}] \
    x_overr [concat [r5_way punch] {{r5l_to 1400 punch} {r5l_over overr}}]]
