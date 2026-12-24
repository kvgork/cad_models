# Assembly manual review (Fable), 2026-12-24

Nothing was changed by this review. It lists what is wrong and what could be added; you choose what gets fixed.

Source dossiers: `.agent-state/20261223-212049-manuals-fable-review/scratch/R1.md` … `R5.md`.
Every finding keeps its reviewer id (`R1-S1`, `R3-9038-7`, `R4-39-4`, `R5-B1`), so the full evidence can be looked up there.

Marks used:

- **VERIFIED**: the orchestrator checked the claim against the files after the review.
- **reviewer evidence**: the reviewer cites a file, manifest step or picture; it was not checked a second time.
- **USER CHECK**: needs real parts or a browser.
- **UNVERIFIED**: the reviewer could not confirm it.

## 1. Summary

**What was reviewed.** 32 manuals (16 animated 3D, 16 slideshow) by 5 reviewers:

| Reviewer | Area | Manuals |
|---|---|---|
| R1 | Finger kits v5a–v5f | 6 |
| R2 | Desk display v1, v2 and finger kits v1–v4c | 8 |
| R3 | Strandbeest gripper v4b–v9b and grasp validation | 9 |
| R4 | Test kits: fit coupons v2–v4, finray v2 / v2b, storage v2 | 9 |
| R5 | New viewer features (bundles A–C) on all 32 manuals | (32) |

**How.** Read-only. The reviewers read READMEs, `prep.json`, `fasteners.json`, guide scripts, generators, verify logs, manifests and step pictures, and rendered the manual and print pages in-process. No browser, no SolidCraft run, no real parts. Nothing about how a page looks or moves was seen: those points are USER CHECK.

**Counts** (as listed in the dossier tables, before merging duplicates across reviewers):

| Area | P1 | P2 | P3 |
|---|---|---|---|
| R1 finger v5a–f | 3 | 23 | 22 |
| R2 desk + older finger | 3 | 9 | 18 |
| R3 strandbeest + grasp | 0 | 24 | 29 |
| R4 test kits | 0 | 26 | 38 |
| R5 viewer features | 1 | 27 | 41 |
| **Total** | **7** | **109** | **148** |

Notes on the counts:

- My count from the tables differs by one from two reviewers' own headers (R1 says 24 / 21, R2 says 17 P3).
- The 7 P1 are 7 different findings. `R5-B1` is the same finding as `R1-V1`, which R1 rated P2 (see "Where reviewers disagree").
- Three P1 (`R1-S1`, `R1-S2`, `R1-S4`) sit in step text shared by v5d, v5e and v5f, so each hits three manuals.
- After merging, the P2 list comes down to 14 fix themes (section 4).

**Where reviewers disagree**

| Topic | Views |
|---|---|
| Ball joints counted 10 in the parts box | `R5-B1` says P1, `R1-V1` says P2. Same finding. Listed as P1 here. |
| Fasteners missing from the parts box without a note | `R5-B2` says P2. R1 rates the per-manual cases P3 (`R1-A5`, `R1-C1`), R2 too (`R2-F8`). |
| Step title with two or three numbers | `R5-L1` and `R1-V2` say P2, `R3-9038-17` says P3. |
| Glue step without a wait in v5b / v5c step 9 | `R1-B1` says P3, `R5-CT4` (the general rule) says P2. |
| Timer on GRIP-9033 "read θ after 5 min" | The known-issues list calls it a false positive. `R5-CT3` and `R4-33-4` say it is useful and should stay; only the trigger reason is wrong. |
| Bench step "0." in v5d / v5e / v5f | `R5-B4` says only the guide title needs "0b". `R1-S8` adds that the same title names a gauge that does not exist. Both apply. |

## 2. Verdict per manual

P counts are the manual's own findings plus shared findings that apply to it. Viewer-feature findings (R5, `R1-V*`) are not counted per manual.

### Finger kits v5 (R1)

| Manual | Verdict | P1 | P2 | P3 | Most important finding |
|---|---|---|---|---|---|
| GRIP-9036 v5f metal-servo | **major** | 3 | 18 | 8 | `R1-S1`: the rod length check cannot be measured as written |
| GRIP-9031 v5d metal-hardware | **major** | 3 | 11 | 7 | `R1-S1`, same text |
| GRIP-9032 v5e flex-sway | **major** | 3 | 11 | 8 | `R1-S1`, same text; `R1-S11` (dowels pressed against the flexure) matters most here |
| GRIP-9027 v5a servo | minor | 0 | 1 | 4 | `R1-A1`: step 7 centres the servos, step 0 has no servo row or tools for it |
| GRIP-9028 v5b manual | clean | 0 | 0 | 3 | `R1-B1`: glue, then load in the next step, no wait named |
| GRIP-9029 v5c thumb | clean | 0 | 0 | 4 | `R1-C1`: the screw step shows no screws |

### Desk display and older finger kits (R2)

| Manual | Verdict | P1 | P2 | P3 | Most important finding |
|---|---|---|---|---|---|
| DESK-9002 v2 lens-fit | **major** | 2 | 8 | 7 | `R2-D1`: the STOP button is never wired to the board |
| DESK-9001 v1 tilted-puck | **major** | 1 | 0 | 2 | `R2-E1`: known not to fit, no "Do not build" banner |
| GRIP-9020 finger v1 raptor-cord | minor | 0 | 1 | 2 | `R2-F1`: the step-0 checklist is not in step 0 |
| GRIP-9021 finger v2 rod-fourbar | minor | 0 | 1 | 3 | `R2-F1`; `R2-F4b`: the highlighted part is hidden in the pictures |
| GRIP-9022 finger v3 inner-links | clean | 0 | 1 | 2 | `R2-F1` only |
| GRIP-9023 finger v4a wave-yoke | clean | 0 | 1 | 2 | `R2-F1` only |
| GRIP-9024 finger v4b wave-knuckle | minor | 0 | 1 | 3 | `R2-F3`: the kit was skipped, the manual does not say so |
| GRIP-9025 finger v4c wave-turntable | clean | 0 | 1 | 2 | `R2-F1` only |

### Strandbeest gripper and grasp validation (R3)

| Manual | Verdict | P1 | P2 | P3 | Most important finding |
|---|---|---|---|---|---|
| GRIP-9038 v9b so101-housing | minor | 0 | 10 | 11 | `R3-9038-2`: no timing check before the top plate snaps over 7 barbs |
| GRIP-9026 v9 so101-servo | do not build (banner works) | 0 | 0 | 2 | `R3-9026-2`: step 2 still animates screws that cannot go in |
| GRIP-9019 v8b idler-post | minor | 0 | 6 | 3 | `R3-9019-1`: step 0 does not test the idler-on-post fit the kit exists for |
| GRIP-9016 v8 four-bar | minor | 0 | 5 | 4 | `R3-9016-1`: no warning that the idler sync failed |
| GRIP-9014 v7 sandwich | minor | 0 | 2 | 3 | `R3-9014-1`: J1 pins pressed after the gears are on the frame |
| GRIP-9012 v6 mirror-legs | minor | 0 | 1 | 1 | `R3-9012-1`: no warning that the axes bent |
| GRIP-9011 v5 parallel-jaws | clean | 0 | 0 | 2 | polish only |
| GRIP-9009 v4b snap-pins | clean | 0 | 0 | 3 | `R3-9009-1`: status still says "not printed" |
| GRIP-9015 grasp validation | minor | 0 | 4 | 3 | `R3-9015-1`: the hub box has no wiring step |

### Test kits (R4)

