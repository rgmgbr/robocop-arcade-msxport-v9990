# tools/v9k/eq1/soak.tcl (eq1f, 2026-12-21): a player that never tires. Whole games played by random hands that can be played again: a seed
# makes everything of a run (the machine, the build, the round it starts at, the hands, the power-on RAM, how the two video chips drift, F5,
# PAUSE, the weapons), and the same seed on the same ROM is the same run, tick for tick. One run after another in one headless openMSX, for hours;
# tools/v9k/eq1/soak.py --watch judges each as it ends and writes a line for it. Sourced through MSX-AI (msx_local_cmd). Before it:
#   ::sk_p, ::sk_f5, ::sk_inv   the prefixes of a D4 build (PRE.rom with its labels beside it): plain, CHEAT=1, CHEAT=1 INVULN=1
#   ::sk_o        the runs' folder: OUT/sNNNNN, the seed's number
#   ::sk_from, ::sk_to   the seeds, or ::sk_seeds {N {N key value ...} ...}, a seed alone or with things of its plan put otherwise
#   ::sk_more     1: sk_seeds first (tools/v9k/eq1/known.txt's), then sk_from to sk_to without them
#   ::sk_force    {key value ...}: the same for every seed of the list (machine build style round end drift lines period f5 pause weapon speed fill)
#   ::sk_shots    seconds at which a picture is kept (a failure played again: soak.py writes the line)
#   ::sk_spoil    {second kind ...}: faults put in on purpose, to see each found (sk_spoil_go: name lost stack level stop reset), with a picture after each
#   ::sk_then     {FILE ...}: scripts like this list's own, sourced one after another as each list is over
#   ::sk_chip     1 (default): every write to the V9990 followed under the real chip's rule (tools/v9k/hv1/chip.tcl)
#   ::sk_margin   1: how much room was left before each rule too (tools/v9k/eq2/margin.tcl; its judge margin.py)
# OUT/STOP (any file of that name) ends the list after the run that is going. OUT/ALL is written when the list is over.
#
# The machines: FS-A1GT and FS-A1ST with a GFX9000, with and without a MoonSound. The two chips: openMSX drives both by one clock, a real machine does
# not; so the V9958 shows one frame of 313 lines now and then (tools/v9k/fx58/drift.tcl's way: R#9 bit 1, the chip's alone), which puts its blank
# 51 lines further in the V9990's picture each time: "run", every PERIOD seconds, so that the whole frame is gone through again and again (a real
# pair drifts about a third of a frame a second); "fix", N lines from second 9 on; "none".
# The hands: the pilots of tools/v9k/jy5/r12same.tcl (rounds 1 and 2), tools/v9k/jy2/r4pilot.tcl with jy5/r4crowd.tcl (round 4) and
# tools/v9k/nf2/r5pilot.tcl (round 5) where a round must be got through, broken into by random stretches: standing, walking, crouching, shooting every way,
# jumping, climbing, keys at random; "idle" stands in the play, "demo" never presses START. His energy is never filled: the invulnerable build lives, the
# others die and see GAME OVER. PAUSE is the turbo R's own key, down for a moment or for some seconds: the game must go on under it (test ROM 59).
# The machine's own two keys (eq2m), never drawn, so that a seed's plan stays what it was: "speed", the R800's pace in percent of openMSX's (100), from the power-on on;
# "fill", what the memories hold at the power-on: "rand" (bn2.tcl's: the main RAM, the V9990's memory and palette by the seed), or, for all of them, the V9958's memory, the
# OPL4's wave memory and the SCC's waveforms too, "00", "FF" or a number, the seed of their random bytes.
#
# OUT/sNNNNN/soak.txt, "T KIND ...", T the machine's seconds:
#   P key value ...   the plan;   J m   a passage, by where it goes (front_mode);   R map round n   a round's first tick;   L flow v   its end asked;   G n   a new game's START
#   s map round flow hold ticks vi vbl life energy lives weapon x y state camx camy  sp  miss ovf  on tune fade lvl  bank8 banka pc    each second
#   A 0|1             the play stops or goes (a window, a death, the round's end)
#   C v               a request to the music (msx/ram.inc mus_q);   N 0|1   (no OPL4) every voice of the music silent, or not
#   K a d map round   the stack's deepest byte in a passage, that ended now: the address, the bytes left over what lies under the stack
#   W w a             a weapon put into his hands;   5   F5;   Z on s|off   the PAUSE key;   Y kind   a fault put in;   D n   the V9958's frames of 313 lines so far
#   Q ...             the pilots' phases;   X what ...   a fault seen while it ran (a picture xNNN.N is kept)
# OUT/sNNNNN/fm.txt (an OPL4): "T 0 RR VV", "T 1 RR VV" the FM's key, level and rhythm registers, "T w RR VV" the wave part's mix, levels and keys.
# OUT/sNNNNN/chip.*: tools/v9k/hv1/chip.tcl's, and chip.first, the second of each place's first time.
# OUT/sNNNNN/pNNN.N.*: a picture about every 20 seconds (tools/v9k/bn2/bnshot.tcl), with .v9state: sk_shown's line and the renderer's RAM.
foreach {n v} {sk_from 1 sk_to 99999 sk_seeds {} sk_force {} sk_shots {} sk_spoil {} sk_then {} sk_more 0 sk_chip 1 sk_every 20.0 sk_margin 0} { if {![info exists ::$n]} { set ::$n $v } }
set ::sk_did {}
set ::SK_DIR [file dirname [file normalize [info script]]]
set ::SK_T [file dirname $::SK_DIR]
source [file join $::SK_T bn2 bnqueue.tcl]

