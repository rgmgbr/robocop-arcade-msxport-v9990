# tools/v9k/bn2/bnsnd.tcl (bn2): the effects' SCC channel (msx/sound.asm's one slot: channel 3) recorded alone, all that is
# heard (the machine's mix) beside it, and each sound asked (msx/isr.asm sfx) with its time, for bnsnd.py. A hook of bn2.tcl:
# ::bq_t0 and ::bq_t1 (seconds). Writes OUT/bq_ch3.wav, OUT/bq_mix.wav and OUT/bq_snd.txt: "T start", then "T CODE" a request,
# "T mCODE" a tune's (mus_q; after it the round's step, with bnrun.tcl).
proc bq_go {} {
    set ::bq_f [open [file join $::bn_o bq_snd.txt] w]
    set ::[set ::bq_name] [file join $::bn_o bq_ch3.wav]
    record start -audioonly [file join $::bn_o bq_mix.wav]
    puts $::bq_f [format "%.6f start" [machine_info time]]
    set ::bq_wp [debug set_watchpoint write_mem $::rg_label(mus_q) {} {
        if {$::wp_last_value} { puts $::bq_f [format "%.6f m%02X %d" [machine_info time] $::wp_last_value [expr {[info exists ::br_n] ? $::br_n : 0}]] }
    }]
    set ::bq_bp [debug set_bp $::rg_label(sfx) {} {puts $::bq_f [format "%.6f %02X" [machine_info time] [reg a]]}]
}
proc bq_stop {} {
    set ::[set ::bq_name] ""
    puts $::bq_f [format "%.6f end" [machine_info time]]
    close $::bq_f
    debug remove_bp $::bq_bp
    debug remove_watchpoint $::bq_wp
    record stop
}
set ::bq_name "$::bn_n.rom SCC_ch3_record"
after time $::bq_t0 bq_go
after time $::bq_t1 bq_stop
