# desk_display v2d: jumper exit for the STOP button lead (DESK-9005)

> [!NOTE]
> The lead route out of the base is superseded by [v2e_ballast-lead](../v2e_ballast-lead/README.md) (DESK-9006; user 2026-12-27: "just open a path straigh to the back of the base"): v2e keeps this bezel, cover and module and gives the base a window from the pocket into the ballast bore, so the lead leaves at the back face. Build v2e for the new route.

v2c of the tilted desk display for the **Waveshare RP2350-Touch-LCD-1.28** ([v2c_bezel-fixed](../v2c_bezel-fixed/README.md), DESK-9004) with a way out for the STOP button lead. v2c is left as it was.

**Why (user, 2026-12-26):** asked "where will the jumper cables go?". v2c led the board's SH1.0 lead through two 2.5 mm lanes beside the USB-C tab, down the base plug pocket and under the module rail. User: **"It won't work, open up the big droplet shaped hole so the jumpers can go through there"**, and chose the **bezel USB-tab opening** (the droplet-shaped tab pocket of DESK-0013 and its bottom notch). The lead is an **"SH1.0 to Dupont lead"**: its 12-pin SH1.0 plug stays on the board's GPIO header inside the puck, and its loose Dupont ends have to come out.

| Part | What it does |
|---|---|
| **DESK-0014 bezel-jumper-exit** (new) | DESK-0013 plus one cut: the droplet-shaped USB tab pocket (\|x\| ≤ 13.56) is opened through the bottom wall, **27.2 wide** (v2c: an 18 wide notch), from the back face to 3.4 behind the front face. Beside the 12 wide USB-C plug there are now **two 7.3 mm lanes** (v2c: 2 × 2.5) for the lead. Lens seat, crush ribs 0, lip, FPC notch and release holes are DESK-0013's, untouched. The snap groove (BezelSnapGroove) is removed inside the exit (225.8–314.2° at the bore) together with the wall it was cut in; no barb sits there (cover arms at 144–168.5, 180–204.5 and 340–4.5°), so every barb still has its groove. |
| **DESK-0015 base-tilt-25-jumper-slot** (new) | DESK-0006 with 3 changes: the USB-C pocket is **27.8 wide** (the bezel exit + the 0.3 socket play per side), the 45° channel lead is gone (the pocket is now wider than the 24 channel roof), and a **side slot** in the base bottom (11.6 wide, 5 high, open to the desk) runs from the channel out to the **left side (−X)**, in front of the module rail. The lead leaves the base at the left and never goes under the module rail. |
| DESK-0005 back-cover-spring (v2) | unchanged |
| DESK-0008 button-module-stop (v2) | unchanged |

**The lead route:** SH1.0 plug on the board → wires across the PCB back under the cover → out through the **left (−X) lane** of the bezel exit (beside the USB-C plug) → down the left side of the base pocket → out under the base → along the channel bottom for ~10 mm (beside the USB-C cable) → left through the side slot → Dupont ends out at the left side of the base. The Dupont ends never have to pass through the bezel: with the cover off, the wires are laid into the exit from the back. They are threaded once, down the base pocket, before the puck goes in.

**Assumptions (mine, not the user's):** the full 12-wire lead (the button needs 2 of them), wires ≤ Ø1.0 (28 AWG), bunched to Ø4.4 in the lanes and as a 4.0 × 3.3 flat stack under the cover; Dupont housings 2.6 × 2.6 × 14 (coordinator brief), threaded with 0.2 play round each block; the lead leaves at the left (the right side is taken by the button module's pod).

## Spec (written before the build) and measured

Spec: v2c unchanged except (1) the bezel bottom opening passes the lead's wires beside the USB-C plug with the cover on and the plug in; (2) the base passes the Dupont ends down the pocket (at least a 1 × 4 or 2 × 2 block, more if room) and lets the lead out without going under the module rail; (3) lens seat, rib crush 0, ribs, snap groove and cover snap, puck fit in the socket, USB-C plug access and walls ≥ 0.9 (2 perimeters) kept. Frames as v2: puck frame P (display centre at the bezel front, +Z out of the display, USB-C at −Y), desk frame W (Z up, −Y toward you, +X to your right). Numbers from `cad/DESK-9005.verify.log` (**89/89 PASS**, SolidCraft 0.70.0).

