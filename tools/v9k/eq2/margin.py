#!/usr/bin/env python3
"""How far each round is from going wrong on a slower or a faster machine (eq2m, 2026-12-21): reads the runs of tools/v9k/eq1/soak.tcl made with ::sk_margin 1
(tools/v9k/eq2/margin.tcl has the logs' form), at several paces of the R800 (soak.tcl's key "speed"), and puts each round beside round 1.

    margin.py --judge RUN...         each run's figures by round, into RUN/margin.json and on the screen: the rules of docs/HW_V9990.md that it left (tools/v9k/hv1/chip.py),
                                     the soak's own faults (tools/v9k/eq1/soak.py) and the room that was left. --tidy: the run's big logs are deleted after it
    margin.py --watch OUT... [S]     judges each run of these lists as it ends (and tidies it), until each has its ALL or nothing has come for S seconds (900)
    margin.py --table OUT...         the runs judged so far: for each round the pace at which it first leaves a rule that it keeps at 100 %, then figure by figure
    margin.py --md OUT...            the same figures as Markdown tables, a round a row and a pace a column
    margin.py --torn OUT.png PREFIX...   pictures of a run played again with ::mg_drawat: as the beam drew it, as it was meant, the dots that differ in red
    margin.py --prof RUN...          where the program was in the stretches of ::mg_prof: routine after routine, the V9990's lines, whether the interrupts were off (over 0.1 s: each one's share)
    margin.py --same RUN RUN...      runs of one plan whose power-on memories differ: the logic's states, the pictures (what is shown: margin.see), the sound's writes, the
                                     sound itself where it was recorded (::mg_wav), the frames' work, against the first run's; exit 1 at any difference
The figures of the play (flow 0, no window), by round:
    pps      pictures a second;  hold: the frames that a picture stayed: the share of 2 or less, 3, 4, 5 or more; the longest
    slow     the share of the logic's ticks that did not come in time (a tick each second frame): the game in slow motion
    work     milliseconds that a picture takes of the R800's time, its ticks included (a picture in two frames has 33.4)
    end      the line at which the blank's work of a new picture ended (0: the picture's last line is over; 50: the next one's first line begins): mean, 99 of 100 under, most;
             over: how many ended after line 49.5, what they wrote after the beam had come to it (bytes of the sprites' table, of names in the window: seen), the first one's
             second, how many of them wrote such bytes
    lead     the names written while the picture was drawn: the least lines before the beam came to their row; how many
    wait     the line at which the interrupt of a new picture's frame was acknowledged (0 meant): 999 of 1000 under, the latest, how many
    sat      the line at which the sprites' table of a new picture was out: 999 of 1000 under, the latest; from 50 on the picture's first lines have the old one's
    vbl      the effects' part of the V9958's frame interrupt (msx/isr.asm pcm_vbl_go: a refill, then the sounds asked for): the share of those of 20, 30 and 40 lines or
             more, the longest; the pictures in a million whose sprites it would make late, by calculation (the two video chips at every phase of each other)
    pal      the frame's palette run in the blank (lines 15 to 35; 36 on is the drawn border): its latest start and end
    none     frames without that run between two that have it (it came when the blank was over and was left out: the bottom band's colours stay in the scene), the first one's second
    band     how many lines late a band of the HUD's colours by lines ran (3 are to spare): its bands, those 1, 2, 3 late, those over 3 (seen), the most; cut: bands left amid
    dot      master clocks after a line's end of the palette's bytes there: least and most (the true blank 60 to 288), how many before it, after it, of how many, and those
             past the left border, in the next line's picture (from 344 on)
    fx       an effect's ring on the SCC: the least lines between a sample's writing and its playing (10 are meant; under 0 the old sample is heard); the refills with
             samples too late; all of them; the least lines between an old sample's end and the writing over it; the refills with samples too early; the wrong samples; all of them;
             the refills that came after one had been lost (the effect goes on 50 lines behind for each, rough to its end)
    ring     how often the ring's filler ran (each time some 0.2 to 0.3 ms of the R800's, with its line interrupt), over all of the round's frames, an effect playing or not; those frames
    tick     the longest time between two ticks of the music, ms, to 2 ms under 25 (16.7 is right); how many over 25; all
    opl      the shortest time between two accesses of the OPL4's FM and wave part, microseconds (the chip wants 1.65 and 2.60, its busy flag asked or not)
"""
import collections
import json
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
T = HERE.parent
sys.path[:0] = [str(HERE), str(T / "eq1"), str(T / "hv1"), str(T / "bn2"), str(T.parent), str(T)]
import chip  # noqa: E402
import soak  # noqa: E402

ROUNDS = {"1.1": "round 1", "2.2": "round 2", "255.3": "the bonus round", "4.4": "round 4", "3.5": "round 5"}
PLAY = {"255.3": 2}                              # V9_HOLD in a round's play: 0; the range has a frame routine of its own and leaves it at 2
FRAME = 262 * 1368 / 21477.27                   # ms
SPARE = 3                                       # lines a band may be late unseen (docs/HW_V9990.md rule 7)
BLANK_END, PICTURE = 36, 49.5
LOST = 35                                       # an effect's refill so many lines late or more: one before it (50 lines each) never came
LEFT_END = 344                                  # master clocks after a line's end: the left border's (docs/HW_V9990.md: 288 to 344), then the next line's first dot
BIG = ("margin.fr", "chip.frames", "chip.crc", "chip.first", "fm.txt", "bn_log.txt")


