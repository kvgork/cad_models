# desk_display v2b: bezel fit kit (DESK-9003)

Four test bezels for the desk display v2 ([v2_lens-fit](../v2_lens-fit/README.md), DESK-9002). v2 itself is left as it was.

**Why.** The user reported on 2026-12-25 that the printed v2 bezel DESK-0004 X1 is too tight: the screen "can only go in for a bit but not fully". It "stops near the front", and the user added: "The lcd is more droplet shaped and not fully round". The user then saved Waveshare's dimension drawing ([docs/RP2350-Touch-LCD-1.28_dimensions_waveshare.png](docs/RP2350-Touch-LCD-1.28_dimensions_waveshare.png), from the Waveshare wiki page "RP2350-Touch-LCD-1.28", Dimensions) and said the opening "should be for the usb cable".

![Waveshare dimension drawing of the RP2350-Touch-LCD-1.28 (saved by the user)](docs/RP2350-Touch-LCD-1.28_dimensions_waveshare.png)

**Cause: the PCB's USB tab, the "droplet".** Per the Waveshare drawing the tab is wider than in the vendor STEP that v2 was checked against (LIB-0031):

| Tab (puck frame: centre = display centre, tab toward −Y) | Waveshare drawing | LIB-0031 STEP (body_topology) |
|---|---|---|
| PCB radius | R18.75 | 18.76 (90-facet polygon) |
| Tab bottom below the centre | 39.49 − 18.75 = **20.74** | 20.605 |
| Where the sides leave the circle | \|x\| **12.64** (25.28 across, 7.48 above the bottom) | \|x\| 11.93 |
| Sides | straight, into **R2.00** bottom corners | 45°, small rounds into the flat |
| Half-width at y −17 | **~10.4** | 9.4 |
| Bottom flat | ~11.5 … 13.5 (read from the photo only) | \|x\| ≤ 5.1 (+ rounds to 6.2) |

At y −17 the v2 bore leaves \|x\| 9.56, and the v2 USB notch is \|x\| ≤ 9.0. So the drawing tab corners hit the bezel wall just behind the glass, at PCB depth (z −3.8 … −5.8). The v2 bezel has that material over its full depth, from the back face on, so in the model the tab corners already hit at the back face (lens about 8 mm short of its seat). The user felt it stop "near the front": if the real board goes in most of the way, the tab is not the whole story, and the rib variants here test the rest. Check before printing: calipers on the board tab (width where it leaves the circle, bottom flat) and witness marks at the tab corners in the failed bezel. Measured in the verifier: the drawing board overlaps the DESK-0004 geometry by **4.98 mm³** (INFO line in the log). The v2 verify passed (bezel to PCB 0.198) only because it used the narrower STEP tab. **The v2 bezel DESK-0004 X1 cannot take the real board.**

**What this kit is.** The 4 bezels are real DESK-0004 copies: same Ø46 shell, front chamfer, lip, window and chamfer, FPC notch, USB and tab notches, snap groove, release holes, and the full 11.78 depth to the puck back. So the wall stiffness and the 9.5 mm slide from the back are the same as in the real bezel. `gen_v2b.py` calls `gen_v2.bezel()` itself; gen_v2.py is not changed. Three things are added to or changed from DESK-0004:
- a **tab pocket** for the USB tab: the drawing tab and the STEP tab merged (convex hull), each uncertain value taken on the wide side, plus 0.3 clearance. It runs from the lens back plane (z −2.25) to the back face and merges with the USB notch. It is the same in all 4 bezels.
- the **crush-rib depth**, the only thing that differs between the 4: **+0.05** (= DESK-0004, control) / **0** / **−0.05** / **−0.10**. Negative means the rib tips stand clear of the nominal Ø38.51 lens. The bore stays Ø39.01.
- a **label** debossed 0.6 into a flat facet on the outer side wall at 315°: `+05`, `0`, `-05`, `-10`, 4 mm bold. It is not on the back rim because only a 2 mm band there is solid behind the snap groove, too small for 4 mm text. The first build debossed straight into the round wall: the text ends ran out to almost zero depth and `tools/islands.py` found 1-cell islands, so the label now sits on a flat facet.