| Item | Spec | Measured / built |
|---|---|---|
| Bezel = DESK-0013 + the exit | one added cut, nothing else | 35 commands identical to DESK-0013's + `BezelLeadNotch`; DESK-0013 cut by the same box = DESK-0014 (3801.5441 mm³, difference 1e-12); the exit removes 270.24 mm³ |
| Jumper exit (bezel) | open the droplet-shaped tab opening through the bottom wall | 27.2 wide (\|x\| ≤ 13.6 ⊇ tab pocket 13.56), from the back face to z_P −3.445; spans 225.8 … 314.2° at the bore; snap arms at 144–168.5 / 180–204.5 / 340–4.5° untouched |
| Lens seat, ribs, lip | as DESK-0013 | rib tips r 19.255 (crush 0), bore Ø39.01, lens seat distance 0.000, lens step / window 0.300; exit roof 0.5 behind the rib lead-ins (−2.95) |
| Board per Waveshare drawing | clears the bezel ≥ 0.25 | 0.484, 0 overlaps |
| Board STEP / keep-outs | printed parts ≥ 0.18 | min 0.434 (cover / BOOT switch, thick stack), 0 unchecked, 3 stack cases |
| Lead wires (12 × Ø1.0, assumed) | free from the PCB back to outside, plug in, cover on, module docked | nearest per segment: flat stack under the cover 0.214 (capacitor C26), lane in the bezel / pocket 1.6, pocket mouth 0.253, channel 0.407, side slot 2.3; 0 overlaps, 0 unchecked |
| Dupont ends down the base pocket (plug out) | at least 1 × 4 or 2 × 2, more if room | 1 × 4 gap 2.3, 2 × 2 gap 1.0, **2 × 6 (all 12 ends) gap 1.0**; 1 × 12 in a row and 4 × 3 do not pass (pocket 27.8 × 7.6) |
| Dupont ends down the lane with the plug in | — | 2 × 2 block passes, gap 1.0 |
| Dupont ends through the side slot | 1 × 4, 2 × 2 | gaps 0.4 / 1.1 (slot 11.6 wide, 5 + 1.7 desk gap high) |
| USB-C plug access | as v2c | plug envelope 12 × 7 × 22 fits, gap 0.300 (as v2c) |
| Walls round the new cuts | ≥ 0.9 | slot / front foot pocket 2.20, slot / rail front 1.00, pocket / slot 1.66 (at the channel roof), pocket / foot pocket 1.90, exit side / rib 1.03 in x |
| Puck in the socket, cover snap | as v2c | bezel / base 0.050 (designed contact), barbs on the catch face 0.000 |
| Module, rail, latch | unchanged | rail play 0.175; no overlap with the base; tap factor 3.0 docked |
| Base = DESK-0006 + 3 changes | pocket width, no lead, slot | 31 → 28 commands, only those changed |
| Other parts | unchanged from v2c | DESK-0005 / 0008 commands identical, STLs byte-identical to v2c's |
| Stability | as v2c | 14 coins factor 1.73 (minimum 11); slides at 2.82 N button press (20 N slap not met, as v2) |
| Islands (print pose) | none | 0 on all 4 parts |
| Lead length (estimate) | — | header (far edge, worst case) to the slot exit ~106 mm, to the button cable behind the bar ~252 mm (**NEEDS CHECK**) |

## Print

- Plates, sliced 2026-12-26 by `tools/plates.py` (Bambu Studio CLI, X2D 0.4, Textured PEI). **No slicer warnings** (output in [docs/plates_slice.log](docs/plates_slice.log)):
  - PETG kit: `exports/plates/DESK-9005_assy-desk-display-puck-v2d_plate1-petg_X1.3mf`: 4 parts, ~86 g, ~139 min.
  - PLA test kit: `exports/plates/DESK-9005_assy-desk-display-puck-v2d_test_plate1-pla_X1.3mf`: 4 parts, ~88 g, ~133 min.
