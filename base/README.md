# base: general CAD files, reused across projects

Building blocks that more than one project needs: vendor models of bought parts (servos, boards, sensors) and, later, our own reusable parts (standard horns, mounting plates, …).

| Folder | PN | What | Notes |
|---|---|---|---|
| [feetech_sts3215](feetech_sts3215/SOURCE.md) | LIB-0009 | Feetech STS3215 serial-bus servo: **all 6 joints of the SO-101** leader and follower (C001 / C044 / C046 / C018 / C047 share one case); 45.2 × 24.7 × 35 mm | SO-ARM100 model (Apache-2.0) **incl. Ø20 horn**; interfaces measured vs Feetech drawing; per-joint variant table; placement matrix |
| [feetech_scs0009](feetech_scs0009/SOURCE.md) | LIB-0010 | Feetech SCS0009 micro serial-bus servo (6 V, 2.3 kg·cm, 23.3 × 12.1 × 25.25 mm) | vendor STEP (MIT via step.parts), interfaces measured, Z-up placement matrix |
| [iso8734_dowel-pin-d3](iso8734_dowel-pin-d3/SOURCE.md) | LIB-0011 … LIB-0016, LIB-0032, LIB-0033 | Steel dowel pins Ø3 m6 × 4 / 6 / 8 / 10 / 12 / 18 (LIB-0016) / 14 (LIB-0032) / 16 (LIB-0033) | own model (gen_base_hardware.py); ISO 8734 lists d3 from 8 long, the 4 / 6 are catalogue sizes (UNVERIFIED). **× 18 is not in stock: use × 16** |
| [iso8734_dowel-pin-d2](iso8734_dowel-pin-d2/SOURCE.md) | LIB-0017, LIB-0034 | Steel dowel pin Ø2 m6 × 8 (LIB-0017) / × 12 (LIB-0034) | own model; × 12 in stock, × 8 not stated |
| [m2_ball-joint](m2_ball-joint/SOURCE.md) | LIB-0018, LIB-0019 | M2 ball joint "L19" (AmazingHand type): socket + Ø5 ball, and the same socket with its shank cut to 12 | own model from Pollen's simulation meshes; swing 25.9° derived (UNVERIFIED) |
| [m2_threaded-rod](m2_threaded-rod/SOURCE.md) | LIB-0020 … LIB-0022, LIB-0035 | M2 threaded rod cut to 36.7 / 20.3 / 11.5, and the 300 stock length (LIB-0035) | own model (thread not modelled); any cut length: `rod_spec('M2', L)` in gen_base_hardware.py |
| [m3_threaded-rod](m3_threaded-rod/SOURCE.md) | LIB-0036 | M3 threaded rod, 300 stock length | own model (thread not modelled, Ø3.0); any cut length: `rod_spec('M3', L)` |
| [iso4032_nut-m2](iso4032_nut-m2/SOURCE.md) | LIB-0023 | Hex nut M2 | own model |
| [iso7380_screw-m2](iso7380_screw-m2/SOURCE.md) | LIB-0024 | Button head screw M2 × 8 | own model |
| [iso7089_washer-m2](iso7089_washer-m2/SOURCE.md) | LIB-0025 | Washer M2 | own model |
| [igus_gfm-0608-04](igus_gfm-0608-04/SOURCE.md) | LIB-0026 | igus iglidur G flanged bushing GFM-0608-04 (6 / 8 / 12 × 4, flange 1) | own model from the igus table |
| [shaft_d6](shaft_d6/SOURCE.md) | LIB-0027 | Steel shaft Ø6 × 22 | own model |
| [ejot_pt-screw-k25](ejot_pt-screw-k25/SOURCE.md) | LIB-0028, LIB-0029 | Screw for thermoplastics 2.5 × 8 / 2.5 × 6 (PT / Delta PT type) | own model; pilot Ø1.9 (0.75 d) |
| [din9021_washer-m2-5](din9021_washer-m2-5/SOURCE.md) | LIB-0030 | Large washer M2.5 (OD 8) | own model |
| [waveshare_rp2350-touch-lcd-1-28](waveshare_rp2350-touch-lcd-1-28/SOURCE.md) | LIB-0031 | Waveshare RP2350-Touch-LCD-1.28 board (round 1.28 in touch LCD, IMU, USB-C) | vendor STEP (Waveshare wiki); measured interfaces in SOURCE.md |
| [waveshare_1-28inch-touch-lcd](waveshare_1-28inch-touch-lcd/SOURCE.md) | LIB-0037 | Waveshare 1.28inch Touch LCD module (SKU 24155): its **touch lens Ø38.51** is the panel on the RP2350 board, missing from LIB-0031 | vendor STEP + DXF values (Waveshare wiki); use only the touch body; placement matrix for desk_display v2 |

