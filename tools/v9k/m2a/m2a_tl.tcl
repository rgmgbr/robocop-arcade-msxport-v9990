# tools/v9k/m2a/m2a_tl.tcl (m2a, 2026-12-12): the tick-locked courses, for map 1's play compared tick by tick across
# builds whose timing differs (the integration's harness, R/tcl/intlib.tcl, kept here for m2c and later steps).
# In an openMSX session: source this file; then cr2_seq {{KIND PRE OUT/} ...} DONE (PRE: the build's path less .rom:
# PRE.rom, PRE.far31.labels and PRE.far24g.labels, as tools/v9k/cr1/cr1_go.tcl cr1_rl). Compare two runs with
# tools/v9k/m2a/m2a_tlc.py.
#   tl   TM3B's tick-locked walk (FS-A1GT + gfx9000 + moonsound, seed 41, K4f's walk keys to start the game, 200 s): in
#        the play each tick's input is set at msx/input.asm ri3 from the tick's number (right, right+fire every 6
#        ticks, a jump every 25th), so that a build whose timing moves sees the same keys at the same ticks.
#        OUT/TL/tl.txt  "R t play"  at v9_round;  "T t play tick E020-E03F D620-D67F E9F8-E9FF E040-E3FF"  at each
#                       tick's ri3;  "U t play tick npic"  at each upload's return (v9_pic - 1: the blank's upload of
#                       the picture v9_pic built last, v9_npic), the tick that picture shows (the tick at the entry
#                       of the v9_pic that built it: the next tick's v9_pic may be waiting by then, m2a's fix)
#        OUT/TL/p1tNNNNN.*  rg_dump9 of the first play's pictures whose tick is a multiple of 50, up to 1750
#   tlc  tl with the cadence forced: at msx/frame.asm cad_set (A = the frames the last picture took) A is set to 2 in
#        the play, so that every picture runs one tick whatever its time ("C t play tick A" logs the real A). Both
#        builds then run the same ticks to the same pictures: their logic and pictures compare tick by tick apart
#        from the timing (OUT/TLC).
#   tle  (m2a's review) tlc through ED-209's fight, 245 s (the play's first 200 s, before its TIME-out): RoboCop's
#        energy kept (at each tick's ri3, back to its most); at the street's end (cam_x + 256 >= 1536) while ED-209
#        has not come (ED_PH 0) the keys become KRGF's pattern by ticks (60 left, 60 right, firing every other 6), so
#        that the walkers on both sides die and ED-209 comes; dumps at every 50th tick, and every 25th while ED_PH is
#        not 0, up to tick 6000 (OUT/TLE/p1tNNNNN.*), and of the first 24 pictures that show his punch's spark (pk_vis
#        at the entry of the v9_pic that built the picture, the tick's own: at the upload's return the next tick may
#        have run; "K t play tick" in tl.txt); K4l's sampler (tools/v9k/k4l/k4l_prof.tcl) for 20 s from tick ::tl_pfrom (400; 0: none)
#        into OUT/TLE/k4l_prof.txt (tools/v9k/k4l/k4l_prof.py STEM OUT --win 0 999).
#   tloff  ends the tick-locked logging (the next course of the session runs without it).
# A session's first course lost its first poke until tools/openmsx_game.tcl's fix of m2a's review (its peek and peek16
# made before openMSX's own, whose load at the first poke then failed): KRGF's first energy refill (other keys from
# line 24 of k4i_keys.txt), the TLE's at tick 26. Logs made before that fix compare only between runs at the same
# place in their sessions; with it, KRGF first in a session gives CR6's 6th-course logs of test ROM 44 (m2a's fix, e4).
source [file join [file dirname [file normalize [info script]]] .. cr5 cr5_kr.tcl]

