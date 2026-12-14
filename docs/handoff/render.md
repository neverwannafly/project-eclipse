# Render handoff - Eclipse 42 Rev B

Owner: render agent. Everything is in `render/`. Nothing in `cad/`, `firmware/` or `docs/SPEC.md` was changed.
How to open the demo, the controls and how to rebuild: `render/README.md`.

## Files produced

| Path | What |
|---|---|
| `render/demo/index.html` | **Interactive 3D demo, one self-contained file (~2.2 MB).** It works offline and opened straight from disk (`file://`, tested in headless Chrome). three.js, the model, the OLED frames and the keymap are inlined (an import map of `data:` URLs). |
| `render/demo/index-modules.html` | The same app. It loads `vendor/` and `assets/` by relative URL, so it needs `serve.sh`. |
| `render/demo/serve.sh` | `python3 -m http.server 8642` in `render/demo/`, for browsers that block `file://` modules |
| `render/demo/src/app.js`, `src/template.html` | Source. Built into the two pages by `render/tools/build.py` |
| `render/demo/vendor/three/` | three.js **r169** (MIT, LICENSE included): `three.module.js`, `three.module.min.js`, addons `OrbitControls.js`, `RoomEnvironment.js`, `BufferGeometryUtils.js`. Downloaded with curl from jsDelivr |
| `render/demo/assets/` | `assembly.glb/json` (copies of cad/out), `keys.json` (key labels, rotations, 4 keymap layers parsed from `corne.keymap`, case outline), `oled/rocket_{BASE,LOWER,RAISE,ADJ}.png` + `oled/planet_LINK.png` (24-frame sprite sheets with the firmware HUD) |
| `render/out/hero.png` | 1920x1080, 3/4 front view of both halves on a felt desk mat and a wooden desk (light) |
| `render/out/hero-dark.png` | 1920x1080, dark studio look, spotlight, OLEDs glowing |
| `render/out/top.png` | 1920x1080, straight top-down view of both halves, blank caps |
| `render/out/top-labels.png` | 1920x1080, the same view with BASE-layer legends on the caps |
| `render/out/exploded.png` | 1920x1080, exploded stack with callout labels (caps, frame + window, switches, plate, gaskets, OLED, controller, PCB + sockets, battery + switch, tray + feet) |
| `render/out/internals.png` | 1920x1080, frame, caps and acrylic hidden: switches, plate, gasket strips, controller + OLED |
| `render/out/oled-closeup.png` | 1920x1080, both OLED windows: rocket (BASE, 87 %) and planet (LINK, 92 %), dark look |
| `render/out/oled-closeup-left.png`, `oled-closeup-right.png` | single-OLED close-ups |
| `render/out/turntable.gif` + `render/out/turntable/frame_00..35.png` | 36-frame orbit (10 deg steps). PNG frames are 960x540; the GIF is 640x360, 12 fps, 3 s loop, and the OLEDs animate at 8 fps |
| `render/tools/*` | `prep_assets.py`, `build.py`, `shoot.sh`, `render_all.sh`, `make_gif.py` |
| `render/.venv/` | Python 3.12 + Pillow (made with uv). Only the asset prep and GIF steps use it. Do not ship it |

## Which image goes where in the guide

- **Cover / intro:** `hero.png`. Use `hero-dark.png` for a dark cover or a section divider.
- **"What you are building" / chapter 1 intro:** `turntable.gif`. Or embed `demo/index.html` (see note below).
- **Paper fit test (ch. 2) and the keymap / firmware chapter (ch. 6):** `top.png` and `top-labels.png`.
  `top-labels.png` shows the BASE layer exactly as in `corne.keymap`.
- **Case chapter (ch. 4) and assembly chapter (ch. 7):** `exploded.png` shows the stack order bottom to top: tray + feet,
  battery + power switch, PCB + hot-swap sockets, controller, OLED, gasket strips, plate, switches, top frame + acrylic, caps.
  `internals.png` shows where the gaskets and the controller/OLED sit.
- **OLED / animation section (ch. 1 OLED test and ch. 6):** `oled-closeup.png`. Pair it with
  `firmware/animations/preview/both_halves.gif`.
