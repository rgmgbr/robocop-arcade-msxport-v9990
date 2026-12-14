# tools/v9k/m2pf/m2pf_prof.tcl (m2pf, 2026-12-13): the R800's time by routine on any cr2_seq course (map 2's m2c
# courses, map 1's KRGF and tl courses), with no emulated time spent: a PC sampler (K4l's way, k4l_prof.tcl) armed by
# the session's own `machine` commands, so that no course's k4f_arm (KRGF's cr5_kr.tcl redefines it) can drop it.
#
# In a session (one openMSX lane, through MSX-AI's msx_local_cmd), after the courses' own files:
#   set ::m2pf_dir DIR; set ::m2pf_plan {1 1 0 ...}; set ::m2pf_from 35; source tools/v9k/m2pf/m2pf_prof.tcl
#   ... cr2_seq ...; at the end: m2pf_close
# ::m2pf_plan: for the session's Nth `machine` (a course's fresh machine), 1 = sample its PC, 0 = only its pictures
# and ticks. ::m2pf_from: the emulated second the sampling starts at (35: the m2c courses' round starts at about 39 s).
# DIR/m2pf_NN.txt, one file a machine:
#   "M n machine on"            the course's machine (its number in the session)
#   "pc ram0 sha sh8 t"         a sample every ::m2pf_dt s (0.2 ms) of emulated time: the PC (hex), ram0 1 when the PC is
#                               below 4000h in slot 3-0 (page 0's RAM: the V9990 renderer, FAR31's labels), 9 when that
#                               test failed; sha and sh8 the far banks at A000h and 8000h (sh_a F241h, sh_8 F240h)
#   "P t cells"                 each picture's table closed (sat_close's entry, page 0) and cell_send's calls since the last
#   "K t"                       each logic tick (tk_go)
# With ::m2pf_sw set (a 1): m2k4's switch probe (tools/v9k/m2k4/m2k4_probe.tcl's m2k4_p_on, its ::m2k4_pa addresses)
# into DIR/sw_NN.txt for every machine, without m2k_hooks.tcl's dumps.
# The addresses (::m2pf_a, from the build's labels by m2pf_labels) are those of FAR31's page 0 and the main code: the
# same in every build of the session (the lane file checks it).
if {![info exists ::m2pf_dt]} { set ::m2pf_dt 0.0002 }
if {![info exists ::m2pf_from]} { set ::m2pf_from 35 }
if {![info exists ::m2pf_n]} { set ::m2pf_n 0 }
set ::m2pf_nc 0
proc m2pf_lab {f n} {
    set h [open $f]; set t [read $h]; close $h
    if {![regexp -line "^$n:\\s+equ \\\$(\[0-9a-fA-F\]+)" $t -> a]} { error "m2pf_lab: $n not in $f" }
    return [scan $a %x]
}
# m2pf_labels PRE: ::m2pf_a(sat_close cell_send tk_go sh_a sh_8) from PRE.far31.labels and PRE.labels
proc m2pf_labels {pre} {
    foreach n {sat_close cell_send} { set ::m2pf_a($n) [m2pf_lab $pre.far31.labels $n] }
    foreach n {tk_go sh_a sh_8} { set ::m2pf_a($n) [m2pf_lab $pre.labels $n] }
    return [array get ::m2pf_a]
}
proc m2pf_put {s} { if {[info exists ::m2pf_f]} { catch {puts $::m2pf_f $s} } }
proc m2pf_close {} { if {[info exists ::m2pf_f]} { catch {close $::m2pf_f}; unset ::m2pf_f }; if {[info exists ::m2k4_plog]} { set ::m2k4_pon 0 } }
proc m2pf_conm {cmd code result op} {
    if {[llength $cmd] < 2 || $code != 0} { return }
    incr ::m2pf_n
    m2pf_close
    set on [lindex $::m2pf_plan [expr {$::m2pf_n - 1}]]
    if {$on eq ""} { set on 0 }
    set ::m2pf_f [open [file join $::m2pf_dir [format m2pf_%02d.txt $::m2pf_n]] w]
    m2pf_put "M $::m2pf_n [lindex $cmd 1] $on"
    set ::m2pf_nc 0
    debug set_bp $::m2pf_a(sat_close) {[pc_in_slot 3 0]} m2pf_pic
    debug set_bp $::m2pf_a(cell_send) {[pc_in_slot 3 0]} {incr ::m2pf_nc}
    debug set_bp $::m2pf_a(tk_go) {} {m2pf_put [format "K %.5f" [machine_info time]]}
    if {$on} { after time $::m2pf_from [list m2pf_s $::m2pf_n] }
    if {[info exists ::m2pf_sw] && $::m2pf_sw} {
        set ::m2k4_plog [file join $::m2pf_dir [format sw_%02d.txt $::m2pf_n]]
        set ::m2k4_pon 1
        m2k4_p_on
    }
}
proc m2pf_pic {} {
    m2pf_put [format "P %.5f %d" [machine_info time] $::m2pf_nc]
    set ::m2pf_nc 0
}
proc m2pf_s {gen} {
    if {$gen != $::m2pf_n || ![info exists ::m2pf_f]} return
    after time $::m2pf_dt [list m2pf_s $gen]
    set pc [reg pc]
    set r0 0
    if {$pc < 0x4000 && [catch {expr {[pc_in_slot 3 0] ? 1 : 0}} r0]} { set r0 9 }
    catch {puts $::m2pf_f [format "%04x %d %d %d %.5f" $pc $r0 [peek $::m2pf_a(sh_a)] [peek $::m2pf_a(sh_8)] [machine_info time]]}
}
if {[lsearch -exact [trace info execution machine] {leave m2pf_conm}] < 0} { trace add execution machine leave m2pf_conm }
