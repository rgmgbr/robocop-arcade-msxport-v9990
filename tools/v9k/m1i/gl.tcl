# M1I (2026-12-04): TM3G's tick-locked walks (walk.tcl, tm3b's form) with the crowd gate's decisions logged (tb.txt):
#   "T t play tick E020-E03F D620-D67F E9F8-E9FF E040-E3FF"  walk.tcl's line, the slots' bytes E040h-E3FFh added;
#   "L t play tick sum"            at each upload's return: LINECNT's lines 0-211 hashed (the picture's counts);
#   "G t play tick C hold H lc S [hex]"  a gate call (v9g_gate, its bank mapped): 3D00h's lines 0-211 hashed, in full
#                                  (the first 60) when the hold is on or the hash is not the last picture's;
#   "GL t play tick ret top n hex" g_lines (ret: its caller), the LINECNT bytes it reads;
#   "GO t play tick top n hex"     g_over: GWORK, the counts the verdict reads;
#   "GY t play tick C DE"          g_came (the head comes, DE ticks waited); "GN t play tick q" gg_no (it waits).
set ::GL_SP /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad
source $::GL_SP/tm3g_work/walk.tcl
source $::GL_SP/m1e_work/clean.tcl
set ::W $::GL_SP/m1i_work
proc gl_sum {a n} { binary scan [debug read_block memory $a $n] cu* l; set s 0; foreach b $l { set s [expr {($s * 31 + $b) & 0xFFFFFF}] }; format %06x $s }
proc gl_on {} { expr {[peek $::k4f_sha] == $::k4f_bank} }
proc gl_hx {a n} { if {$n <= 0} { return - }; k4f_hex $a $n }
proc gl_up {} { set ::gl_lsum [gl_sum 0x3D00 212]; tb_put [format "L %.5f %d %d %s" [machine_info time] $::tb_play $::tb_tick $::gl_lsum] }
proc gl_gate {} {
    if {![gl_on]} return
    set h [peek 0xCE05]; set s [gl_sum 0x3D00 212]; set x ""
    if {($h != 0 || $s ne $::gl_lsum) && $::gl_nx < 60} { incr ::gl_nx; set x [k4f_hex 0x3D00 212] }
    tb_put [format "G %.5f %d %d %d hold %02x lc %s %s" [machine_info time] $::tb_play $::tb_tick [expr {[reg bc] & 255}] $h $s $x]
}
proc gl_lines {} {
    if {![gl_on]} return
    set top [peek 0x3FE4]; set n [peek 0x3FE6]
    tb_put [format "GL %.5f %d %d %04x %d %d %s" [machine_info time] $::tb_play $::tb_tick [k4f_w16 [reg sp]] $top $n [gl_hx [expr {0x3D00 + $top}] $n]]
}
proc gl_over {} {
    if {![gl_on]} return
    set top [peek 0x3FE4]; set n [peek 0x3FE6]
    tb_put [format "GO %.5f %d %d %d %d %s" [machine_info time] $::tb_play $::tb_tick $top $n [gl_hx 0x2F80 $n]]
}
proc gl_yes {} { if {![gl_on]} return; tb_put [format "GY %.5f %d %d %d %d" [machine_info time] $::tb_play $::tb_tick [expr {[reg bc] & 255}] [reg de]] }
proc gl_no {} { if {![gl_on]} return; tb_put [format "GN %.5f %d %d %d" [machine_info time] $::tb_play $::tb_tick [peek 0x3FEE]] }
proc tb_ri3 {} {
    if {$::tb_play == 0 || [peek 0xCE05] == 2} return
    incr ::tb_tick
    set ph [expr {$::tb_tick / 6}]
    set c [expr {($ph & 1) ? 24 : 8}]
    if {$ph % 25 == 24} { set c [expr {$c | 32}] }
    reg c $c
    tb_put [format "T %.4f %d %d %s %s %s %s" [machine_info time] $::tb_play $::tb_tick [k4f_hex 0xE020 32] [k4f_hex 0xD620 96] [k4f_hex 0xE9F8 8] [k4f_hex 0xE040 960]]
}
proc k4f_arm {} {
    k4f_arm0
    if {![info exists ::no_tio]} { tio_arm [file join $::v9r_out io.txt] }
    tb_arm
    set ::gl_lsum ""; set ::gl_nx 0
    debug set_bp $::tb_upret {[pc_in_slot 3 0] && [tb_seg8]} gl_up
    foreach {lab p} {v9g_gate gl_gate g_lines gl_lines g_over gl_over g_came gl_yes gg_no gl_no} {
        debug set_bp [dict get $::k4f_l30 $lab] {} $p
    }
}
