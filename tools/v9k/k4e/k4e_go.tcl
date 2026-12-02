# tools/v9k/k4e/k4e_go.tcl (K4e, 2026-12-02): where rule (c) leaves characters out in a normal play of the product ROM (main cbd266f's code, `make rom`):
# a fresh FS-A1GT + gfx9000 + moonsound, random power-on RAM (seed), START at 10 s, then the K-steps' walk (right and right+fire
# every 0.2 s, a jump every 25th) to END. At each leave (hy_leave: C = the object just taken) a line in OUT/k4e_leave.txt:
# "L t camxw obj nobj nsat | OBJT 64 bytes | OBJI 64 bytes | SATBUF nsat x 4 bytes"; at each return (hyk_m) "B t camxw";
# a sample every 0.5 s "S t camxw npic im sp"; run: source this file, then
# k4e_run ROM LABELS(build/rom/game_v9k.far31.labels) Panasonic_FS-A1GT+gfx9000+moonsound OUT SEED END; band dumps (3 frames) at the first leaves, 3 s apart at least (at most 4 bursts).
set ::K [file normalize [file join [file dirname [info script]] .. .. ..]]
foreach id [after info] { if {[regexp {^(v9r_|v9l_|rg_|k4e_|k4d_)} [lindex [after info $id] 0]]} { after cancel $id } }
source $::K/tools/v9k/v9run.tcl
proc k4e_hex {a n} { binary scan [debug read_block memory $a $n] H* h; return $h }
proc k4e_w16 {a} { expr {[peek $a] | ([peek [expr {$a + 1}]] << 8)} }
proc k4e_put {line} { set f [open [file join $::v9r_out k4e_leave.txt] a]; puts $f $line; close $f }
proc k4e_leave {} {
    set t [machine_info time]
    set ns [peek 0x3915]
    k4e_put [format "L %.3f %d %d %d %d | %s | %s | %s" $t [k4e_w16 0x3911] [expr {[reg bc] & 255}] [peek 0x393A] $ns \
        [k4e_hex 0x3080 64] [k4e_hex 0x30C0 64] [k4e_hex 0x3400 [expr {4 * $ns}]]]
    if {$::k4e_nb < 4 && $t - $::k4e_lastb > 3.0} {
        incr ::k4e_nb
        set ::k4e_lastb $t
        v9r_burst_go [format %.2f $t] 3
    }
}
proc k4e_back {} { k4e_put [format "B %.3f %d" [machine_info time] [k4e_w16 0x3911]] }
proc k4e_sample {t} { k4e_put [format "S %.2f %d %d im %s sp %04X" $t [k4e_w16 0x3911] [k4e_w16 0x3902] [reg im] [reg sp]] }
proc k4e_arm {} {
    set ::k4e_nb 0
    set ::k4e_lastb -100
    debug set_bp $::rg_label(hy_leave) {[pc_in_slot 3 0]} k4e_leave
    debug set_bp $::rg_label(hyk_m) {[pc_in_slot 3 0]} k4e_back
    for {set t 1} {$t < $::k4e_end * 2} {incr t} { after time [expr {$t / 2.0}] [list k4e_sample [expr {$t / 2.0}]] }
}
proc k4e_keys {end} {
    set k {0 - 10.00 A 10.30 -}
    set n 0
    for {set t 2600} {$t < $end * 100} {incr t 20} {
        incr n
        lappend k [format %.2f [expr {$t / 100.0}]] [expr {$n % 25 == 0 ? "RJ" : ($n % 2 ? "RA" : "R")}]
    }
    return $k
}
proc k4e_run {rom labels machine out seed end} {
    set ::k4e_end $end
    if {[info commands k4e_start0] eq ""} { rename v9r_start k4e_start0 }
    proc v9r_start {seed end dumps keys} { k4e_start0 $seed $end $dumps $keys; k4e_arm }
    v9r_go $rom $labels $machine $out $seed $end {30 45 60} [k4e_keys $end]
}
