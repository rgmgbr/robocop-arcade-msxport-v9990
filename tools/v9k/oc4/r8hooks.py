#!/usr/bin/env python3
"""r8hooks.py PREFIX [--runs a,b,..] (oc4, 2026-12-23): the corrections of rounds 4, 5 and 7 that round 8 needs (the survey's table), row by row: is each open in round 8, and how
often did it run while step oc1's runs of MAME were played by their own keys (tools/v9k/oc4/r8cmp.py; $JY_RUNS), the crowd's gate off?

Open: for a place of j5_hook's (msx/v9k/v9gate5.asm: page 1's copy in RAM), that its three bytes in memory are the list's new ones; for one of the type bank's (FAR52), that round 8's own copy of
msx/far6.asm holds the label (it runs at A000h, in the rules' page or, weapon 1's, in page 1's copy). A row that is not open, or that never ran in all the runs together, is told with "***" (exit 1), but
for those that REST names with their reason."""
import collections
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import r8cmp as C  # noqa: E402

GATE, TYPE, PAGE = 51, 52, 0xA000
# (the row, the places of the hook list, the labels of the type bank)
ROWS = [
    ("the type bank's own copy", ["f6_call"], []),
    ("the crowd's slots, the spawner, the gate", ["g_spw+4", "eux4j"], []),
    ("$2B by a record of its own", ["ai_2bj"], ["o2b4_tick"]),
    ("the dome robots' boxes; their explosion at (0, 0)", [], ["td_boom"]),
    ("the explosions' table and its tick", ["tk_lf"], []),
    ("his shots before the objects; a shot's count; a bullet's first tick", ["tk_pk", "sg_w2", "ebf_p", "ebf_m"], []),
    ("the bombs' own turn", ["eb_dbm"], []),
    ("his shots' bounds", [], ["x_sm_two"]),
    ("the bar and weapon 3", [], ["w3bar"]),
    ("how many of his shots may fly, by weapon", ["rb_wr"], []),
    ("weapon 1's own boxes", [], ["w1i_go"]),
    ("the crate's last tick; the pickups", [], ["x_sd_tk2"]),
    ("whoever touches him as he dies", ["eht_6", "robo_hit", "rl_i"], []),
    ("a gunman's body; a body's ground", ["gm_v", "em_f2"], []),
    ("the grenades; the thrower's margin and walls", ["ebu_mv", "em_x", "em_w-2"], []),
    ("the landing's probes; a rise beside a wall; the ground", ["op_p2", "ow_v", "gpb_x"], []),
    ("they fire and hit as he dies; the shots at the round's end; a sound twice", ["eb_fire+1", "robo_loss+1", "eb_update", "ebu_ht", "ebf3+6", "ebu_gr", "ebu3"], []),
    ("the crowd goes on through the stage's end", ["ew_s"], []),
    ("a tick by RAM copies", ["tk_go", "picture", "pga_j", "pgg_j", "pgx_j", "cva_j", "cvd_j"], []),
    ("the V9958's jobs out", ["pump", "wait_tick", "an_update"], []),
]
REST = {"f6_call": "the flying drum's way into the type bank, which no round of this edition starts: only that it names round 8's bank",
        "ow_v": "somebody who rises and moves to the side: nobody does on this map (its $01 drop in through the doors and off the lifts)"}


def place(g, s):
    n, _, d = s.partition("+") if "+" in s else (s.partition("-")[0], "", s.partition("-")[2])
    return g[n] + (int(d or 0) if "+" in s else -int(d or 0))


def hooks(b):
    """{address: (the bytes that were there, the new ones)} of the gate's list"""
    f = b.far(GATE)
    at = b.g[f"FAR{GATE}_BANK"] * 0x2000 + f["j5_hook"] - PAGE
    n = (f["j5_hke"] - f["j5_hook"]) // 8
    r = b.rom[at:at + 8 * n]
    return {r[8 * i] | r[8 * i + 1] << 8: (bytes(r[8 * i + 2:8 * i + 5]), bytes(r[8 * i + 5:8 * i + 8])) for i in range(n)}


def main(argv):
    pre = argv[0]
    runs = argv[argv.index("--runs") + 1].split(",") if "--runs" in argv else ["n8q", "n8l", "n8p", "n8t", "n8u", "n8r", "n8b", "n8d1"]
    b = C.Build(pre)
    g, t, hk = b.g, b.far(TYPE), hooks(b)
    want = [(s, place(g, s), None) for _, hs, _ in ROWS for s in hs]
    for s in (s for _, _, ls in ROWS for s in ls if s in t):
        want += [(s, t[s], g[f"FAR{TYPE}_BANK"]), (s, t["W1_GO"] if s == "w1i_go" else t[s] - t["R4S"], None)]
    ran, opened = {}, {}
    for r in runs:
        n = ran[r] = collections.Counter()

        def begin(m, k):
            if k != 1:
                if k == 40:
                    for s, a, bank in want:
                        if a in hk:
                            now = bytes(m.peek(a + i) for i in range(3))
                            opened[s] = now == hk[a][1] or s == "tk_go" and now[:1] == hk[a][1][:1] and now != hk[a][0]     # (the round's first tick puts the later ones' call there)
                return
            for s, a, bank in want:
                if s == "tk_go":                                            # (the comparison itself stops there: its call's target)
                    a = int.from_bytes(hk[a][1][1:], "little")
                m.stop_at(a, bank, fn=lambda q, s=s: n.update([s]))
        tr = C.occom.J.Run(r).trace
        C.RUN[0] = r
        C.play(pre, tr, die=r.startswith("n8d"), poke=begin, until=None)
        print(r, sum(n.values()), file=sys.stderr, flush=True)
    bad = 0
    print("row; place: open, times run by", ", ".join(runs))
    for row, hs, ls in ROWS:
        print(row)
        for s in hs + ls:
            ok = opened.get(s, False) if s in hs else s in t
            k = [ran[r][s] for r in runs]
            wrong = not ok or not sum(k) and s not in REST
            bad += wrong
            print(f"  {'***' if wrong else '   '} {s:14s} {'open' if ok else 'NOT OPEN'}  {' '.join(f'{v:6d}' for v in k)}{'   ' + REST[s] if s in REST else ''}")
    rest = sorted(a for a in hk if a not in {a for _, a, _ in want})
    names = {v: k for k, v in sorted(g.items(), reverse=True)}
    print("the list's other places:", ", ".join(next((f"{names[a - d]}{f'+{d}' if d else ''}" for d in range(9) if a - d in names), f"{a:04X}") for a in rest))
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
