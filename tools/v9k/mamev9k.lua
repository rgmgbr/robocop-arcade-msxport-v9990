-- tools/v9k/mamev9k.lua: K3a's capture of map 1 for the V9990 converters and previews (2026-11-30).
--
-- A MAMEWALK_PILOT wrapper (tools/mamewalk.lua loads it with loadfile): the keys come from the inner pilot
-- (V9K_INNER, default map 1's tools/mamewalk_map1.lua); beside them it writes, in the run's folder:
-- - v9k_sprites.txt: after every logic tick (the list the tick built at $FFC000, which its snapshot shows),
--   "T tick cam_x cam_y" then each drawn MXC06 entry as "w0:w2:code[,code...]" (a wide entry takes the codes of
--   the entries after it: MAME's deco_mxc06 draw_sprites);
-- - v9k_scroll.txt: every frame "frame tick fx fy bx by": the front (BAC06 #1, $246010) and back (BAC06 #2,
--   $24C010) layers' scroll registers as the game last wrote them (write taps);
-- - v9k_pal_TTTTT.bin / v9k_palx_TTTTT.bin: the palette RAM ($310000, $314000; 1024 big-endian words each, as
--   tools/levelmap.py's palette() reads them) at ticks 40, then every 400; v9k_text_TTTTT.bin (the text layer's RAM,
--   $244000, 8 KiB) at tick 40 and every 20 ticks (K3b: the HUD's content beside each snapshot).
-- The taps and the notifier live in globals (a local subscription is garbage-collected: CLAUDE.md).
local inner = assert(loadfile(os.getenv("V9K_INNER") or "tools/mamewalk_map1.lua"))()
local space = manager.machine.devices[":maincpu"].spaces["program"]
local f_spr = assert(io.open("v9k_sprites.txt", "w"))
local f_scr = assert(io.open("v9k_scroll.txt", "w"))
f_scr:write("# frame tick fx fy bx by (the scroll registers as last written; tick = the last logic tick's line)\n")
V9K = { fx = -1, fy = -1, bx = -1, by = -1, tick = -1, frame = 0 }
V9K_TAP_F = space:install_write_tap(0x246010, 0x246013, "v9k_front", function(offset, data, mask)
  if offset == 0x246010 then V9K.fx = data elseif offset == 0x246012 then V9K.fy = data end
end)
V9K_TAP_B = space:install_write_tap(0x24c010, 0x24c013, "v9k_back", function(offset, data, mask)
  if offset == 0x24c010 then V9K.bx = data elseif offset == 0x24c012 then V9K.by = data end
end)
V9K_FRAME = emu.add_machine_frame_notifier(function()
  V9K.frame = V9K.frame + 1
  f_scr:write(string.format("%d %d %d %d %d %d\n", V9K.frame, V9K.tick, V9K.fx, V9K.fy, V9K.bx, V9K.by))
end)

local function dump_words(name, base, n)
  local f = assert(io.open(name, "wb"))
  local t = {}
  for i = 0, n - 1 do
    local w = space:read_u16(base + 2 * i)
    t[#t + 1] = string.char(w >> 8, w & 0xff)
  end
  f:write(table.concat(t))
  f:close()
end

return function(s, mem)
  V9K.tick = s.tick
  local parts = {}
  local offs = 0
  while offs < 0x400 do
    local w0 = space:read_u16(0xffc000 + 2 * offs)
    if (w0 & 0x8000) == 0 then
      offs = offs + 4
    else
      local w2 = space:read_u16(0xffc004 + 2 * offs)
      local w = 1 << ((w0 & 0x0600) >> 9)
      local codes = {}
      for x = 1, w do
        if offs >= 0x400 then break end
        codes[#codes + 1] = string.format("%x", space:read_u16(0xffc002 + 2 * offs))
        offs = offs + 4
      end
      parts[#parts + 1] = string.format("%x:%x:%s", w0, w2, table.concat(codes, ","))
    end
  end
  f_spr:write(string.format("T %d %d %d %s\n", s.tick, s.cam_x, s.cam_y, table.concat(parts, " ")))
  if s.tick == 40 or s.tick % 400 == 0 then
    dump_words(string.format("v9k_pal_%05d.bin", s.tick), 0x310000, 1024)
    dump_words(string.format("v9k_palx_%05d.bin", s.tick), 0x314000, 1024)
  end
  if s.tick == 40 or s.tick % 20 == 0 then
    dump_words(string.format("v9k_text_%05d.bin", s.tick), 0x244000, 4096)
  end
  local keys = inner(s, mem)
  if keys == "END" then f_spr:flush(); f_scr:flush() end
  return keys
end
