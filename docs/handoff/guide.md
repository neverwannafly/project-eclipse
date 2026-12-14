# Guide handoff: Eclipse 42 Rev B

Owner: guide writer. All output is in `guide/`. No other agent's files were changed.

## Files produced
- `guide/index.html` (~200 KB). One HTML file with inline CSS and vanilla JS. Works offline from `file://`.
- `guide/Eclipse-42-RevB.pdf` (79 A4 pages, ~11 MB). Printed by headless Chrome from `index.html?print`.
- `guide/assets/`, copied from the source folders with stable names:
  - `diagrams/01…10-*.svg`, from `breadboard/diagrams/`.
  - `cad/fit-L.svg`, `fit-R.svg`, `top-L.svg`, `bottom-L.svg`, `sections.svg`.
  - `cad/preview-{assembly,coupon,frame-L,frame-L-bottom,tray-L,plate-L}.png`.
  - `cad/preview-std-assembly.png`, copied from `variant-std-headers/previews/assembly.png`.
  - `anim/both_halves.gif`, `rocket_hud.gif`, `planet_hud.gif`, `rocket_sheet.png`, `planet_sheet.png`.
  - `render/hero.png`, `hero-dark.png` (not used), `top-labels.png`, `exploded.png`, `internals.png`, `oled-closeup.png`, `turntable.gif`.
  - `demo.html`: a copy of `render/demo/index.html`, used by the "Load it here" iframe.
- `guide/tools/build_keymap.py`. It regenerates the 4-layer keymap diagram between `<!--KEYMAP:BEGIN/END-->` in `index.html`.
  - Legends come from `firmware/zmk-config/config/corne.keymap`, parsed with the firmware agent's own `check_keymap.py` parser.
  - Positions and rotations come from `cad/out/geometry.json`.
  - Run it again after any keymap edit.

## Structure
- Cover:
  - The hero render.
  - Pitch and a spec list.
  - A "What you're building" turntable GIF.
  - A journey map with 9 stage cards (time and ₹ for each).
  - How to use this guide.
  - The 3D demo: a button to `../render/demo/index.html`, a "Load it here" iframe (`assets/demo.html`), and the `serve.sh` fallback.
- Chapters 1–13 follow the order in the brief. Each has a goal / time / cost / you-need grid, numbered one-action steps, "What you should see", "If it doesn't work" (collapsible), "Why?" asides and safety boxes, and ends with "Done when".
- JS features:
  - A checkbox on every step, saved in localStorage key `eclipse42-revb-steps-v1`.
  - A sticky chapter nav with per-chapter and overall progress, plus a mobile drawer.
  - Glossary tooltips on `a.term`, built from the glossary `<dl>` in Chapter 13.
  - Keymap layer tabs.
  - On print, every `<details>` box opens (beforeprint, and `?print`).
- Print CSS: the nav is hidden, each chapter starts on a new page, all keymap layers are shown, and the fix-boxes are expanded.
- Dark mode follows `prefers-color-scheme`.

## Checks done
- Headless Chrome screenshots, looked at by eye: desktop 1400 px (light and dark) and mobile. Chrome's minimum headless width is 500 px, so the mobile check is at 500 px; `scrollWidth` = viewport, so nothing overflows horizontally. I fixed what the screenshots showed:
  - an empty cell in the meta grid;
  - the checkbox overlapping step text on mobile;
  - the held-layer key colour in the keymap.
- Every local `src`/`href` resolves, there are no broken `#anchors`, and unused copied assets were removed.
- The keymap diagram covers all 4 layers × 42 keys. The exercise answers and quiz were checked against the parsed bindings:
  - Lower: L/; give `( )`, ,/. give `[ ]`, N/M give `{ }`, B gives `=`, ' gives `|`, / gives `\`, Esc gives Del.
  - Raise+B is LOCK. ADJ+B is Studio.
- The PDF page count (79) is reasonable. I looked at a sample of pages.

## Inconsistencies found and how I resolved them
1. **Budget.** `bom/ORDER-PLAN.md` gives ≈ ₹12,500–17,300 by stage. `bom/sourcing.md` gives a single cart of ₹14,051 (≈ ₹14.4–15.1k).
   - The sourcing cart still uses **M2×6 SHCS (₹478)** for Stage 4, which the CAD handoff later replaced with **M2×12**.
   - The guide uses the ORDER-PLAN ranges and specs (M2×12), and quotes the sourcing cart total as "one recommended cart".
