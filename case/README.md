# Case for v0.1

Each half is a sandwich: a switch plate, eight legs and a closed bottom, all 3D-printed. Controller, battery and wires lie
in between. Nothing here has been built yet.

| File | What it is | Print |
|---|---|---|
| `pinvyn-v0.1-plate-left.stl`, `...-right.stl` | Switch plates | 1 each |
| `pinvyn-v0.1-bottom-left.stl`, `...-right.stl` | Bottoms. The `.dxf` files are for cutting them from 1 to 2 mm sheet instead | 1 each |
| `pinvyn-v0.1-legs-left.stl`, `...-right.stl` | The legs that tilt both halves, eight on a comb per half | 1 each |
| `pinvyn-v0.1-battery-tray.stl` | Tray for the battery on the left bottom | 1 |
| `pinvyn-v0.1-ball-holder-19mm.stl` | Ball holder: the ball's top is 19 mm above the plate | 1 |
| `third_party/thqwgd001/*.stl` | Scroll wheel parts | 2 each |
| `pinvyn-v0.1-coupon.stl` | Test piece for the switch openings, print it first | 1 |
| `pinvyn-v0.1-plate-*.dxf` | Flat plates for a laser cutter (plastic only) | |
| `fr4/` | Flat plates for a PCB factory, with logo. Not used for now, see the end of this page | |
| `pinvyn-v0.1-ball-holder-24mm.stl` | Only for a flat build on 20 mm standoffs | |

## Printing

`python3 export_print_files.py` packs all of it into one zip for the person who prints. Quantities, sizes, weights and settings
are in [print-settings.txt](print-settings.txt). The case takes about 155 g of PLA: 5 to 6 hours on a current printer, about 10
on an older one. The small parts take another 14 g and one to two hours. The bed must take 216 x 146 mm.

![All parts of the printed case](pinvyn-v0.1-parts.png)

- The plates are 1.6 mm thick where a switch clips in and have 3 mm ribs between the keys. By calculation the PLA plate
  gives way by 0.4 mm at most when a key is pressed hard (5 N). A flat 1.6 mm print would give way by about 2 mm.
- The ball holder and the wheels come out cleaner in resin. A filament printer can make them with supports.
- The pins of each scroll wheel encoder go through one slot, so that soldering them does not melt the plate.

## Tilt and height

Both halves are tilted by **5 degrees**: the outer edge is low, the centre edge high. The hands stay a little turned
outwards, which is easier on the forearms than lying flat. The bottoms lie level on the desk, only the switch plates
lean. The tilt comes from the legs alone, 12 mm at the outer edge and 25 to 29 mm at the centre, so the plates stay the same.

| Above the desk, with XDA keycaps and 5 mm feet | |
|---|---|
| Home row, pinky side | about 3.8 cm |
| Home row, index finger | 4.5 cm left, 4.8 cm right |
| Top of the ball | 5.5 cm |

A normal mechanical keyboard is about 4 cm high, so a palm rest is still a good idea. The ball with its sensor needs 44 mm
by itself, which is why the centre cannot get much lower.

Another angle is one command and a new set of legs: `python3 generate_legs.py --tilt 8`. To build it flat instead, use 16
brass standoffs of 25 mm with this ball holder, or of 20 mm with the 24 mm holder.

## Assembly

| Screw | Qty | Where |
|---|---|---|
| M3 x 6, button head | 32 | Legs, top and bottom. A head may be up to 6 mm wide, or it touches pressed keycaps |
| M3 x 8 | 3 | Right plate into the ball holder |
| M3 x 6 with washer | 4 | Sensor board into the ball holder, from below. Without the washer the screw can reach the end of its hole before it clamps |
| M2 x 6 with nut | 4 | Scroll wheels |

- Cut the legs off their comb and sand the stubs. Count the notches: leg 1 belongs at the outer edge, leg 8 at the
  centre, the others in between in that order. The notches face the centre, then both ends sit flat on plate and bottom.
- Turn all screws into plastic slowly. They cut their own thread, and resin cracks if forced.
- Stick one rubber foot next to every leg screw, eight per half. The thin bottom needs them close to the legs.
- PLA softens at about 60 °C: keep the soldering iron on the metal and away from the plate.
- Three 2.5 mm ceramic balls sit in the three pockets. The trackball must turn freely and rest on all three. Nothing holds
  it down, so take it out before turning the keyboard over.
- The lens ends up 2.4 mm from the ball; the sensor accepts 2.2 to 2.6 mm. If the cursor stutters, put a thin washer
  or paper between the board and the holder, or sand the four posts a little, and see which way it improves.
- Left half: the controller sits under the display with its USB socket at the back edge, the cable socket at the centre edge
  next to the upper scroll wheel. Right half: controller in the inner back corner, cable socket on the centre edge below it.
- Foam tape holds the controllers. Add a drop of hot glue behind the end away from the USB socket, so that plugging in does
  not push the board back.
- Each cable socket gets hot glue **and a cable tie** (2.5 mm wide) through the two 3 mm holes beside it. Glue alone could
  tear off when the cable is pulled.
- **Battery:** glue or tape the tray onto the left bottom, a little to the centre side of the B key, long side from front
  to back, wire opening towards the back. Stick the cell into it with foam tape. There are about 5 mm between the tray and
  the switch pins above it: keep wires and diode legs out of the tray, and let nothing press on the cell. Do not use a cell
  that is dented or swollen.

## Later: plates from a PCB factory

The files in `fr4/` are the same plates as flat circuit boards without a circuit. They are stiff, accurate to about 0.1 mm and
carry the logo and the wiring labels. The owner decided on 2026-12-25 to order from a PCB factory only once, when the real PCB
is ready, so they are not part of v0.1. A second copy of each plate serves as the bottom.

- Top side: logo.
- Underside: the name and matrix position of every key, and the controller pin list.

The logo comes from `logo/pinvyn-logo.png` (traced by `logo/trace_logo.py`). At board size the fine white lines between the
barbs would fill with ink, so they are widened to 0.2 mm; nothing else is changed. To use another drawing, replace the PNG,
run `trace_logo.py`, then the commands at the end of this page.

Upload each zip separately and set:

| Field | Value |
|---|---|
| Layers, material | 2, FR-4 |
| Quantity | 5 (the minimum). One is the plate, one the bottom cover, three are spare |
| Thickness | **1.6 mm**. Switches do not clip into anything thicker |
| Colour | Black or red. The print is white on both. Red print is only possible on white boards, with JLCPCB's colour printing and files from their EasyEDA editor |
| Surface finish | Lead-free |
| Order number on the board | Remove, if the option is offered |

The preview must show about 168 x 138 mm (left) and 216 x 146 mm (right), with every switch hole cut out.

Prices read on 2026-12-23: five right plates about $21, five left ones about $17, shipping about $21 (12 to 14 business
days) or $29 with DHL.

## Changing something

All positions come from `layout/pinvyn-v0.1-layout.json` and `plate_geometry.py`. After a change run, in this folder:

```
python3 generate_plate.py      # switch plates, bottoms, test piece, DXF
python3 generate_holder.py     # ball holder
python3 generate_battery_tray.py
python3 generate_legs.py       # add --tilt 8 for another angle
python3 export_print_files.py  # one zip for the print shop
python3 generate_boards.py     # KiCad boards
./export_gerbers.sh            # zip files for the PCB factory
```

The parts in `third_party/` keep their own licences (CERN-OHL-P v2 and CC BY 4.0). Both allow commercial use as long as
the author is named and the licence notice stays with the files.
