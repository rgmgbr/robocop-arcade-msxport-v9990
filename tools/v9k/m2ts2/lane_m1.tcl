# tools/v9k/m2ts2/lane_m1.tcl (m2ts2, 2026-12-14; m2ts.s tools/v9k/m2ts/lane_m1.tcl): map 1's checks on one build:
# KRGF, TLC, TLE, I, IS, tloff, the map 2 lab (lab2: the positive control of the run counts), the poison build's lab2,
# IS and TLE, then the base build's TLC and TLE (their dumps against this build's, picture for picture).
# Before sourcing: ::p3_n (the build's prefix), ::p3_np (its poison build's prefix), ::p3_b (the base's prefix), ::p3_o
# (the map 1 runs' folder, a trailing /), ::p3_z (the poison runs' parent folder, a trailing /), ::p3_bo (the base runs'
# folder, a trailing /). m2a_watch's maps by page into ${::p3_o}maps.txt; the run counts of m2ts's changed routines
# (FAR34's fl_key, fl_tfree, fl_tseti, fl_tsn, fl_tset: their addresses from ::p3_n's far34 labels) into
# ${::p3_o}cov.txt (m2h_cov) and ${::p3_o}tfcov.txt (tools/v9k/m2tf/tf_cov.tcl: each one's first run and ED-209's death).
if {[info exists ::p3_m1s2_on]} return
set ::p3_m1s2_on 1
set T [file dirname [file dirname [file normalize [info script]]]]
source $T/v9quiet.tcl
source $T/m2a/m2a_tl.tcl; source $T/m2a/m2a_watch.tcl; source $T/m2r/m2r_pl.tcl; source $T/m2r2/m2r2_pl.tcl; source $T/m2r3/m2r3_pl.tcl; source $T/m2r4/m2r4_pl.tcl
source $T/m2h/m2h_cov.tcl
source $T/m2tf/tf_cov.tcl
source $T/m2ts/ts_pl.tcl
set ::m2h_cp {}
set ::tf_cp {}
foreach n {m2s_arm m2s_tick m2s_send m2_hud m2_sh0 fl_hook fl_rs flr0 fl_key fl_tfree fl_tseti fl_tsn fl_tset} {
    set a [ts_lab $::p3_n.far34.labels $n]
    lappend ::m2h_cp $n $a 2 60
    lappend ::tf_cp $n $a 60
}
set N $::p3_n
set NP $::p3_np
set O $::p3_o
set Z $::p3_z
set B $::p3_b
set BO $::p3_bo
set ::m2r_d4 0
set ::m2r4_edph 0xD663
set ::m2r4_btv 0xAC2F
m2r2_cp $N.far34.labels $N.far30.labels
m2r3_cp [list $N.far34.labels 60 {m2_comp m2_vpon m2_hud m2hu0 m2h_cell m2h_spr m2_btv m2_bcmp m2_bseal m2bo4 m2bo9} $N.far30.labels 56 {m2x_vp} $N.far15.labels 41 {x_bt_over q15_bto4 bto_no x_bt_entry}]
m2a_watch_on ${O}maps.txt 253
m2r_cov_on ${O}covr.txt
m2h_cov_on ${O}cov.txt
tf_cov_on ${O}tfcov.txt
m2r3_vqon [file dirname $N]/vq_[file tail $N]
cr2_seq [list [list krgf $N $O] [list tlc $N $O] [list tle $N $O] [list idle $N $O] [list idles $N $O] [list tloff $N $O] [list lab2 $N ${O}g2/] [list lab2 $NP ${Z}fzg/] [list idles $NP ${Z}fzs/] [list tle $NP ${Z}fzt/] [list tlc $B $BO] [list tle $B $BO]] ${O}lane.done
