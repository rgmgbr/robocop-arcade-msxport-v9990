# tools/v9k/jy9/jysnd.tcl (jy9, 2026-12-18): every sound command of round 4 as the port sends and plays it, for tools/v9k/jy9/jysnd.py
# (the same list from MAME's runs beside it). Sourced after tools/v9k/jy2/r4pilot.tcl (its tick ::r4_n) by a run's hook. Writes
# OUT/jysnd.txt, TIME TICK VBL first:
#   ... Q CODE FULL     a request (msx/isr.asm sfx): the code as asked (50h + a projectile's type, 60h + his weapon), 1: the ring was full
#   ... M VALUE PC      a tune's request (mus_q): the tune's number, FEh the fade, FFh the stop (msx/equ.inc MQ_...), and who wrote it
#   ... P CMD OLD ON    the effects' slot taken: the command, the one it held and its state (0 free, 1 playing, 3 asked in this VBL)
#   ... X CMD OLD       a request the slot refused (a higher priority plays)
#   ... V CMD           a voice started on the OPL4's wavetable
#   ... J               the clear's jingle handed to the OPL4's tunes
#   ... E KIND          the round's marks: 1 his death, 2 the closing, 3 the opening, 4 the round's end
set ::js_f [open [file join $::bn_o jysnd.txt] w]
set ::js_l {}
proc js_lab {file} {
    set r {}
    set f [open $file r]
    foreach line [split [read $f] "\n"] {
        if {[regexp {^(\w+):\s+equ\s+\$([0-9a-fA-F]+)} $line -> name hex]} { lappend r $name [expr {"0x$hex"}] }
    }
    close $f
    return $r
}
array unset ::js_s
array set ::js_s [js_lab $::bn_n.snd.labels]
set ::js_db ""
foreach d [debug list] { if {$d eq "$::bn_n.rom romblocks"} { set ::js_db $d } }
if {$::js_db eq ""} { foreach d [debug list] { if {[string match "*[file tail $::bn_n].rom romblocks" $d]} { set ::js_db $d } } }
proc js_in {} { expr {[debug read $::js_db 0x8000] == 63} }
proc js_put {line} {
    puts $::js_f [format "%.6f %d %d %s" [machine_info time] [expr {[info exists ::r4_n] ? $::r4_n : 0}] [peek $::rg_label(vbl_count)] $line]
}
proc js_req {} {
    set full [expr {(([peek $::rg_label(sfx_qt)] + 1) & 7) == [peek $::rg_label(sfx_qh)]}]
    js_put [format "Q %02X %d" [reg a] $full]
}
set ::js_ps $::rg_label(pcm_s)
proc js_take {} { js_put [format "P %02X %02X %d" [reg c] [peek [expr {$::js_ps + $::js_s(PS_CMD)}]] [peek [expr {$::js_ps + $::js_s(PS_ON)}]]] }
proc js_row {} { set ::js_c [reg c] }
debug set_bp $::rg_label(sfx) {} js_req
debug set_watchpoint write_mem $::rg_label(mus_q) {$::wp_last_value != 0} {js_put [format "M %02X %04X" $::wp_last_value [reg pc]]}
debug set_bp $::js_s(pq_take) {[js_in]} js_take
debug set_bp $::js_s(okc1) {[js_in]} {js_put [format "V %02X" [expr {[reg e] == 18 ? 0x28 : [reg e] + 0x3E}]]}
debug set_bp $::js_s(ok_jg) {[js_in]} {js_put "J"}
proc js_close {} { catch { flush $::js_f } }
after time 5 js_fl
proc js_fl {} { flush $::js_f; after time 5 js_fl }
js_put [format "S opl %02X" [peek $::rg_label(opl_on)]]
