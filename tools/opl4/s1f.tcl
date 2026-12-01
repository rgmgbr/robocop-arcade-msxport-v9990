# tools/opl4/s1f.tcl: S1f's runs (openMSX 22, FS-A1GT + gfx9000, overlay mode, a fresh machine each): the proof
# that no tune reaches the PSG or the SCC with an OPL (every tune from mus_q, then the clear's jingle $3B through
# the effects' ring, with the ROM before S1f and after), the course traces (without an OPL, frame-exact against
# main; each OPL's against none), the idle run and the slot placements. Set ::W (the work dir: s1f.rom, main.rom,
# chk/) and ::C (the clone) first, then f_all; chk/done.txt at the end. tools/opl4/s1f.py reads the logs.
# Log lines: frame kind address value pc sp-top (kinds: io = ports A0h/A1h, scc = 9800h-98FFh, pcm = A4h/A5h,
# mq = the CPU's writes to mus_q, req = to the effects' ring, mark = a window's start, fm = the FM's writes).
source $::C/tools/opl4/s1check.tcl
set ::f_wins {1 2 3 4 5 6 7 8 9 10 J}
proc f_log {msg} { set f [open $::W/chk/log.txt a]; puts $f "[format %.1f [machine_info time]] $msg"; close $f }
proc f_fr {} { expr {int([machine_info time] * 60)} }
proc f_top {} { set s [reg sp]; expr {[debug read memory $s] + 256 * [debug read memory [expr {($s + 1) & 0xFFFF}]]} }
proc f_boot {rom ext how} {
    machine Panasonic_FS-A1GT
    ext gfx9000
    switch $how {
        a  { carta $rom -romtype KonamiSCC }
        b  { cartb $rom -romtype KonamiSCC }
        xb { extb slotexpander; carta $rom -romtype KonamiSCC }
        xa { exta slotexpander; set c [lindex [lsort [info commands cart?]] end]; $c $rom -romtype KonamiSCC }
    }
    if {$ext ne ""} { ext $ext }
    reset
    set ::throttle off
}
proc f_watch {f} {
    set ::f_out $f
    set ::f_w {}
    lappend ::f_w [debug set_watchpoint write_io {0xA0 0xA1} {} {puts $::f_out "[f_fr] io $::wp_last_address $::wp_last_value [reg pc] [f_top]"}]
    lappend ::f_w [debug set_watchpoint write_mem {0x9800 0x98FF} {} {puts $::f_out "[f_fr] scc $::wp_last_address $::wp_last_value [reg pc] [f_top]"}]
    lappend ::f_w [debug set_watchpoint write_io {0xA4 0xA5} {} {puts $::f_out "[f_fr] pcm $::wp_last_address $::wp_last_value [reg pc] [f_top]"}]
    lappend ::f_w [debug set_watchpoint write_io {0xC0 0xC7} {} {incr ::f_fm}]
    lappend ::f_w [debug set_watchpoint write_mem 0xF242 {} {puts $::f_out "[f_fr] mq 0 $::wp_last_value [reg pc] 0"}]
    lappend ::f_w [debug set_watchpoint write_mem {0xF2D2 0xF2D9} {} {puts $::f_out "[f_fr] req $::wp_last_address $::wp_last_value [reg pc] 0"}]
}
proc f_unwatch {} { foreach w $::f_w { debug remove_watchpoint $w }; set ::f_w {}; close $::f_out }
# --- the proof: each tune 6.5 s (mus_q), then MQ_STOP and 0.5 s; J: $3B put in the effects' ring
proc f_proof {rom ext tag next {rec 0}} {
    f_log "proof $tag ($ext)"
    f_boot $rom $ext a
    if {$rec} { s1_mute }
    set ::f_nx $next; set ::f_rec $rec; set ::f_recon 0; set ::f_fm 0; set ::f_tag $tag
    f_watch [open $::W/chk/proof_$tag.log w]
    puts $::f_out "# $ext: [machine_info sounddevice]"
    set ::f_q $::f_wins
    after time 9 f_win
}
proc f_win {} {
    if {[llength $::f_q] == 0} {
        puts $::f_out "[f_fr] info 0 [debug read memory 0xF24F] 0 0"
        f_unwatch
        after time 0.1 $::f_nx
        return
    }
    set k [lindex $::f_q 0]; set ::f_q [lrange $::f_q 1 end]
    set ::f_fm 0
    puts $::f_out "[f_fr] mark 0 $k 0 0"
    if {$k eq "J"} {
        if {$::f_rec} { record start -audioonly $::W/chk/jingle_$::f_tag.wav; set ::f_recon 1 }
        set t [debug read memory 0xF2D1]
        debug write memory [expr {0xF2D2 + $t}] 0x3B
        debug write memory 0xF2D1 [expr {($t + 1) & 7}]
    } else {
        debug write memory 0xF242 $k
    }
    after time 6.5 f_wend
}
proc f_wend {} {
    if {$::f_recon} { record stop; set ::f_recon 0 }
    puts $::f_out "[f_fr] fm 0 $::f_fm 0 0"
    debug write memory 0xF242 0xFF
    after time 0.5 f_win
}
# --- a course: space at 6, 8, 10 and 12 s (the game started), 30 s logged (S1e's)
proc f_course {rom ext tag next} {
    f_log "course $tag ($ext)"
    f_boot $rom $ext a
    foreach t {6 8 10 12} { s1_space $t }
    set ::f_fm 0
    f_watch [open $::W/chk/course_$tag.trace w]
    after time 30 [list f_cend $next]
}
proc f_cend {next} { puts $::f_out "[f_fr] fm 0 $::f_fm 0 0"; f_unwatch; after time 0.1 $next }
# --- the idle run: ext moonsound, no keys, 90 s, a sample a second
proc f_rg {n i} { if {[catch {set v [reg $n]}]} { set v [debug read {CPU regs} $i] }; return $v }
proc f_idle {next} {
    f_log "idle"; f_boot $::W/s1f.rom moonsound a; set ::f_sp {}
    for {set t 1} {$t <= 90} {incr t} { after time $t f_idle_s }
    after time 90.5 [list f_idle_end $next]
}
proc f_idle_s {} { lappend ::f_sp [format "%.1f sp=%04X pc=%04X im=%s iff=%s opl_on=%d" [machine_info time] [reg sp] [reg pc] [f_rg im 26] [f_rg iff 27] [debug read memory 0xF24F]] }
proc f_idle_end {next} { set f [open $::W/chk/idle.txt w]; foreach l $::f_sp { puts $f $l }; close $f; after time 0.1 $next }
# --- the slots: the ROM in cartridge slot 2; a slot expander in slot 2; a slot expander in slot 1 with the ROM in a
# subslot (the MoonSound and the GFX9000 are I/O-only devices in openMSX's extensions)
proc f_slot {how tag next} {
    f_log "slot $tag"
    if {[catch {f_boot $::W/s1f.rom moonsound $how} err]} { f_log "slot $tag: $err" }
    set ::f_fm 0
    set ::f_sw [debug set_watchpoint write_io {0xC4 0xC7} {} {incr ::f_fm}]
    after time 9 [list f_slot2 $tag $next]
}
proc f_slot2 {tag next} {
    set f [open $::W/chk/slot_$tag.txt w]
    puts $f "opl_on [debug read memory 0xF24F]; FM writes by 9 s: $::f_fm"
    catch {puts $f [slotmap]}
    close $f
    set ::f_fm 0
    debug write memory 0xF242 1
    after time 3 [list f_slot3 $tag $next]
}
proc f_slot3 {tag next} {
    set f [open $::W/chk/slot_$tag.txt a]; puts $f "FM writes in 3 s of mus_q 1: $::f_fm"; close $f
    debug remove_watchpoint $::f_sw
    after time 0.1 $next
}
proc f_all {} { f_proof $::W/main.rom moonsound m_moon f_a2 }
proc f_a2 {} { f_proof $::W/main.rom OPL3Cartridge_Moonsound_compatible m_opl3m f_a3 }
proc f_a3 {} { f_proof $::W/main.rom OPL3Cartridge m_opl3c f_a4 }
proc f_a4 {} { f_proof $::W/s1f.rom moonsound f_moon f_a5 1 }
proc f_a5 {} { f_proof $::W/s1f.rom OPL3Cartridge_Moonsound_compatible f_opl3m f_a6 }
proc f_a6 {} { f_proof $::W/s1f.rom OPL3Cartridge f_opl3c f_a7 }
proc f_a7 {} { f_course $::W/main.rom "" main f_a8 }
proc f_a8 {} { f_course $::W/s1f.rom "" none f_a9 }
proc f_a9 {} { f_course $::W/s1f.rom moonsound moon f_a10 }
proc f_a10 {} { f_course $::W/s1f.rom OPL3Cartridge_Moonsound_compatible opl3m f_a11 }
proc f_a11 {} { f_course $::W/s1f.rom OPL3Cartridge opl3c f_a12 }
proc f_a12 {} { f_idle f_a13 }
proc f_a13 {} { f_slot b romb f_a14 }
proc f_a14 {} { f_slot xb expb f_a15 }
proc f_a15 {} { f_slot xa expa f_end }
proc f_end {} { f_log "done"; set f [open $::W/chk/done.txt w]; close $f }
