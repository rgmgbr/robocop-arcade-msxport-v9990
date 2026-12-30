# tools/v9k/eq2/ears.tcl (eq2a, 2026-12-21): a whole game as it sounds. Records every sound source of a run apart from the others and writes down every
# moment that a sound begins, ends, is asked for or is refused, for tools/v9k/eq2/ears.py. It goes with any run of a headless openMSX that has the build's
# labels beside the ROM: ea_on PREFIX OUT at the machine's start, ea_off at its end (it wraps the runs' own ends by itself).
#
#   ea_chipq OUT COURSES     courses of tools/v9k/hv1/chipq.tcl (r1 r2 r4c r5c f5 bn o1 o2 o4 o5 g1 g2 idle i5), a folder each
#   ea_chain OUT             rounds 2 to 5 by keys to their real ends with the bonus round, the name entry and the front (tools/v9k/nft57/chain57.tcl)
#   ea_soak OUT SEEDS        whole games by random hands (tools/v9k/eq1/soak.tcl; SEEDS as its sk_seeds)
#   ea_then SCRIPT           what follows when the courses are over (another ea_ call)
# Before: ::ea_p, ::ea_f5, ::ea_inv, ::ea_c   the builds' prefixes: plain, CHEAT=1, CHEAT=1 INVULN=1 (D4), and the chain's (tools/v9k/m2t45/mkp45.sh's folder)
# Options: ::ea_opl 1|0 (the MoonSound in every machine, or in none), ::ea_mix stems|whole, ::ea_max {course seconds ...} (a course cut short), ::ea_spoil
#   {seconds script ...} (a fault put in on purpose, once a course), ::ea_hold 1 (how long the effects' interrupts wait, and what runs meanwhile: earholds.py)
#
# A script for msx_local_cmd's source, with the proof that a fault is heard (the FM's mix off for a second, 70 s into round 1):
#   set ::ea_p W/p/game_v9k_test60_d4; set ::ea_c $::ea_p; set ::ea_f5 W/cf5/game_v9k_test60_d4_cheat; set ::ea_inv $::ea_f5
#   set ::ea_spoil {70 {debug write ioports 0x7E 0xF8; debug write ioports 0x7F 0x3F; after time 1 {debug write ioports 0x7E 0xF8; debug write ioports 0x7F 0x1B}}}
#   source CLONE/tools/v9k/eq2/ears.tcl; ea_then {ea_chain OUT/chain}; ea_chipq OUT {r1}
# and then: ears.py OUT/r1 OUT/chain
# OUT/COURSE/all.wav (44.1 kHz, 16 bits, stereo, from second 1 on: "M wav"):
#   stems, with an OPL4      left the FM, right the wave part, each at the level that it has in openMSX's own mix (volume 37 of 75 for both sides on one: -0.1 dB)
#   stems, without           left the SCC's four music channels, right the PSG, at the level of the mix (53 of 75)
#   whole                    openMSX's mix as its user hears it, nothing changed
# OUT/COURSE/fx.wav (111.9 kHz, mono): the SCC's channel 2, the effects' own, as the chip gives it
# OUT/COURSE/ears.txt, "T KIND ...", T the machine's seconds:
#   0 RR VV, 1 RR VV, w RR VV   a register of the FM's two banks and of the wave part (but its memory's bytes)
#   S R VV, P R VV              the SCC's register 9880h + R (0-9 periods, 10-14 volumes, 15 the channels on), the PSG's register R (not 14, 15)
#   Q CC AAAA BB                an effect asked for (msx/isr.asm sfx): the command, who asks (the return address, A000h's bank)
#   q CC                        the VBL takes the request (msx/sound.asm pcm_req); then
#   T CC N OO L                 it gets the SCC's slot (pq_take): the slot's state N, the effect OO in it with L samples to play still
#   Z CC, F CC                  it begins (pst), its slot is free again (ps_free)
#   V CC O F                    its volume: the table's, the one written
#   R E LL                      a refill of the effects' ring (ps_refill, ps_ref60): the event (0 the VBL, then the lines', the last the split's), the V9958's line
#   t, k                        the music's VBL (x_snd_tick); the OPL4 player's own tick (op_tick1)
#   s map round flow front hold dead boss lives playing     when one of them changes
#   M init|done|cmd|phrase|state|wav|end ...                as tools/v9k/hs1/hsvol.tcl's (hsvol.py reads this log too, under the name vol.txt)
# with ::ea_hold 1, while an effect holds the slot:
#   i K LL, o K                 an interrupt of the V9958's comes up (K: h its line, v its blank; LL the line that the beam is on), it is taken
#   h K US A:B8:BA ...          it waited US microseconds: where the R800 was, looked at every line from the third on, with the cartridge's blocks at 8000h, A000h
#   b N A Z                     the last refill (R) wrote N samples, the first A, the last Z microseconds after it began
set ::EA_DIR [file dirname [file normalize [info script]]]
set ::EA_T [file dirname $::EA_DIR]
foreach {n v} {ea_opl 1 ea_mix stems ea_next {} ea_max {} ea_spoil {} ea_hold 0} { if {![info exists ::$n]} { set ::$n $v } }
proc ea_put {s} { puts $::ea_f "[format %.5f [machine_info time]] $s" }
proc ea_sig {label} {                   ;# a condition: the sound's bank is at 8000h (its bytes at the label)
    set a $::ea_sn($label)
    set f [open $::ea_n.rom rb]
    seek $f [expr {$::rg_label(SND_BANK) * 0x2000 + $a - 0x8000}]
    binary scan [read $f 4] su2 w
    close $f
    return "\[peek16 $a\] == [lindex $w 0] && \[peek16 [expr {$a + 2}]\] == [lindex $w 1]"
}
proc ea_state {} {
    format "opl_on %02X op_on %d op_tune %d op_fade %d op_fdt %d op_lvl %02X round %d map %d" [peek $::rg_label(opl_on)] [peek $::ea_sn(op_on)] \
        [peek $::ea_sn(op_tune)] [peek $::ea_sn(op_fade)] [peek $::ea_sn(op_fdt)] [peek $::ea_sn(op_lvl)] [peek $::rg_label(st_round)] [peek $::rg_label(st_map)]
}
proc ea_w {} {
    set v $::wp_last_value
    switch [expr {$::wp_last_address & 0xFF}] {
        196 { set ::ea_r0 $v }
        197 { ea_put [format "0 %02X %02X" $::ea_r0 $v] }
        198 { set ::ea_r1 $v }
        199 { ea_put [format "1 %02X %02X" $::ea_r1 $v] }
        126 { set ::ea_rw $v }
        127 { if {$::ea_rw != 6} { ea_put [format "w %02X %02X" $::ea_rw $v] } }
        160 { set ::ea_rp $v }
        161 { if {$::ea_rp < 14} { ea_put [format "P %d %02X" $::ea_rp $v] } }
    }
}
proc ea_dev {what} { foreach d [machine_info sounddevice] { if {[string match -nocase $what $d]} { return $d } }; return "" }
proc ea_vol {} {                        ;# the mixer (the machine's settings are new at each machine: called again half a second later)
    set ::mute off
    set ::master_volume 75
    if {$::ea_mix eq "whole"} { foreach d [machine_info sounddevice] { set ::${d}_volume 75; set ::${d}_balance 0 }; return }
    foreach d [machine_info sounddevice] { set ::${d}_volume 0 }
    set fm [ea_dev *moonsound*fm*]
    if {$fm ne ""} {
        set ::${fm}_balance -100; set ::${fm}_volume 37
        set w [ea_dev *moonsound*wave*]
        set ::${w}_balance 100; set ::${w}_volume 37
    } else {
        set s [ea_dev {* SCC}]
        set ::${s}_balance -100; set ::${s}_volume 53; set ::${s}_ch3_mute on
        set ::PSG_balance 100; set ::PSG_volume 53
    }
}
proc ea_line {} { if {[catch {machine_info VDP_line_in_frame} l]} { return -1 }; return $l }
proc ea_tick {} {
    ea_put t
    set s ""
    foreach n {st_map st_round flow front_mode V9_HOLD r_state ED_PH lives} { lappend s [peek $::rg_label($n)] }
    lset s 5 [expr {[lindex $s 5] == 6}]
    lset s 6 [expr {[lindex $s 6] != 0}]
    lappend s [expr {$::ea_has ? [peek $::ea_sn(op_on)] : [peek $::rg_label(mus_on)]}]
    if {$s ne $::ea_st} { set ::ea_st $s; ea_put "s $s" }
}
proc ea_hx {k} {                        ;# (::ea_hold) the V9958's interrupt K comes up or goes down
    if {[debug probe read $::ea_hp($k)]} {
        set ::ea_h($k) 0
        if {![peek $::rg_label(pcm_on)]} return
        set ::ea_h($k) [machine_info time]
        set ::ea_hl($k) {}
        incr ::ea_hn
        set ::ea_hw($k) $::ea_hn
        ea_put "i $k [ea_line]"
        after time 0.0001274 [list ea_hlook $k $::ea_hn]
    } elseif {$::ea_h($k)} {
        ea_put "o $k"
        if {$::ea_hl($k) ne ""} { ea_put [format "h %s %.0f %s" $k [expr {([machine_info time] - $::ea_h($k)) * 1e6}] [join $::ea_hl($k) " "]] }
        set ::ea_h($k) 0
    }
}
proc ea_hlook {k n} {
    if {![info exists ::ea_f] || !$::ea_h($k) || $::ea_hw($k) != $n} return
    lappend ::ea_hl($k) [format "%04X:%02X:%02X" [reg PC] [debug read $::ea_rdb 0x8000] [debug read $::ea_rdb 0xA000]]
    after time 0.0000637 [list ea_hlook $k $n]
}
proc ea_hb {} {                         ;# a sample written into the ring
    set ::ea_hz [machine_info time]
    if {!$::ea_hc} { set ::ea_ha $::ea_hz }
    incr ::ea_hc
}
proc ea_hr {} {                         ;# a refill begins: the last one's samples
    if {$::ea_hc} { ea_put [format "b %d %.1f %.1f" $::ea_hc [expr {($::ea_ha - $::ea_ht) * 1e6}] [expr {($::ea_hz - $::ea_ht) * 1e6}]] }
    set ::ea_hc 0
    set ::ea_ht [machine_info time]
}
proc ea_hon {} {
    set ::ea_rdb ""
    foreach d [debug list] { if {[string match -nocase "*[file tail $::ea_n].rom romblocks" $d]} { set ::ea_rdb $d } }
    foreach {v s} {ea_hn 0 ea_hc 0 ea_ht 0 ea_ha 0 ea_hz 0} { set ::$v $s }
    foreach {k p} {h VDP.IRQhorizontal v VDP.IRQvertical} { set ::ea_hp($k) $p; set ::ea_h($k) 0; debug probe set_bp $p {} [list ea_hx $k] }
    debug set_watchpoint write_mem {0x9840 0x985F} [ea_sig j_snd_tick] ea_hb
}
proc ea_slow {} { ea_put "M state [ea_state]"; after time 2 ea_slow }
proc ea_off {args} {
    if {![info exists ::ea_f]} return
    ea_put "M end [ea_state]"
    catch {record stop}
    catch {set ::${::ea_scc}_ch3_record ""}
    close $::ea_f
    unset ::ea_f
    set f [open [file join $::ea_out ears.done] w]
    close $f
}
proc ea_wrap {p} {                      ;# (the course's own end closes the records first)
    if {[info commands $p] eq ""} return
    if {[info commands ${p}_ea0] ne ""} { rename ${p}_ea0 {} }
    rename $p ${p}_ea0
    proc $p {args} "ea_off; if {!\[ea_over\]} { uplevel #0 \[linsert \$args 0 ${p}_ea0\] }"
}
proc ea_over {} {                       ;# 1: the courses are over and something follows
    if {([info exists ::bn_queue] && [llength $::bn_queue]) || ![llength $::ea_next]} { return 0 }
    set c [lindex $::ea_next 0]
    set ::ea_next [lrange $::ea_next 1 end]
    set ::pause on
    after realtime 1 $c
    return 1
}
proc ea_then {script} { lappend ::ea_next $script }
proc ea_on {n o} {
    set ::ea_n $n
    set ::ea_out $o
    file mkdir $o
    foreach f {ears.done all.wav fx.wav} { file delete [file join $o $f] }
    array unset ::ea_sn
    set f [open $n.snd.labels r]
    foreach line [split [read $f] "\n"] { if {[regexp {^(\w+):\s+equ\s+\$([0-9a-fA-F]+)} $line -> name hex]} { set ::ea_sn($name) [expr {"0x$hex"}] } }
    close $f
    set ::ea_f [open [file join $o ears.txt] w]
    fconfigure $::ea_f -buffersize 262144
    foreach v {ea_r0 ea_r1 ea_rw ea_rp} { set ::$v 0 }
    set ::ea_st ""
    set ::ea_has [expr {[ea_dev *moonsound*fm*] ne ""}]
    set ::ea_scc [ea_dev {* SCC}]
    ea_put "M machine opl $::ea_has mix $::ea_mix rom $n"
    ea_vol
    after time 0.5 ea_vol
    if {$::ea_has} {
        debug set_watchpoint write_io {0xC4 0xC7} {} ea_w
        debug set_watchpoint write_io {0x7E 0x7F} {} ea_w
        debug set_bp $::ea_sn(op_cmd) [ea_sig op_cmd] {ea_put [format "M cmd %02X %s" [reg a] [ea_state]]}
        debug set_bp $::ea_sn(okc1) [ea_sig okc1] {ea_put [format "M phrase %02X %s" [expr {[reg e] == 18 ? 0x28 : [reg e] + 0x3E}] [ea_state]]}
        debug set_bp $::ea_sn(op_tick1) [ea_sig op_tick1] {ea_put k}
    } else {
        debug set_bp $::ea_sn(mus_cmd) [ea_sig mus_cmd] {ea_put [format "M cmd %02X %s" [reg a] [ea_state]]}
    }
    debug set_watchpoint write_io {0xA0 0xA1} {} ea_w
    set c3 [ea_sig j_snd_tick]
    debug set_watchpoint write_mem {0x9880 0x988F} $c3 {ea_put [format "S %d %02X" [expr {$::wp_last_address - 0x9880}] $::wp_last_value]}
    debug set_bp $::ea_sn(x_snd_init) [ea_sig x_snd_init] {
        ea_put "M init [ea_state]"
        set ::ea_rb [debug set_bp [peek16 [reg sp]] {} {debug remove_bp $::ea_rb; ea_put "M done [ea_state]"}]
    }
    debug set_bp $::rg_label(sfx) {} {ea_put [format "Q %02X %04X %02X" [reg a] [peek16 [reg sp]] [peek $::rg_label(sh_a)]]}
    debug set_bp $::ea_sn(pcm_req) [ea_sig pcm_req] {ea_put [format "q %02X" [reg a]]}
    debug set_bp $::ea_sn(pq_take) [ea_sig pq_take] {
        ea_put [format "T %02X %d %02X %d" [reg c] [peek [reg ix]] [peek [expr {[reg ix] + $::ea_sn(PS_CMD)}]] [peek16 [expr {[reg ix] + $::ea_sn(PS_LEFT)}]]]
    }
    debug set_bp $::ea_sn(pst) [ea_sig pst] {if {[peek [reg ix]] == 3} { ea_put [format "Z %02X" [peek [expr {[reg ix] + $::ea_sn(PS_CMD)}]]] }}
    debug set_bp $::ea_sn(ps_free) [ea_sig ps_free] {ea_put [format "F %02X" [peek [expr {[reg ix] + $::ea_sn(PS_CMD)}]]]}
    set ::ea_nev [expr {[info exists ::ea_sn(PCM_NEV)] ? $::ea_sn(PCM_NEV) : 6}]
    set r [expr {[info exists ::ea_sn(ps_ref60)] ? "ps_ref60" : "ps_refill"}]       ;# (test ROM 61's line interrupts go straight to the 60 Hz one)
    debug set_bp $::ea_sn($r) [ea_sig $r] {if {$::ea_hold} ea_hr; ea_put "R [expr {([peek $::ea_sn(pcm_ev)] + $::ea_nev - 1) % $::ea_nev}] [ea_line]"}
    if {$::ea_hold} ea_hon
    debug set_bp $::ea_sn(pq_v) [ea_sig pq_v] {ea_put [format "V %02X %d %d" [peek [expr {[reg ix] + $::ea_sn(PS_CMD)}]] [reg c] [reg a]]}
    debug set_bp $::ea_sn(x_snd_tick) [ea_sig x_snd_tick] ea_tick
    after time 1 {
        set ::${::ea_scc}_ch3_record [file join $::ea_out fx.wav]
        record start -audioonly -stereo [file join $::ea_out all.wav]
        ea_put "M wav"
    }
    after time 2 ea_slow
    foreach {t s} $::ea_spoil { after time $t "ea_put {Y $s}; $s" }
    ea_wrap bn_done
    ea_wrap v9r_end
}

