# tools/v9k/jy4/phase.tcl (jy4, 2026-12-18): the time of each part of map 4's pictures. Part of a ::bn_hook of tools/v9k/bn2/bn2.tcl.
# OUT/phase.txt, a line a picture: its number, its start (s), the camera's x, the entries, 0, the clock's ticks so far, then "PART us" for
# each part in turn (msx/v9k/v9r4.asm m4_pic's calls): wait (the last picture not shown yet), cam (the camera, the scene, the columns),
# hud, walk, l4, shots, bul, robo, gren (list 3), two, one, sol (to the picture's end: the last copies' end too). Interrupts included.
bn_labels 35
set ::ph_f [open [file join $::bn_o phase.txt] w]
set ::ph_on 0
set ::ph_set 0
proc ph_lab {n} { set ::bl35($n) }
proc ph_call {name} {            ;# the address of m4_pic's call of NAME
    set a [ph_lab m4_pic]
    set d [debug read_block memory $a 0xB0]
    set t [ph_lab $name]
    set i [string first [binary format cs 0xCD $t] $d]
    if {$i < 0} { error "phase.tcl: no call of $name" }
    expr {$a + $i}
}
proc ph_mark {name} {
    if {!$::ph_on} return
    set t [machine_info time]
    append ::ph_l [format " %s %.0f" $::ph_p [expr {($t - $::ph_t) * 1e6}]]
    set ::ph_p $name
    set ::ph_t $t
}
proc ph_begin {} {
    if {!$::ph_set} {
        set ::ph_set 1
        debug set_bp [ph_lab m4p1] {} {ph_mark cam}
        debug set_bp [ph_lab m4_hudc] {} {ph_mark hud}
        foreach {n p} {m4_wpx walk m4_l4 l4 X31_obj_shots shots m4_bul bul m4_gren gren m4_two two m4_one one} {
            debug set_bp [ph_call $n] {} [list ph_mark $p]
        }
        debug set_bp [expr {[ph_call m4_bul] + 9}] {} {ph_mark robo}
        debug set_bp [expr {[ph_call m4_f35] - 3}] {} {ph_mark sol}
    }
    set ::ph_on 1
    set ::ph_l ""
    set ::ph_p wait
    set ::ph_t0 [machine_info time]
    set ::ph_t $::ph_t0
}
proc ph_end {} {
    ph_mark end
    set ::ph_on 0
    puts $::ph_f "[expr {[peek 0x3902] + 256 * [peek 0x3903]}] [format %.4f $::ph_t0] [expr {[peek $::rg_label(cam_x)] + 256 * [peek [expr {$::rg_label(cam_x) + 1}]]}] [peek $::bl35(X31_nsat)] 0 [expr {[peek $::rg_label(vbl_count)]}]$::ph_l"
}
debug set_bp [ph_lab m4_pic] "\[peek $::rg_label(st_map)\] == 4" ph_begin
debug set_watchpoint write_mem 0x3900 {$::ph_on && $::wp_last_value == 1} ph_end
catch {rename bn_done_ph {}}
rename bn_done bn_done_ph
proc bn_done {} { set ::ph_on 0; if {[info exists ::ph_f]} { close $::ph_f; unset ::ph_f }; bn_done_ph }
