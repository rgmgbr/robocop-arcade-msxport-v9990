-- tools/v9k/hw61c/cl_lab.lua (hw61c, 2026-12-22): the arcade's round 5 by the keys of an older walk up to a tick, then one thing done to him beside the clamps
-- that no walk has: a knock ($FFB3C7), a hostage's death ($FFB3C6 bit 0: his state 2). For tools/v9k/hw61c/clpush.py's rule of the clamps' push.
--
-- A MAMEWALK_PILOT (tools/mamewalk.lua):  CL_KEYS keys.txt of the older walk;  CL_AT the last tick that it plays;  CL_THEN the keys from there on
-- ("-" none);  CL_KNOCK the signed knock put in at that tick;  CL_STILL=1 his state 2 instead;  CL_FOR the ticks after it (default 90)
local keys, at = {}, tonumber(os.getenv("CL_AT"))
for ln in io.lines(os.getenv("CL_KEYS")) do
  local t, k = ln:match("^(%d+) (%S+)")
  if t then keys[tonumber(t)] = k end
end
local cur = "-"
return function(s, mem)
  if s.tick >= at + tonumber(os.getenv("CL_FOR") or "90") then return "END" end
  if s.tick == at then
    local k = tonumber(os.getenv("CL_KNOCK") or "0")
    if k ~= 0 then mem:write_u8(0xffb3c7, k & 0xff) end
    if os.getenv("CL_STILL") == "1" then mem:write_u8(0xffb3c6, mem:read_u8(0xffb3c6) | 1) end
  end
  if keys[s.tick + 1] then cur = keys[s.tick + 1] end
  return s.tick >= at and (os.getenv("CL_THEN") or "-") or cur
end
