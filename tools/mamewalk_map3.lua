-- The pilot of map 3's reference walks (tools/mamewalk.lua's MAMEWALK_PILOT, through tools/v9k/mamev9k.lua;
-- tools/v9k/map3.mk drives it). Step nf1, 2026-12-19.
--
-- Map 3, the narcotics factory (the arcade's round 5), is a zigzag: the street (his y 991) to the foot of flight 1 (x 608),
-- up right to y 879; left to flight 2 (x 431), up left to y 751; right to flight 3 (x 431), up left to y 623; right, past the
-- first clamps, to flight 4 (x 703), which goes down left and ends in the air over y 751; right under the wall to flight 5
-- (x 943), up left to y 623; right, past the second clamps, to flight 6 (x 1199), up left to y 495; right, a step up at x 1296
-- (y 479), over the roof to the boss point (the camera at x 1536) and the crane.
--
-- MAMEWALK_M3 picks the walk, a list of legs (below, WALKS). Shooting walks aim at whoever stands on a line of his five aims
-- (right, left, up, the two diagonals), else shoot along the floor in map 2's 8-tick cycle (3 ticks on, 2 with the attack,
-- a crouch, a crouched attack).
local mode = os.getenv("MAMEWALK_M3") or "clear"
local hold = tonumber(os.getenv("MAMEWALK_M3HOLD") or "1500")
local ext = os.getenv("M4_EXT") and assert(loadfile(os.getenv("M4_EXT")))()
local note = function(...) print("pilot: " .. string.format(...)) end
local stuck, last_x, moving = 0, nil, false
local leg, leg_t = 1, 0
local legs
local skip = {}                 -- objects (slot) given up until a tick

local function cycle(t, go)
  local ph = t % 8
  if ph < 3 then return go elseif ph < 5 then return go .. "A" elseif ph < 6 then return "D" else return "DA" end
end
local function riding(s) return (s.flags & 0x10) ~= 0 end
local function jump_up(s) return (s.joy & 0x20) == 0 end

-- whom a shot of weapon 0 from where he stands would meet: returns the aim's keys and the object
local AIMS = {  -- keys, muzzle dx dy, the shot's move a tick
  {"R", 20, -44, 12, 0}, {"L", -20, -44, -12, 0}, {"U", 4, -64, 0, -16},
  {"UR", 28, -60, 8.5, -11.25}, {"UL", -16, -60, -8.5, -11.25},
}
local TARGET = {[0x01] = 24, [0x02] = 24, [0x2b] = 24, [0x1d] = 24, [0x0f] = 24, [0x09] = 24, [0x03] = 24}
local function line_to(s, x, y, hw, hh, max)           -- the first aim whose line meets the box (x, y; half hw, hh)
  local best, bk
  for _, a in ipairs(AIMS) do
    local ox, oy = x - (s.x + a[2]), y - (s.y + a[3])
    local k = (a[4] ~= 0) and ox / a[4] or oy / a[5]   -- ticks to it along the aim
    if k >= -2 and k <= (max or 22) then
      k = math.max(k, 0)
      local ex, ey = ox - a[4] * k, oy - a[5] * k
      if math.abs(ex) <= hw and math.abs(ey) <= hh and (not best or k < best) then best, bk = k, a[1] end
    end
  end
  return best, bk
end
-- no shot goes through a floor: whoever stands a floor up or down is let be unless he is on a flight with him
local function aim_at(s, only)
  local best, bk, bo
  for _, o in ipairs(s.objs) do
    local h = TARGET[o.type]
    if h and o.dying == 0 and o.drawn ~= 0 and (o.hit & 0x0b) ~= 0 and (not skip[o.slot] or s.tick > skip[o.slot])
      and o.x > s.cam_x - 8 and o.x < s.cam_x + 264 and o.y > s.cam_y and (not only or only(o)) then
      local k, keys = line_to(s, o.x, o.y - h, 9, 20)
      if k and (not best or k < best) then best, bk, bo = k, keys, o end
    end
  end
  return bk, bo
