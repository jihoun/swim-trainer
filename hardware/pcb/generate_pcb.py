#!/usr/bin/env python3
"""Generate the SwimPower carrier KiCad 8 project (schematic + PCB).

Layout matches hardware/pcb/ref/layout-photo.jpg:
  top → bottom: HX711 left cell, HX711 right cell, XIAO (USB down)
  left edge: 9× 2.54 mm screw terminals (2P/3P/4P mix)
             (4 cell L + 4 cell R + 1 shared GND)
             Coupang: https://www.coupang.com/vp/products/7944938338
             Title: 2.54mm / 0.1" pitch, 150V 6A — NOT KF301 5.0 mm

HX711 digital silkscreen on the real XFW boards (top→bottom):
  GND, DT, SCK, VCC  — NOT the older wiring-SVG order.
"""

from __future__ import annotations

import uuid
from pathlib import Path

OUT = Path(__file__).resolve().parent
PROJECT = "swim-power-carrier"


def uid() -> str:
    # KiCad 10 expects dashed UUID strings.
    return str(uuid.uuid4())


# ---------------------------------------------------------------------------
# Geometry (mm) — refined from ref/layout-photo.jpg on a 1 cm mat
# ---------------------------------------------------------------------------

# Carrier: modules in a column (~25 mm wide) + terminal strip on the left
BOARD_W = 50.0
EDGE_MARGIN = 3.5  # copper/board edge clearance below XIAO USB / above top HX711
BOARD_GAP = 2.0  # air gap between module bodies (user request)

# Seeed XIAO ESP32-S3
XIAO_ROW_PITCH = 17.78
XIAO_PIN_PITCH = 2.54
XIAO_PINS = 7
XIAO_BODY_H = 21.0  # along Y with USB on the short edge (Seeed)

# XFW-HX711 (photo ≈ 25 × 16 mm body; pins on long edges)
HX_ROW_PITCH = 20.0  # left↔right header centres (measured)
HX_PIN_PITCH = 2.54  # along-column pin pitch (measured)
HX_BODY_W = 25.0
HX_BODY_H = 16.0

# Screw terminals (Coupang 7944938338): "2.54mm 0.1인치 피치 … 2P 3P 4P … 150V 6A"
# Not KF301 (those are 5.0 mm / 300V 16A).
TB_PITCH = 2.54
TB_PINS = 9  # 4 + 4 + 1 shared GND; use any mix of 2/3/4-pin blocks

M3_DRILL = 3.2
M3_INSET = 4.5  # keep clear of the terminal strip

# Headers: female sockets on the carrier (and on the modules); interconnect with
# male–male pin strips the user already has. Same 2.54 mm thru-hole pattern.

# Placement (board origin = bottom-left, Y up) — stack bottom→top:
#   XIAO (USB ↓) · 2 mm · HX711 R · 2 mm · HX711 L
COL_X = 31.0
TB_X = 9.0

_xiao_y0 = EDGE_MARGIN  # bottom edge of XIAO body
XIAO_XY = (COL_X, _xiao_y0 + XIAO_BODY_H / 2)
_hx_r_y0 = _xiao_y0 + XIAO_BODY_H + BOARD_GAP
HX_R_XY = (COL_X, _hx_r_y0 + HX_BODY_H / 2)
_hx_l_y0 = _hx_r_y0 + HX_BODY_H + BOARD_GAP
HX_L_XY = (COL_X, _hx_l_y0 + HX_BODY_H / 2)
BOARD_H = _hx_l_y0 + HX_BODY_H + EDGE_MARGIN


NETS = {
    0: "",
    1: "GND",
    2: "3V3",
    3: "L_SCK",
    4: "L_DT",
    5: "R_SCK",
    6: "R_DT",
    7: "L_E+",
    8: "L_E-",
    9: "L_A+",
    10: "L_A-",
    11: "R_E+",
    12: "R_E-",
    13: "R_A+",
    14: "R_A-",
}


def pad_thru(num, x, y, *, drill=1.0, size=1.7, net=None, net_name=None) -> str:
    net_s = f'\n		(net {net} "{net_name}")' if net is not None and net_name else ""
    # KiCad 10: layer names must be quoted; do not emit (tee …).
    return f"""		(pad "{num}" thru_hole circle
			(at {x:.4f} {y:.4f})
			(size {size} {size})
			(drill {drill})
			(layers "*.Cu" "*.Mask")
			(remove_unused_layers no){net_s}
		)"""


