# v5 TPU grip pads on thinner phalanges (concept)

Concept models only: **no part numbers, no exports, no plates, no sort sheet.** Every fit, snap, force, contact
number and print setting on this page is a draft: **NEEDS PRINT TEST**.

Asked for (user, 2026-12-10): a new concept with a palm-side recess as in [DEPTH.md (b)](../v5_pads/DEPTH.md)
(proximal −2 above the crank room, distal −2, middle unchanged). The inner linkage stays unchanged, the width stays
18 mm, and it gets the two-slot interface. Designs: fin-ray, lattice sheet and fin-ray two-part (the v5_pads P1 / P2b
/ P4 designs, here F1 / F2b / F4).
Base concept, interface and design details: [../v5_pads/README.md](../v5_pads/README.md). Research:
[../v5_pads/RESEARCH.md](../v5_pads/RESEARCH.md).

CAD checks: [cad/pads_thin.verify.log](cad/pads_thin.verify.log). Each design gets the 19 checks of v5_pads plus
the recess check, plus the printability check (0 islands; 20 per design, 60 in all). The log's last line gives the result.

![F1 fin-ray, straight](docs/F1_finray_straight.png)

## What changes against v5_pads

The palm face of the proximal and the distal moves 2 mm inward under the insert. The insert grows by the same 2 mm.
Its front face stays where it was, so the fist (the envelope at full curl) does not change and **the full v5 curl is
kept** (PIP −2 … 92.8, no cap as in P3). Joints, pins, link slots, the crank room and the stops are untouched. The
verifier checks that each recessed phalanx differs from the v5b part only by the recess, the slots and the dimples
(volume drop, bbox).

| Phalanx | Recess | Insert depth: v5_pads thin set → here | Slots | Dimples |
|---|---|---|---|---|
| proximal | palm face x −8 → **−6** from **z 76.2** to 92.0 (step face at z 76.2; below it the insert keeps 4.5) | 4.5 → **6.5** | 2: z 78.65 / 84.8, 1.8 × 4.9, both on the recessed face | z **73.8** (below the step) / 88.7 |
| middle | none (DIP-link sweep 1.5 behind the slot) | 5.0 → 5.0 | 1: z 117.65, as v5_pads | z 121.75 (user decision 2026-12-10, as v5_pads) |
| distal | tip round R 8 → **R 6** from 90° to 180°, and the straight palm part (z 143.0 … 144.5) | 4.0 → **6.0** | **1**: radial at **118°**, on the recessed R 6 round | 170° |

- **Step at z 76.2 (user approved 2026-12-10).** The crank room's top face is at z 74.84 (for x > −6.22). A recess
  from z 75, the depth study's first number, would leave 0.16 over it. Rays along X miss that diagonal wall. From
  z 76.2 the recess face keeps 1.35 (verifier: 1.35 at x −6.1, z 76.19).
- **Distal: one slot (user decision 2026-12-10, printability).** The distal prints back down (+X on the bed). A
  dovetail with 30° flanks on the tip round is island-free only at φ ≥ 90° + 30° (rule and evidence in
  [../v5_pads/README.md](../v5_pads/README.md)). On the recessed R 6 round the 2D layer scan gives islands up to 110°
  and none from 115°. The slot sits at **118°** with its dimple at 170°: 1.50 from slot to dimple (verifier grid; 1.52 in padsv5), and the bump is
  over a cell for fin-ray and lattice. The earlier position at 57° (dorsal R 8) had the island.
- **Proximal print direction: on its back (+X down), not on its palm like GRIP-0200. My assumption, NOT yet
  confirmed by the user.** Palm down, the recessed face sits 2 mm above the bed. The ridge between the two slot mouths (z 80.1 …
  83.4) is then cut off from the rest of its layer and starts as an island: `islands.py` found z 2.0, 3 × 18 mm. On
  its back it has 0 islands, and on its sides 1. The verifier checks it in that direction (`ORIENT_OVERRIDE`). Whether
  Bambu warns "floating cantilever" on its back is not checked (no slice at concept stage).
