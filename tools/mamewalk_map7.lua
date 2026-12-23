-- The pilot of map 7's reference walks (tools/mamewalk.lua's MAMEWALK_PILOT, through tools/v9k/mamev9k.lua;
-- tools/v9k/map7.mk drives it). Step ot1, 2026-12-23; made after round 8's (tools/mamewalk_map6.lua).
--
-- Map 7, the OMNI tower (the arcade's round 9), is an L: a shaft 256 px wide (x 256-511), climbed by seven lifts (his y at their
-- stops: 1760, 1648, 1520, 1392, 1264, the long lift's 1136, 1008, 880, then 752, 624, 480), then a row to the right (y 480).
-- Lasers hang on the floors 1648, 1392 and 624 (x 391, 423, 455), a spike stands at (343, 1264), a bar drops at x 391 on the top row.
-- The boss point: the camera at x 512 or more; ED-209 with a missile pod ($25) comes at x 832, its homing missiles are $26; behind it,
-- at camera x 768, the kidnapper $27 and the president $28.
--
-- MAMEWALK_M7 picks the walk, a list of legs (below, WALKS). Shooting walks aim at whoever stands on a line of his five aims on
-- his own floor (right, left, up, the two diagonals), else shoot along the floor in map 2's 8-tick cycle.
--   clear    the way most players go, shooting, up all seven lifts, $25 destroyed, the kidnapper shot as he leans out
--   quiet    the same way with no shot: a punch only at what blocks him; the long lift stops at every floor; at the boss point he stands
--            still for MAMEWALK_M7HOLD ticks (default 1500), then the walk ends
-- The others' names and what each does: WALKS below, in the same words as tools/v9k/map7.mk.
-- The frame recorder (jyext.lua's rec.txt) runs from the kidnapper's death to the end of the walk, and from a death's start to the
-- play's return. M4_EXT: tools/v9k/jy1/jyext.lua (the sprites' owners, the palette's writes, the frame recorder).
local mode = os.getenv("MAMEWALK_M7") or "clear"
local hold = tonumber(os.getenv("MAMEWALK_M7HOLD") or "1500")
local ext = os.getenv("M4_EXT") and assert(loadfile(os.getenv("M4_EXT")))()
local note = function(...) print("pilot: " .. string.format(...)) end
local stuck, last_x, moving = 0, nil, false
local leg, leg_t = 1, 0
local legs
local skip = {}                 -- objects (slot) given up until a tick
local ENERGY, CLOCK, BOMB_X = 0xffb242, 0xff8fb6, 0xff983e    -- (a projectile: $28 bytes from $FF983C, its x at +2)
local last_bomb
local BOSS, MISSILE, KID, PRES = 0x25, 0x26, 0x27, 0x28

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
  [0x1c] = {16, 8, 16}, [0x26] = {0, 6, 6}}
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
-- the seven lifts: x, his y at the foot and at the top; the long lift's floors on the way
local LIFT = {{480, 1760, 1648}, {288, 1648, 1520}, {480, 1520, 1392}, {288, 1392, 1264}, {384, 1264, 752}, {480, 752, 624}, {288, 624, 480}}
local STOPS = {1136, 1008, 880}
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
-- under a turret of his floor: to its x, the shots straight up (or a diagonal, for the two beside the walls) till it is gone
function LEG.turret(x, n) return function(s, t)
  local o = at(s, 0x1f, x)
  if not o or o.dying ~= 0 or s.tick - leg_t > (n or 200) then
    note("the turret at x %d %s at tick %d", x, (o and o.dying == 0) and "still there" or "gone", s.tick)
    return nil
  end
  if s.state ~= 0 then return "-" end
  if riding(s) then                                            -- (up or down moves the lift: back to its floor, then off it)
    if s.y % 16 ~= 0 then return "D" end
    return (x < 280 or x > s.x) and "R" or "L"
  end
  local k = aim_at(s, function(q) return q.slot == o.slot end)
  if k then return shoot(s, t, k, o) end
  return go_to(s, t, x < 280 and x + 41 or x > 490 and x - 50 or x - 4, "punch") or "-"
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

-- ED-209 with the pod: ED-209's two hit boxes ($D71A: x +3 and +7 mirrored by its facing, y -89 and -77, halves 16 x 12 and
-- 20 x 16): straight shots (44 px over his feet) pass under them, the diagonals from 35 to 75 px away and a jump's meet them
local function boss_line(s, b)
  local m = (b.face ~= 0) and -1 or 1
  for _, a in ipairs(AIMS) do
    for k = 0, 12 do
      local x, y = s.x + a[2] + a[4] * k - b.x, s.y + a[3] + a[5] * k - b.y
      if math.abs(x - 3 * m) <= 16 and math.abs(y + 89) <= 12 or math.abs(x - 7 * m) <= 20 and math.abs(y + 77) <= 16 then return a[1] end
    end
  end
