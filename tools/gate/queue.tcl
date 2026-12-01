# tools/gate/queue.tcl: the gate's runs one after the other, and its standard job lists. Sourced by
# gate.tcl.
#
# gq_go NAME JOBS: checks the labels of every ROM the jobs name (an error at once when one is missing, or
# when they are not that ROM's: gt_bins), takes each ROM's SHA-256, removes what an earlier run of the
# same tags left in OUT (their logs, dumps and traces), then runs each job in turn. It returns at once:
# the runs go on by timers.
#   OUT/NAME_jobs.txt   a header "# list NAME whole|NOT whole|custom ...: <the ROMs and their SHA-256>"
#                       (whole: the jobs are gt_jobs NAME's for their ROM, the standard list), then
#                       the jobs as given (report.py reads them: what was run, on what);
#   OUT/NAME_prog.txt   a line as each job ends: the seconds so far and its result line (gt_end);
#   OUT/NAME_res.txt    the result lines, each ending "rom=<SHA-256> machine=<machine> list=NAME", and
#                       a last line "END NAME: <n> jobs, the queue finished", written when all is done
#                       ("END NAME: ABORTED {why}" when an error stopped the queue itself: gq_safe);
#   OUT/NAME_pid.txt    openMSX's process id, written before the first job: what tools/gate/gqwait.py
#                       stops when the queue goes silent.
# Wait for a queue only with tools/gate/gqwait.py (README, "Running a gate"): every wait has a deadline.
# A bare `until [ -f OUT/NAME_res.txt ]` waited a day on 2026-11-20 for lists that had never started.
# A job that cannot start, whose machine fails, or that has not ended after GQ_TIMEOUT s of real time
# gets "TAG ERROR {why}" as its result and the queue goes on. One queue at a time in a session: gq_go
# refuses a second while one runs (a second gq_go would take over the first one's state). A job:
#   {g ROM MACHINE TAG SCENE SEED END DUMPS [TLAT TLN [ROUND [EXTRA]]]}    gt_scene (gate.tcl)
#   {p1 ROM MACHINE TAG SEED}                                              p1_go (probes.tcl)
#   {tr ROM MACHINE TAG SCENE SEED END MODE [REC [ROUND [TDUMPS [KDUMPS]]]]}  tr_go (tr.tcl)
#   {ch ROM MACHINE TAG SEED}                                              ch_go (cheat.tcl)
#   {bs ROM MACHINE TAG SEED}                                              bs_go (boss.tcl)
#   {wt ROM MACHINE TAG}                                                   wt_go (probes.tcl)
#   {fr ROM MACHINE TAG SEED END DUMPS STILL}                              fr_go (probes.tcl)
#   {v9 ROM MACHINE TAG SEED}                                              v9_go (v9k.tcl: the V9990 bench;
#                                                                          its ROM's labels are not the game's)
set ::GQ_TIMEOUT 600
set ::GQ_LISTS {gate extra probes cheat front}
# the front's moments (s from power-on, no key), by machine, and its end: each in the middle of a phase
# where VRAM's shown area holds for 1.5 s or more (test92, sampled every 0.25 s: on the Expert 12.75-16.25 s,
# 25-26.75, the title 33.25-37, 37.25-39.25, then the cycle again 38 s later; the other machines the
# same pictures, shifted by their own boot: the HB-F1XDJ 2.5-2.75 s earlier, the C-BIOS 0.75-1 s, the
# turbo R 0-0.5 s), so that a moment is the same picture from run to run even if the front moved by a
# frame or two. FRONT_STILL: the title's moments whose palette holds too (front.py compares the whole
# picture there; the HB-F1XDJ's first title still fades).
set ::FRONT_END 76
set ::FRONT_AT {
    e {14.5 25.9 35.1 38.2 52.4 63.8 73.0}
    x {11.9 23.2 32.5 35.6 49.8 61.0 70.4}
    g {14.5 25.9 35.1 38.2 52.0 63.4 72.6}
    c {13.6 25.0 34.2 37.4 51.5 62.9 72.1}
    p {13.6 25.0 34.1 37.2 51.4 62.8 72.0}
}
set ::FRONT_STILL {e {35.1 73.0} x {70.4} g {35.1 72.6} c {34.2 72.1} p {34.1 72.0}}

