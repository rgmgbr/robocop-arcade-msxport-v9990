# tools/v9k/jy5/r12same.tcl (jy5, 2026-12-18): rounds 1 and 2 whole, a line a tick, so that a build can be compared with test
# ROM 54 on every tick (tools/v9k/jy5/r12same.py A B). jy5's crowd slots had changed round 2 from its tick 254 on: not by a rule but
# by the time they took, since map 2's gate (msx/v9k/v9gate.asm) decides once a picture what comes.
# A ::bn_hook of tools/v9k/bn2/bn2.tcl. Before it: ::rs_map 1 or 2 (a first game's START by ::bn_keys; round 2 with a D4 build's 2 key),
# ::rs_mode play (the shooting walk of tools/v9k/m2c/m2c_pilot.tcl, then the boss fought to the round's clear) or quiet (no shot: a
# punch only when something is at his fist; 150 ticks more at the boss point), ::rs_n the ticks at most (9000). His energy is kept.
# Keys depend on the tick's number and on the game's state alone: equal builds get equal keys.
# Writes OUT/rs_log.txt, at each tick's start (tk_go): "n T keys x y state aim energy lives camx camy score CRCs": T the machine's time
# in seconds; the CRC-32s: every enemy slot's bytes (the two of the street, the field's five, the hostage's, the crowd's), his
# shots, the spawner's queues, the RAM C000h-C2FFh with C700h-CE4Fh, D000h-D67Fh, E000h-E9FFh (its VBL counters in), F200h-F37Fh.
# Ends as the round does (msx/v9k/v9flow.asm fl_go: the clear, the game over), with "END why", then 0.5 s.
foreach {v d} {rs_map 1 rs_mode play rs_n 9000 rs_dumps {}} { if {![info exists ::$v]} { set ::$v $d } }
if {[info exists ::rs_f]} { catch {close $::rs_f} }
set ::rs_f [open [file join $::bn_o rs_log.txt] w]
set ::rs_k 0
set ::rs_emax 0
set ::rs_bt 0
array unset ::rs_p
array set ::rs_p {phase upper stuck 0 lastx -1 boss -1 back 0 forth 0 jump -1 punching 0}
proc rs_crc {args} {
    set d ""
    foreach {a n} $args { append d [debug read_block memory $a $n] }
    format %08x [expr {[zlib crc32 $d] & 0xFFFFFFFF}]
}
proc rs_w {n {o 0}} { peek16 [expr {$::rg_label($n) + $o}] }
proc rs_b {n {o 0}} { peek [expr {$::rg_label($n) + $o}] }
set ::rs_vn 0xD140                          ;# (msx/far8.asm VN, map 2's van: +0 its phase, +17 its energy)
proc rs_shoot {t right} {
    if {([rs_b r_aim] < 4) != $right} { return [expr {$right ? "R" : "L"}] }
    return [expr {($t % 4 < 2) ? "A" : "-"}]
}
# the nearest live enemy of the street (map 2's passengers), -1 none
proc rs_near {x} {
    set best -1
    set ex -1
    set l [list $::rg_label(sl_blk)]
    for {set i 0} {$i < 9} {incr i} { lappend l [expr {0xC760 + 41 * $i}] }
    foreach b $l {
        if {[peek $b] == 0 || [peek [expr {$b + 0x14}]] != 0 || [peek [expr {$b + 1}]] == 0x0E || [peek16 [expr {$b + 4}]] < 700} continue
        set d [expr {abs([peek16 [expr {$b + 2}]] - $x)}]
        if {$best < 0 || $d < $best} { set best $d; set ex [peek16 [expr {$b + 2}]] }
    }
    return $ex
}
# round 1's street at its end and ED-209: left, up, up right, right and up left by turns, 40 ticks each (who is up high and ED-209's
# head are over his straight shots)
proc rs_fight1 {t x st} {
    return [lindex {L U RU R LU} [expr {($t / 40) % 5}]][lindex {"" "" "" A A "" "" ""} [expr {$t % 8}]]
}
proc rs_fight2 {t x st} {                   ;# the van: back to x 1336, jump shots while it drives; then its men
    upvar #0 ::rs_p p
    set von [peek $::rs_vn]
    set vhp [peek [expr {$::rs_vn + 17}]]
    set target [expr {$von == 3 ? [rs_near $x] : -1}]
    set atvan [expr {$von == 1 && $vhp > 0 && $target < 0}]
    if {$st == 1 && $atvan && $p(jump) >= 0} {
        set n [expr {$t - $p(jump)}]
        return [expr {($n == 4 || $n == 12) ? "A" : "-"}]
    }
    if {$st != 0} { return - }
    if {$target >= 0} { return [rs_shoot $t [expr {$target >= $x}]] }
    if {$x > 1346} { set p(back) 1 } elseif {$x <= 1332} { set p(back) 0 }
    if {$x < 1320} { set p(forth) 1 } elseif {$x >= 1330} { set p(forth) 0 }
    if {$p(back)} { return L }
    if {$p(forth)} { return R }
    if {[rs_b r_aim] >= 4} { return R }
    if {$atvan} {
        if {[rs_b joy] & 0x20} { return - }
        set p(jump) $t
        return J
    }
    return -
}
proc rs_pilot {t} {
    upvar #0 ::rs_p p
    set x [rs_w rx]
    set y [rs_w ry]
    set st [rs_b r_state]
    if {$x == $p(lastx)} { incr p(stuck) } else { set p(stuck) 0 }
    set p(lastx) $x
    if {$::rs_map == 2} {                   ;# the upper floor, its ledge, the lower floor
        if {$p(phase) eq "upper" && $y >= 540 && $st == 0 && $p(stuck) >= 12} {
            set p(phase) ledge
        } elseif {$p(phase) eq "ledge" && $y >= 735 && $st == 0} { set p(phase) lower }
    } else { set p(phase) lower }
    if {$p(phase) eq "lower" && [rs_b ED_PH] != 0} {
        set p(phase) boss
        set p(boss) $t
    } elseif {$p(boss) >= 0} { set p(phase) boss }
    if {$p(phase) eq "boss"} {
        if {$::rs_mode eq "play"} { return [rs_fight$::rs_map $t $x $st] }
        if {$t - $p(boss) >= 150} { return END }
        return -
    }
    if {$::rs_map == 1 && $::rs_mode eq "play" && [rs_w cam_x] >= 1270} { return [rs_fight1 $t $x $st] }
    set go [expr {$p(phase) eq "ledge" ? "L" : "R"}]
    if {$::rs_mode eq "quiet"} {
        if {$p(stuck) < 6 && !$p(punching)} { return $go }
        set p(punching) [expr {$t % 12 != 11}]
        set c [expr {[rs_b close_any] != 0}]
        return [switch [expr {$t % 12}] {2 {expr {$c ? "${go}A" : $go}} 7 {expr {$c ? "DA" : "D"}} 5 - 6 - 8 - 9 {expr {"D"}} default {expr {$go}}}]
    }
    return [lindex [list $go $go $go ${go}A ${go}A D DA DA] [expr {$t % 8}]]
}
proc rs_tick {} { if {[catch rs_tick1 e]} { bn_log "rs: ERROR $e"; rs_end "error" } }
proc rs_tick1 {} {
    if {$::rs_k < 0 || [rs_b st_map] != $::rs_map || [rs_b st_round] != $::rs_map} return
    set t [machine_info time]
    set n [incr ::rs_k]
    if {$n == 1} { bn_log "rs: round $::rs_map's first tick" }
    set fl [rs_b flow]
    if {$fl != 0 || $n > $::rs_n} { rs_end [expr {$fl == 1 ? "clear" : $fl ? "flow $fl" : "ticks"}]; return }
    set e [rs_b r_energy]
    set k [rs_pilot $n]
    if {$k eq "END"} { rs_end "boss point"; return }
    set L 41
    puts $::rs_f [format "%d %.7f %s %d %d %d %d %d %d %d %d %08x %s %s %s %s %s %s %s" $n $t $k [rs_w rx] [rs_w ry] [rs_b r_state] \
        [rs_b r_aim] $e [rs_b lives] [rs_w cam_x] [rs_w cam_y] \
        [expr {([rs_b score] << 24) | ([rs_b score 1] << 16) | ([rs_b score 2] << 8) | [rs_b score 3]}] \
        [rs_crc $::rg_label(sl_blk) [expr {2 * $L}] $::rg_label(fo_blk) [expr {5 * $L}] $::rg_label(H_BLK) 58 0xC760 [expr {9 * $L}] 4 246] \
        [rs_crc $::rg_label(shots) 24] [rs_crc $::rg_label(sp_idx) 60 $::rg_label(sp_ap) 7] [rs_crc 0xC000 0x300 0xC700 0x750] \
        [rs_crc 0xD000 0x680] [rs_crc 0xE000 0xA00] [rs_crc 0xF200 0x180]]
    if {$e > $::rs_emax} { set ::rs_emax $e } elseif {$e < $::rs_emax && $e > 0} { poke $::rg_label(r_energy) $::rs_emax }
    rg_press $k
    if {[lsearch -exact $::rs_dumps $n] >= 0} {
        set g [open [file join $::bn_o ram$n.bin] wb]
        puts -nonewline $g [debug read_block memory 0 0x10000]
        close $g
    }
}
proc rs_end {why} {
    if {$::rs_k < 1} return
    puts $::rs_f "END $why"
    close $::rs_f
    bn_log "rs: $why at tick $::rs_k"
    set ::rs_k -1
    rg_press -
    foreach l [split [after info] \n] { if {[regexp {^(after#\d+)} $l -> id]} { after cancel $id } }
    after time 0.5 bn_done
}
debug set_bp $::rg_label(tk_go) {} rs_tick
bn_bp 34 fl_go {rs_end "fl_go, flow [rs_b flow]"}
