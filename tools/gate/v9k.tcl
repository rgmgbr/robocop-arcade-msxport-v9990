# tools/gate/v9k.tcl: the V9990 bench's runs (K0, 2026-11-30), sourced by gate.tcl. README, "The V9990 edition's
# machines" and "The V9990 bench".
#
# The edition's machines (GT_V9): a tag letter, the machine (tools/openmsx_game.tcl rg_fresh: MACHINE+EXTENSION),
# the bench's seed. Every run is a freshly powered machine with random main RAM and random V9990 VRAM and palette
# (rg_ram_random, rg_v9_random), the ROM in slot 1 (carta) as a Konami SCC ROM, the GFX9000 at I/O 60h-6Fh.
set ::GT_V9 {
    v Panasonic_FS-A1GT+gfx9000 41
    w Panasonic_FS-A1ST+gfx9000 42
}
set ::V9_END 40
# (D1, 2026-12-01) the disk-first set-up's turbo R form (upstream's set-up d, GT_DISK, M1F500b): the DDX 3.0 disk
# interface in slot 1 and the ROM in slot 2 (tools/openmsx_game.tcl rg_fresh_go's +@EXT), with the gfx9000 and the
# moonsound: the BIOS starts the disk ROM before the game (it hooks H.TIMI and writes the game's 6000h bank register,
# 711Ch, looking for RAM). A MACHINE for tools/v9k/v9run.tcl v9r_go, tools/v9k/v9quiet.tcl vq_go and the edition's
# idle check; tools/v9k/startup.tcl runs it with the slot expander, the MegaFlashROM SCC+ SD and the plain set-up
# (README, "The V9990 edition's start-up"). Its game starts GT_V9D_DT s later than on the plain FS-A1GT (D1: init at
# 9.127 s against 4.911 s): a job at fixed seconds adds it, as upstream's GT_DT_D.
set ::GT_V9D {d Panasonic_FS-A1GT+gfx9000+moonsound+@DDX_3.0 43}
set ::GT_V9D_DT 4.216

# v9_go ROM MACHINE TAG SEED: the bench's test ROM (msx/v9k/v9test.asm; ROMS/game_ROM.rom with game_ROM.labels and
# game_ROM.frames: `make v9k`) on MACHINE. At each frame listed in game_ROM.frames (the ROM's own count v9_frame,
# at its label v9_pic, in the V9990's vertical blank) rg_dump9 into OUT/dumps/TAG_fNNNN (its tick: the scene,
# v9_scene). At the end (the ROM's v9_done, or V9_END emulated seconds): OUT/TAG_slotmap.txt (openMSX's slotmap and
# iomap: which slot and which ports each device takes) and OUT/TAG_v9res.txt (GETCPU and the timer's counts).
# A queue job: {v9 ROM MACHINE TAG SEED}; the list: gt_jobs v9k ROM.
proc v9_go {rom machine tag seed} {
    gt_clean
    set ::gt_faults {}
    set ::gt_tag $tag
    set ::gt_done 0
    set ::gt_res ""
    array unset ::rg_label
    rg_labels [file join $::GT_ROMS game_$rom.labels]
    foreach n {v9_pic v9_frame v9_scene v9_done v9_cpu v9_res} {
        if {![info exists ::rg_label($n)]} { error "v9k: game_$rom.labels has no $n" }
    }
    set f [open [file join $::GT_ROMS game_$rom.frames]]
    set ::v9_want [string trim [read $f]]
    close $f
    set ::v9_got {}
    file mkdir [file join $::GT_OUT dumps]
    rg_fresh $machine [file join $::GT_ROMS game_$rom.rom] [list v9_run $seed]
}
proc v9_run {seed} {
    rg_ram_random $seed
    set ::v9_bp [debug set_bp $::rg_label(v9_pic) {} v9_hit]
    # K3b: a ROM with the HUD's palette swaps (labels swap, v9_swe, hud_sn, int_entry): each wanted frame's swap starts
    # and ends, the interrupts' entries (int_entry: 0038h) and the palette after each swap (TAG_fNNNN_sN.v9pal), with their times
    set ::v9_sw {}
    set ::v9_swbp {}
    if {[info exists ::rg_label(v9_swe)]} {
        lappend ::v9_swbp [debug set_bp $::rg_label(swap) {} {v9_swhit a}] [debug set_bp $::rg_label(v9_swe) {} {v9_swhit e}] \
            [debug set_bp $::rg_label(int_entry) {} {v9_swhit i}]
    }
    after time $::V9_END v9_end
}
proc v9_swhit {k} {
    set f [peek16 $::rg_label(v9_frame)]
    if {$f ni $::v9_want} return
    set n [peek $::rg_label(hud_sn)]
    lappend ::v9_sw "$f $k [format %.9f [machine_info time]] $n"
    if {$k eq "e"} {
        set h [open [file join $::GT_OUT dumps [format %s_f%04d_s%d.v9pal $::gt_tag $f $n]] w]
        puts $h [rg_bytes {Sunrise GFX9000 palette} 0 256]
        close $h
    }
}
proc v9_hit {} {
    set f [peek16 $::rg_label(v9_frame)]
    set s [peek $::rg_label(v9_scene)]
    if {[info exists ::rg_label(v9_swe)] && $f in $::v9_want} { lappend ::v9_sw "$f p [format %.9f [machine_info time]] -" }
    if {$f in $::v9_want && $f ni $::v9_got && $s >= 1 && $s <= 3} {
        rg_dump9 [file join $::GT_OUT dumps [format %s_f%04d $::gt_tag $f]] $f $s
        lappend ::v9_got $f
    }
    if {[llength $::v9_got] == [llength $::v9_want] && [peek $::rg_label(v9_done)] == 0xFF} { v9_end }
}
proc v9_end {} {
    if {$::gt_done} return
    catch {debug remove_bp $::v9_bp}
    foreach b $::v9_swbp { catch {debug remove_bp $b} }
    if {[llength $::v9_sw]} { gt_write ${::gt_tag}_swaps.txt $::v9_sw }
    set ::pause on
    set f [open [gt_path ${::gt_tag}_slotmap.txt] w]
    puts $f "machine [machine_info config_name] extensions {[expr {[catch {list_extensions} e] ? "?" : $e}]}"
    puts $f [slotmap]
    if {![catch {iomap} m]} { puts $f $m }
    close $f
    set b $::rg_label(v9_res)
    set cpu [peek $::rg_label(v9_cpu)]
    set done [peek $::rg_label(v9_done)]
    set res "cpu $cpu done $done"
    foreach n {otir outi pal lmmm16 lmmm_blk} k {0 2 4 6 8} { append res " $n [peek16 [expr {$b + $k}]]" }
    gt_write ${::gt_tag}_v9res.txt [list $res]
    if {$done != 0xFF} { gt_fault "the ROM did not finish (v9_done $done)" }
    if {$cpu != 1 && $cpu != 2} { gt_fault "not on the R800 (GETCPU $cpu)" }
    if {[llength $::v9_got] != [llength $::v9_want]} { gt_fault "dumps [llength $::v9_got] of [llength $::v9_want]" }
    set st [expr {[llength $::gt_faults] ? "ERROR {[join $::gt_faults {; }]}" : "ok"}]
    set ::gt_res "$::gt_tag $st dumps=[llength $::v9_got]/[llength $::v9_want] $res"
    set ::gt_done 1
}
