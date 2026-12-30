# tools/v9k/fx72/fx72_omsx.tcl (fx72, 2026-12-30): the fights with ED-209 as they sound, in a headless openMSX (tools/v9k/eq2/ears.tcl's records: all.wav the music and the voices, fx.wav the SCC's
# channel of the effects alone, ears.txt every request and what the slot does with it), for tools/v9k/eq2/ears.py and tools/v9k/fx72/shellear.py.
# Before sourcing: ::x_t the clone, ::x_o the runs' folder, ::x_p the build's prefix, ::x_run the courses, ::x_d the folder with k8q.tcl and k9q.tcl; optionally ::x_mix, "stems" (the default: the FM left,
# the wave part right) or "whole" (the mix as its user hears it):
#   sg   round 1's fight on the FS-A1GT with a MoonSound;  ss  the same on the FS-A1ST without an OPL4. He walks to ED-209 (a pilot), then 26 s about it without a shot, then 26 s with a shot
#        every 4 frames of 30; neither of them is ever hurt
#   n8q, n9q  rounds 8 and 9 by the arcade's own keys (their files: tools/v9k/ocs/r8keys.py, tools/v9k/ots/r9keys.py), on the FS-A1GT with a MoonSound
set ::throttle off
foreach {v s} [list cq_only {} cq_p $::x_p cq_f5 $::x_p cq_o $::x_o cq_rule 0 cq_shots {}] { set ::$v $s }
source $::x_t/tools/v9k/eq2/ears.tcl
set ::ea_mix [expr {[info exists ::x_mix] ? $::x_mix : "stems"}]
source $::x_t/tools/v9k/hv1/chipq.tcl
proc ::cq_hook {} { if {[file tail $::bn_o] ne "zero"} { ea_on $::bn_n $::bn_o } }
set ::bn_queue {}
proc xw {a} { expr {[peek $a] + 256 * [peek [expr {$a + 1}]]} }
proc xl {n} { return $::rg_label($n) }
proc ed_hook {} {
    foreach {v d} {ed_k 0 ed_last -1 ed_still 0 ed_on 0 ed_t0 0} { set ::$v $d }
    after time 27 ed_step
}
proc ed_step {} {
    set E [xl tc_slot]
    set x [xw [xl rx]]
    incr ::ed_k
    if {[xw [xl t_run]] && [peek [xl st_round]] == 1} {
        poke [xl r_energy] 40
        if {[peek [xl ED_PH]] == 0} {
            if {$x == $::ed_last} { incr ::ed_still } else { set ::ed_still 0 }
            set ::ed_last $x
            if {$x < 1660} { set w R } elseif {($::ed_k / 45) % 2 && $x > 1600} { set w L } elseif {$x < 1720} { set w R } else { set w "" }
            if {$::ed_k % 6 < 2} { append w A }
            if {$::ed_still > 25 && $x < 1600 && $::ed_k % 20 < 4} { append w J }
            rg_press [expr {$w eq "" ? "-" : $w}]
        } else {
            if {!$::ed_on} { set ::ed_on 1; set ::ed_t0 [machine_info time]; bn_log "the boss's phase [peek [xl ED_PH]], his x $x"; ea_put "X boss" }
            if {[peek [xl ED_PH]] == 2} { poke [expr {$E + 15}] 22 }
            set t [expr {[machine_info time] - $::ed_t0}]
            set d [lindex {-60 -150 -12 60 150 -110} [expr {(int($t) / 7) % 6}]]
            set want [expr {[xw $E] + $d}]
            set w [expr {abs($x - $want) < 8 ? "" : $x < $want ? "R" : "L"}]
            if {$t >= 26 && $::ed_k % 4 < 2} { append w A }
            rg_press [expr {$w eq "" ? "-" : $w}]
            if {$t > 52} { bn_log "over"; ea_put "X over"; rg_press -; after time 0.05 bn_done; return }
        }
    }
    after time 0.0333 ed_step
}
cq_run zero $cq_gt $::cq_p 12 {0 -}
foreach n $::x_run {
    switch $n {
        sg { cq_run sg $cq_gt $::x_p 190 {0 - 10.00 A 10.30 - 26.0747 A 26.3747 -} {} ed_hook {set ::bn_seed 73} }
        ss { cq_run ss $cq_st $::x_p 190 {0 - 10.00 A 10.30 - 26.0747 A 26.3747 -} {} ed_hook {set ::bn_seed 74} }
        n8q { cq_run n8q $cq_gt $::x_p 175 {0 - 10.00 A 10.30 - 26.0747 8A 26.3747 8 46.0747 -} {} "source $::x_t/tools/v9k/ocs/r8keys.tcl" "set ::rk_in $::x_d/k8q.tcl; set ::bn_seed 81" }
        n9q { cq_run n9q $cq_gt $::x_p 165 {0 - 10.00 A 10.30 - 26.0747 9A 26.3747 9 46.0747 -} {} "source $::x_t/tools/v9k/ots/r9keys.tcl" "set ::rk_in $::x_d/k9q.tcl; set ::bn_seed 91" }
    }
}
bn_qnext
