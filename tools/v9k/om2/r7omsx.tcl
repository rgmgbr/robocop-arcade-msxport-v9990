# tools/v9k/om2/r7omsx.tcl (om2b, 2026-12-23): round 7 in openMSX, played by a course that tools/v9k/om2/r7omsx.py gen has written down in the small machine
# (tools/v9k/sim): the same keys and the same writes in the same ticks, so the two must show the same pictures. To be sourced in a headless openMSX (lane a or b).
# Before it: ::r7_rom (the ROM's prefix: its .rom and .labels), ::r7_in (gen's file), ::r7_o (the output's folder), ::r7_machine (Panasonic_FS-A1GT+gfx9000+moonsound,
# Panasonic_FS-A1ST+gfx9000); optionally ::r7_seed (the memories' noise), ::r7_after (seconds after the course's last tick), ::r7_cap (the longest run); round 8's
# course (tools/v9k/oc2b/r8omsx.py) with ::r7_map 6 and ::r7_key {1 0x01}: the port's map and the key of the round.
# Writes OUT/log.txt: "t T EVENT ...", OUT/pNNNNN.* the frame shown after tick N (tools/v9k/bn2/bnshot.tcl), OUT/aNNN.* those of the seconds after, and OUT/done at the end (paused).
set ::R7_D [file dirname [file dirname [file normalize [info script]]]]
source [file join $::R7_D .. openmsx_game.tcl]
source [file join $::R7_D bn2 bnshot.tcl]
foreach {v d} {r7_seed 41 r7_after 14 r7_cap 260 r7_map 5 r7_key {0 0x80}} { if {![info exists ::$v]} { set ::$v $d } }
source $::r7_in                                         ;# ::r7_t: a tick each: x y state camera keys {address value ...}; ::r7_s: the ticks to be shown; ::r7_w: those in which windows move
set ::r7_n 0
set ::r7_bad 0
proc r7_log {line} {
    set f [open [file join $::r7_o log.txt] a]
    puts $f [format "t %.5f %s" [machine_info time] $line]
    close $f
}
proc r7_w {a} { expr {[peek $a] + 256 * [peek [expr {$a + 1}]]} }
proc r7_l {name} { return $::rg_label($name) }
proc r7_keys {j} {                                      ;# (the small machine's stick: 1 up, 2 down, 4 left, 8 right, 16 attack, 32 jump)
    set s ""
    foreach {b k} {8 R 4 L 1 U 2 D 16 A 32 J} { if {$j & $b} { append s $k } }
    rg_press $s
}
proc r7_state {} { format "n %d tick %d npic %d shown %d" $::r7_n [peek [r7_l cr_tk]] [r7_w 0x3902] [r7_w 0x3906] }
proc r7_tick {} {
    if {[peek [r7_l st_map]] != $::r7_map} return
    incr ::r7_n
    set e [lindex $::r7_t [expr {$::r7_n - 1}]]
    if {$e eq ""} {
        if {$::r7_n == [llength $::r7_t] + 1} {
            r7_keys 0
            r7_log "course over at tick $::r7_n, ticks that differ $::r7_bad"
            for {set i 1} {$i <= $::r7_after * 2} {incr i} { after time [expr {$i * 0.5}] [list bn_shot [file join $::r7_o [format a%03d $i]] r7_state] }
            after time [expr {$::r7_after + 1}] r7_done
        }
        return
    }
    lassign $e x y st cam j pk
    set now [list [r7_w [r7_l rx]] [r7_w [r7_l ry]] [peek [r7_l r_state]] [expr {[r7_w [r7_l cam_x]] + 256}]]
    if {$now ne [list $x $y $st $cam]} {
        if {[incr ::r7_bad] <= 20} { r7_log "differs at tick $::r7_n: $now for $x $y $st $cam" }
    }
    foreach {a v} $pk { poke $a $v }
    r7_keys $j
    if {$::r7_n % 200 == 1} { r7_log "tick $::r7_n: $now" }
    if {[lsearch -exact $::r7_s $::r7_n] >= 0} { bn_shot [file join $::r7_o [format p%05d $::r7_n]] r7_state }
    if {[lsearch -exact $::r7_w $::r7_n] >= 0} {        ;# (his death's windows: they move in this one tick)
        for {set i 1} {$i <= 30} {incr i} { after time [expr {$i * 0.07}] [list bn_shot [file join $::r7_o [format w%05d_%02d $::r7_n $i]] r7_state] }
    }
}
proc r7_start {} {
    if {[peek [r7_l st_round]]} {                       ;# (the round is being set up: the key goes)
        r7_log "round [peek [r7_l st_round]] at the key"
        after time 0.2 { keymatrixup {*}$::r7_key; keymatrixup 8 0xFF }
        return
    }
    if {[incr ::r7_k] & 1} { keymatrixdown 8 0x01 } else { keymatrixup 8 0xFF }
    after time [expr {$::r7_k & 1 ? 0.9 : 1.1}] r7_start
}
proc r7_done {} {
    if {$::pause} return
    r7_log "end: [r7_state], map [peek [r7_l st_map]], round [peek [r7_l st_round]], front [peek [r7_l front_mode]], flow [peek [r7_l flow]]"
    set ::pause on
    close [open [file join $::r7_o done] w]
}
proc r7_go {} {
    rg_ram_random $::r7_seed
    set ::r7_k 0
    after time 10 { keymatrixdown {*}$::r7_key; r7_start }
    debug set_bp [r7_l tk_go] {} r7_tick
    after time $::r7_cap { r7_log "the longest run"; r7_done }
}
foreach {n i} [debug breakpoint list] { debug breakpoint remove $n }
foreach {n i} [debug watchpoint list] { debug watchpoint remove $n }
file mkdir $::r7_o
foreach f [glob -nocomplain -directory $::r7_o *] { file delete $f }
rg_labels $::r7_rom.labels
rg_fresh $::r7_machine $::r7_rom.rom r7_go
