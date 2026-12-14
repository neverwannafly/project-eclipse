# Project Eclipse 42 Rev B: parts sourcing (India)

**Date checked: 2026-12-14.** I read every listing in a browser on that date, unless the row says otherwise. Nothing was added to a cart or bought.

How to read the tables:
- **Observed** means I saw the price and stock myself on the listing page.
- **Snippet** means the price came from a web-search result and I did not open the page.
- **Est.** means I estimated it.
- "In stock" is what the page showed on 2026-12-14. Stock changes fast, especially at Robu. Check again before you buy.
- Robu, Probots, Zbotic and Robocraze show prices **including GST**. Meckeys and Computech show one price only, which I assume includes GST. JLCPCB and LCSC prices are in USD and exclude Indian import duty/GST.
- **Amazon.in could not be checked.** The browser extension blocks amazon.in ("Claude cannot access this site"). No Amazon prices below were observed. Search Amazon.in yourself for the items marked "try Amazon".

---

## 1. Pro Micro nRF52840 ("nice!nano v2 compatible") ×2 (+1 spare optional)

Critical spec: nRF52840, Pro Micro footprint, USB-C, LiPo charging, UF2 bootloader. Also check for B+/B− pads.

| Store | Exact title | URL | Price ₹ | Pack | In stock | Delivery | Spec match |
|---|---|---|---|---|---|---|---|
| Probots | Pro Micro NRF52840 Development Board Compatible With Nice!Nano V2.0 (SKU PRO5005) | https://probots.co.in/pro-micro-nrf52840-development-board-compatible-with-nice-nano-v2-0.html | 699 (incl. GST; bulk 25+ ₹692) | 1 | Yes | "Fast delivery across India" (needs a pincode for a date) | Yes. The page says nice!nano v2 compatible, Type-C, and "lithium battery charging circuit", size 33×17.78 mm. It does not mention UF2 or B+/B− pads, so check on arrival. |
| Robu | Promicro NRF52840 Development Board (SKU R175175) | https://robu.in/product/promicro-nrf52840-development-board/ | 889 (incl. GST) | 1 | Yes | Free delivery above ₹999 | Probably. The photo shows the black USB-C nice!nano-style clone. The page says "Pro Micro pinout" and "USB bootloader for drag-and-drop firmware uploads" (UF2-style). It does **not** say "nice!nano" or mention charging. |
| Robu | Pro Micro NRF52840 Development Board Compatible With nice!nano V2.0 (SKU R190583) | https://robu.in/product/pro-micro-nrf52840-development-board-compatible-with-nicenano-v2-0/ | 967 (incl. GST) | 1 | **No (out of stock)** | – | Yes by title. Out of stock. |

Rejected:
- Robocraze sells no Pro Micro nRF52840. It only has the Seeed XIAO nRF52840 (₹1,209), which has the wrong footprint for the Corne.
- Robu "SparkFun Pro nRF52840 Mini" (₹5,089) has a different pinout and is too expensive.
- Robu "Adafruit Feather nRF52840" has the wrong form factor.
- The ₹7,800 Amazon.in listing from the SPEC was not re-checked because Amazon is blocked. Still avoid it.

**Recommended pick:** Probots PRO5005 at ₹699 ×2 = **₹1,398** (₹2,097 with a spare). When the boards arrive, check that UF2 mode works: double-tap RST and a USB drive should appear. Also check which battery pads exist (B+/B− or BAT+/BAT−) before you plan the battery wiring.

---

## 2. 0.91" OLED SSD1306 128×32 I²C, 4-pin module ×2–3

| Store | Exact title | URL | Price ₹ | Pack | In stock | Spec match / pin order |
|---|---|---|---|---|---|---|
| Robu | 0.91 inch 128x32 Blue OLED Display Module with I2C/IIC Serial Interface (SKU R190598) | https://robu.in/product/blue-oled-display-module/ | 189 (incl. GST) | 1 | Yes | Yes (4-pin I²C module). The page does not state the pin order, so read the silkscreen. |
| Robocraze | 0.91 inch Blue OLED Display Module | https://robocraze.com/products/0-91-inch-blue-oled-display-module | 235 (sale price) | 1 | Yes | Yes. The description lists the pins as **GND, VCC, SCL, SDA**. |
| Robu | GoldenMorning 0.91 inch 128x32 Blue OLED Display Module with I2C/IIC Serial Interface (SKU 62312) | https://robu.in/product/0-91-inch-128x32-i2c-iic-serial-blue-oled-lcd-display-module/ | 221 (incl. GST) | 1 | Yes (search page) | Yes. Pin order not checked. |

