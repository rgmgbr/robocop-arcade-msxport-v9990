# tools/v9k/m2a/m2a_watch.tcl (m2a, 2026-12-12): the Konami SCC mapper's watch, the dynamic proof that the V9990
# edition never reads a stubbed blob (tools/stublint.py is the static one). With the poison build (make rom
# V9K_POISON=1: every stub's NAME_BANK is one free bank filled with "M2A POISON BANK ", tools/mkrom.py --poison), a
# course with 0 maps of that bank never read a stub.
#
# In a cr2_seq session (after `source tools/v9k/cr5/cr5_kr.tcl`):
#   source tools/v9k/m2a/m2a_watch.tcl
#   m2a_watch_on OUTFILE POISON        every machine made from then on (openMSX's `machine NAME`) is watched
#   cr2_seq [list [list krgf PRE OUT/] [list lab2 PRE OUT/lab2/] ...] DONE
# The watch: a write to 5000h-57FFh, 7000h-77FFh, 9000h-97FFh or B000h-B7FFh while the CPU page's primary slot is the
# cartridge's (slot 1, rg_fresh's) selects the bank at 4000h, 6000h, 8000h or A000h. Each is counted by page and
# bank; a map of the poison bank, or of bank 1 (a code bank: the stubs' NAME_BANK in a product build), also by PC and
# the bank the PC runs in (for the labels: build/rom/*.labels). OUTFILE is rewritten every 10 s (real time) and at
# each new machine: a block a course, "course N MACHINE ROM", its writes, the banks by page, the poison's and bank 1's
# sites ("map BANK at PAGE: COUNT pc PC in BANK (SP) WORD": the word at SP, map8's return address).
#
# The courses added here:
#   lab2  (cr2_seq kind) map 2's lab start, step m2c's: KRGF (RoboCop's energy kept on every frame, the kill
#         course's keys), and at x_game_init's first entry after 10 s (the START press; FAR2 at A000h) st_carry's
#         round (+5) set to 2 by a Tcl write. OUT/KRGF holds its logs (camera, phases: cr2_log.txt), m2a_lab2.txt
#         the poke's time, then the round byte and the camera (cr2_log's, k4f_w16 0x3911) every 5 s.
#   idles (cr2_seq kind) the idle course I on the FS-A1ST (110 s, as cr2_idle on the FS-A1GT): OUT/IS.

set ::m2a_out ""
set ::m2a_poison -1
set ::m2a_n 0
set ::m2a_label ""

proc m2a_watch_on {out poison} {
    set ::m2a_out $out
    set ::m2a_poison $poison
    set ::m2a_n 0
    set ::m2a_done {}
    set ::m2a_label ""
    m2a_reset
    # (a trace on openMSX's `machine` and `carta`, not a wrapper of rg_fresh_go: the T course's set-up sources
    # tools/openmsx_game.tcl again, which dropped a wrapper in the first runs)
    if {[lsearch -exact [trace info execution machine] {leave m2a_onmachine}] < 0} {
        trace add execution machine leave m2a_onmachine
        trace add execution carta leave m2a_oncart
    }
    if {![info exists ::m2a_ticking]} { set ::m2a_ticking 1; after realtime 10 m2a_tick }
}
proc m2a_onmachine {cmd code result op} {
    if {[llength $cmd] < 2 || $code != 0} { return }
    m2a_close
    incr ::m2a_n
    set ::m2a_label "course $::m2a_n [lindex $cmd 1]"
    m2a_arm
    if {[info exists ::m2a_lab2pre]} { m2a_lab2_arm $::m2a_lab2pre }
}
proc m2a_oncart {cmd code result op} {
    if {[lindex $cmd 1] eq "insert" && $::m2a_label ne ""} { append ::m2a_label " [file tail [lindex $cmd 2]]" }
}
proc m2a_reset {} {
    array unset ::m2a_c
    array unset ::m2a_s
    array unset ::m2a_cur
    set ::m2a_w 0
    set ::m2a_other 0
}
proc m2a_arm {} {
    foreach r {0x5000 0x7000 0x9000 0xB000} {
        debug set_watchpoint write_mem [list $r [expr {$r + 0x7FF}]] {} m2a_hit
    }
}
proc m2a_hit {} {
    set a $::wp_last_address
    set v [expr {$::wp_last_value & 0xFF}]
    set pg [expr {$a >> 14}]
    if {(([debug read ioports 0xA8] >> (2 * $pg)) & 3) != 1} { incr ::m2a_other; return }
    set seg [expr {$a >> 13}]
    set ::m2a_cur($seg) $v
    incr ::m2a_w
    set k [format %04X [expr {$seg << 13}]],$v
    if {[info exists ::m2a_c($k)]} { incr ::m2a_c($k) } else { set ::m2a_c($k) 1 }
    if {$v == $::m2a_poison || $v == 1} {
        set pc [reg PC]
        set ps [expr {$pc >> 13}]
        set in ram
        if {$ps >= 2 && $ps <= 5} { set in [expr {[info exists ::m2a_cur($ps)] ? $::m2a_cur($ps) : "?"}] }
        set s "$v [format %04X [expr {$seg << 13}]] [format %04X $pc] $in [format %04X [peek16 [reg SP]]]"
        if {[info exists ::m2a_s($s)]} { incr ::m2a_s($s) } else { set ::m2a_s($s) 1 }
    }
}
proc m2a_block {} {
    if {$::m2a_label eq ""} { return "" }
    set t "$::m2a_label\n  writes $::m2a_w (other slots $::m2a_other) poison $::m2a_poison\n"
    set pmaps 0
    set b1 0
    foreach k [lsort [array names ::m2a_c]] {
        lassign [split $k ,] page v
        if {$v == $::m2a_poison} { incr pmaps $::m2a_c($k) }
        if {$v == 1} { incr b1 $::m2a_c($k) }
    }
    append t "  poison maps $pmaps; bank 1 maps $b1\n"
    foreach page {4000 6000 8000 A000} {
        set l {}
        foreach k [lsort -dictionary [array names ::m2a_c $page,*]] { lappend l "[lindex [split $k ,] 1]:$::m2a_c($k)" }
        append t "  page $page: $l\n"
    }
    foreach s [lsort [array names ::m2a_s]] {
        lassign $s v page pc in sp
        append t "  map $v at $page: $::m2a_s($s) pc $pc in $in (SP) $sp\n"
    }
    return $t
}
proc m2a_write {} {
    if {$::m2a_out eq ""} { return }
    set f [open $::m2a_out w]
    puts -nonewline $f [join $::m2a_done ""]
    puts -nonewline $f [m2a_block]
    close $f
}
proc m2a_close {} {
    if {$::m2a_label ne ""} { lappend ::m2a_done [m2a_block] }
    set ::m2a_label ""
    m2a_reset
    m2a_write
}
proc m2a_tick {} {
    m2a_write
    after realtime 10 m2a_tick
}

