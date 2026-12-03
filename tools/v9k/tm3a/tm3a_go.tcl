# tools/v9k/tm3a/tm3a_go.tcl (TM3A, 2026-12-03): three runs in one openMSX lane, one after another, every V9990 and
# OPL4 access logged by tm3a_io.tcl (WORK/O1/io.txt, WORK/REF/io.txt, WORK/O2/io.txt; WORK/ALLDONE at the end):
#   O1  the game's ROM with K4f's walk (seed 41, 100 s): power-on, the front, the opening, the play, GAME OVER's switch;
#   REF the reference game's ROM (ASCII16; its path is given, never kept in the repository), 110 s (tio_ref's keys);
#   O2  the game's ROM with no key (75 s): power-on, the title, the attract, the story.
# Set ::tm3a_work, ::tm3a_rom, ::tm3a_l31, ::tm3a_l30 (the build's .far31/.far30 labels) and ::tm3a_ref, then
#   source tools/v9k/tm3a/tm3a_go.tcl; tq_next
# Summaries: tools/v9k/tm3a/iocmp.py WORK/O1/io.txt --timeline --phases ...; tools/v9k/tm3a/oplpoll.py.
set K [file normalize [file join [file dirname [info script]] .. .. ..]]
source $K/tools/v9k/k4f/k4f_go.tcl
source $K/tools/v9k/tm3a/tm3a_io.tcl
if {[info procs k4f_arm0] eq ""} { rename k4f_arm k4f_arm0 }
proc k4f_arm {} { k4f_arm0; tio_arm [file join $::v9r_out io.txt] }
if {[info procs v9r_end0] eq ""} { rename v9r_end v9r_end0 }
proc v9r_end {} {
    tio_disarm
    catch v9r_end0
    set f [open [file join $::v9r_out DONE] w]; puts $f [machine_info time]; close $f
    after realtime 1 tq_next
}
if {[info procs tio_end0] eq ""} { rename tio_end tio_end0 }
proc tio_end {} { tio_end0; after realtime 1 tq_next }
set M Panasonic_FS-A1GT+gfx9000+moonsound
set ::tq [list \
  [list k4f_run $::tm3a_rom $::tm3a_l31 $::tm3a_l30 $M $::tm3a_work/O1 41 100 walk {} {}] \
  [list tio_ref $::tm3a_ref $::tm3a_work/REF 110] \
  [list k4f_run $::tm3a_rom $::tm3a_l31 $::tm3a_l30 $M $::tm3a_work/O2 41 75 idle {} {}] ]
proc tq_next {} {
    if {![llength $::tq]} { set f [open $::tm3a_work/ALLDONE w]; puts $f done; close $f; set ::pause on; return }
    set c [lindex $::tq 0]
    set ::tq [lrange $::tq 1 end]
    set f [open $::tm3a_work/tq.txt a]; puts $f "start [lindex $c 0] [lindex $c 5]"; close $f
    uplevel #0 $c
}
