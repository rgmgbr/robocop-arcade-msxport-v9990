# tools/v9k/bn2/bnrun.tcl (bn2, 2026-12-18): a MAME run of the bonus round (tools/v9k/bn1/bn1.lua) played again in the ROM,
# a step an arcade frame: its stick and its random byte put in at msx/far9.asm bs_go, every step's state logged, every
# picture's work timed; tools/v9k/bn2/bnrun.py writes the run's lists and compares the logs with the run's records.
# Sourced by tools/v9k/bn2/bn2.tcl's ::bn_hook, with ::br_in (bnrun.py gen's file: ::br_j, ::br_r, ::br_full, ::br_en, ::br_up) and,
# optionally, ::br_shots (the steps whose picture is captured: bnshot.tcl, OUT/pNNNNN.*), ::br_count (1: every write to the
# V9990's data ports checked against its beam, and the sprite tables kept). Without ::br_in: the logs only (any play).
# OUT/br_steps.bin: a record a step, as bs_go finds it (the step before's end): its number, the number since the shooting's
# set-up (0 before), BN (16 slots, the variables; 376 bytes), the score, 1UP's counter and the words of b9_shn.
# OUT/br_pics.txt: a line a V9990 frame: "v STEP RDY T" at b9_vi, "r T" its rows written, "e T" the picture on the screen,
# "p T" and "q T" the next picture's making, its start and its end;
# OUT/br_sat.bin: a record a picture: its step, its entries, 500 bytes. OUT/br_snd.txt: "STEP CODE" a sound effect asked.
# ::br_kb 1: the stick through the keyboard instead (the cursor keys and SPACE pressed a step ahead, read by msx/input.asm);
# ::bn_keys' last change must come before the shooting (a change there lets every key go).
# ::br_vram 1: OUT/br_vram.bin, what the V9990 holds behind every picture (bnrun.py model): a record a picture: its step, R#13
# and a 0, the patterns' CRC-32 (0-3FDFFh and 40000h-7BFFFh), the sprite table (512), layer A's names (27 x 128) and the
# palette (256) after the blank's work, then at lines 130, 165 and 205 R#13 and the palette; OUT/br_nb.bin: layer B's names.
if {![info exists ::br_shots]} { set ::br_shots {} }
if {![info exists ::br_count]} { set ::br_count 0 }
if {![info exists ::br_vram]} { set ::br_vram 0 }
if {![info exists ::br_kb]} { set ::br_kb 0 }
set ::br_vn -1
set ::br_n 0
set ::br_m 0
set ::br_pj 0
set ::br_fh 0
set ::br_bad 0
set ::br_vbad 0
set ::br_np 0
set ::br_on 0
foreach {v f b} {br_fs br_steps.bin 1 br_fp br_pics.txt 0 br_ft br_sat.bin 1 br_fe br_snd.txt 0 br_fv br_vram.bin 1} {
    if {[info exists ::$v]} { catch {close [set ::$v]} }
    set ::$v [open [file join $::bn_o $f] w]
    if {$b} { fconfigure [set ::$v] -translation binary -buffering full -buffersize 65536 }
}
if {[info exists ::br_in] && $::br_in ne ""} { source $::br_in } else { set ::br_j {}; set ::br_r {}; set ::br_full 0; set ::br_en 0; set ::br_up 0 }
proc br_ram {label} {
    expr {$::bl9($label) - $::bl9(b9r_rom) + $::bl9(B9R_AT)}
}
proc br_go {} {
    incr ::br_n
    set ::br_on 1
    set st [peek $::bl9(bn_st)]
    if {$st > 0} { incr ::br_m }
    puts -nonewline $::br_fs [binary format ss $::br_n $::br_m]
    puts -nonewline $::br_fs [debug read_block memory $::bl9(BN) 376]
    puts -nonewline $::br_fs [debug read_block memory $::rg_label(score) 4]
    puts -nonewline $::br_fs [debug read_block memory $::bl9(b9_stp) 1]
    puts -nonewline $::br_fs [debug read_block memory $::bl9(b9_shn) 2]
    puts -nonewline $::br_fs [binary format c 0]
    if {![llength $::br_j]} return
    if {$::br_n == 1} { poke $::bl9(b9_stp) $::br_up }      ;# (1UP's blink: the run's phase)
    set j 0
    if {$::br_m > 0 && $::br_m <= [llength $::br_j]} {
        set j [lindex $::br_j [expr {$::br_m - 1}]]
        set r [lindex $::br_r [expr {$::br_m - 1}]]
        if {$r >= 0} { poke $::bl9(bn_rnd) [expr {$r & 255}] }
    }
    if {$::br_kb} {                     ;# (the next step's keys: row 8, SPACE 0, left 4, up 5, down 6, right 7)
        set k 0
        if {$::br_n >= 184 && $::br_m < [llength $::br_j]} { set k [lindex $::br_j $::br_m] }
        keymatrixup 8 0xF1
        set k [expr {($k >> 4 & 1) | ($k & 4) << 2 | ($k & 1) << 5 | ($k & 2) << 5 | ($k & 8) << 4}]
        if {$k} { keymatrixdown 8 $k }
        return
    }
    poke $::rg_label(joy) $j
    set new [expr {$j & ~$::br_pj & 255}]
    if {$j & $::br_pj & 16} {                               ;# (msx/input.asm read_input's rule, the arcade's $18A2:
        if {[incr ::br_fh] >= 48} { set ::br_fh 0; set new [expr {$new | 16}] } ;# an attack held 48 frames is a new press)
    } else { set ::br_fh 0 }
    poke $::rg_label(joy_new) $new
    set ::br_pj $j
    if {$::br_en > 0 && $::br_n == 203} {   ;# (the lua's write at b0 + 300, with no redraw, as there)
        poke $::bl9(bn_en) $::br_en
        poke [expr {$::bl9(B9_SH) + 7}] $::br_en
    }
    if {$::br_full && $st == 2 && [peek $::bl9(bn_sub)] <= 1 && [bn_w bn_pc] == 0} {
        poke $::bl9(bn_nh) [peek $::bl9(bn_np)]
        poke [expr {$::bl9(bn_nh) + 1}] [peek [expr {$::bl9(bn_np) + 1}]]
    }
}
proc br_vi {} {
    set rdy [peek $::bl9(b9_rdy)]
    puts $::br_fp [format "v %d %d %.7f" $::br_n $rdy [machine_info time]]
    if {$rdy} {
        incr ::br_np
        set ::br_vn $::br_n
        set ::br_vt [machine_info time]
        if {[lsearch -exact $::br_shots $::br_n] >= 0} { bn_shot [file join $::bn_o [format p%05d $::br_n]] bn_state }
        if {$::br_count} {
            set s [expr {[peek $::bl9(b9_spt)] * 256}]
            puts -nonewline $::br_ft [binary format ss $::br_n [peek $::bl9(b9_nsat)]]
            puts -nonewline $::br_ft [debug read_block memory $s 500]
        }
    }
}
proc br_end9 {} {
    puts $::br_fp [format "e %.7f" [machine_info time]]
    if {!$::br_vram || $::br_vn < 0} return
    set v [debug read_block {Sunrise GFX9000 VRAM} 0 0x80000]
    puts -nonewline $::br_fv [binary format ccccI [expr {$::br_vn & 255}] [expr {$::br_vn >> 8}] \
        [debug read {Sunrise GFX9000 regs} 13] 0 [zlib crc32 "[string range $v 0 0x3FDFF][string range $v 0x40000 0x7BFFF]"]]
    puts -nonewline $::br_fv [string range $v 0x3FE00 0x3FFFF]
    puts -nonewline $::br_fv [string range $v 0x7C000 0x7CD7F]
    puts -nonewline $::br_fv [debug read_block {Sunrise GFX9000 palette} 0 256]
    if {$::br_vn == 200} { rg_write [file join $::bn_o br_nb.bin] [string range $v 0x7E000 0x7ED7F] }
    set ::br_vn -1
    foreach l {130 165 205} {
        after time [expr {$::br_vt + (50 + $l + 0.5) * 1368 / 21477270.0 - [machine_info time]}] br_band
    }
}
proc br_band {} {
    puts -nonewline $::br_fv [binary format c [debug read {Sunrise GFX9000 regs} 13]]
    puts -nonewline $::br_fv [debug read_block {Sunrise GFX9000 palette} 0 256]
}
proc br_end {} {
    puts $::br_fp "bad $::br_bad vbad $::br_vbad steps $::br_n pictures $::br_np"
    foreach v {br_fs br_fp br_ft br_fe br_fv} { close [set ::$v] }
}
bn_bp 9 bs_go br_go
bn_bp 9 bn_over {set ::br_on 0}
bn_bp 9 bn_next {set ::br_on 0}
bn_bp 9 bn_pic {puts $::br_fp [format "p %.7f" [machine_info time]]}
bn_bp 9 bnp9 {puts $::br_fp [format "q %.7f" [machine_info time]]}
debug set_bp [br_ram b9_vi] {} br_vi
debug set_bp [br_ram b9v5] {} {puts $::br_fp [format "r %.7f" [machine_info time]]}
debug set_bp [br_ram b9v7] {} br_end9
debug set_bp $::rg_label(sfx) {} {puts $::br_fe "$::br_n [format %02X [reg A]]"}
if {$::br_count} {
    debug set_watchpoint write_io 0x61 {$::br_on && ([debug read ioports 0x65] & 0x60) == 0} {incr ::br_bad}
    debug set_watchpoint write_io 0x60 {$::br_on && ([debug read ioports 0x65] & 0x40) == 0} {incr ::br_vbad}
}
after time [expr {$::bn_end - 0.01}] br_end
