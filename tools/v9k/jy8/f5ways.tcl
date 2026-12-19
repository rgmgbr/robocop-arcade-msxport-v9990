# tools/v9k/jy8/f5ways.tcl (jy8, 2026-12-18): the cheat build's F5 (the map ends at once) at set moments, and any other change of screen, every
# V9990 frame of it, for tools/v9k/jy8/j8seq.py. A part of a ::bn_hook of tools/v9k/bn2/bn2.tcl, after tools/v9k/jy4/burst.tcl (and, where
# the pilot walks, after tools/v9k/jy5/r4crowd.tcl).
#   ::j8w_steps {{COND NAME N ?HOLD? ?DO?} ...}   one after another: when COND holds (an expression asked 60 times a second: $rd the round, $map,
#       $flow, $since the seconds since the round's number changed, $x $y RoboCop's place, $cam the camera's x, $ev(E) the seconds since the event
#       E of OUT/bn_log.txt's "win ... E" lines, none yet: -1), N frames go into OUT/NAME.jyb (0: none, another burst may run); after the 4th DO
#       is run: F5 pressed for HOLD seconds (0.3), or the script DO in its place.
#   ::j8w_die {K ?HOLD?}   beside tools/v9k/jy8/deaths.tcl: F5 goes down before the K-th tick after the first death's first one (K 14: the tick that
#       begins the new life, so that its first picture has both the window's hold and the end asked)
# Lines in OUT/bn_log.txt: "way NAME ...".
set ::j8w_i 0
set ::j8w_n0 -1
if {![info exists ::j8w_die]} { set ::j8w_die {} }
if {![info exists ::j8w_steps]} { set ::j8w_steps {} }
set ::j8w_rd -1
set ::j8w_t 0
array unset ::j8w_ev
proc j8w_w {l} { expr {[peek $::rg_label($l)] + 256 * [peek [expr {$::rg_label($l) + 1}]]} }
proc j8w_key {hold} {
    keymatrixdown 7 0x02
    bn_log "way F5 down"
    after time $hold {keymatrixup 7 0x02; bn_log "way F5 up"}
}
proc j8w_tick {} {
    set s [lindex $::j8w_steps $::j8w_i]
    if {$s eq ""} return
    after time [expr {1.0 / 60}] j8w_tick
    if {$::jb_on && [lindex $s 2]} return
    set rd [peek $::rg_label(st_round)]
    set now [machine_info time]
    if {$rd != $::j8w_rd} { set ::j8w_rd $rd; set ::j8w_t $now }
    set since [expr {$now - $::j8w_t}]
    set map [peek $::rg_label(st_map)]
    set flow [peek $::rg_label(flow)]
    set x [j8w_w rx]
    set y [j8w_w ry]
    set cam [j8w_w cam_x]
    array set ev {dying -1 sound30 -1 close -1 black -1 first -1 open -1 end -1}
    foreach {k t} [array get ::j8w_ev] { set ev($k) [expr {$now - $t}] }
    lassign $s cond name n hold do
    if {![expr $cond]} return
    incr ::j8w_i
    if {$hold eq ""} { set hold 0.3 }
    if {$do eq ""} { set do [list j8w_key $hold] }
    bn_log "way $name round $rd map $map flow $flow x $x y $y cam $cam since $since"
    if {$n} { jb_now $name $n; after time 0.075 $do } else { uplevel #0 $do }
}
if {[info procs j8_log] ne ""} {                        ;# (tools/v9k/jy8/deaths.tcl's events)
    catch {rename j8w_log0 {}}
    rename j8_log j8w_log0
    proc j8_log {what} {
        set ::j8w_ev($what) [machine_info time]
        if {$what eq "dying" && $::j8w_n0 < 0} { set ::j8w_n0 $::r4_n }
        j8w_log0 $what
    }
    catch {rename j8w_tick0 {}}
    rename r4_tick j8w_tick0
    proc r4_tick {} {
        j8w_tick0
        if {[llength $::j8w_die] && $::j8w_n0 >= 0 && $::r4_n == $::j8w_n0 + [lindex $::j8w_die 0]} {
            set h [lindex $::j8w_die 1]
            set ::j8w_die {}
            bn_log "way F5 in tick $::r4_n"
            j8w_key [expr {$h eq "" ? 0.3 : $h}]
        }
    }
}
after time 1 j8w_tick
