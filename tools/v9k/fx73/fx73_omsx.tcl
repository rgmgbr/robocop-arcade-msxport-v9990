# tools/v9k/fx73/fx73_omsx.tcl (fx73, 2026-12-31): round 1's ED-209 by the arcade's own boxes in a headless openMSX, under the real chip's rules (tools/v9k/hv1/chip.tcl; judged by chip.py --check).
# Before sourcing: ::x_t the clone, ::x_o the runs' folder, ::x_p, ::x_f5, ::x_inv the three builds' prefixes (D4), ::x_run the courses:
#   fig            round 1 to ED-209 by a pilot, then the fight on the FS-A1GT with a MoonSound, the plain ROM:
#                    40 s   he jumps beside it with the attack, on both sides (u<n>p<frame>.*: eight frames from each of six punches that land), and walks into it (t<n>p<frame>.*: eight frames
#                           from each of six touches); neither of them is ever beaten
#                    then   its energy is 0: he stands in its way, its shells are taken out of the air and nobody gives him energy back (s<n>.*: a frame every half second); the log has the least that
#                           he had and how many ticks he was knocked back while it smoked: 40 and 0
#   fif, fii       the same with the F5 and the invulnerable twin on the FS-A1ST without an OPL4
#   idl, idg       nobody at the keys from the power-on, 100 s, the plain ROM on the FS-A1ST and on the FS-A1GT with a MoonSound
set ::throttle off
set ::cq_only {}
set ::cq_p $::x_p
set ::cq_f5 $::x_f5
set ::cq_o $::x_o
source $::x_t/tools/v9k/hv1/chipq.tcl
set ::bn_queue {}
proc xw {a} { expr {[peek $a] + 256 * [peek [expr {$a + 1}]]} }
proc xl {n} { return $::rg_label($n) }
proc fi_line {} { format "t %.5f ed %d f %d face %d hp %d smoke %d he %d %d state %d f236 %d energy %d knock %d spark %d shots %d cam %d" [machine_info time] [xw $::fi_E] [peek [expr {$::fi_E + 4}]] [peek [expr {$::fi_E + 5}]] [peek [expr {$::fi_E + 15}]] [peek [expr {$::fi_E + 46}]] [xw [xl rx]] [xw [xl ry]] [peek [xl r_state]] [peek [xl r_f236]] [peek [xl r_energy]] [peek [xl r_knock]] [peek [xl pk_f]] [peek [xl r_nshots]] [xw [xl cam_x]] }
proc fi_hook {} {
    bn_labels 33
    foreach {v d} {fi_k 0 fi_last -1 fi_still 0 fi_on 0 fi_t0 0 fi_u 0 fi_h 0 fi_s 0 fi_z 0 fi_q 0 fi_sm 0 fi_in 0 fi_min 40 fi_kn 0 fi_dt 0} { set ::$v $d }
    set ::fi_E [xl tc_slot]
    after time 27 fi_step
}
proc fi_shots {n p what} {
    bn_log "$what: [fi_line]"
    for {set i 0} {$i < $n} {incr i} { bn_shot [file join $::bn_o "${p}p$i"] fi_line }
}
proc fi_step {} {
    set x [xw [xl rx]]
    incr ::fi_k
    set dt 0.0333
    if {$::fi_on && !$::fi_z && [peek [xl ED_PH]] != 2} {
        set ::fi_z 1
        rg_press -
        bn_log "it is gone: [fi_line]; $::fi_sm looks while it smoked, $::fi_in of them within 40 pixels of its middle; the least energy he had $::fi_min, knocked back in $::fi_kn"
        fi_shots 1 "z0" "after it"
    }
    if {[xw [xl t_run]] && [peek [xl st_round]] == 1} {
        set ph [peek [xl ED_PH]]
        if {$ph == 0} {
            poke [xl r_energy] 40
            if {$x == $::fi_last} { incr ::fi_still } else { set ::fi_still 0 }
            set ::fi_last $x
            if {$x < 1660} { set w R } elseif {($::fi_k / 45) % 2 && $x > 1600} { set w L } elseif {$x < 1720} { set w R } else { set w "" }
            if {$::fi_k % 6 < 2} { append w A }
            if {$::fi_still > 25 && $x < 1600 && $::fi_k % 20 < 4} { append w J }
            rg_press [expr {$w eq "" ? "-" : $w}]
        } elseif {$ph == 1} {
            rg_press -
        } elseif {$ph == 2} {
            if {!$::fi_on} { set ::fi_on 1; set ::fi_t0 [machine_info time]; bn_log "the fight: [fi_line]" }
            set s [expr {[machine_info time] - $::fi_t0}]
            set ex [xw $::fi_E]
            if {$s < 40} {
                poke [xl r_energy] 40
                poke [expr {$::fi_E + 15}] 22
                fi_play $s $x $ex
                set dt 0.0166
            } else {
                fi_end $s $x $ex
            }
        }
    }
    after time $dt fi_step
}
proc fi_play {s x ex} {
    # 24 s of jumps with the attack at their top, by 4 s to its left and to its right; then walks into it
    set part [expr {$s < 24 ? int($s / 4) % 2 : 2}]
    set side [expr {$part == 1 ? 1 : -1}]
    set u [expr {[peek [xl pk_f]] == 0x80 && $::fi_dt != 0x80}]
    set ::fi_dt [peek [xl pk_f]]
    if {$u && $::fi_u < 6 && $::bs_st eq "idle"} { fi_shots 8 "u$::fi_u" "punch $::fi_u"; incr ::fi_u }
    set c [peek [expr {$::fi_E + 7}]]
    if {[peek [xl r_knock]] && $::fi_h < 6 && $part >= 2 && $::bs_st eq "idle"} { fi_shots 8 "t$::fi_h" "touch $::fi_h"; incr ::fi_h }
    if {$part >= 2} {
        rg_press [expr {abs($x - $ex) < 6 ? "-" : $x < $ex ? "R" : "L"}]
        return
    }
    set want [expr {$ex + $side * 44}]
    set y [xw [xl ry]]
    if {[peek [xl r_state]] == 0 && abs($x - $want) > 10} {
        rg_press [expr {$x < $want ? "R" : "L"}]
        return
    }
    set to [expr {$x < $ex ? "R" : "L"}]
    if {[peek [xl r_state]] == 0} {
        if {([peek [xl r_aim]] & 4) != ($to eq "L" ? 4 : 0)} { rg_press $to; return }
        rg_press [expr {$::fi_k % 8 < 4 ? "J" : "-"}]
        return
    }
    rg_press [expr {$y < 470 ? "A" : "-"}]
}
proc fi_end {s x ex} {
    if {$::fi_s == 0} { poke [expr {$::fi_E + 15}] 0; bn_log "its energy 0: [fi_line]" }
    for {set i 0} {$i < 20} {incr i} { poke [expr {[xl eb_tab] + 16 * $i}] 0 }
    if {$::fi_s < 20} { poke [xl r_energy] 40 }
    if {$::fi_s >= 20 && [peek [expr {$::fi_E + 46}]]} {
        incr ::fi_sm
        if {abs($x - $ex) < 40} { incr ::fi_in }
        if {[peek [xl r_energy]] < $::fi_min} { set ::fi_min [peek [xl r_energy]] }
        if {[peek [xl r_knock]]} { incr ::fi_kn }
    }
    set want [expr {$ex + 20}]
    rg_press [expr {abs($x - $want) < 6 ? "-" : $x < $want ? "R" : "L"}]
    if {$::fi_s % 15 == 0 && $::fi_q < 24 && $::bs_st eq "idle"} { fi_shots 1 "s$::fi_q" "smoke $::fi_q"; incr ::fi_q }
    incr ::fi_s
}
cq_run zero $cq_gt $::cq_p 12 {0 -}
foreach n $::x_run {
    switch $n {
        fig { cq_run fig $cq_gt $::x_p 230 {0 - 10.00 A 10.30 - 26.0747 A 26.3747 -} {} fi_hook {set ::bn_seed 83} }
        fif { cq_run fif $cq_st $::x_f5 230 {0 - 10.00 A 10.30 - 26.0747 A 26.3747 -} {} fi_hook {set ::bn_seed 84} }
        fii { cq_run fii $cq_st $::x_inv 230 {0 - 10.00 A 10.30 - 26.0747 A 26.3747 -} {} fi_hook {set ::bn_seed 85} }
        idl { cq_run idl $cq_st $::x_p 100 {0 -} {} {} {set ::bn_seed 87; set ::bn_shots {8 20 30 38 45 52 60 70 80 90 99}} }
        idg { cq_run idg $cq_gt $::x_p 100 {0 -} {} {} {set ::bn_seed 88; set ::bn_shots {8 20 30 38 45 52 60 70 80 90 99}} }
    }
}
bn_qnext
