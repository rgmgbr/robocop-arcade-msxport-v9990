# tools/v9k/m2apt/apt_probe.tcl (m2apt, 2026-12-18): where map 2's street records come in, for the records that waited
# apart (msx/v9k/v9gate.asm v9g_full: read with the street's queue full; g_bkf: the queue's newest moved apart for the
# bike) and joined the queue again (g_join, through msx/enemies.asm sq_push). Source it after a lane's harness (k4f's
# k4f_arm defined), with ::apt_on 1; it arms at each course's k4f_arm. Breakpoints in the build's own code (labels from
# ::apt_pre, the build's prefix, set before sourcing): sp_idx written (a record read), sq_push (a queue's entry), FAR24 gfu2 and gbk2 (a record
# apart), spt_rec (a queue's head taken: B its record, DE its camera stamp), sp_came (it has come: en_x, en_y), tk_go.
# Writes OUT/apt_probe.txt (OUT the course's folder, ::v9r_out), n the probe's own tick (tk_go on map 2, from 1) and
# m the m2c pilot's (m2c_log's T lines; -1 when the pilot is off):
#   "R n m rec camx"                    a record read (sp_idx written upwards)
#   "Q n m rec slot count camx"         sq_push (count before it; the camera it stamps)
#   "A n m rec how camx"                a street record apart (how: full, bkf; for bkf the stamp it had)
#   "K n m rec stamp camx"              a queue's head taken (its stamp, the camera now)
#   "C n m rec slot type var act x y camx dx"  it has come (dx = x - (camx + 256): x on the view's left edge 0)
#   "X n rec dx"                        its next APT_XN ticks while its block lives (its x on the view; a doorway's
#                                       thug, act FFh, APT_XD ticks)
#   "E n m"                             the course's end
#   "W n m addr value pc map bank"      (v2 builds) a write to G_APK or G_APC (msx/equ.inc), its PC and A000h's bank
if {![info exists ::APT_XN]} { set ::APT_XN 24 }
if {![info exists ::APT_XD]} { set ::APT_XD 300 }
if {[info procs apt_arm0] eq ""} { rename k4f_arm apt_arm0 }
proc k4f_arm {} { apt_arm0; if {[info exists ::apt_on] && $::apt_on} { apt_arm } }
proc apt_w {a} { expr {[peek $a] | ([peek [expr {$a + 1}]] << 8)} }
proc apt_lab {path name} {
    set f [open $path r]
    set d [read $f]
    close $f
    if {![regexp -line "^${name}:\\s+equ\\s+\\\$(\[0-9a-fA-F\]+)" $d -> hex]} { error "apt_probe: no $name in $path" }
    return [expr {"0x$hex"}]
}
proc apt_arm {} {
    set ::apt_out [file join $::v9r_out apt_probe.txt]
    file delete $::apt_out
    set ::apt_buf {}
    set ::apt_n 0
    set ::apt_ended 0
    set ::apt_lastidx -1
    array unset ::apt_trk
    # (the m2c pilot's courses: their own build's prefix, ::m2c_cfg; else ::apt_pre)
    if {[info exists ::m2c_on] && $::m2c_on && [info exists ::m2c_cfg]} { set pre [lindex $::m2c_cfg 0] } else { set pre $::apt_pre }
    set b24 [apt_lab $pre.far24.labels FAR24_BANK]
    set c24 "\[info exists ::m2a_cur(5)\] && \$::m2a_cur(5) == $b24"
    debug set_watchpoint write_mem $::rg_label(sp_idx) {} apt_due
    debug set_bp $::rg_label(sq_push) {} apt_sq
    debug set_bp $::rg_label(spt_rec) {} apt_rec
    debug set_bp $::rg_label(sp_came) {} apt_came
    debug set_bp $::rg_label(tk_go) {} apt_tick
    debug set_bp [apt_lab $pre.far24.labels gfu2] $c24 {apt_apart full}
    debug set_bp [apt_lab $pre.far24.labels gbk2] $c24 {apt_apart bkf}
    # (m2apt's v2 builds) every write to G_APK and G_APC (msx/equ.inc), with its PC: only g_apt and gbk_m2b write there
    if {[info exists ::rg_label(G_APK)] && [info exists ::rg_label(G_APC)]} {
        debug set_watchpoint write_mem [list $::rg_label(G_APK) [expr {$::rg_label(G_APK) + 6}]] {} apt_ww
        debug set_watchpoint write_mem [list $::rg_label(G_APC) [expr {$::rg_label(G_APC) + 13}]] {} apt_ww
    }
}
proc apt_ww {} {
    if {$::apt_ended} return
    set b [expr {[info exists ::m2a_cur(5)] ? $::m2a_cur(5) : -1}]
    apt_put "W $::apt_n [apt_m] [format %04X $::wp_last_address] [expr {$::wp_last_value & 255}] [format %04X [reg PC]] [peek $::rg_label(st_map)] $b"
}
proc apt_m {} {
    if {[info exists ::m2c_on] && $::m2c_on && [info exists ::m2c_go] && $::m2c_go} { return $::m2c_nt }
    return -1
}
proc apt_on2 {} { expr {!$::apt_ended && [peek $::rg_label(st_map)] == 2} }
proc apt_due {} {
    if {![apt_on2]} return
    set v [expr {$::wp_last_value & 255}]
    if {$v > $::apt_lastidx} { apt_put "R $::apt_n [apt_m] [expr {$v - 1}] [apt_w $::rg_label(cam_x)]" }
    set ::apt_lastidx $v
}
proc apt_sq {} {
    if {![apt_on2]} return
    set bc [reg bc]
    apt_put "Q $::apt_n [apt_m] [expr {($bc >> 8) & 255}] [expr {$bc & 255}] [peek [reg hl]] [apt_w $::rg_label(cam_x)]"
}
proc apt_apart {how} {
    if {![apt_on2]} return
    set cx [apt_w $::rg_label(cam_x)]
    if {$how eq "full"} {
        apt_put "A $::apt_n [apt_m] [expr {[peek $::rg_label(sp_idx)] - 1}] full $cx"
    } else {
        # gbk2: HL -> the queue's head index (sp_q + 1); the newest entry: (head + 7) mod 8
        set q $::rg_label(sp_q)
        set e [expr {([peek [expr {$q + 1}]] + 7) & 7}]
        set r [peek [expr {$q + 2 + $e}]]
        set s [apt_w [expr {$::rg_label(sp_qc) + 2 * $e}]]
        apt_put "A $::apt_n [apt_m] $r bkf $cx $s"
    }
}
proc apt_rec {} {
    if {![apt_on2]} return
    apt_put "K $::apt_n [apt_m] [expr {([reg bc] >> 8) & 255}] [reg de] [apt_w $::rg_label(cam_x)]"
}
proc apt_came {} {
    if {![apt_on2]} return
    set s [peek $::rg_label(cur_slot)]
    set cx [apt_w $::rg_label(cam_x)]
    set x [apt_w $::rg_label(en_x)]
    set y [apt_w $::rg_label(en_y)]
    if {$x >= 32768} { set x [expr {$x - 65536}] }
    set r [expr {([reg bc] >> 8) & 255}]
    apt_put "C $::apt_n [apt_m] $r $s [format %02X [peek $::rg_label(en_type)]] [peek $::rg_label(en_var)] [peek $::rg_label(en_act)] $x $y $cx [expr {$x - $cx - 256}]"
    if {$s >= 8} { set b [apt_w $::rg_label(xs_ptr)] } elseif {$s < 7} { set b [apt_w [expr {$::rg_label(sl_tab) + 2 * $s}]] } else { return }
    set ::apt_trk($b) [list $r $::apt_n [expr {[peek $::rg_label(en_act)] == 255 ? $::APT_XD : $::APT_XN}]]
}
proc apt_tick {} {
    if {$::apt_ended || [peek $::rg_label(st_map)] != 2} return
    incr ::apt_n
    set cx [apt_w $::rg_label(cam_x)]
    foreach b [array names ::apt_trk] {
        lassign $::apt_trk($b) r n0 xn
        if {$::apt_n - $n0 > $xn || [peek $b] == 0} { unset ::apt_trk($b); continue }
        set x [apt_w [expr {$b + 2}]]
        if {$x >= 32768} { set x [expr {$x - 65536}] }
        apt_put "X $::apt_n $r [expr {$x - $cx - 256}]"
    }
}
proc apt_put {line} {
    lappend ::apt_buf $line
    if {[llength $::apt_buf] >= 50} { apt_flush }
}
proc apt_flush {} {
    if {![llength $::apt_buf]} return
    set f [open $::apt_out a]
    puts $f [join $::apt_buf \n]
    close $f
    set ::apt_buf {}
}
