# tools/v9k/m2e/m2e_probe.tcl (m2e, 2026-12-13): two probes for a cr2_seq session (after the courses' own files).
#   m2e_vmap_on OUT  every machine made from then on (openMSX's `machine NAME`) counts the runs of m2e's places that map 1
#                    must never reach (tools/v9k/m2k2/zcost.py's class vmap): isr.asm's ivv1 and iv_fh (page 1, the
#                    cartridge's code or its RAM copy: any slot but the BIOS's 0), isrfar.asm's xic_r8 vertical path and vscroll_far.asm's cya3 jump (FAR2 at A000h). OUT:
#                    "course K MACHINE ivv1 N iv_fh N xic8v N cya3 N", rewritten at each new machine and every 10 s.
#   m2e_win_on OUT PC VIPC  at PC (page 0: v9_irq right after ovr_write, the blank's last name write) on round 2 (st_map 2):
#                    OUT.txt "W k t n camxw camyw tmpw r17 .. r24 ms" (ms: since the VI at VIPC, v9_irq's display end) and OUT.bin: layer A's 28 name rows from R#17's row,
#                    then layer B's from R#21's (128 B each, 7,168 B a picture), for tools/v9k/m2e/m2e_wincheck.py.
set ::m2e_vp {ivv1 0x43FF 1 iv_fh 0x441E 1 xic8v 0xB9DB 2 cya3 0xAD11 2}
proc m2e_vmap_on {out} {
    set ::m2e_vout $out
    set ::m2e_vn 0
    set ::m2e_vlab ""
    set ::m2e_vdone {}
    if {[lsearch -exact [trace info execution machine] {leave m2e_vonm}] < 0} { trace add execution machine leave m2e_vonm }
    if {![info exists ::m2e_vtick]} { set ::m2e_vtick 1; after realtime 10 m2e_vtk }
}
proc m2e_vblk {} {
    if {$::m2e_vlab eq ""} { return "" }
    set t $::m2e_vlab
    foreach {n a p} $::m2e_vp { append t " $n $::m2e_vc($n)" }
    return $t
}
proc m2e_vwrite {} {
    set f [open $::m2e_vout w]
    foreach b $::m2e_vdone { puts $f $b }
    set b [m2e_vblk]
    if {$b ne ""} { puts $f $b }
    close $f
}
proc m2e_vtk {} { catch m2e_vwrite; after realtime 10 m2e_vtk }
proc m2e_vonm {cmd code result op} {
    if {[llength $cmd] < 2 || $code != 0} { return }
    set b [m2e_vblk]
    if {$b ne ""} { lappend ::m2e_vdone $b }
    incr ::m2e_vn
    set ::m2e_vlab "course $::m2e_vn [lindex $cmd 1]"
    foreach {n a p} $::m2e_vp {
        set ::m2e_vc($n) 0
        if {$p == 1} {
            debug set_bp $a {(([debug read ioports 0xA8] >> 2) & 3) != 0} "incr ::m2e_vc($n)"
        } else {
            debug set_bp $a {(([debug read ioports 0xA8] >> 4) & 3) == 1 && [peek 0xF241] == 0x1C} "incr ::m2e_vc($n)"
        }
    }
    if {[info exists ::m2e_wpc]} { m2e_win_arm }
    catch m2e_vwrite
}
proc m2e_win_on {out pc vipc} {
    set ::m2e_wout $out
    set ::m2e_wpc $pc
    set ::m2e_vipc $vipc
    set ::m2e_tvi 0
    set ::m2e_wk 0
    file delete -force $out.txt $out.bin
}
proc m2e_win_arm {} {
    debug set_bp $::m2e_wpc {([debug read ioports 0xA8] & 3) != 0 && [peek 0xE2DA] == 2} m2e_win_hit
    debug set_bp $::m2e_vipc {([debug read ioports 0xA8] & 3) != 0 && [peek 0xE2DA] == 2} {set ::m2e_tvi [machine_info time]}
}
proc m2e_w16 {a} { expr {[peek $a] + 256 * [peek [expr {$a + 1}]]} }
proc m2e_win_hit {} {
    set r [debug read_block {Sunrise GFX9000 regs} 17 8]
    binary scan $r cu8 g
    set ya [expr {(([lindex $g 0] + 256 * [lindex $g 1]) & 511) >> 3}]
    set yb [expr {(([lindex $g 4] + 256 * [lindex $g 5]) & 511) >> 3}]
    set blob ""
    foreach {base r0} [list 0x7C000 $ya 0x7E000 $yb] {
        for {set k 0} {$k < 28} {incr k} {
            append blob [debug read_block {Sunrise GFX9000 VRAM} [expr {$base + 128 * (($r0 + $k) & 63)}] 128]
        }
    }
    set f [open $::m2e_wout.bin a]
    fconfigure $f -translation binary
    puts -nonewline $f $blob
    close $f
    set n [expr {[info exists ::m2c_nt] ? $::m2c_nt : -1}]
    set f [open $::m2e_wout.txt a]
    set t [machine_info time]
    puts $f [format "W %d %.5f %d %d %d %d %s %.3f" $::m2e_wk $t $n [m2e_w16 0x3911] [m2e_w16 0x3913] \
        [m2e_w16 0x391E] $g [expr {1000.0 * ($t - $::m2e_tvi)}]]
    close $f
    incr ::m2e_wk
}
