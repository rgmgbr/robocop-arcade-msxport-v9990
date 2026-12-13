# tools/v9k/m2j3/m2j3_lab.tcl (m2j3, 2026-12-13): the van's riders, parts, door and fire on m2c's courses (source after
# tools/v9k/m2c/m2c_pilot.tcl, in a session of its own). OUT/<course>/m2j3.txt, n = m2c's tick:
#   "E n v" ED_PH   "P n v" Way A's step (VV_PH)   "H n v" the van's energy (vn_hp)   "L n v" its flash ticks (vn_fl, set)
#   "O n v" the door (vn_door)   "K n v" the smoke's frame (vn_sm)   "C n a b" the crew's marks (VN_PS, VN_PS + 1)
#   "W n v" the street passenger's way out (VN_WO)   "Q n v" vv_part's front list's count (VN_FL)
#   "R n k on dead hp" rider k's block (0-1)   "F n v" the flow   "D n NAME" a dump (rg_dump9 OUT/<course>/m2j3_NAME)
#   "S n slot code dx dy" his shots near the cab window (its centre: the van's x - 52, y 671) from the van's arrival to D
# Dumps at MAME m2n's ticks (tools/v9k/m2j3/m2j3_pics.py pairs them), matched from the round's own events: from T (ED_PH 1,
# m2n's 1194) for the fight, from D (the energy 0, m2n's 1644) for the fire, from S (the door 1, m2n's 1724) for the door
# and the passengers, from C (ED_PH 3, m2n's 2082) for the end; the first two hits' flashes (1-3 frames after the energy's
# write); each rider 4 and 20 ticks after his death; 2, 6 and 10 s after the flow's STAGE CLEAR (1). The van's bytes count
# only from its arrival (ED_PH 2): before it the tile cache's RAM holds them.
#   m2j3c   m2c's m2clear (FS-A1GT, seed 41)        m2j3s   m2clears (FS-A1ST, seed 43)
set ::m2j3_T {1260 1300 1340 1400 1500 1600}
set ::m2j3_D {1660 1700}
set ::m2j3_S {1726 1734 1740 1760 1772 1780 1800 1840 1900 1980 2060}
set ::m2j3_C {2100 2200 2340}
proc m2j3_put {line} { set f [open [file join $::m2c_out m2j3.txt] a]; puts $f $line; close $f }
proc m2j3_n {} { expr {[info exists ::m2c_nt] ? $::m2c_nt : -1} }
if {[info procs m2j3_arm0] eq ""} { rename k4f_arm m2j3_arm0 }
proc k4f_arm {} { m2j3_arm0; if {[info exists ::m2c_on] && $::m2c_on} { m2j3_arm } }
proc m2j3_arm {} {
    set vn [expr {$::rg_label(tc_slot) + 64}]
    set ::m2j3_vn $vn
    set ::m2j3_due {}
    set ::m2j3_fl 0
    set ::m2j3_ev {}
    array unset ::m2j3_last
    debug set_watchpoint write_mem $::rg_label(ED_PH) {} {m2j3_w E}
    debug set_watchpoint write_mem [expr {$vn + 50}] {} {m2j3_w P}
    debug set_watchpoint write_mem [expr {$vn + 17}] {} {m2j3_w H}
    debug set_watchpoint write_mem [expr {$vn + 18}] {} {m2j3_w L}
    debug set_watchpoint write_mem [expr {$vn + 22}] {} {m2j3_w O}
    debug set_watchpoint write_mem [expr {$vn + 20}] {} {m2j3_w K}
    debug set_watchpoint write_mem [expr {$vn + 127}] {} {m2j3_w Q}
    debug set_watchpoint write_mem [list $::rg_label(VN_PS) [expr {$::rg_label(VN_PS) + 1}]] {} m2j3_crew
    debug set_watchpoint write_mem [expr {$::rg_label(VN_PS) + 3}] {} {m2j3_w W}
    debug set_watchpoint write_mem $::rg_label(flow) {} {m2j3_w F}
    set ::m2j3_rb [expr {$::rg_label(VN_PS) + 60}]
    set ::m2j3_sl [expr {$::rg_label(en_land) + 1 - $::rg_label(en_on)}]
    set ::m2j3_rd [expr {$::rg_label(en_dead) - $::rg_label(en_on)}]
    set ::m2j3_rh [expr {$::rg_label(en_hp) - $::rg_label(en_on)}]
    debug set_bp $::rg_label(tk_go) {} m2j3_tick
    if {[info exists ::m2j3_pre]} { m2j3_prof_on }
}
# (::m2j3_pre set: the build's prefix) a picture's profile, "Z n vv_spr part scl2 pic cells" at sat_close (ms of emulated
# time: vv_spr's call, vv_part to sat_close, d3_scl2 whole, v9_pic's entry to sat_close; cell_send's calls)
proc m2j3_lab {f n} {
    set h [open $f]; set t [read $h]; close $h
    if {![regexp -line "^$n:\\s+equ \\\$(\[0-9a-fA-F\]+)" $t -> a]} { error "m2j3_lab: $n not in $f" }
    return [scan $a %x]
}
proc m2j3_prof_on {} {
    set f33 $::m2j3_pre.far33.labels
    set f31 $::m2j3_pre.far31.labels
    set c "\[peek $::rg_label(sh_a)\] == 59"
    array set ::m2j3_z {pic 0 s0 0 v0 0 v1 0 p0 0 n 0}
    debug set_bp [m2j3_lab $f31 v9_pic] {} {set ::m2j3_z(pic) [machine_info time]; set ::m2j3_z(n) 0; set ::m2j3_z(s0) 0; set ::m2j3_z(v0) 0; set ::m2j3_z(v1) 0; set ::m2j3_z(p0) 0}
    debug set_bp [m2j3_lab $f33 d3_scl2] $c {set ::m2j3_z(s0) [machine_info time]}
    debug set_bp [m2j3_lab $f33 vv_spr] $c {set ::m2j3_z(v0) [machine_info time]}
    debug set_bp [m2j3_lab $f33 ds_vvs] $c {set ::m2j3_z(v1) [machine_info time]}
    debug set_bp [m2j3_lab $f33 vv_part] $c {set ::m2j3_z(p0) [machine_info time]}
    debug set_bp [m2j3_lab $f31 cell_send] {} {incr ::m2j3_z(n)}
    debug set_bp [m2j3_lab $f31 sat_close] {} m2j3_zend
}
proc m2j3_zend {} {
    if {![info exists ::m2c_go] || !$::m2c_go || [peek $::rg_label(ED_PH)] < 1 || $::m2j3_z(s0) == 0} return
    set t [machine_info time]
    set spr [expr {$::m2j3_z(v1) > 0 ? 1000.0 * ($::m2j3_z(v1) - $::m2j3_z(v0)) : 0}]
    set part [expr {$::m2j3_z(p0) > 0 ? 1000.0 * ($t - $::m2j3_z(p0)) : 0}]
    m2j3_put [format "Z %d %.3f %.3f %.3f %.3f %d" [m2j3_n] $spr $part [expr {1000.0 * ($t - $::m2j3_z(s0))}] \
        [expr {1000.0 * ($t - $::m2j3_z(pic))}] $::m2j3_z(n)]
}
proc m2j3_w {k} {
    set v [expr {$::wp_last_value & 255}]
    if {[info exists ::m2j3_last($k)] && $::m2j3_last($k) == $v} return
    set n [m2j3_n]
    set ph [peek $::rg_label(ED_PH)]
    if {$k ni {E P F} && ($ph < 2 || $n <= 0)} return
    set old [expr {[info exists ::m2j3_last($k)] ? $::m2j3_last($k) : -1}]
    set ::m2j3_last($k) $v
    m2j3_put "$k $n $v"
    switch -- $k {
        E { if {$v == 1} { m2j3_due $n 1194 $::m2j3_T } elseif {$v == 3} { m2j3_due $n 2082 $::m2j3_C } }
        H { if {$v == 0 && $old > 0 && $old <= 12 && $ph == 2 && [lsearch $::m2j3_ev D] < 0} { lappend ::m2j3_ev D; m2j3_due $n 1644 $::m2j3_D } }
        O { if {$v == 1 && [lsearch $::m2j3_ev S] < 0} { lappend ::m2j3_ev S; m2j3_due $n 1724 $::m2j3_S } }
        L { if {$v > 0 && [incr ::m2j3_fl] <= 2} { foreach i {1 2 3} { after time [expr {$i / 60.0}] [list m2j3_dump [format "fl%d_%d" $::m2j3_fl $i]] } } }
        F { if {$v == 1 && [lsearch $::m2j3_ev F] < 0} { lappend ::m2j3_ev F; foreach dt {2 6 10} { after time $dt [list m2j3_dump [format "f%02d" $dt]] } } }
    }
}
proc m2j3_crew {} {
    set a [peek $::rg_label(VN_PS)]
    set b [peek [expr {$::rg_label(VN_PS) + 1}]]
    if {[info exists ::m2j3_last(C)] && $::m2j3_last(C) eq "$a $b"} return
    set ::m2j3_last(C) "$a $b"
    m2j3_put "C [m2j3_n] $a $b"
}
proc m2j3_due {n m0 ms} { foreach m $ms { lappend ::m2j3_due [expr {$n + $m - $m0}] [format "t%05d" $m] } }
proc m2j3_tick {} {
    if {![info exists ::m2c_go] || !$::m2c_go} return
    set n [m2j3_n]
    if {[peek $::rg_label(ED_PH)] >= 1} {
        foreach k {0 1} {
            set b [expr {$::m2j3_rb + $k * $::m2j3_sl}]
            set r "[peek $b] [peek [expr {$b + $::m2j3_rd}]] [peek [expr {$b + $::m2j3_rh}]]"
            if {![info exists ::m2j3_last(R$k)] || $::m2j3_last(R$k) ne $r} {
                if {[peek $::rg_label(ED_PH)] >= 2 && [lindex $r 1] == 1 && [info exists ::m2j3_last(R$k)] && [lindex $::m2j3_last(R$k) 1] == 0} {
                    lappend ::m2j3_due [expr {$n + 4}] [format "r%d_04" $k] [expr {$n + 20}] [format "r%d_20" $k]
                }
                set ::m2j3_last(R$k) $r
                m2j3_put "R $n $k $r"
            }
        }
    }
    if {[peek $::rg_label(ED_PH)] == 2 && [peek [expr {$::m2j3_vn + 17}]] > 0} {
        # his shots near the cab window (the van's x - 52, y 671: msx/van.asm vn_hits): "S n slot code dx dy"
        set wx [expr {[peek16 [expr {$::m2j3_vn + 2}]] - 52}]
        for {set k 0} {$k < 3} {incr k} {
            set a [expr {$::rg_label(shots) + 8 * $k}]
            set c [peek $a]
            if {$c == 255} continue
            set dx [expr {[peek16 [expr {$a + 2}]] - $wx}]
            set dy [expr {[peek16 [expr {$a + 5}]] - 671}]
            if {abs($dx) < 48 && abs($dy) < 80} { m2j3_put "S $n $k $c $dx $dy" }
        }
    }
    set keep {}
    foreach {t name} $::m2j3_due {
        if {$n >= $t} { m2j3_dump $name } else { lappend keep $t $name }
    }
    set ::m2j3_due $keep
}
proc m2j3_dump {name} {
    m2j3_put [format "D %d %s %.4f" [m2j3_n] $name [machine_info time]]
    rg_dump9 [file join $::m2c_out m2j3_$name] - [m2j3_n]
}
proc cr2_m2j3c {pre o done} { cr2_m2clear $pre $o $done }
proc cr2_m2j3s {pre o done} { cr2_m2clears $pre $o $done }