## In stock (2026-12-18)

The user's words (2026-12-18): "I have gotten parts ... m3 pins in length 4,6,8,10,12,14 and 16 mm, m2 pins in length 12 mm, m2 and m3 threaded rods and tools to tap holes in those sizes. also the ball joints". Confirmed in the same session: the pins are hardened dowels ISO 8734 m6 (Ø3 and Ø2), the rods are 300 mm stock cut to length, the ball joints are the M2 "L19" type only. Prefer these in new designs.

| Item | PN (model) | In stock |
|---|---|---|
| Dowel pin Ø3 m6 × 4 / 6 / 8 / 10 / 12 / 14 / 16 | LIB-0011 … LIB-0015, LIB-0032, LIB-0033 | yes |
| Dowel pin Ø3 m6 × 18 | LIB-0016 | **no**: use × 16 (LIB-0033). Used by fit_coupons v3c (R3 centre pin), articulated_finger v5d / v5e (MCP cheek pin), v5m concept |
| Dowel pin Ø2 m6 × 12 | LIB-0034 | yes |
| Dowel pin Ø2 m6 × 8 | LIB-0017 | **not stated** (unknown; used by v5d / v5e / v5m as the E ball axle): ask before relying on it, or cut a × 12 |
| M2 threaded rod, 300 | LIB-0035 (stock), cut lengths LIB-0020 … 0022 | yes (cut per design) |
| M3 threaded rod, 300 | LIB-0036 (stock) | yes (cut per design) |
| M2 ball joint "L19" (socket + Ø5 ball) | LIB-0018 (LIB-0019 = shank cut to 12) | yes |
| Taps M2 and M3 (with their tap tools) | none (tools) | yes. Which tap drills / reamers came with them: not stated |
| Hand reamer Ø3.0 H7 (needed for dowel *turning* holes, fit_coupons C2) | none | not stated |
| M2 nut / M2 × 8 button screw / M2 washer / igus GFM-0608-04 / Ø6 × 22 shaft / 2.5 PT screws / M2.5 large washer | LIB-0023 … LIB-0030 | not stated |

A new cut rod length: add `SPECS['<key>'] = rod_spec('M2' | 'M3', L)` in `tools/gen_base_hardware.py`, a PARTS.md row (next free LIB, folder `base/m2_threaded-rod` / `base/m3_threaded-rod`), then `python3 tools/gen_base_hardware.py --build <key>` (only that part is built; the folder's other parts are eval'd, not rebuilt).

## Holes for these parts in prints (Bambu X2D, PETG / PLA, 0.4 nozzle)

**Every printed value here is a draft until printed and measured: NEEDS PRINT TEST.** None of the fit_coupons v1 coupons (GRIP-0227 … 0233) has been printed yet (2026-12-18), so no value below is measured on these parts. "Drawn" = the diameter in CAD; small vertical holes print 0.1–0.2 small (measured on printed pins, v8 couplers 2026-11-19, cad-print-kit); horizontal holes print smaller still: use a teardrop (point up) or a coupon-measured offset. Every hole that a part enters from the bed side gets a 0.3 × 45° chamfer there (elephant foot ~0.2, no slicer compensation in tools/printer.json; 0.3 was not enough on GRIP-0203, which needed banded 0.37 / 0.26: cad-print-kit).

