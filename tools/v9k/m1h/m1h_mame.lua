-- M1H: the play's restart after each opening (the round's start, a continue) in MAME. M1W's mamecont.lua (the coin, the
-- start, the death, the continue, cont.txt's sounds) plus a line a frame from 250 in restart.txt: the writes that frame to
-- the shutter's row table ($FF8098-$FF8297, shutter_close's and shutter_open's), to read_inputs' words ($FF8DD0-1: a
-- pass), to the first 8 object entries ($FF8FC8, $48 bytes each: task_19's tick), stage_tune's step ($FF9D08), $FFB25E.
dofile("/private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/v9k/m1c/tools/v9k/m1w/mamecont.lua")
local m = manager.machine.devices[":maincpu"].spaces["program"]
local out = assert(io.open("restart.txt", "w"))
local rows, pass, objs, f = 0, 0, 0, 0
m1h_t1 = m:install_write_tap(0xff8098, 0xff8297, "m1hrows", function(o, d, k) rows = rows + 1 end)
m1h_t2 = m:install_write_tap(0xff8dd0, 0xff8dd1, "m1hpass", function(o, d, k) pass = pass + 1 end)
m1h_t3 = m:install_write_tap(0xff8fc8, 0xff8fc8 + 0x48 * 8 - 1, "m1hobjs", function(o, d, k) objs = objs + 1 end)
m1h_sub = emu.add_machine_frame_notifier(function()
  f = f + 1
  if f >= 250 then
    out:write(string.format("%d r %d p %d o %d st %d x %d\n", f, rows, pass, objs, m:read_u8(0xff9d08), m:read_u16(0xffb25e)))
    out:flush()
  end
  rows, pass, objs = 0, 0, 0
end)
