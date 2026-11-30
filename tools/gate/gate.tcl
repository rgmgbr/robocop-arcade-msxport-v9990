# tools/gate/gate.tcl: the port's gate in openMSX (headless, through the MSX-AI MCP's msx_local_cmd).
# Every step of the port passes the same runs and the same checks; tools/gate/README.md tells how.
#
#   source {<checkout>/tools/gate/gate.tcl}   this file, its siblings (tl, probes, tr, cheat, queue),
#                                             tools/openmsx_game.tcl and tools/openmsx_walk.tcl
#   gt_init OUT ROMS [TRACE]                  OUT: the run's folder (logs; dumps in OUT/dumps); ROMS: the
#                                             folder of game_<name>.rom and its .labels files; TRACE:
#                                             where tr.tcl's RAM traces go (big; OUT by default)
#   gq_go NAME [gt_jobs gate <name>]          a job list (queue.tcl); wait for OUT/NAME_res.txt
#
# Every RAM and code address comes from the ROM's labels: gt_labels reads them, L NAME gives one, and a
# label the ROM lacks is an error that names it before any run starts. No address of the ROM is written
# here as a number; what is, belongs to the MSX or to a device (GT_PAGE1, GT_PICO).

set ::GT_DIR [file dirname [file normalize [info script]]]
set ::GT_REPO [file dirname [file dirname $::GT_DIR]]
source [file join $::GT_REPO tools openmsx_game.tcl]
source [file join $::GT_REPO tools openmsx_walk.tcl]

# The user's longer holds (b6j and 625433c, 2026-11-18, reading time: a departure from the arcade): the intro
# story's four pictures hold 45 VBLs each (the arcade's 15) and the riot's text 96 (32), so map 1 starts GT_H1
# later than the scenes' seconds were written for (test92's); a round change's two texts (the clear's and the next
# intro) hold 96 VBLs each (32), so a map after a forced clear starts GT_H2 later again. Every gate machine has a
# 60 Hz VDP. A scene's inputs (keys, forced clears, the cheat chain's F5) move by these exact VBLs, so the game
# meets them at the moments it met them before; its dumps, windows, logs and end by the same shifts rounded to
# 0.1 s (queue.tcl gt_mv, probes.tcl, report.py WINDOWS).
set ::GT_VBL [expr {1368.0 * 262 / 21477270}]   ;# a 60 Hz frame (s)
set ::GT_H1 [expr {(4 * 30 + 64) * $::GT_VBL}]  ;# the story's 4 x 30 VBLs and the riot's 64 more: 3.071 s
set ::GT_H2 [expr {(64 + 64) * $::GT_VBL}]      ;# a round change's two texts, 64 VBLs more each: 2.136 s
set ::GT_H3 [expr {64 * $::GT_VBL}]             ;# a run started at round 2, 5 or 7: that round's intro too: 1.068 s
# The shooting bonus round (F6, msx/far9.asm): round 3 now comes between map 2 and map 3, so a scene's moments after
# its second forced clear (map 2's) come GT_B later again: the round played with no input (0 % hits: the scenes hold
# no key in it), from the restart into it to the restart into the next round, the same VBLs on every machine
# (msx/far9.asm aligns its start on the VBLs: BN_SETUP), measured from restart to restart (build/f6/t5): 3,596.72
# VBLs on the Z80 machines, 3,592.70 on the turbo R's R800 (restart's RAM clear, before the round counts its VBLs,
# is 4 VBLs quicker there). gt_scene sets the run's own; queue.tcl each job's.
set ::GT_B_Z80 [expr {3596.72 * $::GT_VBL}]   ;# (R6: BN_SETUP 50 -> 80, +30 VBLs; R6c: 50 again)
set ::GT_B_R8 [expr {3592.70 * $::GT_VBL}]
proc gt_b {machine} { expr {[string match *FS-A1G* $machine] ? $::GT_B_R8 : $::GT_B_Z80} }
set ::GT_B $::GT_B_Z80
# gt_late T N [R]: a moment written at T s (test92's), after N of its scene's forced clears (R 1: a scene with a
# start round, m2kr, m3t, m5t): when it comes now
proc gt_late {t n {r 0}} { expr {$t + $::GT_H1 + $n * $::GT_H2 + ($n >= 2 ? $::GT_B : 0) + $r * $::GT_H3} }
set ::GT_PAGE1 0x4000              ;# the MSX's page 1: a cartridge's first bank; the BIOS is below it
set ::GT_PICO {0xB800 0xBFFF}      ;# the MSX Pico+ rule: nothing read there while the SCC bank is mapped
set ::GT_Z80 3579545               ;# the Z80's clock every run has (Hz)
set ::GT_BANKS {main far far2 far3 ram2 snd}
# the far banks a build has only when its labels say so (FAR<n>_BANK: room r1 opened FAR4 and FAR5,
# F5a's type bank is FAR6, map 2's scenery pieces FAR7, its boss FAR8); test92 and the builds before r1 have none of them
set ::GT_FAR_OPT {far4 far5 far6 far7 far8}

