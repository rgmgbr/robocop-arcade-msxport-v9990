# tools/v9k/eq2/r5look.tcl (eq2r, 2026-12-21): round 5 played in many ways on a finished ROM (a D4 build: it starts at round 5 by the 5 key), one run after
# another in a headless openMSX, with what a player's eyes need of each. Before sourcing:
#   ::lk_rom PREFIX     the build's (PRE.rom with its labels beside it);  ::lk_out FOLDER;  ::lk_only {NAME ...}  the courses below
#   ::lk_tab FOLDER     the tables of MAME's keys: c_RUN.tcl (tools/v9k/nf6/c5tab.py) and s_RUN.tcl (tools/v9k/nf5/r5sync.py)
#   ::lk_eyes FILE      step eq2v's tools/v9k/eq2/eyes.tcl ("" none): every frame of the V9990 into OUT/NAME/ey.bin, for tools/v9k/eq2/r5film.py
#   ::lk_no {NAME ...}  the courses that keep no frames
# Each run leaves j4.bin (every picture's state: tools/v9k/jy4/j4run.tcl), r5_log.txt (the pilot's: tools/v9k/nf2/r5pilot.tcl), jysnd.txt (every sound asked and
# played), bn_log.txt; OUT/LOOK.done when all are over. Then tools/v9k/eq2/r5vs.py (the runs by MAME's keys beside the arcade, tick by tick), r5film.py (every
# frame beside what the rules' state asks for), tools/v9k/nf7/n7seen.py (what blinks or vanishes).
# The courses:
#   by MAME's keys with its whole crowd (no gate, his energy filled): n5n n5q n5kl n5kr n5ku n5x n5y n5z (to the crane's end), n5u n5p n5s n5s3 n5c n5c3 n5w n5b3
#   as it is played (the gate on): clear, clearst (no OPL4), quiet, flights, clamps, idle (no key till TIME has taken a life),
#   nNN (a hand that errs, NN its dice: the bases clear, quiet, flights, clamps in turn), dNAME (his deaths: a mode of nf2's, nf4's, nf6's, nf7's or nf8's lists)
foreach {v d} {lk_eyes "" lk_no {} lk_only {n5n}} { if {![info exists ::$v]} { set ::$v $d } }
set ::LK [file normalize [file join [file dirname [file normalize [info script]]] ..]]
if {![info exists ::lk_tab]} { set ::lk_tab $::env(HOME)/msxports-work/v9k/eq2r_runs/tab }
file mkdir $::lk_out
file delete [file join $::lk_out LOOK.done]
set ::LK_M [dict create \
    GTM {Panasonic_FS-A1GT+gfx9000+moonsound {0 - 10.00 A 10.30 - 26.0747 5A 26.3747 5 46.0747 -} 45 26.0} \
    STM {Panasonic_FS-A1ST+gfx9000+moonsound {0 - 10.00 A 10.30 - 26.0747 5A 26.3747 5 46.0747 -} 45 26.0} \
    ST  {Panasonic_FS-A1ST+gfx9000 {0 - 10.00 5A 10.30 5 29.0 -} 29 9.9} \
    GT  {Panasonic_FS-A1GT+gfx9000 {0 - 10.00 5A 10.30 5 29.0 -} 29 9.9}]
set ::LK_VARS {r5_mode r5_fill r5_after r5_dt r5_lives r5_pics r5_then r5_objs r5_tab r5_t0 r5_xf r5_base r5_odds r5_dice r5_off r5_force r5_until r5_energy r5_weapon r5_nogate r5_time0
    j4_every j4_max j4_rows n4_do n4_src n4_tail c5_rec_on c5_off c5_rec c5_x c5_jx c5_legs c5_pre c5_dbg c5_keep c5_hp c5_nodrum c5_alive c5_weak c5_every c5_nogate c5_bursts c5_f5 c5_f5t c5_f5h
    c5_die n4_when n4_frames n4_tail2 e8_snd e8_wav e8_then e8_every e8_do e8_arm jb_in}
