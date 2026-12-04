# M1G timing harness (M1D's tm.tcl with M1E's holding kill): a line per V9990 frame (time, V9_VBL, camxw, r_state,
# lives, r_dphase, r_dtick, VO_RDY), wait_tick's entry and exit (main, main+3: the idle time), the closing's steps
# (FAR30 mapped), the $30s. Set ::tm_rom ::tm_lab ::tm_out ::tm_kills ::tm_end ::tm_labs before sourcing.
set ::C /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/v9k/m1c
source $::C/tools/openmsx_game.tcl
rg_labels $::tm_lab
set ::m_fh [open $::tm_out/log.txt w]
proc lv {n} { if {[info exists ::rg_label($n)]} { return [peek $::rg_label($n)] } else { return - } }
proc m_log {s} { puts $::m_fh [format "%.6f v%3d c%3d %s" [machine_info time] [peek $::rg_label(V9_VBL)] [peek $::rg_label(vbl_count)] $s]; flush $::m_fh }
proc f30 {} { expr {[peek16 0xA02B] == $::rg_label(v9b_eclose)} }
proc m_fr {} { if {$::tm_on} { m_log "F cam [peek16 $::rg_label(camxw)] st [lv r_state] lv [lv lives] ph [lv r_dphase] dt [lv r_dtick] rdy [lv VO_RDY] hold [lv V9_HOLD]" } }
proc m_kill {n} {
    if {[peek $::rg_label(lives)] < $::m_lives} { m_log "life lost"; return }
    if {[peek $::rg_label(r_state)] != 6} { poke $::rg_label(r_state) 6 }
    if {$n > 0} { after time 0.02 [list m_kill [expr {$n - 1}]] }
}
proc m_boot {} {
    rg_ram_random 41
    rg_v9_random 41
    debug set_bp $::rg_label(sfx) {[reg a] == 0x30 || [reg a] == 0x3E} {m_log [format "sfx%02X hold %d" [reg a] [peek $::rg_label(V9_HOLD)]]}
    foreach l $::tm_labs {
        if {[info exists ::rg_label($l)]} { debug set_bp $::rg_label($l) {[f30]} [list m_log $l] }
    }
    debug set_bp $::rg_label(main) {$::tm_on} {m_log W}
    debug set_bp [expr {$::rg_label(main) + 3}] {$::tm_on} {m_log w}
    debug set_bp $::rg_label(picture) {$::tm_on} {m_log P}
    debug set_watchpoint write_mem $::rg_label(V9_VBL) {} m_fr
    after time 15.0 {keymatrixdown 8 1}
    after time 15.4 {keymatrixup 8 1}; after time 30.0 {set ::tm_on 1}; after time 44.5 {set ::tm_on 0}
    foreach t $::tm_kills {
        after time [expr {$t - 1.0}] {set ::tm_on 1}
        after time $t "m_log kill; set ::m_lives \[peek $::rg_label(lives)\]; m_kill 100"
        after time [expr {$t + 7.0}] {set ::tm_on 0}
    }
    after time $::tm_end {m_log END; close $::m_fh; close [open $::tm_out/ALLDONE w]; set ::pause on}
}
set ::tm_on 0
rg_fresh Panasonic_FS-A1GT+gfx9000+moonsound $::tm_rom m_boot
