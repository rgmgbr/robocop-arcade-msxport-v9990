# tools/v9k/m2a/m2a_go.tcl (m2a's review, 2026-12-12): a real game over, for the poison watch over the game over, the
# record and the attract after it (tools/v9k/m2a/m2a_watch.tcl). TM2C's game course (tools/v9k/tm2c.tcl, mode game:
# START, the story, round 1's opening, 12.5 s of play with no key), then:
# - the TIME set to 0:03 once (t_min, t_sec, BCD: msx/hud.asm hud_clock counts it down; at 0:00 msx/shots.asm
#   r_jumpcheck starts his death, the game's own way);
# - at his death's last step (msx/cold_far.asm x_st_dying, `ld hl,lives / dec (hl) / jr nz,sd_life` at sd_life-22 in
#   FAR19: the counter the game tests, at the moment it tests it) lives set to 1, so that this death is the last.
#   (The integration's course poked lives 0 every 0.5 s: dec made it 255, and every death gave a new life.)
# Then the game's own course with no key: FL_OVER, x_flow_go (tm2c's tc_flow: the score 800,000), GAME OVER, the
# record (msx/far15.asm x_bt_over), the restart and the attract, to the run's end 110 s after FL_OVER. In the V9K
# build the name entry does not come: msx/rsclr_far.asm x_rs_clr's `and 1` (K3c) makes every restart a new game's,
# the front's mode 0 (the attract), so the record is kept and its entry (mode 4, x_bt_entry) skipped.
# Its log OUT/TAG.txt: tm2c's lines and "TIME t", "LIVES t was N", "FLOW t V" (each write of flow), "BTOVER t score
# HEX" (x_bt_over's entry: the score there, set to 800,000 if lower: "SCORE"), "REC t rank R" (q15_bto4, hs_rank + 1)
# or "NOREC t" (bto_no), "ENTRY t" (x_bt_entry), "FMODE t V" (each write of front_mode). Dumps (tm2c's gTT.TT after
# GAMEOVER) every 5 s for 40 s, and aNNN at 50, 70 and 90 s after FL_OVER; none in the play.
# usage, in an openMSX session (as R/tcl/go.tcl of the integration):
#   source tools/v9k/m2a/m2a_watch.tcl; m2a_watch_on OUTFILE POISON; source tools/v9k/m2a/m2a_go.tcl
#   tc_init OUT; set ::tc_q {{TAG ROM PRE MACHINE SEED game} ...}; tc_next      (PRE: the ROM's path less .rom)
source [file join [file dirname [file normalize [info script]]] .. tm2c.tcl]

if {[info procs go_go0] eq ""} { rename tc_go go_go0 }
proc tc_go {} {
    go_go0
    unset -nocomplain ::go_until ::go_lived
    tc_lab $::TCLAB.far15.labels ::L15
    tc_lab $::TCLAB.far19.labels ::L19
    set sh $::L(sh_a)
    debug set_bp [expr {$::L19(sd_life) - 22}] "\[peek $sh\] == $::L19(FAR19_BANK)" go_lives
    debug set_bp $::L15(x_bt_over) "\[peek $sh\] == $::L15(FAR15_BANK)" go_btover
    debug set_bp $::L15(q15_bto4) "\[peek $sh\] == $::L15(FAR15_BANK)" go_rec
    debug set_bp $::L15(bto_no) "\[peek $sh\] == $::L15(FAR15_BANK)" {go_ev NOREC}
    debug set_bp $::L15(x_bt_entry) "\[peek $sh\] == $::L15(FAR15_BANK)" {go_ev ENTRY}
    debug set_watchpoint write_mem $::L(flow) {} go_flow
    debug set_watchpoint write_mem $::L(front_mode) {} go_fmode
}
proc go_ev {what} { tc_log [format "%s %.3f" $what [machine_info time]] }
proc go_rec {} { tc_log [format "REC %.3f rank %d" [machine_info time] [expr {[peek $::L15(hs_rank)] + 1}]] }
# x_bt_over: the score it compares with the table's tenth (4 BCD bytes, the highest digits first), 800,000 if lower
proc go_btover {} {
    binary scan [debug read_block memory $::L(score) 4] H* h
    tc_log [format "BTOVER %.3f score %s" [machine_info time] $h]
    if {"0x$h" < 0x00800000} {
        set i 0
        foreach b {0 0x80 0 0} { poke [expr {$::L(score) + $i}] $b; incr i }
        tc_log [format "SCORE %.3f 800,000 (at x_bt_over)" [machine_info time]]
    }
}
proc tc_over {} {
    if {$::tc_s > 4 || $::tc_done} return
    set ::tc_s 4; set ::tc_off 0; set ::tc_abs 0
    tc_log [format "OVER %.3f" [machine_info time]]
    if {[catch {poke $::L(t_min) 0; poke $::L(t_sec) 3} err]} { tc_log "ERR tc_over: $err"; return }
    tc_log [format "TIME %.3f 0:03 (t_min %d t_sec %02X)" [machine_info time] [peek $::L(t_min)] [peek $::L(t_sec)]]
    after time 1.0 go_time
}
# the clock a second later (its BCD seconds): that the poke held
proc go_time {} { tc_log [format "TIME %.3f %d:%02X" [machine_info time] [peek $::L(t_min)] [peek $::L(t_sec)]] }
proc go_lives {} {
    if {$::tc_s < 4 || [info exists ::go_lived]} return
    if {[peek [expr {$::L19(sd_life) - 22}]] != 0x21} return
    set ::go_lived 1
    tc_log [format "LIVES %.3f was %d" [machine_info time] [peek $::L(lives)]]
    poke $::L(lives) 1
}
proc go_flow {} {
    set v [expr {$::wp_last_value & 0xFF}]
    tc_log [format "FLOW %.3f %d" [machine_info time] $v]
    if {$v == 2 && ![info exists ::go_until]} {
        set ::go_until [expr {[machine_info time] + 110.0}]
        foreach dt {50 70 90} { after time $dt [list tc_req1 [format a%03d $dt]] }
    }
}
proc go_fmode {} { tc_log [format "FMODE %.3f %d" [machine_info time] [expr {$::wp_last_value & 0xFF}]] }
if {[info procs go_req0] eq ""} { rename tc_req go_req0 }
proc tc_req {name} {
    if {[string index $name 0] eq "d"} return
    if {[string index $name 0] eq "g" && abs(fmod([string range $name 1 end] - 0.25, 5.0)) > 0.01} return
    go_req0 $name
}
if {[info procs go_end0] eq ""} { rename tc_end go_end0 }
proc tc_end {} {
    if {$::tc_done} return
    if {[info exists ::go_until] && [machine_info time] < $::go_until} {
        after time [expr {$::go_until - [machine_info time] + 0.01}] tc_end
        return
    }
    go_end0
}
