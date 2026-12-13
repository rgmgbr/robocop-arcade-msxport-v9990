# tools/v9k/m2i/m2i_obj.tcl (m2i, 2026-12-13): each picture's characters on map 2, for tools/v9k/m2k/m2k_caps.py's
# palette and flash check (tools/v9k/m2i/m2i_objchk.py). Source it after tools/v9k/m2k/m2k_hooks.tcl, with ::m2i_at
# the build's addresses (its far31 labels): {os1 os_run+4 sat_close}. Armed with m2k's hooks at round 2's first tick.
# Dumps gfK_J: three frames in a row from a picture that draws a flashing $03, $05, $09, $11, $1D or $2B (at most 12,
# 20 ticks apart), "gflash K n N type TT b B g G" in m2k_dumps.txt. (m2i) ::m2i_late {PC BANK}: FAR33's d3_scl2 return
# from os_one (list 4's queued explosions, sh_a F241h the bank at A000h): those objects logged too.
# OUT/m2i_pics.txt, one line a picture closed (sat_close) on map 2:
#   "pic P n N hud H nsat S sat HEX objs O..."  P: v9_npic, N: the round's tick (m2k's n), H: hud_n, S: nsat, HEX: the
#   sprite table's first S entries (SATBUF), O: "TT:FL:PL:B:C:G:X:Y:S0:S1:HEX" an enemy slot's object drawn (os_one's os1:
#   type, en_flash, en_pal, B (os1's pv x nf), C (frames), G_ON (::m2i_gon, msx/v9k/v9ovf.inc: the green copies), world x, y, its first
#   entry, the entry after its last, then ":HEX" its entries as pic_rec wrote them: ovf_run may still take them out
#   (layer A, or a held object) and sat_close sets their attribute's bit 5, so the checker finds them by content)
if {![info exists ::m2i_at]} { set ::m2i_at {0x0AA7 0x0A52 0x0590} }
if {![info exists ::m2i_gon]} { set ::m2i_gon 0x2BE0 }
set ::m2i_cur {}
set ::m2i_objs {}
proc m2i_w16 {a} { expr {[peek $a] | ([peek [expr {$a + 1}]] << 8)} }
set ::m2i_gfn 0
set ::m2i_gft -100
proc m2i_os1 {} {
    if {[peek 0xE2DA] != 2} return
    set ix [reg ix]
    set t [peek [expr {$ix + 1}]]
    if {[peek [expr {$ix + 30}]] && [lsearch {3 5 9 17 29 43} $t] >= 0 && $::m2i_gfn < 12 && $::m2k_n - $::m2i_gft >= 20} {
        incr ::m2i_gfn
        set ::m2i_gft $::m2k_n
        m2k_put [format "gflash %d n %d type %02X b %d g %d" $::m2i_gfn $::m2k_n $t [reg b] [peek $::m2i_gon]]
        foreach j {0 1 2} { m2k_dump gf${::m2i_gfn}_$j }
    }
    set ::m2i_cur [format "%02X:%d:%d:%d:%d:%d:%d:%d:%d" [peek [expr {$ix + 1}]] [peek [expr {$ix + 30}]] \
        [peek [expr {$ix + 29}]] [reg b] [reg c] [peek $::m2i_gon] [m2i_w16 [expr {$ix + 2}]] [m2i_w16 [expr {$ix + 4}]] \
        [peek 0x3915]]
}
proc m2i_osr {} {
    if {$::m2i_cur eq ""} return
    set s0 [lindex [split $::m2i_cur :] end]
    set s1 [peek 0x3915]
    set hex {}
    if {$s1 > $s0} { binary scan [debug read_block memory [expr {0x3400 + 4 * $s0}] [expr {4 * ($s1 - $s0)}]] H* hex }
    lappend ::m2i_objs "$::m2i_cur:$s1:$hex"
    set ::m2i_cur {}
}
proc m2i_close {} {
    if {[peek 0xE2DA] != 2} { set ::m2i_objs {}; return }
    set s [peek 0x3915]
    binary scan [debug read_block memory 0x3400 [expr {4 * $s}]] H* hex
    set f [open ${::m2k_out}m2i_pics.txt a]
    puts $f "pic [m2i_w16 0x3902] n $::m2k_n hud [peek 0x3936] nsat $s sat $hex objs $::m2i_objs"
    close $f
    set ::m2i_objs {}
    set ::m2i_cur {}
}
if {[info procs m2i_arm0] eq ""} { rename m2k_arm m2i_arm0 }
proc m2k_arm {} {
    m2i_arm0
    debug set_bp [lindex $::m2i_at 0] {} m2i_os1
    debug set_bp [lindex $::m2i_at 1] {} m2i_osr
    if {[info exists ::m2i_late]} { debug set_bp [lindex $::m2i_late 0] "\[peek 0xF241\] == [lindex $::m2i_late 1]" m2i_osr }
    debug set_bp [lindex $::m2i_at 2] {} m2i_close
}
