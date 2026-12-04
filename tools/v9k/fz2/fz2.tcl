# FZ2: FZ1's fz.tcl with the game's path under a drift: START at 10 s, the play with no key to GAME OVER, the record
# (bt_over), the name entry (bt_entry) with a name typed (attack: a letter and its sound 2Dh; right or left held between
# letters), then the front and its attract, no START at the end. Logged beside fz.tcl's lines: KEY, the effects queued
# (SQ), rfi_on entered with pcm_fr set (RFI: an effect's refill in the front's way), pcm_fr's writes (PCMFR).
source SP/fz1_work/fz.tcl
proc fz_start {} { fz_log [format "START-SKIPPED %.4f" [machine_info time]] }
if {[info procs fz_go_fz1] eq ""} { rename fz_go fz_go_fz1 }
proc fz_go {} {
    fz_go_fz1
    fz_lab $::FP.far15.labels ::L15
    fz_lab $::FP.snd.labels ::LS
    set c15 "\[peek $::L(sh_a)\] == $::L15(FAR15_BANK)"
    foreach n {x_bt_over x_bt_entry} { debug set_bp $::L15($n) $c15 [list fz2_ev $n] }
    set f [open $::FP.snd.bin rb]; fconfigure $f -translation binary; seek $f [expr {$::LS(rfi_on) - 0x8000}]; set ::fz2_rs [read $f 4]; close $f
    set ::fz2_rfi 0
    debug set_bp $::LS(rfi_on) "\[debug read_block memory $::LS(rfi_on) 4\] eq \$::fz2_rs && \[peek $::L(pcm_fr)\] != 0" fz2_rfi
    debug set_watchpoint write_mem $::L(pcm_fr) {} fz2_pf
    debug set_watchpoint write_mem [list $::L(sfx_qb) [expr {$::L(sfx_qb) + 7}]] {} fz2_sq
    after time 10.0 {fz_log [format "PRESS-START %.4f" [machine_info time]]; rg_press A; after time 0.4 {rg_press -}}
}
proc fz2_rfi {} { incr ::fz2_rfi; fz_log [format "RFI %.5f n %d iff %d sp %04X" [machine_info time] $::fz2_rfi [reg iff] [reg sp]] }
proc fz2_pf {} { fz_log [format "PCMFR %.4f %d" [machine_info time] $::wp_last_value] }
proc fz2_sq {} { fz_log [format "SQ %.4f %02X" [machine_info time] $::wp_last_value] }
proc fz2_key {k} { rg_press $k; fz_log [format "KEY %.4f %s" [machine_info time] $k] }
proc fz2_ev {n} {
    fz_ev $n
    if {$n ne "x_bt_entry"} return
    set t 1.5
    foreach {k hold gap} {A 0.15 0.5 R 0.6 0.4 A 0.15 0.5 R 0.3 0.4 A 0.15 0.5 L 0.4 0.4 A 0.15 0.5 A 0.15 0.5} {
        after time $t [list fz2_key $k]
        after time [expr {$t + $hold}] [list fz2_key -]
        set t [expr {$t + $hold + $gap}]
    }
}