- **Interactive demo:** link to `render/demo/index.html` from the guide. Copy it to `guide/assets/demo.html`; it is one
  file with no dependencies. Embed it in an `<iframe>` if wanted. In the demo, readers can click keys, explode the
  case and switch the legends to LOWER / RAISE / ADJ.

## Verified

- Every PNG in `render/out/` was made by headless Chrome (SwiftShader WebGL), and I looked at each one.
- Both pages run without JS errors in headless Chrome: `index.html` from `file://`, `index-modules.html` over
  http via `render_all.sh`. The interactive (non-shot) mode renders with the UI. Keys pressed with `?pressed=` show
  the 4 mm travel. Legends are mapped to the right keys, including the rotated thumb keys.
- Part positions come from `assembly.glb` unchanged. Only the caps are re-meshed (see below).

## Known limitations (tell the reader these are illustrations)

- **Placeholders:** the switches (box housing + red stem), controller, USB-C, headers, sockets, battery, power switch,
  OLED module and PCB are the CAD agent's **illustrative placeholder blocks**. They are not real component models.
  The PCB is a plain slab: no traces, diodes or silkscreen. The battery is drawn silver, but a real LiPo pouch is usually
  silver/yellow with a label.
- **Keycaps** are procedural DSA shapes (spherical dish, rounded edges) that I generated in the demo. They use the CAD
  cap's footprint, height and position (18 x 18 or 27.5 x 18 mm, 7.6 mm tall). They are not a vendor model. Legends
  are a demo overlay only: the real caps are blank.
- **Gaskets** are drawn orange so they are visible. Real PORON/silicone strips are usually black, grey or white.
- **Plate** is drawn as dark translucent polycarbonate. A printed PETG plate would look opaque.
- **OLED:** the pixels are the real firmware frames and the HUD comes from `hud.py`. The battery % and LINK
  values are fixed mock values. Orientation is portrait with the HUD battery row at the rear (USB end), the way the
  firmware draws it. Which way is "up" on the real hardware is unverified (firmware open risk 2).
- **Renders are rasterised WebGL (SwiftShader), not path-traced.** There is no global illumination or real
  refraction, and the acrylic is alpha-blended. The desk wood and felt mat are procedural textures.
- The exploded view moves parts straight up only, so some layers overlap in the picture (e.g. controller vs. OLED).
- The click sound is synthesised (WebAudio) and is not a recording of a LEOBOG Reaper.
- Browsers with WebGL disabled show a note pointing to `serve.sh`. With no WebGL at all the demo cannot run.

## Rebuild

```sh
render/.venv/bin/python -I render/tools/prep_assets.py   # after cad/ or firmware/animations change
sh render/tools/render_all.sh                            # rebuilds pages + all renders (~10-15 min on CPU)
python3 render/tools/build.py                            # after editing demo/src only
```

## Rev B.1 refresh (2026-12-14)

- I rebuilt everything from the Rev B.1 `cad/out/assembly.glb/json` (standard-headers default): `prep_assets.py` →
  `build.py` → `render_all.sh`. Both demo pages and every file in `render/out/` (same filenames, plus the 36 turntable
  frames and the GIF) now show Rev B.1: the taller OLED tower (27.9 mm, acrylic at 26.4-27.9), the deeper battery pocket
  and the wire grooves. I looked at all the stills and at a turntable contact sheet.
- Demo tweaks for the taller tower: the OLED glow now follows the screen height instead of a fixed z. The OLED camera
  presets were raised 6 mm. The exploded callouts for OLED and controller use the new heights (z 23 / 19).
- Fixes: in `?shot=1` mode the "could not start" note no longer appears. Under heavy CPU load it could fire
  before the page loaded and spoil a screenshot; this happened once, to `top-labels.png`, which was re-shot.
  `tools/shoot.sh` now retries up to 3 times if a screenshot looks blank (file smaller than w*h/8 bytes).
- The server I started on 127.0.0.1:8653 was stopped. The geometry is still the CAD placeholders; the limitations above
  are unchanged.

## Rev C + RGB (2026-12-14)

