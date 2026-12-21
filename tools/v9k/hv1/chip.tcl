# tools/v9k/hv1/chip.tcl (hv1, 2026-12-20): a game followed at the V9990's ports, with the rules of Yamaha's chip that openMSX forgives.
# Part of a ::bn_hook of tools/v9k/bn2/bn2.tcl (sourced at the machine's start, then: ch_on FOLDER ?END?). What it follows, read by tools/v9k/hv1/chip.py:
# - every write of P#4/P#3 (64h/63h): the registers mirrored; at R#52 (a command's start) the command with its place in the code;
# - every byte of P#0 (60h) and P#1 (61h), written or read; P#2, P#5, P#6, P#7 and the kanji and system ports (68h-6Fh);
# - (HW59) every byte into the turbo R's own V9958 (98h), which shows the boot's message or a test ROM's sound monitor;
# - a frame's work: commands, dots, bytes, in the drawn picture and in the blank; the pictures shown (v9_shown); layer A's scroll.
# THE CHIP'S RULE (::ch_rule 1): in P1 a command writes the other layer's bytes too, at the same lines, where its write mask leaves them
# open (docs/HW_V9990.md rule 1; the manual's page 53). openMSX writes the destination's layer alone, so ::ch_v is written there after it.
# ::ch_v 30h (entry 3, then entry 0) is what the real chip left for a fill of 1111h: a player's photos of test ROM 56 show entry 3 on every
# second dot (map 2's houses white: bank 0's 27,26,24; the shooting range's floor orange: bank 2's 9,7,2 by its line blanks' colours).
# ::ch_rule 0: only counted. ::ch_crc 1: a CRC of the VRAM, the palette and the registers at every picture's first line, so that two
# runs of one course compare picture by picture (chip.py --same A B).
# Files in FOLDER (written at END and every 20 s): chip.frames (a line a frame), chip.sites (the tables), chip.crc.
foreach {n v} {ch_rule 1 ch_v 0x30 ch_crc 1} { if {![info exists ::$n]} { set ::$n $v } }
set ::ch_r {}
for {set i 0} {$i < 64} {incr i} { lappend ::ch_r 0 }
set ::ch_sel 0
set ::ch_wii 0
set ::ch_ce 1                      ;# 1: CE read as 0 since the last command's start
set ::ch_pre 0                     ;# a command register written without that
set ::ch_q {}
set ::ch_open 0
set ::ch_opens 0
set ::ch_rok 0
set ::ch_pc -1
array unset ::ch_c                 ;# the commands by place
array unset ::ch_p                 ;# port bytes by place
array unset ::ch_g                 ;# registers by place
foreach n {fr nc md mb vd vb w0d w0b r0 p1d p1h p1b nr} { set ::ch_$n 0 }
set ::ch_ph 0
set ::ch_sh 0
set ::ch_s0 0                      ;# (v9_shown's low byte: 3906h of page 0's RAM, msx/v9k/v9ram.inc)
# a place in the code: "PC BANK SEGMENT", the interrupts' state added where asked
proc ch_at {} { format "%04X %d %d" [reg PC] [peek $::rg_label(sh_a)] [expr {[debug read ioports 0xFC] & 31}] }
proc ch_wh {} { format "%d.%d" [peek $::rg_label(st_map)] [peek $::rg_label(st_round)] }
# the beam: 0 the drawn picture, 1 a line's blank, 2 the frame's blank (or the display off)
proc ch_beam {} {
    set s [debug read ioports 0x65]
    if {$s & 0x40} { return 2 }
    if {!([debug read {Sunrise GFX9000 regs} 8] & 0x80)} { return 2 }
    return [expr {($s & 0x20) ? 1 : 0}]
}
# the CPU's interrupts: 0 off; 1 on where no routine that can come selects a V9990 register: out of the play (V9_HOLD 2: the frame's routine goes by
# V9_ILH, msx/equ.inc, and selects none), or in the bonus round's set-ups (map 255: its own routine selects none with R#9 0); 2 on where one can.
# R#9 0 by itself is not enough (HW59, 2026-12-21): the chip sets P#6's VI all the same, and at the V9958's next interrupt the play's routine comes and
# selects R#10. A build without V9_ILH (test ROMs to 58) has no such place in rounds 1 to 5
proc ch_ei {} {
    if {!([reg iff] & 1)} { return 0 }
    if {[info exists ::rg_label(V9_ILH)] && [peek $::rg_label(V9_HOLD)] == 2} { return 1 }
    expr {!([lindex $::ch_r 9] & 7) && [peek $::rg_label(st_map)] in {0 255} ? 1 : 2}
}
proc ch_w4 {} {
    set v $::wp_last_value
    set ::ch_sel [expr {$v & 63}]
    set ::ch_wii [expr {$v & 128}]
    set e [ch_ei]
    if {$e} { ch_n p "ei4 [ch_wh] [ch_at] R$::ch_sel i$e" }
}
proc ch_n {a k {n 1}} {
    if {[info exists ::ch_${a}($k)]} { incr ::ch_${a}($k) $n } else { set ::ch_${a}($k) $n }
}
proc ch_w3 {} {
    set v $::wp_last_value
    set s $::ch_sel
    if {$s >= 32} {
        lset ::ch_r $s $v
        if {!$::ch_ce} { set ::ch_pre 1 }
        if {$s == 52} { ch_cmd $v }
    } elseif {$s > 5} {
        # a register of the picture: its place, whether it changed, the beam, the display on
        set o [lindex $::ch_r $s]
        lset ::ch_r $s $v
        ch_n g "R$s [ch_wh] [ch_at] b[ch_beam] [expr {$o != $v ? {ch} : {eq}}] d[expr {[lindex $::ch_r 8] >> 7}]"
        incr ::ch_nr
    } else {
        lset ::ch_r $s $v
        if {$s == 5} { set ::ch_rok 1 }   ;# (a read address set whole, R#5 last: the bytes after it)
    }
    if {!$::ch_wii} { set ::ch_sel [expr {($s + 1) & 63}] }
}
proc ch_cmd {op} {
    set v $::ch_r
    set o [expr {$op >> 4}]
    set dx [expr {[lindex $v 36] + 256 * ([lindex $v 37] & 7)}]
    set dy [expr {[lindex $v 38] + 256 * ([lindex $v 39] & 15)}]
    set nx [expr {[lindex $v 40] + 256 * ([lindex $v 41] & 15)}]
    set ny [expr {[lindex $v 42] + 256 * ([lindex $v 43] & 15)}]
    set sx [expr {[lindex $v 32] + 256 * ([lindex $v 33] & 7)}]
    set sy [expr {[lindex $v 34] + 256 * ([lindex $v 35] & 15)}]
    set wl [lindex $v 46]; set wh [lindex $v 47]
    set b [expr {$dx >> 9 & 1}]
    set wo [expr {$b ? $wl : $wh}]
    set beam [ch_beam]
    set p1 [expr {([lindex $v 6] & 0xC0) == 0}]
    set k "[ch_wh] [ch_at] op[format %02X $op] h$b wm[format %02X%02X $wh $wl] arg[lindex $v 44] lop[format %02X [lindex $v 45]] s[expr {$sx >> 9 & 1}] ce[expr {$::ch_pre ? 0 : 1}] ei[ch_ei] p$p1"
    if {[info exists ::ch_c($k)]} {
        set e $::ch_c($k)
        lset e 0 [expr {[lindex $e 0] + 1}]
        if {$dy < [lindex $e 2]} { lset e 2 $dy }
        if {$dy + $ny - 1 > [lindex $e 3]} { lset e 3 [expr {$dy + $ny - 1}] }
        if {$dx < [lindex $e 4]} { lset e 4 $dx }
        if {$dx + $nx - 1 > [lindex $e 5]} { lset e 5 [expr {$dx + $nx - 1}] }
        if {$nx * $ny > [lindex $e 6]} { lset e 6 [expr {$nx * $ny}] }
        if {$beam == 0 || $beam == 1} { lset e 7 [expr {[lindex $e 7] + 1}] }
        set ::ch_c($k) $e
    } else {
        set ::ch_c($k) [list 1 [format %.3f [machine_info time]] $dy [expr {$dy + $ny - 1}] $dx [expr {$dx + $nx - 1}] [expr {$nx * $ny}] [expr {$beam < 2 ? 1 : 0}] "[format %04X [expr {[lindex $v 48] + 256 * [lindex $v 49]}]] $sy"]
    }
    incr ::ch_nc
    set n [expr {$nx * $ny}]
    if {$o == 2} {
        if {$beam < 2} { incr ::ch_vd $n } else { incr ::ch_vb $n }
    } else {
        if {$beam < 2} { incr ::ch_md $n } else { incr ::ch_mb $n }
    }
    set ::ch_ce 0
    set ::ch_pre 0
    if {!$p1 || $wo == 0} { return }
    if {$o == 0 || $o == 3 || $o == 5 || $o >= 13} { return }
    incr ::ch_open
    incr ::ch_opens
    if {!$::ch_rule} { return }
    set arg [lindex $v 44]
    set x [expr {$dx & 255}]
    if {$arg & 4} { set x [expr {$x - $nx + 1}] }
    if {$arg & 8} { set dy [expr {$dy - $ny + 1}] }
    set b0 [expr {$x >> 1}]
    set n [expr {(($x + $nx + 1) >> 1) - $b0}]
    if {$n > 128} { set n 128 }
    lappend ::ch_q [list [expr {$b ? 0 : 0x40000}] $dy $ny $b0 $n $wo]
    after time 0.0001 ch_put
}
# the other layer's bytes (a mask that opens some of the bits writes those alone)
proc ch_put {} {
    set q $::ch_q
    set ::ch_q {}
    foreach e $q {
        lassign $e base dy ny b0 n wo
        for {set i 0} {$i < $ny} {incr i} {
            set a [expr {$base + (($dy + $i) & 2047) * 128 + $b0}]
            if {$wo == 255} {
                debug write_block {Sunrise GFX9000 VRAM} $a [binary format a$n [string repeat [binary format c $::ch_v] $n]]
            } else {
                binary scan [debug read_block {Sunrise GFX9000 VRAM} $a $n] cu* l
                set m {}
                foreach c $l { lappend m [expr {($c & ~$wo) | ($::ch_v & $wo)}] }
                debug write_block {Sunrise GFX9000 VRAM} $a [binary format c* $m]
            }
        }
    }
}
proc ch_r5 {} { if {!([debug read ioports 0x65] & 1)} { set ::ch_ce 1 } }
# P#0: the bytes of one place counted together (an OTIR's PC stays)
proc ch_w0 {} {
    set pc [reg PC]
    if {$pc != $::ch_pc} {
        set ::ch_pc $pc
        set k "w0 [ch_wh] [ch_at] ei[expr {[reg iff] & 1}]"
        set ::ch_kd "$k d"
        set ::ch_kb "$k b"
        foreach x [list $::ch_kd $::ch_kb] { if {![info exists ::ch_p($x)]} { set ::ch_p($x) 0 } }
    }
    set ::ch_rok 0
    if {$::ch_ph} { incr ::ch_w0b; incr ::ch_p($::ch_kb) } else { incr ::ch_w0d; incr ::ch_p($::ch_kd) }
}
# a read: a1 since its address was set no byte was written to P#0, a0 one was (reads and writes in turn: docs/HW_V9990.md rule 10)
proc ch_r0 {} { incr ::ch_r0; ch_n p "r0 [ch_wh] [ch_at] ei[expr {[reg iff] & 1}] a$::ch_rok c[expr {[debug read ioports 0x65] & 1}] b[ch_beam]" }
proc ch_w1 {} {
    set b [ch_beam]
    if {$b == 2} { incr ::ch_p1b } elseif {$b == 1} { incr ::ch_p1h } else { incr ::ch_p1d }
    ch_n p "w1 [ch_wh] [ch_at] ei[expr {[reg iff] & 1}] b$b"
}
proc ch_98 {} { ch_n p "v58 [ch_wh] [ch_at]" }
proc ch_o {d} { ch_n p "$d[format %X [expr {$::wp_last_address & 15}]] [ch_wh] [ch_at] v[expr {$d eq {w} ? $::wp_last_value : 0}] b[ch_beam]" }
# the picture's first line and its end: from the chip's own frame (P#5's VR), asked for at each line's time from the VI's
proc ch_w6 {} {
    ch_n p "w6 [ch_wh] [ch_at] v$::wp_last_value"
    if {!($::wp_last_value & 1)} { return }
    puts $::ch_f [format "%.5f %d %d %d %d  %d %d %d %d %d  %d %d %d  %d %d %d  %d %d  %d %d" [machine_info time] \
        [peek $::rg_label(st_map)] [peek $::rg_label(st_round)] [peek $::rg_label(flow)] $::ch_sh \
        $::ch_nc $::ch_md $::ch_mb $::ch_vd $::ch_vb $::ch_w0d $::ch_w0b $::ch_r0 $::ch_p1d $::ch_p1h $::ch_p1b $::ch_nr $::ch_open \
        [expr {([lindex $::ch_r 19] & 7) + 8 * [lindex $::ch_r 20]}] [expr {[lindex $::ch_r 17] + 256 * ([lindex $::ch_r 18] & 31)}]]
    foreach n {nc md mb vd vb w0d w0b r0 p1d p1h p1b nr open} { set ::ch_$n 0 }
    set ::ch_ph 1
    incr ::ch_fr
    after time 0.00310 ch_disp
}
proc ch_disp {} {
    set ::ch_ph 0
    if {$::ch_crc} {
        set c [zlib crc32 [debug read_block {Sunrise GFX9000 VRAM} 0 0x80000]]
        set c [zlib crc32 [debug read_block {Sunrise GFX9000 palette} 0 256] $c]
        set c [zlib crc32 [debug read_block {Sunrise GFX9000 regs} 6 23] $c]
        puts $::ch_fc "[format %.5f [machine_info time]] [format %08X $c]"
    }
}
proc ch_shown {} { incr ::ch_sh }
proc ch_dump {} {
    flush $::ch_f
    flush $::ch_fc
    set f [open [file join $::ch_o chip.sites] w]
    puts $f "rule $::ch_rule v $::ch_v frames $::ch_fr end [format %.3f [machine_info time]] open $::ch_opens"
    foreach k [lsort [array names ::ch_c]] { puts $f "C $k : $::ch_c($k)" }
    foreach k [lsort [array names ::ch_g]] { puts $f "G $k : $::ch_g($k)" }
    foreach k [lsort [array names ::ch_p]] { puts $f "P $k : $::ch_p($k)" }
    close $f
}
proc ch_again {} { ch_dump; after time 20 ch_again }
proc ch_on {o {end ""}} {
    set ::ch_o $o
    set ::ch_f [open [file join $o chip.frames] w]
    set ::ch_fc [open [file join $o chip.crc] w]
    fconfigure $::ch_f -buffersize 65536
    fconfigure $::ch_fc -buffersize 65536
    debug set_watchpoint write_io 0x64 {} ch_w4
    debug set_watchpoint write_io 0x63 {} ch_w3
    debug set_watchpoint write_io 0x60 {} ch_w0
    debug set_watchpoint read_io 0x60 {} ch_r0
    debug set_watchpoint write_io 0x61 {} ch_w1
    debug set_watchpoint read_io 0x61 {} {ch_o r}
    debug set_watchpoint write_io 0x62 {} {ch_o w}
    debug set_watchpoint read_io 0x62 {} {ch_o r}
    debug set_watchpoint read_io 0x63 {} {ch_o r}
    debug set_watchpoint read_io 0x65 {} ch_r5
    debug set_watchpoint write_io 0x66 {} ch_w6
    foreach p {0x65 0x67 0x68 0x69 0x6A 0x6B 0x6C 0x6D 0x6E 0x6F} { debug set_watchpoint write_io $p {} {ch_o w} }
    set w [expr {12 - [machine_info time]}]             ;# (12 s: the boot is over)
    after time [expr {$w > 0.01 ? $w : 0.01}] {debug set_watchpoint write_io 0x98 {} ch_98}
    debug set_watchpoint write_mem 0x3906 {} {if {$::wp_last_value == (($::ch_s0 + 1) & 255)} { ch_shown }; set ::ch_s0 $::wp_last_value}
    if {$end ne ""} { after time [expr {$end - 0.05 - [machine_info time]}] ch_dump }
    # (a played course ends by itself, before ::bn_end: what comes after the last mark is written there)
    if {[info procs ::bn_done] ne "" && [string first ch_dump [info body ::bn_done]] < 0} { proc ::bn_done {} "ch_dump\n[info body ::bn_done]" }
    after time 20 ch_again
}
