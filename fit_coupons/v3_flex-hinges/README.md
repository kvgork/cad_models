# v3 flexure hinges: test coupons for the sway flexure (GRIP-9033)

The user asked on 2026-12-18: "Make a plate with the different kind of flexible hinges to test and compare them."

These are the flexure types from the articulated finger's [sway-flexure concept](../../articulated_finger/concepts/v5_flex_sway/README.md), with the XSC hinge built exactly as the kit part GRIP-0280 of [v5e](../../articulated_finger/v5e_flex-sway/README.md). Print them, feel them, and measure them before trusting v5e. Each coupon is one printed part: a base, the hinge and an arm. The coupons have the same base, the same arm and lever, the same pivot point, the same scale, stops and reference holes. Only the leaves differ, plus the two faces they root in.

This is an X1 kit. It is CAD-checked, **not printed**. Every fit, stiffness, strain and stop below is **NEEDS PRINT TEST**: the numbers are model predictions for the measurements to be compared against.

**Tools**
- Geometry, predictions and pivot-shift solver: [`../tools/flexhinge.py`](../tools/flexhinge.py) writes [`../tools/flexhinge_results.json`](../tools/flexhinge_results.json). It runs `articulated_finger/tools/flexsway.py`'s models on the coupon leaf layout.
- Generator: [`../tools/gen_flex_hinges.py`](../tools/gen_flex_hinges.py) writes `cad/GRIP-9033_assy-flex-hinge-coupons.json`, `print_orient.json` and `fasteners.json`.
- Verifier: [`../tools/verify_flex_hinges.py`](../tools/verify_flex_hinges.py) writes [cad/flex-hinge-coupons.verify.log](cad/flex-hinge-coupons.verify.log).
- Pictures: [`../tools/docs_flex_hinges.py`](../tools/docs_flex_hinges.py).

Build: `python3 fit_coupons/tools/flexhinge.py && python3 fit_coupons/tools/gen_flex_hinges.py && tools/build.sh fit_coupons/v3_flex-hinges && python3 tools/plates.py fit_coupons/v3_flex-hinges --only GRIP-0281,GRIP-0282,GRIP-0283,GRIP-0284,GRIP-0285,GRIP-0286,GRIP-0287 --tag pla --material PLA && python3 fit_coupons/tools/verify_flex_hinges.py && python3 fit_coupons/tools/docs_flex_hinges.py`.

## The coupons

| ID (label) | PN | Hinge | Why it is here |
|---|---|---|---|
| XSC09 (`XSC 0.9`), **2 printed** | GRIP-0281 | Comb cross-spring exactly as GRIP-0280: 5 strips 1 2 1 2 1, ±30°, L 20, t 0.9, widths 9.55 / 8.05 (the bed-most strip is 4.18 wide, as on GRIP-0280 where it runs on to the flange) | The v5e hinge. The second one is for the destructive tests. |
| XSC08 (`XSC 0.8`) | GRIP-0282 | As XSC09 with t 0.8 | Printed leaves come out 0.8–1.0: thickness series |
| XSC10 (`XSC 1.0`) | GRIP-0283 | As XSC09 with t 1.0 | Same |
| XSC45 (`XS45 0.9`) | GRIP-0284 | Comb cross-spring, 7 strips 1 2 1 2 1 2 1 at ±45°, L 20, t 0.9, 8.0 / 8.0 wide | Concept variant XSC45 |
| XS3 (`XS3 0.9`) | GRIP-0285 | Separated cross-spring, 3 leaves 1 2 1 at ±45°, L 20, t 0.9, 9.6 / 9.6 | Concept variant XS3 |
| CW (`CW 0.9`) | GRIP-0286 | Cartwheel: two full-height leaves crossing at 90°, joined at the pivot, L 32, t 0.9 | Concept variant CW: the most exact pivot, but stiff and highly strained |
| LH (`LH 0.9`) | GRIP-0287 | Single leaf (living hinge) on the pivot, full height, L 20, t 0.9 | Concept variant LH: soft in twist and side load |

