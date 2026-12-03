# TM3L lane a (TM3K's fa.tcl, its paths): the front runs of the final build (tools/v9k/tm3i/ti.tcl: entry, gameA, gameB, reset) with the name
# entry's probes (x_bt_entry, the display-on, be_loop, the blink's queue, the music's request and tick, the front's
# frames), then C2's window run (c2w/c2pt.tcl: the palette by line and a band dump at 200 VIs from READY?) into O31.
catch {rename tc_go_ti {}}
set ::env(SP) /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad
source /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/v9k/tm3c/tools/v9k/tm3i/ti.tcl
if {[info procs tc_go_ti] eq ""} { rename tc_go tc_go_ti }
proc ej {tag} { if {![info exists ::ej_t0]} return; if {[machine_info time] > $::ej_t0 + 1.2} return; th_log [format "J %.6f %s vbl %d pqn %d" [machine_info time] $tag [peek $::L(vbl_count)] [peek $::L(FR_PQN)]] }
proc tc_go {} {
    tc_go_ti
    unset -nocomplain ::ej_t0 ::ej_blp
    set c15 "\[peek $::L(sh_a)\] == $::L15(FAR15_BANK)"
    debug set_bp $::L15(x_bt_entry) $c15 {set ::ej_t0 [machine_info time]; ej XBE}
    debug set_bp $::L15(q15_bdo2) $c15 {ej BDO2}
    debug set_bp $::L15(be_loop) $c15 {if {![info exists ::ej_blp]} {set ::ej_blp 1; ej BLP}}
    debug set_bp $::L15(bt_pqs) $c15 {ej PQS}
    debug set_watchpoint write_mem $::L(FR_PQN) {$::wp_last_value == 0} {ej PQ0}
    catch {debug set_watchpoint write_mem $::L(mus_q) {} {ej "MUSQ [peek $::L(mus_q)]"}}
    catch {debug set_bp $::L(snd_isr) {} {ej SND}}
    debug set_bp $::L(FV_VBL) {} {ej VB}
}
source /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/tm3k_work/play.tcl
proc tc_end_hook {} {}
rename tc_next tc_next_fa
proc tc_next {} {
    if {![llength $::tc_q] && ![info exists ::fa_o31]} {
        set ::fa_o31 1
        tc_next_fa
        after realtime 1 fa_o31
        return
    }
    tc_next_fa
}
proc fa_o31 {} {
    set ::pause off
    set ::c2_out /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/tm3l_work/O31
    set T /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/tm3l_work/bF/game_v9k_test31
    set ::tc_q [list [list t31 $T.rom $T Panasonic_FS-A1GT+gfx9000+moonsound 41 game]]
    uplevel #0 [list source /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/c2w/c2pt.tcl]
}
tc_init /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/tm3l_work/F
set N /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/tm3l_work/bF/game_v9k_test31
set MM Panasonic_FS-A1GT+gfx9000+moonsound
set ::tc_q [list [list ne $N.rom $N $MM 41 entry] [list nA $N.rom $N $MM 41 gameA] [list nB $N.rom $N $MM 41 gameB] [list nR $N.rom $N $MM 41 reset]]
tc_next
