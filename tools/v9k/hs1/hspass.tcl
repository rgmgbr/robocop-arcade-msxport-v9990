# tools/v9k/hs1/hspass.tcl (hs1, 2026-12-20): a game's passages with everything the sound does on the wire, for hswire.py, hssil.py.
# Before sourcing: ::hp_n (a build's prefix: PRE.rom and its labels), ::hp_o (the output folder), ::hp_end (emulated seconds),
# ::hp_keys (rg_keys' timeline); optionally ::hp_f5 (the seconds F5 is pressed at: a cheat build), ::hp_seed, ::hp_machine,
# ::hp_pause ({T HOLD ...}: the turbo R's PAUSE flip-flop put on at second T; where the firmware's routine then holds the machine it
# is let go HOLD seconds later, and put on again 1.5 s after that if ::hp_again is 1), ::hp_wav (1: OUT/opl4.wav, the FM left, the wave part right),
# ::hp_all (1: every other sound too), ::hp_hook (a script at the machine's start).
# OUT/wire.txt: "T P RR VV I" a register written: P 0 or 1 the FM's bank, w the wave part (its memory's bytes, register 06h, only
# counted: "T m N SUM"), I the interrupts; "T M event ..." the marks: init (snd_init: its caller, the bank at A000h), done (its end),
# cmd (a request that op_cmd takes), phrase (an OKI phrase on the wave part), sfx (an effect asked), hold, state.
source [file join [file dirname [file normalize [info script]]] hslib.tcl]
foreach {v d} {hp_f5 {} hp_seed 41 hp_machine Panasonic_FS-A1GT+gfx9000+moonsound hp_pause {} hp_again 0 hp_wav 1 hp_all 0 hp_hook ""} {
    if {![info exists ::$v]} { set ::$v $d }
}
proc hp_put {s} { puts $::hp_f "[format %.6f [machine_info time]] $s" }
proc hp_mem {} {
    if {$::hp_mn} { hp_put "m $::hp_mn $::hp_ms"; set ::hp_mn 0; set ::hp_ms 0 }
}
proc hp_w {} {
    set v $::wp_last_value
    switch $::wp_last_address {
        196 { set ::hp_s0 $v }
        197 { hp_mem; hp_put [format "0 %02X %02X %d" $::hp_s0 $v [reg iff]] }
        198 { set ::hp_s1 $v }
        199 { hp_mem; hp_put [format "1 %02X %02X %d" $::hp_s1 $v [reg iff]] }
        126 { set ::hp_sw $v }
        127 {
            if {$::hp_sw == 6} { incr ::hp_mn; set ::hp_ms [expr {($::hp_ms * 5 + $v) & 0xFFFFFF}] } else {
                hp_mem; hp_put [format "w %02X %02X %d" $::hp_sw $v [reg iff]]
            }
        }
    }
}
proc hp_mark {s} { hp_mem; hp_put "M $s" }
proc hp_rg {l} { peek $::rg_label($l) }
proc hp_state {} {
    format "opl_on %02X op_fix %02X op_on %d op_tune %d op_fade %d op_lvl %02X mus_q %02X snd_run %02X v9_busy %02X round %d map %d im %s iff %s" \
        [hp_rg opl_on] [peek $::sn_label(op_fix)] [peek $::sn_label(op_on)] [peek $::sn_label(op_tune)] [peek $::sn_label(op_fade)] \
        [peek $::sn_label(op_lvl)] [hp_rg mus_q] [hp_rg SND_RUN] [hp_rg V9_BUSY] [hp_rg st_round] [hp_rg st_map] [reg im] [reg iff]
}
proc hp_pz {hold} { set ::hp_hold $hold; set ::hp_t 0; set ::turborpause on; hp_mark "pause on"; hp_wait }
proc hp_wait {} {
    if {!$::turborpause} return
    set pc [reg PC]
    if {$pc >= 0x1A0F && $pc <= 0x1A2E && [peek 0x1A0F] == 0xDB} {
        incr ::hp_t
        if {$::hp_t == 4} {
            set s [reg SP]; set st {}
            for {set i 0} {$i < 26} {incr i 2} { lappend st [format %04X [expr {[peek [expr {$s+$i}]] + 256*[peek [expr {$s+$i+1}]]}]] }
            hp_mark "hold bank [format %02X [hp_rg sh_a]] stack $st [hp_state]"
            after time $::hp_hold {hp_mark "release"; set ::turborpause off; if {$::hp_again} { after time 1.5 {hp_pz $::hp_hold} }}
            return
        }
    } else { set ::hp_t 0 }
    after time 0.1 hp_wait
}
proc hp_tick {} { hp_mark "state [hp_state]"; after time 2 hp_tick }
proc hp_start {} {
    rg_ram_random $::hp_seed
    set ::hs_all $::hp_all
    hs_pan
    rg_keys $::hp_keys
    foreach t $::hp_f5 {
        after time $t { keymatrixdown 7 0x02; hp_mark "F5" }
        after time [expr {$t + 0.3}] { keymatrixup 7 0x02 }
    }
    set ::hp_f [open [file join $::hs_o wire.txt] w]
    set ::hp_s0 0; set ::hp_s1 0; set ::hp_sw 0; set ::hp_mn 0; set ::hp_ms 0
    debug set_watchpoint write_io {0xC4 0xC7} {} hp_w
    debug set_watchpoint write_io {0x7E 0x7F} {} hp_w
    set c "\[peek $::rg_label(sh_8)\] == $::rg_label(SND_BANK)"
    debug set_bp $::sn_label(x_snd_init) $c {
        set ::hp_ra [peek16 [reg sp]]
        hp_mark [format "init from %04X bank %02X %s" $::hp_ra [hp_rg sh_a] [hp_state]]
        set ::hp_rb [debug set_bp $::hp_ra {} {debug remove_bp $::hp_rb; hp_mark "done [hp_state]"}]
    }
    debug set_bp $::sn_label(op_cmd) $c {hp_mark [format "cmd %02X %s" [reg a] [hp_state]]}
    debug set_bp $::sn_label(okc1) $c {hp_mark [format "phrase %02X" [expr {[reg e] + 0x3E}]]}
    debug set_bp $::rg_label(sfx) {} {hp_mark [format "sfx %02X" [reg a]]}
    foreach {t h} $::hp_pause { after time $t [list hp_pz $h] }
    if {$::hp_wav} { after time 1 {record start -audioonly -stereo [file join $::hs_o opl4.wav]; hp_mark "wav"} }
    after time 2 hp_tick
    after time $::hp_end { hp_mark "end [hp_state]"; catch {record stop}; close $::hp_f; hs_done hp.done }
    if {$::hp_hook ne ""} { uplevel #0 $::hp_hook }
}
hs_go $::hp_n $::hp_o $::hp_machine hp_start