# --- map 2's lab start (lab2): st_carry's round 2 at x_game_init after the START press
proc m2a_lab {path name} {
    set f [open $path r]
    set d [read $f]
    close $f
    if {![regexp -line "^${name}:\\s+equ \\\$(\[0-9a-fA-F\]+)" $d - h]} { error "m2a: no $name in $path" }
    return [expr {"0x$h"}]
}
proc m2a_lab2_arm {pre} {
    set ::m2a_gi [m2a_lab $pre.far2.labels x_game_init]
    set ::m2a_f2 [m2a_lab $pre.far2.labels FAR2_BANK]
    set ::m2a_sc [m2a_lab $pre.far2.labels st_carry]
    after time 10.0 m2a_lab2_bp
}
proc m2a_lab2_bp {} {
    set ::m2a_lab2bp [debug set_bp $::m2a_gi {[info exists ::m2a_cur(5)] && $::m2a_cur(5) == $::m2a_f2} m2a_lab2_hit]
}
proc m2a_lab2_hit {} {
    poke [expr {$::m2a_sc + 5}] 2
    debug remove_bp $::m2a_lab2bp
    unset ::m2a_lab2pre
    set ::m2a_lab2t [machine_info time]
    set f [open $::m2a_lab2out a]
    puts $f "poke st_carry+5 = 2 at [format %.4f $::m2a_lab2t] s (x_game_init, FAR2 $::m2a_f2 at A000h)"
    close $f
    after time 5.0 m2a_lab2_cam
}
proc m2a_lab2_cam {} {
    set f [open $::m2a_lab2out a]
    puts $f "t [format %.2f [machine_info time]] round [peek [expr {$::m2a_sc + 5}]] camera [k4f_w16 0x3911] tick $::v9r_nt"
    close $f
    after time 5.0 m2a_lab2_cam
}
proc cr2_lab2 {pre o done} {
    file mkdir $o
    set ::m2a_lab2out ${o}m2a_lab2.txt
    file delete -force $::m2a_lab2out
    set ::m2a_lab2pre $pre
    cr2_krgf $pre $o $done
}
proc cr2_idles {pre o done} {
    set ::W [file dirname $o]
    set ::cr2_kr_on 0
    set LB [cr1_rl $pre]
    file delete -force $done
    if {[info procs cr2_vend0] eq ""} { rename v9r_end cr2_vend0; proc v9r_end {} { cr2_vend } }
    k4g_chain [list [list ${o}IS "set ::k4m_var w; set ::k4m_from 0; unset -nocomplain ::k4f_walkend; k4f_run $LB $::CR1_S ${o}IS 41 110 idle {} {}"]] $done
}
