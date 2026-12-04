# M1H lane a after the walks and the gate: the front from power-on (paH.tcl), then no OPL4 and no V9990 (iaH.tcl), then tmH
source /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1e_work/clean.tcl
proc m1h_wpa {} {
    set ok 0
    catch { set f [open /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1h_work/qa.txt]; foreach l [split [read $f] \n] { if {[lindex $l end] eq "0"} { set ok 1 } }; close $f }
    if {!$ok} { after realtime 5 m1h_wpa; return }
    after realtime 10 { m1e_clean; uplevel #0 {source /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1h_work/iaH.tcl}; after realtime 20 m1h_wia }
}
proc m1h_wia {} {
    if {![file exists /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1h_work/I/nov9.txt]} { after realtime 5 m1h_wia; return }
    after realtime 5 { m1e_clean; uplevel #0 {source /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1h_work/tmH.tcl} }
}
m1e_clean
uplevel #0 {source /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1h_work/paH.tcl; tc_next}
after realtime 20 m1h_wpa
