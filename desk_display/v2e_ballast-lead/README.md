# desk_display v2e: STOP button lead out through the ballast bore (DESK-9006)

v2d of the tilted desk display for the **Waveshare RP2350-Touch-LCD-1.28** ([v2d_jumper-exit](../v2d_jumper-exit/README.md), DESK-9005) with a straight way out at the back for the STOP button lead. v2d is left as it was.

**Why (user, 2026-12-27):** after v2d: **"I still don thing the jumper cable hole is enugh, just open a path straigh to the back of the base"**. After a preview of options: **"baseBalles can be extuded further to use as opening for the jumper cables"**, and after the preview of that cut: **"yes that looks good! create a pla build plate"**. A back-groove variant was previewed and not chosen.

| Part | What it does |
|---|---|
| **DESK-0016 base-tilt-25-ballast-lead** (new) | DESK-0015 plus one cut, `BaseBallastLead`: a **lead window** from the USB-C / lead pocket into the ballast bore. Its section is the bore's circle (Ø26, axis z 21.5) cut off flat at **z 23** (25.8 wide, 14.5 high, 304 mm²), from y −7.83 (inside the pocket) to the front of the bore (y 10, + 0.5 into it). The approved preview started at y −6; that left a 0.3 mm knife edge between the window's front face and the pocket face below z 12, so the front moved 1.83 mm into the pocket (same window, nothing else changes). The lead now runs down the pocket, through the window, along the top of the ballast bore above the coins and **out of the base back face**. Why z 23: above about z 24.5 the window would break into the puck socket seat; at 23 the wall to the seat is 1.88 mm. The full-size bore still ends at y 10, so coins stop there and cannot slip into the window. v2d's side slot under the base is still there (not used by this route). |
| DESK-0014 bezel-jumper-exit (v2d) | unchanged |
| DESK-0005 back-cover-spring (v2) | unchanged |
| DESK-0008 button-module-stop (v2) | unchanged |

**The lead route:** SH1.0 plug on the board → wires across the PCB back under the cover → out through the **left (−X) lane** of the bezel exit (as v2d) → down the left side of the base pocket → turns back (+Y) into the lead window at z ~20 → rises just behind the front of the ballast bore → runs in the **top groove (teardrop tip) of the bore, above the coins** → out of the base back face (y 43) about 37 mm above the desk, over the module → to the button cable behind the unit. The lead goes into the empty base first, **SH1.0 plug end first from the back face** (step 1); the coins go in under it at the end (step 6).

