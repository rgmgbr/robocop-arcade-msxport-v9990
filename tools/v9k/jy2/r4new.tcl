# tools/v9k/jy2/r4new.tcl (jy2, 2026-12-18): a new game after round 4's end against a first game: round 1 played by keys
# counted in ticks from its first one, a line a tick and frames at given ticks, so that two runs compare whatever their
# VBL phase (compare: tools/v9k/jy2/r4new.py A B; the frames: tools/v9k/bn2/shot.py --pairs A B).
# A ::bn_hook of tools/v9k/bn2/bn2.tcl. Before it: ::rn_n (the ticks, default 1900), ::rn_dt (a frame every so many ticks,
# default 50), ::rn_list (and at these ticks), ::rn_after (1: only the game that starts after FAR34's m2_rec, the game's end; its START is pressed
# ::rn_start seconds after it, the score made 0 there so that no name is asked).
# ::rn_map 2 (default 1): round 2 in round 1's place, by a D4 build's 2 key, held from START on for 20 s (a first game: by
# ::bn_keys). ::rn_raw {FIRST LAST}: the blocks' bytes at these ticks in OUT/rn_raw.txt ("n ADDR HEX" a block), for a CRC that differs.
# Writes OUT/rn_log.txt: "n x y state aim energy lives camx camy score CRC" (the CRC-32 of the enemies' blocks, the solids'
# states and his shots), OUT/fNNNN.* the frames.
if {![info exists ::rn_n]} { set ::rn_n 1900 }
if {![info exists ::rn_dt]} { set ::rn_dt 50 }
if {![info exists ::rn_list]} { set ::rn_list {} }
if {![info exists ::rn_after]} { set ::rn_after 0 }
if {![info exists ::rn_start]} { set ::rn_start 27 }
if {![info exists ::rn_raw]} { set ::rn_raw {} }
if {![info exists ::rn_map]} { set ::rn_map 1 }
set ::rn_f [open [file join $::bn_o rn_log.txt] w]
set ::rn_k 0
set ::rn_on [expr {!$::rn_after}]
proc rn_w {n {o 0}} { expr {[peek [expr {$::rg_label($n) + $o}]] + 256 * [peek [expr {$::rg_label($n) + $o + 1}]]} }
proc rn_b {n {o 0}} { peek [expr {$::rg_label($n) + $o}] }
proc rn_rec {} {
    if {$::rn_on} return
    set ::rn_on 1
    bn_log "rn: the game's end"
    for {set i 0} {$i < 4} {incr i} { poke [expr {$::rg_label(score) + $i}] 0 }
    after time $::rn_start {if {$::rn_map != 1} { keymatrixdown 0 [expr {1 << $::rn_map}] }; keymatrixdown 8 1; bn_log "rn: START"}
    after time [expr {$::rn_start + 0.3}] {keymatrixup 8 1}
    after time [expr {$::rn_start + 20}] {if {$::rn_map != 1} { keymatrixup 0 [expr {1 << $::rn_map}] }}
}
proc rn_tick {} {
    if {!$::rn_on || [rn_b st_map] != $::rn_map || [rn_b st_round] != $::rn_map || $::rn_k >= $::rn_n} return
    set n [incr ::rn_k]
    if {$n == 1} { bn_log "rn: round $::rn_map's first tick" }
    set d ""
    foreach {l c} [list sl_blk [expr {2 * $::rg_label(SL_LEN)}] fo_blk [expr {5 * $::rg_label(SL_LEN)}] H_BLK 58 shots 24] {
        set k [debug read_block memory $::rg_label($l) $c]
        append d $k
        if {$::rn_raw ne "" && $n >= [lindex $::rn_raw 0] && $n <= [lindex $::rn_raw 1]} {
            binary scan $k H* h
            set g [open [file join $::bn_o rn_raw.txt] a]
            puts $g [format "%d %04X %s" $n $::rg_label($l) $h]
            close $g
        }
    }
    puts $::rn_f [format "%d %d %d %d %d %d %d %d %d %02x%02x%02x%02x %08x" $n [rn_w rx] [rn_w ry] [rn_b r_state] [rn_b r_aim] \
        [rn_b r_energy] [rn_b lives] [rn_w cam_x] [rn_w cam_y] [rn_b score] [rn_b score 1] [rn_b score 2] [rn_b score 3] \
        [expr {[zlib crc32 $d] & 0xFFFFFFFF}]]
    rg_press [lindex {R R R RA RA D DA DA} [expr {$n % 8}]]
    if {$n % $::rn_dt == 0 || [lsearch -exact $::rn_list $n] >= 0} { bn_shot [file join $::bn_o [format f%04d $n]] bn_state }
    if {$n == $::rn_n} {
        rg_press -
        bn_log "rn: the last tick"
        close $::rn_f
        foreach l [split [after info] \n] { if {[regexp {^(after#\d+)} $l -> id]} { after cancel $id } }
        after time 0.5 bn_done
    }
}
debug set_bp $::rg_label(tk_go) {} rn_tick
bn_bp 34 m2_rec rn_rec
