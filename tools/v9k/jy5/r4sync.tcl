# tools/v9k/jy5/r4sync.tcl (jy5, 2026-12-18): round 4 played on the port by the keys of one of jy1's MAME runs, tick by tick
# (tools/v9k/jy5/r4sync.py's table ::r5_tab; map 4's types draw no random numbers), for tools/v9k/jy5/r5cmp.py. Sourced after r4crowd.tcl
# by a run's hook; the mode is "sync".
#   ::r5_off    MAME's tick for the port's tick n is n + ::r5_off (default 1: the line "T n" is the state before the port's tick n, MAME's after its tick n)
#   ::r5_force  0 the keys alone; 1 his place too, put to MAME's when it is off at the tick's start (logged: "Z n dx dy"), while he
#               stands or walks in both (state 0)
#   ::r5_until  the last tick (default: the run's)
#   ::r5_weak   at this tick both vehicles' energies go to 1 (jy1's run j4x did so at 1308; default 0: never)
if {![info exists ::r5_off]} { set ::r5_off 1 }
if {![info exists ::r5_force]} { set ::r5_force 0 }
if {![info exists ::r5_until]} { set ::r5_until 0 }
if {![info exists ::r5_weak]} { set ::r5_weak 0 }
source $::r5_tab
proc r4l_sync {t} {
    upvar #0 ::r4_st s
    set i [expr {$::r4_n + $::r5_off}]
    if {$i >= [llength $::r5_sk] || ($::r5_until && $::r4_n >= $::r5_until)} { return "" }
    if {$::r5_weak && $::r4_n == $::r5_weak} { foreach k {0 1} { poke [expr {$::r4_g0 + 48 * $k + 20}] 1 } }
    if {$::r5_force && $i > 0} {
        set x [lindex $::r5_sx [expr {$i - 1}]]
        set y [lindex $::r5_sy [expr {$i - 1}]]
        set st [lindex $::r5_sst [expr {$i - 1}]]
        if {($s(x) != $x || $s(y) != $y) && $s(st) == 0 && $st == 0 && $::r4_n > 36} {
            r4_put "Z $::r4_n [expr {$s(x) - $x}] [expr {$s(y) - $y}]"
            foreach {a v} [list $::rg_label(rx) $x $::rg_label(ry) $y] {
                debug write memory $a [expr {$v & 255}]
                debug write memory [expr {$a + 1}] [expr {($v >> 8) & 255}]
            }
        }
    }
    return [lindex $::r5_sk $i]
}
set ::r4_walks(sync) {{r4l_sync}}
