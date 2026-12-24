# desk_display v1: tilted puck (DESK-9001)

> [!WARNING]
> **Do not build v1; use [v2](../v2_lens-fit/README.md) (DESK-9002, lens fit).**
> The ring the display sits in does not fit the real board (user 2026-12-19: "the ring where the lcd needs to fit in does not fit"): v1's bore (Ø37.92) came from the board's STEP, which has no touch lens; the real lens is Ø38.51 (see v2's README). v1's script also no longer rebuilds on the current SolidCraft 0.70 (it fails at step 121, cut `CoverArmEndA2`, SMLib boolean, as on 0.68; see TOOLS.md), so its `.sc` and manual cannot be regenerated. This kit is kept as a record only.

A small round desk display for the **Waveshare RP2350-Touch-LCD-1.28** (LIB-0031, [SOURCE.md](../../base/waveshare_rp2350-touch-lcd-1-28/SOURCE.md)). The display shows info on the desk, tilted back 25° like a small round monitor. Three printed parts, no screws:

| Part | What it does |
|---|---|
| DESK-0001 bezel-puck | Round shell Ø44 × 9.7. A 0.9 mm lip (two perimeters) covers the display border. Bore for the board, snap groove inside, USB-C / SH1.0 lead notch at the bottom |
| DESK-0002 back-cover-puck | Snaps into the bezel with 3 arms that flex in the disc plane. 3 ribs press the board forward. 2 paperclip holes for BOOT / RESET |
| DESK-0003 base-tilt-25 | Wedge base with a socket that holds the puck at 25°, the USB-C plug pocket, a dovetail channel underneath (cable exit to the back; it is also the **module rail**, see [concepts/modules](../concepts/modules/README.md)), a ballast bore and 4 bump-on pockets |

![assembly](docs/DESK-9001_iso.png) ![section](docs/DESK-9001_section.png)

Section at x = 0: glass on the lip, board, ribs, cover; the USB-C plug pocket under the puck runs down into the bottom channel; ballast bore at the back.

## User decisions (2026-12-17)

- "Start a new project to create a housing for: <the TinyTronics link> I want it to show info on my desk".
- Shape: **tilted puck**. Power: **USB-C cable**, cable leaves at the back. Assembly: **snap-fit back + pin holes** for BOOT / RESET (the answers to the three questions).
- "Make it modular/extendable so it can have extra modules, for example to control the e-stop in the automated testing using hardware". The base's bottom channel is the module rail (layout A1 in the concept study). The modules themselves are concepts, not part of this kit.

## Spec (written before the build) and measured

Puck frame P: display centre at the bezel front, +Z out of the display, +Y up along it, USB-C at −Y. Desk frame W: Z up, −Y toward you, origin on the desk under the puck centre. Numbers come from `cad/DESK-9001.verify.log` and `eval`.

| Item | Spec | Measured / built |
|---|---|---|
| Board fit (PCB Ø37.5 + tab) | 0.2 per side | bore Ø37.92 about the PCB centre; nearest bezel–PCB 0.189 (polygon PCB), no overlap with any of the 217 STEP bodies (396 pairs, 0 unchecked) |
| Display seat | glass against the lip | bezel / glass distance 0.000 |
| Glass recess (touch to the edge) | ≤ 1.0 | 0.9 (lip = 2 perimeters, 0.9 grid), 45° window chamfer 0.8 |
| Window vs active Φ32.4 | not clipped at 25° viewing | window Ø33.6 at the glass, Ø35.4 at the front; worst margin 0.27 (display offset 0.13 + play 0.2); first clip 53° off-normal |
| Board retention | ribs on component-free spots | 3 × Ø2.4 ribs at r 15.5, 0.15 preload: overlap 2.0358 mm³ = computed exactly |
| Cover snap | PLA strain ≤ 2.5 % | arms 1.2 thick, 8.5 free length, 0.5 deflection over the barb: **1.25 %** |
| BOOT / RESET holes | Ø1.5–2 on the plungers | Ø1.8, axis to plunger centre 0.0002 mm (both); plunger 3.15 deep from the cover back; Ø1.0 paperclip path free |
| USB-C plug opening | ≥ 12 × 7 around the port | notch / pocket 18 × 7.6. A 12 × 7 × 22 overmould envelope clears all printed parts by ≥ 0.30. The lowest plug point is 6.6 above the desk (cable bend room) |
| Walls | ≥ 1.2 (lip 0.9 = 2 perimeters) | bezel at the groove 2.31, pocket to base front 1.82, cover 2.0, lip 0.9 |
| Puck in base | rests on the socket floor | gap 0.05 drawn (designed contact), 0.3 radial |
| Tipping, 2 N tap at the top of the image | factor ≥ 1.5 | see "Stability"; **factor 1.75 with ballast**, 0.73 without |
| Ballast | **REQUIRED** | without it the display tips (factor 0.73); minimum **11** × €2 coins (94 g) for factor 1.58 / µ 0.74; the bore holds 14 (factor 1.75, µ 0.67): fill it |
| Sliding | µ needed ≤ µ of the feet | µ needed 0.67 with ballast (silicone bump-ons assumed ≥ 0.75: **NEEDS CHECK**) |
| Islands (print pose) | none | 0 / 0 / 0 (`tools/islands.py`) |
| Envelope | compact | puck Ø44 × 9.7; base 54 × 108.3 × 45.9; puck centre 50 above the desk, top of the bezel 69.5 |
| Volume, base | | 110664.9 mm³ (closed solid; centre of mass y 19.5) |

**Why the puck sits 50 mm up:** the USB-C port points down along the display (−Y), and a straight plug with its strain relief (22 mm, **NEEDS CHECK**) needs room below the board before the cable can bend back. `HC` is computed from `plug_l` and `bend_z` in `gen_v1.py`. With a right-angle USB-C cable the base could be about 25 mm lower. That is a possible v2.

## Stability (2 N tap; assumptions are mine, NEEDS CHECK)

A finger tap of 2 N into the glass at the top of the image, 72 mm above the desk, pushes the display back. It tips about the rear feet (the flat tail moves them to y 78) and pushes it along the desk.

- Printed parts 51 g (the slicer's estimate for the plate; the verifier spreads it over the parts by volume), board 12 g (listing), plug + cable resting on the base about 8 g (my guess): 71 g.
- **Without ballast: it tips** (factor 0.73) and slides (it needs µ 1.18).
- **The ballast is required.** The verifier finds the minimum: **11 coins** (94 g) gives factor 1.58 and needs µ 0.74, just under the assumed 0.75. Fill the bore (14) for margin.
- **With the ballast bore full** (14 × €2 coins = 119 g, or steel discs ≤ Ø25.8): 190 g, factor **1.75**, it needs µ **0.67**. Use silicone or rubber bump-ons (µ about 0.7–1.0 on wood or laminate; my assumption).
- On a module or the safety box (clamped), the module carries it: see the concept study.

## Print

- Plates, sliced 2026-12-17 by `tools/plates.py` (Bambu Studio CLI, X2D 0.4, Textured PEI), output quoted: `..._plate1-petg_X1.3mf: 3 parts, PETG … ~51 g, ~81 min` and `..._test_plate1-pla_X1.3mf: 3 parts, PLA … ~51 g, ~73 min`. Files: `exports/plates/DESK-9001_assy-desk-display-puck_plate1-petg_X1.3mf` (PETG HF) and `exports/plates/DESK-9001_assy-desk-display-puck_test_plate1-pla_X1.3mf` (PLA test). No slicer warnings on either: a "floating cantilever" on the base, where the channel roof ran past the plug pocket, was fixed with a 45° lead (`BaseChannelLead`).
- Orientation (`print_orient.json`): bezel **front face down** (clean front, lip first, no supports); cover **back face down** (the snap arms flex in the layer plane); base **bottom down**. No supports.
- **PLA is fine for a test**: the snap arms reach 1.25 % strain (PLA yields at about 5 %). The cover may need a few clicks before it seats. PETG for the final kit.
- Sorting sheet: [docs/DESK-9001_assy-desk-display-puck_sort-sheet_A4.pdf](docs/DESK-9001_assy-desk-display-puck_sort-sheet_A4.pdf).

![plate](exports/plates/DESK-9001_assy-desk-display-puck_plate1-petg_X1.png)

## Print list

<!-- printlist:start -->
<!-- generated by tools/printlist.py; do not edit by hand -->
**3 prints from 3 STL files.** Quantities counted from the assembly `cad/DESK-9001_assy-desk-display-puck.json` (purchased parts left out). The `.3mf` and `.step` of each part are next to the STL.

| Qty | File (`exports/`) | Part | Material |
|---|---|---|---|
| 1 | `DESK-0001_bezel-puck_X1.stl` | BEZEL, ROUND PUCK, HOLDS 1.28 IN ROUND DISPLAY, SNAP GROOVE | PETG (PLA test), FDM |
| 1 | `DESK-0002_back-cover-puck_X1.stl` | COVER, BACK, PUCK, SNAP ARMS, PRESS RIBS, BOOT/RESET PIN HOLES | PETG (PLA test), FDM |
| 1 | `DESK-0003_base-tilt-25_X1.stl` | BASE, TILTED 25 DEG CRADLE, USB-C PLUG POCKET, BALLAST BORE, MODULE DOVETAIL CHANNEL | PETG (PLA test), FDM |
<!-- printlist:end -->

## Fastener BOM

<!-- fasteners:start -->
<!-- generated by tools/printlist.py from fasteners.json; edit that file -->
No fasteners: the back cover snaps into the bezel and the puck drops into the base. Bought extras (not fasteners): 4 self-adhesive bump-on feet 8 mm x ~2.5 mm (silicone or rubber), ballast REQUIRED (without it the display tips): 14 x EUR 2 coins or steel discs <= 25.8 mm filling the base bore (minimum 11, see the README), a USB-C cable with a straight plug whose overmould is <= 12 x 7 mm and <= 22 mm long (NEEDS CHECK).

<!-- fasteners:end -->

## Build plan

Directions: **+Z** up, **−Y** toward you (the display side), **+X** to your right. Steps 1–2 are on the table with the puck face down.

[![sort sheet](docs/DESK-9001_assy-desk-display-puck_sort-sheet_A4_p1.png)](docs/DESK-9001_assy-desk-display-puck_sort-sheet_A4.pdf)

| Part | Size (STL, mm) | How to recognise it |
|---|---|---|
| DESK-0001 bezel-puck | 44.0 × 44.0 × 9.7 | ring with the thin front lip and an 18 mm notch |
| DESK-0002 back-cover-puck | 37.5 × 38.1 × 5.9 | disc with 3 ribs, 2 tubes and 3 springy rim arms |
| DESK-0003 base-tilt-25 | 54.0 × 108.3 × 45.9 | wedge with a round socket and a long flat tail |

<!-- prep:start -->
<!-- generated by tools/prep.py from prep.json; edit that file -->
### Step 0: Preparation (mise en place)
Do this to the loose parts before step 1, so the build never stops for a knife or a missing part. Every fit and the snap are drawn, not printed: **NEEDS PRINT TEST**. (User 2026-12-19 on v1: "the ring where the lcd needs to fit in does not fit"; v2 is the fix.)
**NEEDS PRINT TEST:** this step-0 procedure (tools, checks, times) is new and has not been tried on a real build of this kit yet; note what fails or is missing and fix prep.json.
**Tools:** Flush cutter and a sharp deburring knife: brims, strings, first-layer lips; A straightened paperclip (Ø0.9 … 1.2): the BOOT / RESET holes and the barb release holes; One €2 coin, one bump-on foot, the USB-C cable (not in the base/README.md stock list (bought for this build)): test fits; 14 × €2 coins (at least 11), 4 bump-on feet 8 mm, tape: ballast and feet (step 4); The sorting sheet printed at 100 %: laying the parts out.
#### DESK-0001 bezel-puck ×1
- [ ] **Clean up:** brim off; deburr the lip's inner edge on the front (bed) face and the 18 mm notch's bed edges. Tool: flush cutter, deburring knife. Check: the snap groove is clean all round; the barb release holes in the side are open (paperclip).
#### DESK-0002 back-cover-puck ×1
- [ ] **Clean up:** brim off; deburr the back (bed) face edges. Tool: flush cutter, deburring knife. Check: the 3 snap arms and the 3 press ribs are whole.
- [ ] **Check:** the 2 BOOT / RESET paperclip holes (Ø1.8, in the guide tubes). Tool: straightened paperclip. Check: it passes right through each tube with no catch.
#### DESK-0003 base-tilt-25 ×1
- [ ] **Clean up:** brim off; deburr the bottom (bed) face edges, the channel mouth, the 4 bump-on pockets and the plug pocket's lower edge. Tool: flush cutter, deburring knife. Check: no lip at the channel or pocket edges.
- [ ] **Test-fit:** one €2 coin into the ballast bore, one bump-on into a pocket (backing on), the USB-C plug up its pocket from below. Tool: a coin, a bump-on, the USB-C cable. Check: the coin slides in flat; the bump-on sits; the plug overmould fits (≤ 12 × 7 × 22: NEEDS CHECK).
#### Ballast closure for step 4
- [ ] **Check:** tape (or a hot-glue gun warmed up, if you close the bore with a drop of hot glue) and the 14 coins ready. Tool: tape or hot-glue gun. Check: 14 coins (at least 11) counted.
#### Lay out
- [ ] **Lay out:** Lay every part on its outline on the sorting sheet ([PDF](docs/DESK-9001_assy-desk-display-puck_sort-sheet_A4.pdf), print at 100 %), the prepared ones with their checks done. Check: no outline is left empty.
![Step 0: the parts laid out, the ones with preparation work coloured and named](docs/build/step0_prep.png)
<!-- prep:end -->

1. **Board into the bezel.** Lay DESK-0001 face down (−Z) on a clean cloth. Drop the board in, display down (−Z), with its USB-C tab into the bezel's bottom notch. The glass rests on the lip. If you use the SH1.0 GPIO lead (for a module), plug it in now and lead it to the notch next to the USB-C port.
   ![step 1](docs/step1_board-into-bezel.png)
2. **Back cover.** Hold DESK-0002 with the ribs down (−Z) and the two tubes over the two buttons. Turn it so no arm sits at the notch. Press it straight in (−Z) until all three arms click into the groove. The ribs then press the board onto the lip. To take it off, push a paperclip into each small hole in the bezel side to press its barb in, and lever the cover out at the notch.
   ![step 2](docs/step2_back-cover.png)
3. **Puck into the base.** Push the puck into the base socket along the display axis (back and a little down, about +Y), with the notch at the bottom. It leans back on the socket floor.
   ![step 3](docs/step3_puck-into-base.png)
4. **Ballast and feet (the ballast is REQUIRED: without it the display tips over when you tap it).** The ballast bore opens at the back of the base (+Y). Push the 14 coins or steel discs into it, toward −Y, until the bore is full (at least 11; see Stability). Put a strip of tape over the bore, or a drop of hot glue (prepared in step 0: coins counted, tape or glue gun ready). Stick the 4 bump-ons into the pockets on the underside, pushing up (+Z).
   ![step 4](docs/step4_ballast-feet.png)
5. **USB-C cable.** Tip the display unit onto its back. From underneath, push the USB-C plug up the pocket (along the display, +Z-ish) into the board. Lay the cable in the bottom channel so it leaves at the back. Stand it up. The plug also keeps the puck in its socket.
   ![step 5](docs/step5_usb-cable.png)

**BOOT / RESET:** the two Ø1.8 holes in the back cover sit over the two buttons ("Key3" at the puck's +X side seen from the front, "Key4" at −X). Which one is BOOT is **NEEDS CHECK** on the board's silkscreen. A paperclip goes 3.15 mm in to reach the plunger. To flash, hold BOOT and press RESET briefly (prepared in step 0: both paperclip holes checked clear), or hold BOOT while plugging in. The USB-C port stays reachable: unplug the cable from below.

## Not checked

- **Real board vs the STEP**, all NEEDS CHECK: display stack thickness (STEP 1.55; the listing's 8 mm total suggests a thicker display, so the cover then sits up to ~1.6 mm further back and the ribs press harder), where the SH1.0 and battery connectors are (not in the STEP: the ribs and the lead path assume they are not under the ribs), which key is BOOT, whether the active area is concentric.
- Every fit and the snap: **NEEDS PRINT TEST**. That covers bore play 0.2, rib preload 0.15, snap catch 0.5, socket 0.3 radial, and the cover's release (paperclip in the release holes).
- USB-C plug size (12 × 7 × 22 assumed) and whether the cable can bend into the 5 mm channel: **NEEDS CHECK** with the real cable.
- Tap force 2 N, foot friction, coin mass, and the printed mass taken from the slicer: assumptions, **NEEDS CHECK**.
- The snap arms' insertion was not simulated (a rigid CAD model). Strain is analytic.
- No thermal check: the board runs at low power, and the cover has no vents.
- No insertion-path check for the puck into the socket, or for the plug from below (they are straight pushes along a free axis, by construction).

## Files

- Generator `../tools/gen_v1.py` (+ `board.py` measured interfaces), verifier `../tools/verify_v1.py` → `cad/DESK-9001.verify.log`, build plan `../tools/build_guide_v1.py`.
- `cad/DESK-9001_assy-desk-display-puck.json` (script, source of truth) / `.sc`.
- `exports/` STEP / STL / 3MF per part: the puck parts in the puck frame, the base in the desk frame.
