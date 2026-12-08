# v5 TPU grip pads: research brief (2026-12-08)

Insert envelope: 18 wide, 3-8 thick, 12-45 long, side-slide, TPU 90A / 95A HF, 0.4 nozzle (line 0.45, layer 0.2). Already in the vault, not repeated: [[2026-11-08-fin-ray-finger-design-parameters]], [[2026-11-14-fin-ray-grasping]] (rib angle signs are unresolved; flank thickness sets force, ribs set wrap), [[2026-11-14-tpu-filaments-for-grippers]] (90A 2.8 mm3/s, 95A HF 12 mm3/s; Shore labels mislead; Bambu TPU never co-prints with a second TPU on the X2D).

Tags: [S] = read this session; [V] = from the vault notes; **UNVERIFIED** = memory or my own engineering estimate. Nothing below was print-tested: **NEEDS PRINT TEST**.

## 1. Ranking for THIS finger

Criteria: grip gain on a small hand-held object (pen to 60 mm cup), FDM printability, fit in 3-8 mm.

| # | Design | How it adds grip / contact | Best objects | FDM TPU 0.4 | Min feature | Durability | Evidence |
|---|---|---|---|---|---|---|---|
| 1 | **Lattice / gyroid (chosen)** | Bulk softness: pad compresses into object, area rises, pressure falls | Irregular, fragile, fruit | Good: no supports, lines are walls; stringing inside cells | wall 0.9 (0.6 reported min, 90A) | Good; creeps; open cells collect dirt | Waikato thesis [S]: gyroid "nearly doubled" contact area vs rigid, best of gyroid/honeycomb/Schwarz-P, others buckled; thesis, not peer-reviewed. TPU metamaterial finger, FEM contact pressure down 4.3-8.6x [S] |
| 2 | **Fin-ray (reference)** | Flank wraps, ribs fold | Round, cylinders; "conform well to circular objects" only [V] | Good, print on its side | rib 0.9, flank 0.9-1.0 | Rib roots crack at hinge; no fatigue data anywhere [V] | [V] notes. At 6 deep it is shallow: little room to fold |
| 3 | **Chevron / ridge tread skin** | Friction up, edge bite; no wrap | Flat, smooth, wet | Excellent: ridges are 2-line walls | width 0.9, height 0.6 | Good; ridges wear and roll over | Delft thesis [S]: TPU 95A FDM patterns, mu_s rises with feature thickness and wavelength up to a point, curved beats straight, effect small. Waikato [S]: textures +8-10% mu. Silicone study (Springer s00170-025-16625-1, snippet only): texture helps mainly wet. Lang et al [V]: 95A gave 5.6-7.6x the slip force of 60A, so hardness beats texture |
| 4 | **Soft pillar / pin array** | Each pillar bends, so contact is many small patches; conforms to texture | Rough, textured, slightly curved | Fair: pillars string; slow, retract tuning | dia 1.2 | Fair: tall pillars lean permanently | No TPU data found. Passive rigid-pin arrays exist ([US4572564](https://patents.google.com/patent/US4572564), [arXiv 2601.08143](https://arxiv.org/html/2601.08143v1)); I found no printed-TPU version |
| 5 | **Dome / bubble pad** | Hollow domes buckle and spread; area grows with load | Hard, flat or curved, tolerant of position | Fair: needs shallow domes; checks floating-region warnings | wall 0.9 | Fair; domes can snap and not recover | Metamaterial-style finger [S]. No dome-specific source found; the dome numbers are **UNVERIFIED** |
| 6 | Passive suction cup | Seal on smooth flat surface | Glass, plastic sheet | Poor: 90A is too stiff, layer lines leak | lip 0.5 | Poor | None found for FDM TPU. Cups in the literature are DLS silicone, pneumatic ([Koivikko 2021](https://trepo.tuni.fi/bitstream/10024/136314/1/Advanced_Intelligent_Systems_2021_Koivikko_3D_u2010Printed_Pneumatically_Controlled_Soft_Suction_Cups_for_Gripping_Fragile.pdf)). Not recommended |
| 7 | Gecko wedges | Van der Waals adhesion | Smooth only | **Not FDM-printable**: features are micro to nano scale; consumer AM falls short ([Cambridge 2024](https://www.cambridge.org/core/journals/proceedings-of-the-design-society/article/democratising-dry-adhesion-development-with-consumergrade-am/6E56171E4A0DC7B034964115041D0EF8)); needs two-photon, DLP or moulding | tens of um | n/a | Excluded |
| 8 | Layer-jam / bistable | Stiffness on demand | any | Printable but needs a vacuum or pressure line ([arXiv 2302.02534](https://arxiv.org/pdf/2302.02534)); no passive bistable TPU finger found | n/a | n/a | Out of scope for a passive slide-in insert |

Why 3-5 rank above 6-8: the finger has no pneumatics, and the insert must be a swappable single print.

## 2. Recommended picks (besides fin-ray and lattice)

1. **Chevron tread skin.** It is the cheapest and most printable, and it is the clean friction-only comparison against the two bulk-compliance designs. Use it as the control.
2. **Soft pillar array.** It tests micro-conformity at the surface, which neither fin-ray nor lattice does.
3. **Shallow dome / bubble pad.** It sits between pillars and lattice: a periodic buckling skin over air.

Passive suction and gecko are not modelled.

## 3. Starting numbers

All thicknesses include a base. Rule: a printed wall is a multiple of 0.45 (0.9, 1.35, 1.8). Printed TPU lines: 2-line min wall 0.9.

### 3.1 Fin-ray (reference)
- Total depth 6 (C7 value); 5 gives a stiffer pad, 8 a more wrapping one.
- Flanks 1.0 (back 1.35-1.8 if the insert must not flop). Ribs **0.9, not 0.8**: 0.8 is not a whole number of 0.45 lines. Rib pitch 4-5, so 3 ribs at 12 long and 9-10 at 45. Angle 15 toward the tip (C7) is a test variable; sign conventions are unresolved [V].
- Fillet rib ends r 0.4-0.6 (pinned vs fixed joints: 2-3x deflection [V]).
- 95A HF for force, 90A for wrap. Print on its side.

### 3.2 Lattice / gyroid (chosen)
Two options, compare them:
- **A. Low-infill TPU, open face.** Slicer gyroid infill 15-20%, 2 walls, top surface off (or 0 top layers) so cell openings face the object; solid back plate 1.0 (4-5 layers). Quick, but cells run through the contact face, so edges are ragged and only a mm or two of material touches. Weakest on area, most unpredictable.
- **B. Modelled sheet gyroid.** Cell size a = 6-8, sheet wall t = 0.9, back skin 1.0, front skin 0.9 with perforations Ø2 on a 6 pitch (or no front skin). Relative density ~ 3.1 t/a (**UNVERIFIED**, standard gyroid-sheet approximation): a=8, t=0.9 gives ~35%; a=8, t=0.6 gives ~23%. Modulus rises roughly with density squared, so drop t to 0.6 only if 0.9 is too hard. The 0.6 minimum wall comes from a 0.4 nozzle / 0.2 layer TPU 90A lattice study, link not verified (**UNVERIFIED**, [Materials 2021 hit](https://pmc.ncbi.nlm.nih.gov/articles/PMC8510261)). Gyroid wall 0.5-1.0 was tested in an FDM TPU gyroid disc preprint (Preprints.org), no printability limit given.
- At 3-8 thick: choose a so 1 cell fills the depth (a ≈ thickness) at 6; use 2 cells deep at 8+ only above 12 mm length.
- Print 90A flat on the back plate, 0.16-0.2 layer, 20-30 mm/s, retraction per the X2D profile [V]. Slow = no strings inside cells.
- Cell openings below 2 mm will bridge poorly or fuse.

### 3.3 Chevron tread skin
- Base plate 1.5 (95A HF), so total thickness 2.1-3 with ridges.
- Ridges: width 0.9, height 0.6-0.8, pitch 2.7 (1.8 gap, gap = 2x width). V angle 90-110 deg, apex pointing toward the fingertip (assumed to resist object pull-out toward the tip: **UNVERIFIED**). Round the ridge tops r 0.3.
- Layer 0.12-0.16 for crisp ridges; 4 ridge layers at 0.2 is the minimum.
- Variant: curved (wave) ridges, because Delft [S] found curved patterns gave higher mu_s.
- Try 90A for ridges. Softer ridges raise friction on hard objects; 60A was best on fruit in [V] but is not usable on the X2D 0.4 line.

### 3.4 Soft pillar array
- Base plate 1.5. Pillar dia 1.2 at base, tip dia 0.9 (taper), height 2.0 (max aspect 2; at 3+ they fold over). Hex pitch 3.0 (about 12-14% area fill).
- Total thickness 3.5. Round tip r 0.4.
- Print pillars up, 90A, 0.12-0.16 layers, travel-minimizing seam; stringing is the main failure. Expect to retune retraction and wipe (**UNVERIFIED**).
- Variant: dia 1.5 / pitch 3.5 for sturdier pillars.

### 3.5 Shallow dome / bubble pad
- Base plate 1.0 with a 1.0 vent hole under each dome, so air escapes rather than inflates the dome.
- Dome outer Ø5.5, wall 0.9, height 2.0 (h ≤ 0.35 x Ø keeps the rim overhang inside the roughly 40-55 degree TDS limits, 90A ~40, 95A HF ~55 [V]; the geometry check is mine, **UNVERIFIED**). Pitch 7. Total thickness 3.5.
- Domes up, open to the back plate through the vent. If the slicer warns of a floating region, shrink the dome or switch to 95A HF.
- Variant: square-celled "bubble wrap" 7 x 7 pitch.

## 4. Good / bad

| Design | Good | Bad |
|---|---|---|
| Fin-ray | Proven, wraps cylinders | Thin pad barely folds; one bending plane [V] |
| Lattice | Area and low pressure on odd shapes | Soft pad: object can sink and slip; creep |
| Chevron | Cheapest, highest print yield | Texture gain small (8-10%) and mainly wet |
| Pillars | Conforms to rough surfaces | Strings, leans, wears; no data |
| Domes | Even pressure, repeatable | Unproven, overhang-limited |

## 5. UNVERIFIED list
- Gyroid relative density 3.1 t/a; the t and a choices above.
- Waikato thesis: only the abstract was read this session; cell size, density and wall values were not extracted. The PDF is large; the text was not read.
- TPU min wall 0.6: link not confirmed.
- Chevron apex direction; ridge height/pitch; pillar aspect limit 2; dome h ≤ 0.35 Ø; vent hole size.
- Whether a rib 0.9 beats 0.8 in print (line-count logic only).
- No durability, fatigue or wet-friction numbers for any printed TPU pad were found.
- The web search tool returns snippets; pages not opened: Springer silicone pad study, Friction 2023 fingerprint study, arXiv 2302.03644 (TPU 70A fingertip), US10889005.

## Related
- [[2026-11-14-tpu-filaments-for-grippers]]
- [[2026-11-14-fin-ray-grasping]]
- [[2026-11-08-fin-ray-finger-design-parameters]]
