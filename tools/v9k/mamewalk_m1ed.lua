-- tools/v9k/mamewalk_m1ed.lua (K4b, 2026-11-30): map 1's walk to ED-209, then a fight in which ED-209 smokes.
--
-- The inner pilot of tools/v9k/mamev9k.lua (V9K_INNER) for `make v9caped` (build/v9k/mame/m1ed): map 1's pilot
-- (tools/mamewalk_map1.lua; run with MAMEWALK_M1UP=0 the gunmen up high are left alone, as the port's runs leave
-- them) to the boss point; there RoboCop jumps and shoots at ED-209 (his straight shots pass under its boxes:
-- docs/ARCADE_ANALYSIS.md, ED-209's hits), facing it: a jump every 16 ticks, attack presses in the air. If ED-209
-- still has energy FALLBACK ticks after the boss point, its energy is set to 0 (printed: a fallback, not play).
-- The run ends 100 ticks after ED-209 has left (its retreat) or at the walk's tick limit.
local inner = assert(loadfile((os.getenv("V9K_PWD") or ".") .. "/tools/mamewalk_map1.lua"))()
local FALLBACK = tonumber(os.getenv("M1ED_FALLBACK") or "1800")
local boss_tick, seen, gone_tick, poked, zero_tick
return function(s, mem)
  if not boss_tick and s.boss_point ~= 0 then boss_tick = s.tick end
  if not boss_tick then return inner(s, mem) end
  local ed
  for _, o in ipairs(s.objs) do if o.type == 0x2c then ed = o end end
  if ed then
    seen = true
    if ed.energy == 0 and not zero_tick then
      zero_tick = s.tick
      print(string.format("m1ed: ED-209's energy 0 at tick %d (%d ticks after the boss point)%s", s.tick,
        s.tick - boss_tick, poked and " (the fallback)" or " (shot)"))
    end
    if ed.energy > 0 and s.tick >= boss_tick + FALLBACK and not poked then
      poked = true
      mem:write_u8(ed.base + 0x17, 0)
      print(string.format("m1ed: the fallback: ED-209's energy %d set to 0 at tick %d", ed.energy, s.tick))
    end
  elseif seen and not gone_tick then
    gone_tick = s.tick
    print(string.format("m1ed: ED-209 gone at tick %d", s.tick))
  end
  if gone_tick and s.tick >= gone_tick + 100 then return "END" end
  if s.state ~= 0 or not ed or ed.energy == 0 then return "-" end
  local left = ed.x + 0 < s.x
  local faces_left = s.aim >= 4
  if left ~= faces_left then return left and "L" or "R" end
  local ph = s.tick % 16
  if ph == 0 or ph == 1 then return "J" end
  if ph == 4 or ph == 5 or ph == 8 or ph == 9 then return "A" end
  return "-"
end
