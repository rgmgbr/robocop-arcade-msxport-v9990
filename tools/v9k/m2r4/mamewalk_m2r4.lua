-- tools/v9k/m2r4/mamewalk_m2r4.lua (m2r4, 2026-12-13): a copy of tools/mamewalk.lua (MAME 0.289, robocop) with one
-- setting more, MAMEWALK_CHANGESFROM F: MAMEWALK_CHANGES's frames (frames.txt's lines and snap/fNNNNNN.png of every
-- frame whose picture differs from the last one saved) only from machine frame F on. For map 2's end by frame: r4n's
-- walk line (the Makefile's WALK2 r4n: round 2, the pilot tools/mamewalk_map2.lua, MAMEWALK_M2=clear, normal) with
-- the frames from just before STAGE CLEAR (r4n: tick 2193 at frame 4889) to round 3's set-up (frame 5390): the
-- tick stops during the texts, so the tick snapshots (r4n's t02200-t02350) never show them.
-- The arcade's reference walk of a round: a trace line every logic tick, for the port's fidelity
-- audit (run through `make walk`; the output goes to the run's own folder, the current directory;
-- tools/walkline.py derives the timelines and the pace from it).
--
-- The round. A game is started (a coin at frame 60, the start at 120) at the round MAMEWALK_FROM
-- (default: the walk's round), set the way the game itself sets it: player_init's ($29CC) writes of
-- the map ($FFB218 = 1), the round ($FFB21D = 0) and the story flag ($FFB21E = 0) are replaced, as
-- they happen, by round_table[$3EE2 + round - 1], round - 1 and 1: what main_loop's
-- `addq.b #1,$FFB21D` and next_round ($3ECA) leave after a round. (The stage byte tap of
-- tools/mamestagepal.lua leaves the round at 0: stage_setup then plays the first round's story, and
-- main_loop goes to round 2 after the map.) The rounds before MAMEWALK_ROUND are played by
-- MAMEWALK_PASS with his energy and the clock kept: the round is then reached by play.
--
-- Ticks. A pass of main_loop's play loop ($3616) begins when wait_vbl2 ($17E8) counts it in $FF800A
-- (a write tap there with the PC at $1806; wait_vbl1's count has it at $17D8: the frame waits of the
-- texts and the shutter). A pass runs the frame's tasks only when the VBL has taken the last sprite
-- list (`tst.w $FF8006` at $363E: a read tap with the PC at $3644): after a tick that took more than
-- two frames the next pass runs none (a "lag pass"). A logic tick is a pass whose tasks ran. Line N
-- of the trace is the state after N logic ticks of the round, read at the next pass's start, where
-- the tick's tasks and sprites_build are done (line 0: after stage_setup, before the first tick);
-- its `lg` counts the lag passes before that tick.
--
-- Inputs. read_inputs ($18A2) reads the joystick byte $30C001 once a pass: a read tap gives it the
-- keys of the logic tick the pass is to run, so every tick reads the keys meant for it (the trace's
-- `j` is $FF8DD0/$FF8DD1 as the tick used them: stage_tune clears them during the round's first
-- ticks, task_09 at its end). A lag pass is made to have read the last tick's keys again ($FF8DD2
-- and the hold count $FF8DD4 put back): its tick's new presses are not lost with it.
--
-- Environment (all optional but MAMEWALK_ROUND):
--   MAMEWALK_ROUND   the walk's round, 1-9 (2 = map 2)
--   MAMEWALK_FROM    the round the game starts at (default: MAMEWALK_ROUND)
--   MAMEWALK_KEYS    the walk's keys, "T KEYS T KEYS ...": from T hold KEYS. T a logic tick ("120")
--                    or seconds after line 0 ("20.16s"); KEYS letters of L R U D A (attack) J (jump),
--                    "-" none, a cycle "[R*4 RA*2 DA*2]" (each for n ticks, again and again), or END
--                    (the walk ends there); "@file" reads the list from a file (# comments)
--   MAMEWALK_PILOT   a Lua file returning function(s, mem): the keys of tick s.tick + 1 from the
--                    state s after tick s.tick (read_state's fields), nil for MAMEWALK_KEYS's, or
--                    "END" to end the walk
--   MAMEWALK_PASS    the keys of the rounds played before the walk's (default "0 [R*4 RA*2 DA*2]")
--   MAMEWALK_POKE    "energy" (his energy back to its maximum after each line), "clock" (a minute
--                    more whenever it falls under 1:00), or both, comma separated; the trace shows
--                    the values before the poke
--   MAMEWALK_TICKS   the walk's length in logic ticks (default 2000); it also ends with the round
--   MAMEWALK_SNAPEVERY N, MAMEWALK_SNAPAT "t,t,..."  snapshots (snap/tNNNNN.png) of those ticks'
--                    pictures: taken at the first VBL after the tick's line, when the screen shows
--                    that tick's sprite list and scroll
--   MAMEWALK_CHANGES N  from the round's set-up (the write of its number to $FFB21D; when the round
--                    before was played, from that round's end state 4: its last ticks, the shutter's
--                    closing and the texts between) to tick N, a line a frame in frames.txt and a snapshot
--                    (snap/fNNNNNN.png) of every frame whose picture differs from the last one saved
--   MAMEWALK_RAW     1: raw.txt, each tick's live objects, RoboCop's record and the solids in hex
--   MAMEWALK_DIFF    easy (default: the port's column), normal (the factory setting), hard, hardest
--   MAMEWALK_ENERGY  low, medium (default: 40, the factory setting and the port's), high, veryhigh
--
-- Output: trace.txt (its header names every field), sound.txt (every command sent to the sound
-- latch $30C014 with the requester's PC), keys.txt (the keys of every tick, to run again through
-- MAMEWALK_KEYS=@keys.txt), frames.txt and raw.txt when asked, snap/.
local machine = manager.machine
local cpu = machine.devices[":maincpu"]
local mem = cpu.spaces["program"]
local scr = machine.screens[":screen"]
local ports = machine.ioport.ports

local function env(name, default)
  local v = os.getenv("MAMEWALK_" .. name)
  if v == nil or v == "" then return default end
  return v
end

local round = assert(tonumber(env("ROUND", "2")), "MAMEWALK_ROUND")
local from = tonumber(env("FROM", tostring(round)))
local max_ticks = tonumber(env("TICKS", "2000"))
local snap_every = tonumber(env("SNAPEVERY", "0"))
local snap_at = {}
for t in env("SNAPAT", ""):gmatch("%d+") do snap_at[tonumber(t)] = true end
local changes_to = tonumber(env("CHANGES", "-1"))
local changes_from = tonumber(env("CHANGESFROM", "0"))       -- (m2r4) the first frame logged
local want_raw = env("RAW", "0") == "1"
local poke_energy, poke_clock = false, false
for w in env("POKE", ""):gmatch("%a+") do
  if w == "energy" then poke_energy = true elseif w == "clock" then poke_clock = true
  else error("MAMEWALK_POKE: " .. w) end
end

-- DIP switches (dec0.cpp's robocop: Player Energy $0300, Difficulty $0C00)
local DIFF = {easy = 0x0800, normal = 0x0c00, hard = 0x0400, hardest = 0x0000}
local ENERGY = {low = 0x0100, medium = 0x0300, high = 0x0200, veryhigh = 0x0000}
local diff_name, energy_name = env("DIFF", "easy"), env("ENERGY", "medium")
ports[":DSW"].fields["Difficulty"].user_value = assert(DIFF[diff_name], "MAMEWALK_DIFF")
ports[":DSW"].fields["Player Energy"].user_value = assert(ENERGY[energy_name], "MAMEWALK_ENERGY")

local function field(name)
  for _, port in pairs(ports) do
    if port.fields[name] then return port.fields[name] end
  end
  error("no input field " .. name)
end
local coin, start = field("Coin 1"), field("1 Player Start")

-- The keys the game reads now, as $FF8DD0's bits (the joystick byte is active low)
local KEYBIT = {U = 1, D = 2, L = 4, R = 8, A = 16, J = 32}
local cur_bits = 0
local function bits_of(keys)
  local b = 0
  for k, v in pairs(KEYBIT) do
    if keys:find(k, 1, true) then b = b | v end
  end
  return b
end

-- Key timelines
local function tokens_of(text)
  local out, i, n = {}, 1, #text
  while i <= n do
    local c = text:sub(i, i)
    if c:match("%s") then
      i = i + 1
    elseif c == "[" then
      local j = assert(text:find("]", i, true), "keys: [ without ]")
      out[#out + 1] = text:sub(i, j)
      i = j + 1
    else
      local j = text:find("%s", i) or (n + 1)
      out[#out + 1] = text:sub(i, j - 1)
      i = j
    end
  end
  return out
end
local function parse_timeline(text)
  if text:sub(1, 1) == "@" then
    local f = assert(io.open(text:sub(2)))
    text = f:read("a"):gsub("#[^\n]*", "")
    f:close()
  end
  local toks, tl = tokens_of(text), {cur = 0}
  for i = 1, #toks, 2 do
    local t, k = toks[i], assert(toks[i + 1], "keys: a time without keys")
    local e = {cycle = {}, len = 0}
    if t:sub(-1) == "s" then e.sec = assert(tonumber(t:sub(1, -2)), "keys: time " .. t)
    else e.tick = assert(tonumber(t), "keys: time " .. t) end
    if k:sub(1, 1) == "[" then
      for kk, nn in k:sub(2, -2):gmatch("([%-UDLRAJ]+)%*(%d+)") do
        e.cycle[#e.cycle + 1] = {kk, tonumber(nn)}
        e.len = e.len + tonumber(nn)
      end
      assert(e.len > 0, "keys: an empty cycle " .. k)
    else
      assert(k == "END" or k:match("^[%-UDLRAJ]+$"), "keys: " .. k)
      e.cycle[1], e.len = {k, 1}, 1
    end
    tl[#tl + 1] = e
  end
  return tl
end
local function timeline_keys(tl, tick, sec)
  while tl[tl.cur + 1] do
    local e = tl[tl.cur + 1]
    if (e.tick and tick >= e.tick) or (e.sec and sec >= e.sec) then
      tl.cur = tl.cur + 1
      e.from = e.tick or tick
    else
      break
    end
  end
  local e = tl[tl.cur]
  if not e then return "-" end
  local ph = (tick - e.from) % e.len
  for _, c in ipairs(e.cycle) do
    if ph < c[2] then return c[1] end
    ph = ph - c[2]
  end
  return "-"
end
local walk_tl = parse_timeline(env("KEYS", "0 -"))
local pass_text = env("PASS", "0 [R*4 RA*2 DA*2]")
local pass_tl = parse_timeline(pass_text)
local pilot
if env("PILOT", nil) then pilot = assert(loadfile(env("PILOT", nil)))() end

-- State
local frames = 0           -- machine frames from power-on (the frame notifier's count)
local tick, t0             -- the walk's logic tick (nil before line 0), line 0's time
local passes, lags = 0, 0  -- the walk's passes; the lag passes since the last line
local in_pass, ran = false, false   -- a pass of the walk is on; its tasks ran
local dd2_before, dd4_before = 0, 0
local idle_base, idle_turns = 0, 0   -- $FF8008 after the last wait's sum; the waits' turns since the last line
local next_keys            -- the keys of the tick the coming pass is to run
local v1_waits = 0         -- wait_vbl1's counts since the round's set-up
local round_frame          -- the frame the walk's round number was written
local pre_frame            -- the frame of the round before's last pass (reached by play)
local pass_tick, pass_round = 0, nil
local sent = {}            -- the keys of each tick of the walk
local keys_log = {}        -- run-length list for keys.txt
local snd_tick, snd_frame = {}, {}   -- the commands since the last line, since the last frame
local last_req = {v = -1, pc = 0}
local events = {}          -- the object table's events since the last line
local snap_pending, finish, finished = nil, nil, false
local last_pixels

local trace = assert(io.open("trace.txt", "w"))
local sound = assert(io.open("sound.txt", "w"))
local raw = want_raw and assert(io.open("raw.txt", "w"))
local framelog = (changes_to >= 0) and assert(io.open("frames.txt", "w"))
sound:write("# frame time tick cmd pc: every write to the sound latch $30C014 (snd_send $199A); pc = the PC after\n",
  "# the write of the request to $FF8DD5; tick = the walk's line the command belongs to (-1 before line 0)\n")
if framelog then
  framelog:write("# frame time tick v1 snap tune_step b3ca objs sounds: a line a frame from the round's set-up; tick -1 before\n",
    "# line 0 (-2 before the set-up, from the end state 4 of the round before when it was played); v1 = wait_vbl1's\n",
    "# counts since the set-up; snap = the snapshot saved when the picture changed (= none)\n")
end

local function s16(v) if v >= 0x8000 then return v - 0x10000 end return v end
local function s32(v) if v >= 0x80000000 then return v - 0x100000000 end return v end
local function hexs(s) return (s:gsub(".", function(c) return string.format("%02x", c:byte()) end)) end

local OBJ, OBJ_N, OBJ_LEN = 0xff8fc8, 30, 0x48
local PRJ, PRJ_N, PRJ_LEN = 0xff983c, 30, 0x28
local SHOT, SHOT_N, SHOT_LEN = 0xffb286, 10, 0x10
local SOLID, SOLID_N, SOLID_LEN = 0xffb3d6, 10, 0x16

local function read_objs()
  local list = {}
  for k = 0, OBJ_N - 1 do
    local b = OBJ + OBJ_LEN * k
    local t = mem:read_u8(b)
    if t ~= 0 then
      list[#list + 1] = {slot = k, type = t, variant = mem:read_u8(b + 1),
        x = s16(mem:read_u16(b + 2)), y = s16(mem:read_u16(b + 6)),
        vx = s32(mem:read_u32(b + 0xa)) / 65536, vy = s32(mem:read_u32(b + 0xe)) / 65536,
        frame = mem:read_u8(b + 0x12), pal = mem:read_u8(b + 0x13), face = mem:read_u8(b + 0x14),
        dying = mem:read_u8(b + 0x16), energy = mem:read_u8(b + 0x17), act = mem:read_u8(b + 0x18),
        tmr = mem:read_u16(b + 0x1a), gun = mem:read_u8(b + 0x1e), b23 = mem:read_u8(b + 0x23),
        hit = mem:read_u8(b + 0x27), list = mem:read_u8(b + 0x28), drawn = mem:read_u8(b + 0x29),
        flash = mem:read_u8(b + 0x2b), air = mem:read_u8(b + 0x2c), st = mem:read_u8(b + 0x38), base = b}
    end
  end
  return list
end
local function read_projs()
  local list = {}
  for k = 0, PRJ_N - 1 do
    local b = PRJ + PRJ_LEN * k
    local t = mem:read_u8(b)
    if t ~= 0 then
      list[#list + 1] = {slot = k, type = t, state = mem:read_u8(b + 1),
        x = s16(mem:read_u16(b + 2)), y = s16(mem:read_u16(b + 6)),
        vx = s32(mem:read_u32(b + 0xa)) / 65536, vy = s32(mem:read_u32(b + 0xe)) / 65536,
        dir = mem:read_u8(b + 0x16), speed = mem:read_u8(b + 0x17), age = mem:read_u8(b + 0x1f),
        sx = s16(mem:read_u16(b + 0x18)), sy = s16(mem:read_u16(b + 0x1a))}
    end
  end
  return list
end
local function read_state()
  local s = {}
  s.cam_x, s.cam_y = mem:read_u16(0xff8f7c), mem:read_u16(0xff8f7e)
  s.lock, s.lock2 = mem:read_u8(0xff8fa9), mem:read_u8(0xffb540)
  s.x, s.y = s16(mem:read_u16(0xffb238)), s16(mem:read_u16(0xffb23c))
  s.flags, s.state = mem:read_u8(0xffb236), mem:read_u8(0xffb240)
  s.energy, s.energy_max = mem:read_u8(0xffb242), mem:read_u8(0xffb243)
  s.dir, s.aim = mem:read_u8(0xffb244), mem:read_u8(0xffb245)
  s.weapon, s.ammo, s.shots = mem:read_u8(0xffb247), mem:read_u8(0xffb248), mem:read_u8(0xffb249)
  s.hits, s.push, s.script = mem:read_u8(0xffb3c6), mem:read_u8(0xffb3c7), mem:read_u8(0xffb3ca)
  s.joy, s.joy_new = mem:read_u8(0xff8dd0), mem:read_u8(0xff8dd1)
  s.t02, s.dead = mem:read_u8(0xffb235), mem:read_u8(0xffb234)
  s.boss, s.boss_seq, s.boss_point = mem:read_u8(0xffb3cc), mem:read_u8(0xffb3cd), mem:read_u8(0xffb3d1)
  s.fade, s.tune_step, s.mode = mem:read_u8(0xffb3ce), mem:read_u16(0xff9d08), mem:read_u8(0xff8000)
  s.map = mem:read_u8(0xffb218)
  s.score, s.clock = mem:read_u32(0xffb214), mem:read_u16(0xff8fb6)
  s.clock_frames, s.clock_flags = mem:read_u8(0xff8fb8), mem:read_u8(0xff8fb9)
  s.enemy_bar = mem:read_u8(0xffb578)
  s.nobj, s.nproj = mem:read_u16(0xff8fc6), mem:read_u16(0xff983a)
  local base = mem:read_u32(0xdb0c + 4 * ((s.map - 1) & 7))
  s.spawned = (mem:read_u32(0xff8dcc) - base) // 24
  s.objs, s.projs = read_objs(), read_projs()
  return s
end

local function header()
  trace:write(string.format("# tools/mamewalk.lua: round %d (map %d) started at round %d; difficulty %s, energy %s; poke %s; keys %s%s\n",
    round, mem:read_u8(0xffb218), from, diff_name, energy_name, env("POKE", "none"), env("KEYS", "0 -"),
    pilot and ("; pilot " .. env("PILOT", "")) or ""))
  if from < round then trace:write("# rounds " .. from .. "-" .. (round - 1) .. " played by " .. pass_text .. " (energy and clock kept)\n") end
  local rec = {}
  for a = 0xffb214, 0xffb223 do rec[#rec + 1] = string.format("%02x", mem:read_u8(a)) end
  trace:write("# the player record $FFB214-$FFB223 at line 0: " .. table.concat(rec, " ") .. "\n")
  trace:write(string.format("# spawn list $%X; line 0 at frame %d, %.6f s; the round's set-up from frame %s\n",
    mem:read_u32(0xdb0c + 4 * ((mem:read_u8(0xffb218) - 1) & 7)), frames, machine.time:as_double(), tostring(round_frame)))
  trace:write("# T tick f frame t time(s) lg lag-passes id the frame waits' turns since the last line (50 cycles each) k keys j $FF8DD0 $FF8DD1\n",
    "# | cam x y lk $FF8FA9 $FFB540\n",
    "# | R x y st $FFB240 (state) d $FFB244 (move direction) a $FFB245 (aim: 4 or more, he faces left) en energy/maximum\n",
    "#     wp weapon am $FFB248 (rounds, BCD; 80 none counted) sh $FFB249 fl $FFB236 h $FFB3C6 ps $FFB3C7 sc $FFB3CA\n",
    "# | G st $FFB235 dd $FFB234 bs $FFB3CC $FFB3CD bp $FFB3D1 fd $FFB3CE tn $FF9D08 md $FF8000 sp records-taken no objects np projectiles\n",
    "#     pt score ck clock($FF8FB6).frames($FF8FB8).flags($FF8FB9) eb $FFB578 bw $FFB758-$FFB77F\n",
    "# | O objects, ';' apart: slot type variant x y act(+18) timer(+1A) frame(+12) pal(+13) energy(+17) face(+14)\n",
    "#     dying(+16) hit(+27) drawn(+29) list(+28) st(+38) gun(+1E) b23(+23) flash(+2B) air(+2C) vx vy\n",
    "# | P projectiles: slot type state(+1) x y dir(+16) speed(+17) age(+1F) vx vy start-x(+18) start-y(+1A)\n",
    "# | H his shots: slot x y, the 16 bytes\n",
    "# | C the solids (crates, pickups; $FFB3D6): slot flags(+0) type(+1) x y next-type(+A) mark(+B) countdown(+12:\n",
    "#     a pickup's word: $0140 = 320 ticks, then $80C0 = 192 blinking; mark: the ITEM marker's steps 4-0)\n",
    "# | S the sound latch's bytes since the last line\n",
    "# | E the object table's events since the last line: +slot:type.variant@x,y/recN (obj_spawn, record N of the\n",
    "#     list) or /newPC (obj_new, the caller's return address) or /pcPC; -slot:type/pcPC freed; ~slot:old>new/pcPC\n",
    "# numbers decimal but: type, act, timer, pal, hit, st, b23, the solids' flags, types and every $ value in hex\n")
end

local function log_line(s)
  local o = {}
  for _, e in ipairs(s.objs) do
    o[#o + 1] = string.format("%d %02x %d %d %d %02x %04x %d %x %d %d %d %02x %d %d %02x %d %02x %d %d %.4f %.4f",
      e.slot, e.type, e.variant, e.x, e.y, e.act, e.tmr, e.frame, e.pal, e.energy, e.face, e.dying, e.hit, e.drawn,
      e.list, e.st, e.gun, e.b23, e.flash, e.air, e.vx, e.vy)
  end
  local p = {}
  for _, e in ipairs(s.projs) do
    p[#p + 1] = string.format("%d %x %d %d %d %d %d %d %.4f %.4f %d %d", e.slot, e.type, e.state, e.x, e.y, e.dir, e.speed,
      e.age, e.vx, e.vy, e.sx, e.sy)
  end
  local h = {}
  for k = 0, SHOT_N - 1 do
    local b = SHOT + SHOT_LEN * k
    if mem:read_u8(b) & 0x80 ~= 0 then
      h[#h + 1] = string.format("%d %d %d %s", k, s16(mem:read_u16(b + 2)), s16(mem:read_u16(b + 6)),
        hexs(mem:read_range(b, b + SHOT_LEN - 1, 8)))
    end
  end
  local c = {}
  for k = 0, SOLID_N - 1 do
    local b = SOLID + SOLID_LEN * k
    if mem:read_u8(b) ~= 0 then
      c[#c + 1] = string.format("%d %02x %02x %d %d %02x %d %d", k, mem:read_u8(b), mem:read_u8(b + 1), s16(mem:read_u16(b + 2)),
        s16(mem:read_u16(b + 6)), mem:read_u8(b + 0xa), mem:read_u8(b + 0xb), mem:read_u16(b + 0x12))
    end
  end
  local snd = {}
  for _, v in ipairs(snd_tick) do snd[#snd + 1] = string.format("%02x", v) end
  trace:write(string.format("T %d f %d t %.6f lg %d id %d k %s j %02x %02x | cam %d %d lk %02x %02x | R %d %d st %d d %d a %d en %d/%d wp %d am %02x sh %d fl %02x h %02x ps %02x sc %02x",
    tick, frames, machine.time:as_double(), lags, idle_turns, sent[tick] or "-", s.joy, s.joy_new, s.cam_x, s.cam_y, s.lock, s.lock2,
    s.x, s.y, s.state, s.dir, s.aim, s.energy, s.energy_max, s.weapon, s.ammo, s.shots, s.flags, s.hits, s.push, s.script),
    string.format(" | G st %d dd %d bs %d %d bp %d fd %02x tn %d md %02x sp %d no %d np %d pt %08x ck %04x.%d.%x eb %d bw %s",
    s.t02, s.dead, s.boss, s.boss_seq, s.boss_point, s.fade, s.tune_step, s.mode, s.spawned, s.nobj, s.nproj, s.score,
    s.clock, s.clock_frames, s.clock_flags, s.enemy_bar, hexs(mem:read_range(0xffb758, 0xffb77f, 8))),
    " | O ", table.concat(o, ";"), " | P ", table.concat(p, ";"), " | H ", table.concat(h, ";"),
    " | C ", table.concat(c, ";"), " | S ", table.concat(snd, " "), " | E ", table.concat(events, " "), "\n")
  if raw then
    local r = {}
    for _, e in ipairs(s.objs) do r[#r + 1] = e.slot .. ":" .. hexs(mem:read_range(e.base, e.base + OBJ_LEN - 1, 8)) end
    local c = {}
    for k = 0, SOLID_N - 1 do
      local b = SOLID + SOLID_LEN * k
      local bytes = mem:read_range(b, b + SOLID_LEN - 1, 8)
      if bytes ~= string.rep("\0", SOLID_LEN) then c[#c + 1] = k .. ":" .. hexs(bytes) end
    end
    raw:write(string.format("T %d | R %s | O %s | C %02x %02x %s\n", tick, hexs(mem:read_range(0xffb234, 0xffb27f, 8)),
      table.concat(r, " "), mem:read_u8(0xffb3d4), mem:read_u8(0xffb3d5), table.concat(c, " ")))
  end
  snd_tick, events, lags, idle_turns = {}, {}, 0, 0
end

local function note_keys(n, keys)
  sent[n] = keys
  local last = keys_log[#keys_log]
  if not last or last[2] ~= keys then keys_log[#keys_log + 1] = {n, keys} end
end

local function end_run(why)
  if finish then return end
  finish = why
end

-- A pass of the play loop begins (wait_vbl2 counted it)
local function play_pass()
  in_pass = false
  if (mem:read_u8(0xff8000) & 2) == 0 then cur_bits = 0 return end   -- the attract's demo
  local rnd = mem:read_u8(0xffb21d) + 1
  if rnd < round then
    -- a round before the walk's: MAMEWALK_PASS's keys by pass, his energy and the clock kept
    if pass_round ~= rnd then
      pass_round, pass_tick, pass_tl.cur = rnd, 0, 0
      print(string.format("mamewalk: round %d (map %d) played from frame %d", rnd, mem:read_u8(0xffb218), frames))
    end
    pass_tick = pass_tick + 1
    local keys = timeline_keys(pass_tl, pass_tick, 0)
    if mem:read_u8(0xffb235) ~= 0 then keys = "-" end       -- the round's end states: hands off
    if rnd == round - 1 and mem:read_u8(0xffb235) >= 4 and not pre_frame then
      pre_frame = frames                                    -- its last end states (4-7), after the jingle
      print(string.format("mamewalk: round %d's end state 4 at frame %d", rnd, frames))
    end
    cur_bits = bits_of(keys)
    mem:write_u8(0xffb242, mem:read_u8(0xffb243))
    if mem:read_u16(0xff8fb6) < 0x0100 then mem:write_u16(0xff8fb6, 0x0159) end
    return
  end
  if rnd > round then cur_bits = 0 return end
  -- the walk's round: the line of the pass that just ended, when its tasks ran
  local new_line = false
  if not tick then
    tick, t0, new_line = 0, machine.time:as_double(), true
    header()
    print(string.format("mamewalk: round %d (map %d): line 0 at frame %d", round, mem:read_u8(0xffb218), frames))
  elseif ran then
    tick, new_line = tick + 1, true
  else
    lags = lags + 1
  end
  passes = passes + 1
  if new_line then
    local s = read_state()
    s.tick, s.frame, s.time = tick, frames, machine.time:as_double() - t0
    log_line(s)
    if poke_energy then mem:write_u8(0xffb242, s.energy_max) end
    if poke_clock and s.clock < 0x0100 and (s.clock_flags & 1) ~= 0 then
      mem:write_u16(0xff8fb6, s.clock + 0x0100)
      events[#events + 1] = "clock+0100"                     -- (shown in the next line's events)
    end
    if (snap_every > 0 and tick % snap_every == 0) or snap_at[tick] then snap_pending = tick end
    if tick >= max_ticks then
      cur_bits = 0
      end_run("the tick limit")
      return
    end
    -- the keys of the tick this pass is to run
    next_keys = pilot and pilot(s, mem) or timeline_keys(walk_tl, tick + 1, s.time)
    if next_keys == "END" then                               -- the pilot, or the keys' END, ends the walk
      note_keys(tick + 1, "END")
      cur_bits = 0
      end_run("the keys' end")
      return
    end
    if s.t02 ~= 0 then next_keys = "-" end                   -- the round's end states: hands off
    note_keys(tick + 1, next_keys)
  end
  cur_bits = bits_of(next_keys)
  dd2_before, dd4_before = mem:read_u8(0xff8dd2), mem:read_u8(0xff8dd4)
  in_pass, ran = true, false
end

-- Globals on purpose: a tap or a subscription held by a local is garbage-collected.
mamewalk_tick = mem:install_write_tap(0xff800a, 0xff800b, "walk_tick", function(offset, data, mask)
  local pc = cpu.state["PC"].value
  if pc == 0x1806 or pc == 0x17d8 then
    -- the wait's turns (50 cycles each): $FF8008 counts them, then takes the new $FF800A on top
    local v8 = mem:read_u16(0xff8008)
    idle_turns = idle_turns + ((v8 - idle_base) & 0xffff)
    idle_base = (v8 + data) & 0xffff
    if pc == 0x1806 then play_pass() else v1_waits = v1_waits + 1 end
  end
end)

-- The play loop's test of the frame-ready word: the pass runs its tasks when it reads 0
mamewalk_ready = mem:install_read_tap(0xff8006, 0xff8007, "walk_ready", function(offset, data, mask)
  if not in_pass or cpu.state["PC"].value ~= 0x3644 then return end
  if data == 0 then
    ran = true
  else
    -- a lag pass: as if read_inputs had read the last tick's keys again
    local c = 0
    if dd2_before & 0x10 ~= 0 then
      c = dd4_before + 1
      if c > 0x2f then c = 0 end
    end
    mem:write_u8(0xff8dd2, dd2_before)
    mem:write_u8(0xff8dd4, c)
  end
end)

-- The joystick byte $30C001 (active low; bits 0-5 up, down, left, right, attack, jump)
mamewalk_in = mem:install_read_tap(0x30c000, 0x30c001, "walk_in", function(offset, data, mask)
  if (mask & 0x00ff) ~= 0 then return (data & 0xffc0) | (~cur_bits & 0x3f) end
end)

-- The round the game starts at (player_init's writes), and the walk's round beginning
mamewalk_map = mem:install_write_tap(0xffb218, 0xffb219, "walk_map", function(offset, data, mask)
  if from > 1 and frames > 100 and (mask & 0xff00) ~= 0 and cpu.state["PC"].value == 0x29dc then
    return (mem:read_u8(0x3ee2 + from - 1) << 8) | (data & 0xff)
  end
end)
mamewalk_round = mem:install_write_tap(0xffb21c, 0xffb21f, "walk_round", function(offset, data, mask)
  local pc = cpu.state["PC"].value
  if offset == 0xffb21c and (mask & 0x00ff) ~= 0 then
    local v = data & 0xff
    if from > 1 and frames > 100 and pc == 0x29ec then v = from - 1 end
    if frames > 100 and v == round - 1 and not round_frame and (mem:read_u8(0xff8000) & 2) ~= 0 then
      round_frame, v1_waits, cur_bits = frames, 0, 0
      print(string.format("mamewalk: round %d set at frame %d (pc %06x)", round, frames, pc))
    elseif tick and v ~= round - 1 then
      cur_bits = 0
      end_run("the round's end (round " .. (v + 1) .. " set at frame " .. frames .. ")")
    end
    return (data & 0xff00) | v
  elseif offset == 0xffb21e and (mask & 0xff00) ~= 0 and from > 1 and frames > 100 and pc == 0x29ee then
    return (data & 0x00ff) | 0x0100
  end
end)

-- The object table's events: a slot's type byte written
mamewalk_obj = mem:install_write_tap(OBJ, OBJ + OBJ_N * OBJ_LEN - 1, "walk_obj", function(offset, data, mask)
  local rel = offset - OBJ
  if rel % OBJ_LEN ~= 0 or (mask & 0xff00) == 0 or not tick then return end
  local old, new = mem:read_u8(offset), (data >> 8) & 0xff
  if old == new then return end
  local slot, pc = rel // OBJ_LEN, cpu.state["PC"].value
  if old == 0 then
    if pc == 0x284c or pc == 0x284e then           -- obj_spawn: A0 = the record
      local a0 = cpu.state["A0"].value
      local base = mem:read_u32(0xdb0c + 4 * ((mem:read_u8(0xffb218) - 1) & 7))
      events[#events + 1] = string.format("+%d:%02x.%d@%d,%d/rec%d", slot, new, data & 0xff,
        s16((mem:read_u16(a0 + 2) + mem:read_u16(a0 + 6)) & 0xffff), s16((mem:read_u16(a0 + 4) + mem:read_u16(a0 + 8)) & 0xffff),
        (a0 - base) // 24)
    elseif pc == 0x5c2a or pc == 0x5c2c then       -- obj_new: D5 x, D6 y; the caller on the stack
      events[#events + 1] = string.format("+%d:%02x.%d@%d,%d/new%06x", slot, new, data & 0xff,
        s16(cpu.state["D5"].value & 0xffff), s16(cpu.state["D6"].value & 0xffff), mem:read_u32(cpu.state["SP"].value))
    else
      events[#events + 1] = string.format("+%d:%02x/pc%06x", slot, new, pc)
    end
  elseif new == 0 then
    events[#events + 1] = string.format("-%d:%02x/pc%06x", slot, old, pc)
  else
    events[#events + 1] = string.format("~%d:%02x>%02x/pc%06x", slot, old, new, pc)
  end
end)

-- The sound: the request ($FF8DD5, its writer's PC) and the latch ($30C014)
mamewalk_req = mem:install_write_tap(0xff8dd4, 0xff8dd5, "walk_req", function(offset, data, mask)
  if (mask & 0x00ff) ~= 0 then last_req.v, last_req.pc = data & 0xff, cpu.state["PC"].value end
end)
mamewalk_snd = mem:install_write_tap(0x30c014, 0x30c015, "walk_snd", function(offset, data, mask)
  if (mask & 0x00ff) == 0 then return end
  local v = data & 0xff
  local pc = (last_req.v == v) and last_req.pc or cpu.state["PC"].value
  -- a command sent while a tick's tasks run belongs to that tick's line (written at the tick's end)
  sound:write(string.format("%d %.6f %d %02x %06x\n", frames, machine.time:as_double(), tick and (tick + 1) or -1, v, pc))
  if tick then snd_tick[#snd_tick + 1] = v end
  snd_frame[#snd_frame + 1] = v
end)

local function close_all()
  if finished then return end
  finished = true
  trace:write("# end: " .. tostring(finish) .. string.format(" at frame %d, %.6f s; %d lines, %d passes\n", frames,
    machine.time:as_double(), (tick or -1) + 1, passes))
  trace:close()
  sound:close()
  if raw then raw:close() end
  if framelog then framelog:close() end
  local kf = assert(io.open("keys.txt", "w"))
  kf:write("# the keys of every tick of the walk (tools/mamewalk.lua: MAMEWALK_KEYS=@keys.txt runs them again)\n")
  for _, e in ipairs(keys_log) do kf:write(e[1], " ", e[2], "\n") end
  kf:close()
  print("mamewalk: " .. tostring(finish))
end

mamewalk_sub = emu.add_machine_frame_notifier(function()
  frames = frames + 1
  coin:set_value((frames >= 60 and frames < 66) and 1 or 0)
  start:set_value((frames >= 120 and frames < 126) and 1 or 0)
  if finished then return end
  if snap_pending then
    scr:snapshot(string.format("t%05d.png", snap_pending))
    snap_pending = nil
  end
  if framelog and frames >= changes_from and (round_frame or pre_frame) and (not tick or tick <= changes_to) then
    local name = "="
    local pix = scr:pixels()
    if pix ~= last_pixels then
      last_pixels = pix
      name = string.format("f%06d.png", frames)
      scr:snapshot(name)
    end
    local snd = {}
    for _, v in ipairs(snd_frame) do snd[#snd + 1] = string.format("%02x", v) end
    framelog:write(string.format("%d %.6f %d %d %s %d %02x %d %s\n", frames, machine.time:as_double(),
      tick or (round_frame and -1 or -2), v1_waits,
      name, mem:read_u16(0xff9d08), mem:read_u8(0xffb3ca), mem:read_u16(0xff8fc6), table.concat(snd, ",")))
  end
  snd_frame = {}
  if finish or frames > 400000 then
    finish = finish or "the frame limit"
    close_all()
    machine:exit()
  end
end)