# --- the courses
proc ea_chipq {out courses} {
    foreach {v s} [list cq_o $out cq_p $::ea_p cq_f5 $::ea_f5 cq_inv $::ea_inv cq_only $courses cq_rule 0 cq_shots {}] { set ::$v $s }
    uplevel #0 [list source [file join $::EA_T hv1 chipq.tcl]]
    # (its hook is the V9990's writes: the ears' instead; the first, a short run that settles the session, has its machine already)
    proc ::cq_hook {} { if {[file tail $::bn_o] ne "zero"} { ea_on $::bn_n $::bn_o } }
    set ::bn_queue [string map {+moonsound ""} $::bn_queue]
    if {$::ea_opl} { set ::bn_queue [string map {+gfx9000 +gfx9000+moonsound} $::bn_queue] }
    set q {}
    foreach r $::bn_queue {
        foreach {c s} $::ea_max { if {[string first "set ::bn_o {$out/$c}" $r] >= 0} { append r "; set ::bn_end $s" } }
        lappend q $r
    }
    set ::bn_queue $q
}
proc ea_clear {} {                      ;# (breakpoints outlive their machine; bnqueue.tcl's runs take away the last one's by themselves)
    foreach {n i} [debug breakpoint list] { debug breakpoint remove $n }
    foreach {n i} [debug watchpoint list] { debug watchpoint remove $n }
}
proc ea_chain {out} {                   ;# (chain57.tcl makes its own machine: the ears go on when it is there)
    ea_clear
    file mkdir $out
    set ::ea_co $out
    foreach {v s} [list c54_n $::ea_c c54_o $out/ c54_m G c54_tail 540 c54_dt 600.0] { set ::$v $s }
    foreach t [trace info variable ::CR1_G] { trace remove variable ::CR1_G {*}$t }
    if {!$::ea_opl} { trace add variable ::CR1_G write {apply {{args} { set ::CR1_G Panasonic_FS-A1GT+gfx9000 }}} }
    foreach t [trace info variable ::r5_f] { trace remove variable ::r5_f {*}$t }
    trace add variable ::r5_f write {apply {{args} { after time 0.001 ea_r5 }}}
    after machine_switch ea_onw
    uplevel #0 [list source [file join $::EA_T nft57 chain57.tcl]]
}
proc ea_onw {} {                        ;# (the machine is made first, its extensions, the cartridge and the labels after it)
    if {![info exists ::rg_label(SND_BANK)] || [ea_dev {* SCC}] eq "" || ($::ea_opl && [ea_dev *moonsound*fm*] eq "")} { after time 0.01 ea_onw; return }
    ea_on $::ea_c $::ea_co
}
proc ea_r5 {} {                         ;# round 5's pilot (nf2/r5pilot.tcl) shoots over a crate that he stands against, jumps on it and walks back, for good: he punches it first
    if {[info commands ::r5_goto] eq "" || [info commands ::r5_punch] eq ""} return
    if {[info commands ::ea_goto0] ne ""} { rename ::ea_goto0 {} }
    rename ::r5_goto ::ea_goto0
    proc ::r5_goto {t x how} {
        if {$how eq "shoot" && $::r5_stuck >= 6 && $::r5_stuck < 40 && $::r5_st(st) == 0} { return [r5_punch $t [expr {$::r5_st(x) < $x ? "R" : "L"}]] }
        ea_goto0 $t $x $how
    }
}
proc ea_soak {out seeds} {
    foreach {v s} [list sk_p $::ea_p sk_f5 $::ea_f5 sk_inv $::ea_inv sk_o $out sk_seeds $seeds sk_chip 0 sk_every 100000.0 sk_more 0 sk_then {} sk_force {}] { set ::$v $s }
    uplevel #0 [list source [file join $::EA_T eq1 soak.tcl]]
    if {[info commands ::sk_hook_ea0] ne ""} { rename ::sk_hook_ea0 {} }
    rename ::sk_hook ::sk_hook_ea0
    proc ::sk_hook {} { sk_hook_ea0; ea_on $::bn_n $::bn_o }
}