- If you already printed v2c: only the bezel DESK-0014 and the base DESK-0015 are new; the cover DESK-0005 and the module DESK-0008 are the same parts.
- Print the bezel in the same material as the DESK-0010 fit bezel you tested (the rib fit was found in that material: **NEEDS PRINT TEST** in the other).
- Orientation (`print_orient.json`): bezel **front face down** (the exit is open toward the top, no overhang), cover back face down, base and module bottom down (the side slot's roof is one 11.6 bridge flush with the channel roof).

![plate](exports/plates/DESK-9005_assy-desk-display-puck-v2d_plate1-petg_X1.png)

## Print list

<!-- printlist:start -->
<!-- generated by tools/printlist.py; do not edit by hand -->
**4 prints from 4 STL files.** Quantities counted from the assembly `cad/DESK-9005_assy-desk-display-puck-v2d.json` (purchased parts left out). The `.3mf` and `.step` of each part are next to the STL.

| Qty | File (`exports/`) | Part | Material |
|---|---|---|---|
| 1 | `DESK-0005_back-cover-spring_X1.stl` | COVER, BACK, PUCK, SNAP ARMS, 4 SPRING TONGUES, BOOT/RESET PIN HOLES | PETG (PLA test), FDM |
| 1 | `DESK-0008_button-module-stop_X1.stl` | MODULE, STOP BUTTON, 16 MM BUTTON POD TILTED WITH THE DISPLAY, DOVETAIL RAIL + SNAP LATCH INTO THE BASE, CABLE GROOVES | PETG (PLA test), FDM |
| 1 | `DESK-0014_bezel-jumper-exit_X1.stl` | BEZEL, ROUND PUCK, DESK-0013 + JUMPER EXIT: USB TAB OPENING OPENED THROUGH THE BOTTOM WALL 27.2 WIDE FOR THE STOP BUTTON LEAD | PETG (PLA test), FDM |
| 1 | `DESK-0015_base-tilt-25-jumper-slot_X1.stl` | BASE, DESK-0006 + 27.8 WIDE USB-C AND LEAD POCKET, SIDE SLOT UNDER THE BASE FOR THE STOP BUTTON LEAD (-X) | PETG (PLA test), FDM |
<!-- printlist:end -->

## Fastener BOM

<!-- fasteners:start -->
<!-- generated by tools/printlist.py from fasteners.json; edit that file -->
No fasteners: the back cover snaps into the bezel, the puck drops into the base and the button module's rail slides into the base channel from behind and clicks in (pull firmly to remove; no tools). Bought extras (not fasteners): 4 self-adhesive bump-on feet 8 mm x ~2.5 mm under the base and 6 more under the button module (10 in all; silicone or rubber), ballast REQUIRED (without it the display tips; minimum count in the README): EUR 2 coins or steel discs <= 25.8 mm in the base bore, a USB-C cable with a straight plug whose overmould is <= 12 x 7 mm and <= 22 mm long (NEEDS CHECK), the 16 mm metal push button with cable (TinyTronics ABS16CP11EB3V, already ordered per the vault BOM; its own nut holds it), an SH1.0 12-pin to Dupont lead for the button (user 2026-12-26: "SH1.0 to Dupont lead"; SH1.0 plug on the board's GPIO header inside the puck, plugged in at step 1 before the cover; wires assumed <= 1.0 mm each; length >= ~250 mm to reach the button cable behind the unit, or join it at the left side with jumper extensions: NEEDS CHECK) and a 1 kOhm resistor in the button line (from the resistor set).

<!-- fasteners:end -->

## Build plan

Directions: **+Z** up, **−Y** toward you (the display side), **+X** to your right; **left = −X**. Steps 1–2 are done on the table with the puck face down. The order differs from v2c: ballast and feet go on the empty base (step 3) before the puck, because the lead runs through the base from step 4 on.

[![sort sheet p1](docs/DESK-9005_assy-desk-display-puck-v2d_sort-sheet_A4_p1.png)](docs/DESK-9005_assy-desk-display-puck-v2d_sort-sheet_A4.pdf)

