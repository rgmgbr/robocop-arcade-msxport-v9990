#!/bin/bash
# tools/v9k/ym4/mame_ym4.sh (YM4, 2026-12-05): the arcade's sound in MAME 0.289, headless as the Makefile runs it
# (MAMEENV, MAMEHEADLESS), three runs in parallel, each capped (-seconds_to_run, and a wall-clock alarm):
#   mix   = `make audio`'s walk (tools/mameplayer.lua OBJS=1 LOW=1: a coin, START, the story, the street, the ED-209)
#           with -wavwrite, MAMEPLAYER_SOUND=1 (sound.txt: the commands and the chips' writes with their times);
#   fx    = the same walk with MAMEPLAYER_MUTE=fx: the YM2203 and the OKI silenced by write taps, the YM3812 alone;
#   tunes = tools/mamesound.lua: the story's $32, the street's $33 and the ED-209's $38, each alone after $01.
# Usage: mame_ym4.sh CLONE OUTDIR
CL="$1"; OUT="$2"
H="-noreadconfig -video none -sound none -keyboardprovider none -mouseprovider none -joystickprovider none -uifontprovider none -skip_gameinfo"
run() { # name secs env... -- script
  local n="$1" s="$2"; shift 2; local d="$OUT/$n"; rm -rf "${d:?}"; mkdir -p "$d"
  ( cd "$d" && env SDL_VIDEO_DRIVER=dummy SDL_AUDIO_DRIVER=dummy "$@" perl -e 'alarm shift; exec @ARGV' 900 \
      mame $H -rompath "$CL/arcade" -nothrottle -wavwrite out.wav -seconds_to_run "$s" \
      -autoboot_script "$CL/tools/$LUA" robocop > run.log 2>&1; echo "exit $?" >> run.log ) &
}
LUA=mameplayer.lua run mix 400 MAMEPLAYER_OBJS=1 MAMEPLAYER_LOW=1 MAMEPLAYER_SOUND=1
LUA=mameplayer.lua run fx 400 MAMEPLAYER_OBJS=1 MAMEPLAYER_LOW=1 MAMEPLAYER_MUTE=fx
LUA=mamesound.lua run tunes 240 MAMESOUND_LIST=32:30,33:60,38:60
wait
