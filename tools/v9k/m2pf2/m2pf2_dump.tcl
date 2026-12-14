# tools/v9k/m2pf2/m2pf2_dump.tcl (m2pf2, 2026-12-13): page 3's RAM (C000h-FFFFh) at the start of each tick (tk_go,
# tools/v9k/m2c/m2c_pilot.tcl's ::m2c_nt) from tick A to B, on the session's Nth machines, into DIR/<machine>/tNNNNN.bin,
# to find the first byte two builds' logic states differ in (tools/v9k/m2pf2/m2pf2_rdiff.py). No emulated time spent.
#   set ::m2pf2_dm {N ...}; set ::m2pf2_dd DIR; set ::m2pf2_da A; set ::m2pf2_db B; source this file (after m2pf_prof.tcl)
if {![info exists ::m2pf2_dn]} { set ::m2pf2_dn 0 }
proc m2pf2_dconm {cmd code result op} {
    if {[llength $cmd] < 2 || $code != 0} { return }
    incr ::m2pf2_dn
    if {[lsearch -exact $::m2pf2_dm $::m2pf2_dn] < 0} { return }
    set ::m2pf2_dcur [file join $::m2pf2_dd [format m%02d $::m2pf2_dn]]
    file mkdir $::m2pf2_dcur
    debug set_bp $::m2pf_a(tk_go) {} m2pf2_dtk
}
proc m2pf2_dtk {} {
    if {![info exists ::m2c_nt]} return
    set n [expr {$::m2c_nt + 1}]
    if {$n < $::m2pf2_da || $n > $::m2pf2_db} return
    set h [open [file join $::m2pf2_dcur [format t%05d.bin $n]] w]
    fconfigure $h -translation binary
    puts -nonewline $h [debug read_block memory 0xC000 0x4000]
    close $h
}
if {[lsearch -exact [trace info execution machine] {leave m2pf2_dconm}] < 0} { trace add execution machine leave m2pf2_dconm }
