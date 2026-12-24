# v3c rigid-pivot flexures: test coupons that allow only rotation (GRIP-9035)

After the drum coupons ([v3b_drum-flex](../v3b_drum-flex/README.md), GRIP-9034) the user said on 2026-12-18: "these can also move in x and y those need to be constrained, only rotation should be possible". The v3b drums move ~3 mm sideways under the finger's 14 N hold load (the cross-spring XSC09: 0.22 mm).

The user picked all four of these layouts ("Butterfly pivot (Rec.)", "Cartwheel, long leaves", "Drum + steel centre pin", "Trapezoid four-bar"):
- **R1 butterfly pivot** (after Henein et al. 2003, see Sources): four leaf-pair pivots in series in one plane, every leaf on a line through the axis. Two coupons, **R1a** and **R1b**, which differ only in leaf thickness (the main print uncertainty).
- **R2 cartwheel with long leaves**: two straight leaves crossing at the axis, joined there, their roots deep in slots in the base and arm.
- **R3 drum + steel centre pin**: the v3b D1 drum as the return spring, with a D3 steel pin on the axis that locates it radially.
- **R4 trapezoid four-bar**: two leaves from a tongue of the arm into the base. Their lines meet at the axis (virtual pivot).

Every coupon prints with the rotation axis as build Z. R1, R2 and R4 are **planar**: all leaves and bodies are prisms 0 … 20.8 standing on the bed. Every leaf is an upright wall, bending within its layers: no bridge, no crossing at different heights, nothing bent across layers. The base, arm, lever, pointer, angle scale, ±25° stops, load slot (r 40), label place and the B reference holes are v3's (`flexhinge.py`), so the readings compare with v3 and v3b. Differences: see "Same body" under Checks.

Build (from the repo root): `python3 fit_coupons/tools/pivotflex.py && python3 fit_coupons/tools/gen_pivot_flex.py && tools/build.sh fit_coupons/v3c_rigid-pivot-flex && python3 tools/plates.py fit_coupons/v3c_rigid-pivot-flex --only GRIP-0298,GRIP-0299,GRIP-0300,GRIP-0301,GRIP-0302,GRIP-0303 --tag pla --material PLA && python3 tools/sortsheet.py fit_coupons/v3c_rigid-pivot-flex && python3 fit_coupons/tools/verify_pivot_flex.py && python3 fit_coupons/tools/docs_pivot_flex.py`.

Tools: [`../tools/pivotflex.py`](../tools/pivotflex.py) (layouts, generalised FE, predictions), [`../tools/gen_pivot_flex.py`](../tools/gen_pivot_flex.py), [`../tools/verify_pivot_flex.py`](../tools/verify_pivot_flex.py), [`../tools/docs_pivot_flex.py`](../tools/docs_pivot_flex.py). The v3 / v3b tools are imported, not changed.

## Summary of the outcome (read this first)

- **The main score, pivot shift under the 14 N hold load: R1 butterfly 0.050 / 0.043 mm (R1a / R1b), R3 pin 0.008 mm (+ fit play), R2 0.14 mm.** Against XSC09 0.22 mm and the v3b drums ~3 mm. R4 0.59 mm is worse than XSC09.
- **R1a is the one I expect to win:** 67 N·mm at 20° (below the 121 N·mm brake hold), strain 0.96 % at 20°, unloaded shift 0.006 mm, shift under 14 / 60 / 5 N of 0.05 / 0.23 / 0.04 mm. It is the only one-piece layout that meets the coupon targets at the unloaded 20° swing. Under load its leaves strain past 1 %: 1.03 % under Fy5 and 1.22 % under Fz60 (0.97 % under Fz14). Its weak spot is buckling under a push along the arm while its rotation is free (14.1 N, just above the 14 N hold; XSC09 24 N). With the angle held it buckles at 207 N.
- **R3** is the stiffest radially, but it is not a pure flexure: the pin turns in a reamed bore, so it has friction (~6 N·mm at 14 N, 27 N·mm at 60 N) and a fit play of 0 … 0.004 mm (H7 / m6, if the reamed PLA bore holds that size).
- **R2** meets the strain and torque targets and shifts 0.14 mm under 14 N (better than XSC09). With its rotation free it buckles under a push along the arm at only 7.7 N, half the 14 N hold (82 N with the angle held). In the finger only the flexure itself holds that rotation.
- **R4** cannot meet the strain target at this size (1.34 % at 20°). It finds no equilibrium under 60 N. Its pivot drifts 0.44 mm over ±20° unloaded. It is the reference for "one elementary pivot".
- **Finger size (v5e envelope R 12 × 20.8):** the planar coupons reach R 18.1 (R1), 23.1 (R2) and 28.6 (R4), so none fits as drawn. Shrunk to R 12 (same leaf thickness), R1a reaches 1.78 % strain at 20° and R2 1.90 %: above the PLA 1 % target, under the PETG 2 % limit. A finger version would need PETG. R4 at R 12 strains 4 %: no. R3's drum fits R 12 (as v3b D1, zero margin), but the pin needs a seat on the axis outside the drum (a frame change). Table under Envelope.

## The coupons

| ID | PN(s) | What it is | Leaves |
|---|---|---|---|
| R1a | GRIP-0298 | One piece. Butterfly: base (F) → band I1 → bow-tie body B2 → band I3 → arm (M). Each stage is a pair of leaves whose lines meet at the axis. Stages 1 / 4 (P1, P4) run from the small bands out into slots in the base / arm. Stages 2 / 3 (P2, P3) run from the bands out to the wings of the bow-tie. The bow-tie turns half the arm angle, each band a quarter (FE at 20°: I1 5.5°, B2 10.0°, I3 14.5°). | P1 / P4 t 0.5, 15° off the arm axis, 14.6 long; P2 / P3 t 0.45, 35° off, 10.5 long |
| R1b | GRIP-0299 | As R1a, thicker leaves: the bracket in case the slicer prints 0.45 walls thicker or thinner than drawn | t 0.55 / 0.5 |
| R2 | GRIP-0300 | One piece. Cartwheel: two straight leaves at ±40° from the arm axis cross at the axis and are joined there. Their roots sit at the bottom of slots in the base (r 22.5) and the arm (r 22.0). | t 0.6, 44.5 long |
| R3 | GRIP-0301 + GRIP-0302 | v3b D1 drum (2 S-spiral leaves, ring R 12), with a Ø3.02 bore through the hub on the axis and a 0.5 relief on top. A yoke (GRIP-0302), a 9 wide bar on the arm axis, sits on the base block on 2 D3 × 10 dowels and holds a D3 × 16 pin on the axis (in stock; was × 18 until 2026-12-19). The pin turns in the hub bore (reamed 3.0 H7). | as v3b D1: t 0.9 |
| R4 | GRIP-0303 | One piece. Trapezoid four-bar reduced to its V: a tongue of the arm reaches the axis; two leaves run from its tip into slots in the base at ±40° from −Y, so their lines meet at the axis. | t 0.45, 26.4 long |

