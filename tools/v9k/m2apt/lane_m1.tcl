# tools/v9k/m2apt/lane_m1.tcl (m2apt, 2026-12-18): tools/v9k/m2s16/lane_m1.tcl (nb1's map 1 lane: KRGF, TLC, TLE, I, IS) with the
# coverage also of m2apt's map 2 code: FAR24's g_apt (its look), g2_cy (g2_gate's end), gbk_m2a and gbk_m2b (g_bkf's
# map 2 parts), FAR8's vb_apt (map 2's tick), and ::apt_m1_more's {labels-file bank names} (the doorway rule's FAR6
# tos_m2 when the build has it). Before sourcing:
# ::s16m_pre, ::s16m_out, ::apt_m1_more ({} or the spec).
if {[info exists ::apt_m1_on]} return
set ::apt_m1_on 1
set C /Users/rodrigogarcia/msxports-work/v9k/main/tools/v9k
source $C/m2a/m2a_tl.tcl; source $C/m2a/m2a_watch.tcl; source $C/m2r/m2r_pl.tcl; source $C/m2r2/m2r2_pl.tcl
source /Users/rodrigogarcia/msxports-work/v9k/m2j_runs/m1/cp.tcl
set N $::s16m_pre
set O $::s16m_out
file mkdir $O
m2r2_cp $N.far34.labels $N.far30.labels
m2r3_cp [list $N.far8.labels 34 {x_vb_tick vt_set vts_go vn_init vn_want vb_apt} $N.far33.labels 59 {vv_hook vv_front vs7 vr0 ds16} \
    $N.far24.labels 50 {s16_sol g_bkf g2_psy g_apt g2_cy gbk_m2a gbk_m2b} {*}$::apt_m1_more]
m2a_watch_on ${O}maps.txt -1
m2r_cov_on ${O}cov.txt
cr2_seq [list [list krgf $N $O] [list tlc $N $O] [list tle $N $O] [list idle $N $O] [list idles $N $O]] ${O}lane.done
