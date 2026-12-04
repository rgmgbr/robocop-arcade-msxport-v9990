# M1J lane a: the walk on 98399922 again (J33n, no io trace) with the music tick's nesting logged: x_snd_tick's entry
# (809Ah) and its ret (stk_x+7) in the sound bank; "NEST t play tick d sp ... stack ..." when it is entered while running,
# with the outer entry's stack ("OUTER ...") for its path
source /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1j_work/jw.tcl
set ::tq_name C
set ::no_tio 1
j_sig /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1i_work/rom32g/game_v9k_test32
proc jn_sig {a n} { set f [open /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1i_work/rom32g/game_v9k_test32.snd.bin rb]; fconfigure $f -translation binary; seek $f [expr {$a - 0x8000}]; set s [read $f $n]; close $f; return $s }
set ::jn_s1 [jn_sig 0x809A 6]; set ::jn_s2 [jn_sig 32979 1]; set ::jn_d 0; set ::jn_w0 {}
proc jn_stk {} { set s [reg sp]; set w {}; for {set i 0} {$i < 14} {incr i} { lappend w [format %04X [peek16 [expr {($s + 2 * $i) & 0xFFFF}]]] }; return "sp [format %04X $s] $w" }
proc jn_in {} {
    incr ::jn_d
    if {$::jn_d > 1} { tb_put [format "NEST %.5f %d %d d %d %s" [machine_info time] $::tb_play $::tb_tick $::jn_d [jn_stk]]; tb_put "OUTER $::jn_w0" } else { set ::jn_w0 [jn_stk] }
}
proc jn_out {} { if {$::jn_d > 0} { incr ::jn_d -1 } }
proc jn_scr {} { set f [open /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1j_work/scr_tr.txt w]; catch {puts $f [get_screen]} e; puts $f "err $e t [machine_info time]"; close $f }
proc k4f_arm {} {
    k4f_arm_gl
    after time 20.0 jn_scr
    debug set_watchpoint write_mem $::rg_label(mus_q) {} {j_w MQ}
    debug set_watchpoint write_mem 0xF2C6 {} {j_w OT}
    debug set_bp 0x809A {[debug read_block memory 0x809A 6] eq $::jn_s1} jn_in
    debug set_bp 32979 {[debug read_block memory 32979 1] eq $::jn_s2} jn_out
}
set ::tq [list [list eval "m1e_clean; source /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1j_work/paJ32.tcl"]]
set ::tq [linsert $::tq 0 [list tb_run /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1i_work/rom32g/game_v9k_test32 /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1j_work/J33n 200]]
tq_next
