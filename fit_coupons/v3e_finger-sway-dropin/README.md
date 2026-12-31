# v3e finger sway flexures: R2D drop-in fork for the v5e finger, plus full R1a / R2 forks on a wider test base (GRIP-9040)

The user on 2026-12-25, after printing and testing [v3d](../v3d_finger-size-flex/README.md) (GRIP-9037): "I have printed and tested the flex joints. Can you make a small version of R1A and R2 for use in the fingers?" Asked about the PLA set (predicted to crack): "PLA also fine".

User decisions (2026-12-25):
- **Where:** "Sway joint in v5e": R1a or R2 takes the place of the XSC cross-spring fork GRIP-0280 in the [v5e finger](../../articulated_finger/v5e_flex-sway/README.md) (GRIP-9032), with frame GRIP-0279 and the finger unchanged.
- **How:** "Coupons first (Rec.)": a drop-in part plus a small test base, tested before a finger version is built.
- **Which:** "A1: smaller R2 drop-in (Rec.)". At v3d size neither fits the frame as it is: GRIP-0279's stop pads reach to r 10.23 from the sway axis, inside the R 12 that v3d's flexures use. R2's leaves overlap the frame by 2.1 mm², R1a's moving bodies overlap it by 8.9 mm² and the fork by 30.7 mm². **R1a was dropped:** shrunk to clear the pads, it strains 3.05 % at 20° (what the user printed: 1.77 %). The smaller R2 (named R2D here) does fit.

**Added later the same day (R1a and R2 at full v3d size, base only).** The user asked: "Why are the other type of flex units nog on the plate, also do R1A and R2". Told that R1a and the full R2 do not fit the unchanged v5e frame, the user chose **"New frame, test-base only (Rec.)"**. So v3e now also has **GRIP-0323 (R1a)** and **GRIP-0324 (R2)** with v3d's exact leaves, and a second test base **GRIP-0325** that keeps R 12.6 round the sway axis free. **GRIP-0325 is not the v5e frame:** putting R1a or R2 in a finger needs a new frame, which means a later finger version. See [R1a and R2 at full size](#r1a-and-r2-at-full-size-grip-0323--0324-on-grip-0325-base-only).

