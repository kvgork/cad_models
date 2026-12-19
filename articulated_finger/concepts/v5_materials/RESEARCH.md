# v5 finger from better materials: research and shopping list (concept, 2026-12-08)

User (2026-12-08): "Research a new concept to make the fingers from better materials, check the BOM from the amazinghand
for ideas, then create a list of parts and tools I will need."

Concept stage: no CAD, no part numbers. Base: the v5b finger (GRIP-9028) with crank X2. The list is for **one finger**
plus spares; a hand multiplies the per-finger lines.

## 1. What limits v5 today

| Source of play / weakness | Where in v5 | Size |
|---|---|---|
| Printed Ø3.1 pins in printed holes | 17 pins (12 plain, 5 headed) at every joint | 0.15 per side drawn in turning holes; press holes depend on the print (the crank fell out, 2026-12-08) |
| Printed rods with hourglass "ball ends" on straight pins | 3 rods (GRIP-0208/0209/0210) | ~4.6° lost motion (README v5b), rods slide along their pins |
| Printed Ø8 journal in a Ø8.2 bore | sway axis (GRIP-0203 fork in the frame, cap GRIP-0204) | 0.1 per side |
| PETG creep | friction brakes (v5b), press fits | brake hold relaxes over time (NEEDS PRINT TEST) |
| PETG stiffness | thin tongues, 0.7 mm stop lips, 2.0 × 2.4 rod necks | flexural modulus 2050 MPa (PETG HF, printed, annealed) |

The first two lines are most of the slop a user feels. Material for the printed parts matters less than metal at the joints.

## 2. AmazingHand (Pollen Robotics) for ideas

