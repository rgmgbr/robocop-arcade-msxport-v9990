"""(C1, 2026-12-03) The V9990 renderer's generated equates as assembled: every equate of build/v9k/game/v9k.inc that
names another must hold, in the labels of each unit that includes it (build/rom/game_v9k.far30.labels: v9boot.asm;
.far31.labels: v9r.asm), the value its expression gives.

Test ROMs 23-28 assembled TM2A's "V9_BL_LT: equ V9_IL_LT" and "V9_BL_CAR: equ V9_CAR_IL-1" as 0 (both names were
defined further down the include): the light's and the car's line interrupts at line 0, so at their cameras neither
their band nor the bottom band ran (the car and the HUD in the play's colours). Skipped without a build (make rom)."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INC = ROOT / "build" / "v9k" / "game" / "v9k.inc"
UNITS = [ROOT / "build" / "rom" / f"game_v9k.far{n}.labels" for n in (30, 31)]
BUILT = INC.exists() and all(p.exists() for p in UNITS)


def number(tok: str) -> int:
    if tok.startswith("$"):
        return int(tok[1:], 16)
    if tok[-1] in "hH":
        return int(tok[:-1], 16)
    return int(tok)


def evaluate(expr: str, env: dict) -> int:
    def name(m):
        return str(env[m.group(0)])
    e = re.sub(r"\$[0-9a-fA-F]+|\b[0-9][0-9a-fA-F]*[hH]\b|\b[0-9]+\b", lambda m: str(number(m.group(0))), expr)
    e = re.sub(r"\b[A-Za-z_]\w*\b", name, e)
    if not re.fullmatch(r"[0-9+\-*/() ]+", e):
        raise ValueError(expr)
    return eval(e.replace("/", "//")) & 0xFFFF


def equates(text: str) -> list:
    out = []
    for ln in text.splitlines():
        m = re.match(r"^(\w+):\s+equ\s+([^;]+)", ln)
        if m:
            out.append((m.group(1), m.group(2).strip()))
    return out


def labels(text: str) -> dict:
    lab = {}
    for ln in text.splitlines():
        m = re.match(r"^(\w+):\s+equ\s+\$([0-9a-fA-F]+)", ln)
        if m:
            lab[m.group(1)] = int(m.group(2), 16) & 0xFFFF
    return lab


def mismatches(inc_text: str, lab: dict) -> list:
    eqs = equates(inc_text)
    env = {}
    for _ in range(2):              # the include's own values, a name defined further down included
        for n, e in eqs:
            try:
                env[n] = evaluate(e, env)
            except (KeyError, ValueError, SyntaxError):
                pass
    bad = []
    for n, e in eqs:
        if re.search(r"\b[A-Za-z_]\w*\b", re.sub(r"\b[0-9][0-9a-fA-F]*[hH]\b", "", e)) and n in env and n in lab:
            if lab[n] != env[n]:
                bad.append(f"{n} = {e}: {env[n]}, assembled {lab[n]}")
    return bad


class V9Equates(unittest.TestCase):
    def test_negative_control(self):
        """The check catches test ROMs 23-28's fault: a name defined further down, assembled as 0."""
        inc = "V9_BL_CAR: equ V9_CAR_IL-1\nV9_CAR_IL: equ 120\n"
        self.assertEqual(mismatches(inc, {"V9_BL_CAR": 0, "V9_CAR_IL": 120}),
                         ["V9_BL_CAR = V9_CAR_IL-1: 119, assembled 0"])
        self.assertEqual(mismatches(inc, {"V9_BL_CAR": 119, "V9_CAR_IL": 120}), [])

    @unittest.skipUnless(BUILT, "no build (make rom)")
    def test_build_as_assembled(self):
        for unit in UNITS:
            with self.subTest(unit=unit.name):
                self.assertEqual(mismatches(INC.read_text(), labels(unit.read_text())), [])

    @unittest.skipUnless(BUILT, "no build (make rom)")
    def test_band_lines(self):
        lab = labels(UNITS[1].read_text())
        self.assertEqual(lab["V9_BL_LT"], lab["V9_IL_LT"])
        self.assertEqual(lab["V9_BL_CAR"], lab["V9_CAR_IL"] - 1)
        self.assertTrue(lab["V9_BL_MID"] < lab["V9_BL_LT"] < lab["V9_BL_LOW"])
        self.assertTrue(lab["V9_BL_MID"] < lab["V9_BL_CAR"] < lab["V9_BL_LOW"])


if __name__ == "__main__":
    unittest.main()
