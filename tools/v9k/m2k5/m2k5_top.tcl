# tools/v9k/m2k5/m2k5_top.tcl (m2k5, 2026-12-13): dumps of the pictures that draw a character's hit flash on window lines
# 0-42, under the top HUD group (m2j4's open item 1), for tools/v9k/m2k/m2k_caps.py --raster. Source it after
# tools/v9k/m2i/m2i_obj.tcl (its m2i_close and ::m2i_objs) and, for the true raster, tools/v9k/m2j4/m2j4_lab.tcl.
# Each picture closed on map 2 that draws an enemy slot's object with en_flash (FL) not 0 or with G_ON (G) set, one of
# its own sprite entries at Y 42 or less or 240 or more (above the window's first line): "fx K n N type TT fl FL g G ys
# Y..." in m2k_dumps.txt and the dumps fxK_0 and fxK_1 (the next two frames: the picture shows from the next blank);
# at most ::m2k5_nfx (24) of them, ::m2k5_gap (4) ticks apart.
if {![info exists ::m2k5_nfx]} { set ::m2k5_nfx 24 }
if {![info exists ::m2k5_gap]} { set ::m2k5_gap 4 }
set ::m2k5_fxn 0
set ::m2k5_fxt -100
if {[info procs m2k5_close0] eq ""} { rename m2i_close m2k5_close0 }
proc m2i_close {} {
    set objs $::m2i_objs
    m2k5_close0
    if {[peek 0xE2DA] != 2 || $::m2k_n == 0 || $::m2k5_fxn >= $::m2k5_nfx || $::m2k_n - $::m2k5_fxt < $::m2k5_gap} return
    foreach o $objs {
        lassign [split $o :] tt fl pl b c g x y s0 s1 hex
        if {$fl == 0 && $g == 0} continue
        set ys {}
        for {set i 0} {$i + 8 <= [string length $hex]} {incr i 8} {
            scan [string range $hex $i [expr {$i + 1}]] %x yy
            if {$yy <= 42 || $yy >= 240} { lappend ys $yy }
        }
        if {[llength $ys]} {
            incr ::m2k5_fxn
            set ::m2k5_fxt $::m2k_n
            m2k_put "fx $::m2k5_fxn n $::m2k_n type $tt fl $fl g $g ys $ys"
            foreach j {0 1} { m2k_dump fx${::m2k5_fxn}_$j }
            return
        }
    }
}