def pad_rect_thru(num, x, y, *, drill=1.2, w=2.2, h=2.2, net=None, net_name=None) -> str:
    net_s = f'\n		(net {net} "{net_name}")' if net is not None and net_name else ""
    return f"""		(pad "{num}" thru_hole roundrect
			(at {x:.4f} {y:.4f})
			(size {w} {h})
			(drill {drill})
			(layers "*.Cu" "*.Mask")
			(remove_unused_layers no)
			(roundrect_rratio 0.15){net_s}
		)"""


def silk_text(x, y, text, *, size=1.0, thickness=0.15) -> str:
    # KiCad 10: (at x y [angle]) — no "unlocked" token inside at.
    return f"""  (gr_text "{text}"
    (at {x:.4f} {y:.4f} 0)
    (layer "F.SilkS")
    (uuid "{uid()}")
    (effects (font (size {size} {size}) (thickness {thickness})))
  )"""


def silk_line(x1, y1, x2, y2, width=0.15) -> str:
    return f"""  (gr_line
    (start {x1:.4f} {y1:.4f})
    (end {x2:.4f} {y2:.4f})
    (stroke (width {width}) (type solid))
    (layer "F.SilkS")
    (uuid "{uid()}")
  )"""


def edge_line(x1, y1, x2, y2) -> str:
    return f"""  (gr_line
    (start {x1:.4f} {y1:.4f})
    (end {x2:.4f} {y2:.4f})
    (stroke (width 0.1) (type solid))
    (layer "Edge.Cuts")
    (uuid "{uid()}")
  )"""


def track(x1, y1, x2, y2, net, width=0.35, layer="F.Cu") -> str:
    return f"""  (segment
    (start {x1:.4f} {y1:.4f})
    (end {x2:.4f} {y2:.4f})
    (width {width})
    (layer "{layer}")
    (net {net})
    (uuid "{uid()}")
  )"""


def via(x, y, net) -> str:
    return f"""  (via
    (at {x:.4f} {y:.4f})
    (size 0.8)
    (drill 0.4)
    (layers "F.Cu" "B.Cu")
    (net {net})
    (uuid "{uid()}")
  )"""


def zone_fill(net, net_name, layer, margin=0.8) -> str:
    x0, y0 = margin, margin
    x1, y1 = BOARD_W - margin, BOARD_H - margin
    return f"""  (zone
    (net {net})
    (net_name "{net_name}")
    (layer "{layer}")
    (uuid "{uid()}")
    (hatch edge 0.5)
    (connect_pads (clearance 0.4))
    (min_thickness 0.25)
    (filled_areas_thickness no)
    (fill yes (thermal_gap 0.5) (thermal_bridge_width 0.5))
    (polygon
      (pts
        (xy {x0:.4f} {y0:.4f})
        (xy {x1:.4f} {y0:.4f})
        (xy {x1:.4f} {y1:.4f})
        (xy {x0:.4f} {y1:.4f})
      )
    )
  )"""


def net_class_block() -> str:
    lines = ['  (net 0 "")']
    for i, name in NETS.items():
        if i:
            lines.append(f'  (net {i} "{name}")')
    return "\n".join(lines)


def route_manhattan(a, b, net, *, width=0.4, layer="F.Cu", bend="hv") -> list[str]:
    x1, y1 = a
    x2, y2 = b
    if abs(x1 - x2) < 0.01 or abs(y1 - y2) < 0.01:
        return [track(x1, y1, x2, y2, net, width, layer)]
    mid = (x2, y1) if bend == "hv" else (x1, y2)
    return [
        track(x1, y1, mid[0], mid[1], net, width, layer),
        track(mid[0], mid[1], x2, y2, net, width, layer),
    ]


def route_poly(pts: list[tuple[float, float]], net: int, *, width: float = 0.4, layer: str = "F.Cu") -> list[str]:
    out: list[str] = []
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        out.append(track(x1, y1, x2, y2, net, width, layer))
    return out


