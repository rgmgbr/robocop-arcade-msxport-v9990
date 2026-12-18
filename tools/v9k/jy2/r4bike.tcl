# tools/v9k/jy2/r4bike.tcl (jy2, 2026-12-18): map 4's motorcycle (record 58) let into the boss's fight: it waits at the head
# of the street's queue ::rk_at ticks after the vehicles' first tick (default 10), as an enemy that still waited at the boss
# point does on the V9990 edition. Its held slots of the V9958's tile cache (msx/bikevdp.asm bk_slot) then write by the
# tables whose RAM the boss set uses: OUT/r4_bike.txt lists every write of bk_slot into tc_slot and beyond ("PHASE TILE
# ADDR"), the ones into the boss set's RAM marked. A hook of tools/v9k/bn2/bn2.tcl, beside tools/v9k/jy2/r4pilot.tcl.
if {![info exists ::rk_at]} { set ::rk_at 10 }
set ::rk_n 0
set ::rk_done 0
set ::rk_f [open [file join $::bn_o r4_bike.txt] w]
proc rk_tick {} {
    if {[peek $::rg_label(st_map)] != 4 || [peek $::rg_label(ED_PH)] != 2} return
    incr ::rk_n
    if {$::rk_done || $::rk_n < $::rk_at || [peek $::rg_label(sl_blk)] || [peek $::rg_label(sp_q)]} return
    set ::rk_done 1
    set q $::rg_label(sp_q)
    poke $q 1
    poke [expr {$q + 1}] 0
    poke [expr {$q + 2}] 58
    poke $::rg_label(sp_qc) [peek $::rg_label(cam_x)]
    poke [expr {$::rg_label(sp_qc) + 1}] [peek [expr {$::rg_label(cam_x) + 1}]]
    puts $::rk_f "tick $::r4_n: the motorcycle's record in the queue, t [format %.3f [machine_info time]]"
}
proc rk_w {} {
    set hl [reg HL]
    set b4 [expr {$::rg_label(tc_slot) + 64}]
    set rb [expr {$::rg_label(tc_slot) + 512}]
    set in [expr {($hl >= $b4 && $hl < $b4 + 209) || ($hl >= $rb && $hl < $rb + 164) ? "BOSS RAM" : ""}]
    puts $::rk_f "ph [peek $::rg_label(ED_PH)] tile [reg DE] [format %04X $hl] $in"
}
debug set_bp $::rg_label(tk_go) {} rk_tick
bn_labels 5
bn_bp 5 bk_slot rk_w 0x22                       ;# (its last write: ld (hl),0FFh, tc_slot + the tile)
if {[info procs rk_done0] ne ""} { rename rk_done0 "" }
rename bn_done rk_done0
proc bn_done {} { close $::rk_f; rk_done0 }
