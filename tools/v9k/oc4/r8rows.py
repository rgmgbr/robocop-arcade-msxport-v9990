"""r8rows.py (oc4, 2026-12-23): the sprites on the window's lines in round 8, and a watch over the crowd's gate (msx/v9k/v9gate8.inc) in the small machine, tick by tick. A module: lines(...) for
tools/v9k/oc4/r8wait.py, Watch for tests/test_oc4.py.

The sprites by line are step oc3's (build/archive/oc3/lines.txt: the most in any picture; its $.. rows, by lines), so a line can hold fewer than told, never more."""
import collections

FLOORS = (1248, 1136, 1008, 880, 752, 624, 480)
# rows: (the first line from its y, the line after its last, how many)
ALIVE = {0x01: ((-64, -52, 1), (-52, 14, 2)), 0x02: ((-64, 14, 2),), 0x0F: ((-56, -46, 3), (-46, -32, 4), (-32, 10, 2)), 0x1C: ((-48, -32, 1), (-32, 0, 2)), 0x1D: ((-64, -48, 1), (-48, 6, 2), (6, 12, 1)),
         0x2B: ((-64, -48, 1), (-48, 2, 2), (2, 10, 1))}
DYING = {0x01: ((-48, -16, 2), (-16, 2, 4)), 0x02: ((-64, 2, 2),), 0x0F: ((-54, -48, 1), (-48, -32, 2), (-32, 2, 3)), 0x1C: (), 0x1D: ((-64, -48, 1), (-48, -32, 2), (-32, -16, 3), (-16, 2, 4)),
         0x2B: ((-48, -16, 2), (-16, 2, 4))}
FLAME = ((-32, 0, 2),)                                                      # (two more in the flame's state)
HIS, CAGE, BOOM, SPARK, SHOT = ((-64, -32, 2), (-32, -25, 3), (-25, 8, 2)), ((-71, 9, 2),), ((-48, 2, 3),), ((-24, 26, 3),), ((-8, 8, 1),)
POWER = [281, 648]                                                          # (oc7) the camera's y, first and last, at which POWER's five are names of layer A: msx/v9k/v9hud8.asm
SOLID = {0: ((-24, 10, 3),), 1: ((-24, 10, 4),), 2: ((-24, 10, 4),), 3: ((-24, 10, 2),), 4: ((-24, 10, 4),)}


def put(a, rows, y):
    for lo, hi, k in rows:
        for q in range(max(0, y + lo), min(212, y + hi)):
            a[q] += k


def bottom(cy, fight):
    """the sprites of the HUD's bottom group on each of its lines: POWER five; in the fight with ENEMY seven where layer A is the robots', up to twelve under it (the group's other stretch); less POWER's
    five where layer A shows them"""
    if fight and cy < 512:
        return 7
    return (12 if fight else 5) - (5 if POWER[0] <= cy <= POWER[1] else 0)


def lines(cx, cy, y, lifts, hud, solids, objs, shots, booms):
    """(the most on a line of what never gives way, the most of everything, how many of the crowd the window shows). The arcade's camera, his y, the cages' places, the HUD's bottom group's sprites,
    the numbers of the pickups and the crate that are there, the crowd (x, y, type, dead, act), the shots and bombs (x, y, a spark), the explosions (x, y)"""
    line = lambda v: v - cy - 36                                                                                                  # noqa: E731
    inside = lambda x, v, m=16: cx - m < x < cx + 256 + m and -8 < line(v) < 212 + 48                                             # noqa: E731
    stay, soft, shown = [0] * 212, [0] * 212, 0
    put(stay, ((0, 16, 8), (16, 32, 6), (196, 212, hud)), 0)
    put(stay, HIS, line(y))
    for x, v in lifts:
        if cx - 17 < x < cx + 256 + 15:
            put(stay, CAGE, line(v))
    for i in solids:
        x, v = ((759, 999), (759, 871), (264, 871), (688, 607), (264, 615))[i]
        if cx - 16 < x < cx + 272:
            put(stay, SOLID[i], line(v))
    for o in objs:
        if o.type not in ALIVE or not inside(o.x, o.y):
            continue
        shown += not o.dead
        put(stay, (DYING if o.dead else ALIVE)[o.type], line(o.y))
        if o.type == 0x1C and o.act == 5 and not o.dead:
            put(soft, FLAME, line(o.y))
    for x, v, spark in shots:
        if inside(x, v):
            put(soft, SPARK if spark else SHOT, line(v))
    for x, v in booms:
        if inside(x, v, 40):
            put(soft, BOOM, line(v))
    return max(stay), max(u + v for u, v in zip(stay, soft)), shown


