-- tools/v9k/jytime/clock.lua (jytime, 2026-12-19): a pilot of tools/mamewalk.lua (MAMEWALK_PILOT): RoboCop stands still and the round's
-- clock is set once, at tick JYT_AT (60), to JYT_CLOCK (0033 = 0:33), so that the arcade's TIME goes through 0:30 in the pictures:
--   make walk WALK=time1 WALKROUND=1 WALKPOKE=energy WALKTICKS=240 WALKSNAP=2 WALKPILOT=tools/v9k/jytime/clock.lua
local at = tonumber(os.getenv("JYT_AT") or "60")
local clock = tonumber(os.getenv("JYT_CLOCK") or "0033", 16)
local done = false
return function(s, mem)
  if s.tick + 1 >= at and not done then
    done = true
    mem:write_u16(0xff8fb6, clock)
  end
  return "-"
end
