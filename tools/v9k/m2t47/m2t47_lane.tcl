# tools/v9k/m2t47/m2t47_lane.tcl (m2t47, 2026-12-14): test ROM 47's play check on the exact sent file, one cr2_seq
# session per fresh openMSX (lane a; every course a fresh machine with random power-on RAM). Before sourcing: ::t47_n
# (the sent ROM's prefix: PRE.rom = build/msx's ROBOCOP_ARCADE_V9990_test47.ROM, b5da5c74, with the build's labels beside
# it, and the far24g labels and the vq_ folder as tools/v9k/m2t45/mkp45.sh makes them), ::t47_o (the session's runs
# folder, a trailing /) and ::t47_s (the session):
#   s1: CLRD (FS-A1GT), CLRDS (FS-A1ST): tools/v9k/m2fix/m2fix_lane.tcl's fxclrd, fxclrds (D4's start, the 2 key, + m2c's
#       clear pilot, 260 s; every frame of map 2's end dumped: ecl, endf). The done file: ${::t47_o}fx.done.
#   s2: M2GO (GT), M2GS (ST): m2fix's fxgo, fxgs (by play, the keys muted from fl_go, the energy at 1 every 5 s on map 2,
#       200 s: the change into map 2 with the dense "red" series, the new lives, the game over). ${::t47_o}fx.done.
#   s3: I, IS, IV, IVS: tools/v9k/m2t45/lane45.tcl's idle courses (no key from the reset for 110 s on the GT and the ST,
#       each with the MoonSound; IV and IVS with a V9990 dump every 5 s). The done file: ${::t47_o}lane.done.
# Each machine has the gfx9000 and the MoonSound, as robocop_v9990_test47.tcl sets them up (tools/v9k/cr1/cr1_go.tcl
# CR1_G, CR1_S). s1 ran as the same commands typed into the console (this file was written while it ran).
set D47 [file dirname [file dirname [file normalize [info script]]]]
set N $::t47_n
set O $::t47_o
file mkdir $O
switch -- $::t47_s {
    s1 - s2 {
        set ::v46_n $N
        set ::v46_o $O
        if {$::t47_s eq "s1"} {
            set ::fx_list [list [list fxclrd $N $O] [list fxclrds $N $O]]
        } else {
            set ::fx_list [list [list fxgo $N $O] [list fxgs $N $O]]
        }
        source $D47/m2fix/m2fix_lane.tcl
    }
    s3 {
        set ::t45_n $N
        set ::t45_b $N
        set ::t45_o $O
        set ::t45_ob $O
        set ::t45_list [list [list m45i $N $O] [list m45is $N $O] [list m45iv $N $O] [list m45ivs $N $O]]
        source $D47/m2t45/lane45.tcl
    }
    default { error "::t47_s: s1, s2 or s3" }
}
