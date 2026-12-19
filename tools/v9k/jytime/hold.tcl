# tools/v9k/jytime/hold.tcl (jytime, 2026-12-19): round ::jt_map's clock kept between 0:29 and 0:10, so that TIME is red to the round's
# end and what follows it is seen with it (STAGE CLEAR, the texts, the next round or the front). A ::bn_hook of tools/v9k/bn2/bn2.tcl,
# beside a pilot's.
proc jh_tick {} {
    if {[peek $::rg_label(st_map)] != $::jt_map || [peek $::rg_label(flow)] != 0} return
    set s [peek $::rg_label(t_sec)]
    if {[peek $::rg_label(t_min)] || $s > 0x29 || $s < 0x10} {
        poke $::rg_label(t_min) 0
        poke $::rg_label(t_sec) 0x29
    }
}
debug set_bp $::rg_label(tk_go) {} jh_tick
