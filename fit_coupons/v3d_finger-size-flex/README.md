# v3d finger-size flexures: the v3c coupons at the size of the finger's sway joint (GRIP-9037)

The user on 2026-12-20, about the v3c plate ([v3c_rigid-pivot-flex](../v3c_rigid-pivot-flex/README.md), GRIP-9035): "Update the flex test plate to make it more representable to where I want it in the finger, now it is very large."

User decisions (2026-12-20):
- **Size:** the flexure must fit the finger's sway space, the v5e envelope **R 12 × 20.8 high** ([v5e](../../articulated_finger/v5e_flex-sway/README.md)).
- **Types:** "R1 butterfly (Rec.), R3 drum + steel pin (Rec.), R2 cartwheel, XSC cross-spring (v5e)". R4 (four-bar) is left out: at R 12 it strains 4 %.
- **Realism:** "Same size, simple base": each coupon is the flexure at finger size on a plain base with a test arm and an angle scale, as v3c. Not the real finger fork / frame.
- **Material:** "PLA and PETG both": one full set in each.

So v3d has the same five flexures as v3c minus R4, plus the XSC reference, each drawn inside R 12 and carried by a **compact body** (47 × 57 mm instead of v3c's 58 × 77; the arm is a circle R 19.5 round the pivot, load slot at r 24 instead of 40). Every coupon prints with the rotation axis as build Z: every leaf is an upright wall 20.8 tall, as in the finger.

Build (from the repo root): `python3 fit_coupons/tools/fingerflex.py && python3 fit_coupons/tools/gen_finger_flex.py && tools/build.sh fit_coupons/v3d_finger-size-flex && python3 tools/plates.py fit_coupons/v3d_finger-size-flex --only GRIP-0307,GRIP-0308,GRIP-0309,GRIP-0310,GRIP-0311,GRIP-0312 --tag pla --material PLA && python3 tools/sortsheet.py fit_coupons/v3d_finger-size-flex && python3 tools/prep.py --pictures fit_coupons/v3d_finger-size-flex && python3 fit_coupons/tools/verify_finger_flex.py && python3 fit_coupons/tools/docs_finger_flex.py`.

Tools: [`../tools/fingerflex.py`](../tools/fingerflex.py) (compact body, R 12 layouts, predictions), [`../tools/gen_finger_flex.py`](../tools/gen_finger_flex.py), [`../tools/verify_finger_flex.py`](../tools/verify_finger_flex.py), [`../tools/docs_finger_flex.py`](../tools/docs_finger_flex.py). The v3 / v3b / v3c tools (`flexhinge.py`, `drumflex.py`, `pivotflex.py`, `gen_drum_flex.py`) are imported, not changed.

## Summary of the outcome (read this first)

- **Size:** every flexure lies inside R 12 (XSC 10.6). The coupon is 47 × 57 × 20.8 (v3c 58 × 77 × 20.8: 60 % of its coupon area). Plates: see Print plates.
- **Strain: at finger size the one-piece R1a, R1b and R2 strain 1.77 %, 1.93 % and 1.90 % at 20°, above the PLA target of 1 % and under the PETG limit of 2 %.** The PLA set is printed to see this: **R1a, R1b and R2 in PLA are expected to crack** (or take a set) within a few swings to 20°. That is the point of the PLA set, not a fault of it. R3 (drum, 0.91 %) and XSC (0.86 %) stay under 1 % in both materials.
- **At the ±25° stops R1 and R2 reach 2.2–2.4 %, above the PETG 2 % limit too.** Test them to 20° only; never push them onto the stops.
- **Torque at 20°:** PLA R1a 136, R1b 183, R2 159 N·mm, above the 121 N·mm brake hold; in PETG 78 / 105 / 91, below it. R3 69 (+ friction), XSC 66 (PETG 40 / 38).
- **The main score, pivot shift under the 14 N hold load (Fz14), barely changes from v3c:** R1a 0.036, R1b 0.038, R2 0.064, R3 0.006 (+ fit play), XSC 0.220 mm. (v3c: R1a 0.050, R2 0.137, R3 0.008, XSC09 0.22.) So the butterfly and the pin keep their 4–35× advantage over the cross-spring at finger size.
- **Buckling with the angle free** (push along the arm): R1a 54 N, R1b 73 N, R2 29 N, XSC 24 N (all ≥ 14 N; v3c's larger R1a / R2 buckled at 14 / 7.7 N). With the angle clipped (test step 4b) ≥ 250 N for all.
- **The test weights are heavier:** the load slot is at r 24, not 40, and the springs are stiffer. 20° takes 300–830 g in PLA (v3c 180–250 g), see Predicted values.

## The coupons

| ID | PN(s) | What it is | Leaves | vs v3c |
|---|---|---|---|---|
| R1a | GRIP-0307 | One piece. Butterfly (Henein 2003): base (F) → band I1 → bow-tie body B2 → band I3 → arm (M), each stage a leaf pair whose lines meet at the axis; P1 / P4 from the small bands into the base / arm, P2 / P3 from the bands out to the bow-tie wings. FE at 20°: I1 4.3°, B2 10.0°, I3 15.7° | t 0.5 (P1 / P4) and 0.45 (P2 / P3), all 7.9 long; P1 / P4 15° off the arm axis, P2 / P3 45° off | v3c's R1a shrunk to R 12 (×0.66), P2 / P3 at 45° instead of 35° (see Assumptions) |
| R1b | GRIP-0308 | As R1a, thicker leaves: the bracket for the printed wall thickness | t 0.55 / 0.5 | as R1a |
| R2 | GRIP-0309 | One piece. Cartwheel: two straight leaves at ±40° from the arm axis cross and join at the axis, roots in the base and the arm at r 11.4 | t 0.6, 22.8 long | v3c's R2 with leaves 22.8 instead of 44.5 long, no slots |
| R3 | GRIP-0310 + GRIP-0311 | v3b D1 drum (2 S-spiral leaves, ring R 12) with a Ø3.02 bore through the hub on the axis and a 0.5 relief on top. A yoke (GRIP-0311), an 11.6 wide bar on the arm axis, sits on the base on 2 D3 × 10 dowels side by side and holds a D3 × 16 pin on the axis. The pin turns in the hub bore (reamed 3.0 H7) | as v3b D1: t 0.9 | same drum and pin as v3c; yoke 11.6 wide (v3c 9) with its dowels side by side (v3c: on the arm axis, no room in the shorter base) |
| XSC | GRIP-0312 | One piece. Comb cross-spring = the v5e fork's leaves (GRIP-0280, v3 XSC09): 5 strips at ±30°, 20 long, crossing at the axis at different heights | t 0.9 | XSC09's leaves on the compact body |

![layouts](docs/finger-flex_layouts.png)

Same scale, v3c R1a (grey) against v3d R1a (black):

![v3c vs v3d](docs/finger-flex_vs_v3c.png)

R3 cut through the axis:

![R3 side](docs/finger-flex_r3_side.png)

## Spec (written before the build) and measured

| Item | Spec | Measured / checked (verify log) |
|---|---|---|
| Flexure envelope | inside R 12 (v5e), 20.8 high | R1a / R1b / R2 / R3 12.0, XSC 10.6; height 20.8 (STL bbox) |
| Coupon size | as small as the test method allows | 47.0 × 57.0 × 20.8 (STL bbox; v3c 58 × 77 × 20.8) |
| Rotation axis | build Z, pivot at (0, 0) relative to the B holes | B holes (x ±10, y −16) and R3 bore on their centres within 0.02 (STL sections) |
| Only rotation | shift under Fz14 well below XSC's 0.22 | R1a 0.036, R1b 0.038, R2 0.064, R3 0.006 (+ play), XSC 0.220 (FE / analytic) |
| Torque at 20° | < 121 N·mm (brake hold) in PETG; PLA reported | PETG 77.8 / 104.8 / 91.1 / 39.6 / 37.6; PLA 136.1 / 183.4 / 159.4 / 69.4 / 65.8 (R1a / R1b / R2 / R3 / XSC) |
| Strain at 20° | ≤ 2 % (PETG); PLA 1 % reported, expected to be missed by R1 / R2 | 1.77 / 1.93 / 1.90 / 0.91 / 0.86 %; at 25°: 2.21 / 2.42 / 2.38 / 1.18 / 1.10 % |
| Leaf thickness | as drawn | STL sections at 3 heights × 3 points per leaf: R1a 0.450 / 0.500, R1b 0.500 / 0.550, R2 0.600; XSC 0.900 at mid-height of each strip (all within 0.001); centre lines on the drawn lines within 0.01 |
| Gaps at rest | leaf-leaf ≥ 0.3, leaf-body ≥ 0.2, body-body ≥ 0.3 | R1a 1.68 / 0.60 / 0.60, R1b 1.63 / 0.60 / 0.60, R2 3.56 / 1.83 / – |
| Gaps while bending | FE every 5° to ±25: leaves ≥ 0.2 from bodies, ≥ 0.3 from each other, bodies ≥ 0.2 apart | R1a 1.59 / 0.21 / 0.45, R1b 1.54 / 0.21 / 0.44, R2 3.50 / 1.83 / –; XSC strips ≥ 1.26 from base and arm |
| Stops | ±25°, the arm legs land on the base pads (pads moved by the FE pivot shift) | first contact of the FE-moved arm at ±25.00 (R1a, R1b, R3, XSC), +24.93 / −25.00 (R2); ≥ 0.77 clear up to ±20; arm / lever / pointer ≥ 1.00 from rails, scale arc and low pieces over ±25 |
| Reference-hole walls | ≥ 0.5 at the lead-in radius | A 0.84, B 4.15 (R3 3.22) |
| R3 parts | no interference; pin ≥ 2 d in hub and yoke; yoke clear of the B dowels | `inspect.interference` 0; pin 8.0 in the hub, 7.5 in the yoke; yoke 2.7 from the B dowels; yoke dowel-hole walls 0.95 |
| Print | no island, no slicer warning | `islands.py` none on all 6; slicer 0 warnings on both plates |

## Predicted values (compare your measurements with these)

FE / analytic, PLA E 3500 unless marked PETG (E 2000, `flexsway.py`). Weights hang at the load slot, **r 24**. Shift columns: max over the swing with the load along the arm (Fz) or sideways (Fy), angle held.

| Coupon | Torque 10 / 20 / 25° (N·mm) | PETG 20° | Weight 10 / 20° (g) | PETG 20° (g) | Strain 20 / 25° (%) | Shift unloaded 20° (mm) | Shift Fz14 / Fz60 / Fy5 (mm) | Buckling free / clipped (N) |
|---|---|---|---|---|---|---|---|---|
| R1a | 68.4 / 136.1 / 169.5 | 77.8 | 295 / 615 | 352 | **1.77 / 2.21** | 0.058 | 0.036 / 0.059 / 0.062 | 54 / 678 |
| R1b | 92.2 / 183.4 / 228.4 | 104.8 | 398 / 829 | 474 | **1.93 / 2.42** | 0.056 | 0.038 / 0.045 / 0.060 | 73 / 905 |
| R2 | 79.9 / 159.4 / 198.9 | 91.1 | 345 / 721 | 412 | **1.90 / 2.38** | 0.056 | 0.064 / 0.090 / 0.057 | 29 / 312 |
| R3 | 32.7 / 69.4 / 89.6 (+ friction) | 39.6 | 141 / 314 | 179 | 0.91 / 1.18 | 0.000 (+ play) | 0.006 / 0.027 / 0.004 | – (pin) |
| XSC | 32.7 / 65.8 / 82.5 | 37.6 | 141 / 297 | 170 | 0.86 / 1.10 | 0.233 | 0.220 / 0.172 / 0.235 | 24 / 252 |

Against v3c (same leaves, bigger) and v3's XSC09:

| | v3c (R ≤ 18–23) torque 20° / strain 20° / Fz14 | v3d (R 12) torque 20° / strain 20° / Fz14 |
|---|---|---|
| R1a | 66.7 N·mm / 0.96 % / 0.050 mm | 136.1 / 1.77 % / 0.036 |
| R1b | 89.8 / 1.05 % / 0.043 | 183.4 / 1.93 % / 0.038 |
| R2 | 81.9 / 0.97 % / 0.137 | 159.4 / 1.90 % / 0.064 |
| R3 | 69.4 / 0.91 % / 0.008 | 69.4 / 0.91 % / 0.006 |
| XSC09 (v3) | 65.8 / 0.86 % / 0.22 | 65.8 / 0.86 % / 0.220 (same leaves) |

Smaller leaves at the same thickness: torque ×2, strain ×1.85, shift under load a little smaller (shorter, stiffer leaves). R3's drum was already R 12 in v3c.

## Build plan (R3 only) (all NEEDS PRINT TEST)

R1a, R1b, R2 and XSC are single parts: print, do their step 0 items (clean-up, first layer free at the leaf roots, reference dowels), done. R3 is the drum coupon + yoke + 3 steel dowels. Two sets (PLA, PETG): build each the same way.

**Directions:** ±X / ±Y / ±Z are coupon axes. +Z is the rotation axis, up from the bed face to the top face. +Y runs from the pivot along the arm to the load slot and scale. −Y is the base block (the part held by the clamp on the table edge in the tests). Each picture has an axis inset seen from its own camera.

**Parts (to tell them apart; sizes measured on the STLs by `docs_finger_flex.py`):**

<!-- dims:start -->
<!-- generated by fit_coupons/tools/docs_finger_flex.py -->
| PN | Name | Size x × y × z (mm, as printed) | How to tell it |
|---|---|---|---|
| GRIP-0307 | flex-coupon-finger-butterfly-a | 47.0 × 57.0 × 20.8 | label R1A; 8 leaves, bow-tie body inside R 12 |
| GRIP-0308 | flex-coupon-finger-butterfly-b | 47.0 × 57.0 × 20.8 | label R1B; as R1A, leaves thicker (0.55 / 0.5) |
| GRIP-0309 | flex-coupon-finger-cartwheel | 47.0 × 57.0 × 20.8 | label R2; 2 leaves crossing at the axis |
| GRIP-0310 | flex-coupon-finger-drum-pin | 47.0 × 57.0 × 20.8 | label R3 on the arm; drum (2 spiral leaves, ring R 12), 3 mm bore on the axis, 2 holes side by side in the base front (x +-3) |
| GRIP-0311 | flex-yoke-finger-drum-pin | 11.6 × 27.8 × 10.0 | bar 11.6 wide, 10 thick, round end; pin hole + 2 blind dowel holes, label R3 |
| GRIP-0312 | flex-coupon-finger-xsc | 47.0 × 57.0 × 20.8 | label XSC; 5 strips crossing in 2 directions at different heights |
<!-- dims:end -->

**Test hardware** (not in the fastener BOM):
- 4 × D3 × 10 dowel pins (LIB-0014) for the reference holes, moved from coupon to coupon, as in v3.
- Digital calipers, test weights ~100 … 900 g with thread (heavier than v3c's: the load slot is at r 24), a 1.4 kg weight for Test 4b, a weighed 1.0–1.3 kg bag or bottle for Test 4c, a 19 mm binder clip, a G-clamp or quick clamp used on a table edge (user decision 2026-12-24) with a small flat scrap for its pad.
- R3: a 3.0 mm H7 hand reamer, a small vise (or a flat tool) to press the pins, a spare D3 pin as the punch. Pressing only: the coupon is not held in a vise for any test.

<!-- prep:start -->
<!-- generated by tools/prep.py from prep.json; edit that file -->
### Step 0: Preparation (mise en place)
Do this before the R3 steps and before any test, so testing never stops for a reamer or a press. One set per material: do every item for the PLA set and again for the PETG set. Every fit here is drawn, not printed: **NEEDS PRINT TEST**.
**NEEDS PRINT TEST:** this step-0 procedure (tools, checks, times) is new and has not been tried on a real build of this kit yet; note what fails or is missing and fix prep.json.
**Tools:** Flush cutter and a sharp deburring knife: brims, first-layer bridges at leaf roots, block edges; Hand reamer Ø3.0 H7 + tap wrench (NOT confirmed in stock: base/README.md says not stated; without it the R3 hub bore (drawn 3.02, prints ~2.9) binds the pin): the R3 hub bore; 6 × dowel Ø3 × 10 (LIB-0014) and 1 × Ø3 × 16 (LIB-0033) (base/README.md In stock: yes): 4 reference dowels + 2 yoke dowels; the R3 axis pin; Small vice or a flat tool, a 2.5 pin punch or a spare dowel: press fits (push straight), pushing reference dowels out; Digital calipers with a depth rod: checks (dowel 4 / 5 proud, pin 2.5 below the yoke top); 19 mm binder clip, test weights ~100 … 900 g with thread, a 1.4 kg weight, a weighed 1.0–1.3 kg bag or bottle, a G-clamp or quick clamp for the table edge with a small flat scrap for its pad (not in the base/README.md stock list): the test procedure (Test 1 clamp, Test 4b / 4c clip and weights); The sorting sheet printed at 100 %: laying the parts out.
#### GRIP-0307 flex-coupon-finger-butterfly-a ×1
- [ ] **Clean up:** brim off with a knife only near the leaves; deburr only the block edges. Never file, bend or scrape a leaf (a nick changes the spring). Tool: flush cutter, deburring knife. Check: every leaf is one continuous wall over its full length and height (no gaps, no zig-zag gap fill).
- [ ] **Cut:** the first layer free with a knife wherever elephant foot (~0.2) joined a leaf root or a band to its neighbour at the bed face (drawn gaps 0.6 between the R1 leaves, bands and bow-tie; R2 ≥ 1.8). Tool: sharp knife (from the bed face). Check: the arm swings by hand to both ±25° stops and springs back to the 0° tick.
- [ ] **Pre-press:** the 4 reference dowels Ø3 × 10 (LIB-0014) into the reference holes from the top (label side, +Z): about 6 mm deep, 4 mm proud. The coupon tested first gets them; they move to each next coupon (push them out from the bed face with the punch). Tool: small vice or flat tool, calipers. Check: 4.0 proud (calipers); no dowel wobbles (a loose one spoils the pivot-shift readings: thin CA only on a dowel that stays).
#### GRIP-0308 flex-coupon-finger-butterfly-b ×1
- [ ] **Clean up:** brim off with a knife only near the leaves; deburr only the block edges. Never file, bend or scrape a leaf (a nick changes the spring). Tool: flush cutter, deburring knife. Check: every leaf is one continuous wall over its full length and height (no gaps, no zig-zag gap fill).
- [ ] **Cut:** the first layer free with a knife wherever elephant foot (~0.2) joined a leaf root or a band to its neighbour at the bed face (drawn gaps 0.6 between the R1 leaves, bands and bow-tie; R2 ≥ 1.8). Tool: sharp knife (from the bed face). Check: the arm swings by hand to both ±25° stops and springs back to the 0° tick.
#### GRIP-0309 flex-coupon-finger-cartwheel ×1
- [ ] **Clean up:** brim off with a knife only near the leaves; deburr only the block edges. Never file, bend or scrape a leaf (a nick changes the spring). Tool: flush cutter, deburring knife. Check: every leaf is one continuous wall over its full length and height (no gaps, no zig-zag gap fill).
- [ ] **Cut:** the first layer free with a knife wherever elephant foot (~0.2) joined a leaf root or a band to its neighbour at the bed face (drawn gaps 0.6 between the R1 leaves, bands and bow-tie; R2 ≥ 1.8). Tool: sharp knife (from the bed face). Check: the arm swings by hand to both ±25° stops and springs back to the 0° tick.
#### GRIP-0312 flex-coupon-finger-xsc ×1
- [ ] **Clean up:** brim off with a knife only near the leaves; deburr only the block edges. Never file, bend or scrape a leaf (a nick changes the spring). Tool: flush cutter, deburring knife. Check: all 5 strips whole: each is one continuous wall, the second-level strips start cleanly on their bridges.
- [ ] **Cut:** the first layer free with a knife where elephant foot joined a strip root to the base or arm face at the bed. Tool: sharp knife (from the bed face). Check: the arm swings by hand to both ±25° stops and springs back to the 0° tick.
#### GRIP-0310 flex-coupon-finger-drum-pin ×1
- [ ] **Clean up:** brim off with a knife only near the two spiral leaves; deburr the block edges and the bed-side ends of the hub bore and the two yoke dowel holes. Tool: flush cutter, deburring knife. Check: both leaves whole; no first-layer lip inside the holes; the arm swings to both stops and springs back.
- [ ] **Ream:** the hub bore (drawn Ø3.02, prints ~0.1 small) by hand, straight, from the top (−Z through the 0.5 relief) while the arm sits at 0°. Hold the hub, not the arm, so no leaf is twisted. Tool: hand reamer Ø3.0 H7 in a tap wrench (NOT confirmed in stock). Check: the Ø3 × 16 pin (LIB-0033) turns freely in the bore by hand and drops through.
- [ ] **Test-fit:** a Ø3 × 10 dowel about 1 mm into each of the 2 yoke dowel holes in the base (Ø3.1, through, side by side at x −3 / +3, y −17.5), then out. Tool: spare dowel, fingers. Check: it starts with firm thumb pressure and does not wobble.
#### GRIP-0311 flex-yoke-finger-drum-pin ×1
- [ ] **Clean up:** brim off; deburr the bed face (underside) edges and the hole ends. Tool: flush cutter, deburring knife. Check: the yoke lies flat on its outline; no lip in the 3 holes.
- [ ] **Pre-press:** the 2 dowels Ø3 × 10 (LIB-0014) into the 2 blind holes from below (+Z), label side up, until they bottom out at 5.3 (5 mm stand out). Tool: small vice or flat tool, calipers. Check: 5.0 proud, square to the underside, no wobble.
- [ ] **Test-fit:** the Ø3 × 16 pin about 1 mm into the yoke's top pin hole (Ø3.1 press, lead-in), then out. Tool: fingers. Check: it starts with firm thumb pressure; it is pressed home in R3 step 2.
#### Lay out
- [ ] **Lay out:** Lay every part on its outline on the sorting sheet ([PDF](docs/GRIP-9037_assy-finger-size-flex-coupons_sort-sheet_A4.pdf), print at 100 %), the prepared ones with their checks done. Check: no outline is left empty.
![Step 0: the parts laid out, the ones with preparation work coloured and named](docs/build/step0_prep.png)
<!-- prep:end -->

**R3 step 1: yoke on.** The yoke's two dowels were pressed in step 0 (prepared in step 0: dowels in the yoke, hub bore reamed, holes test-fitted). Lower the yoke with its dowels onto the base block (−Z): the dowels go into the two Ø3.1 holes side by side at x −3 / +3, y −17.5. Press it down until it sits flat on the base top, its end flush with the base front. Its round end then lies over the axis, 0.5 above the relief. It stays clear of the B reference dowels (x ±10), so the calipers still reach them.

![R3 step 1](docs/r3_step1_yoke.png)

**R3 step 2: pin in** (prepared in step 0: the hub bore reamed, the pin test-fitted in it and in the yoke). Turn the arm to 0°. Push the D3 × 16 pin (LIB-0033) into the yoke's top hole (lead-in), then press it down through the yoke (press fit) and into the hub bore until its top is 2.5 below the yoke top (spare pin as the punch; measure the 2.5 with the caliper depth rod). It now reaches 8 mm into the hub. Check that the arm swings to both stops and returns. If it sticks, the pin is not square: press it out from below (the bore is through) and start again.

![R3 step 2](docs/r3_step2_pin.png)

## Test procedure (all NEEDS PRINT TEST)

Self-contained: the same tests as v3 / v3c, with this body's numbers (`fingerflex.py`: load slot R_LOAD 24, pointer tip
R_TIP 30, lever end LEV_END 27, reference holes A x ±6.5 y 15.5 and B x ±10 y −16). Each **Test N** paragraph is also
a step of the 3D manual and the print page. Test the PETG set first for numbers; the PLA set shows whether PLA survives
1.8–1.9 % strain (expected: R1a / R1b / R2 crack or take a set). Never load R1 / R2 to the ±25° stops (strain above
2 %): 10° and 20° only.

**Test 1. Clamp on the table edge.** The coupon is held by one G-clamp or quick clamp on a table edge (user decision
2026-12-24; no vise). Lay it on its side: one rail face (x = ±23.5, a flat strip 5 mm high, z 0 … 5, from the base
front y −22 to the rail end y 26) flat on the table, the table edge under the flexure (about y 0), so the arm, the load
slot (r 24) and the scale arc reach out past the edge. The hinge axis (+Z) and the arm are now horizontal, the
reference dowels point sideways and stay free (they stand on the top face, z 20.8 … 24.8, away from the pad). Clamp
pad on the upper rail face over the base only: y −22 … −12 (the low side piece, 10 × 5 mm, `fingerflex.LOW_X0 / LOW_Y`),
so the force goes straight through the low piece and the base block into the table; never press the rail further out
(it is the frame of the scale). **USER CHECK:** the pad area is only 10 × 5 mm: put a flat scrap (wood, 10 × 20 mm or
less) under the pad, tighten gently, and check that the coupon does not tilt on its 5 mm strip when you push the arm.
Turned over (the other rail face down) for the other direction.

**Test 2. Torque at 10° and 20° (weights).** Read the angle with no weight on the scale: θ0, the arm's own weight.
Hang weights from a thread in the load slot (r 24; the slot bottom is at mid-height, z 10.4, and the thread passes
beside the 5 mm-high rail, over the edge). Add weight until Δθ = θ − θ0 reaches 10° and 20°; write down the mass and
read 30 s after each weight. Torque = m × 9.81 × 24 × cos θ / 1000 N·mm. Expect 140–830 g (Predicted values; v4's
coin cup GRIP-0318 with the hook GRIP-0319 hangs in this slot too; its coin table reads the absolute 10° / 20° tick
instead of Δθ, because it subtracts the arm's own weight torque: see v4 Test 9). Repeat turned over for the other
direction.

**Test 3. Return to zero.** Hang the 20° weight for 60 s. Take it off, then read θ after 10 s and after 5 min. The
offset from θ0 is the creep / set. Do not push R1 / R2 to the stops (v3 does; here the strain at 25° is 2.2–2.4 %).

**Test 4. Pivot shift, unloaded.** Measure one dowel diameter and B1–B2 over the dowels once. With the calipers over
the dowels read A1–B1, A1–B2, A2–B1 and A2–B2 at rest, then the same four with the arm held at 20° by the weight from
Test 2. Put the numbers in a JSON file, `{"dowel": 3.00, "B": 23.00, "rest": [a1b1, a1b2, a2b1, a2b2], "angled": [ ... ]}`
(B = B1–B2 over the dowels: 20 between centres + one dowel), and run
`python3 fit_coupons/tools/fingerflex.py shift readings.json` (this body's hole positions; v3's `flexhinge.py` has
other ones). It prints the arm angle and the pivot shift; if A1–A2 changed by more than ~0.05, the readings are bad.
With ±0.02 caliper repeatability the worst error is 0.077 mm (`fingerflex_results.json` shift_selftest), larger than
the predicted 0.056–0.058 for R1 / R2: only XSC (0.23) is resolved; for the others the test shows "below 0.08".

**Test 4b. Pivot shift under load (the main score), arm angle held.** **Warning:** never put the 14 N on an arm whose
angle is free: with only the flexure holding the angle XSC buckles at 24 N and R2 at 29 N (less than 2 × 14 N). Stand
the coupon on its base front face (y −22: 47 × 20.8 mm outline; the full-height flat part is 36 mm wide, the rest are the 5 mm side pieces) on the table, arm pointing straight up; no clamp is
needed (the weight presses it down inside its footprint), steady it by hand. Set the pointer on the 0° tick and pinch
a 19 mm binder clip over the pointer tip and the scale arc together (both z 0 … 5, 1 mm apart, at r 30 … 31): the clip
holds the angle, the "held" case of the model (buckling ≥ 252 N for every coupon). Stand 1.4 kg on the lever end (r 27;
14 N along the arm), steadied against tipping by hand without pushing sideways, and read the 4 caliper distances.
Repeat with the pointer clipped at the 20° tick, then at −20°. At 20° the weight tips the arm with 14 × 27 × sin 20° =
129 N·mm; the flexure returns 66–188 N·mm, so the clip pushes with 0.4–2.0 N at r 30 (`fingerflex.step4b` includes
it). Predicted pivot shift at 0° / ±20° (mm): R1a 0.01 / 0.04, R1b 0.01 / 0.04, R2 0.01 / 0.06, R3 0.01 / 0.01 (+ play),
XSC 0.01 / 0.22. The table's Fz14 column (pure 14 N, no clip force) is the number to compare with v3c. **NEEDS PRINT
TEST** (the clip's own slip is not modelled).

**Test 4c. Side push, 5 N at the pivot (Fy5), angle held.** Clamp as Test 1 and clip the pointer at 0° as Test 4b.
Tie a thread loop round the arm just past the flexure, at mid-height, and measure its distance r_w from the pivot (the
pivot lies 16 mm in front of the B-dowel line, toward the arm). Hang a weight from the loop: its pull tips the arm and
the clip at r 30 takes F_w × r_w / 30 back, so the flexure sees F_w × (1 − r_w / 30) at the pivot with no torque. For
5 N hang F_w = 5 / (1 − r_w / 30): r_w 15 → 10.0 N (1.02 kg; a bag of coins or a water bottle weighed on the kitchen
scale), r_w 18 → 12.5 N (1.27 kg). Read the 4 caliper distances with and without the weight. Predicted: R1 0.06, R2
0.06, R3 0.004, XSC 0.24 mm (only XSC is above the 0.077 caliper error). **USER CHECK:** the clip then holds 5–7.5 N
at the pointer tip; if the pointer slips under the clip, stop and record "clip slipped" (a smaller r_w, which needs
a lighter weight, is not possible: the arm starts at r 12.6).

**Test 5b. R3 friction.** Load R3 to 20°, then take the weights off one at a time: the angle on the way back is
higher by the friction (6 N·mm ≈ 27 g at r 24 under 14 N).

**Test 5c. R1a against R1b.** The torque ratio tells how the 0.45 / 0.5 walls printed: drawn 136.1 : 183.4.

**Test 6. Swings to the first crack (optional, destructive, PLA set).** Swing R1a / R1b / R2 by hand to 20° and back
(the pointer on the 20° tick, never onto the stops) and count the swings to the first crack or whitening. Write the
count in the Results table.

## Test result

- 2026-12-25, user: "I have printed and tested the flex joints. Can you make a small version of R1A and R2 for use in the fingers?" Asked whether PLA cracked as predicted (1.77 / 1.90 % strain at 20°): "PLA also fine". No numbers were measured; the table below is still empty. Next step chosen by the user: R1a / R2 for the v5e sway joint, as coupons first.

## Results (fill in)

| Coupon | Material | t measured (mm) | θ0 (°) | m for 10° (g) | m for 20° (g) | Torque 10° / 20° (N·mm) | Set after 60 s at 20° (°) | Swings to 20° before a crack | Shift unloaded 20° (mm) | Shift under 14 N (mm) | Shift under 5 N side (mm) | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R1a | PETG | | | | | | | | | | | |
| R1b | PETG | | | | | | | | | | | |
| R2 | PETG | | | | | | | | | | | |
| R3 | PETG | | | | | | | | | | | |
| XSC | PETG | | | | | | | | | | | |
| R1a | PLA | | | | | | | | | | | |
| R1b | PLA | | | | | | | | | | | |
| R2 | PLA | | | | | | | | | | | |
| R3 | PLA | | | | | | | | | | | |
| XSC | PLA | | | | | | | | | | | |

## Print plates

- **PLA**: `exports/plates/GRIP-9037_assy-finger-size-flex-coupons_pla_plate1-pla_X1.3mf` (+ `.png`). 6 parts (R1a, R1b, R2, R3 coupon, R3 yoke, XSC), Bambu PLA Basic, Textured PEI, X2D. The slicer estimates **~80 g, ~195 min**, **0 slicer warnings**. Expected: R1a / R1b / R2 crack or set in PLA (Summary).
- **PETG**: `exports/plates/GRIP-9037_assy-finger-size-flex-coupons_plate1-petg_X1.3mf` (+ `.png`). The same 6 parts, Bambu PETG HF, **~79 g, ~198 min**, **0 slicer warnings**. The set that should survive 20°.
- **Against v3c:** v3c's plates are ~109 g / ~250 min (PLA) and ~107 g / ~256 min (PETG) for 6 parts of 58 × 77. v3d: ~27 % less filament, ~22 % shorter, each coupon 47 × 57 (60 % of the area); the parts block on the bed is ~211 × 99 mm (v3c ~189 × 182). The sets differ by one coupon (v3c R4, v3d XSC).
- Made by `tools/plates.py` (PETG default from the PARTS.md material "PLA/PETG"; PLA with `--only … --tag pla --material PLA`). Bambu Studio's CLI slices both as the check; `plates.py` prints `BAMBU WARNING …` for any slicer warning and printed none. Output (grams, minutes, return codes): [docs/plates_slice.log](docs/plates_slice.log).
- Every part lies as built (`print_orient.json`: −Z down): the rotation axis is build Z. The yoke lies on its underside (its holes vertical, the pin's side load in its layers).
- No brim script: the thin leaves are not free-standing; each is joined to blocks 20.8 tall at both ends.

![PLA plate](exports/plates/GRIP-9037_assy-finger-size-flex-coupons_pla_plate1-pla_X1.png)

Print notes (**NEEDS PRINT TEST**):
- Leaves are 0.45–0.6 thick (XSC 0.9): one extrusion line (0.45) up to 1.3 lines. Check the slicer preview for each leaf being one continuous wall over its full length and height. R1a vs R1b brackets the result.
- Drawn gaps are 0.6 between the R1 bodies and between leaves and their roots; the smallest gap while bending is 0.21 (R1, FE). The first layers spread (~0.2 elephant foot): if a leaf root or a band is stuck to its neighbour at the bed, cut the first layer free (step 0).
- R3: the hub bore prints ~0.1 small: ream it (step 0). The yoke holes are Ø3.1 press fits, as v3's reference holes.

## Print list

<!-- printlist:start -->
<!-- generated by tools/printlist.py; do not edit by hand -->
**6 prints from 6 STL files.** Quantities counted from the assembly `cad/GRIP-9037_assy-finger-size-flex-coupons.json` (purchased parts left out). The `.3mf` and `.step` of each part are next to the STL.

| Qty | File (`exports/`) | Part | Material |
|---|---|---|---|
| 1 | `GRIP-0307_flex-coupon-finger-butterfly-a_X1.stl` | COUPON, FINGER-SIZE FLEXURE R1A (V5E ENVELOPE R 12): PLANAR BUTTERFLY PIVOT, 4 STAGES 8 LEAVES T 0.5 / 0.45, COMPACT BODY | PLA/PETG, FDM |
| 1 | `GRIP-0308_flex-coupon-finger-butterfly-b_X1.stl` | COUPON, FINGER-SIZE FLEXURE R1B, AS GRIP-0307 WITH LEAVES T 0.55 / 0.5 | PLA/PETG, FDM |
| 1 | `GRIP-0309_flex-coupon-finger-cartwheel_X1.stl` | COUPON, FINGER-SIZE FLEXURE R2 (R 12): CARTWHEEL, 2 LEAVES T 0.6 JOINED AT THE AXIS, ROOTS IN THE ROOT ARCS, COMPACT BODY | PLA/PETG, FDM |
| 1 | `GRIP-0310_flex-coupon-finger-drum-pin_X1.stl` | COUPON, FINGER-SIZE FLEXURE R3: DRUM AS GRIP-0288 WITH D3 PIN BORE 3.02 ON THE AXIS AND 0.5 TOP RELIEF, 2 YOKE DOWEL HOLES, COMPACT BODY | PLA/PETG, FDM |
| 1 | `GRIP-0311_flex-yoke-finger-drum-pin_X1.stl` | YOKE, FINGER-SIZE FLEXURE R3: 11.6 WIDE BAR OVER THE PIVOT ON 2 D3 X 10 DOWELS SIDE BY SIDE, PRESS HOLE FOR THE D3 X 16 PIN | PLA/PETG, FDM |
| 1 | `GRIP-0312_flex-coupon-finger-xsc_X1.stl` | COUPON, FINGER-SIZE FLEXURE XSC: COMB CROSS-SPRING LEAVES AS GRIP-0280 (5 STRIPS, +-30 DEG, L 20, T 0.9), COMPACT BODY | PLA/PETG, FDM |
<!-- printlist:end -->

## Fastener BOM

<!-- fasteners:start -->
<!-- generated by tools/printlist.py from fasteners.json; edit that file -->
Only R3 has bought hardware: the pin on the axis and the 2 yoke dowels (all in stock). R3 holes: yoke dowel holes 3.1 (press; blind 5.3 from below in the yoke, through in the base), yoke pin hole 3.1 (press, from the top), hub pin bore printed 3.02: ream 3.0 H7 so the pin turns. Fits from the model, not printed: NEEDS PRINT TEST. One set per material: a PLA and a PETG set need this twice. Test hardware for every coupon (4 D3 x 10 reference dowels, weights, binder clip) is in the README under Test hardware.

**Shopping list**

| Qty | Item |
|---|---|
| 2 | Dowel pin D3 x 10, hardened, m6, ISO 8734 (LIB-0014) |
| 1 | Dowel pin D3 x 16, hardened, m6, ISO 8734 (LIB-0033) |

**Where they go**

| Qty | Fasteners (each) | Where |
|---|---|---|
| 1 | Dowel pin D3 x 16, hardened, m6, ISO 8734 (LIB-0033) | R3 axis: pressed in the yoke GRIP-0311 from the top (2.5 under its top face, 7.5 in the yoke), turning in the reamed hub bore of GRIP-0310 (8 mm engagement) |
| 2 | Dowel pin D3 x 10, hardened, m6, ISO 8734 (LIB-0014) | R3 yoke on the base, side by side at x -3 and +3: 5 mm in the yoke's blind holes, 5 mm in the base (through holes) |
<!-- fasteners:end -->

## Sorting sheet

[docs/GRIP-9037_assy-finger-size-flex-coupons_sort-sheet_A4.pdf](docs/GRIP-9037_assy-finger-size-flex-coupons_sort-sheet_A4.pdf)

[![sort sheet p1](docs/GRIP-9037_assy-finger-size-flex-coupons_sort-sheet_A4_p1.png)](docs/GRIP-9037_assy-finger-size-flex-coupons_sort-sheet_A4.pdf)

![assembly](docs/finger-flex_iso.png)

## Checks

`python3 fit_coupons/tools/verify_finger_flex.py` writes [cad/finger-size-flex-coupons.verify.log](cad/finger-size-flex-coupons.verify.log). It checks:
- **the model:** results newer than every source; R1 / R2 at R 12 = v3c's own R 12 numbers (within 2 %, P2 / P3 lines moved); XSC = v3 XSC09; every flexure inside R 12; strain at 20° ≤ 2 % (PETG) for all, the PLA 1 % miss of R1a / R1b / R2 named in this README's summary; PETG torque at 20° < 121 N·mm; loaded paths (angle held) converge for Fz14 / Fy5 (Fz60 as INFO); step 4b holds the angle with the binder clip (README text checked) and its 14 N stays under half the clipped buckling load; drawn gaps; FE-deformed gaps every 5° to ±25; every drawn outline a simple polygon; reference-hole walls;
- **the stops:** the arm moved by the FE (rotation + pivot shift) first touches the base at ±25 (0.15), ≥ 0.3 clear up to ±20;
- **the compact body:** footprint 47 × 57; the turning arm, lever and pointer stay ≥ 0.9 from the rails, scale arc and low pieces over ±25; label place;
- **R3:** pin engagement (8 in the hub, 7.5 in the yoke), yoke on the base top, nothing that turns under the yoke, yoke 2.7 clear of the B dowels (calipers), yoke dowel-hole walls ≥ 0.8;
- the script is regenerated identically, with metadata on all 6 components and 18 exports before any move;
- **the build:** one closed body after each of the 263 solid features; every hole / lead-in / bore / slot / tick removes its analytic volume; labels remove material; holes are cylinder faces on the drawn axes;
- **the STLs:** bbox, leaf thickness and centre line at 3 heights (R1 / R2) or mid-height of every strip (XSC), dowel holes and the R3 bore on their centres;
- **R3 assembly:** `inspect.interference` coupon + yoke: 0 (none unchecked);
- **print:** islands (none, all 6 parts), print_orient, fasteners, `printlist --check`.

Results (2026-12-20, SolidCraft 0.68.0): the verifier **120/120 PASS** (plus INFO lines: Fz60 shifts, the R3 pin model, R3 / XSC under the PLA 1 %). The first run failed one check (yoke dowel-hole wall 0.75 < 0.8 at the yoke edge); the yoke was widened from 11.2 to 11.6 and everything rebuilt.

v3 / v3b / v3c / v5e: their tools (`flexhinge.py`, `drumflex.py`, `pivotflex.py`, `gen_drum_flex.py`, `verify_flex_hinges.py`, `flexsway.py`) are imported, not edited; I did not write their folders.

## Sources

- S. Henein, P. Spanoudakis, S. Droz, L. I. Myklebust, E. Onillon, "Flexure pivot for aerospace mechanisms", 10th European Space Mechanisms and Tribology Symposium, 2003: [EPFL Infoscience record](https://infoscience.epfl.ch/record/306417). The butterfly pivot; R1 is my planar printed version (numbers from my FE, not the paper).

## Assumptions (mine, not user decisions)

- **Same leaf thickness as v3c at the smaller size** (R1 0.45–0.55, R2 0.6, XSC 0.9): thinner walls than 0.45 are below one extrusion line. So strain rises to ~1.9 % instead of thinning the leaves.
- **R1's inner stages P2 / P3 at 45° off the arm axis (v3c 35°).** v3c's layout shrunk to R 12 left the bow-tie hooks touching the outer bodies from ±10° and the P3 leaves within 0 mm of the arm at ±25° (FE gap scan). At 45° the smallest FE gap is 0.21 (leaf-body) and 0.44 (body-body); torque and strain change < 1 % against the plain shrink.
- **R2 without slots:** at R 12 the leaves end at the base and arm faces (r 11.4); slots would leave no material.
- **Compact body:** arm = a circle R 19.5 round the pivot (it turns inside itself, so the frame can come close), lever to r 27, load slot at r 24, pointer tip at r 30, scale arc r 31–35, stops ±25 as v3. Base 22 deep (y −22 … −3.2), rails at x ±20.5 … 23.5, M3 holes at x ±21, y −17. The reference holes moved (A at x ±6.5, y 15.5; B at x ±10, y −16); readings do not compare 1:1 with v3 / v3c distances, only the derived shift does.
- **Stops kept at ±25°** (as v3 / v3c, for the same test method), although R1 / R2 strain above 2 % there. The README says to test to 20° only.
- **R3 yoke 11.6 wide, dowels side by side at x ±3, y −17.5:** v3c's dowels on the arm axis need a deeper base. Yoke taken as rigid in the pin model.
- **Step 4b clip:** 19 mm binder clip as v3c (pointer and scale arc both z 0 … 5, 1 mm apart, unchanged). The clipped buckling is computed at 0° only.
- E, strain limits and loads are `flexsway.py`'s values, as in v3 / v3c.

## Not checked

- Nothing has been printed. **NEEDS PRINT TEST:**
  - leaf thickness as printed (0.45 / 0.5 / 0.55 / 0.6 / 0.9 walls);
  - every torque, strain, shift and buckling number in this README (FE / analytic, not measured);
  - whether PLA R1 / R2 crack at 1.8–1.9 % (expected) and PETG survives (expected, untested);
  - R3: the reamed bore fit, the pin and dowel press fits, the friction, the yoke stiffness;
  - stop contact (pads moved by the FE shift);
  - the 0.6 drawn gaps of the R1 bands / bow-tie and the 0.21 smallest FE gap while bending: elephant foot (~0.2) narrows them at the bed;
  - the binder clip on the smaller pointer / scale.
- The FE takes leaf roots as rigid clamps and the R1 bands / bow-tie as rigid bodies.
- The R3 pin model is a linear beam estimate with a rigid yoke-base joint; contact, fit play and friction are not in it.
- Buckling numbers are linear 3D models at 0°; creep and fatigue are not modelled.
- The coupons are not the finger: no fork, no frame mounting, no link loads (user choice "Same size, simple base").
