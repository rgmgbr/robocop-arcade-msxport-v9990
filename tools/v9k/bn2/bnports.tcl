# tools/v9k/bn2/bnports.tcl (bn2, 2026-12-18): every access to the V9990's ports (60h-6Fh) over a whole run, for the rules of
# docs/V9990_PLAN.md: only ever P1, the scrolls under 256, no P#2, no VRAM read, the register runs whole with the interrupts
# off, no command register written while a command runs. Sourced by tools/v9k/bn2/bn2.tcl's ::bn_hook; the run in three
# phases: 0 up to the bonus round's way in (fb_go or fb_d4), 1 to its end (fb_end), 2 after it.
# OUT/bn_ports.txt, at the run's end: "reg PHASE R VALUES" every value written to the registers 6-13, 15, 17-28 (hex, with their
# counts), "port PHASE PORT DIR COUNT", "scroll PHASE SCAY SCAX SCBY SCBX" the highest each, "ei PHASE COUNT PCS" register
# writes or selects with the interrupts on, "ce PHASE COUNT PCS" command registers written while CE is 1, "cmd PHASE OPS".
set ::bp_ph 0
set ::bp_sel 0
set ::bp_wii 0
array unset ::bp_r
array unset ::bp_p
array unset ::bp_x
array unset ::bp_s
array unset ::bp_v
proc bp_inc {a k} { if {[info exists ::${a}($k)]} { incr ::${a}($k) } else { set ::${a}($k) 1 } }
proc bp_iff {} { expr {[debug read {CPU regs} 27] & 1} }
proc bp_w {} {
    set a [expr {$::wp_last_address & 255}]
    set v $::wp_last_value
    set p $::bp_ph
    bp_inc bp_p "$p,[format %02X $a],w"
    if {$a == 0x64} {
        set ::bp_sel [expr {$v & 63}]
        set ::bp_wii [expr {$v & 128}]
        if {[bp_iff]} { bp_inc bp_x "ei,$p,[format %04X [reg PC]]" }
        return
    }
    if {$a != 0x63} return
    set r $::bp_sel
    if {!$::bp_wii} { set ::bp_sel [expr {($r + 1) & 63}] }
    if {[bp_iff]} { bp_inc bp_x "ei,$p,[format %04X [reg PC]]" }
    if {($r >= 6 && $r <= 13) || $r == 15 || ($r >= 17 && $r <= 28)} { bp_inc bp_r "$p,$r,[format %02X $v]" }
    if {$r >= 17 && $r <= 24} {
        set ::bp_v($r) $v
        foreach {n lo hi} {y 17 18 x 19 20 Y 21 22 X 23 24} {
            if {$r != $lo && $r != $hi} continue
            set l [expr {[info exists ::bp_v($lo)] ? $::bp_v($lo) : 0}]
            set h [expr {[info exists ::bp_v($hi)] ? $::bp_v($hi) : 0}]
            if {$n eq "y" || $n eq "Y"} { set s [expr {$l + 256 * ($h & 31)}] } else { set s [expr {($l & 7) + 8 * $h}] }
            if {$r == $hi && (![info exists ::bp_s($p,$n)] || $s > $::bp_s($p,$n))} { set ::bp_s($p,$n) $s }
        }
    }
    if {$r >= 32 && $r <= 52} {
        if {$r == 52} {                             ;# (its own write has started the command by now: CE says nothing)
            bp_inc bp_x "cmd,$p,[format %02X $v]"
        } elseif {[debug read ioports 0x65] & 1} { bp_inc bp_x "ce,$p,[format %04X [reg PC]]" }
    }
}
proc bp_rd {} { bp_inc bp_p "$::bp_ph,[format %02X [expr {$::wp_last_address & 255}]],r" }
proc bp_end {} {
    set f [open [file join $::bn_o bn_ports.txt] w]
    foreach {t a} {port bp_p reg bp_r scroll bp_s} {
        foreach k [lsort -dictionary [array names ::$a]] { puts $f "$t [string map {, { }} $k] [set ::${a}($k)]" }
    }
    foreach k [lsort [array names ::bp_x]] { puts $f "[string map {, { }} $k] $::bp_x($k)" }
    puts $f "phase $::bp_ph"
    close $f
}
debug set_watchpoint write_io {0x60 0x6F} {} bp_w
debug set_watchpoint read_io {0x60 0x64} {} bp_rd
bn_bp 34 fb_go {set ::bp_ph 1}
bn_bp 34 fb_d4 {set ::bp_ph 1}
bn_bp 34 fb_end {set ::bp_ph 2}
after time [expr {$::bn_end - 0.02}] bp_end
