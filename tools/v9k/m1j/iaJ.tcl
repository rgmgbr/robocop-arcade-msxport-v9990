# TM3P (TM3O's ia.tcl): no OPL4 (FS-A1GT + gfx9000: round 1 to GAME OVER, the front to 120 s), then no V9990 (FS-A1GT: the screen at 9 s)
set ::env(SP) /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad
source /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/v9k/tm3c/tools/v9k/tm2c.tcl
source /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/tm3k_work/play.tcl
tc_init /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1j_work/I
set N /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1i_work/rom32/game_v9k_test32
proc nov9_go {} { after time 9.0 nov9_take }
proc nov9_take {} {
    set f [open /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1j_work/I/nov9.txt w]; catch {puts $f [get_screen]} e; puts $f "err $e pc [format %04X [reg pc]]"; close $f
    tc_next
}
set ::tc_q [list [list noms $N.rom $N Panasonic_FS-A1GT+gfx9000 41 game] [list noms2 $N.rom $N Panasonic_FS-A1GT+gfx9000 41 game]]
# the turbo R's own screen at the run's end (120 s: the front, with the V9990 present)
proc tc_end_hook {} { set f [open /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1j_work/I/scr_noms.txt w]; catch {puts $f [get_screen]} e; puts $f "err $e pc [format %04X [reg pc]] t [machine_info time]"; close $f }
rename tc_next tc_next0
proc tc_next {} {
    if {![llength $::tc_q] && ![info exists ::nov9_done]} {
        set ::nov9_done 1
        foreach id [after info] { }
        catch {foreach {n i} [debug breakpoint list] { debug breakpoint remove $n }}
        rg_fresh Panasonic_FS-A1GT $::N.rom nov9_go
        return
    }
    tc_next0
}
set ::N $N
tc_next
