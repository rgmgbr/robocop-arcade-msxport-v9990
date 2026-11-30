# tools/opl4/s1check.tcl: S1ab's checks in a headless openMSX (MSX-AI's msx_local_cmd: `source` it, then
# call one proc; each runs on emulated time with `after time` and sets ::s1_done when over).
#   s1_boot ROM EXT       a fresh Panasonic FS-A1GT (power-on RAM) with the gfx9000, EXT ("" none,
#                         moonsound, OPL3Cartridge_Moonsound_compatible) and ROM (Konami SCC) in slot 1
#   s1_music DIR TAG      the game started (space every 2 s until it asks for map 1's tune), then map 1's $33
#                         recorded 13 s (DIR/TAG_33.wav), then $38 (mus_q 2) 13 s (DIR/TAG_38.wav); every
#                         sound device but the OPL's at volume 0 (the effects are the SCC's and the PSG's)
#   s1_trace DIR TAG SECS the PSG's (ports A0h/A1h) and the SCC's (9800h-98FFh) writes, with their frame,
#                         over the same course: space pressed at 6, 8, 10 and 12 s, then none (DIR/TAG.trace)
set ::s1_mq 0xF242
set ::s1_poke 0
proc s1_boot {rom ext} {
    machine Panasonic_FS-A1GT
    ext gfx9000
    if {$ext ne ""} { ext $ext }
    carta $rom -romtype KonamiSCC
    reset
    set ::throttle off
    set ::s1_done 0
}
proc s1_mute {} {
    foreach d [machine_info sounddevice] {
        if {![string match -nocase "*moon*" $d] && ![string match -nocase "*opl*" $d]} {
            set "::${d}_volume" 0
        }
    }
}
proc s1_space {t} {
    after time $t {keymatrixdown 8 1}
    after time [expr {$t + 0.15}] {keymatrixup 8 1}
}
proc s1_press {} {
    if {$::s1_st == 0} { keymatrixdown 8 1; after time 0.15 {keymatrixup 8 1} }
}
proc s1_music {dir tag} {
    s1_mute
    set ::s1_dir $dir
    set ::s1_tag $tag
    set ::s1_st 0
    for {set t 3} {$t < 100} {incr t} { after time $t {s1_press} }
    set ::s1_wp [debug set_watchpoint write_mem $::s1_mq {} {s1_mqw}]
    after time 100 {if {$::s1_st == 0} {set ::s1_poke 1; debug write memory $::s1_mq 1}}
    after time 160 {set ::s1_done 2}
}
proc s1_mqw {} {
    if {$::s1_st == 0 && $::wp_last_value == 1} {
        set ::s1_st 1
        keymatrixup 8 1
        record start -audioonly [file join $::s1_dir "${::s1_tag}_33.wav"]
        after time 13 {s1_m38}
    }
}
proc s1_m38 {} {
    record stop
    debug remove_watchpoint $::s1_wp
    record start -audioonly [file join $::s1_dir "${::s1_tag}_38.wav"]
    debug write memory $::s1_mq 2
    after time 13 {record stop; set ::s1_done 1}
}
proc s1_trace {dir tag secs} {
    set ::s1_f [open [file join $dir "${tag}.trace"] w]
    foreach t {6 8 10 12} { s1_space $t }
    set ::s1_w1 [debug set_watchpoint write_io {0xA0 0xA1} {} {puts $::s1_f "[expr {int([machine_info time] * 60)}] io $::wp_last_address $::wp_last_value"}]
    set ::s1_w2 [debug set_watchpoint write_mem {0x9800 0x98FF} {} {puts $::s1_f "[expr {int([machine_info time] * 60)}] scc $::wp_last_address $::wp_last_value"}]
    after time $secs {debug remove_watchpoint $::s1_w1; debug remove_watchpoint $::s1_w2; close $::s1_f; set ::s1_done 1}
}