| Manual | Verdict | P1 | P2 | P3 | Most important finding |
|---|---|---|---|---|---|
| GRIP-9039 fit coupons v4 strength | **major** | 0 | 7 | 10 | `R4-39-1`: the whole test procedure is missing from the manual |
| GRIP-9037 fit coupons v3d finger-size | **major** (procedure) | 0 | 3 | 6 | `R4-37-1`: no procedure of its own; v3's formula has the wrong radius for this kit |
| GRIP-9033 fit coupons v3 flex-hinges | minor | 0 | 2 | 3 | `R4-33-3`: vise jaws land on the reference dowels |
| GRIP-9035 fit coupons v3c rigid-pivot | minor | 0 | 3 | 3 | `R4-35-1`: procedure not self-contained, not in the slideshow |
| GRIP-9034 fit coupons v3b drum-flex | minor | 0 | 5 | 4 | `R4-34-1`: glued tabs loaded with no wait to strength |
| GRIP-9030 fit coupons v2 pad tests | clean (text minor) | 0 | 1 | 3 | `R4-30-1`: README says 473/473, the log says 472/473 |
| GRIP-9017 finray v2 multi-actuation | minor to major | 0 | 3 | 6 | `R4-17-1`: module swap needs the snap pins released; not described |
| GRIP-9018 finray v2b c-socket | **major** | 0 | 2 | 3 | `R4-18-1`: step 0 is wrong for this kit (no inserts, no iron) |
| STOR-9002 storage v2 | not reviewed in depth | – | – | – | Not used any more. It renders; no findings recorded. |

## 3. P1 findings (all 7)

### P1-1 `R1-S1`: the rod length check cannot be measured as written — VERIFIED (drawing); real part USER CHECK

- **Manuals / steps:** v5d, v5e, v5f. Step 0 (pre-glue), step 0b, Rod zeroing 3.
- **What is wrong:** the text says "calipers across the ball collars: + 5.0". Along the rod you can touch the collars (centres + 2.8: the Ø2.8 collars stand square to the rod, since the M2 screw runs through the ball) or the socket heads (centres + 7.5). Nothing along the rod measures + 5.0. A rod set that way is too long. R1 estimates 2.2 mm, about 10° at a knuckle horn, from a collar figure of + 2.8.
- **Evidence:** `articulated_finger/v5d_metal-hardware/README.md:93`, `:281`; `v5e_flex-sway/README.md:320`; `v5f_metal-servo/README.md:248`; `base/m2_ball-joint/SOURCE.md` (collars Ø2.8 to ±2.9, head Ø7.5); `tools/gen_base_hardware.py:230`.
- **Note:** the orchestrator first read the collar figure as + 5.8; that was wrong (collars are square to the rod), R1's + 2.8 is right. Either way + 5.0 matches nothing. The measured part decides.
- **Fix:** give a figure that can be measured. Over the two socket heads = centres + 7.5 → 62.71 / 46.40 / 34.07. Or use the gap between shank ends, already in the table (24.71 / 8.40 / 2.57). Measure one real head first: the Ø7.5 comes from a vendor mesh. Better still: the printed rod gauge (addition 12).

### P1-2 `R1-S2`: "screw the rod in or out" does not change the length — VERIFIED (logic)

- **Manuals / steps:** v5d, v5e, v5f. Rod zeroing 3 and 4, last step ("trim a rod by half a turn").
- **What is wrong:** the rod is plain M2, right-hand thread at both ends. Turning the rod screws it into one socket and out of the other by the same amount. The length stays the same.
- **Evidence:** `v5d_metal-hardware/README.md:93–94`, `:344`; `v5e_flex-sway/README.md:387`; `v5f_metal-servo/README.md:307`.
- **Fix:** take that rod's horn-end stud screw out, slacken the lock nut, turn **the socket** on the rod by half turns (0.2 mm each), lock, refit. The curl rod can only be set at its horn end. Say that 0.2 mm is the finest step.

### P1-3 `R1-S4`: the Q dowel stop is wrong — reviewer evidence

- **Manuals / steps:** v5d and v5e step 2 (wrong depth); v5f step 2 (no depth at all).
- **What is wrong:** "push until it is flush with the arm's inner face". As drawn, the dowel's outer end sits 0.05 under the arm's **outer** face, 2.85 below the wall's outer face. Nothing stops the dowel. Pushed to the inner face it leaves the arm's press fit and lies in the path of the curl rod's E socket.
- **Evidence:** `v5d_metal-hardware/README.md:300`; `v5e_flex-sway/README.md:328`; `v5f_metal-servo/README.md:267`; `articulated_finger/tools/gen_v5m.py:262–264`; `gen_v5_concepts.py:709`; v5d scan log (Qn / socket_2b 0.265).
- **Fix:** "push until the dowel's end is 2.85 below the wall face (caliper depth rod, or a mark on the pusher)". Press the +Y one, check the crank turns, then the −Y one.

### P1-4 `R2-D1`: the STOP button is never wired to the board — VERIFIED

- **Manual / steps:** DESK-9002, steps 1, 2, 6, 7.
- **What is wrong:** v1 step 1 tells you to plug in the SH1.0 lead before the cover goes on. v2 is the first version with a module and it dropped that sentence. GP17 appears only in a table (`desk_display/v2_lens-fit/README.md:133`). No SH1.0 cable is in the bought-parts list. Steps 6 and 7 end with the button cable "out at the back". Fixing it afterwards means unplugging USB, lifting the puck and prying the cover off.
- **Evidence:** `desk_display/v1_tilted-puck/README.md:119`; v2 README step 1 and `:133`; `desk_display/v2_lens-fit/fasteners.json`, `prep.json`; `desk_display/tools/gen_v2.py:83`; vault `01-Projects/hardware-test-safety-box-bom.md:137, 149–166, 194`.
- **Fix:** step 1: "plug the 12-pin SH1.0 lead into P2 now, lead it to the lane beside the USB-C notch", with an arrow. Step 5: lead down the plug pocket with the USB cable. New wiring step: button NO → GP17 (pin 8) + GND with the 1 kΩ. Add the cable and resistor to the bought parts and the step-0 count. The fix depends on P1-5.

### P1-5 `R2-D2`: which connector is P2 is contradictory; the lead's fit under the cover is unchecked — reviewer evidence, UNVERIFIED, USER CHECK

- **Manual / step:** DESK-9002, step 1 and the design.
- **What is wrong:** the v2 README and `board.py` call P2 the "FPC socket" (assumed 2.0 high). The vault says P2 is the 12-pin SH1.0 GPIO header. `SOURCE.md` looked for a 6-pin SH1.0 and says "position unknown". A plugged SH1.0 lead is about 3–4.3 high and would have to fit under a cover designed for 2.0 there. No verifier line checks a plugged lead.
- **Evidence:** `desk_display/v2_lens-fit/README.md:212`; `board.py:79`; `base/waveshare_rp2350-touch-lcd-1-28/SOURCE.md:35`.
- **Fix:** look at the real board: find P2, plug the lead, measure plug height and lead direction. Then add a lead envelope to `verify_v2` and correct README:212 and SOURCE.md:35. If the lead does not fit, the cover needs a CAD change.

### P1-6 `R2-E1`: DESK-9001 has no "Do not build" banner — reviewer evidence

- **Manual:** DESK-9001, whole manual.
- **What is wrong:** the kit is known not to fit the real board (bore Ø37.92, lens Ø38.51). That is quoted only inside step 0. `/manuals` shows v1 like a buildable kit, and the overview still lists it as "NEEDS PRINT TEST".
- **Evidence:** `desk_display/v1_tilted-puck/README.md:101`; `desk_display/v2_lens-fit/README.md:5`; `desk_display/README.md:9`; `serve_docs.do_not_build`.
- **Fix:** add `> [!WARNING]` **Do not build: the bore does not fit the real touch lens; use v2 (DESK-9002)** right under the v1 title. Update the overview row.

### P1-7 `R5-B1` (= `R1-V1`): the parts box counts 10 ball joints, 4 are bought — VERIFIED

- **Manuals / steps:** v5d, v5e, v5f. Bench step 0b, step 1, the knuckle-rod step and the lug-rod step.
- **What is wrong:** ball and socket are separate bodies with the same PN, and the box counts bodies. The "to collect" lines add up to 10 × LIB-0018. `fasteners.json` has 4 × LIB-0018 + 2 × LIB-0019. A step reads "4× from step 0" and, to collect, "2× LIB-0018": those are the balls of joints already on the bench. For every other PN in all 16 3D manuals the sums are right.
- **Evidence:** `tools/serve_docs.py:659` (`parts_lines`), `tools/web/manual.js` (`partsLines`); `articulated_finger/v5f_metal-servo/fasteners.json`.
- **Fix:** key the line on PN + role ("ball of the LIB-0018 joint", not counted to collect), or count sockets only, as `--hw-check` already does.

