# tools/v9k/k4i/k4i_go.tcl (K4i, 2026-12-03): the crowd gate's measurement runs. K4g's runs (tools/v9k/k4g/k4g_go.tcl: the
# same arguments, keys and log) plus, in OUT/k4f_log.txt:
#   "Q t tick camxw slot rec"   a spawn record taken into a slot's queue (msx/enemies.asm sq_push: C the slot, B the entry)
#   "E t tick camxw slot rec"   an enemy comes out of its queue into a slot (spt_rec)
#   "R t tick camxw queue type wait path top n | S2 | S3 | FEET"   a gate refusal (msx/v9k/v9gate.asm gg_no): path n (the
#       full count), s (ED-209's static count), c (refused for good, no count); S2 the counts before the motorcycle's
#       room (g_ahead), S3 the final ones (GWORK: n lines from window line top, hex), FEET each death room added
#       ("line:cells", g_feet's g_band)
# OUT/k4i_keys.txt: "tick keys cam_x" every logic tick (the joystick byte its read_input wrote, as MAMEWALK_KEYS's letters)
# OUT/k4i_pics.txt: "t tick most line" every picture (LINECNT's most, at sat_close's end)
# The counterfactual, k4i_cf OUT (after a run made with rev 1, the machine paused at its end): each hold's first
# refusal is replayed (reverse goto, the same keys: the replay's) with that head let in at once (gg_no -> gg_yes), and
# the pictures' most a line over the next seconds (the hold's length + 2.5 s, 3-10 s) is logged:
#   OUT/cf/k4i_cf.txt "CF t queue len path hit npic most over16 first_over_dt"; then OUT/cf/v9r_res.txt (k4g_chain's mark)
source [file join [file dirname [info script]] .. k4g k4g_go.tcl]
proc k4i_L {n} { if {[dict exists $::k4f_l30 $n]} { return [dict get $::k4f_l30 $n] }; return $::rg_label($n) }
proc k4i_put {f line} { set h [open [file join $::v9r_out $f] a]; puts $h $line; close $h }
proc k4i_far {} { expr {[peek $::k4f_sha] == $::k4f_bank} }
proc k4i_qbp {} {
    k4f_put [format "Q %.4f %d %d %d %d" [machine_info time] $::v9r_nt [k4f_w16 0x3911] [expr {[reg bc] & 255}] \
        [expr {([reg bc] >> 8) & 255}]]
}
proc k4i_ebp {} {
    k4f_put [format "E %.4f %d %d %d %d" [machine_info time] $::v9r_nt [k4f_w16 0x3911] [expr {[reg bc] & 255}] \
        [expr {([reg bc] >> 8) & 255}]]
}
proc k4i_dec {} { if {![k4i_far]} return; set ::k4i_d 1; set ::k4i_feet {}; set ::k4i_s2 "" }
proc k4i_feetbp {} {
    if {![k4i_far]} return
    set hl [reg hl]
    if {$hl >= 0x8000} { incr hl -65536 }
    lappend ::k4i_feet "$hl:[peek [k4i_L g_d]]"
}
proc k4i_s2bp {} { if {![k4i_far]} return; set ::k4i_s2 [k4f_hex [k4i_L GWORK] [peek [k4i_L g_n]]] }
proc k4i_no {} {
    if {![k4i_far]} return
    set q [peek [k4i_L g_q]]
    set w [k4f_w16 [expr {[k4i_L g_wt] + 2 * $q}]]
    if {!$::k4i_d} { set path c } elseif {$::k4i_s2 eq ""} { set path s } else { set path n }
    set n [peek [k4i_L g_n]]
    set s3 [expr {$path eq "c" ? "-" : [k4f_hex [k4i_L GWORK] $n]}]
    k4f_put [format "R %.4f %d %d %d %d %d %s %d %d | %s | %s | %s" [machine_info time] $::v9r_nt [k4f_w16 0x3911] $q \
        [peek [k4i_L g_ty]] $w $path [peek [k4i_L g_top]] $n [expr {$::k4i_s2 eq "" ? "-" : $::k4i_s2}] $s3 \
        [join $::k4i_feet ,]]
    set ::k4i_d 0
}
proc k4i_tick {} { set ::k4i_kw 1 }
proc k4i_joy {} {
    if {!$::k4i_kw} return
    set ::k4i_kw 0
    set j $::wp_last_value
    set k ""
    foreach {bit c} {1 U 2 D 4 L 8 R 16 A 32 J} { if {$j & $bit} { append k $c } }
    if {$k eq ""} { set k - }
    k4i_put k4i_keys.txt "$::v9r_nt $k [k4f_w16 $::k4i_camx]"
}
proc k4i_most {} {
    binary scan [debug read_block memory $::k4i_lc 212] cu* v
    set m 0; set at 0; set i 0
    foreach x $v { if {$x > $m} { set m $x; set at $i }; incr i }
    return [list $m $at]
}
proc k4i_pic {} {
    lassign [k4i_most] m at
    k4i_put k4i_pics.txt [format "%.4f %d %d %d" [machine_info time] $::v9r_nt $m $at]
}
if {[info procs k4i_arm0] eq ""} { rename k4f_arm k4i_arm0 }
proc k4f_arm {} {
    k4i_arm0
    set ::k4i_d 0; set ::k4i_feet {}; set ::k4i_s2 ""; set ::k4i_kw 0
    set ::k4i_lc $::rg_label(LINECNT)
    set ::k4i_camx $::rg_label(cam_x)
    debug set_bp $::rg_label(sq_push) {} k4i_qbp
    debug set_bp $::rg_label(spt_rec) {} k4i_ebp
    debug set_bp [k4i_L gg1d] {} k4i_dec
    debug set_bp [expr {[k4i_L gf1] + 21}] {} k4i_feetbp
    debug set_bp [expr {[k4i_L gg3a] + 9}] {} k4i_s2bp
    debug set_bp [k4i_L gg_no] {} k4i_no
    debug set_bp $::rg_label(tk_go) {} k4i_tick
    debug set_watchpoint write_mem $::rg_label(joy) {} k4i_joy
    debug set_bp [expr {$::rg_label(sc4) + 3}] {[pc_in_slot 3 0]} k4i_pic
}

