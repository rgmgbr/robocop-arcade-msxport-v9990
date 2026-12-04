# M1J: M1I's walks (m1i_work/gl.tcl: tm3b's tick-locked walks, the gate's log, the io trace) with the music's and the
# sounds' commands logged in tb.txt beside the logic ticks:
#   "MQ t play tick v addr hold h"  a write to mus_q (v nonzero: a request; 0: the driver took it)
#   "SQ t play tick v addr hold h"  an effect queued (sfx's write into its ring sfx_qb)
#   "OT t play tick v addr hold h"  op_tune written (the OPL4 player starts a tune)
#   "OK t play tick c hold h"       ok_cmd (sound bank, at the VBL): a command C for the OPL4's wavetable
source /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1i_work/gl.tcl
set ::W /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1j_work
proc j_sig {base} { set f [open $base.snd.bin rb]; fconfigure $f -translation binary; seek $f [expr {0x92D4 - 0x8000}]; set ::j_sig [read $f 6]; close $f }
proc j_okc {} { expr {[debug read_block memory 0x92D4 6] eq $::j_sig} }
proc j_w {k} { tb_put [format "%s %.5f %d %d %d %04x hold %d" $k [machine_info time] $::tb_play $::tb_tick $::wp_last_value $::wp_last_address [peek 0xCE05]] }
proc j_ok {} { tb_put [format "OK %.5f %d %d %d hold %d" [machine_info time] $::tb_play $::tb_tick [expr {[reg bc] & 255}] [peek 0xCE05]] }
if {[info procs k4f_arm_gl] eq ""} { rename k4f_arm k4f_arm_gl }
proc k4f_arm {} {
    k4f_arm_gl
    debug set_watchpoint write_mem $::rg_label(mus_q) {} {j_w MQ}
    debug set_watchpoint write_mem [list $::rg_label(sfx_qb) [expr {$::rg_label(sfx_qb) + 7}]] {} {j_w SQ}
    debug set_watchpoint write_mem 0xF2C6 {} {j_w OT}
    debug set_bp 0x92D4 {[j_okc]} j_ok
}
