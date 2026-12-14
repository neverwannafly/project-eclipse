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
