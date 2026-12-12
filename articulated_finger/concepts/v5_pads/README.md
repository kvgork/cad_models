# v5 TPU grip pads: slide-in inserts for the v5b finger (concept)

Concept models only: **no part numbers, no exports, no plates, no sort sheet.** Every fit, snap, force, contact
number and print setting on this page is a draft: **NEEDS PRINT TEST**.

Asked for (user, 2026-12-08): "I want an concept based on v5b that has finray inserts for each finger section, this
should slide in from the side so they can be easily swapped for different designs. These finray sections are used to
increase surface area and grip on the item that is too be grabbed." Intake answers (user): lock "TPU snap bump";
coverage "Palm side + fingertip wrap"; alternatives "Research picks top 2-3" + "Lattice / gyroid pad". Follow-up
decisions (user, 2026-12-08): depth "Do both, also check if fingers can be thinner to allow for thicker pads"; swapping
in a hand "Concept of both bending and two part".

Research brief (designs, starting numbers, ranking, sources): [RESEARCH.md](RESEARCH.md). Depth study: [DEPTH.md](DEPTH.md).
CAD checks: [cad/pads.verify.log](cad/pads.verify.log) (19 checks per design, all 9 designs: 171/171 PASS).
Thinner-phalanx variant (DEPTH.md (b), built 2026-12-10): [../v5_pads_thin/](../v5_pads_thin/README.md).

![P1 fin-ray, straight](docs/P1_finray_straight.png)

## The interface (the same for every insert set): two slots on the proximal

Asked for (user, 2026-12-10): two dovetail slots, each with its own snap dimple, on the proximal and the distal;
the middle keeps one; every slot keeps at least 1.2 mm of wall to any void or moving part. Changed in place for all
9 designs (the single-slot version is in git history).

**The distal keeps one slot (user decision 2026-12-10, printability).** The distal prints on its back (+X on the bed,
layers growing toward −X). A dovetail with flank angle α cut radially into the tip round at angle φ has the tip of
its palm-side mouth lip as the lowest point of its own material, an island, unless **φ ≥ 90° + α** (≥ 120° for the
30° flanks). The second slot at 58° failed this: `tools/islands.py` found a 0.1 mm line along the full width, and
Bambu reported "floating regions". On R 8 the printable arc (120 … 180°) holds only one 5.0 floor (47.5° at r 6.2).
Every other print direction also gave islands. The verifier now checks each slotted phalanx for 0 islands in its v5b
print direction.

Each slotted phalanx keeps every v5b feature, including MCP X2 (the GRIP-0200 X3 counterbores and thrust rings), and
gets its cuts in the palm surface. The verifier checks that the volume drop equals the slots plus the dimples exactly
and that the bbox equals the v5b part:

| Phalanx | Slots (floor centre, depth × floor width, mouth) | Snap dimples (bump axis) | Bumps per insert piece |
|---|---|---|---|
| proximal | 2: z **78.65** and **84.8**, 1.8 × 4.9 (mouth 2.82) | z 74.7 (below slot 0) and 88.7 (above slot 1) | 2 |
| middle | 1: z 117.65, 1.35 × 4.7 (mouth 3.14), unchanged | z **121.75**, above the slot (user decision 2026-12-10, see below) | 1 |
| distal | **1**: radial at **135°** on the tip round, 1.8 × 5.0 (mouth 2.92) | 169° (deep6: 170°) | 1 |

- **Dovetail slots along Y**, open at both sides, 30° flanks, cut straight into the palm face.
- **Snap dimples**: a 45° cone recess (Ø2.2 × 0.6) at y +6.8, one per slot (P4 two-part: one more at y −6.8 per
  slot, so 4 on the proximal and 2 on the middle and on the distal).
- **Insert:** one TPU print per phalanx. Its section stays inside the phalanx's *envelope* (below). It has one dovetail
  tongue per slot, with 0.1 play per face, and a back face 0.1 off the palm. A Ø1.8 × 0.45 bump drops into each
  dimple. Width 17.8 (y ±8.9), inside the 18 mm finger and its hand lane.
- **Middle (user decision 2026-12-10, option A):** in the single-slot kit the middle dimple sat 0.10 mm from its own
  slot, measured on the built STL. The slot stays. The dimple moves above it, to z 121.75, which leaves 1.27 to the
  slot. That puts the bump on solid TPU instead of over a cell, so rule D4 (bump over a cell) is waived for the middle
  only, and its push-out uses the plate model.