2. **Reset button missing from the BOM.**
   - The Corne RSW1 footprint is 2 THT holes 6.5 mm apart (KiCad), and the CAD has a paperclip hole for it.
   - `bom.csv` has no reset switch. The guide adds "2 × 2-pin tactile switch 6x3.5" as a Stage 4 note. The price was not checked and the exact part was not verified.
   - The guide also gives the fallbacks: the ADJ Boot key, or shorting the two holes with tweezers.
3. **Smoked acrylic OLED window and heat-shrink** are in the CAD/PRINT-CARD but not in `bom.csv`. I added them to the Stage 5 table as "not estimated".
4. **SPEC "$2–5 JLC" and "M2×6/8 CSK" and "50 diodes"** were overridden by the handoffs. The guide uses $12–25, M2×12 (not countersunk) and 100 diodes.
5. **Soldering order.** The brief lists diodes → hot-swap → controller sockets. The guide follows diagram 07 and the Corne build guide instead: diodes → reset/OLED socket/controller sockets (then flash and short the socket pads to test) → hot-swap sockets → OLED → battery + switch. This lets the reader test each group.
6. **Heat-set inserts.** The PRINT-CARD says to use "a soldering iron at 220–230 °C". The reader's basic iron has no temperature control, so the guide says to use the temperature-controlled iron (from Stage 2).
7. **Breadboard OLED bottom word.** The firmware says the left/breadboard HUD shows the layer name. The guide says it "should" show TEST / FN (from the `eclipse_bb.keymap` display-names). This is unverified.
8. The Uno HUD GIF previews show `87 % BASE` / `LINK`, but the Uno shows `--` and `UNO`. The guide has a note next to the GIF.
9. The render handoff's chapter numbers (ch. 2/4/6/7) don't match the guide. I placed the renders by topic:
   - hero → cover
   - turntable → cover ("What you're building")
   - exploded → Ch 7
   - internals → Ch 10
   - top-labels → Ch 9 keymap
   - oled-closeup → Ch 9 OLED

   Every render caption labels it as an illustration (placeholder parts, orange gaskets, mock battery/LINK values).

## Open TODOs
- Once anyone builds it, replace the "not verified" items: OLED orientation and polarity, socket height, the pin order of the modules actually bought, and the JLC quote.
- The reset-switch part number and price need checking.
- The Amazon.in prices are still unobserved.
- The GitHub-account step tells the reader to `brew install gh` and `gh auth login`. This assumes Homebrew is installed; it is not explained.
- The PDF is 11 MB, mostly from the PNG renders. If it needs to be smaller, downscale `guide/assets/render/*.png` before printing.
- If `corne.keymap` changes, run `python3 guide/tools/build_keymap.py` and re-check the exercise answers in §9.5.
- `hero-dark.png` is copied but not used (it could serve as a dark-mode cover).

---

## Rev B.1 fixes (after `review/beginner-review.md` and `review/technical-review.md`)

The guide now follows CAD Rev B.1 (`docs/handoff/cad.md`) and the refreshed renders and demo. I re-copied `render/out/*` and `render/demo/index.html` into `guide/assets/` after the render refresh. The PDF was re-exported: 85 pages, about 11 MB.

I also edited `bom/bom.csv` and `bom/ORDER-PLAN.md`, as the coordinator allowed, so they agree with the guide:
- flux, solder and tweezers moved to Stage 1;
- 4 mm cells;
- new rows: calipers, reset buttons, 1.5 mm hex key, Kapton, acrylic window;
- B.1 folder paths;
- JST pigtails always needed;
- the JLC "order number" option corrected;
- the budget recomputed.

Backups of the originals are in the session scratchpad only.

