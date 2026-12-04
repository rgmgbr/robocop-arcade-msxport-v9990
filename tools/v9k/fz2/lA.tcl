# FZ2 lane a: the walk (S34: M1J's walk, 200 s, FS-A1GT + gfx9000 + moonsound, the io trace, SR1's probes,
# paltime), then the game's path under the drift drift on test ROM 34 (fz2.tcl: GAME OVER, the name entry typed, the front)
source SP/fz2_work/jw2.tcl
set ::W SP/fz2_work/A
set ::tq_name A
j_sig SP/fz2_work/rom34g/game_v9k_test34; s_sig SP/fz2_work/rom34g/game_v9k_test34
set ::tq [list [list tb_run SP/fz2_work/rom34g/game_v9k_test34 SP/fz2_work/A/S34 200] [list eval "m1e_clean; j_ptoff; source SP/fz2_work/fz2.tcl; set ::fz_out SP/fz2_work/GDA; set ::fz_q {{GD1 SP/fz2_work/rom34g/game_v9k_test34 drift 0 220}}; fz_next"]]
tq_next
