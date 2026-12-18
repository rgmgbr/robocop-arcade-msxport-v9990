# tools/v9k/m2t53/cheat_smoke.tcl (m2t53, 2026-12-18): a test ROM's cheat twins checked in one fresh openMSX each (lane a
# or b; FS-A1GT + gfx9000 + MoonSound, random power-on RAM from seed 41). Before sourcing: ::cs_n (the ROM's prefix:
# PRE.rom with PRE.labels beside it), ::cs_o (the output folder) and ::cs_kind:
#   f5:  START taken at 26 s, then no key but F5 at 45 s (map 1's end at once) and at 95 s (map 2's end at once);
#   inv: START taken at 26 s, then no key at all: RoboCop stands in round 1 while the thugs come;
#   tout: as inv, and at 50 s the clock set to 0:05 (t_min 0, t_sec 05h): with --invuln it stops at 0:01, without it
#         RoboCop dies at 0:00 (the check of the check).
# Every second a line in cs_log.txt (the time, st_map, st_round, flow, r_energy, r_emax, lives, the clock, r_state); a
# V9990 dump every
# 10 s (dNNN, tools/v9990screen.py renders them); cs.done at 140 s (the main thread stops this openMSX then).
set ::CS_DIR [file dirname [file normalize [info script]]]
set ::K [file normalize [file join $::CS_DIR .. .. ..]]
source $::K/tools/v9k/v9run.tcl
set ::CS_MACHINE Panasonic_FS-A1GT+gfx9000+moonsound
set ::cs_end 140
proc cs_log {line} {
    set f [open [file join $::cs_o cs_log.txt] a]
    puts $f $line
    close $f
}
proc cs_tick {} {
    cs_log [format "t %.2f map %d round %d flow %d energy %d emax %d lives %d clock %d:%02x state %d" \
        [machine_info time] [peek $::rg_label(st_map)] [peek $::rg_label(st_round)] [peek $::rg_label(flow)] \
        [peek $::rg_label(r_energy)] [peek $::rg_label(r_emax)] [peek $::rg_label(lives)] \
        [peek $::rg_label(t_min)] [peek $::rg_label(t_sec)] [peek $::rg_label(r_state)]]
    after time 1 cs_tick
}
proc cs_f5 {down} {
    if {$down} { keymatrixdown 7 0x02 } else { keymatrixup 7 0x02 }
    cs_log [format "t %.2f F5 %s" [machine_info time] [expr {$down ? "down" : "up"}]]
}
proc cs_start {} {
    rg_ram_random 41
    rg_keys {0 - 10.00 A 10.30 - 26.00 A 26.30 -}
    if {$::cs_kind eq "f5"} {
        foreach t {45 95} {
            after time $t [list cs_f5 1]
            after time [expr {$t + 0.3}] [list cs_f5 0]
        }
    }
    if {$::cs_kind eq "tout"} {
        after time 50 {poke $::rg_label(t_min) 0; poke $::rg_label(t_sec) 5; cs_log "t 50 the clock set to 0:05"}
    }
    for {set t 20} {$t < $::cs_end} {incr t 10} {
        after time $t [list rg_dump9 [file join $::cs_o [format d%03d $t]]]
    }
    after time 1 cs_tick
    after time $::cs_end cs_done
}
proc cs_done {} {
    set ::pause on
    set f [open [file join $::cs_o cs.done] w]
    close $f
}
file mkdir $::cs_o
file delete -force [file join $::cs_o cs_log.txt]
rg_labels $::cs_n.labels
rg_fresh $::CS_MACHINE $::cs_n.rom cs_start
