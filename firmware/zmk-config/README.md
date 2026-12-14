# Project Eclipse 42 — ZMK firmware config

This folder is a complete **ZMK user config**. You put it on GitHub, GitHub builds
the firmware for you (no tools to install on your Mac), and you drag the result
onto the keyboard.

- **ZMK** = the open-source keyboard firmware that runs on the nRF52840 boards.
- **Firmware file (.uf2)** = the program you copy onto a board. One for each half.
- **Central / peripheral** = the left half (central) talks to your Mac; the right
  half (peripheral) only talks to the left half.

Pinned version: **ZMK v0.3** (`config/west.yml`) with board **`nice_nano_v2`**
(your "Pro Micro nRF52840 / nice!nano v2 compatible" clone).

## What is in here

| Path | What it is |
|---|---|
| `build.yaml` | list of firmware files to build (left, right, settings_reset, breadboard pad) |
| `config/west.yml` | which ZMK version to use (v0.3) |
| `config/corne.keymap` | the 4-layer keymap (base / lower / raise / adjust) + the RGB chain length (27 per half) |
| `config/corne.conf` | settings for both halves (OLED, RGB lights, sleep, Bluetooth power, debounce) |
| `config/corne_left.conf`, `corne_right.conf` | per-half options (flip / invert the OLED picture) |
| `config/eclipse_bb.*` | keymap + settings for the Stage-1 breadboard pad |
| `boards/shields/eclipse_bb/` | the breadboard pad "shield" (pin map in `eclipse_bb.overlay`) |
| `src/` + `CMakeLists.txt` + `Kconfig` + `zephyr/module.yml` | the animated OLED status screen (rocket / planet) |
| `src/art/*.c` | generated animation frames — made by `firmware/animations/png2c.py`, don't edit |
| `scripts/check_keymap.py` | counts keys per layer (42 for the Corne) — run it after editing the keymap |
| `.github/workflows/build.yml` | tells GitHub Actions to build with ZMK's official v0.3 workflow |

## Step 1 — put this folder on GitHub (once)

1. Make a free account at <https://github.com> if you don't have one.
2. Click **+** (top right) → **New repository**. Name: `zmk-config`. Public is fine
   (no secrets in here). Do **not** add a README. Click **Create repository**.
3. On your Mac, open **Terminal** and run (replace `YOUR-NAME`):
   ```sh
   cd path/to/project-eclipse/firmware/zmk-config
   git init
   git add .
   git commit -m "Project Eclipse firmware"
   git branch -M main
   git remote add origin https://github.com/YOUR-NAME/zmk-config.git
   git push -u origin main
   ```
   *What you should see:* the files appear on your repository's web page.

## Step 2 — let GitHub build the firmware

1. On the repository page click the **Actions** tab. If asked, click
   **"I understand my workflows, go ahead and enable them"**.
2. A run called **Build ZMK firmware** starts by itself after every push. (To start one
   by hand: Actions → Build ZMK firmware → **Run workflow**.)
3. Wait ~5–10 minutes until it has a **green tick**.
4. Click the run, scroll to **Artifacts**, download **firmware** (a .zip).
5. Unzip it. *What you should see:*
   ```
   eclipse_corne_left.uf2
   eclipse_corne_right.uf2
   settings_reset.uf2
   eclipse_breadboard.uf2
   ```

**If it doesn't work:** a red ✗ means the build failed. Click it, open the failed
step (usually *West Build*), and read the first `error:` line. The most common cause
is a typo in `corne.keymap` — run `python3 scripts/check_keymap.py` on your Mac first.

## Step 3 — flash a half (double-tap reset)

Do this for each half, with **only that half** plugged into your Mac by USB-C.

1. Plug the half in.
2. **Double-tap reset**: quickly press the reset button twice (or touch the **RST**
   and **GND** pins together twice with tweezers if your board has no button).
   You can also hold LOWER + RAISE and press **BOOT** (see the cheat sheet) once
   ZMK is already running.
3. *What you should see:* a USB drive named **NICENANO** (some clones: a similar
   name) appears in Finder.
4. Drag the matching file onto it:
   - left half → `eclipse_corne_left.uf2`
   - right half → `eclipse_corne_right.uf2`