- **Walls:** two checks. The 2D check covers the walls between the phalanx's own cuts (slot to slot, slot to dimple,
  dimple to dimple), with a minimum of 1.2 (user floor). The 3D ray-fan check on the built STL covers the walls from
  every slot floor, undercut corner and dimple to any void of the phalanx, with a minimum of 1.35, the repo's
  3-perimeter rule. The numbers are in the walls table below.
- **Swap:** push the old insert out from the −Y side by thumb, then slide the new one in from +Y. The bumps ride
  2.2 mm over the palm surface (0.35 mm deflection) and click into their dimples. The verifier checks four things.
  The seated insert overlaps nothing. 1 mm of travel either way meets only the bumps, at most n_bumps × 0.668 mm³.
  The tongues slide free. The path out along Y is free of every other part.
- **Envelope = the fist.** At full curl (PIP 92.8°, DIP 83.4°) the distal's palm face sits 9.5 mm in front of the
  proximal's. In the full-curl sets the inserts are therefore **4.5 / 5.0 / 4.0 mm** (proximal / middle / distal),
  not research's 6. A 2D fist model (`padsv5.fist_check`) and the 3D CAD check over 48 poses and the joint stops
  confirm the envelopes clear.
- **Lattice B period per phalanx:** on the proximal a back cell must sit under both bumps, so the sheet period is the
  bump spacing / n, kept within research's 6–8: 7.0. Middle and distal use the set's period: thin 6, deep6 7.

### Walls at the slots (thin set P1, built STL / generator polygons)

| Phalanx | Behind slot floors to a void (≥ 1.35) | Beside the undercut corners (≥ 1.35) | Behind the dimples (≥ 1.35) | Between own cuts, 2D (≥ 1.2) |
|---|---|---|---|---|
| proximal | 1.69 (slot 0, toward the crank-room top) / 8.40 | 1.40 (slot 0, lower corner, crank-room top z 74.84) | 5.38 / 15.39 | slot / slot ridge 1.27; slot / dimple 1.26, 1.23 |
| middle | 1.50 (DIP-link sweep) | 1.53 / 1.39 | 9.75 | slot / dimple 1.26 |
| distal | 5.59 | 2.48 / 2.48 | 7.03 (deep6 6.91) | slot / dimple 1.26 (deep6 1.35) |

The other designs share the slots, so their walls are the same; the per-design numbers are in the log. Every slotted
phalanx of every design has 0 islands in its v5b print direction (proximal and middle palm down, distal back down).

## Comparison of all sets and variants

Depth, TPU mass (from the CAD volumes, ρ 1.21) and push-out force are per phalanx in the order proximal / middle /
distal. Contact is an **estimate**: a rigid flat or a Ø30 cylinder pressed 1 mm into the front face, times the share
of the face that touches. Compliance (wrap, buckling, sinking in) is not modelled, so this number **under-rates**
fin-ray and the lattices, the designs whose point is to deform. Push-out is the force to pull a seated insert out
along Y over the bump, TPU 90A to 95A, as an **estimate**. The model is in `padsv5.bump_numbers`: skin-over-cell or
plate bending in series with compression under the bump.

