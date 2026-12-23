# openMSX helpers for the port's checks (source it in a session run through MSX-AI msx_local_cmd).
#
#   rg_fresh MACHINE ROM [SCRIPT]  a freshly powered MACHINE (power-on RAM) with ROM in slot 1 as a
#                             Konami SCC MegaROM; runs unthrottled from there; SCRIPT runs right after
#                             the switch (schedule rg_keys and rg_dump_at there: timers set before it
#                             belong to the old machine)
#   rg_keys {T KEYS ...}      from now, at emulated second T hold KEYS (letters: L R U D left, right,
#                             up, down; A attack = SPACE; J jump = M; digits 1-3 the keys 1-3, a
#                             test build's colour grades; "-" none) until the next entry
#   rg_dump PREFIX            writes PREFIX.vram (128 KiB), PREFIX.regs and PREFIX.pal (numbers, as
#                             robocop2's tools/msxscreen.py takes them), PREFIX.ram (E000h-E9FFh) and
#                             PREFIX.ramd (D000h-D6FFh: ED-209's state, msx/ed209.asm)
#                             (and .ramf F200h-F5FFh: F12c14, map 7's FF_MP7 in BUF; .ramc C100h-C1FFh, F5x: .ramx C500h-C6FFh, maps 2-7's
#                             overlay: msx/equ.inc sd_jt, the solids' redraw job's first tick)
#   rg_dump9 PREFIX [F] [K]   the V9990 (K0): PREFIX.v9vram (512 KiB), .v9regs, .v9pal and .v9 (time, frame F,
#                             tick K); rg_dump adds them on a machine with the GFX9000 (tools/v9990screen.py)
#   rg_dump_at T PREFIX       rg_dump at emulated second T from now
#   rg_labels FILE            reads the ROM's labels (tools/mkrom.py's .labels)
#   rg_sample T N DT FILE     a sampling profile of the PC and banks (tools/msxprof.py)
#   rg_ticks FILE ADDR [T0]   a line a tick from T0: time, VBL count, ED-209's phase, camera
#                             (tools/ticklen.py; ADDR the label tk_go); rg_ticks_end closes the file
#   rg_pics FILE ADDR [T0]    a line a picture (ADDR the label picture; P7: 1-3 ticks a picture) or a
#                             shown picture (vh_applied): time, VBL count (tools/ticklen.py --pics);
#                             rg_pics_end closes the file
#   rg_dump_shown T PREFIX    at emulated second T from now, the next time the VBL hook has set a
#                             tick's display (label vh_applied): rg_dump there, where VRAM, the
#                             registers and RAM agree (tools/checkframe.py compares that picture)
#
# Machines: only the configurations installed here; in MSX-AI's isolated home Gradiente_Expert20
# (MSX2), Sony_HB-F1XDJ_128K_Lite (MSX2+) and Panasonic_FS-A1GT (turbo R) start (the full
# Sony_HB-F1XDJ lacks its Kanji ROM there). Never download or clone others.
# The V9990 edition's machines (K0, 2026-11-30): MACHINE+EXTENSION, e.g. Panasonic_FS-A1GT+gfx9000: the machine,
# the ROM in slot 1 (carta), then openMSX's installed extension; the GFX9000 is I/O only (60h-6Fh) and takes no
# slot (tools/gate/README.md, "The V9990 edition's machines").

# peek and peek16 (openMSX's own scripts) were missing in some MSX-AI sessions (2026-11-11): the
# breakpoints' conditions failed silently and no dump was made. Ours when absent.
# (m2a's review, 2026-12-12) openMSX 22 loads them, with poke and the rest of scripts/_disasm.tcl, at the first call
# of one of them, and `info commands` lists none of them before that. So ours were made in every session, and the
# load at the session's first poke failed ("can't import command peek16: already exists"), and that poke with it:
# the first course of a session lost its first write (KRGF's first energy refill at tick 22, its keys other from line
# 24 on; the TLE course's at tick 26; the game-over course's TIME), and the later courses of the session did not.
# Now openMSX's are loaded first, by a read of address 0, and ours are made only when openMSX has none after it.
catch {peek 0}
if {[info commands ::peek] eq ""} { proc ::peek {a} { debug read memory $a } }
if {[info commands ::peek16] eq ""} {
    proc ::peek16 {a} { expr {[debug read memory $a] | ([debug read memory [expr {$a + 1}]] << 8)} }
}

