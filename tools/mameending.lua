-- (REPRO1) The ending's reference capture, which `make ending` reads (tools/msxending.py: the palette dumps at t 1200, the
-- snapshots and log.txt): dossier F9F13's ending/ending.lua (docs/dossiers/F9F13_bonus2_ending.md 6), its logic unchanged.
-- The Makefile runs it as the dossier's run 2: END_AT=950, no input, into build/mame/ending.
-- Dossier F9F13: a reference capture of the ending ($1C4C0), the score code $37, BEST PLAYERS' name
-- entry ($3CA2/$1DBF6) and the return to the attract. Route (the night's R2, rebuilt): a game is started
-- (coin f60, start f120); the game's first write of 1 to the map byte $FFB218 becomes 7 (map 7) and the
-- round $FFB21D is raised by 8 at the same moment (round 9); at frame END_AT (play running) $FFB235 = 7
-- (the stage's end); ROUND9=1 also writes the round byte 8 (round 9) at END_AT - 1, so main_loop's map-7 path runs $2C62, $2CA4, $1C4C0. Optional joystick for the entry.
-- Writes: snap/robocop/NNNN.png on a schedule; log.txt (sound commands at $30C014, variable changes,
-- snapshots); pal_<f>.bin palette RAM dumps; main_*.dasm listings (needs -debug -debugger none).
local cpu = manager.machine.devices[":maincpu"]
local mem = cpu.spaces["program"]
local dbg = manager.machine.debugger
local ports = manager.machine.ioport.ports
local END_AT = tonumber(os.getenv("END_AT") or "1300")
if dbg then
  for _, r in ipairs({"35a0,160", "1580,30", "3bf8,60", "3eca,30"}) do
    local s, l = r:match("(%x+),(%x+)")
    dbg:command("dasm main_" .. s .. ".dasm," .. s .. "," .. l .. ",1,:maincpu")
  end
end
local function field(name)
  for _, port in pairs(ports) do if port.fields[name] then return port.fields[name] end end
end
local coin, start = field("Coin 1"), field("1 Player Start")
f9e_log = assert(io.open("log.txt", "w"))
f9e_frames, f9e_forced, f9e_end, f9e_nsnap, f9e_bits = 0, false, nil, 0, 0
local function snap(why)
  manager.machine.video:snapshot()
  f9e_log:write(string.format("snap %d frame %d %s\n", f9e_nsnap, f9e_frames, why))
  f9e_nsnap = f9e_nsnap + 1
end
local function dump(path, base, len)
  local f = assert(io.open(path, "wb"))
  for a = base, base + len - 1, 2 do f:write(string.pack(">I2", mem:read_u16(a))) end
  f:close()
end
f9e_tap = mem:install_write_tap(0xffb218, 0xffb219, "map_force", function(offset, data, mask)
  if not f9e_forced and f9e_frames > 40 and (mask & 0xff00) ~= 0 and (data >> 8) == 1 then
    f9e_forced = true
    mem:write_u8(0xffb21d, mem:read_u8(0xffb21d) + 8)
    f9e_log:write(string.format("frame %d map forced 7, round byte now %d\n", f9e_frames, mem:read_u8(0xffb21d)))
    return (7 << 8) | (data & 0xff)
  end
end)
f9e_snd = mem:install_write_tap(0x30c014, 0x30c015, "snd", function(offset, data, mask)
  f9e_log:write(string.format("frame %d sound %02X\n", f9e_frames, data & 0xff))
end)
-- the joystick byte $30C001 (active low): ENTRY_KEYS="frame:bits,frame:bits" from END_AT
f9e_keys = {}
for a, z, b in (os.getenv("ENTRY_KEYS") or ""):gmatch("(%d+)-(%d+):(%d+)") do f9e_keys[#f9e_keys + 1] = {tonumber(a), tonumber(z), tonumber(b)} end
f9e_in = mem:install_read_tap(0x30c000, 0x30c001, "f9e_in", function(offset, data, mask)
  if (mask & 0x00ff) ~= 0 then return (data & 0xffc0) | (~f9e_bits & 0x3f) end
end)
local watch = {{0xffb218, 1}, {0xffb21d, 1}, {0xffb235, 1}, {0xffb556, 1}, {0xff8000, 1}, {0xffb214, 4}, {0xffb222, 4}, {0xffb21b, 1}, {0xffb234, 1}}
local last = {}
f9e_sub = emu.add_machine_frame_notifier(function()
  f9e_frames = f9e_frames + 1
  local f = f9e_frames
  if coin then coin:set_value((f >= 60 and f < 66) and 1 or 0) end
  if start then start:set_value((f >= 120 and f < 126) and 1 or 0) end
  for _, w in ipairs(watch) do
    local v = w[2] == 4 and mem:read_u32(w[1]) or mem:read_u8(w[1])
    if last[w[1]] ~= v then
      f9e_log:write(string.format("frame %d %06X = %X\n", f, w[1], v)); last[w[1]] = v
    end
  end
  if f > 126 and not f9e_end then mem:write_u8(0xffb242, mem:read_u8(0xffb243)) end -- energy held full until the end
  if f == END_AT - 2 then snap("play before the forced end") end
  if f == END_AT - 1 and os.getenv("ROUND9") then mem:write_u8(0xffb21d, 8); f9e_log:write("frame " .. f .. " FFB21D = 8 (round 9)\n") end
  if f == END_AT then mem:write_u8(0xffb235, 7); f9e_end = f; f9e_log:write("frame " .. f .. " FFB235 = 7\n") end
  f9e_bits = 0
  if f9e_end then
    local t = f - f9e_end
    for _, k in ipairs(f9e_keys) do if t >= k[1] and t <= k[2] then f9e_bits = k[3] end end
    if t % 60 == 0 and t <= 6600 then snap("t " .. t) end
    if t == 330 or t == 1200 or t == 3000 then dump("pal_" .. t .. ".bin", 0x310000, 0x800); dump("palx_" .. t .. ".bin", 0x314000, 0x800) end
    if t > 6600 then f9e_log:close(); manager.machine:exit() end
  end
end)
