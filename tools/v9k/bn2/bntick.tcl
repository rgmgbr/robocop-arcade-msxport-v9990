# tools/v9k/bn2/bntick.tcl (bn2, 2026-12-18): map 1's play by tick, as tools/v9k/m2a/m2a_tl.tcl's tle (its keys by the
# tick's number, the cadence forced to 2, RoboCop's energy kept), for the first play that starts after ::bt_from seconds: a
# new game after the bonus round against a first game from power-on, compared by tools/v9k/m2a/m2a_tlc.py A B LABELS
# LABELS --pictures. Sourced by tools/v9k/bn2/bn2.tcl's ::bn_hook, with ::bt_from, ::bt_to (the last tick), ::bt_st (seconds: START;
# 0: none) and ::bt_sn (frames as shown from START on, one each 0.5 s: bnshot.tcl, OUT/oNNN.*).
# OUT/tl.txt: "T", "U" and "C" lines as m2a_tl.tcl's; OUT/p1tNNNNN.*: the picture of every 50th tick (rg_dump9).
proc bt_hex {a n} { binary scan [debug read_block memory $a $n] H* h; return $h }
proc bt_w16 {a} { expr {[peek $a] | ([peek [expr {$a + 1}]] << 8)} }
proc bt_seg8 {} { expr {([debug read ioports 0xFC] & 0x1F) == 8} }
proc bt_put {l} { puts $::bt_fh $l }
set ::bt_play 0
set ::bt_tick 0
set ::bt_emax 0
set ::bt_pq [dict create]
set ::bt_done [dict create]
set ::bt_fh [open [file join $::bn_o tl.txt] w]
set h [open $::bn_n.far31.labels r]
foreach line [split [read $h] "\n"] {
    if {[regexp {^(v9_pic|v9_round):\s+equ\s+\$([0-9a-fA-F]+)} $line -> n x]} { set ::bt_at($n) [expr {"0x$x"}] }
}
close $h
proc bt_round {} {
    if {$::bt_play || [machine_info time] < $::bt_from} return
    bn_log "bt: the texts' first character at $::bt_c0, the last at $::bt_c1 ($::bt_cn of them)"
    set ::bt_play 1
    bt_put [format "R %.4f 1" [machine_info time]]
    bn_log "bt: the play"
}
proc bt_ri3 {} {
    if {$::bt_play == 0 || [peek 0xCE05] == 2} return
    incr ::bt_tick
    if {$::bt_tick > $::bt_to} return
    set ph [expr {$::bt_tick / 6}]
    set c [expr {($ph & 1) ? 24 : 8}]
    if {$ph % 25 == 24} { set c [expr {$c | 32}] }
    set e [peek $::rg_label(r_energy)]
    if {$e > $::bt_emax} { set ::bt_emax $e } elseif {$e < $::bt_emax} { poke $::rg_label(r_energy) $::bt_emax }
    if {[bt_w16 $::rg_label(cam_x)] + 256 >= 1536 && [peek $::rg_label(ED_PH)] == 0} {
        set c [expr {(($ph / 10) & 1) ? 8 : 4}]
        if {$ph & 1} { set c [expr {$c | 16}] }
    }
    reg c $c
    bt_put [format "T %.4f 1 %d %s %s %s %s" [machine_info time] $::bt_tick [bt_hex 0xE020 32] [bt_hex 0xD620 96] [bt_hex 0xE9F8 8] [bt_hex 0xE040 960]]
}
proc bt_pic {} { if {$::bt_play} { dict set ::bt_pq [expr {[bt_w16 0x3902] + 1}] $::bt_tick } }
proc bt_up {} {
    set n [bt_w16 0x3902]
    if {![dict exists $::bt_pq $n]} return
    set t [dict get $::bt_pq $n]
    set ::bt_pq [dict filter $::bt_pq script {k v} { expr {$k > $n} }]
    bt_put [format "U %.4f 1 %d %d" [machine_info time] $t $n]
    if {$t < 50 || $t > $::bt_to || $t % 50 || [dict exists $::bt_done $t]} return
    dict set ::bt_done $t 1
    rg_dump9 [file join $::bn_o [format p1t%05d $t]] - $t
}
proc bt_cad {} {
    if {$::bt_play == 0 || $::bt_tick > $::bt_to || [peek $::rg_label(cad_set)] != 0x47} return
    bt_put [format "C %.4f 1 %d %d" [machine_info time] $::bt_tick [reg a]]
    reg a 2
}
# (the map's texts, msx/rtext.asm in FAR7: the round's intro before the play)
set ::bt_c0 0
set ::bt_c1 0
set ::bt_cn 0
proc bt_char {} {
    if {$::bt_play || [machine_info time] < $::bt_from} return
    set ::bt_c1 [machine_info time]
    if {$::bt_cn == 0} { set ::bt_c0 $::bt_c1 }
    incr ::bt_cn
}
bn_labels 7
bn_bp 7 rt_cell bt_char
debug set_bp $::bt_at(v9_round) {[pc_in_slot 3 0] && [bt_seg8]} bt_round
debug set_bp $::rg_label(ri3) {} bt_ri3
debug set_bp $::bt_at(v9_pic) {[pc_in_slot 3 0] && [bt_seg8]} bt_pic
debug set_bp [expr {$::bt_at(v9_pic) - 1}] {[pc_in_slot 3 0] && [bt_seg8]} bt_up
debug set_bp $::rg_label(cad_set) {} bt_cad
if {$::bt_st > 0} {
    for {set i 0} {$i < $::bt_sn} {incr i} {
        after time [expr {$::bt_st + 0.5 * $i}] [list bn_shot [file join $::bn_o [format o%03d $i]] bn_state]
    }
}
after time [expr {$::bn_end - 0.02}] {close $::bt_fh; set ::bt_play 0}
