# TM3J item 3: the OPL4 write at 103.0216 s of TM3H/TM3I's walk (FM 8Dh in the draft, 95h in the new build): the walk
# (tick-locked inputs, no io trace) to 103.1 s with probes at the V9990's interrupt (CFFDh), fm_w and op_c's writes.
set SP $::env(SP)
source $SP/v9k/tm3c/tools/v9k/paltime.tcl
source $SP/tm3g_work/walk.tcl
set W $::env(TM3J_OUT)
set ::tq_name p3
proc tio_disarm {} {}
proc k4f_arm {} { k4f_arm0; tb_arm; pr_arm }
proc pr_arm {} {
    catch {close $::pr_fh}
    set ::pr_fh [open $::PR_OUT w]
    set w {[machine_info time] > 103.0205 && [machine_info time] < 103.0219}
    debug set_bp 0xCFFD $w {pr_put ISR}
    debug set_bp 0x8D1A $w {pr_put FMW}
    debug set_bp 0x9234 $w {pr_put OWR2}
    debug set_watchpoint write_mem 0xF2CD $w {pr_put OPCW}
}
proc pr_put {tag} {
    set s ""
    for {set i 0} {$i < 14} {incr i} { append s [format " %04X" [peek16 [expr {[reg sp] + 2 * $i}]]] }
    puts $::pr_fh [format "%s %.7f pc %04X sp %04X af %04X bc %04X de %04X hl %04X ix %04X iy %04X iff %d opc %d p2 %02X stk%s" $tag [machine_info time] [reg pc] [reg sp] [reg af] [reg bc] [reg de] [reg hl] [reg ix] [reg iy] [reg iff] [peek 0xF2CD] [debug read ioports 0xFE] $s]
    flush $::pr_fh
}
