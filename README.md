# cad_models

3D-printable robot parts and mechanisms, designed in SolidCraft as **parametric command scripts**. Every model is a JSON script that SolidCraft replays to build the design and its STEP / STL / 3MF exports. Most parts are for the [SO-101](https://github.com/TheRobotStudio/SO-ARM100) robot arm and a JeTank robot.

![Strandbeest gripper v2: two mirrored Jansen-linkage fingers driven by one servo](strandbeest_gripper/v2_dual-finger/docs/GRIP-9003_assy-dual-finger_iso.png)

## Products

| Product | What it is | Status |
|---|---|---|
| [base](base/README.md) | General CAD files reused across projects. Feetech SCS0009 micro servo and STS3215 (the SO-101 servo): models with measured interfaces, datasheet cross-checks and placement matrices | reference |
| [desk_display](desk_display/README.md) | Desk info display housings for the Waveshare RP2350-Touch-LCD-1.28 round touch board: [v1](desk_display/v1_tilted-puck/README.md) a snap-together puck tilted 25° on a weighted base, USB-C from below, BOOT/RESET pin holes; [module concepts](desk_display/concepts/modules/README.md) (stack / side / back, e-stop safety box) | v1 X1, CAD-checked, not printed yet; modules concept |
| [finray_tests](finray_tests/README.md) | Hand-driven test rigs for fin-ray fingers (TPU 90A): [v1](finray_tests/v1_parallel/README.md) parallel thumb-screw gripper with five finger designs; [v2](finray_tests/v2_multi-actuation/README.md) one base with swappable actuation modules (parallel, pull the inner root corner) sharing the same pinned-root fingers; [v2b](finray_tests/v2b_c-socket/README.md) C-socket root test | X1, CAD-checked, not printed yet |
| [fit_coupons](fit_coupons/README.md) | Labelled hole-size test coupons: [v1](fit_coupons/v1_metal-hardware/README.md) for the v5m metal-hardware finger (dowel press / turning, M2 thread and insert, PT screw, bushing bore, Ø6 shaft press, bed-edge chamfer, TPU pad slot) | X1, CAD-checked, not printed yet |
| [grasp_validation](grasp_validation/README.md) | Grasp test bench, build stages 1–2 (GRIP-9015): sensor hub box, calibration kit, DR-1a dovetail receptacle and 30 mm split artifacts (pinch block, wrap cylinder) | X1, CAD-checked, not printed yet |
| [gripper_tester](gripper_tester/README.md) | Bench baseplate with a dovetail slide for swapping SO-101 grippers, plus a mount for the servo board: v1 Waveshare, [v2](gripper_tester/v2_fe-urt2/README.md) Feetech FE-URT-2 | X1, CAD-checked |
| [gripper_tips](gripper_tips/README.md) | Red snap-on calibration tips for the two SO-101 gripper jaws: [v1](gripper_tips/v1_full-cap/README.md) full cap, [v2](gripper_tips/v2_open-inside/README.md) outside only | X1, CAD-checked |
| [lidar_holder](lidar_holder/README.md) | Riser that mounts an RPLIDAR C1 on the JeTank | X1, CAD-checked |
| [articulated_finger](articulated_finger/README.md) | Single 3-joint test finger on the tester dovetail, hand-driven first, then an SCS0009: three printable test versions, [v1](articulated_finger/v1_raptor-cord/README.md) (C5 Raptor cord + elastic), [v2](articulated_finger/v2_rod-fourbar/README.md) (C6 horn rod + crossed four-bar links, built) and [v3](articulated_finger/v3_inner-links/README.md) (v2's drive with every link inside the finger), three printable wave (side-to-side ±20°) versions [v4a yoke](articulated_finger/v4a_wave-yoke/README.md) / [v4b knuckle](articulated_finger/v4b_wave-knuckle/README.md) / [v4c turntable](articulated_finger/v4c_wave-turntable/README.md), and a three-motion finger (bend at the base, curl, sway) on a differential knuckle: [v5a servo](articulated_finger/v5a_differential-servo/README.md) (3 SCS0009) and [v5b manual](articulated_finger/v5b_differential-manual/README.md) (fully printed, hand levers), plus seven [concepts](articulated_finger/concepts/README.md) (massing): C1 geared, C2 push-pull spine, C3 rolling contact, C4 OpenHand flexure, C5 Raptor cord, C6 Amazing rod + four-bar, C7 C5 + TPU fin-ray pads | v2 built (links in the way of grasping) → v3 printed and assembled (works by hand); v4a/v4b/v4c wave versions X1 (GRIP-9023/9024/9025), CAD-checked, not printed (v4b skipped, superseded by v5); v5a/v5b X1 (GRIP-9027/9028), CAD-checked, not printed yet |
| [phone_holder](phone_holder/README.md) | Tripod holder for a bare iPhone SE (2nd gen): [v1](phone_holder/v1_se2-clamp/README.md) one-piece PETG snap-in cradle with two printed 1/4"-20 UNC camera threads (portrait and landscape), camera, buttons and port clear | X1, CAD-checked, not printed yet |
| [storage_drawers](storage_drawers/README.md) | Stackable shelves (top = drawer lid) with slide-out Gridfinity drawers that click shut, plus a spacer for taller drawers; fits the iFixit Manta case: [v1](storage_drawers/v1_gridfinity/README.md), [v2](storage_drawers/v2_loose-fit/README.md) looser drawer with a hook handle | v1 printed (drawer stuck); v2 X1, CAD-checked |
| [strandbeest_gripper](strandbeest_gripper/README.md) | Gripper built from Theo Jansen's Strandbeest leg. Fourteen versions: one finger (v1), a two-finger feeder (v2), three long-jaw variants (v3a/b/c), a hand-operated thumb-wheel version (v4), v4a with all pins printed, v4b, fully printed with one-piece snap pins (39 parts, built and working), v5 with parallel jaws on twin legs, labelled parts and an illustrated manual, v6, the same made compact with mirrored legs and long jaws, and v7, v6 sandwiched between a base and top plates so the axes no longer bend, and v8, the same jaw motion from four-bar legs (37 prints instead of 96), and v8b, v8 with the idlers on solid frame posts (fixes an idler lifting off its pin), and v9, v8b made small (RJ45-size jaws) to bolt onto the SO-101 gripper, driven by its own STS3215 | X1, CAD-checked, not printed yet |

"CAD-checked" means the kinematics, fits and collisions were verified in SolidCraft by the scripts in the repo. Nothing in an X1 has been printed and measured yet.

## Printing

Ready-to-print files are in each product's `exports/` folder (or `<version>/exports/` for products with several versions). The file name tells you what the part is:

```
GRIP-0015_link-j-hub_X1.stl
└─ part no.└─ name   └─ revision (X1 = first unreleased print iteration)
```

- **Materials:** use PETG or ASA for loaded parts and parts next to servos; PLA is fine for fit checks.
- **What to print and buy:** each product (or version) README has a **print list** (how many of each STL file) and a **fastener BOM** (shopping list of screws, nuts, washers and inserts, plus where each one goes).
- **Ready-to-slice plates:** `exports/plates/*_plate<N>-<material>_<REV>.3mf` in each folder has every printed part in the right quantity, laid flat and packed on a 256 × 256 mm bed. TPU parts always get their own plate. Open it directly in Bambu Studio (or Orca/Prusa), check the orientation and slice. A PNG of the layout sits next to it. Generated by `tools/plates.py` (`--bed 180` for an A1 mini).
- **Sorting sheet:** `docs/*_sort-sheet_A4.pdf` in each folder: every part's 1:1 outline with its part number and quantity. Print it on A4 at 100 % and sort the printed parts onto it before building (`tools/sortsheet.py`).
- **Print settings and hardware:** each README lists print orientation, screws, inserts and assembly order.
- **All parts:** [PARTS.md](PARTS.md) lists every part number with its name, folder and material.

## Getting the files

The binary files (`.sc`, `.step`, `.stl`, `.3mf`, `.png`) are stored with **Git LFS**. Install it before cloning:

```bash
git lfs install
git clone git@github.com:kvgork/cad_models.git
```

Without LFS you get small pointer files instead of models.

## Editing and rebuilding

Requires SolidCraft **0.30.1** (`solidcraft-cli`); see [TOOLS.md](TOOLS.md).

```bash
tools/build.sh                                   # rebuild every part and its exports
tools/build.sh finray_tests                      # one product
tools/build.sh strandbeest_gripper/v2_dual-finger  # one version of a product
tools/build.sh --assemblies                      # also run the fit-check overlays (slow)
```

- **The `.json` script is the source of truth.** Change parameters there, or in the Python generator for the strandbeest gripper, then rebuild. Never hand-edit exports.
- **Mechanisms have verification scripts.** For example, `python3 strandbeest_gripper/tools/verify_dual.py` drives the joints, checks the kinematics against the analytic model and sweeps for collisions.

## Layout and naming

```
<product>/
  README.md                         what it is, interfaces, print notes, hardware
  cad/<PN>_<name>.json              command script = source of truth (parametric)
  cad/<PN>_<name>.sc                built design (open in SolidCraft); regenerated
  cad/<PN>_<name>.check.json        fit / clearance check on top of a part
  exports/<PN>_<name>_<REV>.{step,stl,3mf}   generated print / exchange files
  tools/                            generators and verification scripts (if any)
<product>/v<N>_<name>/              products with several design versions: one complete
                                    folder per version (README, cad/, exports/, docs/)
lib/<group>/<LIB-NNNN>_<name>.*     third-party vendor models (read-only) + SOURCE.md
tools/build.sh, tools/parts.py      build script; PARTS.md reader
PARTS.md   TOOLS.md   CLAUDE.md     part register · pinned tools · conventions for AI-assisted work
```

**Part numbers:**
- `<PROJ>-<NNNN>`, where PROJ is `GRIP` (gripper R&D), `SO101`, `JTNK` (JeTank) or `LIB` (vendor).
- 0001–8999 are parts and 9000–9999 are assemblies.
- A change that keeps fit gets a new revision (`X2`…, then `A`, `B` at release). A change that breaks fit gets a new number.

## License

My own designs, scripts and documentation are released under the **MIT License**: see [LICENSE](LICENSE). The vendor models in `lib/` keep their own licenses, listed in each `lib/<group>/SOURCE.md`:
- SO-ARM100 and STS3215 models: Apache-2.0, from TheRobotStudio.
- RPLIDAR C1 model: SLAMTEC vendor terms.
