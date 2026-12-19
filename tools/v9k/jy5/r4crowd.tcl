# tools/v9k/jy5/r4crowd.tcl (jy5, 2026-12-18): jy2's round 4 pilot (tools/v9k/jy2/r4pilot.tcl: the courses, the log) with what
# step jy5 added to the round. A ::bn_hook as that one; its lines, and more in OUT/r4_log.txt:
#   "O n C8..C22 ..."   the crowd slots (msx/ram.inc XS_B2, XS_BB); "O n A ..." the arresting man's block (AR_BLK)
#   "X n k pic t x y"   an explosion's place (EX4)
#   "K n box line nc cu"  the end's talk when it changes
#   "U n q0 q1 q2 ap on" the queues when they change: their counts, the records apart, the gate on
#   "N n rec slot type x y camx" a record made (msx/enemies.asm en_spawn's end, sp_came); "V n rec slot type x y camx" one that went at once
#              (spt_gone: never seen)
#   "W n q rec" a head the gate held in this tick (the first time)
#   "I n e m"   his energy at a tick's start, under its maximum, before the pilot fills it: the loss of the tick before
#   "Y n score" the score when it changes
source [file join [file dirname [file normalize [info script]]] .. jy2 r4pilot.tcl]
for {set i 0} {$i < 9} {incr i} { lappend ::r4_blk C[expr {8 + $i}] [expr {$::rg_label(XS_B2) + $i * $::r4_sl}] }
for {set i 0} {$i < 6} {incr i} { lappend ::r4_blk C[expr {17 + $i}] [expr {$::rg_label(XS_BB) + $i * $::r4_sl}] }
# more courses: alive    no shot to the boss point; there both vehicles' energies 1 (jy1's j4x did the same), the others spared: the
#                          arrest with whoever is alive; his energy no longer filled from the silence on
#               die_end   clear, his energy 0 as the second vehicle dies: he dies at the round's very end
#               die_talk  clear, his energy 0 as the arresting man comes
# (jy2's, but for the lift: he boards it as far from its middle as it takes him, and goes back to it when he has passed it on the
# street, where jy2's jumped at the wall behind it for ever)
proc r4l_to_boss {t how} {
    upvar #0 ::r4_st s
    if {$s(ed) != 0} { return "" }
    if {$s(x) >= 1462 && $s(x) <= 1498 && $s(y) > 612} {
        if {$s(st) != 0} { return - }
        if {$s(ride)} { return U }
    }
    if {$s(x) > 1492 && $s(x) < 1560 && $s(y) > 700 && !$s(ride)} { return [r4_goto $t 1480 $how] }
    r4_goto $t 3000 $how
}
proc r4l_weak {t} {
    upvar #0 ::r4_st s
    if {[llength $s(v)] < 4} { return - }
    foreach k {0 1} { poke [expr {$::r4_g0 + 48 * $k + 20}] 1 }
    return ""
}
proc r4l_fight2 {t order} {
    if {$::r4_st(ar)} { set ::r4_keep 0; return - }
    r4_fight $t $order
}
proc r4l_fight3 {t order when} {
    upvar #0 ::r4_v v
    if {$v(died) eq "" && ($when eq "end" && $::r4_st(ed) >= 2 && [peek $::r4_g0] >= 2 && [peek [expr {$::r4_g0 + 48}]] >= 2 ||
                           $when eq "talk" && $::r4_st(ar) == 4)} {
        set v(died) $::r4_n
        set ::r4_keep 0
        poke $::rg_label(r_energy) 0
        r4_put "Q $::r4_n energy 0 ar $::r4_st(ar) lives [r4_b lives]"
    }
    if {$::r4_st(ar)} { return - }
    r4_fight $t $order
}
# (pairboss: jy2's walked against the drum at x 1632 for ever when the sweeps before it had not broken it)
set ::r4_walks(pairboss) [lreplace $::r4_walks(pairboss) end-2 end-2 {r4l_to 1690 punch} {r4l_to 1740 walk}]
set ::r4_walks(alive) {{r4l_to_boss punch} {r4l_spare {1 2 43 29 8 15 9 5 3}} {r4l_weak} {r4l_fight2 {1 2}}}
set ::r4_walks(die_end) {{r4l_to_boss shoot} {r4l_fight3 {1 2} end}}
set ::r4_walks(die_talk) {{r4l_to_boss shoot} {r4l_fight3 {1 2} talk}}
set ::r5_talk ""
set ::r5_q ""
set ::r5_score ""
set ::r5_rec -1
array unset ::r5_w
proc r5_ap {} { set n 0; for {set i 0} {$i < 7} {incr i} { if {[peek [expr {$::rg_label(sp_ap) + $i}]]} { incr n } }; return $n }
proc r4l_sweep {t n} {
    upvar #0 ::r4_st s
    upvar #0 ::r4_v v
    if {$::r4_n - $::r4_legt > $n} { return "" }
    set c 0
    foreach o $s(objs) { if {[lindex $o 1] in {43 1 2 8 15 9 18 29 5} && ![lindex $o 9]} { set c 1 } }
    if {[r4_b sp_q] || [r5_ap] || $c} { set v(calm) 0 } elseif {[incr v(calm)] > 40} { set v(calm) 0; return "" }
    if {$s(st) != 0} { return - }
    set k [r4_fire $t]
    if {$k ne ""} { return $k }
    expr {$s(close) && $t % 4 < 2 ? "A" : "-"}
}
catch {rename r4_line0 {}}      ;# (a second run in the same interpreter)
rename r4_line r4_line0
proc r4_line {n k} {
    r4_line0 $n $k
    if {!$::r4_objs} return
    set a $::rg_label(AR_BLK)
    if {[peek $a]} {
        r4_put "O $n A [peek [expr {$a + $::r4_o(type)}]] [peek [expr {$a + $::r4_o(var)}]] [r4_w [expr {$a + $::r4_o(x)}]] [r4_w [expr {$a + $::r4_o(y)}]] [peek [expr {$a + $::r4_o(frame)}]] [peek [expr {$a + $::r4_o(face)}]] [peek [expr {$a + $::r4_o(act)}]] [peek [expr {$a + $::r4_o(hp)}]] [peek [expr {$a + $::r4_o(dead)}]]"
    }
    for {set i 0} {$i < 8} {incr i} {
        set a [expr {$::rg_label(EX4) + 8 * $i}]
        if {[peek $a]} { r4_put "X $n $i [peek $a] [peek [expr {$a + 1}]] [r4_w [expr {$a + 2}]] [r4_w [expr {$a + 4}]]" }
    }
    set a $::rg_label(AR_BOX)
    set z "[peek $a] [peek [expr {$a + 1}]] [peek [expr {$a + 2}]] [peek [expr {$a + 3}]]"
    if {$z ne $::r5_talk} { set ::r5_talk $z; r4_put "K $n $z" }
    set z [format %02x%02x%02x%02x [r4_b score] [r4_b score 1] [r4_b score 2] [r4_b score 3]]
    if {$z ne $::r5_score} { set ::r5_score $z; r4_put "Y $n $z" }
    set l $::rg_label(SPQ_LEN)
    set z "[r4_b sp_q] [r4_b sp_q $l] [r4_b sp_q [expr {2 * $l}]] [r5_ap] [r4_b g_on]"
    if {$z ne $::r5_q} { set ::r5_q $z; r4_put "U $n $z" }
}
catch {rename r4_tick0 {}}
rename r4_tick r4_tick0
proc r4_tick {} {
    if {!$::r4_end && [r4_b st_map] == 4 && [r4_b st_round] == 4 && [r4_b r_energy] < [r4_b r_emax]} {
        r4_put "I [expr {$::r4_n + 1}] [r4_b r_energy] [r4_b r_emax]"
    }
    # (jy10) since map 4's rules run in a page 0 of their own (segment 15: msx/v9k/v9rul4.inc) the crowd's second run of slots, the
    # records apart and the gate's bytes live there; at tk_go page 0 still shows the picture's (9). From the second tick on (the first
    # one fills it) the pilot and its log read the rules' page
    set pg [expr {[info exists ::rg_label(X4_SDI)] && $::r4_n && [r4_b st_map] == 4 && ([debug read ioports 0xFC] & 31) == 9}]
    if {$pg} { debug write ioports 0xFC 15 }
    set bad [catch r4_tick0 e]
    set at $::errorInfo
    if {$pg} { debug write ioports 0xFC 9 }
    if {$bad} { error $e $at }
}
proc r5_obj {} {
    set a $::rg_label(en_on)
    return "$::r5_rec [r4_b cur_slot] [peek [expr {$a + $::r4_o(type)}]] [r4_w [expr {$a + $::r4_o(x)}]] [r4_w [expr {$a + $::r4_o(y)}]] [r4_wl cam_x] [r4_wl cam_y]"
}
proc r5_in {} { return [expr {$::r4_on && !$::r4_end}] }
debug set_bp $::rg_label(en_spawn) {} { if {[r5_in]} { set ::r5_rec [expr {[reg a] & 127}]; r4_put "N $::r4_n $::r5_rec [r4_b cur_slot] [r4_wl cam_x]" } }
debug set_bp $::rg_label(spt_gone) {} { if {[r5_in]} { r4_put "V $::r4_n [r5_obj]" } }
debug set_bp $::rg_label(sp_came) {} { if {[r5_in]} { r4_put "C $::r4_n [r5_obj]" } }