end
local function shoot(s, t, keys)
  -- a new press every 4 ticks; a side aim is only held for the turn
  local press = t % 4 < 2
  if keys == "R" or keys == "L" then
    local right = s.aim < 4
    if right ~= (keys == "R") then return keys end
    return press and "A" or "-"
  end
  return press and (keys .. "A") or keys
end

local target_slot, target_t = nil, 0
local function fire_control(s, t)
  local k, o = aim_at(s)
  if not k then target_slot = nil return nil end
  if o.slot ~= target_slot then target_slot, target_t = o.slot, 0 end
  target_t = target_t + 1
  if target_t > 40 then skip[o.slot] = s.tick + 60 target_slot = nil return nil end
  return shoot(s, t, k)
end

local punching = false
local function punch_cycle(s, t, go)
  local ph = t % 12
  local close = (s.hits & 4) ~= 0
  if ph == 2 then return close and (go .. "A") or go end
  if ph == 7 then return close and "DA" or "D" end
  if ph >= 5 and ph <= 9 then return "D" end
  return go
end
-- walks to x on the floor; returns nil when he is there
local function go_to(s, t, x, how)
  local go = (s.x < x) and "R" or "L"
  if s.state == 3 then return (t % 2 == 0) and "A" or "-" end      -- in the clamps: the struggle
  if math.abs(s.x - x) <= 2 then return nil end
  if s.state ~= 0 then return go end
  if stuck >= 14 and jump_up(s) then return go .. "J" end
  if how == "shoot" then
    local k = fire_control(s, t)
    if k then return k end
    return cycle(t, go)
  elseif how == "punch" then
    if stuck < 6 and not punching then return go end
    punching = (t % 12) ~= 11
    if punching then return punch_cycle(s, t, go) end
    return go
  end
  return go
end
local function find(s, typ, var)
  for _, o in ipairs(s.objs) do if o.type == typ and (not var or o.variant == var) then return o end end
end
local function solid(mem, typ)              -- the solids ($FFB3D6, 10 x 22 bytes: flags, type, x, y)
  for k = 0, 9 do
    local b = 0xffb3d6 + 22 * k
    if mem:read_u8(b) ~= 0 and mem:read_u8(b + 1) == typ then return mem:read_u16(b + 2), mem:read_u16(b + 6) end
  end
end

local LEG = {}
function LEG.to(x, how) return function(s, t) return go_to(s, t, x, how) end end
function LEG.stand(n, keys) return function(s, t)
  if s.tick - leg_t >= n then return nil end
  if s.state == 3 then return (t % 2 == 0) and "A" or "-" end
  return keys or "-"
end end
function LEG.finish() return function(s, t) return "END" end end
-- the six flights: the keys up, the foot (x, y), the top (x, y); flight 4 is taken down only (its foot hangs over y 752)
local FLIGHT = {
  {"UR", 602, 992, 720, 880}, {"UL", 437, 880, 304, 752}, {"UL", 437, 752, 304, 624},
  {"UR", 655, 752, 720, 624}, {"UL", 949, 752, 816, 624}, {"UL", 1205, 624, 1072, 496},
}
local OPPOSITE = {UR = "DL", UL = "DR"}
local NUDGE = {0, 1, -1, 2, -2, 3, -3, 4, -4, 6, -6}
-- flight n climbed (up true) or walked down: to its end, then the diagonal held to the other floor. On a floor up-left and
-- up-right walk as left and right do, but down-left and down-right crouch: they only work on the flight's own top
function LEG.flight(n, up, how, stop) local on, since, try = false, 0, 1 return function(s, t)
  local f = FLIGHT[n]
  local x0, y0, y1 = up and f[2] or f[4], up and f[3] or f[5], up and f[5] or f[3]
  local keys = up and f[1] or OPPOSITE[f[1]]
  if s.state == 0 and (s.y == y1 or stop and (up and s.y <= stop or not up and s.y >= stop)) then
    note("flight %d %s: y %d at tick %d (%d, %d), camera (%d, %d)", n, up and "up" or "down", s.y, s.tick, s.x, s.y, s.cam_x, s.cam_y)
    return nil
  end
  if s.state == 3 then return (t % 2 == 0) and "A" or "-" end
  if s.state ~= 0 then return on and keys or "-" end
  if s.y == y0 then
    if on and s.tick - since > (up and 40 or 8) then on, try = false, try % #NUDGE + 1 end
    if not on then
      local x = x0 + (up and 0 or NUDGE[try])
      local out = keys:find("R") and x - s.x or s.x - x            -- on the flight's outer side
      if up and (out < -2 or out > 14) then return go_to(s, t, x, how) or keys end
      if not up and s.x ~= x then
        if math.abs(s.x - x) > 2 then return go_to(s, t, x, how) end
        if try == 1 then x = s.x else return s.x < x and "R" or "L" end
      end
    end
  end
  if not on then on, since = true, s.tick end
  if how == "shoot" then
    local k = fire_control(s, t)
    if k then return k end
    return (t % 8 < 2) and (keys .. "A") or keys
  end
  return keys
