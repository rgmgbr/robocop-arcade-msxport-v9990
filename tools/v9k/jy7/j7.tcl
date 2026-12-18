# tools/v9k/jy7/j7.tcl (jy7, 2026-12-18): what the arena's pictures were built from, and the V9990 as it shows them, for
# tools/v9k/jy7/j7cmp.py (against jy3's model) and j7sheet.py. A part of a ::bn_hook of tools/v9k/bn2/bn2.tcl, after the pilot's.
# Set before it:
#   ::j7_every   one picture in so many is kept, from the boss point on (default 8; 1: every one; 0: none but the bursts')
#   ::j7_burst   {EXPR N ...}: from the first picture at whose end EXPR holds (a Tcl expression on the numbers below), N pictures in a row
#   ::j7_max     no more than so many in all (default 600)
# Each kept picture n: OUT/pNNNNN.v9vram, .v9regs, .v9pal (rg_dump9_now, 3.5 ms after the blank that first shows it), .j7 (its state,
# as Python reads it: one "key value ..." a line, the objects drawn in their order from page 0's ent_rec and pic_rec).
# The numbers for EXPR (as [j7 NAME]): pic, ar, ph, t (ED_PH, its ticks), on0, x0, f0, fl0, hp0 and 1 (the vehicles), st (his state).
if {![info exists ::j7_every]} { set ::j7_every 8 }
if {![info exists ::j7_burst]} { set ::j7_burst {} }
if {![info exists ::j7_max]} { set ::j7_max 600 }
bn_labels 39                    ;# (each run anew: the ROMs of a session differ)
bn_labels 35
bn_labels 31
set ::j7_n 0                    ;# the pictures built from the boss point on
set ::j7_k 0                    ;# those kept
set ::j7_run 0                  ;# pictures left of a burst
set ::j7_l {}
set ::j7_pend {}
set ::j7_g0 [expr {$::rg_label(tc_slot) + 64}]
set ::j7_rb [expr {$::rg_label(tc_slot) + 512}]
proc j7_w {a} { expr {[peek $a] + 256 * [peek [expr {$a + 1}]]} }
proc j7_s {v} { expr {$v > 32767 ? $v - 65536 : $v} }
proc j7 {n} {
    switch -regexp $n {
        ^pic$ { return $::j7_n }
        ^ar$ { return [peek $::bl39(M4_AR)] }
        ^ph$ { return [peek $::rg_label(ED_PH)] }
        ^t$ { return [j7_w [expr {$::rg_label(ED_PH) + 3}]] }
        ^st$ { return [peek $::rg_label(r_state)] }
        ^arst$ { return [peek $::rg_label(AR_ST)] }
        ^on { return [peek [expr {$::j7_g0 + 48 * [string index $n end]}]] }
        ^x { return [j7_w [expr {$::j7_g0 + 48 * [string index $n end] + 2}]] }
        ^fl { return [peek [expr {$::j7_g0 + 48 * [string index $n end] + 21}]] }
        ^f { return [peek [expr {$::j7_g0 + 48 * [string index $n end] + 12}]] }
        ^hp { return [peek [expr {$::j7_g0 + 48 * [string index $n end] + 20}]] }
        default { return [peek $::bl39($n)] }
    }
}
proc j7_start {} {
    set ::j7_l {}
}
proc j7_ent {} {                ;# page 0's ent_rec: HL = the number
    if {[peek $::rg_label(st_map)] != 4} return
    lappend ::j7_l [list [reg HL] [j7_s [j7_w $::bl31(ax16)]] [j7_s [j7_w $::bl31(ay16)]] [peek $::bl35(G_ON)]]
}
proc j7_rob {} {                ;# m4r_u: HL = a place in the head's table DE
    set d [reg DE]
    set n [expr {$d == 0x8000 + $::bl35(P4_BODY) ? "BODY+[reg HL]" : $d == 0x8000 + $::bl35(P4_ROBO) ? "ROBO+[reg HL]" : "?$d+[reg HL]"}]
    lappend ::j7_l [list $n [j7_s [j7_w $::bl31(ax16)]] [j7_s [j7_w $::bl31(ay16)]] [peek $::bl35(G_ON)]]
}
proc j7_mark {m} { lappend ::j7_l $m }
proc j7_end {} {                ;# the list is whole
    if {[peek $::rg_label(ED_PH)] == 0} return
    incr ::j7_n
    set want [expr {$::j7_every && $::j7_n % $::j7_every == 0}]
    if {$::j7_run > 0} { incr ::j7_run -1; set want 1 }
    set i 0
    foreach {e n} $::j7_burst {
        if {[expr $e]} {
            set ::j7_burst [lreplace $::j7_burst $i [expr {$i + 1}]]
            set ::j7_run [expr {$::j7_run > $n ? $::j7_run : $n}]
            bn_log "j7 burst $e at picture $::j7_n"
            set want 1
            break
        }
        incr i 2
    }
    if {!$want || $::j7_k >= $::j7_max} { set ::j7_pend {}; return }
    set s "pic $::j7_n\n"
    append s "time [format %.5f [machine_info time]]\n"
    append s "cam [j7_w $::bl31(camxw)] [j7_w $::bl31(camyw)]\n"
    append s "nsat [peek $::bl31(nsat)]\n"
    append s "hud $::j7_hud\n"
    append s "flow [peek $::rg_label(flow)] hold [peek $::bl35(V9_HOLD)]\n"
    foreach v {ar ph t st arst} { append s "$v [j7 $v]\n" }
    append s "npic [j7_w $::bl31(v9_npic)]\n"
    append s "tk [peek $::rg_label(cr_tk)]\n"
    foreach k {0 1} { append s "g$k [rg_bytes memory [expr {$::j7_g0 + 48 * $k}] 48]\n" }
    foreach k {m7_ld m7_bd m7_cp m7_mv m7_md0 m7_md1 m7_as m7_cs m7_qt m7_r13 m7_cvn m7_beh} { append s "$k [peek $::bl39($k)]\n" }
    append s "m7_w [rg_bytes memory $::bl39(m7_w) 4]\n"
    append s "m7_fd [rg_bytes memory $::bl39(m7_fd) 2]\n"
    append s "xs [rg_bytes memory $::bl39(M7_XS) 32]\n"
    append s "ex [rg_bytes memory $::rg_label(EX4) 64]\n"
    append s "m7_kr [rg_bytes memory $::bl39(m7_kr) 8]\n"
    append s "lines [rg_bytes memory $::bl31(LINECNT) 212]\n"
    append s "ar_blk [rg_bytes memory 0xC080 45]\n"
    foreach o $::j7_l { append s "o $o\n" }
    set ::j7_pend [list $::j7_k $s]
    incr ::j7_k
}
proc j7_vbl {} {                ;# the blank that shows it
    if {$::j7_pend eq ""} return
    lassign $::j7_pend k s
    set ::j7_pend {}
    after time 0.0035 [list j7_dump $k $s]
}
proc j7_dump {k s} {
    set p [file join $::bn_o [format p%05d $k]]
    rg_dump9_now $p - -
    set f [open $p.j7 w]
    puts $f $s
    close $f
}
set ::j7_hud 0
debug set_bp $::bl35(m4_pic) {} j7_start
debug set_bp $::bl35(m4_walk) {} {set ::j7_hud [peek $::bl31(nsat)]}
debug set_bp $::bl31(ent_rec) {} j7_ent
debug set_bp $::bl35(m4r_u) {} j7_rob
debug set_bp $::bl39(m7p_l3) {} {j7_mark L3}
debug set_bp $::bl39(m7p_l2) {} {j7_mark L2}
bn_bp 39 m7r22 {j7_mark R1}
bn_bp 39 m7_tip {j7_mark TIP}
bn_bp 39 m7n1 {j7_mark END; j7_end}
debug set_bp $::bl39(m7p_vbl) {} j7_vbl
# ::j7_frames  {NAME EXPR N ...}: from the first picture at whose end EXPR holds, N frames of the screen in a row (bn_shot: each from
#   its first line to its last, with the palette and R#13 of every line): OUT/NAME_fNNN.*, for tools/v9k/jy7/j7frames.py
if {![info exists ::j7_frames]} { set ::j7_frames {} }
proc j7_fr {} {
    set i 0
    foreach {nm e n} $::j7_frames {
        if {[expr $e]} {
            set ::j7_frames [lreplace $::j7_frames $i [expr {$i + 2}]]
            bn_log "j7 frames $nm at picture $::j7_n"
            for {set k 0} {$k < $n} {incr k} { bn_shot [file join $::bn_o [format "%s_f%03d" $nm $k]] j7_fst }
            return
        }
        incr i 3
    }
}
proc j7_fst {} {                ;# a frame's state: the picture shown, the moment
    set s "npic [j7_w $::bl31(v9_npic)] ready [peek $::bl31(v9_ready)]"
    foreach v {ar ph t st arst on0 x0 fl0 on1 x1 fl1 m7_cp m7_mv m7_md0 m7_md1 m7_cs} { append s " $v [j7 $v]" }
    return $s
}
if {$::j7_frames ne ""} { debug set_bp $::bl35(m4_pic) {} j7_fr }
# ::j7_bursts  {NAME EXPR N ...}: the same trigger, N frames in a row by tools/v9k/jy4/burst.tcl (smaller, lighter): OUT/NAME.jyb, for
#   tools/v9k/jy4/fastp1.py and tools/v9k/jy7/j7burst.py. One at a time: the next one waits for the one that runs.
if {![info exists ::j7_bursts]} { set ::j7_bursts {} }
proc j7_bu {} {
    if {$::jb_on} return
    set i 0
    foreach {nm e n} $::j7_bursts {
        if {[expr $e]} {
            set ::j7_bursts [lreplace $::j7_bursts $i [expr {$i + 2}]]
            bn_log "j7 burst $nm at picture $::j7_n [j7_fst]"
            jb_now $nm $n
            return
        }
        incr i 3
    }
}
if {$::j7_bursts ne ""} {
    source [file join $::J tools/v9k/jy4/burst.tcl]
    debug set_bp $::bl35(m4_pic) {} j7_bu
}
# ::j7_kills   {EXPR ...}: at the first picture's start where EXPR holds his energy goes (he dies at the rules' next tick); the pilot's
#   keeping of his energy waits until he is back
# ::j7_lcl N   at each new life's closing (FAR35's r4_lcl) a burst of N frames: OUT/dK.jyb
if {![info exists ::j7_kills]} { set ::j7_kills {} }
if {![info exists ::j7_lcl]} { set ::j7_lcl 0 }
set ::j7_kn 0
set ::j7_kw 0
proc j7_kill {} {
    if {$::j7_kw} {
        if {[j7 st] != 6 && [peek $::rg_label(r_energy)] > 1} { set ::j7_kw 0; set ::r4_keep 1; bn_log "j7 back [j7_fst]" }
        return
    }
    if {$::j7_kills eq ""} return
    if {[expr [lindex $::j7_kills 0]]} {
        set ::j7_kills [lrange $::j7_kills 1 end]
        set ::r4_keep 0
        poke $::rg_label(r_energy) 0
        poke $::rg_label(r_invul) 0
        set ::j7_kw 1
        bn_log "j7 kill [j7_fst]"
    }
}
if {$::j7_kills ne ""} { debug set_bp $::bl35(m4_pic) {} j7_kill }
proc j7_lclb {} { if {!$::jb_on} { incr ::j7_kn; bn_log "j7 closing $::j7_kn [j7_fst]"; jb_now d$::j7_kn $::j7_lcl } }
if {$::j7_lcl} {
    source [file join $::J tools/v9k/jy4/burst.tcl]
    bn_bp 35 r4_lcl j7_lclb
}
