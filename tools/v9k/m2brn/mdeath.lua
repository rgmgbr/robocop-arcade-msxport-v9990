-- tools/v9k/m2brn/mdeath.lua (m2brn, 2026-12-17): a MAMEWALK_PILOT for a street death on round 2 in MAME. He walks
-- right from tick 1 to MDEATH_AT (default 120), then stands; his energy ($FFB242) is written 0 at every tick from
-- MDEATH_AT until his state ($FFB240) or the dead flag ($FFB234) changes, then left alone. The set gives one life a
-- credit, so the death brings CONTINUE?; with tools/mamewalk.lua's MAMEWALK_CONT (a coin, then the start) the continue
-- shows the shutter's closing, its black and its opening, which MAMEWALK_CHANGES snaps frame by frame. m2brn's walk:
-- MAMEWALK_ROUND 2, MAMEWALK_TICKS 330, MAMEWALK_CHANGES 320, MAMEWALK_CONT 900 (the closing at frames 1028-1088, the
-- opening at 1104-1164).
local at = tonumber(os.getenv("MDEATH_AT") or "120")
local done, st0, dead0 = false, nil, nil
return function(s, mem)
  if s.tick < at then return "R" end
  if not done then
    if st0 == nil then st0, dead0 = s.state, s.dead end
    if s.state ~= st0 or s.dead ~= dead0 then done = true else mem:write_u8(0xffb242, 0) end
  end
  return "-"
end