![layouts](docs/pivot-flex_layouts.png)

R3 cut through the axis:

![R3 side](docs/pivot-flex_r3_side.png)

## Spec (written before the build) and measured

| Item | Spec | Measured / checked (verify log) |
|---|---|---|
| Rotation axis | Build Z, pivot at (0, 0) relative to the B holes, as v3 | B holes on v3's centres within 0.02 (STL sections); R3 bore centre within 0.02 of (0, 0) |
| Only rotation | Pivot shift under Fz14 well below XSC09's 0.22 mm | R1a 0.050, R1b 0.043, R2 0.137, R3 0.008 (+ play), R4 0.590 (FE / analytic) |
| Torque at 20° | < 121 N·mm (brake hold) | 66.7 / 89.8 / 81.9 / 69.4 (+ friction) / 68.1 |
| Strain at 20° | ≤ 1 % PLA (report 25°) | R1a 0.96, R1b 1.05 (the thick bracket), R2 0.97, R3 0.91, R4 **1.34 (miss)** |
| Leaf thickness | as drawn (table above) | STL sections at 3 heights × 3 points per leaf: R1a 0.450 / 0.500, R1b 0.500 / 0.550, R2 0.600, R4 0.450 (within 0.001); centre lines on the drawn lines within 0.01 |
| Gaps at rest | leaf-leaf ≥ 0.3, leaf-body ≥ 0.2, body-body ≥ 0.3 | R1a 0.96 / 0.60 / 0.59, R1b 0.91 / 0.60 / 0.59, R2 3.94 / 0.82 / –, R4 2.91 / 0.43 / – |
| Gaps while bending | FE every 5° to ±25: leaves ≥ 0.2 from every body and slot, ≥ 0.3 from each other; bodies ≥ 0.2 apart | R1a 0.24 / 0.89 / 0.49, R1b 0.25 / 0.85 / 0.49, R2 0.75 / 3.9 / –, R4 0.22 / 2.9 / – |
| Stops | ±25°, legs land on the pads (pads moved by the FE pivot shift there) | first contact of the FE-moved arm at +24.99 / −25.00 (R1), +24.89 / −25.00 (R2), ±25.00 (R4); ≥ 1.0 clear up to ±20 |
| Reference-hole walls | ≥ 0.5 at the lead-in radius | R1 0.78–1.40, R2 1.15–1.34, R4 0.58–1.35 |
| R3 parts | No interference; pin ≥ 2 d in hub and yoke | `inspect.interference` 0; pin 8.0 in the hub, 7.5 in the yoke |
| Labels | Remove material | 8.7–13.7 mm³ each |
| Print | No island, no slicer warning | `islands.py` none on all 6; slicer 0 warnings on both plates |

## Envelope in the finger (v5e)

From the v3b work (`drumflex.py envelope`): the v5e flexure part GRIP-0280 fills R 12.0 round the sway axis over 20.8 of its length. Everything a flexure needs must fit there, or the frame changes.

