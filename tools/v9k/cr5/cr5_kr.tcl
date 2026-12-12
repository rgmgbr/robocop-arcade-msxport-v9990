# tools/v9k/cr5/cr5_kr.tcl (CR5, 2026-12-12): CR2's and CR4's courses (tools/v9k/cr2/cr2_go.tcl, tools/v9k/cr4/cr4_kr.tcl)
# with a player that also aims up at the street's end, and RoboCop's losses logged. Lines, in OUT:
#   cr5_hits.txt "L t tick camxw loss energy ret ix (ix) type var ex rx state invul bank"   each call of msx/robocop.asm
#       robo_loss: the loss asked (A), his energy before it, the caller's return address, IX and the byte there (an enemy
#       bullet's kind in eb_tab when the caller is msx/bullets.asm's), the enemy being run (en_type, en_var, en_x: a
#       touch's), RoboCop's x, his state and r_invul (a loss is taken only in states 0-4 with r_invul 0), the far bank
#       mapped (sh_a: a return address at 8000h-BFFFh is that bank's)
#   cr5_fo.txt "F t tick camxw rec | slot:on/type/var@x,y d(dead) h(energy) ..."   at each entry of a field record
#       (queue 2, msx/enemies.asm spt_rec) from camxw 1400 on: the five field slots just before it comes
# The player (KR, CR2's: the walk, but at the camera's end while ED-209 has not come each key change of the walk, every
# 0.2 s, takes the next key of a pattern): ::cr5_up 0 CR2's, 2 s left and 2 s right firing every 0.4 s; 1 the same with
# the aim up: 2 s left, 2 s up (standing), 2 s up and right (walking right), 2 s right, 2 s up and left (walking left),
# firing every 0.4 s, as a player shoots the gunmen up high to end ED-209's wait (msx/robocop.asm do_aim: joystick up
# alone aims up, up with a side aims up that side).
# RoboCop's energy: ::cr5_ffill 1 kept at its most on every frame (CR4's cr4_fill), else at each key change (CR2's).
# Kinds for cr2_seq: krgu, krtu (the product, GT + MoonSound / GT, seed 41, 400 s, aim up, energy every frame), krgf
# (the same without the aim up: the stall), krlu (the lab, seed 45, 600 s, aim up), krg, krt (CR2's: energy at each key
# change, no aim up; the losses logged), krs (the plain walk with the energy kept every frame), idlet (CR4's)
source [file join [file dirname [info script]] .. cr4 cr4_kr.tcl]
set ::cr5_pat {L LA L LA L LA L LA L LA R RA R RA R RA R RA R RA}
set ::cr5_patu {L LA L LA L LA L LA L LA U UA U UA U UA U UA U UA UR URA UR URA UR URA UR URA UR URA R RA R RA R RA R RA R RA UL ULA UL ULA UL ULA UL ULA UL ULA}
set ::cr5_up 0
set ::cr5_ffill 0
proc cr4_fill {} {
    if {$::cr5_ffill && [info exists ::v9r_nt] && $::v9r_nt > 0 && [info exists ::rg_label(r_energy)] && [info exists ::cr2_kr_emax]} {
        set e [peek $::rg_label(r_energy)]
        if {$e > $::cr2_kr_emax} { set ::cr2_kr_emax $e } elseif {$e < $::cr2_kr_emax} { poke $::rg_label(r_energy) $::cr2_kr_emax }
    }
    after frame cr4_fill
}
proc cr5_krinst {} {
    cr2_krinst
    if {[info exists ::cr5_inst]} return
    set ::cr5_inst 1
    proc rg_press {keys} {
        if {[info exists ::cr2_kr_on] && $::cr2_kr_on && $::v9r_nt > 0} {
            if {$::cr2_kr_react && [k4f_w16 0x3911] >= 1536 && [peek $::rg_label(ED_PH)] == 0} {
                set p [expr {$::cr5_up ? $::cr5_patu : $::cr5_pat}]
                set keys [lindex $p [expr {[incr ::cr2_kr_n] % [llength $p]}]]
            }
            if {$::cr2_kr_fill} {
                set e [peek $::rg_label(r_energy)]
                if {$e > $::cr2_kr_emax} { set ::cr2_kr_emax $e } elseif {$e < $::cr2_kr_emax} { poke $::rg_label(r_energy) $::cr2_kr_emax }
            }
        }
        cr2_press0 $keys
    }
}
proc cr5_w16 {a} { expr {[peek $a] | ([peek [expr {$a + 1}]] << 8)} }
proc cr5_hit {} {
    set sp [reg sp]
    set ix [reg ix]
    k4i_put cr5_hits.txt [format "L %.4f %d %d %d %d %04x %04x %02x %02x %d %d %d %d %d %d" [machine_info time] $::v9r_nt \
        [k4f_w16 0x3911] [reg a] [peek $::rg_label(r_energy)] [cr5_w16 $sp] $ix [peek $ix] [peek $::rg_label(en_type)] \
        [peek $::rg_label(en_var)] [cr5_w16 $::rg_label(en_x)] [cr5_w16 $::rg_label(rx)] [peek $::rg_label(r_state)] \
        [peek $::rg_label(r_invul)] [peek $::k4f_sha]]
}
proc cr5_fo {} {
    set c [expr {[reg bc] & 255}]
    set cam [k4f_w16 0x3911]
    if {$c < 2 || $cam < 1400} return
    set n [expr {[info exists ::rg_label(SL_LEN)] ? $::rg_label(SL_LEN) : 41}]
    set s {}
    for {set i 0} {$i < 5} {incr i} {
        set a [expr {$::rg_label(fo_blk) + $n * $i}]
        lappend s [format "%d:%d/%02x/%d@%d,%d d%d h%d" $i [peek $a] [peek [expr {$a + 1}]] [peek [expr {$a + 8}]] \
            [cr5_w16 [expr {$a + 2}]] [cr5_w16 [expr {$a + 4}]] [peek [expr {$a + 20}]] [peek [expr {$a + 19}]]]
    }
    k4i_put cr5_fo.txt [format "F %.4f %d %d %d | %s" [machine_info time] $::v9r_nt $cam [expr {([reg bc] >> 8) & 255}] [join $s " "]]
}
#   cr5_ev.txt "Z t tick camxw"   TIME written 0:00 (msx/hud.asm: it stays there, no death from it)
#              "S t tick camxw state"   RoboCop's state written 6 (dying) or 5 (the stage's end)
proc cr5_z {} {
    if {$::wp_last_value != 0} { set ::cr5_zon 0; return }
    if {$::cr5_zon || [peek $::rg_label(t_min)] != 0} return
    set ::cr5_zon 1
    k4i_put cr5_ev.txt [format "Z %.4f %d %d" [machine_info time] $::v9r_nt [k4f_w16 0x3911]]
}
proc cr5_st {} {
    set v $::wp_last_value
    if {$v == $::cr5_stv} return
    set ::cr5_stv $v
    if {$v >= 5} { k4i_put cr5_ev.txt [format "S %.4f %d %d %d" [machine_info time] $::v9r_nt [k4f_w16 0x3911] $v] }
}
if {[info procs cr5_arm0] eq ""} { rename k4f_arm cr5_arm0 }
proc k4f_arm {} {
    cr5_arm0
    debug set_bp $::rg_label(robo_loss) {} cr5_hit
    debug set_bp $::rg_label(spt_rec) {} cr5_fo
    set ::cr5_zon 0
    set ::cr5_stv -1
    debug set_watchpoint write_mem $::rg_label(t_sec) {} cr5_z
    debug set_watchpoint write_mem $::rg_label(r_state) {} cr5_st
}
proc cr5_kr1 {pre o done name machine seed end up ffill} {
    set ::W [file dirname $o]
    set LB [cr1_rl $pre]
    file delete -force $done
    k4g_chain [list [list ${o}$name "cr5_krinst; set ::cr5_up $up; set ::cr5_ffill $ffill; set ::cr2_kr_on 1; set ::cr2_kr_fill 1; set ::cr2_kr_react 1; set ::cr2_kr_n 0; set ::cr2_kr_emax 0; set ::k4m_var w; set ::k4m_from 0; unset -nocomplain ::k4f_walkend; k4f_run $LB $machine ${o}$name $seed $end walk {} {}; if {!\[info exists ::cr4_fill_on\]} { set ::cr4_fill_on 1; after frame cr4_fill }"]] $done
}
proc cr2_krgu {pre o done} { cr5_kr1 $pre $o $done KRGU $::CR1_G 41 400 1 1 }
proc cr2_krtu {pre o done} { cr5_kr1 $pre $o $done KRTU $::CR1_T 41 400 1 1 }
proc cr2_krgf {pre o done} { cr5_kr1 $pre $o $done KRGF $::CR1_G 41 400 0 1 }
proc cr2_krg {pre o done} { cr5_kr1 $pre $o $done KRG $::CR1_G 41 400 0 0 }
proc cr2_krt {pre o done} { cr5_kr1 $pre $o $done KRT $::CR1_T 41 400 0 0 }
proc cr2_krlu {pre o done} {
    set ::W [file dirname $o]
    set LB [cr1_rl $pre]
    file delete -force $done
    k4g_chain [list [list ${o}KRLU "cr5_krinst; set ::cr5_up 1; set ::cr5_ffill 0; set ::cr2_kr_on 1; set ::cr2_kr_fill 0; set ::cr2_kr_react 1; set ::cr2_kr_n 0; set ::cr2_kr_emax 0; set ::k4m_var w; set ::k4m_from 0; unset -nocomplain ::k4f_walkend; k4f_run $LB $::CR1_G ${o}KRLU 45 600 walk {} {}"]] $done
}
proc cr2_krs {pre o done} {
    set ::W [file dirname $o]
    set LB [cr1_rl $pre]
    file delete -force $done
    k4g_chain [list [list ${o}KRS "cr5_krinst; set ::cr5_up 0; set ::cr5_ffill 1; set ::cr2_kr_on 1; set ::cr2_kr_fill 1; set ::cr2_kr_react 0; set ::cr2_kr_n 0; set ::cr2_kr_emax 0; set ::k4m_var w; set ::k4m_from 0; unset -nocomplain ::k4f_walkend; k4f_run $LB $::CR1_G ${o}KRS 41 400 walk {} {}; if {!\[info exists ::cr4_fill_on\]} { set ::cr4_fill_on 1; after frame cr4_fill }"]] $done
}
# (the other kinds, prod, lab, tw, twd, idle, idlet: CR2's and CR4's, with the energy never kept: ::cr5_ffill 0)
foreach k {prod lab tw twd idle idlet} {
    if {[info procs cr5_${k}0] eq ""} { rename cr2_$k cr5_${k}0 }
    proc cr2_$k {pre o done args} [string map [list @K@ $k] {set ::cr5_ffill 0; set ::cr2_kr_on 0; cr5_@K@0 $pre $o $done {*}$args}]
}