end end
-- right to the boss point
function LEG.to_boss(how) return function(s, t)
  if s.boss_point ~= 0 then note("the boss point at tick %d (%d, %d), camera %d", s.tick, s.x, s.y, s.cam_x) return nil end
  return go_to(s, t, 3000, how)
end end

-- the crane: the cab's window ((-16, -56), half 16 x 24), hit from below left or right; whoever walks at him first
local function crane(s, t, o_first)
  if s.state == 3 then return (t % 2 == 0) and "A" or "-" end
  if s.state ~= 0 then return "-" end
  local k, e = aim_at(s, function(q) return (q.b23 & 1) == 0 and q.variant ~= 5 end)
  if k and math.abs(e.x - s.x) < 130 then return shoot(s, t, k) end
  local cab = find(s, 0x16)
  if not cab or cab.dying ~= 0 then return "-" end
  local tx, ty, hw, hh = cab.x - 16, cab.y - 56, 14, 22
  if o_first then
    local op = find(s, 0x01, 5)
    if op and op.dying == 0 then tx, ty, hw, hh = op.x, op.y - 24, 6, 20 end
  end
  local d, keys = line_to(s, tx, ty, hw, hh, 10)
  if d then return shoot(s, t, keys) end
  local want = tx - 62
  if want < s.cam_x + 20 then want = s.cam_x + 20 end
  if math.abs(s.x - want) > 6 then return s.x < want and "R" or "L" end
  if s.aim >= 4 then return "R" end
  return "-"
end
function LEG.fight(o_first) return function(s, t)
  if s.t02 ~= 0 then
    if ext and not JYX.recording then JYX.rec(true) end
    return "-"
  end
  return crane(s, t, o_first)
end end

-- the way up, flight by flight
local function way(how) return {
  LEG.flight(1, true, how), LEG.flight(2, true, how), LEG.flight(3, true, how), LEG.flight(4, false, how),
  LEG.flight(5, true, how), LEG.flight(6, true, how)}
end
local function join(...)
  local out = {}
  for _, l in ipairs({...}) do for _, v in ipairs(l) do out[#out + 1] = v end end
  return out
end

local WALKS = {
  clear = function() return join(way("shoot"), {LEG.to_boss("shoot"), LEG.fight()}) end,
  quiet = function() return join(way("punch"), {LEG.to_boss("punch"), LEG.stand(hold), LEG.finish()}) end,
  idle = function() return {} end,
}
legs = assert(WALKS[mode], "MAMEWALK_M3 " .. mode)()
local keep = mode:find("^die") ~= nil
local ENERGY, CLOCK = 0xffb242, 0xff8fb6

return function(s, mem)
  if ext then ext.after(s) end
  if keep then mem:write_u8(ENERGY, s.energy_max) end
  local t = s.tick + 1
  if last_x and s.x == last_x and s.state == 0 then if moving then stuck = stuck + 1 end else stuck = 0 end
  last_x = s.x
  while legs[leg] do
    local k = legs[leg](s, t, mem)
    if k then
      if k == "END" and ext then ext.flush() end
      moving = k:find("[LR]") ~= nil
      return k
    end
    note("leg %d ends at tick %d (%d, %d)", leg, s.tick, s.x, s.y)
    leg, leg_t = leg + 1, s.tick
  end
  return "-"
end
