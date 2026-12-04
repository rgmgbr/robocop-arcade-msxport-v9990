# TM3K: the sound requests (mus_q's writes) and the music's ticks (snd_isr) in the tick-locked walk (no io trace) of
# test ROM 30 (the B1 front) and the final build (the P1 front), to 125 s: which request a later tick takes.
set SP /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad
source /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/v9k/tm3c/tools/v9k/paltime.tcl
source /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/tm3g_work/walk.tcl
set W /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/tm3k_work
set ::tq_name pq
proc pq_arm {} {
    catch {close $::pq_fh}
    set ::pq_fh [open [file join $::v9r_out pq.txt] w]
    set mq [lindex [array get ::pq_lab mus_q] 1]
    debug set_watchpoint write_mem $mq {} {puts $::pq_fh [format "Q %.6f %d pc %04X" [machine_info time] $::wp_last_value [reg pc]]; flush $::pq_fh}
    debug set_bp [lindex [array get ::pq_lab snd_isr] 1] {} {puts $::pq_fh [format "S %.6f %d" [machine_info time] [peek [lindex [array get ::pq_lab mus_q] 1]]]}
}
proc k4f_arm {} { k4f_arm0; tb_arm; pq_arm }
proc pq_run {base out} {
    array unset ::pq_lab
    set f [open $base.labels]; foreach line [split [read $f] \n] { if {[regexp {^(mus_q|snd_isr):\s+equ\s+\$([0-9a-fA-F]+)} $line -> n h]} { set ::pq_lab($n) [expr {"0x$h"}] } }; close $f
    tb_run $base $out 125
}
set ::tq [list [list pq_run /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/c2w/t30/game_v9k_test30 /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/tm3k_work/Q30] [list pq_run /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/tm3k_work/b2/game_v9k_test31 /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/tm3k_work/QN]]
tq_next
