"""All case parameters in one place (mm). Change here, then run `make` / build.py.

z = 0 is the underside of the tray floor (the table side, ignoring rubber feet).
Values marked EST are estimates that depend on parts you buy -- measure yours.
"""

# ---------------- source ----------------
PCB_FILE = "vendor/crkbd-v3/corne-cherry/pcb/corne-cherry.kicad_pcb"
PCB_REPO = "https://github.com/foostan/crkbd"
PCB_TAG = "v3-final"
PCB_COMMIT = "fbb146fe372ce8b2b1543ced67367bf19e910945"
PCB_REV = "Corne Cherry 3.0.1 (title block rev 3.0.1, 2020-09-28)"

# ---------------- plan view ----------------
PCB_CLEAR = 1.0        # gap PCB edge -> inner wall face
WALL = 6.5             # wall thickness (inner face -> outer face); 6.5 leaves >=1 mm around screw counterbores
CASE_OFFSET = PCB_CLEAR + WALL   # outer face offset from PCB outline = 7.5
CONCAVE_R = 3.0        # rounding of inside corners of the outer outline
TOP_CHAMFER = 1.2      # chamfer on the top outer edge of the frame
BOTTOM_CHAMFER = 0.5   # chamfer on the bottom outer edge of the tray

# ---------------- z stack ----------------
FLOOR = 2.4            # tray floor thickness
SOCKET_BELOW = 1.8     # Kailh MX hot-swap socket protrudes below PCB bottom (datasheet ~1.8)
BATT_POCKET_DEPTH = 1.4   # battery pocket sunk into the floor (1.0 mm of floor left under the cell)
# Rev C (2026-12-14, for the RGB lights): a 6 mm, ~900-1000 mAh cell, 603048 / 603050 class (6 x 30 x 48-50 mm).
# Why 30 mm wide and not a 34 mm 603450: the six underglow WS2812B sit under columns 1, 3 and 5. The free strip
# between two LED columns is only 33.0 mm wide (LED body to LED body), so a 34 mm cell would sit under an LED.
BATT_MAX_T = 6.5       # max MEASURED cell thickness (incl. protection board + tape) we design for (6.0 nominal)
BATT_MARGIN = 1.0      # guaranteed air between that cell and the hot-swap socket bottoms
BATT_NOM = (30.0, 50.0, 6.0)   # nominal cell W x L x T (603050); 603048 is 30 x 48
BATT_MAX_WL = (31.0, 52.0)     # largest cell (measured, plan) the Rev C pocket takes
BATT_POCKET_WL = (31.5, 52.5)  # pocket in the tray floor (0.25 mm clearance per side on the max cell)
LED_KEEPOUT = 0.5      # min plan gap between any battery position and an underglow LED body (5.0 x 5.0)
# Rev B.1 had a 4.5 mm max / 4.0 mm recommended cell; Rev C raises everything above the floor by 2.0 mm.
PCB_T = 1.6
PLATE_T = 1.5
PLATE_TO_PCB = 5.0     # MX standard: plate TOP is 5.0 mm above PCB TOP
GASKET_COMP = 1.0      # gasket thickness when compressed (buy 1.5 mm PORON/silicone)
FRAME_ABOVE_PLATE = 3.0  # frame top surface above plate top

# derived z (computed in z_stack())
import os as _os
# Header-stack variants. All heights are measured from the Corne PCB TOP surface:
#   CTRL_SOCKET_H        -> underside of the controller board (includes any plastic collar on its pins)
#   OLED_BOTTOM_ABOVE_PCB -> underside of the OLED module PCB (socket + male-header plastic)
# standard-headers (RECOMMENDED, parts found locally):
#   controller on a standard 2.54 mm female header (8.5 mm) with collar-less round pins / diode legs -> 8.5
#   OLED: 8.5 mm female header + 2.5 mm plastic of its male header -> 11.0
# lowprofile (Mill-Max 315-43 sockets + 350-10 pins, as in the official Corne v3 guide):
#   controller -> 4.0 ; OLED low-profile socket + 2.5 mm male-header plastic -> 7.0
VARIANTS = {
    "standard-headers": {"ctrl": 8.5, "oled": 11.0},
    "lowprofile": {"ctrl": 4.0, "oled": 7.0},
}
VARIANT = _os.environ.get("ECLIPSE_VARIANT", "standard-headers")
_v = VARIANTS.get(VARIANT, VARIANTS["standard-headers"])
CTRL_SOCKET_H = float(_os.environ.get("ECLIPSE_CTRL_SOCKET_H", _v["ctrl"]))
OLED_BOTTOM_ABOVE_PCB = float(_os.environ.get("ECLIPSE_OLED_H", _v["oled"]))
if VARIANT not in VARIANTS or "ECLIPSE_CTRL_SOCKET_H" in _os.environ or "ECLIPSE_OLED_H" in _os.environ:
    if (CTRL_SOCKET_H, OLED_BOTTOM_ABOVE_PCB) != (_v["ctrl"], _v["oled"]) or VARIANT not in VARIANTS:
        VARIANT = f"custom-ctrl{CTRL_SOCKET_H:g}-oled{OLED_BOTTOM_ABOVE_PCB:g}"