Rejected:
- Robu "0.91 Inch Monochrome Oled display Panel (White) 14pin" (₹169) is the **bare 14-pin panel** and has the wrong part type.
- Robu "JMD-0.91 inch…" (₹156) is out of stock.
- Robu "ATmega328P CH340 Module with 0.91Inch OLED" is a whole dev board, not just the module.
- DFRobot Fermion (₹899) and Waveshare are too expensive or use a different connector.

**Recommended pick:** Robu R190598 at ₹189 ×3 = **₹567** (one spare). Before you plug the OLED into the Corne header, read the pin labels printed on it.

---

## 3. LEOBOG Reaper linear switches, 5-pin, ≥45 pcs

| Store | Exact title | URL | Price ₹ | Pack | In stock | Delivery | Spec match |
|---|---|---|---|---|---|---|---|
| Computech Store | AULA LEOBOG Reaper Linear Switch – Ultra-Smooth, Silent, Pre-Lubed, Hot-Swappable, Ideal for Custom Keyboards – 100pcs (RS100) | https://computechstore.in/product/aula-leobog-reaper-linear-switch-ultra-smooth-silent-pre-lubed-hot-swappable-ideal-for-custom-keyboards-100pcs-rs100/ | 2,171 (MRP shown ₹4,999) | 100 | Yes | "Estimated Delivery: 17th Dec to 21st Dec" | Yes (Reaper linear, POM, 3.6 mm travel). The pin count is not on the page. Reaper is a 5-pin switch per Epomaker, and 5-pin fits the Corne PCB. COD not available (search snippet). |
| Meckeys | LEOBOG Reaper Switch Set | https://meckeys.com/shop/accessories/keyboard-accessories/key-switches/epomaker-x-leobog-reaper-switch/ | – | – | **No (out of stock)** | – | Yes, but out of stock. |
| PoshAce (snippet only) | EPOMAKER x LEOBOG Reaper… 100 pcs 45gf linear 5 pin | https://poshace.com/epomaker-x-leobog-reaper-keyboard-switches-100-pcs-45gf-linear-lubed-5-pin-pom-stem-led-slot-perfect-for-mechanical-keyboards.html | ~3,818 (snippet) | 100 | ? | 12–21 days, ships from the US | Yes, but slower and pricier. Not opened. |

**Recommended pick:** Computech RS100 100-pack, **₹2,171**.

---

## 4. Kailh MX hot-swap sockets (CPG151101S11) ×50

| Store | Exact title | URL | Price ₹ | Pack | In stock | Spec match |
|---|---|---|---|---|---|---|
| Meckeys | Kailh Hot-Swap Socket (SKU CPG151101S11-16), White variant | https://meckeys.com/shop/accessories/keyboard-accessories/key-switches/kailh-hot-swap-socket/ | 80 per pack (5% off at 5+ packs) | 10 | **White: yes. Black: no** | Yes, genuine Kailh MX socket. 5 packs = 50 pcs ≈ ₹380 after 5% off. Socket colour does not matter. |
| LCSC | CPG151101S11-16 (C41430893), maker **HanElectricity** | https://www.lcsc.com/search?q=CPG151101S11 | $0.043 each at 10+, $0.035 at 100+ | 1 | Yes (72,030) | Compatible clone, not Kailh. |
| LCSC | CPG151101S11 (C2803348), Kailh | same search | – | – | **Not available / discontinued** | Genuine Kailh is not orderable on LCSC. |

**Recommended pick:** Meckeys White ×5 packs ≈ **₹380**. Only use LCSC if you are already paying for LCSC shipping.

---

## 5. 1N4148W SMD diodes (SOD-123) ×50+, and 1N4148 through-hole ×10

