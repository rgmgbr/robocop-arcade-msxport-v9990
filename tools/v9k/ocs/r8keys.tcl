# tools/v9k/ocs/r8keys.tcl (ocs, 2026-12-23): round 8 played in openMSX by a MAME run's own keys, tick by tick, as tools/v9k/oc2/r8cmp.py plays them in the small
# machine: tools/v9k/om4/r7keys.tcl for map 6 and its two robots.
#
# A ::bn_hook of tools/v9k/bn2/bn2.tcl (the 8 key at START). Before it: ::rk_in (tools/v9k/ocs/r8keys.py's file). Writes OUT/r8.txt: "T n t x" every 60th tick,
# "E n t" at the run's last tick. From there on nobody is at the keys. ::rk_gate 0 (default): everybody comes when the arcade's do, without the crowd's gate (W8_OFF, when
# the build has one).
if {![info exists ::rk_gate]} { set ::rk_gate 0 }
source $::rk_in
foreach v {rk_kk rk_ww rk_bb} { array unset ::$v }
foreach {n k} $::rk_k { set ::rk_kk($n) $k }
foreach {n w a} $::rk_w { set ::rk_ww($n) [list $w $a] }
foreach {n r e} $::rk_b { lappend ::rk_bb($n) $r $e }
set ::rk_n 0
set ::rk_f [open [file join $::bn_o r8.txt] w]
fconfigure $::rk_f -buffering line
proc rk_go {} {
    if {[peek $::rg_label(st_map)] != 6 || $::rk_n > $::rk_end} return
    set n [incr ::rk_n]
    if {$n > $::rk_end} { rg_press -; puts $::rk_f "E $n [machine_info time]"; return }
    lassign $::rk_d a b
    if {!$a || $n < $a || $n >= $b} {
        poke $::rg_label(r_energy) [expr {$a && $n == $a - 1 ? 1 : [peek $::rg_label(r_emax)]}]
        poke $::rg_label(t_min) 4
    }
    if {!$::rk_gate && [info exists ::rg_label(W8_OFF)]} { poke $::rg_label(W8_OFF) 1 }
    if {[info exists ::rk_ww($n)]} {
        lassign $::rk_ww($n) w s
        poke $::rg_label(wp_cur) $w
        poke $::rg_label(wp_ammo) $s
    }
    if {[info exists ::rk_bb($n)]} { foreach {r e} $::rk_bb($n) { poke [expr {$::rg_label(tc_slot) + 424 + 16 * $r + 12}] $e } }
    if {$n % 60 == 0} { puts $::rk_f "T $n [machine_info time] [peek16 $::rg_label(rx)]" }
    incr n
    if {[info exists ::rk_kk($n)]} { rg_press $::rk_kk($n) }
}
debug set_bp $::rg_label(tk_go) {} rk_go