### Beginner review
| Item | Fix |
|---|---|
| P0-1 order before doing | The journey now has 10 cards in chapter order: "Today: order Stage 1" comes first, and "When PCBs ship: Stages 4+5" is its own card. There is an "Order first" callout at the top of Ch 2. Ch 5 stage headings say when to order. The 5–8 week calendar is on the cover. |
| P0-2 solder, flux, tweezers | Moved into the Stage 1 table, `bom.csv` and ORDER-PLAN. Ch 3 "You need" lists them. Note that a basic iron is fine for headers (2–3 s per touch). |
| P0-3 LiPo vs joints | CAD B.1: max cell 4.5 mm measured, 4 mm recommended, 1.0–1.5 mm of air. Kapton added in the BOM, the 8.7 safety box and step 11, and Ch 10. Clip stubs and keep B+/B− joints under 1 mm (8.4). The press-test above the battery is in Ch 10. |
| P0-4 tweezer reset | Ch 3 uses a jumper-wire tap on RST and GND only, with a "RST and GND only" safety callout about RAW/VCC. Ch 8 and Ch 11 use the reset button or the paperclip. Tweezers are kept only for shorting socket pads. |
| P1-1 coupon prerequisites | Ch 4 and the print card: check 1 needs a switch (Stage 2), check 2 needs inserts (Stage 4, or an early small pack). Don't print the case before both checks. |
| P1-2 default file set | §7.1 recommends `cad/out/standard-headers/`. The print card has a "which folder" blank. Every path is updated. |
| P1-3 rebuild dead end | §7.1 has a "Custom rebuild" box: `brew install uv`, then `ECLIPSE_CTRL_SOCKET_H=X ECLIPSE_OLED_H=Y sh cad/run_all.sh`, then the output folder. It gives the size and time, and says the full install was not tested. |
| P1-4 ruler | Calipers are added to Stage 2. §7.1 explains the depth-rod and upright-ruler methods. The ranges are now ±1–1.5 mm wide. |
| P1-5 JST | "Always needed" in the guide, `bom.csv` and ORDER-PLAN. |
| P1-6 wire route | 8.7 step 5 and Ch 10 step 4: the wires go through the unused Corne M2 hole (116.68, 54.49) and the tray floor grooves. 26–28 AWG, about 6 cm and 10 cm. |
| P1-7 OLED fit | 8.6 says plainly that common modules are likely mirrored. The "Why?" box gives two fixes: a 4-wire harness, or a module printed SDA-SCL-VCC-GND. There is a continuity check by label, and a big-warnings note. |
| P1-8 right-half test | 8.4: the left half on the Mac, the right half on a phone charger. |
| P1-9 hex key | 1.5 mm hex key or #1 Phillips, in Stage 4, Ch 10 and the print card. |
| P1-10 polycarbonate | Fallbacks are FR4, aluminium, or keeping the printed plate. The text says how to brief the shop (1–3 days). Ch 10 experiment 2 renamed. |
| P1-11 Stage 5 "last" | Renamed "order the day JLCPCB ships, too", with the reason. |
| P1-12 calendar | Cover line: about 5–8 weeks, 15–20 evenings. |
| P1-13 safety gaps | 8.1 adds IPA (iron off) and FR-4 dust. The spare-breadboard melt warning is in Ch 3. Insert fumes and the old-tip advice are in §7.3. |
| P1-14 reset buttons | A Stage 4 row (4 pcs), `bom.csv`, and the 8.2 callout ("strongly recommended") are added. The tweezer fallback is removed. |
| P1-15 round pins | Diode-leg alternative in Stage 4 (₹0–120), and in ORDER-PLAN. |
| P2-1 to P2-17 | All done. The cover budget wording is fixed, and there is an Intel Mac note. brew/GitHub Desktop and "if GitHub asks" are covered. Glossary terms added: B+/B−/RAW, BOOST, fillet, gyroid, HASL, Kapton, PORON, reflow, tinning, wick; "West Build" is defined inline; the brass-cleaner/sponge alternative is noted. There is a basic-iron note. The lightbox (P2-7) now covers every zoomable figure: it opens on tap, closes on Esc or tap, has tap-to-zoom and an "Open file" link. In the mobile order tables the ₹ column is sticky, the tables have a 760 px min-width and there is a swipe hint. The checkbox gap is fixed. The Stage 1A card shows ₹620, 9.1 has a "skip if flashed in 8.4" note, and "Flashes but never runs" now points to the spare board and the Discord. The KYC step asks for a PAN photo and the invoice. The header-snapping tip is in. Insert temperature: start at 230 °C, then add 10 °C. The 500–700 mV note is in. The illustration disclaimer appears only once. |

