# Eclipse 42 Rev B - 3D demo and renders

Everything here is made from the CAD outputs (`cad/out/assembly.glb`, `assembly.json`, `geometry.json`) and
the firmware OLED frames (`firmware/animations/frames/`). Nothing in `cad/` or `firmware/` is changed.

## Open the demo

**Easiest:** double-click `render/demo/index.html`. It is one self-contained file (about 2.2 MB). three.js, the
3D model, the OLED frames and the keymap are all inlined, so it works offline and straight from disk (`file://`).
This was tested in headless Chrome from `file://`.

**If you see "The 3D demo could not start"** (some browsers block modules or WebGL for local files):

```sh
sh render/demo/serve.sh          # then open http://localhost:8642/
```

`serve.sh` runs `python3 -m http.server 8642` in `render/demo/`. Press Ctrl+C to stop it.
`http://localhost:8642/index-modules.html` is the same app. It loads `./vendor/three/*.js` and `./assets/*`
as separate files, which is easier to read and edit.

## Controls

| Action | How |
|---|---|
| Orbit | drag (one finger on touch) |
| Zoom | scroll wheel / pinch |
| Pan | right-drag / two-finger drag |
| Press a key | click or tap it. It travels 4 mm down and back, with a soft synthesised click (WebAudio, no sound files) |
| Press keys by typing | type on your real keyboard. The matching BASE-layer key goes down (letters, Space, Enter, Tab, Backspace, Esc, Shift, Ctrl, Cmd, Option) |
| Camera presets | **Hero / Top / Side / OLED** buttons |
| Exploded view | animates the parts apart along Y (tray, battery, PCB + sockets, controller, OLED, gaskets, plate, switches, frame, caps), with labels |
| Show internals | hides the top frame, caps and acrylic window. You see the switches, plate, gaskets, controller and OLED |
| Key labels | prints legends on the blank caps from `firmware/zmk-config/config/corne.keymap`. Pick BASE / LOWER / RAISE / ADJ (top right). Clicking LOWER or RAISE on the model also switches the layer. The left OLED's layer word follows |
| Dark | switches to the dark studio look |
| Sound | turns the key click on or off |

The OLEDs play the real firmware animations: 24 frames at 8 fps, left = rocket, right = ringed planet with moon.
The demo uses the same HUD as the firmware (`hud.py`): battery % on top, layer name / LINK at the bottom.

## URL parameters (used for the renders, handy for links too)

`view=hero|hero-dark|top|side|exploded|internals|oled|oled-r|oled-both|turn`, `dark=1`, `exploded=1`,
`internals=1`, `labels=1`, `layer=LOWER`, `az=<deg>` (orbit the preset), `pressed=L_R1C1,R_R3C6`.
With `shot=1` (plus `w=`, `h=`, `frame=<0-23>`) the UI is hidden, everything snaps to its end state,
and one fixed OLED frame is drawn.

## Files

```
render/
  demo/index.html            self-contained demo (built)
  demo/index-modules.html    same demo with relative module/asset URLs (built)
  demo/serve.sh              local web server (port 8642)
  demo/src/app.js            the app (three.js r169, ES modules)
  demo/src/template.html     page layout, UI and CSS
  demo/vendor/three/         three.js r169 (MIT): three.module(.min).js, addons OrbitControls,
                             RoomEnvironment, BufferGeometryUtils (downloaded with curl from jsDelivr)
  demo/assets/               assembly.glb/json (copies), keys.json (labels + 4 layers + case outline),
                             oled/rocket_{BASE,LOWER,RAISE,ADJ}.png, oled/planet_LINK.png (24-frame sheets, 768x128)
  out/                       static renders (see below)
  tools/prep_assets.py       makes demo/assets from cad/out + firmware (run with render/.venv/bin/python -I)
  tools/build.py             makes index.html + index-modules.html (plain python3)
  tools/shoot.sh             one headless-Chrome screenshot
  tools/render_all.sh        all renders + turntable (starts and stops its own http.server)
  tools/make_gif.py          turntable frames -> GIF
  .venv/                     Python 3.12 + Pillow (made with uv); only for prep_assets.py / make_gif.py
```

## How the renders were made

1. `render/.venv/bin/python -I render/tools/prep_assets.py` copies the model and builds the OLED sprite sheets
   and `keys.json`.
2. `sh render/tools/render_all.sh` rebuilds the pages. It starts `python3 -m http.server` on 127.0.0.1:8653,
   then runs headless Chrome for each image:
   `Google Chrome --headless=new --use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader --window-size=1920,1080 --virtual-time-budget=20000 --screenshot=... "http://127.0.0.1:8653/index-modules.html?shot=1&view=hero&w=1920&h=1080"`.
   At the end it stops the server.
3. Rendering is WebGL on SwiftShader (CPU). It uses ACES filmic tone mapping, RoomEnvironment PMREM lighting,
   one shadow-casting key light (a spotlight in dark mode), PCF soft shadows and a blurred contact shadow.
4. The 36 turntable frames (10 deg steps, 960x540) go into `out/turntable/`. They are joined into
   `out/turntable.gif` (640x360, 12 fps, 3 s loop).

## Materials (tuned)

- Keycaps: black PBT, roughness 0.62, fine bump noise for texture. The caps are procedural DSA shapes
  (spherical dish, rounded edges) placed where the CAD caps are, with the same footprint and height
  (18 x 18 / 27.5 x 18 mm, 7.6 mm).
- Case: printed matte black PETG look (roughness 0.55-0.62, a very light clearcoat).
- OLED window: smoked acrylic, opacity 0.34, clearcoat. The screen itself is unlit (emissive-looking), with no
  tone mapping and nearest-neighbour pixel scaling, plus a faint glow.
- Plate: dark translucent polycarbonate. Gaskets are orange so they stand out in the exploded and internals views.
