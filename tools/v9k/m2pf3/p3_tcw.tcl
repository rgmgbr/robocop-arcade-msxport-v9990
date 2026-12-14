# tools/v9k/m2pf3/p3_tcw.tcl (m2pf3, 2026-12-14): the van's RAM (tc_slot+64 on, msx/van.asm VN, msx/v9k/v9van.asm VV_REC)
# written by the tile cache's tc_get (msx/tiles.asm, the V9958's column job: m2pf2's finding), and every write of the
# van job's step VV_PH (tc_slot+114), its next composite VV_NC, the door's VV_DH, VV_DS
# and the smoke's vn_sm, vn_smt (msx/van.asm), into ::p3_tcw (a file): "w TIME n TICK pc PC a ADDR v VALUE". Source right after
# tools/v9k/m2pf3/lane_pic.tcl (its ::m2k_n, its m2k_arm); addresses from the build's labels (tc_slot D100h, tc_get 4B36h-4BA0h).
proc p3_tcw_w {tag} {
    puts $::p3_tcw_f "$tag [format %.6f [machine_info time]] n $::m2k_n pc [format %04X [reg PC]] a [format %04X $::wp_last_address] v [expr {$::wp_last_value & 255}]"
    flush $::p3_tcw_f
}
proc p3_tcw_on {} {
    if {![info exists ::p3_tcw_f]} { set ::p3_tcw_f [open $::p3_tcw w] }
    debug set_watchpoint write_mem {0xD140 0xD1FF} {[reg PC] >= 0x4B36 && [reg PC] < 0x4BA0} {p3_tcw_w tc}
    debug set_watchpoint write_mem 0xD172 {} {p3_tcw_w ph}
    debug set_watchpoint write_mem {0xD177 0xD178} {} {p3_tcw_w nc}
    debug set_watchpoint write_mem {0xD183 0xD184} {} {p3_tcw_w ds}
    debug set_watchpoint write_mem {0xD154 0xD155} {} {p3_tcw_w sm}
}
# armed with lane_pic.tcl's m2k_arm (map 2's first tick, after the course's machine switch)
if {[info procs p3_arm2] eq ""} { rename m2k_arm p3_arm2 }
proc m2k_arm {} { p3_arm2; p3_tcw_on }
