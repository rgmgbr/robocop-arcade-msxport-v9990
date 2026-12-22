-- (r6, 2026-12-22) The shooting range as a player meets it the second time (round 6) after a perfect first one: his maximum of
-- energy at 60 from the start, and every target counted as hit at the end, so that the maximum goes to 80. The range's code reads no
-- round byte (docs/dossiers/F9F13_bonus2_ending.md section 2), so tools/mamebonus.lua's forced first round serves; it writes
-- bonus.txt and the pictures. Three pokes: $FFB243 (the maximum) and $FFB242 (the energy) while the range sets itself up, and
-- $FFB4CC (the hits) = $FFB4CE (the targets presented) at the frame before the percent is taken (state 2, sub-state 1).
-- Run by `make -f Makefile -f tools/v9k/r6.mk r6cap R6OUT=<folder>`.
local mem = manager.machine.devices[":maincpu"].spaces["program"]
dofile(os.getenv("R6LUA"))
local energy = tonumber(os.getenv("R6ENERGY") or "24")
max80_sub = emu.add_machine_frame_notifier(function()
  if (mem:read_u8(0xff8000) & 0x10) == 0 then return end
  local st, sub = mem:read_u16(0xffb4c0), mem:read_u16(0xffb4c2)
  if st == 0 and mem:read_u8(0xffb243) ~= 60 then
    mem:write_u8(0xffb243, 60)
    mem:write_u8(0xffb242, energy)
  elseif st == 2 and sub == 1 then
    mem:write_u16(0xffb4cc, mem:read_u16(0xffb4ce))
  end
end)
