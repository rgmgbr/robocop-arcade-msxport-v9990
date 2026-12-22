# tools/v9k/eq2/eyes.tcl (eq2v, 2026-12-21): the V9990's picture, every frame of a whole game, for tools/v9k/eq2/film.py. Headless openMSX draws no
# picture (renderer none), so its "record" has nothing to write: the chip's whole state is kept instead, as differences, and film.py draws it.
# Part of a ::bn_hook of tools/v9k/bn2/bn2.tcl, or of any run's start: source it, then ey_on FOLDER.
#   ::ey_from S   the first second kept (default 6)
#   ::ey_chip 1   the real chip's write rule (tools/v9k/hv1/chip.tcl's, its commands alone): a command writes the other layer's bytes too where its write
#                 mask leaves them open. 0 where chip.tcl is on by itself (it puts the bytes in), or for openMSX's own rule
#   ::ey_fine {T0 T1 ...}  between T0 and T1 a sample every ::ey_step lines (8) too, for what changes amid a picture
# The V9990's frame runs free from the power-on (262 lines of 1,368 clocks), so its phase is taken once and every sample falls on its line by the clock.
# FOLDER/ey.bin, a record a sample: a byte's kind, the frame's number (int), the machine's seconds (double), the line (int), the length (int), then that many bytes
# (raw deflate) of: [A alone: the game's state (ey_state; film.py STATE), the events since the last A (an int, their bytes: double T, kind, a, b)], the registers (64), the
# palette (256), the VRAM's lines of 128 bytes that differ from the sample before (a short, the line's number, and its bytes).
#   A   at the picture's first line (P#5's VR falls);   B   at its end (line 212, before the frame's interrupt is served);   F   a fine one
#   events: 1 a palette byte (R#14 after it, the byte); 2 a register from R#6 to R#28 (its number, the byte)
foreach {n v} {ey_from 6.0 ey_chip 1 ey_fine {} ey_step 8} { if {![info exists ::$n]} { set ::$n $v } }
set ::EY_DIR [file dirname [file normalize [info script]]]
set ::EY_L [expr {1368.0 / 21477270.0}]
set ::EY_F [expr {262 * $::EY_L}]
set ::EY_V {Sunrise GFX9000 VRAM}
set ::EY_R {Sunrise GFX9000 regs}
set ::EY_P {Sunrise GFX9000 palette}

