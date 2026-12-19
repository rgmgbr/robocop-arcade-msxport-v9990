# tools/v9k/jy4/burst.tcl (jy4, 2026-12-18): every V9990 frame of a stretch of time as the screen shows it, for
# tools/v9k/jy4/fastp1.py. Sourced in a run of tools/v9k/bn2/bn2.tcl.
#   jb_go NAME T N      from the first frame after the time T on, N frames into OUT/NAME.jyb
#   jb_now NAME N       the same from now on (a breakpoint's command)
# A record: a letter, the time (double), the line (int), the length (int), the bytes. "V": the V9990's memory, zlib, at the
# frame's first line and again at its last one (length 0: the same as the record before): what a line shows lies between the
# two; "R": R#0-R#63 and the palette's 256 bytes, at the first line and at each line they are no longer the ones before;
# "M": C000h-FFFFh and page 0's 16 KB at the first line when ::jb_ram is 1.
set ::jb_ram 0
set ::jb_keep 0                ;# (tools/v9k/jy4/j4run.tcl: single frames into one file)
set ::jb_on 0
set ::JB_LN [expr {1368.0 / 21477270.0}]
# ::jb_in N: (nf4) so many seconds into each line it is read: a line begins with its blank (9.3 us in openMSX, 10.8 on the chip), in which the
# bands write their colours; the default 0 reads them amid those writes. 0.0000085: at the blank's end, what the line then shows
if {![info exists ::jb_in]} { set ::jb_in 0 }
proc jb_go {name t n} { after time [expr {$t - [machine_info time]}] [list jb_now $name $n] }
proc jb_now {name n} {
    if {$::jb_on} return
    set ::jb_on 1
    set ::jb_n $n
    set ::jb_i 0
    set ::jb_vr 0
    set ::jb_crc -1
    set ::jb_last ""
    set ::jb_f [open [file join $::bn_o $name.jyb] w]
    fconfigure $::jb_f -translation binary -buffering full -buffersize 262144
    set ::jb_cond [debug set_condition 1 jb_wait]
}
proc jb_wait {} {
    set vr [expr {[debug read ioports 0x65] & 0x40}]
    if {$::jb_vr && !$vr} {
        debug remove_condition $::jb_cond
        set ::jb_t0 [machine_info time]
        jb_first
        return
    }
    set ::jb_vr $vr
}
proc jb_put {k line data} {
    puts -nonewline $::jb_f [binary format a1dii $k [machine_info time] $line [string length $data]]
    puts -nonewline $::jb_f $data
}
proc jb_vram {line} {
    set v [debug read_block {Sunrise GFX9000 VRAM} 0 0x80000]
    set c [zlib crc32 $v]
    if {$c == $::jb_crc} { jb_put V $line "" } else { jb_put V $line [zlib compress $v 1] }
    set ::jb_crc $c
}
proc jb_regs {line} {
    set r [debug read_block {Sunrise GFX9000 regs} 0 64][debug read_block {Sunrise GFX9000 palette} 0 256]
    if {$r ne $::jb_last} { jb_put R $line $r; set ::jb_last $r }
}
proc jb_at {line cmd} {
    set t [expr {$::jb_t0 + ($::jb_i * 262 + $line) * $::JB_LN + $::jb_in - [machine_info time]}]
    after time [expr {$t > 0 ? $t : 0}] $cmd
}
proc jb_first {} {
    set ::jb_last ""
    jb_regs 0
    jb_vram 0
    if {$::jb_ram} { jb_put M 0 [zlib compress "[debug read_block memory 0 0x4000][debug read_block memory 0xC000 0x4000]" 1] }
    for {set y 1} {$y < 212} {incr y} { jb_at $y [list jb_regs $y] }
    jb_at 211.7 jb_end
}
proc jb_end {} {
    jb_vram 211
    incr ::jb_i
    if {$::jb_i < $::jb_n} { jb_at 0.02 jb_first; return }
    if {$::jb_keep} { set ::jb_on 0; return }
    close $::jb_f
    set ::jb_on 0
}