## 4. P2 findings by fix theme

Effort: S = under an hour, M = half a day, L = more. "Changes" says what kind of file is touched.

### Theme A. Shared metal-finger rod and dowel steps (v5d / v5e / v5f)

The P1 fixes P1-1 … P1-3 belong here too.

| Item | Ids | Manuals |
|---|---|---|
| Socket clocking never stated: the two eyes of a rod must sit at 90°. Flat on the bench is the natural, wrong way. | `R1-S3` | v5d, v5e, v5f |
| M1 dowel: title says 40°, text and CAD say 35°. Picture and 3D show the straight pose with the arrow through solid wall. No stop depth, no pusher. | `R1-S5` | v5d, v5e, v5f |
| No stop depth on the PIP / DIP stubs or on D1 / M1. None has a hard stop; an over-pressed stub enters the DIP link's lane. | `R1-S6` | v5d, v5e, v5f |
| Curl rod ends named "upper" / "lower" inconsistently between steps, titles and pictures. | `R1-S7` | v5d, v5e, v5f |
| Title "length set on the gauge": there is no gauge; the text says calipers. Title also still says "0." where the README says "0b". | `R1-S8`, `R5-B4` | v5d, v5e, v5f |
| Loctite 222 on a plastic, self-tapped socket: may not cure, may craze the plastic, not in stock. USER CHECK the material. | `R1-S9` | v5d, v5e, v5f |
| MCP dowels glued, next step follows with no wait. v5f also drops the "0.25 proud" stop. | `R1-S10` | v5d, v5e, v5f |
| MCP dowels pressed while the fork hangs on its journal or on the flexure. The tool listed (vise or clamp) cannot reach. Press on the bench, fit fork + finger as one unit. v5e path UNVERIFIED. | `R1-S11` | v5d, v5e, v5f |
| Ream check has no "if it fails" branch, and the repo's own notes expect it to fail. The reamer is not in stock. | `R1-S12` | v5d, v5e, v5f |
| Rod pictures: rods drawn crossing, 14–16 legend entries, colours used twice, no lengths. | `R1-S17` | v5d, v5e, v5f |
| Lever angles (the zero reference for the rods) only given as "as in v5b". | `R1-D1` | v5d, v5e |
| Two dead step-0 links to a "Rod zeroing" section that v5f does not have. | `R1-F1` | v5f |
| Six steps say "As v5d step N" and drop what matters (chamfered end last, Q stop, why 35°, "0.25 proud"). | `R1-F2` | v5f |
| "Trim a rod by half a turn" undoes the promise that the rods fit both bases without re-zeroing. | `R1-F6` | v5f |

- **Files:** `articulated_finger/v5d_metal-hardware/README.md`, `v5e_flex-sway/README.md`, `v5f_metal-servo/README.md`, each `prep.json`; `articulated_finger/tools/build_guide_v5d.py`, `build_guide_v5e.py`, `build_guide_v5f.py` (titles, a PIP-35 pose, rod layout).
- **Effort:** M.
- **Changes:** README text and `prep.json` for most. Guides for titles and pictures (`R1-S5`, `S7`, `S8`, `S17`). No CAD, unless the rod gauge is built (new part number).
- **Needs from you:** a real ball joint (head diameter, socket material); whether a reamed Ø3.0 H7 hole lets the dowel turn (coupon GRIP-0228); the v5e bench-press path.

### Theme B. Servo steps on the finger kits (v5f, v5a)

| Item | Ids | Manuals |
|---|---|---|
| Text talks about spline teeth; the horns have a plain Ø4.1 bore. The arm direction is only "as in the picture". | `R1-F3` | v5f |
| Servo centring can be lost between step 0 and step 6: the unpowered output turns by hand. Do step 6 with the bus connected. | `R1-F4` | v5f |
| No "test both" route: the plate prints both bases, but the manual-base work, its 3 PT screws and 3 washers are only in v5d. | `R1-F5` | v5f |
| "Done" picture taken from the back: shows the blank frame, hides servos, horns and rods. | `R1-F7` | v5f |
| Which end of the pocket the servo output goes to is not said; the servo fits both ways. | `R1-F10` | v5f |
| Step 7 centres the servos; step 0 has no servo row, no bus adapter, supply or PC. | `R1-A1` | v5a |

- **Files:** `articulated_finger/v5f_metal-servo/README.md`, `prep.json`, `fasteners.json` (via `gen_v5f.write_fasteners`); `v5a_differential-servo/README.md`, `prep.json`; `build_guide_v5f.py:44` (camera yaw).
- **Effort:** S–M. **Changes:** README text; one guide camera.

### Theme C. Desk v2 wiring and order (DESK-9002)

The P1 fixes P1-4 and P1-5 belong here too.

| Item | Ids |
|---|---|
| Wrong check number in step 0: "about 0.1 under the coupon ring" (≈ 38.9). The rib tips are drawn at Ø38.41. A correct bezel fails the check and invites filing the ribs. | `R2-D3` |
| Feet and USB plug go on after the loose puck is in; the plug pushes the puck out of its cradle. v1 had "lay it on its back"; v2 dropped it. | `R2-D5` |
| Step 6 asks for 8 actions; the picture shows the button and one arrow. The nut must go over the cable end first: not said. | `R2-D6` |
| "BOOT … on your left": in the picture's bench pose it is on the right. | `R2-D7` |
| No safety note: STOP is a software stop and the firmware is not written. No `Warning:` lines at all. | `R2-D16` |
| In 3D every new part stops short of its seat (the pose is the exploded picture pose): board 14 mm up, puck 30 mm out, module 60 mm back. Same in DESK-9001. USER CHECK. | `R2-D4` |
| Bench step titled "0 Fit test" next to Step 0; the board then shows as "Already built: from step 0". | known, `R2`, `R5-B4` |

- **Files:** `desk_display/v2_lens-fit/README.md`, `prep.json`, `fasteners.json`; `desk_display/tools/build_guide_v2.py`; `gen_v2.py:14, 181` (stale docstring, source of the number); `tools/build_guide_named.py` and `tools/web/manual.js` for the seated pose.
- **Effort:** M (text S; step 6 split and seated pose M).
- **Changes:** README text, then guide and tools. CAD only if the SH1.0 lead does not fit (P1-5).

### Theme D. v9b timing and order (GRIP-9038), plus the same check on v8 / v8b

| Item | Ids |
|---|---|
| "Every eccentric boss the same way (as v9's top view)": never says which way, points to another README. The crank letters are not mentioned. | `R3-9038-1` |
| No timing or binding check before the top plate snaps over the barbs. A crank one tooth off is found only after step 11. Same on v8 and v8b (8 barbs). | `R3-9038-2`, `R3-9019-4` |
| "The 2 at the rear (+Y side of the hub)" uses another frame than the direction key and the axis inset. | `R3-9038-3` |
| Step 0 test-fits need the stock gripper already apart; the taking-apart comes in step 1. Power off, unplug and removing the stock jaw are never said. | `R3-9038-4` |
| "NEEDS CHECK … keeps your roll calibration" gives no way to do it. Mark the horn before unscrewing. | `R3-9038-5` |
| Step 2: the 2 stock M2 screws have no tool anywhere, no arrow on the counterbores, and the camera looks from the wrong side. | `R3-9038-6` (refines known) |
| The servo-screw counterbores cross the roll-screw access bore: a dropped M2 screw can fall into it. Analytic only, UNVERIFIED in CAD. | `R3-9038-7` |
| Pressing the module on pushes the servo toward the open rear; it is held by 2 M2 self-tappers. Needs a "support the servo" warning. | `R3-9038-8` |
| The closing "Check:" lands in a collapsed box under the viewer; it is not a step and has no tick. | `R3-9038-12` |

