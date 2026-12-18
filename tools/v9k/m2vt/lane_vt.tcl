# tools/v9k/m2vt/lane_vt.tcl (m2vt, 2026-12-17): the van's entrance wait (msx/van.asm vt_set, D1) against a player who
# shoots. Courses (each a fresh machine, as tools/v9k/m2c/m2c_pilot.tcl's):
#   m2clear  CLR, m2c's clear (FS-A1GT + gfx9000 + MoonSound, seed 41, to 260 s): before the van comes its pilot only
#            stands at x 1320-1346 facing right; it fires at the van and, once the van has stopped, at the passengers
#   m2clw    CLW, CLR's keys to tick ::m2vt_from; from then, while the van waits for its entrance (ED_PH 1) and RoboCop
#            stands (state 0), the pilot turns to the nearest live enemy on the street (m2c_enemies 1: the street slot
#            and map 2's first run of crowd slots, y 700 or more) and fires, as course CLK does from the boss point
#            (tools/v9k/m2tg2/m2tg2_kw.tcl); "P n shoot" marks the tick it starts; the rest is CLR's
# Before sourcing: ::p3_pre and ::p3_out (a build's prefix and a folder for the harness's own files, trailing /),
# ::p3_list {kind prefix out/} items, ::m2vt_from (a tick of round 2).
set ::p3_plan {0 0 0 0 0 0 0 0}
if {![info exists ::p3_items]} { set ::p3_items {m2clear} }
set VT [file dirname [file normalize [info script]]]
source $VT/../m2tg/lane_g2.tcl
if {[info procs m2vt_fight0] eq ""} { rename m2c_fight m2vt_fight0 }
proc m2c_fight {t x st} {
    if {[info exists ::m2vt_on] && $::m2vt_on && $t >= $::m2vt_from && [peek $::rg_label(ED_PH)] == 1 && $st == 0} {
        if {!$::m2vt_said} {
            set ::m2vt_said 1
            m2c_put "P $t shoot"
        }
        set best -1
        set target -1
        foreach ex [m2c_enemies 1] {
            set d [expr {abs($ex - $x)}]
            if {$best < 0 || $d < $best} { set best $d; set target $ex }
        }
        if {$target >= 0} { return [m2c_shootat $t [expr {$target >= $x}]] }
    }
    return [m2vt_fight0 $t $x $st]
}
proc cr2_m2clear {pre o done} { set ::m2vt_on 0; m2c_kind $pre $o $done CLR clear $::CR1_G 41 260 }
proc cr2_m2clw {pre o done} { set ::m2vt_on 1; set ::m2vt_said 0; m2c_kind $pre $o $done CLW clear $::CR1_G 41 260 }
