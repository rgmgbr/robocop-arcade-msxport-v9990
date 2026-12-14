# tools/v9k/m2tg2/m2tg2_kw.tcl (m2tg2, 2026-12-14): course CLK, "the walkers killed" (item 5: what a player who kills the
# street walkers gets). It is m2c's clear (tools/v9k/m2c/m2c_pilot.tcl m2clear: FS-A1GT, seed 41, to 260 s), except that
# while the van waits for its entrance (ED_PH 1, its vn_on already 30: msx/van.asm vt_set's D1 wait for the backlog
# and for map 2's street walkers, vt_xs2) the pilot shoots the nearest live enemy on the street (m2c_enemies 1, the
# passengers' rule), so that the van's wait ends as a player's who kills the walkers would. Source it after
# tools/v9k/m2tg/lane_g2.tcl's sources (it wraps m2c_fight); the kind m2clk then runs it: ::p3_items {m2clk}.
if {[info procs m2kw_fight0] eq ""} { rename m2c_fight m2kw_fight0 }
proc m2c_fight {t x st} {
    if {[info exists ::m2kw_on] && $::m2kw_on && [peek $::rg_label(ED_PH)] == 1 && $st == 0} {
        set best -1
        set target -1
        foreach ex [m2c_enemies 1] {
            set d [expr {abs($ex - $x)}]
            if {$best < 0 || $d < $best} { set best $d; set target $ex }
        }
        if {$target >= 0} { return [m2c_shootat $t [expr {$target >= $x}]] }
    }
    return [m2kw_fight0 $t $x $st]
}
proc cr2_m2clk {pre o done} { set ::m2kw_on 1; m2c_kind $pre $o $done CLK clear $::CR1_G 41 260 }
proc cr2_m2clear {pre o done} { set ::m2kw_on 0; m2c_kind $pre $o $done CLR clear $::CR1_G 41 260 }
proc cr2_m2clears {pre o done} { set ::m2kw_on 0; m2c_kind $pre $o $done CLS clear $::CR1_S 43 260 }