end
-- the fight, he on its left (o.right: on its right): 66 px from it, the diagonal; its missiles shot when they are on a line of his
function LEG.fight(o) o = o or {} local seen = false return function(s, t)
  local b = find(s, BOSS)
  if b then seen = true end
  if not b and seen or b and b.dying ~= 0 and o.till_dying then note("$25 %s at tick %d (%d, %d)", b and "dying" or "gone", s.tick, s.x, s.y) return nil end
  if s.state ~= 0 then return "-" end
  if not o.only then
    local k, e = aim_at(s, of(MISSILE))
    if k and math.abs(e.x - s.x) < 110 then return shoot(s, t, k, e) end
  end
  if not b or b.dying ~= 0 then return "-" end
  local k = boss_line(s, b)
  if k then return shoot(s, t, k) end
  local want = o.right and b.x + 66 or b.x - 66
  want = math.max(536, math.min(750, want))
  if math.abs(s.x - want) > 5 then return s.x < want and "R" or "L" end
  if (s.aim < 4) ~= (b.x > s.x) then return b.x > s.x and "R" or "L" end
  return "-"
end end
-- the kidnapper: to x (camera 768), facing right; a shot whenever he leans out (his action 8), standing (or crouched: o.low).
-- o.wild: shots all the time from the start for that many ticks; o.wait: the lean-outs let pass first
function LEG.rescue(x, o) o = o or {} local first, seen, leans, was = nil, false, 0, 0 return function(s, t)
  local k = find(s, KID)
  if k then seen = true end
  if s.t02 ~= 0 or k and k.dying ~= 0 or seen and not k then
    if ext and not JYX.recording then JYX.rec(true) note("the kidnapper hit at tick %d, he at (%d, %d), action %02x, camera (%d, %d)", s.tick, k and k.x or 0, k and k.y or 0, k and k.act or 0, s.cam_x, s.cam_y) end
    return "-"
  end
  if s.cam_x < 768 then return "R" end                       -- (the camera gets there with him at x 904)
  if math.abs(s.x - x) > (first and 24 or 4) then return s.x < x and "R" or "L" end
  first = first or s.tick
  if s.aim >= 4 then return "R" end
  if k and k.act == 8 and was ~= 8 then leans = leans + 1 end
  was = k and k.act or 0
  if s.state ~= 0 then return "-" end
  if o.wild and s.tick - first < o.wild then return (o.low and "D" or "") .. (t % 4 < 2 and "A" or (o.low and "" or "-")) end
  if k and k.act == 8 and leans > (o.wait or 0) then return (o.low and "D" or "") .. (t % 4 < 2 and "A" or (o.low and "" or "-")) end
  return o.low and "D" or "-"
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
-- jumps with an attack at their top (at what hangs under the ceiling), n ticks
function LEG.high(n) return function(s, t)
  if s.tick - leg_t >= n then return nil end
  if s.state == 0 then return jump_up(s) and "J" or "-" end
  return (s.joy & 0x10) == 0 and s.tick % 6 < 2 and "A" or "-"
