# tools/v9k/tm2c.tcl (TM2C, 2026-12-02): the V9990's pictures of two builds at the same moments, for
# tools/v9k/tm2c.py, which renders and compares them (tiny9990's workarounds must change no picture in openMSX).
#
#   tc_init OUT; set ::tc_q {{TAG ROM LABELS MACHINE SEED MODE} ...}; tc_next
#     LABELS: the build's label prefix (build/rom/game_v9k_test22: .labels, .far2.labels); MACHINE as rg_fresh's
#     (Panasonic_FS-A1GT+gfx9000[+moonsound]); RAM, the V9990's VRAM and palette random from SEED.
#   MODE idle: no key for 110 s from the reset; a dump every 1 s; the state (PC, SP, IM, IFF, V9_VBL) at 90 and 90.5 s.
#   MODE game: START (space, 0.4 s) at 10 s (15 s with the moonsound: the OPL4's set-up shows the title 2 s later):
#     the story, round 1's opening (READY?, the shutter), 12.5 s of play (the logic ticks counted from its 2nd to its
#     12th second), a dump every 0.5 s till then; then a game over forced (lives 1 and energy 0 every 0.5 s; at
#     x_flow_go the score 800,000 for the name entry) and from GAMEOVER (B mode on) a dump gT every 0.5 s for 40 s:
#     GAME OVER, the name entry, the attract. (The play's random word follows the CPU's timing, so the forced death's
#     moment may differ between builds: the dumps after it are timed from GAMEOVER.)
# A dump OUT/TAG/dTTT.T (rg_dump9_now's files) is taken at the front's next frame (msx/v9k/v9front.asm fv_vbl's entry,
# FV_VBL = C72Ah: the picture its last frame showed); when none comes within 40 ms, in P1 by rg_dump9 (the play's whole
# frame, its raster bands), else (B mode, the V9990's interrupts off) at once. (TM3G) A front in P1 (branch tm3g-p1)
# shows R#8 with SPD (0C2h), the opening's and the play's not (082h). ::tc_shift TAG REF: the run TAG's d-dumps from 1.2 s after its
# READY are taken later by 35 frames plus (its READY less REF's: the READY line of the log REF), so that a build whose
# READY? holds 108 frames (test ROM 27) is compared with one of 73 aligned at READY?'s end. (TM3C) READY, PLAY and GAMEOVER by R#8's
# display bit and V9_HOLD as well as R#6 (the opening and GAME OVER in P1), the dump's way by R#9's IEV. OUT/TAG.txt: the run's log. At the end
# OUT/ALLDONE and the machine paused.
set ::TC_DIR [file dirname [file normalize [info script]]]
source [file join $::TC_DIR .. openmsx_game.tcl]