- **Files:** `strandbeest_gripper/v9b_so101-housing/README.md`, `prep.json`; `strandbeest_gripper/tools/build_guide_v9b.py:167, 178–179`; `v8b_idler-post/README.md`, `v8_four-bar/README.md`; `tools/serve_docs.py` (`build_plan` outro).
- **Effort:** S–M.
- **Changes:** README text and `prep.json`; one guide camera. `R3-9038-7` is a CAD decision if you want the bores moved rather than a warning.

### Theme E. Step 0 and missing steps in strandbeest, grasp and finray kits

| Item | Ids | Manual |
|---|---|---|
| Step 0 is the generic block. The idler-on-post fit, ring on boss, shaft in gear and gear mesh have no test-fit. | `R3-9019-1` | v8b |
| Step 0 says "drill of the drawn hole size" (Ø3.2); the Fit section says Ø3.1 for the press holes. The drawn size makes the pins loose. | `R3-9019-2` | v8b, v8 |
| "Grease it" and the v8b acceptance test are only in the Fit section, not in a step. | `R3-9019-3` | v8b, v8 |
| No section for converting a built v8 to v8b, which is the likely real job. | `R3-9019-5` | v8b |
| Old picture style on the kit that is next on the bench. | `R3-9019-7` | v8b, v8 |
| J1 pins pressed after the gears are on the frame; a vise cannot reach. Belongs in step 0. | `R3-9014-1` | v7 |
| J1 press fit drawn with interference; later lessons say that is too tight. Step 0 should warn. USER CHECK. | `R3-9014-2` | v7 |
| No wiring step for the hub box: boards go in, the lid closes. No pin table in the repo. | `R3-9015-1` | grasp |
| Dowels pressed in a vise next to the mounted load cell. Press them first, in step 0. | `R3-9015-2` | grasp |
| No step-0 check that jaw B slides freely on the dowels; the later check is masked by the cell. | `R3-9015-3` | grasp |
| Module swap: how to release the 4 clicked snap pins is not described. | `R4-17-1` | finray v2 |
| The M3×8 pinion screw forms its thread in a printed pilot; step 0 has no item and no tool for it. | `R4-17-2` | finray v2, v2b |
| Rack timing: carriage A's rack is in mesh before B is on the rail. No check that the timing is right. | `R4-17-3` | finray v2, v2b |
| Step 0 says "no metal hardware"; the kit has 4 inserts, an M6 nut, screws. No soldering iron in the tools. | `R4-18-1` | finray v2b |
| Steps 1 and 2 say "(as v2)": two pictures with no instructions. | `R4-18-2` | finray v2b |

- **Files:** the `README.md` and `prep.json` of `strandbeest_gripper/v8b_idler-post`, `v8_four-bar`, `v7_sandwich`; `grasp_validation`; `finray_tests/v2_multi-actuation`, `v2b_c-socket`. For `R3-9019-7`: `strandbeest_gripper/tools/build_guide_v8.py`, `tools/manuals.py` (`GUIDES`).
- **Effort:** M (text), plus M for the v8 guide port.
- **Changes:** README text and `prep.json`; guides only for the v8 port. No CAD.

### Theme F. Test procedures missing from the manuals

| Item | Ids | Manual |
|---|---|---|
| The whole test procedure sits outside "## Build plan", so the manual and print page never show how to test. | `R4-39-1`, `R4-37-1`, `R4-35-1` (also P3: `R4-34-7`, `R4-30-3`) | 9039, 9037, 9035, 9034, 9030 |
| The v3d hook step is a README row but not in the manifest. Its picture is a section plot, not a step picture. | `R4-39-2`, `R5-PR1` | 9039 |
| v3d has no procedure of its own. "Use v3's" gives r 40 in the torque formula; this kit has r 24, so torque comes out 40 % off. | `R4-37-1` | 9037 |
| S-E has no pose picture; one sentence covers a 90° turn. | `R4-39-6` | 9039 |
| Step-4 picture is captioned "Step 3" inside the image. | `R4-33-1` | 9033 |

- **Files:** `fit_coupons/v4_strength-coupons/README.md`, `v3d_finger-size-flex/README.md`, `v3c_rigid-pivot-flex/README.md`, `v3b_drum-flex/README.md`, `v2_finray-pad-tests/README.md`; their docs scripts; `tools/serve_docs.py` (`build_plan`).
- **Effort:** M. **Changes:** README text plus either a `build_plan` rule (tools) or moving the sections; guides for the two pictures.

### Theme G. Test procedures that cannot be done as written

| Item | Ids | Manual |
|---|---|---|
| "Above 50 coins use a bag or bottle in the cup": the cup is full at 50 coins and a bottle does not fit. 8 of 20 rows need more. Hook load rating UNVERIFIED. | `R4-39-3` | 9039 |
| The tool needs `L_mm` per row and scales the hook position with it. The procedure never explains L. Copying the S-F example for S-E gives E about 13 % low. | `R4-39-4` | 9039 |
| Step 1 picture shows jaws closing top to bottom. A bench vise closes sideways. Which two faces to grip is not said. USER CHECK. | `R4-39-5` | 9039 |
| Step 0 says weigh the hook as `extra_g`; README and the JSON say `hook_g`. A 1 g scale cannot weigh 0.2 g. | `R4-39-7` | 9039 |
| Vise jaws on the base top land on the reference dowels (4 mm proud); 4.5–6 mm free. On R3 the jaw lands on the yoke. USER CHECK. | `R4-37-2`, `R4-33-3`, `R4-35-2`, `R4-34-8` | 9037, 9033, 9035, 9034 |
| Step 4c "5 N sideways": no way given to apply 5 N or to read the result. | `R4-37-8`, `R4-35-3` | 9037, 9035 |
| Glued tabs get a set time only, then a 60 s hold at 25° and torque tests. No wait to strength. | `R4-34-1` | 9034 |
| Thin CA wicked into a through pocket can run on to the jig and cover disc. UNVERIFIED, USER CHECK. | `R4-34-2` | 9034 |
| 4b "steady by hand" was replaced by the clip method in v3c / v3d; v3b was not updated. | `R4-34-3` | 9034 |
| D2 is held together by slip fits only; the procedure turns it over and pushes along the axis. USER CHECK. | `R4-34-4` | 9034 |
| README says 473/473 PASS and "byte copies"; the working-tree log says 472/473 with one FAIL (the known held-back regression). | `R4-30-1` | 9030 |

- **Files:** the READMEs and `prep.json` of the fit-coupon versions above; `fit_coupons/tools/fit_materials.py` (`:197`, `:286`) for input guards.
- **Effort:** M. **Changes:** README text and `prep.json`; one small tool change. No CAD.

### Theme H. Step-0 placement in the collapsed intro

| Item | Ids |
|---|---|
| The step-0 checklist lands in the collapsed "Before you start" block. Step 0 shows a picture and "do the checklist above" with nothing above it. Six finger kits (11–24 checkboxes each) and table-style plans such as v9b. USER CHECK. | `R2-F1`, `R3-9038-13` |
| Step 0's parts box lists only the coloured parts, though step 0 uses rods, joints, nuts, glue and a dozen tools. Step 0b's box then asks to collect 14 parts already handled. | `R1-V4` |
| The closing "Check:" of table-style plans lands in a collapsed outro (see theme D). | `R3-9038-12` |

- **Files:** `tools/serve_docs.py` (`build_plan`, `manual_page`, `print_page`).
- **Effort:** S. **Changes:** tools only. Rule: if a README has a `prep:start…end` block, the whole block is step 0's text.

### Theme I. Parts box counting

P1-7 belongs here too.

| Item | Ids |
|---|---|
| Fasteners that are not in the CAD or drawn by the viewer are silently left out. v5a step 6 is titled "…2 tab screws…" and its box lists 3 servos. Affects GRIP-9022–9025, 9027, 9029, 9037, 9038 step 2. | `R5-B2` (cases: `R1-A5`, `R1-C1`, `R2-F8`, `R3-9038-6`, `R4-37-6`) |
| "From step N" names the step where each body was first new: three origins for one module you pick up. | `R5-B3` (also `R1-V3`) |
| Step-0 lines read "1× GRIP-0198 … ×3": the quantity counts bodies, the label has the real count. | `R5-B6` (known; seen in `R2-F7`, `R3-9038-13`, `R4-39-12`) |
| Bought parts get wrong counts and cut-off names: "1× ballast" (needs 14), "1× 4 x bump-on", no bump-ons in step 6, labels cut mid-sentence. | `R2-D8` |

