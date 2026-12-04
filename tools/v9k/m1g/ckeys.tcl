# M1G: a lab build's F5 (keyboard row 7 bit 1) in round 1 ends the map (flow FL_CLEAR): ::ck_rom ::ck_lab ::ck_out
source /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/v9k/m1c/tools/openmsx_game.tcl
source /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/m1e_work/clean.tcl
m1e_clean
rg_labels $::ck_lab
set ::ckf [open $::ck_out/cheat_check.txt w]
proc ck_log {s} { puts $::ckf [format "%.3f %s flow %d lives %d energy %d" [machine_info time] $s [peek $::rg_label(flow)] [peek $::rg_label(lives)] [peek $::rg_label(r_energy)]]; flush $::ckf }
proc ck_boot {} {
    rg_ram_random 41
    rg_v9_random 41
    after time 15.0 {keymatrixdown 8 1}
    after time 15.4 {keymatrixup 8 1}
    after time 39.9 {ck_log before}
    after time 40.0 {keymatrixdown 7 2}
    after time 40.3 {keymatrixup 7 2}
    foreach t {40.1 40.2 40.5 41.0 43.0 47.0} { after time $t [list ck_log t] }
    after time 47.5 {ck_log END; close $::ckf; close [open $::ck_out/CKDONE w]; set ::pause on}
}
rg_fresh Panasonic_FS-A1GT+gfx9000+moonsound $::ck_rom ck_boot
