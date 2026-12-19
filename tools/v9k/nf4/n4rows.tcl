# tools/v9k/nf4/n4rows.tcl (nf4, 2026-12-19): every V9990 frame in a row while something holds on round 5, for tools/v9k/nf4/n4chk.py (the
# frames' pixels) and tools/v9k/nf4/n4rows.py (their order). Part of a ::bn_hook of tools/v9k/bn2/bn2.tcl, after tools/v9k/nf2/r5pilot.tcl,
# tools/v9k/jy4/burst.tcl and tools/v9k/jy4/j4run.tcl (::j4_every 0).
#   ::n4_when COND   an expression on s() (r5pilot.tcl's state: x y st cx cy ...), asked at every tick: from the first tick it holds in to
#                    ::n4_tail2 frames (default 12) after the last one; default: his feet on no floor (a flight, a jump, a fall)
#   ::n4_frames N    at most so many frames in all (default 900)
# The frames go into OUT/j4.jyb like j4run.tcl's own.
if {![info exists ::n4_when]} { set ::n4_when {[lsearch -exact {992 880 752 624 496 480} $s(y)] < 0} }
if {![info exists ::n4_frames]} { set ::n4_frames 900 }
if {![info exists ::n4_tail2]} { set ::n4_tail2 12 }
set ::n4_in 0
set ::n4_left $::n4_frames
set ::n4_was 0
proc n4_min {a b} { expr {$a < $b ? $a : $b} }        ;# (openMSX's Tcl has no min())
proc n4_row_tick {} {
    if {$::r5_end || [r5_b st_map] != 3 || [r5_b st_round] != 5} return
    upvar #0 ::r5_st s
    set on [expr $::n4_when]
    if {$::n4_in && !$::jb_on} { incr ::n4_left [expr {-$::jb_i}]; set ::n4_in 0 }
    if {$on && !$::n4_in && !$::jb_on && $::n4_left > 0} {
        set ::n4_in 1
        bn_log "rows from tick $::r5_n x $s(x) y $s(y) cam $s(cx) $s(cy)"
        j4_row [n4_min 600 $::n4_left]
    } elseif {!$on && $::n4_was && $::n4_in && $::jb_on} {
        set ::jb_n [n4_min $::jb_n [expr {$::jb_i + $::n4_tail2}]]
        bn_log "rows end at tick $::r5_n x $s(x) y $s(y) cam $s(cx) $s(cy)"
    }
    set ::n4_was $on
}
catch {rename n4r_tick0 {}}
rename r5_tick n4r_tick0
proc r5_tick {} { n4r_tick0; n4_row_tick }
