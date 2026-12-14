#!/usr/bin/env python3
"""m2dr: list the I/O instructions added or changed between two commits under msx/.

Usage: ioscan.py OLD NEW [paths...]
Prints file:line (in NEW) and the line for every added line with an IN, OUT, OTIR, OTDR, OUTI, OUTD, INI, INIR,
IND or INDR, and every added line that names a port equate (V9_*, OPL/wave ports, the V9958's 98h-9Bh, E6h-E7h).
"""
import re
import subprocess
import sys

IO = re.compile(r"^\s*(?:[A-Za-z_.][\w.]*:)?\s*(in|out|otir|otdr|outi|outd|ini|inir|ind|indr|in0|out0)\b", re.I)
PORT = re.compile(r"\b(V9_[A-Z]+|V9P_[A-Z]+|0?6[0-9a-f]h|0?9[89ab]h|0?c[4-7]h|0?7[ef]h|0?e[67]h)\b", re.I)


def main():
    old, new = sys.argv[1], sys.argv[2]
    paths = sys.argv[3:] or ["msx/"]
    out = subprocess.run(["git", "diff", "-U0", f"{old}..{new}", "--"] + paths, capture_output=True, text=True,
                         check=True).stdout
    fname, ln = None, 0
    for row in out.splitlines():
        if row.startswith("+++ "):
            fname = row[6:] if row.startswith("+++ b/") else None
            continue
        if row.startswith("@@"):
            m = re.search(r"\+(\d+)", row)
            ln = int(m.group(1))
            continue
        if fname is None:
            continue
        if row.startswith("+"):
            text = row[1:]
            code = text.split(";", 1)[0]
            if IO.match(code) or (PORT.search(code) and code.strip()):
                print(f"{fname}:{ln}: {text.rstrip()}")
            ln += 1
        elif row.startswith("-"):
            pass


if __name__ == "__main__":
    main()