# --- random numbers: xorshift32, a stream for each user of them, so that a picture more in a replay moves nothing
proc sk_sow {s seed} {
    set h 7
    foreach c [split $s ""] { set h [expr {($h * 31 + [scan $c %c]) & 0xFFFFFF}] }
    set ::sk_x($s) [expr {(($seed * 2654435761 + $h * 40503) & 0xFFFFFFFF) | 1}]
    for {set i 0} {$i < 9} {incr i} { sk_r $s 2 }
}
proc sk_r {s n} {
    set x $::sk_x($s)
    set x [expr {($x ^ ($x << 13)) & 0xFFFFFFFF}]
    set x [expr {$x ^ ($x >> 17)}]
    set x [expr {($x ^ ($x << 5)) & 0xFFFFFFFF}]
    set ::sk_x($s) $x
    expr {($x >> 3) % $n}
}
proc sk_f {s a b} { expr {$a + ($b - $a) * [sk_r $s 10000] / 10000.0} }
proc sk_pick {s l} {                            ;# {value weight value weight ...}
    set n 0
    foreach {v w} $l { incr n $w }
    set k [sk_r $s $n]
    foreach {v w} $l { if {$k < $w} { return $v }; incr k [expr {-$w}] }
}

# --- a run's plan
proc sk_next {} {
    if {[file exists [file join $::sk_o STOP]]} { return "" }
    if {[llength $::sk_seeds]} {
        set s [lindex $::sk_seeds 0]
        set ::sk_seeds [lrange $::sk_seeds 1 end]
        lappend ::sk_did [lindex $s 0]
        if {![llength $::sk_seeds] && !$::sk_more} { set ::sk_from 1; set ::sk_to 0 }
        return $s
    }
    while {$::sk_from in $::sk_did} { incr ::sk_from }
    if {$::sk_from > $::sk_to} { return "" }
    set s $::sk_from
    incr ::sk_from
    return $s
}
proc sk_more {} { expr {[llength $::sk_seeds] || $::sk_from <= $::sk_to} }
proc sk_plan {} {
    set s [lindex $::sk_now 0]
    foreach w {plan hands drift f5 pause weapon front pics} { sk_sow $w $s }
    array unset ::sk
    set ::sk(seed) $s
    set ::sk(machine) [sk_pick plan {GTM 50 ST 25 STM 15 GT 10}]
    set ::sk(build) [sk_pick plan {inv 45 plain 30 f5 25}]
    set ::sk(style) [sk_pick plan {mixed 34 pilot 30 quiet 10 wild 19 idle 4 demo 3}]
    set ::sk(round) [sk_pick plan {1 20 2 25 3 5 4 25 5 25}]
    set ::sk(end) [sk_pick plan {300 40 420 40 600 20}]
    set ::sk(drift) [sk_pick plan {run 65 fix 25 none 10}]
    set ::sk(lines) [expr {1 + [sk_r plan 261]}]
    set ::sk(period) [format %.3f [sk_f plan 0.25 1.3]]
    set ::sk(f5) [expr {$::sk(build) eq "plain" || ($::sk(build) eq "inv" && [sk_r plan 10] < 4) ? 0 : 30 + [sk_r plan 80]}]      ;# the mean seconds between two F5 (0: none)
    set ::sk(pause) [expr {[sk_r plan 4] == 0 ? 25 + [sk_r plan 60] : 0}]
    set ::sk(weapon) [expr {[sk_r plan 2] ? 5 + [sk_r plan 25] : 0}]
    set ::sk(speed) 100
    set ::sk(fill) rand
    foreach {k v} [concat $::sk_force [lrange $::sk_now 1 end]] { set ::sk($k) $v }
    array unset ::rg_label
    set ::bn_machine [dict get {GTM Panasonic_FS-A1GT+gfx9000+moonsound GT Panasonic_FS-A1GT+gfx9000 STM Panasonic_FS-A1ST+gfx9000+moonsound ST Panasonic_FS-A1ST+gfx9000} $::sk(machine)]
    set ::bn_n [dict get [list plain $::sk_p f5 $::sk_f5 inv $::sk_inv] $::sk(build)]
    set ::bn_o [file join $::sk_o [format s%05d $s]]
    set ::bn_end $::sk(end)
    set ::bn_keys {0 -}
    set ::bn_seed [expr {$s * 7 + 1}]
    set ::bn_shots {}
    set ::bn_hook sk_hook
    if {$::sk_first} {                          ;# (the first machine of a session starts some microseconds later than the next ones: r12run.tcl)
        set ::sk_first 0
        set ::bn_o [file join $::sk_o first]
        set ::bn_end 6
        set ::bn_hook ""
        lappend ::bn_queue sk_plan
        return
    }
    set ::sk_now [sk_next]
    if {$::sk_now ne ""} { lappend ::bn_queue sk_plan }
}

