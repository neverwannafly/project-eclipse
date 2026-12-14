# Eclipse 42 Rev B build guide: beginner review

Reviewer persona: software engineer in India on a MacBook. Has an Arduino Uno kit and a basic soldering iron. Has never soldered SMD parts, never used KiCad or ZMK, never ordered a PCB, and has no 3D printer (a friend prints).

Method: I read the full text of `guide/index.html` (base64, SVG, CSS and JS stripped) and walked through it stage by stage. I took screenshots in headless Chrome at 1400 px and 500 px width, plus per-section crops (`review/shots/D-*.png`, `review/shots/M-*.png`, `desk-top.png`, `mobile-top.png`). I also opened `render/demo/index.html` (`review/shots/demo.png`). The demo renders correctly: both halves, the OLED windows and the toolbar (Hero/Top/Side/OLED/Exploded/Internals/Labels/Dark/Sound). Every file path the guide references exists in the kit.

**Overall beginner-readiness: 7 / 10.** The steps are clear and written one action at a time, and the "what you should see" and "if it doesn't work" boxes are excellent. What keeps the score down: (a) the chapter order doesn't match the buy-then-do order, so the reader hits steps that need parts they haven't been told to buy yet; (b) two safety gaps in the battery chapter; (c) a few small factual and BOM gaps that will stall someone with no one to ask.

---

## P0: blocks a beginner, or unsafe

