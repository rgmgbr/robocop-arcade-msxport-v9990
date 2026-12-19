# tools/v9k/jy7/j7time.tcl (jy7, 2026-12-18): where a picture's time goes, from the boss point on. A part of a ::bn_hook, after the pilot's.
# OUT/time.txt: a line a picture: its number, ED_PH, the rules' tick, then "label ms" for each stretch of the picture from its start
# (m4_pic) on; "tick MS" the time the rules took since the last picture's end. ::j7t_pts: {BANK LABEL NAME ...}.
bn_labels 39                    ;# (each run anew: the ROMs of a session differ)
bn_labels 35
bn_labels 31
if {![info exists ::j7t_pts]} {
    set ::j7t_pts {35 m4p1 go 39 m7p_cam cam 35 m4_hudc hud 35 m4_walk walk 35 m4_l4 expl 39 m7p_rob rob 35 m4_gren gren 39 m7p_l3 l3 39 m7p_l2 l2 39 m7p_end end 35 m4z1 hide}
}
set ::j7t_f [open [file join $::bn_o time.txt] w]
set ::j7t_l {}
set ::j7t_t 0
set ::j7t_e 0
proc j7t_at {n} {
    set t [machine_info time]
    if {[peek $::rg_label(ED_PH)] == 0} { set ::j7t_t $t; return }
    if {$n eq "pic"} {
        set ::j7t_l [list tick [format %.2f [expr {1000 * ($t - $::j7t_e)}]]]
        set ::j7t_p $n
        set ::j7t_t $t
        return
    }
    lappend ::j7t_l $::j7t_p [format %.2f [expr {1000 * ($t - $::j7t_t)}]]
    set ::j7t_p $n
    set ::j7t_t $t
    if {$n eq "over"} {
        set ::j7t_e $t
        set k [expr {$::rg_label(ED_PH) + 3}]
        puts $::j7t_f "[format %.4f $t] ph [peek $::rg_label(ED_PH)] t [expr {[peek $k] + 256 * [peek [expr {$k + 1}]]}] $::j7t_l"
        flush $::j7t_f
    }
}
debug set_bp $::bl35(m4_pic) {} {j7t_at pic}
foreach {b l n} $::j7t_pts {
    if {[set ::bl${b}($l)] >= 0x8000} { bn_bp $b $l [list j7t_at $n] } else { debug set_bp [set ::bl${b}($l)] {} [list j7t_at $n] }
}
debug set_bp $::bl31(ce_wait) {} {if {[info exists ::j7t_p] && $::j7t_p eq "hide"} { j7t_at over }}
