# tools/v9k/m2r/m2r_pl.tcl (m2r, 2026-12-13): the round's change by play (KRGF on into round 2) and the runtime half of
# m2r's zero-cost proof, for a cr2_seq session (sourced after tools/v9k/m2a/m2a_tl.tcl, which brings cr5_kr.tcl).
#   kinds: m2rpl (GT + MoonSound, seed 41, 450 s) and m2rps (GT without MoonSound, seed 41, 450 s): cr2_krgf's course, 50 s longer.
#   m2r_cov_on OUT: every machine made from then on counts the runs of m2r's new or changed code (kind 2: page 2 with
#     the far bank B at A000h, sh_a F241h) and the time of each one's first run: "course K MACHINE site N t ..." (on
#     map 1's courses all 0, on a course into round 2 none before ED_PH 4). From fl_go's first run on: each VBL's
#     state (C lines, at msx/isr.asm iv_clock) and a V9990 dump (DIR/cNNNN) every VBL for 420 VBLs, then every 15th to
#     1,500; the V9958's
#     ports 98h-9Bh written, by PC ("W PC N", the play's own included).
set ::m2r_cp { xfg_v0 0xB256 28  fl_go 0xA003 60  fl_step 0xA006 60  m2s 0xA01E 56  rts 0xB54A 33  rti 0xB572 33  bnt 0xA17B 35 }
proc cr2_m2rpl {pre o done} { cr5_kr1 $pre $o $done M2PL $::CR1_G 41 450 0 1 }
proc cr2_m2rps {pre o done} { cr5_kr1 $pre $o $done M2PS $::CR1_T 41 450 0 1 }
# D4 (a test ROM built with tools/mkrom.py --d4): the 2 key held at the round's set-up (x_game_init, FAR2) for 1 s
proc cr2_m2rd4 {pre o done} { set ::m2r_d4 1; set ::m2r_q 0; set ::m2r_go 0; cr5_kr1 $pre $o $done M2D4 $::CR1_G 41 200 0 1 }
# map 2's end (the lab's round 2, tools/v9k/m2c/m2c_pilot.tcl's clear course): its text, its points, the front
proc cr2_m2rend {pre o done} { set ::m2r_d4 0; set ::m2r_q 0; set ::m2r_go 0; m2c_kind $pre $o $done M2E clear $::CR1_G 41 200 }
set ::m2r_d4 0
set ::m2r_ivc 0x43C7
# m2rpq, m2rqs: as m2rpl, m2rps with no key from fl_go's first run to 4 s after round 2's set-up (x_rt_intro's run):
# the texts typed whole (an attack's press ends a text after its fifth character, as the arcade's)
proc cr2_m2rpq {pre o done} { set ::m2r_q 1; set ::m2r_go 0; cr5_kr1 $pre $o $done M2PQ $::CR1_G 41 450 0 1 }
proc cr2_m2rqs {pre o done} { set ::m2r_q 1; set ::m2r_go 0; cr5_kr1 $pre $o $done M2QS $::CR1_S 41 450 0 1 }
# m2rgo: as m2rpq, then from 4 s after round 2's set-up the energy no longer kept and put at 1 every 5 s on map 2
#   (a death at the next hit): map 2's new lives, its game over and what follows; each new life's closing on map 2
#   (v9b_lclose) dumps every 3rd VBL for 400 VBLs into DIR/lifeN
proc cr2_m2rgo {pre o done} { set ::m2r_q 1; set ::m2r_go 1; cr5_kr1 $pre $o $done M2GO $::CR1_G 41 450 0 1 }
set ::m2r_go 0
proc m2r_gok {} {
    if {![info exists ::m2r_gon]} return
    if {[peek 0xE2DA] == 2 && [peek 0xE070] > 1} { poke 0xE070 1 }
    after time 5 m2r_gok
}
proc m2r_life {} {
    if {[peek 0xE2DA] != 2 || [info exists ::m2r_l2n]} return
    incr ::m2r_ln
    set ::m2r_l2n 0
    set ::m2r_l2d [file join [file dirname $::m2r_cout] [format "life%d_%d" $::m2r_cn $::m2r_ln]]
    file mkdir $::m2r_l2d
    set ::m2r_l2f [open [file join $::m2r_l2d state.txt] w]
    set ::m2r_l2b [debug set_bp $::m2r_ivc {(([debug read ioports 0xA8] >> 2) & 3) != 0} m2r_df2]
}
proc m2r_df2 {} {
    set n $::m2r_l2n
    incr ::m2r_l2n
    puts $::m2r_l2f [format "C %d %.4f map %d round %d lives %d en %d pc %04X sha %d r8 %02X" $n [machine_info time] [peek 0xE2DA] \
        [peek 0xE2DB] [peek 0xE0BF] [peek 0xE070] [reg PC] [peek 0xF241] [debug read {Sunrise GFX9000 regs} 8]]
    if {$n % 3 == 0} { rg_dump9_now [file join $::m2r_l2d [format c%04d $n]] - $n }
    if {$n >= 400} { debug remove_bp $::m2r_l2b; close $::m2r_l2f; unset ::m2r_l2n }
}
set ::m2r_q 0
set ::m2r_mute 0
proc m2r_mutei {} {
    if {[info exists ::m2r_minst] || [info procs cr2_press0] eq ""} return
    set ::m2r_minst 1
    rename cr2_press0 m2r_press0_orig
    proc cr2_press0 {keys} { if {$::m2r_mute} { set keys {} }; m2r_press0_orig $keys }
}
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
    if {$n eq "fl_go" && $::m2r_q} { m2r_mutei; set ::m2r_mute 1; cr2_press0 {} }
    # map 2's end (st_map 2 at fl_go): its own dump series DIR/endN (every 2nd VBL, 600 VBLs), the keys back 10 s on
    if {$n eq "fl_go" && [peek 0xE2DA] == 2 && ![info exists ::m2r_en]} { m2r_estart; if {$::m2r_q} { after time 10 {set ::m2r_mute 0} } }
    if {$n eq "rti" && $::m2r_mute} { after time 4 {set ::m2r_mute 0} }
    if {$n eq "rti" && $::m2r_go && ![info exists ::m2r_gon]} { set ::m2r_gon 1; set ::m2r_ln 0; after time 4 {set ::cr2_kr_fill 0; m2r_gok}; debug set_bp 0xA927 {[peek 0xF241] == 56} {incr ::m2r_lo} }
}
proc m2r_conm {cmd code result op} {
    if {[llength $cmd] < 2 || $code != 0} { return }
    set b [m2r_cblk]
    if {$b ne ""} { lappend ::m2r_cdone $b }
    incr ::m2r_cn
    set ::m2r_clab "course $::m2r_cn [lindex $cmd 1]"
    set ::m2r_w [dict create]
    unset -nocomplain ::m2r_dn ::m2r_gon ::m2r_l2n ::m2r_tf ::m2r_tg ::m2r_en
    set ::m2r_mute 0
    set ::m2r_ln 0
    set ::m2r_lo 0
    debug set_bp 0xA69B {[peek 0xF241] == 56 && [peek 0xE2DA] == 2} m2r_life
    foreach {n a b} $::m2r_cp {
        set ::m2r_cc($n) 0
        set ::m2r_ct($n) -
        debug set_bp $a "\[peek 0xF241\] == $b" "m2r_hit $n"
    }
    # D4: the 2 key held from x_game_init's entry (FAR2, A198h; msx/gameinit_far.asm reads it there) for 1 s; the
    # front's end (v9b_fend, FAR30) and x_game_init's times written to DIR/d4time.txt
    if {$::m2r_d4} {
        debug set_bp 0xA49F {[peek 0xF241] == 56 && ![info exists ::m2r_tf]} {set ::m2r_tf [machine_info time]}
        debug set_bp 0xA198 {[peek 0xF241] == 28 && ![info exists ::m2r_tg]} m2r_d4hit
    }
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
proc m2r_d4hit {} {
    set ::m2r_tg [machine_info time]
    keymatrixdown 0 0x04
    after time 1 {keymatrixup 0 0x04}
    set f [open [file join [file dirname $::m2r_cout] d4time.txt] a]
    puts $f [format "course %d v9b_fend %s x_game_init %s" $::m2r_cn [expr {[info exists ::m2r_tf] ? $::m2r_tf : -1}] $::m2r_tg]
    close $f
}
# map 2's lab courses with each new life's closing on map 2 dumped (m2r_life, every course): a new life, the game over
proc cr2_m2rlife {pre o done} { set ::m2r_d4 0; set ::m2r_q 0; set ::m2r_go 0; m2c_kind $pre $o $done M2L life $::CR1_G 41 200 }
proc cr2_m2rover {pre o done} { set ::m2r_d4 0; set ::m2r_q 0; set ::m2r_go 0; m2c_kind $pre $o $done M2O over $::CR1_G 41 200 }
# the poison build's course into round 2 by play (the builds' poison bank 255: tools/mkrom.py; m2r4, 253 before)
proc cr2_m2rpp {pre o done} { set ::m2a_poison 255; cr2_m2rpq $pre $o $done }
proc m2r_estart {} {
    set ::m2r_en 0
    set ::m2r_ed [file join [file dirname $::m2r_cout] [format "end%d" $::m2r_cn]]
    file mkdir $::m2r_ed
    set ::m2r_ef [open [file join $::m2r_ed state.txt] w]
    set ::m2r_eb [debug set_bp $::m2r_ivc {(([debug read ioports 0xA8] >> 2) & 3) != 0} m2r_df3]
}
proc m2r_df3 {} {
    set n $::m2r_en
    incr ::m2r_en
    puts $::m2r_ef [format "C %d %.4f map %d round %d score %02X%02X%02X%02X lives %d pc %04X sha %d r8 %02X" $n [machine_info time] \
        [peek 0xE2DA] [peek 0xE2DB] [peek 0xE444] [peek 0xE445] [peek 0xE446] [peek 0xE447] [peek 0xE0BF] [reg PC] [peek 0xF241] \
        [debug read {Sunrise GFX9000 regs} 8]]
    if {$n % 2 == 0} { rg_dump9_now [file join $::m2r_ed [format c%04d $n]] - $n }
    if {$n >= 600} { debug remove_bp $::m2r_eb; close $::m2r_ef }
}
