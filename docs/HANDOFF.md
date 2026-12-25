# Pinvyn v0.1 build guide and handoff

Written 2026-11-15, reviewed 2026-12-25. This file is the single starting point for anyone, human or AI model, who continues the project. Read it first, then `docs/design.md`, `docs/bom.md` and `layout/pinvyn-v0.1-layout.json`.

## 1. How to continue from here

- **Principle:** build the first version, see what is wrong, then fix only that. Do not optimise parts that do not exist yet.
- **Owner:** ExiledRain. Experienced Java developer, new to keyboard electronics, soldered daily about ten years ago and will manage with some guidance. Owns a resin printer (Elegoo Saturn 4 Ultra 16K) but does not want to run it at home, so parts are made by a service. Orders from the EU (Estonia).
- **Working style:** short answers. When a point is unclear, lay out the options and ask one question. No long explanations unless asked.
- **Marked items:** anything tagged **VERIFY** below was not confirmed against a datasheet or current documentation. Check it before acting on it.
- **After each work session:** update this file's status section and the open list, and commit.

## 2. Status

| Area | State |
|---|---|
| Layout | Agreed as the base prototype. Angles are a first guess, to be judged on the real thing. `layout/pinvyn-v0.1-paper-test.pdf` shows it in real size |
| Parts | Chosen with shops, prices and order sequence in `docs/bom.md`. Nothing ordered yet |
| Case | Print files done (`case/`): ribbed switch plates, closed bottoms, legs, battery tray. Checked in CAD and sliced for a Prusa MK3S. Not printed yet: the next step is to ask for a price. `case/fr4/` holds the same plates for a PCB factory, with logo, not used for now |
| Trackball | Ball holder done (`case/generate_holder.py`). Checked in CAD against plate, keys, ball and sensor board. Not printed yet |
| Tilt | 5 degrees on both halves, made by the legs (`case/generate_legs.py`). Decided by the owner on 2026-12-24. The angle itself is a first guess |
| Scroll wheels | THQWGD001 module, its holes are in the left plate |
| Wiring plan | Done in `docs/wiring.md`: matrix, pins, power over the cable. Not built yet |
| Firmware | `firmware/` compiles for both halves. Not run on hardware yet |
| PCB | Deliberately postponed until v0.1 has been used |

### What the review of 2026-12-24 changed

- The first plates had three faults: the ball opening cut into the hole of the second B key, the stabilizer openings lacked their notches, and there was no way out for USB, cable and display wires.
- The first trackball adapter did not fit the sensor board: a solid floor sat where the board and its chip have to go.
- Seven leg screws sat partly under keycaps and were moved.
- The battery got a tray at the spot with the most room, and the cable sockets got holes for cable ties.
- The tray case became a sandwich of plate, legs and bottom. On 2026-12-24 the plan was to have the plates made as circuit boards. On 2026-12-25 the owner chose printed plates instead: the first version is wired by hand in a printed case, and a PCB factory gets one order only, for the real PCB. A flat print would bend by about 2 mm under a finger, so the printed plates got ribs.
- The right half takes **battery voltage** through the cable, not 3.3 V.
- On the right half, clock and data of the sensor moved to pins that are allowed to carry fast signals.

## 3. What Pinvyn is

A split keyboard for coding and writing. It keeps most keys where a regular keyboard has them, and adds a thumb trackball and two scroll wheels so the hands stay on the board. Later it should carry a holder for an unfolded phone and lift-up legs along the inner edges.

Name: **Pinvyn**. Brand: ExiledRain. Product mark: a red feather. Licences: hardware CC BY-NC-SA 4.0, firmware MIT.

## 4. Decisions that are locked for v0.1

### Layout

![Pinvyn v0.1 layout](../layout/pinvyn-v0.1-layout.svg)

- 73 keys, 30 left and 43 right. Full-height MX switches, 19.05 mm spacing, column stagger.
- Exact positions, sizes and rotations: `layout/pinvyn-v0.1-layout.json`. Regenerate with `python3 layout/generate_layout.py`, then `python3 layout/generate_wiring.py`, in that order.
- Three 2u keys: Space on each half and Enter.
- Size before case walls: left about 158 × 128 mm, right about 205 × 129 mm.

Base layer, left half:

