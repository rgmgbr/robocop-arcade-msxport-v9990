# tools/v9k/hv1/chip.tcl (hv1, 2026-12-20): a game followed at the V9990's ports, with the rules of Yamaha's chip that openMSX forgives.
# Part of a ::bn_hook of tools/v9k/bn2/bn2.tcl (sourced at the machine's start, then: ch_on FOLDER ?END?). What it follows, read by tools/v9k/hv1/chip.py:
# - every write of P#4/P#3 (64h/63h): the registers mirrored; at R#52 (a command's start) the command with its place in the code;
# - every byte of P#0 (60h) and P#1 (61h), written or read; P#2, P#5, P#6, P#7 and the kanji and system ports (68h-6Fh);
# - (HW59) every byte into the turbo R's own V9958 (98h), which shows the boot's message or a test ROM's sound monitor;
# - (EQ1) the beam's line by the clock, not by P#5's VR alone, which is 1 in the drawn borders too (ch_pb); a read address set while a command
#   runs; each display-off with what of its page changed before the chip's next frame (ch_doff); a backdrop that is not black while the display
#   is off (ch_back); a bank register written, and code above B800h run, by the V9990's interrupt (ch_in);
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
set ::ch_tv -1.0                   ;# (EQ1) the V9990's phase: a rise of VR (line 212's start) and of HR (a line's picture end), seconds
set ::ch_th -1.0
unset -nocomplain ::ch_vp            ;# (HW61) the palette and R#9 at the last VI
set ::ch_cal {}
set ::ch_lv {}                     ;# the interrupts under way, the innermost last: {SP RETURN-ADDRESS KIND}, KIND 1 the V9990's frame's, 2 its line's, 0 another
set ::ch_ev {}                     ;# events with their time, for a reader (E lines)
set ::ch_bds {}                    ;# the backdrop's fault that stands (its row), since when
set ::ch_bdt 0
set ::ch_pet 0                     ;# the last palette byte in a drawn line
set ::CH_L [expr {1368.0 / 21477270.0}]
set ::CH_F [expr {262 * $::CH_L}]
set ::CH_VR {Sunrise GFX9000 VRAM}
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
# (EQ1) the same by the clock, for the palette. P#5's VR says "blank" in the drawn borders too. The V9990's frame (Yamaha's manual, p. 102-103; openMSX's
# is a line later): the lower border lines 212-226, the true blank 227-247, the upper border 248-261, the picture 0-211; a line from its picture's
# end, in master clocks: the right border 0-60, the true blank 60-288, the left border 288-344, the picture. A palette write in a border shows as a
# dot there as it does in the picture. 0 the picture, 1 a line's true blank, 2 the frame's, 3 the lower border, 4 the upper one, 5 a line's borders, 6 the display off
proc ch_pb {} {
    if {!([debug read {Sunrise GFX9000 regs} 8] & 0x80)} { return 6 }
    if {$::ch_tv < 0} { return [ch_beam] }
    set t [machine_info time]
    set k [expr {int(floor(($t - $::ch_tv) / $::CH_L)) % 262}]
    if {$k >= 15 && $k <= 35} { return 2 }
    set u [expr {fmod($t - $::ch_th, $::CH_L) * 21477270.0}]
    if {$u >= 60 && $u < 288} { return 1 }
    if {$k < 15} { return 3 }
    if {$k < 50} { return 4 }
    expr {$u < 344 ? 5 : 0}
}
# the phase: openMSX's V9990 frame runs free (262 lines of 1,368 clocks from the power-on), so 0.1 s of every instruction's P#5 gives it for the whole run: the
# earliest sighting of each edge (tools/v9k/paltime.py). Done twice (at 0.3 s and 13 s); the second one tells in chip.sites how far it lay from the first
proc ch_calgo {} {
    set ::ch_cst 0xFF
    set ::ch_cvs {}
    set ::ch_chs {}
    set ::ch_cc [debug set_condition 1 ch_calst]
    after time 0.1 ch_calend
}
proc ch_calst {} {
    set s [debug read ioports 0x65]
    set up [expr {$s & ~$::ch_cst}]
    if {$up & 0x20} { lappend ::ch_chs [machine_info time] }
    if {$up & 0x40} { lappend ::ch_cvs [machine_info time] }
    set ::ch_cst $s
}
proc ch_phase {l p} {
    set t0 [expr {[lindex $l 0] - $p / 2}]
    set m $p
    foreach t $l { set d [expr {fmod($t - $t0, $p)}]; if {$d < $m} { set m $d } }
    expr {$t0 + $m}
}
proc ch_calend {} {
    debug remove_condition $::ch_cc
    if {[llength $::ch_cvs] < 2 || [llength $::ch_chs] < 20} { lappend ::ch_cal none; return }
    set v [ch_phase $::ch_cvs $::CH_F]
    set h [ch_phase $::ch_chs $::CH_L]
    if {$::ch_tv >= 0} {
        set d [expr {fmod($v - $::ch_tv + $::CH_F / 2, $::CH_F) - $::CH_F / 2}]
        lappend ::ch_cal [format %.2f [expr {$d / $::CH_L}]]
    } else { lappend ::ch_cal 0 }
    set ::ch_tv $v
    set ::ch_th $h
    if {![info exists ::ch_vp]} { ch_vpg }
}
# (HW61) the palette and R#9 as they stand at every VI, before the frame's work: a play field's last lines show these, so with the bands of colours running (IEH) the
# palette of the next VI has to be this one again (ch_dofe): the HUD's entries differ at every other line, and a display-off comes at any of them
proc ch_vpg {} {
    set ::ch_vp [list [debug read_block {Sunrise GFX9000 palette} 0 256] [debug read {Sunrise GFX9000 regs} 9]]
    set w [expr {$::CH_F - fmod([machine_info time] - $::ch_tv, $::CH_F) + 1e-6}]
    if {$w < 1e-4} { set w [expr {$w + $::CH_F}] }
    after time $w ch_vpg
}
# (EQ1) the interrupts under way in the play. Each enters at ISR_RAM (the IM 2 table's every value; a jump there, C3h: the front's and the bonus round's own routines
# are left out): its level of the stack is kept with its return address, and it runs as long as the stack is no higher and that address still stands there. Which
# one it is, the acknowledgement of a V9990 flag tells (ch_w6). The dispatcher's RETI (right before V9_GATE) ends the V9990's: a call made again from the very
# place that was interrupted would put the same address on the same level
proc ch_isr {} { if {[peek $::rg_label(ISR_RAM)] == 0xC3} ch_lev }
# (snd_isr, which the frame's routine calls at its end for the music a V9958's VBL left meanwhile, V9_BUSY, is a level of its own: that VBL cannot come amid a
# refill, the gate sends it back, so the driver's bank changes are under none)
proc ch_lev {} {
    ch_in
    set sp [reg SP]
    lappend ::ch_lv [list $sp [expr {[peek $sp] + 256 * [peek [expr {($sp + 1) & 65535}]]}] 0]
}
proc ch_ret {} { while {[llength $::ch_lv] && [lindex $::ch_lv end 0] <= [reg SP]} { set ::ch_lv [lrange $::ch_lv 0 end-1] } }
# 1: in the work of the V9990's frame interrupt; 2: its line's; 0: in the main program, or in the V9958's interrupt (which may nest in those two)
proc ch_in {} {
    while {[llength $::ch_lv]} {
        lassign [lindex $::ch_lv end] sp ra k
        if {[reg SP] <= $sp && [peek $sp] + 256 * [peek [expr {($sp + 1) & 65535}]] == $ra} { return $k }
        set ::ch_lv [lrange $::ch_lv 0 end-1]
    }
    return 0
}
# a bank register of the cartridge (9000h: 8000h's, B000h: A000h's) written by that work: i1 the frame's, i2 the line's; g the gate's mask of flags (V9_GATE+4:
# 3 lets both in amid a sound effect's refill, 2 the line's alone); f1 a refill is under way just now (ISR_RAM holds the gate)
proc ch_bk {r} {
    if {![llength $::ch_lv]} return
    set k [ch_in]
    if {!$k} return
    set f [expr {[peek [expr {$::rg_label(ISR_RAM) + 1}]] + 256 * [peek [expr {$::rg_label(ISR_RAM) + 2}]] == $::rg_label(V9_GATE)}]
    ch_n p "bk [ch_wh] [ch_at] $r i$k g[peek [expr {$::rg_label(V9_GATE) + 4}]] f$f"
}
# (EQ1) the display put off at a line where the picture is not over (l1), or in the lower border after it (l0). Nobody's manual says when the chip takes the bit: if
# only at its next frame's start, the page is drawn on until the next VI. So what of the page shown changed by then: colours, registers, names and patterns in the
# window, the sprites' table (docs/HW_V9990.md rule 15)
proc ch_doff {} {
    if {$::ch_tv < 0} return
    set t [machine_info time]
    set d [expr {$t - $::ch_tv}]
    set k [expr {int(floor($d / $::CH_L)) % 262}]
    set key "[ch_wh] [ch_at]"
    ch_n p "do $key l[expr {$k < 15 ? 0 : 1}]"
    lappend ::ch_ev "[format %.5f $t] the display off, line [expr {($k + 212) % 262}]: $key"
    if {$k < 15} return
    set r [list [debug read_block $::CH_VR 0 0x80000] [debug read_block {Sunrise GFX9000 palette} 0 256] [debug read_block {Sunrise GFX9000 regs} 0 64]]
    if {[info exists ::ch_vp] && ([lindex $::ch_vp 1] & 2)} { lset r 1 [lindex $::ch_vp 0] }
    after time [expr {$::CH_F * ceil($d / $::CH_F) - $d}] [list ch_dofc $key $r]
}
proc ch_of {key what n} {
    ch_n p "of $key $what" $n
    lappend ::ch_ev "[format %.5f [machine_info time]] by the next frame: $what $n: $key"
}
proc ch_dofc {key old} { if {[catch {ch_dofe $key $old} e]} { lappend ::ch_ev "[format %.5f [machine_info time]] ERROR $e: $key" } }
proc ch_dofe {key old} {
    lassign $old v0 p0 r0
    set v1 [debug read_block $::CH_VR 0 0x80000]
    set p1 [debug read_block {Sunrise GFX9000 palette} 0 256]
    set r1 [debug read_block {Sunrise GFX9000 regs} 0 64]
    if {$p0 ne $p1} {
        set n 0
        for {set i 0} {$i < 64} {incr i} { if {[string range $p0 [expr {4 * $i}] [expr {4 * $i + 2}]] ne [string range $p1 [expr {4 * $i}] [expr {4 * $i + 2}]]} { incr n } }
        if {$n} { ch_of $key colours $n }
    }
    binary scan $r0 cu* a
    binary scan $r1 cu* b
    # (layer A without one transparent dot in the window, a text's page: nothing of layer B is seen)
    set cov [expr {!([lindex $a 6] & 0xC0) && [ch_cover $v0 $a]}]
    foreach i {6 7 13 15 17 18 19 20 21 22 23 24 25} { if {[lindex $a $i] != [lindex $b $i] && !($cov && $i >= 21 && $i <= 24)} { ch_of $key R$i 1 } }
    if {[lindex $a 6] & 0xC0} return                   ;# (P1's memory only)
    if {$v0 eq $v1} return
    foreach {l base nt y x} [list A 0 0x7C000 [expr {[lindex $a 17] + 256 * [lindex $a 18]}] [expr {([lindex $a 19] & 7) + 8 * [lindex $a 20]}] \
                                  B 0x40000 0x7E000 [expr {[lindex $a 21] + 256 * [lindex $a 22]}] [expr {([lindex $a 23] & 7) + 8 * [lindex $a 24]}]] {
        if {$cov && $l eq {B}} continue
        set nn 0
        set np 0
        for {set i 0} {$i < 28} {incr i} {
            if {$i == 27 && !($y & 7)} break
            set row [expr {(($y >> 3) + $i) & 63}]
            for {set j 0} {$j < 33} {incr j} {
                if {$j == 32 && !($x & 7)} break
                set c [expr {$nt + $row * 128 + ((($x >> 3) + $j) & 63) * 2}]
                set n0 [string range $v0 $c [expr {$c + 1}]]
                if {$n0 ne [string range $v1 $c [expr {$c + 1}]]} { incr nn }
                binary scan $n0 su n
                set c [expr {$base + (($n & 0x1FFF) >> 5) * 1024 + ($n & 31) * 4}]
                for {set k 0} {$k < 1024} {incr k 128} {
                    if {[string range $v0 [expr {$c + $k}] [expr {$c + $k + 3}]] ne [string range $v1 [expr {$c + $k}] [expr {$c + $k + 3}]]} { incr np; break }
                }
            }
        }
        if {$nn} { ch_of $key names$l $nn }
        if {$np} { ch_of $key cells$l $np }
    }
    if {!([lindex $a 8] & 0x40)} {
        set n 0
        for {set i 0x3FE00} {$i < 0x3FFF4} {incr i 4} {
            set o [string range $v0 $i [expr {$i + 3}]]
            set w [string range $v1 $i [expr {$i + 3}]]
            if {$o eq $w} continue
            binary scan $o cu4 e
            binary scan $w cu4 g
            if {!([lindex $e 3] & 0x10) || !([lindex $g 3] & 0x10)} { incr n }
        }
        if {$n} { ch_of $key sprites $n }
    }
}
proc ch_cover {v a} {
    set y [expr {[lindex $a 17] + 256 * [lindex $a 18]}]
    set x [expr {([lindex $a 19] & 7) + 8 * [lindex $a 20]}]
    for {set i 0} {$i < 27} {incr i} {
        for {set j 0} {$j < 32} {incr j} {
            set c [expr {0x7C000 + ((($y >> 3) + $i) & 63) * 128 + ((($x >> 3) + $j) & 63) * 2}]
            binary scan [string range $v $c [expr {$c + 1}]] su n
            set c [expr {(($n & 0x1FFF) >> 5) * 1024 + ($n & 31) * 4}]
            for {set k 0} {$k < 1024} {incr k 128} {
                binary scan [string range $v [expr {$c + $k}] [expr {$c + $k + 3}]] H8 h
                if {[string first 0 $h] >= 0} { return 0 }
            }
        }
    }
    return 1
}
# (EQ1) while the display is off the whole screen is the backdrop's colour: a row for each time it is not black (bd), with the microseconds of it that the beam drew,
# the frame's true blank left out (bt)
proc ch_seen {t0 t1} {
    if {$::ch_tv < 0} { return [expr {$t1 - $t0}] }
    set n [expr {int(($t1 - $t0) / $::CH_L * 2) + 1}]
    if {$n > 2000} { set n 2000 }
    set s [expr {($t1 - $t0) / $n}]
    set v 0
    for {set i 0} {$i < $n} {incr i} { set k [expr {int(floor(($t0 + ($i + 0.5) * $s - $::ch_tv) / $::CH_L)) % 262}]; if {$k < 15 || $k > 35} { incr v } }
    expr {$v * $s}
}
proc ch_back {} {
    set e [expr {[debug read {Sunrise GFX9000 regs} 15] & 63}]
    set on [expr {[debug read {Sunrise GFX9000 regs} 8] & 0x80}]
    if {$on} { set c 0 } else {
        binary scan [debug read_block {Sunrise GFX9000 palette} [expr {4 * $e}] 3] cu3 q
        set c [expr {([lindex $q 0] & 31) * 65536 + ([lindex $q 1] & 31) * 256 + ([lindex $q 2] & 31)}]
    }
    if {$::ch_bds ne {}} {
        set u [expr {round([ch_seen $::ch_bdt [machine_info time]] * 1000000)}]
        ch_n p "bt $::ch_bds" $u
        lappend ::ch_ev "[format %.5f $::ch_bdt] the backdrop with the display off, seen for $u us: $::ch_bds"
        set ::ch_bds {}
    }
    if {$c} {
        set ::ch_bds "[ch_wh] [ch_at] e$e c[format %06X $c]"
        set ::ch_bdt [machine_info time]
        ch_n p "bd $::ch_bds"
    }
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
    # (EQ1) code of a bank above B800h run by the interrupt: where the sound's bank is at 8000h an MSX Pico+ cartridge shows the SCC there
    if {[reg PC] >= 0xB800 && [reg PC] < 0xC000 && [ch_in]} { ch_n p "hi [ch_wh] [ch_at] R$::ch_sel" }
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
        if {$s == 52} { ch_cmd $v; if {$::ch_rok == 1} { set ::ch_rok 2 } }
    } elseif {$s > 5} {
        # a register of the picture: its place, whether it changed, the beam, the display on
        set o [lindex $::ch_r $s]
        lset ::ch_r $s $v
        # (EQ1) n1: written in the blank behind bytes of P#0, not in the run right after the VI
        ch_n g "R$s [ch_wh] [ch_at] b[ch_beam] [expr {$o != $v ? {ch} : {eq}}] d[expr {[lindex $::ch_r 8] >> 7}] n[expr {$::ch_ph && $::ch_w0b ? 1 : 0}]"
        incr ::ch_nr
        if {$s == 8 && ($o & 0x80) && !($v & 0x80)} { ch_doff }
        # (the display put on: c1 while a command still runs, a window's black fill perhaps)
        if {$s == 8 && !($o & 0x80) && ($v & 0x80)} { ch_n p "dn [ch_wh] [ch_at] c[expr {[debug read ioports 0x65] & 1}]" }
        if {$s == 8 || $s == 15} { ch_back }
        if {($s == 18 || $s == 22) && ($v & 0x3E)} { ch_n p "sy [ch_wh] [ch_at] R$s v$v" }     ;# (a scroll's bits above the 9 that P1 uses)
    } else {
        lset ::ch_r $s $v
        if {$s == 5} {                    ;# (a read address set whole, R#5 last: the bytes after it)
            set ::ch_rok 1
            ch_n p "ra [ch_wh] [ch_at] c[expr {[debug read ioports 0x65] & 1}]"
        }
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
# a read: a1 since its address was set no byte was written to P#0, a0 one was (reads and writes in turn: docs/HW_V9990.md rule 10), a2 a command was
# started (EQ1: the byte that the chip read ahead lies there meanwhile)
proc ch_r0 {} { incr ::ch_r0; ch_n p "r0 [ch_wh] [ch_at] ei[expr {[reg iff] & 1}] a$::ch_rok c[expr {[debug read ioports 0x65] & 1}] b[ch_beam]" }
proc ch_w1 {} {
    set b [ch_pb]
    if {$b == 2 || $b == 6} { incr ::ch_p1b } elseif {$b == 1} { incr ::ch_p1h } else { incr ::ch_p1d }
    ch_n p "w1 [ch_wh] [ch_at] ei[expr {[reg iff] & 1}] b$b"
    if {$b == 6} { ch_back } elseif {$b != 1 && $b != 2} {
        set t [machine_info time]
        if {$t - $::ch_pet > 0.002 && [llength $::ch_ev] < 2000} {
            lappend ::ch_ev "[format %.5f $t] the palette in a drawn line, line [expr {(int(floor(($t - $::ch_tv) / $::CH_L)) + 212) % 262}]: [ch_wh] [ch_at] b$b"
        }
        set ::ch_pet $t
    }
}
proc ch_98 {} { ch_n p "v58 [ch_wh] [ch_at]" }
proc ch_o {d} { ch_n p "$d[format %X [expr {$::wp_last_address & 15}]] [ch_wh] [ch_at] v[expr {$d eq {w} ? $::wp_last_value : 0}] b[ch_beam]" }
# the picture's first line and its end: from the chip's own frame (P#5's VR), asked for at each line's time from the VI's
proc ch_w6 {} {
    set v $::wp_last_value
    ch_n p "w6 [ch_wh] [ch_at] v$v"
    if {$v == 1 || $v == 2} { ch_in; if {[llength $::ch_lv]} { lset ::ch_lv end 2 $v } }
    if {!($v & 1)} { return }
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
    puts $f "rule $::ch_rule v $::ch_v frames $::ch_fr end [format %.3f [machine_info time]] open $::ch_opens cal [join $::ch_cal ,]"
    foreach k [lsort [array names ::ch_c]] { puts $f "C $k : $::ch_c($k)" }
    foreach k [lsort [array names ::ch_g]] { puts $f "G $k : $::ch_g($k)" }
    foreach k [lsort [array names ::ch_p]] { puts $f "P $k : $::ch_p($k)" }
    foreach k $::ch_ev { puts $f "E $k" }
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
    if {[info exists ::rg_label(V9_GATE)]} {
        debug set_bp $::rg_label(ISR_RAM) {} ch_isr
        debug set_bp [expr {$::rg_label(V9_GATE) - 2}] {} ch_ret
        debug set_bp $::rg_label(snd_isr) {} ch_lev
        debug set_watchpoint write_mem $::rg_label(BANK_8000) {} {ch_bk 8}
        debug set_watchpoint write_mem $::rg_label(BANK_A000) {} {ch_bk A}
    }
    foreach t {0.3 13.0} { set w [expr {$t - [machine_info time]}]; after time [expr {$w > 0.01 ? $w : 0.01}] ch_calgo }
    foreach p {0x65 0x67 0x68 0x69 0x6A 0x6B 0x6C 0x6D 0x6E 0x6F} { debug set_watchpoint write_io $p {} {ch_o w} }
    set w [expr {12 - [machine_info time]}]             ;# (12 s: the boot is over)
    after time [expr {$w > 0.01 ? $w : 0.01}] {debug set_watchpoint write_io 0x98 {} ch_98}
    debug set_watchpoint write_mem 0x3906 {} {if {$::wp_last_value == (($::ch_s0 + 1) & 255)} { ch_shown }; set ::ch_s0 $::wp_last_value}
    if {$end ne ""} { after time [expr {$end - 0.05 - [machine_info time]}] ch_dump }
    # (a played course ends by itself, before ::bn_end: what comes after the last mark is written there)
    if {[info procs ::bn_done] ne "" && [string first ch_dump [info body ::bn_done]] < 0} { proc ::bn_done {} "ch_dump\n[info body ::bn_done]" }
    after time 20 ch_again
}