The first part of v3e is **one drop-in fork, GRIP-0321**. It is GRIP-0280 X1 (imported as its STEP export, so the outside is the same part) with four changes:
1. GRIP-0280's five XSC strips are cut away.
2. Two **R2D leaves** go in their place: t 0.5, ±30° from the fork axis, crossing on the sway axis. The fixed half is 10.0 long and rooted on the foot top (z −8.66 = −10·cos 30°). The fork half is 11.4 long and rooted at the end of two slots in the fork top block.
3. The arm undersides (and the outer ribs' undersides over the pads) go up 0.28, so that the stop is at ±20° again (see Stop below).
4. A label "R2D" on the top.

The test base **GRIP-0322** is GRIP-0279's mount portion: its section with the stop pads, the foot slot (0.1 per side) and the two PT 2.5 pilots. It sits on a foot plate with two angle scales. An M3 rod pushed through the fork's MCP holes is the pointer and the load bar. So the fork can be tested alone, like v3d. A fork that passes is then built into a v5e finger in place of GRIP-0280 as a **fresh, untested print** (the tested one has had the threaded rod through its MCP press holes): best in a new v5e build from v5e step 7 on, or by stripping a built finger (Test 6).

Build (from the repo root): `python3 fit_coupons/tools/dropinflex.py && python3 fit_coupons/tools/wideflex.py && python3 fit_coupons/tools/gen_dropin_flex.py && tools/build.sh fit_coupons/v3e_finger-sway-dropin && python3 tools/plates.py fit_coupons/v3e_finger-sway-dropin --only GRIP-0321,GRIP-0322,GRIP-0323,GRIP-0324,GRIP-0325 --tag pla --material PLA && python3 tools/sortsheet.py fit_coupons/v3e_finger-sway-dropin && python3 tools/prep.py --pictures fit_coupons/v3e_finger-sway-dropin && python3 fit_coupons/tools/verify_dropin_flex.py && python3 fit_coupons/tools/docs_dropin_flex.py`. The v5e scan rerun (about 1.5 h): `python3 -u fit_coupons/tools/scan_dropin_flex.py`; after a rebuild that leaves GRIP-0321 unchanged, `--stage split`, `prep`, `report` refresh its log without rescanning (the split STLs must come out byte-identical).

Tools: [`../tools/dropinflex.py`](../tools/dropinflex.py) (R2D layout, FE, stop, gaps, buckling, predictions), [`../tools/wideflex.py`](../tools/wideflex.py) (R1a / R2 forks and GRIP-0325), [`../tools/gen_dropin_flex.py`](../tools/gen_dropin_flex.py), [`../tools/verify_dropin_flex.py`](../tools/verify_dropin_flex.py), [`../tools/scan_dropin_flex.py`](../tools/scan_dropin_flex.py) (the v5e collision scan with GRIP-0321), [`../tools/docs_dropin_flex.py`](../tools/docs_dropin_flex.py). The v3c / v3d / v5e tools (`pivotflex.py`, `fingerflex.py`, `flexsway_v5e.py`, `gen_v5_flex.py`, `scan_v5e.py`) are imported, not changed.

## Summary of the outcome (read this first)

- **Fits the v5e frame unchanged.** The outside is GRIP-0280's. The STL sections every 0.5 mm show that nothing was added outside the leaf zone and nothing removed outside the leaf zone, the arm trims and the label. The foot, flange, screw holes and MCP holes are the same. It drops in from above (3D insertion check) and turns to the pads at **±20.0°**, as GRIP-0280.
- **Strain 1.73 % at 20°**, below the 1.77 % / 1.90 % of v3d's R1a / R2 that the user printed in PLA ("PLA also fine") and below PETG's 2 %. It is still above the PLA design value of 1 % (`tools/materials.py`).
- **The pivot stays where it is:** shift 0.046 mm at 20° (XSC 0.233). Under the 14 N hold load it is 0.056 (PLA) / 0.059 (PETG); XSC 0.220. The MCP moves 2–26× less than with XSC under the v5e side loads (table below).
- **Torque at 20°: 77 N·mm (PLA) / 57 N·mm (PETG)** with the data-sheet E. That is below the 121 N·mm brake hold, but stiffer than XSC (52 / 38).
- **Buckling:** with the sway held by the rods it is about 5× safer than XSC (crit 180 N PLA / 134 N PETG; XSC 34 / 25 N). With the sway completely free (brakes released, rods slack) the two thin leaves are the weak case: crit 15.9 N (PLA) / 11.8 N (PETG), so a 14 N push buckles the PETG one. XSC is no better there: 14.2 / 10.6 N the same way. The 60 N hard push buckles both unless the sway is held rigidly, the risk the user accepted for XSC "for now".
- **Weights at r 24 for the test:** 10° ≈ 167 g (PLA) / 124 g (PETG); 20° ≈ 348 g / 259 g.
- **R1a and R2 (GRIP-0323 / 0324) on GRIP-0325, base only:** the leaves are v3d's, so the strain (1.77 / 1.90 %), torque and unloaded shift are v3d's numbers exactly. Both stop on GRIP-0325's pads at **±20.00°**. The leaf gaps stay ≥ 0.278 (R1a) / 1.225 (R2) within the stops. They need a new finger frame (not checked in any finger).
- One PLA and one PETG plate with all 5 parts: ~44 g, 103 min (PLA) / ~43 g, 110 min (PETG), no slicer warnings.

![Section](docs/dropin_section.png)

*The v5e frame section (grey, GRIP-0279) with GRIP-0321 at rest (black; GRIP-0280's XSC strips dashed green), and at the ±20° stops with the R2D leaves FE-deformed and the fork turned and shifted.*

![Curves](docs/dropin_curves.png)

## Spec (written before the build) and measured

| Item | Spec | Measured / predicted | Source |
|---|---|---|---|
| Interface to GRIP-0279 and the finger | GRIP-0280's, unchanged; frame and finger unchanged | outside = GRIP-0280 (bbox x −2.8 … 37.3, y ±12, z 47.5 … 73.16, diff 0.000); 82 sections: nothing added outside the leaf zone box, nothing removed outside the leaf zone / arm trims / label | verify `shape` |
| Leaves | v3d's proven R2 layout (the user chose a smaller R2) | R2D: 2 leaves t 0.5 (measured 0.498–0.500 at 3 x, centre line within 0.001), ±30°, 10.0 + 11.4 long | verify `shape` |
| Sway range and stops | ±20°, first contact on GRIP-0279's pads as in v5e | 3D: first contact at ±20.025° (vs GRIP-0279 and GRIP-0322), 0.31 clear at 18; 2D: ±20.02 (0.359 clear at 18) | verify `motion`, `model` |
| Leaf gaps while bending | ≥ 0.2 (v3d rule) every 5° to ±20 (the stops), reported to ±25 | within ±20: **0.350** to the fork (GRIP-0280's inner blocks, x 16.5 … 17.99), 0.820 to the foot / frame (Fz 14: 0.351 / 0.820); no leaf point leaves the leaf zone box. Past the stops (±25, which the pads prevent) a leaf would touch the inner blocks (−0.097) | `dropinflex.gap_scan` |
| Strain at 20° | ≤ PETG 2 % and ≤ what the user printed in PLA (1.77 %) | 1.73 % (25°: 2.18 %, past the stop) | FE |
| Torque at 20° | < brake hold 121 N·mm | 77.0 PLA / 57.4 PETG | FE, design E |
| Pivot shift | as small as v3d's R2 (0.064 at Fz 14) | 0.046 unloaded at 20°; Fz 14: 0.056 / 0.059; Fz 60: 0.093 / 0.114; Fy 5: 0.048 / 0.050 (PLA / PETG) | FE |
| Collisions in the v5e finger | none, with the new shift curve | v5e scan rerun with GRIP-0321: 6/6 PASS, no overlap > 0.02 over 8568 poses × 5 play cases; leaf zone clear by 0.49 | `scan_dropin_flex.py` |
| Test base | GRIP-0279's mount, as small as the interface allows | mount window equal to GRIP-0279's (XOR 0.00 mm² at 3 x, pilot teardrops left out); slot 12.24 (foot 12.04 + 2 × 0.1); 32.8 × 71 × 33.5 overall (the scales set the width) | verify `mount` |

## Interface vs GRIP-0280

| Interface | GRIP-0280 (v5e) | GRIP-0321 (v3e) | Evidence |
|---|---|---|---|
| Foot in the frame slot | \|y\| ≤ 6.02, z −13 … −8.66 rel, 0.1 per side in GRIP-0279 | same | sections; insertion check into GRIP-0279 and GRIP-0322 |
| Flange + screws | x 35.8 … 37.3; 2 × Ø2.7 at (±7.97, −10.83) for PT 2.5 × 8 into GRIP-0279's Ø1.9 × 7.5 pilots | same | sections |
| Fork, MCP side (press holes Ø3.1, cheeks, ribs) | as v5e | same | sections (x −2.6 … 16.4: XOR 0) |
| Arm undersides over the pads | z −3.2 rel | **z −2.92** (\|y\| 8.4 … 12, x 16.1 … 37.4) | trim of our part only; GRIP-0279 unchanged |
| Flexure | XSC: 5 strips t 0.9 crossing in 2 directions | **R2D: 2 leaves t 0.5 at ±30°**, crossing on the axis | FE + sections |
| Fork top block | solid | **2 slots** (0.6 gap round each fork-side leaf, from r 8.0 to 11.4) | sections |
| Label | none | **R2D** debossed 0.6 on the top | |
| Print orientation | flange back (+X) on the bed | same: sway axis = build Z, both leaves upright 20.8 tall | print_orient.json |

## Predicted values (compare your measurements with these)

FE: `dropinflex.py` (the v3c / v3d 2D co-rotational FE `pivotflex.GFE` on the R2D layout; 3D frame and buckling as v5e). Main numbers with the data-sheet E from `tools/materials.py` (PLA 2750, PETG 2050 MPa, direction XY: upright walls bending in their plane). v3d was predicted with the legacy E (3500 / 2000). The legacy values are in the results JSON for comparison: torque scales with E, while strain and the unloaded shift do not depend on it.

| | R2D PLA | R2D PETG | XSC (v5e) PLA |
|---|---|---|---|
| Torque 10° / 15° / 20° (N·mm) | 38.6 / 57.8 / 77.0 | 28.8 / 43.1 / 57.4 | – / – / 51.7 |
| Weight at r 24, 10° / 15° / 20° (g) | 167 / 254 / 348 | 124 / 190 / 259 | |
| Strain at 20° (25°) | 1.73 % (2.18 %) | 1.73 % (2.18 %) | 0.86 % |
| Pivot shift at 20°, unloaded | 0.046 | 0.046 | 0.233 |
| Pivot shift, max over ±20°, Fz 14 / Fz 60 / Fy 5 (mm) | 0.056 / 0.093 / 0.048 | 0.059 / 0.114 / 0.050 | 0.220 / 0.172 / – |
| MCP deflection Fz 14 / Fz 60 / Fx 5 / Fy 5 / Mz 100 (mm, legacy E) | 0.116 / 0.495 / 0.002 / 0.035 / 0.022 | | 0.241 / 1.032 / 0.052 / 0.204 / 0.149 |
| Buckling, sway held by the rods (5000 N·mm/rad) | 180 N (Fz 14 ratio 0.08) | 134 N (0.10) | 33.4 N |
| Buckling, sway completely free | 15.9 N (Fz 14 ratio 0.88) | **11.8 N (1.18)** | 14.2 N |
| Stop (first pad contact) | ±20.0° | ±20.0° | ±20.0° |

XSC numbers come from v5e's results. Its torque and buckling loads are scaled to the same data-sheet E here: 65.8 × 2750 / 3500 and 42.5 / 18.1 N × 2750 / 3500.

**Stop:** GRIP-0279's pads were drawn for XSC's pivot shift (0.233 mm at 20°, pushing the fork sideways). R2D shifts much less, so with GRIP-0280's arm undersides the fork lands on the pads at **±18.45°** (2D and 3D agree: 18.43°). Raising the arm undersides by 0.28 (minimum 0.276) puts the first contact back at ±20.0°. This is a change to our part only. The same 2D method gives XSC's own stop at ±20.00° (check of the method).

## R1a and R2 at full size (GRIP-0323 / 0324 on GRIP-0325, base only)

User (2026-12-25): "Why are the other type of flex units nog on the plate, also do R1A and R2". Decision: "New frame, test-base only (Rec.)". **These two forks do not fit the v5e frame GRIP-0279** (its pads reach to r 10.23, the leaves and moving bodies need R 12). They are tested on GRIP-0325 only. A finger with them needs a new frame with GRIP-0325's clearing and pads, which is a later finger version. There is **no v5e collision scan** for them, on purpose.

Both forks start from GRIP-0280 X1 (imported STEP, the same method as GRIP-0321) and keep its MCP side, cheeks, foot and flange plate. Changes (all mine, see Assumptions):
- **GRIP-0323 (R1a):** everything rigid inside R 12.6 (v3d's root-arc radius) is cut over the leaf zone (x 16.0 … 37.3), and a 45° cone carries that clearing forward under the columns (so nothing hangs flat 0.5 over the moving bodies in print). Then v3d R1a's leaves and bodies go in: bow-tie B2, inner bodies I1 / I3, leaves t 0.5 / 0.45, 7.9 long, at 15° and 45°. The M wedge and caps join the fork, the F wedge and caps the foot. The top block is raised to z 14.6 (2.0 roof over the clearing). Label R1A.
- **GRIP-0324 (R2):** GRIP-0280's XSC strips are cut (as for GRIP-0321) and v3d R2's two leaves go in: t 0.6, ±40°, 2 × 11.4, crossing on the axis. Root slots in the fork top block and in a new foot head (\|y\| ≤ 8.6, from z −10.3) give the free length. GRIP-0280's inner blocks (\|y\| 4.5 … 10 at the axis) are cut back with a 45° gable, because R2's leaves sweep there. Label R2.
- **Both:** **outer stop arms** at \|y\| 12 … 15.5 from x 12 to the flange, outside R 12. The stop is there now, not on GRIP-0280's pads at r 10.2. The flange is widened to \|y\| 12.6, with GRIP-0280's two holes filled and new Ø2.7 holes at (±10.6, −10.83), since R2's head needs room. Each fork's arm underside is set so that it lands on the same pads at exactly 20° with its own FE shift: R1a dz −0.056, R2 +0.056. Their shifts at 20° point opposite ways (0.058 / 0.057 mm), so one pad drawing can't serve both without this.
- **GRIP-0325:** GRIP-0322's block, foot plate and scales, 33 wide. In the leaf zone it has the R 12.6 clearing, the foot slot (0.1 per side), R2's head pocket (0.1) and two stop pads under the outer arms (r 13.4 … 15.6, drawn for the mean shift). It has two Ø1.9 × 7.5 teardrop pilots for the new flange holes. Label R12. Only one fork goes in at a time; the other is parked in the CAD assembly.

### Interface vs GRIP-0280 (R1a / R2)

| Interface | GRIP-0280 (v5e) | GRIP-0323 R1a / GRIP-0324 R2 | Evidence |
|---|---|---|---|
| MCP side, cheeks, front columns | as v5e | same, except R1a's 45° cone inside R 12.6 (x < 16) and R2's inner-block gable | verify `shape`: sections every 0.5 mm, nothing added / removed outside the listed regions |
| Foot in the slot | \|y\| ≤ 6.02, z −13 … −8.66 | same; R2 adds a head \|y\| ≤ 8.6, z −10.3 … −8.66 | sections; insertion into GRIP-0325 |
| Flange + screws | \|y\| ≤ 9.97, holes at (±7.97, −10.83) | \|y\| ≤ 12.6, holes at **(±10.6, −10.83)** (old ones filled) | sections; GRIP-0325 pilots at the new axes |
| Stop faces | arm undersides z −3.2 at \|y\| 10 … 12, on GRIP-0279's pads | outer arms \|y\| 12 … 15.5, underside **z −3.256 (R1a) / −3.144 (R2)**, on GRIP-0325's pads | 2D + 3D stop checks |
| Leaf zone | XSC, 5 strips | v3d R1a (R 12 bow-tie) / v3d R2 (2 leaves) | FE + measured leaf thickness |
| Fits GRIP-0279 / a v5e finger | yes | **no** (needs a new frame) | by design |

### Predicted values R1a / R2 (vs v3d)

`wideflex.py`: the v3d layouts (`fingerflex.py`) on the same FE (`pivotflex.GFE`), plus the new rigid parts and pads in the gap scan.

| | R1a PLA | R1a PETG | R2 PLA | R2 PETG |
|---|---|---|---|---|
| Strain at 20° (25°) | 1.77 % (2.21 %), = v3d | same | 1.90 % (2.38 %), = v3d | same |
| Torque at 20°, legacy E (as v3d predicted) | 136.1 = v3d | 77.8 = v3d | 159.4 = v3d | 91.1 = v3d |
| Torque 10° / 20°, data-sheet E (N·mm) | 53.8 / 107.0 | 40.1 / 79.7 | 62.8 / 125.3 | 46.8 / 93.4 |
| Weight at r 24, 10° / 15° / 20° (g) | 232 / 354 / 483 | 173 / 264 / 360 | 271 / 414 / 566 | 202 / 308 / 422 |
| Pivot shift at 20°, unloaded | 0.058 = v3d | 0.058 | 0.057 = v3d | 0.057 |
| Pivot shift max over ±20°, Fz 14 / Fz 60 / Fy 5 (mm) | 0.031 / 0.086 / 0.065 | 0.024 / 0.131 / 0.069 | 0.066 / 0.100 / 0.057 | 0.070 / 0.116 / 0.058 |
| Stop on GRIP-0325 (2D) | ±20.00° (0.445 clear at 18) | | ±20.00° (0.466 clear at 18) | |
| Leaf gaps within ±20 (unloaded): leaf-leaf / leaf-body / body-body | 1.617 / 0.278 / 0.489 | | 3.514 / 1.225 / – | |
| Same past the stops (±25); v3d alone | 1.594 / 0.207 / 0.447; v3d 1.594 / 0.207 / 0.447 | | 3.501 / 0.985 / –; v3d 3.501 / 1.831 | |
| Buckling: rods (5000 N·mm/rad) / sway free | 294 / 42.6 N | 219 / 31.8 N | 245 / 22.7 N | 183 / 16.9 N |
| MCP deflection Fz 14 / Fz 60 / Fy 5 (mm, legacy E) | 0.211 / 0.906 / 0.056 | | 0.131 / 0.562 / 0.019 | |

At 20° the torque (data-sheet E) of R2 PLA, 125 N·mm, is above the v5e brake hold of 121 N·mm; R1a PLA (107) and both PETG are below it. On the test base there is no brake, so this matters only for a future finger. The 20° weights go up to ~570 g: the weight list is now 100 … 750 g.

![R1a / R2 sections](docs/wide_section.png)

*GRIP-0323 (top) and GRIP-0324 (bottom) on GRIP-0325 at x 26.9: at rest (STL sections), and at ±20° with the v3d leaves FE-deformed and the rigid parts turned and shifted onto the pads.*

## Build plan (all NEEDS PRINT TEST)

![Sorting sheet](docs/GRIP-9040_assy-finger-sway-dropin-coupons_sort-sheet_A4_p1.png)

Sorting sheet: [docs/GRIP-9040_assy-finger-sway-dropin-coupons_sort-sheet_A4.pdf](docs/GRIP-9040_assy-finger-sway-dropin-coupons_sort-sheet_A4.pdf) (print at 100 %).

<!-- dims:start -->
<!-- generated by fit_coupons/tools/docs_dropin_flex.py -->
| PN | Name | Size x × y × z (mm, model axes) | How to tell it |
|---|---|---|---|
| GRIP-0321 | fork-flexure-r2-dropin | 40.1 × 24.0 × 25.7 | looks like GRIP-0280 from outside; label R2D on the top; 2 leaves crossing at the axis (an X) in the leaf zone |
| GRIP-0322 | flex-test-base-v5e-slot | 32.8 × 71.0 × 33.5 | block with the frame's slot and pads, foot plate 71 wide, 2 wedge scales with ticks, label V3E |
| GRIP-0323 | fork-flexure-r1a-wide | 40.1 × 31.0 × 27.6 | wide arms (33 across) and a raised top with label R1A; a bow-tie with 4 short leaves round the axis |
| GRIP-0324 | fork-flexure-r2-wide | 40.1 × 31.0 × 25.7 | wide arms (33 across), label R2; 2 long leaves crossing at the axis (an X), a block under the foot |
| GRIP-0325 | flex-test-base-r12 | 32.8 × 71.0 × 33.5 | wider block (33) with a round clearing in the leaf zone, 2 pads outside it, foot plate 71 wide, label R12 |
<!-- dims:end -->

<!-- prep:start -->
<!-- generated by tools/prep.py from prep.json; edit that file -->
### Step 0: Preparation (mise en place)
Do this before step 1, so the test never stops for a knife or a screwdriver. One set per material: do every item for the PLA set and again for the PETG set. Every fit here is drawn, not printed: **NEEDS PRINT TEST**.
**NEEDS PRINT TEST:** this step-0 procedure (tools, checks, times) is new and has not been tried on a real build of this kit yet; note what fails or is missing and fix prep.json.
**Tools:** Flush cutter and a sharp deburring knife: brims, elephant foot at the leaf roots, slot and foot edges; 4 × PT screw 2.5 × 8 (LIB-0028) and a matching screwdriver (base/README.md (EJOT PT K25)): the flange screws, 2 per base (steps 2 and 5); M3 threaded rod, 300 mm stock (LIB-0036), a hacksaw or cutter and a file (base/README.md In stock: yes): the 44 mm test rod (pointer and load bar); Digital calipers: rod length, the 30 / 14 mm stick-out; A G-clamp or quick clamp, test weights 100 … 750 g with a thread loop (not in the base/README.md stock list): the test (base clamped on a table edge, weights hung at r 24); The sorting sheet printed at 100 %: laying the parts out.
#### GRIP-0321 fork-flexure-r2-dropin ×1
- [ ] **Clean up:** brim off with a knife only near the two leaves; deburr the flange back (bed face) edges, the foot and the 2 flange holes. Never file, bend or scrape a leaf (a nick changes the spring). Tool: flush cutter, deburring knife. Check: both leaves are one continuous wall over their full 20.8 height; the label R2D reads on the top.
- [ ] **Cut:** the first layer free with a knife where elephant foot (~0.2) joined a leaf to a slot wall (drawn gap 0.6) or the two leaves where they cross. Tool: sharp knife (from the flange back). Check: holding the foot, the fork turns by hand to about ±20° and springs back to straight.
#### GRIP-0322 flex-test-base-v5e-slot ×1
- [ ] **Clean up:** brim off; deburr the slot edges and the slot floor corners (the foot sits on the floor), and the 2 pilot mouths on the back face. Tool: flush cutter, deburring knife. Check: no first-layer lip in the slot; the scale ticks are clean.
- [ ] **Test-fit:** the foot of GRIP-0321 into the slot from above (0.1 per side drawn), then out again. Tool: fingers. Check: it slides down without force and does not rock sideways.
#### GRIP-0323 fork-flexure-r1a-wide ×1
- [ ] **Clean up:** brim off with a knife only near the bow-tie and its 4 short leaves; deburr the flange back (bed face) edges, the foot and the 2 flange holes. Never file, bend or scrape a leaf. Tool: flush cutter, deburring knife. Check: all 4 leaves and the 2 inner bands are continuous walls over the full 20.8 height; the label R1A reads on the top.
- [ ] **Cut:** the first layer free with a knife where elephant foot (~0.2) joined the bow-tie to a wedge or cap (drawn gaps from 0.21). Tool: sharp knife (from the flange back). Check: holding the foot, the fork turns by hand to about ±20° and springs back to straight.
#### GRIP-0324 fork-flexure-r2-wide ×1
- [ ] **Clean up:** brim off with a knife only near the two leaves; deburr the flange back edges, the foot head and the 2 flange holes. Never file, bend or scrape a leaf. Tool: flush cutter, deburring knife. Check: both leaves are one continuous wall over their full 20.8 height; the label R2 reads on the top.
- [ ] **Cut:** the first layer free with a knife where elephant foot joined a leaf to a root slot wall (drawn gap 0.6) or the two leaves where they cross. Tool: sharp knife (from the flange back). Check: holding the foot, the fork turns by hand to about ±20° and springs back.
#### GRIP-0325 flex-test-base-r12 ×1
- [ ] **Clean up:** brim off; deburr the slot and head-pocket edges and floor corners, the 2 pads and the 2 pilot mouths on the back face. Tool: flush cutter, deburring knife. Check: no first-layer lip in the slot or pocket; the scale ticks are clean.
- [ ] **Test-fit:** the foot of GRIP-0323 and then of GRIP-0324 into the slot from above (0.1 per side drawn), then out again. Tool: fingers. Check: each slides down without force and does not rock sideways; GRIP-0324's head sits in the pocket.
#### Test rod: M3 threaded rod (LIB-0036 stock) ×1
- [ ] **Cut:** the M3 rod to 44 mm; file the ends and the first thread at each end. Tool: hacksaw or cutter, file, calipers. Check: 44 ±0.5; it goes into an MCP hole of GRIP-0321 (Ø3.1) by hand with a twist.
#### Lay out
- [ ] **Lay out:** Lay every part on its outline on the sorting sheet ([PDF](docs/GRIP-9040_assy-finger-sway-dropin-coupons_sort-sheet_A4.pdf), print at 100 %), the prepared ones with their checks done. Check: no outline is left empty.
![Step 0: the parts laid out, the ones with preparation work coloured and named](docs/build/step0_prep.png)
<!-- prep:end -->

**Step 1: fork into the base.** Hold GRIP-0321 by its top block and lower it straight down into GRIP-0322 (−Z). The foot goes into the slot and the flange stops against the back face. It should slide without force: the slot is 0.1 wider than the foot on each side (**NEEDS PRINT TEST**). Do not hold it by the leaves.

![Step 1](docs/step1_fork.png)

**Step 2: two flange screws.** Drive the 2 PT screws 2.5 × 8 (LIB-0028) from behind (+X side, as in v5e step 7; the screw points −X) through the flange holes (Ø2.7) into the pilots (Ø1.9 × 7.5, printed as teardrops). Stop when the head sits on the flange: the screw forms its own thread in the plastic, so overtightening strips it (**NEEDS PRINT TEST**). Check that the fork still springs back to straight.

![Step 2](docs/step2_screws.png)

**Step 4: R1a fork into the second base.** Lower GRIP-0323 (label R1A) straight down into GRIP-0325 (label R12) (−Z): the foot goes into the slot, the flange stops against the back face. Hold it by the top block, never by the bow-tie. The R2 fork GRIP-0324 goes into the same base later (Test 7), one fork at a time (**NEEDS PRINT TEST**: slot 0.1 per side, R2's head pocket 0.1).

![Step 4](docs/step4_wide_fork.png)

**Step 5: two flange screws on the wide flange.** Drive 2 PT screws 2.5 × 8 (LIB-0028) from behind (+X side, screw pointing −X) through GRIP-0323's flange holes at y ±10.6 into GRIP-0325's pilots (Ø1.9 × 7.5 teardrops). Stop when the head sits (**NEEDS PRINT TEST**). Check that the fork springs back to straight.

![Step 5](docs/step5_wide_screws.png)

## Test procedure (all NEEDS PRINT TEST)

Do the whole procedure with the PLA set, then again with the PETG set (the rod moves over). Write the readings in Results.

**Test 1: rod in.** Push the 44 mm M3 rod through both MCP holes of GRIP-0321 (Ø3.1, along Y), turning it a little, until 30 mm stick out on one side (measured from the axis: the rod end is the pointer at r 30). About 14 mm stick out on the other side. The rod is held only by the snug holes: no nuts (none in stock). The thread can mark the Ø3.1 press holes, so **this GRIP-0321 stays a test part**: a finger gets a fresh, untested print (Test 6). (A smooth Ø3 rod would not mark them, but the stock dowels are 16 mm at most, too short for a pointer.) For the other direction, push the rod over to the other side.

![Test 1](docs/step3_rod.png)

**Test 2: clamp.** Clamp the base on a table edge with a G-clamp on the back corners of the foot plate (x 20 … 35.8, beside the block). Let the front edge (x 3) overhang the table by about 15 mm (table edge near x 18, the clamp still fully on the table), so the rod (x 0) and the weights hang free of the table. The scales stand upright on both sides.

**Test 3: free swing.** Turn the rod by hand to each side. It must reach the pads at **20°** on the scale (ticks every 5°, long ticks at 0 / ±10 / ±20). Note the angle where it stops: below 19° or above 21° means the stop or the shift is not as drawn. Let go: it must spring back to 0 ±1°.

**Test 4: torque.** Tie a thread loop round the rod at r 24 (24 mm from the axis, 12 mm out from the fork's wall face) and hang weights. Read the angle on the scale. Predicted:

| Angle | PLA | PETG |
|---|---|---|
| 10° | ~167 g | ~124 g |
| 15° | ~254 g | ~190 g |
| 20° (on the pads) | ~348 g | ~259 g |

Do not hang more than about 1.5× the 20° weight: the pads take the rest, and the leaves do not go past the stop.

**Test 5: cycles and set.** Turn the rod 50 times to each stop. Then let go and read the zero: a set above 1° means the leaves crept (PLA is the more likely one). Look for whitening at the leaf roots (foot top, slot ends) and at the crossing.

**Test 7: R1a and R2 on GRIP-0325.** Do Tests 1–5 on GRIP-0325 with GRIP-0323 (R1a), with the same rod and clamp. Then take the 2 flange screws out, lift GRIP-0323 out, put GRIP-0324 (R2) in from above and screw it on (step 5 again), and repeat. Both must stop at **20°** on the pads (between 19 and 21). Predicted weights at r 24:

| Angle | R1a PLA | R1a PETG | R2 PLA | R2 PETG |
|---|---|---|---|---|
| 10° | ~232 g | ~173 g | ~271 g | ~202 g |
| 15° | ~354 g | ~264 g | ~414 g | ~308 g |
| 20° (on the pads) | ~483 g | ~360 g | ~566 g | ~422 g |

Compare the stiffness and any set with GRIP-0321 (R2D) on GRIP-0322. These two are base-only: do not try them in a v5e finger (they hit GRIP-0279's pads).

**Test 6 (optional): in the finger.** Use a **fresh, untested GRIP-0321** from the same material (not the one from Tests 1–5). A built v5e finger does not let the fork just be lifted out: the levers (v5e step 8) block the flange screws, the MCP dowels are pressed and glued (CA) in GRIP-0280's cheeks (step 9), and the rods tie the finger to the hand shafts (steps 10–11). Simplest: **build a new v5e with GRIP-0321 in place of GRIP-0280 from v5e step 7 on** (steps 0–6 unchanged). To convert a built finger instead (see the v5e README for each step): 1. rods off: the three horn-end balls from the shaft arms (M2 × 8 from the front) and the two lug balls from the proximal (step 11, 10 in reverse); 2. levers off: washer + PT 2.5 × 6 out of each shaft end, pull the three levers (step 8); 3. push the two glued MCP dowels out of the cheeks from inside to outside with a Ø2.5 … 3 pin punch, holding the cheek, and lift the finger out (GRIP-0280 is probably damaged and lost; the dowels are new from stock); 4. both flange screws out, lift GRIP-0280 up out of the slot; 5. GRIP-0321 in from above, flange screws back (step 7); 6. levers back at their straight-pose angles (step 8); 7. finger in, new Ø3 × 4 dowels pressed and glued (step 9); 8. rods back (steps 10–11) and re-zero them (step 12). Then check the sway by hand: ±20° to the pads, springs back, nothing rubs. The collision scan says nothing touches (Checks), but that is the model, not the print. **NEEDS PRINT TEST** (also whether the dowels come out without splitting the arm holes).

## Results (fill in)

| Set | Stop + / − (°) | Zero after swing (°) | Weight at 10° / 15° / 20° (g) | After 50 cycles: zero (°), whitening | Fits: slot / flange screws / rod | In the finger (optional) |
|---|---|---|---|---|---|---|
| PLA R2D (GRIP-0321) | | | | | | |
| PETG R2D (GRIP-0321) | | | | | | |
| PLA R1a (GRIP-0323) | | | | | | – |
| PETG R1a (GRIP-0323) | | | | | | – |
| PLA R2 (GRIP-0324) | | | | | | – |
| PETG R2 (GRIP-0324) | | | | | | – |

## Print plates

| Plate | Parts | Material | Filament | Time | Slicer warnings |
|---|---|---|---|---|---|
| [`exports/plates/GRIP-9040_assy-finger-sway-dropin-coupons_plate1-petg_X1.3mf`](exports/plates/GRIP-9040_assy-finger-sway-dropin-coupons_plate1-petg_X1.3mf) | GRIP-0321 … GRIP-0325 (all 5) | PETG HF | ~43 g | ~110 min | none |
| [`exports/plates/GRIP-9040_assy-finger-sway-dropin-coupons_pla_plate1-pla_X1.3mf`](exports/plates/GRIP-9040_assy-finger-sway-dropin-coupons_pla_plate1-pla_X1.3mf) | GRIP-0321 … GRIP-0325 (all 5) | PLA Basic | ~44 g | ~103 min | none |

Bambu X2D, Textured PEI, 0.4 nozzle (`tools/printer.json`). Slicer output: [docs/plates_slice.log](docs/plates_slice.log). GRIP-0321 prints on its flange back (+X down), so the sway axis is build Z and both leaves are upright walls on the bed. That is the v3d rule, and GRIP-0280 printed the same way. GRIP-0322 prints on its foot plate. GRIP-0323 / 0324 print like GRIP-0321 (flange back down, every leaf upright), GRIP-0325 like GRIP-0322. Do not let the slicer re-orient any part.

## Print list

<!-- printlist:start -->
<!-- generated by tools/printlist.py; do not edit by hand -->
**5 prints from 5 STL files.** Quantities counted from the assembly `cad/GRIP-9040_assy-finger-sway-dropin-coupons.json` (purchased parts left out). The `.3mf` and `.step` of each part are next to the STL.

| Qty | File (`exports/`) | Part | Material |
|---|---|---|---|
| 1 | `GRIP-0321_fork-flexure-r2-dropin_X1.stl` | FORK, SWAY FLEXURE, DROP-IN FOR GRIP-0280: SAME FORK / FOOT / FLANGE, LEAVES = R2D CARTWHEEL (2 LEAVES T 0.5 AT +-30 DEG JOINED ON THE AXIS, 10.0 + 11.4 LONG), 2 TOP-BLOCK SLOTS, ARM UNDERSIDES -0.28, ARTICULATED FINGER V5E | PLA/PETG, FDM |
| 1 | `GRIP-0322_flex-test-base-v5e-slot_X1.stl` | BASE, FLEXURE TEST, GRIP-0279 MOUNT PORTION (FOOT SLOT 0.1 PER SIDE, STOP PADS, 2 PT 2.5 PILOTS) ON A FOOT PLATE, 2 ANGLE SCALES FOR AN M3 ROD POINTER AT R 30 | PLA/PETG, FDM |
| 1 | `GRIP-0323_fork-flexure-r1a-wide_X1.stl` | FORK, SWAY FLEXURE R1A (V3D GRIP-0307 BUTTERFLY LEAVES AND BODIES), GRIP-0280 FORK / FOOT WITH NOTHING RIGID INSIDE R 12.6 OF THE SWAY AXIS, TOP BLOCK RAISED, FLANGE SCREWS AT Y 10.6, TEST BASE GRIP-0325 ONLY (NEEDS A NEW FINGER FRAME) | PLA/PETG, FDM |
| 1 | `GRIP-0324_fork-flexure-r2-wide_X1.stl` | FORK, SWAY FLEXURE R2 (V3D GRIP-0309 CARTWHEEL: 2 LEAVES T 0.6 AT +-40 DEG, 11.4 + 11.4), GRIP-0280 FORK WITH A FOOT HEAD FOR THE FIXED ROOTS, INNER BLOCKS CUT, FLANGE SCREWS AT Y 10.6, TEST BASE GRIP-0325 ONLY (NEEDS A NEW FINGER FRAME) | PLA/PETG, FDM |
| 1 | `GRIP-0325_flex-test-base-r12_X1.stl` | BASE, FLEXURE TEST FOR R1A / R2 FORKS: FOOT SLOT 0.1 PER SIDE + R2 HEAD POCKET, NOTHING INSIDE R 12.6 IN THE LEAF ZONE, STOP PADS IN FRONT OF THE LEAF ZONE, 2 PT 2.5 PILOTS AT Y 10.6, 2 ANGLE SCALES (NOT THE V5E FRAME) | PLA/PETG, FDM |
<!-- printlist:end -->

## Fastener BOM

<!-- fasteners:start -->
<!-- generated by tools/printlist.py from fasteners.json; edit that file -->
GRIP-0321 is held in the test base GRIP-0322 (and later in the v5e frame GRIP-0279) like GRIP-0280: 2 PT screws through the flange into the D1.9 x 7.5 pilots (6.5 mm engagement). GRIP-0323 (R1a) and GRIP-0324 (R2) go one at a time into the second base GRIP-0325 with 2 more PT screws (base only, no finger frame for them). Test hardware: one M3 threaded rod cut to 44 mm from the 300 mm stock, pushed through the fork's two MCP press holes (D3.1) as the pointer and load bar. No nuts (none in stock): the rod is held by the snug holes. Fits not printed yet: NEEDS PRINT TEST. One set per material: a PLA and a PETG set need this twice (the rod can move from set to set).

**Shopping list**

| Qty | Item |
|---|---|
| 4 | PT screw 2.5 x 8, pan washer head, WN 1411 (LIB-0028) |
| 1 | Threaded rod M3, cut 44 mm from the 300 mm stock (LIB-0036) |

**Where they go**

| Qty | Fasteners (each) | Where |
|---|---|---|
| 4 | PT screw 2.5 x 8, pan washer head, WN 1411 (LIB-0028) | 2 per test base: flange of GRIP-0321 to GRIP-0322 (D2.7 through the flange into the D1.9 x 7.5 pilots at y +-7.97; the same 2 screws hold it in GRIP-0279 when it replaces GRIP-0280 in a v5e finger), and flange of GRIP-0323 or GRIP-0324 to GRIP-0325 (new holes at y +-10.6, same pilot size); the parked fork needs none |
| 1 | Threaded rod M3, cut 44 mm from the 300 mm stock (LIB-0036) | test rod: through both MCP press holes of GRIP-0321 (x 0, along Y), sticking out 30 mm (from the axis) on the side under test, about 14 mm on the other; weights hang from a thread loop at r 24 |
<!-- fasteners:end -->

## Checks

- `verify_dropin_flex.py`: **67/67 PASS**, see [`cad/finger-sway-dropin.verify.log`](cad/finger-sway-dropin.verify.log) (model, script, shape vs GRIP-0280, mount vs GRIP-0279, 3D stop and insertion, rod, scan, print; plus for R1a / R2: leaf parameters and torque / strain / shift equal to v3d's GRIP-0307 / 0309, leaf thickness on the STLs, flange and foot mount on GRIP-0325, 2D and 3D stops at ±20° (3D first contact 19.97°), insertion from above, rod on GRIP-0325, islands).
- `scan_dropin_flex.py`: see [`cad/GRIP-9040_assy-finger-sway-dropin-coupons.v5e-scan.verify.log`](cad/GRIP-9040_assy-finger-sway-dropin-coupons.v5e-scan.verify.log). This reruns the v5e collision scan (every finger part at 8568 poses × 5 shaft-play cases) with GRIP-0321's rigid / fixed split in place of GRIP-0280's and with the R2D shift curve. Why rerun it: the shift changes by up to 0.279 mm against XSC, more than the smallest v5e gaps (0.15–0.19 mm). v5e's own scan folder and log are not touched (copy in `.agent-state/scan_v3e`). Result **6/6 PASS**: 301 pairs scanned (1544 reused from v5d, STLs byte-identical), no overlap deeper than 0.02 in any case. The closest pairs with GRIP-0321 are the same as with GRIP-0280: 0.018 to the proximal (v5e 0.018) and 0.167 to ball socket 2a (v5e 0.185). Flange, foot and screw heads are ≥ 1.2 from every moving part. Nothing comes within 0.3 of the leaf zone (closest 0.49) over 42840 poses. The log's "max |shift| over ±20 0.0449" is the larger of the two shift components (|z| at 20°: 0.0109, −0.0449); the 0.046 elsewhere in this README is the vector length of the same shift (0.0462).

## Assumptions (mine, not user decisions)

- The name R2D, the ±30° angle, t 0.5 and the 10.0 / 11.4 lengths (A1 as offered). 0.5 instead of v3d's 0.6 keeps the strain at 20° below what the user printed.
- Raising GRIP-0321's arm undersides by 0.28 to keep the ±20° stop, instead of changing GRIP-0279.
- Data-sheet E (`tools/materials.py`) for torque, weights and buckling; nothing on this printer is measured yet (the v4 strength coupons will).
- The test rod is an M3 threaded rod held by the MCP holes' fit, without nuts. Weights hang at r 24 as in v3d.
- The test base pilots print as horizontal teardrops (GRIP-0279 prints them upright and round).
- R2D as the v5e drop-in (the user chose A1). R1a / R2 at full size were added later at the user's request, base only.
- For R1a / R2: the clearing radius 12.6 (v3d's root arcs), the 45° cone and gable, the raised R1a top (14.6), the outer stop arms at \|y\| 12 … 15.5 with per-fork underside offsets (−0.056 / +0.056) so that one pad drawing gives ±20° for both, the wider flange with new holes at \|y\| 10.6, R2's foot head (8.6 × from z −10.3), GRIP-0325's size (33 wide). All mine.

## Not checked

- Every fit and every predicted number until printed: slot 0.1 per side, the pilots in this print direction, the rod in the MCP holes, the leaves' real stiffness and set. **NEEDS PRINT TEST.**
- The real E and strain limit of PLA / PETG on this printer (data-sheet values; the user's v3d PLA set survived 1.77–1.90 % without numbers).
- Fatigue over many cycles (only the 50-cycle test above).
- Buckling with the sway free (brakes released, rods off or slack): in the model R2D PETG buckles at 11.8 N, **below the 14 N hold load** (Fz 14); PLA 15.9 N (ratio 0.88). XSC is the same or worse (10.6 / 14.2 N). With the rods on (built finger) it is 134 / 180 N. Not tested; Fz 60 buckles both unless the sway is held rigidly (accepted for XSC "for now").
- Interlayer stress in GRIP-0321's MCP side walls (loaded across the layers, as GRIP-0280) is **not computed** here. v5e's block section gave 3.81 MPa ≤ 5 at Fz 60 (area 143.4 mm²); GRIP-0321's sections there are 1.3–2.5 % smaller in area (arm trims, label), so expect a few % more. **NEEDS PRINT TEST.**
- The test base's foot slot prints in another direction than GRIP-0279's (base on its foot plate, frame on its back): a good fit in the base does not prove the fit in the frame.
- The leaves are checked in 2D (FE, prisms over the zone length) and the rigid parts in 3D. Twisting of the leaves about the fork axis (the 3D frame reports only the MCP deflection) is not checked against the slot walls.
- The flange screws' thread in GRIP-0322's and GRIP-0325's horizontal pilots (only the hole is checked).
- R1a / R2 (GRIP-0323 / 0324) in any finger: **no v5e scan, no frame**. They are base-only; a finger needs a new frame (later version). Their MCP side and cheeks are GRIP-0280's, but the outer stop arms make them 31 wide (GRIP-0280: 24), which a finger lane must allow.
- Interlayer stress in GRIP-0323 / 0324 (as for GRIP-0321, not computed). R1a's 45° cone thins the cheeks just in front of the leaf zone (inside R 12.6); the outer arms (from x 12) carry the load there. The remaining cheek wall is not measured.
