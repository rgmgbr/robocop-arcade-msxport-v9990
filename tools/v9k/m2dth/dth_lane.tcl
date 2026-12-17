# tools/v9k/m2dth/dth_lane.tcl (m2dth, 2026-12-17): test ROM 47's faults at round 2's opening and at RoboCop's deaths, as
# the player sees them: every frame from each event's start to the game's return, dumped for tools/v9k/m2v46/v46_sheet.py's
# true raster. One cr2_seq session (lane a); every course a fresh machine with random power-on RAM (m2v46's harness,
# m2fix's dense series). The courses, each on the FS-A1GT (seed 41) and the FS-A1ST (41 by play, 43 for the clear pilot),
# each with the gfx9000 and the MoonSound:
#   dgo, dgs    by play (m2fix's fxgo, fxgs): map 1's clear, round 2's change and opening, then the energy at 1 every 5 s on
#               map 2 (the street's deaths) to the game over; 200 s (dgs 300 s: the FS-A1ST's first death on map 2 comes
#               later)
#   dvan, dvans D4's start (the 2 key at x_game_init) + m2c's clear pilot (m2fix's fxclrd, fxclrds): round 2's opening from
#               D4, then in the van's fight (ED_PH non-zero for DTH_VT ticks) the energy at 1, not kept until the life is
#               lost, then kept again: a death in the van's fight; 240 s
#   dvn, dvns   (folders DVN, DVNS) the same with the energy at 1 once the van is on (ED_PH non-zero and msx/van.asm's vn_on 1: before ED_PH the van's RAM is the tile cache's) for DTH_VT 60 ticks: a death with
#               the van in layer A and on the window
#   dst, dsts   (folders DST, DSTS) D4's start + the clear pilot, the energy at 1 after DTH_VT 450 ticks of the street
#               (ED_PH 0): a street death from D4's start, then the pilot clears map 2 (its end closing: dec)
#   dm1tN       dm1 with the energy at 1 from N s (44, 46, 47, 49, 51, 53): other phases of the closing's switch
#   dm1, dm1s   map 1 by play (KRGF's walk), the energy at 1 from 45 s, not kept: a death on map 1; 80 s
# The series (each 0.0164 s apart: one a V9990 frame, as m2fix's):
#   dop   m2_open (round 2's opening: READY?, the shutter): 230 dumps
#   dthN  RoboCop's state written 6 (dying), the Nth death of the course (N <= 3): 480 dumps (the fall, the closing, the
#         display off, the opening, the play again)
#   dpoN  m2_lopen + 2.4 s (after the Nth death's opening): every 0.25 s, 40 dumps (garbage that stays)
#   dec   m2_eclose (map 2's end closing after STAGE CLEAR): 150 dumps
# Before sourcing: ::v46_n (the D4 build's prefix), ::v46_o (the runs' folder, a trailing /), ::dth_list (the courses,
# {kind pre o}). The done file: ${::v46_o}dth.done.
set C4 [file dirname [file dirname [file normalize [info script]]]]
set ::v46_list {}
source $C4/m2v46/m2v46_lane.tcl
set ::v46_o2 $::v46_o
set ::v46_list2 {}
source $C4/m2v46/m2v46_lane2.tcl
set ::dth_van 0
set ::dth_m1 0
set ::DTH_VT 250
set ::dth_von 0
if {![info exists ::DTH_M1T]} { set ::DTH_M1T 45 }
if {[info procs dth_ev1] eq ""} {
    rename v46_ev dth_ev1
    proc v46_ev {n} {
        dth_ev1 $n
        if {$n eq "m2_open" && ![info exists ::v46_e(dop)]} { set ::v46_e(dop) 1; v46_mark dop; v46_ser dop 230 0.0164 }
        if {$n eq "m2_lopen"} { set k $::dth_n; v46_mark dpo$k; after time 2.4 [list v46_ser dpo$k 40 0.25] }
        if {$n eq "m2_eclose" && ![info exists ::v46_e(dec)]} { set ::v46_e(dec) 1; v46_mark dec; v46_ser dec 150 0.0164 }
    }
    # a death: r_state written 6
    rename m2r_conm dth_conm0
    proc m2r_conm {cmd code result op} {
        dth_conm0 $cmd $code $result $op
        if {[llength $cmd] < 2 || $code != 0} { return }
        set ::dth_n 0
        set ::dth_sv -1
        set ::dth_vk 0
        set ::dth_vdone 0
        debug set_watchpoint write_mem 0xE032 {} dth_st
        if {$::dth_m1} { set c $::v46_cid; after time $::DTH_M1T [list dth_m1k $c] }
    }
}
proc dth_st {} {
    set v [expr {$::wp_last_value & 255}]
    if {$v == $::dth_sv} return
    set ::dth_sv $v
    if {$v != 6 || $::dth_n >= 3} return
    incr ::dth_n
    v46_mark "dth$::dth_n map [peek 0xE2DA] lives [peek 0xE0BF]"
    v46_ser dth$::dth_n 480 0.0164
}
proc dth_m1k {c} {
    if {$c != $::v46_cid || $::dth_n > 0} return
    set ::cr2_kr_fill 0
    if {[peek 0xE070] > 1} { poke 0xE070 1 }
    after time 3 [list dth_m1k $c]
}
# the van's death: in m2c's tick, ED_PH non-zero for DTH_VT ticks, then the energy at 1 and not kept until a life is lost
if {[info procs dth_tick0] eq ""} {
    rename m2c_tick dth_tick0
    proc m2c_tick {} {
        dth_tick0
        if {!$::dth_van || $::dth_vdone == 2 || !$::m2c_go} return
        if {$::dth_vdone == 0 && ($::dth_von == 2 ? [peek $::rg_label(ED_PH)] == 0 : [peek $::rg_label(ED_PH)] != 0 && (!$::dth_von || [peek $::m2c_vn] == 1))} {
            incr ::dth_vk
            if {$::dth_vk >= $::DTH_VT} {
                set ::dth_vdone 1
                set ::dth_l0 [peek $::rg_label(lives)]
                set ::m2c_fill 0
                poke $::rg_label(r_energy) 1
                v46_mark "dvan energy 1"
            }
        } elseif {$::dth_vdone == 1} {
            if {[peek $::rg_label(lives)] < $::dth_l0} {
                set ::dth_vdone 2
                set ::m2c_fill 1
                set ::m2c_emax 0
                v46_mark "dvan life lost"
            } elseif {[peek $::rg_label(r_energy)] > 1} { poke $::rg_label(r_energy) 1 }
        }
    }
}
proc cr2_dgo {pre o done} { v46_go $o DGO; set ::dth_van 0; set ::dth_m1 0; set ::v46_red 0; set ::m2r_d4 0; set ::m2r_q 1; set ::m2r_go 1; cr5_kr1 $pre $o $done DGO $::CR1_G 41 200 0 1 }
proc cr2_dgs {pre o done} { v46_go $o DGS; unset -nocomplain ::m2r2_on; set ::dth_van 0; set ::dth_m1 0; set ::v46_red 0; set ::m2r_d4 0; set ::m2r_q 1; set ::m2r_go 1; cr5_kr1 $pre $o $done DGS $::CR1_S 41 300 0 1 }
proc cr2_dvk {pre o done nm mach seed von vt} { v46_go $o $nm; set ::dth_von $von; set ::DTH_VT $vt; set ::dth_van 1; set ::dth_m1 0; set ::v46_red 0; set ::v46_xt 0; set ::m2r_d4 0; set ::m2r_q 0; set ::m2r_go 0; m2c_kind $pre $o $done $nm clear $mach $seed 240 }
proc cr2_dvan {pre o done} { cr2_dvk $pre $o $done DVAN $::CR1_G 41 0 250 }
proc cr2_dvans {pre o done} { cr2_dvk $pre $o $done DVANS $::CR1_S 43 0 250 }
proc cr2_dvn {pre o done} { cr2_dvk $pre $o $done DVN $::CR1_G 41 1 60 }
proc cr2_dvns {pre o done} { cr2_dvk $pre $o $done DVNS $::CR1_S 43 1 60 }
proc cr2_dst {pre o done} { cr2_dvk $pre $o $done DST $::CR1_G 41 2 450 }
proc cr2_dsts {pre o done} { cr2_dvk $pre $o $done DSTS $::CR1_S 43 2 450 }
proc cr2_dm1 {pre o done} { set ::DTH_M1T 45; v46_go $o DM1; set ::dth_van 0; set ::dth_m1 1; set ::m2r_d4 0; set ::m2r_q 0; set ::m2r_go 0; cr5_kr1 $pre $o $done DM1 $::CR1_G 41 80 0 1 }
# dm1tN: dm1 with the energy at 1 from N s (other deaths' phases against the V9990's frame: vcl_fw's paths)
foreach k {44 46 47 49 51 53} { proc cr2_dm1t$k {pre o done} "set ::DTH_M1T $k; v46_go \$o DM1T$k; set ::dth_van 0; set ::dth_m1 1; set ::m2r_d4 0; set ::m2r_q 0; set ::m2r_go 0; cr5_kr1 \$pre \$o \$done DM1T$k \$::CR1_G 41 80 0 1" }
proc cr2_dm1s {pre o done} { set ::DTH_M1T 45; v46_go $o DM1S; set ::dth_van 0; set ::dth_m1 1; set ::m2r_d4 0; set ::m2r_q 0; set ::m2r_go 0; cr5_kr1 $pre $o $done DM1S $::CR1_S 43 80 0 1 }
set ::dth_n 0
if {[info exists ::dth_probe] && $::dth_probe} { source $C4/m2dth/dth_probe.tcl }
cr2_seq $::dth_list ${::v46_o}dth.done
