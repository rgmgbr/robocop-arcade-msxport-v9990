# tools/v9k/eq2/margin.tcl (eq2m, 2026-12-21): how much room a round has left before it leaves a rule. tools/v9k/hv1/chip.tcl says whether a write kept the
# rules; this says by how much, so that the rounds can be put beside round 1, on this openMSX and on one whose R800 runs slower or faster (tools/v9k/eq1/soak.tcl's
# "speed"). Part of a soak run (soak.tcl sources it when ::sk_margin is 1, after chip.tcl, whose clock of the beam it uses): mg_on FOLDER. Read by margin.py.
# A line K is counted from the end of the V9990's picture (P#5's VR rises: line 212): 0-14 the lower border, 15-35 the true blank (lines 227-247), 36-49 the upper
# border, 50-261 the picture's lines 0-211.
#
# OUT/margin.fr, a line for each V9990 frame, from its interrupt's acknowledgement (VI) to the next one's:
#   T M.R FLOW HOLD  KVI RDY KEND  P0 P1 NP  LS LN LX  SH NT  IDLE  HI,...
#   KVI the line of the acknowledgement; RDY 1: a new picture goes in with it; KEND the line where that work ended (before the music that waited for it; -1 none);
#   P0 P1 NP the frame's palette run in the blank and the upper border: its first and last line and its bytes (-1 -1 0: none);
#   LS LN LX what that work wrote after the beam had come to it: bytes of the sprites' table, names in the window, names out of it (looked for from line 49.5 on);
#   SH the pictures shown and NT the logic's ticks so far; IDLE the milliseconds so far that the game waited for the display (msx/game.asm main's wait_tick, v9_pic's vp0);
#   HI each line interrupt of the frame: LINE:ACK:BYTES:FIRST:LATE, the line asked for (R#10), its acknowledgement so many lines after that line's start, the palette
#   bytes that followed, how many lines late the first entry came and the latest one (an entry K goes into the blank after LINE + K, msx/v9k/v9r.asm bandw)
# OUT/margin.sites (at the end and every 20 s), "KIND key : values":
#   W M.R PC : n umin umax before after  h...   palette bytes in lines' blanks: master clocks after the picture's end (the true blank 60 to 288), how many before
#                                               60 and from 288 on, and the counts by 12 clocks
#   R M.R R# PC : n kmin kmax            registers 8, 13, 15 and 17-24 written while the picture is drawn: the lines
#   S M.R : n max  h...                  the line on which the sprites' table of a new picture was out: the latest, the counts by 1 line
#   N M.R : n min  h...                  the names of a new picture's columns written after line 49.5: how many lines before the beam came to their row, the least (under 0: too late, whether
#                                        the column shows or not), the counts by 8 lines
#   I M.R : n max  h...                  the line on which the interrupt of a new picture's frame was acknowledged (0 meant): the latest, the counts by 1 line
#   V M.R : n max  h...                  the effects' part of the V9958's frame interrupt (the refill, then the sounds asked for: msx/isr.asm pcm_vbl_go), without those that the V9990's
#                                        cut: the longest in lines, the counts by 2 lines. What of it comes amid the sprites' table makes that as much later
#   O PART HOW : n min                   the OPL4's port accesses: the shortest time from one to the next (microseconds): fm|wv, sel (a register chosen after data) or dat
#   M M.R : n long  h...                 the music driver's ticks: how many, the longest time between two (ms), the counts by 2 ms
#   F M.R : n l e  late early wrong all  h...   the refills of an effect's ring on the SCC: how many; the least lines between a sample's writing and its playing, and
#                                        between an old sample's end and the writing over it (under 0: a wrong sample is heard); the refills with samples too late, with samples
#                                        too early, the wrong samples, all of them; the counts of the first by 1 line
#   E M.R : n                            how often the ring's filler ran (msx/sound.asm ps_refill)
# OUT/margin.ev  "T KIND ...": MU a time between two ticks of the music over 25 ms; FX a refill with wrong samples: how many too late and by how many lines, too early, how far the
#   V9958's frames stood from the V9990's then (lines), the V9990's line; FX? the ring begun anew amid an effect: at which of its places, before which sample, how many were skipped (they
#   count as late in the FX line that follows); LATE a frame whose work ended in the picture
# OUT/margin.see (::mg_see N > 0: every Nth frame): "T M.R FLOW CRCs": what the picture shows, layer A's cells, layer B's, the sprites', the palette, the registers: only
#   memory that a dot can come from, so that two runs whose power-on memories differ compare (margin.py --same); a cell of layer B behind opaque dots of layer A counts too (round 2's
#   story text stands on cells that were never written: draw both, tools/v9990screen.py)
# OUT/margin.snd: each second the CRC of every byte sent to the OPL4 (its ports, in order) but its memory's, of the PSG's and the SCC's registers, and of the bytes into its memory
# OUT/lSSS.SSS.*  (::mg_drawat {S ...}: seconds of LATE lines, in a run played again): the picture's state at its first line (tools/v9k/bn2/bnshot.tcl) and, in .late, each byte that
#   the frame's work wrote after it: LINE ADDRESS VALUE (margin.py --torn draws the picture as the beam met it)
# OUT/sound.wav (::mg_wav 1): the whole mix from second 0.5 on, 44,100 Hz, two channels (10 MB a minute): what the OPL4 plays out of a part of its memory that the game never wrote is in
#   no byte sent to it
# OUT/prof.SSS.SSS  (::mg_prof {{S0 S1} ...}): between two seconds the program's place each 10 microseconds: "T LINE PC SP IFF BANK8 BANKA SEGMENT0" (margin.py --prof names the places)
if {![info exists ::mg_see]} { set ::mg_see 0 }
if {![info exists ::mg_prof]} { set ::mg_prof {} }
if {![info exists ::mg_drawat]} { set ::mg_drawat {} }
if {![info exists ::mg_wav]} { set ::mg_wav 0 }
if {![info exists ::mg_each]} { set ::mg_each 4 }         ;# (margin.sites' W: the bytes of every fourth frame)
set ::MG_V {Sunrise GFX9000 VRAM}
set ::MG_R {Sunrise GFX9000 regs}
set ::MG_P {Sunrise GFX9000 palette}
set ::MG_T [expr {456.0 / 3579545.0}]           ;# a sample of an effect: 456 clocks, two lines of the V9958's (msx/sound.asm PER_60)