# The labels the gate reads, by labels file: main is game_<name>.labels (the fixed code, the RAM, the
# constants: every file repeats those), the others game_<name>.<bank>.labels (that bank's code).
# tests/test_gate.py checks that every L, B and W of tools/gate/*.tcl is listed here.
set ::GT_NEED {
    main {
        init SND_AT SND_BANK BANK_8000 FAR_AT FAR_BANK FAR2_BANK FAR3_BANK RAM2_BANK ISR_RAM ERAM MAPRAM IM2_TAB VARS RAM3_AT RAM2_AT
        GNR ed_vc
        set_comp spr_base SDR_PC r_comp PC_POOL PAL_RAM
        cad_set mn_pic tk_left tk_x d_base cam_step
        FL_CLEAR ST_CARRY SL_LEN SL_TABN FO_N EB_LEN EB_N AN_NB CJ_END
        tick tk_go vh_applied anu5 iv_shpal wait_tick picture
        b_on b_hp sfx ex_spawn cam_blk
        vbl_count st_map st_round st_carry front_mode flow cam_x cam_y rx ry cur_r23 d_page cur_b ED_PH sh_8 sh_a
        b_state fo_busy cj_row cmd_left cmd_redo an_phase an_hi joy r_state sp_idx
        en_on en_type en_x en_y en_var en_dead en_air sl_blk fo_blk eb_tab rp_tick
        r_energy lives t_min t_sec t_run ck_arm r_hurt demo mus_q front_mode
        H_BLK SDO_ST VN_WO
        pv_due pv_sh pv_eb pv_slot last_cmd vdp_issue
        col_lo col_hi is9958 tc_slot b_base ENERGY ex_job vf_on
    }
    far2 { x_game_init x_st_open fg_next v_init v58_start v38_start hud_init }
    far4 { x_tx_off }
    far7 { x_rt_stage x_rt_intro }
    far8 { vd_x }
    snd  { mus_cmd }
}

# gt_init OUT ROMS [TRACE]: where the runs write and where the ROMs are
proc gt_init {out roms {trace ""}} {
    set ::GT_OUT $out
    set ::GT_ROMS $roms
    set ::GT_TRACE [expr {$trace eq "" ? $out : $trace}]
    file mkdir [file join $out dumps]
    file mkdir $::GT_TRACE
}
proc gt_path {name} { file join $::GT_OUT $name }

