# tools/v9k/jy9/jyflow.tcl (jy9, 2026-12-18): what the game is doing, for tools/v9k/jy9/jysnd.tcl's log (sourced after it): every 1/120 s a
# few of its variables are read, and a line goes into OUT/jysnd.txt when one has changed:
#   ... F NAME OLD NEW    ED_PH the boss's phase, AR_ST the arrest's state, flow, r_state (6 he dies), lives, st_map, st_round, wp_cur,
#                         on0, on1 the vehicles (1 alive, 2 dying, 3 gone), st0, st1 their claws' holds, disp the V9990's display (R#8 bit 7)
set ::jf_v {}
foreach {n a} [list ED_PH $::rg_label(ED_PH) AR_ST $::rg_label(AR_ST) flow $::rg_label(flow) r_state $::rg_label(r_state) lives $::rg_label(lives) \
        st_map $::rg_label(st_map) st_round $::rg_label(st_round) wp_cur $::rg_label(wp_cur) on0 [expr {$::rg_label(tc_slot) + 64}] \
        on1 [expr {$::rg_label(tc_slot) + 112}] t_min $::rg_label(t_min)] { lappend ::jf_v $n $a }
array unset ::jf_o
proc jf_go {} {
    foreach {n a} $::jf_v {
        set v [peek $a]
        if {![info exists ::jf_o($n)] || $::jf_o($n) != $v} {
            if {[info exists ::jf_o($n)]} { js_put "F $n $::jf_o($n) $v" }
            set ::jf_o($n) $v
        }
    }
    set v [expr {[debug read {Sunrise GFX9000 regs} 8] >> 7}]
    if {![info exists ::jf_o(disp)] || $::jf_o(disp) != $v} {
        if {[info exists ::jf_o(disp)]} { js_put "F disp $::jf_o(disp) $v" }
        set ::jf_o(disp) $v
    }
    after time 0.00833 jf_go
}
after time 0.00833 jf_go
