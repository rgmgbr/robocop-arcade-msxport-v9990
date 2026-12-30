# tools/v9k/hs1/hsvol.tcl (hs2, 2026-12-21): every volume the game sets, on every passage of a game played, for hsvol.py.
# Whole games, one after another in a headless openMSX (FS-A1GT + gfx9000 + MoonSound), each with the OPL4 recorded (its FM on the left, its
# wave part on the right, every other sound off) and every volume logged. Before sourcing:
#   ::hv_p     the plain D4 build's prefix (PRE.rom with PRE.labels, PRE.farN.labels and PRE.snd.labels beside it)
#   ::hv_pc    the same build's prefix for the chain (tools/v9k/m2t45/mkp45.sh's folder)
#   ::hv_out   the runs' folder
#   ::hv_only  the courses (default: r1 chain)
# The courses: r1 round 1 played to its clear (tools/v9k/jy5/r12same.tcl's keys); chain rounds 2 to 6 played to their real ends, both shooting ranges among
# them, the name entry and the front (tools/v9k/nft57/chain57.tcl); f5 as chipq.tcl's (::hv_f5: the cheat build's prefix).
# OUT/COURSE/vol.txt, "T ..." with the machine's time in seconds:
#   0 RR VV, 1 RR VV, w RR VV   a register written: the FM's two banks, the wave part (its memory's bytes, 06h, left out)
#   V CC O F                    an effect's volume on the SCC: the command, the table's volume, the one written (msx/sound.asm pq_v)
#   S N VV                      the SCC's volume register N written
#   M init|done|cmd|phrase ...  a start-up and its end, a request that op_cmd takes, a phrase of the OKI's (with its state)
# OUT/COURSE/opl4.wav from second 1 on ("M wav").
set ::HV_DIR [file dirname [file normalize [info script]]]
set ::HV_T [file dirname $::HV_DIR]
if {![info exists ::hv_only]} { set ::hv_only {r1 chain} }
proc hv_put {s} { puts $::hv_f "[format %.5f [machine_info time]] $s" }
proc hv_sig {label} {                   ;# a condition: the sound's bank is at 8000h (its bytes at the label)
    set a $::hv_sn($label)
    set f [open $::hv_n.rom rb]
    seek $f [expr {$::rg_label(SND_BANK) * 0x2000 + $a - 0x8000}]
    binary scan [read $f 4] su2 w
    close $f
    return "\[peek16 $a\] == [lindex $w 0] && \[peek16 [expr {$a + 2}]\] == [lindex $w 1]"
}
proc hv_state {} {
    format "opl_on %02X op_on %d op_tune %d op_fade %d op_fdt %d op_lvl %02X round %d map %d" [peek $::rg_label(opl_on)] [peek $::hv_sn(op_on)] \
        [peek $::hv_sn(op_tune)] [peek $::hv_sn(op_fade)] [peek $::hv_sn(op_fdt)] [peek $::hv_sn(op_lvl)] [peek $::rg_label(st_round)] [peek $::rg_label(st_map)]
}
proc hv_w {} {
    set v $::wp_last_value
    switch [expr {$::wp_last_address & 0xFF}] {
        196 { set ::hv_s0 $v }
        197 { hv_put [format "0 %02X %02X" $::hv_s0 $v] }
        198 { set ::hv_s1 $v }
        199 { hv_put [format "1 %02X %02X" $::hv_s1 $v] }
        126 { set ::hv_sw $v }
        127 { if {$::hv_sw != 6} { hv_put [format "w %02X %02X" $::hv_sw $v] } }
    }
}
proc hv_pan {} {
    foreach d [machine_info sounddevice] {
        if {[string match -nocase {*moonsound*fm*} $d]} {
            set ::${d}_balance -100; set ::${d}_volume 75
        } elseif {[string match -nocase {*moonsound*} $d]} {
            set ::${d}_balance 100; set ::${d}_volume 75
        } else { set ::${d}_volume 0 }
    }
    set ::mute off
    set ::master_volume 75
}
proc hv_tick {} { hv_put "M state [hv_state]"; after time 2 hv_tick }
proc hv_off {args} {
    if {![info exists ::hv_f]} return
    hv_put "M end [hv_state]"
    catch {record stop}
    close $::hv_f
    unset ::hv_f
}
proc hv_wrap {p} {                      ;# (the course's own end closes the record first)
    if {[info commands $p] eq ""} return
    if {[info commands ${p}_hv0] ne ""} { rename ${p}_hv0 {} }
    rename $p ${p}_hv0
    proc $p {args} "hv_off; if {!\[hv_next\]} { uplevel #0 \[linsert \$args 0 ${p}_hv0\] }"
}
proc hv_next {} {                       ;# 1: the queue is over and the chain comes (bn2.tcl loads bnqueue.tcl anew, so not from there)
    if {[llength $::bn_queue] || $::hv_then eq ""} { return 0 }
    set c $::hv_then
    set ::hv_then ""
    set ::pause on
    after realtime 1 $c
    return 1
}
proc hv_on {n o} {
    set ::hv_n $n
    file mkdir $o
    array unset ::hv_sn
    set f [open $n.snd.labels r]
    foreach line [split [read $f] "\n"] {
        if {[regexp {^(\w+):\s+equ\s+\$([0-9a-fA-F]+)} $line -> name hex]} { set ::hv_sn($name) [expr {"0x$hex"}] }
    }
    close $f
    set ::hv_f [open [file join $o vol.txt] w]
    set ::hv_s0 0; set ::hv_s1 0; set ::hv_sw 0
    hv_pan
    after time 0.5 hv_pan
    debug set_watchpoint write_io {0xC4 0xC7} {} hv_w
    debug set_watchpoint write_io {0x7E 0x7F} {} hv_w
    debug set_watchpoint write_mem {0x988A 0x988E} "\[peek $::rg_label(sh_8)\] == $::rg_label(SND_BANK)" {
        hv_put [format "S %d %02X" [expr {$::wp_last_address - 0x988A}] $::wp_last_value]
    }
    debug set_bp $::hv_sn(x_snd_init) [hv_sig x_snd_init] {
        hv_put "M init [hv_state]"
        set ::hv_rb [debug set_bp [peek16 [reg sp]] {} {debug remove_bp $::hv_rb; hv_put "M done [hv_state]"}]
    }
    debug set_bp $::hv_sn(op_cmd) [hv_sig op_cmd] {hv_put [format "M cmd %02X %s" [reg a] [hv_state]]}
    debug set_bp $::hv_sn(okc1) [hv_sig okc1] {hv_put [format "M phrase %02X %s" [expr {[reg e] == 18 ? 0x28 : [reg e] + 0x3E}] [hv_state]]}
    debug set_bp $::hv_sn(pq_v) [hv_sig pq_v] {hv_put [format "V %02X %d %d" [peek [expr {[reg ix] + $::hv_sn(PS_CMD)}]] [reg c] [reg a]]}
    set ::hv_wav [file join $o opl4.wav]
    after time 1 {file delete $::hv_wav; record start -audioonly -stereo $::hv_wav; hv_put "M wav"}
    after time 2 hv_tick
    hv_wrap bn_done
    hv_wrap v9r_end
}
source [file join $::HV_T bn2 bnqueue.tcl]
set ::bn_queue {}
proc hv_run {n rom end keys {f5 {}} {hook ""} {extra ""}} {
    lappend ::bn_queue "set ::bn_machine Panasonic_FS-A1GT+gfx9000+moonsound; set ::bn_n {$rom}; set ::bn_o {$::hv_out/$n}; set ::bn_end $end; set ::bn_keys {$keys}; set ::bn_f5 {$f5}; set ::bn_shots {}; $extra; set ::bn_hook {$hook; hv_on {$rom} {$::hv_out/$n}}"
}
proc hv_chain {} {                      ;# (chain57.tcl makes its own machine: the log goes on when it is there)
    file mkdir $::hv_out/chain
    set ::c54_n $::hv_pc
    set ::c54_o $::hv_out/chain/
    set ::c54_m G
    set ::c54_tail 640
    set ::c54_dt 600.0
    after machine_switch {hv_on $::hv_pc $::hv_out/chain}
    uplevel #0 [list source [file join $::HV_T nft57 chain57.tcl]]
}
set ::hv_then ""
foreach n $::hv_only {
    switch $n {
        r1 { hv_run r1 $::hv_p 420 {0 - 10.00 A 10.30 - 26.0747 A 26.3747 -} {} "source [file join $::HV_T jy5 r12same.tcl]" "set ::rs_map 1; set ::rs_mode play; set ::rs_n 9000; set ::rs_dumps {}" }
        f5 { hv_run f5 $::hv_f5 330 {0 - 10.00 A 10.30 - 26.00 A 26.30 -} {45 95 125 160 210 250} }
        chain { set ::hv_then hv_chain }
    }
}
if {[llength $::bn_queue]} { bn_qnext } else { hv_next }
