# tools/v9k/jy2/r4pilot.tcl (jy2, 2026-12-18): round 4, the junk yard, played on the V9990 build by keys: the courses of
# tools/mamewalk_map4.lua (step jy1's MAME pilot) on the port's RAM, with a log of every object a tick, for the next
# steps' comparison with MAME's runs.
#
# A ::bn_hook of tools/v9k/bn2/bn2.tcl (the machine, the ROM, the keys to the round's start: a D4 build's 4 key, or the
# bonus round before it). Set before it:
#   ::r4_mode  clear       the way most players go, shooting; the boss's right vehicle first, then the left; the arrest,
#                          the texts, what comes after (the run goes ::r4_after seconds past the round's end)
#              clear2      as clear, the left vehicle first
#              late        157 ticks still, then clear2: other random words, another crowd
#              high        the presses ridden, the lift up, the girders to the left, down, the lift up, down and up, the
#                          boss point, 120 ticks there
#              pair        as clear, but he waits at four places, shooting, until nobody waits for the street any more: so the
#                          hostage pair comes (a record past the queue's places is dropped at the boss point)
#              pairboss    as pair, the taker left alive until he goes: he walks past them to the boss point and fights there
#              pairfight   no shot from the lift's top to the boss point: the pair's record still waits there and they come into
#                          the fight
#              die_pair    as pair, his death with the pair alive; then on to the clear
#              quiet       no shot: a punch only at what blocks him; 1500 ticks at the boss
#              idle        no key
#              die_street, die_high, die_boss, die_press    to the place, his energy 1, still till he dies; 150 ticks of
#                          the new life
#   ::r4_fill  1 (default): his energy kept at its most (clear, late, high, quiet, the way of a death)
#   ::r4_after the seconds after the course's end (default 2)
#   ::r4_dt    seconds after he starts to die that a frame is taken at (OUT/sNNN.NNN.*, for tools/v9k/bn2/shot.py; default none)
#   ::r4_lives his lives at the round's first tick (default {}: as they come; 1: the death is the game's end)
# Writes OUT/r4_log.txt (OUT: ::bn_o):
#   "B ..."    the round's first tick: the time, the lives, the energy, the score
#   "T n t vbl keys x y st aim close camx camy edph b4t arst clrvt energy lives weapon ammo hp tmin tsec flow"  a tick (n
#              from 1: at tk_go, before its input; camx + 256: the arcade's camera)
#   "O n slot type var x y frame face act hp dead"  a live block: S the street slots, F the field slots, H the hostage's,
#              R the boss's riders
#   "L n flags x y"  the lift;  "P n k state x y v wait"  a press;  "M n k state c y x"  a magnet
#   "G n k gon x act trk hp fl aon ay aact  con cdx cact  con cdx cact"  a vehicle of the boss: its arm, its two claws
#   "D n k type kind state x y"  a solid (crate, drum, pickup) whose state changed;  "S n code" a sound;  "Q n what"  the
#              pilot's phases
#   "H n k code x y"  a shot of his;  "E n k type ..."  an enemy's bullet (its bytes 1-9)
if {![info exists ::r4_fill]} { set ::r4_fill 1 }
if {![info exists ::r4_after]} { set ::r4_after 2 }
if {![info exists ::r4_objs]} { set ::r4_objs 1 }
if {![info exists ::r4_dt]} { set ::r4_dt {} }
if {![info exists ::r4_lives]} { set ::r4_lives {} }
set ::r4_f [open [file join $::bn_o r4_log.txt] w]
proc r4_put {line} { puts $::r4_f $line }
proc r4_b {n {off 0}} { peek [expr {$::rg_label($n) + $off}] }
proc r4_w {a} { expr {[peek $a] + 256 * [peek [expr {$a + 1}]]} }
proc r4_wl {n {off 0}} { r4_w [expr {$::rg_label($n) + $off}] }
proc r4_s {v} { expr {$v > 32767 ? $v - 65536 : $v} }
foreach {n o} {type en_type x en_x y en_y frame en_frame face en_face var en_var act en_act hp en_hp dead en_dead} {
    set ::r4_o($n) [expr {$::rg_label($o) - $::rg_label(en_on)}]
}
set ::r4_sl $::rg_label(SL_LEN)
set ::r4_blk {}
for {set i 0} {$i < 2} {incr i} { lappend ::r4_blk S$i [expr {$::rg_label(sl_blk) + $i * $::r4_sl}] }
for {set i 0} {$i < 5} {incr i} { lappend ::r4_blk F$i [expr {$::rg_label(fo_blk) + $i * $::r4_sl}] }
lappend ::r4_blk H $::rg_label(H_BLK)
set ::r4_rb [expr {$::rg_label(tc_slot) + 512}]
set ::r4_g0 [expr {$::rg_label(tc_slot) + 64}]
set ::R4_MG_ST 0; set ::R4_MG_C 1; set ::R4_MG_Y 2; set ::R4_MG_X 4    ;# (msx/magnet.asm)
set ::r4_n 0
set ::r4_on 0
set ::r4_leg 0
set ::r4_legt 0
set ::r4_last -1
set ::r4_stuck 0
set ::r4_emax 0
set ::r4_keep $::r4_fill
set ::r4_end 0
array unset ::r4_sd
array unset ::r4_skip
array set ::r4_v {tslot "" tt 0 punch 0 jump "" died "" back "" walk 0 calm 0 hr 0}
set ::r4_spare {}              ;# the types he does not aim at

