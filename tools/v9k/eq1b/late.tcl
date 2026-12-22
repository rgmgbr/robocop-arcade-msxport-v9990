# tools/v9k/eq1b/late.tcl (eq1b, 2026-12-21): the shooting range with the main program holding the interrupts now and then, so that the V9990's frame
# interrupt is served late: what no code of the round does, to see what the palette's rule makes of it. Part of a ::bn_hook of tools/v9k/bn2/bn2.tcl,
# after tools/v9k/eq1b/bnline.tcl (its phase). From 3 s after the range's start, every 0.25 s: the interrupts off (IFF) from 2 lines before the display's
# end for each of ::lt_n's lines in turn. OUT/late.txt: "I t lines n" the frame's number in bnline.txt.
if {![info exists ::lt_n]} { set ::lt_n {5 12 18 24 40 60 90} }
set ::lt_i 0
set ::lt_f [open [file join $::bn_o late.txt] w]
fconfigure $::lt_f -buffering line
proc lt_go {} {
    if {$::ln_on != 2} { if {$::ln_on < 2} { after time 0.5 lt_go }; return }
    after time 0.25 lt_go
    set k [ln_at]
    set d [expr {260.0 - $k}]                   ;# (line 260 of the frame counted from the display's end: the picture's line 210)
    if {$d < 2} { set d [expr {$d + 262}] }
    after time [expr {$d * $::LN_L}] lt_off
}
proc lt_off {} {
    if {!([reg iff] & 1) || [reg PC] >= 0xC000} return
    set n [lindex $::lt_n [expr {$::lt_i % [llength $::lt_n]}]]
    incr ::lt_i
    reg iff 0
    puts $::lt_f [format "I %.6f %d %d %04X" [machine_info time] $n [expr {$::ln_n + 1}] [reg PC]]
    after time [expr {$n * $::LN_L}] {reg iff 3}
}
after time 3 lt_go
