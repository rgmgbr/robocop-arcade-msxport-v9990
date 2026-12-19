# tools/v9k/nf5/r5p5.tcl (nf5, 2026-12-19): nf2's round 5 pilot (tools/v9k/nf2/r5pilot.tcl: the courses, the log) with what step nf5 added to
# the round. A ::bn_hook as that one; its lines, and more in OUT/r5_log.txt:
#   "O n C23..C25 ..."  the third run of crowd slots (msx/ram.inc XS_B5)
#   "W n r0 r1 ..."     the records that wait (W5_L) when the list changes;  "U ..." the fixed code's queues: never used on this map
#   "N n rec slot camx" the slot is -1: the spawner makes a man straight into his block (the next line "O" has him)
#   "V n rec ..."       nothing: no record goes at once here
#   "I n e m"           his energy at a tick's start, under its maximum, before the pilot fills it: the loss of the tick before
#   "G n b0 b1 .."      the weapons' marks (sh_hit, J5_HIT) when they change
# More modes:
#   sync       a MAME run's keys, tick by tick (tools/v9k/nf5/r5sync.py's table ::r5_tab): ::r5_off MAME's tick for the port's tick n is
#              n + ::r5_off (default 1); ::r5_force 1: his place too, put to MAME's when it is off at the tick's start while he stands or walks
#              in both (logged: "J n dx dy"); ::r5_until the last tick; ::r5_energy 1: his energy MAME's of the tick before (default 0: filled)
#              ::r5_weapon 1 (the default): a weapon that MAME's player is given (nf1's pilots poke it), the same tick, with its shots
#              ::r5_time0: the tick whose start finds TIME at 0:00 (default 0: none)
#              ::r5_nogate 1: the crowd's gate lets everybody in at once (W5_OFF), as MAME's crowd
#   quiet2     quiet, his way stopped 60 ticks at every floor's end (who waits comes in)
#   noise      another course (::r5_base: clear, quiet, flights, clamps) with a hand that errs: now and then (::r5_odds in a thousand ticks) it
#              presses anything for 5 to 45 ticks, and the pilot finds its way back; ::r5_dice the random numbers' seed
foreach {v d} {r5_base clear r5_odds 15 r5_dice 1 r5_off 1 r5_force 0 r5_until 0 r5_energy 0 r5_weapon 1 r5_nogate 0 r5_time0 0} { if {![info exists ::$v]} { set ::$v $d } }
source [file join [file dirname [file normalize [info script]]] .. nf2 r5pilot.tcl]
for {set i 0} {$i < $::rg_label(XS_N5)} {incr i} { set a [expr {$::rg_label(XS_B5) + $i * $::r5_sl}]; lappend ::r5_blk C[expr {23 + $i}] $a $a }
set ::r5_w5 ""
set ::r5_mk ""
proc r5l_sync {t} {
    upvar #0 ::r5_st s
    set i [expr {$::r5_n + $::r5_off}]
    if {$i >= [llength $::r5_sk] || ($::r5_until && $::r5_n >= $::r5_until)} { return "" }
    if {$i > 0} {
        set st [lindex $::r5_sst [expr {$i - 1}]]
        if {$::r5_force && $s(st) == 0 && $st == 0} {
            set x [lindex $::r5_sx [expr {$i - 1}]]
            set y [lindex $::r5_sy [expr {$i - 1}]]
            if {$s(x) != $x || $s(y) != $y} {
                r5_put "J $::r5_n [expr {$s(x) - $x}] [expr {$s(y) - $y}]"
                foreach {a v} [list $::rg_label(rx) $x $::rg_label(ry) $y] {
                    debug write memory $a [expr {$v & 255}]
                    debug write memory [expr {$a + 1}] [expr {($v >> 8) & 255}]
                }
            }
        }
        if {$::r5_energy} { poke $::rg_label(r_energy) [lindex $::r5_sen [expr {$i - 1}]] }
        if {$::r5_nogate} { poke $::rg_label(W5_OFF) 1 }
        if {$::r5_weapon && $i > 1 && [info exists ::r5_sam]} {
            set w [lindex $::r5_swp [expr {$i - 1}]]
            if {$w > 0 && $w != [lindex $::r5_swp [expr {$i - 2}]] && $w != [peek $::rg_label(wp_cur)]} {
                poke $::rg_label(wp_cur) $w
                poke $::rg_label(wp_ammo) 0x[lindex $::r5_sam [expr {$i - 1}]]
                r5_put "Q $::r5_n weapon $w given"
            } elseif {$w > 0 && $w == [peek $::rg_label(wp_cur)] && "0x[lindex $::r5_sam [expr {$i - 1}]]" > "0x[lindex $::r5_sam [expr {$i - 2}]]"} {
                poke $::rg_label(wp_ammo) 0x[lindex $::r5_sam [expr {$i - 1}]]
                r5_put "Q $::r5_n its shots given again"
            }
        }
        if {$::r5_time0 && $::r5_n == $::r5_time0} {
            poke $::rg_label(t_min) 0
            poke $::rg_label(t_sec) 0
            r5_put "Q $::r5_n TIME 0:00"
        }
    }
    return [lindex $::r5_sk $i]
}
set ::r5_walks(sync) {{r5l_sync}}
if {[info exists ::r5_tab]} { source $::r5_tab }
set ::r5_walks(quiet2) {}
foreach l [r5_way punch] { lappend ::r5_walks(quiet2) $l {r5l_stand 60} }
lappend ::r5_walks(quiet2) {r5l_to_boss punch} {r5l_stand 1500}
# (nf2's leg took the top of a crate for the flight's steps and walked off it again, for ever: past both ends it walks on to the foot)
catch {rename r5l_flight0 ""}
rename r5l_flight r5l_flight0
proc r5l_flight {t n up how {stop 0}} {
    upvar #0 ::r5_st s
    lassign [lindex $::R5_FLIGHT $n] k fx fy tx ty
    set x0 [expr {$up ? $fx : $tx}]; set y0 [expr {$up ? $fy : $ty}]
    if {$s(st) == 0 && $s(y) != $y0 && (($s(x) > $fx + 4 && $s(x) > $tx + 4) || ($s(x) < $fx - 4 && $s(x) < $tx - 4))} {
        set g [r5_goto $t $x0 $how]
        if {$g ne ""} { return $g }
    }
    r5l_flight0 $t $n $up $how $stop
}
set ::r5_walks(noise) {}
foreach l $::r5_walks($::r5_base) { lappend ::r5_walks(noise) [concat r5l_noise $l] }
set ::r5_burst {0 -}
expr {srand($::r5_dice)}
proc r5l_noise {t leg args} {
    set k [$leg $t {*}$args]
    if {$k eq ""} { return "" }
    lassign $::r5_burst left keys
    if {$left > 0} { set ::r5_burst [list [expr {$left - 1}] $keys]; return $keys }
    if {rand() * 1000 < $::r5_odds} {
        set any {L R U D A J LA RA LJ RJ DA UA LU RU LD RD RJA LJA -}
        set keys [lindex $any [expr {int(rand() * [llength $any])}]]
        set ::r5_burst [list [expr {5 + int(rand() * 41)}] $keys]
        r5_put "Q $::r5_n the hand errs: $keys for [lindex $::r5_burst 0]"
    }
    return $k
}
catch {rename r5_tick0 ""}
rename r5_tick r5_tick0
proc r5_tick {} {
    if {!$::r5_end && [r5_b st_map] == 3 && [r5_b st_round] == 5} {
        set n [expr {$::r5_n + 1}]
        set e [r5_b r_energy]
        set m [r5_b r_emax]
        if {$e < $m} { r5_put "I $n $e $m" }
        set z {}
        for {set i 0} {$i < [r5_b W5_N]} {incr i} { lappend z [r5_b W5_L $i] }
        if {$z ne $::r5_w5} { set ::r5_w5 $z; r5_put "W $n $z" }
        set z "[rg_bytes memory $::rg_label(sh_hit) 3] [rg_bytes memory $::rg_label(J5_HIT) 9]"
        if {$z ne $::r5_mk} { set ::r5_mk $z; r5_put "G $n $z" }
    }
    r5_tick0
}