| Store | Exact title | URL | Price ₹ | Pack | In stock | Spec match |
|---|---|---|---|---|---|---|
| Robu | 1N4148W-Slkor-75V 1V 4ns 150mA SOD-123 Switching Diodes ROHS (SKU R193213) | https://robu.in/?s=1N4148W&post_type=product (search result) | 0.96 each (incl. GST) | 1 (a minimum order may apply) | Yes | Yes, SOD-123. |
| Robu | 1N4148W-7-F Diodes Incorporated SOD-123 (SKU R242981) | same search | 3.04 each | 1 | Yes | Yes, branded. |
| LCSC | 1N4148W, many makers (JSCJ, MDD, Slkor…), SOD-123 | https://www.lcsc.com/search?q=1N4148W | $0.006–0.012 each | 1 | Yes | Yes. |
| Robu (through-hole) | 1N4148 NXP Diode, Ultrafast Recovery, 150mA, 75V, DO-204AH (SKU R233435) | https://robu.in/?s=1N4148+diode&post_type=product | 0.39 each | 1 | Yes | Yes (DO-35 through-hole, for the breadboard). |
| Robu (through-hole) | 1N4148-Onsemi-100V … DO-35 Switching Diodes (SKU R253700) | same search | 3.37 each | 1 | Yes | Yes. |

Rejected:
- Robu "1N4148WS…" is SOD-323, which is too small for the Corne SOD-123 pads.
- Robu "DIODE-1N4148-SOD-80" is the MiniMELF package, which has the wrong footprint.
- Robu "1N4148W SOD-123 1206" (SKU 662953) is out of stock.

**Recommended pick:** Robu Slkor R193213 ×60 (≈ **₹58**) for the PCB, and Robu R233435 ×10 (≈ ₹4; budget ₹35 in case of a minimum order) for the breadboard.

---

## 6. Tactile buttons 6×6 ×10, 830-point breadboard, jumper wires (optional, you may own these)

| Store | Exact title | URL | Price ₹ | Pack | In stock |
|---|---|---|---|---|---|
| Robocraze | 4-Pins DIP Momentary Square Tactile Push Button Switch 10 Pieces - 6x6x5mm | https://robocraze.com/search?q=tactile+push+button+6x6&type=product (search page; I did not record the exact product URL) | 16 | 10 | Yes |
| Robocraze | MB102 830 Points Solderless Breadboard | https://robocraze.com/products/mb102-830-points-solderless-breadboard | 69 | 1 | Yes |
| Robocraze | Male to Male Jumper Wires (20cm) 40pcs | https://robocraze.com/products/m2m-jumper-wires-20cm-40pcs | 55 | 40 | Yes |
| Robocraze | Male to Female Jumper Wires (20cm) 40pcs | https://robocraze.com/products/f2m-jumper-wires-20cm-40pcs | 49 | 40 | Yes |

Rejected: "Tactile 4 Pin Push Button Switch – Pack of 5 (12x12x7.3 mm)" is the wrong size.

**Recommended pick:** buttons ₹16. Buy the breadboard ₹69 and M-M jumpers ₹55 only if your kit lacks them.

---

## 7. Controller sockets (low-profile / machine-pin, 12-pin ×4) and OLED 4-pin female header

| Store | Exact title | URL | Price ₹ | Pack | In stock | Spec match |
|---|---|---|---|---|---|---|
| Zbotic | 40Pin 2.54mm Single Row Round Female Pin Header (1pcs) (SKU AI3985) | https://zbotic.in/product/40pin-2-54mm-single-row-round-female-pin-header-1pcs/ | 29.50 (₹25 + GST) | 1 strip of 40 | Yes | Round (machine-pin) female header. Cut it into 12-pin pieces; you need 2 strips for 4×12. It is standard height, not Mill-Max low-profile. |
| Robocraze | 40x1 Female Berg Strip | https://robocraze.com/products/40x1-female-berg-strip | 12 | 1 | Yes | Square-pin female header, good for the OLED 4-pin socket. Too tall and loose for the controller. |
| Mouser India (snippet only) | Mill-Max 315-series low-profile SIP sockets | https://www.mouser.in/en/c/connectors/ic-component-sockets/?b=Mill-Max | not priced | – | ? | The real "Mill-Max low-profile" part. Mouser India adds GST at checkout. Not opened. |

Not found:
- Robu, Robocraze and Probots have no "machine pin" or "round female header" listing. Their search returns unrelated items.
- **Round male pins** to plug into these sockets were not found. The controller needs thin round pins, such as Mill-Max 3320 pins or a "round male header" strip. Ordinary square male headers will damage machine-pin sockets. Estimated ₹60; search Zbotic or Amazon.in for "round male pin header 2.54".