| Part | Rib crush | Rib tips across | Label |
|---|---|---|---|
| DESK-0009 fit-bezel-tab-rib-p05 | +0.05 into the lens (as DESK-0004) | Ø38.41 | `+05` |
| DESK-0010 fit-bezel-tab-rib-0 | 0 (tips on the lens) | Ø38.51 | `0` |
| DESK-0011 fit-bezel-tab-rib-m05 | −0.05 (clear) | Ø38.61 | `-05` |
| DESK-0012 fit-bezel-tab-rib-m10 | −0.10 (clear) | Ø38.71 | `-10` |

Hypotheses from before the cause was found, still worth testing with the ribs: the 1.6 mm wall of the old coupon (DESK-0007) gave way where the 3.5 mm bezel wall does not, and on this printer 0.05 interference was already too tight on small press fits. With the tab out of the way, the rib series shows whether the ribs alone are still too tight.

## Spec (written before the build) and measured

Numbers from `cad/DESK-9003.verify.log` (**48/48 PASS**) and `eval`.

| Item | Spec | Measured / built |
|---|---|---|
| Copies of DESK-0004 | same geometry apart from the tab pocket, the ribs and the label | DESK-0009 without its pocket and label: V 4159.5235 mm³ = DESK-0004 in DESK-9002 4159.5235. With no ribs, no pocket and no label all 4 are 4157.5323 mm³ |
| Envelope | = DESK-0004: 46.0 × 46.0 × 11.78 | 46.000 × 46.000 × 11.780, each of the 4 |
| Bore | Ø39.01 | cylinder r 19.505 on the axis (body_topology), all 4 |
| Rib tips | r = 19.255 − crush | 19.205 / 19.255 / 19.305 / 19.355 (body_topology, 6 ribs each at 0/40/140/180/220/320°) |
| Ribs present | volume per rib = analytic | 0.3319 / 0.2537 / 0.1822 / 0.1186 mm³ vs 0.3318 / 0.2537 / 0.1822 / 0.1186 |
| Lens vs ribs | +0.05: overlap; others: gap = −crush + 0.01 on a Ø38.49 probe | +0.05: 0.0914 mm³ (formula 0.0914); 0 / −0.05 / −0.10: 0.01 / 0.06 / 0.11 |
| Board per Waveshare drawing | ≥ 0.25 to every bezel, over the 3 panel-stack cases (z −5.825 … −3.825) | **0.300** to all 4, 0 unchecked pairs (the board drawn as an R18.76 disc plus the tab envelope) |
| Tab pocket | drawing ∪ STEP tab + 0.3, from z −2.25 to the back | removes 87.272 mm³ in each bezel; the STEP tab lies inside the envelope |
| Ribs vs pocket | ribs clear of the pocket (the 220° / 320° ribs are nearest) | nearest rib (320°) 1.093 / 1.123 / 1.153 / 1.185 mm from the pocket outline |
| Wall outside the pocket | ≥ 0.84 (2 × 0.42 Bambu wall lines) | min 0.865 at (−7.30, −20.90): only the 1.2 high strip z −3.445 … −2.25 in front of the USB notch; elsewhere the pocket stays inside the bore or leaves ≥ 1.9 |
| Label | cuts material, wall ≥ 1.35 | 70–76 mm³ per label (facet + text); floor r 21.6 leaves 2.095 to the bore; text z −7.5 … −3.5, clear of the groove and the front chamfer |
| Islands (front face down) | none | 0 on all 4 STLs (`tools/islands.py`, see the log) |
| Plate | no slicer warnings | PLA ~15 g / ~39 min; PETG ~15 g / ~40 min; no warnings ([docs/plates_slice.log](docs/plates_slice.log)) |

## Print

