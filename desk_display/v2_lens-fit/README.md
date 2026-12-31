# desk_display v2: lens fit + stop-button module (DESK-9002)

> [!WARNING]
> **Do not print the bezel DESK-0004 X1: the board does not go in** (user 2026-12-25: the screen "can only go in for a bit but not fully", "stops near the front"). Likely cause: the board's USB tab per the Waveshare dimension drawing is wider than in the vendor STEP; its corners lie in bezel material over the full bezel depth (4.98 mm³ overlap in the seated pose). Not yet confirmed on the real board. Fit test with a tab pocket: [v2b_bezel-fit](../v2b_bezel-fit/README.md) (DESK-9003). The bezel fix follows from that test: **[v2c_bezel-fixed](../v2c_bezel-fixed/README.md) (DESK-9004) is the fix** (user 2026-12-26: "0 was best" → bezel DESK-0013 with the tab pocket and crush ribs 0; the rest of this kit unchanged). Print **[v2d_jumper-exit](../v2d_jumper-exit/README.md) (DESK-9005)**, not this kit: it is v2c with a way out for the STOP button lead (v2c's lead route through 2.5 mm lanes was rejected by the user 2026-12-26: "It won't work").

v2 of the tilted desk display for the **Waveshare RP2350-Touch-LCD-1.28**, plus a **stop-button module** that clicks onto the display's base from behind. v1 (DESK-9001, [v1_tilted-puck](../v1_tilted-puck/README.md)) is left as it was.

**Why v2:** the user reported (2026-12-19) "the ring where the lcd needs to fit in does not fit", and answered "Board too big for ring". Cause: v1's bore (Ø37.92) came from the board's STEP (LIB-0031). That STEP models only the bare LCD cell and has **no touch lens**. The real panel has the touch lens of Waveshare's 1.28inch Touch LCD module: **Ø38.51 ± 0.05** (DXF drawing). The panel is also **3.575 ± 0.15** thick, not 1.55. Sources, hashes and the drawing-vs-STEP-vs-listing table: [base/waveshare_1-28inch-touch-lcd/SOURCE.md](../../base/waveshare_1-28inch-touch-lcd/SOURCE.md) (LIB-0037, the module STEP whose touch body is used here).