proc gq_go {name jobs} {
    if {[info exists ::gq_done] && !$::gq_done} {
        error "the queue $::gq_name is still running: one queue at a time (wait for it, or start a fresh openMSX)"
    }
    # first of all, so that a gq_go that fails below leaves no earlier run's result for a waiter to take
    file delete [gt_path ${name}_res.txt] [gt_path ${name}_prog.txt] [gt_path ${name}_pid.txt] [gt_path ${name}_stall.txt]
    set roms {}
    foreach job $jobs { if {[lsearch -exact $roms [lindex $job 1]] < 0} { lappend roms [lindex $job 1] } }
    array unset ::gq_sha
    set head {}
    foreach rom $roms {
        set game 0
        foreach job $jobs { if {[lindex $job 1] eq $rom && [lindex $job 0] ne "v9"} { set game 1 } }
        if {$game} { gt_labels $rom }
        set ::gq_sha($rom) [gt_sha [file join $::GT_ROMS game_$rom.rom]]
        lappend head "game_$rom.rom $::gq_sha($rom)"
    }
    set kind custom
    if {[lsearch -exact $::GQ_LISTS $name] >= 0} {
        set std [gt_jobs $name [lindex $roms 0]]
        set kind [expr {$std eq $jobs ? "whole" : "NOT whole ([llength $jobs] jobs, the list's [llength $std])"}]
    }
    foreach job $jobs { gq_clean [lindex $job 3] }
    set ::gq_name $name
    set ::gq_jobs $jobs
    set ::gq_all $jobs
    set ::gq_res {}
    set ::gq_done 0
    set ::gq_t0 [clock seconds]
    gt_write ${name}_pid.txt [list [pid]]
    gt_write ${name}_jobs.txt [concat [list "# list $name $kind: [join $head {; }]"] $jobs]
    gq_line "start 0s [llength $jobs] jobs"
    gq_next
}
# gq_seq {NAME JOBS NAME JOBS ...}: the lists one after the other, each its own queue (its own files, as if
# gq_go had been called for it when the one before ended); `gqwait.py OUT NAME NAME ...` waits for them
# all. A list that cannot start gets "END NAME: ABORTED {why}" and the lists after it are not run.
proc gq_seq {lists} {
    if {[llength $lists] % 2 || ![llength $lists]} { error "gq_seq: pairs of a name and its jobs" }
    set ::gq_after [lrange $lists 2 end]
    if {[catch {gq_go [lindex $lists 0] [lindex $lists 1]} err]} { set ::gq_after {}; error $err }
}
proc gq_seqnext {} {
    if {![info exists ::gq_after] || ![llength $::gq_after]} { return }
    lassign $::gq_after n j
    set ::gq_after [lrange $::gq_after 2 end]
    if {[catch {gq_go $n $j} err]} {
        set ::gq_after {}
        catch {gt_write ${n}_res.txt [list "END $n: ABORTED {gq_go: $err}"]}
    }
}
# gq_clean TAG: what an earlier run of TAG left: OUT/TAG_*, OUT/dumps/TAG_*, TRACE/TAG.ram (a folder used
# twice must not mix two runs)
proc gq_clean {tag} {
    set old [concat [glob -nocomplain -directory $::GT_OUT -- ${tag}_*] [glob -nocomplain -directory [file join $::GT_OUT dumps] -- ${tag}_*]]
    if {[file exists [file join $::GT_TRACE $tag.ram]]} { lappend old [file join $::GT_TRACE $tag.ram] }
    foreach f $old { file delete $f }
}
proc gq_line {text} {
    set f [open [gt_path ${::gq_name}_prog.txt] a]
    puts $f $text
    close $f
}
proc gq_next {} {
    if {![llength $::gq_jobs]} {
        gq_line "end [expr {[clock seconds] - $::gq_t0}]s"
        gt_write ${::gq_name}_res.txt [concat $::gq_res [list "END $::gq_name: [llength $::gq_all] jobs, the queue finished"]]
        set ::gq_done 1
        gq_seqnext
        return
    }
    set job [lindex $::gq_jobs 0]
    set ::gq_jobs [lrange $::gq_jobs 1 end]
    set ::gq_tj [clock seconds]
    set ::gq_job $job
    set ::gt_done 0
    set args [lassign $job kind]
    set go [dict create g gt_scene p1 p1_go tr tr_go ch ch_go bs bs_go wt wt_go fr fr_go v9 v9_go]
    if {![dict exists $go $kind]} { gq_fail $job "no job kind $kind"; return }
    if {[catch {[dict get $go $kind] {*}$args} err]} { gq_fail $job $err; return }
    after realtime 0.2 [list gq_safe [list gq_wait $job]]
}
proc gq_wait {job} {
    if {$::gt_done} { gq_done1 $::gt_res; return }
    if {[info exists ::rg_error]} { gq_fail $job "machine: $::rg_error"; return }
    if {[clock seconds] - $::gq_tj > $::GQ_TIMEOUT} { gq_fail $job "no end after $::GQ_TIMEOUT s"; return }
    after realtime 0.2 [list gq_safe [list gq_wait $job]]
}
proc gq_fail {job why} {
    catch {gt_clean}
    set ::pause on
    gq_done1 "[lindex $job 3] ERROR {$why} checks=none"
}
proc gq_done1 {result} {
    set rom [lindex $::gq_job 1]
    append result " rom=[expr {[info exists ::gq_sha($rom)] ? $::gq_sha($rom) : {none}}] machine=[lindex $::gq_job 2] list=$::gq_name"
    lappend ::gq_res $result
    gq_line "[expr {[clock seconds] - $::gq_t0}]s $result"
    after realtime 0.3 [list gq_safe gq_next]
}
# gq_safe CMD: the queue's timers run through it. An error in a timer would end the chain of timers and
# leave the queue silent for ever, with no result file; it ends the queue instead, with a result file
# whose last line says why (report.py then fails the list: no end line for its jobs).
proc gq_safe {cmd} {
    if {[catch {uplevel #0 $cmd} err] == 1} { gq_abort "$cmd: $err" }
}
proc gq_abort {why} {
    set ::gq_after {}
    catch {gt_clean}
    set ::pause on
    set ::gq_done 1
    catch {gq_line "abort [expr {[clock seconds] - $::gq_t0}]s $why"}
    catch {gt_write ${::gq_name}_res.txt [concat $::gq_res [list "END $::gq_name: ABORTED {$why}"]]}
}

# --- the standard lists (gates89's scenes and seeds, kept since: the same game on every gate)
# The five machines: the tag's letter, openMSX's name, the seed of map 1's walk and of the light, the
# seed of the scenes of maps 2, 3 and 5.
set ::GT_MACH {
    e Gradiente_Expert20       11 5
    x Sony_HB-F1XDJ_128K_Lite  22 6
    g Panasonic_FS-A1GT        33 7
    c C-BIOS_MSX2              44 9
    p C-BIOS_MSX2+             55 8
}
# (M1F500b) a disk ROM that the BIOS starts before the game: the Expert with the DDX 3.0 disk interface in slot 1 and
# the ROM in slot 2 (tools/openmsx_game.tcl rg_fresh_go's MACHINE+@EXT), the Sony HB-F500P's case (its drive at 0-1).
# Release 1.0.0 froze there (the disk's H.TIMI on the game's RAM; its RAM search left bank 0 at 6000h). The game
# starts GT_DT_D s later than on the plain Expert (254 VBLs, the disk's set-up): the gate list runs map 1's walk on it
# as on the Expert (the same keys and dumps: its own course, a smoke run with its own reference rows), and the front
# list the front with no key, at the Expert's moments + GT_DT_D (the same pictures)
set ::GT_DISK {d Gradiente_Expert20+@DDX_3.0 11 5}
set ::GT_DT_D 4.239
proc gt_dt {l} { set o {}; foreach t $l { lappend o [format %.3f [expr {$t + $::GT_DT_D}]] }; return $o }
proc gt_seq {from to step} {
    set l {}
    for {set t $from} {$t <= $to} {incr t $step} { lappend l $t }
    return $l
}
# gt_mv N T...: test92's seconds T after N of the scene's forced clears, moved by the user's longer holds
# (gate.tcl gt_late) and rounded to 0.1 s: the dumps, logs, windows and ends that follow the game's moments
proc gt_mv {n args} {
    set l {}
    foreach t $args { lappend l [format %.1f [gt_late $t $n]] }
    return $l
}
# gt_jobs LIST ROM [...]: a job list for gq_go. Tags are <machine letter>_<run>.
#   gate ROM       the gate (24 runs): map 1's walk to 130 s on the five machines (13 dumps at 24-96 s;
#                  the turbo R's 24-60, 66 (62 since TB139) and 96 s; the others' 24-96 (24-90 since TB139, 24-84 since FINAL1): on Hard (fid2 on) its walk ends in a game over
#                  at 72.4 s, in ED-209's fight, and a new game shows its first picture at 94.3 s; the
#                  dump at 66 s shows the fight, the one at 96 s the new game: test92's walk, on Normal,
#                  ended at 63.8 s and its dumps were 90 and 96 s);
#                  maps 2 and 3 on the five and map 5 on the Expert and the HB-F1XDJ, each with its
#                  dumps and the raster timing log (map 2: to 63 s, dumps 48-62 s, the log from 24.5 s
#                  for 2,300 frames; map 3: to 82 s, 62-76 s, from 40 s for 2,400; map 5: to 92 s,
#                  60-90 s, from 52 s for 2,300); the police car's light on the five; the watchers'
#                  positive control on the Expert and the HB-F1XDJ (wt_go). Every scene run carries
#                  the holds probe over its play window (hp_on).
#   extra ROM      map 2 to its end without a shot, to 100 s, a dump a second at 55-99 s, five machines
#   probes ROM     the Expert's map 2 again with the VDP probe (31.0-31.5 s) and the starving probe
#                  (30-62 s)
#   cheat ROM      the cheat build's F5 chain on the Expert and the HB-F1XDJ; then (b6c) map 2's boss point on
#                  both (bs_go, boss.tcl: round 2 to the clear and map 3, about 400 s each)
#   front ROM      the front with no key on the five machines (fr_go): dumps at FRONT_AT, to FRONT_END s
#   rec ROM        the same-logic records on the Expert and the HB-F1XDJ: map 1 (130 s), map 2 from
#                  round 2 (100 s), map 3 from round 5 (70 s), map 5 from round 7 (85 s): <l>_r<map>
#   play ROM NAME  their replays on ROM: tags <l>_<NAME><map>
proc gt_jobs {list rom args} {
    set jobs {}
    switch -- $list {
        v9k {
            # the V9990 bench (K0): the test ROM on each of the edition's machines (v9k.tcl)
            foreach {t m seed} $::GT_V9 { lappend jobs [list v9 $rom $m ${t}_k0 $seed] }
        }
        gate {
            # (test92's seconds in the comments above, moved by the holds: gt_mv. A log that begins inside a
            # round change starts as early as before the holds' second text and runs 128 frames longer:
            # it ends at its old moment. The turbo R's new game after its game over shows a second story. FIX28: its
            # last dump 4 s later, 106.1 s: on Normal its first game ends 5.5 s later, and 102.1 s fell in that story)
            # (TB139: since TM1, the TIME by game ticks, the turbo R's first game ends sooner: test138's last picture of
            # it came at 68.9 s and its game over at 76.0 s, so the fight's dump asked at 66 s (69.1 s) was made only in
            # the new game, at 93.4 s. It is asked at 62 s (65.1 s), in ED-209's fight, still in play)
            # (TB139: the Z80 machines' first game ends sooner too, with SPD7's cuts: test139's C-BIOS MSX2+ showed its
            # last picture at 96.3 s and its round 0 at 103.5 s, so its dump asked at 96 s (99.1 s) was never made. The
            # Z80 machines' dumps end at 90 s (93.1 s))
            # (FINAL1: with PERF1 SND the C-BIOS MSX2+'s first game showed its last picture at 90.9 s, so its dump asked at
            # 90 s (93.1 s) came only in the new game, at 115.9 s. The Z80 machines' dumps end at 84 s (87.1 s))
            foreach {l m s1 s2} $::GT_MACH {
                set d [expr {$l eq "g" ? [concat [gt_mv 0 {*}[gt_seq 24 60 6] 62] [gt_mv 0 [expr {100 + $::GT_H1}]]] : [gt_mv 0 {*}[gt_seq 24 84 6]]}]
                lappend jobs [list g $rom $m ${l}_m1 m1 $s1 [gt_mv 0 130] $d 0 0 0 [concat hp_on [gt_mv 0 20 130]]]
            }
            # (M1F500b's gate: at the Expert's own seconds d_m1's first dump, 27.1 s, fell in its round's start and was
            # made 4.4 s late, "not that moment": its end, dumps and holds window come GT_DT_D later)
            foreach {l m s1 s2} $::GT_DISK {
                lappend jobs [list g $rom $m ${l}_m1 m1 $s1 [gt_dt [gt_mv 0 130]] [gt_dt [gt_mv 0 {*}[gt_seq 24 84 6]]] 0 0 0 [concat hp_on [gt_dt [gt_mv 0 20 130]]]]
            }
            foreach {l m s1 s2} $::GT_MACH { lappend jobs [list g $rom $m ${l}_m2 m2 $s2 [gt_mv 1 63] [gt_mv 1 {*}[gt_seq 48 62 2]] [gt_mv 0 24.5] 2428 0 [concat hp_on [gt_mv 1 30 63]]] }
            # (map 3's log begins in the round change into map 3: after the bonus round, F6)
            foreach {l m s1 s2} $::GT_MACH { set ::GT_B [gt_b $m]; lappend jobs [list g $rom $m ${l}_m3 m3 $s2 [gt_mv 2 82] [gt_mv 2 {*}[gt_seq 62 76 2]] [format %.1f [expr {[gt_late 40 1] + $::GT_B}]] 2528 0 [concat hp_on [gt_mv 2 41 82]]] }
            foreach {l m s1 s2} [lrange $::GT_MACH 0 7] { set ::GT_B [gt_b $m]; lappend jobs [list g $rom $m ${l}_m5 m5 $s2 [gt_mv 3 92] [gt_mv 3 {*}[gt_seq 60 90 6]] [gt_mv 2 52] 2428 0 [concat hp_on [gt_mv 3 54 92]]] }
            foreach {l m s1 s2} $::GT_MACH { lappend jobs [list p1 $rom $m ${l}_p1 $s1] }
            foreach {l m s1 s2} [lrange $::GT_MACH 0 7] { lappend jobs [list wt $rom $m ${l}_wt] }
        }
        extra {
            foreach {l m s1 s2} $::GT_MACH { lappend jobs [list g $rom $m ${l}_m2s m2s $s2 [gt_mv 1 100] [gt_mv 1 {*}[gt_seq 55 99 1]] 0 0 0 [concat hp_on [gt_mv 1 30 100]]] }
        }
        probes {
            lappend jobs [list g $rom Gradiente_Expert20 e_m2v m2 5 [gt_mv 1 63] {} 0 0 0 [concat vp_on [gt_mv 1 31.0 31.5]]]
            lappend jobs [list g $rom Gradiente_Expert20 e_m2w m2 5 [gt_mv 1 63] {} 0 0 0 [concat st_on [gt_mv 1 30 62]]]
        }
        course {
            # (F8c6) map 3 from its start to the crane's death on the Expert, steered tick by tick by rules
            # (steer.tcl's SR_M3, sr_on): ROM the cheat build (INVULN=1: no life lost on the way); a picture
            # every 6 ticks; its keys in OUT/e_c3_keys.txt, a record the other machines can replay (MODE play)
            lappend jobs [list tr $rom Gradiente_Expert20 e_c3 m3f 5 [format %.1f [gt_late 380 0 1]] rec "" 5 {} \
                [gt_seq 6 4800 6] [list sr_on $::SR_M3 rules]]
        }
        cheat {
            foreach {l m s1 s2} [lrange $::GT_MACH 0 7] { lappend jobs [list ch $rom $m ${l}_ch $s1] }
            foreach {l m s1 s2} [lrange $::GT_MACH 0 7] { lappend jobs [list bs $rom $m ${l}_bs $s2] }
        }
        front {
            foreach {l m s1 s2} $::GT_MACH {
                lappend jobs [list fr $rom $m ${l}_fr $s1 $::FRONT_END [dict get $::FRONT_AT $l] [dict get $::FRONT_STILL $l]]
            }
            foreach {l m s1 s2} $::GT_DISK {
                set at {}; foreach t [dict get $::FRONT_AT e] { lappend at [format %.3f [expr {$t + $::GT_DT_D}]] }
                set st {}; foreach t [dict get $::FRONT_STILL e] { lappend st [format %.3f [expr {$t + $::GT_DT_D}]] }
                lappend jobs [list fr $rom $m ${l}_fr $s1 [expr {$::FRONT_END + $::GT_DT_D}] $at $st]
            }
        }
        rec - play {
            foreach {l m s1 s2} [lrange $::GT_MACH 0 7] {
                set e {}
                foreach t {100 70 85} { lappend e [format %.1f [gt_late $t 0 1]] }
                foreach {map scene end round} [list 1 m1 [gt_mv 0 130] 0  2 m2kr [lindex $e 0] 2  3 m3t [lindex $e 1] 5  5 m5t [lindex $e 2] 7] {
                    if {$list eq "rec"} {
                        lappend jobs [list tr $rom $m ${l}_r$map $scene $s2 $end rec "" $round]
                    } else {
                        lappend jobs [list tr $rom $m ${l}_[lindex $args 0]$map $scene $s2 $end play ${l}_r$map $round]
                    }
                }
            }
        }
        default { error "gate: no job list $list (gate, extra, probes, course, cheat, front, rec, play)" }
    }
    return $jobs
}
