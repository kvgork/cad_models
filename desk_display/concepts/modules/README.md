# desk_display: module concepts (concept stage, no part numbers)

Massing models for an add-on module system for the desk display (v1 tilted puck, DESK-9001). Nothing here is a print kit: no part numbers, no exports, no plates. Every concept places the real v1 parts (STEP exports) and the board STEP, so the interfaces are drawn against the v1 geometry.

User requests (2026-12-17, relayed): "Make it modular/extendable so it can have extra modules, for example to control the e-stop in the automated testing using hardware", and "Give concepts for each, also give variation for different connection types". First module: the e-stop box for the hardware-test safety box (vault note `01-Projects/hardware-test-safety-box-bom.md`, "Full TinyTronics order (enclosed version)").

- Generator: `gen_modules.py` → `cad/<concept>.json`. Build each with `solidcraft-cli run cad/<c>.json --save cad/<c>.sc`.
- Checks and pictures: `verify_modules.py` → `cad/modules.verify.log` (**22/22 PASS**) and `pictures/<concept>.png`.
- Colours: **blue** = v1 parts (unchanged), **orange** = concept printed parts, **red** = bought-part envelopes.

## Layouts and mechanical variants

| | A1 stack, dovetail rail | A2 stack, twist-lock | A3 stack, magnets | B1 side dock rail | C1 back clip |
|---|---|---|---|---|---|
| Picture | ![](pictures/A1_stack-dovetail.png) | ![](pictures/A2_stack-twist-lock.png) | ![](pictures/A3_stack-magnets.png) | ![](pictures/B1_side-dock-rail.png) | ![](pictures/C1_back-clip.png) |
| How it joins | The module has a male dovetail on top (the v1 base channel offset by 0.2 per side) and the same female channel underneath. The base slides on from behind and stops at the channel's closed front | 3 bayonet lugs on a round module, 1/6 turn | 4 × Ø6×3 magnets per interface + 2 Ø4 locating pins | Dovetails on the base side walls; a module slides on from the back | A hook over the back face of the base block, snapped onto the tail |
| v1 base usable as is | **yes**: the v1 bottom channel *is* the rail | no: new base with a collar (new PN) | no: magnet pockets (new PN) | no: side rails (new PN) | yes, but the hook needs a lip that v1 lacks: new PN |
| Footprint (W × D) | 54 × 108 (same as v1); +30 height per module | Ø70 | 54 × 108 | 122 × 108 (2 modules) | 54 × 108, block +38 high at the back |
| Stability with modules | the display stands higher. Display tap on a 30 mm / 60 g module: **factor 1.33** (v1 alone 1.75), see verify log. Each module has the v1 bump-on pockets | like A1, round foot is smaller | like A1; magnets also resist sideways pull-off (no slide) | best: wide, low | good: mass behind the puck adds restoring moment |
| Swapping | slide back, about 80 mm stroke | quick twist | fastest, pull up | slide | unhook |
| Print orientation | flat, rail up: the dovetail flanks are 31° overhangs (ok without support) | flat; lugs print as overhang shelves (chamfer them) | flat; magnets pressed or glued in | flat on the side | the hook is an overhang: print on its side |
| Printed parts per module | 1 | 1 (+ base collar) | 1 | 1 | 1 |
| Bought parts | none | none | 4 magnets per interface (8 for a pass-through module) | none | none |
| Risks | slide friction / play of the printed dovetail (**NEEDS PRINT TEST**); needs a detent so the base doesn't slide off backwards | lug wear in PLA; orientation fixed in 6 positions | magnet polarity mistakes; holds only ~1-2 N per magnet (catalogue estimate): a tap can lift the display | wide; the cable crosses from the side | the module can only be as wide as the base |

## Electrical variants (drawn on A1)

![](pictures/A1_electrical-variants.png)

The board's GPIO comes out on an **SH1.0 6-pin** connector (listing: "JST-SH compatible GPIO"; its position is **not in the STEP: NEEDS CHECK**). The USB-C cable also runs in the base channel, so every module rail has a **5 × 3.6 cable groove** along its top.

| | E1 SH1.0 pass-through cable | E2 pogo pins + pads | E3 2.54 mm 6-pin header / socket |
|---|---|---|---|
| How | A ready-made SH1.0 6-pin lead from the board leaves the puck next to the USB plug, goes down the plug pocket, along the rail groove, and down the lead hole into the module | 6 spring pins in the rail's front face meet 6 pads on a small PCB in the base channel stop as the base slides home | a male header on the module's rail meets a socket in the base channel stop |
| v1 base change | none | pad strip + its holder: new base PN | socket holder: new base PN |
| Mates by itself | no: plug it by hand when the display goes on | yes | yes |
| Bought parts | SH1.0 6-pin cable (~€1) | 6 pogo pins + a pad PCB | header + socket (~€0.50) |
| Risks | a loose cable; plug fiddly | alignment ±0.3, contact wear, cost | insertion force on the slide, needs ±0.2 alignment |

## Recommendation (my choice, not a user decision)

**A1 stack dovetail + E1 SH1.0 pass-through cable.** It works with the v1 base as it is (its bottom channel is the rail), needs no bought parts other than one cable, and keeps every module one flat print. E3 (header in the channel stop) is the natural upgrade once the SH1.0 position on the real board is measured. B1 if a module must be wide and low; C1 is not worth the new base.

## S: e-stop safety box module (layout A1)

![](pictures/S_safety-box.png)

The display docks on a dovetail rail on the lid (same rail and cable groove as A1). The box holds the parts of the vault note's **"Full TinyTronics order (enclosed version)"**. Box 170 × 112 × 72 (lid 3, walls 2.4), plus 24 mm clamp flanges each side with 2 × 6.5 × 22 slots for G-clamps or 2 screws into the table. The e-stop mushroom top is 105 above the table.