| Variant | Flexure reach in the coupon (R) | Fits R 12? | Shrunk to R 12 (same t, PLA): torque 20° / strain 20° / 25° | Shift Fz14 / Fz60 / Fy5 at R 12 | Buckling push (rotation free / held) at R 12 | What a finger version needs |
|---|---|---|---|---|---|---|
| R1a | 18.1 (P1 / P4 slot roots) | no | 136 N·mm / 1.78 % / 2.23 % | 0.029 / 0.058 / 0.053 | 53 / 665 N | PETG (≤ 2 %), torque 78 N·mm in PETG (< 121); bands and bow-tie in a new fork / frame pair |
| R1b | 18.1 | no | 183 / 1.95 % / 2.44 % | 0.031 / 0.046 / 0.050 | 71 / 886 N | PETG, at the 2 % limit |
| R2 | 23.1 (slot roots) | no | 159 / 1.90 % / 2.38 % | 0.064 / 0.090 / 0.057 | 29 / 312 N | PETG; the crossing needs the full 20.8 height free on both sides |
| R3 | 12.0 (drum ring) | yes, zero margin | as v3b D1 | pin-limited (analytic) | – | a seat for the pin on the axis outside the drum (frame boss or bearing, as v5d's journal) and a new frame under the ring (v3b) |
| R4 | 28.6 | no | 237 / 4.04 % / 4.99 % | 0.287 / 0.321 / 0.280 | 195 / 349 N | does not work at R 12 |

"Shrunk to R 12": `pivotflex.scale_to` moves every radius in, keeps t (thinner than 0.45 is under one perimeter). The PETG limit is `flexsway.EPS_ALLOW` (2 %).

## Predicted values (compare your measurements with these)

FE: 2D co-rotational beams (the `flexsway.Plane` element, as `drumflex.FE`), generalised in `pivotflex.GFE` to free intermediate rigid bodies (R1's bands and bow-tie) and shared free nodes (R2's centre). It reproduces flexhinge's FE on v3's CW exactly (383.88 / 383.92 N·mm, 2.009 / 2.010 %). The off-axis numbers come from a linear 3D frame (`flexsway.beam12`, rigid links), buckling from `flexsway_v5e.buckle`. E PLA 3500 MPa, PETG 2000 MPa (assumed, as in v3). Loads are the v5e cases at the pivot while swinging ±20°: Fz14 = 14 N hold, Fz60 = 60 N peak (along the arm toward the base), Fy5 = 5 N sideways. **The shift numbers under load are with the arm angle held:** the FE sets the arm angle (0, ±2, … ±20°) and finds the pivot shift under the load at that angle. That is what test step 4b reproduces with the pointer clipped. With the angle free, a push along the arm can buckle the flexure first (see Buckling below). R3's pin and yoke are an analytic beam estimate (`pivotflex.pin_model`): yoke cantilever from the base edge, steel pin clamped in the yoke, the yoke-base joint taken as rigid.

**XSC09 and v3b D1 against the v3c coupons (PLA):**

| Coupon | Torque 10 / 20 / 25° (N·mm) | Mass at r 40 for 10 / 20° (g) | Torque 20° PETG | Strain 20 / 25° | Pivot shift unloaded ±20° (mm) | **Shift under Fz14** / Fz60 / Fy5 (mm) | Strain under Fz14 | Push 1 N at slot (mm) | Twist 10 N·mm (°) | Pull 10 N along arm (mm) | Buckling push (N), rotation free / held (= clipped, step 4b) | Fits R 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **XSC09** (v3, GRIP-0281) | 32.7 / 65.8 / 82.5 | 85 / 178 | 37.6 | 0.86 / 1.10 % | 0.233 | **0.22** / 0.17 / 0.24 | – | 0.039 | 0.031 | 0.005 | 24.0 / – | is the v5e flexure |
| **v3b D1** (GRIP-0288) | 32.7 / 69.4 / 89.6 | 85 / 188 | 39.6 | 0.91 / 1.18 % | 0 | **3.08** / 10.5 / 0.56 | 1.46 % | 2.97 | 1.42 | 2.19 | 74.5 / 244 | yes, zero margin |
| R1a butterfly t 0.5 / 0.45 | 33.5 / 66.7 / 83.1 | 87 / 181 | 38.1 | 0.96 / 1.21 % | 0.006 | **0.050** / 0.225 / 0.042 | 0.97 % | 0.042 | 0.016 | 0.009 | 14.1 / 207 | no (R 18.1) |
| R1b butterfly t 0.55 / 0.5 | 45.2 / 89.8 / 111.8 | 117 / 244 | 51.3 | 1.05 / 1.32 % | 0.008 | **0.043** / 0.175 / 0.038 | 1.07 % | 0.038 | 0.014 | 0.008 | 19.0 / 277 | no (R 18.1) |
| R2 cartwheel t 0.6 | 41.0 / 81.9 / 102.1 | 106 / 222 | 46.8 | 0.97 / 1.22 % | 0.113 | **0.137** / 0.262 / 0.115 | 0.87 % | 0.041 | 0.005 | 0.009 | 7.7 / 82 | no (R 23.1) |
| R3 drum + pin | 32.7 / 69.4 / 89.6 (+ friction) | 85 / 188 | 39.6 | 0.91 / 1.18 % | 0 (+ play) | **0.008** / 0.033 / 0.007 (+ play 0 … 0.004) | 0.91 % | 0.017 | 0.006 | 0.006 | pin carries it | drum yes; pin seat outside |
| R4 four-bar t 0.45 | 34.7 / 68.1 / 84.0 | 90 / 185 | 38.9 | **1.34 / 1.67 %** | **0.440** | **0.590** / no conv. / 0.461 | 1.03 % | 0.051 | 0.003 | 0.007 | 25.9 / 48 | no (R 28.6) |

Notes:
- **R3 friction** (µ 0.3 steel on PLA, assumed): 6.3 N·mm at 14 N, 27 N·mm at 60 N, 2.3 N·mm at 5 N side load. It adds to the spring torque while the pin is loaded and shows as hysteresis (the arm will not return exactly to 0 under load). The trade: R3 gets the best location for the price of friction and a reamed fit. If the bore is not reamed, it prints ~0.1 small and the pin will not turn.
- **R3 alignment:** the pin's axis is set by the yoke dowels, the hub bore by the drum. A misalignment of 0.1 preloads the drum radially by ~0.5 N (the drum's radial stiffness is ~4.6 N/mm), which only adds ~0.2 N·mm friction.
- **R4 pivot drift over ±25° (unloaded, FE):** 0.11 mm at ±10°, 0.44 at ±20°, 0.69 mm at ±25° (almost all −Y, toward the base); the base pads are moved by that shift so the legs still land at ±25°.
- **R1:** the four stages turn 5.5 / 4.5 / 4.5 / 5.5° at 20° (not exactly a quarter each: the outer leaves are longer). The shifts of stage pairs cancel, so the unloaded shift is 6 µm. The leaves in stages 1 and 4 run out through slots in the base and arm; at ±25° they deflect ≤ 0.07 sideways in those slots (drawn gap 0.3).
- "no conv." means the 2D model found no equilibrium: the R4 leaves give way under 60 N (in compression).
- **Buckling** under a push along the arm toward the pivot, from the linear 3D frame at 0°. In that frame the X axis is the hinge axis (coupon Z), so the master dof `rx` is the working rotation of the hinge. **"Free"**: the arm may turn about the hinge axis and only the flexure holds the angle, as in the finger (the sway is free there) and as in a test where the arm is only steadied by hand. **"Held"**: that rotation is locked (`held=(3,)`). **"Clipped"** (`pivotflex.buckle_clip`): the pointer tip at r 47 cannot move sideways, which is how test step 4b holds the arm; it equals "held" within 0.1 N for every coupon (R1a 207.4, R1b 276.8, R2 81.9, R4 48.0 N). **Step 4b therefore uses the held / clipped value.** Without the clip, step 4b's 14 N would buckle R2 (free 7.7 N) and sits at R1a's limit (14.1 N). The verifier checks that the 14 N test load stays under half the clipped buckling load for every planar coupon.

## Build plan (R3 only) (all NEEDS PRINT TEST)

R1a, R1b, R2 and R4 are single parts: print, do their step 0 items (clean-up, first layer free at the leaf roots, reference dowels), done. R3 is the drum coupon + yoke + 3 steel dowels.

**Directions:** ±X / ±Y / ±Z are coupon axes. +Z is the rotation axis, up from the bed face to the top face. +Y runs from the pivot along the arm to the load slot and scale. −Y is the base block (the part held by the clamp on the table edge in the tests). Each picture has an axis inset seen from its own camera.

