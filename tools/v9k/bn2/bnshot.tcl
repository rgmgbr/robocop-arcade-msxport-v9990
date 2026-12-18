# tools/v9k/bn2/bnshot.tcl (bn2, 2026-12-18): one V9990 frame as the screen shows it, for tools/v9k/bn2/shot.py.
# bn_shot PREFIX ?CMD?: from the next picture's first line (P#5's VR falls) to its end, with a condition at every instruction:
#   PREFIX.v9vram, .v9regs, .v9pal, .v9 at its first line (tools/openmsx_game.tcl rg_dump9_now);
#   PREFIX.v9bands: "band LINE <256 numbers>" the palette each line starts with, where it differs from the line before's;
#   PREFIX.v9r13: "LINE value" R#13 the same way; then "bad N": the palette's bytes written while a line of the picture was
#   being drawn (P#5's HR 0, VR 0), "vram N FIRST LAST": the VRAM bytes written in the picture's lines.
# CMD runs at the first line, its result goes into PREFIX.v9state. Requests queue. ::bs_dl N: the VRAM as it is at line N (0;
# for a picture whose names still go in, below the beam, while its first lines are drawn).
set ::bs_dl 0
set ::bs_q {}
set ::bs_st idle
proc bn_shot {prefix {cmd ""}} {
    lappend ::bs_q [list $prefix $cmd]
    if {$::bs_st eq "idle"} { bs_arm }
}
proc bs_arm {} {
    set ::bs_st wait
    set ::bs_vr 0
    set ::bs_hr 0
    set ::bs_dirty 0
    set ::bs_bad 0
    set ::bs_nv 0
    set ::bs_v0 -1
    set ::bs_v1 -1
    set ::bs_line 0
    set ::bs_w1 [debug set_watchpoint write_io 0x61 {} bs_wpal]
    set ::bs_w0 [debug set_watchpoint write_io 0x60 {} bs_wvram]
    set ::bs_cond [debug set_condition 1 bs_step]
}
proc bs_wpal {} {
    set ::bs_dirty 1
    if {$::bs_st eq "frame" && !([debug read ioports 0x65] & 0x60)} { incr ::bs_bad }
}
proc bs_wvram {} {
    if {$::bs_st eq "frame"} {
        incr ::bs_nv
        if {$::bs_v0 < 0} { set ::bs_v0 $::bs_line }
        set ::bs_v1 $::bs_line
    }
}
proc bs_band {} {
    set r [debug read {Sunrise GFX9000 regs} 13]
    if {$r != $::bs_r13} { lappend ::bs_r13s "$::bs_line $r"; set ::bs_r13 $r }
    if {$::bs_dirty} {
        set ::bs_dirty 0
        lappend ::bs_bands "band $::bs_line [rg_bytes {Sunrise GFX9000 palette} 0 256]"
    }
}
proc bs_step {} {
    set s [debug read ioports 0x65]
    set hr [expr {$s & 0x20}]
    set vr [expr {$s & 0x40}]
    if {$::bs_st eq "wait"} {
        if {$::bs_vr && !$vr} {
            lassign [lindex $::bs_q 0] prefix cmd
            if {$::bs_dl == 0} { rg_dump9_now $prefix - - }
            if {$cmd ne ""} {
                set f [open $prefix.v9state w]
                puts $f [uplevel #0 $cmd]
                close $f
            }
            set ::bs_st frame
            set ::bs_line 0
            set ::bs_r13 -1
            set ::bs_r13s {}
            set ::bs_bands {}
            set ::bs_dirty 1
            bs_band
            set ::bs_line -1            ;# (line 0's picture starts with the next fall of HR)
        }
    } else {
        if {$::bs_hr && !$hr && !$vr} {
            incr ::bs_line
            if {$::bs_dl && $::bs_line == $::bs_dl} { rg_dump9_now [lindex $::bs_q 0 0] - - }
            bs_band
        }
        if {$vr} { bs_end }
    }
    set ::bs_vr $vr
    set ::bs_hr $hr
}
proc bs_end {} {
    set prefix [lindex $::bs_q 0 0]
    set f [open $prefix.v9bands w]
    foreach b $::bs_bands { puts $f $b }
    close $f
    set f [open $prefix.v9r13 w]
    foreach b $::bs_r13s { puts $f $b }
    puts $f "bad $::bs_bad"
    puts $f "vram $::bs_nv $::bs_v0 $::bs_v1"
    puts $f "lines $::bs_line"
    close $f
    debug remove_condition $::bs_cond
    debug remove_watchpoint $::bs_w1
    debug remove_watchpoint $::bs_w0
    set ::bs_st idle
    set ::bs_q [lrange $::bs_q 1 end]
    if {[llength $::bs_q]} { bs_arm }
}