| Set | Picture | Depth (mm) | TPU (g), total | Contact flat / Ø30 (mm²) | Push-out per piece, 90A–95A (N), sum of its bumps | Printability | Research rank | Checks |
|---|---|---|---|---|---|---|---|---|
| **P1 fin-ray** (reference) | <img src="docs/P1_finray_sections.png" width="220" alt="P1"> | 4.5 / 5 / 4 | 1.31 / 0.55 / 1.59 (3.5) | 294/98/175 · 195/98/130 | 4.6–9.8 / 2.5–5.4 / 5.0–10.9 | Good: print on its side (section on the bed, cells vertical). **Middle: 1 cell, 0 ribs** (a bag, not a fin-ray). Proximal 2 ribs, distal 4 | 2 | 19/19 |
| **P2a lattice A**, slicer gyroid | <img src="docs/P2a_lattice-slicer_sections.png" width="220" alt="P2a"> | 4.5 / 5 / 4 | solid CAD 2.07 / 0.86 / 2.25 (5.2); printed ≈ 30–40 % of that (assumption) | 59/20/35 · 39/20/26 (0.2 of the face, assumption) | 6.2–13.4 / 3.1–6.7 / 3.1–6.7 (assumed 1.0 plate over a 5 mm cell per bump) | Easiest CAD: solid envelope + slicer settings (below). Ragged open face. Print back face down; the tongues then need support | 1 (A) | 19/19 |
| **P2b lattice B**, modelled sheet core | <img src="docs/P2b_lattice-sheet_sections.png" width="220" alt="P2b"> | 4.5 / 5 / 4 | 1.50 / 0.65 / 1.72 (3.9) | 294/98/175 · 195/98/130 | 7.8–17.0 / 2.5–5.4 / 5.0–10.8 | Good: on its side, walls vertical. A 2.5D sheet (see below), cells down to slivers at the skins | 1 (B) | 19/19 |
| **P2c chevron tread** | <img src="docs/P2c_chevron_sections.png" width="220" alt="P2c"> | 4.5 / 5 / 4 (ridges 0.7) | 1.87 / 0.78 / 1.96 (4.6) | 98/33/58 · 65/33/43 | 6.0–12.9 / 2.8–6.0 / 2.6–5.7 | Excellent: on its side the ridges are 2-line walls | 3 | 19/19 |
| **P2d soft pillars** | <img src="docs/P2d_pillars_sections.png" width="220" alt="P2d"> | 4.5 / 5 / 4 (pillars 2.0) | 1.34 / 0.58 / 1.20 (3.1) | 28/9/17 · 19/9/13 | 6.1–13.3 / 3.2–6.9 / 1.5–3.2 | **Risky.** Research prints pillars up (back face down, tongues on support). On its side they are horizontal 2 mm cantilevers | 4 | 19/19 |
| **P2e shallow domes** | <img src="docs/P2e_domes_sections.png" width="220" alt="P2e"> | 4.5 / 5 / 4 (domes 2.0) | 1.38 / 0.60 / 1.26 (3.2) | 90/26/54 · 60/26/40 | 6.1–13.3 / 3.2–6.9 / 1.5–3.2 | Fair. Domes up (back face down, tongues on support). Hollow caps without vents (closed air pocket). Middle: 2 smaller domes (Ø4.9 × 1.7) | 5 | 19/19 |
| **P3 fin-ray 6 mm** (PIP cap 85°) | <img src="docs/P3_finray-deep6_sections.png" width="220" alt="P3 fin-ray"> | 6 / 6 / 6 | 1.45 / 0.61 / 2.08 (4.1) | 303/107/189 · 195/107/136 | 3.6–7.8 / 2.1–4.6 / 3.7–8.0 | As P1. Proximal 2 ribs, middle 0, distal 5. Past the cap the inserts would meet at crank 57.6 (PIP ≈ 88): the stop is required | 2 | 19/19 |
| **P3 lattice B 6 mm** (PIP cap 85°) | <img src="docs/P3_lattice-sheet-deep6_sections.png" width="220" alt="P3 lattice"> | 6 / 6 / 6 | 1.69 / 0.74 / 2.21 (4.6) | 303/107/189 · 195/107/136 | 6.1–13.3 / 2.1–4.6 / 3.6–7.8 | As P2b, period 7 | 1 (B) | 19/19 |
| **P4 fin-ray, two-part** | <img src="docs/P4_finray-split_sections.png" width="220" alt="P4"> | 4.5 / 5 / 4 | about half of P1 per half (CAD volumes in the log) | as P1 (the 0.2 gap ignored) | per half: as P1 (each half has its own bump per slot) | As P1; 6 prints instead of 3 | 2 | 19/19 |

Push-out is per insert piece: all its bumps leave their dimples together, so it is the sum. The middle's bump sits
on solid TPU (plate model, user decision 2026-12-10); the others sit on a skin over a cell. The single-slot kit
quoted one bump per piece (e.g. P1 proximal 2.3–4.9 N).

Research rank is [RESEARCH.md](RESEARCH.md) section 1 (lattice first, fin-ray the reference, then chevron, pillars,
domes).

### How each set follows the research numbers, and what changed for 4–5 mm

- **Fin-ray** (RESEARCH.md 3.1): flanks 1.0, ribs 0.9, pitch 4.5, ribs lean 15° toward the tip, rib-end fillets
  r 0.5. Changed: the depth is 4.5 / 5 / 4 instead of 6 (the fist). The middle's back face is only 8.5 long, so
  it gets **0 ribs** and is one fillet-cornered cell. It still works as a soft TPU bag but does not wrap the way a
  fin-ray does. That is a known limit of the middle pad, flagged in the log.