def pct(v, p):
    s = sorted(v)
    return s[min(len(s) - 1, int(len(s) * p))] if s else None


class Frames:
    """margin.fr, by columns"""
    def __init__(self, d):
        self.rows = []
        for ln in (Path(d) / "margin.fr").read_text().splitlines():
            f = ln.split()
            if len(f) != 17:
                continue
            his = [] if f[16] == "-" else [h.split(":") for h in f[16].split(",")]
            self.rows.append((float(f[0]), f[1], int(f[2]), int(f[3]), float(f[4]), int(f[5]), float(f[6]), float(f[7]), float(f[8]), int(f[9]), int(f[10]), int(f[11]), int(f[12]),
                              int(f[13]), int(f[14]), float(f[15]), his))

    def stretches(self, w):
        """the play's stretches of a round: rows one after another with no window and no end asked"""
        out, cur = [], []
        for r in self.rows:
            if r[1] == w and r[2] == 0 and r[3] == PLAY.get(w, 0):
                cur.append(r)
            elif cur:
                out.append(cur)
                cur = []
        return [s for s in out + [cur] if len(s) > 30]


def windows(rows):
    """the stretches out of the play: [round, flow, hold (msx/v9k/v9r.asm v9_irq, V9_HOLD: 1 an opening, 2 out of the play), frames], in their order"""
    out = []
    for r in rows:
        k = [r[1], r[2], r[3]]
        if out and out[-1][:3] == k:
            out[-1][3] += 1
        else:
            out.append(k + [1])
    return [x for x in out[1:-1] if x[1] or x[2] != PLAY.get(x[0], 0)]         # (the run's first and last stretch are cut)


def read(d):
    """margin.sites by kind, margin.ev"""
    sites = collections.defaultdict(list)
    for ln in (Path(d) / "margin.sites").read_text().splitlines():
        k, v = ln.split(" : ")
        k = k.split()
        sites[k[0]].append((k[1:], v.split()))
    return sites, [ln.split() for ln in (Path(d) / "margin.ev").read_text().splitlines()]


def effects(sprites, parts, longest):
    """sprites [(line at which the table was out, pictures)], parts [(lines that the effects' part took, how many)]: "vbl"'s figures. The chance: the interrupt comes amid the table
    (from line 2 to its undisturbed end, 14 at the most: 125 entries), makes it so much later, and line 227's palette run (lines 15 to 24) goes before what is left"""
    n = sum(c for _, c in parts)
    over = lambda k: sum(c for d, c in parts if d >= k) / n  # noqa: E731
    base = [(b + .5, c) for b, c in sprites if b < 14]
    chance = sum(c * max(0, b - 2) / 262 * over(50 - 9 - b) for b, c in base) / max(1, sum(c for _, c in base))
    return [round(100 * over(20), 3), round(100 * over(30), 3), round(100 * over(40), 3), longest, round(chance * 1e6, 1), n]


def sounds(o, w, sites, ev):
    """a round's figures of the sound, into o"""
    for k, v in sites["F"]:
        if k[0] == w:
            o["fx"] = [float(v[1]), int(v[3]), int(v[0]), float(v[2]), int(v[4]), int(v[5]), int(v[6]), sum(int(n) for b, n in (x.split(":") for x in v[7:]) if int(b) <= -LOST)]
    for kind, name in (("I", "wait"), ("S", "sat")):
        for k, v in sites[kind]:
            if k[0] != w:
                continue
            h = sorted((int(b), int(n)) for b, n in (x.split(":") for x in v[2:]))
            n, top = sum(c for _, c in h), 0
            for b, c in h:
                top += c
                if top * 1000 >= n * 999:
                    break
            o[name] = [b, float(v[1]), n]
            if kind == "I":
                continue
            for q, x in sites["V"]:
                if q[0] == w:
                    o["vbl"] = effects(h, [(2 * int(b) + 1, int(c)) for b, c in (y.split(":") for y in x[2:])], float(x[1]))
    for k, v in sites["N"]:
        if k[0] == w:
            o["lead"] = [float(v[1]), int(v[0])]
    for k, v in sites["M"]:
        if k[0] == w:
            gap = [float(e[5]) for e in ev if e[1] == "MU" and e[2] == w and e[3:5] == ["0", str(PLAY.get(w, 0))]]      # (the play's: a set-up and an opening have longer ones)
            o["tick"] = [max(gap, default=max((2.0 * int(b) + 2 for b in (x.split(":")[0] for x in v[2:]) if int(b) < 13), default=0)), len(gap), int(v[0])]


