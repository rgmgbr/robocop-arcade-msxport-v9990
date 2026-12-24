#!/usr/bin/env python3
"""Map 4's rules in RAM (jy10, 2026-12-18), map 3's (nf4, 2026-12-19) map 5's (om4, 2026-12-22: msx/v9k/v9rul7.inc) and map 6's (oc4: v9rul8.inc): the far banks' code that the round's ticks run most, copied into
the mapper's segment 15 and run there through page 0 (msx/v9k/v9rul4.inc, msx/v9k/v9gate4.asm r4_rul; msx/v9k/v9rul5.inc, v9gate5.asm
r5_rul). The R800 reads the cartridge at some 4.5 cycles a byte and its RAM at 1: the same instructions, a third of the time.
tools/mkrom.py calls build() for each once every far bank is assembled.

A bank's pieces keep their low bytes: they lie a multiple of 256 (the bank's RS..) below A000h's place, so only high bytes change. Which
bytes hold the high byte of an address inside a piece is read off a second assembly of the same file with its org that much lower: the
bytes that differ. Each is told by the listing's line: a word (its low byte before it), moved when the address lies in a piece; `/256`,
moved when its whole page does. An address outside the pieces stays: the bank is still at A000h while its copy runs. (oc8, 2026-12-23) One in a
piece of the same bank with another shift goes there too, where the round's loader can do it (LINKED: round 8's): it loses another count, so it
stands in a record of its own behind the piece's, with a length of 0 (nothing is copied, the addresses are moved: msx/v9k/v9rulp.inc).

The pieces: the lines ";@ FARnn RSname first-label past-the-end-label" of msx/v9k/v9rul4.inc, and what else the ticks have in page 0, its
lines ";= from to what". What comes out (put at FAR36's end, map 3's at FAR43's, its start in the bank's last two bytes): for each piece
its bank (0: no more), its place at 8000h (word), its length in sixteens (word: up to 15
bytes past its end are copied with it), its place in page 0 (word), what to take from the high bytes, their count (word), then each
one's distance from the one before (from the piece's first byte less 1; 0: 255 on and none there)."""
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = ROOT / "msx" / "v9k" / "v9rul4.inc"
BANK = 8192
SPEC5 = SPEC.with_name("v9rul5.inc")
SPEC7 = SPEC.with_name("v9rul7.inc")
SPEC8 = SPEC.with_name("v9rul8.inc")
LINKED = (SPEC8,)                               # (oc8) the rounds whose loader takes a record without a copy


def num(s):
    return int(s[:-1], 16) if s.lower().endswith("h") else int(s, 0)


def spec(path=SPEC):
    """[(bank's name, shift, first label, end label)], {RS name: shift}"""
    t = path.read_text()
    eq = {m[1]: num(m[2]) for m in re.finditer(r"^(RS\w+):\s+equ\s+([0-9A-Fa-f]+h)", t, re.M)}
    return [(m[1], eq[m[2]], m[3], m[4]) for m in re.finditer(r"^;@\s+(FAR\d*)\s+(\w+)\s+(\w+)\s+(\w+)", t, re.M)], eq


def keeps(path=SPEC):
    """what the ticks have in page 0 beside the pieces: [(from, up to, what)]"""
    return [(num(m[1]), num(m[2]), m[3]) for m in re.finditer(r"^;=\s+([0-9A-F]+h)\s+([0-9A-F]+h)\s+(.*)", path.read_text(), re.M)]


KEEP = keeps()


def labels(path):
    out = {}
    for ln in Path(path).read_text().splitlines():
        m = re.match(r"(\w+):\s+equ\s+\$([0-9a-fA-F]+)", ln)
        if m:
            out[m[1]] = int(m[2], 16)
    return out


