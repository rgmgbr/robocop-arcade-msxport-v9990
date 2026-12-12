# tools/v9k/cr2/cr2_go.tcl (CR2, 2026-12-12): CR1's courses (tools/v9k/cr1/cr1_go.tcl: K4m's harness and logs) on CR2's lab
# builds (tools/mkrom.py CR2W, CR2N: map 1's street backlog), with in OUT/cr2_log.txt:
#   "PH t tick camxw ph min sec q0 ap"   ED_PH written (the value: 1 the arrival counted, 2 the fight, 3 gone, 4 the clear),
#                                        the TIME then (BCD minutes, seconds), the street queue's count and those apart
#   "D t tick camxw"                     ED-209's energy (msx/ed209.asm ex_hp, tc_slot + 15) written 0 in its fight (ED_PH 2)
#   "C t tick camxw rxv n"               (CR2W 3) a tick the scroll is held (msx/v9k/v9gate.asm gsw_y): RoboCop's x in the
#                                        view (rx - camera - 256), the street records waiting
# usage: source this file; then cr2_lab PRE OUT DONE [SWEEP] (L1-L3, 300 s, then CR1's 15 sweep courses to TV + 60 s),
# cr2_prod PRE OUT DONE [WHICH] (PG and PS 240 s), cr2_tw PRE OUT DONE (T: TM2F's walk with K4l's profile, 88 s; last in a
# session), cr2_lab0 (L1-L3 alone); cr2_seq {{KIND PRE OUT} ...} DONE runs them one after another
source [file join [file dirname [info script]] .. cr1 cr1_go.tcl]
proc cr2_put {line} { k4i_put cr2_log.txt $line }
proc cr2_ap {} { set n 0; for {set i 0} {$i < 7} {incr i} { if {[peek [expr {0x3FF4 + $i}]]} { incr n } }; return $n }
proc cr2_ph {} {
    cr2_put [format "PH %.4f %d %d %d %02x %02x %d %d" [machine_info time] $::v9r_nt [k4f_w16 0x3911] $::wp_last_value \
        [peek $::rg_label(t_min)] [peek $::rg_label(t_sec)] [peek $::rg_label(sp_q)] [cr2_ap]]
}
proc cr2_hp {} {
    if {$::wp_last_value == 0} { cr2_put [format "D %.4f %d %d" [machine_info time] $::v9r_nt [k4f_w16 0x3911]] }
}
proc cr2_scw {} {
    set rv [expr {[k4f_w16 $::rg_label(rx)] - [k4f_w16 $::rg_label(cam_x)] - 256}]
    cr2_put [format "C %.4f %d %d %d %d" [machine_info time] $::v9r_nt [k4f_w16 0x3911] $rv [expr {[reg bc] & 255}]]
}
if {[info procs cr2_arm0] eq ""} { rename k4f_arm cr2_arm0 }
proc k4f_arm {} {
    cr2_arm0
    debug set_watchpoint write_mem $::rg_label(ED_PH) {} cr2_ph
    debug set_watchpoint write_mem [expr {$::rg_label(tc_slot) + 15}] {[peek $::rg_label(ED_PH)] == 2} cr2_hp
    if {[dict exists $::k4f_l30 gsw_y]} { debug set_bp [k4i_L gsw_y] {[k4i_far]} cr2_scw }
}
proc cr2_lab {pre o done {sweep 1}} {
    set ::W [file dirname $o]
    set ::cr2_kr_on 0
    set LB [cr1_rl $pre]
    file delete -force $done
    set j {}
    lappend j [list ${o}L1 "set ::k4m_var w; set ::k4m_from 0; unset -nocomplain ::k4f_walkend; k4f_run $LB $::CR1_G ${o}L1 45 300 walk {} {}"]
    lappend j [list ${o}L2 "set ::k4m_var w; set ::k4m_from 0; unset -nocomplain ::k4f_walkend; k4f_run $LB $::CR1_G ${o}L2 46 300 walk {} {}"]
    lappend j [list ${o}L3 "set ::k4m_var w; set ::k4m_from 0; unset -nocomplain ::k4f_walkend; k4f_run $LB $::CR1_S ${o}L3 48 300 walk {} {}"]
    if {$sweep} {
        foreach {p tv} $::cr1_tv {
            set end [expr {$tv + 60 > 299.0 ? 299.0 : $tv + 60}]
            foreach v {A B C D E} { lappend j [list ${o}c$p$v "k4m_course ${o}c$p$v $v $tv $end {$LB} $::CR1_G 45"] }
        }
    }
    k4g_chain $j $done
}
proc cr2_prod {pre o done {which {PG PS}}} {
    set ::W [file dirname $o]
    set ::cr2_kr_on 0
    set PR [cr1_rl $pre]
    file delete -force $done
    set j {}
    foreach w $which {
        switch $w {
            PG { lappend j [list ${o}PG "set ::k4m_var w; set ::k4m_from 0; unset -nocomplain ::k4f_walkend; k4f_run $PR $::CR1_G ${o}PG 41 240 walk {} {}"] }
            PS { lappend j [list ${o}PS "set ::k4m_var w; set ::k4m_from 0; unset -nocomplain ::k4f_walkend; k4f_run $PR $::CR1_S ${o}PS 43 240 walk {} {}"] }
            T  { lappend j [list ${o}T "set ::k4m_var w; set ::k4m_from 1000; unset -nocomplain ::k4f_walkend; k4l_tw $PR $::CR1_T ${o}T 41 88 walk {} {}"] }
        }
    }
    k4g_chain $j $done
}
# (T last in a session: K4l's profile and paltime stay armed for the runs after it)
proc cr2_tw {pre o done} { cr2_prod $pre $o $done T }
proc cr2_lab0 {pre o done} { cr2_lab $pre $o $done 0 }
# several chains one after another in one openMSX: cr2_seq {{lab|prod PRE OUT} ...} DONE
proc cr2_seq {items done} {
    if {![llength $items]} { set f [open $done w]; puts $f done; close $f; return }
    lassign [lindex $items 0] kind pre o
    set d ${o}${kind}.done
    cr2_$kind $pre $o $d
    cr2_swait $d [lrange $items 1 end] $done
}
proc cr2_swait {d rest done} {
    if {[file exists $d]} { cr2_seq $rest $done; return }
    after realtime 5 [list cr2_swait $d $rest $done]
}
# (CR2) the kill course K (cr2_kill PRE OUT DONE): L1's walk (seed 45, FS-A1GT, the lab ROM: invulnerable) to 71 s (the
# camera at its end in every build's L1), then in turn 1 s left and 4 s right (the walk's R and RA every 0.2 s, its jump every 25th) to 400 s, so that the street's
# walkers on either side of RoboCop die (L1's walk fires right only: the walkers behind him live on)
proc cr2_kinst {} {
    if {[string first cr2K2 [info body k4f_keys]] >= 0} return
    if {[info procs cr2_keysm] ne ""} { rename cr2_keysm {} }
    rename k4f_keys cr2_keysm
    proc k4f_keys {end mode} {
        # cr2K2
        if {$mode ne "walk" || $::k4m_var ne "K"} { return [cr2_keysm $end $mode] }
        set k {}
        foreach {t p} [k4m_keys0 $end $mode] { if {$t < $::k4m_tv} { lappend k $t $p } }
        return [k4m_steps $k $::k4m_tv $end 0.2 {L LA L LA L R RA R RA R RA R RA R RA R RA R RA R RA R RA R RA} 25]
    }
}
proc cr2_kill {pre o done} {
    set ::W [file dirname $o]
    set LB [cr1_rl $pre]
    file delete -force $done
    k4g_chain [list [list ${o}K "cr2_kinst; set ::k4m_var K; set ::k4m_tv 71.0; set ::k4m_from 0; unset -nocomplain ::k4f_walkend; k4f_run $LB $::CR1_G ${o}K 45 400 walk {} {}"]] $done
}
# (CR2, test ROM 41) KR, a player that reacts: K4f's walk (R and RA every 0.2 s from 26 s, RJ every 25th), except that
# while the game plays (ticks counted), the camera is at its end and ED-209 has not come (ED_PH 0), each of the walk's
# key changes becomes 1 s left and 1 s right in turn, the fire pressed every 0.4 s, so that the street's last walkers on
# either side die (rg_press, tools/openmsx_game.tcl, wrapped). With ::cr2_kr_fill 1 RoboCop's energy (r_energy) is kept
# at its most so far: a product ROM's course through ED-209's fight and the round's end. Kinds for cr2_seq: krl (the
# lab, seed 45, GT + MoonSound, 600 s: three passes), krg (GT + MoonSound, seed 41, 400 s), krt (GT, no MoonSound,
# 400 s), twd (CR1's TW: TM2F's walk with dumps; last in a session)
proc cr2_krinst {} {
    if {[info procs cr2_press0] ne ""} return
    rename rg_press cr2_press0
    proc rg_press {keys} {
        if {[info exists ::cr2_kr_on] && $::cr2_kr_on && $::v9r_nt > 0} {
            if {$::cr2_kr_react && [k4f_w16 0x3911] >= 1536 && [peek $::rg_label(ED_PH)] == 0} {
                set keys [lindex {L LA L LA L LA L LA L LA R RA R RA R RA R RA R RA} [expr {[incr ::cr2_kr_n] % 20}]]
            }
            if {$::cr2_kr_fill} {
                set e [peek $::rg_label(r_energy)]
                if {$e > $::cr2_kr_emax} { set ::cr2_kr_emax $e } elseif {$e < $::cr2_kr_emax} { poke $::rg_label(r_energy) $::cr2_kr_emax }
            }
        }
        cr2_press0 $keys
    }
}
proc cr2_kr1 {pre o done name machine seed end fill {react 1}} {
    set ::W [file dirname $o]
    set LB [cr1_rl $pre]
    file delete -force $done
    k4g_chain [list [list ${o}$name "cr2_krinst; set ::cr2_kr_on 1; set ::cr2_kr_fill $fill; set ::cr2_kr_react $react; set ::cr2_kr_n 0; set ::cr2_kr_emax 0; set ::k4m_var w; set ::k4m_from 0; unset -nocomplain ::k4f_walkend; k4f_run $LB $machine ${o}$name $seed $end walk {} {}"]] $done
}
proc cr2_krl {pre o done} { cr2_kr1 $pre $o $done KRL $::CR1_G 45 600 0 }
proc cr2_krg {pre o done} { cr2_kr1 $pre $o $done KRG $::CR1_G 41 400 1 }
proc cr2_krt {pre o done} { cr2_kr1 $pre $o $done KRT $::CR1_T 41 400 1 }
# krs: the plain walk with the energy kept (GT + MoonSound, seed 41, 400 s): the hold that does not end, and the TIME
proc cr2_krs {pre o done} { cr2_kr1 $pre $o $done KRS $::CR1_G 41 400 1 0 }
proc cr2_twd {pre o done} { set ::cr2_kr_on 0; cr1_prod $pre $o $done TW }
# (CR2) idle (cr2_idle PRE OUT DONE): no key for 110 s from the power-on (GT + MoonSound, seed 41). v9r_end's breakpoint
# needs the V9990's dispatcher, which the title and the attract do not have: without it the run ends at once
proc cr2_vend {} {
    if {[rg_v9stub]} { set ::v9r_bp [debug set_bp [lindex $::v9b_at 1] {} v9r_take]; return }
    set ::v9r_bp [debug set_bp 0xFFFF {} {}]
    v9r_take
}
proc cr2_idle {pre o done} {
    set ::W [file dirname $o]
    set ::cr2_kr_on 0
    set LB [cr1_rl $pre]
    file delete -force $done
    if {[info procs cr2_vend0] eq ""} { rename v9r_end cr2_vend0; proc v9r_end {} { cr2_vend } }
    k4g_chain [list [list ${o}I "set ::k4m_var w; set ::k4m_from 0; unset -nocomplain ::k4f_walkend; k4f_run $LB $::CR1_G ${o}I 41 110 idle {} {}"]] $done
}
