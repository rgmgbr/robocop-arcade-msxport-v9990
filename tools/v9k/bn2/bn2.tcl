# tools/v9k/bn2/bn2.tcl (bn2, 2026-12-18): runs of the shooting bonus round in a fresh headless openMSX (lane a or b).
# Before sourcing: ::bn_n (the ROM's prefix: PRE.rom with PRE.labels and PRE.farN.labels beside it), ::bn_o (the output
# folder), ::bn_end (emulated seconds), ::bn_keys (rg_keys' timeline); optionally ::bn_machine, ::bn_seed, ::bn_f5 (the
# seconds F5 is pressed at, 0.3 s each: cheat builds), ::bn_dumps (seconds of V9990 dumps), ::bn_hook (a script run at the
# machine's start), ::bn_shots (seconds of frames as shown: bnshot.tcl, shot.py). Writes OUT/bn_log.txt: "t T EVENT ..." at the events below, then OUT/bn.done at the end (paused).
set ::BN_DIR [file dirname [file normalize [info script]]]
set ::BN_K [file normalize [file join $::BN_DIR .. .. ..]]
source $::BN_K/tools/openmsx_game.tcl
source [file join $::BN_DIR bnshot.tcl]
source [file join $::BN_DIR bnqueue.tcl]
if {![info exists ::bn_machine]} { set ::bn_machine Panasonic_FS-A1GT+gfx9000+moonsound }
if {![info exists ::bn_seed]} { set ::bn_seed 41 }
if {![info exists ::bn_f5]} { set ::bn_f5 {} }
if {![info exists ::bn_dumps]} { set ::bn_dumps {} }
if {![info exists ::bn_hook]} { set ::bn_hook "" }
if {![info exists ::bn_shots]} { set ::bn_shots {} }
proc bn_log {line} {
    set f [open [file join $::bn_o bn_log.txt] a]
    puts $f [format "t %.5f %s" [machine_info time] $line]
    close $f
}
proc bn_labels {n} {
    array unset ::bl$n
    set f [open $::bn_n.far$n.labels r]
    foreach line [split [read $f] "\n"] {
        if {[regexp {^(\w+):\s+equ\s+\$([0-9a-fA-F]+)} $line -> name hex]} { set ::bl${n}($name) [expr {"0x$hex"}] }
    }
    close $f
}
# a breakpoint at far bank N's label (its bank number at A000h), running CMD
proc bn_bp {n label cmd {off 0}} {
    if {![info exists ::bl${n}($label)]} return         ;# (another build without it: main's, for bnsame.tcl)
    set bank $::rg_label(FAR${n}_BANK)
    if {$n == 1} { set bank $::rg_label(FAR_BANK) }
    debug set_bp [expr {[set ::bl${n}($label)] + $off}] "\[peek $::rg_label(sh_a)\] == $bank" $cmd
}
proc bn_w {name} { expr {[peek $::bl9($name)] + 256 * [peek [expr {$::bl9($name) + 1}]]} }
proc bn_state {} {
    format "st %d sub %d k %d T %d hit %d%d nh %d np %d pct %x pts %d en %d max %d score %02x%02x%02x%02x vbl %d" \
        [peek $::bl9(bn_st)] [peek $::bl9(bn_sub)] [bn_w bn_k] [peek $::bl9(bn_t)] [peek $::bl9(bn_hit)] \
        [peek [expr {$::bl9(bn_hit) + 1}]] [bn_w bn_nh] [bn_w bn_np] [bn_w bn_pce] [bn_w bn_pts] [peek $::bl9(bn_en)] \
        [peek $::bl9(bn_max)] [peek $::rg_label(score)] [peek [expr {$::rg_label(score) + 1}]] \
        [peek [expr {$::rg_label(score) + 2}]] [peek [expr {$::rg_label(score) + 3}]] [peek $::rg_label(vbl_count)]
}
proc bn_f5go {down} {
    if {$down} { keymatrixdown 7 0x02 } else { keymatrixup 7 0x02 }
    bn_log "F5 [expr {$down ? {down} : {up}}]"
}
proc bn_tick {} {
    bn_log [format "sec map %d round %d flow %d energy %d emax %d lives %d %s" \
        [peek $::rg_label(st_map)] [peek $::rg_label(st_round)] [peek $::rg_label(flow)] \
        [peek $::rg_label(r_energy)] [peek $::rg_label(r_emax)] [peek $::rg_label(lives)] [bn_state]]
    after time 1 bn_tick
}
set ::bn_ch 0
set ::bn_last ""
proc bn_char {} {
    incr ::bn_ch
    bn_log [format "char %d line %d col %d vbl %d" $::bn_ch [peek $::bl9(rt_line)] [peek $::bl9(rt_col)] [peek $::rg_label(vbl_count)]]
}
proc bn_sub {} {
    set s "[peek $::bl9(bn_st)].[peek $::bl9(bn_sub)]"
    if {$s ne $::bn_last} {
        set ::bn_last $s
        bn_log "state $s [bn_state]"
    }
}
proc bn_start {} {
    rg_ram_random $::bn_seed
    rg_keys $::bn_keys
    foreach t $::bn_f5 {
        after time $t {bn_f5go 1}
        after time [expr {$t + 0.3}] {bn_f5go 0}
    }
    bn_bp 34 fb_go {bn_log "fb_go: map 2's end"}
    bn_bp 34 fb_d4 {bn_log "fb_d4: the 3 key"}
    bn_bp 34 fl_rs {bn_log "fl_rs"}
    bn_bp 34 fb_end {bn_log "fb_end [bn_state]"}
    bn_bp 34 m2_rec {bn_log "m2_rec map [peek $::rg_label(st_map)]"}
    bn_bp 9 x_bonus {bn_log "x_bonus"}
    bn_bp 9 b9_ion {bn_log "b9_ion"}
    bn_bp 9 b9_tw {bn_log "b9_tw"}
    bn_bp 9 b9_type {set ::bn_ch 0; bn_log "b9_type"}
    bn_bp 9 rt_cell {bn_char}
    bn_bp 9 b9lr4 {bn_log "loaded"}
    bn_bp 9 b9_doff {bn_log "display off"}
    bn_bp 9 b9_don {bn_log "display on"}
    bn_bp 9 bn_init {bn_log "bn_init"}
    bn_bp 9 bn_over {bn_log "bn_over [bn_state]"}
    bn_bp 9 bn_next {bn_log "bn_next [bn_state]"}
    bn_bp 9 bn_step {bn_sub}
    debug set_bp $::rg_label(restart) {} {bn_log "restart"}
    debug set_bp $::rg_label(rs_det) {} {bn_log "rs_det"}
    foreach t $::bn_dumps { after time $t [list rg_dump9_now [file join $::bn_o [format d%06.2f $t]] - -] }
    foreach t $::bn_shots { after time $t [list bn_shot [file join $::bn_o [format s%07.3f $t]] bn_state] }
    after time 1 bn_tick
    after time $::bn_end bn_done
    if {$::bn_hook ne ""} { uplevel #0 $::bn_hook }
}
proc bn_done {} {
    set ::pause on
    bn_log "end"
    set f [open [file join $::bn_o bn.done] w]
    close $f
    if {[info exists ::bn_queue] && [llength $::bn_queue]} { after realtime 1 bn_qnext }
}
foreach {n i} [debug breakpoint list] { debug breakpoint remove $n }
foreach {n i} [debug watchpoint list] { debug watchpoint remove $n }
file mkdir $::bn_o
foreach f [glob -nocomplain -directory $::bn_o bn_log.txt bn.done] { file delete $f }
rg_labels $::bn_n.labels
bn_labels 9
bn_labels 34
rg_fresh $::bn_machine $::bn_n.rom bn_start
