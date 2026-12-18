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
--   clear2   as clear, the boss's left vehicle first, then the right one
--   idle     no key
--   high     the presses ridden (the pickup on the second one's platform), the lift up, the girders to the left with
--            their crates, down to the street, the lift up, down and up again; the enemies left alive
--   sniper   the sniper's fireballs left to fly (he crouches under them), then the sniper shot, his rifle taken,
--            its shots in the five aims and crouched, then at a magnet, a drum and the boss's vehicles
--   claw     to the boss; held by the right vehicle's claw (MAMEWALK_M4HOLD ticks with no press, default 150, then the
--            struggle), then by the left one's; the left vehicle destroyed first, then the right one
--   crowd    as quiet to the boss and 300 ticks there; then both vehicles' energy poked to 1 and each destroyed by a
--            jump's shots, nobody else aimed at: the map's end with whoever is still alive
--   slab     the first junk slab ($12) woken and met on the deck: his punch whenever it is within his fist
--   fist     his punch at the first magnet ($21) and at the first press ($1A), their hit boxes within his fist's
--   rifle    the sniper shot soon, his rifle taken, and a shot of weapon 3 left to its end in each of the five aims
--   die_street, die_high, die_press, die_boss, die_time
--            the pilot keeps his energy (MAMEWALK's energy poke off) to the place, then leaves him 1 point (die_time:
--            the clock 0:01; die_press: under a press's way down) and stands still till he dies; a continue by
--            MAMEWALK_CONT; END 150 ticks after the play is back. (The clock's poke must be off for die_time.)
-- The walks that name a hold (quiet, claw) read MAMEWALK_M4HOLD. The frame recorder (jyext.lua's rec.txt) runs from
-- the boss set's death to the end of the walk, and from a death's start to the play's return.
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
local function fight(s, t, order, alone)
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
  local k, e
  if not alone then k, e = aim_at(s, function(q) return (q.b23 & 1) == 0 and q.type ~= 0x1e end) end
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

-- the solids ($FFB3D6, 10 x 22 bytes: flags, type, x, y)
local function solid(mem, typ)
  for k = 0, 9 do
    local b = 0xffb3d6 + 22 * k
    if mem:read_u8(b) ~= 0 and mem:read_u8(b + 1) == typ then return mem:read_u16(b + 2), mem:read_u16(b + 6) end
  end
end
local function find(s, typ)
  for _, o in ipairs(s.objs) do if o.type == typ then return o end end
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
function LEG.fight(order, alone) return function(s, t)
  if s.t02 ~= 0 then
    if ext then JYX.rec(true) end
    return "-"
  end
  return fight(s, t, order, alone)
end end
function LEG.weaken() return function(s, t, mem)              -- the boss set's two energies (+$17) to 1
  for _, o in ipairs(s.objs) do if o.type == 0x22 then mem:write_u8(o.base + 0x17, 1) end end
  note("the vehicles' energy poked to 1 at tick %d", s.tick)
  return nil
end end
function LEG.stand(n, keys) return function(s, t) if s.tick - leg_t >= n then return nil end return keys or "-" end end
function LEG.finish() return function(s, t) return "END" end end
-- the lift, up (to 616) or down (to 744)
function LEG.lift(key) return function(s, t)
  if s.tick - leg_t > 900 then return nil end
  if math.abs(s.x - 1480) > 6 and not riding(s) then return go_to(s, t, 1480) end
  if s.state ~= 0 then return "-" end
  if key == "U" and s.y <= 617 or key == "D" and s.y >= 735 then note("the lift's end, %s: (%d, %d) at tick %d", key, s.x, s.y, s.tick) return nil end
  return key
end end
-- left (or right) to x, a jump at the edge
function LEG.leap(x, edge, n) return function(s, t)
  if s.tick - leg_t > (n or 200) then return nil end
  local go = s.x < x and "R" or "L"
  if math.abs(s.x - x) <= 4 and s.state == 0 then return nil end
  if s.state == 0 and (go == "L" and s.x <= edge or go == "R" and s.x >= edge) and jump_up(s) then return go .. "J" end
  return go
end end
-- crouched before the sniper ($0F) till n of his shots have flown (or a limit), then he is shot
local seen_balls, last_ball = 0, 0
function LEG.duck(n, limit) return function(s, t)
  local o = find(s, 0x0f)
  local balls = 0
  for _, q in ipairs(s.projs) do if q.type == 3 then balls = balls + 1 end end
  if balls > last_ball then seen_balls = seen_balls + balls - last_ball end
  last_ball = balls
  if seen_balls >= n and balls == 0 or s.tick - leg_t > limit or (not o and s.tick - leg_t > 40) then
    note("the sniper's shots seen: %d at tick %d", seen_balls, s.tick)
    return nil
  end
  if s.state ~= 0 then return "-" end
  if o and o.y - s.y < -40 then return (s.x < o.x - 60) and "R" or (s.x > o.x + 60) and "L" or "-" end   -- he is still up
  if o then                                                         -- far enough for the last frames: he backs off
    local d = math.abs(o.x - s.x)
    if d < 96 then return o.x > s.x and "L" or "R" end
    if d > 220 then return o.x > s.x and "R" or "L" end
    if (o.x > s.x) ~= (s.aim < 4) then return o.x > s.x and "R" or "L" end
  end
  return "D"
end end
function LEG.hunt(typ, limit) return function(s, t)
  local o = find(s, typ)
  if not o or o.dying ~= 0 or s.tick - leg_t > limit then return nil end
  local k = aim_at(s, function(q) return q.type == typ end)
  if k then return shoot(s, t, k) end
  if s.state ~= 0 then return "-" end
  if math.abs(o.y - s.y) < 40 and math.abs(o.x - s.x) < 200 then return shoot(s, t, o.x > s.x and "R" or "L") end
  return go_to(s, t, o.x, "shoot")
end end
-- the solid of type 5 (the rifle): walked over
function LEG.take(limit) return function(s, t, mem)
  if s.weapon == 3 then note("weapon 3 at tick %d, %02x shots", s.tick, s.ammo) return nil end
  if s.tick - leg_t > limit then return nil end
  local x = solid(mem, 5)
  if x then return go_to(s, t, x) or "-" end
  return "-"
end end
-- a list of aims, one press each, every gap ticks; he turns first where an aim asks for it
function LEG.aims(list, gap) local k, at = 1, nil return function(s, t)
  local a = list[k]
  if not a then
    if s.tick - at > 40 then return nil end
    return "-"
  end
  if s.state ~= 0 then return "-" end
  at = at or s.tick
  local n = s.tick - at
  if n >= gap then k, at = k + 1, s.tick return "-" end
  if a:find("R") and s.aim >= 4 or a:find("L") and s.aim < 4 then return a:gsub("U", "") end
  if n < gap - 4 then return a ~= "R" and a ~= "L" and a or "-" end
  return (a ~= "R" and a ~= "L") and a .. "A" or "A"
end end
-- a shot at the thing near x when it is there (a magnet in its travel): stands at from, faces it
function LEG.magnet(from, n) return function(s, t)
  local m
  for _, o in ipairs(s.objs) do if o.type == 0x21 and math.abs(o.x - from) < 160 then m = o end end
  if s.tick - leg_t > n or not m or m.dying ~= 0 then return nil end
  if s.state ~= 0 then return "-" end
  if math.abs(s.x - from) > 4 and math.abs(s.x - from) < 200 and s.tick - leg_t < 150 then return s.x < from and "R" or "L" end
  local right = m.x > s.x
  if (s.aim < 4) ~= right then return right and "R" or "L" end
  return (t % 4 < 2) and "A" or "-"
end end
-- held by a claw: he stands at x till the state is 3, n ticks with no press, then the struggle
function LEG.held(x, n, limit) local since return function(s, t)
  if s.state == 3 then
    since = since or s.tick
    if s.tick - since < n then return "-" end
    return (t % 2 == 0) and "A" or "-"
  end
  if since and s.state == 0 then note("free at tick %d, held since %d", s.tick, since) return nil end
  if s.tick - leg_t > limit then return nil end
  if s.state ~= 0 then return "-" end
  if math.abs(s.x - x) > 1 then return s.x < x and "R" or "L" end
  return "-"
end end
-- the first slab ($12): woken (96 px), then he stands at x, faces it and punches whenever it is within his fist
-- ($FFB3C6 bit 2); n ticks
function LEG.slab(x, n) local awake, there, close_t = false, false, nil return function(s, t)
  if s.tick - leg_t > n then return nil end
  if s.state ~= 0 then return "-" end
  local o
  for _, q in ipairs(s.objs) do
    if q.type == 0x12 and (q.hit & 0x0b) ~= 0 and (not o or math.abs(q.x - s.x) < math.abs(o.x - s.x)) then o = q end
  end
  if not o then return awake and "-" or "R" end
  awake = true
  if not there and math.abs(s.x - x) > 2 then return s.x < x and "R" or "L" end
  there = true
  if close_t and t - close_t < 3 then return "A" end
  local right = o.x > s.x
  if (s.aim < 4) ~= right then return right and "R" or "L" end
  if (s.hits & 4) ~= 0 and (not close_t or t - close_t >= 8) then
    close_t = t
    note("a punch at tick %d, the slab (%d, %d), he (%d, %d)", s.tick, o.x, o.y, s.x, s.y)
    return "A"
  end
  return "-"
end end
-- his punch at the thing of type typ: he stands at x, faces it, and punches whenever its hit box ((0, oy), half w x h)
-- is within his fist's ((19, -45), half 11 x 12: $C91A). The game sets $FFB3C6 bit 2 while an enemy its punch can reach
-- is within his fist, and only then his attack punches: counted, then set here for the press. n ticks, then what came
function LEG.fist(typ, x, n, oy, w, h) local there, near, set, over, punches, hit = false, 0, 0, 0, 0, 0 return function(s, t, mem)
  local o
  for _, q in ipairs(s.objs) do if q.type == typ and (not o or math.abs(q.x - s.x) < math.abs(o.x - s.x)) then o = q end end
  if s.tick - leg_t > n then
    note("type %02x: within his fist %d ticks with no punch on, $FFB3C6 bit 2 set by the game in %d; %d punches, %d ticks of "
      .. "a punch on it, +$31 bit 0 set in %d; its energy %s", typ, near, set, punches, over, hit,
      o and o.energy .. ", dying " .. o.dying or "gone")
    return nil
  end
  if s.state ~= 0 then return "-" end
  if not o then return go_to(s, t, x) or "-" end
  if not there and math.abs(s.x - x) > 6 then return s.x < x and "R" or "L" end
  there = true
  if (s.aim < 4) ~= (o.x > s.x) then return o.x > s.x and "R" or "L" end
  local fx, fy = s.x + (s.aim < 4 and 19 or -19), s.y - 45
  local within = math.abs(o.x - fx) < w + 11 and math.abs(o.y + oy - fy) < h + 12
  if (s.flags & 2) ~= 0 then
    if within then
      over = over + 1
      if (mem:read_u8(o.base + 0x31) & 1) ~= 0 then hit = hit + 1 end
    end
    return "-"
  end
  if within then
    near = near + 1
    if (s.hits & 4) ~= 0 then set = set + 1 end
    if (s.joy & 0x10) == 0 and near > 1 then
      punches = punches + 1
      note("a punch at tick %d, type %02x (%d, %d), his fist (%d, %d), he (%d, %d)", s.tick, typ, o.x, o.y, fx, fy, s.x, s.y)
      mem:write_u8(0xffb3c6, s.hits | 4)
      return "A"
    end
  end
  return "-"
end end
-- a death: the place reached, the energy left at 1 (or what = "time": the clock at 0:01), then he stands
local keep = mode:find("^die") ~= nil
local ENERGY, CLOCK = 0xffb242, 0xff8fb6
function LEG.die(what) local died, back return function(s, t, mem)
  keep = false
  if ext and not JYX.recording and s.tick == leg_t then JYX.rec(true) end
  if s.state ~= 6 and not died and s.tick == leg_t then
    if what == "time" then mem:write_u16(CLOCK, 0x0001) else mem:write_u8(ENERGY, 1) end
  end
  if s.state == 6 and not died then died = s.tick note("dying at tick %d, frame %d (%d, %d)", s.tick, s.frame, s.x, s.y) end
  if died and s.state ~= 6 then
    back = back or s.tick
    if s.tick == back then note("the play is back at tick %d, frame %d (%d, %d)", s.tick, s.frame, s.x, s.y) end
    mem:write_u8(ENERGY, s.energy_max)
    if s.tick - back >= 150 then return nil end
  end
  if not died and s.state == 0 and what == "chase" then return go_to(s, t, 3000) end
  return "-"
end end

local FIVE = {"R", "UR", "U", "UL", "L", "D", "R", "DL"}
local WALKS = {
  clear = function() return {LEG.to_boss("shoot"), LEG.fight({1, 2})} end,
  clear2 = function() return {LEG.to_boss("shoot"), LEG.fight({2, 1})} end,
  idle = function() return {} end,
  crowd = function() return {LEG.to_boss("punch"), LEG.stand(300), LEG.weaken(), LEG.fight({1, 2}, true)} end,
  quiet = function() return {LEG.to_boss("punch"), LEG.stand(hold), LEG.finish()} end,
  high = function() return {
    LEG.to(807, "punch"), LEG.stand(330), LEG.to(919, "punch"), LEG.stand(330),
    LEG.to(1470, "punch"), LEG.lift("U"), LEG.stand(20), LEG.leap(1430, 1468),
    LEG.to(1318, "punch"), LEG.stand(60), LEG.leap(1250, 1316, 160), LEG.stand(30),
    LEG.to(1470, "punch"), LEG.lift("U"), LEG.lift("D"), LEG.stand(20), LEG.lift("U"),
    LEG.to_boss("punch"), LEG.stand(120), LEG.finish()} end,
  sniper = function() return {
    LEG.to(1032, "shoot"), LEG.duck(8, 900), LEG.hunt(0x0f, 600), LEG.take(300), LEG.aims(FIVE, 14),
    LEG.magnet(1190, 400), LEG.to(1290, "punch"), LEG.aims({"R", "R"}, 14), LEG.to_boss("shoot"), LEG.fight({1, 2})} end,
  claw = function() return {
    LEG.to_boss("shoot"), LEG.held(1930, tonumber(os.getenv("MAMEWALK_M4HOLD") or "150"), 1200), LEG.held(1870, 20, 1500),
    LEG.fight({2, 1})} end,
  slab = function() return {LEG.to(538, "punch"), LEG.slab(526, 330), LEG.finish()} end,
  fist = function() return {
    LEG.to(463, "punch"), LEG.fist(0x21, 463, 140, -4, 8, 4), LEG.to(764, "shoot"), LEG.fist(0x1a, 764, 260, -8, 24, 8),
    LEG.finish()} end,
  rifle = function() return {
    LEG.to(1032, "shoot"), LEG.duck(1, 500), LEG.hunt(0x0f, 600), LEG.take(300),
    LEG.aims({"U", "R", "UR", "L", "UL", "DL"}, 28), LEG.finish()} end,
  die_street = function() return {LEG.to(1250, "punch"), LEG.die(), LEG.finish()} end,
  die_high = function() return {LEG.to(1470, "punch"), LEG.lift("U"), LEG.stand(20), LEG.leap(1400, 1476), LEG.die(), LEG.finish()} end,
  die_press = function() return {LEG.to(752, "shoot"), LEG.die("chase"), LEG.finish()} end,
  die_boss = function() return {LEG.to_boss("shoot"), LEG.stand(160), LEG.die(), LEG.finish()} end,
  die_time = function() return {LEG.to(1300, "shoot"), LEG.die("time"), LEG.finish()} end,
}
legs = assert(WALKS[mode], "MAMEWALK_M4 " .. mode)()

return function(s, mem)
  if ext then ext.after(s) end
  if keep then mem:write_u8(ENERGY, s.energy_max) end
  local t = s.tick + 1
  if last_x and s.x == last_x and s.state == 0 then stuck = stuck + 1 else stuck = 0 end
  last_x = s.x
  while legs[leg] do
    local k = legs[leg](s, t, mem)
    if k then
      if k == "END" and ext then ext.flush() end
      return k
    end
    note("leg %d ends at tick %d (%d, %d)", leg, s.tick, s.x, s.y)
    leg, leg_t = leg + 1, s.tick
  end
  return "-"
end