proc rg_fresh {machine rom {script ""}} {
    set ::pause on
    after realtime 0.1 [list rg_fresh_go $machine $rom $script]
}
# MACHINE+EXT+...: openMSX's machine, its extensions (ext, the first free slot each) and the ROM in slot 1.
# (M1F500b, D1) An extension written @EXT goes into slot 1 and the ROM into slot 2, so that the BIOS starts the
# extension's ROM first: the disk-first set-up, a disk ROM that hooks H.TIMI and looks for RAM in every slot's page 1
# before the game starts (the Sony HB-F500P's case). Upstream's Gradiente_Expert20+DDX_3.0 is Gradiente_Expert20+@DDX_3.0
# here; the turbo R's form: Panasonic_FS-A1GT+gfx9000+moonsound+@DDX_3.0 (tools/gate/v9k.tcl GT_V9D)
proc rg_fresh_go {machine rom script} {
    set exts [lassign [split $machine +] base]
    if {[catch {machine $base} err]} {
        set ::rg_error $err
        return
    }
    set first [lsearch -inline -glob $exts @*]
    if {$first ne ""} {
        exta [string range $first 1 end]
        cartb insert $rom -romtype KonamiSCC
    } else {
        carta insert $rom -romtype KonamiSCC
    }
    foreach e $exts {
        if {[string index $e 0] eq "@"} continue
        if {[catch {ext $e} err]} {
            set ::rg_error "ext $e: $err"
            return
        }
    }
    set ::throttle off
    uplevel #0 $script
    set ::pause off
}

# keyboard matrix: row 8 = right 7, down 6, up 5, left 4, space 0; row 4 = M bit 2; row 0 = keys
# 1-7 bits 1-7; row 1 = keys 8 and 9 bits 0 and 1
proc rg_press {keys} {
    set r8 0
    set r4 0
    set r0 0
    set r1 0
    foreach k [split $keys ""] {
        switch -- $k {
            R { set r8 [expr {$r8 | 0x80}] }
            D { set r8 [expr {$r8 | 0x40}] }
            U { set r8 [expr {$r8 | 0x20}] }
            L { set r8 [expr {$r8 | 0x10}] }
            A { set r8 [expr {$r8 | 0x01}] }
            J { set r4 [expr {$r4 | 0x04}] }
            1 { set r0 [expr {$r0 | 0x02}] }
            2 { set r0 [expr {$r0 | 0x04}] }
            3 { set r0 [expr {$r0 | 0x08}] }
            4 { set r0 [expr {$r0 | 0x10}] }
            5 { set r0 [expr {$r0 | 0x20}] }
            6 { set r0 [expr {$r0 | 0x40}] }
            7 { set r0 [expr {$r0 | 0x80}] }
            8 { set r1 [expr {$r1 | 0x01}] }
            9 { set r1 [expr {$r1 | 0x02}] }
        }
    }
    keymatrixup 8 0xFF
    keymatrixup 4 0x04
    keymatrixup 0 0xFE
    keymatrixup 1 0x03
    if {$r8} { keymatrixdown 8 $r8 }
    if {$r4} { keymatrixdown 4 $r4 }
    if {$r0} { keymatrixdown 0 $r0 }
    if {$r1} { keymatrixdown 1 $r1 }
}
proc rg_keys {timeline} {
    foreach {t keys} $timeline {
        after time $t [list rg_press $keys]
    }
}

