# v3b drum flexures: test coupons for the sway flexure (GRIP-9034)

The user found the v3 flexure coupons ([v3_flex-hinges](../v3_flex-hinges/README.md), GRIP-9033) hard to print (bridged comb strips, crossing leaves) and asked on 2026-12-18: "what about other styles of flexing? this seems hard to print, what about a drum flex that is made of multiple parts? So like leafsprings in the direction of rotation".

The user picked these variants, each an extra coupon on its own plate ("Extra drum plate"):
- **D1** one-piece tangential drum;
- **D2** multi-part drum with printed leaves ("Multi-part, printed leaves");
- **D3** the user's own split drum: "So I part is connected to the base of the hand and the other part is connected tot he finger, both have leafsprings and when both parts are combined there is a fully complete system that can rotate. Parts can be glued";
- **D4** spiral / clock spring.

All of them are **drums**: the rotation axis is build Z. Every leaf is an upright wall that rises from the bed. Each layer is a full section of the leaf in its own bending plane, so there is no bridge and no bending across layers. The base, arm, lever, pointer, angle scale, ±25° stops, load slot (r 40), label place and the 4 D3 reference holes are v3's (from `flexhinge.py`), so the readings compare directly with v3.

Build (from the repo root): `python3 fit_coupons/tools/drumflex.py && python3 fit_coupons/tools/gen_drum_flex.py && tools/build.sh fit_coupons/v3b_drum-flex && python3 tools/plates.py fit_coupons/v3b_drum-flex --only GRIP-0288,GRIP-0289,GRIP-0290,GRIP-0291,GRIP-0292,GRIP-0293,GRIP-0294,GRIP-0295,GRIP-0296,GRIP-0297 --tag pla --material PLA && python3 fit_coupons/tools/plate_settings_drum.py && python3 tools/sortsheet.py fit_coupons/v3b_drum-flex && python3 fit_coupons/tools/verify_drum_flex.py && python3 fit_coupons/tools/docs_drum_flex.py`.

Tools: [`../tools/drumflex.py`](../tools/drumflex.py) (geometry, FE model, predictions, envelope), [`../tools/gen_drum_flex.py`](../tools/gen_drum_flex.py), [`../tools/verify_drum_flex.py`](../tools/verify_drum_flex.py), [`../tools/docs_drum_flex.py`](../tools/docs_drum_flex.py), [`../tools/plate_settings_drum.py`](../tools/plate_settings_drum.py) (leaf brims). v3's tools are not changed.

## Summary of the outcome (read this first)

- **They print easily.** Every leaf is an upright wall on the bed. The only overhang is the cone over the leaves, 35° from horizontal (55° from vertical).
- **Two leaves, not three or four.** The ring has to stay inside R 12 (the finger lane, see Envelope). In that space, every 3- and 4-leaf layout I modelled that keeps strain ≤ 1 % had neighbouring leaves running into each other before ±25° (FE: overlap of 0.15 to 0.85 mm; table under Rejected layouts). Straight leaves are far worse (9–22 % strain). Two S-spiral leaves 180° apart fit. They keep the drum point-symmetric, so the **unloaded pivot shift is 0**, against XSC09's 0.23 mm at 20°.
- **Weakness: radial stiffness.** Under the finger's 14 N hold load, the D1 pivot moves **3.1 mm**, against XSC09's 0.22 mm. That is 14× worse, and its strain under that load reaches 1.5 %. Under 60 N, D2 with t 0.6 / 0.8 does not converge (the leaves buckle). A spiral is soft in every in-plane direction. So **as built here, none of the drums can replace the v5e sway flexure at the 14 / 60 N loads.** They fit the flexure's envelope (at zero margin), but would need a new frame. The coupons show whether the printed parts match the model, how the three build methods (one piece / loose leaves / glued halves) compare, and how a drum feels next to the cross-spring.

## The coupons

| ID | PN(s) | What it is | Leaves |
|---|---|---|---|
| D1 | GRIP-0288 | One piece: hub, 2 S-spiral leaves and ring, all printed together. The hub is joined to the arm by a cone and plate above the leaves. | t 0.9, 300° wrap, length 36.3 |
| D2 | GRIP-0289 base + ring with 2 slots; GRIP-0290 arm + cone + hub with 2 slots; leaves GRIP-0291 / 0292 / 0293 | Multi-part drum. Loose printed leaves with a 1.6 tab at each end slide into slots in the ring and the hub. Three leaf sets: t 0.6 / 0.8 / 1.0. | as D1, t 0.6 / 0.8 / 1.0 |
| D3 | GRIP-0294 base half; GRIP-0295 finger half | The user's split drum. The base half has the ring and leaf A, which is rooted in the ring and has a glue tab at its hub end. The finger half has the hub and leaf B, which is rooted in the hub and has a glue tab at its ring end. Combined, A and B make the same 2-leaf drum as D1. Glued. | as D1, t 0.9 |
| D4 | GRIP-0296 | One-piece clock spring: 2 long S-spiral arms. This is the soft reference. | t 0.8, 380° wrap, length 45.4 |
| JIG | GRIP-0297 | A plate over the 4 reference dowels. It holds the arm at 0° with the pivot centred while D2's leaves go in and while D3's glue sets. | – |

![overview](docs/drum-flex_overview.png)

How I read the user's D3 words: "one part connected to the base, the other to the finger, both have leaf springs, combined they make a complete system that can rotate, parts can be glued". Each half carries one of the two leaves (in A-B order around the axis). Each leaf's free end has a tab that is glued into a pocket in the other half. The drum is only complete and symmetric once both halves are joined. That is the closest reading to the words I found that also prints with every leaf upright.