**Assumptions (mine, not the user's):** as v2d: the full 12-wire lead (the button needs 2 of them), wires ≤ Ø1.0 (28 AWG), bunched to a Ø4.4 round envelope; a 12-pin SH1.0 housing of about 14.0 × 2.9 × 4.25 (JST SHR-12V-S class; **NEEDS CHECK** on the real lead) threaded with 0.2 play; the lead rises 2.5 mm behind the bore front with 0.3 clear, so the coin stack starts at y 15 and **12 coins** fit with 1 mm left for tape. The lead length is the v2d estimate redone for this route.

## Spec (written before the build) and measured

Spec: v2d unchanged except (1) one added cut on the base, the approved preview (chord z 23 or lower, front inside the pocket (preview y −6), to the bore front + 0.5); (2) wall from that cut to the puck socket seat ≥ 1.2 (CAD numbers, not pictures), and to every other base cut ≥ 0.9; (3) the window really joins pocket and bore; (4) the lead (12-wire envelope) passes from the board to the back face with the plug in, cover on, module docked and the coins in, and its SH1.0 plug can be threaded through; (5) coins Ø ≤ 25.8 stop at y 10; (6) foot pockets, latch pocket, dovetail, side slot untouched; (7) prints in the base's orientation (bottom down) without support or slicer warnings; (8) still stable with the coins the bore holds next to the lead. Frames as v2: puck frame P (display centre at the bezel front, +Z out of the display, USB-C at −Y), desk frame W (Z up, −Y toward you, +X to your right). Numbers from `cad/DESK-9006.verify.log` (**101/101 PASS**, SolidCraft 0.70.0).

| Item | Spec | Measured / built |
|---|---|---|
| Base = DESK-0015 + the window | one added cut, nothing else | 28 commands identical to DESK-0015's + `BaseBallastLead` (sketch + extrude cut 18.33 from y −7.83); DESK-0015 cut by the same window = DESK-0016 (104835.723 mm³, difference 1e-11) |
| Volume drop of the cut | = window ∩ DESK-0015 | 109021.610 → 104835.723 mm³: drop 4185.887 = window prism ∩ DESK-0015 4185.887 (the prism alone is 5573.1; the rest was already pocket / bore) |
| Window section | bore circle below the chord z ≤ 23 | 26.0 wide at the axis (z 21.5), 14.5 high (z 8.5 … 23.0), roof chord 25.83; open area at y 2 **304.0 mm²** measured (= profile 304.0); the whole front of the window opens into the pocket (pocket face at z 8.07 at y −7.83, window floor z 8.5); the pocket face meets the roof at y −0.87 |
| Window joins pocket and bore | overlap with both, no other cut | overlaps the pocket cut 1235.3 mm³ and the bore cut 151.8 mm³; 0 with the socket, dovetail, latch pocket, side slot, feet |
| Wall to the puck socket seat | ≥ 1.2 | **1.883** (CAD, window material vs the socket cut); 5.358 to the socket floor recess; sampled cross-check 1.88 at W (0, 0.84, 23.0) |
| Walls to the other cuts | ≥ 0.9, those cuts untouched | dovetail 3.50, latch pocket 2.30, side slot 5.57, foot pockets 14.47 / 66.15 |
| Coins stop at y 10 | Ø25.75 and Ø25.8 | front at y 10.05 free (gap 0.028); 0.05 further forward overlaps 11.0 / 11.1 mm³, 1 mm forward 220 mm³: blocked by the step above z 23 |
| Lead, 12 wires Ø4.4, plug in, cover on, module docked, 12 coins in | free, ≥ 0.2 (≥ 0.1 in the bore tip, see note) | 0 overlaps, 0 unchecked; nearest: flat stack under the cover 0.214 (capacitor C26), pocket lane 1.6, window 0.8, rise behind the bore front 0.203, **bore tip over the coins 0.134** (to the coin stack and the bore), behind the base 5.8 |
| Lead, 4 wires (Ø2.4) in the bore tip | ≥ 0.2 | 1.127 |
| SH1.0 plug threading (empty base) | passes | along the bore and window gap 1.35, up the pocket into the socket gap 2.15; its side section (5.70 diagonal) turns inside the 7.6 pocket / 14.5 window |
| Window roof printing (bottom down) | no support, no slicer warning | one flat bridge at z 23.000: 25.83 wide (x), y −0.87 … 10.5, both long edges on the bore walls (82° from horizontal); slicer: no warnings |
| Stability with the lead in the bore | factor ≥ 1.5, µ ≤ 0.75 | **12 coins: factor 1.52, µ needed 0.72; 12 is also the minimum** (display alone, the v2 model; without the lead, 14 coins: 1.71). With the lead cut down to 4 wires: 13 coins fit, factor 1.60, µ 0.69 |
| Bezel, cover, module | unchanged from v2d | script commands identical to DESK-9005's, STLs byte-identical to v2d's |
| Everything v2 / v2c / v2d checked | as v2d | board and lens fit, ribs, snap cover, tongues, USB-C plug, module, latch, walls, v2d side-slot lead route, islands: all PASS in the log |
| Lead length (estimate) | — | header (far edge, worst case) to the base back face ~118 mm, to the button cable behind the bar ~84 mm more: **~200 mm** (**NEEDS CHECK**) |

## Print

- **PLA build plate (the one asked for):** `exports/plates/DESK-9006_assy-desk-display-puck-v2e_build_plate1-pla_X1.3mf`: 4 parts, ~87 g, ~133 min, Bambu PLA Basic, X2D 0.4, Textured PEI. **No slicer warnings** (output in [docs/plates_slice.log](docs/plates_slice.log)).
- PETG kit (as the earlier versions): `exports/plates/DESK-9006_assy-desk-display-puck-v2e_plate1-petg_X1.3mf`: 4 parts, ~86 g, ~138 min, no slicer warnings.
- If you already printed v2d: only the base DESK-0016 is new; the bezel DESK-0014, the cover DESK-0005 and the module DESK-0008 are the same parts.
- The bezel's rib fit was found in the material of the DESK-0010 fit bezel you tested: printing the bezel in PLA is fine if that was PLA, otherwise **NEEDS PRINT TEST** in PLA.
- Orientation (`print_orient.json`): bezel front face down, cover back face down, base and module bottom down. The lead window's flat roof is one 25.8 mm bridge across the front of the bore; look at it from the back after printing and take off any sagging strand (step 0).

![PLA build plate](exports/plates/DESK-9006_assy-desk-display-puck-v2e_build_plate1-pla_X1.png)

## Print list

<!-- printlist:start -->
<!-- generated by tools/printlist.py; do not edit by hand -->
**4 prints from 4 STL files.** Quantities counted from the assembly `cad/DESK-9006_assy-desk-display-puck-v2e.json` (purchased parts left out). The `.3mf` and `.step` of each part are next to the STL.

| Qty | File (`exports/`) | Part | Material |
|---|---|---|---|
| 1 | `DESK-0005_back-cover-spring_X1.stl` | COVER, BACK, PUCK, SNAP ARMS, 4 SPRING TONGUES, BOOT/RESET PIN HOLES | PETG (PLA test), FDM |
| 1 | `DESK-0008_button-module-stop_X1.stl` | MODULE, STOP BUTTON, 16 MM BUTTON POD TILTED WITH THE DISPLAY, DOVETAIL RAIL + SNAP LATCH INTO THE BASE, CABLE GROOVES | PETG (PLA test), FDM |
| 1 | `DESK-0014_bezel-jumper-exit_X1.stl` | BEZEL, ROUND PUCK, DESK-0013 + JUMPER EXIT: USB TAB OPENING OPENED THROUGH THE BOTTOM WALL 27.2 WIDE FOR THE STOP BUTTON LEAD | PETG (PLA test), FDM |
| 1 | `DESK-0016_base-tilt-25-ballast-lead_X1.stl` | BASE, DESK-0015 + LEAD WINDOW FROM THE USB-C POCKET INTO THE BALLAST BORE: STOP BUTTON LEAD OUT AT THE BACK FACE | PETG (PLA test), FDM |
<!-- printlist:end -->

## Fastener BOM

<!-- fasteners:start -->
<!-- generated by tools/printlist.py from fasteners.json; edit that file -->
No fasteners: the back cover snaps into the bezel, the puck drops into the base and the button module's rail slides into the base channel from behind and clicks in (pull firmly to remove; no tools). Bought extras (not fasteners): 4 self-adhesive bump-on feet 8 mm x ~2.5 mm under the base and 6 more under the button module (10 in all; silicone or rubber), ballast REQUIRED (without it the display tips; minimum count in the README): 12 x EUR 2 coins (or steel discs <= 25.8 mm) in the base bore, under the lead, a USB-C cable with a straight plug whose overmould is <= 12 x 7 mm and <= 22 mm long (NEEDS CHECK), the 16 mm metal push button with cable (TinyTronics ABS16CP11EB3V, already ordered per the vault BOM; its own nut holds it), an SH1.0 12-pin to Dupont lead for the button (user 2026-12-26: "SH1.0 to Dupont lead"; SH1.0 plug on the board's GPIO header inside the puck, threaded through the base at step 1 (SH1.0 plug end in at the base back face, through the ballast bore and up the pocket), plugged onto the board at step 2 before the cover; wires assumed <= 1.0 mm each; length >= ~200 mm: ~118 to the base back face + ~84 to the button cable behind the module bar: NEEDS CHECK) and a 1 kOhm resistor in the button line (from the resistor set).

