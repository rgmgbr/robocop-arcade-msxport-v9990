# tools/probe/pr1run.tcl: PR1's openMSX checks of the probe ROM (msx/probe/). Each set-up on a new Panasonic FS-A1GT
# (the ROM in slot 1, the extensions inserted, then a reset), 70 s of emulated time with the throttle off, then the
# V9958's VRAM (the summary screen) and the probe's variables (E000h-E3FFh) into OUT: NAME.vram, NAME.vars; done.txt
# at the end. Use: source this file, then `pr1_go OUT ROM`; then python3 tools/probe/pr1render.py OUT.
proc pr1_save {name data} {
	set f [open [file join $::pr1_out $name] w]
	fconfigure $f -translation binary
	puts -nonewline $f $data
	close $f
}
proc pr1_go {out rom} {
	set ::pr1_out $out
	set ::pr1_rom $rom
	set ::pr1_jobs [list [list full {gfx9000 moonsound}] [list alone {}] [list gfx {gfx9000}]]
	set ::throttle off
	pr1_next
}
proc pr1_next {} {
	if {[llength $::pr1_jobs] == 0} {
		pr1_save done.txt "done\n"
		return
	}
	set job [lindex $::pr1_jobs 0]
	set ::pr1_jobs [lrange $::pr1_jobs 1 end]
	set ::pr1_name [lindex $job 0]
	machine Panasonic_FS-A1GT
	foreach e [lindex $job 1] { ext $e }
	carta $::pr1_rom
	reset
	set ::throttle off
	after time 70 pr1_dump
}
proc pr1_dump {} {
	pr1_save $::pr1_name.vram [debug read_block VRAM 0 0x2000]
	pr1_save $::pr1_name.vars [debug read_block memory 0xE000 0x400]
	after realtime 0.3 pr1_next
}