- **Files:** `tools/serve_docs.py:659` (`parts_lines`), `tools/web/manual.js` (`partsLines`), `tools/manuals.py` (`mark_relisted`), `tools/build_guide_named.py` (`render_step` labels), each `fasteners.json` (a `step` field).
- **Effort:** M. **Changes:** tools, plus one field per line in about 8 `fasteners.json` files.

### Theme J. Step numbering and titles

| Item | Ids |
|---|---|
| Three numbers for one step: "4 / 13: 2 Gripper…", list "4.", README "2". "From step N" uses the README number, `?step=N` the index. | `R5-L1`, `R1-V2`, `R3-9038-17` |
| Step text shows "1." for every step: list items are rendered one at a time without `start`. 71 steps in 11 manuals. | `R5-L2` |
| Slideshow steps titled "Picture 1 …" though the text starts with a number and a bold title. 10 of 16 slideshows. | `R5-L3`, `R3-9015-4` (also `R2-F6`, `R4-17-8`) |
| Guide titles still say "0." / "0 " where the README says "0b". | `R5-B4` (known) |
| Sub-step buttons with identical labels (three times "washer M2.5 large + PT screw"). The authored key is never shown. | `R5-S1` |

- **Files:** `tools/web/manual.js` (`showText`, `subSteps`), `tools/serve_docs.py` (`render`, `build_plan`, `print_page`), guide titles in `build_guide_v5d.py`, `build_guide_v5e.py`, `desk_display/tools/build_guide_v2.py`.
- **Effort:** S. **Changes:** tools; three guide titles (pictures re-render).

### Theme K. Warnings, status lines and README rendering

P1-6 belongs here too.

| Item | Ids |
|---|---|
| The "Warning:" convention is used nowhere: 0 red boxes in 32 manuals. About 30 cautions are plain "Do not …" / "Never …" text. | `R5-CO1` (also `R1-V6`, `R1-E1`, `R2-D16`) |
| The README page of v9 shows its warning as one grey paragraph with literal "> [!WARNING] >". The banner links to that page. | `R5-DN1` |
| v8 was built and its idler sync failed: no warning in its README or manual. | `R3-9016-1` |
| v6 was built and its axes bent: README still says "not printed yet". | `R3-9012-1` |

- **Files:** `tools/serve_docs.py` (`render`, `callouts`, `do_not_build`); READMEs of `strandbeest_gripper/v8_four-bar`, `v6_mirror-legs`, `desk_display/v1_tilted-puck`, `desk_display/README.md`; per-manual wording.
- **Effort:** S. **Changes:** tools and README text.

### Theme L. Data-drift checks

| Item | Ids |
|---|---|
| Nothing notices a stale or incomplete manual: a README picture the guide does not render, a manifest older than its sources, manifest warnings, a step without text. | `R5-DR1` |
| Nothing checks that the parts-box sum per PN equals the print list + `fasteners.json`. The reviewer's script found exactly P1-7 and nothing else. | `R5-DR2` |
| `manuals.py --hw-check` is not in the pre-commit list; `build.sh` does not run `manuals.py`. | `R5-DR4` |
| A step that names CA, Loctite or epoxy should have to state a wait. | `R5-CT4` |

- **Files:** `tools/manuals.py` (new `--check`), `tools/audit.py`, `tools/prep.py`, `CLAUDE.md` (pre-commit line).
- **Effort:** S. **Changes:** tools only.

### Theme M. Performance

| Item | Ids |
|---|---|
| About half of all pose data is never drawn: ≈ 111 of 224 MB. The step-0 pose holds the whole assembly next to the laid-out copies. | `R5-PF1` |
| No gzip, no caching headers: every visit downloads everything again. | `R5-PF2` |
| First load of v5f is about 30 MB with no progress display. Times are estimates, UNVERIFIED. | `R5-PF3` |
| DESK-9001 / 9002 have one pose per step: every "next" is a 3–5 MB download, and no pose is ever freed. | `R5-PF5` |

- **Files:** `tools/manuals.py` (`export_pose`, `glb_read` / `glb_write`), `tools/serve_docs.py` (`Handler.send`), `tools/web/manual.js` (`loadPose`).
- **Effort:** S + S. **Changes:** tools only.

### Theme N. Tablet and viewer handling

All from the code; USER CHECK on the real tablet first.

| Item | Ids |
|---|---|
| 3D view and parts box / text are never on screen together on any touch device. | `R5-TB1` |
| The page is hard to scroll with a finger on the 3D view. | `R5-TB2` |
| Timer button about 20 px high; the rest of the tablet layout uses 44 px. | `R5-TB4` |
| Sub-step bar wraps: 5 sub-steps take about 220 px between the 3D view and the parts box. | `R5-S4` |
| Font sizes 12–14 px in many places at arm's length. | `R5-A2` |
| Camera goes under the model and back with no cue (v9 steps 5–7, v9b steps 7–9); the cue tests yaw only. | `R5-C1` |
| No "start a new build": a second build means unticking up to 15 steps and 50 tasks by hand. | `R5-T1` |

- **Files:** `tools/web/manual.js` and its CSS, `tools/web/workshop.js`.
- **Effort:** M. **Changes:** tools only.

### Theme O. Timers

| Item | Ids |
|---|---|
| A timer does not ring when the tablet sleeps, and dies on reload. The longest waits (20 min Loctite, 15 min epoxy) are the ones in use. | `R5-CT1` (known in part) |
| Glue steps with no stated wait get no timer: v5d/e/f MCP dowels, v3b glued tabs. | `R5-CT4`, `R1-S10`, `R4-34-1` |

- **Files:** `tools/web/manual.js`, `tools/web/workshop.js`, `tools/serve_docs.py` (`TIME_RE`, `timers`); the READMEs named in themes A and G.
- **Effort:** S. **Changes:** tools and README text.

### Theme P. Print page

| Item | Ids |
|---|---|
| README pictures that are not guide pictures are dropped: the v9 step 4 top view, and the whole hook step of GRIP-9039. | `R5-PR1`, `R4-39-2` |
| The numbering problems of theme J show on paper too. | `R5-L1`, `R5-L2` |
| Print parts box uses the 3D per-PN colours, not the picture's colours (known; P3 as `R5-B11`). | known |

- **Files:** `tools/serve_docs.py` (`print_page`, `step_colours`, `parts_box_html`).
- **Effort:** S. **Changes:** tools only.

## 5. P3 findings

### Finger v5a–f (R1)

| Id | Manual | What |
|---|---|---|
| `R1-S13` | v5d/e/f | Socket cut instruction hard to follow; say "cut 3.25 off the shank end, 15.75 overall" |
| `R1-S14` | v5d/e/f | Hardware count leaves out the 5 M2 lock nuts and the M2 rod |
| `R1-S15` | v5d/e/f | Insertion check reports the first free side, not the side the plan pushes from; frame not included |
| `R1-S16` | v5d/e/f | Steps push with "a Ø3 rod"; no punch in the tools line |
| `R1-S18` | v5d, v5e | Levers fade in; arrows only on the screws |
| `R1-S19` | v5d/e/f | "Rods are not touched again until step 10": the curl rod is used in step 1 |
| `R1-F8` | v5f | Each swap re-drives M2 screws into 1.95 mm of tapped PLA; thread wear not listed |
| `R1-F9` | v5f | Step-0 picture colours parts by test-fit, not by amount of work |
| `R1-D2` | v5d, v5e | PT screw tool shown as "screwdriver ?" |
| `R1-E1` | v5e | Key cautions are plain sentences, not "Warning:" lines |
| `R1-A2` | v5a | Which horn goes on which servo is implied by name only |
| `R1-A3` | v5a | "Done" has no control mapping; spec wording conflicts with v5f |
| `R1-A4`, `R1-B2` | v5a, v5b, v5c | M1 pin arrow drawn at the straight pose |
| `R1-A5` | v5a | 9 screws not in the 3D view or parts box |
| `R1-B1` | v5b, v5c | Gel CA, then lug pins across the same knuckle with no wait |
| `R1-B3` | v5a–f | Known: proximal fades in around a still crank |
| `R1-C1` | v5c | Screw step shows the base and one arrow, no screws or inserts |
| `R1-V3` | v5d/e/f | "From step 2" for what is the whole finger from 4b |
| `R1-V5` | v5 | No consumables (CA, thread locker) in the parts box |
| `R1-V6` | v5 | No "Warning:" or "Check:" line on any of the six |
| `R1-V7` | v5 | Only step 0 gets timers |