D1 cut through the axis. The leaves are upright walls. The cone above them is the only overhang (35° from horizontal), and the leaf tops end 0.6 below it:

![side](docs/drum-flex_side.png)

Every drum at z 5 (STL sections, top row). Below them are the FE leaf centre lines at rest and at ±25° (PLA):

![leaves](docs/drum-flex_leaves.png)

## Spec (written before the build) and measured

| Item | Spec | Measured / checked (verify log) |
|---|---|---|
| Drum axis | Build Z. Pivot at (0, 0) relative to the reference holes, as in v3. | Ring inner circle centre and hub post centre within 0.001 of (0, 0) on every STL. A / B holes within 0.0003 of v3's positions. |
| Envelope | Ring R ≤ the v5e limit round the sway axis. | R_OUT 12.0 = R_max 12.0: zero margin. The v5e frame (top z −6.2) would need replacing (below). |
| Leaf thickness | D1 / D3 0.9; D4 0.8; D2 0.6 / 0.8 / 1.0 | STL sections 0.899–0.900 / 0.799–0.800 / 0.599–0.600, 0.799–0.800, 0.999–1.000. Centre lines on the drawn path within 0.01. |
| Leaf-to-leaf gap at rest | ≥ 0.3 (prints apart) | D1/D2/D3 1.12–1.52, D4 0.86 |
| Leaves while bending (FE, 0 to ±25°, every 5°) | No contact (≥ 0.1) | Leaf-leaf min D1 0.29, D2 t 0.6 / 0.8 / 1.0 0.59 / 0.39 / 0.19, D4 0.12. Leaf-hub ≥ 0.53, leaf-ring ≥ 0.26. |
| Leaf tops under the cone | ≥ 0.6 | 0.600 (STL) |
| Stops | ±25.00°, arm legs flat on the pads | First contact of the rigid arm at ±25.00. ≥ 0.3 clear to ±23 (min 0.543). |
| Unloaded pivot shift | 0 (point-symmetric drum) | FE ≤ 2e-11 mm over ±25 |
| D2 slot | Tab 1.6 + 0.05 per side and at the end | STL: slot 1.700, tab 1.600. Ring slot floor 0.4. Hub slots open below. |
| D3 pocket | Tab 1.6 + 0.10 glue gap per side, 0.15 at the end | STL: pocket 1.800, tab 1.600. Both pockets open at the bed face (glue wicks in from below). |
| D2 / D3 assembled | No interference. Arm part goes on by pure −Z. | `inspect.interference` 0 / 0 (none unchecked). Plan check 0.000 mm². |
| Labels | Remove material | 8.6–28.8 mm³ each |
| Print | No island, no slicer warning | `islands.py` none. Slicer: no warnings (see Print plates). |

## Envelope in the finger (v5e)

`drumflex.py envelope` takes sections of the v5e exports round the sway axis (world X through y 0, z 60.5) over the leaf zone x 16.5 … 37.3:
- the flexure part GRIP-0280 fills |y| ≤ 12.0, z −13.0 … +12.66;
- the lane allows 24 wide.

So the **largest drum is R 12.0 × 20.8 long**. Every v3b drum (ring R_OUT 12.0) fits the space the flexure part takes now, at **zero margin**. It does **not** fit the finger as it is: the v5e frame GRIP-0279 top is at z −6.2 there, so a drum in the finger needs a reshaped frame under the ring (a new frame PN). In the finger, the hub would carry on along the axis into the fork block. The cone and plate here are a coupon detail that connects the hub to the v3 arm.

## Predicted values (compare your measurements with these)

FE: the 2D co-rotational beam model of `flexsway.py` (vectorised in `drumflex.py`; it reproduces XSC09 / GRIP-0280 exactly: 65.75 N·mm, 0.233 mm, 0.863 %). Each leaf is clamped at its ring and hub roots, with height varying along the leaf (10.8 at the hub, 15.3 at the ring, D2 0.4 less). E PLA 3500 MPa, PETG 2000 MPa (assumed, as in v3). Loads are the v5e cases: Fz14 = 14 N hold, Fz60 = 60 N peak (both along the arm), Fy5 = 5 N sideways, applied at the pivot while swinging ±20°.

**v3 XSC09 against the drums (PLA):**

| Coupon | Torque 10 / 20 / 25° (N·mm) | Mass at r 40 for 10 / 20° (g) | Torque 20° PETG | Strain 20 / 25° | Pivot shift unloaded ±20° (mm) | Shift under Fz14 / Fz60 / Fy5 (mm) | Strain under Fz14 | Push 1 N at slot (mm) | Twist 10 N·mm (°) | Pull 10 N along arm (mm) | Buckling push (N), sway free / held | Fits the v5e flexure envelope (R ≤ 12.0) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **XSC09** (v3, GRIP-0281) | 32.7 / 65.8 / 82.5 | 85 / 178 | 37.6 | 0.86 / 1.10 % | 0.233 | 0.22 / 0.17 / 0.24 | – | 0.039 | 0.031 | 0.005 | 24.0 / – | is the v5e flexure |
| D1 2 leaves t 0.9 | 32.7 / 69.4 / 89.6 | 85 / 188 | 39.6 | 0.91 / 1.18 % | **0** | 3.08 / 10.5 / 0.56 | 1.46 % | 2.97 | 1.42 | 2.19 | 74.5 / 244 || yes, at zero margin; needs a new frame |
| D2 leaves t 0.6 | 9.4 / 19.9 / 25.7 | 24 / 54 | 11.4 | 0.61 / 0.79 % | **0** | 9.0 / no conv. / 1.93 | 2.3 % | 10.2 | 4.87 | 7.48 | 21.4 / 70.3 || yes, at zero margin; needs a new frame |
| D2 leaves t 0.8 | 22.2 / 47.2 / 61.0 | 58 / 128 | 27.0 | 0.81 / 1.05 % | **0** (+ slot play) | 4.41 / no conv. / 0.82 | 1.6 % | 4.35 | 2.08 | 3.16 | 50.7 / 166 || yes, at zero margin; needs a new frame |
| D2 leaves t 1.0 | 43.4 / 92.2 / 119.0 | 112 / 250 | 52.7 | 1.02 / 1.32 % | **0** (+ slot play) | 2.34 / 8.54 / 0.42 | 1.4 % | 2.26 | 1.08 | 1.62 | 99.0 / 323 || yes, at zero margin; needs a new frame |
| D3 glued, t 0.9 | as D1 | as D1 | 39.6 | 0.91 / 1.18 % | **0** (if glued centred) | as D1 | 1.46 % | 2.97 | 1.42 | 2.19 | 74.5 / 244 || yes, at zero margin; needs a new frame |
| D4 clock t 0.8 | 15.8 / 32.0 / 40.2 | 41 / 87 | 18.3 | 0.43 / 0.54 % | **0** | 3.70 / 13.9 / 1.73 | 1.4 % | 7.19 | 2.08 | 3.17 | 34.5 / 77.9 || yes, at zero margin; needs a new frame |