def build_xiao(at_x, at_y):
    """USB faces −Y. Left col bottom→top: 5V,GND,3V3,D10,D9,D8,D7
    Right col bottom→top: D0,D1,D2,D3,D4,D5,D6
    """
    left_x = at_x - XIAO_ROW_PITCH / 2
    right_x = at_x + XIAO_ROW_PITCH / 2
    y0 = at_y - (XIAO_PINS - 1) * XIAO_PIN_PITCH / 2

    left = [("5V", None), ("GND", 1), ("3V3", 2), ("D10", None), ("D9", None), ("D8", None), ("D7", None)]
    right = [("D0", 3), ("D1", 4), ("D2", 5), ("D3", 6), ("D4", None), ("D5", None), ("D6", None)]

    pads, coords = [], {}
    for i, (name, net) in enumerate(left):
        x, y = left_x, y0 + i * XIAO_PIN_PITCH
        coords[name] = (x, y)
        pads.append(pad_thru(name, x - at_x, y - at_y, net=net, net_name=NETS.get(net)))
    for i, (name, net) in enumerate(right):
        x, y = right_x, y0 + i * XIAO_PIN_PITCH
        coords[name] = (x, y)
        pads.append(pad_thru(name, x - at_x, y - at_y, net=net, net_name=NETS.get(net)))

    bh = (XIAO_PINS - 1) * XIAO_PIN_PITCH + 6.0
    bw = XIAO_ROW_PITCH + 2.0
    extras = [
        silk_text(at_x, at_y + bh / 2 + 1.2, "U1 XIAO (female)", size=0.85),
        silk_text(at_x, at_y - bh / 2 - 1.0, "USB ↓", size=0.85),
        silk_text(left_x - 2.0, coords["GND"][1], "GND", size=0.6),
        silk_text(left_x - 2.0, coords["3V3"][1], "3V3", size=0.6),
        silk_text(right_x + 2.0, coords["D0"][1], "D0", size=0.6),
        silk_text(right_x + 2.0, coords["D1"][1], "D1", size=0.6),
        silk_text(right_x + 2.0, coords["D2"][1], "D2", size=0.6),
        silk_text(right_x + 2.0, coords["D3"][1], "D3", size=0.6),
        silk_line(at_x - bw / 2, at_y - bh / 2, at_x + bw / 2, at_y - bh / 2),
        silk_line(at_x + bw / 2, at_y - bh / 2, at_x + bw / 2, at_y + bh / 2),
        silk_line(at_x + bw / 2, at_y + bh / 2, at_x - bw / 2, at_y + bh / 2),
        silk_line(at_x - bw / 2, at_y + bh / 2, at_x - bw / 2, at_y - bh / 2),
    ]
    fp = f"""  (footprint "Socket_XIAO_ESP32S3"
    (layer "F.Cu")
    (uuid "{uid()}")
    (at {at_x:.4f} {at_y:.4f})
    (property "Reference" "U1" (at 0 0 0) (layer "F.Fab") (uuid "{uid()}")
      (effects (font (size 1 1) (thickness 0.15))))
    (property "Value" "XIAO_ESP32S3" (at 0 0 0) (layer "F.Fab") (uuid "{uid()}")
      (effects (font (size 1 1) (thickness 0.15))))
    (attr through_hole)
{chr(10).join(pads)}
  )"""
    return fp, coords, extras


def build_hx711(ref, at_x, at_y, *, e_plus, e_minus, a_plus, a_minus, sck, dt, title):
    """Analog LEFT top→bottom: E+, E−, A−, A+, B−, B+
    Digital RIGHT top→bottom: GND, DT, SCK, VCC  (real XFW silkscreen)
    """
    analog = [("E+", e_plus), ("E-", e_minus), ("A-", a_minus), ("A+", a_plus), ("B-", None), ("B+", None)]
    digital = [("GND", 1), ("DT", dt), ("SCK", sck), ("VCC", 2)]

    ay0 = at_y + (len(analog) - 1) * HX_PIN_PITCH / 2  # top pin
    # Align digital so GND is at same Y as E+ (top of module silk)
    ax = at_x - HX_ROW_PITCH / 2
    dx = at_x + HX_ROW_PITCH / 2

    pads, coords = [], {}
    for i, (name, net) in enumerate(analog):
        x, y = ax, ay0 - i * HX_PIN_PITCH
        coords[name] = (x, y)
        pads.append(pad_thru(name, x - at_x, y - at_y, net=net, net_name=NETS.get(net)))
    for i, (name, net) in enumerate(digital):
        x, y = dx, ay0 - i * HX_PIN_PITCH
        coords[name] = (x, y)
        pads.append(pad_thru(name, x - at_x, y - at_y, net=net, net_name=NETS.get(net)))

    extras = [
        silk_text(at_x, at_y + HX_BODY_H / 2 + 1.3, f"{title} (female)", size=0.8),
        silk_text(ax - 1.8, coords["E+"][1], "E+", size=0.55),
        silk_text(dx + 1.8, coords["GND"][1], "GND", size=0.55),
        silk_text(dx + 1.8, coords["VCC"][1], "VCC", size=0.55),
        silk_line(at_x - HX_BODY_W / 2, at_y - HX_BODY_H / 2, at_x + HX_BODY_W / 2, at_y - HX_BODY_H / 2),
        silk_line(at_x + HX_BODY_W / 2, at_y - HX_BODY_H / 2, at_x + HX_BODY_W / 2, at_y + HX_BODY_H / 2),
        silk_line(at_x + HX_BODY_W / 2, at_y + HX_BODY_H / 2, at_x - HX_BODY_W / 2, at_y + HX_BODY_H / 2),
        silk_line(at_x - HX_BODY_W / 2, at_y + HX_BODY_H / 2, at_x - HX_BODY_W / 2, at_y - HX_BODY_H / 2),
    ]
    fp = f"""  (footprint "Socket_HX711_XFW"
    (layer "F.Cu")
    (uuid "{uid()}")
    (at {at_x:.4f} {at_y:.4f})
    (property "Reference" "{ref}" (at 0 0 0) (layer "F.Fab") (uuid "{uid()}")
      (effects (font (size 1 1) (thickness 0.15))))
    (property "Value" "HX711" (at 0 0 0) (layer "F.Fab") (uuid "{uid()}")
      (effects (font (size 1 1) (thickness 0.15))))
    (attr through_hole)
{chr(10).join(pads)}
  )"""
    return fp, coords, extras


