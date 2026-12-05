# tools/v9k/ym4/h4.tcl (YM4, 2026-12-05): openMSX's whole mix recorded (record start -audioonly -mono, not the
# per-channel files of tools/v9k/ym3/h3.tcl) of a test ROM from a fresh power-on with random main RAM (rg_ram_random 7)
# on FS-A1GT + gfx9000 + moonsound: from 2 s (the front), START at 15 s, the story, then the street with the walk's keys
# (h3.tcl's: right, right + fire in alternate 6-tick phases, a jump in every 25th phase), to 62 s after the round's
# start (v9_round), past the ED-209's entry. DIR/h4.log: R (the round), MQ (a music request), REC (the recorder).
# Usage: set ::h4_rom ROM; set ::h4_dir DIR; set ::h4_q {{TAG MACHINE} ...}; set ::h4_lab {ri3 v9_round sfx_qb mus_q}
#        (their addresses); source tools/openmsx_game.tcl and this file; h4_start
proc h4_log {s} { set f [open $::h4_dir/h4.log a]; puts $f "[format %.4f [machine_info time]] $::h4_tag $s"; close $f }
proc h4_start {} { file mkdir $::h4_dir; h4_next }
proc h4_next {} {
    if {![llength $::h4_q]} { set f [open $::h4_dir/ALLDONE w]; puts $f done; close $f; set ::pause on; return }
    set ::h4_q [lassign $::h4_q e]
    lassign $e ::h4_tag ::h4_mach
    rg_fresh $::h4_mach $::h4_rom h4_go
}
proc h4_go {} {
    catch {rg_ram_random 7}
    set ::mute off
    set ::h4_play 0; set ::h4_tick 0; set ::h4_stopped 0
    lassign $::h4_lab ri3 v9r sq mq
    debug set_bp $ri3 {} h4_ri3
    debug set_bp $v9r {[pc_in_slot 3 0] && (([debug read ioports 0xFC] & 0x1F) == 8)} h4_round
    debug set_watchpoint write_mem $mq {} {h4_log [format "MQ %02X" $::wp_last_value]}
    after time 2.0 h4_rec
    after time 15.0 {rg_press A; h4_log START; after time 0.4 {rg_press -}}
    after time 130.0 h4_stop
}
proc h4_rec {} {
    set f $::h4_dir/$::h4_tag.wav
    if {[catch {record start -audioonly -mono $f} e]} { h4_log "REC error $e" } else { h4_log "REC start $f" }
}
proc h4_round {} { if {$::h4_play == 0} { h4_log R; after time 62.0 h4_stop }; incr ::h4_play }
proc h4_ri3 {} {
    if {$::h4_play == 0 || [peek 0xCE05] == 2} return
    incr ::h4_tick
    set ph [expr {$::h4_tick / 6}]
    set c [expr {($ph & 1) ? 24 : 8}]
    if {$ph % 25 == 24} { set c [expr {$c | 32}] }
    reg c $c
}
proc h4_stop {} {
    if {$::h4_stopped} return
    set ::h4_stopped 1
    catch {record stop}; h4_log "REC stop ticks $::h4_tick"
    catch {foreach {n i} [debug breakpoint list] { debug breakpoint remove $n }}
    catch {foreach {n i} [debug watchpoint list] { debug watchpoint remove $n }}
    foreach line [split [after info] \n] { if {[string match {*h4_*} $line] && [regexp {^(after#[0-9]+):} $line -> id]} { catch {after cancel $id} } }
    after realtime 0.5 h4_next
}