proc mg_k {t} { set d [expr {($t - $::ch_tv) / $::CH_L}]; expr {$d - 262 * floor($d / 262)} }
proc mg_put {s} { if {[info exists ::mg_ff]} { puts $::mg_fe "[format %.4f [machine_info time]] $s" } }
proc mg_hist {a i} { if {[info exists ::mg_h($a,$i)]} { incr ::mg_h($a,$i) } else { set ::mg_h($a,$i) 1 } }
proc mg_min {a v} { if {![info exists ::mg_lo($a)] || $v < $::mg_lo($a)} { set ::mg_lo($a) $v } }
proc mg_max {a v} { if {![info exists ::mg_hi($a)] || $v > $::mg_hi($a)} { set ::mg_hi($a) $v } }
proc mg_inc {a {n 1}} { if {[info exists ::mg_n($a)]} { incr ::mg_n($a) $n } else { set ::mg_n($a) $n } }

# --- the palette's bytes
proc mg_w1 {} {
    if {$::ch_tv < 0 || !([debug read $::MG_R 8] & 0x80)} return
    set t [machine_info time]
    set k [mg_k $t]
    set pc [reg PC]
    if {$k >= 15 && $k < 50 && ([peek $::rg_label(st_map)] == 255 || $pc >= $::mg_q0 && $pc < $::mg_q1)} {    ;# (msx/v9k/v9r.asm swap, and the range's own; STAGE CLEAR's
        if {$::mg_p0 < 0} { set ::mg_p0 $k }                                                                ;# three pens, lines 33, 38 and 42, are a line's blank each)
        set ::mg_p1 $k
        incr ::mg_np
        return
    }
    set u [expr {fmod($t - $::ch_th, $::CH_L) * 21477270.0}]
    if {$::mg_hl >= 0 && ($pc >= $::mg_b0 && $pc < $::mg_b1 || [peek $::rg_label(st_map)] == 255)} {       ;# (the bands' writer; not STAGE CLEAR's colours, a line's blank each: sc_pal)
        if {$::mg_hk % 3 == 0} {                ;# the line whose picture ended last, and the one where this entry was due
            set l [expr {int(floor([mg_k [expr {$t - $u / 21477270.0}]])) - 50 - $::mg_hl - $::mg_hk / 3}]
            if {!$::mg_hk} { set ::mg_l0 $l; set ::mg_lm $l } elseif {$l > $::mg_lm} { set ::mg_lm $l }
        }
        incr ::mg_hk
    }
    if {$::ch_fr % $::mg_each} return
    set a "W [ch_wh] [format %04X $pc]"
    mg_inc $a
    mg_min $a $u
    mg_max $a $u
    mg_hist $a [expr {int($u) / 12}]
    if {$u < 60} { mg_inc "$a <" } elseif {$u >= 288} { mg_inc "$a >" }
}
proc mg_hic {} { if {$::mg_hl >= 0} { lappend ::mg_his "$::mg_hl:$::mg_ha:$::mg_hk:$::mg_l0:$::mg_lm"; set ::mg_hl -1 } }

