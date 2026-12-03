# tools/v9k/k4m/k4m_go.tcl (K4m, 2026-12-03): the crowd gate's prediction against the pictures (the motorcycle's scene's
# sweep). K4k's runs (tools/v9k/k4k/k4k_go.tcl: the same arguments and logs) plus, in OUT:
#   k4m_yes.txt  "Y t tick camxw queue type top n | GWORK"   an "it comes" decision through the full count (msx/v9k/
#                v9gate.asm gg_yes after g_over): GWORK, its n lines' predicted counts from window line top (differences)
#   k4m_pics.txt "P t tick | LINECNT | OBJT | OBJI | types | SAT y"   every picture from ::k4m_from s on (sat_close's end)
# The keys (k4f_keys "walk"): K4f's walk up to ::k4m_tv s, then the course ::k4m_var's (k4m_var w: the walk throughout):
#   A  the walk's steps 0.1 s later (R and R+fire every 0.2 s, a jump every 25th)
#   B  a step every 0.3 s, a jump every 9th
#   C  R alone for 3 s, then standing with the fire every 0.4 s for 3 s, then the walk
#   D  R, R+fire, crouched fire by turns every 0.2 s, a jump every 13th; back (L) for 0.6 s at TV + 5 s
#   E  the walk with a jump every 5th; standing for 2 s at TV + 4 s
# k4m_sweep.py (this folder) compares each decision's prediction with the pictures that follow it.
source [file join [file dirname [info script]] .. k4k k4k_go.tcl]
set ::k4m_var w; set ::k4m_tv 0; set ::k4m_from 0
proc k4m_yes {} {
    if {![k4i_far] || $::k4i_s2 eq ""} return
    set n [peek [k4i_L g_n]]
    k4i_put k4m_yes.txt [format "Y %.4f %d %d %d %d %d %d | %s" [machine_info time] $::v9r_nt [k4f_w16 0x3911] \
        [peek [k4i_L g_q]] [peek [k4i_L g_ty]] [peek [k4i_L g_top]] $n [k4f_hex [k4i_L GWORK] $n]]
}
proc k4m_pic {} {
    if {[machine_info time] < $::k4m_from} return
    set nob [peek $::rg_label(nobj)]; if {$nob > 32} { set nob 32 }
    set ns [peek $::rg_label(nsat)]
    set ty {}
    for {set c 0} {$c < $nob} {incr c} {
        set id [k4f_w16 [expr {$::rg_label(OBJI) + 2 * $c}]]
        lappend ty [expr {$id < 0xFF00 ? [peek [expr {$id + 1}]] : 255}]
    }
    binary scan [debug read_block memory $::rg_label(SATBUF) [expr {4 * $ns}]] cu* s
    set ys {}
    foreach {y a b c} $s { lappend ys $y }
    k4i_put k4m_pics.txt [format "P %.4f %d | %s | %s | %s | %s | %s" [machine_info time] $::v9r_nt [k4f_hex $::k4i_lc 212] \
        [k4f_hex $::rg_label(OBJT) [expr {2 * $nob}]] [k4f_hex $::rg_label(OBJI) [expr {2 * $nob}]] [join $ty ,] [join $ys ,]]
}
if {[info procs k4m_arm0] eq ""} { rename k4f_arm k4m_arm0 }
proc k4f_arm {} {
    k4m_arm0
    debug set_bp [k4i_L gg_yes] {} k4m_yes
    debug set_bp [expr {$::rg_label(sc4) + 3}] {[pc_in_slot 3 0]} k4m_pic
}
if {[info procs k4m_keys0] eq ""} { rename k4f_keys k4m_keys0 }
proc k4m_steps {k t0 t1 dt pat jmp} {
    set n 0
    for {set t $t0} {$t < $t1 - 0.001} {set t [expr {$t + $dt}]} {
        incr n
        set p [lindex $pat [expr {$n % [llength $pat]}]]
        if {$jmp && $n % $jmp == 0} { set p RJ }
        lappend k [format %.2f $t] $p
    }
    return $k
}
proc k4f_keys {end mode} {
    set w [k4m_keys0 $end $mode]
    if {$mode ne "walk" || $::k4m_var eq "w"} { return $w }
    set tv $::k4m_tv
    set k {}
    foreach {t p} $w { if {$t < $tv} { lappend k $t $p } }
    switch -- $::k4m_var {
        A { set k [k4m_steps $k [expr {$tv + 0.1}] $end 0.2 {R RA} 25] }
        B { set k [k4m_steps $k $tv $end 0.3 {R RA} 9] }
        C { lappend k [format %.2f $tv] R
            set k [k4m_steps $k [expr {$tv + 3}] [expr {$tv + 6}] 0.2 {A -} 0]
            set k [k4m_steps $k [expr {$tv + 6}] $end 0.2 {R RA} 25] }
        D { set k [k4m_steps $k $tv [expr {$tv + 5}] 0.2 {R RA DA} 13]
            lappend k [format %.2f [expr {$tv + 5}]] L
            set k [k4m_steps $k [expr {$tv + 5.6}] $end 0.2 {R RA DA} 13] }
        E { set k [k4m_steps $k $tv [expr {$tv + 4}] 0.2 {R RA} 5]
            lappend k [format %.2f [expr {$tv + 4}]] -
            set k [k4m_steps $k [expr {$tv + 6}] $end 0.2 {R RA} 5] }
    }
    return $k
}
# k4m_course OUT VAR TV END [ROM-LABELS-LIST] [MACHINE] [SEED]: one course of the sweep (the lab ROM: invulnerable)
proc k4m_course {out var tv end rl machine {seed 45}} {
    set ::k4m_var $var; set ::k4m_tv $tv; set ::k4m_from [expr {$var eq "w" ? 40 : $tv - 3}]
    unset -nocomplain ::k4f_walkend
    k4f_run {*}$rl $machine $out $seed $end walk {} {}
}
