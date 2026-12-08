# tools/v9k/pr5/p5run.tcl (PR5, 2026-12-07): ROBOCOP V9990 PROBE 5 (`make probe5`) from a fresh power-on in openMSX, one run
# a machine (openMSX's power-on each: tools/openmsx_game.tcl rg_fresh), for tools/v9k/pr5/p5check.py.
# Usage: set ::p5_rom ROM; set ::p5_dir DIR; set ::p5_q {{TAG MACHINE SECONDS} ...}; source tools/openmsx_game.tcl and this
#   file; p5_start. DIR/ALLDONE at the end.
# DIR/p5.log: RUN, DBG (the debuggables' names), MQ t v (mus_q's requests), KON t slot (a wave slot keyed on), TONE t slot v,
# MIX t reg v (F8h, F9h), END; DIR/TAG_*.bin at the end (the probe's RAM in page 0, msx/equ.inc P5_RAM): its text (3100h,
# 832), its variables (3000h, 256), the hooks' figures (0080h, 32), its font (3800h, 1,024), the MSX VDP's VRAM 0000h-69FFh
# (SCREEN 5), the V9990's VRAM 00000h-00FFFh (layer A's patterns) and 7C000h-7CFFFh (its names), its palette and registers
# (when openMSX has those debuggables); DIR/TAG.wav: the sound (soundlog), when the run's machine has the moonsound.
proc p5_log {s} { set f [open $::p5_dir/p5.log a]; puts $f $s; close $f }
proc p5_t {} { format %.3f [machine_info time] }
proc p5_start {} { file mkdir $::p5_dir; p5_next }
proc p5_next {} {
    if {![llength $::p5_q]} { set f [open $::p5_dir/ALLDONE w]; puts $f done; close $f; set ::pause on; return }
    set ::p5_q [lassign $::p5_q e]
    lassign $e ::p5_tag ::p5_mach ::p5_sec
    rg_fresh $::p5_mach $::p5_rom p5_go
}
proc p5_dbg {pat} { foreach d [debug list] { if {[string match -nocase $pat $d]} { return $d } }; return "" }
proc p5_go {} {
    p5_log "RUN $::p5_tag $::p5_mach"
    p5_log "DBG [join [debug list] { | }]"
    set ::p5_sel 0
    debug set_watchpoint write_mem 0xF242 {} {if {$::wp_last_value} {p5_log "MQ [p5_t] $::wp_last_value"}}
    debug set_watchpoint write_io 0x7E {} {set ::p5_sel $::wp_last_value}
    debug set_watchpoint write_io 0x7F {} {p5_wv}
    set ::p5_snd 0
    if {[string match -nocase *moonsound* $::p5_mach]} {
        if {[catch {soundlog start $::p5_dir/$::p5_tag.wav} err]} { p5_log "SOUNDLOG $err" } else { set ::p5_snd 1 }
    }
    after time $::p5_sec p5_end
}
proc p5_wv {} {
    set r $::p5_sel
    set v $::wp_last_value
    if {$r >= 0x68 && $r <= 0x7F && ($v & 0x80)} { p5_log "KON [p5_t] [expr {$r - 0x68}]" }
    if {$r >= 0x08 && $r <= 0x1F} { p5_log "TONE [p5_t] [expr {$r - 8}] [format %02X $v]" }
    if {$r == 0xF8 || $r == 0xF9} { p5_log "MIX [p5_t] [format %02X $r] [format %02X $v]" }
}
proc p5_save {name data} {
    set f [open $::p5_dir/$::p5_tag\_$name.bin w]
    fconfigure $f -translation binary
    puts -nonewline $f $data
    close $f
}
proc p5_end {} {
    if {$::p5_snd} { catch {soundlog stop} }
    foreach w [debug list_watchpoints] { catch {debug remove_watchpoint [lindex $w 0]} }
    p5_save txb [debug read_block memory 0x3100 832]
    p5_save var [debug read_block memory 0x3000 256]
    p5_save p5h [debug read_block memory 0x0080 32]
    p5_save fnt [debug read_block memory 0x3800 1024]
    p5_save vram58 [debug read_block VRAM 0 27136]
    set v9 [p5_dbg *9990*vram*]
    if {$v9 eq ""} { set v9 [p5_dbg *9000*vram*] }
    if {$v9 ne ""} {
        p5_save v9pat [debug read_block $v9 0 4096]
        p5_save v9nam [debug read_block $v9 0x7C000 4096]
    }
    set pal [p5_dbg *9990*pal*]
    if {$pal eq ""} { set pal [p5_dbg *gfx9000*pal*] }
    if {$pal ne ""} { p5_save v9pal [debug read_block $pal 0 [debug size $pal]] }
    set reg [p5_dbg *9990*reg*]
    if {$reg eq ""} { set reg [p5_dbg *gfx9000*reg*] }
    if {$reg ne ""} { p5_save v9reg [debug read_block $reg 0 [debug size $reg]] }
    p5_log "END [p5_t] $::p5_tag v9 {$v9} pal {$pal} reg {$reg}"
    p5_next
}
