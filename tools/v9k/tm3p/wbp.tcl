# TM3P lane a (TM3O's wb.tcl, a fresh session, the runs into SP/tm3p_work): N1, N2 and PTN of the final build (b31, ba741212)
# bytes every tick, a band dump every 30 ticks): the final build twice (N1, N2), the B1 draft (TM3F's build) a second
# time (D2), the final build with paltime's log too (N3, C2's WC2 form: palline at the car and the light), then
# paltime's walk of the final build (PTN, TM3J's PTN form).
set SP /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad
source /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/v9k/tm3c/tools/v9k/paltime.tcl
source /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/tm3g_work/walk.tcl
set W /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/tm3p_work
set ::tq_name wb
proc k4f_arm {} { k4f_arm0; if {![info exists ::no_tio]} { tio_arm [file join $::v9r_out io.txt]; tb_arm }; if {[info exists ::with_pt]} { pt_arm } }
set N /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/tm3o_work/b31/game_v9k_test31
set D /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/tm3f_work/rom_fin/game_v9k_test28
set MM Panasonic_FS-A1GT+gfx9000+moonsound
set ::tq [list [list tb_run $N $W/N1 200] [list tb_run $N $W/N2 200] \
  [list eval "unset -nocomplain ::with_pt; set ::no_tio 1; pt_run $N.rom $N.far31.labels $N.far30.labels $MM $W/PTN 41 100 walk {} {}"]]
tq_next
