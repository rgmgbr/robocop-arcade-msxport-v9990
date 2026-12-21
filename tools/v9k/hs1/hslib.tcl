# tools/v9k/hs1/hslib.tcl (hs1, 2026-12-20): what the sound's runs share (hstune.tcl, hspass.tcl): the build's labels, the OPL4 alone
# with its FM on the left and its wave part on the right, the output's text files.
source [file join [file dirname [file normalize [info script]]] .. .. openmsx_game.tcl]
proc hs_labels {file arr} {
    upvar #0 $arr a
    array unset a
    set f [open $file r]
    foreach line [split [read $f] "\n"] {
        if {[regexp {^(\w+):\s+equ\s+\$([0-9a-fA-F]+)} $line -> name hex]} { set a($name) [expr {"0x$hex"}] }
    }
    close $f
}
proc hs_out {name line} {
    set f [open [file join $::hs_o $name] a]
    puts $f $line
    close $f
}
# the OPL4 alone (::hs_all 1: every other sound too, in the middle): the FM left, the wave part right
proc hs_pan {} {
    if {![info exists ::hs_all]} { set ::hs_all 0 }
    set l {}
    foreach d [machine_info sounddevice] {
        lappend l $d
        if {[string match -nocase {*moonsound*fm*} $d]} {
            set ::${d}_balance -100; set ::${d}_volume 75
        } elseif {[string match -nocase {*moonsound*} $d]} {
            set ::${d}_balance 100; set ::${d}_volume 75
        } elseif {!$::hs_all} { set ::${d}_volume 0 }
    }
    set ::mute off
    set ::master_volume 75
    hs_out devices.txt $l
}
proc hs_done {name} {
    set ::pause on
    set f [open [file join $::hs_o $name] w]
    close $f
    if {[info exists ::hs_queue] && [llength $::hs_queue]} { after realtime 1 hs_qnext }
}
proc hs_qnext {} {
    set q [lindex $::hs_queue 0]
    set ::hs_queue [lrange $::hs_queue 1 end]
    uplevel #0 $q
}
proc hs_go {n o machine script} {
    foreach {b i} [debug breakpoint list] { debug breakpoint remove $b }
    foreach {b i} [debug watchpoint list] { debug watchpoint remove $b }
    set ::hs_o $o
    file mkdir $o
    foreach f [glob -nocomplain -directory $o *.txt *.done] { file delete $f }
    rg_labels $n.labels
    hs_labels $n.snd.labels ::sn_label
    rg_fresh $machine $n.rom $script
}
