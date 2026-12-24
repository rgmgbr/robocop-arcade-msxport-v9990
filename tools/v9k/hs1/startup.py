#!/usr/bin/env python3
"""tools/v9k/hs1/startup.py (hs1, 2026-12-20): the sound's start-up (msx/sound.asm x_snd_init) of a built ROM run in a small Z80 against a
model of the OPL4's ports: every register it writes, in order, as docs/HW_OPL4.md's standard names them.
    startup.py PREFIX             the writes as runs: PART:FIRST-LAST=VALUE (0, 1 the FM's banks, b bank 0 and bank 1 in turn, w the wave part)
    startup.py PREFIX --load      the same with no phrases in the chip's memory yet (they are loaded); --boot: the power-on's attempts
    startup.py PREFIX --fault F   the same with a chip that misbehaves: ffh (nothing at C4h), id (a wrong ID), timer (no overflow), ram0 (no RAM)
    startup.py PREFIX --kb N      the same with N KB of wave memory (2048), its mirrors behind it; --map M: round M's (the code's map; 7 is round 9)
PREFIX: a build's (PREFIX.rom, PREFIX.labels, PREFIX.snd.labels, PREFIX.far16.labels). tests/test_hs1.py holds the list against tests/data/hs1_startup.txt."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "nf0"))
import z80mini  # noqa: E402


def labels(path):
    return {m[1]: int(m[2], 16) for m in re.finditer(r"^(\w+):\s+equ\s+\$([0-9a-fA-F]+)", Path(path).read_text(), re.M)}


class Cpu(z80mini.Z80):
    """and OUT (C),r, IN r,(C), OUTI, OTIR, EX AF,AF', EXX"""
    alt = (0, 0, 0, 0, 0)
    alts = dict.fromkeys("BCDEHL", 0)

    def ed(self, op):
        if op & 0xC7 == 0x41:
            i = op >> 3 & 7
            self.out(self.r["C"], 0 if i == 6 else self.r[self.R[i]])
        elif op & 0xC7 == 0x40:
            i, v = op >> 3 & 7, self.inp(self.r["C"]) & 255
            if i != 6:
                self.r[self.R[i]] = v
            self.zf, self.sf = int(v == 0), v >> 7
        elif op in (0xA3, 0xB3):
            while True:
                self.out(self.r["C"], self.m.rd(self.pair("HL")))
                self.setp("HL", self.pair("HL") + 1)
                self.r["B"] = (self.r["B"] - 1) & 255
                if op == 0xA3 or not self.r["B"]:
                    break
            self.zf = int(self.r["B"] == 0)
        else:
            super().ed(op)

    def step(self):
        op = self.m.rd(self.pc)
        if self.pc not in self.traps and op in (0x08, 0xD9):
            self.pc += 1
            if op == 0x08:
                self.alt, (self.r["A"], self.cf, self.zf, self.sf, self.pf) = (self.r["A"], self.cf, self.zf, self.sf, self.pf), self.alt
            else:
                now = {k: self.r[k] for k in "BCDEHL"}
                self.r.update(self.alts)
                self.alts = now
        else:
            super().step()


class Mem:
    """the ROM's fixed part at 4000h-7FFFh, two banks switched by 9000h and B000h, RAM from C000h; the SCC's registers at 9800h-9FFFh"""
    def __init__(self, rom):
        self.rom, self.raw, self.bank, self.scc = rom, bytearray(b"\x5A" * 65536), [2, 3], []

    def rd(self, a):
        a &= 0xFFFF
        if 0x4000 <= a < 0x8000:
            return self.rom[a - 0x4000]
        if 0x8000 <= a < 0xC000:
            return self.rom[self.bank[a >> 13 & 1] * 8192 + (a & 0x1FFF)]
        return self.raw[a]

    def wr(self, a, v):
        a &= 0xFFFF
        if a & 0xF800 == 0x9000:
            self.bank[0] = v
        elif a & 0xF800 == 0xB000:
            self.bank[1] = v
        elif 0x9800 <= a < 0xA000:
            self.scc.append((a, v))
        elif a >= 0xC000:
            self.raw[a] = v


SIGN = b"OKI\x13"                                       # msx/opl4/okiload.asm okl_sig; behind it the phrase in the last place, $4F at first
LAST = 0x11


