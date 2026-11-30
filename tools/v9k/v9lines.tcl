# tools/v9k/v9lines.tcl (K4a, 2026-11-30): the lines that carry more than 16 sprites, with the objects on them.
#
# v9l_go ROM LABELS MACHINE OUT SEED END [KEYS [DUMPS [BURSTS]]]
#   v9r_go's run (tools/v9k/v9run.tcl: a fresh MACHINE, random power-on RAM and V9990 VRAM from SEED; KEYS, by default
#   v9l_keys: the shooting walk, then right and fire to END). At each picture, breakpoints at the start of each object
#   group of v9_pic (LABELS: the far bank's labels of msx/v9k/v9r.asm) note the sprite table's count so far (nsat), and
#   os_one notes each enemy slot's type and block; at sat_close:
#   - OUT/v9l_pic.txt, a line for each picture with a line over 16:
#     "P npic time camxw ed_ph st_map | marks name index ... | sat hex(4 bytes an entry) | lc hex(the 212 lines' counts)";
#   - OUT/v9l_sec.txt, a line each emulated second: "S time pictures pictures_over st_map camxw ed_ph".
#   tools/v9k/v9lines.py reads them.
#   - (K4b) OUT/wS_N.*: a band dump (rg_dump9) of the picture after each new worst of a scene (S 0 the street, 1
#     ED-209's fight: N its most sprites on a line, over 16), as soon as it is shown (v9_shown, polled every 2 ms of emulated time: before the next picture):
#     the previews' real moments.
source [file join [file dirname [file normalize [info script]]] v9run.tcl]

proc v9l_keys {end} {
    set k [lrange $::fxkeys 0 end-2]
    set n 0
    for {set t 9500} {$t < $end * 100} {incr t 20} {
        incr n
        lappend k [format %.2f [expr {$t / 100.0}]] [expr {$n % 25 == 0 ? "RJ" : ($n % 2 ? "RA" : "R")}]
    }
    return $k
}

proc v9l_go {rom labels machine out seed end {keys ""} {dumps ""} {bursts ""}} {
    file mkdir $out
    foreach f [glob -nocomplain -directory $out v9l_*.txt] { file delete $f }
    set ::v9l_out $out
    if {$keys eq ""} { set keys [v9l_keys $end] }
    if {[info commands v9r_start0] eq ""} { rename v9r_start v9r_start0 }
    proc v9r_start {seed end dumps keys} {
        v9r_start0 $seed $end $dumps $keys
        v9l_arm
    }
    v9r_go $rom $labels $machine $out $seed $end $dumps $keys $bursts
}

proc v9l_arm {} {
    set ::v9l_m {}
    set ::v9l_np 0
    set ::v9l_nov 0
    set ::v9l_sec 1
    set ::v9l_best {16 16}
    set ::v9l_wq 0
    set c {[pc_in_slot 3 0]}
    foreach n {obj_shots obj_robo obj_bullets obj_boom obj_crates obj_ed oe_ns oe_body} {
        debug set_bp $::rg_label($n) $c [list v9l_mark $n]
    }
    debug set_bp $::rg_label(vp1) $c {set ::v9l_m {}}
    debug set_bp $::rg_label(os_one) $c v9l_slot
    debug set_bp $::rg_label(sat_close) $c v9l_close
}
proc v9l_mark {n} { lappend ::v9l_m $n [peek 0x3915] }
proc v9l_slot {} {
    set ix [reg ix]
    if {[peek $ix] == 0} return
    set t [peek [expr {($ix + $::rg_label(en_type) - $::rg_label(en_on)) & 0xFFFF}]]
    lappend ::v9l_m [format s%02X_%04X $t $ix] [peek 0x3915]
}
proc v9l_put {name line} {
    set f [open [file join $::v9l_out $name] a]
    puts $f $line
    close $f
}
proc v9l_close {} {
    incr ::v9l_np
    set t [machine_info time]
    set lc [debug read_block memory 0x3D00 212]
    binary scan $lc cu* cnt
    set mx 0
    foreach c $cnt { if {$c > $mx} { set mx $c } }
    if {$mx > 16} {
        incr ::v9l_nov
        set ns [peek 0x3915]
        binary scan [debug read_block memory 0x3400 [expr {4 * $ns}]] H* sat
        binary scan $lc H* lch
        v9l_put v9l_pic.txt [format "P %d %.3f %d %d %d | %s | %s | %s" [peek16 0x3902] $t [peek16 0x3911] \
            [peek $::rg_label(ED_PH)] [peek $::rg_label(st_map)] $::v9l_m $sat $lch]
    }
    set sc [expr {[peek $::rg_label(ED_PH)] != 0}]
    if {$mx > [lindex $::v9l_best $sc] && !$::v9l_wq} {
        lset ::v9l_best $sc $mx
        set ::v9l_wq 1
        set ::v9l_wsh [peek16 0x3906]
        set ::v9l_wn 0
        after time 0.002 [list v9l_wpoll $sc $mx]
    }
    if {$t >= $::v9l_sec} {
        v9l_put v9l_sec.txt [format "S %.3f %d %d %d %d %d" $t $::v9l_np $::v9l_nov [peek $::rg_label(st_map)] \
            [peek16 0x3911] [peek $::rg_label(ED_PH)]]
        set ::v9l_sec [expr {int($t) + 1}]
    }
}
proc v9l_wpoll {sc mx} {
    if {[peek16 0x3906] != $::v9l_wsh || [incr ::v9l_wn] > 100} {
        v9l_wdump $sc $mx
    } else {
        after time 0.002 [list v9l_wpoll $sc $mx]
    }
}
proc v9l_wdump {sc mx} {
    set ::v9l_wq 0
    rg_dump9 [file join $::v9l_out [format w%d_%02d $sc $mx]] - [peek16 0x3902]
}
