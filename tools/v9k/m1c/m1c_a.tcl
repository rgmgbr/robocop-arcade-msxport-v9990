# M1C harness A (lane a): the closing shutters on two new lives (energy 0 at 34 s and 46 s) and two round ends (flow 1 at
# 58 s and 85 s), a dump at every V9990 frame through each closing and the opening after it, paltime's log, the $30 calls.
set ::C /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/v9k/m1c
set ::v9r_out /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1c_work/A22
source $::C/tools/openmsx_game.tcl
source $::C/tools/v9k/paltime.tcl
rg_labels /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1c_work/rom2/game_v9k.labels
set ::m_fh [open /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1c_work/A2/log.txt w]
set ::m_dump 0
set ::m_open 0
proc m_log {s} { puts $::m_fh [format "%.6f %s" [machine_info time] $s]; flush $::m_fh }
proc m_vbl {} { if {$::m_dump} { rg_dump9 [file join $::v9r_out [format d%07.3f [machine_info time]]] [peek $::rg_label(V9_VBL)] - } }
proc m_sfx {} {
    m_log "sfx30 vbl [peek $::rg_label(V9_VBL)] hold [peek $::rg_label(V9_HOLD)] flow [peek $::rg_label(flow)] lives [peek $::rg_label(lives)]"
    if {$::m_open} { set ::m_open 0; set ::m_dump 1; after time 1.7 {set ::m_dump 0} }
}
proc m_win {t0 t1 o} { after time $t0 {set ::m_dump 1}; after time $t1 "set ::m_dump 0; set ::m_open $o" }
proc m_boot {} {
    rg_ram_random 41
    rg_v9_random 41
    if {![info exists ::pt_cal]} { set ::pt_cal 1.0 }
    pt_arm
    debug set_bp $::rg_label(sfx) {[reg a] == 0x30} m_sfx
    debug set_watchpoint write_mem $::rg_label(V9_VBL) {} m_vbl
    after time 15.0 {keymatrixdown 8 1}
    after time 15.4 {keymatrixup 8 1}
    after time 34.0 {m_log kill1; poke $::rg_label(r_state) 6}
    m_win 34.3 39.8 0
    after time 46.0 {m_log kill2; poke $::rg_label(r_state) 6}
    m_win 46.3 51.8 0
    after time 58.0 {m_log clear1; poke $::rg_label(flow) 1}
    m_win 57.9 59.8 1
    after time 88.0 {m_log clear2; poke $::rg_label(flow) 1}
    m_win 87.9 89.8 1
    after time 100.0 {m_log [format "END pc %04X hold %02X r8 %02X flow %d" [reg pc] [peek $::rg_label(V9_HOLD)] [debug read {Sunrise GFX9000 regs} 8] [peek $::rg_label(flow)]]; close $::m_fh; flush $::pt_fh; close [open $::v9r_out/ALLDONE w]; set ::pause on}
}
rg_fresh Panasonic_FS-A1GT+gfx9000+moonsound /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1c_work/rom2/game_v9k.rom m_boot
