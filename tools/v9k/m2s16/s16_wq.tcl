# tools/v9k/m2s16/s16_wq.tcl (m2s16, 2026-12-17): who empties the street's queue (sp_q's count, ::s16w_q): a watchpoint
# on its writes, armed on every `machine`; each write that lowers the count is logged to ::s16w_out as
# "W t tick pc sp0 sp1 old new bankA000" (tick: the pilot's ::m2c_nt; sp0, sp1: the two words on the stack).
set ::s16w_old 0
proc s16w_put {s} { set f [open $::s16w_out a]; puts $f $s; close $f }
proc s16w_hit {} {
    set v [expr {$::wp_last_value & 255}]
    if {$v < $::s16w_old} {
        set sp [reg sp]
        set nt [expr {[info exists ::m2c_nt] ? $::m2c_nt : -1}]
        s16w_put [format "W %.4f %d %04X %04X %04X %d %d %d" [machine_info time] $nt [reg pc] [peek16 $sp] \
            [peek16 [expr {$sp + 2}]] $::s16w_old $v [peek 0xF241]]
    }
    set ::s16w_old $v
}
proc s16w_conm {cmd code result op} {
    if {[llength $cmd] < 2 || $code != 0} return
    set ::s16w_old 0
    s16w_put "M [lindex $cmd 1]"
    debug set_watchpoint write_mem $::s16w_q {} s16w_hit
}
if {[lsearch -exact [trace info execution machine] {leave s16w_conm}] < 0} { trace add execution machine leave s16w_conm }
