# tools/v9k/m2r5/m2r5_pl.tcl (m2r5, 2026-12-13): STAGE CLEAR's probes for a cr2_seq session (sourced after
# tools/v9k/m2r/m2r_pl.tcl and m2r2_pl.tcl).
#   m2r5_on LOG HOOK [COND]: after each `machine` (a course's start, as m2r_conm), a breakpoint on HOOK under COND
#   (msx/far2.asm ecl_v9: FAR2 at A000h, [peek 0xF241] == 28) logs "H course time ED_PH clr_ev st_map" for each run into LOG, and one
#   on ED_PH's first write of 3 (ED_PH, msx/equ.inc: 0D663h) "E course time value" (the positive control's
#   moment: the hook must never run before it); "C course machine" at each course's start.
#   With ::m2r5_palw (palette entries) and ::m2r5_palt0 (a time) set: a watchpoint on port 61h (V9_PALP) logs
#   "P course time PC R#14 A000h's-bank byte" for each byte written into one of those entries after that time (the
#   pointer read from openMSX's "Sunrise GFX9000 regs" before the write).
#   With ::m2r5_extra set (a list of {ADDR COND TAG}): each a breakpoint logging "X TAG course time vbl_count".
proc m2r5_on {log hook {cond {}} {edph 0xD663}} {
    set ::m2r5_cond $cond
    set ::m2r5_log $log
    set ::m2r5_hook $hook
    set ::m2r5_edph $edph
    set ::m2r5_cn 0
    set f [open $log w]; close $f
    if {[lsearch -exact [trace info execution machine] {leave m2r5_conm}] < 0} { trace add execution machine leave m2r5_conm }
}
proc m2r5_put {s} { if {[catch {set f [open $::m2r5_log a]; puts $f $s; close $f}]} { catch {close $f} } }
proc m2r5_conm {cmd code result op} {
    if {[llength $cmd] < 2 || $code != 0} { return }
    incr ::m2r5_cn
    set ::m2r5_e3 0
    m2r5_put "C $::m2r5_cn [lindex $cmd 1]"
    debug set_bp $::m2r5_hook $::m2r5_cond {m2r5_put [format "H %d %.4f %d %d %d" $::m2r5_cn [machine_info time] [peek 0xD663] [peek 0xD12B] [peek 0xE2DA]]}
    if {[info exists ::m2r5_extra]} {
        foreach x $::m2r5_extra {
            lassign $x a c t
            debug set_bp $a $c [list m2r5_put_x $t]
        }
    }
    if {[info exists ::m2r5_palw]} { debug set_watchpoint write_io 0x61 {[machine_info time] > $::m2r5_palt0} m2r5_palp }
    debug set_watchpoint write_mem $::m2r5_edph {$::wp_last_value == 3 && !$::m2r5_e3} {set ::m2r5_e3 1; m2r5_put [format "E %d %.4f %d" $::m2r5_cn [machine_info time] $::wp_last_value]}
}
proc m2r5_palp {} {
    set r [debug read "Sunrise GFX9000 regs" 14]
    if {[lsearch -exact $::m2r5_palw [expr {$r >> 2}]] >= 0} {
        m2r5_put [format "P %d %.4f %04X %d %d %d" $::m2r5_cn [machine_info time] [reg PC] $r [peek 0xF241] $::wp_last_value]
    }
}
proc m2r5_put_x {t} { m2r5_put [format "X %s %d %.4f %d" $t $::m2r5_cn [machine_info time] [peek 0xE013]] }
