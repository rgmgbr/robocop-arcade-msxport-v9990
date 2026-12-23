# tools/v9k/oc5/fightomsx.tcl (oc5, 2026-12-23): round 8 up to and through its last fight in openMSX, played by a course that tools/v9k/oc5/fightomsx.py gen has written down in the small machine
# (tools/v9k/sim): the same keys and the same writes in the same ticks (tools/v9k/om2/r7omsx.tcl's way), and the V9990's frames of the fight in a row (tools/v9k/jy4/burst.tcl).
# To be sourced in a headless openMSX. Before it: ::fo_rom (the ROM's prefix: its .rom and .labels), ::fo_in (gen's file), ::fo_o (the output's folder), ::fo_machine
# (Panasonic_FS-A1GT+gfx9000+moonsound, Panasonic_FS-A1ST+gfx9000); optionally ::fo_seed (the memories' noise), ::fo_cap (the longest run, seconds).
# Writes OUT/log.txt ("t T EVENT ..."), OUT/ticks.txt (a tick: its number, the time, the sums that the course asks for), OUT/bN.jyb (a stretch of ::fo_b) and OUT/done at the end (paused).
set ::FO_D [file dirname [file dirname [file normalize [info script]]]]
source [file join $::FO_D .. openmsx_game.tcl]
foreach {v d} {fo_seed 41 fo_cap 330} { if {![info exists ::$v]} { set ::$v $d } }
set ::bn_o $::fo_o
set ::jb_in 0.0000085                                   ;# (a line's colours as they stand when its blank is over)
source [file join $::FO_D jy4 burst.tcl]
source $::fo_in                                         ;# ::fo_t: a tick each: x y state camera-x camera-y keys {address value ...}; ::fo_b: the ticks at which a stretch begins, its frames
set ::fo_n 0
set ::fo_bad 0
proc fo_log {line} {
    set f [open [file join $::fo_o log.txt] a]
    puts $f [format "t %.5f %s" [machine_info time] $line]
    close $f
}
proc fo_l {name} { return $::rg_label($name) }
proc fo_w {a} { expr {[peek $a] + 256 * [peek [expr {$a + 1}]]} }
proc fo_keys {j} {                                      ;# (the small machine's stick: 1 up, 2 down, 4 left, 8 right, 16 attack, 32 jump)
    set s ""
    foreach {b k} {8 R 4 L 1 U 2 D 16 A 32 J} { if {$j & $b} { append s $k } }
    rg_press $s
}
proc fo_tick {} {
    if {[peek [fo_l st_map]] != 6} return
    incr ::fo_n
    puts $::fo_f [format "%d %.6f" $::fo_n [machine_info time]]
    set e [lindex $::fo_t [expr {$::fo_n - 1}]]
    if {$e eq ""} {
        if {$::fo_n == [llength $::fo_t] + 1} {
            fo_keys 0
            fo_log "course over at tick $::fo_n, ticks that differ $::fo_bad"
            after time 6 fo_done
        }
        return
    }
    lassign $e x y st cam cy j pk
    set now [list [fo_w [fo_l rx]] [fo_w [fo_l ry]] [peek [fo_l r_state]] [fo_w [fo_l cam_x]] [fo_w [fo_l cam_y]]]
    if {$now ne [list $x $y $st $cam $cy]} {
        if {[incr ::fo_bad] <= 20} { fo_log "differs at tick $::fo_n: $now for $x $y $st $cam $cy" }
    }
    foreach {a v} $pk { poke $a $v }
    fo_keys $j
    if {$::fo_n % 200 == 1} { fo_log "tick $::fo_n: $now" }
    foreach {n frames} $::fo_b { if {$::fo_n == $n} { jb_now b$n $frames; fo_log "frames from tick $n on" } }
}
proc fo_start {} {
    if {[peek [fo_l st_round]]} {                       ;# (the round is being set up: the key goes)
        fo_log "round [peek [fo_l st_round]] at the key"
        after time 0.2 { keymatrixup 1 0x01; keymatrixup 8 0xFF }
        return
    }
    if {[incr ::fo_k] & 1} { keymatrixdown 8 0x01 } else { keymatrixup 8 0xFF }
    after time [expr {$::fo_k & 1 ? 0.9 : 1.1}] fo_start
}
proc fo_done {} {
    if {$::pause} return
    if {$::jb_on} { after time 0.5 fo_done; return }
    fo_log "end: tick $::fo_n, map [peek [fo_l st_map]], round [peek [fo_l st_round]], front [peek [fo_l front_mode]], flow [peek [fo_l flow]]"
    set ::pause on
    close $::fo_f
    close [open [file join $::fo_o done] w]
}
proc fo_go {} {
    rg_ram_random $::fo_seed
    set ::fo_k 0
    after time 10 { keymatrixdown 1 0x01; fo_start }
    debug set_bp [fo_l tk_go] {} fo_tick
    after time $::fo_cap { fo_log "the longest run"; fo_done }
}
foreach {n i} [debug breakpoint list] { debug breakpoint remove $n }
foreach {n i} [debug watchpoint list] { debug watchpoint remove $n }
file mkdir $::fo_o
foreach f [glob -nocomplain -directory $::fo_o *] { file delete $f }
set ::fo_f [open [file join $::fo_o ticks.txt] w]
rg_labels $::fo_rom.labels
rg_fresh $::fo_machine $::fo_rom.rom fo_go
