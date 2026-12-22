"""The margins (eq2m): tools/v9k/eq2/margin.tcl measures frames made up here as they were made, and tools/v9k/eq2/margin.py tells a round with room from one without; the
soak's keys "speed" and "fill" set the machine and move nothing of a seed's plan. The probe runs in a plain Tcl shell, the emulator's commands stood in for."""
import contextlib
import importlib.util
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/v9k/eq2"))
import margin  # noqa: E402
import paces  # noqa: E402
import soak  # noqa: E402

L = 1368 / 21477270                 # a line, seconds
MOCK = r"""
set ::now 1.0
array set ::reg {8 0x82 10 227 11 0 17 0 18 0 19 0 20 0 21 0 22 0 23 0 24 0 0 0 1 0 2 0 6 5 25 12}
array set ::mem {}
array set ::rg_label {st_map 1 st_round 2 flow 3 V9_HOLD 4 sh_a 5 sh_8 6 ISR_RAM 7 V9_GATE 8 SND_BANK 63 main 9 cad_set 10 snd_isr 11 BANK_8000 12 BANK_A000 13 V9_BUSY 14 pcm_vbl_go 70}
array set ::bl9 {b9_busy 21 b9_rdy 20 b9v7 30 b9r_rom 25 B9R_AT 40}
array set ::sk_sn {x_snd_tick 50}
foreach {n v} {sk_opl 1 sk_dn 0 sk_dc -1 sk_nt 0 later {} wps {}} { set ::$n $v }
proc machine_info {x} { return $::now }
proc peek {a} { if {[info exists ::mem([expr {$a}])]} { return $::mem([expr {$a}]) }; return 0 }
proc peek16 {a} { peek $a }
set ::pc 0x36D
proc reg {r} { return $::pc }
proc bn_labels {n} { array set ::bl31 {v9_pic 60 vp1 61 vqt2 62 bw_run 0x360 v9_irq 0x3B0 swap 0x300 bandw 0x340} }
proc bn_done {} {}
rename after after0
proc after {k t args} { if {$k eq "time"} { lappend ::later [list [expr {$::now + $t}] [join $args]] } }
proc debug {how args} {
    switch $how {
        read { lassign $args d a; if {$d eq "ioports"} { return 0 }; return [expr {$::reg($a)}] }
        read_block { return [string repeat \0 [lindex $args 2]] }
        list { return {} }
        set_watchpoint { lappend ::wps [lindex $args 0]; return "w[llength $::wps]" }
        default { return x }
    }
}
proc at {t} {                       ;# the clock on, what was asked for meanwhile done in its order
    while {1} {
        set best {}
        foreach e $::later { if {[lindex $e 0] <= $t && ($best eq {} || [lindex $e 0] < [lindex $best 0])} { set best $e } }
        if {$best eq {}} break
        set i [lsearch -exact $::later $best]
        set ::later [lreplace $::later $i $i]
        set ::now [lindex $best 0]
        if {![string match *mg_again* [lindex $best 1]] && ![string match *ch_* [lindex $best 1]]} { uplevel #0 [lindex $best 1] }
    }
    set ::now $t
}
proc k {frame line {u 0}} { at [expr {1.0 + $frame * $::CH_F + $line * $::CH_L + $u / 21477270.0}] }
proc p6 {v} { set ::wp_last_value $v; ch_w6 }
proc pal {} { ch_w1 }
"""


