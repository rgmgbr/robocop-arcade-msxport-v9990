-- The pilot of map 6's reference walks (tools/mamewalk.lua's MAMEWALK_PILOT, through tools/v9k/mamev9k.lua;
-- tools/v9k/map6.mk drives it). Step oc1, 2026-12-23; made after round 7's (tools/mamewalk_map5.lua).
--
-- Map 6, OMNI's own building (the arcade's round 8), is climbed in a zigzag, 512 px wide, a floor every 128 px (his y on them:
-- 1248, 1136, 1008, 880, 752, 624, 480), by six lifts, by turns at the right (x 736) and at the left (x 288). A bar drops at
-- x 503 on every floor but the last; lasers hang on 2F (x 535-599) and 3F (311-375), spikes stand on 1F (535-567, 663-695).
-- The boss point: the camera at y 256 and x 384 or more; both robots come, $2C v2 from x 287 and $2A v2 from x 735.
--
-- MAMEWALK_M6 picks the walk, a list of legs (below, WALKS). Shooting walks aim at whoever stands on a line of his five aims on
-- his own floor (right, left, up, the two diagonals), else shoot along the floor in map 2's 8-tick cycle.
--   clear    the way most players go, shooting, up all six lifts, both robots destroyed ($2C first)
--   quiet    the same way with no shot: a punch only at what blocks him (the bars, the dome robots); at the boss point he stands
--            still for MAMEWALK_M6HOLD ticks (default 1500), then the walk ends
-- The others' names and what each does: WALKS below, in the same words as tools/v9k/map6.mk.
-- The frame recorder (jyext.lua's rec.txt) runs from the last robot's end to the end of the walk, and from a death's start to the
-- play's return. M4_EXT: tools/v9k/jy1/jyext.lua (the sprites' owners, the palette's writes, the frame recorder).
local mode = os.getenv("MAMEWALK_M6") or "clear"
local hold = tonumber(os.getenv("MAMEWALK_M6HOLD") or "1500")
local ext = os.getenv("M4_EXT") and assert(loadfile(os.getenv("M4_EXT")))()
local note = function(...) print("pilot: " .. string.format(...)) end
local stuck, last_x, moving = 0, nil, false
local leg, leg_t = 1, 0
local legs
local skip = {}                 -- objects (slot) given up until a tick
local ENERGY, CLOCK, BOMB_X = 0xffb242, 0xff8fb6, 0xff983e    -- (a projectile: $28 bytes from $FF983C, its x at +2)
local last_bomb
local B2A, B2C = 0x2a, 0x2c

local function cycle(t, go)
  local ph = t % 8
  if ph < 3 then return go elseif ph < 5 then return go .. "A" elseif ph < 6 then return "D" else return "DA" end
end
local function jump_up(s) return (s.joy & 0x20) == 0 end
local function riding(s) return (s.flags & 0x10) ~= 0 end

-- whom a shot of weapon 0 from where he stands would meet: returns the aim's keys and the object
local AIMS = {  -- keys, muzzle dx dy, the shot's move a tick
  {"R", 20, -44, 12, 0}, {"L", -20, -44, -12, 0}, {"U", 4, -64, 0, -16},
  {"UR", 28, -60, 8.5, -11.25}, {"UL", -16, -60, -8.5, -11.25},
}
-- the middle of a target over its y, its half width and height
local TARGET = {[0x01] = {24, 9, 20}, [0x2b] = {24, 9, 20}, [0x1d] = {24, 9, 20}, [0x0f] = {24, 9, 20}, [0x1f] = {8, 8, 8},
  [0x1c] = {16, 8, 16}}
local CROWD = {[0x01] = true, [0x2b] = true, [0x1d] = true, [0x0f] = true, [0x1c] = true}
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
local function same_floor(s, o) return o.y <= s.y + 10 and o.y > s.y - 118 end
local function aim_at(s, only)
  local best, bk, bo
  for _, o in ipairs(s.objs) do
    local h = TARGET[o.type]
    if h and o.dying == 0 and o.drawn ~= 0 and (o.hit & 0x0b) ~= 0 and (not skip[o.slot] or s.tick > skip[o.slot]) and same_floor(s, o)
      and o.x > s.cam_x - 8 and o.x < s.cam_x + 264 and o.y > s.cam_y and (not only or only(o)) then
      local k, keys = line_to(s, o.x, o.y - h[1], h[2], h[3])
      if o.type == 0x1c and math.abs(o.y - s.y) < 8 and math.abs(o.x - s.x) < 120 then       -- he crouches for a dome robot
        k, keys = math.abs(o.x - s.x) / 12, "D"
      end
      if k and (not best or k < best) then best, bk, bo = k, keys, o end
    end
  end
  return bk, bo
end
local function shoot(s, t, keys, o)
  -- a new press every 4 ticks; a side aim is only held for the turn
  local press = t % 4 < 2
  if keys == "D" then
    local right = o.x > s.x
    if (s.aim < 4) ~= right then return right and "R" or "L" end
    return press and "DA" or "D"
  end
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
  if target_t > 50 then skip[o.slot] = s.tick + 60 target_slot = nil return nil end
  return shoot(s, t, k, o)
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
  if s.state ~= 0 or riding(s) then return go end                -- on a lift a crouch would take it down
  if stuck >= 40 and jump_up(s) then return go .. "J" end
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
local function at(s, typ, x)                -- the thing of a type that hangs or stands at x on his floor
  for _, o in ipairs(s.objs) do if o.type == typ and o.x == x and same_floor(s, o) then return o end end
end
local function solid(mem, typ)              -- the solids ($FFB3D6, 10 x 22 bytes: flags, type, x, y)
  for k = 0, 9 do
    local b = 0xffb3d6 + 22 * k
    if mem:read_u8(b) ~= 0 and mem:read_u8(b + 1) == typ then return mem:read_u16(b + 2), mem:read_u16(b + 6) end
  end
end
local function nearest(s, typ, max)         -- the nearest living thing of a type on his floor
  local o
  for _, q in ipairs(s.objs) do
    if q.type == typ and q.dying == 0 and q.drawn ~= 0 and same_floor(s, q) and math.abs(q.x - s.x) < (max or 400)
      and (not o or math.abs(q.x - s.x) < math.abs(o.x - s.x)) then o = q end
  end
  return o
end

local LEG = {}
function LEG.to(x, how) return function(s, t) return go_to(s, t, x, how) end end
function LEG.note(text) return function(s) note("%s at tick %d (%d, %d), camera (%d, %d)", text, s.tick, s.x, s.y, s.cam_x, s.cam_y) return nil end end
function LEG.stand(n, keys) return function(s, t)
  if s.tick - leg_t >= n then return nil end
  return keys or "-"
end end
function LEG.hops(n) return function(s, t)              -- n ticks of jumps on the spot
  if s.tick - leg_t >= n then return nil end
  return s.state == 0 and jump_up(s) and "J" or "-"
end end
function LEG.finish() return function(s, t) return "END" end end
-- the six lifts: x, his y at the foot and at the top
local LIFT = {{736, 1248, 1136}, {288, 1136, 1008}, {736, 1008, 880}, {288, 880, 752}, {736, 752, 624}, {288, 624, 480}}
-- lift n taken up (key "U") or down ("D") to its end, or to his y = stop
function LEG.lift(n, key, how, stop, limit) return function(s, t)
  local f = LIFT[n]
  local goal = stop or (key == "U" and f[3] or f[2])
  if (key == "U" and s.y <= goal or key == "D" and s.y >= goal) and (stop or not riding(s) or s.y == goal) and (riding(s) or math.abs(s.x - f[1]) < 30) then
    note("lift %d %s: y %d at tick %d (x %d), camera (%d, %d)", n, key, s.y, s.tick, s.x, s.cam_x, s.cam_y)
    return nil
  end
  if limit and s.tick - leg_t > limit then note("lift %d %s given up at y %d, tick %d", n, key, s.y, s.tick) return nil end
  if riding(s) and math.abs(s.x - f[1]) < 30 then return key end
  if math.abs(s.x - f[1]) > 6 then return go_to(s, t, f[1], how) end
  if s.state ~= 0 then return "-" end
  return key
end end
function LEG.to_boss(how) return function(s, t)
  if s.boss_point ~= 0 then note("the boss point at tick %d (%d, %d), camera (%d, %d)", s.tick, s.x, s.y, s.cam_x, s.cam_y) return nil end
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
-- under a turret of his floor: to its x, the shots straight up till it is gone (n ticks at most)
function LEG.turret(x, n) return function(s, t)
  local o = at(s, 0x1f, x)
  if not o or o.dying ~= 0 or s.tick - leg_t > (n or 200) then
    note("the turret at x %d %s at tick %d", x, (o and o.dying == 0) and "still there" or "gone", s.tick)
    return nil
  end
  if s.state ~= 0 then return "-" end
  local k = aim_at(s, function(q) return q.slot == o.slot end)
  if k then return shoot(s, t, k, o) end
  return go_to(s, t, x < 300 and 301 or math.min(752, x - 4), "punch") or "-"      -- (he walks from x 272 to 752)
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
-- walks to the nearest thing of a type and stays dx px before it: how = "touch" (into it), "punch", "stand" (no press), "shoot",
-- "low" (crouched shots); n ticks or till it is dead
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
  if d < 70 then return o.x > s.x and "L" or "R" end
  if d > 200 then return o.x > s.x and "R" or "L" end
  if (o.x > s.x) ~= (s.aim < 4) then return o.x > s.x and "R" or "L" end
  return "D"
end end
function LEG.hunt(typ, limit) return function(s, t)
  local o = find(s, typ)
  if not o or o.dying ~= 0 or s.tick - leg_t > limit then return nil end
  local k, q = aim_at(s, function(p) return p.type == typ end)
  if k then return shoot(s, t, k, q) end
  if s.state ~= 0 then return "-" end
  if math.abs(o.y - s.y) < 40 and math.abs(o.x - s.x) < 200 then return shoot(s, t, o.x > s.x and "R" or "L", o) end
  return go_to(s, t, o.x, "shoot")
end end
-- the solid of a type walked over (5: the rifle), n ticks at most
function LEG.take(typ, limit) local seen return function(s, t, mem)
  if s.tick - leg_t > limit then note("solid %d not taken by tick %d", typ, s.tick) return nil end
  local x = solid(mem, typ)
  if x then seen = true return go_to(s, t, x) or "-" end
  if seen then note("solid %d gone, weapon %d with %02x, at tick %d", typ, s.weapon, s.ammo, s.tick) return nil end
  return "-"
end end
-- a list of aims, one press each, every gap ticks; he turns first where an aim asks for it
function LEG.aims(list, gap) local k, at_t = 1, nil return function(s, t)
  local a = list[k]
  if not a then
    if s.tick - at_t > 40 then return nil end
    return "-"
  end
  if s.state ~= 0 then return "-" end
  at_t = at_t or s.tick
  local n = s.tick - at_t
  if n >= gap then k, at_t = k + 1, s.tick return "-" end
  if a:find("R") and s.aim >= 4 or a:find("L") and s.aim < 4 then return a:gsub("U", "") end
  if n < gap - 4 then return a ~= "R" and a ~= "L" and a or "-" end
  return (a ~= "R" and a ~= "L") and a .. "A" or "A"
end end
function LEG.weaken(typ, e) return function(s, t, mem)              -- the energy (+$17) of every object of a type
  for _, o in ipairs(s.objs) do if o.type == typ then mem:write_u8(o.base + 0x17, e or 1) end end
  note("type %02x's energy poked to %d at tick %d", typ, e or 1, s.tick)
  return nil
end end

-- a robot: its two hit boxes ($D71A: x +3 and +7 mirrored by its facing, y -89 and -77, halves 16 x 12 and 20 x 16)
local function boss_line(s, b)
  local m = (b.face ~= 0) and -1 or 1
  for _, a in ipairs(AIMS) do
    for k = 0, 12 do
      local x, y = s.x + a[2] + a[4] * k - b.x, s.y + a[3] + a[5] * k - b.y
      if math.abs(x - 3 * m) <= 16 and math.abs(y + 89) <= 12 or math.abs(x - 7 * m) <= 20 and math.abs(y + 77) <= 16 then return a[1] end
    end
  end
end
-- the fight: o.first the type shot first; o.only = nobody else is shot; o.till: it ends with that type's death
local function other(typ) return typ == B2C and B2A or B2C end
function LEG.fight(o) o = o or {} local first = o.first or B2C local seen, over_t = false, nil return function(s, t)
  if s.t02 ~= 0 then
    if ext and not JYX.recording then JYX.rec(true) end
    return "-"
  end
  local b = find(s, first)
  if b then seen = true end
  if b and b.dying ~= 0 then if o.till == first then note("type %02x dead at tick %d", first, s.tick) return nil end b = nil end
  if not b and seen then
    if o.till == first then return nil end
    b = find(s, other(first))
    if b and b.dying ~= 0 then b = nil end
  end
  if s.state ~= 0 then return "-" end
  if not o.only then
    local k, e = aim_at(s)
    if k and math.abs(e.x - s.x) < 110 then return shoot(s, t, k, e) end
  end
  if not b then return seen and "-" or go_to(s, t, 512) or "-" end
  local k = boss_line(s, b)
  if k then return shoot(s, t, k) end
  -- on the side of the fight's middle: $2C's right, $2A's left (or the outer side, o.outer)
  local right = (b.type == B2C) ~= (o.outer == true)
  local want = right and b.x + 66 or b.x - 66
  want = math.max(272, math.min(752, want))
  if math.abs(s.x - want) > 5 then return s.x < want and "R" or "L" end
  if (s.aim < 4) ~= (b.x > s.x) then return b.x > s.x and "R" or "L" end
  return "-"
end end

local function join(...)
  local out = {}
  for _, l in ipairs({...}) do for _, v in ipairs(l) do out[#out + 1] = v end end
  return out
end
-- the way up, lift a to lift b
local function way(how, a, b)
  local out = {}
  for n = a or 1, b or 6 do out[#out + 1] = LEG.lift(n, "U", how) end
  return out
end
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
    if o.type == 4 and s.state == 0 and o.y >= s.y - 55 and o.y < s.y - 35 and last_bomb and last_bomb[1] == o.slot and o.y > last_bomb[2] and math.abs(o.x - s.x) < 60 then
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
-- jumps with an attack at their top (at what hangs under the ceiling), n ticks
function LEG.high(n) return function(s, t)
  if s.tick - leg_t >= n then return nil end
  if s.state == 0 then return jump_up(s) and "J" or "-" end
  return (s.joy & 0x10) == 0 and s.tick % 6 < 2 and "A" or "-"
end end
-- off a lift: a jump to a side (go = "L" or "R"), then to x
function LEG.off(go, x) local jumped return function(s, t)
  if not jumped then
    if s.state == 0 then return jump_up(s) and go .. "J" or go end
    jumped = true note("off the lift at tick %d (%d, %d), camera (%d, %d)", s.tick, s.x, s.y, s.cam_x, s.cam_y)
  end
  if s.state ~= 0 then return go end
  return go_to(s, t, x, "punch")
end end
-- both robots kept at 1 point, to die close together, by weapon 3 out of a jump, he at the left of both (one shot for both was meant: they stood 272 to 288 px apart,
-- out of its reach, and died 96 ticks apart)
function LEG.both(limit) return function(s, t, mem)
  local c, a = find(s, B2C), find(s, B2A)
  if not c or not a then return s.tick - leg_t < 200 and "-" or nil end
  if c.dying ~= 0 or a.dying ~= 0 then note("the first of them dies at tick %d ($2C %d, $2A %d)", s.tick, c.dying, a.dying) return nil end
  mem:write_u8(c.base + 0x17, 1) mem:write_u8(a.base + 0x17, 1)
  if s.tick - leg_t > limit then return nil end
  if s.state == 1 and s.y <= 456 and s.y >= 436 and (s.joy & 0x10) == 0 and s.aim < 4 then return "RA" end
  if s.state == 1 then return "R" end
  if s.state ~= 0 then return "-" end
  local want = math.max(272, c.x - 74)
  if s.x > want + 4 or s.x < want - 10 then return s.x < want and "R" or "L" end
  if s.aim >= 4 then return "R" end
  if a.x - c.x < 276 and c.x >= 340 and jump_up(s) then return "RJ" end
  return "-"
end end
-- n ticks at x in a pose, whatever comes
function LEG.pose(x, n, pose) return function(s, t)
  if s.tick - leg_t > n or s.t02 ~= 0 then return nil end
  if s.state ~= 0 then return "-" end
  if math.abs(s.x - x) > 9 then return s.x < x and "R" or "L" end
  if pose == "J" then return jump_up(s) and "J" or "-" end
  return pose
end end
-- through a robot to its other side: walks to x whatever throws him back, limit ticks
function LEG.through(x, limit) return function(s, t)
  if math.abs(s.x - x) < 4 or s.tick - leg_t > limit then note("at x %d (for %d) at tick %d", s.x, x, s.tick) return nil end
  if s.state ~= 0 then return "-" end
  return (s.x < x and "R" or "L") .. ((t % 40 < 2 and jump_up(s)) and "J" or "")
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
  if s.state == 6 and not died then died = s.tick note("dying at tick %d, frame %d (%d, %d), camera (%d, %d)", s.tick, s.frame or 0, s.x, s.y, s.cam_x, s.cam_y) end
  if died and s.state ~= 6 then
    back = back or s.tick
    if s.tick == back then note("the play is back at tick %d, frame %d (%d, %d), camera (%d, %d)", s.tick, s.frame or 0, s.x, s.y, s.cam_x, s.cam_y) end
    mem:write_u8(ENERGY, s.energy_max)
    if s.tick - back >= 150 then return nil end
  end
  return not died and keys or "-"
end end

local ALL = {"U", "R", "UR", "L", "UL", "D", "DL"}
local function turrets(list, wait)
  local out = {}
  for _, x in ipairs(list) do
    if wait then out[#out + 1] = LEG.to(math.max(310, x - 50), "punch") out[#out + 1] = LEG.stand(wait) end
    out[#out + 1] = LEG.turret(x, 200)
  end
  return out
end
local WALKS = {
  clear = function() return join(way("shoot"), {LEG.to_boss("shoot"), LEG.fight()}) end,
  quiet = function() return join(way("punch"), {LEG.to_boss("punch"), LEG.stand(hold), LEG.finish()}) end,
  idle = function() return {} end,
  after = function() return {} end,      -- round 9's first ticks; round 8 before them by n8n's keys (LAG below)
  -- 1F to 4F: the spikes stood on, crouched on, jumped over, shot, punched, hit by weapon 3; the lasers stood under, crouched under, jumped
  -- under, shot, struck at in jumps, hit by weapon 3; the turrets left to fire, then shot
  fixed = function() return join({LEG.to(551, "punch"), LEG.stand(130), LEG.stand(130, "D"), LEG.hops(140), LEG.to(500), LEG.aims({"R", "R", "R", "D", "D", "D"}, 16),
    LEG.fist(520, "R", 150), LEG.fist(520, "R", 150, true), LEG.arm(3, 0x15), LEG.to(500), LEG.aims({"R", "D", "R", "D", "R"}, 40), LEG.to(679, "punch"), LEG.stand(120),
    LEG.turret(759, 260), LEG.lift(1, "U", "punch")}, turrets({759, 695}, 140), {LEG.to(599, "punch"), LEG.stand(130), LEG.stand(130, "D"), LEG.hops(120), LEG.high(120),
    LEG.to(595), LEG.aims({"U", "U", "U"}, 20), LEG.to(567), LEG.stand(130), LEG.to(531), LEG.stand(130), LEG.arm(3, 0x15), LEG.aims({"U", "U"}, 40), LEG.to(563), LEG.aims({"U", "U"}, 40)},
    turrets({487, 423}, 140), {LEG.lift(2, "U", "punch"), LEG.to(311, "punch"), LEG.stand(100), LEG.to(343), LEG.stand(100, "D"), LEG.to(375), LEG.stand(100)},
    turrets({487, 679, 759}, 100), {LEG.lift(3, "U", "punch"), LEG.stand(60), LEG.finish()}) end,
  -- the turrets of 5F and 6F left to fire while he stands among them, then shot, each from below; the ten under the top floor
  turrets = function() return join(way("punch", 1, 4), turrets({263, 375, 487, 583, 679, 711}, 60), {LEG.lift(5, "U", "punch"), LEG.stand(150), LEG.turret(759, 200)}, turrets({615, 583, 551}, 60), {
    LEG.to(520, "punch"), LEG.stand(260)}, turrets({519, 471, 439, 407, 375, 343}), {LEG.lift(6, "U", "punch"), LEG.stand(60), LEG.finish()}) end,
  -- the dome robots: met standing, touched, punched, shot crouched; their bombs beside him; many alive on 5F and 6F
  robots = function() return join({LEG.lift(1, "U", "punch"), LEG.to(440, "punch"), LEG.stand(260), LEG.meet(0x1c, "touch", 0, 90), LEG.meet(0x1c, "punch", 26, 200), LEG.stand(120),
    LEG.meet(0x1c, "low", 70, 300)}, way("punch", 2, 4), {LEG.to(360, "punch"), LEG.stand(260), LEG.to(470, "punch"), LEG.stand(260), LEG.to(560, "punch"), LEG.stand(400, "D"), LEG.to(640, "punch"),
    LEG.stand(200), LEG.lift(5, "U", "punch"), LEG.to(600, "punch"), LEG.stand(400), LEG.meet(0x1c, "low", 70, 300), LEG.to(440, "punch"), LEG.stand(300), LEG.lift(6, "U", "punch"),
    LEG.stand(30), LEG.finish()}) end,
  -- the bars: 1F's by weapon 0, 2F's by the fist, 3F's by weapon 1, 4F's by weapon 2 (then 3), 5F's crouched by the fist, 6F's by weapon 3
  bars = function() return {LEG.to(470, "punch"), LEG.stand(20), LEG.aims({"R", "R", "R", "R", "R", "R", "R", "R", "R"}, 12), LEG.lift(1, "U", "punch"), LEG.to(536, "punch"),
    LEG.fist(516, "L", 120), LEG.lift(2, "U", "punch"), LEG.to(470, "punch"), LEG.arm(1, 0x50), LEG.stand(30), LEG.aims({"R", "R", "R", "R", "R", "R", "R", "R"}, 14), LEG.lift(3, "U", "punch"),
    LEG.to(536, "punch"), LEG.arm(2, 0x30), LEG.stand(30), LEG.aims({"L", "L", "L"}, 24), LEG.arm(3, 0x15), LEG.aims({"L", "L"}, 40), LEG.lift(4, "U", "punch"), LEG.to(490, "punch"),
    LEG.fist(489, "R", 160, true), LEG.lift(5, "U", "punch"), LEG.to(536, "punch"), LEG.arm(3, 0x15), LEG.stand(30), LEG.aims({"L", "L"}, 40), LEG.finish()} end,
  -- the lifts: to both ends of 1F; lift 1 halfway up, down, up, halfway down and up again, left by a jump on its way; the others up and down
  -- with whoever is near; 3F and 4F walked to their far ends; down again a floor and up
  lifts = function() return {LEG.to(272, "punch"), LEG.stand(20), LEG.to(752, "punch"), LEG.stand(20), LEG.lift(1, "U", "punch", 1190), LEG.stand(20), LEG.lift(1, "D"), LEG.stand(20),
    LEG.lift(1, "U", nil, 1170), LEG.off("L", 690), LEG.stand(40), LEG.lift(1, "U", "punch"), LEG.stand(20), LEG.lift(1, "D", nil, 1190), LEG.stand(60), LEG.lift(1, "D"), LEG.stand(20),
    LEG.lift(1, "U"), LEG.to(746), LEG.stand(20), LEG.to(650, "punch"), LEG.stand(30), LEG.lift(1, "D", "punch"), LEG.to(640, "punch"), LEG.stand(60), LEG.lift(1, "U", "punch"),
    LEG.to(272, "punch"), LEG.stand(20), LEG.lift(2, "U", "punch", 1070), LEG.stand(100), LEG.lift(2, "D"), LEG.lift(2, "U"), LEG.to(280), LEG.stand(20), LEG.to(400, "punch"),
    LEG.lift(2, "D", "punch"), LEG.stand(20), LEG.lift(2, "U", "punch"), LEG.to(752, "punch"), LEG.stand(20), LEG.lift(3, "U", "punch", 940), LEG.stand(60), LEG.off("L", 640),
    LEG.stand(60), LEG.lift(3, "U", "punch"), LEG.to(746), LEG.lift(4, "U", "punch"), LEG.lift(4, "D"), LEG.lift(4, "U"), LEG.off("L", 272), LEG.stand(30), LEG.lift(4, "U"), LEG.lift(5, "U", "punch"), LEG.stand(40), LEG.lift(5, "D"), LEG.to(600, "punch"),
    LEG.stand(100), LEG.lift(5, "U", "punch"), LEG.lift(6, "U", "punch"), LEG.to(280), LEG.stand(20), LEG.lift(6, "D"), LEG.stand(20), LEG.lift(6, "U"), LEG.to(330), LEG.stand(20), LEG.finish()} end,
  -- the sniper's shots, his rifle taken and fired in its aims; every pickup taken, weapons 1 and 2 fired in their aims, the crate
  items = function() return {LEG.to(470, "punch"), LEG.fire(470, 200, 0x01, 0x1d, 0x2b), LEG.duck(3, 700), LEG.hunt(0x0f, 600), LEG.take(5, 200), LEG.aims(ALL, 40),
    LEG.lift(1, "U", "punch"), LEG.lift(2, "U", "punch"), LEG.to(752, "punch"), LEG.stand(10), LEG.to(690), LEG.aims(ALL, 24), LEG.lift(3, "U", "punch"), LEG.to(746), LEG.stand(10),
    LEG.to(690), LEG.aims(ALL, 24), LEG.to(272, "punch"), LEG.stand(20), LEG.lift(4, "U", "punch"), LEG.lift(5, "U", "punch"), LEG.to(715, "punch"), LEG.stand(30), LEG.aims({"L", "L", "L", "L"}, 20),
    LEG.fist(706, "L", 120), LEG.to(660, "punch"), LEG.stand(30), LEG.to(272, "punch"), LEG.stand(40), LEG.lift(6, "U", "punch"), LEG.finish()} end,
  -- the fights
  fight_a = function() return join(way("punch"), {LEG.to_boss("punch"), LEG.stand(64), LEG.fight({first = B2A})}) end,
  fight_both = function() return join(way("punch"), {LEG.to_boss("punch"), LEG.stand(70), LEG.both(900), LEG.fight()}) end,
  crowd = function() return join(way("punch"), {LEG.to_boss("punch"), LEG.stand(300), LEG.weaken(B2C), LEG.fight({only = true, till = B2C}), LEG.weaken(B2A), LEG.fight({first = B2A, only = true})}) end,
  places = function() return join(way("punch"), {LEG.to_boss("punch"), LEG.pose(512, 260, "-"), LEG.pose(512, 200, "D"), LEG.pose(470, 160, "-"), LEG.pose(560, 160, "J"), LEG.through(752, 500),
    LEG.pose(752, 260, "-"), LEG.pose(700, 160, "D"), LEG.through(270, 900), LEG.pose(270, 260, "-"), LEG.pose(270, 160, "D"), LEG.lift(6, "D", nil, nil, 500), LEG.stand(200), LEG.to(480, "punch"), LEG.stand(100),
    LEG.lift(6, "U", "punch", nil, 900), LEG.stand(60), LEG.weaken(B2C, 2), LEG.weaken(B2A, 2), LEG.fight({outer = true})}) end,
  weapon12 = function() return join(way("punch"), {LEG.to_boss("punch"), LEG.stand(70), LEG.arm(1, 0x90), LEG.fight({till = B2C}), LEG.arm(2, 0x90), LEG.fight({first = B2A})}) end,
  weapon3 = function() return join(way("punch"), {LEG.to_boss("punch"), LEG.stand(70), LEG.arm(3, 0x50), LEG.fight({first = B2A, till = B2A}), LEG.arm(3, 0x50), LEG.fight()}) end,
  -- the deaths
  die_lift = function() return {LEG.lift(1, "U", "punch"), LEG.lift(2, "U", "punch", 1080), LEG.die(), LEG.finish()} end,
  die_laser = function() return {LEG.lift(1, "U", "punch"), LEG.to(599, "punch"), LEG.die(10), LEG.finish()} end,
  die_spikes = function() return {LEG.to(551, "punch"), LEG.die(10), LEG.finish()} end,
  die_bomb = function() return {LEG.lift(1, "U", "punch"), LEG.to(440, "punch"), LEG.under_bomb(900), LEG.die(), LEG.finish()} end,
  die_boss = function() return join(way("punch"), {LEG.to_boss("punch"), LEG.stand(160), LEG.near(B2C, 100, 20, 900), LEG.die(10), LEG.finish()}) end,
  die_time = function() return {LEG.lift(1, "U", "punch"), LEG.to(660, "punch"), LEG.die("time"), LEG.finish()} end,
}
legs = assert(WALKS[mode], "MAMEWALK_M6 " .. mode)()
-- A walk played again by MAMEWALK_PASS must read its keys as tools/mamewalk.lua's walk does, or a wait's count, and with it the random
-- word, comes out otherwise: a lag pass reads the next tick's keys and is then made to have read the last one's. tools/v9k/oc1/
-- occom.py's passkeys writes the keys from the lag pass on; here is the rest, for the rounds before the walk's
if mode == "after" then
  local cpu = manager.machine.devices[":maincpu"]
  local mem = cpu.spaces["program"]
  local dd2, dd4, on = 0, 0, false
  LAG = {}
  LAG[1] = mem:install_write_tap(0xff800a, 0xff800b, "oc_pass", function(offset, data, mask)
    if cpu.state["PC"].value == 0x1806 then
      on = mem:read_u8(0xffb21d) + 1 < tonumber(os.getenv("MAMEWALK_ROUND"))
      dd2, dd4 = mem:read_u8(0xff8dd2), mem:read_u8(0xff8dd4)
    end
  end)
  LAG[2] = mem:install_read_tap(0xff8006, 0xff8007, "oc_ready", function(offset, data, mask)
    if not on or cpu.state["PC"].value ~= 0x3644 or data == 0 then return end
    local c = 0
    if dd2 & 0x10 ~= 0 then c = dd4 + 1 if c > 0x2f then c = 0 end end
    mem:write_u8(0xff8dd2, dd2)
    mem:write_u8(0xff8dd4, c)
  end)
end

return function(s, mem)
  if ext then ext.after(s) end
  if keep then mem:write_u8(ENERGY, s.energy_max) end
  if mode == "crowd" and s.cam_y < 700 then            -- nobody dies near the top floor but the robots
    for _, o in ipairs(s.objs) do if (CROWD[o.type] or o.type == 0x1f) and o.dying == 0 then mem:write_u8(o.base + 0x17, 9) end end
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