def build_terminals_9(at_x: float, y_top: float):
    """9× 2.54 mm screw terminals along −Y from y_top.

    Pin order top→bottom matches HX711 analog silk:
      1–4  Cell L: E+ E− A− A+   (red blk wht grn)
      5–8  Cell R: E+ E− A− A+
      9    GND shared (both shields)
    """
    labels = [
        ("L_E+", 7, "E+"),
        ("L_E-", 8, "E-"),
        ("L_A-", 10, "A-"),
        ("L_A+", 9, "A+"),
        ("R_E+", 11, "E+"),
        ("R_E-", 12, "E-"),
        ("R_A-", 14, "A-"),
        ("R_A+", 13, "A+"),
        ("GND", 1, "GND"),
    ]
    # Centre the strip on the footprint origin for KiCad
    span = (TB_PINS - 1) * TB_PITCH
    at_y = y_top - span / 2
    pads, coords = [], {}
    for i, (key, net, silk) in enumerate(labels):
        x, y = at_x, y_top - i * TB_PITCH
        coords[key] = (x, y)
        pads.append(
            pad_rect_thru(
                str(i + 1), x - at_x, y - at_y,
                drill=1.0, w=1.8, h=1.8,
                net=net, net_name=NETS[net],
            )
        )

    extras = [
        silk_text(at_x, y_top + 3.2, "LOAD CELLS", size=0.9),
        silk_text(at_x - 3.8, y_top - 1.5 * TB_PITCH, "L", size=1.1),
        silk_text(at_x - 3.8, y_top - 5.5 * TB_PITCH, "R", size=1.1),
    ]
    for key, (_n, silk) in [(k, (n, s)) for k, n, s in labels]:
        x, y = coords[key]
        extras.append(silk_text(at_x + 3.6, y, silk, size=0.65))

    # Colour hints (tiny)
    extras += [
        silk_text(at_x + 3.6, coords["L_E+"][1] + 1.6, "red", size=0.45),
        silk_text(at_x + 3.6, coords["L_E-"][1] + 1.6, "blk", size=0.45),
        silk_text(at_x + 3.6, coords["L_A-"][1] + 1.6, "wht", size=0.45),
        silk_text(at_x + 3.6, coords["L_A+"][1] + 1.6, "grn", size=0.45),
        silk_text(at_x + 3.6, coords["GND"][1] + 1.6, "shields", size=0.45),
    ]

    tw, th = 8.0, span + 6.0
    extras += [
        silk_line(at_x - tw / 2, at_y - th / 2, at_x + tw / 2, at_y - th / 2),
        silk_line(at_x + tw / 2, at_y - th / 2, at_x + tw / 2, at_y + th / 2),
        silk_line(at_x + tw / 2, at_y + th / 2, at_x - tw / 2, at_y + th / 2),
        silk_line(at_x - tw / 2, at_y + th / 2, at_x - tw / 2, at_y - th / 2),
        # Group separators between L / R / GND (after each cell's A+)
        silk_line(at_x - tw / 2, coords["L_A+"][1] - TB_PITCH / 2, at_x + tw / 2, coords["L_A+"][1] - TB_PITCH / 2, 0.2),
        silk_line(at_x - tw / 2, coords["R_A+"][1] - TB_PITCH / 2, at_x + tw / 2, coords["R_A+"][1] - TB_PITCH / 2, 0.2),
    ]

    fp = f"""  (footprint "Terminal_2.54mm_9pin"
    (layer "F.Cu")
    (uuid "{uid()}")
    (at {at_x:.4f} {at_y:.4f})
    (property "Reference" "J1" (at 0 0 0) (layer "F.Fab") (uuid "{uid()}")
      (effects (font (size 1 1) (thickness 0.15))))
    (property "Value" "ScrewTerm_2.54_9pin" (at 0 0 0) (layer "F.Fab") (uuid "{uid()}")
      (effects (font (size 1 1) (thickness 0.15))))
    (attr through_hole)
{chr(10).join(pads)}
  )"""
    return fp, coords, extras