def figures(d):
    """{round: its figures}"""
    fr = Frames(d)
    sites, ev = read(d)
    out = {}
    for w, name in ROUNDS.items():
        st = fr.stretches(w)
        rows = [r for s in st for r in s]
        if len(rows) < 120:
            continue
        o = out[name] = {"seconds": round(len(rows) * FRAME / 1000, 1)}
        gaps, ticks, idle, pics = [], 0, 0.0, 0
        for s in st:
            last = None
            for a, b in zip(s, s[1:]):
                if b[13] != a[13] or w in PLAY and b[5] and b[6] >= 0:        # (the range counts its pictures itself)
                    if last is not None:
                        gaps.append((round((b[0] - last) * 1000 / FRAME), b[0]))
                    last = b[0]
            ticks += s[-1][14] - s[0][14]
            idle += s[-1][15] - s[0][15]
            pics += s[-1][13] - s[0][13]
        n = max(1, len(gaps))
        o["pps"] = round(len(gaps) / (sum(g for g, _ in gaps) * FRAME / 1000), 2) if gaps else 0
        o["hold"] = [round(100 * sum(1 for g, _ in gaps if c(g)) / n, 1) for c in (lambda g: g <= 2, lambda g: g == 3, lambda g: g == 4, lambda g: g > 4)]
        o["longest"] = max(gaps, default=(0, 0))
        if w != "255.3":
            o["slow"] = round(100 * (1 - 2 * ticks / sum(len(s) - 1 for s in st)), 1)
            o["work"] = round((sum(s[-1][0] - s[0][0] for s in st) * 1000 - idle) / max(1, pics), 1)
        ends = [(r[6], r) for r in rows if r[5] and r[6] >= 0]
        if ends:
            e = [x for x, _ in ends]
            over = [r for x, r in ends if x >= PICTURE]
            o["end"] = [round(sum(e) / len(e), 1), pct(e, .99), max(e), len(e)]
            o["over"] = [len(over), sum(r[10] for r in over), sum(r[11] for r in over), over[0][0] if over else None, sum(1 for r in over if r[10] + r[11])]
        p = [r for r in rows if r[9]]
        if p:
            o["pal"] = [max(r[7] for r in p), max(r[8] for r in p), sum(1 for r in p if r[8] >= BLANK_END), len(p)]
            gone = [b[0] for s in st for a, b, c in zip(s, s[1:], s[2:]) if a[9] and not b[9] and c[9]]
            o["none"] = [len(gone), gone[0] if gone else None]
        o["vi"] = max(r[4] for r in rows)
        # the bands: those with palette bytes, by the line asked for
        late, cut, size, worst = collections.Counter(), 0, collections.defaultdict(collections.Counter), None
        for r in rows:
            for h in r[16]:
                if int(h[2]) and h[4] != "-":
                    size[h[0]][int(h[2])] += 1
        usual = {k: {b for b, c in v.items() if c * 50 >= sum(v.values())} for k, v in size.items()}
        for r in rows:
            for h in r[16]:
                if not int(h[2]) or h[4] == "-":
                    continue
                n_ = int(h[4])
                late[max(0, n_)] += 1
                if worst is None or n_ > worst[0]:
                    worst = (n_, r[0], h[0])
                cut += int(h[2]) not in usual[h[0]] and int(h[2]) < max(usual[h[0]], default=0)
        if worst:
            o["band"] = [sum(late.values()), late[1], late[2], late[3], sum(c for k, c in late.items() if k > SPARE), worst[0], worst[1], worst[2]]
            o["cut"] = cut
        dots = [v for k, v in sites["W"] if k[0] == w]
        if dots:
            seen = sum(int(c) for v in dots for b, c in (x.split(":") for x in v[5:]) if int(b) * 12 >= LEFT_END)
            o["dot"] = [min(int(v[1]) for v in dots), max(int(v[2]) for v in dots), sum(int(v[3]) for v in dots), sum(int(v[4]) for v in dots), sum(int(v[0]) for v in dots), seen]
        sounds(o, w, sites, ev)
        n = sum(1 for r in fr.rows if r[1] == w)
        for k, v in sites["E"]:
            if k[0] == w:
                o["ring"] = [round(int(v[0]) / n, 2), n]
        r13 = [(float(v[1]), float(v[2]), int(v[0])) for k, v in sites["R"] if k[0] == w and k[1] == "R13"]
        if r13 and w == "255.3":
            o["r13"] = [min(x[0] for x in r13), max(x[1] for x in r13), sum(x[2] for x in r13)]
    opl = {" ".join(k): float(v[1]) for k, v in sites["O"]}
    return out, opl


def place(text):
    """the round that a verdict's text names"""
    m = re.match(r"(?:microseconds: )?(round \d|the bonus round|the front|the range|map \d+ round \d+)", text)
    return {"the range": "the bonus round"}.get(m[1], m[1]) if m else "the run"


def judge(d, quiet=False):
    d = Path(d)
    r, faults, fig = soak.judge(d)
    by, opl = figures(d)
    out_of_play = windows(Frames(d).rows)
    rules = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, ""]))
    if (d / "chip.sites").exists():
        pre = r.plan["prefix"]
        bad = chip.judge(d, [(pre, soak._names.setdefault(pre, chip.Names(pre)))])[2]
        for n, l in bad.items():
            for c, t in l if n else ():
                e = rules[place(t)][str(n)]
                e[0] += c
                e[1] = t if not e[1] else e[1]
    others = collections.defaultdict(list)
    for k, t, s in faults:
        if not k.startswith("rule "):
            others[place(s) if place(s) != "the run" else r.place(t) if t is not None else "the run"].append([k, t, s])
    o = {"plan": r.plan, "seconds": r.end, "rounds": by, "opl": opl, "windows": out_of_play, "rules": {k: dict(v) for k, v in rules.items()}, "others": dict(others),
         "played": [(t, v) for t, v in r.ev["R"]], "whole": r.whole, "stack": fig.get("stack", {}), "silence": fig.get("silence", 0), "deaths": fig.get("deaths", 0)}
    (d / "margin.json").write_text(json.dumps(o))
    if not quiet:
        show(d, o)
    return o