# --- the labels
# gt_labels NAME: the labels of ROMS/game_NAME.rom, each file into ::gt_lab(BANK,LABEL) (the fixed
# code's into tools/openmsx_game.tcl's ::rg_label too, a former ROM's dropped first). An error when a
# file or a label of GT_NEED is missing, when the ROM's header is not this port's (gt_header), or when
# the build's code files beside the labels are not the ROM's banks (gt_bins: labels of another build).
proc gt_labels {name} {
    set ::gt_rom $name
    array unset ::rg_label
    array unset ::gt_lab
    set base [file join $::GT_ROMS game_$name]
    foreach bank $::GT_BANKS { gt_labfile $base $bank }
    foreach bank [gt_far_opt] { gt_labfile $base $bank }
    rg_labels "$base.labels"
    set miss {}
    set opt [gt_far_opt]
    foreach {bank labels} $::GT_NEED {
        # a far bank the build has not (an older build): its labels are not asked for
        if {$bank in $::GT_FAR_OPT && $bank ni $opt} continue
        foreach n $labels { if {![info exists ::gt_lab($bank,$n)]} { lappend miss "$n ($bank)" } }
    }
    if {[llength $miss]} { error "gate: game_$name has no label [join $miss {, }]" }
    gt_header "$base.rom"
    gt_bins $base
}
# gt_labfile BASE BANK: one labels file into ::gt_lab(BANK,LABEL); an error when it is missing
proc gt_labfile {base bank} {
    set path [expr {$bank eq "main" ? "$base.labels" : "$base.$bank.labels"}]
    if {![file exists $path]} { error "gate: no labels file $path" }
    set f [open $path r]
    foreach line [split [read $f] "\n"] {
        if {[regexp {^(\w+):\s+equ\s+\$([0-9a-fA-F]+)} $line -> label hex]} {
            set ::gt_lab($bank,$label) [expr {"0x$hex"}]
        }
    }
    close $f
}
# gt_far_opt: the banks of GT_FAR_OPT this build has (its main labels name FAR<n>_BANK), and ramx, the
# maps 2-7 code overlay (F5a's a4, tools/mkrom.py --ramx), when they name RAMX_SRC
proc gt_far_opt {} {
    set have {}
    foreach bank $::GT_FAR_OPT {
        if {[info exists ::gt_lab(main,[string toupper $bank]_BANK)]} { lappend have $bank }
    }
    if {[info exists ::gt_lab(main,RAMX_SRC)]} { lappend have ramx }
    return $have
}
# gt_bins BASE: the labels are the ROM's: each code file the build made beside them (tools/mkrom.py's
# inputs: BASE.code.bin, .far.bin, ...; .far4.bin on and .ramx.bin only in a build that has them) is the
# ROM's bytes at its bank (the fixed code from the start, the overlay at RAMX_SRC in RAM2's bank)
proc gt_bins {base} {
    set f [open $base.rom rb]
    set rom [read $f]
    close $f
    set bins [list code 0 0 far [L FAR_BANK] 0 far2 [L FAR2_BANK] 0 far3 [L FAR3_BANK] 0]
    foreach bank [gt_far_opt] {
        if {$bank eq "ramx"} {
            lappend bins ramx [L RAM2_BANK] [expr {$::gt_lab(main,RAMX_SRC) - 0x8000}]
        } else {
            lappend bins $bank $::gt_lab(main,[string toupper $bank]_BANK) 0
        }
    }
    lappend bins ram2 [L RAM2_BANK] 0 snd [L SND_BANK] 0
    foreach {name bank ofs} $bins {
        set path $base.$name.bin
        if {![file exists $path]} { error "gate: no $path: the labels cannot be tied to the ROM" }
        set f [open $path rb]
        set b [read $f]
        close $f
        set at [expr {$bank * 8192 + $ofs}]
        if {$b eq "" || [string range $rom $at [expr {$at + [string length $b] - 1}]] ne $b} {
            error "gate: [file tail $path] is not the ROM's bank $bank: the labels beside [file tail $base.rom] are another build's"
        }
    }
}
# gt_sha PATH: a file's SHA-256 (the system's shasum; every result line names its ROM by it)
proc gt_sha {path} {
    if {[catch {exec /usr/bin/shasum -a 256 $path} out] && [catch {exec sha256sum $path} out]} {
        error "gate: no SHA-256 of $path: $out"
    }
    return [lindex $out 0]
}
# L NAME [BANK]: a label's value; B, W: the RAM byte and word at a label. A missing label is an error
# (and a fault of the run, gt_fault: inside a breakpoint openMSX would drop the error silently).
proc L {n {bank main}} {
    if {![info exists ::gt_lab($bank,$n)]} {
        gt_fault "no label $n ($bank)"
        error "gate: game_$::gt_rom has no label $n ($bank)"
    }
    return $::gt_lab($bank,$n)
}
proc B {n} { debug read memory [L $n] }
proc W {n} { rd16 [L $n] }
proc rd {a} { debug read memory $a }
proc rd16 {a} { expr {[rd $a] | ([rd [expr {$a + 1}]] << 8)} }

# gt_header ROM: the ROM's header (msx/game.asm: "AB", the start address, the mapper's tag ROM_KON5).
# The start address must be the labels' init. ::gt_code becomes the breakpoints' condition "our fixed
# code is mapped in page 1": the tag's first letter read where the header puts it.
proc gt_header {rom} {
    if {![file exists $rom]} { error "gate: no ROM $rom" }
    set f [open $rom rb]
    set head [read $f 64]
    close $f
    binary scan $head a2su id start
    set at [string first ROM_KON5 $head]
    if {$id ne "AB" || $at < 0} { error "gate: $rom has no cartridge header with the tag ROM_KON5" }
    if {$start != [L init]} {
        error "gate: $rom starts at [format %04Xh $start], its labels say init [format %04Xh [L init]]: not this ROM's labels"
    }
    set ::gt_code "\[debug read memory [expr {$::GT_PAGE1 + $at}]\] == [scan R %c]"
}

