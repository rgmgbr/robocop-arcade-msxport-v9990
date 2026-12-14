# tools/v9k/m2dr/m2dr_sw.tcl (m2dr, 2026-12-14): m2r2's switch frames timed against the V9990's VI, for a cr2_seq session
# (sourced after tools/v9k/m2r2/m2r2_pl.tcl). sw_on LOG arms, on every machine made from then on, breakpoints that log
# by emulated time (machine_info time, seconds):
#   "V t"        each entry of the V9990's dispatcher (V9_DISP, CFD2h) with VI pending (P#6 bit 0, read by peek)
#   "A t"        m2_rad (layer A on D: R#17-R#20 224, 0, 0, 0), "P t camyw" m2_rap (layer A's own view)
#   "D t", "Z t" m2_dnam (D's names), m2_dclr (those rows 0); "N t" each row's end in them (m2dn4)
#   "C t camyw"  m2_dclv (D's names off from the view's top); "R0 t row" m2_drz (a row's 64 zeros), "R1 t" its end
# FAR34's sites (bank 60 at A000h: sh_a F241h) from the build's labels (A831h: m2_drz's pop bc, m2dz1 + 4).
# tools/v9k/m2dr/swcheck.py reads the log. No dumps: rg_dump9_now is made a no-op by the lane script.
proc sw_put {s} { if {[catch {puts $::sw_f $s}]} {} }
proc sw_t {} { return [format %.7f [machine_info time]] }
# "nzD ..." each D row's nonzero bytes (D: layer A's pattern lines 512-727, 128 bytes a line; pixel 0 transparent) and
# "nzN ..." the nonzero names of layer A's rows 28-54 (7C000h + 128 R), at the D and C lines
proc sw_vis {} {
    set d [debug read_block {Sunrise GFX9000 VRAM} [expr {512 * 128}] [expr {216 * 128}]]
    binary scan $d c* b
    set o nzD
    for {set r 0} {$r < 27} {incr r} {
        set n 0
        foreach x [lrange $b [expr {$r * 1024}] [expr {$r * 1024 + 1023}]] { if {$x != 0} { incr n } }
        append o " $n"
    }
    set d [debug read_block {Sunrise GFX9000 VRAM} [expr {0x7C000 + 28 * 128}] [expr {27 * 128}]]
    binary scan $d s* w
    append o " nzN"
    for {set r 0} {$r < 27} {incr r} {
        set n 0
        foreach x [lrange $w [expr {$r * 64}] [expr {$r * 64 + 63}]] { if {$x != 0} { incr n } }
        append o " $n"
    }
    return $o
}
proc sw_arm {} {
    set c {[peek 0xF241] == 60}
    debug set_bp 0xCFD2 {([debug read ioports 0x66] & 1) != 0} {sw_put "V [sw_t]"}
    debug set_bp $::sw_a(m2_rad) $c {sw_put "A [sw_t] [format %04X [peek16 [reg SP]]] [format %02X [debug read {Sunrise GFX9000 regs} 8]]"}
    debug set_bp $::sw_a(m2_rap) $c {sw_put "P [sw_t] [peek16 0x3911] [peek16 0x3913]"}
    debug set_bp $::sw_a(m2_dnam) $c {sw_put "D [sw_t] [format %04X [peek16 [reg SP]]] [sw_vis]"}
    debug set_bp $::sw_a(m2_dclr) $c {sw_put "Z [sw_t]"}
    debug set_bp $::sw_a(m2dn4) $c {sw_put "N [sw_t]"}
    debug set_bp $::sw_a(m2_dclv) $c {sw_put "C [sw_t] [peek16 0x3911] [peek16 0x3913] [sw_vis]"}
    debug set_bp $::sw_a(m2_drz) $c {sw_put "R0 [sw_t] [reg C]"}
    debug set_bp [expr {$::sw_a(m2dz1) + 4}] $c {sw_put "R1 [sw_t]"}
}
proc sw_on {log labels34} {
    set h [open $labels34]
    set t [read $h]
    close $h
    foreach n {m2_rad m2_rap m2_dnam m2_dclr m2dn4 m2_dclv m2_drz m2dz1} {
        if {![regexp -line "^$n:\\s+equ \\\$(\[0-9a-fA-F\]+)" $t -> a]} { error "m2dr_sw: $n not in $labels34" }
        set ::sw_a($n) 0x$a
    }
    set ::sw_f [open $log w]
    fconfigure $::sw_f -buffering line
    if {[lsearch -exact [trace info execution machine] {leave sw_conm}] < 0} { trace add execution machine leave sw_conm }
}
proc sw_conm {cmd code result op} {
    if {[llength $cmd] < 2 || $code != 0} { return }
    sw_put "M [lindex $cmd 1]"
    sw_arm
}