# --- the counterfactual
proc k4i_clean {} {
    catch {foreach {n i} [debug breakpoint list] { debug breakpoint remove $n }}
    catch {foreach {n i} [debug watchpoint list] { debug watchpoint remove $n }}
}
proc k4i_cfput {line} { set h [open [file join $::cf_out k4i_cf.txt] a]; puts $h $line; close $h }
proc k4i_cf {out} {
    set ::cf_out [file join $out cf]
    file mkdir $::cf_out
    file delete -force [file join $::cf_out v9r_res.txt] [file join $::cf_out k4i_cf.txt]
    set ::cf_list {}
    set cur [dict create]
    set f [open [file join $out k4f_log.txt]]
    foreach line [split [read $f] \n] {
        if {[lindex $line 0] ne "R"} continue
        lassign $line - t n cam q ty w path
        if {$w == 0} {
            lappend ::cf_list [list $t $q 1 $path]
            dict set cur $q [expr {[llength $::cf_list] - 1}]
        } elseif {[dict exists $cur $q]} {
            lset ::cf_list [dict get $cur $q] 2 [expr {$w + 1}]
        }
    }
    close $f
    set ::cf_i 0
    k4i_cfput "# [llength $::cf_list] holds"
    after realtime 0.5 k4i_cf_one
}
proc k4i_cf_one {} {
    k4i_clean
    if {$::cf_i >= [llength $::cf_list]} {
        set f [open [file join $::cf_out v9r_res.txt] w]; puts $f "cf done [llength $::cf_list]"; close $f
        set ::pause on
        return
    }
    lassign [lindex $::cf_list $::cf_i] t q len path
    if {[catch {reverse goto [expr {$t - 0.02}]} err]} {
        k4i_cfput "CFERR $t $err"
        incr ::cf_i
        after realtime 0.1 k4i_cf_one
        return
    }
    set ::cf_t $t; set ::cf_q $q; set ::cf_len $len; set ::cf_path $path
    set ::cf_hit 0; set ::cf_most 0; set ::cf_over 0; set ::cf_np 0; set ::cf_first -
    debug set_bp [k4i_L gg_no] {} k4i_cf_no
    debug set_bp [expr {$::rg_label(sc4) + 3}] {[pc_in_slot 3 0]} k4i_cf_pic
    set w [expr {$len / 28.7 + 2.5}]
    if {$w > 10} { set w 10 }
    if {$w < 3} { set w 3 }
    set ::cf_w $w
    after time [expr {$w + 0.02}] k4i_cf_end
    set ::pause off
}
proc k4i_cf_no {} {
    if {![k4i_far] || $::cf_hit ne "0"} return
    if {[peek [k4i_L g_q]] != $::cf_q} return
    set dt [expr {[machine_info time] - $::cf_t}]
    if {abs($dt) < 0.003} { reg pc [k4i_L gg_yes]; set ::cf_hit 1 } else { set ::cf_hit [format "x%.4f" $dt] }
}
proc k4i_cf_pic {} {
    if {$::cf_hit ne "1"} return
    lassign [k4i_most] m at
    incr ::cf_np
    if {$m > $::cf_most} { set ::cf_most $m }
    if {$m > 16} {
        incr ::cf_over
        if {$::cf_first eq "-"} { set ::cf_first [format "%.3f@%d" [expr {[machine_info time] - $::cf_t}] $at] }
    }
}
proc k4i_cf_end {} {
    set ::pause on
    k4i_cfput [format "CF %.4f %d %d %s %s %d %d %d %s %.2f" $::cf_t $::cf_q $::cf_len $::cf_path $::cf_hit $::cf_np \
        $::cf_most $::cf_over $::cf_first $::cf_w]
    incr ::cf_i
    after realtime 0.2 k4i_cf_one
}