class Opl4:
    """the chip as a start-up sees it: never busy, its ID, its timer 1, its wave memory at 200000h (kb KB and their mirrors; ram: what is in it already);
    latch: a memory read gives the byte read before it"""
    def __init__(self, fault="", phrases=True, kb=2048, ram=None, latch=False):
        self.fault, self.w, self.sel, self.flag, self.t = fault, [], {}, 0, 0
        self.reg, self.adr = bytearray(256), 0
        self.ram = bytearray(kb * 1024) if ram is None else ram
        self.mask, self.latch, self.held = len(self.ram), latch, 0xFF
        if phrases and ram is None:
            self.ram[0xF8:0xFD] = SIGN + bytes([LAST])
        self.other, self.cut = [], 0

    def at(self, a):
        """the byte of the memory that the chip's address a reaches: the sizes that are no power of 2 (640 KB) end in nothing, the others in mirrors"""
        a -= 0x200000
        n = self.mask
        return a % n if not n & n - 1 else a if a < n else None

    def out(self, p, v):
        if p in (0xC4, 0xC6, 0x7E):
            self.sel[p] = v
        elif p in (0xC5, 0xC7, 0x7F):
            s = self.sel[p - 1]
            part = {0xC5: "0", 0xC7: "1", 0x7F: "w"}[p]
            self.w.append((part, s, v))
            if part == "0" and s == 4:
                if v & 0x80:
                    self.flag = 0
                elif v & 1 and self.fault != "timer":
                    self.flag = 0xC0
            elif part == "w":
                self.reg[s] = v
                if s == 5:
                    self.adr = self.reg[3] << 16 | self.reg[4] << 8 | v
                elif s == 6:
                    if 0x200000 <= self.adr < 0x400000 and self.fault != "ram0" and self.at(self.adr) is not None:
                        self.ram[self.at(self.adr)] = v
                    self.adr = self.adr + 1 & 0x3FFFFF
                    self.cut -= 1
                    if not self.cut:                    # (the machine reset after so many bytes)
                        raise InterruptedError
        else:
            self.other.append((p, v))

    def inp(self, p):
        if p == 0xC4:
            return 0xFF if self.fault == "ffh" else self.flag
        if p == 0x7F and self.fault != "ffh":
            s = self.sel.get(0x7E, 0)
            if s == 6:
                there = self.adr >= 0x200000 and self.fault != "ram0" and self.at(self.adr) is not None
                v = self.ram[self.at(self.adr)] if there else 0xFF
                self.adr = self.adr + 1 & 0x3FFFFF
                if self.latch:
                    v, self.held = self.held, v
                return v
            return self.reg[s] & 0x1F | (0x40 if self.fault == "id" else 0x20) if s == 2 else self.reg[s]
        if p in (0xE6, 0xE7):                           # the system timer (3.911 us a count) and its high byte: 20 us a read
            self.t += 5
            return self.t >> (p - 0xE6) * 8 & 255
        return 0xFF


def run(prefix, fault="", phrases=True, boot=False, kb=2048, st_map=0, ram=None, latch=False, cut=0):
    """x_snd_init of the build: the chip after it, its memory, the CPU. cut: the machine is reset after so many bytes to the wave memory"""
    rom = Path(prefix + ".rom").read_bytes()
    main, snd = labels(prefix + ".labels"), labels(prefix + ".snd.labels")
    m, chip = Mem(rom), Opl4(fault, phrases, kb, ram, latch)
    chip.cut = cut
    c = Cpu(m, chip.out)
    c.inp, c.sp, c.iff = chip.inp, 0xCFC0, 0
    m.bank[0] = main["SND_BANK"]
    m.raw[main["sh_8"]] = main["SND_BANK"]
    m.raw[main["sh_a"]] = m.bank[1]
    m.raw[main["RG9SAV"]] = 0
    m.raw[main["pw_boot"]] = 0 if boot else 1
    m.raw[main["st_map"]] = st_map
    far = labels(prefix + ".far16.labels")              # (the test builds' monitor on the V9958, msx/opl4/pwmon.asm: it writes nothing here)
    if "mn_init" in far:
        c.traps = {far["mn_init"]: lambda c: c.r.update(A=c.r["C"]), far["mn_load"]: lambda c: None}
    try:
        c.call(snd["x_snd_init"])
    except InterruptedError:
        pass
    return chip, m, c, main


def registers(w):
    """a start-up's writes without the wave memory's accesses (its size, its bytes: 03h-06h while 02h's bit 0 is set), which the chip's memory decides"""
    out, mem = [], False
    for p, a, v in w:
        if p == "w" and a == 2:
            mem = bool(v & 1)
        if not (mem and p == "w" and a in (3, 4, 5, 6)):
            out.append((p, a, v))
    return out


def runs(w):
    """the writes as text: PART:FIRST-LAST=VALUE, bank 0 and bank 1 in turn as b"""
    out, i = [], 0
    pair = lambda k: k + 1 < len(w) and w[k][0] == "0" and w[k + 1][0] == "1" and w[k][1:] == w[k + 1][1:]
    while i < len(w):
        p, a, v = w[i]
        n, step = 1, 1
        if pair(i):
            step = 2
            while pair(i + n * 2) and w[i + n * 2][1:] == (a + n, v):
                n += 1
            p = "b"
        elif not (p == "w" and a == 6):
            while i + n < len(w) and w[i + n] == (p, a + n, v) and not pair(i + n):
                n += 1
        out.append(f"{p}:{a:02X}{f'-{a + n - 1:02X}' if n > 1 else ''}={v:02X}")
        i += n * step
    return out


if __name__ == "__main__":
    f = sys.argv[sys.argv.index("--fault") + 1] if "--fault" in sys.argv else ""
    num = lambda name, d: int(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else d
    chip, m, c, main = run(sys.argv[1], f, "--load" not in sys.argv, "--boot" in sys.argv, num("--kb", 2048), num("--map", 0))
    r = runs(chip.w)
    print("\n".join(r))
    print(f"{len(chip.w)} writes, opl_on {m.raw[main['opl_on']]:02X}h, {c.n} instructions, the SCC's {len(m.scc)}, other ports {len(chip.other)}", file=sys.stderr)
