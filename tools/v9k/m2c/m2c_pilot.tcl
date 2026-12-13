# tools/v9k/m2c/m2c_pilot.tcl (m2c, 2026-12-12): map 2's courses on the V9990 build, a pilot on RAM positions that
# plays map 2 as tools/mamewalk_map2.lua plays it on MAME, with the logs that step m2c compares with MAME runs m2n and
# m2q (tools/v9k/m2c/m2c_ana.py).
#
# In a session (one openMSX lane, through MSX-AI's msx_local_cmd):
#   source tools/v9k/m2c/m2c_pilot.tcl
#   m2a_watch_on WATCHFILE POISON        the mapper watch (tools/v9k/m2a/m2a_watch.tcl; POISON 253 with the poison
#                                        build, -1 with the product); lab2's start needs it (its A000h bank)
#   cr2_seq [list [list KIND PRE OUT/] ...] DONE
# PRE: a build's prefix (build/rom/game_v9k_test44: .rom, .far31.labels, .far24g.labels, .far2/.far5/.far8.labels;
# PRE's folder holds vq_<name>/ with game_v9k.labels and game_v9k.far2.labels for tools/v9k/v9quiet.tcl).
# The kinds (each a fresh machine, random power-on RAM from its seed; K4f's keys to 30 s, the front's START being
# taken at the walk's first fire, 26.2 s (a press at 10 s alone is not: the first try ran 260 s in the attract), then
# no key to the round; m2a's lab start: at x_game_init's first entry st_carry's round set to 2 by a Tcl write):
#   m2clear  the clear (FS-A1GT + gfx9000 + MoonSound, seed 41, to 260 s): shoot's walk, then the van: back to x 1336,
#            jump shots at the van while it drives, then the passengers (the nearest live enemy once it has stopped);
#            the energy kept at its most on every frame; it ends 12 s after flow's FL_CLEAR
#   m2clears the same on the FS-A1ST (seed 43)
#   m2quiet  no shot: when he is stopped, a punch only while his fist's box is on something (close_any, the arcade's
#            $FFB3C6 bit 2), standing then crouched; the energy kept; it ends 150 ticks after the boss point
#   m2shoot  the 8-tick shooting cycle, the energy not kept; it ends 150 ticks after the boss point
#   m2life   m2shoot, his energy set to 1 at the round's tick 300 (the upper street) and not kept until his new life,
#            then kept
#   m2over   m2shoot with the lives set to 1 at the round's first tick and the energy to 1 at tick 300, not kept:
#            the game over; it ends 70 s after flow's FL_OVER
#   m2krgf   cr4_kr's KRGF (map 1, tools/v9k/cr4/cr4_kr.tcl), with this file's hooks off
#   m2replay FILE (::m2c_rkeys): the keys of a course's T lines again, tick by tick
# The way (the lua's): right on the upper floor; at y >= 540 on the ground and 12 ticks without moving (the ledge at
# the walkway's end) left; at y >= 735 on the ground (the lower floor) right; at the boss point (ED_PH non-zero: the
# van's phase on map 2) the fight (m2clear) or 150 ticks standing. The keys of a tick are pressed at its tk_go, before
# its read_input (msx/frame.asm): the keys decided from the state the last tick left, as the lua's tick + 1.
#
# Logs in OUT/<course>/ (besides the harness's: k4i_keys, k4f_log, cr2_log, cr5_*, v9r_*):
#   m2c_log.txt  "B ..." the round's start (the seed, VQ_RND, NZ_RND, lives, energy);
#                "T n t keys x y st aim close camx camxw camy edph vqset vqt exj von vx vhp vnp energy lives cyh nw ne"
#                a line a tick of round 2 (n from 1: the first tk_go after the lab start; cyh: the tick's
#                x_cam_ydecide holds, msx/vscroll_far.asm cya_held, FAR2 at A000h; nw: the live characters (types
#                01 02 03 04 05 09 1D 2B in the slots' blocks) in the view, x in [camx + 240, camx + 528) and y in
#                [camy, camy + 272) (camx + 256: the arcade's camera x), ne: all live ones);
#                "R n rec type var tx ty camx camy" a record taken (sp_idx written: its trigger in the view);
#                "Q n rec slot count" queued (msx/enemies.asm sq_push; count >= 8: its oldest dropped);
#                "N n rec slot" an enemy made (en_spawn: A = its record, bit 7 a gunman's replacement);
#                "G n rec slot" a waiting enemy gone before it came (spt_gone);
#                "H n value" h_on written (the hostage's slot H);
#                "S n cmd" an effect asked (msx/isr.asm sfx: the arcade's command); "M n value" mus_q written;
#                "F n value" flow written (1 FL_CLEAR, 2 FL_OVER); "P n what" the pilot's phases;
#                "E n edph edx edf" obj_ed called with its draw condition true (ED_PH, ED_X, ED_F 1-8);
#                "LM n sp-word" bikevdp's ld_mir run (FAR5 at A000h; its OUTs to port 98h);
#   m2c_lines.txt "Y n most most-without-the-HUD" each picture of round 2 at sat_close (the line counts at 3D00h;
#                the HUD's sprites are the table's entries before obj_shots);
#   m2c_sum.txt  the course's sums: v9_miss by type and variant (os_miss's calls), obj_ed's and obj_boom's calls,
#                ld_mir's runs, the camera holds;
#   vq_res.txt, vq_io.txt  tools/v9k/v9quiet.tcl's checks over the course (armed at the renderer's start).
set ::M2C_DIR [file dirname [file normalize [info script]]]
source [file join $::M2C_DIR .. v9quiet.tcl]
source [file join $::M2C_DIR .. cr5 cr5_kr.tcl]
source [file join $::M2C_DIR .. m2a m2a_watch.tcl]