def show(d, o):
    p = o["plan"]
    print(f"== {d}: {p.get('machine')} {p.get('build')} {p.get('style')} round {p.get('round')} speed {p.get('speed', 100)} fill {p.get('fill', 'rand')}, {o['seconds']:.0f} s, "
          f"rounds {' '.join(v[1] + '@' + format(t, '.0f') for t, v in o['played'])}, {o['deaths']} deaths, the music silent for {o['silence']:.1f} s, stack {o['stack']}, opl {o['opl']}")
    for n, f in o["rounds"].items():
        print(f"  {n}: " + "; ".join(f"{k} {v}" for k, v in f.items()))
    for n, f in o["rules"].items():
        print(f"  LEFT {n}: " + "; ".join(f"rule {k}: {c} ({t})" for k, (c, t) in sorted(f.items(), key=lambda x: int(x[0]))))
    for n, f in o["others"].items():
        print(f"  {n}: " + "; ".join(f"{k} at {t if t is None else round(t, 2)}: {s}" for k, t, s in f[:4]) + (f" and {len(f) - 4} more" if len(f) > 4 else ""), flush=True)


def tidy(d, keep=()):
    for f in Path(d).iterdir():
        if (f.name in BIG or ".v9" in f.name) and f.name not in keep:
            f.unlink()


def watch(outs, quiet=900):
    outs, last, over = [Path(o) for o in outs], time.time(), 0
    while True:
        new = [p.parent for o in outs for p in sorted(o.glob("s*/bn.done")) if not (p.parent / "margin.json").exists()]
        for d in new:
            judge(d)
            if not list(d.glob("margin.keep")) and "fill" not in d.parent.name:         # (the power-on contents' runs are compared whole: --same)
                tidy(d)
            last = time.time()
        if not new:
            over += all((o / "ALL").exists() for o in outs)
            if over > 2:
                return 0
            if time.time() - last > quiet:
                print(f"nothing has ended for {quiet} s")
                return 4
            time.sleep(5)


# --- the table
# what a round may leave besides the rules by number: a name, its share in a run's figures of that round (0: kept), the most that still counts as kept
LIMITS = (("the picture's work ends in the picture", lambda f: 100 * f["over"][0] / f["end"][3] if "over" in f else 0, 0, "% of the pictures"),
          ("... and writes there what the beam has met", lambda f: 100 * f["over"][4] / f["end"][3] if "over" in f else 0, 0, "% of the pictures"),
          ("line 227's palette run ends in the border", lambda f: 100 * f["pal"][2] / f["pal"][3] if "pal" in f else 0, 0, "% of the frames"),
          ("a band over its three lines late", lambda f: 100 * f["band"][4] / f["band"][0] if "band" in f else 0, 0, "% of the bands"),
          ("a band left amid", lambda f: 100 * f.get("cut", 0) / f["band"][0] if "band" in f else 0, 0, "% of the bands"),
          ("a band's palette byte out of the line's blank", lambda f: 100 * (f["dot"][2] + f["dot"][3]) / f["dot"][4] if "dot" in f else 0, 0, "% of the bytes"),
          ("a band's palette byte in the picture itself", lambda f: 100 * f["dot"][5] / f["dot"][4] if "dot" in f else 0, 0, "% of the bytes"),
          ("an effect's samples written after their turn", lambda f: 100 * f["fx"][1] / f["fx"][2] if "fx" in f and f["fx"][2] else 0, 0, "% of the refills"),
          ("an effect's refill lost, the rest of it behind", lambda f: 100 * f["fx"][7] / f["fx"][2] if "fx" in f and f["fx"][2] else 0, 0, "% of the refills"),
          ("an effect's samples written over unplayed ones", lambda f: 100 * f["fx"][4] / f["fx"][2] if "fx" in f and f["fx"][2] else 0, 0, "% of the refills"),
          ("a music tick over 25 ms", lambda f: 100 * f["tick"][1] / f["tick"][2] if "tick" in f and f["tick"][2] else 0, 0, "% of the ticks"),
          ("the game in slow motion", lambda f: f.get("slow", 0), 1.0, "% of the ticks lost"),
          ("pictures held over four frames", lambda f: f["hold"][3], 0, "% of the pictures"))


def shares(by, s, n):
    """a pace's runs of a round: {limit: the share, weighed by the seconds}"""
    f = [o["rounds"][n] for v in by[s].values() for _, o in v if n in o["rounds"]]
    sec = sum(x["seconds"] for x in f)
    return {k: sum(g(x) * x["seconds"] for x in f) / sec for k, g, _, _ in LIMITS} if sec else None


def first(by, speeds, left):
    """for each round and each rule or limit kept at 100 %: the first pace below it and above it that leaves it"""
    print("\nthe pace at which each round first leaves what it keeps at 100 % (- : at none that was run):")
    for n in ROUNDS.values():
        at = {s: shares(by, s, n) for s in speeds}
        have = [s for s in speeds if at[s] is not None]
        if 100 not in have:
            continue
        print(f"{n}, run at {' '.join(map(str, have))} %")
        slow, fast = [s for s in reversed(have) if s < 100], [s for s in have if s > 100]
        for k in sorted(left[n], key=lambda x: (x.split()[0] != "rule", x)):
            if left[n][k][100]:
                print(f"    {k:46s} left at 100 % already: " + " ".join(f"{s}%:{left[n][k][s]}" for s in have))
                continue
            f = [next((s for s in l if left[n][k][s]), None) for l in (slow, fast)]
            print(f"    {k:46s} slower: {f[0] or '-'}  faster: {f[1] or '-'}   " + " ".join(f"{s}%:{left[n][k][s]}" for s in have))
        for k, _, most, unit in LIMITS:
            f = [next((s for s in l if at[s][k] > most), None) for l in (slow, fast)]
            told = " ".join(f"{s}%:{at[s][k]:.3g}" for s in have)
            if at[100][k] > most:
                print(f"    {k:46s} at 100 % already: {told} {unit}")
            elif any(f):
                print(f"    {k:46s} slower: {f[0] or '-'}  faster: {f[1] or '-'}   {told} {unit}")