def place(r):
    """a record's x, and the y of the floor where he will stand (the one at 639 falls through 6F into 5F)"""
    y = r[8] | r[9] << 8
    return r[6] | r[7] << 8, 751 if y == 639 else y


def comes_wrong(r, k, new, cx):
    """what is wrong with who has come in after waiting: he stands inside the window (its doors and the sniper have places of their own)"""
    typ, var = r[0], r[13]
    if new and not any(not cx + 6 < o.x < cx + 250 for o in new) and var < 0xFE and typ != 0x0F:
        return f"record {k + 1} (${typ:02X}) comes in at {[(o.x, o.y) for o in new]}"
    return None


class Watch:
    """a course in the small machine, a call a tick (c, tools/v9k/oc2/r8pilot.py's, has read the tick): .ticks; .waited, the records that have waited; .shown, those of them who waited while the
    window had their floor; .came, how many of them came in; .faults, who came in inside the window; .over16, the ticks with a line over 16 of what stays, by floor in .where; .places, the most
    of the enemies' shots and the robots' bombs at once"""

    def __init__(self, m, c):
        g = m.b.g
        self.m, self.c, self.g = m, c, g
        self.waited, self.shown, self.faults, self.where = set(), set(), [], collections.Counter()
        self.ticks = self.came = self.over16 = self.places = 0
        self.recs, self.here = None, {}

    def tick(self):
        m, c, g = self.m, self.c, self.g
        if self.recs is None:
            at = m.peek("st_sbank") * 8192
            self.recs = [m.b.rom[at + 17 * k:at + 17 * k + 17] for k in range(m.peek("st_sn"))]
        self.ticks += 1
        cx, cy, hud = c.cam, c.cy, bottom(c.cy, c.ed >= 2)
        now = {m.peek(g["W5_L"] + i) & 127 for i in range(m.peek("W7_N"))}
        self.waited |= now
        self.shown |= {k for k in now if 0 <= (self.recs[k][8] | self.recs[k][9] << 8) - cy - 36 < 256}
        for k in set(self.here) - now:
            y = place(self.recs[k])[1]
            new = [o for o in c.objs if o.type == self.recs[k][0] and abs(o.y - y) < 30 and o.slot not in self.here[k]]
            self.came += bool(new)
            bad = comes_wrong(self.recs[k], k, new, cx)
            if bad:
                self.faults.append(f"{bad} at tick {c.n}, camera ({cx}, {cy})")
        slots = {o.slot for o in c.objs}
        self.here = {k: slots for k in now}
        w = lambda a: m.peek(a, 2)                                                                                                # noqa: E731
        lifts = [(w(g["LF_RAM"] + g["LF_LEN"] * i + 2), w(g["LF_RAM"] + g["LF_LEN"] * i + 4)) for i in range(6)]
        solids = [i for i in range(5) if m.peek(g["H_BLK"] + g["SDO_ST"] + i)]
        e = [g["eb_tab"] + 16 * i for i in range(g["EB_N"])]
        e = [a for a in e if m.peek(a)]
        d = [g[f"DBM_S{i}"] for i in range(g["DBM_N6"])]
        d = [a for a in d if m.peek(a) == g["DBM_T"]]
        self.places = max(self.places, sum(1 for a in e if m.peek(a) < g["GR_FLY"]) + len(d))
        stay, _, _ = lines(cx, cy, c.y, lifts, hud, solids, c.objs, (), ())
        if stay > 16:
            self.over16 += 1
            self.where[next((i + 1 for i, y in enumerate(FLOORS) if c.y > y - 56), 7)] += 1
