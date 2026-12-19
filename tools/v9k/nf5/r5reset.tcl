# tools/v9k/nf5/r5reset.tcl (nf5, 2026-12-19): the reset button in the middle of a tick of round 5, at a moment when page 0 is the rules' page
# (the mapper's segment 15: msx/v9k/v9rul5.inc). Part of a ::bn_hook, after r5p5.tcl: ::rr_at the tick, ::rr_k how many of the page's
# instructions go by first. The pilot lets go then; ::rr_keys are the keys after it, ::rr_shots the pictures, both in seconds from the reset.
# OUT/bn_log.txt: "reset pressed tick n PC .. page 0 segment ..", then its "sec" lines (map, round, flow, energy): they and the pictures tell
# whether the front comes and a new game plays round 1.
foreach {v d} {rr_at 100 rr_k 0 rr_keys {0 - 30.0 A 30.3 - 46.0 A 46.3 -} rr_shots {2 6 12 20 28 40 52 60 70 80 90 100}} { if {![info exists ::$v]} { set ::$v $d } }
set ::rr_c ""
set ::rr_i 0
foreach {n i} [debug condition list] { debug condition remove $n }     ;# (bn2.tcl clears the breakpoints of the run before, not these)
proc rr_seg {} { expr {[debug read ioports 0xFC] & 15} }    ;# (the FS-A1ST has 16 segments: the bits above read as ones)
proc rr_in {} { expr {([debug read ioports 0xA8] & 3) == 3 && [rr_seg] == 15 && [reg PC] < 0x4000 && [incr ::rr_i] > $::rr_k} }
proc rr_w {args} { if {$::r5_n == $::rr_at && $::rr_c eq ""} { set ::rr_c [debug set_condition {[rr_in]} rr_hit] } }
proc rr_hit {} {
    debug remove_condition $::rr_c
    bn_log [format "reset pressed tick %d PC %04X page 0 segment %d" $::r5_n [reg PC] [rr_seg]]
    foreach p {r5_go r5_sfx r5_spawn} { proc $p {} {} }
    after time 0.000002 rr_go
}
proc rr_go {} {
    reset
    rg_press -
    rg_keys $::rr_keys
    foreach t $::rr_shots { after time $t [list bn_shot [file join $::bn_o [format r%06.2f $t]] bn_state] }
}
trace add variable ::r5_n write rr_w
