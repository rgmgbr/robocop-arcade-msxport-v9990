# tools/v9k/bn2/bnfront.tcl (bn2): what is shown after the game's end (msx/v9k/v9text.asm m2_rec, T0), in two builds at the
# same times from T0: the attack pressed 0.3 s at each of ::bf_keys (seconds from T0), a frame as shown (bnshot.tcl) every
# ::bf_dt seconds from ::bf_from on, ::bf_n of them: OUT/fNNNN.*, compared by shot.py --pairs; ::bf_zero 1: the score is made
# 0 at T0, so that there is no record and no name entry. Sourced by bn2.tcl's ::bn_hook.
set ::bf_t0 0
if {![info exists ::bf_zero]} { set ::bf_zero 0 }
proc bf_go {} {
    if {$::bf_t0} return
    set ::bf_t0 [machine_info time]
    bn_log "bf: T0"
    if {$::bf_zero} { for {set i 0} {$i < 4} {incr i} { poke [expr {$::rg_label(score) + $i}] 0 } }
    foreach t $::bf_keys {
        after time $t {keymatrixdown 8 1; bn_log "bf: attack"}
        after time [expr {$t + 0.3}] {keymatrixup 8 1}
    }
    for {set i 0} {$i < $::bf_n} {incr i} {
        after time [expr {$::bf_from + $::bf_dt * $i}] [list bn_shot [file join $::bn_o [format f%04d $i]] bn_state]
    }
}
bn_bp 34 m2_rec bf_go
