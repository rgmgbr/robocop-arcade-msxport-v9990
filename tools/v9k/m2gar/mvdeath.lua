-- tools/v9k/m2gar/mvdeath.lua (m2gar, 2026-12-17): a MAMEWALK_PILOT for a death in round 2's van fight in MAME, from a
-- walk that reaches the van (W/refs/r4f's keys: MAMEWALK_KEYS=@.../keys.txt with MAMEWALK_POKE=energy,clock, as r4f
-- ran). Its keys (nil: the timeline's) to MVDEATH_AT (default 1400, the van on since tick 1257), then his energy
-- ($FFB242) written 0 at every tick (after the walk's energy poke) until his state ($FFB240) or the dead flag ($FFB234)
-- changes, then no keys. With MAMEWALK_CONT (a coin, then the start) the continue shows the closing, its black and the
-- opening, which MAMEWALK_CHANGES snaps frame by frame (tools/v9k/m2brn/mdeath.lua's way, on the street).
local at = tonumber(os.getenv("MVDEATH_AT") or "1400")
local done, st0, dead0 = false, nil, nil
return function(s, mem)
  if s.tick < at then return nil end
  if not done then
    if st0 == nil then st0, dead0 = s.state, s.dead end
    if s.state ~= st0 or s.dead ~= dead0 then done = true else mem:write_u8(0xffb242, 0) end
  end
  return "-"
end
