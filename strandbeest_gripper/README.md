# strandbeest_gripper: Jansen-linkage (Strandbeest) gripper

Theo Jansen's leg ("holy numbers") × 0.4 on an STS3215 servo, used as a gripper finger. The flat bottom of the foot loop clamps and carries an item, and the lift releases it. Design background: vault `05-Wiki/research/2026-11-06-strandbeest-jansen-linkage-grippers.md`.

## Versions: one folder each

Each version folder holds its own `cad/` (generated command script + built `.sc`), `exports/` (a **complete print kit**: every part that version needs, including parts shared with other versions), `docs/` (pictures) and `README.md` (assembly, hardware, checks).

| Folder | Picture | Assembly | What | Generator / check |
|---|---|---|---|---|
| [v1_single-finger](v1_single-finger/README.md) | <img src="v1_single-finger/docs/GRIP-9002_assy-single-finger_iso.png" width="180" alt="v1_single-finger"> | GRIP-9002 assy-single-finger | one finger pinching against a fixed anvil (crank −63…+66°, hard stops) | `tools/gen_finger.py` / `tools/verify_finger.py` |
| [v2_dual-finger](v2_dual-finger/README.md) | <img src="v2_dual-finger/docs/GRIP-9003_assy-dual-finger_iso.png" width="180" alt="v2_dual-finger"> | GRIP-9003 assy-dual-finger | two mirrored fingers, continuous rotation: clamp → pull 19.9 mm → release (feeder) | `tools/gen_dual.py` / `tools/verify_dual.py` |
| [v3a_pivot-jaws](v3a_pivot-jaws/README.md) | <img src="v3a_pivot-jaws/docs/GRIP-9004_assy-pivot-jaws_iso.png" width="180" alt="v3a_pivot-jaws"> | GRIP-9004 assy-pivot-jaws | v2 + 25 mm jaws on pivots at the feet | `tools/gen_v3.py a` / `tools/verify_v3.py a` |
| [v3b_twin-legs](v3b_twin-legs/README.md) | <img src="v3b_twin-legs/docs/GRIP-9005_assy-twin-legs_iso.png" width="180" alt="v3b_twin-legs"> | GRIP-9005 assy-twin-legs | v2 + a second leg per finger: 91 mm jaws that translate without turning | `tools/gen_v3.py b` / `tools/verify_v3.py b` |
| [v3c_rigid-nose](v3c_rigid-nose/README.md) | <img src="v3c_rigid-nose/docs/GRIP-9006_assy-rigid-nose_iso.png" width="180" alt="v3c_rigid-nose"> | GRIP-9006 assy-rigid-nose | v2 + short rigid noses on the pads | `tools/gen_v3.py c` / `tools/verify_v3.py c` |
| [v4_thumb-wheel](v4_thumb-wheel/README.md) | <img src="v4_thumb-wheel/docs/GRIP-9007_assy-thumb-wheel_iso.png" width="180" alt="v4_thumb-wheel"> | GRIP-9007 assy-thumb-wheel | v3a **operated by hand**: no servo, a knurled thumb wheel drives it (1 wheel turn = 2 crank turns); printed parts + M3 screws | `tools/gen_v3.py h` / `tools/verify_v3.py h` |
| [v4a_printed-pins](v4a_printed-pins/README.md) | <img src="v4a_printed-pins/docs/GRIP-9008_assy-printed-pins_iso.png" width="180" alt="v4a_printed-pins"> | GRIP-9008 assy-printed-pins | sub-version of v4 for a functional test: **every fastener printed** (Ø3 pins with press-on caps, printed J1 shoulder pin, no washers); nothing to buy | `tools/gen_v3.py p` / `tools/verify_v3.py p` |
| [v4b_snap-pins](v4b_snap-pins/README.md) | <img src="v4b_snap-pins/docs/GRIP-9009_assy-snap-pins_iso.png" width="180" alt="v4b_snap-pins"> | GRIP-9009 assy-snap-pins | v4 fully printed with the **fewest parts**: one-piece snap pins (split barbed tip, no caps), printed J1 shoulder pin; 39 prints, nothing to buy, one ready-to-slice plate | `tools/gen_v3.py s` / `tools/verify_v3.py s` |
| [v5_parallel-jaws](v5_parallel-jaws/README.md) | <img src="v5_parallel-jaws/docs/build/step8_done_top.png" width="180" alt="v5_parallel-jaws"> | GRIP-9011 assy-parallel-jaws | v4b + v3b twin legs: **jaws stay parallel** (v4b jaws were loose on one pin; v4b built and working, 2026-11-10); fully printed, every part but the pins labelled; 73 prints, full illustrated manual | `tools/gen_v3.py 5` / `tools/verify_v3.py 5` |
| [v6_mirror-legs](v6_mirror-legs/README.md) | <img src="v6_mirror-legs/docs/build/step8_done_top.png" width="180" alt="v6_mirror-legs"> | GRIP-9012 assy-mirror-legs | v5 made compact: **leg B mirrored**, back to back with leg A (Z20 idler instead of Z60), 135 mm jaws on a pin + 54 mm slot, still parallel; whole assembly −37 % area, one print plate | `tools/gen_v3.py 6` / `tools/verify_v3.py 6` |
| [v7_sandwich](v7_sandwich/README.md) | <img src="v7_sandwich/docs/build/step10_done_iso.png" width="180" alt="v7_sandwich"> | GRIP-9014 assy-sandwich | v6 with **every fixed axis held top and bottom** (v6's axes bent): two top plates on pillars, crank arms on top (J1 pressed into gear and arm), G split into a base post (b-d-e) and a top-plate stub (C), knob on the top plate; links re-layered (6 + arm layer), all pins with 2 flats; 96 prints, 2 plates | `tools/gen_v7.py` / `tools/verify_v3.py 7` |
| [v8_four-bar](v8_four-bar/README.md) | <img src="v8_four-bar/docs/build/step9_done_iso.png" width="180" alt="v8_four-bar"> | GRIP-9016 assy-four-bar | v7 **simplified**: each Jansen leg replaced by a robust-fit **four-bar** (eccentric crank gear, coupler, rocker) with the same jaw opening, clamp gap and flat clamp stroke; 6 gears instead of 9, one top plate on the 4 rocker columns, double-D crank shafts held in base and plate; **37 prints** (v7: 96), 97 × 135 × 37 mm | `tools/fourbar.py` + `tools/gen_v8.py` / `tools/verify_v8.py` |
| [v8b_idler-post](v8b_idler-post/README.md) | <img src="v8b_idler-post/docs/build/step9_done_iso.png" width="180" alt="v8b_idler-post"> | GRIP-9019 assy-four-bar-idler-posts | v8 with the **Z24 idlers on solid Ø8 frame posts** and a Ø10 cap-head snap pin (v8 build: an idler lifted off its D3 pin and jumped teeth, so one finger stopped); 3 new parts (frame, idler, cap pin), everything else v8 | `tools/gen_v8.py b` / `tools/verify_v8.py b` |
| [v9_so101-servo](v9_so101-servo/README.md) | <img src="v9_so101-servo/docs/build/done_iso.png" width="180" alt="v9_so101-servo"> | GRIP-9026 assy-strandbeest-so101 | v8b made **small enough for the SO-101 wrist** and **driven by the SO-101 gripper's own STS3215** (hub on the horn = crank A1, L bracket on the follower wall); new four-bar fit with the real part sizes, Z33/Z19 m0.8 gears, D4 shafts; sized for RJ45 plugs: jaw gap 10 … 17.25 mm, 10.6 mm pull stroke; frame 60 × 96 (−56 %), 37 prints | `tools/fourbar9.py` + `tools/gen_v9.py` / `tools/verify_v9.py` |
| [v9b_so101-housing](v9b_so101-housing/README.md) | <img src="v9b_so101-housing/docs/build/done_iso.png" width="180" alt="v9b_so101-housing"> | GRIP-9038 assy-strandbeest-so101-housing | v9's mechanism unchanged on a **printed housing GRIP-0313 that replaces the SO-101 gripper body** (follower LIB-0005 + moving jaw left out): stock roll-horn interface (D20 recess, 4 × M3 on D14), holds the gripper STS3215 (horn axis = crank A1), carries the frame tab directly (no L bracket); also screws straight onto the tester adapter GRIP-0002; 37 prints | `tools/gen_v9b.py` / `tools/verify_v9b.py` |
| [concepts/v10_tpu-pads](concepts/v10_tpu-pads/README.md) | <img src="concepts/v10_tpu-pads/docs/build/option_ribs.png" width="180" alt="v10_tpu-pads"> | GRIP-9042 assy-strandbeest-tpu-pad-test | **Concept for v10: TPU grip pads** on the v9b jaws, recessed so the clamp gap stays 10.0 … 17.25; pads slide into a dovetail pocket from the top and click in; 3 surfaces compared (ribs across the pull, slicer gyroid lattice as GRIP-0251, dimples); test kit = 2 recessed PETG jaws that drop into the built v9b + 3 TPU pad pairs, 8 prints | `tools/padsv10.py` + `tools/gen_v10_pads.py` / `tools/verify_v10_pads.py` |

**File names.** Files are `<part number>_<name>`, for example `exports/GRIP-0015_link-j-hub_X1.stl`, and the names come from `PARTS.md`. Components in the GUI browser carry the same name plus `_F1`/`_F2` for the finger (and `B` for v3b's second leg).

**Building.** Every assembly is generated by a Python script in `tools/`, then built:

```bash
python3 strandbeest_gripper/tools/gen_dual.py            # writes v2_dual-finger/cad/GRIP-9003_assy-dual-finger.json
tools/build.sh strandbeest_gripper/v2_dual-finger         # builds the .sc and the exports
python3 strandbeest_gripper/tools/verify_dual.py          # acceptance checks
```

**Link lengths vs jaw opening and stroke.** `python3 strandbeest_gripper/tools/jaw_relations.py` derives these from the kinematics:
- clamp gap = D − 183.7·S − w;
- max gap = D − 138.8·S − w;
- opening = 44.9·S;
- feed stroke ≈ 50·S.

Here S is the link scale, D the crank-to-crank distance and w the jaw width. The script also gives the sensitivity to each link (see [v5](v5_parallel-jaws/README.md#link-lengths-vs-jaw-opening-and-feed-stroke)).

`tools/` is shared by all versions:
- `jansen.py`: kinematics; asserts the published reference.
- `fourbar.py`: v8's four-bar leg; asserts it keeps the v7 jaw motion (opening, stroke, flatness, and flatness with ±0.1 mm length errors).
- `fourbar9.py`: v9's small leg (fit with the hardware sizes as constraints); asserts opening, stroke, flatness, transmission angle and the servo range.
- `layers.py`: works out the layer stack.
- `gen_*.py` / `verify_*.py`: one generator and one check script per version.

**Moving it in SolidCraft.** Open the version's `cad/*.sc`, then drive `O_crank` (v1), `O1_crank` (v2/v3) or `W_wheel` (v4, v4a, v4b, v5, v6, v7) or `O_A1` (v8, v9), or drag the crank or wheel.

## v3: long jaws in +x (three variants). X1, not printed yet — NEEDS PRINT TEST

**Why the v2 pads are cylinders.** The foot plate (g-h-i) turns about 30° while the pads are clamped. A round pad centred on F doesn't care about that, but a rigid jaw does: its tip swings with the foot. For a 10 mm rigid extension the tips would cross into each other by up to 10 mm (`tools/gen_v3.py` explains this). v3 answers this three ways, each built on the v2 base.

**Jaw direction.** "+x" for the jaws is the gripper's own **stroke axis**, the direction the pads travel while clamped, which is 11.6° off the servo's x axis. Only along this axis do the two mirrored jaws stay parallel to each other.

| | v3a pivoting jaws | v3b parallel twin legs | v3c short rigid nose |
|---|---|---|---|
| Jaw | 25 mm beyond F, Ø11 wide, on top of the stack (z 54.2–62.2) | 91 mm, pinned at both feet, 30 mm overhang past leg B, on top of the stack | the pad grows a 5 mm nose (tip Ø6), recessed 1.7 mm |
| Keeps the faces parallel by | contact: each jaw turns freely on its pin at F and lines up with the item | geometry: leg B = leg A shifted 50 mm and geared to the same crank angle, so the jaw translates without turning | not at all: the nose swings with the foot |
| Gap along the jaw while clamped | 1.53 mm, the same at root and tip | 1.53 mm, the same at root and tip (within 0.004 mm over 80 mm) | nose tips close from 6.0 to 1.3 mm along the stroke; pads stay at 1.53 mm |
| Extra parts | 2 F-hub triangles, 2 jaws | 2 F-hub triangles + 2 extra legs, 2 crank gears, 2 Ø60 idlers, 2 jaws, bigger frame | 2 triangles with a nose |
| CAD stand-in | a parallel relation to a hidden reference (`jaw_ref`) holds the jaws as the item would | exact | exact |
| Main risk | jaws flop when empty; the pivot must allow ~30° during the clamp and 65° over a full turn | size (4 legs, 2 big idlers); the parallelogram jaw rides in a 2 mm slot at leg B so tolerances can't bind it | grips only near the end of the stroke; a longer nose needs more recess and stops gripping (recess needed: 5 mm nose 1.7 mm, 8 mm 5.3 mm, 12 mm 11.1 mm) |

### Checks (`tools/verify_v3.py`)

| Check | v3a | v3b | v3c |
|---|---|---|---|
| Result | 16/16 PASS | 22/22 PASS | 11/11 PASS |
| Full turn: every step moved, no conflicts | ✓ | ✓ | ✓ |
| Joint traces vs `jansen.py` | 0.0016 mm | 0.0016 mm | 0.0016 mm |
| Jaw orientation over a full turn | 0.0000° | ≤ 0.003° | — |
| Jaw gap at root vs tip | identical (0.0000 mm) | identical (0.004 mm) | — |
| Clamp gap / opening / pull stroke | 1.53 / 19.5 / 19.9 mm | 1.53 / 19.5 / 19.9 mm | pads 1.53 mm; nose tips 1.27–6.02 mm |
| Gear meshes (one tooth pitch fine + full turn every 10°) | 0.141 mm | 0.141–0.142 mm (7 meshes) | 0.141 mm |
| Collision sweeps over a full turn (every pair of printed parts) | all ≥ 0.5 mm | all ≥ 0.5 mm | all ≥ 0.5 mm |

### Hardware on top of v2

- **v3a:** 2 × M3×30 + nyloc as the jaw pivots at F (up through g-h-i, the F hub and the jaw).
- **v3b:** all of v2's leg hardware a second time for the two B legs, plus:
  - 2 × M3×14 + nyloc for the Ø60 idler axles;
  - 2 × M3×12 + thin nut for the crank B axles;
  - 4 × M3×30 + nyloc at the jaw pins: the bore at leg A and the slot at leg B.
- **v3c:** none extra.
