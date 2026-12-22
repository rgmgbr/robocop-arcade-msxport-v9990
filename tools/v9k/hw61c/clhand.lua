-- tools/v9k/hw61c/clhand.lua (hw61c, 2026-12-22): the arcade's round 5 by a walk of tools/mamewalk_map3.lua, but beside a living pair of clamps a hand by
-- dice plays, and now and then something is done to him that no walk has there. A MAMEWALK_PILOT (tools/mamewalk.lua); what it did goes into pokes.txt,
-- "tick what value", behind the line of that tick.
--   CH_INNER tools/mamewalk_map3.lua (MAMEWALK_M3 its way);  CH_DICE the seed;  CH_JUMPS how often he jumps (2, 3 or 5);  CH_DO the letters of what may be done
--   (k a knock, s his state 2, e his energy 0);  CH_ODDS how often, in a thousand ticks;  CH_ENER his energy 0 at this tick;  CH_SEE a new life's count ($FFB54F)
--   and $FFB3C6 too
--   make walk WALKROUND=5 WALKPOKE=energy,clock WALKDIFF=normal WALKSNAP=0 WALKTICKS=6000 WALKPILOT=tools/v9k/hw61c/clhand.lua WALKOUT=DIR WALK=NAME WALKENV="..."
-- The walks that docs/ARCADE_ANALYSIS.md and tests/test_hw61c.py name (a new life needs a second coin: MAMEWALK_CONT, 290 frames after he dies):
--   a01  he lands in the closing tick, 869           MAMEWALK_M3=quiet CH_DICE=1
--   p14  he jumps in the closing tick, 1729          MAMEWALK_M3=quiet CH_DICE=34 CH_DO=k CH_ODDS=60 CH_JUMPS=5
--   d1c  he dies in the closing tick                 MAMEWALK_M3=quiet CH_DICE=5 CH_JUMPS=5 CH_ENER=868 MAMEWALK_CONT=2915
--   d2c  8 ticks before it                           the same, CH_ENER=860 MAMEWALK_CONT=2899
--   d3c  in their 5th tick                           the same, CH_ENER=754 MAMEWALK_CONT=2675
--   e13  in their 94th tick (of 117)                  MAMEWALK_M3=quiet CH_DICE=23 CH_DO=ke CH_ODDS=20 CH_JUMPS=3 MAMEWALK_CONT=4633
--   q1c  they close 128 ticks after his new life     MAMEWALK_M3=clear CH_DICE=2 CH_JUMPS=5 CH_ENER=1265 MAMEWALK_CONT=3201
--   q2c  129 ticks after it                          the same, CH_ENER=1264 MAMEWALK_CONT=3199
local inner = assert(loadfile(os.getenv("CH_INNER")))()
local seed = (tonumber(os.getenv("CH_DICE") or "1")) * 7919 + 17
local does, odds = os.getenv("CH_DO") or "", tonumber(os.getenv("CH_ODDS") or "0")
local jumps = tonumber(os.getenv("CH_JUMPS") or "2")
local ener = tonumber(os.getenv("CH_ENER") or "0")                     -- (his energy 0 after this tick)
local see = os.getenv("CH_SEE")                                        -- (his new life's count of ticks and $FFB3C6, behind each)
local log = assert(io.open("pokes.txt", "w"))
local function rnd(n) seed = (seed * 1103515245 + 12345) % 2147483648 return math.floor(seed / 65536) % n end
local GO = {"R", "L", "", "R", "L", "D", "U", "UR", "UL", "DR", "DL", ""}
local DO = {"", "", "A", "", "J", "J", "JA", "J", "J"}
local left, go, act, win, last2, since, deaths = 0, "", "", 2, nil, 0, 0
return function(s, mem)
  local k = inner(s, mem)
  if k == "END" then log:close() return k end
  if see and mem:read_u8(0xffb54f) > 0 then log:write(string.format("%d grace %d grip %d\n", s.tick, mem:read_u8(0xffb54f), mem:read_u8(0xffb3c6))) end
  if s.tick == ener then mem:write_u8(0xffb242, 0) log:write(string.format("%d energy 0\n", s.tick)) end
  local a, b
  for _, o in ipairs(s.objs) do
    if o.type == 0x13 and o.dying == 0 then if o.variant == 1 then a = o else b = o end end
  end
  if a and a.x > 800 then last2 = s.tick end
  if last2 and s.tick > last2 + 60 then log:close() return "END" end
  if not (a and b) then return k end
  local mid = (a.x + b.x) // 2
  if math.abs(s.x - mid) > 110 or math.abs(s.y - 623) > 90 then return k end
  since = since + 1
  if since > 1500 then return k end
  if s.state == 3 then
    if s.tick % 32 == 0 then win = ({2, 2, 2, 4, 8})[1 + rnd(5)] end
    return s.tick % win == 0 and "A" or "-"
  end
  if s.state == 6 then return "-" end
  if #does > 0 and s.state ~= 6 and (s.flags & 0xc0) == 0 and s.script == 0 and mem:read_u8(0xffb54f) == 0 and rnd(1000) < odds then
    local w = 1 + rnd(#does)
    w = does:sub(w, w)
    if w == "k" and s.state ~= 4 then
      local v = ({8, 12, 16, 24, 32, 32})[1 + rnd(6)] * (rnd(2) == 0 and 1 or -1)
      mem:write_u8(0xffb3c7, v & 0xff)
      log:write(string.format("%d knock %d\n", s.tick, v))
    elseif w == "s" and s.state ~= 2 then
      mem:write_u8(0xffb3c6, mem:read_u8(0xffb3c6) | 1)
      log:write(string.format("%d still 0\n", s.tick))
    elseif w == "e" and s.state == 0 and deaths < 2 then
      deaths = deaths + 1
      mem:write_u8(0xffb242, 0)
      log:write(string.format("%d energy 0\n", s.tick))
    end
  end
  if left == 0 then
    left, go, act = 2 + rnd(18), GO[1 + rnd(#GO)], DO[1 + rnd(jumps > 2 and 9 or 4 + jumps)]
    if s.x < mid - 60 then go = "R" elseif s.x > mid + 60 then go = "L" end
  end
  left = left - 1
  local c = act
  if c:find("J") and s.tick % 8 == 7 then c = c:gsub("J", "") end      -- (let go now and then, so that the next press is a new one)
  if c:find("A") and s.tick % 4 >= 2 then c = c:gsub("A", "") end
  local out = go .. c
  return out == "" and "-" or out
end
