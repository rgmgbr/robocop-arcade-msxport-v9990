# tools/gate/tr.tcl: the same-logic check's runs: the same inputs a logic tick on two builds, and the
# RAM at each tick's start for trram.py to compare. Sourced by gate.tcl.
#
# tr_go ROM MACHINE TAG SCENE SEED END MODE [REC [ROUND [TDUMPS [KDUMPS [EXTRA]]]]]: a fresh MACHINE with
# random power-on RAM (SEED), to END s, from ROUND when not 0; EXTRA, a Tcl script run at the start as
# gt_scene's (a probe over the replay: cf2d's holds on an identical course, {hp_on 20 130}).
#   MODE rec:  the SCENE's keys and forced clears (gt_keys, gt_clears). OUT/TAG_keys.txt gets a line
#              a tick, "<tick> <keys>": the keys that tick's read_input took (the tick's first write
#              to joy: a key changing between the tick's start and its port reads is logged as read),
#              and "<tick> CLEAR" where a forced clear was made (at a tick's start, so that a replay
#              makes it at the same point of the same tick).
#   MODE play: the scene's keys until the game's first tick; from then on the keys and clears of the
#              run REC (its OUT/REC_keys.txt), tick by tick, whatever the time: two builds get the
#              same inputs at the same ticks. The replay ends once it has traced the record's last
#              tick (trram.py compares the whole record), or at 2 END s ("tr=N of=M" in the result
#              line: a build that parted from the record plays another game, which may end sooner;
#              trram.py says PARTED, or FAIL when nothing parted and the replay is short).
# At each tk_go (a logic tick's start):
#   OUT/TAG_st.txt   "<tick> <time> <map> <cam x> <cam y> <rx> <ry> <r_state> <sp_idx> | the sprite
#                    slots | the FO_N field slots (on/type/x/y/dead/air/variant each) | the EB_N
#                    bullets' types", for people;
#   TRACE/TAG.ram    the RAM blocks of OUT/TAG_ram.txt, one after the other (binary).
# The blocks, by the labels: VARS to RAM3_AT (the variables), ERAM to RAM2_AT (engine 2's tables,
# ED-209), GNR to ed_vc, that byte too (the grenades, the bike, the sound) and MAPRAM to IM2_TAB (the
# map's RAM: map 1's cells with its crates, the lifts). TDUMPS: dumps at seconds; KDUMPS: dumps at logic ticks
# (OUT/dumps/TAG_t<tick>), both where the VBL shows a picture (gt_dump_shown).
proc tr_go {rom machine tag scene seed end mode {rec ""} {round 0} {tdumps {}} {kdumps {}} {extra ""}} {
    set ::tr_mode $mode
    set ::tr_n 0
    set ::tr_due 0
    set ::tr_rec {}
    array unset ::tr_clr
    if {$mode eq "play"} {
        set f [open [gt_path ${rec}_keys.txt] r]
        foreach line [split [read $f] "\n"] {
            if {[llength $line] != 2} { continue }
            lassign $line n keys
            if {$keys eq "CLEAR"} { set ::tr_clr($n) 1 } else { lappend ::tr_rec $keys }
        }
        close $f
    } elseif {$mode ne "rec"} {
        error "gate: tr mode $mode (rec or play)"
    }
    gt_begin $rom $machine $tag [list tr_run $scene $seed $end $round $tdumps $kdumps $extra]
}
proc tr_run {scene seed end round tdumps kdumps {extra ""}} {
    rg_ram_random $seed
    foreach {t keys} [gt_keys $scene] { after time $t [list tr_key $keys] }
    if {$::tr_mode eq "rec"} {
        foreach t [gt_clears $scene] { after time $t {set ::tr_due 1} }
        set ::tr_kf [gt_open ${::gt_tag}_keys.txt]
        set ::tr_wait 0
        debug set_watchpoint write_mem [L joy] {} tr_joy
    }
    if {$round} { gt_round_at $round }
    foreach t $tdumps { gt_dump_shown $t [gt_dump_name $::gt_tag $t] }
    set ::tr_kd $kdumps
    set ::tr_st [gt_open ${::gt_tag}_st.txt]
    set ::tr_blocks {}
    foreach {from to last} {VARS RAM3_AT 0  ERAM RAM2_AT 0  GNR ed_vc 1  MAPRAM IM2_TAB 0} {
        lappend ::tr_blocks [list $from [L $from] [expr {[L $to] - [L $from] + $last}]]
    }
    if {![catch {L XS_BB} b] && [L XS_N1] > [L XS_NA]} {   ;# (K3r) the V9990 edition's second run of map 1's crowd slots
        lappend ::tr_blocks [list P0 $b [expr {([L XS_N1] - [L XS_NA]) * [L SL_LEN]}]]   ;# (page 0's RAM, msx/ram.inc)
    }
    gt_write ${::gt_tag}_ram.txt [concat [list "# $::gt_tag: the RAM a logic tick in $::gt_tag.ram: block, first address, bytes"] $::tr_blocks]
    set ::tr_rf [open [file join $::GT_TRACE $::gt_tag.ram] wb]
    fconfigure $::tr_rf -translation binary
    lappend ::gt_files $::tr_rf
    debug set_bp [L tk_go] $::gt_code tr_tick
    uplevel #0 $extra
    if {$::tr_mode eq "play"} {
        after time [expr {2 * $end}] {gt_end "tr=$::tr_n of=[llength $::tr_rec]"}
    } else {
        after time $end {gt_must $::tr_n "logic tick (tk_go)"; gt_end "tr=$::tr_n"}
    }
}
# the scene's timeline: in a replay only until the first tick
proc tr_key {keys} {
    if {$::tr_mode eq "play" && $::tr_n > 0} { return }
    rg_press $keys
}
# joy's bits as rg_press's letters (msx/ram.inc: bit 0 up, 1 down, 2 left, 3 right, 4 attack, 5 jump)
proc tr_joykeys {j} {
    set k ""
    foreach {bit c} {1 U 2 D 4 L 8 R 16 A 32 J} { if {$j & $bit} { append k $c } }
    return [expr {$k eq "" ? "-" : $k}]
}
# a slot's logic block (en_on's layout): on/type/x/y/dead/air/variant
proc tr_slot {a} {
    set s {}
    foreach {f word} {en_on 0 en_type 0 en_x 1 en_y 1 en_dead 0 en_air 0 en_var 0} {
        set at [expr {$a + [L $f] - [L en_on]}]
        lappend s [expr {$word ? [rd16 $at] : [rd $at]}]
    }
    return [join $s /]
}
# the record's keys: the first write to joy after a tick's start is its read_input's
proc tr_joy {} {
    if {!$::tr_wait} { return }
    set ::tr_wait 0
    puts $::tr_kf "$::tr_n [tr_joykeys $::wp_last_value]"
}
proc tr_tick {} {
    if {$::gt_done} { return }
    if {$::tr_mode eq "play" && $::tr_n >= [llength $::tr_rec]} {
        gt_must $::tr_n "logic tick (tk_go)"
        gt_end "tr=$::tr_n"
        return
    }
    incr ::tr_n
    set n $::tr_n
    if {$::tr_mode eq "rec"} {
        set ::tr_wait 1
        if {$::tr_due} { set ::tr_due 0; gt_clear; puts $::tr_kf "$n CLEAR" }
    } else {
        set keys [lindex $::tr_rec [expr {$n - 1}]]
        rg_press [expr {$keys eq "" ? "-" : $keys}]
        if {[info exists ::tr_clr($n)]} { gt_clear }
    }
    set s "$n [format %.5f [machine_info time]] [B st_map] [W cam_x] [W cam_y] [W rx] [W ry] [B r_state] [B sp_idx] |"
    for {set i 0} {$i < [L SL_TABN] - [L FO_N]} {incr i} { append s " [tr_slot [expr {[L sl_blk] + $i * [L SL_LEN]}]]" }
    append s " |"
    for {set i 0} {$i < [L FO_N]} {incr i} { append s " [tr_slot [expr {[L fo_blk] + $i * [L SL_LEN]}]]" }
    append s " |"
    for {set i 0} {$i < [L EB_N]} {incr i} { append s " [rd [expr {[L eb_tab] + $i * [L EB_LEN]}]]" }
    puts $::tr_st $s
    foreach b $::tr_blocks { puts -nonewline $::tr_rf [debug read_block memory [lindex $b 1] [lindex $b 2]] }
    if {[lsearch -exact $::tr_kd $n] >= 0} {
        lappend ::gt_asked ${::gt_tag}_t$n
        gt_arm ${::gt_tag}_t$n
    }
    if {$::tr_mode eq "play" && $n >= [llength $::tr_rec] && ![llength $::tr_kd]} { gt_end "tr=$n" }
}
