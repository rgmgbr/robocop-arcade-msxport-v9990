"""A small Z80 (nf0, 2026-12-19) for tests of short routines (tests/test_nf0.py runs msx/v9k/v9tail.asm in it): the documented instructions
without the exchange set, I/O but OUT (n),A and IN A,(n) (inp), and no interrupts; an unknown one stops with an error. Flags: S, Z, carry, and the half
carry and parity left alone (nothing here reads them). mem is an object with rd(a) and wr(a, v). (nf4) IX and IY, CPL, NEG, SCF, CCF, the
words between the memory and BC, DE, SP; traps: {address: routine(cpu)}, run in place of what stands there, then RET. (fx58) LD A,I with
the interrupts' state in P/V, which nothing but it and POP AF sets here, for RET PO and its like. (hr1) LD I,A and IM n: i, im. (eq1) OUTI
and OTIR (out). (eq1k) DAA right after an ADD, ADC, SUB, SBC or CP (hf, nf: these alone set them here)."""


class Z80:
    R = "BCDEHLMA"

    def __init__(self, mem, out=None):
        self.m, self.out = mem, out or (lambda p, v: None)
        self.r = dict.fromkeys("ABCDEHL", 0)
        self.cf = self.zf = self.sf = self.pf = self.hf = self.nf = 0
        self.pc = self.sp = 0
        self.iff = 1
        self.i, self.im = 0, 1
        self.n = 0
        self.ix = self.iy = 0
        self.traps = {}
        self.inp = lambda p: 0xFF                                           # IN A,(p): what the port gives

    # --- registers
    def pair(self, k):
        return self.sp if k == "SP" else self.r[k[0]] << 8 | self.r[k[1]]

    def setp(self, k, v):
        v &= 0xFFFF
        if k == "SP":
            self.sp = v
        else:
            self.r[k[0]], self.r[k[1]] = v >> 8, v & 255

    def get(self, i):
        return self.m.rd(self.pair("HL")) if i == 6 else self.r[self.R[i]]

    def put(self, i, v):
        if i == 6:
            self.m.wr(self.pair("HL"), v & 255)
        else:
            self.r[self.R[i]] = v & 255

    def f(self):
        return self.sf << 7 | self.zf << 6 | self.pf << 2 | self.cf

    def imm(self):
        v = self.m.rd(self.pc)
        self.pc = (self.pc + 1) & 0xFFFF
        return v

    def imm2(self):
        return self.imm() | self.imm() << 8

    def push(self, v):
        self.sp = (self.sp - 2) & 0xFFFF
        self.m.wr(self.sp, v & 255)
        self.m.wr(self.sp + 1, v >> 8)

    def pop(self):
        v = self.m.rd(self.sp) | self.m.rd(self.sp + 1) << 8
        self.sp = (self.sp + 2) & 0xFFFF
        return v

    def cond(self, k):
        return [not self.zf, self.zf, not self.cf, self.cf, not self.pf, self.pf, not self.sf, self.sf][k]

    def alu(self, k, v):
        a = self.r["A"]
        if k in (0, 1):
            c = self.cf if k == 1 else 0
            t = a + v + c
            self.hf, self.nf = int((a & 15) + (v & 15) + c > 15), 0
        elif k in (2, 3, 7):
            c = self.cf if k == 3 else 0
            t = a - v - c
            self.hf, self.nf = int((a & 15) - (v & 15) - c < 0), 1
        else:
            t = {4: a & v, 5: a ^ v, 6: a | v}[k]
        self.cf = int(k < 4 and not 0 <= t <= 255 or k == 7 and t < 0)
        self.zf, self.sf = int(t & 255 == 0), t >> 7 & 1
        if k != 7:
            self.r["A"] = t & 255

    def index(self, k):
        """an instruction past DDh (k "ix") or FDh ("iy")"""
        op = self.imm()
        x, y, z, v = op >> 6, op >> 3 & 7, op & 7, getattr(self, k)
        at = lambda: (v + (self.imm() ^ 128) - 128) & 0xFFFF                                                 # noqa: E731
        if op == 0x21:
            v = self.imm2()
        elif op in (0x22, 0x2A):
            a = self.imm2()
            if op == 0x22:
                self.m.wr(a, v & 255)
                self.m.wr(a + 1, v >> 8)
                return
            v = self.m.rd(a) | self.m.rd(a + 1) << 8
        elif op in (0x23, 0x2B):
            v += 1 if op == 0x23 else -1
        elif op in (0x09, 0x19, 0x29, 0x39):
            v += v if op == 0x29 else self.pair(("BC", "DE", "HL", "SP")[op >> 4])
            self.cf = v >> 16
        elif op in (0x34, 0x35):
            a = at()
            t = (self.m.rd(a) + (1 if op == 0x34 else -1)) & 255
            self.m.wr(a, t)
            self.zf, self.sf = int(t == 0), t >> 7
            return
        elif op == 0x36:
            a = at()
            self.m.wr(a, self.imm())
            return
        elif x == 1 and z == 6 and y != 6:
            self.put(y, self.m.rd(at()))
            return
        elif x == 1 and y == 6 and z != 6:
            self.m.wr(at(), self.get(z))
            return
        elif x == 2 and z == 6:
            self.alu(y, self.m.rd(at()))
            return
        elif op == 0xE1:
            v = self.pop()
        elif op == 0xE5:
            self.push(v)
            return
        elif op == 0xE9:
            self.pc = v
            return
        elif op == 0xCB:
            a = at()
            op = self.imm()
            b, t = op >> 3 & 7, self.m.rd(a)
            if op & 7 != 6:
                raise ValueError(f"z80mini: DD CB d {op:02X}h at {self.pc - 4:04X}h")
            if not op >> 6:
                self.m.wr(a, self.shift(b, t))
            elif op >> 6 == 1:
                self.zf = int(not t >> b & 1)
            else:
                self.m.wr(a, t & ~(1 << b) if op >> 6 == 2 else t | 1 << b)
            return
        else:
            raise ValueError(f"z80mini: DD/FD {op:02X}h at {self.pc - 2:04X}h")
        setattr(self, k, v & 0xFFFF)

    def step(self):
        if self.pc in self.traps:
            self.traps[self.pc](self)
            self.pc = self.pop()
            return
        self.n += 1
        op = self.imm()
        x, y, z = op >> 6, op >> 3 & 7, op & 7
        rr = ("BC", "DE", "HL", "SP")[y >> 1]
        if op in (0x00, 0xF3, 0xFB):
            if op:
                self.iff = int(op == 0xFB)
        elif x == 1 and op != 0x76:
            self.put(y, self.get(z))
        elif x == 2:
            self.alu(y, self.get(z))
        elif x == 0 and z == 1:
            if y & 1:
                t = self.pair("HL") + self.pair(rr)
                self.cf = t >> 16
                self.setp("HL", t)
            else:
                self.setp(rr, self.imm2())
        elif x == 0 and z == 3:
            self.setp(rr, self.pair(rr) + (-1 if y & 1 else 1))
        elif x == 0 and z in (4, 5):
            v = (self.get(y) + (1 if z == 4 else -1)) & 255
            self.put(y, v)
            self.zf, self.sf = int(v == 0), v >> 7
        elif x == 0 and z == 6:
            self.put(y, self.imm())
        elif op in (0x07, 0x0F, 0x17, 0x1F):
            a = self.r["A"]
            c = a >> 7 if y in (0, 2) else a & 1
            lo = {0: c, 2: self.cf}.get(y, 0)
            hi = {1: c, 3: self.cf}.get(y, 0)
            self.r["A"] = (a << 1 & 255 | lo) if y in (0, 2) else (a >> 1 | hi << 7)
            self.cf = c
        elif op in (0x10, 0x18, 0x20, 0x28, 0x30, 0x38):
            d = (self.imm() ^ 128) - 128
            if op == 0x10:
                self.r["B"] = (self.r["B"] - 1) & 255
            if op == 0x18 or op == 0x10 and self.r["B"] or op >= 0x20 and self.cond(y - 4):
                self.pc = (self.pc + d) & 0xFFFF
        elif op in (0x32, 0x3A):
            a = self.imm2()
            if op == 0x32:
                self.m.wr(a, self.r["A"])
            else:
                self.r["A"] = self.m.rd(a)
        elif op in (0x22, 0x2A):
            a = self.imm2()
            if op == 0x22:
                self.m.wr(a, self.r["L"])
                self.m.wr(a + 1, self.r["H"])
            else:
                self.setp("HL", self.m.rd(a) | self.m.rd(a + 1) << 8)
        elif op in (0x0A, 0x1A):
            self.r["A"] = self.m.rd(self.pair(rr))
        elif op in (0x02, 0x12):
            self.m.wr(self.pair(rr), self.r["A"])
        elif x == 3 and z == 0:
            if self.cond(y):
                self.pc = self.pop()
        elif x == 3 and z in (1, 5) and not y & 1:
            if rr == "SP":                              # AF
                if z == 5:
                    self.push(self.r["A"] << 8 | self.f())
                else:
                    v = self.pop()
                    self.r["A"], self.sf, self.zf, self.pf, self.cf = v >> 8, v >> 7 & 1, v >> 6 & 1, v >> 2 & 1, v & 1
            elif z == 5:
                self.push(self.pair(rr))
            else:
                self.setp(rr, self.pop())
        elif x == 3 and z in (2, 4) or op in (0xC3, 0xCD):
            a = self.imm2()
            if op in (0xC3, 0xCD) or self.cond(y):
                if z == 4 or op == 0xCD:
                    self.push(self.pc)
                self.pc = a
        elif x == 3 and z == 6:
            self.alu(y, self.imm())
        elif op == 0xC9:
            self.pc = self.pop()
        elif op == 0xE9:
            self.pc = self.pair("HL")
        elif op == 0xEB:
            for p, q in ("DH", "EL"):
                self.r[p], self.r[q] = self.r[q], self.r[p]
        elif op == 0xE3:
            v = self.pop()
            self.push(self.pair("HL"))
            self.setp("HL", v)
        elif op == 0xD3:
            self.out(self.imm(), self.r["A"])
        elif op == 0xDB:
            self.r["A"] = self.inp(self.imm()) & 255
        elif op == 0xCB:
            self.cb(self.imm())
        elif op == 0xED:
            self.ed(self.imm())
        elif op in (0xDD, 0xFD):
            self.index("ix" if op == 0xDD else "iy")
        elif op == 0x2F:
            self.r["A"] ^= 255
        elif op == 0x37:
            self.cf = 1
        elif op == 0x3F:
            self.cf ^= 1
        elif op == 0x27:
            a = self.r["A"]
            d = (6 if self.hf or a & 15 > 9 else 0) + (0x60 if self.cf or a > 0x99 else 0)
            self.cf |= int(a > 0x99)
            a = (a - d if self.nf else a + d) & 255
            self.r["A"], self.zf, self.sf = a, int(a == 0), a >> 7
        else:
            raise ValueError(f"z80mini: {op:02X}h at {self.pc - 1:04X}h")

    def cb(self, op):
        x, y, z = op >> 6, op >> 3 & 7, op & 7
        v = self.get(z)
        if x == 1:
            self.zf = int(not v >> y & 1)
        elif x == 2:
            self.put(z, v & ~(1 << y))
        elif x == 3:
            self.put(z, v | 1 << y)
        else:
            self.put(z, self.shift(y, v))

    def shift(self, y, v):
        """RLC, RRC, RL, RR, SLA, SRA, SRL of v: its new value, the flags set"""
        left = y in (0, 2, 4)
        c = v >> 7 if left else v & 1
        new = {0: c, 1: c, 2: self.cf, 3: self.cf, 4: 0, 5: v >> 7, 7: 0}[y]
        v = (v << 1 & 255 | new) if left else (v >> 1 | new << 7)
        self.cf, self.zf, self.sf = c, int(v == 0), v >> 7
        return v

    def ed(self, op):
        if op in (0x42, 0x52, 0x62, 0x72):
            t = self.pair("HL") - self.pair(("BC", "DE", "HL", "SP")[op >> 4 & 3]) - self.cf
            self.cf, self.zf, self.sf = int(t < 0), int(t & 0xFFFF == 0), t >> 15 & 1
            self.setp("HL", t)
        elif op in (0x4A, 0x5A, 0x6A, 0x7A):            # ADC HL,ss (hw62r)
            t = self.pair("HL") + self.pair(("BC", "DE", "HL", "SP")[op >> 4 & 3]) + self.cf
            self.cf, self.zf, self.sf = t >> 16, int(t & 0xFFFF == 0), t >> 15 & 1
            self.setp("HL", t)
        elif op in (0xA0, 0xB0):
            while True:
                self.m.wr(self.pair("DE"), self.m.rd(self.pair("HL")))
                for k, d in (("DE", 1), ("HL", 1), ("BC", -1)):
                    self.setp(k, self.pair(k) + d)
                if op == 0xA0 or not self.pair("BC"):
                    break
        elif op == 0xB1:                                # CPIR (hw63): Z when A is found, HL past it; the carry kept
            while True:
                t = (self.r["A"] - self.m.rd(self.pair("HL"))) & 255
                self.setp("HL", self.pair("HL") + 1)
                self.setp("BC", self.pair("BC") - 1)
                self.zf, self.sf, self.pf = int(t == 0), t >> 7, int(self.pair("BC") != 0)
                if not t or not self.pf:
                    break
        elif op in (0xA3, 0xB3):                        # OUTI, OTIR (eq1): the carry kept
            while True:
                v = self.m.rd(self.pair("HL"))
                self.setp("HL", self.pair("HL") + 1)
                self.r["B"] = (self.r["B"] - 1) & 255
                self.out(self.r["C"], v)
                self.zf = int(self.r["B"] == 0)
                if op == 0xA3 or self.zf:
                    break
        elif op == 0x44:
            a, self.r["A"] = self.r["A"], 0
            self.alu(2, a)
        elif op == 0x57:                                # LD A,I
            self.r["A"], self.zf, self.sf, self.pf = self.i, int(self.i == 0), self.i >> 7, self.iff
        elif op == 0x47:                                # LD I,A (hr1)
            self.i = self.r["A"]
        elif op in (0x46, 0x56, 0x5E):                  # IM 0, 1, 2 (hr1)
            self.im = {0x46: 0, 0x56: 1, 0x5E: 2}[op]
        elif op & 0xC7 == 0x43:
            a, k = self.imm2(), ("BC", "DE", "HL", "SP")[op >> 4 & 3]
            if op & 8:
                self.setp(k, self.m.rd(a) | self.m.rd(a + 1) << 8)
            else:
                self.m.wr(a, self.pair(k) & 255)
                self.m.wr(a + 1, self.pair(k) >> 8)
        else:
            raise ValueError(f"z80mini: ED {op:02X}h at {self.pc - 2:04X}h")

    def call(self, at, stop=0xFFFF, limit=50_000_000):
        """CALL at: until it returns"""
        self.push(stop)
        self.pc = at
        while self.pc != stop:
            self.step()
            if self.n > limit:
                raise ValueError("z80mini: no end")
