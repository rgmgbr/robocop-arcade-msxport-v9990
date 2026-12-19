# tools/v9k/nf4/n4deaths.tcl (nf4, 2026-12-19): round 5, his deaths wherever a player can die, with every V9990 frame of each window, for
# tools/v9k/nf4/n4win.py. Part of a ::bn_hook of tools/v9k/bn2/bn2.tcl, after tools/v9k/nf2/r5pilot.tcl, tools/v9k/jy4/burst.tcl and
# tools/v9k/jy4/j4run.tcl (::j4_every 0: the rules' bytes of every picture, no frames of its own). tools/v9k/jy8/deaths.tcl is the model
# (round 4's); the legs are its own, on round 5's pilot:
#   r5l_kill NAME COND ?KEYS? ?AFTER?   KEYS (a script's result, {-} none; s() is his state) until COND holds; then his energy 0 in that
#                      tick (500 ticks at most), as if a hit had taken the rest; every frame from the 11th tick of his state 6 to 8 frames after the opening's
#                      end into OUT/NAME.jyb; AFTER ticks of the new life (default 40), his lives as they were
#   r5l_time0 NAME     the same, with the clock put at 0:01 in place of his energy
#   r5l_hit NAME KEYS ?AFTER?   the same by a hit of the game's own: his energy 1 until one comes, so that he dies in its flash (500
#                      ticks at most)
#   r5l_w WEAPON       that weapon in his hand from then on (0: his own again), as if picked up
#   r5l_held X N ?KEYS?   he waits at X till the clamps have held him for N ticks
#   r5l_over NAME      his last life: the closing, GAME OVER, the way out: ::n4_tail seconds of frames (default 14) into OUT/NAME.jyb
# Lines in OUT/bn_log.txt: "win NAME EVENT ...": dying, sound30 (each), close (its call), black, first (the first picture is there), open, end.
set ::n4_name ""
set ::n4_wp {}
if {![info exists ::n4_tail]} { set ::n4_tail 14 }
foreach k {35 37} { if {![info exists ::bl${k}]} { bn_labels $k } }
proc n4_log {what} { if {$::n4_name ne ""} { bn_log "win $::n4_name $what tick $::r5_n x [r5_wl rx] y [r5_wl ry] npic [r5_w 0x3902]" } }
# a burst beside j4run.tcl's own file
proc n4_burst {name n} {
    if {$::jb_on} { bn_log "win $name NO BURST: another one runs"; return }
    set ::n4_sv [list $::jb_f $::jb_keep]
    set ::jb_keep 0
    jb_now $name $n
}
catch {rename n4_jb_end {}}
rename jb_end n4_jb_end
proc jb_end {} {
    n4_jb_end
    if {!$::jb_on && [info exists ::n4_sv]} { lassign $::n4_sv ::jb_f ::jb_keep; unset ::n4_sv }
}
proc n4_dead {name} {
    upvar #0 ::r5_st s
    upvar #0 ::r5_v v
    # v(n4) the phase: 0 asked, 1 dying, 2 back
    if {$v(n4) == 0 && $s(st) == 6} { set v(n4) 1; set v(n4n) $::r5_n; set ::n4_name $name; n4_log dying }
    if {$v(n4) == 1 && $s(st) == 6 && $::r5_n - $v(n4n) == 10} { n4_burst $name 600 }
    if {$v(n4) == 1 && $s(st) != 6} { set v(n4) 2; set v(n4n) $::r5_n; set ::r5_keep 1; r5_put "Q $::r5_n back $s(x) $s(y) cam $s(cx) $s(cy)" }
    return $v(n4)
}
proc n4_over {name after} {
    upvar #0 ::r5_v v
    if {[n4_dead $name] == 2 && $::r5_n - $v(n4n) >= $after} {
        poke $::rg_label(lives) $v(n4l)
        unset v(n4)
        return 1
    }
    return 0
}
proc r5l_kill {t name cond {keys {}} {after 40}} {
    upvar #0 ::r5_st s
    upvar #0 ::r5_v v
    if {$::r5_n == $::r5_legt || ![info exists v(n4)]} { set v(n4) -1; set v(n4l) [r5_b lives] }
    if {$v(n4) < 0} {
        set ok [expr $cond]
        if {!$ok && $::r5_n - $::r5_legt < 500} { set k [expr {$keys eq "" ? "-" : [eval $keys]}]; return [expr {$k eq "" ? "-" : $k}] }
        if {!$ok} { r5_put "Q $::r5_n $name: its moment never came in 500 ticks" }
        set v(n4) 0
        set ::r5_keep 0
        poke $::rg_label(r_energy) 0
        if {[r5_b lives] < 2} { poke $::rg_label(lives) 3 }
        r5_put "Q $::r5_n kill $name $s(x) $s(y) st $s(st) cam $s(cx) $s(cy) lives [r5_b lives]"
    }
    expr {[n4_over $name $after] ? "" : "-"}
}
proc r5l_hit {t name {keys {}} {after 40}} {
    upvar #0 ::r5_st s
    upvar #0 ::r5_v v
    if {$::r5_n == $::r5_legt || ![info exists v(n4)]} { set v(n4) 0; set v(n4l) [r5_b lives]; set ::r5_keep 0; r5_put "Q $::r5_n hit $name" }
    if {$v(n4) == 0 && $s(st) != 6 && $::r5_n - $::r5_legt > 500} { r5_put "Q $::r5_n $name: no hit in 500 ticks"; set ::r5_keep 1; unset v(n4); return "" }
    if {$v(n4) == 0 && $s(st) != 6} {
        if {[r5_b r_energy] > 1} { poke $::rg_label(r_energy) 1 }       ;# (never from 0: the rules see a hit's 0 a tick later)
        if {[r5_b lives] < 2} { poke $::rg_label(lives) 3 }
        set k [expr {$keys eq "" ? "-" : [eval $keys]}]
        if {[n4_dead $name] == 0} { return [expr {$k eq "" ? "-" : $k}] }
    }
    expr {[n4_over $name $after] ? "" : "-"}
}
proc r5l_time0 {t name {after 40}} {
    upvar #0 ::r5_v v
    if {$::r5_n == $::r5_legt || ![info exists v(n4)]} {
        set v(n4) 0
        set v(n4l) [r5_b lives]
        if {$v(n4l) < 2} { poke $::rg_label(lives) 3 }
        set ::r5_keep 0                 ;# (held by the clamps the clock kills nobody, as in the arcade's state 3: each lost window's hit does)
        poke $::rg_label(t_min) 0
        poke $::rg_label(t_sec) 1
        r5_put "Q $::r5_n time0 $name"
    }
    expr {[n4_over $name $after] ? "" : "-"}
}
proc r5l_held {t x n {keys -}} {
    upvar #0 ::r5_st s
    upvar #0 ::r5_v v
    if {$s(st) == 3} {
        if {$v(held) eq ""} { set v(held) $::r5_n; r5_put "Q $::r5_n held $s(x) $s(y)" }
        if {$::r5_n - $v(held) >= $n} { set v(held) ""; return "" }
        return $keys
    }
    set v(held) ""
    if {$::r5_n - $::r5_legt > 500 || $s(st) == 6} { r5_put "Q $::r5_n no hold at $x"; return "" }
    if {$s(st) != 0} { return - }
    if {abs($s(x) - $x) > 2} { return [expr {$s(x) < $x ? "R" : "L"}] }
    return $keys
}
proc r5l_over {t name} {
    upvar #0 ::r5_st s
    upvar #0 ::r5_v v
    if {$::r5_n == $::r5_legt} {
        set ::r5_keep 0
        set v(n4) 0
        poke $::rg_label(r_energy) 0
        poke $::rg_label(lives) 1
        r5_put "Q $::r5_n last life $name $s(x) $s(y) cam $s(cx) $s(cy)"
        set ::r5_after [expr {$::n4_tail + 2}]
    }
    if {$v(n4) == 0 && $s(st) == 6} { set v(n4) 1; set v(n4n) $::r5_n; set ::n4_name $name; n4_log dying }
    if {$v(n4) == 1 && $::r5_n - $v(n4n) == 10} { n4_burst $name [expr {int($::n4_tail * 60)}] }
    return -
}
proc r5l_w {t w {n 0x15}} { set ::n4_wp [expr {$w ? [list $w $n] : {}}]; if {!$w} { poke $::rg_label(wp_cur) 0 }; return "" }
proc n4_air {lo hi} {                           ;# a shot of his with a code from lo to hi - 1 in the air
    for {set i 0} {$i < $::rg_label(NSHOTS)} {incr i} {
        set c [peek [expr {$::rg_label(shots) + $::rg_label(SHOT_LEN) * $i}]]
        if {$c >= $lo && $c < $hi} { return 1 }
    }
    return 0
}
proc n4_near {k d} {                            ;# a block whose slot matches k stands within d pixels of him
    upvar #0 ::r5_st s
    foreach o $s(objs) { if {[string match $k [lindex $o 0]] && abs([lindex $o 3] - $s(x)) <= $d && abs([lindex $o 4] - $s(y)) <= 2 * $d} { return 1 } }
    return 0
}
bn_bp 37 sh_lcl {n4_log close}
bn_bp 37 sh_lopen {n4_log first}
bn_bp 37 s4_sh0 {n4_log open}
bn_bp 37 s4_doff {n4_log black}
debug set_bp $::rg_label(sfx) {[reg a] == 0x30} {n4_log sound30}
debug set_bp $::rg_label(mn_lq) {} { if {$::n4_name ne "" && [r5_b flow] == 0} { n4_log end; set ::n4_name ""; if {$::jb_on} { set ::jb_n [expr {$::jb_i + 9}] } } }
catch {rename n4_tick0 {}}
rename r5_tick n4_tick0
proc r5_tick {} {
    if {[llength $::n4_wp] && [r5_b st_map] == 3 && !$::r5_end} {
        poke $::rg_label(wp_cur) [lindex $::n4_wp 0]
        poke $::rg_label(wp_ammo) [lindex $::n4_wp 1]
    }
    n4_tick0
}
set ::N4_JUMP {expr {$s(joy) & 0x20 ? "-" : "J"}}
# (from flight 2's foot no list walks back to the right: the arcade's locks hold the view at floor 880's left end, its grid's 1 at x 384-511)
array set ::r5_walks [list \
    d_street [list {r5l_kill first 1} {r5l_to 320 punch} {r5l_kill street 1} {r5l_kill again 1 {} 3} {r5l_kill again2 1 {} 30} \
        [list r5l_kill jump {$s(st) == 1} $::N4_JUMP] {r5l_w 3} {r5l_to 460 punch} {r5l_kill fire {[n4_air 48 64]} {r5_shoot $t R}} {r5l_w 2} \
        {r5l_to 480 punch} {r5l_kill big {[n4_air 8 16]} {r5_shoot $t R}} {r5l_w 0} {r5l_time0 time0}] \
    d_one {{r5l_flight 1 1 punch 940} {r5l_kill flight1 1} {r5l_hit slab1 {r5l_flight $t 1 1 punch 930}} {r5l_flight 1 1 punch} {r5l_kill top1 1} \
        {r5l_flight 2 1 punch 820} {r5l_kill flight2 1} {r5l_flight 2 1 punch} {r5l_kill top2 1} \
        {r5l_flight 2 0 punch 800} {r5l_kill down2 1}} \
    d_two [concat [r5_way punch 0 1] {{r5l_flight 3 1 punch 690} {r5l_kill flight3 1} {r5l_flight 3 1 punch} {r5l_to 541 punch} {r5l_held 531 12} {r5l_kill clamps 1} \
        {r5l_to 600 punch} {r5l_kill past 1}}] \
    d_up [concat [r5_way punch 0 2] {{r5l_flight 4 0 punch 690} {r5l_kill flight4 1} {r5l_flight 4 0 punch} {r5l_kill foot5 1} {r5l_flight 5 1 punch 700} {r5l_kill flight5 1} \
        {r5l_flight 5 1 punch} {r5l_to 1021 punch} {r5l_held 1011 40} {r5l_kill clamps2 1} {r5l_flight 6 1 punch 560} {r5l_kill flight6 1} \
        {r5l_flight 6 1 punch} {r5l_kill top6 1} {r5l_to 1300 punch} {r5l_kill roof 1} {r5l_to_boss shoot} {r5l_stand 100} {r5l_kill crane 1}}] \
    d_c1 [concat [r5_way punch 0 2] {{r5l_to 541 punch} {r5l_held 531 12 D} {r5l_kill clampsd 1 {expr {"D"}}} {r5l_flight 4 0 punch} {r5l_flight 5 1 punch} {r5l_to 1021 punch} \
        {r5l_hit clampsh {r5l_held $t 1011 9999}}}] \
    d_c2 [concat [r5_way punch 0 2] {{r5l_to 541 punch} {r5l_held 531 12} {r5l_time0 clampst} {r5l_flight 4 0 punch} {r5l_flight 5 1 punch} {r5l_to 1021 punch} \
        {r5l_held 1011 10} {r5l_kill clamps1 1}}] \
    over_street {{r5l_to 320 punch} {r5l_over over}} \
    over_flight [concat [r5_way punch 0 0] {{r5l_flight 2 1 punch 820} {r5l_over over}}]]
