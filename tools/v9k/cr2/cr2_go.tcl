# tools/v9k/cr2/cr2_go.tcl (CR2, 2026-12-12): CR1's courses (tools/v9k/cr1/cr1_go.tcl: K4m's harness and logs) on CR2's lab
# builds (tools/mkrom.py CR2W, CR2N: map 1's street backlog), with in OUT/cr2_log.txt:
#   "PH t tick camxw ph min sec q0 ap"   ED_PH written (the value: 1 the arrival counted, 2 the fight, 3 gone, 4 the clear),
#                                        the TIME then (BCD minutes, seconds), the street queue's count and those apart
#   "C t tick camxw rxv n"               (CR2W 3) a tick the scroll is held (msx/v9k/v9gate.asm gsw_y): RoboCop's x in the
#                                        view (rx - camera - 256), the street records waiting
# usage: source this file; then cr2_lab PRE OUT DONE [SWEEP] (L1-L3, 300 s, then CR1's 15 sweep courses to TV + 60 s),
# cr2_prod PRE OUT DONE [WHICH] (PG and PS 240 s), cr2_tw PRE OUT DONE (T: TM2F's walk with K4l's profile, 88 s; last in a
# session), cr2_lab0 (L1-L3 alone); cr2_seq {{KIND PRE OUT} ...} DONE runs them one after another
source [file join [file dirname [info script]] .. cr1 cr1_go.tcl]
proc cr2_put {line} { k4i_put cr2_log.txt $line }
proc cr2_ap {} { set n 0; for {set i 0} {$i < 7} {incr i} { if {[peek [expr {0x3FF4 + $i}]]} { incr n } }; return $n }
proc cr2_ph {} {
    cr2_put [format "PH %.4f %d %d %d %02x %02x %d %d" [machine_info time] $::v9r_nt [k4f_w16 0x3911] $::wp_last_value \
        [peek $::rg_label(t_min)] [peek $::rg_label(t_sec)] [peek $::rg_label(sp_q)] [cr2_ap]]
}
proc cr2_scw {} {
    set rv [expr {[k4f_w16 $::rg_label(rx)] - [k4f_w16 $::rg_label(cam_x)] - 256}]
    cr2_put [format "C %.4f %d %d %d %d" [machine_info time] $::v9r_nt [k4f_w16 0x3911] $rv [expr {[reg bc] & 255}]]
}
if {[info procs cr2_arm0] eq ""} { rename k4f_arm cr2_arm0 }
proc k4f_arm {} {
    cr2_arm0
    debug set_watchpoint write_mem $::rg_label(ED_PH) {} cr2_ph
    if {[dict exists $::k4f_l30 gsw_y]} { debug set_bp [k4i_L gsw_y] {[k4i_far]} cr2_scw }
}
proc cr2_lab {pre o done {sweep 1}} {
    set ::W [file dirname $o]
    set LB [cr1_rl $pre]
    file delete -force $done
    set j {}
    lappend j [list ${o}L1 "set ::k4m_var w; set ::k4m_from 0; unset -nocomplain ::k4f_walkend; k4f_run $LB $::CR1_G ${o}L1 45 300 walk {} {}"]
    lappend j [list ${o}L2 "set ::k4m_var w; set ::k4m_from 0; unset -nocomplain ::k4f_walkend; k4f_run $LB $::CR1_G ${o}L2 46 300 walk {} {}"]
    lappend j [list ${o}L3 "set ::k4m_var w; set ::k4m_from 0; unset -nocomplain ::k4f_walkend; k4f_run $LB $::CR1_S ${o}L3 48 300 walk {} {}"]
    if {$sweep} {
        foreach {p tv} $::cr1_tv {
            set end [expr {$tv + 60 > 299.0 ? 299.0 : $tv + 60}]
            foreach v {A B C D E} { lappend j [list ${o}c$p$v "k4m_course ${o}c$p$v $v $tv $end {$LB} $::CR1_G 45"] }
        }
    }
    k4g_chain $j $done
}
proc cr2_prod {pre o done {which {PG PS}}} {
    set ::W [file dirname $o]
    set PR [cr1_rl $pre]
    file delete -force $done
    set j {}
    foreach w $which {
        switch $w {
            PG { lappend j [list ${o}PG "set ::k4m_var w; set ::k4m_from 0; unset -nocomplain ::k4f_walkend; k4f_run $PR $::CR1_G ${o}PG 41 240 walk {} {}"] }
            PS { lappend j [list ${o}PS "set ::k4m_var w; set ::k4m_from 0; unset -nocomplain ::k4f_walkend; k4f_run $PR $::CR1_S ${o}PS 43 240 walk {} {}"] }
            T  { lappend j [list ${o}T "set ::k4m_var w; set ::k4m_from 1000; unset -nocomplain ::k4f_walkend; k4l_tw $PR $::CR1_T ${o}T 41 88 walk {} {}"] }
        }
    }
    k4g_chain $j $done
}
# (T last in a session: K4l's profile and paltime stay armed for the runs after it)
proc cr2_tw {pre o done} { cr2_prod $pre $o $done T }
proc cr2_lab0 {pre o done} { cr2_lab $pre $o $done 0 }
# several chains one after another in one openMSX: cr2_seq {{lab|prod PRE OUT} ...} DONE
proc cr2_seq {items done} {
    if {![llength $items]} { set f [open $done w]; puts $f done; close $f; return }
    lassign [lindex $items 0] kind pre o
    set d ${o}${kind}.done
    cr2_$kind $pre $o $d
    cr2_swait $d [lrange $items 1 end] $done
}
proc cr2_swait {d rest done} {
    if {[file exists $d]} { cr2_seq $rest $done; return }
    after realtime 5 [list cr2_swait $d $rest $done]
}
