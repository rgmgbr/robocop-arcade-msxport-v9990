# tools/v9k/m2r4/m2r4_pl.tcl (m2r4, 2026-12-13): the name entry after a record on map 2, by keys and with no key, for a
# cr2_seq session (sourced after tools/v9k/m2r3/m2r3_pl.tcl; m2r3_cp must count FAR15's x_bt_entry).
#   kinds: m4go (m2r's m2rgo on the FS-A1GT: a name typed, ::m2r4_name) and m4gs (m2r2's m2r2gs on the FS-A1ST: no key, TIME
#   runs out), each with band dumps on map 2 every ::m2r4_pev-th VBL (m2r3_pdf: DIR/bands, for tools/v9k/m2k/m2k_caps.py);
#   m4pp: m2r's poison course (m2rpp) with nothing of this file's.
#   At x_bt_entry's first run in an m4 course: the walk's keys are dropped for the rest of the course (rg_press returns at
#   once: the attract after the entry runs undisturbed), and V9990 dumps (rg_dump9_now) at the times of ::m2r4_et after it
#   into DIR/entryN/eSSSS (the time x 100), with "E t ..." lines (the entry's RAM: TIME, the letter's index, the letters
#   left, the record's name) in DIR/entryN/entry.txt. In m4go the name is typed as a player types it (msx/far15.asm
#   be_frame: right held moves the letter $20 an arcade frame, 8 frames a letter, from A; the attack takes it): each letter
#   by right held for its frames from the last one's (with half a letter more for the first: the middle of its window),
#   then the attack.
set ::m2r4_mode off
set ::m2r4_drop 0
set ::m2r4_name MSX
set ::m2r4_pev 60
set ::m2r4_et {0.30 0.60 1.00 2.00 2.90 3.30 4.30 4.70 5.70 6.10 6.50 7.00 8.00 9.00 10.00 11.00 12.00 14.00 16.00 18.00 20.00 22.00 23.00 24.00 25.00 26.00 27.00 28.00 30.00 32.00 34.00 36.00 40.00}
proc cr2_m4go {pre o done} { set ::m2r4_hb 0; set ::m2r4_tgrec 0; set ::m2r4_mode type; set ::m2r4_drop 0; set ::m2r3_pon 1; set ::m2r3_pev $::m2r4_pev; cr2_m2rgo $pre $o $done }
proc cr2_m4gs {pre o done} { set ::m2r4_hb 0; set ::m2r4_tgrec 0; set ::m2r4_mode idle; set ::m2r4_drop 0; set ::m2r3_pon 1; set ::m2r3_pev $::m2r4_pev; cr2_m2r2gs $pre $o $done }
proc cr2_m4pp {pre o done} { set ::m2r4_hb 0; set ::m2r4_tgrec 0; set ::m2r4_mode off; set ::m2r4_drop 0; set ::m2r3_pon 0; cr2_m2rpp $pre $o $done }
# m4hb (item 2): m4go with the score put at 123,400 (BCD 00 12 34 00) at map 2's ::m2r4_hbv-th VBL (counted at m2r3_pdf's
# interrupt while st_map is 2): the score's 100,000s (block A's column 5) and HI's (block B's column 15: HI is the score past
# 50,000) shown. Band dumps (m2r3_bdump: DIR/bands/hbC_K, m2k_dumps.txt's lines) K VBLs after the poke, K in ::m2r4_hbk,
# instead of m4go's every ::m2r4_pev-th; "H t ..." in DIR/bands/m2r4_hb.txt. Its game over has a record: the entry, typed.
set ::m2r4_hb 0
set ::m2r4_hbn 0
set ::m2r4_hbv 400
set ::m2r4_hbk {1 3 5 7 9 13 25 51 101 201 401}
proc cr2_m4hb {pre o done} { cr2_m4go $pre $o $done; set ::m2r4_hb 1; set ::m2r4_hbn 0; set ::m2r3_pev 1000000 }
if {[info procs m2r3_pdf_m2r4] eq ""} {
    rename m2r3_pdf m2r3_pdf_m2r4
    proc m2r3_pdf {} {
        m2r3_pdf_m2r4
        if {!$::m2r4_hb || [peek 0xE2DA] != 2} return
        incr ::m2r4_hbn
        set k [expr {$::m2r4_hbn - $::m2r4_hbv}]
        if {$k == 0} {
            poke 0xE444 0x00; poke 0xE445 0x12; poke 0xE446 0x34; poke 0xE447 0x00
            file mkdir [file join [file dirname $::m2r_cout] bands]
            set f [open [file join [file dirname $::m2r_cout] bands m2r4_hb.txt] a]
            puts $f [format "H %.4f score 00123400 (VBL %d of map 2)" [machine_info time] $::m2r4_hbn]
            close $f
        }
        if {[lsearch -exact $::m2r4_hbk $k] >= 0} { m2r3_bdump hb$::m2r_cn hb$::m2r_cn\_$k $k }
    }
}
proc m2r4_press {k} { if {[info procs m2r_press0_orig] ne ""} { m2r_press0_orig $k } else { cr2_press0 $k } }
proc m2r4_rgpi {} {
    if {[info procs m2r4_rgp0] ne ""} return
    rename rg_press m2r4_rgp0
    proc rg_press {keys} { if {$::m2r4_drop} return; m2r4_rgp0 $keys }
}
proc m2r4_w16 {a} { expr {[peek $a] | ([peek [expr {$a + 1}]] << 8)} }
proc m2r4_state {cn tag} {
    # BT_W = C400h (msx/far15.asm): be_idx +389, be_tim +391, be_d3 +393, be_cur +394
    set cur [m2r4_w16 0xC58A]
    set nm {}
    for {set i 0} {$i < 8} {incr i} { append nm [format %02X [peek [expr {0xF41F + 16 * [peek 0xF4C8] + $i}]]] }
    set f [open [file join $::m2r4_e($cn) entry.txt] a]
    puts $f [format "E %s %.4f idx %04X tim %04X d3 %d cur %04X rank %d name %s keys %s" $tag [machine_info time] [m2r4_w16 0xC585] \
        [m2r4_w16 0xC587] [peek 0xC589] $cur [peek 0xF4C8] $nm [expr {[info exists ::m2r4_k] ? $::m2r4_k : "-"}]]
    close $f
}
proc m2r4_edump {cn s} {
    if {$cn != $::m2r_cn} return
    m2r4_state $cn [format d%.2f $s]
    rg_dump9_now [file join $::m2r4_e($cn) [format e%04d [expr {round($s * 100)}]]] - $s
}
proc m2r4_key {cn k} {
    if {$cn != $::m2r_cn} return
    set ::m2r4_k $k
    m2r4_press $k
    m2r4_state $cn [expr {$k eq "" ? "up" : "k$k"}]
}
proc m2r4_type {cn name} {
    # the arcade's frame: 1 / 57.444853 s; a letter: 8 frames of right held ($20 a frame on the 8.8 index)
    set fr [expr {1.0 / 57.444853}]
    set t 1.0
    set last 0
    set first 1
    foreach ch [split $name ""] {
        set n [string first $ch "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 "]
        set frames [expr {8 * ($n - $last) + ($first ? 4 : 0)}]
        if {$frames > 0} {
            after time $t [list m2r4_key $cn R]
            set t [expr {$t + $frames * $fr}]
            after time $t [list m2r4_key $cn {}]
            set t [expr {$t + 0.25}]
        }
        after time $t [list m2r4_key $cn A]
        after time [expr {$t + 0.10}] [list m2r4_key $cn {}]
        set t [expr {$t + 0.40}]
        set last $n
        set first 0
    }
}
if {[info procs m2r_hit_m2r4] eq ""} {
    rename m2r_hit m2r_hit_m2r4
    proc m2r_hit {n} {
        m2r_hit_m2r4 $n
        if {$n ne "x_bt_entry" || $::m2r4_mode eq "off" || [info exists ::m2r4_e($::m2r_cn)]} return
        set cn $::m2r_cn
        set ::m2r4_e($cn) [file join [file dirname $::m2r_cout] entry$cn]
        file mkdir $::m2r4_e($cn)
        m2r4_rgpi
        set ::m2r4_drop 1
        m2r4_press {}
        m2r4_state $cn start
        foreach s $::m2r4_et { after time $s [list m2r4_edump $cn $s] }
        if {$::m2r4_mode eq "type"} { m2r4_type $cn $::m2r4_name }
    }
}
# STAGE CLEAR's pictures (item 3): at the course's first write of 3 into ED_PH (::m2r4_edph, from the build's labels: the
# clear's stage_clear_go on map 1 (ED-209) and on map 2 (msx/van.asm vu_end)), V9990 dumps ::m2r4_sct seconds later
# into DIR/sclrN/mM_SSS (M the map, SSS the time x 10), with "S t map tick-ish" lines in DIR/sclrN/sclr.txt
set ::m2r4_edph 0
set ::m2r4_sct {3.0 5.0 7.0 9.0}
proc m2r4_sdump {cn m s} {
    if {$cn != $::m2r_cn} return
    set f [open [file join $::m2r4_s($cn) sclr.txt] a]
    puts $f [format "D %.4f map %d ED_PH %d st_map %d dump m%d_%03d" [machine_info time] $m [peek $::m2r4_edph] [peek 0xE2DA] $m [expr {round($s * 10)}]]
    close $f
    rg_dump9_now [file join $::m2r4_s($cn) [format m%d_%03d $m [expr {round($s * 10)}]]] - $s
}
proc m2r4_edw {} {
    if {($::wp_last_value & 255) != 3} return
    set cn $::m2r_cn
    if {[info exists ::m2r4_s($cn)]} return
    set ::m2r4_s($cn) [file join [file dirname $::m2r_cout] sclr$cn]
    file mkdir $::m2r4_s($cn)
    set m [peek 0xE2DA]
    set f [open [file join $::m2r4_s($cn) sclr.txt] a]
    puts $f [format "W %.4f map %d ED_PH 3" [machine_info time] $m]
    close $f
    foreach s $::m2r4_sct { after time $s [list m2r4_sdump $cn $m $s] }
}
if {[info procs m2r_conm_m2r4] eq ""} {
    rename m2r_conm m2r_conm_m2r4
    proc m2r_conm {cmd code result op} {
        m2r_conm_m2r4 $cmd $code $result $op
        if {[llength $cmd] < 2 || $code != 0 || !$::m2r4_edph} return
        debug set_watchpoint write_mem $::m2r4_edph {} m2r4_edw
    }
}
# m4tg (item 1): m2r3's tlg (map 1 by tick, map 2 to its game over, the front by the walk's keys, then a new game's map
# 1 by tick: tools/v9k/m2r3/m2r3_tlg.py, tools/v9k/m2a/m2a_tlc.py) with a record: at m2_btv's first run (::m2r4_btv, from
# the build's FAR34 labels: map 2's game over, its record's check) the score is put at 25,900 (BCD 00 02 59 00, past the
# tenth's 20,000), so that the name entry runs (the walk's keys type in it) before the attract and the new game.
# OUT/TLGR (the course's folder), "R t score" in OUT/TLGR/m2r4_tg.txt
set ::m2r4_tgrec 0
set ::m2r4_btv 0
proc cr2_m4tg {pre o done} {
    set ::m2r4_hb 0; set ::m2r4_tgrec 1; set ::m2r4_mode off; set ::m2r3_pon 0
    set ::tl_cad 1; set ::tl_kr 1; set ::tl_dfrom 50; set ::tl_dto 6000; set ::tl_pfrom 0
    set ::m2r3_tlg 1; set ::m2r3_tlp -1; set ::m2r3_tlm2 0; set ::m2r3_tlq -1
    tl_go $pre $o $done TLGR 420
}
proc m2r4_tgsc {} {
    if {!$::m2r4_tgrec || [info exists ::m2r4_tgd($::m2r_cn)]} return
    set ::m2r4_tgd($::m2r_cn) 1
    poke 0xE444 0x00; poke 0xE445 0x02; poke 0xE446 0x59; poke 0xE447 0x00
    set f [open [file join $::v9r_out m2r4_tg.txt] a]
    puts $f [format "R %.4f score 00025900 st_map %d" [machine_info time] [peek 0xE2DA]]
    close $f
}
if {[info procs m2r_conm_m2r4b] eq ""} {
    rename m2r_conm m2r_conm_m2r4b
    proc m2r_conm {cmd code result op} {
        m2r_conm_m2r4b $cmd $code $result $op
        if {[llength $cmd] < 2 || $code != 0 || !$::m2r4_tgrec || !$::m2r4_btv} return
        debug set_bp $::m2r4_btv {[peek 0xF241] == 60} m2r4_tgsc
    }
}
