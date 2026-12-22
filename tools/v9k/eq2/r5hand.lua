-- tools/v9k/eq2/r5hand.lua (eq2r, 2026-12-21): the arcade's round 5 played by a hand that errs, for the port to play again (tools/v9k/eq2/r5look.tcl's
-- courses hNN) and tools/v9k/eq2/r5vs.py to hold beside it: what no walk of tools/mamewalk_map3.lua does by plan.
--
-- The inner pilot of tools/v9k/mamev9k.lua (V9K_INNER=this file). It plays a walk of tools/mamewalk_map3.lua (MAMEWALK_M3; R5H_INNER its path) and now
-- and then (R5H_ODDS in a thousand ticks, default 20) presses anything for 5 to 60 ticks: a direction, a crouch, a jump, a shot or a punch in any
-- of his aims, or nothing. R5H_DICE: the random numbers' seed. The weapon of R5H_WEAPON (1-3), if given, is put into his hand every R5H_EVERY ticks (600).
local inner = assert(loadfile(os.getenv("R5H_INNER")))()
local seed = tonumber(os.getenv("R5H_DICE") or "1") * 7919 + 17
local odds = tonumber(os.getenv("R5H_ODDS") or "20")
local weapon = tonumber(os.getenv("R5H_WEAPON") or "0")
local every = tonumber(os.getenv("R5H_EVERY") or "600")
local function rnd(n)
  seed = (seed * 1103515245 + 12345) % 2147483648
  return math.floor(seed / 65536) % n
end
local GO = {"R", "L", "", "D", "U", "UR", "UL", "R", "L", "DR", "DL"}
local DO = {"", "A", "J", "A", "JA", "", "A"}
local left, go, act, hold = 0, "", "", false
return function(s, mem)
  local k = inner(s, mem)
  if k == "END" then return k end
  if weapon > 0 and s.tick % every == 30 then
    mem:write_u8(0xffb247, weapon)
    mem:write_u8(0xffb248, 0x15)
  end
  if left == 0 and rnd(1000) < odds then
    left, go, act, hold = 5 + rnd(56), GO[1 + rnd(#GO)], DO[1 + rnd(#DO)], rnd(3) == 0
  end
  if left == 0 then return k end
  left = left - 1
  local a = act
  if a:find("A") and not hold and s.tick % 4 >= 2 then a = a:gsub("A", "") end      -- (a key that is held shoots once)
  local out = go .. a
  return out == "" and "-" or out
end
