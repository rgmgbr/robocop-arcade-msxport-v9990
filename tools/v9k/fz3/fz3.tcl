# FZ3 (2026-12-04): the drift runs through GAME OVER, the record and the name entry, then the front and an attract
# cycle, on test ROM 34's build. FZ1's tools/v9k/fz1/fz.tcl (every 1/60 s of emulated time: PC, IFF, SP, vbl_count,
# the V9990's registers; FREEZE after 120 still samples; GATE: the front's routine entered with ISR_RAM's bytes not its
# own; the drift variants), FZ2's tools/v9k/fz2/fz2.tcl (START at 10 s; the record's and the entry's events; the name
# typed; RFI: rfi_on entered with pcm_fr set; PCMFR: pcm_fr's writes; SQ: the effects queued), and here:
# - TM3O's forced game over (tools/v9k/tm3o/ga.tcl): at logic tick FO_N (360, counted from the game's start) lives 1,
#   energy 0 and the death as msx/shots.asm r_jumpcheck's rj0 starts it; once more at FO_N + 450 if no record came;
#   with it the score 99,999,990 (the first place in the table: tools/v9k/tm3i/ti.tcl's entry mode);
# - the name entry reached as ti.tcl's entry mode reaches it: front_mode poked to 4 at x_front's entry after the
#   record (the test ROMs' restart clears modes 2-4: msx/rsclr_far.asm K3c; nothing of it in the ROM);
# - the name's keys only while the entry runs (it ends at the front's first picture after it: ENTRY-END), so that no
#   key reaches the front (attack is START there);
# - V9990 dumps (tools/openmsx_game.tcl rg_dump9_now): hud (tick 300, in play), entry0 (the entry's first 'A'),
#   entryN (after each letter), the front's first title, story, film and BEST PLAYERS pictures after the entry;
# - the sampler guarded: an error in a sample is logged (ERR, the first 5) and the sampling goes on; SAMPLES at the
#   end: the samples taken against the samples the time asks for. (FZ3, V) A session's first poke loads openMSX's
#   _disasm.tcl, whose "namespace import disasm::*" fails there ("can't import command peek16: already exists"): FZ2's
#   GD1 sampler stopped so after one sample; fz_go now takes that error in a catch.
# Usage: source tools/v9k/fz3/fz3.tcl; set ::fz_out DIR; set ::fz_q {{TAG PREFIX drift|drift2 0 SECONDS}}; fz_next
source /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/v9k/m1c/tools/v9k/fz1/fz.tcl
proc fz_start {} { fz_log [format "START-SKIPPED %.4f" [machine_info time]] }
if {[info procs fz_go_fz1] eq ""} { rename fz_go fz_go_fz1 }
if {[info procs fz_ev_fz1] eq ""} { rename fz_ev fz_ev_fz1 }
if {[info procs fz_frame_fz1] eq ""} { rename fz_frame fz_frame_fz1 }
if {[info procs fz_end_fz1] eq ""} { rename fz_end fz_end_fz1 }
set ::FO_N 360
proc fz_go {} {
    set ::fz3_ne 0; set ::fz3_ent 0; set ::fz3_ov 0; set ::fz3_bto 0; set ::fz3_hud 0; set ::fz3_nd 0
    array unset ::fz3_pic; unset -nocomplain ::fz3_fm4
    fz_go_fz1
    if {[catch {poke $::L(lives) [peek $::L(lives)]} e]} { fz_log "FIRST-POKE [lindex [split $e \n] 0]" }
    fz_lab $::FP.far15.labels ::L15
    fz_lab $::FP.snd.labels ::LS
    set c15 "\[peek $::L(sh_a)\] == $::L15(FAR15_BANK)"
    foreach n {x_bt_over x_bt_entry} { debug set_bp $::L15($n) $c15 [list fz3_bt $n] }
    set f [open $::FP.snd.bin rb]; fconfigure $f -translation binary; seek $f [expr {$::LS(rfi_on) - 0x8000}]
    set ::fz2_rs [read $f 4]; close $f
    set ::fz2_rfi 0
    debug set_bp $::LS(rfi_on) "\[debug read_block memory $::LS(rfi_on) 4\] eq \$::fz2_rs && \[peek $::L(pcm_fr)\] != 0" fz2_rfi
    debug set_watchpoint write_mem $::L(pcm_fr) {} fz2_pf
    debug set_watchpoint write_mem [list $::L(sfx_qb) [expr {$::L(sfx_qb) + 7}]] {} fz2_sq
    debug set_bp $::L(tk_go) {} fz3_tick
    after time 10.0 {fz_log [format "PRESS-START %.4f" [machine_info time]]; rg_press A; after time 0.4 {rg_press -}}
}
proc fz2_rfi {} { incr ::fz2_rfi; fz_log [format "RFI %.5f n %d iff %d sp %04X" [machine_info time] $::fz2_rfi [reg iff] [reg sp]] }
proc fz2_pf {} { fz_log [format "PCMFR %.4f %d" [machine_info time] $::wp_last_value] }
proc fz2_sq {} { fz_log [format "SQ %.4f %02X" [machine_info time] $::wp_last_value] }
proc fz2_key {k} {
    if {$::fz3_ent != 1 && $k ne "-"} { fz_log [format "KEY-SKIP %.4f %s" [machine_info time] $k]; return }
    rg_press $k; fz_log [format "KEY %.4f %s" [machine_info time] $k]
}
# the record (x_bt_over) and the name entry (x_bt_entry): FZ2's name (attack: a letter; right or left held between)
proc fz3_bt {n} {
    fz_ev $n
    if {$n eq "x_bt_over"} {
        set ::fz3_bto 1
        set s ""; for {set i 0} {$i < 4} {incr i} { append s [format %02X [peek [expr {$::L(score) + $i}]]] }
        fz_log [format "BTOVER %.4f score %s" [machine_info time] $s]
        return
    }
    if {$::fz3_ent != 0} return
    set ::fz3_ent 1
    after time 1.3 {fz3_dump entry0}
    set t 1.5; set k 0
    foreach {key hold gap} {A 0.15 0.5 R 0.6 0.4 A 0.15 0.5 R 0.3 0.4 A 0.15 0.5 L 0.4 0.4 A 0.15 0.5 A 0.15 0.5} {
        after time $t [list fz2_key $key]
        after time [expr {$t + $hold}] [list fz2_key -]
        if {$key eq "A"} { incr k; after time [expr {$t + $hold + 0.35}] [list fz3_dump entry$k] }
        set t [expr {$t + $hold + $gap}]
    }
}
proc fz3_dump {n} {
    if {[string match entry* $n] && $::fz3_ent != 1} { fz_log [format "DUMP-SKIP %.4f %s" [machine_info time] $n]; return }
    incr ::fz3_nd; fz_dump $n
}
proc fz_ev {n} { fz_ev_fz1 $n; fz3_ev $n }
proc fz3_ev {n} {
    if {$n eq "x_front" && $::fz3_bto && ![info exists ::fz3_fm4]} {
        set ::fz3_fm4 1; poke $::L(front_mode) 4; fz_log [format "FM4 %.4f" [machine_info time]]
    }
    if {$::fz3_ent == 0 || $n ni {fr_title fr_story fr_film bp_screen}} return
    if {$::fz3_ent == 1} { set ::fz3_ent 2; fz_log [format "ENTRY-END %.4f %s" [machine_info time] $n] }
    if {![info exists ::fz3_pic($n)]} {
        set ::fz3_pic($n) 1
        after time 2.5 [list fz3_dump front_$n]
        if {$n eq "bp_screen"} { after time 8.0 {fz3_dump front_bp8} }
    }
}
proc fz3_tick {} {
    if {!$::fz3_hud && $::fz_nt >= 300} { set ::fz3_hud 1; fz_dump hud }
    if {$::fz3_ov == 0 && $::fz_nt >= $::FO_N} { fz3_over OVER }
    if {$::fz3_ov == 1 && !$::fz3_bto && $::fz_nt >= $::FO_N + 450} { fz3_over OVER2 }
}
proc fz3_over {w} {
    incr ::fz3_ov
    poke $::L(lives) 1; poke $::L(r_energy) 0
    poke $::L(r_f236) [expr {[peek $::L(r_f236)] | 0x40}]; poke $::L(r_next) 6
    set i 0; foreach b {0x99 0x99 0x99 0x90} { poke [expr {$::L(score) + $i}] $b; incr i }
    fz_log [format "%s %.6f tick %d pc %04X" $w [machine_info time] $::fz_nt [reg pc]]
}
proc fz_frame {} {
    if {[catch fz_frame_fz1 e]} {
        incr ::fz3_ne
        if {$::fz3_ne <= 5} { fz_log [format "ERR %.4f %s" [machine_info time] $e] }
        after time 0.0166833 fz_frame
    }
}
proc fz_end {} {
    fz_log [format "SAMPLES %d expected %d errors %d dumps %d overs %d entry %d" $::fz_fr [expr {int($::FD / 0.0166833)}] $::fz3_ne $::fz3_nd $::fz3_ov $::fz3_ent]
    fz_end_fz1
}
