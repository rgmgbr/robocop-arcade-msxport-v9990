# tools/v9k/nf8/e8run.tcl (nf8, 2026-12-19): round 5's check of the crane, the end and the sound: what a run of tools/v9k/nf6/c5lab.tcl gets more.
# Part of a ::bn_hook of tools/v9k/bn2/bn2.tcl, after c5lab.tcl (and burst.tcl, j4run.tcl where the run has them).
#   ::e8_snd 1        every sound command as the port asks and plays it (tools/v9k/jy9/jysnd.tcl, jyflow.tcl): OUT/jysnd.txt
#   ::e8_wav {A B}    the machine's mix recorded from the second A to B: OUT/bq_mix.wav (tools/v9k/bn2/bnsnd.tcl)
#   ::e8_then {T K ...}   keys K (rg_press) T seconds after the round's end (flow 1 or 2), the pilot's own keys gone by then
#   ::e8_arm {N W R}  weapon W with R rounds (BCD) in his hand behind the Nth line from the crane's making, as MAME's pilot poked it (weapon1-3)
#   ::e8_every S      and from then on a frame as shown every S seconds (tools/v9k/bn2/bnshot.tcl), till the run's end (0: none)
foreach {v d} {e8_snd 0 e8_wav {} e8_then {} e8_every 0 e8_arm {}} { if {![info exists ::$v]} { set ::$v $d } }
set ::E8_D [file dirname [file normalize [info script]]]
if {$::e8_snd} {
    catch { unset ::r4_n }
    upvar #0 ::r5_n ::r4_n
    source [file join $::E8_D .. jy9 jysnd.tcl]
    source [file join $::E8_D .. jy9 jyflow.tcl]
}
if {$::e8_wav ne {}} {
    lassign $::e8_wav ::bq_t0 ::bq_t1
    source [file join $::E8_D .. bn2 bnsnd.tcl]
}
# (each burst's file whole at once: j4run.tcl's jb_keep leaves them open, their last 256 KB unwritten till openMSX ends)
if {[info procs jb_end] ne ""} {
    catch { rename e8_jb_end0 {} }                              ;# (a run before this one in the same openMSX left it)
    rename jb_end e8_jb_end0
    proc jb_end {} { e8_jb_end0; if {!$::jb_on} { catch { flush $::jb_f } } }
}
proc e8_shot {} {
    if {![info exists ::r5_f]} return
    bn_shot [file join $::bn_o [format z%07.3f [machine_info time]]] e8_state
    after time $::e8_every e8_shot
}
proc e8_state {} { format "map %d round %d flow %d lives %d t %.3f" [r5_b st_map] [r5_b st_round] [r5_b flow] [r5_b lives] [machine_info time] }
catch { rename e8_fin0 {} }
rename r5_fin e8_fin0
proc r5_fin {} {
    e8_fin0
    foreach {t k} $::e8_then { after time $t [list rg_press $k] }
    if {$::e8_every} { after time $::e8_every e8_shot }
}
if {$::e8_arm ne {}} {
    catch { rename e8_line0 {} }
    rename r5_lineout e8_line0
    proc r5_lineout {n k} {
        e8_line0 $n $k
        if {$::c5_n0 > 0 && $n - $::c5_n0 == [lindex $::e8_arm 0]} {
            poke $::rg_label(wp_cur) [lindex $::e8_arm 1]
            poke $::rg_label(wp_ammo) [lindex $::e8_arm 2]
            r5_put "Q $n weapon [lindex $::e8_arm 1], rounds [lindex $::e8_arm 2]"
        }
    }
}