**Parts (to tell them apart; sizes measured on the STLs by `docs_pivot_flex.py`):**

<!-- dims:start -->
<!-- generated by fit_coupons/tools/docs_pivot_flex.py -->
| PN | Name | Size x × y × z (mm, as printed) | How to tell it |
|---|---|---|---|
| GRIP-0298 | flex-coupon-butterfly-a | 58.0 × 77.0 × 20.8 | label R1A; 8 leaves, butterfly body (bow tie) inside R 14.6 |
| GRIP-0299 | flex-coupon-butterfly-b | 58.0 × 77.0 × 20.8 | label R1B; as R1A, leaves thicker (0.55 / 0.5) |
| GRIP-0300 | flex-coupon-cartwheel-long | 58.0 × 77.0 × 20.8 | label R2; 2 long leaves crossing at the axis |
| GRIP-0301 | flex-coupon-drum-pin | 58.0 × 77.0 × 20.8 | label R3 on the arm; v3b D1 drum, 3 mm bore on the axis, 2 extra holes on the arm axis in the base (y -16.8 / -21.3) |
| GRIP-0302 | flex-yoke-drum-pin | 9.0 × 28.5 × 10.0 | bar 9 wide, 10 thick, round end; pin hole + 2 blind dowel holes, label R3 |
| GRIP-0303 | flex-coupon-fourbar-v | 58.0 × 77.0 × 20.8 | label R4; arm tongue to the axis + 2 leaves into the base |
<!-- dims:end -->

**Test hardware** (not in the fastener BOM):
- 4 × D3 × 10 dowel pins (LIB-0014) for the reference holes, moved from coupon to coupon, as in v3.
- Digital calipers, test weights ~20 … 250 g with thread, a 1.4 kg weight for Test 4b, a weighed 0.9–1.1 kg bag or bottle for Test 4c, a 19 mm binder clip, a G-clamp or quick clamp used on a table edge (user decision 2026-12-24) with a small flat scrap for its pad.
- R3: a 3.0 mm H7 hand reamer, a small hammer or a vise to press the pins (pressing only: no test holds the coupon in a vise), a punch / spare D3 pin to drive the pin flush.

<!-- prep:start -->
<!-- generated by tools/prep.py from prep.json; edit that file -->
### Step 0: Preparation (mise en place)
Do this before the R3 steps and before any test, so testing never stops for a reamer or a press. The earlier plan's R3 step 0 (ream the hub bore, [picture](docs/r3_step0_ream.png)) and R3 step 1a (dowels into the yoke, [picture](docs/r3_step1a_dowels.png)) are now items of this list. Every fit here is drawn, not printed: **NEEDS PRINT TEST**.
**NEEDS PRINT TEST:** this step-0 procedure (tools, checks, times) is new and has not been tried on a real build of this kit yet; note what fails or is missing and fix prep.json.
**Tools:** Flush cutter and a sharp deburring knife: brims, first-layer bridges at leaf roots, block edges; Hand reamer Ø3.0 H7 + tap wrench (NOT confirmed in stock: base/README.md says not stated; without it the R3 hub bore (drawn 3.02, prints ~2.9) binds the pin): the R3 hub bore; 6 × dowel Ø3 × 10 (LIB-0014) and 1 × Ø3 × 16 (LIB-0033) (base/README.md In stock: yes): 4 reference dowels + 2 yoke dowels; the R3 axis pin; Small vice or a flat tool, a 2.5 pin punch or a spare dowel: press fits (push straight), pushing reference dowels out; Digital calipers with a depth rod: checks (dowel 4 / 5 proud, pin 2.5 below the yoke top); 19 mm binder clip, test weights ~20 … 250 g with thread, a 1.4 kg weight, a weighed 0.9–1.1 kg bag or bottle, a G-clamp or quick clamp for the table edge with a small flat scrap for its pad (not in the base/README.md stock list): the test procedure (Test 1 clamp, Test 4b / 4c clip and weights); The sorting sheet printed at 100 %: laying the parts out.
#### GRIP-0298 flex-coupon-butterfly-a ×1
- [ ] **Clean up:** brim off with a knife only near the leaves; deburr only the block edges. Never file, bend or scrape a leaf (a nick changes the spring). Tool: flush cutter, deburring knife. Check: every leaf is one continuous wall over its full length and height (no gaps, no zig-zag gap fill).
- [ ] **Cut:** the first layer free with a knife wherever elephant foot (~0.2) joined a leaf root or a band to its neighbour at the bed face (drawn gaps 0.3 per side in the slots, 0.6 between the R1 bodies). Tool: sharp knife (from the bed face). Check: the arm swings by hand to both ±25° stops and springs back to the 0° tick.
- [ ] **Pre-press:** the 4 reference dowels Ø3 × 10 (LIB-0014) into the reference holes from the top (label side, +Z), as v3's test step 1: about 6 mm deep, 4 mm proud. R1a is the first coupon tested; the dowels move to each next coupon (push them out from the bed face with the punch). Tool: small vice or flat tool, calipers. Check: 4.0 proud (calipers); no dowel wobbles (a loose one spoils the pivot-shift readings: thin CA only on a dowel that stays).
#### GRIP-0299 flex-coupon-butterfly-b ×1
- [ ] **Clean up:** brim off with a knife only near the leaves; deburr only the block edges. Never file, bend or scrape a leaf (a nick changes the spring). Tool: flush cutter, deburring knife. Check: every leaf is one continuous wall over its full length and height (no gaps, no zig-zag gap fill).
- [ ] **Cut:** the first layer free with a knife wherever elephant foot (~0.2) joined a leaf root or a band to its neighbour at the bed face (drawn gaps 0.3 per side in the slots, 0.6 between the R1 bodies). Tool: sharp knife (from the bed face). Check: the arm swings by hand to both ±25° stops and springs back to the 0° tick.
#### GRIP-0300 flex-coupon-cartwheel-long ×1
- [ ] **Clean up:** brim off with a knife only near the leaves; deburr only the block edges. Never file, bend or scrape a leaf (a nick changes the spring). Tool: flush cutter, deburring knife. Check: every leaf is one continuous wall over its full length and height (no gaps, no zig-zag gap fill).
- [ ] **Cut:** the first layer free with a knife wherever elephant foot (~0.2) joined a leaf root or a band to its neighbour at the bed face (drawn gaps 0.3 per side in the slots, 0.6 between the R1 bodies). Tool: sharp knife (from the bed face). Check: the arm swings by hand to both ±25° stops and springs back to the 0° tick.
#### GRIP-0303 flex-coupon-fourbar-v ×1
- [ ] **Clean up:** brim off with a knife only near the leaves; deburr only the block edges. Never file, bend or scrape a leaf (a nick changes the spring). Tool: flush cutter, deburring knife. Check: every leaf is one continuous wall over its full length and height (no gaps, no zig-zag gap fill).
- [ ] **Cut:** the first layer free with a knife wherever elephant foot (~0.2) joined a leaf root or a band to its neighbour at the bed face (drawn gaps 0.3 per side in the slots, 0.6 between the R1 bodies). Tool: sharp knife (from the bed face). Check: the arm swings by hand to both ±25° stops and springs back to the 0° tick.
#### GRIP-0301 flex-coupon-drum-pin ×1
- [ ] **Clean up:** brim off with a knife only near the two spiral leaves; deburr the block edges and the bed-side ends of the hub bore and the two yoke dowel holes. Tool: flush cutter, deburring knife. Check: both leaves whole; no first-layer lip inside the holes; the arm swings to both stops and springs back.
- [ ] **Ream:** the hub bore (drawn Ø3.02, prints ~0.1 small) by hand, straight, from the top (−Z through the 0.5 relief) while the arm sits at 0°. Hold the hub, not the arm, so no leaf is twisted. Tool: hand reamer Ø3.0 H7 in a tap wrench (NOT confirmed in stock). Check: the Ø3 × 16 pin (LIB-0033) turns freely in the bore by hand and drops through.
- [ ] **Test-fit:** a Ø3 × 10 dowel about 1 mm into each of the 2 yoke dowel holes in the base (Ø3.1, through, on the arm axis at y −16.8 / −21.3), then out. Tool: spare dowel, fingers. Check: it starts with firm thumb pressure and does not wobble.
#### GRIP-0302 flex-yoke-drum-pin ×1
- [ ] **Clean up:** brim off; deburr the bed face (underside) edges and the hole ends. Tool: flush cutter, deburring knife. Check: the yoke lies flat on its outline; no lip in the 3 holes.
- [ ] **Pre-press:** the 2 dowels Ø3 × 10 (LIB-0014) into the 2 blind holes from below (+Z), label side up, until they bottom out at 5.3 (5 mm stand out). Tool: small vice or flat tool, calipers. Check: 5.0 proud, square to the underside, no wobble.
- [ ] **Test-fit:** the Ø3 × 16 pin about 1 mm into the yoke's top pin hole (Ø3.1 press, lead-in), then out. Tool: fingers. Check: it starts with firm thumb pressure; it is pressed home in R3 step 2.
#### Lay out
- [ ] **Lay out:** Lay every part on its outline on the sorting sheet ([PDF](docs/GRIP-9035_assy-rigid-pivot-flex-coupons_sort-sheet_A4.pdf), print at 100 %), the prepared ones with their checks done. Check: no outline is left empty.
![Step 0: the parts laid out, the ones with preparation work coloured and named](docs/build/step0_prep.png)
<!-- prep:end -->

