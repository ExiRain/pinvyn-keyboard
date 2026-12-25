# Pinvyn v0.1: parts and order plan

Prices were read in the shops on 2026-12-23 and will move. Nothing has been ordered yet. Parcels from outside the EU cost
up to €3 extra per kind of item since July 2026.

Order of things: ask what the printed case costs, buy the test parts, test them, buy the rest, wire the keys by hand in the
printed case. The PCB is ordered once, at the very end.

## The printed case: ask for a price first

`python3 case/export_print_files.py` makes one zip for the person who prints. The case needs about 155 g of PLA and 5 to 6
hours on a current printer (about 10 on an older one), the small parts another 14 g. A company mainly charges for the
hours, so ask for the two bottoms separately: they can also be cut from a 1 to 2 mm sheet.

| Who | Price | Notes |
|---|---|---|
| [K-SPACE](https://k-space.ee), a hackerspace | the filament used, so probably a few euros | Has a Prusa with a 250 x 210 mm bed. Their wiki puts PLA at about €10 per kg and expects guests to pay for it. Ask first whether a guest may print: info@k-space.ee |
| [3DKoda](https://3dkoda.com/en/), a print company | ask: info@3dkoda.com | Prints in filament, resin and nylon, so it can make everything |
| [JLC3DP](https://jlc3dp.com) | instant quote on the site | For the small parts, if nobody nearby prints resin |

Optional and free: print [`layout/pinvyn-v0.1-paper-test.pdf`](../layout/pinvyn-v0.1-paper-test.pdf) at 100 % and put your hands
on it. It catches big mistakes in the key positions before the case is printed.

## Order 1: the test (about €80 with shipping)

The controllers, the cable link and the sensor decide whether the plan works. Test them on the desk before buying the rest
(step 3 in [HANDOFF.md](HANDOFF.md)). The test needs a soldering iron and a multimeter, but no breadboard: a few jumper
wires, female on both ends, plug straight onto the pins.

| Part | Qty | Shop | Price | Notes |
|---|---|---|---|---|
| nRF52840 controller, **red** TENSTAR version, pack of 2 | 2 packs | [AliExpress](https://www.aliexpress.com/item/1005007738886550.html) | €28.94 | Two are spares. One buyer had 6 faulty boards among 18 black ones, while the red ones were fine |
| 3.5 mm cable, **4-pole** on both ends, 1 m | 1 | [AliExpress](https://www.aliexpress.com/item/1005010673812376.html) | €4.03 | Ordinary 3-pole audio cables do not work |
| PMW3610 sensor board with lens, by Randware | 1 | [Lectronz](https://lectronz.com/products/pmw3610-breakout-board) | €29.00 with VAT, plus shipping | 23.5 x 31.5 mm, the size the ball holder is made for. The Etsy shop TheBigSkree does not ship to the EU |

## Order 1b: small parts from China (long delivery, little risk)

They can go into the same AliExpress order to save time, or wait until the test has worked.

| Part | Qty | Shop | Price | Notes |
|---|---|---|---|---|
| Mouse-wheel encoder, **11 mm** | 10 | [AliExpress](https://www.aliexpress.com/item/1005010195419235.html) | €4.80 | Two are needed |
| Ceramic balls Si3N4, **2.5 mm** | 10 | [AliExpress](https://www.aliexpress.com/item/1005004242351539.html) | €2.13 | Three are needed |
| Stabilizers, **plate-mount**, at least three 2u | 1 set | [AliExpress](https://www.aliexpress.com/item/32864782721.html) | from €3.35 | PCB-mount ones do not fit |
| Blank XDA keycaps, "108 Key Black" | 1 set | [AliExpress](https://www.aliexpress.com/item/32855247714.html) | €28.98 | Has enough normal caps for the 70 single keys. Check the picture for three 2u caps; one from the number pad, turned sideways, also works. Nicer: SLK Ergo Blanks, [splitkb.com](https://splitkb.com/products/slk-pbt-blanks), €56.95 |

## Order 2: everything else (once the test has worked)

| Part | Qty | Shop | Price | Notes |
|---|---|---|---|---|
| MX switches, Gateron Yellow (linear) | 80 | [42keebs.eu](https://42keebs.eu/products/switches/) | €19.20 | €0.24 each. Any MX-size switch fits |
| Diodes 1N4148, with wire legs | 100 | [42keebs.eu](https://42keebs.eu/products/parts/) | about €3 | One per switch |
| 3.5 mm sockets PJ-320, 4-pole | 3 | 42keebs.eu | about €2 | |
| Slide switch, two reset buttons | 1 + 2 | 42keebs.eu | about €1.30 | |
| Sockets for the controllers | 2 sets | 42keebs.eu | from €0.50 | So a dead controller can be swapped |
| Display nice!view | 1 | 42keebs.eu | €22.32 | **Can wait.** The firmware also builds without it |
| Trackball Perixx PERIPRO-303, 34 mm | 1 | [perixx.com](https://eu.perixx.com/products/peripro-303_glossy) | €11.99 plus shipping | Also in red |
| Battery Akyga LP573450, 980 mAh, protected | 1 | [Oomipood](https://www.oomipood.ee/product/aku_lipo_37v_980mah_57x34x50mm_juhtmed_jst_syr02t_pistik), in stock | €9.20 | 5.7 x 34 x 50 mm |
| Matching battery socket with wires (JST-SYP-2P-LIPO) | 1 | Oomipood | €0.80 | So the battery can be unplugged |
| Thin silicone wire, 5 colours | 1 set | Oomipood | €15.00 | 0.08 mm² |
| Screws, see `case/README.md` | | Oomipood | sets from €4.50 | 36 pieces of M3 x 6 are needed, best with button heads; check the set |
| Double-sided foam tape, 2 cable ties 2.5 mm wide | | any shop | a few euros | Controllers, battery, cable sockets |
| Rubber feet, 8 per pack | 2 | Oomipood | €4.00 | |

Tools, if missing: soldering iron kit €11.90 (on sale at Oomipood on 2026-12-23), a multimeter from €18, jumper wires (price
not checked).

## What it adds up to

| | Low | High |
|---|---|---|
| Orders 1 and 1b | €101 | €119 with import charges |
| Printed case, a guess until there is a quote | €5 | €30 |
| Order 2, without display | €77 | €77 |
| Shipping not known yet (sensor, ball, 42keebs) | €15 | €30 |
| **Total** | **about €200** | **about €255** |

Ways to save: reuse keycaps from an old keyboard (about €30), buy one pack of controllers instead of two (about €15, but
then no spares).

The PCB for the final version comes on top. It has not been designed or priced yet.

## Sources

- Which SuperMini boards are reported faulty: <https://github.com/joric/nrfmicro/wiki/Alternatives>
- Sensor board design and its working distance: <https://github.com/siderakb/pmw3610-pcb>
- Scroll wheel: <https://github.com/Taro-Hayashi/THQWGD001>
- Ball holder: <https://github.com/badjeff/pointabella>
- Wired link between the halves: <https://zmk.dev/docs/features/split-keyboards>
