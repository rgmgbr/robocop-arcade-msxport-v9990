# tools/v9k/jy5/r4hooks.tcl (jy5, 2026-12-18): map 4's own code in the RAM copy of page 1 (msx/v9k/v9gate4.asm r4_on) goes on in
# round 4 and off on map 1 of the next game. A ::bn_hook (bn2's queue, D4 build, the 4 key): in round 4 page 1 is written to
# OUT/page1_4.bin, his last life ends, the game is over; A is pressed until a new game plays round 1: OUT/page1_1.bin, then, 3 s on, the end.
# tools/v9k/jy5/r4hooks.py compares both with the ROM.
set ::rh_s 0
set ::rh_t 0
proc rh_dump {n} {
    set f [open $::bn_o/page1_$n.bin wb]
    puts -nonewline $f [debug read_block memory 0x4000 0x4000]
    close $f
}
proc rh_put {t} { set f [open $::bn_o/hooks.txt a]; puts $f "[format %.2f [machine_info time]] $t"; close $f }
proc rh_go {} {
    set m [peek $::rg_label(st_map)]
    set r [peek $::rg_label(st_round)]
    incr ::rh_t
    switch $::rh_s {
        0 { if {$m == 4 && $r == 4 && [machine_info time] > 45} {
                rh_put "round 4, lives [peek $::rg_label(lives)]"
                rh_dump 4
                poke $::rg_label(lives) 1
                poke $::rg_label(r_energy) 0
                set ::rh_s 1; set ::rh_t 0 } }
        1 { if {$::rh_t == 6} { poke $::rg_label(r_energy) 0 }
            if {$::rh_t > 30} { rg_press [expr {$::rh_t % 4 == 0 ? "A" : "-"}] }
            if {$m == 1 && $r == 1} { rg_press -; rh_put "round 1 set"; set ::rh_s 2; set ::rh_t 0 } }
        2 { if {$::rh_t == 24} { rh_put "round 1, 12 s"; rh_dump 1; set ::rh_s 3; bn_done } }
    }
    if {$::rh_s < 3} { after time 0.5 rh_go }
}
after time 1 rh_go
