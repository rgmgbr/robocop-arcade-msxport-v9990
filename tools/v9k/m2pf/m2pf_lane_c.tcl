if {[info exists ::m2pf_c_on]} return
set ::m2pf_c_on 1
set T /Users/rodrigogarcia/msxports-work/v9k/m2pf/tools/v9k
set R /Users/rodrigogarcia/msxports-work/v9k/m2pf_runs
source $T/m2c/m2c_pilot.tcl
source $T/m2j/m2j_lab.tcl
proc cr2_lbon {pre o done} { set ::m2j_lab_on 1; set ::m2j_dumps 0; cr2_m2clear $pre $o $done }
set P3 $R/l63/game_v9k_test63
set P4 $R/l64/game_v9k_test64
set ::m2pf_dir $R/c/prof
set ::m2pf_plan {1 1 0 0 0 0}
set ::m2pf_sw 0
set ::m2pf_from 84
source $T/m2pf/m2pf_prof.tcl
set ::m2pf_l63 [m2pf_labels $P3]
set ::m2pf_l64 [m2pf_labels $P4]
if {$::m2pf_l63 ne $::m2pf_l64} { error "m2pf: the labs' addresses differ" }
m2a_watch_on $R/c/maps.txt -1
cr2_seq [list [list lbon $P3 $R/c/on63/] [list m2joff $P3 $R/c/off63/] [list m2jons $P3 $R/c/on63/] [list m2joffs $P3 $R/c/off63/] [list lbon $P4 $R/c/on64/] [list m2jons $P4 $R/c/on64/]] $R/c/lane.done
