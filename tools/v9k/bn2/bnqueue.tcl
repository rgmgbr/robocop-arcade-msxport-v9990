# tools/v9k/bn2/bnqueue.tcl (bn2): runs of bn2.tcl one after another: ::bn_queue, a list of scripts, each setting a run's
# variables; bn_qnext starts the first, and bn2.tcl's bn_done the next ones.
set ::BN_QDIR [file dirname [file normalize [info script]]]
proc bn_qnext {} {
    set q [lindex $::bn_queue 0]
    set ::bn_queue [lrange $::bn_queue 1 end]
    foreach {v d} {bn_f5 {} bn_dumps {} bn_shots {} bn_hook "" bn_seed 41 br_shots {} br_count 1 br_vram 1 br_kb 0 bs_dl 0} { set ::$v $d }
    uplevel #0 $q
    file delete -force $::bn_o
    uplevel #0 [list source [file join $::BN_QDIR bn2.tcl]]
}
