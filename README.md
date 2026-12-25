# Pinvyn keyboard

This is my first keyboard, inspired by many, my wrist pain also calling for it.

Pinvyn is a split keyboard for coding and writing, with a thumb trackball on the right half and two scroll wheels on the left. The layout stays close to a standard keyboard so there is little to relearn.

**Status (2026-12-25):** the first prototype (v0.1) is designed: layout, printed case, ball holder, wiring plan and firmware. Nothing has been ordered or built yet.

![Pinvyn v0.1 layout](layout/pinvyn-v0.1-layout.svg)

## v0.1 in short

- 73 keys: 30 on the left half, 43 on the right, full-height MX switches, column stagger.
- A 2u Space on each half and a 2u Enter.
- Both halves tilted by 5 degrees, centre edge high.
- 34 mm trackball under the right thumb, mouse buttons next to the H column.
- Two scroll wheels on the left half, one for up/down and one for left/right.
- Hold-Fn layer key on each half; the number row becomes F1 to F12.
- A cable between the halves; USB or Bluetooth to the computer; one battery in the left half.
- One small low-power display on the left half for battery status.
- ZMK firmware.
- Hand-wired first, in a 3D-printed case. A real PCB follows once the prototype has been used.

## Repository

| Path | What it holds |
|---|---|
| [docs/HANDOFF.md](docs/HANDOFF.md) | Build guide and handoff: start here to continue the project |
| [docs/design.md](docs/design.md) | Design decisions, the reasons behind them and the open questions |
| [docs/wiring.md](docs/wiring.md) | Wiring plan for v0.1: key matrix, controller pins, diagrams |
| [docs/bom.md](docs/bom.md) | Parts, shops, prices and the order in which to buy |
| [layout/pinvyn-v0.1-layout.json](layout/pinvyn-v0.1-layout.json) | Key and part positions per half |
| [layout/pinvyn-v0.1-layout.svg](layout/pinvyn-v0.1-layout.svg) | Layout drawing |
| [layout/pinvyn-v0.1-paper-test.pdf](layout/pinvyn-v0.1-paper-test.pdf) | Both halves in real size, to try the layout on paper |
| [case/README.md](case/README.md) | Printed case, ball holder and scroll wheels: files, print settings, screws |
| [firmware/README.md](firmware/README.md) | ZMK configuration for both halves |
| [logo/pinvyn-logo.svg](logo/pinvyn-logo.svg) | Logo as a vector file |
| [layout/generate_layout.py](layout/generate_layout.py) | Script that produces both layout files |

## Next steps

1. Ask what the printed case costs, and buy the three test parts in [docs/bom.md](docs/bom.md). Check that the link between the halves and the trackball work.
2. Buy the rest, push the switches into the printed case, wire them by hand, flash and use it.
3. Adjust the layout, then design and order the PCB.

## License

**Hardware** (PCB files, case STLs, Ergogen config, schematics)
© 2026 ExiledRain — [CC BY-NC-SA 4.0](LICENSE-HARDWARE)
Commercial use requires explicit written permission from the author.

**Firmware** (ZMK config, keymaps)
© 2026 ExiledRain — [MIT](LICENSE-FIRMWARE)

**Third-party parts** in `case/third_party/` keep their own licences: the trackball mount by badjeff (CERN-OHL-P v2) and
the scroll wheel by Taro Hayashi (CC BY 4.0). The ball holder is a modified version of badjeff's mount.
