#!/bin/sh
# tools/v9k/m2pf2/mkp.sh TAG DEST (m2pf2, 2026-12-13; m2pf's mkp.sh): a lane's build folder from the clone's build/rom,
# so that a later build in the clone never changes the files a running lane reads (the far24g labels and the vq_ links
# as tools/v9k/m2c/m2c_pilot.tcl needs them).
set -e
cd "$(dirname "$0")/../../.."
mkdir -p "$2"
cp build/rom/game_v9k_test$1.* "$2"/
[ -f "$2/game_v9k_test$1.far24g.labels" ] || cp build/rom/game_v9k_test44.far24g.labels "$2/game_v9k_test$1.far24g.labels"
rm -rf "$2/vq_game_v9k_test$1"; mkdir "$2/vq_game_v9k_test$1"
ln -s ../game_v9k_test$1.far2.labels "$2/vq_game_v9k_test$1/game_v9k.far2.labels"
ln -s ../game_v9k_test$1.labels "$2/vq_game_v9k_test$1/game_v9k.labels"
shasum -a 256 "$2/game_v9k_test$1.rom"
