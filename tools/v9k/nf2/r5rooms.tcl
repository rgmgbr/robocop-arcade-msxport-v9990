# tools/v9k/nf2/r5rooms.tcl (nf2, 2026-12-19): the room that build/archive/nf2/iface.md gives to the next steps is nobody's. A second hook after
# tools/v9k/nf2/r5pilot.tcl: at tick ::r5_rt (default 3) every byte of ROOMS is written (::r5_rv, default 5Ah; "" leaves them as they are: the
# run to compare with), at the course's end each is read back. Writes OUT/rooms.txt: a line a room, "name from to bytes changed", the first
# ten that changed. That nobody reads them either: the run's r5_log.txt is the one of a run with ::r5_rv "".
if {![info exists ::r5_rt]} { set ::r5_rt 3 }
if {![info exists ::r5_rv]} { set ::r5_rv 0x5A }
# name, the mapper's segment ("-": the CPU's own place), first, last
set ::R5_ROOMS {
    {nf5_c0c9 - 0xC0C9 0xC0DF} {nf5_cb44 - 0xCB44 0xCBCF} {nf5_seg15 15 0x0100 0x3FFF}
    {nf6_tc - 0xD100 0xD12A} {nf6_tc2 - 0xD12C 0xD130} {nf6_tc3 - 0xD134 0xD13F} {nf6_tc4 - 0xD2EF 0xD2FF}
    {nf4_r4 9 0x192A 0x1AE6} {nf4_r4b 9 0x12E0 0x13FF} {nf4_w4 9 0x3080 0x30BF} {nf4_v4 9 0x1BA5 0x1BAA}
    {nf6_r6 9 0x1400 0x153F} {nf6_r6b 9 0x2AC0 0x2B6C} {nf6_w6 9 0x30C0 0x30FF} {nf6_v6 9 0x1BAC 0x1BAF}
    {seg6 6 0x0000 0x3FFF} {seg10 10 0x0000 0x3FFF} {seg14 14 0x0000 0x3FFF}
}
proc r5r_at {s a} { expr {$s * 16384 + $a} }
proc r5r_fill {} {
    if {$::r5_rv eq ""} return
    foreach r $::R5_ROOMS {
        lassign $r n s a b
        for {set i [expr {$a}]} {$i <= $b} {incr i} {
            if {$s eq "-"} { poke $i $::r5_rv } else { debug write {Main RAM} [r5r_at $s $i] [expr {$::r5_rv}] }
        }
    }
}
proc r5r_check {} {
    set f [open [file join $::bn_o rooms.txt] w]
    foreach r $::R5_ROOMS {
        lassign $r n s a b
        set k 0; set l {}
        for {set i [expr {$a}]} {$i <= $b} {incr i} {
            set v [expr {$s eq "-" ? [peek $i] : [debug read {Main RAM} [r5r_at $s $i]]}]
            if {$::r5_rv ne "" && $v != $::r5_rv} { incr k; if {$k <= 10} { lappend l [format %04X:%02X $i $v] } }
        }
        puts $f "$n $s $a $b $k $l"
    }
    close $f
}
catch { rename r5r_tick0 {} }                   ;# (a run before this one in the same openMSX left them)
catch { rename r5r_fin0 {} }
rename r5_tick r5r_tick0
proc r5_tick {} {
    set was $::r5_n
    r5r_tick0
    if {$::r5_n == $::r5_rt && $was != $::r5_n} r5r_fill
}
rename r5_fin r5r_fin0
proc r5_fin {} { r5r_check; r5r_fin0 }
