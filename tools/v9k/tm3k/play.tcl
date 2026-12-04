# TM3K: tools/v9k/tm2c.tcl's PLAY at the play's start as before C2 (the B1 draft's runs' moment): C2 lifts V9_HOLD at
# READY?'s end, and the shutter's end (msx/v9k/v9boot.asm v9b_open's step 5) writes it 0 again: PLAY at the first poll
# after that second write of 0 since READY. Source it after tm2c.tcl (or ti.tcl).
if {[info procs tc_go_pl] eq ""} { rename tc_go tc_go_pl }
proc tc_go {} {
    set ::tc_hz 0
    tc_go_pl
    debug set_watchpoint write_mem $::L(V9_HOLD) {$::wp_last_value == 0} {if {$::tc_s == 2} {incr ::tc_hz}}
}
proc tc_poll {} {
    if {$::tc_done} return
    set r6 [tc_v9 6]; set r8 [tc_v9 8]
    set t [machine_info time]
    set k "$r6 $r8"
    if {$k ne $::tc_last} { tc_log [format "C %.3f r6 %02X r8 %02X r15 %d s%d" $t $r6 $r8 [tc_v9 15] $::tc_s] }
    set ::tc_last $k
    set hold [peek $::L(V9_HOLD)]
    if {$::tc_s == 1 && ($r8 & 0x80) && ($r6 == 0x82 || ($r6 == 5 && ($r8 & 0x40) == 0 && $hold != 0))} { set ::tc_s 2; set ::tc_rt $t; tc_log [format "READY %.3f" $t] }
    if {$::tc_s == 2 && $r6 == 5 && ($r8 & 0x80) && $hold == 0 && $::tc_hz >= 2} {
        set ::tc_s 3
        tc_log [format "PLAY %.3f" $t]
        after time 2.0 {set ::tc_t2 $::tc_nt; tc_state}
        after time 12.0 {tc_log [format "PACE %d ticks in 10.0 s" [expr {$::tc_nt - $::tc_t2}]]; tc_state; set ::tc_abs 0}
        after time 12.5 tc_over
    }
    if {$::tc_s == 4 && !($r8 & 0x80)} { set ::tc_off 1 }
    if {$::tc_s == 4 && $::tc_off && ($r8 & 0x80) && ($r6 == 0x82 || $r6 == 5)} {
        set ::tc_s 5
        tc_log [format "GAMEOVER %.3f" $t]
        for {set k 0} {$k < 80} {incr k} { set dt [expr {0.25 + 0.5 * $k}]; after time $dt [list tc_req [format g%05.2f $dt]] }
        after time 40.5 tc_end
    }
    if {$::tc_s == 5 && ($r6 == 0x81 || ($r8 & 0xC0) == 0xC0)} { set ::tc_s 6; tc_log [format "FRONT %.3f mode %d" $t [peek $::L(front_mode)]] }
    after time 0.005 tc_poll
}
# (TM3K) the forced game over: lives 1 once (at OVER), energy 0 every 0.5 s. Poked every 0.5 s, lives 1 could come
# back between a death and the game's check: in the merged build's runs (the play 2 ticks later than the draft's)
# RoboCop came back for 77 s and GAMEOVER never came.
proc tc_over {} {
    if {$::tc_s > 4 || $::tc_done} return
    if {$::tc_s < 4} { set ::tc_s 4; set ::tc_off 0; set ::tc_abs 0; tc_log [format "OVER %.3f" [machine_info time]]; poke $::L(lives) 1 }
    poke $::L(r_energy) 0
    after time 0.5 tc_over
}
