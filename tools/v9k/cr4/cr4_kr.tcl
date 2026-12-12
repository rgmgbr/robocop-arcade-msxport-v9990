source [file join [file dirname [info script]] .. cr2 cr2_go.tcl]
# CR4 (the coordinator's checks): RoboCop's energy kept at its most on every frame (cr2_krinst keeps it at each key
# change only), and the idle check without the MoonSound (GT + gfx9000)
proc cr4_fill {} {
    if {[info exists ::v9r_nt] && $::v9r_nt > 0 && [info exists ::rg_label(r_energy)] && [info exists ::cr2_kr_emax]} {
        set e [peek $::rg_label(r_energy)]
        if {$e > $::cr2_kr_emax} { set ::cr2_kr_emax $e } elseif {$e < $::cr2_kr_emax} { poke $::rg_label(r_energy) $::cr2_kr_emax }
    }
    after frame cr4_fill
}
proc cr4_kr1 {pre o done name machine seed end} {
    set ::W [file dirname $o]
    set LB [cr1_rl $pre]
    file delete -force $done
    k4g_chain [list [list ${o}$name "cr2_krinst; set ::cr2_kr_on 1; set ::cr2_kr_fill 1; set ::cr2_kr_react 1; set ::cr2_kr_n 0; set ::cr2_kr_emax 0; set ::k4m_var w; set ::k4m_from 0; unset -nocomplain ::k4f_walkend; k4f_run $LB $machine ${o}$name $seed $end walk {} {}; if {!\[info exists ::cr4_fill_on\]} { set ::cr4_fill_on 1; after frame cr4_fill }"]] $done
}
proc cr2_krgf {pre o done} { cr4_kr1 $pre $o $done KRGF $::CR1_G 41 400 }
proc cr2_krtf {pre o done} { cr4_kr1 $pre $o $done KRTF $::CR1_T 41 400 }
proc cr2_idlet {pre o done} {
    set ::W [file dirname $o]
    set ::cr2_kr_on 0
    set LB [cr1_rl $pre]
    file delete -force $done
    if {[info procs cr2_vend0] eq ""} { rename v9r_end cr2_vend0; proc v9r_end {} { cr2_vend } }
    k4g_chain [list [list ${o}IT "set ::k4m_var w; set ::k4m_from 0; unset -nocomplain ::k4f_walkend; k4f_run $LB $::CR1_T ${o}IT 41 110 idle {} {}"]] $done
}