def build_cap(ref, at_x, at_y):
    pads = [
        pad_thru("1", -1.27, 0, drill=0.8, size=1.4, net=2, net_name="3V3"),
        pad_thru("2", 1.27, 0, drill=0.8, size=1.4, net=1, net_name="GND"),
    ]
    extras = [silk_text(at_x, at_y - 2.0, f"{ref} 100n", size=0.7)]
    fp = f"""  (footprint "C_Axial_2.54"
    (layer "F.Cu")
    (uuid "{uid()}")
    (at {at_x:.4f} {at_y:.4f})
    (property "Reference" "{ref}" (at 0 0 0) (layer "F.Fab") (uuid "{uid()}")
      (effects (font (size 0.8 0.8) (thickness 0.12))))
    (property "Value" "100n" (at 0 0 0) (layer "F.Fab") (uuid "{uid()}")
      (effects (font (size 0.8 0.8) (thickness 0.12))))
    (attr through_hole)
{chr(10).join(pads)}
  )"""
    return fp, extras


def kicad_pro() -> str:
    return f"""{{
  "board": {{
    "design_settings": {{
      "defaults": {{
        "copper_line_width": 0.2,
        "silk_line_width": 0.15,
        "silk_text_size_h": 1.0,
        "silk_text_size_v": 1.0,
        "silk_text_thickness": 0.15
      }},
      "rules": {{
        "min_copper_edge_clearance": 0.3,
        "min_hole_clearance": 0.25,
        "min_track_width": 0.2,
        "min_via_diameter": 0.6,
        "min_via_drill": 0.3,
        "track_width": 0.25
      }}
    }}
  }},
  "meta": {{ "filename": "{PROJECT}.kicad_pro", "version": 1 }},
  "sheets": [["root", ""]],
  "text_variables": {{}}
}}
"""


