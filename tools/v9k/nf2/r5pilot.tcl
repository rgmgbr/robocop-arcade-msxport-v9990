# tools/v9k/nf2/r5pilot.tcl (nf2, 2026-12-19): round 5, the narcotics factory, played on the V9990 build by keys: the courses of
# tools/mamewalk_map3.lua (step nf1's MAME pilot) on the port's RAM, with a log of every object a tick, for the next steps and the
# comparison with MAME's runs. The form is tools/v9k/jy2/r4pilot.tcl's.
#
# A ::bn_hook of tools/v9k/bn2/bn2.tcl (the machine, the ROM, the keys to the round's start: a D4 build's 5 key, or round 4 before it). Set
# before it:
#   ::r5_mode  clear      the way most players go, shooting, to the crane's end; the texts, what comes after (::r5_after seconds)
#              quiet      the same way with no shot (a punch only at what blocks him, the struggle in the clamps); 1500 ticks at the crane
#              flights    quiet: the street to its end, then every flight climbed, walked down and climbed again
#              clamps     quiet: the first clamps met, two windows of their hold lost, then the struggle; the second pair the same way, a window won
#                         and one lost
#              idle       no key
#              die_street, die_flight, die_clamps, die_crane    to the place (the third floor's clamps hold him), his energy 1, still till he dies
#                         (nobody in 300 ticks: TIME runs out), then 150 ticks of the new life
#   ::r5_fill  1 (default): his energy kept at its most on the way
#   ::r5_after the seconds after the course's end (default 2)
#   ::r5_dt    seconds after he starts to die that a frame is taken at (OUT/sNNN.NNN.*, for tools/v9k/bn2/shot.py; default none)
#   ::r5_lives his lives at the round's first tick (default {}: as they come; 1: the death is the game's end)
#   ::r5_pics  ticks that a frame is taken at (OUT/tNNNNN.*, with what tools/v9k/nf2/r5lay.py asks for; default none); "every N": every Nth
#   ::r5_then  1: after the course's end the pilot lets the game go on and stops at the next round's first tick, or ::r5_after seconds on
# Writes OUT/r5_log.txt (OUT: ::bn_o):
#   "B ..."    the round's first tick: the time, the lives, the energy, the score, the weapon
#   "T n t vbl keys x y st aim close camx camy edph cqt energy lives weapon ammo hp tmin tsec flow"  a tick (n from 1: at tk_go, before its
#              input; camx + 256: the arcade's camera)
#   "O n slot type var x y frame face act hp dead"  a live block: S the street slots, C the crowd's (msx/ram.inc XS_B2, XS_BB), F the slabs and the
#              clamps (msx/far17.asm: SB_ON), H the hostage's, R the operator
#   "K n on x hp fl st  bon bx by ang r"  the crane: the cab, the ball;  "X n k pic t x y" an explosion's place (EX5)
#   "Z n w t p need esc grip push"  the clamps' hold (ST3)
#   "D n k type kind state x y"  a solid whose state changed;  "S n code" a sound;  "Q n what" the pilot's phases
#   "H n k code x y"  a shot of his;  "E n k type ..." an enemy's bullet (its bytes 1-9)
#   "N n rec slot camx"  a record made (msx/enemies.asm en_spawn);  "U n q0 q1 q2" the queues when they change;  "Y n score"
foreach {v d} {r5_mode clear r5_fill 1 r5_after 2 r5_dt {} r5_lives {} r5_pics {} r5_then 0 r5_objs 1} { if {![info exists ::$v]} { set ::$v $d } }
set ::r5_f [open [file join $::bn_o r5_log.txt] w]
proc r5_put {line} { puts $::r5_f $line }
proc r5_b {n {off 0}} { peek [expr {$::rg_label($n) + $off}] }
# the crowd's second run of slots (XS_BB) lies in page 0: with the rules' page (msx/v9k/v9rul5.inc) the ticks have theirs in the mapper's segment 15,
# which page 0 shows inside a tick alone, and the picture a copy of its last turn. From the round's first tick on (tk_go's call is t4_ti's) it is read there
catch {unset ::r5_ti}
catch { if {![array exists ::bl43]} { bn_labels 43 }; set ::r5_ti $::bl43(t4_ti) }
proc r5_pk {a} {
    if {$a < 0x100 && [info exists ::r5_ti]} {
        set g [expr {$::rg_label(tk_go) + 1}]
        if {[peek $g] + 256 * [peek [expr {$g + 1}]] == $::r5_ti} { return [debug read {Main RAM} [expr {15 * 16384 + $a}]] }
    }
    peek $a
}
proc r5_w {a} { expr {[r5_pk $a] + 256 * [r5_pk [expr {$a + 1}]]} }
proc r5_wl {n {off 0}} { r5_w [expr {$::rg_label($n) + $off}] }
foreach {n o} {type en_type x en_x y en_y frame en_frame face en_face var en_var act en_act hp en_hp dead en_dead} {
    set ::r5_o($n) [expr {$::rg_label($o) - $::rg_label(en_on)}]
}
set ::r5_sl $::rg_label(SL_LEN)
set ::r5_sb $::rg_label(LF_RAM)                ;# (msx/far17.asm SB_ON)
set ::r5_vn [expr {$::rg_label(tc_slot) + 64}] ;# (msx/crane.asm VN)
set ::r5_blk {}                                ;# slot, its on byte, its block
for {set i 0} {$i < 2} {incr i} { set a [expr {$::rg_label(sl_blk) + $i * $::r5_sl}]; lappend ::r5_blk S$i $a $a }
for {set i 0} {$i < 5} {incr i} { lappend ::r5_blk F$i [expr {$::r5_sb + $i}] [expr {$::rg_label(fo_blk) + $i * $::r5_sl}] }
for {set i 0} {$i < 9} {incr i} { set a [expr {$::rg_label(XS_B2) + $i * $::r5_sl}]; lappend ::r5_blk C[expr {8 + $i}] $a $a }
for {set i 0} {$i < 6} {incr i} { set a [expr {$::rg_label(XS_BB) + $i * $::r5_sl}]; lappend ::r5_blk C[expr {17 + $i}] $a $a }
lappend ::r5_blk H $::rg_label(H_BLK) $::rg_label(H_BLK)
foreach {v d} {r5_n 0 r5_on 0 r5_leg 0 r5_legt 0 r5_last -1 r5_stuck 0 r5_moving 0 r5_end 0 r5_q "" r5_score ""} { set ::$v $d }
set ::r5_keep $::r5_fill
array unset ::r5_sd
array unset ::r5_skip
array set ::r5_v {tslot "" tt 0 punch 0 died "" back "" on 0 since 0 try 0 held "" hr -1}