proc rg_write {path data} {
    set f [open $path wb]
    fconfigure $f -translation binary
    puts -nonewline $f $data
    close $f
}
proc rg_bytes {debuggable start n} {
    set out {}
    binary scan [debug read_block $debuggable $start $n] cu* out
    return $out
}
proc rg_dump {prefix} {
    rg_write $prefix.vram [debug read_block VRAM 0 0x20000]
    set f [open $prefix.regs w]
    puts $f [rg_bytes {VDP regs} 0 64]
    close $f
    set f [open $prefix.pal w]
    puts $f [rg_bytes {VDP palette} 0 32]
    close $f
    rg_write $prefix.ram [debug read_block memory 0xE000 0xA00]
    rg_write $prefix.ramd [debug read_block memory 0xD000 0x700]
    rg_write $prefix.ramf [debug read_block memory 0xF200 0x400]
    rg_write $prefix.ramc [debug read_block memory 0xC100 0x100]
    rg_write $prefix.ram8 [debug read_block memory 0xC000 0x100]
    rg_write $prefix.ramcd [debug read_block memory 0xC000 0x2000]
    rg_write $prefix.ramx [debug read_block memory 0xC500 0x200]
    if {[rg_v9]} {
        rg_dump9 $prefix [expr {[info exists ::gt_np] ? $::gt_np : "-"}] [expr {[info exists ::gt_nt] ? $::gt_nt : "-"}]
    }
    return $prefix
}

# rg_v9: 1 on a machine with a V9990 (the GFX9000's debuggables)
proc rg_v9 {} { expr {[lsearch -exact [debug list] {Sunrise GFX9000 VRAM}] >= 0} }

# rg_dump9 PREFIX [FRAME] [TICK] (K0): PREFIX.v9vram (the 512 KiB of "Sunrise GFX9000 VRAM" in the chip's own order:
# P1 linear, the bitmap modes interleaved), PREFIX.v9regs (64 numbers, "Sunrise GFX9000 regs"), PREFIX.v9pal (256
# numbers, "Sunrise GFX9000 palette": R, G, B, 0 an entry) and PREFIX.v9 ("time T frame F tick K": the emulated
# second, the picture, the logic tick; "-" when unknown). In a gate run rg_dump gives the gate's counts of pictures
# shown and of logic ticks. tools/v9990screen.py renders it.
proc rg_dump9 {prefix {frame -} {tick -}} {
    if {[rg_v9stub]} { return [rg_dump9b $prefix $frame $tick] }
    rg_dump9_now $prefix $frame $tick
}
proc rg_dump9_now {prefix frame tick} {
    rg_write $prefix.v9vram [debug read_block {Sunrise GFX9000 VRAM} 0 0x80000]
    set f [open $prefix.v9regs w]
    puts $f [rg_bytes {Sunrise GFX9000 regs} 0 64]
    close $f
    set f [open $prefix.v9pal w]
    puts $f [rg_bytes {Sunrise GFX9000 palette} 0 256]
    close $f
    set f [open $prefix.v9 w]
    puts $f "time [format %.6f [machine_info time]] frame $frame tick $tick"
    close $f
    return $prefix
}

