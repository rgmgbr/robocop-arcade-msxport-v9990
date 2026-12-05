# tools/v9k/ym4/h4io.tcl (YM4): h4.tcl's run with the OPL4's FM alone heard (every other sound device's volume 0: the
# PSG, the SCC, the MoonSound's wave part, ...) and every write to the FM's ports C4h-C7h logged from the power-on
# (DIR/TAG.io: time, port, value), for tools/v9k/ym4/io2vgm.py. Source it after h4.tcl (it replaces h4_go and h4_stop).
# (YM4's run: the mix came out identical to h4.tcl's, so the volume settings did not mute; the write log is what was used.)
proc h4_go {} {
    catch {rg_ram_random 7}
    set ::mute off
    set ::h4_play 0; set ::h4_tick 0; set ::h4_stopped 0
    foreach dev [machine_info sounddevice] {
        if {[string match -nocase "*moonsound fm*" $dev]} { h4_log "KEEP {$dev}"; continue }
        if {[catch {set ::${dev}_volume 0} e]} { h4_log "VOL error {$dev} $e" } else { h4_log "VOL 0 {$dev}" }
    }
    set ::h4_io [open $::h4_dir/$::h4_tag.io w]
    debug set_watchpoint write_io {0xC4 0xC7} {} {puts $::h4_io "[format %.6f [machine_info time]] [format %02X $::wp_last_address] [format %02X $::wp_last_value]"}
    lassign $::h4_lab ri3 v9r sq mq
    debug set_bp $ri3 {} h4_ri3
    debug set_bp $v9r {[pc_in_slot 3 0] && (([debug read ioports 0xFC] & 0x1F) == 8)} h4_round
    debug set_watchpoint write_mem $mq {} {h4_log [format "MQ %02X" $::wp_last_value]}
    after time 2.0 h4_rec
    after time 15.0 {rg_press A; h4_log START; after time 0.4 {rg_press -}}
    after time 130.0 h4_stop
}
proc h4_stop {} {
    if {$::h4_stopped} return
    set ::h4_stopped 1
    catch {record stop}; h4_log "REC stop ticks $::h4_tick"
    catch {foreach {n i} [debug breakpoint list] { debug breakpoint remove $n }}
    catch {foreach {n i} [debug watchpoint list] { debug watchpoint remove $n }}
    catch {close $::h4_io}
    foreach line [split [after info] \n] { if {[string match {*h4_*} $line] && [regexp {^(after#[0-9]+):} $line -> id]} { catch {after cancel $id} } }
    after realtime 0.5 h4_next
}