<!-- fasteners:end -->

## Build plan

Directions: **+Z** up, **−Y** toward you (the display side), **+X** to your right; **left = −X**; the **back face** of the base is its +Y face (where the ballast bore opens). Steps 2–3 are done on the table with the puck face down. The order differs from v2d: the lead goes into the empty base first (step 1), the coins go in last, under the lead (step 6).

[![sort sheet p1](docs/DESK-9006_assy-desk-display-puck-v2e_sort-sheet_A4_p1.png)](docs/DESK-9006_assy-desk-display-puck-v2e_sort-sheet_A4.pdf)

| Part | Size (STL, mm) | How to recognise it |
|---|---|---|
| DESK-0014 bezel-jumper-exit | 46.0 × 46.0 × 11.8 | ring with a thin front lip, a wide notch at the top and a **27 mm wide gap through the bottom wall** |
| DESK-0005 back-cover-spring | 39.6 × 38.6 × 6.7 | disc with 4 slotted tongues, 2 tubes and 3 springy rim arms |
| DESK-0016 base-tilt-25-ballast-lead | 54.0 × 109.8 × 46.0 | wedge with a round socket and a long flat tail; looking into the round bore at the back you see **a window at the front of the bore, low down**, through to the pocket under the socket |
| DESK-0008 button-module-stop | 79.8 × 121.1 × 51.1 | wedge with a sloped face (STOP, round hole), a long arm and bar with a rail |

