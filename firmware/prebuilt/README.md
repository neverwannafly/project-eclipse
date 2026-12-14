# Prebuilt firmware (built locally, NOT tested on hardware)

These UF2 files were compiled on 2026-12-14 from `../zmk-config` with
`../scripts/docker_build.sh` (Docker image `zmkfirmware/zmk-build-arm:stable`,
ZMK v0.3 = commit edf5c0814fd3, board `nice_nano_v2`). They are the same files
GitHub Actions makes from this config. The Corne halves were rebuilt on 2026-12-14
with RGB lights enabled (27 LEDs per half, ADJ-layer RGB keys); the breadboard and
settings_reset files did not change (identical hashes). Nobody has flashed them onto a real board yet.

| File | Flash onto |
|---|---|
| `eclipse_breadboard.uf2` | Stage 1: the single nRF52840 board on the breadboard |
| `eclipse_corne_left.uf2` | left Corne half (central, ZMK Studio enabled) |
| `eclipse_corne_right.uf2` | right Corne half |
| `settings_reset.uf2` | either half, to wipe Bluetooth pairings |

Check a download: `shasum -a 256 -c SHA256SUMS`.
If you change the keymap, build new files with GitHub Actions (see `../zmk-config/README.md`).