if {[info procs m2c_arm0] eq ""} { rename k4f_arm m2c_arm0 }
proc k4f_arm {} { m2c_arm0; if {[info exists ::m2c_on] && $::m2c_on} { m2c_arm } }
if {[info procs m2c_vend0] eq ""} { rename v9r_end m2c_vend0 }
# (this file's courses end at once, as cr2_vend's: after a round's end or a game over the game is in the attract,
# whose V9990 has no dispatcher for v9r_end's breakpoint; the first clear courses waited there for k4g's 1500 s)
proc v9r_end {} {
    if {[info exists ::m2c_on] && $::m2c_on} {
        m2c_fin
        set ::v9r_bp [debug set_bp 0xFFFF {} {}]
        v9r_take
        return
    }
    m2c_vend0
}

proc m2c_kind {pre o done name mode machine seed end} {
    set ::W [file dirname $o]
    set ::cr2_kr_on 0
    set LB [cr1_rl $pre]
    file delete -force $done
    file mkdir ${o}$name
    set ::m2a_lab2out ${o}$name/m2a_lab2.txt
    file delete -force $::m2a_lab2out
    set ::m2a_lab2pre $pre
    set ::m2c_cfg [list $pre ${o}$name $mode $seed]
    k4g_chain [list [list ${o}$name "set ::k4m_var w; set ::k4m_from 0; set ::k4f_walkend 30; m2c_init; k4f_run $LB $machine ${o}$name $seed $end walk {} {}"]] $done
}
proc cr2_m2clear {pre o done} { m2c_kind $pre $o $done CLR clear $::CR1_G 41 260 }
proc cr2_m2clears {pre o done} { m2c_kind $pre $o $done CLS clear $::CR1_S 43 260 }
proc cr2_m2quiet {pre o done} { m2c_kind $pre $o $done QUI quiet $::CR1_G 41 220 }
proc cr2_m2shoot {pre o done} { m2c_kind $pre $o $done SHO shoot $::CR1_G 41 200 }
proc cr2_m2life {pre o done} { m2c_kind $pre $o $done LIF life $::CR1_G 41 220 }
proc cr2_m2over {pre o done} { m2c_kind $pre $o $done OVR over $::CR1_G 41 200 }
proc cr2_m2replay {pre o done} { m2c_kind $pre $o $done RPL replay $::CR1_G 41 260 }
proc cr2_m2krgf {pre o done} { set ::m2c_on 0; unset -nocomplain ::m2a_lab2pre; cr2_krgf $pre $o $done }