- **Lattice A** (3.2 A): in CAD this is the solid envelope. Slicer settings for the insert: sparse infill **gyroid
  15–20 %**, **2 walls**, **top shell layers 0** (the contact face stays open), **bottom shell 1.0** (4–5 layers) on
  the back face, printed back face down with the tongue on tree support (or on its side, which leaves the open face
  as a wall: then it is no longer lattice A). TPU mass and contact are for the solid CAD shape. The real mass
  (infill + walls) and the touching share 0.2 are my **assumptions**.
- **Lattice B** (3.2 B): SolidCraft has no gyroid/TPMS surface, so this is a **2.5D approximation**: a sinusoidal
  sheet (wall 0.9, period per phalanx 6–7.45 so that a back cell lies under every bump, see the interface) between a 1.0 back skin and a 0.9 front skin, running straight along Y.
  A true gyroid also varies along Y. Changed: the period is 6–7 (research 6–8, "one cell through the depth"), the
  front-skin perforations (Ø2 on a 6 pitch) are left out, and the density is 3.1 × 0.9 / 6 ≈ 47 %, above research's
  35 % at a = 8 (UNVERIFIED formula). Soften it by drilling the front skin or by a 0.6 wall (research's lower limit,
  UNVERIFIED). A back cell sits centred under each snap bump (except the middle's, user decision), so the bump flexes a skin over air like fin-ray's.
- **Chevron** (3.3): ridges 0.9 wide, 0.7 high, pitch 2.7, V 100° with the apex toward the tip (research's
  direction, UNVERIFIED). Changed: the base is depth − 0.7 (3.3–4.3) instead of 1.5, so every set fills the same
  envelope and the bump's plate is stiffer. The distal ridges run straight along Y around the tip. Ridge-top
  rounds r 0.3 are left out.
- **Pillars** (3.4): cones Ø1.2 → 0.9, 2.0 high, hex pitch 3.0 (33 / 11 / 49 pillars; radial on the tip). Changed:
  the base is depth − 2 (2.0–3.0) instead of 1.5. Tip rounds r 0.4 are left out.
- **Domes** (3.5): hollow spherical caps Ø5.5 × 2.0, wall 0.9, pitch 7 (4 / 2 / 6 domes). Changed: the base is
  depth − 2 instead of 1.0. **Vent holes are left out**, so each dome is a closed air pocket: stiffer, and it may
  not recover after snapping through (UNVERIFIED). The middle window is 5.5 long, so it gets Ø4.9 × 1.7 domes.

## P3: deeper pads

Both decisions were built or studied. Details in [DEPTH.md](DEPTH.md).

- **(a) PIP cap 85°**: 6 / 6 / 6 mm inserts clear the fist up to PIP 86 (88 and above collide). At the cap the DIP
  reaches 76.1° instead of 83.4°, and the fingertip closes about 8° less. The cap would be a stop block on the crank
  plate (not modelled, v5b unchanged); in the CAD only the joint limits move. Built: `P3_finray-deep6` and
  `P3_lattice-sheet-deep6`. The distal's snap dimple moves to 170°, onto the deeper cell.
- **(b) Thinner phalanges**: the **middle cannot** recess (0.15 mm: the DIP-link sweep is 1.5 behind its slot). The
  **proximal can, above z 76.2** (the crank room limits z 71–75 to 0.43, and its top face at z 74.84 needs 1.35
  over it). The **distal tip is solid**. A 2 mm recess of proximal (above z 76.2) and distal gives **6.5 / 5.0 / 6.0 mm
  at the full curl**. Built as a concept: [../v5_pads_thin/](../v5_pads_thin/README.md).

## P4: swapping inserts in a hand (pitch 28, 10 mm between fingers)

In a hand the neighbour phalanx begins 10.0 mm past this phalanx (lanes at pitch 28, phalanges 18 wide); the neighbour's insert begins 10.2 mm past this insert's end (inserts y ±8.9).
A 17.8 mm insert cannot slide straight out.

**(a) Bend it out (one piece).** The exiting end must turn palm-ward inside the 10.2 mm gap. Method: the strain at
the outer fibre of a beam bent to neutral radius R is ε = c / R. The section's depth across the bend is the insert's x
extent (depth + seat + tongue) t, c = t / 2, and R = gap − t / 2.

| Insert | x extent t | R | Strain ε | Verdict |
|---|---|---|---|---|
| proximal | 6.3 | 7.05 | **45 %** | possible on paper |
| middle | 6.35 | 7.0 | **45 %** | possible on paper |
| distal (wraps the tip) | 20.7 | – | – | **no**: it wraps the tip, so no bend fits in 10 mm |

Generic TPU 90A/95A datasheets give elongation at break of several hundred percent (UNVERIFIED). But these inserts
print on their side, so the bend stretches them **across the layers**, where FDM TPU is much weaker and sets
permanently. The snap bump also has to come out of the dimple during the bend. Verdict: plausible for proximal and
middle, **not** for the distal; **NEEDS PRINT TEST** (bend a printed P1 proximal insert to R 7 and look for layer
splits and permanent set). Not modelled in CAD.

**(b) Two-part inserts (built for fin-ray: `P4_finray-split`).** That an 8.8 mm half comes out straight between two fingers is arithmetic (8.8 < 10.0), not a check in a hand model; the CAD check is each half sliding out free of its own finger. P4's side pictures look like P1's: the split at y 0 is hidden from the side. Each insert is split at y 0 into two halves
(y 0.1 … 8.9 and −8.9 … −0.1, 0.2 apart), each 8.8 long with its own bump per slot. Each slot gets a second dimple, at
y −6.8 (4 dimples on the proximal, 2 on the middle and 2 on the distal). Half a slides out +Y, half b slides out −Y. Each half needs only 8.8 + clearance of the 10.2 gap, so it
**comes out straight, without bending**. Checked like P1, plus the two halves never touch (0.2 drawn) and each
half's own insertion path is free. Cost: 6 prints instead of 3, and a joint line across the middle of each pad
(fin-ray cells run along Y, so the split cuts every rib in two short pieces).

**(c) Not built, worth a look in the hand CAD:** flexing the two neighbour fingers to MCP 90 swings their inserts out
of this finger's lane, so a one-piece insert may slide straight out. It needs a hand-level clearance check
(**NEEDS CHECK**).

## Recommendation (mine, not a user decision)

1. **Print P1 fin-ray and P2b lattice B first, in 90A**, at the thin full-curl depths. They are the research's #2
   and #1, both print on their side without support, and both have a skin over air under the bump, so the snap
   behaves alike. That compares the two bulk-compliance ideas on the same slot. Add **P2c chevron in 95A** as the
   friction-only control (research's own suggestion).
2. If 4–5 mm pads feel too hard, print **P3 fin-ray 6 mm** with a temporary crank stop. If 6 mm is clearly better,
   make the thinner proximal + distal phalanges from DEPTH.md (b) as the next version, to keep the full curl.
3. For a hand, use **two-part inserts** (P4) for every pad, at least the distal. Test the one-piece bend on a
   proximal insert only as a curiosity.
4. Leave pillars and domes for later. Pillars need support or horizontal cantilevers. Domes need vents that the
   tongue and bump area cannot take everywhere.

## NEEDS PRINT TEST

- Dovetail play 0.1 per face and seat 0.1, TPU in PETG: slides in by hand, does not rattle.
- Snap bumps 0.45 in 0.6 dimples, two per piece on the proximal: click force, push-out per piece 1.5–17 N
  (estimates, sum of its bumps), wear after many swaps. The middle bump on solid TPU (D4 waived).
- Two tongues in two slots: both slide in together without binding (0.1 play per face, slots 6.15 apart on the
  proximal).
- Every insert's grip (friction, conforming) on a pen, a 30 mm cylinder, a 60 mm cup, a box. The contact numbers
  above are geometry only.
- The middle insert's 0-rib fin-ray. Lattice B's density; lattice A's slicer settings; pillar and dome printing
  (support under the tongue, stringing, floating regions).
- The PIP cap 85° stop and what it costs in grip; the bend-out strain (P4a); the halves' joint line (P4b).
- TPU 90A vs 95A, layer 0.16–0.2, on its side vs back face down.

## Not checked

- No FEM: TPU stiffness, buckling, wrap and contact under load are estimates or not modelled. E (12 / 26 MPa) and
  μ 0.4 are generic estimates.
- Slicer: no plates were made (concept stage). Lattice A's infill, the support under the tongue for back-face-down
  prints and any floating-region warnings are not sliced.
- The physical PIP cap stop is not modelled in CAD. The thinner phalanges (DEPTH.md (b)) are modelled in [../v5_pads_thin](../v5_pads_thin/README.md).
- The neighbour-flex swap (P4c) and the inserts in the v5 hand CAD are not checked.
- The y = 0 joint line of the two-part inserts under grip load.
- Printed tolerances of the thinnest walls: middle slot 1.39 beside the undercut and 1.50 behind the floor, proximal
  slot 0 1.40 to the crank-room top (minimum 1.35). Between own cuts: 1.23–1.27 (user floor 1.2).
- Strength of the 1.27 ridge between the two proximal slots under grip load, and the phalanx with two slots in
  general (no FEM).

## Files

- Model and numbers: [`tools/padsv5.py`](../../tools/padsv5.py): envelope sets, slot / tongue / bump, every design
  as a function, fist model, bump and contact estimates. `python3 articulated_finger/tools/padsv5.py` prints the
  table for both envelope sets.
- Generator: [`tools/gen_v5_pads.py`](../../tools/gen_v5_pads.py): `gen_v5.build('b')` with hooks, so `gen_v5.py`
  itself is unchanged. `python3 articulated_finger/tools/gen_v5_pads.py [design ...]` writes `cad/<design>.json`;
  `--pictures` renders `docs/`, `--anim` the closing GIFs (into `~/Documents/cad_view/`, see below).
- Verifier: [`tools/verify_v5_pads.py`](../../tools/verify_v5_pads.py) `<design>` (19 checks each); `--merge` writes
  [cad/pads.verify.log](cad/pads.verify.log) and `../v5_pads_thin/cad/pads_thin.verify.log`.
- Depth study: [`tools/depth_v5_pads.py`](../../tools/depth_v5_pads.py).
- CAD: `cad/<design>.json` / `.sc` for P1_finray, P2a_lattice-slicer, P2b_lattice-sheet, P2c_chevron, P2d_pillars,
  P2e_domes, P3_finray-deep6, P3_lattice-sheet-deep6, P4_finray-split. The phalanges in them are concept copies
  (`proximal-slot_P` …), not GRIP-0200/0201/0202.

## Pictures

Teal = inserts, orange = slotted phalanges.

| Set | Pad face | Side | Curled |
|---|---|---|---|
| P1 fin-ray | ![](docs/P1_finray_straight.png) | ![](docs/P1_finray_side-straight.png) | ![](docs/P1_finray_curled.png) |
| P2a lattice A | ![](docs/P2a_lattice-slicer_straight.png) | ![](docs/P2a_lattice-slicer_side-straight.png) | ![](docs/P2a_lattice-slicer_curled.png) |
| P2b lattice B | ![](docs/P2b_lattice-sheet_straight.png) | ![](docs/P2b_lattice-sheet_side-straight.png) | ![](docs/P2b_lattice-sheet_curled.png) |
| P2c chevron | ![](docs/P2c_chevron_straight.png) | ![](docs/P2c_chevron_side-straight.png) | ![](docs/P2c_chevron_curled.png) |
| P2d pillars | ![](docs/P2d_pillars_straight.png) | ![](docs/P2d_pillars_side-straight.png) | ![](docs/P2d_pillars_curled.png) |
| P2e domes | ![](docs/P2e_domes_straight.png) | ![](docs/P2e_domes_side-straight.png) | ![](docs/P2e_domes_curled.png) |
| P3 fin-ray 6 mm | ![](docs/P3_finray-deep6_straight.png) | ![](docs/P3_finray-deep6_side-straight.png) | ![](docs/P3_finray-deep6_curled.png) (PIP 85) |
| P3 lattice B 6 mm | ![](docs/P3_lattice-sheet-deep6_straight.png) | ![](docs/P3_lattice-sheet-deep6_side-straight.png) | ![](docs/P3_lattice-sheet-deep6_curled.png) (PIP 85) |
| P4 fin-ray two-part | ![](docs/P4_finray-split_straight.png) | ![](docs/P4_finray-split_from-below.png) | ![](docs/P4_finray-split_curled.png) |

P1 extras: [two slots without inserts](docs/P1_finray_slots.png), [knuckle flexed + curled](docs/P1_finray_flexed-curled.png).
Depth study: [docs/DEPTH_recess.png](docs/DEPTH_recess.png).

## Closing animations

MCP 0 → 75° and PIP 0 → full curl (P3: to the PIP 85 cap), 16 frames, ping-pong, one per design plus
`anim_all-pads.gif` (all nine side by side). They are view files, not kept in git: `python3
articulated_finger/tools/gen_v5_pads.py --anim` writes them to `~/Documents/cad_view/articulated_finger_v5_pads/`.