5. The drive disappears by itself after a few seconds — that is success.
   macOS may say *"Disk Not Ejected Properly"*: ignore it.

Flash **both** halves. The very first time, flash `settings_reset.uf2` to both
halves first, then the normal files (see Step 5).

## Step 4 — pair with your Mac

1. Power on both halves (slide switches on, or USB).
2. Wait ~5 s: the halves find each other. The right OLED's bottom word changes
   from **WAIT** to **LINK**.
3. Mac: **System Settings → Bluetooth**. **Corne** appears under *Nearby Devices*
   → click **Connect**.
4. *What you should see:* Corne shows **Connected**; typing on both halves works.
   If macOS shows the *Keyboard Setup Assistant*, follow it (press the key right of
   left Shift, then the key left of right Shift, choose **ANSI**).

**USB instead of Bluetooth:** plug the left half into the Mac. If both USB and
Bluetooth are available, ZMK prefers USB. Adjust layer: **USB** / **BLE** / **OUT**
(toggle) choose explicitly.

## Step 5 — re-pairing / when halves won't talk (settings_reset)

Use this when the halves stop connecting to each other, after swapping a
controller, or when the Mac refuses to reconnect.

1. Mac: System Settings → Bluetooth → Corne → **(i)** → **Forget This Device**.
2. Flash **`settings_reset.uf2`** to the **left** half, then to the **right** half
   (double-tap reset, drag, as in Step 3). This erases the saved pairings.
3. Flash the normal `eclipse_corne_left.uf2` and `eclipse_corne_right.uf2` again.
4. Turn both halves off and on **at the same time**, then pair again (Step 4).

To forget just one computer instead: Adjust layer → select its profile (BT0–BT4)
→ press **BTCLR** → pair again.

## Layer cheat sheet

Hold **LOWER** (left thumb, middle) or **RAISE** (right thumb, middle).
Hold **both** to reach **ADJ**. The left OLED shows the active layer name.

**BASE**
```
 TAB   Q    W    E    R    T        Y    U    I    O    P   BSPC
 CTRL  A    S    D    F    G        H    J    K    L    ;    '
 SHIFT Z    X    C    V    B        N    M    ,    .    /   ESC
               CMD LOWER SPACE    ENTER RAISE OPT
```
**LOWER** — numbers on top, their shifted symbol right below
```
  `    1    2    3    4    5        6    7    8    9    0   BSPC
 CTRL  !    @    #    $    %        ^    &    *    (    )    |
 SHIFT ~    _    +    -    =        {    }    [    ]    \   DEL
```
Brackets: **{ }** on **N / M**, **[ ]** on **, / .**, **( )** on **L / ;**.

**RAISE** — arrows on H J K L
```
 TAB   F1   F2   F3   F4   F5      PREV VOL- VOL+ NEXT PLAY BSPC
 CTRL  F6   F7   F8   F9   F10     LEFT DOWN  UP  RIGHT BRI- BRI+
 SHIFT F11  F12  ---  SCRN LOCK    HOME PGDN PGUP END  MUTE ESC
```
SCRN = ⌘⇧4 (screenshot an area), LOCK = ⌃⌘Q (lock screen).

**ADJ** (LOWER + RAISE)
```
 BOOT  BT0  BT1  BT2  BT3    BT4      USB  BLE  OUT  SPD- SPD+ BOOT
 RESET BTCLR ---  --- VCCOFF VCCON     RGB  EFF+ HUE+ SAT+ BRI+ RESET
  ---  BTALL ---  ---  ---  STUDIO     ---  EFF- HUE- SAT- BRI-  ---