Sources: [repo README](https://github.com/pollen-robotics/AmazingHand), its
[BOM sheet](https://docs.google.com/spreadsheets/d/1QH2ePseqXjAhkWdS9oBYAcHPrxaxkSRCgM_kOK0m52E/edit?gid=1269903342#gid=1269903342)
and its 3D printing tips PDF (`docs/AmazingHand_3DprintingTips.pdf`). The 23.6 MB assembly PDF could not be fetched,
so its tool list is unknown.

| AmazingHand BOM line (per hand, 4 fingers, 8 servos) | Qty | € each (sheet) | What it tells us |
|---|---|---|---|
| Feetech SCS0009 servo | 8 | 7.15 | same servo as v5a |
| Ball joint M2, L19 | 16 | 1.10 | 2 per rod: **bought ball joints instead of printed rod eyes** |
| M2 threaded rod, 300 mm | 1 | 1.71 | rods cut from threaded rod: **length adjustable** by screwing the joints |
| "Axis" D2 × 10 | 8 | 0.50 | steel pins (material not stated) as joint axles |
| "Axis" D2 × 16 | 8 | 0.80 | idem |
| Bushing ID 6 / OD 8, "GFM 0608-04" | 8 | 1.60 | plastic plain bearings at the knuckles (igus iglidur part code) |
| Screws for thermoplastics 2.5 × 6 and 2.5 × 8 | 16 + 30 | 0.01 | self-tapping screws instead of inserts |
| Washer M2.5, OD 8 (large series) | 4 | 0.43 | |
| 3D printed parts | 1 lot | 15 | |
| Total (sheet) | | **116.89 €** | + driver board 11.39 € (Waveshare) or Arduino Mega + TTL linker; + 5 V supply |

Its complementary list adds an **M2 tap** (tapping printed holes for the ball-joint studs) and an external 5 V / 2 A
supply. Printing tips: rigid finger parts **PLA, 0.2 mm layers, at least 80 % infill** (the screenshot shows 100 %),
supports on some parts; flexible finger and hand shells **Filaflex 82A, 0.2 mm, 40–70 % infill**, no supports. So its
quality comes from metal axles, bushings and bought ball joints; the plastic is ordinary.

## 3. The concept: "v5m", metal at every joint, stiffer plastic where it pays

Each step can be done on its own; step 1 gives the most for the least change.

1. **Steel dowel pins Ø3 instead of the 12 plain printed pins** (user decision 2026-12-08: "ok go for m3"). ISO 8734
   (hardened, m6) or ISO 2338 m6, in standard lengths. One part turns on the pin (reamed Ø3.0 H7), the other holds it
   (printed hole drawn for a press fit, set by a coupon). Removes the 0.15 per side turning play and the press-fit lottery.
   - Why Ø3: v5's hole positions, bosses, walls and verified clearances are drawn around Ø3.1 printed pins, so Ø3 steel
     keeps that layout (only the hole sizes change). Once the pin is steel the printed hole is the wear part: Ø3 gives
     1.5× the bearing area of Ø2 (less wear and creep in PETG). Small printed holes come out 0.1–0.2 undersize, a smaller
     share of Ø3 and easier to ream than Ø2.
   - Alternative not taken: **Ø2, as AmazingHand** ("Axis D2 × 10 / D2 × 16"; user 2026-12-08: "the amazing hand uses m2
     pins"). Same size as the M2 ball joints, ~0.5 mm more wall per side, but needs re-sized bosses and walls and a
     fragile Ø2 reamer; steel strength is no argument either way (both far above the printed pins).
2. **Bought M2 ball joints on M2 threaded rod instead of the 3 printed rods** (as AmazingHand). The ball studs screw into
   tapped M2 holes or M2 heat-set inserts at the horn / shaft arm and at the lugs and E. The 5 headed pins
   (GRIP-0213 ×2, GRIP-0215 ×3) and every hourglass go away; rod length becomes adjustable, so the finger can be zeroed.
   **NEEDS CHECK:** the curl rod is only 26.5 mm pin to pin; two L19 joints may not fit, it may need shorter joints or
   one joint plus a printed eye.
3. **Iglidur bushings ID 6 / OD 8 (igus GFM-0608-04 or plain GSM-0608-04) on a Ø6 steel shaft for the sway journal**
   instead of the printed Ø8 journal: 2 per finger. Optional for v5b: bushings ID 12 / OD 14 in the hand shaft bores
   (then the brake shoe must press a drum outside the bushing).
4. **Stiffer filament for the structure** (phalanges, fork, frame, crank plates, links):
   - **PA6-CF** (first choice): flexural strength 151 MPa dry, 95 MPa humid (Bambu sheet); tough, wears well against
     steel pins, creeps less than PETG. Needs a hardened nozzle, drying at 80 °C for 8–12 h, Textured PEI (or
     Engineering) plate, main hotend only.
   - **PETG-CF** (easier): flexural modulus 2910 MPa vs PETG HF 2050 (both printed, annealed). Hardened nozzle; Bambu
     marks it "not recommended" on the HF 0.4 nozzle, so use a standard hardened 0.4.
   - **PAHT-CF** if parts sit next to warm servos (v5a): HDT 170 °C at 1.8 MPa, annealed.
   - Plain PETG HF stays fine for pins you still print, levers and coupons.
   Values are from the vault note `05-Wiki/research/2026-11-17-bambu-lab-filaments-and-alternatives.md` (Bambu data
   sheets).
5. **Self-tapping screws for plastics (2.5 × 6 / 2.5 × 8)** for the journal cap and anything that must come apart, in
   place of press fits (as AmazingHand).
6. **Pads:** TPU 90A / 95A inserts from `concepts/v5_pads` (AmazingHand uses Filaflex 82A shells: softer, harder to
   print).

## 4. Parts list (one finger, v5b layout)

> **Superseded (2026-12-09):** this was the first guess before the CAD. The v5m model changed it (dowels 3 × 4 ×4, 3 × 6 ×4, 3 × 8 ×1, 3 × 10 ×2, 3 × 18 ×1, a Ø2 × 8 dowel, M2 × 8 button screws as ball studs, M2 washers, a Ø6 × 22 shaft, tapped M2 instead of inserts, cut ball joints on the curl rod). **Buy from the fastener BOM of [v5d_metal-hardware](../../v5d_metal-hardware/README.md)** (the print kit made from v5m, 2026-12-14), which is counted from its assembly. v5d prints the sway journal again (option A, user 2026-12-14): rows 10 and 11 (bushings, Ø6 shaft) and the 2.5 × 8 screw of row 12 (clamp collar) are not needed. The table below is kept as the research record.

Standard lengths are the nearest to today's printed pins; the final length is set when the concept is drawn.

| # | Item | Spec | Qty / finger | Buy | Replaces |
|---|---|---|---|---|---|
| 1 | Dowel pin | Ø3 × 4, ISO 8734 (or ISO 2338 m6) | 2 | 10 | GRIP-0214 MCP stubs (3.9) |
| 2 | Dowel pin | Ø3 × 6 | 4 | 10 | GRIP-0169 knuckle stubs (5.9) |
| 3 | Dowel pin | Ø3 × 8 | 2 | 10 | GRIP-0212 crank tie pins (7.9) |
| 4 | Dowel pin | Ø3 × 12 | 3 | 10 | GRIP-0170 M1 / D1 (11.2), GRIP-0225 Q axle (12.2) |
| 5 | Dowel pin | Ø3 × 18 | 1 | 5 | GRIP-0171 P1 (17.8) |
| 6 | Ball joint (rod end) | M2, L19, female M2 thread, M2 ball stud (as AmazingHand) | 6 | 10 | printed rod eyes, GRIP-0213 ×2, GRIP-0215 ×3 |
| 7 | Threaded rod | M2 × 300, steel (A2 stainless OK) | 1 (makes 3 rods) | 1 | GRIP-0208 / 0209 / 0210 bars |
| 8 | Hex nut | M2, DIN 934 | 6 | 20 | lock nuts on the rods |
| 9 | Heat-set insert | M2 × 3 (for ball studs in printed parts) | 6 | 20 | — (or tap M2 directly) |
| 10 | ~~Plain bushing~~ (not in v5d) | iglidur ID 6 × OD 8 × 4 (GFM-0608-04 flanged, as AmazingHand) | 2 | 4 | printed Ø8 journal |
| 11 | ~~Steel shaft / dowel~~ (not in v5d) | Ø6 × 30 h6 (cut to length at the CAD stage) | 1 | 2 | GRIP-0203 journal |
| 12 | Screw for plastics | 2.5 × 6 (v5d: 3, lever screws; the 2.5 × 8 clamp screw is not in v5d) (PT / "plastite" type) | 3 | 20 each | cap press fit, frame parts |
| 13 | Washer | M2.5, OD 8 (DIN 9021) | 4 | 10 | |
| 14 | Optional (v5b) bushing | iglidur ID 12 × OD 14 | 3 | 3 | Ø12 shafts in printed bores |

Filament and machine:

| # | Item | Note |
|---|---|---|
| 15 | PA6-CF (or PETG-CF), 1 kg | structure; ~60 g per finger on today's plate |
| 16 | TPU 95A / 90A | pads (already in `tools/printer.json`) |
| 17 | PETG HF | coupons, levers, test pins (have) |
| 18 | Hardened steel nozzle 0.4 for the X2D | required for every CF filament (check which nozzle is fitted now) |
| 19 | Filament dryer, if you have no AMS HT | PA6-CF at 80 °C, 8–12 h; store in a dry box |

Electronics for the servo version (v5a / a hand), from AmazingHand: Waveshare serial bus servo driver board, 5 V ≥ 2 A
supply (more for a hand of 8+ servos), SCS0009 ×3 per finger.

## 5. Tools

| Tool | For |
|---|---|
| Digital calipers | hole and pin sizes, coupons |
| Hand reamer Ø3.0 H7 + tap wrench (and Ø8 H7 for the bushing bore) | true turning holes after printing |
| M2 tap (+ Ø1.6 drill) and tap wrench | ball-stud holes if no inserts |
| Soldering iron with M2 / M2.5 heat-set insert tips | inserts |
| Small bench vise or arbor press, pin punch set Ø2 / Ø3, small hammer | pressing dowels and bushings straight |
| Mini hacksaw or rotary tool with cut-off disc, M2 die or a nut to clean the cut thread | cutting threaded rod |
| Needle files, deburring tool, 400 grit paper | holes, pin ends, prints |
| Hex keys 1.5 / 2 / 2.5, small screwdrivers, M2 nut driver (4 mm) | screws and ball joints |
| Thread locker (low strength, e.g. Loctite 222), thin CA glue | lock nuts on rods, loose press fits |
| Kitchen or luggage scale | brake hold and grip tests (print-test plan) |

## 6. How to get there (suggested order)

1. **Coupons first** (PETG HF, then the CF filament): Ø3 dowel press holes and reamed turning holes at a few drawn
   sizes; an M2 insert and a tapped M2 hole; a Ø8 bushing bore. Measure, then fix the drawn sizes in the generator.
2. **v5m concept CAD:** v5b with Ø3 dowel-pin holes, ball-joint rods (check the 26.5 curl rod), the bushed sway journal,
   screws for the cap. New version folder and part numbers only after you pick it.
3. **Print in PETG HF with the metal hardware** and compare with v5b (play at the fingertip, brake hold).
4. **Then the same parts in PA6-CF** and compare again.

## Not checked

- Dowel-pin press and turning fits in printed PETG and PA6-CF: coupon needed (CLAUDE.md: **NEEDS PRINT TEST**).
- Ball joint M2 L19 sizes (ball centre to body end, stud length, swing angle): from a listing name only; the curl rod's
  26.5 mm may be too short for two.
- The GFM-0608-04 size (6 × 8 × 4, flanged) is read from igus' part code, not from a datasheet; check before ordering.
- Whether the X2D has a hardened nozzle fitted, and whether you have an AMS HT for drying.
- AmazingHand's assembly guide and tool list (PDF too large to fetch); "Axis" material not stated in its BOM.
- No prices for the v5 list: quantities only (AmazingHand's € figures are its own sheet's).
