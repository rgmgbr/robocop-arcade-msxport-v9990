# tools/probe/pr3run.tcl: PR3's openMSX checks of the probe ROM (msx/probe3/). Each set-up on a new Panasonic FS-A1GT
# (the ROM in slot 1, the extensions inserted, then a reset), the throttle off: at 14 s of emulated time the V9958's VRAM
# (the summary) and the probe's variables (E000h-E3FFh) into OUT/NAME.vram and NAME.vars; then four V9990 dumps 2.5 s
# apart (OUT/NAME_tN.v9vram, .v9regs, .v9pal, .v9 with T3's picture number, E00Dh) for tools/v9990screen.py; done.txt
# at the end. openMSX models no bus collisions: these runs check the probe's own logic only.
# Use: source this file, then `pr3_go OUT ROM`; then python3 tools/probe/pr1render.py OUT (the summaries, the codes).
proc pr3_save {name data} {
	set f [open [file join $::pr3_out $name] w]
	fconfigure $f -translation binary
	puts -nonewline $f $data
	close $f
}
proc pr3_bytes {debuggable start n} {
	binary scan [debug read_block $debuggable $start $n] cu* out
	return $out
}
proc pr3_go {out rom} {
	set ::pr3_out $out
	set ::pr3_rom $rom
	set ::pr3_jobs [list [list full {gfx9000 moonsound}] [list gfx {gfx9000}]]
	pr3_next
}
proc pr3_next {} {
	if {[llength $::pr3_jobs] == 0} {
		pr3_save done.txt "done\n"
		return
	}
	set job [lindex $::pr3_jobs 0]
	set ::pr3_jobs [lrange $::pr3_jobs 1 end]
	set ::pr3_name [lindex $job 0]
	machine Panasonic_FS-A1GT
	foreach e [lindex $job 1] { ext $e }
	carta $::pr3_rom
	reset
	set ::throttle off
	set ::pr3_n 0
	after time 14 pr3_dump
}
proc pr3_dump {} {
	pr3_save $::pr3_name.vram [debug read_block VRAM 0 0x2000]
	pr3_save $::pr3_name.vars [debug read_block memory 0xE000 0x400]
	after time 1 pr3_v9
}
proc pr3_v9 {} {
	set p $::pr3_name\_t$::pr3_n
	pr3_save $p.v9vram [debug read_block {Sunrise GFX9000 VRAM} 0 0x80000]
	pr3_save $p.v9regs "[pr3_bytes {Sunrise GFX9000 regs} 0 64]\n"
	pr3_save $p.v9pal "[pr3_bytes {Sunrise GFX9000 palette} 0 256]\n"
	pr3_save $p.v9 "time [format %.6f [machine_info time]] frame - tick - pic [debug read memory 0xE00D]\n"
	incr ::pr3_n
	if {$::pr3_n < 4} {
		after time 2.5 pr3_v9
	} else {
		after realtime 0.3 pr3_next
	}
}