Notes:
- Torque is the larger of the two directions: an S-spiral is stiffer when it winds up. D1 at 20° is +57.9 / −69.4. Every drum stays below the 121 N·mm brake hold up to the ±25° stop. D2 t 1.0 comes closest, with 119 N·mm at 25°, only 2 N·mm (2 %) of margin. With E 10 % above the assumed value it would exceed the hold.
- "Pivot shift unloaded" is 0 for every drum because two leaves 180° apart cancel each other's shift. With a load on the arm the pivot moves a lot, because spirals are soft radially.
- "no conv." means the 2D model found no equilibrium: the leaves give way under 60 N.
- **D2 slot play** (drawn, upper bound): the hub can move 0.10 mm and turn 2.1° before a tab touches its slot side. Vertical slots usually print 0.05–0.1 small, so the printed play is probably ~0 and the leaf a light press fit (**NEEDS PRINT TEST**). The play is kept small by:
  - one slot width for every leaf thickness (tab 1.6, slot 1.7);
  - the 0.05 end clearance;
  - the jig, which sets the arm at 0° while the leaves go in.
- The 3D numbers (push, twist, pull, buckling) come from a linear frame model at 0°. "Held" means the sway is held at 0. These loads are not the v5e MCP load cases, so compare drums with XSC09 only within this table.

### Rejected layouts (why 2 leaves)

All inside R 12, PLA, from the FE in `drumflex.py` (results JSON keys `rejected`, `rejected_curved`):

| Layout | Torque 20° (N·mm) | Strain 20° | Leaf-leaf gap at rest / worst over ±25° (mm) |
|---|---|---|---|
| 4 radial spokes t 0.9 | 688 at 1° (solver stops) | ~9 % at 10° (extrapolated) | – |
| 4 straight "tangential" leaves (3 mm off axis) t 0.9 | 15 390 | 22 % | – |
| 4 S-spirals 320° t 0.9 | 125 | 0.79 % | 0.31 / **−0.36** |
| 4 S-spirals 270° (fast radial ends) t 0.9 | 174 | 1.14 % | −0.51 / −0.85 |
| 4 S-spirals 200° t 0.9 | 614 | 3.2 % | 0.39 / −0.72 |
| 3 S-spirals 330° t 0.9 | 87 | 0.72 % | 0.67 / **−0.15** |
| 3 S-spirals 300° (fast radial ends) t 0.9 | 96 | 0.81 % | −0.35 / −0.83 |
| 3 S-spirals 240° t 0.8 | 149 | 1.58 % | 0.53 / −0.43 |
| **chosen: 2 S-spirals 300° t 0.9 (D1)** | 69 | 0.91 % | 1.22 / **+0.29** |

The 4-leaf drum at 320° would have been the better spring (radial shift under 14 N 1.2 mm instead of 3.1). But its leaves run into each other by 0.36 mm at ±25°. With stops at ±20° it would just about work. A 4-leaf coupon with ±20° stops is a possible follow-up.

## Build plan (D2 and D3) (all NEEDS PRINT TEST)

D1 and D4 are single parts. D2 and D3 assemble by pure −Z moves: the base part stays on the table and everything goes on from above.

**Directions:** ±X / ±Y / ±Z are coupon axes. +Z is the drum axis: up from the bed face to the top face (label side). +Y runs from the pivot along the arm to the load slot and scale. −Y is the base block (the part held by the clamp on the table edge). ±X runs across the coupon, with the M3 holes at ±25.7. Each picture has an axis inset seen from its own camera.

**Parts (to tell them apart; sizes measured on the STLs by `docs_drum_flex.py`):**

