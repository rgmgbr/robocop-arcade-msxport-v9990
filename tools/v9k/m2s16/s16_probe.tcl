# tools/v9k/m2s16/s16_probe.tcl (m2s16, 2026-12-17): map 2's solids by the props rule (c) seen from inside: a breakpoint
# at FAR24's s16_lv (a solid taken out of the table, from in) and s16_bk (one back in), with FAR24 at A000h (sh_a F241h),
# armed on every `machine` of the session (each course's fresh machine). Lines in ::s16p_out:
#   "M n machine"                      a course's machine (its number in the session)
#   "L t pic idx first" / "B t pic idx" a leave or a return: emulated time, the picture (v9_npic's low byte), the solid's
#                                      index (C), its first entry (E)
# Before sourcing: ::s16p_out, ::s16p_lab (the build's .far24.labels; v9_npic from its .far33.labels' neighbour).
proc s16p_lab {f n} {
    set h [open $f]; set t [read $h]; close $h
    if {[regexp -line "^$n:\\s+equ \\\$(\[0-9a-fA-F\]+)" $t -> a]} { return [scan $a %x] }
    error "s16_probe: $n not in $f"
}
set ::s16p_lv [s16p_lab $::s16p_lab s16_lv]
set ::s16p_bk [s16p_lab $::s16p_lab s16_bk]
set ::s16p_np [s16p_lab $::s16p_lab v9_npic]
set ::s16p_n 0
proc s16p_put {s} { set f [open $::s16p_out a]; puts $f $s; close $f }
proc s16p_hit {k} {
    s16p_put [format "%s %.4f %d %d %d" $k [machine_info time] [peek $::s16p_np] [reg C] [reg E]]
}
proc s16p_conm {cmd code result op} {
    if {[llength $cmd] < 2 || $code != 0} return
    incr ::s16p_n
    s16p_put "M $::s16p_n [lindex $cmd 1]"
    debug set_bp $::s16p_lv {[peek 0xF241] == 50} {s16p_hit L}
    debug set_bp $::s16p_bk {[peek 0xF241] == 50} {s16p_hit B}
}
if {[lsearch -exact [trace info execution machine] {leave s16p_conm}] < 0} { trace add execution machine leave s16p_conm }
