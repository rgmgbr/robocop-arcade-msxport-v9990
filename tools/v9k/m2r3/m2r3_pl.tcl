# tools/v9k/m2r3/m2r3_pl.tcl (m2r3, 2026-12-13): m2r2's courses (tools/v9k/m2r/m2r_pl.tcl, then
# tools/v9k/m2r2/m2r2_pl.tcl, sourced first) with more routines counted, for a cr2_seq session.
#   m2r3_cp {LABELS BANK NAMES ...}: each NAME's address from the labels file (a "NAME: equ $XXXX" line) appended to
#     m2r_cov_on's sites, counted per course in cov.txt with the time of its first run (BANK: the bank at A000h, sh_a
#     F241h; -1: page 0, any slot, as m2i3's m2i_cov.tcl counted wadr2 and sat_close2). NAME+K (K decimal) counts the
#     address K bytes on (m2i3's w2v0 gate at w2v0+4).
proc m2r3_cp {spec} {
    foreach {f b names} $spec {
        set h [open $f]
        set t [read $h]
        close $h
        foreach n $names {
            set off 0
            set nm $n
            if {[regexp {^(.*)\+(\d+)$} $n -> nm off]} {}
            if {[regexp -line "^$nm:\\s+equ \\\$(\[0-9a-fA-F\]+)" $t -> a]} {
                lappend ::m2r_cp $n [format 0x%04X [expr {[scan $a %x] + $off}]] $b
            } else {
                puts stderr "m2r3_cp: $nm not in $f"
            }
        }
    }
}
# page 0's sites (BANK -1): m2r_conm's own breakpoint for them has the condition "sh_a == -1" (never true); this
# wrapper adds one without a condition
if {[info procs m2r_conm_m2r3] eq ""} {
    rename m2r_conm m2r_conm_m2r3
    proc m2r_conm {cmd code result op} {
        m2r_conm_m2r3 $cmd $code $result $op
        if {[llength $cmd] < 2 || $code != 0} return
        foreach {n a b} $::m2r_cp { if {$b < 0} { debug set_bp $a {} "m2r_hit $n" } }
        if {$::m2r3_pon} { set ::m2r3_pn 0; debug set_bp $::m2r_ivc {(([debug read ioports 0xA8] >> 2) & 3) != 0} m2r3_pdf }
    }
}
# (item 4) map 2's play up to its end (STAGE CLEAR over the play, the jingle) as band dumps: every ::m2r3_pev-th VBL while
# st_map is 2, from each course's start when ::m2r3_pon is 1 (DIR/bands/pC_NNNNN, C the course)
set ::m2r3_pon 0
set ::m2r3_pev 30
proc m2r3_pdf {} {
    incr ::m2r3_pn
    if {$::m2r3_pn % $::m2r3_pev || [peek 0xE2DA] != 2} return
    m2r3_bdump p$::m2r_cn [format p%d_%05d $::m2r_cn $::m2r3_pn] $::m2r3_pn
}
# (item 2) band dumps after round 2's opening (the change's series, m2r_df) and after each new life's opening on map 2
# (m2r_df2): from the first VBL with the display on whose layer A has left D (R#17-R#20 not 224, 0, 0, 0 after a VBL
# on D with the display on: the opening's switch to the play's view; the display-off frames between a new life's
# closing and opening show the play's scroll for a frame) K VBLs on, K in ::m2r3_bk, rg_dump9 (tools/openmsx_game.tcl: one whole
# V9990 frame with its bands' palettes, .v9bands and .v9vars) into DIR/bands/ as chgN_K or lifeN_M_K, each with
# tools/v9k/m2k/m2k_hooks.tcl's line in DIR/bands/m2k_dumps.txt ("dump NAME n K t T camxw X camyw Y cam_y C s S scn
# K slots"), for tools/v9k/m2k/m2k_caps.py
set ::m2r3_bk {1 3 10 30 60 120 200}
# and during the opening itself (layer A on D with the display on after the display off: a new life's from its
# m2_lopen, the round's from READY?), K VBLs from its first such VBL, K in ::m2r3_ok: as NAME_oK
set ::m2r3_ok {20 45 60 100 130}
proc m2r3_onD {} {
    set r [debug read_block {Sunrise GFX9000 regs} 17 4]
    binary scan $r cu4 v
    return [expr {[lindex $v 0] == 224 && [lindex $v 1] == 0 && [lindex $v 2] == 0 && [lindex $v 3] == 0}]
}
proc m2r3_band {tag n} {
    set on [expr {([debug read {Sunrise GFX9000 regs} 8] & 0x80) != 0}]
    if {![info exists ::m2r3_st($tag)]} { set ::m2r3_st($tag) 0; set ::m2r3_off($tag) 0 }
    if {!$on} { set ::m2r3_off($tag) 1 }
    set st $::m2r3_st($tag)
    if {$st == 0 || $st == 1} {
        if {$on && [m2r3_onD]} {
            set ::m2r3_st($tag) 1
            if {$::m2r3_off($tag) && ![info exists ::m2r3_op($tag)]} { set ::m2r3_op($tag) $n }
            if {[info exists ::m2r3_op($tag)] && [lsearch -exact $::m2r3_ok [expr {$n - $::m2r3_op($tag)}]] >= 0} {
                m2r3_bdump $tag ${tag}_o[expr {$n - $::m2r3_op($tag)}] [expr {$n - $::m2r3_op($tag)}]
            }
            return
        }
        if {$st == 0 || !$on} return
        set ::m2r3_st($tag) [list 2 $n]
    }
    set k [expr {$n - [lindex $::m2r3_st($tag) 1] + 1}]
    if {[lsearch -exact $::m2r3_bk $k] < 0} return
    m2r3_bdump $tag ${tag}_$k $k
}
proc m2r3_bdump {tag name k} {
    set dir [file join [file dirname $::m2r_cout] bands]
    file mkdir $dir
    rg_dump9 [file join $dir $name] - $k
    set cx [k4f_w16 0x3911]
    set cy [k4f_w16 0x3913]
    set f [open [file join $dir m2k_dumps.txt] a]
    puts $f "dump $name n $k t [format %.4f [machine_info time]] camxw $cx camyw $cy cam_y [k4f_w16 0xE8DC] s [expr {$cx + $cy - 548}] scn [peek 0x3947] slots 10:0:0"
    close $f
}
if {[info procs m2r_df_m2r3] eq ""} {
    rename m2r_df m2r_df_m2r3
    proc m2r_df {} { set n $::m2r_dn; m2r_df_m2r3; m2r3_band chg$::m2r_cn $n }
    rename m2r_df2 m2r_df2_m2r3
    proc m2r_df2 {} {
        set n $::m2r_l2n
        set tag [file tail $::m2r_l2d]
        m2r_df2_m2r3
        m2r3_band $tag $n
    }
}
# (item 3) D4's start with its intro typed whole (the keys muted from x_game_init's 2-key press, as m2rpq mutes them from
# fl_go: back 4 s after x_rt_intro's run) and the change's series of dumps from that press (DIR/chgN: m2r_dstart):
# m2r3d4 on the FS-A1GT, m2r3d4s on the FS-A1ST (a D4 build: ::m2r3_vqdir its own vq_ folder)
proc cr2_m2r3d4 {pre o done} { set ::m2r_d4 1; set ::m2r_q 1; set ::m2r_go 0; set ::m2r3_d4 1; cr5_kr1 $pre $o $done M3D4 $::CR1_G 41 200 0 1 }
proc cr2_m2r3d4s {pre o done} { set ::m2r_d4 1; set ::m2r_q 1; set ::m2r_go 0; set ::m2r3_d4 1; cr5_kr1 $pre $o $done M3DS $::CR1_S 41 200 0 1 }
set ::m2r3_d4 0
if {[info procs m2r_d4hit_m2r3] eq ""} {
    rename m2r_d4hit m2r_d4hit_m2r3
    proc m2r_d4hit {} {
        m2r_d4hit_m2r3
        if {!$::m2r3_d4} return
        m2r_mutei
        set ::m2r_mute 1
        # (not cr2_press0 {}: it releases row 0 too, the 2 key the game reads after this breakpoint)
        keymatrixup 8 0xFF
        keymatrixup 4 0x04
        if {![info exists ::m2r_dn]} { m2r_dstart }
    }
}
# (item 5) the front after map 2's game over (the name entry when the score is at least the tenth's: FAR15 bt_over, then
# restart's mode 4) or its end: from fl_go's first run with st_map 2 (m2_over's or the end's), rg_dump9_now every second
# from 2 s to 50 s into DIR/frontN/fSS (the front's own interrupt routine runs there: no VBL series), and at each time
# of ::m2r3_fq (fractions: DIR/frontN/qNNNN, the time x 100)
if {[info procs m2r_hit_m2r3] eq ""} {
    rename m2r_hit m2r_hit_m2r3
    proc m2r_hit {n} {
        m2r_hit_m2r3 $n
        if {$n eq "fl_go" && [peek 0xE2DA] == 2 && ![info exists ::m2r3_fr($::m2r_cn)]} {
            set ::m2r3_fr($::m2r_cn) [file join [file dirname $::m2r_cout] front$::m2r_cn]
            file mkdir $::m2r3_fr($::m2r_cn)
            for {set s 2} {$s <= 50} {incr s} { after time $s [list m2r3_fdump $::m2r_cn $s] }
            foreach s $::m2r3_fq { after time $s [list m2r3_fdump $::m2r_cn $s] }
        }
    }
}
set ::m2r3_fq {}
proc m2r3_fdump {cn s} {
    if {$cn != $::m2r_cn} return
    set f [open [file join $::m2r3_fr($cn) state.txt] a]
    puts $f [format "F %s %.4f map %d round %d score %02X%02X%02X%02X lives %d pc %04X sha %d r8 %02X r6 %02X" $s [machine_info time] \
        [peek 0xE2DA] [peek 0xE2DB] [peek 0xE444] [peek 0xE445] [peek 0xE446] [peek 0xE447] [peek 0xE0BF] [reg PC] [peek 0xF241] \
        [debug read {Sunrise GFX9000 regs} 8] [debug read {Sunrise GFX9000 regs} 6]]
    close $f
    if {$s == int($s)} { set nm [format f%02d [expr {int($s)}]] } else { set nm [format q%04d [expr {round($s * 100)}]] }
    rg_dump9_now [file join $::m2r3_fr($cn) $nm] - $s
}
# (item 6) tools/v9k/v9quiet.tcl on every course of the session (::m2r3_vq 1): armed as vq_go arms it (its write
# watch and the renderer's start, its checks every 60 s and 8 s after each x_flow_go) once the cartridge is in, without
# vq_init's removal of the breakpoints the other hooks set; OUT = DIR/vqN; vq_io.txt and the end's line at ::m2r3_vqend
# s after the arming (a course of 450 s: 440). x_flow_go and FAR2_BANK from the inserted ROM's own labels (PRE.far2.labels,
# PRE.labels), else from ::m2r3_vqdir (a vq_ folder: game_v9k.labels, game_v9k.far2.labels). Here the checks run every
# 20 s up to ::m2r3_vqend and vq_finish never comes (it pauses the machine): vq_io.txt is written at each check, with
# "io t T writes N wp W" in vq_res.txt (W: the watch's watchpoints still set, the watch's own control). tools/v9k/v9quiet.tcl is sourced first in the session (it sources
# tools/openmsx_game.tcl again: before the files that wrap that file's procs)
set ::m2r3_vq 0
set ::m2r3_vqend 440
proc m2r3_oncart {cmd code result op} {
    if {!$::m2r3_vq || $code != 0} return
    set out [file join [file dirname $::m2r_cout] vq$::m2r_cn]
    file mkdir $out
    foreach f [glob -nocomplain -directory $out vq_*.txt] { file delete $f }
    set ::vq_out $out
    set ::vq_armed 0
    set ::vq_latch 0
    set ::vq_writes 0
    set ::vq_faults 0
    set ::vq_msg no
    set ::vq_end 100000
    set ::vq_checks {}
    for {set t 20} {$t <= $::m2r3_vqend} {incr t 20} { lappend ::vq_checks $t }
    # the inserted ROM's own labels (PRE.rom: PRE.far2.labels, PRE.labels), else ::m2r3_vqdir's
    set pre [file rootname [lindex $cmd 2]]
    if {[file exists $pre.far2.labels]} {
        set ::vq_flow [vq_label $pre.far2.labels x_flow_go]
        set ::vq_flowbank [vq_label $pre.labels FAR2_BANK]
    } else {
        set ::vq_flow [vq_label [file join $::m2r3_vqdir game_v9k.far2.labels] x_flow_go]
        set ::vq_flowbank [vq_label [file join $::m2r3_vqdir game_v9k.labels] FAR2_BANK]
    }
    array unset ::vq_n
    array unset ::vq_first
    vq_watch
}
proc m2r3_vqon {dir} {
    set ::m2r3_vqdir $dir
    set ::m2r3_vq 1
    if {[lsearch -exact [trace info execution carta] {leave m2r3_oncart}] < 0} { trace add execution carta leave m2r3_oncart }
}
if {[info procs vq_check_m2r3] eq ""} {
    rename vq_check vq_check_m2r3
    proc vq_check {t} {
        vq_check_m2r3 $t
        set f [open [file join $::vq_out vq_io.txt] w]
        foreach key [lsort [array names ::vq_n]] { puts $f "$key n $::vq_n($key) first $::vq_first($key)" }
        close $f
        set nw 0
        foreach {n i} [debug watchpoint list] { if {[string match "*vq_w*" $i]} { incr nw } }
        vq_log [format "io t %.3f writes %d wp %d" [expr {[machine_info time] - $::vq_t0}] $::vq_writes $nw]
    }
}
# (item 5) tlg: tle's course (tools/v9k/m2a/m2a_tl.tcl: map 1 by tick, the cadence forced, RoboCop's energy kept, KRGF's
# keys at the street's end) on to map 2, where the energy is no longer kept and is put at 1 at each tick (a death at each
# hit) up to the game over; the front by K4f's walk keys (they run to END: the name entry, START); then the new game's
# play on map 1 (its first tick with st_map 1 after a play on map 2: ::m2r3_tlp) by tick as tle's play 1, its energy
# kept from 0 and its pictures dumped as tle's play 1's (p1tNNNNN: every 50th tick, every 25th in ED-209's fight, the
# first 24 with his punch's spark). "P t play tick st_map st_round lives score" lines in OUT/TLG/m2r3_tl.txt at each
# play's first tick. tools/v9k/m2r3/m2r3_tlg.py makes OUT/TLG1 (that play as play 1) for tools/v9k/m2a/m2a_tlc.py.
set ::m2r3_tlg 0
proc cr2_tlg {pre o done} {
    set ::tl_cad 1; set ::tl_kr 1; set ::tl_dfrom 50; set ::tl_dto 6000; set ::tl_pfrom 0
    set ::m2r3_tlg 1; set ::m2r3_tlp -1; set ::m2r3_tlm2 0; set ::m2r3_tlq -1
    tl_go $pre $o $done TLG 420
}
if {[info procs tl_ri3_m2r3] eq ""} {
    rename tl_ri3 tl_ri3_m2r3
    proc tl_ri3 {} {
        if {$::m2r3_tlg && $::tl_play > 0 && [peek 0xCE05] != 2} {
            set m [peek 0xE2DA]
            if {$::m2r3_tlq != $::tl_play} {
                set ::m2r3_tlq $::tl_play
                set f [open [file join $::v9r_out m2r3_tl.txt] a]
                puts $f [format "P %.4f %d %d %d %d %d %02X%02X%02X%02X" [machine_info time] $::tl_play $::tl_tick $m [peek 0xE2DB] \
                    [peek 0xE0BF] [peek 0xE444] [peek 0xE445] [peek 0xE446] [peek 0xE447]]
                close $f
            }
            if {$m == 2 && $::m2r3_tlp < 0} {
                set ::m2r3_tlm2 1
                set ::tl_kr 0
                if {[peek $::rg_label(r_energy)] > 1} { poke $::rg_label(r_energy) 1 }
            } elseif {$m == 1 && $::m2r3_tlm2 && $::m2r3_tlp < 0} {
                set ::m2r3_tlp $::tl_play
                set ::tl_kr 1
                set ::tl_emax 0
                set ::tl_nspk 0
            }
        }
        tl_ri3_m2r3
    }
}
if {[info procs tl_up_m2r3] eq ""} {
    rename tl_up tl_up_m2r3
    proc tl_up {} {
        if {!$::m2r3_tlg} { tl_up_m2r3; return }
        set n [k4f_w16 0x3902]
        if {![dict exists $::tl_pq $n]} return
        lassign [dict get $::tl_pq $n] p t sv
        set ::tl_pq [dict filter $::tl_pq script {k v} { expr {$k > $n} }]
        tl_put [format "U %.4f %d %d %d" [machine_info time] $p $t [k4f_w16 0x3902]]
        if {$p != $::m2r3_tlp || $t < $::tl_dfrom || $t > $::tl_dto || [dict exists $::tl_done $p,$t]} return
        set want [expr {$t % 50 == 0 || ($::tl_kr && $t % 25 == 0 && [peek $::rg_label(ED_PH)] != 0)}]
        if {!$want && $::tl_kr && $::tl_nspk < 24 && $sv != 0} {
            set want 1
            incr ::tl_nspk
            tl_put [format "K %.4f %d %d" [machine_info time] $p $t]
        }
        if {$want} {
            dict set ::tl_done $p,$t 1
            rg_dump9 [file join $::v9r_out [format p1t%05d $t]] - $t
        }
    }
}
if {[info procs cr2_tloff_m2r3] eq ""} {
    rename cr2_tloff cr2_tloff_m2r3
    proc cr2_tloff {pre o done} { set ::m2r3_tlg 0; cr2_tloff_m2r3 $pre $o $done }
}