<!-- dims:start -->
<!-- generated by fit_coupons/tools/docs_drum_flex.py -->
| PN | Name | Size x × y × z (mm, as printed) | How to tell it |
|---|---|---|---|
| GRIP-0288 | flex-coupon-drum-2leaf | 58.0 × 77.0 × 20.8 | leaves t 0.9, ring R 12.0, label D1 DRUM |
| GRIP-0289 | flex-coupon-drum-slot-base | 58.0 × 77.0 × 20.8 | ring with 2 slots 1.70 wide, label D2 SLOT |
| GRIP-0290 | flex-coupon-drum-slot-hub | 37.0 × 60.2 × 20.8 | hub R 3.5 with 2 slots open below, arm + cone, label D2 on the arm |
| GRIP-0291 | flex-leaf-drum-t06 | 16.5 × 13.6 × 14.9 | leaf t 0.6, no notch |
| GRIP-0292 | flex-leaf-drum-t08 | 16.6 × 13.7 × 14.9 | leaf t 0.8, 1 notch (ring tab) |
| GRIP-0293 | flex-leaf-drum-t10 | 16.7 × 13.8 × 14.9 | leaf t 1.0, 2 notches (ring + hub tab) |
| GRIP-0294 | flex-coupon-drum-glue-base | 58.0 × 77.0 × 20.8 | ring + leaf A (tab at hub end), pocket 1.80, label D3 GLUE |
| GRIP-0295 | flex-coupon-drum-glue-hub | 37.0 × 60.2 × 20.8 | hub + leaf B (tab at ring end), arm + cone, label D3 on the arm |
| GRIP-0296 | flex-coupon-drum-clock | 58.0 × 77.0 × 20.8 | 2 long spiral arms t 0.8, label D4 CLOCK |
| GRIP-0297 | flex-jig-drum-dowels | 22.0 × 37.5 × 3.0 | plate with 4 holes D3.25 (over the D3 dowels) at x +-8, y 15 / -16.5, label JIG |
<!-- dims:end -->

**Test hardware** (not in the fastener BOM; the coupons have no fasteners):
- 4 × D3 × 10 dowel pins (LIB-0014), moved from coupon to coupon, as in v3.
- Digital calipers.
- Test weights from ~20 g to ~250 g (coins, nuts, a bag of water on a kitchen scale). Thread.
- A G-clamp or quick clamp, used on a table edge (user decision 2026-12-24: no vise), and a small flat scrap (wood) for its pad. For Test 4b also a 19 mm binder clip and a 1.4 kg weight.
- D3 only: thin CA glue (or 5-min epoxy). Optional: a fine wire to spread glue.

<!-- prep:start -->
<!-- generated by tools/prep.py from prep.json; edit that file -->
### Step 0: Preparation (mise en place)
Do this to the loose parts before D2 step 1, so the coupons go together without stopping to scrape a slot or press a dowel. The D3 glue joint is the last step of that coupon (nothing waits on it), so the glue is only put ready here.
**NEEDS PRINT TEST:** this step-0 procedure (tools, checks, times) is new and has not been tried on a real build of this kit yet; note what fails or is missing and fix prep.json.
**Tools:** Flush cutter and a deburring knife: brims, supports, strings, bed-edge lips; Sharp knife: tight slots; Small vice or a flat tool: press fits (push straight); 4 (or 8) × dowel Ø3 × 10 (LIB-0014) (base/README.md In stock: yes); Digital calipers: checks; The sorting sheet printed at 100 %: laying the parts out.
#### GRIP-0288 flex-coupon-drum-2leaf ×1
- [ ] **Clean up:** brim off; deburr the bed edges of the blocks. Leaves and spiral arms: brim off with a knife only, no filing (a nick changes the spring). Tool: flush cutter, deburring knife. Check: the leaves are whole and straight; the part lies flat.
#### GRIP-0289 flex-coupon-drum-slot-base ×1
- [ ] **Clean up:** brim off; deburr the bed edges of the blocks. Leaves and spiral arms: brim off with a knife only, no filing (a nick changes the spring). Tool: flush cutter, deburring knife. Check: the leaves are whole and straight; the part lies flat.
- [ ] **Test-fit:** a t 0.8 leaf (GRIP-0292) tab into each slot, then out. If a tab is too tight, scrape the slot with a knife; never file the tab. Tool: knife. Check: the tab slides down to the 0.4 slot floor by hand.
#### GRIP-0290 flex-coupon-drum-slot-hub ×1
- [ ] **Clean up:** brim off; deburr the bed edges of the blocks. Leaves and spiral arms: brim off with a knife only, no filing (a nick changes the spring). Tool: flush cutter, deburring knife. Check: the leaves are whole and straight; the part lies flat.
- [ ] **Test-fit:** a t 0.8 leaf (GRIP-0292) tab into each slot, then out. If a tab is too tight, scrape the slot with a knife; never file the tab. Tool: knife. Check: the tab slides down to the 0.4 slot floor by hand.
- [ ] **Pre-press:** the reference dowels (LIB-0014, Ø3 × 10) into A1, A2 (arm part) and B1, B2 (base part GRIP-0289) from the top, 4 mm proud. With only 4 dowels: press them into the coupon you build first and move them over for the second. Tool: small vice or flat tool. Check: no dowel wobbles; 4 mm proud.
#### GRIP-0291 flex-leaf-drum-t06 ×2
- [ ] **Clean up:** brim off; deburr the bed edges of the blocks. Leaves and spiral arms: brim off with a knife only, no filing (a nick changes the spring). Tool: flush cutter, deburring knife. Check: the leaves are whole and straight; the part lies flat.
#### GRIP-0292 flex-leaf-drum-t08 ×2
- [ ] **Clean up:** brim off; deburr the bed edges of the blocks. Leaves and spiral arms: brim off with a knife only, no filing (a nick changes the spring). Tool: flush cutter, deburring knife. Check: the leaves are whole and straight; the part lies flat.
#### GRIP-0293 flex-leaf-drum-t10 ×2
- [ ] **Clean up:** brim off; deburr the bed edges of the blocks. Leaves and spiral arms: brim off with a knife only, no filing (a nick changes the spring). Tool: flush cutter, deburring knife. Check: the leaves are whole and straight; the part lies flat.
#### GRIP-0294 flex-coupon-drum-glue-base ×1
- [ ] **Clean up:** brim off; deburr the bed edges of the blocks. Leaves and spiral arms: brim off with a knife only, no filing (a nick changes the spring). Tool: flush cutter, deburring knife. Check: the leaves are whole and straight; the part lies flat.
- [ ] **Test-fit:** D3 halves dry: the finger half GRIP-0295 lowered over the base half (leaf B's tab into the ring pocket, the hub pocket over leaf A's tab), then lifted off. Tool: fingers. Check: it sits on the table with the arm at 0°; gaps visible all round the tabs.
#### GRIP-0295 flex-coupon-drum-glue-hub ×1
- [ ] **Clean up:** brim off; deburr the bed edges of the blocks. Leaves and spiral arms: brim off with a knife only, no filing (a nick changes the spring). Tool: flush cutter, deburring knife. Check: the leaves are whole and straight; the part lies flat.
#### GRIP-0296 flex-coupon-drum-clock ×1
- [ ] **Clean up:** brim off; deburr the bed edges of the blocks. Leaves and spiral arms: brim off with a knife only, no filing (a nick changes the spring). Tool: flush cutter, deburring knife. Check: the leaves are whole and straight; the part lies flat.
#### GRIP-0297 flex-jig-drum-dowels ×1
- [ ] **Clean up:** brim off; deburr the bed edges of the blocks. Leaves and spiral arms: brim off with a knife only, no filing (a nick changes the spring). Tool: flush cutter, deburring knife. Check: the leaves are whole and straight; the part lies flat.
- [ ] **Test-fit:** the jig's four Ø3.25 holes over the dowels. Tool: fingers. Check: a slip fit: it drops over the dowels and lifts off by hand.
#### Glue for D3 step 2
- [ ] **Pre-glue:** put thin CA (or 5-min epoxy), masking tape and the G-clamp (or quick clamp) for the table edge ready; D3 step 2 wicks the glue in with the jig taped on and the coupon clamped on its side. Tool: thin CA glue (not in the base/README.md stock list). Check: a drop wicks into a scrap gap.
#### Lay out
- [ ] **Lay out:** Lay every part on its outline on the sorting sheet ([PDF](docs/GRIP-9034_assy-drum-flex-coupons_sort-sheet_A4.pdf), print at 100 %), the prepared ones with their checks done. Check: no outline is left empty.
![Step 0: the parts laid out, the ones with preparation work coloured and named](docs/build/step0_prep.png)
<!-- prep:end -->

