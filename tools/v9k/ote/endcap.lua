-- (OTE) The arcade's ending, frame by frame: the route of tools/mameending.lua (map 7 poked at the game's start, his energy held, the end flag
-- $FFB235 = 7 at END_AT; round byte 8 one frame sooner, so that the entry reads "AL"), and from END_AT - 4 to END_AT + SPAN:
--   snap/robocop/NNNN.png   the screen of EVERY frame (N = frame - (END_AT - 4))
--   state.txt               a line a frame: frame, the state $243800, $243804-$243806, the scrolls $FF8010/12/14, $FF8930, the score, the round byte, the map
--   pal.bin                 the palette memory ($310000-$3107FF, $314000-$3147FF: 4096 bytes) of every frame, one behind another
--   vram_<t>.bin            at VDUMP's frames after END_AT: $243800-$253FFF (the maps of the text layer, of the two BAC06 layers, the scroll tables)
--   log.txt                 every sound command with its frame
local cpu = manager.machine.devices[":maincpu"]
local mem = cpu.spaces["program"]
local ports = manager.machine.ioport.ports
local END_AT = tonumber(os.getenv("END_AT") or "950")
local SPAN = tonumber(os.getenv("SPAN") or "3120")
local function field(name)
  for _, port in pairs(ports) do if port.fields[name] then return port.fields[name] end end
end
local coin, start = field("Coin 1"), field("1 Player Start")
ote_log = assert(io.open("log.txt", "w"))
ote_st = assert(io.open("state.txt", "w"))
ote_pal = assert(io.open("pal.bin", "wb"))
ote_f, ote_forced = 0, false
ote_vd = {}
for v in (os.getenv("VDUMP") or "400,1500"):gmatch("%d+") do ote_vd[tonumber(v)] = true end
ote_tap = mem:install_write_tap(0xffb218, 0xffb219, "map_force", function(offset, data, mask)
  if not ote_forced and ote_f > 40 and (mask & 0xff00) ~= 0 and (data >> 8) == 1 then
    ote_forced = true
    return (7 << 8) | (data & 0xff)
  end
end)
ote_snd = mem:install_write_tap(0x30c014, 0x30c015, "snd", function(offset, data, mask)
  ote_log:write(string.format("frame %d sound %02X\n", ote_f, data & 0xff))
end)
local function dump(path, base, len)
  local f = assert(io.open(path, "wb"))
  for a = base, base + len - 1, 2 do f:write(string.pack(">I2", mem:read_u16(a))) end
  f:close()
end
ote_sub = emu.add_machine_frame_notifier(function()
  ote_f = ote_f + 1
  local f = ote_f
  if coin then coin:set_value((f >= 60 and f < 66) and 1 or 0) end
  if start then start:set_value((f >= 120 and f < 126) and 1 or 0) end
  if f > 126 and f < END_AT then mem:write_u8(0xffb242, mem:read_u8(0xffb243)) end
  if f == END_AT - 1 then mem:write_u8(0xffb21d, 8) end
  if f == END_AT then mem:write_u8(0xffb235, 7) end
  local t = f - END_AT
  if t >= -4 and t <= SPAN then
    manager.machine.video:snapshot()
    ote_st:write(string.format("%d %d %d %d %d %04X %04X %04X %d %08X %d %d\n", f, mem:read_u8(0x243800), mem:read_u8(0x243804), mem:read_u8(0x243805),
      mem:read_u8(0x243806), mem:read_u16(0xff8010), mem:read_u16(0xff8012), mem:read_u16(0xff8014), mem:read_u16(0xff8930), mem:read_u32(0xffb214),
      mem:read_u8(0xffb21d), mem:read_u8(0xffb218)))
    local p = {}
    for a = 0x310000, 0x3107fe, 2 do p[#p + 1] = string.pack(">I2", mem:read_u16(a)) end
    for a = 0x314000, 0x3147fe, 2 do p[#p + 1] = string.pack(">I2", mem:read_u16(a)) end
    ote_pal:write(table.concat(p))
    if ote_vd[t] then dump("vram_" .. t .. ".bin", 0x243800, 0x10800) end
  end
  if t > SPAN then ote_log:close(); ote_st:close(); ote_pal:close(); manager.machine:exit() end
end)
