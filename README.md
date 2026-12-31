# swim-trainer

A DIY dryland swim trainer with a **swim power meter**: lie on a bench, pull on
resistance bands, and get live **propulsive watts, stroke rate and left/right
balance** on a Garmin watch, Zwift or any app that reads a bike power meter.

I'm [Nicolas](https://www.jihoun.com), a software engineer and triathlete in
Seoul. The trainer I wanted, [ZWIM](https://www.zwim.com) (ex-ZEN8), doesn't ship
to Korea. So I'm building my own from off-the-shelf parts, plus an ESP32 that
pretends to be a dual-sided cycling power meter.

**It's a work in progress, and [contributions are welcome](CONTRIBUTING.md)**,
with or without the hardware.

<!-- TODO: add a photo or short GIF of the real setup here -->

## How it works

```
 door anchor
   ├─ load cell L ─ band L ─ paddle L ─┐
   └─ load cell R ─ band R ─ paddle R ─┤  swimmer lying on the bench
                                       │
 load cells → 2× HX711 → ESP32 → BLE Cycling Power Service (0x1818)
                                   ├─ Instantaneous power  = propulsive watts
                                   ├─ Pedal power balance  = left/right split
                                   └─ Crank revolutions    = stroke cycles (cadence)
```

The key idea: a band's tension depends only on how far it is stretched. Once
each band is calibrated (force vs stretch), the force signal alone gives the
stretch, the hand speed along the band and the work done per stroke. No
motion sensor is needed. See [docs/03-power-model.md](docs/03-power-model.md).

## Repository layout

| Path                                                         | What's in it                                              |
| ------------------------------------------------------------ | --------------------------------------------------------- |
| [docs/01-background.md](docs/01-background.md)               | ZWIM / ZEN8 reference product and why this project exists |
| [docs/02-bench.md](docs/02-bench.md)                         | Bench requirements and what to buy in Korea               |
| [docs/03-power-model.md](docs/03-power-model.md)             | Physics: force → stretch → work → watts; stroke detection |
| [docs/04-hardware.md](docs/04-hardware.md)                   | Parts list, wiring, assembly, safety                      |
| [docs/05-ble-cycling-power.md](docs/05-ble-cycling-power.md) | How swim metrics map onto the BLE Cycling Power profile   |
| [docs/06-dev-setup.md](docs/06-dev-setup.md)                 | macOS toolchain, flashing, calibration workflow           |
| [docs/07-hx711-right-troubleshoot.md](docs/07-hx711-right-troubleshoot.md) | Multimeter checklist when the right HX711 misbehaves |
| [hardware/pcb/](hardware/pcb/)                               | Carrier PCB (XIAO + 2× HX711 + load-cell terminals)       |
| [firmware/](firmware/)                                       | PlatformIO project for the Seeed XIAO ESP32-S3            |
| [firmware/lib/swimpower/](firmware/lib/swimpower/)           | Hardware-independent power math (unit-tested on the host) |
| [tools/calibrate_band.py](tools/calibrate_band.py)           | Fits a band's force/stretch table from measurements       |

## Status

- [x] Concept, physics model and BLE mapping
- [x] Firmware skeleton: dual HX711, band model, stroke detection, BLE power meter
- [x] Host unit tests for the power math
- [x] Hardware ordered and assembled
- [ ] Load cells calibrated, bands calibrated
- [ ] Stroke detection thresholds tuned on real pulls
- [ ] Paired with Garmin / Zwift

## Quick start

```bash
cd firmware
pio run -t upload          # flash over USB-C
pio device monitor         # serial console: commands, live CSV
```

Then follow the calibration steps in [docs/06-dev-setup.md](docs/06-dev-setup.md).

No hardware yet? The power math has unit tests that run on your computer:

```bash
cd firmware
pio test -e native
```

## Safety

You are pulling hard on stretched rubber attached to a door. If a band or anchor
fails, it whips back towards your face. Read the safety notes in
[docs/04-hardware.md](docs/04-hardware.md) first, inspect your bands, and build
and use this at your own risk.

## Accuracy

The band tables in the firmware are placeholders until you calibrate your own
bands. Even then, use the watts to follow your own progress. They can't be
compared with other trainers or with swimming in water.

## License

- Code and docs: [MIT](LICENSE)
- Hardware design files in `hardware/`: [CERN-OHL-P-2.0](hardware/LICENSE)

This is an independent project. It is not affiliated with or endorsed by ZWIM,
Garmin or Zwift, whose names belong to their owners.
