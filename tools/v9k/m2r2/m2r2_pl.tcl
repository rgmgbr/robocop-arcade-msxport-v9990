# tools/v9k/m2r2/m2r2_pl.tcl (m2r2, 2026-12-13): m2r's courses (tools/v9k/m2r/m2r_pl.tcl, sourced first) with m2r2's
# map-2 shutters counted and dumped every VBL, for a cr2_seq session.
#   m2r2_cp LABELS34 LABELS30: m2r_cov_on's sites plus m2r2's routines (msx/v9k/v9text.asm's fl_pic, m2_open, m2_lcl,
#     m2_lopen, m2_eclose, m2_over, fl_hook, fl_d4i in FAR34, bank 60; FAR30's exports m2x_tab, bank 56), their
#     addresses from the build's labels: their runs and first times per course in cov.txt (map 1's courses: all 0)
#   the change's dumps (DIR/chgN, from fl_go's first run) every VBL to 640 (round 2's opening whole), then every 15th to
#   1,500; a new life's on map 2 (DIR/lifeN_M, from FAR30's v9b_lclose) every VBL to 400; map 2's end (DIR/endN) every
#   VBL to 600; the game over (DIR/overN, from m2_over) every VBL to 560
#   cr2_m2r2gs: m2r's m2rgo (round 2 by play, then the energy at 1 every 5 s: new lives, the game over) on the FS-A1ST
proc m2r2_cp {l34 l30} {
    foreach {f b names} [list $l34 60 {fl_pic m2_open m2_lcl m2_lopen m2_eclose m2_over fl_hook fl_d4i} $l30 56 {m2x_tab}] {
        set h [open $f]
        set t [read $h]
        close $h
        foreach n $names {
            if {[regexp -line "^$n:\\s+equ \\\$(\[0-9a-fA-F\]+)" $t -> a]} { lappend ::m2r_cp $n 0x$a $b }
        }
    }
}
proc m2r_df {} {
    set n $::m2r_dn
    incr ::m2r_dn
    set s [format "C %d %.4f vbl %d v9vbl %d map %d round %d score %02X%02X%02X%02X lives %d en %d/%d pc %04X sha %d r8 %02X" $n \
        [machine_info time] [peek 0xE013] [peek 0xCE04] [peek 0xE2DA] [peek 0xE2DB] [peek 0xE444] [peek 0xE445] \
        [peek 0xE446] [peek 0xE447] [peek 0xE0BF] [peek 0xE070] [peek 0xE457] [reg PC] [peek 0xF241] \
        [debug read {Sunrise GFX9000 regs} 8]]
    puts $::m2r_dfh $s
    flush $::m2r_dfh
    if {$n < 640 || ($n % 15 == 0)} { rg_dump9_now [file join $::m2r_ddir [format c%04d $n]] - $n }
    if {$n >= 1500} { debug remove_bp $::m2r_dbp; close $::m2r_dfh }
}
proc m2r_df2 {} {
    set n $::m2r_l2n
    incr ::m2r_l2n
    puts $::m2r_l2f [format "C %d %.4f map %d round %d lives %d en %d pc %04X sha %d r8 %02X camx %d camy %d" $n [machine_info time] \
        [peek 0xE2DA] [peek 0xE2DB] [peek 0xE0BF] [peek 0xE070] [reg PC] [peek 0xF241] [debug read {Sunrise GFX9000 regs} 8] \
        [peek16 0x3911] [peek16 0x3913]]
    flush $::m2r_l2f
    rg_dump9_now [file join $::m2r_l2d [format c%04d $n]] - $n
    if {$n >= 400} { debug remove_bp $::m2r_l2b; close $::m2r_l2f; unset ::m2r_l2n }
}
proc m2r_df3 {} {
    set n $::m2r_en
    incr ::m2r_en
    puts $::m2r_ef [format "C %d %.4f map %d round %d score %02X%02X%02X%02X lives %d pc %04X sha %d r8 %02X" $n [machine_info time] \
        [peek 0xE2DA] [peek 0xE2DB] [peek 0xE444] [peek 0xE445] [peek 0xE446] [peek 0xE447] [peek 0xE0BF] [reg PC] [peek 0xF241] \
        [debug read {Sunrise GFX9000 regs} 8]]
    flush $::m2r_ef
    rg_dump9_now [file join $::m2r_ed [format c%04d $n]] - $n
    if {$n >= 600} { debug remove_bp $::m2r_eb; close $::m2r_ef }
}
proc m2r2_ostart {} {
    set ::m2r2_on 0
    set ::m2r2_od [file join [file dirname $::m2r_cout] [format "over%d" $::m2r_cn]]
    file mkdir $::m2r2_od
    set ::m2r2_of [open [file join $::m2r2_od state.txt] w]
    set ::m2r2_ob [debug set_bp $::m2r_ivc {(([debug read ioports 0xA8] >> 2) & 3) != 0} m2r2_df4]
}
proc m2r2_df4 {} {
    set n $::m2r2_on
    incr ::m2r2_on
    puts $::m2r2_of [format "C %d %.4f map %d round %d score %02X%02X%02X%02X lives %d pc %04X sha %d r8 %02X" $n [machine_info time] \
        [peek 0xE2DA] [peek 0xE2DB] [peek 0xE444] [peek 0xE445] [peek 0xE446] [peek 0xE447] [peek 0xE0BF] [reg PC] [peek 0xF241] \
        [debug read {Sunrise GFX9000 regs} 8]]
    flush $::m2r2_of
    rg_dump9_now [file join $::m2r2_od [format c%04d $n]] - $n
    if {$n >= 560} { debug remove_bp $::m2r2_ob; close $::m2r2_of }
}
if {[info procs m2r_hit_m2r] eq ""} {
    rename m2r_hit m2r_hit_m2r
    proc m2r_hit {n} {
        m2r_hit_m2r $n
        if {$n eq "m2_over" && ![info exists ::m2r2_on]} { m2r2_ostart }
    }
    rename m2r_cov_on m2r_cov_on_m2r
    proc m2r_cov_on {out} { unset -nocomplain ::m2r2_on; m2r_cov_on_m2r $out }
}
proc cr2_m2r2gs {pre o done} { unset -nocomplain ::m2r2_on; set ::m2r_q 1; set ::m2r_go 1; cr5_kr1 $pre $o $done M2GS $::CR1_S 41 450 0 1 }
if {[info procs m2r_conm_m2r] eq ""} {
    rename m2r_conm m2r_conm_m2r
    proc m2r_conm {cmd code result op} { m2r_conm_m2r $cmd $code $result $op; if {[llength $cmd] >= 2 && $code == 0} { unset -nocomplain ::m2r2_on } }
}
