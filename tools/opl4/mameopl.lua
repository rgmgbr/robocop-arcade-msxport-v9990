-- The arcade's sound chips at work for the OPL4 study (docs/OPL4_STUDY.md), from tools/mamesound.lua:
-- the 68000's own commands are blocked (the latch gets $50, which the sound CPU's NMI ignores) and the
-- script sends its list's commands itself, each after $01 (all sounds off) and half a second of
-- silence. Every write of the sound CPU to the YM2203 ($0800/$0801), the YM3812 ($1000/$1001) and the
-- OKI ($3800) is logged with MAME's time, the IRQ it falls in and the sequencer's tick.
-- The IRQ: the driver's handler re-arms the YM3812's timer 1 first (register 4 = $80), then adds the
-- tempo ($04:$03) to the accumulator ($02:$01); a carry is a sequencer tick ($8342). Counted here at
-- each re-arm, before the handler adds (tools/mamesound.lua's rule). The timer writes (registers 2
-- and 4) are counted, not logged.
-- MAMEOPL_LIST: "cmd:seconds,..." (hex command, decimal seconds); "+cmd:seconds" sends the command
-- right after the previous one's time, without the $01 and the silence (S1a: the fades $C2-$DE over a
-- playing tune, as task_01 sends them).
-- MAMEOPL_MUTE (S1d): "opl" or "opn" silences that chip in MAME's output (its TL writes raised to the
-- maximum on their way, the log keeps the written values): each chip's part alone in the arcade's mix.
-- Lines: time irq tick carry chip offset data, carry 1 when the write's IRQ is a tick's (its re-arm
-- carried), 0 in another IRQ or in the NMI; "cmd" lines: time irq tick 0 cmd 0 command.
local list = os.getenv("MAMEOPL_LIST") or "33:10"
local mute = os.getenv("MAMEOPL_MUTE") or ""
local mem = manager.machine.devices[":maincpu"].spaces["program"]
local amem = manager.machine.devices[":audiocpu"].spaces["program"]
local log = assert(io.open("opl.txt", "w"))
log:write("# time irq tick carry chip offset data (opn = YM2203, opl = YM3812, oki = MSM6295, cmd = sent)\n")

local steps = {}
for item in string.gmatch(list, "[^,]+") do
  local plus, c, s = string.match(item, "^(%+?)(%x+):([%d.]+)$")
  steps[#steps + 1] = {cmd = tonumber(c, 16), secs = tonumber(s), chain = (plus == "+")}
end

local inject = false
local irq, ticks, carry_irq = 0, 0, -1
local reg = {opn = 0, opl = 0}
mameopl_taps = {}
mameopl_taps[1] = mem:install_write_tap(0x30c014, 0x30c015, "opl_block", function(offset, data, mask)
  if inject or (mask & 0x00ff) == 0 then return end
  return (data & 0xff00) | 0x50
end)
local function line(name, off, data)
  log:write(string.format("%.6f %d %d %d %s %x %02x\n", manager.machine.time:as_double(), irq, ticks,
    (irq == carry_irq) and 1 or 0, name, off, data & 0xff))
end
local function tap(from, to, name)
  mameopl_taps[#mameopl_taps + 1] = amem:install_write_tap(from, to, "opl_" .. name,
    function(offset, data, mask)
      local off = offset - from
      if name ~= "oki" then
        if off == 0 then
          reg[name] = data & 0xff
        elseif name == "opl" and reg.opl == 4 and (data & 0xff) == 0x80 then
          irq = irq + 1
          local acc = amem:read_u8(0x01) | (amem:read_u8(0x02) << 8)
          local tempo = amem:read_u8(0x03) | (amem:read_u8(0x04) << 8)
          if acc + tempo > 0xffff then
            ticks = ticks + 1
            carry_irq = irq
          end
          return
        elseif name == "opl" and (reg.opl == 2 or reg.opl == 4) then
          return
        end
      end
      line(name, off, data)
      if off == 1 and name == mute then
        local r = reg[name]
        if name == "opl" and r >= 0x40 and r <= 0x55 then return data | 0x3f end
        if name == "opn" and r >= 0x40 and r <= 0x4e then return data | 0x7f end
      end
    end)
end
tap(0x0800, 0x0801, "opn")
tap(0x1000, 0x1001, "opl")
tap(0x3800, 0x3800, "oki")

local function send(cmd)
  log:write(string.format("%.6f %d %d 0 cmd 0 %02x\n", manager.machine.time:as_double(), irq, ticks, cmd))
  inject = true
  mem:write_u16(0x30c014, cmd)
  inject = false
end

local k, phase, due = 0, 0, 3.0       -- (3 s for the boot: the sound CPU's init)
mameopl_frame = emu.add_machine_frame_notifier(function()
  local now = manager.machine.time:as_double()
  if now < due then return end
  if phase == 0 then
    k = k + 1
    if k > #steps then
      log:close()
      manager.machine:exit()
      return
    end
    if steps[k].chain then
      send(steps[k].cmd)
      due = now + steps[k].secs
      return
    end
    send(0x01)
    phase, due = 1, now + 0.5
  else
    send(steps[k].cmd)
    phase, due = 0, now + steps[k].secs
  end
end)
