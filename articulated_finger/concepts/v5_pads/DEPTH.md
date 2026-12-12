# v5 TPU pads: how deep can the inserts be? (P3, concept)

User decision (2026-12-08): "Do both, also check if fingers can be thinner to allow for thicker pads".

Two ways to get past the thin P1/P2 depths (proximal 4.5, middle 5.0, distal 4.0 mm). Research starts the fin-ray
at 6 mm ([RESEARCH.md](RESEARCH.md) 3.1) and wants one lattice cell, about 6 mm, through the depth (3.2):

- **(a) Cap the curl:** stop the PIP short of v5's 92.8° so that 6 mm inserts clear each other in the fist.
- **(b) Thinner phalanges:** move the palm face of each phalanx inward under the insert, and grow the insert by the
  same amount. Its front face stays where it is, so the fist does not change and the full curl is kept.

## (a) Reduced curl: PIP cap

Method: `padsv5.fist_check`, a 2D model in the plane of flexion. The insert envelopes are checked against the other
phalanges' palm-side outlines and against each other, with a 0.4 mm gap. PIP is sampled from −2.48° to cap + 0.5°,
with DIP coupled through v3's link. All three inserts are 6 mm deep (the `deep6` set in padsv5.py).

| PIP cap (deg) | 6/6/6 mm inserts in the fist |
|---|---|
| 92.8 (v5) | collide: proximal / distal inserts from PIP 89.2 |
| 90 | collide: proximal / distal from PIP 88.5 |
| 88 | collide at 88.5 (proximal / distal, middle / distal) |
| **86** | clear |
| **85 (chosen, 1° margin)** | clear |

Chosen cap: **PIP 85°** (crank 56.16° instead of 59.47°). At the cap the DIP reaches 76.1° instead of 83.4°. The
fingertip closes about 8° less, so a pen-size object (D < ~10) is held less deeply. **NEEDS PRINT TEST** to see whether
that matters.

How the cap would be made (concept, not modelled, v5b not changed): a small stop block on the crank plate
(GRIP-0205 / 0206 position) that lands on the proximal's web 3.3° of crank earlier than today's knuckle stop. In
v5b's manual brick the same could be a lever stop. In the CAD the sub-version only sets the CRANK joint limit (and the
PIP / DIP follower limits) to the cap, and the verifier checks everything up to it.

Built and checked: `P3_finray-deep6` and `P3_lattice-sheet-deep6`, numbers in [README.md](README.md) and
[cad/pads.verify.log](cad/pads.verify.log).

## (b) Thinner phalanges

Method: [`tools/depth_v5_pads.py`](../../tools/depth_v5_pads.py) ray-casts the v5b phalanx STLs (GRIP-0200 X3 (re-run 2026-12-10; X2 before),
GRIP-0201 X1, GRIP-0202 X1, design frame, no slot). It uses rays along +X over y −8.8 … 8.8 × z across the insert band,
and on the distal tip round, rays toward the tip centre. The wall from the palm face to the first void (pin hole, link
slot, crank room, sweep channel) gives the possible recess:

`s = wall − 1.35 (3 perimeters) − slot depth (inside the slot band only)`

The minimum is taken over the band. The knuckle rounds lie outside the band and are not touched. The picture shows the
minimum over y along the band: [docs/DEPTH_recess.png](docs/DEPTH_recess.png).

| Phalanx | x depth now | Insert band | Smallest wall to a void | Limited by | Possible recess s | Insert depth: thin → with recess |
|---|---|---|---|---|---|---|
| proximal | 16 | z 71 … 92 | 1.78 at z 71 … 75 (y −3.9) | crank room (the crank plates swing inside the proximal, x > −6.2; its top face at z 74.84) | **0.43** over the whole band; 8.3 above z 75 along X, but see the note below | 4.5 → 4.9 (whole band) or 6.5 above z 76.2 |
| middle | 16 | z 114.5 … 123.5 | 2.85 under the slot at z 120 (1.56 beside it) | DIP-link sweep void (x −4.2 … −5.8) | **0.15** | 5.0 → 5.15 (nothing) |
| distal | 16 | tip round 45 … 180°, straight palm z 138.9 … 144.5 | 13.6 (solid tip) | no v5 feature; the limit is the tip's own size and stiffness | 11.7 (geometry only; one distal slot, re-run 2026-12-11) | 4.0 → limited by judgement, see below |

What this means:

- **Middle: no.** The DIP-link sweep runs 1.5 mm behind the slot floor. Its insert stays at 5.0 (6.0 needs the cap).
- **Proximal: yes, above z 76.2.** Below z 75 the crank room leaves 1.78 of palm wall. Rays along X miss the crank
  room's **top face** (z 74.84, for x > −6.22): a face recessed from z 75 would sit 0.16 over it. The step is
  therefore at **z 76.2** (1.35 over the room top; user approved 2026-12-10). The proximal steps its palm face in by
  2 mm from z 76.2 to 92, with the insert's back face stepping with it. The insert then gets 6.5 mm above the step and
  keeps 4.5 at the bottom end. Both slots (floors at z 78.65 and 84.8) sit in the deep part.
- **Distal: yes.** The tip is solid. A 2 mm recess of the palm half of the tip round and the straight palm part
  (tip x depth 16 → 14) gives a 6.0 mm insert. The 2 mm is my choice (assumption): it keeps the tip at 14 mm, close
  to the proximal's 14 there. More is geometrically possible.

So with **proximal −2 (above z 76.2), distal −2, middle unchanged**, the inserts become **6.5 / 5.0 / 6.0 mm at the full
v5 curl (PIP 92.8)**. That is research's 6 mm on the two big pads without a cap. The cost is new proximal and distal
phalanges (new part numbers, a new version). Only the band is recessed; the joints, pins, link slots, crank room and
stops are not touched. Not modelled: the stiffness of the thinner phalanges and the step's stress.

**Built as a concept (2026-12-10): [`../v5_pads_thin/`](../v5_pads_thin/README.md)** (F1 fin-ray, F2b lattice sheet,
F4 fin-ray two-part; CAD check in [`../v5_pads_thin/cad/pads_thin.verify.log`](../v5_pads_thin/cad/pads_thin.verify.log)).
There, as in v5_pads, the distal keeps one slot (printability, user decision 2026-12-10). It sits at 118° on the
recessed R 6 round: island-free from about 115°, slot to dimple 1.50.

## Recommendation (mine)

Build (b) as the next version if 6 mm pads test better than 4–5 mm ones. It keeps the full curl. (a) is the quick
test: the same phalanges plus a crank stop. First print P1 and P3_finray-deep6 side by side and compare grip on the
same objects; that settles whether the extra 1.5–2 mm is worth a new phalanx pair. **NEEDS PRINT TEST**.