- Phalanx bodies in the CAD: `proximal-thin_P`, `middle-slot_M`, `distal-thin_D` (concept copies, no part numbers).

## Walls (F1, built STL / generator polygons)

| Phalanx | Behind slot floors to a void (≥ 1.35) | Beside the undercut corners (≥ 1.35) | Behind the dimples (≥ 1.35) | Recess face to the first void (≥ 1.35) | Between own cuts and to the recess steps, 2D (≥ 1.2) |
|---|---|---|---|---|---|
| proximal | 1.69 / 6.40 | **1.35** (slot 0, lower corner) | 4.45 / 13.39 | **1.35** (step at z 76.2 over the crank-room top) | slot / slot 1.27; slot / dimple 1.23; dimple 0 / step 1.33 |
| middle | 1.50 | 1.53 / 1.39 | 9.75 | – | slot / dimple 1.26 |
| distal | 6.39 | 8.18 / 4.27 | 6.56 | 2.35 | slot / dimple 1.50 |

The proximal's two 1.35 values are exactly the 3-perimeter minimum. The step position was chosen for that.

## Comparison: thinner phalanges vs the v5_pads thin set

Order proximal / middle / distal. TPU mass comes from the CAD volumes (ρ 1.21). Push-out is per insert piece, the
sum of its bumps, 90A–95A, an **estimate** (`padsv5.bump_numbers`). Contact is an **estimate** (rigid flat / Ø30
cylinder 1 mm deep). The front faces do not move, so it is the same as the thin set.

| | F1 fin-ray (here) | P1 fin-ray (v5_pads) | F2b lattice B (here) | P2b lattice B (v5_pads) | F4 fin-ray two-part (here) | P4 (v5_pads) |
|---|---|---|---|---|---|---|
| Depth (mm) | **6.5 / 5 / 6** | 4.5 / 5 / 4 | **6.5 / 5 / 6** | 4.5 / 5 / 4 | 6.5 / 5 / 6 | 4.5 / 5 / 4 |
| TPU (g), total | 1.53 / 0.55 / 1.73 (3.8) | 1.31 / 0.55 / 1.59 (3.5) | 1.66 / 0.65 / 1.76 (4.1) | 1.50 / 0.65 / 1.72 (3.9) | as F1, in halves | as P1, in halves |
| Cells / ribs | 3 cells, 2 ribs / 1 cell / 5 cells, 4 ribs | same counts, shallower | 5 / 3 / 6 cells, period 7.45 / 7 / 7 | 5 / 3 / 8, period 7 / 6 / 6 | as F1 | as P1 |
| Contact flat / Ø30 (mm²) | 294/98/175 · 195/98/130 | same | same | same | as F1 | as P1 |
| Push-out per piece (N) | 4.3–9.5 / 2.5–5.4 / 5.0–10.8 | 4.6–9.8 / 2.5–5.4 / 5.0–10.9 | 10.8–23.3 / 2.5–5.4 / 4.8–10.3 | 7.8–17.0 / 2.5–5.4 / 5.0–10.8 | per half as F1 | per half as P1 |
| Bumps / slots | 2 / 1 / 1 | 2 / 1 / 1 | 2 / 1 / 1 | 2 / 1 / 1 | 2 / 1 / 1 per half | 2 / 1 / 1 per half |
| Min phalanx wall | 1.35 (proximal) | 1.39 (middle) | 1.35 | 1.39 | 1.35 | 1.39 |
| PIP range | full, −2 … 92.8 | full | full | full | full | full |
| Cost | new proximal + distal phalanges (new part numbers at the version stage) | v5b phalanges with slots cut | as F1 | as P1 | as F1, 6 prints | as P1, 6 prints |
| Checks | 20/20 | 19/19 | 20/20 | 19/19 | 20/20 | 19/19 |

What the comparison says:

