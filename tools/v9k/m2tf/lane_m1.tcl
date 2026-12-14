# tools/v9k/m2tf/lane_m1.tcl (m2tf, 2026-12-14; m2pf3's tools/v9k/m2pf3/lane_m1.tcl): map 1's checks on one build:
# KRGF, TLC, TLE, I, IS, tloff, the map 2 lab (lab2: the positive control of the run counts), the poison build's lab2,
# IS and TLE, then the base build's TLC and TLE (their dumps against this build's, picture for picture).
# Before sourcing: ::p3_n (the build's prefix), ::p3_np (its poison build's prefix), ::p3_b (the base's prefix), ::p3_o
# (the map 1 runs' folder, a trailing /), ::p3_z (the poison runs' parent folder, a trailing /), ::p3_bo (the base runs'
# folder, a trailing /). m2a_watch's maps by page into ${::p3_o}maps.txt; the run counts of m2tf's changed routines
# (FAR8's vn_dstep, vds_f, vds_s; FAR33's d3_scl2, ds_sol, vv_front, vv_part) into ${::p3_o}cov.txt (m2h_cov) and
# ${::p3_o}tfcov.txt (tools/v9k/m2tf/tf_cov.tcl: each one's first run and ED-209's death on map 1).
if {[info exists ::p3_m1_on]} return
set ::p3_m1_on 1
set T [file dirname [file dirname [file normalize [info script]]]]
source $T/v9quiet.tcl
source $T/m2a/m2a_tl.tcl; source $T/m2a/m2a_watch.tcl; source $T/m2r/m2r_pl.tcl; source $T/m2r2/m2r2_pl.tcl; source $T/m2r3/m2r3_pl.tcl; source $T/m2r4/m2r4_pl.tcl
source $T/m2h/m2h_cov.tcl
source $T/m2tf/tf_cov.tcl
set ::m2h_cp {
  vn_dstep 0xB1E4 2 34
  vds_f 0xB234 2 34
  vds_s 0xB263 2 34
  d3_scl2 0xB431 2 59
  ds_sol 0xB558 2 59
  vv_front 0xBD95 2 59
  vv_part 0xBE13 2 59
}
set ::tf_cp {vn_dstep 0xB1E4 34 vds_f 0xB234 34 vds_s 0xB263 34 d3_scl2 0xB431 59 ds_sol 0xB558 59 vv_front 0xBD95 59 vv_part 0xBE13 59}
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