Inputs (read only): `cad/out/assembly.glb/json` (Rev C, standard headers), `cad/out/sandwich/assembly.glb/json`,
`cad/out/geometry.json`, `cad/out/sandwich/geometry-sandwich.json`, `docs/handoff/case-revC.md`, `docs/handoff/rgb.md`,
`firmware/zmk-config/config/corne.conf`, and ZMK v0.3 `app/src/rgb_underglow.c` + `Kconfig.defaults` (vendored copy in
`firmware/vendor/zmk-v0.3/`). Nothing in `cad/`, `firmware/` or `docs/SPEC.md` was changed.

### What changed
- **Two builds in one page.** `prep_assets.py` now also copies `cad/out/sandwich/assembly.glb/json` (as
  `demo/assets/sandwich.glb/json`) and puts the sandwich bottom-plate outline and its mirror x (153.751) into `keys.json`.
  `build.py` inlines both GLBs and a slimmed manifest (name / kind / half only). `index.html` is about 3.4 MB (was 2.2 MB);
  `index-modules.html` about 0.1 MB plus `assets/`. Each build sits in its own group, centred on its own `demo_mirror_x`;
  the sandwich is lifted 1 mm because its feet reach z = -3 (Rev C: -2).
- **Lights.** 54 LEDs per keyboard, positioned from the GLB nodes `led-key-<keyid>` (top face) and `led-ug-L1..R6`
  (bottom face). Slot order = data chain per half (LED3, 2, 1, 4, 5, 6, then Space, B, G, T, R, F, V, Lower, GUI, C, D, E,
  W, S, X, Z, A, Q, Tab, Ctrl, Shift; right half mirrored, C(c) -> C(11-c)). No three.js lights: one shared uniform array
  read by an emissive shader chunk on caps (lower skirt only), switch housings, plate, Rev C ring and the clear sandwich
  parts; an additive desk decal for the underglow; one InstancedMesh for the LED bodies; HDR target + 6-level bloom + ACES
  composite. Details in `render/README.md` ("How the lights are drawn").
- **Effects follow the ZMK v0.3 source** (50 ms tick): solid; breathe (|step-1200|/12, step += 10*speed, scaled 0..BRT_MAX,
  4 s at speed 3); spectrum (hue = step, step += speed, 6 s); swirl (hue = 13*i + step, step += 2*speed, 3 s, i = chain
  index). Reactive is a demo-only extra (key flashes, decays in 0.7 s) and is labelled as such. Brightness is real % (0-40,
  default 10 = 25 % of the 40 % cap). HSB -> RGB is ZMK's maths, treated as linear LED output.