```
- **BT0–BT4**: Bluetooth profile 1–5 (one per device). **BTCLR**: forget the
  current profile's pairing. **BTALL**: forget all of them.
- **BOOT** / **RESET** work on the half you press them on (hence one per side).
- **STUDIO**: unlock [ZMK Studio](https://zmk.studio) to remap keys in the browser
  (left half connected by USB; Chrome/Edge).
- **RGB** turns the lights on/off. **EFF+/EFF-** cycle effects (solid, breathe,
  spectrum, swirl), **SPD-/SPD+** set the animation speed, **HUE+/-** the colour,
  **SAT+/-** how strong the colour is, **BRI+/-** brightness. Both halves change
  together. Changes are saved about a minute later.
- **VCC OFF / VCC ON** cut / restore the 3.3 V pin. That pin feeds the LEDs **and**
  the OLED, so VCC OFF darkens both and stops the LEDs' standby drain (battery
  saver). After VCC ON, press **RESET** on each half to wake the OLED. The setting
  is saved, so a dark keyboard after a restart usually means VCC is still OFF.

## RGB lights

- `config/corne.conf`: `CONFIG_ZMK_RGB_UNDERGLOW=y`, brightness capped at 40 %
  (`BRT_MAX=40`), start at 10 % real (`BRT_START=25` of the cap), sky blue
  (`HUE_START=200`), solid effect, lights off after 60 s idle (`AUTO_OFF_IDLE`).
- `CONFIG_ZMK_RGB_UNDERGLOW_EXT_POWER=n` on purpose: with ZMK's default (`y`),
  turning the lights off also cuts VCC, and the OLED stays blank until a reset
  (ZMK issue #674). Trade-off: while VCC is on, the 27 LEDs draw standby current
  even when dark (roughly 0.5–1 mA each, datasheet-class figure, not measured).
- The chain length is set at the bottom of `config/corne.keymap`
  (`&led_strip { chain-length = <27>; };`). The data pin (Pro Micro pin 1 / P0.06)
  comes from ZMK's own `corne` + `nice_nano_v2` overlay.
- If only the first 10 LEDs light, the chain-length stanza is missing.

## The OLED animation

- Left half: rocket with flickering flame and rushing stars; top = battery %,
  bottom = layer name (BASE / LOWER / RAISE / ADJ).
- Right half: ringed planet with orbiting moon; top = battery %, bottom = **LINK**
  (connected to the left half) or **WAIT**.
- 8 frames per second. After 60 s without typing the OLED switches off and the
  animation pauses; it resumes on the next key press.
- Upside down on one half? Uncomment `CONFIG_ECLIPSE_OLED_FLIP=y` in that half's
  `config/corne_left.conf` or `config/corne_right.conf`, push, reflash that half.
- Looks like a photo negative (bright background)? Uncomment
  `CONFIG_ECLIPSE_OLED_INVERT=y` the same way.

## Breadboard pad (Stage 1, before buying PCBs)

`eclipse_breadboard.uf2` turns ONE controller on a breadboard into a 6-key pad
with the same OLED animation. Wiring, using the board's printed pin names:

| Pro Micro pin | nRF pin | Connect to |
|---|---|---|
| D4 | P0.22 | **Row 0**: stripe end of the diodes of keys 1, 2, 3 |
| D5 | P0.24 | **Row 1**: stripe end of the diodes of keys 4, 5, 6 |
| D21 (A3) | P0.31 | **Col 0**: one leg of keys 1 and 4 |
| D20 (A2) | P0.29 | **Col 1**: one leg of keys 2 and 5 |
| D19 (A1) | P0.02 | **Col 2**: one leg of keys 3 and 6 |
| D2 (SDA) | P0.17 | OLED SDA |
| D3 (SCL) | P0.20 | OLED SCL |
| VCC (3.3 V) | — | OLED VCC (**not** RAW/B+) |
| GND | — | OLED GND |

Each key: **column → button → diode → row**, diode stripe toward the row (same as
the Arduino matrix sketch and the Corne PCB). Keys: 1=`a` 2=`b` 3=`c` 4=Enter
5=hold for FN 6=Backspace. FN layer: 1=BT profile 1, 2=forget pairing,
3=USB/BLE toggle, 4=BOOTLOADER, 6=restart. It shows up on the Mac as
**Eclipse BB**.

These are the same pins as the Corne left half's rows 0–1 and columns 0–2.

## Upgrading ZMK later

Change `revision: v0.3` in `config/west.yml` **and** `@v0.3` in
`.github/workflows/build.yml` to the same new tag. From v0.4 (Zephyr 4.1) the board
is called `nice_nano//zmk` — see the comment in `build.yaml`.