Not included:
- **TB** (torsion bar). Its bar runs along the hinge axis, so the arm block would sit on top of the bar and the 40 mm lever would print over air. The same base and arm are impossible. The concept had already ruled it out, because twisting shears the layers.
- **TPU** insert. It needs a TPU part, a rigid carrier and its own TPU plate. The brief said to skip it unless it was trivial.

![leaf sections](docs/flex-hinges_leaves.png)

## Spec (written before the build)

| Item | Requirement | Measured / computed | Source |
|---|---|---|---|
| Same body | Same base outline, arm, lever, pointer, scale, stops and reference holes. Only the leaves and their root faces change. | Verifier: frame, lever, pointer, arm outline and base front are identical. The pads differ by each hinge's FE pivot shift at the stop (up to 0.3 mm). | brief |
| Pivot | Nominal pivot at x 0 y 0 in every coupon, the same distance from the reference holes | Measured on every STL: the leaf crossing (LH: the leaf line and the middle of its root faces) lies within 0.02 of (0, 0). The hole centres are within 0.02 of the drawn ones. See the log. | brief |
| Leaves in the GRIP-0280 print condition | Hinge axis = build Z. Each leaf is a stack of full layers in its own bending plane. The separated strips above the bed start on a bridge between the blocks. | As built. The XSC strips have the same z ranges as GRIP-0280's x ranges (z = 37.3 − x). | brief, v5e |
| Leaf thickness | t as drawn | 0.8 / 0.9 / 1.0, measured on the STL sections ±0.01 (log) | |
| Load | Load slot at r 40 across the lever. It is cut from the top down to mid-height (z 10.4), so the thread pulls at the hinge's mid-height. | Slot 2.0 wide, centre r 40. The thread's line of action is uncertain by ±1 mm (±2.5 % torque). | brief |
| Angle scale | Pointer on the arm against a debossed scale on the base, ±25°, 5° ticks | Pointer tip at r 47. Scale ring r 48–53, ±32°. Ticks every 5° (3.5 long at 0 / ±10 / ±20, 2.0 long at the others), 0.6 wide, 0.6 deep. At r 48, 1° = 0.84 mm. The pointer and the ticks are both at z 5, so there is no parallax. | brief |
| Stops | Hard stops at ~±25°, so the leaves cannot be overbent | The arm's legs land flat on two base pads at **±25.00°** (rigid arm with each hinge's FE pivot shift). The arm stays ≥ 0.48 clear of the base and frame up to ±23°. | brief |
| Pivot shift readable to ~0.2 mm | A method that really resolves it | 4 D3 dowels in reference holes A1 A2 (arm) and B1 B2 (base). Calipers over the dowels, then `flexhinge.py shift`. A synthetic test with ±0.02 caliper noise gives a worst error of **0.073 mm**, so a 0.2 mm shift can be resolved. This depends on tight dowels. | brief, my method |
| Clamp | Base clamps in a small vise or screws to a board (as specified; the tests now use a G-clamp on a table edge, user decision 2026-12-24: see Step 2) | The base block is 20.8 thick (bed face and top face are the jaw faces), 44 wide. Two Ø3.4 holes (M3) in the low base plate. | brief |
| Label | Debossed type + t on each coupon | `XSC 0.9` … `LH 0.9`, Liberation Sans Bold, 4 mm high, 0.6 deep, on the base top face. Each label cut removes 17–21 mm³ (log). | brief |
| Size | 8 coupons on one 256 bed (X2D printable x ≥ 20.5) | Each coupon is 58 × 77 × 20.8. 8 fit on one plate per material (see below). | brief |

![overview](docs/flex-hinges_overview.png)

## Predicted values (compare your measurements with these)

