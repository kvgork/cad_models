# desk_display v2f: compact tall stand, STOP lead out of the back of the puck (DESK-9007)

v2e of the tilted desk display for the **Waveshare RP2350-Touch-LCD-1.28** ([v2e_ballast-lead](../v2e_ballast-lead/README.md), DESK-9006) reworked into a stand that holds only the puck. v2e is left as it was.

**Why (user, 2026-12-30):** **"desk lcd holder: give the puck more room in the back for the jumpercables. Let the jumpercables come out of the back. make the puck holder smaller and taller so that the usb c cable can actually make the bend. update the assembly guide doc"**. The user's answers to the follow-up questions (through the coordinator): the jumper leads leave **through the back of the puck and hang free to the button** (no lead channel in the stand); the USB-C cable is a **straight plug, "assume typical"**; **puck holder only**: the STOP button module no longer docks on the stand.

| Part | What it does |
|---|---|
| **DESK-0017 bezel-deep-back** (new) | DESK-0013 (v2c: fit-tested lens seat, rib crush 0, USB tab pocket) with its back face **4.5 mm further back**: the shell, bore, FPC notch, USB notch, snap groove and release holes are the same functions moved back. In front of the old cover face it is the same solid as DESK-0013 (checked by volume). Why the bezel changes (the brief preferred keeping it): a deeper *cover* alone cannot keep the v2 snap (arms in the bezel groove, printed flat) and still carry the PCB nubs and BOOT/RESET tubes without a bridged roof or arms printed in the air. DESK-0013 rather than DESK-0014 as the base: the v2d jumper exit at the bottom is not needed any more, the lead leaves through the cover. |
| **DESK-0018 back-cover-deep-lead-hole** (new) | DESK-0005 (v2) at the new depth: the same disc, snap arms, barbs and spring tongues (the snap fit is v2's). The nubs stand on **1.5 × 3 posts** on the tongue tips so they press the PCB at the v2 height (preload and tongue strain as v2); the BOOT/RESET tubes are 4.5 longer. Added: a **lead hole 11.5 × 6.5** (stadium, centre P (0, 4.7)), between the two upper tongue slots and above the stand top. |
| **DESK-0019 stand-tall-25-usb-bend** (new) | Holds only the puck (v2 socket at 25°). Display centre **71 mm** above the stand bottom (v2–v2e: 51). A **plug slot** runs down the plug axis and opens at the front bottom (the plug goes in from below), a **cable chamber** shaped round the R15 bend and the largest bend that still reaches the desk, and a **tunnel** under the stand (8 wide, open at the bottom) takes the cable out of the back. Ballast: **7 + 7 coins** in two side bores (as far forward as the front face allows) and **19** in a rear bore. 4 bump-ons. Footprint **49.2 × 93.0** mm. |
| **DESK-0020 button-foot-ballast** (new) | The module alone (35 g printed) slides at 0.4 N and tips at 0.7 N when pressed 30° to the side (verify log), so it gets a foot: the **v2 base's dock** (same dovetail channel and latch pocket, checked identical) in a 7.5 mm plate, plus a **coin tower** for 20 € 2 coins lying flat. The module rail slides in from behind and clicks in as on v2–v2e. |
| DESK-0008 button-module-stop (v2) | unchanged (script and STL identical to v2e's) |

**The STOP lead:** SH1.0 plug on the board's GPIO header → wires flat over the back parts in the free layer under the cover (8.46 mm from PCB back to cover on the thickest panel stack, v2: 3.96) → **out through the cover's lead hole** → over the stand's flat top, down its back → loose through the air to the button module beside the stand. No channel in the stand (user decision).

**The USB-C cable:** plug up the slot from below into the board's tab at the bottom of the puck; the cable bends back (115° turn, R ≥ 15) inside the stand and leaves through the tunnel at the **back** (my choice: a side exit needs only ~62 mm display height and a forward exit ~57, but both leave the cable on the desk beside or in front of the display; out of the back it runs toward the computer).

**Assumptions (mine, not the user's):**
- USB-C plug: straight, overmould (plug body + strain relief) **28 mm** long beyond the receptacle mouth, 12 × 7 section, cable **Ø4**, minimum bend radius **15 mm** at the centreline (from the brief's "assume typical": **NEEDS CHECK** on the real cable). The display centre is the exact fit (69.65) + 1 mm margin, rounded up to 71.
- STOP lead as v2d / v2e: 12 wires ≤ Ø1.0 bunched to a Ø4.4 envelope; SH1.0 12-pin plug about 14.0 × 2.9 × 4.25 (**NEEDS CHECK**). The header's position on the board is not in the vendor STEP: the wire path is checked from an assumed start at P (−8, −1.5) (free area, clear of C26) to the hole; the layer is free everywhere the bundle was checked, but **USER CHECK** where the plug sits.
- Ballast € 2 coins (Ø25.75 × 2.2, 8.5 g) as v2; 25° tilt kept (the cable bend is solved by the height, so no reason to change the viewing angle).
- The stand's tipping model is v2's (2 N tap normal to the glass at the top of the image, bump-ons 2.5, µ 0.75) with the printed grams of each part from the slicer (`docs/part_grams.json`).
- The button unit stands beside the stand on the right in the assembly (75 mm to +X); where it goes on the desk is up to the user.

## Spec (written before the build) and measured

Spec: (1) room behind the PCB for the SH1.0 plug and the lead, the lead out of the back of the puck through a hole in the cover with the cover on and the board in, clear of C26, snap fit as v2; (2) a straight USB-C plug (28 overmould, Ø4, R15) fits between puck and desk and its cable runs out without being forced, as a checked envelope against the stand and the desk plane; (3) a stand that holds only the puck, footprint as small as stability allows, tipping factor ≥ 1.5 with the v2 touch model and µ ≤ 0.75 at the new height; (4) the button module stands alone and does not tip under a ~10 N press; (5) walls ≥ 1.2 in the stand / foot, ≥ 0.9 in the puck (as v2); (6) prints without support or slicer warnings; (7) every v2 puck check still passes at the new depth. Frames as v2: puck frame P (display centre at the bezel front, +Z out of the display, USB-C at −Y), desk frame W (Z up, −Y toward you, +X to your right, stand bottom z 0, desk z −1.7 under the bump-ons). Numbers from `cad/DESK-9007.verify.log` (**76/76 PASS**, SolidCraft 0.70.0).

| Item | Spec | Measured / built |
|---|---|---|
| Display centre height | plug + overmould + R15 bend + cable on the desk | **71.0** above the stand bottom (72.7 above the desk); exact fit 69.65 + margin 1.35. Stand top 64.1, display top ~92 |
| Stand footprint | as small as stability allows | **49.2 × 93.0 = 4576 mm²** (v2e base 54 × 109.8 = 5929 mm² with the 80 × 121 module docked behind it); width = side coin bores (7 coins each) + walls, socket side wall 1.30 |
| Tipping (2 N tap, top of the image) | factor ≥ 1.5, µ ≤ 0.75 | **33 coins: factor 1.62, µ needed 0.41**; minimum 14 side + 13 rear = 27 coins; no coins: factor 0.35 (mass 85 g printed). Static CoM inside the feet with and without coins |
| Ballast | € 2 coins | 7 + 7 (side bores, 16.4 long) + 19 (rear bore, 44.2) = **33 coins, 280 g**, 1 mm tape room at each mouth |
| USB-C plug 12 × 7 × 28 in place | gap ≥ 0.25 | 0.30 (bezel USB notch); slot 14 wide, 0.8 over / under the body |
| USB-C plug insertion from below | free | path up the slot from under the stand: gap 0.80 |
| USB-C cable Ø4, R15 bend and largest bend R15.95 | free, ≥ 1.0 to the stand | R15 bend 1.49, its run in the tunnel 1.50; R15.95 bend 1.50, its run on the desk 2.00; 0 overlaps, 0 unchecked; any bend radius between lies between the two (circles tangent at the overmould end) |
| Desk plane | cable reaches the desk without force | R15 cable bottom 1.35 above the desk (leaves the tunnel and drops onto the desk); R15.95 on the desk |
| Room behind the PCB | plug + lead | 8.46 mm PCB back to cover (thickest stack; v2 3.96) ≥ 4.25 standing plug + 2 wire bends |
| STOP lead Ø4.4, board in (thickest stack), cover on | free, ≥ 0.2 | 0 overlaps / 0 unchecked; layer under the cover 0.30 (cover face), through the hole 1.05, over the stand top 0.43, down the back 0.43–0.8 |
| Lead hole | walls ≥ 1.2, above the stand top, Dupont ends pass | walls 1.43 to the nearest tongue slot, 5.14 to a tube, 10.73 to the rim; bottom edge 1.33 above the stand top (z 65.43 vs 64.10); a 2 × 2 Dupont block (5.6 square) and the SH1.0 plug end-first (5.70 diagonal) pass the 6.5 height |
| Bezel = DESK-0013 + deeper back | front unchanged | DESK-0013 fully inside DESK-0017 (0.0000 mm³ missing); in front of the old cover face both are the same solid (3495.181 mm³ each and overlap); 1478.8 mm³ added behind |
| Cover = DESK-0005 moved back 4.5 | snap parts unchanged | DESK-0005 moved back minus DESK-0018 = the lead hole only (130.612 mm³ = 65.305 mm² × 2.0); added 183.224 = 4 posts + 4 nub tips + 2 tube extensions (183.220 expected) |
| v2 puck checks at the new depth | as v2 | lens + ribs (crush 0), FPC path from the deeper back, board over thin / nominal / thick stack, nub preload, keep-outs, cover ≥ 0.35, paperclip path (8.21 mm deep now, v2 3.71), tubes, snap barbs on the groove, puck in the socket (0.05), tongues clear the floor, key holes, snap 1.98 % / tongue 1.93 % strain, walls: all PASS in the log |
| Stand walls | ≥ 1.2 | coin bores to plug slot 1.20, to each other 1.21, to the chamber / tunnel 1.35, to the front faces 1.20, over the bump-on pockets 1.20 (CAD tool bodies + sampled outlines) |
| Module alone | — | slides at 0.4 N, tips at 0.7 N (30° toward +X) and 0.4 N (30° upward): needs the foot |
| Module + foot (20 coins, 229 g) | no tip at 2.5 N × 1.5 and **10 N** (axis, ±30° sides, 30° down) | along the axis: never tips (press line meets the desk 13.7 mm inside the feet); 30° toward +X tips at 12.7 N, toward −X and downward never; 30° upward (reported, not required) 3.1 N |
| Module + foot sliding | 2.5 N along the axis | slides at **2.86 N** (µ 0.75 assumed). **10 N: NOT MET** (needs ~800 g or the foot stuck down) |
| Module dock in the foot | as v2 | dovetail profile and latch pocket identical to the v2 base's; rail play 0.175 (v2 value 0.171); no overlap |
| Bump-on pockets (Ø8.4) | ≥ 1.2 from every edge | 1.50 from the plate / outer edges (foot and stand) |
| Islands (print orientation) | none | 0 islands in all 5 parts (print orientation of `print_orient.json`) |

## Print

- **PLA build plate:** `exports/plates/DESK-9007_assy-desk-display-puck-v2f_build_plate1-pla_X1.3mf`: 5 parts, PLA_G, Bambu PLA Basic, X2D 0.4, Textured PEI. **No slicer warnings** (output in [docs/plates_slice.log](docs/plates_slice.log)).
- PETG kit: `exports/plates/DESK-9007_assy-desk-display-puck-v2f_plate1-petg_X1.3mf`: 5 parts, PETG_G, no slicer warnings.
- Grams per part (PLA, slicer): stand 57, foot 24, bezel 5, cover 3, module ~35.
- If you already printed v2e: only the module DESK-0008 is the same part; the bezel, cover and stand are new, and the foot is new.
- The bezel's rib fit comes from the DESK-0010 fit bezel you tested; in PLA it is fine if that was PLA, otherwise **NEEDS PRINT TEST**.
- Orientation (`print_orient.json`): bezel front face down, cover back face down, stand, foot and module bottom down. The coin bores are teardrops; the cable chamber roof turns into the flat tunnel roof, an 8 mm bridge.

![PLA build plate](exports/plates/DESK-9007_assy-desk-display-puck-v2f_build_plate1-pla_X1.png)

## Print list

<!-- printlist:start -->
<!-- generated by tools/printlist.py; do not edit by hand -->
**5 prints from 5 STL files.** Quantities counted from the assembly `cad/DESK-9007_assy-desk-display-puck-v2f.json` (purchased parts left out). The `.3mf` and `.step` of each part are next to the STL.

| Qty | File (`exports/`) | Part | Material |
|---|---|---|---|
| 1 | `DESK-0008_button-module-stop_X1.stl` | MODULE, STOP BUTTON, 16 MM BUTTON POD TILTED WITH THE DISPLAY, DOVETAIL RAIL + SNAP LATCH INTO THE BASE, CABLE GROOVES | PETG (PLA test), FDM |
| 1 | `DESK-0017_bezel-deep-back_X1.stl` | BEZEL, ROUND PUCK, DESK-0013 FRONT (LENS SEAT, CRUSH RIBS 0, USB TAB POCKET) 4.5 MM DEEPER AT THE BACK: SNAP GROOVE MOVED BACK, ROOM FOR THE STOP BUTTON LEAD | PETG (PLA test), FDM |
| 1 | `DESK-0018_back-cover-deep-lead-hole_X1.stl` | COVER, BACK, PUCK, DESK-0005 SNAP ARMS AND SPRING TONGUES 4.5 MM FURTHER BACK, NUB POSTS, LONGER BOOT/RESET TUBES, LEAD HOLE 11.5 X 6.5 | PETG (PLA test), FDM |
| 1 | `DESK-0019_stand-tall-25-usb-bend_X1.stl` | STAND, TILTED 25 DEG PUCK SOCKET, DISPLAY CENTRE 71 HIGH, USB-C PLUG SLOT + R15 CABLE BEND CHAMBER + TUNNEL TO THE BACK, 3 COIN BORES | PETG (PLA test), FDM |
| 1 | `DESK-0020_button-foot-ballast_X1.stl` | FOOT, STOP BUTTON MODULE, DOCK PLATE (V2 DOVETAIL CHANNEL + LATCH POCKET FOR THE DESK-0008 RAIL) + COIN TOWER, BUTTON STANDS ALONE ON THE DESK | PETG (PLA test), FDM |
<!-- printlist:end -->

## Fastener BOM

<!-- fasteners:start -->
<!-- generated by tools/printlist.py from fasteners.json; edit that file -->
No fasteners: the back cover snaps into the bezel, the puck drops into the stand, the button module's rail slides into the foot channel from behind and clicks in (pull firmly to remove; no tools). Bought extras (not fasteners): 4 self-adhesive bump-on feet 8 mm x ~2.5 mm under the stand, 6 under the button module and 4 under its foot (14 in all; silicone or rubber); ballast REQUIRED (without it the display tips; minimum count in the README): 33 x EUR 2 coins in the stand (7 in each side bore, 19 in the rear bore) and 20 in the foot tower (53 in all, or steel discs <= 25.8 mm), held with a strip of tape at each bore mouth; a USB-C cable with a straight plug whose overmould is <= 12 x 7 mm and <= 28 mm long, cable Ø <= 4 mm, bend radius <= 15 mm (assumed typical, NEEDS CHECK); the 16 mm metal push button with cable (TinyTronics ABS16CP11EB3V, per the vault BOM; its own nut holds it); an SH1.0 12-pin to Dupont lead for the button (user 2026-12-26: "SH1.0 to Dupont lead"; SH1.0 plug on the board's GPIO header inside the puck, its Dupont ends threaded out through the cover's lead hole before the cover goes on; wires assumed <= 1.0 mm each; length >= ~250 mm: inside the puck + over the stand to the button module beside it, NEEDS CHECK) and a 1 kOhm resistor in the button line (from the resistor set).

<!-- fasteners:end -->

## Build plan

Directions: **+Z** up, **−Y** toward you (the display side), **+X** to your right; the **back** of the stand is its +Y side (where the rear coin bore and the cable tunnel open). Steps 2–3 are done on the table with the puck face down.

[![sort sheet p1](docs/DESK-9007_assy-desk-display-puck-v2f_sort-sheet_A4_p1.png)](docs/DESK-9007_assy-desk-display-puck-v2f_sort-sheet_A4.pdf)

| Part | Size (STL, mm) | How to recognise it |
|---|---|---|
| DESK-0017 bezel-deep-back | 46.0 × 46.0 × 16.3 | ring with a thin front lip and a wide notch at the top; deeper than the v2 bezels (16.3) |
| DESK-0018 back-cover-deep-lead-hole | 39.6 × 38.6 × 11.2 | disc with 4 slotted tongues carrying tall posts, 2 tubes, 3 springy rim arms and an **oval hole** in the upper half |
| DESK-0019 stand-tall-25-usb-bend | 49.2 × 93.0 × 64.1 | tall wedge with a round socket, two round holes in the sides, one in the back and a slot at the front bottom |
| DESK-0020 button-foot-ballast | 68.5 × 84.0 × 46.2 | flat plate with a dovetail channel underneath and a round tower |
| DESK-0008 button-module-stop | 79.8 × 121.1 × 51.1 | wedge with a sloped face (STOP, round hole), a long arm and bar with a rail |

<!-- prep:start -->
<!-- generated by tools/prep.py from prep.json; edit that file -->
### Step 0: Preparation (mise en place)
Do this list to the loose parts before step 1, so the build never stops for a knife or a missing part, and a part that fails its check shows up now. v2f (user 2026-12-30: "give the puck more room in the back for the jumpercables. Let the jumpercables come out of the back. make the puck holder smaller and taller so that the usb c cable can actually make the bend"): a puck 4.5 mm deeper (bezel DESK-0017, cover DESK-0018 with a lead hole), a compact stand DESK-0019 that holds only the puck (display centre 71 mm high so a straight USB-C plug can bend R15 under it), and the STOP button module DESK-0008 (unchanged) on its own foot DESK-0020. The lens seat is DESK-0013's (rib crush 0, from the v2b fit kit: user "0 was best"); everything else is drawn, not printed: **NEEDS PRINT TEST**.
**NEEDS PRINT TEST:** this step-0 procedure (tools, checks, times) is new and has not been tried on a real build of this kit yet; note what fails or is missing and fix prep.json.
**Tools:** Flush cutter and a sharp deburring knife: brims, strings, first-layer lips and bridged slots; Needle files: bed-edge lips on the foot's dovetail channel and the module rail (light: 0.2 per side is the slide play); A straightened paperclip (Ø0.9 … 1.2, about 30 mm long): the BOOT / RESET holes (8.2 mm deep now); The real parts: board, STOP button with its nut and cable (TinyTronics ABS16CP11EB3V), one €2 coin, one bump-on foot, the USB-C data cable, the SH1.0 to Dupont lead (not in the base/README.md stock list (bought for this build)): test fits before the build; 53 × €2 coins (33 stand + 20 foot), 14 bump-on feet 8 mm, tape: feet (steps 1, 8), ballast (steps 6, 8); Digital calipers: checks; The sorting sheet printed at 100 %: laying the parts out.
#### DESK-0017 bezel-deep-back ×1
- [ ] **Clean up:** brim off; deburr ONLY the outer bed edge and the inner edge of the lip's window on the front (bed) face (elephant foot, ~0.2, would hold the glass high) and the bed edges of the FPC notch. Do not file, scrape or trim the bore, the 6 crush ribs or the USB tab pocket. Tool: flush cutter, deburring knife. Check: the snap groove (now 4.5 mm further back than on DESK-0013) is clean all round; the FPC notch is open from the back face to its full depth.
- [ ] **Check:** across two opposite rib tips (0°/180°, 40°/220°, 140°/320°). Tool: calipers. Check: about Ø38.51 as drawn (rib crush 0, as DESK-0013); the bore wall between the ribs Ø39.01. Do not file the ribs.
- [ ] **Test-fit:** the board display-down into the bezel, USB-C tab into the tab pocket, then out again (no cover). Tool: the board. Check: the glass goes fully onto the lip and the ribs hold it without rattling (NEEDS PRINT TEST).
#### DESK-0018 back-cover-deep-lead-hole ×1
- [ ] **Clean up:** brim off; deburr the back (bed) face edges and the edge of the lead hole (11.5 × 6.5). Tool: flush cutter, deburring knife. Check: the cover lies flat; the 3 snap arms and barbs and the 4 nub posts (1.5 × 3, 5.9 tall, on the tongue tips) are whole.
- [ ] **Cut:** the first layer free round each of the 4 spring tongues wherever elephant foot bridged its 0.5 slot. Tool: sharp knife from the back face. Check: each tongue (with its post and nub) moves on its own when pressed and springs back.
- [ ] **Check:** the 2 BOOT / RESET paperclip holes (Ø1.8, in the guide tubes). Tool: straightened paperclip. Check: it passes right through each tube with no catch (in the build it goes 8.2 mm in to the button).
- [ ] **Test-fit:** the lead's Dupont ends through the lead hole, singly or as a 2 × 2 block, then back out. Tool: the SH1.0 to Dupont lead. Check: they pass without forcing (hole 6.5 high vs a 5.6 mm 2 × 2 block, NEEDS PRINT TEST).
#### DESK-0019 stand-tall-25-usb-bend ×1
- [ ] **Clean up:** brim off; deburr the bottom (bed) face edges, above all the plug slot's mouth at the front bottom, the cable tunnel (8 wide, open on the bed face) and the 4 bump-on pockets; look up the slot and into the cable chamber: take off any sagging strand from the chamber roof / tunnel bridge. Tool: flush cutter, deburring knife. Check: the slot, chamber and tunnel are open end to end (look through from the front bottom to the back).
- [ ] **Test-fit:** one €2 coin into each of the 3 coin bores (left, right, back), pushed to the end, then out; one bump-on into a pocket (backing paper still on). Tool: a coin, a bump-on. Check: the coin slides in flat; the bump-on sits in the pocket.
- [ ] **Test-fit:** the USB-C plug up the slot from the front bottom (no puck yet), then its cable bent back into the chamber and pressed up into the tunnel. Tool: the USB-C cable. Check: the overmould fits (drawn for ≤ 12 × 7 × 28) and the cable lies in the tunnel without being forced (bend radius ≥ 15 assumed: NEEDS CHECK).
#### DESK-0020 button-foot-ballast ×1
- [ ] **Clean up:** brim off; deburr the bottom (bed) face edges, above all the dovetail channel's mouth and the 4 bump-on pockets; the latch pocket roof and the channel roof (24 mm bridges) should be clean. Tool: flush cutter, deburring knife, needle file (lightly). Check: no lip at the channel mouth; no strings in the latch pocket.
- [ ] **Test-fit:** one €2 coin into the tower, then out (turn the foot over). Tool: a coin. Check: it drops in flat and falls out again (Ø26.4 drawn for Ø25.75 coins: NEEDS PRINT TEST).
#### DESK-0008 button-module-stop ×1
- [ ] **Clean up:** brim off; deburr the bottom (bed) face edges, the 6 bump-on pockets and the cable grooves. Tool: flush cutter, deburring knife. Check: the cable notch and grooves are open along their whole run.
- [ ] **Cut:** the latch tongue free: its 0.6 slot must be open over the whole 24 mm length. Tool: sharp knife. Check: the tongue bends down by hand about 1 mm and springs back (NEEDS PRINT TEST).
- [ ] **Test-fit:** the real STOP button in the Ø16.3 teardrop hole, nut on from behind, then out again. Tool: the button + nut, knife. Check: the M16 thread passes (Ø16 NEEDS CHECK on the real button), the nut turns on by hand.
- [ ] **Test-fit:** the rail into the foot channel (DESK-0020) from behind, about 10 mm only (not to the click), then pull it out. Tool: fingers. Check: it slides with no binding (0.2 per side drawn); file only a bed-edge lip, never the flanks.
#### Bought parts count
- [ ] **Check:** 53 × €2 coins, 14 bump-on feet (4 stand + 6 module + 4 foot), tape, the USB-C data cable with a straight plug, the STOP button with nut and cable, the SH1.0 to Dupont lead and a 1 kΩ resistor, the board. Tool: the sorting sheet. Check: all on the bench.
#### Lay out
- [ ] **Lay out:** Lay every printed part on its outline on the sorting sheet ([PDF](docs/DESK-9007_assy-desk-display-puck-v2f_sort-sheet_A4.pdf), print at 100 %), the prepared ones with their checks done, the bought parts beside them. Check: no outline is left empty.
![Step 0: the parts laid out, the ones with preparation work coloured and named](docs/build/step0_prep.png)
<!-- prep:end -->

1. **Bump-ons under the stand.** Turn DESK-0019 upside down and stick 4 bump-ons into the 4 pockets under it, then stand it up.
   ![step 1](docs/step1_stand-feet.png)
2. **Lead onto the board, board into the bezel.** Plug the lead's SH1.0 plug into the board's SH1.0 GPIO header (the vault BOM calls it P2) while the board is loose. Lay DESK-0017 face down on a clean cloth and drop the board in, display down (−Z): its flat cable at the top goes into the wide notch, the USB-C tab into the opening at the bottom, the glass rests on the lip. Lay the wires flat over the board's back to the middle of its upper half, where they will go up through the cover's hole (keep them off the 4 round press spots near the rim). **USER CHECK:** where the header sits on your board and that the plug and wires lie flat (not modelled).

   Check: the glass shows an even step all round in the window and does not rock on the lip.

   ![step 2](docs/step2_board-into-bezel.png)
3. **Back cover.** Thread the lead's Dupont ends up through the cover's oval hole from the inside (nub side), one or a 2 × 2 block at a time, and pull the wires through. Hold DESK-0018 with the nubs down (−Z), the oval hole toward the board's top (flat cable notch) and the two tubes over the two buttons (BOOT is Key3, on your right, +X). Press it straight in (−Z) until all three arms click; the wires come out of the hole. To take the cover off: push a paperclip into each small release hole in the bezel's side and lever the cover out at the top notch.
   ![step 3](docs/step3_back-cover.png)
4. **Puck into the stand.** Push the puck into the socket along the display axis (about +Y), USB-C opening at the bottom; the lead comes out of the back of the puck above the stand top. It only leans in an open half-cradle (0.3 radial play): keep a hand on it until the USB plug is in.
   ![step 4](docs/step4_puck-into-stand.png)
5. **USB-C data cable** (straight plug). Tilt the stand back, hold the puck in with a thumb and push the plug up the slot at the front bottom into the board. Bend the cable back gently (no tighter than about a 15 mm radius) into the chamber under the puck and press it up into the tunnel under the stand; it comes out at the back.
   ![step 5](docs/step5_usb-cable.png)
6. **Ballast (REQUIRED).** Push 7 € 2 coins into each side bore and 19 into the rear bore, flat faces first, and tape each bore shut. 27 is the minimum (14 side + 13 rear) for the display not to tip when you touch the screen; use all 33.
   ![step 6](docs/step6_ballast.png)
7. **Button into the module.** Take the nut off the button. Feed its cable in through the hole in the sloped face from the front, along the button axis, until the head sits on the face. Inside the pod, slide the nut over the cable and up to the thread, reach in through the open bottom and screw it on, finger-tight plus a quarter turn. Run the cable out through the notch in the pod's back wall, along the grooves under the arm and the bar, out at the back. Stick 6 bump-ons under the module.
   ![step 7](docs/step7_button-into-module.png)
8. **Button foot.** Drop 20 € 2 coins flat into DESK-0020's tower and tape over the top. Stick 4 bump-ons into the pockets under the foot.

   Warning: without the coins the button unit slides away when the button is pressed.

   ![step 8](docs/step8_foot-ballast.png)
9. **Module onto the foot.** Set the module's rail into the foot's channel from behind and push it forward (−Y) until the latch clicks. To take it off, pull it straight back firmly.
   ![step 9](docs/step9_module-onto-foot.png)
10. **Button unit beside the display, wiring.** Put the button unit next to the stand. Take the lead from the back of the puck over the stand top and down its back, then loose to the button's cable, and wire the button's NO contact between **GP17 (P2 pin 8)** through a 1 kΩ series resistor and **GND (pin 1 or 5)**, as in [STOP button wiring](#stop-button-wiring).

    Warning: STOP is a software stop, not a hardware power-off (see below).

    ![step 10](docs/step10_button-beside-display.png)

**BOOT / RESET (board):** Ø1.8 holes in the back cover. **BOOT** at +X seen from the front (Key3), **RESET** at −X (Key4). A paperclip goes **8.2 mm** in (v2: 3.7). To flash: hold BOOT and press RESET briefly.

**STOP button (module):** press = stop. Hold 2 s while latched = reset (vault BOM, firmware not written yet).

### STOP button wiring

From the vault BOM (`01-Projects/hardware-test-safety-box-bom.md`, "Interface: the 12-pin SH1.0 header (P2)"): the button's NO contact goes between **GP17 = pin 8** (input with pull-up) and **GND = pin 1 or 5**, with a **1 kΩ** resistor in series (+ 100 nF to GND if you have it). Count pin 1 from the marked end of the connector and check GND with a multimeter before wiring. **USER CHECK:** which connector on the real board is P2 and which Dupont wire is pin 8 / pin 1 on your lead.

Warning: STOP is a software stop, not a hardware power-off. It only works while the watchdog firmware runs on the board (not written yet); keep a hand near the SO-101 power switch during first tests (vault BOM).

## NEEDS PRINT TEST

- **The deeper puck:** snap arms and groove (v2 geometry, 4.5 further back), the nub posts (1.5 × 3 × 5.9 on 0.9 tongues) and the nub preload, the longer BOOT / RESET tubes, the lead hole and the wires leaving it without being pinched by the cover.
- **The stand:** puck in the socket (0.3 radial), the plug slot and chamber with the real cable (28 mm overmould, R15: assumed), the tunnel roof bridge (8 mm), coin bores (teardrops, 0.125 radial play), bump-on pockets.
- **Stability:** factor 1.62 with 33 coins on the v2 model; check with a real tap. µ of the bump-ons assumed 0.75.
- **The button foot:** the dock (v2 channel + latch; the v2 dock itself has not been printed yet), the tower bore Ø26.4 for coins lying flat, sliding at 2.86 N (µ 0.75): a firm press may push the unit; stick it down if it moves.
- Crush rib 0 in the full assembly; button hole and nut room; cable grooves (as v2e).

## Audit WARNs kept

`tools/audit.py --geometry` gives 0 FAIL; the WARNs on this folder:
- **thin "possible artefact", DESK-0018 0.300 at (−10.97, −12.19, −10.08):** this point lies on nub T228. It is 0.751 from the nub axis, on the post's inner end face, at z −10.08, where the Ø1.5 nub cylinder starts 0.3 inside its 1.5-long post. The nub is exactly as wide as the post, so its surface touches the post's end faces along a line. The ray starts on that tangent seam and meets the post top 0.3 above. r-growth test on the STL (2 × the deepest inside point near it): 1.462 within r 0.75 and 1.468 within r 1.5. That is the 1.5 mm post itself and it does not grow, so the 0.3 is not a wall. The real section there is the 1.5 × 3 post. DESK-0005 has no posts, so it does not show this.
- **thin, DESK-0019 0.38 at the back face (y 48, z 6.9):** not a wall. The rear coin bore (Ø26, floor flush with the tail top at z 6.5) meets the back face, and its round bottom leaves a 0–0.4 mm step above the tail top beside the mouth. Below it is solid tail.
- **thin, DESK-0017 / DESK-0018 (0.34 / 0.35 on the back face z −16.28, and edge readings):** these are the v2 snap groove lips, tongue slots and release holes moved 4.5 back. They are the same features as DESK-0013 / DESK-0005 (not compared reading by reading).
- **thin, DESK-0020 0.80 at the bed face (x 24.7, y 10.4):** this is the 0.8 mm depth of a bump-on pocket, read on its side wall (STL triangles z 0 → 0.8 there), not a wall. The pockets are 1.5 from every edge (verify log).
- **thin / overhang, DESK-0008:** unchanged v2 module (as in v2e).
- **overhang, stand / foot:** the teardrop coin bores (stand), the tunnel roof (8 mm bridge), the bump-on pocket roofs and the v2 dovetail channel roof (foot). These are bridges or ≤ 45° teardrops, with 0 islands.

## Not checked

- **The real USB-C cable:** overmould length, section, cable Ø and bend radius are assumptions (**NEEDS CHECK**). A longer overmould or stiffer cable needs a taller stand (each mm of overmould ≈ 0.9 mm of height).
- **Where the SH1.0 header is on the board** (not in the vendor STEP) and the header's height under the plug: the wire layer is checked from an assumed start; the lead length (~100 mm to the back of the stand, then free air to the button) is an estimate (**NEEDS CHECK**).
- **10 N press sliding:** NOT MET; the button unit (229 g) slides from 2.86 N along the button axis. Tipping at 10 N is met for every required direction. Sticking the foot down (double-sided tape / mounting putty) or a heavier foot is the user's decision.
- **A smaller button unit:** DESK-0008 is kept unchanged as asked (its long arm and bar were made for docking under the v2 base), so the button unit with its foot is 80 × 121 mm. A compact standalone button box would be a new module.
- The tipping model is v2's (2 N tap); the slicer grams are from Bambu Studio's estimate, not weighed. Coins pushing on each other in the side bores, the tape's hold, a hard knock: not modelled.
- Everything in v2e's "Not checked" that still applies (board and panel from drawings, crush-0 rattle on the smallest lens, button sizes, E-moduli, no insertion simulation).

## Files

- Generator `../tools/gen_v2f.py` (uses `gen_v2c.py` → `gen_v2.py`, `gen_v2b.py`; `board.py`). Verifier `../tools/verify_v2f.py` → `cad/DESK-9007.verify.log`. Build plan `../tools/build_guide_v2f.py` (also on the docs server's `/manuals`).
- `cad/DESK-9007_assy-desk-display-puck-v2f.json` (script, the source of truth) / `.sc`.
- `exports/` STEP / STL / 3MF per part: puck parts in the puck frame, the stand in the desk frame, the module and foot in the v2 module frame (docked pose).
- `docs/part_grams.json`: slicer grams per part (used by the verifier).