# --- the interrupts' acknowledgements: HI, VI
proc mg_w6 {} {
    set v $::wp_last_value
    incr ::mg_ic
    if {$::ch_tv < 0} return
    set t [machine_info time]
    if {$v & 2} {
        mg_hic
        set ::mg_hl [expr {[debug read $::MG_R 10] + 256 * ([debug read $::MG_R 11] & 3)}]
        set d [expr {[mg_k $t] - ($::mg_hl < 212 ? $::mg_hl + 50 : $::mg_hl - 212)}]
        set ::mg_ha [format %.1f [expr {$d < -131 ? $d + 262 : $d > 131 ? $d - 262 : $d}]]
        set ::mg_hk 0
        set ::mg_l0 -
        set ::mg_lm -
    }
    if {$v & 1} { mg_vi $t }
}
proc mg_flush {} {
    mg_hic
    if {$::mg_t < 0} return
    puts $::mg_ff "[format %.4f $::mg_t] $::mg_w  [format %.1f $::mg_kv] $::mg_rdy [format %.1f $::mg_ke]  [format {%.1f %.1f} $::mg_p0 $::mg_p1] $::mg_np  $::mg_ls $::mg_ln $::mg_lx  $::ch_sh $::sk_nt  [format %.2f [expr {$::mg_id * 1000}]]  [expr {[llength $::mg_his] ? [join $::mg_his ,] : {-}}]"
}
proc mg_vi {t} {
    mg_flush
    if {$::mg_busy} { mg_wpoff; set ::mg_busy 0; if {$::mg_df ne ""} { close $::mg_df; set ::mg_df "" } }
    set m [peek $::rg_label(st_map)]
    set r [peek $::rg_label(st_round)]
    set ::mg_t $t
    set ::mg_w "$m.$r [peek $::rg_label(flow)] [peek $::rg_label(V9_HOLD)]"
    set ::mg_kv [mg_k $t]
    set ::mg_his {}
    foreach {n v} {mg_ke -1 mg_p0 -1 mg_p1 -1 mg_np 0 mg_ls 0 mg_ln 0 mg_lx 0 mg_rdy 0} { set ::$n $v }
    if {"$m.$r" in {1.1 2.2 4.4 3.5}} { set ::mg_rdy [expr {[peek 0x3900] != 0}] } elseif {$m == 255} { set ::mg_rdy [expr {[peek $::bl9(b9_rdy)] != 0}] }
    if {$::mg_rdy} {
        set ::mg_busy 1
        set a "I [ch_wh]"
        mg_inc $a
        mg_max $a $::mg_kv
        mg_hist $a [expr {int($::mg_kv)}]
        foreach d $::mg_drawat {
            if {abs($t - $d) < 0.008 && $::mg_df eq ""} {
                set d [file join $::mg_o [format l%07.3f $d]]
                set ::mg_df [open $d.late w]
                bn_shot $d sk_shown
            }
        }
        set w [expr {(49.5 - $::mg_kv) * $::CH_L}]
        after time [expr {$w > 0 ? $w : 0.000001}] mg_late
    }
    if {$::mg_see && [incr ::mg_sf] % $::mg_see == 0} { after time [expr {(50.5 - ($::mg_kv < 50 ? $::mg_kv : 0)) * $::CH_L}] mg_look }
}
proc mg_done {} {                               ;# (v9_shown counted: the picture's work is over)
    if {!$::mg_busy} return
    if {$::mg_ke < 0} { set ::mg_ke [mg_k [machine_info time]] }
    set ::mg_busy 0
    mg_wpoff
    if {$::mg_df ne ""} { close $::mg_df; set ::mg_df "" }
    if {$::mg_ke >= 49.5} { mg_put "LATE $::mg_w end [format %.1f $::mg_ke] vi [format %.1f $::mg_kv] sprites $::mg_ls names $::mg_ln $::mg_lx" }
}
proc mg_wend {} { if {$::mg_ke < 0} { set ::mg_ke [mg_k [machine_info time]] } }       ;# (V9_BUSY 0: the last byte is out; what a V9958's frame left of the music follows)
proc mg_sat {} {                                ;# (the sprites' table is out: the names' columns are next)
    if {!$::mg_busy} return
    set k [mg_k [machine_info time]]
    set a "S [ch_wh]"
    mg_inc $a
    mg_max $a $k
    mg_hist $a [expr {int($k)}]
}
proc mg_v0 {} { set ::mg_va [machine_info time]; set ::mg_vc $::mg_ic }
proc mg_v1 {} {                                 ;# (the effects' part of the V9958's frame interrupt is over)
    if {$::mg_va < 0 || $::mg_ic != $::mg_vc} return
    set d [expr {([machine_info time] - $::mg_va) / $::CH_L}]
    set ::mg_va -1
    set a "V [ch_wh]"
    mg_inc $a
    mg_max $a $d
    mg_hist $a [expr {int($d) / 2}]
}
proc mg_wpoff {} { if {$::mg_wl ne ""} { debug remove_watchpoint $::mg_wl; set ::mg_wl "" } }
proc mg_late {} { if {$::mg_busy && $::mg_wl eq ""} { set ::mg_wl [debug set_watchpoint write_io 0x60 {} mg_w0] } }
proc mg_w0 {} {                                 ;# a byte of the picture's work after line 49.5: is the beam there already?
    if {![ch_in]} return                        ;# (the main program's cells)
    set a [expr {([debug read $::MG_R 0] + 256 * [debug read $::MG_R 1] + 65536 * ([debug read $::MG_R 2] & 7) - 1) & 0x7FFFF}]
    set k [expr {[mg_k [machine_info time]] - 50}]
    if {$k > 211.5} { set k -1 }
    if {$::mg_df ne ""} { puts $::mg_df "[format %.2f $k] $a $::wp_last_value" }
    if {$a >= 0x3FE00 && $a < 0x40000} { incr ::mg_ls; return }
    if {$a < 0x7C000} return
    set b [expr {$a >= 0x7E000 ? 4 : 0}]
    set o [expr {$a & 0x1FFF}]
    set y [expr {(($o >> 7) * 8 - [debug read $::MG_R [expr {17 + $b}]] - 256 * ([debug read $::MG_R [expr {18 + $b}]] & 1)) & 511}]
    if {$y > 504} { set y [expr {$y - 512}] }
    if {$y <= 211} {
        set n "N [ch_wh]"
        mg_inc $n
        mg_min $n [expr {($y < 0 ? 0 : $y) - $k}]
        mg_hist $n [expr {int(floor((($y < 0 ? 0 : $y) - $k) / 8))}]
    }
    if {$y > 211 || $y > $k} return             ;# (a row under the window, or the beam not there yet)
    set x [expr {((($o & 127) >> 1) * 8 - ([debug read $::MG_R [expr {19 + $b}]] & 7) - 8 * [debug read $::MG_R [expr {20 + $b}]]) & 511}]
    if {$x < 256 || $x > 504} { incr ::mg_ln } else { incr ::mg_lx }
}

