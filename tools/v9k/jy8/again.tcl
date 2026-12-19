# tools/v9k/jy8/again.tcl (jy8, 2026-12-18): one game after another in one run. A part of a ::bn_hook of tools/v9k/bn2/bn2.tcl, after
# tools/v9k/jy8/fresh.tcl (which says when a round begins and writes the whole memory then).
#   ::j8a_steps {{WHEN WHAT ?KEYS?} ...}  in their order; WHEN: seconds after the first tick of the round that has begun last;
#       WHAT  over     his last life lost at once (lives 1, energy 0); then KEYS pressed for 0.3 s every two seconds (A: START; 4A: D4's round 4,
#                      the 4 held) until a round begins
#             reset    the machine's reset button; then the same
#             reset@L  the same at the next instruction of the main program's label L
#             end      the run's end
# Lines in OUT/bn_log.txt: "again ...".
set ::j8a_i 0
set ::j8a_keys ""
set ::j8a_wait 0
proc j8a_again {down} {
    if {!$::j8a_wait} { rg_press -; return }
    set held [string map {A ""} $::j8a_keys]
    rg_press [expr {$down ? $::j8a_keys : $held eq "" ? "-" : $held}]
    after time [expr {$down ? 0.3 : 1.7}] [list j8a_again [expr {!$down}]]
}
proc j8a_do {} {
    lassign [lindex $::j8a_steps $::j8a_i] when what keys
    incr ::j8a_i
    bn_log "again $what map [peek $::rg_label(st_map)] round [peek $::rg_label(st_round)] flow [peek $::rg_label(flow)]"
    if {$what eq "end"} { bn_done; return }
    set ::j8a_keys $keys
    set ::j8a_wait 1
    if {$what eq "over"} {
        set ::r4_keep 0                                 ;# (the pilot of tools/v9k/jy2 fills his energy at every tick: not now)
        poke $::rg_label(lives) 1
        poke $::rg_label(r_energy) 0
    } elseif {$what eq "reset"} { reset } else {
        set ::j8a_bp [debug set_bp $::rg_label([string range $what 6 end]) {} {debug remove_bp $::j8a_bp; bn_log "again reset now"; after time 0 reset}]
    }
    after time 3 {j8a_again 1}
}
proc j8a_first {} {
    if {$::j8a_wait} { set ::j8a_wait 0; rg_press - }
    set s [lindex $::j8a_steps $::j8a_i]
    if {$s eq ""} return
    after time [lindex $s 0] j8a_do
}
catch {rename j8a_dump0 {}}
rename j8f_dump j8a_dump0                               ;# (fresh.tcl's, at a round's first tick)
proc j8f_dump {} { j8a_dump0; j8a_first }