**D2 step 1: leaves into the ring.** Put the base part GRIP-0289 on the table, bed face down.
1. Slide the two t 0.8 leaves (GRIP-0292) down into the ring slots (−Z), ring tab first, until they rest on the 0.4 slot floor.
2. Thickness mark on the ring tab: t 0.6 has no notch; t 0.8 has a notch at the outer end of the ring tab; t 1.0 has that notch and another at the hub tab.
3. The two leaves are the same part. The second one goes in turned 180° about the axis.

The slots were test-fitted with a leaf in step 0 (prepared in step 0): a tab should slide down by hand.

![D2 step 1](docs/d2_step1_leaves.png)

**D2 step 2: arm part on.** Lower the arm part GRIP-0290 from above (−Z). Turn it until its two hub slots (open at the bottom) line up with the two hub tabs, then push it down until it sits on the table. The arm block and the base do not touch at 0°.

![D2 step 2](docs/d2_step2_hub.png)

**D2 step 3: jig.** The 4 dowels are in A1, A2, B1 and B2 (prepared in step 0). Put the jig GRIP-0297 over them (−Z). Its holes (Ø3.25) slip over the dowels and hold the arm at 0° with the pivot centred. Take the jig off before testing. To swap the leaves: lift off the arm part, pull the leaves up, put in the next set.

![D2 step 3](docs/d2_step3_jig.png)

**D3 step 1: join the halves (dry).** (Alternative to the thin CA of step 2: a drop of 5-min epoxy in each pocket now, before the halves go together (prepared in step 0: epoxy put ready with the CA). Messier, but a fuller joint.) Put the base half GRIP-0294 on the table. Lower the finger half GRIP-0295 from above (−Z):
- leaf B's tab (ring end) goes down into the through pocket in the ring;
- the hub's pocket (open at the bottom) goes down over leaf A's tab (hub end).

The finger half sits on the table. Gaps are 0.1 per side and 0.15 at the end, which leaves room for the glue (prepared in step 0: the same dry fit was checked there, and the glue put ready).

![D3 step 1](docs/d3_step1_glue.png)

**D3 step 2: locate, then glue** (prepared in step 0: dowels, jig, tape and CA ready).
1. Dowels in A1, A2, B1, B2 (prepared in step 0, or moved over from D2), then the jig over them. This sets the pivot and the 0° angle; the glue gap does not.
2. Tie the jig to the coupon so it cannot slip off: one strip of masking tape over the jig onto the arm block, and one onto the base block. The jig holes are a slip fit over the dowels.
3. Clamp the coupon on its side on a table edge, as for the tests (user decision 2026-12-24: no vise; the picture still shows the coupon top face up: re-render planned): one rail face (x = ±29, z 0 … 5) flat on the table, the G-clamp's pad on the upper rail face over the low base plate only (y −24 … −11, `flexhinge.BASE_Y0 / LOW_Y`), with a flat scrap under the pad. The bed face and the taped jig now face sideways; nothing rests on the jig, and the jig holds the finger half at 0° with the pivot centred.
4. Put one small drop of thin CA (prepared in step 0) at each pocket opening on the bed face (both pockets are open there) and let it wick in. One drop only: more runs on through the pocket toward the top face and the jig.
5. Leave it clamped with the jig on until the glue has set (CA ~1 min, epoxy ~15 min) (prepared in step 0: the glue put ready; the join itself is made in this step).
6. Check that no glue has run onto a leaf (a glued leaf face changes the spring), that the jig lifts off the dowels and that the arm swings once the jig is off. **USER CHECK:** where thin CA goes in the 0.1 gaps is not measured.
7. **Wait 1 h (CA) or 24 h (epoxy) before any test** (prepared in step 0: the glue; this is only the wait): the set times above only hold the parts; the tests load the tabs.

