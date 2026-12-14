# tools/v9k/m2hs/m2hs_probe.tcl (m2hs, 2026-12-14): map 2's HUD call at round 2 (msx/v9k/v9text.asm m2_hud: block A,
# the score's 100,000s and 10,000s; block B, HI's 1,000,000s and 100,000s) after D4's start (the 2 key held at
# x_game_init: fl_d4s, fl_hook) or after m2a's lab start (st_carry+5 written at x_game_init, as m2c's courses CLR,
# CLS, QUI, QUS ... start round 2), and the score's 10,000 (or 100,000) crossing.
#   source tools/v9k/m2hs/m2hs_probe.tcl
#   m2hs_go ROM PRE MODE OUT SEED END    PRE: the build's prefix (PRE.far2/.far30/.far31/.far34 labels and bins);
#                                        MODE d4 | lab; END: the emulated seconds
# A fresh Panasonic_FS-A1GT + gfx9000, random power-on RAM (SEED: rg_ram_random), unthrottled, the shooting walk
# (::fxkeys, tools/openmsx_walk.tcl). At x_game_init's first entry after 10 s (FAR2 at A000h: its first bytes as in
# PRE.far2.bin): d4 holds the 2 key (keyboard row 0, bit 2) for 1 s, lab writes st_carry+5 = 2 (m2a_watch.tcl's
# lab2). At round 2's tick ::m2hs_poke (default 250) the score is set to ::m2hs_set (4 BCD bytes, default 00 00 99 00:
# 9,900), so that its next points cross 10,000 (with 00 09 99 00 they cross 100,000, where HI follows the score).
# OUT/m2hs.txt:
#   "G t MODE"                          x_game_init's entry (the round's set-up)
#   "H n t tick hudc BANK ADDR"         v9h_hud's calls (FAR30 at A000h): the first, then every 250th, with V9P_HUDC's
#                                       bank and address as v9_pic holds them (page 0 on the renderer's RAM)
#   "M n t tick"                        m2_hud's calls (FAR34 at A000h): the first, then every 250th
#   "S t tick pc PC score S0 S1 S2 S3 m2hs M0 M1"   a write to M2H_S (0EC2h-0EC3h) from code at A000h-BFFFh
#   "P tick t score .. m2hs .. hudp1 .. hudp2 .. g5-g10 .."   at v9h_hud's entry, once each 50 ticks of round 2: the
#                                       score, M2H_S, the partners' phases, HUDG row 3's columns 5-10 (the glyphs),
#                                       row 2's 13-16 (HI's 10,000,000s to 10,000s)
#   "C tick t score .."                 the crossing: the first tick after the poke with the score's second byte changed
#   "D tick PREFIX"                     a V9990 dump (rg_dump9) at the ticks ::m2hs_dumps and 40 ticks after the crossing
set ::M2HS_DIR [file dirname [file normalize [info script]]]
source [file join $::M2HS_DIR .. v9run.tcl]