def generate_pcb() -> str:
    # Terminal strip: pin1 (L E+) near top HX711 analog
    tb_y_top = HX_L_XY[1] + 2.5 * HX_PIN_PITCH

    parts, silk = [], []

    u1, u1c, u1s = build_xiao(*XIAO_XY)
    parts.append(u1)
    silk += u1s

    u2, u2c, u2s = build_hx711(
        "U2", *HX_L_XY,
        e_plus=7, e_minus=8, a_plus=9, a_minus=10, sck=3, dt=4,
        title="U2 HX711 L",
    )
    parts.append(u2)
    silk += u2s

    u3, u3c, u3s = build_hx711(
        "U3", *HX_R_XY,
        e_plus=11, e_minus=12, a_plus=13, a_minus=14, sck=5, dt=6,
        title="U3 HX711 R",
    )
    parts.append(u3)
    silk += u3s

    j1, j1c, j1s = build_terminals_9(TB_X, tb_y_top)
    parts.append(j1)
    silk += j1s

    c1_xy = (COL_X + HX_ROW_PITCH / 2 + 5.5, HX_L_XY[1] - 2.0)
    c2_xy = (COL_X + HX_ROW_PITCH / 2 + 5.5, HX_R_XY[1] - 2.0)
    # Keep caps on-board
    if c1_xy[0] > BOARD_W - 4:
        c1_xy = (COL_X + 2.0, HX_L_XY[1] - HX_BODY_H / 2 - 2.5)
        c2_xy = (COL_X + 2.0, HX_R_XY[1] - HX_BODY_H / 2 - 2.5)
    c1, c1s = build_cap("C1", *c1_xy)
    c2, c2s = build_cap("C2", *c2_xy)
    parts += [c1, c2]
    silk += c1s + c2s

    holes = []
    for hx, hy, href in [
        (M3_INSET, M3_INSET, "H1"),
        (BOARD_W - M3_INSET, M3_INSET, "H2"),
        (M3_INSET, BOARD_H - M3_INSET, "H3"),
        (BOARD_W - M3_INSET, BOARD_H - M3_INSET, "H4"),
    ]:
        holes.append(
            f"""  (footprint "MountingHole_M3"
    (layer "F.Cu")
    (uuid "{uid()}")
    (at {hx:.4f} {hy:.4f})
    (property "Reference" "{href}" (at 0 3.2 0) (layer "F.SilkS") (uuid "{uid()}")
      (effects (font (size 0.7 0.7) (thickness 0.1))))
    (property "Value" "M3" (at 0 -3.2 0) (layer "F.Fab") (uuid "{uid()}")
      (effects (font (size 0.7 0.7) (thickness 0.1))))
    (attr through_hole exclude_from_pos_files exclude_from_bom)
    (pad "" thru_hole circle
      (at 0 0)
      (size 5.5 5.5)
      (drill {M3_DRILL})
      (layers "*.Cu" "*.Mask")
      (remove_unused_layers no))
  )"""
        )

    outline = [
        edge_line(0, 0, BOARD_W, 0),
        edge_line(BOARD_W, 0, BOARD_W, BOARD_H),
        edge_line(BOARD_W, BOARD_H, 0, BOARD_H),
        edge_line(0, BOARD_H, 0, 0),
    ]
    title = [
        silk_text(BOARD_W / 2, BOARD_H - 1.8, "SwimPower v0.2", size=1.1, thickness=0.16),
        silk_text(BOARD_W / 2, 2.0, "female sockets · male-male pins · 2mm gaps", size=0.6),
    ]

    # Connectivity is on the pads (nets). Leave tracks for KiCad's interactive
    # router — scripted Manhattan routes kept shorting on this dense stack.
    routes: list[str] = []
    zones: list[str] = []

    return "\n".join(
        [
            '(kicad_pcb',
            '  (version 20260206)',
            '  (generator "swim-trainer-generate_pcb.py")',
            '  (generator_version "10.0")',
            "  (general (thickness 1.6) (legacy_teardrops no))",
            '  (paper "A4")',
            "  (layers",
            '    (0 "F.Cu" signal)',
            '    (31 "B.Cu" signal)',
            '    (32 "B.Adhes" user "B.Adhesive")',
            '    (33 "F.Adhes" user "F.Adhesive")',
            '    (34 "B.Paste" user)',
            '    (35 "F.Paste" user)',
            '    (36 "B.SilkS" user "B.Silkscreen")',
            '    (37 "F.SilkS" user "F.Silkscreen")',
            '    (38 "B.Mask" user)',
            '    (39 "F.Mask" user)',
            '    (44 "Edge.Cuts" user)',
            '    (45 "F.CrtYd" user "F.Courtyard")',
            '    (46 "B.CrtYd" user "B.Courtyard")',
            '    (47 "F.Fab" user)',
            '    (48 "B.Fab" user)',
            "  )",
            "  (setup",
            "    (pad_to_mask_clearance 0.0)",
            "    (allow_soldermask_bridges_in_footprints no)",
            "    (pcbplotparams",
            "      (layerselection 0x00010fc_ffffffff)",
            "      (disableapertmacros no)",
            "      (usegerberextensions no)",
            "      (usegerberattributes yes)",
            "      (usegerberadvancedattributes yes)",
            "      (creategerberjobfile yes)",
            "      (svgprecision 4)",
            '      (outputdirectory "gerbers/")',
            "    )",
            "  )",
            net_class_block(),
            *parts,
            *holes,
            *outline,
            *title,
            *silk,
            *routes,
            *zones,
            ")",
        ]
    )


def generate_schematic() -> str:
    return f"""(kicad_sch
  (version 20231120)
  (generator "swim-trainer-generate_pcb.py")
  (uuid "{uid()}")
  (paper "A4")
  (title_block
    (title "SwimPower carrier")
    (date "2026-12-13")
    (rev "0.2")
    (company "swim-trainer")
    (comment 1 "Vertical stack: HX711 L, HX711 R, XIAO — matches ref/layout-photo.jpg")
    (comment 2 "J1: 9× 2.54 mm screw terminals (Coupang 7944938338) — 4+4 cell + shared GND")
  )
  (lib_symbols)
  (text "SwimPower carrier v0.2"
    (exclude_from_sim no) (at 25 18 0)
    (effects (font (size 3 3)) (justify left bottom))
    (uuid "{uid()}")
  )
  (text "Layout (top→bottom, as photo)\\n  U2 HX711 LEFT cell\\n  U3 HX711 RIGHT cell\\n  U1 XIAO ESP32-S3 (USB down)\\n\\nHX711 digital silk (real XFW boards, top→bottom)\\n  GND, DT, SCK, VCC\\n\\nJ1 screw terminals left edge (top→bottom)\\n  1–4  Cell L: E+ E− A− A+  (red blk wht grn)\\n  5–8  Cell R: E+ E− A− A+\\n  9    GND  (both shields)\\n  Order matches HX711 analog silk.\\n\\nU1 wiring\\n  3V3 → U2.VCC, U3.VCC, C1, C2\\n  GND → U2.GND, U3.GND, J1.9\\n  D0 → U2.SCK   D1 → U2.DT\\n  D2 → U3.SCK   D3 → U3.DT\\n\\nBattery stays on XIAO BAT+/BAT− pads."
    (exclude_from_sim no) (at 25 28 0)
    (effects (font (size 1.4 1.4)) (justify left top))
    (uuid "{uid()}")
  )
  (sheet_instances (path "/" (page "1")))
)
"""