<!-- prep:start -->
<!-- generated by tools/prep.py from prep.json; edit that file -->
### Step 0: Preparation (mise en place)
Do this list to the loose parts before step 1, so the build never stops for a knife or a missing part, and a part that fails its check shows up now. v2e is v2d with the STOP button lead led straight out at the back (user 2026-12-27: "just open a path straigh to the back of the base", then "baseBalles can be extuded further to use as opening for the jumper cables"): a window from the USB-C / lead pocket into the ballast bore, so the lead runs down the pocket, through the bore above the coins and out of the base back face. Bezel, cover and module are the v2d parts. The lens fit comes from the v2b fit kit (DESK-0010, rib crush 0: user "0 was best"), tested on a loose bezel only; the lead window, the lead in the bore beside the coins, the full assembly, the latch and the button hole are drawn, not printed: **NEEDS PRINT TEST**.
**NEEDS PRINT TEST:** this step-0 procedure (tools, checks, times) is new and has not been tried on a real build of this kit yet; note what fails or is missing and fix prep.json.
**Tools:** Flush cutter and a sharp deburring knife: brims, strings, first-layer lips and bridged slots; Needle files: bed-edge lips on the dovetail channel and the rail (light: 0.2 per side is the slide play); A straightened paperclip (Ø0.9 … 1.2): the BOOT / RESET holes; The real parts: board, STOP button with its nut and cable (TinyTronics ABS16CP11EB3V), one €2 coin, one bump-on foot, the USB-C data cable, the SH1.0 to Dupont lead (not in the base/README.md stock list (bought for this build)): test fits before the build; 12 × €2 coins (all 12: with the lead in the bore 12 is also the minimum), 10 bump-on feet 8 mm, tape: feet (step 1), ballast (step 6) and the button module (step 7); Digital calipers: checks; The sorting sheet printed at 100 % (1 page): laying the parts out.
#### DESK-0014 bezel-jumper-exit ×1
- [ ] **Clean up:** brim off; deburr ONLY the outer bed edge and the inner edge of the lip's window on the front (bed) face (elephant foot, ~0.2, would hold the glass high), the bed edges of the wide FPC notch and of the jumper exit at the bottom. Do not file, scrape or trim the bore, the 6 crush ribs or the USB tab pocket / jumper exit walls (clean them up the same way as the DESK-0010 fit bezel you tested). Tool: flush cutter, deburring knife. Check: the snap groove is clean all round (no strings); the FPC notch and the jumper exit (USB tab opening, 27.2 wide through the bottom wall) are open from the back face to their full depth.
- [ ] **Check:** across two opposite rib tips (0°/180°, 40°/220°, 140°/320°). Tool: calipers. Check: about Ø38.51 as drawn (rib crush 0, gen_v2c RIB_CRUSH), close to what the DESK-0010 fit bezel measured; the bore wall between the ribs is Ø39.01. Do not file the ribs.
- [ ] **Test-fit:** the board display-down into the bezel, USB-C tab into the tab pocket, then out again (no cover). Tool: the board. Check: the glass goes fully onto the lip (even step all round in the window) and the ribs hold it without rattling (NEEDS PRINT TEST).
- [ ] **Test-fit:** the SH1.0 to Dupont lead's wires laid into the jumper exit from the back (bezel alone, no board), on the left (-X) side. Tool: the lead. Check: the wires lie in the left lane beside the USB-C opening without catching (NEEDS PRINT TEST).
#### DESK-0005 back-cover-spring ×1
- [ ] **Clean up:** brim off; deburr the back (bed) face edges. Tool: flush cutter, deburring knife. Check: the cover lies flat; the 3 snap arms and their barbs are whole.
- [ ] **Cut:** the first layer free round each of the 4 spring tongues wherever elephant foot bridged its 0.5 slot (the tongues are the bed-most 0.9 of the disc). Tool: sharp knife from the back face. Check: each tongue moves on its own when pressed by a fingertip and springs back.
- [ ] **Check:** the 2 BOOT / RESET paperclip holes (Ø1.8, in the guide tubes). Tool: straightened paperclip. Check: it passes right through each tube with no catch (in the build it goes 3.71 mm in to the button).
#### DESK-0016 base-tilt-25-ballast-lead ×1
- [ ] **Clean up:** brim off; deburr the bottom (bed) face edges, above all the dovetail channel's mouth (elephant foot narrows it), the 4 bump-on pockets, the USB-C / lead pocket's lower edge and the edges of the lead side slot (bottom, left side); look into the ballast bore from the back: the flat roof of the lead window (one bridge across the bore front, 25.8 wide) should be clean, take off any sagging strand that hangs into the window. Tool: flush cutter, deburring knife, needle file (lightly). Check: no lip at the channel mouth; the latch pocket, the side slot roof and the lead window roof are clean (no strings).
- [ ] **Test-fit:** one €2 coin into the ballast bore from the back, pushed fully forward, then out; one bump-on into a pocket (backing paper still on). Tool: a coin, a bump-on. Check: the coin slides in flat and stops at the step at the front of the bore (it must not drop into the window below); the bump-on sits in the pocket.
- [ ] **Test-fit:** the USB-C plug up its pocket from below (no board yet). Tool: the USB-C cable. Check: the plug overmould fits (drawn for ≤ 12 × 7 × 22: NEEDS CHECK) and the cable bends into the bottom channel.
- [ ] **Test-fit:** the SH1.0 plug end of the lead in at the back face, along the bore and through the window, up the left side of the pocket and out of the socket, then back out the same way. Tool: the lead. Check: the plug passes without forcing (drawn for a 14 × 2.9 × 4.25 housing with 1.35 mm to spare: NEEDS PRINT TEST).
#### DESK-0008 button-module-stop ×1
- [ ] **Clean up:** brim off; deburr the bottom (bed) face edges, the 6 bump-on pockets and the cable grooves (6 wide, they open on the bed face); no support should be in the part (it prints without). Tool: flush cutter, deburring knife. Check: the cable notch and grooves are open along their whole run.
- [ ] **Cut:** the latch tongue free: its 0.6 slot must be open over the whole 24 mm length and full height; cut any first-layer bridge or string in the slot. Tool: sharp knife. Check: the tongue bends down by hand about 1 mm and springs back; the barb on it is clean and square (NEEDS PRINT TEST).
- [ ] **Test-fit:** the real STOP button in the Ø16.3 teardrop hole: thread it through from the front, run its nut on from behind through the open bottom, then take it out again. If a skin, a string or a sag from the cavity's ceiling bridge is in the way, cut it free. Tool: the button + nut, knife. Check: the M16 thread passes (Ø16 is NEEDS CHECK on the real button), the head lies flat on the sloped face, the nut turns on by hand.
- [ ] **Test-fit:** the rail into the base channel (DESK-0016) from behind, about 10 mm only (not to the click: spare the barb), then pull it out. Tool: fingers. Check: it slides with no binding along the flanks (0.2 per side drawn); file only the lip at a bed edge, never the flanks.
#### Bought parts count
- [ ] **Check:** 12 × €2 coins, 10 bump-on feet (4 base + 6 module), tape, the USB-C data cable with a straight plug, the STOP button with nut and cable, the SH1.0 to Dupont lead (goes into the base at step 1, onto the board at step 2) and a 1 kΩ resistor, the board. Tool: the sorting sheet. Check: all on the bench.
#### Lay out
- [ ] **Lay out:** Lay every printed part on its outline on the sorting sheet ([PDF](docs/DESK-9006_assy-desk-display-puck-v2e_sort-sheet_A4.pdf), 1 page, print at 100 %), the prepared ones with their checks done, the bought parts beside them. Check: no outline is left empty.
![Step 0: the parts laid out, the ones with preparation work coloured and named](docs/build/step0_prep.png)
<!-- prep:end -->