# what a frame's .v9state says for tools/v9k/nf2/r5lay.py: the camera, and from page 0's segment (9) the late flight's switch, the scene, the roof's
proc r5_p0 {a} { debug read {Main RAM} [expr {9 * 16384 + $a}] }
proc r5_shown {} {
    format "n %d cam %d %d map %d win %d late %d scn %d cab %s | %s" $::r5_n [r5_wl cam_x] [r5_wl cam_y] [r5_b st_map] \
        [expr {!$::r5_on || [r5_b flow] != 0 || [peek $::bl9(V9_HOLD)] != 0 || [r5_b r_state] == 6}] [expr {[r5_p0 $::R5_LATE] != 0}] [r5_p0 $::R5_SCN] \
        [expr {[r5_p0 $::R5_AR] ? "1" : "-"}] [bn_state]
}
set ::R5_LATE 0x1B9F        ;# (msx/v9k/v9ram5.inc m5_late)
set ::R5_AR 0x1B8A          ;# (msx/v9k/v9ram4.inc M4_AR)
set ::R5_SCN 0x3947         ;# (FAR31's scn_cur)

proc r5_state {} {
    upvar #0 ::r5_st s
    set s(x) [r5_wl rx]; set s(y) [r5_wl ry]
    set s(st) [r5_b r_state]; set s(aim) [r5_b r_aim]; set s(close) [r5_b close_any]
    set s(cx) [expr {[r5_wl cam_x] + 256}]; set s(cy) [r5_wl cam_y]
    set s(ed) [r5_b ED_PH]
    set s(joy) [r5_b joy]
    set s(objs) {}
    foreach {k on a} $::r5_blk {
        if {[r5_pk $on] == 0} continue
        if {$k eq "H" && [r5_b h_rec] != 255} continue
        lappend s(objs) [list $k [r5_pk [expr {$a + $::r5_o(type)}]] [r5_pk [expr {$a + $::r5_o(var)}]] [r5_w [expr {$a + $::r5_o(x)}]] \
            [r5_w [expr {$a + $::r5_o(y)}]] [r5_pk [expr {$a + $::r5_o(frame)}]] [r5_pk [expr {$a + $::r5_o(face)}]] \
            [r5_pk [expr {$a + $::r5_o(act)}]] [r5_pk [expr {$a + $::r5_o(hp)}]] [r5_pk [expr {$a + $::r5_o(dead)}]]]
    }
    set s(cab) {}
    if {$s(ed) >= 2 && [peek $::r5_vn] == 1} { set s(cab) [list [r5_w [expr {$::r5_vn + 2}]] 431] }
}
# --- the pilot (tools/mamewalk_map3.lua's functions)
proc r5_cycle {t go} {
    set ph [expr {$t % 8}]
    if {$ph < 3} { return $go } elseif {$ph < 5} { return ${go}A } elseif {$ph < 6} { return D }
    return DA
}
set ::R5_AIMS {{R 20 -44 12 0} {L -20 -44 -12 0} {U 4 -64 0 -16} {UR 28 -60 8.5 -11.25} {UL -16 -60 -8.5 -11.25}}
set ::R5_TGT {1 2 43 29 15 9 3}
proc r5_line {x y hw hh max} {                  ;# the first aim whose line meets the box (x, y; half hw, hh): {ticks keys}
    upvar #0 ::r5_st s
    set best 1e9; set bk ""
    foreach a $::R5_AIMS {
        lassign $a keys dx dy mx my
        set ox [expr {$x - ($s(x) + $dx)}]
        set oy [expr {$y - ($s(y) + $dy)}]
        set k [expr {$mx != 0 ? $ox / double($mx) : $oy / double($my)}]
        if {$k < -2 || $k > $max} continue
        if {$k < 0} { set k 0 }
        if {abs($ox - $mx * $k) <= $hw && abs($oy - $my * $k) <= $hh && $k < $best} { set best $k; set bk $keys }
    }
    list $best $bk
}
proc r5_aim {{near 0}} {
    upvar #0 ::r5_st s
    set best 1e9; set bk ""; set bo ""
    foreach o $s(objs) {
        lassign $o slot type var ox oy fr fc ac hp dead
        if {[lsearch -exact $::R5_TGT $type] < 0 || $dead || $hp == 0} continue
        if {[info exists ::r5_skip($slot)] && $::r5_n <= $::r5_skip($slot)} continue
        if {$ox <= $s(cx) - 8 || $ox >= $s(cx) + 264 || $oy <= $s(cy)} continue
        if {$near && abs($ox - $s(x)) >= $near} continue
        lassign [r5_line $ox [expr {$oy - 24}] 9 20 22] k keys
        if {$keys ne "" && $k < $best} { set best $k; set bk $keys; set bo $slot }
    }
    if {$bk eq ""} { return {} }
    list $bk $bo
}
proc r5_shoot {t keys} {
    upvar #0 ::r5_st s
    set press [expr {$t % 4 < 2}]
    if {$keys eq "R" || $keys eq "L"} {
        if {($s(aim) < 4) != ($keys eq "R")} { return $keys }
        return [expr {$press ? "A" : "-"}]
    }
    expr {$press ? "${keys}A" : $keys}
}
proc r5_fire {t} {
    upvar #0 ::r5_v v
    set a [r5_aim]
    if {![llength $a]} { set v(tslot) ""; return "" }
    lassign $a k slot
    if {$slot ne $v(tslot)} { set v(tslot) $slot; set v(tt) 0 }
    incr v(tt)
    if {$v(tt) > 40} { set ::r5_skip($slot) [expr {$::r5_n + 60}]; set v(tslot) ""; return "" }
    r5_shoot $t $k
}
proc r5_punch {t go} {
    upvar #0 ::r5_st s
    set ph [expr {$t % 12}]
    if {$ph == 2} { return [expr {$s(close) ? "${go}A" : $go}] }
    if {$ph == 7} { return [expr {$s(close) ? "DA" : "D"}] }
    if {$ph >= 5 && $ph <= 9} { return D }
    return $go
}
proc r5_free {t} { expr {$t % 2 == 0 ? "A" : "-"} }     ;# in the clamps: the struggle
proc r5_goto {t x how} {                                ;# walks to x on the floor; "" when he is there
    upvar #0 ::r5_st s
    set go [expr {$s(x) < $x ? "R" : "L"}]
    if {$s(st) == 3} { return [r5_free $t] }
    if {abs($s(x) - $x) <= 2} { return "" }
    if {$s(st) != 0} { return $go }
    if {$::r5_stuck >= 14 && !($s(joy) & 0x20)} { return ${go}J }
    if {$how eq "shoot"} {
        set k [r5_fire $t]
        if {$k ne ""} { return $k }
        return [r5_cycle $t $go]
    } elseif {$how eq "punch"} {
        if {$::r5_stuck < 6 && !$::r5_v(punch)} { return $go }
        set ::r5_v(punch) [expr {$t % 12 != 11}]
        if {$::r5_v(punch)} { return [r5_punch $t $go] }
    }
    return $go
}
# the six flights: the keys up, the foot (x, y), the top (x, y); flight 4 is taken down only (its foot hangs over y 752)
set ::R5_FLIGHT {{} {UR 602 992 720 880} {UL 437 880 304 752} {UL 437 752 304 624} {UR 655 752 720 624} {UL 949 752 816 624} {UL 1205 624 1072 496}}
set ::R5_NUDGE {0 1 -1 2 -2 3 -3 4 -4 6 -6}
# the legs: each returns its keys, "" when it is over
proc r5l_flight {t n up how {stop 0}} {
    upvar #0 ::r5_st s
    upvar #0 ::r5_v v
    if {$::r5_n == $::r5_legt || $v(leg) != $::r5_leg} { set v(leg) $::r5_leg; set v(on) 0; set v(since) 0; set v(try) 0 }
    lassign [lindex $::R5_FLIGHT $n] k fx fy tx ty
    set keys [expr {$up ? $k : $k eq "UR" ? "DL" : "DR"}]
    set x0 [expr {$up ? $fx : $tx}]; set y0 [expr {$up ? $fy : $ty}]; set y1 [expr {$up ? $ty : $fy}]
    if {$s(st) == 0 && ($s(y) == $y1 || $stop && ($up && $s(y) <= $stop || !$up && $s(y) >= $stop))} {
        r5_put "Q $::r5_n flight $n [expr {$up ? {up} : {down}}] done $s(x) $s(y) cam $s(cx) $s(cy)"
        return ""
    }
    if {$s(st) == 3} { return [r5_free $t] }
    if {$s(st) != 0} { return [expr {$v(on) ? $keys : "-"}] }
    if {$s(y) == $y0} {
        if {$v(on) && $::r5_n - $v(since) > ($up ? 40 : 8)} { set v(on) 0; set v(try) [expr {($v(try) + 1) % [llength $::R5_NUDGE]}] }
        if {!$v(on)} {
            set x [expr {$x0 + ($up ? 0 : [lindex $::R5_NUDGE $v(try)])}]
            set out [expr {[string first R $keys] >= 0 ? $x - $s(x) : $s(x) - $x}]
            if {$up && ($out < -2 || $out > 14)} { set g [r5_goto $t $x $how]; return [expr {$g eq "" ? $keys : $g}] }
            if {!$up && $s(x) != $x} {
                if {abs($s(x) - $x) > 2} { return [r5_goto $t $x $how] }
                if {$v(try) != 0} { return [expr {$s(x) < $x ? "R" : "L"}] }
            }
        }
    }
    if {!$v(on)} { set v(on) 1; set v(since) $::r5_n }
    if {$how eq "shoot"} {
        set k [r5_fire $t]
        if {$k ne ""} { return $k }
        return [expr {$t % 8 < 2 ? "${keys}A" : $keys}]
    }
    return $keys
}
proc r5l_to {t x how} { r5_goto $t $x $how }
proc r5l_to_boss {t how} { if {$::r5_st(ed) != 0} { return "" }; r5_goto $t 3000 $how }
proc r5l_stand {t n {keys -}} {
    if {$::r5_n - $::r5_legt >= $n} { return "" }
    expr {$::r5_st(st) == 3 ? [r5_free $t] : $keys}
}
proc r5l_fight {t} {                            ;# the crane: the cab's window ((-16, -56), half 14 x 22) from 62 px left of it
    upvar #0 ::r5_st s
    if {$s(ed) >= 3} { return - }
    if {$s(st) == 3} { return [r5_free $t] }
    if {$s(st) != 0} { return - }
    set a [r5_aim 130]
    if {[llength $a]} { return [r5_shoot $t [lindex $a 0]] }
    if {![llength $s(cab)]} { return - }
    lassign $s(cab) cx cy
    set tx [expr {$cx - 16}]
    lassign [r5_line $tx [expr {$cy - 56}] 14 22 10] d keys
    if {$keys ne ""} { return [r5_shoot $t $keys] }
    set want [expr {$tx - 62 > $s(cx) + 20 ? $tx - 62 : $s(cx) + 20}]
    if {abs($s(x) - $want) > 6} { return [expr {$s(x) < $want ? "R" : "L"}] }
    expr {$s(aim) >= 4 ? "R" : "-"}
}
proc r5l_clamp {t x plan {limit 400}} {         ;# he waits at x till the clamps hold him, then plays plan ({ticks struggle} ...), free again: over
    upvar #0 ::r5_st s
    upvar #0 ::r5_v v
    if {$s(st) == 3} {
        if {$v(held) eq ""} { set v(held) $::r5_n; r5_put "Q $::r5_n held $s(x) $s(y)" }
        set n [expr {$::r5_n - $v(held)}]
        foreach {w go} $plan { if {$n < $w} break; incr n [expr {-$w}] }
        return [expr {$go ? [r5_free $t] : "-"}]
    }
    if {$v(held) ne "" && $s(st) != 6} { r5_put "Q $::r5_n free, held since $v(held)"; set v(held) ""; return "" }
    if {$::r5_n - $::r5_legt > $limit} { return "" }
    if {$s(st) != 0} { return - }
    if {abs($s(x) - $x) > 2} { return [expr {$s(x) < $x ? "R" : "L"}] }
    return -
}
proc r5l_caught {t x n limit} {                 ;# over when they have held him for n ticks
    upvar #0 ::r5_st s
    upvar #0 ::r5_v v
    if {$s(st) == 3} {
        if {$v(held) eq ""} { set v(held) $::r5_n; r5_put "Q $::r5_n held $s(x) $s(y)" }
        return [expr {$::r5_n - $v(held) >= $n ? "" : "-"}]
    }
    if {$::r5_n - $::r5_legt > $limit} { return "" }
    if {$s(st) != 0} { return - }
    if {abs($s(x) - $x) > 2} { return [expr {$s(x) < $x ? "R" : "L"}] }
    return -
}
proc r5l_die {t} {
    upvar #0 ::r5_st s
    upvar #0 ::r5_v v
    set ::r5_keep 0
    if {$::r5_n == $::r5_legt && $s(st) != 6} { poke $::rg_label(r_energy) 1 }
    if {$::r5_n == $::r5_legt + 300 && $s(st) != 6 && $v(died) eq ""} {    ;# nobody has hit him by now: TIME's death
        poke $::rg_label(t_min) 0
        poke $::rg_label(t_sec) 1
        r5_put "Q $::r5_n TIME to 0:01"
    }
    if {$s(st) == 6 && $v(died) eq ""} {
        set v(died) $::r5_n
        r5_put "Q $::r5_n dying $s(x) $s(y) lives [r5_b lives] t [format %.3f [machine_info time]]"
        foreach d $::r5_dt { after time $d [list bn_shot [file join $::bn_o [format s%07.3f [expr {[machine_info time] + $d}]]] r5_shown] }
    }
    if {$v(died) ne "" && $s(st) != 6} {
        if {$v(back) eq ""} { set v(back) $::r5_n; r5_put "Q $::r5_n back $s(x) $s(y) lives [r5_b lives] t [format %.3f [machine_info time]]" }
        set ::r5_keep 1
        if {$s(st) == 3} { return [r5_free $t] }
        if {$::r5_n - $v(back) >= 150} { return "" }
    }
    return -
}
set ::R5_WAY {{r5l_flight 1 1 %} {r5l_flight 2 1 %} {r5l_flight 3 1 %} {r5l_flight 4 0 %} {r5l_flight 5 1 %} {r5l_flight 6 1 %}}
proc r5_way {how {a 0} {b 5}} { string map [list % $how] [lrange $::R5_WAY $a $b] }
proc r5_again {n} { list "r5l_flight $n 1 punch" {r5l_stand 10} "r5l_flight $n 0 punch" {r5l_stand 10} "r5l_flight $n 1 punch" }
array unset ::r5_walks
set ::r5_walks(clear) [concat [r5_way shoot] {{r5l_to_boss shoot} {r5l_fight}}]
set ::r5_walks(quiet) [concat [r5_way punch] {{r5l_to_boss punch} {r5l_stand 1500}}]
set ::r5_walks(flights) [concat {{r5l_to 754 punch} {r5l_stand 40}} [r5_again 1] [r5_again 2] [r5_again 3] {{r5l_flight 4 0 punch} {r5l_to 660 punch}
    {r5l_stand 4} {r5l_stand 30 RJ}} [r5_again 5] [r5_again 6] {{r5l_to_boss punch} {r5l_stand 60}}]
