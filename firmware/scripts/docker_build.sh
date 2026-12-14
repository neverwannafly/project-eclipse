#!/bin/sh
# Build all firmware locally in Docker, exactly like GitHub Actions does
# (same image: zmkfirmware/zmk-build-arm:stable, same ZMK v0.3 from config/west.yml).
# Needs Docker Desktop running. First run downloads ~2 GB into a Docker volume.
#   sh firmware/scripts/docker_build.sh            -> UF2 files in firmware/prebuilt/
set -e
FW="$(cd "$(dirname "$0")/.." && pwd)"
IMG=zmkfirmware/zmk-build-arm:stable
VOL=eclipse-zmk-ws
docker volume create "$VOL" >/dev/null
docker run --rm -v "$VOL":/ws -v "$FW/zmk-config":/cfg:ro -v "$FW/prebuilt":/out "$IMG" sh -ec '
  cd /ws
  rm -rf config && mkdir config && cp -R /cfg/config/* config/
  [ -d .west ] || west init -l config
  west update --fetch-opt=--filter=tree:0
  west zephyr-export
  b() { name=$1; shield=$2; shift 2
        west build -p -s zmk/app -d build/$name -b nice_nano_v2 "$@" -DZMK_CONFIG=/ws/config -DSHIELD=$shield -DZMK_EXTRA_MODULES=/cfg
        cp build/$name/zephyr/zmk.uf2 /out/$name.uf2; }
  b eclipse_corne_left  corne_left -S studio-rpc-usb-uart -- -DCONFIG_ZMK_STUDIO=y
  b eclipse_corne_right corne_right --
  b settings_reset      settings_reset --
  b eclipse_breadboard  eclipse_bb --
'
( cd "$FW/prebuilt" && shasum -a 256 *.uf2 > SHA256SUMS && cat SHA256SUMS )
