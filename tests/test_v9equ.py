"""(C1, 2026-12-03) The V9990 renderer's equates as assembled: every equate of build/v9k/game/v9k.inc (and, m2a's
review, of msx/v9k/v9ram.inc, v9rjt.inc, v9edv.inc and v9ovf.inc) that names another must hold, in the labels of each
V9990 unit that includes it, the value its expression gives (names the include does not define: the unit's own
labels). The units: FAR30 (msx/v9k/v9boot.asm), FAR31 (v9r.asm), FAR33 (v9draw.asm) and FAR34 (v9flow.asm), in the
labels of the product build (build/rom/game_v9k.farN.labels) or, without one, of the latest test build's
(game_v9k_testN; not the probe's or the cheat's).

Test ROMs 23-28 assembled TM2A's "V9_BL_LT: equ V9_IL_LT" and "V9_BL_CAR: equ V9_CAR_IL-1" as 0 (both names were
defined further down the include): the light's and the car's line interrupts at line 0, so at their cameras neither
their band nor the bottom band ran (the car and the HUD in the play's colours). Skipped without a build (make rom)."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INC = ROOT / "build" / "v9k" / "game" / "v9k.inc"
SRC_INCS = [ROOT / "msx" / "v9k" / f for f in ("v9ram.inc", "v9rjt.inc", "v9edv.inc", "v9ovf.inc")]
# each V9990 unit's far number and its root source (the Makefile's --far order after FAR29)
UNIT_SRC = {30: "v9boot.asm", 31: "v9r.asm", 33: "v9draw.asm", 34: "v9flow.asm"}


def build_prefix() -> Path | None:
    rom = ROOT / "build" / "rom"
    if (rom / "game_v9k.far31.labels").exists():
        return rom / "game_v9k"
    tags = [p for p in rom.glob("game_v9k_test*.far31.labels")
            if re.fullmatch(r"game_v9k_test\d+(_poison)?\.far31\.labels", p.name)]
    if not tags:
        return None
    latest = max(tags, key=lambda p: p.stat().st_mtime)
    return latest.parent / latest.name[:-len(".far31.labels")]


PRE = build_prefix()
UNITS = {n: Path(f"{PRE}.far{n}.labels") for n in UNIT_SRC} if PRE else {}
UNITS = {n: p for n, p in UNITS.items() if p.exists()}
BUILT = INC.exists() and 30 in UNITS and 31 in UNITS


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


def mismatches(inc_text: str, lab: dict, seed: dict = None) -> list:
    eqs = equates(inc_text)
    own = {n for n, _ in eqs}
    env = {k: v for k, v in (seed or {}).items() if k not in own}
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


def includes(src: Path, seen=None) -> set:
    """The include names a source reaches (msx/v9k, then msx/), both branches of every condition."""
    seen = set() if seen is None else seen
    out = set()
    for ln in src.read_text(errors="replace").splitlines():
        m = re.match(r'^\s*include\s+"([^"]+)"', ln)
        if not m:
            continue
        out.add(m.group(1))
        for d in (src.parent, ROOT / "msx" / "v9k", ROOT / "msx"):
            p = d / m.group(1)
            if p.exists() and p not in seen:
                seen.add(p)
                out |= includes(p, seen)
                break
    return out


class V9Equates(unittest.TestCase):
    def test_negative_control(self):
        """The check catches test ROMs 23-28's fault: a name defined further down, assembled as 0."""
        inc = "V9_BL_CAR: equ V9_CAR_IL-1\nV9_CAR_IL: equ 120\n"
        self.assertEqual(mismatches(inc, {"V9_BL_CAR": 0, "V9_CAR_IL": 120}),
                         ["V9_BL_CAR = V9_CAR_IL-1: 119, assembled 0"])
        self.assertEqual(mismatches(inc, {"V9_BL_CAR": 119, "V9_CAR_IL": 120}), [])
        # (m2a) a name from elsewhere (the unit's labels), assembled as 0 by a forward reference
        self.assertEqual(mismatches("r0_pic: equ V9R_AT+3\n", {"r0_pic": 0, "V9R_AT": 0x100}, {"V9R_AT": 0x100}),
                         ["r0_pic = V9R_AT+3: 259, assembled 0"])

    @unittest.skipUnless(BUILT, "no build (make rom)")
    def test_build_as_assembled(self):
        checked = 0
        for n, unit in sorted(UNITS.items()):
            lab = labels(unit.read_text())
            reach = includes(ROOT / "msx" / "v9k" / UNIT_SRC[n])
            for inc in [INC] + SRC_INCS:
                if inc.name not in reach:
                    continue
                with self.subTest(unit=unit.name, inc=inc.name):
                    self.assertEqual(mismatches(inc.read_text(), lab, lab), [])
                    checked += 1
        self.assertGreaterEqual(checked, 4)

    @unittest.skipUnless(BUILT, "no build (make rom)")
    def test_band_lines(self):
        lab = labels(UNITS[31].read_text())
        self.assertEqual(lab["V9_BL_LT"], lab["V9_IL_LT"])
        self.assertEqual(lab["V9_BL_CAR"], lab["V9_CAR_IL"] - 1)
        self.assertTrue(lab["V9_BL_MID"] < lab["V9_BL_LT"] < lab["V9_BL_LOW"])
        self.assertTrue(lab["V9_BL_MID"] < lab["V9_BL_CAR"] < lab["V9_BL_LOW"])


if __name__ == "__main__":
    unittest.main()