end end
-- off a lift: a jump to a side (go = "L" or "R"), then to x; where the arcade refuses the jump (no room over his head) he rides 8 px
-- down every 24 ticks and tries again (he must stand on the side he leaves by, or it holds him again as he lands)
function LEG.off(go, x) local jumped, t0 return function(s, t)
  t0 = t0 or s.tick
  if not jumped then
    if s.state == 0 and not riding(s) and s.tick > t0 then jumped = true note("off the lift on foot at tick %d (%d, %d)", s.tick, s.x, s.y) return go end
    if s.state == 0 then
      local n = (s.tick - t0) % 28
      if n >= 24 then return "D" end
      return jump_up(s) and go .. "J" or go
    end
    jumped = true note("off the lift at tick %d (%d, %d), camera (%d, %d)", s.tick, s.x, s.y, s.cam_x, s.cam_y)
  end
  if s.state ~= 0 then return go end
  return go_to(s, t, x, "punch")
end end
-- n ticks at x in a pose, whatever comes ("J": jumps on the spot); the fight's end ends it
function LEG.pose(x, n, pose, face) return function(s, t)
  if s.tick - leg_t > n or s.t02 ~= 0 then return nil end
  if s.state ~= 0 then return "-" end
  if math.abs(s.x - x) > 9 then return s.x < x and "R" or "L" end
  if face and (s.aim < 4) ~= (face == "R") then return face end
  if pose == "J" then return jump_up(s) and "J" or "-" end
  return pose
end end
-- past a robot or whoever stands in the way: walks to x whatever throws him back, limit ticks
function LEG.through(x, limit) return function(s, t)
  if math.abs(s.x - x) < 4 or s.tick - leg_t > limit then note("at x %d (for %d) at tick %d", s.x, x, s.tick) return nil end
  if s.state ~= 0 then return s.x < x and "R" or "L" end
  return (s.x < x and "R" or "L") .. ((t % 40 < 2 and jump_up(s)) and "J" or "")
end end
-- the missiles: he stands at x and shoots each one that comes on a line of his five aims (n ticks)
function LEG.missiles(x, n) return function(s, t)
  if s.tick - leg_t > n then return nil end
  if s.state ~= 0 then return "-" end
  local k, o = aim_at(s, of(MISSILE))
  if k then return shoot(s, t, k, o) end
  if math.abs(s.x - x) > 6 then return s.x < x and "R" or "L" end
  if s.aim >= 4 then return "R" end
  return "-"
end end
-- the missiles dodged: away from the nearest one's x when it comes down on him, between x a and x b (n ticks)
function LEG.dodge(a, b, n) local way_ = "R" return function(s, t)
  if s.tick - leg_t > n then return nil end
  if s.x <= a + 2 then way_ = "R" elseif s.x >= b - 2 then way_ = "L" end
  if s.state ~= 0 then return way_ end
  local near
  for _, o in ipairs(s.objs) do if o.type == MISSILE and o.dying == 0 and math.abs(o.x - s.x) < 60 and o.y > s.y - 90 then near = o end end
  if near then
    if jump_up(s) and math.abs(near.x - s.x) < 34 and near.y > s.y - 40 then return way_ .. "J" end
    return near.x > s.x and "L" or "R"
  end
  return way_
end end
-- $25 kept alive (its energy poked back each tick) while the legs inside run
function LEG.keep25() return function(s, t, mem) KEEP25 = true note("$25 kept alive from tick %d", s.tick) return nil end end
function LEG.free25(e) return function(s, t, mem) KEEP25 = false
  for _, o in ipairs(s.objs) do if o.type == BOSS and o.dying == 0 then mem:write_u8(o.base + 0x17, e or 1) end end
  note("$25 left with energy %d at tick %d", e or 1, s.tick) return nil end end
