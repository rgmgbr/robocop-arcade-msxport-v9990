# tools/v9k/bnt54/play54.tcl (bnt54, 2026-12-18): the shooting bonus round played by real keys on the ROM as sent: a bot
# that reads the targets and presses the cursor keys and SPACE in the keyboard's matrix, so the game's own read_input is
# in the test (tools/v9k/bn2/bnrun.tcl puts the arcade's inputs straight into the game's RAM).
# A ::bn_hook of tools/v9k/bn2/bn2.tcl (set ::bn_hook [list source .../play54.tcl]). Options before it:
#   ::p54_half N: the bot stops after N steps of the shooting (0: plays to its end);
#   ::p54_pass N: how many targets of 10 it lets pass (0: none), by its own fixed random numbers.
# Writes OUT/p54.txt at the round's end: the steps, the presses of SPACE, the steps with a lock, HITS and the targets.
if {![info exists ::p54_half]} { set ::p54_half 0 }
if {![info exists ::p54_pass]} { set ::p54_pass 0 }
set ::p54_n 0
set ::p54_fire 0
set ::p54_press 0
set ::p54_lock 0
set ::p54_row -1
set ::p54_rnd 12345
array unset ::p54_skip
proc p54_w {a} {
    set v [expr {[peek $a] + 256 * [peek [expr {$a + 1}]]}]
    expr {$v > 32767 ? $v - 65536 : $v}
}
proc p54_b {a} { set v [peek $a]; expr {$v > 127 ? $v - 256 : $v} }
proc p54_rand {n} {
    set ::p54_rnd [expr {($::p54_rnd * 1103515245 + 12345) & 0x7FFFFFFF}]
    expr {($::p54_rnd >> 12) % $n}
}
# the keys down now: row 8, pressed 0 (right 80h, down 40h, up 20h, left 10h, SPACE 1)
proc p54_keys {row} {
    if {$row == $::p54_row} return
    keymatrixup 8 0xFF
    if {$row} { keymatrixdown 8 $row }
    set ::p54_row $row
}
proc p54_step {} {
    if {[peek $::bl9(bn_st)] != 1} {
        if {$::p54_row > 0} { p54_keys 0 }
        return
    }
    incr ::p54_n
    if {$::p54_half && $::p54_n > $::p54_half} { p54_keys 0; return }
    set cx [p54_w [expr {$::bl9(bn_cx) + 1}]]
    set cy [p54_w [expr {$::bl9(bn_cy) + 1}]]
    set best 99999
    for {set i 0} {$i < 15} {incr i} {
        set s [expr {$::bl9(BN) + 20 * $i}]
        set f [peek $s]
        if {!($f & 0x80)} { unset -nocomplain ::p54_skip($i); continue }
        if {![info exists ::p54_skip($i)]} { set ::p54_skip($i) [expr {[p54_rand 10] < $::p54_pass}] }
        if {($f & 0x30) || $::p54_skip($i)} continue
        set fam [peek [expr {$s + 8}]]
        if {$fam > 2} continue
        set pid [expr {[lindex {0 32 44} $fam] + 2 * [peek [expr {$s + 9}]] + (($f & 0x40) ? 1 : 0)}]
        set b [expr {$::bl9(b9_bxa) + 6 * $pid}]
        if {![peek [expr {$b + 2}]] || [peek [expr {$b + 4}]]} continue     ;# (no box, or edge-on: not to be hit)
        set x [expr {[p54_w [expr {$s + 3}]] + [p54_b $b]}]
        set y [expr {[p54_w [expr {$s + 6}]] + [p54_b [expr {$b + 1}]]}]
        set d [expr {abs($x - $cx) + abs($y - $cy)}]
        if {$d < $best} { set best $d; set tx $x; set ty $y }
    }
    set k 0
    if {$best < 99999} {
        if {$tx > $cx + 1} { set k 0x80 } elseif {$tx < $cx - 1} { set k 0x10 }
        if {$ty > $cy + 1} { incr k 0x40 } elseif {$ty < $cy - 1} { incr k 0x20 }
        if {[peek $::bl9(bn_lk)] & 1} {
            incr ::p54_lock
            set ::p54_fire [expr {!$::p54_fire}]
            if {$::p54_fire} { incr k; incr ::p54_press }
        } else { set ::p54_fire 0 }
    }
    p54_keys $k
}
proc p54_end {} {
    p54_keys 0
    set f [open [file join $::bn_o p54.txt] w]
    puts $f "steps $::p54_n presses $::p54_press lock $::p54_lock [bn_state]"
    close $f
}
bn_bp 9 bn_step {p54_step}
bn_bp 9 bn_over {p54_end}