def generate_readme() -> str:
    return f"""# SwimPower carrier PCB (v0.2)

Carrier that matches the stacked layout in [`ref/layout-photo.jpg`](ref/layout-photo.jpg):
two **XFW-HX711** modules above a **Seeed XIAO ESP32-S3**, with a strip of
**2.54 mm screw terminals** on the left for the load cells.

## Layout

```
  ┌─ J1 (9× 2.54 mm screw terminals) ──┐
  │ L: E+ E− A− A+                     │
  │ R: E+ E− A− A+                     │
  │ GND (both shields)     U2 HX711 L  │
  │                        U3 HX711 R  │
  │                        U1 XIAO     │
  │                          USB ↓     │
  └────────────────────────────────────┘
     {BOARD_W:.0f} × {BOARD_H:.0f} mm · 2 mm gaps between boards
```

Wire entry on the terminals faces the **left** board edge. Modules match the
photo orientation (analog pins toward the terminals).

**Headers:** solder **female** sockets on the carrier *and* on each module.
Bridge them with **male–male** pin strips. Boards are spaced **2 mm** apart
edge-to-edge in the stack (XIAO · gap · HX711 R · gap · HX711 L).

## Terminal strip (J1)

Nine pads at **2.54 mm** (0.1") pitch — [Coupang 7944938338](https://www.coupang.com/vp/products/7944938338)
(*2.54mm 0.1인치 피치 … 2P 3P 4P … 150V 6A*). Not the larger KF301 5.0 mm
parts. Solder any mix of 2 / 3 / 4-pin blocks (e.g. 4+3+2). See
[`ref/screw-terminals.png`](ref/screw-terminals.png).

| Pin | Silk | Cell wire |
|-----|------|-----------|
| 1 | E+ | Left red |
| 2 | E− | Left black |
| 3 | A− | Left white |
| 4 | A+ | Left green |
| 5 | E+ | Right red |
| 6 | E− | Right black |
| 7 | A− | Right white |
| 8 | A+ | Right green |
| 9 | GND | Both shields |

Same order as the HX711 analog column (`E+ · E− · A− · A+`).

## HX711 pin order (from your boards)

Digital side, **top → bottom** (photo silkscreen):

`GND · DT · SCK · VCC`

Analog side, top → bottom:

`E+ · E− · A− · A+ · B− · B+`

This corrects the older wiring SVG, which had the digital column upside-down.

## MCU map (unchanged)

| XIAO | Net |
|------|-----|
| D0 | Left SCK |
| D1 | Left DT |
| D2 | Right SCK |
| D3 | Right DT |
| 3V3 | Both HX711 VCC |
| GND | Both HX711 GND + J1.9 |

## Measured

| Dimension | Value | Constant |
|-----------|-------|----------|
| HX711 header row spacing | **20.0 mm** | `HX_ROW_PITCH` |
| HX711 along-column pin pitch | **2.54 mm** | `HX_PIN_PITCH` |
| Screw terminal pitch | **2.54 mm** (Coupang 7944938338, 150V 6A) | `TB_PITCH` |

## Still optional / silk-only

| Dimension | Current value | Constant |
|-----------|---------------|----------|
| HX711 body | ~25 × 16 mm | `HX_BODY_*` (silk only) |
| Board outline | {BOARD_W:.0f} × {BOARD_H:.0f} mm | `BOARD_W/H` |
| XIAO row spacing | 17.78 mm (Seeed) | `XIAO_ROW_PITCH` |
| Gap between module bodies | **2.0 mm** | `BOARD_GAP` |
| Header style | female on carrier + modules, male–male interconnect | — |

## Regenerate / fab

```bash
python3 hardware/pcb/generate_pcb.py
```

Open `{PROJECT}.kicad_pro` in **KiCad 10** (file format `20260206`).

The board ships with footprints + nets (ratsnest) but **no pre-routed
tracks** — use KiCad’s interactive router (Spread / Push-and-Shove), then:

1. Optional: add a GND zone on `B.Cu` and refill
2. **Inspect → DRC**
3. **File → Fabrication Outputs → Gerbers** (+ drill) into `gerbers/`

Suggested fab: 2-layer, 1.6 mm, HASL, green soldermask.
"""


