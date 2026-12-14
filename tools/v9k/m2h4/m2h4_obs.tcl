# tools/v9k/m2h4/m2h4_obs.tcl (m2h4, 2026-12-13): m2h4's observers for m2c's courses on map 2 (round 2). In a session,
# after tools/v9k/m2c/m2c_pilot.tcl, tools/v9k/m2h/m2h_cov.tcl, a sites file (tools/v9k/m2h4/m2h4_sites.py),
# tools/v9k/m2h2/m2h2_obs.tcl and tools/v9k/m2h3/m2h3_obs.tcl:  source this file;  cr2_seq [list [list KIND PRE OUT/] ...] DONE.
# Into OUT/<course>/m2h4_obs.txt, n the round's tick (m2c's ::m2c_nt; a line at tk_go n holds tick n - 1's state, as
# m2c's T lines; a K line falls inside tick n):
#   "K n rx X ry Y aim A"          each pk_set call (his punch's spark, msx/enemies.asm)
#   "P n f F vis V x X y Y c C"    pk_f, pk_vis, pk_x, pk_y, sk_c at tk_go n when pk_f or pk_vis is not 0
#   "W n HEX"                      shot_hit's sth_pb's three bytes (in the turbo R's RAM copy of page 1) when they change
# ::m2h4_dt {TICK ...}: on the GT clear course (CLR), an rg_dump9 dump at tk_go TICK + 1 (tick TICK's picture, MAME's
#   snapshot tTICK) named OUT/CLR/m2j3_tTICK, listed in OUT/CLR/m2j3.txt as "D TICK tTICK", with its PREFIX.v9pw (the
#   frame's palette writes: m2j4_lab.tcl's record, here for these dumps), for tools/v9k/m2j4/m2j4_vsmame.py.
# Kinds: m4rA, m4rB: m2replay courses of ::m2h4_rA, ::m2h4_rB's keys, to tick ::m2h4_stop (default 800).
if {[info exists ::m2h4_on]} return
set ::m2h4_on 1
if {![info exists ::m2h4_dt]} { set ::m2h4_dt {} }
if {![info exists ::m2h4_stop]} { set ::m2h4_stop 800 }
proc m2h4_put {line} { set f [open ${::m2c_out}/m2h4_obs.txt a]; puts $f $line; close $f }
proc m2h4_w {a} { expr {[peek $a] | ([peek [expr {$a + 1}]] << 8)} }
proc m2h4_hex {a n} { binary scan [debug read_block memory $a $n] H* h; return $h }
if {[info procs m2h4_arm0] eq ""} { rename k4f_arm m2h4_arm0 }
proc k4f_arm {} { m2h4_arm0; if {[info exists ::m2c_on] && $::m2c_on} { m2h4_arm } }
proc m2h4_arm {} {
    set ::m2h4_pb ""
    set ::m2h4_end 0
    debug set_bp [m2h2_lab pk_set 0x659E] {} m2h4_pk
}
proc m2h4_pk {} {
    if {![info exists ::m2c_go] || !$::m2c_go || $::m2c_ended} return
    m2h4_put [format "K %d rx %d ry %d aim %d" $::m2c_nt [m2h4_w [m2h2_lab rx 0xE02D]] [m2h4_w [expr {[m2h2_lab rx 0xE02D] + 2}]] \
        [peek [m2h2_lab r_aim 0xE037]]]
}
if {[info procs m2h4_tick0] eq ""} { rename m2c_tick m2h4_tick0 }
proc m2c_tick {} {
    m2h4_tick0
    if {![info exists ::m2c_go] || !$::m2c_go || $::m2c_ended} return
    set n $::m2c_nt
    set f [peek [m2h2_lab pk_f 0xCE08]]
    set v [peek [m2h2_lab pk_vis 0xCE09]]
    if {$f || $v} {
        m2h4_put [format "P %d f %02X vis %02X x %d y %d c %02X" $n $f $v [m2h4_w [m2h2_lab pk_x 0xCE0A]] \
            [m2h4_w [m2h2_lab pk_y 0xCE0C]] [peek [m2h2_lab sk_c 0xCE0E]]]
    }
    set pb [m2h4_hex [m2h2_lab sth_pb 0x667B] 3]
    if {$pb ne $::m2h4_pb} { set ::m2h4_pb $pb; m2h4_put "W $n $pb" }
    set t [expr {$n - 1}]
    if {[lsearch -exact $::m2h4_dt $t] >= 0 && [string match *CLR* $::m2c_out]} {
        set nm t[format %05d $t]
        set fo [open [file join $::m2c_out m2j3.txt] a]; puts $fo [format "D %d %s %.4f" $t $nm [machine_info time]]; close $fo
        rg_dump9 [file join $::m2c_out m2j3_$nm] - $t
    }
    if {$::m2c_mode eq "replay" && $n >= $::m2h4_stop && !$::m2h4_end} { set ::m2h4_end 1; after time 0.05 m2c_endf }
}
proc cr2_m4rA {pre o done} { set ::m2c_rkeys $::m2h4_rA; m2h2_koff; cr2_m2replay $pre $o $done }
proc cr2_m4rB {pre o done} { set ::m2c_rkeys $::m2h4_rB; m2h2_koff; cr2_m2replay $pre $o $done }
# --- the palette writes of a dump's frame (tools/v9k/m2j4/m2j4_lab.tcl's m2j4_rec, m2j4_pw and wrappers, the same record)
if {[info procs m2j4_rec] eq ""} {
    set ::m2j4_pwl {}
    set ::m2j4_base {}
    proc m2j4_rec {} {
        set ::m2j4_base [list [machine_info time] [rg_bytes {Sunrise GFX9000 palette} 0 256]]
        set ::m2j4_pwl {}
        if {![info exists ::m2j4_wp] || $::m2j4_wp eq ""} { set ::m2j4_wp [debug set_watchpoint write_io 0x61 {} m2j4_pw] }
    }
    proc m2j4_pw {} {
        if {![info exists ::v9b_st] || $::v9b_st eq "wait"} return
        lappend ::m2j4_pwl [list [machine_info time] [debug read {Sunrise GFX9000 regs} 14] [expr {$::wp_last_value & 255}]]
    }
    rename v9b_in m2h4_in0
    proc v9b_in {} {
        set st0 [expr {[info exists ::v9b_st] ? $::v9b_st : ""}]
        m2h4_in0
        if {$st0 eq "wait" && $::v9b_st eq "vi"} { m2j4_rec }
    }
    rename v9b_write m2h4_write0
    proc v9b_write {} {
        lassign [lindex $::v9b_q 0] prefix frame tick
        set f [open $prefix.v9pw w]
        if {[llength $::m2j4_base] == 2} { puts $f [format "base %.9f %s" [lindex $::m2j4_base 0] [lindex $::m2j4_base 1]] }
        puts $f [format "vi0 %.9f" $::v9b_vi]
        foreach h $::v9b_hi {
            lassign $h il t pal tout
            puts $f [format "hi %d %.9f %s" $il $t [expr {$tout eq "" ? -1 : [format %.9f $tout]}]]
        }
        puts $f [format "vi %.9f" $::v9b_vi2]
        foreach w $::m2j4_pwl { puts $f [format "w %.9f %d %d" {*}$w] }
        close $f
        m2h4_write0
        if {$::v9b_st eq "vi"} {
            m2j4_rec
        } else {
            set ::m2j4_pwl {}
            set ::m2j4_base {}
            if {[info exists ::m2j4_wp] && $::m2j4_wp ne ""} { catch {debug remove_watchpoint $::m2j4_wp}; set ::m2j4_wp "" }
        }
    }
}
# --- (item 2) kind m4qF: m2quiet (GT, seed 41) whose keys are R for the six ticks from a break's next tick (m3_pc set at
# tk_go n: a crate broken in tick n - 1, msx/far6.asm m3_brk): RoboCop walks into the broken crate's place at once.
# "F n pc V x X" at each such tick n (into OUT/QUF/m2h4_obs.txt); his x after each tick: m2c's T lines.
proc cr2_m4qF {pre o done} { set ::m2h2_kind ""; m2h2_koff; set ::m2h4_fon 1; set ::m2h4_fr -1; m2c_kind $pre $o $done QUF quiet $::CR1_G 41 220 }
if {[info procs m2h4_pilot0] eq ""} { rename m2c_pilot m2h4_pilot0 }
proc m2c_pilot {} {
    set k [m2h4_pilot0]
    if {![info exists ::m2h4_fon] || !$::m2h4_fon || ![info exists ::m2c_go] || !$::m2c_go || $::m2c_ended} { return $k }
    set pc [peek [m2h2_lab m3_pc 0xC8E5]]
    if {$pc} {
        set ::m2h4_fr [expr {$::m2c_nt + 5}]
        m2h4_put [format "F %d pc %d x %d" $::m2c_nt $pc [m2h4_w [m2h2_lab rx 0xE02D]]]
    }
    if {$::m2c_nt <= $::m2h4_fr} { return R }
    return $k
}
