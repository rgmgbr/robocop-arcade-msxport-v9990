#!/usr/bin/env python3
"""The frames after each stretch's request, from m2k_caps.py's log (m2k4, 2026-12-13): m2k4_frames.py CAPSLOG

For each stretch dump series stK_J (tools/v9k/m2k/m2k_hooks.tcl, ::m2k3_stj frames from m4_chk's write of st_cur): the
frames that still show the old stretch's LOW run and those with the new one, and the character, HUD and scenery pixels
that differ in all of them.
"""
import json
import re
import sys

st = {}
for line in open(sys.argv[1]):
    m = re.match(r"^st(\d+)_(\d+) (\{.*\})$", line.strip())
    if m:
        d = json.loads(m.group(3))
        st.setdefault(int(m.group(1)), {})[int(m.group(2))] = d
names = "ABCDEF"
for k in sorted(st):
    fr = st[k]
    new = names[k] if k < len(names) else "?"
    old_f = [j for j in sorted(fr) if fr[j]["low_stretch"] != new]
    new_f = [j for j in sorted(fr) if fr[j]["low_stretch"] == new]
    bad = sum(sum(d["char_pixels_differing"].values()) if d["char_pixels_differing"] else 0 for d in fr.values())
    badh = sum(sum(d["hud_pixels_differing"].values()) if d["hud_pixels_differing"] else 0 for d in fr.values())
    bads = sum(d["scenery_pixels_differing"] for d in fr.values())
    print(f"{names[k - 1]}->{new} (s {fr[0]['s']}): old run in frames {old_f}, new from {new_f[:1]}; "
          f"pixels differing: characters {bad}, HUD {badh}, scenery {bads}")