- Print all 4 in the **same material as the DESK-0004 X1 bezel that failed**, so the rib result carries over:
  - PLA: `exports/plates/DESK-9003_assy-bezel-fit-kit_pla_plate1-pla_X1.3mf` (~15 g, ~39 min)
  - PETG: `exports/plates/DESK-9003_assy-bezel-fit-kit_plate1-petg_X1.3mf` (~15 g, ~40 min)
  - X2D, Textured PEI, 0.20 mm Standard; neither plate gave a slicer warning.
- Front face down (`print_orient.json`), like DESK-0004. No supports.
- Sorting sheet: [docs/DESK-9003_assy-bezel-fit-kit_sort-sheet_A4.pdf](docs/DESK-9003_assy-bezel-fit-kit_sort-sheet_A4.pdf) (1 page).

## Print list

<!-- printlist:start -->
<!-- generated by tools/printlist.py; do not edit by hand -->
**4 prints from 4 STL files.** Quantities counted from the assembly `cad/DESK-9003_assy-bezel-fit-kit.json` (purchased parts left out). The `.3mf` and `.step` of each part are next to the STL.

| Qty | File (`exports/`) | Part | Material |
|---|---|---|---|
| 1 | `DESK-0009_fit-bezel-tab-rib-p05_X1.stl` | BEZEL, FIT TEST, DESK-0004 COPY + PCB USB TAB POCKET (WAVESHARE DRAWING), CRUSH RIB +0.05 (CONTROL), LABEL +05 | PLA or PETG, FDM |
| 1 | `DESK-0010_fit-bezel-tab-rib-0_X1.stl` | BEZEL, FIT TEST, DESK-0004 COPY + PCB USB TAB POCKET (WAVESHARE DRAWING), CRUSH RIB 0.00, LABEL 0 | PLA or PETG, FDM |
| 1 | `DESK-0011_fit-bezel-tab-rib-m05_X1.stl` | BEZEL, FIT TEST, DESK-0004 COPY + PCB USB TAB POCKET (WAVESHARE DRAWING), CRUSH RIB -0.05 (TIPS CLEAR), LABEL -05 | PLA or PETG, FDM |
| 1 | `DESK-0012_fit-bezel-tab-rib-m10_X1.stl` | BEZEL, FIT TEST, DESK-0004 COPY + PCB USB TAB POCKET (WAVESHARE DRAWING), CRUSH RIB -0.10 (TIPS CLEAR), LABEL -10 | PLA or PETG, FDM |
<!-- printlist:end -->

## Fastener BOM

<!-- fasteners:start -->
<!-- generated by tools/printlist.py from fasteners.json; edit that file -->
No fasteners: fit-test bezels only; the test uses the real board (LIB-0031 with its touch lens) and nothing else.

<!-- fasteners:end -->

## Build plan

Nothing is assembled: the kit is 4 loose bezels and the board. Step 0 gets them ready; the tests follow in "Test procedure". Sorting sheet (1 page, print at 100 %):

[![sort sheet p1](docs/DESK-9003_assy-bezel-fit-kit_sort-sheet_A4_p1.png)](docs/DESK-9003_assy-bezel-fit-kit_sort-sheet_A4.pdf)

