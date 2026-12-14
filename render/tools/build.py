"""Build the demo pages from render/demo/src/ (plain python3, no dependencies).

  index.html          fully self-contained: three.js, the GLB, OLED sheets and key data are inlined
                      (data: URLs + import map), so it also works when opened straight from disk (file://).
  index-modules.html  same app, loads ./vendor/three/*.js and ./assets/* by relative URL (needs serve.sh).
"""
import base64
import json
from pathlib import Path

D = Path(__file__).resolve().parents[1] / "demo"
tpl = (D / "src" / "template.html").read_text()
app = (D / "src" / "app.js").read_text()
assets = D / "assets"
oled_files = {"BASE": "rocket_BASE.png", "LOWER": "rocket_LOWER.png", "RAISE": "rocket_RAISE.png",
              "ADJ": "rocket_ADJ.png", "LINK": "planet_LINK.png"}
VENDOR = {"three": "vendor/three/three.module.min.js",
          "three/addons/OrbitControls.js": "vendor/three/addons/OrbitControls.js",
          "three/addons/RoomEnvironment.js": "vendor/three/addons/RoomEnvironment.js",
          "three/addons/BufferGeometryUtils.js": "vendor/three/addons/BufferGeometryUtils.js"}
keys = json.loads((assets / "keys.json").read_text())


def slim(m):  # the demo only needs name / kind / half per node (plus the z stack for reference)
    return {"demo_mirror_x": m["demo_mirror_x"], "z_stack": m.get("z_stack", {}),
            "parts": [{"name": p["name"], "kind": p["kind"], "half": p["half"]} for p in m["parts"]]}


assembly = {"revc": slim(json.loads((assets / "assembly.json").read_text())),
            "sandwich": slim(json.loads((assets / "sandwich.json").read_text()))}


def b64(p, mime):
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()


def page(inline):
    if inline:
        imap = {k: b64(D / v, "text/javascript") for k, v in VENDOR.items()}
        a = {"glb": {"revc": b64(assets / "assembly.glb", "model/gltf-binary"),
                     "sandwich": b64(assets / "sandwich.glb", "model/gltf-binary")},
             "oled": {k: b64(assets / "oled" / f, "image/png") for k, f in oled_files.items()}}
    else:
        imap = {k: "./" + v for k, v in VENDOR.items()}
        a = {"glb": {"revc": "./assets/assembly.glb", "sandwich": "./assets/sandwich.glb"}, "oled": {k: "./assets/oled/" + f for k, f in oled_files.items()}}
    a["keys"] = keys
    a["assembly"] = assembly
    html = tpl.replace("/*IMPORTMAP*/", json.dumps({"imports": imap}, indent=1))
    html = html.replace("<!--ASSETS-->", "<script>window.ECLIPSE_ASSETS = " + json.dumps(a, ensure_ascii=False) + ";</script>")
    html = html.replace("<!--APP-->", "<script type=\"module\">\n" + app + "\n</script>")
    return html


(D / "index.html").write_text(page(True))
(D / "index-modules.html").write_text(page(False))
print("built", (D / "index.html").stat().st_size // 1024, "KB", (D / "index-modules.html").stat().st_size // 1024, "KB")
