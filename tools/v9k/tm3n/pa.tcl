# TM3N lane a: the attract from power-on with no key, past the film and the logo (tools/v9k/tm3i/ti.tcl's gameA, whose
# START at 15 s is cancelled here: TM3L's gameA ran BEST PLAYERS and then the story, never the film), test ROM 30
# (fresh30's build, 989b84cc) against the candidate (tools/v9k/tm3m's build b31). The dumps from 29.0 to 46.0 s (the
# film from about 31.5 s, the title, the logo alone and its static from about 42 s), the end at 46.5 s.
set ::env(SP) /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad
set W $::env(SP)/tm3n_work
set K $::env(SP)/v9k/tm3c
set OUT P
source $K/tools/v9k/tm3i/ti.tcl
proc tc_end_hook {} {}
set ::q_file $W/qa2.txt
proc q_log {} { set f [open $::q_file a]; puts $f "next [clock seconds] [llength $::tc_q]"; close $f }
if {1} {
    set b [info body tc_next]
    set old {foreach id [after info] { if {[regexp {^(tc_|rg_)} [lindex [after info $id] 0]]} { after cancel $id } }}
    set b [string map [list $old {ti_cancel {*tc_* *rg_* *PACE*}}] $b]
    proc tc_next {} "q_log\n$b"
}
if {[info procs tc_go_pa] eq ""} { rename tc_go tc_go_pa }
proc tc_go {} { tc_go_pa; ti_cancel {*tc_start* *tc_end*}; after time 46.5 tc_end }
# (the dumps' window is ti.tcl's tc_fvbl's, 10.30-28.80 s for gameA: here 29.0-46.0 s. TM3N's run P2 had it so; its
# first run P, with the window left at 10.30-28.80 s, gave BEST PLAYERS and PRIME DIRECTIVES)
proc tc_fvbl {} [string map {10.30 29.0 28.80 46.0} [info body tc_fvbl]]
set OUT P2
tc_init $W/$OUT
set T30 $::env(SP)/fresh30/build/rom/game_v9k_test30
set T31 $::env(SP)/tm3m_work/b31/game_v9k_test31
set MM Panasonic_FS-A1GT+gfx9000+moonsound
set ::tc_q [list [list A30 $T30.rom $T30 $MM 41 gameA] [list A31 $T31.rom $T31 $MM 41 gameA]]