| Row | Keys |
|---|---|
| Top | Esc |
| Numbers | `` ` `` 1 2 3 4 5 |
| Upper | Tab Q W E R T |
| Home | Shift A S D F G |
| Lower | Ctrl Z X C V B |
| Thumb | Win, Fn, Alt, Space (2u) |
| Apart | Caps Lock, above the horizontal scroller |

Base layer, right half:

| Row | Keys |
|---|---|
| Top | PrtSc Ins Home End (above 0 - = Bksp) |
| Numbers | 6 7 8 9 0 - = Bksp |
| Upper | Y U I O P [ ] \ |
| Home | H J K L ; ' Enter (2u) |
| Lower | N M , . / Shift ↑ Del |
| Bottom | ← ↓ → (under Shift ↑ Del) |
| Thumb | Space (2u), Fn |
| Inner | Right click, left click (left of H), second B (left of N) |

Fn layer. Fn is a hold key, active only while pressed, on both thumb rows:

| Hold Fn + | Gives |
|---|---|
| 1 … 0, -, = | F1 … F12 |
| I / J / K / L | ↑ / ← / ↓ / → |
| U / O | PgUp / PgDn |
| M | Menu |

### Pointing

- 34 mm trackball under the right thumb. Sensor: PMW3610, chosen for low power and ZMK support. The PMW3360 is more accurate but power-hungry and needs a different board and mount.
- The ball rests on three static 2.5 mm ceramic balls (ZrO2 or Si3N4). They do not rotate.
- Mouse buttons sit above the ball and are pressed with the index finger, so dragging works.
- Two scrollers on the left half. The one near the thumb scrolls up/down, the upper one left/right. Each is a mouse-wheel encoder with a printed wheel.

### Connection, power, display

- TRRS cable between the halves, using ZMK's wired split. ZMK calls this transport new and for early adopters.
- USB or Bluetooth from the left half to the computer or phone.
- One battery, in the left half. Leave room for a second in the right half.
- No dongle: ZMK cannot mix a wired link between the halves with a dongle.
- One low-power display (nice!view type) on the left half for battery status. None on the right.

### Build approach

- v0.1 is hand-wired with loose diodes in a printed case: a ribbed switch plate, a closed bottom, and legs of different length between them that tilt both halves by 5 degrees, outer edge low, centre edge high. There are no walls.
- The PCB comes last, with all connections and the logo, once the hand-wired keyboard has been used.
- Firmware: ZMK. Controllers build as `nice_nano//zmk` (called `nice_nano_v2` before ZMK moved to Zephyr 4).

## 5. Parts

The full list with shops, prices and the order sequence is in `docs/bom.md`. Screws and printed parts are in `case/README.md`.

## 6. Reference designs