From `flexhinge_results.json`, which runs flexsway.py's models on the coupon leaf layout:
- 2D co-rotational beams, unloaded (pure moment), for torque, strain and pivot shift;
- the 3D linear frame at 0° with the sway free, for the off-axis loads;
- `flexsway_v5e.buckle` for buckling.

E is 3500 MPa for PLA and 2000 MPa for PETG. These are flexsway.py's assumptions, not measured values: the coupons are there to measure them. Strain and pivot shift do not depend on E. Torque scales with E: PETG = PLA × 0.57.

XSC09 reproduces GRIP-0280's model numbers exactly (65.8 N·mm at 20°, shift 0.233, strain 0.86 %). The verifier checks this against `flexsway_v5e_results.json`.

| Coupon | PN | t | L | widths 1 / 2 | Torque 10° / 20° / 25° PLA (N·mm) | Weight at r 40 for 10° / 20° PLA (g) | Torque 20° PETG | Strain 20° / 25° | Pivot shift max over ±10 / ±20 / ±25 (mm) | Stop (model) |
|---|---|---|---|---|---|---|---|---|---|---|
| XSC09 | GRIP-0281 | 0.9 | 20 | 9.55 / 8.05 | 32.7 / 65.8 / 82.5 | 85 / 178 | 37.6 | 0.86 / 1.10 % | 0.059 / 0.233 / 0.363 | ±25.00° |
| XSC08 | GRIP-0282 | 0.8 | 20 | 9.55 / 8.05 | 23.0 / 46.2 / 57.9 | 59 / 125 | 26.4 | 0.77 / 0.98 % | 0.059 / 0.233 / 0.363 | ±25.00° |
| XSC10 | GRIP-0283 | 1.0 | 20 | 9.55 / 8.05 | 44.9 / 90.2 / 113.2 | 116 / 245 | 51.5 | 0.96 / 1.22 % | 0.059 / 0.233 / 0.363 | ±25.00° |
| XSC45 | GRIP-0284 | 0.9 | 20 | 8.00 / 8.00 | 29.8 / 60.6 / 76.5 | 77 / 164 | 34.6 | 0.92 / 1.18 % | 0.072 / 0.284 / 0.441 | ±25.00° |
| XS3 | GRIP-0285 | 0.9 | 20 | 9.60 / 9.60 | 35.8 / 72.7 / 91.8 | 93 / 197 | 41.5 | 0.92 / 1.18 % | 0.072 / 0.284 / 0.441 | ±25.00° |
| CW | GRIP-0286 | 0.9 | 32 | 20.80 / 20.80 | 192.4 / 383.9 / 479.1 | 498 / 1041 | 219.4 | 2.01 / 2.52 % | 0.022 / 0.085 / 0.131 | ±25.00° |
| LH | GRIP-0287 | 0.9 | 20 | 20.80 / – | 38.6 / 77.2 / 96.5 | 100 / 209 | 44.1 | 0.79 / 0.98 % | 0.051 / 0.203 / 0.316 | ±25.00° |

"Weight" means the mass that holds the arm at that angle with the arm horizontal: m = torque / (9.81 × 40 × cos θ). The 1.0 % strain limit for long life in PLA comes from the concept and is an assumption. At the 25° stop it is exceeded by XSC09 (1.10 %), XSC10, XSC45 and XS3 (1.18–1.22 %), but those are short test holds. **CW reaches 2.5 % at the stop: in PLA it may crack there.** That is a result worth recording, not a fault of the coupon. CW at 20° already needs about 1 kg (a water bottle).

Off-axis stiffness, for the "by hand" comparison (PLA, 3D linear model at 0°):

