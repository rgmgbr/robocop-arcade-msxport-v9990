# tools/v9k/m2van/lane_m1.tcl (m2van, 2026-12-17): m2s16's map 1 lane (tools/v9k/m2s16/lane_m1.tcl) on m2van's build
# ::s16m_pre, the map 1 courses only (KRGF, TLC, TLE, I, IS), with the coverage also of m2van's new code: FAR24's g2_kid
# and gk_p1 (the van's passengers' wait, msx/v9k/v9gate.asm): their first hit must come after map 2's m2_open, or none.
if {[info exists ::m2van_m1_on]} return
set ::m2van_m1_on 1
set C /Users/rodrigogarcia/msxports-work/v9k/main/tools/v9k
source $C/m2a/m2a_tl.tcl; source $C/m2a/m2a_watch.tcl; source $C/m2r/m2r_pl.tcl; source $C/m2r2/m2r2_pl.tcl
source /Users/rodrigogarcia/msxports-work/v9k/m2j_runs/m1/cp.tcl
set N $::s16m_pre
set O $::s16m_out
file mkdir $O
m2r2_cp $N.far34.labels $N.far30.labels
m2r3_cp [list $N.far8.labels 34 {x_vb_tick vt_set vts_go vn_init vn_want} $N.far33.labels 59 {vv_hook vv_front vs7 vr0 ds16} \
    $N.far24.labels 50 {s16_sol g_bkf g2_psy g2_kid gk_p1}]
m2a_watch_on ${O}maps.txt -1
m2r_cov_on ${O}cov.txt
cr2_seq [list [list krgf $N $O] [list tlc $N $O] [list tle $N $O] [list idle $N $O] [list idles $N $O]] ${O}lane.done
