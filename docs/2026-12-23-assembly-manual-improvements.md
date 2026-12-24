---
title: "Animated assembly manuals: improvement research"
type: research
created: 2026-12-23
updated: 2026-12-23
tags: [cad, assembly-instructions, 3d-printing, three-js, ux, build-plan]
aliases: ["Assembly manual improvements", "Assembly instruction UX", "Manuals viewer research"]
cssclasses: [research-page]
status: active
research_depth: medium
source_count: 14
prerequisites: ["[[research/2026-11-06-cad-rapid-prototyping-3d-printing]]"]
---

> [!info] Scope
> Research for the local `/manuals` viewer in the cad_models repo (`tools/manuals.py`, `tools/serve_docs.py`, `tools/web/manual.js`). Research only: nothing built. Checked by the orchestrator against the code: the v5f step 11 title mismatch (guide "same way = flex" vs README "same way = sway"), `fasteners.json` `where` is free text, `?step=N` exists, only bodies with a push move (`manual.js:203-216`). Repo copy: `cad_models/docs/2026-12-23-assembly-manual-improvements.md`.


Research only: no code, CAD or export was changed, and no SolidCraft command was run. Nothing was viewed in a browser: every statement about the current viewer comes from reading the code and manifests.

Effort: **S** = one file, roughly under 100 lines. **M** = 2 to 4 files, roughly 100 to 300 lines. **L** = touches many guides or needs per-version data. These are estimates, not measurements.

## (a) Current system

### Pipeline
1. A guide script calls `render_step(sc, png, allb, title, placed, new, labels, pushes, camera, drive)` (`tools/build_guide_named.py:146`). With `BUILD_GUIDE_RECORD` set it writes one JSON line per step and renders nothing (`:156-161`).
2. `tools/manuals.py` runs the guides in `GUIDES` (`:42-59`), adds step 0 (`:231-247`, `:258-271`), exports one glb per distinct pose (`:178-193`, `:303-330`), tags nodes with `extras.body` and writes `manifest.json` (`:331-348`). The arrow tail and fly-in travel come from the part bbox (`:223-228`).
3. `tools/serve_docs.py` takes step text from the README "## Build plan" at request time (`:204-274`), embeds manifest + HTML (`:345-382`) and serves `/web/` and `/manual-data/` (`:432-440`). It is read-only.
4. `tools/web/manual.js` draws the page (three.js vendored).

### What the viewer already does (`tools/web/manual.js`)
| Feature | Where |
|---|---|
| Step dropdown, back / next / play / replay / auto-play all | `:248-265` |
| Keys: left, right, space | `:266-271` |
| Link to a step: `?step=N&t=S` (read once at load, URL not updated after) | `:331-336` |
| Old parts grey, new parts in legend colour, fly in along the push arrow (1.1 s each, staggered), or fade in if no push | `:195-246` |
| Per-step camera, orbit, reset view, axis inset | `:166-173`, `:263`, `:273-299` |
| Toggle to the README picture | `:260-262` |
| Legend: one line per body instance | `:28-35` |

So "next/back keys" and "link to a step" exist in basic form. Missing: sub-steps, scrubber, thumbnails, resume, ticks, parts quantities, touch layout, print view.

### Problems found while reading (worth fixing whatever you pick)
1. **Sub-assemblies come apart in the animation.** Only bodies in `new` with a push move (`manual.js:205-216`); the rest of their group stays still, grey.
   - Desk v2 step 3: the bezel flies into the base while the back cover, board and lens stay where they are (`build/manuals/DESK-9002/manifest.json:248-298`).
   - v5f step 5: only each servo's top case is pushed; its other bodies are in `placed` (`articulated_finger/tools/build_guide_v5f.py:83,99`).
   - v5d/v5f "finger into the fork": only the proximal and two dowels move (`build_guide_v5d.py:69-72,111-125`).
   - v9 step 10: only the top plate has the push for the whole module (`strandbeest_gripper/tools/build_guide_v9.py:124-134`). The cad-build-plan skill already notes this gap.
