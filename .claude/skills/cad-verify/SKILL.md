---
name: cad-verify
description: Verifier rules for this CAD repo: SolidCraft joint.sweep / inspect.clearance / motion-link pitfalls, unchecked pairs, sweep budgets, asserting result counts, feature warnings, renames. Load before writing or running a verify_*.py script, a clearance or sweep check, or judging whether a CAD check really passed.
---

# Verifying and inspecting CAD

Rules moved verbatim from the repo CLAUDE.md (2026-12-06); add new lessons of this kind here, not in CLAUDE.md. Repo rules (layout, naming, hard limits) in CLAUDE.md still apply. The required verification loop itself stays in CLAUDE.md.

- **A joint on the driven side of a motion link (`joint.screw`, `joint.rack_pinion`, `joint.gear` b) ignores `joint.drive`/`motion.trace` on itself, silently.** Drive the source joint, and make the verifier assert that the motion really happened (range reached), not just that nothing collided (finray, 2026-11-08).
- **`pin_slot`: the slot axis belongs to `a`.** Put the part with the slot first, or the slot turns with the pin's part (v6 jaw turned 38.6°).
- **Motion-link signs:** a wrong `reverse` flag looks perfect at the as-built pose and only shows once driven, as teeth overlapping. Always run the mesh clearance check at several driven positions.
- **`inspect.clearance` "unchecked" pairs are not "clear".** Pins in holes often come back unchecked (kernel intersect failed). The verifier must count them and fail on any it doesn't expect (v4b's J1 press fits were silently unchecked).
- **A new gear in the gear layer:** re-check every pin head / barb that sits under the lowest link; pin-vs-all clearance at 12 angles catches it (v5: J3 heads vs the z60 idler; v3b's screws were never checked).
- **Kernel boolean failures that depend on position:** overlap joined features generously (0.3 mm into a wider feature, same final shape), not by 0.01 mm.
- **A join after a hole fills it (v7 GRIP-0070, 2026-11-15):** a boss joined after a bore closed the wheel pin hole; the pin-vs-all check at 12 angles found 3.6 mm³ overlap. Re-cut every bore after any later join over it. Also: `joint.sweep` tessellation under-reports tight bearing gaps (0.045 vs exact 0.200); confirm with `inspect.clearance` before calling it a collision.
- **A sweep never checks one `occurrences` group against itself.** A driver and its follower in the same group (cam plate + slider, finray v2 2026-11-17) leave the boss-in-slot contact unchecked: give every moving pair its own sweep, one part as `occurrences`, the other in `against`.
- **Exclusions in a sweep need a reason in the label.** A rigid CAD model can't bend a TPU finger: in finray v2's pull check the inner pin moving through its boss is expected, so it's left out and said so.
- **`joint.sweep` has work budgets.**
  - Leave vendor STEPs and dense gear meshes out of big sweeps.
  - Split `occurrences`/`against` into chunks (gears 2 at a time, other parts 8).
  - Check gear meshes statically: `joint.drive` steps plus `inspect.clearance` over one tooth pitch.
- **Verify scripts assert result counts.** A `zip()` over a short result list or an empty trace passes silently. Generate the verify script from the same generator, never with hard-coded coordinates.
- **Check feature warnings in the GUI** (`inspect_design` over the bridge); `eval` doesn't show them. A join that only touches a face doesn't fuse, so make joined features overlap.
- **Renames and moves:** rebuild afterwards and compare every body's volume with the volumes from before.
- **Reloading in the GUI:** opening a file that is already open just switches to its tab. Ask the user to close it (without saving) first.
- **Check every pin's way in, not only its seat** (user 2026-12-07, building v5b: "at step 2 there is no way to put the pins from the outside"): GRIP-0200 X1's outer wall covered the top 0.9 mm of the Q pins' path, and clearance / sweep / interference checks of the parts *in place* all passed. `tools/insertion.py` sweeps each pin's cross-section (round minus flats, 0.05 margin) from its seat out along its axis and ray-casts the STLs (all exports in the assembly frame at the straight pose). Record the pins by wrapping the generator's pin helpers (example: `articulated_finger/tools/verify_v5.py`, `_rec` / `INS_ORDER`) and check each pin **against only the parts present at its build-plan step, in the pose the step says**: tested against the full assembly, D1 (fitted on the bench first) and the curl K pin (blocked only once the short rod is pinned) failed falsely, and M1 turned out to fit only with the middle curled 30 … 50°, which went into the build plan text.