# --- a run's files and faults
# gt_open NAME: OUT/NAME opened for writing, closed by gt_close (every file once: the Mac's file table)
proc gt_open {name} {
    set f [open [gt_path $name] w]
    lappend ::gt_files $f
    return $f
}
proc gt_close {} {
    if {[info exists ::gt_files]} { foreach f $::gt_files { catch {close $f} } }
    set ::gt_files {}
}
proc gt_write {name lines} {
    set f [open [gt_path $name] w]
    foreach l $lines { puts $f $l }
    close $f
}
# gt_fault TEXT: something of this run's harness did not work; its result line carries it (ERROR ...)
proc gt_fault {text} {
    if {![info exists ::gt_faults]} { set ::gt_faults {} }
    if {[lsearch -exact $::gt_faults $text] < 0} { lappend ::gt_faults $text }
}
# gt_must N WHAT: a run that measured nothing is a fault, not a clean result (a breakpoint at a wrong
# address, a condition that fails: openMSX says nothing)
proc gt_must {n what} { if {!$n} { gt_fault "no $what" } }
# gt_clean: no breakpoint, watchpoint, probe or timer of an earlier run left (openMSX's own boot and
# machine_switch events stay), every file closed
proc gt_clean {} {
    foreach line [split [debug list_bp] "\n"] { if {[regexp {^(bp#\d+)} $line -> id]} { debug remove_bp $id } }
    foreach line [split [debug list_watchpoints] "\n"] { if {[regexp {^(wp#\d+)} $line -> id]} { debug remove_watchpoint $id } }
    foreach line [split [debug probe list_bp] "\n"] { if {[regexp {^(pp#\d+)} $line -> id]} { catch {debug probe remove_bp $id} } }
    foreach line [split [after info] "\n"] { if {[regexp {^(after#\d+): (time|realtime)} $line -> id]} { after cancel $id } }
    catch {tl_end}
    gt_close
    array unset ::gt_bps
}

# --- the scenes: each one's keys (rg_keys' timeline: a second, the keys held from then) and the
# seconds at which the stage is cleared by force (flow = FL_CLEAR: the next map without its walk)
proc gt_alt {t0 t1 step a b} {
    set k {}
    for {set t $t0} {$t < $t1} {set t [expr {$t + $step}]} { lappend k $t $a [expr {$t + $step / 2.0}] $b }
    return $k
}
# gt_cyc T0 T1 CYCLE: the keys of CYCLE ({SECONDS KEYS ...}) over and over from T0 to T1
proc gt_cyc {t0 t1 cyc} {
    set k {}
    for {set t $t0} {$t < $t1} {} {
        foreach {d keys} $cyc { lappend k $t $keys; set t [expr {$t + $d}] }
    }
    return $k
}
proc gt_keys {scene} {
    set k {6.0 A 6.3 -}
    switch -- $scene {
        m1   { foreach {t keys} $::fxkeys { lappend k [expr {$t + 4.0}] $keys } }
        m2   { lappend k 30.0 R 50.0 L 56.0 R }
        m2s  { lappend k 26.0 R 50.0 L 56.0 R }
        m3   { set k [concat $k [gt_alt 46.0 62 0.5 RUA R] {62.0 L}] }
        m5   { set k [concat $k [gt_alt 54.0 200 0.5 RUA R]] }
        m2b  { set k [concat $k {26.0 R} [gt_alt 28.0 44 0.4 RA R] [gt_alt 44.0 50 0.4 LA L] [gt_alt 50.0 200 0.4 RA RJ]] }
        m2k - m2kr { set k [concat $k {26.0 R} [gt_alt 28.0 50 0.4 RA R] [gt_alt 50.0 56 0.4 LA L] [gt_alt 56.0 200 0.4 RA R]] }
        m2g  { set k [concat $k {26.0 R} [gt_alt 28.0 50 0.4 RA R] [gt_alt 50.0 56 0.4 LA L] [gt_alt 56.0 200 0.4 RUA U]] }
        m3b  { set k [concat $k [gt_alt 44.0 60 0.6 RU RA] [gt_alt 60.0 200 0.6 LA L]] }
        m3s  { lappend k 44.0 R }
        m3t  { set k [concat $k [gt_alt 26.0 42 0.5 RUA R] {42.0 L}] }
        m3w  { set k [concat $k [gt_alt 26.0 42 0.5 RUA R] [gt_alt 42.0 60 0.5 LUA LU] [gt_alt 60.0 78 0.5 RUA RU] \
                   [gt_alt 78.0 96 0.5 LUA LU] [gt_alt 96.0 200 0.5 RUA RU]] }
        m5b  { set k [concat $k [gt_alt 53.0 200 0.4 RA RU]] }
        m5c  { set k [concat $k [gt_alt 53.0 200 0.6 DA R]] }
        m5t  { set k [concat $k [gt_alt 24.0 200 0.5 RUA R]] }
        m5j  { set k [concat $k [gt_cyc 24.0 200 {0.3 R 0.1 RA 0.2 RJ 0.1 R 0.15 DA 0.1 RA}]] }
        m4t  { set k [concat $k [gt_alt 26.0 200 0.5 RUA R]] }
        m3f  { }
        m4f  { }
        default { error "gate: no scene $scene" }
    }
    # every key after the start press moves with the holds before it (gt_late)
    set out {}
    set r [expr {$scene in {m2kr m3t m3w m5t m5j m4t m3f m4f}}]
    foreach {t keys} $k {
        if {$t > 6.3} {
            set n 0
            foreach c [gt_clears0 $scene] { if {$c < $t} { incr n } }
            set t [gt_late $t $n $r]
        }
        lappend out $t $keys
    }
    return $out
}
# m1: map 1's shooting walk (tools/openmsx_walk.tcl). m2: map 2's drop (a walk right, left off the
# ledge, right again). m2s: map 2 to its end without a shot (the enemies live long). m3: map 3's
# stairs, aiming up and shooting. m5: map 5, the same. m5c (F10a): map 5 ducking to shoot, then walking: its crates
# break (since F10a they stop him). m2b, m2k, m2g, m3b, m3s, m5b: other walks of
# maps 2, 3 and 5 (shooting; up-right; standing). m2kr, m3t, m3w, m5t: with a start round (2, 5, 7), the
# map from the game's start, no forced clear. (F10a2) m5j: map 5 from round 7 on walk1's keys (MAME's walk, a
# cycle of R, RA, RJ, R, DA, RA in its ticks' proportions at 20 ticks a second): he jumps onto crate 7 as the arcade's
# player did (walk1 ticks 238-258) and on to the boss arena. (F8a3, lab scenes) m4t: map 4 from round 4, walking right and
# shooting (map 4's same-logic record); m3f: map 3 from round 5 with no keys after the start: its course is steered
# tick by tick by a lab controller (tools/gate/steer.tcl sr_on), real inputs from the joystick port; (F8c6) the list
# course: m3f steered by steer.tcl's SR_M3 from the map's start to the crane's death.
# (F8b4) m4f: map 4 from round 4 the same way (the rifle sniper's drop).
proc gt_clears {scene} {
    set out {}
    set n 0
    foreach c [gt_clears0 $scene] { lappend out [gt_late $c $n]; incr n }
    return $out
}
# gt_clears0 SCENE: the forced clears' seconds as written (test92's, before the holds)
proc gt_clears0 {scene} {
    switch -- $scene {
        m1 - m2kr - m3t - m3w - m5t - m5j - m4t - m3f - m4f { return {} }
        m2 - m2s - m2b - m2k - m2g { return {24} }
        m3 - m3b - m3s { return {24 36} }
        m5 - m5b - m5c { return {24 36 48} }
        default { error "gate: no scene $scene" }
    }
}
proc gt_clear {} { debug write memory [L flow] [L FL_CLEAR] }
# gt_skip4: (F7a) map 4, round 4, now comes after the bonus round; the time-scripted scenes and the boss scene pass over
# it as the builds before map 4 did, so that maps 3 and 5 come at their reference's moments: when fg_next (FAR2) leaves
# the bonus round (st_round 3), the round is set to 4 first and fg_next takes round 5 (map 3). A breakpoint costs no
# emulated time: the run is the build's own up to there, and map 3 restarts on the reference's VBL. The cheat chain
# plays map 4 (cheat.tcl). (F9) Round 6, the second bonus round, after map 3 (round 5), is passed over the same way:
# when fg_next leaves round 5, the round is set to 6 first and fg_next takes round 7 (map 5), as before F9; the cheat
# chain plays round 6.
proc gt_skip4 {} {
    set ::gt_skip4_bp [debug set_bp [L fg_next far2] "\[debug read memory [L sh_a]\] == [L FAR2_BANK] && (\[debug read memory [L st_round]\] == 3 || \[debug read memory [L st_round]\] == 5)" gt_skip4_hit]
}
proc gt_skip4_hit {} { debug write memory [L st_round] [expr {[debug read memory [L st_round]] + 1}] }
# gt_round_at ROUND: the game starts at ROUND: x_game_init (FAR2) takes the lives and the round a
# next round's restart carries, st_carry's last two bytes
# (its breakpoint must fire: gt_end makes it a fault when it did not, a run on map 1 instead)
proc gt_round_at {round} {
    set ::gt_round $round
    set ::gt_round_done 0
    set ::gt_round_bp [debug set_bp [L x_game_init far2] "\[debug read memory [L sh_a]\] == [L FAR2_BANK]" gt_round_set]
}
proc gt_round_set {} {
    debug remove_bp $::gt_round_bp
    debug write memory [expr {[L st_carry] + [L ST_CARRY] - 2}] 3
    debug write memory [expr {[L st_carry] + [L ST_CARRY] - 1}] $::gt_round
    set ::gt_round_done 1
}

# --- what every run measures
# gt_state: where the game is and what it shows (the 0.5 s log's line)
proc gt_state {} {
    return "[format %.2f [machine_info time]] round [B st_round] map [B st_map] cam [W cam_x] camy [W cam_y] rx [W rx] y [W ry] r23 [B cur_r23] page [B d_page] r18 [B cur_b] vbl [B vbl_count]"
}
proc gt_slog {} {
    if {![info exists ::gt_sl]} { return }
    puts $::gt_sl [gt_state]
    after time 0.5 gt_slog
}
# gt_tf_on: VRAM accesses too fast for the VDP counted (::rg_tf). openMSX sees one only with its
# setting too_fast_vram_access at "real": set here (rg_too_fast's own set is local to its proc).
proc gt_tf_on {} {
    rg_too_fast
    set ::too_fast_vram_access real
    if {$::too_fast_vram_access ne "real"} { gt_fault "too_fast_vram_access is $::too_fast_vram_access" }
}
# gt_checks_on: too fast, the VDP audit (::rg_va: port 99h pairs, status reads and palette writes the
# interrupt could split) and the MSX Pico+ watch (::gt_pico: reads of GT_PICO while the sound bank is
# mapped at SND_AT). probes.tcl's wt_go shows the three fire.
proc gt_checks_on {} {
    set ::gt_checks tf,audit,pico
    gt_tf_on
    rg_vdp_audit
    set ::gt_pico 0
    set ::gt_pico_pc {}
    debug set_watchpoint read_mem $::GT_PICO "[gt_bank_is SND_AT SND_BANK]" gt_pico_hit
}
# gt_bank_is AT BANK: the condition "the ROM's bank BANK is mapped at AT" (labels), from the mapper's
# debuggable; a fault when openMSX has none of that name (the condition would fail silently)
proc gt_bank_is {at bank} {
    set dbg [gt_romdbg]
    if {$dbg eq ""} { gt_fault "no debuggable 'game_$::gt_rom.rom romblocks'" }
    return "\[debug read {$dbg} [L $at]\] == [L $bank]"
}
# gt_romdbg: the name of the cartridge's mapper debuggable, "" when there is none: openMSX 21 names it
# by the ROM's file name ("game_a1.rom romblocks"), openMSX 22 by its whole path ("/.../game_a1.rom
# romblocks"); "romblocks16" (22's 16 KiB view) is never taken
proc gt_romdbg {} {
    set want "game_$::gt_rom.rom romblocks"
    foreach d [debug list] {
        if {$d eq $want || [string match "*/$want" $d]} { return $d }
    }
    return ""
}
proc gt_pico_hit {} {
    incr ::gt_pico
    if {[llength $::gt_pico_pc] < 8} { lappend ::gt_pico_pc [format %04x [reg pc]] }
}
# gt_ticks_on T0: from T0 s a line a logic tick into TAG_ticks.txt (at tk_go: the time, the VBL count,
# ED-209's phase, the camera's x, the map, flow: the gates check which map and moment they judge) and a
# line a picture shown into TAG_pics.txt (at vh_applied: the time, the VBL count); tools/ticklen.py's
# formats (its first four columns)
proc gt_ticks_on {t0} {
    set ::gt_tkf [gt_open ${::gt_tag}_ticks.txt]
    set ::gt_pcf [gt_open ${::gt_tag}_pics.txt]
    set ::gt_nt 0
    set ::gt_np 0
    set c "$::gt_code && \[machine_info time\] >= $t0"
    debug set_bp [L tk_go] $c gt_tick_hit
    debug set_bp [L vh_applied] $c gt_pic_hit
}
proc gt_tick_hit {} {
    incr ::gt_nt
    puts $::gt_tkf "[format %.5f [machine_info time]] [B vbl_count] [B ED_PH] [W cam_x] [B st_map] [B flow]"
}
proc gt_pic_hit {} {
    incr ::gt_np
    puts $::gt_pcf "[format %.5f [machine_info time]] [B vbl_count]"
}
# gt_mus_on: the tunes asked: each entry of mus_cmd (the sound bank) into TAG_mus.txt: the time, A (1-9
# a tune, 254 the fade, 255 stop), the map and the round
proc gt_mus_on {} {
    set ::gt_mus {}
    debug set_bp [L mus_cmd snd] [gt_bank_is SND_AT SND_BANK] gt_mus_hit
}
proc gt_mus_hit {} {
    lappend ::gt_mus "[format %.3f [machine_info time]] A [expr {[reg af] >> 8}] map [B st_map] round [B st_round]"
}
# gt_dump_shown T NAME: at T s, the next time the VBL has set a tick's display (vh_applied: VRAM, the
# registers and the RAM agree there), tools/openmsx_game.tcl's rg_dump into OUT/dumps/NAME.* (what
# tools/checkframe.py reads). ::gt_dumped lists the dumps made, with the time, the map each one shows,
# the round and flow (frames.py: a dump of another map, of a moment out of play or late is not judged
# as the one asked).
proc gt_dump_shown {t name} {
    lappend ::gt_asked $name
    after time $t [list gt_arm $name]
}
proc gt_arm {name} {
    set ::gt_bps($name) [debug set_bp [L vh_applied] $::gt_code [list gt_shown $name]]
}
proc gt_shown {name} {
    debug remove_bp $::gt_bps($name)
    unset ::gt_bps($name)
    rg_dump [file join $::GT_OUT dumps $name]
    gt_cmd_end [file join $::GT_OUT dumps $name]
    lappend ::gt_dumped "$name [format %.3f [machine_info time]] map [B st_map] round [B st_round] flow [B flow]"
}
# (F7j4) An HMMM running at vh_applied is one the VBL's handler stopped and issued again (R#18/R#23 never change while
# a command runs: msx/vdp.asm cmd_stop). It ends in the blanking, long before the beam reaches the play field, so the
# picture shown holds its result: the dump's VRAM gets it (the copy from R#32-R#45 as they read now: the rows still
# to do, or all of them again; a copy is the same either way). F7j4 traced the Expert's picture 514 (seed 31): the
# PV job's copy onto the page shown, caught half done at the VBL, its bullet's 7 lines not yet written.
proc gt_cmd_end {prefix} {
    if {!([debug read "VDP status regs" 2] & 1)} return
    set r {}
    for {set k 32} {$k <= 46} {incr k} { lappend r [debug read "VDP regs" $k] }
    gt_cmd_apply $prefix $r
}
proc gt_cmd_apply {prefix r} {
    lassign $r sxl sxh syl syh dxl dxh dyl dyh nxl nxh nyl nyh clr arg cmd
    if {($cmd & 0xF0) != 0xD0 || ($arg & 0x0C)} return
    set sx [expr {$sxl | ($sxh & 1) << 8}]; set sy [expr {$syl | ($syh & 3) << 8}]
    set dx [expr {$dxl | ($dxh & 1) << 8}]; set dy [expr {$dyl | ($dyh & 3) << 8}]
    set nx [expr {$nxl | ($nxh & 1) << 8}]; set ny [expr {$nyl | ($nyh & 3) << 8}]
    if {$nx == 0} { set nx 512 }
    if {$ny == 0} { set ny 1024 }
    set n $nx
    if {$n > 256 - $sx} { set n [expr {256 - $sx}] }
    if {$n > 256 - $dx} { set n [expr {256 - $dx}] }
    set n [expr {$n / 2}]
    if {$n <= 0} return
    set f [open $prefix.vram rb]; set v [read $f]; close $f
    for {set j 0} {$j < $ny} {incr j} {
        set s [expr {(($sy + $j) & 1023) * 128 + $sx / 2}]
        set d [expr {(($dy + $j) & 1023) * 128 + $dx / 2}]
        set v [string replace $v $d [expr {$d + $n - 1}] [string range $v $s [expr {$s + $n - 1}]]]
    }
    set f [open $prefix.vram wb]; puts -nonewline $f $v; close $f
}
proc gt_dump_name {tag t} {
    if {$t == int($t)} { return "${tag}_[format %03d [expr {int($t)}]]" }
    return "${tag}_[format %05.1f $t]"
}

# --- a run
# gt_begin ROM MACHINE TAG SCRIPT: a freshly powered MACHINE with ROMS/game_ROM.rom; SCRIPT sets the
# run up right after the switch (its timers are the new machine's). ::gt_done 1 at the run's end
# (gt_end), ::gt_res its result line.
proc gt_begin {rom machine tag script} {
    gt_clean
    set ::gt_faults {}
    gt_labels $rom
    set ::gt_tag $tag
    set ::gt_done 0
    set ::gt_res ""
    set ::gt_asked {}
    set ::gt_dumped {}
    set ::gt_mus {}
    set ::gt_nt 0
    set ::gt_np 0
    set ::gt_checks none
    set ::gt_round 0
    set ::gt_round_done 0
    set ::rg_tf 0
    set ::gt_pico 0
    set ::gt_pico_pc {}
    array unset ::rg_va
    unset -nocomplain ::rg_error ::gt_sl
    set ::z80_freq $::GT_Z80
    rg_fresh $machine [file join $::GT_ROMS game_$rom.rom] $script
}
# gt_end [NOTE]: the run's end: the logs written and closed, the machine paused, the result line:
# "TAG ok|ERROR {<faults>} checks=<those the run made: tf,audit,pico; tf; none> tf=<too fast>
# pico=<reads> {PCs} audit_non_bios={<kind,PC=count>...} dumps=<made>/<asked> ticks=<n> pics=<n> NOTE".
# The audit's findings below page 1 are the BIOS's own at power-on and are left out.
proc gt_end {{note ""}} {
    if {[info exists ::tl_f]} { tl_end }
    unset -nocomplain ::gt_sl
    gt_write ${::gt_tag}_mus.txt $::gt_mus
    gt_write ${::gt_tag}_dumps.txt $::gt_dumped
    gt_close
    set audit {}
    foreach k [lsort [array names ::rg_va]] {
        if {![regexp {,([0-9a-f]+)} $k -> pc] || [expr 0x$pc] >= $::GT_PAGE1} { lappend audit "$k=$::rg_va($k)" }
    }
    if {[llength $::gt_dumped] != [llength $::gt_asked]} { gt_fault "dumps [llength $::gt_dumped] of [llength $::gt_asked]" }
    if {$::gt_round && !$::gt_round_done} { gt_fault "the start round $::gt_round never applied (x_game_init's breakpoint did not fire)" }
    set st [expr {[llength $::gt_faults] ? "ERROR {[join $::gt_faults {; }]}" : "ok"}]
    set ::gt_res "$::gt_tag $st checks=$::gt_checks tf=$::rg_tf pico=$::gt_pico {$::gt_pico_pc} audit_non_bios={$audit} dumps=[llength $::gt_dumped]/[llength $::gt_asked] ticks=$::gt_nt pics=$::gt_np"
    if {$note ne ""} { append ::gt_res " $note" }
    set ::pause on
    set ::gt_done 1
}

# gt_scene ROM MACHINE TAG SCENE SEED END DUMPS [TLAT TLN [ROUND [EXTRA]]]: a scene on a fresh
# MACHINE with random power-on RAM (SEED), to END s: its keys and forced clears, the checks, the ticks
# and pictures from 8 s, the tunes asked, a state line every 0.5 s from 20 s (TAG_log.txt), dumps at
# the seconds DUMPS (OUT/dumps/TAG_<s>), the raster timing log (tl.tcl) from TLAT s for TLN frames
# (TLN 0: none) into TAG_tl.txt, from ROUND when not 0; EXTRA: a probe's set-up script (probes.tcl).
proc gt_scene {rom machine tag scene seed end dumps {tlat 0} {tln 0} {round 0} {extra ""}} {
    set ::GT_B [gt_b $machine]
    gt_begin $rom $machine $tag [list gt_scene_run $scene $seed $end $dumps $tlat $tln $round $extra]
}
proc gt_scene_run {scene seed end dumps tlat tln round extra} {
    rg_ram_random $seed
    gt_checks_on
    rg_keys [gt_keys $scene]
    if {$round} { gt_round_at $round }
    foreach t [gt_clears $scene] { after time $t gt_clear }
    if {[llength [gt_clears0 $scene]] >= 2} { gt_skip4 }
    set ::gt_sl [gt_open ${::gt_tag}_log.txt]
    after time 20 gt_slog
    if {$tln > 0} {
        tl_tx_on
        after time $tlat [list tl_go $tln [gt_path ${::gt_tag}_tl.txt]]
    }
    foreach t $dumps { gt_dump_shown $t [gt_dump_name $::gt_tag $t] }
    gt_mus_on
    gt_ticks_on 8
    uplevel #0 $extra
    after time $end {
        gt_must $::gt_nt "logic tick (tk_go)"
        gt_must $::gt_np "picture shown (vh_applied)"
        gt_must [llength $::gt_mus] "tune asked (mus_cmd)"
        gt_end
    }
}

foreach f {tl probes tr cheat boss queue steer v9k} { source [file join $::GT_DIR $f.tcl] }
