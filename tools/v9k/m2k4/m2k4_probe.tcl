# tools/v9k/m2k4/m2k4_probe.tcl (m2k4, 2026-12-13): map 2's stretch switches and the bottom blocks built ahead, over a
# whole course. In a m2clear session, after tools/v9k/m2k/m2k_hooks.tcl:
#   set ::m2k4_plog FILE; set ::m2k4_pa {STPC_LO STPC_HI BLK WD2H WD2X}; source this file
# (this build's addresses: m4_chk's writes of st_cur, FAR33's m4_blk entry, wadr2's wd2h and its return from FAR33).
# FILE gets one line an event, with the machine's time (tools/v9k/m2k4/m2k4_sw.py reads it beside k4i_pics.txt):
#   S st t        m4_chk wrote stretch st (a switch)      W hl t   scroll_w2 switched LOW's run to the slot at hl
#   B blk st t    m4_blk: bottom block blk built for st   C de t   wd2h: a bottom cell built (map 1's path), its slot
#   X de t        wd2h's return: DE as m3_cell left it (another pair's slot: a switch's flipped block built again)
# With ::m2k4_pp {NAME ADDR BANK ...} (BANK: the far bank at A000h, or -1 for page 0) also "NAME t" at each ADDR (a
# picture's parts: v9_pic's entry, hud_build's, hs_build's, obj_shots', sat_close's).
set ::m2k4_pon 1
proc m2k4_pl {s} {
    if {!$::m2k4_pon} return
    set f [open $::m2k4_plog a]; puts $f "$s [format %.6f [machine_info time]]"; close $f
}
proc m2k4_ps {} {
    if {$::wp_last_value == 255} return
    m2k4_pl "S $::wp_last_value"
}
proc m2k4_pw {} { m2k4_pl "W [format %04X [expr {$::wp_last_value | ([peek 0x043D] << 8)}]]" }
proc m2k4_p_on {} {
    lassign $::m2k4_pa lo hi blk wd wx
    debug set_watchpoint write_mem 0x17BA "\[reg pc\] >= $lo && \[reg pc\] < $hi" m2k4_ps
    debug set_watchpoint write_mem 0x043C {} m2k4_pw
    debug set_bp $blk {[peek 0xF241] == 0x3B} {m2k4_pl "B [reg b] [reg c]"}
    debug set_bp $wd {} {m2k4_pl "C [format %04X [reg de]]"}
    debug set_bp $wx {} {m2k4_pl "X [format %04X [reg de]]"}
    if {[info exists ::m2k4_pp]} {
        foreach {n a b} $::m2k4_pp {
            if {$b < 0} { debug set_bp $a {} [list m2k4_pl $n] } else { debug set_bp $a "\[peek 0xF241\] == $b" [list m2k4_pl $n] }
        }
    }
}
if {[info procs m2k4_arm0] eq ""} { rename m2k_arm m2k4_arm0 }
proc m2k_arm {} { m2k4_arm0; m2k4_p_on }
