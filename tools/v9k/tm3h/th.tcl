# TM3H's runs (2026-12-03): tools/v9k/tm2c.tcl's runs, plus a dump at every front frame inside the windows (written only
# when the V9990's VRAM, registers or palette changed: OUT/TAG.ev lists every frame), the front's events and every
# command the front's layer is given (OUT/TAG.ev E and X lines). MODE reset: game's START at 15 s, the reset button at
# 33 s, START again at 48 s, the end at 70 s. MODE gameA: game's, the frames dumped in the first front alone, the end at
# 31 s; gameB: game's, the frames dumped after GAME OVER alone (a first front's dumps may move the play's random word).
set SP $::env(SP)
set K $SP/v9k/tm3c
set W $SP/tm3h_work
source $K/tools/v9k/tm2c.tcl
proc th_log {s} { puts $::th_fh $s; flush $::th_fh }
if {[info procs tc_go0] eq ""} { rename tc_go tc_go0 }
if {[info procs tc_fvbl0] eq ""} { rename tc_fvbl tc_fvbl0 }
proc tc_go {} {
    set mode $::TCMODE
    if {$mode in {reset gameA gameB}} { set ::TCMODE game }
    tc_go0
    set ::TCMODE $mode
    catch {close $::th_fh}
    set ::th_fh [open [file join $::tc_out $::TCTAG.ev] w]
    set ::th_v ""; set ::th_r ""; set ::th_p ""
    tc_lab $::TCLAB.far3.labels ::L3
    tc_lab $::TCLAB.far32.labels ::L32
    set c "\[peek $::L(sh_a)\] == $::L3(FAR3_BANK)"
    foreach n {fs_dark fs_waitz fs_slide fs_pal fs_flash fs_type fr_story fr_spic bp_screen bp_type fr_film x_front fr_out} {
        if {[info exists ::L3($n)]} { debug set_bp $::L3($n) $c [list th_ev $n] }
    }
    debug set_bp $::L32(fv_exec) {} th_cmd
    if {$mode eq "gameA"} {
        foreach id [after info] { if {[lindex [after info $id] 0] eq "tc_end"} { after cancel $id } }
        after time 31.0 tc_end
    }
    if {$mode eq "reset"} {
        foreach id [after info] { if {[lindex [after info $id] 0] eq "tc_end"} { after cancel $id } }
        after time 33.0 th_reset
        after time 48.0 tc_start
        after time 70.0 tc_end
    }
}
proc th_front {} { expr {$::tc_s < 2 || $::tc_s >= 6} }
proc th_ev {n} {
    if {![th_front]} return
    th_log [format "E %.6f %s vbl %d b %d ce %d" [machine_info time] $n [peek $::L(vbl_count)] [reg b] [expr {[debug read ioports 0x65] & 1}]]
}
proc th_cmd {} {
    if {![th_front]} return
    set b $::L32(fv_cmdb); set s ""
    for {set i 0} {$i < 15} {incr i} { append s [format %02X [peek [expr {$b + $i}]]] }
    th_log [format "X %.6f vbl %d ce %d %s" [machine_info time] [peek $::L(vbl_count)] [expr {[debug read ioports 0x65] & 1}] $s]
}
proc th_reset {} {
    foreach id [after info] {
        set c [after info $id]
        if {[lindex $c 0] eq "tc_over" || [string match *PACE* $c]} { after cancel $id }
    }
    th_log [format "RESET %.6f" [machine_info time]]
    tc_log [format "RESET %.3f" [machine_info time]]
    set ::tc_s 0
    reset
}
proc tc_fvbl {} {
    tc_fvbl0
    set t [machine_info time]
    switch $::TCMODE {
        reset { if {$t < 33.0 || $t > 66.0} return }
        gameA { if {$t < 10.30 || $t > 28.80} return }
        gameB { if {$::tc_s < 6} return }
        default { if {!(($t >= 10.30 && $t <= 28.80) || $::tc_s >= 6)} return }
    }
    set n [format f%08.4f $t]
    set v [debug read_block {Sunrise GFX9000 VRAM} 0 0x80000]
    set r [debug read_block {Sunrise GFX9000 regs} 0 64]
    set p [debug read_block {Sunrise GFX9000 palette} 0 256]
    if {$v eq $::th_v && $r eq $::th_r && $p eq $::th_p} { th_log "F $n same"; return }
    set ::th_v $v; set ::th_r $r; set ::th_p $p
    rg_dump9_now [file join $::tc_dir $n] - $::tc_nt
    th_log "F $n dump"
}