proc lk_run {name mach mode secs pilot extra {more {}}} {
    lassign [dict get $::LK_M $mach] m keys t0 from
    set eyes [expr {$::lk_eyes ne "" && $name ni $::lk_no}]
    set h "source $::LK/$pilot; source $::LK/jy4/burst.tcl; source $::LK/jy4/j4run.tcl\n"
    foreach f $more { append h "source $::LK/$f\n" }
    append h "source $::LK/nf8/e8run.tcl\n"
    if {$eyes} { append h "set ::ey_from $from; set ::ey_chip 1; source $::lk_eyes; ey_on \$::bn_o\n" }
    return "set ::bn_machine $m; set ::bn_seed 41; set ::bn_n {$::lk_rom}; set ::bn_o {$::lk_out/$name}; set ::bn_end [expr {$t0 + $secs}]; set ::bn_keys {$keys}
foreach v {$::LK_VARS} { unset -nocomplain ::\$v }
set ::r5_mode $mode; set ::c5_rec_on 1; set ::j4_every 0; set ::j4_map {3 5}; set ::e8_snd 1; set ::r5_objs 1; set ::r5_fill 1
$extra
set ::bn_hook {$h}"
}
proc lk_course {name} {
    set A {nf4/n4deaths.tcl}
    switch -regexp -matchvar m $name {
        {^(n5n|n5q|n5kl|n5kr|n5ku|n5x|n5y|n5z)$} {
            set x "set ::r5_tab $::lk_tab/c_$name.tcl; set ::c5_nogate 1; set ::r5_after 3; set ::c5_nodrum 0"
            if {$name eq "n5x"} { append x "; set ::c5_hp {437 1}" }
            if {$name eq "n5y"} { append x "; set ::c5_alive 1" }
            if {$name eq "n5z"} { append x "; set ::c5_alive 2" }
            if {$name eq "n5n"} { return [lk_run $name ST sync 260 nf6/c5lab.tcl "$x; set ::r5_after 45"] }
            return [lk_run $name GTM sync 220 nf6/c5lab.tcl $x]
        }
        {^n5(u|p|s|s3|c|c3|w|b3)$} {
            return [lk_run $name GTM sync 160 nf5/r5p5.tcl "set ::r5_tab $::lk_tab/s_$name.tcl; set ::r5_nogate 1; set ::r5_force 1; set ::r5_after 1"]
        }
        {^clear$} { return [lk_run $name GTM clear 300 nf2/r5pilot.tcl "set ::r5_after 40"] }
        {^clearst$} { return [lk_run $name ST clear 300 nf2/r5pilot.tcl "set ::r5_after 40"] }
        {^quiet$} { return [lk_run $name GTM quiet 260 nf2/r5pilot.tcl "set ::r5_after 2"] }
        {^flights$} { return [lk_run $name GTM flights 260 nf2/r5pilot.tcl "set ::r5_after 2"] }
        {^clamps$} { return [lk_run $name GTM clamps 200 nf2/r5pilot.tcl "set ::r5_after 2"] }
        {^idle$} { return [lk_run $name GTM idle 275 nf2/r5pilot.tcl "set ::r5_fill 0; set ::r5_after 2"] }
        {^n(\d+)$} {
            scan [lindex $m 1] %d d
            set b [lindex {clear quiet flights clamps} [expr {$d % 4}]]
            return [lk_run $name [lindex {GTM ST STM GT} [expr {$d / 4 % 4}]] noise 260 nf5/r5p5.tcl "set ::r5_base $b; set ::r5_dice $d; set ::r5_odds [expr {15 + 10 * ($d % 3)}]; set ::r5_after 2"]
        }
        {^d(c_\w+)$} { return [lk_run $name GTM [lindex $m 1] 200 nf6/c5lab.tcl "" [list $A nf6/c5deaths.tcl]] }
        {^d(e_\w+)$} { return [lk_run $name GTM [lindex $m 1] 220 nf6/c5lab.tcl "set ::c5_rec 104" [list $A nf6/c5deaths.tcl nf8/e8deaths.tcl]] }
        {^d(x_\w+)$} { return [lk_run $name GTM [lindex $m 1] 220 nf2/r5pilot.tcl "" [list $A nf7/n7deaths.tcl]] }
        {^d(die_\w+)$} { return [lk_run $name GTM [lindex $m 1] 200 nf2/r5pilot.tcl ""] }
        {^d(\w+)$} { return [lk_run $name GTM [lindex $m 1] 220 nf2/r5pilot.tcl "" [list $A]] }
    }
    error "r5look: no course $name"
}
set ::bn_queue {}
foreach n $::lk_only { lappend ::bn_queue [lk_course $n] }
proc lk_end {} { close [open [file join $::lk_out LOOK.done] w]; return -level 2 }     ;# (bn_qnext would start a machine after it)
lappend ::bn_queue lk_end
uplevel #0 [list source $::LK/bn2/bnqueue.tcl]
bn_qnext
set ::pause off