**Recommended pick:** Zbotic round female ×2 (₹59) plus a round male strip (est. ₹60) for the controllers, and Robocraze 40x1 female berg (₹12) for the OLED.

---

## 8. Protected 3.7 V LiPo, 300–500 mAh, ≤ 5 mm thick, JST-PH 2.0 ×2

| Store | Exact title | URL | Price ₹ | In stock | Spec match |
|---|---|---|---|---|---|
| Probots | 3.7V 250mAh LiPo Battery (502030) - Compact Lithium Polymer Cell with Protection PCB | https://probots.co.in/3-7v-250mah-lipo-battery-502030-open-ended.html | 126 | Yes ("Add to Cart" on the search page) | Partly. 5 mm thick and protected, but only 250 mAh. The wires are **open-ended (no JST)**, so you would need to crimp or solder on a JST-PH 2.0 pigtail. About 32 mm long with the protection board (snippet). |
| Probots | 3.7V 600mAh LiPo Battery (503040) - 2.22Wh Lithium Polymer Cell with Protection PCB | https://probots.co.in/3-7v-600mah-lipo-battery-503040-open-ended.html | 195 | Yes | Thickness fits (5 mm), but at 30×40 mm it is larger than planned. Check the CAD battery pocket first. Open-ended wires. |
| Robocraze | 320mAH 3.7V Li-Po Rechargeable Battery(402030) | https://robocraze.com/products/320mah-3-7v-li-po-rechargeable-battery402030 | 161 | **No (out of stock)** | Ideal size (4 mm). |
| Robu | WLY902030 3.7V 500mAh 1S LiPo Battery (SKU 1356584) | https://robu.in/?s=500mAh+3.7V+lipo&post_type=product | 249 | **No (out of stock)** | 9 mm thick, so **rejected** even if restocked. |
| Robu | WLY502040 3.7V 400mAh 1S LiPo (SKU R177582) | https://robu.in/?s=3.7V+lipo+battery+mah&post_type=product | 189 | **No (out of stock)** | Would fit (5 mm). |
| Robocraze | Witty Fox 3.7V 400mAh Li-Ion Battery | https://robocraze.com/products/3-7v-400mah-li-ion-battery | 185 | Yes | Protected per the description. The page gives **no size or connector**, so it is unverified. |

Rejected:
- Probots 602040 420 mAh is 6 mm thick, more than 5 mm.
- Robocraze 524350 1800 mAh is too big.
- All 18650 cells are too big.

**Warning:** none of the in-stock listings shows a JST-PH 2.0 plug. The **red/black polarity on JST leads is not standardised**, so check it with a multimeter before plugging anything into the controller.

**Recommended pick:** this is Stage 5, so buy late. Check Robocraze 402030 and Robu WLY502040 again first. Fallback: Probots 502030 250 mAh ×2 (₹252) plus 2 JST-PH 2.0 pigtails (est. ₹40), or try Amazon for "502030 JST PH 2.0 protected".

---

## 9. Small SPDT slide switch (SS12D00 / MSK-12C02) ×4

| Store | Exact title | URL | Price ₹ | Pack | In stock | Spec match |
|---|---|---|---|---|---|---|
| Robocraze | Slide Switch 3 Pin 2 Way SPDT | https://robocraze.com/products/slide-switch-3-pin-2-way-spdt | 16 | 1 | Yes | Yes, SS12D00 class (12×4 mm, 2.54 mm pitch per the description). |
| Robu | SS12D07VG5 087-SHOU HAN Direct Insert 300mA SPDT 50V (SKU R235235) | https://robu.in/?s=SS12D00&post_type=product | 3.91 | 1 | Yes (search page) | SPDT through-hole, smaller SS12D07 size. Check pitch on the datasheet. |
| Robu | SS12D10G4 071-SHOU HAN Direct Insert 2A SPDT (SKU R235198) | same | 20 | 1 | Yes | Larger SS12D10 body. OK for an inline mod if the case cutout matches. |

MSK-12C02 (SMD) was not checked. It is cheap on LCSC but only worth it if you are already ordering from LCSC.

**Recommended pick:** Robocraze SPDT ×4 = **₹64**. Match the case switch cutout to a 12×4 mm body with a ~4 mm lever.

---

## 10. M2 heat-set inserts ×20 and M2×6 / M2×8 screws ×20