<!-- prep:start -->
<!-- generated by tools/prep.py from prep.json; edit that file -->
### Step 0: Preparation (mise en place)
These 4 bezels are the test: pushing the board in (Test 1 to Test 4 below) is the fit test, not preparation. Step 0 only cleans them up the same way and records the printed rib sizes. Print all 4 in the SAME material as the DESK-0004 X1 bezel that failed, on the matching plate (PLA plate or PETG plate).
**NEEDS PRINT TEST:** this step-0 procedure (tools, checks, times) is new and has not been tried on a real build of this kit yet; note what fails or is missing and fix prep.json.
**Tools:** Flush cutter and a sharp deburring knife: brims, first-layer lips; Digital calipers: rib-tip diameters; The real board (RP2350-Touch-LCD-1.28 with its glass) (not in the base/README.md stock list (bought for this build)): the tests; The sorting sheet printed at 100 % (1 page) and a pen: laying out the bezels and writing the results.
#### DESK-0012 fit-bezel-tab-rib-m10 ×1
- [ ] **Clean up:** brim off; deburr ONLY the outer bed edge and the inner edge of the lip's window on the front (bed) face (elephant foot, ~0.2, would hold the glass high). Do not file, scrape or trim the bore, the 6 crush ribs or the tab pocket: they are what this kit measures. Clean up all 4 the same way (and the same way the failed DESK-0004 was). Tool: flush cutter, deburring knife. Check: the label -10 on the side facet is readable; the bezel lies flat on its front face.
- [ ] **Check:** across two opposite rib tips (0°/180°, 40°/220°, 140°/320°; write the 3 readings on the sort sheet). Tool: calipers. Check: about Ø38.71 as drawn (printed ribs often come out a little proud); the tab pocket at the USB side is open from the back face down to about 2.3 mm above the front face.
#### DESK-0011 fit-bezel-tab-rib-m05 ×1
- [ ] **Clean up:** brim off; deburr ONLY the outer bed edge and the inner edge of the lip's window on the front (bed) face (elephant foot, ~0.2, would hold the glass high). Do not file, scrape or trim the bore, the 6 crush ribs or the tab pocket: they are what this kit measures. Clean up all 4 the same way (and the same way the failed DESK-0004 was). Tool: flush cutter, deburring knife. Check: the label -05 on the side facet is readable; the bezel lies flat on its front face.
- [ ] **Check:** across two opposite rib tips (0°/180°, 40°/220°, 140°/320°; write the 3 readings on the sort sheet). Tool: calipers. Check: about Ø38.61 as drawn (printed ribs often come out a little proud); the tab pocket at the USB side is open from the back face down to about 2.3 mm above the front face.
#### DESK-0010 fit-bezel-tab-rib-0 ×1
- [ ] **Clean up:** brim off; deburr ONLY the outer bed edge and the inner edge of the lip's window on the front (bed) face (elephant foot, ~0.2, would hold the glass high). Do not file, scrape or trim the bore, the 6 crush ribs or the tab pocket: they are what this kit measures. Clean up all 4 the same way (and the same way the failed DESK-0004 was). Tool: flush cutter, deburring knife. Check: the label 0 on the side facet is readable; the bezel lies flat on its front face.
- [ ] **Check:** across two opposite rib tips (0°/180°, 40°/220°, 140°/320°; write the 3 readings on the sort sheet). Tool: calipers. Check: about Ø38.51 as drawn (printed ribs often come out a little proud); the tab pocket at the USB side is open from the back face down to about 2.3 mm above the front face.
#### DESK-0009 fit-bezel-tab-rib-p05 ×1
- [ ] **Clean up:** brim off; deburr ONLY the outer bed edge and the inner edge of the lip's window on the front (bed) face (elephant foot, ~0.2, would hold the glass high). Do not file, scrape or trim the bore, the 6 crush ribs or the tab pocket: they are what this kit measures. Clean up all 4 the same way (and the same way the failed DESK-0004 was). Tool: flush cutter, deburring knife. Check: the label +05 on the side facet is readable; the bezel lies flat on its front face.
- [ ] **Check:** across two opposite rib tips (0°/180°, 40°/220°, 140°/320°; write the 3 readings on the sort sheet). Tool: calipers. Check: about Ø38.41 as drawn (printed ribs often come out a little proud); the tab pocket at the USB side is open from the back face down to about 2.3 mm above the front face.
#### Lay out
- [ ] **Lay out:** Lay the 4 bezels on their outlines on the sorting sheet ([PDF](docs/DESK-9003_assy-bezel-fit-kit_sort-sheet_A4.pdf), print at 100 %), the board beside them. Check: each bezel lies on the outline with its own label (+05, 0, -05, -10); test them loosest first (-10, -05, 0, +05).
![Step 0: the parts laid out, the ones with preparation work coloured and named](docs/build/step0_prep.png)
<!-- prep:end -->

## Test procedure

Directions: the bezel lies face down on the table, so −Z is down into the bezel. The USB tab of the board goes over the tab pocket, which is on the same side as the wide USB notch. Go **loosest first** (−10, −05, 0, then the +05 control), so a tight bezel never marks the glass before the loose ones are read. For each bezel write down: goes **fully** in / **partly** / **not**; glass **seated flush** on the lip all round (look through the window)?; **rattles** when shaken face down? Get the board out by pushing on the PCB through the back. Never pry at the glass.

