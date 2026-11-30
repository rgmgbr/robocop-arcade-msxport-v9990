# tools/opl4/s1c.tcl: S1c's checks in a headless openMSX (MSX-AI's msx_local_cmd: `source` tools/opl4/s1check.tcl
# first, then this, then call s1_boot and one proc; each runs on emulated time and sets ::s1_done when over).
#   s1c_oki DIR TAG GAPS  the game started as s1_music does (space every second until it asks for map 1's tune);
#                         then each OKI command $3E-$4F written alone into the effects' ring (msx/isr.asm sfx's
#                         way), GAPS[k] seconds apart, then $3F and $48 in one VBL (the arcade's pair); every sound
#                         device but the MoonSound's wave part at volume 0. DIR/TAG_oki.wav, and DIR/TAG_oki.txt:
#                         each command's time from the recording's start ("put"), the game's own ring writes
#                         ("game", the ring's address and the command)
set ::s1c_q 0xF2D0
proc s1c_mute {} {
    foreach d [machine_info sounddevice] {
        if {![string match -nocase "*wave*" $d]} { set "::${d}_volume" 0 }
    }
}
proc s1c_put {cmds} {
    set t [debug read memory [expr {$::s1c_q + 1}]]
    set out {}
    foreach c $cmds {
        debug write memory [expr {$::s1c_q + 2 + $t}] $c
        set t [expr {($t + 1) & 7}]
        lappend out [expr {$c}]
    }
    debug write memory [expr {$::s1c_q + 1}] $t
    puts $::s1c_f "[format %.4f [expr {[machine_info time] - $::s1c_t0}]] put $out"
}
proc s1c_oki {dir tag gaps} {
    s1c_mute
    set ::s1_dir $dir
    set ::s1_tag $tag
    set ::s1c_gaps $gaps
    set ::s1c_f [open [file join $dir "${tag}_oki.txt"] w]
    puts $::s1c_f "# devices: [machine_info sounddevice]"
    set ::s1_st 0
    for {set t 3} {$t < 100} {incr t} { after time $t {s1_press} }
    set ::s1_wp [debug set_watchpoint write_mem $::s1_mq {} {s1c_mqw}]
    after time 160 {if {$::s1_done == 0} {set ::s1_done 2}}
}
proc s1c_mqw {} {
    if {$::s1_st == 0 && $::wp_last_value == 1} {
        set ::s1_st 1
        keymatrixup 8 1
        debug remove_watchpoint $::s1_wp
        set ::s1c_t0 [machine_info time]
        record start -audioonly [file join $::s1_dir "${::s1_tag}_oki.wav"]
        set ::s1c_w [debug set_watchpoint write_mem {0xF2D2 0xF2D9} {} {puts $::s1c_f "[format %.4f [expr {[machine_info time] - $::s1c_t0}]] game $::wp_last_address $::wp_last_value"}]
        set t 3.0               ;# (map 1's first thugs ask for their cries in the first 1.3 s)
        set c 0x3E
        foreach g $::s1c_gaps {
            after time $t [list s1c_put [list $c]]
            set t [expr {$t + $g}]
            incr c
        }
        after time $t {s1c_put {0x3F 0x48}}
        after time [expr {$t + 1.5}] {s1c_end}
    }
}
proc s1c_end {} {
    record stop
    debug remove_watchpoint $::s1c_w
    close $::s1c_f
    set ::s1_done 1
}