- The proximal and the distal pads are 2 mm deeper (+44 % / +50 %) at the same curl, at the cost of two new phalanges.
  The middle is unchanged. This is research's 6 mm on the two big pads. Before, only the PIP-85 cap (P3) gave that.
- Both concepts now hold the distal with **one** bump and one slot (printability), 5.0–10.8 N. Fit and retention of a
  single distal slot: **NEEDS PRINT TEST**.
- F2b's proximal is the stiffest snap (10.8–23.3 N): its 7.45 period puts a shorter skin span under bump 0.
- The phalanx walls are at the 1.35 minimum in two places on the proximal, against 1.39 in v5_pads.

## Pictures

Teal = inserts, orange = phalanges with the recess and slots.

| Design | Pad face | Side | Curled (PIP 92) | Section |
|---|---|---|---|---|
| F1 fin-ray | ![](docs/F1_finray_straight.png) | ![](docs/F1_finray_side-straight.png) | ![](docs/F1_finray_curled.png) | ![](docs/F1_finray_sections.png) |
| F2b lattice B | ![](docs/F2b_lattice-sheet_straight.png) | ![](docs/F2b_lattice-sheet_side-straight.png) | ![](docs/F2b_lattice-sheet_curled.png) | ![](docs/F2b_lattice-sheet_sections.png) |
| F4 fin-ray two-part | ![](docs/F4_finray-split_straight.png) | ![](docs/F4_finray-split_from-below.png) | ![](docs/F4_finray-split_curled.png) | ![](docs/F4_finray-split_sections.png) |

F1 extras: [recess and slots without inserts](docs/F1_finray_recess-slots.png), [recess from the side](docs/F1_finray_recess-side.png),
[knuckle flexed + curled](docs/F1_finray_flexed-curled.png).

Closing animations (MCP 0 → 75°, PIP 0 → 92, ping-pong) are view files, not kept in git. `python3
articulated_finger/tools/gen_v5_pads.py --anim F1_finray F2b_lattice-sheet F4_finray-split` writes them to
`~/Documents/cad_view/articulated_finger_v5_pads_thin/` (`anim_<design>.gif` + `anim_all-pads.gif`).

## NEEDS PRINT TEST

- Everything in v5_pads' list: dovetail play 0.1, seat 0.1, snap bumps, grip, TPU 90A vs 95A.
- The thin proximal printed on its back (+X down): bed contact, overhangs, cantilever warnings.
- The thinner proximal (x depth 14 above z 76.2) and distal (tip R 6 on the palm side): stiffness and strength
  under grip load. The step at z 76.2 is a notch.
- The 1.35 walls at the proximal step and at slot 0's lower undercut corner as printed.
- The single distal slot and bump: does the distal insert stay put and not rock about the slot?

## Not checked

- No FEM: phalanx stiffness, stress at the recess step and the slot ridges; TPU behaviour as in v5_pads.
- No slicer run (concept stage); the recessed phalanges' printability (the step face is horizontal when the phalanx
  prints standing, a 2 mm ledge) is not sliced.
- The phalanges are concept copies of the v5b ones; v5a's servo variant and the v5 hand are not checked with them.

## Files

- Model: [`tools/padsv5.py`](../../tools/padsv5.py), envelope set `thinfinger` (`RECESSES`, `SLOTSETS['thinfinger']`).
- Generator: [`tools/gen_v5_pads.py`](../../tools/gen_v5_pads.py) `F1_finray F2b_lattice-sheet F4_finray-split` writes
  `cad/<design>.json`; `--pictures`, `--anim`.
- Verifier: [`tools/verify_v5_pads.py`](../../tools/verify_v5_pads.py) `<design>`; `--merge` writes
  [cad/pads_thin.verify.log](cad/pads_thin.verify.log).
- CAD: `cad/F1_finray`, `cad/F2b_lattice-sheet`, `cad/F4_finray-split` (`.json` / `.sc`).
