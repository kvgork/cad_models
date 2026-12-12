# base: general CAD files, reused across projects

Building blocks that more than one project needs: vendor models of bought parts (servos, boards, sensors) and, later, our own reusable parts (standard horns, mounting plates, …).

| Folder | PN | What | Notes |
|---|---|---|---|
| [feetech_sts3215](feetech_sts3215/SOURCE.md) | LIB-0009 | Feetech STS3215 serial-bus servo: **all 6 joints of the SO-101** leader and follower (C001 / C044 / C046 / C018 / C047 share one case); 45.2 × 24.7 × 35 mm | SO-ARM100 model (Apache-2.0) **incl. Ø20 horn**; interfaces measured vs Feetech drawing; per-joint variant table; placement matrix |
| [feetech_scs0009](feetech_scs0009/SOURCE.md) | LIB-0010 | Feetech SCS0009 micro serial-bus servo (6 V, 2.3 kg·cm, 23.3 × 12.1 × 25.25 mm) | vendor STEP (MIT via step.parts), interfaces measured, Z-up placement matrix |
| [iso8734_dowel-pin-d3](iso8734_dowel-pin-d3/SOURCE.md) | LIB-0011 … LIB-0016 | Steel dowel pins Ø3 m6 × 4 / 6 / 8 / 10 / 12 / 18 | own model (gen_base_hardware.py); ISO 8734 lists d3 from 8 long, the 4 / 6 are catalogue sizes (UNVERIFIED) |
| [iso8734_dowel-pin-d2](iso8734_dowel-pin-d2/SOURCE.md) | LIB-0017 | Steel dowel pin Ø2 m6 × 8 | own model |
| [m2_ball-joint](m2_ball-joint/SOURCE.md) | LIB-0018, LIB-0019 | M2 ball joint "L19" (AmazingHand type): socket + Ø5 ball, and the same socket with its shank cut to 12 | own model from Pollen's simulation meshes; swing 25.9° derived (UNVERIFIED) |
| [m2_threaded-rod](m2_threaded-rod/SOURCE.md) | LIB-0020 … LIB-0022 | M2 threaded rod cut to 36.7 / 20.3 / 11.5 | own model (thread not modelled) |
| [iso4032_nut-m2](iso4032_nut-m2/SOURCE.md) | LIB-0023 | Hex nut M2 | own model |
| [iso7380_screw-m2](iso7380_screw-m2/SOURCE.md) | LIB-0024 | Button head screw M2 × 8 | own model |
| [iso7089_washer-m2](iso7089_washer-m2/SOURCE.md) | LIB-0025 | Washer M2 | own model |
| [igus_gfm-0608-04](igus_gfm-0608-04/SOURCE.md) | LIB-0026 | igus iglidur G flanged bushing GFM-0608-04 (6 / 8 / 12 × 4, flange 1) | own model from the igus table |
| [shaft_d6](shaft_d6/SOURCE.md) | LIB-0027 | Steel shaft Ø6 × 22 | own model |
| [ejot_pt-screw-k25](ejot_pt-screw-k25/SOURCE.md) | LIB-0028, LIB-0029 | Screw for thermoplastics 2.5 × 8 / 2.5 × 6 (PT / Delta PT type) | own model; pilot Ø1.9 (0.75 d) |
| [din9021_washer-m2-5](din9021_washer-m2-5/SOURCE.md) | LIB-0030 | Large washer M2.5 (OD 8) | own model |

**Rules:**
- **Vendor files:** one folder per item, `base/<maker>_<model>/`, holding `<LIB-NNNN>_<name>.step` plus `SOURCE.md`. SOURCE.md records the source URL, licence, sha256, the interfaces measured on the model (`model.faces`, never from a picture), a cross-check against the datasheet, and a placement matrix.
- **Read-only, like `lib/`:** never edit a vendor file. A better model gets a new file and SOURCE.md entry.
- **Derived meshes:** STL and 3MF sit next to the STEP, exported in the same coordinates. Use them for visualisation only.
- **In assemblies:** insert the STEP with `file.insert_step`, set `component.metadata.set … bom_type: "purchased"`, and place it with the matrix from SOURCE.md.
- **Our own models of standard bought parts** (dowels, screws, nuts, ball joints, bushings; first used by `articulated_finger/concepts/v5_materials`): made by `tools/gen_base_hardware.py`, one folder per standard or maker, the script and `.sc` in `cad/`, STEP + STL next to `SOURCE.md` (no `exports/` folder: the audit treats a folder with `cad/` and `exports/` as a product version), a LIB number (they are bought), and SOURCE.md with the source of every dimension (V / UNVERIFIED), the origin and axes, and the built volume against the analytic one.
- **Our own reusable parts:** these get a `cad/` script and `exports/`, like a product, and a PN from their project code.

The older vendor parts stay in `lib/` (SO-101 arm parts, STS3215, RPLIDAR C1), because existing generators reference those paths. The STS3215 is also in `base/`, as a byte-identical copy (LFS stores it once); new designs use the `base/` one.
