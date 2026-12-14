# tools/v9k/m2pf2/lane_mb.tcl (m2pf2, 2026-12-13): map 2's courses on several builds in one session, m2pf's PC sampler by
# machine (no emulated time spent). The builds differ only in FAR6 (msx/far6.asm, msx/solids.asm): the renderer's labels
# that m2j3_lab.tcl and m2pf_prof.tcl read are the same in each (::m2pf2_ref's, checked). Before sourcing:
#   ::m2pf2_ref  a build's prefix (its far31, far33 and main labels); ::m2pf2_items {{kind prefix outdir/} ...};
#   ::m2pf2_plan m2pf_plan by machine; ::m2pf2_pdir the samples' folder; ::m2pf2_done the session's done file.
if {[info exists ::m2pf2_mb_on]} return
set ::m2pf2_mb_on 1
set T /Users/rodrigogarcia/msxports-work/v9k/m2pf2/tools/v9k
source $T/m2c/m2c_pilot.tcl
source $T/m2j3/m2j3_lab.tcl
proc m2j3_dump {name} { m2j3_put [format "D %d %s %.4f" [m2j3_n] $name [machine_info time]] }
proc cr2_m2quiets {pre o done} { m2c_kind $pre $o $done QUS quiet $::CR1_S 43 220 }
proc m2k_arm {} {}
set ::m2j3_pre $::m2pf2_ref
file mkdir $::m2pf2_pdir
set ::m2pf_dir $::m2pf2_pdir
set ::m2pf_plan $::m2pf2_plan
set ::m2pf_sw 0
source $T/m2pf/m2pf_prof.tcl
set ::m2pf2_lab [m2pf_labels $::m2pf2_ref]
foreach it $::m2pf2_items {
    file mkdir [lindex $it 2]
    if {[m2pf_labels [lindex $it 1]] ne $::m2pf2_lab} { error "m2pf2: [lindex $it 1]'s renderer labels differ" }
}
m2pf_labels $::m2pf2_ref
m2a_watch_on [file join $::m2pf2_pdir maps.txt] -1
cr2_seq $::m2pf2_items $::m2pf2_done
