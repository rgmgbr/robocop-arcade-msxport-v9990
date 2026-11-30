# tools/v9k/v9pace.tcl (K3e, 2026-11-30): the pace of the V9990 edition's game ROM, a part at a time.
#
# v9p_go ROM LABELS MACHINE OUT SEED END START [KEYS [DUMPS [BURSTS]]]   (DUMPS, BURSTS: v9r_go's band dumps)
#   v9r_go's run (tools/v9k/v9run.tcl: a fresh MACHINE, random power-on RAM and V9990 VRAM from SEED, the shooting walk
#   or KEYS, no dumps); from START s to END s a breakpoint at each part of the main loop and of the V9990's picture
#   (LABELS: the far bank's labels file of msx/v9k/v9r.asm, which holds the main program's labels too) logs the
#   emulated time: OUT/v9p_ev.txt, a line an event "T NAME [VALUES]", written just before v9r_res.txt.
#   - main (a picture's loop; these five unconditioned), cad_set (the wait's end), tk_go (a tick), picture, show_set (the V9958's, when built);
#   - v9_pic, vp1 (its wait for the last picture's blank done), hud_build, hud_sprites, obj_shots, obj_robo,
#     obj_bullets, obj_slots, obj_ed, sat_close, cell_up (a cell into the cache);
#   - vp1 carries VARS9's v9_ovf, v9_ovmax and v9_miss so far; sat_close the lines of the table being built that carry
#     more than 16 sprites ("line:count ...").
# tools/v9k/v9pace.py reads it.
source [file join [file dirname [file normalize [info script]]] v9run.tcl]

proc v9p_go {rom labels machine out seed end start {keys ""} {dumps ""} {bursts ""}} {
    set ::v9p_ev {}
    set ::v9p_out $out
    set ::v9p_win [list $start $end]
    if {[info commands v9r_start0] eq ""} { rename v9r_start v9r_start0 }
    proc v9r_start {seed end dumps keys} {
        v9r_start0 $seed $end $dumps $keys
        after time [lindex $::v9p_win 0] v9p_arm
        after time [expr {$end - 0.02}] v9p_save
    }
    v9r_go $rom $labels $machine $out $seed $end $dumps $keys $bursts
}
proc v9p_arm {} {
    foreach n {main cad_set tk_go picture show_set} {
        if {[info exists ::rg_label($n)]} {
            debug set_bp $::rg_label($n) {} [list v9p_e $n]
            # (the cartridge's page 1 holds the main program in play: unconditioned, as v9run.tcl's tk_go)
        }
    }
    foreach n {v9_pic hud_build hud_sprites obj_shots obj_robo obj_bullets obj_slots obj_ed cell_up} {
        debug set_bp $::rg_label($n) {[pc_in_slot 3 0]} [list v9p_e $n]
    }
    debug set_bp $::rg_label(vp1) {[pc_in_slot 3 0]} v9p_vp1
    debug set_bp $::rg_label(sat_close) {[pc_in_slot 3 0]} v9p_sat
}
proc v9p_e {n} { lappend ::v9p_ev [format "%.6f %s" [machine_info time] $n] }
proc v9p_vp1 {} {
    lappend ::v9p_ev [format "%.6f vp1 %d %d %d" [machine_info time] [peek16 0x3908] [peek 0x390A] [peek16 0x390B]]
}
proc v9p_sat {} {
    binary scan [debug read_block memory 0x3D00 212] cu* counts
    set over {}
    set y 0
    foreach c $counts {
        if {$c > 16} { lappend over "$y:$c" }
        incr y
    }
    lappend ::v9p_ev [format "%.6f sat_close %s" [machine_info time] [join $over " "]]
}
proc v9p_save {} {
    set f [open [file join $::v9p_out v9p_ev.txt] w]
    puts $f [join $::v9p_ev "\n"]
    close $f
}
