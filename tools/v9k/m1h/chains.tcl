# M1H: K4m's courses (SP/v9k/k4m_runs/chain_v.tcl) on test ROM 31 (b31; lab31) and on the branch (rom32g; lab32 with
# FAR24's labels as FAR30's: the gate is in FAR24 since M1C). m1h_chain 31|32 DONEFILE
source /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1e_work/kchain.tcl
proc m1h_chain {which done} {
    set SP /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad
    set G Panasonic_FS-A1GT+gfx9000+moonsound
    set S Panasonic_FS-A1ST+gfx9000+moonsound
    set T Panasonic_FS-A1GT+gfx9000
    set O /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1h_work/K${which}_
    set ::W /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1h_work
    if {$which == 31} {
        set B /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/tm3o_work/b31/game_v9k_test31
        set C /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1g_work/lab31/game_v9k_cheat
        set PR "$B.rom $B.far31.labels $B.far30.labels"
        set LB "$C.rom $C.far31.labels $C.far30.labels"
    } else {
        set B /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1e_work/rom32g/game_v9k_test32
        set C /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1g_work/lab32/game_v9k_cheat
        set PR "$B.rom $B.far31.labels $B.far30.labels"
        set LB "$C.rom $C.far31.labels /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1h_work/lab32g/game_v9k_cheat.far24g.labels"
    }
    set ::k4i_dumps {}
    for {set k 0} {$k < 90} {incr k} { lappend ::k4i_dumps [expr {24.0 + 1.5 * $k}] }
    set BP {71 3 75 3 79 3 83 3 87 3 91 3 95 3 100 3 110 3 130 3}
    set BL {72 3 76 3 80 3 84 3 88 3 92 3 100 3 110 3 120 3 150 3 200 3}
    set ::k4m_var w; set ::k4m_from 1000
    file delete -force $done
    set j {}
    if {$which == 32} {
        lappend j [list ${O}PG "unset -nocomplain ::k4f_walkend; k4f_run $PR $G ${O}PG 41 160 walk {} {$BP}"]
    }
    lappend j [list ${O}PS "unset -nocomplain ::k4f_walkend; k4f_run $PR $S ${O}PS 43 160 walk {} {}"]
    if {$which == 32} {
        lappend j [list ${O}SP "set ::k4f_walkend 62; k4f_run $PR $G ${O}SP 41 70 walk {} {47.3 3 48.86 1 50.0 3}"]
        lappend j [list ${O}TW "unset -nocomplain ::k4f_walkend; k4i_tw $PR $T ${O}TW 41 160 walk {$::k4i_dumps} {}"]
    }
    lappend j [list ${O}T "unset -nocomplain ::k4f_walkend; k4l_tw $PR $T ${O}T 41 88 walk {} {}"]
    lappend j [list ${O}L1 "set ::k4m_from 1000; unset -nocomplain ::k4f_walkend; k4f_run $LB $G ${O}L1 45 300 walk {} {$BL}"]
    lappend j [list ${O}L2 "k4f_run $LB $G ${O}L2 46 300 walk {} {}"]
    lappend j [list ${O}L3 "k4f_run $LB $S ${O}L3 48 300 walk {} {}"]
    k4g_chain $j $done
}
