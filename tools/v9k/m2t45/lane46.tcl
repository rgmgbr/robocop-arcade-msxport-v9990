# tools/v9k/m2t45/lane46.tcl (m2t45, 2026-12-14): test ROM 46's fast play checks on the exact file (main's 31dc60d), in
# one cr2_seq session through lane45.tcl. Before sourcing: ::t45_n (the sent ROM's prefix), ::t45_o (the runs' folder,
# a trailing /); ::t45_b and ::t45_ob as lane45.tcl needs them (no course here runs them). Every course starts a fresh
# machine with random power-on RAM.
#   M46GO, M46GS: m2r's M2GO and m2r2's M2GS (round 2 by play; the keys muted from fl_go, so RoboCop loses his lives on
#     map 2: the new lives' closings and openings there, the game over), 450 s, FS-A1GT and FS-A1ST with the MoonSound,
#     ::m2r_d4 0 (the courses do not set it);
#   TSD, TSDS: D4's start (the 2 key held from x_game_init's entry for 1 s), 70 s, GT and ST with the MoonSound;
#   I, IS, IT: no key from the reset for 110 s (GT + MoonSound, ST + MoonSound, GT alone).
proc cr2_m46go {pre o done} { set ::m2r_d4 0; cr2_m2rgo $pre $o $done }
proc cr2_m46gs {pre o done} { set ::m2r_d4 0; cr2_m2r2gs $pre $o $done }
set N $::t45_n
set O $::t45_o
set ::t45_list [list [list m46go $N $O] [list m46gs $N $O] [list m2tsd $N $O] [list m2tsds $N $O] [list m45i $N $O] \
    [list m45is $N $O] [list m45it $N $O]]
source [file join [file dirname [file normalize [info script]]] lane45.tcl]
