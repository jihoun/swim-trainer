# Contributing

Thanks for taking a look. This is a personal project, built by one triathlete
who couldn't buy the trainer he wanted in Korea. Help is welcome, and you don't
need the hardware to be useful.

## Ways to help

**Without any hardware**

- Improve the power math in `firmware/lib/swimpower`. It is plain C++ with unit
  tests that run on your computer.
- Improve the docs. If something confused you, that is a bug.
- Find equivalent parts in your country. The parts list only covers Korea today.

**With stretch cords and a luggage scale**

- Measure your band and share the numbers with the
  [band calibration form](../../issues/new?template=band-calibration.yml).
  Real curves would replace the placeholder tables in `firmware/src/bands.h`.

**With the full build**

- Share recordings of real pulls, to tune stroke detection.
- Test pairing with watches and apps, and tell us what works.
- Review or route the carrier PCB in `hardware/pcb`.

## Getting started

Run the unit tests first. No hardware needed:

```bash
pip install platformio
cd firmware
pio test -e native
```

Build the firmware without a board connected:

```bash
pio run
```

Flashing, calibration and serial commands are in
[docs/06-dev-setup.md](docs/06-dev-setup.md).

## Sending a change

1. For anything bigger than a small fix, open an issue first, so nobody works on
   something that won't be merged.
2. Fork the repo and create a branch.
3. Keep one topic per pull request.
4. Add or update a unit test when you change `lib/swimpower`.
5. Say what you tested: host tests only, on the bench, or with real pulls.

Some conventions that keep the code easy to follow:

- `lib/swimpower` has no Arduino code, so it can be tested on a computer.
  Anything that touches pins, Bluetooth or serial goes in `src/`.
- Use SI units inside the code (metres, newtons, joules) and put the unit in the
  name when it isn't obvious, such as `force_n` or `duration_ms`.
- Settings live in `src/app_config.h`.
- When behavior changes, update the matching page in `docs/`.

## Safety

A band or anchor that fails under load whips back towards your face. Read the
safety notes in [docs/04-hardware.md](docs/04-hardware.md) before you pull on
anything. Changes to the parts between the door and the paddle need a note on
the load they were tested with.

## Being decent

Be kind, assume good intentions, and criticise ideas rather than people.
Comments that make others feel unwelcome will be removed.

## License of your contributions

By contributing, you agree that your work is shared under the license of the
folder it goes in: MIT for code and docs, CERN-OHL-P-2.0 for `hardware/`. Only
submit work that is yours to share. That includes photos: please don't add
pictures copied from shop listings.
