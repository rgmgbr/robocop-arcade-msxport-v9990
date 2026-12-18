# tools/v9k/jy2/mapend.tcl (jy2, 2026-12-18): F5 for a build without the cheat keys, the product's: at each of ::me_t's
# seconds the round's end is asked as msx/cheatkeys.inc asks it (the music stopped, FL_CLEAR in flow), once the round runs
# (st_map set, flow 0), at the start of a tick (msx/input.asm read_input, where the cheat build reads the key). So a whole
# game of the product's own ROM comes to round 4 in minutes; the bonus round runs to its end by itself. A hook of
# tools/v9k/bn2/bn2.tcl, beside a pilot's; each end in OUT/bn_log.txt.
if {![info exists ::me_t]} { set ::me_t {46 62} }
set ::me_k 0
proc me_tick {} {
    if {$::me_k >= [llength $::me_t] || [machine_info time] < [lindex $::me_t $::me_k]} return
    if {[peek $::rg_label(st_map)] == 0 || [peek $::rg_label(flow)]} return
    incr ::me_k
    poke $::rg_label(mus_q) $::rg_label(MQ_STOP)
    poke $::rg_label(flow) $::rg_label(FL_CLEAR)
    bn_log "mapend: round's end $::me_k asked on map [peek $::rg_label(st_map)]"
}
debug set_bp $::rg_label(read_input) {} me_tick