| Part | Size (STL, mm) | How to recognise it |
|---|---|---|
| DESK-0014 bezel-jumper-exit | 46.0 × 46.0 × 11.8 | ring with a thin front lip, a wide notch at the top and a **27 mm wide gap through the bottom wall** |
| DESK-0005 back-cover-spring | 39.6 × 38.6 × 6.7 | disc with 4 slotted tongues, 2 tubes and 3 springy rim arms |
| DESK-0015 base-tilt-25-jumper-slot | 54.0 × 109.8 × 46.0 | wedge with a round socket and a long flat tail; underneath, a **slot out to the left side** in front of the channel |
| DESK-0008 button-module-stop | 79.8 × 121.1 × 51.1 | wedge with a sloped face (STOP, round hole), a long arm and bar with a rail |

<!-- prep:start -->
<!-- generated by tools/prep.py from prep.json; edit that file -->
### Step 0: Preparation (mise en place)
Do this list to the loose parts before step 1, so the build never stops for a knife or a missing part, and a part that fails its check shows up now. v2d is v2c with a jumper exit for the STOP button lead (user 2026-12-26: "open up the big droplet shaped hole so the jumpers can go through there"): the bezel's USB tab opening goes through the bottom wall 27.2 wide, the base pocket is 27.8 wide and a slot under the base lets the lead out at the left (-X). The lens fit comes from the v2b fit kit (DESK-0010, rib crush 0: user "0 was best"), tested on a loose bezel only; the jumper exit, the side slot, the full assembly, the latch and the button hole are drawn, not printed: **NEEDS PRINT TEST**.
**NEEDS PRINT TEST:** this step-0 procedure (tools, checks, times) is new and has not been tried on a real build of this kit yet; note what fails or is missing and fix prep.json.
**Tools:** Flush cutter and a sharp deburring knife: brims, strings, first-layer lips and bridged slots; Needle files: bed-edge lips on the dovetail channel and the rail (light: 0.2 per side is the slide play); A straightened paperclip (Ø0.9 … 1.2): the BOOT / RESET holes; The real parts: board, STOP button with its nut and cable (TinyTronics ABS16CP11EB3V), one €2 coin, one bump-on foot, the USB-C data cable, the SH1.0 to Dupont lead (not in the base/README.md stock list (bought for this build)): test fits before the build; 14 × €2 coins (at least 11), 10 bump-on feet 8 mm, tape: ballast and feet (step 3) and the button module (step 7); Digital calipers: checks; The sorting sheet printed at 100 % (1 page): laying the parts out.
#### DESK-0014 bezel-jumper-exit ×1
- [ ] **Clean up:** brim off; deburr ONLY the outer bed edge and the inner edge of the lip's window on the front (bed) face (elephant foot, ~0.2, would hold the glass high), the bed edges of the wide FPC notch and of the jumper exit at the bottom. Do not file, scrape or trim the bore, the 6 crush ribs or the USB tab pocket / jumper exit walls (clean them up the same way as the DESK-0010 fit bezel you tested). Tool: flush cutter, deburring knife. Check: the snap groove is clean all round (no strings); the FPC notch and the jumper exit (USB tab opening, 27.2 wide through the bottom wall) are open from the back face to their full depth.
- [ ] **Check:** across two opposite rib tips (0°/180°, 40°/220°, 140°/320°). Tool: calipers. Check: about Ø38.51 as drawn (rib crush 0, gen_v2c RIB_CRUSH), close to what the DESK-0010 fit bezel measured; the bore wall between the ribs is Ø39.01. Do not file the ribs.
- [ ] **Test-fit:** the board display-down into the bezel, USB-C tab into the tab pocket, then out again (no cover). Tool: the board. Check: the glass goes fully onto the lip (even step all round in the window) and the ribs hold it without rattling (NEEDS PRINT TEST).
- [ ] **Test-fit:** the SH1.0 to Dupont lead's Dupont ends through the jumper exit from the back (bezel alone, no board), then back out. Tool: the lead. Check: the ends drop through beside the USB-C opening on the left (-X) side without catching (NEEDS PRINT TEST).
#### DESK-0005 back-cover-spring ×1
- [ ] **Clean up:** brim off; deburr the back (bed) face edges. Tool: flush cutter, deburring knife. Check: the cover lies flat; the 3 snap arms and their barbs are whole.
- [ ] **Cut:** the first layer free round each of the 4 spring tongues wherever elephant foot bridged its 0.5 slot (the tongues are the bed-most 0.9 of the disc). Tool: sharp knife from the back face. Check: each tongue moves on its own when pressed by a fingertip and springs back.
- [ ] **Check:** the 2 BOOT / RESET paperclip holes (Ø1.8, in the guide tubes). Tool: straightened paperclip. Check: it passes right through each tube with no catch (in the build it goes 3.71 mm in to the button).
#### DESK-0015 base-tilt-25-jumper-slot ×1
- [ ] **Clean up:** brim off; deburr the bottom (bed) face edges, above all the dovetail channel's mouth (elephant foot narrows it), the 4 bump-on pockets the USB-C / lead pocket's lower edge and the edges of the lead side slot (bottom, left side). Tool: flush cutter, deburring knife, needle file (lightly). Check: no lip at the channel mouth; the latch pocket in the channel roof and the side slot roof are clean (no strings).
- [ ] **Test-fit:** one €2 coin into the ballast bore from the back, then out; one bump-on into a pocket (backing paper still on). Tool: a coin, a bump-on. Check: the coin slides in flat; the bump-on sits in the pocket.
- [ ] **Test-fit:** the USB-C plug up its pocket from below (no board yet). Tool: the USB-C cable. Check: the plug overmould fits (drawn for ≤ 12 × 7 × 22: NEEDS CHECK) and the cable bends into the bottom channel.
- [ ] **Test-fit:** the Dupont ends of the lead down the USB-C / lead pocket from the socket and out under the base, then along the channel and out through the side slot (base on the table, no puck), then back. Tool: the lead. Check: all ends pass the pocket together (drawn for up to 2 rows of 6) and lie in the side slot flush under the base bottom (NEEDS PRINT TEST).
#### DESK-0008 button-module-stop ×1
- [ ] **Clean up:** brim off; deburr the bottom (bed) face edges, the 6 bump-on pockets and the cable grooves (6 wide, they open on the bed face); no support should be in the part (it prints without). Tool: flush cutter, deburring knife. Check: the cable notch and grooves are open along their whole run.
- [ ] **Cut:** the latch tongue free: its 0.6 slot must be open over the whole 24 mm length and full height; cut any first-layer bridge or string in the slot. Tool: sharp knife. Check: the tongue bends down by hand about 1 mm and springs back; the barb on it is clean and square (NEEDS PRINT TEST).
- [ ] **Test-fit:** the real STOP button in the Ø16.3 teardrop hole: thread it through from the front, run its nut on from behind through the open bottom, then take it out again. If a skin, a string or a sag from the cavity's ceiling bridge is in the way, cut it free. Tool: the button + nut, knife. Check: the M16 thread passes (Ø16 is NEEDS CHECK on the real button), the head lies flat on the sloped face, the nut turns on by hand.
- [ ] **Test-fit:** the rail into the base channel (DESK-0015) from behind, about 10 mm only (not to the click: spare the barb), then pull it out. Tool: fingers. Check: it slides with no binding along the flanks (0.2 per side drawn); file only the lip at a bed edge, never the flanks.
#### Bought parts count
- [ ] **Check:** 14 × €2 coins (at least 11), 10 bump-on feet (4 base + 6 module), tape, the USB-C data cable with a straight plug, the STOP button with nut and cable, the SH1.0 to Dupont lead (goes in at step 1, before the cover) and a 1 kΩ resistor, the board. Tool: the sorting sheet. Check: all on the bench.
#### Lay out
- [ ] **Lay out:** Lay every printed part on its outline on the sorting sheet ([PDF](docs/DESK-9005_assy-desk-display-puck-v2d_sort-sheet_A4.pdf), 1 page, print at 100 %), the prepared ones with their checks done, the bought parts beside them. Check: no outline is left empty.
![Step 0: the parts laid out, the ones with preparation work coloured and named](docs/build/step0_prep.png)
<!-- prep:end -->