| Store | Exact title | URL | Price ₹ | Pack | In stock | Spec match |
|---|---|---|---|---|---|---|
| Robu | Brass Heat Set Insert Nut Hot Melt Knurled Threaded M2 500PCS (SKU R263783) | https://robu.in/product/brass-heat-set-insert-nut-hot-melt-knurled-threaded-m2-500pcs/ | 959 | 500 (10 lengths × 50) | Yes | Yes. The kit contains M2 × L × **OD 3.2 mm** in L = 2, 2.5, 3, 4, 5, 6… mm, so it includes 3 mm and 4 mm. Far more than you need. |
| Robu | M2 X 4 mm Brass Insert-10pcs (SKU R182371) | https://robu.in/product/m2-x-4-mm-brass-insert/ | 45 | 10 | **No** | Would be ideal; out of stock. |
| Robu | EasyMech Set of M2x6mm Socket Head Cap (Allen) Bolt and Nut (12Pcs) (SKU 56219) | https://robu.in/?s=M2+x+6mm+screw&post_type=product | 239 | 12 + nuts | Yes | Yes (M2×6). Buy 2 packs for 20 screws. |
| Robu | M2 X 8mm Socket Button Head Cap Allen SS 304 Screw (SKU R264786) | https://robu.in/product/m2-x-8mm-socket-button-head-cap-allen-ss-304-screw-dia-2mm-length-8mm-10-pcs/ | 49 | 10 (the title says 5) | **No** | Out of stock. |
| Robu | EasyMech SS 304 M2x6mm CSK Countersunk Philips Head Bolt (25Pcs) (SKU 331558) | same search as M2x6 | 69 | 25 | **No** | Out of stock. |

**Recommended pick:** first try Amazon.in for a small pack of "M2 heat set insert 3.2mm OD" (est. ₹200–300; not observed) and an M2 screw assortment. Robu fallback: the 500-pc kit ₹959 plus 2× M2×6 SHCS ₹478. The fallback is expensive.

---

## 11. Blank DSA PBT keycaps: 1u ×40 black, 1.5u ×2 black

| Store | Exact title | URL | Price ₹ | Pack | In stock | Spec match |
|---|---|---|---|---|---|---|
| Meckeys | Blank DSA Keycaps (1u), NPKC, PBT, colour Black | https://meckeys.com/shop/accessories/keyboard-accessories/keycaps/blank/blank-dsa-keycaps-1u/ | 100 per set (5% off at 5+ sets) | 5 caps | **Black: yes** | Yes. 8 sets = 40 caps, ₹800 → ₹760 after 5% off. |
| Meckeys | Blank DSA Modifiers – 1.5u – Black | https://meckeys.com/shop/accessories/keyboard-accessories/keycaps/blank/blank-dsa-modifiers/ | – | 1 | **No (out of stock)** | 1.25u Black is also out of stock. |
| Meckeys | Blank DSA Modifiers – 1.75u – Black | same | 40 | 1 | Yes | Wrong size for a 1.5u thumb key; listed for reference only. |

**Recommended pick:** 8 sets of 1u Black (≈ **₹760**). For the 2× 1.5u thumb keys you have three options: (a) wait for a Meckeys restock, (b) try Amazon.in or AliExpress, or (c) put a 1u cap on the 1.5u position for now (it works, with a visible gap). First confirm from the PCB whether the Corne v3 thumb is 1.5u (see the SPEC). Budget est. ₹80.

---

## 12. PORON / silicone foam, gasket strips, rubber bumper feet ×8

I found no matching listing on Robu, Robocraze, Probots or Meckeys. Meckeys "foam" only returns keyboards, and Robu "rubber bumper feet" only returns drone dampers and bearings.
- Search Amazon.in for "3M bumpon" or "self-adhesive rubber feet 10 mm" (est. ₹100), "PORON sheet 1.5 mm" or "EVA foam sheet 2 mm self-adhesive" (est. ₹250–300), and "silicone strip 1 mm".
- Local option: a stationery shop will have EVA foam sheet, about ₹30–60 per A4 sheet.

**Recommended pick:** estimate ₹400 total; nothing was observed.

---

## 13. Tools: soldering iron, flux, solder, multimeter, tweezers, cutters

