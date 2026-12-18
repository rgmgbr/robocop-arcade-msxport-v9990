# tools/v9k/m2fin/pw_probe.tcl (m2fin, 2026-12-18): the van's passengers at the street queue's head (msx/v9k/v9gate.asm
# g2_kid): each refusal and each coming, with the refused decisions so far (the queue's wait word, g_wt + 2 x g_q). Source
# it after tools/v9k/m2lim/lim_probe.tcl (its lim_m, lim_lab) with ::pw_pre (the build's prefix, for its FAR24 labels); it
# arms at each course's k4f_arm. Writes OUT/pw_probe.txt (OUT the course's folder, ::v9r_out); m the pilot's tick:
#   "K m no n pwd"   a passenger refused (n: his refused decisions before this one; pwd: ML_PWD, 255 from G2_PSB on:
#                    the bullets and the grenades held off his lines too; g1: from G2_PSR on, RoboCop and his shots as drawn)
#   "K m gy n"       he comes with none of his lines on the window, or by the guard (n >= G2_PSW)
#   "K m 2y n pwd"   he comes with room on his lines
#   "G m x y"        a grenade made in this tick freed while a passenger waits (msx/far12.asm ml_pwt: its x, y)
if {[info procs pw_arm0] eq ""} { rename k4f_arm pw_arm0 }
proc k4f_arm {} { pw_arm0; pw_arm }
proc pw_arm {} {
    if {[info exists ::pw_out] && [info exists ::pw_buf]} { pw_flush }
    set ::pw_out [file join $::v9r_out pw_probe.txt]
    file delete $::pw_out
    set ::pw_buf {}
    if {[info exists ::m2c_on] && $::m2c_on && [info exists ::m2c_cfg]} { set pre [lindex $::m2c_cfg 0] } else { set pre $::pw_pre }
    set bk [lim_lab $pre.far24.labels FAR24_BANK]
    set ::pw_wt [lim_lab $pre.far24.labels g_wt]
    set ::pw_q [lim_lab $pre.far24.labels g_q]
    set ::pw_d [lim_lab $pre.far24.labels ML_PWD]
    set b12 [lim_lab $pre.far12.labels FAR12_BANK]
    set g [lim_lab $pre.far12.labels mpt3]
    if {$g >= 0 && [lim_lab $pre.far12.labels ml_pwt] >= 0} {
        debug set_bp [expr {$g - 3}] "\[info exists ::m2a_cur(5)\] && \$::m2a_cur(5) == $b12" pw_gren
    }
    foreach {lab k} {gk_no no gk_gy gy gk_2y 2y} {
        set a [lim_lab $pre.far24.labels $lab]
        if {$a < 0} continue
        debug set_bp $a "\[info exists ::m2a_cur(5)\] && \$::m2a_cur(5) == $bk" [list pw_hit $k]
    }
}
proc pw_hit {k} {
    set w [expr {$::pw_wt + 2 * [peek $::pw_q]}]
    set n [expr {[peek $w] | ([peek [expr {$w + 1}]] << 8)}]
    set d [expr {$::pw_d < 0 ? 0 : [peek $::pw_d]}]
    if {$k eq "gy"} { pw_put "K [lim_m] gy $n" } else { pw_put "K [lim_m] $k $n $d" }
}
proc pw_gren {} {
    set ix [reg ix]
    set x [expr {[peek [expr {$ix + 3}]] | ([peek [expr {$ix + 4}]] << 8)}]
    set y [expr {[peek [expr {$ix + 6}]] | ([peek [expr {$ix + 7}]] << 8)}]
    pw_put "G [lim_m] $x $y"
}
proc pw_put {line} {
    lappend ::pw_buf $line
    if {[llength $::pw_buf] >= 50} { pw_flush }
}
proc pw_flush {} {
    if {![info exists ::pw_buf] || ![llength $::pw_buf]} return
    set f [open $::pw_out a]
    puts $f [join $::pw_buf \n]
    close $f
    set ::pw_buf {}
}
if {[info procs pw_fin0] eq ""} { rename m2c_fin pw_fin0 }
proc m2c_fin {} { pw_flush; pw_fin0 }
if {[info procs pw_v9e0] eq "" && [info procs v9r_end] ne ""} {
    rename v9r_end pw_v9e0
    proc v9r_end {args} { pw_flush; pw_v9e0 {*}$args }
}