@unittest.skipUnless(shutil.which("tclsh"), "tclsh is not here")
class Probe(unittest.TestCase):
    def run_tcl(self, body):
        d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, d)
        prog = MOCK + f"""
source {{{ROOT / 'tools/v9k/hv1/chip.tcl'}}}
set ::ch_f [open {{{d / 'chip.frames'}}} w]
set ::ch_tv 1.0
set ::ch_th [expr {{1.0 - (1368 - 1276) / 21477270.0}}]
array set ::mem {{1 1 2 1 3 0 4 0 6 63}}
set ::mg_each 1
source {{{ROOT / 'tools/v9k/eq2/margin.tcl'}}}
mg_on {{{d}}}
{body}
bn_done
"""
        a = subprocess.run(["tclsh"], input=prog, capture_output=True, text=True, timeout=60)
        self.assertEqual((a.returncode, a.stderr), (0, ""), a.stdout)
        return d

    FRAME = """
        k $f 0.5; set ::mem(14592) $ready; p6 1
        k $f 15.1; set ::reg(10) 227; p6 2
        k $f 15.3; set ::pc 0x310; for {set i 0} {$i < 6} {incr i} { k $f [expr {15.3 + $i * 0.02}]; pal }; set ::pc 0x36D
        k $f $end; if {$ready} { incr ::ch_dummy; ch_shown }
        set ::reg(10) 27
        k $f [expr {77.2 + $late}]; p6 2
        foreach n {0 1 2} { foreach u $dots { k $f [expr {50 + 27 + $late + $n}] [expr {1276 + $u}]; pal } }
        incr ::sk_nt [expr {$f % 2}]
    """

    def frames(self, n, ready="1", end="30.0", late="0", dots="80 120 160", extra=""):
        return self.run_tcl(f"set ::ch_dummy 0\nfor {{set f 1}} {{$f <= {n}}} {{incr f}} {{ set ready [expr {{{ready}}}]; set end {end}; set late [expr {{{late}}}]; set dots {{{dots}}}\n{self.FRAME}\n{extra} }}\nk {n + 1} 0.5; p6 1")

    def test_a_frame_is_measured_as_it_was_made(self):
        d = self.frames(200, ready="$f % 2")
        f = margin.Frames(d)
        self.assertEqual(len(f.rows), 201)          # (the last one is the frame that the run's end cut)
        r = f.rows[100]                             # (the 101st frame: a new picture)
        self.assertEqual(r[1:10], ("1.1", 0, 0, 0.5, 1, 30.0, 15.3, 15.4, 6))
        self.assertEqual(r[16], [["227", "0.1", "0", "-", "-"], ["27", "0.2", "9", "0", "0"]])
        o = margin.figures(d)[0]["round 1"]
        self.assertEqual((o["hold"], o["slow"], o["end"][:3], o["over"][0], o["band"][:6], o["cut"]), ([100.0, 0, 0, 0], 1.0, [30.0, 30.0, 30.0], 0, [200, 0, 0, 0, 0, 0], 0))
        self.assertAlmostEqual(o["pps"], 29.97, 1)
        self.assertEqual(o["dot"], [80, 160, 0, 0, 1800, 0])
        self.assertEqual(o["pal"], [15.3, 15.4, 0, 200])

    def test_a_frame_without_its_palette_run_is_told(self):
        """frame 50's line interrupt came when the blank was over: its run was left out"""
        body = self.FRAME.replace("{set i 0} {$i < 6}", "{set i 0} {$i < ($f == 50 ? 0 : 6)}")
        d = self.run_tcl(f"set ::ch_dummy 0\nfor {{set f 1}} {{$f <= 130}} {{incr f}} {{ set ready 1; set end 30; set late 0; set dots {{80}}\n{body}\n }}\nk 131 0.5; p6 1")
        o = margin.figures(d)[0]["round 1"]
        self.assertEqual((o["none"][0], o["pal"][3]), (1, 129))

    def test_a_late_band_and_its_dots_are_told(self):
        d = self.frames(200, late="$f == 50 ? 4 : $f % 40 == 7 ? 2 : 0", dots="50 290 350")
        o = margin.figures(d)[0]["round 1"]
        self.assertEqual(o["band"][:6], [200, 0, 5, 0, 1, 4])
        self.assertEqual(o["dot"][2:], [600, 1200, 1800, 600])

    def test_another_writers_colours_are_no_late_band(self):
        """STAGE CLEAR's three pens, each in a line's blank of its own, 60 lines after the band"""
        d = self.frames(200, extra="if {$f == 50} { set ::pc 0x9803; foreach n {60 61 62} { foreach u $dots { k $f [expr {77 + $n}] [expr {1276 + $u}]; pal } }; set ::pc 0x36D }")
        self.assertEqual(margin.figures(d)[0]["round 1"]["band"][:6], [200, 0, 0, 0, 0, 0])

    def test_another_writers_colours_are_no_late_run_of_line_227(self):
        """STAGE CLEAR's three pens in the upper border, lines 33, 38 and 42, each in its line's blank (EQ2's sceptic: 189 bytes for 180 were told as a run that ended on line 48)"""
        extra = "if {$f == 50} { set ::pc 0x3C29; foreach n {33 38 42} { foreach u {80 120 160} { k $f $n [expr {1276 + $u}]; pal } }; set ::pc 0x36D }"
        body = self.FRAME.replace("k $f $end; if", extra + "; k $f $end; if")
        self.assertNotEqual(body, self.FRAME)
        d = self.run_tcl(f"set ::ch_dummy 0\nfor {{set f 1}} {{$f <= 130}} {{incr f}} {{ set ready 1; set end 44; set late 0; set dots {{80}}\n{body}\n }}\nk 131 0.5; p6 1")
        o = margin.figures(d)[0]["round 1"]
        self.assertEqual(o["pal"], [15.3, 15.4, 0, 130])

    def test_work_that_ends_in_the_picture_is_told_with_what_came_late(self):
        """the names of rows 0 and 20 of layer A's column 3 written with the beam on line 10, two of them where the beam has been"""
        late = """
            if {$f == 60} {
                proc ch_in {} { return 1 }
                foreach row {0 20} { set a [expr {0x7C000 + $row * 128 + 6 + 1}]; array set ::reg [list 0 [expr {$a & 255}] 1 [expr {$a >> 8 & 255}] 2 [expr {$a >> 16}]]; k $f 60.0; mg_w0 }
                set a 0x3FE05; array set ::reg [list 0 [expr {$a & 255}] 1 [expr {$a >> 8 & 255}] 2 [expr {$a >> 16}]]; mg_w0
                k $f 61.0; ch_shown
            }
        """
        body = self.FRAME.replace("k $f $end; if {$ready} { incr ::ch_dummy; ch_shown }", "if {$f != 60} { k $f $end; ch_shown }")
        d = self.run_tcl(f"for {{set f 1}} {{$f <= 120}} {{incr f}} {{ set ready 1; set end 44; set late 0; set dots {{80}}\n{body}\n{late} }}\nk 121 0.5; p6 1")
        o = margin.figures(d)[0]["round 1"]
        self.assertEqual((o["over"][:3], o["over"][4]), ([1, 1, 1], 1))
        self.assertEqual(o["lead"], [-10, 2])                   # (row 0 ten lines behind the beam, row 20 150 before it)
        self.assertIn("LATE 1.1 0 0 end 6", (d / "margin.ev").read_text())

    def test_the_music_that_waits_for_the_work_is_none_of_it(self):
        body = self.FRAME.replace("k $f $end; if {$ready} { incr ::ch_dummy; ch_shown }", "k $f $end; mg_wend; k $f 66; ch_shown")
        d = self.run_tcl(f"for {{set f 1}} {{$f <= 130}} {{incr f}} {{ set ready 1; set end 30; set late 0; set dots {{80}}\n{body}\n }}\nk 131 0.5; p6 1")
        o = margin.figures(d)[0]["round 1"]
        self.assertEqual((o["end"][2], o["over"][0]), (30.0, 0))

    def test_the_effects_part_of_the_frame_interrupt_is_measured(self):
        """the sprites' table out on line 10; the effects' part 5 lines long, one of 20 of them 39, and one that the V9990's own interrupt cut: no measure"""
        extra = "if {$f == 40} { k $f 100; mg_v0; k $f 110; p6 0; k $f 180; mg_v1 } else { k $f 100; mg_v0; k $f [expr {$f % 20 ? 105.5 : 139.5}]; mg_v1 }"
        body = self.FRAME.replace("k $f 15.1;", "k $f 10.2; mg_sat; k $f 15.1;")
        d = self.run_tcl(f"set ::ch_dummy 0\nfor {{set f 1}} {{$f <= 200}} {{incr f}} {{ set ready 1; set end 30; set late 0; set dots {{80}}\n{body}\n{extra} }}\nk 201 0.5; p6 1")
        o = margin.figures(d)[0]["round 1"]
        self.assertEqual(o["sat"], [10, 10.2, 200])
        self.assertEqual(o["wait"], [0, 0.5, 201])
        self.assertEqual(o["vbl"][:4] + o["vbl"][5:], [4.523, 4.523, 0.0, 39.5, 199])            # (9 of 199)
        self.assertAlmostEqual(o["vbl"][4], 1e6 * 8.5 / 262 * 9 / 199, 0)                       # amid the table's 8.5 lines, by 39 and the palette run's 9: past line 50

    RING = """
            for {set f 2} {$f < 40} {incr f} { k $f 0.5; p6 1 }
            set T $::MG_T
            proc place {} { set ::wp_last_address [expr {0x9840 + (($::wp_last_address + 1) & 31)}]; mg_sw }
            proc start {t0} { at $t0; mg_fq; mg_fq; set ::wp_last_address 0x983F; for {set i 0} {$i < 30} {incr i} { at [expr {$t0 + 0.0001 + $i * 2e-6}]; place } }
            proc refill {t0 k n {cut 99}} { for {set i 0} {$i < $n} {incr i} { at [expr {$t0 + $k * $::MG_T + $i * 2e-6 + ($i >= $cut ? 0.0009 : 0)}]; place } }
            set t0 [expr {$::now + 0.001}]
            start $t0
    """

    def ring(self, body):
        d = self.run_tcl(self.RING + body)
        (d / "margin.fr").write_text("".join(f"{x * 0.0167:.4f} 1.1 0 0  0.5 1 30.0  15.3 15.4 6  0 0 0  {x} {x // 2}  0.0  -\n" for x in range(300)))
        return margin.figures(d)[0]["round 1"]["fx"], [ln.split(None, 1)[1].split(" phase")[0] for ln in (d / "margin.ev").read_text().splitlines()]

    def test_an_effects_refill_that_comes_too_late_is_told(self):
        """a refill every 50 lines, five samples ahead of the one that plays; the third one 12 lines late (its first sample and half of the second are gone), the fourth cut in two by a band"""
        fx, ev = self.ring("""
            for {set r 1} {$r < 6} {incr r} { refill $t0 [expr {$r * 25 + ($r == 3 ? 6.5 : 0)}] 25 [expr {$r == 4 ? 9 : 99}] }
            set ::wp_last_address 0x9850
            at [expr {$t0 + 200 * $T}]; place; place
        """)
        self.assertEqual((fx[1:3], fx[4:]), ([2, 6], [0, 26, 149, 1]))
        self.assertAlmostEqual(fx[0], -90, 0)
        self.assertEqual(ev, ["FX 1.1 0 late 2 3.0 early 0 0.0 of 25", "FX? 1.1 place 17, sample 155, 22 skipped", "FX 1.1 0 late 24 90.0 early 0 0.0 of 24"])

    def test_a_ring_begun_anew_amid_an_effect_is_followed(self):
        """the third refill comes 30 lines late: the ring is begun anew at the place that plays, ten samples on; those ten are told, the rest of the effect is measured"""
        fx, ev = self.ring("""
            foreach r {1 2} { refill $t0 [expr {$r * 25}] 25 }
            incr ::wp_last_address 10
            refill $t0 90 25
            foreach r {5 6 7} { refill $t0 [expr {$r * 25 - 10}] 25 }
        """)
        self.assertEqual((fx[1], fx[2], fx[4], fx[5]), (1, 6, 0, 10))
        self.assertEqual(ev, ["FX? 1.1 place 26, sample 80, 10 skipped", "FX 1.1 0 late 10 20.0 early 0 0.0 of 35"])

    def test_an_effect_that_starts_behind_its_time_is_measured_too(self):
        """the first samples go to place 5 of the ring, five samples behind the restart: no old one is heard, and what follows counts"""
        body = self.RING.replace("set ::wp_last_address 0x983F", "set ::wp_last_address 0x9844").replace("$i < 30", "$i < 25")
        self.assertNotEqual(body, self.RING)
        d = self.run_tcl(body + """for {set r 1} {$r < 6} {incr r} { refill $t0 [expr {$r * 25 + ($r == 4 ? 7 : 0)}] 25 }""")
        (d / "margin.fr").write_text("".join(f"{x * 0.0167:.4f} 1.1 0 0  0.5 1 30.0  15.3 15.4 6  0 0 0  {x} {x // 2}  0.0  -\n" for x in range(300)))
        fx = margin.figures(d)[0]["round 1"]["fx"]
        self.assertEqual((fx[1], fx[2], fx[4]), (1, 5, 0))

    def test_a_lost_refill_leaves_the_rest_behind(self):
        """the second refill never comes: those after it write its samples, 50 lines late, to the effect's end"""
        fx, ev = self.ring("""for {set r 1} {$r < 8} {incr r} { if {$r != 2} { refill $t0 [expr {$r * 25}] 25 } }""")
        self.assertEqual((fx[1], fx[2], fx[7]), (5, 6, 5))
        self.assertAlmostEqual(fx[0], -40, 0)

    def test_an_effect_whose_start_was_held_back_is_told(self):
        """the restart 14 lines behind its line: each refill then writes over samples that have not been played"""
        fx, ev = self.ring("""for {set r 1} {$r < 6} {incr r} { refill $t0 [expr {$r * 25 - 7}] 25 }""")
        self.assertEqual((fx[1], fx[4]), (0, 5))
        self.assertTrue(all(re.fullmatch(r"FX 1.1 0 late 0 0.0 early 5 9.\d of 25", e) for e in ev), ev)
        self.assertEqual(len(ev), 5)

    def test_a_calm_effect_has_its_room(self):
        fx, ev = self.ring("""for {set r 1} {$r < 6} {incr r} { refill $t0 [expr {$r * 25}] 25 }""")
        self.assertEqual((fx[1], fx[4], fx[5], ev), (0, 0, 0, []))
        self.assertAlmostEqual(fx[0], 10, 0)

    def test_the_ring_fillers_runs_are_counted_by_the_frame(self):
        """six runs of the filler in 300 frames of the round"""
        d = self.run_tcl(self.RING + """for {set r 1} {$r < 6} {incr r} { refill $t0 [expr {$r * 25}] 25 }; for {set r 0} {$r < 6} {incr r} { mg_inc "E 1.1" }""")
        (d / "margin.fr").write_text("".join(f"{x * 0.0167:.4f} 1.1 0 0  0.5 1 30.0  15.3 15.4 6  0 0 0  {x} {x // 2}  0.0  -\n" for x in range(300)))
        self.assertEqual(margin.figures(d)[0]["round 1"]["ring"], [0.02, 300])

    def test_a_long_profile_is_told_by_shares(self):
        d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, d)
        (d / "soak.txt").write_text("0.1 P round 1 prefix X\n")
        (d / "prof.055.000").write_text("".join(f"55.{i:05d} 9.0 {'8001' if i % 4 else '4001'} CFC0 1 63 0 0\n" for i in range(12000)))
        import types
        soak._names["X"] = types.SimpleNamespace(name=lambda pc, bank, r: "sound ps_refill+1" if pc == 0x8001 else "v9_pic+3")
        self.addCleanup(soak._names.pop, "X")
        with contextlib.redirect_stdout(io.StringIO()) as told:
            margin.prof(d)
        self.assertIn("the effects' ring (its line interrupt, its filler) 75.0 % = 12.52 ms a frame", told.getvalue())
        self.assertIn("sound ps_refill 75.0; v9_pic 25.0", told.getvalue())

    def test_what_the_picture_shows_is_what_it_is_told_by(self):
        """a byte of the V9990's memory changed: told where a dot of the picture comes from it, not elsewhere"""
        d = self.run_tcl("""
            set ::blank [string repeat [binary format cccc 0xE0 0 0 0x10] 128]
            proc vram {} { return [string replace [string repeat "\\0" 0x80000] 0x3FE00 0x3FFFF $::blank] }
            proc debug {how args} {
                switch $how {
                    read { return [expr {$::reg([lindex $args 1])}] }
                    read_block { lassign $args d a n
                        if {$d eq $::MG_V} { return $::v }
                        if {$d eq $::MG_R} { set o ""; for {set i 0} {$i < 28} {incr i} { append o [binary format c [expr {[info exists ::reg($i)] ? $::reg($i) : 0}]] }; return $o }
                        return [string repeat "\\0" $n] }
                    default { return {} }
                }
            }
            set f 2
            # layer A's cell of row 3, column 4 shows pattern 33 (line 8 on, x 8); sprite 5 slot 17 (row 1, x 8)
            set base [string replace [vram] [expr {0x7C000 + 3 * 128 + 8}] [expr {0x7C000 + 3 * 128 + 9}] [binary format s 33]]
            set base [string replace $base [expr {0x3FE00 + 20}] [expr {0x3FE00 + 23}] [binary format cccc 50 17 60 0]]
            foreach a [list -1 [expr {1024 + 4 + 130 - 128}] [expr {1024 + 8}] [expr {0x7C000 + 30 * 128}] [expr {0x7E000 + 5}] [expr {0x30000 + 2048 + 8 + 128 * 15 + 7}] [expr {0x30000 + 2048 + 16}] [expr {0x3FE00 + 40}]] {
                set ::v [expr {$a < 0 ? $base : [string replace $base $a $a X]}]
                mg_look
            }
        """)
        r = [ln.split()[3:] for ln in (d / "margin.see").read_text().splitlines()]
        self.assertEqual(len(r), 8)
        changed = [[k for k in range(5) if x[k] != r[0][k]] for x in r]
        self.assertEqual(changed, [[], [0], [], [], [1], [2], [], []])

    def test_the_machines_keys_move_nothing_of_a_plan(self):
        text = (ROOT / "tools/v9k/eq1/soak.tcl").read_text()
        p = re.search(r"(?m)^proc sk_plan (?:.*\n)*?\}$", text)[0]
        self.assertRegex(p, r"set ::sk\(speed\) 100\n\s+set ::sk\(fill\) rand")
        prog = "\n".join(re.search(rf"(?m)^proc {n} (?:.*\n)*?\}}$", text)[0] for n in ("sk_speed", "sk_fill")) + r"""
set ::log {}
proc debug {how args} { switch $how { list { return {{Main RAM} VRAM {Sunrise GFX9000 VRAM} {Sunrise GFX9000 palette} {Sunrise MoonSound wave RAM} {x SCC SCC} {VDP regs}} } size { return [dict get {{Main RAM} 524288 VRAM 131072 {Sunrise GFX9000 VRAM} 524288 {Sunrise GFX9000 palette} 256 {Sunrise MoonSound wave RAM} 655360 {x SCC SCC} 256} [lindex $args 0]] } read { return 0xE0 }
    write_block { binary scan [lindex $args 2] cu8 l; lappend ::log "[lindex $args 0]:[lindex $args 1]+[string length [lindex $args 2]]:$l" } } }
foreach s {100 80} { sk_speed $s; puts "$::r800_freq_locked [expr {[info exists ::r800_freq] ? $::r800_freq : 0}]" }
foreach k {rand FF 00 7} { set ::log {}; sk_fill $k; puts [join $::log |] }
"""
        a = subprocess.run(["tclsh"], input=prog, capture_output=True, text=True, timeout=60)
        self.assertEqual((a.returncode, a.stderr), (0, ""))
        out = a.stdout.splitlines()
        self.assertEqual(out[:3], ["on 0", "off 5727272", ""])
        self.assertEqual([x.split(":")[:2] for x in out[3].split("|")], [["Main RAM", "0+8192"], ["Main RAM", "16384+442368"], ["VRAM", "65536+65536"], ["Sunrise GFX9000 VRAM", "0+524288"],
                                                                        ["Sunrise GFX9000 palette", "0+256"], ["Sunrise MoonSound wave RAM", "0+655360"], ["x SCC SCC", "0+128"]])
        self.assertIn("Main RAM:0+8192:255 255 255", out[3])
        # a standstill is told after three seconds in the play and five while a round is loaded, longer on a slower R800 by its pace
        limit = re.search(r"\[incr ::sk_vs\] == (int\(.*?\$::sk\(speed\)\)\))", text)[1]
        a = subprocess.run(["tclsh"], input=f"proc sk_b x {{ return 0 }}; foreach s {{100 80}} {{ set ::sk(speed) $s; foreach fl {{0 3}} {{ puts [expr {{{limit}}}] }} }}", capture_output=True, text=True, timeout=60)
        self.assertEqual((a.stdout.split(), a.stderr), (["3", "5", "4", "7"], ""))
        self.assertIn("palette:0+256:159 31 31 0 159", out[3])
        self.assertIn("Main RAM:0+8192:0 0 0", out[4])
        self.assertEqual(len(set(out[5].split("|")[0].split(":")[2].split())) > 4, True)
        self.assertRegex(text, r"rg_label\(init\) \{\} \{ if \{\[incr ::sk_ni\] == 1\} \{ sk_fill \$::sk\(fill\) \} else")        # (at the cartridge's first instruction: the BIOS's own time stays the same)

    def test_the_lists_of_the_paces_are_a_chain_with_the_same_hands(self):
        """paces.py's lists sourced one after another as soak.tcl does it (its last lines), each seed's plan made by its own sk_plan"""
        d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, d)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(paces.main(["paces.py", str(d), "P", "F", "I", "p@100", "p4@80,end=60,prof=55-58+59-60", "pn@90,only=212", "fill@100,fill=00,see=12"]), 1)      # (1: no such builds)
        text = (ROOT / "tools/v9k/eq1/soak.tcl").read_text()
        made = "\n".join(re.search(rf"(?m)^proc {n} (?:.*\n)*?(?:\}}|\S.*\}})$", text)[0] for n in ("sk_plan",)) + r"""
proc sk_sow {w s} {}
proc sk_pick {w l} { lindex $l 0 }
proc sk_r {w n} { return 1 }
proc sk_f {w a b} { return $a }
proc sk_next {} { return "" }
set ::sk_then {}
rename source tcl_source
proc source {f} {
    if {[file tail $f] ne "soak.tcl"} { return [uplevel #0 [list tcl_source $f]] }
    set ::sk_first 0
    foreach n $::sk_seeds {
        set ::sk_now $n
        sk_plan
        puts "[file tail $::sk_o] $::sk(seed) $::sk(machine) $::sk(build) $::bn_n $::sk(round) $::sk(end) $::sk(speed) $::sk(fill) $::sk(drift) see $::mg_see prof $::mg_prof"
    }
}
tcl_source LIST
while {[llength $::sk_then]} { set f [lindex $::sk_then 0]; set ::sk_then [lrange $::sk_then 1 end]; source $f }
""".replace("LIST", str(d / "list.tcl"))
        a = subprocess.run(["tclsh"], input=made, capture_output=True, text=True, timeout=60)
        self.assertEqual((a.returncode, a.stderr), (0, ""))
        self.assertEqual(a.stdout.splitlines(), [
            "p_100 201 GTM inv I 1 275 100 rand run see 0 prof ", "p_100 202 GTM inv I 2 252 100 rand run see 0 prof ", "p_100 204 GTM inv I 4 130 100 rand run see 0 prof ",
            "p_100 205 GTM inv I 5 245 100 rand run see 0 prof ", "p4_80 204 GTM inv I 4 60 80 rand run see 0 prof {55 58} {59 60}", "pn_90 212 GT inv I 2 262 90 rand run see 0 prof ",
            "fill_100_00 251 GTM f5 F 1 240 100 00 run see 12 prof ", "fill_100_00 252 GTM plain P 2 120 100 00 run see 12 prof ", "fill_100_00 253 GTM plain P 1 110 100 00 run see 12 prof "])

    def test_the_judge_tells_a_machine_put_otherwise(self):
        import types
        run = types.SimpleNamespace(plan={"seed": "7", "machine": "GTM", "build": "inv", "speed": "80", "fill": "rand", "prefix": "/x/rom"})
        self.assertIn("{{7 machine GTM build inv speed 80}}", soak.again(run, []))
        run.plan["speed"] = "100"
        self.assertIn("{{7 machine GTM build inv}}", soak.again(run, []))


