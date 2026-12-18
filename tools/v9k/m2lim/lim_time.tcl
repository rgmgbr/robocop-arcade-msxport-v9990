# tools/v9k/m2lim/lim_time.tcl (m2lim, 2026-12-18): the bullet rule's own emulated time each map 2 tick, sourced after
# tools/v9k/m2lim/lim_probe.tcl in a lane (W/m2lim_runs/lane_f6t.tcl): from ml_t0's entry to ml_tick's pop iy after its
# call (msx/far8.asm ml_tick, m2fin's msx/far12.asm ml_tick: push ix, push iy, call ml_t0), with its room tests (ml_rm's
# entries; m2fin: those let past its first look, the gate's entry not drawn yet, counted too), as
# "R tick microseconds tests" lines in lim_probe.txt. Breakpoints cost no emulated time; the time includes the
# interrupts taken meanwhile. tools/v9k/m2lim/lim_time.py sums them.
if {[info procs lim_arm_a] eq ""} { rename lim_arm lim_arm_a }
proc lim_arm {} { lim_arm_a; lim_tarm }
proc lim_tarm {} {
    if {[info exists ::m2c_on] && $::m2c_on && [info exists ::m2c_cfg]} { set pre [lindex $::m2c_cfg 0] } else { set pre $::lim_pre }
    set f far8                  ;# (m2fin: the rule in FAR12, msx/far12.asm, when the build has it there)
    if {[lim_lab $pre.far12.labels ml_t0] >= 0} { set f far12 }
    set b8 [lim_lab $pre.$f.labels [string toupper $f]_BANK]
    set c8 "\[info exists ::m2a_cur(5)\] && \$::m2a_cur(5) == $b8"
    set ::lim_nrm 0
    debug set_bp [lim_lab $pre.$f.labels ml_t0] $c8 lim_tin
    debug set_bp [expr {[lim_lab $pre.$f.labels ml_tick] + 7}] $c8 lim_tout
    debug set_bp [lim_lab $pre.$f.labels ml_rm] $c8 lim_trm
}
proc lim_tin {} { set ::lim_tt [machine_info time]; set ::lim_nrm 0 }
proc lim_trm {} { incr ::lim_nrm }
proc lim_tout {} {
    if {![info exists ::lim_tt]} return
    lim_put [format "R %d %.2f %d" [lim_m] [expr {([machine_info time] - $::lim_tt) * 1e6}] $::lim_nrm]
    unset ::lim_tt
}
