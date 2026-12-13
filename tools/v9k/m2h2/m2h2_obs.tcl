# tools/v9k/m2h2/m2h2_obs.tcl (m2h2, 2026-12-13): m2h2's observers and course kinds for m2c's courses. In a session,
# after tools/v9k/m2c/m2c_pilot.tcl and tools/v9k/m2h/m2h_cov.tcl:  source this file;  cr2_seq [list [list KIND PRE OUT/]
# ...] DONE. Each machine's logs go into the course's folder (::m2c_out), beside m2c's:
#   m2h2_h2w.txt  the writes into H2_BLK (C079h-C0A1h, msx/ram.inc), on any map and at any time:
#                 "W t n pc PC bank B slot2 S st_map M flow F addr A val V" for the first write of each (PC, bank, zero or
#                 not), then at the machine's end "C pc PC bank B zero Z nonzero N first T0 last T1"
#   m2h2_st.txt   "S t n ADDR PC OLD NEW" a change of a PS_X byte (C8D1h-C8DFh), h_rec2 (C8E0h), tk_new (C8E1h) or h_rec;
#                 "SNAP n why t ... " the state at a death, a new life, the game over, a new play after it, the end:
#                 lives, energy, flow, st_map, st_round, front_mode, h_on, h_rec, h_rec2, tk_new, PS_X's 15 bytes, the
#                 live crowd characters (type.var), and m2h's 22 sites' counts (tools/v9k/m2h/m2h_cov.tcl)
# The kinds (besides m2c's own):
#   m2clearK, m2clearsK  m2c's m2clear (FS-A1GT, seed 41) and m2clears (FS-A1ST, seed 43) with m2k's colour dumps
#                        (tools/v9k/m2k/m2k_hooks.tcl, every 25 ticks, the stretch dumps) into OUT/dCLR/, OUT/dCLS/
#   m2quiets             m2c's m2quiet on the FS-A1ST (seed 43)
#   m2lifeclr            m2clear with two deaths: the first while a hostage pair runs (h_rec or h_rec2 FFh, or tk_new
#                        1), the second while one of the van's passengers is out (a PS_X byte not 0); each time the
#                        energy 1 and not kept until the new life (as m2c's m2life); it ends 12 s after FL_CLEAR, which
#                        must come (vue_x waits for the passengers' marks, x_h_step for tk_new)
#   m2over2              m2c's m2over (lives 1, the energy 1 at tick 300: a game over on map 2), then the front and a
#                        new game: at FL_OVER the score is set to 0 (under the tenth's: the attract at once, no name
#                        entry); from FL_OVER + 12 s fire is pressed every 2 s until a play's tick runs with a new game's
#                        lives; that game runs 40 s; the sites' counts at its first tick and at the end must be equal
set ::M2H2_DIR [file dirname [file normalize [info script]]]
set ::m2h2_kind ""
proc m2h2_lab {n d} { expr {[info exists ::rg_label($n)] ? $::rg_label($n) : $d} }
proc m2h2_put {file line} { set f [open ${::m2c_out}/$file a]; puts $f $line; close $f }
proc m2h2_n {} { expr {[info exists ::m2c_nt] ? $::m2c_nt : -1} }
# --- the colour dumps on the clear courses (m2k's hooks, re-armed for each)
proc m2h2_kset {d every} {
    set ::m2k_out $d
    file mkdir $d
    set ::m2k_sck {0x0F19 0x0F6C}
    set ::m2k3_stpc {0x1617 0x1690}
    set ::m2k_every $every
    source [file join $::M2H2_DIR .. m2k m2k_hooks.tcl]
}
proc m2h2_koff {} { set ::m2k_every 1000000000; set ::m2k_cams {}; set ::m2k_ss {} }
proc cr2_m2clearK {pre o done} { set ::m2h2_kind ""; m2h2_kset ${o}dCLR/ 25; cr2_m2clear $pre $o $done }
proc cr2_m2clearsK {pre o done} { set ::m2h2_kind ""; m2h2_kset ${o}dCLS/ 25; cr2_m2clears $pre $o $done }
proc cr2_m2quiets {pre o done} { set ::m2h2_kind ""; m2h2_koff; m2c_kind $pre $o $done QUS quiet $::CR1_S 43 220 }
proc cr2_m2lifeclr {pre o done} { set ::m2h2_kind lifeclr; m2h2_koff; m2c_kind $pre $o $done LFC clear $::CR1_G 41 320 }
proc cr2_m2over2 {pre o done} { set ::m2h2_kind over2; m2h2_koff; m2c_kind $pre $o $done OV2 over $::CR1_G 41 300 }
# --- per machine
if {[info procs m2h2_arm0] eq ""} { rename k4f_arm m2h2_arm0 }
proc k4f_arm {} { m2h2_arm0; if {[info exists ::m2c_on] && $::m2c_on} { m2h2_arm } }
proc m2h2_arm {} {
    set ::m2h2_ph 0
    set ::m2h2_lv -1
    set ::m2h2_np 0
    set ::m2h2_last ""
    unset -nocomplain ::m2h2_ovt
    array unset ::m2h2_w
    array unset ::m2h2_sh
    set ::m2h2_ps [m2h2_lab PS_X 0xC8D1]
    set ::m2h2_hr [m2h2_lab h_rec 0xE6EE]
    set h2 [m2h2_lab H2_BLK 0xC079]
    debug set_watchpoint write_mem [list $h2 [expr {$h2 + 40}]] {} m2h2_h2w
    debug set_watchpoint write_mem [list $::m2h2_ps [expr {$::m2h2_ps + 16}]] {} m2h2_stw
    debug set_watchpoint write_mem $::m2h2_hr {} m2h2_stw
}
proc m2h2_h2w {} {
    set pc [reg pc]
    set bk [peek 0xF241]
    set v [expr {$::wp_last_value & 255}]
    set k [format "%04X.%d.%d" $pc $bk [expr {$v != 0}]]
    set t [format %.4f [machine_info time]]
    if {![info exists ::m2h2_w($k)]} {
        set ::m2h2_w($k) [list 0 $t $t]
        m2h2_put m2h2_h2w.txt [format "W %s %d pc %04X bank %d slot2 %d st_map %d flow %d addr %04X val %02X" $t [m2h2_n] \
            $pc $bk [expr {([debug read ioports 0xA8] >> 4) & 3}] [peek $::rg_label(st_map)] [peek $::rg_label(flow)] \
            $::wp_last_address $v]
    }
    lassign $::m2h2_w($k) c t0 t1
    set ::m2h2_w($k) [list [incr c] $t0 $t]
}
proc m2h2_stw {} {
    set a $::wp_last_address
    set v [expr {$::wp_last_value & 255}]
    set old [expr {[info exists ::m2h2_sh($a)] ? $::m2h2_sh($a) : -1}]
    if {$v == $old} return
    set ::m2h2_sh($a) $v
    m2h2_put m2h2_st.txt [format "S %.4f %d %04X %04X %d %d" [machine_info time] [m2h2_n] $a [reg pc] $old $v]
}
proc m2h2_snap {why} {
    set ps {}
    for {set i 0} {$i < 15} {incr i} { append ps [format %02X [peek [expr {$::m2h2_ps + $i}]]] }
    set cs {}
    if {[peek $::rg_label(st_map)] == 2} {
        foreach b [m2c_blocks] {
            if {[peek $b] == 0} continue
            lappend cs [format "%02X.%d" [peek [expr {$b + 1}]] [peek [expr {$b + 8}]]]
        }
    }
    set cov {}
    if {[info exists ::m2h_cp]} {
        foreach {nm a p b} $::m2h_cp { lappend cov $nm [expr {[info exists ::m2h_cc($nm)] ? $::m2h_cc($nm) : -1}] }
    }
    m2h2_put m2h2_st.txt [format "SNAP %d %s t %.4f lives %d energy %d flow %d st_map %d st_round %d front_mode %d h_on %d h_rec %02X h_rec2 %02X tk_new %02X PS_X %s live {%s} cov {%s}" \
        [m2h2_n] $why [machine_info time] [peek $::rg_label(lives)] [peek $::rg_label(r_energy)] [peek $::rg_label(flow)] \
        [peek $::rg_label(st_map)] [peek [m2h2_lab st_round 0xE2DB]] [peek [m2h2_lab front_mode 0xC13C]] \
        [peek $::rg_label(h_on)] [peek $::m2h2_hr] [peek [expr {$::m2h2_ps + 15}]] [peek [expr {$::m2h2_ps + 16}]] $ps $cs $cov]
}
proc m2h2_hcount {} {
    foreach k [lsort [array names ::m2h2_w]] {
        lassign [split $k .] pc bk nz
        lassign $::m2h2_w($k) c t0 t1
        m2h2_put m2h2_h2w.txt "C pc $pc bank $bk [expr {$nz ? {zero 0 nonzero} : {nonzero 0 zero}}] $c first $t0 last $t1"
    }
}
# --- the deaths (m2lifeclr) and the new game (m2over2), at each tick of the course after the pilot's
if {[info procs m2h2_tick0] eq ""} { rename m2c_tick m2h2_tick0 }
proc m2c_tick {} {
    m2h2_tick0
    if {![info exists ::m2c_go] || !$::m2c_go || $::m2c_ended} return
    set n $::m2c_nt
    set lv [peek $::rg_label(lives)]
    if {$::m2h2_kind eq "lifeclr"} {
        switch $::m2h2_ph {
            0 { if {$n > 50 && ([peek $::m2h2_hr] == 0xFF || [peek [expr {$::m2h2_ps + 15}]] == 0xFF || [peek [expr {$::m2h2_ps + 16}]] != 0)} { m2h2_die 1 } }
            2 {
                set out 0
                for {set i 0} {$i < 15} {incr i} { if {[peek [expr {$::m2h2_ps + $i}]]} { set out 1 } }
                if {$out} { m2h2_die 2 }
            }
            1 - 3 { if {$lv < $::m2h2_lv} { set ::m2c_fill 1; set ::m2c_emax 0; m2h2_snap newlife$::m2h2_ph; incr ::m2h2_ph } }
        }
    }
    if {$::m2h2_kind eq "over2" && [info exists ::m2h2_ovt]} {
        set key "[peek $::rg_label(st_map)].[peek [m2h2_lab front_mode 0xC13C]].$lv"
        if {$key ne $::m2h2_last} { set ::m2h2_last $key; m2h2_snap play$key }
        if {!$::m2h2_np && $lv == 3 && [peek $::rg_label(st_map)] != 2} {
            set ::m2h2_np 1
            m2h2_snap newgame
            after time 40 m2h2_ovend
        }
    }
}
proc m2h2_die {k} {
    set ::m2h2_lv [peek $::rg_label(lives)]
    set ::m2c_fill 0
    poke $::rg_label(r_energy) 1
    m2h2_snap death$k
    incr ::m2h2_ph
}
if {[info procs m2h2_flow0] eq ""} { rename m2c_flow m2h2_flow0 }
proc m2c_flow {} {
    if {$::m2h2_kind eq "over2" && $::m2c_go && ($::wp_last_value & 255) == 2 && ![info exists ::m2h2_ovt]} {
        set ::m2h2_ovt [machine_info time]
        set ::m2c_fend 1
        m2c_put "F $::m2c_nt 2"
        m2h2_snap over
        for {set i 0} {$i < 4} {incr i} { poke [expr {$::rg_label(score) + $i}] 0 }
        after time 12 m2h2_press
        after time 200 m2h2_ovend
        return
    }
    m2h2_flow0
}
proc m2h2_press {} {
    if {$::m2h2_np || $::m2c_ended} return
    rg_press A
    after time 0.3 {rg_press -}
    after time 2 m2h2_press
}
proc m2h2_ovend {} {
    if {$::m2c_ended} return
    m2c_put "P $::m2c_nt end"
    v9r_end
}
# every course's end (m2c_fin, from v9r_end): the end's state and the H2_BLK counts, before the machine goes
if {[info procs m2h2_fin0] eq ""} { rename m2c_fin m2h2_fin0 }
proc m2c_fin {} { catch { m2h2_snap end; m2h2_hcount }; m2h2_fin0 }
# --- (m2h2 part 4) the cuts' logs, in OUT/<course>/m2h2_cut.txt (with ::m2h2_pre, the build's prefix, set by the lane):
#   "BK n slot x y"     the motorcycle killed (msx/bike.asm x_bk_death, RAM2): D
#   "X2 n"              map 2's second explosion made (msx/far6.asm x7o1, FAR6)
#   "WH n"              the wheels (msx/bike2.asm x7_wheels, FAR7)
#   "SH n code dx dy"   a shot of his freed: its code (8-15 weapon 2) and its last place seen at a tick's start before,
#                       from the camera (cam_x + 256, cam_y)
proc cr2_m2quietK {pre o done} { set ::m2h2_kind ""; m2h2_koff; cr2_m2quiet $pre $o $done }
proc m2h2_cut {line} { m2h2_put m2h2_cut.txt $line }
if {[info procs m2h2_arm1] eq ""} { rename m2h2_arm m2h2_arm1 }
proc m2h2_arm {} {
    m2h2_arm1
    array unset ::m2h2_shp
    if {![info exists ::m2h2_pre]} return
    set b6 [m2a_lab $::m2h2_pre.far6.labels FAR6_BANK]
    set b7 [m2a_lab $::m2h2_pre.far7.labels FAR7_BANK]
    debug set_bp [m2a_lab $::m2h2_pre.ram2.labels x_bk_death] {} \
        {m2h2_cut [format "BK %d %d %d %d" [m2h2_n] [peek $::rg_label(cur_slot)] [m2c_w $::rg_label(en_x)] [m2c_w $::rg_label(en_y)]]}
    catch {debug set_bp [m2a_lab $::m2h2_pre.far6.labels x7o1] "\[peek 0xF241\] == $b6" {m2h2_cut "X2 [m2h2_n]"}}
    debug set_bp [m2a_lab $::m2h2_pre.far7.labels x7_wheels] "\[peek 0xF241\] == $b7" {m2h2_cut "WH [m2h2_n]"}
}
proc m2h2_shots {} {
    set cx [expr {[m2c_w $::rg_label(cam_x)] + 256}]
    set cy [m2c_w $::rg_label(cam_y)]
    for {set i 0} {$i < 3} {incr i} {
        set a [expr {$::rg_label(shots) + 8 * $i}]
        set c [peek $a]
        if {[info exists ::m2h2_shp($i)]} {
            lassign $::m2h2_shp($i) oc ox oy
            if {$c != $oc && $oc < 48} { m2h2_cut "SH [m2h2_n] $oc $ox $oy" }
        }
        set ::m2h2_shp($i) [list $c [expr {[m2c_w [expr {$a + 2}]] - $cx}] [expr {[m2c_w [expr {$a + 5}]] - $cy}]]
    }
}
if {[info procs m2h2_tick1] eq ""} { rename m2c_tick m2h2_tick1 }
proc m2c_tick {} { m2h2_tick1; if {[info exists ::m2c_go] && $::m2c_go && !$::m2c_ended && [peek $::rg_label(st_map)] == 2} { m2h2_shots } }
# --- (m2h2 part 7) the van's set-up from T, tick by tick (a diagnosis of the van's wait), in OUT/<course>/m2h2_van.txt:
#   "J n ED_PH ed_job ex_job VQ_SET cj_row rj_on cr_jk cam_rem" at a tick's start while ED_PH is 1, when one changes;
#   "VT n k" the van's tile steps (msx/van.asm vq_tile, FAR8) the tick before ran, when not 0
proc cr2_m2clearJ {pre o done} {
    set ::m2h2_kind ""; set ::m2h2_pre $pre; set ::m2h2_jl 1; set ::m2h2_js ""; set ::m2h2_vt 0
    m2h2_koff; cr2_m2clear $pre $o $done
}
if {[info procs m2h2_arm2] eq ""} { rename m2h2_arm m2h2_arm2 }
proc m2h2_arm {} {
    m2h2_arm2
    if {![info exists ::m2h2_jl] || !$::m2h2_jl} return
    set b8 [m2a_lab $::m2h2_pre.far8.labels FAR8_BANK]
    debug set_bp [m2a_lab $::m2h2_pre.far8.labels vq_tile] "\[peek 0xF241\] == $b8" {incr ::m2h2_vt}
}
if {[info procs m2h2_tick2] eq ""} { rename m2c_tick m2h2_tick2 }
proc m2c_tick {} {
    m2h2_tick2
    if {![info exists ::m2h2_jl] || !$::m2h2_jl} return
    if {![info exists ::m2c_go] || !$::m2c_go || $::m2c_ended || [peek $::rg_label(st_map)] != 2} return
    set e $::rg_label(ED_PH)
    if {[peek $e] != 1} { set ::m2h2_vt 0; return }
    set s [list [peek $e] [peek [expr {$e + 6}]] [peek [expr {$e + 19}]] [peek [expr {$e + 5}]] [peek $::rg_label(cj_row)] \
        [peek $::rg_label(rj_on)] [peek $::rg_label(cr_jk)] [peek $::rg_label(cam_rem)]]
    if {$s ne $::m2h2_js} { m2h2_put m2h2_van.txt "J [m2h2_n] $s"; set ::m2h2_js $s }
    if {$::m2h2_vt} { m2h2_put m2h2_van.txt "VT [m2h2_n] $::m2h2_vt"; set ::m2h2_vt 0 }
}
