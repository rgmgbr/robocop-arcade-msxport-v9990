# tools/v9k/ots/r9keys.tcl (ots, 2026-12-24): round 9 played in openMSX by a MAME run's own keys, tick by tick, as tools/v9k/ots/r9snd.py plays them in the small machine: the keys, and what
# that play put into the main memory at each tick (his energy, ED-209's, the kidnapper's walk, his place at a parting).
#
# A ::bn_hook of tools/v9k/bn2/bn2.tcl (the 9 key at START). Before it: ::rk_in (tools/v9k/ots/r9keys.py's file, of this very build). Writes OUT/r9.txt: "T n t x y ED-209's phase" every
# 60th tick, "E n t" at the run's last tick. From there on nobody is at the keys.
source $::rk_in
foreach v {rk_kk rk_pp} { array unset ::$v }
foreach {n k} $::rk_k { set ::rk_kk($n) $k }
foreach {n q} $::rk_p { set ::rk_pp($n) $q }
set ::rk_n 0
set ::rk_c -1
set ::rk_t 0
set ::rk_f [open [file join $::bn_o r9.txt] w]
fconfigure $::rk_f -buffering line
proc rk_go {} {
    if {[peek $::rg_label(st_map)] != 7 || $::rk_n > $::rk_end} return
    set t [machine_info time]
    set c [peek $::rg_label(cr_tk)]
    if {$::rk_n > 3 && $c == $::rk_c && $t - $::rk_t < 0.012} return            ;# (an interrupt at tk_go itself: the same tick once more)
    set ::rk_c $c
    set ::rk_t $t
    set n [incr ::rk_n]
    if {$n > $::rk_end} { rg_press -; puts $::rk_f "E $n $t"; return }
    foreach {a v} [expr {[info exists ::rk_pp($n)] ? $::rk_pp($n) : $::rk_e}] { poke $a $v }
    if {$n % 60 == 0} { puts $::rk_f "T $n $t [peek16 $::rg_label(rx)] [peek16 $::rg_label(ry)] [peek $::rg_label(ED_PH)]" }
    incr n
    if {[info exists ::rk_kk($n)]} { rg_press $::rk_kk($n) }
}
debug set_bp $::rg_label(tk_go) {} rk_go
