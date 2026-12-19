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
--   clear    the way most players go, shooting, to the crane's end
--   quiet    the same way with no shot: a punch only at what blocks him, the struggle in the clamps; at the boss point he
--            stands still for MAMEWALK_M3HOLD ticks (default 1500), then the walk ends
--   flights  quiet: the street to its end (pickup 1 behind the wall's edge), then every flight climbed, walked down again and
--            climbed, whoever is alive on both floors
--   slabs    quiet: each group of slabs met standing, his punch whenever one is within his fist
--   slabs3   each group of slabs shot with weapon 3 (poked: weapon 3 with 15 shots before each group)
--   clamps   the first pair met crouching, two windows lost, then the struggle; the second pair met jumping, then a window won,
--            one lost, and the struggle
--   clamps3  the first pair: the right one punched while it pushes him, the other left standing and met; the second pair
--            destroyed with weapon 3 (poked) while it closes
--   rifle    the sniper's shots left to fly, the sniper shot, his rifle taken, a shot of weapon 3 in each of the five aims
--   solids   every crate and drum broken; the pickups taken (weapon 2 in the crate of the second floor, weapon 1 by the third
--            floor's wall, each fired in the five aims), the energy pickup of the fifth left to blink and go
--   cab_left, cab_right   the operator shot first (cab_right) or left to the end (cab_left), the cab destroyed at that end
--            of its way
--   cab_under   he stands under the cab (its touch), then shoots
--   crowd    quiet to the boss point, the hostage's pair and whoever follows alive; 500 ticks there, the cab's energy poked to
--            1 and the cab destroyed: the map's end with the others still alive
--   crowd2   as crowd, the energy of whoever walks on the roof poked each tick, so that nobody dies of touching him: the
--            crane's fight and its end with the others alive
--   crowd3   as crowd2 till the crane comes; then six shots to the left (the taker is out of their reach by then), 420 ticks crouched
--            under the ball, the cab destroyed
--   freed    as crowd3, the taker shot at once, in the fight's first ticks: the hostage freed under the crane
--   weapon1, weapon2, weapon3   quiet to the boss point; from the crane's first ticks on that weapon (poked) against the cab, to its end
--   bar3     quiet to the bar on the top floor, then a shot of weapons 1, 2 and 3 (poked) at it
--   idle     no key
--   die_street, die_flight, die_top, die_clamps, die_slab, die_crane, die_time
--            the pilot keeps his energy to the place, then leaves him 1 point (die_time: the clock 0:01) till he dies; a
--            continue by MAMEWALK_CONT; END 150 ticks after the play is back
-- The frame recorder (jyext.lua's rec.txt) runs from the crane's death to the end of the walk, and from a death's start to the
-- play's return. M4_EXT: tools/v9k/jy1/jyext.lua (the sprites' owners, the palette's writes, the frame recorder).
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

-- the weapon poked ($FFB247, its rounds $FFB248 in BCD)
function LEG.arm(w, rounds) return function(s, t, mem)
  mem:write_u8(0xffb247, w) mem:write_u8(0xffb248, rounds)
  note("weapon %d poked, %02x rounds, at tick %d", w, rounds, s.tick)
  return nil
end end
function LEG.note(text) return function(s) note("%s at tick %d (%d, %d)", text, s.tick, s.x, s.y) return nil end end
-- the nearest thing of type typ that can be met
local function nearest(s, typ, max)
  local o
  for _, q in ipairs(s.objs) do
    if q.type == typ and q.dying == 0 and q.drawn ~= 0 and math.abs(q.x - s.x) < (max or 400)
      and (not o or math.abs(q.x - s.x) < math.abs(o.x - s.x)) then o = q end
  end
  return o
end
-- slabs: he stands at x for n ticks, faces the nearest and punches whenever it is within his fist ($FFB3C6 bit 2)
function LEG.slabs(x, n) local close_t return function(s, t)
  if s.tick - leg_t > n then return nil end
  if s.state == 3 then return (t % 2 == 0) and "A" or "-" end
  if s.state ~= 0 then return "-" end
  if close_t and t - close_t < 3 then return "A" end
  local o = nearest(s, 0x12, 120)
  if not o or math.abs(o.y - s.y) > 60 then
    if math.abs(s.x - x) > 2 then return s.x < x and "R" or "L" end
    return "-"
  end
  local right = o.x > s.x
  if (s.aim < 4) ~= right then return right and "R" or "L" end
  if (s.hits & 4) ~= 0 and (not close_t or t - close_t >= 10) then
    close_t = t
    note("a punch at tick %d, the slab (%d, %d), he (%d, %d)", s.tick, o.x, o.y, s.x, s.y)
    return "A"
  end
  return "-"
end end
-- weapon 3 at every thing of type typ on a line of his aims; he stands at x; n ticks or none left for 60
function LEG.blast(typ, x, n, h) local last = nil return function(s, t)
  last = last or s.tick + 120
  if s.tick - leg_t > n then return nil end
  if s.state == 3 then return (t % 2 == 0) and "A" or "-" end
  if s.state ~= 0 then return "-" end
  local best, bk
  for _, o in ipairs(s.objs) do
    if o.type == typ and o.dying == 0 and o.drawn ~= 0 and (o.hit & 0x0b) ~= 0 then
      last = s.tick
      local k, keys = line_to(s, o.x, o.y - (h or 8), 20, 24, 24)
      if k and (not best or k < best) then best, bk = k, keys end
    end
  end
  if bk then return shoot(s, t, bk) end
  if s.tick - last > 60 then return nil end
  if math.abs(s.x - x) > 2 then return s.x < x and "R" or "L" end
  return "-"
end end
-- the clamps: he waits at x in pose ("-", "D" crouched, "J" jumping) till the state is 3, then plays plan, a list of {ticks,
-- press (true: the struggle)}, again and again from the last; done when he is free
function LEG.clamp(x, pose, plan, limit) local held, there return function(s, t)
  if s.state == 3 then
    if not held then held = s.tick note("held at tick %d (%d, %d)", s.tick, s.x, s.y) end
    local n, k = s.tick - held, 1
    while plan[k + 1] and n >= plan[k][1] do n, k = n - plan[k][1], k + 1 end
    return plan[k][2] and ((t % 2 == 0) and "A" or "-") or "-"
  end
  if held and s.state ~= 6 then note("free at tick %d, held since %d", s.tick, held) return nil end
  if s.tick - leg_t > (limit or 400) then return nil end
  if s.state ~= 0 and pose ~= "J" then return "-" end
  if not there and math.abs(s.x - x) > 2 then return s.x < x and "R" or "L" end
  there = true
  if pose == "J" then return jump_up(s) and s.state == 0 and "J" or "-" end
  return pose
end end
-- solids of one type broken: to the side of it, punches or shots until it is gone
function LEG.crush(x, from, n) return function(s, t, mem)
  if s.tick - leg_t > (n or 200) then return nil end
  local there
  for k = 0, 9 do
    local b = 0xffb3d6 + 22 * k
    if mem:read_u8(b) ~= 0 and mem:read_u16(b + 2) == x and mem:read_u8(b + 1) >= 6 and mem:read_u8(b + 1) < 0xe then there = true end
  end
  if not there then return nil end
  if s.state == 3 then return (t % 2 == 0) and "A" or "-" end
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
  if seen_balls >= n and balls == 0 or s.tick - leg_t > limit or not o then
    note("the sniper's shots seen: %d at tick %d", seen_balls, s.tick)
    return nil
  end
  if s.state ~= 0 then return "-" end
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
-- the solid of type 5 (the rifle): walked over
function LEG.take(limit) return function(s, t, mem)
  if s.weapon == 3 then note("weapon 3 at tick %d, %02x shots", s.tick, s.ammo) return nil end
  if s.tick - leg_t > limit then return nil end
  local x = solid(mem, 5)
  if x then return go_to(s, t, x) or "-" end
  return "-"
end end
-- on, shooting, till weapon 3 is his (the sniper's rifle falls where he is hit and is walked over)
function LEG.rifle(x) return function(s, t, mem)
  if s.weapon == 3 then note("weapon 3 at tick %d, %02x shots, at (%d, %d)", s.tick, s.ammo, s.x, s.y) return nil end
  local rx = solid(mem, 5)
  if rx then return go_to(s, t, rx) or "-" end
  return go_to(s, t, x, "shoot")
end end
-- right to x in jumps (over whoever stands there)
function LEG.hop(x) return function(s, t)
  if s.x >= x then return nil end
  if s.state == 0 and jump_up(s) then return "RJ" end
  return "R"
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
-- the crane, with a plan: op = the operator first (his box reaches 8 px under the cab's window: only a level shot from a jump's
-- top meets him and not the window); then the cab, its last shots only while it is within from..to, fired from x = wait
function LEG.cab(op, from, to, wait) local op_t return function(s, t)
  if s.t02 ~= 0 then
    if ext and not JYX.recording then JYX.rec(true) end
    return "-"
  end
  local cab = find(s, 0x16)
  local man = find(s, 0x01, 5)
  if s.state == 3 then return (t % 2 == 0) and "A" or "-" end
  if op and man and man.dying == 0 and cab and cab.dying == 0 then
    if s.state == 1 then
      return s.y - 44 >= 401 and s.y - 44 <= 409 and (s.joy & 0x10) == 0 and "A" or "-"
    end
    if s.state ~= 0 then return "-" end
    local d = man.x - s.x
    if d < 36 then return "L" end
    if d > 130 then return "R" end
    if s.aim >= 4 then return "R" end
    return jump_up(s) and "J" or "-"
  end
  if s.state ~= 0 then return "-" end
  if op and not op_t and cab and man == nil then op_t = s.tick note("the operator gone at tick %d, the cab's energy %d", s.tick, cab and cab.energy or 0) end
  if not cab or cab.dying ~= 0 then return "-" end
  local last = cab.energy <= (wait and 2 or 8)                   -- without a place: behind the cab, out of its touch
  if not last or (cab.x >= from and cab.x <= to) then
    local d, keys = line_to(s, cab.x - 18, cab.y - 56, 12, 22, 10)
    if d then return shoot(s, t, keys) end
  end
  local want = last and wait or math.max(s.cam_x + 62, cab.x - (last and 84 or 80))
  if math.abs(s.x - want) > 6 then return s.x < want and "R" or "L" end
  if s.aim >= 4 then return "R" end
  return "-"
end end
-- under the cab for n ticks (its touch)
function LEG.under(n) return function(s, t)
  if s.tick - leg_t > n or s.t02 ~= 0 then return nil end
  local cab = find(s, 0x16)
  if s.state ~= 0 then return "-" end
  if not cab then return "-" end
  if math.abs(s.x - cab.x) > 6 then return s.x < cab.x and "R" or "L" end
  return "-"
end end
function LEG.free(typ, x, n) return function(s, t)               -- shots to the left whenever the object comes right of x, at most n ticks
  local o = find(s, typ)
  if not o or o.dying ~= 0 or s.tick - leg_t >= n then note("type %02x %s at tick %d", typ, o and o.dying == 0 and "still alive" or "gone", s.tick) return nil end
  if s.state ~= 0 then return "-" end
  if s.aim < 4 then return "L" end
  return o.x >= x and t % 8 == 0 and "A" or "-"
end end
function LEG.weaken(typ) return function(s, t, mem)              -- the energy (+$17) of every object of a type to 1
  for _, o in ipairs(s.objs) do if o.type == typ then mem:write_u8(o.base + 0x17, 1) end end
  note("type %02x's energy poked to 1 at tick %d", typ, s.tick)
  return nil
end end
-- done when he has been held for n ticks
function LEG.caught(x, n, limit) local held return function(s, t)
  if s.state == 3 then
    held = held or s.tick
    if s.tick - held >= n then return nil end
    return "-"
  end
  if s.tick - leg_t > limit then return nil end
  if s.state ~= 0 then return "-" end
  if math.abs(s.x - x) > 2 then return s.x < x and "R" or "L" end
  return "-"
end end
-- done when a thing of type typ is within dx, dy of him (he faces it), or after limit ticks
function LEG.near(typ, dx, dy, limit) return function(s, t)
  for _, o in ipairs(s.objs) do
    if o.type == typ and o.dying == 0 and o.drawn ~= 0 and math.abs(o.x - s.x) <= dx and math.abs(o.y - s.y) <= dy then
      note("type %02x at (%d, %d), he (%d, %d), at tick %d", typ, o.x, o.y, s.x, s.y, s.tick)
      return nil
    end
  end
  if s.tick - leg_t > limit then return nil end
  if s.state == 3 then return (t % 2 == 0) and "A" or "-" end
  return "-"
end end
-- a death: the energy left at 1 (what = "time": the clock at 0:01) once the place is reached, then he stands (or plays keys)
local keep = mode:find("^die") ~= nil
local ENERGY, CLOCK = 0xffb242, 0xff8fb6
function LEG.die(what, keys) local died, back return function(s, t, mem)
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
    if s.state == 3 then return (t % 2 == 0) and "A" or "-" end
    if s.tick - back >= 150 then return nil end
  end
  if not died and s.state ~= 6 and type(keys) == "function" then return keys(s, t) or "-" end
  return not died and keys or "-"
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
local function part(l, a, b) local out = {} for k = a, b do out[#out + 1] = l[k] end return out end
local function again(n, how) return {LEG.flight(n, true, how), LEG.stand(10), LEG.flight(n, false, how), LEG.stand(10), LEG.flight(n, true, how)} end

local ALL = {"U", "R", "UR", "L", "UL", "D", "DL"}
local WALKS = {
  clear = function() return join(way("shoot"), {LEG.to_boss("shoot"), LEG.fight()}) end,
  quiet = function() return join(way("punch"), {LEG.to_boss("punch"), LEG.stand(hold), LEG.finish()}) end,
  idle = function() return {} end,
  flights = function() return join({LEG.to(754, "punch"), LEG.stand(40)}, again(1, "punch"), again(2, "punch"), again(3, "punch"),
    {LEG.flight(4, false, "punch"), LEG.to(660, "punch"), LEG.stand(4), LEG.stand(30, "RJ")}, again(5, "punch"), again(6, "punch"),
    {LEG.to_boss("punch"), LEG.stand(60), LEG.finish()}) end,
  slabs = function() return join({LEG.to(620, "punch"), LEG.slabs(620, 330)}, part(way("punch"), 1, 2), {LEG.slabs(380, 260)},
    part(way("punch"), 3, 4), {LEG.to(900, "punch"), LEG.slabs(900, 260), LEG.flight(5, true, "punch"), LEG.to(1170, "punch"),
    LEG.slabs(1170, 260), LEG.finish()}) end,
  slabs3 = function() return join({LEG.to(560, "shoot"), LEG.arm(3, 0x15), LEG.to(606), LEG.blast(0x12, 606, 300)},
    part(way("shoot"), 1, 2), {LEG.arm(3, 0x15), LEG.blast(0x12, 350, 300)}, part(way("shoot"), 3, 4),
    {LEG.to(880, "shoot"), LEG.arm(3, 0x15), LEG.blast(0x12, 880, 300), LEG.flight(5, true, "shoot"), LEG.to(1160, "shoot"),
    LEG.arm(3, 0x15), LEG.blast(0x12, 1160, 300), LEG.finish()}) end,
  clamps = function() return join(part(way("punch"), 1, 3), {LEG.to(541, "punch"), LEG.clamp(531, "D", {{70, false}, {9999, true}}),
    LEG.flight(4, false, "punch"), LEG.flight(5, true, "punch"), LEG.to(1021, "punch"),
    LEG.clamp(1011, "J", {{33, true}, {33, false}, {9999, true}}), LEG.to(1100, "punch"), LEG.finish()}) end,
  clamps3 = function() return join(part(way("punch"), 1, 3), {LEG.to(541, "punch"), LEG.to(600, "punch"), LEG.to(560, "punch"), LEG.stand(60), LEG.flight(4, false, "punch"),
    LEG.flight(5, true, "punch"), LEG.to(960, "punch"), LEG.arm(3, 0x15), LEG.to(1021, "punch"), LEG.blast(0x13, 1011, 300, 40),
    LEG.to(1100, "punch"), LEG.finish()}) end,
  rifle = function() return join(part(way("shoot"), 1, 4), {LEG.duck(3, 700), LEG.rifle(900), LEG.aims(ALL, 28), LEG.finish()}) end,
  solids = function() return join({LEG.flight(1, true, "punch"), LEG.to(300, "punch"), LEG.crush(272, 300), LEG.to(276), LEG.aims(ALL, 20)},
    {LEG.flight(2, true, "punch"), LEG.to(486, "punch"), LEG.stand(10), LEG.aims(ALL, 20)}, part(way("punch"), 3, 4),
    {LEG.to(802, "punch"), LEG.crush(832, 802), LEG.to(790), LEG.stand(540), LEG.flight(5, true, "punch"), LEG.flight(6, true, "punch"),
    LEG.to(1230, "punch"), LEG.stand(50), LEG.to(1540, "punch"), LEG.crush(1568, 1540), LEG.to_boss("punch"), LEG.stand(20), LEG.finish()}) end,
  cab_left = function() return join(way("shoot"), {LEG.to_boss("shoot"), LEG.cab(false, 1600, 1645, 1616)}) end,
  cab_right = function() return join(way("shoot"), {LEG.to_boss("shoot"), LEG.cab(true, 1738, 1800)}) end,
  cab_under = function() return join(way("shoot"), {LEG.to_boss("shoot"), LEG.stand(70), LEG.under(400), LEG.cab(false, 0, 9999, 1650)}) end,
  crowd = function() return join(way("punch"), {LEG.to(1390, "punch"), LEG.hop(1610), LEG.to_boss(), LEG.stand(500), LEG.weaken(0x16),
    LEG.cab(false, 0, 9999, 1650)}) end,
  crowd2 = function() return join(way("punch"), {LEG.to(1390, "punch"), LEG.hop(1610), LEG.to_boss(), LEG.stand(240), LEG.weaken(0x16),
    LEG.cab(false, 0, 9999, 1650)}) end,
  crowd3 = function() return join(way("punch"), {LEG.to(1390, "punch"), LEG.hop(1610), LEG.to_boss(), LEG.stand(80), LEG.to(1606), LEG.weaken(0x03),
    LEG.aims({"L", "L", "L", "L", "L", "L"}, 24), LEG.stand(420, "D"), LEG.weaken(0x16), LEG.cab(false, 0, 9999, 1650)}) end,
  freed = function() return join(way("punch"), {LEG.to(1390, "punch"), LEG.hop(1610), LEG.to_boss(), LEG.stand(64), LEG.weaken(0x03),
    LEG.free(0x03, 1522, 60), LEG.to(1606), LEG.stand(420, "D"), LEG.weaken(0x16), LEG.cab(false, 0, 9999, 1650)}) end,
  weapon1 = function() return join(way("punch"), {LEG.to_boss("punch"), LEG.stand(70), LEG.arm(1, 0x80), LEG.fight()}) end,
  weapon2 = function() return join(way("punch"), {LEG.to_boss("punch"), LEG.stand(70), LEG.arm(2, 0x40), LEG.fight()}) end,
  weapon3 = function() return join(way("punch"), {LEG.to_boss("punch"), LEG.stand(70), LEG.arm(3, 0x15), LEG.fight()}) end,
  bar3 = function() return join(way("punch"), {LEG.to(1200), LEG.stand(40), LEG.arm(1, 0x20), LEG.aims({"R"}, 24), LEG.arm(2, 0x20), LEG.aims({"R"}, 24),
    LEG.arm(3, 0x15), LEG.aims({"R", "R"}, 40), LEG.to(1290), LEG.stand(20), LEG.finish()}) end,
  die_street = function() return {LEG.to(540, "punch"), LEG.die(), LEG.finish()} end,
  die_flight = function() return join(part(way("punch"), 1, 1), {LEG.flight(2, true, "punch", 820), LEG.die(), LEG.finish()}) end,
  die_top = function() return join(way("punch"), {LEG.to(1150, "punch"), LEG.die(), LEG.finish()}) end,
  die_clamps = function() return join(part(way("punch"), 1, 3), {LEG.to(541, "punch"), LEG.caught(531, 12, 400), LEG.die(), LEG.finish()}) end,
  die_slab = function() return {LEG.to(620, "punch"), LEG.near(0x12, 34, 60, 400), LEG.die(), LEG.finish()} end,
  die_crane = function() return join(way("shoot"), {LEG.to_boss("shoot"), LEG.stand(100), LEG.near(0x14, 30, 70, 900), LEG.die(), LEG.finish()}) end,
  die_time = function() return join(part(way("shoot"), 1, 2), {LEG.die("time"), LEG.finish()}) end,
}
legs = assert(WALKS[mode], "MAMEWALK_M3 " .. mode)()

return function(s, mem)
  if ext then ext.after(s) end
  if keep then mem:write_u8(ENERGY, s.energy_max) end
  if (mode == "crowd2" or (mode == "crowd3" or mode == "freed") and not find(s, 0x16)) and s.cam_x >= 1200 then  -- nobody on the roof dies but the crane and its operator
    for _, o in ipairs(s.objs) do
      if TARGET[o.type] and not (o.type == 1 and o.variant == 5) and o.dying == 0 then mem:write_u8(o.base + 0x17, 9) end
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