def shifted(far, shift, inc, incs, tmp, name):
    """the bank assembled `shift` lower: its bytes, {offset in the bank: the listing's line that made the byte}"""
    for sub in ("", "v9k"):
        d = tmp / name / "msx" / sub
        d.mkdir(parents=True, exist_ok=True)
        for f in (ROOT / "msx" / sub).iterdir():
            if f.suffix in (".asm", ".inc") and f.is_file():
                t = f.read_text(errors="replace")
                t = re.sub(r"^(\s+)org FAR_AT[ \t]*(;.*)?$", rf"\1org FAR_AT-{shift}", t, flags=re.M)
                t = re.sub(r"^\s+error\b.*$", "", t, flags=re.M)        # (the checks are the first assembly's)
                p = d / f.name
                if not p.exists() or p.read_text(errors="replace") != t:    # (some 10,000 files over all pieces: what stands as it was is not written again)
                    p.write_text(t)
    d = tmp / name
    (d / "main_labels.inc").write_text(inc)
    # (nf0: z80asm takes the last -I first. With this folder's main_labels.inc after incs' one, J4B was the last far bank's, which had to be FAR40)
    cmd = ["z80asm"] + [a for p in list(incs) + [d / "msx" / "v9k", d / "msx", d] for a in ("-I", str(p))]
    src = d / "msx" / Path(far).relative_to(ROOT / "msx")
    r = subprocess.run(cmd + ["-o", str(d / "b.bin"), "--list=" + str(d / "b.lst"), str(src)], capture_output=True, text=True, cwd=ROOT)
    if r.returncode:
        raise SystemExit(f"tools/v9k/rul4.py: {name} {shift:04X}h lower: {r.stdout}{r.stderr}")
    at, where = 0xA000 - shift, {}
    for ln in (d / "b.lst").read_text(errors="replace").splitlines():
        m = re.match(r"([0-9a-f]{4}) ((?:[0-9a-f]{2} )*[0-9a-f]{2})\s*\t(.*)", ln)
        if m:
            p = int(m[1], 16) - at
            for k in range(len(m[2].split()) if 0 <= p < BANK else 0):     # (the images org'ed elsewhere lie past the pieces)
                where[p + k] = (k, m[3])
    return (d / "b.bin").read_bytes(), where


