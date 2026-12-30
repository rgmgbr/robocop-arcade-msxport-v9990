# tools/v9k/fx71/fx71_omsx.tcl (fx71, 2026-12-30): test ROM 71's two mends in a headless openMSX, under the real chip's rules (tools/v9k/hv1/chip.tcl; judged by tools/v9k/hv1/chip.py --check).
# Before sourcing: ::x_t the clone, ::x_o the runs' folder, ::x_p, ::x_f5, ::x_inv the three builds' prefixes (D4), ::x_run the courses:
#   edg            round 1 to ED-209 by a pilot, then its fight (neither of them is ever hurt), the plain ROM on the FS-A1GT with a MoonSound: the pictures of two shells' first six frames for each of
#                  the gun's frames and sides that come (OUT/edg/eg<gun>f<side>n<shell>p<frame>.*, tools/v9k/bn2/shot.py)
#   edf, edi       the same with the F5 and the invulnerable twin on the FS-A1ST without an OPL4
#   w2g, w2f, w2i  round 2, weapon 2 in his hand, the five aims that he has on the ground: three shots of each aim, three frames each (a<aim>n<shot>p<frame>.*), the same machines and ROMs
#   idl            nobody at the keys from the power-on, 100 s, the plain ROM on the FS-A1ST
set ::throttle off
set ::cq_only {}
set ::cq_p $::x_p
set ::cq_f5 $::x_f5
set ::cq_o $::x_o
source $::x_t/tools/v9k/hv1/chipq.tcl
set ::bn_queue {}
proc xw {a} { expr {[peek $a] + 256 * [peek [expr {$a + 1}]]} }
proc xl {n} { return $::rg_label($n) }
proc ed_hook {} {
    bn_labels 33
    foreach {v d} {ed_k 0 ed_last -1 ed_still 0 ed_on 0 ed_n 0 ed_t0 0} { set ::$v $d }
    array unset ::ed_got
    after time 27 ed_step
    bn_bp 33 esh_x ed_shell
}
proc ed_step {} {
    set E [xl tc_slot]
    set x [xw [xl rx]]
    incr ::ed_k
    if {[xw [xl t_run]] && [peek [xl st_round]] == 1} {
        poke [xl r_energy] 40
        if {[peek [xl ED_PH]] == 0} {
            if {$x == $::ed_last} { incr ::ed_still } else { set ::ed_still 0 }
            set ::ed_last $x
            if {$x < 1660} { set w R } elseif {($::ed_k / 45) % 2 && $x > 1600} { set w L } elseif {$x < 1720} { set w R } else { set w "" }
            if {$::ed_k % 6 < 2} { append w A }
            if {$::ed_still > 25 && $x < 1600 && $::ed_k % 20 < 4} { append w J }
            rg_press [expr {$w eq "" ? "-" : $w}]
        } else {
            if {!$::ed_on} { set ::ed_on 1; set ::ed_t0 [machine_info time]; bn_log "the boss's phase [peek [xl ED_PH]], his x $x" }
            if {[peek [xl ED_PH]] == 2} { poke [expr {$E + 15}] 22 }
            set s [expr {int([machine_info time] - $::ed_t0)}]
            set d [lindex {-60 -150 -12 60 150 -110} [expr {($s / 7) % 6}]]
            set want [expr {[xw $E] + $d}]
            rg_press [expr {abs($x - $want) < 8 ? "-" : $x < $want ? "R" : "L"}]
        }
    }
    after time 0.0333 ed_step
}
proc ed_shell {} {
    set ix [reg IX]
    if {[peek [expr {$ix + 13}]] != 0} return
    set E [xl tc_slot]
    set k "g[peek [expr {$E + 13}]]f[peek [expr {$E + 5}]]"
    if {![info exists ::ed_got($k)]} { set ::ed_got($k) 0 }
    if {$::ed_got($k) >= 2 || $::bs_st ne "idle"} return
    incr ::ed_got($k)
    incr ::ed_n
    bn_log "shell $k number $::ed_got($k): ED-209 at [xw $E] [xw [expr {$E + 2}]], he at [xw [xl rx]], camera [xw [xl cam_x]] [xw [xl cam_y]]"
    for {set i 0} {$i < 6} {incr i} { bn_shot [file join $::bn_o "e${k}n$::ed_got($k)p$i"] {format "t %.5f ed %d %d gun %d face %d cam %d %d" [machine_info time] [xw [xl tc_slot]] [xw [expr {[xl tc_slot] + 2}]] [peek [expr {[xl tc_slot] + 13}]] [peek [expr {[xl tc_slot] + 5}]] [xw [xl cam_x]] [xw [xl cam_y]]} }
}
proc w2_hook {} {
    foreach {v d} {w2_k 0 w2_a -1 w2_t 0} { set ::$v $d }
    array unset ::w2_got
    after time 27 w2_wait
}
proc w2_wait {} {
    if {[xw [xl t_run]] && [peek [xl st_round]] == 2} {
        poke [xl r_energy] 40
        if {[incr ::w2_k] > 100} { set ::w2_k 0; set ::w2_t0 [machine_info time]; bn_log "round 2 is on, he at [xw [xl rx]]"; w2_step; return }
    }
    after time 0.0333 w2_wait
}
proc w2_step {} {
    poke [xl r_energy] 40
    poke [xl wp_cur] 2
    poke [xl wp_ammo] 0x30
    set t [expr {[machine_info time] - $::w2_t0}]
    set i [expr {int($t / 2.4) % 5}]
    set dirs {U UR UL R L}
    set aims {0 1 7 2 6}
    set w [lindex $dirs $i]
    if {[incr ::w2_k] % 12 < 5} { append w A }
    rg_press $w
    set a [lindex $aims $i]
    if {$::bs_st eq "idle"} {
        for {set n 0} {$n < 3} {incr n} {
            set s [expr {[xl shots] + 8 * $n}]
            set c [peek $s]
            if {$c >= 8 && $c < 16} {
                set k [expr {$c - 8}]
                if {![info exists ::w2_got($k)]} { set ::w2_got($k) 0 }
                if {$::w2_got($k) < 3} {
                    incr ::w2_got($k)
                    bn_log "shot aim $k number $::w2_got($k) (asked $a) at [xw [expr {$s + 2}]] [xw [expr {$s + 5}]], he at [xw [xl rx]], camera [xw [xl cam_x]] [xw [xl cam_y]]"
                    for {set j 0} {$j < 3} {incr j} { bn_shot [file join $::bn_o "a${k}n$::w2_got($k)p$j"] {format "t %.5f cam %d %d shots %s" [machine_info time] [xw [xl cam_x]] [xw [xl cam_y]] [join [rg_bytes memory [xl shots] 24] ,]} }
                    break
                }
            }
        }
    }
    after time 0.0333 w2_step
}
cq_run zero $cq_gt $::cq_p 12 {0 -}
foreach n $::x_run {
    switch $n {
        edg { cq_run edg $cq_gt $::x_p 230 {0 - 10.00 A 10.30 - 26.0747 A 26.3747 -} {} ed_hook {set ::bn_seed 73} }
        edi { cq_run edi $cq_st $::x_inv 230 {0 - 10.00 A 10.30 - 26.0747 A 26.3747 -} {} ed_hook {set ::bn_seed 74} }
        w2g { cq_run w2g $cq_gt $::x_p 90 {0 - 10.00 A 10.30 - 26.0747 2A 26.3747 2 46.0747 -} {} w2_hook {set ::bn_seed 75} }
        w2f { cq_run w2f $cq_st $::x_f5 75 {0 - 10.00 2A 10.30 2 29.0 -} {} w2_hook {set ::bn_seed 76} }
        w2i { cq_run w2i $cq_st $::x_inv 75 {0 - 10.00 2A 10.30 2 29.0 -} {} w2_hook {set ::bn_seed 79} }
        edf { cq_run edf $cq_st $::x_f5 230 {0 - 10.00 A 10.30 - 26.0747 A 26.3747 -} {} ed_hook {set ::bn_seed 78} }
        idl { cq_run idl $cq_st $::x_p 100 {0 -} {} {} {set ::bn_seed 77; set ::bn_shots {8 20 30 38 45 52 60 70 80 90 99}} }
    }
}
bn_qnext