# The V9990 edition's frames with the HUD's raster palette swaps (K3d, 2026-11-30: verify the verifier). A dump
# taken at one moment holds the palette of one band only (test 1's sheet showed the play in the HUD's colours), so on
# a game ROM with the edition's interrupt stub (msx/v9k/v9boot.asm v9_vecst, copied to CECEh: push af there, vv1's
# push bc at CED9h, the pop af after the call to v9_irq at CEE6h) rg_dump9 follows one whole V9990 frame instead:
# - at the next VI's exit (CEE6h, the stub's depth back to the VI's: the scroll, the sprite table and the columns
#   written) PREFIX.v9vram, .v9regs and .v9vars (the renderer's counters and rings: 3900h-3AFFh of page 0's RAM, VARS9 and RING_F/RING_B, which
#   the stub maps there);
# - at each V9990 interrupt's entry (CED9h, A = P#6's flags) the palette in force: at the first HI the top band's
#   (lines 0 to its line), at the second the play's, at the next VI the bottom band's;
# - PREFIX.v9bands: "band LINE <256 numbers>" a band (LINE from R#10-R#11 at the HI that ends the band before it),
#   and "timing" in V9990 lines (1,368 master ticks each): the VI's work (entry to exit), each HI's entry after the
#   VI's entry, each swap's length (HI entry to exit). PREFIX.v9pal is the play band's. tools/v9990screen.py renders
#   each band with its own palette.
# The capture is asynchronous (one frame, about 17 ms of emulated time); requests queue.
set ::V9B_LINE [expr {1368.0 / 21477270.0}]
proc rg_v9stub {} {
    # K3d's dispatcher at V9_DISP (CFD2h: push bc, the call at CFDCh, the exit's pop af at CFDFh; A = P#6's flags at
    # its entry), or K3c's stub (CECEh: vv1 at CED9h, the exit at CEE6h)
    if {[peek 0xCFD2] == 0xC5 && [peek 0xCFDC] == 0xCD && [peek 0xCFDF] == 0xF1} {
        set ::v9b_at {0xCFD2 0xCFDF}
        return 1
    }
    if {[peek 0xCECE] == 0xF5 && [peek 0xCED9] == 0xC5 && [peek 0xCEE3] == 0xCD && [peek 0xCEE6] == 0xF1} {
        set ::v9b_at {0xCED9 0xCEE6}
        return 1
    }
    return 0
}
proc rg_dump9b {prefix frame tick} {
    lappend ::v9b_q [list $prefix $frame $tick]
    if {![info exists ::v9b_bp] || $::v9b_bp eq ""} {
        set ::v9b_st wait
        set ::v9b_stk {}
        set ::v9b_bp [list [debug set_bp [lindex $::v9b_at 0] {} v9b_in] [debug set_bp [lindex $::v9b_at 1] {} v9b_out]]
    }
    return $prefix
}
proc v9b_pal {} { rg_bytes {Sunrise GFX9000 palette} 0 256 }
proc v9b_il {} {
    set r [rg_bytes {Sunrise GFX9000 regs} 10 2]
    expr {[lindex $r 0] + 256 * ([lindex $r 1] & 3)}
}
proc v9b_in {} {
    set fl [expr {[reg a] & 3}]
    set t [machine_info time]
    lappend ::v9b_stk [list $fl $t]
    if {$::v9b_st eq "wait"} {
        if {$fl & 1} {
            set ::v9b_st vi
            set ::v9b_vi $t
            set ::v9b_dep [llength $::v9b_stk]
            set ::v9b_hi {}
        }
        return
    }
    if {$fl & 2} {
        lappend ::v9b_hi [list [v9b_il] $t [v9b_pal]]
    }
    if {($fl & 1) && $::v9b_st eq "frame"} {
        set ::v9b_low [v9b_pal]
        set ::v9b_vi2 $t
        v9b_write
    }
}
proc v9b_out {} {
    set e [lindex $::v9b_stk end]
    set ::v9b_stk [lrange $::v9b_stk 0 end-1]
    set t [machine_info time]
    if {[llength $e] == 2 && ([lindex $e 0] & 2) && [llength $::v9b_hi]} {
        set i [expr {[llength $::v9b_hi] - 1}]
        if {[llength [lindex $::v9b_hi $i]] == 3} { lset ::v9b_hi $i [concat [lindex $::v9b_hi $i] $t] }
    }
    if {$::v9b_st eq "vi" && [llength $::v9b_stk] == $::v9b_dep - 1} {
        lassign [lindex $::v9b_q 0] prefix frame tick
        rg_dump9_now $prefix $frame $tick
        set f [open $prefix.v9vars w]
        puts $f [rg_bytes memory 0x3900 512]
        close $f
        set ::v9b_viout $t
        set ::v9b_st frame
    }
}
proc v9b_write {} {
    lassign [lindex $::v9b_q 0] prefix frame tick
    set ::v9b_q [lrange $::v9b_q 1 end]
    set L $::V9B_LINE
    set f [open $prefix.v9bands w]
    set top [expr {[llength $::v9b_hi] ? [lindex $::v9b_hi 0 2] : $::v9b_low}]
    puts $f "band 0 $top"
    set tm [format "timing vi_work %.2f" [expr {($::v9b_viout - $::v9b_vi) / $L}]]
    set n 0
    foreach h $::v9b_hi {
        lassign $h il t pal tout
        incr n
        set next [expr {$n < [llength $::v9b_hi] ? [lindex $::v9b_hi $n 2] : $::v9b_low}]
        puts $f "band $il $next"
        append tm [format " hi%d_line %d hi%d_at %.2f hi%d_swap %.2f" $n $il $n [expr {($t - $::v9b_vi) / $L}] $n \
            [expr {$tout eq "" ? -1 : ($tout - $t) / $L}]]
    }
    append tm [format " frame %.2f" [expr {($::v9b_vi2 - $::v9b_vi) / $L}]]
    puts $f $tm
    close $f
    if {[llength $::v9b_hi] >= 1} {
        set f [open $prefix.v9pal w]
        puts $f [lindex $::v9b_hi 0 2]
        close $f
        if {[llength $::v9b_hi] >= 2} {
            set f [open $prefix.v9pal w]
            puts $f [lindex $::v9b_hi 1 2]
            close $f
        }
    }
    if {[llength $::v9b_q]} {
        set ::v9b_st vi
        set ::v9b_vi $::v9b_vi2
        set ::v9b_dep [llength $::v9b_stk]
        set ::v9b_hi {}
    } else {
        foreach b $::v9b_bp { catch {debug remove_bp $b} }
        set ::v9b_bp ""
        set ::v9b_st wait
    }
}

