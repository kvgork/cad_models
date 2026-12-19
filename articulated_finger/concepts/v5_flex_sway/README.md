# Concept: v5d sway joint as a flexure (massing stage)

User 2026-12-16: "Make a new concept based on v5d but then instead of a big axle for swaying the arm use a flexible hinge to make it more robust with less moving parts." Asked how, the user chose: flexure type "Try and compare different methods, but the point of rotation must stay at the same place as much as possible."; placement "compare both" (a separate flexure part on the frame, or the flexure in the frame); material "PLA test first".

Base: [v5d](../../v5d_metal-hardware/README.md) (GRIP-9031). Today the sway joint is the fork GRIP-0275 with a Ø8 journal turning in a Ø8.2 bore of the frame GRIP-0220, held by the pressed cap GRIP-0204; sway ±20° on rigid stops (the fork's arms land on two frame pads). Here the journal, the bore, the tower round it and the cap are replaced by a flexure behind the MCP; **everything else of v5d stays** (finger, MCP side of the fork, rods, brake, levers, frame).

**Concept only: massing models, an analytic / FE model and a verifier. No part numbers, no print kit, no plates.** Every number below is computed, not printed. **NEEDS PRINT TEST** applies to all of it: the leaf stiffness, strain, fatigue and creep in PLA, the stop contact, the foot fit (A) and its screws, the bridged first layers of the separated leaves.

Files: generator [`tools/gen_v5_flex.py`](../../tools/gen_v5_flex.py) (copies v5d's frame and fork commands out of the v5d assembly script and changes only the sway joint), model [`tools/flexsway.py`](../../tools/flexsway.py) → [`tools/flexsway_results.json`](../../tools/flexsway_results.json), verifier [`tools/verify_v5_flex.py`](../../tools/verify_v5_flex.py) → [`cad/flex_sway.verify.log`](cad/flex_sway.verify.log) (45/45 PASS).

## Spec (written before the models)

| Item | Requirement | Where it comes from |
|---|---|---|
| Sway range | ±20°, ended by **rigid stops** (the flexure is never the stop); v5d's envelope (±20 to MCP 20, ±15.7 at 45, ±8.1 at 89.5) unchanged | v5d |
| Pivot | the fork's MCP centre (x 0, y 0, z 60.5) stays on v5d's sway axis: **pivot shift over ±20 as small as possible**, compared with the v5d journal's own float (0.41 mm: 0.1 radial play, tilted over the 14 mm lands, 21.8 mm in front of them) | user ("the point of rotation must stay at the same place as much as possible") |
| Off-axis stiffness | MCP centre moves little under the finger loads: rod pull Fz 14 N (two rods at the brake limit, 2 × 71 N·mm / 10.5 mm horn), assumed firm push Fz 60 N, Fx 5 N, Fy 5 N, twist Mz 100 N·mm | brake numbers from `gen_v5.brake_numbers()`; 60 N, 5 N, 100 N·mm are my assumptions |
| Restoring torque | at ±20 well below what the brakes hold (2 shafts × 71 N·mm × ~0.85 sway-to-horn ratio ≈ 121 N·mm), so the finger stays where the levers put it | v5d brake |
| Strain | peak leaf strain ≤ 1.0 % in PLA (≤ 2.0 % PETG, for the follow-up) | allowable strains are my assumptions for long life in FDM |
| Print | layers never sheared: leaves bend with their bend axis on build Z (sway axis X vertical: the frame already prints on its back, +X face on the bed); leaves 0.9 = 2 perimeters at 0.4 nozzle; no layer islands | user rule (print orientation follows load), cad-print-kit |
| Space | no other v5d body may enter the new geometry over the v5d pose grid (sway × MCP × crank, shaft play) | v5d scan |
| Fork MCP side | v5d's: cheeks, MCP dowel holes, lobes, cheek flats | brief |

Free space found by probing v5d's scan meshes over the pose grid: behind x 16.0 nothing moves (closest: the dorsal link at x 15.81, crank plates 15.6) in |y| < 25, z −25 … +25 about the MCP, apart from the levers and the curl shaft low down (z ≤ −14.9). So the leaves fill **x 16.5 … 35.8** (19.3 mm along the axis, to the frame's back), and v5d's fork bridge (x 18 … 21.4) goes: the cheeks reach the flexure through their outer ribs.

## What was built

Three flexure types, each in both placements = **six massing models** (`cad/<V>_<P>.json` + `.sc`):

| | Placement **A: separate part** | Placement **B: in the frame** |
|---|---|---|
| Idea | fork + flexure + foot = one print; the foot slides from behind into a slot in the frame (tower, bore and cap gone) and its 1.5 mm flange is held by 2 × PT 2.5 × 8 (LIB-0028, pilots Ø1.9 × 7.5) into the frame back | fork, flexure and frame = one print |
| Picture | ![XSC A](docs/XSC_A_separate_iso.png) | ![XSC B](docs/XSC_B_in-frame_iso.png) |
| Printed parts for the sway joint (v5d: fork + cap + frame = 3) | 2 (flexure part, frame) + 2 screws | 1 (the frame) |
| Kit total (v5d: 16 printed parts) | 15 | 14 |
| Sliding interfaces in the sway joint (v5d: journal in bore + cap on journal) | 0 (the foot is clamped) | 0 |
| A broken leaf means | reprint the flexure part (~7 g solid PLA), frame stays | reprint the frame (~80 g solid PLA) |

Sections through the leaves (x 27.5, looking forward):

| XSC comb cross-spring | CW cartwheel | LH single leaf |
|---|---|---|
| ![XSC](docs/XSC_A_separate_section.png) | ![CW](docs/CW_A_separate_section.png) | ![LH](docs/LH_A_separate_section.png) |

Placement A from behind (section x 27.5, back part kept): the foot (orange bar under the leaves) in its frame slot, the flange and its two screw holes. CW's foot takes the full width, so its screws sit on an ear below the foot on the −y side, clear of the curl shaft bore (the round hole):

| XSC A | CW A | LH A |
|---|---|---|
| ![XSC back](docs/XSC_A_separate_back.png) | ![CW back](docs/CW_A_separate_back.png) | ![LH back](docs/LH_A_separate_back.png) |

B models (one body): [XSC](docs/XSC_B_in-frame_section.png), [CW](docs/CW_B_in-frame_section.png), [LH](docs/LH_B_in-frame_section.png) sections; [CW iso](docs/CW_B_in-frame_iso.png), [LH iso](docs/LH_B_in-frame_iso.png), [CW A iso](docs/CW_A_separate_iso.png), [LH A iso](docs/LH_A_separate_iso.png).

- **XSC, comb cross-spring (recommended):** two leaf directions at ±30° from the vertical, crossing at the sway axis, but split into **5 strips along X (1 2 1 2 1)** so the two directions never touch: each strip is a plain 0.9 × 20 leaf. Strips of one direction 3 × 2.68 = 8.05 wide, of the other 2 × 4.03 = 8.05 (same stiffness), 0.8 gaps.
- **CW, cartwheel:** two full-width (19.3) leaves crossing at the axis, joined where they cross (one X in section), L 32.
- **LH, single leaf:** one vertical full-width leaf 0.9 × 20 centred on the axis (a living hinge).
- Model only (not built): **XS3** (3 separated leaves 1 2 1 at ±45°), **XSC45** (7-strip comb at ±45°), **TB** (cruciform torsion bar along X), **TPU** insert (estimate).

Every variant: fork top block + two arms (|y| 10 … 12; CW 14 … 16) above a frame block whose two pads carry the arms at the ±20° stop. The pad tops are the arms' undersides at ±20° **with the FE pivot shift at the stop added**, so the contact is a face, not an edge.

Changes to the v5d fork (`gen_v5_flex.py` header): journal, flats and bridge removed (CW, whose arms sit further out at |y| 14, gets a wing from each cheek rib to its arm with a 45° +X side, and the bridge goes over its full width so no stub of it starts in mid-air); the MCP press holes Ø3.1 keep their size, but their teardrop now points −X (up in the new print direction, v5d's pointed −Z); the lobes get a 45° underside toward +X (they would start in mid-air). The verifier checks that everything else in front of x 15.5 is v5d's fork.

## Comparison

Model: `flexsway.py`. 2D co-rotational beams (Crisfield, 20 elements per leaf, Newton) for the sway range and the in-plane loads; 3D linear frame (12-dof beams, fork rigid) for the off-axis loads at the straight pose. PLA E 3500, PETG E 2000 MPa, ν 0.35, leaf t 0.9. Self-tests in the log (cantilever arc, 2EI/L, 8EI/L, 3D 2EI/L).

| | **XSC** comb ±30° (built) | XSC45 comb ±45° | XS3 3 leaves ±45° | **CW** cartwheel (built) | **LH** single leaf (built) | TB torsion bar | TPU insert (estimate) | v5d journal |
|---|---|---|---|---|---|---|---|---|
| Pivot shift over ±20, unloaded | **0.23** | 0.28 | 0.28 | **0.085** | 0.20 | 0.10 (axial shortening) | 0.5 (Fz 60), 0.55 (Fy 5) | ≤ 0.41 float (play) |
| Shift over ±20 with Fz 14 / Fz 60 (2D, PLA) | 0.22 / 0.17 | 0.26 / 0.16 | 0.26 / 0.18 | 0.09 / 0.12 | 0.49 / **3.8** | – | – | ≤ 0.41 |
| MCP centre moves under Fz 14 / Fz 60 (3D, PLA) | 0.24 / 1.03 | 0.30 / 1.29 | 0.74 / 3.15 | 0.17 / 0.73 | 0.11 / 0.46 | 0.13 / 0.57 | – | play only |
| … under Fy 5 N / Mz 100 N·mm | 0.21 / 0.16 | 0.11 / 0.08 | 0.26 / 0.20 | 0.02 / 0.01 | **12.4 / 8.9** | 0.05 / 0.03 | – | play only |
| Restoring torque at ±20, PLA / PETG (N·mm) | 60 / 34 | 55 / 31 | 67 / 38 | **356 / 204** | 72 / 41 | 229 (PLA) | 13 | friction only |
| … vs brake hold ≈ 121 | 50 % | 45 % | 55 % | **294 %: springs back** | 59 % | 189 % | 11 % | – |
| Peak strain at ±20 (same in PLA and PETG) | 0.86 % | 0.92 % | 0.92 % | **2.01 %** (over PLA 1.0 and PETG 2.0) | 0.79 % | 0.91 % shear (γ 1.8 %) | 5.8 % (TPU ok) | – |
| Leaf buckling (load / critical) at Fz 14 / Fz 60 | 0.32 / **1.39** | 0.49 / 2.10 | 0.23 / 1.01 | 0.02 / 0.07 | 0.03 / 0.15 | – | – | – |
| Leaf stress at Fz 60 (PLA, MPa) | **46** (≈ PLA strength) | 62 | 98 | 23 | 32 | – | – | – |
| Stop overload 1000 N·mm into the pads: MCP moves / leaf stress | 0.03 / 9.7 MPa | 0.03 / 13.7 | 0.10 / 13.4 | 0.01 / 3.8 | 0.01 / 6.5 | – | – | – |
| Print (+X face on the bed) | 4 of 5 strips start on a 20 mm bridge between the blocks | 6 of 7 strips bridge | 2 of 3 bridge | no bridges (both leaves start on the bed) | no bridges | **torsion shears the layers**: violates the print rule | needs a TPU part + rigid carrier | journal, flats, bed-edge chamfers |
| Verdict | **best balance** | stiffer twist, buckles sooner | soft in Fz | stiffest, but over-strained and springs back | fails twist and side load | breaks the layer rule | soft, creep, extra part | today |

PETG numbers (follow-up material): strain is the same (it depends on geometry), torque × 0.57, every deflection × 1.75 (E 2000 vs 3500): XSC moves 0.42 / 1.79 at Fz 14 / 60 and 0.37 at Fy 5 (`off_axis_PETG` in the results).

Placement does not change the flexure numbers (same leaves, same blocks). It changes:

| | A: separate part | B: in the frame |
|---|---|---|
| Fit risk | foot in a 0.1-per-side slot + 2 screws: **NEEDS PRINT TEST**; any slop there adds straight to the pivot shift | none (monolithic) |
| Repair | leaves are the weak point: reprint 7 g | reprint the whole frame (brake leaves and bores included) |
| Material | flexure part can be PETG while the frame stays PLA (or the reverse) | one material for frame and leaves |
| Print | flexure part prints flange down: the moving block and the bed-most strip run to the flange plane (1.5 mm wider than the B leaf, slightly stiffer) | frame prints on its back as in v5d, leaves included |

## Recommendation

**XSC (comb cross-spring, ±30°, 5 strips), placement A, in PLA first.**

- Keeps the pivot to 0.23 mm over the full ±20° (under the v5d journal's own 0.41 float), strain 0.86 % (inside the PLA 1.0 % I assumed), restoring torque 60 N·mm at the stop = half the brake hold, so the finger stays where the levers put it. Stiff enough sideways (0.21 mm at 5 N, 0.16 mm at 100 N·mm twist).
- A because the leaves are what will break or creep first: a 7 g part instead of the 80 g frame, and the same frame takes the PETG version later.
- **Weak point, open for the user:** under a hard 60 N push on the finger the leaves are at their buckling load (ratio 1.39) and ~46 MPa (PLA's strength). Pulls up to the brake limit (14 N) are fine (ratio 0.32). Options: (1) accept for the PLA test and do not push hard; (2) add a catcher: a rigid lip on the frame block ~0.5 below the fork block so a hard push lands on the frame (not drawn: it must clear the fork over ±20 with the 0.23 shift); (3) PETG leaves at t 1.2 (stiffer, higher allowable strain).
- CW gives the stiffest, most exact pivot (0.085), but needs 2 % strain and 356 N·mm at the stop (springs back past the brakes): only with a much longer or thinner leaf, which the space does not have. LH is a hinge in name only: 12 mm sideways at 5 N.

## Checks

`python3 articulated_finger/tools/verify_v5_flex.py` → [`cad/flex_sway.verify.log`](cad/flex_sway.verify.log) (45/45 PASS):

- model self-tests; results newer than the model; scripts regenerated
- 6 models build with no timeline error or warning (A 2 bodies, B 1), 3 scan builds (rigid fork + frame without leaves)
- leaves present: B volume − rigid parts = t × L × width of the leaves (ratio 0.99 … 1.00)
- fork in front of x 15.5 = v5d's GRIP-0275 surface for surface (except the turned teardrops and the lobe 45° cuts)
- A's screw pilots have ≥ 0.8 solid frame around them (no break-out into the slot or the curl shaft bore)
- rigid fork vs frame block over −18 … +18 with the FE pivot shift: ≥ 0.1 gap (min 0.30 / 0.50 / 0.31 for XSC / CW / LH at 18°); first contact (the pads) within 20 ± 1° (found at ±20.0 for all three)
- FE-deformed leaves (unloaded and Fz 14) keep ≥ 0.2 from both blocks over ±20 (2D; min 1.27 / 0.66 / 1.55)
- no other v5d moving body (finger, links, crank, rods, sockets, hand shafts, levers) enters the new geometry at any of the 8568 poses of the v5d scan grid, with the 0.5 shaft play as margin
- no layer islands (`tools/islands.py`) with the +X face on the bed, every printed body of the six models
- the model claims in the table above (XSC shift and strain, torque vs brake, buckling, CW strain, LH side load, stop overload)

## Formulas and assumptions

- Separated cross-spring with mid-length crossing, pure moment: each leaf bends in a circular arc, K = Σ EI / L, strain ε = t θ / (2 L) → 0.9 × 0.349 / 40 = 0.79 % plus the axial part from the pivot shift (FE: 0.86 %). Only the mid-crossing leaf gets a pure moment; that is why the comb keeps the crossing and separates the strips along X instead of moving the crossing.
- Cartwheel (joined at the centre): each half is a fixed-guided beam, K = 8 EI / L, ε = 2 t θ / L.
- Single leaf: K = EI / L, ε = t θ / (2 L); its pivot drifts along the leaf.
- Torsion bar (cruciform, two plates h × t): K = G · 2 h t³ / (3 L), γ = t θ / L, Wagner shortening θ² h² / (24 L).
- Brake hold: `gen_v5.brake_numbers()` 71.1 N·mm per knuckle shaft; sway to horn transmission 0.85 … 1.07 for both shafts → ≥ 2 × 71 × 0.85 ≈ 121 N·mm.
- Buckling: critical load from the leaf section with the clamped-clamped length (4 π² EI / L²) against the axial force from the 3D model.
- My assumptions (not user decisions): E PLA 3500 / PETG 2000 MPa; allowable strain 1.0 % PLA / 2.0 % PETG; peak push 60 N; Fx / Fy 5 N; twist 100 N·mm; stop overload 1000 N·mm; leaf t 0.9 (2 × 0.45 perimeters).

## Not checked

- Nothing was printed: leaf thickness as printed, the bridged first layer of each separated strip (20 mm bridge, sag), interlayer strength at the leaf roots, PLA creep under a held sway, fatigue life. **NEEDS PRINT TEST.**
- The foot fit (0.1 per side) and the PT 2.5 × 8 screws into the frame back (A): drawn, not tested (**NEEDS CHECK** screw length against the 7.5 pilot).
- The 3D model is linear at the straight pose; buckling is an Euler estimate, not a nonlinear solve. Loads at swayed poses were only run in 2D.
- The Bambu slicer was not run (no plates for a concept): bridges and leaf perimeters only from geometry and `islands.py`.
- The catcher for hard pushes is not drawn.
- No full collision scan of the new fork with the finger (the zone check proves no other body reaches the new geometry; the fork's MCP side is v5d's, which v5d's own scan covers).
- The hand-lever feel: the flexure adds up to 60 N·mm at the stop, which the levers and brake must overcome; not measured.
