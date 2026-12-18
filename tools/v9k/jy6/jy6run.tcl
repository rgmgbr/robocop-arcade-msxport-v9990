# tools/v9k/jy6/jy6run.tcl (jy6, 2026-12-18): what map 4's picture draws, every picture of a run, for jy6chk.py. Part of a
# ::bn_hook of tools/v9k/bn2/bn2.tcl, beside the pilot (tools/v9k/jy2/r4pilot.tcl) or alone.
#   ::j6_every N   a frame as the V9990 shows it (bnshot.tcl) at every Nth picture with a machine in its list (0: none)
#   ::j6_max N     at most so many frames (default 400)
#   ::j6_burst N   (a course's, at any time) a frame at each of the next N pictures
#   ::j6_time 1    the hooks' times too
# Writes OUT/j6.bin, a record a picture: "J6P1", v9_npic (word), the objects' count (word), the start's and the end's time (doubles);
#   the objects as page 0's ent_rec and pic_rec meet them, 12 bytes each: kind (0 an ENTAB number, 1 a record's), G_ON, the
#   number, ax16, ay16 (words), nsat (byte), 3 free; then the rules' bytes at the picture's start: 0000h-00FFh (page 0),
#   C000h-CAFFh, E000h-E9FFh, D600h-D6FFh; and the renderer's at its end: 3100h-32FFh (SLOTKEY), 3400h-35FFh (SATBUF), 3900h-39FFh, 3D00h-3DFFh
#   (LINECNT).
# A new game counts its pictures from 0 again: in the names and the notes (and in jy6chk.py) each game's numbers have 20000 more.
# A frame sNNNNN has its picture's number in its name; OUT/j6_hooks.txt: "npic hook us" a hook's call.
if {![info exists ::j6_every]} { set ::j6_every 0 }
if {![info exists ::j6_max]} { set ::j6_max 400 }
if {![info exists ::j6_time]} { set ::j6_time 0 }
bn_labels 31
bn_labels 35
set ::j6_on 0
set ::j6_burst 0
set ::j6_shots 0
set ::j6_base 0
set ::j6_lastn 0
set ::j6_ent 0
set ::j6_f [open [file join $::bn_o j6.bin] w]
fconfigure $::j6_f -translation binary -encoding binary
# the machines' numbers (build/v9k/game4/v9k4e.inc)
array unset ::j6_e
set f [open [file join $::BN_K build v9k game4 v9k4e.inc] r]
foreach l [split [read $f] \n] { if {[regexp {^(\w+):\s+equ\s+(-?\d+)} $l -> n v]} { set ::j6_e($n) $v } }
close $f
proc j6_w {a} { expr {[peek $a] + 256 * [peek [expr {$a + 1}]]} }
proc j6_begin {} {
    set ::j6_on 1
    set ::j6_n 0
    set ::j6_l ""
    set ::j6_mine 0
    set ::j6_t0 [machine_info time]
    set ::j6_ram "[debug read_block memory 0 256][debug read_block memory 0xC000 0xB00][debug read_block memory 0xE000 0xA00][debug read_block memory 0xD600 256]"
}
proc j6_put {kind n} {
    append ::j6_l [binary format ccssscccc $kind [peek 0x2BE0] $n [j6_w 0x3917] [j6_w 0x3919] [peek 0x3915] 0 0 0]
    incr ::j6_n
}
proc j6_obj {} {
    set n [reg hl]
    set ::j6_ent 1
    if {$n == $::j6_e(M4_SLAB) || ($n >= $::j6_e(M4_PMID) && $n <= $::j6_e(M4_LIFT)) || ($n >= $::j6_e(M4_W3) && $n < $::j6_e(M4_GCOV))} { incr ::j6_mine }
    j6_put 0 $n
}
proc j6_rec {} { if {$::j6_ent} { set ::j6_ent 0 } else { j6_put 1 [reg hl] } }
proc j6_end {} {
    set ::j6_on 0
    set n [j6_w 0x3902]
    if {$n < $::j6_lastn} { incr ::j6_base 20000 }
    set ::j6_lastn $n
    puts -nonewline $::j6_f "J6P1[binary format ssdd $n $::j6_n $::j6_t0 [machine_info time]]$::j6_l$::j6_ram[debug read_block memory 0x3100 512][debug read_block memory 0x3400 512][debug read_block memory 0x3900 256][debug read_block memory 0x3D00 256]"
    set now [expr {$::j6_burst > 0}]
    if {$now} { incr ::j6_burst -1 }
    if {($now || $::j6_every && $::j6_mine && $n % $::j6_every == 0) && $::j6_shots < $::j6_max && $::bs_st eq "idle"} {
        incr ::j6_shots
        set k [expr {$n + $::j6_base}]
        bn_shot [file join $::bn_o [format s%05d $k]] "j6_shown $k"
    }
}
# the picture a frame shows: v9_npic where the blank has written its scroll (msx/v9k/v9r.asm vq_nd: the next picture is not begun
# before the blank's end)
set ::j6_sh -1
proc j6_shown {n} { return "want $n shown $::j6_sh" }
debug set_bp $::bl31(vq_nd) "\[peek $::rg_label(st_map)\] == 4" {set ::j6_sh [expr {[j6_w 0x3902] + $::j6_base}]}
set ::j6_c "\[peek $::rg_label(st_map)\] == 4"
debug set_bp $::bl31(v9_pic) $::j6_c j6_begin
debug set_bp $::bl31(ent_rec) {$::j6_on} j6_obj
debug set_bp $::bl31(pic_rec) {$::j6_on} j6_rec
debug set_watchpoint write_mem 0x3900 {$::j6_on && $::wp_last_value == 1} j6_end
if {$::j6_time} {
    set ::j6_h [open [file join $::bn_o j6_hooks.txt] w]
    proc j6_hin {k} {
        set sp [reg sp]
        set ::j6_ht($k) [machine_info time]
        debug set_bp -once [j6_w $sp] "\[reg sp\] == [expr {$sp + 2}]" "j6_hout $k"
    }
    proc j6_hout {k} { puts $::j6_h [format "%d %s %.1f" [j6_w 0x3902] $k [expr {([machine_info time] - $::j6_ht($k)) * 1e6}]] }
    foreach {k a} {L4 0x1906 SH 0x1909 EB 0x190C LIFT 0x1912 L3 0x1915 L1 0x191B END 0x191E COL 0x1924} {
        debug set_bp $a {$::j6_on} "j6_hin $k"
    }
}
proc j6_close {} {
    if {[info exists ::j6_f]} { close $::j6_f; unset ::j6_f }
    if {[info exists ::j6_h]} { close $::j6_h; unset ::j6_h }
}
catch {rename bn_done_j6 {}}            ;# (bn2.tcl is read again for each run of a queue)
rename bn_done bn_done_j6
proc bn_done {} { set ::j6_on 0; j6_close; bn_done_j6 }
