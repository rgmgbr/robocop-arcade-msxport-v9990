# tools/v9k/nf8/e8last.tcl (nf8, 2026-12-19): round 5's crane, its end and his deaths there on a finished ROM, the three runs that tell the most, about
# a minute and a half of a lane. On the D4 build (it starts at round 5 by the 5 key):
#   set ::e8_rom PREFIX; set ::e8_out FOLDER; source .../tools/v9k/nf8/e8last.tcl          (PREFIX: the build's, with .labels beside it)
# then, once FOLDER/e_crowd/bn.done is there:
#   ~/.venvs/msxports/bin/python tools/v9k/nf8/e8last.py FOLDER PREFIX                     (exit 1 when one of them is not right)
# n5q      the whole round by the keys of MAME's run n5q, with its whole crowd, then 1,437 ticks of the fight under the operator's fire, his gun
#          against the cab (FS-A1GT with an OPL4)
# n5n      the whole round by the keys of MAME's run n5n to its clear, with every frame of the crane's coming, of the cab's death and of the end; the
#          names, the table, a new game (FS-A1ST, no OPL4)
# e_crowd  three deaths in a row in the fight, every frame of the windows (FS-A1ST, no OPL4; with the whole crowd alive round him: e8deaths.tcl's
#          e_people, which wants the whole round)
# ::e8_tab: the tables of keys of tools/v9k/nf6/c5tab.py (~/msxports-work/v9k/nf6_runs/tab).
set ::E8L [file normalize [file join [file dirname [file normalize [info script]]] ..]]
if {![info exists ::e8_tab]} { set ::e8_tab $::env(HOME)/msxports-work/v9k/nf6_runs/tab }
proc e8l_run {name mach keys mode end extra} {
    return "set ::bn_machine $mach; set ::bn_seed 41; set ::bn_n {$::e8_rom}; set ::bn_o {$::e8_out/$name}; set ::bn_end $end; set ::bn_keys {$keys}
foreach v {r5_mode r5_fill r5_after r5_dt r5_lives r5_pics r5_then r5_objs r5_tab r5_t0 r5_xf j4_every j4_max j4_rows n4_do n4_src n4_tail c5_rec_on c5_off c5_rec c5_x c5_jx c5_legs c5_pre c5_dbg c5_keep c5_hp c5_nodrum c5_alive c5_weak c5_every c5_nogate c5_bursts c5_f5 c5_f5t c5_f5h c5_die n4_when n4_frames n4_tail2 e8_snd e8_wav e8_then e8_every e8_do e8_arm jb_in} { unset -nocomplain ::\$v }
set ::r5_mode $mode; set ::c5_rec_on 1; set ::j4_every 0; set ::j4_map {3 5}
$extra
set ::bn_hook {source $::E8L/nf6/c5lab.tcl; source $::E8L/jy4/burst.tcl; source $::E8L/jy4/j4run.tcl
if {\[info exists ::n4_src\]} { foreach f \$::n4_src { source $::E8L/\$f } }
source $::E8L/nf8/e8run.tcl}"
}
set e8l_gt {0 - 10.00 A 10.30 - 26.0747 5A 26.3747 5 46.0747 -}
set e8l_st {0 - 10.00 5A 10.30 5 29.0 -}
set e8l_s {set ::r5_fill 1; set ::c5_alive 0; set ::c5_weak {}; set ::c5_nogate 1; set ::c5_hp {}; set ::r5_objs 1; set ::e8_snd 1}
set ::bn_queue [list \
  [e8l_run n5q Panasonic_FS-A1GT+gfx9000+moonsound $e8l_gt sync 340 "set ::r5_tab $::e8_tab/n5q.tcl; $e8l_s; set ::c5_every 6; set ::j4_max 400; set ::r5_after 8; set ::c5_nodrum 0"] \
  [e8l_run n5n Panasonic_FS-A1ST+gfx9000 $e8l_st sync 340 "set ::r5_tab $::e8_tab/n5n.tcl; $e8l_s; set ::n4_src {nf6/c5end.tcl}; set ::r5_after 60; set ::e8_every 0.5
set ::c5_bursts {switch {\$ph == 1 && \$pt >= 56} 170 death {\$on == 2} 262 clear {\$on == 3} 830}
set ::e8_then {18 A 18.2 - 20 R 20.4 - 21 A 21.2 - 23 A 23.2 - 25 A 25.2 - 27 A 27.2 - 29 A 29.2 - 31 A 31.2 -}"] \
  [e8l_run e_crowd Panasonic_FS-A1ST+gfx9000 $e8l_st e_crowd 260 "set ::n4_src {nf4/n4deaths.tcl nf6/c5deaths.tcl nf8/e8deaths.tcl}; set ::c5_rec 104; set ::bn_seed 47"]]
uplevel #0 [list source $::E8L/bn2/bnqueue.tcl]
bn_qnext
set ::pause off
