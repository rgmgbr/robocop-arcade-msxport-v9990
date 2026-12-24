# tools/v9k/ot5/winview.tcl (ot5, 2026-12-24): the windows' changes of layer A's view in openMSX: when each comes, counted from the V9990's frame interrupt. To be sourced in a headless
# openMSX. Before it: ::wv_rom (the ROM's prefix: its .rom and .labels), ::wv_o (the log), ::wv_machine (Panasonic_FS-A1GT+gfx9000+moonsound, Panasonic_FS-A1ST+gfx9000); optionally
# ::wv_rounds, ::wv_seed (the memories' noise), ::wv_more N: N lives more, each lost a little later in its first seconds than the one before; and in each the V9990 is given one frame of 312 lines
# (R#7's PAL bit for a frame), so that its frames stand 50 lines further on against the V9958's from then on: in the emulator they keep one place to each other for ever, on real machines any.
# Each round begins on a machine just powered, by its key; every life is lost by the clock, 1.5 s after it has begun, until the game is over. The log: "v T" the frame routine behind the VI's
# flag (V9_ILH), "w T PC VR ON" R#17 selected at PC, with P#5's VR and R#8's display bit; "r ROUND", "d T" a death, "o T" the game over. tools/v9k/ot5/winlog.py reads it.
source [file join [file dirname [file dirname [file normalize [info script]]]] .. openmsx_game.tcl]
foreach {v d} {wv_rounds {4 5 7 8 9} wv_seed 41 wv_more 0} { if {![info exists ::$v]} { set ::$v $d } }
array set ::wv_key {4 {0 0x10} 5 {0 0x20} 7 {0 0x80} 8 {1 0x01} 9 {1 0x02}}
proc wv_put {line} { puts $::wv_f $line }
proc wv_l {name} { return $::rg_label($name) }
proc wv_sel {} {
    if {$::wp_last_value != 17} return
    wv_put [format "w %.7f %04x %d %d" [machine_info time] [reg PC] [expr {([debug read ioports 0x65] >> 6) & 1}] [expr {[debug read {Sunrise GFX9000 regs} 8] >> 7}]]
}
proc wv_start {} {
    if {[peek [wv_l st_round]]} {
        after time 0.2 { keymatrixup {*}$::wv_key($::wv_r); keymatrixup 8 0xFF }
        set ::wv_since -1
        after time 1 wv_play
        return
    }
    if {[incr ::wv_k] & 1} { keymatrixdown 8 0x01 } else { keymatrixup 8 0xFF }
    after time [expr {$::wv_k & 1 ? 0.9 : 1.1}] wv_start
}
proc wv_play {} {
    set t [machine_info time]
    if {$t > $::wv_end || ![peek [wv_l st_round]]} {              ;# (the front again)
        wv_put [format "o %.5f" $t]
        after time 2 wv_next
        return
    }
    if {![peek [wv_l t_run]] || [peek [wv_l V9_HOLD]]} {
        set ::wv_since -1
    } elseif {$::wv_since < 0} {
        set ::wv_since $t
        if {$::wv_more} {
            debug write {Sunrise GFX9000 regs} 7 [expr {[debug read {Sunrise GFX9000 regs} 7] | 8}]
            after time 0.0167 { debug write {Sunrise GFX9000 regs} 7 [expr {[debug read {Sunrise GFX9000 regs} 7] & 0xF7}] }
        }
    } elseif {$t - $::wv_since > 1.5 + 0.017 * ($::wv_n % 60)} {
        if {[incr ::wv_n] <= $::wv_more} { poke [wv_l lives] 3 }
        foreach {n v} {t_min 0 t_sec 1 t_sub 1} { poke [wv_l $n] $v }
        wv_put [format "d %.5f" $t]
        set ::wv_since [expr {$t + 2}]
    }
    after time 0.0171 wv_play
}
proc wv_go {} {
    rg_ram_random $::wv_seed
    set ::wv_k 0
    set ::wv_n 0
    set ::wv_end [expr {[machine_info time] + 90 + 6 * $::wv_more}]
    after time 10 { keymatrixdown {*}$::wv_key($::wv_r); wv_start }
    debug set_bp [wv_l V9_ILH] {} { wv_put [format "v %.7f" [machine_info time]] }
    debug set_watchpoint write_io 0x64 {} wv_sel
}
proc wv_next {} {
    foreach {n i} [debug breakpoint list] { debug breakpoint remove $n }
    foreach {n i} [debug watchpoint list] { debug watchpoint remove $n }
    if {![llength $::wv_rounds]} { wv_put done; close $::wv_f; set ::pause on; return }
    set ::wv_rounds [lassign $::wv_rounds ::wv_r]
    wv_put "r $::wv_r"
    rg_fresh $::wv_machine $::wv_rom.rom wv_go
}
rg_labels $::wv_rom.labels
set ::wv_f [open $::wv_o w]
wv_next
