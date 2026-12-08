# tools/v9k/pr5b/p5brun.tcl (PR5b, 2026-12-08): ROBOCOP V9990 PROBE 5B (`make probe5`) from a fresh power-on in openMSX,
# one run a machine (openMSX's power-on each: tools/openmsx_game.tcl rg_fresh), for tools/v9k/pr5b/p5bcheck.py. PR5's
# tools/v9k/pr5/p5run.tcl with probe 5B's places (msx/equ.inc: the text at 3200h, the variables at 3000h, 512 bytes, P5H's
# 48, the font at 3900h) and its end: 3 s after the summary freezes T+ (p5v_tfz), or at the run's time limit.
# Usage: set ::p5_rom ROM; set ::p5_dir DIR; set ::p5_q {{TAG MACHINE SECONDS} ...}; source tools/openmsx_game.tcl and this
#   file; p5_start. DIR/ALLDONE at the end, the emulation paused there (the last machine's summary on its screen).
# DIR/p5.log: RUN, DBG, STEP t n (p5v_stp written: steps 1-5 are 0-4, the summary 5), SUM t (T+ frozen), MQ t v (mus_q's
# requests), KON t slot, TONE t slot v, MIX t reg v (F8h, F9h), FM t reg v (array 0's registers 02h and 04h), T0 t, T3 t
# (snd_init's call and return: p5v_t0, p5v_t3 written), SIT t (p5_sit: pcm_front done), TG t, TE t (the load's start and
# end: P5_TG, P5_TE; each also written 0 when the probe clears its RAM: the last one counts), END; the
# dumps DIR/TAG_*.bin and DIR/TAG.wav (soundlog, with the moonsound) as PR5's.
proc p5_log {s} { set f [open $::p5_dir/p5.log a]; puts $f $s; close $f }
proc p5_t {} { format %.3f [machine_info time] }
proc p5_log2 {n} { p5_log "$n [p5_t]" }
proc p5_start {} { file mkdir $::p5_dir; file delete $::p5_dir/ALLDONE; p5_next }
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
    set ::p5_fsel 0
    set ::p5_done 0
    debug set_watchpoint write_mem 0xF242 {} {if {$::wp_last_value} {p5_log "MQ [p5_t] $::wp_last_value"}}
    debug set_watchpoint write_mem 0x3088 {} {p5_log "STEP [p5_t] $::wp_last_value"}
    foreach {a n} {0x300B T0 0x300D T3 0x30B4 SIT 0x0094 TG 0x0096 TE} {
        debug set_watchpoint write_mem $a {} [list p5_log2 $n]
    }
    debug set_watchpoint write_mem 0x309D {} {if {$::wp_last_value == 1 && !$::p5_done} {set ::p5_done 1; p5_log "SUM [p5_t]"; after time 3 p5_end}}
    debug set_watchpoint write_io 0x7E {} {set ::p5_sel $::wp_last_value}
    debug set_watchpoint write_io 0x7F {} {p5_wv}
    debug set_watchpoint write_io 0xC4 {} {set ::p5_fsel $::wp_last_value}
    debug set_watchpoint write_io 0xC5 {} {if {$::p5_fsel == 2 || $::p5_fsel == 4} {p5_log "FM [p5_t] [format %02X $::p5_fsel] [format %02X $::wp_last_value]"}}
    set ::p5_snd 0
    if {[string match -nocase *moonsound* $::p5_mach]} {
        if {[catch {soundlog start $::p5_dir/$::p5_tag.wav} err]} { p5_log "SOUNDLOG $err" } else { set ::p5_snd 1 }
    }
    set ::p5_cap [after time $::p5_sec {if {!$::p5_done} {set ::p5_done 1; p5_log "CAP [p5_t]"; p5_end}}]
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
    catch {after cancel $::p5_cap}
    if {$::p5_snd} { catch {soundlog stop} }
    foreach w [debug list_watchpoints] { catch {debug remove_watchpoint [lindex $w 0]} }
    p5_save txb [debug read_block memory 0x3200 832]
    p5_save var [debug read_block memory 0x3000 512]
    p5_save p5h [debug read_block memory 0x0080 48]
    p5_save fnt [debug read_block memory 0x3900 1024]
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