![D3 step 2](docs/d3_step2_jig.png)

## Test procedure (all NEEDS PRINT TEST)

As [v3's test procedure](../v3_flex-hinges/README.md#build-plan-and-test-procedure-all-needs-print-test) (same body:
load slot r 40, pointer tip r 47, lever end r 44, `flexhinge.py`): dowels, weights at r 40 for 10° / 20°, return to
zero, pivot shift with calipers (`python3 fit_coupons/tools/flexhinge.py shift readings.json`; the holes are in the same
places), side stiffness by hand, and optional cycles to failure. Each **Test N** paragraph below is also a step of the
3D manual and the print page.

**Test 1. Clamp on the table edge.** As v3 Step 2 (user decision 2026-12-24; no vise): the coupon on its side, one rail
face (x = ±29, z 0 … 5) flat on the table, the table edge under the drum (about y 0), the G-clamp's pad on the upper
rail face over the low base plate only (y −24 … −11, 13 × 5 mm) with a flat scrap under it; the reference dowels (top
face) point sideways, away from the pad. **USER CHECK:** the pad area is small: check that the coupon does not tilt
on its 5 mm strip. **D2:** its arm part and leaves only slip in from above (−Z) and nothing holds them along the axis:
put one strip of masking tape across the hub and the ring on the top face before turning it on its side, and skip
v3's push along the hinge axis on D2. **D3:** only after the 1 h (CA) / 24 h (epoxy) wait of D3 step 2 (prepared in step 0).

**Test 4b. Pivot shift under load.** The model's Fz14 is 14 N along the arm toward the base. **Warning:** the drums'
buckling load with the angle free is not computed (UNVERIFIED; v3c's R2 buckles at 7.7 N, v3d's XSC at 24 N), so clip
the angle as in v3c / v3d: stand the coupon on its base front face (y −24: 58 × 20.8 mm outline; the full-height flat part is 44 mm wide, the rest are the 5 mm side pieces) on the table, arm
pointing straight up, no clamp needed; pinch a 19 mm binder clip over the pointer tip and the scale arc at the 0° tick
(both z 0 … 5). Stand 1.4 kg on the lever end and steady it sideways by hand without lifting. Read the 4 caliper
distances. Predicted (pure 14 N, no clip force): D1 3.1 mm, D4 3.7 mm, XSC09 0.22 mm. Only do this on a spare: D1
strains to ~1.5 % under that load. **NEEDS PRINT TEST** (the clip's slip and its force are not modelled for the
drums).

**Test 5b. D2 leaf sets.** Run v3 Step 2 with each leaf set (t 0.6 / 0.8 / 1.0) and in both materials (PLA set, PETG
set). Torque should scale with t³ × E: about 20 / 47 / 92 N·mm at 20° in PLA, ×0.57 in PETG.

**Test 5c. D2 play.** With the arm free, rock it by hand and look for a dead band at 0°. The model says up to ±1° with
the drawn 0.05 play; most likely 0 as printed.

**Test 5d. D3 joint.** (prepared in step 0: glue put ready; joined in D3 step 2) Wait 1 h (CA) / 24 h (epoxy) after
D3 step 2 before this test. Then hold 25° for 60 s and check that no tab has come loose (it would click and lose
torque).

## Results (fill in)

| Coupon | Material | t measured (mm) | θ0 (°) | m for 10° (g) | m for 20° (g) | Torque 10° / 20° (N·mm) | Set after 60 s at 20° (°) | Shift unloaded 20° (mm) | Shift under 14 N (mm) | Play / dead band (°) | Side / twist feel | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D1 | | | | | | | | | | | | |
| D2 t 0.6 | | | | | | | | | | | | |
| D2 t 0.8 | | | | | | | | | | | | |
| D2 t 1.0 | | | | | | | | | | | | |
| D2 t 0.6 PETG set | | | | | | | | | | | | |
| D2 t 0.8 PETG set | | | | | | | | | | | | |
| D2 t 1.0 PETG set | | | | | | | | | | | | |
| D3 | | | | | | | | | | | | |
| D4 | | | | | | | | | | | | |
| XSC09 (v3, for reference) | | | | | | | | | | | | |

## Print plates

- **PLA** (the coupon bodies, as the brief said): `exports/plates/GRIP-9034_assy-drum-flex-coupons_pla_plate1-pla_X1.3mf` (+ `.png`). 13 parts (D1, D2 base and arm part, 3 leaf sets of 2, D3 halves, D4, jig), Bambu PLA Basic, Textured PEI, X2D. The slicer estimates **~91 g, ~204 min**, with **0 slicer warnings**.
- **PETG**: `exports/plates/GRIP-9034_assy-drum-flex-coupons_plate1-petg_X1.3mf` (+ `.png`). The same 13 parts, Bambu PETG HF, **~89 g, ~207 min**, **0 slicer warnings**. Print this one for the **PETG leaf set** (GRIP-0291 / 0292 / 0293). The PETG bodies are optional, for comparison with v3's PETG coupons.
- How they are made:
  1. `tools/plates.py` packs and slices both plates. The PETG plate is the default (PARTS.md material "PLA/PETG"); the PLA plate uses `--tag pla --material PLA`.
  2. `fit_coupons/tools/plate_settings_drum.py` then repacks them with 4 mm extra room round each of the 6 loose leaves and gives those leaves a per-object brim (`outer_and_inner`, 3 mm). Bambu Studio's CLI slices both projects again as the check, and the script confirms the keys are in the written project.
