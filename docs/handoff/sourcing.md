# Handoff: sourcing agent

## What I produced
- `bom/sourcing.md` has one section per item: listing tables, a recommended pick, and a staged cart with subtotals for Stages 1–5.
- I did not edit `bom/bom.csv` or `bom/ORDER-PLAN.md`.

## How I checked
- On 2026-12-14 I read listings in Chrome: Robu, Probots, Robocraze, Meckeys, Computech, Zbotic, LCSC, and the JLCPCB quote page.
- I did not use a cart, sign in, or upload anything.
- **Amazon.in was blocked** by the browser extension ("Claude cannot access this site"), so I observed no Amazon prices. A few prices come from web-search snippets; the file marks each one as snippet or estimate.

## Key numbers for other agents
- **Controller:** Probots "Pro Micro NRF52840 … Compatible With Nice!Nano V2.0", ₹699 incl. GST, in stock.
  - The page states Type-C, LiPo charging, and a 33×17.78 mm board.
  - It does not mention UF2 or B+/B− pads.
- **OLED:** Robu R190598, ₹189, in stock. Robocraze (₹235) lists the pin order as **GND VCC SCL SDA**. Other modules may differ.
- **Switches:** Computech LEOBOG Reaper 100-pack, ₹2,171, in stock, estimated delivery 17–21 Dec.
- **Hot-swap sockets:** Meckeys Kailh CPG151101S11, ₹80 per 10, **White only** in stock.
- **JLCPCB, 5× 2-layer 1.6 mm green:**
  - 100×100 mm: **$4.00** web / $2.00 desktop app.
  - **135×95 mm: $10.20** (anything over 100 mm costs more, and the Corne is over 100 mm).
  - Shipping to India: UPS Worldwide Express Saver $9.11 (5–7 days), E-POST $10.39 (10–18 days), DHL $24.30 (2–5 days), FedEx $25.50.
- **Heat-set inserts** in stock at Robu are **OD 3.2 mm**, with lengths from 2 mm upward in a 500-pc kit. The CAD hole for an M2 insert should be about 3.0–3.2 mm.
- **Slide switch:** Robocraze SPDT, 12×4 mm body, 2.54 mm pitch, ₹16.
- **Total:** about ₹14,051 for parts and tools before shipping and duty. That is about ₹14.4–15.1k realistic, right at the ₹15k ceiling. The savings options in `bom/sourcing.md` bring it to about ₹12.3k.

## Out of stock or unavailable (as of 2026-12-14)
- Robu nice!nano-compatible R190583 (₹967).
- Meckeys LEOBOG Reaper.
- Meckeys Kailh socket in Black.
- **Meckeys blank DSA 1.5u Black and 1.25u Black.**
- **Genuine Kailh CPG151101S11 on LCSC** (discontinued). Only HanElectricity clones are in stock.
- Robocraze 402030 320 mAh LiPo. Most small Robu LiPos (WLY502040, WLY902030, and others).
- Robu M2×4 insert 10-pack, M2×8 and M2×6 CSK screws.
- Soldron portable station.
- Not found at all on Robu, Robocraze or Probots: PORON/foam, rubber feet, Pinecil/SH72, 0.5–0.6 mm solder, and round **male** pins.

## Spec warnings the guide must mention
1. **LiPo connectors.** The in-stock protected LiPos (Probots 502030 250 mAh) have **open-ended wires, no JST**. Explain how to add a JST-PH 2.0 pigtail. JST red/black polarity is **not standard**, so tell the reader to check it with a multimeter before plugging in.
2. **LiPo thickness.** Reject the 602040 (6 mm), the 902030 (9 mm), and all 18650 cells. The 503040 600 mAh is 5 mm thick but 30×40 mm, so the CAD agent must confirm the battery pocket.
3. **Machine-pin sockets.** These need **round male pins** on the controller. Square headers will ruin the sockets. The Zbotic round female header is standard height, not Mill-Max low-profile, so the controller sits higher. The case z-stack should allow for this, or the reader can buy real Mill-Max parts from Mouser.in.
4. **OLED.** Buy the 4-pin I²C module, not the 14-pin bare panel (Robu sells both at similar prices). Read the pin labels before plugging the OLED in.
5. **1.5u thumb caps.** Black 1.5u is out of stock at Meckeys. Confirm the Corne v3 thumb size from the PCB. A 1u cap works as a stopgap.
6. **Controller.** The listings don't promise UF2 or B+/B− pads. Add a "what you should see" step: double-tap RST and a USB drive appears.
7. **PCB cost.** The Corne PCB is over 100 mm, so the "$2" JLCPCB price does not apply; expect about $10. India's duty threshold is listed as $0, and DHL needs KYC.
8. **Diodes.** Use SOD-123 (1N4148W). Do not use SOD-323 (1N4148WS) or MiniMELF (SOD-80).

## Unverified
- Robu YIHUA T12 station ₹2,499 (search snippet).
- PoshAce Reaper price.
- Witty Fox 400 mAh size.
- DT9205A diode mode.
- Exchange rate (about ₹88/USD).
- All foam, feet and round-male-pin prices (estimates).