# --- the machine: the R800's pace, what its memories hold (eq2m)
proc sk_speed {p} {
    set ::r800_freq_locked on
    if {$p == 100} return
    set ::r800_freq [expr {round(71590.90 * $p)}]
    set ::r800_freq_locked off
}
proc sk_fill {k} {                              ;# (as the cartridge's start first runs: what the BIOS finds moves its own time by microseconds, and the courses would part)
    if {$k eq "rand"} return
    if {[string is integer -strict $k] && $k ne "00"} {
        expr {srand($k * 13 + 5)}
        set l {}
        for {set i 0} {$i < 65537} {incr i} { lappend l [expr {int(rand() * 256)}] }
        set b [binary format c* $l]             ;# (65,537 bytes, so that no two banks hold the same at the same place)
    } else { set b [string repeat [binary format H2 $k] 65537] }
    foreach d [debug list] {
        if {$d ni {{Main RAM} VRAM {Sunrise GFX9000 VRAM} {Sunrise GFX9000 palette}} && ![string match "*MoonSound wave RAM" $d] && ![string match "*SCC" $d]} continue
        set n [debug size $d]
        if {[string match "*SCC" $d]} { set n 128 }
        set s [string range [string repeat $b [expr {$n / 65537 + 1}]] 0 [expr {$n - 1}]]
        if {$d eq "Sunrise GFX9000 palette"} {  ;# (its bytes' own bits)
            binary scan $s cu* l
            set m {}
            foreach {r g u z} $l { lappend m [expr {$r & 0x9F}] [expr {$g & 31}] [expr {$u & 31}] 0 }
            set s [binary format c* $m]
        }
        # (left as they are: page 3's segment from E000h on, the BIOS's; the turbo R's copies of its ROMs in the last 64 KiB; the first half of the V9958's memory, whose text this
        # edition shows on the machine's own screen)
        set l [list 0 $n]
        if {$d eq "VRAM"} { set l [list 65536 $n] }
        if {$d eq "Main RAM"} { set a [expr {([debug read ioports 0xFF] & ($n / 16384 - 1)) * 16384}]; set l [list 0 [expr {$a + 0x2000}] [expr {$a + 0x4000}] [expr {$n - 65536}]] }
        foreach {a e} $l { if {$e > $a} { debug write_block $d $a [string range $s $a [expr {$e - 1}]] } }
    }
}

