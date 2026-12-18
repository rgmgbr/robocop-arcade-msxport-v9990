# tools/v9k/m2shl/shl_lane.tcl (m2shl, 2026-12-17): m2dth's lane (tools/v9k/m2dth/dth_lane.tcl, its dumps and its switch
# probe) with the shutter frames' pieces probed (tools/v9k/m2shl/shl_probe.tcl). Before sourcing: as dth_lane.tcl's
# (::v46_n, ::v46_o, ::dth_list), plus ::dp_extra if wanted (m2brn's m2ro5, vop1, m2lo3 are added here from the labels).
# The done file: ${::v46_o}dth.done.
set C4 [file dirname [file dirname [file normalize [info script]]]]
source $C4/m2shl/shl_probe.tcl
if {![info exists ::dp_extra]} { set ::dp_extra {} }
foreach {n lab b f} [list m2ro5 m2ro5 60 far34 vop1 vop1 56 far30 m2lo3 m2lo3 60 far34] {
    lappend ::dp_extra $n [format 0x%04X [shl_lab $::v46_n.$f.labels $lab]] $b
}
lappend ::dp_extra {*}[shl_sites $::v46_n]
set ::dth_probe 1
set h [open $C4/m2dth/dth_lane.tcl]
set t [read $h]
close $h
set k [string last "\ncr2_seq " $t]
info script $C4/m2dth/dth_lane.tcl
eval [string range $t 0 $k]
shl_install
cr2_seq $::dth_list ${::v46_o}dth.done