2. **Wrong text in v5f step 11.** The guide title says "K0 + K1 same way = flex, opposite = sway" (`build_guide_v5f.py:44`). The README says the same way is sway and opposite is flex (`v5f_metal-servo/README.md:54-58` and `:307`). The manual shows the guide title.
3. **Colours repeat after 8 parts** (`build_guide_named.py:36,155`). v5f step "rods" has 15 new bodies, so a colour no longer identifies one part.
4. **Step 0 checklists show literal `[ ]`.** `serve_docs.render` has no task-list syntax (`serve_docs.py:120-130`).

### Fasteners today
- `fasteners.json` is `{note, lines: [{qty, where, items[], approx?}]}` (`tools/printlist.py:20-26,125-153`). **`where` is free text: no positions, axes or step numbers.**
- Coverage in 3D differs per product:
  - **Already bodies in the assembly:** v5d and v5f finger hardware (dowels, ball joints, rods, nuts; screws and washers in the v5d guide steps), see `build/manuals/GRIP-9036/manifest.json` and `build_guide_v5d.py:64-80`. v5d even places them from the generator (`gen_v5d.py:188-191`, `vm.place(key, name, position, axis)`).
  - **Not in 3D:** e.g. v9 "4 x M3x10", "2 x M3x12 + nuts" (only in titles and labels, `build_guide_v9.py:99-131`); v5f servo horn and tab screws (`build_guide_v5f.py:32-37`).
  - No fasteners at all: e.g. desk v2 (`desk_display/v2_lens-fit/fasteners.json`).
- `base/` hardware models are **our own simplified models, not vendor files**: threads not modelled, button head drawn as a cylinder (`tools/gen_base_hardware.py:13-16`, `base/iso7380_screw-m2/SOURCE.md`). M3 screws, M3 nut, the servo screws and heat-set inserts are not in the `base/README.md` table.
- `fasteners.json` for v5d (and, per its README, v5f) is **generated**, so hand-added positions there would be overwritten (`gen_v5d.py:480-497`).

### Data size
One pose glb is 4 to 14 MB (GRIP-9036: 14.3 + 13.0 MB); DESK-9002 has 9 poses. Sub-steps, scrubbing and viewer-side hardware need **no new exports**. Load time on a tablet is UNVERIFIED.

## Design principles from research

Agrawala et al. 2003 (read: pages 1 to 3 of the paper):
- Action diagrams (part shown separated, with how it goes on) beat diagrams of the finished state.
- One significant part per diagram; several small ones (fasteners) may share one.
- Parts of a group go on together or one right after another.
- All new parts must be visible; for a symmetric group, one visible instance can be enough. Keep some earlier parts visible for context.
- Too many diagrams is tedious: show a repeated operation in detail a few times, then stop.
- Orientation should be natural and show the important features.

Implications here: sub-steps should be **optional** (full step plays as now), identical fasteners should form **one** sub-step with "×4", and camera changes should be shown, not jumped.

Heiser et al. 2004 reports about 35 % less assembly time and 50 % fewer errors with instructions built on these principles (from a search summary, not read in full). An aviation job-card pilot reports about half the errors with 3D cards and no significant time difference (search summary; which result URL is its source is UNVERIFIED).

## (b) Improvements

### 1. Correct motion and text (move-with groups)
- **Brings:** sub-assemblies move as one; no more misleading animation.
- **Fit:** optional record-only argument `groups={leader_body: [followers]}` on `render_step` → `_record` → `manuals.py` manifest → `manual.js` gives followers the leader's offset (kept grey). Add it in the v5d/v5f, v9, desk guides. Fix the v5f step 11 title.
- **Effort:** S (viewer) plus a few lines per affected guide. Manuals must be regenerated. PNGs are unchanged (the title fix re-renders one PNG, or only the string if you accept a stale picture title).
- **Risk:** other guides not inspected may have the same pattern: audit every step with a push.
- **Recommendation:** do first.

