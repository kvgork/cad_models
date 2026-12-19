# base/waveshare_1-28inch-touch-lcd: Waveshare 1.28inch Touch LCD module (read-only vendor model)

| PN | File | sha256 (16) |
|---|---|---|
| LIB-0037 | `LIB-0037_touch-lcd-1-28-module.step` (unchanged vendor file, 2.9 MB) | 670d56b29b18ca55 |

## Why it is here

The RP2350-Touch-LCD-1.28 STEP (LIB-0031, [SOURCE.md](../waveshare_rp2350-touch-lcd-1-28/SOURCE.md)) models only the bare LCD cell (disc Ø35.6 × 1.55). It has **no touch lens**. The real board carries the same round 1.28" IPS + CST816S touch panel as this module, and that panel's cover lens is **Ø38.51**, larger than the PCB (Ø37.5). desk_display v1 sized its bore from LIB-0031 (Ø37.92), so the real board did not go in (user, 2026-12-19: "the ring where the lcd needs to fit in does not fit"). Use this STEP's touch body (`1_28INCH-240X240-TFT-TOUCH`) as the panel model. Its own PCB, studs and LCD-cell tail are those of the SPI module, **not** of the RP2350 board: leave them out of fit checks.

## Source and licence

- **Module:** Waveshare 1.28inch Touch LCD (SKU 24155): GC9A01 240 × 240 round IPS, CST816S touch. Waveshare lists it as "39.89 × 38.50 mm, Φ38.50 mm".
- **Fetched** 2026-12-19 from https://www.waveshare.com/wiki/1.28inch_Touch_LCD, "Dimension drawing" section:
  - 3D: https://files.waveshare.com/upload/0/08/1.28inch_Touch_LCD_3D.zip (zip sha256 `28523141e3dd9c0e…`), inside `1_28inch-touch-lcd-sku24155.stp` (sha256 `670d56b29b18ca5537e84f95a5aa1e7b9b18612772629ec07a97c6d9a5a0e89c`, written 2023-05-23). Renamed only.
  - 2D: https://files.waveshare.com/upload/0/0f/1.28inch_Touch_LCD_2D.zip (zip sha256 `6898bf93b2a003ab…`), inside `1_28inch-touch-lcd-sku24155.dxf` (sha256 `3af39be329053…`, 617 KB). **Not kept in the repo**: `.dxf` is not an LFS pattern and the file is over audit's 512 KB limit. Its dimension values are copied below.
- **Licence:** none stated. A free reference download from Waveshare. For fit checks in this repo only; don't redistribute.
- Bodies (SolidCraft 0.68 `eval`): `1_28INCH-240X240-TFT` (LCD cell + tail), `1_28INCH-240X240-TFT-TOUCH` (lens + touch sensor + FPC), `1_28INCH_TOUCH_LCD-PCBA` (+ `(2)`), 4 × `STUDS-M2XH2_5`.

## Panel dimensions

Module frame M: LCD cell back at z −1.7, lens front at z +2.025, display centre on the Z axis, FPC tails toward −Y.

| Item | Drawing (DXF dimension, tolerance) | STEP (measured on the STL of the body, radius per height) |
|---|---|---|
| Lens outer Ø (`LENS.OD`) | **38.51 ± 0.05** | r 19.255 from z 0.425 to 1.525; 0.2 × 45° back chamfer to r 19.055 at z 0.175 |
| Raised front step (`台阶` = step) | **Ø35.67** | r 17.835, z 1.6 … 2.025 (0.5 high incl. a ~0.15 root round); flat shoulder r 18.0 … 19.255 at z 1.525 |
| Lens viewing area (`LENS.VA`) | 33.4 ± 0.1 | – |
| Active area (`LCD A.A`) | 32.4 | – |
| Touch panel thickness (`TP`) | **1.85 ± 0.1** | z 0.175 … 2.025 = 1.85 |
| LCD cell thickness (`LCM`) | **1.55 ± 0.1** | z −1.7 … 0 = **1.7** (STEP is 0.15 thicker than the drawing) |
| Total panel (`总厚` = total thickness) | **3.575 ± 0.15** | 3.725 (STEP) |
| LCD cell Ø | – | 35.6 (r 17.8) |
| FPC tails | – | LCD tail x ±8.86 to y −20.23. Touch body: where its FPC leaves the lens edge (z 0.07 … 1.525) it is **24.9 wide (x ±12.43) and reaches r 21.64**; then it narrows to x −6.25 … 0.75 and folds back to z −1.9 (y to −20.72). Use the wide part for notch sizing (desk_display v2 first used only the narrow fold, 2026-12-19) |

