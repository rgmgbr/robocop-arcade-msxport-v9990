# tools/v9k/m2k/m2k_hooks.tcl (m2k, 2026-12-13): map 2's colour captures on a m2clear course. In a session, after
# tools/v9k/m2c/m2c_pilot.tcl:  set ::m2k_out OUT/;  source this file;  cr2_seq [list [list m2clear PRE OUT/]] DONE
# rg_dump9 dumps (tools/openmsx_game.tcl: one whole V9990 frame, the bands' palettes) of round 2 into ::m2k_out:
#   camN   the first tick whose camxw >= N (262 495 768: m2g's places, beside MAME m2n)
#   sN     the first tick whose course s = camxw + camyw - 548 >= N (800 1180: past the cuts at 768 and 1144)
#   pNNNNN every 50th tick of round 2 (NNNNN: the round's tick, m2c's n)
#   cutK_J four frames in a row from the picture whose scn_check changed the scene (scn_pend written non-zero by
#          scn_check, msx/v9k/v9ovf.asm: the frames before the blank that applies it, and after)
#   flK_J  three frames in a row from a picture that drew a flashing bank-1 piece (pic_rec at mp_b14 with the piece
#          word's bits 13 and 14: (A & 6) == 6 after its four rlca), at most 4, 40 ticks apart
#   stK_J  (m2k3, with ::m2k3_stpc {LO HI}: scn_chk2's PCs) four frames in a row from the picture whose scn_chk2 set a new
#          stretch (st_cur, M2K3V 17BAh: its LOW run and the bottom blocks' cells change at the blank that shows it)
#   (m2k3) ::m2k_every: the pNNNNN dumps' spacing in ticks (default 50); ::m2k3_stj: the stK_J frames (default 4)
# OUT/m2k_dumps.txt: "dump NAME n N t T camxw X camyw Y cam_y C s S scn K slots TT:x:y ..." (the live characters of
# m2c's blocks at the request: type, world x, y).
if {![info exists ::m2k_out]} { set ::m2k_out ./ }
if {![info exists ::m2k_sck]} { set ::m2k_sck {0x0E3F 0x0ECF} }   ;# (m2k2) scn_check's PCs (m2k's build; m2k2's: 0x0F19 0x0F6C)
set ::m2k_cams {262 495 768}
set ::m2k_ss {800 1180}
set ::m2k_n 0
set ::m2k_s 0
set ::m2k_cut 0
set ::m2k_fln 0
if {![info exists ::m2k_every]} { set ::m2k_every 50 }
if {![info exists ::m2k3_stj]} { set ::m2k3_stj 4 }
set ::m2k3_st -1
set ::m2k3_stn 0
set ::m2k_flt -100
set ::m2k_scn -1
proc m2k_put {line} { set f [open ${::m2k_out}m2k_dumps.txt a]; puts $f $line; close $f }
proc m2k_slots {} {
    set r {}
    foreach b [m2c_blocks] {
        if {[peek $b] == 0 || [peek [expr {$b + 0x14}]] != 0} continue
        lappend r [format "%02X:%d:%d" [peek [expr {$b + 1}]] [m2c_w [expr {$b + 2}]] [m2c_w [expr {$b + 4}]]]
    }
    return $r
}
proc m2k_dump {name} {
    rg_dump9 ${::m2k_out}$name - $::m2k_n
    m2k_put "dump $name n $::m2k_n t [format %.4f [machine_info time]] camxw [k4f_w16 0x3911] camyw [k4f_w16 0x3913] cam_y [k4f_w16 0xE8DC] s $::m2k_s scn [peek 0x3947] slots [m2k_slots]"
}
proc m2k_hook {} {
    if {![info exists ::m2a_lab2t] || [peek $::rg_label(st_map)] != 2} return
    incr ::m2k_n
    set cx [k4f_w16 0x3911]
    set ::m2k_s [expr {$cx + [k4f_w16 0x3913] - 548}]
    if {[llength $::m2k_cams] && $cx >= [lindex $::m2k_cams 0]} {
        m2k_dump cam[lindex $::m2k_cams 0]
        set ::m2k_cams [lrange $::m2k_cams 1 end]
    } elseif {[llength $::m2k_ss] && $::m2k_s >= [lindex $::m2k_ss 0]} {
        m2k_dump s[lindex $::m2k_ss 0]
        set ::m2k_ss [lrange $::m2k_ss 1 end]
    } elseif {$::m2k_n % $::m2k_every == 0} {
        m2k_dump p[format %05d $::m2k_n]
    }
}
proc m2k_cutwp {} {
    if {$::m2k_n == 0 || $::wp_last_value == 0} return
    set k [peek 0x3947]
    if {$k == $::m2k_scn} return
    set ::m2k_scn $k
    incr ::m2k_cut
    m2k_put "cut $::m2k_cut n $::m2k_n scn_cur $k scn_pend $::wp_last_value t [format %.6f [machine_info time]]"
    foreach j {0 1 2 3} { m2k_dump cut${::m2k_cut}_$j }
}
proc m2k_fl {} {
    if {$::m2k_n == 0 || $::m2k_fln >= 4 || $::m2k_n - $::m2k_flt < 40} return
    incr ::m2k_fln
    set ::m2k_flt $::m2k_n
    m2k_put "flash $::m2k_fln n $::m2k_n a [format %02X [reg a]]"
    foreach j {0 1 2} { m2k_dump fl${::m2k_fln}_$j }
}
proc m2k3_stwp {} {
    if {$::m2k_n == 0} return
    set v $::wp_last_value
    if {$v == $::m2k3_st || $v == 255} { set ::m2k3_st $v; return }
    set ::m2k3_st $v
    incr ::m2k3_stn
    m2k_put "stretch $::m2k3_stn n $::m2k_n st $v t [format %.6f [machine_info time]]"
    for {set j 0} {$j < $::m2k3_stj} {incr j} { m2k_dump st${::m2k3_stn}_$j }
}
proc m2k_arm {} {
    if {[info exists ::m2k3_stpc]} {
        set ::m2k3_st [peek 0x17BA]
        debug set_watchpoint write_mem 0x17BA "\[reg pc\] >= [lindex $::m2k3_stpc 0] && \[reg pc\] < [lindex $::m2k3_stpc 1]" m2k3_stwp
    }
    set ::m2k_scn [peek 0x3947]
    debug set_watchpoint write_mem 0x3948 "\[reg pc\] >= [lindex $::m2k_sck 0] && \[reg pc\] < [lindex $::m2k_sck 1]" m2k_cutwp
    debug set_bp 0x0933 {([reg a] & 6) == 6 && [peek 0x0933] == 0xE6} m2k_fl
}
if {[info procs m2k_tick0] eq ""} { rename m2c_tick m2k_tick0 }
proc m2c_tick {} { m2k_tick0; if {$::m2k_n == 0 && [info exists ::m2a_lab2t] && [peek $::rg_label(st_map)] == 2} { m2k_arm }; m2k_hook }
