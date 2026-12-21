# tools/v9k/hs1/hstune.tcl (hs1, 2026-12-20): every tune of the game alone on the OPL4 (openMSX, FS-A1GT + MoonSound), for hslev.py.
# Before sourcing: ::ht_n (a build's prefix: PRE.rom, PRE.labels, PRE.snd.labels), ::ht_o (the output folder); ::ht_list
# ({request seconds ...}, the requests of msx/ram.inc mus_q; tools/opl4/opl4music.py TUNES names them).
# The machine starts as a player's; from second 14, the front running, op_cmd (msx/opl4/player.asm) takes this script's requests alone:
# each tune from its start, recorded for its seconds, then MQ_STOP and 2 s. The FM is all on the left, the wave part all on the
# right, every other sound off. Writes OUT/tune_RR.wav (RR the request) and OUT/tunes.txt ("RR start end"), then OUT/ht.done.
source [file join [file dirname [file normalize [info script]]] hslib.tcl]
if {![info exists ::ht_list]} { set ::ht_list {1 72 2 26 3 60 4 20 5 32 6 66 7 116 8 60 9 50 10 60 11 10} }
set ::ht_want ""
proc ht_cmd {} {
    if {$::ht_want ne ""} { reg a $::ht_want; set ::ht_want "" } else { reg a 0x40 }
}
proc ht_next {} {
    if {![llength $::ht_list]} { hs_done ht.done; return }
    set ::ht_k [lindex $::ht_list 0]; set ::ht_s [lindex $::ht_list 1]
    set ::ht_list [lrange $::ht_list 2 end]
    set f [format tune_%02d $::ht_k]
    file delete [file join $::ht_o $f.wav]
    record start -audioonly -stereo [file join $::ht_o $f.wav]
    set ::ht_t0 [machine_info time]
    after time 1.0 { set ::ht_t1 [machine_info time]; set ::ht_want $::ht_k; debug write memory $::rg_label(mus_q) $::ht_k }
    after time [expr {1.0 + $::ht_s}] ht_end
}
proc ht_end {} {
    record stop
    hs_out tunes.txt [format "%02d %.4f %.4f %.4f" $::ht_k $::ht_t0 $::ht_t1 [machine_info time]]
    set ::ht_want 0xFF
    debug write memory $::rg_label(mus_q) 0xFF
    after time 2.0 ht_next
}
proc ht_start {} {
    rg_ram_random 41
    hs_pan
    after time 14 {
        debug set_bp $::sn_label(op_cmd) "\[peek $::rg_label(sh_8)\] == $::rg_label(SND_BANK)" ht_cmd
        set ::ht_want 0xFF; debug write memory $::rg_label(mus_q) 0xFF
        after time 1.5 ht_next
    }
}
hs_go $::ht_n $::ht_o Panasonic_FS-A1GT+gfx9000+moonsound ht_start