def build(fars, inc_of, incs, tmp, say=print, path=SPEC, what="map 4"):
    """fars: {bank's name: (source, bank, its bytes, its labels)}; inc_of(name): its main_labels.inc. -> the bytes for the round's bank's end"""
    sp, _ = spec(path)
    keep = keeps(path)
    out, used, done = bytearray(), [], {}
    for name, sh in dict.fromkeys(s[:2] for s in sp):
        src, bank, img, lab = fars[name]
        if sh & 255:
            raise SystemExit(f"tools/v9k/rul4.py: {name}: a shift is a multiple of 256")
        pcs = sorted((lab[a], lab[b]) for n, s, a, b in sp if (n, s) == (name, sh))
        far = [(lab[a], lab[b], s) for n, s, a, b in sp if n == name and s != sh and Path(path) in LINKED]       # (its pieces with another shift)
        low, where = shifted(Path(src).resolve(), sh, inc_of(name), incs, tmp, f"{name}_{sh:04X}")

        def inside(x, n=1):
            return any(a <= x and x + n <= b for a, b in pcs)
        for a, b in pcs:
            if not 0xA000 <= a < b <= 0xC000:
                raise SystemExit(f"tools/v9k/rul4.py: {name}: {a:04X}-{b:04X}")
            at, n16 = a - sh, (b - a + 15) // 16
            if b - a and a + 16 * n16 > 0xC000:
                raise SystemExit(f"tools/v9k/rul4.py: {name} {a:04X}h: its last turn is past the bank")
            for x, y, it in keep + used:
                if at < y and x < at + 16 * n16:
                    raise SystemExit(f"tools/v9k/rul4.py: {name} at {at:04X}h-{at + 16 * n16:04X}h meets {it} ({x:04X}h-{y:04X}h)")
            if at < 0 or at + 16 * n16 > 0x4000:
                raise SystemExit(f"tools/v9k/rul4.py: {name} past page 0")
            used.append((at, at + b - a, name))     # (ot4: the up to 15 bytes copied past its end may lie where a later piece is put: the loader goes by the list's order)
            rel, rom, link = [], {}, {}
            for p in range(a - 0xA000, b - 0xA000):     # (a relative jump out of the piece would miss: the bytes after the copy)
                k, text = where.get(p, (1, ""))
                if k == 0 and re.search(r"(^|[\s:])(jr|djnz)\s", text.split(";")[0]):
                    to = 0xA000 + p + 2 + (img[p + 1] ^ 128) - 128
                    if not a <= to < b:
                        raise SystemExit(f"tools/v9k/rul4.py: {name} {0xA000 + p:04X}h: a relative jump out of its piece: {text}")
            for p in range(a - 0xA000, b - 0xA000):
                if img[p] == low[p]:
                    continue
                if (img[p] - low[p]) & 255 != sh >> 8 or p not in where:
                    raise SystemExit(f"tools/v9k/rul4.py: {name} {0xA000 + p:04X}h: {img[p]:02X} {low[p]:02X}, no address's high byte")
                k, text = where[p]
                code = text.split(";")[0]
                if "/256" in code.replace(" ", ""):
                    if inside(img[p] << 8, 256):
                        rel.append(p)
                    elif inside(img[p] << 8, 1) or inside((img[p] << 8) + 255, 1) or any(x < (img[p] << 8) + 256 and img[p] << 8 < y for x, y, _ in far):
                        raise SystemExit(f"tools/v9k/rul4.py: {name} {0xA000 + p:04X}h: a page half in a piece: {text}")
                    else:
                        rom[img[p] << 8] = rom.get(img[p] << 8, 0) + 1
                    continue
                if k == 0:
                    raise SystemExit(f"tools/v9k/rul4.py: {name} {0xA000 + p:04X}h: a high byte alone: {text}")
                x = img[p - 1] | img[p] << 8
                to = [s for u, v, s in far if u <= x < v]
                if inside(x):
                    rel.append(p)
                elif to:
                    link.setdefault(to[0], []).append(p)
                else:
                    rom[x] = rom.get(x, 0) + 1
            last = max(p for p in range(a - 0xA000, b - 0xA000) if where.get(p, (1,))[0] == 0)     # (nothing runs on past the copy)
            if not re.search(r"(^|[\s:])(ret|jp\s+[^,]+|jr\s+[^,]+|db\s.*|dw\s.*|ds\s.*)\s*$", where[last][1].split(";")[0]):
                raise SystemExit(f"tools/v9k/rul4.py: {name} {0xA000 + last:04X}h: the piece's end runs on: {where[last][1]}")
            for ln, s, ps in [(n16, sh, rel)] + [(0, s, ps) for s, ps in sorted(link.items())]:
                gaps, q = bytearray(), a - 0xA000 - 1
                for p in ps:
                    while p - q > 255:
                        gaps.append(0)
                        q += 255
                    gaps.append(p - q)
                    q = p
                out += bytes([bank]) + (a - 0x2000).to_bytes(2, "little") + ln.to_bytes(2, "little") + at.to_bytes(2, "little") \
                    + bytes([s >> 8]) + len(ps).to_bytes(2, "little") + gaps
            inv = {}
            for n_, v in lab.items():
                inv.setdefault(v, n_)
            done[name, a] = (at, b - a, len(rel) + sum(map(len, link.values())), {inv.get(x, f"{x:04X}"): c for x, c in rom.items()})
            say(f"{what}'s rules in RAM: {name} {a:04X}h-{b:04X}h at {at:04X}h-{at + b - a:04X}h, {done[name, a][2]} addresses moved"
                + (f"; left in the cartridge: {' '.join(sorted(done[name, a][3]))}" if rom else ""))
    return bytes(out + b"\0")


def image(blob, rom):
    """what msx/v9k/v9gate4.asm r4_rul makes of it: {page 0's place: the piece's bytes} (tests/test_jy10.py)"""
    out, i = {}, 0
    while blob[i]:
        bank, src, ln, at = blob[i], *(int.from_bytes(blob[i + k:i + k + 2], "little") for k in (1, 3, 5))
        sub, n = blob[i + 7], int.from_bytes(blob[i + 8:i + 10], "little")
        i += 10
        b = bytearray(rom[bank * BANK + src - 0x8000:bank * BANK + src - 0x8000 + 16 * ln]) if ln else bytearray(out[at])    # (0: the piece as it stands)
        q = -1
        while n:
            g = blob[i]
            i += 1
            q += g or 255
            if g:
                b[q] = (b[q] - sub) & 255
                n -= 1
        out[at] = bytes(b)
    order = list(out)                                                       # (a piece is copied in sixteens: up to 15 bytes past its end, which one after it in the list may then write)
    for k, at in enumerate(order):
        past = min((x for x in order[k + 1:] if at < x < at + len(out[at])), default=at + len(out[at]))
        if at + len(out[at]) - past > 15:
            raise ValueError(f"the piece at {at:04X}h reaches {at + len(out[at]) - past} bytes into the one at {past:04X}h")
        out[at] = out[at][:past - at]
    return out