**Test 1. Bezel −10 (DESK-0012).** Lay it face down. Hold the board display-down (−Z), USB tab over the tab pocket, and lower it in. Push the PCB evenly with both thumbs. Note: fully / partly / not, flush, rattles.

![test 1](docs/test1_rib-m10.png)

**Test 2. Bezel −05 (DESK-0011).** The same. Note the three results.

![test 2](docs/test2_rib-m05.png)

**Test 3. Bezel 0 (DESK-0010).** The same. Note the three results.

![test 3](docs/test3_rib-0.png)

**Test 4. Bezel +05 (DESK-0009, the control: the DESK-0004 ribs, now with the tab pocket).** The same. If this one goes fully in, the tab was the whole problem and the v2 ribs can stay.

![test 4](docs/test4_rib-p05.png)

## Results: what they mean for the bezel fix

**Test result (user, 2026-12-26):** "Tested the desktop display envelopes and 0 was best". So rib crush **0** (DESK-0010) is the value for the next bezel, kept with the tab pocket.

| Result | Meaning | Fix in the next bezel version |
|---|---|---|
| +05 goes fully in, seated, no rattle | the tab was the whole problem | keep rib_crush 0.05, add the tab pocket |
| +05 stops, a looser one goes in and holds | the ribs were also too tight in the stiff wall | take the **tightest bezel that goes fully in, sits flush and does not rattle**, and use its rib value |
| even −10 does not go fully in | neither the ribs nor the tab as drawn: the glass, the bore or the slide length is the problem | measure the glass Ø and the tab (calipers) and send the numbers; check where it stops (marks on the bore wall) |
| all go in but even +05 rattles | the printed ribs came out small | more crush (a next kit beyond +05) |

Write down the 4 results and the rib-tip readings from step 0. The bezel fix (a new DESK-0004 replacement with its own PN, in a new version folder) is made after this test.

## NEEDS PRINT TEST

Every fit in this kit: the crush-rib series (this is the test), the tab pocket (0.3 clearance round a tab envelope partly read from a photo), the label facet and text, and that the 0.865 strip in front of the USB notch prints as two clean walls.

## Not checked

- **The real board.** The tab outline comes from the Waveshare drawing (with the STEP merged in) and not from calipers. The bottom-flat width and the corner position (x 6.5) were read from the photo, taken on the wide side. The lens Ø (38.51), the panel thickness range and the FPC fold are still drawing values (v2 README, "3 numbers to measure").
- The board is a simplified helper disc in the pictures (lens + PCB disc + tab), not the vendor model. The kit's assembly has no board.
- The verifier checks the drawn ribs. How proud the printed ribs come out, and the bore shrink in this wall, is what the test measures.
- No insertion or slide simulation (rigid CAD).
- The cover (DESK-0005) and the base (DESK-0006) are not part of this kit. The tab pocket cuts the snap groove only over the bottom 225–315°, where no cover snap arm sits (arms at 144–205° and 340–365°). The cover itself is not checked against these bezels.

## Files

- Generator `../tools/gen_v2b.py`: imports `gen_v2.bezel()` and adds the tab pocket and the label. Tab constants are `TAB_DRAW`, `TAB_STEP`, `TAB_CLR`.
- Verifier `../tools/verify_v2b.py` → `cad/DESK-9003.verify.log`. Test pictures `../tools/build_guide_v2b.py` (also on the docs server's `/manuals`).
- `cad/DESK-9003_assy-bezel-fit-kit.json` is the script and the source of truth; `.sc` is built from it. The 4 bezels lie in a row at x −78 / −26 / 26 / 78.
- `exports/`: STEP / STL / 3MF per bezel, in the puck frame like DESK-0004 (front face at z 0).
- `docs/`: the Waveshare drawing, the test pictures, the sorting sheet and `plates_slice.log`.
