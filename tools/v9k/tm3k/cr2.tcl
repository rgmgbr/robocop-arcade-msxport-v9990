# TM3K: cr.tcl in a session whose harness C2's c2pt.tcl replaced: ti.tcl and play.tcl again, then the crash probe.
set ::env(SP) /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad
source /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/v9k/tm3c/tools/v9k/tm3i/ti.tcl
source /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/tm3k_work/play.tcl
set b [info body tc_next]
proc tc_next {} [string map [list {foreach id [after info] { if {[regexp {^(tc_|rg_)} [lindex [after info $id] 0]]} { after cancel $id } }} {ti_cancel {*tc_* *rg_*}}] $b]
catch {rename tc_go_cr2 {}}
rename tc_go tc_go_cr2
proc tc_go {} { tc_go_cr2; after time [expr {50.1641 - [machine_info time]}] cr_arm }
proc cr_arm {} { set ::cr_ring {}; set ::cr_n 0; set ::cr_c [debug set_condition 1 cr_step] }
proc cr_step {} {
    set pc [reg pc]; set sp [reg sp]
    lappend ::cr_ring [format "%.7f %04X %04X %d %02X%02X" [machine_info time] $pc $sp [reg iff] [peek $sp] [peek [expr {$sp + 1}]]]
    if {[incr ::cr_n] % 400 == 0} { set ::cr_ring [lrange $::cr_ring end-500 end] }
    if {$pc < 0x100 || $sp < 0xC000 || [machine_info time] > 50.20} {
        debug remove_condition $::cr_c
        set f [open /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/tm3k_work/F2/crash.txt w]; puts $f [join [lrange $::cr_ring end-500 end] \n]; close $f
    }
}
proc cr_step {} {
    set pc [reg pc]; set sp [reg sp]
    lappend ::cr_ring [format "%.7f %04X %04X %d %02X%02X" [machine_info time] $pc $sp [reg iff] [peek $sp] [peek [expr {$sp + 1}]]]
    if {[incr ::cr_n] % 400 == 0} { set ::cr_ring [lrange $::cr_ring end-500 end] }
    if {$pc < 0x100 || $sp < 0xC000 || [machine_info time] > 50.20} {
        debug remove_condition $::cr_c
        set f [open /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/tm3k_work/F2/crash.txt w]; puts $f [join [lrange $::cr_ring end-500 end] \n]; close $f
    }
}
tc_init /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/tm3k_work/F2
set ::tc_q [list [list ne $::N.rom $::N $::MM 41 entry]]
tc_next
