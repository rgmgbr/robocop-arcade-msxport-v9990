# tools/v9k/hs1/hspass.tcl (hs1, 2026-12-20): a game's passages with everything the sound does on the wire, for hswire.py, hssil.py.
# Before sourcing: ::hp_n (a build's prefix: PRE.rom and its labels), ::hp_o (the output folder), ::hp_end (emulated seconds),
# ::hp_keys (rg_keys' timeline); optionally ::hp_f5 (the seconds F5 is pressed at: a cheat build), ::hp_seed, ::hp_machine,
# ::hp_pause ({T HOLD ...}: the turbo R's PAUSE flip-flop put on at second T; where the firmware's routine then holds the machine it
# is let go HOLD seconds later, and put on again 1.5 s after that if ::hp_again is 1), ::hp_wav (1: OUT/opl4.wav, the FM left, the wave part right),
# ::hp_all (1: every other sound too), ::hp_hook (a script at the machine's start).
# OUT/wire.txt: "T P RR VV I PC g1 n1 g2 n2" a register written: P 0 or 1 the FM's bank, w the wave part (its memory's bytes, register 06h,
# only counted: "T m N SUM GAP", the shortest time between two), I the interrupts, PC the instruction after the write; g1 the nanoseconds from
# the chip's last access to this register's select, g2 from the select to its data, n1 and n2 the status reads (C4h) in each; "T M event ..."
# the marks: init (snd_init: its caller, the bank at A000h), done (its end), cmd (a request that op_cmd takes), phrase (an OKI phrase on the
# wave part), sfx (an effect asked), hold, state.
source [file join [file dirname [file normalize [info script]]] hslib.tcl]
foreach {v d} {hp_f5 {} hp_seed 41 hp_machine Panasonic_FS-A1GT+gfx9000+moonsound hp_pause {} hp_again 0 hp_wav 1 hp_all 0 hp_hook ""} {
    if {![info exists ::$v]} { set ::$v $d }
}
proc hp_put {s} { puts $::hp_f "[format %.6f [machine_info time]] $s" }
proc hp_mem {} {
    if {$::hp_mn} { hp_put "m $::hp_mn $::hp_ms $::hp_mg"; set ::hp_mn 0; set ::hp_ms 0; set ::hp_mg 999999 }
}
proc hp_gap {} {                        ;# the nanoseconds since the chip's last write, the status reads since then
    set t [machine_info time]
    set g [expr {int(($t - $::hp_tl) * 1e9)}]
    set n $::hp_np
    set ::hp_tl $t; set ::hp_np 0
    return [list [expr {$g > 999999 ? 999999 : $g}] $n]
}
proc hp_w {} {                          ;# (the port's high byte is the B of an "out (c),r": & 0xFF)
    set v $::wp_last_value
    switch [expr {$::wp_last_address & 0xFF}] {
        196 { set ::hp_s0 $v; set ::hp_g0 [hp_gap] }
        197 { set g [hp_gap]; hp_mem; hp_put [format "0 %02X %02X %d %04X %d %d %d %d" $::hp_s0 $v [reg iff] [reg PC] {*}$::hp_g0 {*}$g] }
        198 { set ::hp_s1 $v; set ::hp_g0 [hp_gap] }
        199 { set g [hp_gap]; hp_mem; hp_put [format "1 %02X %02X %d %04X %d %d %d %d" $::hp_s1 $v [reg iff] [reg PC] {*}$::hp_g0 {*}$g] }
        126 { set ::hp_sw $v; set ::hp_g0 [hp_gap] }
        127 {
            set g [hp_gap]
            if {$::hp_sw == 6} {
                incr ::hp_mn; set ::hp_ms [expr {($::hp_ms * 5 + $v) & 0xFFFFFF}]
                if {[lindex $g 0] < $::hp_mg} { set ::hp_mg [lindex $g 0] }
            } else {
                hp_mem; hp_put [format "w %02X %02X %d %04X %d %d %d %d" $::hp_sw $v [reg iff] [reg PC] {*}$::hp_g0 {*}$g]
            }
        }
    }
}
proc hp_sig {label} {                   ;# a condition: the sound's bank is at 8000h (its bytes at the label; the interrupts map it past sh_8)
    set a $::sn_label($label)
    set f [open $::hp_n.rom rb]
    seek $f [expr {$::rg_label(SND_BANK) * 0x2000 + $a - 0x8000}]
    binary scan [read $f 4] su2 w
    close $f
    return "\[peek16 $a\] == [lindex $w 0] && \[peek16 [expr {$a + 2}]\] == [lindex $w 1]"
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
    after time 0.5 hs_pan               ;# (again: a cartridge's settings are set back to 75 and the middle as the last machine goes)
    rg_keys $::hp_keys
    foreach t $::hp_f5 {
        after time $t { keymatrixdown 7 0x02; hp_mark "F5" }
        after time [expr {$t + 0.3}] { keymatrixup 7 0x02 }
    }
    set ::hp_f [open [file join $::hs_o wire.txt] w]
    set ::hp_s0 0; set ::hp_s1 0; set ::hp_sw 0; set ::hp_mn 0; set ::hp_ms 0; set ::hp_mg 999999
    set ::hp_tl 0; set ::hp_np 0; set ::hp_g0 {0 0}
    debug set_watchpoint read_io 0xC4 {} {incr ::hp_np}
    debug set_watchpoint write_io {0xC4 0xC7} {} hp_w
    debug set_watchpoint write_io {0x7E 0x7F} {} hp_w
    debug set_bp $::sn_label(x_snd_init) [hp_sig x_snd_init] {
        set ::hp_ra [peek16 [reg sp]]
        hp_mark [format "init from %04X bank %02X %s" $::hp_ra [hp_rg sh_a] [hp_state]]
        set ::hp_rb [debug set_bp $::hp_ra {} {debug remove_bp $::hp_rb; hp_mark "done [hp_state]"}]
    }
    debug set_bp $::sn_label(op_cmd) [hp_sig op_cmd] {hp_mark [format "cmd %02X %s" [reg a] [hp_state]]}
    debug set_bp $::sn_label(okc1) [hp_sig okc1] {hp_mark [format "phrase %02X" [expr {[reg e] == 18 ? 0x28 : [reg e] + 0x3E}]]}
    debug set_bp $::rg_label(sfx) {} {hp_mark [format "sfx %02X" [reg a]]}
    foreach {t h} $::hp_pause { after time $t [list hp_pz $h] }
    if {$::hp_wav} { after time 1 {record start -audioonly -stereo [file join $::hs_o opl4.wav]; hp_mark "wav"} }
    after time 2 hp_tick
    after time $::hp_end { hp_mark "end [hp_state]"; catch {record stop}; close $::hp_f; hs_done hp.done }
    if {$::hp_hook ne ""} { uplevel #0 $::hp_hook }
}
hs_go $::hp_n $::hp_o $::hp_machine hp_start