def passages(by, speeds):
    """how many frames each way out of the play took, by pace: the same place, flow and hold"""
    at = collections.defaultdict(lambda: collections.defaultdict(list))
    for s in speeds:
        for _, o in (x for v in by[s].values() for x in v):
            for w, f, h, n in o.get("windows", ()):
                at[w, f, h][s].append(n)
    print("\nout of the play: the frames that each kind of stretch took (the middle one of so many), by pace:")
    for k in sorted(at, key=lambda x: (list(ROUNDS).index(x[0]) if x[0] in ROUNDS else 9, x)):
        if 100 in at[k] and sum(map(len, at[k].values())) > len(at[k]) - 1:
            print(f"  {ROUNDS.get(k[0], k[0]):16s} flow {k[1]:<3d} hold {k[2]}  " + "  ".join(f"{s}%: {sorted(at[k][s])[len(at[k][s]) // 2]} ({len(at[k][s])})" for s in speeds if at[k][s]))


def judged(outs):
    """each judged run's folder and figures, the sound's read anew from the logs that stay"""
    for x in outs:
        for p in sorted(Path(x).glob("**/margin.json")):
            o = json.loads(p.read_text())
            if (p.parent / "margin.sites").exists():
                logs = read(p.parent)
                for w, n in ROUNDS.items():
                    if n in o["rounds"]:
                        sounds(o["rounds"][n], w, *logs)
            yield p.parent, o


def load(outs):
    """{pace: [each judged run's figures]}"""
    by = collections.defaultdict(list)
    for _, o in judged(outs):
        by[int(o["plan"].get("speed", 100))].append(o)
    return by


def md(outs):
    """the figures of the play as Markdown tables, a round a row and a pace a column, for a report"""
    by = load(outs)
    speeds = sorted(by)
    get = lambda n, s: [o["rounds"][n] for o in by[s] if n in o["rounds"]]  # noqa: E731

    def mean(f, k, i=None):
        f = [x for x in f if k in x]
        return sum((x[k] if i is None else x[k][i]) * x["seconds"] for x in f) / max(1e-9, sum(x["seconds"] for x in f)) if f else None

    def share(f, k, i, j):
        f = [x for x in f if k in x]
        return 100 * sum(x[k][i] for x in f) / max(1, sum(x[k][j] for x in f)) if f else None

    def most(f, k, i, g=max):
        f = [x[k][i] for x in f if k in x]
        return g(f) if f else None
    def works(f, i):
        f = [x for x in f if "end" in x]
        return 100 * sum(x["over"][i] for x in f) / sum(x["end"][3] for x in f) if f else None

    def share3(f, i):
        f = [x["vbl"] for x in f if "vbl" in x]
        return sum(x[i] * x[5] for x in f) / sum(x[5] for x in f) if f else None
    num = lambda v, d=1: "-" if v is None else f"{v:.{d}f}".rstrip("0").rstrip(".") if d else f"{v:.0f}"  # noqa: E731
    tables = (
        ("Seconds of play looked at", lambda f: num(sum(x["seconds"] for x in f), 0)),
        ("Pictures a second; the longest that one stood, in frames of 1/60 s", lambda f: f"{num(mean(f, 'pps'))}; {most(f, 'longest', 0)}"),
        ("The logic's ticks lost, % (the game in slow motion)", lambda f: num(mean(f, "slow"))),
        ("The R800's time for a picture and its ticks, ms (33.4 is two frames)", lambda f: num(mean(f, "work"))),
        ("The blank's work of a new picture: the line at which it ended, 99 of 100 and the latest (from 50 on in the picture); % that ended there; % that wrote there what the beam had met (seen)",
         lambda f: f"{num(most(f, 'end', 1), 0)}, {num(most(f, 'end', 2), 0)}; {num(works(f, 0), 2)}; {num(works(f, 4), 2)}"),
        ("The names of new columns that were written while the picture was drawn: the least lines before the beam came to their row; how many", lambda f: f"{num(most(f, 'lead', 0, min))}; {sum(x['lead'][1] for x in f if 'lead' in x)}"),
        ("The interrupt of a new picture's frame: the line at which it was acknowledged, 999 of 1000 and the latest", lambda f: f"{num(most(f, 'wait', 0), 0)}, {num(most(f, 'wait', 1), 0)}"),
        ("The sprites' table of a new picture: the line at which it was out, 999 of 1000 and the latest (from 50 on in the picture: torn)", lambda f: f"{num(most(f, 'sat', 0), 0)}, {num(most(f, 'sat', 1), 0)}"),
        ("The effects' part of the V9958's frame interrupt, which can come amid that table: % of 20 lines or more; % of 30 or more; the longest; the pictures in a million that would be torn by it, by calculation",
         lambda f: f"{num(share3(f, 0), 2)}; {num(share3(f, 1), 3)}; {num(most(f, 'vbl', 3), 0)}; {num(share3(f, 4))}"),
        ("Line 227's palette run: the latest end (from 36 on in the border); % that ended there; frames without it",
         lambda f: f"{num(most(f, 'pal', 1))}; {num(share(f, 'pal', 2, 3), 2)}; {sum(x['none'][0] for x in f) if all('none' in x for x in f) else '?'}"),
        ("The colour bands: % late by 1 to 3 lines (unseen); % later (seen); the latest",
         lambda f: f"{num(100 * sum(sum(x['band'][1:4]) for x in f if 'band' in x) / max(1, sum(x['band'][0] for x in f if 'band' in x)))}; {num(share(f, 'band', 4, 0), 3)}; {most(f, 'band', 5)}"),
        ("Their palette bytes: master clocks after the line's end, least to most (60 to 288 is the blank); % out of it; % in the picture itself (from 344 on)",
         lambda f: f"{most(f, 'dot', 0, min)} to {most(f, 'dot', 1)}; {num(100 * sum(x['dot'][2] + x['dot'][3] for x in f if 'dot' in x) / max(1, sum(x['dot'][4] for x in f if 'dot' in x)), 2)}; {num(share(f, 'dot', 5, 4), 2)}"),
        ("An effect's samples: the least lines between a refill and its playing (10 meant); % of the refills with samples too late; % with samples written over unplayed ones; % after a lost one; % of the samples wrong",
         lambda f: f"{num(most(f, 'fx', 0, min))}; {num(share(f, 'fx', 1, 2))}; {num(share(f, 'fx', 4, 2))}; {num(share(f, 'fx', 7, 2), 2)}; {num(share(f, 'fx', 5, 6), 2)}"),
        ("The ring's filler: how often it ran, over all of the round's frames, an effect playing or not (0.2 to 0.3 ms of the R800's each); the frames",
         lambda f: f"{num(sum(x['ring'][0] * x['ring'][1] for x in f if 'ring' in x) / sum(x['ring'][1] for x in f if 'ring' in x))}; {sum(x['ring'][1] for x in f if 'ring' in x)}" if any("ring" in x for x in f) else "-"),
        ("The longest time between two ticks of the music, ms (16.7 meant); how many over 25", lambda f: f"{num(most(f, 'tick', 0))}; {sum(x['tick'][1] for x in f if 'tick' in x)}"))
    for title, cell in tables:
        rows = [(n, [cell(f) if f else "" for f in (get(n, s) for s in speeds)]) for n in ROUNDS.values()]
        if not any(c.strip("-") for _, row in rows for c in row):       # (a figure that none of these runs has)
            continue
        print(f"**{title}**\n\n| | " + " | ".join(f"{s} %" for s in speeds) + " |\n|---|" + "---|" * len(speeds))
        for n, row in rows:
            if any(row):
                print(f"| {n} | " + " | ".join(row) + " |")
        print()
    return 0


