# tools/v9k/m2k5/m2k5_lanepic.tcl (m2k5, 2026-12-13): a lane whose dumps are each picture's own (items 2 and 3).
#   set ::m2k5_pre PRE (a build's prefix); set ::m2k5_out OUT/ (OUT/d/ the dumps); set ::m2k5_vv {LO HI} (vv_spr's
#   two call returns on that build: m2k5's 0xBDCA 0xBDD1, main's and m2h4's 0xBDA4 0xBDAB); source this file
# The m2clear course on the session's machine (m2c's cr2_seq) with only tools/v9k/m2k5/m2k5_spk.tcl's and
# m2k5_sfl.tcl's dumps: m2k_hooks' own (cams, s, p, cuts, flashes, stretches), m2k5_top's and m2j4_lab's solids' frames
# are off, so no dump is queued before a picture's own (rg_dump9 serves its requests one a frame, in order).
set T [file dirname [file dirname [info script]]]
source $T/m2c/m2c_pilot.tcl
set ::m2k_out $::m2k5_out/d/
set ::m2k_sck {0x0F19 0x0F6C}
set ::m2k_every 1000000
source $T/m2k/m2k_hooks.tcl
set ::m2k_cams {}
set ::m2k_ss {}
proc m2k_cutwp {} {}
proc m2k_fl {} {}
set ::m2i_at {0x0AA7 0x0A52 0x0590}; set ::m2i_gon 0x2BE0; set ::m2i_late {0xB476 59}
source $T/m2i/m2i_obj.tcl
if {[info procs m2k5_arm1] eq ""} { rename m2k_arm m2k5_arm1 }
proc m2k_arm {} {
    m2k5_arm1
    debug set_bp [lindex $::m2k5_vv 0] {[peek 0xF241] == 59} m2i_osr
    debug set_bp [lindex $::m2k5_vv 1] {[peek 0xF241] == 59} m2i_osr
}
source $T/m2k5/m2k5_spk.tcl
source $T/m2k5/m2k5_sfl.tcl
set ::m2j4_nfl 0
source $T/m2j3/m2j3_lab.tcl
source $T/m2j4/m2j4_lab.tcl
m2a_watch_on $::m2k5_out/maps.txt -1
cr2_seq [list [list m2clear $::m2k5_pre $::m2k5_out/]] $::m2k5_out/lane.done
