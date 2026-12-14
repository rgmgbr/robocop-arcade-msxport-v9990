# tools/v9k/m2t45/lane45.tcl (m2t45, 2026-12-14; m2ts2's lane_a1.tcl): test ROM 45's play checks on the exact file, in
# one cr2_seq session. Every course starts a fresh machine with random power-on RAM (v9run.tcl v9r_start: rg_ram_random).
# Before sourcing: ::t45_n (the sent ROM's prefix, a D4 build), ::t45_b (the same commit's TAG=45 build without D4),
# ::t45_o and ::t45_ob (their runs' folders, a trailing /), ::t45_list (the items; default below).
#   I, IS, IT: no key from the reset for 110 s (FS-A1GT + MoonSound, FS-A1ST + MoonSound, FS-A1GT alone);
#   TSD, TSDS: D4's start (the 2 key held from x_game_init's entry for 1 s), 70 s, GT and ST with the MoonSound;
#   TSG, TSS, TST, TSN: KRGF's course into round 2 by play, the texts typed whole, 172 s (GT + MoonSound, ST + MoonSound,
#     GT alone, ST alone: TSN is this step's kind);
#   TLC on both builds: map 1's course from power-on without the 2 key (the product's start on the D4 build);
#   KRGF, KRGS: by play from map 1 into map 2 as far as the course reaches, 400 s (GT and ST with the MoonSound).
if {[info exists ::t45_on]} return
set ::t45_on 1
set C [file dirname [file dirname [file normalize [info script]]]]
source $C/v9quiet.tcl
source $C/m2a/m2a_tl.tcl; source $C/m2a/m2a_watch.tcl; source $C/m2r/m2r_pl.tcl; source $C/m2r2/m2r2_pl.tcl; source $C/m2r3/m2r3_pl.tcl; source $C/m2r5/m2r5_pl.tcl
source $C/m2ts/ts_pl.tcl
proc cr2_m2tst {pre o done} { set ::m2r_d4 0; set ::m2r_q 1; set ::m2r_go 0; cr5_kr1 $pre $o $done TST $::CR1_T 41 172 0 1 }
proc cr2_m45tsn {pre o done} { set ::m2r_d4 0; set ::m2r_q 1; set ::m2r_go 0; cr5_kr1 $pre $o $done TSN Panasonic_FS-A1ST+gfx9000 41 172 0 1 }
proc cr2_krgs {pre o done} { set ::m2r_d4 0; set ::m2r_q 0; set ::m2r_go 0; cr5_kr1 $pre $o $done KRGS $::CR1_S 43 400 0 1 }
proc cr2_m45krgf {pre o done} { set ::m2r_d4 0; set ::m2r_q 0; set ::m2r_go 0; cr2_krgf $pre $o $done }
proc cr2_m45i {pre o done} { set ::m2r_d4 0; set ::m2r_q 0; set ::m2r_go 0; cr2_idle $pre $o $done }
proc cr2_m45is {pre o done} { set ::m2r_d4 0; set ::m2r_q 0; set ::m2r_go 0; cr2_idles $pre $o $done }
proc cr2_m45it {pre o done} { set ::m2r_d4 0; set ::m2r_q 0; set ::m2r_go 0; cr2_idlet $pre $o $done }
proc cr2_m45tlc {pre o done} { set ::m2r_d4 0; set ::m2r_q 0; set ::m2r_go 0; cr2_tlc $pre $o $done }
# IV, IVS: the idle path with a V9990 dump every 5 s (d005.0 .. d110.0: tools/v9k/v9sheet.py renders them), no key from
# the reset for 110 s, FS-A1GT and FS-A1ST with the MoonSound
proc t45_idlev {pre o done name machine} {
    set ::W [file dirname $o]
    set ::cr2_kr_on 0
    set ::m2r_d4 0; set ::m2r_q 0; set ::m2r_go 0
    set LB [cr1_rl $pre]
    file delete -force $done
    if {[info procs cr2_vend0] eq ""} { rename v9r_end cr2_vend0; proc v9r_end {} { cr2_vend } }
    set d {}
    for {set t 5} {$t <= 110} {incr t 5} { lappend d $t }
    k4g_chain [list [list ${o}$name "set ::k4m_var w; set ::k4m_from 0; unset -nocomplain ::k4f_walkend; k4f_run $LB $machine ${o}$name 41 112 idle {$d} {}"]] $done
}
proc cr2_m45iv {pre o done} { t45_idlev $pre $o $done IV $::CR1_G }
proc cr2_m45ivs {pre o done} { t45_idlev $pre $o $done IVS $::CR1_S }
set N $::t45_n
set B $::t45_b
set O $::t45_o
set OB $::t45_ob
file mkdir $O $OB
m2r2_cp $N.far34.labels $N.far30.labels
m2a_watch_on ${O}maps.txt -1
m2r_cov_on ${O}cov.txt
set ::ts_sfx 0x44C2
set ::ts_tk 0x41D8
ts_sites $N.far34.labels $N.far30.labels
lappend ::ts_x [list [ts_lab $N.far34.labels m2s_arm] 60 m2s_arm] [list [ts_lab $N.far34.labels m2st9] 60 m2st9]
ts_on ${O}ts.txt
if {![info exists ::t45_list]} {
    set ::t45_list [list [list m45i $N $O] [list m45is $N $O] [list m45it $N $O] [list m2tsd $N $O] [list m2tsds $N $O] \
        [list m2tsg $N $O] [list m2tss $N $O] [list m2tst $N $O] [list m45tsn $N $O] [list m45tlc $N $O] [list m45tlc $B $OB] \
        [list m45krgf $N $O] [list krgs $N $O]]
}
cr2_seq $::t45_list ${O}lane.done
