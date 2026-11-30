# tools/opl4/s1d.tcl: S1d's checks in a headless openMSX (MSX-AI's msx_local_cmd: `source` tools/opl4/s1check.tcl
# and this, set ::s1d_rom, ::s1d_main (the reference ROM without S1d) and ::s1d_dir, then `s1d_all`; done.txt in
# ::s1d_dir at the end). Stages, each on a fresh machine (s1_boot: FS-A1GT + gfx9000):
#   1. `ext moonsound`: tunes $3C, $31, $32, $3D and $33 asked through mus_q (msx/ram.inc SNDR+2) from 9 s after
#      power-on, each recorded alone (every device but the OPL's at volume 0): DIR/moon_<tune>.wav;
#   2. the OPL3 cartridge, the same but $33: DIR/opl3_<tune>.wav;
#   3. no OPL: s1check.tcl's s1_trace (PSG and SCC writes with their frames, space at 6/8/10/12 s, 30 s) of the
#      reference ROM and of this one: DIR/main.trace, DIR/s1d.trace.
set ::s1d_l1 {{4 5 c3c} {5 15 c31} {3 13 c32} {10 31 c3d} {1 13 c33}}
set ::s1d_l2 {{4 5 c3c} {5 15 c31} {3 13 c32} {10 31 c3d}}
proc s1d_tunes {ext tag list next} {
    s1_boot $::s1d_rom $ext
    s1_mute
    set ::s1d_q $list
    set ::s1d_tag $tag
    set ::s1d_nx $next
    after time 9 s1d_one
}
proc s1d_one {} {
    if {[llength $::s1d_q] == 0} {
        after time 0.1 $::s1d_nx
        return
    }
    lassign [lindex $::s1d_q 0] q secs name
    set ::s1d_q [lrange $::s1d_q 1 end]
    set ::mute false
    record start -audioonly [file join $::s1d_dir "${::s1d_tag}_${name}.wav"]
    debug write memory 0xF242 $q
    after time $secs {record stop; s1d_one}
}
proc s1d_all {} { s1d_tunes moonsound moon $::s1d_l1 s1d_st2 }
proc s1d_st2 {} { s1d_tunes [lsearch -inline [openmsx_info extensions] *OPL3*] opl3 $::s1d_l2 s1d_st3 }
proc s1d_st3 {} { s1_boot $::s1d_main {}; s1_trace $::s1d_dir main 30; after time 31 s1d_st4 }
proc s1d_st4 {} { s1_boot $::s1d_rom {}; s1_trace $::s1d_dir s1d 30; after time 31 s1d_end }
proc s1d_end {} { set f [open [file join $::s1d_dir done.txt] w]; close $f }
# The same in game play (s1d_game2): at the title the game's own requests (its attract sequence) can replace a tune
# asked at 9 s, so here space is pressed at 6/8/10/12 s (map 1 starts) and the tunes are asked from 20 s on, the
# wave part muted as well (the thugs' cries): DIR/moon2_<tune>.wav, DIR/opl32_<tune>.wav.
proc s1d_tunes2 {ext tag list next} {
    s1_boot $::s1d_rom $ext
    s1_mute
    foreach d [machine_info sounddevice] { if {[string match -nocase "*wave*" $d]} { set "::${d}_volume" 0 } }
    foreach t {6 8 10 12} { s1_space $t }
    set ::s1d_q $list
    set ::s1d_tag $tag
    set ::s1d_nx $next
    after time 20 s1d_one
}
proc s1d_game2 {} { s1d_tunes2 moonsound moon2 {{4 5 c3c} {5 15 c31}} s1d_g2b }
proc s1d_g2b {} { s1d_tunes2 [lsearch -inline [openmsx_info extensions] *OPL3*] opl32 $::s1d_l2 s1d_end }
