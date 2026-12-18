-- tools/v9k/jy1/jyext.lua: what jy1's captures of map 4 add to tools/v9k/mamev9k.lua's (2026-12-18).
--
-- tools/mamewalk_map4.lua loads it (M4_EXT, its path) and calls its tick(s) after every logic tick. It writes, in the
-- run's folder:
-- - jy_own.txt: after every logic tick "T tick n0,n1,...,n9 owners": the entries each of sprites_build's ten lists
--   ($187A: the solids, lists 1, 2, 3, 5, the lifts, RoboCop, the projectiles, his shots, list 4) gave the sprite
--   RAM that tick (read as sprites_build clears each count: $1836), then one owner a run of entries, in the sprite
--   RAM's order, "code*count": oN the object of slot N, pN an enemy projectile, hN his shot, cN a solid, r RoboCop,
--   l the lift, ? not known. The owner is the record whose address one of the 68000's registers holds when the
--   list's count is raised (a write tap on the ten counts).
-- - jy_pal.txt: every frame with writes to the palette RAM ($310000, $314000) "frame tick writes changed first last"
--   (the words written, the words whose value changed, the first and last word's number), and the priority register's
--   ($30C010) changes "P frame tick value".
-- - with M4_REC (or the pilot's jy.rec(true/false)): rec.txt, a line a frame while the recorder is on: "frame tick mode
--   state snap sounds": $FF8000, $FFB235 and $FFB234, the snapshot saved when the picture differs from the last one saved
--   (rec/fNNNNNN.png, = none), the sound commands sent since the last frame's line; and rec_text.txt, the text
--   layer's cells that changed since the frame before: "frame row column word word ..." (hex), a line a run.
local mem = manager.machine.devices[":maincpu"].spaces["program"]
local cpu = manager.machine.devices[":maincpu"]
local scr = manager.machine.screens[":screen"]
JYX = {tick = -1, frame = 0, recording = false, last = nil, snd = {}}
local LISTS = {}
for k = 0, 9 do LISTS[k + 1] = mem:read_u32(0x187a + 4 * k) end
local f_own = assert(io.open("jy_own.txt", "w"))
local f_pal = assert(io.open("jy_pal.txt", "w"))
local f_rec, f_txt
local text_last = {}
local REGS = {"A0", "A1", "A2", "A3", "A4", "A5", "A6", "D0", "D1", "D2", "D3", "D4", "D5", "D6", "D7"}
local POOLS = {{0xff8fc8, 30, 0x48, "o"}, {0xff983c, 30, 0x28, "p"}, {0xffb286, 10, 0x10, "h"}, {0xffb3d6, 10, 0x16, "c"}}
local function owner(k)
  if k == 7 then return "r" end
  if k == 6 then return "l" end
  for _, r in ipairs(REGS) do
    local v = cpu.state[r].value & 0xffffff
    for _, p in ipairs(POOLS) do
      local rel = v - p[1]
      if rel >= 0 and rel < p[2] * p[3] and rel % p[3] == 0 then return p[4] .. (rel // p[3]) end
    end
  end
  return "?"
end
local runs = {}          -- by list: {owner, count} runs since its last clear
for k = 1, 10 do runs[k] = {} end
local done = {}          -- by list: the runs sprites_build took (the last build)
local function count_write(k, base)
  return function(offset, data, mask)
    if offset ~= base then return end
    local pc = cpu.state["PC"].value
    local old = mem:read_u16(base)
    if pc >= 0x1830 and pc <= 0x1848 then
      done[k] = runs[k]
      done[k].n = old
      runs[k] = {}
      return
    end
    if (mask & 0xffff) ~= 0xffff then return end
    if data > old then
      local w = owner(k)
      local r = runs[k]
      local l = r[#r]
      if l and l[1] == w then l[2] = l[2] + (data - old) else r[#r + 1] = {w, data - old} end
    elseif data == 0 then
      runs[k] = {}
    end
  end
end
JYX.taps = {}
for k = 1, 10 do
  local base = LISTS[k]
  JYX.taps[k] = mem:install_write_tap(base, base + 1, "jy_list" .. k, count_write(k, base))
end
-- the palette and the priority register
local pw = {n = 0, ch = 0, a = nil, b = nil}
local function pal_write(base, add)
  return function(offset, data, mask)
    local i = (offset - base) // 2 + add
    pw.n = pw.n + 1
    local old = mem:read_u16(offset)
    if ((old ~ data) & mask) ~= 0 then pw.ch = pw.ch + 1 end
    if not pw.a or i < pw.a then pw.a = i end
    if not pw.b or i > pw.b then pw.b = i end
  end
end
JYX.p1 = mem:install_write_tap(0x310000, 0x3107ff, "jy_pal", pal_write(0x310000, 0))
JYX.p2 = mem:install_write_tap(0x314000, 0x3147ff, "jy_palx", pal_write(0x314000, 1024))
local pri = -1
JYX.p3 = mem:install_write_tap(0x30c010, 0x30c011, "jy_pri", function(offset, data, mask)
  if data ~= pri then pri = data; f_pal:write(string.format("P %d %d %x\n", JYX.frame, JYX.tick, data)) end
end)
JYX.p4 = mem:install_write_tap(0x30c014, 0x30c015, "jy_snd", function(offset, data, mask)
  if JYX.recording then JYX.snd[#JYX.snd + 1] = string.format("%02x", data & 0xff) end
end)
function JYX.rec(on)
  if on and not f_rec then
    f_rec = assert(io.open("rec.txt", "w"))
    f_rec:write("# frame tick mode b235 b234 state snap sounds: a line a frame while the recorder is on; tick = the last logic tick's line\n")
  end
  if on and not f_txt then f_txt = assert(io.open("rec_text.txt", "w")) end
  if on ~= JYX.recording and f_rec then f_rec:write(on and "# on\n" or "# off\n") end
  JYX.recording = on
end
JYX.from, JYX.to = (os.getenv("M4_REC") or ""):match("(%d+)%-(%d+)")
JYX.from, JYX.to = tonumber(JYX.from or ""), tonumber(JYX.to or "")
JYX.sub = emu.add_machine_frame_notifier(function()
  JYX.frame = JYX.frame + 1
  if JYX.from and JYX.frame == JYX.from then JYX.rec(true) end
  if JYX.to and JYX.frame == JYX.to then JYX.rec(false) end
  if pw.n > 0 then
    f_pal:write(string.format("%d %d %d %d %d %d\n", JYX.frame, JYX.tick, pw.n, pw.ch, pw.a, pw.b))
    pw.n, pw.ch, pw.a, pw.b = 0, 0, nil, nil
  end
  if JYX.recording then
    local name = "="
    local pix = scr:pixels()
    if pix ~= JYX.last then
      JYX.last = pix
      name = string.format("f%06d", JYX.frame)
      scr:snapshot("rec/" .. name .. ".png")
    end
    f_rec:write(string.format("%d %d %02x %d %d %d %s %s\n", JYX.frame, JYX.tick, mem:read_u8(0xff8000), mem:read_u8(0xffb235),
      mem:read_u8(0xffb234), mem:read_u8(0xffb240), name, table.concat(JYX.snd, ",")))
    JYX.snd = {}
    for row = 0, 31 do
      local from, words
      for col = 0, 32 do
        local i = row * 32 + col
        local v = col < 32 and mem:read_u16(0x244000 + 2 * i)
        if v and v ~= text_last[i] then
          text_last[i] = v
          if not from then from, words = col, {} end
          words[#words + 1] = string.format("%04x", v)
        elseif from then
          f_txt:write(string.format("%d %d %d %s\n", JYX.frame, row, from, table.concat(words, " ")))
          from = nil
        end
      end
    end
  end
end)
function JYX.after(s)
  JYX.tick = s.tick
  local n, own = {}, {}
  for k = 1, 10 do
    local d = done[k]
    n[k] = d and d.n or 0
    if d then for _, r in ipairs(d) do own[#own + 1] = r[1] .. "*" .. r[2] end end
  end
  f_own:write(string.format("T %d %s %s\n", s.tick, table.concat(n, ","), table.concat(own, " ")))
  done = {}
end
function JYX.flush()
  f_own:flush(); f_pal:flush()
  if f_rec then f_rec:flush() f_txt:flush() end
end
return JYX
