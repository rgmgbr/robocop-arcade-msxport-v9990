# tools/v9k/m2h/m2h_cov.tcl (m2h, 2026-12-13): the runtime half of m2h's zero-cost proof, for a cr2_seq session (sourced
# after the courses' own files), on the model of tools/v9k/m2e/m2e_probe.tcl m2e_vmap_on.
#   m2h_cov_on OUT  every machine made from then on (openMSX's `machine NAME`) counts the runs of each of m2h's hooks and
#                   tails (tools/v9k/m2h/m2h_zcost.py's classes hook and tail) and the overlay's new entries: on map 1's
#                   courses all must be 0. OUT: "course K MACHINE name N ... h2w {PC ...}", rewritten at each new machine and
#                   every 10 s; h2w: the PCs that wrote H2_BLK (C079h-C0A1h) on map 2 (st_map E2DAh 2): m2h's own only.
# Sites (game_v9k_test44 of m2h's build; kind 1: page 1, the cartridge's code: any slot but the BIOS's 0; 2: page 2 with
# the far bank B at A000h (sh_a, F241h); 3: RAM, no condition):
set ::m2h_cp {
  eux_h 0x6147 1 0   xst_h 0x6B4D 1 0   xs_psp 0x7FD6 1 0   xs_step 0x7FDF 1 0
  outm32 0xC30F 3 0  xs_loop2 0xC310 3 0  xs_turn2 0xC373 3 0  tk_now 0xC3BB 3 0  h_step 0xC3D1 3 0
  tyq_h4 0xA094 2 32 tyq_h3 0xA099 2 32 tkt_h1 0xA60A 2 32 tkt_h2 0xA660 2 32
  hq_put 0xBAA4 2 32 tyq_m2 0xBAB0 2 32 tqm_mv 0xBAE3 2 32 tk_first 0xBAFE 2 32 tk_hq 0xBB0D 2 32
  si_h 0xB3F6 2 33   vu_h 0xA456 2 34   vue_x 0xB2AD 2 34
}
proc m2h_cov_on {out} {
    set ::m2h_cout $out
    set ::m2h_cn 0
    set ::m2h_clab ""
    set ::m2h_cdone {}
    if {[lsearch -exact [trace info execution machine] {leave m2h_conm}] < 0} { trace add execution machine leave m2h_conm }
    if {![info exists ::m2h_ctick]} { set ::m2h_ctick 1; after realtime 10 m2h_ctk }
}
proc m2h_cblk {} {
    if {$::m2h_clab eq ""} { return "" }
    set t $::m2h_clab
    foreach {n a p b} $::m2h_cp { append t " $n $::m2h_cc($n)" }
    append t " h2w [lsort [dict keys $::m2h_wpc]]"
    return $t
}
proc m2h_cwrite {} {
    set f [open $::m2h_cout w]
    foreach b $::m2h_cdone { puts $f $b }
    set b [m2h_cblk]
    if {$b ne ""} { puts $f $b }
    close $f
}
proc m2h_ctk {} { catch m2h_cwrite; after realtime 10 m2h_ctk }
proc m2h_conm {cmd code result op} {
    if {[llength $cmd] < 2 || $code != 0} { return }
    set b [m2h_cblk]
    if {$b ne ""} { lappend ::m2h_cdone $b }
    incr ::m2h_cn
    set ::m2h_clab "course $::m2h_cn [lindex $cmd 1]"
    set ::m2h_wpc [dict create]
    debug set_watchpoint write_mem {0xC079 0xC0A1} {[peek 0xE2DA] == 2} {dict incr ::m2h_wpc [format %04X [reg PC]]}
    foreach {n a p b} $::m2h_cp {
        set ::m2h_cc($n) 0
        if {$p == 1} {
            debug set_bp $a {(([debug read ioports 0xA8] >> 2) & 3) != 0} "incr ::m2h_cc($n)"
        } elseif {$p == 2} {
            debug set_bp $a "\[peek 0xF241\] == $b" "incr ::m2h_cc($n)"
        } else {
            debug set_bp $a {} "incr ::m2h_cc($n)"
        }
    }
    catch m2h_cwrite
}
