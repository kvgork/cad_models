# fit_coupons v1 metal-hardware: hole-size coupons for the v5m finger

Small test prints that find the right **printed hole sizes on the Bambu X2D (PETG HF)** before hardware is bought for the
v5m metal-hardware finger ([`articulated_finger/concepts/v5_materials`](../../articulated_finger/concepts/v5_materials/README.md),
section "Holes and fits"). Each coupon is a labelled block with one kind of hole at several drawn sizes side by side. Try
the real pin, screw or bushing in each, pick the best size, and write it into `articulated_finger/tools/gen_v5m.py`.

**Every size, fit and judgement on this page is NEEDS PRINT TEST.** Nothing here has been printed yet.

![The nine coupons (iso)](docs/fit-coupons_iso.png)

Top view: each size is debossed 0.6 deep, **just in front of (-Y of) its own hole**, 0.8 mm from the hole edge. Rows are
2.5 mm apart, so a label is always nearer its own hole. The coupon ID (C1 … C8) is on the left, turned 90°.

![Top views with labels](docs/fit-coupons_top.png)

## The coupons

All drawn sizes are hole diameters. All coupons print on their bottom face (z = 0), and vertical holes run along print Z.
"Bed chamfer" means a 0.3 × 45° chamfer on the hole's bed-side edge, there against elephant foot (cad-print-kit rule).

