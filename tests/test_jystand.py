"""jystand (2026-12-18, the user: "Corrija no jogo todo"): after a death the window opens on him standing, on every map.

- a new life's end (msx/cold_far.asm sd_life) jumps to sdl_st, at FAR19's end, in the room of the three instructions it had, so that
  every other byte of that bank stays at its place (rounds 1 and 2 are closed: tools/v9k/jy5/r12code.py);
- sdl_st gives him the pose of his first tick (fr_ground with the walk's step 0, facing right) and, but on map 4, makes the next
  picture an even one, in which a new life's blink shows him (msx/v9k/v9r.asm obj_robo): the window's opening stands on that picture.
What it looks like was seen in play: tools/v9k/jystand/stand12.tcl and stand12.py, every frame of fifteen deaths.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROM = ROOT / "build/rom"


def built():
    """the newest game build's prefix in build/rom (a mute or a poisoned one too), or None"""
    b = [p for p in ROM.glob("game_v9k*.far19.bin") if p.name.replace(".far19.bin", ".far19.labels") in {q.name for q in ROM.glob("game_v9k*.far19.labels")}]
    return max(b, key=lambda p: p.stat().st_mtime).name[:-len(".far19.bin")] if b else None


def names(pre, seg):
    f = ROM / (f"{pre}.labels" if seg == "code" else f"{pre}.{seg}.labels")
    return {m[1]: int(m[2], 16) for m in re.finditer(r"^(\w+):\s+equ\s+\$([0-9a-fA-F]+)", f.read_text(), re.M)}


class Standing(unittest.TestCase):
    def test_the_pictures_count_is_the_renderers(self):
        """SDL_NPIC is msx/v9k/v9ram.inc's v9_npic, and obj_robo hides a new life in the odd pictures"""
        inc = (ROOT / "msx/v9k/v9ram.inc").read_text()
        vars9 = int(re.search(r"^VARS9:\s+equ ([0-9A-F]+)h", inc, re.M)[1], 16)
        npic = vars9 + int(re.search(r"^v9_npic:\s+equ VARS9\+(\d+)", inc, re.M)[1])
        here = re.search(r"^SDL_NPIC:\s+equ ([0-9A-F]+)h", (ROOT / "msx/far19.asm").read_text(), re.M)
        self.assertEqual(int(here[1], 16), npic)
        robo = (ROOT / "msx/v9k/v9r.asm").read_text().split("\nobj_robo:", 1)[1].split("\norb_on:", 1)[0]
        code = [re.sub(r"\s+", " ", re.sub(r";.*", "", ln)).strip() for ln in robo.splitlines()]
        self.assertEqual([c for c in code if c], ["ld a,(r_invul)", "or a", "jr z,orb_on", "ld a,(v9_npic)", "rrca", "jp c,orb_hurt"])

    @unittest.skipUnless(built(), "no build tree")
    def test_the_new_lifes_end(self):
        pre = built()
        lab, l19, d = names(pre, "code"), names(pre, "far19"), (ROM / f"{pre}.far19.bin").read_bytes()
        at, w = l19["sdl_st"], lambda v: v.to_bytes(2, "little")
        end = l19["x_en_spawn"] - 0xA000
        self.assertEqual(d[end - 6:end], b"\xC3" + w(at) + bytes(3))        # jp sdl_st in the room of ld a,8; ld (r_dir),a; ret
        want = (b"\x3E\x08\x32" + w(lab["r_dir"]) + b"\xAF\x32" + w(lab["r_walk"]) + b"\x32" + w(lab["r_walk2"]) + b"\x3A" + w(lab["st_map"])
                + b"\xFE\x04\x28\x09\x2A\x02\x39\x23\xCB\x85\x22\x02\x39\xC3" + w(lab["fr_ground"]))
        self.assertEqual(d[at - 0xA000:at - 0xA000 + len(want)], want)
        self.assertEqual(l19["sdl_s1"], at + len(want) - 3)


if __name__ == "__main__":
    unittest.main()
