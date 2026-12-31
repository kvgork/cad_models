# desk_display v2g: simple stand, a plain block with an open cable slot (DESK-9008)

v2f of the tilted desk display for the **Waveshare RP2350-Touch-LCD-1.28** ([v2f_compact-stand](../v2f_compact-stand/README.md), DESK-9007) with a simpler stand. v2f is left as it was.

**Why (user, 2026-12-30):** **"make standblock more simple"**. Asked what that means, the user picked (through the coordinator):
- **(1) Plain block shape:** the stand becomes a simple rectangular block with one flat sloped face for the 25° puck socket; no curved shoulders, ribs or rounded wedge. Same display height (centre 71 above the stand bottom) and the same puck socket and fit as v2f.
- **(2) Open cable channel:** the shaped R15 bend chamber and the tunnel underneath become one straight, wide, open slot at the back/bottom that the USB-C cable just drops into. The plug slot (plug in from below) stays. The cable envelope (28 mm overmould, Ø4, R15: assumed, **NEEDS CHECK**) must still pass free (≥ 1.0) and reach the desk without force.

Not asked to change, so kept from v2f: the 3 coin bores (2 side bores of 7, a rear bore along Y), bump-on feet with pockets at foot_d/2 + 1.5 from the edge, and the parts DESK-0017 / 0018 / 0008 / 0020 (same PNs).