| Coupon | Push 1 N out of plane at the slot (mm) | Twist 10 N·mm about the arm (°) | Side 5 N at the pivot (mm) | Pull 10 N along the arm (mm) | Push along the arm that buckles it, sway free (N) | Arm self-weight torque, solid (N·mm) |
|---|---|---|---|---|---|---|
| XSC09 | 0.039 | 0.031 | 0.0074 | 0.0050 | 24.0 | 2.59 |
| XSC08 | 0.044 | 0.035 | 0.0083 | 0.0056 | 16.8 | 2.59 |
| XSC10 | 0.035 | 0.028 | 0.0066 | 0.0045 | 32.9 | 2.59 |
| XSC45 | 0.065 | 0.013 | 0.0040 | 0.0079 | 17.8 | 2.68 |
| XS3 | 0.077 | 0.027 | 0.0033 | 0.0066 | 21.4 | 2.68 |
| CW | 0.022 | 0.002 | 0.0024 | 0.0049 | 45.8 | 2.38 |
| LH | 0.014 | 1.798 | 0.7537 | 0.0031 | 27.3 | 2.49 |

What you should feel:
- **LH** twists and slides sideways easily (1.8° per 10 N·mm, 0.75 mm at 5 N sideways).
- All the others feel rigid out of plane.
- **CW** is by far the stiffest to swing.
- The XSC thickness series should scale roughly as t³: 23 / 33 / 45 N·mm at 10°.

The buckling numbers are for a push along the arm toward the base with the arm free to swing. They are a different load case from v5e's MCP loads, so they cannot be compared directly with v5e's 18 / 43 N. Arm self-weight: the solid arm is about 15–17 g with its centre at r ~17, which gives at most 2.6 N·mm. Zeroing the scale with no weight takes it out (see Test 1).

