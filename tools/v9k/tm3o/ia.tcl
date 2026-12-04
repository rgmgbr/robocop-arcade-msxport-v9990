set ::env(SP) /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad
source /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/v9k/tm3c/tools/v9k/tm2c.tcl
source /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/tm3k_work/play.tcl
tc_init /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/tm3o_work/I
set N /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/tm3o_work/b31/game_v9k_test31
proc nov9_go {} { after time 9.0 nov9_take }
proc nov9_take {} {
    set f [open /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/tm3o_work/I/nov9.txt w]; catch {puts $f [get_screen]} e; puts $f "err $e pc [format %04X [reg pc]]"; close $f
    tc_next
}
set ::tc_q [list [list idle $N.rom $N Panasonic_FS-A1GT+gfx9000+moonsound 41 idle] [list noms $N.rom $N Panasonic_FS-A1GT+gfx9000 41 game]]
proc tc_end_hook {} {}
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
