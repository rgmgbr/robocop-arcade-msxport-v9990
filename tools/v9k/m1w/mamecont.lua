-- M1W (2026-12-03): the arcade's shutter at a continue (player_restart $3D78 calls shutter_close $2A1A, REA).
-- Run headless from an empty folder (the Makefile's MAMEENV and MAMEHEADLESS, with -seconds_to_run).
-- The coin at 200 and the start at 260 (tools/mamestart.lua's), RoboCop's energy zeroed at 860, 920 and 980 (his
-- death), then a coin at CONT_COIN and the start 40 frames later inside CONTINUE?'s count; a snapshot every frame
-- from SNAP_AT for SNAP_SPAN frames; cont.txt: the frames of each sound command and of each change of the mode
-- ($FF8000) and the map ($FFB218).
local mem = manager.machine.devices[":maincpu"].spaces["program"]
local ports = manager.machine.ioport.ports
local function field(substrings)
  for _, port in pairs(ports) do
    for name, f in pairs(port.fields) do
      local ok = true
      for _, s in ipairs(substrings) do
        if not name:find(s, 1, true) then ok = false; break end
      end
      if ok then return f end
    end
  end
end
local coin = field({"Coin 1"})
local start = field({"1", "Start"})
local COIN_AT, START_AT = 200, 260
local CONT_COIN = tonumber(os.getenv("CONT_COIN") or "1300")
local SNAP_AT = tonumber(os.getenv("SNAP_AT") or "1330")
local SNAP_SPAN = tonumber(os.getenv("SNAP_SPAN") or "200")
local log = assert(io.open("cont.txt", "w"))
local frame = 0
mamecont_tap = mem:install_write_tap(0x30c014, 0x30c015, "snd", function(offset, data, mask)
  log:write(string.format("%d sound %02x\n", frame, data & 0xff))
end)
local last_mode, last_stage = -1, -1
mamecont_sub = emu.add_machine_frame_notifier(function()
  frame = frame + 1
  if frame == COIN_AT or frame == CONT_COIN then coin:set_value(1) end
  if frame == COIN_AT + 4 or frame == CONT_COIN + 4 then coin:clear_value() end
  if frame == START_AT or frame == CONT_COIN + 40 then start:set_value(1) end
  if frame == START_AT + 4 or frame == CONT_COIN + 44 then start:clear_value() end
  if frame == 860 or frame == 920 or frame == 980 then mem:write_u8(0xffb242, 0) end
  local mode = mem:read_u8(0xff8000)
  local stage = mem:read_u8(0xffb218)
  if mode ~= last_mode or stage ~= last_stage then
    log:write(string.format("%d mode %02x stage %02x\n", frame, mode, stage))
    last_mode, last_stage = mode, stage
  end
  if frame >= SNAP_AT and frame < SNAP_AT + SNAP_SPAN then manager.machine.video:snapshot() end
  if frame >= SNAP_AT + SNAP_SPAN then
    log:close()
    manager.machine:exit()
  end
end)