### Desk and older finger (R2)

| Id | Manual | What |
|---|---|---|
| `R2-D9` | DESK-9002 | Step 0 / 0b still read as a to-do after the coupon result was recorded |
| `R2-D10` | DESK-9002 | No "how to open it again"; v1 had the paperclip sentence |
| `R2-D11` | DESK-9002 | Step 7 title says "cables in the grooves"; no cable drawn, nut gone |
| `R2-D12` | DESK-9002 | Paperclip reach with the puck docked not verified. USER CHECK |
| `R2-D13` | DESK-9002 | "USB-C cable" should say data cable |
| `R2-D14` | DESK-9002 | Step 3 arrow horizontal; text says along the display axis |
| `R2-D15` | DESK-9002 | No seating check before the cover goes on |
| `R2-E2` | DESK-9001 | Old manifest: come-apart step, no groups; cheapest is to serve v1 as a slideshow |
| `R2-E4` | DESK-9001 | "Which one is BOOT is NEEDS CHECK": v2 has the answer |
| `R2-F7` | finger v3, v4a–c | Boilerplate hole check printed for pins |
| `R2-F8` | finger v3, v4a, v4c | Optional horn screw only in the servo paragraph, not in the step |
| `R2-F2` | finger v4b | Picture title says PIP link; text says DIP link |
| `R2-F3` | finger v4b | Kit was skipped; README and index show it like its siblings |
| `R2-F4a`, `R2-F4b` | finger v1, v2 | Old picture standard; cords not drawn; highlighted part hidden |
| `R2-F9` | finger v1 | No "centre the servo" before the spool screw |
| `R2-F5` | finger v2 | Status says "not printed"; it was built |
| `R2-F6` | finger v2 | Slides titled "Picture N", off by one; step 1's text is "Base." |

### Strandbeest and grasp (R3)

| Id | Manual | What |
|---|---|---|
| `R3-9038-9` | v9b | "Turn the horn by hand": the horn is not reachable; turn crank A1 or the jaws |
| `R3-9038-10` | v9b | Hub shaft must find A1's double-D first; A1 can sit off-centre |
| `R3-9038-11` | v9b | Cranks B1, A2, B2 have no push arrow; they fade in |
| `R3-9038-14` | v9b | Step 1b does not say which of 4 positions, or where the servo comes from |
| `R3-9038-15` | v9b | Alternative step 1b counts in the progress (same as `R5-T2`) |
| `R3-9038-16` | v9b | Idler orientation ("counterbore up") not said |
| `R3-9038-18` | v9b | Tools line shows provenance text to the builder |
| `R3-9038-19` | v9b | Nut-driver room 0.5 mm to each gusset. USER CHECK |
| `R3-9038-20` | v9b | Step 1b picture: baseplate drawn over the axes caption |
| `R3-9038-21` | v9b | No "how to take it off again" |
| `R3-9026-1` | v9 | Overview table still presents v9 as a normal version |
| `R3-9026-2` | v9 | Step 2 animates screws that cannot go in (known) |
| `R3-9019-6` | v8b, v8 | Press pins pushed through while the coupler hangs free; support not said |
| `R3-9019-8` | v4b–v8b | Sorting-sheet page pictures not embedded |
| `R3-9019-9` | v8b, v8 | Generic check text on pins where it cannot apply |
| `R3-9016-2` | v8 | Step 1 has no "idler must not lift" check |
| `R3-9014-3` | v7 | "As v6" three times; top view too small |
| `R3-9014-4` | v7 | Legs mounted in step 5 are drawn grey |
| `R3-9014-5` | v7 | "Take the top plate off": no release order |
| `R3-9012-2` | v6 | "As in v4b" reference not needed |
| `R3-9011-1`, `-2` | v5 | Refers to v4b for the idler shift; no line on what came next |
| `R3-9009-1` | v4b | Status "not printed" though built and working |
| `R3-9009-2` | v4b–v7 | "Steps 2–6" is one slideshow step with 5 pictures |
| `R3-9009-3` | v4b | Old picture style |
| `R3-9015-5` | grasp | "D30. Same steps": cell swap and second dowel pair not spelled out |
| `R3-9015-6` | grasp | "30 min hold" gets no timer |
| `R3-9015-7` | grasp | Tools line prints generator provenance |

### Test kits (R4)

| Id | Manual | What |
|---|---|---|
| `R4-39-8` | 9039 | Measured gauge gap recorded nowhere; tool uses 2.0 |
| `R4-39-9` | 9039 | Test takes about 3.3 h + 2.4 h; not stated |
| `R4-39-10` | 9039 | Fill both bores evenly, free height, gentle coins: not said |
| `R4-39-11` | 9039 | In 3D the cup flies down through the strip. USER CHECK |
| `R4-39-12` | 9039 | GRIP-0316 left grey though it has prep work |
| `R4-39-13` | 9039 | Vise jaws and thread loop listed as parts to collect |
| `R4-39-14` | 9039 | "Loaded face" never defined |
| `R4-39-15` | 9039 | Results table: only specimen A, wrong header for S-Z |
| `R4-39-16` | 9039, 9037 | Two definitions of the 10° reading, 1.5–3 % apart |
| `R4-39-17` | 9039 | 30 s / 60 s dwells get no timer |
| `R4-37-3`, `R4-35-5` | 9037, 9035 | Dowel bottomed at 5.3 stands 4.7 proud, not 5.0 |
| `R4-37-4` | 9037 | Press the pin with the coupon flat, so no force goes into the leaves |
| `R4-37-5` | 9037 | Three parts with prep work left grey |
| `R4-37-6` | 9037 | Dowels already in the yoke listed as two lines to collect |
| `R4-37-7` | 9037 | BOM counts one set; README says build two |
| `R4-37-9` | 9037 | "1.4 kg steadied by hand" adds an unknown side force. USER CHECK |
| `R4-33-2` | 9033 | Stops figure used as the slide for steps 5 and 6 |
| `R4-33-4` | 9033 | 60 s hold and 10 s reading get no timer |
| `R4-33-5` | 9033 | No dwell before reading θ |
| `R4-35-4` | 9035 | Picture title "R3 step 1b", text "R3 step 1" |
| `R4-35-6`, `R4-34-9` | 9035, 9034 | Slideshow only; docs script has no `--steps` mode |
| `R4-34-5` | 9034 | Picture shows top-face up; text glues from the bed face |
| `R4-34-6` | 9034 | "Alternative: epoxy before step 1" stands at the end of step 2 |
| `R4-34-7` | 9034 | Procedure "same as v3", outside the build plan |
| `R4-30-2` | 9030 | "Bump end" means two different sides |
| `R4-30-3` | 9030 | 8-step test outside the build plan |
| `R4-30-4` | 9030 | Manual key is the folder name; README title has no PN |
| `R4-17-4` | finray v2 | Knob press is bench work in step 2; tools missing |
| `R4-17-5` | finray v2 | "See above" points outside the build plan |
| `R4-17-6` | finray v2 | 4 nuts for 10 pockets |
| `R4-17-7`, `R4-18-3` | finray v2, v2b | "Pin fit" check on a pinion that has no pin |
| `R4-17-8` | finray v2 | Old picture style; "Picture N" titles |
| `R4-17-9`, `R4-18-4` | finray v2, v2b | "Done." with no function check |
| `R4-18-5` | finray v2b | `R4-17-2` and `R4-17-3` apply here too |