**R3 step 1: yoke on.** The yoke's two dowels were pressed in step 0 (prepared in step 0: dowels in the yoke, hub bore reamed, holes test-fitted). Lower the yoke with its dowels onto the base block (−Z): the dowels go into the two Ø3.1 holes on the arm axis at y −16.8 and −21.3. Press it down until it sits flat on the base top, its end flush with the base front. Its round end then lies over the axis, 0.5 above the relief. It stays 2 mm clear of the B reference dowels, so the calipers still reach them.

![R3 step 1](docs/r3_step1b_yoke.png)

**R3 step 2: pin in** (prepared in step 0: the hub bore reamed, the pin test-fitted in it and in the yoke). Turn the arm to 0°. Push the D3 × 16 pin (LIB-0033) into the yoke's top hole (lead-in), then press it down through the yoke (press fit) and into the hub bore until its top is 2.5 below the yoke top (use a spare pin as the punch; measure the 2.5 with the caliper depth rod). It now reaches 8 mm into the hub. Check that the arm swings to both stops and returns. If it sticks, the pin is not square: press it out from below (the bore is through) and start again.

![R3 step 2](docs/r3_step2_pin.png)

## Test procedure (all NEEDS PRINT TEST)

As [v3's test procedure](../v3_flex-hinges/README.md#build-plan-and-test-procedure-all-needs-print-test) (same body:
load slot r 40, pointer tip r 47, lever end r 44, `flexhinge.py`): reference dowels, weights at r 40 for 10° / 20°
(torque = m × 9.81 × 40 × cos θ / 1000 N·mm), return to zero, pivot shift with calipers
(`python3 fit_coupons/tools/flexhinge.py shift readings.json`; the B holes are in v3's places; the A holes of R1 are at
x ±10, y 15.5 and of R2 at x ±6.5, y 16.0, which the readout does not need), side stiffness by hand, optional cycles.
Each **Test N** paragraph below is also a step of the 3D manual and the print page.

**Test 1. Clamp on the table edge.** The coupon is held by one G-clamp or quick clamp on a table edge (user decision
2026-12-24; no vise). Lay it on its side: one rail face (x = ±29, a flat strip 5 mm high, z 0 … 5, from the base front
y −24 to the rail end y 43.5) flat on the table, the table edge under the flexure (about y 0), so the arm, the load
slot (r 40) and the scale arc reach out past the edge; the hinge axis and the arm are then horizontal and the
reference dowels (top face, z 20.8 … 24.8) point sideways, away from the pad. Clamp pad on the upper rail face over
the low base plate only: y −24 … −11 (13 × 5 mm, `flexhinge.BASE_Y0 / LOW_Y`), so the force goes straight through the
plate into the table. **USER CHECK:** the pad area is small: a flat scrap under the pad, tighten gently, and check that
the coupon does not tilt on its 5 mm strip when you push the arm. Turned over (the other rail face down) for the
other direction.

