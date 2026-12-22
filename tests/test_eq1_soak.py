"""The player that never tires (eq1f): tools/v9k/eq1/soak.py passes a right run's logs and finds each kind of fault put into them; the seeds' plans and
hands (tools/v9k/eq1/soak.tcl) are the same each time they are asked for."""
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
sys.path.insert(0, str(ROOT / "tools/v9k/eq1"))
import soak  # noqa: E402

TCL = ROOT / "tools/v9k/eq1/soak.tcl"
TL = {"00": "1E", "03": "0A"}                       # channel 0's two operators, tune 2


def logs(machine="GTM", rnd=("1", "1"), rest=(0, 0), tl=TL, mix="1B", fade="0", lvl="0", stack="210", miss=0, ticks=True, vi=True, cut=False, extra="", idle=(0, 0), ask=None):
    """a game of 100 s: START at 10 s, the play from 20 s to 90 s with tune 2, a note every half second but between the seconds of REST"""
    m, r = rnd
    s = [f"0.0000 P build inv drift run end 100 f5 0 machine {machine} pause 0 period 0.5 round {r} seed 7 style mixed weapon 0 rom x prefix /x/x"]
    ev = [(10.0, "G 1 key 1"), (20.0, f"R {m} {r} 1"), (20.0, "C 2"), (20.1, "A 1"), (90.0, "A 0"), (90.1, "L flow 1"), (90.2, f"K CF20 {stack} {m} {r}")]
    fm = [(19.0, "w F8 00"), (19.0, f"w F8 {mix}"), (19.0, "w F9 00")] + [(20.05, f"0 {0x40 + int(a, 16):02X} {v}") for a, v in tl.items()]
    n = 40
    while n < 200:
        if not rest[0] <= n / 2 < rest[1]:
            fm += [(n / 2 + .1, "0 B0 2A"), (n / 2 + .4, "0 B0 0A")]
            ev += [(n / 2 + .1, "N 1"), (n / 2 + .4, "N 0")] if not machine.endswith("M") else []
        n += 1
    for t in range(1, 100):
        on = 20 <= t < 90
        k = max(0, min(t, 90 if ticks else 50) - 20) * 20
        ev.append((t + .02, f"s {m if on else 0} {r if on else 0} 0 0 {k} {60 * (t if vi else min(t, 50))} {t % 256} 0 50 2 1 100 200 0 0 0  CF20  {miss if t > 40 else 0} 0  1 2 {fade if t > 40 else 0} {lvl if t > 40 else 0}  80 81 4000"))
    ev += [(ask[0], f"C {ask[1]}")] if ask else []
    s += [f"{t:.4f} {x}" for t, x in sorted(ev, key=lambda e: e[0])]
    s += [extra] if extra else []
    s += [] if cut else ["100.0000 E end ticks 1400 vi 6000"]
    frames = [f"{i / 10:.4f} {m} {r} 0 1 {0 if idle[0] <= i / 10 < idle[1] else 5} 0 0 0 0 {0 if idle[0] <= i / 10 < idle[1] else 9} 0 0" for i in range(1000)]
    return "\n".join(s) + "\n", "\n".join(f"{t:.4f} {x}" for t, x in sorted(fm, key=lambda e: e[0])) + "\n", "\n".join(frames) + "\n"