def table(outs):
    runs = list(judged(outs))
    by = collections.defaultdict(lambda: collections.defaultdict(list))
    for d, o in runs:
        by[int(o["plan"].get("speed", 100))][o["plan"].get("machine", "")].append((d, o))
    speeds = sorted(by)
    names = list(ROUNDS.values()) + ["the front"]
    print(f"{len(runs)} runs; the R800's pace: " + ", ".join(f"{s} %: {sum(len(v) for v in by[s].values())} runs, {sum(o['seconds'] for v in by[s].values() for _, o in v):.0f} s" for s in speeds))
    left = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(int)))
    for s in speeds:
        for _, o in (x for v in by[s].values() for x in v):
            for n, f in o["rules"].items():
                for k, (c, t) in f.items():
                    left[n]["rule " + k][s] += c
            for n, f in o["others"].items():
                for k, _, _ in f:
                    left[n][k][s] += 1
    print("\nwhat was left, by round (counts at each pace):")
    for n in names + sorted(set(left) - set(names)):
        for k in sorted(left[n], key=lambda x: (x.split()[0] != "rule", x)):
            print(f"  {n:16s} {k:10s} " + "  ".join(f"{s}%: {left[n][k][s]}" for s in speeds))
    first(by, speeds, left)
    passages(by, speeds)
    print("\nthe play, figure by figure:")
    for n in ROUNDS.values():
        print(n)
        for s in speeds:
            f = [o["rounds"][n] for v in by[s].values() for _, o in v if n in o["rounds"]]
            if not f:
                continue
            sec = sum(x["seconds"] for x in f)
            mean = lambda k: sum(x[k] * x["seconds"] for x in f if k in x) / max(1e-9, sum(x["seconds"] for x in f if k in x))  # noqa: E731
            col = lambda k, i, g: g([x[k][i] for x in f if k in x] or [0])  # noqa: E731
            hold = [sum(x["hold"][i] * x["seconds"] for x in f) / sec for i in range(4)]
            line = f"  {s:4d} % {sec:6.0f} s | {mean('pps'):5.1f} pps, frames " + "/".join(f"{h:.0f}" for h in hold) + f" %, longest {max(x['longest'][0] for x in f)}"
            if any("slow" in x for x in f):
                line += f", slow {mean('slow'):.1f} %, work {mean('work'):.1f} ms"
            line += f" | end {col('end', 1, max):.0f} {col('end', 2, max):.0f}, over {col('over', 0, sum)}, seen {col('over', 4, sum)} ({col('over', 1, sum)} {col('over', 2, sum)})"
            line += f" | names {min([x['lead'][0] for x in f if 'lead' in x] or [99]):.0f} lines ahead"
            line += f" | frame taken {col('wait', 0, max):.0f} {col('wait', 1, max):.0f}, sprites {col('sat', 0, max):.0f} {col('sat', 1, max):.0f}"
            v = [x["vbl"] for x in f if "vbl" in x]
            if v:
                line += " | effects' part 20+ {:.2f} 30+ {:.3f} 40+ {:.3f} %, longest {:.0f}, torn by calculation {:.0f} in a million".format(
                    *(sum(x[i] * x[5] for x in v) / sum(x[5] for x in v) for i in range(3)), max(x[3] for x in v), sum(x[4] * x[5] for x in v) / sum(x[5] for x in v))
            line += f" | pal {col('pal', 0, max):.1f}-{col('pal', 1, max):.1f}, late {col('pal', 2, sum)}, none {col('none', 0, sum)}"
            line += f" | band {col('band', 0, sum)}: {col('band', 1, sum)} {col('band', 2, sum)} {col('band', 3, sum)}, seen {col('band', 4, sum)}, most {col('band', 5, max)}, cut {sum(x.get('cut', 0) for x in f)}"
            line += f" | dot {col('dot', 0, min)}-{col('dot', 1, max)}, out {col('dot', 2, sum)}+{col('dot', 3, sum)} of {col('dot', 4, sum)}, in the picture {col('dot', 5, sum)}"
            line += f" | fx {min([x['fx'][0] for x in f if 'fx' in x] or [99]):.1f} {min([x['fx'][3] for x in f if 'fx' in x] or [99]):.1f}, late {col('fx', 1, sum)} early {col('fx', 4, sum)} of {col('fx', 2, sum)}, wrong {col('fx', 5, sum)} of {col('fx', 6, sum)}, behind for good {col('fx', 7, sum)} | tick {col('tick', 0, max):.1f}, over {col('tick', 1, sum)}"
            if any("r13" in x for x in f):
                line += f" | R#13 lines {col('r13', 0, min):.0f}-{col('r13', 1, max):.0f}"
            print(line)
    return 0


