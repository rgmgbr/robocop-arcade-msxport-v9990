# tools/v9k/k4g/k4g_chain.tcl (K4g, 2026-12-02): several crowd-gate runs one after another in one openMSX, each waited
# for with a deadline. source tools/v9k/k4g/k4g_go.tcl first; then  k4g_chain {{OUT SCRIPT} ...} DONEFILE
# SCRIPT starts a run (k4f_run ... with OUT); the next starts when OUT/v9r_res.txt appears, or after 1500 s of wall
# time (OUT/k4g_stalled.txt written); DONEFILE is written when the last has ended.
proc k4g_chain {jobs done} {
    if {![llength $jobs]} { set f [open $done w]; puts $f done; close $f; return }
    lassign [lindex $jobs 0] out script
    uplevel #0 $script
    k4g_cwait $out [lrange $jobs 1 end] $done [clock seconds]
}
proc k4g_cwait {out rest done t0} {
    if {[file exists [file join $out v9r_res.txt]]} { k4g_chain $rest $done; return }
    if {[clock seconds] - $t0 > 1500} {
        set f [open [file join $out k4g_stalled.txt] w]; puts $f stalled; close $f
        k4g_chain $rest $done
        return
    }
    after realtime 3 [list k4g_cwait $out $rest $done $t0]
}