| Store | Exact title | URL | Price ₹ | In stock | Spec match |
|---|---|---|---|---|---|
| Robu (snippet only) | YIHUA 948DB+-II T12 Precision Soldering Iron Station | https://robu.in/product/yihua-948db-ii-t12-presicion-soldering-iron-station | 2,499 (snippet, incl. GST) | not checked | T12, temperature-controlled. Best fit. |
| Robocraze | Noel Adjustable 90w Soldering Iron with Temperature Control | https://robocraze.com/products/noel-adjustable-90w-soldering-iron-with-temperature-control | 2,154 | Yes | Temperature control per the title. Watts and tips not checked. |
| Robocraze | Soldron Portable SMPS Variable Wattage Micro Soldering Station | https://robocraze.com/products/soldron-portable-smps-variable-wattage-micro-soldering-station | 1,627 | **No** | Out of stock. |
| Robocraze | Noel 12V Micro Soldering Station | https://robocraze.com/products/noel-12v-micro-soldering-station | 499 | Yes | **Rejected**: a 12 V micro iron is too weak for hot-swap socket pads. |
| Robocraze | 951 Soldering Flux Pen | https://robocraze.com/products/951-soldering-flux-pen | 169 | Yes | Yes. ("…Without Flux" ₹129 is an empty pen; **reject**.) |
| Robocraze | Soldering Wire 90g 0.8mm | https://robocraze.com/products/soldering-wire-100g-0-8mm | 269 | Yes | 0.8 mm, which is OK. I found no 0.5–0.6 mm wire on Robocraze. "Solder Wire (45gm)" ₹139 is 1 mm, too thick for SOD-123. |
| Robocraze | MetroQ MTQ-111 Digital Multimeter With Probes | https://robocraze.com/products/metroq-mtq-111-digital-multimeter-with-probes | 545 | Yes | Yes. The description says it has "continuity … and Diode checks". |
| Robocraze | DT9205A Digital Multimeter | https://robocraze.com/products/dt9205a-digital-multimeter | 449 | Yes | Unverified. The description does not mention diode or continuity mode. |
| Robocraze | Robocraze Black Epoxy Coated Tweezer Set of 3 (SS,2A,7) | https://robocraze.com/products/black-epoxy-coated-tweezer-set-of-3-ss-2a-7 | 147 | Yes | Yes (fine SS tip). |
| Robocraze | Multitec MT-07 Side Cutter Nipper | https://robocraze.com/products/multitec-mt-07-nipper | 89 | Yes | Side cutter; probably not truly flush. |

Pinecil and SH72 were not found on Robu or Robocraze.

**Recommended pick:** YIHUA T12 (₹2,499, check stock first) or Noel 90W (₹2,154, observed), plus flux pen ₹169, 0.8 mm solder ₹269, MTQ-111 ₹545, tweezers ₹147 and cutter ₹89.

---

## 14. JLCPCB: 5× 2-layer FR-4, 1.6 mm, green

Read from the public quote page at https://cart.jlcpcb.com/quote without uploading anything or signing in. Only the size field and the shipping-estimate country were changed.

| Board size | Calculated price (web) | Desktop-app price | Notes |
|---|---|---|---|
| 100 × 100 mm | **$4.00** | $2.00 | Weight 0.29 kg |
| 135 × 95 mm (one side over 100 mm) | **$10.20** ($4 engineering + $6.20 board) | from $8.20 | Weight 0.35 kg |

**The Corne PCB is wider than 100 mm**, so expect the $10.20 price, not $2–4. Get the exact size from the crkbd gerbers or the CAD handoff.

Shipping estimates for India (quote dialog, 0.29 kg; the larger board will cost slightly more):

| Method | Cost | Time |
|---|---|---|
| UPS Worldwide Express Saver | $9.11 | 5–7 business days |
| E-POST | $10.39 | 10–18 business days (≤ 1.5 kg, ≤ $150) |
| DHL Express | $24.30 | 2–5 business days |
| FedEx Express | $25.50 | 6–7 business days |
| Sea shipment | – | only for 100 kg and up |

Customs (JLCPCB help pages, via search):
- The tax threshold for India is listed as **$0**, so duty or GST may be charged on any order. You pay it.
- **DHL India requires KYC** (ID and address proof uploaded at dhlindia-kyc.com) before clearance.
- Sources: https://jlcpcb.com/help/article/customs,-duties-and-taxes and https://jlcpcb.com/help/article/do-you-ship-boards-to-my-country

