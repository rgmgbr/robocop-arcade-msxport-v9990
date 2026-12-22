# tools/v9k/eq1b/bnline.tcl (eq1b, 2026-12-21): the shooting range's palette on the V9990's lines: every byte of P#1 with the line the chip is at,
# the line at which the frame's and the lines' interrupts are served, the main stack's deepest point. Part of a ::bn_hook of
# tools/v9k/bn2/bn2.tcl; read by tools/v9k/eq1b/bnline.py. openMSX says nothing of a write in the drawn border: only the line shows it.
# The V9990's frame runs free: 262 lines of 1,368 clocks (21.477 MHz), line 0 of a frame here = the display's end (VR's rise: the display
# line 212). ::ln_t0, that phase, is taken over 0.1 s at the round's start, at every instruction (the earliest VR rise).
# OUT/bnline.txt, from the range's start (b9_ras set) to its end, the D lines from the round's intro text to its end:
#   "V n first last bytes vi hi" a frame of the V9990: its number, the lines (with a fraction) of its blank's first and last palette byte and
#       their count, the lines at which b9_vi began and the line interrupt's routine for the blank (b9_hir with b9_hn 0; -1: a build without it)
#   "L line hr bytes" the palette's bytes amid the picture (the display on), by display line and P#5's HR (1: the line's blank)
#   "D t line what" the display on and off (R#8), and the main program's first write after an off of a register of the picture, of the VRAM (P#0),
#       of a colour, and its first command
#   "S sp low" the stack's place at the range's start and the lowest byte of it that was written
set ::ln_fh [open [file join $::bn_o bnline.txt] w]
set ::LN_L [expr {1368.0 / 21477270.0}]
set ::LN_F [expr {262 * $::LN_L}]
set ::ln_t0 -1
set ::ln_n -1
set ::ln_b 0
set ::ln_a -1
set ::ln_z -1
set ::ln_vi -1
set ::ln_hi -1
set ::ln_vr 1
set ::ln_on 0
set ::ln_off 0
set ::ln_sel 0
array unset ::ln_h
proc ln_ram {label} { expr {$::bl9($label) - $::bl9(b9r_rom) + $::bl9(B9R_AT)} }
proc ln_at {} { set d [expr {[machine_info time] - $::ln_t0}]; expr {($d - $::LN_F * floor($d / $::LN_F)) / $::LN_L} }
proc ln_vrs {} {
    set vr [expr {[debug read ioports 0x65] & 0x40}]
    if {$vr && !$::ln_vr} {
        set t [machine_info time]
        if {$::ln_t0 < 0} { set ::ln_t0 $t } else {
            set d [expr {$t - $::ln_t0}]
            set e [expr {$d - $::LN_F * round($d / $::LN_F)}]
            if {$e < 0} { set ::ln_t0 [expr {$::ln_t0 + $e}] }
        }
    }
    set ::ln_vr $vr
}
# the round's start: the phase; the range's: everything
proc ln_cal {} {
    if {$::ln_t0 >= 0} return
    set ::ln_c [debug set_condition 1 ln_vrs]
    after time 0.1 { debug remove_condition $::ln_c; set ::ln_off 0; set ::ln_d 1 }
}
set ::ln_d 0
proc ln_go {} {
    if {$::ln_on} return
    set ::ln_on 2
    set ::ln_sp [reg SP]
    # (the stack's room: PCM_ISR's copy and the tables lie below CE52h)
    for {set a 0xCE52} {$a < $::ln_sp - 8} {incr a} { poke $a 0x5A }
}
proc ln_frame {} {
    if {$::ln_n >= 0 && $::ln_on == 2} { puts $::ln_fh [format "V %d %.2f %.2f %d %.2f %.2f" $::ln_n $::ln_a $::ln_z $::ln_b $::ln_vi $::ln_hi] }
    incr ::ln_n
    set ::ln_a -1; set ::ln_z -1; set ::ln_b 0; set ::ln_hi -1
    set ::ln_vi [expr {$::ln_on == 2 ? [ln_at] : -1}]
}
proc ln_w {} {
    if {$::ln_off == 1 && [reg PC] < 0xC000} { ln_first colour }
    if {$::ln_on != 2} return
    set l [ln_at]
    if {$l < 50} {
        if {!$::ln_b} { set ::ln_a $l }
        set ::ln_z $l
        incr ::ln_b
    } elseif {[debug read {Sunrise GFX9000 regs} 8] & 0x80} {
        set k "[expr {int($l) - 50}] [expr {[debug read ioports 0x65] >> 5 & 1}]"
        if {[info exists ::ln_h($k)]} { incr ::ln_h($k) } else { set ::ln_h($k) 1 }
    }
}
proc ln_line {} { set k [ln_at]; expr {$k < 50 ? $k + 212 : $k - 50} }
proc ln_first {what} { set ::ln_off 2; puts $::ln_fh [format "D %.6f line %.1f the first change after it: %s, by %04X" [machine_info time] [ln_line] $what [reg PC]] }
proc ln_s {} { set ::ln_sel $::wp_last_value }
proc ln_r {} {
    set s [expr {$::ln_sel & 63}]
    if {$::ln_d && $::ln_on < 3} {
        if {$s == 8} {
            set v $::wp_last_value
            if {$v & 0x80 || !$::ln_off} { puts $::ln_fh [format "D %.6f line %.1f %s, by %04X" [machine_info time] [ln_line] [expr {$v & 0x80 ? "on" : "off"}] [reg PC]] }
            if {$v & 0x80} { set ::ln_off 0 } elseif {!$::ln_off} { set ::ln_off 1 }
        } elseif {$::ln_off == 1 && [reg PC] < 0xC000 && $s > 5 && $s != 9 && $s != 8 && ($s < 29 || $s == 52)} { ln_first [expr {$s == 52 ? "a command" : "register R#$s"}] }
    }
    if {!($::ln_sel & 128)} { set ::ln_sel [expr {($s + 1) & 63}] }
}
proc ln_end {} {
    if {$::ln_on == 3} return
    set ::ln_on 3
    set a 0xCE52
    while {$a < $::ln_sp && [peek $a] == 0x5A} { incr a }
    puts $::ln_fh [format "S %04X %04X" $::ln_sp $a]
    foreach k [lsort -integer -index 0 [array names ::ln_h]] { puts $::ln_fh "L $k $::ln_h($k)" }
    close $::ln_fh
}
bn_bp 9 b9_ion ln_cal
bn_bp 9 b9_ptr {if {[peek $::bl9(b9_ras)] == 0} ln_go}
debug set_watchpoint write_io 0x60 {$::ln_off == 1 && [reg PC] < 0xC000} {ln_first "the VRAM"}
debug set_bp [ln_ram b9_vi] {} ln_frame
if {[info exists ::bl9(b9_hir)]} {
    debug set_bp [ln_ram b9_hir] {[peek $::bl9(b9_hn)] == 0} { if {$::ln_hi < 0 && $::ln_on == 2} { set ::ln_hi [ln_at] } }
}
debug set_watchpoint write_io 0x61 {} ln_w
debug set_watchpoint write_io 0x64 {} ln_s
debug set_watchpoint write_io 0x63 {} ln_r
# (the rating's text typed: the range's end is logged)
bn_bp 9 bn_next ln_end
after time [expr {$::bn_end - 0.05 - [machine_info time]}] {if {$::ln_on && $::ln_on < 3} ln_end}
