-- Step bn1 (2026-12-18): the arcade's shooting bonus round frame by frame, for the V9990's pictures
-- (docs/V9990_BONUS_PLAN.md). tools/mamebonus.lua's game, with every frame's picture and the RAM it was drawn from.
-- Environment:
--   BN1_FROM   "direct" (the stage byte $FF at player_init: the bonus round at once) or "map2" (map 2's game, round 2,
--              ended at frame BN1_END by $FFB235 = 7: its clear's text, then the bonus round as the game gives it)
--   BN1_BOT    0 no input, 1 tools/mamebonus.lua's bot, 2 the bot for the shooting's first BN1_HALF frames, 3 BN1_KEYS,
--              4 a random player (BN1_SEED): a direction for 1-32 frames, the trigger pressed and let go at random,
--              5 a player who aims at a target drawn by BN1_SEED, holds its lock for 30 frames without firing (every size
--              of the lock box shows), fires now and then, and goes on to another
--   BN1_KEYS   "first-last:bits,..." in frames from the bonus mode's start (the joystick byte's bits 0-5: up, down, left,
--              right, attack, jump)
--   BN1_SNAP   a snapshot every N frames (0: none) from BN1_SNAP0 to BN1_SNAP1 (frames of the run)
--   BN1_FULL   1: every target counted as hit at TIME OVER (hits = presented: 100 %, PERFECT SHOOTER!)
--   BN1_EN     the energy ($FFB242) written 300 frames after the round's start (the refill)
--   BN1_LAST   the run's last frame (the round's end + 200 frames when not given)
-- Writes, a record a frame from BN1_REC0 (frame 500) on:
--   bn1.bin    0x800 the text layer's RAM, 0x800 the sprite buffer of the last DMA, 0x800 the tile layer's, 0x800 + 0x800
--              the palette's and its extension's, then 0x40 $FFB4C0, 0x300 $FF8FC0 (the objects), 0x20 the state bytes
--   bn1.txt    "r N frame F ..." a line a record; "snap N frame F"; "snd frame F XX" a sound command; "pri frame F V"
local mem = manager.machine.devices[":maincpu"].spaces["program"]
local ports = manager.machine.ioport.ports
local function num(name, d) return tonumber(os.getenv(name) or "") or d end
local from, bot = os.getenv("BN1_FROM") or "direct", num("BN1_BOT", 0)
local end_at, half = num("BN1_END", 900), num("BN1_HALF", 1500)
local every, snap0, snap1 = num("BN1_SNAP", 0), num("BN1_SNAP0", 0), num("BN1_SNAP1", 99999)
local rec0, last = num("BN1_REC0", 500), num("BN1_LAST", 0)
local full, energy = num("BN1_FULL", 0), num("BN1_EN", 0)
local seed, rnd_dir, rnd_left = num("BN1_SEED", 1), 0, 0
local function rand(n) seed = (seed * 1103515245 + 12345) & 0x7fffffff; return (seed >> 12) % n end
local keys = {}
for a, z, b in (os.getenv("BN1_KEYS") or ""):gmatch("(%d+)-(%d+):(%d+)") do
  keys[#keys + 1] = {tonumber(a), tonumber(z), tonumber(b)}
end

local function field(name)
  for _, port in pairs(ports) do if port.fields[name] then return port.fields[name] end end
  error("no input field " .. name)
end
local coin, start = field("Coin 1"), field("1 Player Start")
local log, bin = assert(io.open("bn1.txt", "w")), assert(io.open("bn1.bin", "wb"))
local frames, b0, nrec, nsnap, bits, round_end, pri = 0, nil, 0, 0, 0, nil, -1
local dma = string.rep("\0", 0x800)
local forced, st1 = false, nil

bn1_tap = mem:install_write_tap(0xffb218, 0xffb219, "stage", function(offset, data, mask)
  if not forced and frames > 40 and (mask & 0xff00) ~= 0 and (data >> 8) == 1 then
    forced = true
    if from == "map2" then
      return (2 << 8) | (data & 0xff)
    end
    return (0xff << 8) | (data & 0xff)
  end
end)
bn1_in = mem:install_read_tap(0x30c000, 0x30c001, "input", function(offset, data, mask)
  if (mask & 0x00ff) ~= 0 then return (data & 0xffc0) | (~bits & 0x3f) end
end)
bn1_dma = mem:install_write_tap(0x30c012, 0x30c013, "dma", function(offset, data, mask)
  dma = mem:read_range(0xffc000, 0xffc7ff, 8)
end)
bn1_snd = mem:install_write_tap(0x30c014, 0x30c015, "snd", function(offset, data, mask)
  log:write(string.format("snd frame %d %02X\n", frames, data & 0xff))
end)
bn1_pri = mem:install_write_tap(0x30c010, 0x30c011, "pri", function(offset, data, mask)
  if data ~= pri then pri = data; log:write(string.format("pri frame %d %X\n", frames, data)) end
end)

-- the random word as the spawners ($13C3A-$14140) read it in the frame's tick (-1: not read); the waits' turns count it
local cpu, spawn_rnd = manager.machine.devices[":maincpu"], -1
bn1_rnd = mem:install_read_tap(0xff8008, 0xff8009, "rnd", function(offset, data, mask)
  local pc = cpu.state["CURPC"].value
  if pc >= 0x13c3a and pc < 0x14140 then spawn_rnd = data end
end)

local function box(facing, fam, frame)
  local t = mem:read_u32(0x1794c + 4 * facing)
  t = mem:read_u32(t + 4 * fam)
  t = mem:read_u32(t + 4 * frame)
  return mem:read_i16(t), mem:read_i16(t + 2), mem:read_u16(t + 8), mem:read_u16(t)
end
local function bot_keys()
  if mem:read_u16(0xffb4c0) ~= 1 then return 0 end
  local cx, cy = mem:read_u16(0xffb4f0), mem:read_u16(0xffb4f4)
  local best, tx, ty = nil, 0, 0
  for i = 0, 14 do
    local a = 0xff8fc6 + 40 * i
    local f = mem:read_u8(a)
    local fam = mem:read_u16(a + 10)
    if (f & 0x80) ~= 0 and (f & 0x30) == 0 and fam < 3 then
      local dx, dy, unhit, first = box((f & 0x40) ~= 0 and 1 or 0, fam, mem:read_u16(a + 12))
      if first ~= 0x5555 and unhit == 0 then
        local x, y = mem:read_u16(a + 2) + dx, mem:read_u16(a + 6) + dy
        local d = math.abs(x - cx) + math.abs(y - cy)
        if not best or d < best then best, tx, ty = d, x, y end
      end
    end
  end
  if not best then return 0 end
  local b = 0
  if tx > cx + 1 then b = b | 8 elseif tx < cx - 1 then b = b | 4 end
  if ty > cy + 1 then b = b | 2 elseif ty < cy - 1 then b = b | 1 end
  if (mem:read_u8(0xffb4ee) & 1) ~= 0 and (frames & 1) == 0 then b = b | 16 end
  return b
end

local aim, held, waited = nil, 0, 0
local function lock_keys()
  if mem:read_u16(0xffb4c0) ~= 1 then return 0 end
  local live = {}
  for i = 0, 14 do
    local a = 0xff8fc6 + 40 * i
    if (mem:read_u8(a) & 0xb0) == 0x80 and mem:read_u16(a + 10) < 3 then live[#live + 1] = a end
  end
  if held >= 30 or waited > 110 or not aim or (mem:read_u8(aim) & 0x80) == 0 then
    aim, held, waited = (#live > 0) and live[1 + rand(#live)] or nil, 0, 0
  end
  if not aim then return 0 end
  waited = waited + 1
  local dx, dy, _, first = box((mem:read_u8(aim) & 0x40) ~= 0 and 1 or 0, mem:read_u16(aim + 10), mem:read_u16(aim + 12))
  if first == 0x5555 then dx, dy = 0, 0 end
  local x, y = mem:read_i16(aim + 2) + dx, mem:read_i16(aim + 6) + dy
  local cx, cy = mem:read_u16(0xffb4f0), mem:read_u16(0xffb4f4)
  local b = 0
  if (mem:read_u8(0xffb4ee) & 1) ~= 0 then
    held = held + 1
    if held > 26 and rand(12) == 0 then return 16 end
  end
  if x > cx + 1 then b = b | 8 elseif x < cx - 1 then b = b | 4 end
  if y > cy + 1 then b = b | 2 elseif y < cy - 1 then b = b | 1 end
  return b
end

bn1_sub = emu.add_machine_frame_notifier(function()
  frames = frames + 1
  coin:set_value((frames >= 60 and frames < 66) and 1 or 0)
  start:set_value((frames >= 120 and frames < 126) and 1 or 0)
  if from == "map2" and frames == end_at - 1 then mem:write_u8(0xffb21d, 1) end   -- (round 2: the next is the bonus)
  if from == "map2" and frames == end_at then
    mem:write_u8(0xffb235, 7)
    log:write(string.format("frame %d FFB235 = 7\n", frames))
  end
  if from == "map2" and frames > 126 and frames < end_at then mem:write_u8(0xffb242, mem:read_u8(0xffb243)) end
  if not b0 and frames > 130 and (from ~= "map2" or frames > end_at) and (mem:read_u8(0xff8000) & 0x10) ~= 0 then
    b0 = frames
    log:write(string.format("b0 frame %d\n", frames))
  end
  if frames >= rec0 then
    bin:write(mem:read_range(0x244000, 0x2447ff, 8), dma, mem:read_range(0x24a000, 0x24a7ff, 8),
      mem:read_range(0x310000, 0x3107ff, 8), mem:read_range(0x314000, 0x3147ff, 8),
      mem:read_range(0xffb4c0, 0xffb4ff, 8), mem:read_range(0xff8fc0, 0xff92bf, 8),
      mem:read_range(0xffb210, 0xffb22f, 8))
    log:write(string.format("r %d frame %d t %d s %d.%d T %d H %02X h %d p %d pc %X pt %d e %d m %d sc %08X x %d y %d L %X "
      .. "rnd %d j %X B218 %d B21D %d B235 %d 8000 %02X 8DCA %04X k %d B4BC %04X 8002 %04X\n",
      nrec, frames, b0 and frames - b0 or -1, mem:read_u16(0xffb4c0), mem:read_u16(0xffb4c2), mem:read_i16(0xffb4d0),
      mem:read_u8(0xffb4c9), mem:read_u16(0xffb4cc), mem:read_u16(0xffb4ce), mem:read_u16(0xffb4d2),
      mem:read_u16(0xffb4d4), mem:read_u8(0xffb242), mem:read_u8(0xffb243), mem:read_u32(0xffb222),
      mem:read_u16(0xffb4f0), mem:read_u16(0xffb4f4), mem:read_u8(0xffb4ee), spawn_rnd, bits,
      mem:read_u8(0xffb218), mem:read_u8(0xffb21d), mem:read_u8(0xffb235), mem:read_u8(0xff8000), mem:read_u16(0xff8dca),
      mem:read_u16(0xffb4be), mem:read_u16(0xffb4bc), mem:read_u16(0xff8002)))
    nrec = nrec + 1
    spawn_rnd = -1
  end
  if every > 0 and frames >= snap0 and frames <= snap1 and (frames - snap0) % every == 0 then
    manager.machine.video:snapshot()
    log:write(string.format("snap %d frame %d\n", nsnap, frames))
    nsnap = nsnap + 1
  end
  bits = 0
  if b0 then
    local t = frames - b0
    if energy > 0 and t == 300 then mem:write_u8(0xffb242, energy) end
    if full == 1 and mem:read_u16(0xffb4c0) == 2 and mem:read_u16(0xffb4c2) <= 1 and mem:read_u16(0xffb4d2) == 0 then
      mem:write_u16(0xffb4cc, mem:read_u16(0xffb4ce))
    end
    if mem:read_u16(0xffb4c0) == 1 and not st1 then st1 = frames end
    if bot == 1 or (bot == 2 and st1 and frames < st1 + half) then bits = bot_keys() end
    if bot == 5 then bits = lock_keys() end
    if bot == 4 and st1 then
      if rnd_left == 0 then rnd_dir, rnd_left = ({0, 1, 2, 4, 8, 5, 6, 9, 10})[1 + rand(9)], 1 + rand(32) end
      rnd_left = rnd_left - 1
      bits = rnd_dir | (rand(3) == 0 and 16 or 0)
    end
    if bot == 3 then for _, k in ipairs(keys) do if t >= k[1] and t <= k[2] then bits = bits | k[3] end end end
    if not round_end and mem:read_u8(0xffb235) == 1 then round_end = frames end
  end
  if (last > 0 and frames >= last) or (last == 0 and round_end and frames > round_end + 200) then
    log:close(); bin:close()
    manager.machine:exit()
  end
end)