proc m2hs_put {line} {
    set f [open [file join $::m2hs_out m2hs.txt] a]
    puts $f $line
    close $f
}
proc m2hs_lab {pre ext name} {
    set f [open $pre.$ext.labels r]
    set d [read $f]
    close $f
    if {![regexp -line "^${name}:\\s+equ\\s+\\\$(\[0-9a-fA-F\]+)" $d -> hex]} { error "m2hs: $name not in $pre.$ext.labels" }
    return [expr {"0x$hex"}]
}
proc m2hs_sig {pre ext addr} {
    # the condition that the bank whose bin is PRE.EXT.bin is at A000h: its 4 bytes at ADDR
    set f [open $pre.$ext.bin rb]
    fconfigure $f -translation binary
    seek $f [expr {$addr - 0xA000}]
    binary scan [read $f 4] cu4 b
    close $f
    set c {}
    for {set i 0} {$i < 4} {incr i} { lappend c "\[peek [expr {$addr + $i}]\] == [lindex $b $i]" }
    return [join $c " && "]
}
proc m2hs_go {rom pre mode out seed end} {
    catch {foreach {n i} [debug breakpoint list] { debug breakpoint remove $n }}
    catch {foreach {n i} [debug watchpoint list] { debug watchpoint remove $n }}
    file mkdir $out
    foreach f [glob -nocomplain -directory $out m2hs.txt d*.v9* done] { file delete $f }
    set ::m2hs_out $out
    set ::m2hs_mode $mode
    set ::m2hs_end $end
    if {![info exists ::m2hs_poke]} { set ::m2hs_poke 250 }
    if {![info exists ::m2hs_dumps]} { set ::m2hs_dumps {240 600} }
    if {![info exists ::m2hs_set]} { set ::m2hs_set {0 0 0x99 0} }
    set ::m2hs_g 0
    set ::m2hs_nt 0
    set ::m2hs_nh 0
    set ::m2hs_nm 0
    set ::m2hs_lastp -1
    set ::m2hs_cross -1
    set ::m2hs_gi [m2hs_lab $pre far2 x_game_init]
    set ::m2hs_gic [m2hs_sig $pre far2 $::m2hs_gi]
    set ::m2hs_sc [m2hs_lab $pre far2 st_carry]
    set ::m2hs_hud [m2hs_lab $pre far34 m2_hud]
    set ::m2hs_hudc [m2hs_sig $pre far34 $::m2hs_hud]
    set ::m2hs_v9h [m2hs_lab $pre far30 v9h_hud]
    set ::m2hs_v9hc [m2hs_sig $pre far30 $::m2hs_v9h]
    set ::m2hs_score [m2hs_lab $pre far30 score]
    set ::m2hs_hudp [m2hs_lab $pre far30 HUDP]
    set ::m2hs_hudg [m2hs_lab $pre far30 HUDG]
    set ::m2hs_s [m2hs_lab $pre far34 M2H_S]
    set ::m2hs_tk [m2hs_lab $pre far31 tk_go]
    set ::m2hs_vpc [m2hs_lab $pre far34 V9P_HUDC]
    rg_fresh Panasonic_FS-A1GT+gfx9000 $rom [list m2hs_start $seed $end]
}
proc m2hs_start {seed end} {
    rg_ram_random $seed
    rg_keys $::fxkeys
    debug set_bp $::m2hs_tk {} m2hs_tick
    after time 10.0 m2hs_arm
    after time $end m2hs_fin
}
proc m2hs_arm {} {
    set ::m2hs_gbp [debug set_bp $::m2hs_gi $::m2hs_gic m2hs_gihit]
}
proc m2hs_gihit {} {
    debug remove_bp $::m2hs_gbp
    if {$::m2hs_mode eq "lab"} {
        poke [expr {$::m2hs_sc + 5}] 2
    } else {
        keymatrixdown 0 0x04
        after time 1.0 {keymatrixup 0 0x04}
    }
    set ::m2hs_g 1
    m2hs_put [format "G %.4f %s" [machine_info time] $::m2hs_mode]
    debug set_bp $::m2hs_v9h $::m2hs_v9hc m2hs_v9hhit
    debug set_bp $::m2hs_hud $::m2hs_hudc m2hs_hudhit
    debug set_watchpoint write_mem [list $::m2hs_s [expr {$::m2hs_s + 1}]] {[reg pc] >= 0xA000 && [reg pc] < 0xC000} m2hs_shit
}
proc m2hs_tick {} {
    if {!$::m2hs_g} return
    incr ::m2hs_nt
    if {$::m2hs_nt == $::m2hs_poke} {
        set a $::m2hs_score
        for {set i 0} {$i < 4} {incr i} { poke [expr {$a + $i}] [lindex $::m2hs_set $i] }
        m2hs_put [format "Z %d %.4f score set to %s" $::m2hs_nt [machine_info time] [m2hs_bytes $a 4]]
    }
    if {$::m2hs_cross < 0 && $::m2hs_nt > $::m2hs_poke && [peek [expr {$::m2hs_score + 1}]] != [lindex $::m2hs_set 1]} {
        set ::m2hs_cross [expr {$::m2hs_nt + 40}]
        m2hs_put [format "C %d %.4f score %s" $::m2hs_nt [machine_info time] [m2hs_bytes $::m2hs_score 4]]
    }
    if {[lsearch -exact $::m2hs_dumps $::m2hs_nt] >= 0 || $::m2hs_nt == $::m2hs_cross} {
        set p [file join $::m2hs_out [format d%05d $::m2hs_nt]]
        rg_dump9 $p - $::m2hs_nt
        m2hs_put [format "D %d %s" $::m2hs_nt $p]
    }
}
proc m2hs_bytes {a n} {
    set l {}
    for {set i 0} {$i < $n} {incr i} { lappend l [format %02X [peek [expr {$a + $i}]]] }
    return [join $l " "]
}
proc m2hs_v9hhit {} {
    incr ::m2hs_nh
    if {$::m2hs_nh == 1 || $::m2hs_nh % 250 == 0} {
        m2hs_put [format "H %d %.4f %d hudc %02X %04X" $::m2hs_nh [machine_info time] $::m2hs_nt \
            [peek [expr {$::m2hs_vpc + 1}]] [peek16 [expr {$::m2hs_vpc + 3}]]]
    }
    set b [expr {$::m2hs_nt / 50}]
    if {$b != $::m2hs_lastp} {
        set ::m2hs_lastp $b
        m2hs_put [format "P %d %.4f score %s m2hs %s hudp1 %d hudp2 %d g5-g10 %s hi13-16 %s" $::m2hs_nt \
            [machine_info time] [m2hs_bytes $::m2hs_score 4] [m2hs_bytes $::m2hs_s 2] [peek [expr {$::m2hs_hudp + 1}]] \
            [peek [expr {$::m2hs_hudp + 2}]] [m2hs_bytes [expr {$::m2hs_hudg + 32 + 5}] 6] \
            [m2hs_bytes [expr {$::m2hs_hudg + 13}] 4]]
    }
}
proc m2hs_hudhit {} {
    incr ::m2hs_nm
    if {$::m2hs_nm == 1 || $::m2hs_nm % 250 == 0} {
        m2hs_put [format "M %d %.4f %d" $::m2hs_nm [machine_info time] $::m2hs_nt]
    }
}
proc m2hs_shit {} {
    m2hs_put [format "S %.4f %d pc %04X score %s m2hs %s" [machine_info time] $::m2hs_nt [reg pc] \
        [m2hs_bytes $::m2hs_score 4] [m2hs_bytes $::m2hs_s 2]]
}
proc m2hs_fin {} {
    m2hs_put [format "E %.4f ticks %d v9h_hud %d m2_hud %d" [machine_info time] $::m2hs_nt $::m2hs_nh $::m2hs_nm]
    set ::pause on
    set f [open [file join $::m2hs_out done] w]
    close $f
}