### 2. Sub-steps, scrub slider, finer keys
- **Brings:** one part or one identical group at a time; replay just the hard one; scrub slowly through an insertion.
- **Fit:** almost all `manual.js`. `applyAnim` already derives the pose from `anim.t` (`:233-246`), so a `<input type=range>` over `0..total` is direct. Sub-step k = time window k; hide parts of later windows (today they are forced visible, `:237`); show only the active arrow; highlight its legend line. Keys: left/right = step, up/down or `,` `.` = sub-step.
- **Grouping:** default = same PN and same push direction form one sub-step (PN from the body name). Optional override `substeps=[[...]]` via `render_step` where order matters (ball, washer, screw). Today's order is the guide's `new` list, which is legend order and not always build order (e.g. `build_guide_v5d.py:62-64` lists three levers, then the washer and screw pairs).
- **Effort:** S for slider + automatic sub-steps; M with authored order.
- **Recommendation:** do.

### 3. Step list with thumbnails, deep links, resume, progress
- **Brings:** see the whole build, jump anywhere, come back where you left off, send a link to the tablet.
- **Fit:** `manual.js` + `MANUAL_CSS` in `serve_docs.py`. Thumbnails = existing step PNGs (`png_url`), cropped with CSS to hide the legend panel. Write `#<step-id>.<sub>` with `history.replaceState`; use the PNG file stem (`step3_middle-bench`) as the id so inserting a step does not break links; keep `?step=N` working. Resume and "done" ticks in `localStorage`.
- **Effort:** S.
- **Risk:** ticks are per browser (phone and PC do not sync) unless the read-only server gets a write endpoint: not recommended. Reset a tick when the step's part list changes (store a hash).
- **Recommendation:** do.

### 4. Parts, tools and warnings box per step
- **Brings:** LEGO/IKEA-style "collect this first": `4× GRIP-0195`, `2× M3×12 + 2× nut`, hex key size; warnings stand out.
- **Fit:**
  - Parts with qty: group `s.new` by PN in `manual.js` (collapses the long rod legend; one colour per group also eases problem 3, but that needs `render_step` to colour by group if PNG and 3D should still match).
  - Fasteners: automatic where they are `LIB-` bodies; otherwise from the hardware list of item 6.
  - Tools: derive from hardware type, plus an optional `**Tools:**` line in the README step.
  - Warnings and checks: `serve_docs.py` styles "NEEDS PRINT TEST", "NEEDS CHECK", "Check:" and a new "Warning:" convention as coloured boxes. Add the convention to the cad-build-plan skill.
- **Effort:** S for qty and highlighting; M with tools.
- **Risk:** some step texts say "As v5d step 3", which the box cannot resolve. Hex key sizes are not verified in the repo (M2 button 1.3 mm is marked U in SOURCE.md).
- **Recommendation:** do.

### 5. Focus aids: ghosting, camera transition, close-ups
- **Brings:** see the new part and where it goes, including hidden seats.
- **Fit:** `manual.js` only.
  - Toggle "ghost old parts" (`setMat(o, GREY, 0.25)`), and/or auto-ghost parts between camera and the active part.
  - Tween the camera between steps, with a "model turned" cue (LEGO rotate icon equivalent).
  - "Zoom to part" per sub-step, or a second close-up inset using the same scissor technique as the axis inset (`:289-299`).
- **Effort:** S (ghost, tween), S/M (close-up).
- **Risk:** transparency sorting artefacts with many ghosted parts. A glow outline would need three.js post-processing addons; only GLTFLoader and OrbitControls are imported today (vendoring of others not checked): thicker edge colour is enough.
- **Recommendation:** do ghost + tween; close-up after sub-steps.

### 6. Fasteners in 3D
- **Brings:** screws, nuts, washers, inserts, dowels visible in their holes, inserted along the axis, named with qty per step.
- **Three ways to get geometry:**

| Option | For | Against |
|---|---|---|
| **A. Generated in the viewer** from kind + size (lathe/cylinder, hex socket) | no SolidCraft export, tiny data, works for any size incl. M3 and inserts, CAD untouched | not in README PNGs; not clearance-checked |
| B. Insert `base/` models into the assembly (as v5d does) | appears in PNG, 3D and verifiers | changes generators and `.sc` of each version (rebuild + re-verify; conflicts with "old versions untouched"); several parts missing from `base/` |
| C. Helper bodies in the step's `drive` commands | no viewer change | every step becomes its own pose (more exports, more MB); axis inset needs the helper filter |

