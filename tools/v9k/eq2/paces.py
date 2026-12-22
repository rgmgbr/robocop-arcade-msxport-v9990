#!/usr/bin/env python3
"""The lists of eq2m's runs (2026-12-22): the same rounds and hands at several paces of the R800, or with several contents of the memories at the power-on, for tools/v9k/eq1/soak.tcl.

    paces.py OUT PLAIN F5 INV SET@PACE[,key=value...]...      a list for each SET@PACE: OUT/list.tcl, OUT/list_1.tcl ..., each into OUT/SET_PACE; the first one sources the others after it.
                                                             In a fresh openMSX: source OUT/list.tcl. PLAIN, F5, INV: the builds' prefixes (soak.tcl's sk_p, sk_f5, sk_inv)
The sets (the seeds are the same at each pace; a slow machine gets more seconds for the same way):
    p     the pilots of rounds 1, 2 (with the range), 4 and 5, each to its round's end and on into the next one: seeds 201, 202, 204, 205; p1, p2, p4, p5: one of them alone
    pn    the same without an OPL4 (211 on);  ps  on the FS-A1ST (221 on)
    m     erring hands with the plain build, a window opened now and then, deaths, GAME OVER, the front: seeds 231, 232, 234, 235
    f     F5 every 20 s: all the passages of the game: seed 241
    fill  for the power-on's contents (fill=rand, 00, FF or a seed's number): the whole game by F5, dying hands, the attract: seeds 251 to 253
The keys: end=S (seconds), only=SEED, fill=..., see=N (the CRCs of what is shown, each N frames: margin.py --same), wav=1 (the sound recorded), draw=S+S (margin.tcl's mg_drawat), prof=S-S+S-S (its mg_prof),
every=S (a picture), and any other key of a plan (soak.tcl). Then: margin.py --watch OUT/SET_PACE..., --table, --md.
"""
import sys
from pathlib import Path

SOAK = Path(__file__).resolve().parent.parent / "eq1/soak.tcl"
CALM = "f5 0 pause 0 weapon 0"
LONG = {70: 1.35, 80: 1.12, 90: 1.04}


def runs(name, pace):
    e = lambda s: round(s * LONG.get(pace, 1))  # noqa: E731
    p = {1: (201, e(275)), 2: (202, e(252)), 4: (204, e(130)), 5: (205, e(245))}
    add, machine = {"pn": (10, "GT"), "ps": (20, "STM")}.get(name, (0, "GTM"))
    if name in ("p", "pn", "ps") or name[0] == "p" and name[1:] in map(str, p):
        return [f"{s + add} machine {machine} build inv style pilot round {r} end {n} drift run {CALM}" for r, (s, n) in p.items() if name[1:] in ("", "n", "s", str(r))]
    if name == "m":
        return [f"{230 + r} machine GTM build plain style mixed round {r} end {e(150)} drift run f5 0 pause 0 weapon 9" for r in p]
    if name == "f":
        return [f"241 machine GTM build f5 style pilot round 1 end {e(330)} drift run f5 20 pause 0 weapon 0"]
    if name == "fill":
        return ["251 machine GTM build f5 style mixed round 1 end 300 drift run f5 28 pause 0 weapon 0", "252 machine GTM build plain style wild round 2 end 170 drift run f5 0 pause 0 weapon 11",
                "253 machine GTM build plain style demo round 1 end 110 drift run f5 0 pause 0 weapon 0"]
    raise SystemExit(f"no set {name}")


def lists(out, pre, sets):
    """[(the runs' folder, the list's text without the chain)]"""
    made = []
    for x in sets:
        x, *kv = x.split(",")
        name, pace = x.split("@")
        k = dict(y.split("=") for y in kv)
        o = Path(out).resolve() / "_".join([name, pace] + [k[y] for y in ("fill",) if y in k])
        end, only = k.pop("end", None), k.pop("only", None)
        see, wav, every = k.pop("see", "0"), k.pop("wav", "0"), k.pop("every", "20.0")
        draw = k.pop("draw", "").replace("+", " ")
        prof = " ".join("{" + y.replace("-", " ") + "}" for y in k.pop("prof", "").split("+") if y)
        plans = []
        for r in runs(name, int(pace)):
            w = r.split()
            if only is None or w[0] == only:
                if end:
                    w[w.index("end") + 1] = end
                plans.append("{" + " ".join(w) + "}")
        force = " ".join([f"speed {pace}"] + [f"{a} {b}" for a, b in k.items()])
        made.append((o, f"""set ::sk_p {pre[0]}; set ::sk_f5 {pre[1]}; set ::sk_inv {pre[2]}
set ::sk_o {o}
set ::sk_from 1; set ::sk_to 0; set ::sk_shots {{}}; set ::sk_force {{{force}}}; set ::sk_every {every}; set ::sk_spoil {{}}; set ::sk_more 0
set ::sk_margin 1; set ::sk_chip 1; set ::mg_see {see}; set ::mg_wav {wav}; set ::mg_drawat {{{draw}}}; set ::mg_prof {{{prof}}}
set ::sk_seeds {{{' '.join(plans)}}}
"""))
    return made


def main(a):
    if len(a) < 6 or not all("@" in x for x in a[5:]):
        print(__doc__, file=sys.stderr)
        return 2
    out = Path(a[1]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    made = lists(out, a[2:5], a[5:])
    names = [out / f"list{'_' + str(i) if i else ''}.tcl" for i in range(len(made))]
    for i, (n, (o, t)) in enumerate(zip(names, made)):
        n.write_text(t + ("set ::sk_then {" + " ".join(map(str, names[1:])) + "}\n" if not i else "") + f"source {SOAK}\n")
        print(o)
    gone = [p for p in a[2:5] if not Path(p + ".rom").exists()]
    print("\n".join(f"MISSING {p}.rom" for p in gone), end="\n" if gone else "")
    return 1 if gone else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
