# tools/probe/pr4run.tcl: PR4's openMSX checks of the probe ROM (msx/probe4/). Each set-up on a new machine (the ROM in
# slot 1, the extensions inserted, then a reset), the throttle off: at 22 s of emulated time the V9958's VRAM (the
# summary) and the probe's variables (E000h-E3FFh) into OUT/NAME.vram and NAME.vars; then, with a V9990, eleven V9990
# dumps 2.5 s apart (OUT/NAME_tN.v9vram, .v9regs, .v9pal, .v9 with the picture's number, E00Bh) for
# tools/v9990screen.py; done.txt at the end. openMSX models no bus collisions or V9990 waits: these runs check the
# probe's own logic only.
# Use: source this file, then `pr4_go OUT ROM`; then python3 tools/probe/pr1render.py OUT (the summaries, the codes).
proc pr4_save {name data} {
	set f [open [file join $::pr4_out $name] w]
	fconfigure $f -translation binary
	puts -nonewline $f $data
	close $f
}
proc pr4_bytes {debuggable start n} {
	binary scan [debug read_block $debuggable $start $n] cu* out
	return $out
}
proc pr4_go {out rom} {
	set ::pr4_out $out
	set ::pr4_rom $rom
	set ::pr4_jobs [list \
		[list full Panasonic_FS-A1GT {gfx9000 moonsound} 1] \
		[list gfx Panasonic_FS-A1GT {gfx9000} 1] \
		[list none Panasonic_FS-A1GT {} 0] \
		[list st Panasonic_FS-A1ST {gfx9000} 1]]
	pr4_next
}
proc pr4_next {} {
	if {[llength $::pr4_jobs] == 0} {
		pr4_save done.txt "done\n"
		return
	}
	set job [lindex $::pr4_jobs 0]
	set ::pr4_jobs [lrange $::pr4_jobs 1 end]
	set ::pr4_name [lindex $job 0]
	set ::pr4_v9 [lindex $job 3]
	machine [lindex $job 1]
	foreach e [lindex $job 2] { ext $e }
	carta $::pr4_rom
	reset
	set ::throttle off
	set ::pr4_n 0
	after time 22 pr4_dump
}
proc pr4_dump {} {
	pr4_save $::pr4_name.vram [debug read_block VRAM 0 0x2000]
	pr4_save $::pr4_name.vars [debug read_block memory 0xE000 0x400]
	if {$::pr4_v9} {
		after time 1 pr4_v9
	} else {
		after realtime 0.3 pr4_next
	}
}
proc pr4_v9 {} {
	set p $::pr4_name\_t$::pr4_n
	pr4_save $p.v9vram [debug read_block {Sunrise GFX9000 VRAM} 0 0x80000]
	pr4_save $p.v9regs "[pr4_bytes {Sunrise GFX9000 regs} 0 64]\n"
	pr4_save $p.v9pal "[pr4_bytes {Sunrise GFX9000 palette} 0 256]\n"
	pr4_save $p.v9 "time [format %.6f [machine_info time]] frame - tick - pic [debug read memory 0xE00B]\n"
	incr ::pr4_n
	if {$::pr4_n < 11} {
		after time 2.5 pr4_v9
	} else {
		pr4_save $::pr4_name\_end.vars [debug read_block memory 0xE000 0x400]
		after realtime 0.3 pr4_next
	}
}
