# tools/v9k/nf0/fxrun.tcl (nf0, 2026-12-19): every effect of the table played once, and the bytes that the player took for it. A ::bn_hook of
# tools/v9k/bn2/bn2.tcl on a run that stands still in a round (nobody at the keys; his energy is kept). For two builds that must sound the same
# (the tails' lab build, whose effects' banks are full to the end, and a build without it): tools/v9k/nf0/fxsame.py compares the logs.
#   set ::fx_from 35       (optional) the second of the game from which they are asked for, one after the other, each when the slot is free
# Writes OUT/fx.txt: "E n T" an effect asked for (msx/isr.asm sfx's ring), then "F n samples crc bank:from-to ..." when the slot is free again: what
# msx/sound.asm ps_refill copied into the SCC (pr_go: the bytes at DE, C of them, in the bank at A000h); "OPL crc" the OPL4's RAM (the effects and
# voices as msx/opl4/okiload.asm put them there at power-on), with an OPL4; "END n" the end.
if {![info exists ::fx_from]} { set ::fx_from 35 }
array unset ::fx_s
set f [open $::bn_n.snd.labels r]
foreach line [split [read $f] "\n"] {
    if {[regexp {^(\w+):\s+equ\s+\$([0-9a-fA-F]+)} $line -> n h]} { set ::fx_s($n) [expr {"0x$h"}] }
}
close $f
set ::fx_f [open [file join $::bn_o fx.txt] w]
set ::fx_n -1
set ::fx_quiet 0
set ::fx_d ""
set ::fx_c 0
array unset ::fx_r
set ::fx_ps $::rg_label(pcm_s)
set ::fx_rb ""
foreach d [debug list] { if {[string match "*romblocks" $d] && [string match "*[file tail $::bn_n].rom*" $d]} { set ::fx_rb $d } }
proc fx_take {} {
    set a [reg DE]
    set n [reg C]
    if {$n == 0} return
    append ::fx_d [debug read_block memory $a $n]
    incr ::fx_c $n
    set b [debug read $::fx_rb 0xA000]
    if {![info exists ::fx_r($b)]} { set ::fx_r($b) [list $a [expr {$a + $n - 1}]] } else {
        lassign $::fx_r($b) lo hi
        set z [expr {$a + $n - 1}]
        set ::fx_r($b) [list [expr {$a < $lo ? $a : $lo}] [expr {$z > $hi ? $z : $hi}]]
    }
}
debug set_bp $::fx_s(pr_go) "\[debug read {$::fx_rb} 0x8000\] == 63" fx_take
proc fx_close {} {
    if {$::fx_n < 0} return
    set l {}
    foreach b [lsort -integer [array names ::fx_r]] { lassign $::fx_r($b) lo hi; lappend l [format "%d:%04X-%04X" $b $lo $hi] }
    puts $::fx_f [format "F %02X %d %08x %s" $::fx_n $::fx_c [expr {[zlib crc32 $::fx_d] & 0xFFFFFFFF}] [join $l " "]]
    flush $::fx_f
    set ::fx_d ""
    set ::fx_c 0
    array unset ::fx_r
}
proc fx_step {} {
    if {$::fx_n > 0x52} return
    after time 0.02 fx_step
    poke $::rg_label(r_energy) [peek $::rg_label(r_emax)]
    if {[peek [expr {$::fx_ps + $::fx_s(PS_ON)}]] != 0} { set ::fx_quiet 0; return }
    if {[incr ::fx_quiet] < 5} return
    set ::fx_quiet 0
    fx_close
    incr ::fx_n
    if {$::fx_n == 0} { set ::fx_n 2 }
    if {$::fx_n > 0x51} {
        foreach d [debug list] { if {[string match -nocase "*moonsound*ram*" $d] || [string match -nocase "*opl4*ram*" $d]} {
            puts $::fx_f [format "OPL %08x %d %s" [expr {[zlib crc32 [debug read_block $d 0 [debug size $d]]] & 0xFFFFFFFF}] [debug size $d] $d] } }
        puts $::fx_f "END [format %02X $::fx_n]"
        flush $::fx_f
        set ::fx_n 0x60
        after time 0.5 bn_done
        return
    }
    set q [peek $::rg_label(sfx_qt)]
    poke [expr {$::rg_label(sfx_qb) + $q}] $::fx_n
    poke $::rg_label(sfx_qt) [expr {($q + 1) & 7}]
    puts $::fx_f [format "E %02X %.3f" $::fx_n [machine_info time]]
}
after time $::fx_from fx_step
