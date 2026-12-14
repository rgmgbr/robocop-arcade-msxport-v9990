if {[info exists ::m2pf_a_on]} return
set ::m2pf_a_on 1
set T /Users/rodrigogarcia/msxports-work/v9k/m2pf/tools/v9k
set R /Users/rodrigogarcia/msxports-work/v9k/m2pf_runs
source $T/m2c/m2c_pilot.tcl
source $T/m2j3/m2j3_lab.tcl
proc m2j3_dump {name} { m2j3_put [format "D %d %s %.4f" [m2j3_n] $name [machine_info time]] }
proc cr2_m2quiets {pre o done} { m2c_kind $pre $o $done QUS quiet $::CR1_S 43 220 }
proc m2k_arm {} {}
set ::m2k4_pa {0xAC0C 0xAD9E 0xADF4 0x1724 0x172E}
set ::m2k4_plog $R/a/prof/sw_00.txt
source $T/m2k4/m2k4_probe.tcl
set P $R/p44/game_v9k_test44
set Q $R/p675/game_v9k_test44
set ::m2j3_pre $P
set ::m2pf_dir $R/a/prof
set ::m2pf_plan {1 1 1 1 0 0}
set ::m2pf_sw 1
source $T/m2pf/m2pf_prof.tcl
set ::m2pf_l44 [m2pf_labels $P]
set ::m2pf_l675 [m2pf_labels $Q]
if {$::m2pf_l44 ne $::m2pf_l675} { error "m2pf: the builds' addresses differ" }
m2a_watch_on $R/a/maps.txt -1
cr2_seq [list [list m2clear $P $R/a/a1/] [list m2clears $P $R/a/a1/] [list m2quiets $P $R/a/a1/] [list m2quiet $P $R/a/a1/] [list m2clear $P $R/a/a2/] [list m2clear $Q $R/a/a3/]] $R/a/lane.done
