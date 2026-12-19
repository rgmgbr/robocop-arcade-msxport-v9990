# tools/v9k/nf2/r4same.tcl (nf2, 2026-12-19): round 4 (the junk yard) as the user closed it on test ROM 56, recorded so that a later
# build can be compared with it: the state of every tick and the shown picture at some sixty moments. A ::bn_hook of
# tools/v9k/bn2/bn2.tcl, over the pilot of step jy5 (tools/v9k/jy5/r4crowd.tcl: its ::r4_mode, clear or quiet, and its log).
# Set before it: ::g4_at, the ticks whose picture is taken (the first one shown after the tick's start: at the hook H4_VBL of round 4's
# page 0, in the blank that shows it); ::g4_tail, seconds after the course's end at which a frame is taken (the closing, the text).
#   OUT/r4_log.txt    every tick's lines (tools/v9k/jy2/r4pilot.tcl's and r4crowd.tcl's headers)
#   OUT/pNNNN.*       the picture after tick NNNN, as tools/v9k/bn2/shot.py takes it
#   OUT/eNN.N.*       the frame NN.N seconds after the course's end
#   OUT/r4_pic.txt    "n PICTURES": the pictures shown up to each tick
# tools/v9k/nf2/r4same.py makes the digests and compares them. ::g4_spoil {TICK SCRIPT}: the script run at that tick (a fault put in on purpose).
foreach {v d} {g4_at {} g4_tail {} g4_spoil {}} { if {![info exists ::$v]} { set ::$v $d } }
source [file join [file dirname [file normalize [info script]]] .. jy5 r4crowd.tcl]
set ::g4_want 0
set ::g4_np 0
if {[info exists ::g4_pf]} { catch {close $::g4_pf} }
set ::g4_pf [open [file join $::bn_o r4_pic.txt] w]
proc g4_p9 {} { expr {([debug read ioports 0xFC] & 31) == 9} }         ;# page 0 is round 4's own (segment 9)
proc g4_vbl {} {
    if {!$::r4_on || $::r4_end} return
    incr ::g4_np
    if {$::g4_want} {
        bn_shot [file join $::bn_o [format p%04d $::g4_want]] bn_state
        set ::g4_want 0
    }
}
proc g4_tick {} {
    if {!$::r4_on || $::r4_end} return
    puts $::g4_pf "$::r4_n $::g4_np"
    if {[lsearch -exact $::g4_at $::r4_n] >= 0} { set ::g4_want $::r4_n }
    if {[llength $::g4_spoil] && [lindex $::g4_spoil 0] == $::r4_n} { uplevel #0 [lindex $::g4_spoil 1] }
}
catch {rename r4_fin0 {}}
rename r4_fin r4_fin0
proc r4_fin {} {
    r4_fin0
    foreach t $::g4_tail { after time $t [list bn_shot [file join $::bn_o [format e%04.1f $t]] bn_state] }
    close $::g4_pf
    unset ::g4_pf
}
debug set_bp 0x1921 {[g4_p9]} g4_vbl
debug set_bp $::rg_label(tk_go) {} g4_tick
