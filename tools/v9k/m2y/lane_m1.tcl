# tools/v9k/m2y/lane_m1.tcl (m2y, 2026-12-13; m2pf2's lane_m1.tcl): map 1's courses on m2y's build (W/m2y_runs/f1) with
# the mapper watch, the run counts of m2y's sites (tools/v9k/m2y/m2y_sites.tcl) and the clear's write watch
# (tools/v9k/m2y/m2y_clr.tcl): KRGF, TLC, TLE, I, IS, then map 2's lab2 (the positive control), the poison build's lab2,
# IS and TLE, and KRGF and TLE on the FS-A1ST (KRGS, TLES: the clear's watch only).
if {[info exists ::m2y_m1_on]} return
set ::m2y_m1_on 1
set T /Users/rodrigogarcia/msxports-work/v9k/m2y/tools/v9k
source $T/v9quiet.tcl
source $T/m2a/m2a_tl.tcl; source $T/m2a/m2a_watch.tcl; source $T/m2r/m2r_pl.tcl; source $T/m2r2/m2r2_pl.tcl; source $T/m2r3/m2r3_pl.tcl; source $T/m2r4/m2r4_pl.tcl
source $T/m2h/m2h_cov.tcl; source $T/m2y/m2y_sites.tcl; source $T/m2y/m2y_clr.tcl
proc cr2_krgs {pre o done} { cr5_kr1 $pre $o $done KRGS $::CR1_S 43 400 0 1 }
proc cr2_tles {pre o done} {
    set g $::CR1_G
    set ::CR1_G $::CR1_S
    set ::tl_cad 1; set ::tl_kr 1; set ::tl_dfrom 50; set ::tl_dto 6000; set ::tl_pfrom 400
    tl_go $pre $o $done TLES 245
    set ::CR1_G $g
}
set W /Users/rodrigogarcia/msxports-work/v9k
set N $W/m2y_runs/f1/game_v9k_test44
set NP $W/m2y_runs/fz/game_v9k_test44_poison
set O $W/m2y_runs/m1/
set Z $W/m2y_runs/
file mkdir $O
set ::m2r_d4 0
set ::m2r4_edph 0xD663
set ::m2r4_btv 0xAC2F
m2r2_cp $N.far34.labels $N.far30.labels
m2r3_cp [list $N.far34.labels 60 {m2_comp m2_vpon m2_hud m2hu0 m2h_cell m2h_spr m2_btv m2_bcmp m2_bseal m2bo4 m2bo9} $N.far30.labels 56 {m2x_vp} $N.far15.labels 41 {x_bt_over q15_bto4 bto_no x_bt_entry}]
m2a_watch_on ${O}maps.txt 253
m2r_cov_on ${O}covr.txt
m2h_cov_on ${O}cov.txt
m2y_clr_on ${O}clr.txt $N
m2r3_vqon $W/m2y_runs/f1/vq_game_v9k_test44
cr2_seq [list [list krgf $N $O] [list tlc $N $O] [list tle $N $O] [list idle $N $O] [list idles $N $O] [list tloff $N $O] [list lab2 $N ${O}g2/] [list lab2 $NP ${Z}fzg/] [list idles $NP ${Z}fzs/] [list tle $NP ${Z}fzt/] [list krgs $N $O] [list tles $N $O]] ${O}lane.done
