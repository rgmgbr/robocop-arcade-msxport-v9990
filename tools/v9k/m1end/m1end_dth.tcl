# tools/v9k/m1end/m1end_dth.tcl (m1end, 2026-12-17; W/m1end_runs/lane_dth.tcl): m2dth's dgo and dgs courses with its switch probe on m1end's D4 build: map 1's end closing's switch
# (vo_ra0 after vcl_fw) against the V9990's VI, by play on the FS-A1GT and the FS-A1ST.
set ::v46_n /Users/rodrigogarcia/msxports-work/v9k/m1end_runs/p4/game_v9k_test44_d4
set ::v46_o /Users/rodrigogarcia/msxports-work/v9k/m1end_runs/dth/
file mkdir $::v46_o
set ::dth_probe 1
set ::dth_list [list [list dgo $::v46_n $::v46_o] [list dgs $::v46_n $::v46_o]]
source /Users/rodrigogarcia/msxports-work/v9k/main/tools/v9k/m2dth/dth_lane.tcl
