# tools/v9k/cr1/cr1_go.tcl (CR1, 2026-12-12): K4m's courses (tools/v9k/k4m/k4m_go.tcl, K4l's profile, K4g's chain) with
# each gate evaluation's parts logged, for the holds' breakdown (tools/v9k/cr1/cr1_ana.py). In OUT/cr1_parts.txt:
#   "G t tick camxw queue type top n verdict | s0 | s1 | s2 | s3 | s4 | land"   one full evaluation (msx/v9k/v9gate.asm gg1d
#   on): GWORK (differences from window line top, n lines) at gg3a (the head's room, with ED-209's when kept), after
#   g_lines (+ the last picture's counts), after g_satsub (- its enemies' entries), [CR1's builds: after g_robo (- RoboCop's
#   last picture, + his room)], after g_live (+ every live enemy's room, landings too), after g_ahead (+ the motorcycle
#   ahead): the final prediction; verdict y (it comes) or n; land: the types counted where they land (gl_l)
# usage: source this file; then cr1_prod PRE OUT DONE, cr1_lab PRE OUT DONE, cr1_sweep PRE OUT {VAR TV END ...} DONE
# (PRE: the build's path less .rom: PRE.rom, PRE.far31.labels and PRE.far24g.labels, the gate's FAR24 labels named as
# FAR30's for the harness)
set ::CR1_K [file normalize [file join [file dirname [info script]] .. .. ..]]
source $::CR1_K/tools/v9k/k4m/k4m_go.tcl
source $::CR1_K/tools/v9k/k4l/k4l_prof.tcl
source $::CR1_K/tools/v9k/k4g/k4g_chain.tcl
set ::k4l_win {32 46 60 72 74 86}
set ::k4l_dt 0.0002
proc k4i_tw {args} { source $::K/tools/v9k/paltime.tcl; pt_run {*}$args }
proc cr1_snap {} { if {![k4i_far]} return; lappend ::cr1_s [k4f_hex [k4i_L GWORK] [peek [k4i_L g_n]]] }
proc cr1_beg {} { if {![k4i_far]} return; set ::cr1_s {}; set ::cr1_land {} }
proc cr1_land {} { if {![k4i_far]} return; lappend ::cr1_land [format %02x [reg a]] }
proc cr1_end {v} {
    if {![k4i_far] || ![info exists ::cr1_s] || [llength $::cr1_s] < 5} { set ::cr1_s {}; return }
    k4i_put cr1_parts.txt [format "G %.4f %d %d %d %d %d %d %s | %s | %s" [machine_info time] $::v9r_nt [k4f_w16 0x3911] \
        [peek [k4i_L g_q]] [peek [k4i_L g_ty]] [peek [k4i_L g_top]] [peek [k4i_L g_n]] $v [join $::cr1_s " | "] \
        [join $::cr1_land ,]]
    set ::cr1_s {}
}
if {[info procs cr1_arm0] eq ""} { rename k4f_arm cr1_arm0 }
proc k4f_arm {} {
    cr1_arm0
    set ::cr1_s {}
    debug set_bp [k4i_L gg1d] {} cr1_beg
    debug set_bp [k4i_L gg3a] {} cr1_snap
    debug set_bp [expr {[k4i_L gg3a] + 3}] {} cr1_snap
    debug set_bp [expr {[k4i_L gg3a] + 6}] {} cr1_snap
    if {[dict exists $::k4f_l30 gg_rb]} { debug set_bp [expr {[k4i_L gg_rb] + 3}] {} cr1_snap }
    debug set_bp [k4i_L gg_ah] {} cr1_snap
    debug set_bp [expr {[k4i_L gg_ah] + 3}] {} cr1_snap
    debug set_bp [k4i_L gl_l] {} cr1_land
    debug set_bp [k4i_L gg_yes] {} {cr1_end y}
    debug set_bp [k4i_L gg_no] {} {cr1_end n}
}
set ::CR1_G Panasonic_FS-A1GT+gfx9000+moonsound
set ::CR1_S Panasonic_FS-A1ST+gfx9000+moonsound
set ::CR1_T Panasonic_FS-A1GT+gfx9000
proc cr1_rl {pre} { return "$pre.rom $pre.far31.labels $pre.far24g.labels" }
# the product's courses: PG (pictures logged), SP, T (TM2F's walk with K4l's profile and paltime), PS, TW (the walk's dumps)
proc cr1_prod {pre o done {which {PG SP T PS}}} {
    set ::W [file dirname $o]
    set PR [cr1_rl $pre]
    set BP {71 3 75 3 79 3 83 3 87 3 91 3 95 3 100 3 110 3 130 3}
    set ::k4i_dumps {}
    for {set k 0} {$k < 90} {incr k} { lappend ::k4i_dumps [expr {24.0 + 1.5 * $k}] }
    file delete -force $done
    set j {}
    foreach w $which {
        switch $w {
            PG { lappend j [list ${o}PG "set ::k4m_var w; set ::k4m_from 0; unset -nocomplain ::k4f_walkend; k4f_run $PR $::CR1_G ${o}PG 41 160 walk {} {$BP}"] }
            SP { lappend j [list ${o}SP "set ::k4m_var w; set ::k4m_from 0; set ::k4f_walkend 62; k4f_run $PR $::CR1_G ${o}SP 41 70 walk {} {47.3 3 48.86 1 50.0 3}"] }
            T  { lappend j [list ${o}T "set ::k4m_var w; set ::k4m_from 1000; unset -nocomplain ::k4f_walkend; k4l_tw $PR $::CR1_T ${o}T 41 88 walk {} {}"] }
            PS { lappend j [list ${o}PS "set ::k4m_var w; set ::k4m_from 0; unset -nocomplain ::k4f_walkend; k4f_run $PR $::CR1_S ${o}PS 43 160 walk {} {}"] }
            TW { lappend j [list ${o}TW "set ::k4m_var w; set ::k4m_from 1000; unset -nocomplain ::k4f_walkend; k4i_tw $PR $::CR1_T ${o}TW 41 160 walk {$::k4i_dumps} {}"] }
        }
    }
    k4g_chain $j $done
}
# the lab's (CHEAT=1 INVULN=1: invulnerable) 300 s walks: L1 (pictures logged, bursts), L2, L3
proc cr1_lab {pre o done {which {L1}}} {
    set ::W [file dirname $o]
    set LB [cr1_rl $pre]
    set BL {72 3 76 3 80 3 84 3 88 3 92 3 100 3 110 3 120 3 150 3 200 3}
    file delete -force $done
    set j {}
    foreach w $which {
        switch $w {
            L1 { lappend j [list ${o}L1 "set ::k4m_var w; set ::k4m_from 0; unset -nocomplain ::k4f_walkend; k4f_run $LB $::CR1_G ${o}L1 45 300 walk {} {$BL}"] }
            L2 { lappend j [list ${o}L2 "set ::k4m_var w; set ::k4m_from 0; unset -nocomplain ::k4f_walkend; k4f_run $LB $::CR1_G ${o}L2 46 300 walk {} {}"] }
            L3 { lappend j [list ${o}L3 "set ::k4m_var w; set ::k4m_from 0; unset -nocomplain ::k4f_walkend; k4f_run $LB $::CR1_S ${o}L3 48 300 walk {} {}"] }
        }
    }
    k4g_chain $j $done
}
# the sweep (K4m's): COURSES {NAME VAR TV END ...} on the lab, seed 45, FS-A1GT; pictures logged from TV - 3 s
proc cr1_sweep {pre o courses done} {
    set ::W [file dirname $o]
    set LB [cr1_rl $pre]
    file delete -force $done
    set j {}
    foreach {nm var tv end} $courses {
        lappend j [list ${o}$nm "k4m_course ${o}$nm $var $tv $end {$LB} $::CR1_G 45"]
    }
    k4g_chain $j $done
}
# CR1's verification on the lab (one chain, one fresh openMSX): L1, L2, L3 (300 s), then the sweep's 15 courses: K4m's key
# variants A-E from TV in each of round 1's three passes (TV: the camera at 200 in test ROM 39's L1, before the cross
# street), each to TV + 45 s (the cross street, the motorcycle's scene and ED-209's arrival); L1 is the plain walk (c00)
set ::cr1_tv {1 45.5 2 150.0 3 246.5}
proc cr1_vlab {pre o done} {
    set ::W [file dirname $o]
    set LB [cr1_rl $pre]
    file delete -force $done
    set j {}
    lappend j [list ${o}L1 "set ::k4m_var w; set ::k4m_from 0; unset -nocomplain ::k4f_walkend; k4f_run $LB $::CR1_G ${o}L1 45 300 walk {} {72 3 76 3 80 3 84 3 88 3 92 3 100 3 110 3 120 3 150 3 200 3}"]
    lappend j [list ${o}L2 "set ::k4m_var w; set ::k4m_from 0; unset -nocomplain ::k4f_walkend; k4f_run $LB $::CR1_G ${o}L2 46 300 walk {} {}"]
    lappend j [list ${o}L3 "set ::k4m_var w; set ::k4m_from 0; unset -nocomplain ::k4f_walkend; k4f_run $LB $::CR1_S ${o}L3 48 300 walk {} {}"]
    foreach {p tv} $::cr1_tv {
        set end [expr {$tv + 45 > 299.0 ? 299.0 : $tv + 45}]
        foreach v {A B C D E} {
            lappend j [list ${o}c$p$v "k4m_course ${o}c$p$v $v $tv $end {$LB} $::CR1_G 45"]
        }
    }
    k4g_chain $j $done
}
