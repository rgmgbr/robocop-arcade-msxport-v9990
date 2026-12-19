# tools/v9k/jy7/j7late.tcl (jy7, 2026-12-18): how late the bottom band's interrupt comes, what held it, and when its last colour is written.
# A part of a ::bn_hook. OUT/late.txt: a line a band: the time at page 0's vq_h3, the PC it interrupted, the bank at A000h, the one at 8000h,
# the map, the time after the band's last write, the V9990's status then (bit 5, HR: in the border). tools/v9k/jy7/j7late.py reads it.
bn_labels 31
set ::j7la_f [open [file join $::bn_o late.txt] w]
set ::j7la_n 0
set ::j7la_s ""
debug set_bp $::bl31(vq_h3) {} {
    set sp [expr {[reg SP] + 12}]
    set ::j7la_s "[format %.7f [machine_info time]] [expr {[peek $sp] + 256 * [peek [expr {$sp + 1}]]}] [peek $::rg_label(sh_a)] [peek $::rg_label(sh_8)] [peek $::rg_label(st_map)]"
}
debug set_bp [expr {$::bl31(bw_d) + 9}] {} {
    if {$::j7la_s ne ""} { set ::j7la_e "[format %.7f [machine_info time]] [expr {[debug read ioports 0x65] >> 5 & 1}]" }
}
debug set_bp $::bl31(vq_v) {} {
    if {$::j7la_s ne ""} {
        puts $::j7la_f "$::j7la_s $::j7la_e"
        set ::j7la_s ""
        if {[incr ::j7la_n] % 60 == 0} { flush $::j7la_f }
    }
}