- **Positions:**
  1. **Guide passes them** from generator constants: `render_step(..., hardware=[{'kind':'shcs','d':3,'l':10,'at':[x,y,z],'axis':[..],'step_order':1}])`. Accurate, explicit, follows posed steps (the guide knows its drive matrices). Recommended.
  2. Helper tool that reads cylinder faces (`model.faces` / `body_topology`) and proposes coaxial hole pairs matching clearance/pilot diameters, for you to confirm. Saves typing; cannot reliably decide head side, length or which of several equal holes. Behaviour on the vendor STEPs UNVERIFIED.
  3. Hand-written sidecar `fasteners_3d.json` for guides without generator constants. Not inside `fasteners.json` (generated for v5d/e/f).
- **Fit:** `build_guide_named.py` (record the list) → `manuals.py` (copy to manifest) → `manual.js` (build mesh, animate, list "2× M2×6 ISO 7380"). Add a check: per-version hardware totals equal the `fasteners.json` totals (in `manuals.py` or `tools/audit.py`); this also catches BOM mistakes. Ball studs, levers etc. already in 3D need nothing.
- **Effort:** M for the mechanism; L in total because each version's screws must be placed once. Start with v9 and v5f (small counts).
- **Risk:** a wrong position looks authoritative. Check each in the viewer against the README; mark generated hardware as illustrative.
- **Recommendation:** do, option A + positions 1; pilot on one version.
- A screwdriver / hex-key icon turning during insertion is a small add-on (S) once hardware has a `kind`.