# the state of this tick
proc r4_state {} {
    upvar #0 ::r4_st s
    set s(x) [r4_wl rx]; set s(y) [r4_wl ry]
    set s(st) [r4_b r_state]; set s(aim) [r4_b r_aim]; set s(close) [r4_b close_any]
    set s(cx) [expr {[r4_wl cam_x] + 256}]; set s(cy) [r4_wl cam_y]
    set s(ed) [r4_b ED_PH]; set s(ar) [expr {$s(ed) >= 2 ? [r4_b AR_ST] : 0}]
    set s(ride) [expr {([r4_b r_f236] & 0x10) != 0}]
    set s(joy) [r4_b joy]
    set s(objs) {}
    foreach {k a} $::r4_blk {
        if {[peek $a] == 0} continue
        if {$k eq "H" && [r4_b h_rec] != 255 && [r4_b h_on] == 0} continue     ;# (her block's bytes are the map's then)
        lappend s(objs) [list $k [peek [expr {$a + $::r4_o(type)}]] [peek [expr {$a + $::r4_o(var)}]] [r4_w [expr {$a + $::r4_o(x)}]] \
            [r4_w [expr {$a + $::r4_o(y)}]] [peek [expr {$a + $::r4_o(frame)}]] [peek [expr {$a + $::r4_o(face)}]] \
            [peek [expr {$a + $::r4_o(act)}]] [peek [expr {$a + $::r4_o(hp)}]] [peek [expr {$a + $::r4_o(dead)}]]]
    }
    set s(v) {}
    if {$s(ed) >= 2} {
        for {set k 0} {$k < 2} {incr k} {
            set g [expr {$::r4_g0 + 48 * $k}]
            if {[peek $g] == 1 && [peek [expr {$g + 20}]] > 0} { lappend s(v) [expr {$k + 1}] [r4_w [expr {$g + 2}]] }
        }
    }
}
# --- the pilot (tools/mamewalk_map4.lua's functions)
proc r4_cycle {t go} {
    set ph [expr {$t % 8}]
    if {$ph < 3} { return $go } elseif {$ph < 5} { return ${go}A } elseif {$ph < 6} { return D }
    return DA
}
set ::R4_AIMS {{R 20 -44 12 0} {L -20 -44 -12 0} {U 4 -64 0 -16} {UR 28 -60 8.5 -11.25} {UL -16 -60 -8.5 -11.25}}
set ::R4_TGT {1 2 43 29 8 15 9 5 3}
proc r4_aim {{near 0}} {
    upvar #0 ::r4_st s
    set best 1e9
    set bk ""
    foreach o $s(objs) {
        lassign $o slot type var ox0 oy0 fr fc ac hp dead
        if {[lsearch -exact $::R4_TGT $type] < 0 || $dead || $hp == 0} continue
        if {[lsearch -exact $::r4_spare $type] >= 0} continue
        if {[info exists ::r4_skip($slot)] && $::r4_n <= $::r4_skip($slot)} continue
        if {$ox0 <= $s(cx) - 8 || $ox0 >= $s(cx) + 264 || $oy0 <= $s(cy)} continue
        if {$near && abs($ox0 - $s(x)) >= $near} continue
        set h [expr {$type == 5 ? 16 : 24}]
        foreach a $::R4_AIMS {
            lassign $a keys dx dy mx my
            set ox [expr {$ox0 - ($s(x) + $dx)}]
            set oy [expr {($oy0 - $h) - ($s(y) + $dy)}]
            set k [expr {$mx != 0 ? $ox / double($mx) : $oy / double($my)}]
            if {$k < -2 || $k > 22} continue
            if {$k < 0} { set k 0 }
            if {abs($ox - $mx * $k) <= 9 && abs($oy - $my * $k) <= 20 && $k < $best} { set best $k; set bk $keys; set bo $slot }
        }
    }
    if {$bk eq ""} { return {} }
    list $bk $bo
}
proc r4_shoot {t keys} {
    upvar #0 ::r4_st s
    set press [expr {$t % 4 < 2}]
    if {$keys eq "R" || $keys eq "L"} {
        if {($s(aim) < 4) != ($keys eq "R")} { return $keys }
        return [expr {$press ? "A" : "-"}]
    }
    expr {$press ? "${keys}A" : $keys}
}
proc r4_fire {t} {
    upvar #0 ::r4_v v
    set a [r4_aim]
    if {![llength $a]} { set v(tslot) ""; return "" }
    lassign $a k slot
    if {$slot ne $v(tslot)} { set v(tslot) $slot; set v(tt) 0 }
    incr v(tt)
    if {$v(tt) > 40} { set ::r4_skip($slot) [expr {$::r4_n + 60}]; set v(tslot) ""; return "" }
    r4_shoot $t $k
}
proc r4_punch {t go} {
    upvar #0 ::r4_st s
    set ph [expr {$t % 12}]
    if {$ph == 2} { return [expr {$s(close) ? "${go}A" : $go}] }
    if {$ph == 7} { return [expr {$s(close) ? "DA" : "D"}] }
    if {$ph >= 5 && $ph <= 9} { return D }
    return $go
}
# (jy4: a thrower up high can hold him on one spot for ever: a grenade, a step back, the same walk into the next one. After 240 ticks
# with no new ground he stops shooting and jumps on)
set ::r4_far {0 0 0}
proc r4_goto {t x how} {
    upvar #0 ::r4_st s
    set go [expr {$s(x) < $x ? "R" : "L"}]
    if {abs($s(x) - $x) <= 2} { return "" }
    set d [expr {$go eq "R" ? $s(x) : -$s(x)}]
    lassign $::r4_far leg far when
    if {$leg != $::r4_legt || $d > $far + 8} { set ::r4_far [list $::r4_legt $d $::r4_n]; set when $::r4_n }
    if {$s(st) != 0} { return $go }
    if {$::r4_n - $when > 240} { return [expr {$s(joy) & 0x20 ? $go : "${go}J"}] }
    if {$s(ride) && $s(y) > 612 && $s(y) < 740 && $::r4_stuck >= 4} { return U }
    if {$::r4_stuck >= 14 && !($s(joy) & 0x20)} { return ${go}J }
    if {$how eq "shoot"} {
        set k [r4_fire $t]
        if {$k ne ""} { return $k }
        return [r4_cycle $t $go]
    } elseif {$how eq "punch"} {
        if {$::r4_stuck < 6 && !$::r4_v(punch)} { return $go }
        set ::r4_v(punch) [expr {$t % 12 != 11}]
        if {$::r4_v(punch)} { return [r4_punch $t $go] }
    }
    return $go
}
proc r4_lim {v lo hi} { expr {$v < $lo ? $lo : $v > $hi ? $hi : $v} }
proc r4_fight {t order} {
    upvar #0 ::r4_st s
    upvar #0 ::r4_v v
    array unset veh
    array set veh $s(v)
    set o ""
    foreach k $order { if {[info exists veh($k)]} { set o $k; break } }
    if {$s(st) == 1 && $v(jump) ne ""} {
        set n [expr {$t - $v(jump)}]
        return [expr {($n >= 3 && $n <= 25 && $n % 4 < 2) ? "A" : "-"}]
    }
    if {$s(st) == 3} { return [expr {$t % 2 == 0 ? "A" : "-"}] }
    if {$s(st) != 0} { return - }
    if {$v(jump) ne "" && $t - $v(jump) <= 3} { return - }
    set v(jump) ""
    set a [r4_aim 130]
    if {[llength $a]} { return [r4_shoot $t [lindex $a 0]] }
    if {$o eq ""} { return - }
    set ox $veh($o)
    set right [expr {$o == 1}]
    set want [expr {$right ? [r4_lim [expr {$ox - 112}] 1826 1930] : [r4_lim [expr {$ox + 112}] 1910 2014]}]
    if {abs($s(x) - $want) > ($v(walk) ? 4 : 12)} { set v(walk) 1; return [expr {$s(x) < $want ? "R" : "L"}] }
    set v(walk) 0               ;# (4 and 12: at the edge of one figure he would turn left and right for ever)
    if {($s(aim) < 4) != $right} { return [expr {$right ? "R" : "L"}] }
    if {$ox > $s(cx) + 4 && $ox < $s(cx) + 252} {
        if {$s(joy) & 0x20} { return - }
        set v(jump) $t
        return J
    }
    return -
}
# the legs: each returns its keys, "" when it is over
proc r4l_to_boss {t how} {
    upvar #0 ::r4_st s
    if {$s(ed) != 0} { return "" }
    if {$s(x) >= 1468 && $s(x) <= 1492 && $s(y) > 612} {
        if {$s(st) != 0} { return - }
        if {$s(ride)} { return U }
    }
    r4_goto $t 3000 $how
}
proc r4l_to {t x how} { r4_goto $t $x $how }
proc r4l_stand {t n {keys -}} { expr {$::r4_n - $::r4_legt >= $n ? "" : $keys} }
proc r4l_sweep {t n} {
    upvar #0 ::r4_st s
    upvar #0 ::r4_v v
    if {$::r4_n - $::r4_legt > $n} { return "" }
    if {[r4_b sp_q] || [r4_b q_ndef] || [r4_b sl_blk]} { set v(calm) 0 } elseif {[incr v(calm)] > 40} { set v(calm) 0; return "" }
    if {$s(st) != 0} { return - }
    set k [r4_fire $t]
    if {$k ne ""} { return $k }
    expr {$s(close) && $t % 4 < 2 ? "A" : "-"}
}
proc r4l_pair {t n} { if {[r4_b h_rec] == 255} { return "" }; r4l_sweep $t $n }
proc r4l_spare {t types} { set ::r4_spare $types; return "" }
proc r4l_fight {t order} {
    if {$::r4_st(ar)} { return - }
    r4_fight $t $order
}
proc r4l_lift {t key} {
    upvar #0 ::r4_st s
    if {$::r4_n - $::r4_legt > 900} { return "" }
    if {abs($s(x) - 1480) > 6 && !$s(ride)} { return [r4_goto $t 1480 ""] }
    if {$s(st) != 0} { return - }
    if {$key eq "U" && $s(y) <= 617 || $key eq "D" && $s(y) >= 735} { return "" }
    return $key
}
proc r4l_leap {t x edge {n 200}} {
    upvar #0 ::r4_st s
    if {$::r4_n - $::r4_legt > $n} { return "" }
    set go [expr {$s(x) < $x ? "R" : "L"}]
    if {abs($s(x) - $x) <= 4 && $s(st) == 0} { return "" }
    if {$s(st) == 0 && ($go eq "L" && $s(x) <= $edge || $go eq "R" && $s(x) >= $edge) && !($s(joy) & 0x20)} { return ${go}J }
    return $go
}
proc r4l_die {t {what ""}} {
    upvar #0 ::r4_st s
    upvar #0 ::r4_v v
    set ::r4_keep 0
    if {$::r4_n == $::r4_legt && $s(st) != 6} { poke $::rg_label(r_energy) 1 }
    if {$s(st) == 6 && $v(died) eq ""} {
        set v(died) $::r4_n
        r4_put "Q $::r4_n dying $s(x) $s(y) lives [r4_b lives] t [format %.3f [machine_info time]]"
        foreach d $::r4_dt { after time $d [list bn_shot [file join $::bn_o [format s%07.3f [expr {[machine_info time] + $d}]]] bn_state] }
    }
    if {$v(died) ne "" && $s(st) != 6} {
        if {$v(back) eq ""} { set v(back) $::r4_n; r4_put "Q $::r4_n back $s(x) $s(y) lives [r4_b lives] t [format %.3f [machine_info time]]" }
        set ::r4_keep 1
        if {$::r4_n - $v(back) >= 150} { return "" }
    }
    if {$v(died) eq "" && $s(st) == 0 && $what eq "chase"} { return [r4_goto $t 3000 ""] }
    return -
}
array set ::r4_walks {
    clear {{r4l_to_boss shoot} {r4l_fight {1 2}}}
    clear2 {{r4l_to_boss shoot} {r4l_fight {2 1}}}
    late {{r4l_stand 157} {r4l_to_boss shoot} {r4l_fight {2 1}}}
    pair {{r4l_to 1250 shoot} {r4l_sweep 600} {r4l_to 1400 shoot} {r4l_sweep 900} {r4l_lift U} {r4l_to 1560 shoot} {r4l_sweep 600}
          {r4l_to 1600 shoot} {r4l_sweep 900} {r4l_to_boss shoot} {r4l_fight {1 2}}}
    pairboss {{r4l_to 1250 shoot} {r4l_sweep 600} {r4l_to 1400 shoot} {r4l_sweep 900} {r4l_lift U} {r4l_to 1560 shoot} {r4l_sweep 600}
          {r4l_to 1600 shoot} {r4l_pair 900} {r4l_spare 3} {r4l_to 1740 walk} {r4l_to_boss punch} {r4l_fight {1 2}}}
    pairfight {{r4l_to 1250 shoot} {r4l_sweep 600} {r4l_to 1400 shoot} {r4l_sweep 900} {r4l_lift U} {r4l_to 1560 shoot}
          {r4l_to_boss punch} {r4l_fight {1 2}}}
    die_pair {{r4l_to 1250 shoot} {r4l_sweep 600} {r4l_to 1400 shoot} {r4l_sweep 900} {r4l_lift U} {r4l_to 1560 shoot} {r4l_sweep 600}
          {r4l_to 1600 shoot} {r4l_pair 900} {r4l_die} {r4l_to_boss shoot} {r4l_fight {1 2}}}
    quiet {{r4l_to_boss punch} {r4l_stand 1500}}
    idle {{r4l_stand 100000}}
    high {{r4l_to 807 punch} {r4l_stand 330} {r4l_to 919 punch} {r4l_stand 330} {r4l_to 1470 punch} {r4l_lift U}
          {r4l_stand 20} {r4l_leap 1430 1468} {r4l_to 1318 punch} {r4l_stand 60} {r4l_leap 1250 1316 160} {r4l_stand 30}
          {r4l_to 1470 punch} {r4l_lift U} {r4l_lift D} {r4l_stand 20} {r4l_lift U} {r4l_to_boss punch} {r4l_stand 120}}
    die_street {{r4l_to 1250 punch} {r4l_die}}
    die_high {{r4l_to 1470 punch} {r4l_lift U} {r4l_stand 20} {r4l_leap 1400 1476} {r4l_die}}
    die_press {{r4l_to 752 shoot} {r4l_die chase}}
    die_boss {{r4l_to_boss shoot} {r4l_stand 160} {r4l_die}}
}
proc r4_tick {} {
    if {$::r4_end || [r4_b st_map] != 4 || [r4_b st_round] != 4} return
    incr ::r4_n
    set n $::r4_n
    if {!$::r4_on} {
        set ::r4_on 1
        r4_put [format "B t %.4f vbl %d lives %d energy %d emax %d score %02x%02x%02x%02x mode %s" [machine_info time] [r4_b vbl_count] \
            [r4_b lives] [r4_b r_energy] [r4_b r_emax] [r4_b score] [r4_b score 1] [r4_b score 2] [r4_b score 3] $::r4_mode]
        set ::r4_legt 1
        if {$::r4_lives ne ""} { poke $::rg_label(lives) $::r4_lives }
    }
    if {$::r4_keep} {
        set e [r4_b r_energy]
        set m [r4_b r_emax]
        if {$e < $m} { poke $::rg_label(r_energy) $m }
    }
    r4_state
    set hr [r4_b h_rec]
    if {$hr != $::r4_v(hr)} { set ::r4_v(hr) $hr; r4_put "Q $n h_rec $hr" }
    upvar #0 ::r4_st s
    if {$s(x) == $::r4_last && $s(st) == 0} { incr ::r4_stuck } else { set ::r4_stuck 0 }
    set ::r4_last $s(x)
    set k ""
    set legs $::r4_walks($::r4_mode)
    while {$::r4_leg < [llength $legs]} {
        set l [lindex $legs $::r4_leg]
        set k [[lindex $l 0] [expr {$n + 1}] {*}[lrange $l 1 end]]
        if {$k ne ""} break
        r4_put "Q $n leg $::r4_leg ends $s(x) $s(y) t [format %.3f [machine_info time]]"
        incr ::r4_leg
        set ::r4_legt $n
    }
    if {$k eq ""} { rg_press -; r4_put "Q $n the course's end"; set ::r4_end 1; r4_fin; return }
    rg_press $k
    r4_line $n $k
}
proc r4_line {n k} {
    upvar #0 ::r4_st s
    r4_put [format "T %d %.4f %d %s %d %d %d %d %d %d %d %d %d %d %d %d %d %d %02x %d %x %02x %d" $n [machine_info time] [r4_b vbl_count] $k \
        $s(x) $s(y) $s(st) $s(aim) $s(close) [expr {$s(cx) - 256}] $s(cy) $s(ed) [r4_wl ED_PH 3] $s(ar) [r4_wl clr_vt] [r4_b r_energy] \
        [r4_b lives] [r4_b wp_cur] [r4_b wp_ammo] [r4_b b_hp] [r4_b t_min] [r4_b t_sec] [r4_b flow]]
    if {!$::r4_objs} return
    foreach o $s(objs) { r4_put "O $n $o" }
    if {$s(ed) >= 2} {
        for {set i 0} {$i < 4} {incr i} {
            set a [expr {$::r4_rb + $i * $::r4_sl}]
            if {[peek $a]} {
                r4_put "O $n R$i [peek [expr {$a + $::r4_o(type)}]] [peek [expr {$a + $::r4_o(var)}]] [r4_w [expr {$a + $::r4_o(x)}]] [r4_w [expr {$a + $::r4_o(y)}]] [peek [expr {$a + $::r4_o(frame)}]] [peek [expr {$a + $::r4_o(face)}]] [peek [expr {$a + $::r4_o(act)}]] [peek [expr {$a + $::r4_o(hp)}]] [peek [expr {$a + $::r4_o(dead)}]]"
            }
        }
        for {set i 0} {$i < 2} {incr i} {
            set g [expr {$::r4_g0 + 48 * $i}]
            set l "G $n $i [peek $g] [r4_w [expr {$g + 2}]]"
            foreach o {6 12 20 21 27} { append l " [peek [expr {$g + $o}]]" }
            append l " [r4_w [expr {$g + 29}]] [peek [expr {$g + 33}]]"
            foreach c {34 41} { append l "  [peek [expr {$g + $c}]] [r4_s [r4_w [expr {$g + $c + 2}]]] [peek [expr {$g + $c + 4}]]" }
            r4_put $l
        }
    }
    set lf $::rg_label(LF_RAM)
    r4_put "L $n [peek $lf] [r4_w [expr {$lf + 2}]] [r4_w [expr {$lf + 4}]]"
    for {set i 0} {$i < 2} {incr i} {
        set p [expr {$::rg_label(PRS) + $i * $::rg_label(PR_LEN)}]
        if {[peek $p]} { r4_put "P $n $i [peek $p] [r4_w [expr {$p + 1}]] [r4_w [expr {$p + 3}]] [peek [expr {$p + 5}]] [peek [expr {$p + 9}]]" }
    }
    for {set i 0} {$i < 3} {incr i} {
        set m [expr {$lf + 56 + 8 * $i}]
        if {[peek [expr {$m + $::R4_MG_ST}]]} {
            r4_put "M $n $i [peek [expr {$m + $::R4_MG_ST}]] [peek [expr {$m + $::R4_MG_C}]] [r4_w [expr {$m + $::R4_MG_Y}]] [r4_w [expr {$m + $::R4_MG_X}]]"
        }
    }
    set sd [expr {$::rg_label(H_BLK) + 41}]
    set ob [expr {$::rg_label(PAL_RAM) + 96}]
    for {set i 0} {$i < 17} {incr i} {
        set v [peek [expr {$sd + $i}]]
        set a [expr {$ob + 16 * $i}]
        set y [r4_w [expr {$a + 7}]]
        set z "$v [peek $a] [peek [expr {$a + 1}]] [r4_w [expr {$a + 5}]] $y"
        if {![info exists ::r4_sd($i)] || $::r4_sd($i) ne $z} {
            if {$v || [info exists ::r4_sd($i)]} { r4_put "D $n $i [peek $a] [peek [expr {$a + 1}]] $v [r4_w [expr {$a + 5}]] $y" }
            set ::r4_sd($i) $z
        }
    }
    for {set i 0} {$i < $::rg_label(NSHOTS)} {incr i} {
        set a [expr {$::rg_label(shots) + $::rg_label(SHOT_LEN) * $i}]
        if {[peek $a] != 255} { r4_put "H $n $i [peek $a] [r4_w [expr {$a + 2}]] [r4_w [expr {$a + 5}]]" }
    }
    for {set i 0} {$i < $::rg_label(EB_N)} {incr i} {
        set a [expr {$::rg_label(eb_tab) + 16 * $i}]
        if {[peek $a]} { r4_put "E $n $i [peek $a] [rg_bytes memory [expr {$a + 1}] 9]" }
    }
}
proc r4_fin {} {
    r4_put "Q $::r4_n end t [format %.3f [machine_info time]]"
    flush $::r4_f
    after time $::r4_after r4_stop
}
proc r4_stop {} {
    if {![info exists ::r4_f]} return
    close $::r4_f
    unset ::r4_f
    foreach l [split [after info] \n] { if {[regexp {^(after#\d+)} $l -> id]} { after cancel $id } }
    bn_done
}
proc r4_flow {} {
    if {!$::r4_on || $::r4_end} return
    r4_put "Q $::r4_n flow $::wp_last_value t [format %.3f [machine_info time]]"
    if {$::wp_last_value == 1 || $::wp_last_value == 2} { set ::r4_end 1; rg_press -; r4_fin }
}
proc r4_sfx {} { if {$::r4_on && !$::r4_end} { r4_put [format "S %d %02X" $::r4_n [reg a]] } }
proc r4_go {} { if {[catch r4_tick e]} { r4_put "ERR $::r4_n $e: [lindex [split $::errorInfo \n] 2]" } }
debug set_bp $::rg_label(tk_go) {} r4_go
debug set_bp $::rg_label(sfx) {} r4_sfx
debug set_watchpoint write_mem $::rg_label(flow) {} r4_flow