1. **Board into the bezel, lead plugged in.** Lay DESK-0014 face down on a clean cloth. Plug the SH1.0 end of the SH1.0 to Dupont lead into the board's SH1.0 GPIO header (the vault BOM calls it P2) while the board is still loose. Drop the board in, display down (−Z): its flat cable at the top goes into the wide notch, the USB-C tab into the opening at the bottom, the glass rests on the lip. Lay the lead's wires flat across the board's back to the bottom and into the **left lane** of the bottom opening (left of the USB-C socket with the USB-C side away from you), keeping them off the 4 round press spots near the rim; the Dupont ends hang out of the opening. **USER CHECK:** where the header sits on your board and that its plug and the wires lie flat under the cover (not modelled).

   Check: the glass shows an even step all round in the window and does not rock on the lip.

   ![step 1](docs/step1_board-into-bezel.png)
2. **Back cover.** Hold DESK-0005 with the nubs down (−Z) and the two tubes over the two buttons (BOOT is Key3, on your right, +X). Press it straight in (−Z) until all three arms click, wires still in the left lane (they pass between the cover and the board, out through the opening). To take the cover off again: push a straightened paperclip into each small release hole in the bezel's side and lever the cover out at the top notch.
   ![step 2](docs/step2_back-cover.png)
3. **Ballast and feet on the empty base (the ballast is REQUIRED).** Push 14 €2 coins (at least 11) into the bore at the back (−Y face of the bore). Tape it shut. Turn the base over and stick 4 bump-ons into the pockets under it.
   ![step 3](docs/step3_ballast-feet.png)
