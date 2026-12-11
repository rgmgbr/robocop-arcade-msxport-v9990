# tools/v9k/mn1/mnrun.tcl (MN1, 2026-12-11): a test ROM with the OPL4 monitor (msx/opl4/pwmon.asm) in openMSX from a
# power-on (FS-A1GT + gfx9000 + moonsound, random power-on RAM from ::mn_seed): the V9958's text (TEXT1's name table,
# rows 0-26) dumped at set times into OUT/txt_SSS.bin, mus_q's requests logged into OUT/run.log; no key for 60 s, START
# at 60 s; RoboCop's state 6 (dying) asked at 90 s; paused at 121 s ("DONE" in run.log).
#   set ::mn_rom build/rom/game_v9k_test38.rom; set ::mn_dir OUT; set ::mn_seed 7; source tools/v9k/mn1/mnrun.tcl
#   python3 -I tools/v9k/mn1/mntxt.py OUT/txt_*.bin
source [file join [file dirname [file normalize [info script]]] .. .. openmsx_game.tcl]
file mkdir $::mn_dir
proc mn_log {s} { set f [open $::mn_dir/run.log a]; puts $f $s; close $f }
proc mn_dump {tag} {
    rg_write $::mn_dir/txt_$tag.bin [debug read_block VRAM 0 1080]
    mn_log [format "DUMP %s %.3f" $tag [machine_info time]]
}
proc mn_go {} {
    rg_ram_random $::mn_seed
    debug set_watchpoint write_mem $::rg_label(mus_q) {} {if {$::wp_last_value} {mn_log [format "MQ %.3f %02X" [machine_info time] $::wp_last_value]}}
    foreach t {3 8 20 35 50 59 63 70 80 89 92 95 100 110 120} {
        after time $t [list mn_dump [format %03d $t]]
    }
    after time 60.0 {rg_press A}
    after time 60.3 {rg_press ""}
    after time 90.0 {debug write memory 0xE033 6; debug write memory 0xE034 [expr {[debug read memory 0xE034] | 0x40}]; mn_log "DEATH [machine_info time]"}
    after time 121.0 {mn_log DONE; set ::pause on}
}
rg_labels [string map {.rom .far31.labels} $::mn_rom]
rg_fresh Panasonic_FS-A1GT+gfx9000+moonsound $::mn_rom mn_go