### Technical review
| Item | Fix |
|---|---|
| P0-1 OLED height | CAD B.1 adds Y = OLED underside height. The §7.1 table now shows X, Y and Y − X with the B.1 bands and towers 27.9 / 23.9 mm. The z-stack aside has the B.1 numbers, including the 0.1 mm standard spare, so the guide says to clip stubs flush. Previews were re-copied: `preview-std-assembly.png` and `preview-lowprofile-assembly.png`. |
| P0-2 battery order of checks | New 8.7 sequence: find ON, then fit the pigtail (bare leads), then check polarity at the far ends of the keyboard-side pigtail and mark +, then unplug, then route, then solder, then the first plug-in with the switch OFF (COM 3.7–4.2 V, B+ about 0), then switch ON, then Kapton. The fix-box adds "B+ live with the switch OFF". |
| P1-1 chain jumpers | Added to §2.3 and §3.4 with exact holes, plus fix-box bullets. |
| P1-2 OLED header | "Long pins down into the socket", clip the stubs flush. |
| P1-3 wire route | See beginner P1-6. |
| P1-4 budget | Recomputed from the rows: Stage 1 ₹2,800/3,500; Stage 2 ₹5,400–5,900; Stage 3 ₹2,850–5,000 (customs is now its own row); Stage 4 ₹1,650–3,000; Stage 5 ₹950–1,750; shipping ₹300–600. **Total ≈ ₹13,950–19,750.** The guide says plainly that this can exceed ₹15k, and a levers table brings it to about ₹10.5–16k. The Ch 6 cost is ≈ $21–34 ≈ ₹1,850–3,000 plus ₹500–1,500 clearance, matching Ch 5. The cover, cards, Ch 3 meta, ORDER-PLAN and `bom.csv` all agree. |
| P1-5 point values | The table now uses B.1 ranges. "Most likely" is removed; standard-headers is the "recommended default" because those are the headers in the order. |
| P1-6 hex | See beginner P1-9. |
| P1-7 live-cell soldering | 8.7 step 2 gives the procedure: heat-shrink first, tape black, one lead at a time, never cut both leads at once. |
| P1-8 OLED mirror | See beginner P1-7. |
| P1-9 rebuild | See beginner P1-3. |
| P1-10 J4 | J2 (left) and J4 (right) are named in 8.4 and 8.6. |
| P1-11 deep sleep on USB | "30 minutes on battery (not while USB is plugged in)". |
| P2-1 to P2-13 | All done: cover heights (B.1), 27 LEDs per half, JLC order number and "Panel by Customer", "M-M jumpers" ₹124, the Robu R175175 caveat, the `check_keymap` note, the `cp -X` fallback, brew, the reset button made recommended, the cell-size and charge-current notes (4 mm cells; 600 mAh no longer recommended), and the jumper reset instead of tweezers. |
| P2-14 bot-walled links | No change. They are known shops; the Amazon content is still unverified (stated in Ch 13). Diagram 05's "unplug USB" text: the guide tells the reader to ignore it (I didn't edit the diagram). Ch 10 bottom foam now needs 9.5 mm boss holes. |

### Checks after B.1
- **Links:** 0 missing local src/href and 0 broken anchors. The only unused asset, `hero-dark.png`, was removed.
- **Lightbox:** tested headless. A click opens it with the right src, and 23 "Tap to enlarge" hints were added.
- **Screenshots:** desktop (1400) and mobile (500) of the cover, Ch 5, Ch 7 and Ch 8 were looked at. The sticky ₹ column works; the order tables scroll inside `.tbl`.
- **PDF:** re-exported, 85 pages. The lightbox, hints and sticky column are hidden in print, and every fix-box opens.

### Open TODOs
- Amazon 402030 prices weren't observed. The LiPo row is ₹300–600 E. Also, the protection status of the YTKavq cell is "not stated".
- New E rows with no observed price: reset buttons, hex key, Kapton, calipers.
- Diagram 05 still says "unplug USB, add battery". The guide text overrides it; the diagrams owner could align it.
- The OLED mirror claim comes from the technical review's reading of the footprint. No module was physically checked. The guide tells the reader to verify by label.