proc tc_init {out} { set ::tc_out $out; file mkdir $out; file delete [file join $out ALLDONE] }
proc tc_log {s} { puts $::tc_fh $s; flush $::tc_fh }
proc tc_v9 {r} { debug read {Sunrise GFX9000 regs} $r }
proc tc_lab {file arr} {
    upvar #0 $arr A
    array unset A
    set f [open $file r]
    foreach line [split [read $f] "\n"] { if {[regexp {^(\w+):\s+equ\s+\$([0-9a-fA-F]+)} $line -> n h]} { set A($n) [expr {"0x$h"}] } }
    close $f
}
proc tc_next {} {
    foreach id [after info] { if {[regexp {^(tc_|rg_)} [lindex [after info $id] 0]]} { after cancel $id } }
    catch {foreach {n i} [debug breakpoint list] { debug breakpoint remove $n }}
    if {![llength $::tc_q]} {
        set f [open [file join $::tc_out ALLDONE] w]; puts $f done; close $f
        set ::pause on
        return
    }
    lassign [lindex $::tc_q 0] ::TCTAG ::TCROM ::TCLAB ::TCMACH ::TCSEED ::TCMODE
    set ::tc_q [lrange $::tc_q 1 end]
    set ::tc_dir [file join $::tc_out $::TCTAG]
    file mkdir $::tc_dir
    foreach f [glob -nocomplain -directory $::tc_dir d*] { file delete $f }
    set ::tc_fh [open [file join $::tc_out $::TCTAG.txt] w]
    set ::tc_want ""; set ::tc_s 0; set ::tc_nt 0; set ::tc_last ""; set ::tc_done 0
    unset -nocomplain ::tc_rt ::tc_ref
    if {[info exists ::tc_shift] && [dict exists $::tc_shift $::TCTAG]} {
        set f [open [dict get $::tc_shift $::TCTAG]]
        foreach line [split [read $f] \n] { if {[lindex $line 0] eq "READY"} { set ::tc_ref [lindex $line 1] } }
        close $f
    }
    set ::v9b_bp ""; set ::v9b_q {}; set ::v9b_st wait
    tc_lab $::TCLAB.labels ::L
    tc_lab $::TCLAB.far2.labels ::L2
    tc_log "RUN $::TCTAG $::TCMACH seed $::TCSEED mode $::TCMODE rom $::TCROM"
    rg_fresh $::TCMACH $::TCROM tc_go
}
proc tc_go {} {
    rg_ram_random $::TCSEED
    debug set_bp 0xC72A {} tc_fvbl
    debug set_bp $::L(tk_go) {} {incr ::tc_nt}
    if {$::TCMODE eq "idle"} {
        set end 110.0; set step 1.0; set ::tc_abs 1
        after time 90.0 tc_state
        after time 90.5 tc_state
    } else {
        set end 120.0; set step 0.5; set ::tc_abs 1
        debug set_bp $::L2(x_flow_go) "\[peek $::L(sh_a)\] == $::L2(FAR2_BANK)" tc_flow
        after time [expr {[string match *moonsound* $::TCMACH] ? 15.0 : 10.0}] tc_start
        after time 0.02 tc_poll
    }
    for {set t $step} {$t < $end} {set t [expr {$t + $step}]} { after time $t [list tc_req [format d%05.1f $t]] }
    after time $end tc_end
}
proc tc_start {} {
    tc_log [format "START %.3f" [machine_info time]]
    set ::tc_s 1
    rg_press A
    after time 0.4 {rg_press -}
}
proc tc_req {name} {
    if {[string index $name 0] eq "d" && [info exists ::tc_abs] && !$::tc_abs} return
    if {[string index $name 0] eq "d" && [info exists ::tc_ref] && [info exists ::tc_rt] && [machine_info time] >= $::tc_rt + 1.2} {
        after time [expr {35 / 59.94 + $::tc_rt - $::tc_ref}] [list tc_req1 $name]
        return
    }
    tc_req1 $name
}
proc tc_req1 {name} {
    if {$::tc_want ne ""} { tc_log "MISS $::tc_want" }
    set ::tc_want $name
    after time 0.04 [list tc_fb $name]
}
proc tc_fvbl {} {
    if {$::tc_want eq ""} return
    set n $::tc_want
    set ::tc_want ""
    rg_dump9_now [file join $::tc_dir $n] - $::tc_nt
    tc_log [format "D %s front %.4f" $n [machine_info time]]
}
proc tc_fb {name} {
    if {$::tc_want ne $name} return
    set ::tc_want ""
    set r6 [tc_v9 6]
    if {[tc_v9 9] & 1} {
        rg_dump9 [file join $::tc_dir $name] - $::tc_nt
        tc_log [format "D %s p1 %.4f" $name [machine_info time]]
    } else {
        rg_dump9_now [file join $::tc_dir $name] - $::tc_nt
        tc_log [format "D %s now %.4f r6 %02X" $name [machine_info time] $r6]
    }
}
proc tc_state {} {
    set iff ?; catch {set iff [reg iff]}
    tc_log [format "S %.2f pc %04X sp %04X im %s iff %s v9vbl %d ticks %d" [machine_info time] [reg pc] [reg sp] [reg im] $iff [peek $::L(V9_VBL)] $::tc_nt]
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
    if {$::tc_s == 2 && $r6 == 5 && ($r8 & 0x80) && $hold == 0} {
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
proc tc_over {} {
    if {$::tc_s > 4 || $::tc_done} return
    if {$::tc_s < 4} { set ::tc_s 4; set ::tc_off 0; set ::tc_abs 0; tc_log [format "OVER %.3f" [machine_info time]] }
    poke $::L(lives) 1
    poke $::L(r_energy) 0
    after time 0.5 tc_over
}
proc tc_flow {} {
    if {[peek $::L(flow)] != 2 || [info exists ::tc_scored]} return
    set ::tc_scored 1
    set i 0
    foreach b {0 0x80 0 0} { poke [expr {$::L(score) + $i}] $b; incr i }
    tc_log [format "SCORE %.3f 800,000" [machine_info time]]
}
proc tc_end {} {
    if {$::tc_done} return
    set ::tc_done 1
    tc_state
    tc_log [format "END %.3f ticks %d" [machine_info time] $::tc_nt]
    close $::tc_fh
    unset -nocomplain ::tc_scored
    after realtime 0.2 tc_next
}