- Slicer output (grams, minutes, warnings, both steps): [docs/plates_slice.log](docs/plates_slice.log). Final lines:
  - `…plate1-petg_X1.3mf: 13 parts, PETG; brim {'brim_type': 'outer_and_inner', 'brim_width': '3', 'brim_object_gap': '0'} on 6 leaves (keys checked in the project); leaf footprint box to nearest part 8.0 mm (brim 3); sliced ~89 g, ~207 min; slicer warnings: 0`
  - `…pla_plate1-pla_X1.3mf: … sliced ~91 g, ~204 min; slicer warnings: 0`
- Every part lies as built (`print_orient.json`: −Z down). The drum axis is build Z. The jig lies on its underside. The loose leaves stand on their bottom edge, so they also bend within their layers.

![PLA plate](exports/plates/GRIP-9034_assy-drum-flex-coupons_pla_plate1-pla_X1.png)

Print notes (**NEEDS PRINT TEST**):
- The cone over the leaves overhangs 35° from horizontal (55° from vertical). The slicer adds no support and gives no warning. If it droops more than ~0.5 it can touch a leaf top (0.6 gap measured vertically, ~0.49 square to the cone). Look at the D1 underside first.
- The loose leaves are free-standing curved walls 14.9 tall and 0.6–1.0 thick. Each gets a per-object brim (inner + outer, 3 mm) and 4 mm extra plate room from `fit_coupons/tools/plate_settings_drum.py`, which runs after `tools/plates.py` (plates.py alone gives them neither). Re-running `plates.py` or `build.sh` removes the brims: run the settings script again after it. Whether 3 mm is enough to keep a 0.6 leaf from wobbling is **NEEDS PRINT TEST**.
- t 0.9 is 2 × 0.45 perimeters. For 0.6 / 0.8 / 1.0 the slicer varies the line width: check the preview for gap fill in the leaves.
- Elephant foot on the first layer thickens the leaf root at the bed (and the D2 tabs). If a D2 tab will not go in, scrape its bottom edge.
- The dowel holes are Ø3.1 press, as in v3. The jig holes are Ø3.25 slip.

## Print list

<!-- printlist:start -->
<!-- generated by tools/printlist.py; do not edit by hand -->
**13 prints from 10 STL files.** Quantities counted from the assembly `cad/GRIP-9034_assy-drum-flex-coupons.json` (purchased parts left out). The `.3mf` and `.step` of each part are next to the STL.

| Qty | File (`exports/`) | Part | Material |
|---|---|---|---|
| 1 | `GRIP-0288_flex-coupon-drum-2leaf_X1.stl` | COUPON, DRUM FLEXURE D1, ONE PIECE: HUB + 2 S-SPIRAL LEAVES (T 0.9, WRAP 300 DEG) + RING R 12, CONE TO THE ARM, BODY AS GRIP-0281 | PLA/PETG, FDM |
| 1 | `GRIP-0289_flex-coupon-drum-slot-base_X1.stl` | COUPON, DRUM FLEXURE D2, BASE PART: GRIP-0281 BASE + RING R 12 WITH 2 LEAF SLOTS | PLA/PETG, FDM |
| 1 | `GRIP-0290_flex-coupon-drum-slot-hub_X1.stl` | COUPON, DRUM FLEXURE D2, ARM PART: GRIP-0281 ARM + CONE + HUB WITH 2 LEAF SLOTS | PLA/PETG, FDM |
| 2 | `GRIP-0291_flex-leaf-drum-t06_X1.stl` | LEAF, DRUM FLEXURE D2, S-SPIRAL T 0.6, TABS 1.6 BOTH ENDS, LOOSE | PLA/PETG, FDM |
| 2 | `GRIP-0292_flex-leaf-drum-t08_X1.stl` | LEAF, DRUM FLEXURE D2, AS GRIP-0291 WITH T 0.8 | PLA/PETG, FDM |
| 2 | `GRIP-0293_flex-leaf-drum-t10_X1.stl` | LEAF, DRUM FLEXURE D2, AS GRIP-0291 WITH T 1.0 | PLA/PETG, FDM |
| 1 | `GRIP-0294_flex-coupon-drum-glue-base_X1.stl` | COUPON, DRUM FLEXURE D3 SPLIT, BASE HALF: GRIP-0281 BASE + RING + LEAF A T 0.9 WITH GLUE TAB + GLUE POCKET FOR LEAF B | PLA/PETG, FDM |
| 1 | `GRIP-0295_flex-coupon-drum-glue-hub_X1.stl` | COUPON, DRUM FLEXURE D3 SPLIT, FINGER HALF: GRIP-0281 ARM + CONE + HUB + LEAF B T 0.9 WITH GLUE TAB + GLUE POCKET FOR LEAF A | PLA/PETG, FDM |
| 1 | `GRIP-0296_flex-coupon-drum-clock_X1.stl` | COUPON, DRUM FLEXURE D4, ONE PIECE CLOCK SPRING: HUB + 2 S-SPIRAL ARMS (T 0.8, WRAP 380 DEG) + RING R 12, BODY AS GRIP-0281 | PLA/PETG, FDM |
| 1 | `GRIP-0297_flex-jig-drum-dowels_X1.stl` | JIG, DRUM COUPONS D2 / D3: PLATE OVER THE 4 D3 REFERENCE DOWELS, HOLDS ARM AT 0 DEG WHILE LEAVES GO IN OR GLUE SETS | PLA/PETG, FDM |
<!-- printlist:end -->

