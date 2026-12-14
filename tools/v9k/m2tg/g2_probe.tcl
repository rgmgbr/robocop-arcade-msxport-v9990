# tools/v9k/m2tg/g2_probe.tcl (m2tg, 2026-12-14): map 2's gate (msx/v9k/v9gate.asm g2_go) seen from inside, for a
# tools/v9k/m2pf3/lane_m2.tcl session (sourced right after it, before its first course starts: it wraps m2c_arm). At each of the pass's
# contribution points (g2k1-g2k8: after the head's reserve, the last picture's counts, its characters out, the live
# characters' rooms now, the van, the ones about to come) it snapshots GWORK (the pass's differences); at g2k8 a pass whose sum reaches 17 less the queue's margin
# (::g2p_mw the street's, ::g2p_mo the others') on a line is written to ${::g2p_out}: "R tick rec type top n | name lines:count ..." with each contributor's own lines.
# ::g2p_max caps the refusals written (default 60), ::g2p_every keeps the ticks that are its multiples (default 1), ::g2p_lab is the build's .far24.labels.
proc g2p_lab {f n} {
    set h [open $f]; set t [read $h]; close $h
    if {[regexp -line "^$n:\\s+equ \\\$(\[0-9a-fA-F\]+)" $t -> a]} { return [scan $a %x] }
    error "g2_probe: $n not in $f"
}
if {![info exists ::g2p_max]} { set ::g2p_max 60 }
set ::g2p_n 0
set ::g2p_names {head pic sat - - liv van ahead}
if {![info exists ::g2p_mw]} { set ::g2p_mw 6 }
if {![info exists ::g2p_mo]} { set ::g2p_mo 3 }
if {![info exists ::g2p_every]} { set ::g2p_every 1 }
proc g2p_snap {k} {
    if {!$::m2c_go || $::g2p_n >= $::g2p_max || $::m2c_nt % $::g2p_every} return
    binary scan [debug read_block memory 0x2F80 128] c* ::g2p_s($k)
    if {$k == 8} { g2p_end }
}
proc g2p_end {} {
    set n [peek $::g2p_gn]
    set top [peek $::g2p_gtop]
    set prev [lrepeat 128 0]
    set tot [lrepeat 128 0]
    set parts {}
    for {set k 1} {$k <= 8} {incr k} {
        set cur $::g2p_s($k)
        set s 0; set runs {}; set lo -1; set lv 0
        for {set i 0} {$i < $n} {incr i} {
            incr s [expr {[lindex $cur $i] - [lindex $prev $i]}]
            lset tot $i [expr {[lindex $tot $i] + $s}]
            if {$s != $lv} {
                if {$lv != 0} { lappend runs "[expr {$top + $lo}]-[expr {$top + $i - 1}]:$lv" }
                set lo $i; set lv $s
            }
        }
        if {$lv != 0} { lappend runs "[expr {$top + $lo}]-[expr {$top + $n - 1}]:$lv" }
        lappend parts "[lindex $::g2p_names [expr {$k - 1}]] [join $runs ,]"
        set prev $cur
    }
    set most 0; set at -1
    for {set i 0} {$i < $n} {incr i} { if {[lindex $tot $i] > $most} { set most [lindex $tot $i]; set at [expr {$top + $i}] } }
    set q [peek $::g2p_rec]
    if {$most >= 17 - ($q == 0 ? $::g2p_mw : $::g2p_mo)} {
        incr ::g2p_n
        set h [open $::g2p_out a]
        puts $h [format "R %d q %d type %02X top %d n %d most %d at %d ry %d camyw %d | %s" $::m2c_nt [peek $::g2p_rec] \
            [peek $::g2p_ty] $top $n $most $at [m2c_w $::rg_label(ry)] [m2c_w $::g2p_cam] [join $parts " | "]]
        close $h
    }
}
if {[info procs g2p_arm0] eq ""} { rename m2c_arm g2p_arm0 }
proc m2c_arm {} {
    g2p_arm0
    set f $::g2p_lab
    set ::g2p_gn [g2p_lab $f g_n]
    set ::g2p_gtop [g2p_lab $f g_top]
    set ::g2p_ty [g2p_lab $f g_ty]
    set ::g2p_rec [g2p_lab $f g_q]
    set ::g2p_cam [g2p_lab $f camyw]
    for {set k 1} {$k <= 8} {incr k} {
        debug set_bp [g2p_lab $f g2k$k] {[peek 0xF241] == 50} "g2p_snap $k"
    }
}
