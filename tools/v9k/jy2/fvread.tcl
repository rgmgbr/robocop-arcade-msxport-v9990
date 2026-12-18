# tools/v9k/jy2/fvread.tcl (jy2, 2026-12-18): every byte under the front's layer that a round reads before it has written
# it. Every restart copies msx/v9k/v9front.asm's code to C700h-CAFFh (msx/v9k/v9boot.asm v9b_fv, after the restart's
# clear), so a byte there that a map's rules take for zero holds code (h_rec2 at C8E0h on map 4: a second hostage out of
# nothing, then a crash). A hook of tools/v9k/bn2/bn2.tcl, beside a pilot's. ::fr_map: only while st_map is this (default
# 4). Writes OUT/fvread.txt at the run's end: "ADDR BANK COUNT PC VALUE T" (the first read's PC, value and time), and
# "copies N": the copies seen (0: the check did not see the layer come in, and proves nothing).
if {![info exists ::fr_map]} { set ::fr_map 4 }
array unset ::fr_w
array unset ::fr_r
set ::fr_c 0
proc fr_bank {pc} {
    if {$pc >= 0xC000} { return ram } elseif {$pc >= 0xA000} { return [peek $::rg_label(sh_a)]
    } elseif {$pc >= 0x8000} { return [peek $::rg_label(sh_8)] } elseif {$pc >= 0x4000} { return fix }
    return p0
}
proc fr_wr {} {
    set a $::wp_last_address
    set pc [reg PC]
    if {$pc >= 0xA000 && $pc < 0xC000 && [peek $::rg_label(sh_a)] == $::fr_fb && [reg DE] == $a && [reg HL] - 0x8000 == $a - $::rg_label(FV_AT)} {
        if {$a == $::rg_label(FV_AT)} { incr ::fr_c; array unset ::fr_w }
        return
    }
    set ::fr_w($a) 1
}
proc fr_rd {} {
    set a $::wp_last_address
    if {[info exists ::fr_w($a)] || [peek $::rg_label(st_map)] != $::fr_map} return
    set k "$a [fr_bank [reg PC]]"
    if {[info exists ::fr_r($k)]} { lset ::fr_r($k) 0 [expr {[lindex $::fr_r($k) 0] + 1}]; return }
    set ::fr_r($k) [list 1 [format %04X [reg PC]] [format %02X [peek $a]] [format %.3f [machine_info time]]]
}
proc fr_out {} {
    set f [open [file join $::bn_o fvread.txt] w]
    puts $f "copies $::fr_c"
    foreach k [lsort [array names ::fr_r]] { puts $f "[format %04X [lindex $k 0]] [lindex $k 1] $::fr_r($k)" }
    close $f
}
set ::fr_fb $::rg_label(FAR30_BANK)
set ::fr_a $::rg_label(FV_AT)
debug set_watchpoint write_mem [list $::fr_a [expr {$::fr_a + 0x3FF}]] {} fr_wr
debug set_watchpoint read_mem [list $::fr_a [expr {$::fr_a + 0x3FF}]] {} fr_rd
if {[info procs fr_done0] ne ""} { rename fr_done0 "" }       ;# (an earlier run's, in a queue: bn2.tcl defines bn_done anew)
rename bn_done fr_done0
proc bn_done {} { fr_out; fr_done0 }
