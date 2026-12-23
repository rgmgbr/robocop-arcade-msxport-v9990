# tools/v9k/om4/r7keys.tcl (om4s, 2026-12-23): round 7 played in openMSX by a MAME run's own keys, tick by tick, as tools/v9k/om4/r7cmp.py plays them in the
# small machine: his energy kept full (but at his death in the runs that have one), the weapons that he took there, the boss's energy where that run's pilot set it.
#
# A ::bn_hook of tools/v9k/bn2/bn2.tcl (the 7 key at START). Before it: ::rk_in (tools/v9k/om4/r7keys.py's file). Writes OUT/r7.txt: "T n t x" every 60th tick,
# "E n t" at the run's last tick. From there on nobody is at the keys. ::rk_gate 0 (default): everybody comes when the arcade's do, without the crowd's gate
# (msx/v9k/v9gate7.asm W7_OFF): with it the run's keys do not fit those who come late, and the boss waits for them.
if {![info exists ::rk_gate]} { set ::rk_gate 0 }
source $::rk_in
bn_labels 26
foreach v {rk_kk rk_ww rk_bb} { array unset ::$v }
foreach {n k} $::rk_k { set ::rk_kk($n) $k }
foreach {n w a} $::rk_w { set ::rk_ww($n) [list $w $a] }
foreach {n e} $::rk_b { set ::rk_bb($n) $e }
set ::rk_n 0
set ::rk_f [open [file join $::bn_o r7.txt] w]
fconfigure $::rk_f -buffering line
proc rk_go {} {
    if {[peek $::rg_label(st_map)] != 5 || $::rk_n > $::rk_end} return
    set n [incr ::rk_n]
    if {$n > $::rk_end} { rg_press -; puts $::rk_f "E $n [machine_info time]"; return }
    lassign $::rk_d a b
    if {!$a || $n < $a || $n >= $b} { poke $::rg_label(r_energy) [expr {$a && $n == $a - 1 ? 1 : [peek $::rg_label(r_emax)]}] }
    if {!$::rk_gate} { poke $::rg_label(W7_OFF) 1 }
    if {[info exists ::rk_ww($n)]} {
        lassign $::rk_ww($n) w s
        poke $::rg_label(wp_cur) $w
        poke $::rg_label(wp_ammo) $s
    }
    if {[info exists ::rk_bb($n)]} { poke $::bl26(b5_hp) $::rk_bb($n) }
    if {$n % 60 == 0} { puts $::rk_f "T $n [machine_info time] [peek16 $::rg_label(rx)]" }
    incr n
    if {[info exists ::rk_kk($n)]} { rg_press $::rk_kk($n) }
}
debug set_bp $::rg_label(tk_go) {} rk_go
