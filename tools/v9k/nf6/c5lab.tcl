# tools/v9k/nf6/c5lab.tcl (nf6, 2026-12-19): the crane's fight (round 5, the code's map 3) alone, without the 2 minutes of the way to it: nf2's pilot of
# the round (tools/v9k/nf2/r5pilot.tcl: the hook, the log, the courses) with more modes and one more line a tick. A ::bn_hook of tools/v9k/bn2/bn2.tcl.
#
# ::r5_mode as there, or
#   fight      he is put on the roof at once (his place, the camera, the spawner past its last record; then a death by energy 0, so that the new
#              life's set-up draws everything there), walks to x 1675, stands still till the crane is made, then plays the keys of a MAME run
#              (::r5_tab: tools/v9k/nf6/c5tab.py's table) from its crane's tick on, his energy filled up as MAME's pilot did
#   roof LEGS  the same jump, then the pilot's legs in ::c5_legs (r5l_fight: he shoots the cab; r5l_stand N; r5l_die ...)
#   sync       the whole round by MAME's keys (nf5's mode, as tools/v9k/nf5/r5p5.tcl has it), his place put to MAME's up to the crane
# ::c5_off     MAME's tick for the port's tick n is n + T0 + ::c5_off, n counted from the crane's making (default 0)
# ::c5_keep    1: his energy filled up behind each "C" line, so that the line shows a tick's loss (::r5_fill 0 with it; default 0)
# ::c5_rec     the records the jump leaves to the spawner from this one on (default 117: nobody comes)
# ::c5_jx      where the jump puts him (default 1640: past the drums of x 1554-1590)
# ::c5_x       his x at the crane's making (default 1675, every run's of nf1)
# ::c5_hp      {N V}: the cab's energy put to V behind the Nth line from the crane's making, as nf1's Lua did in n5x ({437 1})
# ::c5_alive   1: the energy of whoever walks on the roof put to 9 behind each line (from the camera's x 1200 on), as nf1's walk crowd2 did in
#              n5y: nobody there dies of touching him, and the hostage, her taker and a thrower live through the whole fight; 2: till the crane
#              is made (n5z, n5f)
# ::c5_weak    {N TYPE V}: the energy of everybody of TYPE put to V behind the Nth line from the crane's making, ::c5_alive ended (n5f, n5z: the taker)
# ::c5_nogate  1: the crowd's gate lets everybody in at once, as the arcade (msx/v9k/v9gate5.asm W5_OFF): for the runs beside MAME's
# ::c5_every   the V9990's frames of every Nth picture from the boss point on alone (::j4_every of tools/v9k/jy4/j4run.tcl: 0 until then)
# ::c5_nodrum  1: the drums at x 1540-1600 never come (n5q's player had shot them on his way)
# Adds to OUT/r5_log.txt from the boss point on, a tick a line, the state after the tick before (n: as the pilot's "T" lines):
#   "C n edph cqt age on x vx st hp fl  bon ang spd r bx by  opon optype opx opy opact opframe opdead  rx ry st aim energy bhp bon_  dt knock kfrom cool bcool
#    2a 2b nex nproj score"
#   "S n code"  the sounds (the pilot's)
foreach {v d} {c5_off 0 c5_rec 117 c5_jx 1640 c5_x 1675 c5_legs {r5l_fight} c5_pre {}} { if {![info exists ::$v]} { set ::$v $d } }
foreach {v d} {r5_objs 0 c5_keep 0 c5_hp {} c5_nodrum 0 c5_alive 0 c5_weak {} c5_every 0 c5_nogate 0} { if {![info exists ::$v]} { set ::$v $d } }
source [file join [file dirname [file normalize [info script]]] .. nf2 r5pilot.tcl]
for {set i 0} {$i < $::rg_label(XS_N5)} {incr i} { set a [expr {$::rg_label(XS_B5) + $i * $::r5_sl}]; lappend ::r5_blk C[expr {23 + $i}] $a $a }
set ::c5_n0 -1
proc c5_po {a v} {                              ;# (as r5_pk reads: the second run of slots lies in the page that page 0 shows inside a tick alone)
    if {$a < 0x100 && [info exists ::r5_ti]} {
        set g [expr {$::rg_label(tk_go) + 1}]
        if {[peek $g] + 256 * [peek [expr {$g + 1}]] == $::r5_ti} { debug write {Main RAM} [expr {15 * 16384 + $a}] $v; return }
    }
    poke $a $v
}
proc c5_crowd {types v} {                       ;# the energy of the living of TYPES (not the crane's operator, who has his own block)
    foreach {k on a} $::r5_blk {
        if {![r5_pk $on]} continue
        set t [r5_pk [expr {$a + $::r5_o(type)}]]
        if {$t in $types && ![r5_pk [expr {$a + $::r5_o(dead)}]]} { c5_po [expr {$a + $::r5_o(hp)}] $v }
    }
}
proc r5l_jump {t} {                             ;# on the roof at once, by a death of no life lost
    upvar #0 ::r5_st s
    upvar #0 ::r5_v v
    if {$::r5_n == $::r5_legt} {
        foreach {a w} [list rx $::c5_jx ry 480 cam_x [expr {$::c5_jx - 128 - 256}] cam_y 256] {
            poke $::rg_label($a) [expr {$w & 255}]
            poke [expr {$::rg_label($a) + 1}] [expr {$w >> 8}]
        }
        foreach a {cam_rem cam_step cam_yrem cam_ystep} { poke $::rg_label($a) 0 }
        if {$::c5_nodrum} {                     ;# (msx/ram.inc SDR_OBJ: 16 bytes an object, its x at + 5)
            for {set i 0} {$i < 24} {incr i} {
                set a [expr {0xC960 + 16 * $i + 5}]
                set x [r5_w $a]
                if {$x >= 1540 && $x <= 1600} { poke $a 0x2C; poke [expr {$a + 1}] 1; r5_put "Q $::r5_n drum $i at $x sent away" }
            }
        }
        poke $::rg_label(sp_idx) $::c5_rec
        poke $::rg_label(lives) [expr {[r5_b lives] + 1}]
        poke $::rg_label(r_energy) 0
        set ::r5_keep 0
        r5_put "Q $::r5_n jump"
        return -
    }
    if {$s(st) == 6} { set v(died) $::r5_n; return - }
    if {$v(died) eq ""} { poke $::rg_label(r_energy) 0; return - }
    if {$s(st) != 0} { return - }
    set v(died) ""
    set ::r5_keep $::r5_fill
    if {!$::c5_nodrum} { poke $::rg_label(W5_SD) 11 }   ;# (the drum at 1568, the twelfth of the arcade's list, which the jump passed by: it comes now)
    debug write_block {Sunrise GFX9000 VRAM} 0x7C000 [string repeat \0 8192]     ;# (layer A's names: the flights of the street, which the jump left; on the way they go as the camera passes)
    r5_put "Q $::r5_n on the roof $s(x) $s(y) cam $s(cx) $s(cy) t [format %.3f [machine_info time]]"
    return ""
}
proc r5l_mame {t} {                             ;# MAME's keys from the crane's tick on
    upvar #0 ::r5_st s
    if {$s(ed) < 2} { return - }
    if {$::c5_n0 < 0} { set ::c5_n0 $::r5_n; r5_put "Q $::r5_n crane at MAME's $::r5_t0" }
    set i [expr {$::r5_n - $::c5_n0 + $::r5_t0 + $::c5_off + 1}]
    if {$i >= [llength $::r5_sk]} { return "" }
    return [lindex $::r5_sk $i]
}
proc r5l_mkx {t x} {                            ;# to x from the left, then still till the crane is made
    upvar #0 ::r5_st s
    if {$s(ed) >= 2} { return "" }
    if {$s(st) != 0} { return - }
    if {$s(x) < $x - 1} { return R }
    if {$s(x) > $x + 1} { return L }
    if {$s(aim) >= 4} { return R }
    if {$s(x) != $x} { poke $::rg_label(rx) [expr {$x & 255}]; poke [expr {$::rg_label(rx) + 1}] [expr {$x >> 8}] }
    poke $::rg_label(r_invul) 0                 ;# (the jump's new life: its ticks without losses end here)
    poke $::rg_label(rx_f) [expr {[info exists ::r5_xf] ? $::r5_xf : 0}]
    return -
}
proc r5l_sync {t} {                             ;# (step nf5's, tools/v9k/nf5/r5p5.tcl) a MAME run's keys from the round's first tick; his place MAME's up to the crane
    upvar #0 ::r5_st s
    if {$s(ed) >= 2} { return "" }
    set i [expr {$::r5_n + 1}]
    if {$i >= [llength $::r5_sk]} { return "" }
    set st [lindex $::r5_sst [expr {$i - 1}]]
    if {$s(st) == 0 && $st == 0} {
        foreach {a v} [list rx [lindex $::r5_sx [expr {$i - 1}]] ry [lindex $::r5_sy [expr {$i - 1}]]] {
            if {[r5_wl $a] != $v} { poke $::rg_label($a) [expr {$v & 255}]; poke [expr {$::rg_label($a) + 1}] [expr {($v >> 8) & 255}] }
        }
    }
    return [lindex $::r5_sk $i]
}
set ::r5_walks(fight) [list {r5l_jump} [list r5l_mkx $::c5_x] {r5l_mame}]
set ::r5_walks(sync) {{r5l_sync} {r5l_mame}}
set ::r5_walks(roof) [concat {{r5l_jump}} $::c5_legs]
if {[info exists ::r5_tab]} { source $::r5_tab }
proc c5_s {v} { expr {$v > 32767 ? $v - 65536 : $v} }
catch { rename r5_lineout0 {} }
rename r5_lineout r5_lineout0
proc r5_lineout {n k} {
    r5_lineout0 $n $k
    upvar #0 ::r5_st s
    if {$::c5_nogate} { poke $::rg_label(W5_OFF) 1 }
    if {$::c5_weak ne {} && $::c5_n0 > 0 && $n - $::c5_n0 == [lindex $::c5_weak 0]} { set ::c5_alive 0; c5_crowd [lindex $::c5_weak 1] [lindex $::c5_weak 2]; r5_put "Q $n weakened $::c5_weak" }
    if {$::c5_alive && $s(cx) >= 1200 && ($::c5_alive == 1 || $s(ed) < 2)} { c5_crowd {1 2 43 29 15 9 3} 9 }
    if {$s(ed) < 1} return
    if {$::c5_every} { set ::j4_every $::c5_every }
    set v $::r5_vn
    set a [expr {$v + 260}]
    set nex 0
    for {set i 0} {$i < 8} {incr i} { if {[peek [expr {$::rg_label(EX5) + 8 * $i}]]} { incr nex } }
    for {set i 0} {$i < 2} {incr i} { set b [expr {$::rg_label(sl_blk) + $i * $::r5_sl}]; if {[peek $b] && [peek [expr {$b + $::r5_o(type)}]] == 14} { incr nex } }
    set np 0
    for {set i 0} {$i < $::rg_label(EB_N)} {incr i} { if {[peek [expr {$::rg_label(eb_tab) + $::rg_label(EB_LEN) * $i}]]} { incr np } }
    r5_put [format "C %d %d %d %d %d %d %d %d %d %d  %d %d %d %d %d %d  %d %d %d %d %d %d %d  %d %d %d %d %d %d %d  %d %d %d %d %d %d %d %d %d %02x%02x%02x%02x" $n $s(ed) [r5_wl ED_PH 3] \
        [r5_w [expr {$v + 11}]] [peek $v] [r5_w [expr {$v + 2}]] [c5_s [r5_w [expr {$v + 4}]]] [peek [expr {$v + 6}]] [peek [expr {$v + 13}]] [peek [expr {$v + 14}]] \
        [peek [expr {$v + 20}]] [r5_w [expr {$v + 21}]] [c5_s [r5_w [expr {$v + 23}]]] [peek [expr {$v + 25}]] [r5_w [expr {$v + 30}]] [r5_w [expr {$v + 32}]] \
        [peek $a] [peek [expr {$a + $::r5_o(type)}]] [r5_w [expr {$a + $::r5_o(x)}]] [r5_w [expr {$a + $::r5_o(y)}]] [peek [expr {$a + $::r5_o(act)}]] [peek [expr {$a + $::r5_o(frame)}]] \
        [peek [expr {$a + $::r5_o(dead)}]] $s(x) $s(y) $s(st) $s(aim) [r5_b r_energy] [r5_b b_hp] [r5_b b_on] [r5_w [expr {$v + 17}]] [r5_b r_knock] [r5_wl r_kfrom] \
        [peek [expr {$v + 15}]] [peek [expr {$v + 16}]] [peek [expr {$v + 36}]] [peek [expr {$v + 37}]] $nex $np [r5_b score] [r5_b score 1] [r5_b score 2] [r5_b score 3]]
    if {$::c5_hp ne {} && $::c5_n0 > 0 && $n - $::c5_n0 == [lindex $::c5_hp 0]} { poke [expr {$v + 13}] [lindex $::c5_hp 1]; r5_put "Q $n the cab's energy put to [lindex $::c5_hp 1]" }
    if {$::c5_keep} { poke $::rg_label(r_energy) [r5_b r_emax] }     ;# (as MAME's pilot filled it: after a tick's loss was seen)
}
proc c5_sth {} {                                ;# (::c5_dbg 1) every test of a shot at the crane: the box, the shot, its result by the next line's state
    if {![info exists ::r5_f] || [r5_b ED_PH] < 2} return
    set ix [reg ix]
    set b $::rg_label(bx_b)
    r5_put "V $::r5_n [peek $ix] [r5_w [expr {$ix + 2}]] [r5_w [expr {$ix + 5}]] box [r5_w $b] [r5_w [expr {$b + 2}]] [peek [expr {$b + 4}]] [peek [expr {$b + 5}]]"
}
proc c5_fist {} {                               ;# (::c5_dbg 1) the fist at the cab: his flags, his state, the two boxes, their touch (B)
    if {![info exists ::r5_f] || [r5_b ED_PH] < 2} return
    set a $::rg_label(bx_a)
    set b $::rg_label(bx_b)
    r5_put [format "F %d f236 %02x st %d close %d new %02x b %d his %d %d %d %d cab %d %d %d %d" $::r5_n [r5_b r_f236] [r5_b r_state] [r5_b close_any] [r5_b joy_new] [reg b] \
        [r5_w $a] [r5_w [expr {$a + 2}]] [peek [expr {$a + 4}]] [peek [expr {$a + 5}]] [r5_w $b] [r5_w [expr {$b + 2}]] [peek [expr {$b + 4}]] [peek [expr {$b + 5}]]]
}
if {[info exists ::c5_dbg] && $::c5_dbg} {
    debug set_bp $::rg_label(sth1) {} c5_sth
    set c5_lf [open $::bn_n.far25.labels]       ;# (the crane's own bank: 62017 = F241h holds the bank at A000h)
    foreach {- n a} [regexp -all -inline -line {^(cnh[34]):\s+equ \$([0-9a-f]+)} [read $c5_lf]] {
        debug set_bp 0x$a "\[peek 62017\] == $::rg_label(FAR25_BANK)" c5_fist
    }
    close $c5_lf
}