# rg_v9_random SEED: the V9990's VRAM and palette as random as a real chip's at power-on (openMSX starts its VRAM
# as 00h and FFh by 512-byte halves): a picture shows only what the program wrote. rg_ram_random calls it.
proc rg_v9_random {seed} {
    expr {srand($seed * 7 + 3)}
    set l {}
    for {set i 0} {$i < 65536} {incr i} { lappend l [expr {int(rand() * 256)}] }
    set block [binary format c* $l]
    for {set k 0} {$k < 8} {incr k} {
        set r [expr {$k * 4099}]
        debug write_block {Sunrise GFX9000 VRAM} [expr {$k * 65536}] "[string range $block $r end][string range $block 0 [expr {$r - 1}]]"
    }
    for {set a 0} {$a < 256} {incr a} {
        debug write {Sunrise GFX9000 palette} $a [expr {int(rand() * 256) & [lindex {0x9F 0x1F 0x1F 0} [expr {$a & 3}]]}]
    }
}
proc rg_dump_at {t prefix} {
    after time $t [list rg_dump $prefix]
}

proc rg_labels {path} {
    set f [open $path r]
    foreach line [split [read $f] "\n"] {
        if {[regexp {^(\w+):\s+equ\s+\$([0-9a-fA-F]+)} $line -> name hex]} {
            set ::rg_label($name) [expr {"0x$hex"}]
        }
    }
    close $f
}
# rg_picdump_on / rg_picdump_want (F12a6): judge a picture, not a tick. The game builds a picture every 1-3 logic ticks
# (msx/frame.asm tk_go, P7: "the picture shows the last"), so a dump at tk_go after a tick that made no picture shows
# an older tick's set beside newer RAM (F12a5: 198 of 270 such dumps on map 7 differ), and even at the first tick of a
# picture x_cad_set has already cleared the burst's ORed flash (DR_FLASH, msx/budget.asm en_prep): F12a6's d0219 and
# d0222, a killed thrower's flash shown and not modelled. At vh_applied the set is shown and RAM is the picture's.
# A driver calls rg_picdump_on once at its boot and rg_picdump_want PREFIX at a tick it wants judged; the dump is made
# at the next vh_applied (the picture holding that tick, or the burst's later tick that last asked: PREFIX names the
# tick whose state the picture shows when the driver asks at every tick).
proc rg_picdump_on {} {
    set ::rg_pic_pre ""
    set ::rg_pic_n 0
    set ::rg_pic_bp [debug set_bp $::rg_label(vh_applied) {[peek 0x4010] == 82} rg_picdump_hit]
}
proc rg_picdump_want {prefix} { set ::rg_pic_pre $prefix }
proc rg_picdump_hit {} {
    if {$::rg_pic_pre eq ""} return
    rg_dump $::rg_pic_pre
    set ::rg_pic_pre ""
    incr ::rg_pic_n
}

