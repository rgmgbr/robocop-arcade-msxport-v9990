# M1G item 3: M1E's harness (tools/v9k/m1e/hE.tcl, the slots' dumps) on the build 5890663a; two deaths at two camera
# places: kills at 46.0 s and 56.0 s (r_state 6 held up to 5 s), RoboCop walking right from 50.0 s to 53.5 s between them;
# dumps from 0.5 s before each kill to 6.5 s after its life is lost.
set ::E_out /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1j_work/N1
set ::E_kills {46.0 56.0}
set ::E_clears {}
set ::E_end 70.0
set ::E_base /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1i_work/rom32/game_v9k_test32
source /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1i_work/hE_i.tcl
proc m_kill {n} {
    if {[peek $::rg_label(lives)] < $::m_lives} { m_log "life lost cam [peek16 $::rg_label(camxw)]"; after time 6.5 {set ::m_dump 0}; return }
    if {[peek $::rg_label(r_state)] != 6} { poke $::rg_label(r_state) 6 }
    if {$n > 0} { after time 0.02 [list m_kill [expr {$n - 1}]] }
}
proc m_boot {} {
    rg_ram_random 41
    rg_v9_random 41
    if {![info exists ::pt_cal]} { set ::pt_cal 1.0 }
    pt_arm
    tio_arm $::v9r_out/io.txt
    debug set_bp $::rg_label(sfx) {[reg a] == 0x30} m_sfx
    debug set_watchpoint write_mem $::rg_label(V9_VBL) {} m_vbl
    after time 15.0 {keymatrixdown 8 1}
    after time 15.4 {keymatrixup 8 1}
    after time 50.0 {m_log "walk cam [peek16 $::rg_label(camxw)]"; keymatrixdown 8 0x80}
    after time 53.5 {keymatrixup 8 0x80; m_log "stop cam [peek16 $::rg_label(camxw)]"}
    foreach t $::E_kills {
        after time $t "m_log \"kill cam \[peek16 $::rg_label(camxw)\]\"; set ::m_lives \[peek $::rg_label(lives)\]; m_kill 250"
        after time [expr {$t - 0.5}] {set ::m_dump 1}
    }
    after time $::E_end m_end
}
