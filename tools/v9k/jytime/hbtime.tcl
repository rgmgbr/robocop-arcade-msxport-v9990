# tools/v9k/jytime/hbtime.tcl (jytime, 2026-12-19): the time of hud_build's stretch hb_r0 to hb_r1 (msx/v9k/v9hud.asm), in R800 cycles.
# Rounds 1 and 2 are closed: map 2's crowd gate decides once a picture, so a stretch that takes a cycle more or less plays another
# course (tools/v9k/jy5/r12run.tcl tells). A ::bn_hook of tools/v9k/bn2/bn2.tcl. Before it: ::ht_a and ::ht_b, the two addresses (the
# same in a build from before the change: nothing moved), ::ht_n the samples of each case (60).
# The cases by turns, set at hb_r0 itself: the weapon's count ("Full", 25h) and the clock (1:23, 0:15).
# Writes OUT/ht.txt: "CASE cycles: how many times", then ends.
if {![info exists ::ht_n]} { set ::ht_n 60 }
set ::ht_t -1
set ::ht_k 0
array unset ::ht_c
proc ht_in {} {
    if {[peek $::ht_a] != 0x3A || [peek16 [expr {$::ht_a + 1}]] != $::rg_label(wp_ammo)} return
    set i [expr {$::ht_k % 4}]
    incr ::ht_k
    poke $::rg_label(wp_ammo) [expr {$i & 1 ? 0x25 : 0x80}]
    poke $::rg_label(t_min) [expr {$i & 2 ? 0 : 1}]
    poke $::rg_label(t_sec) [expr {$i & 2 ? 0x15 : 0x23}]
    set ::ht_case "[expr {$i & 1 ? "digits" : "Full"}] [expr {$i & 2 ? "red" : "yellow"}]"
    set ::ht_t [machine_info time]
}
proc ht_out {} {
    if {$::ht_t < 0} return
    set c [format "%s %.2f" $::ht_case [expr {([machine_info time] - $::ht_t) * 7159090.9}]]
    set ::ht_t -1
    incr ::ht_c($c)
    if {$::ht_k >= 4 * $::ht_n} {
        set f [open [file join $::bn_o ht.txt] w]
        foreach k [lsort [array names ::ht_c]] { puts $f "$k: $::ht_c($k)" }
        close $f
        set ::ht_k -100000
        after time 0.1 bn_done
    }
}
debug set_bp $::ht_a {} ht_in
debug set_bp $::ht_b {} ht_out