| Part | Use | Metal-shop value | Drawn in the print | Source | Status |
|---|---|---|---|---|---|
| Dowel Ø3 m6 | pressed in (fixed) | H7 hole = transition / light press | **Ø3.1** + 0.3 × 45° lead-in; CA glue if loose | gen_v5m `PRESS3` (rule: drawn pin + 0.1, from printed pins in v8, cad-print-kit); coupon C1 GRIP-0227 tests 2.9 / 3.0 / 3.1 | NEEDS PRINT TEST |
| Dowel Ø2 m6 | pressed in | as above | **Ø2.1** + lead-in | gen_v5m `PRESS2`; coupon C1 tests 1.9 / 2.0 / 2.1 | NEEDS PRINT TEST |
| Dowel Ø3 m6 | turning (pivot) | Ø3 F7 / G7 for a running fit (an m6 pin in H7 is too tight to turn) | **Ø3.02, then ream Ø3.0 H7** and run the pin in | gen_v5m `TURN3`; coupon C2 GRIP-0228 (3.00 / 3.02 / 3.05 vertical + 3.02 horizontal teardrop) | NEEDS PRINT TEST; reamer not stated as in stock. Without a reamer: Ø3.2 (0.1 per side, as the printed-pin play rule) is my assumption, untested |
| Dowel Ø2 m6 | turning | as above | no repo value; my assumption: Ø2.02 + ream Ø2.0 H7, or Ø2.2 unreamed | none (assumption) | NEEDS PRINT TEST |
| M2 thread | tapped in the print | tap drill **1.6** (ISO 2306, from memory: UNVERIFIED) | **Ø1.6** (prints ~1.4–1.5): run a Ø1.6 drill through, then tap M2; ≥ 1.75 mm of thread (coupon tests 1.75 and 4.0) | gen_v5m `TAP_M2` (AmazingHand guide: drill 1.5 / 1.6, tap M2); coupon C3 GRIP-0229 | NEEDS PRINT TEST |
| M3 thread | tapped in the print | tap drill **2.5** (ISO 2306, from memory: UNVERIFIED) | my assumption **Ø2.6** (prints ~2.4–2.5), drill 2.5 through, tap M3. Repo value for a self-tapping M3 screw (no tap): Ø2.7 vertical | cad-print-kit (Ø2.7 self-tap pilot, user 2026-11-29); no coupon yet | NEEDS PRINT TEST |
| M3 thread, often undone | heat-set insert instead of a tap | – | Ø4.0–4.2 blind, ≥ 1 mm deeper than the insert | cad-print-kit | NEEDS PRINT TEST |
| M2 rod | passes through (clearance) | ISO 273 medium **2.4** | **Ø2.4** vertical (prints ~2.2–2.3, still free) | ISO 273 (from memory: UNVERIFIED); no repo coupon | NEEDS PRINT TEST |
| M3 rod | passes through (clearance) | ISO 273 medium **3.4** | **Ø3.4** vertical | cad-print-kit (rotating M3 pin hole Ø3.4); v5m `ACCESS` 3.4 passes a Ø3 dowel | NEEDS PRINT TEST |
| M2 / M3 rod | sliding along it | – | Ø2.4 / Ø3.4 (fdm_clearance 0.2 per side) | cad-print-kit | NEEDS PRINT TEST |
| M2 L19 ball joint, socket | shank onto the rod | – | **no printed hole**: the Ø4.0 shank's Ø1.8 bore self-taps onto the M2 rod (8.25 deep, ball centre 7.0 … 15.25) | m2_ball-joint SOURCE.md (Pollen's model) | bore depth UNVERIFIED |
| M2 L19 ball joint, socket | room round it | – | pocket r **4.3** round the Ø7.5 head (r 3.75 + 0.55); a Ø4 shank passing a wall: my assumption Ø4.4; swing ≤ 25.9° (derived, UNVERIFIED); two full joints need ≥ 30.5 between ball centres (LIB-0019 cut-12 shanks for shorter rods) | gen_v5m `WALL_RELIEF` 8.6; cad-mechanism (v5m) | NEEDS PRINT TEST |
| M2 L19 ball joint, ball (Ø2 bore) | stud in a print | – | an M2 × 12 screw into a tapped **Ø1.6** hole (as M2 thread above), or a Ø2 dowel pressed into **Ø2.1** | gen_v5m (K studs `TAP_M2`, E ball axle `PRESS2`) | NEEDS PRINT TEST |

**Rules:**
- **Vendor files:** one folder per item, `base/<maker>_<model>/`, holding `<LIB-NNNN>_<name>.step` plus `SOURCE.md`. SOURCE.md records the source URL, licence, sha256, the interfaces measured on the model (`model.faces`, never from a picture), a cross-check against the datasheet, and a placement matrix.
- **Read-only, like `lib/`:** never edit a vendor file. A better model gets a new file and SOURCE.md entry.
- **Derived meshes:** STL and 3MF sit next to the STEP, exported in the same coordinates. Use them for visualisation only.
- **In assemblies:** insert the STEP with `file.insert_step`, set `component.metadata.set … bom_type: "purchased"`, and place it with the matrix from SOURCE.md.
- **Our own models of standard bought parts** (dowels, screws, nuts, ball joints, bushings; first used by `articulated_finger/concepts/v5_materials`): made by `tools/gen_base_hardware.py`, one folder per standard or maker, the script and `.sc` in `cad/`, STEP + STL next to `SOURCE.md` (no `exports/` folder: the audit treats a folder with `cad/` and `exports/` as a product version), a LIB number (they are bought), and SOURCE.md with the source of every dimension (V / UNVERIFIED), the origin and axes, and the built volume against the analytic one.
- **Our own reusable parts:** these get a `cad/` script and `exports/`, like a product, and a PN from their project code.

The older vendor parts stay in `lib/` (SO-101 arm parts, STS3215, RPLIDAR C1), because existing generators reference those paths. The STS3215 is also in `base/`, as a byte-identical copy (LFS stores it once); new designs use the `base/` one.