4. **Lead down the pocket, then the puck into the base.** Hold the base up at the front (or stand it on its back face) so the pocket opening underneath is free. Feed the Dupont ends down the wide pocket from the socket, on the left side, until they come out under the base (up to 2 rows of 6 ends go through at once). Then push the puck into the socket along the display axis (about +Y), USB-C opening at the bottom, pulling the slack out from below. It only leans in an open half-cradle (0.3 radial play): keep a hand on it until the USB plug is in.
   ![step 4](docs/step4_puck-into-base.png)
5. **USB-C data cable** (straight plug). Lay the unit on its back, hold the puck in with a thumb and push the plug up the pocket from below into the board, **right of the lead** (the lead stays in the left half of the pocket). Lay the cable on the desk along the middle of the bottom channel, out at the back.
   ![step 5](docs/step5_usb-cable.png)
6. **Lead out to the left.** Lift the front of the base a little. Lay the lead along the channel bottom, left of the USB-C cable, back about 1 cm to the slot, then left (−X) through the slot under the base. Set the base down: the lead lies in the slot and the Dupont ends come out at the left side of the base.
   ![step 6](docs/step6_lead-side-slot.png)
7. **Button into the module.** Take the nut off the button. Feed the button's cable in through the hole in the sloped face, from the front, along the button axis, and push the button in until its head sits on the face (test-fitted in step 0). Inside the pod, slide the nut over the cable's free end and up to the thread, reach in through the open bottom and screw it on from behind, finger-tight plus a quarter turn. Run the cable out through the notch in the pod's back wall, along the groove under the arm and the bar, out at the back. Stick 6 bump-ons into the pockets under the module.
   ![step 7](docs/step7_button-into-module.png)