- **Materials:** translucent grey PETG ring; clear acrylic bottom (opacity 0.2, glowing cut edges); black FR4 switch plate;
  brass standoffs; frosted clear PETG battery stops / switch holder; smoked OLED cover. Optional accent caps: grey C0/C11,
  orange L_R3C4 / R_R3C7 (12 + 2, matching the BOM's "0-14 accent caps").
- **New views:** exploded offsets per build (Rev C: tub 0, battery 40, ring 76, PCB + LEDs 102 ... caps 306 mm; sandwich:
  acrylic 0, battery + stops 22, standoffs 44, PCB 72 ... caps 236). X-ray ghosts the case and turns the battery amber.
  OLED camera presets now follow the screen of the current build.
- **Tools:** `render_all.sh` (`ONLY=stills|turntable|effects`), new `make_effects_gif.py` (captions per frame), new
  `is_blank.py` (detects a frame grabbed while the page still showed "loading"). `shoot.sh` now retries with a longer
  virtual-time budget when a shot is too small or blank.
- **Guide:** `guide/assets/demo.html` = new `index.html`; new renders copied to `guide/assets/render/`; `guide/index.html`
  updated only at render references (cover, turntable, demo box, Ch 5 accent caps, Ch 7 sandwich vs Rev C + sandwich
  exploded, 7.2 exploded, 9.7 RGB still + effects GIF, Ch 10 internals); PDF re-exported.

### Controls (demo side panel + bottom bar)
Build (Rev C case / Naked sandwich) · Scene (Daylight / Dark desk) · Keycaps (All black / Grey + orange) · Lights: RGB on,
Underglow (demo only), effect, hue, brightness (max 40 %), speed · Hero / Top / Side / OLED · Exploded · Internals · X-ray ·
Key labels (+ BASE / LOWER / RAISE / ADJ) · Sound. Click or type to press keys. URL parameters: see `render/README.md`.

### Outputs (`render/out/`, all made by headless Chrome, SwiftShader)
Every image was looked at after rendering. 1920x1080 unless noted.

| File | What it shows |
|---|---|
| `hero.png` | Rev C, daylight, solid sky blue 10 % (faint glow between caps, ring lit) |
| `hero-dark.png` | Same angle on the dark desk: blue light between caps, ring and desk halo (guide cover) |
| `hero-rgb.png` | Close 3/4 view, swirl at 20 %: rainbow between black caps, ring and desk green |
| `top.png`, `top-labels.png` | Top view, daylight; with legends (BASE layer) |
| `exploded.png` | Rev C stack exploded with callouts; battery under column 4 visible |
| `internals.png`, `xray.png` | Caps/switches hidden; x-ray ghosted case with amber battery (dark desk) |
| `oled-closeup*.png` | OLED close-ups (both, left, right) with animations |
| `accent-keycaps.png` | Grey outer columns + orange thumb accents, dark desk |
| `sandwich.png` | Naked sandwich, dark desk, underglow through clear acrylic onto the desk |
| `sandwich-exploded.png` | Sandwich stack exploded with callouts (standoffs, PETG stops, acrylic) |
| `revc-dark.png` | Rev C at the sandwich camera, for the Ch 7 side-by-side |
| `turntable.gif` + `turntable/frame_*.png` | 36-frame turntable, 960x540 |
| `rgb-effects.gif` + `rgb-effects/frame_*.png` | Solid, breathe, spectrum, swirl, reactive with captions, 576x324 |

Sizes: stills 1.35-1.60 MB each, `turntable.gif` 4.1 MB (36 frames), `rgb-effects.gif` 4.0 MB (68 frames),
`index.html` 3.5 MB, `index-modules.html` 0.1 MB. `guide/Eclipse-42-RevB.pdf` grew to 25 MB / 93 pages (was 12.8 MB /
77 pages) because of the new full-resolution PNG figures; downscaled copies in `guide/assets/render/` would shrink it.

### Verified
- `index.html` runs from `file://` in headless Chrome; `?selftest=1` clicks every effect, X-ray, exploded, labels, accent caps,
  dark scene, both builds and back, and reports `OK build=sandwich leds=54 caps=42 back=revc leds=54 glError=0`.
- LED positions and chain order come from the GLB / `case-revC.md` / `rgb.md`; battery positions (Rev C under column 4,
  sandwich under column 2) are the GLB's placeholder cells, unchanged.
- Effect timing and the "breathe ignores brightness / spectrum and swirl ignore hue" behaviour were read from the vendored
  ZMK v0.3 `rgb_underglow.c`; BRT 0-40, start 25 % (= 10 % real), hue 200, effect 0 from `corne.conf`; speed 3 from
  `Kconfig.defaults`.

### Assumed / not verified
- **The look of the light is an artistic approximation**, not a light simulation: Gaussian falloffs and strengths were tuned
  by eye so 10 % reads as a soft glow in the dark and is faint in daylight. The real glow depends on the Reaper top housing
  (listed as PC, clarity unknown), the plate, the ring's PETG and print settings, and the desk.
- The ring is drawn as a uniform translucent band; real 100 %-infill PETG will show layer lines and brighter spots near the
  LEDs. The Rev C desk halo (light leaking from the ring) is a guess.
- LED colours treat ZMK RGB values as linear light (no gamma in ZMK's `hsb_to_rgb`), so hue 200 renders cyan-blue.
- The underglow on/off switch and "Reactive" are demo-only; the firmware drives all 27 LEDs as one strip and has no
  reactive effect. Auto-off after 60 s idle is not simulated.
- Parts are still the CAD placeholders (switches, PCB, controller, battery), and the caps are procedural DSA shapes.
- Frame rate: I could only measure SwiftShader (CPU) here, not a MacBook GPU. The design keeps the cost low (no extra
  lights, about 140 meshes per build, only the shown build is drawn, the per-pixel LED loops are 21 or 6 iterations, bloom at half resolution and below), so
  60 fps on an Apple-silicon MacBook is expected but not measured. The demo shows its fps in the top-left corner.
