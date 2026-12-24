# tools/v9k/ote/oteomsx.tcl (ote, 2026-12-24): the arcade's ending in a headless openMSX (lane a or b) under the real chip's rules (tools/v9k/hv1/chip.tcl), for oteomsx.py and chip.py.
# Before sourcing: ::oe_o the runs' folder, ::oe_p the plain D4 build's prefix, ::oe_f5 the cheat build's (its .rom, .labels and .farN.labels), ::oe_len the pictures' seconds (54.07: end.json);
# optionally ::oe_only the courses. The machine is a fresh one with noise in its memories; START is asked for again and again with the round's key held until the round begins.
#   gt9  FS-A1GT, MoonSound, the cheat build: round 9 by its key, F5 in its 90th tick: its last picture fades, the ending, three letters in the name entry, BEST PLAYERS, START: round 1
#   st9  FS-A1ST without an OPL4: the same
#   gt0  FS-A1GT, MoonSound, the plain build: the 0 key; then nobody at the keys, to the front's second screen
#   st0  FS-A1ST without an OPL4: the same
# OUT/COURSE/bn_log.txt: "t T EVENT ..."; fNNN.* the round's fade, pNNN.* the ending's pictures, eNNN.* what comes after (tools/v9k/bn2/bnshot.tcl; .v9state: "t T f EZ_F n PICTURES"); chip.* the chip's.
set ::OE_D [file dirname [file dirname [file normalize [info script]]]]
foreach {v d} {oe_only {gt9 st9 gt0 st0} oe_len 54.07 oe_seed 73} { if {![info exists ::$v]} { set ::$v $d } }
set ::cq_only {}
set ::cq_p $::oe_p
set ::cq_f5 $::oe_f5
set ::cq_o $::oe_o
source [file join $::OE_D hv1 chipq.tcl]
set ::bn_queue {}
proc oe_w {n} { expr {[peek $::bl56($n)] + 256 * [peek [expr {$::bl56($n) + 1}]]} }
proc oe_state {} { format "t %.6f f %d n %d map %d round %d" [machine_info time] [oe_w ez_f] [oe_w ez_shn] [peek $::rg_label(st_map)] [peek $::rg_label(st_round)] }
proc oe_shot {k at} { after time $at [list bn_shot [file join $::bn_o [format %s%03d $k [incr ::oe_n($k)]]] oe_state] }
proc oe_once {label cmd} {                              ;# at FAR56's label, the first time
    set ::oe_done($label) 0
    bn_bp 56 $label "if {!\$::oe_done($label)} { set ::oe_done($label) 1; bn_log {$label}; $cmd }"
}
proc oe_hook {key f5} {
    bn_labels 56
    bn_labels 15
    foreach k {f p e} { set ::oe_n($k) 0 }
    set ::oe_key $key
    set ::oe_k 0
    set ::oe_tk 0
    set ::oe_rec 0
    after time 10 { keymatrixdown {*}$::oe_key; oe_press }
    if {$f5} {
        set ::oe_bp [debug set_bp $::rg_label(tk_go) {} {
            if {[peek $::rg_label(st_map)] == 7 && [incr ::oe_tk] == 90} {
                keymatrixdown 7 0x02
                bn_log "F5"
                after time 0.3 { keymatrixup 7 0x02 }
                debug remove_bp $::oe_bp
            }
        }]
    }
    oe_once end_go { for {set i 0} {$i < 14} {incr i} { oe_shot f [expr {0.02 + $i * 0.105}] } }
    oe_once end_in {}
    oe_once ez_lp {
        for {set i 0} {$i < 8} {incr i} { oe_shot p [expr {0.05 + $i * 0.19}] }
        for {set t 2.0} {$t < $::oe_len - 3.2} {set t [expr {$t + 1.37}]} { oe_shot p $t }
        for {set i 0} {$i < 14} {incr i} { oe_shot p [expr {$::oe_len - 3.1 + $i * 0.24}] }
    }
    oe_once ez_out {}
    bn_bp 15 x_bt_entry { if {![set ::oe_rec]} { set ::oe_rec 1; bn_log "the name entry"; oe_entry } }
}
proc oe_entry {} {                                      ;# nobody at the keys (the 0 key's courses), or three letters, then START in the front
    foreach t {2.0 4.0 14.0 18.0 36.0 44.0} { oe_shot e $t }
    if {!$::oe_play} return
    set t 2.5
    foreach d {0.12 0.17 0.22} {
        after time $t { keymatrixdown 8 0x80 }
        after time [expr {$t + $d}] { keymatrixup 8 0x80 }
        after time [expr {$t + $d + 0.1}] { keymatrixdown 8 0x01 }
        after time [expr {$t + $d + 0.2}] { keymatrixup 8 0x01 }
        set t [expr {$t + $d + 0.5}]
    }
    after time 20 { oe_again }
}
proc oe_again {} {
    if {[peek $::rg_label(st_round)]} { bn_log "a new game: round [peek $::rg_label(st_round)]"; keymatrixup 8 0xFF; foreach t {14 16 18} { oe_shot e $t }; return }
    if {[incr ::oe_k] & 1} { keymatrixdown 8 0x01 } else { keymatrixup 8 0xFF }
    after time 1 oe_again
}
proc oe_press {} {                                      ;# START with the round's key held, until the round (or the ending) is on its way
    if {[peek $::rg_label(st_round)] || [peek $::rg_label(st_map)] == 255} {       ;# (255: the ending, by the 0 key)
        bn_log "round [peek $::rg_label(st_round)]"
        after time 0.2 { keymatrixup 8 0xFF; keymatrixup {*}$::oe_key }
        set ::oe_k 0
        return
    }
    if {[incr ::oe_k] & 1} { keymatrixdown 8 0x01 } else { keymatrixup 8 0xFF }
    after time [expr {$::oe_k & 1 ? 0.9 : 1.1}] oe_press
}
set ::cq_shots {}
cq_run zero $cq_gt $::cq_p 12 {0 -}
foreach n $::oe_only {
    set m [expr {[string match g* $n] ? $cq_gt : $cq_st}]
    set nine [string match *9 $n]
    cq_run $n $m [expr {$nine ? $::cq_f5 : $::cq_p}] [expr {$::oe_len + ($nine ? 130 : 95)}] {0 -} {} "oe_hook {[expr {$nine ? {1 0x02} : {0 0x01}}]} $nine" \
        "set ::oe_play $nine; set ::bn_seed [expr {$::oe_seed + [string length $n] + [string match s* $n] * 4 + $nine}]"
}
bn_qnext
