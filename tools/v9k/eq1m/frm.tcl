# tools/v9k/eq1m/frm.tcl (EQ1, 2026-12-21): what the V9990's frame interrupt does that round 1's does not, seen at the bank registers, the
# palette port and the stack, with the two video chips drifting as on a real machine. Part of a ::bn_hook of tools/v9k/bn2/bn2.tcl:
#   set ::fm_o FOLDER; source .../tools/v9k/eq1m/frm.tcl; fm_on
# Before it, optionally:
#   ::fm_drift N   every N frames of the V9958 one of 313 lines (R#9 bit 1, the chip's alone): its blank 51 lines on in the V9990's picture.
#                  40: a third of a frame a second, as a tester's machine drifted (docs/V9990_PLAN.md, test ROM 31); 0: openMSX's one phase
#   ::fm_hi 1      watch the reads of B800h-BFFFh while the sound's bank stands at 8000h (an MSX Pico+ shows the SCC there); slow
#   ::fm_wp S      from the play's start on another weapon in his hands every S seconds (weapon 3's pen comes and goes); 0: never
#   ::fm_ask S     an effect asked every S seconds (the SCC's, so that refills run); 0: never
#   ::fm_poke S    (a stress) every S seconds m4_wpn 5: the HUD's pens and STAGE CLEAR's entries once more; 0: never
# FOLDER/frm.txt, a line each:
#   M t pc bank gate line   the frame's work (V9_BUSY 1) maps a bank by the main program's way (map8, mapa, fx_far); gate 1: amid a refill
#   P t line pc a8 n        palette bytes written on lines 212-226 (the drawn border): how many in a row
#   R t line pc v           R#13 written in play, and at which line of the V9990's frame
#   H pc a8 aA addr n       (fm_hi) a read above B800h with bank 3Fh at 8000h: code when addr is about pc; counted, written at the end
#   S t where playM deep left   the main stack's deepest byte since the last restart (CE52h: none left): at each restart, and at the end; M the map
#                           last played meanwhile (st_map: 1 round 1, 2 round 2, 4 round 4, 3 round 5), - none: a screen, the bonus round; then the
#                           runs of written bytes: the last one is the stack, one apart from it is data
#   B map line t            the latest line of the V9990's frame (262: the next picture's first) at which the blank's work ended in a round's play
#                           (V9_HOLD 0: not at a restart, the display off)
#   Z ...                   the counts at the end
foreach {v d} {fm_drift 40 fm_hi 0 fm_wp 0 fm_ask 0 fm_poke 0} { if {![info exists ::$v]} { set ::$v $d } }
set ::FM_LN [expr {1368.0 / 21477270.0}]
set ::FM_LO 0xCE52
set ::FM_HI 0xCFCE
proc fm_put {s} { puts $::fm_f $s }
proc fm_line {} {
    set n [expr {([machine_info time] - $::fm_t0) / $::FM_LN}]
    expr {$n - 262 * int(floor($n / 262))}
}
proc fm_first {} {
    set vr [expr {[debug read ioports 0x65] & 0x40}]
    if {$::fm_vr && !$vr} { set ::fm_t0 [machine_info time]; debug remove_condition $::fm_cd }
    set ::fm_vr $vr
}
proc fm_gate {} { expr {[peek 0xCFD0] == 0xE9 && [peek 0xCFD1] == 0xCF} }
proc fm_main {} {
    set p [reg PC]
    expr {($p >= $::FM_M8 && $p <= $::FM_M8 + 7) || ($p >= $::FM_MA && $p <= $::FM_MA + 7) || ($p >= $::FM_FK && $p <= $::FM_FG + 14)}
}
proc fm_bank {w v} {
    if {$::fm_up && ([peek 0xCE0F] & 1) && [fm_main]} {
        set g [fm_gate]
        incr ::fm_nm; incr ::fm_ng $g
        fm_put [format "M %.5f %04X %s%02X %d %.1f" [machine_info time] [reg PC] $w $v $g [fm_line]]
    }
}
proc fm_b8 {} { set ::fm_a8 $::wp_last_value; fm_bank 8 $::wp_last_value }
proc fm_bA {} { set ::fm_aA $::wp_last_value; fm_bank A $::wp_last_value }
proc fm_pal {} {
    set l [fm_line]
    if {$l < 211.9 || $l >= 226.9 || $::fm_t0 == 0 || [peek 0xCE05] == 2 || [peek 0xCFD0] == 0} return
    set t [machine_info time]
    if {$t - $::fm_pt > 0.002} { fm_pflush; set ::fm_pl [format "P %.5f %.1f %04X %02X" $t $l [reg PC] $::fm_a8]; set ::fm_pn 0 }
    set ::fm_pt $t
    incr ::fm_pn; incr ::fm_np
}
proc fm_pflush {} { if {$::fm_pn} { fm_put "$::fm_pl $::fm_pn"; set ::fm_pn 0 } }
proc fm_sel {} { set ::fm_reg $::wp_last_value }
proc fm_dat {} {
    if {($::fm_reg & 63) == 13 && [peek 0xCE05] != 2} { fm_put [format "R %.5f %.1f %04X %02X" [machine_info time] [fm_line] [reg PC] $::wp_last_value]; incr ::fm_nr }
    if {!($::fm_reg & 128)} { set ::fm_reg [expr {($::fm_reg & 192) | (($::fm_reg + 1) & 63)}] }
}
proc fm_read {} {
    set k [format "%04X %02X %02X %04X" [reg PC] $::fm_a8 $::fm_aA $::wp_last_address]
    if {[info exists ::fm_h($k)]} { incr ::fm_h($k) } elseif {[array size ::fm_h] < 400} { set ::fm_h($k) 1 }
}
proc fm_fill {} {
    set ::fm_up 1                                       ;# (from a start to here page 3 is the power-on's, or the last game's: V9_BUSY says nothing)
    set sp [expr {[reg SP] - 8}]
    if {$sp <= $::FM_LO || $sp > $::FM_HI} return
    for {set a $::FM_LO} {$a < $sp} {incr a} { poke $a 0xA5 }
    set ::fm_st 1
}
proc fm_deep {why} {
    if {!$::fm_st} return
    set ::fm_st 0
    set w {}                                            ;# the runs of written bytes, 8 kept ones or more between two
    set k 8
    for {set a $::FM_LO} {$a < $::FM_HI} {incr a} {
        if {[peek $a] == 0xA5} { incr k; continue }
        if {$k >= 8} { lappend w $a $a } else { set w [lreplace $w end end $a] }
        set k 0
    }
    set a [expr {[llength $w] ? [lindex $w end-1] : $::FM_HI}]
    set t {}
    foreach {x y} $w { lappend t [format %04X-%04X $x $y] }
    fm_put [format "S %.5f %s play%s %04X %d %s" [machine_info time] $why $::fm_pm $a [expr {$a - $::FM_LO}] $t]
    set ::fm_pm -
}
proc fm_busy {} {
    if {$::wp_last_value != 0 || $::fm_t0 == 0 || !$::fm_up || [peek 0xCE05] != 0} return
    set l [fm_line]
    set m [peek $::rg_label(st_map)]
    set ::fm_pm $m
    if {$l < 200} { set l [expr {$l + 262}] }
    if {![info exists ::fm_bl($m)] || $l > [lindex $::fm_bl($m) 0]} { set ::fm_bl($m) [list $l [machine_info time]] }
}
proc fm_vbl {} {
    if {$::fm_c == 1} { debug write {VDP regs} 9 [expr {[debug read {VDP regs} 9] & ~2}] }
    if {[incr ::fm_c] > $::fm_drift} { set ::fm_c 1; debug write {VDP regs} 9 [expr {[debug read {VDP regs} 9] | 2}] }
}
proc fm_play {} { expr {[peek 0xCE05] == 0 && [peek $::rg_label(isr_own)] == 1 && [peek $::rg_label(front_mode)] == 0} }
proc fm_weapon {} {
    if {[peek 0xCE05] == 0} { poke $::rg_label(wp_cur) [lindex {3 0 3 1} [expr {[incr ::fm_wn] & 3}]] }
    after time $::fm_wp fm_weapon
}
proc fm_sound {} {
    if {[peek 0xCE05] != 2} {
        set t [peek $::rg_label(sfx_qt)]
        poke [expr {$::rg_label(sfx_qb) + $t}] [lindex {0x0A 0x47 0x48 0x0B 0x1D 0x3F} [expr {[incr ::fm_sn] % 6}]]
        poke $::rg_label(sfx_qt) [expr {($t + 1) & 7}]
    }
    after time $::fm_ask fm_sound
}
proc fm_stress {} {
    if {[peek 0xCE05] == 0} { debug write {Main RAM} [expr {9 * 16384 + 0x1B92}] 5; incr ::fm_sk }
    after time $::fm_poke fm_stress
}
proc fm_on {} {
    file mkdir $::fm_o
    set ::fm_f [open [file join $::fm_o frm.txt] w]
    fconfigure $::fm_f -buffering line
    foreach {v d} {fm_pm - fm_up 0 fm_ended 0 fm_t0 0 fm_vr 0 fm_nm 0 fm_ng 0 fm_np 0 fm_nr 0 fm_pn 0 fm_pt 0 fm_pl "" fm_reg 0 fm_a8 0 fm_aA 0 fm_st 0 fm_c 0 fm_wn 0 fm_sn 0 fm_sk 0} { set ::$v $d }
    array unset ::fm_h; array unset ::fm_bl
    set ::FM_M8 $::rg_label(map8); set ::FM_MA $::rg_label(mapa); set ::FM_FK $::rg_label(fk_map); set ::FM_FG $::rg_label(fk_go)
    set ::fm_cd [debug set_condition 1 fm_first]
    debug set_watchpoint write_mem 0x9000 1 fm_b8
    debug set_watchpoint write_mem 0xB000 1 fm_bA
    debug set_watchpoint write_io 0x61 1 fm_pal
    debug set_watchpoint write_io 0x64 1 fm_sel
    debug set_watchpoint write_io 0x63 1 fm_dat
    debug set_watchpoint write_mem 0xCE0F 1 fm_busy
    if {$::fm_hi} { debug set_watchpoint read_mem {0xB800 0xBFFF} {$::fm_a8 == 0x3F} fm_read }
    debug set_bp $::rg_label(restart) 1 {fm_deep restart; set ::fm_up 0}
    bn_bp 34 fl_rs {fm_deep fl_rs}
    debug set_bp $::rg_label(rs_det) 1 fm_fill
    if {$::fm_drift} { debug probe set_bp VDP.IRQvertical {[debug probe read VDP.IRQvertical]} fm_vbl }
    if {$::fm_wp} { after time 30 fm_weapon }
    if {$::fm_ask} { after time 30 fm_sound }
    if {$::fm_poke} { after time 32 fm_stress }
    catch {rename fm_done0 {}}                          ;# (a course may end before ::bn_end: bn_done, bn2.tcl's own, once a run)
    rename bn_done fm_done0
    proc bn_done {} { fm_end; fm_done0 }
}
proc fm_end {} {
    if {$::fm_ended} return
    set ::fm_ended 1
    fm_pflush
    fm_deep end
    foreach m [lsort [array names ::fm_bl]] { fm_put [format "B %d %.1f %.5f" $m {*}$::fm_bl($m)] }
    foreach k [lsort [array names ::fm_h]] { fm_put "H $k $::fm_h($k)" }
    fm_put [format "Z banks %d gated %d border %d r13 %d high %d end %.3f vbl %d map %d pokes %d" $::fm_nm $::fm_ng $::fm_np $::fm_nr [array size ::fm_h] [machine_info time] [peek $::rg_label(vbl_count)] [peek $::rg_label(st_map)] $::fm_sk]
    close $::fm_f
}
