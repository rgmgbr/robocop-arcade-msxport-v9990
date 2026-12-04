# M1E: K4m's verification courses (SP/v9k/k4m_runs/chain_v.tcl) without L1-L3 (the cheat lab build no longer fits:
# msx/far3.asm 8196 bytes with CHEAT=1 INVULN=1, at test ROM 31's code as well): PG, PS, SP, TW, T.
set SPD /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad
set ::K $SPD/v9k/m1c
source $::K/tools/v9k/k4m/k4m_go.tcl
source $::K/tools/v9k/k4l/k4l_prof.tcl
source $::K/tools/v9k/k4g/k4g_chain.tcl
source $SPD/v9k/k4j_runs/procs.tcl
set ::k4l_win {32 46 60 72 74 86}
set ::k4l_dt 0.0002
source $SPD/v9k/k4m_runs/sweep.tcl
proc m1e_kchain {PRE O done} {
    set ::W [file dirname $O]
    set G Panasonic_FS-A1GT+gfx9000+moonsound
    set S Panasonic_FS-A1ST+gfx9000+moonsound
    set PR "$PRE.rom $PRE.far31.labels $PRE.far30.labels"
    set ::k4i_dumps {}
    for {set k 0} {$k < 90} {incr k} { lappend ::k4i_dumps [expr {24.0 + 1.5 * $k}] }
    set BP {71 3 75 3 79 3 83 3 87 3 91 3 95 3 100 3 110 3 130 3}
    set ::k4m_var w; set ::k4m_from 1000
    file delete -force $done
    set jobs [list \
        [list ${O}PG "unset -nocomplain ::k4f_walkend; k4f_run $PR $G ${O}PG 41 160 walk {} {$BP}"] \
        [list ${O}PS "k4f_run $PR $S ${O}PS 43 160 walk {} {}"] \
        [list ${O}SP "set ::k4f_walkend 62; k4f_run $PR $G ${O}SP 41 70 walk {} {47.3 3 48.86 1 50.0 3}"] \
        [list ${O}TW "unset -nocomplain ::k4f_walkend; k4i_tw $PR Panasonic_FS-A1GT+gfx9000 ${O}TW 41 160 walk {$::k4i_dumps} {}"] \
        [list ${O}T "unset -nocomplain ::k4f_walkend; k4l_tw $PR Panasonic_FS-A1GT+gfx9000 ${O}T 41 88 walk {} {}"] ]
    k4g_chain $jobs $done
}
