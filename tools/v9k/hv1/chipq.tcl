# tools/v9k/hv1/chipq.tcl (hv1, 2026-12-20): whole games on every round under the real chip's rule (tools/v9k/hv1/chip.tcl), one after another in a
# headless openMSX, for tools/v9k/hv1/chip.py. Before sourcing:
#   ::cq_o     the runs' folder
#   ::cq_p     the plain D4 build's prefix (PRE.rom with PRE.labels and PRE.farN.labels beside it)
#   ::cq_f5    the D4 cheat build's (F5 ends a round);  ::cq_inv  the invulnerable one's (optional)
#   ::cq_rule  1: the real chip's rule (the check); 0: openMSX's own (a reference);  ::cq_v  what the rule leaves in the other layer (30h)
#   ::cq_only  the courses to run (default: all but chain)
#   ::cq_shots the seconds at which each course keeps its picture (default: none), for tools/v9k/bn2/shot.py (a sheet; --pairs REF FOLDER)
# The courses, FS-A1GT + gfx9000 + MoonSound where not said:
#   f5      the six rounds by F5, 330 s: every opening, closing, text, both shooting ranges, the end, the front (F5 skips STAGE CLEAR: r1, r2, r4c, r5c show it)
#   bn      F5 at rounds 1 and 2 alone, 240 s: the bonus round played to its own end by nobody, its rating, the way into round 4 (F5 leaves the range by another way)
#   bn6     (r6) round 6 from the 6 key, 170 s: the second range played to its own end by nobody, its rating, the end of the game
#   f5d     (EQ1) as f5, the two video chips out of step as on a real machine, where each has its own clock: the V9958's blank ::cq_dl lines (100) later in the
#           V9990's picture than openMSX ever has it (tools/v9k/fx58/drift.tcl, from 12 s on). What is timed by the V9958's interrupt falls on other lines then:
#           a display-off that openMSX's one clock puts right under the picture falls in it
#   r1, r2  rounds 1 and 2 played to their clears by keys (tools/v9k/jy5/r12run.tcl's)
#   o1, o2, o4, o5   rounds 1, 2, 4 and 5 with nobody at the keys: his lives lost, the deaths' windows, GAME OVER, the front (FS-A1ST, no OPL4)
#   g1, g2, g4, g5  (EQ1) GAME OVER of rounds 1, 2, 4 and 5: nobody at the keys, his clock put near its end twice and his lives at 1, the last, the second time (o1 and o2 lose one
#           life in 300 s): the death's window, GAME OVER, the way to the front. The two video chips out of step, as in f5d: GAME OVER's display-off then falls amid the picture
#   idle    nobody at the keys from the reset (FS-A1ST)
#   r4c, r5c   rounds 4 and 5 played to their real ends by the pilots (his energy kept full: tools/v9k/jy5/r4crowd.tcl, tools/v9k/nf2/r5pilot.tcl, "clear"),
#           then nobody at the keys: round 5, or round 6's range, for 45 s. F5 leaves out what only these show: the boss's death, STAGE CLEAR over the play, round 4's arrest (on
#           test ROM 56 the man who walks in there was the one figure of that round's end that the write rule spoiled)
#   i5      round 5 to its end with the invulnerable build (FS-A1ST)
#   chain   rounds 2 to 6 by keys to their real ends, the name entry and the front (tools/v9k/nft57/chain57.tcl; ::cq_c: its build prefix)
set ::CQ_DIR [file dirname [file normalize [info script]]]
set ::CQ_T [file dirname $::CQ_DIR]
source [file join $::CQ_T bn2 bnqueue.tcl]
foreach {n v} {cq_rule 1 cq_only {idle f5 bn f5d r1 r2 o1 o2 o4 o5 g1 g2 g4 g5 r4c r5c bn6 i5} cq_crc 1 cq_v 0x30 cq_shots {} cq_dl 100} { if {![info exists ::$n]} { set ::$n $v } }
proc cq_hook {} { source [file join $::CQ_DIR chip.tcl]; ch_on $::bn_o $::bn_end }
# (the course's own hook first: r12same.tcl closes its last log's channel, whose name a new file may have)
proc cq_run {n m rom end keys {f5 {}} {hook ""} {extra ""}} {
    lappend ::bn_queue "set ::bn_machine $m; set ::bn_n {$rom}; set ::bn_o {$::cq_o/$n}; set ::bn_end $end; set ::bn_keys {$keys}; set ::bn_f5 {$f5}; set ::bn_shots {$::cq_shots}; set ::ch_rule $::cq_rule; set ::ch_v $::cq_v; set ::ch_crc $::cq_crc; $extra; set ::bn_hook {$hook; cq_hook}"
}
proc cq_short {} { poke $::rg_label(t_min) 0; poke [expr {$::rg_label(t_min) + 1}] 5 }
set cq_drift "source [file join $::CQ_T fx58 drift.tcl]"
set cq_dset "set ::dr_lines $::cq_dl; set ::dr_at 12; set ::ir_map 1"
proc cq_over {} { after time 44 cq_short; after time 74 {poke $::rg_label(lives) 1; cq_short} }
set ::bn_queue {}
set cq_gt Panasonic_FS-A1GT+gfx9000+moonsound
set cq_st Panasonic_FS-A1ST+gfx9000
# (the first machine of a session starts some microseconds later than the next ones: a short run goes first, tools/v9k/jy5/r12run.tcl)
cq_run zero $cq_gt $::cq_p 12 {0 -}
foreach n $::cq_only {
    switch $n {
        idle { cq_run idle $cq_st $::cq_p 150 {0 -} }
        f5 { cq_run f5 $cq_gt $::cq_f5 330 {0 - 10.00 A 10.30 - 26.00 A 26.30 -} {45 95 125 160 210 250} }
        bn { cq_run bn $cq_gt $::cq_f5 240 {0 - 10.00 A 10.30 - 26.00 A 26.30 -} {45 95} }
        bn6 { cq_run bn6 $cq_gt $::cq_p 170 {0 - 10.00 A 10.30 - 26.0747 6A 26.3747 6 46.0747 -} }
        f5d {
            cq_run f5d $cq_gt $::cq_f5 330 {0 - 10.00 A 10.30 - 26.00 A 26.30 -} {45 95 125 160 210 250} $cq_drift $cq_dset
        }
        r1 { cq_run r1 $cq_gt $::cq_p 420 {0 - 10.00 A 10.30 - 26.0747 A 26.3747 -} {} "source [file join $::CQ_T jy5 r12same.tcl]" "set ::rs_map 1; set ::rs_mode play; set ::rs_n 9000; set ::rs_dumps {}" }
        r2 { cq_run r2 $cq_gt $::cq_p 420 {0 - 10.00 A 10.30 - 26.0747 2A 26.3747 2 46.0747 -} {} "source [file join $::CQ_T jy5 r12same.tcl]" "set ::rs_map 2; set ::rs_mode play; set ::rs_n 9000; set ::rs_dumps {}" }
        o1 { cq_run o1 $cq_st $::cq_p 300 {0 - 10.00 A 10.30 - 26.0747 A 26.3747 -} }
        o2 { cq_run o2 $cq_st $::cq_p 300 {0 - 10.00 2A 10.30 2 29.0 -} }
        g1 { cq_run g1 $cq_st $::cq_p 130 {0 - 10.00 A 10.30 - 26.0747 A 26.3747 -} {} "$cq_drift; cq_over" $cq_dset }
        g2 { cq_run g2 $cq_st $::cq_p 130 {0 - 10.00 2A 10.30 2 29.0 -} {} "$cq_drift; cq_over" $cq_dset }
        g4 { cq_run g4 $cq_st $::cq_p 130 {0 - 10.00 4A 10.30 4 29.0 -} {} "$cq_drift; cq_over" $cq_dset }
        g5 { cq_run g5 $cq_st $::cq_p 130 {0 - 10.00 5A 10.30 5 29.0 -} {} "$cq_drift; cq_over" $cq_dset }
        o4 { cq_run o4 $cq_st $::cq_p 300 {0 - 10.00 4A 10.30 4 29.0 -} }
        o5 { cq_run o5 $cq_st $::cq_p 300 {0 - 10.00 5A 10.30 5 29.0 -} }
        r4c {
            cq_run r4c $cq_gt $::cq_p 420 {0 - 10.00 A 10.30 - 26.0747 4A 26.3747 4 46.0747 -} {} "source [file join $::CQ_T jy5 r4crowd.tcl]" \
                {foreach {v d} {r4_fill 1 r4_objs 0 r4_dt {} r4_lives {} r4_after 45} { set ::$v $d }; set ::r4_mode clear}
        }
        r5c {
            cq_run r5c $cq_gt $::cq_p 420 {0 - 10.00 A 10.30 - 26.0747 5A 26.3747 5 46.0747 -} {} "source [file join $::CQ_T nf2 r5pilot.tcl]" \
                {foreach {v d} {r5_fill 1 r5_objs 0 r5_dt {} r5_lives {} r5_pics {} r5_then 0 r5_after 45} { set ::$v $d }; set ::r5_mode clear}
        }
        i5 {
            if {[info exists ::cq_inv]} {
                cq_run i5 $cq_st $::cq_inv 320 {0 - 10.00 5A 10.30 5 29.0 -} {} "source [file join $::CQ_T nf2 r5pilot.tcl]" \
                    {foreach {v d} {r5_fill 0 r5_objs 1 r5_dt {} r5_lives {} r5_pics {} r5_then 0} { set ::$v $d }; set ::r5_mode clear; set ::r5_after 45}
            }
        }
        chain {}
    }
}
proc cq_chain {} {
    # chain57.tcl makes its own machine: the hook goes on when it is there
    file mkdir $::cq_o/chain
    set ::c54_n $::cq_c
    set ::c54_o $::cq_o/chain/
    set ::c54_m G
    set ::c54_tail 640
    set ::c54_dt 20.0
    after machine_switch {source [file join $::CQ_DIR chip.tcl]; ch_on $::cq_o/chain}
    uplevel #0 [list source [file join $::CQ_T nft57 chain57.tcl]]
}
if {$::cq_only eq "chain"} { set ::ch_rule $::cq_rule; set ::ch_v $::cq_v; set ::ch_crc $::cq_crc; cq_chain } else { bn_qnext }