class Torn(unittest.TestCase):
    @unittest.skipUnless(importlib.util.find_spec("numpy"), "numpy is not here")
    def test_a_row_shows_what_its_line_found(self):
        """a name of row 1 changed on line 3, one of row 0 changed on line 5: the first shows whole, the second from line 6 on alone"""
        d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, d)
        mem = bytearray(0x80000)
        for i in range(0x3FE00, 0x3FFF4, 4):
            mem[i:i + 4] = b"\xe0\0\0\x10"
        for y in range(8):
            mem[y * 128 + 4:y * 128 + 8] = b"\x55" * 4          # pattern 1: colour 5
        regs = [0] * 64
        regs[6:9] = 5, 0, 0x82
        regs[25] = 0x0C
        pal = [0] * 256
        pal[20:23] = 31, 7, 3
        (d / "l.v9vram").write_bytes(mem)
        (d / "l.v9regs").write_text(" ".join(map(str, regs)))
        (d / "l.v9pal").write_text(" ".join(map(str, pal)))
        (d / "l.late").write_text(f"3.20 {0x7C000 + 128} 1\n5.70 {0x7C000 + 4} 1\n")
        a, b, k = margin.torn(d / "l")
        self.assertEqual((k, b[0, 16].tolist(), a[0, 16].tolist(), a[5, 16].tolist(), a[6, 16].tolist()), (5.7, [31, 7, 3], [0, 0, 0], [0, 0, 0], [31, 7, 3]))
        self.assertEqual((a[8:16, 0].tolist(), int((a != b).any(2).sum())), ([[31, 7, 3]] * 8, 6 * 8))


