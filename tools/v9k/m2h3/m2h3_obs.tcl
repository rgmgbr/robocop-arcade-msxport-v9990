# tools/v9k/m2h3/m2h3_obs.tcl (m2h3, 2026-12-13): m2h3's observers for m2c's courses on map 2 (round 2), for
# tools/v9k/m2h3/m2h3_ana.py. In a session, after tools/v9k/m2c/m2c_pilot.tcl, tools/v9k/m2h/m2h_cov.tcl and
# tools/v9k/m2h2/m2h2_obs.tcl:  source this file;  cr2_seq [list [list KIND PRE OUT/] ...] DONE.
# Into OUT/<course>/m2h3_obs.txt, n the round's tick (m2c's ::m2c_nt), from round 2's first tick:
#   "D n slot S type T var V x X y Y fr F hp HP dmg A act C cls B fl L ix IX shot HEX rs R f236 P"
#                 each en_damage call (msx/enemies.asm; the working slot before it: hp is the energy before the
#                 damage A; cls its en_burst; IX and, when IX is one of his shots, its 8 bytes; rs r_state)
#   "C n i type kind next x y mp t hp hit hid st sh mk pt"
#                 a solid whose record (PAL_RAM + SDR_OBJ + 16 i) or states (H_BLK + SDO_ST/SH/MK/PT) changed
#   "Z n crtk K tkfl F"   cr_tk and tk_fl at each tick (the ticks' phase, the taker's flash latch)
#   "B n at A type T x X y Y act C fr F hp HP dead D air R vy V fl L"   each live $05 or $03 block at each tick
#                 (sl_blk's two, H_BLK, H2_BLK, XS_B2's nine, XS_BB's six)
#   "H n k:HEX ..."  his live shots (aim byte not FFh) at each tick
set ::M2H3_DIR [file dirname [file normalize [info script]]]
proc m2h3_put {line} { lappend ::m2h3_buf $line; if {[llength $::m2h3_buf] >= 400} { m2h3_flush } }
proc m2h3_flush {} {
    if {![info exists ::m2c_out] || ![llength $::m2h3_buf]} { set ::m2h3_buf {}; return }
    set f [open ${::m2c_out}/m2h3_obs.txt a]; puts $f [join $::m2h3_buf \n]; close $f
    set ::m2h3_buf {}
}
proc m2h3_hex {a n} { binary scan [debug read_block memory $a $n] H* h; return $h }
proc m2h3_w {a} { expr {[peek $a] | ([peek [expr {$a + 1}]] << 8)} }
proc m2h3_sw {a} { set v [m2h3_w $a]; expr {$v >= 32768 ? $v - 65536 : $v} }
if {[info procs m2h3_arm0] eq ""} { rename k4f_arm m2h3_arm0 }
proc k4f_arm {} { m2h3_arm0; if {[info exists ::m2c_on] && $::m2c_on} { m2h3_arm } }
proc m2h3_arm {} {
    set ::m2h3_buf {}
    array unset ::m2h3_last
    set ::m2h3_blocks [list [m2h2_lab sl_blk 0xE225] [expr {[m2h2_lab sl_blk 0xE225] + 0x29}] [m2h2_lab H_BLK 0xC178] \
        [m2h2_lab H2_BLK 0xC079]]
    for {set i 0} {$i < 9} {incr i} { lappend ::m2h3_blocks [expr {0xC760 + 0x29 * $i}] }
    for {set i 0} {$i < 6} {incr i} { lappend ::m2h3_blocks [expr {0x0004 + 0x29 * $i}] }
    set ::m2h3_obj [expr {[m2h2_lab PAL_RAM 0xC900] + [m2h2_lab SDR_OBJ 96]}]
    set ::m2h3_hb [m2h2_lab H_BLK 0xC178]
    set ::m2h3_ns [m2h2_lab NSHOTS 3]
    debug set_bp [m2h2_lab en_damage 0x677B] {} m2h3_dmg
}
proc m2h3_dmg {} {
    if {![info exists ::m2c_go] || !$::m2c_go || $::m2c_ended} return
    set ix [reg ix]
    set sh -
    set s0 [m2h2_lab shots 0xE0C8]
    if {$ix >= $s0 && $ix < $s0 + 8 * $::m2h3_ns} { set sh [m2h3_hex $ix 8] }
    set e 0xE1FC
    m2h3_put [format "D %d slot %d type %02X var %d x %d y %d fr %d hp %d dmg %d act %02X cls %02X fl %d ix %04X shot %s rs %d f236 %02X" \
        $::m2c_nt [peek [m2h2_lab cur_slot 0xE2CA]] [peek [expr {$e + 1}]] [peek [expr {$e + 8}]] [m2h3_w [expr {$e + 2}]] \
        [m2h3_w [expr {$e + 4}]] [peek [expr {$e + 6}]] [peek [expr {$e + 19}]] [reg a] [peek [expr {$e + 15}]] \
        [peek [m2h2_lab en_burst 0xE21D]] [peek [expr {$e + 30}]] $ix $sh [peek [m2h2_lab r_state 0xE032]] \
        [peek [m2h2_lab r_f236 0xE034]]]
}
if {[info procs m2h3_tick0] eq ""} { rename m2c_tick m2h3_tick0 }
proc m2c_tick {} {
    m2h3_tick0
    if {![info exists ::m2c_go] || !$::m2c_go || $::m2c_ended || ![info exists ::m2h3_obj]} return
    set n $::m2c_nt
    m2h3_put [format "Z %d crtk %d tkfl %d" $n [peek [m2h2_lab cr_tk 0xD64C]] [peek [m2h2_lab tk_fl 0xE6F9]]]
    set ca [m2h2_lab SD_CAP 17]
    for {set i 0} {$i < $ca} {incr i} {
        set a [expr {$::m2h3_obj + 16 * $i}]
        set k "[m2h3_hex $a 16].[peek [expr {$::m2h3_hb + 41 + $i}]].[peek [expr {$::m2h3_hb + 41 + $ca + $i}]].[peek [expr {$::m2h3_hb + 41 + 2 * $ca + $i}]].[m2h3_w [expr {$::m2h3_hb + 41 + 3 * $ca + 2 * $i}]]"
        if {![info exists ::m2h3_last(c$i)] || $::m2h3_last(c$i) ne $k} {
            set ::m2h3_last(c$i) $k
            m2h3_put [format "C %d %d type %02X kind %d next %02X x %d y %d mp %d t %d hp %d hit %d hid %d st %d sh %d mk %d pt %04X" \
                $n $i [peek $a] [peek [expr {$a + 1}]] [peek [expr {$a + 2}]] [m2h3_w [expr {$a + 5}]] [m2h3_w [expr {$a + 7}]] \
                [peek [expr {$a + 11}]] [peek [expr {$a + 12}]] [peek [expr {$a + 13}]] [peek [expr {$a + 14}]] [peek [expr {$a + 15}]] \
                [peek [expr {$::m2h3_hb + 41 + $i}]] [peek [expr {$::m2h3_hb + 41 + $ca + $i}]] \
                [peek [expr {$::m2h3_hb + 41 + 2 * $ca + $i}]] [m2h3_w [expr {$::m2h3_hb + 41 + 3 * $ca + 2 * $i}]]]
        }
    }
    foreach b $::m2h3_blocks {
        if {[peek $b] == 0} continue
        set ty [peek [expr {$b + 1}]]
        if {$ty != 5 && $ty != 3} continue
        m2h3_put [format "B %d at %04X type %02X x %d y %d act %02X fr %d hp %d dead %d air %d vy %d fl %d cls %02X" $n $b $ty \
            [m2h3_w [expr {$b + 2}]] [m2h3_w [expr {$b + 4}]] [peek [expr {$b + 15}]] [peek [expr {$b + 6}]] [peek [expr {$b + 19}]] \
            [peek [expr {$b + 20}]] [peek [expr {$b + 0x23}]] [m2h3_sw [expr {$b + 13}]] [peek [expr {$b + 30}]] [peek [expr {$b + 0x21}]]]
    }
    set s0 [m2h2_lab shots 0xE0C8]
    set hl {}
    for {set k 0} {$k < $::m2h3_ns} {incr k} {
        set a [expr {$s0 + 8 * $k}]
        if {[peek $a] != 0xFF} { lappend hl "$k:[m2h3_hex $a 8]" }
    }
    if {[llength $hl]} { m2h3_put "H $n [join $hl { }]" }
}
if {[info procs m2h3_fin0] eq ""} { rename m2c_fin m2h3_fin0 }
proc m2c_fin {} { if {[info exists ::m2h3_buf]} { m2h3_flush }; m2h3_fin0 }
# the kinds without m2k's colour dumps (the baseline's): m2c's courses as they are
proc cr2_m2clearN {pre o done} { set ::m2h2_kind ""; m2h2_koff; cr2_m2clear $pre $o $done }
proc cr2_m2clearsN {pre o done} { set ::m2h2_kind ""; m2h2_koff; cr2_m2clears $pre $o $done }
