"""proven.py (kn1, 2026-12-22): the kinds of access to the V9990 and the OPL4 that a real machine has shown right (proven.txt), and those that none has (LISTED). Read by kinds.py and by
tools/v9k/hv1/chip.py (docs/HW_V9990.md rule 21)."""
from pathlib import Path

PROVEN = Path(__file__).with_name("proven.txt")
WRONG = "a command whose mask opens the other layer"            # test ROM 56 had it, and a real machine showed it: stripes (docs/HW_V9990.md rule 1). Never proven
# kinds that no real machine has shown and that stay, each right as far as the manuals go: the kind -> why. A player with the real machine looks at these first
LISTED = {
}


def command(op, src, dst, lop, arg):
    """a command's kind in its first words: op 2 a fill, 4 a copy; src, dst: the half of the V9990's memory, 0 layer A's, 1 layer B's"""
    t = [f"copy {'AB'[src]} to {'AB'[dst]}" if op == 4 else f"fill in {'AB'[dst]}" if op == 2 else f"command {op:X}0h",
         {0x0C: "", 0x1C: "transparent dots"}.get(lop, f"LOP {lop:02X}h"), arg and f"ARG {arg:02X}h"]
    return ", ".join(x for x in t if x)


HARDER = ("the source over the edge", "the destination over the edge", "by an odd number of dots", "onto itself")       # a copy shown right with one of these is right without it


def proven():
    """({kind: the rounds that a real machine showed it in}, {the OPL4's part: the least microseconds before a write to it})"""
    k, g = {}, {}
    for ln in PROVEN.read_text().splitlines():
        if ln.startswith("gap "):
            g[int(ln.split()[1])] = float(ln.split()[2])
        elif ln and ln[0] != "#":
            what, by = ln.rsplit(" | ", 1)
            k[what] = by.split()
            for h in HARDER:
                if f", {h}" in what:
                    k.setdefault(what.replace(f", {h}", ""), by.split())
    return k, g


def commands():
    """the proven commands' first words"""
    first = lambda x: x.startswith(("transparent", "LOP ", "ARG "))                 # noqa: E731
    return {", ".join([p[0]] + [x for x in p[1:] if first(x)]) for p in (k.split(", ") for k in proven()[0]) if p[0].startswith(("copy", "fill", "command "))}