set ::r5_walks(clamps) [concat [r5_way punch 0 2] {{r5l_to 541 punch} {r5l_clamp 531 {70 0 9999 1}} {r5l_flight 4 0 punch} {r5l_flight 5 1 punch}
    {r5l_to 1021 punch} {r5l_clamp 1011 {33 1 33 0 9999 1}} {r5l_to 1100 punch}}]
set ::r5_walks(idle) {{r5l_stand 100000}}
set ::r5_walks(die_street) {{r5l_to 540 punch} {r5l_die}}
set ::r5_walks(die_flight) [concat [r5_way punch 0 0] {{r5l_flight 2 1 punch 820} {r5l_die}}]
set ::r5_walks(die_clamps) [concat [r5_way punch 0 2] {{r5l_to 541 punch} {r5l_caught 531 12 400} {r5l_die}}]
set ::r5_walks(die_crane) [concat [r5_way shoot] {{r5l_to_boss shoot} {r5l_stand 100} {r5l_die}}]
set ::r5_v(leg) -1

proc r5_tick {} {
    if {$::r5_end || [r5_b st_map] != 3 || [r5_b st_round] != 5} return
    incr ::r5_n
    set n $::r5_n
    if {!$::r5_on} {
        set ::r5_on 1
        r5_put [format "B t %.4f vbl %d lives %d energy %d emax %d score %02x%02x%02x%02x weapon %d ammo %x mode %s" [machine_info time] [r5_b vbl_count] \
            [r5_b lives] [r5_b r_energy] [r5_b r_emax] [r5_b score] [r5_b score 1] [r5_b score 2] [r5_b score 3] [r5_b wp_cur] [r5_b wp_ammo] $::r5_mode]
        set ::r5_legt 1
        if {$::r5_lives ne ""} { poke $::rg_label(lives) $::r5_lives }
    }
    if {$::r5_keep} {
        set m [r5_b r_emax]
        if {[r5_b r_energy] < $m} { poke $::rg_label(r_energy) $m }
    }
    r5_state
    upvar #0 ::r5_st s
    set hr [r5_b h_rec]
    if {$hr != $::r5_v(hr)} { set ::r5_v(hr) $hr; r5_put "Q $n h_rec $hr" }
    if {$s(x) == $::r5_last && $s(st) == 0} { if {$::r5_moving} { incr ::r5_stuck } } else { set ::r5_stuck 0 }
    set ::r5_last $s(x)
    set k ""
    set legs $::r5_walks($::r5_mode)
    while {$::r5_leg < [llength $legs]} {
        set l [lindex $legs $::r5_leg]
        set k [[lindex $l 0] [expr {$n + 1}] {*}[lrange $l 1 end]]
        if {$k ne ""} break
        r5_put "Q $n leg $::r5_leg ends $s(x) $s(y) t [format %.3f [machine_info time]]"
        incr ::r5_leg
        set ::r5_legt $n
    }
    if {$k eq ""} { rg_press -; r5_put "Q $n the course's end"; set ::r5_end 1; r5_fin; return }
    rg_press $k
    set ::r5_moving [regexp {[LR]} $k]
    if {$n in $::r5_pics || ([lindex $::r5_pics 0] eq "every" && $n % [lindex $::r5_pics 1] == 0)} { bn_shot [file join $::bn_o [format t%05d $n]] r5_shown }
    r5_lineout $n $k
}
proc r5_lineout {n k} {
    upvar #0 ::r5_st s
    r5_put [format "T %d %.4f %d %s %d %d %d %d %d %d %d %d %d %d %d %d %02x %d %x %02x %d" $n [machine_info time] [r5_b vbl_count] $k \
        $s(x) $s(y) $s(st) $s(aim) $s(close) [expr {$s(cx) - 256}] $s(cy) $s(ed) [r5_wl ED_PH 3] [r5_b r_energy] \
        [r5_b lives] [r5_b wp_cur] [r5_b wp_ammo] [r5_b b_hp] [r5_b t_min] [r5_b t_sec] [r5_b flow]]
    if {!$::r5_objs} return
    foreach o $s(objs) { r5_put "O $n $o" }
    if {$s(ed) >= 2} {
        set v $::r5_vn
        r5_put "K $n [peek $v] [r5_w [expr {$v + 2}]] [peek [expr {$v + 13}]] [peek [expr {$v + 14}]] [peek [expr {$v + 6}]]  [peek [expr {$v + 20}]] [r5_w [expr {$v + 30}]] [r5_w [expr {$v + 32}]] [peek [expr {$v + 22}]] [peek [expr {$v + 25}]]"
        set a [expr {$v + 260}]
        if {[peek $a]} {
            r5_put "O $n R [peek [expr {$a + $::r5_o(type)}]] [peek [expr {$a + $::r5_o(var)}]] [r5_w [expr {$a + $::r5_o(x)}]] [r5_w [expr {$a + $::r5_o(y)}]] [peek [expr {$a + $::r5_o(frame)}]] [peek [expr {$a + $::r5_o(face)}]] [peek [expr {$a + $::r5_o(act)}]] [peek [expr {$a + $::r5_o(hp)}]] [peek [expr {$a + $::r5_o(dead)}]]"
        }
    }
    if {$s(st) == 3} {
        set z $::rg_label(ST3)
        r5_put "Z $n [peek $z] [peek [expr {$z + 1}]] [peek [expr {$z + 2}]] [peek [expr {$z + 3}]] [peek [expr {$z + 4}]] [peek [expr {$z + 5}]] [peek [expr {$z + 6}]]"
    }
    for {set i 0} {$i < 8} {incr i} {
        set a [expr {$::rg_label(EX5) + 8 * $i}]
        if {[peek $a]} { r5_put "X $n $i [peek $a] [peek [expr {$a + 1}]] [r5_w [expr {$a + 2}]] [r5_w [expr {$a + 4}]]" }
    }
    set sd [expr {$::rg_label(H_BLK) + 41}]
    set ob [expr {$::rg_label(PAL_RAM) + 96}]
    for {set i 0} {$i < 17} {incr i} {
        set v [peek [expr {$sd + $i}]]
        set a [expr {$ob + 16 * $i}]
        set y [r5_w [expr {$a + 7}]]
        set z "$v [peek $a] [peek [expr {$a + 1}]] [r5_w [expr {$a + 5}]] $y"
        if {![info exists ::r5_sd($i)] || $::r5_sd($i) ne $z} {
            if {$v || [info exists ::r5_sd($i)]} { r5_put "D $n $i [peek $a] [peek [expr {$a + 1}]] $v [r5_w [expr {$a + 5}]] $y" }
            set ::r5_sd($i) $z
        }
    }
    for {set i 0} {$i < $::rg_label(NSHOTS)} {incr i} {
        set a [expr {$::rg_label(shots) + $::rg_label(SHOT_LEN) * $i}]
        if {[peek $a] != 255} { r5_put "H $n $i [peek $a] [r5_w [expr {$a + 2}]] [r5_w [expr {$a + 5}]]" }
    }
    for {set i 0} {$i < $::rg_label(EB_N)} {incr i} {
        set a [expr {$::rg_label(eb_tab) + 16 * $i}]
        if {[peek $a]} { r5_put "E $n $i [peek $a] [rg_bytes memory [expr {$a + 1}] 9]" }
    }
    set z [format %02x%02x%02x%02x [r5_b score] [r5_b score 1] [r5_b score 2] [r5_b score 3]]
    if {$z ne $::r5_score} { set ::r5_score $z; r5_put "Y $n $z" }
    set l $::rg_label(SPQ_LEN)
    set z "[r5_b sp_q] [r5_b sp_q $l] [r5_b sp_q [expr {2 * $l}]]"
    if {$z ne $::r5_q} { set ::r5_q $z; r5_put "U $n $z" }
}
proc r5_fin {} {
    r5_put "Q $::r5_n end t [format %.3f [machine_info time]]"
    flush $::r5_f
    after time $::r5_after r5_stop
}
proc r5_stop {} {
    if {![info exists ::r5_f]} return
    close $::r5_f
    unset ::r5_f
    foreach l [split [after info] \n] { if {[regexp {^(after#\d+)} $l -> id]} { after cancel $id } }
    bn_done
}
proc r5_flow {} {
    if {!$::r5_on || $::r5_end} return
    r5_put "Q $::r5_n flow $::wp_last_value t [format %.3f [machine_info time]]"
    if {$::wp_last_value == 1 || $::wp_last_value == 2} { set ::r5_end 1; rg_press -; r5_fin }
}
proc r5_sfx {} { if {$::r5_on && !$::r5_end} { r5_put [format "S %d %02X" $::r5_n [reg a]] } }
proc r5_spawn {} { if {$::r5_on && !$::r5_end} { r5_put "N $::r5_n [expr {[reg a] & 127}] [r5_b cur_slot] [r5_wl cam_x]" } }
proc r5_go {} { if {[catch r5_tick e]} { r5_put "ERR $::r5_n $e: [lindex [split $::errorInfo \n] 2]" } }
debug set_bp $::rg_label(tk_go) {} r5_go
debug set_bp $::rg_label(sfx) {} r5_sfx
debug set_bp $::rg_label(en_spawn) {} r5_spawn
debug set_watchpoint write_mem $::rg_label(flow) {} r5_flow
