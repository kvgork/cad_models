# desk_display v2h: taped to the table, minimal stand on a foot plate (DESK-9009)

v2g of the tilted desk display for the **Waveshare RP2350-Touch-LCD-1.28** ([v2g_simple-stand](../v2g_simple-stand/README.md), DESK-9008), stuck to the table with double-sided tape. v2g is left as it was.

**Why (user, 2026-12-30):** "I want the stand block to be minimized, why is it so deep(large in Y)? I will stick it to the table so it won't need to be that big. A bigger foot is okay but now thw whole structure is big".

v2g was 93 mm deep only because a stand that just stands on the desk must not tip when you touch the screen: 38 coins in three bores and the rear bump-ons 62 mm behind the display. Stuck to the table, none of that is needed. The user's answers (through the coordinator):
- **The stand is stuck to the table:** no tipping requirement, no ballast: no coin bores, no bump-ons. The block keeps only what it needs (socket, plug slot, cable channel, walls ≥ 1.2), in the v2g plain-block style.
- **Wide thin foot plate** under the block for the tape, printed as one part with it; the cable channel stays open through the plate to the back.
- **The STOP button box is stuck too:** the coin-tower foot DESK-0020 becomes a thin flat taped plate with the same v2 dock for DESK-0008.

| Part | What it does |
|---|---|
| **DESK-0022 stand-block-25-taped-plate** (new) | The v2g plain block (one 5-point prism: a rectangle with its front-top corner cut by the display plane) cut down to **49.2 × 37.0** (v2g 49.2 × 93.0): front face at y −19 (1.2 in front of the plug and the cable bend), back face at y 18 (1.9 wall behind the socket recess). Same socket and recess as v2f / v2g. The **plug slot is open at the front** (v2g's 2.9 mm strip in front of the plug is gone). The v2g cable channel (14 wide, roof 20.5) runs through the block **and the plate** out of the back. Under it a **70 × 60 × 2.5 foot plate** with R5 corners for the tape. No coin bores, no bump-on pockets. |
| **DESK-0023 button-plate-taped** (new) | v2f's foot without the coin tower and bump-on pockets: a 32 × 84 × 7.5 dock bar with the **v2 dovetail channel and latch pocket** (same profile and box as the v2 base and DESK-0020), on a **63 × 84 × 2.5 plate** for the tape (left land 28 wide, right land 17 wide, R5 corners). |
| DESK-0017 bezel-deep-back (v2f) | unchanged (script commands and STL identical to v2g's) |
| DESK-0018 back-cover-deep-lead-hole (v2f) | unchanged (script commands and STL identical to v2g's) |
| DESK-0008 button-module-stop (v2) | unchanged (script commands and STL identical to v2g's); its 6 bump-on pockets stay empty |

**The USB-C cable:** in from the **front** now. With the stand stuck down the plug can no longer come up from below (the table and the plate are there), so the slot is open toward you: the plug goes into the slot from the front and up into the board, or the puck goes in and out of the socket with the plug still in it (the cable slides in the channel). The cable bends back (R ≥ 15) into the channel and leaves at the back, as in v2g.

**The STOP lead:** as v2g: out of the cover's lead hole, over the stand's flat top and its top-back edge, down the back face onto the plate, loose to the button module.

**Assumptions (mine, not the user's):**
- **Display height 72.0 above the table, not 71.** The brief said "71 above the table unless less is possible". v2g's display centre was 71 above the *stand bottom* but 72.7 above the *desk* (the bump-ons lifted it 1.7). The height is set by the USB-C cable: plug 28 mm + an R15 bend + the cable on the table needs **71.35** above the table (same numbers as v2f). 71 would leave the R15 bend 0.35 under the table (the cable forced). I took 72.0 (margin 0.65; v2f had 1.0 for bump-on squash, which is gone; the tape only adds height). All frames stay v2g's: the table is at W z −1.0 under the plate.
- **Plug slot opened to the front** (the brief said "the plug slot from below"). Taped down, from below is impossible. The front opening also lets you lift the puck out with the plug in (to reach BOOT / RESET at the back of the puck) without peeling the stand off.
- Block front at y −19 (v2g −25): the plug and cable bend reach y −17.84, so they stay between the slot's side walls. Back face at y 18: 1.9 mm wall behind the recess floor at the top edge (2.1 to the back face), the 4-perimeter 1.8 rounded up.
- **Plate 70 × 60 × 2.5:** two 28 mm lands beside the 14 mm channel, each takes one standard 25 mm (1 in) tape strip with 1.5 to spare, plus a 10.5 mm front land; 60 deep, centred under the display (11 in front of the block, 12 behind it). 2.5 thick = 12 layers: stiff enough to spread the tape load, thin enough to print flat. R5 corners: no sharp corner to start a peel or a lift in print. Tape area **3485 mm²**. Bond estimate (generic foam tape at 0.1 MPa, rigid plate, 10 N pushed normal to the glass at the top of the image, i.e. 5 × the v2 touch): factor 10.8 pushing in, 7.1 pulling the puck out (verify log). The tape strength is a guess: **NEEDS PRINT TEST**.
- **Button plate 63 × 84:** the dock must be as long as DESK-0020's (the rail latch at the front, the bar stop at the back), so only the width was free: left land 28 (one 25 mm strip), right land 17 (a 15 mm strip; the pod is at x 28). Tape area **3748 mm²**.
- **Tape thickness under the button plate:** the module stands on the table beside the plate, its rail in the plate's channel. If the plate stands more than 0.33 mm higher than the module, the channel flanks close the 0.2 rail play and the rail binds. So: thin tape (≤ 0.3 mm) under the plate, or the same tape with its liner left on under the module's pod and bar. The module itself is not stuck: it slides off the plate (latch) as before.
- Cable, plug and lead sizes as v2f / v2g (straight plug, 28 mm overmould, 12 × 7, cable Ø4, R15; **NEEDS CHECK**).

## Spec (written before the build) and measured

Spec: (1) the stand block minimal, plain-block style (one prism, flat faces, no rounds or ribs); (2) socket and puck fit as v2f / v2g; (3) display centre 71 above the table unless the cable needs more; USB-C cable (Ø4, R15 to the largest bend that reaches the table) ≥ 1.0 from the stand and on the table without force; (4) the plug can go in with the stand stuck down; (5) the cable channel open through the plate to the back; (6) walls ≥ 1.2; (7) a wide thin foot plate (2–3 mm, ~70 × 60) printed with the block, flat edges, rounded corners allowed; (8) the button plate: the v2 dock identical to what DESK-0008 docks onto, thin, flat; (9) every v2g puck, lead and module check that still applies passes; tipping, sliding and ballast checks replaced by the tape area; (10) prints without support or slicer warnings. Frames as v2g: W (Z up, −Y toward you, +X to your right), display centre at W z 71, table at W z −1.0. Numbers from `cad/DESK-9009.verify.log` (**72/72 PASS**, SolidCraft 0.70.0).

| Item | Spec | Measured / built |
|---|---|---|
| Stand block | minimal, one prism, flat faces | 5-point profile (−19, 0) (18, 0) (18, 64.1) (−3.22, 64.1) (−19, 30.25) × 49.2: 7 planar faces, 103.55 cm³ before the cuts; the only join is the foot plate; no fillet / chamfer |
| Block depth (Y) | as small as the socket and plug allow | **37.0** (v2g 93.0, −60 %) |
| Display centre height | 71 above the table, unless the cable needs more | **72.0** above the table (v2g 72.7 above the desk); the R15 cable needs 71.35; stand top 64.1 above W z 0 (65.1 above the table) |
| Socket / puck fit | as v2f / v2g | same socket and recess cuts; puck on the floor at the drawn 0.05, cover tongues clear the recess (0.05); all v2g puck checks pass |
| Plug in with the stand stuck down | possible | from the front: 12 × 7 envelope from the seat to 20 in front of the display plane, also pulled 6.6 off the receptacle: gap ≥ 0.80 (slot sides 1.0) |
| USB-C cable Ø4 at R15 and R15.46 | ≥ 1.0 from the stand | min gap **2.27** (bend and run 5.0 to the slot sides); 0 overlaps, 0 unchecked; roof 20.5 sized for 1.0 above the cable (needs 19.87) |
| Table plane | cable on the table without force | R15 cable bottom 0.65 above the table; R15.46 cable on it |
| Cable channel | open through the plate to the back | one box 14 wide from y −19.5 (in front of the block) to the plate's rear edge, z −1.5 … 20.5: the volume it removes = block part + plate part, so it is open through the plate bottom and its rear edge |
| STOP lead Ø4.4 | free, ≥ 0.2 | 0 overlaps; nearest 0.30 (cover hole edge, as v2g), 0.77 to the stand over its top and back |
| Stand walls | ≥ 1.2 | recess to the back face 2.10 (1.9 normal to the recess floor), socket to the back face 3.20, socket side wall 1.30, legs beside the slot 17.6, plate 2.5 |
| Foot plate | 2–3 mm, ~70 × 60, flat | 70 × 60 × 2.5, R5 corners; bottom face (tape area) **3485 mm²** = plate − channel; no slicer warning, 0 islands |
| Before taping | stands | stand + puck + board + plug 62 g, CoM y 1.7 over the plate (y −30 … 30); untaped a 2 N tap tips it (factor 0.13; v2g needed 1.5 with 38 coins): the tape is needed |
| Button plate dock | = what DESK-0008 docks onto | dovetail profile, y range and latch pocket box identical to the v2 base and DESK-0020; dock bar 7.5 (v2 tail_t); rail / channel gap 0.175 (= the v2 base value 0.171 measured the same way); no overlap with the module; plate 2.0 from the pod / arm, bar stop 0.3 (as v2) |
| Button plate | thin, flat, taped | 63 × 84, 2.5 plate + 7.5 dock bar, R5 corners; tape area **3748 mm²**; walls ≥ 1.3 |
| Unchanged parts | same PNs | DESK-0017 / 0018 / 0008: script commands and STLs byte-identical to v2g's |
| Islands | none | 0 islands in all 5 STLs |

### v2g → v2h

| | v2g | v2h |
|---|---|---|
| Stand | DESK-0021: plain block, 3 coin bores, 4 bump-ons | DESK-0022: plain block on a foot plate, taped |
| Stand block depth (Y) | 93.0 | **37.0** |
| Stand footprint | 49.2 × 93.0 = 4576 mm² (block = footprint) | block 49.2 × 37.0 = 1820 mm²; plate 70 × 60 = 4178 mm² |
| Stand volume (solid, CAD) | 176.3 cm³ | **83.5 cm³** (−53 %) |
| Stand, PLA, sliced alone | 67 g, 89 min | **34 g, 47 min** |
| Display centre above the table | 72.7 | 72.0 |
| Ballast | 38 × €2 in the stand + 20 in the foot (58 coins, 493 g), 14 bump-ons | none; double-sided tape |
| Button foot | DESK-0020: 68.5 × 84 plate + Ø28.8 coin tower 46.2 tall, 24 g | DESK-0023: 63 × 84 × 7.5 (2.5 outside the dock bar), **15 g, 22 min** |
| Whole kit, PLA build plate | 134 g, 195 min | **92 g, 143 min** |
| Whole kit, PETG plate | 132 g, 202 min | 91 g, 153 min |

## Print

- **PLA build plate:** `exports/plates/DESK-9009_assy-desk-display-puck-v2h_build_plate1-pla_X1.3mf`: 5 parts, Bambu PLA Basic, X2D 0.4, Textured PEI, ~92 g, ~143 min. **No slicer warnings** (output in [docs/plates_slice.log](docs/plates_slice.log)).
- PETG kit: `exports/plates/DESK-9009_assy-desk-display-puck-v2h_plate1-petg_X1.3mf`: 5 parts, ~91 g, ~153 min, no slicer warnings.
- Grams per part (PLA, slicer, [docs/part_grams.json](docs/part_grams.json)): stand 34, button plate 15, bezel 5, cover 3 (the module was not sliced alone).
- If you already printed v2g (or v2f): only the stand and the button plate are new. The bezel, cover and module are the same parts (same files).
- Orientation (`print_orient.json`): stand foot plate down (the cable channel is open on the bed face, its roof a 14 mm bridge across X; the sloped socket face and the plug slot's rear face face up), button plate bottom down (the channel open on the bed face, roofs 24 mm bridges, as DESK-0020), bezel front face down, cover back face down, module bottom down. The thin plates have R5 corners; PLA on Textured PEI does not need a brim for a 2.5 mm plate of this size (no warping expected; NEEDS PRINT TEST).

![PLA build plate](exports/plates/DESK-9009_assy-desk-display-puck-v2h_build_plate1-pla_X1.png)

## Print list

<!-- printlist:start -->
<!-- generated by tools/printlist.py; do not edit by hand -->
**5 prints from 5 STL files.** Quantities counted from the assembly `cad/DESK-9009_assy-desk-display-puck-v2h.json` (purchased parts left out). The `.3mf` and `.step` of each part are next to the STL.

| Qty | File (`exports/`) | Part | Material |
|---|---|---|---|
| 1 | `DESK-0008_button-module-stop_X1.stl` | MODULE, STOP BUTTON, 16 MM BUTTON POD TILTED WITH THE DISPLAY, DOVETAIL RAIL + SNAP LATCH INTO THE BASE, CABLE GROOVES | PETG (PLA test), FDM |
| 1 | `DESK-0017_bezel-deep-back_X1.stl` | BEZEL, ROUND PUCK, DESK-0013 FRONT (LENS SEAT, CRUSH RIBS 0, USB TAB POCKET) 4.5 MM DEEPER AT THE BACK: SNAP GROOVE MOVED BACK, ROOM FOR THE STOP BUTTON LEAD | PETG (PLA test), FDM |
| 1 | `DESK-0018_back-cover-deep-lead-hole_X1.stl` | COVER, BACK, PUCK, DESK-0005 SNAP ARMS AND SPRING TONGUES 4.5 MM FURTHER BACK, NUB POSTS, LONGER BOOT/RESET TUBES, LEAD HOLE 11.5 X 6.5 | PETG (PLA test), FDM |
| 1 | `DESK-0022_stand-block-25-taped-plate_X1.stl` | STAND, MINIMAL PLAIN BLOCK WITH ONE 25 DEG SLOPED FACE, PUCK SOCKET, DISPLAY CENTRE 72 ABOVE THE TABLE, USB-C PLUG SLOT OPEN TO THE FRONT + OPEN CABLE SLOT TO THE BACK, THIN FOOT PLATE FOR DOUBLE-SIDED TAPE | PETG (PLA test), FDM |
| 1 | `DESK-0023_button-plate-taped_X1.stl` | PLATE, STOP BUTTON MODULE, V2 DOVETAIL CHANNEL + LATCH POCKET FOR THE DESK-0008 RAIL ON A THIN FLAT PLATE FOR DOUBLE-SIDED TAPE | PETG (PLA test), FDM |
<!-- printlist:end -->

## Fastener BOM

<!-- fasteners:start -->
<!-- generated by tools/printlist.py from fasteners.json; edit that file -->
No fasteners: the back cover snaps into the bezel, the puck drops into the stand, the button module's rail slides into the button plate's channel from behind and clicks in (pull firmly to remove; no tools). Bought extras (not fasteners): double-sided tape to stick both plates to the table (stand plate: two 25 mm wide strips ~55 mm long, one on each side of the cable channel (a short extra piece fits across the front land); button plate: one 25 mm strip ~80 mm long on the left land and one 15 mm strip on the right land; thin film or foam mounting tape, hold NEEDS PRINT TEST; under the button plate use tape <= 0.3 mm thick, or put the same tape with its liner left on under the module so both stand at the same height); no coins, no bump-on feet; a USB-C cable with a straight plug whose overmould is <= 12 x 7 mm and <= 28 mm long, cable Ø <= 4 mm, bend radius <= 15 mm (assumed typical, NEEDS CHECK); the 16 mm metal push button with cable (TinyTronics ABS16CP11EB3V, per the vault BOM; its own nut holds it); an SH1.0 12-pin to Dupont lead for the button (user 2026-12-26: "SH1.0 to Dupont lead"; SH1.0 plug on the board's GPIO header inside the puck, its Dupont ends threaded out through the cover's lead hole before the cover goes on; wires assumed <= 1.0 mm each; length >= ~250 mm: inside the puck + over the stand top and down its back face to the button module beside it, NEEDS CHECK) and a 1 kOhm resistor in the button line (from the resistor set).

<!-- fasteners:end -->

## Build plan

Directions: **+Z** up, **−Y** toward you (the display side), **+X** to your right; the **back** of the stand is its +Y side (where the cable channel comes out). Steps 2–3 are done on the table with the puck face down. Steps 1–5 are done with the stand loose; it is stuck down in step 6.

[![sort sheet p1](docs/DESK-9009_assy-desk-display-puck-v2h_sort-sheet_A4_p1.png)](docs/DESK-9009_assy-desk-display-puck-v2h_sort-sheet_A4.pdf)

| Part | Size (STL, mm) | How to recognise it |
|---|---|---|
| DESK-0022 stand-block-25-taped-plate | 70.0 × 60.0 × 65.1 | a block with one sloped face and a round socket in it on a thin plate; a slot open at the front under the socket and a channel through the bottom and the plate to the back |
| DESK-0023 button-plate-taped | 63.0 × 84.0 × 7.5 | a thin plate with a raised bar along it; a dovetail channel under the bar |
| DESK-0017 bezel-deep-back | 46.0 × 46.0 × 16.3 | ring with a thin front lip and a wide notch at the top |
| DESK-0018 back-cover-deep-lead-hole | 39.6 × 38.6 × 11.2 | disc with 4 slotted tongues carrying tall posts, 2 tubes, 3 springy rim arms and an **oval hole** in the upper half |
| DESK-0008 button-module-stop | 79.8 × 121.1 × 51.1 | wedge with a sloped face (STOP, round hole), a long arm and bar with a rail |

<!-- prep:start -->
<!-- generated by tools/prep.py from prep.json; edit that file -->
### Step 0: Preparation (mise en place)
Do this list to the loose parts before step 1, so the build never stops for a knife or a missing part, and a part that fails its check shows up now. v2h (user 2026-12-30: "I want the stand block to be minimized, why is it so deep(large in Y)? I will stick it to the table so it won't need to be that big. A bigger foot is okay but now thw whole structure is big"): v2g stuck to the table with double-sided tape. New stand DESK-0022: a minimal plain block (37 mm deep instead of 93, same puck socket, display centre 72 mm above the table) on a thin 70 × 60 foot plate, no coins, no bump-ons; the USB-C plug slot is open at the front. New button plate DESK-0023: the v2 dock on a thin plate, stuck down instead of the coin-tower foot. The puck (bezel DESK-0017, cover DESK-0018) and the STOP button module DESK-0008 are the v2g parts, unchanged. The lens seat is DESK-0013's (rib crush 0, from the v2b fit kit: user "0 was best"); everything else is drawn, not printed: **NEEDS PRINT TEST**.
**NEEDS PRINT TEST:** this step-0 procedure (tools, checks, times) is new and has not been tried on a real build of this kit yet; note what fails or is missing and fix prep.json.
**Tools:** Flush cutter and a sharp deburring knife: brims, strings, first-layer lips and bridged slots; Needle files: bed-edge lips on the button plate's dovetail channel and the module rail (light: 0.2 per side is the slide play); A straightened paperclip (Ø0.9 … 1.2, about 30 mm long): the BOOT / RESET holes (8.2 mm deep); Double-sided tape: 25 mm wide (stand plate, button plate left land) and 15 mm wide or a 25 mm strip cut down (button plate right land); thin film tape (<= 0.3 mm) under the button plate (not in the base/README.md stock list (bought for this build)): steps 1, 6, 8; Isopropyl alcohol (or window cleaner) and a lint-free cloth (not in the base/README.md stock list): cleaning the table and the plate bottoms before the tape goes on; Scissors: cutting the tape strips; The real parts: board, STOP button with its nut and cable (TinyTronics ABS16CP11EB3V), the USB-C data cable, the SH1.0 to Dupont lead (not in the base/README.md stock list (bought for this build)): test fits before the build; Digital calipers: checks; The sorting sheet printed at 100 %: laying the parts out.
#### DESK-0017 bezel-deep-back ×1
- [ ] **Clean up:** brim off; deburr ONLY the outer bed edge and the inner edge of the lip's window on the front (bed) face (elephant foot, ~0.2, would hold the glass high) and the bed edges of the FPC notch. Do not file, scrape or trim the bore, the 6 crush ribs or the USB tab pocket. Tool: flush cutter, deburring knife. Check: the snap groove is clean all round; the FPC notch is open from the back face to its full depth.
- [ ] **Check:** across two opposite rib tips (0°/180°, 40°/220°, 140°/320°). Tool: calipers. Check: about Ø38.51 as drawn (rib crush 0, as DESK-0013); the bore wall between the ribs Ø39.01. Do not file the ribs.
- [ ] **Test-fit:** the board display-down into the bezel, USB-C tab into the tab pocket, then out again (no cover). Tool: the board. Check: the glass goes fully onto the lip and the ribs hold it without rattling (NEEDS PRINT TEST).
#### DESK-0018 back-cover-deep-lead-hole ×1
- [ ] **Clean up:** brim off; deburr the back (bed) face edges and the edge of the lead hole (11.5 × 6.5). Tool: flush cutter, deburring knife. Check: the cover lies flat; the 3 snap arms and barbs and the 4 nub posts (1.5 × 3, 5.9 tall, on the tongue tips) are whole.
- [ ] **Cut:** the first layer free round each of the 4 spring tongues wherever elephant foot bridged its 0.5 slot. Tool: sharp knife from the back face. Check: each tongue (with its post and nub) moves on its own when pressed and springs back.
- [ ] **Check:** the 2 BOOT / RESET paperclip holes (Ø1.8, in the guide tubes). Tool: straightened paperclip. Check: it passes right through each tube with no catch (in the build it goes 8.2 mm in to the button).
- [ ] **Test-fit:** the lead's Dupont ends through the lead hole, singly or as a 2 × 2 block, then back out. Tool: the SH1.0 to Dupont lead. Check: they pass without forcing (hole 6.5 high vs a 5.6 mm 2 × 2 block, NEEDS PRINT TEST).
#### DESK-0022 stand-block-25-taped-plate ×1
- [ ] **Clean up:** brim off; deburr the bottom (bed) face edges of the foot plate (a first-layer lip lifts the tape), the edges of the cable channel (14 wide, through the plate and the block, open at the back) and of the open plug slot at the front; look into the channel: take off any sagging strand from its roof (a 14 mm bridge). Tool: flush cutter, deburring knife. Check: the plate lies flat on the table without rocking (press each corner); the channel is open from the front slot to the plate's back edge.
- [ ] **Test-fit:** the USB-C plug into the open slot from the front (no puck yet), then its cable bent back into the channel. Tool: the USB-C cable. Check: the overmould fits between the slot walls (drawn for <= 12 × 7 × 28) and the cable lies in the channel without being forced (bend radius >= 15 assumed: NEEDS CHECK).
- [ ] **Lay out:** two strips of 25 mm double-sided tape, ~55 mm long, cut and ready (one per side of the channel). Tool: scissors. Check: they fit on the bottom of the plate beside the channel without covering it.
#### DESK-0023 button-plate-taped ×1
- [ ] **Clean up:** brim off; deburr the bottom (bed) face edges, above all the dovetail channel's mouth (a lip there makes the rail bind or lifts the tape); the channel roof and the latch pocket roof (24 mm bridges) should be clean. Tool: flush cutter, deburring knife, needle file (lightly). Check: no lip at the channel mouth; no strings in the latch pocket; the plate lies flat.
- [ ] **Lay out:** one 25 mm tape strip ~80 long (left land) and one 15 mm strip ~80 long (right land) cut and ready; thin tape (<= 0.3 mm) here, or the same tape for a liner-on strip under the module (see step 8). Tool: scissors. Check: the strips leave the 18 mm channel mouth open.
#### DESK-0008 button-module-stop ×1
- [ ] **Clean up:** brim off; deburr the bottom (bed) face edges and the cable grooves. Tool: flush cutter, deburring knife. Check: the cable notch and grooves are open along their whole run; the module stands flat (its 6 bump-on pockets stay empty).
- [ ] **Cut:** the latch tongue free: its 0.6 slot must be open over the whole 24 mm length. Tool: sharp knife. Check: the tongue bends down by hand about 1 mm and springs back (NEEDS PRINT TEST).
- [ ] **Test-fit:** the real STOP button in the Ø16.3 teardrop hole, nut on from behind, then out again. Tool: the button + nut, knife. Check: the M16 thread passes (Ø16 NEEDS CHECK on the real button), the nut turns on by hand.
- [ ] **Test-fit:** the rail into the button plate's channel (DESK-0023) from behind, about 10 mm only (not to the click), then pull it out. Tool: fingers. Check: it slides with no binding (0.2 per side drawn); file only a bed-edge lip, never the flanks.
#### The table
- [ ] **Check:** where the stand and the button unit go: a smooth, flat, sealed surface (not raw wood, fabric or a mat), room behind the stand for the cable. Tool: fingers. Check: the spots are flat (the plates do not rock) and the cable can run straight back from the stand.
- [ ] **Check:** clean the table at both spots and dry it. Tool: isopropyl alcohol and a lint-free cloth. Check: no dust or grease (the tape only holds on a clean surface); wipe the plate bottoms too.
#### Bought parts count
- [ ] **Check:** double-sided tape (25 mm and 15 mm, see the tools), the USB-C data cable with a straight plug, the STOP button with nut and cable, the SH1.0 to Dupont lead and a 1 kΩ resistor, the board. Tool: the sorting sheet. Check: all on the bench.
#### Lay out
- [ ] **Lay out:** Lay every printed part on its outline on the sorting sheet ([PDF](docs/DESK-9009_assy-desk-display-puck-v2h_sort-sheet_A4.pdf), print at 100 %), the prepared ones with their checks done, the bought parts beside them. Check: no outline is left empty.
![Step 0: the parts laid out, the ones with preparation work coloured and named](docs/build/step0_prep.png)
<!-- prep:end -->

1. **Tape under the stand.** Turn DESK-0022 over. Stick one strip of 25 mm double-sided tape (~55 mm long) on the bottom of the foot plate on each side of the cable channel (keep the channel open; a short extra piece can go across the front land). Leave the liners on. Stand it up again.
   ![step 1](docs/step1_stand-tape.png)
2. **Lead onto the board, board into the bezel.** Plug the lead's SH1.0 plug into the board's SH1.0 GPIO header (the vault BOM calls it P2) while the board is loose. Lay DESK-0017 face down on a clean cloth and drop the board in, display down (−Z): its flat cable at the top goes into the wide notch, the USB-C tab into the opening at the bottom, the glass rests on the lip. Lay the wires flat over the board's back to the middle of its upper half, where they will go up through the cover's hole (keep them off the 4 round press spots near the rim). **USER CHECK:** where the header sits on your board and that the plug and wires lie flat (not modelled).

   Check: the glass shows an even step all round in the window and does not rock on the lip.

   ![step 2](docs/step2_board-into-bezel.png)
3. **Back cover.** Thread the lead's Dupont ends up through the cover's oval hole from the inside (nub side), one or a 2 × 2 block at a time, and pull the wires through. Hold DESK-0018 with the nubs down (−Z), the oval hole toward the board's top (flat cable notch) and the two tubes over the two buttons (BOOT is Key3, on your right, +X). Press it straight in (−Z) until all three arms click; the wires come out of the hole. To take the cover off: push a paperclip into each small release hole in the bezel's side and lever the cover out at the top notch.
   ![step 3](docs/step3_back-cover.png)
4. **Puck into the stand.** Push the puck into the socket along the display axis (about +Y), USB-C opening at the bottom; the lead comes out of the back of the puck above the stand top. It only leans in an open half-cradle (0.3 radial play): keep a hand on it until the USB plug is in.
   ![step 4](docs/step4_puck-into-stand.png)
5. **USB-C data cable** (straight plug). Hold the puck in with a thumb. Put the plug into the open slot under the display from the front (toward +Y), then push it up along the slot into the board. Bend the cable back gently (no tighter than about a 15 mm radius), lift the back of the stand a little and lay the cable into the channel under it; it runs straight back and comes out of the back of the plate.
   ![step 5](docs/step5_usb-cable.png)
6. **Stick the stand to the table.** Peel the two liners off. Set the stand straight down (−Z) on the cleaned spot, the cable in the channel and leading straight back, and press the plate down hard for 30 s (both lands and the front). Check: the plate does not rock and the cable is not pinched under it.

   Warning: the tape holds at once; place the stand right the first time.

   ![step 6](docs/step6_stand-onto-table.png)
7. **Button into the module.** Take the nut off the button. Feed its cable in through the hole in the sloped face from the front, along the button axis, until the head sits on the face. Inside the pod, slide the nut over the cable and up to the thread, reach in through the open bottom and screw it on, finger-tight plus a quarter turn. Run the cable out through the notch in the pod's back wall, along the grooves under the arm and the bar, out at the back. No bump-ons: the module stands directly on the table.
   ![step 7](docs/step7_button-into-module.png)
8. **Button plate.** Stick a 25 mm tape strip (~80 long) on the left land and a 15 mm strip on the right land of DESK-0023's bottom, keeping the channel mouth clear. Use thin tape (≤ 0.3 mm); with thick foam tape also stick a strip of the same tape, liner left on, under the module's pod and bar so both stand at the same height. Peel the liners, set the plate down beside the stand (channel along Y, its open end toward the back) and press it 30 s. Leave room on its +X side for the module's pod.
   ![step 8](docs/step8_button-plate-tape.png)
9. **Module onto the plate.** Set the module's rail into the plate's channel from behind and push it forward (−Y) until the latch clicks. To take it off, pull it straight back firmly; the plate stays stuck.
   ![step 9](docs/step9_module-onto-plate.png)
10. **Wiring.** Take the lead from the back of the puck over the stand top and down its back, then loose to the button's cable, and wire the button's NO contact between **GP17 (P2 pin 8)** through a 1 kΩ series resistor and **GND (pin 1 or 5)**, as in [STOP button wiring](#stop-button-wiring).

    Warning: STOP is a software stop, not a hardware power-off (see below).

    ![step 10](docs/step10_button-beside-display.png)

**Taking the puck out later** (BOOT / RESET, firmware): pull the puck straight out of the socket along the display axis (toward you and up). The plug can stay in: it leaves through the open front of the slot, and the cable slides forward in the channel. Or pull the plug first: down along the slot about 7 mm, then out to the front.

**BOOT / RESET (board):** Ø1.8 holes in the back cover. **BOOT** at +X seen from the front (Key3), **RESET** at −X (Key4). A paperclip goes **8.2 mm** in. To flash: hold BOOT and press RESET briefly.

**STOP button (module):** press = stop. Hold 2 s while latched = reset (vault BOM, firmware not written yet).

**Removing the stand:** twist it gently or slide dental floss / a thin plastic card under the plate to part the tape; do not lever on the socket.

### STOP button wiring

From the vault BOM (`01-Projects/hardware-test-safety-box-bom.md`, "Interface: the 12-pin SH1.0 header (P2)"): the button's NO contact goes between **GP17 = pin 8** (input with pull-up) and **GND = pin 1 or 5**, with a **1 kΩ** resistor in series (+ 100 nF to GND if you have it). Count pin 1 from the marked end of the connector and check GND with a multimeter before wiring. **USER CHECK:** which connector on the real board is P2 and which Dupont wire is pin 8 / pin 1 on your lead.

Warning: STOP is a software stop, not a hardware power-off. It only works while the watchdog firmware runs on the board (not written yet); keep a hand near the SO-101 power switch during first tests (vault BOM).

## NEEDS PRINT TEST

- **Swapping the USB-C cable with the stand taped down:** the plug must come back out through the 14 × 21.5 cable channel or out of the front plug slot; not checked.
- **The tape:** hold on your table (generic foam tape assumed 0.1 MPa; the factors above are estimates), the plates staying flat while stuck, removal without damage; tape thickness under the button plate (≤ 0.3, or the liner-on strip under the module).
- **The stand:** puck in the socket (0.3 radial, as v2g), the plug into the open slot from the front and up into the board with the real plug, the cable into the channel (28 mm overmould, R15: assumed), the channel roof (a 14 mm bridge), the foot plate printing flat (2.5 mm, R5 corners, no brim) and lying flat on the table.
- **The button plate:** the module rail in the channel (0.2 per side) with the plate taped and the module on the bare table, the latch click and the press holding (the latch, not friction, now takes a press: release force not modelled).
- **The puck and module:** everything in v2f's / v2g's NEEDS PRINT TEST list (same parts): snap arms and groove, nub posts and preload, tubes, lead hole; crush rib 0 in the full assembly.

## Audit WARNs kept

`audit.py -q desk_display/v2h_taped-minimal --geometry`: 0 FAIL in this folder. WARNs in this folder, kept:
- **overhang DESK-0022** (403 mm², 90°): the roof of the 14 mm cable channel, a flat bridge across X (z 20.5, 14 wide). Bridges print clean at this span; the roof is not a fit face. Same as v2g.
- **overhang DESK-0023** (2019 mm², 90°): the roofs of the dovetail channel and the latch pocket (24 mm bridges) and the dovetail flanks: the same geometry as DESK-0020 / the v2 base, printed bottom down; no supports.
- **thin / overhang DESK-0008, DESK-0017, DESK-0018**: unchanged v2g parts (byte-identical STLs), the same WARNs as in v2g's README (lip 0.9, tongue slots, groove edges, rail flanks).
- The other WARNs in the audit output (manuals of DESK-9001 / GRIP-9026 / GRIP-9039, stale view copies, slender v5c finger parts) belong to other folders.

## Not checked

- **The real USB-C cable:** overmould length, section, cable Ø and bend radius are assumptions (**NEEDS CHECK**). A longer overmould needs a taller stand (as in v2f / v2g).
- **The tape:** no datasheet; the bond estimate assumes a rigid plate and 0.1 MPa. Peel of a flexing 2.5 mm plate, creep under a constant load (the cable pulling), heat and the table finish are not modelled.
- **Where the SH1.0 header is on the board** and the header height under the plug (as v2f, **NEEDS CHECK**); lead length estimate in the verify log, then free air to the button.
- The USB-C cable and the STOP lead both leave at the back; they are checked against the stand, not against each other (both are loose cables).
- The button press: the latch barb's 45° back face now holds the module against a press (the plate is taped); its release force and the tongue strain under a hard press are not modelled.
- Plug insertion as a path: the envelope from the front and the 6.6 mm pull-off are checked as one swept box; the cable behind the plug while you push it in is not.
- Everything in v2g's "Not checked" that still applies (board and panel from drawings, crush-0 rattle on the smallest lens, button sizes, no insertion simulation of the puck parts).

## Files

- Generator `../tools/gen_v2h.py` (calls `gen_v2f.py` for the puck parts and the frames, `gen_v2g.py` for the block profile values, `gen_v2.py` for the module). Verifier `../tools/verify_v2h.py` → `cad/DESK-9009.verify.log`. Build plan `../tools/build_guide_v2h.py` (also on the docs server's `/manuals`).
- `cad/DESK-9009_assy-desk-display-puck-v2h.json` (script, the source of truth) / `.sc`.
- `exports/` STEP / STL / 3MF per part: puck parts in the puck frame, the stand in the desk frame (table at z −1.0), the module and button plate in the v2 module frame (docked pose).
- `docs/part_grams.json`: slicer grams per part; `docs/plates_slice.log`: plate slicer output.