8. **Module onto the display.** Set the module's rail into the base channel from behind (rail groove over the USB-C cable) and push it forward (−Y) until the latch clicks; the lead is already out at the left, so nothing runs under the rail but the USB-C cable. To take the module off, pull it straight back firmly. Then join the button cable to the lead: take the Dupont ends round the left side of the base to the back (or add jumper extensions if the lead is short) and wire the button's NO contact between **GP17 (P2 pin 8)** through a 1 kΩ series resistor and **GND (pin 1 or 5)**, as in [STOP button wiring](#stop-button-wiring).

   Warning: STOP is a software stop, not a hardware power-off (see below).

   ![step 8](docs/step8_module-onto-display.png)

**BOOT / RESET (board):** Ø1.8 holes in the back cover. **BOOT** is at +X seen from the front (Key3), **RESET** at −X (Key4). A paperclip goes 3.71 mm in. To flash: hold BOOT and press RESET briefly (both holes checked clear in step 0).

**STOP button (module):** press = stop. Hold 2 s while latched = reset (vault BOM, firmware not written yet).

### STOP button wiring

From the vault BOM (`01-Projects/hardware-test-safety-box-bom.md`, "Interface: the 12-pin SH1.0 header (P2)"): the button's NO contact goes between **GP17 = pin 8** (input with pull-up) and **GND = pin 1 or 5**, with a **1 kΩ** resistor in series (+ 100 nF to GND if you have it). Count pin 1 from the marked end of the connector and check GND with a multimeter before wiring. **USER CHECK:** which connector on the real board is P2 and which Dupont wire is pin 8 / pin 1 on your lead.

Warning: STOP is a software stop, not a hardware power-off. It only works while the watchdog firmware runs on the board (not written yet); keep a hand near the SO-101 power switch during first tests (vault BOM).

## NEEDS PRINT TEST

- **The jumper exit and the side slot**: whether the real lead (wire size, plug, ends) goes in as drawn, lies flat under the cover without lifting the board off the lip, and leaves cleanly at the left side.
- **Threading the Dupont ends** down the pocket (step 4) and the USB-C plug going in beside the lead (step 5).
- **The bezel with the wider exit**: the ring is now open over 27 mm at the bottom behind z −3.4 (the front 3.4 mm, lip and ribs are whole); whether the puck still sits firmly and the cover still snaps evenly.
- **The bezel ring is now a C at the back** (NEEDS PRINT TEST): the rear 8.3 mm of the ring (z −11.78 … −3.445) is open over 88° (225.8–314.2°), and the base pocket is open in the same sector, so the socket does not hold the C-ends closed there. Cover barbs A2 (ends at 204.5°) and A3 (starts at 340°) sit ~21° and ~26° from the opening edges and may spread the C-ends when they snap in, so the cover may click unevenly or sit looser at the bottom. The wall between the exit side and the nearest crush rib is 1.03 (≥ 0.9, 2 perimeters). Check that all three arms click and the cover does not rock; if the C-ends spread, tell me and I will add a bridge behind the cover.
- Everything that was NEEDS PRINT TEST in v2c: crush rib 0 in the full assembly, spring-tongue preload, snap arms, socket (0.3 radial), module rail (0.2 per side) and latch, bump-on pockets, button hole and nut room, cable grooves, sliding on a press.

## Not checked

- **Where the SH1.0 header is on the board.** It is not in the vendor STEP (base/waveshare_rp2350-touch-lcd-1-28/SOURCE.md: "position unknown"). The wire envelope is checked only from the lower board area (14.5 mm below the display centre) outward; how the wires run from the header across the PCB back, past the cover's spring tongues and the BOOT / RESET tubes, is **not modelled: USER CHECK** before closing the cover (keep the wires off the 4 nubs).
- The lead itself: wire diameter, the plug height on the header, the lead length (~250 mm estimated to reach the button cable behind the unit; **NEEDS CHECK**), whether the Dupont ends are single housings or blocks.
- Wires are rigid envelopes here; real wires bend, bunch and spring. The cover's spring tongues press the board forward over the stack range; extra wires between the PCB back and the cover are not in that force check.
- Everything in v2c's "Not checked" (board and panel from drawings, crush-0 rattle on the smallest lens, button sizes, foot friction, E-moduli, no insertion simulation).

## Files

- Generator `../tools/gen_v2d.py` (calls `gen_v2c.py` → `gen_v2.py`, `gen_v2b.py`; `board.py`). Verifier `../tools/verify_v2d.py` → `cad/DESK-9005.verify.log` (runs `verify_v2.py`'s checks, the v2c bezel checks, the identity checks and the lead checks). Build plan `../tools/build_guide_v2d.py` (also on the docs server's `/manuals`).
- `cad/DESK-9005_assy-desk-display-puck-v2d.json` (script, the source of truth) / `.sc`.
- `exports/` STEP / STL / 3MF per part: puck parts in the puck frame, the base and module in the desk frame.
