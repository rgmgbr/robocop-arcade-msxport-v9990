# tools/v9k/nf0/tailrun.tcl (nf0, 2026-12-19): round 4's loader watched, stream by stream: what each left in the turbo R's RAM and how
# long it took. A ::bn_hook of tools/v9k/bn2/bn2.tcl, for the tails' lab build (tools/v9k/nf0/taillab.py: every stream from the ends of the effects' banks)
# and for any other (round 4's eleven streams from their own banks), so that both can be timed.
# Before it:
#   set ::tl_want {...}    the lab's nf0lab.tcl: {name segment bytes crc packed} in the loader's order; for another build the last
#                          eleven of them (round 4's own) are taken
#   set ::tl_fx 1          (optional) effects asked for while the streams are unpacked, one every 0.1 s, every number of the table in turn
#                          (msx/isr.asm sfx's ring), so that the sound's interrupt maps its banks all the time
# Writes OUT/tails.txt: "S k name T0 T1 ms TURNS seg bytes crc OK|BAD" for each stream (ms: from its call to its return; TURNS: the times
# the thread gave the CPU back meanwhile), then "SUM ms ..." when the loader ends.
array unset ::tl_l
set f [open $::bn_n.far35.labels r]
foreach line [split [read $f] "\n"] {
    if {[regexp {^(\w+):\s+equ\s+\$([0-9a-fA-F]+)} $line -> n h]} { set ::tl_l($n) [expr {"0x$h"}] }
}
close $f
if {![info exists ::tl_fx]} { set ::tl_fx 0 }
set ::tl_lab [info exists ::tl_l(ldt_tab)]
set ::tl_t [expr {$::tl_lab ? $::tl_l(ldt_tab) : $::tl_l(ldm1)}]
set ::tl_s [expr {$::tl_lab ? $::tl_l(ldt_s) : $::tl_l(ldz_s)}]
if {!$::tl_lab} { set ::tl_want [lrange $::tl_want end-10 end] }
set ::tl_k 0
set ::tl_turns 0
set ::tl_bad 0
set ::tl_sum 0.0
set ::tl_f [open [file join $::bn_o tails.txt] w]
proc tl_here {} { expr {[debug read ioports 0xFC] % 16 == 8 && [peek $::tl_t] == 0xC5 && [peek [expr {$::tl_t + 20}]] == 0xCD} }
proc tl_in {} { set ::tl_t0 [machine_info time]; set ::tl_turns 0 }
proc tl_out {} {
    set t [machine_info time]
    lassign [lindex $::tl_want $::tl_k] name seg n crc packed
    set s [peek [expr {$::tl_s + 1}]]
    set c [format %08x [expr {[zlib crc32 [debug read_block "Main RAM" [expr {$s * 16384 + 0x80}] $n]] & 0xFFFFFFFF}]]
    set ok [expr {$s == $seg && $c eq $crc}]
    if {!$ok} { incr ::tl_bad }
    set ms [expr {($t - $::tl_t0) * 1000}]
    set ::tl_sum [expr {$::tl_sum + $ms}]
    puts $::tl_f [format "S %d %s %.6f %.6f %.3f %d %d %d %s %s packed %d" $::tl_k $name $::tl_t0 $t $ms $::tl_turns $s $n $c [expr {$ok ? "OK" : "BAD"}] $packed]
    incr ::tl_k
    if {$::tl_k == [llength $::tl_want]} {
        puts $::tl_f [format "SUM %.3f ms, %d streams, %d bad, effects asked %d" $::tl_sum $::tl_k $::tl_bad [expr {[info exists ::tl_fn] ? $::tl_fn : 0}]]
        set ::tl_k 0
        set ::tl_sum 0.0
    }
    flush $::tl_f
}
proc tl_turn {} { incr ::tl_turns }
debug set_bp [expr {$::tl_t + 20}] {[tl_here]} tl_in
debug set_bp [expr {$::tl_t + 23}] {[tl_here]} tl_out
debug set_bp $::tl_l(ldy1) {[tl_here]} tl_turn
set ::tl_fn 0
proc tl_effects {} {
    after time 0.1 tl_effects
    if {![tl_here] || [peek $::tl_l(ld_done)]} return
    set q [peek $::rg_label(sfx_qt)]
    if {(($q + 1) & 7) == [peek $::rg_label(sfx_qh)]} return
    poke [expr {$::rg_label(sfx_qb) + $q}] [expr {2 + $::tl_fn % 0x4E}]
    poke $::rg_label(sfx_qt) [expr {($q + 1) & 7}]
    incr ::tl_fn
}
if {$::tl_fx} { after time 1 tl_effects }
