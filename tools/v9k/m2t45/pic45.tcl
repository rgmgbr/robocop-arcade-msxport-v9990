# tools/v9k/m2t45/pic45.tcl (m2t45, 2026-12-14): tools/v9k/m2pf3/lane_pic.tcl with this build's FAR33 sites (main
# 12f7514: vv_spr BDABh, its two calls of M2OS+3 return at BDC7h and BDCEh; d3_scl2's call of it returns at B473h),
# read from the build's far33.bin and labels. m2pf3's header follows.
# tools/v9k/m2pf3/lane_pic.tcl (m2pf3, 2026-12-14; m2k5's m2k5_lanepic.tcl): dumps of each picture's own frame, closed
# on map 2 at a tick of ::m2k5_spk_t (spkNNNNN, asked when the blank shows it; the true raster's palette writes of
# m2j4_lab.tcl); nothing else queued.
# Before sourcing: ::p3_items {{kind prefix outdir/}} (one course a session: m2k_hooks' counters are the session's);
# ::p3_ref (the build's prefix: its labels); ::p3_done; ::m2k5_spk_t (the ticks). m2k4's switch probe into OUTDIR/probe.txt (::m2k4_pa: FAR33's and page 0's PCs, as m2k5's).
set T [file dirname [file dirname [file normalize [info script]]]]
source $T/m2c/m2c_pilot.tcl
set ::m2k_sck {0x0F19 0x0F6C}
set ::m2k_every 1000000
set ::m2k_out [lindex [lindex $::p3_items 0] 2]d/
source $T/m2k/m2k_hooks.tcl
set ::m2k_cams {}
set ::m2k_ss {}
proc m2k_cutwp {} {}
proc m2k_fl {} {}
set ::m2i_at {0x0AA7 0x0A52 0x0590}; set ::m2i_gon 0x2BE0; set ::m2i_late {0xB473 59}
source $T/m2i/m2i_obj.tcl
# ::p3_vv: vv_spr's two returns from M2OS+3 (FAR33; 0xBDBE 0xBDC5 on main's 9e64d70, + 7 from m2pf3's vs9 guard)
if {![info exists ::p3_vv]} { set ::p3_vv {0xBDC7 0xBDCE} }
if {[info procs m2k5_arm1] eq ""} { rename m2k_arm m2k5_arm1 }
proc m2k_arm {} {
    m2k5_arm1
    foreach a $::p3_vv { debug set_bp $a {[peek 0xF241] == 59} m2i_osr }
    set ::p3_want -1
    set ::p3_last -1
    debug set_watchpoint write_mem 0x3900 {} p3_ready
    debug set_watchpoint write_mem 0x3906 {} p3_shown
}
# (m2pf3) the dump is asked when v9_pic marks the picture ready (v9_ready 1, msx/v9k/v9r.asm v9_pic's end), not at its
# close (sat_close's entry): rg_dump9 takes the frame after the next VI, and a VI between sat_close's entry and the
# ready mark (sat_close, ce_wait) left the older picture on the screen (m2pf3: base's tick 307, closed 53.9508, taken
# 53.9514, held tick 306's picture). "spk n N t T npic P" at the close, "ready n N t T" at the mark, "shown n N t T"
# when the blank has applied it (v9_shown written): the dump's time (its .v9 file) is that VI's exit.
if {[info procs p3_close0] eq ""} { rename m2i_close p3_close0 }
set ::p3_want -1
set ::p3_last -1
proc m2i_close {} {
    p3_close0
    if {[peek 0xE2DA] != 2 || [lsearch -exact $::m2k5_spk_t $::m2k_n] < 0} return
    m2k_put "spk n $::m2k_n t [format %.4f [machine_info time]] npic [k4f_w16 0x3902]"
    set ::p3_want $::m2k_n
}
proc p3_ready {} {
    if {($::wp_last_value & 255) != 1 || $::p3_want < 0} return
    m2k_put "ready n $::p3_want t [format %.6f [machine_info time]]"
    m2k_dump spk[format %05d $::p3_want]
    set ::p3_last $::p3_want
    set ::p3_want -1
}
proc p3_shown {} {
    if {$::p3_last < 0} return
    m2k_put "shown n $::p3_last t [format %.6f [machine_info time]]"
    set ::p3_last -1
}
set ::m2j4_nfl 0
source $T/m2j3/m2j3_lab.tcl
source $T/m2j4/m2j4_lab.tcl
set ::m2k4_pa {0xAC0C 0xAD9E 0xADF4 0x1724 0x172E}
set ::m2k4_plog [lindex [lindex $::p3_items 0] 2]probe.txt
source $T/m2k4/m2k4_probe.tcl
set ::m2j3_pre $::p3_ref
file mkdir $::m2k_out
m2a_watch_on [lindex [lindex $::p3_items 0] 2]maps.txt -1
cr2_seq $::p3_items $::p3_done
