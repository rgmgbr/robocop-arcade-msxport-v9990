# tools/v9k/jy8/deaths.tcl (jy8, 2026-12-18): round 4, his deaths wherever a player can die, with every V9990 frame of each window, for
# tools/v9k/jy8/j8win.py. Part of a ::bn_hook of tools/v9k/bn2/bn2.tcl, after tools/v9k/jy5/r4crowd.tcl, tools/v9k/jy4/burst.tcl and
# tools/v9k/jy4/j4run.tcl (::j4_every 0: the rules' bytes of every picture, no frames of its own).
#
# New legs for the pilot (tools/v9k/jy2/r4pilot.tcl):
#   r4l_kill NAME COND ?KEYS? ?AFTER?   KEYS (a script's result, {-} none; s() is his state) until COND holds; then his energy 0 in that
#                      tick, as if a hit had taken the rest; every frame from the 11th tick of his state 6 to 8 frames after the opening's
#                      end into OUT/NAME.jyb; AFTER ticks of the new life (default 40), his lives as they were
#   r4l_time0 NAME     the same, with the clock put at 0:01 in place of his energy
#   r4l_hit NAME KEYS ?AFTER?   the same by a hit of the game's own: his energy 1 until one comes, so that he dies in its flash
#   r4l_w WEAPON       that weapon in his hand from then on (0: his own again), as if picked up
# Lines in OUT/bn_log.txt: "win NAME EVENT ...": dying, $30 (each), close (its call), black, first (the first picture is there), open, end.
if {![info exists ::j8_lives]} { set ::j8_lives 0 }
set ::j8_name ""
set ::j8_wp {}
foreach k {35 37} { if {![info exists ::bl${k}]} { bn_labels $k } }
proc j8_log {what} { if {$::j8_name ne ""} { bn_log "win $::j8_name $what tick $::r4_n x [r4_wl rx] y [r4_wl ry] npic [r4_w 0x3902]" } }
# a burst beside j4run.tcl's own file
proc j8_burst {name n} {
    if {$::jb_on} { bn_log "win $name NO BURST: another one runs"; return }
    set ::j8_sv [list $::jb_f $::jb_keep]
    set ::jb_keep 0
    jb_now $name $n
}
catch {rename j8_jb_end {}}
rename jb_end j8_jb_end
proc jb_end {} {
    j8_jb_end
    if {!$::jb_on && [info exists ::j8_sv]} { lassign $::j8_sv ::jb_f ::jb_keep; unset ::j8_sv }
}
proc j8_dead {name} {
    upvar #0 ::r4_st s
    upvar #0 ::r4_v v
    # v(j8) the phase: 0 asked, 1 dying, 2 back
    if {$v(j8) == 0 && $s(st) == 6} { set v(j8) 1; set v(j8n) $::r4_n; set ::j8_name $name; j8_log dying }
    if {$v(j8) == 1 && $s(st) == 6 && $::r4_n - $v(j8n) == 10} { j8_burst $name 600 }
    if {$v(j8) == 1 && $s(st) != 6} { set v(j8) 2; set v(j8n) $::r4_n; set ::r4_keep 1 }
    return $v(j8)
}
proc r4l_kill {t name cond {keys {}} {after 40}} {
    upvar #0 ::r4_st s
    upvar #0 ::r4_v v
    if {$::r4_n == $::r4_legt || ![info exists v(j8)]} { set v(j8) -1; set v(j8l) [r4_b lives] }
    if {$v(j8) < 0} {
        if {![expr $cond]} { set k [expr {$keys eq "" ? "-" : [eval $keys]}]; return [expr {$k eq "" ? "-" : $k}] }
        set v(j8) 0
        set ::r4_keep 0
        poke $::rg_label(r_energy) 0
        if {[r4_b lives] < 2} { poke $::rg_label(lives) 3 }
        r4_put "Q $::r4_n kill $name $s(x) $s(y) st $s(st) ride $s(ride) lives [r4_b lives]"
    }
    if {[j8_dead $name] == 2 && $::r4_n - $v(j8n) >= $after} {
        poke $::rg_label(lives) $v(j8l)
        unset v(j8)
        return ""
    }
    return -
}
proc r4l_hit {t name {keys {}} {after 40}} {
    upvar #0 ::r4_st s
    upvar #0 ::r4_v v
    if {$::r4_n == $::r4_legt || ![info exists v(j8)]} { set v(j8) 0; set v(j8l) [r4_b lives]; set ::r4_keep 0; r4_put "Q $::r4_n hit $name" }
    if {$v(j8) == 0 && $s(st) != 6} {
        if {[r4_b r_energy] > 1} { poke $::rg_label(r_energy) 1 }       ;# (never from 0: the rules see a hit's 0 a tick later)
        if {[r4_b lives] < 2} { poke $::rg_label(lives) 3 }
        set k [expr {$keys eq "" ? "-" : [eval $keys]}]
        if {[j8_dead $name] == 0} { return [expr {$k eq "" ? "-" : $k}] }
    }
    if {[j8_dead $name] == 2 && $::r4_n - $v(j8n) >= $after} {
        poke $::rg_label(lives) $v(j8l)
        unset v(j8)
        return ""
    }
    return -
}
proc r4l_time0 {t name {after 40}} {
    upvar #0 ::r4_v v
    if {$::r4_n == $::r4_legt || ![info exists v(j8)]} {
        set v(j8) 0
        poke $::rg_label(t_min) 0
        poke $::rg_label(t_sec) 1
        r4_put "Q $::r4_n time0 $name"
    }
    if {[j8_dead $name] == 2 && $::r4_n - $v(j8n) >= $after} { unset v(j8); return "" }
    return -
}
proc r4l_w {t w {n 0x15}} { set ::j8_wp [expr {$w ? [list $w $n] : {}}]; if {!$w} { poke $::rg_label(wp_cur) 0 }; return "" }
proc j8_prs {k {o 5}} { r4_b PRS [expr {$k * $::rg_label(PR_LEN) + $o}] }
proc j8_py {k} { r4_wl PRS [expr {$k * $::rg_label(PR_LEN) + 3}] }
proc j8_ball {} {
    for {set i 0} {$i < $::rg_label(NSHOTS)} {incr i} {
        set c [peek [expr {$::rg_label(shots) + $::rg_label(SHOT_LEN) * $i}]]
        if {$c >= 48 && $c < 64} { return 1 }           ;# (the fireballs: codes 48-63)
    }
    return 0
}
# a window's events
proc j8_ev {what} { if {$::j8_name ne ""} { j8_log $what } }
bn_bp 37 sh_lcl {j8_ev close}
bn_bp 37 sh_lopen {j8_ev first}
bn_bp 37 s4_sh0 {j8_ev open}
bn_bp 37 s4_doff {j8_ev black}
debug set_bp $::rg_label(sfx) {[reg a] == 0x30} {j8_ev sound30}
debug set_bp $::rg_label(mn_lq) {} { if {$::j8_name ne ""} { j8_log end; set ::j8_name ""; if {$::jb_on} { set ::jb_n [expr {$::jb_i + 9}] } } }
catch {rename j8_tick0 {}}
rename r4_tick j8_tick0
proc r4_tick {} {
    if {[llength $::j8_wp] && [r4_b st_map] == 4 && !$::r4_end} {
        poke $::rg_label(wp_cur) [lindex $::j8_wp 0]
        poke $::rg_label(wp_ammo) [lindex $::j8_wp 1]
    }
    j8_tick0
}
set ::J8_JUMP {expr {$s(joy) & 0x20 ? "-" : "J"}}
array set ::r4_walks [list \
    d_street [list {r4l_kill first 1} {r4l_to 400 punch} {r4l_kill street 1} {r4l_kill again 1 {} 3} {r4l_kill again2 1 {} 30} \
        [list r4l_kill jump {$s(st) == 1} $::J8_JUMP] {r4l_w 3} {r4l_to 470 punch} \
        {r4l_kill ball {[j8_ball]} {r4_shoot $t R}} {r4l_w 0} {r4l_to 600 punch} {r4l_kill belt {$s(x) > 590 && $s(x) < 700}} \
        {r4l_time0 time0}] \
    d_press {{r4l_to 740 punch} {r4l_kill ride0 {$s(st) == 0 && abs($s(x) - 807) < 24 && $s(y) < 720 && $s(y) > 680} {r4_goto $t 807 punch}} \
        {r4l_to 752 punch} {r4l_kill under0 {$s(st) == 0 && abs($s(x) - 807) < 20 && $s(y) > 745 && [j8_py 0] < 735} \
            {expr {[j8_py 0] < 690 || $s(x) > 775 ? [r4_goto $t 807 punch] : "-"}}} \
        {r4l_kill ride1 {$s(st) == 0 && abs($s(x) - 919) < 40 && $s(y) < 720 && $s(y) > 680} \
            {expr {[j8_py 1] > 742 || $s(x) < 872 || $s(y) < 745 ? [r4_goto $t 919 punch] : "-"}}} \
        {r4l_to 864 punch} {r4l_kill under1 {$s(st) == 0 && abs($s(x) - 919) < 20 && $s(y) > 745 && [j8_py 1] < 735} \
            {expr {[j8_py 1] < 690 || $s(x) > 887 ? [r4_goto $t 919 punch] : "-"}}}} \
    d_high {{r4l_to 1470 punch} {r4l_kill lift {$s(ride) && $s(y) < 700 && $s(y) > 640} {expr {$s(st) ? "-" : $s(ride) ? "U" : [r4_goto $t 1480 ""]}}} \
        {r4l_lift U} {r4l_stand 20} {r4l_leap 1430 1474} {r4l_kill left 1} {r4l_to 1318 punch} {r4l_kill girder 1} \
        {r4l_to 1470 punch} {r4l_lift U} {r4l_to 1590 punch} {r4l_kill upper 1}} \
    d_hit {{r4l_stand 30} {r4l_hit hit0} {r4l_to 900 punch} {r4l_hit hit1} {r4l_to 1180 punch} {r4l_hit hit2 {r4_goto $t 1250 punch}} \
        {r4l_to 1470 punch} {r4l_lift U} {r4l_to 1590 punch} {r4l_hit hit3} {r4l_hit hit4}} \
    d_pair {{r4l_to 1250 shoot} {r4l_sweep 600} {r4l_to 1400 shoot} {r4l_sweep 900} {r4l_lift U} {r4l_to 1560 shoot} {r4l_sweep 600} \
        {r4l_to 1600 shoot} {r4l_pair 900} {r4l_kill pair 1} {r4l_to_boss shoot}}]