# --- registers of the picture written while it is drawn
proc mg_w3 {s} {
    if {$::ch_tv < 0 || !([debug read $::MG_R 8] & 0x80)} return
    set k [mg_k [machine_info time]]
    if {$k < 50} return
    set a "R [ch_wh] R$s [format %04X [reg PC]]"
    mg_inc $a
    mg_min $a [expr {$k - 50}]
    mg_max $a [expr {$k - 50}]
}

# --- the time that the game waits for the display
proc mg_i0 {} { set ::mg_ia [machine_info time] }
proc mg_i1 {} { if {$::mg_ia > 0} { set ::mg_id [expr {$::mg_id + [machine_info time] - $::mg_ia}]; set ::mg_ia -1 } }

# --- the sound
proc mg_mus {} {
    set t [machine_info time]
    set d [expr {($t - $::mg_mt) * 1000}]
    set ::mg_mt $t
    if {$d > 4000} return                       ;# (a passage's start-up)
    set a "M [ch_wh]"
    mg_inc $a
    mg_max $a $d
    mg_hist $a [expr {int($d) / 2}]
    if {$d > 25} { mg_put "MU [ch_wh] [peek $::rg_label(flow)] [peek $::rg_label(V9_HOLD)] [format %.1f $d]" }
}
proc mg_fq {} { mg_fxr; set ::mg_s0 [machine_info time]; set ::mg_sn 0; set ::mg_sq 1; set ::mg_sd $::sk_dn }
# a refill is over (the next one begins, or another effect): sample N plays at the restart + N x 2 lines and stays until the ring's place is written again, 32 samples (64 lines) later.
# Written after its turn began, the place still held the sample of 64 lines before; written more than 62 lines ahead, that old one had not been played to its end
proc mg_fxr {} {
    if {!$::mg_rn || ![info exists ::mg_ff]} return
    lassign $::mg_ra a t l
    mg_inc $a
    mg_min $a $l
    mg_hist $a [expr {int(floor($l))}]
    mg_min "$a e" [expr {62 - $::mg_rh}]
    if {$::mg_rl || $::mg_re} {
        if {$::mg_rl} { mg_inc "$a <" }
        if {$::mg_re} { mg_inc "$a >" }
        mg_inc "$a x" [expr {$::mg_rl + $::mg_re}]
        puts $::mg_fe "[format %.4f $t] FX [lrange $a 1 end] $::mg_rf late $::mg_rl [format %.1f [expr {$::mg_rl ? -$l : 0}]] early $::mg_re [format %.1f [expr {$::mg_re ? $::mg_rh - 62 : 0}]] of $::mg_rn phase [expr {$::sk_dn * 51 % 262}] line [format %.0f [mg_k $t]]"
    }
    mg_inc "$a n" $::mg_rn
    set ::mg_rn 0
}
proc mg_sw {} {
    set t [machine_info time]
    set new [expr {$t - $::mg_sl > 0.0004 && $::mg_sn}]
    set ::mg_sl $t
    set n $::mg_sn
    incr ::mg_sn
    if {$::mg_s0 < 0} return
    set d [expr {($::wp_last_address - $n) & 31}]                                      ;# (not the next place: the ring begun anew at the one that plays, msx/sound.asm pr_over, behind a
    if {$d} {                                                                          ;# refill that came 24 lines and more late; the measure goes on from there. At a start: it was held
        incr n $d                                                                      ;# back by so many samples, and nothing old is heard for it)
        incr ::mg_sn $d
        if {$n > $d} { mg_put "FX? [ch_wh] place [expr {$n & 31}], sample [expr {$n - $d}], $d skipped" }
    }
    set l [expr {($::mg_s0 + $n * $::MG_T - $t) / $::MG_T * 2}]                        ;# lines to its playing
    if {$new && $t - [lindex $::mg_ra 1] > 30 * 1365 / 21477270.0} {                   ;# (refills begin 50 lines apart: sooner, it is one that the V9990's interrupt cut in two)
        mg_fxr
        set ::mg_sq 0
        if {$::sk_dn != $::mg_sd || $::sk_dc >= 0} { set ::mg_s0 -1; return }          ;# (a frame of 313 lines is the drift's own: this effect is over for the measure)
        set ::mg_ra [list "F [ch_wh]" $t $l]
        set ::mg_rf [peek $::rg_label(flow)]
        set ::mg_rh -99
        set ::mg_rl 0
        set ::mg_re 0
    }
    if {$::mg_sq} return                        ;# (the first run comes before the volume)
    incr ::mg_rn
    if {$l < [lindex $::mg_ra 2]} { lset ::mg_ra 2 $l }                                ;# (the later half of one that a colour band cut in two is the latest)
    if {$l > $::mg_rh} { set ::mg_rh $l }
    if {$l < 0} { incr ::mg_rl } elseif {$l > 62} { incr ::mg_re }
    if {$d} {                                   ;# (the samples skipped were never written: the old ones played in their turn)
        incr ::mg_rl $d
        incr ::mg_rn $d
        if {$l - 2 * $d < [lindex $::mg_ra 2]} { lset ::mg_ra 2 [expr {$l - 2 * $d}] }
    }
}
proc mg_op {} {
    set p [expr {$::wp_last_address & 0xFF}]
    set v $::wp_last_value
    append [expr {$p == 0x7F && $::mg_wr == 6 ? {::mg_sm} : {::mg_so}}] [binary format cc $p $v]
    set t [machine_info time]
    set w [expr {$p < 0xC0 ? {wv} : {fm}}]
    set dat [expr {$p & 1}]
    if {$w eq "wv"} {
        if {!$dat} { set ::mg_wr $v } elseif {$::mg_wr == 6} { set ::mg_ot(wv) -1; return }       ;# (the memory's bytes have a pace of their own)
    }
    if {$::mg_ot($w) > 0} {
        set a "O $w [expr {$dat ? {dat} : {sel}}]"
        mg_inc $a
        mg_min $a [expr {($t - $::mg_ot($w)) * 1e6}]
    }
    set ::mg_ot($w) $t
}
proc mg_sec {} {
    after time 1 mg_sec
    set c ""
    foreach d $::mg_sdb { append c [debug read_block $d 0 [debug size $d]] }
    puts $::mg_fs "[format %.4f [machine_info time]] [format {%08X %08X %08X} [zlib crc32 $::mg_so] [zlib crc32 $c] [zlib crc32 $::mg_sm]]"
    set ::mg_so ""
    set ::mg_sm ""
}

