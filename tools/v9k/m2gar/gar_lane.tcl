# tools/v9k/m2gar/gar_lane.tcl (m2gar, 2026-12-17): m2shl's lane (tools/v9k/m2shl/shl_lane.tcl: m2dth's courses, their
# dumps and the shutter pieces probed) with the sprite table's RAM copy logged at map 2's shutters: at m2_dshow (every
# closing's first frame: the end and a new life's), m2_open and m2_lopen (FAR34, bank 60), one line in ${::v46_o}gar_sat.txt:
#   G name t top sat_top n sat_n nsat nsat rdy v9_ready  SATBUF's 500 bytes in hex
# Before sourcing: as shl_lane.tcl's (::v46_n, ::v46_o, ::dth_list). The done file: ${::v46_o}dth.done.
set C4 [file dirname [file dirname [file normalize [info script]]]]
source $C4/m2shl/shl_probe.tcl
if {![info exists ::dp_extra]} { set ::dp_extra {} }
foreach {n lab b f} [list m2ro5 m2ro5 60 far34 vop1 vop1 56 far30 m2lo3 m2lo3 60 far34] {
    lappend ::dp_extra $n [format 0x%04X [shl_lab $::v46_n.$f.labels $lab]] $b
}
lappend ::dp_extra {*}[shl_sites $::v46_n]
set ::gar_sites {}
foreach n {m2_dshow m2_open m2_lopen} { lappend ::gar_sites $n [shl_lab $::v46_n.far34.labels $n] }
proc gar_dump {name} {
    set h {}
    for {set a 0x3400} {$a < 0x35F4} {incr a} { append h [format %02X [peek $a]] }
    set f [open ${::v46_o}gar_sat.txt a]
    puts $f "G $name [format %.6f [machine_info time]] top [peek 0x39BF] n [peek 0x39C0] nsat [peek 0x3915] rdy [peek 0x3900] $h"
    close $f
}
set ::dth_probe 1
set h [open $C4/m2dth/dth_lane.tcl]
set t [read $h]
close $h
set k [string last "\ncr2_seq " $t]
info script $C4/m2dth/dth_lane.tcl
eval [string range $t 0 $k]
shl_install
if {[info procs gar_dpon0] eq ""} {
    rename dp_on gar_dpon0
    proc dp_on {} {
        gar_dpon0
        foreach {n a} $::gar_sites { debug set_bp $a "\[peek 0xF241\] == 60" [list gar_dump $n] }
    }
}
cr2_seq $::dth_list ${::v46_o}dth.done