**Test 4b. Pivot shift under load (the main score), arm angle held.** **Warning:** never put the 14 N on an arm whose
angle is free. With only the flexure holding the angle, R2 buckles at 7.7 N and R1a at 14.1 N (R1b 19, R4 26 N): the
arm snaps sideways and the leaves can break. So clip the angle first. Stand the coupon on its base front face (y −24:
58 × 20.8 mm outline; the full-height flat part is 44 mm wide, the rest are the 5 mm side pieces) on the table, arm pointing straight up; no clamp is needed (the weight presses it down inside its
footprint), steady it by hand. Set the pointer on the 0° tick and pinch a 19 mm binder clip (a 15 mm clip opens only
~5 mm, the part height) over the pointer tip and the scale arc together (both z 0 … 5, 1 mm apart). The clip holds
the angle; it is the "held" case of the model (R1a buckles at 207 N, R2 82, R4 48, all ≥ 3 × 14 N). Stand 1.4 kg on
the lever end (14 N along the arm), steadied against tipping by hand without pushing sideways, and read the 4 caliper
distances. Repeat with the pointer clipped at the 20° tick (no hanging weight needed: the clip sets the angle), then
at −20°. At 20° the weight on the lever end (r 44) tips the arm with 14 × 44 × sin 20° = 211 N·mm; the flexure
returns only 36–89 N·mm, so the clip pushes back with 2.6–3.7 N at the pointer tip (r 47). That force reaches the
pivot as an extra side load. The predictions include it (`pivotflex.step4b`: FE with the angle set, the clip force
found by iteration; R3 from the pin compliance). Predicted pivot shift at 0° / ±20° (mm, as tested): R1a 0.01 / 0.04,
R1b 0.01 / 0.04, R2 0.01 / 0.14, R3 0.01 / 0.01 (+ play), R4 0.01 / 0.56. The table's Fz14 column (max over the swing
with the pure 14 N along −Y, no clip force) is the number to compare with XSC09 0.22 and v3b D1 3.1. With ±0.02
caliper repeatability the readout's worst error is 0.073 mm (`flexhinge_results.json` shift_selftest): shifts below
that read as "below 0.07". **NEEDS PRINT TEST** (the clip's own slip is not modelled).

**Test 4c. Side push, 5 N at the pivot (Fy5), angle held.** Clamp as Test 1 and clip the pointer at 0° as Test 4b.
Tie a thread loop round the arm just past where the leaves end, at mid-height, and measure its distance r_w from the
pivot (the pivot lies 16.5 mm in front of the B-dowel line, toward the arm). Hang a weight from the loop: its pull
tips the arm and the clip at r 47 takes F_w × r_w / 47 back, so the flexure sees F_w × (1 − r_w / 47) at the pivot
with no torque. For 5 N hang F_w = 5 / (1 − r_w / 47): r_w 20 → 8.7 N (887 g), r_w 25 → 10.7 N (1089 g; a bag of coins
or a water bottle weighed on the kitchen scale). Read the 4 caliper distances with and without the weight.
Predicted: R1 0.04, R2 0.12, R3 0.01, R4 0.46 mm. **USER CHECK:** the clip then holds 3.7–5.7 N at the pointer tip;
if the pointer slips under it, record "clip slipped".

**Test 5b. R3 friction.** Load to 20° with weights, then take them off one at a time: the angle on the way back is
higher than on the way out by the friction (6 N·mm ≈ 15 g at r 40 under 14 N).

**Test 5c. R1a against R1b.** The torque ratio tells how the 0.45 / 0.5 walls really printed: drawn 66.7 : 89.8.
Measure leaf thickness with calipers on the P1 leaves (reachable from the side, at the base slot).

## Results (fill in)

| Coupon | Material | t measured (mm) | θ0 (°) | m for 10° (g) | m for 20° (g) | Torque 10° / 20° (N·mm) | Set after 60 s at 20° (°) | Shift unloaded 20° (mm) | Shift under 14 N (mm) | Shift under 5 N side (mm) | Side / twist feel | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R1a | | | | | | | | | | | | |
| R1b | | | | | | | | | | | | |
| R2 | | | | | | | | | | | | |
| R3 | | | | | | | | | | | | |
| R4 | | | | | | | | | | | | |
| XSC09 (v3, for reference) | | | | | | | | | | | | |

## Print plates

- **PLA** (the coupon bodies; the user prints test bodies in PLA): `exports/plates/GRIP-9035_assy-rigid-pivot-flex-coupons_pla_plate1-pla_X1.3mf` (+ `.png`). 6 parts (R1a, R1b, R2, R3 coupon, R3 yoke, R4), Bambu PLA Basic, Textured PEI, X2D. The slicer estimates **~109 g, ~250 min**, **0 slicer warnings**.
- **PETG**: `exports/plates/GRIP-9035_assy-rigid-pivot-flex-coupons_plate1-petg_X1.3mf` (+ `.png`). The same 6 parts, Bambu PETG HF, **~107 g, ~256 min**, **0 slicer warnings**. For comparison with v3's PETG coupons, and because a finger-size butterfly or cartwheel would need PETG (Envelope).
- Made by `tools/plates.py` (PETG default from the PARTS.md material "PLA/PETG"; PLA with `--only … --tag pla --material PLA`). Bambu Studio's CLI slices both as the check; `plates.py` prints `BAMBU WARNING …` for any slicer warning and printed none. Output (grams, minutes, return codes): [docs/plates_slice.log](docs/plates_slice.log).
- Every part lies as built (`print_orient.json`: −Z down): the rotation axis is build Z. The yoke lies on its underside (its holes vertical, the pin's side load in its layers).
- No brim script here: the thin leaves are not free-standing; each is joined to blocks 20.8 tall at both ends.

![PLA plate](exports/plates/GRIP-9035_assy-rigid-pivot-flex-coupons_pla_plate1-pla_X1.png)

Print notes (**NEEDS PRINT TEST**):
- Leaves are 0.45–0.6 thick: one extrusion line (0.45) up to 1.3 lines. Check the slicer preview for each leaf being one continuous wall over its full length and height (no gaps, no gap fill zig-zag). R1a vs R1b brackets the result.
- Drawn gaps are 0.6 between the R1 bodies, 0.3 per side in the leaf slots. The first layers spread (~0.2 elephant foot, no compensation in `printer.json`): if a leaf root or a band is stuck to its neighbour at the bed, cut the first layer free with a knife before testing.
- R3: the hub bore prints ~0.1 small: ream it (Build plan step 0). The yoke holes are Ø3.1 press fits, as v3's reference holes.

## Print list

<!-- printlist:start -->
<!-- generated by tools/printlist.py; do not edit by hand -->
**6 prints from 6 STL files.** Quantities counted from the assembly `cad/GRIP-9035_assy-rigid-pivot-flex-coupons.json` (purchased parts left out). The `.3mf` and `.step` of each part are next to the STL.

| Qty | File (`exports/`) | Part | Material |
|---|---|---|---|
| 1 | `GRIP-0298_flex-coupon-butterfly-a_X1.stl` | COUPON, RIGID-PIVOT FLEXURE R1A, ONE PIECE: PLANAR BUTTERFLY PIVOT, 4 STAGES 8 LEAVES T 0.5 / 0.45, BODY AS GRIP-0281 | PLA/PETG, FDM |
| 1 | `GRIP-0299_flex-coupon-butterfly-b_X1.stl` | COUPON, RIGID-PIVOT FLEXURE R1B, AS GRIP-0298 WITH LEAVES T 0.55 / 0.5 | PLA/PETG, FDM |
| 1 | `GRIP-0300_flex-coupon-cartwheel-long_X1.stl` | COUPON, RIGID-PIVOT FLEXURE R2, ONE PIECE: CARTWHEEL, 2 LEAVES T 0.6 JOINED AT THE AXIS, ROOTS IN BASE / ARM SLOTS, BODY AS GRIP-0281 | PLA/PETG, FDM |
| 1 | `GRIP-0301_flex-coupon-drum-pin_X1.stl` | COUPON, RIGID-PIVOT FLEXURE R3: DRUM AS GRIP-0288 WITH D3 PIN BORE 3.02 ON THE AXIS AND 0.5 TOP RELIEF, 2 DOWEL HOLES FOR THE YOKE | PLA/PETG, FDM |
| 1 | `GRIP-0302_flex-yoke-drum-pin_X1.stl` | YOKE, RIGID-PIVOT FLEXURE R3: BAR ON THE ARM AXIS OVER THE PIVOT, ON 2 D3 X 10 DOWELS, PRESS HOLE FOR THE D3 X 16 PIN | PLA/PETG, FDM |
| 1 | `GRIP-0303_flex-coupon-fourbar-v_X1.stl` | COUPON, RIGID-PIVOT FLEXURE R4, ONE PIECE: TRAPEZOID FOUR-BAR, ARM TONGUE + 2 LEAVES T 0.45 TO THE BASE, LEAF LINES MEET AT THE AXIS, BODY AS GRIP-0281 | PLA/PETG, FDM |
<!-- printlist:end -->

## Fastener BOM

<!-- fasteners:start -->
<!-- generated by tools/printlist.py from fasteners.json; edit that file -->
Only R3 has bought hardware: the pin on the axis and the 2 yoke dowels. R3 holes: yoke dowel holes 3.1 (press; blind 5.3 from below in the yoke, through in the base), yoke pin hole 3.1 (press, from the top), hub pin bore printed 3.02: ream 3.0 H7 so the pin turns. Fits from the model, not printed: NEEDS PRINT TEST. Test hardware for every coupon (4 D3 x 10 reference dowels, weights) is in the README under Test hardware.

**Shopping list**

| Qty | Item |
|---|---|
| 2 | Dowel pin D3 x 10, hardened, m6, ISO 8734 (LIB-0014) |
| 1 | Dowel pin D3 x 16, hardened, m6, ISO 8734 (LIB-0033) |

**Where they go**

| Qty | Fasteners (each) | Where |
|---|---|---|
| 1 | Dowel pin D3 x 16, hardened, m6, ISO 8734 (LIB-0033) | R3 axis: pressed in the yoke GRIP-0302 from the top (2.5 under its top face, 7.5 in the yoke), turning in the reamed hub bore of GRIP-0301 (8 mm engagement) |
| 2 | Dowel pin D3 x 10, hardened, m6, ISO 8734 (LIB-0014) | R3 yoke on the base: 5 mm in the yoke's blind holes, 5 mm in the base (through holes) |
<!-- fasteners:end -->

## Sorting sheet

[docs/GRIP-9035_assy-rigid-pivot-flex-coupons_sort-sheet_A4.pdf](docs/GRIP-9035_assy-rigid-pivot-flex-coupons_sort-sheet_A4.pdf)

[![sort sheet p1](docs/GRIP-9035_assy-rigid-pivot-flex-coupons_sort-sheet_A4_p1.png)](docs/GRIP-9035_assy-rigid-pivot-flex-coupons_sort-sheet_A4.pdf)

![assembly](docs/pivot-flex_iso.png)

## Checks

`python3 fit_coupons/tools/verify_pivot_flex.py` writes [cad/rigid-pivot-flex-coupons.verify.log](cad/rigid-pivot-flex-coupons.verify.log). It checks:
- **the model:** the generalised FE = flexhinge's FE on v3 CW; torque < brake hold; strain ≤ 1 % at 20° (R1b ≤ 1.1 %, R4 reported as a miss); loaded paths (angle held) converge for Fz14 / Fy5 (Fz60 reported as INFO, not a pass criterion); test step 4b holds the angle with the pointer clip (README text checked) and its 14 N stays under half the clipped buckling load of every planar coupon; drawn gaps; FE-deformed gaps every 5° to ±25 (leaves against slots, root arcs and the R1 bodies); every drawn outline a simple polygon; reference-hole walls;
- **the stops:** the arm moved by the FE (rotation + pivot shift) first touches the base at ±24.9 … 25.0°, ≥ 1.0 clear up to ±20;
- v3's outlines are reused (arm legs / top, base front / sides, frame, lever, pointer, holes, ticks, label, load slot); v3c low plate only outside |x| 21;
- **R3:** pin engagement (8 in the hub, 7.5 in the yoke), yoke on the base top, nothing that turns under the yoke, yoke 2.0 clear of the B dowels (calipers), dowel-hole walls ≥ 0.85;
- the script is regenerated identically, with metadata on all 6 components and 18 exports before any move;
- **the build:** one closed body after each of 253 features; every hole / lead-in / bore / slot / tick removes its analytic volume; labels remove material; holes from the face topology;
- **the STLs:** bbox (= v3 coupon), leaf thickness and centre line at 3 heights (0.450–0.600 = drawn within 0.001), dowel holes and the R3 bore on their centres;
- **R3 assembly:** `inspect.interference` coupon + yoke: 0 (none unchecked);
- **print:** islands (none, all 6 parts), print_orient, fasteners, `printlist --check`.

Results (2026-12-18):
- the verifier: **109/109 PASS** (rerun 2026-12-19 on SolidCraft 0.68.0 after the D3 × 16 pin change) (plus 5 INFO lines for Fz60), including a check that step 4b quotes `pivotflex.step4b` (clip reaction included) and a 19 mm clip;
- `python3 tools/printlist.py --check`: ok;
- `python3 tools/audit.py -q fit_coupons/v3c_rigid-pivot-flex --geometry`: 111 PASS, 11 WARN, 1 FAIL. None in v3c: the WARNs are slender features in other versions (articulated_finger v5b-v5e, fit_coupons v3b loose leaves); the FAIL is `tools/web/three/*.js` (untracked docs-server files outside this version, not in LFS). v3c's leaves pass the slender check (each is joined to 20.8 tall blocks at both ends).

v3 and v3b: their tools (`flexhinge.py`, `drumflex.py`, `gen_drum_flex.py`, `verify_flex_hinges.py`, …) are imported, not edited; their folders were not written (file dates unchanged since 13:11).

## Sources

- S. Henein, P. Spanoudakis, S. Droz, L. I. Myklebust, E. Onillon, "Flexure pivot for aerospace mechanisms", 10th European Space Mechanisms and Tribology Symposium, 2003: [EPFL Infoscience record](https://infoscience.epfl.ch/record/306417), [PDF](https://infoscience.epfl.ch/record/306417/files/2003_Flexure%20pivot%20for%20aerospace%20mechanisms_10th%20European%20Space%20Mechanisms%20and%20Tribology%20Symposium.pdf). The butterfly pivot: 4 elementary pivots in series, 8 blades whose lines meet at the axis, parasitic shift of stage pairs compensated (< 2 µm at ±10° in their titanium part). R1 is a planar, printed version of that layout; the numbers here are from my FE, not from the paper.

## Assumptions (mine, not user decisions)

- **R1 is my planar reading of "butterfly pivot"**: one plane, all prisms, so it prints as upright walls. Henein's part is wire-cut from a block the same way. Thickness pair R1a / R1b because printed 0.45–0.55 walls are the main uncertainty (one extrusion line).
- **R1a strain 0.96 %, R1b 1.05 %:** R1b is above the 1 % target by 5 % on purpose, as the "printed thick" bracket.
- **R2 "long leaves" = straight leaves reaching into slots** (r 22–22.5) rather than curved or serial leaves: straight leaves through the axis keep the cartwheel's in-plane stiffness, and the slots give the length for ≤ 1 % strain.
- **R3 pin and dowels:** D3 × 16 (LIB-0033) for the pin, D3 × 10 (LIB-0014) for the yoke, both in stock (2026-12-18). Changed from D3 × 18 (LIB-0016, not in stock) on 2026-12-19 with no change to any printed part: pressed to the same depth (8 in the hub) its top sits 2.5 under the yoke top, with 7.5 in the yoke (≥ 2 d, checked by the verifier). Press-fit hold over 7.5 instead of 9.5: NEEDS PRINT TEST. Fits as v5d: press 3.1 (yoke), turning 3.02 + ream 3.0 H7 (hub). µ 0.3 for the friction estimate.
- **R3 yoke: a bar 9 wide × 10 thick on the arm axis, on 2 pressed dowels 4.5 apart**, taken as rigid in the estimate (the dowel pair and the bar's contact on the base top carry the side load's moment; not modelled). An earlier draft (not built) had a wide pad over dowels at x ±14; it blocked the caliper jaws at the B dowels, so the dowels moved onto the arm axis.
- **R4 leaves at ±40°, t 0.45, 26.4 long**: the longest that fit beside the stop pads and the B holes. It does not meet the strain target; I built it anyway because the user chose it, as the single-stage reference.
- **Reference holes A moved on R1 (x ±10, y 15.5) and R2 (x ±6.5, y 16.0):** v3's place cuts R1's root arc and sits beside R2's arm slots. The caliper readout uses only the B holes' drawn positions, so results still compare.
- **Low plate:** v3's low plate (z 0 … 5, y −24 … −11) would close the leaf slots and the gap under the flexure at the bed. v3c keeps only its two side pieces (|x| 21 … 29).
- E, strain limits and loads are `flexsway.py`'s values, as in v3.

## Not checked

- Nothing has been printed. **NEEDS PRINT TEST:**
  - leaf thickness as printed (0.45 / 0.5 / 0.55 / 0.6 walls are 1–1.3 extrusion lines);
  - every torque, strain and shift number in this README (FE / analytic, not measured);
  - R3: the reamed bore fit, the pin and dowel press fits, the friction, the yoke stiffness;
  - stop contact (pads moved by the FE shift);
  - the 0.3 gaps of leaves in their slots (R1 P1 / P4, R2, R4) and the 0.6 drawn gaps of the R1 bands and bow-tie: elephant foot narrows them at the bed.
- The FE takes leaf roots as rigid clamps and the R1 bands / bow-tie as rigid bodies. The bands are 1.4–2 mm thick; their own bending is not modelled.
- The R3 pin model is a linear beam estimate with a rigid yoke-base joint; contact, fit play and friction are not in the FE.
- Loaded-shift and buckling numbers come from 2D / linear 3D models at 0° (buckling); "no conv." cases were not followed further. The clipped buckling load (step 4b) is computed at 0° only, not at the 20° clip position, and the clip is taken as rigid (its slip on the pointer is not modelled).
- Creep and fatigue are not modelled.
- The finger versions (shrunk to R 12) are FE numbers only; no finger part is designed.