# the lab start's lives: x_st_prep (msx/far2.asm) takes st_carry+4 when a next round is set, and m2a's lab start
# left it 0 (a death then gives 255 lives): LIVES (3), a new game's, poked with the round
if {[info procs m2c_lab2h0] eq ""} { rename m2a_lab2_hit m2c_lab2h0 }
proc m2a_lab2_hit {} {
    m2c_lab2h0
    if {[info exists ::m2c_on] && $::m2c_on} { poke [expr {$::m2a_sc + 4}] 3 }
}
proc m2c_init {} {
    lassign $::m2c_cfg pre out mode seed
    set ::m2c_on 1
    unset -nocomplain ::m2a_lab2t
    foreach f [glob -nocomplain -directory $out m2c_*.txt vq_*.txt] { file delete $f }
    set vqd [file join [file dirname $pre] vq_[file tail $pre]]
    vq_init $vqd $out 100000 {20 40 60 80 100 120 140 160 180 200 220 240}
}
proc m2c_w {a} { expr {[peek $a] | ([peek [expr {$a + 1}]] << 8)} }
proc m2c_put {line} {
    lappend ::m2c_buf $line
    if {[llength $::m2c_buf] >= 200} { m2c_flush }
}
proc m2c_flush {} {
    if {![llength $::m2c_buf]} return
    set f [open [file join $::m2c_out m2c_log.txt] a]
    puts $f [join $::m2c_buf \n]
    close $f
    set ::m2c_buf {}
}
proc m2c_lput {line} {
    lappend ::m2c_lbuf $line
    if {[llength $::m2c_lbuf] >= 500} { m2c_lflush }
}
proc m2c_lflush {} {
    if {![llength $::m2c_lbuf]} return
    set f [open [file join $::m2c_out m2c_lines.txt] a]
    puts $f [join $::m2c_lbuf \n]
    close $f
    set ::m2c_lbuf {}
}
proc m2c_arm {} {
    lassign $::m2c_cfg pre out mode seed
    set ::m2c_out $out
    set ::m2c_mode $mode
    set ::m2c_seed $seed
    set ::m2c_go 0
    set ::m2c_nt 0
    set ::m2c_buf {}
    set ::m2c_lbuf {}
    set ::m2c_ended 0
    set ::m2c_fill [expr {$mode in {clear quiet}}]
    set ::m2c_emax 0
    array unset ::m2c_p
    array set ::m2c_p {phase upper stuck 0 lastx -1 boss -1 van -1 back 0 forth 0 jump -1 punching 0 lives0 -1 newlife 0}
    unset -nocomplain ::m2c_hlast
    array unset ::m2c_miss
    array unset ::m2c_mf
    array unset ::m2c_ml
    foreach v {oed oedw obm ldm cyn cyt hudn} { set ::m2c_$v 0 }
    set ::m2c_f2 [m2a_lab $pre.far2.labels FAR2_BANK]
    set ::m2c_f5 [m2a_lab $pre.far5.labels FAR5_BANK]
    set ::m2c_vn [m2a_lab $pre.far8.labels VN]
    # (msx/van.asm's own, FAR8's labels: VQ_T ED_PH+3, VQ_SET +5, VQ_RND +17)
    foreach {nm o} {VQ_T 3 VQ_SET 5 VQ_RND 17} { set ::rg_label($nm) [expr {$::rg_label(ED_PH) + $o}] }
    if {$mode eq "replay"} { m2c_rload }
    # (the fixed code's labels at 4000h-7FFFh: no slot condition, the cartridge's banks 0-1 are there in play; a
    # [pc_in_slot 1] condition never held on the FS-A1GT, so the first runs logged no Q, N, G or S line)
    set c1 {}
    set c0 {[pc_in_slot 3 0]}
    debug set_bp $::rg_label(tk_go) {} m2c_tick
    debug set_watchpoint write_mem $::rg_label(sp_idx) {} m2c_due
    debug set_bp $::rg_label(sq_push) $c1 m2c_sq
    debug set_bp $::rg_label(en_spawn) $c1 m2c_came
    debug set_bp $::rg_label(spt_gone) $c1 m2c_gone
    debug set_bp $::rg_label(sfx) $c1 m2c_sfx
    debug set_watchpoint write_mem $::rg_label(mus_q) {} m2c_mus
    debug set_watchpoint write_mem $::rg_label(flow) {} m2c_flow
    debug set_watchpoint write_mem $::rg_label(h_on) {} m2c_hon
    debug set_bp $::rg_label(obj_ed) $c0 m2c_oedh
    debug set_bp $::rg_label(obj_boom) $c0 {if {$::m2c_go} { incr ::m2c_obm }}
    debug set_bp $::rg_label(os_miss) $c0 m2c_missh
    debug set_bp $::rg_label(obj_shots) $c0 {set ::m2c_hudn [peek 0x3915]}
    debug set_bp $::rg_label(sat_close) $c0 m2c_sat
    debug set_bp [m2a_lab $pre.far2.labels cya_held] "\[info exists ::m2a_cur(5)\] && \$::m2a_cur(5) == $::m2c_f2" {incr ::m2c_cyn}
    debug set_bp [m2a_lab $pre.far5.labels ld_mir] "\[info exists ::m2a_cur(5)\] && \$::m2a_cur(5) == $::m2c_f5" m2c_ldmir
    array unset ::m2c_io
    debug set_watchpoint write_io {0x98 0x9B} {} m2c_ioh
    vq_watch
    if {![info exists ::m2c_fillon]} { set ::m2c_fillon 1; after frame m2c_fillf }
}
proc m2c_fillf {} {
    if {$::m2c_on && $::m2c_go && $::m2c_fill && !$::m2c_ended} {
        set e [peek $::rg_label(r_energy)]
        if {$e > $::m2c_emax} { set ::m2c_emax $e } elseif {$e < $::m2c_emax} { poke $::rg_label(r_energy) $::m2c_emax }
    }
    after frame m2c_fillf
}
# --- the round's tick: the pilot's keys, the tick's line
proc m2c_tick {} {
    if {$::m2c_ended} return
    if {!$::m2c_go} {
        if {![info exists ::m2a_lab2t] || [peek $::rg_label(st_map)] != 2} return
        set ::m2c_go 1
        set ::m2c_t0 [machine_info time]
        set ::m2c_p(lives0) [peek $::rg_label(lives)]
        m2c_put [format "B t %.4f seed %d vq_rnd %04X nz_rnd %04X lives %d energy %d carry %s mode %s" $::m2c_t0 $::m2c_seed \
            [m2c_w $::rg_label(VQ_RND)] [m2c_w $::rg_label(NZ_RND)] $::m2c_p(lives0) [peek $::rg_label(r_energy)] \
            [k4f_hex $::rg_label(st_carry) 8] $::m2c_mode]
        if {$::m2c_mode eq "over"} { poke $::rg_label(lives) 1 }
    }
    incr ::m2c_nt
    set n $::m2c_nt
    if {$::m2c_fill} {
        # (each tick, at its start: openMSX's `after frame` does not fire in these headless sessions, so
        # cr4_fill's frame refill never ran; a tick's losses are at most 8, under the 40 kept)
        set e [peek $::rg_label(r_energy)]
        if {$e > $::m2c_emax} { set ::m2c_emax $e } elseif {$e < $::m2c_emax} { poke $::rg_label(r_energy) $::m2c_emax }
    }
    if {$::m2c_mode in {life over} && $n == 300 && $::m2c_p(phase) eq "upper"} {
        poke $::rg_label(r_energy) 1
        m2c_put "P $n energy 1"
    }
    if {$::m2c_mode eq "life" && !$::m2c_p(newlife) && [peek $::rg_label(lives)] < $::m2c_p(lives0)} {
        set ::m2c_p(newlife) 1
        set ::m2c_fill 1
        set ::m2c_emax 0
        m2c_put "P $n newlife lives [peek $::rg_label(lives)]"
    }
    if {[peek $::rg_label(ED_PH)] != 0 && $n % 100 == 0} { m2c_list }
    set k [m2c_pilot]
    if {$k eq "END"} {
        rg_press -
        m2c_line $n -
        m2c_put "P $n end"
        v9r_end
        return
    }
    rg_press $k
    m2c_line $n $k
}
proc m2c_line {n k} {
    set vn $::m2c_vn
    set ed $::rg_label(ED_PH)
    m2c_put [format "T %d %.4f %s %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d" $n [machine_info time] $k \
        [m2c_w $::rg_label(rx)] [m2c_w $::rg_label(ry)] [peek $::rg_label(r_state)] [peek $::rg_label(r_aim)] \
        [peek $::rg_label(close_any)] [m2c_w $::rg_label(cam_x)] [m2c_w 0x3911] [m2c_w $::rg_label(cam_y)] [peek $ed] \
        [peek $::rg_label(VQ_SET)] [m2c_w $::rg_label(VQ_T)] [peek $::rg_label(ex_job)] [peek $vn] \
        [m2c_w [expr {$vn + 2}]] [peek [expr {$vn + 17}]] [peek [expr {$vn + 25}]] [peek $::rg_label(r_energy)] \
        [peek $::rg_label(lives)] $::m2c_cyn]
    lassign [m2c_count] nw ne
    set ::m2c_buf [lreplace $::m2c_buf end end "[lindex $::m2c_buf end] $nw $ne"]
    incr ::m2c_cyt $::m2c_cyn
    set ::m2c_cyn 0
}
# --- the pilot (tools/mamewalk_map2.lua's)
proc m2c_pilot {} {
    upvar #0 ::m2c_p p
    set t $::m2c_nt
    if {$::m2c_mode eq "replay"} { return [expr {[info exists ::m2c_rk($t)] ? $::m2c_rk($t) : "-"}] }
    set x [m2c_w $::rg_label(rx)]
    set y [m2c_w $::rg_label(ry)]
    set st [peek $::rg_label(r_state)]
    if {$x == $p(lastx)} { incr p(stuck) } else { set p(stuck) 0 }
    set p(lastx) $x
    if {$p(phase) eq "upper" && $y >= 540 && $st == 0 && $p(stuck) >= 12} {
        set p(phase) ledge
        m2c_put "P $t ledge $x $y"
    } elseif {$p(phase) eq "ledge" && $y >= 735 && $st == 0} {
        set p(phase) lower
        m2c_put "P $t lower $x $y"
    } elseif {$p(phase) eq "lower" && [peek $::rg_label(ED_PH)] != 0} {
        set p(phase) boss
        set p(boss) $t
        m2c_put "P $t boss $x $y cam [m2c_w 0x3911]"
    }
    if {$p(phase) eq "boss"} {
        if {$::m2c_mode eq "clear"} { return [m2c_fight $t $x $st] }
        if {$t - $p(boss) >= 150} { return END }
        return -
    }
    set go [expr {$p(phase) eq "ledge" ? "L" : "R"}]
    if {$::m2c_mode eq "quiet"} {
        if {$p(stuck) < 6 && !$p(punching)} { return $go }
        set p(punching) [expr {$t % 12 != 11}]
        return [m2c_punch $t $go]
    }
    set ph [expr {$t % 8}]
    if {$ph < 3} { return $go }
    if {$ph < 5} { return ${go}A }
    if {$ph < 6} { return D }
    return DA
}
proc m2c_punch {t go} {
    set ph [expr {$t % 12}]
    set close [expr {[peek $::rg_label(close_any)] != 0}]
    if {$ph == 2} { return [expr {$close ? "${go}A" : $go}] }
    if {$ph == 7} { return [expr {$close ? "DA" : "D"}] }
    if {$ph >= 5 && $ph <= 9} { return D }
    return $go
}
proc m2c_shootat {t right} {
    set fr [expr {[peek $::rg_label(r_aim)] < 4}]
    if {$fr != $right} { return [expr {$right ? "R" : "L"}] }
    return [expr {($t % 4 < 2) ? "A" : "-"}]
}
# the V9958's port writes in round 2 by site: port, PC and the bank its page shows (m2a_watch's) or "ram"
proc m2c_ioh {} {
    if {!$::m2c_go} return
    set pc [reg pc]
    set pg [expr {$pc >> 13}]
    set in ram
    if {$pg >= 2 && $pg <= 5} { set in [expr {[info exists ::m2a_cur($pg)] ? $::m2a_cur($pg) : "?"}] }
    set k [format "%02X %04X %s" [expr {$::wp_last_address & 255}] $pc $in]
    if {[info exists ::m2c_io($k)]} { incr ::m2c_io($k) } else { set ::m2c_io($k) 1; set ::m2c_iof($k) $::m2c_nt }
}
# the live enemies' list, "L n block:type.var@x,y" (every 100 ticks from the boss point, and at the end)
proc m2c_list {} {
    set l {}
    foreach b [m2c_blocks] {
        if {[peek $b] == 0} continue
        lappend l [format "%04X:%02X.%d@%d,%d%s" $b [peek [expr {$b + 1}]] [peek [expr {$b + 8}]] [m2c_w [expr {$b + 2}]] \
            [m2c_w [expr {$b + 4}]] [expr {[peek [expr {$b + 0x14}]] ? "d" : ""}]]
    }
    m2c_put "L $::m2c_nt $l"
}
# the live enemies of the slots' blocks (the street and up-high slots, map 2's crowd slots, the field slots, slot H)
proc m2c_enemies {{street 0}} {
    set l {}
    set bl [m2c_blocks]
    if {$street} { set bl [concat [list [lindex $bl 0]] [lrange $bl 3 11]] }
    foreach b $bl {
        if {[peek $b] == 0 || [peek [expr {$b + 0x14}]] != 0} continue
        if {[peek [expr {$b + 1}]] == 0x0E} continue
        if {$street && [m2c_w [expr {$b + 4}]] < 700} continue
        lappend l [m2c_w [expr {$b + 2}]]
    }
    return $l
}
proc m2c_blocks {} {
    set b0 [list $::rg_label(sl_blk) [expr {$::rg_label(sl_blk) + 0x29}] $::rg_label(H_BLK)]
    for {set i 0} {$i < 9} {incr i} { lappend b0 [expr {0xC760 + 0x29 * $i}] }
    for {set i 0} {$i < 5} {incr i} { lappend b0 [expr {$::rg_label(fo_blk) + 0x29 * $i}] }
    return $b0
}
proc m2c_count {} {
    set cx [expr {[m2c_w $::rg_label(cam_x)] + 240}]
    set cy [m2c_w $::rg_label(cam_y)]
    set nw 0
    set ne 0
    foreach b [m2c_blocks] {
        if {[peek $b] == 0 || [peek [expr {$b + 0x14}]] != 0} continue
        if {[lsearch -exact {1 2 3 4 5 9 29 43} [peek [expr {$b + 1}]]] < 0} continue
        incr ne
        set ex [m2c_w [expr {$b + 2}]]
        set ey [m2c_w [expr {$b + 4}]]
        if {$ex >= $cx && $ex < $cx + 288 && $ey >= $cy && $ey < $cy + 272} { incr nw }
    }
    return [list $nw $ne]
}
proc m2c_fight {t x st} {
    upvar #0 ::m2c_p p
    set vn $::m2c_vn
    set von [peek $vn]
    set vhp [peek [expr {$vn + 17}]]
    if {$von != 0 && $p(van) < 0} {
        set p(van) $t
        m2c_put "P $t van"
    }
    # the passengers: once the van has stopped (vn_on 3), the nearest live enemy on the street (y 700 or more) in
    # the street slot or a crowd slot (the lua's: only the passengers, +$23 bit 1; not the ledge thrower or the
    # gunmen up high, whom the first runs shot at for ever)
    set target -1
    if {$von == 3} {
        set best -1
        foreach ex [m2c_enemies 1] {
            set d [expr {abs($ex - $x)}]
            if {$best < 0 || $d < $best} { set best $d; set target $ex }
        }
    }
    set atvan [expr {$von == 1 && $vhp > 0 && $target < 0}]
    if {$st == 1 && $atvan && $p(jump) >= 0} {
        set n [expr {$t - $p(jump)}]
        return [expr {($n == 4 || $n == 12) ? "A" : "-"}]
    }
    if {$st != 0} { return - }
    if {$target >= 0} { return [m2c_shootat $t [expr {$target >= $x}]] }
    if {$x > 1346} { set p(back) 1 } elseif {$x <= 1332} { set p(back) 0 }
    if {$x < 1320} { set p(forth) 1 } elseif {$x >= 1330} { set p(forth) 0 }
    if {$p(back)} { return L }
    if {$p(forth)} { return R }
    if {$atvan} {
        if {[peek $::rg_label(r_aim)] >= 4} { return R }
        if {[peek $::rg_label(joy)] & 0x20} { return - }
        set p(jump) $t
        return J
    }
    if {[peek $::rg_label(r_aim)] >= 4} { return R }
    return -
}
proc m2c_rload {} {
    array unset ::m2c_rk
    set f [open $::m2c_rkeys]
    foreach line [split [read $f] \n] {
        if {[lindex $line 0] eq "T"} { set ::m2c_rk([lindex $line 1]) [lindex $line 3] }
    }
    close $f
}
# --- the events
proc m2c_due {} {
    if {!$::m2c_go} return
    set ix [reg ix]
    m2c_put [format "R %d %d %02X %d %d %d %d %d" $::m2c_nt [expr {$::wp_last_value - 1}] [peek $ix] [peek [expr {$ix + 1}]] \
        [m2c_w [expr {$ix + 2}]] [m2c_w [expr {$ix + 4}]] [m2c_w $::rg_label(cam_x)] [m2c_w $::rg_label(cam_y)]]
}
proc m2c_sq {} {
    if {!$::m2c_go} return
    m2c_put [format "Q %d %d %d %d" $::m2c_nt [expr {([reg bc] >> 8) & 255}] [expr {[reg bc] & 255}] [peek [reg hl]]]
}
proc m2c_came {} {
    if {!$::m2c_go} return
    m2c_put [format "N %d %d %d" $::m2c_nt [expr {([reg af] >> 8) & 255}] [peek $::rg_label(cur_slot)]]
}
proc m2c_gone {} {
    if {!$::m2c_go} return
    m2c_put [format "G %d %d %d" $::m2c_nt [expr {([reg bc] >> 8) & 255}] [expr {[reg bc] & 255}]]
}
proc m2c_sfx {} {
    if {!$::m2c_go} return
    m2c_put [format "S %d %02X" $::m2c_nt [expr {([reg af] >> 8) & 255}]]
}
proc m2c_mus {} {
    if {!$::m2c_go || ($::wp_last_value & 255) == 0} return
    m2c_put [format "M %d %02X" $::m2c_nt [expr {$::wp_last_value & 255}]]
}
proc m2c_hon {} {
    if {!$::m2c_go} return
    set v [expr {$::wp_last_value & 255}]
    if {[info exists ::m2c_hlast] && $::m2c_hlast == $v} return
    set ::m2c_hlast $v
    m2c_put [format "H %d %d" $::m2c_nt $v]
}
proc m2c_flow {} {
    if {!$::m2c_go} return
    set v [expr {$::wp_last_value & 255}]
    m2c_put "F $::m2c_nt $v"
    if {$v == 1 && $::m2c_mode in {clear replay} && ![info exists ::m2c_fend]} { set ::m2c_fend 1; after time 12 m2c_endf }
    if {$v == 2 && $::m2c_mode eq "over" && ![info exists ::m2c_fend]} { set ::m2c_fend 1; after time 70 m2c_endf }
}
proc m2c_endf {} {
    unset -nocomplain ::m2c_fend
    if {!$::m2c_ended} { m2c_put "P $::m2c_nt end"; v9r_end }
}
proc m2c_oedh {} {
    if {!$::m2c_go} return
    incr ::m2c_oed
    set ph [peek $::rg_label(ED_PH)]
    set ex [m2c_w $::rg_label(ED_X)]
    set ef [peek $::rg_label(ED_F)]
    if {$ph != 0 && $ex != 0 && $ef >= 1 && $ef <= 8} {
        if {[incr ::m2c_oedw] <= 40} { m2c_put "E $::m2c_nt $ph $ex $ef" }
    }
}
proc m2c_missh {} {
    if {!$::m2c_go} return
    set ix [reg ix]
    set k [format "%02X.%d" [peek [expr {($ix + 1) & 0xFFFF}]] [peek [expr {($ix + 8) & 0xFFFF}]]]
    if {[info exists ::m2c_miss($k)]} { incr ::m2c_miss($k) } else { set ::m2c_miss($k) 1; set ::m2c_mf($k) $::m2c_nt }
    set ::m2c_ml($k) $::m2c_nt
}
proc m2c_ldmir {} {
    if {!$::m2c_go} return
    if {[incr ::m2c_ldm] <= 40} { m2c_put [format "LM %d %04X" $::m2c_nt [m2c_w [reg sp]]] }
}
proc m2c_sat {} {
    if {!$::m2c_go} return
    binary scan [debug read_block memory 0x3D00 212] cu* lc
    set mx 0
    foreach c $lc { if {$c > $mx} { set mx $c } }
    set mh $mx
    set nh $::m2c_hudn
    if {$mx > 16 && $nh > 0} {
        binary scan [debug read_block memory 0x3400 [expr {4 * $nh}]] cu* sat
        for {set i 0} {$i < $nh} {incr i} {
            set y [expr {([lindex $sat [expr {4 * $i}]] + 1) & 255}]
            if {$y >= 240} { set y [expr {$y - 256}] }
            for {set l $y} {$l < $y + 16} {incr l} {
                if {$l >= 0 && $l < 212} { lset lc $l [expr {[lindex $lc $l] - 1}] }
            }
        }
        set mh 0
        foreach c $lc { if {$c > $mh} { set mh $c } }
    }
    m2c_lput "Y $::m2c_nt $mx $mh"
}
proc m2c_fin {} {
    if {$::m2c_ended} return
    set ::m2c_ended 1
    m2c_list
    m2c_flush
    m2c_lflush
    set f [open [file join $::m2c_out m2c_sum.txt] w]
    puts $f [format "end t %.4f ticks %d mode %s" [machine_info time] $::m2c_nt $::m2c_mode]
    foreach k [lsort [array names ::m2c_miss]] { puts $f "miss $k n $::m2c_miss($k) first $::m2c_mf($k) last $::m2c_ml($k)" }
    foreach k [lsort [array names ::m2c_io]] { puts $f "io $k n $::m2c_io($k) first $::m2c_iof($k)" }
    puts $f "obj_ed calls $::m2c_oed would_draw $::m2c_oedw obj_boom calls $::m2c_obm ld_mir $::m2c_ldm cya_held $::m2c_cyt"
    close $f
    set f [open [file join $::vq_out vq_io.txt] w]
    foreach key [lsort [array names ::vq_n]] { puts $f "$key n $::vq_n($key) first $::vq_first($key)" }
    close $f
    set t0 [expr {[info exists ::vq_t0] ? $::vq_t0 : 0}]
    vq_log [format "end %.3f writes %d faults %d message %s" [expr {[machine_info time] - $t0}] $::vq_writes $::vq_faults $::vq_msg]
}
