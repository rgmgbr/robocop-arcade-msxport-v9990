-- M1G: M1W's tools/v9k/m1w/mamecont.lua plus the camera words ($FF8F7C x, $FF8F7E y) each frame from 700, into cam.txt
-- (a line when either changes, and every 30th frame).
dofile("/private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/v9k/m1c/tools/v9k/m1w/mamecont.lua")
local mem2 = manager.machine.devices[":maincpu"].spaces["program"]
local camlog = assert(io.open("cam.txt", "w"))
local f2, lx, ly = 0, -1, -1
mamecam_sub = emu.add_machine_frame_notifier(function()
  f2 = f2 + 1
  if f2 < 700 then return end
  local x, y = mem2:read_u16(0xFF8F7C), mem2:read_u16(0xFF8F7E)
  if x ~= lx or y ~= ly or f2 % 30 == 0 then camlog:write(string.format("%d cam %d %d\n", f2, x, y)); camlog:flush() end
  lx, ly = x, y
end)
