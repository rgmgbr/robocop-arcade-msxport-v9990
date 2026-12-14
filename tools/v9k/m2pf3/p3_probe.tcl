# tools/v9k/m2pf3/p3_probe.tcl (m2pf3, 2026-12-13): what a map 2 picture does, by event, on one m2c course (no emulated
# time spent: breakpoints only). Before sourcing: ::p3_pre (the build's prefix: its far31, far30, far33 labels), ::p3_out
# (trailing /). Armed after each `machine` command (m2pf_prof.tcl's way). Writes ::p3_out/probe.txt:
#   "P t nsat_hud nsat_obj"   v9_pic's entry: the last picture's entries after the HUD and at sat_close2 (map 2's close)
#   "C key cpu"               cell_up (key = tmpw; cpu 1: past the store, the CPU's upload)
#   "H b|s|c"                 FAR30's hs_build, hs_same, hud_cells;  "M c|t" FAR33's m3_cell, m3_top
proc p3_lab {f n} {
    set h [open $f]; set t [read $h]; close $h
    if {![regexp -line "^$n:\\s+equ \\\$(\[0-9a-fA-F\]+)" $t -> a]} { error "p3_lab: $n not in $f" }
    return [scan $a %x]
}
set ::p3_a(v9_pic) [p3_lab $::p3_pre.far31.labels v9_pic]
set ::p3_a(sat_close2) [p3_lab $::p3_pre.far31.labels sat_close2]
set ::p3_a(obj_shots) [p3_lab $::p3_pre.far31.labels obj_shots]
set ::p3_a(cell_up) [p3_lab $::p3_pre.far31.labels cell_up]
set ::p3_a(hs_build) [p3_lab $::p3_pre.far30.labels hs_build]
set ::p3_a(hs_same) [p3_lab $::p3_pre.far30.labels hs_same]
set ::p3_a(hud_cells) [p3_lab $::p3_pre.far30.labels hud_cells]
set ::p3_a(m3_cell) [p3_lab $::p3_pre.far33.labels m3_cell]
set ::p3_a(m3_top) [p3_lab $::p3_pre.far33.labels m3_top]
set ::p3_nh 0; set ::p3_no 0
proc p3_put {s} { if {[info exists ::p3_f]} { puts $::p3_f $s } }
proc p3_pic {} { p3_put [format "P %.4f %d %d" [machine_info time] $::p3_nh $::p3_no] }
proc p3_key {} {
    set k [expr {[peek 0x391E] + 256 * [peek 0x391F]}]
    p3_put "C $k [expr {$k >= [expr {[peek 0x0721] + 256 * [peek 0x0722]}]}]"
}
proc p3_conm {cmd code result op} {
    if {[llength $cmd] < 2 || $code != 0} { return }
    if {[info exists ::p3_f]} { close $::p3_f }
    set ::p3_f [open $::p3_out/probe.txt a]
    puts $::p3_f "M [lindex $cmd 1]"
    debug set_bp $::p3_a(v9_pic) {[pc_in_slot 3 0] && [machine_info time] > 40} p3_pic
    debug set_bp $::p3_a(obj_shots) {[pc_in_slot 3 0] && [machine_info time] > 40} {set ::p3_nh [peek 0x3915]}
    debug set_bp $::p3_a(sat_close2) {[pc_in_slot 3 0] && [machine_info time] > 40} {set ::p3_no [peek 0x3915]}
    debug set_bp $::p3_a(cell_up) {[pc_in_slot 3 0] && [machine_info time] > 40} p3_key
    debug set_bp $::p3_a(hs_build) {[peek 0xF241] == 56 && [machine_info time] > 40} {p3_put "H b"}
    debug set_bp $::p3_a(hs_same) {[peek 0xF241] == 56 && [machine_info time] > 40} {p3_put "H s"}
    debug set_bp $::p3_a(hud_cells) {[peek 0xF241] == 56 && [machine_info time] > 40} {p3_put "H c"}
    debug set_bp $::p3_a(m3_cell) {[peek 0xF241] == 59 && [machine_info time] > 40} {p3_put "M c"}
    debug set_bp $::p3_a(m3_top) {[peek 0xF241] == 59 && [machine_info time] > 40} {p3_put "M t"}
}
if {![info exists ::p3_traced]} { set ::p3_traced 1; trace add execution machine leave p3_conm }
