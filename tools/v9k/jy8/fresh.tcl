# tools/v9k/jy8/fresh.tcl (jy8, 2026-12-18): the whole memory at every round's first tick, for tools/v9k/jy8/j8fresh.py: a round begun after another
# game, after a game over or after the machine's reset must find what it finds on a machine just powered. A part of a ::bn_hook of
# tools/v9k/bn2/bn2.tcl. Writes OUT/first_K_rR.bin.z (K from 1, R the round): zlib of the mapper's RAM (the whole chip), the V9990's 512 KB, its
# 64 registers, its palette (256), page 1's RAM copy as the CPU sees it (16 KB), the V9958's palette (32) and registers (64); and
# OUT/first_K_rR.snd.txt: the sound chips' registers (the PSG, the SCC, an OPL4's two parts), a line each.
set ::j8f_k 0
set ::j8f_new 1
set ::j8f_ram ""
foreach d [debug list] { if {$::j8f_ram eq "" && [string match -nocase "*main ram*" $d] && [debug size $d] >= 0x40000} { set ::j8f_ram $d } }
proc j8f_dump {} {
    incr ::j8f_k
    set n "first_${::j8f_k}_r[peek $::rg_label(st_round)]"
    set d [debug read_block $::j8f_ram 0 [debug size $::j8f_ram]]
    append d [debug read_block {Sunrise GFX9000 VRAM} 0 0x80000] [debug read_block {Sunrise GFX9000 regs} 0 64] [debug read_block {Sunrise GFX9000 palette} 0 256]
    append d [debug read_block memory 0x4000 0x4000] [debug read_block {VDP palette} 0 32] [debug read_block {VDP regs} 0 64]
    set f [open [file join $::bn_o $n.bin.z] w]
    fconfigure $f -translation binary
    puts -nonewline $f [zlib compress $d 1]
    close $f
    set f [open [file join $::bn_o $n.snd.txt] w]
    foreach d [debug list] {
        if {[regexp -nocase {psg regs|scc|moonsound.*reg} $d] && [debug size $d] <= 1024} { puts $f "$d: [rg_bytes $d 0 [debug size $d]]" }
    }
    close $f
    bn_log "$n ram [debug size $::j8f_ram] map [peek $::rg_label(st_map)] lives [peek $::rg_label(lives)]"
}
debug set_bp $::rg_label(restart) {} {set ::j8f_new 1}
debug set_bp $::rg_label(tk_go) {} {if {$::j8f_new && [peek $::rg_label(st_map)]} { set ::j8f_new 0; j8f_dump }}
