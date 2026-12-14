# tools/v9k/m2ts/ts_pl.tcl (m2ts, 2026-12-14): round 2's start measured by frame, for a cr2_seq session (sourced after
# tools/v9k/m2r/m2r_pl.tcl, m2r2_pl.tcl and m2r5_pl.tcl).
#   kinds: m2tsg (FS-A1GT) and m2tss (FS-A1ST): KRGF's course (seed 41) into round 2 by play, the texts typed whole (no
#     key from fl_go's first run to 4 s after round 2's set-up: m2r's m2rpq), 172 s; m2tsd (GT) and m2tsds (ST): D4's start
#     (a ROM built with D4=1; the 2 key held at x_game_init for 1 s), 70 s, no key from fl_d4i's first run for 9 s.
#   The change's dumps (m2r_pl's DIR/chgN, m2r2_pl's: every VBL to 640, then every 15th to 1,500): by play from fl_go's
#     first run, on D4 from fl_d4i's first run after the D4 key (x_game_init's).
#   ts_on LOG: "S cn time vbl dn" for each $30 request (sfx, A = 30h), "X tag cn time vbl dn" at ::ts_x's sites (each a
#     {ADDR BANK TAG}: the far bank at A000h, sh_a F241h), "K cn time vbl dn" for each logic tick (tk_go) and "E cn time"
#     at ED_PH's first write of 3 (ED-209's death), while the course runs; dn the change's dump number (-1 before).
proc cr2_m2tsg {pre o done} { set ::m2r_d4 0; set ::m2r_q 1; set ::m2r_go 0; cr5_kr1 $pre $o $done TSG $::CR1_G 41 172 0 1 }
proc cr2_m2tss {pre o done} { set ::m2r_d4 0; set ::m2r_q 1; set ::m2r_go 0; cr5_kr1 $pre $o $done TSS $::CR1_S 41 172 0 1 }
proc cr2_m2tsd {pre o done} { set ::m2r_d4 1; set ::m2r_q 0; set ::m2r_go 0; cr5_kr1 $pre $o $done TSD $::CR1_G 41 70 0 1 }
proc cr2_m2tsds {pre o done} { set ::m2r_d4 1; set ::m2r_q 0; set ::m2r_go 0; cr5_kr1 $pre $o $done TSDS $::CR1_S 41 70 0 1 }
if {[info procs m2r_hit_ts] eq ""} {
    rename m2r_hit m2r_hit_ts
    proc m2r_hit {n} {
        m2r_hit_ts $n
        if {$n eq "fl_d4i" && $::m2r_d4 && [info exists ::m2r_tg] && ![info exists ::m2r_dn]} {
            m2r_dstart
            m2r_mutei
            set ::m2r_mute 1
            cr2_press0 {}
            after time 9 {set ::m2r_mute 0}
        }
    }
}
proc ts_dn {} { if {[info exists ::m2r_dn]} { return $::m2r_dn }; return -1 }
proc ts_put {s} { if {[catch {set f [open $::ts_log a]; puts $f $s; close $f}]} { catch {close $f} } }
proc ts_on {log} {
    set ::ts_log $log
    set ::ts_cn 0
    set f [open $log w]; close $f
    if {[lsearch -exact [trace info execution machine] {leave ts_conm}] < 0} { trace add execution machine leave ts_conm }
}
proc ts_conm {cmd code result op} {
    if {[llength $cmd] < 2 || $code != 0} { return }
    incr ::ts_cn
    set ::ts_e3 0
    ts_put "C $::ts_cn [lindex $cmd 1]"
    debug set_bp $::ts_sfx {[reg A] == 0x30} {ts_put [format "S %d %.4f %d %d" $::ts_cn [machine_info time] [peek 0xE013] [ts_dn]]}
    debug set_bp $::ts_tk {} {ts_put [format "K %d %.4f %d %d" $::ts_cn [machine_info time] [peek 0xE013] [ts_dn]]}
    foreach x $::ts_x {
        lassign $x a b t
        if {$b < 0} { set c {} } else { set c "\[peek 0xF241\] == $b" }
        debug set_bp $a $c [list ts_putx $t]
    }
    debug set_watchpoint write_mem 0xD663 {$::wp_last_value == 3 && !$::ts_e3} {set ::ts_e3 1; ts_put [format "E %d %.4f %d" $::ts_cn [machine_info time] [peek 0xE013]]}
}
proc ts_putx {t} { ts_put [format "X %s %d %.4f %d %d" $t $::ts_cn [machine_info time] [peek 0xE013] [ts_dn]] }
# ts_sites L34 L30: ::ts_x from the build's labels (FAR34's fl_doff, fl_rs, fl_d4i, m2_open, m2_sh0 in bank 60; FAR30's
# vo_store in bank 56), with the code's restart, FAR2's x_game_init (bank 28) and FAR7's x_rt_intro (bank 33) as set
proc ts_lab {f n} {
    set h [open $f]; set t [read $h]; close $h
    if {![regexp -line "^$n:\\s+equ \\\$(\[0-9a-fA-F\]+)" $t -> a]} { error "ts_lab: $n not in $f" }
    return 0x$a
}
proc ts_sites {l34 l30} {
    set ::ts_x [list [list 0x4046 -1 restart] [list 0xA198 28 x_game_init] [list 0xB572 33 x_rt_intro]]
    foreach n {fl_doff fl_rs fl_d4i m2_open m2_sh0} { lappend ::ts_x [list [ts_lab $l34 $n] 60 $n] }
    lappend ::ts_x [list [ts_lab $l30 vo_store] 56 vo_store]
}
