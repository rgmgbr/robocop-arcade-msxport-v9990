if {[info exists ::m2pf_b_on]} return
set ::m2pf_b_on 1
set T /Users/rodrigogarcia/msxports-work/v9k/m2pf/tools/v9k
set R /Users/rodrigogarcia/msxports-work/v9k/m2pf_runs
source $T/m2a/m2a_tl.tcl
source $T/m2a/m2a_watch.tcl
proc cr2_tlcn {pre o done} { set ::tl_cad 1; set ::tl_kr 0; set ::tl_dfrom 999999; set ::tl_dto 0; set ::tl_pfrom 0; tl_go $pre $o $done TLC 200 }
proc cr2_tlen {pre o done} { set ::tl_cad 1; set ::tl_kr 1; set ::tl_dfrom 999999; set ::tl_dto 0; set ::tl_pfrom 0; tl_go $pre $o $done TLE 245 }
set P $R/p44/game_v9k_test44
set ::m2pf_dir $R/b/prof
set ::m2pf_plan {1 1 0}
source $T/m2pf/m2pf_prof.tcl
m2pf_labels $P
m2a_watch_on $R/b/maps.txt -1
cr2_seq [list [list krgf $P $R/b/] [list tlen $P $R/b/] [list tlcn $P $R/b/]] $R/b/lane.done