**Recommended pick:** 135×95-class board, 1.6 mm, green, with UPS: about $10.20 + $9.50 ≈ $20 ≈ **₹1,750** (est. at about ₹88/USD), plus possible duty. Budget ₹2,300.

---

## Staged cart summary

O = observed price, E = estimate or snippet. Store shipping fees are not included; budget about ₹300–500 extra across stores (Robu is free above ₹999).

### Stage 1 (week 1)
| Item | Qty | Store | ₹ | O/E |
|---|---|---|---|---|
| Pro Micro nRF52840 (Probots PRO5005) | 2 | Probots | 1,398 | O |
| 0.91" OLED 4-pin (Robu R190598) | 3 | Robu | 567 | O |
| Tactile 6×6 buttons, 10 pcs | 1 pack | Robocraze | 16 | O |
| 1N4148 through-hole | 10 | Robu | 35 | E (₹0.39 each observed; minimum order unknown) |
| Male headers for breadboarding the controller | 2 strips | any | 20 | E |
| Breadboard 830 + M-M jumpers (only if needed) | 1 + 40 | Robocraze | 124 | O |
| **Stage 1 subtotal** | | | **₹2,160** | (₹2,859 with a spare controller) |

### Stage 2 (week 1–2)
| Item | Qty | Store | ₹ | O/E |
|---|---|---|---|---|
| LEOBOG Reaper 100-pack | 1 | Computech | 2,171 | O |
| YIHUA 948DB+-II T12 station (or Noel 90W ₹2,154 O) | 1 | Robu | 2,499 | E (snippet) |
| 951 flux pen | 1 | Robocraze | 169 | O |
| Solder 0.8 mm 90 g | 1 | Robocraze | 269 | O |
| MetroQ MTQ-111 multimeter | 1 | Robocraze | 545 | O |
| Tweezers set of 3 | 1 | Robocraze | 147 | O |
| Side cutter MT-07 | 1 | Robocraze | 89 | O |
| **Stage 2 subtotal** | | | **₹5,889** | |

### Stage 3 (after paper + breadboard pass)
| Item | Qty | Store | ₹ | O/E |
|---|---|---|---|---|
| Corne PCBs 5× (about $10.20 + UPS $9.11–9.50) | 5 | JLCPCB | 1,750 | E (USD prices observed, FX estimated, duty excluded) |
| Kailh hot-swap sockets, White, 10-pack | 5 | Meckeys | 380 | O (₹80 each with 5% off) |
| 1N4148W SOD-123 (Slkor) | 60 | Robu | 58 | O |
| **Stage 3 subtotal** | | | **₹2,188** | (budget ₹2,750 to cover possible duty) |

### Stage 4 (when PCBs arrive)
| Item | Qty | Store | ₹ | O/E |
|---|---|---|---|---|
| Round female header 40-pin | 2 | Zbotic | 59 | O |
| Round male pin strip for controllers | 2 | Zbotic/Amazon | 60 | E |
| Female berg 40x1 (OLED header) | 1 | Robocraze | 12 | O |
| M2 heat-set inserts (Robu 500-pc kit, OD 3.2 mm) | 1 | Robu | 959 | O (an Amazon small pack, est. ₹250, is better value) |
| M2×6 SHCS + nut, 12 pcs | 2 | Robu | 478 | O |
| Foam / PORON / gasket strips | – | Amazon/local | 300 | E |
| Rubber feet ×8 | – | Amazon | 100 | E |
| Blank DSA 1u Black, 5 pcs | 8 sets | Meckeys | 760 | O |
| 1.5u Black ×2 (out of stock at Meckeys) | 2 | TBD | 80 | E |
| **Stage 4 subtotal** | | | **₹2,808** | |

### Stage 5 (last)
| Item | Qty | Store | ₹ | O/E |
|---|---|---|---|---|
| LiPo 502030 250 mAh protected (or a restocked 402030) | 2 | Probots | 252 | O |
| JST-PH 2.0 pigtails | 2 | any | 40 | E |
| SPDT slide switch | 4 | Robocraze | 64 | O |
| Polycarbonate plate laser cut (local shop) | 2 | local | 650 | E |
| **Stage 5 subtotal** | | | **₹1,006** | |

