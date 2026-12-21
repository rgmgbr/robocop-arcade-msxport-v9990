#!/usr/bin/env python3
"""tools/v9k/hs1/hsfault.py PREFIX DIR (hs1, 2026-12-20): tests/test_hs1.py on copies of a right build (PREFIX.rom and its labels), each with one
fault put in (the copies in DIR): every one must be refused. Exit 1 when one passes."""
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import startup  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
P, OUT = sys.argv[1], Path(sys.argv[2]).resolve() / "x"
rom = Path(P + ".rom").read_bytes()
main = startup.labels(P + ".labels")
far = {n: startup.labels(f"{P}.{n}.labels") for n in ("far2", "far3", "far9", "far15", "far34")}


def bank(n):
    return far[n].get(n.upper() + "_BANK", main.get(n.upper() + "_BANK"))


def word(a):
    return a.to_bytes(2, "little")


def call(n):
    return b"\xCD" + word(main[n])


def put(at, new):
    r = bytearray(rom)
    r[at:at + len(new)] = new
    return r


def drop(n, lab, what):
    """three zeros in place of the first call of `what` after `lab`"""
    b = bank(n) * 8192
    return put(rom.index(call(what), b + far[n][lab] - 0xA000, b + 8192), bytes(3))


back = bytes([0x3E, main["SPR_BANK"]]) + call("map8")
own = rom.index(call("snd_init") + back + b"\xCD" + word(far["far2"]["x_st_prep"]))              # a round's own start-up
mix = b"\x11\x1B\xF8"                           # LD DE,F81Bh: F8h's level
F = {"a round without its start-up": put(own, bytes(3)), "the front without it": drop("far3", "x_front", "snd_init"), "START without it": drop("far3", "fr_out", "snd_init"),
     "the bonus round without it": drop("far9", "b9_go", "snd_init"), "the bonus round without pcm_front": drop("far9", "b9_go", "pcm_front"),
     "a round's end without it (fx_restart_m)": drop("far2", "fx_restart_m", "snd_init"), "the record's restart without it (bt_restart)": drop("far15", "bt_restart", "snd_init"),
     "a later round's end without it (fl_rs)": drop("far34", "fl_rs", "snd_init"),
     "restart's front entry elsewhere": put(bank("far3") * 8192 + main["front"] - 0xA000 + 1, bytes([rom[bank("far3") * 8192 + main["front"] - 0xA000 + 1] ^ 4])),
     "a tune asked for before a round's start-up": put(bank("far2") * 8192 + far["far2"]["x_game_init"] - 0xA000 + 4, b"\x32" + word(main["mus_q"])),
     f"the music's level 36h ({rom.count(mix)} places)": rom.replace(mix, b"\x11\x36\xF8")}
if "gi_d42" in far["far2"]:                     # (the test builds' 3 key)
    F["the 3 key's bonus round without its start-up"] = drop("far2", "x_game_init", "snd_init")
OUT.parent.mkdir(parents=True, exist_ok=True)
for f in Path(P).resolve().parent.glob(Path(P).name + ".*labels"):
    t = Path(str(OUT) + f.name[len(Path(P).name):])
    t.unlink(missing_ok=True)
    t.symlink_to(f)
bad = 0
for what, r in F.items():
    Path(str(OUT) + ".rom").write_bytes(r)
    p = subprocess.run([sys.executable, "-m", "unittest", "tests.test_hs1.Startup.test_the_standard", "tests.test_hs1.Ways"], cwd=ROOT,
                       env={**os.environ, "HS1_BUILD": str(OUT)}, capture_output=True, text=True, timeout=120)
    bad += p.returncode == 0
    print(f"{'refused' if p.returncode else 'PASSED':8s} {what}: {'; '.join(l[6:] for l in p.stderr.splitlines() if l.startswith('FAIL:'))[:150]}")
print(f"{len(F) - bad} of {len(F)} refused")
sys.exit(bool(bad))