### Viewer features (R5)

| Id | What |
|---|---|
| `R5-S2` | Step-0 sub-steps highlight a part; the checklist does not follow |
| `R5-S3` | Rod bench step: 14 bodies only fade in. USER CHECK |
| `R5-S5` | Fasteners always after all parts; cannot be ordered earlier |
| `R5-L4` | Thumbnails may all look alike. USER CHECK |
| `R5-L5` | Back / next wrap round at the ends |
| `R5-L6` | Manifest warnings and age never shown |
| `R5-D1` | Browser Back leaves the manual instead of going one step back |
| `R5-D2` | Sub-step link index shifts when a guide adds a part |
| `R5-T2` | Progress counts the alternative step 1b |
| `R5-T3` | ✓ marks done but does not go on; done shown by colour only |
| `R5-B5` | Step number falls back to the index for titles without a number |
| `R5-B7` | Box line shows PN + file slug, not the readable name |
| `R5-B8` | Only fastener tools are derived; step-0 tools line cut at 180 characters |
| `R5-B9` | Long legend repeats the box and pushes the text down. USER CHECK |
| `R5-B10` | DESK-9002 fit coupon drawn as placed, so in no parts box |
| `R5-B11` | Print uses per-PN colours, not the picture's (known) |
| `R5-F2` | v9b step 2 shows path 1's screws even if you built 1b |
| `R5-F3` | "(illustrative)" repeated on every fastener line |
| `R5-C2` | "Model turned 140°" cue between step 0 and 1 though it is another scene |
| `R5-C3` | Cue on 5–6 steps in a row (v3, v4a–c) |
| `R5-C4` | Zoom to part is one-shot; ghost state lost on reload |
| `R5-C5` | Ghost may show sorting artefacts. USER CHECK |
| `R5-C6` | Mouse wording on touch screens |
| `R5-TB3` | Desktop control row stays above the bottom bar |
| `R5-TB5` | ▲ ▼ act as back / next where there are no sub-steps |
| `R5-TB6` | Old tablet browser: no slideshow fallback. USER CHECK |
| `R5-K1` | Latent: task key includes the last heading |
| `R5-K2` | 807 blue "Check:" tags; the tag stops meaning anything |
| `R5-CT2` | Seconds not matched by the timer rule |
| `R5-CT5` | Clicking twice starts two timers |
| `R5-PR2` | Print step tick is an empty square, not the done state |
| `R5-PR3` | No PN, date, commit or page number on printed pages |
| `R5-PR4` | Sorting sheet not part of the print |
| `R5-DN2` | Banner loses its link to v9b |
| `R5-DN3` | Only exact "Do not build" wording is detected |
| `R5-A1` | Contrast: white on green 2.7:1 |
| `R5-A3` | Keyboard gaps (rows not focusable, Esc, modifiers) |
| `R5-A4` | No `lang`, no `aria-label`, no reduced-motion |
| `R5-PF4` | Servo internals 93 k triangles; balls 21 k each |
| `R5-PF6` | `preserveDrawingBuffer` on for everyone |
| `R5-DR3` | Title number vs README number not checked (9 mismatches today) |

## 6. USER CHECK list

### Real parts

| # | What to look at | Ids |
|---|---|---|
| 1 | M2 L19 ball joint: head diameter (drawn 7.5), collar size, socket material, does the ball slide on a Ø2 dowel | `R1-S1`, `R1-S9` |
| 2 | Does a reamed Ø3.0 H7 hole let an m6 dowel turn (coupon GRIP-0228) | `R1-S12` |
| 3 | v5f: can the horn hub screws be reached with the rods on; which way up a servo sits in its pocket | `R1-F10`, addition 13 |
| 4 | v5e: can the finger be fitted to GRIP-0280 on the bench and lowered in as one unit | `R1-S11` |
| 5 | PT 2.5 screw drive | `R1-D2` |
| 6 | Desk board: which connector is P2, SH1.0 plug height and lead direction, does the cover close over it | `R2-D2` |
| 7 | Desk unit: does the puck stay in while the plug goes in; two paperclips behind the docked puck; nut reach through the pod | `R2-D5`, `R2-D12`, `R2-D6` |
| 8 | v9b: roll-horn orientation, stock screw sizes, can an M2 screw drop into the access bore, does a Ø8 nut driver fit between the gussets | `R3-9038-5`, `-7`, `-19` |
| 9 | v7: J1 press fit | `R3-9014-2` |
| 10 | Grasp: does the cell drop in between pre-pressed dowels | `R3-9015-2` |
| 11 | Coupons: do the 14 × 8 mm side faces hold in the vise; does the grip hold 14 N with the jaws beside the dowels | `R4-39-5`, `R4-37-2` |
| 12 | v3b: does CA run through the pocket; does D2 stay together when turned | `R4-34-2`, `R4-34-4` |
| 13 | v3d: can 1.4 kg stand on the lever end steadied by hand | `R4-37-9` |

### Browser / tablet

| # | What to look at | Ids |
|---|---|---|
| 1 | Tablet, portrait and landscape: 3D view and parts box together? Can you scroll with a finger on the 3D view? | `R5-TB1`, `R5-TB2` |
| 2 | Start the 20 min timer in GRIP-9031 step 0, let the tablet sleep: does it ring? | `R5-CT1` |
| 3 | v5f over Wi-Fi: seconds until step 0 shows, and step 1 | `R5-PF3` |
| 4 | GRIP-9038 steps 7 → 8: is the view from below clear without a cue? | `R5-C1` |
| 5 | Desk v2: do the parts stop short of their seats? | `R2-D4` |
| 6 | Finger v3 / v4a–c: is step 0 empty with the checklist in the collapsed intro? | `R2-F1` |
| 7 | v5f steps 3, 5, 6, 8, 9 and v9b steps 1, 3, 5, 11: animation, fastener positions | `R1-V8`, `R5-F1` |
| 8 | Ghost on v5f step 9: flicker or wrong overlap? | `R5-C5` |
| 9 | Print GRIP-9031 to PDF: page breaks, swatch colours, step-0 length | `R5-PR5` |
| 10 | Step-list thumbnails: can you tell the steps apart? | `R5-L4` |
| 11 | Click "next" with the mouse, then press space: pause only, or also a step on? | `R5-A3` |
| 12 | GRIP-9039 step 2: does the cup fly through the strip? | `R4-39-11` |

## 7. Ranked additions

Merged from the five reviewers' lists, ranked by value against effort.

