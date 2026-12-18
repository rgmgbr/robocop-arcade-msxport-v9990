-- The pilot of map 4's reference walks (tools/mamewalk.lua's MAMEWALK_PILOT, through tools/v9k/mamev9k.lua;
-- tools/v9k/map4.mk drives it). Step jy1, 2026-12-18.
--
-- Map 4, the junk yard: the street (his y 736), two 16-px steps (x 448 and 512) to the conveyor deck (y 704), the
-- pit (x 736-1007, y 752) with the two presses, a step back up to the street (x 992), the lift (x 1480, y 744 to
-- 616), the upper street (y 608) to the boss point (the camera at x 1792). From the lift's top a girder goes left
-- (y 624, x 1312-1439, two crates), then another (y 640, x 1104-1215).
--
-- MAMEWALK_M4 picks the walk, a list of legs (below, WALKS); every walk keeps going right and jumps when something
-- stops him. Shooting walks aim at whoever stands on a line of his five aims (right, left, up, the two diagonals),
-- else shoot along the street in map 2's 8-tick cycle (right 3, right + attack 2, crouch 1, crouch + attack 2).
--   clear    the way most players go, shooting; the boss's right vehicle first, then the left; to the map's end
--   quiet    the same way with no shot: a punch only at what blocks him; at the boss he stands still for
--            MAMEWALK_M4HOLD ticks (default 1500), then the walk ends
--   high     the presses ridden, the pickup on the second, the lift up, the girders to the left with their crates,
--            down to the street, the lift up, down and up again
--   sniper   the sniper's fireballs left to fly (he crouches under them), then the sniper shot, his rifle taken,
--            its 15 shots in the five aims and crouched, then at a drum, a crate, a magnet
--   claw     to the boss; held by the right vehicle's claw (no press, then the struggle), then by the left one's;
--            the left vehicle destroyed first, then the right one
--   die1..   see DEATHS
-- MAMEWALK_M4KEEP=1: his energy kept by the pilot (the walks that die run without mamewalk's energy poke).
-- M4_EXT: tools/v9k/jy1/jyext.lua (the sprites' owners, the palette's writes, the frame recorder).
local mode = os.getenv("MAMEWALK_M4") or "clear"
local hold = tonumber(os.getenv("MAMEWALK_M4HOLD") or "1500")
local ext = os.getenv("M4_EXT") and assert(loadfile(os.getenv("M4_EXT")))()
local note = function(...) print("pilot: " .. string.format(...)) end
local stuck, last_x = 0, nil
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
local TARGET = {[0x01] = 24, [0x02] = 24, [0x2b] = 24, [0x1d] = 24, [0x08] = 24, [0x0f] = 24, [0x09] = 24, [0x05] = 16, [0x03] = 24}
local function aim_at(s, only)
  local best, bk, bo
  for _, o in ipairs(s.objs) do
    local h = TARGET[o.type]
    if h and o.dying == 0 and o.drawn ~= 0 and (o.hit & 0x0b) ~= 0 and (not skip[o.slot] or s.tick > skip[o.slot])
      and o.x > s.cam_x - 8 and o.x < s.cam_x + 264 and o.y > s.cam_y and (not only or only(o)) then
      for _, a in ipairs(AIMS) do
        local ox, oy = o.x - (s.x + a[2]), (o.y - h) - (s.y + a[3])
        local k = (a[4] ~= 0) and ox / a[4] or oy / a[5]          -- ticks to him along the aim
        if k >= -2 and k <= 22 then
          k = math.max(k, 0)
          local ex, ey = ox - a[4] * k, oy - a[5] * k
          if math.abs(ex) <= 9 and math.abs(ey) <= 20 and (not best or k < best) then best, bk, bo = k, a[1], o end
        end
      end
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

-- walks to x; returns nil when he is there
local punching = false
local function punch_cycle(s, t, go)
  local ph = t % 12
  local close = (s.hits & 4) ~= 0
  if ph == 2 then return close and (go .. "A") or go end
  if ph == 7 then return close and "DA" or "D" end
  if ph >= 5 and ph <= 9 then return "D" end
  return go
end
local function go_to(s, t, x, how)
  local go = (s.x < x) and "R" or "L"
  if math.abs(s.x - x) <= 2 then return nil end
  if s.state ~= 0 then return go end
  if riding(s) and s.y > 612 and s.y < 740 and stuck >= 4 then return "U" end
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

-- the boss: $22 v1 comes from the right, v2 from the left; hit at the driver's window, 57-97 px above the floor
local jump_t
local function vehicles(s)
  local v = {}
  for _, o in ipairs(s.objs) do if o.type == 0x22 and o.dying == 0 and o.energy > 0 then v[o.variant] = o end end
  return v
end
local function fight(s, t, order)
  local v = vehicles(s)
  local o = v[order[1]] or v[order[2]]
  if s.state == 1 and jump_t then                                  -- a jump's shots: one every 4 ticks
    local n = t - jump_t
    return (n >= 3 and n <= 25 and n % 4 < 2) and "A" or "-"
  end
  if s.state == 3 then return (t % 2 == 0) and "A" or "-" end      -- held: the struggle
  if s.state ~= 0 then return "-" end
  if jump_t and t - jump_t <= 3 then return "-" end                 -- the jump starts a tick after the press
  jump_t = nil
  -- whoever walks at him first (not the riders)
  local k, e = aim_at(s, function(q) return (q.b23 & 1) == 0 and q.type ~= 0x1e end)
  if k and math.abs(e.x - s.x) < 130 then return shoot(s, t, k) end
  if not o then return "-" end
  local right = o.variant == 1
  local want = right and math.max(1826, math.min(1930, o.x - 112)) or math.min(2014, math.max(1910, o.x + 112))
  if math.abs(s.x - want) > 12 then return (s.x < want) and "R" or "L" end
  local in_view = o.x > s.cam_x + 4 and o.x < s.cam_x + 252
  if (s.aim < 4) ~= right then return right and "R" or "L" end
  if in_view then
    if not jump_up(s) then return "-" end
    jump_t = t
    return "J"
  end
  return "-"
end

local LEG = {}
-- right to the boss point
function LEG.to_boss(how) return function(s, t)
  if s.boss_point ~= 0 then note("the boss point at tick %d (%d, %d), camera %d", s.tick, s.x, s.y, s.cam_x) return nil end
  if s.x >= 1468 and s.x <= 1492 and s.y > 612 then
    if s.state ~= 0 then return "-" end
    if riding(s) then return "U" end
  end
  return go_to(s, t, 3000, how)
end end
function LEG.to(x, how) return function(s, t) return go_to(s, t, x, how) end end
function LEG.fight(order) return function(s, t)
  if s.t02 ~= 0 then return "-" end
  return fight(s, t, order)
end end
function LEG.stand(n, keys) return function(s, t) if s.tick - leg_t >= n then return nil end return keys or "-" end end
function LEG.finish() return function(s, t) return "END" end end

local WALKS = {
  clear = function() return {LEG.to_boss("shoot"), LEG.fight({1, 2})} end,
  clear2 = function() return {LEG.to_boss("shoot"), LEG.fight({2, 1})} end,
  quiet = function() return {LEG.to_boss("punch"), LEG.stand(hold), LEG.finish()} end,
}
legs = assert(WALKS[mode], "MAMEWALK_M4 " .. mode)()

return function(s, mem)
  if ext then ext.after(s) end
  local t = s.tick + 1
  if last_x and s.x == last_x and s.state == 0 then stuck = stuck + 1 else stuck = 0 end
  last_x = s.x
  while legs[leg] do
    local k = legs[leg](s, t)
    if k then
      if k == "END" and ext then ext.flush() end
      return k
    end
    note("leg %d ends at tick %d (%d, %d)", leg, s.tick, s.x, s.y)
    leg, leg_t = leg + 1, s.tick
  end
  return "-"
end
