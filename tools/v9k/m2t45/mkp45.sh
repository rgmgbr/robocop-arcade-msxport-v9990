#!/bin/sh
# tools/v9k/m2t45/mkp45.sh SRC_ROM_DIR NAME DEST (m2t45, 2026-12-14; m2y's mkp.sh): a lane's build folder from a build's
# rom folder (SRC_ROM_DIR/game_v9k_NAME.*), so that a later build never changes the files a running lane reads; the
# far24g labels and the vq_ links as tools/v9k/m2c/m2c_pilot.tcl needs them (the far24g file from W/m2t45's build/rom).
set -e
cd "$(dirname "$0")/../../.."
mkdir -p "$3"
cp "$1"/game_v9k_$2.* "$3"/
[ -f "$3/game_v9k_$2.far24g.labels" ] || cp build/rom/game_v9k_test44.far24g.labels "$3/game_v9k_$2.far24g.labels"
rm -rf "$3/vq_game_v9k_$2"; mkdir "$3/vq_game_v9k_$2"
ln -s ../game_v9k_$2.far2.labels "$3/vq_game_v9k_$2/game_v9k.far2.labels"
ln -s ../game_v9k_$2.labels "$3/vq_game_v9k_$2/game_v9k.labels"
shasum -a 256 "$3/game_v9k_$2.rom"
