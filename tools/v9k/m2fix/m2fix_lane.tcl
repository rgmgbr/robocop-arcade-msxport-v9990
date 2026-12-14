# tools/v9k/m2fix/m2fix_lane.tcl (m2fix, 2026-12-14): m2v46's paths on m2fix's build, with every frame of the events
# dumped. One cr2_seq session (lane a), fresh machines with random power-on RAM (m2v46's courses, unchanged):
#   fxclrd, fxclrds: D4's start (the 2 key) + m2c's clear pilot on the FS-A1GT and the FS-A1ST (CLRD, CLRDS): map 2's
#     end. At fl_go with st_map 2: "ecl" every 0.0164 s for 75 dumps (STAGE CLEAR and the closing: suspect 3), then
#     from 1.2 s "endf" every 0.0164 s for 250 dumps (the end text: fault 2).
#   fxgo, fxgs: by play (M2GO, M2GS: the keys muted from fl_go, the energy at 1 every 5 s on map 2): with ::v46_red 1,
#     m2v46's 14 frames in a row from fl_go + 3.9 s ("red": fault 1); "ie": 12 frames in a row from flg1 (round 2's
#     intro's end: the display off, the store's keys into T); "ie2": 8 frames in a row from fl_go + 6.55 s (the frames
#     before flg1); "ovf": every 0.0164 s for 110 dumps from m2_over + 1.1 s
#     (suspect 4).
# Before sourcing: ::v46_n (the D4 build's prefix), ::v46_o (the runs' folder, a trailing /), ::fx_list (the courses,
# {kind pre o} as cr2_seq takes them). The done file: ${::v46_o}fx.done. Session s1 ran CLRD and CLRDS first: m2c's pilot
# kept the energy into M2GO and M2GS (no death on map 2), so s2 ran M2GO and M2GS alone in a fresh openMSX.
set C3 [file dirname [file dirname [file normalize [info script]]]]
set ::v46_list {}
source $C3/m2v46/m2v46_lane.tcl
set ::v46_o2 $::v46_o
set ::v46_list2 {}
source $C3/m2v46/m2v46_lane2.tcl
# flg1 as a site (m2r_hit): round 2's intro's end
set h [open $::v46_n.far34.labels]
set t [read $h]
close $h
if {[regexp -line {^flg1:\s+equ \$([0-9a-fA-F]+)} $t -> a]} { lappend ::m2r_cp flg1 0x$a 60 }
if {[info procs fx_ev1] eq ""} {
    rename v46_ev fx_ev1
    proc v46_ev {n} {
        fx_ev1 $n
        if {$n eq "fl_go" && [peek 0xE2DA] == 2 && ![info exists ::v46_e(fxend)]} {
            set ::v46_e(fxend) 1
            v46_ser ecl 75 0.0164
            after time 1.2 {v46_ser endf 250 0.0164}
        }
        if {$n eq "flg1" && ![info exists ::v46_e(ie)]} { set ::v46_e(ie) 1; v46_mark ie; v46_fr ie 12 }
        if {$n eq "fl_go" && [peek 0xE2DA] != 2 && ![info exists ::v46_e(ie2)]} { set ::v46_e(ie2) 1; after time 6.55 {v46_fr ie2 8} }
        if {$n eq "m2_over" && ![info exists ::v46_e(ovf)]} { set ::v46_e(ovf) 1; after time 1.1 {v46_ser ovf 110 0.0164} }
    }
}
# the courses, shorter than m2v46's (map 2's end and the entry by 260 s; the game over by 200 s)
proc cr2_fxclrd {pre o done} { v46_go $o CLRD; set ::v46_red 0; set ::v46_xt 0; set ::m2r_d4 0; set ::m2r_q 0; set ::m2r_go 0; m2c_kind $pre $o $done CLRD clear $::CR1_G 41 260 }
proc cr2_fxclrds {pre o done} { v46_go $o CLRDS; set ::v46_red 0; set ::v46_xt 0; set ::m2r_d4 0; set ::m2r_q 0; set ::m2r_go 0; m2c_kind $pre $o $done CLRDS clear $::CR1_S 43 260 }
proc cr2_fxgo {pre o done} { v46_go $o M2GO; set ::v46_red 1; set ::m2r_d4 0; set ::m2r_q 1; set ::m2r_go 1; cr5_kr1 $pre $o $done M2GO $::CR1_G 41 200 0 1 }
proc cr2_fxgs {pre o done} { v46_go $o M2GS; unset -nocomplain ::m2r2_on; set ::v46_red 1; set ::m2r_d4 0; set ::m2r_q 1; set ::m2r_go 1; cr5_kr1 $pre $o $done M2GS $::CR1_S 41 200 0 1 }
cr2_seq $::fx_list ${::v46_o}fx.done
