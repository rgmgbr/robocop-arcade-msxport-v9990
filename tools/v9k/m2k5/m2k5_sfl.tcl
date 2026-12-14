# tools/v9k/m2k5/m2k5_sfl.tcl (m2k5, 2026-12-13): the pictures of the solids' hit flash on map 2 (item 2: the crate's
# shades). Source it after tools/v9k/m2i/m2i_obj.tcl (m2i_close, at each picture's close) and tools/v9k/m2k/m2k_hooks.tcl
# (::m2k_n, m2k_dump), and for the true raster tools/v9k/m2j4/m2j4_lab.tcl. Each picture closed on map 2 while m3_flt is
# set (msx/far6.asm m3_brk, m3_bfl; msx/v9k/v9draw.asm dso_ent draws the solid m3_fli - 1 green): "sfl n N flt F fli I"
# into m2k_dumps.txt and the dump sflN (rg_dump9 takes the next frame, which shows this picture, when no other dump is
# queued before it: its .v9 time must come before "sfl_next n N t T", the next picture's close); at most ::m2k5_nsfl (24).
if {![info exists ::m2k5_nsfl]} { set ::m2k5_nsfl 24 }
set ::m2k5_sfln 0
if {[info procs m2k5_close2] eq ""} { rename m2i_close m2k5_close2 }
set ::m2k5_sflx 0
proc m2i_close {} {
    m2k5_close2
    if {$::m2k5_sflx} {             ;# the next picture's close: a dump taken before it shows the flash's picture
        set ::m2k5_sflx 0
        m2k_put "sfl_next n $::m2k_n t [format %.4f [machine_info time]]"
    }
    if {[peek 0xE2DA] != 2 || $::m2k5_sfln >= $::m2k5_nsfl} return
    set a [expr {[info exists ::rg_label(m3_flt)] ? $::rg_label(m3_flt) : 0xC8E4}]
    set f [peek $a]
    if {$f == 0 || [peek [expr {$a - 1}]] == 0} return  ;# (C8E4h counts the round's opening down too, with m3_fli 0)
    incr ::m2k5_sfln
    m2k_put "sfl n $::m2k_n flt $f fli [peek [expr {$a - 1}]] t [format %.4f [machine_info time]]"
    m2k_dump sfl[format %05d $::m2k_n]
    set ::m2k5_sflx 1
}