# --- the program's place, each 10 microseconds
proc mg_pr0 {a b} { set ::mg_pf [open [file join $::mg_o [format prof.%07.3f $a]] w]; mg_pr1 $b }
proc mg_pr1 {b} {
    set t [machine_info time]
    if {$t >= $b} { close $::mg_pf; return }
    puts $::mg_pf "[format {%.5f %.1f %04X %04X} $t [mg_k $t] [reg PC] [reg SP]] [debug read {CPU regs} 27] [peek $::rg_label(sh_8)] [peek $::rg_label(sh_a)] [debug read ioports 0xFC]"
    after time 0.00001 "mg_pr1 $b"
}

# --- what the picture shows (at its first line)
proc mg_look {} {
    if {!([debug read $::MG_R 8] & 0x80) || ([debug read $::MG_R 6] & 0xC0)} return
    set v [debug read_block $::MG_V 0 0x80000]
    binary scan [debug read_block $::MG_R 0 28] cu* r
    set out {}
    foreach {base nt i} {0 0x7C000 17 0x40000 0x7E000 21} {
        set y [expr {[lindex $r $i] + 256 * ([lindex $r [expr {$i + 1}]] & 1)}]
        set x [expr {([lindex $r [expr {$i + 2}]] & 7) + 8 * [lindex $r [expr {$i + 3}]]}]
        array unset seen
        set s ""
        for {set a 0} {$a < 27} {incr a} {
            set row [expr {$nt + ((($y >> 3) + $a) & 63) * 128}]
            for {set b 0} {$b < 33} {incr b} {
                if {$b == 32 && !($x & 7)} break
                set c [expr {$row + ((($x >> 3) + $b) & 63) * 2}]
                set w [string range $v $c [expr {$c + 1}]]
                append s $w
                if {[info exists seen($w)]} continue
                set seen($w) 1
                binary scan $w su n
                set c [expr {$base + (($n & 0x1FFF) >> 5) * 1024 + ($n & 31) * 4}]
                for {set k 0} {$k < 1024} {incr k 128} { append s [string range $v [expr {$c + $k}] [expr {$c + $k + 3}]] }
            }
        }
        lappend out [format %08X [zlib crc32 $s]]
    }
    set s ""
    if {!([lindex $r 8] & 0x40)} {
        set pb [expr {([lindex $r 25] & 0x0E) << 14}]                                  ;# (P1: the sprites' patterns: 30000h by R#25 0Ch)
        for {set i 0x3FE00} {$i < 0x3FFF4} {incr i 4} {
            set o [string range $v $i [expr {$i + 3}]]
            binary scan $o cu4 e
            if {[lindex $e 3] & 0x10} continue
            append s $o
            set c [expr {$pb + ([lindex $e 1] >> 4) * 2048 + ([lindex $e 1] & 15) * 8}]
            for {set k 0} {$k < 2048} {incr k 128} { append s [string range $v [expr {$c + $k}] [expr {$c + $k + 7}]] }
        }
    }
    lappend out [format %08X [zlib crc32 $s]] [format %08X [zlib crc32 [debug read_block $::MG_P 0 256]]] [format %08X [zlib crc32 [binary format c* [lrange $r 6 25]]]]
    puts $::mg_fv "[format %.4f [machine_info time]] [ch_wh] [peek $::rg_label(flow)] $out"
}