| Rank | Addition | Value | Effort | From | Depends on |
|---|---|---|---|---|---|
| 1 | `manuals.py --check`: pictures both ways, staleness, parts-box sum vs BOM, title numbers; in the pre-commit list and `audit.py` | High: nothing notices a stale or incomplete manual today | S | R5-1 | – |
| 2 | Step 0 = the whole prep block in the 3D and print pages | High: six manuals show an empty step 0 | S | R2-4 | – |
| 3 | One step number everywhere, `<ol start>`, slideshow titles from the text | High: daily confusion | S | R5-7, R4-7 | – |
| 4 | Parts box complete: fasteners per step from `fasteners.json`, bought parts with quantities, ball / socket roles, consumables, helper bodies as tools, a stub for screws of unknown length | High: 8+ manuals get a complete box without 3D work | S–M | R5-3, R2-3, R1-10, R4-6, R3-7 | 1 checks it |
| 5 | Strip never-drawn bodies from the glb, gzip, ETag | High: v5f first load about 30 → 5 MB | S + S | R5-2 | – |
| 6 | Timers that survive sleep and reload, keep the screen on while one runs, seconds and dwell timers | High on a tablet | S | R5-4, R4-3 | – |
| 7 | Status badge per manual from one README line, plus blockquote / `[!WARNING]` rendering on `/view` | Medium–high: v1 desk, v4b, v6, v8 look buildable | S | R2-5, R3-8, R5-8 | – |
| 8 | Test procedure as manual steps; "Check" as a first-class step type | High for 6 test kits and for mid-build checks | M (S for check steps) | R4-1, R3-2 | – |
| 9 | Glue-step wait times and "Warning:" lines across the READMEs | Medium: gives timers and red boxes | S | R1-11 | 6 for the timers |
| 10 | v5f "Test both" section with a combined BOM | Medium–high: the test-both plate is being printed | S | R1-5 | – |
| 11 | Dowel map: one generated table of all 13 dowels (size, hosts, side, stop depth) | Medium: fixes three findings from one source | S–M | R1-3 | – |
| 12 | Printed rod gauge (three pin pairs at the rod lengths, axes at 90°) | High for v5d/e/f: removes `R1-S1`, `S3`, `S8` | M, CAD, new part number | R1-1 | real ball joint measured |
| 13 | v5f "zero by clamping" (horns have no teeth) | Medium | S–M | R1-2 | USER CHECK screw access |
| 14 | Wiring step type: pin table or diagram as a step | Medium: desk v2 and grasp hub box | S text, M picture | R2-2, R3-10 | P1-5 for the desk |
| 15 | "Start a new build" reset, resume at the first unticked step | Medium | S | R5-6 | – |
| 16 | Tablet layout: two columns in landscape, capped stage height, compact controls | High if a tablet is used | M | R5-5 | USER CHECK on the tablet |
| 17 | Seated end pose for exploded-picture guides | Medium: every desk step ends in the air | M | R2-1 | – |
| 18 | Port `build_guide_v8.py` to `render_step`; `--steps` mode for the three docs scripts | Medium: v8b is next on the bench; v3c is the kit you liked | M + S each | R3-1, R4-5 | – |
| 19 | Take-apart / service section, with "how to release a snap barb" | Medium: v8 → v8b conversion, desk, v9b | S | R2-8, R3-5 | – |
| 20 | prep improvements: item kinds per mechanism fit, a check that Fit bullets are referenced in a step, highlight derived from the items, "Before you print" box | Medium | S–M | R3-3, R4-8, R1-7 | – |
| 21 | Verifier lines: insertion side = guide push direction, paperclip path with base, SH1.0 lead envelope, generated step-0 numbers; `fit_materials.py` input guards | Medium | S–M | R1-8, R2-9, R4-9 | P1-5 for the lead |
| 22 | Self-contained v3d procedure with pose pictures; clamp picture per test pose | Medium: the printed kit | M | R4-2, R4-10 | 8 |
| 23 | Servo bring-up / commissioning step or script | Medium | S–M | R1-9, R3-9 | – |
| 24 | Per-step poses, second view per step, helper bodies that persist | Medium | M each | R1-6, R2-6, R2-7 | – |
| 25 | Stepped punch with depth shoulders 2.85 / 4.0 / 1.0 | Medium | S, CAD, new part number | R1-4 | – |
| 26 | Timing marks on the gears + a timing picture | Medium | M, CAD (X2 of 4 cranks + idlers) | R3-4 | – |
| 27 | Alternative steps as a choice (on the arm / on the tester) | Low–medium: one case today | M | R3-6 | – |
| 28 | "What it should look like now" check picture per step | Medium | S | R5-10 | 9 |
| 29 | Data-entry form for `measurements.json` | Medium | M | R4-4 | 21 |
| 30 | Bag / tray view; print header with PN, date, commit, QR; notes per step; pose LRU + progress bar + slideshow fallback; export of ticks | Low–medium | S each | R5-11 … R5-15 | 1, 15 |
| 31 | Mechanism motion on the "Done" step | Medium–high for understanding | L | R5-9 | 5 |
| 32 | B / R debossed beside the paperclip holes (DESK-0005 X2) | Low | S, CAD | R2-10 | – |
| 33 | Housing for the relay + breadboard side of the e-stop module | Scope gap in the vault BOM | L, CAD | R2-11 | – |
| 34 | Port finger v1 / v2 guides to `render_step` | Low; only if still wanted | L | R2-12 | – |

## 8. Proposed fix bundles

Each bundle can ship on its own. Recommended order as numbered.

### Bundle 1. Stop wrong builds: P1 text and banners

- **Content:** P1-1, P1-2, P1-3 text in v5d / v5e / v5f; P1-6 banner on desk v1; warnings on v8 and v6 (theme K); P1-4 wiring text for desk v2 as far as it can go without P1-5.
- **Kind:** README text and `prep.json` only. Effort S.
- **Needs from you:** measure a real ball joint (which figure goes in P1-1). Look at the desk board (P1-5) before the wiring step is final.

### Bundle 2. Viewer correctness

- **Content:** themes H (step 0), I (parts box, with P1-7), J (numbering), L (`manuals.py --check`), K's rendering part (`R5-DN1`), O (timers), P (print). Additions 1–4, 6, 7.
- **Kind:** tooling only (`tools/serve_docs.py`, `tools/manuals.py`, `tools/web/manual.js`, `tools/audit.py`, `CLAUDE.md`), plus a `step` field in `fasteners.json` files. Effort M.
- **Needs from you:** nothing.

### Bundle 3. Manual text per product

- **Content:** themes A and B (finger), C text (desk), D (v9b), E (strandbeest, grasp, finray), the "Warning:" and glue-wait lines.
- **Kind:** README text and `prep.json`. No tooling. Effort M–L, can be split per product branch.
- **Needs from you:** the real-part checks 1–5 and 8–10 from section 6 decide some wording. Decide the v5f order (manual base first is recommended by R1).

### Bundle 4. Test kits

- **Content:** themes F and G; additions 8, 22, the `fit_materials.py` guards.
- **Kind:** README text, `prep.json`, a `build_plan` rule, two or three new step pictures. Effort M.
- **Needs from you:** how you clamp the coupons (vise or board), so the text matches.

### Bundle 5. Pictures, performance, tablet and geometry — needs your decisions

- **Content:**
  - Guide re-renders: titles "0b" and 35°, rod layout, "Done" camera, desk step 6 split, seated pose, v8 guide port.
  - Theme M (performance) and theme N (tablet).
  - Geometry decisions:
    - v9b: servo-screw counterbores cross the access bore (`R3-9038-7`). Warning only, or move the bores?
    - Desk v2: path and height of the SH1.0 lead under the cover (`R2-D2`).
    - Rod gauge and stepped punch (new part numbers).
    - B / R deboss on DESK-0005.
    - Timing marks on the gears.
- **Kind:** guides and tools; CAD for the geometry items. Effort L. Performance (S) can be pulled forward into bundle 2 if wanted.
- **Needs from you:** the tablet checks in section 6 before the layout work; a yes or no on each geometry item.

## 9. Clean / good

- **Coverage:** in all six v5 finger manuals every printed part appears in exactly one step at its quantity, and every `fasteners.json` line is used (`R1`). Same for the strandbeest kits, grasp and finray v2 (`R3`, `R4`).
- **Checks pass:** `manuals.py --hw-check` 0 mismatches, `prep.py --check` ok, `printlist.py --check` ok. All 32 manual and print pages render.
- **Clean manuals:** finger v5b and v5c; finger v3, v4a, v4c; strandbeest v4b and v5; pad tests v2 (procedure).
- **v5d:** bench order is right; every dowel goes in before its access closes; step 0 is thorough.
- **v5e:** step text is self-contained; flexure before levers with the reason; function check after the screws.
- **v5f:** the swap section is exact; servo IDs and centring are in step 0; tab screws go in before the horns cover them.
- **Desk v2:** lens-fit story is consistent; step order is buildable; move-with groups present.
- **v9b:** order housing → servo → hub → bench module → module on is right and explained; pins-early convention kept.
- **v9:** the "Do not build" banner works on the manual, print page and index.
- **v8b:** step 1 has a real acceptance line; the gear timing text is good.
- **Fit coupons v4:** tick zero, hook positions, label side and flip direction agree between README, pictures and the verify log; the tool refuses unknown keys and weak fits.
- **Viewer:** deep links and tick hashing are sound; task ticks are shared correctly across README, manual and print (756 checkboxes); parts-box sums match for every PN except the ball joints; auto-grouping of sub-steps is sensible on all 191 steps; render-on-demand works.