CTRL_BOARD_T = 1.6
CTRL_TOP_STUBS = 0.8   # clipped pin tips + B+/B- joints on the controller's upper face
USBC_H = 3.26          # USB-C receptacle height, hangs under the controller (components face the PCB)
OLED_MODULE_T = 2.8    # EST: 0.91" module PCB 1.0-1.2 + glass ~1.4 + solder bumps
OLED_AIR = 1.5         # air above OLED glass (>= 1.0 even if the module sits 0.5 mm higher than planned)
TOWER_LEDGE = 1.2      # thickness of the ledge the acrylic cover sits on
OLED_COVER_T = 1.5     # acrylic cover thickness (1.0-2.0 ok; re-run build if different)

# ---------------- USB slot ----------------
USB_PLUG_W = 12.0      # cable overmould envelope we must clear
USB_PLUG_H = 7.0
USB_SLOT_W = 14.0
USB_SLOT_H = 10.0      # tolerates about +/-1.5 mm error in controller socket height
USB_SLOT_R = 2.0

# ---------------- screws / inserts ----------------
INSERT_HOLE_D = 3.0    # M2 heat-set insert, OD 3.2 (what Robu stocks). Use 3.2 for OD 3.5-3.6 inserts. Coupon tests 2.8/3.0/3.2
INSERT_HOLE_DEPTH = 4.5   # fits insert length 3 or 4 mm
SCREW_CLEAR_D = 2.4    # M2 clearance
SCREW_HEAD_D = 4.3     # M2 socket head (3.8) or pan head (4.0) + clearance. NOT countersunk
SCREW_HEAD_DEPTH = 5.5 # counterbore from the bottom (Rev C: 3.5 -> 5.5 so the same M2 x 12 screws still engage 3.1 mm)
SCREW_BOSS_D = 9.5     # bottom boss around the counterbore (inside the tray)
SCREW_BOSS_H = 7.5     # boss height from z=0 (stays 1.0 under the hot-swap sockets; Rev C 5.5 -> 7.5)
SCREW_LEN = 12.0       # M2 x 12 socket / pan head, unchanged from Rev B.1

# ---------------- Rev C light ring ----------------
# The tray is printed in two pieces split at RING_Z0: an opaque tub (floor + 6.8 mm of wall, holds the screw heads)
# and a translucent "light ring" (the rest of the wall, up to the frame). The underglow lights the ring from inside.
REV = "C"
RING_Z0 = 6.8          # tub / ring split height; must be >= SCREW_HEAD_DEPTH + 1.0 so the screw head bears on the tub

# ---------------- gasket tabs ----------------
TAB_W = 12.0           # tab width along the edge
TAB_OUT = 3.5          # tab protrudes this far past the plate edge
PLATE_EDGE_OFF = 0.5   # plate body = PCB outline + 0.5
TAB_POCKET_CLEAR = 0.5

# ---------------- plate ----------------
SW_CUT = 14.0          # MX switch cutout
COUPON_SIZES = (13.9, 14.0, 14.1)

# ---------------- power switch (SS12D00G3-style mini slide switch) ----------------
PSW_BODY = (13.0, 4.6, 5.5)   # pocket L x D x H: fits 12 x 4 mm bodies (Robocraze SPDT) and SS12D00 8.6 x 3.6
PSW_LEVER_SLOT = (7.0, 3.0)   # slot in the wall, L x H (lever ~1.5-2 mm wide, travel 2-4 mm)

# ---------------- reset ----------------
RESET_HOLE_D = 2.2

# ---------------- feet ----------------
FOOT_D = 10.5          # recess for 10 mm self-adhesive bumpons
FOOT_DEPTH = 1.0
