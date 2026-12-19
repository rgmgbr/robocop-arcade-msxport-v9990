# tools/v9k/nf6/c5end.tcl (nf6, 2026-12-19): every V9990 frame in a row of the fight's changes and of the round's end, and the time of every sound
# command and screen change there. Part of a ::bn_hook of tools/v9k/bn2/bn2.tcl, after tools/v9k/nf6/c5lab.tcl, tools/v9k/jy4/burst.tcl and
# tools/v9k/jy4/j4run.tcl (::j4_every 0, or its frames stop while a burst runs). tools/v9k/nf6/c5rows.py reads the frames.
#   ::c5_bursts {NAME COND N ...}   one after the other: N frames into OUT/NAME.jyb from the first time that COND holds, asked 120 times a second
#                                   once the one before has ended. In COND: $ph the boss's phase, $pt its ticks, $on the cab (1 alive, 2 dying, 3
#                                   gone), $age, $dt its ticks alive and dying, $flow, $st his state
# Adds to OUT/r5_log.txt: "Z TIME VBL what ...": sfx CODE (every request), mus VALUE (the tunes'), flow, disp (the V9990's display on or off),
# keys N (the notes that sound then: the OPL4's FM and wave keys, the PSG's volumes), burst NAME; from the cab's death on "still" when the
# last of those notes ends and "sound" when one begins after that
if {![info exists ::c5_bursts]} { set ::c5_bursts {} }
set ::c5e_on 1
set ::c5e_was {}
set ::c5e_t0 [machine_info time]
proc c5e_put {what} { r5_put [format "Z %.5f %d %s" [machine_info time] [r5_b vbl_count] $what] }
proc c5e_keys {} {
    set n {}
    if {[lsearch -exact [debug list] {Sunrise MoonSound FM regs}] >= 0} {
        set k 0
        foreach b {0 256} { for {set i 0} {$i < 9} {incr i} { if {[debug read {Sunrise MoonSound FM regs} [expr {$b + 0xB0 + $i}]] & 0x20} { incr k } } }
        set w 0
        for {set i 0} {$i < 24} {incr i} { if {[debug read {Sunrise MoonSound wave regs} [expr {0x68 + $i}]] & 0x80} { incr w } }
        lappend n fm $k wave $w
    }
    set v {}
    foreach i {8 9 10} { lappend v [expr {[debug read {PSG regs} $i] & 31}] }
    lappend n psg [join $v /]
    return $n
}
proc c5e_poll {} {
    if {!$::c5e_on || [catch {set flow [r5_b flow]}]} return
    if {[r5_b st_map] == 3 || $::c5_bursts ne {} || $flow} {
        set ph [r5_b ED_PH]; set pt [r5_wl ED_PH 3]; set st [r5_b r_state]
        set on [peek $::r5_vn]; set age [r5_w [expr {$::r5_vn + 11}]]; set dt [r5_w [expr {$::r5_vn + 17}]]
        if {[llength $::c5_bursts] && !$::jb_on && [r5_b st_round] == 5} {
            lassign $::c5_bursts name cond n
            if $cond { c5e_put "burst $name $n"; jb_now $name $n; set ::c5_bursts [lrange $::c5_bursts 3 end] }
        }
        if {$on >= 2 || $flow} {
            set q [expr {[c5e_total] > 0}]
            if {$q != $::c5e_snd} { set ::c5e_snd $q; c5e_put "[expr {$q ? {sound} : {still}}] [c5e_keys]" }
        }
        if {$ph >= 2} {
            set now [list flow $flow disp [expr {[debug read {Sunrise GFX9000 regs} 8] >> 7}]]
            if {$now ne $::c5e_was} { set ::c5e_was $now; c5e_put "$now keys [c5e_keys]" }
        }
    }
    after time 0.00833 c5e_poll
}
set ::c5e_snd 1
proc c5e_total {} {                             ;# the notes and the volumes that sound now (0: silence)
    set n 0
    foreach {k v} [c5e_keys] { foreach x [split $v /] { incr n $x } }
    return $n
}
proc c5e_sfx {} { if {[r5_b ED_PH] >= 2 || [r5_b flow]} { c5e_put "sfx [format %02X [reg a]]" } }
debug set_bp $::rg_label(sfx) {} c5e_sfx
debug set_watchpoint write_mem $::rg_label(mus_q) {} { if {[r5_b ED_PH] >= 2 || [r5_b flow]} { c5e_put "mus [format %02X $::wp_last_value] keys [c5e_keys]" } }
after time 0.1 c5e_poll
