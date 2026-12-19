# tools/v9k/jystand/stand12.tcl (jystand, 2026-12-18): rounds 1 and 2, his deaths at several places, with every V9990 frame of each
# window (tools/v9k/jy4/burst.tcl), for tools/v9k/jystand/stand12.py: two builds get the same keys and die in the same ticks.
# A ::bn_hook of tools/v9k/bn2/bn2.tcl. Before it: ::rs_map 1 or 2 (round 2: a D4 build's 2 key in ::bn_keys). The pilot is
# tools/v9k/jy5/r12same.tcl's shooting walk, then the boss's fight; his energy is kept but for the kills here.
# ::st_kills: {NAME COND ?KEYS WHEN?} in order; COND and WHEN see n (the round's tick), x, y, st (his state), dir, aim, boss (ED_PH) and
# since (the ticks since the last new life). Where COND holds his energy is 0 in that tick, as if a hit had taken the rest; before that
# KEYS are held in place of the pilot's while WHEN holds.
# Writes OUT/NAME.jyb, from the 11th tick of his state 6 to 8 frames after the opening's end, with the RAM of each frame, and in
# OUT/bn_log.txt "stand NAME EVENT tick N ...".
set ::ST_D [file dirname [file dirname [file normalize [info script]]]]
source $::ST_D/jy4/burst.tcl
source $::ST_D/jy5/r12same.tcl
set ::jb_ram 1
if {![info exists ::st_kills]} {
    set ::st_kills [expr {$::rs_map == 1 ? {
        {nogun {$n == 8}} {walk {$since > 60 && $st == 0 && $dir != 4}} {crouch {$since > 60 && $st == 0 && $dir == 4}}
        {again {$since >= 1}} {jump {$since > 99 && $st == 1 && $y < 460} RJ {$since > 90}} {left {$since > 60 && $st == 0 && $aim >= 4} L {$since > 50}}
        {boss {$boss != 0 && $since > 90}}
    } : {
        {first {$n == 8}} {upper {$since > 150 && $st == 0 && $dir != 4}} {again {$since >= 1}} {fall {$st == 1 && $y > 560}}
        {lower {$since > 90 && $st == 0 && $y > 735}} {crouch {$since > 90 && $st == 0 && $dir == 4}} {van {$boss != 0 && $since > 200 && $st == 0}}
        {vanjump {$boss != 0 && $since > 60 && $st == 1}}
    }}]
}
set ::st_ph 0
set ::st_nm ""
set ::st_k 0
set ::st_born 0
proc st_log {what} {
    bn_log "stand $::st_nm $what tick $::rs_k x [rs_w rx] y [rs_w ry] npic [peek16 0x3902] body [format %02x [rs_b r_body]] left [rs_b r_left]"
}
proc st_tick {} {
    if {$::rs_k < 1} return
    set st [rs_b r_state]
    if {$::st_ph == 0 && [llength $::st_kills]} {
        lassign [lindex $::st_kills 0] name cond keys when
        foreach {v e} {x {[rs_w rx]} y {[rs_w ry]} dir {[rs_b r_dir]} aim {[rs_b r_aim]} boss {[rs_b ED_PH]}} { set $v [expr $e] }
        set n $::rs_k
        set since [expr {$n - $::st_born}]
        if {![expr $cond]} { if {$keys ne "" && [expr $when]} { rg_press $keys }; return }
        set ::st_nm $name
        st_log kill
        poke $::rg_label(r_energy) 0
        poke $::rg_label(lives) 3
        set ::st_ph 1
    } elseif {$::st_ph == 1 && $st == 6} {
        set ::st_ph 2
        set ::st_k $::rs_k
        st_log dying
    } elseif {$::st_ph == 2} {
        if {$::rs_k - $::st_k == 10} { jb_now $::st_nm 600 }
        if {$st != 6} { set ::st_ph 0; set ::st_born $::rs_k; set ::st_kills [lrange $::st_kills 1 end]; st_log born }
    }
    if {$::st_ph == 0 && ![llength $::st_kills] && $::rs_k - $::st_born > 60} { rs_end "all killed" }
}
debug set_bp $::rg_label(tk_go) {} st_tick
# the opening's end (msx/game.asm mn_lq: map 1's and map 2's come back there): 8 frames more
debug set_bp $::rg_label(mn_lq) {} { st_log open_end; if {$::jb_on} { set ::jb_n [expr {$::jb_i + 9}] } }
