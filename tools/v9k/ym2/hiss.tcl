# YM2 item 4 (2026-12-05): openMSX's per-channel recording (record_channels) of the street's first 40 s, from a fresh
# power-on with random main RAM (rg_ram_random), START at 30 s, the channels recorded from 42 to 86 s; a queue of
# {machine prefix} run one after the other. Usage: set ::yh_rom ROM; set ::yh_dir DIR; set ::yh_q {{M P} ...}; yh_next
source /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/v9k/m1c/tools/openmsx_game.tcl
proc yh_log {s} { set f [open $::yh_dir/hiss.log a]; puts $f "[format %.3f [machine_info time]] $s"; close $f }
proc yh_next {} {
    if {![llength $::yh_q]} { set f [open $::yh_dir/ALLDONE w]; puts $f done; close $f; set ::pause on; return }
    set ::yh_q [lassign $::yh_q e]
    lassign $e m pre
    set ::yh_pre $::yh_dir/$pre
    rg_fresh $m $::yh_rom yh_go
}
proc yh_go {} {
    catch {rg_ram_random 7}
    set ::mute off
    after time 30.0 {rg_press A; after time 0.4 {rg_press -}}
    after time 42.0 {
        if {[catch {record_channels all -prefix $::yh_pre} e]} { yh_log "record_channels: $e" } else { yh_log "start $e" }
    }
    after time 86.0 {catch {record_channels stop} e; yh_log "stop $e"; after realtime 0.5 yh_next}
}