| Part (vault BOM) | Panel / place in the box | Size used (listing value, **all NEEDS CHECK**) | Link |
|---|---|---|---|
| E-stop AUSESTOPSW-RED-1NC + extra NC block AUSCONTACTBLOCK-NC | lid, Ø22 hole, left front | mushroom Ø40 × 32 (my guess); body 38 × 36, 52 below the panel incl. the 2nd block (listing 80 × 38 × 36 total, NC block 38 × 34 × 10); max panel 10 | [e-stop](https://www.tinytronics.nl/en/switches/manual-switches/push-buttons-and-switches/auspicious-emergency-stop-switch-push-turn), [NC block](https://www.tinytronics.nl/en/switches/manual-switches/push-buttons-and-switches/auspicious-contact-block-normally-closed) |
| Reset 16 mm, blue LED, ABS16CP11EB3V | lid, Ø16 hole | Ø16 × 32 below (my guess: the product page returned 404 on 2026-12-17) | [reset](https://www.tinytronics.nl/en/switches/manual-switches/push-buttons-and-switches/metal-push-button-16mm-reset-with-3v-blue-led-lighting) |
| 2 × LED 5 mm (green, red) | lid, Ø5.1 holes | Ø5 × 12 | [LEDs](https://www.tinytronics.nl/en/components/leds) |
| 2 × DC-099-1 jack (PSU in, rail out) | back wall, Ø11 holes | Ø12 × 16 inside, panel ≤ 6 | [DC-099-1](https://www.tinytronics.nl/en/cables-and-connectors/connectors/dc-jack/dc-jack-metal-5.5x2.1mm-female-mount-dc-099-1) |
| Fuse holder MOUNTABLE-FUSEH-5x20MM | back wall, M12 thread → Ø12.5 hole | Ø14 × 32 inside, cap Ø15 × 14 outside (my guess: listing "see images") | [fuse holder](https://www.tinytronics.nl/en/components/fuses/mountable-fuse-holder-5x20mm) |
| Perfboard PCB7x9DUB with Pico, Songle SRD-12VDC, 2N3904, 1N4007, dividers | floor, right, on 4 standoffs 6 high | 90 × 70 × 1.6 + parts 20 high (relay 19 × 16 × 16; Pico 51 × 21) | [perfboard](https://www.tinytronics.nl/en/tools-and-mounting/prototyping-supplies/experiment-pcbs/experiment-pcb-7cm*9cm-double-sided), [relay](https://www.tinytronics.nl/en/switches/relays/relays/relay-12v-250vac-10a), [Pico](https://www.tinytronics.nl/en/development-boards/microcontroller-boards/others/raspberry-pi-pico-rp2040) |
| Wago 221: 4 × 2-way, 4 × 3-way | floor, left, two rows | 13 × 19 × 8.6 and 19 × 19 × 8.6 | [221-412](https://www.tinytronics.nl/en/cables-and-connectors/connectors/push-in-wire-connectors/wago-push-in-wire-connector-2-way), [221-413](https://www.tinytronics.nl/en/cables-and-connectors/connectors/push-in-wire-connectors/wago-push-in-wire-connector-3-way) |
| Pico USB to the host | left side wall, 12 × 8 slot | — | — |

Checks (`cad/modules.verify.log`): the 18 envelopes don't collide with each other or the box (the panel parts sit in their holes by design); the display docks on the lid rail with no overlap, 48 mm from the mushroom.

**Stability (assumptions are mine, NEEDS CHECK):** about 400 g (153 g printed, my estimate; 178 g of parts from listing weights and guesses; 71 g display). A 30 N press on the mushroom, 30° off vertical, **tips the unclamped box** (factor 0.87; the e-stop sits 12 mm in front of the box centre). A 20 N sideways knock on the mushroom tips it by a wide margin (factor 0.11). **The box must be clamped or screwed down**: the flanges are part of the design for that. A straight-down press does not tip it. Press force 20-30 N is an assumption (**NEEDS CHECK** against the e-stop's actuating force).

**No-solder variant** (vault: 12VRELHL-30A relay module 72 × 40 × 23, BB400P breadboard 84 × 55 × 8.5, DC-jack screw-terminal adapters 34 × 14 × 12): the breadboard fits the perfboard place (90 × 70). The relay module does **not** fit next to it on this floor. It needs either the box ~45 mm longer or the module standing on its long edge against the front wall. **Not drawn, not checked.**

> **Safety note.** The display is **not** a safety part. The stopping is done by the **hard-wired e-stop contact in series with the relay coil** and by the **Pico watchdog** (heartbeat timeout, latch, reset). The display only shows the state and can *request* a stop through the Pico. This module is **in addition to** the rig's own hard-wired e-stop and never replaces it. The vault note's scope applies: a hobby bench interlock, not a rated safety function.

## Open decisions for the user

1. Is the module layout and connection right (A1 + E1, my recommendation), or should it be another one?
2. Safety box: is the panel layout right (e-stop on the left of the lid, display on the right; jacks and fuse in the back wall)? Clamp flanges, or screws into the bench?
3. Solder (perfboard) or no-solder build? The no-solder build needs a bigger box.
4. Measure on the real parts: the e-stop's body depth and mushroom, the reset button, the fuse holder, and the SH1.0 position on the display board.

## Not checked

Every bought-part size (listing values or guesses, above). Dovetail slide fit and the detent (**NEEDS PRINT TEST**). Cable routing inside the box, the wire bend room at the Wagos, and the SH1.0 lead length. No print orientation or slicer checks: these are massing models. The magnet holding force (A3) is a catalogue estimate.
