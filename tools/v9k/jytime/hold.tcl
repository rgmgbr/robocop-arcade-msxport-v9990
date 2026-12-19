# tools/v9k/jytime/hold.tcl (jytime, 2026-12-19): the clock of the rounds of ::jt_map (one or more: 4, or {2 4}) kept between 0:29 and
# 0:10, so that TIME is red to the round's end and what follows it is seen with it (STAGE CLEAR, the texts, the next round or the front).
# A ::bn_hook of tools/v9k/bn2/bn2.tcl, beside a pilot's. ::jt_from: from that tick of the round on (1), for a pilot whose course must
# not change before.
if {![info exists ::jt_from]} { set ::jt_from 1 }
set ::jh_n 0
proc jh_tick {} {
    if {[lsearch $::jt_map [peek $::rg_label(st_map)]] < 0 || [peek $::rg_label(flow)] != 0} return
    if {[incr ::jh_n] < $::jt_from} return
    set s [peek $::rg_label(t_sec)]
    if {[peek $::rg_label(t_min)] || $s > 0x29 || $s < 0x10} {
        poke $::rg_label(t_min) 0
        poke $::rg_label(t_sec) 0x29
    }
}
debug set_bp $::rg_label(tk_go) {} jh_tick
