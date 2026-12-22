-- The pilot of map 5's reference walks (tools/mamewalk.lua's MAMEWALK_PILOT, through tools/v9k/mamev9k.lua;
-- tools/v9k/map5.mk drives it). Step om1, 2026-12-22; made after round 5's (tools/mamewalk_map3.lua).
--
-- Map 5, the OMNI headquarters (the arcade's round 7), goes from left to right, x 256 to 1792, the camera's y still at 256: a street
-- (his y 480) with the police car, turrets in the wall (x 439, 535, 583), the three spikes (x 719-767), crate 7 (864, weapon 2) and
-- crate 8 (896, energy); a stair flight up (x 959 to 1024) to a bridge over the water (y 416) with five more turrets (x 1031-1431);
-- a flight down (x 1456 to 1520), two turrets, crate 8 (1712), the dome robots (from camera x 1407 and 1455 on), the boss point at
-- camera x 1536 and the boss $2D, which walks from x 1856 to 1632 and back.
--
-- MAMEWALK_M5 picks the walk, a list of legs (below, WALKS). Shooting walks aim at whoever stands on a line of his five aims
-- (right, left, up, the two diagonals), else shoot along the street in map 2's 8-tick cycle (3 ticks on, 2 with the attack, a
-- crouch, a crouched attack).
--   clear    the way most players go, shooting, to the boss's end
--   quiet    the same way with no shot: a punch only at what blocks him; at the boss point he stands still for MAMEWALK_M5HOLD
--            ticks (default 1500), then the walk ends
--   fixed    the turrets left to fire, then shot, each in its turn; the spikes met standing, crouched and jumping, then shot,
--            punched and hit with weapon 3 (poked); the scenery
--   squads   the troopers' squadrons left alive at six stops, then the troopers alone shot
--   flames   the flamethrowers of both kinds met standing, crouched and jumping, then shot
--   robots   the dome robots before the boss point: touched, their bombs left to fall on him and beside him, punched; then both beside
--            the boss, he right before it, crouched, under it; they fall in its fight
--   robots_first   both dome robots shot before the boss comes (their energy poked to 1), then 400 ticks quiet before the boss alone
--   solids   back to the police car; the sniper's shots, his rifle taken and fired in its aims; crate 7 broken, weapon 2 in the five
--            aims and crouched; the crates 8 broken and taken
--   boss_right   he walks through it; shot from its right, destroyed at the right end
--   crowd    quiet to the boss, the energy of everybody else poked so that nobody dies of touching him, 700 ticks there, then the
--            boss's energy poked to 1 and it alone shot: the round's end with the others alive
--   weapon2, weapon3   quiet to the boss point, then that weapon (poked) against the boss, to its end
--   idle     no key
--   die_street, die_spikes, die_flame, die_bomb, die_boss, die_time
--            the pilot keeps his energy to the place, then leaves him 1 point (die_time: the clock 0:01) till he dies; a continue
--            by MAMEWALK_CONT; END 150 ticks after the play is back
-- The frame recorder (jyext.lua's rec.txt) runs from the boss's end to the end of the walk, and from a death's start to the play's
-- return. M4_EXT: tools/v9k/jy1/jyext.lua (the sprites' owners, the palette's writes, the frame recorder).
local mode = os.getenv("MAMEWALK_M5") or "clear"
local hold = tonumber(os.getenv("MAMEWALK_M5HOLD") or "1500")
local ext = os.getenv("M4_EXT") and assert(loadfile(os.getenv("M4_EXT")))()
local note = function(...) print("pilot: " .. string.format(...)) end
local stuck, last_x, moving = 0, nil, false
local leg, leg_t = 1, 0
local legs
local skip = {}                 -- objects (slot) given up until a tick
local ENERGY, CLOCK, BOMB_X = 0xffb242, 0xff8fb6, 0xff983e    -- (a projectile: $28 bytes from $FF983C, its x at +2)
local last_bomb
local BOSS = 0x2d

local function cycle(t, go)
  local ph = t % 8
  if ph < 3 then return go elseif ph < 5 then return go .. "A" elseif ph < 6 then return "D" else return "DA" end
end
local function jump_up(s) return (s.joy & 0x20) == 0 end

-- whom a shot of weapon 0 from where he stands would meet: returns the aim's keys and the object
local AIMS = {  -- keys, muzzle dx dy, the shot's move a tick
  {"R", 20, -44, 12, 0}, {"L", -20, -44, -12, 0}, {"U", 4, -64, 0, -16},
  {"UR", 28, -60, 8.5, -11.25}, {"UL", -16, -60, -8.5, -11.25},
}
-- the middle of a target over its y, its half width and height
local TARGET = {[0x01] = {24, 9, 20}, [0x02] = {24, 9, 20}, [0x2b] = {24, 9, 20}, [0x1d] = {24, 9, 20}, [0x0f] = {24, 9, 20},
  [0x08] = {24, 9, 20}, [0x1f] = {8, 8, 8}, [0x1c] = {16, 8, 16}}
local CROWD = {[0x01] = true, [0x02] = true, [0x2b] = true, [0x1d] = true, [0x0f] = true, [0x08] = true, [0x1c] = true}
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
local function aim_at(s, only)
  local best, bk, bo
  for _, o in ipairs(s.objs) do
    local h = TARGET[o.type]
    if h and o.dying == 0 and o.drawn ~= 0 and (o.hit & 0x0b) ~= 0 and (not skip[o.slot] or s.tick > skip[o.slot])
      and o.x > s.cam_x - 8 and o.x < s.cam_x + 264 and o.y > s.cam_y and (not only or only(o)) then
      local k, keys = line_to(s, o.x, o.y - h[1], h[2], h[3])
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
local function fire_control(s, t, only)
  local k, o = aim_at(s, only)
  if not k then target_slot = nil return nil end
  if o.slot ~= target_slot then target_slot, target_t = o.slot, 0 end
  target_t = target_t + 1
  if target_t > 40 then skip[o.slot] = s.tick + 60 target_slot = nil return nil end
  return shoot(s, t, k)
end
local function of(...)                                 -- a filter for aim_at: these types alone
  local set = {}
  for _, t in ipairs({...}) do set[t] = true end
  return function(o) return set[o.type] end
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
local function nearest(s, typ, max)         -- the nearest living thing of a type
  local o
  for _, q in ipairs(s.objs) do
    if q.type == typ and q.dying == 0 and q.drawn ~= 0 and math.abs(q.x - s.x) < (max or 400)
      and (not o or math.abs(q.x - s.x) < math.abs(o.x - s.x)) then o = q end
  end
  return o
end

local LEG = {}
function LEG.to(x, how) return function(s, t) return go_to(s, t, x, how) end end
function LEG.stand(n, keys) return function(s, t)
  if s.tick - leg_t >= n then return nil end
  return keys or "-"
end end
function LEG.hops(n) return function(s, t)              -- n ticks of jumps on the spot
  if s.tick - leg_t >= n then return nil end
  return s.state == 0 and jump_up(s) and "J" or "-"
end end
function LEG.finish() return function(s, t) return "END" end end
function LEG.to_boss(how) return function(s, t)
  if s.boss_point ~= 0 then note("the boss point at tick %d (%d, %d), camera %d", s.tick, s.x, s.y, s.cam_x) return nil end
  return go_to(s, t, 3000, how)
end end
-- the weapon poked ($FFB247, its rounds $FFB248 in BCD)
function LEG.arm(w, rounds) return function(s, t, mem)
  mem:write_u8(0xffb247, w) mem:write_u8(0xffb248, rounds)
  note("weapon %d poked, %02x rounds, at tick %d", w, rounds, s.tick)
  return nil
end end
-- stands at x and shoots at the given types alone, till none is on a line for 60 ticks, or n ticks
function LEG.fire(x, n, ...) local only, last = of(...), nil return function(s, t)
  last = last or s.tick + 30
  if s.tick - leg_t > n or s.tick - last > 60 then return nil end
  if s.state ~= 0 then return "-" end
  local k = fire_control(s, t, only)
  if k then last = s.tick return k end
  if math.abs(s.x - x) > 2 then return s.x < x and "R" or "L" end
  return "-"
end end
-- under a turret: to its x, the shots straight up till it is gone (n ticks at most)
function LEG.turret(x, n) return function(s, t)
  local o
  for _, q in ipairs(s.objs) do if q.type == 0x1f and q.x == x then o = q end end
  if not o or o.dying ~= 0 or s.tick - leg_t > n then
    note("the turret at x %d %s at tick %d", x, (o and o.dying == 0) and "still there" or "gone", s.tick)
    return nil
  end
  if s.state ~= 0 then return "-" end
  local k = aim_at(s, function(q) return q.slot == o.slot end)
  if k then return shoot(s, t, k) end
  return go_to(s, t, x - 4)
end end
-- his punch (a press whenever something is within his fist, $FFB3C6 bit 2), at x, facing go, crouched or not, for n ticks
function LEG.fist(x, go, n, low) return function(s, t)
  if s.tick - leg_t > n then return nil end
  if s.state ~= 0 then return "-" end
  if math.abs(s.x - x) > 2 then return s.x < x and "R" or "L" end
  if (s.aim < 4) ~= (go == "R") then return go end
  local press = (s.hits & 4) ~= 0 and t % 10 == 0
  if press then note("a punch at tick %d (%d, %d)", s.tick, s.x, s.y) end
  return low and (press and "DA" or "D") or (press and "A" or "-")
end end
-- walks to the nearest thing of a type and stays dx px before it: how = "touch" (into it), "punch", "stand" (no press), "shoot"; n ticks
-- or till it is dead
function LEG.meet(typ, how, dx, n) local slot return function(s, t)
  local o
  for _, q in ipairs(s.objs) do if q.slot == slot and q.type == typ then o = q end end
  if not o then o = nearest(s, typ) slot = o and o.slot end
  if s.tick - leg_t > n then note("%s of type %02x ends at tick %d", how, typ, s.tick) return nil end
  if not o then return "-" end
  if o.dying ~= 0 then note("type %02x dead by %s at tick %d", typ, how, s.tick) return nil end
  if s.state ~= 0 then return "-" end
  local right = o.x > s.x
  if how == "touch" then return right and "R" or "L" end
  local d = math.abs(o.x - s.x)
  if d > dx + 6 then return right and "R" or "L" end
  if how ~= "punch" and d < dx - 6 and s.x > s.cam_x + 24 and s.x < s.cam_x + 232 then return right and "L" or "R" end
  if (s.aim < 4) ~= right then return right and "R" or "L" end
  if how == "punch" then return (s.hits & 4) ~= 0 and t % 10 == 0 and "A" or (d > 22 and t % 3 == 0 and (right and "R" or "L") or "-") end
  if how == "shoot" then return t % 4 < 2 and "A" or "-" end
  if how == "low" then return t % 4 < 2 and "DA" or "D" end
  return "-"
end end
-- stands in a pose ("-", "D" crouched, "J" jumping) till n projectiles of a type have come and gone, or limit ticks
function LEG.shots(typ, n, pose, limit) local seen, last = 0, 0 return function(s, t)
  local now = 0
  for _, q in ipairs(s.projs) do if q.type == typ then now = now + 1 end end
  if now > last then seen = seen + now - last end
  last = now
  if seen >= n and now == 0 or s.tick - leg_t > limit then
    note("%d projectiles of type %d met %s by tick %d", seen, typ, pose, s.tick)
    return nil
  end
  if s.state ~= 0 then return "-" end
  if pose == "J" then return jump_up(s) and "J" or "-" end
  return pose
end end
-- a solid broken from its side: punches till it is gone
function LEG.crush(x, from, n) return function(s, t, mem)
  if s.tick - leg_t > (n or 200) then return nil end
  local there
  for k = 0, 9 do
    local b = 0xffb3d6 + 22 * k
    if mem:read_u8(b) ~= 0 and mem:read_u16(b + 2) == x and mem:read_u8(b + 1) >= 6 and mem:read_u8(b + 1) < 0xe then there = true end
  end
  if not there then return nil end
  if s.state ~= 0 then return "-" end
  if math.abs(s.x - from) > 3 then return s.x < from and "R" or "L" end
  if (s.aim < 4) ~= (x > s.x) then return x > s.x and "R" or "L" end
  local ph = t % 16
  if ph == 2 then return "A" end
  if ph >= 8 then return ph == 11 and "DA" or "D" end
  return "-"
end end
-- crouched before the sniper ($0F) till n of his shots have flown (or a limit)
local seen_balls, last_ball = 0, 0
function LEG.duck(n, limit) return function(s, t)
  local o = find(s, 0x0f)
  local balls = 0
  for _, q in ipairs(s.projs) do if q.type == 3 then balls = balls + 1 end end
  if balls > last_ball then seen_balls = seen_balls + balls - last_ball end
  last_ball = balls
  if seen_balls >= n and balls == 0 or s.tick - leg_t > limit then
    note("the sniper's shots seen: %d at tick %d", seen_balls, s.tick)
    return nil
  end
  if s.state ~= 0 or not o then return "-" end
  local d = math.abs(o.x - s.x)
  if d < 80 then return o.x > s.x and "L" or "R" end
  if d > 200 then return o.x > s.x and "R" or "L" end
  if (o.x > s.x) ~= (s.aim < 4) then return o.x > s.x and "R" or "L" end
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
-- the solid of a type walked over (5: the rifle, 1: weapon 2 out of crate 7, 2: the energy out of crate 8), n ticks at most
function LEG.take(typ, limit) local seen return function(s, t, mem)
  if s.tick - leg_t > limit then note("solid %d not taken by tick %d", typ, s.tick) return nil end
  local x = solid(mem, typ)
  if x then seen = true return go_to(s, t, x) or "-" end
  if seen then note("solid %d gone, weapon %d with %02x, at tick %d", typ, s.weapon, s.ammo, s.tick) return nil end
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
function LEG.weaken(typ, e) return function(s, t, mem)              -- the energy (+$17) of every object of a type
  for _, o in ipairs(s.objs) do if o.type == typ then mem:write_u8(o.base + 0x17, e or 1) end end
  note("type %02x's energy poked to %d at tick %d", typ, e or 1, s.tick)
  return nil
end end

-- the boss: its two hit boxes ($D71A: x +3 and +7 mirrored by its facing, y -89 and -77, halves 16 x 12 and 20 x 16)
local function boss_line(s, b)
  local m = (b.face ~= 0) and -1 or 1
  for _, a in ipairs(AIMS) do
    for k = 0, 12 do
      local x, y = s.x + a[2] + a[4] * k - b.x, s.y + a[3] + a[5] * k - b.y
      if math.abs(x - 3 * m) <= 16 and math.abs(y + 89) <= 12 or math.abs(x - 7 * m) <= 20 and math.abs(y + 77) <= 16 then return a[1] end
    end
  end
end
-- the fight: o.side "L" or "R" of it, o.from, o.to = where it may be hit last, o.only = nobody else is shot
function LEG.boss(o) o = o or {} local side = o.side or "L" return function(s, t)
  if s.t02 ~= 0 then
    if ext and not JYX.recording then JYX.rec(true) end
    return "-"
  end
  local b = find(s, BOSS)
  if s.state ~= 0 then return "-" end
  local last = o.from and b and b.energy <= (o.last or 5)
  if not o.only and not last then
    local k, e = aim_at(s)
    if k and math.abs(e.x - s.x) < 110 then return shoot(s, t, k) end
  end
  if not b then
    if s.boss ~= 0 then return "-" end
    return go_to(s, t, side == "L" and 1640 or 1700, not o.only and "shoot" or nil) or "-"
  end
  if b.dying ~= 0 then return "-" end
  if not last or (b.x >= o.from and b.x <= o.to) then
    local k = boss_line(s, b)
    if k then return shoot(s, t, k) end
  end
  local want = (side == "L") and b.x - 64 or b.x + 64
  want = math.max(s.cam_x + 24, math.min(s.cam_x + 236, want))
  if math.abs(s.x - want) > 5 then return s.x < want and "R" or "L" end
  if (s.aim < 4) ~= (b.x > s.x) then return b.x > s.x and "R" or "L" end
  return "-"
end end
-- through the boss to its right side while it walks left (its touch throws him back, then lets him be for 24 ticks)
function LEG.through(limit) return function(s, t)
  local b = find(s, BOSS)
  if s.tick - leg_t > limit then note("not past the boss at tick %d", s.tick) return nil end
  if b and s.x > b.x + 54 then note("past the boss at tick %d (%d), the boss %d", s.tick, s.x, b.x) return nil end
  if not b then return go_to(s, t, 1690) or "-" end
  return "R"
end end
-- dx px before the boss (at its left), in a pose, n ticks
function LEG.before(dx, pose, n) return function(s, t)
  local b = find(s, BOSS)
  if s.tick - leg_t > n or s.t02 ~= 0 then return nil end
  if s.state ~= 0 then return "-" end
  if not b then return "-" end
  local want = math.max(s.cam_x + 24, b.x - dx)
  if math.abs(s.x - want) > 9 then return s.x < want and "R" or "L" end
  if s.aim >= 4 then return "R" end
  if pose == "J" then return jump_up(s) and "J" or "-" end
  return pose
end end
-- done when a thing (or a projectile, if proj) of a type is within dx, dy of him, or after limit ticks
function LEG.near(typ, dx, dy, limit, proj, x) return function(s, t)
  for _, o in ipairs(proj and s.projs or s.objs) do
    if o.type == typ and (proj or o.dying == 0 and o.drawn ~= 0) and math.abs(o.x - s.x) <= dx and math.abs(o.y - s.y) <= dy then
      note("%s %02x at (%d, %d), he (%d, %d), at tick %d", proj and "projectile" or "type", typ, o.x, o.y, s.x, s.y, s.tick)
      return nil
    end
  end
  if s.tick - leg_t > limit then return nil end
  if x and s.state == 0 then return go_to(s, t, x, "punch") or "-" end
  return "-"
end end
-- a dome robot's bomb (projectile 4) falling within 60 px of him brought over him (its x poked), so that it is what hits him
function LEG.under_bomb(limit) return function(s, t, mem)
  for _, o in ipairs(s.projs) do
    if o.type == 4 and s.state == 0 and o.y >= 425 and o.y < 445 and last_bomb and last_bomb[1] == o.slot and o.y > last_bomb[2] and math.abs(o.x - s.x) < 60 then
      note("the bomb at (%d, %d) brought to his x %d at tick %d", o.x, o.y, s.x, s.tick)
      mem:write_u16(BOMB_X + 0x28 * o.slot, s.x)
      return nil
    end
  end
  last_bomb = nil
  for _, o in ipairs(s.projs) do if o.type == 4 and not last_bomb then last_bomb = {o.slot, o.y} end end
  if s.tick - leg_t > limit then note("no bomb on him by tick %d", s.tick) return nil end
  return "-"
end end
-- a death: the energy left at 1 (what = "time": the clock at 0:01; a number: that much each tick, so that only a loss of it kills him)
-- once the place is reached, then he stands (or plays keys)
local keep = mode:find("^die") ~= nil
function LEG.die(what, keys) local died, back return function(s, t, mem)
  keep = false
  if ext and not JYX.recording and s.tick == leg_t then JYX.rec(true) end
  if s.state ~= 6 and not died and s.tick == leg_t then
    if type(what) == "number" then mem:write_u8(ENERGY, what)
    elseif what == "time" then mem:write_u16(CLOCK, 0x0001) else mem:write_u8(ENERGY, 1) end
  end
  if type(what) == "number" and s.state ~= 6 and not died and s.energy > 0 then mem:write_u8(ENERGY, what) end
  if s.state == 6 and not died then died = s.tick note("dying at tick %d, frame %d (%d, %d)", s.tick, s.frame, s.x, s.y) end
  if died and s.state ~= 6 then
    back = back or s.tick
    if s.tick == back then note("the play is back at tick %d, frame %d (%d, %d)", s.tick, s.frame, s.x, s.y) end
    mem:write_u8(ENERGY, s.energy_max)
    if s.tick - back >= 150 then return nil end
  end
  return not died and keys or "-"
end end

local ALL = {"U", "R", "UR", "L", "UL", "D", "DL"}
local TURRETS = {439, 535, 583, 1031, 1095, 1159, 1383, 1431, 1479, 1543}
local function join(...)
  local out = {}
  for _, l in ipairs({...}) do for _, v in ipairs(l) do out[#out + 1] = v end end
  return out
end
local function turrets(a, b, wait)
  local out = {}
  for k = a, b do
    out[#out + 1] = LEG.to(TURRETS[k] - 60, "punch")
    if wait then out[#out + 1] = LEG.stand(wait) end
    out[#out + 1] = LEG.turret(TURRETS[k], 260)
  end
  return out
end
local function stops(list, n)
  local out = {}
  for _, x in ipairs(list) do out[#out + 1] = LEG.to(x, "punch") out[#out + 1] = LEG.stand(n) end
  return out
end
local WALKS = {
  clear = function() return {LEG.to_boss("shoot"), LEG.boss()} end,
  quiet = function() return {LEG.to_boss("punch"), LEG.stand(hold), LEG.finish()} end,
  idle = function() return {} end,
  fixed = function() return join({LEG.stand(150)}, turrets(1, 3), {LEG.to(690, "punch"), LEG.stand(100), LEG.to(727), LEG.stand(130), LEG.to(743),
    LEG.stand(130, "D"), LEG.to(759), LEG.hops(140), LEG.to(700), LEG.aims({"R", "R", "R", "D", "D", "D"}, 16), LEG.fist(711, "R", 200),
    LEG.fist(711, "R", 200, true), LEG.arm(3, 0x15), LEG.to(700), LEG.aims({"R", "D", "R", "D", "R"}, 40), LEG.hops(60)}, turrets(4, 10, 130),
    {LEG.finish()}) end,
  squads = function() return join(stops({460}, 60), {LEG.fire(460, 200, 0x08)}, stops({640, 760, 900}, 120), {LEG.fire(900, 200, 0x08)},
    stops({1040, 1200, 1290, 1330, 1400}, 120), {LEG.fire(1400, 300, 0x08)}, stops({1470, 1520, 1590}, 120), {LEG.fire(1590, 300, 0x08), LEG.finish()}) end,
  flames = function() return {LEG.to(650, "punch"), LEG.shots(6, 1, "D", 160), LEG.to(708, "punch"), LEG.shots(6, 1, "J", 160), LEG.stand(60),
    LEG.to(960, "punch"), LEG.shots(6, 3, "-", 300), LEG.shots(6, 3, "D", 200), LEG.fire(960, 200, 0x02), LEG.to(1080, "punch"), LEG.shots(6, 4, "J", 300),
    LEG.shots(6, 3, "-", 300), LEG.fire(1100, 200, 0x02), LEG.to(1200, "punch"), LEG.shots(6, 3, "-", 200), LEG.finish()} end,
  robots = function() return {LEG.to(1560, "punch"), LEG.meet(0x1c, "stand", 60, 260), LEG.meet(0x1c, "touch", 0, 60), LEG.meet(0x1c, "punch", 26, 160),
    LEG.meet(0x1c, "low", 70, 400), LEG.to(1610, "punch"), LEG.meet(0x1c, "stand", 40, 200), LEG.meet(0x1c, "touch", 0, 60), LEG.meet(0x1c, "low", 70, 400),
    LEG.to_boss("punch"), LEG.to(1640), LEG.before(76, "-", 260), LEG.before(76, "D", 260), LEG.before(40, "-", 260), LEG.before(76, "J", 200),
    LEG.weaken(BOSS), LEG.boss({only = true})} end,
  robots_first = function() return {LEG.to(1566, "punch"), LEG.stand(40), LEG.weaken(0x1c), LEG.meet(0x1c, "low", 70, 300), LEG.to(1592, "punch"), LEG.stand(60),
    LEG.weaken(0x1c), LEG.meet(0x1c, "low", 70, 300), LEG.to_boss("punch"), LEG.stand(400), LEG.weaken(BOSS), LEG.boss({only = true})} end,
  solids = function() return {LEG.stand(10), LEG.to(300), LEG.stand(30), LEG.to(480, "punch"), LEG.duck(3, 700), LEG.hunt(0x0f, 600), LEG.take(5, 200),
    LEG.aims(ALL, 40), LEG.to(830, "punch"), LEG.crush(864, 834), LEG.take(1, 200), LEG.aims(ALL, 24), LEG.crush(896, 866), LEG.stand(60), LEG.take(2, 200),
    LEG.to(1670, "punch"), LEG.crush(1712, 1682), LEG.stand(20), LEG.take(2, 200), LEG.stand(20), LEG.finish()} end,
  boss_right = function() return {LEG.to_boss("shoot"), LEG.crush(1712, 1682, 100), LEG.to(1696), LEG.through(900), LEG.boss({side = "R", from = 1838, to = 1870, last = 4})} end,
  crowd = function() return {LEG.to_boss("punch"), LEG.stand(100), LEG.to(1606), LEG.stand(600), LEG.weaken(BOSS), LEG.boss({only = true})} end,
  weapon2 = function() return {LEG.to_boss("punch"), LEG.stand(70), LEG.arm(2, 0x80), LEG.boss({only = true})} end,
  weapon3 = function() return {LEG.to_boss("punch"), LEG.stand(70), LEG.arm(3, 0x20), LEG.boss({only = true})} end,
  die_street = function() return {LEG.to(540, "punch"), LEG.die(), LEG.finish()} end,
  die_spikes = function() return {LEG.to(743, "punch"), LEG.die(10), LEG.finish()} end,
  die_flame = function() return {LEG.to(706, "punch"), LEG.die(10), LEG.finish()} end,
  die_bomb = function() return {LEG.to(1550, "shoot"), LEG.fire(1550, 200, 0x02), LEG.fire(1550, 200, 0x08), LEG.under_bomb(900), LEG.die(), LEG.finish()} end,
  die_boss = function() return {LEG.to_boss("shoot"), LEG.stand(100), LEG.near(BOSS, 200, 20, 900), LEG.die(10), LEG.finish()} end,
  die_time = function() return {LEG.to(1000, "shoot"), LEG.die("time"), LEG.finish()} end,
}
legs = assert(WALKS[mode], "MAMEWALK_M5 " .. mode)()

return function(s, mem)
  if ext then ext.after(s) end
  if keep then mem:write_u8(ENERGY, s.energy_max) end
  if mode == "crowd" and s.cam_x >= 1200 then           -- nobody dies near the boss but the boss
    for _, o in ipairs(s.objs) do if CROWD[o.type] and o.dying == 0 then mem:write_u8(o.base + 0x17, 9) end end
  end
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