## The panel on the RP2350-Touch-LCD-1.28 (from Waveshare's RP2350 wiki drawing and photo; not measured on a real board)

- Waveshare wiki image `RP2350-Touch-LCD-1.28-details-size-2.jpg` (https://www.waveshare.com/w/upload/1/17/RP2350-Touch-LCD-1.28-details-size-2.jpg, sha256 `1abb92f8c6bc63f1…`, fetched 2026-12-19): PCB **R 18.75**, height **39.49**, USB tab 25.28 wide at 7.48 from the bottom, flat 9.92 with R 2.00 corners. These match LIB-0031's PCB exactly.
- In the same photo (scale 13.15 px/mm from the 39.49 dimension) a dark lens rim shows outside the PCB: about **38.2** across (pixel edge, so ±0.3; consistent with the 38.51 lens). The panel FPC **wraps round the PCB's top edge** (opposite the USB-C) and reaches about 0.5–1.0 mm past the PCB there, over about 6.5 mm width (the LCD tail in this STEP is 17.7 wide).
- The board's silkscreen map (https://files.waveshare.com/wiki/RP2350-Touch-LCD-1.28/RP2350-Touch-LCD-1.28.pdf, sha256 `f62b740cd5facd9f…`, page 2) names **Key3 = BOOT, Key4 = RESET**, P2 = panel FPC socket (top, under the fold), P1 = BAT header (PicoBlade-type, side entry, mating face toward the board centre), P4 = 2 empty through-hole pads. Approximate positions in LIB-0031's vendor frame V are in `desk_display/tools/board.py` (`KEEPOUT`).
- Listing (TinyTronics) 41 × 39 × 8 mm: 39.49 + FPC fold ≈ 40.5 → "41"; lens 38.5 → "39"; lens front to the USB-C top = 3.575 + 1.6 + 3.25 = 8.4 → "8". So the listing agrees with this panel on the LIB-0031 PCB.
- **NEEDS CHECK on the real board** (calipers): lens Ø, total thickness lens front to the tallest back part, the FPC fold's width and how far it stands proud of the PCB. Where to put them: `desk_display/tools/board.py` (`LENS_D`, `PANEL_T`, `FPC_*`), see desk_display/v2_lens-fit/README.md.

## Place it (desk_display v2 puck frame P)

Lens front step on the display axis at P z −0.4 (0.5 into a 0.9 lip), tails toward +Y (top, where the RP2350 board's FPC folds): a 180° turn about Z.

```json
{"command": "file.insert_step", "params": {"path": "base/waveshare_1-28inch-touch-lcd/LIB-0037_touch-lcd-1-28-module.step", "name": "LIB-0037_touch-lcd-1-28-module"}},
{"command": "occurrence.move", "params": {"occurrence": "LIB-0037_touch-lcd-1-28-module:1", "space": "world", "move_grounded": true,
  "matrix": [[-1, 0, 0, 0], [0, -1, 0, 0], [0, 0, 1, -2.425]]}}
```

## Derived files

None. Used by `desk_display/v2_lens-fit` (DESK-9002) for the lens-to-bezel fit check (touch body only).
