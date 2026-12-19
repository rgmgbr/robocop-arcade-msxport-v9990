# tools/v9k/jytime/clock.tcl (jytime, 2026-12-19): a round's clock through 0:30 and through 0:00, every V9990 frame (tools/v9k/jy4/burst.tcl)
# of both, for tools/v9k/jytime/clock.py.
# A ::bn_hook of tools/v9k/bn2/bn2.tcl. Before it: ::jt_map (the round: 1, 2 or 4; its key held in ::bn_keys), optionally ::jt_at (the
# round's tick at which the clock is set to 0:33; 60), ::jt_walk (the keys held, "" none), ::jt_over (1: then the clock at 0:02, so that
# he dies of it; 0: END after the first stretch), ::jt_n (its frames; 100) and ::jt_dn (the death's; 620).
# His energy is kept until the clock is at 0:00. Writes OUT/red.jyb from the first tick at 0:30 on, OUT/over.jyb from the 11th tick of
# his state 6 on, and in OUT/bn_log.txt "clock M:SS tick N" at each change.
foreach {v d} {jt_at 60 jt_walk "" jt_over 1 jt_n 100 jt_dn 620} { if {![info exists ::$v]} { set ::$v $d } }
source [file join [file dirname [file dirname [file normalize [info script]]]] jy4 burst.tcl]
set ::jb_ram 0
set ::jt_k 0
set ::jt_ph 0
set ::jt_last ""
set ::jt_six 0
proc jt_tick {} {
    if {[peek $::rg_label(st_map)] != $::jt_map || [peek $::rg_label(flow)] != 0} return
    set n [incr ::jt_k]
    set m [peek $::rg_label(t_min)]
    set s [peek $::rg_label(t_sec)]
    set c [format "%x:%02x" $m $s]
    if {$c ne $::jt_last} { set ::jt_last $c; bn_log "clock $c tick $n state [peek $::rg_label(r_state)] lives [peek $::rg_label(lives)]" }
    if {$m || $s} { poke $::rg_label(r_energy) [peek $::rg_label(r_emax)] }
    if {$n == 1} { rg_press $::jt_walk }
    switch $::jt_ph {
        0 { if {$n >= $::jt_at} { poke $::rg_label(t_min) 0; poke $::rg_label(t_sec) 0x33; set ::jt_ph 1 } }
        1 { if {!$m && $s == 0x30} { jb_now red $::jt_n; set ::jt_ph 2 } }
        2 {
            if {$::jb_on} return
            if {!$::jt_over} { set ::jt_ph 9; after time 0.1 bn_done; return }
            poke $::rg_label(t_sec) 0x02
            set ::jt_ph 3
        }
        3 {
            if {[peek $::rg_label(r_state)] != 6} return
            if {[incr ::jt_six] == 11} { bn_log "over: the recording, tick $n"; jb_now over $::jt_dn; set ::jt_ph 4 }
        }
        4 { if {!$::jb_on} { set ::jt_ph 9; after time 0.1 bn_done } }
    }
}
debug set_bp $::rg_label(tk_go) {} jt_tick