# (m2a part 2) the run's end: v9r_end sets a breakpoint at the V9990 dispatcher's exit (tools/openmsx_game.tcl
# rg_v9stub). When the game has left the dispatcher at that moment (KRGF alone in a session on test ROM 44: the round's
# end at 410 s) rg_v9stub finds none and, with no ::v9b_at from an earlier run of the session, v9r_end failed and the
# machine ran on. Here: with no dispatcher the run ends at once (as tools/v9k/cr2/cr2_go.tcl cr2_vend does), and one
# emulated second after the breakpoint is set it ends anyway (v9r_log "forced end")
proc v9r_end {} {
    if {[rg_v9stub]} {
        set ::v9r_bp [debug set_bp [lindex $::v9b_at 1] {} v9r_take]
        after time 1 [list m2a_vforce $::v9r_out]
    } else {
        v9r_log "no dispatcher: end at once"
        set ::v9r_bp [debug set_bp 0xFFFF {} {}]
        v9r_take
    }
}
proc m2a_vforce {o} {
    if {$o eq $::v9r_out && ![file exists [file join $o v9r_res.txt]]} { v9r_log "forced end"; v9r_take }
}

set ::tl_on 0
set ::tl_cad 0
set ::tl_kr 0
set ::tl_dfrom 50
set ::tl_dto 1750
set ::tl_pfrom 0
proc tl_seg8 {} { expr {([debug read ioports 0xFC] & 0x1F) == 8} }
proc tl_put {line} { puts $::tl_fh $line }
proc tl_clean {} {
    catch {foreach {n i} [debug breakpoint list] { debug breakpoint remove $n }}
    catch {foreach {n i} [debug watchpoint list] { debug watchpoint remove $n }}
    catch {foreach {n i} [debug condition list] { debug condition remove $n }}
    set ::v9b_bp ""; set ::v9b_q {}; set ::v9b_st wait; set ::v9b_stk {}
}
proc tl_arm {} {
    catch {close $::tl_fh}
    set ::tl_fh [open [file join $::v9r_out tl.txt] w]
    set ::tl_play 0; set ::tl_tick 0; set ::tl_pq [dict create]; set ::tl_done [dict create]; set ::tl_emax 0; set ::tl_nspk 0
    debug set_bp $::rg_label(v9_round) {[pc_in_slot 3 0] && [tl_seg8]} tl_round
    debug set_bp $::rg_label(ri3) {} tl_ri3
    debug set_bp $::rg_label(v9_pic) {[pc_in_slot 3 0] && [tl_seg8]} tl_pic
    debug set_bp $::tl_upret {[pc_in_slot 3 0] && [tl_seg8]} tl_up
    if {$::tl_cad} { debug set_bp $::rg_label(cad_set) {} tl_cadbp }
    if {$::tl_pfrom > 0} { set ::k4l_win {}; k4l_arm }
}
proc tl_round {} { incr ::tl_play; set ::tl_tick 0; set ::tl_pq [dict create]; tl_put [format "R %.4f %d" [machine_info time] $::tl_play] }
proc tl_ri3 {} {
    if {$::tl_play == 0 || [peek 0xCE05] == 2} return
    incr ::tl_tick
    # (an error here would leave the game's own keys at this tick: logged, "E t play tick message")
    if {[catch tl_ri3a err]} { catch {tl_put [format "E %.4f %d %d %s" [machine_info time] $::tl_play $::tl_tick [string map {"\n" " | "} [string range $::errorInfo 0 400]]]} }
}
proc tl_ri3a {} {
    set ph [expr {$::tl_tick / 6}]
    set c [expr {($ph & 1) ? 24 : 8}]
    if {$ph % 25 == 24} { set c [expr {$c | 32}] }
    if {$::tl_kr} {
        set e [peek $::rg_label(r_energy)]
        if {$e > $::tl_emax} { set ::tl_emax $e } elseif {$e < $::tl_emax} { poke $::rg_label(r_energy) $::tl_emax }
        if {[k4f_w16 $::rg_label(cam_x)] + 256 >= 1536 && [peek $::rg_label(ED_PH)] == 0} {
            set c [expr {(($ph / 10) & 1) ? 8 : 4}]
            if {$ph & 1} { set c [expr {$c | 16}] }
        }
        if {$::tl_pfrom > 0 && $::tl_tick == $::tl_pfrom} { k4l_on [expr {[machine_info time] + 20.0}] }
    }
    reg c $c
    tl_put [format "T %.4f %d %d %s %s %s %s" [machine_info time] $::tl_play $::tl_tick [k4f_hex 0xE020 32] [k4f_hex 0xD620 96] [k4f_hex 0xE9F8 8] [k4f_hex 0xE040 960]]
}
# (m2a's fix) each picture's tick and spark flag kept by its number (v9_npic + 1 at its v9_pic's entry), for its upload
# at the next blank: the main loop may have run the next tick and entered the next v9_pic by then (the dump was named
# after that next tick: 1 to 2 % of the pictures in the TLC, other dumps in the two builds)
proc tl_pic {} { dict set ::tl_pq [expr {[k4f_w16 0x3902] + 1}] [list $::tl_play $::tl_tick [peek $::rg_label(pk_vis)]] }
proc tl_up {} {
    set n [k4f_w16 0x3902]
    if {![dict exists $::tl_pq $n]} return
    lassign [dict get $::tl_pq $n] p t sv
    set ::tl_pq [dict filter $::tl_pq script {k v} { expr {$k > $n} }]
    tl_put [format "U %.4f %d %d %d" [machine_info time] $p $t [k4f_w16 0x3902]]
    if {$p != 1 || $t < $::tl_dfrom || $t > $::tl_dto || [dict exists $::tl_done $p,$t]} return
    set want [expr {$t % 50 == 0 || ($::tl_kr && $t % 25 == 0 && [peek $::rg_label(ED_PH)] != 0)}]
    if {!$want && $::tl_kr && $::tl_nspk < 24 && $sv != 0} {
        # (tle) his punch's spark in this picture (pk_vis): a dump too, the first 24 such pictures ("K t play tick")
        set want 1
        incr ::tl_nspk
        tl_put [format "K %.4f %d %d" [machine_info time] $p $t]
    }
    if {$want} {
        dict set ::tl_done $p,$t 1
        rg_dump9 [file join $::v9r_out [format p%dt%05d $p $t]] - $t
    }
}
proc tl_cadbp {} {
    if {$::tl_play == 0 || [peek [expr {$::rg_label(cad_set)}]] != 0x47} return
    tl_put [format "C %.4f %d %d %d" [machine_info time] $::tl_play $::tl_tick [reg a]]
    reg a 2
}
if {[info procs tl_arm0] eq ""} { rename k4f_arm tl_arm0 }
proc k4f_arm {} { tl_arm0; if {$::tl_on} { tl_arm } }
proc tl_go {pre o done name end} {
    set ::W [file dirname $o]
    set ::cr2_kr_on 0
    tl_clean
    set LB [cr1_rl $pre]
    set ::tl_upret [expr {[dict get [k4f_labels $pre.far31.labels] v9_pic] - 1}]
    set ::tl_on 1
    file delete -force $done
    k4g_chain [list [list ${o}$name "set ::k4m_var w; set ::k4m_from 0; unset -nocomplain ::k4f_walkend; k4f_run $LB $::CR1_G ${o}$name 41 $end walk {} {}"]] $done
}
proc cr2_tl {pre o done} { set ::tl_cad 0; set ::tl_kr 0; set ::tl_dfrom 50; set ::tl_dto 1750; set ::tl_pfrom 0; tl_go $pre $o $done TL 200 }
proc cr2_tlc {pre o done} { set ::tl_cad 1; set ::tl_kr 0; set ::tl_dfrom 50; set ::tl_dto 1750; set ::tl_pfrom 0; tl_go $pre $o $done TLC 200 }
proc cr2_tle {pre o done} { set ::tl_cad 1; set ::tl_kr 1; set ::tl_dfrom 50; set ::tl_dto 6000; set ::tl_pfrom 400; tl_go $pre $o $done TLE 245 }
proc cr2_tloff {pre o done} { set ::tl_on 0; set ::tl_cad 0; set ::tl_kr 0; set ::tl_pfrom 0; catch {close $::tl_fh}; tl_clean; set f [open $done w]; puts $f done; close $f }
