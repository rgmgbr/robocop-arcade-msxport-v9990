# FX1: a test ROM from a power-on (::fx_machine, seed ::fx_seed), its sound into ::fx_dir/snd.wav; every write of
# the effect slot's volume (pcm_s+PS_VOL 10) and command (pcm_s+PS_CMD 16), every OPL4 wave TL write (port 7Eh's
# register 50h-67h, its value at 7Fh) and every tune asked for (mus_q) logged with the machine's time. No key for
# 60 s, START at 60 s, RoboCop's death at 90 s, paused at 121 s ("DONE" in run.log). Set ::fx_rom, ::fx_dir,
# ::fx_seed, ::fx_tools (the clone's tools dir) and ::fx_machine first.
source [file join $::fx_tools openmsx_game.tcl]
file mkdir $::fx_dir
proc fx_log {s} { set f [open $::fx_dir/run.log a]; puts $f $s; close $f }
set ::fx_wreg -1
proc fx_go {} {
    rg_ram_random $::fx_seed
    soundlog start $::fx_dir/snd.wav
    fx_log [format "SND %.4f" [machine_info time]]
    set ps $::rg_label(pcm_s)
    debug set_watchpoint write_mem [expr {$ps + 10}] {} {fx_log [format "VOL %.4f %d" [machine_info time] $::wp_last_value]}
    debug set_watchpoint write_mem [expr {$ps + 16}] {} {fx_log [format "CMD %.4f %02X" [machine_info time] $::wp_last_value]}
    debug set_watchpoint write_mem $::rg_label(mus_q) {} {if {$::wp_last_value} {fx_log [format "MQ %.4f %02X" [machine_info time] $::wp_last_value]}}
    debug set_watchpoint write_io 0x7E {} {set ::fx_wreg $::wp_last_value}
    debug set_watchpoint write_io 0x7F {} {if {$::fx_wreg >= 0x50 && $::fx_wreg <= 0x67} {fx_log [format "TL %.4f %02X %02X" [machine_info time] $::fx_wreg $::wp_last_value]}}
    after time 60.0 {rg_press A}
    after time 60.3 {rg_press ""}
    after time 90.0 {debug write memory 0xE033 6; debug write memory 0xE034 [expr {[debug read memory 0xE034] | 0x40}]; fx_log "DEATH [machine_info time]"}
    after time 121.0 {soundlog stop; fx_log DONE; set ::pause on}
}
rg_labels [string map {.rom .far31.labels} $::fx_rom]
rg_fresh $::fx_machine $::fx_rom fx_go