Stops at ±25° with the FE pivot shift (the arm's legs land flat on the pads):

![stops](docs/flex-hinges_stops.png)

## Build plan and test procedure (all NEEDS PRINT TEST)

Each coupon is one printed part, so there is nothing to assemble: the steps below fit the test hardware and run the tests. The pictures are drawn from the exported STLs and the generator outlines (the parts are single bodies, so `tools/build_guide_named.py` has no separate parts to colour); the sorting sheet is under [Sorting sheet](#sorting-sheet).

**Test hardware** (not in the fastener BOM; the coupons have no fasteners):
- 4 × D3 × 10 dowel pins (LIB-0014), moved from coupon to coupon. 3 mm drill bit shanks also work.
- Digital calipers.
- Test weights: coins, nuts, or a bag of water weighed on a kitchen scale, roughly 50 g to 1.1 kg. Thread or a wire hook.
- A G-clamp or quick clamp, used on a table edge (user decision 2026-12-24: no vise), and a small flat scrap (wood) for its pad.
- A luggage scale for the hand loads (optional).

<!-- prep:start -->
<!-- generated by tools/prep.py from prep.json; edit that file -->
### Step 0: Preparation (mise en place)
Do this to the loose coupons before step 1, so the tests run without stopping to press a dowel or clean a hole. The reference dowels move from coupon to coupon: press them into the coupon you test first.
**NEEDS PRINT TEST:** this step-0 procedure (tools, checks, times) is new and has not been tried on a real build of this kit yet; note what fails or is missing and fix prep.json.
**Tools:** Flush cutter and a deburring knife: brims, supports, strings, bed-edge lips; Small vice or a flat tool: press fits (push straight); 2.5 mm pin punch: pushing dowels out from the bed face; 4 × dowel Ø3 × 10 (LIB-0014) (base/README.md In stock: yes); Digital calipers: checks; The sorting sheet printed at 100 %: laying the parts out.
#### GRIP-0281 flex-coupon-xsc-t09 ×2
- [ ] **Clean up:** brim off; deburr the base and arm blocks' bed edges. Do not touch the hinge leaves (0.8–1.0 thick: a knife nick changes the spring). Tool: flush cutter, deburring knife. Check: the leaves are whole and straight; the arm rests near 0°.
- [ ] **Pre-press:** one Ø3 × 10 dowel into each of the four reference holes (Ø3.1, through) from the top face (label side, +Z), about 6 mm deep so 4 mm stands proud. This is the coupon tested first; the dowels move to the next coupon after its tests. Tool: small vice or flat tool. Check: no dowel wobbles (a loose one spoils the pivot-shift readings); 4 mm proud, measured with calipers.
#### GRIP-0282 flex-coupon-xsc-t08 ×1
- [ ] **Clean up:** brim off; deburr the base and arm blocks' bed edges. Do not touch the hinge leaves (0.8–1.0 thick: a knife nick changes the spring). Tool: flush cutter, deburring knife. Check: the leaves are whole and straight; the arm rests near 0°.
#### GRIP-0283 flex-coupon-xsc-t10 ×1
- [ ] **Clean up:** brim off; deburr the base and arm blocks' bed edges. Do not touch the hinge leaves (0.8–1.0 thick: a knife nick changes the spring). Tool: flush cutter, deburring knife. Check: the leaves are whole and straight; the arm rests near 0°.
#### GRIP-0284 flex-coupon-xsc45 ×1
- [ ] **Clean up:** brim off; deburr the base and arm blocks' bed edges. Do not touch the hinge leaves (0.8–1.0 thick: a knife nick changes the spring). Tool: flush cutter, deburring knife. Check: the leaves are whole and straight; the arm rests near 0°.
#### GRIP-0285 flex-coupon-xs3 ×1
- [ ] **Clean up:** brim off; deburr the base and arm blocks' bed edges. Do not touch the hinge leaves (0.8–1.0 thick: a knife nick changes the spring). Tool: flush cutter, deburring knife. Check: the leaves are whole and straight; the arm rests near 0°.
#### GRIP-0286 flex-coupon-cw ×1
- [ ] **Clean up:** brim off; deburr the base and arm blocks' bed edges. Do not touch the hinge leaves (0.8–1.0 thick: a knife nick changes the spring). Tool: flush cutter, deburring knife. Check: the leaves are whole and straight; the arm rests near 0°.
#### GRIP-0287 flex-coupon-lh ×1
- [ ] **Clean up:** brim off; deburr the base and arm blocks' bed edges. Do not touch the hinge leaves (0.8–1.0 thick: a knife nick changes the spring). Tool: flush cutter, deburring knife. Check: the leaves are whole and straight; the arm rests near 0°.
#### Lay out
- [ ] **Lay out:** Lay every part on its outline on the sorting sheet ([PDF](docs/GRIP-9033_assy-flex-hinge-coupons_sort-sheet_A4.pdf), print at 100 %), the prepared ones with their checks done. Check: no outline is left empty.
![Step 0: the parts laid out, the ones with preparation work coloured and named](docs/build/step0_prep.png)
<!-- prep:end -->

**Step 1: dowels (prepared in step 0).** The four D3 × 10 dowels are in the reference holes of the first coupon from step 0 (top face, the label side, +Z, about 6 mm deep, 4 mm proud). The holes are drawn Ø3.1 (the v5 press size) and go right through, with 0.3 lead-ins both ends. To move them to the next coupon, push them out from the bed face with a 2.5 pin punch and press them in the same way. Check that they do not wobble: a loose dowel spoils the pivot-shift readings.

![step 1](docs/step1_dowels.png)

**Step 2: torque at 10° and 20° (weights).** Clamp the coupon on a table edge with a G-clamp or quick clamp (user decision 2026-12-24; the picture still shows vise jaws: re-render planned). Lay it on its side: one rail face (x = ±29, a flat strip 5 mm high, z 0 … 5, from the base front y −24 to the rail end y 43.5) flat on the table, the table edge under the hinge (about y 0), so the arm, the load slot (r 40) and the scale reach out past the edge. The hinge axis and the arm are then horizontal, and the reference dowels (top face, z 20.8 … 24.8) point sideways, away from the clamp. Clamp pad on the upper rail face over the low base plate only: y −24 … −11 (13 × 5 mm, `flexhinge.BASE_Y0 / LOW_Y`), so the force goes straight through the plate into the table. **USER CHECK:** the pad area is small: a flat scrap under the pad, tighten gently, and check that the coupon does not tilt on its 5 mm strip when you push the arm.
1. Read the angle with no weight: θ0, the arm's own weight.
2. Hang weights from a thread in the load slot. The slot bottom is at the hinge's mid-height, and the thread passes beside the 5 mm-high low rail and down past the table edge.
3. Read θ 30 s after each weight, and add weight until Δθ = θ − θ0 reaches 10° and 20°. Write down the mass.
4. Torque = m × 9.81 × 40 × cos θ / 1000 N·mm.
5. Repeat with the coupon turned over (the other rail face down), for the other direction.

The predicted masses are in the table above.

![step 2](docs/step2_weights.png)

**Step 3: return to zero.** Hang the 20° weight for 60 s. Remove it, then read θ after 10 s and after 5 min. The offset from θ0 is the creep / set. Do the same at the stop (25°, push by hand and hold 60 s).

**Step 4: pivot shift.**
1. Measure one dowel diameter, and B1–B2 over the dowels once.
2. With calipers over the dowels, read A1–B1, A1–B2, A2–B1 and A2–B2 at rest.
3. Read the same four with the arm held at an angle. On the stop (±25°) the pad holds the angle; for 10° / 20° hang the weight from Step 2.
4. Put the numbers in a JSON file, `{"dowel": 3.00, "B": 19.00, "rest": [a1b1, a1b2, a2b1, a2b2], "angled": [ ... ]}`, and run `python3 fit_coupons/tools/flexhinge.py shift readings.json`. It prints the arm angle, the pivot shift (mm, in the B1→B2 frame) and a rigid-body check. If the distance A1–A2 changed by more than ~0.05, the readings are bad.

With ±0.02 caliper repeatability the worst error is 0.073 mm (synthetic test in the results JSON), so the predicted 0.06 / 0.23 / 0.36 mm (XSC at 10 / 20 / 25°) can be told apart. **NEEDS PRINT TEST** (dowel tightness, holding the angle while reading).

![step 4 (the picture's own title still says Step 3: re-render planned)](docs/step3_pivot.png)

**Step 5: side stiffness by hand.** With the coupon clamped on the table edge as in Step 2, push the arm at the load slot out of the plane (along the hinge axis), then twist the lever about its own axis. Compare with the table above: only LH should move noticeably. Optionally hang 1 N (102 g) out of plane from the slot and read the deflection with a dial gauge or calipers against the frame. Push gently along the hinge axis: that load tries to slide the layers (see print notes).

**Step 6: cycles to failure (optional, destructive, use the second XSC09).** Swing the arm stop to stop by hand and count the cycles until the first crack or until 5 % torque loss. Also push along the arm toward the base until the comb buckles (about 24 N predicted, arm free to swing).

## Results (fill in)

| Coupon | Material | t measured (mm) | θ0 (°) | m for 10° (g) | m for 20° (g) | Torque 10° / 20° (N·mm) | Set after 60 s at 20° (°) | Pivot shift at 20° / 25° (mm) | Side / twist feel | Cycles to failure | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|
| XSC09 | | | | | | | | | | | |
| XSC09 #2 | | | | | | | | | | | |
| XSC08 | | | | | | | | | | | |
| XSC10 | | | | | | | | | | | |
| XSC45 | | | | | | | | | | | |
| XS3 | | | | | | | | | | | |
| CW | | | | | | | | | | | |
| LH | | | | | | | | | | | |

## Print plates

- **PLA** (test bodies; my assumption from the user's habit of printing finger test bodies in PLA): `exports/plates/GRIP-9033_assy-flex-hinge-coupons_pla_plate1-pla_X1.3mf` (+ `.png`). 8 coupons, Bambu PLA Basic, Textured PEI, X2D. The slicer estimates **~140 g, ~287 min**, with no slicer warnings.
- **PETG** (the v5e full kit's material): `exports/plates/GRIP-9033_assy-flex-hinge-coupons_plate1-petg_X1.3mf` (+ `.png`). The same 8 coupons, Bambu PETG HF. **~138 g, ~291 min**, no slicer warnings.
- Both come from `tools/plates.py`. The PETG plate is the default (PARTS.md material "PLA/PETG"); the PLA plate uses `--tag pla --material PLA`.
- Each coupon lies on its bed face (`print_orient.json`: −Z down). The hinge axis is then build Z, as on GRIP-0280.

Print notes (**NEEDS PRINT TEST**):
- The separated strips that do not touch the bed start on a 17–22 mm bridge between the blocks, as on GRIP-0280. `tools/islands.py` finds no island. Bridge sag shows as a thicker or rough first strip layer: measure t on the strip edges.
- The bed-most strip gets elephant foot on its first layer, as GRIP-0280's does. A 0.9 leaf cannot take a chamfer.
- Leaves are drawn 0.9 = 2 × 0.45 perimeters. Check in the slicer preview that each leaf is exactly 2 walls with no gap fill. For 0.8 / 1.0 the slicer will vary the line width.
- The default plate infill (15 %) hollows the blocks. That does not matter for the hinge, but the dowel holes need solid walls: the slicer puts 2+ perimeters round every hole.
- A push along the hinge axis (Z) on the arm slides the layers of the leaves over each other. Test it gently.

## Print list

<!-- printlist:start -->
<!-- generated by tools/printlist.py; do not edit by hand -->
**8 prints from 7 STL files.** Quantities counted from the assembly `cad/GRIP-9033_assy-flex-hinge-coupons.json` (purchased parts left out). The `.3mf` and `.step` of each part are next to the STL.

| Qty | File (`exports/`) | Part | Material |
|---|---|---|---|
| 2 | `GRIP-0281_flex-coupon-xsc-t09_X1.stl` | COUPON, FLEXURE HINGE, XSC COMB CROSS-SPRING AS GRIP-0280 (5 STRIPS 1 2 1 2 1, +-30 DEG, L 20, T 0.9), ARM WITH LOAD SLOT R 40, POINTER + ANGLE SCALE, STOPS +-25, 4 D3 REFERENCE HOLES | PLA/PETG, FDM |
| 1 | `GRIP-0282_flex-coupon-xsc-t08_X1.stl` | COUPON, FLEXURE HINGE, AS GRIP-0281 WITH LEAF T 0.8 | PLA/PETG, FDM |
| 1 | `GRIP-0283_flex-coupon-xsc-t10_X1.stl` | COUPON, FLEXURE HINGE, AS GRIP-0281 WITH LEAF T 1.0 | PLA/PETG, FDM |
| 1 | `GRIP-0284_flex-coupon-xsc45_X1.stl` | COUPON, FLEXURE HINGE, COMB CROSS-SPRING 7 STRIPS +-45 DEG, L 20, T 0.9, BODY AS GRIP-0281 | PLA/PETG, FDM |
| 1 | `GRIP-0285_flex-coupon-xs3_X1.stl` | COUPON, FLEXURE HINGE, SEPARATED CROSS-SPRING 3 LEAVES 1 2 1 +-45 DEG, L 20, T 0.9, BODY AS GRIP-0281 | PLA/PETG, FDM |
| 1 | `GRIP-0286_flex-coupon-cw_X1.stl` | COUPON, FLEXURE HINGE, CARTWHEEL (2 LEAVES JOINED AT THE PIVOT), L 32, T 0.9, BODY AS GRIP-0281 | PLA/PETG, FDM |
| 1 | `GRIP-0287_flex-coupon-lh_X1.stl` | COUPON, FLEXURE HINGE, SINGLE LEAF (LIVING HINGE), L 20, T 0.9, BODY AS GRIP-0281 | PLA/PETG, FDM |
<!-- printlist:end -->

## Fastener BOM

<!-- fasteners:start -->
<!-- generated by tools/printlist.py from fasteners.json; edit that file -->
No fasteners: the coupons are one-piece test parts. The test hardware (4 D3 x 10 dowels for the pivot-shift readings, test weights, a G-clamp or quick clamp for the table edge) is listed in the README under Test hardware.

<!-- fasteners:end -->

## Sorting sheet

[docs/GRIP-9033_assy-flex-hinge-coupons_sort-sheet_A4.pdf](docs/GRIP-9033_assy-flex-hinge-coupons_sort-sheet_A4.pdf)

[![sort sheet p1](docs/GRIP-9033_assy-flex-hinge-coupons_sort-sheet_A4_p1.png)](docs/GRIP-9033_assy-flex-hinge-coupons_sort-sheet_A4.pdf)
[![sort sheet p2](docs/GRIP-9033_assy-flex-hinge-coupons_sort-sheet_A4_p2.png)](docs/GRIP-9033_assy-flex-hinge-coupons_sort-sheet_A4.pdf)

![assembly](docs/flex-hinges_iso.png)

## Checks

`python3 fit_coupons/tools/verify_flex_hinges.py` writes [cad/flex-hinge-coupons.verify.log](cad/flex-hinge-coupons.verify.log). It checks:
- the model: XSC09 = GRIP-0280; the pivot-shift solver; stops at ±25.00 for every coupon; ≥ 0.3 clearance to ±23°; FE-deformed leaves ≥ 0.2 from both blocks;
- the same body across coupons;
- the script is regenerated identically;
- the build: one closed body after every feature; every cut removes its analytic volume (reference hole 156.99, lead-in 0.467, slot 124.80, ticks); labels remove material; the volume before the cuts equals the rasterised outlines;
- the holes, from body topology;
- the STLs: bbox, leaf thickness and centre lines in every strip, the pivot position, the hole centres;
- islands, print_orient, fasteners and `printlist --check`.

## Assumptions (mine, not user decisions)

- Types and qty: the 7 coupons above, with XSC09 printed twice (one for measuring, one for destructive tests). TB and TPU are left out (reasons above).
- Hinge height 20.8 for all of them. This is GRIP-0280's leaf zone plus flange, so XSC09 is exact. CW and LH therefore have full-width leaves 20.8 wide instead of the concept's 19.3: their predictions use 20.8.
- Stops at ±25°, drawn with each hinge's own FE pivot shift, so every coupon stops at the same angle. A rigid arm without the shift would touch at 23.4–25.4°.
- Load radius 40. Leaves t 0.8 / 0.9 / 1.0. E and the 1 % PLA strain limit are flexsway.py's values.
- Measurement method: dowels + calipers + `flexhinge.py shift`. Torque by hanging weights with the arm horizontal.
- PLA plate and PETG plate of the same 8 coupons.
- Reference holes Ø3.1 press for D3 dowels, taken from v5 / fit coupon C1. **NEEDS PRINT TEST**: if C1 showed a different press size, change `REF_D`.

## Not checked

- Nothing has been printed. Leaf thickness as printed, bridge sag of the separated strips, the dowel press fit, elephant foot on the bed-most strip, and the stop contact as printed are all **NEEDS PRINT TEST**.
- E for PLA / PETG and the strain limits are assumed, so all torque predictions carry that uncertainty. That uncertainty is what the test measures.
- The 3D off-axis numbers come from a linear model at 0° only. Buckling is a linear eigenvalue estimate.
- Creep and fatigue are not modelled.
- The pivot-shift method was tested only on synthetic data (±0.02 caliper noise). Holding the angle by hand while reading calipers adds error that was not estimated.
- The weight test assumes the thread stays at r 40 ± 1 in the 2.0 slot.
