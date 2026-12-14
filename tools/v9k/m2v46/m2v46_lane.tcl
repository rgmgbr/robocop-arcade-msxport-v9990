# tools/v9k/m2v46/m2v46_lane.tcl (m2v46, 2026-12-14): test ROM 46's map 2 as the player sees it, on the exact file, in one
# cr2_seq session (lane a). Every course starts a fresh machine with random power-on RAM (v9run.tcl v9r_start:
# rg_ram_random). The courses are m2t45's (tools/v9k/m2t45/lane45.tcl), longer: by play (KRGF, KRGS: the energy kept;
# M2GO, M2GS: the keys muted from fl_go, then the energy at 1 every 5 s on map 2: new lives, the game over) and D4's start
# (TSD, TSDS: the 2 key held at x_game_init for 1 s).
# The pictures: rg_dump9 frames (tools/openmsx_game.tcl: the VRAM at a VI's exit, the bands to the next VI) with m2j4's
# palette writes (PREFIX.v9pw, tools/v9k/m2j4/m2j4_lab.tcl), so tools/v9k/m2j4/m2j4_raster.py renders each on its true
# raster. They are taken at map 2's flow events (m2r_hit's sites: m2r2_cp's labels of FAR34 and FAR30):
#   go     fl_go's first run (map 1's clear, by play): every 0.5 s for 9 s (the closing, round 2's text, READY?)
#   d4     fl_d4i's first run (D4's start): every 0.25 s for 3 s
#   open   m2_open (round 2's opening): 8 frames in a row, then every 0.1 s to 1.6 s (opn), every 1 s to 10 s (play)
#   lclN   m2_lcl (a new life's closing on map 2, the Nth): 8 frames in a row, then every 0.2 s for 1.2 s
#   lopN   m2_lopen (that life's opening): 6 frames in a row, then every 0.2 s for 2 s
#   over   m2_over (map 2's game over): every 0.5 s for 10 s, then every 3 s for 90 s (overb: the record, the title)
#   end    fl_go with st_map 2 (map 2's end): every 0.5 s for 20 s, then every 2 s for 60 s (endb)
#   scXX   each change of the score's byte E445h (its 100,000s and 10,000s digits) on map 2: every 0.3 s, 4 frames
#   p      every 4 s on map 2 from 10 s after the opening
# DIR/<course>/pics/NNNN_TAG (.v9vram .v9regs .v9pal .v9vars .v9bands .v9pw .v9) and DIR/<course>/pics/events.txt ("E"
# lines at the events, "D" lines at each request: time, logic tick, map, score, lives, energy, the camera). m2r's own
# immediate dump series (chgN, lifeN_M, endN, overN: rg_dump9_now) are not written (their state.txt lines are).
# Before sourcing: ::v46_n (the ROM's prefix), ::v46_o (the runs' folder, a trailing /), ::v46_list (the items).
if {[info exists ::v46_on]} return
set ::v46_on 1
set C [file dirname [file dirname [file normalize [info script]]]]
source $C/v9quiet.tcl
source $C/m2a/m2a_tl.tcl; source $C/m2a/m2a_watch.tcl; source $C/m2r/m2r_pl.tcl; source $C/m2r2/m2r2_pl.tcl; source $C/m2r3/m2r3_pl.tcl; source $C/m2r5/m2r5_pl.tcl
source $C/m2ts/ts_pl.tcl
set ::m2j4_nfl 0
source $C/m2j4/m2j4_lab.tcl
# m2r's immediate series off: rg_dump9_now writes only inside rg_dump9's frame (v9b_out)
if {[info procs v46_now0] eq ""} {
    rename rg_dump9_now v46_now0
    set ::v46_ok 0
    proc rg_dump9_now {prefix frame tick} { if {$::v46_ok} { return [v46_now0 $prefix $frame $tick] }; return $prefix }
    rename v9b_out v46_out0
    proc v9b_out {} { set ::v46_ok 1; set r [catch v46_out0 e]; set ::v46_ok 0; if {$r} { error $e } }
}
set ::v46_cid 0
set ::v46_k 0
set ::v46_next ""
proc v46_put {s} { if {$::v46_dd eq ""} return; if {[catch {set f [open $::v46_dd/events.txt a]; puts $f $s; close $f}]} { catch {close $f} } }
proc v46_st {} {
    format "t %.4f nt %d map %d score %02X%02X%02X%02X lives %d en %d camxw %d camyw %d" [machine_info time] \
        [expr {[info exists ::v9r_nt] ? $::v9r_nt : -1}] [peek 0xE2DA] [peek 0xE444] [peek 0xE445] [peek 0xE446] [peek 0xE447] \
        [peek 0xE0BF] [peek 0xE070] [k4f_w16 0x3911] [k4f_w16 0x3913]
}
proc v46_mark {tag} { v46_put "E $tag [v46_st]" }
proc v46_d {tag {cid -1}} {
    if {$cid >= 0 && $cid != $::v46_cid} return
    incr ::v46_k
    set p [format "%s/%04d_%s" $::v46_dd $::v46_k $tag]
    rg_dump9 $p - [expr {[info exists ::v9r_nt] ? $::v9r_nt : -1}]
    v46_put "D [format %04d_%s $::v46_k $tag] [v46_st]"
}
proc v46_fr {tag k} { for {set i 0} {$i < $k} {incr i} { v46_d $tag } }
proc v46_ser {tag n dt} {
    set c $::v46_cid
    for {set i 0} {$i < $n} {incr i} { after time [expr {$i * $dt}] [list v46_d $tag $c] }
}
proc v46_per {c} {
    if {$c != $::v46_cid} return
    if {[peek 0xE2DA] == 2} { v46_d p $c }
    after time 4 [list v46_per $c]
}
proc v46_sc {} {
    if {[peek 0xE2DA] != 2} return
    set v [expr {$::wp_last_value & 255}]
    if {$v == $::v46_sv} return
    set ::v46_sv $v
    v46_mark [format "score_E445 %02X" $v]
    v46_ser [format sc%02X $v] 4 0.3
}
proc v46_ev {n} {
    set c $::v46_cid
    switch -- $n {
        fl_go {
            if {[peek 0xE2DA] == 2} {
                if {![info exists ::v46_e(end)]} { set ::v46_e(end) 1; v46_mark end; v46_ser end 40 0.5; after time 20 [list v46_ser endb 30 2.0] }
            } elseif {![info exists ::v46_e(go)]} { set ::v46_e(go) 1; v46_mark go; v46_ser go 18 0.5 }
        }
        fl_d4i { if {![info exists ::v46_e(d4)]} { set ::v46_e(d4) 1; v46_mark d4; v46_ser d4 12 0.25 } }
        m2_open {
            if {![info exists ::v46_e(open)]} {
                set ::v46_e(open) 1; v46_mark open; v46_fr open 8
                after time 0.14 [list v46_ser opn 15 0.1]
                after time 2 [list v46_ser play 9 1.0]
                after time 10 [list v46_per $c]
            }
        }
        m2_lcl { incr ::v46_lc; v46_mark lcl$::v46_lc; v46_fr lcl$::v46_lc 8; after time 0.14 [list v46_ser lcl${::v46_lc}s 6 0.2] }
        m2_lopen { v46_mark lop$::v46_lc; v46_fr lop$::v46_lc 6; after time 0.11 [list v46_ser lop${::v46_lc}s 10 0.2] }
        m2_over { if {![info exists ::v46_e(over)]} { set ::v46_e(over) 1; v46_mark over; v46_ser over 20 0.5; after time 10 [list v46_ser overb 30 3.0] } }
        m2_eclose { if {![info exists ::v46_e(eclose)]} { set ::v46_e(eclose) 1; v46_mark eclose } }
    }
}
if {[info procs v46_hit0] eq ""} {
    rename m2r_hit v46_hit0
    proc m2r_hit {n} { v46_hit0 $n; if {[catch {v46_ev $n} e]} { v46_put "X $n $e" } }
    rename m2r_conm v46_conm0
    proc m2r_conm {cmd code result op} {
        v46_conm0 $cmd $code $result $op
        if {[llength $cmd] < 2 || $code != 0} { return }
        incr ::v46_cid
        array unset ::v46_e
        set ::v46_lc 0
        set ::v46_sv -1
        set ::v46_dd $::v46_next
        if {$::v46_dd ne ""} { file mkdir $::v46_dd; v46_put "C $::v46_cid [lindex $cmd 1]" }
        debug set_watchpoint write_mem 0xE445 {} v46_sc
    }
}
set ::v46_dd ""
# the courses: NAME machine seed end, and m2r's switches
proc v46_go {o name} { set ::v46_next ${o}$name/pics }
proc cr2_v46krgf {pre o done} { v46_go $o KRGF; set ::m2r_d4 0; set ::m2r_q 0; set ::m2r_go 0; cr5_kr1 $pre $o $done KRGF $::CR1_G 41 600 0 1 }
proc cr2_v46krgs {pre o done} { v46_go $o KRGS; set ::m2r_d4 0; set ::m2r_q 0; set ::m2r_go 0; cr5_kr1 $pre $o $done KRGS $::CR1_S 43 600 0 1 }
proc cr2_v46go {pre o done} { v46_go $o M2GO; set ::m2r_d4 0; set ::m2r_q 1; set ::m2r_go 1; cr5_kr1 $pre $o $done M2GO $::CR1_G 41 290 0 1 }
proc cr2_v46gs {pre o done} { v46_go $o M2GS; unset -nocomplain ::m2r2_on; set ::m2r_d4 0; set ::m2r_q 1; set ::m2r_go 1; cr5_kr1 $pre $o $done M2GS $::CR1_S 41 290 0 1 }
proc cr2_v46d4 {pre o done} { v46_go $o TSD; set ::m2r_d4 1; set ::m2r_q 0; set ::m2r_go 0; cr5_kr1 $pre $o $done TSD $::CR1_G 41 230 0 1 }
proc cr2_v46d4s {pre o done} { v46_go $o TSDS; set ::m2r_d4 1; set ::m2r_q 0; set ::m2r_go 0; cr5_kr1 $pre $o $done TSDS $::CR1_S 41 230 0 1 }
set N $::v46_n
set O $::v46_o
file mkdir $O
m2r2_cp $N.far34.labels $N.far30.labels
m2a_watch_on ${O}maps.txt -1
m2r_cov_on ${O}cov.txt
set ::ts_sfx 0x44C2
set ::ts_tk 0x41D8
ts_sites $N.far34.labels $N.far30.labels
lappend ::ts_x [list [ts_lab $N.far34.labels m2s_arm] 60 m2s_arm] [list [ts_lab $N.far34.labels m2st9] 60 m2st9]
ts_on ${O}ts.txt
cr2_seq $::v46_list ${O}lane.done
