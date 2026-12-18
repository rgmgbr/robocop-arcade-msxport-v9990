# tools/v9k/jy5/r4crowd.tcl (jy5, 2026-12-18): jy2's round 4 pilot (tools/v9k/jy2/r4pilot.tcl: the courses, the log) with what
# step jy5 added to the round. A ::bn_hook as that one; its lines, and more in OUT/r4_log.txt:
#   "O n C8..C22 ..."   the crowd slots (msx/ram.inc XS_B2, XS_BB); "O n A ..." the arresting man's block (AR_BLK)
#   "X n k pic t x y"   an explosion's place (EX4)
#   "K n box line nc cu"  the end's talk when it changes
#   "U n q0 q1 q2 ap on" the queues when they change: their counts, the records apart, the gate on
#   "N n rec slot type x y camx" a record made (msx/enemies.asm en_spawn's end, sp_came); "V n rec slot type x y camx" one that went at once
#              (spt_gone: never seen)
#   "W n q rec" a head the gate held in this tick (the first time)
source [file join [file dirname [file normalize [info script]]] .. jy2 r4pilot.tcl]
for {set i 0} {$i < 9} {incr i} { lappend ::r4_blk C[expr {8 + $i}] [expr {$::rg_label(XS_B2) + $i * $::r4_sl}] }
for {set i 0} {$i < 6} {incr i} { lappend ::r4_blk C[expr {17 + $i}] [expr {$::rg_label(XS_BB) + $i * $::r4_sl}] }
set ::r5_talk ""
set ::r5_q ""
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
    set l $::rg_label(SPQ_LEN)
    set z "[r4_b sp_q] [r4_b sp_q $l] [r4_b sp_q [expr {2 * $l}]] [r5_ap] [r4_b g_on]"
    if {$z ne $::r5_q} { set ::r5_q $z; r4_put "U $n $z" }
}
proc r5_obj {} {
    set a $::rg_label(en_on)
    return "$::r5_rec [r4_b cur_slot] [peek [expr {$a + $::r4_o(type)}]] [r4_w [expr {$a + $::r4_o(x)}]] [r4_w [expr {$a + $::r4_o(y)}]] [r4_wl cam_x] [r4_wl cam_y]"
}
proc r5_in {} { return [expr {$::r4_on && !$::r4_end}] }
debug set_bp $::rg_label(en_spawn) {} { if {[r5_in]} { set ::r5_rec [expr {[reg a] & 127}]; r4_put "N $::r4_n $::r5_rec [r4_b cur_slot] [r4_wl cam_x]" } }
debug set_bp $::rg_label(spt_gone) {} { if {[r5_in]} { r4_put "V $::r4_n [r5_obj]" } }
debug set_bp $::rg_label(sp_came) {} { if {[r5_in]} { r4_put "C $::r4_n [r5_obj]" } }