**Button module:** the user later asked: "For the desk unit, check the new bom in the second brain and add a housing for the button". The vault BOM (`01-Projects/hardware-test-safety-box-bom.md`, "E-stop module for the Waveshare RP2350 setup (chosen and ordered 2026-12-19)") lists **one** momentary 16 mm metal button (TinyTronics ABS16CP11EB3V). Press = stop, hold 2 s = reset. It says "Not in this build: … latching hardware STOP button". So this module has one button. (The brief I received mentioned a second, latching STOP button. The vault and the user's "the button" say one, so I followed them.) The user then asked (2026-12-19): "rebuild the button housing to be on the same angle as the screen, and less plate on the ground, do keep it attachable". The first module (a deck under the display plus a 3 mm outrigger plate, 123.8 × 151 mm, 9407 mm² on the bed) was replaced by the tilted pod below (79.8 × 121.1 mm, 2202 mm²). DESK-0008 keeps its number: X1 was never printed or committed.

| Part | What it does |
|---|---|
| DESK-0004 bezel-puck-lens | Round shell Ø46. The bore fits the Ø38.51 lens with 6 crush ribs, the 0.9 lip seats on the lens shoulder, and a wide FPC notch at the top. Snap groove, USB-C notch |
| DESK-0005 back-cover-spring | Snaps in with 3 arms. 4 spring tongues with nubs press the PCB forward over the whole thickness range. 2 paperclip holes with guide tubes over BOOT / RESET |
| DESK-0006 base-tilt-25-d46 | v1 base with a Ø46 socket. Its bottom dovetail channel takes the module rail; a pocket in the channel roof is the module's latch catch |
| DESK-0007 fit-ring-coupon-lens | **Print this first** (PLA, ~13 min): 4 lens seats, bore Ø38.5 / 39.0 / 39.5 / 40.0, labelled |
| DESK-0008 button-module-stop | A wedge pod beside the display (+X). Its face lies in the same plane as the base front and the bezel front, so the button is **tilted with the display** (25°, from the same `tilt` parameter). STOP / HOLD 2 s: RESET debossed under the button. A side arm and a rear bar behind the base carry a dovetail rail that slides into the base channel from behind and clicks in (barb on a tongue, pocket in the base); pull firmly to take it off. Button cable under the arm and the bar (2 bends = strain relief); USB-C cable under the rail |

## Before printing the kit: 3 numbers to measure (calipers)

The fit is sized from Waveshare's drawings, not from a measured board. Measure these three numbers and put them in `desk_display/tools/board.py`:

| # | Measure | Name in `board.py` | Now |
|---|---|---|---|
| 1 | Outer Ø of the **glass** (the touch lens), the widest round part at the front | `LENS_D` | 38.51 (drawing ± 0.05) |
| 2 | **Glass front to PCB back**, minus the PCB (1.6) = panel thickness | `PANEL_T` | 3.575 (drawing ± 0.15; the cover springs cover 3.425 … 3.825) |
| 3 | **PCB back to the top of the tallest part** on the back (BOOT/RESET buttons, battery header) | `BACK_T` | 3.5 |

Optional: the width of the flat cable where it leaves the glass at the top (`FPC_W`, half-width now 12.43, from the LIB-0037 model).

Then rebuild everything with one line, and check that the verify log still ends in all PASS:

```
python3 desk_display/tools/gen_v2.py && tools/build.sh desk_display/v2_lens-fit && python3 desk_display/tools/verify_v2.py && python3 tools/plates.py desk_display/v2_lens-fit
```

**Fit coupon (DESK-0007), the quick check.** Each ring is the v2 lens seat (lip, window, crush ribs, FPC notch) with another bore. **39.0 is the bezel's bore.** Lay the board in display-down:
- It drops into 39.0 and the ribs hold it without rattling: print the kit as it is.
- It only goes into a bigger ring: set `LENS_D` = (that ring) − 0.5 and rebuild.
- It rattles even in 38.5: the glass is smaller than drawn. Measure it (number 1) and set `LENS_D`.

**Coupon result (printed, user 2026-12-20): 39.0 fits best.** That is the bezel's drawn bore, so `LENS_D` stays and the kit prints as it is. The lens bore is print-tested; the rest of the kit is still NEEDS PRINT TEST.

## Spec (written before the build) and measured

Frames: puck frame P (display centre at the bezel front, +Z out of the display, +Y up along it, USB-C at −Y). Desk frame W (Z up, −Y toward you; z 0 = the base bottom = the module bottom; the desk is 1.7 lower, under the bump-ons). Numbers come from `cad/DESK-9002.verify.log` (**70/70 PASS**) and `eval`.

| Item | Spec | Measured / built |
|---|---|---|
| Lens in the bore | Ø38.51 lens free over the whole tolerance band; held by crush ribs | bore Ø39.01 (0.25 radial play on the nominal lens). 6 Ø1.0 ribs crush 0.025 / 0.050 / 0.075 on the min / nom / max lens; overlap volumes equal the circle-overlap formula (0.0326 / 0.0914 / 0.1667 mm³). LIB-0037 lens body overlaps only the ribs |
| Lens seat | shoulder on the lip | lip back face on the lens shoulder (r 18.0 … 19.255): distance 0.000 (designed contact) |
| Window | 0.3 round the Ø35.67 front step; view ≥ 40° | window Ø36.27, gap 0.300; 0.5 × 45° chamfer: active edge clipped at **41.2°** off-normal (0.4 gave 39.8) |
| Glass recess | ≤ 1 | step front 0.40 behind the bezel front |
| Panel FPC | its envelope + 0.3, path from the back | notch \|x\| ≤ 12.93, r ≤ 21.94, from the back face to 0.3 into the lip. Gap to the FPC envelope (\|x\| 12.43, r 21.64 = LIB-0037) 0.293. Bezel wall outside the notch 1.06 |
| PCB hold, panel 3.425 … 3.825 | preload ≥ 1 N, ≤ 25 N, strain ≤ 2.5 % | 4 tongues, nubs Ø1.5 on free spots: overlap = 4·π·0.75²·δ exactly (δ 0.30 / 0.45 / 0.70). Preload PLA 4.6 … 10.7 N, PETG 2.8 … 6.4 N. Tongue strain 1.93 % |
| Cover snap | ≤ 2.5 % | 1.98 % (PLA) |
| Board clearances | cover ≥ 0.35 to parts, printed parts ≥ 0.18 | min cover gap 0.408 (nominal) / 0.434 (thick); bezel to PCB 0.198; 429–431 pairs, 0 unchecked, in all 3 stack cases |
| BOOT / RESET | paperclip holes on the true keys | Ø1.8 holes, axis 0.0002 from each plunger; Key3 = **BOOT** at P +X, Key4 = **RESET** at −X (board silkscreen). Ø1.0 clip path free in all 3 cases; 3.71 deep (nominal) |
| USB-C plug | 12 × 7 × 22 envelope ≥ 0.25 | gap 0.300; lowest plug point 6.95 above the base bottom |
| Walls | ≥ 0.9 (2 perimeters) | groove 2.895, FPC notch 1.060, lip 0.900, cover 2.000, tongue 0.900 |
| Display tipping (2 N tap) | factor ≥ 1.5 | full ballast (14 × €2) **1.74**; minimum **11** coins (1.57); without: tips (0.74). µ needed 0.67 |
| Button angle | same as the display, from `tilt` | button axis = display normal (0.000°), face in the bezel front plane (offset 0.000); button centre 33.8 above the base bottom (display centre 51) |
| Button hole | M16 × 1 + 0.3 | Ø16.3 with a flat-topped teardrop (the axis is 25° off horizontal); Ø16 thread envelope gap 0.144 |
| Button clamp | within its thread | face panel 3.0; thread 20.9 − nut 4 leaves 13.9 |
| Module rail | 0.2 per side in the base channel | min gap 0.175 (0.2 per side × cos 31° flank = 0.171); rail top 0.3 under the roof, bottom flush with the base bottom; 81 mm engaged |
| Module latch | holds the press, comes off by hand | barb 1.2 high → 0.9 catch; tongue 24 long bends 0.9 (strain 1.10 %, ≤ 2 %; 1.7 free under it); 0.3 play front / back. Estimate: push in ~27 N, pull off ~47 N (45° back face) |
| Module vs display | no overlap | no interference with the base, puck parts or coupon (latch engaged); nearest 0.175 (rail flank); 3.30 from the base bump-ons |
| Button, nut, cables | free | head envelope 0.05 off the face (as drawn); rear body 3.00; nut-turning room Ø31.8 × 14.5: 1.10; button cable down to the desk 0.50, in the grooves 0.25; USB-C cable under the rail 0.55; rear end 9.3 above the base bottom (≥ 8) |
| Button press 2.5 N × 1.5 (actuation) | no tipping along the axis, ±30° sideways, 30° down | along the axis **never tips** (its line meets the desk inside the feet); ±X: 9.1 N / never; down: never. 30° upward (5° above horizontal): tips at 3.3 N (reported, not required) |
| Button press 2.5 N along the axis | no sliding (µ 0.75) | slides at **2.82 N** (1.13 × the actuation force) |
| 20 N slap (brief) | no tipping, no sliding | **not met**: slides from 2.8 N; would need µ 1.70 or ~1.4 kg more mass. See Stability |
| Display tap 2 N, module docked | factor ≥ 1.5 | 3.0 |
| Islands (print pose) | none | 0 on all 5 parts (`tools/islands.py`) |
| Envelope | | puck Ø46 × 11.8; base 54 × 109.8 × 46; module 79.8 × 121.1 × 51.1 (pod 38.8 × 69.5 beside the base, side arm, rear bar; the rail is hidden under the base); 2202 mm² on the bed (first module: 123.8 × 151, 9407 mm²) |

## Stability

Assumptions (mine, **NEEDS CHECK**): a 2 N finger tap into the top of the image, button actuation 2.5 N (top of Adafruit's 1.5–2.5 N), a press up to 30° off the button axis, µ 0.75 for silicone bump-ons, printed mass from the slicer, board 12 g, plug + cable 8 g. The display and the module are counted as one body: the rail and the latch tie them together.

- **Display alone:** as v1, the ballast is **required**. Without it, a tap tips the display (factor 0.74). Fill the bore (14 × €2 coins = 119 g): factor 1.74, µ needed 0.67. Minimum 11 coins.
- **With the module:** a press along the button axis cannot tip the unit at any force: the axis line meets the desk inside the feet (the bar's right-hand foot is there for this). 30° to the sides it tips from 9.1 N (+X); 30° downward never.
- **Sliding is the limit.** The face is tilted like the display, so a press along the axis is mostly horizontal (90.6 %, 42.3 % down). The whole unit (about 226 g) slides from **2.82 N**. That is above the button's 2.5 N actuation, but only 1.13 ×. A press 30° upward slides from 1.6 N.
- **The brief's 20 N slap is not met.** At this angle it needs µ 1.70 or about 1.4 kg more mass. Tipping can be designed out with feet; sliding cannot, it depends only on weight and friction. Options (a user decision): keep the angle and hold the base with the other hand (or use a grippy mat), add mass, or tilt the button face back towards horizontal.

## Print

- Plates, sliced 2026-12-19 by `tools/plates.py` (Bambu Studio CLI, X2D 0.4, Textured PEI). **No slicer warnings** on any of them:
  - **Fit coupon first:** `exports/plates/DESK-9002_assy-desk-display-puck-v2_coupon_plate1-pla_X1.3mf`: 1 part, PLA, ~5 g, ~12 min.
  - PLA test kit (all but the coupon): `exports/plates/DESK-9002_assy-desk-display-puck-v2_test_plate1-pla_X1.3mf`: 4 parts, ~88 g, ~134 min.
  - PETG kit: `exports/plates/DESK-9002_assy-desk-display-puck-v2_plate1-petg_X1.3mf`: all 5 parts, ~91 g, ~151 min.
  - Slicer warnings fixed on the way: cable-tie slots through a channel roof, and a latch pocket only over the barb in the base channel roof, both cut a roof bridge and made Bambu warn "floating cantilever". The pocket now spans the full channel width (a clean bridge); the cable is held by groove bends instead of ties.

![plate](exports/plates/DESK-9002_assy-desk-display-puck-v2_plate1-petg_X1.png)

- Orientation (`print_orient.json`): bezel **front face down** (no supports, lip first). Cover **back face down** (snap arms flex in the layer plane). Base **bottom down**. Coupon **lip down**. Module **bottom down** (as it stands): the button press runs 25° below horizontal, so the layers are not sheared; the cavity is open at the bottom, its ceiling is a 34 mm bridge, then 45°; the button hole is a flat-topped teardrop.
- **PLA is fine for a test**: snap 1.98 %, tongues 1.93 % (PLA yields at about 5 %). Use PETG for the final kit.
- **Print the STOP module red** (or fill the debossed STOP with red paint). This is my suggestion, not a user decision.
- Sorting sheet: [docs/DESK-9002_assy-desk-display-puck-v2_sort-sheet_A4.pdf](docs/DESK-9002_assy-desk-display-puck-v2_sort-sheet_A4.pdf).

## Print list

<!-- printlist:start -->
<!-- generated by tools/printlist.py; do not edit by hand -->
**5 prints from 5 STL files.** Quantities counted from the assembly `cad/DESK-9002_assy-desk-display-puck-v2.json` (purchased parts left out). The `.3mf` and `.step` of each part are next to the STL.

| Qty | File (`exports/`) | Part | Material |
|---|---|---|---|
| 1 | `DESK-0004_bezel-puck-lens_X1.stl` | BEZEL, ROUND PUCK, FITS TOUCH LENS D38.5, CRUSH RIBS, FPC NOTCH, SNAP GROOVE | PETG (PLA test), FDM |
| 1 | `DESK-0005_back-cover-spring_X1.stl` | COVER, BACK, PUCK, SNAP ARMS, 4 SPRING TONGUES, BOOT/RESET PIN HOLES | PETG (PLA test), FDM |
| 1 | `DESK-0006_base-tilt-25-d46_X1.stl` | BASE, TILTED 25 DEG CRADLE, D46 PUCK SOCKET, USB-C PLUG POCKET, BALLAST BORE, MODULE DOVETAIL CHANNEL, LATCH POCKET | PETG (PLA test), FDM |
| 1 | `DESK-0007_fit-ring-coupon-lens_X1.stl` | COUPON, FIT, 4 LENS BORE RINGS D38.5-40.0, CRUSH RIBS, LABELLED | PLA or PETG, FDM |
| 1 | `DESK-0008_button-module-stop_X1.stl` | MODULE, STOP BUTTON, 16 MM BUTTON POD TILTED WITH THE DISPLAY, DOVETAIL RAIL + SNAP LATCH INTO THE BASE, CABLE GROOVES | PETG (PLA test), FDM |
<!-- printlist:end -->

## Fastener BOM

<!-- fasteners:start -->
<!-- generated by tools/printlist.py from fasteners.json; edit that file -->
No fasteners: the back cover snaps into the bezel, the puck drops into the base and the button module's rail slides into the base channel from behind and clicks in (pull firmly to remove; no tools). Bought extras (not fasteners): 4 self-adhesive bump-on feet 8 mm x ~2.5 mm under the base and 6 more under the button module (10 in all; silicone or rubber), ballast REQUIRED (without it the display tips; minimum count in the README): EUR 2 coins or steel discs <= 25.8 mm in the base bore, a USB-C cable with a straight plug whose overmould is <= 12 x 7 mm and <= 22 mm long (NEEDS CHECK), the 16 mm metal push button with cable (TinyTronics ABS16CP11EB3V, already ordered per the vault BOM; its own nut holds it), the board's 12-pin SH1.0 cable for the button (vault BOM: plugged in at step 1 before the cover; cut and strip its far end or use an SH1.0 12-pin to Dupont cable) and a 1 kOhm resistor in the button line (from the resistor set).

<!-- fasteners:end -->

## Button: dimensions used (all NEEDS CHECK on the real button)

TinyTronics refused automated fetches of the ABS16CP11EB3V page (HTTP 403/404). The numbers come from the equivalent 16 mm metal momentary buttons:

| Item | Used | Source |
|---|---|---|
| Thread / panel hole | M16 × 1 → hole Ø16.3 | SparkFun COM-11967 page ("16mm threaded body (1mm pitch)"); Adafruit 2093 "Drill hole diameter: 16mm" |
| Panel thickness | 3.0 (the face panel) | Adafruit 2093 "Panel thickness: 1-13mm"; thread 20.9 long in SparkFun's datasheet render |
| Head | Ø19 envelope, ≥ Ø18.1 | SparkFun datasheet render (com-11966.pdf, sha256 b506fcf1…) scaled to the 16 mm thread |
| Length behind the clamp face | 45 (body 34.7 to the tab ends + ~10 for the cable plug) | same render + my assumption for the plug |
| Nut | 20 AF / 22.8 across corners, ≤ 4 thick | same render (nut view), thickness assumed |
| Stroke / force | 2 mm / 1.5–2.5 N | Adafruit 2093 |
| Contacts | NO used (GP17 to GND), LED optional | vault BOM |

## Build plan

Directions: **+Z** up, **−Y** toward you (the display side), **+X** to your right. Steps 1–2 are done on the table with the puck face down.

[![sort sheet p1](docs/DESK-9002_assy-desk-display-puck-v2_sort-sheet_A4_p1.png)](docs/DESK-9002_assy-desk-display-puck-v2_sort-sheet_A4.pdf) [![sort sheet p2](docs/DESK-9002_assy-desk-display-puck-v2_sort-sheet_A4_p2.png)](docs/DESK-9002_assy-desk-display-puck-v2_sort-sheet_A4.pdf)

| Part | Size (STL, mm) | How to recognise it |
|---|---|---|
| DESK-0004 bezel-puck-lens | 46.0 × 46.0 × 11.8 | ring with a thin front lip, a wide notch at the top and an 18 mm notch at the bottom |
| DESK-0005 back-cover-spring | 39.6 × 38.6 × 6.7 | disc with 4 slotted tongues, 2 tubes and 3 springy rim arms |
| DESK-0006 base-tilt-25-d46 | 54.0 × 109.8 × 46.0 | wedge with a round socket and a long flat tail |
| DESK-0007 fit-ring-coupon-lens | 111.0 × 88.7 × 3.0 | 4 flat rings with labels 38.5 / 39.0 / 39.5 / 40.0 |
| DESK-0008 button-module-stop | 79.8 × 121.1 × 51.1 | wedge with a sloped face (STOP, round hole), a long arm and bar with a rail |

<!-- prep:start -->
<!-- generated by tools/prep.py from prep.json; edit that file -->
### Step 0: Preparation (mise en place)
**Step −1, before you print the kit:** print only the fit coupon DESK-0007 (PLA, ~12 min), clean it up as below and do the fit test (step 0b below, and "3 numbers to measure" above). Print the rest only when the board sits right in the 39.0 ring; otherwise set `LENS_D`, rebuild and print the kit after that. **Done 2026-12-20** (Coupon result above: 39.0 fits, the kit prints as drawn): skip step −1 and 0b unless the board or the printer changed. Then do this list to the loose parts before step 1, so the build never stops for a knife or a missing part, and a part that fails its check shows up now. Every fit, the latch and the button hole are drawn, not printed: **NEEDS PRINT TEST**.
**NEEDS PRINT TEST:** this step-0 procedure (tools, checks, times) is new and has not been tried on a real build of this kit yet; note what fails or is missing and fix prep.json.
**Tools:** Flush cutter and a sharp deburring knife: brims, strings, first-layer lips and bridged slots; Needle files: bed-edge lips on the dovetail channel and the rail (light: 0.2 per side is the slide play); A straightened paperclip (Ø0.9 … 1.2): the BOOT / RESET holes; The real parts: board, STOP button with its nut and cable (TinyTronics ABS16CP11EB3V), one €2 coin, one bump-on foot, the USB-C data cable (not in the base/README.md stock list (bought for this build)): test fits before the build; 14 × €2 coins (at least 11), 10 bump-on feet 8 mm, tape: ballast and feet (steps 4 and 6); Digital calipers: checks; The sorting sheet printed at 100 % (2 pages): laying the parts out.
#### DESK-0007 fit-ring-coupon-lens ×1 (step −1: before the kit is printed)
- [ ] **Clean up:** brim off; deburr the inner edge of each ring's lip on the bed face (elephant foot, ~0.2, would hold the glass high). Do not trim the crush ribs. Tool: flush cutter, deburring knife. Check: the 4 labels 38.5 / 39.0 / 39.5 / 40.0 are readable; the lips are flat.
- [ ] **Test-fit:** the board display-down into the 39.0 ring, then the others (step 0b). Tool: the board. Check: it drops into 39.0 and the ribs hold it without rattling: print the kit as it is. Else see "3 numbers to measure" (NEEDS PRINT TEST).
#### DESK-0004 bezel-puck-lens ×1
- [ ] **Clean up:** brim off; deburr the lip's inner edge on the front (bed) face and the bed edges of the wide FPC notch and the 18 mm USB-C notch. Do not trim the 6 crush ribs. Tool: flush cutter, deburring knife. Check: the snap groove is clean all round (no strings); both notches are open to the full depth.
- [ ] **Check:** the bore is the size the coupon chose (39.0 as drawn, or the rebuilt one). Tool: calipers. Check: across two opposite rib tips (0°/180°, 40°/220°, 140°/320°) about 38.4 (gen_v2 R_RIB_TIP 19.205: 0.05 crush on the drawn Ø38.51 lens); the bore wall between the ribs is the coupon size that fitted (39.0 as drawn, R_BORE 19.505). Do not file the ribs to the bore size.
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
- [ ] **Lay out:** Lay every printed part on its outline on the sorting sheet ([PDF](docs/DESK-9002_assy-desk-display-puck-v2_sort-sheet_A4.pdf), 2 pages, print at 100 %), the prepared ones with their checks done, the bought parts beside them. Check: no outline is left empty.
![Step 0: the parts laid out, the ones with preparation work coloured and named](docs/build/step0_prep.png)
<!-- prep:end -->

**0b. Fit test of the coupon (step −1: do it before you print the kit).** Lay the board display-down (−Z) into the coupon's 39.0 ring, then try the others (see "3 numbers to measure"). The coupon was cleaned up in step 0 (prepared in step 0).

![step 0b](docs/step0_fit-coupon.png)

1. **Board into the bezel.** Lay DESK-0004 face down on a clean cloth. Drop the board in, display down (−Z). Its flat cable at the top goes into the wide notch, and the USB-C tab goes into the bottom notch. The glass rests on the lip, and the 6 ribs grip its edge. Push it gently home if the ribs are tight. **STOP button lead (now: it cannot go in once the cover is on):** plug the board's 12-pin SH1.0 cable into the board's SH1.0 GPIO header (the vault BOM calls it P2) and lead it to the bottom notch, in one of the two 2.5 mm lanes beside the USB-C tab (the notch is 18 wide: plug 12 + 0.5 + 2 × 2.5 lanes for a lead). **USER CHECK: confirm which connector the lead plugs into and that it fits under the cover, before closing** (this README's Not checked list calls P2 the FPC socket, kept out for a 2.0 mm high part; the vault calls P2 the 12-pin SH1.0 header; a plugged SH1.0 plug is taller than 2.0, and no check models the plugged lead).

   Check: before the cover goes on, the glass shows an even step all round in the window and does not rock on the lip.

   ![step 1](docs/step1_board-into-bezel.png)
2. **Back cover.** Hold DESK-0005 with the nubs down (−Z) and the two tubes over the two buttons (BOOT is Key3, at the puck's +X; with the puck face down as in the picture, USB-C tab away from you, that is on your right, +X). Press it straight in (−Z) until all three arms click. The 4 tongues then press the board onto the lip. To take the cover off again (a dead board, a lead to re-plug): push a straightened paperclip into each small release hole in the bezel's side to press its barb in, and lever the cover out at the notch.
   ![step 2](docs/step2_back-cover.png)
3. **Puck into the base.** Push the puck into the base socket along the display axis (about +Y), with the USB-C notch at the bottom. It only leans in an open half-cradle (0.3 radial play, gen_v2 `sock_clr`): keep a hand on it until the USB plug is in (step 5).
   ![step 3](docs/step3_puck-into-base.png)
4. **Ballast and feet (the ballast is REQUIRED).** Push 14 €2 coins (at least 11) into the bore at the back (−Y). Tape it shut. Stick 4 bump-ons into the pockets under the base (+Z).

   Warning: lift the puck out of the socket before you turn the base over for the feet (it falls out of the half-cradle), or do this step on the empty base before step 3.

   ![step 4](docs/step4_ballast-feet.png)
5. **USB-C data cable** (straight plug). Lay the unit on its back and hold the puck in its socket with a thumb: the plug pushes along the display axis, out of the cradle. From underneath, push the plug up the pocket into the board until it is home (**USER CHECK** whether the plug then keeps the puck in, as v1's plug did). Lay the cable on the desk along the bottom channel, out at the back. Take the SH1.0 lead from step 1 down the plug pocket beside the plug and out at the back with the USB cable. (The module's rail later straddles them.)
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

The lens bore and crush ribs (0.25 play, 0.05 crush), the lip seat, the spring-tongue preload, the snap arms, the socket (0.3 radial), the module rail (0.2 per side) and its **latch** (push-in / pull-off force, tongue strain, barb wear), the bump-on pockets, the Ø16.3 teardrop button hole, the button nut room, the cable grooves, and whether the unit stays put when the button is pressed (it slides from ~2.8 N at µ 0.75).

## Not checked

- **The real board and panel:** lens Ø, panel thickness, FPC width and fold, and the tallest part on the back. All are drawing values (see the 3 numbers). LIB-0037's touch FPC (24.9 wide at the glass edge) may be wider than the real one, which only makes the notch generous.
- The lip carries the lens shoulder everywhere except over the FPC notch (72° of arc, cut 0.3 from the back).
- Battery header P1 and the FPC socket P2 are not in the STEP (**USER CHECK:** the vault BOM calls P2 the 12-pin SH1.0 GPIO header that the STOP lead plugs into; see step 1). They are kept out as boxes from the silkscreen, with assumed heights (3.5 / 2.0). The battery plug is not usable with the cover on (not needed: the vault BOM leaves it empty).
- **The button:** every dimension (see the table). The cable plug length behind the button (45 assumed), and the cable route and bend in the open pod.
- Press force and angle (2.5 N actuation, the brief's 20 N slap, 30°), foot friction (µ 0.75), coin mass, and E-moduli (spring preload PLA 3500 / PETG 2100 MPa, latch 2000 MPa): assumptions. The latch forces are a beam estimate.
- The fit coupon's labels were checked in the model, not printed. The coupon slices to ~13 min, a bit over the 5–10 min target.
- No insertion simulation of the snap arms, the tongues or the rail slide (rigid CAD); strains are analytic. No thermal check.
- The grip of the 2-bend groove on the real button cable (its diameter is unknown; the groove is 6 wide × 4 high for a Ø3.5 model cable, closed by the desk). The USB-C cable has no strain relief at the back (as in v1). The rail slide and the latch click are not simulated (rigid CAD).
- A cable-tie anchor through the channel roof was tried and dropped: its slots cut the roof bridge into strips and Bambu warned "floating cantilever".
- The SolidCraft 0.68 clearance check refused an envelope lying flat on the tilted face ("unchecked"); the head envelope sits 0.05 off the face instead.

## Files

- Generator `../tools/gen_v2.py` (+ `board.py` measured interfaces), verifier `../tools/verify_v2.py` → `cad/DESK-9002.verify.log`, build plan `../tools/build_guide_v2.py` (also on the docs server's `/manuals`).
- `cad/DESK-9002_assy-desk-display-puck-v2.json` (script, the source of truth) / `.sc`.
- `exports/` STEP / STL / 3MF per part: puck parts in the puck frame, the coupon in its print frame, the base and module in the desk frame.