1. **Feet and lead into the empty base.** Turn DESK-0016 upside down and stick 4 bump-ons into the pockets under it, then stand it up again. Take the SH1.0 to Dupont lead and push its **SH1.0 plug end** into the round ballast bore at the back face (−Y, into the bore), low in the bore: at the front of the bore it goes through the window into the pocket under the socket. Steer it up the **left (−X) side** of the pocket and out of the socket. Pull about 12 cm out at the front; the Dupont ends stay behind the base.

   Check: the plug came through without forcing (step 0 tried it once).

   ![step 1](docs/step1_lead-through-base.png)
2. **Board into the bezel, lead plugged in.** Lay DESK-0014 face down on a clean cloth next to the base. Plug the lead's SH1.0 plug into the board's SH1.0 GPIO header (the vault BOM calls it P2) while the board is still loose. Drop the board in, display down (−Z): its flat cable at the top goes into the wide notch, the USB-C tab into the opening at the bottom, the glass rests on the lip. Lay the lead's wires flat across the board's back to the bottom and into the **left lane** of the bottom opening (left of the USB-C socket with the USB-C side away from you), keeping them off the 4 round press spots near the rim; the rest of the lead runs to the base. **USER CHECK:** where the header sits on your board and that its plug and the wires lie flat under the cover (not modelled).

   Check: the glass shows an even step all round in the window and does not rock on the lip.

   ![step 2](docs/step2_board-into-bezel.png)
