# tools/v9k/m2y/m2y_wp.tcl (m2y, 2026-12-13): map 2's courses on one build, every write into the tile cache's tables
# (tc_slot D100h-D2FFh, tc_tile D300h-D4FDh) counted by writer (its PC and bank, and the zone: 0 tc_slot+0-63, 1
# tc_slot+64-511, the van's, 2 tc_tile) with the first and last tick; the foreign writers' tc_slot writes (tc_get's,
# FAR5's bk_slot's) one a line; tc_get's calls by caller; the column job's ticks; the van's vn_init and vn_vinit.
# Before sourcing: ::m2y_pre (the build's prefix), ::m2y_out (the folder, trailing /), ::m2y_items (the kinds in order).
# OUT/<course>/wp_for.txt:
#   "W n addr value PC pc bank stack..." a foreign tc_slot write; "J n calls cam lo hi col" the column job's tc_get
#   calls in tick n (it_w's), with cam_x, col_lo, col_hi, cj_col at its first; "V n name" vn_init or vn_vinit run;
#   "K n" a tick with the tc_get hook's own code run (::m2y_hk {far6 TG_GO}: labels file and label, when set)
# Optional: ::m2y_fire 1: "F n slot s type t var v x x y y vnx x bx x by y dir d" each eb_fire (an enemy's bullet: the
# working slot's shooter, the van's x (vn_x, D142h), the bullet's place and direction);
# ::m2y_bpc {label ...} main labels whose runs are counted ("B label n"); ::m2y_wnz {label ...} RAM labels whose
# writes are counted, zero and nonzero ("N label zero z nonzero n first tick PC value")
# OUT/<course>/wp_cnt.txt (at the course's end): "C pc:bank:zone n first last addr"; "G caller:bank n"
set T /Users/rodrigogarcia/msxports-work/v9k/m2y/tools/v9k
source $T/m2c/m2c_pilot.tcl
source $T/m2j3/m2j3_lab.tcl
proc m2j3_dump {name} { m2j3_put [format "D %d %s %.4f" [m2j3_n] $name [machine_info time]] }
proc cr2_m2quiets {pre o done} { m2c_kind $pre $o $done QUS quiet $::CR1_S 43 220 }
proc m2k_arm {} {}
set P $::m2y_pre
set O $::m2y_out
file mkdir $O
set ::m2j3_pre $P
proc m2y_bank {pc} {
    if {$pc >= 0xA000} { return [expr {[info exists ::m2a_cur(5)] ? $::m2a_cur(5) : -1}] }
    if {$pc >= 0x8000} { return [expr {[info exists ::m2a_cur(4)] ? $::m2a_cur(4) : -1}] }
    return -1
}
proc m2y_w {} {
    set pc [reg PC]
    set b [m2y_bank $pc]
    set a $::wp_last_address
    set z [expr {$a < 0xD140 ? 0 : ($a < 0xD300 ? 1 : 2)}]
    set k [format "%04X:%d:%d" $pc $b $z]
    set n [m2j3_n]
    if {[info exists ::m2y_c($k)]} { incr ::m2y_c($k) } else { set ::m2y_c($k) 1; set ::m2y_f($k) $n; set ::m2y_fa($k) $a }
    set ::m2y_l($k) $n
    if {$z < 2 && (($pc >= $::m2y_tg0 && $pc < $::m2y_tg1) || ($b == $::m2y_f5 && $pc >= $::m2y_bk0 && $pc < $::m2y_bk1))} {
        set sp [reg SP]
        set s {}
        for {set i 0} {$i < 6} {incr i} { lappend s [format %04X [expr {[peek [expr {$sp + 2*$i}]] + 256*[peek [expr {$sp + 2*$i + 1}]]}]] }
        puts $::m2y_ff [format "W %d %04X %02X PC %04X %d %s" $n $a $::wp_last_value $pc $b $s]
    }
}
proc m2y_g {} {
    set sp [reg SP]
    set r [expr {[peek $sp] + 256*[peek [expr {$sp + 1}]]}]
    set k [format "%04X:%d" $r [m2y_bank $r]]
    if {[info exists ::m2y_g($k)]} { incr ::m2y_g($k) } else { set ::m2y_g($k) 1 }
    if {$r == $::m2y_itw} {
        set n [m2j3_n]
        if {$n != $::m2y_jt} {
            m2y_jflush
            set ::m2y_jt $n
            set ::m2y_jn 0
            set ::m2y_js [format "cam %d lo %d hi %d col %d" [m2c_w $::rg_label(cam_x)] [peek $::rg_label(col_lo)] [peek $::rg_label(col_hi)] [peek $::rg_label(cj_col)]]
        }
        incr ::m2y_jn
    }
}
proc m2y_jflush {} {
    if {$::m2y_jt < 0} return
    puts $::m2y_ff [format "J %d %d %s" $::m2y_jt $::m2y_jn $::m2y_js]
}
proc m2y_wv {nm} {
    if {$::wp_last_value == 0} { incr ::m2y_wz($nm); return }
    if {[incr ::m2y_wn($nm)] == 1} { set ::m2y_wf($nm) [format "first %d PC %04X value %02X" [m2j3_n] [reg PC] $::wp_last_value] }
}
proc m2y_fb {} {
    set et [peek $::rg_label(en_type)]
    set ev [peek $::rg_label(en_var)]
    set vx [expr {[peek 0xD142] | ([peek 0xD143] << 8)}]
    puts $::m2y_ff [format "F %d slot %d type %02X var %d x %d y %d vnx %d bx %d by %d dir %d" [m2j3_n] [peek $::rg_label(cur_slot)] \
        $et $ev [m2c_w $::rg_label(en_x)] [m2c_w $::rg_label(en_y)] $vx [reg HL] [reg DE] [reg A]]
}
proc m2y_v {nm} { puts $::m2y_ff [format "V %d %s" [m2j3_n] $nm] }
proc m2y_k {} {
    set n [m2j3_n]
    if {$n != $::m2y_kt} { set ::m2y_kt $n; puts $::m2y_ff "K $n" }
}
if {[info procs m2y_arm0] eq ""} { rename k4f_arm m2y_arm0 }
proc k4f_arm {} {
    m2y_arm0
    if {!([info exists ::m2c_on] && $::m2c_on)} return
    set pre [lindex $::m2c_cfg 0]
    set ::m2y_o $::m2c_out
    foreach v {c f l fa g} { array unset ::m2y_$v }
    set ::m2y_jt -1
    set ::m2y_jn 0
    set ::m2y_kt -1
    set ::m2y_ff [open [file join $::m2y_o wp_for.txt] w]
    set ::m2y_tg0 $::rg_label(tc_get)
    set ::m2y_tg1 $::rg_label(tc_load)
    set ::m2y_f5 [m2a_lab $pre.far5.labels FAR5_BANK]
    set ::m2y_f8 [m2a_lab $pre.far8.labels FAR8_BANK]
    set ::m2y_bk0 [m2a_lab $pre.far5.labels bk_slot]
    set ::m2y_bk1 [expr {$::m2y_bk0 + 40}]
    set ::m2y_itw [expr {$::rg_label(it_w) + 7}]
    debug set_watchpoint write_mem {0xD100 0xD4FD} {} m2y_w
    debug set_bp $::rg_label(tc_get) {} m2y_g
    foreach nm {vn_init vn_vinit} {
        debug set_bp [m2a_lab $pre.far8.labels $nm] "\[info exists ::m2a_cur(5)\] && \$::m2a_cur(5) == $::m2y_f8" [list m2y_v $nm]
    }
    foreach v {b wz wn wf} { array unset ::m2y_$v }
    if {[info exists ::m2y_bpc]} {
        foreach nm $::m2y_bpc { set ::m2y_b($nm) 0; debug set_bp $::rg_label($nm) {} [list incr ::m2y_b($nm)] }
    }
    if {[info exists ::m2y_wnz]} {
        foreach nm $::m2y_wnz {
            set ::m2y_wz($nm) 0
            set ::m2y_wn($nm) 0
            debug set_watchpoint write_mem $::rg_label($nm) {} [list m2y_wv $nm]
        }
    }
    if {[info exists ::m2y_fire] && $::m2y_fire} { debug set_bp $::rg_label(eb_fire) {} m2y_fb }
    if {[info exists ::m2y_hk]} {
        foreach {f nm} $::m2y_hk { debug set_bp [m2a_lab $pre.$f.labels $nm] {} m2y_k }
    }
}
if {[info procs m2y_fin0] eq ""} { rename m2c_fin m2y_fin0 }
proc m2c_fin {} {
    set e $::m2c_ended
    m2y_fin0
    if {$e || ![info exists ::m2y_ff]} return
    m2y_jflush
    close $::m2y_ff
    unset ::m2y_ff
    set f [open [file join $::m2y_o wp_cnt.txt] w]
    foreach k [lsort [array names ::m2y_c]] {
        puts $f [format "C %s n %d first %d last %d addr %04X" $k $::m2y_c($k) $::m2y_f($k) $::m2y_l($k) $::m2y_fa($k)]
    }
    foreach k [lsort [array names ::m2y_g]] { puts $f [format "G %s n %d" $k $::m2y_g($k)] }
    foreach k [lsort [array names ::m2y_b]] { puts $f "B $k n $::m2y_b($k)" }
    foreach k [lsort [array names ::m2y_wz]] {
        puts $f "N $k zero $::m2y_wz($k) nonzero $::m2y_wn($k) [expr {[info exists ::m2y_wf($k)] ? $::m2y_wf($k) : {}}]"
    }
    close $f
}
m2a_watch_on ${O}maps.txt -1
set L {}
foreach k $::m2y_items { lappend L [list $k $P $O] }
cr2_seq $L ${O}lane.done