-- right till the camera stands at 768 (after $25's end)
function LEG.to_768() return function(s, t)
  if s.cam_x >= 768 then note("the camera at 768 at tick %d (%d, %d)", s.tick, s.x, s.y) return nil end
  return "R"
end end
-- shots at the kidnapper and the president whatever they do, from x, facing him, n ticks; keys: "A", "DA" or "J"
function LEG.wild(x, n, low) local placed return function(s, t)
  if s.tick - leg_t > n or s.t02 ~= 0 then return nil end
  if s.state ~= 0 then return "-" end
  if not placed and math.abs(s.x - x) > 4 then return s.x < x and "R" or "L" end
  placed = true
  local k = find(s, KID) or find(s, PRES)
  if k and (k.x > s.x) ~= (s.aim < 4) then return k.x > s.x and "R" or "L" end
  return (low and "D" or "") .. (t % 6 < 3 and "A" or (low and "" or "-"))
end end

-- the kidnapper kept alive (his energy poked back each tick)
function LEG.keep27() return function(s, t, mem) KEEP27 = true return nil end end
function LEG.free27() return function(s, t, mem) KEEP27 = false
  for _, o in ipairs(s.objs) do if o.type == KID then mem:write_u8(o.base + 0x17, 1) end end
  note("the kidnapper left with energy 1 at tick %d", s.tick) return nil end end
-- from behind the president: stands at x, facing left, and shoots as the kidnapper leans out
function LEG.behind(x) return function(s, t)
  local k = find(s, KID)
  if s.t02 ~= 0 or not k or k.dying ~= 0 then
    if ext and not JYX.recording then JYX.rec(true) note("the kidnapper hit at tick %d, he at (%d, %d), RoboCop at %d", s.tick, k and k.x or 0, k and k.y or 0, s.x) end
    return "-"
  end
  if s.state ~= 0 then return "-" end
  if (k.x > s.x) ~= (s.aim < 4) then return k.x > s.x and "R" or "L" end
  if k.act == 8 then return t % 4 < 2 and "A" or "-" end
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
  for n = a or 1, b or 7 do out[#out + 1] = LEG.lift(n, "U", how) end
  return out
end
-- the long lift with a stand of n ticks at each of its three stops
local function long(how, n)
  local out = {}
  for _, y in ipairs(STOPS) do out[#out + 1] = LEG.lift(5, "U", how, y) out[#out + 1] = LEG.stand(n) end
  out[#out + 1] = LEG.lift(5, "U", how)
  return out
end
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
-- turrets of his floor: he stands wait ticks among them (they fire), then shoots each one down
local function turrets(list, wait)
  local out = {}
  if wait then out[#out + 1] = LEG.stand(wait) end
  for _, x in ipairs(list) do out[#out + 1] = LEG.turret(x, 260) end
  return out
end
local function top(how) return join(way(how), {LEG.to_boss(how)}) end
local WALKS = {
  clear = function() return join(way("shoot"), {LEG.to_boss("shoot"), LEG.fight(), LEG.rescue(880)}) end,
  quiet = function() return join(way("punch", 1, 4), long("punch", 100), way("punch", 6, 7), {LEG.to_boss("punch"), LEG.stand(hold), LEG.finish()}) end,
  idle = function() return {} end,
  after = function() return {} end,      -- the ending's first frames; round 9 before them by n9n's keys (LAG below)
  -- the lasers of the floor 1648 stood under, crouched under, jumped under, shot, struck at in jumps, those of 1392 by weapon 3; the spike in every
  -- pose, shot, punched, by weapon 3; the bar by weapon 3
  fixed = function() return join({LEG.lift(1, "U", "punch"), LEG.to(455, "punch"), LEG.stand(130), LEG.to(423), LEG.stand(130, "D"), LEG.to(391), LEG.hops(140), LEG.high(120),
    LEG.to(387), LEG.aims({"U", "U", "U"}, 20), LEG.to(419), LEG.aims({"U", "U", "U"}, 20), LEG.to(451), LEG.stand(100), LEG.lift(2, "U", "punch"), LEG.lift(3, "U", "punch"), LEG.to(451, "punch"), LEG.stand(120),
    LEG.arm(3, 0x15), LEG.aims({"U", "U"}, 40), LEG.to(419), LEG.stand(100), LEG.aims({"U", "U"}, 40), LEG.to(391), LEG.stand(100, "D"), LEG.lift(4, "U", "punch"), LEG.arm(0, 0x80), LEG.to(343, "punch"), LEG.stand(130), LEG.stand(130, "D"), LEG.hops(140),
    LEG.to(406, "punch"), LEG.stand(60), LEG.aims({"L", "L", "D", "D"}, 16), LEG.fist(364, "L", 120), LEG.fist(364, "L", 120, true), LEG.arm(3, 0x15), LEG.to(406), LEG.aims({"L", "D", "L"}, 40),
    LEG.lift(5, "U", "punch"), LEG.lift(6, "U", "punch"), LEG.to(455, "punch"), LEG.stand(100), LEG.to(407), LEG.stand(140), LEG.lift(7, "U", "punch"), LEG.to(340, "punch"), LEG.stand(20), LEG.arm(3, 0x15), LEG.aims({"R", "R"}, 40),
    LEG.stand(30), LEG.finish()}) end,
  -- every turret left to fire while he stands among them, then shot
  turrets = function() return join({LEG.to(440, "punch"), LEG.stand(150)}, turrets({503}), {LEG.lift(1, "U", "punch")}, turrets({503, 311, 263}, 100), {LEG.lift(2, "U", "punch")}, turrets({263, 455}, 100),
    {LEG.lift(3, "U", "punch")}, turrets({503, 311, 263}, 100), {LEG.lift(4, "U", "punch")}, turrets({263, 503}, 100), {LEG.lift(5, "U", "punch", 1136), LEG.stand(100)}, turrets({295, 263, 471, 503}),
    {LEG.lift(5, "U", "punch", 1008), LEG.stand(100)}, turrets({327, 263, 439, 503}), {LEG.lift(5, "U", "punch", 880), LEG.stand(100)}, turrets({327, 263, 439, 503}), {LEG.lift(5, "U", "punch"), LEG.stand(100)}, turrets({295, 263, 439, 503}),
    {LEG.lift(6, "U", "punch"), LEG.stand(80)}, turrets({503, 311, 263}), {LEG.lift(7, "U", "punch"), LEG.stand(150)}, turrets({263, 311, 327, 359, 375}), {LEG.stand(30), LEG.finish()}) end,
  -- the throwers left to throw, struck; the dome robots met standing, touched, punched, shot crouched, many alive on 752 and 624; their bombs beside him
  robots = function() return join({LEG.to(330), LEG.stand(260), LEG.meet(0x1d, "punch", 26, 200), LEG.lift(1, "U", "punch"), LEG.lift(2, "U", "punch"), LEG.stand(260), LEG.lift(3, "U", "punch"), LEG.to(430, "punch"), LEG.stand(200),
    LEG.lift(4, "U", "punch"), LEG.to(400, "punch"), LEG.stand(260), LEG.meet(0x1c, "touch", 0, 90), LEG.meet(0x1c, "punch", 26, 200), LEG.stand(100), LEG.lift(5, "U", "punch", 1136), LEG.stand(200), LEG.to(330, "punch"), LEG.stand(100),
    LEG.meet(0x1c, "low", 70, 300), LEG.lift(5, "U", "punch", 1008), LEG.stand(300, "D"), LEG.lift(5, "U", "punch", 880), LEG.stand(200), LEG.meet(0x1c, "shoot", 60, 200), LEG.lift(5, "U", "punch"), LEG.stand(300), LEG.to(300, "punch"), LEG.stand(200),
    LEG.lift(6, "U", "punch"), LEG.to(430, "punch"), LEG.stand(300), LEG.to(340, "punch"), LEG.stand(300), LEG.meet(0x1c, "low", 70, 300), LEG.lift(7, "U", "punch"), LEG.stand(30), LEG.finish()}) end,
  -- the lifts: 1 to 4 and 6, 7 halfway up, down, up; left by a jump on their way; the long one stopped at every stop, left on both sides while it moves, called down
  -- and ridden again, down a floor below its last stop; the camera at every edge of the L: the shaft's top, the corner, x 505 and back, down two lifts, up again
  lifts = function() return {LEG.to(272, "punch"), LEG.stand(20), LEG.to(496, "punch"), LEG.stand(20), LEG.lift(1, "U", "punch", 1700), LEG.stand(20), LEG.lift(1, "D"), LEG.lift(1, "U", nil, 1730), LEG.off("L", 430), LEG.stand(60),
    LEG.lift(1, "U", "punch"), LEG.lift(1, "D"), LEG.lift(1, "U"), LEG.to(272, "punch"), LEG.stand(20), LEG.lift(2, "U", "punch", 1580), LEG.stand(100), LEG.lift(2, "D"), LEG.lift(2, "U"), LEG.lift(3, "U", "punch", 1490), LEG.stand(60), LEG.off("L", 400),
    LEG.stand(40), LEG.lift(3, "U", "punch"), LEG.lift(4, "U", "punch", 1330), LEG.lift(4, "D"), LEG.lift(4, "U"), LEG.lift(5, "U", "punch", 1200), LEG.stand(30), LEG.lift(5, "D"), LEG.lift(5, "U", nil, 1136), LEG.stand(60), LEG.to(300, "punch"), LEG.stand(40),
    LEG.lift(5, "U", "punch", 1080), LEG.stand(40), LEG.lift(5, "D", nil, nil, 200), LEG.to(394), LEG.lift(5, "U", nil, 1104), LEG.off("R", 470), LEG.stand(60), LEG.lift(5, "U", "punch", 1008), LEG.to(470, "punch"), LEG.stand(30), LEG.lift(5, "U", "punch", 1008), LEG.to(374), LEG.lift(5, "U", "punch", 972), LEG.off("L", 300), LEG.stand(100),
    LEG.lift(5, "U", "punch", 880), LEG.stand(30), LEG.lift(5, "D", nil, nil, 200), LEG.lift(5, "U", nil, 790), LEG.stand(30), LEG.lift(5, "D", nil, nil, 200), LEG.lift(5, "U"), LEG.stand(20), LEG.lift(5, "D", nil, nil, 200), LEG.lift(5, "U"), LEG.lift(6, "U", "punch", 690),
    LEG.lift(6, "D"), LEG.lift(6, "U"), LEG.lift(7, "U", "punch", 540), LEG.lift(7, "D"), LEG.lift(7, "U"), LEG.to(272, "punch"), LEG.stand(20), LEG.to(638, "punch"), LEG.note("the farthest right before the boss point"), LEG.stand(30), LEG.to(400), LEG.to(640), LEG.stand(10),
    LEG.lift(7, "D", "punch"), LEG.lift(6, "D", "punch"), LEG.stand(30), LEG.to(384), LEG.stand(20), LEG.lift(6, "U", "punch"), LEG.lift(7, "U", "punch"), LEG.to(640, "punch"), LEG.stand(20), LEG.finish()} end,
  -- the fight from every place, $25 kept alive: still far away (its missiles), crouched, shot down, dodged; between; at the right edge; under it; jumping; then
  -- killed from its right; to the left edge after it
  places = function() return join(top("punch"), {LEG.keep25(), LEG.pose(534, 700, "-", "R"), LEG.pose(534, 320, "D", "R"), LEG.missiles(560, 900), LEG.dodge(534, 640, 900), LEG.pose(640, 320, "-", "R"), LEG.pose(700, 300, "D", "R"),
    LEG.pose(700, 200, "J"), LEG.through(752, 500), LEG.pose(752, 500, "-", "L"), LEG.pose(752, 200, "D", "L"), LEG.through(536, 900), LEG.pose(536, 200, "J", "R"), LEG.free25(3), LEG.fight({right = true}), LEG.stand(40, "L"), LEG.finish()}) end,
  -- the kidnapper from every side: shots at both of them while the president covers him, standing, crouched, by weapons 1, 2 and 3 but for his lean-outs (none kills
  -- before the end: his energy is kept), his shots taken standing and crouched, far, near, behind them; then hit from the left edge
  kidnap = function() return join(top("punch"), {LEG.weaken(BOSS, 2), LEG.stand(20), LEG.weaken(BOSS, 2), LEG.fight(), LEG.to_768(), LEG.keep27(), LEG.wild(880, 300), LEG.wild(880, 200, true), LEG.arm(1, 0x99), LEG.wild(880, 200), LEG.arm(2, 0x99), LEG.wild(880, 200),
    LEG.arm(3, 0x99), LEG.wild(880, 200), LEG.arm(0, 0x80), LEG.pose(790, 260, "-", "R"), LEG.pose(790, 200, "D", "R"), LEG.pose(950, 200, "-", "R"), LEG.fist(950, "R", 200), LEG.through(1012, 400), LEG.pose(1012, 200, "-", "L"), LEG.through(800, 400), LEG.free27(), LEG.rescue(792)}) end,
  -- hit as RoboCop stands close by, crouched; from behind the president
  kid_near = function() return join(top("punch"), {LEG.weaken(BOSS, 2), LEG.stand(20), LEG.weaken(BOSS, 2), LEG.fight(), LEG.rescue(944, {low = true})}) end,
  kid_behind = function() return join(top("punch"), {LEG.weaken(BOSS, 2), LEG.stand(20), LEG.weaken(BOSS, 2), LEG.fight(), LEG.to_768(), LEG.through(1012, 600), LEG.behind(1012)}) end,
  -- the deaths
  die_lift = function() return {LEG.lift(1, "U", "punch"), LEG.lift(2, "U", "punch", 1580), LEG.die(), LEG.finish()} end,
  die_long = function() return join(way("punch", 1, 4), {LEG.lift(5, "U", "punch", 1070), LEG.die(), LEG.finish()}) end,
  die_laser = function() return {LEG.lift(1, "U", "punch"), LEG.to(391, "punch"), LEG.die(10), LEG.finish()} end,
  die_spike = function() return join(way("punch", 1, 4), {LEG.to(343, "punch"), LEG.die(10), LEG.finish()}) end,
  die_missile = function() return join(top("punch"), {LEG.pose(540, 40, "-", "R"), LEG.die(10), LEG.finish()}) end,
  die_boss = function() return join(top("punch"), {LEG.pose(690, 60, "-", "R"), LEG.near(BOSS, 60, 20, 900, nil, 690), LEG.die(10, "R"), LEG.finish()}) end,
  die_shot = function() return join(top("punch"), {LEG.weaken(BOSS, 2), LEG.stand(20), LEG.weaken(BOSS, 2), LEG.fight(), LEG.to_768(), LEG.to(850), LEG.die(1), LEG.finish()}) end,
  die_time = function() return join(way("punch", 1, 2), {LEG.to(400, "punch"), LEG.die("time"), LEG.finish()}) end,
  die_time_boss = function() return join(top("punch"), {LEG.pose(600, 100, "-", "R"), LEG.die("time"), LEG.finish()}) end,
  die_time_kid = function() return join(top("punch"), {LEG.weaken(BOSS, 2), LEG.stand(20), LEG.weaken(BOSS, 2), LEG.fight(), LEG.to_768(), LEG.stand(60), LEG.die("time"), LEG.finish()}) end,
}
legs = assert(WALKS[mode], "MAMEWALK_M7 " .. mode)()
-- A walk played again by MAMEWALK_PASS must read its keys as tools/mamewalk.lua's walk does, or a wait's count, and with it the random
-- word, comes out otherwise: a lag pass reads the next tick's keys and is then made to have read the last one's. tools/v9k/ot1/
-- otcom.py's passkeys writes the keys from the lag pass on; here is the rest, for the rounds before the walk's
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
  if KEEP25 or KEEP27 then
    for _, o in ipairs(s.objs) do
      if KEEP25 and o.type == BOSS and o.dying == 0 then mem:write_u8(o.base + 0x17, 60) end
      if KEEP27 and o.type == KID and o.dying == 0 then mem:write_u8(o.base + 0x17, 9) end
    end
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