3. **Back cover.** Hold DESK-0005 with the nubs down (−Z) and the two tubes over the two buttons (BOOT is Key3, on your right, +X). Press it straight in (−Z) until all three arms click, wires still in the left lane (they pass between the cover and the board, out through the opening). To take the cover off again: push a straightened paperclip into each small release hole in the bezel's side and lever the cover out at the top notch.
   ![step 3](docs/step3_back-cover.png)
4. **Puck into the base.** Push the puck into the socket along the display axis (about +Y), USB-C opening at the bottom, lead on the left, while you pull the lead's slack out at the back face. It only leans in an open half-cradle (0.3 radial play): keep a hand on it until the USB plug is in.
   ![step 4](docs/step4_puck-into-base.png)
5. **USB-C data cable** (straight plug). Lay the unit on its back, hold the puck in with a thumb and push the plug up the pocket from below into the board, **right of the lead** (the lead stays in the left half of the pocket). Lay the cable on the desk along the middle of the bottom channel, out at the back.
   ![step 5](docs/step5_usb-cable.png)
6. **Ballast under the lead (REQUIRED: all 12 coins).** At the back face, lift the lead into the top of the bore (the pointed groove at the top) and hold it there with a finger. Push 12 €2 coins (or steel discs ≤ 25.8) into the bore, flat faces forward (−Y), **under** the lead, until they stop at the front where the lead goes down into the window. Tape the bore shut over the coins; the lead comes out at the top edge of the tape.

   Warning: with the lead in the bore, 12 coins are both what fits and the minimum for the display not to tip (factor 1.52): do not leave any out.

   ![step 6](docs/step6_ballast-under-lead.png)
7. **Button into the module.** Take the nut off the button. Feed the button's cable in through the hole in the sloped face, from the front, along the button axis, and push the button in until its head sits on the face (test-fitted in step 0). Inside the pod, slide the nut over the cable's free end and up to the thread, reach in through the open bottom and screw it on from behind, finger-tight plus a quarter turn. Run the cable out through the notch in the pod's back wall, along the groove under the arm and the bar, out at the back. Stick 6 bump-ons into the pockets under the module.
   ![step 7](docs/step7_button-into-module.png)