proc rg_dump_shown {t prefix} {
    after time $t [list rg_arm $prefix]
}
proc rg_arm {prefix} {
    # our ROM in page 1 ("ROM_KON5" at 4010h): the address fires in any slot. One breakpoint per
    # dump: two armed less than a tick apart are both pending at once.
    set ::rg_bps($prefix) [debug set_bp $::rg_label(vh_applied) {[peek 0x4010] == 82} [list rg_shown $prefix]]
}
proc rg_shown {prefix} {
    debug remove_bp $::rg_bps($prefix)
    unset ::rg_bps($prefix)
    rg_dump $prefix
}

# rg_sample T N DT FILE: a sampling profile (robocop2's rc2_sample): from emulated second T, N
# samples of the PC every DT seconds of emulated time (between two instructions) into FILE, a line
# each: the PC in hex, the banks the main program has at A000h and 8000h (sh_a F241h, sh_8 F240h,
# msx/ram.inc); tools/msxprof.py gives them to the routines, the far banks' too
proc rg_sample {t n dt file} { after time $t [list rg_sample_go $n $dt $file] }
proc rg_sample_go {n dt file} {
    set ::rg_smp {}
    set ::rg_smp_n $n
    set ::rg_smp_f $file
    rg_sample_tick $dt
}
proc rg_sample_tick {dt} {
    lappend ::rg_smp "[format %04x [reg pc]] [debug read memory 0xF241] [debug read memory 0xF240]"
    incr ::rg_smp_n -1
    if {$::rg_smp_n > 0} {
        after time $dt [list rg_sample_tick $dt]
    } else {
        rg_write $::rg_smp_f [join $::rg_smp "\n"]
    }
}

# rg_too_fast: counts the VRAM accesses the VDP loses because the CPU made them too fast (robocop2's
# rc2_count_too_fast; openMSX's too_fast_vram_access set to real): ::rg_tf the count, ::rg_tf_pc
# the first PCs. Call it after rg_fresh's machine switch.
proc rg_too_fast {} {
    set ::rg_tf 0
    set ::rg_tf_pc {}
    catch {set too_fast_vram_access real}
    set {::VDP.too_fast_vram_access_callback} rg_tf_cb
}
proc rg_tf_cb {args} {
    incr ::rg_tf
    if {[llength $::rg_tf_pc] < 16} { lappend ::rg_tf_pc [format %04x [reg pc]] }
}

# rg_ram_random SEED: the machine's main RAM filled with random bytes (call it in rg_fresh's script,
# before the BIOS has run far): a real MSX powers on with anything in its RAM, openMSX with a fixed
# pattern, and the BIOS leaves C000h-F37Fh as it was. test43 read state there before setting it (the
# Hotbit's STAGE CLEAR, a stray VDP job on the C-BIOS MSX2+); every check runs with this since test44.
proc rg_ram_random {seed} {
    expr {srand($seed)}
    set l {}
    for {set i 0} {$i < 65536} {incr i} { lappend l [expr {int(rand() * 256)}] }
    set block [binary format c* $l]
    set size [debug size {Main RAM}]
    for {set a 0} {$a < $size} {incr a 65536} { debug write_block {Main RAM} $a $block }
    if {[rg_v9]} { rg_v9_random $seed }
}

