# desk_display: desk info display (DESK)

A housing for the **Waveshare RP2350-Touch-LCD-1.28** (round 1.28 in 240 × 240 touch LCD, RP2350, IMU, USB-C; vendor STEP and measured interfaces in [base/waveshare_rp2350-touch-lcd-1-28](../base/waveshare_rp2350-touch-lcd-1-28/SOURCE.md), LIB-0031).

User request (2026-12-17): "Start a new project to create a housing for: <the TinyTronics board> I want it to show info on my desk". Then: "Make it modular/extendable so it can have extra modules, for example to control the e-stop in the automated testing using hardware".

| Version | Assembly | What | Status |
|---|---|---|---|
| [v1_tilted-puck](v1_tilted-puck/README.md) | DESK-9001 | Round puck (bezel + snap-on back cover with BOOT/RESET pin holes) in a base tilted back 25°; USB-C cable from below; ballast bore; the bottom channel is the module rail | **do not build** (ring does not fit the real board, user 2026-12-19; replaced by v2); verify 31/31 was on 0.61, the script no longer rebuilds on 0.68 / 0.70 |
| [v2_lens-fit](v2_lens-fit/README.md) | DESK-9002 | v1 refit to the real panel: bore for the Ø38.51 touch lens (missing from the board STEP) with crush ribs, wide FPC notch, spring-tongue cover for the 3.425–3.825 panel range, BOOT/RESET holes on Key3/Key4; lens fit coupon; **stop-button module** (16 mm button in a pod beside the display, face tilted with the display, clicks onto the base from behind) | built, verify 70/70, **NEEDS PRINT TEST** (measure 3 numbers first, see its README) |
| [v2b_bezel-fit](v2b_bezel-fit/README.md) | DESK-9003 | Bezel fit kit after DESK-0004 X1 would not take the board (user 2026-12-25): cause = the PCB's USB tab per the Waveshare drawing is wider than in the vendor STEP. 4 real DESK-0004 copies with a tab pocket, crush ribs +0.05 / 0 / −0.05 / −0.10, labelled | built, verify 48/48, **NEEDS PRINT TEST** (print in the failed bezel's material) |
| [concepts/modules](concepts/modules/README.md) | — | Module system concepts: stack (dovetail / twist-lock / magnets), side dock, back clip; electrical variants (SH1.0 cable, pogo, header); e-stop safety box module | concept, 22/22 checks |

Shared tools (`tools/`): `board.py` (board interfaces and frames), `gen_v1.py` / `gen_v2.py` / `gen_v2b.py`, `verify_v1.py` / `verify_v2.py` / `verify_v2b.py`, `build_guide_v1.py` / `build_guide_v2.py` / `build_guide_v2b.py`.
