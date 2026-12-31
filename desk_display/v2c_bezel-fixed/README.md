# desk_display v2c: v2 with the fixed bezel (DESK-9004)

v2 of the tilted desk display for the **Waveshare RP2350-Touch-LCD-1.28** ([v2_lens-fit](../v2_lens-fit/README.md), DESK-9002) with its bezel DESK-0004 replaced by the v2b fit bezel the user picked ("0 was best", 2026-12-26): **DESK-0013 bezel-tab-pocket**. Everything else is the v2 kit, unchanged and with the v2 part numbers. v2 and v2b are left as they were.

**Why:** the printed v2 bezel DESK-0004 X1 would not take the board (user 2026-12-25: the screen "can only go in for a bit but not fully"). Likely cause (not confirmed on the board; the user's test only says rib 0 was best): the PCB's USB tab is wider in Waveshare's dimension drawing than in the vendor STEP, so its corners hit the bezel wall. The v2b fit kit ([v2b_bezel-fit](../v2b_bezel-fit/README.md), DESK-9003) repeated the real bezel 4 times with a tab pocket and crush ribs +0.05 / 0 / −0.05 / −0.10. **User result (2026-12-26): "Tested the desktop display envelopes and 0 was best"**, so crush 0 (DESK-0010) is the fix.

**DESK-0013 = DESK-0010 without its fit-test label.** Same generator calls in the same order (`gen_v2.bezel()` with `rib_crush` 0, then `gen_v2b.cut_tab_pocket()`); only the debossed "0" and its flat facet on the side wall are left out. The verifier proves it: same volume as DESK-0010 built without its label (4071.7831 mm³ = DESK-0010's 4001.6422 + its label 70.1409) and the same 35 script commands.

| Part | What it does |
|---|---|
| **DESK-0013 bezel-tab-pocket** (new) | Round shell Ø46. The Ø39.01 bore fits the Ø38.51 lens with 6 crush ribs whose tips sit on the nominal lens (Ø38.51 across the tips, crush 0); the 0.9 lip seats on the lens shoulder. **USB tab pocket** at the bottom (the drawing tab merged with the STEP tab, + 0.3), from the back face to the lens back plane. Wide FPC notch at the top, snap groove, release holes |
| DESK-0005 back-cover-spring (v2) | Snaps in with 3 arms. 4 spring tongues with nubs press the PCB forward over the whole thickness range. 2 paperclip holes with guide tubes over BOOT / RESET |
| DESK-0006 base-tilt-25-d46 (v2) | Base tilted 25° with a Ø46 socket. Its bottom dovetail channel takes the module rail; a pocket in the channel roof is the module's latch catch |
| DESK-0008 button-module-stop (v2) | A wedge pod beside the display (+X), face tilted with the display. 16 mm STOP button. Dovetail rail slides into the base channel from behind and clicks in |

The v2 lens fit coupon DESK-0007 is **not** in this kit: its test is done (39.0 bore, user 2026-12-20) and the bezel fit now comes from the v2b test. Leaving it out is my decision, not the user's.

## Spec (written before the build) and measured

Spec: the v2 spec, with the bezel's lens seat and tab pocket from DESK-0010, no label, same envelope as DESK-0004. Frames as v2: puck frame P (display centre at the bezel front, +Z out of the display, USB-C at −Y), desk frame W (Z up, −Y toward you). Numbers come from `cad/DESK-9004.verify.log` (**83/83 PASS**, SolidCraft 0.70.0): the v2 checks run on this assembly plus the v2b bezel checks.

| Item | Spec | Measured / built |
|---|---|---|
| Bezel = DESK-0010 without its label | same volume, same commands | V 4071.7831 = DESK-0010 without label 4071.7831 (difference 0); 35 commands identical, DESK-0010 adds only its 8 label commands |
| Bezel envelope | as DESK-0004 | 46.000 × 46.000 × 11.780 (STEP in the puck frame), front face z 0 |
| Rib tips | Ø38.51 across (crush 0) | 6 ribs at 0/40/140/180/220/320°, tip radius 19.255 (body_topology); bore Ø39.01 (0.25 behind the tips) |
| Lens in the bore | nominal lens touches the tips; largest (Ø38.56) crushed 0.025 | nominal 0.0000 mm³ overlap, probe Ø38.49 gap 0.010; largest 0.0325 mm³ = circle-overlap formula; smallest Ø38.46: 0.025 free per side |
| Lens seat | shoulder on the lip | LIB-0037 lens / bezel distance 0.000 (designed contact) |
| Board per Waveshare drawing | clears the bezel ≥ 0.25 | **0.300**, 0 overlaps (DESK-0004 X1: 4.98 mm³ overlap) |
| Board STEP (LIB-0031) | printed parts ≥ 0.18 | bezel / board 0.631 nominal, 0.574 thin (v2: 0.198); 429–431 pairs, 0 unchecked, 3 stack cases |
| Tab pocket walls | ≥ 0.84 (2 wall lines; below the 0.9 perimeter grid, inherited from the printed DESK-0010); ribs ≥ 0.5 from the pocket | min wall 0.865 at (−7.30, −20.90); nearest rib 1.123 |
| Window, FPC notch, view | as v2 | window gap 0.300; FPC envelope gap 0.293 at the seat and along its way in; view to 41.2° |
| Cover, tongues, snap | as v2 | preload PLA 4.6 … 10.7 N, PETG 2.8 … 6.4 N; tongue strain 1.93 %; snap 1.98 % (PLA); cover gaps 0.673 / 0.819 / 0.434 (nominal / thin / thick) |
| Other parts | unchanged from v2 | DESK-0005 / 0006 / 0008: script commands identical to DESK-9002's, STLs byte-identical to `v2_lens-fit/exports` |
| Stability, module, button | as v2 | display with 14 coins factor 1.74 (minimum 11 coins); module docked: tap factor 3.0; button press slides at 2.82 N; the 20 N slap is **not met** (as v2) |
| Islands (print pose) | none | 0 on all 4 parts (`tools/islands.py`) |

## Print

- Plates, sliced 2026-12-26 by `tools/plates.py` (Bambu Studio CLI, X2D 0.4, Textured PEI). **No slicer warnings** (output in [docs/plates_slice.log](docs/plates_slice.log)):
  - PETG kit: `exports/plates/DESK-9004_assy-desk-display-puck-v2c_plate1-petg_X1.3mf`: 4 parts, ~87 g, ~139 min.
  - PLA test kit: `exports/plates/DESK-9004_assy-desk-display-puck-v2c_test_plate1-pla_X1.3mf`: 4 parts, ~88 g, ~133 min.
- **Print the bezel in the same material as the DESK-0010 fit bezel you tested** (which material is not recorded here). The rib fit (0) was found in that material; the other one may shrink differently (**NEEDS PRINT TEST**).
- Orientation (`print_orient.json`, as v2): bezel **front face down**, cover **back face down**, base and module **bottom down**.

![plate](exports/plates/DESK-9004_assy-desk-display-puck-v2c_plate1-petg_X1.png)

## Print list

<!-- printlist:start -->
<!-- generated by tools/printlist.py; do not edit by hand -->
**4 prints from 4 STL files.** Quantities counted from the assembly `cad/DESK-9004_assy-desk-display-puck-v2c.json` (purchased parts left out). The `.3mf` and `.step` of each part are next to the STL.

| Qty | File (`exports/`) | Part | Material |
|---|---|---|---|
| 1 | `DESK-0005_back-cover-spring_X1.stl` | COVER, BACK, PUCK, SNAP ARMS, 4 SPRING TONGUES, BOOT/RESET PIN HOLES | PETG (PLA test), FDM |
| 1 | `DESK-0006_base-tilt-25-d46_X1.stl` | BASE, TILTED 25 DEG CRADLE, D46 PUCK SOCKET, USB-C PLUG POCKET, BALLAST BORE, MODULE DOVETAIL CHANNEL, LATCH POCKET | PETG (PLA test), FDM |
| 1 | `DESK-0008_button-module-stop_X1.stl` | MODULE, STOP BUTTON, 16 MM BUTTON POD TILTED WITH THE DISPLAY, DOVETAIL RAIL + SNAP LATCH INTO THE BASE, CABLE GROOVES | PETG (PLA test), FDM |
| 1 | `DESK-0013_bezel-tab-pocket_X1.stl` | BEZEL, ROUND PUCK, FITS TOUCH LENS D38.5, CRUSH RIBS 0 (V2B FIT KIT RESULT), PCB USB TAB POCKET, FPC NOTCH, SNAP GROOVE | PETG (PLA test), FDM |
<!-- printlist:end -->

## Fastener BOM

<!-- fasteners:start -->
<!-- generated by tools/printlist.py from fasteners.json; edit that file -->
No fasteners: the back cover snaps into the bezel, the puck drops into the base and the button module's rail slides into the base channel from behind and clicks in (pull firmly to remove; no tools). Bought extras (not fasteners): 4 self-adhesive bump-on feet 8 mm x ~2.5 mm under the base and 6 more under the button module (10 in all; silicone or rubber), ballast REQUIRED (without it the display tips; minimum count in the README): EUR 2 coins or steel discs <= 25.8 mm in the base bore, a USB-C cable with a straight plug whose overmould is <= 12 x 7 mm and <= 22 mm long (NEEDS CHECK), the 16 mm metal push button with cable (TinyTronics ABS16CP11EB3V, already ordered per the vault BOM; its own nut holds it), the board's 12-pin SH1.0 cable for the button (vault BOM: plugged in at step 1 before the cover; cut and strip its far end or use an SH1.0 12-pin to Dupont cable) and a 1 kOhm resistor in the button line (from the resistor set).

<!-- fasteners:end -->

## Build plan

Directions: **+Z** up, **−Y** toward you (the display side), **+X** to your right. Steps 1–2 are done on the table with the puck face down.

[![sort sheet p1](docs/DESK-9004_assy-desk-display-puck-v2c_sort-sheet_A4_p1.png)](docs/DESK-9004_assy-desk-display-puck-v2c_sort-sheet_A4.pdf)

| Part | Size (STL, mm) | How to recognise it |
|---|---|---|
| DESK-0013 bezel-tab-pocket | 46.0 × 46.0 × 11.8 | ring with a thin front lip, a wide notch at the top and a pocket + 18 mm notch at the bottom; no label |
| DESK-0005 back-cover-spring | 39.6 × 38.6 × 6.7 | disc with 4 slotted tongues, 2 tubes and 3 springy rim arms |
| DESK-0006 base-tilt-25-d46 | 54.0 × 109.8 × 46.0 | wedge with a round socket and a long flat tail |
| DESK-0008 button-module-stop | 79.8 × 121.1 × 51.1 | wedge with a sloped face (STOP, round hole), a long arm and bar with a rail |

<!-- prep:start -->
<!-- generated by tools/prep.py from prep.json; edit that file -->
### Step 0: Preparation (mise en place)
Do this list to the loose parts before step 1, so the build never stops for a knife or a missing part, and a part that fails its check shows up now. The bezel's lens fit comes from the v2b fit kit (DESK-0010, rib crush 0: user 2026-12-26 "0 was best"), tested on a loose bezel only; the full assembly, the latch and the button hole are drawn, not printed: **NEEDS PRINT TEST**.
**NEEDS PRINT TEST:** this step-0 procedure (tools, checks, times) is new and has not been tried on a real build of this kit yet; note what fails or is missing and fix prep.json.
**Tools:** Flush cutter and a sharp deburring knife: brims, strings, first-layer lips and bridged slots; Needle files: bed-edge lips on the dovetail channel and the rail (light: 0.2 per side is the slide play); A straightened paperclip (Ø0.9 … 1.2): the BOOT / RESET holes; The real parts: board, STOP button with its nut and cable (TinyTronics ABS16CP11EB3V), one €2 coin, one bump-on foot, the USB-C data cable (not in the base/README.md stock list (bought for this build)): test fits before the build; 14 × €2 coins (at least 11), 10 bump-on feet 8 mm, tape: ballast and feet (steps 4 and 6); Digital calipers: checks; The sorting sheet printed at 100 % (1 page): laying the parts out.
#### DESK-0013 bezel-tab-pocket ×1
- [ ] **Clean up:** brim off; deburr ONLY the outer bed edge and the inner edge of the lip's window on the front (bed) face (elephant foot, ~0.2, would hold the glass high), and the bed edges of the wide FPC notch. Do not file, scrape or trim the bore, the 6 crush ribs or the USB tab pocket (clean them up the same way as the DESK-0010 fit bezel you tested). Tool: flush cutter, deburring knife. Check: the snap groove is clean all round (no strings); the FPC notch and the USB tab pocket are open from the back face to their full depth.
- [ ] **Check:** across two opposite rib tips (0°/180°, 40°/220°, 140°/320°). Tool: calipers. Check: about Ø38.51 as drawn (rib crush 0, gen_v2c RIB_CRUSH), close to what the DESK-0010 fit bezel measured; the bore wall between the ribs is Ø39.01. Do not file the ribs.
- [ ] **Test-fit:** the board display-down into the bezel, USB-C tab into the tab pocket, then out again (no cover). Tool: the board. Check: the glass goes fully onto the lip (even step all round in the window) and the ribs hold it without rattling (NEEDS PRINT TEST).
#### DESK-0005 back-cover-spring ×1
- [ ] **Clean up:** brim off; deburr the back (bed) face edges. Tool: flush cutter, deburring knife. Check: the cover lies flat; the 3 snap arms and their barbs are whole.
- [ ] **Cut:** the first layer free round each of the 4 spring tongues wherever elephant foot bridged its 0.5 slot (the tongues are the bed-most 0.9 of the disc). Tool: sharp knife from the back face. Check: each tongue moves on its own when pressed by a fingertip and springs back.
- [ ] **Check:** the 2 BOOT / RESET paperclip holes (Ø1.8, in the guide tubes). Tool: straightened paperclip. Check: it passes right through each tube with no catch (in the build it goes 3.71 mm in to the button).
#### DESK-0006 base-tilt-25-d46 ×1
- [ ] **Clean up:** brim off; deburr the bottom (bed) face edges, above all the dovetail channel's mouth (elephant foot narrows it), the 4 bump-on pockets and the USB-C plug pocket's lower edge. Tool: flush cutter, deburring knife, needle file (lightly). Check: no lip at the channel mouth; the latch pocket in the channel roof is clean (no strings).
- [ ] **Test-fit:** one €2 coin into the ballast bore from the back, then out; one bump-on into a pocket (backing paper still on). Tool: a coin, a bump-on. Check: the coin slides in flat; the bump-on sits in the pocket.
- [ ] **Test-fit:** the USB-C plug up its pocket from below (no board yet). Tool: the USB-C cable. Check: the plug overmould fits (drawn for ≤ 12 × 7 × 22: NEEDS CHECK) and the cable bends into the bottom channel.
#### DESK-0008 button-module-stop ×1
- [ ] **Clean up:** brim off; deburr the bottom (bed) face edges, the 6 bump-on pockets and the cable grooves (6 wide, they open on the bed face); no support should be in the part (it prints without). Tool: flush cutter, deburring knife. Check: the cable notch and grooves are open along their whole run.
- [ ] **Cut:** the latch tongue free: its 0.6 slot must be open over the whole 24 mm length and full height; cut any first-layer bridge or string in the slot. Tool: sharp knife. Check: the tongue bends down by hand about 1 mm and springs back; the barb on it is clean and square (NEEDS PRINT TEST).
- [ ] **Test-fit:** the real STOP button in the Ø16.3 teardrop hole: thread it through from the front, run its nut on from behind through the open bottom, then take it out again. If a skin, a string or a sag from the cavity's ceiling bridge is in the way, cut it free. Tool: the button + nut, knife. Check: the M16 thread passes (Ø16 is NEEDS CHECK on the real button), the head lies flat on the sloped face, the nut turns on by hand.
- [ ] **Test-fit:** the rail into the base channel (DESK-0006) from behind, about 10 mm only (not to the click: spare the barb), then pull it out. Tool: fingers. Check: it slides with no binding along the flanks (0.2 per side drawn); file only the lip at a bed edge, never the flanks.
#### Bought parts count
- [ ] **Check:** 14 × €2 coins (at least 11), 10 bump-on feet (4 base + 6 module), tape, the USB-C data cable with a straight plug, the STOP button with nut and cable, the board's 12-pin SH1.0 cable (goes in at step 1, before the cover) and a 1 kΩ resistor, the board. Tool: the sorting sheet. Check: all on the bench.
#### Lay out
- [ ] **Lay out:** Lay every printed part on its outline on the sorting sheet ([PDF](docs/DESK-9004_assy-desk-display-puck-v2c_sort-sheet_A4.pdf), 1 page, print at 100 %), the prepared ones with their checks done, the bought parts beside them. Check: no outline is left empty.
![Step 0: the parts laid out, the ones with preparation work coloured and named](docs/build/step0_prep.png)
<!-- prep:end -->

1. **Board into the bezel.** Lay DESK-0013 face down on a clean cloth. Drop the board in, display down (−Z). Its flat cable at the top goes into the wide notch, and the PCB's USB-C tab goes into the pocket at the bottom. The glass rests on the lip, and the 6 ribs touch its edge. It should go fully home by hand (prepared in step 0: test-fitted once). **STOP button lead (now: it cannot go in once the cover is on):** plug the board's 12-pin SH1.0 cable into the board's SH1.0 GPIO header (the vault BOM calls it P2) and lead it to the bottom notch, in one of the two 2.5 mm lanes beside the USB-C tab (the notch is 18 wide: plug 12 + 0.5 + 2 × 2.5 lanes for a lead). **USER CHECK: confirm which connector the lead plugs into and that it fits under the cover, before closing** (no check models the plugged lead).

   Check: before the cover goes on, the glass shows an even step all round in the window and does not rock on the lip.

   ![step 1](docs/step1_board-into-bezel.png)
2. **Back cover.** Hold DESK-0005 with the nubs down (−Z) and the two tubes over the two buttons (BOOT is Key3, at the puck's +X; with the puck face down as in the picture, USB-C tab away from you, that is on your right, +X). Press it straight in (−Z) until all three arms click. The 4 tongues then press the board onto the lip. To take the cover off again (a dead board, a lead to re-plug): push a straightened paperclip into each small release hole in the bezel's side to press its barb in, and lever the cover out at the notch.
   ![step 2](docs/step2_back-cover.png)
3. **Puck into the base.** Push the puck into the base socket along the display axis (about +Y), with the USB-C notch at the bottom. It only leans in an open half-cradle (0.3 radial play, gen_v2 `sock_clr`): keep a hand on it until the USB plug is in (step 5).
   ![step 3](docs/step3_puck-into-base.png)
4. **Ballast and feet (the ballast is REQUIRED).** Push 14 €2 coins (at least 11) into the bore at the back (−Y). Tape it shut. Stick 4 bump-ons into the pockets under the base (+Z).

   Warning: lift the puck out of the socket before you turn the base over for the feet (it falls out of the half-cradle), or do this step on the empty base before step 3.

   ![step 4](docs/step4_ballast-feet.png)
5. **USB-C data cable** (straight plug). Lay the unit on its back and hold the puck in its socket with a thumb: the plug pushes along the display axis, out of the cradle. From underneath, push the plug up the pocket into the board until it is home (**USER CHECK** whether the plug then keeps the puck in). Lay the cable on the desk along the bottom channel, out at the back. Take the SH1.0 lead from step 1 down the plug pocket beside the plug and out at the back with the USB cable. (The module's rail later straddles them.)
   ![step 5](docs/step5_usb-cable.png)
6. **Button into the module.** Take the nut (and any washer or O-ring) off the button. Feed the button's cable in through the hole in the sloped face, from the front, along the button axis (about +Y and down). Then push the button in until its head sits on the face (prepared in step 0: the button and nut were test-fitted in this hole). Inside the pod, slide the nut over the cable's free end and up to the button's thread (it cannot pass the 6 mm cable notch later: 22.8 across corners), reach in through the open bottom of the pod and screw it on from behind, finger-tight plus a quarter turn. Only then run the cable down to the back of the pod, out through the notch in the back wall, into the groove under the arm, along the groove under the bar and out at the back. With the module on the desk, the 2 bends hold the cable (strain relief). Stick 6 bump-ons into the pockets under the module.
   ![step 6](docs/step6_button-into-module.png)
7. **Module onto the display.** Display on the desk, USB-C cable on the desk along the channel. Set the module's rail into the base channel from behind (rail groove over the cable). Push it forward (−Y) until the latch clicks (prepared in step 0: the rail slid dry, the latch tongue cut free); the bar then sits 0.3 behind the base. To take it off, pull it straight back firmly (no tools). Then join the button cable to the SH1.0 lead behind the unit: the button's NO contact between **GP17 (P2 pin 8)** through a 1 kΩ series resistor and **GND (pin 1 or 5)**, as in [STOP button wiring](#stop-button-wiring) below.

   Warning: STOP is a software stop, not a hardware power-off (see below).

   ![step 7](docs/step7_module-onto-display.png)

**BOOT / RESET (board):** Ø1.8 holes in the back cover. **BOOT** is at +X seen from the front (Key3 on the silkscreen), **RESET** at −X (Key4). A paperclip goes 3.71 mm in. To flash: hold BOOT and press RESET briefly (prepared in step 0: both paperclip holes checked clear).

**STOP button (module):** press = stop. Hold 2 s while latched = reset (vault BOM, firmware not written yet).

### STOP button wiring

From the vault BOM (`01-Projects/hardware-test-safety-box-bom.md`, "Interface: the 12-pin SH1.0 header (P2)", Waveshare schematic sheet 1): the button's NO contact goes between **GP17 = pin 8** (input with pull-up) and **GND = pin 1 or 5**, with a **1 kΩ** resistor in series (+ 100 nF to GND if you have it). Count pin 1 from the marked end of the connector and check GND with a multimeter before wiring. The button's 3 V LED is optional (no free pin). **USER CHECK:** which connector on the real board is P2 (see step 1).

Warning: STOP is a software stop, not a hardware power-off. It only works while the watchdog firmware runs on the board (not written yet); the case "MCU running but firmware wrong" is not covered, so the SO-101 power switch on the PSU side is the hard off: keep a hand near it during first tests (vault BOM).

## NEEDS PRINT TEST

- **The bezel in the full assembly.** Rib crush 0 and the tab pocket were tested only on the loose DESK-0010 fit bezel (board in, no cover, no base). Not tested: the board seated under the cover's spring preload, the snap cover on this bezel, the puck in the base socket.
- Everything that was NEEDS PRINT TEST in v2 and is unchanged here: the spring-tongue preload, the snap arms, the socket (0.3 radial), the module rail (0.2 per side) and its latch (push-in / pull-off force, tongue strain, barb wear), the bump-on pockets, the Ø16.3 teardrop button hole, the button nut room, the cable grooves, and whether the unit stays put when the button is pressed (it slides from ~2.8 N at µ 0.75).

## Not checked

- **The real board and panel:** the tab outline comes from Waveshare's drawing merged with the STEP, not from calipers; lens Ø, panel thickness, FPC fold and the tallest part on the back are drawing values (v2 README, "3 numbers to measure").
- Crush 0 leaves the smallest drawn lens (Ø38.46) 0.025 free per side: whether it rattles depends on the real glass and on the printed rib size (the test said 0 was best on this board).
- The rest as in the v2 README "Not checked": the button dimensions, press force and angle, foot friction, E-moduli, the plugged SH1.0 lead under the cover, no insertion simulation (rigid CAD).
- Tipping uses v2's slicer mass (52 g for bezel + cover + base); the verifier scales it by the solid volumes, which include DESK-0013 (0.09 cm³, ~0.1 g lighter than DESK-0004: the tab pocket). The result is the same as v2.

## Files

- Generator `../tools/gen_v2c.py` (calls `gen_v2.py` and `gen_v2b.py`; `board.py` measured interfaces). Verifier `../tools/verify_v2c.py` → `cad/DESK-9004.verify.log` (runs `verify_v2.py`'s checks and the v2b bezel checks). Build plan `../tools/build_guide_v2c.py` (v2's steps 1–7; also on the docs server's `/manuals`).
- `cad/DESK-9004_assy-desk-display-puck-v2c.json` (script, the source of truth) / `.sc`.
- `exports/` STEP / STL / 3MF per part: puck parts in the puck frame, the base and module in the desk frame.