# rg_vdp_audit: watches the VDP's ports for the main program's accesses that the interrupt routine
# (which writes port 99h pairs, R#15 and the palette) could split: a port 99h pair begun with the
# interrupts on or with them on between its two bytes (pair,FIRST_PC/SECOND_PC), a status read with
# them on (read,PC), a status read between a pair's two bytes (halfread,PC), a palette write with them
# on (pal,PC). ::rg_va(KIND,PC) counts them, ::rg_va_n the pairs seen. Call it in rg_fresh's script;
# the BIOS's own show up at power-on (PCs below 4000h). 2026-11-10: none in test45's code.
proc rg_vdp_audit {} {
    array unset ::rg_va
    set ::rg_va_latch 0
    set ::rg_va_f1 0
    set ::rg_va_pc1 0
    set ::rg_va_n 0
    debug set_watchpoint write_io 0x99 {} rg_va_w99
    debug set_watchpoint read_io 0x99 {} rg_va_r99
    debug set_watchpoint write_io 0x9A {} rg_va_w9a
}
proc rg_va_w99 {} {
    set f [expr {[reg iff] & 1}]
    if {$::rg_va_latch == 0} {
        set ::rg_va_latch 1
        set ::rg_va_f1 $f
        set ::rg_va_pc1 [reg pc]
    } else {
        set ::rg_va_latch 0
        incr ::rg_va_n
        if {$::rg_va_f1 || $f} { incr ::rg_va(pair,[format %04x/%04x $::rg_va_pc1 [reg pc]]) }
    }
}
proc rg_va_r99 {} {
    if {$::rg_va_latch} { incr ::rg_va(halfread,[format %04x [reg pc]]) }
    set ::rg_va_latch 0
    if {[reg iff] & 1} { incr ::rg_va(read,[format %04x [reg pc]]) }
}
proc rg_va_w9a {} {
    if {[reg iff] & 1} { incr ::rg_va(pal,[format %04x [reg pc]]) }
}

# rg_ticks FILE ADDR [T0]: a line a tick into FILE (tools/ticklen.py): at each pass of the tick's start
# ADDR (the label tk_go, the logic of every tick; while the fixed code is mapped: 4010h holds "R"), from
# emulated second T0: the time, the VBL count (vbl_count E013h), ED-209's phase (ED_PH D663h) and the
# camera (cam_x E001h). The file stays open: rg_ticks_end closes it (one file at a time: the Mac's
# file table). Until P7 (2026-11-12) the checks gave the label tick, which also counted the V9938's
# held passes (cam_ready38: no logic) as ticks.
proc rg_ticks {file addr {t0 0}} {
    if {[info exists ::rg_tk_f]} { catch {close $::rg_tk_f} }
    set ::rg_tk_f [open $file w]
    set ::rg_tk_bp [debug set_bp $addr "\[debug read memory 0x4010\] == 82 && \[machine_info time\] >= $t0" rg_ticks_hit]
}
proc rg_ticks_hit {} {
    puts $::rg_tk_f "[format %.5f [machine_info time]] [debug read memory 0xE013] [debug read memory 0xD663] [expr {[debug read memory 0xE001] | ([debug read memory 0xE002] << 8)}]"
}
proc rg_ticks_end {} {
    catch {debug remove_bp $::rg_tk_bp}
    catch {close $::rg_tk_f}
    unset -nocomplain ::rg_tk_f ::rg_tk_bp
}

# rg_pics FILE ADDR [T0]: a line a picture into FILE (tools/ticklen.py --pics): at each pass of ADDR (the
# label picture: the burst's picture, P7; or vh_applied: the VBL shows one) from emulated second T0, the
# time and the VBL count. One file open, as rg_ticks's: rg_pics_end closes it.
proc rg_pics {file addr {t0 0}} {
    if {[info exists ::rg_pc_f]} { catch {close $::rg_pc_f} }
    set ::rg_pc_f [open $file w]
    set ::rg_pc_bp [debug set_bp $addr "\[debug read memory 0x4010\] == 82 && \[machine_info time\] >= $t0" rg_pics_hit]
}
proc rg_pics_hit {} {
    puts $::rg_pc_f "[format %.5f [machine_info time]] [debug read memory 0xE013]"
}
proc rg_pics_end {} {
    catch {debug remove_bp $::rg_pc_bp}
    catch {close $::rg_pc_f}
    unset -nocomplain ::rg_pc_f ::rg_pc_bp
}