## Fastener BOM

<!-- fasteners:start -->
<!-- generated by tools/printlist.py from fasteners.json; edit that file -->
No fasteners: the coupons are printed parts (D3 glued with CA or 5-min epoxy). The test hardware (4 D3 x 10 dowels for the pivot-shift readings and the jig, test weights, a G-clamp or quick clamp for the table edge) is listed in the README under Test hardware.

<!-- fasteners:end -->

## Sorting sheet

[docs/GRIP-9034_assy-drum-flex-coupons_sort-sheet_A4.pdf](docs/GRIP-9034_assy-drum-flex-coupons_sort-sheet_A4.pdf)

[![sort sheet p1](docs/GRIP-9034_assy-drum-flex-coupons_sort-sheet_A4_p1.png)](docs/GRIP-9034_assy-drum-flex-coupons_sort-sheet_A4.pdf)

![assembly](docs/drum-flex_iso.png)

## Checks

`python3 fit_coupons/tools/verify_drum_flex.py` writes [cad/drum-flex-coupons.verify.log](cad/drum-flex-coupons.verify.log). It checks:
- **the model:** FE = flexsway on XSC09; envelope; zero unloaded shift; FE-deformed leaf gaps every 5° to ±25; drawn leaf gaps; stops at ±25.00; ≥ 0.3 clear to ±23; legs on pads;
- v3's outlines are reused;
- the script is regenerated identically, with metadata and exports;
- **the build:**
  - one closed body after each of 226 features;
  - every hole / lead-in / slot / tick removes its analytic volume, and every D2 slot / D3 pocket removes (outline ∩ material) × height;
  - labels remove material;
  - holes from the face topology;
- **the STLs:** leaf thickness and centre line, leaf tops under the cone, pivot and reference holes, slot / pocket / tab widths;
- **the assembly:** tabs in slots with the drawn clearances, Z insertion, `inspect.interference`;
- **print:** islands, print_orient, fasteners, the per-object leaf brims in both plate projects, and `printlist --check`.

Results (2026-12-18):
- the verifier: **114/114 PASS**;
- `python3 tools/printlist.py --check`: ok;
- `python3 tools/audit.py -q fit_coupons/v3b_drum-flex --geometry`: 0 FAIL.

The audit keeps 3 WARN, "slender feature", ratio 9–12, on the loose leaves GRIP-0291 / 0292 / 0293. Its voxel check (0.25 grid) sees a 0.6–1.0 wall as a small area. The real leaf section is t × 36 mm (22–36 mm²), and it is curved into a spiral, which braces it. Kept on purpose: the leaves stand upright so they bend within their layers. If one wobbles while printing, add a brim (print notes).

v3 was re-checked after this work:
- its generator writes the same script (byte-identical);
- its verifier still gives 108/108 PASS, with an identical log (the log file was put back with its old date);
- `flexhinge.py`, `gen_flex_hinges.py` and `verify_flex_hinges.py` were not edited.

## Assumptions (mine, not user decisions)

- **2 leaves per drum, not "3 or 4".** The user chose "One-piece tangential drum"; "hub + 3 or 4 leaves" was the coordinator's brief, not the user's words. Reason: the FE shows 3 and 4 leaves colliding inside R 12 (table above). D2 and D3 use the same 2-leaf layout so all four compare.
- **"Leaves in the direction of rotation" built as S-spirals** with radial ends: they wrap round the axis in the direction of rotation. Straight leaves do not work at this size (table above).
- **D2 leaves are printed standing (upright curved walls), not flat as the brief said.** A flat-printed leaf can only be straight, and straight leaves fail here. Standing, they bend within their layers like the fixed leaves.
- D3 reading: see "How I read the user's D3 words" above.
- The ring is R 12 (the largest that fits the v5e envelope), the hub R 3.5, and the leaves run from r 9.9 to 3.5. The leaf height is set by the cone (10.8 at the hub to 15.3 at the ring), so torque and stiffness are lower than a full 20.8-high drum would give. Strain is not affected.
- Stops at ±25° with rigid pads, because the unloaded pivot shift is zero.
- D2 fits: slot = tab + 0.05 per side and at the end. D3 glue gap 0.10 per side, 0.15 at the end. Jig holes Ø3.25. Leaf marks: notches.
- The coupons have no hole for the 14 N load. Step 4b hangs it from the lever.
- Print quantities: one of each coupon. D2 leaves: one pair per thickness per plate. The PLA plate gives the PLA leaf set and the PETG plate the PETG set.
- E, strain limits and loads are `flexsway.py`'s values, as in v3.

## Not checked

- Nothing has been printed. **NEEDS PRINT TEST:**
  - leaf thickness as printed;
  - cone overhang quality and the 0.6 gap above the leaves;
  - D2 slot fit and play;
  - D3 glue joint strength and glue creep onto the leaves;
  - the jig fit;
  - the dowel press fit;
  - stop contact.
- The FE takes the slot, glue and printed joints as rigid clamps at R 9.9 and R 3.5. A real slot adds play (estimated above, not modelled), and a glue joint may add compliance.
- The loaded-shift and buckling numbers are from 2D / linear 3D models. "no conv." cases were not followed further.
- Leaf height varies along the leaf (cone). The FE uses a height per element, but the 3D model uses the mean height.
- Creep, fatigue and the strength of the glue joints are not modelled.
- The finger version (a drum in a new v5e frame) is not designed. Only the envelope was checked.