proc ey_b {n} { peek $::rg_label($n) }
proc ey_w {n} { peek16 $::rg_label($n) }
proc ey_state {} {
    set s [binary format ccccissss [ey_b st_map] [ey_b st_round] [ey_b flow] [ey_b V9_HOLD] $::ey_nt [ey_w cam_x] [ey_w cam_y] [ey_w rx] [ey_w ry]]
    append s [binary format cccccccc [ey_b r_state] [ey_b r_energy] [ey_b lives] [ey_b wp_cur] [ey_b ED_PH] [ey_b front_mode] [ey_b joy] 0]
    # the renderer's RAM (msx/v9k/v9ram.inc VARS9 to SWRAM's end) of the round's page 0; then rounds 4 and 5's three marks that soak.tcl's sk_shown writes too
    set g [expr {[ey_b st_map] in {3 4} && [ey_b st_round] in {4 5} ? 0x24000 : 0x20000}]
    append s [debug read_block {Main RAM} [expr {$g + 0x3900}] 512]
    append s [debug read_block {Main RAM} 0x25B8A 1] [debug read_block {Main RAM} 0x25B9F 1] [debug read_block {Main RAM} 0x27947 1] [binary format c 1]
    append s [debug read_block {Main RAM} [expr {$g + 0x3100}] 512]           ;# (SLOTKEY: what cell the program holds each of the 256 sprite patterns for)
    return $s
}
# what of the VRAM differs from the last sample, 128 bytes (a line of 256 dots) a piece
proc ey_diff {} {
    set v [debug read_block $::EY_V 0 0x80000]
    set o $::ey_v
    if {$v eq $o} { return "" }
    set ::ey_v $v
    set out [binary format a0 ""]
    for {set i 0} {$i < 0x80000} {incr i 0x4000} {
        set a [string range $v $i [expr {$i + 0x3FFF}]]
        set b [string range $o $i [expr {$i + 0x3FFF}]]
        if {$a eq $b} continue
        for {set j 0} {$j < 0x4000} {incr j 0x400} {
            set c [string range $a $j [expr {$j + 0x3FF}]]
            set d [string range $b $j [expr {$j + 0x3FF}]]
            if {$c eq $d} continue
            for {set k 0} {$k < 0x400} {incr k 128} {
                set e [string range $c $k [expr {$k + 127}]]
                if {$e ne [string range $d $k [expr {$k + 127}]]} { append out [binary format s [expr {($i + $j + $k) >> 7}]] $e }
            }
        }
    }
    return $out
}
proc ey_put {kind line head} {
    debug read ioports 0x65          ;# (a look at the status brings the command engine up to now)
    set x $head
    append x [debug read_block $::EY_R 0 64] [debug read_block $::EY_P 0 256] [ey_diff]
    set z [zlib deflate $x 1]
    puts -nonewline $::ey_f [binary format aidii $kind $::ey_n [machine_info time] $line [string length $z]]
    puts -nonewline $::ey_f $z
}
proc ey_a {} {
    if {![info exists ::ey_f]} return
    incr ::ey_n
    set now [machine_info time]
    after time [expr {$::ey_t0 + ($::ey_n + 1) * $::EY_F - $now}] ey_a
    after time [expr {212 * $::EY_L}] ey_e
    set ev $::ey_ev
    set ::ey_ev [binary format a0 ""]
    ey_put A 0 "[ey_state][binary format i [string length $ev]]$ev"
    foreach {a b} $::ey_fine {
        if {$now >= $a && $now < $b} {
            for {set l $::ey_step} {$l < 212} {incr l $::ey_step} { after time [expr {$l * $::EY_L}] "ey_put F $l {}" }
        }
    }
}
proc ey_e {} { if {[info exists ::ey_f]} { ey_put B 212 "" } }
# the phase: the earliest sighting of VR's fall over 0.1 s of every instruction's P#5
proc ey_cal {} {
    set ::ey_cs 0
    set ::ey_cl {}
    set ::ey_cc [debug set_condition 1 { set v [expr {[debug read ioports 0x65] & 0x40}]; if {$::ey_cs && !$v} { lappend ::ey_cl [machine_info time] }; set ::ey_cs $v }]
    after time 0.12 ey_calend
}
proc ey_calend {} {
    debug remove_condition $::ey_cc
    if {[llength $::ey_cl] < 3} { after time 0.5 ey_cal; return }
    set t0 [expr {[lindex $::ey_cl 0] - $::EY_F / 2}]
    set m $::EY_F
    foreach t $::ey_cl { set d [expr {fmod($t - $t0, $::EY_F)}]; if {$d < $m} { set m $d } }
    set ::ey_t0 [expr {$t0 + $m}]
    set now [machine_info time]
    set a [expr {$::ey_from > $now + 0.02 ? $::ey_from : $now + 0.02}]
    set ::ey_n [expr {int(ceil(($a - $::ey_t0) / $::EY_F)) - 1}]
    after time [expr {$::ey_t0 + ($::ey_n + 1) * $::EY_F - $now}] ey_a
}
proc ey_w1 {} { append ::ey_ev [binary format dccc [machine_info time] 1 [debug read $::EY_R 14] $::wp_last_value] }
proc ey_w4 {} { set v $::wp_last_value; set ::ey_sel [expr {$v & 63}]; set ::ey_wii [expr {$v & 128}] }
proc ey_w3 {} {
    set s $::ey_sel
    if {$s >= 6 && $s <= 28} { append ::ey_ev [binary format dccc [machine_info time] 2 $s $::wp_last_value] }
    if {!$::ey_wii} { set ::ey_sel [expr {($s + 1) & 63}] }
}
proc ey_off {} {
    if {![info exists ::ey_f]} return
    close $::ey_f
    unset ::ey_f
}
proc ey_on {o} {
    catch { ey_off }
    set ::ey_o $o
    set ::ey_f [open [file join $o ey.bin] w]
    fconfigure $::ey_f -translation binary -buffering full -buffersize 1000000
    set ::ey_v ""
    set ::ey_ev [binary format a0 ""]
    set ::ey_nt 0
    set ::ey_sel 0
    set ::ey_wii 0
    debug set_watchpoint write_io 0x61 {} ey_w1
    debug set_watchpoint write_io 0x64 {} ey_w4
    debug set_watchpoint write_io 0x63 {} ey_w3
    debug set_bp $::rg_label(tk_go) {} { incr ::ey_nt }
    if {$::ey_chip} {
        source [file join $::EY_DIR .. hv1 chip.tcl]
        set ::ch_rule 1
        proc ch_n {a k {n 1}} {}
        proc ch_doff {} {}
        proc ch_back {} {}
        foreach {p v} {ch_wh "" ch_at "" ch_beam 9 ch_in 0 ch_ei 0} { proc $p {} "return [list $v]" }          ;# (its reports are not wanted here)
        debug set_watchpoint write_io 0x64 {} ch_w4
        debug set_watchpoint write_io 0x63 {} ch_w3
    }
    after time 0.3 ey_cal
    if {[info procs ::bn_done] ne "" && [string first ey_off [info body ::bn_done]] < 0} { proc ::bn_done {} "ey_off\n[info body ::bn_done]" }
}