# --- the pilots' procedures and state, without their files' own breakpoints, logs and ends
proc sk_procs {file {ren 0}} {
    set f [open [file join $::SK_T $file]]
    set t [string map {rg_press sk_want} [read $f]]
    close $f
    set c ""
    foreach line [split $t \n] {
        append c $line \n
        if {![info complete $c]} continue
        set w [string trimleft $c]
        set c ""
        if {$w eq "" || [string index $w 0] eq "#"} continue
        if {[regexp {^(debug|bn_bp|source) } $w] || [regexp {^set ::\w+ \[open} $w] || [regexp {^if \{\[info exists ::rs_f\]} $w]} continue
        if {!$ren && [regexp {^(rename|catch \{rename)} $w]} continue
        uplevel #0 $w
    }
}
proc sk_want {k} { set ::sk_k $k }
proc sk_log_q {who line} { if {[string index $line 0] in {Q E B}} { sk_put "Q $who [string range $line 0 160]" } }
proc sk_pilot {map} {
    set q [expr {$::sk(style) eq "quiet"}]
    if {$map in {1 2}} {
        foreach {v d} [list rs_map $map rs_mode [expr {$q ? "quiet" : "play"}] rs_n 0 rs_dumps {} rs_f ""] { set ::$v $d }
        sk_procs jy5/r12same.tcl
    } elseif {$map == 4} {
        foreach {v d} [list r4_mode [expr {$q ? "quiet" : "clear"}] r4_fill 0 r4_objs 0 r4_dt {} r4_lives {} r4_after 0] { set ::$v $d }
        sk_procs jy2/r4pilot.tcl
        sk_procs jy5/r4crowd.tcl 1
        proc r4_line {n k} {}
        proc r4_put {line} { sk_log_q r4 $line }
        proc r4_fin {} { set ::sk_out 1 }
    } elseif {$map == 3} {
        foreach {v d} [list r5_mode [expr {$q ? "quiet" : "clear"}] r5_fill 0 r5_objs 0 r5_dt {} r5_lives {} r5_pics {} r5_then 0 r5_after 0] { set ::$v $d }
        sk_procs nf2/r5pilot.tcl
        proc r5_lineout {n k} {}
        proc r5_put {line} { sk_log_q r5 $line }
        proc r5_fin {} { set ::sk_out 1 }
    }
}
# round 5's flights: the leg by the floor he stands on (a fall, a new life or a random stretch may have taken him off the pilot's)
proc sk_r5leg {} {
    set x [sk_w rx]; set y [sk_w ry]
    set ::r5_leg [expr {$y >= 960 ? 0 : $y >= 850 ? 1 : $y >= 700 ? ($x < 500 ? 2 : 4) : $y >= 590 ? ($x < 600 ? 3 : 5) : 6}]
    set ::r5_legt [expr {$::r5_n + 1}]
    array set ::r5_v {tslot "" tt 0 punch 0 on 0 since 0 try 0 held "" leg -1}
}

# --- the hands in the play: at each tick's start
proc sk_b {n {o 0}} { peek [expr {$::rg_label($n) + $o}] }
proc sk_w {n {o 0}} { peek16 [expr {$::rg_label($n) + $o}] }
set ::SK_DIRS {L 14 R 24 U 10 D 10 UL 7 UR 10 DL 4 DR 5 "" 16}
proc sk_noise_new {t} {
    set k [sk_pick hands {still 12 hold 26 pulse 26 jump 20 mash 14 held 4}]
    set n [expr {4 + [sk_r hands [expr {$k eq "still" ? 70 : 34}]]}]
    set ::sk_act [list $k [sk_pick hands $::SK_DIRS] [expr {1 + [sk_r hands 6]}] $t [expr {$t + $n}]]
}
proc sk_noise {t} {
    lassign $::sk_act kind dir b t0 t1
    set n [expr {$t - $t0}]
    switch $kind {
        still { return - }
        hold { return $dir }
        held { return ${dir}A }
        pulse { return [expr {$n % 4 < 2 ? "${dir}A" : $dir}] }
        jump { return [expr {$n % 20 < 2 ? "${dir}J" : $n % 4 < 2 ? "${dir}A" : $dir}] }
        mash {
            if {$n % $b == 0 || $::sk_mk eq "?"} { set ::sk_mk "[sk_pick hands $::SK_DIRS][sk_pick hands {A 40 J 15 AJ 5 {} 40}]" }
            return $::sk_mk
        }
    }
}
array set ::SK_NOISE {pilot 6 mixed 22 quiet 5 wild 70 idle 0}        ;# of a hundred stretches, how many are random
proc sk_hand {map} {
    set t [incr ::sk_ht]
    if {$::sk(style) in {idle demo}} { return - }
    # the same place for 90 ticks while the pilot plays: a random stretch, and round 5's leg looked for again
    set p "[sk_w rx] [sk_w ry]"
    if {$p eq $::sk_at} { incr ::sk_same } else { set ::sk_at $p; set ::sk_same 0 }
    if {$t >= [lindex $::sk_act 4]} {
        if {[sk_r hands 100] < $::SK_NOISE($::sk(style))} { sk_noise_new $t } else { set ::sk_act [list pilot "" 0 $t [expr {$t + 10 + [sk_r hands 50]}]] }
        set ::sk_mk ?
    }
    if {$::sk_same >= 90 && [lindex $::sk_act 0] eq "pilot" && ![sk_boss]} {
        set ::sk_same 0
        if {$map == 3} { sk_r5leg }
        sk_noise_new $t
        set ::sk_mk ?
    }
    set ::sk_k ""
    # the pilots keep their count of ticks and their own state: they are asked in the random stretches too, and not listened to
    if {!$::sk_out} {
        switch $map {
            1 - 2 { incr ::rs_k; set ::sk_k [rs_pilot $::rs_k]; if {$::sk_k eq "END"} { set ::sk_out 1; set ::sk_k "" } }
            4 { r4_tick }
            3 { r5_tick }
        }
    }
    if {[lindex $::sk_act 0] eq "pilot"} {
        if {$::sk_k ne ""} { return $::sk_k }
        sk_noise_new $t
        set ::sk_mk ?
    }
    return [sk_noise $t]
}
proc sk_boss {} { expr {[sk_b ED_PH] != 0} }
proc sk_press {k} { if {$k eq ""} { set k - }; if {$k ne $::sk_kp} { set ::sk_kp $k; rg_press $k } }
proc sk_tick {} {
    incr ::sk_nt
    set ::sk_tt [machine_info time]
    set m [sk_b st_map]; set r [sk_b st_round]
    if {"$m.$r" ni {1.1 2.2 4.4 3.5}} return
    if {$::sk_rk ne "$m.$r.$::sk_ends"} {
        set ::sk_rk "$m.$r.$::sk_ends"
        sk_put "R $m $r $::sk_nt"
        sk_paint
        set ::sk_gs 0
        set ::sk_out 0
        set ::sk_ht 0
        set ::sk_act {pilot "" 0 0 0}
        set ::sk_same 0
        if {[catch {sk_pilot $m} e]} { sk_put "X script pilot $m: $e" }
        set ::sk_live 0
    }
    if {$::sk(weapon) && $::sk_ht > 60 && [machine_info time] > $::sk_wt} {
        set ::sk_wt [expr {[machine_info time] + [sk_f weapon 0.3 1.7] * $::sk(weapon)}]
        if {[sk_b r_state] != 6 && [sk_b flow] == 0} {
            set w [sk_pick weapon [dict get {1 {1 1} 2 {1 1 2 2} 4 {1 1 2 2 3 4} 3 {1 1 2 2 3 4}} $m]]
            set a [expr {$w == 3 ? 0x15 : 0x30}]
            if {[sk_r weapon 3] == 0} { set a 0x02 }
            poke $::rg_label(wp_cur) $w
            poke $::rg_label(wp_ammo) $a
            sk_put "W $w [format %02x $a]"
        }
    }
    # a death: the new life's floor
    set st [sk_b r_state]
    if {$::sk_st == 6 && $st != 6 && $m == 3 && [info exists ::r5_n]} { sk_r5leg }
    set ::sk_st $st
    if {[catch {sk_hand $m} k]} { if {[incr ::sk_errs] < 4} { sk_put "X script hands $m: $k: [string map {\n { / }} [string range $::errorInfo 0 300]]" }; set k - }
    sk_press $k
}

# --- the hands out of the ticks: the front, the shooting range, the texts and the windows (every tenth of a second)
proc sk_beat {} {
    after time 0.1 sk_beat
    set now [machine_info time]
    if {$now < 7} return
    set m [sk_b st_map]; set r [sk_b st_round]; set fl [sk_b flow]
    if {$r in {1 2 4 5} && $fl == 0 && $m != 255 && $now - $::sk_tt < 0.7} return
    if {$m == 255} {                            ;# the range: the gun's place and the trigger
        if {$::sk(style) eq "idle"} { sk_press -; return }
        if {$now > $::sk_bt} { set ::sk_bt [expr {$now + [sk_f front 0.1 0.9]}]; set ::sk_bk [sk_pick front {L 3 R 3 U 3 D 3 UL 2 UR 2 DL 2 DR 2 "" 2}] }
        sk_press "$::sk_bk[expr {[incr ::sk_bn] % 4 < 2 ? {A} : {}}]"
        return
    }
    if {$r != 0} {                              ;# a text, a window: nothing, or a key now and then (START's key of the round stays down till its first tick)
        if {$::sk_gs} return
        if {[sk_r front 30] == 0} { sk_press [sk_pick front {- 6 A 2 R 1 L 1 D 1 J 1}] }
        return
    }
    if {$::sk_gm == 4 && $now - $::sk_gr < 45} {        ;# the name entry (msx/far15.asm bt_entry), then the attract
        if {$::sk(style) ne "idle"} { sk_press [sk_pick front {- 5 A 3 R 2 L 2 U 1 D 1}] }
        return
    }
    # the front: START after a while, once or twice (the attract, then the title), with the key of the round (the D4 builds: 2 to 5) held on
    if {$now < $::sk_gt || $::sk(style) eq "demo"} return
    switch $::sk_gs {
        0 {
            set ::sk_gk [expr {$::sk_rk eq "" ? $::sk(round) : [sk_pick front {1 20 2 25 3 5 4 25 5 25}]}]
            if {$::sk_gk == 1} { set ::sk_gk "" }
            sk_put "G [incr ::sk_gn] key [expr {$::sk_gk eq {} ? {1} : $::sk_gk}]"
            set ::sk_gp [expr {1 + [sk_r front 3]}]
            sk_press "${::sk_gk}A"; set ::sk_gs 1; set ::sk_gt [expr {$now + 0.3}]
        }
        1 { sk_press [expr {$::sk_gk eq "" ? "-" : $::sk_gk}]; incr ::sk_gp -1; set ::sk_gs 2; set ::sk_gt [expr {$now + ($::sk_gp > 0 ? [sk_f front 1.0 6] : 16)}] }
        2 {
            if {$::sk_gp > 0} { sk_press "${::sk_gk}A"; set ::sk_gs 1; set ::sk_gt [expr {$now + 0.3}]; return }
            sk_press -
            set ::sk_gs 0
            set ::sk_gt [expr {$now + ([sk_r front 7] == 0 ? [sk_f front 30 90] : [sk_f front 0.5 9])}]
        }
    }
}

# --- F5, PAUSE, the drift
proc sk_f5_go {} {
    after time [sk_f f5 [expr {$::sk(f5) * 0.4}] [expr {$::sk(f5) * 1.6}]] sk_f5_go
    if {[sk_b st_round] == 0 || [sk_b flow] != 0} return
    keymatrixdown 7 0x02
    sk_put 5
    after time 0.3 { keymatrixup 7 0x02 }
}
proc sk_pz {} {
    after time [sk_f pause [expr {$::sk(pause) * 0.4}] [expr {$::sk(pause) * 1.6}]] sk_pz
    sk_pz_on [expr {[sk_r pause 3] ? [sk_f pause 0.05 2.5] : [sk_f pause 3.5 8]}]
}
proc sk_pz_on {d} { set ::turborpause on; sk_put "Z on [format %.2f $d]"; after time $d "sk_pz_off [incr ::sk_zn]" }
proc sk_pz_off {n} { if {$n == $::sk_zn && $::turborpause} { set ::turborpause off; sk_put "Z off" } }
proc sk_dr {} {                                 ;# one frame of the V9958's with 313 lines, or as many in a row as "fix" asks for
    if {$::sk(drift) eq "run"} { after time [sk_f drift [expr {$::sk(period) * 0.5}] [expr {$::sk(period) * 1.5}]] sk_dr; set ::sk_dk 1 }
    if {$::sk_dc >= 0} return
    set ::sk_dc $::sk_dk
    set ::sk_db [debug probe set_bp VDP.IRQvertical {[debug probe read VDP.IRQvertical]} sk_dr_vbl]
}
proc sk_dr_vbl {} {                             ;# (each change holds from the next frame on)
    set r9 [debug read {VDP regs} 9]
    if {$::sk_dc == $::sk_dk} { debug write {VDP regs} 9 [expr {$r9 | 2}] }
    if {$::sk_dc == 0} {
        debug write {VDP regs} 9 [expr {$r9 & ~2}]
        debug probe remove_bp $::sk_db
        set ::sk_dc -1
        incr ::sk_dn $::sk_dk
        return
    }
    incr ::sk_dc -1
}

# --- what is written down
proc sk_put {s} { puts $::sk_fl "[format %.4f [machine_info time]] $s" }
proc sk_shown {} {
    set l "round [sk_b st_round] flow [sk_b flow] hold [sk_b V9_HOLD] t [format %.4f [machine_info time]] tick $::sk_nt seed $::sk(seed)"
    set c "cam [sk_w cam_x] [sk_w cam_y] map [sk_b st_map] win [expr {![sk_live]}]"
    if {[sk_b st_map] == 3 && [sk_b st_round] == 5} {
        append c " late [expr {[debug read {Main RAM} [expr {9 * 16384 + 0x1B9F}]] != 0}] scn [debug read {Main RAM} [expr {9 * 16384 + 0x3947}]] cab [expr {[debug read {Main RAM} [expr {9 * 16384 + 0x1B8A}]] ? {1} : {-}}]"
    }
    if {[sk_b st_map] == 4} { append c " arena [debug read {Main RAM} [expr {9 * 16384 + 0x1B8A}]]" }       ;# (M4_AR, msx/v9k/v9ram4.inc)
    set v ""
    if {[sk_b st_map] in {1 2 3 4}} { set v " vars [rg_bytes {Main RAM} [expr {([sk_b st_map] in {1 2} ? 8 : 9) * 16384 + 0x3900}] 512]" }
    return "$c | $l$v"
}
proc sk_live {} { expr {[sk_b flow] == 0 && [sk_b V9_HOLD] == 0 && [sk_b st_round] in {1 2 4 5} && [sk_b r_state] != 6 && [machine_info time] - $::sk_tt < 0.5} }
proc sk_alive {} {                              ;# the play goes or stands (twenty times a second)
    after time 0.05 sk_alive
    set a [sk_live]
    if {$a != $::sk_live} { set ::sk_live $a; sk_put "A $a" }
    if {!$::sk_opl} {
        set v 0                                 ;# (the music's voices: the PSG's three, the SCC's but its channel 2, the effects' own: msx/sound.asm)
        foreach r {8 9 10} { set v [expr {$v | ([debug read {PSG regs} $r] & 31)}] }
        foreach r {10 12 13 14} { set v [expr {$v | ([debug read $::sk_scc [expr {$::SK_SCCV + $r - 10}]] & 15)}] }
        set v [expr {$v != 0 && [sk_b mus_on] != 0}]    ;# (an effect takes the PSG's voices too: the driver's own word that a tune plays)
        if {$v != $::sk_nv} { set ::sk_nv $v; sk_put "N $v" }
    }
}
# the stack (msx/ram.inc STK_DEEP: CE52h up to CFCEh, under it the sound's interrupt routine; map 1 keeps OM_RAM's 27 bytes at its foot, so CE6Dh is taken
# for the foot on every map): the room below SP filled with a pattern as each passage begins, read every second: the lowest byte that is no longer the pattern's
set ::SK_S0 0xCE71                              ;# (from test ROM 61's builds on the effects' clock lies in CE6Dh to CE70h: msx/ram.inc pcm_t0, pcm_fra)
proc sk_paint {} {
    if {$::sk_low < 0x10000} { sk_put "K [format %04X $::sk_low] [expr {$::sk_low - $::SK_S0}] $::sk_lw" }
    set ::sk_low 0x10000
    if {$::sk_wipe} { set ::sk_pp 0; return }
    set sp [reg SP]
    if {$sp <= $::SK_S0 || $sp > 0xCFCF} { set ::sk_pp 0; return }
    set ::sk_pp 1
    set ::sk_low $sp
    set ::sk_lw "[sk_b st_map] [sk_b st_round]"
    debug write_block memory $::SK_S0 [string repeat \xE5 [expr {$sp - $::SK_S0}]]
}
proc sk_stack {} {
    if {$::sk_wipe} return
    if {!$::sk_pp} { sk_paint; return }
    binary scan [debug read_block memory $::SK_S0 [expr {0xCFCF - $::SK_S0}]] H* h
    set i 0
    while {[string range $h $i [expr {$i + 31}]] eq "e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5"} { incr i 32 }
    while {[string range $h $i [expr {$i + 1}]] eq "e5"} { incr i 2 }
    set a [expr {$::SK_S0 + $i / 2}]
    if {$a < $::sk_low} { set ::sk_low $a }
    if {$::sk_low - $::SK_S0 < 24 && !$::sk_sx} { set ::sk_sx 1; sk_fault "stack [format %04X $::sk_low] [expr {$::sk_low - $::SK_S0}] bytes left" }
}
proc sk_spoil_go {k} {
    sk_put "Y $k"
    set p0 [expr {([sk_b st_map] in {3 4} ? 9 : 8) * 16384 + 0x3900}]
    switch $k {
        name { for {set i 0} {$i < 8192} {incr i 74} { foreach b {0x7C000 0x7E000} { debug write {Sunrise GFX9000 VRAM} [expr {$b + $i}] [expr {[debug read {Sunrise GFX9000 VRAM} [expr {$b + $i}]] ^ 9}] } } }
        lost { debug write {Main RAM} [expr {$p0 + 11}] [expr {[debug read {Main RAM} [expr {$p0 + 11}]] + 3 & 255}] }
        stack { poke [expr {$::SK_S0 + 9}] 0 }
        level { poke $::sk_sn(op_lvl) 10 }
        stop { poke $::rg_label(mus_q) 255 }
        reset { poke $::SK_S0 0xC7; reg PC $::SK_S0 }
    }
    after time 0.03 [list bn_shot [file join $::bn_o y$k] sk_shown]
}
proc sk_fault {s} {
    sk_put "X $s"
    if {[incr ::sk_fx] <= 6} { bn_shot [file join $::bn_o [format x%05.1f [machine_info time]]] sk_shown }
}
proc sk_sec {} {
    after time 1 sk_sec
    set now [machine_info time]
    set m [sk_b st_map]; set r [sk_b st_round]; set fl [sk_b flow]
    if {"$m.$r.$fl" ne $::sk_pas} { set ::sk_pas "$m.$r.$fl"; set ::sk_pt $now; if {$now > 6} { sk_paint } }
    sk_stack
    set v {- - - -}
    if {$::sk_opl} { set v "[peek $::sk_sn(op_on)] [peek $::sk_sn(op_tune)] [peek $::sk_sn(op_fade)] [peek $::sk_sn(op_lvl)]" } else { set v "[sk_b mus_on] - [sk_b mus_fade] -" }
    set p0 [expr {($m in {3 4} && $r in {4 5} ? 9 : 8) * 16384 + 0x3900}]
    sk_put [format "s %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d  %04X  %d %d  %s  %02X %02X %04X" $m $r $fl [sk_b V9_HOLD] $::sk_nt $::sk_vi [sk_b vbl_count] $::sk_nb \
        [sk_b r_energy] [sk_b lives] [sk_b wp_cur] [sk_w rx] [sk_w ry] [sk_b r_state] [sk_w cam_x] [sk_w cam_y] [expr {$::sk_low & 0xFFFF}] \
        [expr {[debug read {Main RAM} [expr {$p0 + 11}]] + 256 * [debug read {Main RAM} [expr {$p0 + 12}]]}] \
        [expr {[debug read {Main RAM} [expr {$p0 + 8}]] + 256 * [debug read {Main RAM} [expr {$p0 + 9}]]}] $v [sk_b sh_8] [sk_b sh_a] [reg PC]]
    if {$::sk_dn != $::sk_dl} { set ::sk_dl $::sk_dn; sk_put "D $::sk_dn" }
    # what stands still: the V9990's frames (three seconds without one, five while a round is loaded: round 4's takes 6.0 s behind a GAME OVER at 80 %; a slower R800 longer by its pace), the
    # ticks (twelve in the play with no window)
    if {$now > 14 && $::sk_vi == $::sk_vl} { if {[incr ::sk_vs] == int(ceil(($fl == 0 && [sk_b V9_HOLD] == 0 ? 300.0 : 500.0) / $::sk(speed)))} { sk_fault "still no frame of the V9990 for $::sk_vs s, pc [format %04X [reg PC]] iff [reg iff] im [reg im] sp [format %04X [reg SP]]"; sk_giveup } } else { set ::sk_vs 0; set ::sk_vl $::sk_vi }
    if {$r in {1 2 4 5} && $m != 255 && $fl == 0 && $now - $::sk_tt > 12 && $now - $::sk_pt > 12} {
        if {!$::sk_ts} { set ::sk_ts 1; sk_fault "still no tick for 12 s in the play, pc [format %04X [reg PC]] iff [reg iff] sp [format %04X [reg SP]]"; sk_giveup }
    }
}
proc sk_giveup {} { after time 4 { sk_put "X end given up"; bn_done } }
proc sk_fm {} {
    set v $::wp_last_value
    switch [expr {$::wp_last_address & 0xFF}] {
        196 { set ::sk_f0 $v }
        197 { if {$::sk_f0 >= 0xB0 && $::sk_f0 <= 0xBD || $::sk_f0 >= 0x40 && $::sk_f0 <= 0x55} { puts $::sk_ff [format "%.4f 0 %02X %02X" [machine_info time] $::sk_f0 $v] } }
        198 { set ::sk_f1 $v }
        199 { if {$::sk_f1 >= 0xB0 && $::sk_f1 <= 0xBD || $::sk_f1 >= 0x40 && $::sk_f1 <= 0x55} { puts $::sk_ff [format "%.4f 1 %02X %02X" [machine_info time] $::sk_f1 $v] } }
        126 { set ::sk_fw $v }
        127 { if {$::sk_fw >= 0xF8 || $::sk_fw >= 0x50 && $::sk_fw < 0x80} { puts $::sk_ff [format "%.4f w %02X %02X" [machine_info time] $::sk_fw $v] } }
    }
}
# chip.first: "T table key", the second at which chip.tcl met each place of its tables first (its own tables have the counts)
proc sk_places {} {
    set ::sk_fk [open [file join $::bn_o chip.first] w]
    set b [info body ch_n]
    if {[string first sk_fk $b] < 0} {
        proc ch_n {a k {n 1}} [string map {{else { set ::ch_${a}($k) $n }} {else { set ::ch_${a}($k) $n; catch { puts $::sk_fk "[format %.3f [machine_info time]] $a $k" } }}} $b]
    }
}
proc sk_pic {} {
    after time [expr {$::sk_every * [sk_f pics 0.5 1.5]}] sk_pic
    if {[machine_info time] > 12} { bn_shot [file join $::bn_o [format p%05.1f [machine_info time]]] sk_shown }
}
proc sk_off {} {
    if {![info exists ::sk_fl]} return
    catch { set ::r800_freq_locked on }         ;# (the next machine of this session starts at its own pace)
    catch { set ::turborpause off }
    catch { sk_stack }
    sk_paint
    sk_put "E end ticks $::sk_nt vi $::sk_vi"
    close $::sk_fl
    unset ::sk_fl
    close $::sk_ff
    catch { close $::sk_fk }
    if {[file exists [file join $::sk_o STOP]]} { set ::bn_queue {} }
    if {![llength $::bn_queue]} {
        set f [open [file join $::sk_o ALL] w]
        close $f
        set ::sk_more 0
        if {[llength $::sk_then]} { after realtime 3 { set f [lindex $::sk_then 0]; set ::sk_then [lrange $::sk_then 1 end]; source $f } }
    }
}
proc sk_hook {} {
    foreach {n v} {sk_nt 0 sk_vi 0 sk_nb 0 sk_tt -9 sk_rk "" sk_ends 0 sk_out 1 sk_ht 0 sk_same 0 sk_at "" sk_act {pilot "" 0 0 0} sk_mk ? sk_k "" sk_kp "" sk_live 0 sk_wt 0 sk_st 0 sk_errs 0
        sk_bt 0 sk_bk "" sk_bn 0 sk_gs 0 sk_gn 0 sk_gk "" sk_gm 0 sk_dc -1 sk_dk 1 sk_dn 0 sk_dl 0 sk_low 0x10000 sk_lw "" sk_pp 0 sk_sx 0 sk_fx 0 sk_pas "" sk_pt 0 sk_vl -1 sk_vs 0 sk_ts 0
        sk_nv -1 sk_f0 0 sk_f1 0 sk_fw 0 sk_ni 0 sk_zn 0 sk_wipe 1 sk_gr 0 sk_gp 0} { set ::$n $v }
    set ::sk_fl [open [file join $::bn_o soak.txt] w]
    fconfigure $::sk_fl -buffering line
    set ::sk_ff [open [file join $::bn_o fm.txt] w]
    fconfigure $::sk_ff -buffersize 65536
    set l {}
    foreach k [lsort [array names ::sk]] { lappend l $k $::sk($k) }
    sk_put "P $l rom [file tail $::bn_n] prefix $::bn_n"
    sk_speed $::sk(speed)
    set ::sk_opl [string match "*M" $::sk(machine)]
    catch { array unset ::bl43 }                ;# (tools/v9k/nf2/r5pilot.tcl reads them once: another build's in this session)
    array unset ::sk_sn
    set f [open $::bn_n.snd.labels r]
    foreach line [split [read $f] "\n"] { if {[regexp {^(\w+):\s+equ\s+\$([0-9a-fA-F]+)} $line -> name hex]} { set ::sk_sn($name) [expr {"0x$hex"}] } }
    close $f
    set ::sk_scc ""
    foreach d [debug list] { if {[string match "*SCC*" $d]} { set ::sk_scc $d } }
    set ::SK_SCCV [expr {[string match "*SCC*" $::sk_scc] ? 0xAA : 0}]
    sk_put "I debuggables [llength [debug list]] scc {$::sk_scc} [expr {$::sk_scc ne {} ? [debug size $::sk_scc] : 0}]"
    if {$::sk_chip} { source [file join $::SK_T hv1 chip.tcl]; set ::ch_rule 1; set ::ch_v 0x30; set ::ch_crc 0; ch_on $::bn_o $::bn_end; sk_places }
    if {$::sk_margin && $::sk_chip} { source [file join $::SK_T eq2 margin.tcl]; mg_on $::bn_o }
    if {[string first sk_off [info body ::bn_done]] < 0} { proc ::bn_done {} "sk_off\n[info body ::bn_done]" }
    debug set_bp $::rg_label(tk_go) {} sk_tick
    bn_bp 9 bn_step {incr ::sk_nb}
    debug set_watchpoint write_io 0x66 {($::wp_last_value & 1)} {incr ::sk_vi}
    debug set_watchpoint write_mem $::rg_label(flow) {} { sk_put "L flow $::wp_last_value"; if {$::wp_last_value != 0} { incr ::sk_ends } }
    debug set_watchpoint write_mem $::rg_label(mus_q) {$::wp_last_value != 0} { sk_put "C $::wp_last_value" }
    debug set_bp $::rg_label(init) {} { if {[incr ::sk_ni] == 1} { sk_fill $::sk(fill) } else { sk_fault "reset the cartridge's start run again ($::sk_ni)" } }
    debug set_bp 0 {} { if {[machine_info time] > 1} { sk_fault "reset address 0 run, sp [format %04X [reg SP]] from [format %04X [peek16 [reg SP]]]"; if {$::sk_fx > 3} { sk_giveup } } }
    # (a restart wipes page 3's RAM, the stack's room too: read before it, painted again after: msx/game.asm restart, rs_det. Every passage comes by rs_det,
    # front_mode telling to where: 0 the attract, 1 the title's start, 2 the next round, 3 the shooting range, 4 the name entry)
    debug set_bp $::rg_label(restart) {} { if {!$::sk_wipe} { sk_stack }; set ::sk_wipe 1; sk_paint }
    debug set_bp $::rg_label(rs_det) {} {
        incr ::sk_ends; set ::sk_wipe 0; sk_paint
        set ::sk_gm [sk_b front_mode]; set ::sk_gr [machine_info time]
        sk_put "J $::sk_gm"
        # (PAUSE down over a passage: up to test ROM 57 the firmware's own interrupt routine ran there, and stood still while the key was on)
        if {$::sk(pause) && [sk_r pause 2]} { after time [sk_f pause 0.0 2.0] "sk_pz_on [sk_f pause 6.0 9.0]" }
        if {$::sk_gm in {0 4}} { set ::sk_gs 0; set ::sk_gt [expr {[machine_info time] + [sk_f front 0.5 9]}] }
    }
    if {$::sk_opl} {
        debug set_watchpoint write_io {0xC4 0xC7} {} sk_fm
        debug set_watchpoint write_io {0x7E 0x7F} {} sk_fm
    }
    set ::sk_gt [sk_f front 8 16]
    after time 0.1 sk_beat
    after time 1.02 sk_sec
    after time 8 sk_alive
    after time [sk_f pics 12 24] sk_pic
    if {$::sk(f5)} { after time [expr {30 + [sk_f f5 0 $::sk(f5)]}] sk_f5_go }
    catch { set ::turborpause off }
    if {$::sk(pause)} { after time [sk_f pause 9 40] sk_pz }
    if {$::sk(drift) ne "none"} {
        while {$::sk(drift) eq "fix" && ($::sk_dk * 51 - $::sk(lines)) % 262} { incr ::sk_dk }
        after time 9 sk_dr
    }
    foreach {t k} $::sk_spoil { after time $t [list sk_spoil_go $k] }
    foreach t $::sk_shots { after time $t [list bn_shot [file join $::bn_o [format q%07.3f $t]] sk_shown] }
}

file mkdir $::sk_o
foreach f {ALL STOP} { file delete [file join $::sk_o $f] }
set ::sk_first 1
set ::sk_now [sk_next]
if {$::sk_now ne ""} { set ::bn_queue {sk_plan}; bn_qnext }