| ID | PN | What is on it | Size (mm) |
|---|---|---|---|
| C1 dowel press | GRIP-0227 | Ø3 holes 2.9 / 3.0 / 3.1, Ø2 holes 1.9 / 2.0 / 2.1, through 6 mm, 0.3 × 45° lead-in at **both** ends | 34.6 × 21.2 × 6.0 |
| C2 dowel turning | GRIP-0228 | Ø3 holes 3.00 / 3.02 / 3.05, vertical, through 4 mm, bed chamfer; one **horizontal** Ø3.02 teardrop hole (point up, as on the finger pivots) through an 11.65 mm tower, axis 4.01 above the bed | 54.67 × 11.65 × 8.15 |
| C3 M2 thread | GRIP-0229 | Ø1.6 pilot with **1.75** mm of material (L1.75, the finger lugs), Ø1.6 pilot with **4.0** mm (L4.00); a Ø3.0 counterbore above each sets the length. Heat-set insert hole Ø3.2 × 4.0 blind (I3.2) | 47.66 × 11.2 × 6.0 |
| C4 PT screw | GRIP-0230 | pilots 1.8 / 1.9 / 2.0 for 2.5 mm PT / WN 1411 screws, through 6 mm | 34.6 × 10.0 × 6.0 |
| C5 bushing bore | GRIP-0231 | bores 8.0 / 8.1 / 8.2, 4.0 long, upright as in the finger, bed chamfer; flange seat Ø12.4 × 1.05 on top (gen_v5m `BUSH_CB`) for igus GFM-0608-04 (d2 8, flange d3 12 × b2 1, b1 4: [base/igus_gfm-0608-04](../../base/igus_gfm-0608-04/SOURCE.md)) | 52.45 × 20.4 × 5.05 |
| C6 shaft press | GRIP-0232 | Ø6 holes 6.0 / 6.1 / 6.2, each twice: **vertical** through the 3.4 base (bed chamfer) and **horizontal**, round, through a 3.4 wall (as the v5m fork bridge, whose shaft bore is horizontal in print with a 6.1 bridge on top). The wall labels are the row right in front of the wall | 35.35 × 22.5 × 12.6 |
| C7 bed edge | GRIP-0233 | Ø3.1 press hole and Ø8.1 bore, each once **plain** (label `3.1`, `8.1`) and once **with the bed chamfer** (`3.1C`, `8.1C`), through 4 mm | 53.02 × 16.7 × 4.0 |
| C8 pad slot | GRIP-0234 | 18 mm (finger width) of the v5 proximal pad dovetail (bottom 7.0, mouth 4.92, depth 1.8, 30° flanks), open at both ends, and the snap dimple (cone Ø2.2 × 0.6) 7.5 off the slot centre at x +6.8, all from `padsv5.py`. Prints **palm face (slot mouth) down**, as the proximal does. `IN` marks the entry end | 18.0 × 21.5 × 5.0 |
| C8 pad insert | GRIP-0235 | TPU 95A: flat 2.0 mm slab 17.8 × 20.5 (the proximal envelope's back face), with the v5 tongue (FIT 0.1 per face) and the snap bump (cone Ø1.8 × 0.45) at x +6.8. Prints **grip face down**, tongue and bump up | 17.8 × 20.5 × 3.8 |

## How to test and where the result goes

Test with the bought parts listed under [Test hardware](#test-hardware). Print the coupons with the **same filament,
process and plate as the finger parts**, or the result won't carry over. Let them cool for a day (PETG keeps shrinking
slightly) and measure each hole with a pin gauge or drill shanks before you press anything in. Write the measured
diameter down next to the drawn one.

| ID | What you test | How to judge (go / no-go) | Where the result goes |
|---|---|---|---|
| C1 | Ø3 and Ø2 hardened dowels pressed in from the top | **Go:** the smallest hole the dowel enters with a vise or light hammer taps, flush, with no white stress marks or cracks in the 2.5 walls, and that a thumb can't push out. **No-go:** won't start even with the lead-in (too small), or slides in by hand (too loose: still fine for glue, note it) | `gen_v5m.py` `PRESS3` (now 3.1) and `PRESS2` (now 2.1) |
| C2 | Ø3 dowel turning in the hole, before and after reaming Ø3.0 H7 | **Go:** the reamer cuts all round (so the printed hole was undersize and comes out round), then the dowel turns freely with no play you can feel. **No-go:** the reamer cuts on one side only, or the dowel wobbles after reaming. Compare the horizontal teardrop with the vertical 3.02 | `TURN3` (now 3.02); if the horizontal one differs, note a separate horizontal value |
| C3 | M2 tapped (or self-cut) in Ø1.6 with 1.75 and 4.0 mm of thread; M2 × 3 heat-set insert | Drive an M2 × 8 screw from the top (head on the top face), tighten and undo 3×. **Go:** L1.75 holds a snug hand torque with a 1.5 hex key without stripping. If only L4.00 holds, the lugs need inserts. Insert: set at the iron temperature you normally use. **Go:** flush, square, and the screw holds | `TAP_M2` (now 1.6). If L1.75 strips: an insert hole (I3.2 result) in the lugs instead of the tap |
| C4 | 2.5 × 6 / 2.5 × 8 PT screws, 6 deep | **Go:** the smallest pilot the screw drives into with moderate torque, no cracks or bulging at the top face, still snug after 3 re-tightens. **No-go:** cracks or very hard (too small), or spins / strips (too large) | `PT_PILOT` (now 1.9) |
| C5 | GFM-0608-04 pressed into the bore from the top (flange in the seat), then a Ø6 shaft in it | **Go:** pressed in with a vise, flange flat in the seat, and the Ø6 shaft still turns freely in the bushing (bore didn't squeeze it). **No-go:** shaft binds after the press (too tight), or the bushing turns or falls out (too loose) | `BUSH_BORE` (now 8.1); `BUSH_CB` if the flange doesn't sit flat |
| C6 | Ø6 × 22 shaft pressed 3.4 deep, vertical and horizontal holes | **Go:** pressed with a vise, holds, can't be turned by hand. Compare vertical with horizontal: the fork's bore is horizontal in print, so **the horizontal row decides** | `SHAFT_PRESS` (now 6.1) |
| C7 | Ø3 dowel and the bushing pushed in **from the bed side** (bottom face) | Measure the first-layer lip with calipers. **Go for the chamfer rule:** the plain hole catches or needs filing at its bottom edge while the `C` one starts cleanly. If both start the same, the chamfer isn't needed for that size | `LEAD_IN` (now 0.3) and the bed-face chamfers in gen_v5m; the cad-print-kit elephant-foot rule |
| C8 | TPU insert slid in from the `IN` end until the bump clicks into the dimple; pushed out from the far end | **Go:** slides with thumb force, clicks, stays put when shaken, pushes out with a thumb. **No-go:** needs pliers (too tight), or rattles or falls out (too loose) | `padsv5.py` `FIT` (now 0.1), `BUMP` / `DIMPLE`, shared by the v5 pad concepts |

The current values in `gen_v5m.py` (2026-12-10): `PRESS3` line 66, `TURN3` 68, `PRESS2` 70, `TAP_M2` 71,
`PT_PILOT` 72, `SHAFT_PRESS` 109, `BUSH_BORE` 110, `BUSH_CB` 111, `LEAD_IN` 783.

## Test hardware

These bought parts are not part of the coupon kit, which has no fasteners of its own. Have them on hand to test:

| Qty | Part | Repo model | For |
|---|---|---|---|
| 3–4 | Dowel pin ISO 8734 Ø3 m6, 6–10 long (hardened) | LIB-0012 … 0014 | C1, C2, C7 |
| 3 | Dowel pin ISO 8734 Ø2 m6 × 8 | LIB-0017 | C1 |
| 1 | Hand reamer Ø3.0 H7 | none | C2 |
| 1 | igus GFM-0608-04 flange bushing (ID 6, OD 8, flange 12 × 1, L 4) | LIB-0026 | C5, C7 |
| 1 | Ø6 shaft, short (e.g. the 6 × 22 of v5m) | LIB-0027 | C5 (turning check), C6 |
| 2–3 | M2 × 8 screws (button head or any head ≥ Ø3.5) | LIB-0024 | C3 |
| 1 | M2 tap (if tapping rather than self-cutting) | none | C3 |
| 1 | M2 × 3 heat-set insert (brass, OD ~3.6) | none | C3 |
| 2–3 | 2.5 × 6 or 2.5 × 8 PT / WN 1411 screws | LIB-0029 / LIB-0028 | C4 |

**Heat-set insert hole (C3): Ø3.2 × 4.0 deep, NEEDS CHECK.** This is my assumption: insert length 3 + 1 mm
(cad-print-kit). Published M2 brass insert holes range from 3.0 to 3.2 mm by maker, and 3.2 is McMaster's drill
size for one M2 brass insert. I did not find Ruthex's own value. Check the hole size printed on your insert bag
or datasheet and change `ins_d` in the generator if it differs.

## Print

- Plates (Bambu Studio projects, X2D 0.4, Textured PEI, from `tools/plates.py`):
  - [`exports/plates/v1_metal-hardware_plate1-petg_X1.3mf`](exports/plates/v1_metal-hardware_plate1-petg_X1.3mf): the 8 rigid coupons, PETG HF, 0.20 mm Standard. Bambu estimate **~19 g, ~59 min**. Slicer warnings: none.
  - [`exports/plates/v1_metal-hardware_plate2-tpu-95a_X1.3mf`](exports/plates/v1_metal-hardware_plate2-tpu-95a_X1.3mf): the C8 insert, TPU 95A. Bambu estimate **~1 g, ~5 min**. Slicer warnings: none.
- The aim was 10–15 g and under 45 min for the rigid plate. It came out at 19 g / 59 min. Lowering C2 and C7 from 5 to 4 mm only saved 1 g / 1 min, so most of the time doesn't come from the coupon volume. I kept the asked walls (≥ 2 to the edge, ≥ 2.5 between holes, ≥ 3 base) instead of thinning them. To get results sooner, print C1, C5, C6 and C7 first (`python3 tools/plates.py fit_coupons/v1_metal-hardware --only GRIP-0227,GRIP-0231,GRIP-0232,GRIP-0233 --tag first`).
- Orientation: [`print_orient.json`](print_orient.json) puts every coupon on its z = 0 face. Use the slicer's default walls and infill, the same settings as the finger parts. No supports needed: the C2 teardrop and the C6 round holes bridge like the finger's bores, and the C8 slot floor bridges 7 mm as on the proximal.
- [Sorting sheet](docs/v1_metal-hardware_sort-sheet_A4.pdf) (1:1 outlines, print at 100 %):

  [![Sorting sheet](docs/v1_metal-hardware_sort-sheet_A4_p1.png)](docs/v1_metal-hardware_sort-sheet_A4.pdf)

## Print list and fasteners

<!-- printlist:start -->
<!-- generated by tools/printlist.py; do not edit by hand -->
**9 prints from 9 STL files.** Single parts: print one of each. The `.3mf` and `.step` of each part are next to the STL.

| Qty | File (`exports/`) | Part | Material |
|---|---|---|---|
| 1 | `GRIP-0227_fit-coupon-dowel-press_X1.stl` | COUPON, FIT, DOWEL PRESS, D3 2.9/3.0/3.1, D2 1.9/2.0/2.1 (C1) | PETG, FDM |
| 1 | `GRIP-0228_fit-coupon-dowel-turn_X1.stl` | COUPON, FIT, DOWEL TURNING, D3 3.00/3.02/3.05 + HORIZONTAL 3.02 (C2) | PETG, FDM |
| 1 | `GRIP-0229_fit-coupon-m2-thread_X1.stl` | COUPON, FIT, M2 THREAD, PILOT 1.6 L1.75 / L4, HEAT-SET INSERT M2X3 (C3) | PETG, FDM |
| 1 | `GRIP-0230_fit-coupon-pt-screw_X1.stl` | COUPON, FIT, PT SCREW 2.5, PILOT 1.8/1.9/2.0 (C4) | PETG, FDM |
| 1 | `GRIP-0231_fit-coupon-bushing-bore_X1.stl` | COUPON, FIT, BUSHING BORE, GFM-0608-04, 8.0/8.1/8.2 (C5) | PETG, FDM |
| 1 | `GRIP-0232_fit-coupon-shaft-press_X1.stl` | COUPON, FIT, SHAFT PRESS, D6 6.0/6.1/6.2, VERTICAL + HORIZONTAL (C6) | PETG, FDM |
| 1 | `GRIP-0233_fit-coupon-bed-edge_X1.stl` | COUPON, FIT, BED EDGE, 3.1 AND 8.1 WITH / WITHOUT 0.3 CHAMFER (C7) | PETG, FDM |
| 1 | `GRIP-0234_fit-coupon-pad-slot_X1.stl` | COUPON, FIT, PAD SLOT, V5 PROXIMAL DOVETAIL + DIMPLE (C8) | PETG, FDM |
| 1 | `GRIP-0235_fit-coupon-pad-insert_X1.stl` | COUPON, FIT, PAD INSERT, V5 PROXIMAL TONGUE + BUMP, FLAT (C8) | TPU 95A, FDM |
<!-- printlist:end -->
<!-- fasteners:start -->
<!-- generated by tools/printlist.py from fasteners.json; edit that file -->
No fasteners: the coupons are test pieces. The bought parts you test in them (dowels, bushing, shaft, screws, insert) are listed in the README under Test hardware.

<!-- fasteners:end -->

There is no build plan: these are single test pieces, with no assembly.

## CAD and checks

- Generator: [`../tools/gen_fit_coupons.py`](../tools/gen_fit_coupons.py). Every size is a named parameter in each script (`d3_a`, `dt_b`, `pilot`, `bore_c`, `sh_a`, `d_press`, `dimple_d` …), and each label is a text expression of its parameter, so it relabels itself when the size changes. The C8 slot, tongue, dimple and bump are imported from `articulated_finger/tools/padsv5.py`, not copied.
- Labels: Liberation Sans **Bold** (installed system font; SolidCraft's built-in font has no bold), cap height 3.5 (IDs 4.0), 0.6 deep.
- Verifier: [`../tools/verify_fit_coupons.py`](../tools/verify_fit_coupons.py), log [`cad/fit-coupons.verify.log`](cad/fit-coupons.verify.log): **141/141 PASS**. It checks:
  - every hole, lead-in, counterbore, slot, dimple, tongue and bump changes the volume by its analytic amount;
  - every label removes material;
  - every hole's diameter, axis and position, read from body topology (cylinder faces, not volume);
  - walls (edge ≥ 2.0, between ≥ 2.5, horizontal holes ≥ 2.0 under and over);
  - label boxes ≥ 0.4 from every hole;
  - bbox and volume per coupon;
  - each saved `.sc` is the current build, and exports exist with the right STL bbox;
  - a rebuild with every diameter + 0.05;
  - the C8 tongue-to-slot gap of 0.1 on every face, in 2D on padsv5's polygons.

### Spec vs measured (CAD, from `model.faces`; the printed size is what the coupons are for)

| Coupon | Hole | Drawn Ø | Measured Ø (CAD) | Axis | Position | Spec wall | Measured wall (min) |
|---|---|---|---|---|---|---|---|
| C1 | Ø2 a / b / c | 1.9 / 2.0 / 2.1 | 1.900000 / 2.000000 / 2.100000 | Z | y 6.85, x 10.98 / 19.93 / 28.88 | edge ≥ 2, between ≥ 2.5 (all coupons) | C1 edge 2.50, between 5.30 (incl. lead-ins) |
| C1 | Ø3 a / b / c | 2.9 / 3.0 / 3.1 | 2.900000 / 3.000000 / 3.100000 | Z | y 16.85, same x | | |
| C2 | vertical a / b / c | 3.00 / 3.02 / 3.05 | 3.000000 / 3.020000 / 3.050000 | Z | y 7.33, x 12.37 / 24.10 / 35.83 | | edge 2.50, between 8.10 |
| C2 | horizontal | 3.02 (+ teardrop) | 3.020000 | Y | x 47.56, z 4.01 | under ≥ 2, over ≥ 2 | 2.50 / 2.00 |
| C3 | pilots L1.75 / L4.00 | 1.6 (cb 3.0) | 1.600000 (3.000000) | Z | y 7.10, x 13.89 / 28.68 | | edge 2.50, between 9.46 |
| C3 | insert | 3.2 × 4.0 | 3.200000 | Z | x 41.24 | | |
| C4 | pilots a / b / c | 1.8 / 1.9 / 2.0 | 1.800000 / 1.900000 / 2.000000 | Z | y 6.50, x 10.98 / 19.93 / 28.88 | | edge 2.50, between 7.00 |
| C5 | bores a / b / c | 8.0 / 8.1 / 8.2 (seat 12.4) | 8.000000 / 8.100000 / 8.200000 (12.400000) | Z | y 11.70, x 13.95 / 28.85 / 43.75 | between seats ≥ 2.5 | edge 2.50, between 2.50 |
| C6 | vertical a / b / c | 6.0 / 6.1 / 6.2 | 6.000000 / 6.100000 / 6.200000 | Z | y 8.90, x 11.05 / 20.20 / 29.45 | | edge 2.50, between 2.50 (incl. chamfers) |
| C6 | horizontal a / b / c | 6.0 / 6.1 / 6.2 | 6.000000 / 6.100000 / 6.200000 | Y | z 7.50, same x | over base ≥ 1, over hole ≥ 2 | 1.00 / 2.00, beside 2.80 |
| C7 | 3.1 / 3.1C / 8.1 / 8.1C | 3.1 / 3.1 / 8.1 / 8.1 | 3.100000 / 3.100000 / 8.100000 / 8.100000 | Z | y 9.85, x 10.98 / 21.73 / 33.61 / 45.49 | | edge 2.50, between 3.48 |

The label volume drops and the exact positions are in the log.

## Not checked

- **Every fit (NEEDS PRINT TEST).** The coupons exist to measure them. The go / no-go criteria above are my proposal, not tested.
- The **heat-set insert hole** Ø3.2 (NEEDS CHECK against the insert you buy).
- Label widths: the label-to-hole check uses estimated Liberation Sans Bold widths, checked against one measured label ("3.02" = 9.75 mm), not each label's real outline. The pictures show no overlap. Whether 3.5 mm bold digits come out readable at 0.4 mm nozzle is untested.
- The font: the scripts need Liberation Sans Bold installed. The SolidCraft Flatpak GUI may substitute another font when it rebuilds a file.
- C8: the insert is a **flat slab** (2.0 mm, my assumption between the fin-ray back flank 1.0 and the 4.5 envelope), so its snap force is not that of a fin-ray insert. It prints grip face down, while the P1 fin-ray concept prints on its side, so the tongue's layer direction differs from the planned inserts. The insert-in-slot fit was checked in 2D (FIT 0.1 per face, bump tip 0.35 into the 0.6 dimple, 0.3 radial clearance), not as a 3D clearance check.
- C4 tests vertical pilots only. The v5m clamp-collar screw runs along Y (horizontal in print, if the cap prints flat).
- Whether 19 g / 59 min (Bambu's estimate) holds on the machine.
