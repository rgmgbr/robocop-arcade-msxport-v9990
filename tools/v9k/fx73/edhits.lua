-- tools/v9k/fx73/edhits.lua (2026-12-31): round 1's fight for what touches ED-209 and what it touches.
--
-- The pilot of tools/mamewalk.lua (MAMEWALK_PILOT): map 1's (tools/mamewalk_map1.lua, with MAMEWALK_M1UP=0) to the boss point, then RoboCop by chance about ED-209: he walks to it and away from
-- it, stands, crouches, aims up and to both slopes, jumps towards it, straight up and away, and presses his attack in turns. FX73_SEED: the chance (any number: another one, another fight).
-- FX73_MODE:
--   chance (default)  ED-209's energy goes back to its 22 whenever it falls under 6 (printed: "edhits: energy"), so that the fight lasts;
--   kill              it is left alone and he aims up under it; once it smokes he stands, crouches and jumps in its way until it is gone;
--   smoke             as chance; from tick 400 of the fight on its energy goes to 0 where it turns to the right, short of x 1700: it smokes and walks for as long as it can,
--                     and he goes on about it, punches and all;
--   death             as chance, but RoboCop is given his energy back only until ED-209 is there (run with WALKPOKE=clock): he dies beside it.
-- tools/v9k/fx73/edfight.py runs it and holds the recordings against the port.
local inner = assert(loadfile((os.getenv("V9K_PWD") or ".") .. "/tools/mamewalk_map1.lua"))()
local mode = os.getenv("FX73_MODE") or "chance"
local seed = tonumber(os.getenv("FX73_SEED") or "1")
local rnd = (seed * 7919 + 12345) & 0x7fffffff
local function chance(n) rnd = (rnd * 1103515245 + 12345) & 0x7fffffff return (rnd >> 12) % n end
local boss, seen, gone, zero, was, move, left, press = nil, false, nil, nil, 0, "stand", 0, 0

local WALK = {"to", "to", "to", "away", "stand", "crouch", "up", "slope to", "slope away", "jump to", "jump to", "jump to", "jump", "jump away"}
local WAIT = {"stand", "crouch", "to", "jump to", "jump"}

return function(s, mem)
  if not boss and s.boss_point ~= 0 then boss = s.tick end
  if mode == "death" and not seen then mem:write_u8(0xffb242, s.energy_max) end
  if not boss then return inner(s, mem) end
  local ed
  for _, o in ipairs(s.objs) do if o.type == 0x2c then ed = o end end
  if ed then seen = true elseif seen and not gone then gone = s.tick print("edhits: gone at tick " .. s.tick) end
  if gone then return s.tick > gone + 60 and "END" or "-" end
  if not ed then return "-" end
  if ed.energy == 0 and not zero then zero = s.tick print("edhits: beaten at tick " .. s.tick) end
  if mode == "smoke" and not zero and s.tick > boss + 400 and ed.x > was and ed.x < 1700 then
    mem:write_u8(ed.base + 0x17, 0)
    print("edhits: energy 0 by the pilot after tick " .. s.tick)
  elseif mode ~= "kill" and not zero and ed.energy < 6 then
    mem:write_u8(ed.base + 0x17, 22)
    print(string.format("edhits: energy %d -> 22 after tick %d", ed.energy, s.tick))
  end
  was = ed.x
  local d = ed.x - s.x
  local to, away = d >= 0 and "R" or "L", d >= 0 and "L" or "R"
  if left <= 0 then
    if mode == "kill" and not zero then      -- (under it, aiming up)
      move, left = math.abs(d) > 40 and "to" or "up", 6
    else
      local t = zero and mode ~= "smoke" and WAIT or WALK
      move, left = t[chance(#t) + 1], 4 + chance(20)
      if math.abs(d) > 110 then move = "to" end
      if move:sub(1, 4) == "jump" then left = 26 end
    end
    press = chance(3) == 0 and 0 or 3 + chance(6)
  end
  left = left - 1
  local a = press > 0 and s.tick % press == 0 and "A" or ""
  local k
  if move == "to" then k = math.abs(d) < 3 and "" or to
  elseif move == "away" then k = away
  elseif move == "crouch" then k = "D"
  elseif move == "up" then k = "U"
  elseif move == "slope to" then k = "U" .. to
  elseif move == "slope away" then k = "U" .. away
  elseif move == "stand" then k = ""
  else
    k = move == "jump to" and to or move == "jump away" and away or ""
    if s.state == 0 and left > 20 then k = k .. "J" end
  end
  k = k .. a
  return k == "" and "-" or k
end