class Verdicts(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.dir)
        was = soak.LEVELS
        self.addCleanup(setattr, soak, "LEVELS", was)
        soak.LEVELS = self.dir / "levels.json"
        soak.LEVELS.write_text(json.dumps({"2": {"00": {"all": [[0x1E, 0x0A]]}}}))

    def faults(self, picture=None, done=True, **k):
        d = self.dir / "s00007"
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir()
        for name, text in zip(("soak.txt", "fm.txt", "chip.frames"), logs(**k)):
            (d / name).write_text(text)
        if done:
            (d / "bn.done").write_text("1\n")
        if picture is not None:
            (d / "p030.0.v9state").write_text("cam 0 0 map 1 win 1 | round 1 flow 0 hold 0 t 30.0 tick 200 seed 7")
            (d / "p030.0.v9r13").write_text(picture)
        r, faults, fig = soak.judge(d)
        soak.line(r, faults, fig)
        soak.again(r, faults)
        return sorted({f[0] for f in faults}), faults, fig

    def test_a_right_run_has_no_fault(self):
        for machine in ("GTM", "GT"):
            for rnd in (("1", "1"), ("2", "2"), ("4", "4"), ("3", "5")):
                kinds, faults, fig = self.faults(machine=machine, rnd=rnd, picture="bad 0\n")
                self.assertEqual(faults, [])
                self.assertEqual((fig["rounds"], fig["stack"], fig["pictures"]), ([rnd[1]], {rnd[1]: 210}, (0, 1)))
                self.assertLess(fig["silence"], 1.5)

    def test_each_fault_is_found(self):
        for name, kind, k in (
                ("the music out for 6 s", "silent", {"rest": (40, 46)}),
                ("the same without an OPL4", "silent", {"rest": (40, 46), "machine": "ST"}),
                ("a tune that starts softer", "low", {"tl": {"00": "1E", "03": "1A"}}),
                ("the mix another", "low", {"mix": "24"}),
                ("a fade left over", "low", {"fade": "5"}),
                ("a level left over", "low", {"lvl": "10"}),
                ("the stack down to 20 bytes", "stack", {"stack": "20"}),
                ("pieces lost", "lost", {"miss": 3}),
                ("the cartridge's start again", "reset", {"extra": "95.0000 X reset the cartridge's start run again (2)"}),
                ("no tick for 12 s", "still", {"extra": "95.0000 X still no tick for 12 s in the play, pc 4000 iff 0 sp CF00"}),
                ("a run cut short", "still", {"cut": True}),
                ("a run with no end written", "still", {"done": False}),
                ("nothing sent for 45 s", "still", {"idle": (30, 75)}),
                ("a pilot's error", "script", {"extra": "95.0000 X script hands 4: no such variable"}),
                ("palette bytes in the picture", "picture", {"picture": "bad 12\n"})):
            with self.subTest(name):
                self.assertEqual(self.faults(**k)[0], [kind])

    def test_the_music_may_rest_where_round_1s_does(self):
        # the fade to the boss's tune, 2.2 s; a stop outside the play
        self.assertEqual(self.faults(rest=(40, 42))[1], [])
        self.assertEqual(self.faults(rest=(92, 99))[1], [])

    def test_request_11_is_a_jingle_with_an_opl_only(self):
        # with an OPL4 STAGE CLEAR's jingle, after which the play stands without music; without one the arrest's tune, which plays on to the round's end
        self.assertEqual(self.faults(rest=(40, 90), ask=(39, 11))[1], [])
        kinds, faults, _ = self.faults(rest=(40, 90), ask=(39, 11), machine="GT")
        self.assertEqual(kinds, ["silent"])
        self.assertIn("after tune 11", faults[0][2])

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "no numpy (the shared venv's python has it)")
    def test_the_first_time_of_a_fault_is_told(self):
        out = self.dir / "out"
        for seed, k in ((1, {"rest": (40, 46)}), (2, {"rest": (50, 56)}), (3, {"rest": (40, 46), "rnd": ("2", "2")}), (4, {})):
            d = out / f"s{seed:05d}"
            d.mkdir(parents=True)
            for name, text in zip(("soak.txt", "fm.txt", "chip.frames"), logs(**k)):
                (d / name).write_text(text)
            (d / "bn.done").write_text("1\n")
        (out / "ALL").write_text("")
        self.addCleanup(setattr, soak, "NAP", soak.NAP)
        soak.NAP = 0.01
        with contextlib.redirect_stdout(io.StringIO()) as told:
            self.assertEqual(soak.watch(out, 30), 1)
        self.assertEqual([("NEW" in x, "FAULT" in x) for x in (out / "soak.log").read_text().splitlines()], [(True, True), (False, True), (True, True), (False, False)])
        self.assertIn("in   2 runs, first s00001: silent: round 1", told.getvalue())
        self.assertIn("in   1 run , first s00003: silent: round 2", told.getvalue())


