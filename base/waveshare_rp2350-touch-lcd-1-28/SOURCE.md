# base/waveshare_rp2350-touch-lcd-1-28: Waveshare RP2350-Touch-LCD-1.28 (read-only vendor model)

| PN | File | sha256 (16) |
|---|---|---|
| LIB-0031 | `LIB-0031_rp2350-touch-lcd-1-28.step` (unchanged vendor file, 29.8 MB) | ec034de2e0c0bc65 |

## Source and licence

- **Board:** Waveshare RP2350-Touch-LCD-1.28 (Waveshare SKU 29025; TinyTronics WS-29025): RP2350, round 1.28" IPS 240 × 240 (GC9A01-type), CST816S capacitive touch, QMI8658 6-axis IMU, USB-C, BOOT + RESET keys, battery header, 6 × GPIO on an SH1.0 connector.
- **Fetched from:** https://files.waveshare.com/wiki/RP2350-Touch-LCD-1.28/RP2350-Touch-LCD-1.28.step.zip on 2026-12-17 (linked from https://www.waveshare.com/wiki/RP2350-Touch-LCD-1.28, where it is marked "for reference only"). The zip's sha256 is `2ab928ec8812000f…`; the STEP inside is `RP2350-Touch-LCD-1.28.step`, sha256 `ec034de2e0c0bc65e56640f3ff0e5f3043dce9ed764ed1f5ada07d4029c35e02`. Renamed only.
- **Licence:** none stated on the wiki. Waveshare publishes it as a free reference download. Keep it in this repo for fit checks only and don't redistribute it outside the repo.
- The STEP was written by Open CASCADE 6.5 on 2024-11-01. It holds 217 bodies: `Board` (PCB), `Cylinder` (display) and the SMD parts. SolidCraft 0.61 reports small edge tolerance gaps (≤ 6.4e-6 mm) on two solids. Those gaps are harmless.

## Product data (listing and wiki, not measured)

- TinyTronics: 41 × 39 × 8 mm, 12 g. Connectors: USB-C, "JST-SH compatible" (SH1.0) GPIO, "Molex PicoBlade compatible" battery header. Waveshare wiki: display Φ32.4 mm, 240 × 240, pixel 0.135 mm, "6 × GPIO via SH1.0 connector". Pinout only as an image: **NEEDS CHECK**.
- The STEP gives 37.5 × 39.5 × 6.4 mm. The listing's 41 × 39 × 8 is larger, so the real display stack is probably thicker than the STEP's 1.55 mm disc: **NEEDS CHECK against the real board** (desk_display keeps the board's z position adjustable through `board.py` `DISP_T`).

> **2026-12-19: this STEP has no touch lens.** The real board's panel has the Ø38.51 ± 0.05 touch lens of Waveshare's 1.28inch Touch LCD (LIB-0037, [SOURCE.md](../waveshare_1-28inch-touch-lcd/SOURCE.md)); panel 3.575 ± 0.15 thick, not the 1.55 disc here. desk_display v1's bore (Ø37.92, from this STEP) was too small (user: "Board too big for ring"). Waveshare's silkscreen map names **Key3 = BOOT, Key4 = RESET**. Use LIB-0037's touch body with this PCB (desk_display v2).

## Interfaces (measured on the STEP with `model.faces` / `eval`, vendor frame V)

V: PCB back (component side) at z = 0, PCB from z −1.6 to 0, display on the −Z side, USB-C mouth toward −Y. Values in `desk_display/tools/board.py`.

| Interface | Vendor frame (mm) | Datasheet / listing |
|---|---|---|
| PCB | 1.6 thick (z −1.6 … 0); round, a 90-facet polygon centred (18.745, 20.65), apothem 18.745 (x 0.00 … 37.49, y top 39.40) → Ø37.5 | listing 41 × 39 (includes USB? **NEEDS CHECK**) |
| USB tab | the PCB runs down to a flat edge at y −0.09 (x 13.59 … 23.90, small rounds to 12.5 / 25.0), with 45° sides x + y = 12.87 and x − y = 24.63 | |
| PCB cut-out | 9 × 9 rounded square through the PCB, x 16.0 … 25.0, y 11.9 … 20.9 (under the display) | |
| Display | disc Ø35.6 (cylinder r 17.80) on axis (18.76, 20.517), z −3.15 … −1.6 (1.55 thick); front face z −3.15 | Φ32.4 active area (wiki). Not in the STEP; assumed concentric: **NEEDS CHECK** |
| Mounting holes | none in the STEP (the PCB only has via-size holes) | none listed |
| Back-side height | tallest: USB-C shell z 3.25; tact switches 2.50; others ≤ 1.3 | total 6.4 (STEP) vs 8 (listing) |
| USB-C receptacle | mid-mount; shell racetrack 8.94 × 3.16 (R1.28 ends at x 15.57 / 21.95), centre x 18.76, z 1.67 (0.09 … 3.25); mouth face at y −1.08 (0.99 past the PCB edge), plug axis along −Y | USB-C 8.94 × 3.26 nominal |
| Keys (BOOT / RESET) | 2 × TS-1185 top-actuated tact switches ("Key3" at (7.80, 31.25), "Key4" at (29.70, 31.25)), body 4.65 × 3.0 × 1.35, plunger top face z 2.50 (1.6 mm²). The STEP doesn't say which key is BOOT: **NEEDS CHECK** on the silkscreen | |
| SH1.0 GPIO connector, battery header | **not in the STEP** (no body matches a 6-pin SH1.0 or a 2-pin PicoBlade). Position unknown: **NEEDS CHECK** against the real board. "Extruded (3)" (x 17.3 … 21.2, y 9.49 … 11.5, z 0.2 … 2.49) is the only unidentified connector-sized body | |
| Free spots on the back for press ribs | ring r 15.5 about the display axis at V angles 0°, 90°, 180° (no body within 1.5 mm in the STEP; the missing connectors are not counted) | |

## Place it (puck frame, as used by desk_display)

Display centre on the origin, display looking along **+Z** (front face z = −0.9, i.e. 0.9 behind a bezel front at z 0), USB-C at **−Y**, PCB back at z −4.05:

```json
{"command": "file.insert_step", "params": {"path": "base/waveshare_rp2350-touch-lcd-1-28/LIB-0031_rp2350-touch-lcd-1-28.step", "name": "LIB-0031_rp2350-touch-lcd-1-28"}},
{"command": "occurrence.move", "params": {"occurrence": "LIB-0031_rp2350-touch-lcd-1-28:1", "space": "world", "move_grounded": true,
  "matrix": [[-1, 0, 0, 18.76], [0, 1, 0, -20.517], [0, 0, -1, -4.05]]}}
```

This is a 180° turn about Y. For "display front at z = 0, looking +Z", use −3.15 as the last entry instead of −4.05. Checked 2026-12-17 (desk_display verify: the display glass sits on the bezel lip at distance 0.000). In that frame: PCB centre (0.015, 0.133), USB mouth (0, −21.60, −5.72), keys (±10.95, 10.73) with plungers at z −6.55 (Key3 at x +10.96).

## Derived files

No derived files. Used by `desk_display/v1_tilted-puck` (DESK-9001; interfaces in `desk_display/tools/board.py`). The STEP is heavy (217 bodies, about 18 s to import): use it for fit checks. For sweeps, use an envelope built from the numbers above.
