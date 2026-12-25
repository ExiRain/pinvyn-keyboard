# Pinvyn firmware for v0.1

ZMK configuration for both halves. **It compiles, but it has not run on real controllers yet** (checked 2026-12-23 with
the versions pinned in `config/west.yml`).

- Left half: 30 keys, two scroll wheels, display, USB and Bluetooth. This is the half that talks to the computer.
- Right half: 43 keys and the trackball. It only talks to the left half, through the cable.
- Pins and matrix are the ones in [docs/wiring.md](../docs/wiring.md).

Without a display, build the left half with `-DSHIELD="pinvyn_left" -DCONFIG_ZMK_DISPLAY=n` (tested, it compiles too).

## Keys that were added to the Fn layer

They are proposals and easy to change in `boards/shields/pinvyn/pinvyn.keymap`.

| Hold Fn + | Gives |
|---|---|
| Q / W / E | Bluetooth device 1 / 2 / 3 |
| T | Switch between USB and Bluetooth |
| Del | Forget the current Bluetooth device |
| Left mouse button | Middle click |
| Esc / Bksp | Put the left / right half into flashing mode |

## Build on your own computer

Needs the ZMK toolchain: <https://zmk.dev/docs/development/local-toolchain/setup>. Use a separate folder for the build,
because ZMK downloads about 2 GB of sources into it:

```
REPO=~/pinvyn-keyboard            # where this repository is
mkdir ~/pinvyn-build && cd ~/pinvyn-build
cp -r $REPO/firmware/config .
west init -l config
west update
west zephyr-export
export ZEPHYR_TOOLCHAIN_VARIANT=zephyr
west build -p -s zmk/app -d build/left -b nice_nano//zmk -- \
  -DSHIELD="pinvyn_left nice_view_adapter nice_view" -DZMK_EXTRA_MODULES="$REPO/firmware"
west build -p -s zmk/app -d build/right -b nice_nano//zmk -- \
  -DSHIELD="pinvyn_right" -DZMK_EXTRA_MODULES="$REPO/firmware"
```

Copy `build/<half>/zephyr/zmk.uf2` onto the controller. A clone board goes into flashing mode when RST is connected to
GND twice within half a second.

## Worth knowing

- The cable link is new in ZMK. If characters get lost, try `CONFIG_ZMK_SPLIT_WIRED_UART_MODE_INTERRUPT=y` on both halves.
- `nfct-pins-as-gpios` in `pinvyn.dtsi` must stay: two key columns use the pins reserved for NFC.
- If a wheel scrolls the wrong way, swap its two bindings in the keymap. If the pointer moves the wrong way, see the
  input processors in the ZMK documentation.
