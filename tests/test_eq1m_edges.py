"""Step EQ1 (2026-12-21), beside test_eq1m.py: the parts of rounds 4 and 5's frame work that its tests passed when they were taken out.

- the police car's band: the picture's own flag (m4_cnx) becomes the shown one (car_on) at the VI, both ways;
- R#13 beside the talk's row: m7_r13's bit 6 (the row is due) is the row's alone, never the register's;
- round 5's scene at the round's set-up (ovf_round's own call, msx/v9k/v9r.asm jt_sap): its two entries under the HUD's top group come too.

It uses test_eq1m.py's machine: a round's page 0 from the ROM's own bytes. HS1_BUILD names a build to look at.

And the step's probe (tools/v9k/eq1m/frm.tcl) over a mock of the machine: a start's own bank maps are not the frame's work, whatever the
power-on RAM says of V9_BUSY (frm.py --check refused every run with ::bn_seed 77, test ROM 60's too)."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests")]
import test_eq1m as eq1m  # noqa: E402

MOCK = """
array set ::mem {}
proc peek a { set a [expr {$a}]; expr {[info exists ::mem($a)] ? $::mem($a) : 0} }
proc poke {a v} { set ::mem([expr {$a}]) $v }
proc reg r { set ::r_$r }
proc machine_info x { return 5.0 }
set ::bps {}
proc debug args { switch [lindex $args 0] { set_bp { lappend ::bps [lrange $args 1 end] } read { return 0 } set_condition { return c } default {} } }
proc bn_bp args {}
proc bn_done {} {}
proc fire name { foreach b $::bps { if {[lindex $b 0] == $::rg_label($name)} { uplevel #0 [lindex $b 2] } } }
proc map bank { set ::wp_last_value $bank; fm_bA; return $::fm_nm }
proc done {} { set ::wp_last_value 0; fm_busy; lsort [array names ::fm_bl] }
array set ::rg_label {map8 0x4559 mapa 0x4563 fk_map 0x4600 fk_go 0x4610 restart 0x4100 rs_det 0x4200 st_map 0xD000 isr_own 0xD001 front_mode 0xD002
    wp_cur 0xD003 sfx_qt 0xD004 sfx_qb 0xD005 vbl_count 0xD006}
set ::r_SP 0xCFC0; set ::r_PC 0x4563; set ::fm_drift 0; set ::fm_o [lindex $argv 1]
source [lindex $argv 0]
fm_on
set ::fm_t0 1.0
poke 0xCE0F 0xFF; puts [list power-on [map 0x37] [done]]
fire restart; puts [list start [map 0x37] [done]]
fire rs_det; poke 0xCE0F 0; puts [list picture [map 0x38] {}]
poke 0xD000 4; poke 0xCE0F 1; puts [list blank [map 0x38] [done]]
fire restart; poke 0xD000 0; puts [list again [map 0x39] [done]]
"""


class Edges(unittest.TestCase):
    def setUp(self):
        self.p = eq1m.newest()
        if not self.p:
            self.skipTest("no build")

    def test_the_car_s_band(self):
        """the band's colours follow the picture that is shown: on at its VI, off at its VI, and not before"""
        for n in (4, 5):
            r = eq1m.Round(self.p, n)
            shown = r.lab[31]["car_on"]
            r.m.raw[shown] = 0
            for want in (1, 0, 0, 1, 1, 0):
                with self.subTest((n, want)):
                    was = r.m.raw[shown]
                    r.poke("m4_cnx", want)
                    r.irq(1, 0)                         # (no picture is ready: the old one stays)
                    self.assertEqual(r.m.raw[shown], was)
                    r.irq(1)
                    self.assertEqual(r.m.raw[shown], want)

    def test_r13_beside_the_row(self):
        """layer A's bank out of a byte that also says that the row is due"""
        r = eq1m.Round(self.p, 4)
        r.m.raw[r.g["ED_PH"]] = 3                       # (the talk)
        at = r.lab[39]["m7_r13"]
        for due, wrote in ((0x42, [2]), (0x42, []), (0x40, [0]), (0x40, []), (2, [2]), (0, [0])):
            with self.subTest((due, wrote)):
                r.m.raw[at] = due
                self.assertEqual([v for k, v in eq1m.registers(r.irq(1)) if k == 13], wrote)

    def test_round_5_s_scene_at_the_set_up(self):
        """the round's first scene: all of its entries, by the call that the set-up makes"""
        r = eq1m.Round(self.p, 5)
        t, rec = r.lab[37], 0x2F00                      # (a scene's record, anywhere free)
        r.m.raw[rec:rec + 256] = bytes(255 - k for k in range(256))
        r.m.raw[r.l["X31_scn_ptr"]:r.l["X31_scn_ptr"] + 2] = rec.to_bytes(2, "little")
        at, src = t["SWRAM"] + t["N3_SC_MIDAT"], rec + t["N3_SC_MID"]
        self.assertNotEqual(bytes(r.m.raw[at:at + 6]), bytes(r.m.raw[src:src + 6]))
        r.c.call(r.lab[31]["jt_sap"])
        self.assertEqual(bytes(r.m.raw[at:at + 6]), bytes(r.m.raw[src:src + 6]))


class Probe(unittest.TestCase):
    @unittest.skipUnless(shutil.which("tclsh"), "no tclsh")
    def test_a_start_is_not_the_frame_s_work(self):
        """(when, the maps counted, the maps of the game whose blank's end is noted)"""
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "mock.tcl").write_text(MOCK)
            r = subprocess.run(["tclsh", f"{d}/mock.tcl", str(ROOT / "tools/v9k/eq1m/frm.tcl"), d], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.stdout.split("\n"), ["power-on 0 {}", "start 0 {}", "picture 0 {}", "blank 1 4", "again 1 4", ""], r.stderr)


if __name__ == "__main__":
    unittest.main()
