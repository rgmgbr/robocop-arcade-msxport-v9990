# FZ2 lane b: the walk (S33: M1J's walk, 200 s, FS-A1GT + gfx9000 + moonsound, the io trace, SR1's probes,
# paltime), then the game's path under the drift drift2 on test ROM 34 (fz2.tcl: GAME OVER, the name entry typed, the front)
source SP/fz2_work/jw2.tcl
set ::W SP/fz2_work/B
set ::tq_name B
j_sig SP/sr1_work/rom33g/game_v9k_test33; s_sig SP/sr1_work/rom33g/game_v9k_test33
set ::tq [list [list tb_run SP/sr1_work/rom33g/game_v9k_test33 SP/fz2_work/B/S33 200] [list eval "m1e_clean; j_ptoff; source SP/fz2_work/fz2.tcl; set ::fz_out SP/fz2_work/GDB; set ::fz_q {{GD2 SP/fz2_work/rom34g/game_v9k_test34 drift2 0 220}}; fz_next"]]
tq_next
