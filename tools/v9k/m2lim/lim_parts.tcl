# tools/v9k/m2lim/lim_parts.tcl (m2lim, 2026-12-18): where the bullet rule's time goes, sourced after
# tools/v9k/m2lim/lim_probe.tcl and lim_time.tcl in a lane (W/m2lim_runs/lane_f6p.tcl): each map 2 tick, the time
# between the room test's parts (msx/far8.asm ml_rm; FAR24's ml_room; FAR12's ml_pth1 and ml_snc; FAR24's ml_room2,
# g_lines, g2_shs, g2_bkr; FAR12's ml_pr2, its pairs' loop mlp1, its last count), summed over the tick's tests, as
# "Q tick pre room pth1 snc r2a glines shs bkr quick pairs final pairs-count" lines (microseconds) before its R line.
# The labels' places come from ::lim_pre's labels (FAR8 34, FAR12 38, FAR24 50: f6's banks).
set ::lim_qseg {pre room pth1 snc r2a glines shs bkr quick pairs final}
proc lim_q0 {} { foreach s $::lim_qseg { set ::lim_q($s) 0.0 }; set ::lim_qn 0; set ::lim_qc {}; set ::lim_qt 0 }
proc lim_qm {seg} {
    if {![info exists ::lim_tt]} return
    set t [machine_info time]
    if {$::lim_qc ne ""} { set ::lim_q($::lim_qc) [expr {$::lim_q($::lim_qc) + ($t - $::lim_qt)}] }
    set ::lim_qc $seg
    set ::lim_qt $t
}
proc lim_qpair {} { if {[info exists ::lim_tt]} { incr ::lim_qn } }
proc lim_tarm2 {} {
    set p $::lim_pre
    foreach {lab f bank seg} {ml_rm far8 34 pre ml_room far24 50 room ml_pth1 far12 38 pth1 ml_snc far12 38 snc \
            ml_room2 far24 50 r2a g_lines far24 50 glines g2_shs far24 50 shs g2_bkr far24 50 bkr ml_pr2 far12 38 quick \
            mlp1 far12 38 pairs} {
        set a [lim_lab $p.$f.labels $lab]
        debug set_bp $a "\[info exists ::m2a_cur(5)\] && \$::m2a_cur(5) == $bank && \$::lim_qc ne \"$seg\"" [list lim_qm $seg]
    }
    debug set_bp [expr {[lim_lab $p.far12.labels mlg_ov] - 2}] {[info exists ::m2a_cur(5)] && $::m2a_cur(5) == 38} {lim_qm final}
    debug set_bp [lim_lab $p.far12.labels ml_pair] {[info exists ::m2a_cur(5)] && $::m2a_cur(5) == 38} lim_qpair
}
rename lim_tarm lim_tarm1
proc lim_tarm {} { lim_tarm1; lim_q0; lim_tarm2 }
rename lim_tin lim_tin1
proc lim_tin {} { lim_tin1; lim_q0 }
rename lim_tout lim_tout1
proc lim_tout {} {
    if {![info exists ::lim_tt]} return
    lim_qm out
    set l "Q [lim_m]"
    foreach s $::lim_qseg { append l [format " %.0f" [expr {$::lim_q($s) * 1e6}]] }
    lim_put "$l $::lim_qn"
    lim_tout1
}
