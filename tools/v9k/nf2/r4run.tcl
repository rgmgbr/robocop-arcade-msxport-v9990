# tools/v9k/nf2/r4run.tcl (nf2, 2026-12-19): does this build's round 4 still play as test ROM 56's, which the user closed? About three minutes
# of a lane, on the D4 build (it starts at round 4 by the 4 key):
#   set ::r4g_rom PREFIX; set ::r4g_out FOLDER; source .../tools/v9k/nf2/r4run.tcl        (PREFIX: the build's, with .labels beside it)
# then, once FOLDER/quiet/bn.done is there:
#   python3 tools/v9k/nf2/r4same.py --get FOLDER                (tests/data/nf2_r4.json; exit 1 at any difference)
# The runs (FS-A1GT + gfx9000 + moonsound, a first game): clear, the round shot through to its clear, the closing and the first
# text; quiet, no shot, with the whole crowd and 1,500 ticks at the boss. ::r4g_only NAME: that run alone; ::r4g_spoil {TICK SCRIPT}:
# a fault put in on purpose (tools/v9k/nf2/r4same.tcl). Both count for one sourcing. Two short runs go first
# (tools/v9k/jy5/r12run.tcl: the first two machines of a session start some microseconds later than the next ones, and the cells of some
# of round 4's sprites then go into other slots: nine pictures' tables "differ", with every pixel and every tick the same: nf6).
set ::R4G_DIR [file dirname [file normalize [info script]]]
source [file join $::R4G_DIR .. bn2 bnqueue.tcl]
set ::bn_queue {}
if {![info exists ::r4g_only]} { set ::r4g_only "" }
if {![info exists ::r4g_spoil]} { set ::r4g_spoil {} }
proc r4g_every {from to step} { set l {}; for {set t $from} {$t <= $to} {incr t $step} { lappend l $t }; return $l }
foreach {n how end at tail} [list \
    zero quiet 33 {} {} \
    first quiet 33 {} {} \
    clear clear 420 [r4g_every 2 2900 80] {0.4 1.0 2.0 3.0} \
    quiet quiet 420 [r4g_every 42 3400 100] {}] {
    if {$::r4g_only ne "" && $n ni {zero first} && $n ne $::r4g_only} continue
    lappend ::bn_queue "set ::bn_machine Panasonic_FS-A1GT+gfx9000+moonsound; set ::bn_n {$::r4g_rom}; set ::bn_o {$::r4g_out/$n}; set ::bn_end $end; set ::bn_keys {0 - 10.00 A 10.30 - 26.0747 4A 26.3747 4 46.0747 -}; foreach {v d} {r4_fill 1 r4_objs 1 r4_dt {} r4_lives {} r4_after 8} { set ::\$v \$d }; set ::r4_mode $how; set ::g4_at {$at}; set ::g4_tail {$tail}; set ::g4_spoil {$::r4g_spoil}; set ::bn_hook {source $::R4G_DIR/r4same.tcl}"
}
set ::r4g_spoil {}              ;# (for this run alone: the next one of the session is clean again)
set ::r4g_only ""
bn_qnext
