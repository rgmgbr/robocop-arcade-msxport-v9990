# tools/v9k/jy8/pause.tcl (jy8, 2026-12-18): the turbo R's PAUSE key at set moments of round 4 (it would stop the CPU while the V9990 goes on;
# it does nothing here: port A7h bit 1, which lets it, is never set, and the game goes on: the logged V-blanks count on). A part of a
# ::bn_hook of tools/v9k/bn2/bn2.tcl, after tools/v9k/jy4/j4run.tcl.
#   ::j8p_steps {{WHEN LABEL SECONDS} ...}   WHEN: seconds after the round's first tick; then at the next instruction of the main program's
#       label LABEL ("" at once) the key goes down, and up after SECONDS.
# Lines in OUT/bn_log.txt: "pause ...".
if {![info exists ::j8p_steps]} { set ::j8p_steps {} }
proc j8p_down {what len} {
    set ::j8p_0 "picture $::j4_n vbl [peek $::rg_label(vbl_count)]"
    set ::turborpause on
    bn_log "pause $what pc [format %04X [reg pc]] $::j8p_0 page 0 segment [debug read {MSX Memory Mapper I/O} 0]"
    after time $len j8p_up
}
proc j8p_up {} {
    bn_log "pause over pc [format %04X [reg pc]] picture $::j4_n vbl [peek $::rg_label(vbl_count)] was $::j8p_0"
    set ::turborpause off
}
proc j8p_hit {what len} { debug remove_bp $::j8p_bp; j8p_down $what $len }
proc j8p_arm {what len} { set ::j8p_bp [debug set_bp $::rg_label($what) {} [list j8p_hit $what $len]] }
proc j8p_go {} {
    foreach s $::j8p_steps {
        lassign $s when what len
        after time $when [list [expr {$what eq "" ? "j8p_down" : "j8p_arm"}] $what $len]
    }
}
catch {debug remove_bp $::j8p_first}
set ::j8p_first [debug set_bp $::rg_label(tk_go) {[peek $::rg_label(st_round)] == 4} {debug remove_bp $::j8p_first; j8p_go}]
