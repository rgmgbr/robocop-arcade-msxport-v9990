#!/usr/bin/env python3
"""A fifteenth recording of round 8 for step oc5: his fist on the two robots of the last fight. None of oc1's fourteen has it: he has a gun, and standing his fist
ends a pixel over their lower box; in a jump beside one his attack is a punch and reaches it.

    python3 -I tools/v9k/oc5/fists.py OUT [ticks]        OUT/fists.lua, then the recording OUT/mame/n8h (MAME, 2 to 3 minutes; the arcade's ROM set in arcade/)

The pilot is tools/mamewalk_map6.lua with one more walk, "fists": oc1's way up and boss point, then the leg below."""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LEG = r"""
-- (oc5) his fist: to the nearer robot, a jump towards it, the attack held for one tick in three while he is over the floor and it is within 56 px
function LEG.fists(n) return function(s, t)
  if s.tick - leg_t > n or s.t02 ~= 0 then return nil end
  local best
  for _, typ in ipairs({B2A, B2C}) do
    local o = find(s, typ)
    if o and o.dying == 0 and (not best or math.abs(o.x - s.x) < math.abs(best.x - s.x)) then best = o end
  end
  if not best then return s.tick - leg_t < 100 and "-" or nil end
  local d = best.x - s.x
  local side = d > 0 and "R" or "L"
  if s.state == 1 then
    if math.abs(d) < 56 and s.y <= 478 and (s.joy & 0x10) == 0 and s.tick % 3 == 0 then return "A" end
    return math.abs(d) > 34 and side or "-"
  end
  if s.state ~= 0 then return "-" end
  if math.abs(d) > 66 then return side end
  if (s.aim < 4) ~= (d > 0) then return side end
  return jump_up(s) and side .. "J" or "-"
end end
"""
WALK = """  fists = function() return join(way("punch"), {LEG.to_boss("punch"), LEG.stand(64), LEG.fists(1500), LEG.stand(140), LEG.finish()}) end,
"""


def main():
    out = Path(sys.argv[1])
    ticks = sys.argv[2] if len(sys.argv) > 2 else "4200"
    s = (ROOT / "tools/mamewalk_map6.lua").read_text()
    for mark, new in (("-- n ticks at x in a pose, whatever comes\n", LEG), ("  -- the deaths\n  die_lift", WALK)):
        assert s.count(mark) == 1, mark
        s = s.replace(mark, new.lstrip("\n") + mark)
    (out / "mame").mkdir(parents=True, exist_ok=True)
    (out / "fists.lua").write_text(s)
    env = f"V9K_INNER={out}/fists.lua M4_EXT={ROOT}/tools/v9k/jy1/jyext.lua"
    cmd = ["nice", "-n", "5", "make", "-f", "Makefile", "-f", "tools/v9k/map6.mk", "n8one", "RUN=n8h", "MODE=fists", f"TICKS={ticks}", "SECS=330", f"V9M6OUT={out}/mame", f"V9MAP6ENV={env}"]
    e = {k: v for k, v in os.environ.items() if k not in ("JY_RUNS", "BUILD")}
    r = subprocess.run(cmd, cwd=ROOT, env=e, capture_output=True, text=True, timeout=900)
    (out / "fists.log").write_text(r.stdout + r.stderr)
    print("\n".join(ln[:190] for ln in (r.stdout + r.stderr).splitlines() if ln.startswith(("pilot", "mamewalk")) or "rror" in ln or "lines; last" in ln))
    return r.returncode


if __name__ == "__main__":
    sys.exit(main())