@unittest.skipUnless(shutil.which("tclsh"), "tclsh is not here")
class Seeds(unittest.TestCase):
    def test_a_seed_is_the_same_run_each_time(self):
        """the parts of soak.tcl that need no machine: the plans of 200 seeds and 300 ticks of random hands, asked for twice"""
        text = TCL.read_text()
        parts = [m[0] for m in re.finditer(r"(?m)^proc sk_f .*$|^set ::SK_DIRS .*$|^proc (?:sk_sow|sk_r|sk_pick|sk_plan|sk_next|sk_noise_new|sk_noise) (?:.*\n)*?\}$", text)]
        self.assertEqual(len(parts), 9)
        prog = "\n".join(parts) + """
foreach {n v} {sk_first 0 sk_force {} sk_o /x sk_p P sk_f5 F sk_inv I sk_mk ? sk_from 1 sk_to 200 sk_seeds {} sk_more 0 sk_did {} bn_queue {}} { set ::$n $v }
set ::sk_now [sk_next]
while {$::sk_now ne ""} {
    set n $::sk_now; sk_plan
    set l ""; foreach k [lsort [array names ::sk]] { append l "$k $::sk($k) " }
    set ::sk_act {still "" 1 0 0}
    for {set t 0} {$t < 300} {incr t} { if {$t >= [lindex $::sk_act 4]} { sk_noise_new $t; set ::sk_mk ? }; append l "[sk_noise $t]," }
    puts "$n $::bn_n $::bn_machine $l"
}
"""
        def ask():
            return subprocess.run(["tclsh"], input=prog, capture_output=True, text=True, timeout=120)
        a, b = ask(), ask()
        self.assertEqual((a.returncode, a.stderr), (0, ""))
        self.assertEqual(a.stdout, b.stdout)
        lines = a.stdout.splitlines()
        self.assertEqual(len(lines), 200)
        self.assertEqual(len({x.split(" ", 1)[1] for x in lines}), 200)     # (no two seeds are the same run)
        for w in ("machine GTM", "machine GT ", "machine STM", "machine ST ", "round 1", "round 2", "round 3", "round 4", "round 5", "style idle", "drift run", "drift fix", "build plain", "build f5", "build inv"):
            self.assertTrue(any(w in x for x in lines), w)

    def test_a_list_begins_with_the_runs_that_found_something(self):
        d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, d)
        for b in ("plain", "cf5", "cinv"):
            (d / b).mkdir()
            for e in (".rom", ".labels", ".snd.labels"):
                (d / b / f"g{e}").write_text("")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(soak.lists(d, d / "out", "20", "24"), 0)
        head = (d / "out" / "list.tcl").read_text().split("source {")[0]
        nxt = re.search(r"(?m)^proc sk_next (?:.*\n)*?\}$", TCL.read_text())[0]
        prog = head + "set ::sk_did {}\n" + nxt + "\nwhile {[set s [sk_next]] ne {}} { puts $s }\n"
        a = subprocess.run(["tclsh"], input=prog, capture_output=True, text=True, timeout=60)
        self.assertEqual((a.returncode, a.stderr), (0, ""))
        got = [x.split() for x in a.stdout.splitlines()]
        known = [x.split("|")[0].split() for x in soak.KNOWN.read_text().splitlines() if x[:1].isdigit()]
        self.assertGreater(len(known), 5)
        self.assertEqual(got, known + [[str(n)] for n in range(20, 25) if str(n) not in [k[0] for k in known]])
        keys = ["machine", "build", "style", "round", "end", "drift", "lines", "period", "f5", "pause", "weapon"]
        for k in known:
            self.assertEqual(k[1::2], keys)

    def test_each_fault_put_in_on_purpose_is_put_in(self):
        """soak.tcl's sk_spoil_go, every kind that its head names, with the emulator's commands counted"""
        text = TCL.read_text()
        kinds = re.search(r"\(sk_spoil_go: ([a-z ]+)\)", text)[1].split()
        self.assertEqual(len(kinds), 6)
        prog = """
foreach p {poke reg} { proc $p {args} { incr ::done } }
foreach p {sk_put after bn_shot} { proc $p {args} {} }
proc debug {how args} { if {$how eq "read"} { return 5 }; incr ::done }
proc sk_b {n} { return 1 }
array set ::sk_sn {op_lvl 1}; array set ::rg_label {mus_q 2}; set ::SK_S0 0xCE6D; set ::bn_o x
""" + re.search(r"(?m)^proc sk_spoil_go (?:.*\n)*?\}$", text)[0] + f"""
foreach k {{{' '.join(kinds)}}} {{ set ::done 0; sk_spoil_go $k; puts "$k [expr {{$::done > 0}}]" }}
"""
        a = subprocess.run(["tclsh"], input=prog, capture_output=True, text=True, timeout=60)
        self.assertEqual((a.returncode, a.stderr), (0, ""))
        self.assertEqual(a.stdout.splitlines(), [f"{k} 1" for k in kinds])


if __name__ == "__main__":
    unittest.main()
