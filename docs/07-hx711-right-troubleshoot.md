# Right HX711 / load cell troubleshooting

Use when serial `rate` shows left ~10–80 samples/s but right in the
thousands (DOUT floating / not converting), or when `cal R` sees no load.

Power **off** for continuity and resistance. Power **on** for voltage.
Use the working **left** side as the reference when a value isn’t exact.

Pin map (from [04-hardware.md](04-hardware.md)):

| XIAO | GPIO | Right HX711 |
|---|---|---|
| 3V3 | — | VCC (and VDD if present) |
| GND | — | GND |
| D2 | GPIO3 | SCK |
| D3 | GPIO4 | DT / DOUT |

Load cell colours (confirm on your cell’s label): Red→E+, Black→E−,
Green→A+, White→A−, shield→GND.

---

## 1. Power & digital (most likely)

Matches the ~19k samples/s symptom.

| # | Probe | Mode | Expected |
|---|---|---|---|
| 1 | XIAO **3V3** ↔ HX711 **R VCC** (and **VDD** if present) | Continuity (Ω / beep) | Beep / near **0 Ω** |
| 2 | XIAO **GND** ↔ HX711 **R GND** | Continuity | Beep / near **0 Ω** |
| 3 | XIAO **D2** ↔ HX711 **R SCK** | Continuity | Beep / near **0 Ω** |
| 4 | XIAO **D3** ↔ HX711 **R DT/DOUT** | Continuity | Beep / near **0 Ω** |
| 5 | HX711 **R VCC** ↔ **GND** (power **on**) | DC V | **~3.3 V** (same as left) |
| 6 | HX711 **R DT** ↔ **GND** (power **on**, idle) | DC V | Mostly **high (~3 V)**; not stuck at 0 or floating randomly vs left |
| 7 | HX711 **R SCK** ↔ **GND** (power **on**) | DC V | Mostly **low (~0 V)** when idle (same ballpark as left) |

If #1–#5 fail, stop there — that alone explains the right-side fault.

---

## 2. Load cell → HX711 R (bridge)

Power **off**. Compare each reading to the **left** cell.

| # | Probe | Mode | Expected |
|---|---|---|---|
| 8 | Cell **Red** ↔ HX711 **E+** | Continuity | Beep |
| 9 | Cell **Black** ↔ HX711 **E−** | Continuity | Beep |
| 10 | Cell **Green** ↔ HX711 **A+** | Continuity | Beep |
| 11 | Cell **White** ↔ HX711 **A−** | Continuity | Beep |
| 12 | Cell **Red** ↔ **Black** (at cell or E+/E−) | Resistance | Typically **~350 Ω or ~1 kΩ**; **match left** |
| 13 | Cell **Green** ↔ **White** | Resistance | Similar order to #12; **match left** |
| 14 | **Red** ↔ **Green**, **Red** ↔ **White**, etc. | Resistance | Roughly **half of #12**; all four arms similar; **match left** |
| 15 | Any signal wire ↔ shield/GND | Resistance | **Open** (not shorted) |

---

## 3. After wiring looks good

| # | Check | Expected |
|---|---|---|
| 16 | Serial `rate` | **R ≈ L** (both ~10–80 samples/s, not thousands) |
| 17 | Hang 3 kg on right → `status` | **R force rises** above 0 (then `cal R 3.0` → `save`) |

**Quick isolation:** move the known-good left HX711 onto **D2/D3**. If
`rate` for R becomes normal, the right module or its cable is bad; if it
stays wild, the fault is on the XIAO **D2/D3** side.