| Design | Use | Limits |
|---|---|---|
| [pointabella](https://github.com/badjeff/pointabella) | The ball holder is built from its 34 mm mount | CERN-OHL-P v2: may be changed and sold if the notice is kept |
| [THQWGD001](https://github.com/Taro-Hayashi/THQWGD001) | Scroll wheel module | CC BY 4.0: may be sold if the author is named |
| Bastardkb/34-mm-trackball-holder | General idea of a two-part holder, has a STEP file | Built for a PMW3360 board and MR63 roller bearings |
| Bastardkb/Charybdis | Proven 34 mm trackball keyboard | CC BY-NC-SA 4.0, non-commercial |
| Keychron Orca Echo files | Idea of lift-up legs only | Source-available, 19 mm ball, no commercial copying |

Pinvyn may be sold one day. The two designs used in v0.1 allow that. For the others in this table, take measurements and ideas only, not geometry.

## 7. Path to v0.1

### Step 1: paper test (optional)

The owner wants to judge the layout on the real keyboard. Still, printing `layout/pinvyn-v0.1-paper-test.pdf` at 100 % costs nothing and catches big mistakes before the case is printed.

### Step 2: order

Follow `docs/bom.md`: ask for a price for the printed case, buy the three parts for the test, then the rest. Printing can run while the parts are on their way.

### Step 3: test the bare electronics

Before soldering a single key, and without a breadboard: flash both controllers and plug each into USB. Join them with three jumper wires: ground to ground, left D0 to right D0, left D4 to right D1. Leave the battery line out, so that the two chargers do not meet. A wire that touches a row pin and a column pin of the right half must type a letter. Then connect the sensor and check that the pointer moves. If this fails, nothing else has been wasted.

Measure the sensor board when it arrives: 23.5 x 31.5 mm, holes 17.5 x 25.5 mm apart. The ball holder is drawn for exactly that.

### Step 4: wire

- One diode per switch, all facing the same way. Diode legs form the rows, separate wires form the columns.
- Follow `docs/wiring.md` for the matrix, the pins and the order of work.
- Always switch the power off before plugging or unplugging the TRRS cable. The plug shorts contacts as it slides in.

### Step 5: firmware

The configuration is in `firmware/`, with build instructions. It holds the keymap from section 4, the wired link, both scroll wheels, the trackball, the display, USB and Bluetooth. It still needs its first run on real hardware.

### Step 6: use it and write down what is wrong

Keep `docs/issues.md`. Typical things to judge: thumb reach to the ball, key angles, Caps Lock position, scroller feel, cursor jitter, battery life. That list decides what v0.2 and the PCB change.

## 8. Pin budget

The full pin assignment is in `docs/wiring.md`. Summary:

A nice!nano v2-type board has 18 pins on its edges and 3 more holes inside, 21 in total. **VERIFY** on the boards bought.

| Half | Needs | Pins |
|---|---|---|
| Left | 30 keys as a 5 × 6 matrix | 11 |
| | 2 encoders | 4 |
| | Display | 3 |
| | Link to right half (TX, RX) | 2 |
| | **Total** | **20 of 21** |
| Right | 43 keys as a 6 × 8 matrix | 14 |
| | Trackball sensor (clock, data, select, motion) | 4 |
| | Link to left half (TX, RX) | 2 |
| | **Total** | **20 of 21** |

Both halves are nearly full. Plan the pins before soldering, and do not add LEDs or extra parts without freeing a pin first.

TRRS carries four lines: battery voltage, ground, TX, RX. Details and safety rules are in `docs/wiring.md`.

## 9. Open list

- Key angles, thumb reach and the place of Caps Lock, on the real keyboard.
- Price of the printed case: to be asked, see `docs/bom.md`.
- Spelling: the logo says PinVyn, all texts say Pinvyn.
- Is 5 degrees of tilt right, and is the height fine? Numbers are in `case/README.md`. A palm rest is advisable.
- Battery life. Nobody has measured it with a wired link, which keeps both controllers listening.
- Walls and a real case, legs with an adjustable angle, phone holder: after v0.1 has been used.
- `LICENSE-HARDWARE` is a summary. Replace it with the full CC BY-NC-SA 4.0 legal text.
- RGB lighting and macro keys were never discussed for this design. Each half has one free pin.

## 10. Sources

- ZMK split keyboards: <https://zmk.dev/docs/features/split-keyboards>
- ZMK dongle: <https://zmk.dev/docs/hardware-integration/dongle>
- PMW3610 driver for ZMK: <https://github.com/badjeff/zmk-pmw3610-driver>
- ZMK update and the PMW3610 driver: <https://note.com/nykx/n/n7d26002e812a?hl=en>
- siderakb PMW3610 board: <https://github.com/siderakb/pmw3610-pcb>
- Trackball bearing comparison: <https://kbd.news/Trackball-bearing-comparison-1757.html>
- Bastard Keyboards 34 mm holder: <https://github.com/Bastardkb/34-mm-trackball-holder>
- Charybdis: <https://github.com/Bastardkb/Charybdis>
- Parts list of a comparable build: <https://docs.bastardkb.com/help/bluetooth.html>
- SuperMini nRF52840: <https://github.com/joric/nrfmicro/wiki/Alternatives>
- SuperMini schematic: <https://github.com/sasodoma/nrf52840-promicro>
- pointabella trackball mounts: <https://github.com/badjeff/pointabella>
- THQWGD001 scroll wheel: <https://github.com/Taro-Hayashi/THQWGD001>
- nice!view: <https://kbd.news/nice-view-1674.html>
- Mouse-encoder replacement for the roller encoder: <https://ergomech.store/blog/ergomech-blog-1/the-roller-encoder-is-dead-long-live-the-roller-encoder-13>
- Keychron Orca Echo design files: <https://github.com/Keychron/Keychron-Keyboards-Hardware-Design/blob/main/Special-Series/Orca/README.md>