# --- written down
proc mg_hs {a} {                                ;# a histogram's "bin:count ..."
    set l {}
    foreach {k v} [array get ::mg_h "$a,*"] { lappend l [list [lindex [split $k ,] end] $v] }
    set o {}
    foreach e [lsort -integer -index 0 $l] { lappend o [join $e :] }
    return $o
}
proc mg_g {arr k {d 0}} { if {[info exists ::mg_${arr}($k)]} { return [set ::mg_${arr}($k)] }; return $d }
proc mg_dump {} {
    foreach f {mg_ff mg_fe mg_fs mg_fv} { flush [set ::$f] }
    set f [open [file join $::mg_o margin.sites] w]
    foreach a [lsort [array names ::mg_n]] {
        if {[string index $a end] in {< > x n}} continue
        switch [string index $a 0] {
            W { puts $f "$a : $::mg_n($a) [format {%.0f %.0f} $::mg_lo($a) $::mg_hi($a)] [mg_g n "$a <"] [mg_g n "$a >"]  [mg_hs $a]" }
            R { puts $f "$a : $::mg_n($a) [format {%.1f %.1f} $::mg_lo($a) $::mg_hi($a)]" }
            O { puts $f "$a : $::mg_n($a) [format %.2f $::mg_lo($a)]" }
            N { puts $f "$a : $::mg_n($a) [format %.1f $::mg_lo($a)]  [mg_hs $a]" }
            S - V - I { puts $f "$a : $::mg_n($a) [format %.1f $::mg_hi($a)]  [mg_hs $a]" }
            M { puts $f "$a : $::mg_n($a) [format %.1f $::mg_hi($a)]  [mg_hs $a]" }
            E { puts $f "$a : $::mg_n($a)" }
            F { puts $f "$a : $::mg_n($a) [format {%.1f %.1f} $::mg_lo($a) [mg_g lo "$a e" 99]]  [mg_g n "$a <"] [mg_g n "$a >"] [mg_g n "$a x"] [mg_g n "$a n"]  [mg_hs $a]" }
        }
    }
    close $f
}
proc mg_again {} { after time 20 mg_again; mg_dump }
proc mg_off {} {
    if {![info exists ::mg_ff]} return
    catch mg_flush
    catch mg_fxr
    if {$::mg_wav} { catch { record stop } }
    mg_dump
    foreach f {mg_ff mg_fe mg_fs mg_fv} { catch { close [set ::$f] } }
    unset ::mg_ff
}
proc mg_on {o} {
    set ::mg_o $o
    if {[info exists ::mg_ff]} { foreach v {mg_ff mg_fe mg_fs mg_fv} { catch { close [set ::$v] } } }     ;# (a run cut short. Closed ones are left alone: Tcl gives their names again, to chip.tcl's)
    foreach {v f} {mg_ff margin.fr mg_fe margin.ev mg_fs margin.snd mg_fv margin.see} {
        set ::$v [open [file join $o $f] w]
        fconfigure [set ::$v] -buffersize 65536
    }
    foreach a {mg_h mg_lo mg_hi mg_n mg_ot} { array unset ::$a }
    foreach {n v} {mg_t -1 mg_w "" mg_kv 0 mg_rdy 0 mg_ke -1 mg_p0 -1 mg_p1 -1 mg_np 0 mg_ls 0 mg_ln 0 mg_lx 0 mg_his {} mg_hl -1 mg_ha 0 mg_hk 0 mg_l0 - mg_lm - mg_busy 0 mg_wl "" mg_sf 0
        mg_ia -1 mg_id 0.0 mg_mt -9 mg_s0 -1 mg_sn 0 mg_sq 1 mg_sl 0 mg_sd 0 mg_so "" mg_sm "" mg_wr 0 mg_df "" mg_rn 0 mg_ra {"" 0 0} mg_rf 0 mg_rh -99 mg_rl 0 mg_re 0 mg_ic 0 mg_va -1 mg_vc 0} { set ::$n $v }
    array set ::mg_ot {fm -1 wv -1}
    # chip.tcl's procedures (sourced anew by each run) with these looks before them
    foreach p {ch_w1 ch_w6 ch_w3 ch_shown} { catch { rename ${p}_mg {} }; rename $p ${p}_mg }
    proc ch_w1 {} { mg_w1; ch_w1_mg }
    proc ch_w6 {} { mg_w6; ch_w6_mg }
    proc ch_w3 {} { if {$::ch_sel in {8 13 15 17 19 21 23}} { mg_w3 $::ch_sel }; ch_w3_mg }
    proc ch_shown {} { ch_shown_mg; if {[peek $::rg_label(st_map)] != 255} mg_done }
    if {[string first mg_off [info body ::bn_done]] < 0} { proc ::bn_done {} "mg_off\n[info body ::bn_done]" }
    # the shooting range's picture: its count of pictures shown (msx/v9k/v9bonus.asm b9v7, in RAM from B9R_AT)
    debug set_bp [expr {$::bl9(b9v7) - $::bl9(b9r_rom) + $::bl9(B9R_AT)}] "\[peek $::rg_label(st_map)\] == 255" mg_done
    debug set_watchpoint write_mem $::rg_label(V9_BUSY) {!$::wp_last_value && $::mg_busy} mg_wend
    debug set_watchpoint write_mem $::bl9(b9_busy) "!\$::wp_last_value && \$::mg_busy && \[peek $::rg_label(st_map)\] == 255" mg_wend
    debug set_bp $::rg_label(main) {} mg_i0
    debug set_bp $::rg_label(cad_set) {} mg_i1
    bn_labels 31
    set ::mg_b0 $::bl31(bw_run)
    set ::mg_b1 $::bl31(v9_irq)
    set ::mg_q0 $::bl31(swap)
    set ::mg_q1 $::bl31(bandw)
    debug set_bp $::bl31(vqt2) {} mg_sat
    debug set_bp $::rg_label(pcm_vbl_go) {} mg_v0
    debug set_bp [expr {$::rg_label(pcm_vbl_go) + 8}] {} mg_v1      ;# (its jr pcm_back)
    debug set_bp $::bl31(v9_pic) {[machine_info time] > 9} mg_i0
    debug set_bp $::bl31(vp1) {[machine_info time] > 9} mg_i1
    debug set_bp $::sk_sn(x_snd_tick) "\[peek $::rg_label(sh_8)\] == $::rg_label(SND_BANK)" mg_mus
    foreach n {ps_ref60 ps_refill} {            ;# (the first of them that the build has: ps_ref60 is the shorter way of the later builds, which ps_refill falls into. No other bank
        if {[info exists ::sk_sn($n)]} { debug set_bp $::sk_sn($n) {} { mg_inc "E [ch_wh]" }; break }        ;# has code there, and the line interrupts map this one behind sh_8's back)
    }
    debug set_watchpoint write_mem {0x9884 0x9885} "\[peek $::rg_label(st_map)\] || 1" mg_fq
    debug set_watchpoint write_mem {0x9840 0x985F} {} mg_sw
    if {$::sk_opl} {
        debug set_watchpoint write_io {0xC4 0xC7} {} mg_op
        debug set_watchpoint write_io {0x7E 0x7F} {} mg_op
    }
    set ::mg_sdb {}
    foreach d [debug list] { if {$d eq "PSG regs" || ([string match "*SCC*" $d] && [debug size $d] == 256)} { lappend ::mg_sdb $d } }
    foreach p $::mg_prof { after time [lindex $p 0] "mg_pr0 $p" }
    if {$::mg_wav} { set ::mute off; set ::master_volume 75; after time 0.5 { record start -audioonly -stereo [file join $::mg_o sound.wav] } }
    after time 1.01 mg_sec
    after time 20 mg_again
}
