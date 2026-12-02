# tools/v9k/k4f/k4f_go.tcl (K4f, 2026-12-02): the crowd gate's runs (msx/v9k/v9gate.asm). A fresh machine, random
# power-on RAM (SEED), START at 10 s, then K4e's walk (right and right+fire every 0.2 s, a jump every 25th) from 26 s
# to END, or no key at all (KEYS idle). Lines in OUT/k4f_log.txt:
#   "H t camxw queue wait"         an enemy that waited for room comes (g_came: its ticks waited)
#   "O t camxw line count | OBJT | OBJI | SATBUF"   a line over 16 in a picture (sat_close's sc5: once a picture)
#   "L t camxw obj class"          rule (c) takes an object out (hy_leave: props only since K4f)
#   "S t camxw npic ticks im sp holds sumw maxw ovf ovmax"   a sample every 0.5 s
# run: source this file, then
#   k4f_run ROM LABELS31 LABELS30 MACHINE OUT SEED END KEYS DUMPS BURSTS
# (LABELS31: build/rom/game_v9k*.far31.labels, the renderer's and the main code's; LABELS30: .far30.labels, the gate's)
set ::K [file normalize [file join [file dirname [info script]] .. .. ..]]
foreach id [after info] { if {[regexp {^(v9r_|v9l_|rg_|k4e_|k4f_)} [lindex [after info $id] 0]]} { after cancel $id } }
source $::K/tools/v9k/v9run.tcl
proc k4f_hex {a n} { binary scan [debug read_block memory $a $n] H* h; return $h }
proc k4f_w16 {a} { expr {[peek $a] | ([peek [expr {$a + 1}]] << 8)} }
proc k4f_put {line} { set f [open [file join $::v9r_out k4f_log.txt] a]; puts $f $line; close $f }
proc k4f_labels {path} {
    set d [dict create]
    set f [open $path]
    foreach line [split [read $f] \n] {
        if {[regexp {^(\S+):\s+equ \$([0-9a-fA-F]+)} $line -> n v]} { dict set d $n [expr 0x$v] }
    }
    close $f
    return $d
}
proc k4f_came {} {
    if {[peek $::k4f_sha] != $::k4f_bank} return
    k4f_put [format "H %.3f %d %d %d" [machine_info time] [k4f_w16 0x3911] [expr {[reg bc] & 255}] [reg de]]
}
proc k4f_over {} {
    set np [k4f_w16 0x3902]
    if {$np == $::k4f_lastover} return
    set ::k4f_lastover $np
    set ns [peek 0x3915]
    set hl [reg hl]
    set ty {}
    for {set c 0} {$c < [peek 0x393A] && $c < 32} {incr c} {
        set id [k4f_w16 [expr {0x30C0 + 2 * $c}]]
        if {$id < 0xFF00} { lappend ty [format "%04X:%02X" $id [peek [expr {$id + 1}]]] }
    }
    k4f_put [format "O %.3f %d %d %d %d | %s | %s | %s | %s" [machine_info time] [k4f_w16 0x3911] [expr {$hl & 255}] [peek $hl] [peek 0x393A] \
        [k4f_hex 0x3080 64] [k4f_hex 0x30C0 64] [k4f_hex 0x3400 [expr {4 * $ns}]] [join $ty " "]]
}
proc k4f_leave {} {
    set c [expr {[reg bc] & 255}]
    k4f_put [format "L %.3f %d %d %d" [machine_info time] [k4f_w16 0x3911] $c [peek [expr {0x3081 + 2 * $c}]]]
}
proc k4f_sample {t} {
    if {$t > 12 && !$::k4f_crashed && ([reg sp] < 0xC800 || [reg sp] > 0xF380)} {
        set ::k4f_crashed 1
        k4f_put [format "C %.3f pc %04X sp %04X" [machine_info time] [reg pc] [reg sp]]
    }
    k4f_put [format "S %.2f %d %d %d im %s sp %04X g %d %d %d ovf %d %d" $t [k4f_w16 0x3911] [k4f_w16 0x3902] $::v9r_nt \
        [reg im] [reg sp] [k4f_w16 0x3FDE] [k4f_w16 0x3FE0] [k4f_w16 0x3FE2] [k4f_w16 0x3908] [peek 0x390A]]
}
proc k4f_arm {} {
    set ::k4f_lastover -1
    set ::k4f_crashed 0
    if {$::k4f_rev} { reverse start }
    debug set_bp [dict get $::k4f_l30 g_came] {} k4f_came
    debug set_bp $::rg_label(sc5) {[pc_in_slot 3 0]} k4f_over
    debug set_bp $::rg_label(hy_leave) {[pc_in_slot 3 0]} k4f_leave
    for {set t 1} {$t < $::k4f_end * 2} {incr t} { after time [expr {$t / 2.0}] [list k4f_sample [expr {$t / 2.0}]] }
}
proc k4f_keys {end mode} {
    if {$mode eq "idle"} { return {0 -} }
    if {$mode eq "start"} { return {0 - 10.00 A 10.30 -} }
    set k {0 - 10.00 A 10.30 -}
    set n 0
    set stop [expr {[info exists ::k4f_walkend] ? $::k4f_walkend : $end}]
    for {set t 2600} {$t < $stop * 100} {incr t 20} {
        incr n
        lappend k [format %.2f [expr {$t / 100.0}]] [expr {$n % 25 == 0 ? "RJ" : ($n % 2 ? "RA" : "R")}]
    }
    if {$stop < $end} { lappend k [format %.2f $stop] - }
    return $k
}
proc k4f_run {rom labels31 labels30 machine out seed end keys dumps bursts {rev 0}} {
    set ::k4f_end $end
    set ::k4f_rev $rev
    set ::k4f_l30 [k4f_labels $labels30]
    set ::k4f_bank [dict get $::k4f_l30 FAR30_BANK]
    set ::k4f_sha [dict get $::k4f_l30 sh_a]
    file mkdir $out
    file delete -force [file join $out k4f_log.txt]
    if {[info commands k4f_start0] eq ""} { rename v9r_start k4f_start0 }
    proc v9r_start {seed end dumps keys} { k4f_start0 $seed $end $dumps $keys; k4f_arm }
    v9r_go $rom $labels31 $machine $out $seed $end $dumps [k4f_keys $end $keys] $bursts
}
