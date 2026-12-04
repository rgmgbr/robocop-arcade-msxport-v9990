# M1E lane b's chain after K31: the front from power-on (paE.tcl), then no OPL4 and no V9990 (iaE.tcl)
source /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1e_work/clean.tcl
proc m1e_wk31 {} {
    if {![file exists /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1e_work/K31_done.txt]} { after realtime 5 m1e_wk31; return }
    m1e_clean
    uplevel #0 {source /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1e_work/paE.tcl; tc_next}
    after realtime 20 m1e_wpa
}
proc m1e_wpa {} {
    set ok 0
    catch { set f [open /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1e_work/qa.txt]; foreach l [split [read $f] \n] { if {[lindex $l end] eq "0"} { set ok 1 } }; close $f }
    if {!$ok} { after realtime 5 m1e_wpa; return }
    after realtime 10 { m1e_clean; uplevel #0 {source /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1e_work/iaE.tcl} }
}
m1e_wk31
