# tools/gate/k2probe.tcl (K2a, 2026-11-30): the enemies' slots and bullets a logic tick, for the crowds' checks
# against MAME (docs/V9990_CROWDS.md). Source it after gate.tcl; give `k2p_on` as a tr or g job's EXTRA. At each
# en_update's end (label rp_tick: every slot has run) OUT/TAG_k2p.txt gets a line:
#   TICK MAP CAM_X BULLETS | s0 s1 | f2 .. f6 | x8 ..
# each slot its type in hex when on, "-" when free: the street slot and the up-high one (sl_blk), the field slots
# (fo_blk), then the crowd slots (msx/ram.inc XS_B1 / XS_B2 by the map); BULLETS the live entries of eb_tab.
proc k2p_on {} {
    catch {debug remove_bp $::k2p_bp}
    set ::k2p_f [gt_open ${::gt_tag}_k2p.txt]
    set ::k2p_bp [debug set_bp [L rp_tick] 1 k2p_tick]
}
proc k2p_sl {b} {
    if {[debug read memory $b]} { return [format " %02x" [debug read memory [expr {$b + 1}]]] }
    return " -"
}
proc k2p_tick {} {
    set sl [L SL_LEN]
    set m [debug read memory [L st_map]]
    set s " |"
    foreach k {0 1} { append s [k2p_sl [expr {[L sl_blk] + $sl * $k}]] }
    append s " |"
    for {set k 0} {$k < 5} {incr k} { append s [k2p_sl [expr {[L fo_blk] + $sl * $k}]] }
    append s " |"
    set xn 0
    if {$m == 1 && ![catch {L XS_B1} xb]} { catch {L XS_N1} xn }
    if {$m == 2 && ![catch {L XS_B2} xb]} { catch {L XS_N2} xn }
    for {set k 0} {$k < $xn} {incr k} { append s [k2p_sl [expr {$xb + $sl * $k}]] }
    set nb 0
    for {set k 0} {$k < [L EB_N]} {incr k} {
        if {[debug read memory [expr {[L eb_tab] + [L EB_LEN] * $k}]]} { incr nb }
    }
    set n [expr {[info exists ::tr_n] ? $::tr_n : 0}]
    set cx [expr {[debug read memory [L cam_x]] + 256 * [debug read memory [expr {[L cam_x] + 1}]]}]
    catch {puts $::k2p_f "$n $m $cx $nb$s"}
}
