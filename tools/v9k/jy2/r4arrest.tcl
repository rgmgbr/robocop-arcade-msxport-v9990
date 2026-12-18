# tools/v9k/jy2/r4arrest.tcl (jy2, 2026-12-18): an enemy alive in the street slot through the arrest of round 4: a walker's
# block of the course (the slot's 41 bytes as they were at a tick of the street) is written back there when the second
# vehicle has gone, ::ra_dx px from RoboCop. Without a place of his own the arresting man waits for that slot, and his
# keys are off: the round must go on all the same. A hook of tools/v9k/bn2/bn2.tcl, beside tools/v9k/jy2/r4pilot.tcl (its
# clear course; source this one first).
#   ::ra_type    the enemy's type (default 1, a walker; 3: the hostage's taker, with her block and h_rec 255: the pair course)
#   ::ra_dx      the enemy's place from RoboCop's (default 60)
#   ::ra_hold    1 (default): he stays where he is put, alive, as long as the arresting man has not come
#   ::ra_both    1: the sprite slot 1 gets the same enemy, 40 px further (default 0)
#   ::ra_energy  RoboCop's energy then ("" as it is; 1: the enemy's first hit kills him)
#   ::ra_wait    the seconds after it when the run ends at the latest (default 40: "ARREST STUCK" in r4_log.txt)
foreach {v d} {ra_type 1 ra_dx 60 ra_hold 1 ra_both 0 ra_energy "" ra_wait 40} { if {![info exists ::$v]} { set ::$v $d } }
set ::ra_blk ""
set ::ra_st 0
set ::ra_n 0
proc ra_tick {} {
    if {[peek $::rg_label(st_map)] != 4} return
    set a $::rg_label(sl_blk)
    set n $::rg_label(SL_LEN)
    set tp [expr {$a + $::rg_label(en_type) - $::rg_label(en_on)}]
    if {$::ra_blk eq "" && [peek $a] && [peek $tp] == $::ra_type && ![peek [expr {$a + $::rg_label(en_dead) - $::rg_label(en_on)}]]} {
        if {[incr ::ra_n] == 20} {
            set ::ra_blk [debug read_block memory $a $n]
            set ::ra_h [debug read_block memory $::rg_label(H_BLK) $n]
            r4_put "Q $::r4_n ra: the enemy's block kept (type [peek $tp], h_rec [peek $::rg_label(h_rec)])"
        }
    }
    set s [peek $::rg_label(AR_ST)]
    if {[peek $::rg_label(ED_PH)] < 2} { set s 0 }
    if {$s && !$::ra_st && $::ra_blk ne ""} {
        set rx [expr {[peek $::rg_label(rx)] + 256 * [peek [expr {$::rg_label(rx) + 1}]]}]
        for {set k 0} {$k <= $::ra_both} {incr k} {
            set b [expr {$a + $k * $n}]
            debug write_block memory $b $::ra_blk
            set x [expr {$rx + $::ra_dx + 40 * $k}]
            foreach {o v} [list en_x $x en_y [peek16 $::rg_label(ry)]] {
                set p [expr {$b + $::rg_label($o) - $::rg_label(en_on)}]
                poke $p [expr {$v & 255}]
                poke [expr {$p + 1}] [expr {$v >> 8}]
            }
        }
        if {$::ra_type == 3} { debug write_block memory $::rg_label(H_BLK) $::ra_h; poke $::rg_label(h_rec) 255 }
        set ::ra_rx $rx
        if {$::ra_energy ne ""} { set ::r4_keep 0; poke $::rg_label(r_energy) $::ra_energy }
        r4_put "Q $::r4_n ra: the enemy back beside him, the arrest's state $s t [format %.3f [machine_info time]]"
        after time $::ra_wait { if {!$::r4_end} { r4_put "Q $::r4_n ARREST STUCK state [peek $::rg_label(AR_ST)] t [format %.3f [machine_info time]]"; set ::r4_end 1; rg_press -; r4_fin } }
    }
    if {$s && $s < 4 && $::ra_hold && $::ra_blk ne "" && $::ra_st} {
        for {set k 0} {$k <= 1} {incr k} {       ;# (whichever of the two slots holds him)
            set b [expr {$a + $k * $n}]
            if {[peek $b] && [peek [expr {$tp + $k * $n}]] == $::ra_type} {
                set x [expr {$::ra_rx + $::ra_dx + 40 * $k}]
                set p [expr {$b + $::rg_label(en_x) - $::rg_label(en_on)}]
                poke $p [expr {$x & 255}]
                poke [expr {$p + 1}] [expr {$x >> 8}]
            }
        }
    }
    if {$s != $::ra_st} { r4_put "Q $::r4_n arrest state $s S0 [peek $a]/[format %02X [peek $tp]] S1 [peek [expr {$a + $n}]]/[format %02X [peek [expr {$tp + $n}]]] energy [peek $::rg_label(r_energy)] lives [peek $::rg_label(lives)] t [format %.3f [machine_info time]]" }
    set ::ra_st $s
}
debug set_bp $::rg_label(tk_go) {} ra_tick
