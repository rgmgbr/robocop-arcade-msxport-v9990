# M1E: TM3O/TM3P's walks (tools/v9k/tm3o/wb.tcl) on the final build: N1 (every V9990/OPL4 access, the logic bytes every
# tick), then PTN (paltime). Labels: SP/m1e_work/rom32g (its far30.labels = far24's, FAR30_BANK = FAR24_BANK: the gate)
source /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/v9k/tm3c/tools/v9k/paltime.tcl
source /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/tm3g_work/walk.tcl
set W /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1e_work
set ::W /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1e_work
set ::tq_name wE
proc k4f_arm {} { k4f_arm0; if {![info exists ::no_tio]} { tio_arm [file join $::v9r_out io.txt]; tb_arm }; if {[info exists ::with_pt]} { pt_arm } }
set N /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1e_work/rom32g/game_v9k_test32
set MM Panasonic_FS-A1GT+gfx9000+moonsound
set ::tq [list [list tb_run $N $W/N1 200] [list eval "unset -nocomplain ::with_pt; set ::no_tio 1; pt_run $N.rom $N.far31.labels $N.far30.labels $MM $W/PTN 41 100 walk {} {}"] [list eval "m1e_clean; source /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1e_work/k32.tcl"]]
tq_next
