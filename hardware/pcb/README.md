# SwimPower carrier PCB (v0.2)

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
     50 × 64 mm · 2 mm gaps between boards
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
| Board outline | 50 × 64 mm | `BOARD_W/H` |
| XIAO row spacing | 17.78 mm (Seeed) | `XIAO_ROW_PITCH` |
| Gap between module bodies | **2.0 mm** | `BOARD_GAP` |
| Header style | female on carrier + modules, male–male interconnect | — |

## Regenerate / fab

```bash
python3 hardware/pcb/generate_pcb.py
```

Open `swim-power-carrier.kicad_pro` in **KiCad 10** (file format `20260206`).

The board ships with footprints + nets (ratsnest) but **no pre-routed
tracks** — use KiCad’s interactive router (Spread / Push-and-Shove), then:

1. Optional: add a GND zone on `B.Cu` and refill
2. **Inspect → DRC**
3. **File → Fabrication Outputs → Gerbers** (+ drill) into `gerbers/`

Suggested fab: 2-layer, 1.6 mm, HASL, green soldermask.