class Table(unittest.TestCase):
    """margin.py's verdicts: a round is named by the rule's text, and a run's figures are put beside the other paces'"""
    def test_a_rules_text_names_its_round(self):
        for text, want in (("round 2: the line blanks 1 of 3", "round 2"), ("microseconds: round 4 x", "round 4"), ("the range: 3", "the bonus round"), ("the front: x", "the front"), ("x", "the run")):
            self.assertEqual(margin.place(text), want)

    def test_the_first_pace_that_leaves_a_limit_is_told(self):
        d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, d)
        for speed, over, rule in ((100, 0, 0), (90, 0, 0), (80, 3, 0), (70, 9, 2), (130, 0, 1)):
            (d / str(speed)).mkdir()
            f = {"seconds": 100, "pps": 20, "hold": [0, 100, 0, 0], "longest": [3, 1], "slow": 0.2, "work": 40, "end": [30, 40, 45, 300], "over": [over, 0, 0, None, 0]}
            (d / str(speed) / "margin.json").write_text(json.dumps({"plan": {"speed": str(speed), "machine": "GTM"}, "seconds": 100, "rounds": {"round 2": f}, "others": {}, "rules": {"round 2": {"15": [rule, "x"]}} if rule else {}}))
        with contextlib.redirect_stdout(io.StringIO()) as told:
            margin.table([d])
        self.assertRegex(told.getvalue(), r"rule 15 +slower: 70  faster: 130 ")
        self.assertRegex(told.getvalue(), r"the picture.s work ends in the picture +slower: 80  faster: - ")
        self.assertNotIn("slow motion", told.getvalue())
        with contextlib.redirect_stdout(io.StringIO()) as told:
            margin.md([d])
        self.assertIn("| | 70 % | 80 % | 90 % | 100 % | 130 % |", told.getvalue())
        self.assertIn("| round 2 | 40, 45; 3; 0 | 40, 45; 1; 0 | 40, 45; 0; 0 | 40, 45; 0; 0 | 40, 45; 0; 0 |", told.getvalue())

    def test_the_ways_out_of_the_play_are_measured(self):
        rows = [(0, "1.1", 0, 1)] * 5 + [(0, "1.1", 0, 0)] * 50 + [(0, "1.1", 3, 0)] * 4 + [(0, "1.1", 3, 2)] * 40 + [(0, "2.2", 0, 1)] * 34 + [(0, "2.2", 0, 0)] * 9
        self.assertEqual(margin.windows(rows), [["1.1", 3, 0, 4], ["1.1", 3, 2, 40], ["2.2", 0, 1, 34]])

    def test_two_runs_that_differ_are_told(self):
        d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, d)
        for n, crc in (("a", "1"), ("b", "1"), ("c", "2")):
            (d / n).mkdir()
            (d / n / "soak.txt").write_text(f"0.1 P fill {n}\n1.0 s {n}\n8.0 R 1 1\n")          # (what the RAM held before the game cleared it is no fault)
            for f in ("chip.frames", "fm.txt"):
                (d / n / f).write_text("1 2 3\n")
            (d / n / "margin.snd").write_text(f"9.0 AA BB {n}\n")          # (nor what the probe of the OPL4's memory puts back)
            (d / n / "margin.see").write_text(f"1.0 1.1 0 A B S {crc} R\n")
        with contextlib.redirect_stdout(io.StringIO()) as told:
            self.assertEqual(margin.same([d / "a", d / "b"]), 0)
            self.assertEqual(margin.same([d / "a", d / "c"]), 1)
            self.assertNotIn("as heard", told.getvalue())
            for n, at in (("a", 0), ("b", 0), ("c", 7)):
                (d / n / "sound.wav").write_bytes(bytes(44) + bytes(88200) + bytes([at, 0]) + bytes(98))      # (44,150 samples: half a second and a little)
            self.assertEqual(margin.same([d / "a", d / "b"]), 0)
            self.assertEqual(margin.same([d / "a", d / "c"]), 1)
        self.assertIn("what differs there: {'palette': 1}", told.getvalue())
        self.assertRegex(told.getvalue(), r"as heard +44150 of 44150 samples the same\n")
        self.assertRegex(told.getvalue(), r"as heard +44149 of 44150 samples the same; the first other one at 1.0 s, 7 of 32768")


if __name__ == "__main__":
    unittest.main()
