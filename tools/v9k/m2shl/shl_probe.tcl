# tools/v9k/m2shl/shl_probe.tcl (m2shl, 2026-12-17): the pieces of map 2's shutter frames, beside m2dth's probe
# (tools/v9k/m2dth/dth_probe.tcl, sourced first through dth_lane.tcl with ::dth_probe 1). Before sourcing dth_lane.tcl:
# tools/v9k/m2shl/shl_lane.tcl sources it: the probed sites {name address bank ...} go into ::dp_extra, from the
# build's labels (shl_sites below), and shl_install wraps dp_on before the courses start. Adds the interrupts: "I t" at each outermost entry (ISR_RAM, CFCFh, the IM 2 vector) and "J t" at
# its return (a one-shot breakpoint on the interrupted PC with the SP after its RETI); nested entries are inside it.
# tools/v9k/m2shl/shlpieces.py reads the probe file.
proc shl_lab {f n} {
    set h [open $f]
    set t [read $h]
    close $h
    if {[regexp -line "^$n:\\s+equ \\\$(\[0-9a-fA-F\]+)" $t -> a]} { return [scan $a %x] }
    error "shl_probe.tcl: no label $n in $f"
}
# the sites: closing (FAR34, bank 60: m2_rows, m2_shut, m2_go) and opening (FAR30, bank 56: vo_phase, vo_copy, vo_go)
# by their labels plus the byte offsets of the instructions after the calls. A build with m2shl's m2_shf (FAR34's own
# frame of lines and walk, and m2_phase, the opening's twin) has these pieces there: c_sh and o_cp at each line's
# command (m2_fln, m2_oln), c_sl and o_sl at the walk's start (m2_walk), the opening's loop head m2ph1 (o_w after its
# wait), the commands' sites at m2_go and at the walk's own command (m2wc1, then m2wc3 or, a build whose walk runs in
# page 0's RAM (m2_rws), M2RG1 there) for both.
proc shl_has {f n} {
    set h [open $f]
    set t [read $h]
    close $h
    return [regexp -line "^$n:\\s+equ " $t]
}
proc shl_sites {pre} {
    set f34 $pre.far34.labels
    set f30 $pre.far30.labels
    set s {}
    if {[shl_has $f34 m2_shf]} {
        foreach {n lab off} {c_w m2ro5 6 c_sh m2_fln 0 c_sl m2_walk 0 c_go m2_go 0 c_ce m2_go 17 c_e m2ro6 0 c_kb m2_kblk 0 \
                o_w m2ph1 6 o_cp m2_oln 0 o_sl m2_walk 0 o_go m2_go 0 o_ce m2_go 17 m2ph1 m2ph1 0 \
                c_go m2wc1 0 o_go m2wc1 0} {
            lappend s $n [format 0x%04X [expr {[shl_lab $f34 $lab] + $off}]] 60
        }
        # the walk's command past its CE wait: m2wc3, or (m2_rws, run in page 0's RAM while FAR34 is mapped) M2RG1
        set ce [expr {[shl_has $f34 m2_rws] ? "M2RG1" : "m2wc3"}]
        foreach n {c_ce o_ce} { lappend s $n [format 0x%04X [shl_lab $f34 $ce]] 60 }
        return $s
    }
    foreach {n lab off} {c_w m2ro5 6 c_sh m2_shut 0 c_sl m2_shut 14 c_it m2sh1 0 c_go m2_go 0 c_ce m2_go 17 c_e m2ro6 0 c_kb m2_kblk 0} {
        lappend s $n [format 0x%04X [expr {[shl_lab $f34 $lab] + $off}]] 60
    }
    foreach {n lab off} {o_w vop1 3 o_cp vo_copy 0 o_sl vo_copy 33 o_it voc1 0 o_go vo_go 0 o_ce vo_go 17} {
        lappend s $n [format 0x%04X [expr {[shl_lab $f30 $lab] + $off}]] 56
    }
    return $s
}
set ::shl_in 0
proc shl_isr {} {
    if {$::shl_in} return
    set ::shl_in 1
    set sp [reg SP]
    set ret [expr {[peek $sp] + 256 * [peek [expr {($sp + 1) & 0xFFFF}]]}]
    set ::shl_ibp [debug set_bp $ret "\[reg SP\] == [expr {($sp + 2) & 0xFFFF}]" shl_isrx]
    dp_put "I [format %.6f [machine_info time]]"
}
proc shl_isrx {} {
    catch {debug remove_bp $::shl_ibp}
    set ::shl_in 0
    dp_put "J [format %.6f [machine_info time]]"
}
# ::shl_wp {lo hi} (optional): every CPU write to those addresses, "W t PC bank address value" (bank: F241h's, the one at
# 8000h), for the writers of M2SH_RAM's bytes (m2_walk's copy only, if no other code writes there)
proc shl_wph {} {
    dp_put "W [format %.6f [machine_info time]] [format %04X [reg PC]] [peek 0xF241] [format %04X $::wp_last_address] [format %02X $::wp_last_value]"
}
proc shl_install {} {
    if {[info procs shl_dpon0] ne ""} return
    rename dp_on shl_dpon0
    proc dp_on {} {
        shl_dpon0
        set ::shl_in 0
        debug set_bp 0xCFCF {} shl_isr
        if {[info exists ::shl_wp]} { debug set_watchpoint write_mem $::shl_wp {} shl_wph }
    }
}
