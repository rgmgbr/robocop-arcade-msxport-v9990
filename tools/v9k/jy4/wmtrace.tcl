# tools/v9k/jy4/wmtrace.tcl (jy4, 2026-12-18): the write mask of every command the V9990 gets on map 4. In P1 a real V9990 takes
# the mask's low byte for layer A's half of its memory and the high byte for layer B's ([AM] p. 53); the emulator looks only at the
# destination's, so a wrong one shows on the real chip alone (docs/V9990_PLAN.md, YM2). Map 4's second store lies in layer B's
# half: its copies into the sprites' slots, layer A's, need 00FFh. The rule: the destination half's byte is FFh (the shared senders of
# the closed maps and the front write FFFFh, right for both halves).
# Part of a ::bn_hook of tools/v9k/bn2/bn2.tcl. Writes OUT/wm.txt at the run's end, a line a kind:
# "ok|WRONG OPn SX9 DX9 WM BANK PC map M round R count N" (SX9, DX9: the half; the closed maps' commands too).
array unset ::wm_c
set ::wm_s 0
set ::wm_n 0
for {set i 32} {$i < 53} {incr i} { set ::wm_r($i) 0 }
proc wm_sel {} { set ::wm_s [expr {$::wp_last_value & 0x3F}]; set ::wm_n 0 }
proc wm_reg {} {                ;# (the V9990's register debuggable does not hold R#32-R#52: the bytes as they are written)
    set r [expr {$::wm_s + $::wm_n}]
    incr ::wm_n
    set ::wm_r($r) $::wp_last_value
    if {$r != 52} return
    set m "map [peek $::rg_label(st_map)] round [peek $::rg_label(st_round)]"
    set op [expr {$::wp_last_value >> 4}]
    if {$op == 0} return
    set sx [expr {$::wm_r(33) >> 1 & 1}]
    set dx [expr {$::wm_r(37) >> 1 & 1}]
    set wm [expr {$::wm_r(46) + 256 * $::wm_r(47)}]
    set pc [reg PC]
    if {$pc >= 0xC000} { set b ram } elseif {$pc >= 0xA000} { set b [peek $::rg_label(sh_a)]
    } elseif {$pc >= 0x8000} { set b [peek $::rg_label(sh_8)] } elseif {$pc >= 0x4000} { set b fix } else { set b p0 }
    if {$op == 2} { set sx - }
    set k "[expr {(($dx ? $wm >> 8 : $wm) & 0xFF) == 0xFF ? "ok" : "WRONG"}] OP$op $sx $dx [format %04X $wm] $b [format %04X $pc] $m"
    if {[info exists ::wm_c($k)]} { incr ::wm_c($k) } else { set ::wm_c($k) 1 }
}
debug set_watchpoint write_io 0x64 {} wm_sel
debug set_watchpoint write_io 0x63 {$::wm_s + $::wm_n >= 32} wm_reg
catch {rename bn_done_wm {}}
rename bn_done bn_done_wm
proc bn_done {} {
    set f [open [file join $::bn_o wm.txt] w]
    foreach k [lsort [array names ::wm_c]] { puts $f "$k count $::wm_c($k)" }
    close $f
    bn_done_wm
}