# --- a picture whose work ran into it
def torn(prefix):
    """the picture as the beam met it (each row by the state that its line found: the dump at the first line, then the late bytes), the one that was meant, the late bytes' last line"""
    import numpy as np
    import v9990screen as V
    d = V.load(str(prefix))
    late = [(float(a), int(b), int(c)) for a, b, c in (ln.split() for ln in Path(f"{prefix}.late").read_text().splitlines())]
    mem, out, y = bytearray(d.vram), np.zeros((212, 256, 3), np.int64), 0
    draw = lambda: np.array(V.render(V.Dump(bytes(mem), d.regs, d.pal, d.info, d.bands))[0], np.int64).reshape(212, 256, 3)  # noqa: E731
    pic = draw()
    for i, (k, a, v) in enumerate(late):
        row = max(0, int(k) + 1)                # (a byte written on line K is met from line K + 1 on)
        if row > y:
            pic = draw()
            out[y:row] = pic[y:row]
            y = row
        mem[a] = v
    pic = draw()
    out[y:] = pic[y:]
    return out, pic, max((k for k, _, _ in late), default=-1)


def torn_sheet(prefixes, png):
    import numpy as np
    from PIL import Image
    rows = []
    for p in prefixes:
        a, b, k = torn(p)
        diff = (a != b).any(2)
        ys = np.nonzero(diff.any(1))[0]
        print(f"{p}: the work ended on the picture's line {k:.1f}; {int(diff.sum())} dots differ from the picture that was meant" + (f", rows {ys[0]} to {ys[-1]}" if len(ys) else ""))
        mark = b // 3
        mark[diff] = (31, 0, 0)
        gap = np.full((212, 8, 3), 31, np.int64)
        rows.append(np.concatenate([a, gap, b, gap, mark], 1))
    pic = (np.concatenate(rows) * 255 // 31).astype(np.uint8)
    im = Image.fromarray(pic)
    im.resize((im.width * 2, im.height * 2), Image.NEAREST).save(png)


# --- where the program was
RING = set("""PCM_ISR pcm_back rfi_on rfo_fr rfi_off w_pcm_vbl w_pcm_split x_pcm_lf x_pcm_line x_pcm_split xpp1 xpp2 pcm_sync ps0 psg ps1 ps_slot head_pcm arm_split arm_r19 asp1 set_isr pcm_now
ps_refill pr_due pr_n pr_go pr_1 pr_2 pr_bank pr_nx pr_st sr_end sr_x sr_due sr_now V9_GATE v9_gate psv ps_ref60 pr_now pr_left pr_o1 pr_o2 pr_few pr_last pr_over V9F2_AT plf_g plf_x plf_s ps1c""".split())


def prof(d):
    d = Path(d)
    p = next(ln.split() for ln in (d / "soak.txt").read_text().splitlines() if ln.split()[1] == "P")
    plan = dict(zip(p[2::2], p[3::2]))
    names = soak._names.get(plan["prefix"]) or soak._names.setdefault(plan["prefix"], chip.Names(plan["prefix"]))
    for f in sorted(d.glob("prof.*")):
        rows = [ln.split() for ln in f.read_text().splitlines()]
        if len(rows) > 10000:                   # (a tenth of a second and more: the shares)
            c = collections.Counter(names.name(int(r[2], 16), int(r[6]), (plan.get("round") or "1")[0]).rsplit("+", 1)[0] for r in rows)
            print(f"{f}: {len(rows) / 1e5:.1f} s, the share of each routine, %")
            ring = sum(v for n, v in c.items() if n.split()[-1] in RING and not n.startswith("p0 "))      # (page 0's pr_1, pr_2 are the renderer's)
            print(f"  the effects' ring (its line interrupt, its filler) {100 * ring / len(rows):.1f} % = {ring / len(rows) * FRAME:.2f} ms a frame")
            print("  " + "; ".join(f"{n} {100 * v / len(rows):.1f}" for n, v in c.most_common(45)))
            continue
        print(f"{f}: from line, lines, the stack, the interrupts (. on, - off), the routine")
        cur = None
        for t, k, pc, sp, iff, b8, ba, seg in rows:
            n = names.name(int(pc, 16), int(ba), (plan.get("round") or "1")[0]).rsplit("+", 1)[0]
            key = (n, int(iff) & 1)
            if cur and cur[0] == key:
                cur[3] = float(t)
                continue
            if cur:
                print(f"  {cur[1]:6.1f} {(cur[3] - cur[2]) * 21477270 / 1368 + .16:6.1f}  {cur[4]} {'.' if cur[0][1] else '-'} {cur[0][0]}")
            cur = [key, float(k), float(t), float(t), sp]


# --- the power-on contents
SKIP = {"P", "I"}


START = 7                                       # (seconds: the game has cleared its RAM by then, before it the lines show what the memory held)


def lines(d, name):
    """a run's lines but those that tell the machine itself; the sound's without the bytes into the OPL4's memory: at each start of a game the probe of its size puts back what it found there
    (msx/opl4/okiload.asm oi_ram), and what is played out of it is in the sound as heard"""
    p = Path(d) / name
    out = []
    for ln in p.read_text().splitlines() if p.exists() else ():
        w = ln.split()
        if name == "soak.txt" and (w[1] in SKIP or float(w[0]) < START):
            continue
        if name == "soak.txt" and w[1] == "s" and w[3] == "0":       # (out of a round its RAM's two counters are still what the memory held)
            ln = " ".join(w[:19] + w[21:])
        out.append(" ".join(w[:3]) if name == "margin.snd" else ln)
    return out


def waves(a, b):
    """two runs' recorded sound: None if one of them has none, else [samples (both channels), those that differ, the largest difference, the first one's second]"""
    x, y = Path(a) / "sound.wav", Path(b) / "sound.wav"
    if not x.exists() or not y.exists():
        return None
    x, y = x.read_bytes(), y.read_bytes()
    if x[44:] == y[44:]:
        return [(len(x) - 44) // 2, 0, 0, None]
    import array
    p, q = (array.array("h", z[44:len(z) - len(z) % 2]) for z in (x, y))
    n, k, top, at = min(len(p), len(q)), abs(len(p) - len(q)), 0, None
    for i in range(0, n, 4096):                 # (blocks: most are the same)
        if p[i:i + 4096] != q[i:i + 4096]:
            for j in range(i, min(n, i + 4096)):
                if p[j] != q[j]:
                    k, top, at = k + 1, max(top, abs(p[j] - q[j])), j / 88200 + .5 if at is None else at
    return [max(len(p), len(q)), k, top, at]


def same(runs):
    a, rc = runs[0], 0
    for b in runs[1:]:
        print(f"== {b} against {a}")
        w = waves(a, b)
        if w:
            rc |= bool(w[1])
            print(f"  {'the sound as heard':32s} {w[0] - w[1]} of {w[0]} samples the same" + (f"; the first other one at {w[3]} s, {w[2]} of 32768 at the most" if w[1] else ""))
        for name, what in (("soak.txt", "the logic's states and events"), ("chip.frames", "the frames' work"), ("fm.txt", "the FM's notes and levels"), ("margin.snd", "the bytes to the sound chips"),
                           ("margin.see", "the pictures as shown")):
            x, y = lines(a, name), lines(b, name)
            n = min(len(x), len(y))
            diff = [i for i in range(n) if x[i] != y[i]]
            ok = not diff and len(x) == len(y) and n > 0
            rc |= not ok
            print(f"  {what:32s} {n - len(diff)} of {max(len(x), len(y))} lines the same" + ("" if ok else f"; the first other one: {x[diff[0]] if diff else '-'} / {y[diff[0]] if diff else '-'}"))
            if name == "margin.see" and diff:
                k = collections.Counter(c for i in diff for c, (p, q) in zip(("time", "round", "flow", "layer A", "layer B", "sprites", "palette", "registers"), zip(x[i].split(), y[i].split())) if p != q)
                print(f"      what differs there: {dict(k)}")
    print("PASS" if not rc else "FAIL")
    return rc


def main(a):
    if len(a) > 2 and a[1] == "--judge":
        for d in a[2:]:
            if d != "--tidy":
                judge(d)
                if "--tidy" in a:
                    tidy(d)
        return 0
    if len(a) > 2 and a[1] == "--watch":
        return watch([x for x in a[2:] if not x.isdigit()], float(a[-1]) if a[-1].isdigit() else 900)
    if len(a) > 2 and a[1] == "--table":
        return table(a[2:])
    if len(a) > 2 and a[1] == "--md":
        return md(a[2:])
    if len(a) > 3 and a[1] == "--torn":
        torn_sheet(a[3:], a[2])
        return 0
    if len(a) > 2 and a[1] == "--prof":
        for d in a[2:]:
            prof(d)
        return 0
    if len(a) > 3 and a[1] == "--same":
        return same(a[2:])
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