| Part | What it does |
|---|---|
| **DESK-0021 stand-block-25-open-slot** (new) | Holds only the puck, as DESK-0019. Its side outline is a **rectangle with the front-top corner cut off by one plane** (the display plane, 25° from vertical), in which the v2f socket sits: one prism of 5 points, 7 flat faces, no rounds, no ribs, no tail. Inside it: the v2f socket and recess, the v2f plug slot (plug up from below), **one straight cable slot 14 wide × 20.5 high** open on the bottom and at the back, from the plug slot back through the back face, and the coin bores: 7 + 7 in the two side bores (as v2f) and **24** in the rear bore, which now sits above the cable slot. 4 bump-on pockets. Footprint **49.2 × 93.0 mm** (as v2f). |
| DESK-0017 bezel-deep-back (v2f) | unchanged (script commands and STL identical to v2f's) |
| DESK-0018 back-cover-deep-lead-hole (v2f) | unchanged (script commands and STL identical to v2f's) |
| DESK-0020 button-foot-ballast (v2f) | unchanged (script commands and STL identical to v2f's) |
| DESK-0008 button-module-stop (v2) | unchanged (script commands and STL identical to v2f's) |

**The USB-C cable:** plug up the plug slot from below into the board, as v2f. The cable bends back (115° turn, R ≥ 15) and drops into the cable slot; it runs straight back in the slot and leaves at the back. The slot is the plug slot's width, so plug slot and cable slot are one opening with no step for the cable to catch on.

**The STOP lead:** as v2f: out of the cover's lead hole, over the stand's flat top and its (now sharp) top-back edge, down the back face, loose to the button module.

**Assumptions (mine, not the user's):**
- "Plain rectangular block with one flat sloped top" read as: the rectangle (bed to stand top, front to back) with ONE sloped face, the display plane the socket is cut into, plus the flat top behind it. The vertical front below the sloped face (z < 17.4, v2f's `y_trunc`) is kept, so the block does not grow a sharp toe 8 mm further forward. No chamfers or rounds anywhere (the top-back edge the lead runs over is a plain 90° edge).
- No tail: v2f's 20 mm tail plate is gone. The block itself runs back to y 68 (v2f's tail end), so the rear bump-ons and the footprint stay where they were (tipping needs them there: at y 68 the factor is 1.52, see below). The block is heavier and takes longer to print than v2f's (table below).
- Ballast: kept as 3 coin bores. The side bores are v2f's. The rear bore cannot stay low on the centre line (the cable slot is there now), so it moved up over the slot (floor 1.2 above the slot roof) and forward to 1.2 behind the socket recess; it holds 24 coins instead of 19. A simpler layout was not obvious: two rear bores beside the slot do not fit the 49.2 width (2 × 26 + 14 + walls = 70), and dropping the side bores loses 119 g near the front feet.
- The cable slot starts at the plug slot's rear edge on the bed (y −20.42), not at the front face, so the front face stays closed below the display as on v2f. Its roof (z 20.5) is the lowest roof that keeps every bend from R15 to R15.95 1.0 clear where the cable leaves the plug slot (needs 19.87).
- Cable, plug and lead sizes, the tipping model and µ: as v2f (straight plug 28 mm overmould, 12 × 7, cable Ø4, R15; 2 N tap at the top of the image; µ 0.75; **NEEDS CHECK**).

## Spec (written before the build) and measured

Spec: (1) the stand is a plain block: one prism with one sloped face for the socket, no curved shoulders, ribs or rounds; (2) display centre 71 above the stand bottom and the v2f socket / puck fit unchanged; (3) one straight, wide slot open at the bottom and the back that the USB-C cable drops into; the plug slot kept; the cable (Ø4, R15 to the largest bend that reaches the desk) ≥ 1.0 from the stand and on the desk without force; (4) tipping factor ≥ 1.5 with the v2 touch model and µ ≤ 0.75 at the new mass, with v2f's ballast scheme; (5) bump-on pockets at foot_d/2 + 1.5 from the edges; (6) walls ≥ 1.2 in the stand; (7) every v2f check on the puck, lead, module and foot still passes; (8) prints without support or slicer warnings. Frames as v2f: desk frame W (Z up, −Y toward you, +X to your right, stand bottom z 0, desk z −1.7 under the bump-ons). Numbers from `cad/DESK-9008.verify.log` (**83/83 PASS**, SolidCraft 0.70.0).

| Item | Spec | Measured / built |
|---|---|---|
| Plain block | one prism, one sloped face, no rounds / ribs | 5-point profile (−25, 0) (68, 0) (68, 64.1) (−3.22, 64.1) (−25, 17.39), 7 flat faces before the cuts, no fillet / chamfer / join in the stand's script; block volume = profile area × width (268261.4 mm³) |
| Display centre height | 71 (as v2f) | **71.0** above the stand bottom (72.7 above the desk); stand top 64.1 (as v2f) |
| Socket / puck fit | as v2f | same socket and recess cuts; puck rests on the floor at the drawn 0.05, cover tongues clear the recess (0.05); all v2f puck checks pass |
| Cable slot | straight, wide, open at the bottom and the back | one box 14 wide, z 0 … 20.5, y −20.42 … 68 (through the back face): its volume inside the block = 14 × 88.42 × 20.5 = 25376 mm³, so it is open through the bed face and the back face along its whole length; cable 5.0 from each side wall |
| USB-C cable Ø4 at R15 and at R15.95 | ≥ 1.0 from the stand | **2.27** on the bends, **5.0** on the run in the slot / on the desk; 0 overlaps, 0 unchecked (v2f: 1.49 / 1.50) |
| Desk plane | cable on the desk without force | R15 cable bottom 1.35 above the desk (drops onto it behind the stand); R15.95 cable on the desk (as v2f) |
| USB-C plug 12 × 7 × 28 | in place ≥ 0.25; path from below free | 0.30 (bezel USB notch); path up the plug slot from under the stand 0.80 (as v2f) |
| STOP lead Ø4.4 | free, ≥ 0.2 | 0 overlaps / 0 unchecked; under the cover 0.30, through the hole 1.05, over the stand top and its sharp back edge 0.77, down the back face 0.8 |
| Tipping (2 N tap, top of the image) | factor ≥ 1.5, µ ≤ 0.75 | **38 coins: factor 1.52, µ needed 0.37**; minimum 14 side + 19 rear = 33 coins; no coins: factor 0.34 (mass 95 g printed); CoM inside the feet with and without coins (v2f: 1.62 with 33) |
| Ballast | v2f's 3 bores | 7 + 7 (side bores, 16.4 long, as v2f) + 24 (rear bore, 55.9 long, axis z 34.7) = **38 coins, 323 g**, 1 mm tape room at each mouth |
| Stand walls | ≥ 1.2 | side bores to plug / cable slot 1.20, rear bore over the slot roof 1.20, rear bore to the socket recess 1.21, side bores to the front faces 1.20 and over the bump-on pockets 1.20, rear bore to the top 11.0 (CAD tool bodies + sampled outlines); socket side wall 1.30 |
| Bump-on pockets (Ø8.4) | foot_d/2 + 1.5 from the edges | 1.50 from the outer faces (stand and foot) |
| Unchanged parts | same PNs, same parts | DESK-0017 / 0018 / 0008 / 0020: script commands and STLs byte-identical to v2f's |
| Module + foot | as v2f | same numbers as v2f (no tip at 10 N in the required directions; slides at 2.86 N along the axis: 10 N sliding NOT MET, as v2f) |
| Islands (print orientation) | none | 0 islands in all 5 parts (`print_orient.json` orientation; the stand run now, the 4 unchanged parts from v2f's cache, same STL sha) |

### v2g against v2f (stand only)

| | v2f DESK-0019 | v2g DESK-0021 |
|---|---|---|
| Shape | wedge with R8 rounds, shaped R15 chamber + 8 mm tunnel, 20 mm tail | plain block (7 faces), one straight 14 × 20.5 open slot |
| Footprint | 49.2 × 93.0 = 4576 mm² | 49.2 × 93.0 = 4576 mm² (same) |
| Volume (solid, CAD) | 144.1 cm³ | **176.3 cm³** (+22 %) |
| PLA, sliced alone (Bambu, 0.20 profile) | 57 g, 81 min | **67 g, 89 min** (+10 g, +8 min) |
| Coins | 33 (7 + 7 + 19), 280 g | 38 (7 + 7 + 24), 323 g |
| Tipping factor, full ballast | 1.62 | 1.52 |
| Whole kit, PLA build plate | 124 g, 187 min | **134 g, 195 min** |
| Whole kit, PETG plate | 122 g, 195 min | 132 g, 202 min |

## Print

- **PLA build plate:** `exports/plates/DESK-9008_assy-desk-display-puck-v2g_build_plate1-pla_X1.3mf`: 5 parts, Bambu PLA Basic, X2D 0.4, Textured PEI, ~134 g, ~195 min. **No slicer warnings** (output in [docs/plates_slice.log](docs/plates_slice.log)).
- PETG kit: `exports/plates/DESK-9008_assy-desk-display-puck-v2g_plate1-petg_X1.3mf`: 5 parts, ~132 g, ~202 min, no slicer warnings.
- Grams per part (PLA, slicer, [docs/part_grams.json](docs/part_grams.json)): stand 67, foot 24, bezel 5, cover 3, module ~35.
- If you already printed v2f: only the stand is new. The bezel, cover, module and foot are the same parts (same files).
- Orientation (`print_orient.json`): stand bottom down (the entry is needed: without it the plate tool picks another face and Bambu warns "floating cantilever"), bezel front face down, cover back face down, foot and module bottom down. The coin bores are teardrops; the cable slot roof is a 14 mm bridge across X.

![PLA build plate](exports/plates/DESK-9008_assy-desk-display-puck-v2g_build_plate1-pla_X1.png)

## Print list

<!-- printlist:start -->
<!-- generated by tools/printlist.py; do not edit by hand -->
**5 prints from 5 STL files.** Quantities counted from the assembly `cad/DESK-9008_assy-desk-display-puck-v2g.json` (purchased parts left out). The `.3mf` and `.step` of each part are next to the STL.

| Qty | File (`exports/`) | Part | Material |
|---|---|---|---|
| 1 | `DESK-0008_button-module-stop_X1.stl` | MODULE, STOP BUTTON, 16 MM BUTTON POD TILTED WITH THE DISPLAY, DOVETAIL RAIL + SNAP LATCH INTO THE BASE, CABLE GROOVES | PETG (PLA test), FDM |
| 1 | `DESK-0017_bezel-deep-back_X1.stl` | BEZEL, ROUND PUCK, DESK-0013 FRONT (LENS SEAT, CRUSH RIBS 0, USB TAB POCKET) 4.5 MM DEEPER AT THE BACK: SNAP GROOVE MOVED BACK, ROOM FOR THE STOP BUTTON LEAD | PETG (PLA test), FDM |
| 1 | `DESK-0018_back-cover-deep-lead-hole_X1.stl` | COVER, BACK, PUCK, DESK-0005 SNAP ARMS AND SPRING TONGUES 4.5 MM FURTHER BACK, NUB POSTS, LONGER BOOT/RESET TUBES, LEAD HOLE 11.5 X 6.5 | PETG (PLA test), FDM |
| 1 | `DESK-0020_button-foot-ballast_X1.stl` | FOOT, STOP BUTTON MODULE, DOCK PLATE (V2 DOVETAIL CHANNEL + LATCH POCKET FOR THE DESK-0008 RAIL) + COIN TOWER, BUTTON STANDS ALONE ON THE DESK | PETG (PLA test), FDM |
| 1 | `DESK-0021_stand-block-25-open-slot_X1.stl` | STAND, PLAIN BLOCK WITH ONE 25 DEG SLOPED FACE, PUCK SOCKET, DISPLAY CENTRE 71 HIGH, USB-C PLUG SLOT + STRAIGHT OPEN CABLE SLOT UNDERNEATH TO THE BACK, 3 COIN BORES | PETG (PLA test), FDM |
<!-- printlist:end -->

## Fastener BOM

<!-- fasteners:start -->
<!-- generated by tools/printlist.py from fasteners.json; edit that file -->
No fasteners: the back cover snaps into the bezel, the puck drops into the stand, the button module's rail slides into the foot channel from behind and clicks in (pull firmly to remove; no tools). Bought extras (not fasteners): 4 self-adhesive bump-on feet 8 mm x ~2.5 mm under the stand, 6 under the button module and 4 under its foot (14 in all; silicone or rubber); ballast REQUIRED (without it the display tips; minimum count in the README): 38 x EUR 2 coins in the stand (7 in each side bore, 24 in the rear bore; minimum 14 side + 19 rear) and 20 in the foot tower (58 in all, or steel discs <= 25.8 mm), held with a strip of tape at each bore mouth; a USB-C cable with a straight plug whose overmould is <= 12 x 7 mm and <= 28 mm long, cable Ø <= 4 mm, bend radius <= 15 mm (assumed typical, NEEDS CHECK); the 16 mm metal push button with cable (TinyTronics ABS16CP11EB3V, per the vault BOM; its own nut holds it); an SH1.0 12-pin to Dupont lead for the button (user 2026-12-26: "SH1.0 to Dupont lead"; SH1.0 plug on the board's GPIO header inside the puck, its Dupont ends threaded out through the cover's lead hole before the cover goes on; wires assumed <= 1.0 mm each; length >= ~250 mm: inside the puck + over the stand top and down its back face to the button module beside it, NEEDS CHECK) and a 1 kOhm resistor in the button line (from the resistor set).

<!-- fasteners:end -->

## Build plan

Directions: **+Z** up, **−Y** toward you (the display side), **+X** to your right; the **back** of the stand is its +Y side (where the rear coin bore and the cable slot open). Steps 2–3 are done on the table with the puck face down.

[![sort sheet p1](docs/DESK-9008_assy-desk-display-puck-v2g_sort-sheet_A4_p1.png)](docs/DESK-9008_assy-desk-display-puck-v2g_sort-sheet_A4.pdf)

| Part | Size (STL, mm) | How to recognise it |
|---|---|---|
| DESK-0021 stand-block-25-open-slot | 49.2 × 93.0 × 64.1 | plain block with one sloped face and a round socket in it, two round holes in the sides, one in the back above a wide slot that runs along the whole bottom |
| DESK-0017 bezel-deep-back | 46.0 × 46.0 × 16.3 | ring with a thin front lip and a wide notch at the top; deeper than the v2 bezels (16.3) |
| DESK-0018 back-cover-deep-lead-hole | 39.6 × 38.6 × 11.2 | disc with 4 slotted tongues carrying tall posts, 2 tubes, 3 springy rim arms and an **oval hole** in the upper half |
| DESK-0020 button-foot-ballast | 68.5 × 84.0 × 46.2 | flat plate with a dovetail channel underneath and a round tower |
| DESK-0008 button-module-stop | 79.8 × 121.1 × 51.1 | wedge with a sloped face (STOP, round hole), a long arm and bar with a rail |

<!-- prep:start -->
<!-- generated by tools/prep.py from prep.json; edit that file -->
### Step 0: Preparation (mise en place)
Do this list to the loose parts before step 1, so the build never stops for a knife or a missing part, and a part that fails its check shows up now. v2g (user 2026-12-30: "make standblock more simple"; asked what that means, the user chose a plain block with one flat sloped face for the socket and one straight open cable slot): v2f with a new stand DESK-0021, a plain block (display centre 71 mm high as v2f, same puck socket) with one straight slot under it that the USB-C cable drops into. The puck (bezel DESK-0017, cover DESK-0018), the STOP button module DESK-0008 and its foot DESK-0020 are the v2f parts, unchanged. The lens seat is DESK-0013's (rib crush 0, from the v2b fit kit: user "0 was best"); everything else is drawn, not printed: **NEEDS PRINT TEST**.
**NEEDS PRINT TEST:** this step-0 procedure (tools, checks, times) is new and has not been tried on a real build of this kit yet; note what fails or is missing and fix prep.json.
**Tools:** Flush cutter and a sharp deburring knife: brims, strings, first-layer lips and bridged slots; Needle files: bed-edge lips on the foot's dovetail channel and the module rail (light: 0.2 per side is the slide play); A straightened paperclip (Ø0.9 … 1.2, about 30 mm long): the BOOT / RESET holes (8.2 mm deep now); The real parts: board, STOP button with its nut and cable (TinyTronics ABS16CP11EB3V), one €2 coin, one bump-on foot, the USB-C data cable, the SH1.0 to Dupont lead (not in the base/README.md stock list (bought for this build)): test fits before the build; 58 × €2 coins (38 stand + 20 foot), 14 bump-on feet 8 mm, tape: feet (steps 1, 8), ballast (steps 6, 8); Digital calipers: checks; The sorting sheet printed at 100 %: laying the parts out.
#### DESK-0017 bezel-deep-back ×1
- [ ] **Clean up:** brim off; deburr ONLY the outer bed edge and the inner edge of the lip's window on the front (bed) face (elephant foot, ~0.2, would hold the glass high) and the bed edges of the FPC notch. Do not file, scrape or trim the bore, the 6 crush ribs or the USB tab pocket. Tool: flush cutter, deburring knife. Check: the snap groove (now 4.5 mm further back than on DESK-0013) is clean all round; the FPC notch is open from the back face to its full depth.
- [ ] **Check:** across two opposite rib tips (0°/180°, 40°/220°, 140°/320°). Tool: calipers. Check: about Ø38.51 as drawn (rib crush 0, as DESK-0013); the bore wall between the ribs Ø39.01. Do not file the ribs.
- [ ] **Test-fit:** the board display-down into the bezel, USB-C tab into the tab pocket, then out again (no cover). Tool: the board. Check: the glass goes fully onto the lip and the ribs hold it without rattling (NEEDS PRINT TEST).
#### DESK-0018 back-cover-deep-lead-hole ×1
- [ ] **Clean up:** brim off; deburr the back (bed) face edges and the edge of the lead hole (11.5 × 6.5). Tool: flush cutter, deburring knife. Check: the cover lies flat; the 3 snap arms and barbs and the 4 nub posts (1.5 × 3, 5.9 tall, on the tongue tips) are whole.
- [ ] **Cut:** the first layer free round each of the 4 spring tongues wherever elephant foot bridged its 0.5 slot. Tool: sharp knife from the back face. Check: each tongue (with its post and nub) moves on its own when pressed and springs back.
- [ ] **Check:** the 2 BOOT / RESET paperclip holes (Ø1.8, in the guide tubes). Tool: straightened paperclip. Check: it passes right through each tube with no catch (in the build it goes 8.2 mm in to the button).
- [ ] **Test-fit:** the lead's Dupont ends through the lead hole, singly or as a 2 × 2 block, then back out. Tool: the SH1.0 to Dupont lead. Check: they pass without forcing (hole 6.5 high vs a 5.6 mm 2 × 2 block, NEEDS PRINT TEST).
#### DESK-0021 stand-block-25-open-slot ×1
- [ ] **Clean up:** brim off; deburr the bottom (bed) face edges, above all the plug slot's mouth at the front bottom, the edges of the cable slot (14 wide, open on the bed face and at the back) and the 4 bump-on pockets; look into the cable slot: take off any sagging strand from its roof (a 14 mm bridge). Tool: flush cutter, deburring knife. Check: the plug slot and the cable slot are open end to end (look through from under the front to the back).
- [ ] **Test-fit:** one €2 coin into each of the 3 coin bores (left, right, back), pushed to the end, then out; one bump-on into a pocket (backing paper still on). Tool: a coin, a bump-on. Check: the coin slides in flat; the bump-on sits in the pocket.
- [ ] **Test-fit:** the USB-C plug up the plug slot from the front bottom (no puck yet), then its cable bent back and dropped into the cable slot. Tool: the USB-C cable. Check: the overmould fits (drawn for ≤ 12 × 7 × 28) and the cable lies in the slot without being forced (bend radius ≥ 15 assumed: NEEDS CHECK).
#### DESK-0020 button-foot-ballast ×1
- [ ] **Clean up:** brim off; deburr the bottom (bed) face edges, above all the dovetail channel's mouth and the 4 bump-on pockets; the latch pocket roof and the channel roof (24 mm bridges) should be clean. Tool: flush cutter, deburring knife, needle file (lightly). Check: no lip at the channel mouth; no strings in the latch pocket.
- [ ] **Test-fit:** one €2 coin into the tower, then out (turn the foot over). Tool: a coin. Check: it drops in flat and falls out again (Ø26.4 drawn for Ø25.75 coins: NEEDS PRINT TEST).
#### DESK-0008 button-module-stop ×1
- [ ] **Clean up:** brim off; deburr the bottom (bed) face edges, the 6 bump-on pockets and the cable grooves. Tool: flush cutter, deburring knife. Check: the cable notch and grooves are open along their whole run.
- [ ] **Cut:** the latch tongue free: its 0.6 slot must be open over the whole 24 mm length. Tool: sharp knife. Check: the tongue bends down by hand about 1 mm and springs back (NEEDS PRINT TEST).
- [ ] **Test-fit:** the real STOP button in the Ø16.3 teardrop hole, nut on from behind, then out again. Tool: the button + nut, knife. Check: the M16 thread passes (Ø16 NEEDS CHECK on the real button), the nut turns on by hand.
- [ ] **Test-fit:** the rail into the foot channel (DESK-0020) from behind, about 10 mm only (not to the click), then pull it out. Tool: fingers. Check: it slides with no binding (0.2 per side drawn); file only a bed-edge lip, never the flanks.
#### Bought parts count
- [ ] **Check:** 58 × €2 coins, 14 bump-on feet (4 stand + 6 module + 4 foot), tape, the USB-C data cable with a straight plug, the STOP button with nut and cable, the SH1.0 to Dupont lead and a 1 kΩ resistor, the board. Tool: the sorting sheet. Check: all on the bench.
#### Lay out
- [ ] **Lay out:** Lay every printed part on its outline on the sorting sheet ([PDF](docs/DESK-9008_assy-desk-display-puck-v2g_sort-sheet_A4.pdf), print at 100 %), the prepared ones with their checks done, the bought parts beside them. Check: no outline is left empty.
![Step 0: the parts laid out, the ones with preparation work coloured and named](docs/build/step0_prep.png)
<!-- prep:end -->

1. **Bump-ons under the stand.** Turn DESK-0021 upside down and stick 4 bump-ons into the 4 pockets under it, then stand it up.
   ![step 1](docs/step1_stand-feet.png)
2. **Lead onto the board, board into the bezel.** Plug the lead's SH1.0 plug into the board's SH1.0 GPIO header (the vault BOM calls it P2) while the board is loose. Lay DESK-0017 face down on a clean cloth and drop the board in, display down (−Z): its flat cable at the top goes into the wide notch, the USB-C tab into the opening at the bottom, the glass rests on the lip. Lay the wires flat over the board's back to the middle of its upper half, where they will go up through the cover's hole (keep them off the 4 round press spots near the rim). **USER CHECK:** where the header sits on your board and that the plug and wires lie flat (not modelled).

   Check: the glass shows an even step all round in the window and does not rock on the lip.

   ![step 2](docs/step2_board-into-bezel.png)
3. **Back cover.** Thread the lead's Dupont ends up through the cover's oval hole from the inside (nub side), one or a 2 × 2 block at a time, and pull the wires through. Hold DESK-0018 with the nubs down (−Z), the oval hole toward the board's top (flat cable notch) and the two tubes over the two buttons (BOOT is Key3, on your right, +X). Press it straight in (−Z) until all three arms click; the wires come out of the hole. To take the cover off: push a paperclip into each small release hole in the bezel's side and lever the cover out at the top notch.
   ![step 3](docs/step3_back-cover.png)
4. **Puck into the stand.** Push the puck into the socket along the display axis (about +Y), USB-C opening at the bottom; the lead comes out of the back of the puck above the stand top. It only leans in an open half-cradle (0.3 radial play): keep a hand on it until the USB plug is in.
   ![step 4](docs/step4_puck-into-stand.png)
5. **USB-C data cable** (straight plug). Tilt the stand back, hold the puck in with a thumb and push the plug up the plug slot at the front bottom into the board. Bend the cable back gently (no tighter than about a 15 mm radius) and let it drop into the open slot under the stand; it runs straight back and comes out at the back.
   ![step 5](docs/step5_usb-cable.png)
6. **Ballast (REQUIRED).** Push 7 € 2 coins into each side bore and 24 into the rear bore (above the cable slot), flat faces first, and tape each bore shut. 33 is the minimum (14 side + 19 rear) for the display not to tip when you touch the screen; use all 38.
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

- **The stand:** puck in the socket (0.3 radial, as v2f), the plug slot with the real plug and the cable dropping into the slot (28 mm overmould, R15: assumed), the cable slot roof (a 14 mm bridge, 88 mm long), coin bores (teardrops, 0.125 radial play), bump-on pockets.
- **Stability:** factor 1.52 with 38 coins on the v2 model (v2f 1.62), so less margin than v2f; check with a real tap. µ of the bump-ons assumed 0.75. The slicer grams are estimates, not weighed.
- **The puck, module and foot:** everything in v2f's NEEDS PRINT TEST list (same parts): snap arms and groove, nub posts and preload, tubes, lead hole; the foot dock, tower bore, sliding at 2.86 N; crush rib 0 in the full assembly.

## Audit WARNs kept

`tools/audit.py -q desk_display/v2g_simple-stand --geometry` gives 0 FAIL; the WARNs on this folder:
- **thin, DESK-0021 0.80 at the bed face (x −15.46, y −16.88):** this is the 0.8 mm depth of the front-left bump-on pocket (centre (−18.9, −19.3), r 4.2), read on its side wall, not a wall. The pockets are 1.5 from every edge (verify log).
- **overhang, DESK-0021 (1326.7 mm² over 45°):** the 4 bump-on pocket roofs (z 0.8, Ø8.4), the cable slot roof (a 14 mm bridge across X) and the tips of the teardrop coin bores. Bridges and ≤ 45° teardrops, 0 islands, no slicer warning.
- **thin / overhang, DESK-0017, DESK-0018, DESK-0020, DESK-0008:** unchanged v2f parts (same STLs); the same WARNs and the same explanations as in [v2f's README](../v2f_compact-stand/README.md#audit-warns-kept): snap groove lips, tongue slots and release holes (bezel / cover), the nub-on-post tangent seam on DESK-0018 (0.300, "possible artefact", not a wall), the foot's bump-on pocket depth (0.80) and dovetail channel roof, the v2 module.

## Not checked

- **The real USB-C cable:** overmould length, section, cable Ø and bend radius are assumptions (**NEEDS CHECK**). The roof leaves room for a slightly bigger bend (2.27 on the bends), but a longer overmould needs a taller stand, as in v2f.
- **Where the SH1.0 header is on the board** and the header height under the plug (as v2f, **NEEDS CHECK**); lead length estimate ~134 mm to the desk behind the stand, then free air to the button.
- The USB-C cable and the STOP lead both leave at the back; they are checked against the stand, not against each other (both are loose cables).
- **10 N press sliding of the button unit:** NOT MET, as v2f (same module and foot).
- The tipping model is v2's (2 N tap) with slicer grams, not weighed; coins pushing on each other, the tape's hold, a hard knock: not modelled. A sharp top-back edge under the lead: no strain or wear check on the wires.
- Everything in v2f's "Not checked" that still applies (board and panel from drawings, crush-0 rattle on the smallest lens, button sizes, no insertion simulation).

## Files

- Generator `../tools/gen_v2g.py` (calls `gen_v2f.py` for the puck parts, the foot and the frames; `gen_v2.py` for the module). Verifier `../tools/verify_v2g.py` → `cad/DESK-9008.verify.log`. Build plan `../tools/build_guide_v2g.py` (also on the docs server's `/manuals`).
- `cad/DESK-9008_assy-desk-display-puck-v2g.json` (script, the source of truth) / `.sc`.
- `exports/` STEP / STL / 3MF per part: puck parts in the puck frame, the stand in the desk frame, the module and foot in the v2 module frame (docked pose).
- `docs/part_grams.json`: slicer grams per part (used by the verifier); `docs/plates_slice.log`: plate slicer output.
