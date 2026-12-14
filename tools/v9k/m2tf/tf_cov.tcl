# tools/v9k/m2tf/tf_cov.tcl (m2tf, 2026-12-14; m2h's m2h_cov.tcl with each site's first run): the run counts of m2tf's
# changed routines on every machine made from then on (openMSX's `machine NAME`), for map 1's zero-cost proof (0 runs
# before ED-209's death) and map 2's positive control.
#   ::tf_cp {NAME ADDR BANK ...}: page 2 sites with the far bank BANK at A000h (sh_a, F241h)
#   tf_cov_on OUT: OUT gets "course K MACHINE NAME N FIRST_TIME FIRST_MAP ... edd T" (FIRST_MAP: st_map E2DAh at the
#   first run; edd: the emulated time ED-209's energy reached 0 on map 1, from msx/ed209.asm ex_hp = tc_slot + 15
#   written 0 while ED_PH is 2 and st_map is 1), rewritten at each new machine and every 10 s
proc tf_cov_on {out} {
    set ::tf_cout $out
    set ::tf_cn 0
    set ::tf_clab ""
    set ::tf_cdone {}
    if {[lsearch -exact [trace info execution machine] {leave tf_conm}] < 0} { trace add execution machine leave tf_conm }
    if {![info exists ::tf_ctick]} { set ::tf_ctick 1; after realtime 10 tf_ctk }
}
proc tf_cblk {} {
    if {$::tf_clab eq ""} { return "" }
    set t $::tf_clab
    foreach {n a b} $::tf_cp { append t " $n $::tf_cc($n) $::tf_ct($n) $::tf_cm($n)" }
    append t " edd $::tf_edd"
    return $t
}
proc tf_cwrite {} {
    set f [open $::tf_cout w]
    foreach b $::tf_cdone { puts $f $b }
    set b [tf_cblk]
    if {$b ne ""} { puts $f $b }
    close $f
}
proc tf_ctk {} { catch tf_cwrite; after realtime 10 tf_ctk }
proc tf_hit {n} {
    if {[incr ::tf_cc($n)] == 1} {
        set ::tf_ct($n) [format %.4f [machine_info time]]
        set ::tf_cm($n) [peek 0xE2DA]
    }
}
proc tf_ed {} {
    if {$::tf_edd ne "-" || $::wp_last_value != 0} return
    if {[peek 0xE2DA] != 1} return
    if {[peek $::rg_label(ED_PH)] != 2} return
    set ::tf_edd [format %.4f [machine_info time]]
}
proc tf_conm {cmd code result op} {
    if {[llength $cmd] < 2 || $code != 0} { return }
    set b [tf_cblk]
    if {$b ne ""} { lappend ::tf_cdone $b }
    incr ::tf_cn
    set ::tf_clab "course $::tf_cn [lindex $cmd 1]"
    set ::tf_edd -
    foreach {n a b} $::tf_cp {
        set ::tf_cc($n) 0
        set ::tf_ct($n) -
        set ::tf_cm($n) -
        debug set_bp $a "\[peek 0xF241\] == $b" [list tf_hit $n]
    }
    catch { debug set_watchpoint write_mem [expr {$::rg_label(tc_slot) + 15}] {} tf_ed }
    catch tf_cwrite
}
