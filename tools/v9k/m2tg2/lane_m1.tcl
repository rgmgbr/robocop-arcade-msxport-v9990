# tools/v9k/m2tg2/lane_m1.tcl (m2tg2, 2026-12-14; m2tg's tools/v9k/m2tg/lane_m1.tcl on main's FAR33, m2tf's +2 from ds_vvs, and with FAR8's vt_xs2c counted; m2tg's from m2pf3's with its run counts): map 1's checks on one build: KRGF,
# TLC, TLE, I, IS, the map 2 lab (lab2: the positive control of the run counts) and the poison build's lab2, IS and TLE.
# Before sourcing: ::p3_n (the build's prefix), ::p3_np (its poison build's prefix), ::p3_o (the map 1 runs' folder, a
# trailing /), ::p3_z (the poison runs' parent folder, a trailing /). m2a_watch's maps by page into ${::p3_o}maps.txt, the
# run counts of the changed routines (m2pf3's FAR33 vs9 on, m2tg's FAR24 g2_* and FAR8 entries) into ${::p3_o}covr.txt and cov.txt.
if {[info exists ::p3_m1g2_on]} return
set ::p3_m1g2_on 1
set T [file dirname [file dirname [file normalize [info script]]]]
source $T/v9quiet.tcl
source $T/m2a/m2a_tl.tcl; source $T/m2a/m2a_watch.tcl; source $T/m2r/m2r_pl.tcl; source $T/m2r2/m2r2_pl.tcl; source $T/m2r3/m2r3_pl.tcl; source $T/m2r4/m2r4_pl.tcl
source $T/m2h/m2h_cov.tcl
# (m2pf3) the routines the vs9 guard moved or changed (FAR33, bank 59 at A000h): their run counts by course
set ::m2h_cp {
  vs9 0xBCEE 2 59
  vr0 0xBCFD 2 59
  vv_front 0xBD95 2 59
  vv_spr 0xBDAB 2 59
}
set N $::p3_n
set NP $::p3_np
set O $::p3_o
set Z $::p3_z
set ::m2r_d4 0
set ::m2r4_edph 0xD663
set ::m2r4_btv 0xAC2F
m2r2_cp $N.far34.labels $N.far30.labels
# (m2tg) the gate's changed and new routines (FAR24, bank 50: v9g_gate's no-gate path at v9g_gate+5, map 2's g2_*) and
# FAR8's (bank 34: its jump table, the van's entries, vt_set and vt_xs2): 0 on map 1 before its clear, > 0 on lab2
m2r3_cp [list $N.far24.labels 50 {v9g_gate+5 g2_gate g2_go g2_drop g2_dr} $N.far8.labels 34 {j_vb_tick j_vb_feed j_van_wo x_vb_tick x_vb_feed x_vb_run vt_set vt_xs2 vt_xs2c}]
m2r3_cp [list $N.far34.labels 60 {m2_comp m2_vpon m2_hud m2hu0 m2h_cell m2h_spr m2_btv m2_bcmp m2_bseal m2bo4 m2bo9} $N.far30.labels 56 {m2x_vp} $N.far15.labels 41 {x_bt_over q15_bto4 bto_no x_bt_entry}]
m2a_watch_on ${O}maps.txt 253
m2r_cov_on ${O}covr.txt
m2h_cov_on ${O}cov.txt
m2r3_vqon [file dirname $N]/vq_[file tail $N]
cr2_seq [list [list krgf $N $O] [list tlc $N $O] [list tle $N $O] [list idle $N $O] [list idles $N $O] [list tloff $N $O] [list lab2 $N ${O}g2/] [list lab2 $NP ${Z}fzg/] [list idles $NP ${Z}fzs/] [list tle $NP ${Z}fzt/]] ${O}lane.done