### P0-1 · Chapters 2 to 4 vs Chapter 5: you do things before you're told to buy them
- **Where:** `#cover` → "The journey"; `#ch-2` cost box: "≈ ₹620 of the Stage 1 order"; `#ch-4` is "Stage 0" but comes after Stage 1A/1B; `#ch-5` (the order list) comes after all three.
- **Problem:** A linear reader opens Chapter 2 and needs 9 buttons, 9 × 1N4148 and a 0.91″ OLED, which an Uno kit usually doesn't have (the OLED especially). The cover says "You start with things you already own", but the shopping list is three chapters later. Indian e-commerce delivery takes 2–5 days, so the reader loses a week. The journey cards also run Stage 0 → 1A → 1B, while the sidebar runs Ch 2 (1A) → Ch 3 (1B) → Ch 4 (Stage 0).
- **Fix:** Put the reading order in step with the doing order. Either move "Paper fit test" to Chapter 2 and add a short "Chapter 1.5: Place the Stage 1 order today" that links to `#stage-1`, or add a callout at the top of `#ch-2`:
  > **Order first.** Before you start this chapter, place the Stage 1 order (Chapter 5, [Stage 1](#stage-1)). Experiment 1 works with a kit button. Experiments 2–4 need the diodes, 9 buttons and the OLED from that order. Delivery is usually 2–5 days, so do the paper fit test (Chapter 4) while you wait.

### P0-2 · Stage 1 order is missing solder, flux and tweezers, but Stage 1B needs all three
- **Where:** `#ch-3-check` step 2: "Touch them together twice, quickly, with metal tweezers"; `#ch-3-solder`: "your first soldering"; the `#stage-1` table.
- **Problem:** Tweezers, solder wire and the flux pen only appear in Stage 2. The journey says "Do not buy a stage until the stage before it works". Followed literally, the reader can't finish Stage 1B. A "basic soldering iron" from a kit often comes with very little solder, or none.
- **Fix:** Move "Solder wire 0.8 mm 63/37" (₹269) and "Fine tweezers" (₹147) into the Stage 1 table. Alternatively, add a line to `#ch-3`'s "You need": "solder wire and tweezers: buy these from the Stage 2 list now, with Stage 1." For the reset in 3.1, offer a no-tweezer method: "or push a jumper wire into the breadboard row of GND and tap its other end on the RST row twice."

### P0-3 · LiPo sits 0.3 mm under sharp solder joints, and nothing warns about it
- **Where:** `#ch-8-battery`: "The battery lies in the tray pocket under the PCB"; `#ch-10-assemble` step 3. In the CAD, `cad/src/params.py` has `BATT_MARGIN = 0.3  # air between battery top and socket bottoms`.
- **Problem:** The underside of the PCB holds 21 hot-swap sockets with soldered metal tabs, 21 diode joints and the switch pins. A 5.0 mm cell has 0.3 mm of clearance under them. Each keystroke flexes the gasket-mounted PCB toward the battery. Over time that can dent or puncture the pouch. This is the one real fire risk in the build, and the safety box doesn't mention it.
- **Fix:** Add to the LiPo safety box, and as a step in 10.1:
  > Cover the battery's top face with one layer of Kapton (polyimide) tape or a thin card/fish-paper sheet, and put a strip of Kapton over the solder joints directly above the pocket. Prefer a 4 mm cell (402030) over a 5 mm one. After assembly, press firmly on the keys above the battery: you should feel no hard contact. Never use a cell that is dented.

  Add Kapton tape (about ₹150) to the Stage 5 BOM.

### P0-4 · RST/GND tweezer reset next to RAW and VCC: no short-circuit warning
- **Where:** `#ch-3-check` step 2, and the fix line "Make sure you touched RST and GND, not RST and RAW."
- **Problem:** The top row is RAW · GND · RST · VCC. With tweezers on a powered board, a slip bridges GND–RAW (shorts USB 5 V) or GND–VCC (shorts the 3.3 V regulator). The guide mentions RAW only as a reason the reset didn't work, not as a hazard.
- **Fix:** Add: "Only RST and GND. Touching GND to RAW or VCC shorts the power rail and can kill the board. Safest on the breadboard: run a jumper from the GND row, and tap its free end on the RST row twice."

---

## P1: confusing, or likely to cause a mistake

### P1-1 · Coupon needs inserts and a switch that haven't been bought yet
- **Where:** `#ch-4` "While you're here: send your friend coupon.stl"; `#print-card` Check 1 (MX switch) and Check 2 (M2 heat-set insert).
- **Problem:** At Stage 0 the reader owns no switch (Stage 2) and no inserts (Stage 4). The friend also needs to know whether they're expected to own inserts and an insert tip.
- **Fix:** In `#ch-4`, say "Send the coupon now. Check 1 needs one switch (Stage 2) and Check 2 needs the M2 inserts (Stage 4). Do the checks when those arrive, or buy a small insert pack early (₹250)." Consider moving the inserts to Stage 2.

### P1-2 · Default file set is for 4 mm sockets, but the reader will almost certainly have 8.5 mm
- **Where:** `#ch-7-measure` table: "about 4 mm → `cad/out/` (main set)" and "about 8.5 mm … Most likely for you → `cad/out/variant-std-headers/`"; the print card's parts table names `tray-L.stl` and `frame-L.stl` with no folder.
- **Problem:** The friend gets the print card (a separate page) and will print `cad/out/tray-L.stl` from the main folder. That's the wrong case for standard Zbotic headers: the USB slot and tower height will be off by 4.5 mm.
- **Fix:** Make the print card name a full path, and add a blank for the owner to fill in: "Tray and frame: from folder `_____________` (owner fills this in after measuring)." Better: make the standard-header set the default in `cad/out/`, and put the Mill-Max set in a variant folder.

### P1-3 · "Anything else: run `ECLIPSE_CTRL_SOCKET_H=<mm>` with `cad/src/build.py`" is a dead end
- **Where:** `#ch-7-measure` table, last row.
- **Problem:** Nothing says which Python, which dependencies (CAD kernel), how long it takes, or where the output lands. A measured 6 mm or 7 mm gap leaves the beginner stuck.
- **Fix:** Give the exact commands (venv, `pip install -r …`, `ECLIPSE_CTRL_SOCKET_H=7.0 python3 cad/src/build.py`, output folder, expected runtime). Also give a tolerance band: "4 ± 0.5 → main, 8.5 ± 0.5 → variant".

### P1-4 · Measuring a 3.4 mm threshold "with a ruler"
- **Where:** `#ch-7` "You need: a ruler or calipers"; `#ch-8-sockets` step "Measure again… at least 3.4 mm".
- **Fix:** Add a ₹300–400 digital vernier caliper to Stage 2 (it's also useful for the coupon and the LiPo size check). Or explain how to measure with a ruler: "lay a ruler flat on the PCB, sight across under the controller; you're distinguishing ~4 from ~8.5, not tenths."

### P1-5 · JST pigtails are listed as "Only if the battery has bare leads"
- **Where:** `#stage-5` JST-PH row; `#ch-8-battery` step "Solder the battery-side red wire (from the JST socket)…".
- **Problem:** Even when the battery comes with a JST plug, the keyboard side still needs the mating socket pigtail. The guide's own wiring uses it. A reader who buys a plug-ended battery and skips the pigtails can't connect anything.
- **Fix:** "JST-PH 2.0 pigtail pairs: always needed (the socket side goes to the switch and B−). If your battery has bare leads, you also use the plug side on the battery."

### P1-6 · Battery wiring: no route between the controller (top of PCB) and the battery (under the PCB)
- **Where:** `#ch-8-battery` steps 5–8 and "Leave about 2 cm of slack".
- **Problem:** B+/B− are on the controller, which sits on the top side. The battery is in the tray under the PCB, and the switch is in the rear wall. Nothing says how the wires get around the PCB edge, and "2 cm" seems short for that path. Also, once the wires are soldered to the controller, it can't be unplugged from its sockets any more, which undoes the reason for using sockets.
- **Fix:** Add a photo or diagram of the path ("down past the rear edge of the PCB, beside the controller"). Give lengths per wire (for example "switch→B+: 4 cm, battery→B−: 6 cm"). Mention the trade-off: "To remove the controller later, unplug the JST first; the short pigtail stays on the controller."

### P1-7 · The OLED pin-order warning scares the reader but never says whether the common module fits
- **Where:** `#ch-8-oled` callout: "J2 is … SDA, SCL, VCC, GND. Many 0.91″ modules print GND VCC SCL SDA. A wrong guess can put power on a data pin."
- **Problem:** The reader can't tell whether that's a mismatch or the normal case. The Corne is designed for exactly these modules, so the order reversed when read from the other side is expected. Telling the reader to stop and use four wires makes them think the board is wrong.
- **Fix:** "This is normal: the module is mounted face-up with its pins at the [left/right] end, so read from the front its labels come out reversed and land correctly. Confirm with the continuity check below. Only if GND still doesn't land on GND, use wires."

### P1-8 · Testing the right half (8.4 Test group 2) needs a linked, powered left half, and the guide doesn't say how
- **Where:** `#ch-8-sockets` "On the right half, keys only type once it's linked to a powered left half."
- **Fix:** Add steps: "Right half: plug the finished left half into the Mac, plug the right half into any USB phone charger, wait for LINK on the right OLED (or 10 s if the OLED isn't fitted yet), then short pads." Also note that the right OLED isn't fitted until Group 4, so in Group 2 there's no LINK indicator. Say what to watch instead (keystrokes arriving on the Mac).

### P1-9 · Wrong hex key size
- **Where:** `#ch-10` "You need: … 2 mm hex key or screwdriver".
- **Problem:** M2 socket-head screws take a **1.5 mm** hex key. Neither a hex key nor a screwdriver is in the BOM.
- **Fix:** "1.5 mm hex key (for M2 socket head) or a #0 Phillips (for M2 pan head)". Add it to Stage 4.

### P1-10 · Laser-cut polycarbonate: many shops refuse it
- **Where:** `#stage-5` "Polycarbonate plate, 1.5 mm, laser cut … Local laser shop".
- **Problem:** Polycarbonate burns and yellows under a CO₂ laser and gives off nasty fumes. Many Indian laser shops will refuse it or do it badly. The guide also gives no help finding a shop, no idea of lead time, and no guidance on what to say.
- **Fix:** "Ask for 1.5 mm polycarbonate. If the shop refuses (common), ask for 1.5 mm FR4 or 1.5 mm aluminium from a CNC/PCB vendor, or keep the printed plate: it works. Search 'laser cutting near me' or ask a local signage/acrylic shop; take the DXF on a pen drive and say 'units mm, cut at 1:1, check one 14.0 mm square'. Expect 1–3 days."

### P1-11 · Stage 5 is labelled "last", but Chapter 8 Group 5 (soldering) needs it
- **Where:** Journey card "Stage 5 · last" after "Build"; `#ch-8-battery` "(Stage 5)"; `#ch-10` uses the plate and battery.
- **Problem:** Read literally, the reader orders the batteries and the laser plate only after soldering. Then they wait a week with a half-finished build.
- **Fix:** Tell them when to order: "Order Stage 5 when the PCBs ship (Chapter 6). The laser plate takes days, and the battery is needed in Chapter 8, Group 5." Likewise for Stage 4: "Order Stage 4 when the PCBs ship." The sockets, pins and inserts are all needed the day the boards land, so there's no reason to wait for them.

### P1-12 · No total calendar time
- **Where:** `#cover` journey: "Stage 0 · now … Stage 3 · week 2 … Stage 4 · PCBs here".
- **Problem:** The evenings are believable. What the reader can't see is that the waits add up in sequence: JLC 1–3 weeks, then Stage 4 shipping, then a weekend of printing, then laser cutting.
- **Fix:** Add one line under "The journey": "End to end: about 5–8 weeks of calendar time, about 15–20 evenings of work, most of it waiting for parcels."

### P1-13 · Soldering on a breadboard, heat-set fumes, IPA near the iron, FR-4 dust
- **Where:** `#ch-3-solder` (headers soldered while in the breadboard); `#ch-7-inserts`; `#stage-2` IPA; `#ch-8-safety` "smooth any nubs with a file or sandpaper".
- **Fix:** Add one sentence to each:
  - 3.2: "Keep the iron on the pin, not the plastic: the breadboard melts at about 100 °C. A spare/old breadboard is ideal."
  - 7.3: "Melting PETG/PLA gives off fumes: ventilate. Using your soldering tip for inserts can coat it with plastic, so use an old tip or a ₹150 insert tip."
  - 8.1: "IPA is flammable. Clean flux only with the iron off and in its stand."
  - Breakaway: "Fibreglass dust itches and shouldn't be breathed: sand outdoors or wet, and wipe up the dust."

### P1-14 · Reset buttons are missing from the BOM, but 9.1 depends on them
- **Where:** `#ch-8-map` "Missing from the BOM: reset buttons"; `#ch-9-flash` "Double-tap its reset button".
- **Problem:** The callout admits the BOM gap but leaves it unfixed. By Chapter 9 the controller is under the OLED, so the tweezer fallback is awkward.
- **Fix:** Add "2-pin tactile switch 6×3.5 mm × 4" to the Stage 4 table with a link. In 9.1, add "(or ADJ + Boot, or tweezers on the two RSW1 holes from below)".

### P1-15 · Round male pins: vague sourcing, with a free alternative left out
- **Where:** `#stage-4` "Round male pins … Zbotic / Amazon.in … 60–120 E".
- **Fix:** The official Corne v3 guide (`cad/vendor/crkbd-v3/corne-cherry/doc/v3/buildguide_en.md`, line 39) lists "Alternative: Diode/Resistor legs". Say so: "Or use clipped 1N4148 legs from the Stage 1 bag. They're the right diameter for machine-pin sockets and cost nothing." That removes the hardest-to-find part from the list.

---

## P2: polish

1. **`#cover` budget line** "≈ ₹12,500–17,300 (ceiling ₹15,000)": say whose ceiling it is: "your target is ₹15,000; see 'Staying under ₹15,000'".
2. **`#ch-2-ide`** only offers "macOS Apple Silicon". Add "(Intel Mac: choose the Intel build)".
3. **`#ch-3-github`** step 4 assumes Homebrew. Add "If `brew` isn't found, install it from brew.sh, or use GitHub Desktop." Also "Actions → I understand my workflows" usually only appears on forks; say "if asked".
4. **Undefined terms:** fillet, reflow (8.3 step 8), how to use solder wick (8.3 fixes), "brass cleaner" (8.1; not in BOM; a wet sponge works), BOOST jumper (8.7: say where it is or "if your board has one"), B+/B−/RAW (add to glossary), HASL, West Build, PORON, gyroid. Add short glossary entries or inline parentheses.
5. **8.1 Safety box** says 330–350 °C, but 3.2 says "over 300 °C" for the basic iron, and gives no temperature for an unregulated iron. Add: "Basic (non-adjustable) iron is fine for these through-hole headers; keep each touch to 2–3 s."
6. **`#ch-9-keymap`** "Hover a key to see its ZMK binding": phones can't hover. Say "hover (or tap)", matching how the glossary words work.
7. **Diagrams on phone (500 px):** diagrams 02, 05, 06 and 09 are illegible inline. Fine print around 5 px; see `review/shots/M-ch-2-matrix.png` and `M-ch-8-battery.png`. They are zoom links (`target=_blank`), but nothing tells the reader that. Add "Tap to enlarge" to each diagram caption, or a small ⤢ icon on the figure.
8. **Mobile Chapter 5 tables:** at 500 px the ₹ column is off-screen inside the horizontal scroller (`review/shots/M-stage-2.png`), and nothing hints that you can scroll. Add a fade or "scroll →" hint, or stack the price under the item name below 560 px.
9. **Checkboxes** sit flush against the step text with no gap ("☐Lay the PCB…"). Add `margin-right:.5em`.
10. **Stage 1A card** reads "in Stage 1 order" where the other cards show a ₹ amount. Show "≈ ₹620 (part of Stage 1)".
11. **9.1 duplicates 8.4's "Flash before you solder".** Say "If you already flashed in 8.4, skip to step 7."
12. **3.4 "Flashes but never runs"** points to PINOUT.md item 10. That item needs `adafruit-nrfutil` and SWD, which is out of reach for this reader. Say plainly: "This is rare; if it happens, use your spare (third) controller and ask on the ZMK Discord."
13. **Ch 6 KYC**: add "keep your PAN card photo ready; DHL/UPS will send a link asking for it and an invoice copy (download the invoice from your JLC order page)."
14. **Headers:** "Break two 12-pin pieces from a square male header strip". Add "with pliers, or snap over a table edge".
15. **Heat-set temperature** 220–230 °C for PETG is on the low side. Many guides use 240–250 °C. Suggest "start at 230 °C; if it needs force, go up 10 °C".
16. **8.3 Test group 1:** the "about 0.5–0.7" reading assumes diode mode. Note "(some meters show 500–700, which means mV)".
17. **Turntable GIF and hero render captions** are good, but the mock-values disclaimer ("battery and LINK values are mock…") repeats five times in monospace. Say it once, or shorten it to "Illustration (render)."

---

## What works well

- **One action per step**, with numbered checkboxes that persist in localStorage, and a progress count per chapter in the sidebar ("0/49"). It feels like a checklist, which is right for hardware.
- **"What you should see" after nearly every step**, with exact Serial Monitor output, file names and OLED states. Combined with "If it doesn't work" boxes ordered by likelihood, this is better than most commercial kit guides.
- **The staged, de-risked path:** Uno → wireless macropad → PCB. The whole firmware toolchain gets proven for about ₹2,200 before any PCB money is spent. The prebuilt UF2 fallback in 3.3 is a thoughtful escape hatch.
- **India-specific buying help:** shops, observed/estimated price tags, customs at $0 duty-free, courier KYC, and "the eight mistakes that cost the most" (SOD-123 vs SOD-323, protected LiPo size, round vs square pins, `v3-final` vs `main`). These are exactly the traps a first-timer falls into.
- **The honesty notes** (cover and 13.4) say clearly what's untested. That earns trust and tells the reader where to be careful.
- **Diagrams** are consistent, captioned, have real alt text, and use one rule throughout (stripe toward the row). Diagram 06 (battery, polarity check before soldering) and 09 (SOD-123 in four steps) are especially good.
- **Design:** the dark theme is calm and readable. The desktop sidebar is easy to navigate, the mobile "≡ Chapters" button works, and safety boxes stand out in red. The interactive keymap with its layer tabs is a highlight. The 3D demo renders correctly from disk.
- **Test after every soldering group**, plus practice on a spare half first. That is the right teaching approach for someone's first SMD job.