### 7. Workshop phone/tablet use
- **Brings:** usable with dirty hands at the bench.
- **Fit:** `MANUAL_CSS` + `manual.js`: large fixed back/next bar (today's buttons are about 30 px high), do not use swipe on the 3D area (it rotates the model), render only on change instead of every frame (`:311-329`, saves battery), preload the next pose, step-0 and per-step checkboxes (problem 4), "Start 20 min timer" button wherever text says `Wait N min` (`prep.py:134-135`) with an on-page beep.
- **Keeping the screen awake:** the Screen Wake Lock API needs a secure context. `http://127.0.0.1` counts, a LAN address over plain http does not, so **on the tablet it will not work** with today's server; same for service workers (offline cache). Options: set the tablet's screen timeout (recommended), or add self-signed HTTPS to `serve_docs.py` (certificate warnings and upkeep; not recommended now). `localStorage` for ticks and resume is not expected to need HTTPS (UNVERIFIED on your devices).
- **"Offline":** the page is local with no CDN, but the tablet still needs the PC running.
- **Effort:** S/M.
- **Recommendation:** do if you build on a tablet; otherwise only checkboxes.

### 8. Print / PDF view
- **Brings:** paper booklet: picture, parts box, text, tick box per step.
- **Fit:** new route `/manuals/<ASSY>/print` in `serve_docs.py` reusing `build_plan` and the PNGs, with `@media print` CSS; the browser makes the PDF. No new library.
- **Effort:** S (M with parts boxes).
- **Risk:** PNGs have small legend text when scaled to A4; hardware drawn only in the viewer (option A) is missing from paper.
- **Recommendation:** cheap, optional. The README on `/view/` already prints roughly.

### 9. Exploded view
- **Brings:** overview of how everything stacks; a slider from assembled to exploded.
- **Fit:** `manual.js` only: offset each part backwards along the push direction from the step that added it, later steps further out. No new exports.
- **Effort:** M.
- **Risk:** parts without a push stay put; parts from different poses do not combine; automatic spacing can overlap.
- **Recommendation:** later; per-step motion already covers most of it.

### 10. Section view for fits
- **Brings:** see a dowel or screw inside its hole.
- **Fit:** `manual.js`, built-in three.js clipping planes with an axis slider. Solid cut faces need the stencil technique (more work); without it you see hollow shells.
- **Effort:** S uncapped, M/L capped.
- **Recommendation:** later; ghosting (item 5) covers most cases.

### Not recommended now
- HTTPS + service worker (see item 7).
- Difficulty ratings, wordless mode, do/don't panels, measurement callouts, torque values: authoring work with little return for a single builder. No torque values exist in the files read.
- Voice control: browser speech recognition may use an online service (UNVERIFIED), against the local-only rule.

### How other tools compare
- Cadasio (features page read): step-by-step 3D, exploded views, measurements and zoomed views, part counts as markup, PDF output.
- Onshape exploded views do not animate by themselves (forum reply, search summary).
- iFixit handbook: direct, active-voice steps (search summary). LEGO: sub-assemblies in their own boxes, rotate arrows, exact parts per step (secondary sources).
- UNVERIFIED (not researched successfully): Fusion animation workspace, SOLIDWORKS Composer, Canvas Envision, Creo Illustrate, Instructables viewer, specific IKEA icon conventions.

## (c) Ranked shortlist

| Rank | Item | Value | Effort | Depends on |
|---|---|---|---|---|
| 1 | Move-with groups + v5f title fix (§1) | High: instructions are currently misleading in places | S | none |
| 2 | Sub-steps + scrub slider + keys (§2) | High | S (M with authored order) | 1 |
| 3 | Thumbnail step list + stable deep links + resume + done ticks (§3) | High | S | none |
| 4 | Per-step parts box with qty, warnings/check styling, tools line (§4) | High | S to M | none (fuller with 5) |
| 5 | Fasteners in 3D, generated in the viewer (§6) | High, only for versions with screws not yet in the CAD | M, L over all versions | 2, 4 |
| 6 | Ghost old parts + camera tween + close-up (§5) | Medium-high | S to M | 2 for close-up |
| 7 | Tablet layout, render on demand, preload, step-0 checkboxes, cure timers (§7) | Medium (high if a tablet is used) | S to M | 3 |
| 8 | Print view (§8) | Low to medium | S to M | 4 |
| 9 | Exploded-view slider (§9) | Low to medium | M | 1 |
| 10 | Section view (§10) | Low | S to L | none |

Suggested bundles: **A** = 1 to 3 (mostly `manual.js`). **B** = 4 to 6, piloted on v9 or v5f. **C** = 7 and 8.

## (d) Sources

Read directly:
- Agrawala et al. 2003, pages 1 to 3: https://graphics.stanford.edu/papers/assembly_instructions/assembly.pdf
- Cadasio features: https://www.cadasio.com/features

Seen as search summaries only:
- Heiser et al. 2004: https://graphics.stanford.edu/papers/assembly_instructions_study/
- 3D vs 2D / interactive instruction studies (attribution UNVERIFIED): https://pmc.ncbi.nlm.nih.gov/articles/PMC6668604 , https://scitepress.org/Papers/2007/20843/pdf/index.html , https://par.nsf.gov//servlets/purl/10296080
- Secure contexts: https://developer.mozilla.org/en-US/docs/Web/Security/Secure_Contexts
- Screen Wake Lock: https://developer.mozilla.org/docs/Web/API/Screen_Wake_Lock_API
- LEGO: https://www.lego.com/en-si/service/help-topics/article/how-we-design-our-building-instructions , https://news.lugnet.com/inst/?n=520
- IKEA: https://justinzhuang.com/posts/wordless-instructions/
- iFixit: https://edu.ifixit.com/write-guide-text , https://about.ifixit.com/Tech_Writing
- Onshape: https://cad.onshape.com/help/Content/exploded_views.htm , https://forum.onshape.com/discussion/26006/animations-exploded-views
- three.js: https://threejs.org/docs/pages/OutlinePass.html

Repo files read: `tools/manuals.py`, `tools/web/manual.js`, `tools/serve_docs.py`, `tools/build_guide_named.py`, `tools/printlist.py`, `tools/prep.py` (part), `tools/gen_base_hardware.py` (part), `base/README.md`, `.claude/skills/cad-build-plan/SKILL.md`, guides v5d / v5f / v9 / desk v2 (part), `gen_v5d.py`, manifests GRIP-9036 / GRIP-9026 / DESK-9002 (parts), v5f README.

## Related

- [[Glossary]]
- [[research/2026-11-06-cad-rapid-prototyping-3d-printing]]
- [[research/2026-11-06-cad-project-structure-best-practices]]
- [[research/2026-11-06-ai-assisted-cad-claude]]
- [[entities/Workshop-Hardware-Stock]]
