# tools/v9k/jy9/jyarc.tcl (jy9, 2026-12-18): which of the rules' ticks each picture of the arena shows, for tools/v9k/jy9/jyarc.py. Sourced after
# tools/v9k/jy7/j7.tcl in a run of jy5's synchronous pilot (r4sync.tcl): OUT/jyarc.txt, a line each:
#   B t N        the build of a picture starts after the port's tick N (::r4_n)
#   E t N H CX CY    it is whole: the HUD's first H sprites, the camera
#   S t          a blank that shows a picture
set ::ja_f [open [file join $::bn_o jyarc.txt] w]
fconfigure $::ja_f -buffering line
debug set_bp $::bl35(m4_pic) {} {if {[machine_info time] > 20} {puts $::ja_f [format "B %.6f %d" [machine_info time] $::r4_n]}}
bn_bp 39 m7n1 {if {[machine_info time] > 20} {puts $::ja_f [format "E %.6f %d %d %d %d" [machine_info time] $::r4_n $::j7_hud [j7_w $::bl31(camxw)] [j7_w $::bl31(camyw)]]}}
debug set_bp $::bl39(m7p_vbl) {} {if {[machine_info time] > 20} {puts $::ja_f [format "S %.6f" [machine_info time]]}}