### Grand total
| | ₹ |
|---|---|
| Stage 1 | 2,160 |
| Stage 2 | 5,889 |
| Stage 3 | 2,188 |
| Stage 4 | 2,808 |
| Stage 5 | 1,006 |
| **Grand total (parts + tools)** | **₹14,051** |
| Plus store shipping (est.) | +300 to 500 |
| Plus possible JLCPCB import duty (est.) | +0 to 550 |
| **Realistic total** | **≈ ₹14,400–15,100** |

This is **at or just over the ₹15,000 ceiling**. Most of it is tools (₹3,700) and switches (₹2,171).

Ways to save:
- Use the Noel 90W iron instead of the T12 (−₹345).
- Buy a small insert pack on Amazon instead of the Robu 500-pc kit (−₹700).
- Skip the breadboard and jumpers if your kit has them (−₹124).
- Use the multimeter you may already own (−₹545).

Together these bring the total to about **₹12,300** before shipping and duty (about ₹12,600–13,400 with them).

---

## Amazon.in addendum (2026-12-14, via web search index — browser access to amazon.in is blocked by the Claude extension)

Prices were NOT visible in the search index; open each link and check price, stock and seller ratings yourself.

| Item | Listing | Notes |
|---|---|---|
| nRF52840 controller | [Teyleten Robot Pro Micro nRF52840, 3 pcs](https://www.amazon.in/Teyleten-Robot-Development-Bluetooth-Management/dp/B0CYLNZ6V4) | 3-pack = 2 + 1 spare. Seller claim: Pro Micro pinout, Li-ion charging |
| nRF52840 controller | [YELUFT Pro Micro nRF52840, 6 pcs](https://www.amazon.in/YELUFT-Development-Bluetooth-Management-Compatible/dp/B0G39BY6G1) | "Compatible with nice!nano v2.0" (seller claim) |
| nRF52840 controller | [Pro Micro nRF52840 dev board](https://www.amazon.in/NRF52840-Development-Compatible-Cortex-M4F-Bluetooth/dp/B0FBGKLJBJ) | single |
| nRF52840 controller | ~~[NRF52840 for Nice Nano V2.0](https://www.amazon.in/NRF52840-Development-Cordless-Charging-Management/dp/B0DD7W62VQ)~~ | earlier seen at ₹7,800 — avoid |
| LiPo 402030 PH2.0 | [YTKavq 402030 180 mAh, PH 2.0 connector](https://www.amazon.in/YTKavq-Lithium-Polymer-Rechargeable-Connector/dp/B08TTTPWJK) | 30×20×4 mm fits; protection circuit NOT stated — ask seller / check for PCM board under the tape |
| LiPo 402030 protected | [NOVEL 402030 200 mAh, PCM protection](https://www.amazon.in/NOVEL-Rechargeable-402030-Earphones-Wearables/dp/B0H4VQM72F) | protected; connector not stated — likely bare leads, add JST-PH 2.0 and check polarity |
| LiPo 402030 350 mAh | [KP-402030 350 mAh](https://www.amazon.in/Lithium-Polymer-Rechargeable-Battery-KP-402030/dp/B0BSVCWWRB) | one variant uses Molex 51005 plug, not PH 2.0 — check |
| Blank DSA keycaps | [YMDK DSA blank PBT set, black (ergo/Lily58 set)](https://www.amazon.in/YMDK-Profile-Ergodox-Preonic-Keyboard/dp/B098DVM2DT) | ergo set normally includes 1.5u keys → solves the out-of-stock 1.5u problem; check contents list |
| Iron | [Pinecil smart mini iron](https://www.amazon.in/PINECIL-Smart-Mini-Portable-Soldering/dp/B096X6SG13) | needs a USB-C PD 20 V supply (e.g. a 65 W laptop/MacBook charger works) |
| Iron | [SH72 65 W iron](https://www.amazon.in/Electric-Soldering-Accessory-Adjustable-Temperature/dp/B08MTS2Y41) | needs separate 12–24 V DC5525 supply |
| Iron | [72 W T12 station with display](https://www.amazon.in/Soldering-Adjustable-Temperature-Shut-off-Function/dp/B0BRF31MC8) | self-contained, mains powered — simplest for a beginner |

Recommended Amazon additions: the YMDK ergo DSA black set (if it lists 1.5u caps) and a protected 402030 cell. Prefer Probots for controllers (observed ₹699) unless the Amazon 3-pack is cheaper per board.