8. **Module onto the display.** Set the module's rail into the base channel from behind (rail groove over the USB-C cable) and push it forward (−Y) until the latch clicks; the lead leaves the back face high above the module, so nothing but the USB-C cable runs under the rail. To take the module off, pull it straight back firmly. Then join the button cable to the lead behind the unit and wire the button's NO contact between **GP17 (P2 pin 8)** through a 1 kΩ series resistor and **GND (pin 1 or 5)**, as in [STOP button wiring](#stop-button-wiring).

   Warning: STOP is a software stop, not a hardware power-off (see below).

   ![step 8](docs/step8_module-onto-display.png)

**BOOT / RESET (board):** Ø1.8 holes in the back cover. **BOOT** is at +X seen from the front (Key3), **RESET** at −X (Key4). A paperclip goes 3.71 mm in. To flash: hold BOOT and press RESET briefly (both holes checked clear in step 0).

**STOP button (module):** press = stop. Hold 2 s while latched = reset (vault BOM, firmware not written yet).

### STOP button wiring

From the vault BOM (`01-Projects/hardware-test-safety-box-bom.md`, "Interface: the 12-pin SH1.0 header (P2)"): the button's NO contact goes between **GP17 = pin 8** (input with pull-up) and **GND = pin 1 or 5**, with a **1 kΩ** resistor in series (+ 100 nF to GND if you have it). Count pin 1 from the marked end of the connector and check GND with a multimeter before wiring. **USER CHECK:** which connector on the real board is P2 and which Dupont wire is pin 8 / pin 1 on your lead.

Warning: STOP is a software stop, not a hardware power-off. It only works while the watchdog firmware runs on the board (not written yet); keep a hand near the SO-101 power switch during first tests (vault BOM).

## NEEDS PRINT TEST

- **The lead window and the lead in the bore**: whether the real lead goes in plug-first from the back (step 1), turns from the window up the pocket, and lies in the top groove of the bore while the coins slide in under it. The 12-wire round envelope clears the coins and the bore by only 0.134 mm each in the groove (real wires flatten into it; a lead cut down to the 2–4 wires the button needs leaves ~1 mm).
- **Coins and lead share the bore (less ballast room)**: 12 coins fit beside the lead (v2d: 14), and 12 is also the minimum for factor 1.5 on the v2 tipping model. If the display tips on a tap, cut the lead down to 4 wires (room for 13 coins, factor 1.60) or use the docked module as extra footing.
- **The window roof**: a flat 25.8 mm bridge in PLA/PETG; check it for sagging strands that could catch the lead.
- **The SH1.0 plug size** (14.0 × 2.9 × 4.25 assumed): if your plug is bigger, it still has 1.35 mm along the bore and 2.15 mm in the pocket.
- Everything that was NEEDS PRINT TEST in v2d: the bezel jumper exit (bezel ring a C at the back, cover snap at the bottom), crush rib 0 in the full assembly, spring-tongue preload, snap arms, socket (0.3 radial), module rail (0.2 per side) and latch, bump-on pockets, button hole and nut room, cable grooves, sliding on a press.

## Not checked

- **Where the SH1.0 header is on the board** (not in the vendor STEP; as v2d): the wires from the header across the PCB back are not modelled: **USER CHECK** before closing the cover.
- The lead itself: wire diameter, plug size, length (~200 mm estimated, **NEEDS CHECK**). Wires are rigid round envelopes here; real wires bend, bunch and spring; the bend where the lead rises behind the bore front is drawn as a straight 2.5 mm offset.
- Coins pushing on the lead where it rises: the front coin can press the lead against the bore's front step; not modelled (tape lightly, do not force the stack).
- The tipping model is v2's (display alone, PLATE_G 52 g scaled by the solid volume, not this plate's grams); the docked module adds footing that the 1.52 does not count.
- Everything in v2d's "Not checked" (board and panel from drawings, crush-0 rattle on the smallest lens, button sizes, foot friction, E-moduli, no insertion simulation).

## Files

- Generator `../tools/gen_v2e.py` (calls `gen_v2d.py` → `gen_v2c.py` → `gen_v2.py`, `gen_v2b.py`; `board.py`). Verifier `../tools/verify_v2e.py` → `cad/DESK-9006.verify.log` (the identity and window checks, the lead through the bore, tipping with the lead in, plus every v2 / v2c / v2d check). Build plan `../tools/build_guide_v2e.py` (also on the docs server's `/manuals`).
- `cad/DESK-9006_assy-desk-display-puck-v2e.json` (script, the source of truth) / `.sc`.
- `exports/` STEP / STL / 3MF per part: puck parts in the puck frame, the base and module in the desk frame.
