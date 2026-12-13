# tools/v9k/m2r/m2r_pl.tcl (m2r, 2026-12-13): the round's change by play (KRGF on into round 2) and the runtime half of
# m2r's zero-cost proof, for a cr2_seq session (sourced after tools/v9k/m2a/m2a_tl.tcl, which brings cr5_kr.tcl).
#   kinds: m2rpl (GT + MoonSound, seed 41, 450 s) and m2rps (ST, seed 41, 450 s): cr2_krgf's course, 50 s longer.
#   m2r_cov_on OUT: every machine made from then on counts the runs of m2r's new or changed code (kind 2: page 2 with
#     the far bank B at A000h, sh_a F241h) and the time of each one's first run: "course K MACHINE site N t ..." (on
#     map 1's courses all 0, on a course into round 2 none before ED_PH 4). From fl_go's first run on: each VBL's
#     state (C lines, at msx/isr.asm iv_clock) and a V9990 dump (DIR/cNNNN) every VBL for 420 VBLs, then every 15th to
#     1,500; the V9958's
#     ports 98h-9Bh written, by PC ("W PC N", the play's own included).
set ::m2r_cp { xfg_v0 0xB256 28  fl_go 0xA003 60  fl_step 0xA006 60  m2s 0xA01E 56  rts 0xB54A 33  rti 0xB572 33  bnt 0xA17B 35 }
proc cr2_m2rpl {pre o done} { cr5_kr1 $pre $o $done M2PL $::CR1_G 41 450 0 1 }
proc cr2_m2rps {pre o done} { cr5_kr1 $pre $o $done M2PS $::CR1_T 41 450 0 1 }
# D4 (a test ROM built with tools/mkrom.py --d4): the 2 key held from the front's end (v9b_fend, FAR30) for 2 s
proc cr2_m2rd4 {pre o done} { set ::m2r_d4 1; cr5_kr1 $pre $o $done M2D4 $::CR1_G 41 200 0 1 }
# map 2's end (the lab's round 2, tools/v9k/m2c/m2c_pilot.tcl's clear course): its text, its points, the front
proc cr2_m2rend {pre o done} { set ::m2r_d4 0; m2c_kind $pre $o $done M2E clear $::CR1_G 41 200 }
set ::m2r_d4 0
set ::m2r_ivc 0x43C7
proc m2r_cov_on {out} {
    set ::m2r_cout $out
    set ::m2r_cn 0
    set ::m2r_clab ""
    set ::m2r_cdone {}
    if {[lsearch -exact [trace info execution machine] {leave m2r_conm}] < 0} { trace add execution machine leave m2r_conm }
    if {![info exists ::m2r_ctick]} { set ::m2r_ctick 1; after realtime 10 m2r_ctk }
}
proc m2r_cblk {} {
    if {$::m2r_clab eq ""} { return "" }
    set t $::m2r_clab
    foreach {n a b} $::m2r_cp { append t " $n $::m2r_cc($n) $::m2r_ct($n)" }
    return $t
}
proc m2r_cwrite {} {
    set f [open $::m2r_cout w]
    foreach b $::m2r_cdone { puts $f $b }
    set b [m2r_cblk]
    if {$b ne ""} { puts $f $b }
    foreach k [lsort [dict keys $::m2r_w]] { puts $f "W $k [dict get $::m2r_w $k]" }
    close $f
}
proc m2r_ctk {} { catch m2r_cwrite; after realtime 10 m2r_ctk }
proc m2r_hit {n} {
    incr ::m2r_cc($n)
    if {$::m2r_ct($n) eq "-"} { set ::m2r_ct($n) [format %.4f [machine_info time]] }
    if {$n eq "fl_go" && ![info exists ::m2r_dn]} { m2r_dstart }
}
proc m2r_conm {cmd code result op} {
    if {[llength $cmd] < 2 || $code != 0} { return }
    set b [m2r_cblk]
    if {$b ne ""} { lappend ::m2r_cdone $b }
    incr ::m2r_cn
    set ::m2r_clab "course $::m2r_cn [lindex $cmd 1]"
    set ::m2r_w [dict create]
    unset -nocomplain ::m2r_dn
    foreach {n a b} $::m2r_cp {
        set ::m2r_cc($n) 0
        set ::m2r_ct($n) -
        debug set_bp $a "\[peek 0xF241\] == $b" "m2r_hit $n"
    }
    if {$::m2r_d4} { debug set_bp 0xA49F {[peek 0xF241] == 56} {keymatrixdown 0 0x04; after time 2 {keymatrixup 0 0x04}} }
    catch m2r_cwrite
}
proc m2r_dstart {} {
    set ::m2r_dn 0
    set ::m2r_ddir [file join [file dirname $::m2r_cout] [format "chg%d" $::m2r_cn]]
    file mkdir $::m2r_ddir
    set ::m2r_dfh [open [file join $::m2r_ddir state.txt] w]
    if {[catch {debug set_watchpoint write_io {0x98 0x9B} {} {dict incr ::m2r_w [format %04X [reg PC]]}} e]} { puts $::m2r_dfh "E wp $e" }
    set ::m2r_dbp [debug set_bp $::m2r_ivc {(([debug read ioports 0xA8] >> 2) & 3) != 0} m2r_df]
}
proc m2r_df {} {
    set n $::m2r_dn
    incr ::m2r_dn
    set s [format "C %d %.4f vbl %d v9vbl %d map %d round %d score %02X%02X%02X%02X lives %d en %d/%d pc %04X sha %d r8 %02X" $n \
        [machine_info time] [peek 0xE013] [peek 0xCE04] [peek 0xE2DA] [peek 0xE2DB] [peek 0xE444] [peek 0xE445] \
        [peek 0xE446] [peek 0xE447] [peek 0xE0BF] [peek 0xE070] [peek 0xE457] [reg PC] [peek 0xF241] \
        [debug read {Sunrise GFX9000 regs} 8]]
    puts $::m2r_dfh $s
    flush $::m2r_dfh
    if {$n < 420 || ($n % 15 == 0)} { rg_dump9_now [file join $::m2r_ddir [format c%04d $n]] - $n }
    if {$n >= 1500} { debug remove_bp $::m2r_dbp; close $::m2r_dfh }
}
