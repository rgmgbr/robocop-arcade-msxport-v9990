# tools/v9k/ym3/h3.tcl (YM3 item 3, 2026-12-05): openMSX's per-channel recordings (record_channels all) of a test ROM
# from a fresh power-on with random main RAM (rg_ram_random 7) on FS-A1GT + gfx9000 + moonsound: START at 15 s, the
# story, then the street with the walk's keys (tools/v9k/tm3b/tb_go.tcl tb_ri3's: right, right + fire in alternate
# 6-tick phases, a jump in every 25th phase), recorded from 12 s to 62 s after the round's start (v9_round).
# Each sound device's channels recorded through their _chN_record settings (h3_chans). Variants: base; ms = the MoonSound's wave RAM random at power-on (from /dev/urandom, before okiload runs); scc = the
# SCC's wave RAM (its debuggable's bytes 00h-7Fh) random at power-on. DIR/h3.log: R (the round), SQ (an effect
# queued), MQ (a music request), FILL (a debuggable filled), REC (the recorder).
# Usage: set ::h3_rom ROM; set ::h3_dir DIR; set ::h3_q {{TAG VARIANT} ...}; set ::h3_lab {ri3 v9_round sfx_qb mus_q}
#        (their addresses); source tools/openmsx_game.tcl and this file; h3_start
proc h3_log {s} { set f [open $::h3_dir/h3.log a]; puts $f "[format %.4f [machine_info time]] $::h3_tag $s"; close $f }
proc h3_start {} { file mkdir $::h3_dir; h3_next }
proc h3_next {} {
    if {![llength $::h3_q]} { set f [open $::h3_dir/ALLDONE w]; puts $f done; close $f; set ::pause on; return }
    set ::h3_q [lassign $::h3_q e]
    lassign $e ::h3_tag ::h3_var
    set ::h3_pre $::h3_dir/$::h3_tag
    rg_fresh Panasonic_FS-A1GT+gfx9000+moonsound $::h3_rom h3_go
}
# fill the debuggables whose names match one of PATS (case ignored), from byte LO, N bytes (0: to the end)
proc h3_fill {pats lo n} {
    foreach d [debug list] {
        set hit 0; foreach p $pats { if {[string match -nocase $p $d]} { set hit 1 } }
        if {!$hit} continue
        set sz [debug size $d]
        set m [expr {$n > 0 ? min($n, $sz - $lo) : $sz - $lo}]
        set f [open /dev/urandom rb]; fconfigure $f -translation binary; set b [read $f $m]; close $f
        debug write_block $d $lo $b
        h3_log "FILL {$d} size $sz from $lo bytes $m"
    }
}
proc h3_go {} {
    catch {rg_ram_random 7}
    set ::mute off
    set ::h3_play 0; set ::h3_tick 0; set ::h3_stopped 0
    set dl {}; foreach d [lsort [debug list]] { if {[regexp -nocase {moon|ymf|opl|scc|wave|pcm} $d]} { lappend dl "$d=[debug size $d]" } }
    h3_log "SOUND DEBUGGABLES $dl"
    switch $::h3_var {
        ms  { h3_fill {*moon*ram* *ymf278*ram* *opl4*ram*} 0 0 }
        scc { h3_fill {*scc*} 0 128 }
    }
    lassign $::h3_lab ri3 v9r sq mq
    debug set_bp $ri3 {} h3_ri3
    debug set_bp $v9r {[pc_in_slot 3 0] && (([debug read ioports 0xFC] & 0x1F) == 8)} h3_round
    debug set_watchpoint write_mem [list $sq [expr {$sq + 7}]] {} {h3_log [format "SQ %02X" $::wp_last_value]}
    debug set_watchpoint write_mem $mq {} {h3_log [format "MQ %02X" $::wp_last_value]}
    after time 12.0 h3_rec
    after time 15.0 {rg_press A; h3_log START; after time 0.4 {rg_press -}}
    after time 130.0 h3_stop
}
# (YM3) every sound device's channels recorded through their own _chN_record settings, the files named by the
# device's last path element: record_channels named them by the device's name, which is the ROM's whole path for
# the cartridge's SCC, and the first runs stopped at its start (12 s) with no file of the MoonSound or the SCC
proc h3_chans {cmd} {
    set n 0
    foreach dev [machine_info sounddevice] {
        set short [string map {" " _ "/" _} [file tail $dev]]
        for {set i 1} {$i <= 48} {incr i} {
            set s "${dev}_ch${i}_record"
            if {[catch {set ::$s} v]} break
            if {$cmd eq "start"} { set ::$s "$::h3_pre-$short-ch$i.wav" } else { set ::$s "" }
            incr n
        }
    }
    return $n
}
proc h3_rec {} { if {[catch {h3_chans start} n]} { h3_log "REC error $n" } else { h3_log "REC start $n channels" } }
proc h3_recstop {} { catch {h3_chans stop} }
proc h3_round {} { if {$::h3_play == 0} { h3_log R; after time 62.0 h3_stop }; incr ::h3_play }
proc h3_ri3 {} {
    if {$::h3_play == 0 || [peek 0xCE05] == 2} return
    incr ::h3_tick
    set ph [expr {$::h3_tick / 6}]
    set c [expr {($ph & 1) ? 24 : 8}]
    if {$ph % 25 == 24} { set c [expr {$c | 32}] }
    reg c $c
}
proc h3_stop {} {
    if {$::h3_stopped} return
    set ::h3_stopped 1
    h3_recstop; h3_log "REC stop ticks $::h3_tick"
    catch {foreach {n i} [debug breakpoint list] { debug breakpoint remove $n }}
    catch {foreach {n i} [debug watchpoint list] { debug watchpoint remove $n }}
    foreach line [split [after info] \n] { if {[string match {*h3_*} $line] && [regexp {^(after#[0-9]+):} $line -> id]} { catch {after cancel $id} } }
    after realtime 0.5 h3_next
}
