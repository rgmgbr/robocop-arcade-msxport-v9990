# tools/v9k/tm3i/ti.tcl (TM3I, 2026-12-03): tools/v9k/tm3h/th.tcl's runs, fixed and extended. Set ::env(SP) (the
# scratchpad holding v9k/tm3c), source this file, then: tc_init OUT; set ::tc_q {{TAG ROM LABELS MACHINE SEED MODE} ...};
# tc_next. tools/v9k/tm2c.tcl's game run underneath (START at 10 s, 15 s with the moonsound; the play; a game over
# forced 12.5 s after PLAY; at x_flow_go the score 800,000).
#   gameA  a dump at every changed front frame from 10.3 to 28.8 s (power-on's front: the attract, its pages, the
#          story); the end at 31 s.
#   gameB  a dump at every changed front frame from GAMEOVER on (the high-score page, the typing, the attract).
#   entry  gameB with the score 99,999,990 at x_flow_go instead (the first place in the table) and front_mode poked to 4
#          at x_front's entry after GAMEOVER (the test ROMs' restart clears modes 2-4: msx/rsclr_far.asm K3c, so that
#          the name entry is reached only so, the same way in both builds; nothing of it in the ROM), and
#          attack (space, 0.2 s) pressed 1.5, 2.5, 3.5, 4.5, 5.5 and 6.5 s after the entry's first VBL (every cursor
#          place), the same moments in both builds when the entry starts at the same frame.
#   reset  START at 15 s, the reset button (openMSX's reset) at 33 s (its result and PC logged: RESET lines), START
#          again at 48 s, the end at 70 s; the dumps from 33 to 66 s.
#   meas   gameB with no dump: the events alone; emeas: entry, rmeas: reset with no dump.
# OUT/TAG.ev: E lines (time, the event, vbl_count, B, CE) at the front's events; epoch = x_front's return from
# msx/v9k/v9boot.asm v9b_fblk (x_front+12: the palette black in a vertical blank); X lines (time, vbl_count, CE, the
# V9938 command's 15 bytes) at each command the front's layer is given; F lines at each front frame (fv_vbl, FV_VBL):
# dumped or the same. th.tcl's events were logged before START and from FRONT (tc_s 6) alone; here from GAMEOVER too.
set SP $::env(SP)
set K $SP/v9k/tm3c
source $K/tools/v9k/tm2c.tcl
proc th_log {s} { puts $::th_fh $s; flush $::th_fh }
# (TM3I) openMSX's `after info` gives lines "after#N: time T command": th.tcl's `foreach id [after info]` took every word
# as an id, and `after cancel WORD` cancels the events whose command is WORD (tc_start, tc_poll, ...): its reset mode
# lost its own events. Here an event is cancelled by its id alone (the line's first word, by regexp: a command with
# quotes, as tm2c.tcl's PACE, is no Tcl list), when its line matches one of the patterns.
proc ti_cancel {pats} {
    foreach line [split [after info] \n] {
        foreach p $pats {
            if {[string match $p $line] && [regexp {^(after#[0-9]+):} $line -> id]} { after cancel $id; break }
        }
    }
}
if {[info procs tc_go0] eq ""} { rename tc_go tc_go0 }
if {[info procs tc_fvbl0] eq ""} { rename tc_fvbl tc_fvbl0 }
if {[info procs tc_flow0] eq ""} { rename tc_flow tc_flow0 }
proc tc_go {} {
    set mode $::TCMODE
    if {$mode in {reset rmeas gameA gameB entry meas emeas}} { set ::TCMODE game }
    tc_go0
    set ::TCMODE $mode
    catch {close $::th_fh}
    set ::th_fh [open [file join $::tc_out $::TCTAG.ev] w]
    set ::th_v ""; set ::th_r ""; set ::th_p ""
    unset -nocomplain ::ti_fm4 ::ti_ent
    tc_lab $::TCLAB.far3.labels ::L3
    tc_lab $::TCLAB.far32.labels ::L32
    tc_lab $::TCLAB.far15.labels ::L15
    set c "\[peek $::L(sh_a)\] == $::L3(FAR3_BANK)"
    foreach n {fs_dark fs_waitz fs_slide fs_pal fs_flash fs_type fr_story fr_spic bp_screen bp_type fr_film x_front fr_out fr_isr fr_pq fx_hmmv fr_title txt_draw zj_end} {
        if {[info exists ::L3($n)]} { debug set_bp $::L3($n) $c [list th_ev $n] }
    }
    debug set_bp [expr {$::L3(x_front) + 12}] $c [list th_ev epoch]
    set c15 "\[peek $::L(sh_a)\] == $::L15(FAR15_BANK)"
    debug set_bp $::L15(x_bt_entry) $c15 ti_entry
    debug set_bp $::L15(x_bt_over) $c15 ti_over
    debug set_bp $::L32(fv_exec) {} th_cmd
    tc_lab $::TCLAB.far30.labels ::L30
    set c30 "\[peek $::L(sh_a)\] == $::L30(FAR30_BANK)"
    foreach n {v9b_fblk vb_palw vbp2 vf_p1} {
        if {[info exists ::L30($n)]} { debug set_bp $::L30($n) $c30 [list th_ev $n] }
    }
    proc ::th_front {} { expr {$::tc_s < 2 || $::tc_s >= 5} }
    ti_cancel {*tc_end*}
    switch $mode {
        gameA { after time 31.0 tc_end }
        reset - rmeas { after time 33.0 th_reset; after time 48.0 tc_start; after time 70.0 tc_end }
        default { after time 120.0 tc_end }
    }
}
proc tc_flow {} {
    if {$::TCMODE ni {entry emeas}} { tc_flow0; return }
    if {[peek $::L(flow)] != 2 || [info exists ::tc_scored]} return
    set ::tc_scored 1
    set i 0
    foreach b {0x99 0x99 0x99 0x90} { poke [expr {$::L(score) + $i}] $b; incr i }
    tc_log [format "SCORE %.3f 99,999,990" [machine_info time]]
}
proc ti_over {} {
    set s ""; set t ""
    for {set i 0} {$i < 4} {incr i} {
        append s [format %02X [peek [expr {$::L(score) + $i}]]]
        append t [format %02X [peek [expr {$::L(hs_tab) + 9 * 16 + 8 + $i}]]]
    }
    tc_log [format "BTOVER %.3f score %s tenth %s" [machine_info time] $s $t]
}
proc ti_entry {} {
    th_ev bt_entry
    tc_log [format "ENTRY %.3f" [machine_info time]]
    if {$::TCMODE ni {entry emeas}} return
    set ::ti_ent 1
}
proc th_ev {n} {
    if {![th_front]} return
    if {$n eq "x_front" && $::TCMODE in {entry emeas} && $::tc_s >= 5 && ![info exists ::ti_fm4]} {
        set ::ti_fm4 1
        poke $::L(front_mode) 4
        tc_log [format "MODE4 %.6f" [machine_info time]]
    }
    th_log [format "E %.6f %s vbl %d b %d ce %d" [machine_info time] $n [peek $::L(vbl_count)] [reg b] [expr {[debug read ioports 0x65] & 1}]]
}
proc th_cmd {} {
    if {![th_front]} return
    set b $::L32(fv_cmdb); set s ""
    for {set i 0} {$i < 15} {incr i} { append s [format %02X [peek [expr {$b + $i}]]] }
    th_log [format "X %.6f vbl %d ce %d %s" [machine_info time] [peek $::L(vbl_count)] [expr {[debug read ioports 0x65] & 1}] $s]
}
proc th_reset {} {
    ti_cancel {*tc_over* *PACE* *tc_state*}
    set ::tc_s 0
    set e [catch {reset} err]
    set m [format "RESET %.6f catch %d {%s} pc %04X" [machine_info time] $e $err [reg pc]]
    th_log $m; tc_log $m
}
proc tc_fvbl {} {
    tc_fvbl0
    set t [machine_info time]
    if {[info exists ::ti_ent] && $::ti_ent == 1} {
        set ::ti_ent 2
        th_log [format "E %.6f entry_vbl vbl %d" $t [peek $::L(vbl_count)]]
        foreach d {1.5 2.5 3.5 4.5 5.5 6.5} { after time $d {rg_press A; after time 0.2 {rg_press -}} }
    }
    switch $::TCMODE {
        meas - emeas - rmeas { return }
        reset { if {$t < 33.0 || $t > 66.0} return }
        gameA { if {$t < 10.30 || $t > 28.80} return }
        gameB - entry { if {$::tc_s < 5} return }
        default { if {!(($t >= 10.30 && $t <= 28.80) || $::tc_s >= 5)} return }
    }
    set n [format f%08.4f $t]
    set v [debug read_block {Sunrise GFX9000 VRAM} 0 0x80000]
    set r [debug read_block {Sunrise GFX9000 regs} 0 64]
    set p [debug read_block {Sunrise GFX9000 palette} 0 256]
    if {$v eq $::th_v && $r eq $::th_r && $p eq $::th_p} { th_log "F $n same"; return }
    set ::th_v $v; set ::th_r $r; set ::th_p $p
    rg_dump9_now [file join $::tc_dir $n] - $::tc_nt
    th_log "F $n dump"
}