def generate_preview_svg() -> str:
    scale = 7.0
    pad = 24.0
    W = pad * 2 + BOARD_W * scale
    H = pad * 2 + BOARD_H * scale + 28

    def px(x, y):
        return pad + x * scale, pad + (BOARD_H - y) * scale

    def rect(cx, cy, w, h, fill, stroke="#111", sw=1.5):
        x, y = px(cx - w / 2, cy + h / 2)
        return (
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w*scale:.1f}" height="{h*scale:.1f}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}" rx="2"/>'
        )

    def text(x, y, t, size=12, fill="#111", anchor="middle"):
        sx, sy = px(x, y)
        return (
            f'<text x="{sx:.1f}" y="{sy:.1f}" font-size="{size}" text-anchor="{anchor}" '
            f'fill="{fill}" font-family="system-ui,sans-serif">{t}</text>'
        )

    tb_y_top = HX_L_XY[1] + 2.5 * HX_PIN_PITCH
    tb_h = (TB_PINS - 1) * TB_PITCH + 4
    tb_cy = tb_y_top - (TB_PINS - 1) * TB_PITCH / 2

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" width="{W:.0f}" height="{H:.0f}">',
        f'<rect width="{W}" height="{H}" fill="#f8fafc"/>',
        f'<rect x="{pad}" y="{pad}" width="{BOARD_W*scale}" height="{BOARD_H*scale}" fill="#166534" stroke="#14532d" stroke-width="2" rx="3"/>',
        text(BOARD_W / 2, BOARD_H - 2.5, "SwimPower v0.2", size=14, fill="#ecfdf5"),
        # terminals
        rect(TB_X, tb_cy, 7, tb_h, "#a3e635", "#3f6212"),
        text(TB_X, tb_y_top + 1, "J1", size=11, fill="#14532d"),
        text(TB_X, tb_cy + 8, "L 4", size=10, fill="#14532d"),
        text(TB_X, tb_cy - 2, "R 4", size=10, fill="#14532d"),
        text(TB_X, tb_cy - 12, "GND", size=10, fill="#14532d"),
        # modules
        rect(*HX_L_XY, HX_BODY_W, HX_BODY_H, "#22c55e"),
        text(HX_L_XY[0], HX_L_XY[1], "HX711 L", fill="#052e16"),
        rect(*HX_R_XY, HX_BODY_W, HX_BODY_H, "#22c55e"),
        text(HX_R_XY[0], HX_R_XY[1], "HX711 R", fill="#052e16"),
        rect(*XIAO_XY, 20, 18, "#1e293b"),
        text(XIAO_XY[0], XIAO_XY[1] + 2, "XIAO", fill="#f8fafc"),
        text(XIAO_XY[0], XIAO_XY[1] - 5, "USB ↓", size=10, fill="#94a3b8"),
    ]
    for hx, hy in [
        (M3_INSET, M3_INSET),
        (BOARD_W - M3_INSET, M3_INSET),
        (M3_INSET, BOARD_H - M3_INSET),
        (BOARD_W - M3_INSET, BOARD_H - M3_INSET),
    ]:
        sx, sy = px(hx, hy)
        parts.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="8" fill="#e5e7eb" stroke="#6b7280"/>')

    parts.append(
        text(
            BOARD_W / 2,
            -3.5,
            "Stacked like photo · 9× 2.54 mm terminals · HX digital GND/DT/SCK/VCC",
            size=11,
            fill="#64748b",
        )
    )
    parts.append("</svg>")
    return "\n".join(parts)


def main() -> None:
    (OUT / f"{PROJECT}.kicad_pcb").write_text(generate_pcb())
    (OUT / f"{PROJECT}.kicad_sch").write_text(generate_schematic())
    (OUT / f"{PROJECT}.kicad_pro").write_text(kicad_pro())
    (OUT / "README.md").write_text(generate_readme())
    (OUT / "preview.svg").write_text(generate_preview_svg())
    print(f"Wrote v0.2 KiCad project to {OUT}")


if __name__ == "__main__":
    main()
